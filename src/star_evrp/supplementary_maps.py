"""Deterministic holdout map extracts for Prompt-11 supplementary figure S1."""

from __future__ import annotations

import gzip
import json
import shutil
from pathlib import Path

from star_evrp.charge_plan import ChargePlan, customer_node_ids
from star_evrp.conference_data import inputs_dir
from star_evrp.conference_physics import physical_events
from star_evrp.phase3 import _route, physics_for, read_bundle
from star_evrp.phase4_results import canonical, plan_link, read_json, require, sha
from star_evrp.phase6_archive import csv_rows, write_csv, write_json
from star_evrp.prompt10_runner import MIN
from star_evrp.route_validator import validate_repair
from star_evrp.data_loader import load_instance

MAP_SELECTION_RULE = (
    "Lexicographically first (parent, variant, route) among holdout R2/RC2 routes with "
    ">=3 original charging visits and an e2 CON/STaR bundle present. No outcome filtering."
)
REFERENCE_STEMS = (
    "route.json",
    "stops.csv",
    "nodes.csv",
    "metrics.csv",
    "charging_events.csv",
    "physical_summary.csv",
)
DISPLAY = {"CON": "CON", MIN: "STaR"}


def prompt10_root(root: Path) -> Path:
    path = root / "results" / "prompt10"
    require(path.is_dir(), "Missing results/prompt10 evidence")
    return path


def e2_bundle(root: Path, parent: str, variant: str) -> Path:
    path = prompt10_root(root) / "raw" / "e2" / f"{parent}__{variant}.json.gz"
    require(path.is_file(), f"Missing e2 bundle: {path.name}")
    return path


def _source_visits(row: dict) -> int | None:
    for key in ("source_visits", "CON_visits", "original_visits"):
        if key in row and row[key] not in ("", None):
            return int(float(row[key]))
    vb = row.get("visit_bin") or ""
    if vb.startswith("3") or vb == "3+":
        return 3
    return None


def list_map_candidates(root: Path) -> list[dict]:
    metrics = csv_rows(inputs_dir(root) / "holdout_route_metrics.csv")
    seen = set()
    out = []
    for row in metrics:
        parent = row["parent"]
        if not (parent.startswith("R2_") or parent.startswith("RC2_")):
            continue
        visits = _source_visits(row)
        if visits is None or visits < 3:
            continue
        key = (parent, row["variant"], int(float(row["route"])))
        if key in seen:
            continue
        seen.add(key)
        bundle = e2_bundle(root, parent, row["variant"])
        out.append(
            dict(
                parent=parent,
                variant=row["variant"],
                route=key[2],
                source_visits=visits,
                family=row.get("family"),
                bundle=bundle.as_posix(),
                has_bundle=True,
            )
        )
    out.sort(key=lambda d: (d["parent"], d["variant"], d["route"]))
    return out


def select_holdout_map(root: Path) -> dict:
    eligible = list_map_candidates(root)
    require(eligible, "No eligible R2/RC2 holdout map candidate")
    return dict(
        rule=MAP_SELECTION_RULE,
        n_candidates=len(eligible),
        n_eligible=len(eligible),
        chosen=eligible[0],
        candidates_preview=eligible[:50],
    )


def _metric(bundle_rows: list, route: int, method: str, target: float = 0.95):
    for row in bundle_rows:
        if row["route_id"] == route and row["method"] == method and row["target"] == target:
            return row
    raise KeyError((route, method, target))


