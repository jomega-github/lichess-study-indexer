#!/usr/bin/env python3
import json
from pathlib import Path

from lichess_study_indexer.config.workspace import (
    check_cwd,
)

from lichess_study_indexer.config.repositories import (
    load_study_info_concepts,
    study_metrics_path,
)

from lichess_study_indexer.config.schema_study_info_concepts import (
    StudyInfoConceptsSchema,
)


def looks_like_player(name: str) -> bool:
    if not isinstance(name, str):
        return False
    name = name.strip()
    if not name:
        return False
    if any(c in name for c in "()?+"):
        return False
    if " " in name:
        words = name.split()
        if any(w and w[0].islower() for w in words):
            return False
    return True


# ------------------------------------------------------------
# Player-type game-like chapters (same criteria as player index)
# ------------------------------------------------------------
def is_player_type(ch):
    if not ch[StudyInfoConceptsSchema.ChapterStruct.HAS_MOVES]:
        return False

    ctype = ch[StudyInfoConceptsSchema.ChapterStruct.CHAPTER_TYPE]
    if ctype not in ("game", "game_fragment"):
        return False

    white = ch.get("White")
    black = ch.get("Black")
    if not white or not black:
        return False
    if not looks_like_player(white):
        return False
    if not looks_like_player(black):
        return False

    if not ch[StudyInfoConceptsSchema.ChapterStruct.CHAPTER_URL]:
        return False

    return True


