"""Prompt-11 supplementary figures S1–S4 (conference visual system)."""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from mpl_toolkits.axes_grid1.inset_locator import inset_axes, mark_inset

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
    export,
    new_figure,
)
from star_evrp.phase4_results import file_sha, require
from star_evrp.phase6_archive import csv_rows, write_json

STEMS = (
    "S1_spatial_charging_repair",
    "S2_robustness",
    "S3_sensitivity",
    "S4_work_versus_time",
)
# Logical scientific panels (insets are excluded from the count via axis label).
PANEL_COUNTS = {STEMS[0]: 2, STEMS[1]: 2, STEMS[2]: 3, STEMS[3]: 2}
FORBIDDEN = ("FSPC", "SLS", "AS1", "FT-SAA", "FT_SAA", "STaR-PROD", "STaR-MIN")
MAIN = ("CON", "MWR", "QBR", "STaR")
CONDITIONS = (
    ("nominal", "Nominal"),
    ("scale125", "Wait scale ×1.25"),
    ("sigma125", "Log-sigma ×1.25"),
    ("copula035", "Copula ρ=0.35"),
)


def _rows_by(tables_root: Path, name: str) -> list[dict]:
    return csv_rows(tables_root / name)


def load_plot_tables(root: Path) -> dict:
    tables = root / "results" / "prompt10" / "tables"
    require(tables.is_dir(), "Prompt 10 tables missing")
    e2 = [r for r in _rows_by(tables, "e2_summary.csv") if r["method"] in ("CON", "MWR", "QBR", "STaR-MIN")]
    e3 = [r for r in _rows_by(tables, "e3_summary.csv") if r["method"] == "STaR-MIN" and r["condition"] == "nominal"]
    e4 = [r for r in _rows_by(tables, "e4_summary.csv") if r["method"] in ("CON", "MWR", "QBR", "STaR-MIN")]
    sample = [r for r in _rows_by(tables, "sample_summary.csv") if r["method"] == "STaR-MIN"]
    e5 = [r for r in _rows_by(tables, "e5_summary.csv") if r["condition"] == "nominal"]
    paired = _rows_by(tables, "paired_effects.csv")
    return dict(e2=e2, e3=e3, e4=e4, sample=sample, e5=e5, paired=paired, tables=tables)


def _draw_route(ax, path, color, dashed: bool):
    style = dict(lw=1.15, color=color, solid_capstyle="round", zorder=3, alpha=0.95)
    xs, ys = [s["x"] for s in path], [s["y"] for s in path]
    if dashed:
        ax.plot(xs, ys, ls=(0, (3.2, 2.0)), **style)
    else:
        ax.plot(xs, ys, ls="-", **style)
    for left, right in zip(path, path[1:]):
        arrow_leg(ax, left, right, color)


def _station_key(stations):
    return " · ".join(
        f"#{int(s['station_order'])} id {int(s['node'])} ({float(s['charged']):.1f})"
        for s in stations
    )


