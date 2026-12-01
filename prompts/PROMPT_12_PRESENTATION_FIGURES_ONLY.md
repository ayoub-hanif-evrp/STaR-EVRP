# PROMPT 12 — Clean conference presentation figures only

## 1. Objective

Create a small set of exceptionally clear, visually clean, presentation-ready figures for the STaR-EVRP conference presentation, using the already verified experimental results. This is a visualization task, not a new research phase, experiment campaign, or methodology extension.

The audience must immediately understand the research problem, what STaR changes, and how it compares with the three benchmark methods. Prioritize communication over technical density.

## 2. Non-negotiable scope

- Preserve the original STaR algorithm, scientific conclusions, dataset, frozen configurations, and existing conference package byte-for-byte.
- Do not modify the manuscript, optimize routes again, regenerate Monte Carlo scenarios, tune parameters, introduce new methods, or start another research campaign.
- Use only existing verified results, archived plans, and benchmark coordinates. Figure reconstruction and numerical reconciliation are allowed.
- The only method identities permitted in visible presentation figures are **CON**, **MWR**, **QBR**, and **STaR**. These are the original route, mean-wait repair, quantile repair, and proposed method, respectively.
- Do not display STaR-MIN, STaR-PROD, STaR-NPP, FSPC, SLS, AS1, FT-SAA, or other internal/archive method identifiers. Preserve all historical evidence; this restriction concerns the presentation visuals only.
- A comparison of two evaluation settings of STaR is allowed in P4, provided they are clearly described as settings of the same method, not additional benchmarks.
- Never invent numerical results, routes, station locations, confidence intervals, or visual evidence. Do not selectively alter values to improve the appearance of a figure.

## 3. Source evidence and preflight

Inspect the current repository, including:

- `results/conference/data/inputs/method_summary.csv`
- `results/conference/data/inputs/paired_effects_holdout.csv`
- `results/conference/data/inputs/fig01_*.csv` and `fig01_route.json`
- `results/prompt10/tables/e2_summary.csv`, `e3_summary.csv`, `e4_summary.csv`, `e5_summary.csv`, `sample_summary.csv`, and `paired_effects.csv`
- `results/supplementary/tables/` and `results/supplementary/map_data/`
- `docs/PROMPT10_FINAL_REPORT.md` and `docs/PROMPT11_FINAL_REPORT.md`

Use the actual existing paths and schemas; if a path has moved, resolve it from the archive or current manifests. Record source hashes, the current Git revision, and a preservation check for the original conference files before building anything.

Use the 2,321 originally charging-exposed holdout routes for holdout comparisons. Keep the 570-route development timing/sample-size cohort separate. Do not combine results from distinct experimental populations or misrepresent old versus new runtime measurements.

## 4. Communication and visual design rules

- Design for a projected 16:9 conference slide. Use large, readable typography, concise titles, generous white space, clear axes, and a single legend per figure where necessary.
- Use a consistent visual system based on the original paper: gray CON, blue MWR, purple QBR, teal STaR. Distinguish methods with labels or marker shapes as well as color.
- Expand the benchmark abbreviations in figure notes or a short shared legend where space permits. Avoid adding any other unexplained acronyms.
- Replace technical stress labels with plain English: `scale125` → **Longer waits**; `sigma125` → **More variable waits**; `copula035` → **Correlated waits**. Use **Normal conditions** or **Nominal** for the original law. Retain the exact statistical definitions in the notes, not on the figure surface.
- Explain Wilson-based attainment in plain language as **Routes meeting the reliability target (confidence-adjusted)**; document the one-sided 95% Wilson lower bound in the notes. Distinguish mean reliability from individual-route attainment.
- No long titles, long footnotes, unnecessary decimals, dense legends, duplicate headings, colliding labels, overlapping panels, or clipped text.
- Use zero baselines for bar charts. For small changes on a focused scale, prefer dot or line plots with explicit axes. Do not exaggerate small effects or imply trends between discrete budget profiles.
- Move technical caveats and source references into `PRESENTATION_FIGURE_NOTES.md`; retain essential interpretation on the figure itself.
- Do not place a large amount of numerical text on every plotted point. Prefer a few key labels, clear direct labeling, or a compact companion table in the notes.
- Maximum two panels per main figure. Use fewer when one panel communicates the finding better.

