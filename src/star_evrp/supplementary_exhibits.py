"""Curated Prompt-11 supplementary package (figures, tables, manifest, checks)."""

from __future__ import annotations

import hashlib
import json
import shutil
import zipfile
from pathlib import Path

from star_evrp.conference_data import ARCHIVE_COMMIT, ARCHIVE_TAG, DISPLAY, FROZEN, inputs_dir
from PIL import Image
from star_evrp.phase4_results import file_sha, git, read_json, require
from star_evrp.phase6_archive import csv_rows, write_bytes, write_csv, write_json
from star_evrp.supplementary_figures import STEMS, captions, draw, load_plot_tables
from star_evrp.supplementary_maps import extract_maps

TABLE_STEMS = (
    "TabS01_robustness_summary",
    "TabS02_target_sensitivity",
    "TabS03_budget_sensitivity",
    "TabS04_sample_sensitivity",
    "TabS05_product_screening_negative",
    "TabS06_e5_timing_summary",
)

CONFERENCE_ROOT = Path("results/conference")
ANCHORS = Path("results/_p11_scratch/conference_hashes_pre.json")


def inspection_contact_sheet(out: Path, width_px: int = 900) -> None:
    folder = out / "checks" / "inspection"
    folder.mkdir(parents=True, exist_ok=True)
    paths = sorted((out / "figures").glob("S*.png"))
    require(paths, "No supplementary PNG exports")
    images = []
    for path in paths:
        with Image.open(path) as page:
            copy = page.convert("RGB")
            copy.thumbnail((width_px // 2, 3000), Image.Resampling.LANCZOS)
            images.append(copy)
    tile_h = max(img.height for img in images) + 24
    sheet = Image.new("RGB", (width_px, tile_h * 2 + 20), "#e7e7e7")
    for index, img in enumerate(images[:4]):
        sheet.paste(img, (8 + (index % 2) * (width_px // 2), 8 + (index // 2) * tile_h))
    sheet.save(folder / "supplementary_contact_sheet.png")


def conference_files(root: Path) -> list[Path]:
    base = root / CONFERENCE_ROOT
    require(base.is_dir(), "Conference package missing")
    return sorted(p for p in base.rglob("*") if p.is_file())


def _norm_digest_row(row) -> tuple[str, str, int]:
    name, digest, size = row
    return name.replace("\\", "/"), digest, int(size)


def hash_conference_tree(root: Path) -> dict:
    files = conference_files(root)
    digests = [(p.relative_to(root).as_posix(), file_sha(p), p.stat().st_size) for p in files]
    aggregate = hashlib.sha256(
        "".join(f"{name}\t{digest}\t{size}\n" for name, digest, size in digests).encode()
    ).hexdigest()
    return dict(n=len(files), aggregate=aggregate, files=digests)


def _digest_set(report: dict) -> set[tuple[str, str, int]]:
    return {_norm_digest_row(row) for row in report["files"]}


def verify_conference_unchanged(root: Path, out: Path) -> dict:
    current = hash_conference_tree(root)
    reference = None
    if ANCHORS.is_file():
        reference = read_json(ANCHORS)
    elif (out / "checks" / "conference_preservation.json").is_file():
        reference = read_json(out / "checks" / "conference_preservation.json")
    check = dict(status="pass", current=current)
    if reference:
        ref_rows = reference.get("files") or []
        require(len(ref_rows) == current["n"], "Conference file count changed")
        require(_digest_set(reference) == _digest_set(current), "results/conference/ byte hashes changed")
        check["reference_aggregate"] = reference.get("aggregate")
        check["aggregate"] = current["aggregate"]
    write_json(out / "checks" / "conference_preservation.json", check)
    return check


def curate_tables(root: Path, out: Path) -> dict:
    p10 = root / "results" / "prompt10" / "tables"
    out_tables = out / "tables"
    out_tables.mkdir(parents=True, exist_ok=True)

    e4 = [
        r for r in csv_rows(p10 / "e4_summary.csv")
        if r["method"] in ("CON", "MWR", "QBR", "STaR-MIN") and float(r["target"]) == 0.95
    ]
    for row in e4:
        row["method"] = "STaR" if row["method"] == "STaR-MIN" else row["method"]
    write_csv(out_tables / f"{TABLE_STEMS[0]}.csv", e4, list(e4[0]))

    e2 = [
        r for r in csv_rows(p10 / "e2_summary.csv")
        if r["method"] in ("CON", "MWR", "QBR", "STaR-MIN")
    ]
    for row in e2:
        row["method"] = "STaR" if row["method"] == "STaR-MIN" else row["method"]
    write_csv(out_tables / f"{TABLE_STEMS[1]}.csv", e2, list(e2[0]))

    e3 = [r for r in csv_rows(p10 / "e3_summary.csv") if r["method"] == "STaR-MIN"]
    for row in e3:
        row["method"] = "STaR"
    write_csv(out_tables / f"{TABLE_STEMS[2]}.csv", e3, list(e3[0]))

    sample = [r for r in csv_rows(p10 / "sample_summary.csv") if r["method"] == "STaR-MIN"]
    for row in sample:
        row["method"] = "STaR"
    write_csv(out_tables / f"{TABLE_STEMS[3]}.csv", sample, list(sample[0]))

    min_row = next(r for r in csv_rows(p10 / "e1_summary.csv") if r["method"] == "STaR-MIN")
    prod_row = next(r for r in csv_rows(p10 / "e1_summary.csv") if r["method"] == "STaR-PROD")
    draw_delta = float(prod_row["mean_search_draws"]) - float(min_row["mean_search_draws"])
    reduction = -100 * draw_delta / float(min_row["mean_search_draws"])
    product = [
        dict(
            comparison="STaR-PROD vs STaR (MIN)",
            mean_R_pct_MIN=min_row["mean_R_pct"],
            mean_R_pct_PROD=prod_row["mean_R_pct"],
            wilson_attained_MIN=min_row["wilson_attained"],
            wilson_attained_PROD=prod_row["wilson_attained"],
            mean_search_draws_MIN=min_row["mean_search_draws"],
            mean_search_draws_PROD=prod_row["mean_search_draws"],
            draw_reduction_pct=reduction,
            mean_wall_ms_MIN=min_row["mean_wall_ms"],
            mean_wall_ms_PROD=prod_row["mean_wall_ms"],
            note="Holdout c64 0.95; identical plans and validation at nominal target",
        )
    ]
    write_csv(out_tables / f"{TABLE_STEMS[4]}.csv", product, list(product[0]))

    e5 = [
        r for r in csv_rows(p10 / "e5_summary.csv")
        if r["method"] in ("STaR-MIN", "STaR-NPP") and r["condition"] == "nominal"
    ]
    for row in e5:
        row["method"] = "STaR" if row["method"] == "STaR-MIN" else "STaR-NPP"
    write_csv(out_tables / f"{TABLE_STEMS[5]}.csv", e5, list(e5[0]))
    return dict(
        tables={stem: file_sha(out_tables / f"{stem}.csv") for stem in TABLE_STEMS},
        anchors=dict(
            e2_star_095=97.31440327445067,
            e4_star_scale=96.00321844032744,
            map_con_R=0.0964,
            map_star_R=0.3153,
            product_draw_reduction_pct=reduction,
        ),
    )


def reconcile_anchors(root: Path, out: Path, table_meta: dict) -> dict:
    """Cross-check curated tables against Prompt 10 source CSVs (section-4 anchors)."""
    p10 = root / "results" / "prompt10" / "tables"
    e1 = {r["method"]: r for r in csv_rows(p10 / "e1_summary.csv")}
    e2 = [
        r for r in csv_rows(p10 / "e2_summary.csv")
        if r["method"] == "STaR-MIN" and float(r["target"]) == 0.95
    ][0]
    e3 = {r["profile"]: r for r in csv_rows(p10 / "e3_summary.csv") if r["method"] == "STaR-MIN"}
    e4 = {
        r["condition"]: r
        for r in csv_rows(p10 / "e4_summary.csv")
        if r["method"] == "STaR-MIN" and float(r["target"]) == 0.95
    }
    sample = {
        int(r["samples"]): r
        for r in csv_rows(p10 / "sample_summary.csv")
        if r["method"] == "STaR-MIN" and r["condition"] == "nominal"
    }
    checks = []

    def near(label, found, expected, tol=1e-9):
        ok = abs(float(found) - float(expected)) <= tol
        checks.append(dict(label=label, found=float(found), expected=float(expected), ok=ok))
        require(ok, f"Anchor mismatch {label}: {found} vs {expected}")

    near("c64_mean_R", e1["STaR-MIN"]["mean_R_pct"], 97.31440327445067, 1e-8)
    near("c64_wilson", e1["STaR-MIN"]["wilson_attained"], 2211, 0)
    near("c64_draws", e1["STaR-MIN"]["mean_search_draws"], 13024.12408444636, 1e-6)
    near("prod_draws", e1["STaR-PROD"]["mean_search_draws"], 13018.554071520895, 1e-6)
    near("e2_095_R", e2["mean_R_pct"], 97.31440327445067, 1e-8)
    near("e3_c24_R", e3["c24"]["mean_R_pct"], 95.81830676432573, 1e-8)
    near("e3_s8192_R", e3["s8192"]["mean_R_pct"], 97.66884963377854, 1e-8)
    near("e4_scale_R", e4["scale125"]["mean_R_pct"], 96.00321844032744, 1e-8)
    near("e4_sigma_R", e4["sigma125"]["mean_R_pct"], 96.99713916415338, 1e-8)
    near("e4_copula_R", e4["copula035"]["mean_R_pct"], 97.32149504523912, 1e-8)
    near("sample_128_R", sample[128]["mean_R_pct"], 95.81475438596492, 1e-8)
    near("sample_512_R", sample[512]["mean_R_pct"], 96.01036842105263, 1e-8)
    near("sample_1024_R", sample[1024]["mean_R_pct"], 96.00494736842106, 1e-8)
    near("map_con_R", table_meta["anchors"]["map_con_R"], 0.0964, 1e-9)
    near("map_star_R", table_meta["anchors"]["map_star_R"], 0.3153, 1e-9)
    report = dict(status="pass", n_checks=len(checks), checks=checks)
    write_json(out / "checks" / "reconciliation.json", report)
    return report


def write_readme(out: Path) -> None:
    text = f"""# STaR-EVRP curated supplementary package (Prompt 11)

Four supplementary figures (**S1–S4**) and curated tables rebuilt from archived Prompt 10 evidence.
No new optimization runs. Main conference exhibits remain under `results/conference/`.

| Figure | Description |
| --- | --- |
| S1 | Holdout charging-repair map (input-rule R2 example + reference C1 extract) |
| S2 | Fixed-plan robustness (e4) |
| S3 | Target/budget/sample sensitivity |
| S4 | Development simulation work vs wall time (e5) |

Archive: `{ARCHIVE_TAG}` · `{ARCHIVE_COMMIT}` · freeze `{FROZEN}`.

Full raw checkpoints: `results/prompt10/` and tag `star-research-archive-v1`.

## Rebuild

```powershell
$env:OPENBLAS_NUM_THREADS='1'; $env:OMP_NUM_THREADS='1'; $env:MKL_NUM_THREADS='1'
python -B scripts/build_supplementary_exhibits.py build --output results/supplementary
```

Does **not** write into `results/conference/`.
"""
    write_bytes(out / "README.md", (text.strip() + "\n").encode("utf-8"))


def write_manifest(out: Path, meta: dict) -> None:
    figures = {
        stem: read_json(out / "figures" / f"{stem}.json")["formats_sha256"]
        for stem in STEMS
        if (out / "figures" / f"{stem}.json").is_file()
    }
    write_json(
        out / "manifest.json",
        dict(
            schema=1,
            prompt="PROMPT_11",
            archive_tag=ARCHIVE_TAG,
            archive_commit=ARCHIVE_COMMIT,
            frozen=FROZEN,
            figures=list(STEMS),
            tables=list(TABLE_STEMS),
            methods=list(DISPLAY),
            git_head=git(Path.cwd(), "rev-parse", "HEAD").decode().strip(),
            sources=meta.get("sources", {}),
            figure_sha256=figures,
            table_sha256=meta.get("tables", {}),
            map_selection=meta.get("map_selection"),
            conference_preservation=meta.get("conference_check", {}).get("current", {}).get("aggregate"),
        ),
    )


def package_zip(root: Path, out: Path, scratch: Path | None = None) -> dict:
    zip_path = out / "STaR_EVRP_SUPPLEMENTARY.zip"
    if zip_path.exists():
        zip_path.unlink()
    include = []
    for folder in ("figures", "tables", "map_data", "checks"):
        base = out / folder
        if base.exists():
            include.extend(p for p in base.rglob("*") if p.is_file())
    for name in ("README.md", "manifest.json"):
        path = out / name
        if path.is_file():
            include.append(path)
    include = [p for p in include if p.resolve() != zip_path.resolve()]
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(include, key=lambda p: p.relative_to(out).as_posix()):
            archive.write(path, path.relative_to(out).as_posix())
    proof = scratch or (root / "results" / "_p11_scratch" / "zip_proof")
    if proof.exists():
        shutil.rmtree(proof)
    proof.mkdir(parents=True)
    with zipfile.ZipFile(zip_path) as archive:
        archive.extractall(proof)
        names = set(archive.namelist())
    require(any(n.startswith("figures/S1") for n in names), "ZIP missing S1")
    require(not any("raw/" in n for n in names), "ZIP must not embed raw checkpoints")
    meta = dict(zip_sha256=file_sha(zip_path), members=len(names), path=zip_path.as_posix())
    write_json(out / "checks" / "zip_envelope.json", meta)
    return meta


def build(root: Path, out: Path, width: float = 178) -> dict:
    require(out.resolve() != (root / CONFERENCE_ROOT).resolve(), "Must not build into results/conference")
    require(not str(out.resolve()).startswith(str((root / CONFERENCE_ROOT).resolve())), "Unsafe output")
    out.mkdir(parents=True, exist_ok=True)
    conference = verify_conference_unchanged(root, out)
    maps = extract_maps(root, out)
    tables = curate_tables(root, out)
    # Map reliabilities into table anchors for the shared reconciler.
    tables["anchors"]["map_con_R"] = next(m["reliability"] for m in maps["holdout"]["metrics"] if m["method"] == "CON")
    tables["anchors"]["map_star_R"] = next(m["reliability"] for m in maps["holdout"]["metrics"] if m["method"] == "STaR")
    reconciliation = reconcile_anchors(root, out, tables)
    plot_data = load_plot_tables(root)
    plot_data["maps"] = maps
    plot_data["tables"] = root / "results" / "prompt10" / "tables"
    labels = captions(plot_data)
    draw(root, out, plot_data, width, labels)
    write_readme(out)
    meta = dict(
        map_selection=maps["selection"],
        conference_check=conference,
        tables=tables["tables"],
        reconciliation=reconciliation,
        sources={
            "conference_inputs": file_sha(inputs_dir(root) / "snapshot_manifest.json"),
            "prompt10_manifest": file_sha(root / "results/prompt10/manifest.json"),
        },
    )
    write_manifest(out, meta)
    inspection_contact_sheet(out)
    package_zip(root, out)
    write_json(
        out / "checks" / "build_summary.json",
        dict(status="pass", figures=len(STEMS), tables=len(TABLE_STEMS), reconciliation=reconciliation["status"]),
    )
    return meta