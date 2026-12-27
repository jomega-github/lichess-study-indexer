#!/usr/bin/env python3

"""
Validate player_identity.json.

Reads:
    - player_identity.json

This module validates the player identity and normalization
rules used by the indexing pipeline. Validation includes
schema structure, canonical player records, variant-to-
canonical mappings, amateur player lists, ignored names,
and ambiguity checks designed to prevent incorrect player
identification.

Validation failures are fatal.
"""

from pathlib import Path
from typing import Any

from lichess_study_indexer.infrastructure.workspace import (
    check_cwd,
)

from lichess_study_indexer.infrastructure.repositories import (
    player_identity_path,
    load_player_identity,
)

from lichess_study_indexer.config.schema_player_identity import (
    PlayerIdentitySchema
)

from lichess_study_indexer.config.validation import (
    validate_string,
    validate_string_list,
    validate_type,
    validate_top_level_key,
    validate_keys,
)


def validate_structure(root: Any, path: Path) -> dict[str, Any]:
    validate_type(root, dict, "root object", path)

    player_identity = validate_top_level_key(
        root,
        PlayerIdentitySchema.TopLevel.KEY,
        PlayerIdentitySchema.TopLevel.VALUE_TYPE,
        path,
    )

    validate_keys(
        player_identity,
        PlayerIdentitySchema.Struct.REQUIRED_KEYS,
        PlayerIdentitySchema.Struct.OPTIONAL_KEYS,
        PlayerIdentitySchema.Struct.KEY_TYPES,
        "player identity",
        path,
    )

    return player_identity


def validate_types(names: dict[str, Any], path: Path) -> None:
    canonical = names[PlayerIdentitySchema.Struct.CANONICAL_FULL]
    variants = names[PlayerIdentitySchema.Struct.VARIANTS]
    amateurs = names[PlayerIdentitySchema.Struct.AMATEURS]
    ignore = names[PlayerIdentitySchema.Struct.IGNORE]

    if not canonical:
        raise ValueError(
            f"In {path}, canonical_full must not be empty."
        )

    # canonical_full: dict[str,str]
    for k, v in canonical.items():
        if not isinstance(
                k,
                PlayerIdentitySchema.Struct.CANONICAL_KEY_TYPE,
        ):
            raise TypeError(
                f"In {path}, all '{PlayerIdentitySchema.Struct.CANONICAL_FULL}' "
                "keys must be of type "
                f"{PlayerIdentitySchema.Struct.CANONICAL_KEY_TYPE.__name__}."
            )

        if not isinstance(
                v,
                PlayerIdentitySchema.Struct.CANONICAL_VALUE_TYPE,
        ):
            raise TypeError(
                f"In {path}, all '{PlayerIdentitySchema.Struct.CANONICAL_FULL}' "
                f"values must be of type "
                f"{PlayerIdentitySchema.Struct.CANONICAL_VALUE_TYPE.__name__}."
            )

        validate_string(
            k,
            f"in key '{PlayerIdentitySchema.Struct.CANONICAL_FULL}' "
            f"key '{k}'",
            path,
        )

        validate_string(
            v,
            f"in key '{PlayerIdentitySchema.Struct.CANONICAL_FULL}' "
            f"key '{k}' value "
            f"'{v}'",
            path,
        )

    # variants: dict[str,str]
    for k, v in variants.items():
        if not isinstance(
                k,
                PlayerIdentitySchema.Struct.VARIANT_KEY_TYPE,
        ):
            raise TypeError(
                f"In {path}, all '{PlayerIdentitySchema.Struct.VARIANTS}' "
                "keys must be of type "
                f"{PlayerIdentitySchema.Struct.VARIANT_KEY_TYPE.__name__}."
            )

        if not isinstance(
                v,
                PlayerIdentitySchema.Struct.VARIANT_VALUE_TYPE,
        ):
            raise TypeError(
                f"In {path}, all '{PlayerIdentitySchema.Struct.VARIANTS}' "
                f"values must be of type "
                f"{PlayerIdentitySchema.Struct.VARIANT_VALUE_TYPE.__name__}."
            )

        validate_string(
            k,
            f"in key '{PlayerIdentitySchema.Struct.VARIANTS}' "
            f"key '{k}'",
            path,
        )

        validate_string(
            v,
            f"in key '{PlayerIdentitySchema.Struct.VARIANTS}' "
            f"key '{k}' value "
            f"'{v}'",
            path,
        )

    # amateurs: list[str]
    validate_string_list(
        amateurs,
        "amateurs",
        path,
        allow_empty=True,
    )

    # ignore: list[str]
    validate_string_list(
        ignore,
        "ignore",
        path,
        allow_empty=True,
    )


def validate_no_middle_initial_without_period(
        canonical_keys: set[str],
) -> list[str]:
    errors: list[str] = []
    for key in canonical_keys:
        parts = key.split(",", 1)
        if len(parts) == 2:
            given = parts[1].strip()
            tokens = given.split()
            if len(tokens) >= 2:
                middle = tokens[1]
                if len(middle) == 1 and middle.isalpha():
                    errors.append(
                        f"Canonical name '{key}' has middle initial "
                        "without period."
                    )
    return errors


def validate_variant_target_is_canonical(
        variant_name: str,
        canonical_target: str,
        canonical_keys: set[str],
) -> list[str]:
    errors: list[str] = []
    if canonical_target not in canonical_keys:
        errors.append(
            f"Variant '{variant_name}' points to non-canonical "
            f"'{canonical_target}'."
        )
    return errors


def validate_no_ambiguous_surname_mappings(
        variant_name: str,
        surname_map: dict[str, list[str]],
) -> list[str]:
    errors: list[str] = []
    variant_surname = variant_name.strip()
    if variant_surname in surname_map and len(surname_map[variant_surname]) > 1:
        errors.append(
            f"Variant '{variant_name}' maps bare surname '{variant_surname}' "
            f"but multiple canonical players share that surname: "
            f"{surname_map[variant_surname]}"
        )
    return errors


def validate_identity_invariants(
        names: dict[str, Any],
) -> list[str]:
    canonical: dict[str, str] = names[PlayerIdentitySchema.Struct.CANONICAL_FULL]
    variants: dict[str, str] = names[PlayerIdentitySchema.Struct.VARIANTS]

    canonical_keys = set(canonical.keys())

    errors: list[str] = []

    # surname -> list of canonical keys
    surname_map: dict[str, list[str]] = {}
    for key in canonical_keys:
        surname = key.split(",", 1)[0].strip()
        surname_map.setdefault(surname, []).append(key)

    # No middle initial without period.
    errors.extend(validate_no_middle_initial_without_period(canonical_keys))

    # Variant target checks.
    for variant_name, canonical_target in variants.items():
        errors.extend(validate_variant_target_is_canonical(
            variant_name,
            canonical_target,
            canonical_keys,
        ))

        # Skip bare surname variant.
        if variant_name not in surname_map:
            continue

        # Validate that there are no bare surname mappings if
        # multiple canonical players share that surname.
        errors.extend(validate_no_ambiguous_surname_mappings(
            variant_name,
            surname_map,
        ))

    return errors


def main() -> None:
    try:
        check_cwd()
        path = player_identity_path()
        root = load_player_identity()

        player_identity = validate_structure(root, path)
        validate_types(player_identity, path)

        messages = validate_identity_invariants(player_identity)

        if messages:
            print("Player identity issues:")
            for m in messages:
                print(f"  - {m}")
            raise SystemExit(1)

        print(f"{path} validation passed.")

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) # pylint: disable=raise-missing-from


if __name__ == "__main__":
    main()
