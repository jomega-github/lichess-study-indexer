#!/usr/bin/env python3

"""
Create owned_studies_list.ndjson from the user's
public and private Lichess studies.

This module fetches all study metadata for the configured
user, validates the returned records against the schema, and
writes a cached NDJSON file used by later pipeline stages.
If the cache file already exists, it is loaded instead of
fetching fresh data.
"""

import json
from typing import Any

import requests

from lichess_study_indexer.config.workspace import (
    check_cwd,
)

from lichess_study_indexer.config.repositories import (
    load_auth,
    owned_studies_list_path,
    load_owned_studies_list,
    write_owned_studies_list,
)

from lichess_study_indexer.config.schema_auth import (
    AuthSchema,
)

from lichess_study_indexer.config.schema_owned_studies_list import (
    OwnedStudiesListSchema,
)

from lichess_study_indexer.config.constants import (
    TOKEN_HEADER_PREFIX,
    HTTP_ACCEPT_NDJSON,
    HTTP_HEADER_ACCEPT,
    HTTP_HEADER_AUTHORIZATION,
    LICHESS_STUDIES_BY_USER_ENDPOINT,
    HTTP_STATUS_OK,
    STUDY_ID_LENGTH,
    STUDY_ID_REGEX,
    REQUEST_TIMEOUT_SECONDS,
)


# ------------------------------------------------------------
# Study record validation
# ------------------------------------------------------------
def validate_study_record(record: dict[str, Any]) -> None:
    if not isinstance(record, dict):
        raise TypeError(
            "Study record must be a dict."
        )

    required_keys = OwnedStudiesListSchema.Struct.REQUIRED_KEYS
    optional_keys = OwnedStudiesListSchema.Struct.OPTIONAL_KEYS
    all_keys = required_keys | optional_keys

    # Required keys
    for key in required_keys:
        if key not in record:
            raise ValueError(
                f"Study record missing required key '{key}'."
            )

    # No unexpected keys
    for key in record:
        if key not in all_keys:
            raise ValueError(
                f"Unexpected key '{key}' in study record."
            )

    # Type validation
    for key, expected_type in (
        OwnedStudiesListSchema.Struct.KEY_TYPES.items()
    ):
        value = record[key]

        if not isinstance(value, expected_type):
            raise TypeError(
                f"Key '{key}' must be of type "
                f"{expected_type.__name__}, "
                f"got {type(value).__name__}."
            )

    study_id = record[OwnedStudiesListSchema.Struct.ID]
    if not STUDY_ID_REGEX.match(study_id):
        raise ValueError(
            f"Invalid study id '{study_id}'. "
            f"Study ids must be exactly "
            f"{STUDY_ID_LENGTH} "
            f"alphanumeric characters."
        )


# ------------------------------------------------------------
# Fetch owned studies list
# ------------------------------------------------------------
def fetch_owned_studies_list(
        username: str,
        api_token: str,
) -> list[dict[str, Any]]:
    """
    Load OWNED_STUDIES_LIST_FILENAME if present.
    Otherwise fetch from Lichess and write the NDJSON cache file.
    """

    owned_studies_list_file = owned_studies_list_path()

    # 1. Use cached file if present
    if owned_studies_list_file.exists():
        print(f"Using cached {owned_studies_list_file}")
        return load_owned_studies_list()

    # 2. Fetch from API
    endpoint = f"{LICHESS_STUDIES_BY_USER_ENDPOINT}{username}"
    print(f"Fetching owned studies list from {endpoint}")

    headers = {
        HTTP_HEADER_AUTHORIZATION: f"{TOKEN_HEADER_PREFIX}{api_token}",
        HTTP_HEADER_ACCEPT: HTTP_ACCEPT_NDJSON,
    }

    resp = requests.get(
        endpoint,
        headers=headers,
        timeout=REQUEST_TIMEOUT_SECONDS,
    )
    owned_studies_list: list[dict[str, Any]] = []

    if resp.status_code == HTTP_STATUS_OK:
        for line in resp.text.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
                validate_study_record(obj)
                owned_studies_list.append(obj)
            except json.JSONDecodeError:
                continue
    else:
        raise RuntimeError(
            f"Lichess returned status {resp.status_code} for owned studies"
        )

    # 3. Write NDJSON cache
    write_owned_studies_list(owned_studies_list)
    print(f"Wrote {len(owned_studies_list)} studies to {owned_studies_list_file}")
    return owned_studies_list


# ------------------------------------------------------------
# Main
# ------------------------------------------------------------
def main() -> None:
    try:
        check_cwd()

        auth_root = load_auth()
        auth = auth_root[AuthSchema.TopLevel.KEY]
        username = auth[AuthSchema.Struct.USERNAME]
        api_token = auth[AuthSchema.Struct.API_TOKEN]

        studies = fetch_owned_studies_list(username, api_token)
        print(f"Loaded {len(studies)} owned studies list.")

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) # pylint: disable=raise-missing-from


if __name__ == "__main__":
    main()
