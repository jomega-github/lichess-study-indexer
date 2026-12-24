#!/usr/bin/env python3

"""
Generate the study metrics report for a selected run.

Reads:
    - ir/study_info_concepts.json
    - runs/<run_name>/studies_list_filtered.json

Writes:
    - runs/<run_name>/metrics/study_metrics.md

This module generates study metrics describing the composition
of the studies selected for a run.

Metrics include study counts, chapter counts, chapter-type
distributions, annotation statistics, clone-study counts,
and player-type game metrics.

Results distinguish public and private studies and include
both raw and deduplicated (mainline-hash-based) measurements
where applicable.
"""

import argparse

from pathlib import Path

from lichess_study_indexer.infrastructure.workspace import (
    check_cwd,
)

from lichess_study_indexer.infrastructure.repositories import (
    load_studies_list_filtered,
    load_study_info_concepts,
    study_metrics_path,
    load_runs,
)

from lichess_study_indexer.domain.visibility import (
    Visibility,
)

from lichess_study_indexer.domain.chapter_type import (
    ChapterType,
)

from lichess_study_indexer.domain.player_utils import (
    looks_like_player,
)

from lichess_study_indexer.config.schema_study_info_concepts import (
    StudyInfoConceptsSchema,
)

from lichess_study_indexer.config.schema_runs import (
    RunsSchema,
)


# Constants for local dictionary key access.
STUDY_TYPE_COUNTS = "study_type_counts"
TOTAL_STUDIES = "total_studies"
PUBLIC_STUDIES = "public_studies"
PRIVATE_STUDIES = "private_studies"
CLONE_STUDIES = "clone_studies"
PUBLIC_CHAPTERS = "public_chapters"
PRIVATE_CHAPTERS = "private_chapters"
TOTAL_CHAPTERS = "total_chapters"
ANNOTATED_PUBLIC_STUDIES = "annotated_public_studies"
ANNOTATED_PRIVATE_STUDIES = "annotated_private_studies"
WIP_PUBLIC_STUDIES = "wip_public_studies"
WIP_PRIVATE_STUDIES = "wip_private_studies"
ANNOTATED_PUBLIC_CHAPTERS = "annotated_public_chapters"
ANNOTATED_PRIVATE_CHAPTERS = "annotated_private_chapters"
PUBLIC_WITH_MOVES = "public_with_moves"
PRIVATE_WITH_MOVES = "private_with_moves"
PUBLIC_CHAPTER_TYPE_COUNTS = "public_chapter_type_counts"
PRIVATE_CHAPTER_TYPE_COUNTS = "private_chapter_type_counts"
TOTAL_GAME_LIKE_PUBLIC = "total_game_like_public"
TOTAL_GAME_LIKE_PRIVATE = "total_game_like_private"
ANNOTATED_GAME_LIKE_PUBLIC = "annotated_game_like_public"
ANNOTATED_GAME_LIKE_PRIVATE = "annotated_game_like_private"
PCT_ANNOTATED_GAME_LIKE_PUBLIC = "pct_annotated_game_like_public"
PCT_ANNOTATED_GAME_LIKE_PRIVATE = "pct_annotated_game_like_private"
PLAYER_TYPE_TOTAL = "player_type_total"
PLAYER_TYPE_ANNOTATED = "player_type_annotated"
PCT_PLAYER_TYPE_ANNOTATED = "pct_player_type_annotated"
UNIQUE_PLAYER_TYPE_TOTAL = "unique_player_type_total"
UNIQUE_PLAYER_TYPE_ANNOTATED = "unique_player_type_annotated"
PCT_UNIQUE_PLAYER_TYPE_ANNOTATED = "pct_unique_player_type_annotated"
PUBLIC_PLAYER_TYPE_TOTAL = "public_player_type_total"
PUBLIC_PLAYER_TYPE_ANNOTATED = "public_player_type_annotated"
PCT_PUBLIC_PLAYER_TYPE_ANNOTATED = "pct_public_player_type_annotated"
PRIVATE_PLAYER_TYPE_TOTAL = "private_player_type_total"
PRIVATE_PLAYER_TYPE_ANNOTATED = "private_player_type_annotated"
PCT_PRIVATE_PLAYER_TYPE_ANNOTATED = "pct_private_player_type_annotated"
UNIQUE_PUBLIC_PLAYER_TYPE_TOTAL = "unique_public_player_type_total"
UNIQUE_PUBLIC_PLAYER_TYPE_ANNOTATED = "unique_public_player_type_annotated"
PCT_UNIQUE_PUBLIC_PLAYER_TYPE_ANNOTATED = "pct_unique_public_player_type_annotated"
UNIQUE_PRIVATE_PLAYER_TYPE_TOTAL = "unique_private_player_type_total"
UNIQUE_PRIVATE_PLAYER_TYPE_ANNOTATED = "unique_private_player_type_annotated"
PCT_UNIQUE_PRIVATE_PLAYER_TYPE_ANNOTATED = "pct_unique_private_player_type_annotated"


