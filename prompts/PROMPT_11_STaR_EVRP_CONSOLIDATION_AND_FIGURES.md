# PROMPT 11 — STaR-EVRP: repository consolidation, publication-quality figures and final verification

## 0. Mission and strict scope

Act as a senior research software engineer, operations research scientist and scientific visualization specialist in the existing repository:
https://github.com/ayoub-hanif-evrp/STaR-EVRP

Execute the work, not just a proposal. The objective is to **finish and simplify the existing conference research project**, improve its repository, and turn the already completed Prompt 10 experiments into clear, useful evidence. Do not create another research campaign.

- Keep original STaR (minimum marginal screening) as the published/default method. Keep the displayed conference comparison CON, MWR, QBR and STaR.
- Preserve the original algorithm, dataset, configurations, historical experimental evidence and existing conference results. Do not change the manuscript (Word, LaTeX or PDF).
- No new large-scale experiments, optimization sweeps, model changes or attempt to improve scores. No battery reserve, nonlinear charging, endogenous queueing, new methods or tuning. Those are deferred to a separate future project.
- Allowed execution: existing tests, deterministic rebuilds, archive checks, selected-plan deterministic trace/geometry checks, and numerical reconciliation of existing records. Recompute summary statistics or bootstrap intervals from saved observations if needed; do not regenerate optimization or Monte Carlo outcomes merely to create figures. If essential evidence is missing or a genuine correctness defect is found, report the exact blocker and proposed smallest fix; do not start a broad rerun or silently correct historical results.
- Retain all historical comparisons and disclosures in the archive. Do not add FSPC, SLS, AS1 or FT-SAA to the new conference-facing displays. Do not erase or misrepresent their existence or the registered confirmatory analysis.
- Keep this task small: reuse existing modules, scripts, tests and publication conventions wherever possible. A compact evidence package is the goal, not a new framework.

## 1. Establish the baseline and protect the research record

1. Inspect the actual checkout: branch, HEAD, `git status`, tracked files, tags, local worktrees, package dependencies and repository size. Preserve user changes. Use a dedicated working branch such as `research/prompt11-consolidation` without rewriting history. No force-push, remote deletion, or automatic push/publication.
2. Read the following before editing:
   - `README.md`, `docs/ARCHIVE_AND_REPRODUCTION.md`, `docs/PROMPT09_FINAL_REPORT.md`, `docs/PROMPT10_EXPERIMENT_PROTOCOL.md`, `docs/PROMPT10_FINAL_REPORT.md`, `docs/SAFE_SCREENING_MATHEMATICS.md`;
   - `results/conference/EXHIBIT_INDEX.csv`, `FIGURE_CAPTIONS.md`, `TABLE_NOTES.md`, `CLAIMS_AND_LIMITATIONS.md`, `ARCHIVAL_EVIDENCE.md`, `data/inputs/`;
   - `results/prompt10/PROMPT10_HANDOFF.md`, `manifest.json`, `checksums.sha256`, `checks/independent_verification.json`, `tables/`, and any raw bundles needed for audit or maps;
   - `src/star_evrp/conference_figures.py`, `conference_physics.py`, `conference_exhibits.py`, `prompt10_figures.py`, `prompt10_analysis.py`, `prompt10_runner.py`, and current tests. Verify exact paths if the checkout has changed.
3. Use actual Git blob hashes to compare the pre-Prompt-10 commit `3d2062f0b013d667a2a48f9c1a193360c537da5d` with the Prompt 10 result commit `b7705f1175316ad5b6b2dca41da73c729f19f7cd` and the current checkout. The previous audit found 909 → 1,485 tracked files, 576 additions, 3 modified existing files, no deletions, and about 46.1 MB of new Prompt 10 result payload. These are reference observations, not targets; recalculate if HEAD differs.
4. Verify the historical archive `star-research-archive-v1` (`1ad987a328679263e5d8ba40330ffe1a11409db1`) and optimizer freeze `star-phase3-freeze-v1` (`c657aa69d55178c85b4759475933b36d1bcc2181`). Do not alter these refs. Preserve the Prompt 10 registered implementation commit `14752c2443593ebeaf4f9dc48c30c5ec9ae9c05a` and final evidence commit.
5. Hash all original `results/conference/` files, source optimizer and model modules, dataset, frozen configuration, and any manuscript present. Require exact byte-level preservation through this task (except separately identified metadata/documentation files). Keep the prior 64 conference artifact files unchanged. Do not overwrite or rebuild into that folder; use a scratch output for verification.

## 2. Consolidate the repository without losing evidence

