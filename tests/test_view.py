import json
import os
import shutil
import stat
from pathlib import Path

import pytest

from conftest import (
    make_image,
    read_json,
    run_flow,
    tag_store_data,
    write_tag_store,
)

from flow.repository import find_repository
from flow.tagstore import Tag
from flow.view import assign_link_names, render_view


def tag_directory(repository: Path, tag: str) -> Path:
    return repository / ".flow" / "view" / "t" / tag


def recent_directory(repository: Path, tag: str) -> Path:
    return repository / ".flow" / "view" / "recent" / tag


def recent_names(repository: Path) -> list[str]:
    root = repository / ".flow" / "view" / "recent"
    return sorted(entry.name for entry in root.iterdir())


def recent_order(repository: Path) -> list[str]:
    found = find_repository(repository)
    return found.tags.recent(found.config.recent_tag_count)


def set_recent_tag_count(repository: Path, count: int) -> None:
    path = repository / ".flow" / "config.json"
    config = read_json(path)
    config["recent_tag_count"] = count
    path.write_text(json.dumps(config), encoding="utf-8")


def link_targets(directory: Path) -> dict[str, str]:
    return {
        entry.name: os.readlink(entry)
        for entry in directory.iterdir()
        if entry.is_symlink()
    }


def render(repository: Path) -> None:
    render_view(find_repository(repository))


def test_tag_and_untag_do_not_render_the_view(repository: Path) -> None:
    make_image(repository, "photo.jpg")

    result = run_flow(repository, "tag", "trees", "photo.jpg")

    assert result.returncode == 0, result.stderr
    assert not (repository / ".flow" / "view" / "t").exists()

    render(repository)
    link = tag_directory(repository, "trees") / "photo.jpg"
    assert link.is_symlink()

    result = run_flow(repository, "untag", "trees", "photo.jpg")

    assert result.returncode == 0, result.stderr
    assert link.is_symlink()

    render(repository)
    assert not link.exists()
    assert tag_directory(repository, "trees").is_dir()


def test_rendering_creates_a_symlink_to_the_absolute_real_path(
    repository: Path,
) -> None:
    image = make_image(repository, "sub/photo.jpg")
    assert run_flow(repository, "tag", "trees", "sub/photo.jpg").returncode == 0

    render(repository)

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

    render(repository)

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
    render(repository)

    result = run_flow(repository, "untag", "trees", "a.jpg", "b.jpg")

    assert result.returncode == 0, result.stderr
    render(repository)
    directory = tag_directory(repository, "trees")
    assert directory.is_dir()
    assert list(directory.iterdir()) == []


def test_untag_removes_only_the_affected_links(repository: Path) -> None:
    make_image(repository, "a.jpg")
    make_image(repository, "b.jpg")
    assert run_flow(repository, "tag", "trees", "a.jpg", "b.jpg").returncode == 0
    render(repository)

    result = run_flow(repository, "untag", "trees", "a.jpg")

    assert result.returncode == 0, result.stderr
    render(repository)
    directory = tag_directory(repository, "trees")
    assert sorted(entry.name for entry in directory.iterdir()) == ["b.jpg"]


def test_unique_basenames_keep_their_basename(repository: Path) -> None:
    make_image(repository, "a/photo.jpg")
    make_image(repository, "b/other.jpg")

    result = run_flow(
        repository, "tag", "trees", "a/photo.jpg", "b/other.jpg"
    )

    assert result.returncode == 0, result.stderr
    render(repository)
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
    render(repository)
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
    render(repository)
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
    render(repository)

    assert run_flow(repository, "untag", "trees", "b/photo.jpg").returncode == 0
    render(repository)
    directory = tag_directory(repository, "trees")
    assert link_targets(directory) == {
        "photo.jpg": str(root_image.resolve()),
        "a-photo.jpg": str(a_image.resolve()),
    }

    assert run_flow(repository, "untag", "trees", "a/photo.jpg").returncode == 0
    render(repository)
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
    render(repository)
    first = link_targets(tag_directory(repository, "trees"))

    shutil.rmtree(tag_directory(repository, "trees"))
    render(repository)

    assert link_targets(tag_directory(repository, "trees")) == first


def test_removing_or_moving_a_link_does_not_change_the_tag_store(
    repository: Path,
) -> None:
    make_image(repository, "photo.jpg")
    assert run_flow(repository, "tag", "trees", "photo.jpg").returncode == 0
    render(repository)
    before = tag_store_data(repository)
    link = tag_directory(repository, "trees") / "photo.jpg"

    link.unlink()
    assert tag_store_data(repository) == before

    link.symlink_to(repository / "photo.jpg")
    link.rename(link.with_name("moved.jpg"))
    assert tag_store_data(repository) == before


