"""
Schema for study_info_baby.json.

Purpose:
    Defines basic study metadata, including ownership and
    visibility information.
"""


class StudyInfoBabySchema:
    """
    Schema for study_info_baby.json.

    Structure:

        {
            "studies": [
                {
                    "id",
                    "name",
                    "createdAt",
                    "updatedAt",
                    "owner",
                    "visibility"
                },
                ...
            ]
        }

    Invariants:
        - top-level key must exist.
        - the keys in the studies object are required.
        - no optional keys.
        - all string values must not contain leading or trailing whitespace.
        - all string values must be non empty.
        - visibility must be one of StudyInfoBabySchema.Visibility.ALLOWED.
        - visibility is a mapping of Lichess's Public, Invite Only, and
          Unlisted. The last two are mapped to PRIVATE, and the first to PUBLIC.
          Visibility has to be derived because Lichess as no API for this.
            * Determined by probing:
              * Public PGN endpoint -> "PUBLIC"
              * Auth PGN endpoint -> "PRIVATE"
    """

    # ------------------------------------------------------------
    # Top-level key
    # ------------------------------------------------------------
    class TopLevel:
        KEY = "studies"   # list[Struct]

    # ------------------------------------------------------------
    # Struct
    # ------------------------------------------------------------
    class Struct:
        ID = "id"                 # study id.
        NAME = "name"             # name of the study.
        CREATED_AT = "createdAt"  # Unix ms timestamp for created time.
        UPDATED_AT = "updatedAt"  # Unix ms timestamp for last update time.
        OWNER = "owner"           # lichess owner of the study.
        VISIBILITY = "visibility" # PUBLIC or PRIVATE.

        REQUIRED_KEYS = {
            ID,
            NAME,
            CREATED_AT,
            UPDATED_AT,
            OWNER,
            VISIBILITY,
        }

        OPTIONAL_KEYS = set()

        KEY_TYPES = {
            ID: str,
            NAME: str,
            CREATED_AT: int,
            UPDATED_AT: int,
            OWNER: str,
            VISIBILITY: str,
        }

    # ------------------------------------------------------------
    # Allowed visibility values
    # ------------------------------------------------------------
    class Visibility:
        PUBLIC = "PUBLIC"
        PRIVATE = "PRIVATE"
        ALLOWED = {PUBLIC, PRIVATE}