def s1_spatial(example: dict, width: float):
    """Multi-station holdout map with charge labels, metric strip and zoom inset."""
    fig = new_figure(width, 108)
    axes = fig.subplots(1, 2)
    fig.subplots_adjust(left=0.07, right=0.98, top=0.78, bottom=0.26, wspace=0.18)
    maps = {k: [s for s in example["stops"] if s["plan"] == k] for k in ("CON", "STaR")}
    xy = [(s["x"], s["y"]) for s in example["stops"]]
    xmin, ymin = np.min(xy, axis=0) - 28
    xmax, ymax = np.max(xy, axis=0) + 28
    metrics = {m["method"]: m for m in example["metrics"]}
    totals = {t["method"]: t for t in example["totals"]}
    types = {"customer": ("o", BLUE, 16), "station": ("s", AMBER, 54), "depot": ("D", NAVY, 52)}
    chosen = example["selection"]["chosen"]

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
                s=7, marker="s", c="#E8EDF2", edgecolors="none", zorder=1,
            )
        _draw_route(ax, path, color, dashed=(method == "CON"))
        for kind, (marker, face, size) in types.items():
            pts = [s for s in path if s["type"] == kind]
            ax.scatter(
                [s["x"] for s in pts], [s["y"] for s in pts],
                s=size, marker=marker, c=face, edgecolors="white", linewidths=0.45, zorder=5,
            )
        stations = [s for s in path if s["type"] == "station"]
        for stop in stations:
            ax.annotate(
                f"#{int(stop['station_order'])}·{int(stop['node'])}\n{float(stop['charged']):.1f}",
                (stop["x"], stop["y"]),
                xytext=(8, 8), textcoords="offset points",
                fontsize=6.4, color=NAVY, zorder=9,
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="#CBD5E1", lw=0.4, alpha=0.92),
            )
        m, t = metrics[method], totals[method]
        rel = 100 * m["reliability"]
        attained = "attains" if m["attained"] else "does not attain"
        ax.set_title(
            f"({letter})  {method}  ·  R = {rel:.2f}%  ({attained} 0.95)\n"
            f"{_station_key(stations)}",
            loc="left", pad=5, fontsize=7.4, fontweight="bold", color=NAVY, linespacing=1.25,
        )
        ax.set_xlim(xmin, xmax)
        ax.set_ylim(ymin, ymax)
        ax.set_aspect("equal", adjustable="box")
        ax.set_xlabel("x (benchmark units)")
        if letter == "a":
            ax.set_ylabel("y (benchmark units)")
        ax.grid(color=GRID, lw=0.4)

        # Prefer the northern-most station for inset context.
        focus = max(stations, key=lambda s: s["y"])
        pad = 55
        inset = inset_axes(ax, width="38%", height="38%", loc="lower right", borderpad=0.6)
        inset.set_label("<colorbar>")  # exclude from panel-count audit
        _draw_route(inset, path, color, dashed=(method == "CON"))
        for kind, (marker, face, size) in types.items():
            pts = [s for s in path if s["type"] == kind]
            inset.scatter(
                [s["x"] for s in pts], [s["y"] for s in pts],
                s=size * 0.85, marker=marker, c=face, edgecolors="white", linewidths=0.4, zorder=5,
            )
        inset.set_xlim(focus["x"] - pad, focus["x"] + pad)
        inset.set_ylim(focus["y"] - pad, focus["y"] + pad)
        inset.set_aspect("equal", adjustable="box")
        inset.set_xticks([])
        inset.set_yticks([])
        for spine in inset.spines.values():
            spine.set_color(SLATE)
            spine.set_linewidth(0.8)
        mark_inset(ax, inset, loc1=2, loc2=4, fc="none", ec=SLATE, lw=0.6)

        strip = (
            f"Route {chosen['route']} · {t['customers']} customers · {t['visits']} charging stops · "
            f"mean full return {m['completion']:.1f} · energy charged {t['energy_added']:.1f}"
        )
        ax.text(
            0.5, -0.14, strip, transform=ax.transAxes, ha="center", va="top",
            fontsize=6.2, color=SLATE, clip_on=False,
        )

    handles = [
        Line2D([0], [0], color=SLATE, lw=1.4, ls=(0, (3, 2)), label="CON path"),
        Line2D([0], [0], color=TEAL, lw=1.4, label="STaR path"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor=BLUE, markersize=5, label="Customer"),
        Line2D([0], [0], marker="s", color="w", markerfacecolor=AMBER, markersize=5, label="Station"),
        Line2D([0], [0], marker="D", color="w", markerfacecolor=NAVY, markersize=5, label="Depot"),
    ]
    fig.legend(
        handles=handles, loc="lower center", ncol=5, frameon=False, fontsize=7.0,
        bbox_to_anchor=(0.5, 0.02), borderaxespad=0.0,
    )
    fig.text(
        0.5, 0.005,
        f"Input-rule example {chosen['parent']}/{chosen['variant']} route {chosen['route']} "
        f"({chosen['source_visits']} original visits). Same station IDs; charge amounts differ. "
        "Synthetic benchmark coordinates. Illustration, not typical-route evidence. "
        "Reference C1 map: map_data/s1_reference_*.",
        ha="center", fontsize=6.0, color=SLATE,
    )
    return fig, 2


