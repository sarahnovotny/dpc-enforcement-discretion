# `data/ie/cro/linkedin_477441/` — LinkedIn Ireland Unlimited Company CRO gap-fill (Mod 24)

## What this closes

Peer review **Moderate 24** (`private_notes/peer_review_claude_2026-07-06.md`):
Microsoft's DPC enforcement DVs (DV1/DV2) already include the 2022 decision
against **LinkedIn Ireland Unlimited Company** (CRO no. **477441**, the DPC's
€310M behavioural-advertising fine) — LinkedIn is a wholly-owned Microsoft
subsidiary, folded into `firm_id="microsoft"` throughout the panel. But the
IV side (`iv1_ie_receipts`, `iv3_ie_employment`) never captured an IE477441
Orbis record: entry 43's Orbis census (2026-07-02) found IE477441 **gone**
from that Orbis edition, and the 2026-07-06 Orbis re-check
(`data/ie/orbis/2026-07-06_linkedin_check/`) confirmed the record that *does*
reappear (IE477442) is a **separate, non-operating shell** (GUO Microsoft, no
turnover, 0 employees) — not IE477441. Net effect: Microsoft's enforcement
numerator included LinkedIn's footprint but its footprint denominator did not
— a numerator/denominator perimeter mismatch.

This directory reconstructs IE477441's own turnover and average-employee
figures directly from its **CRO-filed Annual Report and Financial
Statements**, purchased from CORE (Companies Registration Office online
search portal) via guest checkout by Sarah Novotny, **2026-07-06**, and merges
them into Microsoft's `iv1_ie_receipts`, `iv1_staffed_receipts`, and
`iv3_ie_employment` for every panel year where a LinkedIn financial year
closes and the Microsoft base value is already observed.

## File inventory (17 PDFs delivered; 8 are extraction targets)

CORE filenames are order/invoice references (`CRxxxxxxxx-INxxxxxxx`) — they do
**not** encode the period or annual-return SR number; period was identified
from each PDF's own cover page.

### Financial statements (extracted)

| File | Period covered | Digital text? | Panel year |
|---|---|---|---|
| `CR26199629-IN2338716.pdf` | FY ended 31 Dec 2017 | No (scanned, 161p) | context only, out-of-window |
| `CR26199627-IN2338718.pdf` | FY ended 31 Dec 2018 | No (scanned, 181p) | 2018 |
| `CR26199630-IN2338720.pdf` | FY ended 31 Dec 2019 | Yes (176p) | 2019 |
| `CR26199641-IN2338723.pdf` | FY ended 31 Dec 2020 | Yes (158p) | 2020 |
| `CR26199646-IN2338725.pdf` | FY ended 31 Dec 2021 | No (scanned, 162p) | 2021 |
| `CR26199653-IN2338727.pdf` | FY ended 31 Dec 2022 | No (scanned; pdfplumber raises `PdfminerException` on this file) | 2022 |
| `CR26199509-IN2338711.pdf` | Financial **period** ended 30 Jun 2024 (18 months, 1 Jan 2023 – 30 Jun 2024) | Yes (212p) | 2024, `period_months=18` |
| `CR26199651-IN2338729.pdf` | Duplicate of `CR26199509` — byte-identical (`cmp` verified, both 2,902,270 bytes) | Yes | — (ignored, not extracted separately) |
| `CR26199655-IN2338731.pdf` | FY ended 30 Jun 2025 (Docusign-executed copy) | Yes (202p) | 2025 |

### B1/B1C annual-return forms (not extraction targets — context/SR mapping only)

`CR26199634`, `CR26199638`, `CR26199643`, `CR26199647`, `CR26199657` (B1C
forms with SR numbers) and `CR26199623`, `CR26199633`, `CR26199637` (scanned
B1 forms, era 2018–2020) were delivered alongside the financial statements
but carry no turnover/employee data and were not opened for this task.

## Extraction method

- **Digital-text PDFs** (FY2019, FY2020, 18mo-2024, FY2025): `pdfplumber`
  text extraction (venv: `source ~/Github/python3.12-venv/bin/activate`).