## 5. Required main figures

Produce exactly four main presentation figures. An optional route map is a separate backup visual, not a fifth main result figure.

### P1 — Main comparison

**Message:** STaR achieves the highest mean route reliability among the four compared methods under nominal conditions.

Show CON, MWR, QBR, STaR in that order. Use a simple bar chart or clean dot plot with large value labels. Verified nominal mean reliability anchors: 80.97%, 95.29%, 95.21%, 97.31%, respectively. The corresponding conservative attainment counts are 1,686, 2,052, 2,183, and 2,211 out of 2,321 routes. Include attainment as a second panel only if clear. Do not equate the average reliability with the percentage of routes attaining the target. If displaying a 95% reference, explain that it is an individual-route target, not a group-mean guarantee.

Suggested title: **STaR achieves the highest route reliability**.

### P2 — Robustness

**Message:** STaR retains the highest mean reliability under the tested synthetic waiting-time conditions.

Show only CON, MWR, QBR, STaR under four conditions: normal conditions, longer waits, more variable waits, correlated waits. Use either a clean grouped bar chart or dot plot. Optionally add a second panel for confidence-adjusted attainment counts, if readable.

Do not use `log sigma`, `copula`, `rho`, or internal stress identifiers on the figure. In the notes, preserve exact definitions: wait scale multiplied by 1.25; lognormal log-scale standard deviation multiplied by 1.25; Gaussian copula correlation parameter 0.35. These are fixed-plan synthetic stress evaluations, not real-world queue validation.

Important: QBR attains the target on slightly more routes than STaR under longer waits (2,120 vs 2,112) and more variable waits (2,159 vs 2,150). Do not claim STaR dominates on every metric. Include this trade-off in the notes and, if plotting attainment, make it visible without crowded annotations.

Suggested title: **STaR maintains high reliability when waiting conditions change**.

### P3 — Sensitivity and search effort

**Message:** STaR's reliability is stable across decision targets, and different search limits offer different quality/work trade-offs.

Panel A: reliability targets 90%, 95%, and 99%. Plot STaR and QBR, optionally MWR if clear. CON and MWR use fixed plans across targets; omission from this focused panel must be explained in notes. Use plain axis labels and a focused line/dot plot. Do not confuse a search target with an observed reliability or attainment percentage.

Panel B: show STaR's observed mean reliability versus actual mean search simulations for three discrete settings. Use informative plain labels such as **24 candidate limit**, **64 candidate limit (default)**, and **8,192 simulation limit / 128 candidates**. Do not call the last setting simply a larger budget: it has a higher candidate cap and lower simulation cap. The archived settings c24, c64, and s8192 correspond to approximately 95.818% / 5,381 draws; 97.314% / 13,024 draws; and 97.669% / 8,024 draws. Keep points separate; do not fit a trendline or imply a causal effect of a single limit. The alternate seed and development sample-size results can remain in the notes, not on the figure.

Suggested title: **Reliability and search-effort sensitivity**.

### P4 — Computational trade-off

**Message:** Progressive evaluation reduces simulation work, but does not reduce observed elapsed time on this implementation and hardware.

Use the controlled serial development timing experiment (570 routes, three repeats). Compare two evaluation settings of STaR, not two different methods:

- **STaR — Early stopping of candidate evaluation** (default progressive evaluation)
- **STaR — Full candidate evaluation** (no progressive evaluation)

Shorten the labels to **Early stopping** and **Full evaluation** if the shared title clearly identifies both as STaR settings. Do not display NPP or other internal identifiers. Make clear that early stopping concerns candidate simulation, not premature termination of route execution.

Use two simple bar or dot panels: mean search simulations and median search time. The recorded anchors are approximately 13,275 vs 18,515 simulations and 18.50 vs 17.37 ms, respectively. Both settings returned identical plans and scores in the controlled comparison. The paired mean of route-level median time differences is +1.397 ms [1.261, 1.530]; do not confuse it with the difference of the pooled medians. Document aggregation and cohort in the notes. Do not claim a runtime speedup.

Suggested title: **Fewer simulations, but no runtime speedup**.

## 6. Optional route map — quality gate, not a requirement to force a complex map

The previous multi-station map is unacceptable because of overlapping headings, cropped captions, crowded labels and intrusive insets. Do not reuse that layout.

