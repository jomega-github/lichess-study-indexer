"""
Schema for player_identity.json.

Purpose:
    Defines canonical player identities, name variants, amateur
    player names, and names ignored during processing.
"""
# pylint: disable=too-few-public-methods,missing-class-docstring


class PlayerIdentitySchema:
    """
    Structure:

        {
            "names": {
                "canonical_full": {
                    "Aagaard, Jacob": "Jacob Aagaard",
                    "Adams, Michael": "Michael Adams",
                    "Ader Hausman, Walter": "Walter Ader Hausman",
                    "Adorjan, Andras": "Andras Adorjan",
                    ...
                }
                "variants": {
                    "Dadian, de Mingrelie": "Dadian, Andrei",
                    "Dadian of Mingrelie": "Dadian, Andrei",
                    "Prince Dadian": "Dadian, Andrei",
                    "Andrei Dadian": "Dadian, Andrei",
                    "Dadian, A.": "Dadian, Andrei",
                    ...
                }
                "amateurs": [
                    "Duke Karl / Count Isouard",
                    "Eckart / Kuerschner",
                    "Irion / Kuerschner",
                    "Arnold",
                    "Awet",
                    "Belsitzmann",
                    ...
                ]
                "ignore": [ 
                    "009ngl",
                    "03Tarun_04",
                    "19Francisco57",
                    "1Karim_fouad",
                    ...
                ]
            }
        }

    Invariants:
        - top-level key must exist.
        - all strings must not contain leading or trailing whitespace.
        - all strings must be non empty.
        - canonical_full: dict[str -> str].
        - canonical_full must not be empty.
        - every single-letter alphabetic token after the first
          token in a canonical name must end with a period.
        - canonical_full keys must contain a comma separating
          the surname and given-name portions. Both portions
          must be non empty.
        - variants may be empty.
        - A variant should not have a bare surname shared by
          multiple canonical_full names.
        - variants: dict[str -> str], values must be keys in canonical_full.
        - amateurs: list[str].
        - ignore: list[str].
        - amateurs and ignore may be empty lists.
        - no optional keys.
        - no extra keys.
    """

    # ------------------------------------------------------------
    # Top-level key
    # ------------------------------------------------------------
    class TopLevel:
        KEY = "names"
        VALUE_TYPE = dict

    # ------------------------------------------------------------
    # Struct
    # ------------------------------------------------------------
    class Struct:
        CANONICAL_FULL = "canonical_full" # { "Bogoljubov, Efim": "Efim Bogoljubov", ... }
        VARIANTS = "variants"             # { "Bogoljuboff": "Bogoljubov, Efim", ... }
        AMATEURS = "amateurs"             # [ "Smith", "Jones", ... ]
        IGNORE = "ignore"                 # [ "Unknown", ... ]

        REQUIRED_KEYS = {
            CANONICAL_FULL,
            VARIANTS,
            AMATEURS,
            IGNORE,
        }

        OPTIONAL_KEYS = set()

        KEY_TYPES = {
            CANONICAL_FULL: dict,
            VARIANTS: dict,
            AMATEURS: list,
            IGNORE: list,
        }

        # Per-item types
        CANONICAL_KEY_TYPE = str
        CANONICAL_VALUE_TYPE = str
        VARIANT_KEY_TYPE = str
        VARIANT_VALUE_TYPE = str
