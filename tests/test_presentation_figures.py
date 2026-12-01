"""Prompt-12 presentation package retired under Prompt 13.

Active slides reuse the cleaned paper_results / supplementary_results PNGs.
Historical Prompt 12 builders remain in src/ for archive worktrees.
"""

from pathlib import Path

import pytest

from star_evrp.presentation_figures import BACKUP, METHODS, STEMS

ROOT = Path(__file__).resolve().parents[1]


def test_stems_and_methods():
    assert list(STEMS) == [
        "P1_main_comparison",
        "P2_robustness",
        "P3_sensitivity",
        "P4_computation",
    ]
    assert METHODS == ("CON", "MWR", "QBR", "STaR")
    assert BACKUP == "backup_route_map"


def test_presentation_folder_retired():
    assert not (ROOT / "results" / "presentation_figures").exists()
    paper = ROOT / "results" / "paper_results"
    assert (paper / "Fig01_spatial_charging_repair.png").is_file()
    assert (paper / "Fig02_comparative_reliability.png").is_file()


@pytest.mark.skip(reason="Prompt 12 package removed; rebuild from archive tag if needed")
def test_build_isolated():
    pass
