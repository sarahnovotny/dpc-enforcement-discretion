# Big Tech firm × year panel — design spec

**Date:** 2026-06-19
**Session:** `orbis big tech panel`
**Status:** approved (brainstorming), pre-implementation
**Author:** Sarah Novotny (25377750), with Claude Code
**Supersedes:** entry 31 follow-up #6 ("Big Tech panel — parent-resolution method TBD")

## 1. Purpose

Build the primary-sample panel for the dissertation: the 13 EU-designated Big
Tech firms × 2018–2025 = **104 firm-years**, schema-compatible with the
existing `control_cohort_panel.csv` for analysis-time row-concat. The panel
operationalises each firm's **IE economic footprint** (IVs) against **DPC
enforcement intensity** (DVs), with a first-class measure of the disparity
between a firm's real local presence and its tax-routed (Ireland-tax-benefiting)
booked revenue.

This spec covers the data-of-record design. The EU-27 backdrop (Chapter 1) and
the control cohort (`assemble_ie_control_panel.py`, entries 31/34) are unchanged.

## 2. Deliverables

- `data/ie/orbis_bigtech_2026-06-19/` — 13 per-parent corporate-group `.xlsx`
  exports (EUR, yearly history) + collector output. Isolated, never commingled
  with `data/eu/orbis/` (April pull) or control data (entry-32/34 discipline).
- `scripts/collect_bigtech_orbis.py` — normalises the 13 exports → one tidy long CSV.
- `scripts/bigtech_entity_class.py` — locked entity-classification rule (§5).
- `scripts/collect_cso_macro.py` — CSO PxStat JSON-stat API → modified-GNI\* + headline-GDP annual series.
- `scripts/collect_lobbying_ie.py` — lobbying.ie returns per firm → IV4/IV5.
- `scripts/assemble_bigtech_panel.py` — builds + validates + writes the panel.
- `data/ie/processed/bigtech_panel.csv` — 104 rows, `sample='bigtech'`.
- `tests/test_assemble_bigtech_panel.py` — pytest suite mirroring the control suite.

**Download discipline (user preference, 2026-06-19):** every download is done
by a committed, re-runnable script, not a manual fetch — including the CSO
series (CSO PxStat JSON-stat API) and lobbying.ie. Exact CSO table codes and
lobbying.ie query parameters are **verified at implementation time, never
constructed from memory** (author-local standing rule; see PROCESS_LOG entry 39
and the `feedback_verify_urls` memory).

## 3. Firm roster

13 firms = DMA gatekeepers + DSA-only VLOPs, matching the CLAUDE.md
9-IE-LSA / 4-non-IE-LSA partition.

| firm_id | firm_label | GUO (resolve at pull) | dpc_lsa_flag |
|---|---|---|---|
| alphabet | Alphabet / Google | US (Alphabet Inc.) | 1 |
| apple | Apple | US942404110 | 1 |
| bytedance | ByteDance / TikTok | KYLEI1410238 | 1 |
| meta | Meta | US (Meta Platforms Inc.) | 1 |
| microsoft | Microsoft | US911144442 | 1 |
| pdd | PDD / Temu | KY41077WB | 1 |
| pinterest | Pinterest | US | 1 |
| roadget | Roadget / SHEIN | (resolve) | 1 |
| xcorp | X Corp | US412448293L (X.AI LLC) | 1 |
| amazon | Amazon | US911646860 | 0 (LU main establishment) |
| booking | Booking Holdings | US061528493 | 0 (NL) |
| snap | Snap | (GB) | 0 (GB) |
| alibaba | Alibaba | (KY) | 0 (NL) |

GUO BvD IDs not pre-filled above are resolved during the pull (§4) and recorded
in the collector output; none are guessed in code. The 4 non-IE-LSA firms are
the within-panel **falsification group** (Ctl5): under H1, the
footprint→enforcement relationship should be absent for them (the DPC is not
their LSA, so the channel of discretion does not exist).

## 4. Orbis collection method

Per-parent corporate-group export — the method validated on the 4 controls
(entry 32, zero cohort-only mismatches) and the Centric gap-fill (entry 34).

