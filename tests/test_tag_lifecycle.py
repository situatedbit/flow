import json
import os
from pathlib import Path

from conftest import (
    make_image,
    read_json,
    run_flow,
    tag_store_data,
    write_tag_store,
)

from flow.repository import find_repository
from flow.tagstore import Tag
from flow.view import render_view


def tag_directory(repository: Path, tag: str) -> Path:
    return repository / ".flow" / "view" / "t" / tag


def recent_directory(repository: Path, tag: str) -> Path:
    return repository / ".flow" / "view" / "recent" / tag


def link_targets(directory: Path) -> dict[str, str]:
    return {
        entry.name: os.readlink(entry)
        for entry in directory.iterdir()
        if entry.is_symlink()
    }


def render(repository: Path) -> None:
    render_view(find_repository(repository))


def recent_order(repository: Path) -> list[str]:
    found = find_repository(repository)
    return found.tags.recent(found.config.recent_tag_count)


def set_recent_tag_count(repository: Path, count: int) -> None:
    path = repository / ".flow" / "config.json"
    config = read_json(path)
    config["recent_tag_count"] = count
    path.write_text(json.dumps(config), encoding="utf-8")


def tags_of(repository: Path) -> dict:
    return tag_store_data(repository)["tags"]


def test_rename_moves_memberships_and_recency_without_touching_the_view(
    repository: Path,
) -> None:
    write_tag_store(
        repository,
        {"trees": Tag("2020-01-02T00:00:00Z", ["a.jpg", "sub/b.jpg"])},
    )
    render(repository)
    links = link_targets(tag_directory(repository, "trees"))

    result = run_flow(repository, "tag", "--rename", "Trees", "Shrubs")

    assert result.returncode == 0, result.stderr
    assert tags_of(repository) == {
        "shrubs": {
            "applied_at": "2020-01-02T00:00:00Z",
            "images": ["a.jpg", "sub/b.jpg"],
        }
    }
    assert link_targets(tag_directory(repository, "trees")) == links
    assert link_targets(recent_directory(repository, "trees")) == links
    assert not tag_directory(repository, "shrubs").exists()
    assert not recent_directory(repository, "shrubs").exists()

    render(repository)

    assert not tag_directory(repository, "trees").exists()
    assert link_targets(tag_directory(repository, "shrubs")) == links
    assert not recent_directory(repository, "trees").exists()
    assert link_targets(recent_directory(repository, "shrubs")) == links


def test_rename_keeps_the_tag_in_its_place_in_recent_after_sync(
    repository: Path,
) -> None:
    write_tag_store(
        repository,
        {
            "older": Tag("2020-01-01T00:00:00Z"),
            "renamed": Tag("2020-01-02T00:00:00Z"),
        },
    )
    render(repository)
    assert recent_order(repository) == ["renamed", "older"]

    result = run_flow(repository, "tag", "--rename", "renamed", "current")

    assert result.returncode == 0, result.stderr
    assert recent_order(repository) == ["current", "older"]
    assert recent_directory(repository, "renamed").is_dir()
    assert not recent_directory(repository, "current").exists()

    render(repository)

    recent_root = repository / ".flow" / "view" / "recent"
    assert sorted(entry.name for entry in recent_root.iterdir()) == [
        "current",
        "older",
    ]


def test_rename_fails_for_a_missing_tag_and_leaves_everything_unchanged(
    repository: Path,
) -> None:
    make_image(repository, "photo.jpg")
    assert run_flow(repository, "tag", "trees", "photo.jpg").returncode == 0
    render(repository)
    before = tag_store_data(repository)
    links = link_targets(tag_directory(repository, "trees"))

    result = run_flow(repository, "tag", "--rename", "missing", "trees")

    assert result.returncode == 1
    assert "missing" in result.stderr
    assert tag_store_data(repository) == before
    assert link_targets(tag_directory(repository, "trees")) == links
    assert not tag_directory(repository, "missing").exists()


def test_rename_fails_when_the_new_name_exists_and_leaves_both_tags_alone(
    repository: Path,
) -> None:
    make_image(repository, "trees.jpg")
    make_image(repository, "abstract.jpg")
    assert run_flow(repository, "tag", "trees", "trees.jpg").returncode == 0
    assert (
        run_flow(repository, "tag", "abstract", "abstract.jpg").returncode == 0
    )
    render(repository)
    before = tag_store_data(repository)
    trees_links = link_targets(tag_directory(repository, "trees"))
    abstract_links = link_targets(tag_directory(repository, "abstract"))

    result = run_flow(repository, "tag", "--rename", "trees", "abstract")

    assert result.returncode == 1
    assert "abstract" in result.stderr
    assert tag_store_data(repository) == before
    assert link_targets(tag_directory(repository, "trees")) == trees_links
    assert (
        link_targets(tag_directory(repository, "abstract")) == abstract_links
    )