def test_unrelated_forms_appear_under_the_sidecars_directory(
    repository: Path,
) -> None:
    original = make_image(repository, "2019/2019-07-04a-001.jpg")
    sidecar = make_image(repository, "2019/2019-07-04a-001.tif")
    result = run_flow(
        repository, "tag", "trees", "2019/2019-07-04a-001.jpg"
    )
    assert result.returncode == 0, result.stderr

    render(repository)

    directory = tag_directory(repository, "trees")
    assert link_targets(directory) == {
        "2019-07-04a-001.jpg": str(original.resolve()),
    }
    assert link_targets(directory / "sidecars") == {
        "2019-07-04a-001.tif": str(sidecar.resolve()),
    }


def test_a_multi_part_extension_is_discovered_as_a_sidecar(
    repository: Path,
) -> None:
    original = make_image(repository, "2019/2019-07-04a-001.jpg")
    sidecar = make_image(repository, "2019/2019-07-04a-001.foo.jpg")
    result = run_flow(
        repository, "tag", "trees", "2019/2019-07-04a-001.jpg"
    )
    assert result.returncode == 0, result.stderr

    render(repository)

    directory = tag_directory(repository, "trees")
    assert link_targets(directory) == {
        "2019-07-04a-001.jpg": str(original.resolve()),
    }
    assert link_targets(directory / "sidecars") == {
        "2019-07-04a-001.foo.jpg": str(sidecar.resolve()),
    }


def test_sidecars_directory_is_absent_without_related_forms(
    repository: Path,
) -> None:
    make_image(repository, "a/photo.jpg")
    make_image(repository, "b/photo.jpg")
    result = run_flow(
        repository, "tag", "trees", "a/photo.jpg", "b/photo.jpg"
    )
    assert result.returncode == 0, result.stderr

    render(repository)

    assert not (tag_directory(repository, "trees") / "sidecars").exists()


def test_sidecars_do_not_cross_directories(repository: Path) -> None:
    make_image(repository, "a/2019-07-04a-001.jpg")
    make_image(repository, "b/2019-07-04a-001.tif")
    result = run_flow(
        repository, "tag", "trees", "a/2019-07-04a-001.jpg"
    )
    assert result.returncode == 0, result.stderr

    render(repository)

    assert not (tag_directory(repository, "trees") / "sidecars").exists()


def test_metadata_files_are_never_sidecars(repository: Path) -> None:
    make_image(repository, "2019/2019-07-04a-001.jpg")
    make_image(repository, "2019/2019-07-04a-001.xmp")
    make_image(repository, "2019/2019-07-04a-001.json")
    result = run_flow(
        repository, "tag", "trees", "2019/2019-07-04a-001.jpg"
    )
    assert result.returncode == 0, result.stderr

    render(repository)

    assert not (tag_directory(repository, "trees") / "sidecars").exists()


def test_tagging_a_sidecar_removes_it_from_sidecars(repository: Path) -> None:
    original = make_image(repository, "2019/2019-07-04a-001.jpg")
    sidecar = make_image(repository, "2019/2019-07-04a-001.tif")
    result = run_flow(
        repository, "tag", "trees", "2019/2019-07-04a-001.jpg"
    )
    assert result.returncode == 0, result.stderr
    render(repository)
    assert (tag_directory(repository, "trees") / "sidecars").is_dir()

    result = run_flow(
        repository, "tag", "trees", "2019/2019-07-04a-001.tif"
    )
    assert result.returncode == 0, result.stderr
    render(repository)

    directory = tag_directory(repository, "trees")
    assert link_targets(directory) == {
        "2019-07-04a-001.jpg": str(original.resolve()),
        "2019-07-04a-001.tif": str(sidecar.resolve()),
    }
    assert not (directory / "sidecars").exists()


def test_tags_bind_to_individual_images_not_reference_paths(
    repository: Path,
) -> None:
    original = make_image(repository, "2019/2019-07-04a-001.jpg")
    sidecar = make_image(repository, "2019/2019-07-04a-001.tif")
    result = run_flow(
        repository, "tag", "trees", "2019/2019-07-04a-001.jpg"
    )
    assert result.returncode == 0, result.stderr
    result = run_flow(
        repository, "tag", "abstract", "2019/2019-07-04a-001.tif"
    )
    assert result.returncode == 0, result.stderr

    render(repository)

    trees = tag_directory(repository, "trees")
    abstract = tag_directory(repository, "abstract")
    assert link_targets(trees) == {
        "2019-07-04a-001.jpg": str(original.resolve()),
    }
    assert link_targets(trees / "sidecars") == {
        "2019-07-04a-001.tif": str(sidecar.resolve()),
    }
    assert link_targets(abstract) == {
        "2019-07-04a-001.tif": str(sidecar.resolve()),
    }
    assert link_targets(abstract / "sidecars") == {
        "2019-07-04a-001.jpg": str(original.resolve()),
    }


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


