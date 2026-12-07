#!/usr/bin/env python3

"""
Create and validate studies_list.json.

Reads:
    - owned_studies_list.json
    - studies_list.json (if present)

Writes:
    - studies_list.json (if missing)

This module manages the study list used by the indexing
pipeline. When missing, studies_list.json is initialized from
owned_studies_list.json. When present, it is validated for
schema conformance, valid study IDs, and duplicate entries.

Validation failures are fatal.
"""

from pathlib import Path
from typing import Any

from lichess_study_indexer.infrastructure.workspace import (
    check_cwd,
)

from lichess_study_indexer.infrastructure.repositories import (
    load_owned_studies_list,
    load_studies_list,
    studies_list_path,
    owned_studies_list_path,
    write_studies_list,
)

from lichess_study_indexer.config.schema_studies_list import (
    StudiesListSchema,
    validate_studies_list_entries,
)

from lichess_study_indexer.config.schema_study_records import (
    StudyRecordsSchema,
)

from lichess_study_indexer.config.validation import (
    validate_type,
    validate_top_level_key,
    validate_list_of_objects,
)


def validate_structure(
        root: Any,
        path: Path,
) -> list[Any]:
    validate_type(root, dict, "root object", path)

    studies_list = validate_top_level_key(
        root,
        StudiesListSchema.TopLevel.KEY,
        StudiesListSchema.TopLevel.VALUE_TYPE,
        path,
    )

    validate_list_of_objects(
        studies_list,
        StudiesListSchema.Struct.REQUIRED_KEYS,
        StudiesListSchema.Struct.OPTIONAL_KEYS,
        StudiesListSchema.Struct.KEY_TYPES,
        "studies list",
        path,
    )

    return studies_list


def validate_invariants(
        studies: list[dict[str, Any]],
        path: Path,
) -> None:
    if not studies:
        raise ValueError(
            f"In {path}, at least one study is required."
        )

    seen = set()

    for study in studies:
        study_id = study[
            StudiesListSchema.Struct.STUDY_ID
        ]

        if study_id in seen:
            raise RuntimeError(
                f"In {path}, duplicate study ID "
                f"'{study_id}' found."
            )

        seen.add(study_id)


def main() -> None:
    try:
        check_cwd()

        studies_list_file = studies_list_path()

        # ------------------------------------------------------------
        # Auto-create studies_list_file if missing
        # ------------------------------------------------------------
        owned_path = owned_studies_list_path()

        if not studies_list_file.exists():
            print(f"{studies_list_file} not found. Creating it from "
                  f"{owned_path}.")

            owned = load_owned_studies_list()

            studies = [
                {
                    StudiesListSchema.Struct.STUDY_ID:
                    obj[StudyRecordsSchema.Struct.ID]
                }
                for obj in owned
            ]

            data = {
                StudiesListSchema.TopLevel.KEY: studies
            }

            write_studies_list(data)

            print(f"Wrote {studies_list_file}")
            return

        # ------------------------------------------------------------
        # Validate existing file
        # ------------------------------------------------------------
        path = studies_list_path()
        root = load_studies_list()

        studies = validate_structure(root, path)
        validate_studies_list_entries(studies, "studies", path)
        validate_invariants(studies, path)

        print(f"{path} is valid.")

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) # pylint: disable=raise-missing-from


if __name__ == "__main__":
    main()
