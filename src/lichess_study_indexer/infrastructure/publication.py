"""
Helpers for locating published pipeline outputs.

Published outputs are the corpus-wide and run-specific files
under output/ and metrics/. Configuration, input, and intermediate
files are excluded.
"""

from pathlib import Path


def get_published_files(rootdir: Path) -> set[Path]:
    files: set[Path] = set()

    directories = [
        rootdir / "output",
        rootdir / "metrics",
    ]

    runs_dir = rootdir / "runs"

    if runs_dir.is_dir():
        for run_dir in runs_dir.iterdir():
            if not run_dir.is_dir():
                continue

            directories.append(run_dir / "output")
            directories.append(run_dir / "metrics")

    for directory in directories:
        if not directory.is_dir():
            continue

        for path in directory.rglob("*"):
            if path.is_file():
                files.add(path)

    return files
