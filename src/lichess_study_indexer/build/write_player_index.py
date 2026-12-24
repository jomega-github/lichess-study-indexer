#!/usr/bin/env python3

"""
Generate player_index.md and opening_index.md.

Reads:
    - player_identity.json
    - opening_epd_map.json
    - study_info_concepts.json
    - runs/<run_name>/studies_list_filtered.json

Writes:
    - runs/<run_name>/output/player_index.md
    - runs/<run_name>/output/opening_index.md

This module generates the player and opening indexes.  Studies are
selected according to the specified run.  Games are classified by
opening and filtered according to chapter metadata.

Duplicate games are identified using mainline hashes and
assigned duplicate-group identifiers in the generated output.

"""

import re
import argparse
import json
from pathlib import Path
from typing import Any, Optional

from lichess_study_indexer.infrastructure.workspace import (
    check_cwd,
)

from lichess_study_indexer.infrastructure.repositories import (
    player_index_path,
    opening_index_path,
    load_player_identity,
    load_opening_epd_map,
    load_study_info_concepts,
    load_studies_list_filtered,
    load_runs,
    load_collections,
    run_path,
)

from lichess_study_indexer.domain.player_utils import (
    looks_like_player,
)

from lichess_study_indexer.config.schema_player_identity import (
    PlayerIdentitySchema,
)

from lichess_study_indexer.config.schema_study_info_concepts import (
    StudyInfoConceptsSchema
)

from lichess_study_indexer.config.schema_runs import (
    RunsSchema,
)

from lichess_study_indexer.config.schema_collections import (
    CollectionsSchema,
)

from lichess_study_indexer.build.opening_classifier_epd import (
    classify_opening_epd
)

from lichess_study_indexer.domain.pgn_tag import (
    PgnTagSchema,
)

from lichess_study_indexer.domain.chapter_type import (
    ChapterType,
)

from lichess_study_indexer.domain.visibility import (
    Visibility,
)

# Type alias.
IndexEntry = tuple[str, str, Optional[str], str]


def valid_date(date_str: str):
    if not isinstance(date_str, str):
        return None
    if date_str == "????.??.??":
        return None
    return date_str


def extract_last_name(name: str):
    """Extract last name for sorting."""
    name = name.strip()

    # Case 1: "Last, First"
    if "," in name:
        return name.split(",", 1)[0].strip().lower()

    # Case 2: "First Middle Last"
    if " " in name:
        return name.split()[-1].strip().lower()

    # Case 3: login name
    return name.lower()


def sort_key(entry):
    header, url, mainline_hash, _ = entry

    # Extract players again from header
    m = re.match(r".*?:\s*(.*?)\s*-\s*(.*?)(?:;|$)", header)
    if m:
        white_name = m.group(1).strip()
        black_name = m.group(2).strip()
    else:
        white_name = ""
        black_name = ""

    white_last = extract_last_name(white_name)
    black_last = extract_last_name(black_name)

    # Extract date (last semicolon-separated field)
    parts = header.split(";")
    date = parts[-1].strip() if len(parts) > 1 else ""

    return (
        white_last,
        white_name.lower(),
        black_last,
        black_name.lower(),
        date,
        mainline_hash or "",
        url
    )


def opening_sort_key(entry):
    header = entry[0]

    # Extract opening name (first semicolon-separated field)
    opening_name = header.split(";", 1)[0]

    # ECO is always the first token of opening_name
    parts = opening_name.split()
    eco = parts[0] if parts else ""

    return (eco, opening_name.lower(), header.lower())


def chapter_is_eligible(
        chapter: dict[str, Any],
        ignore_list: list[str],
        include_fragments: bool,
) -> bool:
    if not chapter[StudyInfoConceptsSchema.ChapterStruct.HAS_MOVES]:
        return False

    if (
            not include_fragments
            and chapter[StudyInfoConceptsSchema.ChapterStruct.CHAPTER_TYPE] == "game_fragment"
    ):
        return False

    white = chapter.get("White")
    black = chapter.get("Black")

    if white in ignore_list or black in ignore_list:
        return False

    if not white or not black:
        return False

    if (
            not looks_like_player(white)
            or not looks_like_player(black)
    ):
        return False

    return True


