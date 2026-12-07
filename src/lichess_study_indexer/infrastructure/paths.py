"""
Authoritative file and directory names for the References Project.

This module defines the directory names, file names, package paths,
fallback paths, and template paths used throughout the project. It is
the single source of truth for the project's filesystem layout.

Semantics:
- Directory name constants define the structure of a user workspace.
- Filename constants define the canonical names of project files.
- Package path constants identify files distributed with the package.
- Template path constants identify files used to initialize a workspace.
- This module contains metadata only and does not perform filesystem
  operations.

Responsibilities:
- Define workspace directory names.
- Define project file names.
- Define package default paths.
- Define template file paths.

Non-responsibilities:
- Reading files.
- Writing files.
- Creating directories.
- Creating files.
- Validation.
- Fallback logic.
- Repository logic.

Only repositories.py should access this module directly. Other modules
should use repository functions rather than referring to file or
directory constants.
"""

from pathlib import Path

# Directory containing this file (infrastructure/)
INFRASTRUCTURE_DIR = Path(__file__).resolve().parent
CONFIG_DIR = INFRASTRUCTURE_DIR.parent / "config"

# Directory containing config_templates/
TEMPLATE_DIR = CONFIG_DIR.parent / "config_templates"

# User workspace directories
USER_CONFIG_DIRNAME = "config"
USER_INPUT_DIRNAME = "input"
USER_IR_DIRNAME = "ir"
USER_LOGS_DIRNAME = "logs"
USER_METRICS_DIRNAME = "metrics"
USER_OUTPUT_DIRNAME = "output"
USER_DOWNLOADS_DIRNAME = "downloads"

# Filenames
AUTH_FILENAME = "auth.json"
INDENTATION_FILENAME = "indentation.json"
DEAD_STUDIES_FILENAME = "dead_studies.json"
ODDS_GAME_FENS_FILENAME = "odds_game_fens.json"
CONCEPTS_FILENAME = "concepts.json"
PLAYER_IDENTITY_FILENAME = "player_identity.json"
OWNED_STUDIES_LIST_FILENAME = "owned_studies_list.ndjson"
OWNED_PUBLIC_STUDIES_LIST_FILENAME = "owned_public_studies_list.ndjson"
OWNED_STUDIES_PGN_FILENAME = "owned_studies.pgn"
STUDIES_LIST_FILENAME = "studies_list.json"
COLLECTIONS_FILENAME = "collections.json"
ALL_STUDIES_PGN_FILENAME = "all_studies.pgn"
STUDY_INFO_BABY_FILENAME = "study_info_baby.json"
GLOSSARY_FILENAME = "glossary.md"
PGN_BLOCKS_FILENAME = "pgn_blocks.json"
STUDY_INFO_FILENAME = "study_info.json"
STUDY_CLASSIFICATION_FILENAME = "study_classification.json"
STUDY_INFO_CONCEPTS_FILENAME = "study_info_concepts.json"
CONCEPT_STATS_FILENAME = "concept_stats.json"
TOC_FILENAME = "toc.md"
CONCEPT_INDEX_FILENAME = "concept_index.md"
STUDY_METRICS_FILENAME = "study_metrics.md"
CONCEPT_METRICS_FILENAME = "concept_metrics.md"
LICHESS_OPENINGS_TSV = "lichess_openings.tsv"
LICHESS_OPENINGS_FILENAME = "lichess_openings.json"
OPENING_EPD_MAP_FILENAME = "opening_epd_map.json"
PLAYER_INDEX_FILENAME = "player_index.md"
OPENING_INDEX_FILENAME = "opening_index.md"

# Package default paths
INDENTATION_PATH = CONFIG_DIR / INDENTATION_FILENAME
DEAD_STUDIES_PATH =  CONFIG_DIR / DEAD_STUDIES_FILENAME
ODDS_GAME_FENS_PATH = CONFIG_DIR / ODDS_GAME_FENS_FILENAME
CONCEPTS_PATH = CONFIG_DIR / CONCEPTS_FILENAME
PLAYER_IDENTITY_PATH = CONFIG_DIR / PLAYER_IDENTITY_FILENAME
STUDY_CLASSIFICATION_PATH = CONFIG_DIR / STUDY_CLASSIFICATION_FILENAME

# There is no fallback path for:
#   AUTH_FILENAME
#   OWNED_STUDIES_LIST_FILENAME
#   OWNED_PUBLIC_STUDIES_LIST_FILENAME
#   OWNED_STUDIES_PGN_FILENAME
#   STUDIES_LIST_FILENAME
#   COLLECTIONS_FILENAME
#   STUDY_INFO_BABY_FILENAME
#   GLOSSARY_FILENAME

# Template paths
INDENTATION_TEMPLATE_PATH = TEMPLATE_DIR / "indentation.template.json"
DEAD_STUDIES_TEMPLATE_PATH = TEMPLATE_DIR / "dead_studies.template.json"
AUTH_TEMPLATE_PATH = TEMPLATE_DIR / "auth.template.json"
CONCEPTS_TEMPLATE_PATH = TEMPLATE_DIR / "concepts.template.json"
PLAYER_IDENTITY_TEMPLATE_PATH = TEMPLATE_DIR / "player_identity.json"
