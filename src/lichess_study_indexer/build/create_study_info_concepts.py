#!/usr/bin/env python3

"""
Create study_info_concepts.json from study information,
PGN comments, and concept definitions.

This module builds normalized concept alias mappings,
matches concept aliases against chapter comment text,
and records alias hits within each chapter. The resulting
study_info_concepts intermediate representation extends
study_info with concept-reference information derived from
PGN comments.
"""

import re
from typing import Any

from lichess_study_indexer.config.workspace import (
    check_cwd,
)

from lichess_study_indexer.config.repositories import (
    load_study_info,
    load_pgn_blocks,
    concepts_path,
    load_concepts,
    study_info_concepts_path,
    write_study_info_concepts,
)

from lichess_study_indexer.config.schema_study_info import (
    StudyInfoSchema
)

from lichess_study_indexer.config.schema_pgn_blocks import (
    PgnBlocksSchema
)

from lichess_study_indexer.config.schema_concepts import (
    ConceptsSchema
)

from lichess_study_indexer.config.schema_study_info_concepts import (
    StudyInfoConceptsSchema,
)


# ---------------------------------------------------------------------------
# Normalization
# ---------------------------------------------------------------------------


def normalize_text(s: str) -> str:
    s = s.lower()
    s = s.replace("\u00a0", " ")
    s = s.replace("\u200b", "")
    s = s.replace("\u200c", "")
    s = s.replace("\u200d", "")
    s = s.replace("vs.", "vs")
    s = s.replace("versus", "vs")
    s = re.sub(r"\s+", " ", s)
    return s.strip()


# ---------------------------------------------------------------------------
# Alias variant generation
# ---------------------------------------------------------------------------


def generate_alias_variants(alias: str) -> set[str]:
    variants: set[str] = set()
    base = normalize_text(alias)
    variants.add(base)

    if "vs" in base:
        variants.add(base.replace("vs", "vs."))
        variants.add(base.replace("vs", "versus"))

    if "versus" in base:
        variants.add(base.replace("versus", "vs"))
        variants.add(base.replace("versus", "vs."))

    variants.add(base.replace(".", ""))
    variants.add(base.replace(",", ""))
    variants.add(base.replace(":", ""))

    variants = {normalize_text(v) for v in variants}
    return variants


# ---------------------------------------------------------------------------
# Load concepts -> alias_map_single
# ---------------------------------------------------------------------------


def load_alias_map_single(concepts_root: dict[str, Any]) -> dict[str, str]:
    entries = concepts_root[ConceptsSchema.TopLevel.KEY]
    alias_map: dict[str, set[str]] = {}

    for entry in entries:
        concept_name = entry[ConceptsSchema.Struct.NAME]
        if not concept_name:
            continue

        aliases = entry[ConceptsSchema.Struct.ALIASES]
        for alias in aliases:
            for variant in generate_alias_variants(alias):
                alias_map.setdefault(variant, set()).add(concept_name)

    # Collapse sets -> single concept (collision-free guarantee)
    alias_map_single = {
        alias: next(iter(concept_set))
        for alias, concept_set in alias_map.items()
    }

    return alias_map_single


# ---------------------------------------------------------------------------
# Build alias regex
# ---------------------------------------------------------------------------


def build_alias_regex(alias_map_single: dict[str, str]) -> re.Pattern:
    path = concepts_path()
    if not alias_map_single:
        raise RuntimeError(f"In {path}, no alias variants found.")

    # Prefer a match against a longer alias.
    aliases = sorted(
        alias_map_single.keys(),
        key=len,
        reverse=True,
    )

    pattern = r"\b(" + "|".join(re.escape(a) for a in aliases) + r")(?=[^a-zA-Z]|$)"

    return re.compile(pattern)


# ---------------------------------------------------------------------------
# Enrichment
# ---------------------------------------------------------------------------


def enrich_study_info(
    study_info: list[dict[str, Any]],
    pgn_blocks: list[dict[str, Any]],
    alias_regex: re.Pattern,
) -> list[dict[str, Any]]:
    """
    For each chapter:
      - normalize comment text
      - find alias hits
      - dedupe
      - sort alphabetically
      - store in chapter[StudyInfoConceptsSchema.ChapterStruct.ALIAS_HITS]
    """

    # Build a lookup: pgn_block_index -> normalized comment
    comment_lookup: dict[int, str] = {}
    for idx, block in enumerate(pgn_blocks):
        raw_comment = block[PgnBlocksSchema.Struct.COMMENT]
        comment_lookup[idx] = normalize_text(raw_comment)

    enriched: list[dict[str, Any]] = []

    for study in study_info:
        new_study = dict(study)
        new_study[StudyInfoConceptsSchema.Struct.CHAPTERS] = []

        for chapter in study[StudyInfoSchema.Struct.CHAPTERS]:
            idx = chapter[StudyInfoSchema.ChapterStruct.PGN_BLOCK_INDEX]
            comment_text = comment_lookup[idx]
            matches = alias_regex.findall(comment_text)
            unique_hits = sorted(set(matches))

            new_chapter = dict(chapter)

            new_chapter[
                StudyInfoConceptsSchema.ChapterStruct.ALIAS_HITS
            ] = unique_hits

            new_study[
                StudyInfoConceptsSchema.Struct.CHAPTERS
            ].append(new_chapter)

        enriched.append(new_study)

    return enriched


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> None:
    try:
        check_cwd()

        study_info_root = load_study_info()
        study_info = study_info_root[StudyInfoSchema.TopLevel.KEY]
        pgn_blocks_root = load_pgn_blocks()
        concepts_root = load_concepts()

        pgn_blocks = pgn_blocks_root[PgnBlocksSchema.TopLevel.KEY]

        alias_map_single = load_alias_map_single(concepts_root)
        alias_regex = build_alias_regex(alias_map_single)

        enriched = enrich_study_info(study_info, pgn_blocks, alias_regex)

        output_root = {
            StudyInfoConceptsSchema.TopLevel.KEY: enriched
        }

        write_study_info_concepts(output_root)
        print(f"Wrote {study_info_concepts_path()}")

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) # pylint: disable=raise-missing-from


if __name__ == "__main__":
    main()
