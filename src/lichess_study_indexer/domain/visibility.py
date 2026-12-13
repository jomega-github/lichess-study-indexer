"""
Visibility definition.

Purpose:
    Define the References Project visibility values used
    for studies.

Notes:
    - PUBLIC represents studies that are publicly accessible.
    - PRIVATE represents studies that are not publicly
      accessible.
    - Lichess does not provide an API that directly returns
      study visibility.
    - Visibility is therefore derived by probing study
      endpoints.
    - Lichess Public maps to PUBLIC.
    - Lichess Invite Only maps to PRIVATE.
    - Lichess Unlisted maps to PRIVATE.
"""


# pylint: disable=too-few-public-methods
class Visibility:
    """References Project visibility values."""

    PUBLIC = "PUBLIC"
    PRIVATE = "PRIVATE"

    ALLOWED = {
        PUBLIC,
        PRIVATE,
    }
