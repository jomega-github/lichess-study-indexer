"""
Validation helper functions used throughout the project.

These functions provide reusable validation primitives for
checking types, strings, lists, dictionaries, keys, and
schema structures. Validators use these helpers to enforce
project schema contracts and report consistent error messages.
"""

from pathlib import Path
from typing import Any

from lichess_study_indexer.config.constants import (
    STUDY_ID_LENGTH,
    STUDY_ID_REGEX
)

from lichess_study_indexer.config.schema_studies_list import (
    StudiesListSchema,
)


def validate_type(
    value: Any,
    expected_type: Any,
    description: str,
    path: Path,
) -> None:
    if isinstance(value, expected_type):
        return

    if isinstance(expected_type, tuple):
        type_names = ", ".join(
            t.__name__ for t in expected_type
        )
    else:
        type_names = expected_type.__name__

    raise TypeError(
        f"In {path}, {description} must be of type "
        f"{type_names}; got {type(value).__name__}."
    )


def validate_string(value: str, description: str, path: Path) -> None:
    if not value:
        raise ValueError(
            f"In {path}, {description} must be a non-empty string."
        )

    if value != value.strip():
        raise ValueError(
            f"In {path}, {description} '{value}' must not contain leading or "
            f"trailing whitespace."
        )


def validate_string_list(
        values: list[Any],
        description: str,
        path: Path,
        *,
        allow_empty: bool = False,
) -> None:
    if not values:
        if allow_empty:
            return

        raise ValueError(
            f"In {path}, {description} must not be empty."
        )

    for index, value in enumerate(values):
        validate_type(value, str, f"{description}[{index}]", path)
        validate_string(value, f"{description}[{index}]", path)


def validate_list_type(
        the_list: list[Any],
        item_type: Any,
        description: str,
        path: Path,
) -> None:
    for index, value in enumerate(the_list):
        validate_type(value, item_type, f"{description}[{index}]" , path)


# pylint: disable=too-many-arguments, too-many-positional-arguments
def validate_list_of_objects(
    items: list[dict[str, Any]],
    required_keys: set[str],
    optional_keys: set[str],
    key_types: dict[str, type],
    description: str,
    path: Path,
) -> None:
    """
    Validate a list of objects against a common structure.

    Each item must be a dictionary containing the required keys,
    optional keys, and value types specified by the schema.
    """
    for index, item in enumerate(items):
        validate_type(
            item,
            dict,
            f"{description}[{index}]",
            path,
        )

        validate_keys(
            item,
            required_keys,
            optional_keys,
            key_types,
            f"{description}[{index}]",
            path,
        )


def validate_non_empty_list(
        values: list[Any],
        description: str,
        path: Path,
) -> None:
    if not values:
        raise ValueError(
            f"In {path}, {description} must not be empty."
        )


def validate_top_level_key(
        root: dict[str, Any],
        key: str,
        value_type: type,
        path: Path,
) -> Any:
    if key not in root:
        raise ValueError(
            f"In {path}, missing required top level key '{key}'."
        )
    data = root[key]
    validate_type(data, value_type, f"key '{key}'", path)
    return data


# pylint: disable=too-many-arguments, too-many-positional-arguments
def validate_keys(
    data: dict[str, Any],
    required_keys: set[str],
    optional_keys: set[str],
    key_types: dict[str, type],
    description: str,
    path: Path,
) -> None:
    data_keys = set(data)
    all_keys = required_keys | optional_keys
    missing = required_keys - data_keys
    unknown = data_keys - all_keys

    if missing:
        raise ValueError(
            f"In {path}, {description} is missing required keys: "
            f"{sorted(missing)}"
        )

    if unknown:
        raise ValueError(
            f"In {path}, {description} contains unknown keys: "
            f"{sorted(unknown)}"
        )

    for key, expected_type in key_types.items():
        if key not in data:
            continue
        validate_type(data[key], expected_type, f"key '{key}'", path)


def validate_study_id(
        study_id: str,
        description: str,
        path: str,
) -> None:
    validate_type(study_id, str, description, path)

    if not STUDY_ID_REGEX.match(study_id):
        raise ValueError(
            f"In {path}, {description} '{study_id}' is invalid. "
            f"Study ids must be exactly "
            f"{STUDY_ID_LENGTH} "
            f"alphanumeric characters."
        )


def validate_studies_ids(
        study_ids: list[str],
        description: str,
        path: Path
) -> None:
    validate_type(study_ids, list, description, path)

    for index, study_id in enumerate(study_ids):
        validate_study_id(
            study_id,
            f"{description}[{index}]",
            path
        )


def validate_studies_list_entry(
        study: dict[str, Any],
        description: str,
        path: Path,
) -> None:
    validate_type(
        study,
        dict,
        description,
        path,
    )

    validate_study_id(
        study[StudiesListSchema.Struct.STUDY_ID],
        f"{description}.study_id",
        path,
    )

    if "owner" in study:
        validate_string(
            study[StudiesListSchema.Struct.OWNER],
            f"{description}.owner",
            path,
        )


def validate_studies_list_entries(
        studies: list[dict[str, Any]],
        description: str,
        path: Path,
) -> None:
    validate_type(
        studies,
        list,
        description,
        path,
    )

    for index, study in enumerate(studies):
        validate_studies_list_entry(
            study,
            f"{description}[{index}]",
            path,
        )
