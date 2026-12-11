"""The versioned repository configuration store."""

from __future__ import annotations

from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

from .errors import FlowError
from .jsonio import read_json_object, write_json

CONFIG_VERSION = 1
METADATA_DIR = ".flow"
CONFIG_FILE = "config.json"

DEFAULT_VIEW = ".flow/view"
DEFAULT_RECENT_TAG_COUNT = 15
DEFAULT_EXTENSIONS = (
    "cr2",
    "gif",
    "heic",
    "jpg",
    "jpeg",
    "png",
    "psd",
    "raf",
    "tiff",
    "tif",
    "xcf",
    "webp",
)


@dataclass(frozen=True)
class Config:
    version: int
    view: str
    recent_tag_count: int
    extensions: tuple[str, ...]

    @classmethod
    def defaults(cls) -> Config:
        return cls(
            version=CONFIG_VERSION,
            view=DEFAULT_VIEW,
            recent_tag_count=DEFAULT_RECENT_TAG_COUNT,
            extensions=DEFAULT_EXTENSIONS,
        )

    @classmethod
    def load(cls, repository_root: Path) -> Config:
        path = Path(repository_root) / METADATA_DIR / CONFIG_FILE
        raw = read_json_object(path, "configuration")

        version = raw.get("version")
        if version != CONFIG_VERSION:
            raise FlowError(
                f"Unsupported configuration version: {version!r} in {path}"
            )

        config = cls.defaults()
        if "view" in raw:
            config = replace(config, view=raw["view"])
        if "recent_tag_count" in raw:
            config = replace(config, recent_tag_count=raw["recent_tag_count"])
        if "extensions" in raw:
            config = replace(config, extensions=raw["extensions"])
        return config.validated(repository_root)

    def validated(self, repository_root: Path) -> Config:
        """Return a normalized copy, rejecting invalid configuration."""
        if not isinstance(self.view, str) or not self.view:
            raise FlowError("Configuration 'view' must be a non-empty path.")
        if (
            not isinstance(self.recent_tag_count, int)
            or isinstance(self.recent_tag_count, bool)
            or self.recent_tag_count < 0
        ):
            raise FlowError(
                "Configuration 'recent_tag_count' must be a non-negative integer."
            )
        if not isinstance(self.extensions, (list, tuple)):
            raise FlowError("Configuration 'extensions' must be a list of strings.")

        normalized: list[str] = []
        for extension in self.extensions:
            if not isinstance(extension, str):
                raise FlowError(
                    "Configuration 'extensions' must be a list of strings."
                )
            value = extension.lower().lstrip(".")
            if not value:
                raise FlowError(
                    "Configuration 'extensions' must not contain empty entries."
                )
            normalized.append(value)

        config = replace(self, extensions=tuple(normalized))
        view = config.resolved_view(repository_root)
        root = Path(repository_root).resolve()
        if view == root:
            raise FlowError("Configuration 'view' must not be the repository root.")
        if root.is_relative_to(view):
            raise FlowError(
                "Configuration 'view' must not be a parent of the repository root."
            )
        return config

    def resolved_view(self, repository_root: Path) -> Path:
        repository_root = Path(repository_root).resolve()
        view = Path(self.view).expanduser()
        if not view.is_absolute():
            view = repository_root / view
        return view.resolve()

    def to_dict(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "view": self.view,
            "recent_tag_count": self.recent_tag_count,
            "extensions": list(self.extensions),
        }

    def save(self, repository_root: Path) -> None:
        path = Path(repository_root) / METADATA_DIR / CONFIG_FILE
        write_json(path, self.to_dict())
