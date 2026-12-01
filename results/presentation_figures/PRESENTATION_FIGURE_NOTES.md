# Presentation figure notes (Prompt 12)

Plain-language takeaways, exact values, cohorts, and technical definitions. Visible figures use only **CON**, **MWR**, **QBR**, and **STaR**.

## Shared legend

| Short name | Meaning |
| --- | --- |
| CON | Original route (no charging retuning) |
| MWR | Mean-wait repair |
| QBR | Quantile repair |
| STaR | Proposed Slack-Targeted Stochastic Charging Repair (default minimum screening) |

Holdout comparisons use **2,321** originally charging-exposed routes from 96 instances / 48 parents unless noted.

**Routes meeting the reliability target** means the one-sided 95% Wilson lower confidence bound on the route success proportion is at least the decision target (usually 0.95). This is not the same as mean reliability.

---

## P1 — Main comparison

**Takeaway:** STaR has the highest mean reliability and the most routes meeting the target under nominal conditions.

| Method | Mean reliability | Routes meeting target (of 2,321) |
| --- | ---: | ---: |
| CON | 80.97% | 1,686 |
| MWR | 95.29% | 2,052 |
| QBR | 95.21% | 2,183 |
| STaR | 97.31% | 2,211 |

Source: `results/conference/data/inputs/method_summary.csv`.

The dashed 95% line is an **individual-route** decision target, not a guarantee about the group mean.

---

## P2 — Robustness

**Takeaway:** STaR keeps the highest mean reliability under four synthetic waiting-time settings on **fixed** saved plans.

Plain labels on the figure map to:

| Figure label | Internal key | Definition |
| --- | --- | --- |
| Normal conditions | `nominal` | Original wait law |
| Longer waits | `scale125` | Wait scale × 1.25 |
| More variable waits | `sigma125` | Lognormal log-scale SD × 1.25 |
| Correlated waits | `copula035` | Gaussian copula correlation 0.35 |

**Attainment trade-off (not claimed as STaR dominance on every metric):**

| Condition | QBR routes meeting target | STaR routes meeting target |
| --- | ---: | ---: |
| Longer waits | 2,120 | 2,112 |
| More variable waits | 2,159 | 2,150 |

Source: `results/prompt10/tables/e4_summary.csv`. These are fixed-plan synthetic stresses, not real-world queue validation.

---

## P3 — Sensitivity and search effort

**Panel A:** Observed mean reliability vs search targets 90% / 95% / 99% for **STaR** and **QBR**. CON and MWR use fixed plans across targets (nominal reliabilities 80.97% and 95.29%); omitted from the focused panel for clarity.

| Target | QBR mean R | STaR mean R |
| --- | ---: | ---: |
| 0.90 | 95.47% | 97.23% |
| 0.95 | 95.21% | 97.31% |
| 0.99 | 94.53% | 97.38% |

**Panel B:** Three discrete archived STaR settings (no trendline):

| Setting | Mean R | Mean search simulations |
| --- | ---: | ---: |
| 24 candidate limit (`c24`) | 95.818% | ≈ 5,381 |
| 64 candidate limit, default (`c64`) | 97.314% | ≈ 13,024 |
| 8,192 simulation limit / 128 candidates (`s8192`) | 97.669% | ≈ 8,024 |

The last setting is **not** simply a larger budget: candidate and simulation caps both differ. Alternate seed and development sample-size diagnostics remain off-figure (see Prompt 10 report).

Sources: `e2_summary.csv`, `e3_summary.csv`.

---

## P4 — Computational trade-off

**Takeaway:** Early stopping of candidate evaluation reduces simulation work but does **not** reduce elapsed search time on this implementation/hardware.

Cohort: development panel, **570 routes × 3 serial repeats**.

| STaR setting | Mean search simulations | Median search time |
| --- | ---: | ---: |
| Early stopping (default progressive evaluation) | ≈ 13,275 | 18.50 ms |
| Full candidate evaluation | ≈ 18,515 | 17.37 ms |

Both settings returned identical plans and scores. The paired mean of route-level median time differences (early − full) is **+1.397 ms [1.261, 1.530]**; do not confuse with the difference of pooled medians.

Source: `results/prompt10/tables/e5_summary.csv`, `paired_effects.csv`.

---

## Backup route map (optional)

Illustrative, **outcome-selected** example `C1_10_3` / `A` / route **106** from the conference package. CON reliability 30.63% vs STaR 100.00% on the same archived validation tape; 100% is an observed estimate, not certainty. Synthetic benchmark coordinates, not a street map.

Source: `results/conference/data/inputs/fig01_*`.

The complex R2 multi-station map from Prompt 11 is **not** used in the presentation package (too dense for slides).
