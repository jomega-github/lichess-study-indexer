#!/usr/bin/env python3

"""
Validate indentation.json.

Reads:
    - indentation.json

This module validates the indentation configuration used by
TOC generation, glossary generation, concept index generation,
and other output formatting tasks. Validation includes schema
structure, indentation character constraints, indentation
settings, and indentation level consistency.

Validation failures are fatal.
"""

from pathlib import Path
from typing import Any

from lichess_study_indexer.infrastructure.workspace import (
    check_cwd,
)

from lichess_study_indexer.infrastructure.repositories import (
    indentation_path,
    load_indentation,
)

from lichess_study_indexer.infrastructure.constants import (
    ASCII_MAX,
)

from lichess_study_indexer.config.schema_indentation import (
    IndentationSchema,
)

from lichess_study_indexer.config.validation import (
    validate_type,
    validate_top_level_key,
    validate_keys,
)


def validate_structure(root: Any, path: Path) -> dict[str, Any]:
    validate_type(root, dict, "root object", path)

    indentation = validate_top_level_key(
        root,
        IndentationSchema.TopLevel.KEY,
        IndentationSchema.TopLevel.VALUE_TYPE,
        path,
    )

    validate_keys(
        indentation,
        IndentationSchema.Struct.REQUIRED_KEYS,
        IndentationSchema.Struct.OPTIONAL_KEYS,
        IndentationSchema.Struct.KEY_TYPES,
        "indentation",
        path,
    )

    return indentation


def validate_levels(levels: dict[str, Any], path: Path) -> None:
    required_keys = IndentationSchema.Levels.REQUIRED_KEYS

    validate_keys(
        levels,
        required_keys,
        IndentationSchema.Levels.OPTIONAL_KEYS,
        IndentationSchema.Levels.KEY_TYPES,
        "levels",
        path,
    )

    keys = sorted(required_keys, key=int)

    for key in keys:
        value = levels[key]
        if value < 0:
            raise ValueError(
                f"In {path}, \"{key}\"'s value is negative."
        )

    for prev_key, curr_key in zip(keys, keys[1:]):
        prev = levels[prev_key]
        curr = levels[curr_key]
        if curr < prev:
            raise ValueError(
                f"In {path}, level '{curr_key}' value {curr} must be >= "
                f"level '{prev_key}' value {prev}."
            )


def validate_invariants(indentation: dict[str, Any], path: Path) -> None:
    indent_char = indentation[IndentationSchema.Struct.INDENT_CHAR]
    if (
            len(indent_char) != 1
            or not indent_char.isprintable()
            or ord(indent_char) > ASCII_MAX
    ):

        raise ValueError(f"In {path}, indent_char must be a single ASCII character.")

    indent_space_after = indentation[IndentationSchema.Struct.INDENT_SPACE_AFTER]
    if indent_space_after < 0:
        raise ValueError(f"In {path}, indent_space_after must be non-negative.")

    validate_levels(indentation[IndentationSchema.Struct.LEVELS], path)


def main() -> None:
    try:
        check_cwd()

        path = indentation_path()
        root = load_indentation()

        indentation = validate_structure(root, path)

        validate_invariants(indentation, path)

        print(f"{path} validation passed.")

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) # pylint: disable=raise-missing-from


if __name__ == "__main__":
    main()
