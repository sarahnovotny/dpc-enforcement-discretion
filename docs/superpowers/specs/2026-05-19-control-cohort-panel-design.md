---
title: Control-Cohort Panel — Design
date: 2026-05-19
status: APPROVED (design); spec under user review
author: Sarah Novotny (with Claude Code, session thesis_orbis-verify-controls)
supersedes_decision: cohort-scope open item #3 in data/verification_repull_2026-05-18/README.md
related:
  - docs/superpowers/specs/2026-05-03-thesis-ie-pivot-design.md  (parent design)
  - data/verification_repull_2026-05-18/DISCREPANCY_REPORT.md     (verified entity sets)
  - data/ie/manual/cohort_orbis_ids.csv                           (per-firm IV rules, 2026-05-11)
  - data/ie/orbis/cohort_subsidiaries.csv                         (manual financial pull — primary IV source)
---

# Control-Cohort Panel — Design

## 1. Purpose & scope

Build the 4-firm comparison-cohort panel (firm × year, 2018–2025) that the
IE-pivot design (`2026-05-03-thesis-ie-pivot-design.md` §"Comparison cohort",
§129) requires as the non-Big-Tech baseline. The cohort tests whether
enforcement patterns identified in the Big Tech panel generalise across
IE-domiciled controllers for which the DPC is the natural LSA, or are
Big-Tech-specific.

The four controls are **taken as given** (locked, verified 2026-05-18):

| Firm | Operating/anchor entity | GUO BvD | Recorded DPC fines |
|---|---|---|---|
| Bank of Ireland | Bank of Ireland Group plc `IE593672` | `IE593672` (IE) | €1,213,000 — 2 fines, 2022 & 2023 |
| Centric Health | Centric Health Primary Care Ltd `IE473446` | `IE616838` Primary Slainte (IE) | €460,000 — 1 fine, 2023 |
| VIEC | VIEC Holdings Ltd `IE651489` | `FR879579852` Newco Emera (FR) | €100,000 — 1 fine, 2022 |
| Vodafone Ireland | Vodafone Ireland Ltd `IE326967` | `GB01833679` Vodafone Group plc (GB) | €1,400 — 1 fine, 2021 |

### Out of scope for this pass (explicit)

- lobbying.ie collection (IV4/IV5) — deferred to a single unified
  Big-Tech-plus-controls pass for method consistency.
- Sending / awaiting the FOI — FOI was **sent 2026-05-18**; DV3/DV4 remain
  pending columns this pass (see §5).
- Big Tech panel — deferred (Orbis-Europe US-parent coverage gap, separate
  decision).
- Any write to `data/ie/orbis/` — that directory is the user's manual pull and
  is read-only to this work.

## 2. Decision #3 — resolution (cohort scope)

The verification README left open whether the dissertation cohort should adopt
the fuller corporate-group entity set (BOI 52, VIEC 28, …) or the recorded
principal-subsidiary set. **Resolved by materiality analysis (2026-05-19):**

- **For the IVs it is immaterial.** The per-firm IV1/IV3 rules locked
  2026-05-11 (`cohort_orbis_ids.csv`) use *consolidated* accounts for BOI
  (`IE593672` C2) and VIEC (`IE651489` C1) — these already aggregate the
  entire controlled group regardless of how many entities are enumerated.
  Centric and Vodafone use an *enumerated standalone sum*; the fuller re-pull
  adds only dormant/SPV/light-touch entities with negligible standalone
  turnover (Vodafone re-pull added +1, Energis, ~0).
- **For the DV it matters, cheaply.** A DPC decision can name an obscure
  subsidiary (the Centric fine named operating entity `IE473446`, not the
  holdco; the VIEC fine named the holdco under a trade-name alias).

**Resolution:** IVs stay on the per-firm 2026-05-11 rules. The fuller verified
set in `data/verification_repull_2026-05-18/controls/controls_combined.csv`
becomes the **DV entity-name-match universe**. Each set is used for its fit
purpose; this is not a fuller-vs-principal tradeoff. To be recorded in
PROCESS_LOG before inferential analysis.

## 3. Approach

**Approach A (chosen): standalone, schema-compatible.**
`scripts/assemble_ie_control_panel.py` →
`data/ie/processed/control_cohort_panel.csv`, 4 firms × 8 years = 32 rows,
identical column schema to the future Big Tech panel plus `sample='control'`,
to be row-concatenated with the Big Tech panel at analysis time.

Rejected: (B) one unified assembler now — couples delivery to Big Tech
collection that is not done; (C) entity-grain then aggregate — over-engineered,
IV rules are firm-grain (consolidated), so entity-grain financials are not even
the IV input.

## 4. Grain & schema

One row = one cohort firm-year. `firm_id` ∈ {`boi`, `centric`, `viec`,
`vodafone_ie`} (stable slugs; `firm_label` carries the display name). Columns:

- Identity: `firm_id, firm_label, year, sample='control'`
- DV: `dv1_enf_count, dv2_fine_amount, dv2_fine_ccy, dv3_proc_days,
  dv4_conv_ratio`
