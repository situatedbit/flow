"""The versioned tag store."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .config import METADATA_DIR
from .errors import FlowError
from .jsonio import read_json_object, write_json

TAGS_VERSION = 1
TAGS_FILE = "tags.json"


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
