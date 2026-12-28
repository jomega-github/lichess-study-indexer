"""
Schema for odds_game_fens.json.

Purpose:
    Defines the odds game FENs for the player indexer.
"""
# pylint: disable=too-few-public-methods,missing-class-docstring


class OddsGameFensSchema:
    """
    Structure:

        {
            "odds_game_fens": [
                "8/8/8/8/8/8/8/8 w - - 0 1",
                ...
            ]
        }

    Invariants:
        - top-level key must exist
        - value of top-level key must be a non-empty list of FENs for odds games.
        - all string values must not contain leading or trailing whitespace.
        - each item must be a FEN with:
            * 6 fields
            * 8 ranks
            * active color 'w'
            * castling rights
            * en passant '-'
            * halfmove '0'
            * fullmove '1'
        - no duplicate detection.
        - no semantic chess validation. only checked for "FEN-shaped string".
        - fallback to package default if missing.
    """

    # ------------------------------------------------------------
    # Top-level key
    # ------------------------------------------------------------
    class TopLevel:
        KEY = "odds_game_fens"
        VALUE_TYPE = list
