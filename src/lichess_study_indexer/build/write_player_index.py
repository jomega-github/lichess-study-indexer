#!/usr/bin/env python3
import json
from pathlib import Path
import re
import argparse

from lichess_study_indexer.config.workspace import (
    check_cwd,
)

from lichess_study_indexer.config.repositories import (
    player_index_path,
    opening_index_path,
    load_player_identity,
    load_opening_epd_map,
    load_study_info_concepts,
)

from lichess_study_indexer.config.schema_player_identity import (
    PlayerIdentitySchema
)

from lichess_study_indexer.config.schema_study_info_concepts import (
    StudyInfoConceptsSchema
)


# Opening classifier imports
from lichess_study_indexer.build.opening_classifier_epd import classify_opening_epd

# ------------------------------------------------------------
# Helpers
# ------------------------------------------------------------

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


def valid_date(date_str: str):
    if not isinstance(date_str, str):
        return None
    if date_str == "????.??.??":
        return None
    return date_str


def extract_last_name(name: str):
    """Extract last name for sorting."""
    name = name.strip()

    # Case 1: "Last, First"
    if "," in name:
        return name.split(",", 1)[0].strip().lower()

    # Case 2: "First Middle Last"
    if " " in name:
        return name.split()[-1].strip().lower()

    # Case 3: login name
    return name.lower()


def sort_key(entry):
    last_name, header, url, mainline_hash = entry

    # Extract players again from header
    m = re.match(r".*?:\s*(.*?)\s*-\s*(.*?)(?:;|$)", header)
    if m:
        white_name = m.group(1).strip()
        black_name = m.group(2).strip()
    else:
        white_name = ""
        black_name = ""

    white_last = extract_last_name(white_name)
    black_last = extract_last_name(black_name)

    # Extract date (last semicolon-separated field)
    parts = header.split(";")
    date = parts[-1].strip() if len(parts) > 1 else ""

    return (
        white_last,
        white_name.lower(),
        black_last,
        black_name.lower(),
        date,
        mainline_hash or "",
        url
    )


def opening_sort_key(entry):
    header = entry[1]

    # Extract opening name (first semicolon-separated field)
    opening_name = header.split(";", 1)[0]

    # ECO is always the first token of opening_name
    parts = opening_name.split()
    eco = parts[0] if parts else ""

    return (eco, opening_name.lower(), header.lower())


def get_args():
    parser = argparse.ArgumentParser(
        description="Write the player index."
    )
    parser.add_argument(
        "--include-fragments",
        action="store_true",
        help="Include game fragments in the player index"
    )
    parser.add_argument(
        "--include_opening",
        action="store_true",
        help="Include opening name in player index (default: ECO only)"
    )
    return parser.parse_args()


# ------------------------------------------------------------
# Main
# ------------------------------------------------------------

