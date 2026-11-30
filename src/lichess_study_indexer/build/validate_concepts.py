#!/usr/bin/env python3

"""
Validate concepts.json.

Reads:
    - concepts.json

This module enforces the ConceptsSchema contract and the
semantic rules governing concept definitions. It validates
schema structure, concept metadata, group relationships,
alias generation, alias uniqueness, and concept-to-concept
consistency requirements.

Validation failures are fatal.
"""

import re
from pathlib import Path
from typing import Any

from lichess_study_indexer.config.workspace import (
    check_cwd,
)

from lichess_study_indexer.config.repositories import (
    concepts_path,
    load_concepts,
)

from lichess_study_indexer.config.schema_concepts import (
    ConceptsSchema
)

from lichess_study_indexer.config.validation import (
    validate_type,
    validate_string,
    validate_string_list,
    validate_list_of_objects,
    validate_top_level_key,
)

def normalize_text(s: str) -> str:
    s = s.lower()
    s = s.replace("\u00a0", " ")   # non-breaking space
    s = s.replace("\u200b", "")    # zero-width space
    s = s.replace("\u200c", "")    # zero-width non-joiner
    s = s.replace("\u200d", "")    # zero-width joiner
    s = s.replace("vs.", "vs")
    s = s.replace("versus", "vs")
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def generate_alias_variants(alias: str) -> set[str]:
    variants: set[str] = set()
    base = normalize_text(alias)
    variants.add(base)

    if "vs" in base:
        variants.add(base.replace("vs", "vs."))
        variants.add(base.replace("vs", "versus"))

    if "versus" in base:
        variants.add(base.replace("versus", "vs"))
        variants.add(base.replace("versus", "vs."))

    variants.add(base.replace(".", ""))
    variants.add(base.replace(",", ""))
    variants.add(base.replace(":", ""))

    variants = {normalize_text(v) for v in variants}
    return variants


def validate_structure(
        root: Any,
        path: Path,
) -> list[dict[str, Any]]:
    validate_type(root, dict, "root object", path)

    concepts = validate_top_level_key(
        root,
        ConceptsSchema.TopLevel.KEY,
        ConceptsSchema.TopLevel.VALUE_TYPE,
        path,
    )

    validate_list_of_objects(
        concepts,
        ConceptsSchema.Struct.REQUIRED_KEYS,
        ConceptsSchema.Struct.OPTIONAL_KEYS,
        ConceptsSchema.Struct.KEY_TYPES,
        "concepts",
        path,
    )

    return concepts


def validate_key_contents(
        concepts: list[dict[str, Any]],
        path: Path,
) -> None:
    for concept in concepts:

        # Validate name.
        validate_string(
            concept[ConceptsSchema.Struct.NAME],
            f"key '{ConceptsSchema.Struct.NAME}' value "
            f"'{concept[ConceptsSchema.Struct.NAME]}'",
            path,
        )

        # Validate type.
        validate_string(
            concept[ConceptsSchema.Struct.TYPE],
            f"key '{ConceptsSchema.Struct.TYPE}' value "
            f"'{concept[ConceptsSchema.Struct.TYPE]}'",
            path,
        )

        # Type must be one of the allowed types.
        ctype = concept[ConceptsSchema.Struct.TYPE]
        if ctype not in ConceptsSchema.Types.ALLOWED:
            allowed = ", ".join(sorted(ConceptsSchema.Types.ALLOWED))
            raise ValueError(
                f"In {path}, concept key '{ConceptsSchema.Struct.TYPE}' must be "
                f"one of: {allowed}."
            )

        # Validate group.
        validate_string(
            concept[ConceptsSchema.Struct.GROUP],
            f"key '{ConceptsSchema.Struct.GROUP}' value "
            f"'{concept[ConceptsSchema.Struct.GROUP]}'",
            path,
        )

        # group value check is in validate_across_concepts()

        # Validate alias_hit_label.
        validate_string(
            concept[ConceptsSchema.Struct.ALIAS_HIT_LABEL],
            f"key '{ConceptsSchema.Struct.ALIAS_HIT_LABEL}' value "
            f"'{concept[ConceptsSchema.Struct.ALIAS_HIT_LABEL]}'",
            path,
        )

        # Validate definition.
        validate_string(
            concept[ConceptsSchema.Struct.DEFINITION],
            f"key '{ConceptsSchema.Struct.DEFINITION}' value "
            f"'{concept[ConceptsSchema.Struct.DEFINITION]}'",
            path,
        )

        # Validate aliases.
        validate_string_list(
            concept[ConceptsSchema.Struct.ALIASES],
            "alias",
            path,
        )


def validate_no_duplicate_concept_names(
        concept_names: list[str],
) -> list[str]:
    errors: list[str] = []
    concept_set = set(concept_names)
    if len(concept_names) != len(concept_set):
        errors.append("Duplicate concept names detected.")
    return errors


