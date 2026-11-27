#!/usr/bin/env python3

"""
Validate auth.json.

This script validates the structure and contents of auth.json.

Validation includes:

- Schema validation against AuthSchema.
- Username format validation.
- API token format validation.
- Verification that the configured Lichess username exists.
- Verification that the configured API token is valid.

The validator exits with a non-zero status if any check fails.
"""

from pathlib import Path
from typing import Any

import requests

from lichess_study_indexer.config.workspace import (
    check_cwd,
)

from lichess_study_indexer.config.repositories import (
    auth_path,
    load_auth,
)

from lichess_study_indexer.config.schema_auth import (
    AuthSchema,
)

from lichess_study_indexer.config.constants import (
    TOKEN_HEADER_PREFIX,
    HTTP_ACCEPT_JSON,
    HTTP_HEADER_ACCEPT,
    HTTP_HEADER_AUTHORIZATION,
    LICHESS_USER_ENDPOINT,
    LICHESS_ACCOUNT_ENDPOINT,
    HTTP_STATUS_OK,
    HTTP_STATUS_NOT_FOUND,
    HTTP_STATUS_UNAUTHORIZED,
    REQUEST_TIMEOUT_SECONDS,
)

from lichess_study_indexer.config.validation import (
    validate_string,
    validate_type,
    validate_top_level_key,
    validate_keys,
)


def validate_structure(root: Any, path: Path) -> dict[str, Any]:
    validate_type(root, dict, "root object", path)

    auth = validate_top_level_key(
        root,
        AuthSchema.TopLevel.KEY,
        AuthSchema.TopLevel.VALUE_TYPE,
        path,
    )

    validate_keys(
        auth,
        AuthSchema.Struct.REQUIRED_KEYS,
        AuthSchema.Struct.OPTIONAL_KEYS,
        AuthSchema.Struct.KEY_TYPES,
        "auth",
        path,
    )

    validate_string(
        auth[AuthSchema.Struct.USERNAME],
        "username",
        path,
    )

    validate_string(
        auth[AuthSchema.Struct.API_TOKEN],
        "api_token",
        path,
    )

    return auth


# ------------------------------------------------------------
# API token format validation
# ------------------------------------------------------------


def validate_token_format(token: str, path: Path) -> None:
    if not AuthSchema.Validation.TOKEN_REGEX.match(token):
        raise ValueError(
            f"In {path}, "
            "invalid Lichess API token format.\n"
            f"Token must start with "
            f"'{AuthSchema.Validation.TOKEN_PREFIX}' "
            f"and be "
            f"{AuthSchema.Validation.TOKEN_OLD_LENGTH} "
            f"or "
            f"{AuthSchema.Validation.TOKEN_NEW_LENGTH} "
            f"alphanumeric characters."
        )


# ------------------------------------------------------------
# Lichess username validation
# ------------------------------------------------------------


def validate_username_exists(username: str) -> None:
    url = f"{LICHESS_USER_ENDPOINT}{username}"

    resp = requests.get(
        url,
        headers={
            HTTP_HEADER_ACCEPT: HTTP_ACCEPT_JSON,
        },
        timeout=REQUEST_TIMEOUT_SECONDS,
    )

    if resp.status_code == HTTP_STATUS_NOT_FOUND:
        raise ValueError(
            f"Lichess user '{username}' does not exist."
        )

    if resp.status_code != HTTP_STATUS_OK:
        raise ValueError(
            f"Unexpected response validating "
            f"username '{username}': "
            f"HTTP {resp.status_code}"
        )


# ------------------------------------------------------------
# API token validation
# ------------------------------------------------------------


def validate_token_works(token: str) -> None:
    headers = {
        HTTP_HEADER_AUTHORIZATION:
            f"{TOKEN_HEADER_PREFIX}{token}",
        HTTP_HEADER_ACCEPT:
            HTTP_ACCEPT_JSON,
    }

    resp = requests.get(
        LICHESS_ACCOUNT_ENDPOINT,
        headers=headers,
        timeout=REQUEST_TIMEOUT_SECONDS,
    )

    if resp.status_code == HTTP_STATUS_UNAUTHORIZED:
        raise ValueError(
            "API token is invalid or expired."
        )

    if resp.status_code != HTTP_STATUS_OK:
        raise ValueError(
            f"Unexpected response validating "
            f"API token: HTTP {resp.status_code}"
        )


def main() -> None:
    try:
        check_cwd()

        path = auth_path()
        root = load_auth()

        auth = validate_structure(root, path)

        validate_token_format(
            auth[AuthSchema.Struct.API_TOKEN],
            path
        )

        validate_username_exists(
            auth[AuthSchema.Struct.USERNAME]
        )

        validate_token_works(
            auth[AuthSchema.Struct.API_TOKEN]
        )

        print(f"{path} validation passed.")

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) # pylint: disable=raise-missing-from


if __name__ == "__main__":
    main()
