"""
Schema for indentation.json.

Purpose:
    Controls indentation behavior for concept index rendering.
"""
# pylint: disable=too-few-public-methods,missing-class-docstring

class IndentationSchema:
    """
    Structure:

        {
            "indentation": {
                "indent_char": " ",
                "indent_space_after": 0,
                "levels":  {
                  "0": 0,
                  "1": 2,
                  "2": 4,
                  "3": 6,
                  "4": 8,
                  "5": 10,
                  "6": 12,
                  "7": 14,
                  "8": 16,
                  "9": 18,
                  "10": 20
                }
            }
        }

    Invariants:
        - top-level key must exist.
        - the keys in the indentation object are required.
        - value of top-level key must be a dict.
        - the indent char must be a single printable ASCII character.
        - indent_space_after must be a non-negative int - usually 0 or 1.
        - the level keys must be "0" through "10", and have
          non-decreasing non-negative integer values.
    """

    # ------------------------------------------------------------
    # Top-level key
    # ------------------------------------------------------------
    class TopLevel:
        KEY = "indentation"
        VALUE_TYPE = dict

    # ------------------------------------------------------------
    # Struct
    # ------------------------------------------------------------
    class Struct:
        INDENT_CHAR = "indent_char"    # the indentation char. usually a space.
        INDENT_SPACE_AFTER = "indent_space_after" # the amount of space after
                                                  # the indent char.
        LEVELS = "levels"              # amounts of indentation for each level.

        # Required keys
        REQUIRED_KEYS = {
            INDENT_CHAR,
            INDENT_SPACE_AFTER,
            LEVELS,
        }

        # Optional keys (none)
        OPTIONAL_KEYS = set()

        # Expected Python types
        KEY_TYPES = {
            INDENT_CHAR: str,
            INDENT_SPACE_AFTER: int,
            LEVELS: dict,
        }

    # ------------------------------------------------------------
    # Required level keys ("0" through "10")
    # ------------------------------------------------------------
    class Levels:
        REQUIRED_KEYS = {str(i) for i in range(11)}
        KEY_TYPES = {key: int for key in REQUIRED_KEYS}
        OPTIONAL_KEYS = set()
