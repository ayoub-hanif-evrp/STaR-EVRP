# PROMPT 13 — Final results organization and figure cleanup

## 1. Objective and hard scope

Finalize the existing STaR-EVRP repository for the conference paper and presentation. This is a **file organization, figure rendering, and verification task only**. The user wants exactly two visible result folders: the original paper results and the new supplementary results. Figures must be PNG and tables must be Markdown. Do not create another research phase, optimizer variant, experiment matrix, presentation-results folder, or redundant package.

Do not edit the manuscript. Do not change the optimizer, route physics, station model, dataset, frozen configurations, seeds, validation outcomes, statistical estimands, or numerical conclusions. Do not rerun optimization or Monte Carlo simulations. Rebuild figures and format existing tables only. Running existing unit tests, deterministic data checks, and figure-rendering commands is allowed. Preserve original STaR as the published method.

The only comparative methods are CON (original route), MWR (mean-wait repair), QBR (quantile repair), and STaR (proposed method). Internal component comparisons are allowed only as clearly identified settings of STaR, not additional benchmark methods. Preserve negative and inconclusive findings in the scientific record. No manuscript claims or publication decisions are to be changed here.

## 2. Starting repository and preflight

The repository inspected for this instruction was `ayoub-hanif-evrp/STaR-EVRP`, main at `6e95826924772c6664fbf902c6a954518710e3c4`. At that revision, the tracked results tree contained:

| Current path | Tracked files |
| --- | ---: |
| `results/conference/` | 64 |
| `results/prompt10/` | 563 |
| `results/supplementary/` | 44 |
| `results/presentation_figures/` | 26 |
| `results/_p12_scratch/` | 1 |

Inspect actual HEAD before modifying anything. Read the main paper exhibit captions, table notes, Prompt 10/11/12 reports, all relevant source tables, existing renderers, and all actual PNGs. Use Prompt 09 as the source of the original paper results, Prompt 10 as the source of the additional numerical evidence, and Prompt 12 as a useful visual style starting point, not as an additional results package. Record starting commit, clean/dirty state, and checksums of the protected numerical inputs and existing paper exhibits. Do not reset or overwrite unrelated work.

## 3. Required final directory structure

The active `results/` directory must have exactly these two direct children and no other files or folders:

```text
results/
├── paper_results/
│   ├── Fig01_spatial_charging_repair.png
│   ├── Fig02_comparative_reliability.png
│   ├── Fig03_charging_complexity.png
│   ├── Fig04_progressive_evaluation.png
│   ├── Tab01_experimental_configuration.md
│   ├── Tab02_method_comparison.md
│   └── Tab03_component_ablation.md
└── supplementary_results/
    ├── FigS01_robustness.png
    ├── FigS02_target_sensitivity.png
    ├── FigS03_search_budget.png
    ├── FigS04_simulation_work_and_runtime.png
    ├── TabS01_robustness_summary.md
    ├── TabS02_target_sensitivity.md
    ├── TabS03_budget_sensitivity.md
    ├── TabS04_sample_sensitivity.md
    ├── TabS05_product_screening_negative.md
    └── TabS06_runtime_summary.md
```

The above is the target inventory: four original paper figures, three original paper tables, four supplementary figures and six supplementary tables. Use flat folders, not nested `figures/`, `tables/`, `data/`, or `checks/` folders. Do not add PDF, SVG, CSV, TEX, JSON, ZIP, raw checkpoints, manifests, contact sheets, README files, logs, captions files, or miscellaneous assets to these two result folders. Only `.png` scientific figures and `.md` actual tables are allowed. Do not put screenshots of tables in place of Markdown tables.

The manuscript's separately authored workflow diagram is not in the original repository-generated exhibit set. Do not invent or regenerate it. The repository figure stems correspond to the manuscript's Figures 1, 3, 4, and 5 respectively; document this numbering crosswalk in `docs/RESULTS_GUIDE.md` rather than changing the manuscript.

### Safe migration and reproducibility (mandatory)