def test_delete_removes_the_tag_and_memberships_without_touching_the_view(
    repository: Path,
) -> None:
    make_image(repository, "trees.jpg")
    make_image(repository, "abstract.jpg")
    assert run_flow(repository, "tag", "trees", "trees.jpg").returncode == 0
    assert (
        run_flow(repository, "tag", "abstract", "abstract.jpg").returncode == 0
    )
    render(repository)
    links = link_targets(tag_directory(repository, "trees"))

    result = run_flow(repository, "tag", "--delete", "  TREES  ")

    assert result.returncode == 0, result.stderr
    assert list(tags_of(repository)) == ["abstract"]
    assert link_targets(tag_directory(repository, "trees")) == links
    assert recent_directory(repository, "trees").is_dir()
    assert tag_directory(repository, "abstract").is_dir()

    render(repository)

    assert not tag_directory(repository, "trees").exists()
    assert not recent_directory(repository, "trees").exists()
    assert tag_directory(repository, "abstract").is_dir()
    assert recent_directory(repository, "abstract").is_dir()


def test_delete_fails_for_a_missing_tag_and_leaves_the_view_unchanged(
    repository: Path,
) -> None:
    make_image(repository, "photo.jpg")
    assert run_flow(repository, "tag", "trees", "photo.jpg").returncode == 0
    render(repository)
    before = tag_store_data(repository)
    links = link_targets(tag_directory(repository, "trees"))

    result = run_flow(repository, "tag", "--delete", "missing")

    assert result.returncode == 1
    assert "missing" in result.stderr
    assert tag_store_data(repository) == before
    assert link_targets(tag_directory(repository, "trees")) == links
    assert recent_directory(repository, "trees").is_dir()


def test_rename_rejects_an_invalid_new_name_without_changing_the_store(
    repository: Path,
) -> None:
    write_tag_store(repository, {"trees": Tag()})
    render(repository)
    before = tag_store_data(repository)

    result = run_flow(repository, "tag", "--rename", "trees", "trees/maple")

    assert result.returncode == 1
    assert "trees/maple" in result.stderr
    assert tag_store_data(repository) == before
    assert tag_directory(repository, "trees").is_dir()


def test_lifecycle_modes_reject_extra_arguments_without_changing_the_store(
    repository: Path,
) -> None:
    write_tag_store(repository, {"trees": Tag()})
    before = tag_store_data(repository)

    rename = run_flow(
        repository, "tag", "--rename", "trees", "shrubs", "photo.jpg"
    )
    delete = run_flow(repository, "tag", "--delete", "trees", "photo.jpg")

    assert rename.returncode == 1
    assert delete.returncode == 1
    assert tag_store_data(repository) == before


def test_empty_tags_remain_valid_through_rename_and_delete(
    repository: Path,
) -> None:
    write_tag_store(repository, {"trees": Tag()})
    render(repository)
    assert tag_directory(repository, "trees").is_dir()

    result = run_flow(repository, "tag", "--rename", "trees", "shrubs")

    assert result.returncode == 0, result.stderr
    assert list(tags_of(repository)) == ["shrubs"]
    assert tags_of(repository)["shrubs"]["images"] == []
    assert tag_directory(repository, "trees").is_dir()
    assert not tag_directory(repository, "shrubs").exists()

    render(repository)

    assert tag_directory(repository, "shrubs").is_dir()
    assert list(tag_directory(repository, "shrubs").iterdir()) == []
    assert not tag_directory(repository, "trees").exists()

    result = run_flow(repository, "tag", "--delete", "  SHRUBS  ")

    assert result.returncode == 0, result.stderr
    assert tags_of(repository) == {}
    assert tag_directory(repository, "shrubs").is_dir()

    render(repository)

    assert not tag_directory(repository, "shrubs").exists()


def test_lifecycle_commands_do_not_render_the_view(repository: Path) -> None:
    write_tag_store(repository, {"trees": Tag()})

    result = run_flow(repository, "tag", "--rename", "trees", "shrubs")

    assert result.returncode == 0, result.stderr
    assert list(tags_of(repository)) == ["shrubs"]
    assert not (repository / ".flow" / "view" / "t").exists()
    assert not (repository / ".flow" / "view" / "recent").exists()

    result = run_flow(repository, "tag", "--delete", "shrubs")

    assert result.returncode == 0, result.stderr
    assert tags_of(repository) == {}
    assert not (repository / ".flow" / "view" / "t").exists()
    assert not (repository / ".flow" / "view" / "recent").exists()


def test_sync_after_delete_promotes_the_next_recent_tag(
    repository: Path,
) -> None:
    write_tag_store(
        repository,
        {
            "older": Tag("2020-01-01T00:00:00Z"),
            "middle": Tag("2020-01-02T00:00:00Z"),
            "newest": Tag("2020-01-03T00:00:00Z"),
        },
    )
    set_recent_tag_count(repository, 2)
    render(repository)
    assert recent_order(repository) == ["newest", "middle"]

    result = run_flow(repository, "tag", "--delete", "newest")

    assert result.returncode == 0, result.stderr
    assert recent_order(repository) == ["middle", "older"]
    assert recent_directory(repository, "newest").is_dir()

    render(repository)

    recent_root = repository / ".flow" / "view" / "recent"
    assert sorted(entry.name for entry in recent_root.iterdir()) == [
        "middle",
        "older",
    ]
