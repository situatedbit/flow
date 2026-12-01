"""User-facing failures."""

from __future__ import annotations


class FlowError(Exception):
    """A failure that should be reported to the user without a traceback."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message

    def __str__(self) -> str:
        return self.message
