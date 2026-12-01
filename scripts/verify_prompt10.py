
"""Verify the released Prompt 10 evidence and safely package its supplementary handoff."""

import argparse
from hashlib import sha256
from pathlib import Path, PurePosixPath
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
from io import BytesIO
import os
import tempfile
from xml.etree import ElementTree

for variable in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[variable]="1"

from PIL import Image
from star_evrp.phase3 import read_bundle
from star_evrp.phase4_results import file_sha, git, grouped, read_json, require
from star_evrp.phase6_archive import csv_rows, write_bytes, write_json
from star_evrp.prompt10_runner import ARCHIVE, FROZEN, MIN, PROD, source_hashes

RESULTS = Path("results/prompt10")
PACKAGE = "STaR_EVRP_PROMPT10_SUPPLEMENT.zip"
OMIT = ("checksums.sha256", PACKAGE, "checks/package.json")
GATES = {
    "G0":("checks/preflight.json","checks/archive_lineage.json","checks/registered_holdout.json"),
    "G1":("logs/baseline_tests.txt","logs/final_tests.txt","logs/focused_tests.txt"),
    "G2":("checks/smoke.json","checks/e1dev.json","checks/e1.json","tables/e1_summary.csv"),
    "G3":("checks/e2.json","checks/e3.json","checks/sample.json"),
    "G4":("checks/e4.json","tables/e4_summary.csv"),
    "G5":("checks/e5.json","tables/prefix_fixed_work_parity.csv"),
    "G6":("checks/reconciliation.json","checks/visual_review.json","tables/paired_effects.csv"),
    "G7":("checks/independent_verification.json","checks/package.json","PROMPT10_HANDOFF.md","checksums.sha256"),
}


def revision(path,*args):
    return git(path,*args).decode().strip()


def files_under(root, names):
    return {p.relative_to(root).as_posix():file_sha(p) for name in names for p in (root/name).rglob("*") if p.is_file()}


def exact_archive_e1(archive,out):
    from_csv = {(r["parent"],r["variant"],int(r["route"])):r for r in
                csv_rows(archive/"results/phase5/data/route_results.csv") if r["method"]=="STaR" and r["partition"]=="holdout"}
    rows=[r for path in (out/"raw/e1").glob("*.json.gz") for r in read_bundle(path)["rows"]["metrics"]]
    paired=grouped(rows,lambda r:(r["parent"],r["variant"],r["route_id"]))
    require(set(paired)==set(from_csv) and len(paired)==2321,"Independent archival holdout keys differ")
    plan_equal=outcomes_equal=0
    for key,records in paired.items():
        m,p=({r["method"]:r for r in records}[x] for x in (MIN,PROD))
        ref=from_csv[key]
        require(m["validation"]["successes"]==int(ref["successes"]) and m["validation"]["completion"]==float(ref["completion"]),
                "Historical CSV and contemporaneous MIN differ")
        plan_equal+=m["plan"]["stops"]==p["plan"]["stops"]
        outcomes_equal+=m["validation"]==p["validation"]
    return dict(route_keys=len(paired),independent_minimum_records_matched=len(paired),
                identical_product_minimum_plans=plan_equal,identical_validation_records=outcomes_equal)


def verification(root,out,archive,rebuild):
    pre=read_json(out/"checks/preflight.json")
    frozen=read_json(out/"checks/registered_holdout.json")
    require(revision(root,"rev-parse","star-research-archive-v1^{}")==ARCHIVE==revision(archive,"rev-parse","HEAD") and
            revision(root,"rev-parse","star-phase3-freeze-v1^{}")==FROZEN,"Tag changed")
    require(not revision(archive,"status","--porcelain","--untracked-files=no"),"Archive worktree was modified")
    changed=[p for p,d in pre["baseline_hashes"].items() if file_sha(root/p)!=d]
    require(changed==["src/star_evrp/competitive_search.py"],f"Unexpected original source or data changes: {changed}")
    require(source_hashes(root)==frozen["source_hashes"],"Experimental code is different from registered code")
    for p,d in frozen["source_hashes"].items():
        require(sha256(git(root,"show",f'{frozen["base"]}:{p}')).hexdigest()==d,"Registered commit bytes differ")
    result=read_json(out/"checks/reconciliation.json")
    require(result["complete"] and result["parity"]["e1"]["plan_equal"]==2321 and
            result["parity"]["e1dev"]["plan_equal"]==570,"Archive parity or complete-cohort check")
    require(all(r["nonbinding_equal"]==r["pairs"]==1710 for r in result["timing_parity"]),"Prefix fixed-work validation")
    require(read_json(out/"checks/archive_lineage.json")["status"]=="pass","Archive verification")
    require("56 passed" in (out/"logs/baseline_tests.txt").read_text(encoding="utf-8") and
            "104 passed" in (out/"logs/final_tests.txt").read_text(encoding="utf-8") and
            "55 passed" in (out/"logs/focused_tests.txt").read_text(encoding="utf-8"),"Test verification")
    e1=exact_archive_e1(archive,out)
    require(e1["identical_product_minimum_plans"]==e1["identical_validation_records"]==2321,
            "Report claim of identical primary diagnostic plans and records requires revision")
    matches=files_under(out,("tables","figures"))
    require(matches==files_under(rebuild,("tables","figures")) and
            file_sha(out/"checks/reconciliation.json")==file_sha(rebuild/"checks/reconciliation.json"),"Derived rebuild drift")
    require(file_sha(out/"archive_inventory.csv")==file_sha(rebuild/"archive_inventory.csv"),"Archive inventory drift")
    visual=read_json(out/"checks/visual_review.json")
    for sidecar in sorted((out/"figures").glob("*.json")):
        m=read_json(sidecar)
        require(visual["figures"][sidecar.stem]==m["formats"],"Stale visual review")
        require(file_sha(out/m["source"])==m["table_sha256"],"Stale figure inputs")
        require(all(file_sha(sidecar.with_suffix("."+ext))==value for ext,value in m["formats"].items()),
                "Figure changed after review")
        png,pdf,svg=(sidecar.with_suffix("."+ext) for ext in ("png","pdf","svg"))
        with Image.open(png) as image:
            require(image.width==2803 and abs(image.info["dpi"][0]-400)<.01,"Figure physical format")
            image.verify()
        require(b"/FontFile2" in pdf.read_bytes() and b"/Subtype /Image" not in pdf.read_bytes(),"PDF vector/font contract")
        xml=ElementTree.parse(svg).getroot()
        require(len(xml.findall(".//{http://www.w3.org/2000/svg}text"))>0 and
                not xml.findall(".//{http://www.w3.org/2000/svg}image"),"SVG editability")
    require(len(visual["figures"])==5,"Missing supplementary figure")
    check=dict(status="pass",protected_paths=len(pre["baseline_hashes"])-1,changed_extension=changed,
               academic_archive_unchanged=True,registered_commit=frozen["base"],archive=ARCHIVE,freeze=FROZEN,
               deterministic_rebuild_files=len(matches)+2,exact_archive_e1=e1,
               verified_table_pairs=len(list((out/"tables").glob("*.md"))),all_registered_cells_complete=True)
    write_json(out/"checks/independent_verification.json",check)
    return check


