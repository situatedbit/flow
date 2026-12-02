import os
import shutil
import stat
from pathlib import Path

import pytest

from conftest import read_json, run_flow

from flow.view import assign_link_names


def make_image(root: Path, relative: str) -> Path:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"image")
    return path


def tag_directory(repository: Path, tag: str) -> Path:
    return repository / ".flow" / "view" / "t" / tag


def link_targets(directory: Path) -> dict[str, str]:
    return {
        entry.name: os.readlink(entry)
        for entry in directory.iterdir()
        if entry.is_symlink()
    }


def tag_store_data(root: Path) -> dict:
    return read_json(root / ".flow" / "tags.json")


def test_tag_creates_a_symlink_to_the_absolute_real_path(
    repository: Path,
) -> None:
    image = make_image(repository, "sub/photo.jpg")

    result = run_flow(repository, "tag", "trees", "sub/photo.jpg")

    assert result.returncode == 0, result.stderr
    link = tag_directory(repository, "trees") / "photo.jpg"
    assert stat.S_ISLNK(link.lstat().st_mode)
    assert os.readlink(link) == str(image.resolve())
    assert link.resolve() == image.resolve()


def test_view_contains_a_directory_for_every_tag(
    repository: Path,
) -> None:
    make_image(repository, "a.jpg")
    make_image(repository, "b.jpg")
    assert run_flow(repository, "tag", "trees", "a.jpg").returncode == 0
    assert run_flow(repository, "tag", "abstract", "b.jpg").returncode == 0

    tag_root = repository / ".flow" / "view" / "t"

    assert sorted(entry.name for entry in tag_root.iterdir()) == [
        "abstract",
        "trees",
    ]


def test_untag_removes_the_link_and_leaves_an_empty_tag_directory(
    repository: Path,
) -> None:
    make_image(repository, "a.jpg")
    make_image(repository, "b.jpg")
    assert run_flow(repository, "tag", "trees", "a.jpg", "b.jpg").returncode == 0

    result = run_flow(repository, "untag", "trees", "a.jpg", "b.jpg")

    assert result.returncode == 0, result.stderr
    directory = tag_directory(repository, "trees")
    assert directory.is_dir()
    assert list(directory.iterdir()) == []


def test_untag_updates_only_the_affected_links(repository: Path) -> None:
    make_image(repository, "a.jpg")
    make_image(repository, "b.jpg")
    assert run_flow(repository, "tag", "trees", "a.jpg", "b.jpg").returncode == 0

    result = run_flow(repository, "untag", "trees", "a.jpg")

    assert result.returncode == 0, result.stderr
    directory = tag_directory(repository, "trees")
    assert sorted(entry.name for entry in directory.iterdir()) == ["b.jpg"]


def test_unique_basenames_keep_their_basename(repository: Path) -> None:
    make_image(repository, "a/photo.jpg")
    make_image(repository, "b/other.jpg")

    result = run_flow(
        repository, "tag", "trees", "a/photo.jpg", "b/other.jpg"
    )

    assert result.returncode == 0, result.stderr
    assert sorted(link_targets(tag_directory(repository, "trees"))) == [
        "other.jpg",
        "photo.jpg",
    ]


def test_colliding_basenames_use_the_repository_relative_path(
    repository: Path,
) -> None:
    root_image = make_image(repository, "photo.jpg")
    a_image = make_image(repository, "a/photo.jpg")
    b_image = make_image(repository, "b/photo.jpg")

    result = run_flow(
        repository,
        "tag",
        "trees",
        "photo.jpg",
        "a/photo.jpg",
        "b/photo.jpg",
    )

    assert result.returncode == 0, result.stderr
    directory = tag_directory(repository, "trees")
    assert link_targets(directory) == {
        "photo.jpg": str(root_image.resolve()),
        "a-photo.jpg": str(a_image.resolve()),
        "b-photo.jpg": str(b_image.resolve()),
    }


