"""
Schema for lichess_openings.json.

Purpose:
    Defines the Lichess opening names, their ECO codes, and their move
    signatures.
"""
# pylint: disable=too-few-public-methods,missing-class-docstring


class LichessOpeningsSchema:
    """
    {
        "A00 Barnes Opening: Gedult Gambit": [
            {
                "eco": "A00",
                "name": "Barnes Opening: Gedult Gambit",
                "moves": "f3 d5 e4 g6 d4 dxe4 c3"
            },
            {
                "eco": "A00",
                "name": "Barnes Opening: Gedult Gambit",
                "moves": "f3 f5 e4 fxe4 Nc3"
            }
        ],
        ...
    }

    <opening key> is typically:
        "<eco> <name>"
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
