#!/usr/bin/env python3
import re
from typing import Any

DEBUG_DUMP = False

# Global classification variables (populated in main)
PREFIXES: list[str] = []
BOOK_TITLES: list[str] = []
INSTRUCTIONAL_PREFIXES: list[str] = []
OPENING_PREFIXES: list[str] = []
STUDY_CLASSIFICATION: dict[str, Any] = {}
STUDY_RULES: dict[str, Any] = {}
STUDY_TYPE_LABELS: dict[str, str] = {}
WIP_MARKERS: list[str] = []
CLONE_PREFIX: str = ""
USERNAME: str = ""

from lichess_study_indexer.config.workspace import (
    check_cwd,
)

from lichess_study_indexer.config.repositories import (
    load_auth,
    load_pgn_blocks,
    load_study_classification,
    load_study_info_baby,
    study_info_path,
    write_study_info,
)

from lichess_study_indexer.config.schema_auth import (
    AuthSchema,
)

from lichess_study_indexer.config.schema_pgn_tags import (
    PGN_TAG_CHAPTER_URL
)

from lichess_study_indexer.config.schema_pgn_blocks import (
    PgnBlocksSchema
)

from lichess_study_indexer.config.schema_study_info_baby import (
    StudyInfoBabySchema
)

from lichess_study_indexer.config.schema_study_info import (
    StudyInfoSchema
)

from lichess_study_indexer.config.schema_study_classification import (
    StudyClassificationSchema
)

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


def extract_tag_fields(tag_lines: list[str]) -> list[tuple]:
    fields = []
    for line in tag_lines:
        inner = line.strip()[1:-1]
        key, val = inner.split(" ", 1)
        val = val.strip().strip('"')
        fields.append((key, val))
    return fields


def extract_study_id_from_url(url: str) -> str:
    url = url.replace("https://", "").replace("http://", "")
    url = url.rstrip("/")
    parts = url.split("/")
    if len(parts) < 4 or parts[1] != "study":
        raise ValueError(f"Invalid ChapterURL: {url}")
    return parts[2]


def normalize_name(name: str) -> str:
    name = name.strip()

    if name.lower().startswith(CLONE_PREFIX.lower()):
        remainder = name[len(CLONE_PREFIX):]
        return remainder.lstrip(": ").strip()

    if name.startswith(USERNAME):
        remainder = name[len(USERNAME):]
        return remainder.lstrip(": ").strip()

    return name


def is_instructional_study(name: str) -> bool:
    name = normalize_name(name).lower()
    for prefix in INSTRUCTIONAL_PREFIXES:
        if name.startswith(prefix.lower()):
            return True
    return False


def is_opening_study(name: str) -> bool:
    name = normalize_name(name).lower()

    for prefix in OPENING_PREFIXES:
        if name.startswith(prefix.lower()):
            return True

    regexes = STUDY_CLASSIFICATION[StudyClassificationSchema.TopLevel.OPENING_REGEXES]
    for pattern in regexes:
        if re.match(pattern, name, flags=re.IGNORECASE):
            return True

    return False


def is_book_study(name: str) -> bool:
    name = normalize_name(name).lower()
    for title in BOOK_TITLES:
        if name.startswith(title.lower()):
            return True
    return False


def determine_study_type(study_entry: dict[str, Any]) -> str:
    name = study_entry[StudyInfoBabySchema.Struct.NAME]
    labels = STUDY_TYPE_LABELS

    if is_book_study(name):
        return labels[StudyClassificationSchema.Labels.BOOK]
    if is_opening_study(name):
        return labels[StudyClassificationSchema.Labels.OPENING]
    if is_instructional_study(name):
        return labels[StudyClassificationSchema.Labels.INSTRUCTIONAL]
    return labels[StudyClassificationSchema.Labels.OTHER]


def is_clone_study(name: str) -> bool:
    return name.strip().lower().startswith(CLONE_PREFIX.lower())


def is_wip_study(chapters: list[dict[str, Any]]) -> bool:
    if not chapters:
        return False
    first_comment = chapters[0][StudyInfoSchema.ChapterStruct.COMMENT]
    if not isinstance(first_comment, str):
        return False

    # Look for WIP_MARKERS anywhere in the first chapter comment inside []
    for marker in WIP_MARKERS:
        result = bool(re.search(fr"\[.*?{marker}.*?\]", first_comment,
                      flags=re.IGNORECASE))
        if result:
            dbg("is_wip_study:", result, "first_comment:", ascii(first_comment))
            return result
    return False


# ---------------------------------------------------------------------------
# Builder
# ---------------------------------------------------------------------------

