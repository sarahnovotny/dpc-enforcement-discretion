---
title: Big Tech Panel — Design
date: 2026-05-20
status: APPROVED (design); spec under user review
author: Sarah Novotny (with Claude Code, session big tech panel)
supersedes_decision: data/verification_repull_2026-05-18/README.md §"Big Tech — DEFERRED" (parent-resolution strategy)
related:
  - docs/superpowers/specs/2026-05-03-thesis-ie-pivot-design.md   (parent design)
  - docs/superpowers/specs/2026-05-19-control-cohort-panel-design.md (cohort sibling — schema, validation, FOI gating)
  - data/eu/orbis/bigtech_eu_subsidiaries.csv                     (April 2026 baseline — historical comparison only)
  - data/verification_repull_2026-05-18/README.md                 (validated Orbis Playwright recipe)
  - data/ie/manual/cohort_orbis_ids.csv                           (sibling pattern for IV-rules CSV)
  - data/ie/processed/control_cohort_panel.csv                    (sibling pattern for assembled panel)
---

# Big Tech Panel — Design

## 1. Purpose & scope

Build the 13-firm Big Tech panel (firm × year, 2018–2025) that the IE-pivot
design (`2026-05-03-thesis-ie-pivot-design.md` §"Primary sample") requires as
the primary inferential sample. The panel feeds the H1 / H2 / H3 tests once
DV3/DV4 populate from the FOI return; this build produces the IV1/IV3 spine
and the canonical IE-entity sets per firm.

The 13 firms are **taken as given** (locked in the parent design):

- **DPC-LSA (9):** Alphabet, Apple, Meta, Microsoft, ByteDance, X Corp,
  Pinterest, PDD/Temu, Roadget/SHEIN.
- **Non-DPC-LSA (4):** Amazon (LU LSA), Booking Holdings (NL LSA), Snap
  (no EU LSA post-Brexit), Alibaba (NL LSA). Retained as a within-panel
  falsification group per parent design §"LSA partition".

### Out of scope for this pass (explicit)

- IV4 / IV5 lobbying.ie collection — deferred to a single unified Big-Tech-
  plus-controls pass for method consistency (mirrors cohort spec §1 carve-out).
- IV2 (CSO modified GNI\* denominator) — held until currency basis is set.
- DV3 / DV4 — FOI-gated (sent 2026-05-18; same statutory clock as the
  cohort panel).
- Ctl6 EDPB Article 65 flag — separate collection.
- Year-by-year entity-continuity tracking — methodology decision (2026-05-20)
  is end-2025 snapshot + per-firm restructuring footnotes (Chapter B §6).
- Any write to `data/eu/orbis/` — that directory holds the April 2026
  historical baseline and is read-only to this work.

## 2. Resolution — parent-resolution strategy

