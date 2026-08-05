# Design: tidy-up triple — DV1/DV2 split of ETid-1543, 17-firm lobbying re-pull, Apple C1-dedup + euro-split

**Date:** 2026-07-03
**Session:** `thesis tidy up`
**Status:** ACTIVE
**Scope:** HANDOFF next-action items 2, 3, 4 (2026-07-03 refresh). Items 1 (three-spec analysis) and 5 (supervisor brief) are explicitly out of scope this session.
**Decisions taken with Sarah (AskUserQuestion, 2026-07-03):** (a) split the €390M tracker row — decided in-session; (b) include the imputed euro-split population in item 4; (c) lobbying pass is a **full re-pull of all 17 firms**, not a controls-only increment.

---

## 1. DV1/DV2 split of tracker ETid-1543 (€390M → two decisions)

### Problem

The GDPR Enforcement Tracker carries the DPC's 4 January 2023 announcement
against Meta as **one row** (ETid-1543, controller "Meta Platforms Ireland
Limited", €390,000,000). That figure is the *combined* total of two distinct
DPC decisions adopted 31 December 2022 and announced together:

- **IN-18-5-5** — Facebook behavioural-advertising legal basis, €210M final
  (EDPB Binding Decision 3/2022);
- **IN-18-5-7** — Instagram behavioural-advertising legal basis, €180M final
  (EDPB Binding Decision 4/2022).

The repo already treats these as two decisions everywhere *except* the
tracker-derived DV layer: `data/ie/noyb_edpb/edpb_art65_corpus.csv` has
separate meta-2023 rows for BD 3/2022 (draft €36M → final €210M) and BD 4/2022
(draft €23M → final €180M). Flagged during DV3 curation (PROCESS_LOG entry 45,
"DV2 FLAG" note on the corpus ETid-1543 row).

### Decision (approach A — committed split constant)

Encode the split as a module-level constant in `scripts/bigtech_dv.py`,
applied inside `load_bigtech_fines()` **after** the IE-filter and alias-map,
**before** the (firm_id, year) aggregation:

```python
# Tracker rows that conflate multiple DPC decisions, split per primary sources.
# ETid-1543: DPC announcement 2023-01-04 ("conclusion of two inquiries into
# Meta Ireland") = Facebook IN-18-5-5 EUR 210M (EDPB BD 3/2022) + Instagram
# IN-18-5-7 EUR 180M (EDPB BD 4/2022), both adopted 2022-12-31.
# Source URLs: <DPC announcement URL already cited in dv3_inquiry_durations.csv
# row ETid-1543> + EDPB BD 3/2022, 4/2022 pages (verified at implementation).
DECISION_SPLITS: dict[str, list[dict]] = {
    "ETid-1543": [
        {"inquiry": "IN-18-5-5 (Facebook)",  "fine_eur": 210_000_000},
        {"inquiry": "IN-18-5-7 (Instagram)", "fine_eur": 180_000_000},
    ],
}
```

Application semantics:

- The matching tracker row is **replaced** by len(splits) rows, identical in
  all columns except the fine amount; each replacement row contributes 1 to
  `dv1_enf_count`.
- **Fail-loud invariants** (AssertionError): the etid key matches exactly one
  IE Big-Tech row after filtering; `sum(split fines) == tracker fine_eur_numeric`
  for that row; a `DECISION_SPLITS` key absent from the data raises (stale-key
  guard, same philosophy as the non-filer guard in the lobbying collector).
- `dv_match_basis` is unchanged (same controller string).

**Rejected:** (B) manual override CSV — a loader + data file for a single
correction is more machinery than warranted; (C) editing the raw tracker CSV —
raw source snapshots are read-only in this repo.

### Resulting values

meta-2023: `dv1_enf_count` 3 → **4** (ETid-1543 Facebook, ETid-1543 Instagram,
ETid-1578, ETid-1844); `dv2_fine_amount` unchanged at €1,595,500,000. No other
firm-year changes. `bigtech_panel.csv` and `combined_panel.csv` regenerate
with the new count; panel shapes unchanged (104 × 34, 136 × 37).

### DV3 corpus ripple

`data/ie/dpc_decisions/dv3_inquiry_durations.csv` gains one row for
**IN-18-5-7 (Instagram)** so `dv3_n_decisions` for meta-2023 remains equal to
panel `dv1` (= 4) — the convention recorded in the ETid-875 row's note.

- The new row keeps `etid = ETid-1543` (both split rows key to the same
  tracker row; `crosscheck_tracker()` merges on etid and checks each corpus
  row's `decision_date` against the tracker date within ±21d — a duplicate-etid
  corpus row is checked twice, which is correct behaviour).
- The existing ETid-1543 row's `note` is rewritten: the "DV2 FLAG" becomes a
  record of the applied split (this row = IN-18-5-5 Facebook €210M), pointing
  to `DECISION_SPLITS` and this spec.
- **Date-verification protocol (binding):** the Instagram row's
  `decision_date`, `commencement_date`, and quotes MUST be verified against
  primary sources at implementation — the DPC two-inquiries announcement and
  the EDPB BD 4/2022 / final IN-18-5-7 decision document — with source URL +
  verbatim quote per corpus convention. **No date or URL is constructed from
  memory** (auto-memory rule `feedback_verify_urls`). If no primary source
  discloses the Instagram inquiry's commencement date, the field stays blank
  ("NOT FOUND" pattern, as ETid-1094/ETid-2484): meta-2023
  `dv3_n_decisions_timed` then stays 3 and the duration mean is unchanged;
  `dv3_n_decisions` still becomes 4.
- Corpus decision count 19 → **20**; `data/ie/dpc_decisions/README.md`
  updated (row count, split provenance).
- meta-2023 `dv3_proc_days` (mean over timed decisions) is recomputed if the
  Instagram commencement is verified; downstream `combined_panel.csv` values
  refresh accordingly.

### Tests

- `tests/test_bigtech_dv.py`: pin `DECISION_SPLITS["ETid-1543"]` sums to
  390,000,000; meta-2023 `dv1_enf_count == 4`; meta-2023 `dv2_fine_amount`
  equals the pre-split value (split preserves totals — assert against the raw
  tracker sum, not a hard-coded constant); a synthetic-fixture test of the
  split application (row replacement + invariant failure paths).
- `tests/test_collect_dv3_durations.py`: corpus-pinned counts updated
  (20 decisions; meta-2023 `dv3_n_decisions == 4`).

---

## 2. Lobbying.ie — full re-pull, 13 Big Tech + 4 control firms

### Decision

Sarah chose a **full re-pull of all 17 firms** over a controls-only increment:
one uniform pull date for every iv4/iv5 value in the combined panel. The
consequence — the refreshed Big Tech pull may differ from the frozen
2026-07-02 numbers (live register; new 2025-period returns) — is accepted and
handled by an explicit diff + supersession note (below).

### Collector changes (`scripts/collect_lobbying_ie.py`)

- New committed maps, mirroring the Big Tech pattern exactly:

```python
CONTROL_FIRM_ORG_NAMES: dict[str, list[str]] = {
    "boi":         [...],   # HANDOFF-resolved: "Bank of Ireland Group plc" —
    "viec":        [...],   # "VIEC Ltd" — re-resolve live via LobbyistSearch
    "vodafone_ie": [...],   # "Vodafone Ireland" — at implementation; fail loud
    "centric":     [],      # confirmed non-filer (observed zero)
}
CONTROL_NON_FILER_QUERIES: dict[str, list[str]] = {
    "centric": ["Centric Health", "Primacare", "Centric"],
}
```

  The HANDOFF names are *candidates*, not committed facts: implementation
  re-resolves each via `LobbyistSearch/Get` and commits the exact registered
  strings returned; a non-match raises. Empty list = non-registrant, confirmed
  through `confirm_non_filer()` (raises if any variant matches).
- `main()` pulls all 17 firms in one run and writes:
  - `data/ie/lobbying_ie/lobbying_bigtech.csv` — 13 Big Tech firms (refreshed,
    same filename → no assembler change);
  - `data/ie/lobbying_ie/lobbying_controls.csv` — **new**, 4 control firms
    (same schema: `firm_id,year,iv4_lobby_activity,iv5_lobby_reach`; observed
    zeros for non-filers per the complete-statutory-register rationale);
  - `returns_raw/<firm_id>.json` for every filer (refreshed + new);
  - `pull_manifest.json` — single manifest covering all 17 firms, stamped with
    the new pull date.
- Pure functions (`firm_year_ivs`, `slim_return`, `is_senior`, …) are shared
  unchanged; the only structural change is the two-CSV write split and the
  control maps.

### Big Tech drift protocol

After the re-pull, diff the refreshed `lobbying_bigtech.csv` against the
committed entry-43 version (git diff). If any iv4/iv5 value changed, the
PROCESS_LOG entry records the delta table and marks the entry-43 values
superseded; `assemble_bigtech_panel.py` is re-run either way so the panel and
the CSV never diverge.

### Control assembler changes (`scripts/assemble_ie_control_panel.py`)

- Replace the hardcoded `iv4/iv5 = NaN` block with a loader: left-join
  `lobbying_controls.csv` on (firm_id, year) if the file exists; **NaN
  fallback if absent** (unobserved ≠ 0 — mirrors the Big Tech assembler's
  loader contract).
- `validate()`: when the file is present, assert iv4/iv5 are non-null for all
  32 rows and non-negative integers (register completeness ⇒ observed values
  or observed zeros).
- Console summary line updated (drop "IV4/IV5: pending (unified lobbying
  pass)").

### Downstream

Re-run order: `assemble_bigtech_panel.py` → `assemble_ie_control_panel.py` →
`build_combined_panel.py`. Combined shape stays 136 × 37 (columns already
exist). REPRODUCE.md Stage 13 updated to describe the 17-firm pull + the two
output CSVs.

### Tests

- `tests/test_collect_lobbying_ie.py`: control-map contract tests (keys =
  {boi, viec, vodafone_ie, centric}; centric empty + present in
  CONTROL_NON_FILER_QUERIES; no firm_id overlap with FIRM_ORG_NAMES); the
  two-CSV writer split as a pure function if refactored, else covered by the
  assembler-side tests.
- `tests/test_assemble_ie_control_panel.py`: iv4/iv5 join populated from a
  fixture `lobbying_controls.csv`; NaN fallback when the file is absent.

---

## 3. Apple C1-dedup robustness pass + imputed euro-split

### 3a. Apple C1-dedup (Adaptation-3 follow-through)

Apple's primary IE entity `IE076941` (Apple Operations International Ltd)
files C1 **global consolidated** accounts (~€134–228bn across the window,
€199.5bn max) that likely absorb the other Apple IE subsidiaries' receipts —
the known double-count risk documented as Adaptation 3 in
`assemble_bigtech_panel.py` and PROCESS_LOG entry 41. The primary panel keeps
sum-all (unchanged); this pass quantifies the alternative.

New script `scripts/robustness_apple_c1.py`:

- Reads `data/ie/orbis_bigtech_2026-07-02/bigtech_orbis_tidy.csv` (read-only),
  filters `parent == "apple"`.
- Per year 2018–2025 computes IV1 two ways: **(i) primary** sum-all (must
  reproduce the panel's `iv1_ie_receipts` for apple — cross-checked against
  `bigtech_panel.csv`, fail-loud); **(ii) ex-AOI** — exclude `IE076941`, sum
  the remaining standalone entities.
- Recomputes `iv2_receipts_over_gnistar` and `iv2_gdp` under (ii) from
  `data/ie/cso/cso_macro.csv` (same formula as the assemblers).
- Writes `outputs/ie/apple_c1_dedup_robustness.csv` (tidy: year, iv1_primary,
  iv1_ex_aoi, iv2_primary, iv2_ex_aoi, iv2_gdp_primary, iv2_gdp_ex_aoi,
  n_entities_included) and `outputs/ie/apple_c1_dedup_robustness.md` (short
  appendix-ready table + interpretation paragraph, including the headline
  "iv2 peaks at 0.85 under sum-all vs X under ex-AOI").
- The panel itself is **not modified** by this script.

### 3b. Imputed euro-split (Adaptation-2 removal)

The deferral reason is gone: the control panel is EUR (entry 44) and the
stored `imputation_benchmark` is already EUR-based (1327.12 th EUR/employee,
control-cohort-anchored, entry 44.3). In `assemble_bigtech_panel.py`:

- `iv1_local_imputed = iv3_ie_employment × imputation_benchmark`
- `iv1_routed_imputed = max(iv1_ie_receipts − iv1_local_imputed, 0)` (floored
  at 0 per spec §6)
- NaN propagation: `iv1_local_imputed` is NaN where iv3 is NaN;
  `iv1_routed_imputed` is NaN where either iv1 or the local term is NaN.
- The Adaptation-2 docstring block is rewritten to record the population and
  its date (deferral language removed).
- Columns remain **robustness/appendix only** per the Big Tech spec §6 —
  never in a headline specification.

### Tests

- New `tests/test_robustness_apple_c1.py`: fixture-based arithmetic (ex-AOI
  excludes exactly `IE076941`; primary reproduces sum-all; iv2 recompute).
- `tests/test_assemble_bigtech_panel.py`: euro-split identity
  (`local + routed == iv1` where nothing floored/NaN), floor-at-zero case,
  NaN propagation cases.

---

## 4. Cross-cutting: run order, documentation, verification

1. **Implementation order:** §1 split (+ DV3 corpus row) → §2 collector +
   re-pull → §3a script + §3b assembler change → regenerate panels
   (`assemble_bigtech_panel` → `assemble_ie_control_panel` →
   `build_combined_panel`) → full `pytest` (56 tests + new ones, all green).
2. **TDD throughout** (superpowers:test-driven-development); network pull
   excepted (exercised by `main()`, per the existing collector pattern).
3. **Primary-source verification** (Instagram dates, lobbying org names) is
   done live during implementation; nothing constructed from memory.
4. **Documentation at close:** `research-decision-log` → PROCESS_LOG entries
   (DV2 split w/ SUPERSEDES on entry 45's flag; lobbying re-pull w/ drift
   table; Apple dedup + euro-split w/ SUPERSEDES on Adaptation-2 deferral);
   `research-check-staleness` sweep ("19 decisions", "11/13 firm-years",
   "IV4/IV5: pending", Adaptation-2/3 language, HANDOFF, CLAUDE.md session
   history, REPRODUCE.md stages); HANDOFF refresh.
5. **Git hygiene:** stage explicit paths only (never `git add -A`,
   auto-memory `feedback_subagent_explicit_git_add`); commit per logical unit
   (split / lobbying / apple+euro-split / docs).
