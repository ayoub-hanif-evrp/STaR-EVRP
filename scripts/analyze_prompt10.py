
"""Verify saved Prompt 10 checkpoints and regenerate supplementary tables and figures."""

import argparse
import os
from pathlib import Path
import tempfile

for name in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[name]="1"

from star_evrp.prompt10_analysis import export
from star_evrp.prompt10_figures import render
from star_evrp.phase4_results import require


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--archive",type=Path,default=Path(tempfile.gettempdir())/"star_evrp_prompt10_archive_1ad987a")
    cli.add_argument("--input",type=Path,default=Path("results/prompt10"))
    cli.add_argument("--output",type=Path,default=Path("results/prompt10"))
    args=cli.parse_args()
    root=Path(__file__).resolve().parents[1]
    source=(root/args.input).resolve()
    out=(root/args.output).resolve()
    require(out.parent==root/"results" and (out.name=="prompt10" or out.name.startswith("prompt10_")),
            "Use an isolated Prompt 10 output directory")
    report=export(root,args.archive.resolve(),source,out)
    figures=render(out,report)
    print("Coverage:",[(r["stage"],r["status"],r["rows"]) for r in report["coverage"]])
    print("Rendered",len(figures),"supplementary figures")


if __name__=="__main__":
    main()
