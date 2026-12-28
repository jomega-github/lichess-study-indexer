"""
Schema for runs.json.

Purpose:
    Define the list of runs including their names, whether they are
    enabled, whether to include private studies, and lists of filters
    including study_types, collection_types, and collections.
"""
# pylint: disable=too-few-public-methods,missing-class-docstring

import re

from pathlib import Path
from typing import Any

from lichess_study_indexer.config.validation import (
    report_validation_error,
)


class RunsSchema:
    """
    Structure:

        {
            "runs": [
                {
                    "name": "public",
                    "enabled": true
                    "include_private": false
                    "include_study_types": [],
                    "include_collection_types": [],
                    "include_collections": []
                },
                {
                    "name": "all",
                    "enabled": true
                    "include_private": true
                    "include_study_types": [],
                    "include_collection_types": [],
                    "include_collections": []
                },
                {
                    "name": "endgames",
                    "enabled": true
                    "include_private": false,
                    "include_study_types": [],
                    "include_collection_types": [],
                    "include_collections": [
                        "Endgames"
                    ]
                }
            ]
        }

    Invariants:
        - top-level key must exist.
        - there must be at least one run.
        - all the keys in the runs object are required.
        - all string values must not contain leading or trailing whitespace.
        - all string values must be non empty if required.
          run names are required. The three lists may be empty.
        - the run names will become directory names so it is required that
          they contain only alphanumeric characters or "_" or "-".
          Also the following names are forbidden whether upper or lower case:
          CON, PRN, AUX, NUL, COM1, COM2, ... COM9, LPT1, LPT2, ..., LPT9
        - run names must be unique, ignoring case, because
          they are used as directory names on Windows.
        - Any study type specified must be one of those from
          the schema_study_classification.py class StudyTypes.
        - Any collection type specified must be one of those from
          the list of collection types defined in collections.json.
        - Any collection specified must be one of those from
          the list of collection names in collections.json.
        - filter lists must not contain duplicate values.
    """

    # ------------------------------------------------------------
    # Top-level key
    # ------------------------------------------------------------
    class TopLevel:
        KEY = "runs"
        VALUE_TYPE = list

    # ------------------------------------------------------------
    # Struct
    # ------------------------------------------------------------
    class Struct:
        # The name of the run.
        NAME = "name"
        # Do this run if true, otherwise do not.
        ENABLED = "enabled"
        # Process both PUBLIC and PRIVATE studies, if true, otherwise only
        # process PUBLIC.
        INCLUDE_PRIVATE = "include_private"
        # List of system-defined study types.
        # See schema_study_classification.py class StudyTypes.
        # Empty list means all study types.
        INCLUDE_STUDY_TYPES = "include_study_types"
        # List of collection type names defined in collections.json.
        # Empty list means all collection types.
        INCLUDE_COLLECTION_TYPES = "include_collection_types"
        # List of collection names defined in collections.json.
        # Empty list means all collections.
        INCLUDE_COLLECTIONS = "include_collections"

        # Required keys
        REQUIRED_KEYS = {
            NAME,
            ENABLED,
            INCLUDE_PRIVATE,
            INCLUDE_STUDY_TYPES,
            INCLUDE_COLLECTION_TYPES,
            INCLUDE_COLLECTIONS,
        }

        # Optional keys (none)
        OPTIONAL_KEYS = set()

        # Expected Python types
        KEY_TYPES = {
            NAME: str,
            ENABLED: bool,
            INCLUDE_PRIVATE: bool,
            INCLUDE_STUDY_TYPES: list,
            INCLUDE_COLLECTION_TYPES: list,
            INCLUDE_COLLECTIONS: list,
        }

        RUN_NAME_RE = re.compile(r"^[A-Za-z0-9_-]+$")
        RESERVED_NAMES = {
            "CON", "PRN", "AUX", "NUL",
            "COM1", "COM2", "COM3", "COM4", "COM5",
            "COM6", "COM7", "COM8", "COM9",
            "LPT1", "LPT2", "LPT3", "LPT4", "LPT5",
            "LPT6", "LPT7", "LPT8", "LPT9",
        }


# pylint: disable=too-many-arguments,too-many-positional-arguments
def validate_runs_entry(
        run: dict[str, Any],
        study_types: list[str],
        collection_types: list[str],
        collection_names: list[str],
        description: str,
        path: Path,
) -> None:
    run_name = run[RunsSchema.Struct.NAME]

    if not RunsSchema.Struct.RUN_NAME_RE.fullmatch(run_name):
        report_validation_error(
            path,
            f"{description}.{RunsSchema.Struct.NAME}",
            (
                "Run names may contain only letters, digits, "
                "underscores, and hyphens."
            ),
        )

    if run_name.upper() in RunsSchema.Struct.RESERVED_NAMES:
        report_validation_error(
            path,
            f"{description}.{RunsSchema.Struct.NAME}",
            (
                f"'{run_name}' is a reserved Windows device name."
            ),
        )

    for study_type in run[RunsSchema.Struct.INCLUDE_STUDY_TYPES]:
        if study_type not in study_types:
            report_validation_error(
                path,
                f"{description}.{RunsSchema.Struct.INCLUDE_STUDY_TYPES}",
                f"Unknown study type '{study_type}'.",
            )

    for collection_type in run[
            RunsSchema.Struct.INCLUDE_COLLECTION_TYPES]:
        if collection_type not in collection_types:
            report_validation_error(
                path,
                f"{description}.{RunsSchema.Struct.INCLUDE_COLLECTION_TYPES}",
                f"Unknown collection type '{collection_type}'.",
            )

    for collection_name in run[
            RunsSchema.Struct.INCLUDE_COLLECTIONS]:
        if collection_name not in collection_names:
            report_validation_error(
                path,
                f"{description}.{RunsSchema.Struct.INCLUDE_COLLECTIONS}",
                f"Unknown collection '{collection_name}'.",
            )

    filter_keys = (
        RunsSchema.Struct.INCLUDE_STUDY_TYPES,
        RunsSchema.Struct.INCLUDE_COLLECTION_TYPES,
        RunsSchema.Struct.INCLUDE_COLLECTIONS,
    )

    for filter_key in filter_keys:
        values = run[filter_key]
        seen = set()

        for value in values:
            if value in seen:
                report_validation_error(
                    path,
                    f"{description}.{filter_key}",
                    f"Duplicate value '{value}'.",
                )

            seen.add(value)


# pylint: disable=too-many-arguments,too-many-positional-arguments
def validate_runs_entries(
        runs: list[dict[str, Any]],
        study_types: list[str],
        collection_types: list[str],
        collection_names: list[str],
        description: str,
        path: Path,
) -> None:
    for index, run in enumerate(runs):
        validate_runs_entry(
            run,
            study_types,
            collection_types,
            collection_names,
            f"{description}[{index}]",
            path,
        )


def get_runs_name_list(root: dict[str,Any]) -> list[str]:
    runs = root[RunsSchema.TopLevel.KEY]

    return [
        run[RunsSchema.Struct.NAME]
        for run in runs
    ]


def get_runs_enabled_list(root: dict[str,Any]) -> list[dict[str, Any]]:
    runs = root[RunsSchema.TopLevel.KEY]
    return [
        run
        for run in runs
        if run[RunsSchema.Struct.ENABLED]
    ]
