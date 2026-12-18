"""
Load and save project files.

This module provides repository functions for reading and writing
files used by the References Project. Callers should use these
functions instead of directly constructing file paths or invoking
serialization helpers.

Responsibilities:
- Own storage.
- Hide file locations.
- Handle fallback logic where required.

Non-responsibilities:
- This module does not perform validation.
- Should not expose validated project data.
Exposing project data is either in domain utilities or schemas.
Domain utilities own operations on concepts that span multiple schemas.
Schema-specific helper functions exist only when they truly depend on
one schema's exact structure.
"""

import json
from pathlib import Path
from typing import Any

from lichess_study_indexer.infrastructure.serialization import (
    read_json,
    write_json,
    read_ndjson,
    write_ndjson,
    read_text,
)

from lichess_study_indexer.infrastructure.paths import (
    USER_CONFIG_DIRNAME,
    USER_INPUT_DIRNAME,
    USER_IR_DIRNAME,
    USER_LOGS_DIRNAME,
    USER_METRICS_DIRNAME,
    USER_OUTPUT_DIRNAME,
    USER_DOWNLOADS_DIRNAME,
    USER_RUNS_DIRNAME,
    AUTH_FILENAME,
    INDENTATION_FILENAME,
    INDENTATION_PATH,
    DEAD_STUDIES_FILENAME,
    DEAD_STUDIES_PATH,
    ODDS_GAME_FENS_FILENAME,
    ODDS_GAME_FENS_PATH,
    CONCEPTS_FILENAME,
    CONCEPTS_PATH,
    PLAYER_IDENTITY_FILENAME,
    PLAYER_IDENTITY_PATH,
    OWNED_STUDIES_LIST_FILENAME,
    OWNED_PUBLIC_STUDIES_LIST_FILENAME,
    OWNED_STUDIES_PGN_FILENAME,
    STUDIES_LIST_FILENAME,
    STUDIES_LIST_FILTERED_FILENAME,
    COLLECTIONS_FILENAME,
    ALL_STUDIES_PGN_FILENAME,
    STUDY_INFO_BABY_FILENAME,
    GLOSSARY_FILENAME,
    PGN_BLOCKS_FILENAME,
    STUDY_INFO_FILENAME,
    STUDY_CLASSIFICATION_FILENAME,
    STUDY_CLASSIFICATION_PATH,
    STUDY_INFO_CONCEPTS_FILENAME,
    CONCEPT_STATS_FILENAME,
    TOC_FILENAME,
    CONCEPT_INDEX_FILENAME,
    STUDY_METRICS_FILENAME,
    CONCEPT_METRICS_FILENAME,
    LICHESS_OPENINGS_TSV,
    LICHESS_OPENINGS_FILENAME,
    OPENING_EPD_MAP_FILENAME,
    PLAYER_INDEX_FILENAME,
    OPENING_INDEX_FILENAME,
    RUNS_FILENAME,
    RUNS_PATH,
)


# ---------------------------------------------------------------------------
# Local helper functions
# ---------------------------------------------------------------------------


def load_json(path: Path) -> Any:
    if not path.exists():
        raise FileNotFoundError(
            f"Required package file missing: {path}\n"
            "This is a packaging error. Reinstall lichess-study-indexer."
        )
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        raise RuntimeError(
            f"Malformed JSON in {path}\n"
            f"Line {e.lineno}, column {e.colno}\n"
            "Run the appropriate validator after you fix this file."
        ) from e


def config_path(dirname: str) -> Path:
    working_dir = discover_working_directory(Path.cwd())
    return working_dir / USER_CONFIG_DIRNAME / dirname


def input_path(dirname: str) -> Path:
    working_dir = discover_working_directory(Path.cwd())
    return working_dir / USER_INPUT_DIRNAME / dirname


def ir_path(dirname: str) -> Path:
    working_dir = discover_working_directory(Path.cwd())
    return working_dir / USER_IR_DIRNAME / dirname


def logs_path(dirname: str) -> Path:
    working_dir = discover_working_directory(Path.cwd())
    return working_dir / USER_LOGS_DIRNAME / dirname


def metrics_path(dirname: str) -> Path:
    working_dir = discover_working_directory(Path.cwd())
    return working_dir / USER_METRICS_DIRNAME / dirname


def output_path(dirname: str) -> Path:
    working_dir = discover_working_directory(Path.cwd())
    return working_dir / USER_OUTPUT_DIRNAME / dirname


def downloads_path(dirname: str) -> Path:
    working_dir = discover_working_directory(Path.cwd())
    return working_dir / USER_DOWNLOADS_DIRNAME / dirname


