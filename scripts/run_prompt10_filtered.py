
"""Prepare sealed E1 dependencies for a filtered Prompt 10 invocation."""

import argparse
import os
from pathlib import Path
from shutil import copyfile
import subprocess
import sys

for variable in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[variable]="1"

from star_evrp.phase3 import read_bundle
from star_evrp.phase4_results import canonical, file_sha, read_json, require, sha
from star_evrp.prompt10_runner import STAGES, load_config, specs


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=STAGES)
    parser.add_argument("--method",action="append",default=[])
    parser.add_argument("--profile",action="append",default=[])
    parser.add_argument("--target",action="append",type=float,default=[])
    parser.add_argument("--output",type=Path,default=Path("results/prompt10"))
    parser.add_argument("--archive",type=Path)
    parser.add_argument("--workers",type=int,choices=range(1,7))
    parser.add_argument("--dry-run",action="store_true")
    args=parser.parse_args()
    root=Path(__file__).resolve().parents[1]
    out=(root/args.output).resolve()
    require(out.parent==root/"results" and (out.name=="prompt10" or out.name.startswith("prompt10_")),
            "Use a dedicated Prompt 10 output")
    require(args.method or args.target or args.profile,"A filter is required")
    matrix=[r for r in specs(args.stage,load_config(root)) if
            (not args.method or r[0] in args.method) and (not args.target or r[1] in args.target) and
            (not args.profile or r[2] in args.profile)]
    require(matrix,"Empty filter")
    dest=out/"filtered"/sha(canonical([args.stage,matrix]))[:16]
    upstream={"e2":"e1","e3":"e1","e4":"e1","sample":"e1dev"}.get(args.stage)
    dependencies=[]
    if upstream:
        sealed=read_json(out/"checks/registered_holdout.json")["source_hashes"]
        receipt=read_json(out/"checks"/(upstream+".json"))
        require(receipt["status"]=="complete" and receipt["source_hashes"]==sealed,"E1 prerequisite is incomplete or stale")
        for case in receipt["cases"]:
            relative=Path("raw")/upstream/(case["case"]+".json.gz")
            source=out/relative
            context=read_bundle(source)["context"]
            require(context["case"]==case["case"] and context["source_hashes"]==sealed,"Prerequisite checkpoint mismatch")
            dependencies.append((source,dest/relative))
    print(f"Filtered matrix {matrix}. Verified {len(dependencies)} prerequisites for {dest.relative_to(root)}.")
    if args.dry_run:
        return
    for source,target in dependencies:
        target.parent.mkdir(parents=True,exist_ok=True)
        if not target.exists():
            copyfile(source,target)
        require(file_sha(source)==file_sha(target),"Filtered prerequisite differs from production")
    cmd=[sys.executable,"-B",str(root/"scripts/run_prompt10_experiments.py"),args.stage,"--output",str(out)]
    for flag,values in (("method",args.method),("profile",args.profile),("target",args.target)):
        for value in values:
            cmd.extend(("--"+flag,str(value)))
    if args.archive:
        cmd.extend(("--archive",str(args.archive)))
    if args.workers:
        cmd.extend(("--workers",str(args.workers)))
    subprocess.run(cmd,cwd=root,check=True)


if __name__=="__main__":
    main()