- Create or verify a local immutable archive tag, e.g. `star-prompt10-evidence-v1`, pointing to the complete verified Prompt 10 evidence commit. Never move an existing tag; if it conflicts, report it and choose a distinct name. Verify with `git show`, `git ls-tree`, archived checksums and a detached-worktree recovery test. A local tag alone is not a verified remote backup; do not claim otherwise.
- Keep complete raw checkpoints, selected plans, all intermediate evidence, original supplementary figures, numerical tables, preregistration, test logs, source and scripts recoverable from that archive. Check actual recovery and document exact commands. Preserve the original supplementary ZIP as archived evidence; a ZIP alone is not a substitute for recoverable raw data.
- Make the active repository easy to navigate. Keep a concise supplementary package with the selected verified summary tables, redesigned figures, route-map source data, manifest, short README and links to the full archived evidence. Prefer `results/supplementary/` as the curated namespace. Keep one convenient build/verification entry point, reusing existing code.
- Do not remove active raw bundles or duplicate artifacts unless they have a verified durable remote archive or independently verified backup that the user can recover. If only local protection is available, leave the files intact, document a safe cleanup plan and mark cleanup pending approval. Do not rewrite history to shrink Git storage. Remove only verified redundant active copies once safe; distinguish checkout size from historical Git object storage.
- Keep product-screening code as an optional diagnostic if this avoids unnecessary source changes; do not promote it or delete the scientific evidence. Do not revert the current competitive optimizer just to make the diff smaller. No changes to optimization/search behavior are required by this task.
- Update navigation rather than creating additional layers of redundant reports. A single final report and a single supplementary handoff/index suffice. Keep existing historical reports unchanged or recoverable.

## 3. Finish the repository improvements originally requested

### 3.1 License and citation metadata

- Inspect ownership, repository license metadata, dataset README and any original dataset code licenses. Distinguish the authors' own source code, third-party components and data redistribution terms. Public access is not itself a license.
- Prepare a root `LICENSE` for the authors' own software using an explicitly authorized license choice. MIT is a reasonable candidate **only if the rights holder authorizes it**. If no license choice is recorded or rights are uncertain, supply a clearly labeled draft/license decision in the final report, mark this gate pending author approval, and do not purport to license third-party material or the dataset. Do not guess copyright ownership or change dataset terms.
- Add a valid root `CITATION.cff` using verified author names, title, repository URL and version/commit metadata. Manuscript authors listed in the supplied paper: Ayoub Hanif, Mohamed Tabaa, Hassna Bensag and Mohamed Youssfi. Verify authorship and distinguish software citation from paper citation if necessary. Do not invent DOI, ORCID, venue, publication date or acceptance. Validate CFF syntax/schema with available tooling and document how to cite the software and dataset separately.

### 3.2 README, environment and release

- Update root `README.md` with the research problem, four main methods, original benchmark and frozen configuration, direct links to the main and supplementary figures/tables, archive recovery, installation, tests, and deterministic exhibit rebuild commands. Clearly distinguish the four generated main exhibits from the separately authored methodology diagram in the five-figure manuscript. Do not claim that a diagram is generated by the repository unless it actually is. Do not modify the original manuscript.
- Briefly explain that Prompt 10 was an exploratory robustness/sensitivity extension; the product alternative did not improve the default. Keep historical disclosure links available; avoid making the main README a collection of research logs.
- Document the original and Prompt 10 computational environments separately using actual recorded hardware/software provenance. The reported serial Prompt 10 environment was Intel Core i7-13700, 16 physical/24 logical cores, about 16.85 GB RAM, one process and one numerical thread. Recover exact Python/package/OS versions and six-worker context from recorded manifests/logs, not the current machine if it differs. Mark unknowns honestly. Record current verification environment separately.
- Prepare a versioned conference research-package candidate with release notes, source/data/config references, exact output hashes and recovery instructions. A local tag such as `star-conference-candidate-v1` may be created after verification if unused; it must not imply an accepted/published paper. Do not move existing tags or publish a GitHub release without authorization. Final manuscript-submission tag is deferred until the manuscript is actually finalized.

## 4. Scientific evidence to retain — no new optimization runs

Verify each number from the corresponding source CSV/route-level evidence. The values below are known cross-check anchors, not data to hardcode into plots.