# ---------------------------------------------------------------------------
# Functions that return user dir paths
# ---------------------------------------------------------------------------


def output_dir_path() -> Path:
    return output_path("")


def downloads_dir_path() -> Path:
    return downloads_path("")


# -----------------------------------------------------------------------
# Discover the working directory
# -----------------------------------------------------------------------


def discover_working_directory(start: Path) -> Path:
    current = start.resolve()

    for parent in [current] + list(current.parents):
        config_dir = parent / "config"
        if config_dir.exists():
            # Valid user workspace
            return parent

    # No valid workspace found
    return start


# -----------------------------------------------------------------------
# Paths with fallbacks to the References Project versions
# -----------------------------------------------------------------------


def indentation_path() -> Path:
    user_path = config_path(INDENTATION_FILENAME)
    if user_path.exists():
        return user_path
    return INDENTATION_PATH


def dead_studies_path() -> Path:
    user_path = config_path(DEAD_STUDIES_FILENAME)
    if user_path.exists():
        return user_path
    return DEAD_STUDIES_PATH


def odds_game_fens_path() -> Path:
    user_path = config_path(ODDS_GAME_FENS_FILENAME)
    if user_path.exists():
        return user_path
    return ODDS_GAME_FENS_PATH


def concepts_path() -> Path:
    user_path = config_path(CONCEPTS_FILENAME)
    if user_path.exists():
        return user_path
    return CONCEPTS_PATH


def player_identity_path() -> Path:
    user_path = config_path(PLAYER_IDENTITY_FILENAME)
    if user_path.exists():
        return user_path
    return PLAYER_IDENTITY_PATH


def study_classification_path() -> Path:
    user_path = config_path(STUDY_CLASSIFICATION_FILENAME)
    if user_path.exists():
        return user_path
    return STUDY_CLASSIFICATION_PATH


def runs_path() -> Path:
    user_path = config_path(RUNS_FILENAME)
    if user_path.exists():
        return user_path
    return RUNS_PATH


# -----------------------------------------------------------------------
# Paths with no fallbacks to the GitHub versions
# -----------------------------------------------------------------------


def auth_path() -> Path:
    return config_path(AUTH_FILENAME)


def run_path(run_name: str) -> Path:
    working_dir = discover_working_directory(Path.cwd())
    return working_dir / USER_RUNS_DIRNAME / run_name


def studies_list_path() -> Path:
    return ir_path(STUDIES_LIST_FILENAME)


def studies_list_filtered_path(run_name: str) -> Path:
    return run_path(run_name) / STUDIES_LIST_FILTERED_FILENAME


def collections_path() -> Path:
    return config_path(COLLECTIONS_FILENAME)


def glossary_path() -> Path:
    return output_path(GLOSSARY_FILENAME)


def toc_path(run_name: str) -> Path:
    return run_path(run_name) / USER_OUTPUT_DIRNAME / TOC_FILENAME


def concept_index_path(run_name: str) -> Path:
    return run_path(run_name) / USER_OUTPUT_DIRNAME / CONCEPT_INDEX_FILENAME


def concept_metrics_path(run_name: str) -> Path:
    return run_path(run_name) / USER_METRICS_DIRNAME / CONCEPT_METRICS_FILENAME


def study_metrics_path() -> Path:
    return metrics_path(STUDY_METRICS_FILENAME)


def lichess_openings_tsv_path() -> Path:
    return input_path(LICHESS_OPENINGS_TSV)


def owned_studies_list_path() -> Path:
    return input_path(OWNED_STUDIES_LIST_FILENAME)


def owned_public_studies_list_path() -> Path:
    return input_path(OWNED_PUBLIC_STUDIES_LIST_FILENAME)


def owned_studies_pgn_path() -> Path:
    return input_path(OWNED_STUDIES_PGN_FILENAME)


def player_index_path(run_name: str) -> Path:
    return run_path(run_name) / USER_OUTPUT_DIRNAME / PLAYER_INDEX_FILENAME


def all_studies_pgn_path() -> Path:
    return input_path(ALL_STUDIES_PGN_FILENAME)


def opening_index_path(run_name: str) -> Path:
    return run_path(run_name) / USER_OUTPUT_DIRNAME / OPENING_INDEX_FILENAME


def study_info_baby_path() -> Path:
    return ir_path(STUDY_INFO_BABY_FILENAME)


def study_info_path() -> Path:
    return ir_path(STUDY_INFO_FILENAME)


