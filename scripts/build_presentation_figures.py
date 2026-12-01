#!/usr/bin/env python
"""Build Prompt-12 presentation figures into an isolated output directory."""

from __future__ import annotations

import argparse
from pathlib import Path

from star_evrp.presentation_figures import build


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("build",), nargs="?", default="build")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--output", type=Path, default=Path("results/presentation_figures"))
    args = parser.parse_args()
    root = args.root.resolve()
    out = args.output if args.output.is_absolute() else root / args.output
    require_not_conference = root / "results" / "conference"
    if out.resolve() == require_not_conference.resolve():
        raise SystemExit("Refusing to write into results/conference")
    meta = build(root, out)
    print(f"Built presentation figures in {out}")
    print("Stems:", ", ".join(c["stem"] for c in meta["cards"]))
    print("Conference preservation:", meta["preserve"]["status"])
    print("Reconciliation:", meta["recon"]["status"])


if __name__ == "__main__":
    main()