def build_hash_counts(
        study_info_concepts: list[dict[str, Any]],
        ignore_list: list[str],
        include_fragments: bool,
) -> dict[str, int]:
    hash_counts = {}

    for study in study_info_concepts:

        for chapter in study[StudyInfoConceptsSchema.Struct.CHAPTERS]:
            if not chapter_is_eligible(
                    chapter,
                    ignore_list,
                    include_fragments,
            ):
                continue

            mainline_hash = chapter[
                StudyInfoConceptsSchema.ChapterStruct.MAINLINE_HASH
            ]
            if mainline_hash:
                hash_counts[mainline_hash] = (
                    hash_counts.get(mainline_hash, 0) + 1
                )

    return hash_counts


def build_duplicate_groups(
        hash_counts: dict[str, int],
) -> tuple[dict[str, int], int]:
    dup_group = {}
    group_id = 1

    for h, count in hash_counts.items():
        if count > 1:
            dup_group[h] = group_id
            group_id += 1

    max_group = group_id - 1

    return dup_group, max_group


def determine_prefix(
        chapter: dict[str, Any],
) -> Optional[str]:
    ctype = chapter[StudyInfoConceptsSchema.ChapterStruct.CHAPTER_TYPE]

    prefix = ChapterType.DISPLAY_PREFIX.get(ctype)
    if prefix is None:
        return None

    annotated = chapter[
        StudyInfoConceptsSchema.ChapterStruct.IS_ANNOTATED_CHAPTER
    ]
    if annotated and ctype in (
            ChapterType.GAME,
            ChapterType.GAME_FRAGMENT,
    ):
        prefix = prefix + "*"

    return prefix


# pylint: disable=too-many-arguments
# pylint: disable=too-many-positional-arguments
def build_player_header(
        prefix: str,
        white: str,
        black: str,
        site: Optional[str],
        date: Optional[str],
        result: Optional[str],
        eco: Optional[str],
        opening_name: Optional[str],
        include_opening: bool,
        group: Optional[int],
) -> str:
    parts = [f"{prefix}: {white} - {black}"]

    if site:
        parts.append(site)
    if date:
        parts.append(date)
    if result:
        parts.append(result)
    if eco:
        parts.append(eco)
    if include_opening and opening_name:
        parts.append(opening_name)

    header = "; ".join(parts)

    if group:
        header = header + f" (dup #{group})"

    return header


# pylint: disable=too-many-arguments
# pylint: disable=too-many-positional-arguments
def build_opening_header(
        prefix: str,
        white: str,
        black: str,
        site: Optional[str],
        date: Optional[str],
        result: Optional[str],
        eco: Optional[str],
        opening_name: Optional[str],
        group: Optional[int],
) -> str:
    if opening_name:
        # opening_name already contains ECO, so do NOT prepend eco
        opening_header = f"{opening_name}; {prefix}: {white} - {black}"
    else:
        # fallback: no opening name, so use ECO alone
        opening_header = f"{eco}; {prefix}: {white} - {black}"

    if site:
        opening_header += f"; {site}"
    if date:
        opening_header += f"; {date}"
    if result:
        opening_header += f"; {result}"

    if group:
        opening_header += f" (dup #{group})"

    return opening_header


