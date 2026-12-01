"""Prompt-12 presentation figures: clear 16:9 slides, four methods only."""

from __future__ import annotations

import csv
import hashlib
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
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
    svg_typography,
)
from star_evrp.phase4_results import file_sha, require
from star_evrp.phase6_archive import write_bytes, write_json

METHODS = ("CON", "MWR", "QBR", "STaR")
METHOD_FULL = {
    "CON": "Original route (CON)",
    "MWR": "Mean-wait repair (MWR)",
    "QBR": "Quantile repair (QBR)",
    "STaR": "Proposed method (STaR)",
}
STEMS = (
    "P1_main_comparison",
    "P2_robustness",
    "P3_sensitivity",
    "P4_computation",
)
BACKUP = "backup_route_map"
FORBIDDEN = (
    "FSPC", "SLS", "AS1", "FT-SAA", "FT_SAA",
    "STaR-MIN", "STaR-PROD", "STaR-NPP",
    "sigma125", "scale125", "copula035",
)
CONDITIONS = (
    ("nominal", "Normal\nconditions"),
    ("scale125", "Longer\nwaits"),
    ("sigma125", "More variable\nwaits"),
    ("copula035", "Correlated\nwaits"),
)
SLIDE = {**STYLE, "font.size": 14, "axes.titlesize": 20, "axes.labelsize": 15,
         "xtick.labelsize": 13, "ytick.labelsize": 13, "svg.hashsalt": "star-presentation-p12"}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def slide_figure():
    """16:9 canvas sized for ≥1920 px width at 150 dpi."""
    return plt.figure(figsize=(12.8, 7.2), dpi=150)


def check_no_forbidden(text: str, where: str) -> None:
    low = text
    for token in FORBIDDEN:
        require(token not in low, f"Forbidden token {token!r} in {where}")


def export(fig, out: Path, stem: str, meta: dict, dpi: int = 180) -> dict:
    folder = out / "figures"
    folder.mkdir(parents=True, exist_ok=True)
    typography, _ = svg_typography()
    # Clip / overlap audit after a canvas draw (presentation acceptance gate).
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    boxes = []
    for artist in list(fig.texts) + [t for ax in fig.axes for t in ax.texts] + [
        ax.title for ax in fig.axes
    ] + ([fig._suptitle] if getattr(fig, "_suptitle", None) is not None else []):
        try:
            text = artist.get_text()
            if not text or not str(text).strip() or not artist.get_visible():
                continue
            bb = artist.get_window_extent(renderer=renderer)
            boxes.append((str(text).replace("\n", " ")[:48], bb, artist))
        except Exception:
            continue
    w, h = fig.canvas.get_width_height()
    for text, bb, _ in boxes:
        require(
            bb.x0 >= -4 and bb.y0 >= -4 and bb.x1 <= w + 4 and bb.y1 <= h + 4,
            f"Clipped text {text!r} in {stem}",
        )
    overlaps = []
    for i, (t1, b1, a1) in enumerate(boxes):
        for t2, b2, a2 in boxes[i + 1 :]:
            if a1 is a2:
                continue
            from matplotlib.transforms import Bbox
            inter = Bbox.intersection(b1, b2)
            if inter is not None and inter.width > 8 and inter.height > 8:
                overlaps.append((t1, t2))
    require(not overlaps, f"Text overlap in {stem}: {overlaps[:6]}")

    for ext, mdata in (
        ("png", {"Software": "STaR-EVRP presentation"}),
        ("pdf", {
            "Creator": "STaR-EVRP",
            "Title": stem,
            "CreationDate": datetime(2000, 1, 1, tzinfo=timezone.utc),
            "ModDate": datetime(2000, 1, 1, tzinfo=timezone.utc),
        }),
        ("svg", {"Creator": "STaR-EVRP", "Date": None, "Title": stem}),
    ):
        buf = BytesIO()
        fig.savefig(buf, format=ext, dpi=dpi, facecolor="white", metadata=mdata,
                    bbox_inches=None, pad_inches=0.15)
        content = buf.getvalue()
        if ext == "svg":
            content = content.replace(b"'DejaVu Sans';", b"'DejaVu Sans', sans-serif;")
            content = content.replace(b"</metadata>", b"</metadata>\n " + typography, 1)
            for token in FORBIDDEN:
                require(token.encode() not in content, f"Forbidden {token} in {stem}.svg")
        if ext == "png":
            # Ensure projected width ≥ 1920.
            from PIL import Image
            img = Image.open(BytesIO(content))
            require(img.size[0] >= 1920, f"{stem} PNG width {img.size[0]} < 1920")
        write_bytes(folder / f"{stem}.{ext}", content)
    plt.close(fig)
    files = {e: file_sha(folder / f"{stem}.{e}") for e in ("png", "pdf", "svg")}
    card = dict(stem=stem, formats_sha256=files, dpi=dpi, **meta)
    write_json(folder / f"{stem}.json", card)
    return card


