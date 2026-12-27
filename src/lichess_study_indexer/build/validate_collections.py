#!/usr/bin/env python3

"""
Validate collections.json.

This module validates the structure and invariants of collections.json.

The validator exits with a non-zero status if any check fails.
"""

from pathlib import Path
from typing import Any

from lichess_study_indexer.infrastructure.workspace import (
    check_cwd,
)

from lichess_study_indexer.infrastructure.repositories import (
    load_collections,
    collections_path,
)

from lichess_study_indexer.config.schema_collections import (
    CollectionsSchema,
)

from lichess_study_indexer.config.validation import (
    validate_string,
    validate_type,
    validate_list_of_objects,
    validate_keys,
    validate_studies_ids,
)


def validate_structure(root: Any, path: Path) -> None:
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

    if not collection_types:
        raise ValueError(
            f"In {path}, at least one collection type is required."
        )

    if not collections:
        raise ValueError(
            f"In {path}, at least one collection is required."
        )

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
            raise ValueError(
                f"In {path}, duplicate collection type '{type_name}'."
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
            raise ValueError(
                f"In {path}, duplicate collection name '{collection_name}'."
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
            raise ValueError(
                f"In {path}, unknown collection type '{type_name}' "
                f"in collection '{collection_name}'."
            )

        study_ids = coll[
            CollectionsSchema.CollectionStruct.STUDY_IDS
        ]

        validate_studies_ids(
            study_ids,
            f"collection '{collection_name}' study IDs",
            path,
        )

        if len(study_ids) == 0:
            raise ValueError(
                f"In {path}, collection '{collection_name}' "
                f"must contain at least one study ID."
            )

        seen: set[str] = set()

        for sid in study_ids:
            if sid in seen:
                raise ValueError(
                    f"In {path}, duplicate study ID '{sid}' in "
                    f"collection '{collection_name}'."
                )

            seen.add(sid)

        comment_key = CollectionsSchema.CollectionStruct.COMMENT

        if comment_key in coll and coll[comment_key] is not None:
            validate_string(
                coll[comment_key],
                f"collection '{collection_name}' comment",
                path,
            )


def main() -> None:
    try:
        check_cwd()

        collections_file = collections_path()
        collections_data = load_collections()

        validate_structure(
            collections_data,
            collections_file,
        )

        validate_invariants(
            collections_data,
            collections_file,
        )

        print(f"{collections_file} is valid.")

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) # pylint: disable=raise-missing-from


if __name__ == "__main__":
    main()
