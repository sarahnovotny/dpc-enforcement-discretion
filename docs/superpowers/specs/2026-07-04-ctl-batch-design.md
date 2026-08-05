# Design: ctl batch — DPC capacity series (ctl2), OSS share (ctl3), GUO size from public filings (ctl1)

**Date:** 2026-07-04
**Session:** `thesis tidy up` (continued)
**Status:** ACTIVE
**Purpose:** Populate the three control columns that block or weaken Spec B (the H2 capacity test) ahead of the three-spec analysis: `ctl2_dpc_budget`/`ctl2_dpc_headcount` (all-NaN), `ctl3_oss_share` (NaN for Big Tech), `ctl1_global_size` (0/104 — the July Orbis session never exported `bigtech_guo_size.csv`; confirmed absent on disk 2026-07-04).
**Decision taken with Sarah (AskUserQuestion, 2026-07-04):** ctl1 goes the **public-filings proxy** route (not an authenticated Orbis GUO pull, not dropped). Orbis-basis upgrade remains optional future work.

All three land as **curated cited corpora** — the pattern established by `dv3_inquiry_durations.csv` and `edpb_art65_corpus.csv`: every value carries a source URL actually fetched at curation time plus a verbatim quote; unverifiable values stay blank (never guessed); deterministic offline loaders project the corpora onto the panels. **No date, URL, or figure is constructed from memory** (auto-memory rule `feedback_verify_urls`).

---

## 1. ctl2 — DPC capacity series

### Corpus

`data/ie/dpc_capacity/dpc_capacity.csv` (+ `README.md` provenance note), one row per year 2018–2025:

```
year, budget_eur, budget_src, budget_quote, headcount, headcount_src, headcount_quote, note
```

- **budget_eur** — the DPC's annual funding/grant allocation in EUR as stated by the DPC's own annual report for that year (primary source: dataprotection.ie annual reports; an Estimates/press-release figure may substitute only if the annual report does not state one — recorded in `note`). If the report states both allocation and outturn, use the **allocation** and note the other.
- **headcount** — staff numbers **at year-end** as published in the same report. If the published measure is WTE rather than persons (or switches mid-series), record the measure in `note` — consistency of measure across years is preferred over mixing.
- 2025: from the DPC Annual Report 2025 if published; otherwise blank (NOT-FOUND pattern, like the DV3 corpus).
- Comment lines start `#`; every non-blank value has `*_src` + `*_quote`.

