"""
Schema for study_info_concepts.json.

Purpose:
    Defines study metadata, including concept alias hits within a
    chapter.
"""


class StudyInfoConceptsSchema:
    """
    Schema for study_info_concepts.json.

    Top-level structure:
        {
            "studies": [
                {
                    "id",
                    "name",
                    "createdAt",
                    "updatedAt",
                    "owner",
                    "visibility",
                    "is_annotated_study",
                    "is_wip_study",
                    "study_type",
                    "is_clone_study",
                    "chapters"
                },
                ...
            ]
        }

    Invariants:
        - top-level key must exist.
        - All the rules from schema_study_info.py apply.
        - The only new key is "alias_hits" in each chapter.
    """

    # ------------------------------------------------------------
    # Top-level key
    # ------------------------------------------------------------
    class TopLevel:
        KEY = "studies"   # list[Struct]

    # ------------------------------------------------------------
    # Chapter struct
    # ------------------------------------------------------------
    class ChapterStruct:
        # Every PGN tag and value from the chapter block becomes
        # a key/value pair in this struct. If a PGN tag does not
        # actually occur in the chapter, then it is set to "",
        # and the tag name is added to NONOCCURING_PGN_TAGS.
        # Special handline is given to the "Event" tag.
        # If it is not actually set in the chapter, then Lichess
        # sets it in the download to StudyName + ": " + ChapterName.
        # We leave that alone but add "Event" to the NONOCCURING_PGN_TAGS.
        NUMBER = "chapter_number"             # Lichess chapter number.
        PGN_BLOCK_INDEX = "pgn_block_index"   # pgn block index. 0 indexed.

        COMMENT = "comment"                   # all the comments combined.
        HAS_MOVES = "has_moves"               # true if the chapter has moves.
        IS_ANNOTATED_CHAPTER = "is_annotated_chapter" # true if the chapter is
                                                      # annotated.
        CHAPTER_TYPE = "chapter_type"   # the type of the chapter.
                                        # "game", "game_fragment", "no_moves",
                                        # "odds_game", or Lichess variant name.
        MAINLINE_NORMALIZED = "mainline_normalized"
                                        # the mainline SAN moves normalized.
        MAINLINE_HASH = "mainline_hash" # SHA-1 digest or null if no moves.

        ALIAS_HITS = "alias_hits"

        # PGN tags not occuring.
        # NOTE WELL: "Event" always occurs in the download, but it may
        #            be a Lichess generated value if "Event" did not
        #            get set in the chapter. Hence, "Event" is considered
        #            not occuring if Lichess set it. In this way we
        #            can later warn the user of actual missing tags in the
        #            chapter.
        NONOCCURING_PGN_TAGS = "nonoccuring_pgn_tags"

        KEY_TYPES = {
            NUMBER: int,
            PGN_BLOCK_INDEX: int,
            COMMENT: str,
            HAS_MOVES: bool,
            IS_ANNOTATED_CHAPTER: bool,
            CHAPTER_TYPE: str,
            MAINLINE_NORMALIZED: str,
            MAINLINE_HASH: (str, type(None)),
            NONOCCURING_PGN_TAGS: list[str],
            ALIAS_HITS: list,
        }

    # ------------------------------------------------------------
    # Struct for a study
    # ------------------------------------------------------------
    class Struct:
        ID = "id"                 # study id.
        NAME = "name"             # name of the study.
        CREATED_AT = "createdAt"  # Unix ms timestamp for created time.
        UPDATED_AT = "updatedAt"  # Unix ms timestamp for last update time.
        OWNER = "owner"           # lichess owner of the study.
        VISIBILITY = "visibility" # PUBLIC or PRIVATE.

        IS_ANNOTATED_STUDY = "is_annotated_study" # true if an annotated study.
                   # a study is annotated if any of its chapters are annotated.
        IS_WIP_STUDY = "is_wip_study" # true if the study is a WIP study.
        STUDY_TYPE = "study_type"     # defined by study_classification.
        IS_CLONE_STUDY = "is_clone_study" # true if the study is a clone.

        CHAPTERS = "chapters"    # a list of all the chapters in the study.

        REQUIRED_KEYS = {
            ID,
            NAME,
            CREATED_AT,
            UPDATED_AT,
            OWNER,
            VISIBILITY,
            IS_ANNOTATED_STUDY,
            IS_WIP_STUDY,
            STUDY_TYPE,
            IS_CLONE_STUDY,
            CHAPTERS,
        }

        KEY_TYPES = {
            ID: str,
            NAME: str,
            OWNER: str,
            CREATED_AT: int,
            UPDATED_AT: int,
            VISIBILITY: str,
            IS_ANNOTATED_STUDY: bool,
            IS_WIP_STUDY: bool,
            STUDY_TYPE: str,
            IS_CLONE_STUDY: bool,
            CHAPTERS: list,   # list[ChapterStruct]
        }

    # ------------------------------------------------------------
    # Allowed visibility values
    # ------------------------------------------------------------
    class Visibility:
        PUBLIC = "PUBLIC"
        PRIVATE = "PRIVATE"
        ALLOWED = {PUBLIC, PRIVATE}
