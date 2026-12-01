"""Prompt-13 final results: clean PNG figures + Markdown tables only.

Active outputs live under results/paper_results/ and results/supplementary_results/.
Builder inputs are read from reproducibility/evidence/ (not from results/).
"""

from __future__ import annotations

import csv
import hashlib
import json
from io import BytesIO
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.transforms import Bbox
from PIL import Image

from star_evrp.conference_data import load_snapshot
from star_evrp.conference_figures import (
    AMBER,
    BLUE,
    COLORS,
    GRID,
    NAVY,
    PURPLE,
    SLATE,
    STYLE,
    TEAL,
    arrow_leg,
)
from star_evrp.phase4_results import file_sha, require
from star_evrp.phase6_archive import write_bytes, write_json

METHODS = ("CON", "MWR", "QBR", "STaR")
PAPER_FIGS = (
    "Fig01_spatial_charging_repair",
    "Fig02_comparative_reliability",
    "Fig03_charging_complexity",
    "Fig04_progressive_evaluation",
)
PAPER_TABS = (
    "Tab01_experimental_configuration",
    "Tab02_method_comparison",
    "Tab03_component_ablation",
)
SUPP_FIGS = (
    "FigS01_robustness",
    "FigS02_target_sensitivity",
    "FigS03_search_budget",
    "FigS04_simulation_work_and_runtime",
)
SUPP_TABS = (
    "TabS01_robustness_summary",
    "TabS02_target_sensitivity",
    "TabS03_budget_sensitivity",
    "TabS04_sample_sensitivity",
    "TabS05_product_screening_negative",
    "TabS06_runtime_summary",
)
FORBIDDEN = (
    "FSPC", "SLS", "AS1", "FT-SAA", "FT_SAA",
    "STaR-MIN", "STaR-PROD", "STaR-NPP",
    "sigma125", "scale125", "copula035", "log sigma", "copula",
)
CONDITIONS = (
    ("nominal", "Normal conditions"),
    ("scale125", "Longer waits"),
    ("sigma125", "More variable waits"),
    ("copula035", "Correlated waits"),
)
FINAL_STYLE = {
    **STYLE,
    "font.size": 9.5,
    "axes.titlesize": 11.0,
    "axes.labelsize": 10.0,
    "xtick.labelsize": 9.0,
    "ytick.labelsize": 9.0,
    "svg.hashsalt": "star-final-p13",
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def evidence_root(root: Path) -> Path:
    path = root / "reproducibility" / "evidence"
    require(path.is_dir(), "Missing reproducibility/evidence/")
    return path


def paper_dir(root: Path) -> Path:
    return root / "results" / "paper_results"


def supp_dir(root: Path) -> Path:
    return root / "results" / "supplementary_results"


def wide_figure(width_in: float = 11.5, height_in: float = 5.2):
    return plt.figure(figsize=(width_in, height_in), dpi=300)


def assert_clean_text(fig, stem: str) -> None:
    """Reject gray explanatory footers and text collisions before export."""
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    w, h = fig.canvas.get_width_height()
    boxes = []
    artists = list(fig.texts) + [t for ax in fig.axes for t in ax.texts]
    artists += [ax.title for ax in fig.axes]
    if getattr(fig, "_suptitle", None) is not None:
        artists.append(fig._suptitle)
    for artist in artists:
        try:
            text = artist.get_text()
            if not text or not str(text).strip() or not artist.get_visible():
                continue
            color = artist.get_color()
            low = str(text).lower()
            for token in FORBIDDEN:
                require(token.lower() not in low, f"Forbidden token {token!r} in {stem}: {text!r}")
            # Reject long slate/gray explanatory paragraphs (not data series labels).
            if isinstance(color, str) and color.lower() in {SLATE.lower(), "#64748b", "gray", "grey"}:
                require(
                    len(str(text).strip()) < 28,
                    f"Gray explanatory text in {stem}: {text!r}",
                )
            require("fig.text" not in low, f"Unexpected fig.text mention in {stem}")
            bb = artist.get_window_extent(renderer=renderer)
            boxes.append((str(text).replace("\n", " ")[:64], bb, artist))
            require(
                bb.x0 >= -6 and bb.y0 >= -6 and bb.x1 <= w + 6 and bb.y1 <= h + 6,
                f"Clipped text {text!r} in {stem}",
            )
        except Exception as exc:  # noqa: BLE001 — surface as require failure
            if "Clipped" in str(exc) or "Forbidden" in str(exc) or "Gray" in str(exc):
                raise
            continue
    overlaps = []
    for i, (t1, b1, a1) in enumerate(boxes):
        for t2, b2, a2 in boxes[i + 1 :]:
            if a1 is a2:
                continue
            inter = Bbox.intersection(b1, b2)
            if inter is not None and inter.width > 10 and inter.height > 10:
                overlaps.append((t1, t2))
    require(not overlaps, f"Text overlap in {stem}: {overlaps[:8]}")


def export_png(fig, path: Path, stem: str, min_width: int = 2400) -> dict:
    assert_clean_text(fig, stem)
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=300, facecolor="white",
                metadata={"Software": "STaR-EVRP final results"},
                bbox_inches=None, pad_inches=0.12)
    content = buf.getvalue()
    img = Image.open(BytesIO(content))
    require(img.size[0] >= min_width, f"{stem} width {img.size[0]} < {min_width}")
    path.parent.mkdir(parents=True, exist_ok=True)
    write_bytes(path, content)
    plt.close(fig)
    return dict(stem=stem, path=str(path), sha256=sha256_file(path), size=img.size)