1. **Authenticated Orbis Europe session** via Playwright MCP (TCD institutional
   login). Hard prerequisite; the assembler degrades gracefully if the session
   drops mid-pull.
2. Per parent: resolve GUO BvD ID → corporate-group view → filter `country = IE`
   → custom Excel export with **yearly columns**:
   `Operating revenue (Turnover) {2018..2025}` in **EUR**, `Number of employees
   {2018..2025}`, plus `BvD ID`, entity name, NACE code + description, city,
   ownership status. Pull turnover **in EUR** (Orbis currency selection) so
   IV1 / DV2 / GNI\* / GDP all share a currency — this resolves the
   currency-reconciliation item the control build deferred (control panel,
   currently th USD, is reconciled to EUR as a later alignment step, not in
   this session).
3. Save one `.xlsx` per parent + the combined tidy CSV to
   `data/ie/orbis_bigtech_2026-06-19/`.
4. **Continuity (entry 38):** Apple (post-CJEU State-Aid 2024), ByteDance (2023),
   X (post-Musk), PDD / SHEIN restructures mean some entities have partial-year
   coverage; missing years are `n.a.`, **not imputed** (same treatment as
   Centric 2019–2025).

## 5. Entity classification — operating vs. holding

**Per-entity, time-invariant** (an entity's structural role does not flip year
to year). Drives the secondary NACE decomposition (§6), not the primary
disparity measure.

Order of application per entity:
1. If the entity is the firm's **named GDPR main establishment** (curated
   ~13-entity allowlist, e.g. Meta Platforms Ireland `IE462932`, Microsoft
   Ireland Operations `IE256796`, TikTok Technology `IE635755`, Google IE) →
   **operating**, regardless of revenue-per-employee.
2. Else if NACE ∈ **routed/holding set** {7010 head offices, 6499 other
   financial services, 6420 holding companies, 6619/6630 fund/finance} →
   **holding** (e.g. Apple Operations International `IE076941` NACE 6499;
   Microsoft Global Finance `IE348351` NACE 7010).
3. Else if NACE ∈ **operating set** {6311, 6209, 6201, 5829, 4791, 6399, 7111,
   6202, …} AND employees ≥ **floor (10)** → **operating**.
4. Else if revenue present but employees ≈ 0 / `n.a.`, OR revenue-per-employee
   > **threshold (€5m/employee)** → **holding** (pass-through signature).
5. Else → **operating-minor** (counted as operating).

Thresholds (employee floor = 10; rev/emp = €5m) are **locked here** and
**sensitivity-checked**: a robustness pass reclassifies borderline entities and
confirms the headline disparity is not threshold-sensitive. The NACE sets above
are the locked lists; any NACE code encountered in the pull but not in either
set is logged and hand-assigned (recorded in the spec/PROCESS_LOG, not silently
defaulted).

> **Why classification is secondary.** Dual-nature entities (Meta Platforms
> Ireland, Microsoft Ireland Operations) are simultaneously a real local
> establishment *and* a conduit for EMEA-wide booked revenue, in one legal
> entity. Orbis reports one turnover figure per entity, so the local/conduit
> split cannot be read off the page. The primary disparity measure (§6)
> therefore avoids per-entity bucketing entirely and uses the directly-observed
> revenue/employment wedge; the NACE bucketing is a secondary decomposition for
> the cleanly one-sided entities (pure-holding vs. staffed).

## 6. IV layer — three-track footprint

**Primary (directly observed, no imputation):**
- `iv1_ie_receipts` — total IE-domiciled booked turnover (sum across all IE
  entities), EUR. Shared column with control panel.
- `iv3_ie_employment` — total IE-domiciled employment. Shared column.
- `wedge_rev_per_emp` = `iv1_ie_receipts ÷ iv3_ie_employment` — **primary
  disparity measure**: revenue routed through Ireland per head. Pure-holding
  entities surface as extreme outliers; dual-nature entities sit on the same
  axis with no special-casing. Shared column (controls naturally low).

