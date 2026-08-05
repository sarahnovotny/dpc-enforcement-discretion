# `data/ie/dpc_capacity/` — ctl2 DPC capacity corpus

## What's here

`dpc_capacity.csv` — a hand-curated, cited corpus of the DPC's **annual
budget (EUR) and year-end headcount**, one row per year 2018–2025, used to
populate `ctl2_dpc_budget` / `ctl2_dpc_headcount` in the analysis panel.

Capacity is a property of the **year**, not the firm: `apply_ctl2()` fills
both columns for every panel row (Big Tech and control alike) via a year-level
left join. See `scripts/collect_dpc_capacity.py` and the design spec:
`docs/superpowers/specs/2026-07-04-ctl-batch-design.md` §1.

## Why a curated corpus (and what "reproducible" means here)

There is no API or machine-readable time series for the DPC's budget or
headcount. The figures live in prose/tables inside the DPC's own Annual
Reports (dataprotection.ie), every year 2018–2025 — the Oireachtas's Revised
Estimates Volumes (gov.ie) are used only as corroboration, not as a primary
source (see "ctl2 fix" under Definitions below for why an earlier version of
this corpus used them as a fallback `budget_src` for 2024–2025, and why that
was corrected). So the reproducible artifact is this corpus, where **every
value carries a `*_src` URL and a `*_quote`** (the same pattern as
`dv3_inquiry_durations.csv` and `edpb_art65_corpus.csv`). Reproducibility =
*independently verifiable from cited primary sources*, not a re-runnable
scraper.

Every value was fetched and verified against a primary source on 2026-07-04
before entry (the 2024/2025 budget rows were re-fetched and re-verified
directly against the DPC's own Annual Reports on 2026-07-04, per the ctl2
fix described under Definitions). Unverifiable or undisclosed values are
left **blank** (→ NaN downstream), never guessed.

## Definitions and measurement rules

