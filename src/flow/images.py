"""Image discovery within a repository."""

from __future__ import annotations

import os
from pathlib import Path

from .config import METADATA_DIR
from .errors import FlowError
from .repository import Repository


def extension_of(filename: str) -> str:
    """Return the lowercased extension after the first dot, without the dot."""
    if "." not in filename:
        return ""
    return filename.split(".", 1)[1].lower()


def resolve_image_paths(repository: Repository, paths: list[str]) -> list[str]:
    """Resolve argument paths to sorted, unique repository-relative images."""
    root = repository.root
    extensions = set(repository.config.extensions)
    resolved: set[str] = set()

    for raw in paths:
        try:
            real = Path(raw).expanduser().resolve()
        except (OSError, RuntimeError) as error:
            raise FlowError(f"Could not resolve path: {raw}") from error

        if not real.is_relative_to(root):
            raise FlowError(f"Path is outside the image repository: {raw}")
        if real.is_relative_to(root / METADATA_DIR):
            raise FlowError(f"Path is inside the flow metadata directory: {raw}")
        if real.is_relative_to(repository.view_root):
            raise FlowError(f"Path is inside the view root: {raw}")
        if extension_of(real.name) not in extensions:
            raise FlowError(
                f"Not an image (extension is not configured): {raw}"
            )
        if not real.is_file():
            raise FlowError(f"Not an image file: {raw}")

        resolved.add(real.relative_to(root).as_posix())

    return sorted(resolved)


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
