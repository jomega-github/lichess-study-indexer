"""
Read and write serialized file formats.

This module provides low-level helpers for reading and writing
JSON, NDJSON, and text files.

Responsibilities:
- Read JSON files.
- Write JSON files.
- Read NDJSON files.
- Write NDJSON files.
- Read text files.
- Write text files.

Non-responsibilities:
- Path construction.
- Fallback logic.
- Validation.
- Project-specific business logic.
"""

from pathlib import Path
import json
from typing import Any


def reject_duplicate_json_keys(pairs: list[tuple[str, Any]]) -> dict:
    result = {}

    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: '{key}'")
        result[key] = value

    return result


def read_json(path: Path) -> Any:
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(
                f,
                object_pairs_hook=reject_duplicate_json_keys,
            )
    except json.JSONDecodeError as e:
        raise RuntimeError(
            f"Malformed JSON in workspace file: {path}\n"
            f"Line {e.lineno}, column {e.colno}\n"
            "Fix the file and rerun the appropriate validator."
        ) from e
    except ValueError as e:
        raise RuntimeError(
            f"Invalid JSON in workspace file: {path}\n"
            f"{e}"
        ) from e


def write_json(path: Path, data: Any) -> None:
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


def read_ndjson(path: Path) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    return items


def write_ndjson(path: Path, data: Any) -> None:
    with path.open("w", encoding="utf-8") as f:
        for obj in data:
            f.write(json.dumps(obj, separators=(",", ":")) + "\n")


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    with open(path, "w", encoding="utf-8") as outfile:
        outfile.write(text)
