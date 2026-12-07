#!/usr/bin/env python3

"""
Convert the Lichess openings TSV file into JSON.

The generated file groups openings by ECO code and opening
name, normalizes SAN move sequences, and stores the results
in the format defined by LichessOpeningsSchema.
"""

import re

from lichess_study_indexer.infrastructure.workspace import (
    check_cwd,
)

from lichess_study_indexer.infrastructure.repositories import (
    lichess_openings_tsv_path,
    write_lichess_openings,
)

from lichess_study_indexer.config.schema_lichess_openings import (
    LichessOpeningsSchema,
)


MOVE_NUMBER_RE = re.compile(r"\b\d+\.")


def normalize_san_moves(text: str) -> str:
    # Remove move numbers like "1.", "2.", "15."
    text = MOVE_NUMBER_RE.sub("", text)

    # Remove ellipses
    text = text.replace("...", "").replace("..", "")

    # Remove check/mate symbols
    text = text.replace("+", "").replace("#", "")

    # Remove punctuation
    text = text.replace(",", "").replace(";", "").replace(":", "")

    # Collapse whitespace
    text = " ".join(text.split())

    return text.strip()


def convert_tsv_to_json():
    db = {}

    tsv_path = lichess_openings_tsv_path()

    with tsv_path.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            parts = line.split("\t")
            if len(parts) < 3:
                continue

            eco = parts[0].strip()
            name = parts[1].strip()
            moves_raw = parts[2].strip()

            moves = normalize_san_moves(moves_raw)

            key = f"{eco} {name}"

            entry = {
                LichessOpeningsSchema.EntryStruct.ECO: eco,
                LichessOpeningsSchema.EntryStruct.NAME: name,
                LichessOpeningsSchema.EntryStruct.MOVES: moves
            }

            if key not in db:
                db[key] = []
            db[key].append(entry)

    write_lichess_openings(db)

    print(f"Wrote {sum(len(v) for v in db.values())} opening lines.")
    print(f"Unique opening names: {len(db)}")


def main():
    try:
        check_cwd()
        convert_tsv_to_json()
    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) # pylint: disable=raise-missing-from


if __name__ == "__main__":
    main()
