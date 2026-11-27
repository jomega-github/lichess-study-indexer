#!/usr/bin/env python3
import sys
from typing import Any

from lichess_study_indexer.config.workspace import (
    check_cwd,
)

from lichess_study_indexer.config.repositories import (
    load_auth,
    load_collections,
    load_study_info_baby,
    toc_path,
)

from lichess_study_indexer.config.schema_auth import (
    AuthSchema,
)

from lichess_study_indexer.config.schema_collections import (
    CollectionsSchema,
)

from lichess_study_indexer.config.schema_study_info_baby import (
    StudyInfoBabySchema,
)


# ---------------------------------------------------------------------------
# Build public_ids and id_to_name from study_info_baby
# ---------------------------------------------------------------------------
def build_public_info(
    studies: list[dict[str, Any]]
) -> tuple[set[str], dict[str, str]]:
    public_ids: set[str] = set()
    id_to_name: dict[str, str] = {}

    for entry in studies:
        sid = entry[StudyInfoBabySchema.Struct.ID]
        name = entry[StudyInfoBabySchema.Struct.NAME]
        visibility = entry[StudyInfoBabySchema.Struct.VISIBILITY]

        id_to_name[sid] = name

        if visibility == StudyInfoBabySchema.Visibility.PUBLIC:
            public_ids.add(sid)

    return public_ids, id_to_name


# ---------------------------------------------------------------------------
# Write TOC
# ---------------------------------------------------------------------------
def write_toc(
    collection_types: list[dict[str, Any]],
    collections: list[dict[str, Any]],
    public_ids: set[str],
    id_to_name: dict[str, str],
    username: str,
) -> None:
    path = toc_path()

    displayed_types: set[str] = set()

    for entry in collection_types:
        if entry[
            CollectionsSchema.CollectionTypeStruct.DISPLAY_IN_TOC
        ]:
            displayed_types.add(
                entry[
                    CollectionsSchema.CollectionTypeStruct.TYPE
                ]
            )

    with path.open("w", encoding="utf-8") as f:
        f.write(f"# {username}'s Studies Table of Contents\n\n")

        included = [
            coll
            for coll in collections
            if coll[
                CollectionsSchema.CollectionStruct.TYPE
            ] in displayed_types
        ]

        # Sort alphabetically by collection_name
        included = sorted(
            included,
            key=lambda coll: coll[
                CollectionsSchema.CollectionStruct.COLLECTION_NAME
            ],
        )

        for coll in included:
            coll_name = coll[
                CollectionsSchema.CollectionStruct.COLLECTION_NAME
            ]

            study_ids = coll[
                CollectionsSchema.CollectionStruct.STUDY_IDS
            ]

            # Filter to PUBLIC studies only, preserving order
            public_studies = [
                sid
                for sid in study_ids
                if sid in public_ids
            ]

            if not public_studies:
                continue

            f.write(f"## Collection: {coll_name}\n")

            for sid in public_studies:
                study_name = id_to_name[sid]
                study_url = f"https://lichess.org/study/{sid}"

                f.write(f"Study: {study_name}\n")
                f.write(f"Study URL: {study_url}\n\n")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    try:
        check_cwd()

        auth_root = load_auth()
        auth = auth_root[AuthSchema.TopLevel.KEY]
        username = auth[AuthSchema.Struct.USERNAME]

        collections_data = load_collections()

        collection_types = collections_data[
            CollectionsSchema.TopLevel.COLLECTION_TYPES
        ]

        collections = collections_data[
            CollectionsSchema.TopLevel.COLLECTIONS
        ]

        study_info_baby_data = load_study_info_baby()
        studies = study_info_baby_data[
            StudyInfoBabySchema.TopLevel.KEY
        ]

        public_ids, id_to_name = build_public_info(
            studies
        )

        write_toc(
            collection_types,
            collections,
            public_ids,
            id_to_name,
            username,
        )

        print(f"Wrote {toc_path()}")

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
