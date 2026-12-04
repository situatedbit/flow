import json
from pathlib import Path

from conftest import run_flow

from flow.images import discover_images
from flow.repository import find_repository


def test_discovery_skips_hidden_metadata_and_view_root(tmp_path: Path) -> None:
    root = tmp_path / "photos"
    assert run_flow(tmp_path, "init", str(root)).returncode == 0

    (root / "photo.jpg").write_bytes(b"image")
    (root / "another.JPG").write_bytes(b"image")
    (root / "sub").mkdir()
    (root / "sub" / "deep.png").write_bytes(b"image")
    (root / "notes.txt").write_bytes(b"text")
    (root / "noext").write_bytes(b"text")
    (root / ".hidden.jpg").write_bytes(b"image")
    (root / ".hidden").mkdir()
    (root / ".hidden" / "secret.jpg").write_bytes(b"image")
    (root / "a.jpg.tif").write_bytes(b"image")
    (root / "b.foo.jpg").write_bytes(b"image")
    (root / ".flow" / "view" / "t" / "tag").mkdir(parents=True)
    (root / ".flow" / "view" / "t" / "tag" / "photo.jpg").symlink_to(
        root / "photo.jpg"
    )
    (root / ".flow" / "cache.jpg").write_bytes(b"image")

    repository = find_repository(root)

    assert discover_images(repository) == [
        "a.jpg.tif",
        "another.JPG",
        "b.foo.jpg",
        "photo.jpg",
        "sub/deep.png",
    ]


def test_discovery_skips_a_configured_view_root_inside_the_repository(
    tmp_path: Path,
) -> None:
    root = tmp_path / "photos"
    assert run_flow(tmp_path, "init", str(root)).returncode == 0
    config_path = root / ".flow" / "config.json"
    config = json.loads(config_path.read_text(encoding="utf-8"))
    config["view"] = "rendered"
    config_path.write_text(json.dumps(config), encoding="utf-8")

    (root / "photo.jpg").write_bytes(b"image")
    (root / "rendered" / "t" / "tag").mkdir(parents=True)
    (root / "rendered" / "t" / "tag" / "photo.jpg").symlink_to(root / "photo.jpg")

    repository = find_repository(root)

    assert discover_images(repository) == ["photo.jpg"]
