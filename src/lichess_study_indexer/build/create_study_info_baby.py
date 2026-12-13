#!/usr/bin/env python3

"""
Create study_info_baby.json and all_studies.pgn from Lichess studies.

This module loads the configured study list, determines
study visibility and accessibility, downloads study
metadata and PGN content, and produces the study_info_baby
intermediate representation together with a combined PGN
file containing all accessible studies.

Owned studies use locally cached metadata. Unowned studies
are probed to determine whether they are public, private,
or inaccessible before metadata and PGN are retrieved.
"""

import time
from typing import Any, Optional
import requests
from requests.exceptions import RequestException

from lichess_study_indexer.infrastructure.workspace import (
    check_cwd,
)

from lichess_study_indexer.infrastructure.repositories import (
    load_auth,
    load_owned_studies_list,
    load_owned_public_studies_list,
    load_dead_studies,
    load_studies_list,
    study_info_baby_path,
    all_studies_pgn_path,
    write_study_info_baby,
)

from lichess_study_indexer.infrastructure.constants import (
    TOKEN_HEADER_PREFIX,
    HTTP_HEADER_AUTHORIZATION,
    HTTP_HEADER_ACCEPT,
    HTTP_ACCEPT_JSON,
    HTTP_ACCEPT_PGN,
    LICHESS_STUDIES_ENDPOINT,
    HTTP_STATUS_OK,
    HTTP_STATUS_FORBIDDEN,
    HTTP_STATUS_NOT_FOUND,
    HTTP_STATUS_TOO_MANY_REQUESTS,
    PGN_THROTTLE_SECONDS,
    PGN_RATE_LIMIT_BACKOFF_SECONDS,
    PGN_EXCEPTION_BACKOFF_SECONDS,
    PGN_MAX_ATTEMPTS,
    REQUEST_TIMEOUT_SECONDS,
)

from lichess_study_indexer.domain.visibility import (
    Visibility,
)

from lichess_study_indexer.domain.study_utils import (
    extract_study_ids,
)

from lichess_study_indexer.config.schema_study_records import (
    StudyRecordsSchema,
    get_study_ids_list,
)

from lichess_study_indexer.config.schema_auth import (
    AuthSchema,
)

from lichess_study_indexer.config.schema_studies_list import (
    StudiesListSchema,
)

from lichess_study_indexer.config.schema_study_info_baby import (
    StudyInfoBabySchema
)


def fetch_study_metadata(
        study_id: str, api_token: str
)-> tuple[dict[str, Any], int]:
    url = f"{LICHESS_STUDIES_ENDPOINT}{study_id}"
    headers = {
        HTTP_HEADER_AUTHORIZATION: f"{TOKEN_HEADER_PREFIX}{api_token}",
        HTTP_HEADER_ACCEPT: HTTP_ACCEPT_JSON,
    }

    printed_bang = False

    for _ in range(PGN_MAX_ATTEMPTS):
        try:
            resp = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT_SECONDS)

            # Retry on rate limit
            if resp.status_code == HTTP_STATUS_TOO_MANY_REQUESTS:
                print("!", end="")
                printed_bang = True
                time.sleep(PGN_RATE_LIMIT_BACKOFF_SECONDS)
                continue

            # Throttle to avoid rate limiting
            time.sleep(PGN_THROTTLE_SECONDS)

            if printed_bang:
                print()

            return resp.json(), resp.status_code

        except RequestException:
            # Network hiccup, timeout, connection reset, etc.
            print("!", end="")
            printed_bang = True
            time.sleep(PGN_EXCEPTION_BACKOFF_SECONDS)

    if printed_bang:
        print()

    # All retries failed
    return {}, -1


def fetch_pgn_public(study_id: str) -> tuple[str, int]:
    url = f"{LICHESS_STUDIES_ENDPOINT}{study_id}.pgn"
    headers = {HTTP_HEADER_ACCEPT: HTTP_ACCEPT_PGN}

    printed_bang = False

    for _ in range(PGN_MAX_ATTEMPTS):
        try:
            resp = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT_SECONDS)

            # Retry on rate limit
            if resp.status_code == HTTP_STATUS_TOO_MANY_REQUESTS:
                print("!", end="")
                printed_bang = True
                time.sleep(PGN_RATE_LIMIT_BACKOFF_SECONDS)
                continue

            # Throttle to avoid rate limiting
            time.sleep(PGN_THROTTLE_SECONDS)

            if printed_bang:
                print()

            return resp.text, resp.status_code

        except RequestException:
            # Network hiccup, timeout, connection reset, etc.
            print("!", end="")
            printed_bang = True
            time.sleep(PGN_EXCEPTION_BACKOFF_SECONDS)

    # All retries failed
    if printed_bang:
        print()

    return "", -1


def fetch_pgn_auth(study_id: str, api_token: str) -> tuple[str, int]:
    url = f"{LICHESS_STUDIES_ENDPOINT}{study_id}.pgn"
    headers = {
        HTTP_HEADER_AUTHORIZATION: f"{TOKEN_HEADER_PREFIX}{api_token}",
        HTTP_HEADER_ACCEPT: HTTP_ACCEPT_PGN,
    }

    printed_bang = False

    for _ in range(PGN_MAX_ATTEMPTS):
        try:
            resp = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT_SECONDS)

            # Retry on rate limit
            if resp.status_code == HTTP_STATUS_TOO_MANY_REQUESTS:
                print("!", end="")
                printed_bang = True
                time.sleep(PGN_RATE_LIMIT_BACKOFF_SECONDS)
                continue

            # Throttle to avoid rate limiting
            time.sleep(PGN_THROTTLE_SECONDS)

            if printed_bang:
                print()

            return resp.text, resp.status_code

        except RequestException:
            # Network hiccup, timeout, connection reset, etc.
            print("!", end="")
            printed_bang = True
            time.sleep(PGN_EXCEPTION_BACKOFF_SECONDS)

    # All retries failed
    if printed_bang:
        print()

    return "", -1