# pylint: disable=too-many-locals
def build_index_entries(
        study_info_concepts: list[dict[str, Any]],
        ignore_list: list[str],
        opening_db: dict[str, str],
        dup_group: dict[str, int],
        include_fragments: bool,
        include_opening: bool,
) -> tuple[list[tuple], list[tuple]]:
    player_entries = []
    opening_entries = []

    for study in study_info_concepts:

        study_id = study[
            StudyInfoConceptsSchema.Struct.ID
        ]

        for chapter in study[StudyInfoConceptsSchema.Struct.CHAPTERS]:
            if not chapter_is_eligible(
                    chapter,
                    ignore_list,
                    include_fragments,
            ):
                continue

            white = chapter.get("White")
            black = chapter.get("Black")
            chapter_url = chapter[
                PgnTagSchema.Tag.CHAPTERURL
            ]
            site = chapter.get("Site")
            date = valid_date(chapter.get("Date"))

            prefix = determine_prefix(chapter)
            if prefix is None:
                continue

            # Opening classification
            moves_str = chapter[
                StudyInfoConceptsSchema.ChapterStruct.MAINLINE_NORMALIZED
            ]

            initial_fen = chapter.get("FEN")
            opening_name, _ = classify_opening_epd(
                moves_str,
                opening_db,
                chapter_url,
                initial_fen
            )

            # ECO extraction from opening name
            eco = None
            if opening_name:
                eco = opening_name.split()[0]  # ECO always first token

            # ------------------------------------------------------------
            # Build PLAYER INDEX header
            # ------------------------------------------------------------
            result = chapter.get("Result")
            mainline_hash = chapter[
                StudyInfoConceptsSchema.ChapterStruct.MAINLINE_HASH
            ]
            group = dup_group.get(mainline_hash)
            header = build_player_header(
                prefix,
                white,
                black,
                site,
                date,
                result,
                eco,
                opening_name,
                include_opening,
                group,
            )
            player_entries.append(
                (header, chapter_url, mainline_hash, study_id)
            )

            # ------------------------------------------------------------
            # Build OPENING INDEX header
            # ------------------------------------------------------------
            opening_header = build_opening_header(
                prefix,
                white,
                black,
                site,
                date,
                result,
                eco,
                opening_name,
                group,
            )
            opening_entries.append(
                (opening_header, chapter_url, mainline_hash, study_id)
            )

    # Sort both indexes
    player_entries.sort(key=sort_key)
    opening_entries.sort(key=opening_sort_key)

    print(f"player_entries={len(player_entries)}")
    print(f"opening_entries={len(opening_entries)}")

    return player_entries, opening_entries


def write_player_index(
        player_entries: list[IndexEntry],
        player_index_file: Path,
        max_group: int,
        run_name: str,
        run: dict[str, Any],
        studies_by_id: dict[str, dict[str, Any]],
        collections_by_study_id: dict[str, list[str]],
        selected_collection_count: int,
) -> None:
    with player_index_file.open("w", encoding="utf-8") as f:
        f.write(f"# Player Index for run {run_name}\n\n")

        f.write("Filters:  \n")
        f.write(
            f"include_collections: "
            f"{run[RunsSchema.Struct.INCLUDE_COLLECTIONS]}  \n"
        )
        f.write(
            f"include_collection_types: "
            f"{run[RunsSchema.Struct.INCLUDE_COLLECTION_TYPES]}  \n"
        )
        f.write(
            f"include_study_labels: "
            f"{run[RunsSchema.Struct.INCLUDE_STUDY_LABELS]}  \n"
        )
        f.write(
            f"include_private: "
            f"{str(run[RunsSchema.Struct.INCLUDE_PRIVATE]).lower()}\n\n"
        )

        f.write("Note: A \"*\" indicates that the game is annotated.\n\n")
        f.write("Note: \"(dup #N)\" indicates the group number of games "
                "that appear in multiple chapters.\n")
        f.write("Groups are determined by mainline moves, White player "
                "name, Black player name,\n")
        f.write("Site, and Date.\n")
        f.write(f"There are currently {max_group} groups.\n\n")
        for header, url, _, study_id in player_entries:
            f.write(f"{header}; {url}\n")

            study = studies_by_id[study_id]

            study_heading = "Study"

            visibility = study[
                StudyInfoConceptsSchema.Struct.VISIBILITY
            ]

            if visibility == Visibility.PRIVATE:
                study_heading += "[PRIVATE]"

            include_study_labels = run[
                RunsSchema.Struct.INCLUDE_STUDY_LABELS
            ]

            if len(include_study_labels) > 1:
                study_type = study[
                    StudyInfoConceptsSchema.Struct.STUDY_TYPE
                ]
                study_heading += f"[{study_type}]"

            if study_heading != "Study":
                f.write(f"{study_heading}\n")

            if selected_collection_count > 1:
                collection_names = collections_by_study_id[study_id]
                f.write(
                    f"collections: {', '.join(collection_names)}\n"
                )

            f.write("\n")

