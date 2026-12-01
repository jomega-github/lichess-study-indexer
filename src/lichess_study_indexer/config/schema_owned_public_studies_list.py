"""
Schema for owned_public_studies_list.ndjson.

Purpose:
    Contains the owned public study ids for a user, along with the study
    name, created date/time and last updated date/time.
    These are all supplied by a Lichess API.
"""


class OwnedPublicStudiesListSchema:
    """
    Same structure as OwnedStudiesListSchema.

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
        - same schema for owned and owned_public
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
