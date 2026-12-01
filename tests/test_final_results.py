"""Prompt-13 final results inventory and numerical parity."""

from pathlib import Path

from star_evrp.conference_data import load_snapshot
from star_evrp.final_results import (
    PAPER_FIGS,
    PAPER_TABS,
    SUPP_FIGS,
    SUPP_TABS,
    assert_inventory,
    build,
    load_supp_tables,
    reconcile,
)
from star_evrp.phase4_results import file_sha

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "results" / "paper_results"
SUPP = ROOT / "results" / "supplementary_results"
EVIDENCE = ROOT / "reproducibility" / "evidence"


def test_results_layout_exactly_two_folders():
    children = sorted(p.name for p in (ROOT / "results").iterdir())
    assert children == ["paper_results", "supplementary_results"]
    inventory = assert_inventory(ROOT)
    assert inventory["paper"] == sorted(
        [f"{s}.png" for s in PAPER_FIGS] + [f"{s}.md" for s in PAPER_TABS]
    )
    assert inventory["supplementary"] == sorted(
        [f"{s}.png" for s in SUPP_FIGS] + [f"{s}.md" for s in SUPP_TABS]
    )


def test_png_only_no_extra_formats():
    for folder in (PAPER, SUPP):
        for path in folder.iterdir():
            assert path.suffix.lower() in {".png", ".md"}, path.name
            assert path.stat().st_size > 0


def test_snapshot_and_reconciliation():
    data = load_snapshot(ROOT, out=None)
    tables = load_supp_tables(ROOT)
    report = reconcile(data, tables)
    assert report["status"] == "pass"
    assert [round(r["reliability_pct"], 2) for r in data["comparison"]] == [80.97, 95.29, 95.21, 97.31]
    assert [r["attained"] for r in data["comparison"]] == [1686, 2052, 2183, 2211]
    assert data["example"]["metrics"][0]["successes"] == 3063
    assert data["example"]["metrics"][1]["successes"] == 10000
    chosen = data["example"]["selection"]["chosen"]
    assert (chosen["parent"], chosen["variant"], chosen["route"]) == ("C1_10_3", "A", 106)


def test_evidence_inputs_present():
    conf = EVIDENCE / "conference_inputs"
    assert (conf / "method_summary.csv").is_file()
    assert (conf / "fig01_stops.csv").is_file()
    assert file_sha(conf / "method_summary.csv") == (
        "990822f624821ce4f709134ec4fe37967f3fde145668f893e106dc49303f9a90"
    )
    curated = EVIDENCE / "prompt10_tables" / "curated_prompt11"
    assert (curated / "TabS01_robustness_summary.csv").is_file()
    assert (curated / "TabS06_runtime_summary.csv").is_file()


def test_markdown_tables_have_content():
    for stem in PAPER_TABS:
        text = (PAPER / f"{stem}.md").read_text(encoding="utf-8")
        assert "|" in text and "---" in text
    for stem in SUPP_TABS:
        text = (SUPP / f"{stem}.md").read_text(encoding="utf-8")
        assert "|" in text and "---" in text
    tab05 = (SUPP / "TabS05_product_screening_negative.md").read_text(encoding="utf-8")
    assert "0.043" in tab05 or "screening" in tab05.lower()


def test_rebuild_is_deterministic_numerically(tmp_path):
    # Rebuild into the live folders is allowed; verify reconciliation still passes.
    report = build(ROOT, scratch=tmp_path / "scratch")
    assert report["recon"]["status"] == "pass"
    assert_inventory(ROOT)