def load_supp_tables(root: Path) -> dict[str, list[dict]]:
    curated = evidence_root(root) / "prompt10_tables" / "curated_prompt11"
    raw = evidence_root(root) / "prompt10_tables"
    mapping = {
        "TabS01_robustness_summary": "TabS01_robustness_summary.csv",
        "TabS02_target_sensitivity": "TabS02_target_sensitivity.csv",
        "TabS03_budget_sensitivity": "TabS03_budget_sensitivity.csv",
        "TabS04_sample_sensitivity": "TabS04_sample_sensitivity.csv",
        "TabS05_product_screening_negative": "TabS05_product_screening_negative.csv",
        "TabS06_runtime_summary": "TabS06_runtime_summary.csv",
    }
    # Fallbacks for older curated names.
    aliases = {
        "TabS06_runtime_summary": ("TabS06_e5_timing_summary.csv", "e5_summary.csv"),
    }
    out = {}
    for stem, name in mapping.items():
        path = curated / name
        if not path.is_file():
            for alt in aliases.get(stem, ()):
                for base in (curated, raw):
                    cand = base / alt
                    if cand.is_file():
                        path = cand
                        break
                if path.is_file():
                    break
        require(path.is_file(), f"Missing supplementary table source for {stem}")
        out[stem] = read_csv(path)
        out[f"_{stem}_path"] = path
    return out


def _md_escape(value) -> str:
    text = "" if value is None else str(value)
    return text.replace("|", "\\|").replace("\n", " ")