def compute_metrics(study_info):
    """Compute all study metrics."""

    # --- Visibility splits ---
    public_studies = [s for s in study_info if s[StudyInfoConceptsSchema.Struct.VISIBILITY] == "PUBLIC"]
    private_studies = [s for s in study_info if s[StudyInfoConceptsSchema.Struct.VISIBILITY] == "PRIVATE"]

    # --- WIP studies ---
    wip_public_studies = sum(1 for s in public_studies if s[StudyInfoConceptsSchema.Struct.IS_WIP_STUDY])
    wip_private_studies = sum(1 for s in private_studies if s[StudyInfoConceptsSchema.Struct.IS_WIP_STUDY])

    # --- Chapter lists ---
    public_chapters_list = [ch for s in public_studies for ch in s[StudyInfoConceptsSchema.Struct.CHAPTERS]]
    private_chapters_list = [ch for s in private_studies for ch in s[StudyInfoConceptsSchema.Struct.CHAPTERS]]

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
    public_player_type = [ch for ch in public_chapters_list if is_player_type(ch)]
    private_player_type = [ch for ch in private_chapters_list if is_player_type(ch)]

    # ------------------------------------------------------------
    # Unique public / private player-type game-like chapters
    # ------------------------------------------------------------
    # Public unique
    public_hash_to_chapters = {}
    for ch in public_player_type:
        h = ch[StudyInfoConceptsSchema.ChapterStruct.MAINLINE_HASH]
        if not h:
            continue
        public_hash_to_chapters.setdefault(h, []).append(ch)

    unique_public_player_type_total = len(public_hash_to_chapters)

    unique_public_player_type_annotated = sum(
        1 for group in public_hash_to_chapters.values()
        if any(ch[StudyInfoConceptsSchema.ChapterStruct.IS_ANNOTATED_CHAPTER] for ch in group)
    )

    pct_unique_public_player_type_annotated = (
        unique_public_player_type_annotated / unique_public_player_type_total * 100
        if unique_public_player_type_total > 0 else 0.0
    )

    # Private unique
    private_hash_to_chapters = {}
    for ch in private_player_type:
        h = ch[StudyInfoConceptsSchema.ChapterStruct.MAINLINE_HASH]
        if not h:
            continue
        private_hash_to_chapters.setdefault(h, []).append(ch)

    unique_private_player_type_total = len(private_hash_to_chapters)

    unique_private_player_type_annotated = sum(
        1 for group in private_hash_to_chapters.values()
        if any(ch[StudyInfoConceptsSchema.ChapterStruct.IS_ANNOTATED_CHAPTER] for ch in group)
    )

    pct_unique_private_player_type_annotated = (
        unique_private_player_type_annotated / unique_private_player_type_total * 100
        if unique_private_player_type_total > 0 else 0.0
    )

    # Raw counts
    public_player_type_total = len(public_player_type)
    private_player_type_total = len(private_player_type)

    public_player_type_annotated = sum(
        1 for ch in public_player_type if ch[StudyInfoConceptsSchema.ChapterStruct.IS_ANNOTATED_CHAPTER]
    )
    private_player_type_annotated = sum(
        1 for ch in private_player_type if ch[StudyInfoConceptsSchema.ChapterStruct.IS_ANNOTATED_CHAPTER]
    )

    # Percentages
    pct_public_player_type_annotated = (
        public_player_type_annotated / public_player_type_total * 100
        if public_player_type_total > 0 else 0.0
    )

    pct_private_player_type_annotated = (
        private_player_type_annotated / private_player_type_total * 100
        if private_player_type_total > 0 else 0.0
    )

    # Raw counts
    player_type_total = len(player_type_chapters)
    player_type_annotated = sum(
        1 for ch in player_type_chapters if ch[StudyInfoConceptsSchema.ChapterStruct.IS_ANNOTATED_CHAPTER]
    )

    # Deduplicate by mainline_hash
    hash_to_chapters = {}
    for ch in player_type_chapters:
        h = ch[StudyInfoConceptsSchema.ChapterStruct.MAINLINE_HASH]
        if not h:
            continue
        hash_to_chapters.setdefault(h, []).append(ch)

    unique_player_type_total = len(hash_to_chapters)

    unique_player_type_annotated = sum(
        1 for group in hash_to_chapters.values()
        if any(ch[StudyInfoConceptsSchema.ChapterStruct.IS_ANNOTATED_CHAPTER] for ch in group)
    )

    # Percentages
    pct_player_type_annotated = (
        player_type_annotated / player_type_total * 100
        if player_type_total > 0 else 0.0
    )

    pct_unique_player_type_annotated = (
        unique_player_type_annotated / unique_player_type_total * 100
        if unique_player_type_total > 0 else 0.0
    )

    # --- Study type counts ---
    study_type_counts = {}
    for s in study_info:
        stype = s[StudyInfoConceptsSchema.Struct.STUDY_TYPE]
        study_type_counts[stype] = study_type_counts.get(stype, 0) + 1

    # --- Clone studies ---
    clone_studies = sum(1 for s in study_info if s[StudyInfoConceptsSchema.Struct.IS_CLONE_STUDY])

    # --- Basic chapter counts ---
    public_chapters = len(public_chapters_list)
    private_chapters = len(private_chapters_list)

    # --- Annotated studies ---
    annotated_public_studies = sum(1 for s in public_studies if s[StudyInfoConceptsSchema.Struct.IS_ANNOTATED_STUDY])
    annotated_private_studies = sum(1 for s in private_studies if s[StudyInfoConceptsSchema.Struct.IS_ANNOTATED_STUDY])

    # --- Annotated chapters ---
    annotated_public_chapters = sum(1 for ch in public_chapters_list if ch[StudyInfoConceptsSchema.ChapterStruct.IS_ANNOTATED_CHAPTER])
    annotated_private_chapters = sum(1 for ch in private_chapters_list if ch[StudyInfoConceptsSchema.ChapterStruct.IS_ANNOTATED_CHAPTER])

    # --- Chapters with moves ---
    public_with_moves = sum(1 for ch in public_chapters_list if ch[StudyInfoConceptsSchema.ChapterStruct.HAS_MOVES])
    private_with_moves = sum(1 for ch in private_chapters_list if ch[StudyInfoConceptsSchema.ChapterStruct.HAS_MOVES])

    # --- Game-like chapters ---
    game_like_public = [
        ch for ch in public_chapters_list
        if ch[StudyInfoConceptsSchema.ChapterStruct.CHAPTER_TYPE] in ("game", "game_fragment")
    ]
    game_like_private = [
        ch for ch in private_chapters_list
        if ch[StudyInfoConceptsSchema.ChapterStruct.CHAPTER_TYPE] in ("game", "game_fragment")
    ]

    total_game_like_public = len(game_like_public)
    total_game_like_private = len(game_like_private)

    # --- Annotated game-like chapters ---
    annotated_game_like_public = sum(
        1 for ch in game_like_public if ch[StudyInfoConceptsSchema.ChapterStruct.IS_ANNOTATED_CHAPTER]
    )
    annotated_game_like_private = sum(
        1 for ch in game_like_private if ch[StudyInfoConceptsSchema.ChapterStruct.IS_ANNOTATED_CHAPTER]
    )

    # --- Percent annotated ---
    pct_annotated_game_like_public = (
        annotated_game_like_public / total_game_like_public * 100
        if total_game_like_public > 0 else 0.0
    )
    pct_annotated_game_like_private = (
        annotated_game_like_private / total_game_like_private * 100
        if total_game_like_private > 0 else 0.0
    )

    # --- Chapter type counts ---
    chapter_types = [
        "Chess960", "Three-check", "Crazyhouse", "King of the Hill",
        "Antichess", "Atomic", "Horde", "Racing Kings",
        "no_moves", "odds_game", "game_fragment", "game",
    ]

    public_chapter_type_counts = {ctype: 0 for ctype in chapter_types}
    private_chapter_type_counts = {ctype: 0 for ctype in chapter_types}

    for ch in public_chapters_list:
        ctype = ch[StudyInfoConceptsSchema.ChapterStruct.CHAPTER_TYPE]
        if ctype in public_chapter_type_counts:
            public_chapter_type_counts[ctype] += 1

    for ch in private_chapters_list:
        ctype = ch[StudyInfoConceptsSchema.ChapterStruct.CHAPTER_TYPE]
        if ctype in private_chapter_type_counts:
            private_chapter_type_counts[ctype] += 1

    # ------------------------------------------------------------
    # Return final metrics dictionary
    # ------------------------------------------------------------
    return {
        "total_studies": len(study_info),
        "public_studies": len(public_studies),
        "private_studies": len(private_studies),

        "wip_public_studies": wip_public_studies,
        "wip_private_studies": wip_private_studies,

        "annotated_public_studies": annotated_public_studies,
        "annotated_private_studies": annotated_private_studies,

        "annotated_public_chapters": annotated_public_chapters,
        "annotated_private_chapters": annotated_private_chapters,

        "public_chapters": public_chapters,
        "private_chapters": private_chapters,

        "public_with_moves": public_with_moves,
        "private_with_moves": private_with_moves,

        "public_chapter_type_counts": public_chapter_type_counts,
        "private_chapter_type_counts": private_chapter_type_counts,

        "total_chapters": total_chapters,
        "study_type_counts": study_type_counts,
        "clone_studies": clone_studies,

        "total_game_like_public": total_game_like_public,
        "total_game_like_private": total_game_like_private,

        "annotated_game_like_public": annotated_game_like_public,
        "annotated_game_like_private": annotated_game_like_private,

        "pct_annotated_game_like_public": pct_annotated_game_like_public,
        "pct_annotated_game_like_private": pct_annotated_game_like_private,

        # --- NEW PLAYER-TYPE METRICS ---
        "player_type_total": player_type_total,
        "player_type_annotated": player_type_annotated,
        "pct_player_type_annotated": pct_player_type_annotated,

        "unique_player_type_total": unique_player_type_total,
        "unique_player_type_annotated": unique_player_type_annotated,
        "pct_unique_player_type_annotated": pct_unique_player_type_annotated,

        # --- NEW PUBLIC / PRIVATE PLAYER-TYPE METRICS ---
        "public_player_type_total": public_player_type_total,
        "public_player_type_annotated": public_player_type_annotated,
        "pct_public_player_type_annotated": pct_public_player_type_annotated,

        "private_player_type_total": private_player_type_total,
        "private_player_type_annotated": private_player_type_annotated,
        "pct_private_player_type_annotated": pct_private_player_type_annotated,

        # --- NEW UNIQUE PUBLIC / PRIVATE PLAYER-TYPE METRICS ---
        "unique_public_player_type_total": unique_public_player_type_total,
        "unique_public_player_type_annotated": unique_public_player_type_annotated,
        "pct_unique_public_player_type_annotated": pct_unique_public_player_type_annotated,

        "unique_private_player_type_total": unique_private_player_type_total,
        "unique_private_player_type_annotated": unique_private_player_type_annotated,
        "pct_unique_private_player_type_annotated": pct_unique_private_player_type_annotated,
    }


