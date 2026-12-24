#!/usr/bin/env python3

"""
Build the entire pipeline and optionally compare it to a baseline.
"""
# pylint: disable=too-few-public-methods,missing-class-docstring

import sys
import filecmp
import subprocess
import difflib
import json
from pathlib import Path
from typing import Optional, Union

from lichess_study_indexer.infrastructure.workspace import (
    create_runs_dirs,
)

from lichess_study_indexer.infrastructure.repositories import (
    run_path,
    load_runs,
    load_study_info,
    load_collections,
    load_studies_list,
    studies_list_filtered_path,
    write_studies_list_filtered,
)

from lichess_study_indexer.config.schema_runs  import (
    RunsSchema,
    get_runs_enabled_list,
)

from lichess_study_indexer.config.schema_studies_list import (
    get_studies_list_study_ids_list,
)

from lichess_study_indexer.domain.study_utils import (
    get_studies_list_filtered,
)


# Max lines for performing a diff.
MAX_DIFF_LINES = 10000

class Step:
    def __init__(
            self,
            command: str,
            outputs: list[str],
            enabled: bool = True,
    ):
        self.command = command
        self.outputs = outputs
        self.enabled = enabled


CORPUS_STEPS = [
    Step(
        "initialize_workspace",
        [
        ],
    ),
    Step(
        "validate_auth",
        [
        ],
    ),
    Step(
        "validate_study_classification",
        [
        ],
    ),
    Step(
        "fetch_owned_studies_list",
        [
            "input/owned_studies_list.ndjson",
        ],
    ),
    Step(
        "initialize_collections_file",
        [
            "config/collections.json"
        ],
    ),
    Step(
        "validate_collections",
        [
            "config/collections.json"
        ],
    ),
    Step(
        "validate_runs",
        [
            "config/runs.json"
        ],
    ),
    Step(
        "create_studies_list",
        [
            "ir/studies_list.json",
        ],
    ),
    Step(
        "validate_indentation",
        [
        ],
    ),
    Step(
        "validate_dead_studies",
        [
        ],
    ),
    Step(
        "validate_concepts",
        [
        ],
    ),
    Step(
        "validate_odds_game_fens",
        [
        ],
    ),
    Step(
        "validate_player_identity",
        [
        ],
    ),
    Step(
        "fetch_lichess_openings_tsv",
        [
        ],
    ),
    Step(
        "fetch_owned_public_studies_list",
        [
            "input/owned_public_studies_list.ndjson",
        ],
    ),
    Step(
        "create_study_info_baby",
        [
            "ir/study_info_baby.json",
            "input/all_studies.pgn"
        ],
        enabled = False,
    ),
    Step(
        "create_pgn_blocks",
        [
            "ir/pgn_blocks.json",
        ],
    ),
    Step(
        "create_study_info",
        [
            "ir/study_info.json",
        ],
    ),
    Step(
        "create_study_info_concepts",
        [
            "ir/study_info_concepts.json",
        ],
    ),
    Step(
        "create_lichess_openings",
        [
            "ir/lichess_openings.json",
        ],
    ),
    Step(
        "create_opening_epd_map",
        [
            "ir/opening_epd_map.json",
        ],
    ),
    Step(
        "write_glossary",
        [
            "output/glossary.md",
        ],
    ),
    Step(
        "write_study_metrics",
        [
            "metrics/study_metrics.md",
        ],
        enabled = False,
    )
]

RUN_STEPS = [
    Step(
        "write_toc",
        [
            "output/toc.md",
        ],
        enabled = True,
    ),
    Step(
        "write_concept_index",
        [
            "output/concept_index.md",
            "metrics/concept_metrics.md",
        ],
        enabled = True,
    ),
    Step(
        "write_player_index",
        [
            "output/player_index.md",
            "output/opening_index.md",
        ],
        enabled = True,
    ),
]