Rejected alternatives: FRA/EDPB cross-country compilations (secondary sources; the DPC's own reports are primary and IE-specific); a PDF-parsing pipeline (8 values — curation is cheaper, and citable line-by-line).

### Loader + join

`scripts/collect_dpc_capacity.py`:

- `load_capacity(path) -> DataFrame` — strips `#` comments, asserts schema, unique years, numeric non-negative values where present.
- `apply_ctl2(panel, path) -> DataFrame` — year-level left-join filling `ctl2_dpc_budget` / `ctl2_dpc_headcount` for **every** row (Big Tech and control alike — capacity is a property of the year, not the firm). Row count unchanged; years absent from the corpus stay NaN.

Join point: `build_combined_panel.py`, immediately after `apply_dv3` (same pattern — the combined panel is the analysis artifact; the two source panels keep their NaN placeholder columns).

### Analytic note (stated here so the analysis session inherits it)

ctl2 is **year-level**: in the firm-FE + year-FE specification it is collinear with the year dummies and drops. It identifies only in the pooled and RE specifications — which is precisely where Spec B's H2 conditional-null signature (β_footprint ≈ 0 ∧ β_capacity > 0) is read. This is inherent to the design, not a data defect; Ch B must say so.

### Tests

Fixture-based: schema/comment handling, year join, NaN for missing years, fail-loud on duplicate years. Real-corpus pins after curation: row count; two hand-verified year values (budget + headcount) as regression guards.

---

## 2. ctl3 — OSS share for Big Tech decisions

### Corpus

`data/ie/dpc_decisions/decision_oss_flags.csv` — **separate file** from `dv3_inquiry_durations.csv` (keeps that corpus's schema and tests untouched), one row per Big-Tech decision counted in DV1 (15 rows):

```
etid, inquiry_ref, firm_id, year, controller, oss, oss_src, oss_quote, note
```

- **oss** — 1 if the decision is an Article-60 cross-border (one-stop-shop) decision, 0 if purely domestic. Cited per decision from the EDPB Article-60 final-decision register entry or the decision text ("cross-border processing").
- `inquiry_ref` (e.g. `IN-18-5-5` / `IN-18-5-7`) disambiguates the two split rows sharing `etid=ETid-1543`.
- The 15 decisions (must reconcile with panel DV1): xcorp-2020 ×1; meta-2021 ×2 (incl. the ETid-875 €0 intention notice — flagged per its underlying inquiry); meta-2022 ×3; meta-2023 ×4 (post-split); bytedance-2023 ×1; meta-2024 ×2; microsoft-2024 ×1; bytedance-2025 ×1.
- Expectation is that most or all flags are 1 — **verified per decision, never assumed**.

### Loader + join

New `scripts/collect_oss_flags.py` (separate concern from the capacity loader):

- `load_oss_flags(path) -> DataFrame` — schema, oss ∈ {0,1}, every row cited.
- `firm_year_oss(df) -> DataFrame` — `ctl3_oss_share` = mean(oss) per (firm_id, year), plus `oss_n_decisions` for the consistency check.
- `apply_ctl3(panel, path) -> DataFrame` — fills `ctl3_oss_share` for **Big Tech rows only** (control rows keep their existing 0 — all-domestic by construction). **NaN where the firm-year has no enforcement** (a share of zero decisions is undefined; spec-consistent with "populated from the DV cross-check where determinable; else NaN"). **Fail-loud consistency check:** for every Big Tech firm-year with `dv1_enf_count > 0`, the corpus must contain exactly `dv1_enf_count` rows — a corpus/panel mismatch (e.g. after a future tracker refresh) raises instead of silently mis-averaging.

Join point: `build_combined_panel.py`, after `apply_ctl2`.

### Tests

Fixture: share arithmetic (mixed 1/0), NaN-when-no-enforcement, control rows untouched, fail-loud count mismatch. Real-corpus pins: 15 rows; meta-2023 has 4 rows; every row has src + quote.

---

## 3. ctl1 — GUO size from public filings

### Corpus

`data/ie/guo_public/guo_size_public.csv` (+ `README.md` with per-firm fiscal-year and listing notes), up to 13 firms × 8 years:

```
firm_id, year, revenue_m, revenue_ccy, employees, fiscal_year_end, src, quote, src_quality, note
```

- **revenue_m** — GUO (ultimate parent) consolidated revenue in **millions of native currency**, from audited public filings where the parent is listed (10-K / 20-F / annual report). `revenue_ccy` ∈ {USD, CNY, …} as filed.
- **Fiscal-year mapping:** panel `year` = the calendar year in which the fiscal year **ends** (Apple FY ends late Sep → panel year of that Sep; Microsoft FY ends 30 Jun → panel year of that Jun). `fiscal_year_end` records the actual date; the mapping is documented per firm in the README.
- **Private parents** (ByteDance, Roadget/SHEIN, X Corp post-2022; Twitter Inc. is a filing source for 2018–2021): where no filing exists, the best *citable* public figure (named outlet, dated article) may be used with `src_quality = press`; where nothing citable exists, **no row** (loader treats absence as NaN — never guessed).
- **src_quality** ∈ {`filing`, `press`} — the analysis session should run a robustness pass excluding `press` rows (recorded as an analytic note, not implemented here).
- **employees** — parent consolidated headcount from the same source where stated; curated for reference but **not projected into the panel** (the assembler's ctl1 uses turnover only; adding an employees column to the panel is deferred YAGNI).

### FX + converter

- Extend `scripts/collect_ecb_rates.py` to **also** write `data/ie/manual/ecb_fx_yearend.csv` (`year, ccy, eur_per_ccy` for USD and CNY, ECB reference rates via the same Frankfurter API). The existing `ecb_usd_eur_yearend.csv` is **unchanged** (the control assembler consumes it).
- New `scripts/collect_guo_size.py`: reads the corpus + FX file, computes `guo_turnover_th_eur = revenue_m × 1000 × eur_per_ccy(year)`, writes `data/ie/guo_public/guo_size_th_eur.csv` with exactly the assembler-expected schema (`firm_id, year, guo_turnover_th_eur`).
- `assemble_bigtech_panel.py`: repoint the existing `GUO_SIZE` constant to `data/ie/guo_public/guo_size_th_eur.csv`. The join logic is already written and graceful-on-absent; no other assembler change.

### Basis change (PROCESS_LOG obligation)

`ctl1_global_size` is now **public-filings-based, not Orbis-consolidated** — a documented deviation from the Big Tech spec §8 ("Orbis GUO consolidated"). The PROCESS_LOG entry carries the SUPERSEDES note and the rationale (July session never exported the GUO view; public filings are collectible without an authenticated session and are independently verifiable); an Orbis re-basing remains optional future work. Year-end FX (vs fiscal-period-average) is a documented simplification — immaterial for a log-scale control.

### Tests

Fixture: conversion arithmetic (USD and CNY), fiscal-year rows land on the right panel year, absent firm-years → NaN in the panel, `src_quality` vocabulary. Real-corpus pins: two hand-verified converted values; every row cited.

---

## 4. Verification protocol (binding, all three corpora)

1. Research subagents fetch sources live (DPC annual reports; EDPB Article-60 register; SEC EDGAR / HKEX / annual-report PDFs; named press for private parents). Every recorded value carries the URL **actually fetched** + a verbatim quote or precise figure reference (page/table for PDFs).
2. The controller spot-verifies a sample from each corpus against the cited sources before commit (the DV3-curation pattern).
3. Anything unverifiable stays blank / row omitted. Blank cells are honest; guessed cells are defects.

## 5. Cross-cutting

- **Branch:** `thesis/ctl-batch` from `main` (session precedent).
- **Run order at the end:** `collect_ecb_rates.py` (FX) → `collect_guo_size.py` → `assemble_bigtech_panel.py` → `assemble_ie_control_panel.py` (unchanged, re-run for freshness) → `build_combined_panel.py` (applies DV3 → ctl2 → ctl3) → full pytest.
- **Shapes:** all three columns already exist in the panels — combined stays **136 × 37**. Coverage targets: ctl2 ≥ 7/8 years × 136 rows; ctl3 = 8 Big Tech enforcement firm-years populated, rest NaN (controls 0); ctl1 ≥ the 8 listed parents' firm-years, private-parent coverage best-effort with `src_quality` flags.
- **After this batch:** Spec A *and* Spec B are both runnable (iv6 remains the only unjoined robustness IV — optional, documented).
- **TDD throughout;** network work is one-time curation, captured in the corpora.
- **Documentation at close:** PROCESS_LOG entries (ctl2 source/measure choices; ctl3 coding rule; ctl1 basis change w/ SUPERSEDES) via `research-decision-log`; `research-check-staleness` sweep ("ctl1/ctl2/ctl3 … still pending" mentions in REPRODUCE §13.4, HANDOFF, CLAUDE.md); REPRODUCE.md new Stage 15 (+ §14.6 drift rows for the three new sources — all Low-drift: annual publications); HANDOFF refresh.
- **Git:** explicit paths only; commit trailer per session convention.
