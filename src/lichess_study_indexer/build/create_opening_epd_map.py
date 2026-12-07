#!/usr/bin/env python3

"""
Create a mapping from EPD positions to opening names.

The generated file converts opening move sequences from the
Lichess openings database into chess positions and maps each
resulting EPD to its corresponding opening name.

This mapping is used for position-based opening classification.
"""

from typing import Any
import chess

from lichess_study_indexer.infrastructure.workspace import (
    check_cwd,
)

from lichess_study_indexer.infrastructure.repositories import (
    load_lichess_openings,
    opening_epd_map_path,
    write_opening_epd_map,
)

from lichess_study_indexer.config.schema_lichess_openings import (
    LichessOpeningsSchema,
)


def get_epd_after_moves(san_moves):
    """
    Given a list of SAN moves, return the EPD string after applying them.
    Returns None if any SAN move is illegal.
    """
    board = chess.Board()

    try:
        for san in san_moves:
            board.push_san(san)
    except ValueError as e:
        print(f"Invalid SAN move '{san}': {e}")
        return None

    return board.epd()


def build_opening_epd_map(opening_db: dict[str, Any]) -> dict[str, str]:
    epd_map = {}

    for opening_name, variants in opening_db.items():
        if not isinstance(variants, list):
            continue

        for variant in variants:
            moves_str = variant.get(LichessOpeningsSchema.EntryStruct.MOVES, "")
            if not moves_str:
                continue

            san_moves = moves_str.split()
            epd = get_epd_after_moves(san_moves)

            if epd is None:
                # Skip invalid SAN sequences
                continue

            # If multiple variants reach same EPD, last one wins,
            # hence we are assuming that Lichess a-e.tsv are taking
            # care of this.
            epd_map[epd] = opening_name

    return epd_map


def main():
    try:
        check_cwd()

        lichess_openings = load_lichess_openings()
        epd_map = build_opening_epd_map(lichess_openings)

        write_opening_epd_map(epd_map)
        print(f"Wrote {opening_epd_map_path()}")

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) # pylint: disable=raise-missing-from


if __name__ == "__main__":
    main()