def write_md_table(path: Path, headers: list[str], rows: list[list], notes: list[str] | None = None) -> None:
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(_md_escape(c) for c in row) + " |")
    if notes:
        lines.append("")
        lines.append("Notes:")
        for note in notes:
            lines.append(f"- {note}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_paper_tables(root: Path, data: dict) -> list[Path]:
    out = paper_dir(root)
    source = evidence_root(root) / "paper_tables_source"
    written = []

    # Prefer archived Markdown (already scientific); enrich notes if short.
    tab01_src = source / "Tab01_experimental_configuration.md"
    tab01 = out / "Tab01_experimental_configuration.md"
    if tab01_src.is_file():
        text = tab01_src.read_text(encoding="utf-8").rstrip() + "\n\n"
        text += (
            "Notes:\n"
            "- Holdout analysis cohort: 2,321 charging-exposed routes from 96 instances "
            "(48 parents).\n"
            "- Reliability target is individual (per-route); Wilson attainment is one-sided 95%.\n"
            "- Source: reproducibility/evidence/conference_inputs/ (Prompt 09 snapshot).\n"
        )
        tab01.write_text(text, encoding="utf-8")
    written.append(tab01)

    methods = data["comparison"]
    write_md_table(
        out / "Tab02_method_comparison.md",
        ["Method", "Mean R (%)", "Attained", "Full return", "Trials", "Search draws", "Wall (ms)"],
        [
            [
                r["method"],
                f"{r['reliability_pct']:.2f}",
                f"{r['attained']}/{r['n']}",
                f"{r['completion']:,.2f}",
                f"{r['trials']:.2f}",
                f"{r['draws']:,.0f}",
                f"{r['wall_ms']:.2f}",
            ]
            for r in methods
        ],
        notes=[
            "Cohort: original holdout, 2,321 charging-exposed routes.",
            "Attained = routes meeting the one-sided 95% Wilson lower bound for the 95% reliability target.",
            "Full return = unconditional mean completion including late trajectories.",
            "Search draws = mean incremental stochastic search simulations (0 for CON/MWR/QBR).",
            "Source CSV: method_summary.csv in reproducibility/evidence/conference_inputs/.",
        ],
    )
    written.append(out / "Tab02_method_comparison.md")

    write_md_table(
        out / "Tab03_component_ablation.md",
        ["Component removed", "Mean R (%)", "Attained", "Search draws", "Draw difference", "Reliability loss (pp)"],
        [
            [
                r["component"],
                f"{r['reliability_pct']:.2f}",
                f"{r['attained']}/{r['n']}",
                f"{r['draws']:,.0f}",
                "—" if r["draw_delta"] is None else f"{r['draw_delta']:+,.0f}",
                "—" if r["loss_pp"] is None else f"{r['loss_pp']:.3f}",
            ]
            for r in data["ablation"]
        ],
        notes=[
            "Rows are settings of STaR with one component removed, not additional benchmark methods.",
            "Progressive-evaluation removal increases mean search draws with identical recorded reliability/attainment/completion.",
            "Source CSV: ablation_summary.csv in reproducibility/evidence/conference_inputs/.",
        ],
    )
    written.append(out / "Tab03_component_ablation.md")
    return written


def _fmt_pct(value: float, digits: int = 3) -> str:
    return f"{float(value):.{digits}f}"


def write_supp_tables(root: Path, tables: dict) -> list[Path]:
    out = supp_dir(root)
    written = []

    cond_label = dict(CONDITIONS)
    rows = []
    for r in tables["TabS01_robustness_summary"]:
        if r["method"] not in METHODS or float(r["target"]) != 0.95:
            continue
        rows.append([
            r["method"],
            cond_label.get(r["condition"], r["condition"]),
            _fmt_pct(r["mean_R_pct"]),
            int(float(r["wilson_attained"])),
            int(float(r["point_attained"])),
            _fmt_pct(r["mean_full_return"], 2),
            _fmt_pct(r["mean_search_draws"], 1),
            _fmt_pct(r["median_wall_ms"], 2),
        ])
    write_md_table(
        out / "TabS01_robustness_summary.md",
        ["Method", "Condition", "Mean R (%)", "Wilson attained", "Point attained",
         "Mean full return", "Mean search draws", "Median wall (ms)"],
        rows,
        notes=[
            "Fixed saved plans validated under four synthetic waiting-time settings; n = 2,321 routes.",
            "Longer waits = visit-wait scale ×1.25; More variable waits = log-scale SD ×1.25; "
            "Correlated waits = Gaussian copula correlation 0.35.",
            "QBR can exceed STaR on Wilson attainment under some stresses; both metrics are reported.",
            f"Source: {tables['_TabS01_robustness_summary_path']}.",
        ],
    )
    written.append(out / "TabS01_robustness_summary.md")

    rows = []
    for r in tables["TabS02_target_sensitivity"]:
        if r["method"] not in METHODS:
            continue
        rows.append([
            r["method"],
            f"{100 * float(r['target']):.0f}%",
            _fmt_pct(r["mean_R_pct"]),
            int(float(r["wilson_attained"])),
            int(float(r["point_attained"])),
            _fmt_pct(r["mean_search_draws"], 1),
        ])
    write_md_table(
        out / "TabS02_target_sensitivity.md",
        ["Method", "Target", "Mean R (%)", "Wilson attained", "Point attained", "Mean search draws"],
        rows,
        notes=[
            "Targets 90/95/99% use the corresponding one-sided Wilson attainment criterion.",
            "CON and MWR plans are fixed across targets; QBR and STaR reoptimize with the target.",
            "Higher targets need not increase attainment counts.",
            f"Source: {tables['_TabS02_target_sensitivity_path']}.",
        ],
    )
    written.append(out / "TabS02_target_sensitivity.md")

    profile_label = {
        "c24": "24 candidates",
        "c64": "64 candidates (default)",
        "c64_seed2": "64 candidates (alternate seed)",
        "s8192": "128 candidates / 8,192 simulations",
    }
    rows = []
    for r in tables["TabS03_budget_sensitivity"]:
        if r["method"] not in ("STaR", "STaR-MIN"):
            continue
        rows.append([
            profile_label.get(r["profile"], r["profile"]),
            _fmt_pct(r["mean_R_pct"]),
            int(float(r["wilson_attained"])),
            _fmt_pct(r["mean_search_draws"], 1),
            _fmt_pct(r["median_wall_ms"], 2),
        ])
    write_md_table(
        out / "TabS03_budget_sensitivity.md",
        ["STaR setting", "Mean R (%)", "Wilson attained", "Mean search draws", "Median wall (ms)"],
        rows,
        notes=[
            "Discrete archived settings of original STaR; the third setting changes both candidate and simulation limits.",
            "Do not interpret as an isolated causal budget curve; no fitted trendline.",
            f"Source: {tables['_TabS03_budget_sensitivity_path']}.",
        ],
    )
    written.append(out / "TabS03_budget_sensitivity.md")

    rows = []
    for r in tables["TabS04_sample_sensitivity"]:
        rows.append([
            r.get("method", "STaR"),
            int(float(r["samples"])),
            int(float(r["n"])),
            _fmt_pct(r["mean_R_pct"]),
            int(float(r["wilson_attained"])),
            _fmt_pct(r["mean_search_draws"], 1),
            _fmt_pct(r["median_wall_ms"], 2),
        ])
    write_md_table(
        out / "TabS04_sample_sensitivity.md",
        ["Method", "Search samples", "Routes", "Mean R (%)", "Wilson attained",
         "Mean search draws", "Median wall (ms)"],
        rows,
        notes=[
            "Sample-size diagnostic for original STaR on the development cohort; preserve all archived rows.",
            f"Source: {tables['_TabS04_sample_sensitivity_path']}.",
        ],
    )
    written.append(out / "TabS04_sample_sensitivity.md")

    # Readable rewrite of the known single-row diagnostic.
    r0 = tables["TabS05_product_screening_negative"][0]
    write_md_table(
        out / "TabS05_product_screening_negative.md",
        ["Comparison", "Mean R MIN (%)", "Mean R PROD (%)", "Wilson MIN", "Wilson PROD",
         "Draws MIN", "Draws PROD", "Draw reduction (%)", "Note"],
        [[
            "Product-bound vs minimum screening (same STaR method)",
            _fmt_pct(r0["mean_R_pct_MIN"]),
            _fmt_pct(r0["mean_R_pct_PROD"]),
            int(float(r0["wilson_attained_MIN"])),
            int(float(r0["wilson_attained_PROD"])),
            _fmt_pct(r0["mean_search_draws_MIN"], 1),
            _fmt_pct(r0["mean_search_draws_PROD"], 1),
            _fmt_pct(r0["draw_reduction_pct"], 3),
            r0.get("note", ""),
        ]],
        notes=[
            "Screening-component diagnostic only — not a new benchmark method.",
            "At holdout c64 / 0.95: identical plans and reliability; ~5.57 fewer draws (0.043%); no reliable elapsed-time benefit.",
            "Product-bound screening is not promoted to the default.",
            f"Source: {tables['_TabS05_product_screening_negative_path']}.",
        ],
    )
    written.append(out / "TabS05_product_screening_negative.md")

    label = {"STaR": "Early stopping", "STaR-NPP": "Full evaluation", "STaR-MIN": "Early stopping"}
    rows = []
    for r in tables["TabS06_runtime_summary"]:
        method = r["method"]
        rows.append([
            label.get(method, method),
            int(float(r["n"])),
            _fmt_pct(r["mean_R_pct"]),
            int(float(r["wilson_attained"])),
            _fmt_pct(r["mean_search_draws"], 1),
            _fmt_pct(r["median_wall_ms"], 3),
            _fmt_pct(r["mean_wall_ms"], 3),
        ])
    write_md_table(
        out / "TabS06_runtime_summary.md",
        ["STaR setting", "Route-repeats", "Mean R (%)", "Wilson attained",
         "Mean search draws", "Median wall (ms)", "Mean wall (ms)"],
        rows,
        notes=[
            "Controlled serial development timing panel (570 routes × 3 repeats), not holdout wall times.",
            "Early stopping reduces mean simulations (~28.3%) with identical plans/scores; no runtime speedup claim.",
            "Paired mean route-median elapsed effect is documented in docs/RESULTS_GUIDE.md.",
            f"Source: {tables['_TabS06_runtime_summary_path']}.",
        ],
    )
    written.append(out / "TabS06_runtime_summary.md")
    return written


def fig01_map(data: dict):
    example = data["example"]
    fig = wide_figure(11.8, 5.6)
    axes = fig.subplots(1, 2)
    fig.subplots_adjust(left=0.06, right=0.98, top=0.86, bottom=0.20, wspace=0.18)
    maps = {k: [s for s in example["stops"] if s["plan"] == k] for k in ("CON", "STaR")}
    xy = [(s["x"], s["y"]) for s in example["stops"]]
    xmin, ymin = np.min(xy, axis=0) - 28
    xmax, ymax = np.max(xy, axis=0) + 28
    metrics = {m["method"]: m for m in example["metrics"]}
    charges = {(r["plan"], r["node"]): r for r in example["charges"]}
    customer_offsets = {
        ("CON", 1): (10, -18), ("CON", 2): (12, 8),
        ("STaR", 1): (10, -18), ("STaR", 2): (12, 8),
    }
    station_offsets = {"CON": (18, -36), "STaR": (18, 18)}
    types = {"customer": ("o", BLUE, 36), "station": ("s", AMBER, 58), "depot": ("D", NAVY, 64)}

    for ax, method, letter in ((axes[0], "CON", "a"), (axes[1], "STaR", "b")):
        path = maps[method]
        color = COLORS[method]
        used = {s["node"] for s in path}
        faint = [
            n for n in example["nodes"]
            if n["type"] == "station" and n["node"] not in used
            and xmin - 40 <= n["x"] <= xmax + 40 and ymin - 40 <= n["y"] <= ymax + 40
        ]
        if faint:
            ax.scatter(
                [n["x"] for n in faint], [n["y"] for n in faint],
                s=10, marker="s", c="#E8EDF2", edgecolors="none", zorder=1,
            )
        xs, ys = [s["x"] for s in path], [s["y"] for s in path]
        if method == "CON":
            ax.plot(xs, ys, ls=(0, (3.5, 2.2)), color=color, lw=1.7, zorder=3)
        else:
            ax.plot(xs, ys, ls="-", color=color, lw=1.7, zorder=3)
        for left, right in zip(path, path[1:]):
            arrow_leg(ax, left, right, color)
        for kind, (marker, face, size) in types.items():
            pts = [s for s in path if s["type"] == kind]
            ax.scatter(
                [s["x"] for s in pts], [s["y"] for s in pts],
                s=size, marker=marker, c=face, edgecolors="white", linewidths=0.55, zorder=5,
            )
        for stop in [s for s in path if s["type"] == "customer"]:
            dx, dy = customer_offsets.get((method, stop["customer_order"]), (6, 6))
            ax.annotate(
                str(stop["customer_order"]), (stop["x"], stop["y"]),
                xytext=(dx, dy), textcoords="offset points", fontsize=9.0, color=NAVY, zorder=8,
            )
        station = next(s for s in path if s["type"] == "station")
        charge = charges[method, station["node"]]["charged"]
        ox, oy = station_offsets[method]
        ax.annotate(
            f"Station {station['node']}\n{charge:.1f} energy units",
            (station["x"], station["y"]),
            xytext=(ox, oy), textcoords="offset points",
            fontsize=8.5, color=NAVY, zorder=9,
            arrowprops=dict(arrowstyle="-", color=SLATE, lw=0.7),
            bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="#CBD5E1", lw=0.55),
        )
        rel = 100.0 * metrics[method]["reliability"]
        ax.set_title(
            f"({letter}) {method} — Observed reliability: {rel:.1f}%",
            loc="left", pad=8, fontsize=11.0, fontweight="bold", color=NAVY,
        )
        ax.set_xlim(xmin, xmax)
        ax.set_ylim(ymin, ymax)
        ax.set_aspect("equal", adjustable="box")
        ax.set_xlabel("x")
        if letter == "a":
            ax.set_ylabel("y")
        ax.grid(color=GRID, lw=0.45)

    handles = [
        Line2D([0], [0], color=SLATE, lw=1.7, ls=(0, (3, 2)), label="CON path"),
        Line2D([0], [0], color=TEAL, lw=1.7, label="STaR path"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor=BLUE, markersize=7, label="Customer"),
        Line2D([0], [0], marker="s", color="w", markerfacecolor=AMBER, markersize=7, label="Station"),
        Line2D([0], [0], marker="D", color="w", markerfacecolor=NAVY, markersize=7, label="Depot"),
    ]
    fig.legend(
        handles=handles, loc="lower center", ncol=5, frameon=False, fontsize=9.0,
        bbox_to_anchor=(0.5, 0.02),
    )
    return fig


