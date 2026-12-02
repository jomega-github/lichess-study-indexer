#!/usr/bin/env python3

"""
Generate concept-based reference outputs.

Purpose:
Build concept mappings from normalized alias hits found in
study_info_concepts and generate:
- concept_index.md, the public-facing concept reference.
- concept_metrics.md, the internal concept coverage and alias usage
  metrics report.

The script supports filtering by visibility, study type, collection
type, and collection membership, and can organize results by study or
by collection.
"""

import argparse
import re
from pathlib import Path
from typing import Any, Optional

from lichess_study_indexer.config.workspace import (
    check_cwd,
)

from lichess_study_indexer.config.repositories import (
    load_auth,
    collections_path,
    load_collections_path,
    load_study_classification,
    study_info_concepts_path,
    load_study_info_concepts_path,
    indentation_path,
    load_indentation_path,
    concepts_path,
    load_concepts_path,
    concept_index_path,
    concept_metrics_path,
    output_dir_path,
)

from lichess_study_indexer.config.schema_auth import (
    AuthSchema,
)

from lichess_study_indexer.config.schema_collections import (
    CollectionsSchema,
)

from lichess_study_indexer.config.schema_study_classification import (
    StudyClassificationSchema,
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

from lichess_study_indexer.config.schema_pgn_tag import (
    PgnTagSchema,
)

# Internal keys for functions returned value.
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


# ------------------------------------------------------------
# Normalization + alias variant generator (canonical)
# ------------------------------------------------------------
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


def make_indent_fn(indentation: dict[str, Any], show_collections: bool):
    levels = indentation[IndentationSchema.Struct.LEVELS]
    indent_char = indentation[IndentationSchema.Struct.INDENT_CHAR]
    space_after = indentation[IndentationSchema.Struct.INDENT_SPACE_AFTER]

    def indent(level_name: str) -> str:
        level = levels[level_name]
        if level == 0:
            return ""
        return indent_char * level + (" " * space_after)

    if show_collections:
        return {
            INDENT_CONCEPT_HEADER: indent("0"),
            "aliases": indent("0"),
            "appears_in": indent("0"),
            "collection": indent("0"),
            "study": indent("1"),
            "study_attr": indent("2"),
            "chapter": indent("2"),
            "chapter_attr": indent("3"),
        }
    return {
        INDENT_CONCEPT_HEADER: indent("0"),
        "aliases": indent("0"),
        "appears_in": indent("0"),
        "collection": "",
        "study": indent("0"),
        "study_attr": indent("1"),
        "chapter": indent("1"),
        "chapter_attr": indent("2"),
    }


# ------------------------------------------------------------
# Build concept indexes
# ------------------------------------------------------------
def build_concept_indexes(
    concepts_root: dict[str, Any]
) -> tuple[
    dict[str, dict[str, Any]], # concepts
    dict[str, str],            # alias_to_concept
]:
    concepts: dict[str, dict[str, Any]] = {}
    alias_to_concept: dict[str, str] = {}

    for entry in concepts_root[ConceptsSchema.TopLevel.KEY]:
        name = entry[ConceptsSchema.Struct.NAME]

        aliases = entry[ConceptsSchema.Struct.ALIASES]
        alias_hit_label = entry[ConceptsSchema.Struct.ALIAS_HIT_LABEL]

        normalized_aliases = sorted(normalize_text(a) for a in aliases)

        for alias in aliases:
            for variant in generate_alias_variants(alias):
                alias_to_concept[variant] = name

        concepts[name] = {
            CONCEPT_ALIASES: normalized_aliases,
            CONCEPT_ALIAS_HIT_LABEL: alias_hit_label,
        }

    return concepts, alias_to_concept


# ------------------------------------------------------------
# Build concept → study → chapter mapping
# The return value looks like this:
# concept_hits[concept_name] = {
#     "aliases": ...,
#     "alias_hit_label": ...,
#     "studies": {
#        study_id: {
#            "study": study,
#            "chapters": [...]
#        }
#    }
# }
# ------------------------------------------------------------
def build_concept_hits(
        concepts: dict[str, dict[str, Any]],
        alias_to_concept: dict[str, str],
        study_info_concepts: list[dict[str, Any]],
        allowed_study_ids: set[str]
):
    concept_hits = {}

    for cname, cdata in concepts.items():
        concept_hits[cname] = {
            CONCEPT_ALIASES: cdata[ConceptsSchema.Struct.ALIASES],
            CONCEPT_ALIAS_HIT_LABEL: cdata[ConceptsSchema.Struct.ALIAS_HIT_LABEL],
            CONCEPT_STUDIES: {}
        }

    for study in study_info_concepts:
        sid = study[StudyInfoConceptsSchema.Struct.ID]
        if sid not in allowed_study_ids:
            continue

        for chapter in study[StudyInfoConceptsSchema.Struct.CHAPTERS]:
            hits = chapter[StudyInfoConceptsSchema.ChapterStruct.ALIAS_HITS]
            if not hits:
                continue

            for alias in hits:
                if alias not in alias_to_concept:
                    continue

                cname = alias_to_concept[alias]
                entry = concept_hits[cname]["studies"].setdefault(
                    sid,
                    {CONCEPT_HIT_STUDY: study,
                     CONCEPT_HIT_CHAPTERS: []}
                )
                entry[CONCEPT_HIT_CHAPTERS].append(chapter)

    return concept_hits


def concept_study_name(hit_data: dict, sid: str) -> str:
    return hit_data[sid][CONCEPT_HIT_STUDY][
        StudyInfoConceptsSchema.Struct.NAME
    ].lower()


# ------------------------------------------------------------
# Write index
# ------------------------------------------------------------
def write_index(
        username: str,
        output_path: Path,
        concepts: dict[str, Any],
        concept_hits: dict[str, Any],
        allowed_collections: Optional[dict[str, Any]],
        indent: dict[str, str],
        show_visibility : bool,
        show_collections: bool,
) -> None:
    with output_path.open("w", encoding="utf-8") as f:

        f.write(f"# {username}'s Studies Index\n\n")

        for cname in sorted(concepts.keys()):
            hits = concept_hits[cname][CONCEPT_STUDIES]
            if not hits:
                continue

            aliases = concept_hits[cname][CONCEPT_ALIASES]
            alias_hit_label = concept_hits[cname][CONCEPT_ALIAS_HIT_LABEL]

            concept_aliases = set(
                concepts[cname][CONCEPT_ALIASES]
            )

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

            # ----------------------------------------------------
            # Collection mode
            # ----------------------------------------------------
            if show_collections:

                for collection_name, collection_data in sorted(
                        allowed_collections.items()
                ):

                    study_ids = collection_data[
                        CollectionsSchema.CollectionStruct.STUDY_IDS
                    ]

                    collection_studies = [
                        sid
                        for sid in study_ids
                        if sid in hits
                    ]

                    if not collection_studies:
                        continue

                    collection_type = collection_data[
                        CollectionsSchema.CollectionStruct.TYPE
                    ]

                    f.write(
                        f"{indent[INDENT_COLLECTION]}"
                        f"- Collection: {collection_name} "
                        f"({collection_type})\n"
                    )

                    for sid in sorted(
                        collection_studies,
                            key=lambda sid, hits=hits:
                            concept_study_name(hits, sid)
                    ):

                        study = hits[sid][CONCEPT_HIT_STUDY]

                        unique_chapters = {
                            ch[
                                PgnTagSchema.Tag.CHAPTERURL
                            ]: ch
                            for ch in hits[sid][CONCEPT_HIT_CHAPTERS]
                        }

                        chapters = list(unique_chapters.values())

                        study_url = (
                            f"https://lichess.org/study/"
                            f"{study[StudyInfoConceptsSchema.Struct.ID]}"
                        )

                        f.write(
                            f"{indent[INDENT_STUDY]}"
                            f"- Study: "
                            f"{study[StudyInfoConceptsSchema.Struct.NAME]}\n"
                        )

                        f.write(
                            f"{indent[INDENT_STUDY_ATTR]}"
                            f"- Study URL: {study_url}\n"
                        )

                        if show_visibility:
                            f.write(
                                f"{indent[INDENT_STUDY_ATTR]}"
                                f"- Visibility: "
                                f"{study[StudyInfoConceptsSchema.Struct.VISIBILITY]}\n"
                            )

                        for ch in sorted(
                            chapters,
                            key=lambda c:
                                c[StudyInfoConceptsSchema.ChapterStruct.NUMBER]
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

                            all_found_aliases = sorted(
                                ch[
                                    StudyInfoConceptsSchema.ChapterStruct.ALIAS_HITS
                                ]
                            )

                            found_aliases = sorted(
                                alias
                                for alias in ch[
                                    StudyInfoConceptsSchema.ChapterStruct.ALIAS_HITS
                                ]
                                if alias in concept_aliases
                            )

                            f.write(
                                f"{indent[INDENT_CHAPTER_ATTR]}"
                                f"- {alias_hit_label}: "
                                f"{', '.join(found_aliases)}\n"
                            )

                            f.write(
                                f"{indent[INDENT_CHAPTER_ATTR]}"
                                f"- All found aliases: "
                                f"{', '.join(all_found_aliases)}\n"
                            )

                        f.write("\n")

            # ----------------------------------------------------
            # Study mode
            # ----------------------------------------------------
            else:
                for sid in sorted(
                    hits.keys(),
                        key=lambda sid, hits=hits: concept_study_name(hits, sid)
                ):

                    study = hits[sid][CONCEPT_HIT_STUDY]

                    unique_chapters = {
                        ch[
                            PgnTagSchema.Tag.CHAPTERURL
                        ]: ch
                        for ch in hits[sid][CONCEPT_HIT_CHAPTERS]
                    }

                    chapters = list(unique_chapters.values())

                    study_url = (
                        f"https://lichess.org/study/"
                        f"{study[StudyInfoConceptsSchema.Struct.ID]}"
                    )

                    f.write(
                        f"{indent[INDENT_STUDY]}"
                        f"- Study: "
                        f"{study[StudyInfoConceptsSchema.Struct.NAME]}\n"
                    )

                    f.write(
                        f"{indent[INDENT_STUDY_ATTR]}"
                        f"- Study URL: {study_url}\n"
                    )

                    if show_visibility:
                        f.write(
                            f"{indent[INDENT_STUDY_ATTR]}"
                            f"- Visibility: "
                            f"{study[StudyInfoConceptsSchema.Struct.VISIBILITY]}\n"
                        )

                    for ch in sorted(
                        chapters,
                        key=lambda c:
                            c[StudyInfoConceptsSchema.ChapterStruct.NUMBER]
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

                        all_found_aliases = sorted(
                            ch[
                                StudyInfoConceptsSchema.ChapterStruct.ALIAS_HITS
                            ]
                        )

                        found_aliases = sorted(
                            alias
                            for alias in ch[
                                StudyInfoConceptsSchema.ChapterStruct.ALIAS_HITS
                            ]
                            if alias in concept_aliases
                        )

                        f.write(
                            f"{indent[INDENT_CHAPTER_ATTR]}"
                            f"- {alias_hit_label}: "
                            f"{', '.join(found_aliases)}\n"
                        )

                        f.write(
                            f"{indent[INDENT_CHAPTER_ATTR]}"
                            f"- All found aliases: "
                            f"{', '.join(all_found_aliases)}\n"
                        )

                    f.write("\n")

            f.write("\n")


# ------------------------------------------------------------
# Write concept metrics
# ------------------------------------------------------------
def write_concept_metrics(
    output_path: Path,
    concepts: dict[str, Any],
    concept_hits: dict[str, Any]
):
    with output_path.open("w", encoding="utf-8") as f:

        f.write("# Concept Coverage Summary\n\n")

        summary_rows = []

        for cname in sorted(concepts.keys()):
            hits = concept_hits[cname][CONCEPT_STUDIES]
            study_count = len(hits)
            chapter_count = sum(len(hits[sid][CONCEPT_HIT_CHAPTERS])
                                for sid in hits)
            summary_rows.append((cname, study_count, chapter_count))

        f.write("| Concept | Studies | Chapters |\n")
        f.write("|---------|---------|----------|\n")

        # Summary line (totals)
        total_study_hits = sum(sc for _, sc, _ in summary_rows)
        total_chapter_hits = sum(cc for _, _, cc in summary_rows)
        f.write(f"| **Concepts** | **{total_study_hits}** | **{total_chapter_hits}** |\n")

        for cname, study_count, chapter_count in summary_rows:
            f.write(f"| {cname} | {study_count} | {chapter_count} |\n")

        f.write("\n")

        unused_concepts = [c for c, sc, cc in summary_rows if sc == 0]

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

            for sid, entry in hits.items():
                for ch in entry[CONCEPT_HIT_CHAPTERS]:
                    for alias in ch[StudyInfoConceptsSchema.ChapterStruct.ALIAS_HITS]:
                        if alias in alias_counts:
                            alias_counts[alias] += 1

            f.write(f"## {cname}\n\n")
            f.write("| Alias | Hits |\n")
            f.write("|-------|------|\n")

            for alias in aliases:
                f.write(f"| {alias} | {alias_counts[alias]} |\n")

            f.write("\n")

            unused_aliases = [a for a, count in alias_counts.items() if count == 0]

            f.write("### Aliases With No Hits\n")
            if unused_aliases:
                for a in unused_aliases:
                    f.write(f"- {a}\n")
            else:
                f.write("All aliases have at least one hit.\n")

            f.write("\n")

def get_args():
    parser = argparse.ArgumentParser(
        description="Generate the concept index."
    )

    # Input files
    path = collections_path()
    parser.add_argument(
        "--collections",
        default=path,
        help=f"Path to {path.name}."
    )

    path = concepts_path()
    parser.add_argument(
        "--concepts",
        default=path,
        help=f"Path to {path.name}."
    )

    path = study_info_concepts_path()
    parser.add_argument(
        "--study_info",
        default=path,
        help=f"Path to {path.name}."
    )

    path = indentation_path()
    parser.add_argument(
        "--indentation",
        default=path,
        help=f"Path to {path.name}."
    )

    # Output directory
    parser.add_argument(
        "--output_dir",
        default=output_dir_path(),
        help="Directory where the concept index files will be written."
    )

    # Display options
    parser.add_argument(
        "--show_collections",
        action="store_true",
        help="Group studies by collection."
    )

    parser.add_argument(
        "--show_all_studies",
        action="store_true",
        help="Include PRIVATE studies."
    )

    # Type filtering
    parser.add_argument(
        "--include_types",
        nargs="*",
        help=(
            "Types to include. "
            "If --show_collections is specified, these are collection types. "
            "Otherwise they are study types."
        )
    )

    # Restrict to one collection
    parser.add_argument(
        "--only",
        dest="only_collection",
        help="Restrict output to a single collection."
    )

    return parser.parse_args()


# ------------------------------------------------------------
# Main
# ------------------------------------------------------------
def main():
    args = get_args()

    try:
        check_cwd()

        # Load username
        auth_root = load_auth()
        auth = auth_root[AuthSchema.TopLevel.KEY]
        username = auth[AuthSchema.Struct.USERNAME]

        collections_root = load_collections_path(Path(args.collections))
        collection_types = collections_root[
            CollectionsSchema.TopLevel.COLLECTION_TYPES
        ]
        collections = collections_root[CollectionsSchema.TopLevel.COLLECTIONS]
        valid_collection_types = {
            entry[CollectionsSchema.CollectionTypeStruct.TYPE]
            for entry in collection_types
        }
        collections_by_name = {
            collection[
                CollectionsSchema.CollectionStruct.COLLECTION_NAME
            ]: collection
            for collection in collections
        }

        study_classification = load_study_classification()
        study_rules = study_classification[
            StudyClassificationSchema.TopLevel.STUDY_RULES
        ]
        study_type_labels = study_rules[
            StudyClassificationSchema.Rules.STUDY_TYPE_LABELS
        ]
        valid_study_types = set(
            study_type_labels.values()
        )

        study_info_concepts_root = load_study_info_concepts_path(
            Path(args.study_info)
        )
        study_info_concepts = study_info_concepts_root[
            StudyInfoConceptsSchema.TopLevel.KEY
        ]

        indentation_root = load_indentation_path(Path(args.indentation))
        indentation = indentation_root[IndentationSchema.TopLevel.KEY]

        concepts_root = load_concepts_path(Path(args.concepts))

        if args.show_collections:
            valid_types = valid_collection_types
        else:
            valid_types = valid_study_types

        if args.include_types:
            invalid = sorted(
                t for t in args.include_types
                if t not in valid_types
            )

            if invalid:
                raise ValueError(
                    f"Invalid types: {', '.join(invalid)}. "
                    f"Valid types: {', '.join(sorted(valid_types))}"
                )

            include_types = set(args.include_types)

        else:
            include_types = set(valid_types)


        if args.show_all_studies:
            visible_study_ids = {
                study[StudyInfoConceptsSchema.Struct.ID]
                for study in study_info_concepts
            }
        else:
            visible_study_ids = {
                study[StudyInfoConceptsSchema.Struct.ID]
                for study in study_info_concepts
                if study[StudyInfoConceptsSchema.Struct.VISIBILITY] == "PUBLIC"
            }

        concepts, alias_to_concept = build_concept_indexes(concepts_root)

        if args.show_collections:
            allowed_collections = {
                name: collection
                for name, collection in collections_by_name.items()
                if collection[
                        CollectionsSchema.CollectionStruct.TYPE
                ] in include_types
            }

            allowed_study_ids = {
                study_id
                for collection in allowed_collections.values()
                for study_id in collection[
                        CollectionsSchema.CollectionStruct.STUDY_IDS
                ]
            }

            allowed_study_ids &= visible_study_ids

        else:
            allowed_study_ids = {
                study[StudyInfoConceptsSchema.Struct.ID]
                for study in study_info_concepts
                if (
                        study[StudyInfoConceptsSchema.Struct.STUDY_TYPE]
                        in include_types
                )
            }

            allowed_study_ids &= visible_study_ids

            allowed_collections = None

        concept_hits = build_concept_hits(
            concepts,
            alias_to_concept,
            study_info_concepts,
            allowed_study_ids
        )

        indent = make_indent_fn(indentation, args.show_collections)

        output_path = concept_index_path()
        write_index(
            username,
            output_path,
            concepts,
            concept_hits,
            allowed_collections,
            indent,
            args.show_all_studies,
            args.show_collections,
        )
        print(f"Wrote {output_path}")

        metrics_path = concept_metrics_path()
        write_concept_metrics(
            metrics_path,
            concepts,
            concept_hits
        )
        print(f"Wrote {metrics_path}")

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) # pylint: disable=raise-missing-from


if __name__ == "__main__":
    main()
