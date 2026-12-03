"""
Schema for pgn_blocks.json.

Purpose:
    Contains parsed chapter PGN data and related metadata for all
    study chapters.
"""


class PgnBlocksSchema:
    """
    Schema for pgn_blocks.json.

    Structure:

        {
            "pgn_blocks": [
                {
                    "pgn_tags",
                    "comment",
                    "has_moves",
                    "is_annotated_chapter",
                    "chapter_type",
                    "mainline_normalized",
                    "mainline_hash"
                },
                ...
            ]
        }

    Invariants:
        - top-level key must exist.
        - the keys in the studies object are required.
        - no optional keys.
        - keys comment, and mainline_normalized may be empty string.
        - each pgn_block is a chapter in a study.
        - a chapter is annotated if meaningful annotation text remains
          after comment normalization and filtering.
    """

    # ------------------------------------------------------------
    # Top-level key
    # ------------------------------------------------------------
    class TopLevel:
        KEY = "pgn_blocks"   # list[Struct]

    # ------------------------------------------------------------
    # Struct
    # ------------------------------------------------------------
    class Struct:
        PGN_TAGS = "pgn_tags"           # a list of raw pgn tags.
        COMMENT = "comment"             # all the *user* comments combined.
        HAS_MOVES = "has_moves"         # true if the chapter has moves.
        IS_ANNOTATED_CHAPTER = "is_annotated_chapter" # true if the chapter is
                                                      # *user* annotated.
        CHAPTER_TYPE = "chapter_type"   # the type of the chapter.
                                        # "game", "game_fragment", "no_moves",
                                        # "odds_game", or Lichess variant name.
        MAINLINE_NORMALIZED = "mainline_normalized"
                                        # the mainline SAN moves normalized.
        MAINLINE_HASH = "mainline_hash" # SHA-1 digest or null if no moves.

        REQUIRED_KEYS = {
            PGN_TAGS,
            COMMENT,
            HAS_MOVES,
            IS_ANNOTATED_CHAPTER,
            CHAPTER_TYPE,
            MAINLINE_NORMALIZED,
            MAINLINE_HASH,
        }

        OPTIONAL_KEYS = set()

        KEY_TYPES = {
            PGN_TAGS: list,
            COMMENT: str,
            HAS_MOVES: bool,
            IS_ANNOTATED_CHAPTER: bool,
            CHAPTER_TYPE: str,
            MAINLINE_NORMALIZED: str,
            MAINLINE_HASH: (str, type(None)),
        }

        # Per-item type for pgn_tags
        PGN_TAG_ITEM_TYPE = str