def fig02_compare(data: dict):
    fig = wide_figure(11.8, 5.0)
    grid = fig.add_gridspec(1, 2, left=0.08, right=0.98, top=0.88, bottom=0.14,
                            width_ratios=(1.0, 1.45), wspace=0.32)
    ax0 = fig.add_subplot(grid[0, 0])
    ax1 = fig.add_subplot(grid[0, 1])
    methods = data["comparison"]
    names = [r["method"] for r in methods]
    values = [r["reliability_pct"] for r in methods]
    bars = ax0.bar(names, values, color=[COLORS[n] for n in names], width=0.72,
                   edgecolor="white", linewidth=0.4, zorder=2)
    ax0.axhline(95, color=SLATE, lw=1.0, ls=(0, (2.5, 1.8)), zorder=1)
    ax0.set_ylim(0, 115)
    ax0.set_ylabel("Mean route reliability (%)")
    ax0.set_title("(a) Mean reliability", loc="left", fontweight="bold", color=NAVY, pad=8)
    for bar, value in zip(bars, values):
        lift = 2.2 if abs(value - 95.0) < 0.4 else 1.4
        ax0.text(bar.get_x() + bar.get_width() / 2, value + lift, f"{value:.2f}",
                 ha="center", va="bottom", fontsize=9.0, color=NAVY)
    # Succinct essential qualifier on the axis (not a gray paragraph footer).
    ax0.text(0.98, 0.08, "95% route target", transform=ax0.transAxes,
             ha="right", va="bottom", fontsize=8.0, color=NAVY)
    ax0.grid(axis="y", color=GRID, lw=0.5)

    paired = data["paired"]
    y = np.arange(len(paired))[::-1]
    for i, row in enumerate(paired):
        yi = y[i]
        ax1.errorbar(
            row["mean_pp"], yi,
            xerr=[[row["mean_pp"] - row["lo95_pp"]], [row["hi95_pp"] - row["mean_pp"]]],
            fmt="o", color=COLORS["STaR"], ecolor=SLATE, elinewidth=1.2,
            capsize=3.4, markersize=6.0, zorder=3,
        )
        label = f'{row["mean_pp"]:+.2f} [{row["lo95_pp"]:+.2f}, {row["hi95_pp"]:+.2f}]'
        if row["comparison"] == "CON":
            ax1.annotate(
                label, xy=(row["lo95_pp"], yi), xytext=(-7, 0), textcoords="offset points",
                va="center", ha="right", fontsize=8.0, color=NAVY,
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.92),
            )
        else:
            ax1.annotate(
                label, xy=(row["hi95_pp"], yi), xytext=(7, 0), textcoords="offset points",
                va="center", ha="left", fontsize=8.0, color=NAVY,
            )
    ax1.axvline(0, color=SLATE, lw=0.9, ls=(0, (2, 2)), zorder=1)
    ax1.set_yticks(y)
    ax1.set_yticklabels([f"STaR − {r['comparison']}" for r in paired])
    ax1.set_xlabel("Reliability difference (pp)")
    ax1.set_title("(b) Paired differences", loc="left", fontweight="bold", color=NAVY, pad=8)
    short_right = max(r["hi95_pp"] for r in paired if r["comparison"] != "CON") + 8.0
    long_right = max(r["hi95_pp"] for r in paired) + 2.0
    ax1.set_xlim(-0.8, max(short_right, long_right))
    ax1.set_ylim(-0.45, len(paired) - 0.45)
    ax1.grid(axis="x", color=GRID, lw=0.5)
    return fig


