"""
Core constants used throughout the References Project.

This module defines shared constants that are used by multiple parts
of the project, including API endpoints, HTTP request values, study
identifier rules, FEN validation values, download timing parameters,
and other project-wide constants.

Semantics:
- Constants in this module define stable values used throughout the
  system.
- Values in this module should not be duplicated elsewhere in the
  codebase.
- Constants should be grouped by domain such as HTTP, FEN, study IDs,
  or download behavior.

Responsibilities:
- Define project-wide constants.
- Define API endpoint constants.
- Define HTTP protocol constants.
- Define study identifier constants.
- Define FEN-related constants.
- Define download and retry timing constants.

Non-responsibilities:
- File and directory names.
- Path construction.
- Repository logic.
- Validation logic.
- Business logic.

Guideline:
When a value has project-wide meaning and may be referenced by
multiple modules, it should be defined here rather than duplicated
throughout the codebase.
"""

import re

# Study id
STUDY_ID_LENGTH = 8
# Regex for validating study IDs 
STUDY_ID_REGEX = re.compile(rf"^[A-Za-z0-9]{{{STUDY_ID_LENGTH}}}$")

# Request strings.
TOKEN_HEADER_PREFIX = "Bearer "
HTTP_ACCEPT_JSON = "application/json"
HTTP_ACCEPT_NDJSON = "application/x-ndjson"
HTTP_ACCEPT_PGN = "application/x-chess-pgn"
HTTP_HEADER_ACCEPT = "Accept"
HTTP_HEADER_AUTHORIZATION = "Authorization"
HTTP_HEADER_CONTENT_TYPE = "Content-Type"
HTTP_HEADER_USER_AGENT = "User-Agent"
REQUEST_TIMEOUT_SECONDS = 30

# API endpoints
LICHESS_USER_ENDPOINT = "https://lichess.org/api/user/"
LICHESS_STUDIES_BY_USER_ENDPOINT = "https://lichess.org/api/study/by/"
LICHESS_STUDIES_ENDPOINT = "https://lichess.org/api/study/"
LICHESS_ACCOUNT_ENDPOINT = "https://lichess.org/api/account"

# TSV files github location
TSV_BASE_URL = (
    "https://raw.githubusercontent.com/"
    "lichess-org/chess-openings/master"
)
TSV_OPENING_SHARDS = (
    "a",
    "b",
    "c",
    "d",
    "e",
)

# HTTP status codes
HTTP_STATUS_OK = 200
HTTP_STATUS_NOT_FOUND = 404
HTTP_STATUS_UNAUTHORIZED = 401
HTTP_STATUS_BAD_REQUEST = 400
HTTP_STATUS_FORBIDDEN = 403
HTTP_STATUS_TOO_MANY_REQUESTS = 429
HTTP_STATUS_SERVER_ERROR = 500

# PGN fetch timing
# Values in seconds.
# How long to sleep between *successful* PGN requests
PGN_THROTTLE_SECONDS = 0.2
# How long to wait before retrying after a 429 rate limit
PGN_RATE_LIMIT_BACKOFF_SECONDS = 1.0
# How long to wait before retrying after a network exception
PGN_EXCEPTION_BACKOFF_SECONDS = 1.0
# Maximum number of attempts for each PGN fetch
PGN_MAX_ATTEMPTS = 3

# ASCII
ASCII_MAX = 127

# FEN
FEN_RANK_COUNT = 8
FEN_FIELD_COUNT = 6
FEN_STARTING_FULLMOVE = "1"
FEN_STARTING_HALFMOVE = "0"
FEN_CASTLING_VALUES = {"-", "K", "Q", "k", "q"}
FEN_ACTIVE_COLOR_VALUES = {"w", "b"}
FEN_STARTING_MOVE_COLOR_VALUE = "w"
FEN_NO_EN_PASSANT_VALUE = "-"
FEN_EN_PASSANT_REGEX = re.compile(r"^(-|[a-h][36])$")
FEN_RANK_DELIMITER = "/"
FEN_PIECE_PLACEMENT_REGEX = re.compile(
    rf"^[PNBRQKpnbrqk1-8]+({FEN_RANK_DELIMITER}[PNBRQKpnbrqk1-8]+){{7}}$"
)

# Estimated speed in seconds to download one study
STUDIES_PER_SECOND = 0.75
# Fallback time in seconds to download all studies.
TOTAL_DOWNLOAD_TIME_ALL_STUDIES = 15 * 60
# Elapsed time threshold in seconds when we recompute remaining time
# for the download.
ELAPSED_TIME_THRESHOLD = 5.0
