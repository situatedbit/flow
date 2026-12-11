import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from flow.repository import find_repository
from flow.tagstore import TAGS_VERSION, Tag
from flow.view import render_view

FLOW = Path(sys.executable).with_name("flow")

DEFAULT_CONFIG = {
    "version": 1,
    "view": ".flow/view",
    "recent_tag_count": 15,
    "extensions": [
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
    ],
}

DEFAULT_TAGS = {"version": 1, "tags": {}}

NOT_A_REPOSITORY = "Not in image repository. Create one with flow init.\n"


def run_flow(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(FLOW), *args],
        cwd=cwd,
        capture_output=True,
        text=True,
    )


@pytest.fixture
def repository(tmp_path: Path) -> Path:
    root = tmp_path / "photos"
    result = run_flow(tmp_path, "init", str(root))
    assert result.returncode == 0, result.stderr
    return root


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def tag_directory(repository: Path, tag: str) -> Path:
    return find_repository(repository).view_root / "t" / tag


def recent_directory(repository: Path, tag: str) -> Path:
    return find_repository(repository).view_root / "recent" / tag


def recent_names(repository: Path) -> list[str]:
    root = find_repository(repository).view_root / "recent"
    return sorted(entry.name for entry in root.iterdir())


def recent_order(repository: Path) -> list[str]:
    found = find_repository(repository)
    return found.tags.recent(found.config.recent_tag_count)


def set_config(root: Path, **values: object) -> None:
    path = root / ".flow" / "config.json"
    config = read_json(path)
    config.update(values)
    path.write_text(json.dumps(config), encoding="utf-8")


def set_recent_tag_count(repository: Path, count: int) -> None:
    set_config(repository, recent_tag_count=count)


def link_targets(directory: Path) -> dict[str, str]:
    return {
        entry.name: os.readlink(entry)
        for entry in directory.iterdir()
        if entry.is_symlink()
    }


def render(repository: Path) -> None:
    render_view(find_repository(repository))


def make_image(root: Path, relative: str) -> Path:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"image")
    return path


def tag_store_data(root: Path) -> dict:
    return read_json(root / ".flow" / "tags.json")


def write_tag_store(root: Path, tags: dict[str, int | Tag]) -> None:
    """Write a tag store, with either an image count or an explicit Tag."""
    entries = {}
    for name, value in tags.items():
        tag = (
            Tag(images=[f"image-{index}.jpg" for index in range(value)])
            if isinstance(value, int)
            else value
        )
        entries[name] = {
            "applied_at": tag.applied_at,
            "images": sorted(tag.images),
        }
    data = {"version": TAGS_VERSION, "tags": entries}
    (root / ".flow" / "tags.json").write_text(
        json.dumps(data, indent=2) + "\n", encoding="utf-8"
    )