- Preserve the full historical evidence, previous renderers, exact original figures, source tables, manifests, and raw plan checkpoints before removing obsolete paths. Historical commits/tags are not disposable. Record the exact source revisions and SHA-256s. In particular, the pre-Prompt-10 publication revision is `3d2062f0b013d667a2a48f9c1a193360c537da5d`, Prompt 10 evidence revision is `b7705f1175316ad5b6b2dca41da73c729f19f7cd`, and the Prompt 12 starting layout is `6e95826924772c6664fbf902c6a954518710e3c4` (verify against current refs).
- Verify the existing `star-research-archive-v1`, `star-phase3-freeze-v1`, and `star-prompt10-evidence-v1` references and whether they actually exist on the remote. A local-only tag is not a verified remote backup. Do not assume a tag is published. Do not rewrite history, force-push, or delete historical tags. Do not push or publish without authorization.
- The compact presentation-facing results must not be the only copy of the scientific evidence. Recover historical inputs by exact commit/tag or use one documented evidence location outside `results/` (e.g. `reproducibility/evidence/`) for required builder inputs. Prefer a verified durable archive to duplicating all raw checkpoints in the active checkout. If archive protection is insufficient, move—not destroy—the at-risk evidence to that external results-independent location, verify byte-for-byte integrity, and document the blocker. Do not claim actual storage reduction if files were merely moved. Never sacrifice recoverability to meet a cosmetic folder requirement.
- Make builders and tests work with the final layout; do not break historical workflows silently. Keep historical rebuild commands available against archived worktrees; current commands should build the curated PNG/Markdown outputs only. Reuse existing code where possible; no parallel collection of new experimental frameworks. Use temporary directories outside `results/` for intermediate files, visual checks, test output, and non-PNG exports if needed internally. Ensure ordinary rebuilds cannot repopulate obsolete result folders.
- Update root `README.md`, `docs/ARCHIVE_AND_REPRODUCTION.md`, and affected live links/instructions to the two new folders. Store detailed captions, glossary, scientific caveats, provenance, archive disclosure, and rebuild instructions in `docs/RESULTS_GUIDE.md` or existing documentation outside `results/`. Keep historical documents accessible. Never remove prior research disclosures from the scientific record.

## 4. Non-negotiable figure style — remove the gray explanatory text

The user specifically rejects the many gray subtitles, footnotes, captions and explanatory sentences embedded in the figures ("sous-titres en gris"). The two examples reviewed were the Prompt 12 `backup_route_map` and `P1_main_comparison`. The map footer overlaps the x-axis labels; the main comparison has two gray explanatory blocks under the panels plus a method glossary footer. These must not be repeated.

**Every exported figure must contain only the visual information necessary to read it:**

- One short, meaningful main title when needed; compact panel titles `(a)` and `(b)` if applicable.
- Axis names, units, tick values, method names, short legends, and essential data labels/annotations only.
- No subtitles under the figure title, gray explanatory text, figure-level footnotes, cohort sentences, method glossary paragraphs, source paths, benchmark IDs in long captions, interpretation paragraphs, takeaways repeated below axes, or metadata embedded at the bottom of the PNG.
- Move those explanations, definitions, precise conditions, uncertainty caveats, sample sizes, and source citations into `docs/RESULTS_GUIDE.md` or the appropriate Markdown table notes. Do not delete the information from the research record. Essential qualifiers must remain in the short visible label if omitting them would make the plot misleading (e.g. `Observed reliability` rather than `Guaranteed reliability`, `Median search time` rather than `Speed`).
- No `fig.text` caption/footer blocks in the exported PNGs. Use actual layout slots for legends, titles and axes. Use dark, high-contrast labels, a white background, subtle gridlines and restrained decoration. Gray is allowed as the CON data color and for subtle gridlines, not for paragraphs of explanatory text.
- Keep the same color encoding everywhere: CON slate gray, MWR blue, QBR purple, STaR teal/green, charging station orange, depot dark diamond, customers blue dots. Use different symbols/linestyles where appropriate for grayscale legibility. Do not use unexplained internal method codes on the visible figures.
- Prefer one or two panels per figure. Do not cram several charts into a single graphic. Shorten titles rather than shrinking fonts. Use consistent typography and enough whitespace between axes. Use direct value labels selectively; avoid duplicate labels and labels on every overlapping point. Use a single compact legend outside the plotting data, or direct labels.
- All bar plots start at zero. For small differences, use a clearly labeled dot/line plot with a focused axis instead of truncated bars. Make percentages versus percentage-point differences explicit. Keep the observed reliability and route attainment metrics distinct.
- Render clean high-resolution PNGs, white background, at least 2400 px wide (prefer 300 dpi or more at intended print size); aim for a wide slide-friendly layout where appropriate without compromising paper readability. Do not stretch the map aspect ratio. Do not export any extra formats into the two results folders. Validate actual pixel dimensions and content.

