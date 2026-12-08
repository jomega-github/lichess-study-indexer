"""
Debugging utility functions.

This module contains helper functions that support optional diagnostic
output during development, troubleshooting, and pipeline validation.

Semantics:
- Functions in this module provide debugging and diagnostic output.
- Debug output is intended for developers and maintainers rather than
  end users.
- Functions in this module should not affect program behavior beyond
  displaying diagnostic information.

Responsibilities:
- Provide reusable debugging helpers.
- Display diagnostic information.
- Support troubleshooting and development workflows.
- Provide safe fallback output when console encoding issues occur.

Non-responsibilities:
- Application logging.
- Business logic.
- Validation logic.
- File I/O.
- Repository logic.
- Path construction.

Guideline:
When functionality exists solely to assist development,
troubleshooting, inspection, or diagnostic output and is reusable
across multiple modules, it should live in this module.
"""


def dbg(enabled, *args):
    if enabled:
        try:
            print(*args)
        except Exception:  # pylint: disable=broad-exception-caught
            print(*(ascii(arg) for arg in args))
