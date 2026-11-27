# ---------------------------------------------------------------------------
# PGN tags that the pipeline interprets
# ---------------------------------------------------------------------------

# Standard PGN tags (original spec + widely used extensions)
PGN_TAG_SETUP = "SetUp"
PGN_TAG_FEN = "FEN"
PGN_TAG_VARIANT = "Variant"
PGN_TAG_WHITE = "White"
PGN_TAG_BLACK = "Black"
PGN_TAG_SITE = "Site"
PGN_TAG_DATE = "Date"

# ---------------------------------------------------------------------------
# Lichess-specific PGN extensions
# ---------------------------------------------------------------------------

PGN_TAG_CHAPTER_URL = "ChapterURL"
PGN_TAG_CHAPTER_NAME = "ChapterName"
PGN_TAG_STUDY_NAME = "StudyName"   # non-authoritative; used only for checking

# ---------------------------------------------------------------------------
# Set of all interpreted tags
# ---------------------------------------------------------------------------

PGN_INTERPRETED_TAGS = {
    PGN_TAG_SETUP,
    PGN_TAG_FEN,
    PGN_TAG_VARIANT,
    PGN_TAG_WHITE,
    PGN_TAG_BLACK,
    PGN_TAG_SITE,
    PGN_TAG_DATE,
    PGN_TAG_CHAPTER_URL,
    PGN_TAG_CHAPTER_NAME,
    PGN_TAG_STUDY_NAME,
}

# ---------------------------------------------------------------------------
# Notes:
# - All other PGN tags must be treated as opaque and copied verbatim.
# - This schema intentionally does NOT attempt to define a global PGN standard.
# - This schema only defines tags that the pipeline interprets.
# ---------------------------------------------------------------------------
