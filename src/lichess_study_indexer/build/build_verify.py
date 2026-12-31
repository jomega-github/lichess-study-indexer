#!/usr/bin/env python3

"""
Build the entire pipeline and optionally compare it to a baseline.
"""
# pylint: disable=too-few-public-methods,missing-class-docstring

import argparse
import sys
import filecmp
import subprocess
import json
from pathlib import Path
from typing import Optional, Callable

from lichess_study_indexer.infrastructure.workspace import (
    check_cwd,
    create_runs_dirs,
    discover_working_directory,
)

from lichess_study_indexer.infrastructure.publication import (
    get_published_files,
)

from lichess_study_indexer.infrastructure.repositories import (
    baseline_dir_path,
    baseline_file_path,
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


# Baseline status constants
BASELINE_MATCH = "MATCH"
BASELINE_CHANGED = "CHANGED"
BASELINE_NEW = "NEW"
BASELINE_MISSING = "MISSING"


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


def baseline_files_match(generated_file: Path) -> bool:
    baseline_file = baseline_file_path(generated_file)

    if not baseline_file.is_file():
        return False

    if not generated_file.is_file():
        return False

    return filecmp.cmp(
        baseline_file,
        generated_file,
        shallow=False,
    )


def baseline_file_status(generated_file: Path) -> str:
    baseline_file = baseline_file_path(generated_file)

    if not generated_file.is_file():
        return BASELINE_MISSING

    if not baseline_file.is_file():
        return BASELINE_NEW

    if baseline_files_match(generated_file):
        return BASELINE_MATCH

    return BASELINE_CHANGED


def get_baseline_files() -> set[Path]:
    baseline_dir = baseline_dir_path()
    return get_published_files(baseline_dir)


def get_comparison_paths(rootdir: Path) -> list[Path]:
    baseline_dir = baseline_dir_path()
    relative_paths: set[Path] = set()

    for path in get_published_files(rootdir):
        relative_paths.add(path.relative_to(rootdir))

    for path in get_baseline_files():
        relative_paths.add(path.relative_to(baseline_dir))

    return sorted(relative_paths)


def compare_baseline(rootdir: Path) -> list[tuple[Path, str]]:
    results = []

    for relative_path in get_comparison_paths(rootdir):
        generated_file = rootdir / relative_path
        status = baseline_file_status(generated_file)
        results.append((relative_path, status))

    return results


def report_baseline_comparison(
        results: list[tuple[Path, str]],
) -> bool:
    differences = []

    print()
    print("Baseline verification")
    print("=====================")

    for relative_path, status in results:
        if status == BASELINE_MATCH:
            continue

        differences.append((relative_path, status))
        print(f"{status:8} {relative_path}")

    print()

    if not differences:
        print("All published files match the baseline.")
        return True

    print(f"Baseline differences: {len(differences)}")
    print("BASELINE VERIFICATION FAILED")
    return False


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
                continue

        if not new_file.is_file():
            print(f"Missing output file: {new_file}")
            raise SystemExit(1)


def run_step(
        step: Step,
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
        output_status,
        run_name,
    )

    print("  OK")


def do_corpus_steps() -> None:
    rootdir = discover_working_directory(Path.cwd())

    for step in CORPUS_STEPS:
        if not step.enabled:
            print(f"Skipping step {step.command}")
            continue

        run_step(step, rootdir)

    print()
    print("Corpus steps: Completed.")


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

        for step in RUN_STEPS:
            if not step.enabled:
                print(f"Skipping step {step.command}")
                continue

            run_step(step, run_rootdir, run_name)

        print()
        print(f"{run_name}: Completed.")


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

        do_corpus_steps()
        do_runs_steps()

        if not no_verify:
            baseline_dir = baseline_dir_path()

            if baseline_dir.is_dir():
                rootdir = discover_working_directory(Path.cwd())
                results = compare_baseline(rootdir)

                if not report_baseline_comparison(results):
                    raise SystemExit(1)
            else:
                print("No baseline directory found. Verification skipped.")

        print()
        print("Pipeline completed successfully.")

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) # pylint: disable=raise-missing-from


if __name__ == "__main__":
    main()
