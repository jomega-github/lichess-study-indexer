#!/usr/bin/env python3

"""
Validate odds_game_fens.json.

Reads:
    - odds_game_fens.json

This module validates the FEN positions used by the indexing
pipeline to identify odds games. Validation includes schema
structure and FEN invariants required by the odds-game
classification logic.

Validation failures are fatal.
"""

from pathlib import Path
from typing import Any

from lichess_study_indexer.infrastructure.workspace import (
    check_cwd,
)

from lichess_study_indexer.infrastructure.repositories import (
    odds_game_fens_path,
    load_odds_game_fens,
)

from lichess_study_indexer.infrastructure.constants import (
    FEN_RANK_COUNT,
    FEN_FIELD_COUNT,
    FEN_STARTING_FULLMOVE,
    FEN_STARTING_HALFMOVE,
    FEN_CASTLING_VALUES,
    FEN_STARTING_MOVE_COLOR_VALUE,
    FEN_NO_EN_PASSANT_VALUE,
    FEN_RANK_DELIMITER,
)

from lichess_study_indexer.config.schema_odds_game_fens import (
    OddsGameFensSchema
)


from lichess_study_indexer.config.validation import (
    validate_type,
    validate_top_level_key,
    validate_string_list,
)


def validate_structure(
        root: Any,
        path: Path,
) -> list[str]:
    validate_type(root, dict, "root object", path)

    odds_game_fens = validate_top_level_key(
        root,
        OddsGameFensSchema.TopLevel.KEY,
        OddsGameFensSchema.TopLevel.VALUE_TYPE,
        path,
    )

    validate_string_list(
        odds_game_fens,
        "FEN",
        path,
    )

    return odds_game_fens


def validate_fen_invariants(fen: str, path: Path) -> None:
    parts = fen.split()
    if len(parts) != FEN_FIELD_COUNT:
        raise ValueError(f"In {path}, invalid FEN field count: '{fen}'. "
                         f"Must be {FEN_FIELD_COUNT}.")

    board, active, castling, enpassant, halfmove, fullmove = parts

    ranks = board.split(FEN_RANK_DELIMITER)
    if len(ranks) != FEN_RANK_COUNT:
        raise ValueError(f"In {path}, FEN must have {FEN_RANK_COUNT} "
                         f"ranks: '{fen}'")

    if active != FEN_STARTING_MOVE_COLOR_VALUE:
        raise ValueError(
            f"In {path}, FEN must have white to move "
            f"('{FEN_STARTING_MOVE_COLOR_VALUE}'): '{fen}'"
        )

    for c in castling:
        if c not in FEN_CASTLING_VALUES:
            raise ValueError(f"In {path}, invalid castling rights in FEN: "
                             f"'{fen}'")

    if enpassant != FEN_NO_EN_PASSANT_VALUE:
        raise ValueError(
            f"In {path}, en passant square must be "
            f"'{FEN_NO_EN_PASSANT_VALUE}': '{fen}'"
        )

    if halfmove != FEN_STARTING_HALFMOVE or fullmove != FEN_STARTING_FULLMOVE:
        raise ValueError(
            f"In {path}, FEN must end with '{FEN_STARTING_HALFMOVE} "
            f"{FEN_STARTING_FULLMOVE}': '{fen}'"
        )


def validate_invariants(odds_list: list[str], path: Path) -> None:
    for fen in odds_list:
        validate_fen_invariants(fen, path)


def main() -> None:
    try:
        check_cwd()
        path = odds_game_fens_path()
        root = load_odds_game_fens()

        odds_list = validate_structure(root, path)
        validate_invariants(odds_list, path)

        print(f"{path} validation passed.")

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) # pylint: disable=raise-missing-from


if __name__ == "__main__":
    main()