def validate_concept_capitalization(
        concept_names: list[str],
) -> list[str]:
    errors: list[str] = []
    for concept in concept_names:
        if not concept[0].isupper():
            errors.append(f"Concept '{concept}' must start with "
                          f"a capital letter.")
    return errors


def validate_concept_semantic_checks(
        concepts: list[dict[str, Any]],
) -> list[str]:
    errors: list[str] = []
    grouped_concepts: set[str] = {
        c[ConceptsSchema.Struct.NAME]
        for c in concepts
        if c[ConceptsSchema.Struct.TYPE] == ConceptsSchema.Types.GROUPED
    }
    for concept in concepts:
        name = concept[ConceptsSchema.Struct.NAME]

        # Group validity
        group = concept[ConceptsSchema.Struct.GROUP]
        if (
                group != ConceptsSchema.GroupSentinel.NONE
                and group not in grouped_concepts
                ):
            errors.append(
                f"Concept key '{ConceptsSchema.Struct.GROUP}' "
                f"for concept '{name}' has invalid value '{group}'. "
                f"Must be '{ConceptsSchema.GroupSentinel.NONE}' "
                f"or the name of a grouped concept."
            )
    return errors


def validate_alias_uniqueness(
        alias_map: dict[str, set[str]],
) -> list[str]:
    errors: list[str] = []
    for alias, concept_set_for_alias in alias_map.items():
        if len(concept_set_for_alias) > 1:
            errors.append(
                f"Alias '{alias}' maps to multiple concepts: "
                f"{', '.join(sorted(concept_set_for_alias))}"
            )
    return errors


def validate_no_grouped_concept_alias_conflict(
        concept_names: list[str],
        concepts: list[dict[str, Any]],
) -> list[str]:
    errors: list[str] = []
    concept_set = set(concept_names)
    for concept in concepts:
        name = concept[ConceptsSchema.Struct.NAME]
        ctype = concept[ConceptsSchema.Struct.TYPE]
        aliases = concept[ConceptsSchema.Struct.ALIASES]

        if ctype == ConceptsSchema.Types.GROUPED:
            for alias in aliases:
                if alias in concept_set:
                    errors.append(
                        f"Grouped concept '{name}' has alias "
                        f"'{alias}' "
                        f"which conflicts with a concept name."
                    )
    return errors


def validate_no_case_insensitive_alias_conflict(
        concept_names: list[str],
        alias_map: dict[str, set[str]],
) -> list[str]:
    errors: list[str] = []
    concept_set = set(concept_names)
    alias_lower_map: dict[str, set[str]] = {}
    for alias, concept_set_for_alias in alias_map.items():
        alias_lower_map[alias.lower()] = concept_set_for_alias

    for cname in concept_set:
        cname_lower = cname.lower()
        if cname_lower in alias_lower_map:
            for target in alias_lower_map[cname_lower]:
                if target != cname:
                    errors.append(
                        f"Concept '{cname}' appears "
                        f"(case-insensitive) as an alias for "
                        f"concept '{target}', violating alias uniqueness."
                    )
    return errors


def validate_across_concepts(
        concept_names: list[str],
        alias_map: dict[str, set[str]],
        concepts: list[dict[str, Any]],
) -> list[str]:
    errors: list[str] = []

    # No duplicate concept names.
    errors.extend(validate_no_duplicate_concept_names(concept_names))

    # Correct concept name capitalization.
    errors.extend(validate_concept_capitalization(concept_names))

    # Per-concept semantic checks.
    errors.extend(validate_concept_semantic_checks(concepts))

    # Alias uniqueness.
    errors.extend(validate_alias_uniqueness(alias_map))

    # No grouped concept alias conflict.
    errors.extend(validate_no_grouped_concept_alias_conflict(
        concept_names,
        concepts,
    ))

    # No case-insensitive alias conflict.
    errors.extend(validate_no_case_insensitive_alias_conflict(
        concept_names,
        alias_map,
    ))

    return errors


def validate_concepts(
        concepts: list[dict[str, Any]],
) -> list[str]:
    concept_names: list[str] = []
    alias_map: dict[str, set[str]] = {}

    for concept in concepts:
        name = concept[ConceptsSchema.Struct.NAME]
        concept_names.append(name)

        aliases = concept[ConceptsSchema.Struct.ALIASES]

        for alias in aliases:
            for variant in generate_alias_variants(alias):
                alias_map.setdefault(variant, set()).add(name)

    return validate_across_concepts(
        concept_names, alias_map, concepts)


def main() -> None:
    try:
        check_cwd()
        path = concepts_path()
        root = load_concepts()

        concepts = validate_structure(root, path)
        validate_key_contents(concepts, path)

        errors = validate_concepts(concepts)

        if errors:
            print(f"In {path}, Concept structure errors detected:")
            for e in errors:
                print(f"  - {e}")
            raise SystemExit(1)

        print(f"{path} validation passed.")

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) # pylint: disable=raise-missing-from


if __name__ == "__main__":
    main()
