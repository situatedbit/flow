"""The derived view: tag directories of native, absolute symlinks."""

from __future__ import annotations

import os
import shutil
from pathlib import Path

from .filenames import basename, sidecar_images, split_extension
from .images import discover_images
from .repository import Repository

TAG_VIEW_DIR = "t"
SIDECARS_DIR = "sidecars"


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
        groups.setdefault(basename(image), []).append(image)

    provisional: dict[str, str] = {}
    for base, group in groups.items():
        if len(group) == 1:
            provisional[group[0]] = base
        else:
            for image in group:
                provisional[image] = image.replace("/", "-")

    by_provisional: dict[str, list[str]] = {}
    for image in ordered:
        by_provisional.setdefault(provisional[image], []).append(image)

    names: dict[str, str] = {}
    used: set[str] = set()
    for candidate in sorted(by_provisional):
        for image in sorted(by_provisional[candidate]):
            stem, extension = _split_for_suffix(image, candidate)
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
    _settle(tag_root, directory=True)

    members = repository.tags.members()
    for entry in sorted(tag_root.iterdir(), key=lambda path: path.name):
        if entry.name not in members:
            _settle(entry, directory=False)

    discovered = discover_images(repository)
    for name, images in members.items():
        _render_tag_directory(
            tag_root / name,
            images,
            repository.root,
            discovered,
        )


def _render_tag_directory(
    directory: Path,
    images: list[str],
    repository_root: Path,
    discovered: list[str],
) -> None:
    _settle(directory, directory=True)
    _render_links(directory, images, repository_root, skip={SIDECARS_DIR})

    related = sidecar_images(discovered, images)
    sidecars = directory / SIDECARS_DIR
    if not related:
        _settle(sidecars, directory=False)
        return

    _settle(sidecars, directory=True)
    _render_links(sidecars, related, repository_root)


def _render_links(
    directory: Path,
    images: list[str],
    repository_root: Path,
    *,
    skip: set[str] | None = None,
) -> None:
    skipped = skip or set()
    desired = {
        link_name: (repository_root / image).resolve()
        for image, link_name in assign_link_names(images).items()
    }

    for entry in sorted(directory.iterdir(), key=lambda path: path.name):
        if entry.name in skipped:
            continue
        target = desired.pop(entry.name, None)
        if target is None:
            _settle(entry, directory=False)
            continue
        if entry.is_symlink() and os.readlink(entry) == str(target):
            continue
        _settle(entry, directory=False)
        entry.symlink_to(target)

    for link_name, target in sorted(desired.items()):
        (directory / link_name).symlink_to(target)


def _split_for_suffix(image: str, name: str) -> tuple[str, str]:
    _, extension = split_extension(basename(image))
    if not extension:
        return name, ""
    return name[: -len(extension)], extension


def _settle(path: Path, *, directory: bool) -> None:
    """Ensure ``path`` is a directory, or remove it when it is not wanted."""
    if directory:
        if _is_directory(path):
            return
        if path.exists() or path.is_symlink():
            _remove(path)
        path.mkdir(parents=True, exist_ok=True)
        return
    if path.exists() or path.is_symlink():
        _remove(path)


def _is_directory(path: Path) -> bool:
    return not path.is_symlink() and path.is_dir()


def _remove(path: Path) -> None:
    if _is_directory(path):
        shutil.rmtree(path)
    else:
        path.unlink()