## 5. Original paper results — preserve scientific content

Use `results/conference/data/inputs/` and the original Markdown/CSV tables from the pinned publication package, not digitized values or manually transcribed screenshots. Preserve the original four figure concepts and the original three table contents. You may change graphic layout, labels and rendering only; do not substitute a different scientific comparison for a published figure. Archive exact prior PNGs first.

### Fig01 — Spatial charging repair (high priority)

Use the original successful C1 holdout illustration: `C1_10_3/A`, route 106, customers in the same order, CON station 1253 after customer 2 and STaR station 1248 before customer 1. Exact observed reliability is 30.63% and 100.00% on 10,000 paired validation scenarios. Charged energy is 447.46 and 69.08 native units. Use the original `fig01_*` geometry and ordered saved stops, not a schematic, fabricated coordinates, or a street map.

- Two equally sized panels, aligned axes, identical coordinate limits, equal physical aspect, no zoom inset, no complex 56-customer route. Plot the depot, the two customers numbered 1 and 2, and the selected charging station in each panel. Add only faint background benchmark points if they improve context; remove them if they obscure the route. Preserve correct direction arrows in travel order. Use a dashed CON path and a solid STaR path.
- Short panel headings: `(a) CON — Observed reliability: 30.6%` and `(b) STaR — Observed reliability: 100.0%`. Use at most two short lines if necessary. Keep station callouts concise: `Station 1253` / `447.5 energy units`, `Station 1248` / `69.1 energy units`. Put callouts in free space with short leaders, without covering the routes or customer labels.
- Put one compact shared legend in its own reserved band. Remove the gray sentence from the bottom entirely. Keep x/y labels and ticks clear; no text is allowed to overlap the x-axis labels or legend. A single common x label is acceptable. Ensure callouts remain inside the canvas.
- External caption must say synthetic benchmark coordinates, illustrative outcome-selected case, common customer order, and 100% observed on 10,000 scenarios is not a certainty guarantee. No claim that this is a typical route. Keep the original successful illustration; archive the crowded R2 multi-station map rather than forcing it into the final results. Its data and negative outcome remain in the archived evidence.

### Fig02 — Comparative reliability

Preserve the original paper's two panels: (a) mean reliability for CON 80.97%, MWR 95.29%, QBR 95.21%, STaR 97.31%; (b) paired STaR-minus-benchmark gains with 95% cluster-bootstrap intervals: CON +16.35 [14.57, 18.12], MWR +2.02 [1.60, 2.43], QBR +2.10 [1.36, 2.91] percentage points. Read exact values from sources. The optional presentation P1 used attained counts instead of the interval panel; do not silently replace the original paper's figure with that alternative. Attained counts are in Tab02, and a separate duplicate presentation file is not needed in the final inventory. Use the clean visual language of P1, with no gray footer/glossary. If the 95% target reference line is retained, label it succinctly as the route target and explain in external notes that it is not a group-mean guarantee. Keep paired intervals visibly legible.

### Fig03 — Charging complexity

Keep original groups of one, two, and three or more original station visits (1,587, 159, 575 routes). Show reliability gain relative to CON with intervals and remaining target nonattainment rates (4/1,587, 4/159, 102/575). Preserve denominators and distinguish gain in percentage points from rates in percent. Use short panel titles and uncluttered labels. No long causal interpretation on the image; keep descriptive-association caveat in external notes.