- **`budget_eur`** — the DPC's annual funding **allocation** in EUR, taken
  directly from the DPC's own Annual Report for every year 2018–2025 (the
  "DPC Funding and Staffing" / "Corporate Affairs" / "Funding and
  Administration" section — the heading text and Vote number changed over
  time, but every year's AR discloses a figure; see "ctl2 fix" below for how
  this was confirmed for 2024–2025). Where the report states both an
  estimate and an outturn, the **estimate/allocation** is used.
  - **Basis is not uniform across the series** (documented, not corrected):
    2018–2023 AR figures are stated **gross** (pay + non-pay expenditure,
    before the Appropriations-in-Aid deduction — none of these reports in
    fact disclosed an outturn separately from the "gross estimate
    provision"). 2024–2025 AR figures are stated **net** of
    Appropriations-in-Aid — confirmed by cross-checking each year's AR
    figure against the Oireachtas's Revised Estimates for Public Services
    (Vote 44/43, Data Protection Commission) for the same year, whose own
    "net" line matches the AR exactly while its "gross Programme A total"
    line is about 1% higher (2024: €28.411M gross vs €28.126M net; 2025:
    €29.411M gross vs €29.120M net). Each affected row's `note` carries the
    REV figure as corroboration.
  - **ctl2 fix, 2026-07-04**: an earlier version of this corpus claimed the
    DPC's own Annual Report "states no funding figure at all" for 2024 and
    2025, and substituted the Revised Estimates gross total as `budget_src`
    for those two rows. That premise was **false** — both ARs do state a
    funding figure, just under a renamed section heading ("Funding and
    Administration – Vote 44" in AR2024, p.17; "Funding and
    Administration—Vote 43 (Previously Vote 44)" in AR2025, p.16 — the Vote
    was renumbered 44→43 between the two reports). Both PDFs were re-fetched
    directly from dataprotection.ie and the figures re-cited to the AR
    itself; the Revised Estimates PDFs are retained in each row's `note` as
    corroboration only, no longer as `budget_src`. (`assets.gov.ie`, hosting
    the REV PDFs, blocks the harness's automated web-fetch tool with a 403;
    those PDFs were retrieved via a direct HTTP GET (`curl`) instead —
    content was verified as a valid, complete government PDF before use. The
    dataprotection.ie AR PDFs fetch normally.)
- **`headcount`** — staff numbers **at year-end**, as published, always in
  **persons** (not WTE) — no year in this series switches measure, so no
  per-row WTE caveat is needed.

## The 2018 period

The DPC was established **25 May 2018** under the Data Protection Act 2018.
Its first Annual Report covers **25 May – 31 December 2018** only; the
pre-25-May-2018 period belongs to the predecessor Office of the Data
Protection Commissioner (ODPC) and is not mixed into the 2018 row. The
budget and headcount figures used are both **as-of-31-December-2018**
(year-end) snapshots from that report, consistent with every later year's
year-end convention.

## Known cross-source discrepancies (flagged, not reconciled)

- The Revised Estimates for Public Services 2024's own "2023 Estimate"
  comparator column shows **€26.907M** for Vote 44 — about €0.54M higher than
  the **€26.364M** "2023 gross estimate provision" stated in the DPC's own 2023
  Annual Report. The two documents are prepared by different bodies (DPER vs
  the DPC) on different timelines, and the discrepancy is not resolved here;
  2018–2023 use the DPC's own Annual Report as primary regardless.
- **Gross vs net basis, 2024–2025** (see "Definitions" above): the AR-stated
  figures for these two years are net of Appropriations-in-Aid, while
  2018–2023's AR-stated figures are gross — a ~1% basis inconsistency,
  documented in each row's `note`, not corrected.

## Columns

| column | meaning |
|---|---|
| `year` | calendar year (2018–2025) |
| `budget_eur` (+`_src`, `_quote`) | annual funding allocation, EUR — gross 2018–2023, net 2024–2025 (see "Definitions" above) |
| `headcount` (+`_src`, `_quote`) | staff numbers at year-end, persons |
| `note` | period caveats, cross-source discrepancies, and (2024/2025) the ctl2-fix correction history |

## Sources fetched, by year

| Year | Budget | Headcount | Source URL |
|---|---|---|---|
| 2018 | €11.7m | 110 | dataprotection.ie AR "25 May – 31 December 2018", p.91 |
| 2019 | €15.2m | 140 | dataprotection.ie AR 2019, p.77 |
| 2020 | €16.9m | 145 | dataprotection.ie AR 2020, p.78 |
| 2021 | €19.1m | 190 | dataprotection.ie AR 2021, p.104 |
| 2022 | €23.234m | 196 | dataprotection.ie AR 2022, p.53 |
| 2023 | €26.364m | 210 | dataprotection.ie AR 2023, p.90 |
| 2024 | €28.126m (net) | 251 | dataprotection.ie AR 2024, "Funding and Administration – Vote 44" p.17 (budget); Foreword p.4 / HR table p.110 (headcount). REV2024 gross (€28.411M) kept in `note` as corroboration only. |
| 2025 | €29.120m (net) | 295 | dataprotection.ie AR 2025, "Funding and Administration—Vote 43 (Previously Vote 44)" p.16 (budget); p.113 / HR table p.114 (headcount). REV2025 gross (€29.411M) kept in `note` as corroboration only. |

Exact URLs are in `dpc_capacity.csv`'s `budget_src` / `headcount_src` columns.

## How it's consumed

`scripts/collect_dpc_capacity.py`'s `load_capacity()` reads this file
(stripping `#` comment lines), validates schema/uniqueness/positivity, and
enforces the citation contract (every non-blank value has a `*_src` +
`*_quote`). `apply_ctl2()` year-joins onto the combined panel, filling
`ctl2_dpc_budget` / `ctl2_dpc_headcount` for every row. `build_combined_panel.py`
calls `apply_ctl2()` immediately after `apply_dv3()`. Tests:
`tests/test_collect_dpc_capacity.py`.

## Coverage (as of 2026-07-04)

8/8 years populated for both `budget_eur` and `headcount` — including 2025,
whose Annual Report was checked and found **already published** (30 June
2026), contrary to the possibility flagged in the task brief.
