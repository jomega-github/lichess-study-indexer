"""Shared sorting utilities."""

import re
from typing import Union


def natural_sort_key(text: str) -> list[Union[str, int]]:
    """Return a case-insensitive natural sorting key for text."""
    parts = re.split(r"(\d+)", text.casefold())

    return [
        int(part) if part.isdigit() else part
        for part in parts
    ]
