| Method | Mean R (%) | Attained | Full return | Trials | Search draws | Wall (ms) |
| --- | --- | --- | --- | --- | --- | --- |
| CON | 80.97 | 1686/2321 | 3,391.25 | 1.00 | 0 | 0.22 |
| MWR | 95.29 | 2052/2321 | 3,133.83 | 62.11 | 0 | 27.39 |
| QBR | 95.21 | 2183/2321 | 3,135.71 | 62.12 | 0 | 27.45 |
| STaR | 97.31 | 2211/2321 | 3,135.83 | 62.67 | 13,024 | 29.69 |

Notes:
- Cohort: original holdout, 2,321 charging-exposed routes.
- Attained = routes meeting the one-sided 95% Wilson lower bound for the 95% reliability target.
- Full return = unconditional mean completion including late trajectories.
- Search draws = mean incremental stochastic search simulations (0 for CON/MWR/QBR).
- Source CSV: method_summary.csv in reproducibility/evidence/conference_inputs/.
