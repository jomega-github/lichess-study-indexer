#!/usr/bin/env python3

"""
Generate concept-based reference outputs for a selected run.

Reads:
    - concepts.json
    - collections.json
    - indentation.json
    - study_info_concepts.json
    - runs/<run_name>/studies_list_filtered.json

Writes:
    - runs/<run_name>/output/concept_index.md
    - runs/<run_name>/metrics/concept_metrics.md

The filtered studies list determines which studies are included.

The concept index groups alias hits by concept, collection,
study, and chapter. Studies belonging to multiple collections
appear under each applicable collection.

Concept metrics report concept coverage and alias usage for
the selected run.
"""

import argparse
import json
from pathlib import Path
from typing import Any

from lichess_study_indexer.infrastructure.workspace import (
    check_cwd,
)

from lichess_study_indexer.infrastructure.repositories import (
    load_collections,
    load_studies_list_filtered,
    load_study_info_concepts,
    load_indentation,
    load_concepts,
    concept_index_path,
    concept_metrics_path,
    load_runs,
    run_path,
)

from lichess_study_indexer.domain.concept_utils import (
    normalize_text,
    generate_alias_variants,
)

from lichess_study_indexer.domain.pgn_tag import (
    PgnTagSchema,
)

from lichess_study_indexer.domain.visibility import (
    Visibility,
)

from lichess_study_indexer.domain.sort_utils import (
    natural_sort_key,
)

from lichess_study_indexer.config.schema_collections import (
    CollectionsSchema,
)

from lichess_study_indexer.config.schema_study_info_concepts import (
    StudyInfoConceptsSchema,
)

from lichess_study_indexer.config.schema_indentation import (
    IndentationSchema,
)

from lichess_study_indexer.config.schema_concepts import (
    ConceptsSchema,
)

from lichess_study_indexer.config.schema_runs import (
    RunsSchema,
)

# Internal keys for function returned values.
CONCEPT_ALIASES = "aliases"
CONCEPT_ALIAS_HIT_LABEL = "alias_hit_label"
CONCEPT_STUDIES = "studies"

CONCEPT_HIT_STUDY = "study"
CONCEPT_HIT_CHAPTERS = "chapters"

# Internal strings for indentation.
INDENT_CONCEPT_HEADER = "concept_header"
INDENT_ALIASES = "aliases"
INDENT_APPEARS_IN = "appears_in"
INDENT_COLLECTION = "collection"
INDENT_STUDY = "study"
INDENT_STUDY_ATTR = "study_attr"
INDENT_CHAPTER = "chapter"
INDENT_CHAPTER_ATTR = "chapter_attr"


def build_indents(indentation: dict[str, Any]) -> dict[str, str]:
    levels = indentation[IndentationSchema.Struct.LEVELS]
    indent_char = indentation[IndentationSchema.Struct.INDENT_CHAR]
    space_after = indentation[IndentationSchema.Struct.INDENT_SPACE_AFTER]

    def indent(level_name: str) -> str:
        level = levels[level_name]
        if level == 0:
            return ""
        return indent_char * level + (" " * space_after)

    return {
        INDENT_CONCEPT_HEADER: indent("0"),
        INDENT_ALIASES: indent("0"),
        INDENT_APPEARS_IN: indent("0"),
        INDENT_COLLECTION: indent("0"),
        INDENT_STUDY: indent("1"),
        INDENT_STUDY_ATTR: indent("2"),
        INDENT_CHAPTER: indent("2"),
        INDENT_CHAPTER_ATTR: indent("3"),
    }


def build_concept_indexes(
    concepts_root: dict[str, Any]
) -> tuple[
    dict[str, dict[str, Any]], # concepts
    dict[str, str],            # alias_to_concept
    dict[str, str],            # variant_to_alias
]:
    concepts: dict[str, dict[str, Any]] = {}
    alias_to_concept: dict[str, str] = {}
    variant_to_alias: dict[str, str] = {}

    for entry in concepts_root[ConceptsSchema.TopLevel.KEY]:
        name = entry[ConceptsSchema.Struct.NAME]

        aliases = entry[ConceptsSchema.Struct.ALIASES]
        alias_hit_label = entry[ConceptsSchema.Struct.ALIAS_HIT_LABEL]

        normalized_aliases = sorted(normalize_text(a) for a in aliases)

        for alias in aliases:
            normalized_alias = normalize_text(alias)

            for variant in generate_alias_variants(alias):
                existing_alias = variant_to_alias.get(variant)

                if (
                        existing_alias is not None
                        and existing_alias != normalized_alias
                ):
                    raise ValueError(
                        f"Alias variant {variant!r} maps to both "
                        f"{existing_alias!r} and {normalized_alias!r}"
                    )

                alias_to_concept[variant] = name
                variant_to_alias[variant] = normalized_alias

        concepts[name] = {
            CONCEPT_ALIASES: normalized_aliases,
            CONCEPT_ALIAS_HIT_LABEL: alias_hit_label,
        }

    return concepts, alias_to_concept, variant_to_alias


