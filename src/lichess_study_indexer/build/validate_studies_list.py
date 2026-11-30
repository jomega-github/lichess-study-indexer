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

from lichess_study_indexer.config.workspace import (
    check_cwd,
)

from lichess_study_indexer.config.schema_studies_list import (
    StudiesListSchema
)

from lichess_study_indexer.config.constants import (
    STUDY_ID_LENGTH,
    STUDY_ID_REGEX
)

from lichess_study_indexer.config.schema_owned_studies_list import (
    OwnedStudiesListSchema,
)

from lichess_study_indexer.config.repositories import (
    load_owned_studies_list,
    load_studies_list,
    studies_list_path,
    owned_studies_list_path,
    write_studies_list,
)

from lichess_study_indexer.config.validation import (
    validate_type,
    validate_top_level_key,
    validate_string_list,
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

    validate_string_list(
        studies_list,
        "study list",
        path,
    )

    return studies_list


def validate_items(
        studies: list[str],
        path: Path
) -> None:
    for study_id in studies:
        if not STUDY_ID_REGEX.match(study_id):
            raise ValueError(
                f"In {path}, invalid study id '{study_id}'. "
                f"Study ids must be exactly "
                f"{STUDY_ID_LENGTH} "
                f"alphanumeric characters."
            )


def validate_invariants(
        studies: list[str],
        path: Path
) -> None:
    seen = set()

    for s in studies:
        if s in seen:
            raise RuntimeError(f"In {path}, duplicate study ID '{s}' found.")
        seen.add(s)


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
            ids = [obj[OwnedStudiesListSchema.Struct.ID] for obj in owned]

            if len(ids) == 0:
                raise RuntimeError(
                    f"{owned_path} contains no studies. "
                    f"Cannot create {studies_list_file}"
                )

            data = {StudiesListSchema.TopLevel.KEY: ids}

            write_studies_list(data)

            print(f"Wrote {studies_list_file}")
            return

        # ------------------------------------------------------------
        # Validate existing file
        # ------------------------------------------------------------
        path = studies_list_path()
        root = load_studies_list()

        studies = validate_structure(root, path)
        validate_items(studies, path)
        validate_invariants(studies, path)

        print(f"{path} is valid.")

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) # pylint: disable=raise-missing-from

if __name__ == "__main__":
    main()