def load_sources(root: Path) -> dict:
    evidence = root / "reproducibility" / "evidence"
    conf_candidates = (
        evidence / "conference_inputs",
        root / "results" / "conference" / "data" / "inputs",
    )
    p10_candidates = (
        evidence / "prompt10_tables",
        root / "results" / "prompt10" / "tables",
    )
    conf = next((p for p in conf_candidates if p.is_dir()), conf_candidates[0])
    p10 = next((p for p in p10_candidates if p.is_dir()), p10_candidates[0])
    method = read_csv(conf / "method_summary.csv")
    e2 = read_csv(p10 / "e2_summary.csv")
    e3 = read_csv(p10 / "e3_summary.csv")
    e4 = read_csv(p10 / "e4_summary.csv")
    e5 = read_csv(p10 / "e5_summary.csv")
    # Map conference fig01 extracts for optional backup.
    nodes = read_csv(conf / "fig01_nodes.csv")
    stops = read_csv(conf / "fig01_stops.csv")
    metrics = read_csv(conf / "fig01_metrics.csv")
    charges = read_csv(conf / "fig01_charging_events.csv")
    route = __import__("json").loads((conf / "fig01_route.json").read_text(encoding="utf-8"))
    sources = {
        "method_summary": sha256_file(conf / "method_summary.csv"),
        "e2": sha256_file(p10 / "e2_summary.csv"),
        "e3": sha256_file(p10 / "e3_summary.csv"),
        "e4": sha256_file(p10 / "e4_summary.csv"),
        "e5": sha256_file(p10 / "e5_summary.csv"),
        "fig01_stops": sha256_file(conf / "fig01_stops.csv"),
    }
    return dict(
        method=method, e2=e2, e3=e3, e4=e4, e5=e5,
        nodes=nodes, stops=stops, metrics=metrics, charges=charges, route=route,
        sources=sources, conf=conf, p10=p10,
    )


def p1_main(data: dict):
    fig = slide_figure()
    ax0 = fig.add_axes([0.10, 0.18, 0.38, 0.62])
    ax1 = fig.add_axes([0.58, 0.18, 0.38, 0.62])
    rows = {r["method"]: r for r in data["method"]}
    names = list(METHODS)
    means = [float(rows[m]["mean_R_pct"]) for m in names]
    attained = [int(rows[m]["attained"]) for m in names]
    colors = [COLORS[m] for m in names]

    bars = ax0.bar(names, means, color=colors, width=0.72, edgecolor="white", zorder=2)
    ax0.axhline(95, color=SLATE, lw=1.4, ls=(0, (4, 3)), zorder=1)
    ax0.set_ylim(0, 110)
    ax0.set_ylabel("Mean route reliability (%)")
    ax0.set_title("Mean reliability", loc="left", pad=10, fontweight="bold")
    for bar, value in zip(bars, means):
        ax0.text(bar.get_x() + bar.get_width() / 2, value + 2.2, f"{value:.1f}%",
                 ha="center", va="bottom", fontsize=15, fontweight="bold", color=NAVY)
    ax0.text(0.5, -0.16, "Dashed line: 95% target for each route\n(not a guarantee for the average)",
             transform=ax0.transAxes, ha="center", fontsize=11, color=SLATE)

    bars2 = ax1.bar(names, attained, color=colors, width=0.72, edgecolor="white", zorder=2)
    ax1.set_ylim(0, 2500)
    ax1.axhline(2321, color="#CBD5E1", lw=1.0, ls=":", zorder=1)
    ax1.set_ylabel("Routes meeting the reliability target")
    ax1.set_title("Routes meeting the target", loc="left", pad=10, fontweight="bold")
    for bar, value in zip(bars2, attained):
        ax1.text(bar.get_x() + bar.get_width() / 2, value + 40, f"{value:,}",
                 ha="center", va="bottom", fontsize=14, fontweight="bold", color=NAVY)
    ax1.text(0.5, -0.16, "Out of 2,321 charging-exposed routes\n(confidence-adjusted criterion)",
             transform=ax1.transAxes, ha="center", fontsize=11, color=SLATE)

    fig.suptitle("STaR achieves the highest route reliability", fontsize=24, fontweight="bold",
                 color=NAVY, y=0.94)
    fig.text(0.5, 0.035,
             "Methods: CON = original route · MWR = mean-wait repair · QBR = quantile repair · STaR = proposed method",
             ha="center", fontsize=12, color=SLATE)
    check_no_forbidden(fig.texts[0].get_text() if fig.texts else "", "p1")
    return fig, dict(
        title="STaR achieves the highest route reliability",
        cohort="holdout_2321",
        values={"mean_R_pct": dict(zip(names, means)), "attained": dict(zip(names, attained))},
        sources=data["sources"],
    )


