"""
Schema for study_info_baby.json.

Purpose:
    Defines basic study metadata, including ownership and
    visibility information.
"""
# pylint: disable=too-few-public-methods,missing-class-docstring


class StudyInfoBabySchema:
    """
    Structure:

        {
            "studies": [
                {
                    "id": "MNnC56w2",
                    "owner": "jomega",
                    "name": "A First Book of Morphy: 1-60: Frisco Del Rosario",
                    "createdAt": 1598560719723,
                    "updatedAt": 1791147542693,
                    "visibility": "PUBLIC"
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
        - visibility must be one of Visibility.ALLOWED defined in
          visibility.py.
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
        ID = "id"                  # study id.
        NAME = "name"              # name of the study.
        CREATED_AT = "createdAt"   # Unix ms timestamp for created time.
        UPDATED_AT = "updatedAt"   # Unix ms timestamp for last update time.
        OWNER = "owner"            # lichess owner of the study.
        VISIBILITY = "visibility"  # PUBLIC or PRIVATE.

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
