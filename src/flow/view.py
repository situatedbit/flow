"""The derived view: tag directories of native, absolute symlinks."""

from __future__ import annotations

import os
import shutil
from dataclasses import dataclass, field
from pathlib import Path

from .errors import FlowError
from .filenames import basename, sidecar_images, split_extension
from .images import discover_images
from .jsonio import read_json_object, write_json
from .repository import Repository, VIEW_POINTER

TAG_VIEW_DIR = "t"
RECENT_VIEW_DIR = "recent"
SIDECARS_DIR = "sidecars"


@dataclass
class ViewReport:
    """What a sync changed and which memberships it could not display."""

    repairs: list[str] = field(default_factory=list)
    missing_images: list[str] = field(default_factory=list)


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


def render_view(repository: Repository) -> ViewReport:
    """Make the ``t/`` and ``recent/`` trees match the tag store."""
    members = repository.tags.members()
    auditor = _Auditor(repository, discover_images(repository))

    auditor.render_tree(TAG_VIEW_DIR, members)
    recent = repository.tags.recent(repository.config.recent_tag_count)
    auditor.render_tree(
        RECENT_VIEW_DIR,
        {name: members[name] for name in recent},
    )
    auditor.settle_pointer()

    return ViewReport(
        repairs=auditor.repairs,
        missing_images=_missing_images(repository, members),
    )


def _missing_images(
    repository: Repository, members: dict[str, list[str]]
) -> list[str]:
    """Return memberships whose image files no longer exist."""
    root = repository.root
    missing = {
        image
        for images in members.values()
        for image in images
        if not (root / image).is_file()
    }
    return sorted(missing)


class _Auditor:
    """Reconcile the view with the tag store, recording each repair."""

    def __init__(self, repository: Repository, discovered: list[str]) -> None:
        self.view_root = repository.view_root
        self.repository_root = repository.root
        self.discovered = discovered
        self.repairs: list[str] = []

    def render_tree(self, name: str, members: dict[str, list[str]]) -> None:
        tag_root = self.view_root / name
        self.ensure_directory(tag_root)

        for entry in sorted(tag_root.iterdir(), key=lambda path: path.name):
            if entry.name not in members:
                self.remove(entry)

        for tag_name, images in members.items():
            related = sidecar_images(self.discovered, images)
            self.render_tag_directory(tag_root / tag_name, images, related)

    def render_tag_directory(
        self,
        directory: Path,
        images: list[str],
        related: list[str],
    ) -> None:
        self.ensure_directory(directory)
        self.render_links(directory, images, skip={SIDECARS_DIR})

        sidecars = directory / SIDECARS_DIR
        if not related:
            self.remove(sidecars)
            return

        self.ensure_directory(sidecars)
        self.render_links(sidecars, related)

    def render_links(
        self,
        directory: Path,
        images: list[str],
        *,
        skip: set[str] | None = None,
    ) -> None:
        skipped = skip or set()
        # Missing images are reported, never linked: they are not displayed,
        # so they take no part in collision naming and their links are
        # removed as dangling.
        present = [
            image
            for image in images
            if (self.repository_root / image).is_file()
        ]
        desired: dict[str, Path] = {
            link_name: (self.repository_root / image).resolve()
            for image, link_name in assign_link_names(present).items()
        }

        for entry in sorted(directory.iterdir(), key=lambda path: path.name):
            if entry.name in skipped:
                continue
            target = desired.pop(entry.name, None)
            if target is None:
                self.remove(entry)
                continue
            if entry.is_symlink() and os.readlink(entry) == str(target):
                continue
            self._remove(entry)
            entry.symlink_to(target)
            self.repairs.append(f"repaired link {self.name(entry)}")

        for link_name, target in sorted(desired.items()):
            link = directory / link_name
            link.symlink_to(target)
            self.repairs.append(f"created link {self.name(link)}")

    def settle_pointer(self) -> None:
        """Keep the View root's pointer to the repository in the right state."""
        pointer = self.view_root / VIEW_POINTER
        if self.view_root.is_relative_to(self.repository_root):
            if pointer.is_symlink() or pointer.is_file():
                self.remove(pointer)
            return

        desired = {"repository": str(self.repository_root)}
        if pointer.is_file() and not pointer.is_symlink():
            try:
                if read_json_object(pointer, "view pointer") == desired:
                    return
            except FlowError:
                pass
        write_json(pointer, desired)
        self.repairs.append(f"restored pointer {self.name(pointer)}")

    def ensure_directory(self, path: Path) -> None:
        if _is_directory(path):
            return
        if _exists(path):
            self._remove(path)
        path.mkdir(parents=True, exist_ok=True)
        self.repairs.append(f"created directory {self.name(path)}")

    def remove(self, path: Path) -> None:
        if not _exists(path):
            return
        self._remove(path)
        self.repairs.append(f"removed {self.name(path)}")

    def _remove(self, path: Path) -> None:
        if _is_directory(path):
            shutil.rmtree(path)
        else:
            path.unlink()

    def name(self, path: Path) -> str:
        try:
            return path.relative_to(self.view_root).as_posix()
        except ValueError:
            return str(path)


def _split_for_suffix(image: str, name: str) -> tuple[str, str]:
    _, extension = split_extension(basename(image))
    if not extension:
        return name, ""
    return name[: -len(extension)], extension


def _is_directory(path: Path) -> bool:
    return not path.is_symlink() and path.is_dir()


def _exists(path: Path) -> bool:
    """Return whether ``path`` occupies its name, dangling symlink included."""
    return path.exists() or path.is_symlink()
