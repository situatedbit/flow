import os
from pathlib import Path

from conftest import (
    make_image,
    read_json,
    render,
    run_flow,
    set_config,
    write_tag_store,
)

from flow.images import discover_images
from flow.repository import find_repository


def test_the_default_view_root_is_inside_the_repository(
    repository: Path,
) -> None:
    make_image(repository, "photo.jpg")
    assert run_flow(repository, "tag", "trees", "photo.jpg").returncode == 0

    render(repository)

    assert (repository / ".flow" / "view" / "t" / "trees" / "photo.jpg").is_symlink()
    assert not (repository / ".flow" / "view" / ".flow-view").exists()


def test_an_external_view_root_renders_absolute_links_and_a_pointer(
    tmp_path: Path,
) -> None:
    root = tmp_path / "photos"
    assert run_flow(tmp_path, "init", str(root)).returncode == 0
    image = make_image(root, "sub/photo.jpg")
    view = tmp_path / "rendered"
    set_config(root, view=str(view))
    assert run_flow(root, "tag", "trees", "sub/photo.jpg").returncode == 0

    render(root)

    link = view / "t" / "trees" / "photo.jpg"
    assert os.readlink(link) == str(image.resolve())
    assert link.resolve() == image.resolve()
    assert read_json(view / ".flow-view") == {"repository": str(root.resolve())}


def test_rendering_restores_a_deleted_external_pointer(tmp_path: Path) -> None:
    root = tmp_path / "photos"
    assert run_flow(tmp_path, "init", str(root)).returncode == 0
    view = tmp_path / "rendered"
    set_config(root, view=str(view))
    render(root)
    pointer = view / ".flow-view"
    assert pointer.is_file()
    pointer.unlink()

    render(root)

    assert read_json(pointer) == {"repository": str(root.resolve())}


def test_rendering_removes_a_stale_pointer_from_a_repository_local_view(
    repository: Path,
) -> None:
    set_config(repository, view="rendered")
    view = repository / "rendered"
    view.mkdir()
    pointer = view / ".flow-view"
    pointer.write_text('{"repository": "/elsewhere"}\n', encoding="utf-8")

    render(repository)

    assert not pointer.exists()
    assert not pointer.is_symlink()


def test_a_relative_view_root_inside_the_repository_renders_without_a_pointer(
    repository: Path,
) -> None:
    make_image(repository, "photo.jpg")
    set_config(repository, view="rendered")
    assert run_flow(repository, "tag", "trees", "photo.jpg").returncode == 0

    render(repository)

    link = repository / "rendered" / "t" / "trees" / "photo.jpg"
    assert link.is_symlink()
    assert not (repository / "rendered" / ".flow-view").exists()


def test_a_view_root_inside_the_repository_is_excluded_from_discovery(
    repository: Path,
) -> None:
    set_config(repository, view="rendered")
    make_image(repository, "rendered/stray.jpg")
    make_image(repository, "photo.jpg")

    found = discover_images(find_repository(repository))

    assert found == ["photo.jpg"]


def test_a_view_root_that_contains_the_repository_is_rejected(
    repository: Path,
) -> None:
    set_config(repository, view=str(repository.parent))

    result = run_flow(repository, "tags")

    assert result.returncode == 1
    assert "must not be a parent of the repository root" in result.stderr


def test_commands_run_from_inside_an_external_view_find_the_repository(
    tmp_path: Path,
) -> None:
    root = tmp_path / "photos"
    assert run_flow(tmp_path, "init", str(root)).returncode == 0
    write_tag_store(root, {"external": 5})
    view = tmp_path / "rendered"
    set_config(root, view=str(view))
    render(root)
    inside = view / "t" / "external"

    result = run_flow(inside, "tags")

    assert result.returncode == 0, result.stderr
    assert result.stdout == "external\t5\n"
