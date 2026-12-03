#!/usr/bin/env python3

"""
Create owned_public_studies_list.ndjson from the user's
public Lichess studies.

This module fetches public study metadata for the configured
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
    owned_public_studies_list_path,
    load_owned_public_studies_list,
    write_owned_public_studies_list,
)

from lichess_study_indexer.config.schema_auth import (
    AuthSchema,
)

from lichess_study_indexer.config.schema_owned_studies_list import (
    OwnedStudiesListSchema,
)

from lichess_study_indexer.config.constants import (
    LICHESS_STUDIES_BY_USER_ENDPOINT,
    HTTP_HEADER_ACCEPT,
    HTTP_ACCEPT_NDJSON,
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
# Fetch public studies list
# ------------------------------------------------------------


def fetch_owned_public_studies_list(
        username: str,
) -> list[dict[str, Any]]:
    """
    Load OWNED_PUBLIC_STUDIES_LIST_FILENAME if present.
    Otherwise fetch from Lichess and write the NDJSON cache file.
    """

    output_file = owned_public_studies_list_path()

    # 1. Use cached file if present
    if output_file.exists():
        print(f"Using cached {output_file}")
        return load_owned_public_studies_list()

    # 2. Fetch from API
    endpoint = f"{LICHESS_STUDIES_BY_USER_ENDPOINT}{username}"
    print(f"Fetching public study list from {endpoint}")

    resp = requests.get(
        endpoint,
        headers={HTTP_HEADER_ACCEPT: HTTP_ACCEPT_NDJSON},
        timeout=REQUEST_TIMEOUT_SECONDS,
    )

    public_studies_list: list[dict[str, Any]] = []

    if resp.status_code == HTTP_STATUS_OK:
        for line in resp.text.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
                validate_study_record(obj)
                public_studies_list.append(obj)
            except json.JSONDecodeError:
                continue
    else:
        raise RuntimeError(
            f"Lichess returned status {resp.status_code} for "
            "owned public studies")

    # 3. Write NDJSON cache
    write_owned_public_studies_list(public_studies_list)
    print(f"Wrote {len(public_studies_list)} studies to {output_file}")
    return public_studies_list


# ------------------------------------------------------------
# Main
# ------------------------------------------------------------


def main() -> None:
    try:
        check_cwd()

        auth_root = load_auth()
        auth = auth_root[AuthSchema.TopLevel.KEY]
        username = auth[AuthSchema.Struct.USERNAME]

        public_studies = fetch_owned_public_studies_list(username)
        print(f"Loaded {len(public_studies)} public studies list.")

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) # pylint: disable=raise-missing-from


if __name__ == "__main__":
    main()
