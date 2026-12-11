import os
import subprocess
from pathlib import Path

from conftest import (
    make_image,
    read_json,
    recent_directory,
    run_flow,
    set_config,
    tag_directory,
)


def sync(repository: Path) -> subprocess.CompletedProcess[str]:
    result = run_flow(repository, "sync")
    assert result.returncode == 0, result.stderr
    return result


def snapshot(root: Path) -> dict[str, tuple]:
    entries: dict[str, tuple] = {}
    for path in sorted(root.rglob("*")):
        if not path.exists() and not path.is_symlink():
            continue
        relative = path.relative_to(root).as_posix()
        if path.is_symlink():
            entries[relative] = ("link", os.readlink(path))
        elif path.is_dir():
            entries[relative] = ("directory",)
        else:
            entries[relative] = ("file", path.read_bytes())
    return entries


def test_sync_restores_a_deleted_link(repository: Path) -> None:
    image = make_image(repository, "sub/photo.jpg")
    assert run_flow(repository, "tag", "trees", "sub/photo.jpg").returncode == 0

    first = sync(repository)
    link = tag_directory(repository, "trees") / "photo.jpg"
    assert link.is_symlink()
    assert first.stdout

    link.unlink()
    result = sync(repository)

    assert link.is_symlink()
    assert os.readlink(link) == str(image.resolve())
    assert "created link t/trees/photo.jpg" in result.stdout


def test_sync_restores_moved_and_incorrect_links(repository: Path) -> None:
    image = make_image(repository, "sub/photo.jpg")
    other = make_image(repository, "other.jpg")
    assert run_flow(repository, "tag", "trees", "sub/photo.jpg").returncode == 0
    sync(repository)
    directory = tag_directory(repository, "trees")
    link = directory / "photo.jpg"

    link.rename(directory / "moved.jpg")
    sync(repository)

    assert sorted(entry.name for entry in directory.iterdir()) == ["photo.jpg"]
    assert os.readlink(link) == str(image.resolve())

    link.unlink()
    link.symlink_to(other.resolve())
    result = sync(repository)

    assert os.readlink(link) == str(image.resolve())
    assert "repaired link t/trees/photo.jpg" in result.stdout


def test_sync_removes_tag_directories_absent_from_the_store(
    repository: Path,
) -> None:
    make_image(repository, "a.jpg")
    assert run_flow(repository, "tag", "trees", "a.jpg").returncode == 0
    sync(repository)
    retired = tag_directory(repository, "trees")
    assert retired.is_dir()

    assert run_flow(repository, "tag", "--delete", "trees").returncode == 0
    assert retired.is_dir()

    result = sync(repository)

    assert not retired.exists()
    assert "removed t/trees" in result.stdout


def test_sync_removes_a_stray_tag_directory_with_its_contents(
    repository: Path,
) -> None:
    stray = repository / ".flow" / "view" / "t" / "retired"
    stray.mkdir(parents=True)
    (stray / "stray.jpg").write_bytes(b"stray")

    result = sync(repository)

    assert not stray.exists()
    assert "removed t/retired" in result.stdout


def test_sync_reconciles_a_renamed_tag(repository: Path) -> None:
    image = make_image(repository, "photo.jpg")
    assert run_flow(repository, "tag", "trees", "photo.jpg").returncode == 0
    sync(repository)
    assert (tag_directory(repository, "trees") / "photo.jpg").is_symlink()

    assert (
        run_flow(repository, "tag", "--rename", "trees", "foliage").returncode == 0
    )
    sync(repository)

    assert not tag_directory(repository, "trees").exists()
    assert os.readlink(tag_directory(repository, "foliage") / "photo.jpg") == str(
        image.resolve()
    )
    assert not recent_directory(repository, "trees").exists()
    assert (recent_directory(repository, "foliage") / "photo.jpg").is_symlink()