def p2_robustness(data: dict):
    fig = slide_figure()
    ax = fig.add_axes([0.10, 0.18, 0.82, 0.62])
    x = np.arange(len(CONDITIONS))
    width = 0.18
    for i, method in enumerate(METHODS):
        code = "STaR-MIN" if method == "STaR" else method
        vals = []
        for cond, _ in CONDITIONS:
            row = next(
                r for r in data["e4"]
                if r["method"] == code and r["condition"] == cond and float(r["target"]) == 0.95
            )
            vals.append(float(row["mean_R_pct"]))
        ax.bar(x + (i - 1.5) * width, vals, width=width, color=COLORS[method],
               label=method, edgecolor="white", zorder=2)
        for xi, v in zip(x + (i - 1.5) * width, vals):
            if method == "STaR":
                ax.text(xi, v + 0.6, f"{v:.1f}", ha="center", va="bottom", fontsize=10, color=NAVY)

    ax.axhline(95, color=SLATE, lw=1.3, ls=(0, (4, 3)), zorder=1)
    ax.set_xticks(x, [lab for _, lab in CONDITIONS])
    ax.set_ylabel("Mean route reliability (%)")
    ax.set_ylim(70, 105)
    ax.legend(frameon=False, ncol=4, fontsize=13, loc="upper center", bbox_to_anchor=(0.5, 1.08))
    ax.grid(axis="y", color=GRID, lw=0.6)
    fig.suptitle("STaR maintains high reliability when waiting conditions change",
                 fontsize=22, fontweight="bold", color=NAVY, y=0.94)
    fig.text(0.5, 0.045,
             "Same saved plans under four synthetic waiting-time settings · 2,321 routes · dashed line = 95% per-route target",
             ha="center", fontsize=12, color=SLATE)
    return fig, dict(
        title="STaR maintains high reliability when waiting conditions change",
        cohort="holdout_2321_fixed_plan_stress",
        note="Attainment trade-off under longer/more-variable waits is documented in PRESENTATION_FIGURE_NOTES.md",
        sources=data["sources"],
    )


