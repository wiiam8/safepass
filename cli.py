"""Command-line interface."""
import argparse
import getpass
import sys

from . import __version__
from .core import MAX_LENGTH, MIN_LENGTH, entropy_bits, generate, rate


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="safepass", description="Generate and check passwords.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    gen = sub.add_parser("generate", help="generate random passwords")
    gen.add_argument("-l", "--length", type=int, default=16, help=f"{MIN_LENGTH}-{MAX_LENGTH} (default 16)")
    gen.add_argument("-n", "--count", type=int, default=1, help="how many to print (1-20)")
    gen.add_argument("--no-symbols", action="store_true", help="letters and digits only")

    sub.add_parser("check", help="rate a password (typed hidden, never stored or logged)")
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "generate":
        if not 1 <= args.count <= 20:
            print("error: --count must be between 1 and 20", file=sys.stderr)
            return 2
        try:
            for _ in range(args.count):
                print(generate(args.length, use_symbols=not args.no_symbols))
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        return 0

    candidate = getpass.getpass("Password to check (input hidden): ")
    print(f"strength: {rate(candidate)} (~{entropy_bits(candidate):.0f} bits)")
    return 0
