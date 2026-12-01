
# Prompt 10 final report

## Decision

**Retain the original minimum-screening STaR as the conference method.** At the registered 0.95 target and c64 budget, product screening returned the same plans and independent outcomes on all 2,321 exposed holdout routes. It saved 5.57 draws per route (0.043%) and showed no reliable elapsed-time benefit. The model bound remains valid under independent waits. Its empirical impact is too small to justify promoting a new default.

The starting revision was `3d2062f0b013d667a2a48f9c1a193360c537da5d`. The optimizer and runner used for holdout work were committed at `14752c2443593ebeaf4f9dc48c30c5ec9ae9c05a` and hash-registered before holdout execution. The branch is `research/prompt10-screening-sensitivity`. The commit containing this report identifies the final release. The active conference figures, tables and paper were untouched. The archive and freeze remain `1ad987a328679263e5d8ba40330ffe1a11409db1` and `c657aa69d55178c85b4759475933b36d1bcc2181`.

[Supplementary handoff](../results/prompt10/PROMPT10_HANDOFF.md) · [Manifest](../results/prompt10/manifest.json) · [Coverage](../results/prompt10/tables/coverage.csv) · [Paired effects](../results/prompt10/tables/paired_effects.csv)

## Mathematical and implementation verification

Timing is coordinatewise monotone in station waits. Removing every wait except one from a successful realization preserves feasibility. Success therefore implies the intersection of the isolated-wait events. Its probability is bounded by the smallest marginal CDF under all dependence structures. Under independent ordinal visits the intersection probability is the product, which is no larger than the minimum. Conservative upper caps can replace the exact breakpoints. The competitive implementation uses a reverse deadline scan, the actual zero-wait station departure, and its frozen tolerance cushion. The old note's lower-bisection-endpoint description was incorrect. The separate prototype already returns the upper endpoint, and the competitive code uses no bisection. No historical numerical correction was indicated.

The competitive search now accepts an explicit product, minimum or off mode. Product mode requires an independent search law and aggregates the same marginals in log space. Marginal ranking, proposal construction, energy and time models, and the 1e-12 analytical rejection tolerance are unchanged. Invalid probability vectors bypass product rejection. Both analytical screens filter the finite empirical objective heuristically. The progressive bound is instead optimistic on the same finite tape and incumbent, using zero-wait completion to bound the unobserved sum. The 128/512/1024 diagnostic used prefixes of 32/128/256. [Mathematics and limitations](SAFE_SCREENING_MATHEMATICS.md)

All 570 development and 2,321 holdout minimum-screening runs exactly matched archived selected plans, scores, validation records and recorded non-time work counters. The six-family, three-target smoke exercised the actual frozen competitive executable and verified the target-independent MWR objective on matched plans. On the preset development diagnostic subset, five of seven sampled product-only rejections met the empirical target on their full 512-draw tape. None strictly improved the incumbent whose score was recorded for that rejection. These seven observations are a sampled audit of the trade-off. [Reconciliation](../results/prompt10/checks/reconciliation.json) · [Rejected candidates](../results/prompt10/tables/diagnostic_rejections.csv)

## Completed matrix

| Stage | Scope | Verified evidence |
| --- | --- | --- |
| E1 development | 24 cases, 12 parents, 570 exposed | 1,140 fresh MIN/PROD searches and 570 archived NAS rows |
| E1 holdout | 96 cases, 48 parents, 2,321 exposed | 4,642 fresh MIN/PROD searches and 2,321 archived NAS rows |
| E2 target | Same full holdout, three targets | 34,815 rows with 13,926 fresh QBR/MIN/PROD searches; reuse and retarget fixed baselines as registered |
| E3 profile and seed | Same full holdout, four exact profiles | 18,568 rows. Three fresh PROD cells, archival MIN in secondary profiles, E1 c64 reused |
| E3 sample size | Same full development, three sizes | 3,420 rows. Fresh 128/1024 searches and reused E1 development 512 |
| E4 robustness | Same full holdout, five methods and four laws | 46,420 fixed-plan validation rows. 34,815 stress rows, of which 13,926 archived results were independently replayed and 20,889 filled missing stress cells |
| E5 serial timing | Same full development | 6,840 timed searches and 1,140 archival reference rows. Three repetitions and deterministic rotation for four methods |