def fig03_complexity(data: dict):
    fig = wide_figure(11.8, 5.0)
    ax0, ax1 = fig.subplots(1, 2)
    fig.subplots_adjust(left=0.09, right=0.98, top=0.88, bottom=0.16, wspace=0.32)
    bins = data["complexity"]
    labels = [f"{r['bin']}\n(n={r['n']:,})" for r in bins]
    x = np.arange(len(bins))
    means = [r["mean_pp"] for r in bins]
    yerr = np.array([
        [r["mean_pp"] - r["lo95_pp"] for r in bins],
        [r["hi95_pp"] - r["mean_pp"] for r in bins],
    ])
    ax0.bar(x, means, color=TEAL, width=0.62, edgecolor="white", zorder=2)
    ax0.errorbar(x, means, yerr=yerr, fmt="none", ecolor=NAVY, elinewidth=1.0, capsize=3, zorder=3)
    ax0.set_xticks(x, labels)
    ax0.set_ylabel("STaR − CON reliability (pp)")
    ax0.set_xlabel("Original charging visits")
    ax0.axhline(0, color=SLATE, lw=0.7, ls=(0, (2, 2)))
    for i, r in enumerate(bins):
        ax0.text(i, r["hi95_pp"] + 0.9, f'{r["mean_pp"]:.2f}', ha="center", fontsize=9.0, color=NAVY)
    ax0.set_title("(a) Reliability gain", loc="left", fontweight="bold", color=NAVY, pad=8)
    ax0.grid(axis="y", color=GRID, lw=0.5)

    rates = [r["nonattainment_pct"] for r in bins]
    ax1.bar(x, rates, color=AMBER, width=0.62, edgecolor="white", zorder=2, alpha=0.92)
    ax1.set_xticks(x, labels)
    ax1.set_ylabel("STaR Wilson nonattainment (%)")
    ax1.set_xlabel("Original charging visits")
    ax1.set_ylim(0, max(rates) * 1.32)
    for i, r in enumerate(bins):
        ax1.text(
            i, rates[i] + 0.45,
            f'{rates[i]:.2f}%\n({r["nonattained"]}/{r["n"]:,})',
            ha="center", fontsize=8.2, color=NAVY,
        )
    ax1.set_title("(b) Remaining nonattainment", loc="left", fontweight="bold", color=NAVY, pad=8)
    ax1.grid(axis="y", color=GRID, lw=0.5)
    return fig


