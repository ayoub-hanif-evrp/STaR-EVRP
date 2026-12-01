# PROMPT 10 — STaR-EVRP: controlled algorithm improvement, verification and supplementary experiments

## 0. Role and mission

Act as a senior research software engineer and operations research scientist working inside the existing STaR-EVRP repository:

https://github.com/ayoub-hanif-evrp/STaR-EVRP

Execute this assignment end to end: inspect the repository and research archive, implement and test the proposed improvements, run the required experiments, analyze the results, and deliver a reproducible supplementary evidence package. Do not merely propose a plan or provide pseudocode. Use the actual local repository and dataset. Resolve ordinary engineering issues autonomously. Record genuine blockers and incomplete runs accurately.

This is a **conference-paper research extension**, not a redesign of the entire EVRP solver. The manuscript will be revised separately after the new evidence is available. Do not edit the manuscript, replace the current paper's numerical claims, or promote new results into the active publication exhibits during this assignment.

The primary displayed method scope remains CON, MWR, QBR and STaR. New STaR variants are internal experimental diagnostics, not additional main-paper methods. Keep all historical research and preregistration disclosures intact, including archived FSPC/SLS/AS1/FT-SAA evidence; do not rerun those methods merely to expand the conference comparison or erase their records.

## 1. Inspect, preserve and register the work

1. Inspect `git status`, current branch, HEAD, tags, dependencies, data availability, existing tests, and the actual runnable entry points. Do not discard uncommitted user work. Create a separate experimental branch or worktree (suggested branch: `research/prompt10-screening-sensitivity`). Never rewrite history or modify the frozen tags.
2. Read these files and their related implementation/tests before making changes:
   - `README.md`, `docs/ARCHIVE_AND_REPRODUCTION.md`, `docs/PHASE3_PRE_REGISTERED_ANALYSIS.md`, `docs/SAFE_SCREENING_MATHEMATICS.md`, `docs/PROMPT09_FINAL_REPORT.md`;
   - `configs/phase3_frozen.yaml`, `configs/experiment_splits.yaml`;
   - `src/star_evrp/competitive_search.py`, `timing.py`, `search_common.py`, `route_evaluator.py`, `budget.py`, `scenario_tapes.py`, `phase3.py`, `phase3_analysis.py`, `phase5_ablations.py` and relevant runner/statistics modules;
   - `results/conference/CLAIMS_AND_LIMITATIONS.md`, `ARCHIVAL_EVIDENCE.md`, and `data/inputs/{method_summary,ablation_summary,paired_effects_holdout}.csv`.
3. Recover the archived experimental outputs in a separate read-only worktree if needed. The documented archive is `star-research-archive-v1` (commit `1ad987a328679263e5d8ba40330ffe1a11409db1`), and the original freeze is `star-phase3-freeze-v1` (commit `c657aa69d55178c85b4759475933b36d1bcc2181`). Verify references rather than assuming they resolve.

   ```bash
   git fetch --tags
   git worktree add --detach ../STaR-EVRP-research-archive star-research-archive-v1
   git worktree add --detach ../STaR-EVRP-freeze star-phase3-freeze-v1
   ```

   Reuse existing worktrees if appropriate. If the environment has no network, use available local tags and record unavailable resources.
4. Identify the **competitive search actually used for the published experiments**. Do not accidentally extend only the older `star_optimizer.py` prototype. Verify the real call graph, method naming, archived ablation runner, and scenario configuration against the freeze.
5. Record starting hashes for `results/conference/`, frozen configuration, dataset and source inputs. Do not overwrite historical outputs. New files belong in an isolated location such as `results/prompt10/`, a new config `configs/prompt10.yaml`, and appropriately named scripts/tests/docs. Adapt paths to repository conventions and document the final paths.
6. Before examining any new holdout outcomes, write `docs/PROMPT10_EXPERIMENT_PROTOCOL.md` containing the fixed experimental matrix, seeds, endpoints, stopping rules, implementation choices, exclusions, and acceptance checks below. Commit or hash the protocol. The original holdout has already been examined during previous research: **all new analyses on it are supplementary/exploratory**, not new independent confirmation or a new untouched test set. No tuning against those new outcomes.
7. Inventory archive coverage for target/budget/seed sensitivity, robustness, and runtime. Distinguish raw data, saved plans, aggregate-only evidence, missing cells, and reproducible commands. Reuse valid matching evidence rather than automatically rerunning everything.