### Fig04 — Progressive evaluation

Keep the original holdout comparison of 13,024 versus 18,927 mean search simulations and the 31.2% reduction with identical recorded outcomes. Visible labels should be `STaR — early stopping` and `STaR — full evaluation` (two settings of the same algorithm, not new benchmarks). Use a simple two-bar chart. Keep the exact scope and absence of a runtime speedup claim in external notes. Do not confuse these holdout values with the new development timing study.

### Tab01–03

Copy or reformat the three original Markdown tables, retaining every original scientific row, number, unit, method, and necessary explanation. Preserve the ablation analysis as component removals, not additional benchmarks; use plain component names instead of codes. If notation is clarified, do not change its meaning. Keep all relevant original table notes, including confidence-bound attainment, unconditional completion, and search-draw definitions. Verify values against archived CSVs, not rounded PNG labels.

## 6. Supplementary results — only genuinely new evidence

Use the verified Prompt 10 tables and Prompt 11/12 rendering concepts. Do not repeat the nominal main comparison as a new result. Do not include a second copy of the original map or an extra experimental map just for appearance. The four figures below present the additional evidence useful for a conference slide or discussion; the six tables retain the complete curated numerical evidence. No new optimizer or simulator calls are needed.

### FigS01 — Robustness

Compare CON, MWR, QBR, STaR only. Use four simple condition labels: `Normal conditions`, `Longer waits`, `More variable waits`, `Correlated waits`. Show mean route reliability and routes meeting the reliability target as two uncluttered panels, or use a compact dot plot for mean reliability and a zero-based bar chart for counts. Keep both metrics accurate and visible, including the QBR attainment advantage in two stresses; do not assert STaR wins every metric. Keep exact stress definitions (scale ×1.25, log-scale standard deviation ×1.25, Gaussian copula correlation 0.35), fixed-plan validation, and nominal versus stress tape distinction in the Markdown table or guide only. Do not put `log sigma`, `copula`, `rho`, `scale125`, or other internal codes on the graphic. Read actual source values; STaR mean reliability 97.314%, 96.003%, 96.997%, 97.321% in these four conditions.

### FigS02 — Target sensitivity

Use actual targets 90%, 95%, 99%. Focus on STaR and QBR where reoptimization changes the plans; keep CON and MWR in the corresponding table with a note that their plans remain fixed. Show mean reliability and target attainment in separate panels if readable, otherwise use the main reliability plot and preserve attainment in the table. Use short legends in reserved space; avoid labels that overlap the QBR and STaR series. Do not imply a higher required threshold should increase attainment count. Explain in the guide that the target changes and counts use the corresponding one-sided confidence criterion.

### FigS03 — Search budget

Show the three discrete configurations for original STaR: `24 candidates`, `64 candidates (default)`, `128 candidates / 8,192 simulations`. Use mean actual search simulations on x and mean reliability (%) on y, or a clean paired-panel layout. Use no fitted trendline and no misleading display-only offsets. Do not call the third configuration simply a larger budget: both candidate and simulation limits differ. Preserve alternate-seed and sample-size diagnostics in tables rather than cluttering the graphic. Reference values: 5,381 / 95.818%, 13,024 / 97.314%, 8,024 / 97.669%. Exact source values take precedence over rounded text. Report the promising setting without promoting it to the default or claiming an isolated causal budget effect. Put completion and attainment details in the table.

### FigS04 — Simulation work and runtime

Use the controlled serial development timing panel (570 routes, three repeats), not the holdout timing numbers. Compare two settings of STaR, `Early stopping` versus `Full evaluation`, with one compact heading per panel: `Search simulations` and `Median search time (ms)`. Use zero-based bars and clear numeric labels. Mean simulations approximately 13,275 vs 18,515; median time 18.50 vs 17.37 ms. No speedup claim. Keep 28.3% simulation savings, identical plans/scores, and paired mean route-median elapsed effect +1.397 ms [1.261, 1.530] in the external guide or table (the difference of pooled medians is a different statistic). Do not conflate the development study with the original 31.2% holdout savings. No long panel titles or gray footers.

### TabS01–06