def write_opening_index(
        opening_entries: list[IndexEntry],
        opening_index_file: Path,
        max_group: int,
        run_name: str,
        run: dict[str, Any],
        studies_by_id: dict[str, dict[str, Any]],
        collections_by_study_id: dict[str, list[str]],
        selected_collection_count: int,
) -> None:
    with opening_index_file.open("w", encoding="utf-8") as f:
        f.write(f"# Opening Index for run {run_name}\n\n")

        f.write("Filters:  \n")
        f.write(
            f"include_collections: "
            f"{run[RunsSchema.Struct.INCLUDE_COLLECTIONS]}  \n"
        )
        f.write(
            f"include_collection_types: "
            f"{run[RunsSchema.Struct.INCLUDE_COLLECTION_TYPES]}  \n"
        )
        f.write(
            f"include_study_labels: "
            f"{run[RunsSchema.Struct.INCLUDE_STUDY_LABELS]}  \n"
        )
        f.write(
            f"include_private: "
            f"{str(run[RunsSchema.Struct.INCLUDE_PRIVATE]).lower()}\n\n"
        )

        f.write("Note: A \"*\" indicates that the game is annotated.\n\n")
        f.write("Note: \"(dup #N)\" indicates the group number of games "
                "that appear in multiple chapters.\n")
        f.write("Groups are determined by mainline moves, White player "
                "name, Black player name,\n")
        f.write("Site, and Date.\n")
        f.write(f"There are currently {max_group} groups.\n\n")
        f.write("Sorted by ECO + opening name.\n\n")
        for header, url, _, study_id in opening_entries:
            f.write(f"{header}; {url}\n")

            study = studies_by_id[study_id]

            study_heading = "Study"

            visibility = study[
                StudyInfoConceptsSchema.Struct.VISIBILITY
            ]

            if visibility == Visibility.PRIVATE:
                study_heading += "[PRIVATE]"

            include_study_labels = run[
                RunsSchema.Struct.INCLUDE_STUDY_LABELS
            ]

            if len(include_study_labels) > 1:
                study_type = study[
                    StudyInfoConceptsSchema.Struct.STUDY_TYPE
                ]
                study_heading += f"[{study_type}]"

            if study_heading != "Study":
                f.write(f"{study_heading}\n")

            if selected_collection_count > 1:
                collection_names = collections_by_study_id[study_id]
                f.write(
                    f"collections: {', '.join(collection_names)}\n"
                )

            f.write("\n")


def get_args():
    parser = argparse.ArgumentParser(
        description="Write the player index."
    )
    parser.add_argument(
        "--include-fragments",
        action="store_true",
        help="Include game fragments in the player index"
    )
    parser.add_argument(
        "--include_opening",
        action="store_true",
        help="Include opening name in player index (default: ECO only)"
    )
    parser.add_argument(
        "--run",
        required=True,
        help="Name of the run.",
    )
    return parser.parse_args()


def write_player_index_status(
        run_name: str,
        player_generated: bool,
        opening_generated: bool,
) -> None:
    status_path = (
        run_path(run_name) / "ir" / "player_index_status.json"
    )

    status_path.parent.mkdir(parents=True, exist_ok=True)

    status = {
        "player_index.md": (
            "generated" if player_generated else "skipped"
        ),
        "opening_index.md": (
            "generated" if opening_generated else "skipped"
        ),
    }

    with status_path.open("w", encoding="utf-8") as f:
        json.dump(status, f, indent=4)
        f.write("\n")

    print(f"Wrote {status_path}")


