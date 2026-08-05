# Review Major-Fixes Batch — Design Spec

**Date:** 2026-07-06
**Session:** `thesis_review-fixes`
**Status:** ACTIVE
**Source worklist:** `private_notes/peer_review_claude_2026-07-06.md` (adversarial review, entries 27–52; 12 Major / 16 Moderate / 8 Minor). Entry 53 closed the quick wins (Major 5, Moderate 19/28, parts of Majors 3/9, most Minors); this batch closes everything else that gates the results chapter.
**Predecessor specs:** `2026-07-04-three-spec-analysis-design.md` (grid architecture, unchanged), `2026-07-06-h2-companion-table-design.md` (companion, regenerated here).

## 0. Purpose and gate

HANDOFF (2026-07-06) gates the results chapter on at least Majors 1, 2, 11, 12. Sarah chose the **full sweep**: all open Majors + selected Moderate riders, one branch, three phases (data → estimation → prose), **one grid regeneration**. After this batch the results chapter drafts against numbers that have survived the adversarial review's whole worklist, not a subset.

**In scope:** Majors 1, 2, 3 (residuals), 4, 6, 7, 8, 9, 10, 11, 12; Moderates 13, 14, 15, 17, 18, 20, 21, 22, 23, 24, 25, 27; Minors 32, 33 (incidental riders of Major 4 — same code paths).

**Out of scope:** Moderate 26 (Ch B §2–§4 staleness pass — deferred to the drafting session); Moderate 16's open-inquiries table (its censoring *caveat* ships via the limitations block, §4e); the results chapter itself; the supervisor email (decoupled per D1).

## 1. Pre-registered decisions (all made with Sarah 2026-07-06, before any new estimate was seen)

| # | Decision | Choice |
|---|----------|--------|
| D1 | Supervisor email | Decoupled from the batch; Sarah reviews/sends on her own schedule; no batch task |
| D2 | H3 | **Descoped** to the EU-27 backdrop chapter; dated PROCESS_LOG entry; no firm-level interaction rung |
| D3 | LSA group | R10 confirmed-zero encoding becomes the **primary** encoding + prose reframe to "structural contrast" + **home-LSA placebo DV built** (rung R18) |
| D4 | Confirmatory cell | **dv1 × iv2, pooled-A.** All other cells labelled exploratory. Disclosure sentence (verbatim, ships in outputs + Ch A): "The confirmatory designation was made on 2026-07-06, after the entry-50–53 results had been seen but before the post-correction grid of this batch was run; all other cells are exploratory." |
| D5 | Moderate riders | Estimation riders (13, 14, 15, 17, 18, 20, 21, 25) + data-pull riders (22, 23) + citations (27) **in**; Ch B §2–§4 pass (26) **deferred** |
| D6 | Spec structure | One spec + one plan, phase-gated; invariant guards instead of contingent expected values (the entry-50 "design guards" pattern) |
| D7 | Lag structure | iv4/iv5 at **t−1** (R16) plus iv4/iv5 at **t+1** as a direction diagnostic (R17); footprint IVs not lagged (slow-moving; would only grow the test family) |

Pre-registered interpretation rules (fixed now so the re-run cannot tempt post-hoc readings):

