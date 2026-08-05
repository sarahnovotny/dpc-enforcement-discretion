# Design: Three-spec analysis — pooled / firm-FE+year-FE / RE, PPML primary, wild-cluster bootstrap

**Date:** 2026-07-04
**Session:** `thesis_three-spec-analysis`
**Status:** ACTIVE
**Purpose:** Run the dissertation's committed three-specification analysis (HANDOFF next-action #1; design spec §5 of `2026-05-03-thesis-ie-pivot-design.md`) on `data/ie/processed/combined_panel.csv` (136 × 37, entry 49 state, 85/85 tests green): Spec A (total effect, H1) and Spec B (direct effect, H2 conditional null) across pooled / firm-FE+year-FE / RE, PPML primary, wild-cluster-bootstrap inference (MacKinnon-Webb 2018), plus the committed robustness ladder.

**Decisions taken with Sarah (AskUserQuestion, 2026-07-04):**

1. **Cohort role — both samples, split roles.** Headline results on the Big-Tech-only sample (104 rows); the combined 136-row sample runs once as a clearly-labelled sensitivity where ctl3 identifies and ctl1 is omitted. Keeps the Draft-1 lean (Ch A §5(a): cohort out of the primary pooled spec, avoiding the case-control-on-DV critique of peer-review Major #2) while using the cohort inferentially exactly once, respecting the entry-49 ctl1×ctl3 constraint.
2. **Divergence protocol — 80% CI-overlap rule (pre-registered here, before any estimate is seen).** If the pooled and firm-FE estimates for a headline coefficient disagree in sign, compare their 80% wild-cluster-bootstrap CIs: if the CIs overlap, the H1 test is declared **uninformative** for that DV — neither spec is picked as a winner. Resolves peer-review Major #3 at the Draft-1 lean (Ch A §5(b)); consistent with the no-Hausman-gate commitment.
3. **DV ladder — DV1+DV2 full treatment; DV3 exploratory-only.** DV1 (count) and DV2 (fine €) get the full three-spec × Spec A/B treatment. DV3 gets descriptive presentation plus at most one clearly-labelled exploratory pooled regression (11 timed observations cannot support FE). DV2_draft (N=3) and DV4 remain descriptive tables, as committed in entry 40.
4. **Architecture — tested module + driver + markdown outputs; notebook mirror deferred** to the thesis-writing stage (will read the same module; no duplicated logic).

---

## 1. Samples

| Sample | Rows | Role |
|---|---|---|
| Big-Tech-only (`sample == "bigtech"`) | 104 (13 firms × 2018–2025) | **All headline results** (Spec A and Spec B) |
| Combined (Big Tech + 4 controls) | 136 | **One labelled sensitivity run** — ctl3 in, ctl1 out |

- **LSA structure:** pooled/RE run on all 13 Big Tech firms with `ctl5_dpc_lsa_flag` as a control; the firm-FE reading identifies on the 9 IE-LSA firms; the 4 non-LSA firms (Amazon, Booking, Snap, Alibaba) function as the falsification group (design spec §5; PROCESS_LOG entry 28).
- **Case-control caveat:** every combined-sample table carries a stated caveat that the control cohort was partly selected on the DV (peer-review Major #2, 2026-05-04); the caveat text ships in the output markdown, not just in Ch B prose.

## 2. Specifications

Three specifications side-by-side, reported as interpretive alternatives (cross-firm vs within-firm), never collapsed into one preferred spec. No Hausman gate.

| Spec | Estimator (primary) | FE structure | Spec A (H1: total effect) | Spec B (H2: direct effect) |
|---|---|---|---|---|
| Pooled | PPML | none | IV + ctl5 | IV + ctl5 + ctl2 + ctl1 |
| Firm-FE | PPML | firm + year FE | IV only (ctl5 absorbed by firm FE; ctl2 collinear with year FE) | **not run** — H2 is read in pooled/RE (entry 49.1 analytic note) |
| RE | Poisson GEE, exchangeable working correlation (population-averaged; documented as such) | none (random intercept via working correlation) | as pooled | as pooled |

### 2c. Year FE vs ctl2 in the A/B decomposition (resolved this session)

ctl2 (DPC capacity) is year-level and perfectly collinear with year FE. Spec B's H2 signature (β_footprint ≈ 0 ∧ β_capacity > 0) requires ctl2 to be estimable, so Spec B pooled/RE cannot contain year FE. To keep the decomposition β_total − β_direct clean (difference attributable to the control set only, not to a change in FE structure):

- **Pooled and RE run WITHOUT year FE in both Spec A and Spec B.**
- **The firm-FE spec keeps year FE and runs Spec A only.**
- A Spec-A-pooled-**with**-year-FE variant is robustness item R7.

### 2d. FE-PPML attrition (stated up front, owned in Ch B)

Only 8 of 104 Big Tech firm-years have dv1 > 0, across 4 firms. Firm-FE PPML mechanically drops all-zero firms, so the firm-FE estimate identifies from ~4 firms' within-variation. This is inherent to studying rare enforcement events, not a defect. Every results table reports **N and retained-firm count**; pooled/RE are the better-powered readings (and the only place H2 is testable).

**Attrition scope + FE bootstrap design (clarified 2026-07-05, final review):** all-zero-firm attrition is a Poisson-family separation necessity and applies to FE **PPML/NB only**; FE **OLS log(1+y) retains all-zero firms** — their zeros are informative in OLS, and dropping them flips the R1 FE coefficient's sign. For FE-PPML cells the score-WCB runs on the **pre-attrition** design: dropped firms' score contributions are ≈0 (trimmed/untrimmed coefficients agree to ~1e-11) and the trimmed restricted fit is numerically infeasible. The outputs stamp the bootstrap's cluster count (`wcb_clusters`) separately from the fit's retained-firm count so the two are never conflated.

## 3. Estimators and inference

- **PPML primary** for DV1 and DV2 (Poisson QMLE: consistent for counts and continuous non-negative outcomes with mass at zero; Silva & Tenreyro 2006; committed PROCESS_LOG entry 26). statsmodels GLM/Poisson; firm/year FE via dummies (13 firms, 8 years — dummy count is trivial at this N).
- **Wild-cluster bootstrap** clustered on firm, **Rademacher and Webb 6-point weights both reported** (MacKinnon-Webb 2018; entry 26). Seeded, deterministic, reps ≥ 9,999; seed and reps printed in every table.
  - **OLS specs:** `wildboottest` package (new venv dependency; REPRODUCE Stage 16).
  - **PPML specs (pooled + firm-FE):** `wildboottest` does not cover nonlinear estimators. The module implements the **score wild-cluster bootstrap** (Kline & Santos 2012): cluster-level score contributions at the restricted QMLE estimate, resampled with Rademacher/Webb weights, studentized. Unit-tested on a synthetic DGP and **cross-validated against `wildboottest` on an OLS case** (agreement in reject/not-reject at strong effects; |Δp| ≤ 0.15 under a true null — the two bootstrap flavours are not numerically identical).
  - **RE/GEE spec (resolved at plan-writing):** GEE does not expose per-cluster scores for a clean score-WCB; inference uses the **Mancl–DeRouen (2001) bias-reduced sandwich** (statsmodels `cov_type="bias_reduced"`), which is purpose-built for small cluster counts. The divergence rule (decision 2) compares pooled vs firm-FE, both of which carry score-WCB, so the rule is unaffected.
- **80% WCB CIs** computed for the divergence rule (decision 2).
- **Cluster counts:** 13 (Big-Tech sample) / 17 (combined) — both far below asymptotic comfort; the bootstrap is the committed remedy and the limitation is still acknowledged (design spec §5).

## 4. Variables

- **Headline IV: IV2** (`iv2_receipts_over_gnistar`, modified GNI\* denominator — entry 36 primary).
- **Parallel one-IV-at-a-time columns:** log(IV1), IV3, IV4, IV5, wedge (`wedge_rev_per_emp`). No all-IVs-jointly model — 8 nonzero DV1 outcomes cannot support it and the footprint measures are collinear.
- **Controls:** per §2 table. ctl3 enters only the combined-sample sensitivity (constant 1.0 within Big Tech — entry 49.2). ctl1 enters only Big-Tech-sample Spec B (Big-Tech-only coverage — entry 49.3), as log(ctl1_global_size).
- **ctl3 contrast encoding (clarified 2026-07-05, final review):** the panel stores ctl3 as per-decision OSS shares, defined only in enforced firm-years (NaN elsewhere). Entering it raw would listwise-select the combined-B estimation sample on the DV (only enforced firm-years survive). Per entry 49.2's committed reading — ctl3 identifies as the **Big-Tech-vs-control contrast**, not within-panel variation — combined-B designs enter ctl3 with NaN filled to the cohort value (1.0 Big Tech / 0.0 controls; identical to every observed value where defined).
- **ctl2 operationalization (resolved at plan-writing):** the panel carries two collinear year-level capacity columns; Spec B uses **log(ctl2_dpc_budget)** as the capacity regressor (funding is the statutory capacity lever; headcount follows budget). A headcount-swap variant is robustness **R9**.
- **DV2 unit (decided with Sarah 2026-07-05, after the first full run):** DV2 enters every model in **EUR millions** (`dv2_fine_amount × 1e-6`). The first run at raw EUR scale was numerically infeasible for 19/30 primary dv2 PPML cells (IRLS overflow on a heavy-tailed outcome spanning 0 to 1.2e9 with 8 nonzero observations); PPML slope coefficients and the studentized score-WCB statistic are **exactly invariant to y-scaling**, so the unit change alters the estimand in no way — it is a numerical-stability parameterization, not a robustness variant, and therefore replaces the unit throughout rather than duplicating rows as a separate rung. The OLS log(1+y) sensitivity (R1) is unit-dependent by construction (Chen & Roth 2024 — the reason it is already demoted to sensitivity); its dv2 rows are interpreted at the EUR-millions unit. Exact invariance holds for the coefficients (verified ~1e-12 relative on every previously-estimable cell); standard errors and bootstrap p-values of a handful of previously-estimable dv2 cells moved slightly because their raw-EUR fits were numerically fragile (the same IRLS-conditioning pathology that made other cells infeasible) — no verdict changes. Descriptive tables report `dv2_fine_amount` in raw EUR as stored in the panel, labelled as such. **SUPERSEDES** the raw-EUR dv2 rows and dv2 verdicts of the first committed run (entry 50.5 mechanical record; preserved in git history at `76fd24a`).
- **Known holes (documented in outputs, not imputed):** iv2 missing all 2025 rows (CSO GNI\*/GDP unpublished); iv1 67/104; ctl1 97/104 (84 filing / 13 press); meta-2023 dv1 = 4 is post-split — count-DV results are not comparable to any pre-split exploratory run (entry 46; cite in Ch B).

## 5. Robustness ladder (all committed items; no new decisions)

| # | Run | Anchor |
|---|---|---|
| R1 | OLS log(1+y), WCB via `wildboottest` | functional-form sensitivity (entry 26) |
| R2 | Negative binomial | overdispersion (EU-27 χ²/df ≈ 25.5 precedent) |
| R3 | IV2_gdp denominator variant | entry 36 dual denominator |
| R4 | Exclude-Apple re-run of IV1/IV2-sensitive specs | entry 48 (consolidated-scope iv2; "exclude Apple", not "exclude AOI") |
| R5 | Press-excluded ctl1 (84 filing rows only) | entry 49.3 (xcorp-2023 two-hop; roadget caveat) |
| R6 | Combined-sample sensitivity (ctl3 in, ctl1 out) | decision 1; entry 49 constraint |
| R7 | Spec-A pooled + year FE variant | §2c |
| R8 | DV3 exploratory pooled OLS — log(dv3_proc_days) on IV2, no FE, N=11, labelled exploratory + DV2_draft and DV4 descriptive tables | decision 3; entry 40 |
| R9 | Spec B with ctl2 = log(headcount) in place of log(budget) | §4 ctl2 operationalization |

*Amendment 2026-07-06 (entry 53.2): R8's effective N is 7 after the iv2-missing listwise drop (the "N=11" above counted timed firm-years before that drop), and its p-value is suppressed in the outputs — analytic cluster-robust inference at G=4 is not meaningful. Coef + cluster SE remain reported; descriptive only.*

## 6. Pipeline

- **Module `scripts/ie_three_spec.py`** — spec builders (design matrix construction per §2 with fail-loud guards), estimator wrappers (PPML, OLS log(1+y), NB, Poisson GEE), score-WCB + `wildboottest` adapter, table formatters.
- **Driver `scripts/run_three_spec_analysis.py`** — reads `combined_panel.csv`, runs the primary grid + robustness ladder, writes:
  - `outputs/ie/three_spec_primary.md` — headline tables (DV1, DV2 × three specs × Spec A/B), WCB p-values both weight types, N + retained firms, divergence-rule verdicts,
  - `outputs/ie/three_spec_robustness.md` — R1–R8,
  - `outputs/ie/three_spec_results.csv` — machine-readable full grid for the results chapter.
- **Fail-loud design-constraint guards (tested):** ctl1 and ctl3 never co-enter; ctl2 never co-enters with year FE; combined-sample runs never include ctl1; firm-FE Spec B refuses to run; every table stamps N, retained firms, bootstrap reps, seed, weight type.
- **Real-panel estimability policy (added 2026-07-05, Task 6→7 boundary):** the real panel is unbalanced (iv1 67/104, iv2 65/104, dv1 nonzero 8/104), so some grid cells are not estimable. Two responses, both visible: (1) firm/year FE dummies are constructed on the **post-listwise-deletion estimation sample** — a dummy for a year or firm absent from the sample is not part of the design (reference-category logic); only dummy columns are ever pruned this way, never substantive regressors. (2) A cell whose estimation still fails numerically (LinAlgError, statsmodels convergence/separation errors) is reported as a **`not_estimable` row** in the outputs, with the exception named in `notes` — the grid completes, the failure is visible, nothing is silently skipped. `DesignConstraintError` is never caught: a design-constraint violation is a bug, not a data condition.
- Idempotent: re-running the driver regenerates identical outputs (seeded bootstrap).

## 7. Tests

pytest (extends the 85-test suite):

1. Guard-rail tests — each §6 constraint violation raises.
2. Score-WCB on a synthetic clustered DGP — p-value behaviour under null/alternative; OLS cross-validation against `wildboottest` to tolerance.
3. FE-attrition — synthetic all-zero firm is dropped and the retained-firm count reports it.
4. Spec-builder column sets — Spec A/B × sample produce exactly the §2 design matrices.
5. Driver smoke test on a fixture panel — outputs regenerate, deterministic under fixed seed.

## 8. Workflow

Branch `thesis/three-spec-analysis`; subagent-driven execution per project convention (explicit git paths only — never `git add -A`); per-task review + whole-branch final review; PROCESS_LOG entry 50 + HANDOFF refresh + REPRODUCE Stage 16 (venv gains `wildboottest`) at close.

## Out of scope

- iv6 (EU TR spend) — still unjoined; remains the only unjoined robustness IV (HANDOFF).
- Notebook mirror (`notebooks/ie_03_analysis.ipynb`) — deferred to thesis-writing stage (decision 4).
- Supervisor brief (HANDOFF next-action #2) — separate deliverable; this analysis will feed it.
- Any new data collection or panel regeneration — the panel is frozen at the entry-49 state for this analysis.
