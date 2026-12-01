# Prompt 12 final report — presentation figures only

Branch: `research/prompt12-presentation-figures`  
Baseline: `b90a583` (Prompt 11 on `main`)

## Figures produced

| Stem | Sources | Finding |
| --- | --- | --- |
| P1_main_comparison | `method_summary.csv` | STaR 97.31% mean R; 2,211/2,321 routes meet target |
| P2_robustness | `e4_summary.csv` | STaR highest mean R under four wait settings |
| P3_sensitivity | `e2_summary.csv`, `e3_summary.csv` | Stable STaR reliability across targets; discrete effort trade-offs |
| P4_computation | `e5_summary.csv` | ~28% fewer simulations; no runtime speedup |
| backup_route_map | conference `fig01_*` | Optional C1 illustration (30.6% → 100.0% observed) |

Outputs: `results/presentation_figures/` (PNG ≥1920 px wide, PDF, SVG, JSON).

## Simplifications

- Removed internal names (STaR-MIN/NPP/PROD, FSPC, stress codes).
- Replaced stress jargon with: Normal conditions / Longer waits / More variable waits / Correlated waits.
- Moved technical caveats to `PRESENTATION_FIGURE_NOTES.md`.
- 16:9 layout, large type, max two panels, zero baselines for bars.
- Rejected Prompt 11 multi-station map for slides; kept clean C1 backup map.

## Verification

- Conference package: **64 files unchanged** (`checks/conference_preservation.json`).
- Numerical reconciliation: **PASS** (`checks/reconciliation.json`).
- Visual inspection of each PNG: **PASS** (`checks/visual_review.json`), with automated clip/overlap/forbidden-token checks in export.
- Tests: `tests/test_presentation_figures.py` + conference exhibits.

## Not done

- No algorithm changes, no new experiments, no manuscript edits, no push.

## Stop

Four main presentation figures are clean, accurate, and slide-ready. No further research phase.
