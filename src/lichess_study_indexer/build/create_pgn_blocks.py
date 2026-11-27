#!/usr/bin/env python3

DEBUG_DUMP = False
TEMP_DEBUG = False

import hashlib
import json
import re
from typing import Any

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

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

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
    r"\bwin\s+this\s+(?:game|position)(?:\s+as\s+(?:white|black))?(?:\s+against\s+the\s+computer)?\b",
    r"\bdraw\s+this\s+(?:game|position)(?:\s+as\s+(?:white|black))?(?:\s+against\s+the\s+computer)?\b",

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
        except Exception:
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
    comment = re.sub(r"\s*-\s*", " ", comment)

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


def determine_chapter_type(has_moves: bool, setup: str, fen: str, variant: str, odds_fens: set) -> str:
    if not has_moves:
        return "no_moves"
    if setup == "1" and fen and fen in odds_fens:
        return "odds_game"
    if variant in LICHESS_VARIANTS:
        return variant
    if setup == "1":
        return "game_fragment"
    return "game"


# ---------------------------------------------------------------------------
# PGN block parser
# ---------------------------------------------------------------------------

def parse_blocks(lines: list[str], odds_fens: set) -> list[dict[str, Any]]:
    blocks: list[dict[str, Any]] = []
    n = len(lines)
    i = 0

    while i < n:

        # -----------------------------------------
        # FIND START OF NEXT BLOCK (real tag line)
        # -----------------------------------------
        while i < n and not (lines[i].startswith("[") and lines[i].endswith("]")):
            i += 1
        if i >= n:
            break

        # Tag section
        tag_lines: list[str] = []
        while i < n and lines[i].startswith("[") and lines[i].endswith("]"):
            tag_lines.append(lines[i])
            i += 1

        tag_fields = extract_tag_fields(tag_lines)

        # Tag section ends at first blank line
        if i < n and lines[i].strip() == "":
            i += 1

        # Movetext + comments
        comments: list[str] = []
        inside_comment = False
        current_comment: list[str] = []
        has_moves = False

        # For mainline extraction
        mainline_raw: list[str] = []
        inside_variation = 0

        while i < n:
            line = lines[i]

            # If we see a real tag line here, block is over
            if line.startswith("[") and line.endswith("]") and not inside_comment:
                break

            stripped = line.strip()

            # Scan characters for comments and variations
            j = 0
            L = len(line)
            while j < L:
                ch = line[j]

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
                    else:
                        # mainline text: not in comment, not in variation
                        if inside_variation == 0:
                            mainline_raw.append(ch)

                j += 1

            # Preserve whitespace inside comments
            if inside_comment:
                current_comment.append(" ")

            # Detect result token (end of movetext)
            if not inside_comment and stripped in RESULT_TOKENS:
                i += 1
                break

            i += 1

        # Collapse comments
        filtered_comments = [
            c for c in comments
            if not is_pure_termination_comment(c)
        ]
        collapsed = " ".join(" ".join(filtered_comments).split())

        # Normalize mainline + hash
        # Join raw mainline characters into a string
        mainline_text = "".join(mainline_raw)

        # Remove comments/extra braces just in case
        mainline_text = re.sub(r"\{.*?\}", " ", mainline_text)

        # Remove NAGs ($dd)
        mainline_text = re.sub(r"\$\d+", " ", mainline_text)

        # Remove SAN glyphs: !, ?, !!, ??, !?, ?!
        mainline_text = re.sub(r"(\!\?|\?\!|\!\!|\?\?|!|\?)", " ", mainline_text)

        # Collapse whitespace
        mainline_text = re.sub(r"\s+", " ", mainline_text).strip()

        # Remove move numbers and result tokens from mainline
        tokens = mainline_text.split()
        filtered_tokens = []
        for t in tokens:
            # strip leading move numbers like "1.", "23...", "12..."
            if re.match(r"^\d+\.+$", t):
                continue
            if t in RESULT_TOKENS:
                continue
            filtered_tokens.append(t)

        mainline_normalized = " ".join(filtered_tokens)

        # Hash
        # Build identity string from tags + mainline
        white = tag_fields.get("White", "")
        black = tag_fields.get("Black", "")
        site = tag_fields.get("Site", "")
        date = tag_fields.get("Date", "")

        identity = f"{white}|{black}|{site}|{date}|{mainline_normalized}"

        if mainline_normalized:
            has_moves = True
            mainline_hash = hashlib.sha1(identity.encode("utf-8")).hexdigest()
        else:
            mainline_hash = None

        # Annotation + chapter type
        setup = tag_fields.get("SetUp", "")
        fen = tag_fields.get("FEN", "")
        variant = tag_fields.get("Variant", "")

        annotated = is_annotated_chapter(collapsed)
        chapter_type = determine_chapter_type(has_moves, setup, fen, variant, odds_fens)

        if TEMP_DEBUG and not has_moves and mainline_normalized:
            print("Mismatch")
            print(tag_fields.get("ChapterURL", ""))

        block_dict = {
            PgnBlocksSchema.Struct.PGN_TAGS: tag_lines,
            PgnBlocksSchema.Struct.COMMENT: collapsed,
            PgnBlocksSchema.Struct.HAS_MOVES: has_moves,
            PgnBlocksSchema.Struct.IS_ANNOTATED_CHAPTER: annotated,
            PgnBlocksSchema.Struct.CHAPTER_TYPE: chapter_type,
            PgnBlocksSchema.Struct.MAINLINE_NORMALIZED: mainline_normalized,
            PgnBlocksSchema.Struct.MAINLINE_HASH: mainline_hash,
        }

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
        raise SystemExit(1)


if __name__ == "__main__":
    main()
