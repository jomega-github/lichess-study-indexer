#!/usr/bin/env python3

"""
Create study_info.json from study metadata and parsed PGN blocks.

This module combines study metadata, chapter information,
study classification rules, and PGN-derived analysis to
build the canonical study information intermediate
representation.
"""

import re
from typing import Any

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

from lichess_study_indexer.config.schema_pgn_tag import (
    PgnTagSchema,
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


DEBUG_DUMP = False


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


def normalize_name(
        name: str,
        clone_prefix: str,
        username: str,
) -> str:
    name = name.strip()

    if name.lower().startswith(clone_prefix.lower()):
        remainder = name[len(clone_prefix):]
        return remainder.lstrip(": ").strip()

    if name.startswith(username):
        remainder = name[len(username):]
        return remainder.lstrip(": ").strip()

    return name


def is_instructional_study(
        normalized_name: str,
        instructional_prefixes: list[str],
) -> bool:
    for prefix in instructional_prefixes:
        if normalized_name.startswith(prefix.lower()):
            return True
    return False


def is_opening_study(
        normalized_name: str,
        opening_prefixes: list[str],
        opening_regexes: list[str],
) -> bool:
    for prefix in opening_prefixes:
        if normalized_name.startswith(prefix.lower()):
            return True

    for pattern in opening_regexes:
        if re.match(pattern, normalized_name, flags=re.IGNORECASE):
            return True

    return False


def is_book_study(
        normalized_name: str,
        book_titles: list[str],
) -> bool:
    for title in book_titles:
        if normalized_name.startswith(title.lower()):
            return True
    return False


def determine_study_type(
        normalized_name: str,
        study_classification: dict[str, Any],
) -> str:
    instructional_prefixes = (
        study_classification[StudyClassificationSchema.TopLevel.INSTRUCTIONAL_PREFIXES]
    )
    opening_prefixes = (
        study_classification[StudyClassificationSchema.TopLevel.OPENING_PREFIXES]
    )
    opening_regexes = (
        study_classification[StudyClassificationSchema.TopLevel.OPENING_REGEXES]
    )
    book_titles = (
        study_classification[StudyClassificationSchema.TopLevel.BOOK_TITLES]
    )
    study_rules = study_classification[StudyClassificationSchema.TopLevel.STUDY_RULES]
    study_type_labels = study_rules[StudyClassificationSchema.Rules.STUDY_TYPE_LABELS]

    labels = study_type_labels

    if is_book_study(normalized_name, book_titles):
        return labels[StudyClassificationSchema.Labels.BOOK]
    if is_opening_study(normalized_name, opening_prefixes, opening_regexes):
        return labels[StudyClassificationSchema.Labels.OPENING]
    if is_instructional_study(normalized_name, instructional_prefixes):
        return labels[StudyClassificationSchema.Labels.INSTRUCTIONAL]
    return labels[StudyClassificationSchema.Labels.OTHER]


def is_clone_study(
        name: str,
        clone_prefix: str,
) -> bool:
    return name.strip().lower().startswith(clone_prefix.lower())


def is_wip_study(
        chapters: list[dict[str, Any]],
        wip_markers: list[str],
) -> bool:
    if not chapters:
        return False
    first_comment = chapters[0][StudyInfoSchema.ChapterStruct.COMMENT]
    if not isinstance(first_comment, str):
        return False

    # Look for wip_markers anywhere in the first chapter comment inside []
    for marker in wip_markers:
        result = bool(re.search(fr"\[.*?{marker}.*?\]", first_comment,
                      flags=re.IGNORECASE))
        if result:
            dbg("is_wip_study:", result, "first_comment:", ascii(first_comment))
            return result
    return False


def is_lichess_generated_event(
    chapter_dict: dict[str, Any],
) -> bool:
    event_value = chapter_dict[PgnTagSchema.Tag.EVENT]
    study_name = chapter_dict[PgnTagSchema.Tag.STUDYNAME]
    chapter_name = chapter_dict[PgnTagSchema.Tag.CHAPTERNAME]

    return event_value == (
        study_name + ": " + chapter_name
    )


def build_chapters_by_study(
    pgn_blocks: list[dict[str, Any]],
) -> dict[str, list[dict[str, Any]]]:
    chapters_by_study: dict[str, list[dict[str, Any]]] = {}
    current_study_id = None
    chapter_counter = 0

    for idx, block in enumerate(pgn_blocks):

        tag_fields = extract_tag_fields(block[PgnBlocksSchema.Struct.PGN_TAGS])

        chapter_url = None
        for key, val in tag_fields:
            if key == PgnTagSchema.Tag.CHAPTERURL:
                chapter_url = val
                break

        if chapter_url is None:
            raise ValueError(f"Missing {PgnTagSchema.Tag.CHAPTERURL} "
                             f"tag in block {idx}")

        study_id = extract_study_id_from_url(chapter_url)

        if study_id != current_study_id:
            current_study_id = study_id
            chapter_counter = 1
        else:
            chapter_counter += 1

        chapter_dict: dict[str, Any] = {}

        # TODO: Put these two passes in finalize_pgn_tags(chapter_dict).
        # Copy PGN tags
        # Complicated by Lichess setting "Event" if it was not set in
        # the original chapter on Lichess!
        # Pass 1: Copy all tags.
        for key, val in tag_fields:
            chapter_dict[key] = val

        # Pass 2: Determine which tags actually occurred.
        occurring_tags = set()
        for key, val in tag_fields:
            if (
                    key == PgnTagSchema.Tag.EVENT
                    and is_lichess_generated_event(chapter_dict)
            ):
                continue

            occurring_tags.add(key)

        for tag in PgnTagSchema.Tag.INTERPRETED_TAGS:
            if tag not in chapter_dict:
                chapter_dict[tag] = ""

        nonoccurring_tags = (
            set(PgnTagSchema.Tag.INTERPRETED_TAGS)
            - occurring_tags
        )

        chapter_dict[
            StudyInfoSchema.ChapterStruct.NONOCCURING_PGN_TAGS
        ] = sorted(nonoccurring_tags)


        # Canonical keys
        chapter_dict[StudyInfoSchema.ChapterStruct.NUMBER] = chapter_counter
        chapter_dict[StudyInfoSchema.ChapterStruct.PGN_BLOCK_INDEX] = idx

        # Copy keys from pgn_blocks
        chapter_dict[StudyInfoSchema.ChapterStruct.COMMENT] = (
            block[PgnBlocksSchema.Struct.COMMENT]
        )
        chapter_dict[StudyInfoSchema.ChapterStruct.HAS_MOVES] = (
            block[PgnBlocksSchema.Struct.HAS_MOVES]
        )
        chapter_dict[StudyInfoSchema.ChapterStruct.IS_ANNOTATED_CHAPTER] = (
            block[PgnBlocksSchema.Struct.IS_ANNOTATED_CHAPTER]
        )
        chapter_dict[StudyInfoSchema.ChapterStruct.CHAPTER_TYPE] = (
            block[PgnBlocksSchema.Struct.CHAPTER_TYPE]
        )
        chapter_dict[StudyInfoSchema.ChapterStruct.MAINLINE_NORMALIZED] = (
            block[PgnBlocksSchema.Struct.MAINLINE_NORMALIZED]
        )
        chapter_dict[StudyInfoSchema.ChapterStruct.MAINLINE_HASH] = (
            block[PgnBlocksSchema.Struct.MAINLINE_HASH]
        )

        chapters_by_study.setdefault(study_id, []).append(chapter_dict)

    return chapters_by_study


def expand_study_info(
        study_info_baby: list[dict[str, Any]],
        chapters_by_study: dict[str, list[dict[str, Any]]],
) -> list[dict[str, Any]]:
    # Load username.
    auth_root = load_auth()
    username = auth_root[AuthSchema.TopLevel.KEY][AuthSchema.Struct.USERNAME]

    # Load classification config.
    study_classification = load_study_classification()

    # Get clone_prefix for both normalize_name and is_clone_study.
    study_rules = study_classification[StudyClassificationSchema.TopLevel.STUDY_RULES]
    clone_prefix = study_rules[StudyClassificationSchema.Rules.CLONE_PREFIX]

    # The returned expanded study_info.
    expanded: list[dict[str, Any]] = []

    for baby in study_info_baby:
        chapters = chapters_by_study.get(
            baby[StudyInfoBabySchema.Struct.ID],
            []
        )

        annotated_study = any(
            ch[StudyInfoSchema.ChapterStruct.IS_ANNOTATED_CHAPTER]
            for ch in chapters
        )

        dbg("\nEvaluating study:", baby[StudyInfoBabySchema.Struct.ID],
            ascii(baby[StudyInfoBabySchema.Struct.NAME]))

        normalized_name = normalize_name(
            baby[StudyInfoBabySchema.Struct.NAME],
            clone_prefix,
            username,
        ).lower()

        study_entry = {
            StudyInfoSchema.Struct.ID: baby[StudyInfoBabySchema.Struct.ID],
            StudyInfoSchema.Struct.NAME: baby[StudyInfoBabySchema.Struct.NAME],
            StudyInfoSchema.Struct.OWNER: baby[StudyInfoBabySchema.Struct.OWNER],
            StudyInfoSchema.Struct.CREATED_AT: baby[StudyInfoBabySchema.Struct.CREATED_AT],
            StudyInfoSchema.Struct.UPDATED_AT: baby[StudyInfoBabySchema.Struct.UPDATED_AT],
            StudyInfoSchema.Struct.VISIBILITY: baby[StudyInfoBabySchema.Struct.VISIBILITY],
            StudyInfoSchema.Struct.IS_ANNOTATED_STUDY: annotated_study,
            StudyInfoSchema.Struct.IS_WIP_STUDY: is_wip_study(
                chapters,
                study_rules[StudyClassificationSchema.Rules.WIP_MARKERS],
            ),
            StudyInfoSchema.Struct.STUDY_TYPE: determine_study_type(
                normalized_name,
                study_classification,
            ),
            StudyInfoSchema.Struct.IS_CLONE_STUDY: is_clone_study(
                baby[StudyInfoBabySchema.Struct.NAME],
                clone_prefix,
            ),
            StudyInfoSchema.Struct.CHAPTERS: chapters,
        }

        expanded.append(study_entry)

    return expanded


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> None:
    try:
        check_cwd()

        # Load pgn_blocks.
        pgn_blocks_root = load_pgn_blocks()
        pgn_blocks = pgn_blocks_root[PgnBlocksSchema.TopLevel.KEY]

        # Build the chapters by study.
        chapters_by_study = build_chapters_by_study(
            pgn_blocks,
        )

        # Load the study_info_baby.
        study_info_baby_root = load_study_info_baby()
        study_info_baby = study_info_baby_root[StudyInfoBabySchema.TopLevel.KEY]

        # Expand study_info_baby_root with the information from
        # chapters_by_study.
        expanded = expand_study_info(
            study_info_baby,
            chapters_by_study,
        )

        # Create the new study info.
        study_info_root = {
            StudyInfoSchema.TopLevel.KEY: expanded
        }

        write_study_info(study_info_root)
        print(f"Wrote {study_info_path()}")

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) # pylint: disable=raise-missing-from


if __name__ == "__main__":
    main()