def test_remaining_ties_receive_suffixes_in_sorted_path_order(
    repository: Path,
) -> None:
    root_image = make_image(repository, "a-photo.jpg")
    a_image = make_image(repository, "a/photo.jpg")
    b_image = make_image(repository, "b/photo.jpg")

    result = run_flow(
        repository,
        "tag",
        "trees",
        "a-photo.jpg",
        "a/photo.jpg",
        "b/photo.jpg",
    )

    assert result.returncode == 0, result.stderr
    assert link_targets(tag_directory(repository, "trees")) == {
        "a-photo.jpg": str(root_image.resolve()),
        "a-photo-2.jpg": str(a_image.resolve()),
        "b-photo.jpg": str(b_image.resolve()),
    }


def test_untagging_a_collision_group_restores_plain_names(
    repository: Path,
) -> None:
    root_image = make_image(repository, "photo.jpg")
    a_image = make_image(repository, "a/photo.jpg")
    make_image(repository, "b/photo.jpg")
    assert (
        run_flow(
            repository,
            "tag",
            "trees",
            "photo.jpg",
            "a/photo.jpg",
            "b/photo.jpg",
        ).returncode
        == 0
    )

    assert run_flow(repository, "untag", "trees", "b/photo.jpg").returncode == 0
    directory = tag_directory(repository, "trees")
    assert link_targets(directory) == {
        "photo.jpg": str(root_image.resolve()),
        "a-photo.jpg": str(a_image.resolve()),
    }

    assert run_flow(repository, "untag", "trees", "a/photo.jpg").returncode == 0
    assert link_targets(directory) == {
        "photo.jpg": str(root_image.resolve()),
    }


def test_collision_naming_is_deterministic_across_rebuilds(
    repository: Path,
) -> None:
    make_image(repository, "photo.jpg")
    make_image(repository, "a/photo.jpg")
    make_image(repository, "b/photo.jpg")
    assert (
        run_flow(
            repository,
            "tag",
            "trees",
            "photo.jpg",
            "a/photo.jpg",
            "b/photo.jpg",
        ).returncode
        == 0
    )
    first = link_targets(tag_directory(repository, "trees"))

    shutil.rmtree(tag_directory(repository, "trees"))
    result = run_flow(repository, "tag", "trees", "photo.jpg")

    assert result.returncode == 0, result.stderr
    assert link_targets(tag_directory(repository, "trees")) == first


def test_removing_or_moving_a_link_does_not_change_the_tag_store(
    repository: Path,
) -> None:
    make_image(repository, "photo.jpg")
    assert run_flow(repository, "tag", "trees", "photo.jpg").returncode == 0
    before = tag_store_data(repository)
    link = tag_directory(repository, "trees") / "photo.jpg"

    link.unlink()
    assert tag_store_data(repository) == before

    link.symlink_to(repository / "photo.jpg")
    link.rename(link.with_name("moved.jpg"))
    assert tag_store_data(repository) == before


@pytest.mark.parametrize(
    ("images", "expected"),
    [
        ([], {}),
        (["photo.jpg"], {"photo.jpg": "photo.jpg"}),
        (
            ["a/photo.jpg"],
            {"a/photo.jpg": "photo.jpg"},
        ),
        (
            ["a/photo.jpg", "b/photo.jpg"],
            {
                "a/photo.jpg": "a-photo.jpg",
                "b/photo.jpg": "b-photo.jpg",
            },
        ),
        (
            ["photo.jpg", "a/photo.jpg", "b/photo.jpg"],
            {
                "photo.jpg": "photo.jpg",
                "a/photo.jpg": "a-photo.jpg",
                "b/photo.jpg": "b-photo.jpg",
            },
        ),
        (
            ["a-photo.jpg", "a/photo.jpg", "b/photo.jpg"],
            {
                "a-photo.jpg": "a-photo.jpg",
                "a/photo.jpg": "a-photo-2.jpg",
                "b/photo.jpg": "b-photo.jpg",
            },
        ),
        (
            ["sub-a.jpg.tif", "sub/a.jpg.tif", "other/a.jpg.tif"],
            {
                "sub-a.jpg.tif": "sub-a.jpg.tif",
                "sub/a.jpg.tif": "sub-a-2.jpg.tif",
                "other/a.jpg.tif": "other-a.jpg.tif",
            },
        ),
    ],
)
def test_assign_link_names(images: list[str], expected: dict[str, str]) -> None:
    assert assign_link_names(images) == expected