def write_markdown_report(metrics, output_path: Path):
    """Write study metrics to a markdown file."""

    with output_path.open("w", encoding="utf-8") as f:
        f.write("# Study Metrics Report\n\n")

        f.write("## Study Counts\n")
        f.write(f"- Total studies: **{metrics['total_studies']}**\n")
        f.write(f"- Public studies: **{metrics['public_studies']}**\n")
        f.write(f"- Private studies: **{metrics['private_studies']}**\n")
        f.write("\n")

        f.write("## Studies by Type\n")
        for stype, count in metrics["study_type_counts"].items():
            f.write(f"- {stype}: **{count}**\n")
        f.write("\n")

        f.write("## Clone Studies\n")
        f.write(f"- Clone studies: **{metrics['clone_studies']}**\n\n")

        f.write("## Chapter Counts\n")
        f.write(f"- Public chapters: **{metrics['public_chapters']}**\n")
        f.write(f"- Private chapters: **{metrics['private_chapters']}**\n")
        f.write(f"- Total chapters: **{metrics['total_chapters']}**\n\n")

        f.write("## Annotated Studies\n")
        f.write(f"- Public annotated studies: **{metrics['annotated_public_studies']}**\n")
        f.write(f"- Private annotated studies: **{metrics['annotated_private_studies']}**\n")
        f.write("\n")

        f.write("## WIP Studies\n")
        f.write(f"- Public WIP studies: **{metrics['wip_public_studies']}**\n")
        f.write(f"- Private WIP studies: **{metrics['wip_private_studies']}**\n")
        f.write("\n")

        f.write("## Annotated Chapters\n")
        f.write(f"- Public annotated chapters: **{metrics['annotated_public_chapters']}**\n")
        f.write(f"- Private annotated chapters: **{metrics['annotated_private_chapters']}**\n")
        f.write("\n")

        f.write("## Chapters With Moves\n")
        f.write(f"- Public chapters with moves: **{metrics['public_with_moves']}**\n")
        f.write(f"- Private chapters with moves: **{metrics['private_with_moves']}**\n")
        f.write("\n")

        f.write("## Chapter Types (Public)\n")
        for ctype, count in metrics["public_chapter_type_counts"].items():
            f.write(f"- {ctype}: **{count}**\n")
        f.write("\n")

        f.write("## Chapter Types (Private)\n")
        for ctype, count in metrics["private_chapter_type_counts"].items():
            f.write(f"- {ctype}: **{count}**\n")
        f.write("\n")

        f.write("## Game / Game Fragment Chapters\n")
        f.write(f"- Public game-like chapters: **{metrics['total_game_like_public']}**\n")
        f.write(f"- Private game-like chapters: **{metrics['total_game_like_private']}**\n\n")

        f.write("## Annotated Game / Game Fragment Chapters\n")
        f.write(f"- Public annotated game-like chapters: **{metrics['annotated_game_like_public']}**\n")
        f.write(f"- Private annotated game-like chapters: **{metrics['annotated_game_like_private']}**\n\n")

        f.write("## Percentage Annotated (Game-like Chapters)\n")
        f.write(f"- Public: **{metrics['pct_annotated_game_like_public']:.2f}%**\n")
        f.write(f"- Private: **{metrics['pct_annotated_game_like_private']:.2f}%**\n\n")

        f.write("## Player-Type Game-Like Chapters\n")
        f.write(f"- Total player-type game-like chapters: **{metrics['player_type_total']}**\n")
        f.write(f"- Annotated player-type chapters: **{metrics['player_type_annotated']}**\n")
        f.write(f"- Percentage annotated: **{metrics['pct_player_type_annotated']:.2f}%**\n\n")

        f.write("## Unique Player-Type Games (Deduplicated)\n")
        f.write(f"- Unique player-type games: **{metrics['unique_player_type_total']}**\n")
        f.write(f"- Unique annotated player-type games: **{metrics['unique_player_type_annotated']}**\n")
        f.write(f"- Percentage annotated (unique): **{metrics['pct_unique_player_type_annotated']:.2f}%**\n\n")

        f.write("## Public Player-Type Game-Like Chapters\n")
        f.write(f"- Total: **{metrics['public_player_type_total']}**\n")
        f.write(f"- Annotated: **{metrics['public_player_type_annotated']}**\n")
        f.write(f"- Percentage annotated: **{metrics['pct_public_player_type_annotated']:.2f}%**\n\n")

        f.write("## Private Player-Type Game-Like Chapters\n")
        f.write(f"- Total: **{metrics['private_player_type_total']}**\n")
        f.write(f"- Annotated: **{metrics['private_player_type_annotated']}**\n")
        f.write(f"- Percentage annotated: **{metrics['pct_private_player_type_annotated']:.2f}%**\n\n")

        f.write("## Unique Public Player-Type Games\n")
        f.write(f"- Unique public player-type games: **{metrics['unique_public_player_type_total']}**\n")
        f.write(f"- Unique annotated public player-type games: **{metrics['unique_public_player_type_annotated']}**\n")
        f.write(f"- Percentage annotated (unique): **{metrics['pct_unique_public_player_type_annotated']:.2f}%**\n\n")

        f.write("## Unique Private Player-Type Games\n")
        f.write(f"- Unique private player-type games: **{metrics['unique_private_player_type_total']}**\n")
        f.write(f"- Unique annotated private player-type games: **{metrics['unique_private_player_type_annotated']}**\n")
        f.write(f"- Percentage annotated (unique): **{metrics['pct_unique_private_player_type_annotated']:.2f}%**\n\n")

        f.write("\n_End of report._\n")


def main():
    try:
        check_cwd()

        root = load_study_info_concepts()

        studies = root[
            StudyInfoConceptsSchema.TopLevel.KEY
        ]

        metrics = compute_metrics(studies)

        metrics_path = study_metrics_path()
        write_markdown_report(
            metrics,
            metrics_path,
        )
        print(f"Wrote {metrics_path}")

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1)