| Evidence | What must remain clear |
|---|---|
| Original c64 STaR | 97.3144% mean reliability; 2,211/2,321 Wilson attainments; 13,024.12 mean search draws. Historical main-table runtime 29.69 ms; do not silently substitute fresh timing. |
| Product-bound diagnostic | At 0.95/c64 all 2,321 selected plans and validation records match MIN; 13,018.55 versus 13,024.12 draws (0.043% reduction); no established runtime benefit. Retain as a compact negative-result table/note, not a headline plot. |
| Target sensitivity (E2) | STaR mean reliability at 0.90/0.95/0.99: 97.233/97.314/97.383%; Wilson attainment 2,221/2,211/2,184. Distinguish changing success threshold from changing mean reliability. CON and MWR plans are fixed; QBR and STaR reoptimized at the other targets. |
| Budget sensitivity (E3) | c24: 95.818%, 5,380.63 draws; c64: 97.314%, 13,024.12; s8192: 97.669%, 8,024.24. c24/c64 use caps 24/64; s8192 uses 128 trials and 8,192 draws. Different limits, not isolated causal effects. Include completion and attainment in table; label alternate seed separately. |
| Sample-size sensitivity | Development only (570 routes): 128/512/1,024 full search scenarios give 95.815/96.010/96.005% reliability for MIN, with approximately 3,326/13,275/26,507 actual draws. Do not pool with holdout. |
| Fixed-plan stress (E4) | All four main methods, 2,321 routes each. STaR mean reliability 97.314% nominal; 96.003% scale ×1.25; 96.997% log-sigma ×1.25; 97.321% copula rho=0.35. QBR attains 2,120 vs STaR 2,112 under scale stress and 2,159 vs 2,150 under sigma stress. Show both metrics, not just favorable one. |
| Progressive evaluation (E5) | Controlled serial development panel: 570 routes × 3 repeats per method; identical plans and scores for prefix/full pairs, 28.3% fewer draws for MIN progressive, but paired mean of per-route median wall-time differences +1.397 ms [1.261, 1.530]. Keep historical holdout 31.2% draw saving separate. |

Use exact method mapping: STaR-MIN is labeled STaR in conference-facing visuals; CON, MWR and QBR retain established labels. Product, screen-off and no-prefix variants are diagnostics, not competitors in the four-method main comparison. If raw/summary discrepancies arise, stop that exhibit, record affected keys and verify original provenance. Do not manufacture agreement. The original holdout has already been analyzed; new summaries are exploratory, not an independent confirmatory study.

## 5. Visualization brief — make the figures as clear as the original paper

The existing main-paper figures are the visual reference, especially `results/conference/figures/Fig01_spatial_charging_repair.*` and the comparative, charging-complexity and progressive-evaluation exhibits. Open and visually inspect their actual PNGs/PDFs before designing. Use their consistent typography, colors, scientific panel layout and legends as the design system. Do not replace those four original exhibits or add clutter to the manuscript.

### 5.1 Curated supplementary figure set (maximum four logical figures)

Produce the following in a new output namespace, adapting panel count/size for readability rather than squeezing everything onto one graphic. Prioritize meaningful effects. The source tables and old Prompt 10 figures remain archived.

**S1 — Spatial charging repair: real benchmark route maps.**

- Reuse or link the existing verified C1_10_3/A route 106 comparison (CON 30.63%, STaR 100.00% observed over 10,000 paired scenarios). Do not relabel this outcome-selected example as representative. Its coordinates are synthetic benchmark coordinates, not a real street or geographic map.
- Add one new spatial comparison from saved nominal c64 holdout plans, preferably a charging-complex R2 or RC2 example with three or more original station visits. Freeze a deterministic example selection rule before rendering: choose the lexicographically first `(parent, variant, original_route_id)` meeting those input-defined criteria and possessing verified CON/STaR plans. Do not choose the largest reliability improvement. Record the candidate list, selection rule and selected key. If it fails to attain the target or shows no improvement, show it as it is. If the necessary plans are inaccessible, preserve the existing verified map and report the new map blocked; no optimization rerun.
- Use actual instance nodes and explicit saved stop sequences/charge amounts. Resolve station IDs and exact coordinates through the benchmark loader and archived plan records. Independently verify customer sequence, energy feasibility, station visits, route metrics and source hashes before plotting. Never generate illustrative coordinates or redraw a route from memory.
- Show before/after maps side by side with identical axes, coordinate limits, aspect ratio, map scale and customer styling. Use distinct depot, customer and charging-station symbols; highlight used stations and show route direction where legible. Distinguish shared legs from changed charging detours without obscuring customer visits. Label station IDs, visit ordinal for repeats, energy charged (native units) and optionally relevant charging totals. Use a numbered inset or key if labels collide. Show route ID, instance, observed validation reliability, target attainment, mean full return, and charging-stop count in concise captions/metric strips. Use actual values only. For 100% observed success say explicitly that it is not a guarantee of certainty.
- The route should visually explain what changed, not merely display points. Where dense, use a zoom inset with the same coordinate basis and a visible overview extent. If the two examples are shown in one logical figure, use a 2 × 2 grid only if final text remains readable; otherwise link the original S1 reference and publish one new two-panel figure. Do not copy large original files unnecessarily.