def percentage(
        numerator: int,
        denominator: int,
) -> float:
    if denominator == 0:
        return 0.0
    return (numerator / denominator) * 100


def is_player_type(chapter):
    if not chapter[StudyInfoConceptsSchema.ChapterStruct.HAS_MOVES]:
        return False

    ctype = chapter[StudyInfoConceptsSchema.ChapterStruct.CHAPTER_TYPE]
    if ctype not in ("game", "game_fragment"):
        return False

    white = chapter.get("White")
    black = chapter.get("Black")
    if not white or not black:
        return False

    if (
            not looks_like_player(white)
            or not looks_like_player(black)
    ):
        return False

    return True


# pylint: disable=too-many-locals
# pylint: disable=too-many-statements
def compute_metrics(study_info):
    """Compute all study metrics."""

    # --- Visibility splits ---
    public_studies = [
        study
        for study in study_info
        if study[
                StudyInfoConceptsSchema.Struct.VISIBILITY
        ] == Visibility.PUBLIC
    ]

    private_studies = [
        study
        for study in study_info
        if study[
                StudyInfoConceptsSchema.Struct.VISIBILITY
        ] == Visibility.PRIVATE
    ]

    # --- WIP studies ---
    wip_public_studies = sum(
        1
        for study in public_studies
        if study[StudyInfoConceptsSchema.Struct.IS_WIP_STUDY]
    )

    wip_private_studies = sum(
        1
        for study in private_studies
        if study[StudyInfoConceptsSchema.Struct.IS_WIP_STUDY]
    )

    # --- Chapter lists ---
    public_chapters_list = [
        chapter
        for study in public_studies
        for chapter in study[StudyInfoConceptsSchema.Struct.CHAPTERS]
    ]

    private_chapters_list = [
        chapter
        for study in private_studies
        for chapter in study[StudyInfoConceptsSchema.Struct.CHAPTERS]
    ]

    # --- Total chapters ---
    total_chapters = sum(
        len(s[StudyInfoConceptsSchema.Struct.CHAPTERS]) for s in study_info
    )

    # ------------------------------------------------------------
    # Player-type game-like chapters (same criteria as player index)
    # ------------------------------------------------------------
    all_chapters = public_chapters_list + private_chapters_list
    player_type_chapters = [ch for ch in all_chapters if is_player_type(ch)]

    # ------------------------------------------------------------
    # Public / Private player-type game-like chapters
    # ------------------------------------------------------------
    public_player_type = [
        chapter
        for chapter in public_chapters_list
        if is_player_type(chapter)
    ]
    private_player_type = [
        chapter
        for chapter in private_chapters_list
        if is_player_type(chapter)
    ]

    # ------------------------------------------------------------
    # Unique public / private player-type game-like chapters
    # ------------------------------------------------------------
    # Public unique
    public_hash_to_chapters = {}
    for chapter in public_player_type:
        hash_value = chapter[StudyInfoConceptsSchema.ChapterStruct.MAINLINE_HASH]
        if not hash_value:
            continue
        public_hash_to_chapters.setdefault(hash_value, []).append(chapter)

    unique_public_player_type_total = len(public_hash_to_chapters)

    unique_public_player_type_annotated = sum(
        1 for group in public_hash_to_chapters.values()
        if any(
                chapter[
                    StudyInfoConceptsSchema.ChapterStruct.IS_ANNOTATED_CHAPTER
                ]
                for chapter in group
        )
    )

    pct_unique_public_player_type_annotated = percentage(
        unique_public_player_type_annotated,
        unique_public_player_type_total,
    )

    # Private unique
    private_hash_to_chapters = {}
    for chapter in private_player_type:
        hash_value = chapter[StudyInfoConceptsSchema.ChapterStruct.MAINLINE_HASH]
        if not hash_value:
            continue
        private_hash_to_chapters.setdefault(hash_value, []).append(chapter)

    unique_private_player_type_total = len(private_hash_to_chapters)

    unique_private_player_type_annotated = sum(
        1
        for group in private_hash_to_chapters.values()
        if any(
                chapter[
                    StudyInfoConceptsSchema.ChapterStruct.IS_ANNOTATED_CHAPTER]
                for chapter in group
        )
    )

    pct_unique_private_player_type_annotated = percentage(
        unique_private_player_type_annotated,
        unique_private_player_type_total,
    )

    # Raw counts
    public_player_type_total = len(public_player_type)
    private_player_type_total = len(private_player_type)

    public_player_type_annotated = sum(
        1
        for chapter in public_player_type
        if chapter[StudyInfoConceptsSchema.ChapterStruct.IS_ANNOTATED_CHAPTER]
    )
    private_player_type_annotated = sum(
        1
        for chapter in private_player_type
        if chapter[StudyInfoConceptsSchema.ChapterStruct.IS_ANNOTATED_CHAPTER]
    )

    # Percentages
    pct_public_player_type_annotated = percentage(
        public_player_type_annotated,
        public_player_type_total,
    )

    pct_private_player_type_annotated = percentage(
        private_player_type_annotated,
        private_player_type_total,
    )

    # Raw counts
    player_type_total = len(player_type_chapters)
    player_type_annotated = sum(
        1
        for chapter in player_type_chapters
        if chapter[StudyInfoConceptsSchema.ChapterStruct.IS_ANNOTATED_CHAPTER]
    )

    # Deduplicate by mainline_hash
    hash_to_chapters = {}
    for chapter in player_type_chapters:
        hash_value = chapter[StudyInfoConceptsSchema.ChapterStruct.MAINLINE_HASH]
        if not hash_value:
            continue
        hash_to_chapters.setdefault(hash_value, []).append(chapter)

    unique_player_type_total = len(hash_to_chapters)

    unique_player_type_annotated = sum(
        1
        for group in hash_to_chapters.values()
        if any(
                chapter[
                    StudyInfoConceptsSchema.ChapterStruct.IS_ANNOTATED_CHAPTER]
                for chapter in group
        )
    )

    # Percentages
    pct_player_type_annotated = percentage(
        player_type_annotated,
        player_type_total,
    )

    pct_unique_player_type_annotated = percentage(
        unique_player_type_annotated,
        unique_player_type_total,
    )

    # --- Study type counts ---
    study_type_counts = {}
    for study in study_info:
        stype = study[StudyInfoConceptsSchema.Struct.STUDY_TYPE]
        study_type_counts[stype] = study_type_counts.get(stype, 0) + 1

    # --- Clone studies ---
    clone_studies = sum(
        1
        for study in study_info
        if study[StudyInfoConceptsSchema.Struct.IS_CLONE_STUDY]
    )

    # --- Basic chapter counts ---
    public_chapters = len(public_chapters_list)
    private_chapters = len(private_chapters_list)

    # --- Annotated studies ---
    annotated_public_studies = sum(
        1
        for study in public_studies
        if study[StudyInfoConceptsSchema.Struct.IS_ANNOTATED_STUDY]
    )
    annotated_private_studies = sum(
        1
        for study in private_studies
        if study[StudyInfoConceptsSchema.Struct.IS_ANNOTATED_STUDY])

    # --- Annotated chapters ---
    annotated_public_chapters = sum(
        1
        for chapter in public_chapters_list
        if chapter[StudyInfoConceptsSchema.ChapterStruct.IS_ANNOTATED_CHAPTER]
    )
    annotated_private_chapters = sum(
        1
        for chapter in private_chapters_list
        if chapter[StudyInfoConceptsSchema.ChapterStruct.IS_ANNOTATED_CHAPTER]
    )

    # --- Chapters with moves ---
    public_with_moves = sum(
        1
        for chapter in public_chapters_list
        if chapter[StudyInfoConceptsSchema.ChapterStruct.HAS_MOVES]
    )
    private_with_moves = sum(
        1
        for chapter in private_chapters_list
        if chapter[StudyInfoConceptsSchema.ChapterStruct.HAS_MOVES]
    )

    # --- Game-like chapters ---
    game_like_public = [
        chapter
        for chapter in public_chapters_list
        if chapter[StudyInfoConceptsSchema.ChapterStruct.CHAPTER_TYPE] in (
            "game",
            "game_fragment",
        )
    ]
    game_like_private = [
        chapter
        for chapter in private_chapters_list
        if chapter[StudyInfoConceptsSchema.ChapterStruct.CHAPTER_TYPE] in (
                "game",
                "game_fragment",
        )
    ]

    total_game_like_public = len(game_like_public)
    total_game_like_private = len(game_like_private)

    # --- Annotated game-like chapters ---
    annotated_game_like_public = sum(
        1
        for chapter in game_like_public
        if chapter[StudyInfoConceptsSchema.ChapterStruct.IS_ANNOTATED_CHAPTER]
    )
    annotated_game_like_private = sum(
        1
        for chapter in game_like_private
        if chapter[StudyInfoConceptsSchema.ChapterStruct.IS_ANNOTATED_CHAPTER]
    )

    # --- Percent annotated ---
    pct_annotated_game_like_public = percentage(
        annotated_game_like_public,
        total_game_like_public,
    )
    pct_annotated_game_like_private = percentage(
        annotated_game_like_private,
        total_game_like_private,
    )

    # --- Chapter type counts ---
    chapter_types = sorted(ChapterType.DISPLAY_ORDER)

    public_chapter_type_counts = {ctype: 0 for ctype in chapter_types}
    private_chapter_type_counts = {ctype: 0 for ctype in chapter_types}

    for chapter in public_chapters_list:
        ctype = chapter[StudyInfoConceptsSchema.ChapterStruct.CHAPTER_TYPE]
        if ctype in public_chapter_type_counts:
            public_chapter_type_counts[ctype] += 1

    for chapter in private_chapters_list:
        ctype = chapter[StudyInfoConceptsSchema.ChapterStruct.CHAPTER_TYPE]
        if ctype in private_chapter_type_counts:
            private_chapter_type_counts[ctype] += 1

    # ------------------------------------------------------------
    # Return final metrics dictionary
    # ------------------------------------------------------------
    return {
        TOTAL_STUDIES: len(study_info),
        PUBLIC_STUDIES: len(public_studies),
        PRIVATE_STUDIES: len(private_studies),

        WIP_PUBLIC_STUDIES: wip_public_studies,
        WIP_PRIVATE_STUDIES: wip_private_studies,

        ANNOTATED_PUBLIC_STUDIES: annotated_public_studies,
        ANNOTATED_PRIVATE_STUDIES: annotated_private_studies,

        ANNOTATED_PUBLIC_CHAPTERS: annotated_public_chapters,
        ANNOTATED_PRIVATE_CHAPTERS: annotated_private_chapters,

        PUBLIC_CHAPTERS: public_chapters,
        PRIVATE_CHAPTERS: private_chapters,

        PUBLIC_WITH_MOVES: public_with_moves,
        PRIVATE_WITH_MOVES: private_with_moves,

        PUBLIC_CHAPTER_TYPE_COUNTS: public_chapter_type_counts,
        PRIVATE_CHAPTER_TYPE_COUNTS: private_chapter_type_counts,

        TOTAL_CHAPTERS: total_chapters,
        STUDY_TYPE_COUNTS: study_type_counts,
        CLONE_STUDIES: clone_studies,

        TOTAL_GAME_LIKE_PUBLIC: total_game_like_public,
        TOTAL_GAME_LIKE_PRIVATE: total_game_like_private,

        ANNOTATED_GAME_LIKE_PUBLIC: annotated_game_like_public,
        ANNOTATED_GAME_LIKE_PRIVATE: annotated_game_like_private,

        PCT_ANNOTATED_GAME_LIKE_PUBLIC: pct_annotated_game_like_public,
        PCT_ANNOTATED_GAME_LIKE_PRIVATE: pct_annotated_game_like_private,

        # --- NEW PLAYER-TYPE METRICS ---
        PLAYER_TYPE_TOTAL: player_type_total,
        PLAYER_TYPE_ANNOTATED: player_type_annotated,
        PCT_PLAYER_TYPE_ANNOTATED: pct_player_type_annotated,

        UNIQUE_PLAYER_TYPE_TOTAL: unique_player_type_total,
        UNIQUE_PLAYER_TYPE_ANNOTATED: unique_player_type_annotated,
        PCT_UNIQUE_PLAYER_TYPE_ANNOTATED: pct_unique_player_type_annotated,

        # --- NEW PUBLIC / PRIVATE PLAYER-TYPE METRICS ---
        PUBLIC_PLAYER_TYPE_TOTAL: public_player_type_total,
        PUBLIC_PLAYER_TYPE_ANNOTATED: public_player_type_annotated,
        PCT_PUBLIC_PLAYER_TYPE_ANNOTATED: pct_public_player_type_annotated,

        PRIVATE_PLAYER_TYPE_TOTAL: private_player_type_total,
        PRIVATE_PLAYER_TYPE_ANNOTATED: private_player_type_annotated,
        PCT_PRIVATE_PLAYER_TYPE_ANNOTATED: pct_private_player_type_annotated,

        # --- NEW UNIQUE PUBLIC / PRIVATE PLAYER-TYPE METRICS ---
        UNIQUE_PUBLIC_PLAYER_TYPE_TOTAL: unique_public_player_type_total,
        UNIQUE_PUBLIC_PLAYER_TYPE_ANNOTATED:
            unique_public_player_type_annotated,
        PCT_UNIQUE_PUBLIC_PLAYER_TYPE_ANNOTATED:
            pct_unique_public_player_type_annotated,

        UNIQUE_PRIVATE_PLAYER_TYPE_TOTAL: unique_private_player_type_total,
        UNIQUE_PRIVATE_PLAYER_TYPE_ANNOTATED:
            unique_private_player_type_annotated,
        PCT_UNIQUE_PRIVATE_PLAYER_TYPE_ANNOTATED:
            pct_unique_private_player_type_annotated,
    }