**Secondary decomposition (NACE bucketing, Big Tech only):**
- `iv1_holding_receipts` — turnover booked in holding-classified entities.
- `iv1_staffed_receipts` — turnover booked in operating-classified entities.

**Robustness / appendix only (imputed euro split):**
- `iv1_local_imputed` = `iv3_ie_employment × benchmark_rev_per_emp`.
- `iv1_routed_imputed` = `iv1_ie_receipts − iv1_local_imputed` (floored at 0).
- `imputation_benchmark` — provenance of the benchmark rev/employee, **anchored
  to the control-cohort real operators** (Vodafone IE / BoI), sensitivity-checked.
  Confined to a robustness/appendix section so the contestable benchmark never
  drives a headline result.

**Other IVs:**
- `iv2_receipts_over_gnistar` = `iv1_ie_receipts ÷ IE modified GNI*` (primary
  relative footprint); `iv2_gdp` = `÷ IE headline GDP` (robustness; dual
  denominator per entry 36). Year-level CSO join (`collect_cso_macro.py`).
- `iv4_lobby_activity` — count of lobbying.ie returns per firm-period.
- `iv5_lobby_reach` — distinct senior DPOs (Ministers, Sec-Gens, special
  advisors) named in returns.
- `iv6_eu_tr_spend` — EU Transparency Register spend (carry-over robustness IV;
  from existing `data/eu/lobbying/`).
- `ctl1_global_size` — GUO consolidated parent turnover + employees (same Orbis
  pull). New column; controls carry their own value or NaN.

## 7. DV layer (post-FOI-refusal, entry 40)

- `dv1_enf_count` — count of DPC decisions naming the firm as controller
  (incl. OSS cross-border), per firm-year. Source: GDPR Enforcement Tracker
  (Ireland rows) via a **13-firm controller→firm alias map** (handles name
  variants: Facebook Ireland Limited → meta; Twitter International Company →
  xcorp; TikTok / TikTok Technology → bytedance; LinkedIn Ireland → microsoft;
  WhatsApp Ireland → meta; etc.), **cross-checked against the DPC decisions
  database** (`dataprotection.ie/.../decisions`). The cross-check is independent
  corroboration (different source from the Tracker), unlike the control build's
  same-source transcription check.
- `dv2_fine_amount` — total fine € per firm-year. `dv2_fine_ccy='EUR'`.
- `dv2_draft` — DPC draft fine before EDPB adjustment, **public Article-65
  corpus only** (EDPB Binding Decisions 1/2021, 2/2022, 3/2022, 4/2022, 5/2022,
  1/2023 — Meta / WhatsApp / Instagram / TikTok). Article 60 extension is
  unobtainable post-refusal (entry 40).
- `ctl6_art65_flag` — 1 for firm-years with an EDPB Article-65 binding decision.
- `dv3_proc_days` — **NaN this session** (inquiry-commencement → decision
  reconstruction deferred; entry 40 redefinition).
- `dv4_conv_ratio` — **NaN, descriptive only** (dropped, entry 40; no public
  per-controller complaint denominator).

## 8. Controls

- `ctl1_global_size` — Orbis GUO consolidated (populated, §6).
- `ctl2_dpc_budget`, `ctl2_dpc_headcount` — **NaN this session** (DPC
  annual-report series deferred).
- `ctl3_oss_share` — share of the firm's DPC enforcement that is cross-border
  OSS (populated from the DV cross-check where determinable; else NaN).
- `ctl5_dpc_lsa_flag` — 9×1 / 4×0 (§3).
- `ctl6_art65_flag` — §7.

## 9. Schema & concat compatibility

The panel keeps **every** `control_cohort_panel.csv` column (identical names +
dtypes) and adds the Big-Tech-specific columns below.

Shared with control panel: `firm_id, firm_label, year, sample, dv1_enf_count,
dv2_fine_amount, dv2_fine_ccy, dv3_proc_days, dv4_conv_ratio, iv1_ie_receipts,
iv1_ccy, iv2_receipts_over_gnistar, iv3_ie_employment, iv4_lobby_activity,
iv5_lobby_reach, iv6_eu_tr_spend, ctl2_dpc_budget, ctl2_dpc_headcount,
ctl3_oss_share, ctl5_dpc_lsa_flag, ctl6_art65_flag, iv_source, dv_match_basis,
iv_rule`.