def classify_unowned(
        study_id: str,
        api_token: str,
) -> tuple[str, Optional[str]]:
    public_pgn, public_status = fetch_pgn_public(study_id)

    if public_status == HTTP_STATUS_OK:
        return Visibility.PUBLIC, public_pgn

    auth_pgn, auth_status = fetch_pgn_auth(study_id, api_token)

    if auth_status == HTTP_STATUS_OK:
        return Visibility.PRIVATE, auth_pgn

    if auth_status in (HTTP_STATUS_FORBIDDEN, HTTP_STATUS_NOT_FOUND):
        return "NO_ACCESS", None

    return "UNKNOWN", None


def process_owned_study(
    sid: str,
    api_token: str,
    public_ids: set[str],
    owned_meta: dict[str, dict[str,Any]],
    username: str,
) -> tuple[dict[str, Any], str]:
    visibility = (
        Visibility.PUBLIC
        if sid in public_ids
        else Visibility.PRIVATE
    )
    print(f"  {visibility} owned")

    meta = owned_meta[sid]

    pgn_text, status = fetch_pgn_auth(sid, api_token)
    if status != HTTP_STATUS_OK:
        raise RuntimeError(
            f"Owned study {sid} returned unexpected PGN status {status}"
        )

    study_entry = {
        StudyInfoBabySchema.Struct.ID: sid,
        StudyInfoBabySchema.Struct.OWNER: username,
        StudyInfoBabySchema.Struct.NAME: meta[
            StudyRecordsSchema.Struct.NAME],
        StudyInfoBabySchema.Struct.CREATED_AT: meta[
            StudyRecordsSchema.Struct.CREATED_AT],
        StudyInfoBabySchema.Struct.UPDATED_AT: meta[
            StudyRecordsSchema.Struct.UPDATED_AT],
        StudyInfoBabySchema.Struct.VISIBILITY: visibility,
    }

    return study_entry, pgn_text


def process_unowned_study(
    sid: str,
    api_token: str,
) -> tuple[Optional[dict[str, Any]], Optional[str]]:
    print("  UNOWNED -> probing PUBLIC/PRIVATE/NO_ACCESS")

    visibility, pgn_text = classify_unowned(
        sid,
        api_token,
    )

    print(f"  {visibility} unowned")

    if visibility not in (
        Visibility.PUBLIC,
        Visibility.PRIVATE,
    ):
        print(
            f"  WARNING: Study {sid} visibility={visibility}, skipping."
        )
        return None, None

    meta, meta_status = fetch_study_metadata(
        sid,
        api_token,
    )

    if meta_status != HTTP_STATUS_OK:
        print(
            f"  WARNING: Metadata for unowned study {sid}"
            f" returned status {meta_status}"
        )
        return None, None

    study_entry = {
        StudyInfoBabySchema.Struct.ID: sid,
        StudyInfoBabySchema.Struct.OWNER: "unknown",
        StudyInfoBabySchema.Struct.NAME: meta[
            StudyRecordsSchema.Struct.NAME],
        StudyInfoBabySchema.Struct.CREATED_AT: meta[
            StudyRecordsSchema.Struct.CREATED_AT],
        StudyInfoBabySchema.Struct.UPDATED_AT: meta[
            StudyRecordsSchema.Struct.UPDATED_AT],
        StudyInfoBabySchema.Struct.VISIBILITY: visibility,
    }

    return study_entry, pgn_text or ""


# pylint: disable=too-many-locals
def build_outputs() -> None:
    # Resolve paths using helpers
    study_info_baby_file = study_info_baby_path()
    all_studies_pgn_file = all_studies_pgn_path()

    # Load required inputs
    auth_root = load_auth()
    auth = auth_root[AuthSchema.TopLevel.KEY]
    username = auth[AuthSchema.Struct.USERNAME]
    api_token = auth[AuthSchema.Struct.API_TOKEN]

    owned_list = load_owned_studies_list()
    owned_meta = {
        obj[StudyRecordsSchema.Struct.ID]: obj
        for obj in owned_list
    }

    owned_ids = set(owned_meta.keys())
    public_ids = set(get_study_ids_list(load_owned_public_studies_list()))
    dead_ids = set(load_dead_studies())
    requested_study_records = load_studies_list()[StudiesListSchema.TopLevel.KEY]
    requested_ids = extract_study_ids(requested_study_records)

    merged: list[dict[str, Any]] = []
    pgn_output: list[str] = []

    for sid in requested_ids:
        print(f"Checking study {sid}...")

        if sid in dead_ids:
            print(f"  WARNING: Study {sid} is DEAD and will be skipped.")
            continue

        # Owned studies
        if sid in owned_ids:
            study_entry, pgn_text = process_owned_study(
                sid,
                api_token,
                public_ids,
                owned_meta,
                username,
            )
            merged.append(study_entry)
            pgn_output.append(pgn_text)
            continue

        # Unowned study
        study_entry, pgn_text = process_unowned_study(sid, api_token)
        if study_entry is not None:
            merged.append(study_entry)
            pgn_output.append(pgn_text)

    # Write outputs
    write_study_info_baby({StudyInfoBabySchema.TopLevel.KEY: merged})

    with all_studies_pgn_file.open("w", encoding="utf-8") as f:
        for block in pgn_output:
            f.write(block)

    print(f"Wrote {study_info_baby_file} and {all_studies_pgn_file}")


def main() -> None:
    try:
        check_cwd()
        build_outputs()
    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) # pylint: disable=raise-missing-from


if __name__ == "__main__":
    main()