# ------------------------------------------------------------
# Build concept -> study -> chapter mapping
#
# concept_hits[concept_name] = {
#     "studies": {
#         study_id: {
#             "study": study,
#             "chapters": [...]
#         }
#     }
# }
#
# Concept definitions are stored separately in concepts.
# ------------------------------------------------------------


def build_concept_hits(
        concepts: dict[str, dict[str, Any]],
        alias_to_concept: dict[str, str],
        study_info_concepts: list[dict[str, Any]],
        allowed_study_ids: set[str]
) -> dict[str, dict[str, Any]]:
    concept_hits = {}

    for cname in concepts:
        concept_hits[cname] = {
            CONCEPT_STUDIES: {},
        }

    for study in study_info_concepts:
        sid = study[StudyInfoConceptsSchema.Struct.ID]
        if sid not in allowed_study_ids:
            continue

        for chapter in study[StudyInfoConceptsSchema.Struct.CHAPTERS]:
            hits = chapter[StudyInfoConceptsSchema.ChapterStruct.ALIAS_HITS]
            if not hits:
                continue

            chapter_concepts = {
                alias_to_concept[alias]
                for alias in hits
                if alias in alias_to_concept
            }

            for cname in chapter_concepts:
                entry = concept_hits[cname][CONCEPT_STUDIES].setdefault(
                    sid,
                    {
                        CONCEPT_HIT_STUDY: study,
                        CONCEPT_HIT_CHAPTERS: [],
                    },
                )
                entry[CONCEPT_HIT_CHAPTERS].append(chapter)

    return concept_hits