## 2. Immutable reference configuration and reference results

Use the frozen setup for comparable experiments unless an explicitly named sensitivity changes one setting:

| Item | Reference |
|---|---|
| Benchmark | 120 extended Homberger instances (60 parents, 1,000 customers, variants A/B) |
| Development | 24 instances / 12 parents |
| Original holdout | 96 instances / 48 parents / six families |
| Holdout population | 6,864 original routes; 2,321 originally charging-exposed routes |
| Energy model | Battery capacity 700; consumption rate 1; deterministic travel and energy |
| Charging | Linear heterogeneous rates; station hours disabled; no added reserve |
| Wait model | Independent exogenous station-specific lognormal waits |
| Target | 0.95 |
| Search | 512 scenarios, prefix 128, three nearby alternatives |
| c64 budget | 64 distinct candidate trials including initial plan; 131,072 incremental scenario evaluations; 5 s cooperative wall guard |
| Generated proposals | Cap at ten times candidate trial cap |
| Final validation | 10,000 independently generated scenarios per selected plan |
| Seeds | Search 20261122; validation 20261123; bootstrap 312406; stress 20261124 |
| Statistical inference | One-sided 95% Wilson lower bound; family-stratified parent bootstrap, 9,999 draws |

Original archived anchors (rounded; use source CSV precision for exact checks):

| Method | Mean reliability (%) | Wilson attained / 2321 | Mean full return | Mean trials | Search draws | Wall ms |
|---|---:|---:|---:|---:|---:|---:|
| CON | 80.97 | 1686 | 3391.25 | 1.00 | 0 | 0.22 |
| MWR | 95.29 | 2052 | 3133.83 | 62.11 | 0 | 27.39 |
| QBR | 95.21 | 2183 | 3135.71 | 62.12 | 0 | 27.45 |
| STaR | 97.31 | 2211 | 3135.83 | 62.67 | 13024 | 29.69 |

Original STaR without progressive evaluation: 97.31440327445067% reliability, 2211 attained, 18,927.234812580784 mean draws, 22.1348035782062 ms mean wall time; full STaR has identical recorded reliability, attainment and completion, approximately 31.2% fewer draws, but higher measured runtime. These are historical anchors, not promised outcomes of a new run on different hardware.

## 3. Required code change — optional independence-aware product upper bound

### 3.1 Mathematical contract

For a fixed deterministically feasible charging plan `p`, define its true isolated wait tolerance `tau_j`: the maximum allowable delay at visit `j` when all other waits are zero. Monotonicity of the timing recurrence implies success requires `W_j <= tau_j` for every charging visit. The existing minimum marginal bound is

`U_min(p) = min_j F_j(tau_j)`.

With independent waits across visits (including repeat visits to the same station), a tighter valid upper bound is

`R(p) <= U_prod(p) = product_j F_j(tau_j) <= U_min(p)`.

If implementation uses conservative **upper** caps `c_j >= tau_j` instead of exact tolerances, the same inequalities hold with `F_j(c_j)`. A lower approximation to the breakpoint is not generally safe for an upper reliability bound. Audit the actual reverse timing calculation in `timing.py`, including numerical cushions, deadline tolerance and ready-time absorption. Do not assume older bisection-based documentation accurately describes the frozen competitive implementation. If it describes a lower cap as safe, correct the documentation for the relevant implementation, and record any defect and its effect separately. Do not silently change the historical model.

The product is valid for the independent search law, **not for arbitrary correlated waits**. Preserve the minimum as the default and dependence-agnostic mode. The product is a bound on true model probability, not a deterministic upper bound on the finite Monte Carlo estimate, so label the analytical filter as a heuristic for the empirical search score. It cannot certify target attainment. Progressive prefix rejection is a distinct finite-sample guarantee.

### 3.2 Implementation requirements

