"""Command line interface: ``lexideck check|build|quiz``."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List, Optional

from . import __version__
from .cards import CardFileError, check_cards, load_cards


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="lexideck", description=__doc__)
    p.add_argument("--version", action="version", version=f"lexideck {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    c = sub.add_parser("check", help="validate a vocabulary file")
    c.add_argument("file")

    b = sub.add_parser("build", help="build an Anki .apkg deck")
    b.add_argument("file")
    b.add_argument("-o", "--output", help="output path (default: <file>.apkg)")
    b.add_argument("-n", "--name", help="deck name (default: file name)")
    b.add_argument("--no-reverse", action="store_true", help="skip the back->front cards")

    q = sub.add_parser("quiz", help="practise in the terminal with spaced repetition")
    q.add_argument("file")
    q.add_argument("--progress", help="progress file (default: <file>.progress.json)")
    q.add_argument("--new", type=int, default=10, help="max new cards per session (default 10)")
    q.add_argument("--reverse", action="store_true", help="ask back -> front")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = _parser().parse_args(argv)
    try:
        cards = load_cards(args.file)
    except CardFileError as err:
        print(f"error: {err}", file=sys.stderr)
        return 1

    if args.command == "check":
        warnings = check_cards(cards)
        for w in warnings:
            print(f"warning: {w}")
        print(f"{len(cards)} cards, {len(warnings)} warning(s).")
        return 1 if warnings else 0

    if args.command == "build":
        from .anki import build_deck
        out = args.output or str(Path(args.file).with_suffix(".apkg"))
        name = args.name or Path(args.file).stem
        try:
            build_deck(cards, name, out, reverse=not args.no_reverse)
        except RuntimeError as err:
            print(f"error: {err}", file=sys.stderr)
            return 1
        print(f"Wrote {len(cards)} notes to {out}")
        return 0

    if args.command == "quiz":
        from .quiz import run_quiz
        progress = args.progress or str(Path(args.file).with_suffix(".progress.json"))
        try:
            run_quiz(cards, progress, new_limit=args.new, reverse=args.reverse)
        except (KeyboardInterrupt, EOFError):
            print("\nStopped. Cards you already graded are saved.")
            return 130
        return 0
    return 2  # pragma: no cover


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