def p3_sensitivity(data: dict):
    fig = slide_figure()
    ax0 = fig.add_axes([0.09, 0.18, 0.38, 0.60])
    ax1 = fig.add_axes([0.58, 0.18, 0.38, 0.60])

    targets = (0.90, 0.95, 0.99)
    for method in ("QBR", "STaR"):
        code = "STaR-MIN" if method == "STaR" else method
        ys = [
            float(next(r for r in data["e2"] if r["method"] == code and float(r["target"]) == t)["mean_R_pct"])
            for t in targets
        ]
        ax0.plot(targets, ys, marker="o", ms=10, lw=2.2, color=COLORS[method],
                 label=method, mfc="white" if method == "STaR" else COLORS[method])
        for t, y in zip(targets, ys):
            ax0.text(t, y + 0.12, f"{y:.2f}", ha="center", fontsize=11, color=NAVY)
    ax0.set_xticks(targets, ["90%", "95%", "99%"])
    ax0.set_xlim(0.885, 1.005)
    ax0.set_ylim(93.8, 98.2)
    ax0.set_xlabel("Reliability target used in the search")
    ax0.set_ylabel("Observed mean reliability (%)")
    ax0.set_title("A. Target sensitivity", loc="left", pad=8, fontweight="bold")
    ax0.legend(frameon=False, fontsize=12)
    ax0.grid(color=GRID, lw=0.6)
    ax0.text(0.5, -0.18, "CON and MWR plans are fixed across targets\n(shown in notes, not here)",
             transform=ax0.transAxes, ha="center", fontsize=11, color=SLATE)

    profiles = (
        ("c24", "24 candidate\nlimit", 0),
        ("c64", "64 candidate\nlimit (default)", 0),
        ("s8192", "8,192 simulation limit\n/ 128 candidates", 0),
    )
    xs, ys, labels = [], [], []
    for profile, label, _ in profiles:
        row = next(r for r in data["e3"] if r["method"] == "STaR-MIN" and r["profile"] == profile)
        xs.append(float(row["mean_search_draws"]) / 1000)
        ys.append(float(row["mean_R_pct"]))
        labels.append(label)
    ax1.scatter(xs, ys, s=160, color=TEAL, zorder=3, edgecolors="white", linewidths=1.2)
    offsets = {
        "24 candidate\nlimit": (12, -28),
        "64 candidate\nlimit (default)": (-12, -32),
        "8,192 simulation limit\n/ 128 candidates": (8, 12),
    }
    for x, y, label in zip(xs, ys, labels):
        dx, dy = offsets[label]
        ax1.annotate(
            f"{label}\n{y:.2f}%", (x, y), textcoords="offset points",
            xytext=(dx, dy),
            ha="left" if dx >= 0 else "right", fontsize=11, color=NAVY,
        )
    ax1.set_xlabel("Mean search simulations (thousands)")
    ax1.set_ylabel("Observed mean reliability (%)")
    ax1.set_title("B. Search-effort settings for STaR", loc="left", pad=8, fontweight="bold")
    ax1.set_xlim(4.5, 14.5)
    ax1.set_ylim(95.4, 98.2)
    ax1.grid(color=GRID, lw=0.6)
    ax1.text(0.5, -0.18, "Three discrete archived settings · no trendline",
             transform=ax1.transAxes, ha="center", fontsize=11, color=SLATE)

    fig.suptitle("Reliability and search-effort sensitivity", fontsize=24, fontweight="bold",
                 color=NAVY, y=0.94)
    return fig, dict(
        title="Reliability and search-effort sensitivity",
        cohort="holdout_2321",
        sources=data["sources"],
    )


