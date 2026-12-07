"""
Schema for concepts.json.

Purpose:
    Define the list of chess concepts including their names, types,
    groups, definitions, alias hit labels and aliases.
"""

import re


class ConceptsSchema:
    """
    Structure:

        {
            "concepts": [
                {
                    "name": "Fork",
                    "type": "normal",
                    "group": "Named Tactical Pattern",
                    "alias_hit_label": "Tactical Morif",
                    "definition": 
          "A tactic where one piece attacks two or more targets simultaneously."
                    "aliases": ["fork", "forkable", "forked", "forking", "forks",
                                "fork trick"]
                },
                ...
            ]
        }

    Invariants:
        - top-level key must exist.
        - the keys in the concepts object are required.
        - all string values must not contain leading or trailing whitespace.
        - all string values must be non empty.
        - the type value must be one of ConceptSchema.Types.ALLOWED.
        - the group value must be the name of a grouped concept or
          ConceptsSchema.GroupSentinel.NONE.
        - aliases must be a non empty list of strings.
        - each alias can belong to only one concept.
        - a concept name cannot appear (case-insensitive) as an alias.
        - grouped concept aliases cannot be the same as another concept name.
        - the sentinel value for group = "None".
        - the canonical concept name must start with a capital letter.
    """

    # ------------------------------------------------------------
    # Top-level key
    # ------------------------------------------------------------
    class TopLevel:
        KEY = "concepts"
        VALUE_TYPE = list

    # ------------------------------------------------------------
    # Struct
    # ------------------------------------------------------------
    class Struct:
        NAME = "name"                  # canonical concept name
        TYPE = "type"                  # "normal" or "grouped"
        GROUP = "group"                # "None" or grouped concept name
        ALIAS_HIT_LABEL = "alias_hit_label"  # label used in output
        DEFINITION = "definition"      # concept definition
        ALIASES = "aliases"            # alias variants

        # Default alias hit label
        DEFAULT_ALIAS_HIT_LABEL = "Found"

        # Required keys
        REQUIRED_KEYS = {
            NAME,
            TYPE,
            GROUP,
            ALIAS_HIT_LABEL,
            DEFINITION,
            ALIASES,
        }

        # Optional keys (none)
        OPTIONAL_KEYS = set()

        # Expected Python types
        KEY_TYPES = {
            NAME: str,
            TYPE: str,
            GROUP: str,
            ALIAS_HIT_LABEL: str,
            DEFINITION: str,
            ALIASES: list,
        }

        # Per-item type for aliases
        ALIAS_ITEM_TYPE = str

    # ------------------------------------------------------------
    # Allowed concept types
    # ------------------------------------------------------------
    class Types:
        NORMAL = "normal"
        GROUPED = "grouped"
        ALLOWED = {NORMAL, GROUPED}

    # ------------------------------------------------------------
    # Sentinel for group = "None"
    # ------------------------------------------------------------
    class GroupSentinel:
        NONE = "None"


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