- **Equivalence region (Major 1):** "β_footprint ≈ 0" is certified only if the 80% score-WCB CI for the rate ratio per SD of the regressor lies within **[0.80, 1.25]**. If the achieved CI exceeds the region, the H1 verdict is stated as **"underpowered null"** and H2's first conjunct is **not certified**.
- **Trend-falsification rule (Major 2):** if the linear-year-index refit (R11) reproduces the Spec-B fits (ctl2's role absorbed: same-signed headline-IV coefficients and log-likelihood within 1% of the ctl2 fit, cell by cell), the capacity half of H2 is reframed as **descriptive co-trending** in all prose (§4d), carried by institutional evidence rather than the coefficient.
- **Placebo fallback (Major 10):** if the home-LSA placebo PPML (R18) is not estimable (expected — ~2 nonzero events), report the pre-registered **descriptive contrast table** instead; not_estimable is a reportable outcome, not a reason to drop the rung.
- **Census consequence rules (Major 7):** tracker-missing decision **with a fine** → fail-loud stop, escalate to Sarah (DV2 invariant broken — human gate 2). Tracker-missing **non-fine** decision → enters DV1 with fine = 0 (consistent with the entry-53 "concluded DPC decision" unit). Zero missing → the census artifact converts Ch B's cross-check claim into evidence.
- **LinkedIn fallback (Moderate 24):** if 477441's accounts prove unfiled/exempt for the window, ship the §6 limitation text (review limitation #6) instead; microsoft rows keep current values with the caveat flagged. No imputation.
- **Adoption-year basis (Moderate 14):** announcement year **stays primary** (continuity with every shipped output); adoption year is rung R21; the basis choice is stated in Ch B §1.
- **Verdict-layer changes (Major 3):** "convergent" → **"same-sign"** (rule unchanged, label honest); tie region: if the CI-endpoint inversion-p at 0 is within 2 Monte-Carlo standard errors of α = 0.20, the verdict is "uninformative"; CI reps 1999 → **9999** (= p reps); seed-sweep diagnostic (seeds 1–5) printed beside any divergent verdict; the stratified per-cluster follow-up runs for any cell still divergent after the re-run.

## 2. Phase 1 — data layer

Everything that changes panel inputs lands before the grid regenerates. 2a–2f are parallelizable; the phase closes with checkpoint CP1.

### 2a. DPC decisions census (Major 7)

Enumerate the public DPC decisions database (dataprotection.ie decisions listing + DPC annual-report decision lists) for all **17 firms** (13 Big Tech + 4 controls), 2018–2025. Subagent fan-out with controller verification (the DV3-corpus pattern, entry 45).

**Artifact:** `data/ie/dpc_decisions/dpc_decisions_census.csv` — one row per concluded DPC decision naming any of the 17 as controller. Columns: `dpc_ref`, `controller`, `firm_key`, `adopted_date`, `outcome_type` (fine / reprimand / order / ban / no-violation / other), `fine_eur`, `in_tracker` (ETid or blank), `cross_border_flag`, `source_url`, `source_quote`. Every row cited (URL + verbatim quote); no row enters without a primary DPC/EDPB source.

**Consequences:** per the census rules in §1. The census also feeds Ch B §2's source description (DV1/DV2 become "tracker × census-reconciled", answering "census of decisions or of fines?" with an artifact).

### 2b. R10 confirmed-zero encoding (Major 10, part 1)

Snap/Alibaba: `iv1 = 0`, `iv3 = 0`, `iv_source = confirmed_absent_core_2026-07-06`, iv2 computed as genuine 0. Evidence class: register-verified (CORE check artifact `data/ie/cro/core_absence_check_2026-07-06/`), same class as the lobbying observed zeros. This becomes the **primary** encoding — iv2 cells go from 11 to 13 firms, restoring the gradient's low anchor. The old NaN encoding is retained as sensitivity rung **R10** so the change is auditable.

### 2c. LinkedIn CRO gap-fill (Moderate 24)

1. **Free:** pull 477441's CORE submissions/document list; verify financial statements filed per FY 2018–2025 (LinkedIn Ireland ULC is expected to be a designated ULC post-2017 — verify, don't assume).
2. **Paid (~€20–40) — human gate 1:** Sarah purchases the filed accounts via CORE.
3. Extract turnover + average employees per FY → panel under `iv_source = cro_gapfill_477441`, **added to microsoft's firm-year iv1/iv3** (closes the ETid-2469 numerator/denominator perimeter mismatch). Fallback per §1.

### 2d. ctl1 for controls (Moderate 22)

BOI Group plc + Vodafone Group plc global revenue per FY from audited annual reports (public), into the control panel's ctl1 under the entry-49.3 `src_quality` conventions. Centric (Primary Slainte) and VIEC (Newco Emera) documented as structurally unobservable — no imputation. Side notes shipped in the same task: roadget CNY/USD FX-mixing note; xcorp-2022 documented as structurally unobservable; the press-excluded robustness run committed (it exists for iv-cells; the commitment is making it a committed, documented output).

