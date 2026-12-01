# Prompt 11 final report — consolidation and publication figures

Branch: `research/prompt11-consolidation` (working tree; commit hash recorded in `results/supplementary/manifest.json` after the consolidation commit).  
Baseline HEAD at start: `b7705f1175316ad5b6b2dca41da73c729f19f7cd` (also Prompt 10 evidence).  
Pre–Prompt-10 conference polish: `3d2062f0b013d667a2a48f9c1a193360c537da5d`.

## Work completed

1. **Preservation.** Hashed all 64 `results/conference/` files before edits (`results/_p11_scratch/conference_hashes_pre.json`). Digest set unchanged after the task (`results/supplementary/checks/conference_preservation.json`).
2. **Prompt 10 archive.** Created local annotated tag `star-prompt10-evidence-v1` → `b7705f1…`. Detached worktree recovery verified (`manifest.json`, `checksums.sha256`, 462 raw checkpoints). Tag is local until pushed; not claimed as remote backup.
3. **Curated package.** Built `results/supplementary/` with S1–S4 (PNG/PDF/SVG + JSON), six tables, `map_data/`, checks, manifest, compact ZIP (no raw checkpoints).
4. **Figures.** Redesigned for conference visual system; fixed multi-station map labels, target/Wilson split, seed marker overlap, and progressive wall-time sign convention.
5. **Metadata.** `CITATION.cff`; `docs/LICENSE_DECISION.md` (license **pending**); `docs/COMPUTATIONAL_ENVIRONMENT.md`; README + archive docs updated.
6. **Tests.** Focused supplementary+conference: **14 passed**. Full suite: **111 passed**.

## Before / after footprint (reference)

| Metric | Pre–Prompt 10 (`3d2062f`) | Prompt 10 (`b7705f1`) | Prompt 11 active |
| --- | --- | --- | --- |
| Tracked delta | — | +576 paths, ~46 MB new blobs (prior audit) | New untracked supplementary + docs/modules (no conference overwrite) |
| Active conference files | 64 | 64 | 64 (byte-preserved) |
| Active Prompt 10 files | — | 563 | 563 retained (cleanup pending remote archive) |

## Archive recovery

```powershell
git worktree add --detach ../STaR-EVRP-prompt10-evidence star-prompt10-evidence-v1
git worktree add --detach ../STaR-EVRP-research-archive star-research-archive-v1
git worktree add --detach ../STaR-EVRP-freeze star-phase3-freeze-v1
```

## Map selection (G4)

- **Rule (frozen before render):** lexicographically first `(parent, variant, route)` among holdout R2/RC2 routes with ≥3 original charging visits and an e2 CON/STaR bundle. No outcome filtering.
- **Chosen:** `R2_10_2` / `A` / route `1` (3 visits, 56 customers).
- **Observed:** CON R=9.64% (964/10,000); STaR R=31.53% (3,153/10,000); neither Wilson-attains 0.95.
- **Geometry:** Same station IDs 1205, 1299, 1060; charges differ (notably 1060: 690.2 → 424.0). Replay via `validate_repair` + `physical_events`. Reference C1 map copied to `map_data/s1_reference_*`.

## Scientific findings (for a later manuscript revision)

- Keep **CON, MWR, QBR, STaR** as the main four-method display; original minimum-screening STaR remains the default.
- Product screening: identical 0.95/c64 plans/outcomes; −5.57 draws/route (0.043%); no established wall-time benefit (**TabS05**).
- Target sensitivity: raising the target can raise mean R while reducing Wilson attainments; CON/MWR plans fixed.
- Budget: c24 / c64 / s8192 are discrete limit profiles, not isolated causal effects; alternate seed nearly coincides with c64.
- Fixed-plan stress: STaR keeps higher mean reliability; QBR has slightly more Wilson attainments under scale and sigma stress.
- Progressive evaluation: 28.3% fewer draws on development, but paired median wall time **+1.397 ms [1.261, 1.530]** (progressive − full).

## Acceptance gates

| Gate | Status | Evidence |
| --- | --- | --- |
| G0 Preservation | **PASS** | Conference digest set match; freeze/archive tags untouched; manuscript not edited |
| G1 Archive | **PASS** (local) | `star-prompt10-evidence-v1` + worktree recovery; raw Prompt 10 left intact; cleanup of active raw copies **pending** durable remote backup |
| G2 Repository hygiene | **PASS** / license **BLOCKED** | CITATION.cff, README, environment docs; `LICENSE` pending `docs/LICENSE_DECISION.md` |
| G3 Scientific accuracy | **PASS** | `checks/reconciliation.json` anchors vs Prompt 10 CSVs; negative product result retained |
| G4 Map correctness | **PASS** | Selection log; physics replay; metrics CSV/JSON |
| G5 Visual quality | **PASS** | Manual inspection at 178 mm; `checks/visual_review.json`; contact sheet |
| G6 Reproducibility | **PASS** | Dual scratch rebuild in tests; ZIP extract check; pytest 111 passed |
| G7 Scope | **PASS** | No new optimization, model change, manuscript edit, history rewrite, or unauthorized release/push |

## Rebuild

```powershell
$env:OPENBLAS_NUM_THREADS='1'; $env:OMP_NUM_THREADS='1'; $env:MKL_NUM_THREADS='1'
python -B scripts/build_supplementary_exhibits.py build --output results/supplementary
python -B -m pytest -q
```

## Not run / deferred

- No new large-scale experiments or Monte Carlo regeneration for figures.
- No manuscript (Word/LaTeX/PDF) edits.
- No GitHub release; no force-push; Prompt 10 / conference-candidate remote tags not published.
- `star-conference-candidate-v1` deferred until this consolidation is committed (tag would otherwise miss Prompt 11 artifacts).
- Root `LICENSE` deferred pending author approval.
- Active `results/prompt10/raw/` not deleted (local-only archive protection).

## Stop

Consolidation, metadata, curated figures/tables, archive tagging, and verification are complete. No further research phase introduced.