- IV: `iv1_ie_receipts, iv1_ccy, iv2_receipts_over_gnistar, iv3_ie_employment,
  iv4_lobby_activity, iv5_lobby_reach, iv6_eu_tr_spend`
- Controls: `ctl2_dpc_budget, ctl2_dpc_headcount, ctl3_oss_share,
  ctl5_dpc_lsa_flag (=1 for all four), ctl6_art65_flag` (`ctl4` year FE is
  implicit in `year`). `dpc_lsa_flag` is carried once, as `ctl5_dpc_lsa_flag`.
- Provenance: `iv_source` (`manual` | `gapfill_2026-05-19`),
  `dv_match_basis` (verified BvD ID / alias used), `iv_rule` (per-firm rule id)

Firm = aggregate of all IE-domiciled legal entities under one ultimate parent
(parent design §49). 32 rows, no firm-year gaps.

## 5. DV population (this pass)

- **DV1 / DV2** are **single-sourced from the GDPR Enforcement Tracker**
  (`data/eu/enforcement/enforcement_tracker.csv`, enforcementtracker.com /
  CMS — a crowd-maintained *secondary* source), Ireland-DPC rows only,
  matched to firms by the explicit controller→firm alias map (literal tracker
  strings: `"Vodafone Ireland Limited"`, `"Bank of Ireland"`,
  `"Bank of Ireland 365"`, `"VIEC Limited"`, `"Centric Health Ltd."`).
  `cohort_orbis_ids.csv` (`dpc_fine_total_eur/_count/_years`) is **a
  hand-transcribed summary of the same Enforcement Tracker**, not an
  independent source; the per-firm sum/count reconciliation against it is a
  **transcription-integrity check** (catches hand-entry drift), *not*
  independent corroboration. Every non-fine firm-year is an explicit `0`,
  not null.
- **DV3 / DV4** are FOI-gated. **FOI sent 2026-05-18.** Statutory clock:
  acknowledgement ≈ 2026-06-01 (2 wk); substantive decision by ≈ 2026-06-15
  (4 wk, FOI Act §13); worst case ≈ 2026-07-13 (8 wk with a §14 extension).
  **B-fallback lock trigger: if no useful FOI response by 2026-07-13**, lock
  B-fallback (parent design §255 degradation discipline). This pass writes
  `dv3_proc_days = NA`, `dv4_conv_ratio = NA` with status `FOI-pending
  (sent 2026-05-18)`. When the FOI returns, DV3/DV4 are populated by a
  follow-up pass that does not re-run the IV / DV1 / DV2 layer.

## 6. IV population (this pass)

- **IV1 (IE receipts) / IV3 (IE employment):** primary and sole source =
  the user's manual pull `data/ie/orbis/cohort_subsidiaries.csv`.
  - BOI → `IE593672` C2 consolidated turnover + employees (complete 2018–2025).
  - VIEC → `IE651489` C1 consolidated (complete 2018–2024; 2025 `n.a.` =
    genuine filing lag, recorded as `n.a.`, not imputed).
  - Vodafone → standalone sum of the 6 IE entities (turnover complete
    2018–2024; employees present for the 3 operating entities, inherently
    `n.a.` for SPV/financing entities — recorded as such, not a defect).
  - Centric → standalone sum per rule. Manual pull lacks Soursop,
    Centric Health Primary Care `IE473446`, Primacare. **Isolated
    Centric-only gap-fill pull** → `data/ie/orbis_gapfill_2026-05-19/`
    (verification-style isolation; provenance-tagged; `data/ie/orbis/`
    untouched). Panel uses manual as primary and the gap-fill file only for
    cells absent from the manual pull; each cell carries `iv_source`.
    Light-touch entities that have no Orbis full profile even after the pull
    are recorded as a documented coverage limitation (`n.a.`, not imputed) —
    consistent with the limitation already noted in `cohort_orbis_ids.csv`.
- **IV2** = IV1 ÷ CSO modified GNI\* (year-matched). **Deferred this pass:**
  IV2 requires IV1 and GNI\* in a common currency. Per the 2026-05-19
  decision, all currencies are held as-found until the correct currency
  basis for the DV2 fines and the FOI figures is established. `iv2_*` is a
  `pending` column this pass; the GNI\* series is still added to
  `data/ie/cso/` so IV2 is a pure compute step once the currency path is set.
- **IV4 / IV5** = columns present, value `pending`; filled by the later
  unified lobbying.ie pass (Big Tech + controls, one method/run).
- **IV6 (EU TR spend)** = `0 / NA`; controls are IE-domiciled private firms,
  expected absent from the EU Transparency Register — recorded with a
  checked-not-found provenance note, not silently null.

Currency decision (2026-05-19): **hold all currencies as-found, do not
convert this pass.** IV1 is carried in its native Orbis unit (`th USD` from
`cohort_subsidiaries.csv`) with `iv1_ccy` recording the unit per cell; DV2
fines are carried in their source currency with `dv2_fine_ccy`. Once the
correct currency basis for the fines and the FOI figures is confirmed, the
conversion path (to EUR per the parent design, or another base) is decided as
a dedicated follow-up — at which point IV1→common-currency and IV2 are
computed. No silent USD↔EUR conversion enters the panel before then.

