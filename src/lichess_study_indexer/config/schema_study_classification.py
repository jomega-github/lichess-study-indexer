"""
Schema for study_classification.json.

Purpose:

    Defines classification rules and naming conventions used
    to identify WIP studies, clones, and the four fixed study
    types: book, opening, instructional, and other.
"""
# pylint: disable=too-few-public-methods,missing-class-docstring


class StudyClassificationSchema:
    """
    Structure:

        {
            "book_titles":
            [
                "Logical Chess Move by Move",
                "Three Hundred Chess Games",
                "Masters of the Chessboard",
                ...
            ]
            "instructional_prefixes":
            [
                "Beginner",
                "Intermediate",
                "Advanced",
                "Practice",
                ...
            ]
            "opening_prefixes":
            [
                "Colle",
                "Colle Practice",
                "An Opening Book for the Colle",
                ...
            ]
            "opening_regexes":
            [
                "^eco\\s+[a-e]\\d{2}-[a-e]\\d{2}$",
                ...
            ]

            "study_rules": {
                "wip_markers": ["WIP"],
                "clone_prefix": "CLONE",
            }
        }

    Classification:
        Study names are normalized before classification.

        Clone marker:
        - clone_prefix specifies the marker without separators,
          for example "CLONE".
        - Matching is case-insensitive.
        - The marker must be followed by a colon, whitespace,
          or both.
        - The marker and separators are removed.
        - "CLONE Beginner", "clone: Beginner", and
          "CLONE:Beginner" all normalize to "Beginner".
        - "CLONEfoo" does not match the clone marker.

        Username prefix:
        - The configured username must be followed by a colon.
        - Whitespace after the colon is optional.
        - Username matching is case-sensitive.
        - "jomega:Chess" and "jomega: Chess" both normalize
          to "Chess".
        - "jomegaChess" does not match the username prefix.

        The examples use jomega for illustration, but the
        implementation uses the configured username. No username is
        hard-coded.

        Normalization:
        - Strip surrounding whitespace.
        - Remove either the clone marker or username prefix,
          if present.
        - Clone and username prefixes are mutually exclusive.
        - Only one prefix is removed.

        Study types are determined in this order:
        1. Book titles.
        2. Instructional prefixes.
        3. Opening prefixes.
        4. Opening regular expressions.
        5. Other (default).

        The first matching classification determines the study type.

    Invariants:
        - top-level keys must exist.
        - no optional keys.
        - no extra keys.
        - all strings must be non empty.
        - all strings must not contain leading or trailing whitespace.
        - no empty lists.
    """

    # ------------------------------------------------------------
    # Top-level keys
    # ------------------------------------------------------------
    class TopLevel:
        BOOK_TITLES = "book_titles"
        INSTRUCTIONAL_PREFIXES = "instructional_prefixes"
        OPENING_PREFIXES = "opening_prefixes"
        OPENING_REGEXES = "opening_regexes"
        STUDY_RULES = "study_rules"

        REQUIRED_KEYS = {
            BOOK_TITLES,
            INSTRUCTIONAL_PREFIXES,
            OPENING_PREFIXES,
            OPENING_REGEXES,
            STUDY_RULES,
        }

        OPTIONAL_KEYS = set()

        KEY_TYPES = {
            BOOK_TITLES: list,
            INSTRUCTIONAL_PREFIXES: list,
            OPENING_PREFIXES: list,
            OPENING_REGEXES: list,
            STUDY_RULES: dict,
        }

    # ------------------------------------------------------------
    # study_rules sub-object
    # ------------------------------------------------------------
    class Rules:
        WIP_MARKERS = "wip_markers"
        CLONE_PREFIX = "clone_prefix"

        REQUIRED_KEYS = {
            WIP_MARKERS,
            CLONE_PREFIX,
        }

        OPTIONAL_KEYS = set()

        KEY_TYPES = {
            WIP_MARKERS: list,
            CLONE_PREFIX: str,
        }

    # ------------------------------------------------------------
    # Study Types
    # ------------------------------------------------------------
    class StudyTypes:
        BOOK = "book"
        OPENING = "opening"
        INSTRUCTIONAL = "instructional"
        OTHER = "other"

        VALUES = {
            BOOK,
            OPENING,
            INSTRUCTIONAL,
            OTHER,
        }