**S2 — Robustness of the four main methods.**

- Panel (a): mean validation reliability under nominal, wait-scale ×1.25, log-sigma ×1.25 and copula rho=0.35 conditions.
- Panel (b): Wilson-attained route counts (or percentages with count labels and denominator 2,321) under the same conditions. Use grouped dot plots or grouped bars; categorical conditions are not a continuous time series. Clearly mark target 0.95 and explain that it is the individual route criterion, not a group-mean guarantee. Use non-truncated zero baseline for bars; if a detail view is needed use a labeled dot plot or inset instead.
- Annotate the practically relevant stress trade-off: STaR retains higher mean reliability, while QBR has slightly more attained routes under two stresses. Use paired uncertainty only if the exact estimand and source records support it. Label fixed-plan stress and separate nominal/stress tapes; do not imply reoptimization under correlated waits.
- Omit duplicate MIN/PROD curves here because the selected nominal plans and stress outcomes are identical.

**S3 — Sensitivity of reliability, targets and search effort.**

- Panel (a): target sensitivity for CON, MWR, QBR and STaR at 0.90, 0.95, 0.99; explicitly separate mean reliability from target-attainment counts (e.g. adjacent aligned panels or a compact table, not a misleading dual axis). Label actual discrete targets and use point labels. Avoid a full-range reliability plot that hides all changes: use a dot/line display with a clearly labeled focused axis, separate CON context if needed, or paired differences from 0.95 with an absolute-value table.
- Panel (b): budget trade-off for original STaR only: c24, c64 and s8192, plotted using actual mean incremental search draws versus reliability. Label each candidate cap/draw cap, not just cryptic profile IDs. Report mean completion/attainment and seed comparison in the accompanying table. The alternate seed is a repeat, not a new budget; show it as a separate labeled point/table row rather than overlapping an indistinguishable marker. No trendline suggesting causality.
- Include the development sample-size sensitivity (128/512/1,024) as a clear small table, or a separate panel only if readable and clearly marked development n=570. Do not combine holdout and development metrics on the same unlabeled axis.

**S4 — Simulation work versus actual computation time.**

- Use aligned panels for progressive versus full scoring: actual mean incremental draws and controlled serial wall-time distribution or per-route median summaries. Use consistent method labels, units, explicit development denominator and repeat count. If displaying paired effects, use exact per-route medians and parent-cluster intervals from the existing E5 analysis; distinguish that estimand from pooled search medians.
- Show identical selected plans/search scores and the draw/time trade-off directly. Keep the historical holdout 31.2% draw reduction as a separately labeled context note if needed, never mix archived and current wall times as a controlled comparison.
- Product screening has negligible effects; report this in a compact table or caption with exact numbers and archived links, not a zero-dominated forest plot or overlapping curves. Do not claim speedup based solely on draws.

### 5.2 Mandatory visual quality and accessibility rules

- Use deterministic Matplotlib or the repository's existing scientific plotting tools. All plots, maps, data labels and confidence intervals must be generated from verified data; no AI-generated imagery or synthetic visual evidence. Reuse the existing conference plotting style rather than creating decorative designs.
- Export each logical figure to vector PDF and SVG plus PNG at 300–400 dpi. Size for actual conference placement (roughly 178 mm full-width, or the verified template width; 85–90 mm only for genuinely single-column figures). Use legible final-size fonts (axis/legend labels at least 8 pt, prefer 9–10 pt), panel identifiers (a), (b), etc., adequate margins and consistent typography.
- Use color-blind-aware colors and redundant markers/line styles; ensure grayscale distinction. Avoid unnecessary legends, overlapping points/labels, clipped text, misleading axes, excessive decimals, decorative gradients and tiny plot areas. Use percentage-point labels for differences. Use fixed common scales when comparing maps or equivalent subpanels. Provide meaningful figure titles/captions in the index rather than repeating long headlines inside each panel.
- Every figure must include a caption explaining the cohort, method labels, units, source, uncertainty (if shown) and limitations. Route examples are illustrative, not typical-route evidence. Include exact source CSV path and hash, route keys, source commits and render command in machine-readable sidecars. Map data extracts must be sufficient to recreate the geometry without optimization.
- Render final exports and manually inspect them at actual print size and at high resolution. Inspect every panel, label, axis, legend, map edge, charging marker and inset; compare PDF/PNG/SVG for clipping and consistency. Generate a contact sheet or print proof for user review, not an additional scientific figure. Keep original figures available for visual comparison. Record specific issues/fixes in one visual-review log. Do not mark visual review passed merely because plotting completed.

