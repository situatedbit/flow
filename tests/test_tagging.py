import json
from pathlib import Path

from conftest import DEFAULT_TAGS, read_json, run_flow


def make_image(root: Path, relative: str) -> Path:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"image")
    return path


def tag_store_data(root: Path) -> dict:
    return read_json(root / ".flow" / "tags.json")


def tags_of(root: Path) -> dict:
    return tag_store_data(root)["tags"]


def test_tag_creates_a_tag_and_applies_it_to_an_image(
    repository: Path,
) -> None:
    make_image(repository, "photo.jpg")

    result = run_flow(repository, "tag", "trees", "photo.jpg")

    assert result.returncode == 0, result.stderr
    entry = tags_of(repository)["trees"]
    assert entry["images"] == ["photo.jpg"]
    assert entry["applied_at"].endswith("Z")


def test_tag_applies_to_several_images_in_one_call(repository: Path) -> None:
    make_image(repository, "b.jpg")
    make_image(repository, "sub/a.PNG")

    result = run_flow(repository, "tag", "trees", "b.jpg", "sub/a.PNG")

    assert result.returncode == 0, result.stderr
    assert tags_of(repository)["trees"]["images"] == ["b.jpg", "sub/a.PNG"]


def test_tag_resolves_view_links_to_the_original_image(repository: Path) -> None:
    original = make_image(repository, "sub/photo.jpg")
    link = repository / ".flow" / "view" / "t" / "trees" / "photo.jpg"
    link.parent.mkdir(parents=True)
    link.symlink_to(original)

    result = run_flow(repository, "tag", "trees", str(link))

    assert result.returncode == 0, result.stderr
    assert tags_of(repository)["trees"]["images"] == ["sub/photo.jpg"]


def test_tag_de_duplicates_repeated_paths(repository: Path) -> None:
    make_image(repository, "photo.jpg")

    result = run_flow(repository, "tag", "trees", "photo.jpg", "./photo.jpg")

    assert result.returncode == 0, result.stderr
    assert tags_of(repository)["trees"]["images"] == ["photo.jpg"]


def test_reapplying_a_membership_is_a_no_op_that_preserves_applied_at(
    repository: Path,
) -> None:
    make_image(repository, "photo.jpg")
    assert run_flow(repository, "tag", "trees", "photo.jpg").returncode == 0
    store_path = repository / ".flow" / "tags.json"
    store = read_json(store_path)
    store["tags"]["trees"]["applied_at"] = "2000-01-01T00:00:00Z"
    store_path.write_text(json.dumps(store), encoding="utf-8")

    result = run_flow(repository, "tag", "trees", "photo.jpg")

    assert result.returncode == 0, result.stderr
    assert tags_of(repository)["trees"] == {
        "applied_at": "2000-01-01T00:00:00Z",
        "images": ["photo.jpg"],
    }


def test_tag_canonicalizes_the_name(repository: Path) -> None:
    make_image(repository, "photo.jpg")

    result = run_flow(repository, "tag", "  Trees Maple ", "photo.jpg")

    assert result.returncode == 0, result.stderr
    assert list(tags_of(repository)) == ["trees-maple"]


def test_tag_rejects_an_invalid_name_without_changing_the_store(
    repository: Path,
) -> None:
    make_image(repository, "photo.jpg")

    result = run_flow(repository, "tag", "trees/maple", "photo.jpg")

    assert result.returncode == 1
    assert "tag" in result.stderr.lower()
    assert tag_store_data(repository) == DEFAULT_TAGS


def test_tag_rejects_a_path_inside_the_metadata_directory(
    repository: Path,
) -> None:
    make_image(repository, ".flow/cache.jpg")

    result = run_flow(repository, "tag", "trees", ".flow/cache.jpg")

    assert result.returncode == 1
    assert ".flow/cache.jpg" in result.stderr
    assert tag_store_data(repository) == DEFAULT_TAGS


def test_tag_rejects_a_path_inside_a_configured_view_root(
    repository: Path,
) -> None:
    config_path = repository / ".flow" / "config.json"
    config = read_json(config_path)
    config["view"] = "rendered"
    config_path.write_text(json.dumps(config), encoding="utf-8")
    make_image(repository, "rendered/stray.jpg")

    result = run_flow(repository, "tag", "trees", "rendered/stray.jpg")

    assert result.returncode == 1
    assert "rendered/stray.jpg" in result.stderr
    assert tag_store_data(repository) == DEFAULT_TAGS


