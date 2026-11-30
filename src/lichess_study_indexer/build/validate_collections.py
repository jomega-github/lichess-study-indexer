#!/usr/bin/env python3

"""
Create and validate collections.json.

Reads:
    - study_info_baby.json
    - collections.json (if present)

Writes:
    - collections.json (if missing)

If collections.json does not exist, this module creates an
initial file containing a default collection that references
all studies from study_info_baby.json.

If collections.json exists, this module validates its
structure, invariants, and cross-file references against
study_info_baby.json.
"""

from pathlib import Path
from typing import Any

from lichess_study_indexer.config.workspace import (
    check_cwd,
)

from lichess_study_indexer.config.schema_collections import (
    CollectionsSchema,
)

from lichess_study_indexer.config.schema_study_info_baby import (
    StudyInfoBabySchema,
)

from lichess_study_indexer.config.repositories import (
    load_collections,
    load_study_info_baby,
    study_info_baby_path,
    collections_path,
    write_collections,
)

from lichess_study_indexer.config.validation import (
    validate_string,
    validate_type,
    validate_list_of_objects,
    validate_keys,
)


def validate_structure(root: dict[str, Any], path: Path) -> None:
    validate_type(root, dict, "root object", path)

    validate_keys(
        root,
        CollectionsSchema.TopLevel.REQUIRED_KEYS,
        CollectionsSchema.TopLevel.OPTIONAL_KEYS,
        CollectionsSchema.TopLevel.KEY_TYPES,
        "collections",
        path,
    )

    types_key = CollectionsSchema.TopLevel.COLLECTION_TYPES
    collection_types = root[types_key]
    validate_list_of_objects(
        collection_types,
        CollectionsSchema.CollectionTypeStruct.REQUIRED_KEYS,
        CollectionsSchema.CollectionTypeStruct.OPTIONAL_KEYS,
        CollectionsSchema.CollectionTypeStruct.KEY_TYPES,
        "collection type",
        path,
    )

    collections_key = CollectionsSchema.TopLevel.COLLECTIONS
    collections = root[collections_key]
    validate_list_of_objects(
        collections,
        CollectionsSchema.CollectionStruct.REQUIRED_KEYS,
        CollectionsSchema.CollectionStruct.OPTIONAL_KEYS,
        CollectionsSchema.CollectionStruct.KEY_TYPES,
        "collection",
        path,
    )


def validate_invariants(
    data: dict[str, Any],
    path: Path,
) -> None:
    collection_types = data[
        CollectionsSchema.TopLevel.COLLECTION_TYPES
    ]

    collections = data[
        CollectionsSchema.TopLevel.COLLECTIONS
    ]

    # ------------------------------------------------------------
    # Collection types
    # ------------------------------------------------------------
    valid_types: set[str] = set()

    for collection_type in collection_types:
        type_name = collection_type[
            CollectionsSchema.CollectionTypeStruct.TYPE
        ]

        validate_string(
            type_name,
            f"key '{CollectionsSchema.CollectionTypeStruct.TYPE}' "
            f"value '{type_name}'",
            path,
        )

        if type_name in valid_types:
            raise RuntimeError(
                f"Duplicate collection type '{type_name}' in {path}."
            )

        valid_types.add(type_name)

    # ------------------------------------------------------------
    # Collections
    # ------------------------------------------------------------
    collection_names: set[str] = set()

    for coll in collections:

        collection_name = coll[
            CollectionsSchema.CollectionStruct.COLLECTION_NAME
        ]

        validate_string(
            collection_name,
            f"key '{CollectionsSchema.CollectionStruct.COLLECTION_NAME}' "
            f"value '{collection_name}'",
            path,
        )

        if collection_name in collection_names:
            raise RuntimeError(
                f"Duplicate collection name '{collection_name}' "
                f"in {path}."
            )

        collection_names.add(collection_name)

        type_name = coll[
            CollectionsSchema.CollectionStruct.TYPE
        ]

        validate_string(
            type_name,
            f"key '{CollectionsSchema.CollectionStruct.TYPE}' "
            f"value '{type_name}'",
            path,
        )

        if type_name not in valid_types:
            raise RuntimeError(
                f"Unknown collection type '{type_name}' "
                f"in collection '{collection_name}' in {path}."
            )

        study_ids = coll[
            CollectionsSchema.CollectionStruct.STUDY_IDS
        ]

        if len(study_ids) == 0:
            raise RuntimeError(
                f"Collection '{collection_name}' in {path} "
                f"must contain at least one study ID."
            )

        seen: set[str] = set()

        for sid in study_ids:
            if not isinstance(sid, str):
                raise RuntimeError(
                    f"Study ID '{sid}' in {path} "
                    f"must be a string."
                )

            validate_string(
                sid,
                f"study id '{sid}'",
                path,
            )

            if sid in seen:
                raise RuntimeError(
                    f"Duplicate study ID '{sid}' in "
                    f"collection '{collection_name}' in {path}."
                )

            seen.add(sid)


def validate_cross_file(
    collections_data: dict[str, Any],
    study_info_data: dict[str, Any],
    path: Path,
) -> None:
    collections = collections_data[
        CollectionsSchema.TopLevel.COLLECTIONS
    ]

    studies = study_info_data[
        StudyInfoBabySchema.TopLevel.KEY
    ]

    valid_ids = {
        entry[StudyInfoBabySchema.Struct.ID]
        for entry in studies
    }

    covered: set[str] = set()

    for coll in collections:
        for sid in coll[
            CollectionsSchema.CollectionStruct.STUDY_IDS
        ]:
            if sid not in valid_ids:
                raise RuntimeError(
                    f"Collection "
                    f"'{coll[CollectionsSchema.CollectionStruct.COLLECTION_NAME]}' "
                    f"in {path} references unknown study ID '{sid}'."
                )

            covered.add(sid)

    missing = valid_ids - covered

    if missing:
        missing_list = ", ".join(sorted(missing))

        raise RuntimeError(
            f"The following studies are not listed in any "
            f"collection in {path}: {missing_list}"
        )


def main() -> None:
    try:
        check_cwd()

        collections_file = collections_path()
        study_info_baby_file = study_info_baby_path()

        # ------------------------------------------------------------
        # Auto-create collections_path if missing
        # ------------------------------------------------------------
        if not collections_file.exists():
            print(
                f"{collections_file} not found. "
                f"Creating it from {study_info_baby_file}."
            )

            study_info_data = load_study_info_baby()

            ids = [
                entry[StudyInfoBabySchema.Struct.ID]
                for entry in study_info_data[
                    StudyInfoBabySchema.TopLevel.KEY
                ]
            ]

            if len(ids) == 0:
                raise RuntimeError(
                    f"{study_info_baby_file} contains no studies. "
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

        # ------------------------------------------------------------
        # Validate existing collections
        # ------------------------------------------------------------
        collections_data = load_collections()

        validate_structure(
            collections_data,
            collections_file,
        )

        validate_invariants(
            collections_data,
            collections_file,
        )

        study_info_data = load_study_info_baby()

        validate_cross_file(
            collections_data,
            study_info_data,
            collections_file,
        )

        print(f"{collections_file} is valid.")

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) # pylint: disable=raise-missing-from


if __name__ == "__main__":
    main()
