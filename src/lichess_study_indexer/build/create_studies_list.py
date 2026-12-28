#!/usr/bin/env python3

"""
Create studies_list.json from collections.json.

Purpose:
    Generate the canonical list of study ids used by downstream
    pipeline stages.

Input:
    config/collections.json

Output:
    ir/studies_list.json
"""

from lichess_study_indexer.infrastructure.workspace import (
    check_cwd,
)

from lichess_study_indexer.infrastructure.repositories import (
    studies_list_path,
    load_collections,
    write_studies_list,
)

from lichess_study_indexer.config.schema_studies_list import (
    StudiesListSchema,
)

from lichess_study_indexer.config.schema_collections import (
    get_collections_study_ids_list,
)


def create_studies_list() -> None:
    collections_data = load_collections()
    study_ids = get_collections_study_ids_list(collections_data)

    data = {
        StudiesListSchema.TopLevel.KEY: [
            {
                StudiesListSchema.Struct.STUDY_ID: study_id,
            }
            for study_id in study_ids
        ]
    }

    write_studies_list(data)


def main() -> None:
    try:
        check_cwd()

        studies_list_file = studies_list_path()
        create_studies_list()

        print(f"Wrote {studies_list_file}")

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) # pylint: disable=raise-missing-from


if __name__ == "__main__":
    main()