The complete holdout roster includes 6,864 original routes, of which 4,543 had no original charging exposure. The complete development roster includes 1,742 original routes, of which 1,172 had no original charging exposure. The optional 2,321-route holdout timing panel exceeded the prespecified five-minute allowance when costed from the archive. E1 contains contemporaneous holdout timings under six workers and E5 supplies the controlled serial comparison on development. No required cell is missing. [Coverage](../results/prompt10/tables/coverage.csv) · [Archive inventory](../results/prompt10/archive_inventory.csv) · [Per-cell provenance](../results/prompt10/tables/provenance.csv)

## Findings

**E1.** At c64 and target 0.95 both modes achieved 97.3144% mean reliability, 2,211 Wilson attainments, and mean full return 3,135.831. The paired reliability effect was 0 pp [0, 0] across identical observed outcomes. There were no gains or losses of attainment and 110 routes missed it with both. Product used 13,018.55 versus 13,024.12 draws, a paired difference of −5.57 [−7.28, −3.89]. Draws fell on 66 routes. The paired mean elapsed difference was +0.238 ms [−0.087, 0.567] on six workers. The archive's screen-off result was −0.00717 pp [−0.01558, −0.00089] and 545.20 more draws than minimum screening. That diagnostic is a quality and work comparison across study runs. [E1 metrics](../results/prompt10/tables/e1_summary.csv) · [Visit, family and variant strata](../results/prompt10/tables/holdout_strata.csv)

**E2.** Raising the target from 0.90 to 0.95 to 0.99 increased mean MIN reliability from 97.233% to 97.314% to 97.383% and mean full return from 3,135.36 to 3,135.83 to 3,136.44. Wilson attainments fell from 2,221 to 2,211 to 2,184 because the required threshold rose. At target 0.99, 2,188 plans had point estimates at or above target and 2,184 passed the Wilson criterion. Eight MIN routes had lower observed reliability at 0.99 than at 0.95 despite the aggregate gain. QBR's reliability declined from 95.472% to 94.530% across the outer targets. CON and MWR plans and validation counts were constant across targets. Product gained one attainment and +0.00101 pp [0, 0.00307] at target 0.90. At 0.99 its observed reliability was identical to MIN and its paired mean elapsed time was +0.740 ms [0.395, 1.074]. [Target sensitivity](../results/prompt10/tables/e2_summary.csv)

**E3.** MIN reliability ranges from 95.818% in c24 to 97.669% in s8192. The s8192 profile spends about 8,024 draws per route and returns at 3,139.10 on average. The c64 profile spends about 13,024 draws and returns at 3,135.83. Their trial limits differ as well as their draw limits. Under s8192, product changed three routes' reliability, worsened two and improved one. The overall effect was +0.00209 pp [−0.00055, 0.00692]. The hard draw cap was reached in 2,145 archived MIN and 2,139 fresh PROD rows. The alternate seed yielded a negligible paired effect. In development, 128, 512 and 1,024 draws per full score yielded MIN means of 95.815%, 96.010% and 96.005%, with 3,326, 13,275 and 26,507 actual mean search draws. The extra size from 512 to 1,024 yielded no clear quality improvement. Secondary profile runtimes mix archives and new runs, and the sizes are development diagnostics. [Budget and seed sensitivity](../results/prompt10/tables/e3_summary.csv) · [Development sample sizes](../results/prompt10/tables/sample_summary.csv)

