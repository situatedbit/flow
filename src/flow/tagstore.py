"""The versioned tag store."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .config import METADATA_DIR
from .errors import FlowError
from .jsonio import read_json_object, write_json

TAGS_VERSION = 1
TAGS_FILE = "tags.json"

_TAG_NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def canonicalize_tag_name(name: str) -> str:
    """Return the canonical form of a Tag name, or reject it."""
    candidate = name.strip().lower()
    candidate = re.sub(r"[\s_]", "-", candidate)
    candidate = re.sub(r"-{2,}", "-", candidate)
    if not _TAG_NAME.fullmatch(candidate):
        raise FlowError(
            f"Invalid tag name: {name!r}. "
            "Use lowercase letters, digits and hyphens, without a leading "
            "or trailing hyphen."
        )
    return candidate


@dataclass
class Tag:
    applied_at: str | None = None
    images: list[str] = field(default_factory=list)


@dataclass
class TagStore:
    version: int = TAGS_VERSION
    tags: dict[str, Tag] = field(default_factory=dict)

    @classmethod
    def empty(cls) -> TagStore:
        return cls()

    @classmethod
    def load(cls, repository_root: Path) -> TagStore:
        path = Path(repository_root) / METADATA_DIR / TAGS_FILE
        raw = read_json_object(path, "tag store")

        def unreadable() -> FlowError:
            return FlowError(f"Could not read tag store: {path}")

        version = raw.get("version")
        if version != TAGS_VERSION:
            raise FlowError(f"Unsupported tag store version: {version!r} in {path}")

        raw_tags = raw.get("tags")
        if not isinstance(raw_tags, dict):
            raise unreadable()

        tags: dict[str, Tag] = {}
        for name, entry in raw_tags.items():
            if not isinstance(name, str) or not isinstance(entry, dict):
                raise unreadable()
            applied_at = entry.get("applied_at")
            images = entry.get("images", [])
            if applied_at is not None and not isinstance(applied_at, str):
                raise unreadable()
            if not isinstance(images, list) or not all(
                isinstance(image, str) for image in images
            ):
                raise unreadable()
            tags[name] = Tag(applied_at=applied_at, images=list(images))
        return cls(version=version, tags=tags)

    def to_dict(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "tags": {
                name: {
                    "applied_at": tag.applied_at,
                    "images": sorted(tag.images),
                }
                for name, tag in sorted(self.tags.items())
            },
        }

    def save(self, repository_root: Path) -> None:
        path = Path(repository_root) / METADATA_DIR / TAGS_FILE
        write_json(path, self.to_dict())

    def counts(self) -> dict[str, int]:
        return {name: len(tag.images) for name, tag in self.tags.items()}

    def members(self) -> dict[str, list[str]]:
        """Return tag names and their image memberships, sorted by name."""
        return {
            name: list(tag.images) for name, tag in sorted(self.tags.items())
        }

    def recent(self, limit: int) -> list[str]:
        """Return applied Tag names, newest first, up to ``limit``.

        Timestamps are compared as parsed instants, so equivalent ISO 8601
        spellings order correctly. Ties are ordered by name.
        """
        if limit <= 0:
            return []
        applied = [
            (name, _applied_at_instant(tag.applied_at))
            for name, tag in self.tags.items()
            if tag.applied_at is not None
        ]
        applied.sort(key=lambda item: (-item[1], item[0]))
        return [name for name, _ in applied[:limit]]

    def apply(self, name: str, images: list[str]) -> None:
        """Add memberships, creating the Tag and stamping new work."""
        tag = self.tags.setdefault(name, Tag())
        new = set(images) - set(tag.images)
        if new:
            tag.images = sorted(set(tag.images) | new)
            tag.applied_at = utc_now()

    def remove(self, name: str, images: list[str]) -> None:
        """Remove memberships, rejecting a missing Tag or membership."""
        tag = self.tags.get(name)
        if tag is None:
            raise FlowError(f"No such tag: '{name}'")
        missing = sorted(set(images) - set(tag.images))
        if missing:
            raise FlowError(
                f"Tag '{name}' does not contain: {', '.join(missing)}"
            )
        removed = set(images)
        tag.images = [image for image in tag.images if image not in removed]

    def rename(self, old: str, new: str) -> None:
        """Move a Tag to a new name, rejecting a missing source or collision."""
        if old not in self.tags:
            raise FlowError(f"No such tag: '{old}'")
        if new in self.tags:
            raise FlowError(f"Tag already exists: '{new}'")
        self.tags[new] = self.tags.pop(old)

    def delete(self, name: str) -> None:
        """Remove a Tag and all its memberships, rejecting a missing Tag."""
        if name not in self.tags:
            raise FlowError(f"No such tag: '{name}'")
        del self.tags[name]


def _applied_at_instant(value: str) -> float:
    """Return an ``applied_at`` string as a UTC timestamp."""
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError as error:
        raise FlowError(f"Invalid applied_at timestamp: {value!r}") from error
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.timestamp()


def utc_now() -> str:
    """Return the current UTC time as ISO 8601 with second precision."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