### 2e. Lobbying client-field pull (Moderate 23)

One supplementary `api.lobbying.ie` pull searching the payload's `client` field for the 17 firms (current collector filters registrant name only). Results land in **new** `iv4_client` / `iv5_client` supplementary columns — the headline IV4/IV5 perimeter is *not* silently redefined; the client-channel comparison is a robustness read. Ch B caveats drafted: association-channel (IBEC/Technology Ireland) exclusion; registration-threshold explanation for the five Big-Tech zeros. Fail-loud Total==fetched guard reused from entry 47.

### 2f. DV2_draft convention (Moderate 15)

EDPB 1/2023's observed €0 draft recoded NaN → **0** (it is the largest EDPB override in the data and currently suppressed); range drafts adopt **midpoint with endpoint sensitivity**; the Ch B rule text and the data aligned. DV2_draft remains descriptive (entry-50 decision 3 stands).

### CP1 — phase-1 checkpoint (controller task)

Panels regenerate. Verify invariants before phase 2:
- DV2 firm-year totals unchanged **unless** 2a escalated via human gate 2.
- DV1 changes only from census non-fine additions (each traceable to a cited census row).
- iv2 estimation sample = 13 firms (2b), microsoft iv1/iv3 strictly larger iff 2c landed.
- ctl1 coverage: controls 0/32 → BOI+Vodafone rows populated; Big Tech unchanged except documented notes.
- iv4/iv5 headline values byte-identical (2e adds columns only).

## 3. Phase 2 — estimation layer

All changes to `scripts/ie_three_spec.py` + `scripts/run_three_spec_analysis.py`; seed 20260704 unchanged; one regeneration at the end (CP2). Guards (3a) land first — they affect every WCB p.

### 3a. Inference-integrity guards (Major 4 + Minors 32, 33)

- **G_eff stamp:** per-row count of clusters with nonzero restricted-score sums, printed beside the existing `wcb_clusters` column.
- **NaN-t\* guard:** invalid bootstrap draws (ill-conditioned bread → negative pinv variance → NaN t\*) excluded from numerator *and* denominator, with a `wcb_invalid_draws` stamp; invalid share > 1% → cell flagged unreliable. (Current behaviour silently counts NaN as non-exceedance, deflating p.)
- **CI-invertibility check:** coarse-grid quasi-concavity validation of p(b0) before bisection; on failure, CI columns NaN + stamp "CI not invertible (weak identification)".
- **Inference-of-record hierarchy:** score-WCB declared the inference of record in every outputs preamble; FE-cell p's labelled *descriptive* wherever G_eff < 5.
- **Minor 32:** full Rademacher enumeration when 2^G_eff ≤ reps; p-value support-size stamp.
- **Minor 33:** the ×1.026 small-sample-correction convention named once in the outputs preamble.

### 3b. Verdict layer (Major 3 residuals)

Per §1's verdict-layer rules: reps 9999, tie region, "same-sign" rename, seed-sweep diagnostic, stratified follow-up for surviving divergent cells. The taxonomy definition shipped in entry 53.3 is extended with interpretive consequences per category, in the outputs preamble and Ch A §6(b).

### 3c. New rungs (ladder numbering fixed here)

| Rung | Content | Finding |
|------|---------|---------|
| R10 | Grid under the old Snap/Alibaba NaN encoding (sensitivity vs the new primary) | Major 10 |
| R11 | Spec-B refits with linear year index replacing ctl2 | Major 2 |
| R12 | Spec-B refits with ctl2 residualized on trend | Major 2 |
| R13 | Staffed-receipts iv2 variant (`iv1_staffed_receipts` / GNI\*) across iv2 cells | Major 6 |
| R14 | Exclusion of all three all-holding firms (Apple, PDD, Roadget) | Major 6 |
| R15 | Decomposed A+ctl1 and A+ctl2-only variants, all fit on the Spec-B estimation sample (rows non-missing in IV, ctl1, ctl2, ctl5) so the A→B gap decomposes without composition change | Major 9 |
| R16 | Lagged iv4/iv5 (t−1) | Major 12 / D7 |
| R17 | Lead iv4/iv5 (t+1) direction diagnostic | Major 12 / D7 |
| R18 | Home-LSA placebo: 4 non-IE-LSA firms' home-regulator enforcement (count + EUR) on IE footprint, pooled PPML; descriptive fallback per §1 | Major 10 |
| R19 | X-Corp post-Musk exclusion (mirror of R4) | Major 11 |
| R20 | Leave-one-firm-out on dv2 FE cells (4 refits/cell; "exclude-Meta not estimable" is a reportable finding) | Moderate 13 |
| R21 | Adoption-year DV basis (`decision_adopted_year`, dates already curated) | Moderate 14 |
| R22 | Raw-EUR log1p row (unit-dependence check on R1) | Moderate 18 |