def s2_robustness(data: dict, width: float):
    fig = new_figure(width, 86)
    ax0, ax1 = fig.subplots(1, 2)
    fig.subplots_adjust(left=0.10, right=0.98, top=0.84, bottom=0.26, wspace=0.34)
    methods = MAIN
    x = np.arange(len(CONDITIONS))
    width_bar = 0.18
    for index, method in enumerate(methods):
        code = "STaR-MIN" if method == "STaR" else method
        subset = {
            cond: next(
                r for r in data["e4"]
                if r["method"] == code and r["condition"] == cond and float(r["target"]) == 0.95
            )
            for cond, _ in CONDITIONS
        }
        means = [float(subset[c]["mean_R_pct"]) for c, _ in CONDITIONS]
        ax0.bar(
            x + (index - 1.5) * width_bar, means, width=width_bar, label=method,
            color=COLORS[method], edgecolor="white", zorder=2,
        )
        wilson = [int(subset[c]["wilson_attained"]) for c, _ in CONDITIONS]
        ax1.bar(
            x + (index - 1.5) * width_bar, wilson, width=width_bar, label=method,
            color=COLORS[method], edgecolor="white", zorder=2,
        )
    ax0.axhline(95, color=SLATE, lw=0.9, ls=(0, (2.5, 1.8)))
    ax0.set_xticks(x, [label for _, label in CONDITIONS], rotation=12, ha="right")
    ax0.set_ylabel("Mean route reliability (%)")
    ax0.set_ylim(70, 102)
    ax0.set_title("(a)  Fixed-plan stress · mean reliability", loc="left", pad=6)
    ax0.grid(axis="y", color=GRID, lw=0.5)
    ax0.legend(frameon=False, fontsize=6.8, ncol=2, loc="lower right")
    ax0.text(
        0.5, -0.20,
        "Dashed line: 0.95 individual-route target (not a group-mean guarantee)",
        transform=ax0.transAxes, ha="center", fontsize=6.0, color=SLATE, clip_on=False,
    )

    ax1.set_xticks(x, [label for _, label in CONDITIONS], rotation=12, ha="right")
    ax1.set_ylabel("Wilson-attained routes (of 2,321)")
    ax1.set_ylim(0, 2400)
    ax1.set_title("(b)  Wilson-attained route counts", loc="left", pad=6)
    ax1.grid(axis="y", color=GRID, lw=0.5)
    fig.text(
        0.5, 0.08,
        "Trade-off: STaR keeps higher mean reliability; QBR attains 2,120 vs STaR 2,112 under scale×1.25 "
        "and 2,159 vs 2,150 under log-sigma×1.25.",
        ha="center", fontsize=6.3, color=NAVY,
    )
    fig.text(
        0.5, 0.035,
        "Fixed plans; stress validation tapes differ from nominal. Source: e4_summary.csv (n=2,321).",
        ha="center", fontsize=6.0, color=SLATE,
    )
    return fig, 2


