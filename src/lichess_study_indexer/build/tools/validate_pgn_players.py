#!/usr/bin/env python3
from __future__ import annotations
from enum import Enum

import argparse
import json
import re
from dataclasses import dataclass
from enum import Enum, auto
from pathlib import Path
from typing import Dict, Iterator, List, Optional


@dataclass(frozen=True)
class PlayerIdentityTable:
    canonical_full: Dict[str, str]
    variants: Dict[str, str]
    amateurs: List[str]
    ignore: List[str]


class ValidationStatus(Enum):
    OK = auto()
    IGNORE = auto()
    INCORRECT = auto()
    AMATEUR = auto()
    VARIANT = auto()
    DANGEROUS_UPGRADE = auto()


@dataclass(frozen=True)
class ValidationResult:
    status: ValidationStatus
    info: Optional[str] = None


@dataclass(frozen=True)
class PGNPlayers:
    white: Optional[str]
    black: Optional[str]
    chapter_url: Optional[str]


TAG_RE = re.compile(r'\[(White|Black)\s+"([^"]+)"\]')
URL_RE = re.compile(r'\[ChapterURL\s+"([^"]+)"\]')


def iter_pgn_blocks(path: Path) -> Iterator[List[str]]:
    block: List[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            if block:
                yield block
                block = []
        else:
            block.append(line)
    if block:
        yield block


def extract_players(block: List[str]) -> PGNPlayers:
    white: Optional[str] = None
    black: Optional[str] = None
    chapter_url: Optional[str] = None

    for line in block:
        m = TAG_RE.search(line)
        if m:
            tag, name = m.group(1), m.group(2)
            if tag == "White":
                white = name
            else:
                black = name
        u = URL_RE.search(line)
        if u:
            chapter_url = u.group(1)

    return PGNPlayers(white=white, black=black, chapter_url=chapter_url)


def load_identity_table(path: Path) -> PlayerIdentityTable:
    data = json.loads(path.read_text(encoding="utf-8"))

    # New: everything is now under "names"
    names = data["names"]

    return PlayerIdentityTable(
        canonical_full=names["canonical_full"],
        variants=names["variants"],
        amateurs=names["amateurs"],
        ignore=names["ignore"],
    )


def load_study_visibility(path: Path) -> Dict[str, str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    result: Dict[str, str] = {}
    for study in data.get("studies", []):
        sid = study.get("id")
        vis = study.get("visibility", "PUBLIC")
        if sid is not None:
            result[sid] = vis
    return result


def load_reported_chapters(path: Path) -> List[str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return list(data)


def save_reported_chapters(
    path: Path,
    existing: List[str],
    new_reported: List[str],
) -> None:
    merged = sorted(set(existing) | set(new_reported))
    path.write_text(json.dumps(merged, indent=2), encoding="utf-8")


def extract_study_id(url: str) -> Optional[str]:
    parts = url.rstrip("/").split("/")
    if len(parts) < 2:
        return None
    return parts[-2]


def extract_surname(raw: str) -> str:
    base = raw.split("(", 1)[0].strip()
    if "," in base:
        return base.split(",", 1)[0].strip()
    return base


def validate_name(name: str, table: PlayerIdentityTable) -> ValidationResult:
    canonical_full = table.canonical_full
    variants = table.variants
    amateurs = set(table.amateurs)
    ignore = set(table.ignore)

    if name in ignore:
        return ValidationResult(ValidationStatus.IGNORE)

    if name.isdigit():
        return ValidationResult(ValidationStatus.IGNORE)

    allowed = set(",. -'")
    for c in name:
        if not (c.isalpha() or c in allowed):
            return ValidationResult(ValidationStatus.IGNORE)

    if name in canonical_full:
        return ValidationResult(ValidationStatus.OK)

    if name in variants:
        return ValidationResult(ValidationStatus.VARIANT, variants[name])

    if name in amateurs:
        return ValidationResult(ValidationStatus.AMATEUR)

    if "," in name:
        surname = name.split(",", 1)[0].strip()
        if surname in amateurs:
            return ValidationResult(ValidationStatus.DANGEROUS_UPGRADE, surname)

    return ValidationResult(ValidationStatus.INCORRECT, "")


def should_skip_chapter_due_to_decision(
    chapter_url: str,
    reported_chapters: List[str],
) -> bool:
    return chapter_url in reported_chapters


def build_entries_for_name(
    name: str,
    color: str,
    chapter_url: str,
    result: ValidationResult,
    table: PlayerIdentityTable,
) -> List[Dict[str, str]]:
    entries: List[Dict[str, str]] = []
    canonical_full = table.canonical_full

    if result.status in (
            ValidationStatus.INCORRECT,
            ValidationStatus.DANGEROUS_UPGRADE,
            ValidationStatus.VARIANT,
    ):
        canonical = result.info or ""
        if canonical:
            surname = extract_surname(canonical)
        else:
            surname = extract_surname(name)

        entries.append(
            {
                "surname": surname,
                "chapter_url": chapter_url,
                "color": color,
                "name": name,
                "canonical": canonical,
                "status": result.status.name,
            }
        )
        return entries

    if result.status == ValidationStatus.AMATEUR:
        surname = extract_surname(name)
        matches: List[str] = []

        for key, canon in canonical_full.items():
            key_surname = extract_surname(key)
            if key_surname == surname:
                matches.append(key)

        if not matches:
            entries.append(
                {
                    "surname": surname,
                    "chapter_url": chapter_url,
                    "color": color,
                    "name": name,
                    "canonical": "",
                    "status": result.status.name,
                }
            )
        else:
            for key in matches:
                entries.append(
                    {
                        "surname": surname,
                        "chapter_url": chapter_url,
                        "color": color,
                        "name": name,
                        "canonical": key,
                        "status": result.status.name,
                    }
                )

    return entries


def validate_pgn_file(
    pgn_path: Path,
    identity_path: Path,
    study_info_path: Path,
    name_decision_path: Path,
    visibility_mode: str,
) -> None:
    table = load_identity_table(identity_path)
    visibility_by_id = load_study_visibility(study_info_path)
    reported_chapters = load_reported_chapters(name_decision_path)

    collected: List[Dict[str, str]] = []
    new_reported: List[str] = []

    for block in iter_pgn_blocks(pgn_path):
        players = extract_players(block)
        chapter_url = players.chapter_url
        if chapter_url is None:
            continue

        if should_skip_chapter_due_to_decision(chapter_url, reported_chapters):
            continue

        study_id = extract_study_id(chapter_url)
        if study_id is None:
            continue

        study_vis = visibility_by_id.get(study_id, "PUBLIC")

        if visibility_mode == "PUBLIC" and study_vis != "PUBLIC":
            continue
        if visibility_mode == "PRIVATE" and study_vis != "PRIVATE":
            continue

        chapter_had_output = False

        for color, name in [("White", players.white), ("Black", players.black)]:
            if name is None:
                continue

            result = validate_name(name, table)

            if result.status in (
                    ValidationStatus.INCORRECT,
                    ValidationStatus.DANGEROUS_UPGRADE,
                    ValidationStatus.AMATEUR,
                    ValidationStatus.VARIANT,
            ):
                entries = build_entries_for_name(
                    name=name,
                    color=color,
                    chapter_url=chapter_url,
                    result=result,
                    table=table,
                )
                if entries:
                    collected.extend(entries)
                    chapter_had_output = True

        if chapter_had_output and chapter_url not in new_reported:
            new_reported.append(chapter_url)

    if not collected:
        print("All PGN player tags are correct.")
    else:
        collected.sort(key=lambda entry: entry["surname"].lower())
        current_url: Optional[str] = None
        for entry in collected:
            url = entry["chapter_url"]
            if url != current_url:
                current_url = url
                print(current_url)
            print(
                f"{entry['color']} {entry['status']}: "
                f"{entry['name']} -> {entry['canonical']}"
            )

    if new_reported:
        save_reported_chapters(name_decision_path, reported_chapters, new_reported)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Validate PGN player tags against player_identity.json."
    )
    parser.add_argument(
        "--visibility",
        choices=["PUBLIC", "PRIVATE", "BOTH"],
        default="PUBLIC",
        help="Which studies to validate based on study_info_baby.json visibility.",
    )
    args = parser.parse_args()

    pgn_path = Path("jomega-all-studies.pgn")
    identity_path = Path("player_identity.json")
    study_info_path = Path("study_info_baby.json")
    name_decision_path = Path("name_decision_made_for_chapter.json")

    if not pgn_path.exists():
        raise FileNotFoundError(f"Missing PGN file: {pgn_path}")
    if not identity_path.exists():
        raise FileNotFoundError(f"Missing identity file: {identity_path}")
    if not study_info_path.exists():
        raise FileNotFoundError(f"Missing study info file: {study_info_path}")
    if not name_decision_path.exists():
        raise FileNotFoundError(f"Missing name decision file: {name_decision_path}")

    visibility_mode = args.visibility
    validate_pgn_file(
        pgn_path,
        identity_path,
        study_info_path,
        name_decision_path,
        visibility_mode,
    )


if __name__ == "__main__":
    main()