def write_index(
        run_name: str,
        run: dict[str, Any],
        output_path: Path,
        concepts: dict[str, Any],
        concept_hits: dict[str, Any],
        alias_to_concept: dict[str, str],
        collections_by_name: dict[str, Any],
        indent: dict[str, str],
) -> None:
    include_collections = run[
        RunsSchema.Struct.INCLUDE_COLLECTIONS
    ]
    include_collection_types = run[
        RunsSchema.Struct.INCLUDE_COLLECTION_TYPES
    ]
    include_study_labels = run[
        RunsSchema.Struct.INCLUDE_STUDY_LABELS
    ]
    include_private = run[
        RunsSchema.Struct.INCLUDE_PRIVATE
    ]

    # Select collections in the order specified by the run.
    if include_collections:
        selected_collections = [
            collections_by_name[collection_name]
            for collection_name in include_collections
        ]
    else:
        selected_collections = list(collections_by_name.values())

    # Apply the optional collection-type filter.
    if include_collection_types:
        selected_collections = [
            collection
            for collection in selected_collections
            if collection[
                CollectionsSchema.CollectionStruct.TYPE
            ] in include_collection_types
        ]

    # Map each study ID to its collections in this run.
    collections_by_study_id = {}

    for collection in selected_collections:
        collection_name = collection[
            CollectionsSchema.CollectionStruct.COLLECTION_NAME
        ]

        study_ids = collection[
            CollectionsSchema.CollectionStruct.STUDY_IDS
        ]

        for study_id in study_ids:
            if study_id not in collections_by_study_id:
                collections_by_study_id[study_id] = []

            collections_by_study_id[study_id].append(
                collection_name
            )

    with output_path.open("w", encoding="utf-8") as f:

        f.write(f"# Concept Index for run {run_name}\n\n")

        f.write("Filters:  \n")
        f.write(f"include_collections: {include_collections}  \n")
        f.write(
            f"include_collection_types: {include_collection_types}  \n"
        )
        f.write(
            f"include_study_labels: {include_study_labels}  \n"
        )
        f.write(f"include_private: {str(include_private).lower()}\n\n")

        for cname in sorted(concepts.keys()):
            hits = concept_hits[cname][CONCEPT_STUDIES]
            if not hits:
                continue

            aliases = concepts[cname][CONCEPT_ALIASES]
            alias_hit_label = concepts[cname][CONCEPT_ALIAS_HIT_LABEL]

            f.write(
                f"{indent[INDENT_CONCEPT_HEADER]}"
                f"## Concept: {cname}\n\n"
            )

            f.write(
                f"{indent[INDENT_ALIASES]}"
                f"Aliases: {', '.join(aliases)}\n\n"
            )

            f.write(
                f"{indent[INDENT_APPEARS_IN]}"
                f"Appears In:\n\n"
            )

            sorted_study_ids = sorted(
                hits,
                key=lambda sid, hits=hits: natural_sort_key(
                    hits[sid][CONCEPT_HIT_STUDY][
                        StudyInfoConceptsSchema.Struct.NAME
                    ]
                ),
            )

            for sid in sorted_study_ids:
                study = hits[sid][CONCEPT_HIT_STUDY]
                chapters = hits[sid][CONCEPT_HIT_CHAPTERS]

                study_name = study[
                    StudyInfoConceptsSchema.Struct.NAME
                ]
                visibility = study[
                    StudyInfoConceptsSchema.Struct.VISIBILITY
                ]

                study_heading = "Study"

                if visibility == Visibility.PRIVATE:
                    study_heading += "[PRIVATE]"

                if len(include_study_labels) > 1:
                    study_type = study[
                        StudyInfoConceptsSchema.Struct.STUDY_TYPE
                    ]
                    study_heading += f"[{study_type}]"

                f.write(
                    f"{indent[INDENT_STUDY]}"
                    f"- {study_heading}: {study_name}\n"
                )

                collection_names = collections_by_study_id.get(
                    sid, []
                )

                if len(selected_collections) > 1:
                    f.write(
                        f"{indent[INDENT_STUDY_ATTR]}"
                        f"- collections: {', '.join(collection_names)}\n"
                    )

                study_url = f"https://lichess.org/study/{sid}"

                f.write(
                    f"{indent[INDENT_STUDY_ATTR]}"
                    f"- Study URL: {study_url}\n"
                )

                for ch in sorted(
                    chapters,
                    key=lambda chapter: chapter[
                        StudyInfoConceptsSchema.ChapterStruct.NUMBER
                    ],
                ):
                    f.write(
                        f"{indent[INDENT_CHAPTER]}"
                        f"- Chapter: "
                        f"{ch[PgnTagSchema.Tag.CHAPTERNAME]}\n"
                    )

                    f.write(
                        f"{indent[INDENT_CHAPTER_ATTR]}"
                        f"- Chapter URL: "
                        f"{ch[PgnTagSchema.Tag.CHAPTERURL]}\n"
                    )

                    chapter_aliases = ch[
                        StudyInfoConceptsSchema.ChapterStruct.ALIAS_HITS
                    ]

                    found_aliases = sorted(
                        alias
                        for alias in chapter_aliases
                        if alias_to_concept.get(alias) == cname
                    )

                    f.write(
                        f"{indent[INDENT_CHAPTER_ATTR]}"
                        f"- {alias_hit_label}: "
                        f"{', '.join(found_aliases)}\n"
                    )

                    f.write(
                        f"{indent[INDENT_CHAPTER_ATTR]}"
                        f"- All found aliases: "
                        f"{', '.join(sorted(chapter_aliases))}\n"
                    )

                f.write("\n")

            f.write("\n")


def write_concept_metrics(
    output_path: Path,
    concepts: dict[str, Any],
    concept_hits: dict[str, Any],
    variant_to_alias: dict[str, str],
) -> None:
    with output_path.open("w", encoding="utf-8") as f:

        f.write("# Concept Coverage Summary\n\n")

        summary_rows = []

        for cname in sorted(concepts.keys()):
            hits = concept_hits[cname][CONCEPT_STUDIES]
            study_count = len(hits)
            chapter_count = sum(
                len(hits[sid][CONCEPT_HIT_CHAPTERS])
                for sid in hits
            )
            summary_rows.append((cname, study_count, chapter_count))

        f.write("| Concept | Studies | Chapters |\n")
        f.write("|---------|---------|----------|\n")

        # Summary line (totals)
        total_study_hits = sum(sc for _, sc, _ in summary_rows)
        total_chapter_hits = sum(cc for _, _, cc in summary_rows)
        f.write(
            f"| **Concepts** | **{total_study_hits}** | "
            f"**{total_chapter_hits}** |\n"
        )

        for cname, study_count, chapter_count in summary_rows:
            f.write(f"| {cname} | {study_count} | {chapter_count} |\n")

        f.write("\n")

        unused_concepts = [
            c for c, sc, cc in summary_rows if sc == 0
        ]

        f.write("## Concepts With No Hits\n\n")
        if unused_concepts:
            for cname in unused_concepts:
                f.write(f"- {cname}\n")
        else:
            f.write("All concepts have at least one hit.\n")

        f.write("\n")

        # ------------------------------------------------------------
        # Alias Usage Summary
        # ------------------------------------------------------------
        f.write("# Alias Usage Summary\n\n")

        for cname in sorted(concepts.keys()):
            aliases = concepts[cname][CONCEPT_ALIASES]
            hits = concept_hits[cname][CONCEPT_STUDIES]

            alias_counts = {alias: 0 for alias in aliases}

            for entry in hits.values():
                for ch in entry[CONCEPT_HIT_CHAPTERS]:
                    for alias in ch[
                        StudyInfoConceptsSchema.ChapterStruct.ALIAS_HITS
                    ]:
                        original_alias = variant_to_alias.get(alias)

                        if original_alias in alias_counts:
                            alias_counts[original_alias] += 1

            f.write(f"## {cname}\n\n")
            f.write("| Alias | Hits |\n")
            f.write("|-------|------|\n")

            for alias in aliases:
                f.write(f"| {alias} | {alias_counts[alias]} |\n")

            f.write("\n")

            unused_aliases = [
                a for a, count in alias_counts.items() if count == 0
            ]

            f.write("### Aliases With No Hits\n")
            if unused_aliases:
                for a in unused_aliases:
                    f.write(f"- {a}\n")
            else:
                f.write("All aliases have at least one hit.\n")

            f.write("\n")