def fig04_progressive(data: dict):
    fig = wide_figure(10.5, 4.2)
    ax = fig.add_axes([0.28, 0.24, 0.55, 0.58])
    npp = data["npp"]
    labels = ["STaR — early stopping", "STaR — full evaluation"]
    values = [npp["full_draws"], npp["npp_draws"]]
    colors = [TEAL, "#94A3B8"]
    y = np.arange(len(labels))[::-1]
    ax.barh(y, values, color=colors, height=0.52, edgecolor="white")
    ax.set_yticks(y, labels)
    ax.set_xlabel("Mean incremental search draws")
    ax.set_xlim(0, max(values) * 1.28)
    for yi, value in zip(y, values):
        ax.text(value + max(values) * 0.02, yi, f"{value:,.0f}", va="center", fontsize=10.0, color=NAVY)
    ax.set_title(
        f"Progressive evaluation  ·  {npp['reduction_pct']:.1f}% fewer draws",
        loc="left", pad=10, fontsize=12.0, fontweight="bold", color=NAVY,
    )
    ax.grid(axis="x", color=GRID, lw=0.5)
    return fig


def figs01_robustness(tables: dict):
    fig = wide_figure(12.0, 5.4)
    ax0 = fig.add_axes([0.08, 0.14, 0.40, 0.68])
    ax1 = fig.add_axes([0.56, 0.14, 0.40, 0.68])
    x = np.arange(len(CONDITIONS))
    width = 0.18
    rows = tables["TabS01_robustness_summary"]
    handles = []

    for i, method in enumerate(METHODS):
        means, attained = [], []
        for cond, _ in CONDITIONS:
            row = next(
                r for r in rows
                if r["method"] == method and r["condition"] == cond and float(r["target"]) == 0.95
            )
            means.append(float(row["mean_R_pct"]))
            attained.append(int(float(row["wilson_attained"])))
        xpos = x + (i - 1.5) * width
        line, = ax0.plot(x, means, marker="o", ms=7, lw=1.8, color=COLORS[method], zorder=3)
        ax1.bar(xpos, attained, width=width, color=COLORS[method], edgecolor="white", zorder=2)
        handles.append(line)

    ax0.set_xticks(x, [lab for _, lab in CONDITIONS], fontsize=8.5)
    ax0.set_ylabel("Mean route reliability (%)")
    ax0.set_ylim(70, 102)
    ax0.axhline(95, color=SLATE, lw=0.95, ls=(0, (2.5, 1.8)), zorder=1)
    ax0.set_title("(a) Mean reliability", loc="left", fontweight="bold", color=NAVY, pad=8)
    ax0.grid(axis="y", color=GRID, lw=0.5)

    ax1.set_xticks(x, [lab for _, lab in CONDITIONS], fontsize=8.5)
    ax1.set_ylabel("Routes meeting the reliability target")
    ax1.set_ylim(0, 2500)
    ax1.set_title("(b) Target attainment", loc="left", fontweight="bold", color=NAVY, pad=8)
    ax1.grid(axis="y", color=GRID, lw=0.5)
    fig.legend(
        handles, list(METHODS), loc="upper center", ncol=4, frameon=False, fontsize=9.0,
        bbox_to_anchor=(0.5, 0.98),
    )
    return fig


def figs02_targets(tables: dict):
    fig = wide_figure(12.0, 5.2)
    ax0 = fig.add_axes([0.09, 0.14, 0.38, 0.68])
    ax1 = fig.add_axes([0.58, 0.14, 0.38, 0.68])
    targets = (0.90, 0.95, 0.99)
    rows = tables["TabS02_target_sensitivity"]
    handles = []
    for method, marker in (("QBR", "s"), ("STaR", "o")):
        ys = [
            float(next(r for r in rows if r["method"] == method and float(r["target"]) == t)["mean_R_pct"])
            for t in targets
        ]
        atts = [
            int(float(next(r for r in rows if r["method"] == method and float(r["target"]) == t)["wilson_attained"]))
            for t in targets
        ]
        (line0,) = ax0.plot(
            targets, ys, marker=marker, ms=8, lw=2.0, color=COLORS[method],
            mfc="white" if method == "STaR" else COLORS[method],
        )
        ax1.plot(
            targets, atts, marker=marker, ms=8, lw=2.0, color=COLORS[method],
            mfc="white" if method == "STaR" else COLORS[method],
        )
        handles.append(line0)
        for t, y, a in zip(targets, ys, atts):
            ax0.text(t, y + 0.10, f"{y:.2f}", ha="center", fontsize=8.2, color=NAVY)
            ax1.text(t, a + 6, f"{a}", ha="center", fontsize=8.2, color=NAVY)

    for ax, ylab, title in (
        (ax0, "Observed mean reliability (%)", "(a) Mean reliability"),
        (ax1, "Routes meeting the target", "(b) Target attainment"),
    ):
        ax.set_xticks(targets, ["90%", "95%", "99%"])
        ax.set_xlim(0.885, 1.005)
        ax.set_xlabel("Reliability target")
        ax.set_ylabel(ylab)
        ax.set_title(title, loc="left", fontweight="bold", color=NAVY, pad=8)
        ax.grid(color=GRID, lw=0.5)
    ax0.set_ylim(94.0, 98.2)
    ax1.set_ylim(2100, 2260)
    fig.legend(
        handles, ["QBR", "STaR"], loc="upper center", ncol=2, frameon=False, fontsize=9.0,
        bbox_to_anchor=(0.5, 0.98),
    )
    return fig


