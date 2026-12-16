#!/usr/bin/env python3

"""
If collections.json does not exist, this module creates an
initial file containing a default collection that references
all studies from owned_studies_list.json.
"""

from lichess_study_indexer.infrastructure.workspace import (
    check_cwd,
)

from lichess_study_indexer.infrastructure.repositories import (
    collections_path,
    owned_studies_list_path,
    load_owned_studies_list,
    write_collections,
)

from lichess_study_indexer.config.schema_collections import (
    CollectionsSchema,
)

from lichess_study_indexer.config.schema_study_records import (
    get_study_records_study_ids_list,
)


def main() -> None:
    try:
        check_cwd()

        collections_file = collections_path()
        owned_studies_list_file = owned_studies_list_path()

        if collections_file.exists():
            print(f"{collections_file} found.")
            return

        print(
            f"{collections_file} not found. "
            f"Creating it from {owned_studies_list_file}."
        )

        raw = load_owned_studies_list()
        ids = get_study_records_study_ids_list(raw)

        if len(ids) == 0:
            raise RuntimeError(
                f"{owned_studies_list_file} contains no studies. "
                f"Cannot create {collections_file}."
            )

        data = {
            CollectionsSchema.TopLevel.COLLECTION_TYPES: [
                {
                    CollectionsSchema.CollectionTypeStruct.TYPE:
                        "collection",

                    CollectionsSchema.CollectionTypeStruct.DISPLAY_IN_TOC:
                        True,
                }
            ],

            CollectionsSchema.TopLevel.COLLECTIONS: [
                {
                    CollectionsSchema.CollectionStruct.COLLECTION_NAME:
                        "My Studies",

                    CollectionsSchema.CollectionStruct.TYPE:
                        "collection",

                    CollectionsSchema.CollectionStruct.STUDY_IDS:
                        ids,

                    CollectionsSchema.CollectionStruct.COMMENT:
                        None,
                }
            ],
        }

        write_collections(data)

        print(f"Wrote {collections_file}")
        return


    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) # pylint: disable=raise-missing-from


if __name__ == "__main__":
    main()
