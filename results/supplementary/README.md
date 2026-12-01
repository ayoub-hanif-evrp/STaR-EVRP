# STaR-EVRP curated supplementary package (Prompt 11)

Four supplementary figures (**S1–S4**) and curated tables rebuilt from archived Prompt 10 evidence.
No new optimization runs. Main conference exhibits remain under `results/conference/`.

| Figure | Description |
| --- | --- |
| S1 | Holdout charging-repair map (input-rule R2 example + reference C1 extract) |
| S2 | Fixed-plan robustness (e4) |
| S3 | Target/budget/sample sensitivity |
| S4 | Development simulation work vs wall time (e5) |

Archive: `star-research-archive-v1` · `1ad987a328679263e5d8ba40330ffe1a11409db1` · freeze `c657aa69d55178c85b4759475933b36d1bcc2181`.

Full raw checkpoints: `results/prompt10/` and tag `star-research-archive-v1`.

## Rebuild

```powershell
$env:OPENBLAS_NUM_THREADS='1'; $env:OMP_NUM_THREADS='1'; $env:MKL_NUM_THREADS='1'
python -B scripts/build_supplementary_exhibits.py build --output results/supplementary
```

Does **not** write into `results/conference/`.
