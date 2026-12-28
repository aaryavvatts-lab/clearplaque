"""Command line: ``clearplaque fetch`` downloads the structures, ``clearplaque run`` runs
the five projects and writes ``results/``."""

from __future__ import annotations

import argparse
import sys

from clearplaque.panel import IDS


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="clearplaque", description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    f = sub.add_parser("fetch", help="download and check the fibril structures")
    f.add_argument("ids", nargs="*", default=list(IDS))
    f.add_argument("--refresh-metadata", action="store_true")
    r = sub.add_parser("run", help="run the five projects and write results/")
    r.add_argument("ids", nargs="*", default=list(IDS))
    sub.add_parser("figures", help="draw the figures in figures/")
    args = p.parse_args(argv)

    if args.command == "fetch":
        from clearplaque.fetch import fetch

        fetch(args.ids, refresh_metadata=args.refresh_metadata)
    elif args.command == "run":
        from clearplaque.export import run_all

        s = run_all(args.ids)
        h = s["headline"]
        print(f"done: {h['structures']} structures, all in register: {h['all_in_register']}")
    elif args.command == "figures":
        from clearplaque.figures import draw_all

        draw_all()
    return 0


if __name__ == "__main__":
    sys.exit(main())
