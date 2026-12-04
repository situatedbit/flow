"""Filename parsing shared by image discovery and the derived view."""

from __future__ import annotations


def basename(path: str) -> str:
    """Return the final component of a ``/``-separated repository path."""
    return path.rsplit("/", 1)[-1]


def split_extension(filename: str) -> tuple[str, str]:
    """Split a filename into its stem and extension.

    The extension begins at the first dot in the filename and includes that
    dot, so ``a.jpg.tif`` becomes ``("a", ".jpg.tif")``. A filename without a
    dot has an empty extension.
    """
    dot = filename.find(".")
    if dot == -1:
        return filename, ""
    return filename[:dot], filename[dot:]


def extension_of(filename: str) -> str:
    """Return the lowercased extension without its dot, or an empty string."""
    return split_extension(filename)[1].lstrip(".").lower()
