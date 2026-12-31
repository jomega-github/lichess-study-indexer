#!/usr/bin/env python3
"""
Approve generated reports and metrics as the baseline.

Only corpus-wide and run-specific output/ and metrics/
directories are included.
"""

import shutil

from pathlib import Path

from lichess_study_indexer.infrastructure.workspace import (
    check_cwd,
    discover_working_directory,
)

from lichess_study_indexer.infrastructure.publication import (
    get_published_files,
)

from lichess_study_indexer.infrastructure.repositories import (
    baseline_dir_path,
    baseline_file_path,
)


def sync_baseline(rootdir: Path) -> None:
    baseline_dir = baseline_dir_path()

    published_files = get_published_files(rootdir)
    baseline_files = get_published_files(baseline_dir)

    # Remove baseline files no longer present in published outputs.
    for baseline_file in baseline_files:
        relative_path = baseline_file.relative_to(baseline_dir)
        source_file = rootdir / relative_path

        if source_file not in published_files:
            baseline_file.unlink()
            print(f"Removed stale baseline: {relative_path}")

    # Copy current published files into the baseline.
    for source_file in sorted(published_files):
        destination = baseline_file_path(source_file)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source_file, destination)
        print(f"Baselined: {source_file.relative_to(rootdir)}")


def main() -> None:
    try:
        check_cwd()

        rootdir = discover_working_directory(Path.cwd())
        published_files = sorted(get_published_files(rootdir))

        print(f"Published files: {len(published_files)}")

        for path in published_files:
            baseline_path = baseline_file_path(path)
            print(
                f"{path.relative_to(rootdir)}"
                f" -> {baseline_path.relative_to(rootdir)}"
            )

        print()
        print(
            "WARNING: Updating the baseline will replace approved reports\n"
            "and metrics with the current generated versions."
        )
        answer = input("Proceed with baseline update? (yes/no): ").strip()

        if answer != "yes":
            print("Baseline update cancelled.")
            return

        sync_baseline(rootdir)
        print("Baseline update complete.")

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) # pylint: disable=raise-missing-from


if __name__ == "__main__":
    main()