R18's placebo DV is built from `data/eu/enforcement/enforcement_tracker.csv` filtered to the 4 firms' home LSAs (Amazon→LU CNPD, Booking→NL AP, Snap→GB ICO, Alibaba→NL AP), with a **cited override** for ETid-778 (tracker carries fine_eur = 0; the €746M amount is public via Amazon's 2021 Q2 10-Q disclosure — override row carries the URL + quote). Home-LSA scope and any additional overrides are documented in the artifact README.

### 3d. Spec/label hygiene (Moderates 17, 18, 20, 21, 25)

- **Mod 17:** iv2 estimation window declared **2018–2024** (GNI\* unpublished for 2025; no flash-fill); per-model firm-list stamps in the results CSV.
- **Mod 18:** R1 reports both bootstrap implementations as first-class columns with the **conservative p as headline**; the PPML-vs-OLS FE sign flip stated in the outputs notes.
- **Mod 20:** "re" relabelled **PA-GEE** everywhere; GEE analytic p demoted to diagnostics (t(G−1) reference replaces normal); independence-working-correlation fallback attempted for the non-converged re-B cells.
- **Mod 21:** NB rung retried with profiled/fixed alpha; if still infeasible, the methods text records NB as infeasible at these counts and the non-random pattern of not_estimable holes is stated.
- **Mod 25:** ctl3 re-encoded symmetrically (NaN both cohorts; the Big-Tech contrast built at analysis time); R6 output column relabelled `bigtech_contrast`; H2's "conditional on case complexity" clause rewritten (vacuous within Big Tech — stated, not implied).

### 3e. Confirmatory/exploratory labelling (Major 12 / D4)

dv1×iv2 pooled-A stamped confirmatory with the D4 disclosure sentence; every other cell stamped exploratory; family size printed beside any p highlighted in narrative outputs. Optional Romano–Wolf within the 12 verdict families noted in the outputs as "applied / changes nothing at these p's" — that sentence is the deliverable.

### CP2 — phase-2 checkpoint (controller task + human gate 3)

Full grid + H2 companion + all rungs regenerate. Controller produces a cell-by-cell old→new diff recording every coefficient/verdict change with its cause (encoding | census DV1 additions | reps increase | tie region | guard effects). **Sarah reviews the diff before phase 3 writes prose against the new numbers.**

## 4. Phase 3 — reporting and prose

### 4a. Power framing (Major 1)

Footprint coefficients reported per SD and per IQR with rate-ratio CIs alongside the raw per-pp coefficient; MDE calculation added to the outputs and summarized in Ch A §4; the §1 equivalence region applied and its verdict stated ("underpowered null" concession if the CI exceeds it). Sweep every "precisely-estimated ≈0" phrasing from proposal, drafts, CLAUDE.md, README (PROCESS_LOG prior entries stay as history).

### 4b. H3 descope (Major 8 / D2)

Dated PROCESS_LOG entry retiring H3 from the firm-level design (rationale: degenerate post-GDPR dummy, prose/signature contradiction, 92%-zero panel ill-suited); Ch A §2/§6 + proposal rewritten so H3 lives only in the EU-27 backdrop chapter.

### 4c. Protocol reconciliation (Major 11)

Ch B §5 + outline rewritten against the executed grid with a dated correction note ("IE-LSA-firm subset" → all 13 firms with ctl5 control); a PROCESS_LOG reconciliation entry mapping **every** promised ladder item (proposal + Ch B + 07-04 spec) → its R-number or documented retirement (incl. DV2_draft descriptive-only; domestic-only rung moot — all decisions cross-border); Ch A §4's DV2_draft paragraph rewritten to the N=3 descriptive reality.

### 4d. Capacity reframe if triggered (Major 2)

Applied per §1's pre-registered trend-falsification rule. Either way, the year-level ctl2 caveat is extended to name **identification** (capacity ≡ trend at r ≈ 0.98), not just inference.

### 4e. Limitations + citations (review list + Moderate 27)

The review's 12-item limitations list lands as a drafted block in Ch A's limitations feeder, updated to post-batch reality (#6 dissolves if 2c lands; #11 softens with R16/R17; #10 gains the D4 designation; #1/#3/#12 take post-re-run numbers). Moderate 27: Crossref pass (polite UA, entry-39 method) on the six unverified DOIs/URLs; Mantelero attribution checked against the paper and swapped to Galligan/Hawkins/Black if absent. Both under the `feedback_verify_urls` rule: verify, never construct.

### Close-out

PROCESS_LOG entries (batch entry + H3 descope + ladder reconciliation), REPRODUCE.md stage, `research-check-staleness` sweep, HANDOFF refresh, MemPalace filing.

## 5. Testing

TDD per task; suite grows from 153. Minimum new coverage:

- **Data-layer pins:** census schema + citation completeness (every row URL + quote, fail-loud); R10 encoding pins; LinkedIn gap-fill values (if landed); DV2_draft €0 recode; ctl3 symmetric encoding; placebo DV incl. cited ETid-778 override; client-field columns additive (headline iv4/iv5 byte-identical).
- **Inference-guard fixtures:** synthetic ill-conditioned case → NaN-t\* draws excluded + stamped; CI-invertibility failure path; tie-region assignment; Rademacher enumeration trigger; decomposed-rerun sample-equality guard (identical nobs across A+ctl1 / A+ctl2 / B).
- **Label regressions:** "same-sign" rename; confirmatory/exploratory stamps; window declaration; PA-GEE relabel; G_eff + invalid-draws + support-size stamps present on every WCB row.
- **Pin-update discipline:** existing structural pins change only with line-by-line justification from the CP1/CP2 diffs — no blanket regeneration of expected values.

## 6. Execution

- Branch `thesis/review-major-fixes` off `main`; subagent-driven development (per-task reviews + whole-branch final review — the entry-50/52 pattern); subagents stage **explicit git paths only** (never `git add -A`; shared-repo rule).
- **Human gates:** (1) CRO accounts purchase (2c); (2) census fined-decision escalation (2a); (3) CP2 diff review before phase-3 prose.
- Shape: ~13 tasks. Phase 1 fans out in parallel (2a–2f), phase 2 mostly sequential (3a guards → 3b–3d → CP2), phase 3 parallelizes (4a–4e).
- Determinism: seed 20260704; all regenerated outputs SHA-recorded in REPRODUCE.md.
- Citation rule on all new data rows: verified URL + verbatim quote; no identifiers constructed from memory.

## 7. Risks and contingencies

| Risk | Contingency (pre-registered) |
|------|------------------------------|
| Census finds tracker-missing fined decision | Human gate 2: stop, decide with Sarah (DV2 invariant broken) |
| LinkedIn 477441 accounts unfiled/exempt | §6 limitation ships instead; no imputation (§1) |
| Placebo PPML not estimable | Descriptive contrast table (§1); not_estimable is the reported outcome |
| Trend falsification reproduces Spec-B fits | Capacity reframed as descriptive co-trending (§1 rule; §4d) |
| Guards (3a) change existing p's materially | Expected and desired — CP2 diff attributes every change; verdicts re-assigned under the corrected machinery |
| dv2×iv2 divergent call flips under reps 9999 / tie region | The pre-registered machinery governs; flip is recorded as the corrected verdict, seed-sweep printed |
| Batch scale (13 tasks) exceeds session | Phase boundaries are clean pause points; HANDOFF pattern carries state |