- **Scanned PDFs** (FY2017 context, FY2018, FY2021, FY2022 — the last one also
  crashes `pdfplumber`'s parser): visually read page-by-page via the `Read`
  tool's `pages` parameter. Strategy: read the contents page (PDF page 2) to
  locate "Profit and Loss Account" and "Notes to the Financial Statements",
  then jump to the P&L page and search forward from the interest-payable note
  for "Employee information" (numbered note 7, 8, or 9 depending on the
  filing year — the note number shifts as other notes are added/removed
  year to year).
- **A constant +2 page offset** holds across every filing in this corpus:
  the PDF page number (as passed to `Read`'s `pages` parameter) is always
  exactly 2 greater than the document's own printed page footer (e.g. the
  P&L on the document's own "Page 12" is always PDF page 14). This offset was
  verified independently in all 8 filings and is recorded per-row in the
  corpus as the `source_page_*` columns (PDF page number, not the document's
  own footer number).
- Per document: turnover/revenue **as presented** (currency confirmed per
  document — see below), average number of persons employed (the exact
  note label, which varies slightly: "Employee information" vs "Employee
  Information"; "during the year" vs "during the period" for the two
  non-calendar-year filings), and period start/end dates (from the cover
  page and, for the 18-month period, from the tangible/intangible/
  right-of-use-asset notes' "At 1 January 2023" opening balances).
- `CR26199651-IN2338729.pdf` confirmed byte-identical to `CR26199509-IN2338711.pdf`
  via `cmp` (both 2,902,270 bytes) — a duplicate CORE order, ignored.
- **No value is ever estimated or interpolated.** Every turnover and employee
  figure in `linkedin_477441_financials.csv` carries its source PDF, PDF page
  number, and a verbatim quote. Every extraction was independently
  corroborated by the adjacent filing's own comparative-year column (e.g.
  the FY2020 filing's "2019" comparative matches the FY2019 filing's own
  reported 2019 figures exactly) — full cross-check results are in each
  row's `note` field.

## The FYE-change story (18-month period, 30 June 2024)

LinkedIn Ireland changed its financial year end from 31 December to 30 June
during the transition period. The filing `CR26199509-IN2338711.pdf` covers
an **18-month period from 1 January 2023 to 30 June 2024** (confirmed from
the tangible-assets, right-of-use-assets, and intangible-assets rollforward
notes, each of which opens "At 1 January 2023"). Its own comparative column
is labelled "2022" and is the prior FY ended 31 December 2022 (matching the
FY2022 filing's own reported turnover and employee figures exactly).

**Panel-year mapping (closing-date-within-year convention, consistent with
the panel's Orbis convention and Microsoft's own June-FYE IE entities):**
the FY ended 31 Dec Y maps to panel year Y for 2018–2022; the period ended
30 June 2024 maps to **panel year 2024** with `period_months=18`; the
subsequent FY ended 30 June 2025 maps to panel year 2025.

**Calendar 2023 gets NO LinkedIn addition.** No LinkedIn financial year
closes in calendar 2023 — it is subsumed into the 18-month 2024 period.
This is a **structural absence**, not a data gap: there is no
`panel_year=2023` row in `linkedin_477441_financials.csv`, and none should
ever be added. The Big Tech panel's `microsoft`/2023 row is therefore left
completely untouched by this gap-fill (its Orbis-sourced base values stand
alone for that year) — flag this as a Chapter B caveat (a one-year gap in
LinkedIn's contribution to Microsoft's footprint series, driven by the
entity's own accounting-period change, not by data availability).

**No pro-rating.** The 18-month figures (turnover and average employees) are
recorded and merged exactly as filed — not divided by 1.5 to approximate an
annual rate. This is examiner-visible via the `period_months=18` column, not
silently imputed.

## Currency

All 8 extracted filings present in **USD**. Directly confirmed from the
FY2021 filing's own Note 1 "Basis of Accounting": *"These financial
statements are presented in US$ because that is the currency of the primary
economic environment in which the Company operates."* (PDF p.17). The
corpus (`linkedin_477441_financials.csv`) records raw USD figures — **no
conversion is baked in**. `scripts/assemble_bigtech_panel.py`'s
`load_linkedin_gapfill()` converts to th EUR at merge time using the repo's
existing ECB year-end rate convention (`data/ie/manual/ecb_fx_yearend.csv`,
the same file `collect_guo_size.py` uses for `ctl1`): `turnover_th_eur =
turnover_usd * eur_per_usd(panel_year) / 1000`.

**FX-year mapping for the 18-month period (panel year 2024):** the Dec-31-2024
ECB year-end rate (`eur_per_usd = 0.96256`) is used — not a rate keyed to the
actual 30-June-2024 closing date. **The real justification is panel-wide
uniformity with the repo's single year-end-FX convention**
(`data/ie/manual/ecb_fx_yearend.csv`, applied identically to every other
USD/CNY-denominated IV/control across all 13 firms × 8 years — entries 44,
49.3): only **one** row in the entire panel (`microsoft`/2024, the sole
18-month period in this corpus) is affected by the choice of FX date. This
directory previously justified the same choice by analogy to
`collect_guo_size.py`'s simplification for Microsoft's own June-FYE
parent-level revenue — that precedent's own stated rationale, "year-end FX
(vs fiscal-period-average) is a documented simplification — immaterial for a
log-scale control" (`scripts/collect_guo_size.py` docstring;
`data/ie/guo_public/README.md`), **does not transfer here**: `ctl1` enters
the panel log-transformed and as a control, where a few-percent FX wobble is
genuinely swamped by the log scale, whereas `linkedin_turnover_th_eur` feeds
`iv1_ie_receipts` / `iv1_staffed_receipts` **in levels** — the panel's
headline IV. The analogy was doing more rhetorical work than the underlying
math supports; the honest justification is uniformity of convention, not
immateriality by analogy.

**Sensitivity, quantified (2026-07-07):** using the ECB's published EUR/USD
reference rate for **2024-06-28** (the last business day on/before the
period's actual close of 2024-06-30, a Sunday) instead of the committed
Dec-31-2024 year-end rate — fetched live from the ECB Data Portal SDMX API,
`https://data-api.ecb.europa.eu/service/data/EXR/D.USD.EUR.SP00.A?startPeriod=2024-06-24&endPeriod=2024-06-28&format=csvdata`
(OBS_VALUE for TIME_PERIOD 2024-06-28 = 1.0705 USD per EUR, i.e.
`eur_per_usd = 1/1.0705 = 0.93414` at the repo's 5-decimal convention) — the
18-month row's `linkedin_turnover_th_eur` would be **8,347,906.3** (period-end
rate) versus the committed **8,601,880.5** (year-end rate): a difference of
≈254,000 th EUR, **≈3.0%** (relative to the period-end value; ≈3.0% relative
to the committed value as well, to one decimal place), driven by USD's
strengthening against EUR between June and December 2024. This is a bounded,
single-row, low-single-digit-percent effect on `iv1_ie_receipts` for
`microsoft`/2024 only — **the committed year-end-rate value stays**
(controller decision, 2026-07-07: panel-wide uniformity outweighs the small
gain in period-accuracy for one row). **This sensitivity belongs alongside
the Apple consolidated-scope caveat in Ch B §6** (prose to be written there
in Phase 3 — not duplicated here).

## Fail-loud plausibility guard

`load_linkedin_gapfill()` asserts every in-window row's raw turnover exceeds
**USD 1e9** before conversion — catches gross unit mistakes (e.g. th-USD vs
USD). All 7 in-window rows clear this by a wide margin (USD 2.17bn–8.94bn).

## Merge rule (controller convention: never manufacture a value onto a NaN base)

For each Microsoft panel year with an in-window LinkedIn corpus row **and** an
already-observed (non-NaN) Orbis-sourced `iv1_ie_receipts` base, the
assembler adds the converted LinkedIn turnover to both `iv1_ie_receipts` and
`iv1_staffed_receipts` (LinkedIn Ireland is an operating entity, not a
holding company) and adds LinkedIn's average employees to
`iv3_ie_employment`; `wedge_rev_per_emp` is recomputed from the post-merge
totals; `iv_source` gets `"+cro_gapfill_477441"` appended. If a future Orbis
re-pull ever leaves Microsoft's base NaN for some year, the corresponding
LinkedIn corpus value is **not merged** (left as "corpus value present, not
merged" — never manufactured onto a missing base); in the current panel this
scenario does not arise, since Microsoft's Orbis-sourced base is observed for
all 8 panel years (2018–2025).

**Per-year merge outcome in the current panel:** 2018, 2019, 2020, 2021,
2022, 2024, and 2025 are merged (base observed + corpus value present); 2023
is untouched (no corpus value exists for that year, by design — see above).

## Provenance

Purchased from CORE (Companies Registration Office of Ireland,
core.ie) via guest checkout by Sarah Novotny, 2026-07-06. PDFs are committed
to this repository following the same convention as other purchased primary
documents (e.g. `data/ie/dpc_foi/`, which commits its FOI PDFs directly).