def figs03_budget(tables: dict):
    fig = wide_figure(11.0, 5.2)
    ax = fig.add_axes([0.12, 0.14, 0.78, 0.74])
    profiles = (
        ("c24", "24 candidates"),
        ("c64", "64 candidates (default)"),
        ("s8192", "128 candidates / 8,192 simulations"),
    )
    rows = tables["TabS03_budget_sensitivity"]
    xs, ys, labels = [], [], []
    for profile, label in profiles:
        row = next(r for r in rows if r["profile"] == profile)
        xs.append(float(row["mean_search_draws"]))
        ys.append(float(row["mean_R_pct"]))
        labels.append(label)
    ax.scatter(xs, ys, s=120, color=TEAL, zorder=3, edgecolors="white", linewidths=1.0)
    offsets = {
        "24 candidates": (14, -34),
        "64 candidates (default)": (14, -34),
        "128 candidates / 8,192 simulations": (-14, 16),
    }
    for x, y, label in zip(xs, ys, labels):
        dx, dy = offsets[label]
        ax.annotate(
            f"{label}\n{y:.3f}%",
            (x, y), textcoords="offset points", xytext=(dx, dy),
            ha="left" if dx >= 0 else "right", fontsize=9.0, color=NAVY,
        )
    ax.set_xlabel("Mean search simulations")
    ax.set_ylabel("Mean route reliability (%)")
    ax.set_title("STaR search-effort settings", loc="left", fontweight="bold", color=NAVY, pad=10)
    ax.set_xlim(min(xs) - 1500, max(xs) + 1800)
    ax.set_ylim(min(ys) - 0.7, max(ys) + 0.9)
    ax.grid(color=GRID, lw=0.5)
    return fig


def figs04_runtime(tables: dict):
    fig = wide_figure(11.5, 4.6)
    ax0 = fig.add_axes([0.14, 0.22, 0.34, 0.60])
    ax1 = fig.add_axes([0.58, 0.22, 0.34, 0.60])
    rows = tables["TabS06_runtime_summary"]
    early = next(r for r in rows if r["method"] in ("STaR", "STaR-MIN"))
    full = next(r for r in rows if r["method"] == "STaR-NPP")
    labels = ["Early stopping", "Full evaluation"]
    draws = [float(early["mean_search_draws"]), float(full["mean_search_draws"])]
    times = [float(early["median_wall_ms"]), float(full["median_wall_ms"])]
    y = np.arange(2)[::-1]
    colors = [TEAL, "#94A3B8"]

    ax0.barh(y, draws, color=colors, height=0.55, edgecolor="white")
    ax0.set_yticks(y, labels)
    ax0.set_xlabel("Mean search simulations")
    ax0.set_title("Search simulations", loc="left", fontweight="bold", color=NAVY, pad=8)
    for yi, v in zip(y, draws):
        ax0.text(v + 250, yi, f"{v:,.0f}", va="center", fontsize=10.0, color=NAVY)
    ax0.set_xlim(0, max(draws) * 1.22)

    ax1.barh(y, times, color=colors, height=0.55, edgecolor="white")
    ax1.set_yticks(y, labels)
    ax1.set_xlabel("Median search time (ms)")
    ax1.set_title("Median search time (ms)", loc="left", fontweight="bold", color=NAVY, pad=8)
    for yi, v in zip(y, times):
        ax1.text(v + 0.25, yi, f"{v:.2f}", va="center", fontsize=10.0, color=NAVY)
    ax1.set_xlim(0, max(times) * 1.30)
    return fig


