"""
Load and save project files.

This module provides repository functions for reading and writing
files used by the References Project. Callers should use these
functions instead of directly constructing file paths or invoking
serialization helpers.

Responsibilities:
- Hide file locations.
- Handle fallback logic where required.
- Expose validated project data.

Non-responsibilities:
- This module does not perform validation.
"""

import json
from pathlib import Path
from typing import Any, Optional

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
)

from lichess_study_indexer.config.schema_dead_studies import (
    DeadStudiesSchema,
)

from lichess_study_indexer.config.schema_odds_game_fens import (
    OddsGameFensSchema,
)

from lichess_study_indexer.config.schema_study_records import (
    StudyRecordsSchema,
)

from lichess_study_indexer.config.schema_collections import (
    CollectionsSchema,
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


# ---------------------------------------------------------------------------
# Helper functions for scripts that use a --only argument
# ---------------------------------------------------------------------------

def create_only_suffix(collection_name: str) -> str:
    return (
        collection_name
        .replace(" ", "-")
        .replace(".", "")
        .replace(":", "")
    )


def create_only_output_path(
    path: Path,
    collection_name: Optional[str],
) -> Path:
    if collection_name is None:
        return path

    safe_name = create_only_suffix(collection_name)

    return path.with_name(
        f"{path.stem}-{safe_name}{path.suffix}"
    )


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
# Paths with fallbacks to the GitHub versions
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


# -----------------------------------------------------------------------
# Paths with no fallbacks to the GitHub versions
# -----------------------------------------------------------------------


def auth_path() -> Path:
    return config_path(AUTH_FILENAME)


def studies_list_path() -> Path:
    return ir_path(STUDIES_LIST_FILENAME)


def collections_path() -> Path:
    return config_path(COLLECTIONS_FILENAME)


def glossary_path() -> Path:
    return output_path(GLOSSARY_FILENAME)


def toc_path() -> Path:
    return output_path(TOC_FILENAME)


def concept_index_path(collection_name: Optional[str] = None) -> Path:
    return create_only_output_path(
        output_path(CONCEPT_INDEX_FILENAME),
        collection_name,
    )


def concept_metrics_path(collection_name: Optional[str] = None) -> Path:
    return create_only_output_path(
        output_path(CONCEPT_METRICS_FILENAME),
        collection_name,
    )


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


def player_index_path() -> Path:
    return output_path(PLAYER_INDEX_FILENAME)


def all_studies_pgn_path() -> Path:
    return input_path(ALL_STUDIES_PGN_FILENAME)


def opening_index_path() -> Path:
    return output_path(OPENING_INDEX_FILENAME)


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


def load_indentation() -> dict[str, Any]:
    return load_json(indentation_path())


def load_indentation_path(path: Path) -> dict[str, Any]:
    if path.exists():
        return read_json(path)
    indentation_file = indentation_path()
    print(f"{path} not found.\n"
          f"Using {indentation_file}.")
    return read_json(indentation_file)


def load_dead_studies() -> dict[str, Any]:
    return load_json(dead_studies_path())


def load_dead_studies_set() -> set[str]:
    root = load_dead_studies()
    return set(root[DeadStudiesSchema.TopLevel.KEY])


def load_odds_game_fens() -> dict[str, Any]:
    return load_json(odds_game_fens_path())


def load_odds_game_fens_list() -> list[str]:
    root = load_odds_game_fens()
    return root[OddsGameFensSchema.TopLevel.KEY]


def load_concepts() -> dict[str, Any]:
    return load_json(concepts_path())


def load_concepts_path(path: Path) -> dict[str, Any]:
    if path.exists():
        return read_json(path)
    concepts_file = concepts_path()
    print(f"{path} not found.\n"
          f"Using {concepts_file}.")
    return read_json(concepts_file)


def load_player_identity() -> dict[str, Any]:
    return load_json(player_identity_path())


def load_study_classification() -> dict[str, Any]:
    return load_json(study_classification_path())


def load_auth() -> dict[str, Any]:
    return read_json(auth_path())


def load_studies_list() -> dict[str, list[dict[str,Any]]]:
    return read_json(studies_list_path())


def load_collections() -> dict[str, Any]:
    return read_json(collections_path())


def load_collections_path(path: Path) -> dict[str, Any]:
    if path.exists():
        return read_json(path)
    raise FileNotFoundError(
        f"{path} not found."
    )


def load_study_info_baby() -> dict[str, Any]:
    return read_json(study_info_baby_path())


def load_study_info() -> dict[str, Any]:
    return read_json(study_info_path())


def load_study_info_concepts() -> dict[str, Any]:
    return read_json(study_info_concepts_path())


def load_study_info_concepts_path(path: Path) -> dict[str, Any]:
    return read_json(path)


def load_pgn_blocks() -> dict[str, Any]:
    return read_json(pgn_blocks_path())


def load_concept_stats() -> dict[str, Any]:
    return read_json(concept_stats_path())


def load_lichess_openings() -> dict[str, Any]:
    return read_json(lichess_openings_path())


def load_opening_epd_map() -> dict[str, str]:
    return read_json(opening_epd_map_path())


def load_owned_studies_list() -> list[dict[str, Any]]:
    return read_ndjson(owned_studies_list_path())


def load_owned_study_ids() -> list[str]:
    raw = load_owned_studies_list()
    return [obj[StudyRecordsSchema.Struct.ID] for obj in raw]


def load_collection_study_ids() -> list[str]:
    collections_data = load_collections()

    study_ids = []
    seen = set()

    for collection in collections_data[
        CollectionsSchema.TopLevel.COLLECTIONS
    ]:
        for study_id in collection[
            CollectionsSchema.CollectionStruct.STUDY_IDS
        ]:
            if study_id in seen:
                continue

            seen.add(study_id)
            study_ids.append(study_id)

    return study_ids


def load_owned_public_studies_list() -> list[dict[str, Any]]:
    return read_ndjson(owned_public_studies_list_path())


def load_owned_public_study_ids() -> list[str]:
    raw = load_owned_public_studies_list()
    return [obj[StudyRecordsSchema.Struct.ID] for obj in raw]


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


def write_auth(data: dict) -> None:
    write_json(auth_path(), data)


def write_owned_studies_list(owned_studies_list: list[dict[str, Any]]) -> None:
    write_ndjson(owned_studies_list_path(), owned_studies_list)


def write_owned_public_studies_list(
        owned_public_studies_list: list[dict[str, Any]]) -> None:
    write_ndjson(owned_public_studies_list_path(), owned_public_studies_list)


def write_study_info(data: dict[str, list[dict[str, Any]]]) -> None:
    write_json(study_info_path(), data)


def write_study_info_concepts(data: dict[str, list[dict[str, Any]]]) -> None:
    write_json(study_info_concepts_path(), data)


def write_lichess_openings(data: dict[str, list[dict[str, Any]]]) -> None:
    write_json(lichess_openings_path(), data)


def write_opening_epd_map(data: dict[str, str]) -> None:
    write_json(opening_epd_map_path(), data)


def write_collections(data: dict[str, Any]) -> None:
    write_json(collections_path(), data)


def write_studies_list(data: dict[str, list[dict[str,Any]]]) -> None:
    write_json(studies_list_path(), data)


def write_study_info_baby(data: list[dict[str, Any]]) -> None:
    write_json(study_info_baby_path(), data)
