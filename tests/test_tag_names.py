import pytest

from flow.errors import FlowError
from flow.tagstore import canonicalize_tag_name

CANONICAL_NAMES = [
    ("trees-maple", "trees-maple"),
    ("Trees Maple", "trees-maple"),
    ("trees_maple", "trees-maple"),
    ("  Trees   Maple  ", "trees-maple"),
    ("trees--maple", "trees-maple"),
    ("trees-_maple", "trees-maple"),
    ("TREES", "trees"),
    ("2026-10-02-2343", "2026-10-02-2343"),
    ("abstract", "abstract"),
]

INVALID_NAMES = [
    "",
    "   ",
    ".",
    "..",
    "trees/maple",
    "trees\\maple",
    "-trees",
    "trees-",
    "trees\x00maple",
    "trees\x01maple",
    "trees.maple",
    "trees,maple",
    "trêes",
]


@pytest.mark.parametrize(("raw", "canonical"), CANONICAL_NAMES)
def test_canonicalize_tag_name(raw: str, canonical: str) -> None:
    assert canonicalize_tag_name(raw) == canonical


@pytest.mark.parametrize("raw", INVALID_NAMES)
def test_canonicalize_tag_name_rejects_invalid_names(raw: str) -> None:
    with pytest.raises(FlowError):
        canonicalize_tag_name(raw)
