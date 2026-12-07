#!/usr/bin/env python3

"""
Validate study_classification.json.

Reads:
    - study_classification.json

This module validates the configuration that controls study
classification throughout the indexing pipeline. Validation
includes schema structure, classification rules, naming
conventions, study type labels, and classification patterns
used to identify book, instructional, opening, and other
study types.

Validation failures are fatal.
"""

from pathlib import Path
from typing import Any

from lichess_study_indexer.infrastructure.workspace import (
    check_cwd,
)

from lichess_study_indexer.infrastructure.repositories import (
    study_classification_path,
    load_study_classification,
)

from lichess_study_indexer.config.schema_study_classification import (
    StudyClassificationSchema
)

from lichess_study_indexer.config.validation import (
    validate_string,
    validate_string_list,
    validate_type,
    validate_keys,
)


def validate_structure(
        root: Any,
        path: Path,
) -> None:
    validate_type(root, dict, "root object", path)

    validate_keys(
        root,
        StudyClassificationSchema.TopLevel.REQUIRED_KEYS,
        StudyClassificationSchema.TopLevel.OPTIONAL_KEYS,
        StudyClassificationSchema.TopLevel.KEY_TYPES,
        "study classification",
        path,
    )

    validate_string_list(
        root[
            StudyClassificationSchema.TopLevel.BOOK_TITLES
        ],
        StudyClassificationSchema.TopLevel.BOOK_TITLES,
        path,
    )

    validate_string_list(
        root[
            StudyClassificationSchema.TopLevel.INSTRUCTIONAL_PREFIXES
        ],
        StudyClassificationSchema.TopLevel.INSTRUCTIONAL_PREFIXES,
        path,
    )

    validate_string_list(
        root[
            StudyClassificationSchema.TopLevel.OPENING_PREFIXES
        ],
        StudyClassificationSchema.TopLevel.OPENING_PREFIXES,
        path,
    )

    validate_string_list(
        root[
            StudyClassificationSchema.TopLevel.OPENING_REGEXES
        ],
        StudyClassificationSchema.TopLevel.OPENING_REGEXES,
        path,
    )

    rules = root[
        StudyClassificationSchema.TopLevel.STUDY_RULES
    ]

    validate_keys(
        rules,
        StudyClassificationSchema.Rules.REQUIRED_KEYS,
        StudyClassificationSchema.Rules.OPTIONAL_KEYS,
        StudyClassificationSchema.Rules.KEY_TYPES,
        StudyClassificationSchema.TopLevel.STUDY_RULES,
        path,
    )

    validate_string_list(
        rules[
            StudyClassificationSchema.Rules.WIP_MARKERS
        ],
        StudyClassificationSchema.Rules.WIP_MARKERS,
        path,
    )

    validate_string(
        rules[
            StudyClassificationSchema.Rules.CLONE_PREFIX
        ],
        StudyClassificationSchema.Rules.CLONE_PREFIX,
        path,
    )

    labels = rules[
        StudyClassificationSchema.Rules.STUDY_TYPE_LABELS
    ]

    validate_keys(
        labels,
        StudyClassificationSchema.Labels.REQUIRED_KEYS,
        StudyClassificationSchema.Labels.OPTIONAL_KEYS,
        StudyClassificationSchema.Labels.KEY_TYPES,
        StudyClassificationSchema.Rules.STUDY_TYPE_LABELS,
        path,
    )

    validate_string(
        labels[
            StudyClassificationSchema.Labels.BOOK
        ],
        "book study type label",
        path,
    )

    validate_string(
        labels[
            StudyClassificationSchema.Labels.OPENING
        ],
        "opening study type label",
        path,
    )

    validate_string(
        labels[
            StudyClassificationSchema.Labels.INSTRUCTIONAL
        ],
        "instructional study type label",
        path,
    )

    validate_string(
        labels[
            StudyClassificationSchema.Labels.OTHER
        ],
        "other study type label",
        path,
    )


def main() -> None:
    try:
        check_cwd()
        path = study_classification_path()
        root = load_study_classification()

        validate_structure(root, path)

        print(f"{path} validation passed.")

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) # pylint: disable=raise-missing-from


if __name__ == "__main__":
    main()