def main():
    args = get_args()

    try:
        check_cwd()

        include_fragments = args.include_fragments
        include_opening = args.include_opening

        # Load ignore list
        identity_root = load_player_identity()
        identity = identity_root[PlayerIdentitySchema.TopLevel.KEY]
        ignore_list = identity[PlayerIdentitySchema.Struct.IGNORE]

        # Load opening DB
        opening_db = load_opening_epd_map()

        # Load study_info
        study_info_concepts_root = load_study_info_concepts()
        study_info_concepts = study_info_concepts_root[
            StudyInfoConceptsSchema.TopLevel.KEY
        ]

        # Set output paths
        player_index_file = player_index_path()
        opening_index_file = opening_index_path()

        # ------------------------------------------------------------
        # First pass: count hashes ONLY for chapters that survive filtering
        # ------------------------------------------------------------
        hash_counts = {}

        for study in study_info_concepts:
            sid = study["id"]
            if study["visibility"] != "PUBLIC":
                continue

            for ch in study["chapters"]:

                if not ch.get("has_moves", True):
                    continue

                if not include_fragments and ch.get("chapter_type") == "game_fragment":
                    continue

                white = ch.get("White")
                black = ch.get("Black")

                if white in ignore_list or black in ignore_list:
                    continue

                if not white or not black:
                    continue
                if not looks_like_player(white):
                    continue
                if not looks_like_player(black):
                    continue

                chapter_url = ch.get("ChapterURL")
                if not chapter_url:
                    continue

                h = ch.get("mainline_hash")
                if h:
                    hash_counts[h] = hash_counts.get(h, 0) + 1

        # ------------------------------------------------------------
        # Assign duplicate group numbers
        # ------------------------------------------------------------
        dup_group = {}
        group_id = 1

        for h, count in hash_counts.items():
            if count > 1:
                dup_group[h] = group_id
                group_id += 1

        max_group = group_id - 1

        # ------------------------------------------------------------
        # Second pass: build entries
        # ------------------------------------------------------------
        player_entries = []
        opening_entries = []

        for study in study_info_concepts:
            sid = study["id"]
            if study["visibility"] != "PUBLIC":
                continue

            for ch in study["chapters"]:

                if not ch.get("has_moves", True):
                    continue

                if not include_fragments and ch.get("chapter_type") == "game_fragment":
                    continue

                white = ch.get("White")
                black = ch.get("Black")

                if white in ignore_list or black in ignore_list:
                    continue

                if not white or not black:
                    continue
                if not looks_like_player(white):
                    continue
                if not looks_like_player(black):
                    continue

                chapter_url = ch.get("ChapterURL")
                if not chapter_url:
                    continue

                site = ch.get("Site")
                date = valid_date(ch.get("Date"))

                ctype = ch.get("chapter_type", "game")
                prefix_map = {
                    "game": "Game",
                    "game_fragment": "Game fragment",
                    "odds_game": "Odds game",
                    "Chess960": "Chess960",
                    "Atomic": "Atomic",
                    "Crazyhouse": "Crazyhouse",
                    "Three-check": "Three-check",
                    "King of the Hill": "King of the Hill",
                    "Antichess": "Antichess",
                    "Horde": "Horde",
                    "Racing Kings": "Racing Kings",
                    "no_moves": None,
                }
                prefix = prefix_map.get(ctype)
                if prefix is None:
                    continue

                annotated = ch.get("is_annotated_chapter", False)
                if annotated and prefix in ("Game", "Game fragment"):
                    prefix = prefix + "*"

                # Opening classification
                moves_str = ch.get("mainline_normalized", "")
                initial_fen = ch.get("FEN")
                opening_name, match_len = classify_opening_epd(
                    moves_str,
                    opening_db,
                    chapter_url,
                    initial_fen
                )

                # ECO extraction from opening name
                eco = None
                if opening_name:
                    eco = opening_name.split()[0]  # ECO always first token

                # ------------------------------------------------------------
                # Build PLAYER INDEX header
                # ------------------------------------------------------------
                parts = [f"{prefix}: {white} - {black}"]
                if site:
                    parts.append(site)
                if date:
                    parts.append(date)

                result = ch.get("Result")
                if result:
                    parts.append(result)

                # ECO always included
                if eco:
                    parts.append(eco)

                # Opening name only if --include_opening
                if include_opening and opening_name:
                    parts.append(opening_name)

                header = "; ".join(parts)

                mainline_hash = ch.get("mainline_hash")
                group = dup_group.get(mainline_hash)
                if group:
                    header = header + f" (dup #{group})"

                last_name = extract_last_name(white)
                player_entries.append((last_name, header, chapter_url, mainline_hash))

                # ------------------------------------------------------------
                # Build OPENING INDEX header
                # ------------------------------------------------------------
                if opening_name:
                    # opening_name already contains ECO, so do NOT prepend eco
                    opening_header = f"{opening_name}; {prefix}: {white} - {black}"
                else:
                    # fallback: no opening name, so use ECO alone
                    opening_header = f"{eco}; {prefix}: {white} - {black}"

                if site:
                    opening_header += f"; {site}"
                if date:
                    opening_header += f"; {date}"
                if result:
                    opening_header += f"; {result}"

                if group:
                    opening_header += f" (dup #{group})"

                opening_entries.append((last_name, opening_header, chapter_url, mainline_hash))

        # Sort both indexes
        player_entries.sort(key=sort_key)
        opening_entries.sort(key=opening_sort_key)

        print(f"player_entries={len(player_entries)}")
        print(f"opening_entries={len(opening_entries)}")

        # ------------------------------------------------------------
        # Write PLAYER INDEX
        # ------------------------------------------------------------
        with player_index_file.open("w", encoding="utf-8") as f:
            f.write("# Player Index\n\n")
            f.write("Note: A \"*\" indicates that the game is annotated.\n\n")
            f.write("Note: \"(dup #N)\" indicates the group number of games that appear in multiple chapters.\n")
            f.write("Groups are determined by mainline moves, White player name, Black player name,\n")
            f.write("Site, and Date.\n")
            f.write(f"There are currently {max_group} groups.\n\n")
            for last_name, header, url, mainline_hash in player_entries:
                f.write(f"{header}; {url}\n\n")

        # ------------------------------------------------------------
        # Write OPENING INDEX
        # ------------------------------------------------------------
        with opening_index_file.open("w", encoding="utf-8") as f:
            f.write("# Opening Index\n\n")
            f.write("Note: A \"*\" indicates that the game is annotated.\n\n")
            f.write("Note: \"(dup #N)\" indicates the group number of games that appear in multiple chapters.\n")
            f.write("Groups are determined by mainline moves, White player name, Black player name,\n")
            f.write("Site, and Date.\n")
            f.write(f"There are currently {max_group} groups.\n\n")
            f.write("Sorted by ECO + opening name.\n\n")
            for last_name, header, url, mainline_hash in opening_entries:
                f.write(f"{header}; {url}\n\n")

        print(f"Wrote {player_index_file}")
        print(f"Wrote {opening_index_file}")

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
