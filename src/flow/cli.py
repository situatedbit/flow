"""Command-line interface."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import NamedTuple

from . import __version__
from .errors import FlowError
from .images import resolve_image_paths
from .repository import Repository, find_repository, init_repository
from .tagstore import canonicalize_tag_name
from .view import render_view


class FlowArgumentParser(argparse.ArgumentParser):
    """Turn argument errors into ordinary user-facing failures."""

    def error(self, message: str) -> None:
        raise FlowError(f"{self.format_usage()}{self.prog}: error: {message}")


class RenameRequest(NamedTuple):
    old: str
    new: str


class RenameAction(argparse.Action):
    """Turn ``--rename``'s two values into a named request."""

    def __call__(
        self,
        parser: argparse.ArgumentParser,
        namespace: argparse.Namespace,
        values: list[str],
        option_string: str | None = None,
    ) -> None:
        old, new = values
        setattr(namespace, self.dest, RenameRequest(old, new))


def build_parser() -> argparse.ArgumentParser:
    parser = FlowArgumentParser(
        prog="flow",
        description="Manage an image repository: tag images and browse them by tag.",
    )
    parser.add_argument(
        "--repo",
        metavar="PATH",
        help="operate on the repository at PATH instead of discovering one",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    commands = parser.add_subparsers(dest="command")
    commands.add_parser("help", help="show this help message and exit")

    init = commands.add_parser("init", help="create an image repository")
    init.add_argument("path", nargs="?", help="directory to initialize (default: .)")

    tags = commands.add_parser("tags", help="list tags and their image counts")
    tags.add_argument(
        "--json", action="store_true", help="emit the tag inventory as JSON"
    )

    tag = commands.add_parser("tag", help="apply, rename, or delete a tag")
    tag_modes = tag.add_mutually_exclusive_group()
    tag_modes.add_argument(
        "--rename",
        nargs=2,
        action=RenameAction,
        metavar=("OLD", "NEW"),
        help="rename OLD to NEW, moving its images and recency",
    )
    tag_modes.add_argument(
        "--delete",
        metavar="NAME",
        help="delete NAME and all its memberships",
    )
    tag.add_argument("name", metavar="NAME", nargs="?")
    tag.add_argument("paths", metavar="PATH", nargs="*")

    untag = commands.add_parser("untag", help="remove a tag from images")
    untag.add_argument("name", metavar="NAME")
    untag.add_argument("paths", metavar="PATH", nargs="+")

    commands.add_parser("sync", help="rebuild and repair the derived view")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    try:
        args = parser.parse_args(argv)

        if args.command in (None, "help"):
            parser.print_help()
            return 0
        if args.command == "init":
            repository = init_repository(Path(args.path) if args.path else None)
            print(f"Initialized image repository at {repository.root}")
            return 0
        if args.command in ("tags", "tag", "untag", "sync"):
            repository = find_repository(
                override=Path(args.repo) if args.repo else None
            )
            if args.command == "sync":
                return command_sync(repository)
            if args.command == "tags":
                return command_tags(repository, as_json=args.json)
            if args.command == "tag":
                return command_tag(repository, args)
            return command_untag(repository, args.name, args.paths)
    except FlowError as error:
        print(error, file=sys.stderr)
        return 1

    return 1


def command_tags(repository: Repository, as_json: bool = False) -> int:
    counts = repository.tags.counts()
    if as_json:
        print(json.dumps({name: counts[name] for name in sorted(counts)}, indent=2))
        return 0
    for name in sorted(counts):
        print(f"{name}\t{counts[name]}")
    return 0


def command_tag(repository: Repository, args: argparse.Namespace) -> int:
    if args.rename is not None:
        if args.name is not None or args.paths:
            raise FlowError(
                "flow tag: --rename cannot be combined with a name or paths"
            )
        return command_rename_tag(repository, args.rename)
    if args.delete is not None:
        if args.name is not None or args.paths:
            raise FlowError(
                "flow tag: --delete cannot be combined with a name or paths"
            )
        return command_delete_tag(repository, args.delete)
    if args.name is None:
        raise FlowError("flow tag: NAME and at least one PATH are required")
    if not args.paths:
        raise FlowError("flow tag: at least one PATH is required")

    canonical = canonicalize_tag_name(args.name)
    images = resolve_image_paths(repository, args.paths)
    repository.tags.apply(canonical, images)
    repository.tags.save(repository.root)
    return 0


def command_rename_tag(repository: Repository, request: RenameRequest) -> int:
    old_name = canonicalize_tag_name(request.old)
    new_name = canonicalize_tag_name(request.new)
    repository.tags.rename(old_name, new_name)
    repository.tags.save(repository.root)
    return 0


def command_delete_tag(repository: Repository, name: str) -> int:
    canonical = canonicalize_tag_name(name)
    repository.tags.delete(canonical)
    repository.tags.save(repository.root)
    return 0


def command_untag(repository: Repository, name: str, paths: list[str]) -> int:
    canonical = canonicalize_tag_name(name)
    images = resolve_image_paths(repository, paths)
    repository.tags.remove(canonical, images)
    repository.tags.save(repository.root)
    return 0


def command_sync(repository: Repository) -> int:
    report = render_view(repository)
    for repair in report.repairs:
        print(repair)
    for image in report.missing_images:
        print(f"Missing image: {image}", file=sys.stderr)
    return 0
