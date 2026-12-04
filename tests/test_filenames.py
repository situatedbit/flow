import pytest

from flow.filenames import basename, extension_of, split_extension


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("photo.jpg", "photo.jpg"),
        ("a/photo.jpg", "photo.jpg"),
        ("2026/day/photo.JPG", "photo.JPG"),
        ("no-extension", "no-extension"),
    ],
)
def test_basename(path: str, expected: str) -> None:
    assert basename(path) == expected


@pytest.mark.parametrize(
    ("filename", "expected"),
    [
        ("photo.jpg", ("photo", ".jpg")),
        ("a.jpg.tif", ("a", ".jpg.tif")),
        ("photo", ("photo", "")),
        (".hidden", ("", ".hidden")),
    ],
)
def test_split_extension(filename: str, expected: tuple[str, str]) -> None:
    assert split_extension(filename) == expected


@pytest.mark.parametrize(
    ("filename", "expected"),
    [
        ("photo.JPG", "jpg"),
        ("a.jpg.tif", "jpg.tif"),
        ("photo", ""),
    ],
)
def test_extension_of(filename: str, expected: str) -> None:
    assert extension_of(filename) == expected