**E4.** The 1.25 wait-scale stress gave the largest adverse mean change for original STaR, −1.311 pp [−1.513, −1.097], and lost 99 Wilson attainments. The log-sigma stress changed reliability by −0.317 pp [−0.365, −0.271] and lost 61. Copula stress changed the mean by +0.007 pp [−0.006, 0.019] and lost ten Wilson attainments. QBR attained on 2,120 scale-stress routes versus 2,112 for STaR, and on 2,159 sigma-stress routes versus 2,150 for STaR. STaR retained higher mean reliability. MIN and PROD results were identical for each stress, consistent with their identical plans. Validation reused ordinal shocks across methods for a condition, and a separate seed for the copula factor. Condition contrasts with nominal include a tape change. These are synthetic fixed-plan stresses. [Robustness results](../results/prompt10/tables/e4_summary.csv)

**E5.** All 1,710 prefix/full pairs per mode returned identical plans and search scores, with no wall or draw guard interference. Minimum screening with progressive evaluation used 5,239.92 fewer draws per route (28.3%) than its no-prefix version, but its paired route-median search time was +1.397 ms [1.261, 1.530]. Product showed the same pattern. The paired product-minus-minimum elapsed difference with prefix was −0.026 ms [−0.248, 0.204]. Minimum and product median observed search times were 18.504 and 18.580 ms. Timed means, IQRs, p95s, work, component clocks and guard stops are reported separately from validation and archive timings. The historical holdout result remains 31.2% fewer draws and 29.69 versus 22.13 ms for the original progressive and archived no-progressive runs. [Serial timing](../results/prompt10/tables/e5_summary.csv) · [Prefix equivalence](../results/prompt10/tables/prefix_fixed_work_parity.csv)

## Gates and reproducibility

| Gate | Status | Evidence |
| --- | --- | --- |
| G0 | PASS | Preserved source hashes, archive verification and pre-holdout commit/receipt |
| G1 | PASS | Mathematical audit, 56 baseline tests, 104 final tests and 55 focused tests |
| G2 | PASS | Six-family smoke and full development/holdout E1 with exact minimum parity |
| G3 | PASS | All E2/E3 cells and fixed development sample sizes |
| G4 | PASS | Complete fixed-plan stress panel and replayed archive convention |
| G5 | PASS | 6,840 serial timings, no binding wall guards, per-repeat plan and score equality |
| G6 | PASS | Route-key reconciliation, family-stratified 9,999-resample statistics, formats and visual inspection |
| G7 | PASS | Verified clean derived rebuild, checksums, extractable ZIP and untouched active package |

The initial C1 smoke chose a case without exposed routes. The implemented pre-outcome repair selected the first eligible case instead. Windows sandbox restrictions blocked multiprocessing pipes and isolated test fixtures, so authorized unrestricted runs supplied the final receipts. Two archival dataset support files had CRLF checkout conversions. The original tagged bytes and normalized copies matched the freeze. Frozen search, validation and statistical settings were retained. The serial experiment used an Intel Core i7-13700 with 16 physical and 24 logical cores, about 16.85 GB RAM, one process and one numerical thread. [Environment](../results/prompt10/manifest.json) · [Audit](../results/prompt10/checks/independent_verification.json)

## Implications for a later paper revision

Retain CON, MWR, QBR and original STaR in the main display. Keep the archived FSPC registered disclosure and other historical evidence in their existing roles. The new results support a tighter probability bound under independent synthetic waits, with little observed benefit from changing the aggregate on this benchmark. They reinforce the distinction between simulation work and elapsed runtime. The new data provide exploratory stress and target sensitivity, including QBR's higher Wilson attainment under two stresses and the progressive-evaluation wall-time cost. These results do not create an independent confirmatory holdout or justify recommending a different default. Battery reserves, nonlinear charging, endogenous queues, resequencing and real-time recourse remain deferred.

The source changes are limited to the optional competitive-search mode, the screening/math audit, the Prompt 10 runner, analysis, verification and tests, plus the registered protocol and result files. Exact commands and storage paths are in the [handoff](../results/prompt10/PROMPT10_HANDOFF.md). No publication or push was authorized for this extension.
