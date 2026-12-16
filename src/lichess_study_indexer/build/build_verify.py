#!/usr/bin/env python3

"""
Build the entire pipeline and optionally compare it to a baseline.
"""
# pylint: disable=too-few-public-methods,missing-class-docstring

from pathlib import Path
import filecmp
import subprocess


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


STEPS = [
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
        "fetch_owned_studies_list",
        [
            "input/owned_studies_list.ndjson",
        ],
    ),
    Step(
        "initialize_collections_file",
        [
            "config/collections.json",
        ],
    ),
    Step(
        "validate_collections",
        [
            "config/collections.json",
        ],
    ),
    Step(
        "create_studies_list",
        [
            "ir/studies_list.json",
        ],
    ),
    Step(
        "validate_studies_list",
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
        "validate_study_classification",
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
        "write_toc",
        [
            "output/toc.md",
        ],
        enabled = False,
    ),
    Step(
        "write_concept_index",
        [
            "output/concept_index.md",
            "metrics/concept_metrics.md",
        ],
        enabled = False,
    ),
    Step(
        "write_player_index",
        [
            "output/player_index.md",
            "output/opening_index.md",
        ],
        enabled = False,
    ),
    Step(
        "write_study_metrics",
        [
            "metrics/study_metrics.md",
        ],
        enabled = False,
    ),
]

def verify_file(
    step_name: str,
    output_file: str,
) -> None:
    old_file = Path("old") / output_file
    new_file = Path(output_file)

    if not old_file.exists():
        print(f"Missing baseline file: {old_file}")
        raise SystemExit(1)

    if not new_file.exists():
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

    subprocess.run(
        [
            "diff",
            "-u",
            str(old_file),
            str(new_file),
        ],
        check=True,
    )

    raise SystemExit(1)

def run_step(
        step: Step,
        verify_outputs: bool,
) -> None:

    print(f"Running {step.command}...")

    result = subprocess.run(
        [step.command],
        check=True,
    )

    if result.returncode:
        print()
        print("PROGRAM FAILED")
        print(f"Step: {step.command}")
        raise SystemExit(result.returncode)

    for output_file in step.outputs:
        if verify_outputs:
            verify_file(
                step.command,
                output_file,
            )

    print("  OK")

def main() -> None:
    verify_outputs = Path("old").exists()

    if not verify_outputs:
        print(
            "No old directory found. "
            "Output verification disabled."
        )

    for step in STEPS:
        if not step.enabled:
            print(f"Skipping step {step.command}")
            continue

        run_step(step, verify_outputs)

    print()
    print("All outputs match.")


if __name__ == "__main__":
    main()