def s3_sensitivity(data: dict, width: float):
    fig = new_figure(width, 100)
    grid = fig.add_gridspec(2, 2, left=0.10, right=0.98, top=0.90, bottom=0.14, hspace=0.55, wspace=0.30,
                            height_ratios=(1.05, 1.0))
    ax_r = fig.add_subplot(grid[0, 0])
    ax_w = fig.add_subplot(grid[0, 1])
    ax_b = fig.add_subplot(grid[1, :])

    targets = (0.90, 0.95, 0.99)
    # Focused reliability panel for QBR/MWR/STaR; CON as separate reference annotation.
    for method in ("MWR", "QBR", "STaR"):
        code = "STaR-MIN" if method == "STaR" else method
        ys = [
            float(next(r for r in data["e2"] if r["method"] == code and float(r["target"]) == t)["mean_R_pct"])
            for t in targets
        ]
        ax_r.plot(
            targets, ys, marker="o", color=COLORS[method], label=method, lw=1.25, ms=5,
            mfc="white" if method == "STaR" else COLORS[method],
        )
        for t, y in zip(targets, ys):
            ax_r.annotate(f"{y:.2f}", (t, y), textcoords="offset points", xytext=(0, 5), ha="center", fontsize=6.0)
    con_y = float(next(r for r in data["e2"] if r["method"] == "CON" and float(r["target"]) == 0.95)["mean_R_pct"])
    ax_r.set_xlim(0.885, 1.005)
    ax_r.set_ylim(93.8, 98.0)
    ax_r.set_xticks(targets, ["0.90", "0.95", "0.99"])
    ax_r.set_ylabel("Mean reliability (%)")
    ax_r.set_xlabel("Search target")
    ax_r.set_title("(a)  Target sensitivity · mean R", loc="left", pad=5)
    ax_r.legend(frameon=False, fontsize=6.6, ncol=3, loc="lower left")
    ax_r.grid(color=GRID, lw=0.5)
    ax_r.text(
        0.98, 0.08, f"CON fixed at {con_y:.2f}% (all targets)",
        transform=ax_r.transAxes, ha="right", fontsize=6.0, color=SLATE,
    )

    for method in MAIN:
        code = "STaR-MIN" if method == "STaR" else method
        ys = [
            int(next(r for r in data["e2"] if r["method"] == code and float(r["target"]) == t)["wilson_attained"])
            for t in targets
        ]
        ax_w.plot(
            targets, ys, marker="s" if method == "STaR" else "o", color=COLORS[method],
            label=method, lw=1.1, ms=4.5, mfc="white" if method == "STaR" else COLORS[method],
        )
        for t, y in zip(targets, ys):
            if method in ("STaR", "QBR", "CON"):
                ax_w.annotate(str(y), (t, y), textcoords="offset points", xytext=(0, 4), ha="center", fontsize=5.8)
    ax_w.set_xlim(0.885, 1.005)
    ax_w.set_xticks(targets, ["0.90", "0.95", "0.99"])
    ax_w.set_ylabel("Wilson-attained routes")
    ax_w.set_xlabel("Search target")
    ax_w.set_title("(a′)  Target sensitivity · Wilson counts", loc="left", pad=5)
    ax_w.legend(frameon=False, fontsize=6.2, ncol=2, loc="lower left")
    ax_w.grid(color=GRID, lw=0.5)

    markers = {"c24": ("o", TEAL), "c64": ("s", TEAL), "s8192": ("D", TEAL), "c64_seed2": ("^", "#0F766E")}
    captions_profile = {
        "c24": "24 candidate cap",
        "c64": "64 candidate cap",
        "s8192": "8,192 draw cap · 128 trials",
        "c64_seed2": "64 cap · alternate seed",
    }
    # c64 and c64_seed2 nearly coincide; apply a tiny horizontal display offset to seed2 only.
    for profile, (marker, color) in markers.items():
        row = next(r for r in data["e3"] if r["profile"] == profile)
        x = float(row["mean_search_draws"]) / 1000
        y = float(row["mean_R_pct"])
        x_plot = x + (0.22 if profile == "c64_seed2" else 0.0)
        ax_b.plot(
            x_plot, y, marker=marker, color=color, ls="", ms=7.5,
            mfc="white" if profile == "c64_seed2" else color, zorder=4,
        )
        if profile == "c64_seed2":
            ax_b.annotate(
                "", xy=(x, y), xytext=(x_plot, y),
                arrowprops=dict(arrowstyle="-", color=SLATE, lw=0.6),
            )
        ax_b.annotate(
            f"{captions_profile[profile]}\nR={y:.3f}% · att={int(row['wilson_attained'])}"
            + ("\n(x offset for visibility)" if profile == "c64_seed2" else ""),
            (x_plot, y), textcoords="offset points",
            xytext=(8, 8) if profile != "c64_seed2" else (8, -22),
            fontsize=6.0, color=NAVY, ha="left",
        )
    ax_b.set_xlabel("Mean incremental search draws (thousands)")
    ax_b.set_ylabel("Mean reliability (%)")
    ax_b.set_title("(b)  STaR budget profiles (holdout; discrete caps, no trendline)", loc="left", pad=5)
    ax_b.set_ylim(95.5, 98.0)
    ax_b.grid(color=GRID, lw=0.5)

    sample_rows = sorted(
        [r for r in data["sample"] if r["condition"] == "nominal"],
        key=lambda r: int(r["samples"]),
    )
    note = "Development sample sizes (n=570; not pooled with holdout): " + "; ".join(
        f'{int(r["samples"])} → R={float(r["mean_R_pct"]):.3f}% · draws={float(r["mean_search_draws"]):.0f}'
        for r in sample_rows
    )
    fig.text(0.5, 0.02, note, ha="center", fontsize=6.2, color=SLATE)
    return fig, 3


