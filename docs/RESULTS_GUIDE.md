# Results guide (Prompt 13)

Active scientific outputs live in exactly two folders:

```text
results/
├── paper_results/          # original conference-paper exhibits
└── supplementary_results/  # robustness / sensitivity / timing evidence
```

Only `.png` figures and `.md` tables are present. Captions, caveats, glossary text, and rebuild notes that used to appear as gray figure footers are collected here.

## Paper numbering crosswalk

| Repository stem | Manuscript figure |
| --- | --- |
| `Fig01_spatial_charging_repair` | Figure 1 |
| `Fig02_comparative_reliability` | Figure 3 |
| `Fig03_charging_complexity` | Figure 4 |
| `Fig04_progressive_evaluation` | Figure 5 |

The manuscript methodology workflow diagram is authored outside this repository and is not regenerated here.

## Comparative methods

Displayed comparative methods are only **CON** (original route), **MWR** (mean-wait repair), **QBR** (quantile repair), and **STaR** (proposed method). Component rows (partial charging, slack prioritization, analytical screening, progressive evaluation / early stopping) are settings of STaR, not extra benchmarks.

## Paper figures — external captions

### Fig01 — Spatial charging repair

Illustrative C1_10_3/A route 106 from the original holdout extract. Synthetic benchmark coordinates (not a street map). Customer order is fixed; only charging placement/amount changes. CON uses station 1253 after customer 2 (447.46 energy units) with observed reliability 30.63% on 10,000 paired validation scenarios; STaR uses station 1248 before customer 1 (69.08 energy units) with observed reliability 100.00% on the same scenarios. 100% observed is an empirical estimate, not a certainty guarantee. This is an outcome-selected illustration, not a claim of a typical route. The crowded multi-station R2 map from Prompt 11 remains archived evidence only and is not the paper figure.

### Fig02 — Comparative reliability

Holdout cohort: 2,321 charging-exposed routes. Panel (a) mean route reliability: CON 80.97%, MWR 95.29%, QBR 95.21%, STaR 97.31%. The dashed line marks the 95% individual route target used in search; it is not a guarantee for the group mean. Panel (b) paired STaR−benchmark reliability differences (pp) with 95% family-stratified parent bootstrap intervals: CON +16.35 [14.57, 18.12], MWR +2.02 [1.60, 2.43], QBR +2.10 [1.36, 2.91]. Attainment counts belong in Tab02.

### Fig03 — Charging complexity

Descriptive association by original station-visit counts (1 / 2 / 3+): n = 1,587 / 159 / 575. Panel (a) STaR−CON reliability gain (pp) with intervals. Panel (b) remaining STaR Wilson nonattainment rates 4/1,587, 4/159, 102/575. No causal claim that visit count alone drives difficulty.

### Fig04 — Progressive evaluation

Holdout comparison of two STaR settings: early stopping (13,024 mean incremental search draws) versus full evaluation (18,927), a 31.2% reduction with identical recorded reliability, attainment, and completion. Not a runtime-speedup claim; development timing is FigS04 / TabS06.

## Supplementary figures — external captions

### FigS01 — Robustness

Fixed saved plans under four synthetic waiting settings: normal; longer waits (scale ×1.25); more variable waits (log-scale SD ×1.25); correlated waits (Gaussian copula ρ = 0.35). STaR mean reliability 97.314%, 96.003%, 96.997%, 97.321%. QBR can lead STaR on Wilson attainment under longer/more-variable waits; both metrics are shown.

### FigS02 — Target sensitivity

Targets 90 / 95 / 99% with the matching one-sided Wilson criterion. Plot focuses on QBR and STaR (plans change with the target). CON and MWR remain in TabS02 with fixed plans. Higher targets need not raise attainment counts.

### FigS03 — Search budget

Three discrete archived STaR settings: 24 candidates (5,381 draws / 95.818%); 64 candidates default (13,024 / 97.314%); 128 candidates with 8,192 simulation limit (8,024 / 97.669%). The third setting changes both caps; no fitted trendline; not promoted as a new default.

### FigS04 — Simulation work and runtime

Development timing panel (570 routes × 3 repeats). Early stopping vs full evaluation: mean simulations ≈ 13,275 vs 18,515; median search time 18.50 vs 17.37 ms. About 28.3% fewer simulations with identical plans/scores; no runtime speedup claim. Paired mean route-median elapsed effect ≈ +1.397 ms [1.261, 1.530]. Distinct from the holdout 31.2% draw reduction in Fig04.

## Table notes (short)

- **Tab01–03**: Prompt 09 configuration, method comparison, and component ablation. Attainment uses one-sided 95% Wilson bounds; full return is unconditional completion.
- **TabS01–04**: Curated Prompt 10/11 robustness, target, budget, and sample diagnostics.
- **TabS05**: Product-bound screening diagnostic (same STaR method): identical plans/reliability at 0.95/c64; ≈5.57 fewer draws (0.043%); no reliable elapsed-time benefit. Not a new benchmark.
- **TabS06**: Development serial timing summary for early stopping vs full evaluation.

## Builder inputs and archives

| Location | Role |
| --- | --- |
| `reproducibility/evidence/conference_inputs/` | Prompt 09 numerical snapshot (replaces `results/conference/data/inputs/`) |
| `reproducibility/evidence/prompt10_tables/` | Prompt 10 CSV evidence + `curated_prompt11/` |
| `reproducibility/evidence/prior_paper_png/` | Exact pre-cleanup paper PNGs |
| `reproducibility/evidence/conference_docs/` | Legacy captions / claims / archival text |
| `docs/ARCHIVAL_EVIDENCE.md` | FSPC / SLS / Phase 6 disclosures |

Remote tags (verified): `star-research-archive-v1`, `star-phase3-freeze-v1`, `star-prompt10-evidence-v1`.

Pinned revisions: pre-Prompt-10 publication `3d2062f0…`; Prompt 10 evidence `b7705f11…`; Prompt 12 layout `6e958269…`.

## Rebuild

```powershell
$env:OPENBLAS_NUM_THREADS='1'; $env:OMP_NUM_THREADS='1'; $env:MKL_NUM_THREADS='1'
python -m pip install -e .
python -B scripts/build_final_results.py --check-inventory
python -B -m pytest tests/test_final_results.py tests/test_conference_exhibits.py tests/test_supplementary_exhibits.py tests/test_presentation_figures.py -q
```

Scratch/audit files write under `reproducibility/_p13_scratch/` only. Ordinary rebuilds do not recreate obsolete `results/conference`, `results/prompt10`, `results/supplementary`, or `results/presentation_figures` folders.

Historical multi-format packages remain recoverable from the tags above (see `docs/ARCHIVE_AND_REPRODUCTION.md`).