Preferred approach: reconstruct a clean side-by-side CON versus STaR route illustration from the original paper's saved C1_10_3/A route 106 (or reuse the original verified figure if it already meets the visual standard). The observed validation reliability is 30.63% versus 100.00%; the latter is an observed estimate, not a guarantee. Use the saved route geometry and charging quantities, not invented coordinates.

- Use two aligned panels with identical axis limits and equal spatial aspect ratio.
- Show depot, customer positions, charging station positions and route direction. Use a small shared legend.
- Use only essential charging annotations: station ID and energy charged. Place them away from paths and headings; use short leaders if needed.
- Avoid dense customer numbering, excessive background stations, long in-panel subtitles, overlapping text and intrusive zoom insets.
- Label synthetic benchmark coordinates accurately; do not imply these are real street maps.
- Identify the example as illustrative and outcome-selected when using the original paper example. Preserve customer order and verify all plotted edges and charge values against the saved plan.
- A second complex example is optional only if it is independently readable and useful. If used, accurately report the chosen R2_10_2/A route 1 results (9.64% vs 31.53%, neither meets the target). Do not present this as successful attainment or invent a topology change when the station IDs remain unchanged.
- If the map does not pass visual inspection at actual slide size, omit it from the presentation package or keep it strictly as a clearly marked backup. Do not force a bad map into the main results.

## 7. Implementation and outputs

Create only the minimal visualization infrastructure needed. Suggested paths:

- `scripts/build_presentation_figures.py`
- `src/star_evrp/presentation_figures.py`
- `tests/test_presentation_figures.py`
- `results/presentation_figures/`
- `docs/PROMPT12_FINAL_REPORT.md`

Main output stems:

- `P1_main_comparison`
- `P2_robustness`
- `P3_sensitivity`
- `P4_computation`

Export each as PNG (high-resolution, suitable for projection, preferably 1920 px wide or larger), vector PDF, SVG, and JSON metadata containing source paths, hashes, cohort, metrics, and figure settings. Export the optional accepted map as `backup_route_map` with the same formats. Use a white background, embedded/vector text where practical, and ensure all formats remain readable.

Include `README.md` with the rebuild command and `PRESENTATION_FIGURE_NOTES.md` with a short plain-language takeaway, technical definitions, exact values, population, limitations, and sources for each figure. Do not introduce another large result tree or duplicate raw experimental data.

## 8. Required verification — actual rendered figures, not self-certified claims

1. Numerically reconcile every plotted value against verified sources, including method identity, target, condition, denominator, cohort and runtime aggregation.
2. Check original conference files and frozen source/configuration hashes before and after; none may change.
3. Verify exactly four main figures, permitted method identities only, and no visible internal variant names or unexplained technical jargon.
4. Render all PNGs and vector PDFs at slide size and inspect each image individually, not merely a low-resolution contact sheet. Inspect the full canvas including all margins, axis labels, legends, titles, values and optional map annotations.
5. Use rendered text extents/bounding-box checks to detect clipping and unintended text overlap; fix all defects and repeat inspection. A test pass or a claimed visual pass is not sufficient if the exported image visibly fails.
6. Check contrast, consistent colors, readable text and placement in a 16:9 slide. Review at normal projection size, not only enlarged on a desktop.
7. Run the existing conference regression tests and the new focused visualization tests. No experimental reruns are required.
8. Record build commands, test outputs, visual inspection results, source hashes, and any unresolved issues. Do not claim independent review or verification that was not actually performed.

## 9. Final report and stop condition

Write `docs/PROMPT12_FINAL_REPORT.md` with:

- Main figures produced and source tables used.
- Key findings each figure communicates and the corresponding numerical reconciliation.
- How technical terms, labels, legends, and layout were simplified.
- Optional map status: accepted as backup, reused, or omitted, and why.
- Actual visual inspection and test results, preservation checks, and any blockers.
- Confirmation that only CON, MWR, QBR and STaR are used as method identities in visible figures, that no new optimization/simulation campaign was run, and that the manuscript and original conference package remain unchanged.

Stop when the four main figures are clean, scientifically accurate and presentation-ready. Do not expand the project, modify the algorithm, rerun the benchmark, or begin another research phase. Do not publish or push changes without authorization.
