# Archive recovery and reproduction

## Immutable research archive

| Reference | Value |
| --- | --- |
| Archival tag | `star-research-archive-v1` |
| Archival commit | `1ad987a328679263e5d8ba40330ffe1a11409db1` |
| Frozen optimizer tag | `star-phase3-freeze-v1` |
| Frozen optimizer commit | `c657aa69d55178c85b4759475933b36d1bcc2181` |
| Prompt 10 evidence tag | `star-prompt10-evidence-v1` |
| Prompt 10 evidence commit | `b7705f1175316ad5b6b2dca41da73c729f19f7cd` |
| Pre-Prompt-10 publication commit | `3d2062f0b013d667a2a48f9c1a193360c537da5d` |
| Prompt 12 layout commit | `6e95826924772c6664fbf902c6a954518710e3c4` |

Remote availability was verified with `git ls-remote --tags origin` during Prompt 13. Do not rewrite or delete these tags.

Recover the full Phase 1–8 tree (including historical `results/phase*` folders) in a separate worktree:

```powershell
git fetch --tags
git worktree add --detach ../STaR-EVRP-research-archive star-research-archive-v1
```

Exact optimizer reruns use the freeze tag in another worktree:

```powershell
git worktree add --detach ../STaR-EVRP-freeze star-phase3-freeze-v1
```

Recover the complete Prompt 10 evidence tree (raw checkpoints, tables, figures, ZIP):

```powershell
git worktree add --detach ../STaR-EVRP-prompt10-evidence star-prompt10-evidence-v1
# Verify: results/prompt10/manifest.json and results/prompt10/checksums.sha256
```

Recover the Prompt 09 multi-format conference package / Prompt 11–12 layouts from the commits above (or from `main` history around those SHAs).

## Active final results (Prompt 13)

Active checkout `results/` contains only:

- `results/paper_results/` — four PNG + three Markdown tables
- `results/supplementary_results/` — four PNG + six Markdown tables

Numerical builder inputs: `reproducibility/evidence/conference_inputs/` and `reproducibility/evidence/prompt10_tables/`.

```powershell
$env:OPENBLAS_NUM_THREADS='1'; $env:OMP_NUM_THREADS='1'; $env:MKL_NUM_THREADS='1'
python -B scripts/build_final_results.py --check-inventory
python -B -m pytest tests/test_final_results.py tests/test_conference_exhibits.py -q
```

Captions and caveats: [RESULTS_GUIDE.md](RESULTS_GUIDE.md). Archival method disclosures: [ARCHIVAL_EVIDENCE.md](ARCHIVAL_EVIDENCE.md).

## Historical package rebuilds (archive worktrees only)

On a worktree that still contains `results/conference/` and `results/prompt10/`:

```powershell
python -B scripts/build_conference_exhibits.py build --output results/conference
python -B scripts/build_supplementary_exhibits.py build --output results/supplementary
python -B scripts/build_presentation_figures.py  # if present at that revision
```

These commands must not be used to repopulate obsolete folders in the Prompt 13 active checkout.

## Historical reports at the archive revision

- `docs/PHASE3_FINAL_REPORT.md`, `docs/PHASE3_PRE_REGISTERED_ANALYSIS.md`
- `docs/PHASE5_FINAL_REPORT.md`, `docs/PHASE6_FINAL_REPORT.md`
- `docs/PHASE4_FINAL_REPORT.md`, conference refinement reports
- Result ZIPs under `results/phase5/`, `results/phase6/`, prior `results/conference/`

## Intentionally archived active tests

The following tests target historical phase trees and were removed from the active checkout after archive verification. Recover them from `star-research-archive-v1`:

- `tests/test_phase3.py`, `tests/test_phase4_results.py`
- `tests/test_phase5_results.py`, `tests/test_phase5_ablations.py`
- `tests/test_phase6_results.py`, `tests/test_phase6_math.py`
- `tests/test_phase25.py`
