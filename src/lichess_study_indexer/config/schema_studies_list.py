"""
Schema for studies_list.json.

Purpose:
    Defines the list of studies that the user wants indexed, along
    with each study's owner.
"""

from typing import Any


class StudiesListSchema:
    """
    Schema for studies_list.json.

    Structure:
        {
            "studies": [
                {
                    "study_id": "abcdefgh",
                    "owner": "the_owner",
                },
                {
                    "study_id": "ijklmnop",
                },
                ...
            ]
        }

    Invariants:
        - top-level key must exist.
        - value of top-level key must be a list.
        - There must be at least one study.
        - all strings must not contain leading or trailing whitespace.
        - all string values must be non-empty.
        - each study id must match regex STUDY_ID_REGEX in constants.py.
        - study_id values must be unique.
        - no other top-level keys allowed.
        - owner (optional)
          If omitted, the study is assumed to be owned by USERNAME.
          If present, owner specifies the study owner.
          Ownership is user-supplied metadata and is not validated
          against Lichess because no authoritative API is available
          for all study visibility cases.
    """

    class TopLevel:
        KEY = "studies"
        VALUE_TYPE = list

    class Struct:
        STUDY_ID = "study_id"
        OWNER = "owner"

        # Required keys
        REQUIRED_KEYS =  {
            STUDY_ID,
        }

        # Optional keys
        OPTIONAL_KEYS = {
            OWNER,
        }

        # Expected Python types
        KEY_TYPES = {
            STUDY_ID: str,
            OWNER: str,
        }


def extract_study_ids(
        studies: list[dict[str, Any]],
) -> list[str]:
    return [
        study[StudiesListSchema.Struct.STUDY_ID]
        for study in studies
    ]
