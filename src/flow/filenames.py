"""Filename parsing shared by image discovery and the derived view."""

from __future__ import annotations

import re

# A normalized name starts with a two-digit date, optional collection
# letters, a hyphen, and the frame digits. Anything after the frame (the note
# and the extension) does not affect the reference name.
_NORMALIZED = re.compile(
    r"^(?P<prefix>\d{4}-\d{2}-\d{2}[a-z]*)-(?P<frame>\d+)"
)

# An indexed name starts with letters (which may be empty) and one or more
# digit groups joined by optional ``-`` or ``_`` separators. The letters are
# the camera or source prefix and are not part of the reference name. The
# trailing word boundary is photofs's rule: ``IMG_1234edit`` is irregular,
# not an indexed name for frame 1234.
_INDEXED = re.compile(r"^(?P<prefix>[A-Za-z]*)(?P<frame>(?:[-_]?\d+)+)\b")


def basename(path: str) -> str:
    """Return the final component of a ``/``-separated repository path."""
    return path.rsplit("/", 1)[-1]


def split_extension(filename: str) -> tuple[str, str]:
    """Split a filename into its stem and extension.

    The extension begins at the first dot in the filename and includes that
    dot, so ``a.jpg.tif`` becomes ``("a", ".jpg.tif")``. A filename without a
    dot has an empty extension.
    """
    dot = filename.find(".")
    if dot == -1:
        return filename, ""
    return filename[:dot], filename[dot:]


def extension_of(filename: str) -> str:
    """Return the lowercased extension without its dot, or an empty string."""
    return split_extension(filename)[1].lstrip(".").lower()


def last_extension_of(filename: str) -> str:
    """Return the final dot-separated extension, used for discovery.

    ``a.foo.jpg`` is discovered as ``jpg`` even though its reference-name
    extension is ``.foo.jpg``.
    """
    return split_extension(filename)[1].rsplit(".", 1)[-1].lstrip(".").lower()


def parse(filename: str) -> tuple[str, str, str]:
    """Return ``(parser, source prefix, reference name)`` for ``filename``.

    Parsers are tried in order: Normalized, Indexed, then Irregular. The
    extension takes no part in the result. Ill-formed names are not rejected;
    they simply fall through to the Irregular parser. The source prefix is the
    dated prefix for Normalized names and the lowercased leading letters for
    Indexed names; it is empty for Irregular names.
    """
    stem, _ = split_extension(filename)
    return _parse_stem(stem)


def parse_reference_name(filename: str) -> str:
    """Return the reference name of ``filename``."""
    return parse(filename)[2]


def reference_path(image: str) -> str:
    """Return the parent directory joined with the image's reference name.

    ``image`` is a repository-relative, ``/``-separated path. Images in
    different directories never share a reference path.
    """
    name = parse_reference_name(basename(image))
    directory = image.rsplit("/", 1)[0] if "/" in image else ""
    return f"{directory}/{name}" if directory else name


def reference_groups(images: list[str]) -> dict[str, list[str]]:
    """Group images by reference path, dropping groups of one."""
    groups: dict[str, list[str]] = {}
    for image in sorted(set(images)):
        groups.setdefault(reference_path(image), []).append(image)
    return {path: members for path, members in groups.items() if len(members) > 1}


def sidecar_images(images: list[str], displayed: list[str]) -> list[str]:
    """Return the sidecars of ``displayed`` that are not themselves displayed.

    ``images`` is every discovered image; sidecars are found only within the
    same reference path, so a relationship never crosses a directory.
    """
    groups = reference_groups(images)
    shown = set(displayed)
    related: set[str] = set()
    for image in shown:
        related.update(groups.get(reference_path(image), []))
    return sorted(related - shown)


def reference_name_collisions(images: list[str]) -> dict[str, list[str]]:
    """Return indexed reference names that different sources claim.

    Two tapped or scanned images can share a reference name while coming from
    different sources, such as ``IMG_1234`` and ``DSC1234``. Those groups are
    reported here so ``doctor`` can ask the photographer to rename one. Notes
    and extensions do not cause a collision: they are the forms of one
    photograph. Normalized and irregular names are never collisions, because
    their reference names already identify a photograph.
    """
    collisions: dict[str, list[str]] = {}
    for path, members in reference_groups(images).items():
        parsed = [parse(basename(image)) for image in members]
        if any(parser != "indexed" for parser, _, _ in parsed):
            continue
        if len({prefix for _, prefix, _ in parsed}) > 1:
            collisions[path] = members
    return collisions


def _parse_stem(stem: str) -> tuple[str, str, str]:
    """Return ``(parser, source prefix, reference name)`` for a filename stem."""
    match = _NORMALIZED.match(stem)
    if match:
        prefix = match["prefix"]
        return "normalized", prefix, f"{prefix}-{match['frame']}"

    match = _INDEXED.match(stem)
    if match:
        frame = re.sub(r"[-_]", "", match["frame"])
        return "indexed", match["prefix"].lower(), frame

    return "irregular", "", stem