- Introduce a backward-compatible, explicit screening mode (suggested names `min`, `product`, `off`) in the actual competitive search and required experimental runner. Existing calls and frozen defaults must behave exactly as before. Use distinct diagnostic identifiers, e.g. `STaR-MIN` (original), `STaR-PROD`, `STaR-NAS`, `STaR-NPP`; keep `STaR` as the original published configuration.
- Reuse the existing per-visit marginal vector; leave the marginal ranking and critical gap ordering unchanged. Change only the analytical screening aggregate in the product variant. Keep topology/quantity moves, targets, budgets, fingerprints, scenario tapes, progressive prefix and lexicographic incumbent policy unchanged.
- Implement stable aggregation using log probabilities or an equivalently justified numerical method (consider `scipy.special.log_ndtr` for normal tails), including empty products, probabilities 0 and 1, zero variance (point mass), finite/infinite caps and threshold-near cases. Handle invalid inputs explicitly. Do not silently turn NaN or unsafe rounding into a rejection. Preserve the existing conservative tolerance; if introducing a new tolerance, justify and test it, particularly around the threshold.
- Reject on the product bound only when the incumbent reaches the empirical target, the model assumption of independent waits is explicitly satisfied, and the bound is safely below the target. A dependent search must fail fast or explicitly fall back to minimum with a recorded reason. Do not use a product as a probability certificate under copula stress.
- Expose mode/configuration and rejection counters in the new experiment artifacts. For a diagnostic subset, record both bounds, screen decisions, and (offline, outside search accounting) full fixed-tape scores of sampled extra product rejections. Identify finite-sample false rejections relative to the empirical target; do not hide them.
- Keep the frozen tags and original outputs untouched. Do not improve unrelated code merely for style.

## 4. Required testing and numerical correctness audit

Run the existing test suite before edits if feasible and after edits. Document pre-existing failures separately; do not delete, weaken, or skip tests simply to obtain a pass. Use the repository's installation instructions, pinned dependencies where available, and capture the actual test logs.

Add automated tests covering at minimum:

- Zero, one and multiple charging visits; for a single visit the two bounds agree; for multiple visits the product is at most the minimum and is strictly smaller for suitable probabilities.
- Deterministic waits, zero and unbounded tolerance, repeat station visits, tight deadlines, ready-time absorption, and numerical boundary cases. Check the caps against an independent scalar/monotone reference on toy plans; establish they are upper caps before using them for rejection.
- Independent-wait synthetic routes with exact reliability where practical, or an independent high-precision reference; verify bounds without demanding every random finite sample lie below the true bound. Under correlated waits verify the minimum still bounds the model and product rejection is disabled.
- Original default behavior parity; identical proposal stream and scores when the bound choice does not alter decisions; no change to customer order, depot constraints, battery constraints, station charging rates or quantity semantics.
- Progressive prefix bounds: optimistic full-sample success and completion, no false strict-improvement rejection on a fixed incumbent and tape, including target crossings and tie cases. Check equality against full scoring under nonbinding work guards; do not assert identical trajectories when caps differ.
- Shared normal tapes by original route, parent, variant, split and charging-slot ordinal; station-specific transformation; independent search versus validation seeds; repeated evaluation reproducibility.
- Budget counters, duplicate handling, deterministic rejects, generation cap and wall guard. No validation or offline audit draws counted as search effort.

Minimum commands (adapt environment-specific activation and inspect CLI help first):

```bash
python -m pip install -e .
python -B -m pytest -q
python -B -m pytest tests/test_conference_exhibits.py -q
```

Also run the new focused tests. Rebuild original conference exhibits only into a **scratch output** if needed to check parity; do not regenerate `results/conference/` in place. Perform a development smoke run across all six families before the large runs. Record the exact commands used.

## 5. Required experiment matrix

Run in the following order. Use complete cohorts and common random numbers within comparisons. A matching archived result may be reused if its method, target, budget, seeds, cohort, validation and metric definitions match and integrity checks pass; log provenance. For changed code, generate fresh results. Do not confuse re-aggregating stored metrics with actually optimizing or validating new plans.

### E1 — Main product-bound comparison (required)

