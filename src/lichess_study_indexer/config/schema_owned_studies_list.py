"""
Schema for owned_studies_list.ndjson.

Purpose:
    Contains the owned studies for a user, including study ids,
    study names, creation timestamps, and last updated timestamps
    supplied by the Lichess API.
"""


class OwnedStudiesListSchema:
    """
    Schema for owned_studies_list.ndjson.
    Same structure as OwnedPublicStudiesListSchema.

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