## 7. Controls

`dpc_lsa_flag (Ctl5) = 1` for all four (all IE-domiciled, DPC = natural LSA).
`Ctl2` DPC annual budget + headcount and the year-FE basis are year-level and
reused from the existing project series (not re-collected). `Ctl3` OSS share
≈ 0 for all controls (domestic-LSA, not one-stop-shop cases). `Ctl6` EDPB
Article 65 flag = 0 for all controls (no Article 65 cases in the cohort).

## 8. Outputs & validation

- `data/ie/processed/control_cohort_panel.csv` (32 rows)
- `scripts/assemble_ie_control_panel.py` — idempotent, re-runnable, writes
  only to `data/ie/processed/` and reads `data/ie/orbis/` read-only
- `data/ie/orbis_gapfill_2026-05-19/` — isolated Centric gap-fill (+ a short
  README mirroring the verification-dir convention)
- Validation block (assertions, fail loud):
  1. exactly 32 rows; the 4 firm_ids × 8 years present, no gaps
  2. Σ `dv2_fine_amount` (within `dv2_fine_ccy`) and Σ `dv1_enf_count` per
     firm reconcile to
     `cohort_orbis_ids.csv`
  3. every firm-year with `dv1_enf_count > 0` resolves to a verified BvD ID
     in `controls_combined.csv` (or a logged alias)
  4. `iv_source` populated for every non-null IV1/IV3 cell
  5. no value sourced from or written to `data/ie/orbis/` except read
- PROCESS_LOG entry: decision-#3 resolution; Orbis-primary (manual) /
  Centric-gap-fill-isolated / FOI-sent-2026-05-18 / lobbying-deferred scoping.

## 9. Known limitations (to disclose in the methodology chapter)

- Centric standalone-sum rests on partial Orbis coverage; light-touch
  entities filing abridged accounts are `n.a.` (lower-bound IE footprint for
  Centric). Primary Slainte C1 is reported as an *upper bound* for context,
  not used in the IV.
- 2025 financial year is largely unfiled across controls (`n.a.`), expected
  given filing lag; 2025 firm-years carry DV but sparse IV1/IV3.
- DV3/DV4 absent until the FOI returns; B-fallback locks 2026-07-13 if no
  useful response.
- **DV1/DV2 rest on a single secondary source.** Control-cohort enforcement
  counts and fine amounts derive solely from the GDPR Enforcement Tracker
  (crowd-maintained); `cohort_orbis_ids.csv` is a transcription of the same
  source, so the build-time reconciliation is an internal-consistency check,
  not independent validation. Genuine primary-source corroboration comes from
  (a) the FOI return (DPC's own recorded fine/disposition data, incl. the
  Article 60 draft/final-fine item — sent 2026-05-18), and (b) the DPC's own
  published decisions / annual reports / press releases. The only partial
  pre-FOI independent corroboration on record is Centric €460k (2023), via
  Centric Health's own published statement archived in `data/web_artifacts/`
  (HANDOFF finding D3). To be disclosed in the methodology chapter; the
  primary-source amount check is booked in §10.
- Cohort N = 4 is small; it is a descriptive/robustness baseline, not an
  independently-powered inferential panel (parent design §129).

## 10. Downstream follow-ups (not this spec)

- FOI-sent staleness sweep — **done 2026-05-19** (`research-check-staleness`).
  Reconciled: `foi_request_letter_2026-05-04.md` frontmatter
  (`DRAFT → SENT 2026-05-18`) and HANDOFF.md (next-action, blocker, week-1
  action, 8-week-lock date → `2026-07-13`). `data/verification_repull_2026-05-18/README.md`
  contains no FOI reference (no change needed). Parent design spec
  `2026-05-03-...md` "path-critical week-1 deliverable" preserved
  intentionally (design rationale, point-in-time).
- Unified lobbying.ie collection (IV4/IV5) for Big Tech + controls.
- **Currency reconciliation:** confirm the source currency of the DPC fines
  (`cohort_orbis_ids.csv` records EUR) and the FOI figures, then decide the
  common-currency path and compute IV1→base + IV2. Until then IV1 stays in
  `th USD` and IV2 is `pending`.
- **Primary-source DV2 verification (cheap, high-value).** Independently
  confirm the 5 control fines against the DPC's own published decisions /
  annual reports / press releases — all public: Bank of Ireland 2022-04-05
  (€463k) & 2023-02-27 (€750k, "Bank of Ireland 365"), Centric Health
  2023-01-23 (€460k), Vodafone Ireland 2021-09-07 (€1,400), VIEC 2022-12-22
  (€100k). Record each primary citation alongside the tracker etid so DV2 no
  longer rests on a single secondary source. Pairs naturally with the FOI
  return when it arrives.
- **iv_source provenance granularity.** iv_source is single-valued per firm-year and assumes each entity is sourced wholly from manual OR wholly from gap-fill (true for the current Centric design). If gap-fill is ever expanded to partial per-metric fills, switch load_iv() to per-metric provenance (flagged in a code comment in scripts/assemble_ie_control_panel.py).
- Big Tech panel (parent-resolution method TBD).
