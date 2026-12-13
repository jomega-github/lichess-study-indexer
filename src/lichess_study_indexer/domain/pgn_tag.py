"""
PGN tag definitions.

Purpose:
    Defines the PGN tags interpreted by the References Project.

Notes:
- All other PGN tags must be treated as opaque and copied verbatim.
- This schema intentionally does NOT attempt to define a global PGN standard.
- This schema only defines tags that the pipeline interprets.
"""

# ---------------------------------------------------------------------------
# PGN tags interpreted by the References Project
# ---------------------------------------------------------------------------


# pylint: disable=too-few-public-methods
class PgnTagSchema:
    """References Project PGN tag handling."""
    class Tag:
        """References Project PGN tags."""
        ANNOTATOR = "Annotator"
        BLACK = "Black"
        BLACKCOUNTRY = "BlackCountry"
        BLACKELO = "BlackElo"
        BLACKFIDEID = "BlackFideId"
        BLACKTEAM = "BlackTeam"
        BLACKTITLE = "BlackTitle"
        BOARD = "Board"
        CHAPTERMODE = "ChapterMode"
        CHAPTERNAME = "ChapterName"
        CHAPTERURL = "ChapterURL"
        DATE = "Date"
        ECO = "ECO"
        EVENT = "Event"
        FEN = "FEN"
        OPENING = "Opening"
        ORIENTATION = "Orientation"
        RESULT = "Result"
        ROUND = "Round"
        SETUP = "SetUp"
        SITE = "Site"
        STUDYNAME = "StudyName"
        TERMINATION = "Termination"
        TIMECONTROL = "TimeControl"
        UTCDATE = "UTCDate"
        UTCTIME = "UTCTime"
        VARIANT = "Variant"
        WHITE = "White"
        WHITECOUNTRY = "WhiteCountry"
        WHITEELO = "WhiteElo"
        WHITEFIDEID = "WhiteFideId"
        WHITETEAM = "WhiteTeam"
        WHITETITLE = "WhiteTitle"

        # Set of all interpreted tags
        # Ordered list. Order is preserved in generated chapter
        # dictionaries so study_info.json remains deterministic.
        INTERPRETED_TAGS = [
            ANNOTATOR,
            BLACK,
            BLACKCOUNTRY,
            BLACKELO,
            BLACKFIDEID,
            BLACKTEAM,
            BLACKTITLE,
            BOARD,
            CHAPTERMODE,
            CHAPTERNAME,
            CHAPTERURL,
            DATE,
            ECO,
            EVENT,
            FEN,
            OPENING,
            ORIENTATION,
            RESULT,
            ROUND,
            SETUP,
            SITE,
            STUDYNAME,
            TERMINATION,
            TIMECONTROL,
            UTCDATE,
            UTCTIME,
            VARIANT,
            WHITE,
            WHITECOUNTRY,
            WHITEELO,
            WHITEFIDEID,
            WHITETEAM,
            WHITETITLE
        ]


def extract_tag_fields(tag_lines: list[str]) -> dict[str, str]:
    fields: dict[str, str] = {}
    for line in tag_lines:
        inner = line.strip()[1:-1]
        key, val = inner.split(" ", 1)
        val = val.strip().strip('"')
        fields[key] = val
    return fields