def test_sync_removes_links_left_by_a_model_edit(repository: Path) -> None:
    kept = make_image(repository, "kept.jpg")
    removed = make_image(repository, "removed.jpg")
    assert (
        run_flow(repository, "tag", "trees", "kept.jpg", "removed.jpg").returncode
        == 0
    )
    sync(repository)
    directory = tag_directory(repository, "trees")

    assert run_flow(repository, "untag", "trees", "removed.jpg").returncode == 0
    assert (directory / "removed.jpg").is_symlink()

    sync(repository)

    assert directory.is_dir()
    assert os.readlink(directory / "kept.jpg") == str(kept.resolve())
    assert not (directory / "removed.jpg").exists()


def test_sync_restores_a_missing_or_stale_external_pointer(
    tmp_path: Path,
) -> None:
    root = tmp_path / "photos"
    assert run_flow(tmp_path, "init", str(root)).returncode == 0
    view = tmp_path / "rendered"
    set_config(root, view=str(view))
    sync(root)
    pointer = view / ".flow-view"
    assert read_json(pointer) == {"repository": str(root.resolve())}

    pointer.unlink()
    result = sync(root)

    assert read_json(pointer) == {"repository": str(root.resolve())}
    assert "restored pointer .flow-view" in result.stdout

    pointer.write_text('{"repository": "/elsewhere"}\n', encoding="utf-8")
    result = sync(root)

    assert read_json(pointer) == {"repository": str(root.resolve())}
    assert "restored pointer .flow-view" in result.stdout


def test_sync_reports_missing_images_without_editing_the_store(
    repository: Path,
) -> None:
    kept = make_image(repository, "kept.jpg")
    gone = make_image(repository, "gone.jpg")
    assert (
        run_flow(repository, "tag", "trees", "kept.jpg", "gone.jpg").returncode == 0
    )
    sync(repository)
    directory = tag_directory(repository, "trees")
    assert (directory / "gone.jpg").is_symlink()

    gone.unlink()
    store = repository / ".flow" / "tags.json"
    before = store.read_bytes()

    result = sync(repository)

    assert "Missing image: gone.jpg" in result.stderr
    assert store.read_bytes() == before
    assert not (directory / "gone.jpg").exists()
    assert os.readlink(directory / "kept.jpg") == str(kept.resolve())
    tags = run_flow(repository, "tags")
    assert tags.stdout == "trees\t2\n"


def test_sync_never_creates_a_link_to_a_missing_image(
    repository: Path,
) -> None:
    make_image(repository, "gone.jpg")
    assert run_flow(repository, "tag", "trees", "gone.jpg").returncode == 0
    (repository / "gone.jpg").unlink()

    result = sync(repository)

    assert "Missing image: gone.jpg" in result.stderr
    assert tag_directory(repository, "trees").is_dir()
    assert list(tag_directory(repository, "trees").iterdir()) == []


def test_sync_keeps_linking_a_tagged_image_whose_extension_is_no_longer_configured(
    repository: Path,
) -> None:
    image = make_image(repository, "photo.png")
    assert run_flow(repository, "tag", "trees", "photo.png").returncode == 0
    sync(repository)
    set_config(repository, extensions=["jpg"])

    result = sync(repository)

    link = tag_directory(repository, "trees") / "photo.png"
    assert os.readlink(link) == str(image.resolve())
    assert "removed" not in result.stdout


def test_sync_is_idempotent(repository: Path) -> None:
    make_image(repository, "photo.jpg")
    make_image(repository, "a/photo.jpg")
    assert (
        run_flow(
            repository, "tag", "trees", "photo.jpg", "a/photo.jpg"
        ).returncode
        == 0
    )
    first = sync(repository)
    assert first.stdout
    before = snapshot(repository / ".flow" / "view")

    second = sync(repository)

    assert second.stdout == ""
    assert second.stderr == ""
    assert snapshot(repository / ".flow" / "view") == before