def test_recent_contains_only_applied_tags_within_the_limit(
    repository: Path,
) -> None:
    write_tag_store(
        repository,
        {
            "older": Tag("2020-01-01T00:00:00Z"),
            "middle": Tag("2020-01-02T00:00:00Z"),
            "newer": Tag("2020-01-03T00:00:00Z"),
            "never-applied": Tag(),
        },
    )
    set_recent_tag_count(repository, 2)

    render(repository)

    assert recent_names(repository) == ["middle", "newer"]


def test_recent_orders_newest_first_and_breaks_ties_by_name(
    repository: Path,
) -> None:
    write_tag_store(
        repository,
        {
            "newest": Tag("2020-01-04T00:00:00Z"),
            "b-tie": Tag("2020-01-02T00:00:00Z"),
            "a-tie": Tag("2020-01-02T00:00:00Z"),
            "oldest": Tag("2020-01-01T00:00:00Z"),
        },
    )

    assert recent_order(repository) == ["newest", "a-tie", "b-tie", "oldest"]


def test_recent_compares_parsed_instants_not_timestamp_strings(
    repository: Path,
) -> None:
    write_tag_store(
        repository,
        {
            "fractional": Tag("2020-01-02T00:00:00.500Z"),
            "offset": Tag("2020-01-01T23:00:00-01:00"),
            "utc": Tag("2020-01-02T00:00:00Z"),
        },
    )

    assert recent_order(repository) == ["fractional", "offset", "utc"]


def test_changing_recent_tag_count_changes_the_rendered_set(
    repository: Path,
) -> None:
    write_tag_store(
        repository,
        {
            "older": Tag("2020-01-01T00:00:00Z"),
            "middle": Tag("2020-01-02T00:00:00Z"),
            "newer": Tag("2020-01-03T00:00:00Z"),
        },
    )
    set_recent_tag_count(repository, 3)
    render(repository)
    assert recent_names(repository) == ["middle", "newer", "older"]

    set_recent_tag_count(repository, 1)
    render(repository)

    assert recent_names(repository) == ["newer"]
    assert not recent_directory(repository, "middle").exists()
    assert not recent_directory(repository, "older").exists()


def test_an_empty_tag_with_a_past_application_remains_eligible(
    repository: Path,
) -> None:
    write_tag_store(
        repository,
        {
            "retired": Tag("2020-01-01T00:00:00Z"),
            "current": Tag("2020-01-02T00:00:00Z"),
        },
    )
    set_recent_tag_count(repository, 2)

    render(repository)

    assert recent_names(repository) == ["current", "retired"]
    assert list(recent_directory(repository, "retired").iterdir()) == []


def test_recent_directories_mirror_tag_links_and_sidecars(
    repository: Path,
) -> None:
    root_image = make_image(repository, "photo.jpg")
    a_image = make_image(repository, "a/photo.jpg")
    sidecar = make_image(repository, "a/photo.tif")
    write_tag_store(
        repository,
        {
            "trees": Tag(
                "2020-01-01T00:00:00Z",
                ["photo.jpg", "a/photo.jpg"],
            ),
        },
    )

    render(repository)

    trees = tag_directory(repository, "trees")
    recent = recent_directory(repository, "trees")
    assert link_targets(recent) == link_targets(trees) == {
        "photo.jpg": str(root_image.resolve()),
        "a-photo.jpg": str(a_image.resolve()),
    }
    assert link_targets(recent / "sidecars") == {
        "photo.tif": str(sidecar.resolve()),
    }


def test_a_new_membership_updates_recent_but_reapplying_does_not(
    repository: Path,
) -> None:
    make_image(repository, "trees.jpg")
    make_image(repository, "abstract.jpg")
    make_image(repository, "new.jpg")
    assert run_flow(repository, "tag", "trees", "trees.jpg").returncode == 0
    assert run_flow(repository, "tag", "abstract", "abstract.jpg").returncode == 0
    store_path = repository / ".flow" / "tags.json"
    store = read_json(store_path)
    store["tags"]["trees"]["applied_at"] = "2000-01-01T00:00:00Z"
    store["tags"]["abstract"]["applied_at"] = "2000-01-02T00:00:00Z"
    store_path.write_text(json.dumps(store), encoding="utf-8")
    render(repository)
    assert recent_order(repository) == ["abstract", "trees"]

    result = run_flow(repository, "tag", "trees", "trees.jpg")

    assert result.returncode == 0, result.stderr
    render(repository)
    assert recent_order(repository) == ["abstract", "trees"]

    result = run_flow(repository, "tag", "trees", "new.jpg")

    assert result.returncode == 0, result.stderr
    render(repository)
    assert recent_order(repository) == ["trees", "abstract"]
