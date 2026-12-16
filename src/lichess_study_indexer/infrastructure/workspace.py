"""
Workspace initialization.

This module provides functions for validating the current execution
location, creating the standard workspace directory structure, and
initializing required workspace files.

A workspace is a directory tree containing the configuration, input,
intermediate, output, metrics, downloads, and log directories used by
the References Project.

Semantics:
- Users must run project scripts from a workspace outside the package
  installation tree and outside the GitHub source tree.
- Workspace initialization creates the standard directory structure and
  any required starter files.
- Workspace discovery and repository path resolution are handled by
  repositories.py.
- Workspace management is separate from repositories, serialization,
  and validation.

Responsibilities:
- Prevent execution from the package or source tree.
- Create workspace directories.
- Initialize required workspace files.

Non-responsibilities:
- Discovering a workspace.
- Reading project data files.
- Writing project data files, except for initializing required
  workspace files.
- Validation.
- Repository logic.
- Business logic.
"""

from pathlib import Path

from lichess_study_indexer.infrastructure.repositories import (
    auth_path,
    write_auth,
    run_path,
    load_runs,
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
)

from lichess_study_indexer.config.schema_runs import (
    get_runs_name_list,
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
        (working_dir / USER_LOGS_DIRNAME).mkdir(exist_ok=True)
        (working_dir / USER_METRICS_DIRNAME).mkdir(exist_ok=True)
        (working_dir / USER_OUTPUT_DIRNAME).mkdir(exist_ok=True)
        (working_dir / USER_RUNS_DIRNAME).mkdir(exist_ok=True)
        print("Workspace directories created.")
    except OSError as exc:
        print(f"ERROR: Could not create directory: {exc}")
        raise SystemExit(1) from exc


def create_runs_dirs() -> None:
    root = load_runs()
    runs_names = get_runs_name_list(root)
    for run_name in runs_names:
        try:
            run_path_filename = run_path(run_name)
            print(f"Creating run directory {run_path}")
            run_path_filename.mkdir(exist_ok=True)

            output_path = run_path_filename / USER_OUTPUT_DIRNAME
            print(f"Creating output directory {output_path}")
            output_path.mkdir(exist_ok=True)

            metrics_path = run_path_filename / USER_METRICS_DIRNAME
            print(f"Creating metrics directory {metrics_path}")
            metrics_path.mkdir(exist_ok=True)

        except OSError as exc:
            print(f"ERROR: Could not create directory: {exc}")
            raise SystemExit(1) from exc


def initialize_auth_file() -> None:
    """
    Create auth.json in the workspace config directory if it does not
    already exist.
    """
    if auth_path().exists():
        return

    auth_data = {
        "auth": {
            "username": "YOUR_LICHESS_USERNAME",
            "api_token": "YOUR_LICHESS_API_TOKEN",
        }
    }

    write_auth(auth_data)

    print(
        "Please obtain a Lichess API token and edit the file\n"
        f"{auth_path()}.\n"
        "Login to Lichess.\n"
        "Under your account name, Preferences, API access tokens,\n"
        "\"generate a personal access token\" link.\n"
        "https://lichess.org/account/oauth/token\n"
        "Click the blue + sign - upper right.\n"
        "Create a Token description.\n"
        "Click Read private studies and broadcasts.\n"
        "I recommend checking only that.\n"
        "Click Create.\n"
        "Record the token somewhere private.\n"
    )
    raise SystemExit(
        "Created config/auth.json. "
        "Edit the file and rerun initialize_workspace."
    )