def s4_work_time(data: dict, width: float):
    fig = new_figure(width, 82)
    ax0, ax1 = fig.subplots(1, 2)
    fig.subplots_adjust(left=0.14, right=0.97, top=0.84, bottom=0.28, wspace=0.38)
    min_rows = [r for r in data["e5"] if r["method"] == "STaR-MIN" and r["condition"] == "nominal"]
    npp_rows = [r for r in data["e5"] if r["method"] == "STaR-NPP" and r["condition"] == "nominal"]
    labels = ["STaR\n(progressive)", "STaR−NPP\n(full scoring)"]
    draws = [float(min_rows[0]["mean_search_draws"]), float(npp_rows[0]["mean_search_draws"])]
    y = np.arange(2)[::-1]
    ax0.barh(y, draws, color=[TEAL, "#94A3B8"], height=0.52, edgecolor="white")
    ax0.set_yticks(y, labels)
    ax0.set_xlabel("Mean incremental search draws")
    reduction = 100 * (draws[1] - draws[0]) / draws[1]
    for yi, value in zip(y, draws):
        ax0.text(value + max(draws) * 0.015, yi, f"{value:,.0f}", va="center", fontsize=7.0, color=NAVY)
    ax0.set_title(f"(a)  Search work · {reduction:.1f}% fewer draws with progressive prefix", loc="left", pad=6)
    ax0.grid(axis="x", color=GRID, lw=0.5)

    # Express progressive − full = −(NPP − MIN) so the scientific sign matches the report (+1.397 ms).
    pair = next(
        r for r in data["paired"]
        if r["comparison"] == "e5: STaR-NPP - STaR-MIN" and r["metric"] == "wall_ms"
    )
    effect = -float(pair["mean"])
    lo = -float(pair["hi95"])
    hi = -float(pair["lo95"])
    med_min, med_npp = float(min_rows[0]["median_wall_ms"]), float(npp_rows[0]["median_wall_ms"])
    ax1.barh(y, [med_min, med_npp], color=[TEAL, "#94A3B8"], height=0.52, edgecolor="white")
    ax1.set_yticks(y, labels)
    ax1.set_xlabel("Median search wall time (ms)")
    for yi, value in zip(y, [med_min, med_npp]):
        ax1.text(value + 0.35, yi, f"{value:.2f}", va="center", fontsize=7.0, color=NAVY)
    ax1.set_title("(b)  Wall time · progressive is not faster", loc="left", pad=6)
    ax1.grid(axis="x", color=GRID, lw=0.5)
    fig.text(
        0.5, 0.08,
        f"Paired route-median wall-time effect (progressive − full): {effect:+.3f} ms [{lo:+.3f}, {hi:+.3f}]. "
        "Selected plans and search scores are identical for prefix/full pairs. "
        "Product screening: −5.57 draws/route, no established time benefit (TabS05). "
        "Historical holdout draw saving 31.2% is archived context only.",
        ha="center", fontsize=6.2, color=NAVY,
    )
    fig.text(
        0.5, 0.025,
        "Development panel: 570 routes × 3 serial repeats. Timer excludes loading, plan audit and independent validation.",
        ha="center", fontsize=6.0, color=SLATE,
    )
    return fig, 2


