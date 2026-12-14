"""
Schema for study_classification.json.

Purpose:

    Defines classification rules, naming conventions, study type
    labels, and classification patterns used to identify book,
    instructional, opening, and other study types.
"""
# pylint: disable=too-few-public-methods,missing-class-docstring

from typing import Any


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
                "clone_prefix": "CLONE:",
                "study_type_labels": {
                    "book": "book",
                    "opening": "opening",
                    "instructional": "instructional",
                    "other": "other"
                }
            }
        }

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
        STUDY_TYPE_LABELS = "study_type_labels"

        REQUIRED_KEYS = {
            WIP_MARKERS,
            CLONE_PREFIX,
            STUDY_TYPE_LABELS,
        }

        OPTIONAL_KEYS = set()

        KEY_TYPES = {
            WIP_MARKERS: list,
            CLONE_PREFIX: str,
            STUDY_TYPE_LABELS: dict,
        }

    # ------------------------------------------------------------
    # study_type_labels sub-object
    # ------------------------------------------------------------
    class Labels:
        BOOK = "book"
        OPENING = "opening"
        INSTRUCTIONAL = "instructional"
        OTHER = "other"

        REQUIRED_KEYS = {
            BOOK,
            OPENING,
            INSTRUCTIONAL,
            OTHER,
        }

        OPTIONAL_KEYS = set()

        KEY_TYPES = {
            BOOK: str,
            OPENING: str,
            INSTRUCTIONAL: str,
            OTHER: str,
        }


def get_study_type_label_names(root: dict[str, Any]) -> list[str]:
    labels = root[
        StudyClassificationSchema.TopLevel.STUDY_RULES
    ][
        StudyClassificationSchema.Rules.STUDY_TYPE_LABELS
    ]

    return list(labels.values())