def build_holdout_geometry(root: Path, chosen: dict) -> dict:
    """Replay CON vs STaR-MIN plans at target 0.95 with independent physics checks."""
    config = read_json(inputs_dir(root) / "config.json")
    cfg = dict(
        battery_capacity=config["battery_capacity"],
        energy_consumption_rate=config["energy_consumption"],
        station_windows=config.get("station_windows", False),
        validation_seed=config["validation_seed"],
    )
    physics = physics_for(cfg)
    parent, variant, route = chosen["parent"], chosen["variant"], chosen["route"]
    instance = load_instance(root, parent, variant)
    bundle = read_bundle(Path(chosen["bundle"]))["rows"]["metrics"]
    con_row, star_row = _metric(bundle, route, "CON"), _metric(bundle, route, MIN)
    source_plan = con_row["plan"]
    baseline = _route(source_plan)
    nodes = [dict(node=n.node_id, type=n.node_type.value, x=n.x, y=n.y) for n in instance.nodes]
    stops, metrics, totals, charges = [], [], [], []
    for method, row, label in (("CON", con_row, "CON"), ("STaR", star_row, MIN)):
        plan_link(row, row["plan"], source_plan)
        route_obj = _route(row["plan"])
        trace = validate_repair(instance, baseline, route_obj, physics)
        customers = customer_node_ids(instance, route_obj)
        require(
            customers == customer_node_ids(instance, baseline) and route_obj.route_id == route,
            "Customer sequence or route id changed",
        )
        fp = ChargePlan.from_route(instance, route_obj).fingerprint()
        require(fp == row["plan"]["fingerprint"], "Plan fingerprint mismatch")
        require(row["plan_sha256"] == sha(canonical(row["plan"])), "Plan digest mismatch")
        require(trace.end_clock == row["plan"]["zero_wait_completion"], "Zero-wait completion mismatch")
        events, summary = physical_events(instance, physics, trace, method)
        require(
            [(e["node"], e["type"], e["charged"]) for e in events]
            == [(e[0], e[1], e[4]) for e in row["plan"]["events"]],
            "Stop order or charge amount differs from archive",
        )
        stops.extend(events)
        totals.append(summary)
        for event in events:
            if event["type"] == "station":
                charges.append(dict(plan=method, node=event["node"], charged=event["charged"]))
        v = row["validation"]
        both = v["late_both"]
        metrics.append(
            dict(
                method=method,
                successes=v["successes"],
                scenarios=v["n"],
                reliability=v["reliability"],
                completion=v["completion"],
                wilson_lower=v["wilson95_lower_one_sided"],
                attained=v["attained"],
                customer_only=v["late_customer"] - both,
                depot_only=v["late_depot"] - both,
                joint=both,
                tape_seed=v["tape_seed"],
                fingerprint=fp,
                plan_digest=row["plan_sha256"],
                source=row.get("source"),
                archive_method=label,
            )
        )
    require(len({m["tape_seed"] for m in metrics}) == 1, "Validation tape not paired")
    selection = dict(
        rule=MAP_SELECTION_RULE,
        chosen=dict(
            parent=parent,
            variant=variant,
            route=route,
            source_visits=chosen["source_visits"],
            family=chosen.get("family"),
        ),
        bundle=chosen["bundle"],
        customer_order=customer_node_ids(instance, baseline),
        example_scope="Input-rule holdout illustration (not outcome-selected)",
    )
    return dict(selection=selection, nodes=nodes, stops=stops, metrics=metrics, totals=totals, charges=charges)


def copy_reference_maps(root: Path, map_dir: Path) -> dict:
    src = inputs_dir(root)
    map_dir.mkdir(parents=True, exist_ok=True)
    copied = {}
    for stem in REFERENCE_STEMS:
        source = src / f"fig01_{stem}"
        dest = map_dir / f"s1_reference_{stem}"
        require(source.is_file(), f"Missing conference map source {source.name}")
        shutil.copy2(source, dest)
        copied[dest.name] = dest
    return copied


def write_map_extracts(out: Path, reference: dict, holdout: dict, selection_log: dict) -> None:
    folder = out / "map_data"
    folder.mkdir(parents=True, exist_ok=True)
    write_json(folder / "s1_new_route.json", holdout["selection"])
    write_json(folder / "s1_selection_log.json", selection_log)
    # Curated new-map CSV extracts
    headers = [
        "plan", "index", "node", "type", "x", "y", "customer_order", "station_order",
        "leg_distance", "distance", "consumed", "charged", "battery_arrival", "battery_departure",
    ]
    rows = [
        {k: stop.get(k) for k in headers}
        for stop in holdout["stops"]
    ]
    write_csv(folder / "s1_new_stops.csv", rows, headers)
    write_csv(
        folder / "s1_new_metrics.csv",
        holdout["metrics"],
        list(holdout["metrics"][0]),
    )
    write_csv(
        folder / "s1_new_nodes.csv",
        holdout["nodes"],
        ["node", "type", "x", "y"],
    )
    write_json(
        folder / "s1_new_example.json",
        dict(
            selection=holdout["selection"],
            metrics=holdout["metrics"],
            charges=holdout["charges"],
            totals=holdout["totals"],
            digest=sha(canonical({k: holdout[k] for k in ("metrics", "charges", "totals")})),
        ),
    )


def extract_maps(root: Path, out: Path) -> dict:
    """Select route, verify geometry, copy reference Fig01 inputs, write map_data."""
    log = select_holdout_map(root)
    chosen = log["chosen"]
    require(
        (chosen["parent"], chosen["variant"], chosen["route"]) == ("R2_10_2", "A", 1),
        "Map selection anchor",
    )
    holdout = build_holdout_geometry(root, chosen)
    con = next(m for m in holdout["metrics"] if m["method"] == "CON")
    star = next(m for m in holdout["metrics"] if m["method"] == "STaR")
    require(abs(con["reliability"] - 0.0964) < 1e-4, "CON reliability anchor")
    require(abs(star["reliability"] - 0.3153) < 1e-4, "STaR reliability anchor")
    require(con["attained"] is False and star["attained"] is False, "Attainment anchor")
    reference = copy_reference_maps(root, out / "map_data")
    write_map_extracts(out, reference, holdout, log)
    return dict(selection=log, holdout=holdout, reference=[p.name for p in reference.values()])