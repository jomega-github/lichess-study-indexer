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
    load_study_info_baby,
    toc_path,
)

from lichess_study_indexer.config.schema_collections import (
    CollectionsSchema,
)

from lichess_study_indexer.config.schema_study_info_baby import (
    StudyInfoBabySchema,
)

from lichess_study_indexer.domain.visibility import (
    Visibility,
)


# pylint: disable=too-many-locals
def write_toc(
    run_name: str,
    filtered_study_ids: list[str],
    collections: list[dict[str, Any]],
    studies: list[dict[str, Any]],
) -> None:
    path = toc_path(run_name)

    filtered_ids = set(filtered_study_ids)

    studies_by_id = {
        study[StudyInfoBabySchema.Struct.ID]: study
        for study in studies
    }

    sorted_collections = sorted(
        collections,
        key=lambda collection: collection[
            CollectionsSchema.CollectionStruct.COLLECTION_NAME
        ],
    )

    with path.open("w", encoding="utf-8") as f:
        f.write(f"# Studies Table of Contents for run {run_name}\n\n")

        for collection in sorted_collections:
            collection_name = collection[
                CollectionsSchema.CollectionStruct.COLLECTION_NAME
            ]

            study_ids = collection[
                CollectionsSchema.CollectionStruct.STUDY_IDS
            ]

            included_study_ids = [
                study_id
                for study_id in study_ids
                if study_id in filtered_ids
            ]

            if not included_study_ids:
                continue

            f.write(f"## Collection: {collection_name}\n")

            for study_id in included_study_ids:
                study = studies_by_id[study_id]

                study_name = study[
                    StudyInfoBabySchema.Struct.NAME
                ]

                visibility = study[
                    StudyInfoBabySchema.Struct.VISIBILITY
                ]

                if visibility == Visibility.PRIVATE:
                    f.write(f"Study[private]: {study_name}\n")
                else:
                    f.write(f"Study: {study_name}\n")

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

        filtered_study_ids = load_studies_list_filtered(run_name)

        collections_root = load_collections()
        collections = collections_root[
            CollectionsSchema.TopLevel.COLLECTIONS
        ]

        study_info_baby_root = load_study_info_baby()
        studies = study_info_baby_root[
            StudyInfoBabySchema.TopLevel.KEY
        ]

        write_toc(
            run_name,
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
