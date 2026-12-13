"""
Schema for auth.json.

Purpose:
    Define Lichess user name and API token for read access to studies.
"""
# pylint: disable=too-few-public-methods,missing-class-docstring

import re


class AuthSchema:
    """
    Structure:

        {
            "auth": {
                "username": "my_username",
                "api_token": "my_api_token"
            }
        }

    Invariants:
        - top-level key must exist.
        - the keys in the auth object are required.
        - value of the top level key must be a dict.
        - all string values must not contain leading or trailing whitespace.
        - all string values must be non empty.
        - the username key must be a Lichess user.
        - the api_token must begin with "lip_" and be 20 or 40 characters long.
    """

    # ------------------------------------------------------------
    # Top-level key
    # ------------------------------------------------------------
    class TopLevel:
        KEY = "auth"
        VALUE_TYPE = dict


    # ------------------------------------------------------------
    # Struct
    # ------------------------------------------------------------
    class Struct:
        USERNAME = "username"   # the user's Lichess name.
        API_TOKEN = "api_token" # an API token for reading studies.

        # Required keys
        REQUIRED_KEYS =  {
            USERNAME,
            API_TOKEN,
        }

        # Optional keys (none)
        OPTIONAL_KEYS = set()

        # Expected Python types
        KEY_TYPES = {
            USERNAME: str,
            API_TOKEN: str,
        }

    class Validation:
        # Token constants
        TOKEN_PREFIX = "lip_"
        TOKEN_OLD_LENGTH = 20
        TOKEN_NEW_LENGTH = 40

        # Accept both old (20 chars) and new (40 chars) formats
        TOKEN_REGEX = re.compile(
            rf"^{TOKEN_PREFIX}[A-Za-z0-9]{{{TOKEN_OLD_LENGTH},{TOKEN_NEW_LENGTH}}}$"
        )
