"""
Schema for pgn_blocks.json.

Purpose:
    Contains parsed chapter PGN data and related metadata for all
    study chapters.
"""


class PgnBlocksSchema:
    """
    Structure:

        {
            "pgn_blocks": [
                {
                    "pgn_tags": [
                        "[Event \"Birmingham sim\"]",
                        "[Site \"Birmingham\"]",
                        "[Date \"1858.??.??\"]",
                        "[White \"Morphy, Paul\"]",
                        "[Black \"Carr, J.\"]",
                        "[Result \"1-0\"]",
                        "[Annotator \"Game 1\"]",
                        "[Variant \"Standard\"]",
                        "[ECO \"B00\"]",
                        "[Opening \"Carr Defense\"]",
                        "[StudyName \"A First Book of Morphy: 1-60: Frisco Del Rosario\"]",
                        "[ChapterName \"Morphy, Paul - Carr, J.\"]",
                        "[ChapterURL \"https://lichess.org/study/MNnC56w2/Nz4h4QaM\"]",
                        "[Orientation \"white\"]"
                    ],
                    "comment": "[Last Modified: 1/21/2021] - 1-0 White wins by checkmate.",
                    "has_moves": true,
                    "is_annotated_chapter": false,
                    "chapter_type": "game",
                    "mainline_normalized": "e4 h6 d4 a5 Bd3 b6 Ne2 e6 O-O Ba6
                                            c4 Nf6 e5 Nh7 f4 Be7 Ng3 d5 Qg4 O-O
                                            Nh5 g5 fxg5 hxg5 Bxh7+ Kh8 Nf6 dxc4
                                            Bc2 Qxd4+ Qxd4 Bc5 Qxc5 bxc5 Bxg5
                                            Nc6 Rf3 Kg7 Bh6+ Kxh6 Rh3+ Kg5 Rh5+
                                            Kf4 Kf2 Rg8 g3+ Rxg3 hxg3#",
                    "mainline_hash": "4b4840d5910a173325ba997565b98ac48c2d1b93"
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
                                        # See chapter_type.py.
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


def extract_tag_fields(tag_lines: list[str]) -> dict[str, str]:
    fields: dict[str, str] = {}
    for line in tag_lines:
        inner = line.strip()[1:-1]
        key, val = inner.split(" ", 1)
        val = val.strip().strip('"')
        fields[key] = val
    return fields
