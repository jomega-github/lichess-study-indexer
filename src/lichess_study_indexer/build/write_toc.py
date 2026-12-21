#!/usr/bin/env python3

"""
Generate the table of contents for a selected run.

Reads:
    - collections.json
    - study_info_baby.json
    - runs/<run_name>/studies_list_filtered.json

Writes:
    - runs/<run_name>/output/toc.md

The filtered studies list determines which studies appear.
Collections are sorted alphabetically, and studies retain
their order within each collection.

A study may appear in multiple collections.
Private studies are identified in the output.
"""

import argparse

from typing import Any

from lichess_study_indexer.infrastructure.workspace import (
    check_cwd,
)

from lichess_study_indexer.infrastructure.repositories import (
    load_collections,
    load_studies_list_filtered,
    load_study_info,
    toc_path,
    load_runs,
)

from lichess_study_indexer.config.schema_collections import (
    CollectionsSchema,
)

from lichess_study_indexer.config.schema_study_info import (
    StudyInfoSchema,
)

from lichess_study_indexer.config.schema_runs import (
    RunsSchema,
)

from lichess_study_indexer.domain.visibility import (
    Visibility,
)

from lichess_study_indexer.domain.sort_utils import (
    natural_sort_key,
)

# pylint: disable=too-many-locals
def write_toc(
    run_name: str,
    run: dict[str, Any],
    filtered_study_ids: list[str],
    collections: list[dict[str, Any]],
    studies: list[dict[str, Any]],
) -> None:
    path = toc_path(run_name)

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

    studies_by_id = {
        study[StudyInfoSchema.Struct.ID]: study
        for study in studies
    }

    # Determine which collections participate in this run.
    if include_collections:
        selected_collections = [
            collection
            for collection_name in include_collections
            for collection in collections
            if collection[
                CollectionsSchema.CollectionStruct.COLLECTION_NAME
            ] == collection_name
        ]
    else:
        selected_collections = collections

    if include_collection_types:
        selected_collections = [
            collection
            for collection in selected_collections
            if collection[
                CollectionsSchema.CollectionStruct.TYPE
            ] in include_collection_types
        ]

    # Build the collection memberships for each selected study.
    collections_by_study_id = {
        study_id: []
        for study_id in filtered_study_ids
    }

    for collection in selected_collections:
        collection_name = collection[
            CollectionsSchema.CollectionStruct.COLLECTION_NAME
        ]

        for study_id in collection[
                CollectionsSchema.CollectionStruct.STUDY_IDS]:
            if study_id in collections_by_study_id:
                collections_by_study_id[study_id].append(
                    collection_name
                )

    # Sort studies naturally by name.
    sorted_study_ids = sorted(
        filtered_study_ids,
        key=lambda study_id: natural_sort_key(
            studies_by_id[study_id][
                StudyInfoSchema.Struct.NAME
            ]
        ),
    )

    with path.open("w", encoding="utf-8") as f:
        f.write(
            f"# Studies Table of Contents for run {run_name}\n\n"
        )

        f.write("Filters:  \n")
        f.write(f"include_collections: {include_collections}  \n")
        f.write(
            f"include_collection_types: {include_collection_types}  \n"
        )
        f.write(
            f"include_study_labels: {include_study_labels}  \n"
        )
        f.write(f"include_private: {str(include_private).lower()}\n\n")

        for study_id in sorted_study_ids:
            study = studies_by_id[study_id]

            study_name = study[
                StudyInfoSchema.Struct.NAME
            ]
            visibility = study[
                StudyInfoSchema.Struct.VISIBILITY
            ]
            study_type = study[
                StudyInfoSchema.Struct.STUDY_TYPE
            ]

            study_heading = "Study"

            if visibility == Visibility.PRIVATE:
                study_heading += "[PRIVATE]"

            if len(include_study_labels) > 1:
                study_heading += f"[{study_type}]"

            f.write(f"{study_heading}: {study_name}\n")

            collection_names = collections_by_study_id[study_id]

            if len(selected_collections) > 1:
                f.write(
                    f"collections: {', '.join(collection_names)}\n"
                )

            study_url = f"https://lichess.org/study/{study_id}"
            f.write(f"Study URL: {study_url}\n\n")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate the table of contents for a run."
    )

    parser.add_argument(
        "--run",
        required=True,
        help="Name of the run.",
    )

    args = parser.parse_args()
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

        run = next(
            (
                run
                for run in runs
                if run[RunsSchema.Struct.NAME] == run_name
            ),
            None,
        )

        if run is None:
            raise ValueError(f"Unknown run: {run_name}")

        filtered_study_ids = load_studies_list_filtered(run_name)

        collections_root = load_collections()
        collections = collections_root[
            CollectionsSchema.TopLevel.COLLECTIONS
        ]

        study_info_root = load_study_info()
        studies = study_info_root[
            StudyInfoSchema.TopLevel.KEY
        ]

        write_toc(
            run_name,
            run,
            filtered_study_ids,
            collections,
            studies,
        )

        print(f"Wrote {toc_path(run_name)}")

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
