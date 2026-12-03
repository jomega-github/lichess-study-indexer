"""
Schema for study metadata records.

Purpose:
Defines the metadata fields associated with studies,
including the study id, study name, creation timestamp,
and last update timestamp.
"""

class StudyRecordsSchema:
    """
    Structure (NDJSON):
        Each line of the NDJSON is a JSON object:
            {
                "id",
                "name",
                "createdAt",
                "updatedAt"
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
