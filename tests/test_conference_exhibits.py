"""Prompt-09 scientific contracts against Prompt-13 evidence + paper_results."""

from pathlib import Path

import pytest

from star_evrp.conference_data import DISPLAY, load_snapshot
from star_evrp.conference_figures import PANEL_COUNTS, STEMS
from star_evrp.phase4_results import read_json

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "results" / "paper_results"
EVIDENCE = ROOT / "reproducibility" / "evidence" / "conference_inputs"
DOCS_ARCHIVAL = ROOT / "docs" / "ARCHIVAL_EVIDENCE.md"
EVIDENCE_ARCHIVAL = ROOT / "reproducibility" / "evidence" / "conference_docs" / "ARCHIVAL_EVIDENCE.md"


def test_snapshot_inputs_present_and_hashed():
    data = load_snapshot(ROOT, out=None)
    assert data["comparison"][0]["method"] == "CON"
    assert [round(r["reliability_pct"], 2) for r in data["comparison"]] == [80.97, 95.29, 95.21, 97.31]
    assert [r["attained"] for r in data["comparison"]] == [1686, 2052, 2183, 2211]
    assert data["exact_routewise_npp_equality"] is True
    assert [r["n"] for r in data["complexity"]] == [1587, 159, 575]
    assert [r["nonattained"] for r in data["complexity"]] == [4, 4, 102]


def test_four_figures_three_tables_panel_contract():
    assert list(STEMS) == [
        "Fig01_spatial_charging_repair",
        "Fig02_comparative_reliability",
        "Fig03_charging_complexity",
        "Fig04_progressive_evaluation",
    ]
    assert [PANEL_COUNTS[s] for s in STEMS] == [2, 2, 2, 1]
    for stem in STEMS:
        assert (PAPER / f"{stem}.png").is_file()
    for stem in (
        "Tab01_experimental_configuration",
        "Tab02_method_comparison",
        "Tab03_component_ablation",
    ):
        assert (PAPER / f"{stem}.md").is_file()


def test_method_whitelist_in_paper_tables():
    banned = ("FSPC", "SLS", "AS1", "FT-SAA", "Fig05", "Sup01", "Sup02", "star_framework")
    for path in PAPER.glob("Tab*.md"):
        text = path.read_text(encoding="utf-8", errors="ignore")
        for token in banned:
            assert token not in text, f"{token} in {path.name}"
    tab02 = (PAPER / "Tab02_method_comparison.md").read_text(encoding="utf-8")
    for method in DISPLAY:
        assert method in tab02
    tab03 = (PAPER / "Tab03_component_ablation.md").read_text(encoding="utf-8")
    assert "Partial charging" in tab03
    assert "Progressive evaluation" in tab03


def test_fig01_route_and_npp_draws():
    selection = read_json(EVIDENCE / "fig01_route.json")
    chosen = selection["chosen"]
    assert (chosen["parent"], chosen["variant"], chosen["route"]) == ("C1_10_3", "A", 106)
    data = load_snapshot(ROOT, out=None)
    assert abs(data["npp"]["saved_draws"] - 5903.110728134425) < 1e-6
    assert abs(data["npp"]["reduction_pct"] - 31.18844768708989) < 1e-6
    assert data["example"]["metrics"][0]["successes"] == 3063
    assert data["example"]["metrics"][1]["successes"] == 10000


def test_archival_disclosure_present_but_not_as_figure():
    path = DOCS_ARCHIVAL if DOCS_ARCHIVAL.is_file() else EVIDENCE_ARCHIVAL
    assert path.is_file(), "ARCHIVAL_EVIDENCE.md missing from docs/ and evidence/"
    text = path.read_text(encoding="utf-8")
    assert "FSPC" in text
    assert "SLS" in text
    assert not (PAPER / "Fig02_star_framework.png").exists()


def test_missing_inputs_fail(tmp_path):
    empty = tmp_path / "empty_out"
    empty.mkdir()
    with pytest.raises(FileNotFoundError):
        load_snapshot(tmp_path, empty)
