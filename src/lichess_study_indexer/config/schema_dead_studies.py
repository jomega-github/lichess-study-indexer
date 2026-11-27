"""
dead_studies schema definitions.

Contains the authoritative schema used to validate dead_studies.json.
"""


class DeadStudiesSchema:
    """
    Schema for dead_studies.json.

    Structure:

        {
            "dead_studies": [
                "ABCDEFGH",
                "12345678",
                ...
            ]
        }

    Invariants:
        - top-level key must exist.
        - value of top-level key must be a list of study ids.
          It may be empty!
        - all string values must not contain leading or trailing whitespace.
        - each item must match regex STUDY_ID_REGEX in constants.py.
    """

    # ------------------------------------------------------------
    # Top-level key
    # ------------------------------------------------------------
    class TopLevel:
        KEY = "dead_studies"
        VALUE_TYPE = list
