import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from pywails.config import STORAGE_LOCATIONS, AppConfig, Storage
from pywails.errors import PyWailsError
from pywails.exporter import export
from pywails.layouts import LAYOUTS
from pywails.options import ExportOptions


def parse_size(value: str) -> tuple[int, int]:
    width, separator, height = value.lower().partition("x")
    if not (separator and width.isdigit() and height.isdigit()):
        raise argparse.ArgumentTypeError(f"expected WIDTHxHEIGHT, got {value!r}")
    return int(width), int(height)


def run_export(args: argparse.Namespace) -> int:
    width, height = args.size
    min_width, min_height = args.min_size
    config = AppConfig(
        name=args.name,
        source=args.source,
        title=args.title,
        version=args.version,
        identifier=args.identifier,
        icon=args.icon,
        width=width,
        height=height,
        min_width=min_width,
        min_height=min_height,
        resizable=args.resizable,
        frameless=args.frameless,
        always_on_top=args.always_on_top,
        fullscreen=args.fullscreen,
        storage=Storage(args.storage_location, args.storage_dir),
    )
    options = ExportOptions(output=args.output, layout=args.layout, brand=args.brand)
    sys.stdout.write(f"{export(config, options)}\n")
    return 0


def register_export(commands) -> None:
    parser = commands.add_parser("export", help="export a web folder as a desktop app")
    parser.add_argument("source", type=Path)
    parser.add_argument("--name", required=True)
    parser.add_argument("--title", default="")
    parser.add_argument("--version", default="0.1.0")
    parser.add_argument("--identifier", default="")
    parser.add_argument("--icon", type=Path)
    parser.add_argument("--size", type=parse_size, default=(1024, 768))
    parser.add_argument("--min-size", type=parse_size, default=(0, 0))
    parser.add_argument("--resizable", action=argparse.BooleanOptionalAction, default=True)
    parser.add_argument("--brand", action=argparse.BooleanOptionalAction, default=True)
    parser.add_argument("--frameless", action="store_true")
    parser.add_argument("--always-on-top", action="store_true")
    parser.add_argument("--fullscreen", action="store_true")
    parser.add_argument("--storage-location", choices=STORAGE_LOCATIONS, default="appdata")
    parser.add_argument("--storage-dir", default="")
    parser.add_argument("--layout", choices=sorted(LAYOUTS), default="folder")
    parser.add_argument("--output", type=Path, default=Path("dist"))
    parser.set_defaults(handler=run_export)


REGISTRARS = (register_export,)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="pywails")
    commands = parser.add_subparsers(dest="command", required=True)
    for register in REGISTRARS:
        register(commands)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.handler(args)
    except PyWailsError as exc:
        sys.stderr.write(f"pywails: {exc}\n")
        return 1
