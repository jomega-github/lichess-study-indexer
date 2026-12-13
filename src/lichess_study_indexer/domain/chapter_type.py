"""
Chapter type definition.

Purpose:
    Define the References Project chapter types used to
    classify study chapters.

Notes:
    - The chapter types GAME, GAME_FRAGMENT, ODDS_GAME,
      and NO_MOVES are References Project classifications.
    - Lichess variant chapters are classified using the
      variant names returned by Lichess.
    - LICHESS_VARIANTS defines the variant names recognized
      by the References Project.
"""


# pylint: disable=too-few-public-methods
class ChapterType:
    """References Project chapter types."""
    GAME = "game"                     # a normal game chapter.
    # A game fragment is a chapter with moves that begins from a PGN-defined
    # starting position (Setup == "1"), excluding odds games and Lichess variants.
    GAME_FRAGMENT = "game_fragment"
    ODDS_GAME = "odds_game"           # a chapter whose starting position is
                                      # one of the ones in odds_game_fens.json.
    NO_MOVES = "no_moves"             # a chapter that contains no moves.

    # These are the Lichess variant types.
    CHESS960 = "Chess960"
    THREE_CHECK = "Three-check"
    CRAZYHOUSE = "Crazyhouse"
    KING_OF_THE_HILL = "King of the Hill"
    ANTICHESS = "Antichess"
    ATOMIC = "Atomic"
    HORDE = "Horde"
    RACING_KINGS = "Racing Kings"

    LICHESS_VARIANTS = {
        CHESS960,
        THREE_CHECK,
        CRAZYHOUSE,
        KING_OF_THE_HILL,
        ANTICHESS,
        ATOMIC,
        HORDE,
        RACING_KINGS,
    }

    ALLOWED = {
        GAME,
        GAME_FRAGMENT,
        ODDS_GAME,
        NO_MOVES,
    } | LICHESS_VARIANTS

    DISPLAY_ORDER = [
    CHESS960,
    THREE_CHECK,
    CRAZYHOUSE,
    KING_OF_THE_HILL,
    ANTICHESS,
    ATOMIC,
    HORDE,
    RACING_KINGS,
    NO_MOVES,
    ODDS_GAME,
    GAME_FRAGMENT,
    GAME,
    ]

    DISPLAY_PREFIX = {
        GAME: "Game",
        GAME_FRAGMENT: "Game fragment",
        ODDS_GAME: "Odds game",
        CHESS960: "Chess960",
        ATOMIC: "Atomic",
        CRAZYHOUSE: "Crazyhouse",
        THREE_CHECK: "Three-check",
        KING_OF_THE_HILL: "King of the Hill",
        ANTICHESS: "Antichess",
        HORDE: "Horde",
        RACING_KINGS: "Racing Kings",
        NO_MOVES: None,
    }
