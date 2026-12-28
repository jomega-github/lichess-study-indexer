"""
Schema for concepts.json.

Purpose:
    Define the list of chess concepts including their names, types,
    groups, definitions, alias hit labels and aliases.
"""
# pylint: disable=too-few-public-methods,missing-class-docstring


class ConceptsSchema:
    """
    Structure:

        {
            "concepts": [
                {
                    "name": "Fork",
                    "type": "normal",
                    "group": "Named Tactical Pattern",
                    "alias_hit_label": "Tactical Motif",
                    "definition": 
          "A tactic where one piece attacks two or more targets simultaneously."
                    "aliases": ["fork", "forkable", "forked", "forking", "forks",
                                "fork trick"]
                },
                ...
            ]
        }

    Invariants:
        - The top-level key must exist.
        - All required concept keys must exist.
        - All values must have their required types.
        - String values must be non-empty and must not contain
          leading or trailing whitespace.
        - There must be at least one concept.
        - Concept names and aliases must not become empty after
          normalization.
        - Concept names must be unique after normalization.
        - Concept names must start with a capital letter.
        - The type must be one of ConceptsSchema.Types.ALLOWED.
        - The group must be ConceptsSchema.GroupSentinel.NONE or
          exactly match the name of an existing grouped concept.
        - Grouped concepts must have group set to
          ConceptsSchema.GroupSentinel.NONE.
        - Nested groups are not supported.
        - Aliases must be a non-empty list of strings.
        - Alias variants must not map to different concepts.
        - An alias may match its own concept name, exactly or
          after normalization.
        - An alias must not match another concept's name
          after normalization.
        - Multiple aliases within the same concept may
          normalize to the same value.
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
        # ALIAS_HIT_LABEL is a label used in output. "Found"
        # is recommended unless the concept is of type "grouped", when
        # some other value might be appropriate.
        ALIAS_HIT_LABEL = "alias_hit_label"

        DEFINITION = "definition"      # concept definition
        ALIASES = "aliases"            # alias variants. list[str]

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
