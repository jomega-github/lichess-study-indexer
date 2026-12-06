#!/usr/bin/env python3

"""
Parse PGN data into normalized PGN block records.

This module extracts PGN tags, comments, normalized mainline
moves, chapter metadata, and position hashes from study PGN
data and writes the intermediate representation used by later
pipeline stages.
"""

import hashlib
import json
import re

from dataclasses import dataclass
from typing import Any, Optional

from lichess_study_indexer.config.workspace import (
    check_cwd,
)

from lichess_study_indexer.config.repositories import (
    load_all_studies_pgn,
    load_odds_game_fens,
    pgn_blocks_path,
)

from lichess_study_indexer.config.schema_pgn_blocks import (
    PgnBlocksSchema
)

from lichess_study_indexer.config.schema_odds_game_fens import (
    OddsGameFensSchema
)

from lichess_study_indexer.config.chapter_type import (
    ChapterType,
)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------


DEBUG_DUMP = False

RESULT_TOKENS = {"1-0", "0-1", "1/2-1/2", "*"}

LICHESS_VARIANTS = {
    "Chess960",
    "Three-check",
    "Crazyhouse",
    "King of the Hill",
    "Antichess",
    "Atomic",
    "Horde",
    "Racing Kings",
}

COMMAND_PATTERNS = [
    # Win/Draw commands
    (
        r"\bwin\s+this\s+(?:game|position)"
        r"(?:\s+as\s+(?:white|black))?"
        r"(?:\s+against\s+the\s+computer)?\b"
    ),
    (
        r"\bdraw\s+this\s+(?:game|position)"
        r"(?:\s+as\s+(?:white|black))?"
        r"(?:\s+against\s+the\s+computer)?\b"
    ),

    # Try-to-find-the-solution commands
    r"\btry\s+to\s+find\s+the\s+solution\b",

    # What-should-be-the-plan commands
    r"\bwhat\s+should\s+(?:white|black)'?s\s+plan\b",

    # Your move / your turn
    r"\byour\s+(?:move|turn)\b",
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def dbg(*args):
    if DEBUG_DUMP:
        try:
            print(*args)
        except Exception: # pylint: disable=broad-exception-caught
            # Fallback for Windows console
            safe = [ascii(a) for a in args]
            print(*safe)


def extract_tag_fields(tag_lines: list[str]) -> dict[str, str]:
    fields: dict[str, str] = {}
    for line in tag_lines:
        inner = line.strip()[1:-1]
        key, val = inner.split(" ", 1)
        val = val.strip().strip('"')
        fields[key] = val
    return fields


def is_pure_termination_comment(c: str) -> bool:
    return bool(re.match(
        r"^\s*(1-0|0-1|1/2-1/2|\*)\s*"
        r"(Black resigns\.?|White resigns\.?|Draw agreed\.?|Game drawn\.?|Stalemate\.?)?\s*$",
        c.strip(),
        flags=re.IGNORECASE
    ))


def clean_comment(comment: str) -> str:
    """Remove metadata, strip result markers, normalize whitespace."""
    if not isinstance(comment, str):
        return ""

    # Remove brackets.
    comment = re.sub(r"\{.*?\}", " ", comment)
    comment = re.sub(r"\[.*?\]", " ", comment)

    # Remove commands for puzzles.
    comment = re.sub(
        r"\b(?:Play\s+)?(?:What\s+is\s+)?(White|Black)(?:'s)?\s+(?:move|to\s+move|to\s+play)\b\.?",
        " ",
        comment,
        flags=re.IGNORECASE,
    )

    # Keep * from removing the entire comment.
    comment = re.sub(r"^\s*\*\s*", " ", comment)   # leading "* "
    comment = re.sub(r"\s+\*\s+", " ", comment)    # inline "* "

    for pat in COMMAND_PATTERNS:
        comment = re.sub(pat, " ", comment, flags=re.IGNORECASE)

    # Less aggressive cleaning for [].
    # Remove [% ...] engine/glyph metadata
    # comment = re.sub(r"\[%.*?\]", " ", comment)
    # Remove [# ...] hash metadata
    # comment = re.sub(r"\[#.*?\]", " ", comment)
    # Remove [pg ...] and [pgs ...] page references
    # comment = re.sub(r"\[pgs?\b.*?\]", " ", comment)
    # Remove [RYCW ...] and similar bracketed codes
    # comment = re.sub(r"\[[A-Za-z]{3,}\b.*?\]", " ", comment)

    # Remove separator dashes.
    comment = re.sub(r"\s+-\s+", " ", comment)

    # Remove termination string.
    comment = re.sub(
        r"^\s*(?:1-0|0-1|1/2-1/2|\*).*$",
        " ",
        comment,
        flags=re.IGNORECASE,
    )

    # Collapse whitespace
    comment = re.sub(r"\s+", " ", comment).strip()

    return comment


def is_annotated_chapter(comment: str) -> bool:
    dbg("is_annotated_chapter: RAW COMMENT = ", ascii(comment))
    if not isinstance(comment, str):
        dbg("is_annotated_chapter: Not a string. Returning False.")
        return False

    cleaned = clean_comment(comment)
    dbg("is_annotated_chapter: cleaned = ", ascii(cleaned))
    if not cleaned:
        dbg("is_annotated_chapter: cleaned is empty. Returning False.")
        return False

    dbg("is_annotated_chapter: Returning True")
    return True


def determine_chapter_type(
        has_moves: bool,
        setup: str,
        fen: str,
        variant: str,
        odds_fens: set,
) -> str:
    if not has_moves:
        return ChapterType.NO_MOVES
    if setup == "1" and fen and fen in odds_fens:
        return ChapterType.ODDS_GAME
    if variant in LICHESS_VARIANTS:
        return variant
    if setup == "1":
        return ChapterType.GAME_FRAGMENT
    return ChapterType.GAME


@dataclass
class MovetextParseResult:
    """Result of parsing a PGN movetext section."""
    comments: list[str]
    mainline_raw: list[str]
    next_index: int


def parse_movetext( # pylint: disable=too-many-branches
    lines: list[str],
    start_index: int,
) -> MovetextParseResult:
    # Movetext + comments
    comments: list[str] = []
    inside_comment = False
    current_comment: list[str] = []

    # For mainline extraction
    mainline_raw: list[str] = []
    inside_variation = 0

    line_count= len(lines)

    while start_index < line_count:
        line = lines[start_index]


        # If we see a real tag line here, block is over
        if is_tag_line(line) and not inside_comment:
            break

        stripped = line.strip()

        # Scan characters for comments and variations
        char_index = 0
        line_length = len(line)

        while char_index < line_length:
            ch = line[char_index]

            if ch == "{":
                inside_comment = True
                current_comment = []

            elif ch == "}":
                inside_comment = False
                comments.append("".join(current_comment))

            elif ch == "(":
                # start of variation
                if not inside_comment:
                    inside_variation += 1

            elif ch == ")":
                # end of variation
                if not inside_comment and inside_variation > 0:
                    inside_variation -= 1

            else:
                if inside_comment:
                    current_comment.append(ch)
                elif inside_variation == 0:
                    # mainline text: not in comment, not in variation
                    mainline_raw.append(ch)

            char_index += 1

        # Preserve whitespace inside comments
        if inside_comment:
            current_comment.append(" ")

        # Detect result token (end of movetext)
        if not inside_comment and stripped in RESULT_TOKENS:
            start_index += 1
            break

        start_index += 1

    return MovetextParseResult(
        comments,
        mainline_raw,
        start_index,
    )


def normalize_mainline(
    mainline_raw: list[str],
) -> str:
    # Join raw mainline characters into a string
    mainline_text = "".join(mainline_raw)

    # Remove comments/extra braces just in case
    mainline_text = re.sub(
        r"\{.*?\}",
        " ",
        mainline_text,
    )

    # Remove NAGs ($dd)
    mainline_text = re.sub(
        r"\$\d+",
        " ",
        mainline_text,
    )

    # Remove SAN glyphs: !, ?, !!, ??, !?, ?!
    mainline_text = re.sub(
        r"(\!\?|\?\!|\!\!|\?\?|!|\?)",
        " ",
        mainline_text,
    )

    # Collapse whitespace
    mainline_text = re.sub(
        r"\s+",
        " ",
        mainline_text,
    ).strip()

    # Remove move numbers and result tokens from mainline
    filtered_tokens = []

    for token in mainline_text.split():
        # strip leading move numbers like "1.", "23...", "12..."
        if re.match(r"^\d+\.+$", token):
            continue

        if token in RESULT_TOKENS:
            continue

        filtered_tokens.append(token)

    return " ".join(filtered_tokens)


def build_mainline_hash(
    tag_fields: dict[str, str],
    mainline_normalized: str,
) -> Optional[str]:
    if not mainline_normalized:
        return None

    # Build identity string from tags + mainline
    white = tag_fields.get("White", "")
    black = tag_fields.get("Black", "")
    site = tag_fields.get("Site", "")
    date = tag_fields.get("Date", "")

    identity = (
        f"{white}|"
        f"{black}|"
        f"{site}|"
        f"{date}|"
        f"{mainline_normalized}"
    )

    return hashlib.sha1(
        identity.encode("utf-8")
    ).hexdigest()


@dataclass
class TagSectionResult:
    """Result of parsing a PGN tag section."""
    tag_lines: list[str]
    tag_fields: dict[str, str]
    next_index: int


def parse_tag_section(
    lines: list[str],
    start_index: int,
) -> TagSectionResult:
    # Tag section
    tag_lines: list[str] = []

    line_count = len(lines)

    while start_index < line_count and is_tag_line(lines[start_index]):
        tag_lines.append(lines[start_index])
        start_index += 1

    tag_fields = extract_tag_fields(tag_lines)

    # Tag section ends at first blank line
    if start_index < line_count and lines[start_index].strip() == "":
        start_index += 1

    return TagSectionResult(
        tag_lines,
        tag_fields,
        start_index,
    )


def collapse_comments(
    comments: list[str],
) -> str:
    filtered_comments = [
        c
        for c in comments
        if not is_pure_termination_comment(c)
    ]

    return " ".join(
        " ".join(filtered_comments).split()
    )


def is_tag_line(line: str) -> bool:
    return (
        line.startswith("[")
        and line.endswith("]")
    )


def advance_to_next_tag_line(
    lines: list[str],
    line_index: int,
) -> int:
    line_count = len(lines)
    while line_index < line_count and not is_tag_line(lines[line_index]):
        line_index += 1
    return line_index


# ---------------------------------------------------------------------------
# PGN block parser
# ---------------------------------------------------------------------------

# pylint: disable=too-many-locals
def parse_blocks(lines: list[str], odds_fens: set) -> list[dict[str, Any]]:
    blocks: list[dict[str, Any]] = []
    line_count = len(lines)
    line_index = 0

    while line_index < line_count:

        # Find the next PGN block.
        line_index = advance_to_next_tag_line(lines, line_index)

        # Leave if no more lines.
        if line_index >= line_count:
            break

        # Parse the PGN tag section and return the tag_lines, tag_fields, and
        # current line number.
        tag_section = parse_tag_section(
            lines,
            line_index,
        )
        tag_lines = tag_section.tag_lines
        tag_fields = tag_section.tag_fields
        line_index = tag_section.next_index

        # Parse the move text and return comments, mainline_raw, and
        # current line number.
        movetext = parse_movetext(
            lines,
            line_index,
        )
        comments = movetext.comments
        mainline_raw = movetext.mainline_raw
        line_index = movetext.next_index

        # Collapse comments.
        collapsed = collapse_comments(comments)

        # Normalize mainline.
        mainline_normalized = normalize_mainline(mainline_raw)

        # Hash mainline with tag_fields.
        has_moves = bool(mainline_normalized)
        mainline_hash = build_mainline_hash(
            tag_fields,
            mainline_normalized,
        )

        # Determine if annotated and the chapter type.
        annotated = is_annotated_chapter(collapsed)
        chapter_type = determine_chapter_type(
            has_moves,
            tag_fields.get("SetUp", ""),
            tag_fields.get("FEN", ""),
            tag_fields.get("Variant", ""),
            odds_fens,
        )

        # Build the block dictionary.
        block_dict = {
            PgnBlocksSchema.Struct.PGN_TAGS: tag_lines,
            PgnBlocksSchema.Struct.COMMENT: collapsed,
            PgnBlocksSchema.Struct.HAS_MOVES: has_moves,
            PgnBlocksSchema.Struct.IS_ANNOTATED_CHAPTER: annotated,
            PgnBlocksSchema.Struct.CHAPTER_TYPE: chapter_type,
            PgnBlocksSchema.Struct.MAINLINE_NORMALIZED: mainline_normalized,
            PgnBlocksSchema.Struct.MAINLINE_HASH: mainline_hash,
        }

        # Append the dictionary to the blocks list.
        blocks.append(block_dict)

    return blocks


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> None:
    try:
        check_cwd()

        # Load PGN
        pgn_text = load_all_studies_pgn()
        lines = pgn_text.splitlines()

        # Load odds-game FENs
        odds_data = load_odds_game_fens()
        odds_fens = set(odds_data.get(OddsGameFensSchema.TopLevel.KEY, []))

        blocks = parse_blocks(lines, odds_fens)

        ir = {PgnBlocksSchema.TopLevel.KEY: blocks}

        ir_path = pgn_blocks_path()
        with ir_path.open("w", encoding="utf-8") as f:
            json.dump(ir, f, indent=2)
            f.write("\n")

            print(f"Wrote {ir_path}")

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) # pylint: disable=raise-missing-from


if __name__ == "__main__":
    main()
