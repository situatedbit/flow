from pathlib import Path

from conftest import NOT_A_REPOSITORY, run_flow, write_tag_store


def test_repository_dependent_command_fails_outside_a_repository(tmp_path: Path) -> None:
    result = run_flow(tmp_path, "tags")

    assert result.returncode == 1
    assert result.stdout == ""
    assert result.stderr == NOT_A_REPOSITORY


def test_init_help_and_version_work_outside_a_repository(tmp_path: Path) -> None:
    for args in (("init", "photos"), ("help",), ("--help",), ("--version",)):
        result = run_flow(tmp_path, *args)
        assert result.returncode == 0, (args, result.stderr)


def test_discovery_walks_up_from_a_nested_working_directory(tmp_path: Path) -> None:
    root = tmp_path / "photos"
    assert run_flow(tmp_path, "init", str(root)).returncode == 0
    write_tag_store(root, {"outer": 2})
    nested = root / "trips" / "2026" / "roll-01"
    nested.mkdir(parents=True)

    result = run_flow(nested, "tags")

    assert result.returncode == 0, result.stderr
    assert result.stdout == "outer\t2\n"


def test_nearest_repository_wins_when_repositories_are_nested(tmp_path: Path) -> None:
    outer = tmp_path / "photos"
    assert run_flow(tmp_path, "init", str(outer)).returncode == 0
    write_tag_store(outer, {"outer": 1})
    inner = outer / "archive"
    assert run_flow(tmp_path, "init", str(inner)).returncode == 0
    write_tag_store(inner, {"inner": 3})
    nested = inner / "2026" / "march"
    nested.mkdir(parents=True)

    result = run_flow(nested, "tags")

    assert result.returncode == 0, result.stderr
    assert result.stdout == "inner\t3\n"


def test_repo_option_overrides_discovery(tmp_path: Path) -> None:
    root = tmp_path / "photos"
    assert run_flow(tmp_path, "init", str(root)).returncode == 0
    write_tag_store(root, {"override": 4})
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()

    result = run_flow(elsewhere, "--repo", str(root), "tags")

    assert result.returncode == 0, result.stderr
    assert result.stdout == "override\t4\n"


def test_repo_option_pointing_outside_a_repository_fails(tmp_path: Path) -> None:
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()

    result = run_flow(tmp_path, "--repo", str(elsewhere), "tags")

    assert result.returncode == 1
    assert result.stdout == ""
    assert result.stderr == NOT_A_REPOSITORY


def test_argument_errors_exit_one(tmp_path: Path) -> None:
    result = run_flow(tmp_path, "bogus")

    assert result.returncode == 1
    assert result.stdout == ""
    assert "bogus" in result.stderr



def test_flow_view_pointer_resolves_an_external_view(tmp_path: Path) -> None:
    root = tmp_path / "photos"
    assert run_flow(tmp_path, "init", str(root)).returncode == 0
    write_tag_store(root, {"external": 5})
    view = tmp_path / "rendered"
    tag_directory = view / "t" / "external"
    tag_directory.mkdir(parents=True)
    (view / ".flow-view").write_text(
        '{"repository": "' + str(root) + '"}\n', encoding="utf-8"
    )

    result = run_flow(tag_directory, "tags")

    assert result.returncode == 0, result.stderr
    assert result.stdout == "external\t5\n"

