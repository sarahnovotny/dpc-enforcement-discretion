# Design: H2 companion table — ctl2 (DPC capacity) coefficients from the Spec-B fits

**Date:** 2026-07-06
**Session:** `thesis_h2-companion-table`
**Status:** ACTIVE
**Purpose:** HANDOFF Day-1 item 1 (deferred from the 2026-07-05 session close by explicit decision). The three-spec results grid stores only the headline-IV coefficient per row; the H2 conditional-null signature (β_footprint ≈ 0 ∧ β_capacity > 0) additionally needs **ctl2's coefficient from the Spec-B fits**. This spec adds a companion table reporting it — a deterministic re-run with an extended row writer (seed 20260704), **no re-estimation of anything else and no change to any existing output byte**.

**Parent spec:** `2026-07-04-three-spec-analysis-design.md` (all constraints carry over unchanged: FE-B refuses to run per entry 49.1; ctl2 never co-enters with year FE; panel frozen at entry-49 state; DV2 in EUR millions per §4).

**Decisions taken with Sarah (AskUserQuestion, 2026-07-06):**

1. **ctl2 inference — score-WCB, both weights.** The capacity half of the H2 signature carries the same inference standard as every headline coefficient: score wild-cluster bootstrap p (Webb + Rademacher, seed 20260704, reps 9999) in the PPML (pooled-B) cells, via the existing `score_wcb_pvalue` (which already accepts any coefficient name — no new estimation machinery). RE/GEE cells keep the analytic Mancl–DeRouen bias-reduced sandwich p, exactly as they do for headline IVs (reps=0 stamped). Every companion row carries a stamped caveat that ctl2 is **year-level (8 distinct values)**, so firm-clustered inference on it is generous under either method.
2. **Cell scope — all variant-B cells.** One mechanical rule, no cherry-picking: every variant-B cell in the existing grid gets a companion row — primary pooled-B and re-B (2 DVs × 6 IVs = 24), R3 GDP-denominator pooled-B (2), R5 press-excluded ctl1 (2), R6 combined-sample B (4, case-control caveat carried over), R9 headcount-swap (2 — the robustness check on the capacity coefficient's own operationalization). **34 companion rows.** *(Amended 2026-07-06 during Task 3: the original itemization said 32, omitting R3's two pooled-B cells; the pre-registered mechanical rule — every variant-B cell — governs, so R3's B cells are in and the count is 34.)*
3. **Approach (design approval, this session):** companion collection inside `_run_cell` (the fit is already in hand there), emitting to a separate row list; **two new output files**; the three existing outputs regenerate **byte-identical** — that identity is the regression check that nothing else moved (the same verification channel entry 51 used).

---

## 1. What the companion table answers

H2 (capacity-binding conditional null, PROCESS_LOG entry 29) predicts the joint signature **β_footprint ≈ 0 ∧ β_capacity > 0** in the Spec-B (direct-effect) fits. The first run established the footprint half (iv2 precisely ≈ 0 on DV1). The capacity half is currently unreadable: `result_row` records only the headline-IV coefficient. The companion table reports, per Spec-B fit, the ctl2 coefficient with honest inference **alongside the headline-IV coefficient from the same fit**, so each row displays the joint signature directly.

## 2. Companion row schema

One row per variant-B cell, keyed 1:1 to the main grid: **`run_id` is reused verbatim from the source cell** (e.g. `primary.dv1.iv2.pooled.B`, `r9.dv1.iv2.pooled.B`) — a join key into `three_spec_results.csv`, in a separate file so the main grid's schema and bytes are untouched.

| Column | Content |
|---|---|
| `run_id`, `dv`, `iv`, `spec`, `variant`, `sample`, `estimator` | copied from the source cell |
| `ctl2_col` | the capacity regressor in this fit: `log_ctl2_budget`, or `log_ctl2_headcount` (R9) |
| `ctl2_coef`, `ctl2_se_cluster` | from the same fitted model as the main row |
| `ctl2_p_wcb_webb`, `ctl2_p_wcb_rademacher` | score-WCB (PPML cells); analytic Mancl–DeRouen in both columns (GEE cells, reps=0) |
| `iv_col`, `iv_coef`, `iv_p_wcb_webb` | headline-IV read from the same fit (full headline inference lives in the main grid; Webb p repeated here for joint-signature readability) |
| `nobs`, `retained_firms`, `n_clusters`, `wcb_clusters`, `reps`, `seed` | honest-inference stamps, same conventions as the main grid |
| `notes` | year-level ctl2 caveat (on every estimable companion row) + source-cell caveats carried over (R6 case-control; ctl1 press); a `not_estimable` companion row's notes instead name the exception, per the policy below |

No 80% CIs for ctl2: the divergence rule compares pooled vs firm-FE, and firm-FE Spec B refuses to run (entry 49.1) — there is no FE counterpart to diverge from.

**not_estimable policy:** a source B cell that is not numerically estimable yields a `not_estimable` companion row (same `run_id`, exception named in notes) — the companion grid completes, nothing is silently skipped. (Post-rescale, the 3 remaining not_estimable cells are 4-cluster FE cells, all variant A, so all 34 companion cells are expected estimable on the real panel — the policy exists so that expectation is checked, not assumed.)

## 3. Implementation (minimal diff)

- **Module `scripts/ie_three_spec.py`:**
  - New formatter `h2_companion_row(fit, ...)`. Locates the capacity regressor by the `log_ctl2_` prefix in `fit.design.X.columns`; raises `DesignConstraintError` unless **exactly one** such column is present (fail-loud; catches R9's headcount column automatically and refuses any malformed design).
  - New `CAVEATS["ctl2_year_level"]` text: ctl2 is year-level (8 distinct values shared by all firms); firm-clustered inference on it is generous; H2's capacity read identifies in pooled/RE only (entry 49.1).
  - New writer `write_h2_companion_md(rows, path)` — a separate small writer (not a change to `write_markdown_tables`, whose signature and column list stay frozen) with a preamble stating the H2 conditional-null signature, the year-level caveat, and the seed/reps line; same dv × iv grouping and `tabulate` github format as the main grid.
  - **`result_row`, `_ROW_KEYS`, and `write_markdown_tables`'s column list are untouched** — the main grid's schema cannot drift.
- **Driver `scripts/run_three_spec_analysis.py`:**
  - `_run_cell` gains companion emission when `variant == "B"`: PPML → two extra `score_wcb_pvalue` calls on the ctl2 column (Webb + Rademacher, same seed/reps as the cell); GEE → analytic Mancl–DeRouen from the fit in hand. Returns the companion row alongside the existing return values.
  - `_run_cell_safe` maps a numerically-failed B cell to a `not_estimable` companion row (same policy split as the main grid: `DesignConstraintError` still crashes).
  - `run_primary` / `run_robustness` collect companion rows from the variant-B call sites (primary pooled-B/re-B, R5, R6-B, R9) and return them alongside the existing row lists; `main()` writes the two new files.
- **No changes** to `build_design`, `fit_model`, the WCB implementations, guards, or any collector/panel code.

## 4. Outputs

| File | Status |
|---|---|
| `outputs/ie/three_spec_h2_companion.md` | **new** — companion table grouped dv × iv, preamble as §3 |
| `outputs/ie/three_spec_h2_companion.csv` | **new** — machine-readable companion grid |
| `outputs/ie/three_spec_primary.md` | regenerated **byte-identical** |
| `outputs/ie/three_spec_robustness.md` | regenerated **byte-identical** |
| `outputs/ie/three_spec_results.csv` | regenerated **byte-identical** |

The known `wcb_clusters` "nan" rendering carries into the new markdown file deliberately (consistent with the grid); it is on the cosmetic backlog to be fixed in both places together in a later cosmetics-only pass.

## 5. Verification

1. **Byte-identity:** full-reps driver re-run; `git status` / `git diff` show the three existing outputs unchanged and only the two new files added.
2. **pytest:** existing 135 tests green, plus new tests:
   - companion row emitted for every estimable variant-B cell and **only** B cells (fixture panel);
   - `ctl2_coef` / `ctl2_se_cluster` equal the fitted model's `params` / `bse` for the located ctl2 column;
   - companion `iv_coef` equals the main row's `coef` for the same `run_id` (cross-file consistency);
   - `DesignConstraintError` when a B design lacks exactly one `log_ctl2_*` column;
   - determinism: two runs on the fixture produce identical companion rows;
   - R9 companion row reports `ctl2_col == "log_ctl2_headcount"`.
3. **Determinism stamp:** seed 20260704, reps printed per row, as elsewhere.

## 6. Workflow

Branch `thesis/h2-companion-table`; agentic-workflow execution (implement → per-change review → full-reps run → byte-identity + pytest verification), per project convention: **explicit git paths only — never `git add -A`**. At close: PROCESS_LOG entry 52, HANDOFF refresh (Day-1 item 1 done), REPRODUCE.md Stage 16 extended to name the two new outputs.

## Out of scope

- All cosmetic-backlog items (R8 legend N, `wcb_clusters` "nan" rendering, `match=` on guard tests, toy_panel `iv2_gdp` column, prior collector backlog).
- Any panel regeneration or new estimation methods; the panel stays frozen at the entry-49 state.
- H2 interpretation prose (results chapter / supervisor brief — separate deliverables; this table feeds them).
- Notebook mirror (still deferred per parent-spec decision 4).
