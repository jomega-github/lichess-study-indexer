#!/usr/bin/env python3

"""
Validate dead_studies.json.

Reads:
    - dead_studies.json

This module validates the structure and contents of the dead
study list used by the indexing pipeline. Validation includes
schema conformance and verification that every study ID
matches the required Lichess study ID format.

Validation failures are fatal.
"""

from pathlib import Path
from typing import Any

from lichess_study_indexer.config.workspace import (
    check_cwd,
)

from lichess_study_indexer.config.repositories import (
    dead_studies_path,
    load_dead_studies,
)

from lichess_study_indexer.config.schema_dead_studies import (
    DeadStudiesSchema,
)

from lichess_study_indexer.config.constants import (
    STUDY_ID_LENGTH,
    STUDY_ID_REGEX,
)

from lichess_study_indexer.config.validation import (
    validate_type,
    validate_top_level_key,
    validate_string_list,
    validate_studies_list,
)


def validate_structure(
        root: Any,
        path: Path,
) -> list[Any]:
    validate_type(root, dict, "root object", path)

    dead_studies = validate_top_level_key(
        root,
        DeadStudiesSchema.TopLevel.KEY,
        DeadStudiesSchema.TopLevel.VALUE_TYPE,
        path,
    )

    validate_string_list(
        dead_studies,
        "dead study",
        path,
        allow_empty = True,
    )

    return dead_studies


def main() -> None:
    try:
        check_cwd()

        path = dead_studies_path()
        root = load_dead_studies()

        dead_studies = validate_structure(root, path)
        validate_studies_list(dead_studies, path)

        print(f"{path} validation passed.")

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) # pylint: disable=raise-missing-from


if __name__ == "__main__":
    main()