- Compare original `STaR-MIN` against `STaR-PROD` at target 0.95, profile c64. Include `STaR-NAS` (screen off) as a diagnostic reference using verified archived matching outcomes where available.
- First evaluate on the complete development exposed population, then freeze implementation and run both minimum and product variants on the same 2,321 original holdout exposed routes. A clean matching archive may support historical parity, but run contemporaneous minimum and product for the primary diagnostic comparison to control environment and runtime.
- Record actual trials, incremental draws, screen and prefix rejections, generation counts, search/validation reliability, full return, attained counts, runtime and termination reason; save final route plans. Verify original source anchors and distinguish runtime-driven differences from correctness defects.
- Report paired product-minus-minimum differences with cluster intervals, attainment transitions (improved/worsened/unchanged), changes in search draws and runtime, and stratification by original charging visits (1, 2, 3+), family and variant. Include every negative or failed outcome. The product variant is not presumed better.

### E2 — Reliability-target sensitivity (required)

Use targets 0.90, 0.95, 0.99 at c64 on all charging-exposed holdout routes. Keep the method set focused: CON, MWR, QBR, original STaR-MIN and diagnostic STaR-PROD. Do a development smoke run at each target. Reuse E1 and verified baseline outputs at 0.95.

- Reoptimize target-sensitive methods at each target, not merely relabel a 0.95 plan. QBR must recompute its quantile risk allocation `target^(1/m)` for each topology; MWR's surrogate is target-independent in the existing competitive code, so reuse its identical plans if verified and recalculate attainment. CON needs no repair; re-score Wilson attainment at each target from the original validation successes. Preserve existing deterministic surrogate scoring.
- Use the same 512 search and 10,000 validation scenarios per plan, with paired seeds across methods and targets. Report point-estimate attainment separately from Wilson attainment at the actual target, including the gap caused by validation uncertainty. Do not treat 99% empirical reliability as certified 99% reliability.
- Report reliability/return trade-offs, attainment, draws and runtime. No monotonicity guarantee for bounded local search across targets; report any reversals.

### E3 — Computational-budget and search-seed sensitivity (required, archive first)

Recover the frozen secondary profiles and use them exactly before inventing new ones:

| Profile | Trials | Incremental draws | Wall guard | Search seed |
|---|---:|---:|---:|---:|
| c24 | 24 | 131072 | 5 s | 20261122 |
| c64 | 64 | 131072 | 5 s | 20261122 |
| s8192 | 128 | 8192 | 5 s | 20261122 |
| c64_seed2 | 64 | 131072 | 5 s | 20261127 |

Keep target 0.95 and 512 full-score samples. Recover matching original STaR-MIN results; run missing cells and evaluate STaR-PROD on the same complete holdout exposed cohort and all profiles. Use E1 for c64; verify actual work and termination reasons. Preserve independent validation and common paired validation scenarios.

These profiles probe search budgets and one alternate seed, not a full sample-size study. Additionally run an explicitly separate **sample-size diagnostic** with full-score sizes 128, 512, 1024 and one-quarter prefixes (32, 128, 256), candidate cap 64 and draw cap 131072, same target and seed. Implement an explicit prefix policy only for this diagnostic if needed: the existing code may use a minimum sample threshold. Run both STaR modes on the full development exposed cohort; keep this sample-size diagnostic development-only to limit scope and avoid additional holdout tuning. If the runner cannot support the sizes without changing search semantics, document why and implement/test a backward-compatible configuration. Report actual budget utilization and reliability, not just nominal sample counts.

### E4 — Waiting-time robustness (required, archive first)

Evaluate frozen selected plans under a changed validation law, **without reoptimization**. Reuse verified matching archived fixed-plan results; generate missing results for CON, MWR, QBR, STaR-MIN and STaR-PROD at the original 0.95/c64 configuration. Evaluate the full 2,321 exposed holdout population with 10,000 paired stress scenarios for each condition:

| Condition | Wait scale | Lognormal log-scale sigma factor | Gaussian copula rho |
|---|---:|---:|---:|
| Nominal reference | 1 | 1 | 0 |
| scale125 | 1.25 | 1 | 0 |
| sigma125 | 1 | 1.25 | 0 |
| copula035 | 1 | 1 | 0.35 |

Use archived stress generation conventions: scale multiplies physical wait (equivalently add `log(scale)` to mu), sigma factor multiplies log-scale sigma, and copula shocks may be represented as `sqrt(rho)*G + sqrt(1-rho)*Z_j` with common shared factor and independent slot shocks, preserving each marginal standard normal. Verify the exact archived seed/slot convention (stress seed 20261124 and next seed for shared factor) and record it. Repeat visits remain distinct slots. Do not assert the independent product bound is valid for correlated validation. Results are out-of-model stress sensitivity, not real queue calibration or a new search optimization experiment.