Convert the verified Prompt 11 `TabS01_...csv` through `TabS06_...csv` into real, readable Markdown tables. Preserve exact source values and meaningful precision; do not truncate or round in a way that changes conclusions. Use plain language column headers and human-readable condition names, but retain exact settings in notes. Preserve sample populations, work limits, seed information where relevant, paired uncertainty, timing provenance and negative findings. The product-bound result must remain in TabS05 as a **screening-component diagnostic** (same STaR method, no new benchmark): identical plans and reliability at 0.95/c64, only 5.57 fewer draws (0.043%), no reliable elapsed-time benefit. It does not need a dedicated figure. Preserve all original raw records and other archived comparisons outside the visible result folders.

## 7. Verification — no false visual PASS

Do not accept a figure just because a renderer completed or an earlier report says PASS. The existing P12 map footer overlap and P11 title clipping are concrete examples of why automatic checks alone are insufficient.

1. Compare each table cell and plotted series to the pinned authoritative numerical source; record exact source path/revision. Confirm counts, rates, labels, uncertainty intervals, direction of comparisons, and cohort identity. Verify map geometry against the saved route and station coordinates; do not simulate again.
2. Check PNG dimensions, valid image content, clipping, all title/label/legend bounding boxes, and intersections of unrelated text. Use renderer bounds before export where available. Reserve enough margins explicitly. If checking with temporary SVG/PDF internally, keep them outside `results/` and never deliver them as results.
3. Open **each actual final PNG individually**, not only a contact sheet. Inspect it at intended slide size and paper print size. Check edges and bottom, station callouts, title separation, legends, axis labels, contrast, and all overlapping value labels. A contact sheet may be used as a secondary review in a temporary location. Fix and re-render until visually clear. If actual visual inspection is unavailable, record `NOT VERIFIED` and do not claim PASS.
4. Confirm no explanatory gray footer/subtitle, glossary sentence, source/path, or long caption is embedded in any PNG. Ensure essential scientific qualifiers remain in concise visible wording or paired external captions. Use only allowed comparative methods and simple component setting names. Avoid false claims of universal robustness or performance.
5. Run the existing regression suite and relevant rendering/data tests. Adapt path references only where necessary. Check that original algorithm source/config/data checksums are unchanged and historical results can be restored. Confirm numerical parity against the original 64-file conference package and Prompt 10 evidence, distinguishing intentional rendering/file-path changes from numerical changes. No new experimental runs.
6. Assert `results/` has exactly `paper_results/` and `supplementary_results/`; verify the complete inventory, all files regular and nonempty, PNGs valid, and Markdown files contain actual tables. No old results folders or temporary files in `results/`. Check root README links and documented rebuild procedure. Run rebuild in scratch, compare numerical inputs and visual outputs; explain any metadata-only nondeterminism.

## 8. Deliverables outside the results folders

- `docs/RESULTS_GUIDE.md`: concise catalog of the two folders; exact paper figure numbering crosswalk; full external figure captions and definitions; original table notes; source traceability; cohort and uncertainty details; exact stress settings; important limitations and negative results; reproducible commands. Preserve existing archival evidence disclosures and links. This is where the removed gray text belongs, not on the images.
- `docs/PROMPT13_FINAL_REPORT.md`: brief before/after file inventory, preservation and archive status, intentional changes, exact tests run/results, numerical verification, per-figure actual visual verdict and fixes, blockers, and explicit statement that no optimization/Monte Carlo reruns or manuscript edits occurred. Report storage reduction only if real. List any remaining license/release issue as pending; do not invent authorization or metadata.
- Root README updated to point clearly to the two final results folders and the guide. Keep archive recovery and source evidence available. No new standalone presentation package. No duplicate exports.

## 9. Stop condition

Stop when the two result folders contain only the specified PNG figures and Markdown tables, the actual images are clean and readable, the numerical evidence is preserved, the archive is safe, and the regression checks pass (or any real blocker is accurately reported). Do not introduce another phase, new research, optimization changes, new figures beyond the inventory, or extra output formats. The user wants a simple final results repository, not additional experimental infrastructure.
