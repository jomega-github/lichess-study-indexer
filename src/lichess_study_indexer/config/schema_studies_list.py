"""
studies_list schema definitions.

Contains the authoritative schema used to validate studies_list.json.
"""


class StudiesListSchema:
    """
    Schema for studies_list.json.

    Structure:
        {
            "studies": [ "abcdefgh", "ijklmnop", ... ]
        }

    Invariants:
        - top-level key must exist.
        - value of top-level key must be a list of study ids.
        - list must be non-empty.
        - all study ids must not contain leading or trailing whitespace.
        - each item must match regex STUDY_ID_REGEX in constants.py.
        - no duplicates.
        - no other top-level keys allowed.
    """

    class TopLevel:
        KEY = "studies"
        VALUE_TYPE = list
