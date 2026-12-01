# Prompt 13 — Final report

## Scope

File organization, figure cleanup, documentation, and verification only. No optimizer changes, no Monte Carlo / optimization reruns, no manuscript edits, no new research phase.

## Starting point

| Item | Value |
| --- | --- |
| Branch | `research/prompt13-final-results` |
| Starting HEAD | `6e95826924772c6664fbf902c6a954518710e3c4` |
| Pre-Prompt-10 publication | `3d2062f0b013d667a2a48f9c1a193360c537da5d` |
| Prompt 10 evidence | `b7705f1175316ad5b6b2dca41da73c729f19f7cd` (`star-prompt10-evidence-v1`) |

Remote tags verified present: `star-research-archive-v1`, `star-phase3-freeze-v1`, `star-prompt10-evidence-v1`.

## Before → after inventory

**Before (tracked under `results/`):** `conference/` (64), `prompt10/` (563), `supplementary/` (44), `presentation_figures/` (26), `_p12_scratch/` (1).

**After (active `results/` only):**

```text
results/paper_results/          4 PNG + 3 MD
results/supplementary_results/  4 PNG + 6 MD
```

Builder inputs and prior exhibits relocated to `reproducibility/evidence/` (conference inputs, Prompt 10 tables, prior PNGs, conference docs). Full prior trees remain in git history and remote tags — storage reduction in the active checkout is real removal of duplicate active copies, not deletion of recoverability.

## Intentional changes

- Flat PNG + Markdown results only; no PDF/SVG/CSV/JSON/ZIP inside `results/`.
- Removed embedded gray figure footers / glossary paragraphs / source-path captions.
- Paper Fig01 kept as original C1 map (not the crowded R2 multi-station map).
- Fig02 retains paired bootstrap intervals (not the Prompt 12 attainment-only substitute).
- Comparative methods limited to CON / MWR / QBR / STaR on visible exhibits.
- `conference_data.inputs_dir` prefers `reproducibility/evidence/conference_inputs/`.
- New builder: `src/star_evrp/final_results.py` + `scripts/build_final_results.py`.

## Numerical verification

Reconciled against evidence CSVs (unchanged SHA-256 for `method_summary.csv` and paired effects from preflight). Spot checks:

| Check | Expected | Status |
| --- | --- | --- |
| Mean R CON/MWR/QBR/STaR | 80.97 / 95.29 / 95.21 / 97.31 | pass |
| Attained | 1686 / 2052 / 2183 / 2211 | pass |
| Paired pp | +16.35 / +2.02 / +2.10 | pass |
| Fig01 successes | 3063 / 10000 | pass |
| Holdout NPP draws | 13024 vs 18927 (−31.2%) | pass |
| STaR stress means | 97.314 / 96.003 / 96.997 / 97.321 | pass |
| Budget draws/R | 5381/95.818; 13024/97.314; 8024/97.669 | pass |
| Dev timing | 13275 vs 18515 draws; 18.50 vs 17.37 ms | pass |
| Product screening | identical R/plans; −5.57 draws (0.043%) | pass |

## Per-figure visual inspection

Each final PNG was opened individually after render:

| Figure | Verdict | Fixes applied |
| --- | --- | --- |
| Fig01 | PASS | C1 map; reserved legend band; station callouts; no gray footer |
| Fig02 | PASS | Removed under-panel gray sentences; kept paired intervals + succinct target label |
| Fig03 | PASS | Short panel titles; denominators retained |
| Fig04 | PASS | Labels “early stopping” / “full evaluation” |
| FigS01 | PASS | Shared top legend (no title collision); plain condition names |
| FigS02 | PASS | Shared top legend; QBR/STaR only on plot |
| FigS03 | PASS | Discrete labels without trendline; no internal codes |
| FigS04 | PASS | Zero-based bars; no speedup claim on image |

## Tests run

```text
python -B scripts/build_final_results.py --check-inventory
python -B -m pytest tests -q
```

Observed: inventory pass; **114 passed, 3 skipped** (skipped = retired Prompt 11/12 multi-format rebuild hooks).

## Explicit non-actions

- No optimization or Monte Carlo reruns.
- No algorithm / config / seed / manuscript edits.
- No push or tag rewrite.
- License / release authorization remains pending (`docs/LICENSE_DECISION.md`).
- No new standalone presentation package.

## Blockers

None for the requested structure and figure quality. Historical Prompt 11/12 multi-format rebuilds require an archive worktree (documented).
