#!/usr/bin/env python3

"""
Build the entire pipeline and optionally compare it to a baseline.
"""
# pylint: disable=too-few-public-methods,missing-class-docstring

import argparse
import sys
import filecmp
import subprocess
import difflib
import json
from pathlib import Path
from typing import Optional, Union, Callable

from lichess_study_indexer.infrastructure.workspace import (
    check_cwd,
    create_runs_dirs,
    discover_working_directory,
)

from lichess_study_indexer.infrastructure.repositories import (
    indentation_path,
    dead_studies_path,
    odds_game_fens_path,
    concepts_path,
    player_identity_path,
    study_classification_path,
    runs_path,
    auth_path,
    run_path,
    studies_list_path,
    studies_list_filtered_path,
    collections_path,
    glossary_path,
    toc_path,
    concept_index_path,
    concept_metrics_path,
    study_metrics_path,
    lichess_openings_tsv_path,
    owned_studies_list_path,
    owned_public_studies_list_path,
    player_index_path,
    all_studies_pgn_path,
    opening_index_path,
    study_info_baby_path,
    study_info_path,
    study_info_concepts_path,
    pgn_blocks_path,
    lichess_openings_path,
    opening_epd_map_path,
    load_runs,
    load_study_info,
    load_collections,
    load_studies_list,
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


# Pipeline step metadata.
#
# inputs:
#     Repository path functions for files read or consulted by the step.
#     Inputs may be conditional and need not exist before execution.
#     Each distinct file is listed only once.
#
# outputs:
#     Repository path functions for generated files tracked by
#     build_verify. Tracked outputs are checked for existence and,
#     when verification is enabled, compared against baselines.
#     Not every file created by a step is necessarily tracked.
#
# Path functions are stored without calling them. Corpus functions
# take no arguments; run-specific functions take a run name.
#
# enabled:
#     Controls whether the step executes. Defaults to True.
class Step:
    def __init__(
            self,
            command: str,
            *,
            inputs: list[Callable[..., Path]],
            outputs: list[Callable[..., Path]],
            enabled: bool = True,

    ):
        self.command = command
        self.inputs = inputs
        self.outputs = outputs
        self.enabled = enabled


def resolve_step_outputs(
        step: Step,
        run_name: Optional[str] = None,
) -> list[Path]:
    outputs = []

    for path_function in step.outputs:
        if run_name is None:
            output_path = path_function()
        else:
            output_path = path_function(run_name)

        outputs.append(output_path)

    return outputs


CORPUS_STEPS = [
    Step(
        "initialize_workspace",
        inputs=[],
        outputs=[],
    ),
    Step(
        "validate_auth",
        inputs=[auth_path,],
        outputs=[],
    ),
    Step(
        "validate_study_classification",
        inputs=[study_classification_path,],
        outputs=[],
    ),
    Step(
        "fetch_owned_studies_list",
        inputs=[
            auth_path,
            owned_studies_list_path,
        ],
        outputs=[owned_studies_list_path,],
    ),
    Step(
        "initialize_collections_file",
        inputs=[
            collections_path,
            owned_studies_list_path,
        ],
        outputs=[],
    ),
    Step(
        "validate_collections",
        inputs=[collections_path,],
        outputs=[],
    ),
    Step(
        "validate_runs",
        inputs=[
            runs_path,
            collections_path,
        ],
        outputs=[],
    ),
    Step(
        "create_studies_list",
        inputs=[collections_path,],
        outputs=[studies_list_path,],
    ),
    Step(
        "validate_indentation",
        inputs=[indentation_path],
        outputs=[],
    ),
    Step(
        "validate_dead_studies",
        inputs=[dead_studies_path],
        outputs=[],
    ),
    Step(
        "validate_concepts",
        inputs=[concepts_path],
        outputs=[],
    ),
    Step(
        "validate_odds_game_fens",
        inputs=[odds_game_fens_path],
        outputs=[],
    ),
    Step(
        "validate_player_identity",
        inputs=[player_identity_path,],
        outputs=[],
    ),
    Step(
        "fetch_lichess_openings_tsv",
        inputs=[],
        outputs=[],
    ),
    Step(
        "fetch_owned_public_studies_list",
        inputs=[
            auth_path,
            owned_public_studies_list_path,
        ],
        outputs=[owned_public_studies_list_path,],
    ),
    Step(
        "create_study_info_baby",
        inputs=[
            auth_path,
            owned_studies_list_path,
            owned_public_studies_list_path,
            dead_studies_path,
            studies_list_path,
        ],
        outputs=[
            study_info_baby_path,
            all_studies_pgn_path,
        ],
        enabled=False,
    ),
    Step(
        "create_pgn_blocks",
        inputs=[
            odds_game_fens_path,
            all_studies_pgn_path,
        ],
        outputs=[pgn_blocks_path,],
    ),
    Step(
        "create_study_info",
        inputs=[
            auth_path,
            pgn_blocks_path,
            study_classification_path,
            study_info_baby_path,
        ],
        outputs=[study_info_path,],
    ),
    Step(
        "create_study_info_concepts",
        inputs=[
            study_info_path,
            pgn_blocks_path,
            concepts_path,
        ],
        outputs=[study_info_concepts_path,],
    ),
    Step(
        "create_lichess_openings",
        inputs=[
            lichess_openings_tsv_path,
        ],
        outputs=[lichess_openings_path,],
    ),
    Step(
        "create_opening_epd_map",
        inputs=[
            lichess_openings_path,
        ],
        outputs=[opening_epd_map_path,],
    ),
    Step(
        "write_glossary",
        inputs=[
            auth_path,
            concepts_path,
        ],
        outputs=[glossary_path,],
    ),
]

FILTER_STUDIES_STEP = Step(
    "write_studies_list_filtered",
    inputs=[
        runs_path,
        collections_path,
        studies_list_path,
        study_info_path,
    ],
    outputs=[
        studies_list_filtered_path,
    ],
)

RUN_STEPS = [
    Step(
        "write_toc",
        inputs=[
            collections_path,
            studies_list_filtered_path,
            study_info_path,
            runs_path,
        ],
        outputs=[toc_path,],
        enabled=True,
    ),
    Step(
        "write_concept_index",
        inputs=[
            collections_path,
            studies_list_filtered_path,
            study_info_concepts_path,
            indentation_path,
            concepts_path,
            runs_path,
        ],
        outputs=[
            concept_index_path,
            concept_metrics_path,
        ],
        enabled=True,
    ),
    Step(
        "write_player_index",
        inputs=[
            player_identity_path,
            opening_epd_map_path,
            study_info_concepts_path,
            studies_list_filtered_path,
            runs_path,
            collections_path,
        ],
        outputs=[
            player_index_path,
            opening_index_path,
        ],
        enabled=True,
    ),
    Step(
        "write_study_metrics",
        inputs=[
            studies_list_filtered_path,
            study_info_concepts_path,
            runs_path,
        ],
        outputs=[
            study_metrics_path,
        ],
        enabled=True,
    ),
]


def verify_file(
        step_name: str,
        output_file: Union[str, Path],
        rootdir: Path,
) -> None:
    output_file = Path(output_file)
    relative_path = output_file.relative_to(rootdir)

    old_file = rootdir / "old" / relative_path
    new_file = output_file

    if not old_file.is_file():
        print(f"WARNING: No baseline for {new_file}")
        print("Output verification skipped for this file.")
        return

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
        run_name: Optional[str] = None,
) -> None:
    for output_file in resolve_step_outputs(step, run_name):
        new_file = output_file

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
                    relative_path = output_file.relative_to(rootdir)
                    old_file = rootdir / "old" / relative_path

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

    print(f"Running {step.command}...", flush=True)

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
        run_name,
    )

    print("  OK")


