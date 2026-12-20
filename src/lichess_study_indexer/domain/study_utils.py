"""
Study-related utility functions.

This module contains helper functions for working with Lichess study
identifiers, study URLs, and other study-specific values used
throughout the References Project.

Semantics:
- Functions in this module operate on study-related data.
- These functions encapsulate study-specific parsing and extraction
  behavior.
- Functions in this module do not perform network operations or file
  I/O.

Responsibilities:
- Provide study-related utility functions.
- Parse and extract study identifiers.
- Encapsulate reusable study-specific logic.

Non-responsibilities:
- Downloading studies.
- API communication.
- Repository logic.
- Validation of user-authored files.
- Path construction.

Guideline:
When functionality primarily concerns study identifiers, study URLs,
or reusable study-specific processing, it should live in this module.
"""

from pathlib import Path
from typing import Any

from lichess_study_indexer.config.schema_collections import (
    CollectionsSchema,
)

from lichess_study_indexer.config.schema_runs import (
    RunsSchema,
)

from lichess_study_indexer.config.schema_study_info import (
    StudyInfoSchema,
)

from lichess_study_indexer.domain.visibility import (
    Visibility,
)


def extract_study_id_from_chapter_url(chapter_url: str, path: Path) -> str:
    url = chapter_url.replace("https://", "").replace("http://", "")
    url = url.rstrip("/")
    parts = url.split("/")
    if len(parts) < 4 or parts[1] != "study":
        raise ValueError(f"In {path}, Invalid ChapterURL: {url}")
    return parts[2]


# pylint: disable=too-many-locals
def get_studies_list_filtered(
        studies_list: list[str],
        study_info_root: dict[str, Any],
        collections_root: dict[str, Any],
        run: dict[str, Any],
) -> list[str]:

    collections = collections_root[
        CollectionsSchema.TopLevel.COLLECTIONS
    ]

    studies = study_info_root[
        StudyInfoSchema.TopLevel.KEY
    ]

    include_private = run[
        RunsSchema.Struct.INCLUDE_PRIVATE
    ]
    include_study_labels = run[
        RunsSchema.Struct.INCLUDE_STUDY_LABELS
    ]
    include_collection_types = run[
        RunsSchema.Struct.INCLUDE_COLLECTION_TYPES
    ]
    include_collections = run[
        RunsSchema.Struct.INCLUDE_COLLECTIONS
    ]

    # Index study metadata by study ID.
    studies_by_id = {
        study[StudyInfoSchema.Struct.ID]: study
        for study in studies
    }

    # Determine collection traversal order.
    if include_collections:
        collections_by_name = {
            collection[
                CollectionsSchema.CollectionStruct.COLLECTION_NAME
            ]: collection
            for collection in collections
        }

        selected_collections = [
            collections_by_name[collection_name]
            for collection_name in include_collections
        ]
    else:
        selected_collections = collections

    allowed_study_ids = set(studies_list)
    seen_study_ids = set()
    studies_list_filtered = []

    for collection in selected_collections:

        collection_type = collection[
            CollectionsSchema.CollectionStruct.TYPE
        ]

        if (include_collection_types
                and collection_type not in include_collection_types):
            continue

        for study_id in collection[
                CollectionsSchema.CollectionStruct.STUDY_IDS]:

            if study_id not in allowed_study_ids:
                continue

            if study_id in seen_study_ids:
                continue

            study = studies_by_id[study_id]

            study_label = study[
                StudyInfoSchema.Struct.STUDY_TYPE
            ]
            study_visibility = study[
                StudyInfoSchema.Struct.VISIBILITY
            ]

            if (include_study_labels
                    and study_label not in include_study_labels):
                continue

            if (not include_private
                    and study_visibility == Visibility.PRIVATE):
                continue

            seen_study_ids.add(study_id)
            studies_list_filtered.append(study_id)

    return studies_list_filtered
