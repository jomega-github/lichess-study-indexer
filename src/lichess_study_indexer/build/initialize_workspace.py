#!/usr/bin/env python3

from lichess_study_indexer.config.workspace import (
    check_cwd,
    create_workspace_dirs,
    initialize_auth_file,
)


def main() -> None:
    try:
        check_cwd()
        create_workspace_dirs()
        initialize_auth_file()

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1)

if __name__ == "__main__":
    main()
