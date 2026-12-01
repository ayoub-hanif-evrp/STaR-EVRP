# Computational environment

## Prompt 10 evidence (recorded run)

Recorded from `results/prompt10/manifest.json` and bundle contexts (serial verification panel may differ):

| Item | Value |
| --- | --- |
| Host | Intel Core i7-13700 class, 16 physical / 24 logical cores |
| RAM | ~16.85 GB reported |
| OS | Windows 11 (10.0.26200) |
| Python | 3.12.10 |
| NumPy / SciPy / Matplotlib | 2.5.3 / 1.18.1 / 3.11.2 |
| Parallel experiments | Up to 6 workers (see stage logs) |
| Numerical threads | `OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1`, `MKL_NUM_THREADS=1` |

## Prompt 11 verification (this consolidation)

Re-run builds and tests with the same single-thread numerics environment. Current verification uses the checkout on branch `research/prompt11-consolidation`; record `git rev-parse HEAD` in `results/supplementary/manifest.json` after rebuild.

## Main conference package (Prompt 09)

Six-worker Phase 5/6 context is archived at `star-research-archive-v1`. Active rebuild uses extracted inputs only; see `docs/ARCHIVE_AND_REPRODUCTION.md`.