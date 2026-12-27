#!/usr/bin/env python3

"""
Validate runs.json.

This module validates the structure and invariants of runs.json.

Validation includes:
- Run names and run-specific settings.
- Referenced study types from StudyClassificationSchema.
- Referenced collection types from collections.json.
- Referenced collection names from collections.json.

The validator exits with a non-zero status if any check fails.
"""

from pathlib import Path
from typing import Any

from lichess_study_indexer.infrastructure.workspace import (
    check_cwd,
)

from lichess_study_indexer.infrastructure.repositories import (
    load_runs,
    load_collections,
    runs_path,
)

from lichess_study_indexer.config.schema_runs import (
    RunsSchema,
    validate_runs_entries,
)

from lichess_study_indexer.config.schema_collections import (
    get_collections_type_names,
    get_collections_collection_names,
)

from lichess_study_indexer.config.schema_study_classification import (
    StudyClassificationSchema,
)

from lichess_study_indexer.config.validation import (
    validate_type,
    validate_top_level_key,
    validate_list_of_objects,
    report_validation_error,
)


def validate_structure(
        root: Any,
        path: Path,
) -> list[Any]:
    validate_type(root, dict, "root object", path)

    runs_list = validate_top_level_key(
        root,
        RunsSchema.TopLevel.KEY,
        RunsSchema.TopLevel.VALUE_TYPE,
        path,
    )

    validate_list_of_objects(
        runs_list,
        RunsSchema.Struct.REQUIRED_KEYS,
        RunsSchema.Struct.OPTIONAL_KEYS,
        RunsSchema.Struct.KEY_TYPES,
        "runs list",
        path,
    )

    return runs_list


def validate_invariants(
        runs: list[dict[str, Any]],
        study_types: list[str],
        collection_types: list[str],
        collection_names: list[str],
        path: Path,
) -> None:
    if not runs:
        raise ValueError(
            f"In {path}, at least one run is required."
        )

    seen: set[str] = set()

    for run in runs:
        run_name = run[RunsSchema.Struct.NAME]

        normalized_run_name = run_name.casefold()

        if normalized_run_name in seen:
            report_validation_error(
                path,
                RunsSchema.TopLevel.KEY,
                f"Duplicate run name '{run_name}'.",
            )

        seen.add(normalized_run_name)

    validate_runs_entries(
        runs,
        study_types,
        collection_types,
        collection_names,
        "runs",
        path,
    )


def main() -> None:
    try:
        check_cwd()

        path = runs_path()
        root = load_runs()
        collections_root = load_collections()

        collection_types = get_collections_type_names(
            collections_root
        )
        collection_names = get_collections_collection_names(
            collections_root
        )
        study_types = list(
            StudyClassificationSchema.StudyTypes.VALUES
        )

        runs = validate_structure(root, path)
        validate_invariants(
            runs,
            study_types,
            collection_types,
            collection_names,
            path,
        )

        print(f"{path} is valid.")

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) # pylint: disable=raise-missing-from


if __name__ == "__main__":
    main()
