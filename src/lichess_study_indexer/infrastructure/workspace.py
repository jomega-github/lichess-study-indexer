"""
Workspace discovery and initialization.

This module provides functions for locating, validating, and
initializing a user workspace. A workspace is a directory tree
containing the configuration, input, intermediate, output, metrics,
downloads, and log directories used by the References Project.

Semantics:
- A workspace is identified by the presence of a config directory.
- Users must run project scripts from a workspace outside the package
  installation tree and outside the GitHub source tree.
- Workspace initialization creates the standard directory structure and
  any required starter files.
- Workspace management is separate from repositories, serialization,
  and validation.

Responsibilities:
- Discover a user workspace.
- Prevent execution from the package or source tree.
- Create workspace directories.
- Initialize required workspace files.

Non-responsibilities:
- Reading project data files.
- Writing project data files.
- Validation.
- Repository logic.
- Business logic.
"""

from pathlib import Path
import shutil

from lichess_study_indexer.infrastructure.paths import (
    USER_CONFIG_DIRNAME,
    USER_INPUT_DIRNAME,
    USER_IR_DIRNAME,
    USER_LOGS_DIRNAME,
    USER_METRICS_DIRNAME,
    USER_OUTPUT_DIRNAME,
    USER_DOWNLOADS_DIRNAME,
    AUTH_FILENAME,
    AUTH_TEMPLATE_PATH,
)

# To keep the user from running the scripts inside the GitHub or Python install
# trees, we define the following variable, PROJECT_ROOT.
# Note that __file__ is the full path to workspace.py.
#
# In the GitHub tree we have __file__ equal to
# .../GitHub/lichess-study-indexer/src/lichess_study_indexer/infrastructure/workspace.py
# PROJECT_ROOT = .../GitHub/lichess-study-indexer/
#
# In the install tree we have __file__ equal to
# ..../Lib/site-packages/lichess_study_indexer/infrastructure/workspace.py
# PROJECT_ROOT = .../Lib
PROJECT_ROOT = Path(__file__).resolve().parents[3]      # lichess-study-indexer


def discover_working_directory(start: Path) -> Path:
    current = start.resolve()

    for parent in [current] + list(current.parents):
        config_dir = parent / "config"
        if config_dir.exists():
            # Valid user workspace
            return parent

    # No valid workspace found
    return start


def check_cwd() -> None:
    cwd = Path.cwd().resolve()
    if cwd == PROJECT_ROOT or PROJECT_ROOT in cwd.parents:
        raise RuntimeError(
            f"You cannot run any Lichess Study Indexer program\n"
            f"from inside the {PROJECT_ROOT} tree.\n"
            f"Create a user workspace outside this tree."
            )


def create_workspace_dirs() -> None:
    working_dir = Path.cwd()
    try:
        print(f"Working directory is {working_dir}")
        (working_dir / USER_CONFIG_DIRNAME).mkdir(exist_ok=True)
        (working_dir / USER_INPUT_DIRNAME).mkdir(exist_ok=True)
        (working_dir / USER_IR_DIRNAME).mkdir(exist_ok=True)
        (working_dir / USER_DOWNLOADS_DIRNAME).mkdir(exist_ok=True)
        (working_dir / USER_METRICS_DIRNAME).mkdir(exist_ok=True)
        (working_dir / USER_OUTPUT_DIRNAME).mkdir(exist_ok=True)
        (working_dir / USER_LOGS_DIRNAME).mkdir(exist_ok=True)
        print("Workspace directories created.")
    except OSError as exc:
        print(f"ERROR: Could not create directory: {exc}")
        raise SystemExit(1) from exc


def initialize_auth_file() -> None:
    """
    Copy AUTH_TEMPLATE_PATH to the working directory's
    config directory unless AUTH_FILENAME already exists there.
    """
    working_dir = Path.cwd()
    config_dir = working_dir / USER_CONFIG_DIRNAME
    destination_path = config_dir / AUTH_FILENAME

    if destination_path.exists():
        return

    shutil.copy2(AUTH_TEMPLATE_PATH, destination_path)

    print(
        "Please obtain a Lichess API token and edit the file\n"
        f"{destination_path}.\n"
        "Login to Lichess.\n"
        "Under your account name, Preferences, API access tokens,\n"
        "\"generate a personal access token\" link.\n"
        "https://lichess.org/account/oauth/token\n"
        "Click the blue + sign - upper right.\n"
        "Create a Token description.\n"
        "Click the Read private studies and broadcasts.\n"
        "I recommend checking only that.\n"
        "Click Create.\n"
        "Record the token somewhere private.\n"
    )