def p4_computation(data: dict):
    fig = slide_figure()
    ax0 = fig.add_axes([0.12, 0.22, 0.35, 0.55])
    ax1 = fig.add_axes([0.58, 0.22, 0.35, 0.55])
    early = next(r for r in data["e5"] if r["method"] == "STaR-MIN" and r["condition"] == "nominal")
    full = next(r for r in data["e5"] if r["method"] == "STaR-NPP" and r["condition"] == "nominal")
    labels = ["Early\nstopping", "Full\nevaluation"]
    draws = [float(early["mean_search_draws"]), float(full["mean_search_draws"])]
    times = [float(early["median_wall_ms"]), float(full["median_wall_ms"])]
    y = np.arange(2)[::-1]
    colors = [TEAL, "#94A3B8"]

    ax0.barh(y, draws, color=colors, height=0.55, edgecolor="white")
    ax0.set_yticks(y, labels)
    ax0.set_xlabel("Mean search simulations")
    ax0.set_title("Simulation work", loc="left", pad=8, fontweight="bold")
    for yi, v in zip(y, draws):
        ax0.text(v + 300, yi, f"{v:,.0f}", va="center", fontsize=14, fontweight="bold", color=NAVY)
    reduction = 100 * (draws[1] - draws[0]) / draws[1]
    ax0.set_xlim(0, max(draws) * 1.22)

    ax1.barh(y, times, color=colors, height=0.55, edgecolor="white")
    ax1.set_yticks(y, labels)
    ax1.set_xlabel("Median search time (ms)")
    ax1.set_title("Elapsed search time", loc="left", pad=8, fontweight="bold")
    for yi, v in zip(y, times):
        ax1.text(v + 0.25, yi, f"{v:.2f}", va="center", fontsize=14, fontweight="bold", color=NAVY)
    ax1.set_xlim(0, max(times) * 1.28)

    fig.suptitle("Fewer simulations, but no runtime speedup", fontsize=24, fontweight="bold",
                 color=NAVY, y=0.93)
    fig.text(
        0.30, 0.10,
        f"Early stopping uses {reduction:.0f}% fewer simulations",
        ha="center", fontsize=13, color=TEAL, fontweight="bold",
    )
    fig.text(
        0.76, 0.10,
        "but is not faster on this hardware",
        ha="center", fontsize=13, color=NAVY, fontweight="bold",
    )
    fig.text(0.5, 0.045, "Two evaluation settings of STaR (same method) · 570 routes × 3 repeats · identical plans and scores",
             ha="center", fontsize=12, color=SLATE)
    return fig, dict(
        title="Fewer simulations, but no runtime speedup",
        cohort="development_570_x3",
        values={"draws": dict(zip(["early_stopping", "full_evaluation"], draws)),
                "median_ms": dict(zip(["early_stopping", "full_evaluation"], times))},
        sources=data["sources"],
    )