def verify_file(
        step_name: str,
        output_file: Union[str, Path],
        rootdir: Path,
) -> None:
    old_file = rootdir / "old" / output_file
    new_file = rootdir / output_file

    if not old_file.is_file():
        print(f"Missing baseline file: {old_file}")
        raise SystemExit(1)

    if not new_file.is_file():
        print(f"Missing output file: {new_file}")
        raise SystemExit(1)

    if filecmp.cmp(
        old_file,
        new_file,
        shallow=False,
    ):
        return

    print()
    print("DIFFERENCE FOUND")
    print(f"Step: {step_name}")
    print(f"File: {output_file}")
    print()

    with old_file.open(encoding="utf-8", newline="") as file:
        old_lines = file.readlines()

    with new_file.open(encoding="utf-8", newline="") as file:
        new_lines = file.readlines()

    if max(len(old_lines), len(new_lines)) > MAX_DIFF_LINES:
        print("Files too large for detailed diff.")
        print(f"Old file: {len(old_lines)} lines")
        print(f"New file: {len(new_lines)} lines")
        raise SystemExit(1)

    differences = difflib.unified_diff(
        old_lines,
        new_lines,
        fromfile=str(old_file),
        tofile=str(new_file),
    )

    print("Starting diff generation...", flush=True)

    for line in differences:
        print(line.encode(
            "ascii", errors="backslashreplace").decode("ascii"), end=""
              )

    raise SystemExit(1)


def load_player_index_status(run_rootdir: Path) -> dict[str, str]:
    status_path = (
        run_rootdir / "ir" / "player_index_status.json"
    )

    if not status_path.is_file():
        raise ValueError(
            f"Missing player index status file: {status_path}"
        )

    with status_path.open("r", encoding="utf-8") as f:
        status = json.load(f)

    expected_keys = {
        "player_index.md",
        "opening_index.md",
    }

    if not isinstance(status, dict):
        raise ValueError(
            f"Invalid player index status file: {status_path}"
        )

    if set(status) != expected_keys:
        raise ValueError(
            f"Unexpected entries in player index status: {status_path}"
        )

    for value in status.values():
        if value not in ("generated", "skipped"):
            raise ValueError(
                f"Invalid player index status value: {value}"
            )

    return status


def load_concept_index_status(run_rootdir: Path) -> dict[str, str]:
    status_path = (
        run_rootdir / "ir" / "concept_index_status.json"
    )

    if not status_path.is_file():
        raise ValueError(
            f"Missing concept index status file: {status_path}"
        )

    with status_path.open("r", encoding="utf-8") as f:
        status = json.load(f)

    expected_keys = {
        "concept_index.md",
        "concept_metrics.md",
    }

    if not isinstance(status, dict):
        raise ValueError(
            f"Invalid concept index status file: {status_path}"
        )

    if set(status) != expected_keys:
        raise ValueError(
            f"Unexpected entries in concept index status: {status_path}"
        )

    for value in status.values():
        if value not in ("generated", "skipped"):
            raise ValueError(
                f"Invalid concept index status value: {value}"
            )

    if status["concept_metrics.md"] != "generated":
        raise ValueError(
            "Concept metrics must always be generated."
        )

    return status


def check_step_outputs(
        step: Step,
        verify_outputs: bool,
        rootdir: Path,
        output_status: Optional[dict[str, str]],
) -> None:
    for output_file in step.outputs:
        new_file = rootdir / output_file

        if output_status is not None:
            output_name = Path(output_file).name
            status = output_status[output_name]

            if status == "skipped":
                if new_file.is_file():
                    print(
                        f"Unexpected output file for skipped report: "
                        f"{new_file}"
                    )
                    raise SystemExit(1)

                if verify_outputs:
                    old_file = rootdir / "old" / output_file

                    if old_file.is_file():
                        print(
                            f"WARNING: Baseline exists for "
                            f"intentionally skipped report: {old_file}"
                        )

                continue

        if not new_file.is_file():
            print(f"Missing output file: {new_file}")
            raise SystemExit(1)

        if verify_outputs:
            verify_file(
                step.command,
                output_file,
                rootdir,
            )


