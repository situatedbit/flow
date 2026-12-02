"""The derived view: tag directories of native, absolute symlinks."""

from __future__ import annotations

import os
import shutil
from pathlib import Path

from .repository import Repository

TAG_VIEW_DIR = "t"


def assign_link_names(images: list[str]) -> dict[str, str]:
    """Return a deterministic link name for every repository-relative image.

    A unique basename is used as-is. When a basename collides, every member of
    the collision group is named by its repository-relative path with ``/``
    replaced by ``-``. Remaining ties receive ``-2``, ``-3``, ... in sorted
    path order.
    """
    ordered = sorted(set(images))
    groups: dict[str, list[str]] = {}
    for image in ordered:
        groups.setdefault(_basename(image), []).append(image)

    candidates: dict[str, str] = {}
    for basename, group in groups.items():
        if len(group) == 1:
            candidates[group[0]] = basename
        else:
            for image in group:
                candidates[image] = image.replace("/", "-")

    by_candidate: dict[str, list[str]] = {}
    for image in ordered:
        by_candidate.setdefault(candidates[image], []).append(image)

    names: dict[str, str] = {}
    used: set[str] = set()
    for candidate in sorted(by_candidate):
        for image in sorted(by_candidate[candidate]):
            stem, extension = _candidate_parts(image, candidate)
            name = candidate
            counter = 2
            while name in used:
                name = f"{stem}-{counter}{extension}"
                counter += 1
            used.add(name)
            names[image] = name

    return names


def render_view(repository: Repository) -> None:
    """Make the ``t/`` tree match the tag store."""
    tag_root = repository.view_root / TAG_VIEW_DIR
    _ensure_directory(tag_root)

    tags = repository.tags.tags
    for entry in sorted(tag_root.iterdir(), key=lambda path: path.name):
        if entry.name not in tags:
            _remove(entry)

    for name in sorted(tags):
        _render_tag_directory(
            tag_root / name,
            tags[name].images,
            repository.root,
        )


def _render_tag_directory(
    directory: Path,
    images: list[str],
    repository_root: Path,
) -> None:
    _ensure_directory(directory)

    desired = {
        link_name: (repository_root / image).resolve()
        for image, link_name in assign_link_names(images).items()
    }

    for entry in sorted(directory.iterdir(), key=lambda path: path.name):
        target = desired.pop(entry.name, None)
        if target is None:
            _remove(entry)
            continue
        if entry.is_symlink() and os.readlink(entry) == str(target):
            continue
        _remove(entry)
        entry.symlink_to(target)

    for link_name, target in sorted(desired.items()):
        (directory / link_name).symlink_to(target)


def _basename(image: str) -> str:
    return image.rsplit("/", 1)[-1]


def _candidate_parts(image: str, candidate: str) -> tuple[str, str]:
    basename = _basename(image)
    dot = basename.find(".")
    if dot == -1:
        return candidate, ""
    extension = basename[dot:]
    return candidate[: -len(extension)], extension


def _ensure_directory(path: Path) -> None:
    if path.is_symlink() or (path.exists() and not path.is_dir()):
        _remove(path)
    path.mkdir(parents=True, exist_ok=True)


def _remove(path: Path) -> None:
    if path.is_symlink() or not path.is_dir():
        path.unlink()
    else:
        shutil.rmtree(path)
