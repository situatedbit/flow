import pytest

from flow.filenames import (
    basename,
    extension_of,
    parse_reference_name,
    reference_groups,
    reference_name_collisions,
    reference_path,
    sidecar_images,
    split_extension,
)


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


@pytest.mark.parametrize(
    ("filename", "expected"),
    [
        # Normalized: two-digit date, optional collection letter, frame.
        ("2019-07-04a-001-scan-2400dpi.tiff.jpg", "2019-07-04a-001"),
        ("2019-07-04-001.jpg", "2019-07-04-001"),
        ("1984-01-23-1.jpg", "1984-01-23-1"),
        ("1984-01-23abc-001.jpg", "1984-01-23abc-001"),
        # Indexed: leading letters, digit groups with separators.
        ("IMG_1234.jpg", "1234"),
        ("DSC1234.jpg", "1234"),
        ("IMG_1234.small.xcf.jpg", "1234"),
        ("IMG_20200131_123456.JPG", "20200131123456"),
        ("IMG_20200131_123456_1.JPG", "202001311234561"),
        ("signal-2010-03-23-098234.jpg", "20100323098234"),
        ("1234-mono.jpg", "1234"),
        ("03.tiff", "03"),
        # Irregular: the whole basename is the reference name.
        ("diane-arbus-03-medium.webp", "diane-arbus-03-medium"),
        ("some-name-blah.jpg", "some-name-blah"),
        # A multi-part extension is not part of the reference name.
        ("a.jpg.tif", "a"),
    ],
)
def test_parse_reference_name(filename: str, expected: str) -> None:
    assert parse_reference_name(filename) == expected


@pytest.mark.parametrize(
    ("filename", "normalized_reference"),
    [
        ("2019-07-04a-001.jpg", "2019-07-04a-001"),
        ("2019-07-04-001.jpg", "2019-07-04-001"),
    ],
)
def test_two_digit_dates_are_normalized(
    filename: str, normalized_reference: str
) -> None:
    assert parse_reference_name(filename) == normalized_reference


@pytest.mark.parametrize(
    ("filename", "indexed_reference"),
    [
        # A single-digit month or day must not match the Normalized parser.
        ("2019-7-04-001.jpg", "2019704001"),
        ("2019-07-4-001.jpg", "2019074001"),
        ("2019-7-4-001.jpg", "201974001"),
    ],
)
def test_single_digit_dates_fall_through_to_the_indexed_parser(
    filename: str, indexed_reference: str
) -> None:
    assert parse_reference_name(filename) == indexed_reference


@pytest.mark.parametrize(
    ("image", "expected"),
    [
        ("2019-07-04a-001.jpg", "2019-07-04a-001"),
        ("a/b/1984-01-23-001-8x10-scan.xcf.jpg", "a/b/1984-01-23-001"),
        ("a/b/IMG_1234.jpg", "a/b/1234"),
        ("a/b/diane-arbus-03-medium.webp", "a/b/diane-arbus-03-medium"),
    ],
)
def test_reference_path_joins_the_parent_directory(
    image: str, expected: str
) -> None:
    assert reference_path(image) == expected


def test_relationships_never_cross_directories() -> None:
    images = ["a/2019-07-04a-001.jpg", "b/2019-07-04a-001.tif"]

    assert reference_groups(images) == {}
    assert sidecar_images(images, ["a/2019-07-04a-001.jpg"]) == []


@pytest.mark.parametrize(
    ("images", "displayed", "expected"),
    [
        ([], [], []),
        (
            ["a/2019-07-04a-001.jpg"],
            ["a/2019-07-04a-001.jpg"],
            [],
        ),
        (
            [
                "a/2019-07-04a-001.jpg",
                "a/2019-07-04a-001.tif",
                "a/2019-07-04a-001-scan.jpg",
            ],
            ["a/2019-07-04a-001.jpg"],
            ["a/2019-07-04a-001-scan.jpg", "a/2019-07-04a-001.tif"],
        ),
        (
            [
                "a/2019-07-04a-001.jpg",
                "a/2019-07-04a-001.tif",
                "a/2019-07-04a-002.jpg",
            ],
            ["a/2019-07-04a-001.jpg", "a/2019-07-04a-002.jpg"],
            ["a/2019-07-04a-001.tif"],
        ),
        (
            [
                "a/IMG_1234.jpg",
                "a/IMG_1234.tif",
                "a/DSC1234.jpg",
            ],
            ["a/IMG_1234.jpg"],
            ["a/DSC1234.jpg", "a/IMG_1234.tif"],
        ),
    ],
)
def test_sidecar_images(
    images: list[str], displayed: list[str], expected: list[str]
) -> None:
    assert sidecar_images(images, displayed) == expected


@pytest.mark.parametrize(
    ("images", "expected"),
    [
        ([], {}),
        (["a/IMG_1234.jpg"], {}),
        (["a/IMG_1234.jpg", "a/IMG_1234.tif"], {}),
        (["a/IMG_1234.jpg", "a/IMG_1234-crop.jpg"], {}),
        (
            ["a/IMG_1234.jpg", "a/DSC1234.jpg"],
            {"a/1234": ["a/DSC1234.jpg", "a/IMG_1234.jpg"]},
        ),
        (
            ["a/IMG_1234.jpg", "a/DSC1234.jpg", "a/IMG_1234.tif"],
            {
                "a/1234": [
                    "a/DSC1234.jpg",
                    "a/IMG_1234.jpg",
                    "a/IMG_1234.tif",
                ]
            },
        ),
        # Normalized sidecars are intentional, never collisions.
        (
            [
                "a/2019-07-04a-001.jpg",
                "a/2019-07-04a-001-scan.tif",
            ],
            {},
        ),
    ],
)
def test_reference_name_collisions(
    images: list[str], expected: dict[str, list[str]]
) -> None:
    assert reference_name_collisions(images) == expected
