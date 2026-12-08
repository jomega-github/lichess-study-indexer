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

from lichess_study_indexer.config.schema_studies_list import (
    StudiesListSchema,
)




def extract_study_ids(
        studies: list[dict[str, Any]],
) -> list[str]:
    return [
        study[StudiesListSchema.Struct.STUDY_ID]
        for study in studies
    ]


def extract_study_id_from_chapter_url(chapter_url: str, path: Path) -> str:
    url = chapter_url.replace("https://", "").replace("http://", "")
    url = url.rstrip("/")
    parts = url.split("/")
    if len(parts) < 4 or parts[1] != "study":
        raise ValueError(f"In {path}, Invalid ChapterURL: {url}")
    return parts[2]