## 6. Minimal reproducible build and checks

1. Reuse current analysis utilities and saved tables/checkpoints. Derive any new compact CSV from verified existing source records, not hardcoded values. Preserve exact denominators (2,321 holdout exposed; 570 development exposed; 48 and 12 parent clusters respectively), paired keys and provenance. Use the established one-sided Wilson criterion and 9,999 family-stratified parent bootstrap resamples when an interval must be recomputed. Do not treat repeats/scenarios as independent route replicates.
2. Provide a single clear build command for curated figures/tables from saved evidence, and a separate archive-recovery command if raw data are required. It must work in a separate output directory and not write to `results/conference/`. Use existing scripts where feasible or add one focused script; no redundant runner infrastructure. Run the deterministic build twice in scratch locations and check numerical/table and geometry parity; compare figures with stable metadata or documented normalized hashes.
3. Run the existing automated test suite and focused tests covering new plotting, source reconciliation, and archive recovery. Use the actual environment and report commands and real pass/fail counts (Prompt 10 previously reported 104 passed; do not assume that count still holds). A test failure must be investigated or reported, never hidden.
4. Verify the original four-method main results and ablation summaries against original exact CSVs, default solver path, archive hashes and frozen configuration. Confirm no manuscript or original conference exhibit changed. Report the final diff and tracked-file/byte counts, separating active results from Git history. Do not claim that a historical commit/tag is remotely accessible unless checked.
5. Produce a compact handoff with only curated files needed for paper revision, and direct pointers to the archived full evidence. No duplicated raw checkpoint bundle, dependency environment or dataset in the handoff ZIP. Verify ZIP extraction and figure/table source resolution. A package without raw data must be labeled accordingly and must document archive recovery.

## 7. Deliverables and acceptance gates

Suggested active layout (adapt to repository conventions; do not create unnecessary files):

```text
README.md
CITATION.cff
LICENSE                           # only after authorized license decision
 docs/                            # existing documentation remains
   COMPUTATIONAL_ENVIRONMENT.md   # or existing equivalent
   PROMPT11_FINAL_REPORT.md       # one concise report
 results/supplementary/
   README.md                      # exhibit index, captions and archive links
   tables/                        # curated machine-readable summaries
   figures/                       # S1–S4 PDF/SVG/PNG + source sidecars
   map_data/                      # small verified coordinate/plan extracts
   checks/                        # concise verification and visual proof
   manifest.json                  # provenance and hashes
   STaR_EVRP_SUPPLEMENTARY.zip     # optional compact handoff
```

Mark each gate `PASS`, `FAIL` or `BLOCKED` with concrete evidence:

- G0 Preservation — original source/model/config/data, manuscript and original conference exhibits unchanged; historical refs protected.
- G1 Archive — Prompt 10 full evidence recoverable with hashes; any removal of active copies safe, authorized and documented. If not, leave copies intact.
- G2 Repository hygiene — citation, README, environment and release candidate verified; license added only with authorization or explicitly pending.
- G3 Scientific accuracy — curated tables match source records, correct populations, labels and provenance, negative outcomes retained. No experimental reruns or new model claims.
- G4 Map correctness — every plotted node and leg matches saved plans and actual benchmark geometry, route identities and metrics independently checked; example rule documented.
- G5 Visual quality — all selected exports manually inspected at intended print size, captions/labels unambiguous, no redundancy, clipping or overplotting; evidence of inspection supplied.
- G6 Reproducibility — original tests and focused new checks executed, deterministic rebuild and archive recovery verified, compact package checks complete.
- G7 Scope — no optimization/model change, new large-scale runs, manuscript edits, history rewrite or unauthorized release/push.

Write a short final report with: the exact work completed; before/after repository footprint; preserved commits and archive recovery commands; final figure previews/index; scientific findings suitable for later manuscript revision; actual test results; remaining blockers (especially license approval, remote archive availability or missing route evidence); and a clear statement of what was not run. Provide actual changed files and commit hashes. Do not mark any gate passed without evidence.

**Stop condition:** Once the existing evidence has been safely consolidated, repository metadata improved, the curated figures rebuilt and verified, and the tests run, finish. Do not invent additional experiments, further algorithm improvements, a new paper, or another research phase.