def study_info_concepts_path() -> Path:
    return ir_path(STUDY_INFO_CONCEPTS_FILENAME)


def pgn_blocks_path() -> Path:
    return ir_path(PGN_BLOCKS_FILENAME)


def concept_stats_path() -> Path:
    return ir_path(CONCEPT_STATS_FILENAME)


def lichess_openings_path() -> Path:
    return ir_path(LICHESS_OPENINGS_FILENAME)


def opening_epd_map_path() -> Path:
    return ir_path(OPENING_EPD_MAP_FILENAME)


# ---------------------------------------------------------------------------
# Load helpers
# The versions with a path argument come from scripts that have arguments
# to override default paths.
# Paths that have fallbacks use load_json(), which checks for existence,
# and those that do not have fallbacks use read_json() or read_ndjson.
# ---------------------------------------------------------------------------


def load_runs() -> Any:
    return load_json(runs_path())


def load_indentation() -> Any:
    return load_json(indentation_path())


def load_indentation_path(path: Path) -> Any:
    if path.exists():
        return read_json(path)
    indentation_file = indentation_path()
    print(f"{path} not found.\n"
          f"Using {indentation_file}.")
    return read_json(indentation_file)


def load_dead_studies() -> Any:
    return load_json(dead_studies_path())


def load_odds_game_fens() -> Any:
    return load_json(odds_game_fens_path())


def load_concepts() -> Any:
    return load_json(concepts_path())


def load_concepts_path(path: Path) -> Any:
    if path.exists():
        return read_json(path)
    concepts_file = concepts_path()
    print(f"{path} not found.\n"
          f"Using {concepts_file}.")
    return read_json(concepts_file)


def load_player_identity() -> Any:
    return load_json(player_identity_path())


def load_study_classification() -> Any:
    return load_json(study_classification_path())


def load_auth() -> Any:
    return read_json(auth_path())


def load_studies_list() -> Any:
    return read_json(studies_list_path())


def load_studies_list_filtered(run_name) -> Any:
    return read_json(studies_list_filtered_path(run_name))


def load_collections() -> Any:
    return read_json(collections_path())


def load_collections_path(path: Path) -> Any:
    if path.exists():
        return read_json(path)
    raise FileNotFoundError(
        f"{path} not found."
    )


def load_study_info_baby() -> Any:
    return read_json(study_info_baby_path())


def load_study_info() -> Any:
    return read_json(study_info_path())


def load_study_info_concepts() -> Any:
    return read_json(study_info_concepts_path())


def load_study_info_concepts_path(path: Path) -> Any:
    return read_json(path)


def load_pgn_blocks() -> Any:
    return read_json(pgn_blocks_path())


def load_concept_stats() -> Any:
    return read_json(concept_stats_path())


def load_lichess_openings() -> Any:
    return read_json(lichess_openings_path())


def load_opening_epd_map() -> Any:
    return read_json(opening_epd_map_path())


def load_owned_studies_list() -> Any:
    return read_ndjson(owned_studies_list_path())


def load_owned_public_studies_list() -> Any:
    return read_ndjson(owned_public_studies_list_path())


# ---------------------------------------------------------------------------
# Text loaders
# ---------------------------------------------------------------------------


def load_owned_studies_pgn() -> str:
    return read_text(owned_studies_pgn_path())


def load_all_studies_pgn() -> str:
    return read_text(all_studies_pgn_path())


# ---------------------------------------------------------------------------
# Write functions
# ---------------------------------------------------------------------------


def write_auth(data: Any) -> None:
    write_json(auth_path(), data)


def write_owned_studies_list(owned_studies_list: Any) -> None:
    write_ndjson(owned_studies_list_path(), owned_studies_list)


def write_owned_public_studies_list(owned_public_studies_list: Any) -> None:
    write_ndjson(owned_public_studies_list_path(), owned_public_studies_list)


def write_study_info(data: Any) -> None:
    write_json(study_info_path(), data)


def write_study_info_concepts(data: Any) -> None:
    write_json(study_info_concepts_path(), data)


def write_lichess_openings(data: Any) -> None:
    write_json(lichess_openings_path(), data)


def write_opening_epd_map(data: Any) -> None:
    write_json(opening_epd_map_path(), data)


def write_collections(data: Any) -> None:
    write_json(collections_path(), data)


def write_studies_list(data: Any) -> None:
    write_json(studies_list_path(), data)


def write_studies_list_filtered(data: Any, run_name: str) -> None:
    write_json(studies_list_filtered_path(run_name), data)


def write_study_info_baby(data: Any) -> None:
    write_json(study_info_baby_path(), data)
