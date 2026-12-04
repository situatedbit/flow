import json
import subprocess
import sys
from pathlib import Path

import pytest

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


def make_image(root: Path, relative: str) -> Path:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"image")
    return path


def tag_store_data(root: Path) -> dict:
    return read_json(root / ".flow" / "tags.json")


def write_tag_store(root: Path, tags: dict[str, int]) -> None:
    data = {
        "version": 1,
        "tags": {
            name: {
                "applied_at": None,
                "images": [f"image-{index}.jpg" for index in range(count)],
            }
            for name, count in tags.items()
        },
    }
    (root / ".flow" / "tags.json").write_text(
        json.dumps(data, indent=2) + "\n", encoding="utf-8"
    )