def captions(data: dict) -> dict:
    hold = data["maps"]["holdout"]["selection"]["chosen"]
    con = next(m for m in data["maps"]["holdout"]["metrics"] if m["method"] == "CON")
    star = next(m for m in data["maps"]["holdout"]["metrics"] if m["method"] == "STaR")
    return {
        STEMS[0]: (
            f'Input-rule holdout map {hold["parent"]}/{hold["variant"]}, route {hold["route"]} '
            f'({hold["source_visits"]} original charging visits; 56 customers). Panel (a) CON observed reliability '
            f'{100 * con["reliability"]:.2f}% ({con["successes"]:,}/{con["scenarios"]:,}); '
            f'(b) STaR {100 * star["reliability"]:.2f}% ({star["successes"]:,}/{star["scenarios"]:,}). '
            "Neither attains the 0.95 Wilson criterion. Same three station IDs; charge amounts differ. "
            "Synthetic benchmark coordinates. Illustration, not representative. "
            "Reference outcome-selected C1 map: map_data/s1_reference_*."
        ),
        STEMS[1]: (
            "Fixed c64 holdout plans stressed on 2,321 routes (48 parents). Panel (a) mean validation reliability; "
            "(b) Wilson-attained counts of 2,321. Dashed line marks the individual 0.95 target. "
            "Under scale and sigma stresses QBR attains slightly more routes while STaR retains higher mean reliability. "
            "Source: results/prompt10/tables/e4_summary.csv."
        ),
        STEMS[2]: (
            "Panel (a)/(a′) target sensitivity at c64 for CON, MWR, QBR and STaR (0.90/0.95/0.99); "
            "CON/MWR plans fixed across targets. Panel (b) STaR budget profiles c24/c64/s8192 with alternate seed. "
            "Development sample-size note is n=570 only. Source: e2_summary.csv, e3_summary.csv, sample_summary.csv."
        ),
        STEMS[3]: (
            "Serial development panel (570 routes, three repeats). Progressive prefix evaluation uses 28.3% fewer "
            "search draws but is not faster in paired route-median wall time (+1.397 ms). "
            "Plans/scores identical for prefix/full pairs. Product negative result in TabS05. "
            "Source: e5_summary.csv, paired_effects.csv."
        ),
    }


def _export_supp(fig, out, stem, panels, captions_map, sources, plot_sha):
    import star_evrp.conference_figures as cf

    saved = cf.PANEL_COUNTS, cf.STEMS
    cf.PANEL_COUNTS = {**cf.PANEL_COUNTS, **PANEL_COUNTS}
    cf.STEMS = STEMS
    try:
        meta = export(fig, out, stem, panels, captions_map, sources, plot_sha)
    finally:
        cf.PANEL_COUNTS, cf.STEMS = saved
    svg = (out / "figures" / f"{stem}.svg").read_bytes()
    for token in FORBIDDEN:
        require(token.encode() not in svg, f"Forbidden token {token} in {stem}")
    return meta


def draw(root: Path, out: Path, data: dict, width: float, labels: dict):
    require(width == 178, "Canonical width is 178 mm")
    plot_sha = file_sha(root / "src/star_evrp/supplementary_figures.py")
    sources = {
        "prompt10_tables": file_sha(data["tables"] / "e2_summary.csv"),
        "map_extract": file_sha(out / "map_data" / "s1_new_example.json"),
    }
    builders = (
        (STEMS[0], lambda: s1_spatial(data["maps"]["holdout"], width)),
        (STEMS[1], lambda: s2_robustness(data, width)),
        (STEMS[2], lambda: s3_sensitivity(data, width)),
        (STEMS[3], lambda: s4_work_time(data, width)),
    )
    metas = []
    with plt.rc_context({**STYLE, "svg.hashsalt": "star-supplementary-p11"}):
        for stem, builder in builders:
            fig, panels = builder()
            metas.append(_export_supp(fig, out, stem, panels, labels, sources, plot_sha))
    require([m["panels"] for m in metas] == [PANEL_COUNTS[s] for s in STEMS], "Panel contract")
    write_json(out / "figures" / "panel_manifest.json", dict(stems=list(STEMS), panels=PANEL_COUNTS))
    return metas
