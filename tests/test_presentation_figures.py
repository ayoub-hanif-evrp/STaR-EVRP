"""Prompt-12 presentation figure tests."""

from pathlib import Path

import pytest
from PIL import Image

from star_evrp.phase4_results import file_sha, read_json
from star_evrp.presentation_figures import BACKUP, FORBIDDEN, METHODS, STEMS, build, sha256_file

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "presentation_figures"
CONFERENCE = ROOT / "results" / "conference"
PRE = ROOT / "results" / "_p12_scratch" / "conference_hashes_pre.json"


def test_stems_and_methods():
    assert list(STEMS) == [
        "P1_main_comparison",
        "P2_robustness",
        "P3_sensitivity",
        "P4_computation",
    ]
    assert METHODS == ("CON", "MWR", "QBR", "STaR")


def test_conference_unchanged():
    if not PRE.is_file():
        pytest.skip("preflight hash missing")
    pre = read_json(PRE)
    current = {
        (p.relative_to(ROOT).as_posix().replace("\\", "/"), sha256_file(p), p.stat().st_size)
        for p in CONFERENCE.rglob("*") if p.is_file()
    }
    expected = {(a.replace("\\", "/"), b, int(c)) for a, b, c in pre["files"]}
    assert current == expected


def test_outputs_exist_and_clean():
    if not OUT.is_dir():
        pytest.skip("Build presentation figures first")
    for stem in list(STEMS) + [BACKUP]:
        png = OUT / "figures" / f"{stem}.png"
        assert png.is_file()
        assert (OUT / "figures" / f"{stem}.pdf").is_file()
        assert (OUT / "figures" / f"{stem}.svg").is_file()
        assert (OUT / "figures" / f"{stem}.json").is_file()
        img = Image.open(png)
        assert img.size[0] >= 1920
        svg = (OUT / "figures" / f"{stem}.svg").read_text(encoding="utf-8", errors="ignore")
        for token in FORBIDDEN:
            assert token not in svg, token


def test_build_isolated(tmp_path):
    before = file_sha(CONFERENCE / "figures" / "Fig01_spatial_charging_repair.png")
    out = tmp_path / "pres"
    build(ROOT, out)
    assert file_sha(CONFERENCE / "figures" / "Fig01_spatial_charging_repair.png") == before
    assert (out / "figures" / "P1_main_comparison.png").is_file()
    assert read_json(out / "checks" / "reconciliation.json")["status"] == "pass"
