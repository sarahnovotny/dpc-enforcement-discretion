# `data/ie/guo_public/` — ctl1 GUO parent-size corpus (public filings basis)

## What's here

`guo_size_public.csv` — a hand-curated, cited corpus of **parent (GUO)
consolidated revenue and employee headcount** for the 13 Big Tech panel firms,
fiscal years ending 2018–2025: **97 rows** (84 `filing`, 13 `press`).

It is the source for `ctl1_global_size` (global parent size control). A
converter (`scripts/collect_guo_size.py`, Task 4 of the ctl batch) applies
year-end ECB FX to produce `guo_size_th_eur.csv` in the assembler-expected
schema. The `employees` column is curated for reference but **not projected
into the panel** (the assembler's ctl1 uses turnover only; deferred YAGNI).

**Basis note (PROCESS_LOG obligation):** this corpus makes `ctl1_global_size`
**public-filings-based, not Orbis-consolidated** — a documented deviation from
the Big Tech spec §8. Decision taken with Sarah 2026-07-04; an Orbis re-basing
remains optional future work. See
`docs/superpowers/specs/2026-07-04-ctl-batch-design.md` §3.

## Why a curated corpus (and what "reproducible" means here)

Same contract as the sibling corpora (`dv3_inquiry_durations.csv`,
`edpb_art65_corpus.csv`, `dpc_capacity.csv`): **every row carries the source
URL actually fetched at curation time plus a verbatim quote or precise figure
reference** (e.g. "10-K FY2022, Consolidated Statements of Operations, Total
revenues $282,836m"). Reproducibility = *independently verifiable from cited
primary sources*, not a re-runnable scraper. **No figure is entered from
memory; a firm-year with no citable revenue figure gets NO row** (the loader
treats absence as NaN — never guessed, never zero).

Curated 2026-07-04 via a four-way research fan-out (US large-cap 10-K filers;
US mid-cap + Twitter 10-K filers; CN 20-F filers; private parents via press),
with controller spot-verification of sample rows from every group re-fetched
directly against the cited sources before commit.

## Columns

| column | meaning |
|---|---|
| `firm_id`, `year` | panel keys; `year` = calendar year the fiscal year **ends** in |
| `revenue_m` | total consolidated revenue in **millions of native currency** |
| `revenue_ccy` | `USD` or `CNY` — the currency the source itself reports |
| `employees` | parent consolidated headcount **from the same source**, where stated; blank otherwise |
| `fiscal_year_end` | ISO date of the fiscal-period end |
| `src` | URL actually fetched at curation (SEC EDGAR filing document, or press article) |
| `quote` | verbatim sentence or precise figure reference locating the number in the source |
| `src_quality` | `filing` (audited SEC 10-K/20-F) or `press` (named + dated outlet; leak/estimate-level) |
| `note` | entity/provenance caveats, units conversions, restatement or projection flags |

### `src_quality` vocabulary

- **`filing`** — audited annual filing fetched from SEC EDGAR (10-K or 20-F,
  including a filed exhibit of the same accession). All listed parents.
- **`press`** — best citable public figure from a **named, dated outlet**
  (Reuters, Bloomberg, WSJ, CNBC, SCMP, FT via Retail Week, Fortune,
  MediaPost), each stating its own provenance (internal memo, people familiar,
  company statement). Private parents only. **The analysis session should run
  a robustness pass excluding `press` rows** (analytic note per the design
  spec — not implemented here).

## Per-firm listing status and fiscal-year mapping

Panel `year` = **calendar year in which the fiscal year ends**.

| firm_id | parent entity | source class | FY end | mapping | coverage |
|---|---|---|---|---|---|
| alphabet | Alphabet Inc. | 10-K (`filing`) | 31 Dec | FY = panel year | 2018–2025 (8/8) |
| amazon | Amazon.com, Inc. | 10-K (`filing`) | 31 Dec | FY = panel year | 2018–2025 (8/8) |
| apple | Apple Inc. | 10-K (`filing`) | late Sep (last Sat) | FY ending Sep Y → panel Y | 2018–2025 (8/8) |
| microsoft | Microsoft Corporation | 10-K (`filing`) | 30 Jun | FY ending Jun Y → panel Y | 2018–2025 (8/8) |
| meta | Meta Platforms, Inc. (fka Facebook, Inc.) | 10-K (`filing`) | 31 Dec | FY = panel year | 2018–2025 (8/8) |
| booking | Booking Holdings Inc. | 10-K (`filing`) | 31 Dec | FY = panel year | 2018–2025 (8/8) |
| snap | Snap Inc. | 10-K (`filing`) | 31 Dec | FY = panel year | 2018–2025 (8/8) |
| pinterest | Pinterest, Inc. | 10-K (`filing`) | 31 Dec | FY = panel year | 2018–2025 (8/8); FY2018 from the FY2019 10-K's audited comparative column (IPO Apr 2019, no FY2018 10-K exists) |
| alibaba | Alibaba Group Holding Ltd | 20-F (`filing`), **CNY** | **31 Mar** | see caveat below | 2018–2025 (8/8) |
| pdd | PDD Holdings Inc. (fka Pinduoduo Inc.) | 20-F (`filing`), **CNY** | 31 Dec | FY = panel year | 2018–2025 (8/8) |
| xcorp | Twitter, Inc. → X Corp | 10-K 2018–2021 (`filing`); **private post-Oct-2022** → `press` | 31 Dec | FY = panel year | 2018–2021 + 2023–2025; **2022: no row** |
| bytedance | ByteDance Ltd. | private → `press` | 31 Dec (assumed) | FY = panel year | 2018–2024; **2025: no row** |
| roadget | Roadget Business Pte. Ltd. (SHEIN) | private → `press` | 31 Dec (assumed) | FY = panel year | 2021, 2022, 2024 only |

### Alibaba fiscal-year mapping caveat

Alibaba's fiscal year ends **31 March**: the FY ending 31 Mar Y covers
**Apr (Y−1) – Mar Y** and maps to **panel year Y**. E.g. the 20-F for the
fiscal year ended 2022-03-31 (Alibaba's own "fiscal year 2022") supplies the
**panel year 2022** row, even though 9 of its 12 months fall in calendar 2021.
Alibaba's internal FY label happens to equal the panel year (both keyed to the
FY-end calendar year), so no relabelling was needed — but the period-end
*date* in each filing, not the label, is what assigned the panel year.

## Units and source quirks (recorded per-row in `note`)

- **PDD** files statements in **thousands of RMB** → `revenue_m` = filed
  figure ÷ 1,000 (e.g. FY2018 RMB 13,119,990k → 13,119.99m).
- **Snap, Pinterest, Twitter** file in **thousands of USD** → converted to
  millions with 3 decimals (e.g. Snap FY2018 $1,180,446k → 1,180.446m).
- **Alibaba FY2025**: the 20-F (`baba-20250331.htm`) incorporates Item 6.D and
  the financial narrative **by reference** to the "2025 Hong Kong Annual Report
  (adjusted version)" filed as **Exhibit 15.5 of the same accession**
  (0000950170-25-090161); the row cites that exhibit directly.
- **meta-2022 headcount** (86,482) is stated in the 10-K's **MD&A Financial
  Highlights**, not the Human Capital section; the filing notes it still
  includes most of the ~11,000 employees of the Nov-2022 layoff.
- **xcorp 2020/2021 employees** are the filings' stated thresholds ("over
  5,500" / "over 7,500"), recorded as lower bounds.
- **roadget-2021 is the one CNY press row** (all other CNY rows are
  Alibaba/PDD): the Reuters exclusive reports the native figure as "around 100
  billion yuan ($15.7 billion)" — the native CNY figure is recorded and the
  article's own USD conversion noted, rather than converting on Reuters'
  behalf.
- **Press-row projections flagged**: xcorp-2023 (Bloomberg/Fortune, Dec-2023
  pre-year-end derivation) and xcorp-2025 (Bloomberg via MediaPost, Dec-2025
  projection) are near-year-end projections, not audited actuals — see their
  `note` fields.
- **Paywall syndication**: where a primary outlet blocks automated fetch
  (reuters.com, bloomberg.com, wsj.com, cnbc.com occasionally), the row cites a
  syndicated copy that itself names the primary outlet (Yahoo Finance,
  Investing.com, NBC LA, SCMP wire copy) — the URL cited is the page actually
  fetched and verified.

## No-row rule and known gaps (as of 2026-07-04)

A firm-year appears **only** if a citable revenue figure was fetched and
verified. Absence = NaN downstream, never 0, never a guess. Searched but
**nothing citable** (hence no row):

- **xcorp-2022** — no 10-K exists post-privatisation (Oct 2022) and the widely
  circulated "$4.4bn" traces only to an aggregator chain (Social Media Today →
  Investopedia), below the named-outlet bar.
- **bytedance-2025** — Bloomberg's May-2025 ~$186bn was a forward-looking
  internal *target*; 2026 full-year coverage gave growth percentages only. (An
  SCMP town-hall report, 2025-08-02, does put headcount at ~120,000 — an
  employees-only observation that cannot carry a corpus row under the
  revenue-required schema, so it is preserved here instead:
  <https://www.scmp.com/tech/big-tech/article/3320488/tiktok-owner-bytedance-finds-median-service-length-employees-about-3-years>.)
- **roadget 2018–2020** — Roadget was not yet SHEIN's operating entity (est.
  2019; operating the global site since late 2021 per Reuters) and only
  aggregator figures circulate for SHEIN itself.
- **roadget-2023** — FT-verified profit (~$2bn) and GMV (~$45bn) exist, but the
  circulating "$32bn revenue" appears only on aggregators — dropped.
- **roadget-2025** — only a company-disputed Bloomberg Q1 figure.
- **SHEIN/Roadget entity caveat**: press rows describe the SHEIN group; only
  the 2021 Reuters exclusive names Roadget Business Pte. Ltd. explicitly. Each
  row's `note` flags the entity match.

## How it's consumed

`scripts/collect_guo_size.py` (ctl batch Task 4) reads this corpus +
`data/ie/manual/ecb_fx_yearend.csv` (year-end ECB reference rates, USD and
CNY), computes `guo_turnover_th_eur = revenue_m × 1000 × eur_per_ccy(year)`,
and writes `guo_size_th_eur.csv` (`firm_id, year, guo_turnover_th_eur`), which
`assemble_bigtech_panel.py` joins as `ctl1_global_size`. Year-end FX (vs
fiscal-period-average) is a documented simplification — immaterial for a
log-scale control.
