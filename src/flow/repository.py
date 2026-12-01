"""Repository discovery and initialization."""

from __future__ import annotations

import shutil
from dataclasses import dataclass
from pathlib import Path

from .config import METADATA_DIR, Config
from .errors import FlowError
from .jsonio import read_json_object
from .tagstore import TagStore

VIEW_POINTER = ".flow-view"
NOT_IN_REPOSITORY = "Not in image repository. Create one with flow init."


@dataclass(frozen=True)
class Repository:
    root: Path
    view_root: Path
    config: Config
    tags: TagStore

    @classmethod
    def at(cls, root: Path) -> Repository:
        root = Path(root).resolve()
        config = Config.load(root)
        tags = TagStore.load(root)
        return cls(
            root=root,
            view_root=config.resolved_view(root),
            config=config,
            tags=tags,
        )


def init_repository(path: Path | None = None) -> Repository:
    root = Path.cwd() if path is None else Path(path).expanduser()
    root = root.resolve()
    metadata = root / METADATA_DIR

    if metadata.is_dir():
        raise FlowError(f"Image repository already exists at {root}.")
    if metadata.exists() or metadata.is_symlink():
        raise FlowError(
            f"Could not initialize image repository at {root}: "
            f"{metadata} is not a directory."
        )

    try:
        root.mkdir(parents=True, exist_ok=True)
        metadata.mkdir()
    except OSError as error:
        raise FlowError(f"Could not initialize image repository at {root}.") from error

    try:
        config = Config.defaults().validated(root)
        config.save(root)
        TagStore.empty().save(root)
        config.resolved_view(root).mkdir(parents=True, exist_ok=True)
    except BaseException:
        shutil.rmtree(metadata, ignore_errors=True)
        raise

    return Repository.at(root)


def find_repository(
    start: Path | None = None,
    override: Path | None = None,
) -> Repository:
    root = _find_root(Path.cwd() if start is None else Path(start), override)
    return Repository.at(root)


def _find_root(start: Path, override: Path | None) -> Path:
    if override is not None:
        root = Path(override).expanduser().resolve()
        if not (root / METADATA_DIR).is_dir():
            raise FlowError(NOT_IN_REPOSITORY)
        return root

    current = Path(start).expanduser().resolve()
    if not current.is_dir():
        current = current.parent

    while True:
        if (current / METADATA_DIR).is_dir():
            return current

        pointer = current / VIEW_POINTER
        if pointer.is_file():
            return _read_pointer(pointer)

        if current.parent == current:
            break
        current = current.parent

    raise FlowError(NOT_IN_REPOSITORY)


def _read_pointer(pointer: Path) -> Path:
    raw = read_json_object(pointer, "view pointer")
    repository = raw.get("repository")
    if not isinstance(repository, str) or not repository:
        raise FlowError(f"Could not read view pointer: {pointer}")

    root = Path(repository).expanduser()
    if not root.is_absolute():
        raise FlowError(f"View pointer must name an absolute path: {pointer}")
    root = root.resolve()
    if not (root / METADATA_DIR).is_dir():
        raise FlowError(NOT_IN_REPOSITORY)
    return root
