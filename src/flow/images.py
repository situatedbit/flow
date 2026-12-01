"""Image discovery within a repository."""

from __future__ import annotations

import os
from pathlib import Path

from .config import METADATA_DIR
from .repository import Repository


def extension_of(filename: str) -> str:
    """Return the lowercased extension after the first dot, without the dot."""
    if "." not in filename:
        return ""
    return filename.split(".", 1)[1].lower()


def discover_images(repository: Repository) -> list[str]:
    """Return repository-relative, sorted paths of all discovered images."""
    root = repository.root
    view_root = repository.view_root
    extensions = set(repository.config.extensions)
    found: set[str] = set()

    for directory, dirnames, filenames in os.walk(root, followlinks=False):
        current = Path(directory)

        kept: list[str] = []
        for name in sorted(dirnames):
            if name.startswith(".") or name == METADATA_DIR:
                continue
            child = current / name
            if child.is_symlink():
                continue
            try:
                if child.resolve() == view_root:
                    continue
            except OSError:
                continue
            kept.append(name)
        dirnames[:] = kept

        for name in sorted(filenames):
            if name.startswith("."):
                continue
            path = current / name
            try:
                resolved = path.resolve()
            except OSError:
                continue
            if not resolved.is_file() or not resolved.is_relative_to(root):
                continue
            if extension_of(resolved.name) not in extensions:
                continue
            found.add(resolved.relative_to(root).as_posix())

    return sorted(found)