def get_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate the concept index for a run."
    )

    parser.add_argument(
        "--run",
        required=True,
        help="Name of the run.",
    )

    return parser.parse_args()


def write_concept_index_status(
        run_name: str,
        concept_index_generated: bool,
) -> None:
    status_path = (
        run_path(run_name) / "ir" / "concept_index_status.json"
    )

    status_path.parent.mkdir(parents=True, exist_ok=True)

    status = {
        "concept_index.md": (
            "generated" if concept_index_generated else "skipped"
        ),
        "concept_metrics.md": "generated",
    }

    with status_path.open("w", encoding="utf-8") as f:
        json.dump(status, f, indent=4)
        f.write("\n")

    print(f"Wrote {status_path}")


def main() -> None:
    args = get_args()
    run_name = args.run

    try:
        check_cwd()

        runs_root = load_runs()
        runs = runs_root[RunsSchema.TopLevel.KEY]

        run = None

        for candidate_run in runs:
            if candidate_run[RunsSchema.Struct.NAME] == run_name:
                run = candidate_run
                break

        if run is None:
            raise ValueError(f"Unknown run: {run_name}")


        collections_root = load_collections()
        collections = collections_root[
            CollectionsSchema.TopLevel.COLLECTIONS
        ]

        collections_by_name = {
            collection[
                CollectionsSchema.CollectionStruct.COLLECTION_NAME
            ]: collection
            for collection in collections
        }

        study_info_concepts_root = load_study_info_concepts()
        study_info_concepts = study_info_concepts_root[
            StudyInfoConceptsSchema.TopLevel.KEY
        ]

        allowed_study_ids = set(
            load_studies_list_filtered(run_name)
        )

        indentation_root = load_indentation()
        indentation = indentation_root[
            IndentationSchema.TopLevel.KEY
        ]

        concepts_root = load_concepts()

        concepts, alias_to_concept, variant_to_alias = build_concept_indexes(
            concepts_root
        )

        concept_hits = build_concept_hits(
            concepts,
            alias_to_concept,
            study_info_concepts,
            allowed_study_ids,
        )

        has_concept_hits = False

        for concept_data in concept_hits.values():
            if concept_data[CONCEPT_STUDIES]:
                has_concept_hits = True
                break

        if not has_concept_hits:
            print(
                f"WARNING: Run '{run_name}' has no concept hits. "
                "The concept index will be skipped."
            )

        indent = build_indents(indentation)

        concept_index_output_path = concept_index_path(run_name)
        concept_metrics_output_path = concept_metrics_path(run_name)

        if has_concept_hits:
            write_index(
                run_name,
                run,
                concept_index_output_path,
                concepts,
                concept_hits,
                alias_to_concept,
                collections_by_name,
                indent,
            )

            print(f"Wrote {concept_index_output_path}")

        elif concept_index_output_path.is_file():
            concept_index_output_path.unlink()
            print(
                f"Removed stale output: {concept_index_output_path}"
            )

        write_concept_metrics(
            concept_metrics_output_path,
            concepts,
            concept_hits,
            variant_to_alias,
        )
        print(f"Wrote {concept_metrics_output_path}")


        write_concept_index_status(
            run_name,
            has_concept_hits,
        )

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) # pylint: disable=raise-missing-from


if __name__ == "__main__":
    main()
