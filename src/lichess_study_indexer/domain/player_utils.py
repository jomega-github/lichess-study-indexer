"""
Player-related utility functions.

This module contains helper functions for identifying, normalizing,
or analyzing player name data used throughout the References Project.

Semantics:
- Functions in this module operate on player names and player-related
  text.
- These functions encapsulate player-specific logic that may be used
  by multiple parts of the system.
- Functions in this module do not perform file I/O.

Responsibilities:
- Provide player-related utility functions.
- Encapsulate player name analysis logic.
- Support player processing throughout the project.

Non-responsibilities:
- Loading or saving data.
- Path construction.
- Repository logic.
- Validation of user-authored files.
- Player indexing or report generation.

Guideline:
When functionality primarily concerns player names or player-related
text processing and is reusable across multiple modules, it should
live in this module.
"""


def looks_like_player(name: str) -> bool:
    if not isinstance(name, str):
        return False
    name = name.strip()
    if not name:
        return False
    if any(c in name for c in "()?+"):
        return False
    if " " in name:
        words = name.split()
        if any(w and w[0].islower() for w in words):
            return False
    return True
