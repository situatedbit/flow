"""Command-line interface."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .errors import FlowError
from .repository import Repository, find_repository, init_repository


class FlowArgumentParser(argparse.ArgumentParser):
    """Turn argument errors into ordinary user-facing failures."""

    def error(self, message: str) -> None:
        raise FlowError(f"{self.format_usage()}{self.prog}: error: {message}")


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

    commands.add_parser("tags", help="list tags and their image counts")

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
        if args.command == "tags":
            repository = find_repository(
                override=Path(args.repo) if args.repo else None
            )
            return command_tags(repository)
    except FlowError as error:
        print(error, file=sys.stderr)
        return 1

    return 1


def command_tags(repository: Repository) -> int:
    counts = repository.tags.counts()
    for name in sorted(counts):
        print(f"{name}\t{counts[name]}")
    return 0