# pylint: disable=too-many-statements
def write_markdown_report(metrics, output_path: Path):
    """Write study metrics to a markdown file."""

    with output_path.open("w", encoding="utf-8") as f:
        f.write("# Study Metrics Report\n\n")

        f.write("## Study Counts\n")
        f.write(f"- Total studies: **{metrics[TOTAL_STUDIES]}**\n")
        f.write(f"- Public studies: **{metrics[PUBLIC_STUDIES]}**\n")
        f.write(f"- Private studies: **{metrics[PRIVATE_STUDIES]}**\n")
        f.write("\n")

        f.write("## Studies by Type\n")
        for stype, count in metrics[STUDY_TYPE_COUNTS].items():
            f.write(f"- {stype}: **{count}**\n")
        f.write("\n")

        f.write("## Clone Studies\n")
        f.write(f"- Clone studies: **{metrics[CLONE_STUDIES]}**\n\n")

        f.write("## Chapter Counts\n")
        f.write(f"- Public chapters: **{metrics[PUBLIC_CHAPTERS]}**\n")
        f.write(f"- Private chapters: **{metrics[PRIVATE_CHAPTERS]}**\n")
        f.write(f"- Total chapters: **{metrics[TOTAL_CHAPTERS]}**\n\n")

        f.write("## Annotated Studies\n")
        f.write(f"- Public annotated studies: "
                f"**{metrics[ANNOTATED_PUBLIC_STUDIES]}**\n")
        f.write(f"- Private annotated studies: "
                f"**{metrics[ANNOTATED_PRIVATE_STUDIES]}**\n")
        f.write("\n")

        f.write("## WIP Studies\n")
        f.write(f"- Public WIP studies: **{metrics[WIP_PUBLIC_STUDIES]}**\n")
        f.write(f"- Private WIP studies: **{metrics[WIP_PRIVATE_STUDIES]}**\n")
        f.write("\n")

        f.write("## Annotated Chapters\n")
        f.write(f"- Public annotated chapters: "
                f"**{metrics[ANNOTATED_PUBLIC_CHAPTERS]}**\n")
        f.write(f"- Private annotated chapters: "
                f"**{metrics[ANNOTATED_PRIVATE_CHAPTERS]}**\n")
        f.write("\n")

        f.write("## Chapters With Moves\n")
        f.write(f"- Public chapters with moves: "
                f"**{metrics[PUBLIC_WITH_MOVES]}**\n")
        f.write(f"- Private chapters with moves: "
                f"**{metrics[PRIVATE_WITH_MOVES]}**\n")
        f.write("\n")

        f.write("## Chapter Types (Public)\n")
        for ctype, count in metrics[PUBLIC_CHAPTER_TYPE_COUNTS].items():
            f.write(f"- {ctype}: **{count}**\n")
        f.write("\n")

        f.write("## Chapter Types (Private)\n")
        for ctype, count in metrics[PRIVATE_CHAPTER_TYPE_COUNTS].items():
            f.write(f"- {ctype}: **{count}**\n")
        f.write("\n")

        f.write("## Game / Game Fragment Chapters\n")
        f.write(f"- Public game-like chapters: "
                f"**{metrics[TOTAL_GAME_LIKE_PUBLIC]}**\n")
        f.write(f"- Private game-like chapters: "
                f"**{metrics[TOTAL_GAME_LIKE_PRIVATE]}**\n\n")

        f.write("## Annotated Game / Game Fragment Chapters\n")
        f.write(f"- Public annotated game-like chapters: "
                f"**{metrics[ANNOTATED_GAME_LIKE_PUBLIC]}**\n")
        f.write(f"- Private annotated game-like chapters: "
                f"**{metrics[ANNOTATED_GAME_LIKE_PRIVATE]}**\n\n")

        f.write("## Percentage Annotated (Game-like Chapters)\n")
        f.write(f"- Public: "
                f"**{metrics[PCT_ANNOTATED_GAME_LIKE_PUBLIC]:.2f}%**\n")
        f.write(f"- Private: "
                f"**{metrics[PCT_ANNOTATED_GAME_LIKE_PRIVATE]:.2f}%**\n\n")

        f.write("## Player-Type Game-Like Chapters\n")
        f.write(f"- Total player-type game-like chapters: "
                f"**{metrics[PLAYER_TYPE_TOTAL]}**\n")
        f.write(f"- Annotated player-type chapters: "
                f"**{metrics[PLAYER_TYPE_ANNOTATED]}**\n")
        f.write(f"- Percentage annotated: "
                f"**{metrics[PCT_PLAYER_TYPE_ANNOTATED]:.2f}%**\n\n")

        f.write("## Unique Player-Type Games (Deduplicated)\n")
        f.write(f"- Unique player-type games: "
                f"**{metrics[UNIQUE_PLAYER_TYPE_TOTAL]}**\n")
        f.write(f"- Unique annotated player-type games: "
                f"**{metrics[UNIQUE_PLAYER_TYPE_ANNOTATED]}**\n")
        f.write(f"- Percentage annotated (unique): "
                f"**{metrics[PCT_UNIQUE_PLAYER_TYPE_ANNOTATED]:.2f}%**\n\n")

        f.write("## Public Player-Type Game-Like Chapters\n")
        f.write(f"- Total: **{metrics[PUBLIC_PLAYER_TYPE_TOTAL]}**\n")
        f.write(f"- Annotated: **{metrics[PUBLIC_PLAYER_TYPE_ANNOTATED]}**\n")
        f.write(f"- Percentage annotated: "
                f"**{metrics[PCT_PUBLIC_PLAYER_TYPE_ANNOTATED]:.2f}%**\n\n")

        f.write("## Private Player-Type Game-Like Chapters\n")
        f.write(f"- Total: **{metrics[PRIVATE_PLAYER_TYPE_TOTAL]}**\n")
        f.write(f"- Annotated: **{metrics[PRIVATE_PLAYER_TYPE_ANNOTATED]}**\n")
        f.write(f"- Percentage annotated: "
                f"**{metrics[PCT_PRIVATE_PLAYER_TYPE_ANNOTATED]:.2f}%**\n\n")

        f.write("## Unique Public Player-Type Games\n")
        f.write(f"- Unique public player-type games: "
                f"**{metrics[UNIQUE_PUBLIC_PLAYER_TYPE_TOTAL]}**\n")
        f.write(f"- Unique annotated public player-type games: "
                f"**{metrics[UNIQUE_PUBLIC_PLAYER_TYPE_ANNOTATED]}**\n")
        f.write(f"- Percentage annotated (unique): "
                f"**{metrics[PCT_UNIQUE_PUBLIC_PLAYER_TYPE_ANNOTATED]:.2f}%**\n\n")

        f.write("## Unique Private Player-Type Games\n")
        f.write(f"- Unique private player-type games: "
                f"**{metrics[UNIQUE_PRIVATE_PLAYER_TYPE_TOTAL]}**\n")
        f.write(f"- Unique annotated private player-type games: "
                f"**{metrics[UNIQUE_PRIVATE_PLAYER_TYPE_ANNOTATED]}**\n")
        f.write(f"- Percentage annotated (unique): "
                f"**{metrics[PCT_UNIQUE_PRIVATE_PLAYER_TYPE_ANNOTATED]:.2f}%**\n\n")

        f.write("\n_End of report._\n")


def get_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate the study metrics for a run."
    )

    parser.add_argument(
        "--run",
        required=True,
        help="Name of the run.",
    )

    return parser.parse_args()


def main():
    args = get_args()
    run_name = args.run

    try:
        check_cwd()

        runs_root = load_runs()
        runs = runs_root[RunsSchema.TopLevel.KEY]

        run = None

        for candidate_run in runs:
            if candidate_run[RunsSchema.Struct.NAME] == run_name:
                run = candidate_run
                break

        if run is None:
            raise ValueError(f"Unknown run: {run_name}")

        root = load_study_info_concepts()

        studies = root[
            StudyInfoConceptsSchema.TopLevel.KEY
        ]

        filtered_study_ids = set(
            load_studies_list_filtered(run_name)
        )

        filtered_studies = [
            study
            for study in studies
            if study[StudyInfoConceptsSchema.Struct.ID]
            in filtered_study_ids
        ]

        metrics = compute_metrics(filtered_studies)
        metrics_path = study_metrics_path(run_name)

        write_markdown_report(
            metrics,
            metrics_path,
        )
        print(f"Wrote {metrics_path}")

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) # pylint: disable=raise-missing-from


if __name__ == "__main__":
    main()