def expand_study_info(
    pgn_blocks: list[dict[str, Any]],
    study_info_baby_root: dict[str, Any],
) -> list[dict[str, Any]]:

    study_info_baby = study_info_baby_root[StudyInfoBabySchema.TopLevel.KEY]

    chapters_by_study: dict[str, list[dict[str, Any]]] = {}

    current_study_id = None
    chapter_counter = 0

    for idx, block in enumerate(pgn_blocks):

        tag_fields = extract_tag_fields(block[PgnBlocksSchema.Struct.PGN_TAGS])

        chapter_url = None
        for key, val in tag_fields:
            if key == PGN_TAG_CHAPTER_URL:
                chapter_url = val
                break

        if chapter_url is None:
            raise ValueError(f"Missing {PGN_TAG_CHAPTER_URL} tag in block {idx}")

        study_id = extract_study_id_from_url(chapter_url)

        if study_id != current_study_id:
            current_study_id = study_id
            chapter_counter = 1
        else:
            chapter_counter += 1

        chapter_dict: dict[str, Any] = {}

        # Copy PGN tags
        for key, val in tag_fields:
            chapter_dict[key] = val

        # Canonical keys
        chapter_dict[StudyInfoSchema.ChapterStruct.NUMBER] = chapter_counter
        chapter_dict[StudyInfoSchema.ChapterStruct.PGN_BLOCK_INDEX] = idx

        # Copy keys from pgn_blocks
        chapter_dict[StudyInfoSchema.ChapterStruct.COMMENT] = block[PgnBlocksSchema.Struct.COMMENT]
        chapter_dict[StudyInfoSchema.ChapterStruct.HAS_MOVES] = block[PgnBlocksSchema.Struct.HAS_MOVES]
        chapter_dict[StudyInfoSchema.ChapterStruct.IS_ANNOTATED_CHAPTER] = block[PgnBlocksSchema.Struct.IS_ANNOTATED_CHAPTER]
        chapter_dict[StudyInfoSchema.ChapterStruct.CHAPTER_TYPE] = block[PgnBlocksSchema.Struct.CHAPTER_TYPE]
        chapter_dict[StudyInfoSchema.ChapterStruct.MAINLINE_NORMALIZED] = block[PgnBlocksSchema.Struct.MAINLINE_NORMALIZED]
        chapter_dict[StudyInfoSchema.ChapterStruct.MAINLINE_HASH] = block[PgnBlocksSchema.Struct.MAINLINE_HASH]

        chapters_by_study.setdefault(study_id, []).append(chapter_dict)

    expanded: list[dict[str, Any]] = []

    for baby in study_info_baby:
        study_id = baby[StudyInfoBabySchema.Struct.ID]
        chapters = chapters_by_study.get(study_id, [])

        annotated_study = any(
            ch[StudyInfoSchema.ChapterStruct.IS_ANNOTATED_CHAPTER]
            for ch in chapters
        )

        dbg("\nEvaluating study:", baby[StudyInfoBabySchema.Struct.ID],
            ascii(baby[StudyInfoBabySchema.Struct.NAME]))

        study_entry = {
            StudyInfoSchema.Struct.ID: baby[StudyInfoBabySchema.Struct.ID],
            StudyInfoSchema.Struct.NAME: baby[StudyInfoBabySchema.Struct.NAME],
            StudyInfoSchema.Struct.OWNER: baby[StudyInfoBabySchema.Struct.OWNER],
            StudyInfoSchema.Struct.CREATED_AT: baby[StudyInfoBabySchema.Struct.CREATED_AT],
            StudyInfoSchema.Struct.UPDATED_AT: baby[StudyInfoBabySchema.Struct.UPDATED_AT],
            StudyInfoSchema.Struct.VISIBILITY: baby[StudyInfoBabySchema.Struct.VISIBILITY],
            StudyInfoSchema.Struct.IS_ANNOTATED_STUDY: annotated_study,
            StudyInfoSchema.Struct.IS_WIP_STUDY: is_wip_study(chapters),
            StudyInfoSchema.Struct.STUDY_TYPE: determine_study_type(baby),
            StudyInfoSchema.Struct.IS_CLONE_STUDY: is_clone_study(
                baby[StudyInfoBabySchema.Struct.NAME]
            ),
            StudyInfoSchema.Struct.CHAPTERS: chapters,
        }

        expanded.append(study_entry)

    return expanded


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    global PREFIXES, BOOK_TITLES, INSTRUCTIONAL_PREFIXES, OPENING_PREFIXES
    global STUDY_CLASSIFICATION, STUDY_RULES, STUDY_TYPE_LABELS
    global WIP_MARKERS, CLONE_PREFIX, USERNAME
    try:
        check_cwd()

        # Load username
        auth_root = load_auth()
        auth = auth_root[AuthSchema.TopLevel.KEY]
        username = auth[AuthSchema.Struct.USERNAME]
        USERNAME = username

        # Load classification config
        STUDY_CLASSIFICATION = load_study_classification()

        BOOK_TITLES = STUDY_CLASSIFICATION[StudyClassificationSchema.TopLevel.BOOK_TITLES]
        INSTRUCTIONAL_PREFIXES = STUDY_CLASSIFICATION[StudyClassificationSchema.TopLevel.INSTRUCTIONAL_PREFIXES]
        OPENING_PREFIXES = STUDY_CLASSIFICATION[StudyClassificationSchema.TopLevel.OPENING_PREFIXES]

        # Load study rules
        STUDY_RULES = STUDY_CLASSIFICATION[StudyClassificationSchema.TopLevel.STUDY_RULES]
        WIP_MARKERS = STUDY_RULES[StudyClassificationSchema.Rules.WIP_MARKERS]
        CLONE_PREFIX = STUDY_RULES[StudyClassificationSchema.Rules.CLONE_PREFIX]
        STUDY_TYPE_LABELS = STUDY_RULES[StudyClassificationSchema.Rules.STUDY_TYPE_LABELS]

        # Prefixes used for normalize_name()
        PREFIXES = [CLONE_PREFIX, username]

        # Load IR
        pgn_blocks_root = load_pgn_blocks()
        pgn_blocks = pgn_blocks_root[PgnBlocksSchema.TopLevel.KEY]

        study_info_baby_root = load_study_info_baby()

        expanded = expand_study_info(pgn_blocks, study_info_baby_root)
        root = {
            StudyInfoSchema.TopLevel.KEY: expanded
        }

        write_study_info(root)
        print(f"Wrote {study_info_path()}")

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