### E5 — Runtime and progressive-evaluation trade-off (required)

Recover exact historical ablation wall times, draw counts and outcomes. Run a controlled contemporaneous runtime diagnostic at target 0.95/c64 for STaR-MIN, STaR-PROD and the corresponding no-progressive variants. Select the timing panel before outcome inspection: use all originally exposed development routes, and if a holdout timing panel is affordable use all 2,321; do not outcome-select routes. Three timed repetitions minimum, one process/worker, numerical thread counts set to one, fixed inputs/seeds, same candidate limits, and alternating method order deterministically across repetitions. Run warm-up separately. Report wall guard hits and hardware/software; measure search-only wall time separately from loading/validation and report median, IQR, mean and tail (p95), and paired runtime changes. If guards bind, do not attribute every outcome difference solely to prefix logic; a separate nonbinding-guard diagnostic can be used to verify fixed-work equivalence. Record time spent on generation, deterministic evaluation, screening, simulation and other overhead where available. Do not equate fewer scenarios with faster execution.

## 6. Statistical and physical verification for every result

- Preserve the original parent-based split and all 2,321 exposed route IDs (parent, variant, route ID). Check row uniqueness, exact method coverage and paired alignment. No-charge holdout routes remain counted separately as in the published scope. Do not discard invalid, hard or negative cases; failed/incomplete runs block complete-cohort claims. Save explicit failure records and resume deterministically.
- Validate saved final plans using the independent validator: same customer assignment/order, depot endpoints, deterministic time feasibility, capacity, nonnegative energy, energy balance, correct charging rates and original route identity. Count zero-charge and repeated-station visits consistently with the frozen model.
- Route reliability is probability of all customer service-start deadlines and depot closing simultaneously. Completion is full unconditional depot return, including late trajectories; never condition the main return metric on success. For each plan store integer validation successes and scenario count; compute the one-sided 95% Wilson lower bound and attainment using the exact target. Search score remains empirical, not Wilson-based.
- Use route-weighted paired mean differences, 9,999 family-stratified bootstrap draws resampling the 48 parents within family, preserving both variants and all their routes. Report unadjusted pointwise 95% percentile intervals and label exploratory. Report counts and denominators, plus parent-weighted sensitivity if readily available. Do not treat individual scenarios or routes as independent benchmark replications.
- Record mean/median/p95 wall time, actual work, exact draw counts, absolute and relative draw changes with explicit denominators, and the frequency of binding budgets. Keep validation work, audit work and search work separate. For uncertainty comparisons, state that intervals condition on simulation estimates.
- Report the four historical main methods unchanged as historical evidence. Do not merge runs from different configurations or hardware as if they were a single controlled experiment. Do not promote product screening on the basis of a favorable post-hoc subset; any favorable or unfavorable outcome must remain visible.

## 7. Reproducible execution and outputs

Implement a resumable runner with explicit config, method/profile/target filters, stable seed generation, progress logs, checkpointed route results and safe parallelism. Inspect existing CLI and reuse it rather than duplicating physics. Use existing six-worker settings for throughput experiments if appropriate; limit BLAS/OMP/MKL threads to one per worker. Runtime experiment uses one worker. Capture CPU model, logical/physical cores, RAM, OS, Python, NumPy/SciPy versions, dependency snapshot, worker count, thread settings, start/end timestamps and git revision. Do not invent wall times or hardware information.

Suggested deliverable tree (actual names may follow project conventions):

```text
configs/prompt10.yaml
docs/PROMPT10_EXPERIMENT_PROTOCOL.md
docs/PROMPT10_FINAL_REPORT.md
scripts/run_prompt10_experiments.py
scripts/analyze_prompt10.py
tests/test_prompt10_screening.py
results/prompt10/
  manifest.json
  archive_inventory.csv
  commands.txt
  logs/
  raw/                     # per-route results, diagnostics, validation counts
  plans/                   # selected explicit charging plans or resolvable references
  tables/                  # CSV + Markdown; optional LaTeX
  figures/                 # publication-quality supplementary SVG/PDF/PNG where supported
  checks/                  # tests, cohort checks, parity, physical/Monte Carlo audit
  PROMPT10_HANDOFF.md
  checksums.sha256
```

