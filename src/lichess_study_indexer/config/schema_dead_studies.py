"""
Schema for dead_studies.json.

Purpose:
    Identify any studies that cannot be read from Lichess despite having
    access. Such studies are essentially "dead".
"""
# pylint: disable=too-few-public-methods,missing-class-docstring


class DeadStudiesSchema:
    """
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
