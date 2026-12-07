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

from lichess_study_indexer.infrastructure.workspace import (
    check_cwd,
)

from lichess_study_indexer.infrastructure.repositories import (
    load_auth,
    owned_public_studies_list_path,
    load_owned_public_studies_list,
    write_owned_public_studies_list,
)

from lichess_study_indexer.infrastructure.constants import (
    LICHESS_STUDIES_BY_USER_ENDPOINT,
    HTTP_HEADER_ACCEPT,
    HTTP_ACCEPT_NDJSON,
    HTTP_STATUS_OK,
    REQUEST_TIMEOUT_SECONDS,
)

from lichess_study_indexer.config.schema_auth import (
    AuthSchema,
)

from lichess_study_indexer.config.schema_study_records import (
    validate_study_record,
)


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
