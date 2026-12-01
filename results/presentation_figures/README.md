# Presentation figures (Prompt 12)

Clean 16:9 conference-slide figures using verified holdout and development evidence.
Visible methods only: **CON**, **MWR**, **QBR**, **STaR**.

| File | Message |
| --- | --- |
| `figures/P1_main_comparison.*` | STaR has the highest nominal reliability |
| `figures/P2_robustness.*` | STaR keeps high reliability under wait stresses |
| `figures/P3_sensitivity.*` | Target and search-effort sensitivity |
| `figures/P4_computation.*` | Fewer simulations, no runtime speedup |
| `figures/backup_route_map.*` | Optional CON vs STaR charging illustration |

Notes: [`PRESENTATION_FIGURE_NOTES.md`](PRESENTATION_FIGURE_NOTES.md).

## Rebuild

```powershell
$env:OPENBLAS_NUM_THREADS='1'; $env:OMP_NUM_THREADS='1'; $env:MKL_NUM_THREADS='1'
python -B scripts/build_presentation_figures.py build --output results/presentation_figures
python -B -m pytest tests/test_presentation_figures.py -q
```

Does **not** write into `results/conference/`.
