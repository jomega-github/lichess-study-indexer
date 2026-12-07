#!/usr/bin/env python3

"""
Generate glossary.md.

Reads:
    - auth.json
    - concepts.json

Writes:
    - glossary.md

This module generates the public glossary from the concept
definitions maintained in concepts.json. Each concept is
written with its definition and aliases, sorted by concept
name for easy reference.

The glossary contains reference information only and does
not include metrics or internal analysis.
"""

from typing import Any

from lichess_study_indexer.infrastructure.workspace import (
    check_cwd,
)

from lichess_study_indexer.infrastructure.repositories import (
    load_auth,
    load_concepts,
    glossary_path,
)

from lichess_study_indexer.config.schema_auth import (
    AuthSchema,
)

from lichess_study_indexer.config.schema_concepts import (
    ConceptsSchema
)


def write_glossary(entries: list[dict[str, Any]], username: str) -> None:
    path = glossary_path()

    with path.open("w", encoding="utf-8") as f:
        # Header
        f.write(f"# {username}'s Studies Glossary\n\n")
        f.write("## Concepts\n\n")

        # Sort by concept name
        for entry in sorted(entries, key=lambda e: e[ConceptsSchema.Struct.NAME]):
            name = entry[ConceptsSchema.Struct.NAME]
            definition = entry[ConceptsSchema.Struct.DEFINITION]
            aliases = entry[ConceptsSchema.Struct.ALIASES]

            f.write(f"### Concept: {name}\n")
            f.write(f"Definition: {definition}\n\n")

            alias_list = ", ".join(aliases) if aliases else ""
            f.write(f"Aliases: {alias_list}\n\n")


def main() -> None:
    try:
        check_cwd()

        auth_root = load_auth()
        auth = auth_root[AuthSchema.TopLevel.KEY]
        username = auth[AuthSchema.Struct.USERNAME]

        concepts_data = load_concepts()
        concepts = concepts_data[ConceptsSchema.TopLevel.KEY]

        write_glossary(concepts, username)

        print(f"Wrote {glossary_path()}")

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) # pylint: disable=raise-missing-from


if __name__ == "__main__":
    main()