Added by Big Tech panel: `wedge_rev_per_emp, iv1_holding_receipts,
iv1_staffed_receipts, iv1_local_imputed, iv1_routed_imputed,
imputation_benchmark, iv2_gdp, ctl1_global_size, dv2_draft`.

**NaN decision (recorded):** at analysis-time concat, **control rows carry NaN
for the Big-Tech-added columns** (controls have no Double-Irish conduit layer
and no global-parent dimension). A later one-line tidy *may* backfill controls'
`iv1_holding_receipts=0`, `iv1_staffed_receipts=iv1_ie_receipts`, and
`wedge_rev_per_emp` from their observed receipts/employment if those columns are
wanted populated for controls; not done in this session. `iv2_gdp` for controls
is computable from the same CSO series in the alignment step. This NaN choice is
deliberate, not an oversight.

`sample='bigtech'` distinguishes the rows. `iv1_ccy='EUR'` everywhere in this
panel (control panel reconciled to EUR in the alignment step).

## 10. Build sequence

1. Orbis auth pull (you logged in) → 13 `.xlsx`.
2. `collect_bigtech_orbis.py` → tidy long CSV.
3. `bigtech_entity_class.py` → per-entity operating/holding tag.
4. `collect_cso_macro.py` → GNI\* + GDP series.
5. `collect_lobbying_ie.py` → IV4/IV5.
6. DV layer: Enforcement Tracker + alias map + DPC decisions-DB cross-check;
   EDPB Article-65 corpus → `dv2_draft` + `ctl6_art65_flag`.
7. `assemble_bigtech_panel.py` → 104-row CSV, idempotent, all sources
   read-only, fail-loud validation.
8. `tests/test_assemble_bigtech_panel.py`.

## 11. Validation (fail-loud in assembler)

- Exactly 104 rows; 13 firms × 2018–2025 complete (no year gaps).
- LSA partition exactly 9×`1` / 4×`0`.
- `iv1_ccy='EUR'` and `dv2_fine_ccy='EUR'` on every row.
- `wedge_rev_per_emp = iv1_ie_receipts ÷ iv3_ie_employment` wherever both present.
- Every `dv1_enf_count > 0` firm-year resolves to a verified IE BvD entity in
  the collector output or a logged alias.
- DV totals reconcile to the DPC decisions-DB cross-check (independent source).
- Every IV cell present carries an `iv_source` provenance tag.

## 12. Tests (pytest, mirrors control suite)

- Shape + per-firm year coverage.
- Classification rule on known cases: AOI `IE076941` / ASI / Microsoft Global
  Finance `IE348351` → holding; Meta Platforms Ireland `IE462932` / Microsoft
  Ireland Operations `IE256796` / TikTok Technology `IE635755` → operating.
- DV alias-map reconciliation (Tracker ↔ DPC decisions DB).
- **Schema-compat assertion:** columns shared with `control_cohort_panel.csv`
  match name + dtype so row-concat is clean.
- Wedge computation; IV2 / IV2_gdp year-join; lobbying IV4/IV5 join.

## 13. Reproducibility

- Isolated dated Orbis dir (`orbis_bigtech_2026-06-19/`), never commingled.
- Seed GUO BvD list (§3) + locked classification thresholds + NACE sets (§5)
  recorded here; resolved GUO IDs written to collector output.
- Idempotent, re-runnable assembler; all source reads read-only.
- Graceful degradation if the Orbis session drops mid-pull: whatever is
  collected populates; missing entity-years are `n.a.`, not imputed.
- All downloads scripted (§2 discipline); URLs/table codes verified at
  implementation, never constructed.

## 14. Out of scope (this session)

DV3 inquiry-duration reconstruction; Ctl2 DPC capacity series; control-panel
EUR reconciliation; control-row backfill of Big-Tech-added columns. Each is a
named follow-up.