def reconcile(data: dict, tables: dict) -> dict:
    checks = []

    def near(label, found, expected, tol=1e-6):
        ok = abs(float(found) - float(expected)) <= tol
        checks.append(dict(label=label, found=float(found), expected=float(expected), ok=ok))
        require(ok, f"{label}: {found} vs {expected}")

    m = {r["method"]: r for r in data["comparison"]}
    near("paper_CON", m["CON"]["reliability_pct"], 80.96517018526498)
    near("paper_MWR", m["MWR"]["reliability_pct"], 95.29363205514863)
    near("paper_QBR", m["QBR"]["reliability_pct"], 95.21306333476949)
    near("paper_STaR", m["STaR"]["reliability_pct"], 97.31440327445067)
    near("att_CON", m["CON"]["attained"], 1686, 0)
    near("att_STaR", m["STaR"]["attained"], 2211, 0)

    paired = {r["comparison"]: r for r in data["paired"]}
    near("pair_CON", paired["CON"]["mean_pp"], 16.349233089185695, 1e-9)
    near("pair_MWR", paired["MWR"]["mean_pp"], 2.020771219302025, 1e-9)
    near("pair_QBR", paired["QBR"]["mean_pp"], 2.1013399396811714, 1e-9)

    near("npp_early", data["npp"]["full_draws"], 13024.12408444636, 1e-6)
    near("npp_full", data["npp"]["npp_draws"], 18927.234812580784, 1e-6)

    con_m = next(r for r in data["example"]["metrics"] if r["method"] == "CON")
    star_m = next(r for r in data["example"]["metrics"] if r["method"] == "STaR")
    near("map_con", con_m["reliability"], 0.3063, 1e-4)
    near("map_star", star_m["reliability"], 1.0, 1e-9)

    for cond, expected in (
        ("nominal", 97.31440327445067),
        ("scale125", 96.00321844032744),
        ("sigma125", 96.99713916415338),
        ("copula035", 97.32149504523912),
    ):
        row = next(
            r for r in tables["TabS01_robustness_summary"]
            if r["method"] == "STaR" and r["condition"] == cond
        )
        near(f"s01_{cond}", row["mean_R_pct"], expected)

    for profile, r_exp, d_exp in (
        ("c24", 95.81830676432573, 5380.632485997415),
        ("c64", 97.31440327445067, 13024.12408444636),
        ("s8192", 97.66884963377854, 8024.2378285221885),
    ):
        row = next(r for r in tables["TabS03_budget_sensitivity"] if r["profile"] == profile)
        near(f"s03_{profile}_R", row["mean_R_pct"], r_exp)
        near(f"s03_{profile}_d", row["mean_search_draws"], d_exp, 1e-4)

    early = next(r for r in tables["TabS06_runtime_summary"] if r["method"] in ("STaR", "STaR-MIN"))
    full = next(r for r in tables["TabS06_runtime_summary"] if r["method"] == "STaR-NPP")
    near("s04_early_d", early["mean_search_draws"], 13274.722807017544, 1e-4)
    near("s04_full_d", full["mean_search_draws"], 18514.63859649123, 1e-4)
    near("s04_early_t", early["median_wall_ms"], 18.503800150938332)
    near("s04_full_t", full["median_wall_ms"], 17.365099978633225)
    return dict(status="pass", n_checks=len(checks), checks=checks)


def assert_inventory(root: Path) -> dict:
    paper = paper_dir(root)
    supp = supp_dir(root)
    results = root / "results"
    children = sorted(p.name for p in results.iterdir() if p.name != ".gitkeep")
    require(children == ["paper_results", "supplementary_results"], f"results/ children: {children}")
    paper_files = sorted(p.name for p in paper.iterdir())
    supp_files = sorted(p.name for p in supp.iterdir())
    expect_paper = [f"{s}.png" for s in PAPER_FIGS] + [f"{s}.md" for s in PAPER_TABS]
    expect_supp = [f"{s}.png" for s in SUPP_FIGS] + [f"{s}.md" for s in SUPP_TABS]
    require(paper_files == sorted(expect_paper), f"paper inventory: {paper_files}")
    require(supp_files == sorted(expect_supp), f"supp inventory: {supp_files}")
    for folder, names in ((paper, expect_paper), (supp, expect_supp)):
        for name in names:
            path = folder / name
            require(path.is_file() and path.stat().st_size > 0, f"Missing/empty {path}")
            if name.endswith(".png"):
                img = Image.open(path)
                require(img.size[0] >= 2400, f"{name} too narrow: {img.size}")
            else:
                text = path.read_text(encoding="utf-8")
                require("|" in text and "---" in text, f"{name} is not a Markdown table")
    return dict(paper=paper_files, supplementary=supp_files)


def build(root: Path, scratch: Path | None = None) -> dict:
    root = Path(root)
    scratch = Path(scratch) if scratch else root / "reproducibility" / "_p13_scratch"
    scratch.mkdir(parents=True, exist_ok=True)

    data = load_snapshot(root, out=None)
    tables = load_supp_tables(root)
    recon = reconcile(data, tables)

    paper = paper_dir(root)
    supp = supp_dir(root)
    paper.mkdir(parents=True, exist_ok=True)
    supp.mkdir(parents=True, exist_ok=True)

    cards = []
    with plt.rc_context(FINAL_STYLE):
        for stem, builder in (
            (PAPER_FIGS[0], lambda: fig01_map(data)),
            (PAPER_FIGS[1], lambda: fig02_compare(data)),
            (PAPER_FIGS[2], lambda: fig03_complexity(data)),
            (PAPER_FIGS[3], lambda: fig04_progressive(data)),
        ):
            fig = builder()
            cards.append(export_png(fig, paper / f"{stem}.png", stem))
        for stem, builder in (
            (SUPP_FIGS[0], lambda: figs01_robustness(tables)),
            (SUPP_FIGS[1], lambda: figs02_targets(tables)),
            (SUPP_FIGS[2], lambda: figs03_budget(tables)),
            (SUPP_FIGS[3], lambda: figs04_runtime(tables)),
        ):
            fig = builder()
            cards.append(export_png(fig, supp / f"{stem}.png", stem))

    write_paper_tables(root, data)
    write_supp_tables(root, tables)

    # Temporary audit outside results/.
    write_json(scratch / "reconciliation.json", recon)
    write_json(scratch / "figure_cards.json", cards)
    write_json(scratch / "sources.json", dict(
        conference_inputs={p.name: file_sha(p) for p in sorted((evidence_root(root) / "conference_inputs").iterdir()) if p.is_file()},
        paper_tables={p.name: file_sha(p) for p in sorted((evidence_root(root) / "paper_tables_source").iterdir()) if p.is_file()},
        curated={
            stem: sha256_file(tables[f"_{stem}_path"])
            for stem in SUPP_TABS
        },
    ))
    return dict(cards=cards, recon=recon)
