"""
Schema for player_identity.json.

Purpose:
    Defines canonical player identities, name variants, amateur
    player names, and names ignored during processing.
"""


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
        - A canonical_full name with a middle initial must have a period.
        - A variant should not have a bare surname shared by
          multiple canonical_full names.
        - variants: dict[str -> str], values must be keys in canonical_full.
        - amateurs: list[str].
        - ignore: list[str].
        - no empty lists.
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
        AMATEUR_ITEM_TYPE = str
        IGNORE_ITEM_TYPE = str


def looks_like_player(name: str) -> bool:
    if not isinstance(name, str):
        return False
    name = name.strip()
    if not name:
        return False
    if any(c in name for c in "()?+"):
        return False
    if " " in name:
        words = name.split()
        if any(w and w[0].islower() for w in words):
            return False
    return True
