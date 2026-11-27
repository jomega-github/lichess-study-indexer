"""
lichess_openings schema definitions.

Contains the authoritative schema used to validate lichess_openings.json.
"""

class LichessOpeningsSchema:
    """
    Schema for lichess_openings.json.

    {
        "<opening key>": [
            {
                "eco": str,
                "name": str,
                "moves": str,
            }
        ...
        ]
    }

    where <opening key> is typically:

        "<eco> <name>"

    Example:

        {
            "A00 Amar Opening": [
                {
                    "eco": "A00",
                    "name": "Amar Opening",
                    "moves": "Nh3"
                }
            ]
        }
    """

    class EntryStruct:
        ECO = "eco"
        NAME = "name"
        MOVES = "moves"

        REQUIRED_KEYS = {
            ECO,
            NAME,
            MOVES,
        }

        OPTIONAL_KEYS = set()

        KEY_TYPES = {
            ECO: str,
            NAME: str,
            MOVES: str,
        }
