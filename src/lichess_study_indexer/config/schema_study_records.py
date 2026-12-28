"""
Schema for study metadata records.

Purpose:
Defines the metadata fields associated with studies,
including the study id, study name, creation timestamp,
and last update timestamp.
"""
# pylint: disable=too-few-public-methods,missing-class-docstring

from typing import Any

from lichess_study_indexer.infrastructure.constants import (
    STUDY_ID_LENGTH,
    STUDY_ID_REGEX,
)


class StudyRecordsSchema:
    """
    Structure (NDJSON):

        Each line of the NDJSON is a JSON object:
            {
                "id": "MNnC56w2",
                "name": "A First Book of Morphy: 1-60: Frisco Del Rosario",
                "createdAt": 1598560719723,
                "updatedAt": 1791147542693,
            }

    Invariants:
        - each line must be a dict.
        - required keys: id, name, createdAt, updatedAt.
        - no optional keys.
        - no extra keys.
        - no visibility key.
        - same schema for owned and owned_public.
    """

    # ------------------------------------------------------------
    # Struct
    # ------------------------------------------------------------
    class Struct:
        ID = "id"
        NAME = "name"
        CREATED_AT = "createdAt"
        UPDATED_AT = "updatedAt"

        REQUIRED_KEYS = {
            ID,
            NAME,
            CREATED_AT,
            UPDATED_AT,
        }

        OPTIONAL_KEYS = set()

        KEY_TYPES = {
            ID: str,
            NAME: str,
            CREATED_AT: int,
            UPDATED_AT: int,
        }


def validate_study_record(record: dict[str, Any]) -> None:
    if not isinstance(record, dict):
        raise TypeError(
            "Study record must be a dict."
        )

    required_keys = StudyRecordsSchema.Struct.REQUIRED_KEYS
    optional_keys = StudyRecordsSchema.Struct.OPTIONAL_KEYS
    all_keys = required_keys | optional_keys

    # Required keys
    for key in required_keys:
        if key not in record:
            raise ValueError(
                f"Study record missing required key '{key}'."
            )

    # No unexpected keys
    for key in record:
        if key not in all_keys:
            raise ValueError(
                f"Unexpected key '{key}' in study record."
            )

    # Type validation
    for key, expected_type in (
        StudyRecordsSchema.Struct.KEY_TYPES.items()
    ):
        value = record[key]

        if not isinstance(value, expected_type):
            raise TypeError(
                f"Key '{key}' must be of type "
                f"{expected_type.__name__}, "
                f"got {type(value).__name__}."
            )

    study_id = record[StudyRecordsSchema.Struct.ID]
    if not STUDY_ID_REGEX.match(study_id):
        raise ValueError(
            f"Invalid study id '{study_id}'. "
            f"Study ids must be exactly "
            f"{STUDY_ID_LENGTH} "
            f"alphanumeric characters."
        )


def get_study_records_study_ids_list(raw: dict[str,str]) -> list[str]:
    return [obj[StudyRecordsSchema.Struct.ID] for obj in raw]