def run_step(
        step: Step,
        verify_outputs: bool,
        rootdir: Path,
        run_name: Optional[str] = None,
) -> None:

    print(f"Running {step.command}...")

    status_filename = None

    if step.command == "write_player_index":
        status_filename = "player_index_status.json"

    elif step.command == "write_concept_index":
        status_filename = "concept_index_status.json"

    if status_filename is not None:
        status_path = rootdir / "ir" / status_filename

        if status_path.is_file():
            status_path.unlink()
            print(f"Removed previous status: {status_path}")

    command = [
        sys.executable,
        "-m",
        f"lichess_study_indexer.build.{step.command}",
    ]

    if run_name is not None:
        command.extend(["--run", run_name])

    try:
        result = subprocess.run(
            command,
            check=False
        )
    except FileNotFoundError:
        print()
        print("COMMAND NOT FOUND")
        print(f"Step: {step.command}")
        raise SystemExit(1) from None

    if result.returncode:
        print()
        print("PROGRAM FAILED")
        print(f"Step: {step.command}")
        raise SystemExit(result.returncode)

    output_status = None

    if step.command == "write_player_index":
        output_status = load_player_index_status(rootdir)

    elif step.command == "write_concept_index":
        output_status = load_concept_index_status(rootdir)

    check_step_outputs(
        step,
        verify_outputs,
        rootdir,
        output_status,
    )

    print("  OK")


def do_corpus_steps() -> None:
    verify_outputs = Path("old").is_dir()

    if not verify_outputs:
        print(
            "No old directory found. "
            "Output verification disabled for corpus steps."
        )

    for step in CORPUS_STEPS:
        if not step.enabled:
            print(f"Skipping step {step.command}")
            continue

        run_step(step, verify_outputs, Path("."))

    print()
    if verify_outputs:
        print("Corpus steps: All outputs match.")
    else:
        print("Corpus steps: Completed without verification.")
    print()


def remove_empty_run_outputs(
        run_name: str,
        run_rootdir: Path,
) -> None:
    stale_paths = [
        studies_list_filtered_path(run_name),
    ]

    for step in RUN_STEPS:
        for relative_path in step.outputs:
            stale_paths.append(
                run_rootdir / relative_path
            )

    for stale_path in stale_paths:
        if stale_path.is_file():
            stale_path.unlink()
            print(f"Removed stale output: {stale_path}")


def do_runs_steps() -> None:
    runs_root = load_runs()
    study_info_root = load_study_info()
    collections_root = load_collections()
    studies_list_root = load_studies_list()
    studies_list = get_studies_list_study_ids_list(studies_list_root)
    create_runs_dirs(runs_root)
    enabled_runs = get_runs_enabled_list(runs_root)
    for run in enabled_runs:
        run_name = run[RunsSchema.Struct.NAME]
        print()
        print(f"Doing {run_name} steps.")
        run_rootdir = run_path(run_name)
        verify_outputs = (run_rootdir / Path("old")).is_dir()

        if not verify_outputs:
            print(
                f"No {run_rootdir}/old directory found. "
                f"Output verification disabled for {run_name} steps."
            )

        studies_list_filtered = get_studies_list_filtered(
            studies_list,
            study_info_root,
            collections_root,
            run)

        if not studies_list_filtered:
            print(
                f"WARNING: Run '{run_name}' selected no studies. "
                "Skipping this run."
            )

            remove_empty_run_outputs(
                run_name,
                run_rootdir,
            )

            continue

        write_studies_list_filtered(studies_list_filtered, run_name)
        filtered_path = studies_list_filtered_path(run_name)
        print(f"Created {filtered_path}")

        if not filtered_path.is_file():
            print(f"Missing output file: {filtered_path}")
            raise SystemExit(1)

        output_file = (
            studies_list_filtered_path(run_name)
            .relative_to(run_rootdir)
        )

        if verify_outputs:
            verify_file(
                "write_studies_list_filtered",
                output_file,
                run_rootdir,
            )

        for step in RUN_STEPS:
            if not step.enabled:
                print(f"Skipping step {step.command}")
                continue

            run_step(step, verify_outputs, run_rootdir, run_name)

        print()

        if verify_outputs:
            print(f"{run_name}: All outputs match.")
        else:
            print(f"{run_name}: Completed without verification.")


def main() -> None:

    do_corpus_steps()
    do_runs_steps()

    print()
    print("Pipeline completed successfully.")


if __name__ == "__main__":
    main()