The `2026-05-18` verification README left this open: Orbis Europe does not
surface US ultimate parents directly when seeded by their parent BvD ID
(Alphabet `US611767919` returned 0 subsidiaries; the name "Alphabet" collides
with BMW's Irish fleet-leasing brand `IE635982`). Resolved 2026-05-20 by
inspection of the April baseline plus the validated Centric anchor-walk-up
recipe:

- **Three seed classes across the 13 firms**:
  - **Parent-BvD-first (5 firms)** — well-covered in April baseline with a
    US corporate parent: Microsoft, Apple, Meta, Amazon, Pinterest.
    Fallback: IE-anchor by entity BvD ID if parent search returns 0.
  - **IE-anchor (4 firms)** — April baseline lists an IE entity but current
    parent-seeded quick-search returns 0 (the gap HANDOFF documents);
    seed via the known IE entity BvD ID and walk up: Alphabet (IE657921),
    ByteDance (IE635755), X Corp (IE503351), Roadget/SHEIN (IE699170).
    Mirrors the Centric `IE473446 → IE616838` anchor pattern (verification
    README §"Centric Health — RESOLVED").
  - **CRO-name-search-first (4 firms)** — no IE entity in the April baseline:
    Booking, PDD/Temu, Snap, Alibaba. Pre-session prep identifies candidate
    IE BvD IDs via CRO; if no IE entity exists, the firm enters the panel
    with `iv1_turnover_th_usd = n.a.` / `iv3_employees = n.a.` and a
    documented absence note.

Non-US offshore parents are flagged but do not change strategy: ByteDance
`KYLEI1410238` (Cayman), Shein `VG*L000000560991` (BVI), Alibaba `KY40368WB`
(Cayman), Snap `US*110295700691` (individual — Evan Spiegel). The anchor /
CRO route bypasses the offshore-parent quirk.

## 3. Approach

**Approach C (chosen): concurrent two-track.** One Orbis Playwright session
(Sarah, ~one afternoon) submits all 26 export jobs and downloads same-day
(retention window is 14 days, not generation lag — verified from controls
2026-05-18 timestamps 14:42–15:33). Concurrent offline track (Claude)
scaffolds the assembler, IV-rules CSV template, and pytest tests against the
April 2026 baseline as fixtures. Convergence when the fresh `.xlsx` files
land: assembler consumes them, builds the panel, runs tests.

Rejected: (A) sequential big-bang Orbis-then-build — wastes the concurrent
write-window. (B) Microsoft + Alphabet pilot first — only ~1 day de-risk vs
the FOI §13 calendar; the Microsoft canary inside Approach C captures most
of B's diagnostic value without the calendar cost.

### Per-firm seed table (Track 1)

The April 2026 baseline lookups below come from `data/eu/orbis/bigtech_eu_subsidiaries.csv`.
"Parent BvD" is the GUO recorded in the baseline; "Anchor candidate" is the
IE-domiciled entity used either as direct seed (IE-anchor class) or fallback
(parent-BvD-first class). Asterisked BvD IDs are Orbis identifiers that
include a `*` prefix (typical for offshore / non-public entities).

| # | Firm | DPC LSA | Class | Parent BvD | Anchor candidate (IE BvD) |
|---|---|---|---|---|---|
| 1 | Microsoft (canary) | yes | Parent-BvD-first | US911144442 | IE256796 (Microsoft Ireland Operations) |
| 2 | Alphabet | yes | IE-anchor | US611767919 (search-fails) | IE657921 (Google EMEA Unlimited) |
| 3 | Apple | yes | Parent-BvD-first | US942404110 | IE076941 (Apple Operations International) |
| 4 | Meta | yes | Parent-BvD-first | US201665019 | IE462932 (Meta Platforms Ireland) |
| 5 | ByteDance | yes | IE-anchor | KYLEI1410238 (offshore) | IE635755 (TikTok Technology Limited) |
| 6 | X Corp | yes | IE-anchor | US412448293L (X.AI LLC) | IE503351 (X Internet Unlimited Company) |
| 7 | Pinterest | yes | Parent-BvD-first | US263607129 | IE536944 (Pinterest Europe Limited) |
| 8 | PDD / Temu | yes | CRO-name-search | (not in baseline) | (Whaleco Ireland Limited — CRO TBD) |
| 9 | Roadget / SHEIN | yes | IE-anchor | VG\*L000000560991 (offshore) | IE699170 (Infinite Fashion Ecommerce) |
| 10 | Amazon | no | Parent-BvD-first | US911646860 | IE390566 (Amazon Data Services Ireland) |
| 11 | Booking Holdings | no | CRO-name-search | (not in baseline) | (Booking.com IE TBD) |
| 12 | Snap | no | CRO-name-search | US\*110295700691 (individual) | (CRO TBD) |
| 13 | Alibaba | no | CRO-name-search | KY40368WB (offshore) | (CRO TBD) |

### Orbis session protocol (Track 1)

Per the validated recipe from `data/verification_repull_2026-05-18/README.md`
§"Per-firm browser recipe (validated)":

1. **Start again** (clear accumulated search steps — critical; Orbis ANDs
   them silently).
2. Seed: `Search/By/BvDId` → paste seed BvD per the table above.
3. Open profile → `Corporate group` (10 levels; default for the section).
4. Export A (entity set): `Export to Excel` named
   `bigtech_<firm>_<seed>_corpgroup_2026-05-20` → saves to ownership template.
5. Export B (financial template): from the same Corporate group view, switch
   the export template to the financial-template column set (Yearly history
   2017–2026 — match `cohort_subsidiaries.csv`) → name
   `bigtech_<firm>_<seed>_financials_2026-05-20` → Export.
6. Move to next firm. Microsoft first as canary: if step 4 or 5 disagrees
   with the April baseline by more than depth/scope, pause and diagnose
   before continuing.

Per-firm IE-filter at read-time (Track 2): `country_iso = IE AND total_pct > 50.00`,
with `edge_na_dir` (Total% = n.a. but Direct% > 50) counted as controlled per
the May-18 verification rule, and deduplication to unique BvD ID
(shallowest path kept).

### Outputs of Track 1

- `data/ie/orbis/bigtech_repull_2026-05-20/SESSION_CHECKLIST.md` (pre-written
  by Track 2 — seed table, per-firm action steps, results-log skeleton).
- `data/ie/orbis/bigtech_repull_2026-05-20/corpgroup/bigtech_<firm>_*_corpgroup_2026-05-20.xlsx`
  (13 files).
- `data/ie/orbis/bigtech_repull_2026-05-20/financials/bigtech_<firm>_*_financials_2026-05-20.xlsx`
  (13 files).
- A one-line `data/verification_repull_2026-05-18/big_tech/README.md`
  redirecting to the new location (the empty `big_tech/` stub is an artefact
  of the deferred-then-superseded verification framing).

## 4. Grain & schema

Identical to the cohort panel (`2026-05-19-control-cohort-panel-design.md` §4).
One row = one firm-year. 13 firms × 8 years = 104 rows. 24 columns:

- Identity: `firm_id, firm_label, year, sample='bigtech'`
- DV: `dv1_enf_count, dv2_fine_amount, dv2_fine_ccy, dv3_proc_days,
  dv4_conv_ratio`
- IV: `iv1_ie_receipts, iv1_ccy, iv2_receipts_over_gnistar, iv3_ie_employment,
  iv4_lobby_activity, iv5_lobby_reach, iv6_eu_tr_spend`
- Controls: `ctl2_dpc_budget, ctl2_dpc_headcount, ctl3_oss_share,
  ctl5_dpc_lsa_flag, ctl6_art65_flag` (`ctl4` year FE is implicit in `year`)
- Provenance: `iv_source` (`repull_2026-05-20`), `dv_match_basis`,
  `iv_rule = 'standalone_sum_ie'`

`firm_id` slugs: `alphabet, amazon, apple, bytedance, meta, microsoft,
booking, x_corp, snap, pinterest, alibaba, pdd, roadget` (stable; `firm_label`
carries display names). `ctl5_dpc_lsa_flag = 1` for 9 firms, `= 0` for the
4 non-IE-LSA firms.

The cohort panel and this panel concatenate row-wise at analysis time on the
shared 24-column schema (`sample` column distinguishes), producing the
17-firm combined panel without a refactor.

## 5. DV population (this pass)

- **DV1 / DV2** = `pending` columns this pass. The combined-panel
  Enforcement Tracker join is a separate Stage-14 follow-on that processes
  Big Tech + cohort together against `data/eu/enforcement/enforcement_tracker.csv`,
  using the same explicit controller→firm alias-map approach the cohort uses
  (cohort spec §5). Booking, Snap, Alibaba (non-IE-LSA) are expected zero;
  retained explicitly as `0` not null in the follow-on.
- **DV3 / DV4** = FOI-gated (FOI sent 2026-05-18; B-fallback locks
  2026-07-13). Same gating as the cohort panel. Written as
  `NA` with status `FOI-pending (sent 2026-05-18)`.

## 6. IV population (this pass)

- **IV1 (IE receipts) / IV3 (IE employment):** sole source = the fresh
  `bigtech_repull_2026-05-20/financials/` exports.
  - Per-firm rule: **uniform `standalone_sum_ie`** — sum standalone (U1/U2)
    accounts across all IE-domiciled entities in the corp-group view that
    pass the `country_iso = IE AND total_pct > 50.00` filter.
  - Unlike the cohort (which had 2 consolidated + 2 standalone-sum rules
    because BOI and VIEC's parents file IE-consolidated accounts), every
    Big Tech parent is non-IE and files non-IE-consolidated accounts;
    consolidated rollups would capture non-IE activity and over-state the
    IE footprint. Standalone-sum is the only correct rule across all 13.
  - **End-2025 snapshot** of canonical IE-entity set per firm (methodology
    decision 2026-05-20). Per-entity Yearly history 2017–2026 captures
    within-firm time variation; the *set* is fixed across the panel window.
    Restructuring events (Apple 2024 State Aid, ByteDance 2023, X Corp
    post-Musk, PDD/SHEIN platform changes) are documented in the per-firm
    `notes` of `data/ie/manual/bigtech_orbis_ids.csv` and surface as a
    Chapter B §4 paragraph + Chapter B §6 known-limitation.
- **IV2** = pending (mirrors cohort §6: requires currency basis decision
  before computing).
- **IV4 / IV5** = pending (unified lobbying.ie pass).
- **IV6 (EU TR spend)** = carry-over from the prior EU-27 design where
  the Big Tech firms appear in LobbyFacts; populated by the existing
  LobbyFacts/EU-TR collector in a follow-on.

Currency held as-found (same convention as cohort §6): `iv1_ccy = 'th USD'`
from Orbis Europe; no silent conversion enters the panel before the
common-currency decision.

## 7. Controls

`ctl5_dpc_lsa_flag = 1` for 9 firms (Alphabet, Apple, Meta, Microsoft,
ByteDance, X Corp, Pinterest, PDD, Roadget); `= 0` for 4 firms (Amazon,
Booking, Snap, Alibaba). `Ctl2` DPC budget + headcount and the year-FE basis
are year-level and reused from the existing project series (not re-collected).
`Ctl3` OSS share computed from the Enforcement Tracker join in the
Stage-14 follow-on. `Ctl6` Article 65 flag set in the separate EDPB
Article 65 collection.

## 8. Outputs & validation

**Outputs:**
- `data/ie/orbis/bigtech_repull_2026-05-20/` — 26 Orbis .xlsx files +
  SESSION_CHECKLIST.md + DISCREPANCY_REPORT.md
- `data/ie/manual/bigtech_orbis_ids.csv` — per-firm canonical IE-entity sets,
  uniform `iv_rule = standalone_sum_ie`, per-firm restructuring notes
- `data/ie/processed/bigtech_combined.csv` — all firms × IE entities, unified
  ownership view (built by `scripts/build_bigtech_combined.py`)
- `data/ie/processed/bigtech_panel.csv` — 104-row firm-year panel
  (built by `scripts/assemble_ie_bigtech_panel.py`)

**Scripts** (idempotent, re-runnable; read-only on `data/eu/orbis/`):
- `scripts/build_bigtech_combined.py` (mirrors `build_controls_combined.py`)
- `scripts/diff_bigtech_vs_baseline.py` (DISCREPANCY_REPORT.md vs April baseline)
- `scripts/assemble_ie_bigtech_panel.py` (mirrors `assemble_ie_control_panel.py`)

**Validation block** (assertions, fail loud):
1. exactly 104 rows; the 13 firm_ids × 8 years present, no gaps
2. `ctl5_dpc_lsa_flag` partition: 9 ones / 4 zeros, partition matches the
   parent design
3. `iv_rule` uniform `standalone_sum_ie` across all rows
4. `iv1_ccy` uniform `th USD` across all non-null IV1 cells
5. every firm-year IV1/IV3 cell either has `iv_source = 'repull_2026-05-20'`
   or is explicitly `n.a.` with a recorded reason
6. every panel firm's IE entity rollup matches `bigtech_orbis_ids.csv`'s
   canonical set (verified-set assertion, sibling to cohort test 7)
7. no value sourced from or written to `data/eu/orbis/` except read; no
   writes outside `data/ie/`

**7 pytest tests** modelled on cohort tests (`tests/test_assemble_ie_bigtech_panel.py`).

**PROCESS_LOG entry** (Stage-13 build): decision-of-the-day on the seed
strategy resolution (§2), the uniform-IV-rule choice, the end-2025 snapshot
methodology decision, the lobbying / IV2 / FOI scopings, and the
DISCREPANCY_REPORT summary.

## 9. Known limitations (to disclose in the methodology chapter)

- **End-2025 snapshot of IE-entity set** is the canonical firm membership
  across 2018–2025. Pre-2024 Apple State Aid restructure, ByteDance 2023
  restructure, X Corp post-Musk 2022, PDD/SHEIN platform structure changes,
  and any 2018–2023 entity births / deaths are recorded as per-firm notes
  but do not vary the panel's firm membership year-by-year. The within-firm
  time variation lives in per-entity Yearly-history financials, not in the
  entity set. Chapter B §6 entry.
- **CRO-name-search-class firms** (Booking, PDD, Snap, Alibaba) where no IE
  entity exists in either the April baseline or current CRO records will
  carry `iv1_ie_receipts = n.a.` and `iv3_ie_employment = n.a.` — a
  structural zero from the perspective of IE footprint. Combined with
  `ctl5_dpc_lsa_flag = 0` for 3 of the 4, these firms remain interpretable
  in the panel as the within-panel falsification group.
- **Cohort vs panel currency parity is not enforced until the
  common-currency decision.** Both panels carry IV1 as `th USD` from
  Orbis Europe; the IV2 ratio and any EUR comparisons against DV2 fines
  await the same decision the cohort spec already deferred.
- **Orbis-edition volatility (entity-continuity gap).** The April 2026
  baseline lists IE entities for Alphabet (`IE657921`), ByteDance
  (`IE635755`), X Corp (`IE503351`), Roadget/SHEIN (`IE699170`) that
  disappear from the current (May 2026) Orbis parent-seeded quick-search.
  The fresh re-pull (this build) treats these as still-valid IE entities by
  seeding via the entity BvD ID rather than the parent (anchor-walk-up).
  DISCREPANCY_REPORT.md surfaces any firm whose fresh corp-group view does
  not reproduce the entity recorded in April; such cases are read as
  candidate restructure events (substantive Chapter B §4 material) rather
  than as data errors.
- **Single-source IV at firm-level.** IV1/IV3 derive solely from Orbis
  Europe at panel-build time. The CRO is the underlying primary source
  (Orbis aggregates CRO filings) but a direct CRO cross-check is not part
  of this build — booked as a downstream follow-up if time permits.

## 10. Downstream follow-ups (not this spec)

- **Stage-14 combined panel join.** Row-concatenate the cohort panel
  (`control_cohort_panel.csv`, 32 rows) and the Big Tech panel
  (`bigtech_panel.csv`, 104 rows) into `data/ie/processed/combined_panel.csv`
  (17 firms × 8 years = 136 rows). Same script also joins DV1/DV2 from the
  Enforcement Tracker via the alias map. Cohort `sample = 'control'`,
  Big Tech `sample = 'bigtech'`. No refactor of either source panel.
- **Unified lobbying.ie collection (IV4 / IV5)** across all 17 firms in
  one method-consistent pass.
- **CSO modified GNI\* download** and IV2 compute once currency basis is set.
- **EDPB Article 65 collection** for `Ctl6` + `DV2_draft` per firm-year
  decision (IE-LSA firms only).
- **FOI return handling** — DV3 + DV4 populate without re-running the IV /
  DV1 / DV2 layer (sibling to cohort §10).
- **CRO direct cross-check** of IV1/IV3 for the 9 IE-LSA firms — primary-
  source corroboration of the Orbis aggregation; pairs naturally with the
  primary-source DV2 verification already booked in the cohort spec §10.
- **Per-firm restructure footnotes → Chapter B §4** lift the per-firm
  `notes` field from `bigtech_orbis_ids.csv` into the dissertation prose.
