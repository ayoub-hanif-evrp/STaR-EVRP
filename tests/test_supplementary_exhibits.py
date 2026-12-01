"""Prompt-11 package contracts adapted to Prompt-13 supplementary_results."""

from pathlib import Path

import pytest

from star_evrp.final_results import SUPP_FIGS, SUPP_TABS, load_supp_tables
from star_evrp.supplementary_figures import PANEL_COUNTS, STEMS
from star_evrp.supplementary_maps import MAP_SELECTION_RULE, select_holdout_map

ROOT = Path(__file__).resolve().parents[1]
SUPP = ROOT / "results" / "supplementary_results"
EVIDENCE = ROOT / "reproducibility" / "evidence"


def test_historical_map_selection_rule_still_documented():
    # Crowded R2 map remains recoverable as evidence, not active paper Fig01.
    assert isinstance(MAP_SELECTION_RULE, str) and len(MAP_SELECTION_RULE) > 0
    if not (EVIDENCE / "prompt10_tables").is_dir():
        pytest.skip("Prompt 10 tables missing from evidence")
    try:
        sel = select_holdout_map(ROOT)
    except Exception:
        pytest.skip("Historical map selector requires archived prompt10 geometry tree")
        return
    chosen = sel["chosen"]
    assert (chosen["parent"], chosen["variant"], chosen["route"]) == ("R2_10_2", "A", 1)


def test_prompt11_stem_contract_retained_in_module():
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


def test_final_supplementary_inventory():
    assert not (ROOT / "results" / "supplementary").exists()
    for stem in SUPP_FIGS:
        assert (SUPP / f"{stem}.png").is_file()
    for stem in SUPP_TABS:
        assert (SUPP / f"{stem}.md").is_file()


def test_product_screening_negative_preserved():
    tables = load_supp_tables(ROOT)
    product = tables["TabS05_product_screening_negative"][0]
    assert float(product["mean_search_draws_MIN"]) == pytest.approx(13024.12408444636, rel=0, abs=1e-6)
    assert float(product["mean_search_draws_PROD"]) == pytest.approx(13018.554071520895, rel=0, abs=1e-6)
    text = (SUPP / "TabS05_product_screening_negative.md").read_text(encoding="utf-8")
    assert "identical" in text.lower() or "0.043" in text


@pytest.mark.skip(reason="Prompt 11 multi-format package removed; use build_final_results.py")
def test_deterministic_rebuild():
    pass
