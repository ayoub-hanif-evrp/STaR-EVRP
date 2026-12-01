"""Prompt-11 curated supplementary package tests."""

from pathlib import Path

import pytest

from star_evrp.conference_data import DISPLAY
from star_evrp.conference_figures import STEMS as CONFERENCE_STEMS
from star_evrp.phase4_results import file_sha, read_json
from star_evrp.phase6_archive import csv_rows
from star_evrp.supplementary_exhibits import _digest_set, build, hash_conference_tree, verify_conference_unchanged
from star_evrp.supplementary_figures import PANEL_COUNTS, STEMS
from star_evrp.supplementary_maps import MAP_SELECTION_RULE, select_holdout_map

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "supplementary"
CONFERENCE = ROOT / "results" / "conference"
ANCHOR_FILE = ROOT / "results" / "_p11_scratch" / "conference_hashes_pre.json"


def test_map_selection_rule_and_anchors():
    sel = select_holdout_map(ROOT)
    assert sel["rule"] == MAP_SELECTION_RULE
    chosen = sel["chosen"]
    assert (chosen["parent"], chosen["variant"], chosen["route"]) == ("R2_10_2", "A", 1)
    assert chosen["source_visits"] >= 3


def test_conference_preservation():
    current = hash_conference_tree(ROOT)
    if ANCHOR_FILE.is_file():
        ref = read_json(ANCHOR_FILE)
        assert _digest_set(ref) == _digest_set(current)
    for stem in CONFERENCE_STEMS:
        for ext in ("png", "pdf", "svg", "json"):
            assert (CONFERENCE / "figures" / f"{stem}.{ext}").is_file()


def test_supplementary_figure_contract():
    assert list(STEMS) == [
        "S1_spatial_charging_repair",
        "S2_robustness",
        "S3_sensitivity",
        "S4_work_versus_time",
    ]
    assert PANEL_COUNTS[STEMS[0]] == 2
    assert PANEL_COUNTS[STEMS[1]] == 2
    assert PANEL_COUNTS[STEMS[2]] == 3
    assert PANEL_COUNTS[STEMS[3]] == 2
    if not OUT.is_dir():
        pytest.skip("Run build_supplementary_exhibits.py build first")
    for stem in STEMS:
        for ext in ("png", "pdf", "svg", "json"):
            assert (OUT / "figures" / f"{stem}.{ext}").is_file()
        svg = (OUT / "figures" / f"{stem}.svg").read_text(encoding="utf-8", errors="ignore")
        for token in ("FSPC", "SLS"):
            assert token not in svg


def test_tables_and_map_metrics():
    if not OUT.is_dir():
        pytest.skip("Supplementary output missing")
    product = csv_rows(OUT / "tables" / "TabS05_product_screening_negative.csv")[0]
    assert float(product["mean_search_draws_MIN"]) == pytest.approx(13024.12408444636, rel=0, abs=1e-6)
    assert float(product["mean_search_draws_PROD"]) == pytest.approx(13018.554071520895, rel=0, abs=1e-6)
    example = read_json(OUT / "map_data" / "s1_new_example.json")
    con = next(m for m in example["metrics"] if m["method"] == "CON")
    star = next(m for m in example["metrics"] if m["method"] == "STaR")
    assert con["reliability"] == pytest.approx(0.0964, abs=1e-4)
    assert star["reliability"] == pytest.approx(0.3153, abs=1e-4)
    assert (OUT / "map_data" / "s1_reference_stops.csv").is_file()


def test_deterministic_rebuild(tmp_path):
    out_a = tmp_path / "a"
    out_b = tmp_path / "b"
    build(ROOT, out_a)
    build(ROOT, out_b)
    for stem in STEMS:
        assert file_sha(out_a / "figures" / f"{stem}.png") == file_sha(out_b / "figures" / f"{stem}.png")
    rows_a = csv_rows(out_a / "tables" / "TabS02_target_sensitivity.csv")
    rows_b = csv_rows(out_b / "tables" / "TabS02_target_sensitivity.csv")
    assert rows_a == rows_b


def test_manifest_methods():
    if not (OUT / "manifest.json").is_file():
        pytest.skip("manifest missing")
    manifest = read_json(OUT / "manifest.json")
    assert manifest["methods"] == list(DISPLAY)
    assert manifest["prompt"] == "PROMPT_11"
    check = verify_conference_unchanged(ROOT, OUT)
    assert check["status"] == "pass"


def test_build_never_touches_conference(tmp_path):
    before = file_sha(CONFERENCE / "figures" / "Fig01_spatial_charging_repair.png")
    out = tmp_path / "supp"
    build(ROOT, out)
    assert file_sha(CONFERENCE / "figures" / "Fig01_spatial_charging_repair.png") == before
    assert not out.resolve().is_relative_to(CONFERENCE.resolve())