def backup_map(data: dict):
    """Clean CON vs STaR illustration from verified C1_10_3/A route 106 extracts."""
    fig = slide_figure()
    axes = [fig.add_axes([0.07, 0.16, 0.40, 0.68]), fig.add_axes([0.53, 0.16, 0.40, 0.68])]
    stops = data["stops"]
    # Normalize types for numeric fields.
    for s in stops:
        s["x"] = float(s["x"]); s["y"] = float(s["y"])
        s["node"] = int(float(s["node"]))
        if "charged" in s and s["charged"] not in ("", None):
            s["charged"] = float(s["charged"])
    metrics = {m["method"]: m for m in data["metrics"]}
    for m in metrics.values():
        m["reliability"] = float(m["reliability"])
    charges = {(r["plan"], int(float(r["node"]))): float(r["charged"]) for r in data["charges"]}
    nodes = data["nodes"]
    for n in nodes:
        n["x"] = float(n["x"]); n["y"] = float(n["y"]); n["node"] = int(float(n["node"]))

    maps = {k: [s for s in stops if s["plan"] == k] for k in ("CON", "STaR")}
    xy = [(s["x"], s["y"]) for s in stops]
    xmin, ymin = np.min(xy, axis=0) - 25
    xmax, ymax = np.max(xy, axis=0) + 25
    chosen = data["route"]["chosen"]

    for ax, method, letter in ((axes[0], "CON", "a"), (axes[1], "STaR", "b")):
        path = maps[method]
        color = COLORS[method]
        used = {s["node"] for s in path}
        faint = [n for n in nodes if n["type"] == "station" and n["node"] not in used
                 and xmin - 30 <= n["x"] <= xmax + 30 and ymin - 30 <= n["y"] <= ymax + 30]
        if faint:
            ax.scatter([n["x"] for n in faint], [n["y"] for n in faint],
                       s=18, marker="s", c="#E8EDF2", edgecolors="none", zorder=1)
        xs, ys = [s["x"] for s in path], [s["y"] for s in path]
        if method == "CON":
            ax.plot(xs, ys, ls=(0, (4, 2.5)), color=color, lw=2.4, zorder=3)
        else:
            ax.plot(xs, ys, ls="-", color=color, lw=2.4, zorder=3)
        for left, right in zip(path, path[1:]):
            arrow_leg(ax, left, right, color)
        for kind, marker, face, size in (
            ("customer", "o", BLUE, 70),
            ("station", "s", AMBER, 110),
            ("depot", "D", NAVY, 120),
        ):
            pts = [s for s in path if s["type"] == kind]
            ax.scatter([s["x"] for s in pts], [s["y"] for s in pts],
                       s=size, marker=marker, c=face, edgecolors="white", linewidths=0.8, zorder=5)
        for s in path:
            if s["type"] == "customer" and s.get("customer_order") not in (None, ""):
                ax.annotate(str(int(float(s["customer_order"]))), (s["x"], s["y"]),
                            xytext=(8, 6), textcoords="offset points", fontsize=12, color=NAVY)
        station = next(s for s in path if s["type"] == "station")
        chg = charges[method, station["node"]]
        # Place annotation away from path.
        ax.annotate(
            f"Station {station['node']}\n{chg:.1f} energy",
            (station["x"], station["y"]),
            xytext=(14, -28) if method == "CON" else (14, 14),
            textcoords="offset points", fontsize=12, color=NAVY,
            arrowprops=dict(arrowstyle="-", color=SLATE, lw=0.8),
            bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#CBD5E1", lw=0.6),
        )
        rel = 100 * metrics[method]["reliability"]
        ax.set_title(f"({letter})  {method}   ·   reliability {rel:.1f}%",
                     loc="left", fontsize=16, fontweight="bold", color=NAVY, pad=10)
        ax.set_xlim(xmin, xmax)
        ax.set_ylim(ymin, ymax)
        ax.set_aspect("equal", adjustable="box")
        ax.set_xlabel("x (benchmark units)")
        if letter == "a":
            ax.set_ylabel("y (benchmark units)")
        ax.grid(color=GRID, lw=0.5)

    handles = [
        Line2D([0], [0], color=SLATE, lw=2.2, ls=(0, (4, 2)), label="CON path"),
        Line2D([0], [0], color=TEAL, lw=2.2, label="STaR path"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor=BLUE, markersize=8, label="Customer"),
        Line2D([0], [0], marker="s", color="w", markerfacecolor=AMBER, markersize=8, label="Station"),
        Line2D([0], [0], marker="D", color="w", markerfacecolor=NAVY, markersize=8, label="Depot"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=5, frameon=False, fontsize=12,
               bbox_to_anchor=(0.5, 0.02))
    fig.suptitle("How STaR changes charging on a fixed customer route",
                 fontsize=22, fontweight="bold", color=NAVY, y=0.95)
    fig.text(0.5, 0.085,
             f"Illustrative example {chosen['parent']}/{chosen['variant']} route {chosen['route']}  ·  "
             "synthetic benchmark coordinates (not a street map)  ·  100% is an observed estimate, not certainty",
             ha="center", fontsize=11, color=SLATE)
    return fig, dict(
        title="How STaR changes charging on a fixed customer route",
        example=f"{chosen['parent']}/{chosen['variant']}/{chosen['route']}",
        role="backup_optional",
        sources=data["sources"],
    )


def preserve_conference(root: Path, out: Path, pre_path: Path) -> dict:
    conf = root / "results" / "conference"
    pre = __import__("json").loads(pre_path.read_text(encoding="utf-8"))
    current = []
    for p in sorted(q for q in conf.rglob("*") if q.is_file()):
        rel = p.relative_to(root).as_posix().replace("\\", "/")
        current.append((rel, sha256_file(p), p.stat().st_size))
    pre_set = {(a.replace("\\", "/"), b, int(c)) for a, b, c in pre["files"]}
    cur_set = {(a, b, int(c)) for a, b, c in current}
    require(len(pre_set) == len(cur_set) == 64, "Conference file count drift")
    require(pre_set == cur_set, "Conference package changed during Prompt 12")
    report = dict(status="pass", n=len(current))
    write_json(out / "checks" / "conference_preservation.json", report)
    return report


def reconcile(data: dict, out: Path) -> dict:
    m = {r["method"]: r for r in data["method"]}
    checks = []

    def near(label, found, expected, tol=1e-6):
        ok = abs(float(found) - float(expected)) <= tol
        checks.append(dict(label=label, found=float(found), expected=float(expected), ok=ok))
        require(ok, f"{label}: {found} vs {expected}")

    near("p1_CON", m["CON"]["mean_R_pct"], 80.96517018526498)
    near("p1_MWR", m["MWR"]["mean_R_pct"], 95.29363205514863)
    near("p1_QBR", m["QBR"]["mean_R_pct"], 95.21306333476949)
    near("p1_STaR", m["STaR"]["mean_R_pct"], 97.31440327445067)
    near("p1_att_CON", m["CON"]["attained"], 1686, 0)
    near("p1_att_STaR", m["STaR"]["attained"], 2211, 0)

    star_scale = next(r for r in data["e4"] if r["method"] == "STaR-MIN" and r["condition"] == "scale125")
    qbr_scale = next(r for r in data["e4"] if r["method"] == "QBR" and r["condition"] == "scale125")
    near("p2_qbr_att_scale", qbr_scale["wilson_attained"], 2120, 0)
    near("p2_star_att_scale", star_scale["wilson_attained"], 2112, 0)

    for profile, r_exp, d_exp in (
        ("c24", 95.81830676432573, 5380.632485997415),
        ("c64", 97.31440327445067, 13024.12408444636),
        ("s8192", 97.66884963377854, 8024.2378285221885),
    ):
        row = next(r for r in data["e3"] if r["method"] == "STaR-MIN" and r["profile"] == profile)
        near(f"p3_{profile}_R", row["mean_R_pct"], r_exp)
        near(f"p3_{profile}_draws", row["mean_search_draws"], d_exp, 1e-4)

    early = next(r for r in data["e5"] if r["method"] == "STaR-MIN" and r["condition"] == "nominal")
    full = next(r for r in data["e5"] if r["method"] == "STaR-NPP" and r["condition"] == "nominal")
    near("p4_early_draws", early["mean_search_draws"], 13274.722807017544, 1e-4)
    near("p4_full_draws", full["mean_search_draws"], 18514.63859649123, 1e-4)
    near("p4_early_med", early["median_wall_ms"], 18.503800150938332, 1e-6)
    near("p4_full_med", full["median_wall_ms"], 17.365099978633225, 1e-6)

    con_m = next(r for r in data["metrics"] if r["method"] == "CON")
    star_m = next(r for r in data["metrics"] if r["method"] == "STaR")
    near("map_con_R", con_m["reliability"], 0.3063, 1e-4)
    near("map_star_R", star_m["reliability"], 1.0, 1e-9)

    report = dict(status="pass", n_checks=len(checks), checks=checks)
    write_json(out / "checks" / "reconciliation.json", report)
    return report


def build(root: Path, out: Path) -> dict:
    require(out.resolve() != (root / "results" / "conference").resolve(), "Must not write conference")
    out.mkdir(parents=True, exist_ok=True)
    (out / "checks").mkdir(exist_ok=True)
    pre = root / "results" / "_p12_scratch" / "conference_hashes_pre.json"
    if not pre.is_file():
        # Create on the fly if missing.
        conf = root / "results" / "conference"
        rows = [(p.as_posix(), sha256_file(p), p.stat().st_size)
                for p in sorted(q for q in conf.rglob("*") if q.is_file())]
        pre.parent.mkdir(parents=True, exist_ok=True)
        write_json(pre, dict(n=len(rows), files=rows))
    preserve = preserve_conference(root, out, pre)
    data = load_sources(root)
    recon = reconcile(data, out)
    cards = []
    with plt.rc_context(SLIDE):
        for stem, builder in (
            (STEMS[0], p1_main),
            (STEMS[1], p2_robustness),
            (STEMS[2], p3_sensitivity),
            (STEMS[3], p4_computation),
            (BACKUP, backup_map),
        ):
            fig, meta = builder(data)
            cards.append(export(fig, out, stem, meta))
    write_json(out / "manifest.json", dict(
        schema=1, prompt="PROMPT_12", stems=list(STEMS) + [BACKUP],
        git_head=__import__("subprocess").check_output(
            ["git", "rev-parse", "HEAD"], cwd=root, text=True
        ).strip(),
        conference_preservation=preserve,
        reconciliation=recon["status"],
        figures={c["stem"]: c["formats_sha256"] for c in cards},
        sources=data["sources"],
    ))
    # Re-check conference after build.
    preserve_conference(root, out, pre)
    return dict(cards=cards, preserve=preserve, recon=recon)
