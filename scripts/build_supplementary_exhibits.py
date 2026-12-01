"""Build and package the Prompt-11 curated supplementary exhibits."""

import argparse
import os
import sys
from pathlib import Path

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from star_evrp.phase4_results import require
from star_evrp.supplementary_exhibits import build, hash_conference_tree, package_zip, verify_conference_unchanged
from star_evrp.supplementary_figures import STEMS, load_plot_tables
from star_evrp.supplementary_maps import extract_maps, select_holdout_map


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("build", "package", "check", "check-conference"))
    parser.add_argument("--project-root", type=Path, default=Path("."))
    parser.add_argument("--output", type=Path, default=Path("results/supplementary"))
    parser.add_argument("--width-mm", type=float, default=178)
    args = parser.parse_args()
    root = args.project_root.resolve()
    out = (root / args.output).resolve()
    conference = root / "results" / "conference"
    require(out.resolve() != conference.resolve() and not out.is_relative_to(conference), "Never write results/conference")
    if args.command == "check-conference":
        report = hash_conference_tree(root)
        print(f"Conference files: {report['n']} aggregate={report['aggregate']}")
        return
    if args.command == "check":
        load_plot_tables(root)
        sel = select_holdout_map(root)
        require(sel["chosen"]["route"] == 1, "Map anchor")
        if out.is_dir() and (out / "manifest.json").is_file():
            verify_conference_unchanged(root, out)
        print("Supplementary inputs OK", sel["chosen"])
        return
    if args.command == "build":
        meta = build(root, out, args.width_mm)
        print(f"Built supplementary package in {out}")
        print("Figures:", ", ".join(STEMS))
        print("Map:", meta["map_selection"]["chosen"])
        return
    require(out.is_dir(), "Run build first")
    package_zip(root, out)
    print(f"Packaged {out / 'STaR_EVRP_SUPPLEMENTARY.zip'}")


if __name__ == "__main__":
    try:
        main()
    except (FileNotFoundError, ValueError) as exc:
        sys.exit(f"Supplementary build failed: {exc}")