def packaging(root,out,check):
    inputs=("configs/prompt10.yaml","docs/PROMPT10_EXPERIMENT_PROTOCOL.md","docs/PROMPT10_FINAL_REPORT.md",
            "docs/SAFE_SCREENING_MATHEMATICS.md","scripts/run_prompt10_experiments.py","scripts/analyze_prompt10.py",
            "scripts/verify_prompt10.py","scripts/run_prompt10_filtered.py","src/star_evrp/competitive_search.py","src/star_evrp/prompt10_screening.py",
            "src/star_evrp/prompt10_runner.py","src/star_evrp/prompt10_analysis.py","src/star_evrp/prompt10_figures.py",
            "tests/test_prompt10_screening.py")
    catalog={p.relative_to(out).as_posix():p for p in out.rglob("*") if p.is_file() and p.relative_to(out).as_posix() not in OMIT}
    catalog.pop("manifest.json",None)
    stages={stage:read_json(out/"checks"/(stage+".json"))["environment"]
            for stage in ("smoke","e1dev","e1","e2","e3","sample","e4","e5")}
    write_json(out/"manifest.json",dict(schema=1,archive=ARCHIVE,frozen=FROZEN,experimental_commit=check["registered_commit"],
               gate_evidence={k:list(v) for k,v in GATES.items()},all_gates="PASS",environment=stages,
               machine=read_json(out/"checks/hardware.json"),archive_requirements="Local read-only detached archive",
               source_sha256={p:file_sha(root/p) for p in inputs},result_sha256={n:file_sha(p) for n,p in sorted(catalog.items())},
               raw_checkpoint_count=sum(k.startswith("raw/") for k in catalog)))
    catalog["manifest.json"]=out/"manifest.json"
    write_bytes(out/"checksums.sha256","".join(f"{file_sha(p)}  {n}\n" for n,p in sorted(catalog.items())).encode("utf-8"))
    handoff={n:p for n,p in catalog.items() if not n.startswith(("raw/","logs/smoke_initial_checkpoints/","checks/inspection/"))}
    handoff["checksums.sha256"]=out/"checksums.sha256"
    handoff.update({f"reproduction/{p}":root/p for p in inputs})
    buffer=BytesIO()
    with ZipFile(buffer,"w",compression=ZIP_DEFLATED,compresslevel=6) as archive:
        for n,p in sorted(handoff.items()):
            info=ZipInfo(n)
            info.compress_type=ZIP_DEFLATED
            archive.writestr(info,p.read_bytes(),compresslevel=6)
    write_bytes(out/PACKAGE,buffer.getvalue())
    with tempfile.TemporaryDirectory() as temp:
        scratch=Path(temp).resolve()
        with ZipFile(out/PACKAGE) as archive:
            require(archive.testzip() is None and set(archive.namelist())==set(handoff),"Bad ZIP CRC or membership")
            for name in archive.namelist():
                posix=PurePosixPath(name)
                dest=(scratch/Path(*posix.parts)).resolve()
                require(not posix.is_absolute() and ".." not in posix.parts and "\\" not in name and
                        ":" not in name and dest.is_relative_to(scratch),"Unsafe ZIP path")
                dest.parent.mkdir(parents=True,exist_ok=True)
                dest.write_bytes(archive.read(name))
                require(file_sha(dest)==file_sha(handoff[name]),"Extracted byte mismatch")
    receipt=dict(status="pass",gates={g:"PASS" for g in GATES},members=len(handoff),file=PACKAGE,sha256=file_sha(out/PACKAGE),
                 raw_bundles_in_repository=True,zip_excludes_raw=True)
    write_json(out/"checks/package.json",receipt)
    return receipt


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive",type=Path,default=Path(tempfile.gettempdir())/"star_evrp_prompt10_archive_1ad987a")
    parser.add_argument("--rebuild",type=Path,default=Path("results/prompt10_rebuild"))
    parser.add_argument("--package",action="store_true")
    args=parser.parse_args()
    root=Path(__file__).resolve().parents[1]
    out=root/RESULTS
    checks=verification(root,out,args.archive.resolve(),(root/args.rebuild).resolve())
    print(checks)
    if args.package:
        print(packaging(root,out,checks))


if __name__=="__main__":
    main()
