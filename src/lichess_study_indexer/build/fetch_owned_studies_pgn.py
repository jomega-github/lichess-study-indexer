#!/usr/bin/env python3
import json
import time
import requests
from pathlib import Path
from typing import Any

from lichess_study_indexer.config.workspace import (
    check_cwd,
)

from lichess_study_indexer.config.json_utils import (
    check_cwd,
)

from lichess_study_indexer.config.repositories import (
    load_auth,
    owned_studies_list_path,
    owned_studies_pgn_path,
    load_owned_studies_pgn,
)

from lichess_study_indexer.config.schema_auth import (
    AuthSchema,
)

from lichess_study_indexer.config.constants import (
    TOKEN_HEADER_PREFIX,
    HTTP_HEADER_ACCEPT,
    HTTP_HEADER_AUTHORIZATION,
    HTTP_ACCEPT_PGN,
    LICHESS_STUDIES_BY_USER_ENDPOINT,
    HTTP_STATUS_OK,
    STUDIES_PER_SECOND,
    TOTAL_DOWNLOAD_TIME_ALL_STUDIES,
    ELAPSED_TIME_THRESHOLD,
)


# ------------------------------------------------------------
# Utility
# ------------------------------------------------------------
def format_time(seconds: float) -> str:
    seconds = int(seconds)
    m, s = divmod(seconds, 60)
    h, m = divmod(m, 60)
    if h > 0:
        return f"{h:02d}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


# ------------------------------------------------------------
# Estimate total time based on number of studies
# ------------------------------------------------------------
def estimate_total_seconds(owned_studies_list_file: Path) -> float:
    """
    Estimate total download time based on number of studies
    and empirically measured throughput.
    """
    if not owned_studies_list_file.exists():
        print(f"Warning: {owned_studies_list_file} not found. Using fallback estimate.")
        return TOTAL_DOWNLOAD_TIME_ALL_STUDIES

    count = 0
    with owned_studies_list_file.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                count += 1

    estimated_seconds = count / STUDIES_PER_SECOND
    print(f"Detected {count} studies. Estimated total time: {format_time(estimated_seconds)}")
    return estimated_seconds


# ------------------------------------------------------------
# Fetch PGN
# ------------------------------------------------------------
def fetch_owned_studies_pgn(
    username: str,
    api_token: str,
    owned_studies_list_file: Path
) -> str:
    """
    Load PGN file if present.
    Otherwise fetch from Lichess and write the PGN cache file.
    """

    pgn_file = owned_studies_pgn_path()

    # 1. Use cached file if present
    if pgn_file.exists():
        print(f"Using cached {pgn_file}")
        return load_owned_studies_pgn()

    # 2. Compute estimated total time
    expected_total_seconds = estimate_total_seconds(owned_studies_list_file)

    # 3. Fetch from Lichess
    endpoint = f"{LICHESS_STUDIES_BY_USER_ENDPOINT}{username}/export.pgn"
    print(f"Fetching owned studies PGN from {endpoint}")

    headers = {
        HTTP_HEADER_AUTHORIZATION: f"{TOKEN_HEADER_PREFIX}{api_token}",
        HTTP_HEADER_ACCEPT: HTTP_ACCEPT_PGN,
    }

    resp = requests.get(endpoint, headers=headers, stream=True)

    if resp.status_code != HTTP_STATUS_OK:
        raise RuntimeError(
            f"Lichess returned status {resp.status_code} for PGN export"
        )

    # 4. Stream download with ETA
    bytes_downloaded = 0
    start_time = time.monotonic()
    last_update = start_time

    with pgn_file.open("wb") as f:
        for chunk in resp.iter_content(chunk_size=8192):
            if not chunk:
                continue

            f.write(chunk)
            bytes_downloaded += len(chunk)

            now = time.monotonic()
            if now - last_update >= ELAPSED_TIME_THRESHOLD:
                elapsed = now - start_time
                remaining = max(0.0, expected_total_seconds - elapsed)

                mb_downloaded = bytes_downloaded / (1024 * 1024)
                elapsed_str = format_time(elapsed)
                remaining_str = format_time(remaining)

                print(
                    f"Downloaded {mb_downloaded:.2f} MB "
                    f"(elapsed {elapsed_str}, remaining ~{remaining_str})"
                )

                last_update = now

    print(f"Wrote PGN to {pgn_file}")
    return load_owned_studies_pgn()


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

        owned_list_path = owned_studies_list_path()

        pgn_text = fetch_owned_studies_pgn(
            username,
            api_token,
            owned_list_path,
        )

        print(f"Loaded PGN with {len(pgn_text)} characters.")

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