Produce at minimum the following tables: product versus minimum screening and screen-off reference; target sensitivity; candidate/draw budget and seed sensitivity; development sample-size sensitivity; nominal/stress robustness; timing and progressive-evaluation diagnostic; paired effects/intervals and attainment transitions; original-visit and family/variant breakdown; historical versus fresh-run provenance. Supplementary plots: reliability versus target, attainment under stress, reliability/draw trade-off, paired product-bound effects with intervals, and runtime versus simulation work. Include captions, units, method definitions and exact denominators. These are supplemental results, not replacements for the existing main-paper exhibits.

For every run/row record method and variant, target, budget, scenario counts and seeds, model/stress parameters, cohort/split, source commit, final plan identity, provenance (archive/fresh/reaggregation), and completeness status. Provide a one-command or clearly documented sequence for reproducing tables/figures from saved results, plus exact commands for full reruns. Hash the new outputs. Package the handoff into a ZIP if appropriate, excluding large redundant dataset copies and transient environments. Verify the package rebuilds from its documented inputs.

## 8. Scope exclusions and decision policy

Do **not** implement a battery reserve, nonlinear charging, endogenous queueing, real-time recourse, fleet routing, or customer resequencing in this conference extension. Those change the problem and belong to a separate research project; document them as deferred. Do not perform unrelated repository cleanup, licensing changes without an authorized license choice, or irreversible git operations. Do not push or publish automatically unless separately authorized.

The default original STaR remains the published method regardless of exploratory outcomes. If product screening passes correctness tests and shows a useful empirical trade-off, recommend it as a candidate improvement, with paired evidence. If it is slower, has weaker reliability/attainment, rejects promising empirical candidates, or yields mixed results, report that directly and recommend retaining the original. Do not tune the product threshold, choose a new default, or rerun until a desired outcome appears. If a real correctness defect is found in the original algorithm, report its precise impact; isolate a fix, add regression tests, and rerun affected cells for all relevant comparisons under the corrected contract. Preserve the original evidence and label corrected results clearly; never silently patch historical numbers.

## 9. Final acceptance gates and handoff

Mark each gate PASS, FAIL or BLOCKED with artifact paths and evidence:

- G0 — Original repository artifacts, archive and freeze preserved; new protocol registered; clean provenance.
- G1 — Original defaults verified, product-bound mathematics and independence guard audited, regression and new tests passed (or pre-existing failures identified).
- G2 — Development smoke and E1 complete; full paired cohort, deterministic physics and independent validation checks passed.
- G3 — E2 and E3 complete or explicitly enumerated missing cells; archive reuse justified, no holdout tuning.
- G4 — E4 complete with correct stress model, fixed plans and paired scenario conventions.
- G5 — E5 controlled timing and prefix correctness checks complete; draw and runtime claims distinguished.
- G6 — Tables/figures and bootstrap outputs reconciled to raw evidence; no omitted negative or incomplete cases.
- G7 — Reproducible handoff, checksums, commands, environment and final report present; current publication outputs unchanged.

Write `docs/PROMPT10_FINAL_REPORT.md` and `results/prompt10/PROMPT10_HANDOFF.md` with:

1. Executive summary and explicit recommendation: retain original STaR or investigate product mode further.
2. Exact files changed and why, mathematical derivation, tests and audit findings.
3. Experiment matrix with run/reused/blocked status, provenance and complete-cohort counts.
4. All numerical results (including negative findings), paired intervals, practical significance, runtime and stress trade-offs.
5. Any original-code defect, protocol deviation, limitation, incomplete run, or environment difference.
6. **Paper revision evidence only**: which existing claims remain supported, which require qualification, and which new results could be discussed later. Do not write or edit the manuscript.
7. Exact reproduction instructions, manifest and artifact links/paths, starting/ending commits, git diff summary and unresolved issues.

Finish by reporting what was actually implemented and executed, not merely what is configured. Never mark a test, run or gate complete without evidence. If resources are constrained, prioritize G0–G2, preserve partial results, continue the required matrix as resources permit, and clearly list remaining work and resume commands. Do not fabricate completion, data, or acceptance of the new method.
