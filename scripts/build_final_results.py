#!/usr/bin/env python
"""Build Prompt-13 final paper + supplementary results (PNG + Markdown only)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from star_evrp.final_results import assert_inventory, build  # noqa: E402
from star_evrp.phase6_archive import write_json  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument(
        "--scratch",
        type=Path,
        default=ROOT / "reproducibility" / "_p13_scratch",
    )
    parser.add_argument("--check-inventory", action="store_true")
    args = parser.parse_args(argv)

    report = build(args.root, scratch=args.scratch)
    inventory = assert_inventory(args.root) if args.check_inventory else None
    out = dict(
        status="pass",
        reconciliation=report["recon"]["status"],
        n_figures=len(report["cards"]),
        inventory=inventory,
    )
    write_json(args.scratch / "build_report.json", out)
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
