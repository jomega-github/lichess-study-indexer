#!/usr/bin/env python3

"""
Create lichess_openings.tsv from the Lichess opening shards.

This module downloads the Lichess opening TSV shards,
combines them into a single opening reference file, and
normalizes line endings. The resulting lichess_openings.tsv
is used by later pipeline stages that require opening data.
"""

from pathlib import Path
from urllib.request import urlopen

from lichess_study_indexer.infrastructure.workspace import (
    check_cwd,
)

from lichess_study_indexer.infrastructure.repositories import (
    lichess_openings_tsv_path,
    downloads_dir_path,
)

from lichess_study_indexer.infrastructure.constants import (
    TSV_BASE_URL,
    TSV_OPENING_SHARDS,
)


def download_tsv(letter: str) -> Path:
    url = f"{TSV_BASE_URL}/{letter}.tsv"

    output_path = downloads_dir_path() / f"{letter}.tsv"

    print(f"Downloading {url}")

    with urlopen(url) as response:
        data = response.read()

    output_path.write_bytes(data)

    return output_path


def merge_tsv_files(paths: list[Path], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open(
        "w",
        encoding="utf-8",
        newline="\n",
    ) as out_f:

        for path in paths:
            with path.open(
                "r",
                encoding="utf-8",
                newline=None,
            ) as in_f:

                lines = in_f.readlines()

            if len(lines) <= 1:
                continue

            for line in lines[1:]:
                out_f.write(line.rstrip("\r\n"))
                out_f.write("\n")


def main():
    try:
        check_cwd()

        lichess_openings_tsv_file = lichess_openings_tsv_path()

        downloaded_files = []

        for letter in TSV_OPENING_SHARDS:
            downloaded_files.append(
                download_tsv(letter)
            )

        merge_tsv_files(
            downloaded_files,
            lichess_openings_tsv_file,
        )

        print(f"Wrote {lichess_openings_tsv_file}")

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) # pylint: disable=raise-missing-from


if __name__ == "__main__":
    main()