def test_tag_rejects_a_path_outside_the_repository(repository: Path) -> None:
    outside = make_image(repository.parent, "outside.jpg")

    result = run_flow(repository, "tag", "trees", str(outside))

    assert result.returncode == 1
    assert str(outside) in result.stderr
    assert tag_store_data(repository) == DEFAULT_TAGS


def test_tag_rejects_a_path_with_an_unconfigured_extension(
    repository: Path,
) -> None:
    make_image(repository, "notes.txt")

    result = run_flow(repository, "tag", "trees", "notes.txt")

    assert result.returncode == 1
    assert "notes.txt" in result.stderr
    assert tag_store_data(repository) == DEFAULT_TAGS


def test_tag_rejects_a_missing_path(repository: Path) -> None:
    result = run_flow(repository, "tag", "trees", "missing.jpg")

    assert result.returncode == 1
    assert "missing.jpg" in result.stderr
    assert tag_store_data(repository) == DEFAULT_TAGS


def test_tag_is_all_or_nothing(repository: Path) -> None:
    make_image(repository, "good.jpg")
    make_image(repository, "notes.txt")

    result = run_flow(repository, "tag", "trees", "good.jpg", "notes.txt")

    assert result.returncode == 1
    assert tag_store_data(repository) == DEFAULT_TAGS


def test_untag_removes_memberships_and_keeps_an_empty_tag(
    repository: Path,
) -> None:
    make_image(repository, "a.jpg")
    make_image(repository, "b.jpg")
    assert run_flow(repository, "tag", "trees", "a.jpg", "b.jpg").returncode == 0

    result = run_flow(repository, "untag", "trees", "a.jpg", "b.jpg")

    assert result.returncode == 0, result.stderr
    assert tags_of(repository)["trees"]["images"] == []


def test_untag_resolves_view_links(repository: Path) -> None:
    original = make_image(repository, "sub/photo.jpg")
    assert run_flow(repository, "tag", "trees", "sub/photo.jpg").returncode == 0
    link = repository / ".flow" / "view" / "t" / "trees" / "photo.jpg"
    link.parent.mkdir(parents=True)
    link.symlink_to(original)

    result = run_flow(repository, "untag", "trees", str(link))

    assert result.returncode == 0, result.stderr
    assert tags_of(repository)["trees"]["images"] == []


def test_untag_errors_when_the_tag_does_not_exist(repository: Path) -> None:
    make_image(repository, "photo.jpg")

    result = run_flow(repository, "untag", "trees", "photo.jpg")

    assert result.returncode == 1
    assert "trees" in result.stderr
    assert tag_store_data(repository) == DEFAULT_TAGS


def test_untag_errors_when_a_membership_does_not_exist(
    repository: Path,
) -> None:
    make_image(repository, "a.jpg")
    make_image(repository, "b.jpg")
    assert run_flow(repository, "tag", "trees", "a.jpg").returncode == 0
    before = tag_store_data(repository)

    result = run_flow(repository, "untag", "trees", "a.jpg", "b.jpg")

    assert result.returncode == 1
    assert "b.jpg" in result.stderr
    assert tag_store_data(repository) == before


def test_tag_and_untag_stores_nested_paths_with_forward_slashes(
    repository: Path,
) -> None:
    make_image(repository, "2026/day/photo.jpg")

    result = run_flow(repository, "tag", "trees", "2026/day/photo.jpg")

    assert result.returncode == 0, result.stderr
    assert tags_of(repository)["trees"]["images"] == ["2026/day/photo.jpg"]


def test_tags_lists_names_and_counts_sorted_including_empty_tags(
    repository: Path,
) -> None:
    make_image(repository, "photo.jpg")
    assert run_flow(repository, "tag", "trees", "photo.jpg").returncode == 0
    assert run_flow(repository, "tag", "abstract", "photo.jpg").returncode == 0
    assert run_flow(repository, "untag", "abstract", "photo.jpg").returncode == 0

    result = run_flow(repository, "tags")

    assert result.returncode == 0, result.stderr
    assert result.stdout == "abstract\t0\ntrees\t1\n"


def test_tags_json_emits_counts_keyed_by_name(repository: Path) -> None:
    make_image(repository, "a.jpg")
    make_image(repository, "b.jpg")
    assert run_flow(repository, "tag", "trees", "a.jpg", "b.jpg").returncode == 0
    assert run_flow(repository, "tag", "abstract", "a.jpg").returncode == 0

    result = run_flow(repository, "tags", "--json")

    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout) == {"abstract": 1, "trees": 2}
    assert list(json.loads(result.stdout)) == ["abstract", "trees"]
