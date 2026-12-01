
"""Run registered Prompt 10 stages against the detached research archive."""

import argparse
import os
from pathlib import Path
import tempfile

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[variable] = "1"

from star_evrp.prompt10_runner import STAGES, execute, ready_to_freeze


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=(*STAGES,"register"))
    parser.add_argument("--archive",type=Path,default=Path(tempfile.gettempdir())/"star_evrp_prompt10_archive_1ad987a")
    parser.add_argument("--output",type=Path,default=Path("results/prompt10"))
    parser.add_argument("--method",action="append",default=[])
    parser.add_argument("--profile",action="append",default=[])
    parser.add_argument("--target",action="append",type=float,default=[])
    parser.add_argument("--workers",type=int,choices=range(1,7))
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    archive = args.archive.resolve()
    out = (root/args.output).resolve()
    result_root = root/"results"
    if out.parent != result_root or not (out.name=="prompt10" or out.name.startswith("prompt10_")) or out==archive:
        parser.error("Use a dedicated results/prompt10 output")
    if args.stage=="register":
        print(ready_to_freeze(root,archive,out))
    else:
        result = execute(root,archive,out,args.stage,methods=args.method,profiles=args.profile,
                         targets=args.target,workers=args.workers)
        print(args.stage,result["status"],sum(r["rows"] for r in result["cases"]))


if __name__ == "__main__":
    main()
