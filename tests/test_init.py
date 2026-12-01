from pathlib import Path

from conftest import DEFAULT_CONFIG, DEFAULT_TAGS, read_json, run_flow

CONFIG_SENTINEL = '{"version": 1, "view": "custom", "sentinel": true}\n'


def test_init_creates_config_tag_store_and_view_root(tmp_path: Path) -> None:
    root = tmp_path / "photos"

    result = run_flow(tmp_path, "init", str(root))

    assert result.returncode == 0, result.stderr
    assert read_json(root / ".flow" / "config.json") == DEFAULT_CONFIG
    assert read_json(root / ".flow" / "tags.json") == DEFAULT_TAGS
    assert (root / ".flow" / "view").is_dir()


def test_init_refuses_to_overwrite_an_existing_repository(tmp_path: Path) -> None:
    root = tmp_path / "photos"
    metadata = root / ".flow"
    metadata.mkdir(parents=True)
    (metadata / "config.json").write_text(CONFIG_SENTINEL, encoding="utf-8")

    result = run_flow(tmp_path, "init", str(root))

    assert result.returncode == 1
    assert result.stderr.strip()
    assert (metadata / "config.json").read_text(encoding="utf-8") == CONFIG_SENTINEL
    assert not (metadata / "tags.json").exists()
    assert not (metadata / "view").exists()


def test_init_defaults_to_the_working_directory(tmp_path: Path) -> None:
    root = tmp_path / "photos"
    root.mkdir()

    result = run_flow(root, "init")

    assert result.returncode == 0, result.stderr
    assert (root / ".flow" / "config.json").is_file()
    assert (root / ".flow" / "tags.json").is_file()


def test_init_reports_a_non_directory_metadata_marker(tmp_path: Path) -> None:
    root = tmp_path / "photos"
    root.mkdir()
    marker = root / ".flow"
    marker.write_text("not a directory\n", encoding="utf-8")

    result = run_flow(tmp_path, "init", str(root))

    assert result.returncode == 1
    assert "not a directory" in result.stderr
    assert marker.read_text(encoding="utf-8") == "not a directory\n"

