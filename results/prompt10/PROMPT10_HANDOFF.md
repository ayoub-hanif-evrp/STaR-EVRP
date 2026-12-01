
# Prompt 10 supplementary evidence handoff

The original minimum-screening STaR remains the conference method. The registered 0.95/c64 holdout comparison found identical product/minimum plans and validation outcomes, 5.57 fewer draws per route, and no established elapsed-time advantage. The product is a valid upper bound under independent visits. Its finite-tape filter occasionally rejected candidates that met the empirical target. All new comparisons are exploratory.

## Evidence map

| Item | Location |
| --- | --- |
| Final report and quantitative interpretation | `docs/PROMPT10_FINAL_REPORT.md` |
| Pre-outcome choices and stopping rules | `docs/PROMPT10_EXPERIMENT_PROTOCOL.md`, `checks/registered_holdout.json` |
| Coverage and provenance | `tables/coverage.csv`, `archive_inventory.csv`, `tables/provenance.csv` |
| Per-case raw observations and explicit selected plans | `raw/<stage>/<parent>__<variant>.json.gz`, with plan digests in each metric row |
| Main screening results and negative cases | `tables/e1_summary.csv`, `tables/diagnostic_rejections.csv`, `tables/attainment_transitions.csv`, `tables/holdout_strata.csv` |
| Sensitivity and timing | `tables/e2_summary.csv`, `tables/e3_summary.csv`, `tables/sample_summary.csv`, `tables/e4_summary.csv`, `tables/e5_summary.csv` |
| Intervals and repeat audit | `tables/paired_effects.csv`, `tables/prefix_fixed_work_parity.csv` |
| Checks and packages | `checks/reconciliation.json`, `manifest.json`, `checksums.sha256`, `STaR_EVRP_PROMPT10_SUPPLEMENT.zip` |

The ZIP carries the reports, tables, figures, tests, source snapshots and checksum list. Raw bundles remain in the local experimental Git branch. Their hashes resolve from the ZIP's manifest. The detached ZIP receipt is `checks/package.json`.

## Definitions

Holdout tables use 2,321 exposed routes in 96 instances from 48 parents. Development uses 570 exposed routes in 24 instances from 12 parents. Counts in E5's fresh rows are over three repeats per route and method. Paired E5 effects use route medians across the repeats. Full return is unconditional depot-return time in native benchmark units. Reliability is the joint deadline success proportion. Point attainment and one-sided Wilson attainment use the row's target. Effects are challenger minus reference. Qualitative differences are exploratory, and the 95% intervals are pointwise parent-cluster intervals conditional on the simulation estimates.

Search draws count incremental scenario evaluations and exclude independent validation and offline candidate audits. Elapsed milliseconds are optimizer wall time. Distinct archived and current runs have separate provenance and do not support paired speed inference. STaR-MIN is the original default. STaR-PROD changes the analytical aggregate. STaR-NAS is archived screen off, and NPP disables the progressive prefix.

## Supplementary figure captions

- **FigS01.** Mean independent validation reliability by search target at c64. CON and MWR use fixed plans. Quantile repair and the STaR modes were reoptimized. The MIN and PROD curves nearly coincide. [Target table](tables/e2_summary.csv)
- **FigS02.** Wilson-attained route counts at the original 0.95 target under nominal and three synthetic fixed-plan wait laws. Every method has 2,321 exposed routes per condition. The two STaR mode curves coincide. [Stress table](tables/e4_summary.csv)
- **FigS03.** Each marker shows mean validation reliability and mean incremental work at one discrete c64/c24/s8192/c64-seed2 profile. MIN is hollow and PROD is filled. The closely coincident 64-trial marks use the original and alternate seed. [Budget table](tables/e3_summary.csv)
- **FigS04.** Route-weighted product-minus-minimum reliability with 9,999 bootstrap resamples within family. Parent blocks preserve variants and routes. Development and holdout results stay separate. Identical records collapse their intervals to zero at the observed tape. [Paired effects](tables/paired_effects.csv)
- **FigS05.** Mean search draws and median search wall time across the three serial repetitions on each of 570 development routes. Loading, plan audit and independent validation are outside this timer. [Timing table](tables/e5_summary.csv)

## Reproduction

Use the experimental branch and its editable installation. The research tag already exists locally. If the detached archive has not been created, use the command below from the experimental checkout. It reads the original datasets and evidence from the detached directory.

```powershell
$archive = Join-Path ([IO.Path]::GetTempPath()) 'star_evrp_prompt10_archive_1ad987a'
git worktree add --detach $archive star-research-archive-v1
python -m pip install -e .
python -B scripts/analyze_prompt10.py --archive $archive --output results/prompt10_rebuild
python -B scripts/verify_prompt10.py --archive $archive --rebuild results/prompt10_rebuild
```

A fresh computational rerun uses a separate output. Resume any interrupted stage with the same options and worker count. A fully fresh rerun may measure different wall times. The existing sealed production checkpoints remain the evidence for this report.

```powershell
$rerun = 'results/prompt10_rerun'
New-Item -ItemType Directory -Path "$rerun/checks"
Copy-Item results/prompt10/checks/preflight.json "$rerun/checks/preflight.json"
foreach ($stage in @('smoke','e1dev','register','e1','e2','e3','sample','e4','e5')) {
    python -B scripts/run_prompt10_experiments.py $stage --archive $archive --output $rerun
    if ($LASTEXITCODE -ne 0) { throw "Incomplete stage $stage" }
}
python -B scripts/analyze_prompt10.py --archive $archive --input $rerun --output $rerun
```

The runner exposes repeatable `--method`, `--profile` and `--target` filters. `scripts/run_prompt10_filtered.py` prepares seal-verified prerequisite copies before forwarding a dependent-stage filter. Filtered output is a separate diagnostic namespace and cannot be summarized as a complete production cohort. The full test, proof and packaging commands are in [commands.txt](commands.txt).