def do_corpus_steps(no_verify: bool) -> None:
    rootdir = discover_working_directory(Path.cwd())
    verify_outputs = not no_verify and (rootdir / "old").is_dir()

    if no_verify:
        print("Skipping verification for corpus steps.")
    elif not verify_outputs:
        print(
            "No old directory found. "
            "Output verification disabled for corpus steps."
        )

    for step in CORPUS_STEPS:
        if not step.enabled:
            print(f"Skipping step {step.command}")
            continue

        run_step(step, verify_outputs, rootdir)

    print()
    if verify_outputs:
        print("Corpus steps: All outputs match.")
    else:
        print("Corpus steps: Completed without verification.")
    print()


def remove_empty_run_outputs(
        run_name: str,
) -> None:
    stale_paths = [
        studies_list_filtered_path(run_name),
    ]

    for step in RUN_STEPS:
        for output_path in resolve_step_outputs(step, run_name):
            stale_paths.append(output_path)

    for stale_path in stale_paths:
        if stale_path.is_file():
            stale_path.unlink()
            print(f"Removed stale output: {stale_path}")


def do_runs_steps(no_verify: bool) -> None:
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
        verify_outputs = not no_verify and (run_rootdir / Path("old")).is_dir()

        if no_verify:
            print(f"Skipping verification for run '{run_name}'.")
        elif not verify_outputs:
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

            remove_empty_run_outputs(run_name)

            continue

        write_studies_list_filtered(studies_list_filtered, run_name)
        filtered_path = studies_list_filtered_path(run_name)
        print(f"Created {filtered_path}")

        if not filtered_path.is_file():
            print(f"Missing output file: {filtered_path}")
            raise SystemExit(1)

        output_file = resolve_step_outputs(
            FILTER_STUDIES_STEP,
            run_name,
        )[0]

        if verify_outputs:
            verify_file(
                FILTER_STUDIES_STEP.command,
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


def get_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build and verify the indexer pipeline."
    )

    parser.add_argument(
        "--no-verify",
        action="store_true",
        help="Skip baseline comparison of generated files.",
    )
    return parser.parse_args()


def main() -> None:
    args = get_args()
    no_verify = args.no_verify

    try:
        check_cwd()

        do_corpus_steps(no_verify)
        do_runs_steps(no_verify)

        print()
        print("Pipeline completed successfully.")

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) # pylint: disable=raise-missing-from


if __name__ == "__main__":
    main()