def get_selected_collection_memberships(run):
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

    include_collections = run[
        RunsSchema.Struct.INCLUDE_COLLECTIONS
    ]
    include_collection_types = run[
        RunsSchema.Struct.INCLUDE_COLLECTION_TYPES
    ]

    # Select collections in run order.
    if include_collections:
        selected_collections = [
            collections_by_name[collection_name]
            for collection_name in include_collections
        ]
    else:
        selected_collections = collections

    # Apply the optional collection-type filter.
    if include_collection_types:
        selected_collections = [
            collection
            for collection in selected_collections
            if collection[
                CollectionsSchema.CollectionStruct.TYPE
            ] in include_collection_types
        ]

    # Build study-to-collection membership mapping.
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

    return collections_by_study_id, len(selected_collections)


# pylint: disable=too-many-locals
def main():
    try:
        check_cwd()

        # Parse the arguments.
        args = get_args()
        include_fragments = args.include_fragments
        include_opening = args.include_opening
        run_name = args.run

        runs_root = load_runs()
        runs = runs_root[RunsSchema.TopLevel.KEY]

        run = None

        for candidate_run in runs:
            if candidate_run[RunsSchema.Struct.NAME] == run_name:
                run = candidate_run
                break

        if run is None:
            raise ValueError(f"Unknown run: {run_name}")

        collections_by_study_id, selected_collection_count = (
            get_selected_collection_memberships(run)
        )

        # Load ignore list.
        identity_root = load_player_identity()
        identity = identity_root[PlayerIdentitySchema.TopLevel.KEY]
        ignore_list = identity[PlayerIdentitySchema.Struct.IGNORE]

        # Load opening DB.
        opening_db = load_opening_epd_map()

        # Load study_info.
        study_info_concepts_root = load_study_info_concepts()
        study_info_concepts = study_info_concepts_root[
            StudyInfoConceptsSchema.TopLevel.KEY
        ]
        filtered_study_ids = set(
            load_studies_list_filtered(run_name)
        )
        filtered_studies = [
            study
            for study in study_info_concepts
            if (
                study[StudyInfoConceptsSchema.Struct.ID]
                in filtered_study_ids
            )
        ]

        studies_by_id = {
            study[StudyInfoConceptsSchema.Struct.ID]: study
            for study in filtered_studies
        }

        # Set output paths.
        player_index_file = player_index_path(run_name)
        opening_index_file = opening_index_path(run_name)

        hash_counts = build_hash_counts(
            filtered_studies,
            ignore_list,
            include_fragments)

        dup_group, max_group = build_duplicate_groups(hash_counts)

        player_entries, opening_entries = build_index_entries(
            filtered_studies,
            ignore_list,
            opening_db,
            dup_group,
            include_fragments,
            include_opening,
            )

        if not player_entries:
            print(
                f"WARNING: Run '{run_name}' has no eligible "
                "games for the player index."
            )

        if not opening_entries:
            print(
                f"WARNING: Run '{run_name}' has no eligible "
                "games for the opening index."
            )

        if player_entries:
            write_player_index(
                player_entries,
                player_index_file,
                max_group,
                run_name,
                run,
                studies_by_id,
                collections_by_study_id,
                selected_collection_count,
            )
            print(f"Wrote {player_index_file}")
        elif player_index_file.is_file():
            player_index_file.unlink()
            print(f"Removed stale output: {player_index_file}")

        if opening_entries:
            write_opening_index(
                opening_entries,
                opening_index_file,
                max_group,
                run_name,
                run,
                studies_by_id,
                collections_by_study_id,
                selected_collection_count,
            )
            print(f"Wrote {opening_index_file}")
        elif opening_index_file.is_file():
            opening_index_file.unlink()
            print(f"Removed stale output: {opening_index_file}")

        write_player_index_status(
            run_name,
            bool(player_entries),
            bool(opening_entries),
        )

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) # pylint: disable=raise-missing-from


if __name__ == "__main__":
    main()
