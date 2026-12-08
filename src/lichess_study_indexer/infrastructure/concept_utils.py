"""
Concept-related utility functions.

This module contains helper functions used when processing concepts,
aliases, and concept matching data within the References Project.

Semantics:
- Functions in this module operate on concept names, aliases, and
  concept-related text.
- These functions encapsulate reusable concept-processing behavior.
- Functions in this module do not define concept schemas or perform
  validation of concept files.

Responsibilities:
- Provide concept-related utility functions.
- Normalize concept text.
- Generate alias variants.
- Support concept matching and lookup operations.

Non-responsibilities:
- Defining concept schemas.
- Repository logic.
- File I/O.
- Validation of user-authored files.
- Report generation.

Guideline:
When functionality concerns reusable concept text processing,
normalization, alias handling, or concept matching behavior, it
should live in this module.
"""

import re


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
