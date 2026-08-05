# Reproducibility Notes — HISTORICAL RECORD

> **This file is not instructions. Do not run anything from it.**
>
> To reproduce the thesis, use [`REPRODUCE.md`](REPRODUCE.md).
>
> This is the reproducibility document as it stood on 2026-08-03, before it was split
> in two. It is preserved verbatim because Stage 18.4 fixed a convention that earlier
> stages record what was true when they ran and are never retro-edited. That convention
> is what makes this file worth keeping and what makes it unsafe to follow: several
> stages describe a pipeline that was designed and then built differently, or not built
> at all. Every stage below is accurate as a record of its own moment. Read as a
> sequence, it will send you at files that do not exist.
>
> The split was made on 2026-08-03 for exactly that reason. `REPRODUCE.md` now carries
> the current, runnable path with nothing superseded in it. This file carries the trail.
>
> **Where the git history lives.** `REPRODUCE.md` keeps the continuous path, so
> `git log -- REPRODUCE.md` shows every commit from 2026-04 to the split and beyond.
> This file holds the pre-split *content*, added as a new path on 2026-08-03. To read
> how a given stage evolved, log the old path, not this one.
>
> **Dated specs, plans and PROCESS_LOG entries that cite "REPRODUCE Stage N" mean the
> stage numbering in this file.** Those documents are historical records under their own
> no-retro-edit rules and were deliberately left pointing here.
>
> **Path note (2026-08-05).** The Orbis captures named below were relocated into
> `data/ie/orbis/<date>_<description>/` (PROCESS_LOG entry 72). The mapping:
> `data/ie/orbis/` loose files → `2026-05-04_cohort_pull/` ·
> `data/verification_repull_2026-05-18/` → `2026-05-18_verification_repull/` ·
> `data/ie/orbis_gapfill_2026-05-19/` → `2026-05-19_centric_gapfill/` ·
> `data/ie/orbis_bigtech_2026-06-19/` → `2026-06-19_bigtech_backbone27/` ·
> `data/ie/orbis_bigtech_2026-07-02/` → `2026-07-02_bigtech_batch46/` ·
> `data/ie/orbis_controls_eur_2026-07-02/` → `2026-07-02_controls_eur/` ·
> `data/ie/orbis_linkedin_check_2026-07-06/` → `2026-07-06_linkedin_check/`.
> Mentions below keep the paths as they were at the time.

## Supersession index

What in this file is superseded or was never built, and where the real thing is. Section
numbers are this file's own. Targets are sections of [`REPRODUCE.md`](REPRODUCE.md)
unless stated otherwise.

### Never built as described

| This file says | What actually happened |
|---|---|
| §9.2 `scripts/collect_ie_cro_filings.py` | Never written. No bulk CRO collector exists. The CRO evidence is the hand-purchased LinkedIn `IE477441` gap-fill (17 PDFs extracted by hand into a cited corpus) and the CORE register-absence check for Snap and Alibaba. |
| §9.3 `scripts/collect_ie_lobbying.py` | Built under a different name as `scripts/collect_lobbying_ie.py`, against the public `api.lobbying.ie` JSON API. Note the word order. §13.3 has the working description. |
| §9.4 `scripts/collect_ie_noyb_edpb.py` | Never written. The complaint-reconstruction design it belonged to did not survive the FOI refusal (§9.1). DV3 comes from the curated cited corpus in §14.3 and DV1/DV2 from the decisions census in §17.1. |
| §10 `scripts/assemble_ie_panel.py` → `data/ie/ie_panel.csv` | Never written under that name. The panel is built by `assemble_bigtech_panel.py` → `bigtech_panel.csv` (§13.2), `assemble_ie_control_panel.py` → `control_cohort_panel.csv` (§12.3), and `build_combined_panel.py` → `combined_panel.csv` (§14.2). |
| §11 `notebooks/ie_01_descriptive.ipynb`, `ie_02_preliminary.ipynb`, `ie_03_panel_analysis.ipynb` | None of the three exist. The analysis was built as tested scripts rather than notebooks: `run_three_spec_analysis.py` (§16), `report_power_framing.py` (§17.4), `ie_rw_multiplicity.py` (§18.3). |

The §9 status note at the head of Stage 9 said so at the time, on 2026-05-03, and was
never revised as each piece landed elsewhere. That is the single largest trap in this
file and the reason for the split.

### Superseded in scope

| This file's section | Why it no longer serves a reproducer |
|---|---|
| §Paper-to-artifact map (seminar deck, 14 slides) | Maps the April 2026 progress-seminar deck, a delivered and closed artifact. The thesis has its own map, per section and per number, in `REPRODUCE.md` and `draft/thesis_numbers.md`. |
| §Reproducibility validation (2026-04-20) | Real, and still true, but **EU-27 only**. It sits 374 lines above the §14.7 note that says so, and reads as whole-pipeline validation. The IE pipeline had no equivalent tabulated clean rerun when this file was frozen; **that gap was closed on 2026-08-03** (PROCESS_LOG entry 66.3) and the current per-pipeline register is in `REPRODUCE.md`. |
| §Running a validation check | Validates `EU27_panel.csv` only. |
| §Known issues and open items | Points at `data/data_collection_plan.md` as "the authoritative list". That file's status block is stamped 2026-04-07, pre-pivot, and uses pre-restructure paths (`data/wgi/`, `data/lobbying/`) that moved under `data/eu/`. Its four items are EU-27-era. |
| §8 Presentation build | Builds the progress-seminar deck. No thesis number traces to it. |
| §12.5 "IV2 (receipts / GNI\*) pending the currency-path decision" | Resolved at §14.1, which reconciled the control panel to EUR. The pending line was never revised. |

### Values corrected after this file was frozen

| This file says | Correct as of 2026-08-03 | Where |
|---|---|---|
| `449/449` tests | **462 passed** | §18.4. Entry 65 added the registry-validator tests without opening a Stage 19, so §18.4's own "the current count lives in the newest stage" rule was left broken. |
| DV3 populated for `11/13 firm-years` | **8 Big Tech firm-year cells, plus 3 cohort, 11 in total** | §13.4 and §14.3. The "11/13" framing reads as 11 of 13 firms. `draft/thesis.md` Appendix A carries the correct form. |
| `control_cohort_panel.csv` (32 × 25) | 32 × 26 | §14.1, historical to entry 44. |
| `bigtech_panel.csv` (34 cols) | 104 × 39 | §13 header, historical to entry 42. §18.1 has the current shape. |
| `decision_oss_flags.csv` 15 rows | **19 rows** | §15.1, historical to 2026-07-04. Extended 2026-07-07 by the review-major-fixes batch with the four census-only adverse decisions that enter DV1 through the census join (Apple 2024-03-07, Microsoft 2023-11-15, Microsoft 2025-09-01, X Corp 2022-04-27). All 19 are `oss=1`, so the ctl3 constancy finding is unchanged. |

---

## The record as it stood

Everything below this line is the file as frozen on 2026-08-03, unedited.

How to re-run the data collection, panel assembly, analysis, and presentation-build pipeline from scratch.

*Last updated: 2026-07-06.*

---

## Environment

- **Python**: 3.12
- **Venv**: `python3.12 -m venv .venv && source .venv/bin/activate` from the thesis root, then install the packages below. (Author-local venv: a shared `python3.12-venv/` two levels up, reused from the QTA precursor project — either works; every command below assumes an activated venv.)
- **Activation**: `source .venv/bin/activate`
- **External credentials: none required.** All data sources used by the pipeline are open-access: Eurostat JSON API, World Bank WGI API (source 3), CMS Enforcement Tracker's hidden JSON endpoint, IntegrityWatch.eu's auto-updated public data files, LobbyFacts.eu's public datacards, SEC EDGAR, and — for the IE pivot — the public `api.lobbying.ie` JSON API (Stage 13.3), CSO PxStat (Stage 9.5), and the ECB/Frankfurter FX API (Stage 14.1). The **Orbis** exports are the one exception and require a commercial subscription accessed via Trinity College Dublin's library licence (EZproxy + SSO; Stages 13.1/14.1) — needed only to *refresh* a pull, never to run the assemblers from the committed export files.

### Required packages

Into a fresh venv, install everything at once:

```bash
pip install -r requirements.txt
```

The pinned list ([`requirements.txt`](requirements.txt), mirrored here):

```
pandas >= 2.3
numpy >= 2.0
scipy >= 1.13                # ie_three_spec — distributions; also a statsmodels dependency
statsmodels >= 0.14          # eu_run_preliminary_ols.py — GLM + OLS; ie_three_spec — PPML/OLS/NB/GEE
patsy >= 0.5                 # eu_run_preliminary_ols.py — design matrices
matplotlib >= 3.9            # eu_eda_timeseries_ie_split.py
requests >= 2.32
beautifulsoup4 >= 4.14
lxml >= 6.0
openpyxl >= 3.1
pdfplumber >= 0.11
python-pptx >= 0.6.23        # build_eu_seminar_pptx.py — presentation deck
Pillow >= 10.0               # build_eu_seminar_pptx.py — figure-fitting
jupyter >= 1.0               # notebooks/eu_02_ols.ipynb
playwright >= 1.58           # (with chromium: `python -m playwright install chromium`)
tabulate >= 0.10             # robustness_apple_c1.py — pandas .to_markdown() optional dep
wildboottest == 0.3.2        # ie_three_spec — OLS wild-cluster bootstrap (R1). HARD PIN: the
                             # adapter targets 0.3.2 internals — see Stage 16 for why. Do not upgrade untested.
pymupdf >= 1.28              # optional: build_public_snapshot.py PDF-text-layer PII check (warns if absent)
```

Playwright's Chromium browser (~160 MB) is only needed for the enforcement-tracker fallback path, the TR-history cross-validation stub (`collect_eu_transparency_register_history.py`, unrun — post-seminar cross-val item), and the Transparency Register / IntegrityWatch recon done during data collection; the fast path for each data source does not use a browser.

### Verify

One-liner that catches environment mismatch before a 15-minute pipeline run:

```bash
python -c "import pandas, numpy, scipy, statsmodels, patsy, matplotlib, requests, bs4, lxml, openpyxl, pdfplumber, pptx, PIL, jupyter, tabulate, wildboottest; print('ok')"
```

Expected output: `ok`. Any `ModuleNotFoundError` points at the missing package.

---

## Directory layout

```
.                                     # thesis root
├── README.md                         # Public-facing orientation
├── CLAUDE.md                         # Project context for Claude Code
├── PROCESS_LOG.md                    # Dated decision log
├── REPRODUCE.md                      # This file
├── DATA_SOURCES.md                   # Data provenance, licensing, retrieval
├── proposals/
│   └── Dissertation_Proposal_*.md    # MSc project proposal
├── instructions/
│   └── POP77100*.pdf                 # Dissertation seminar brief
├── data/
│   ├── data_collection_plan.md       # Overall plan with status tracking
│   ├── eu/                           # EU-27 cross-national data
│   │   ├── manual/                   # Hand-coded reference tables
│   │   ├── eurostat/                 # GDP, population
│   │   ├── wgi/                      # World Bank governance indicators
│   │   ├── enforcement/              # GDPR Enforcement Tracker (DV)
│   │   ├── lobbying/                 # IntegrityWatch + LobbyFacts outputs
│   │   ├── corporate_presence/       # SEC Exhibit 21 extracts
│   │   ├── orbis/                    # Orbis export, derived files, and
│   │   │   ├── orbis_data_request.md # Request doc for university library
│   │   │   ├── orbis_query_guide.md  # Step-by-step Orbis UI guide
│   │   │   └── validation/           # Cross-check outputs
│   │   └── processed/
│   │       └── EU27_panel.csv        # Assembled analysis dataset
│   └── ie/                           # IE pivot data (Stage 9–11; planned)
│       ├── cro/                      # CRO filings per firm-year
│       ├── lobbying_ie/              # lobbying.ie returns
│       ├── dpc_foi/                  # DPC FOI request + responses
│       ├── noyb_edpb/                # complaints reconstruction
│       └── cso/                      # IE GNI*, sector employment
├── scripts/
│   ├── collect_eu_*.py + collect_ie_*.py   # Data collection scripts (EU-27 + IE)
│   ├── process_orbis.py              # Orbis post-processing
│   ├── validate_orbis.py             # Validation tests
│   ├── assemble_eu_panel.py          # EU-27 panel assembly
│   └── assemble_ie_panel.py          # IE panel assembly (planned, Stage 10)
├── notebooks/                        # eu_01_eda.ipynb, eu_02_ols.ipynb (EU-27); ie_*.ipynb planned
├── outputs/
│   ├── preliminary_ols.md            # EU-27 results (kept)
│   └── ie/                           # IE results (post-pivot, planned)
└── private_notes/                    # Gitignored scratch (peer reviews, etc.)
```

---

## Run order

All scripts are idempotent — safe to re-run. They write to `data/<subfolder>/` and overwrite prior output. Run from the thesis root (the directory containing this file).

### 1. Controls

```bash
python scripts/collect_eurostat.py   # ~30s, per-country API loop
python scripts/collect_wgi.py        # ~10s, single API call
```

**Outputs**: `data/eu/eurostat/{gdp_per_capita_pps,population}.csv`, `data/eu/wgi/gov_effectiveness.csv`.

**Known fragilities**:

- Eurostat changed unit codes in 2023 — the script uses `CP_PPS_EU27_2020_HAB`. If Eurostat restructures, inspect a sample request manually (`ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/<dataset_code>?freq=A&geo=DE&time=2022`) and update.
- WGI 2025 methodology revision (2026-03-18) moved indicators to source 3 with a `GOV_WGI_` prefix — the legacy `GE.EST` short code is retired. 2024 values are now published; 2025 values remain pending (~1-year publication lag post-revision). See PROCESS_LOG entry 18.

### 2. Enforcement (DV)

```bash
python scripts/collect_eu_enforcement_tracker.py   # ~5s
```

**Output**: `data/eu/enforcement/{enforcement_tracker,enforcement_tracker_eu27}.csv`

**Known fragilities**:

- Fetches from `enforcementtracker.com/data4sfk3j4hwe324kjhfdwe.json`. The URL slug is obfuscated and could change. If the direct endpoint 404s, the script falls back to Playwright DOM scraping — enable by ensuring Playwright is installed. To find a new endpoint, open the site in Chrome DevTools → Network tab → reload → look for XHRs returning >1 MB of JSON.
- `year` extraction regexes on the `date` field, which has inconsistent formats across records (full date vs. year-only). Check `data/eu/enforcement/enforcement_tracker_eu27.csv` for any `year` values outside 2018–2026.

### 3. Lobbying

```bash
python scripts/collect_lobbyfacts.py            # IntegrityWatch: ~2 min (38 MB JSON)
python scripts/collect_eu_lobbyfacts_history.py    # LobbyFacts historical annual cost series: ~30 s
```

**Outputs**:

- `data/eu/lobbying/integritywatch_organizations.csv` (full 16,979-row Transparency Register mirror)
- `data/eu/lobbying/integritywatch_meetings_all.csv` (78,029 meeting records across 3 Commissions)
- `data/eu/lobbying/bigtech_lobbying_summary.csv` (13 rows, one per designated company)
- `data/eu/lobbying/bigtech_commissioner_meetings.csv` (1,452 Big Tech meetings)
- `data/eu/lobbying/lobbyfacts_history.csv` (124 firm-year rows, annual cost series 2010–2025, entry 21)
- `data/eu/lobbying/_raw_history/lobbyfacts_<rid>.html` (provenance snapshots, one per firm)

**Known fragilities**:

- `collect_lobbyfacts.py` is misnamed — the LobbyFacts API is dead; the script primarily pulls IntegrityWatch files. Not renamed to preserve git history.
- `collect_eu_lobbyfacts_history.py` (landed 2026-04-19 per entry 21) is the actual LobbyFacts scraper — reads the `<div id="graph_info">` JSON blob from each firm's datacard. Yields annual cost series 2010–2025, all 13 firms (X Corp absent per entry 11).
- IntegrityWatch file URLs are at `integritywatch.eu/autoupdate_data_eu/lobbyists_ecmeetings/latest/`. These are intended for the site's own frontend but are publicly accessible. If access is blocked, contact rkergueno@transparency.org.
- X Corp / Twitter has withdrawn from the Transparency Register. Historical meetings are present under "Twitter International Unlimited Company"; current costs are not.
- Lobbying costs are reported as ranges (e.g., "€5,500,000 – €5,999,999"), not exact values. The LobbyFacts `graph_info` value equals the lower bound of the declared band; midpoint is approximated via TR band-width lookup in `assemble_eu_panel.py::_midpoint_from_lower()`.

### 4. Corporate presence — SEC Exhibit 21 (partial, supplement to Orbis)

```bash
python scripts/collect_sec_exhibit21.py   # ~30s
```

**Output**: `data/eu/corporate_presence/sec_exhibit21_eu_subsidiaries.csv` (18 rows), plus raw HTML in `exhibit21_raw/`.

**Known fragilities**:

- SEC filing URLs use `www.sec.gov` not `data.sec.gov` for archive documents. Script already handles this.
- Exhibit 21 HTML formats vary wildly across filers. Parser uses BeautifulSoup tables; falls back to plain-text parsing.
- Alphabet and Amazon Exhibit 21s list very few EU subsidiaries (corporate consolidation). This is expected; Orbis fills the gap.
- Pinterest's 10-K has no identifiable Exhibit 21 document; they may disclose subsidiaries elsewhere. Not worth chasing — Orbis covers this.

### 5. Corporate presence — Orbis (primary source)

Orbis data collection is **manual** via the Orbis web interface. See `data/eu/orbis/orbis_query_guide.md` for the step-by-step UI walkthrough and `data/eu/orbis/orbis_data_request.md` for the data request to hand to a librarian.

The exported file is saved as `data/eu/orbis/Export <DD_MM_YYYY HH_MM>.csv`. The current export is from 16 April 2026.

Post-processing:

```bash
python scripts/process_orbis.py    # ~1s
python scripts/validate_orbis.py   # ~1s
```

**Outputs**:

- `data/eu/orbis/bigtech_eu_subsidiaries.csv` (184 unique EU-27 subsidiaries, deduplicated on BvD ID)
- `data/eu/orbis/subsidiaries_company_country.csv` (company × country matrix)
- `data/eu/orbis/subsidiaries_country_totals.csv` (country-level counts)
- `data/eu/orbis/validation/{integritywatch_crosscheck,sec_crosscheck,intermediate_holding_analysis}.csv`

**Known fragilities**:

- If a fresh Orbis export is obtained, update the filename in `process_orbis.py` (variable `src` at the bottom of the script).
- Orbis returns a multi-level ownership tree. See [PROCESS_LOG entry 6](PROCESS_LOG.md) for how we handle this (the prior `docs/decisions/` ADR directory was merged into PROCESS_LOG entries on 2026-04-17).
- ByteDance, Alibaba, PDD, Shein, X Corp have private or complex ownership — Orbis's GUO field may be blank for these; searches by company name are needed (covered in the query guide).

### 6. Panel assembly

```bash
python scripts/assemble_eu_panel.py   # ~3s
```

**Output**: `data/eu/processed/EU27_panel.csv` (216 rows × 28 columns).

Prints coverage diagnostics per variable. Look for any column with `< 80%` completeness — these need attention or must be flagged as missing data.

### 7. Analysis — EDA figures + preliminary OLS

```bash
python scripts/eu_eda_timeseries_ie_split.py   # ~5s — slide-11 figure + IE-split numbers
python scripts/eu_run_preliminary_ols.py       # ~10s — 7-spec OLS (4 baseline + 3 dynamic-interaction) + markdown output
```

**Outputs**:

- `figures/enforcement_timeseries_ie_split.png` — slide-11 figure: GDPR fine count + value, EU-27 2018–2025, Irish DPC split by controller type (IE-cross-border vs IE-domestic).
- `outputs/preliminary_ols.md` — slide-12 + slide-15 table source: 7 specifications (4 baseline: Baseline / R1 count / R2 ex-IE-CB / R3 lobbying lower-bound; 3 dynamic-interaction: spec 5 subs×post-GDPR / spec 6 subs×post-DMADSA / spec 7 lobbying×EU-HQ) + entry-16-literal full-FE sensitivity column + identification diagnostics + NB dispersion test detail + interpretation.
- `notebooks/eu_02_ols.ipynb` — interactive mirror of `eu_run_preliminary_ols.py` (executed cell-by-cell).

**Known fragilities**:

- `eu_run_preliminary_ols.py` is deterministic (OLS via `smf.ols` + GLM via `sm.GLM`; listwise deletion on `gov_effectiveness`; cluster-robust SE on `country_code`). Expect byte-identical reruns unless statsmodels changes its pinv solver. NB fitted with default `alpha=1.0` (statsmodels warns).
- `eu_eda_timeseries_ie_split.py` uses a hardcoded inline alias list (23 entries: 13 thesis-sample firms + product/subsidiary aliases) to classify Irish DPC fines as cross-border vs domestic. **The same alias list is also inlined in `assemble_eu_panel.py`** — if you edit one, edit both. (Refactor onto `data/eu/manual/hq_locations.csv` is a deferred peer-review item.)
- `notebooks/eu_02_ols.ipynb` executes via `jupyter nbconvert --to notebook --execute --inplace`. Re-executing is idempotent given fresh `data/eu/processed/EU27_panel.csv`.

### 8. Presentation build

```bash
python scripts/build_eu_seminar_pptx.py   # ~2s
```

**Output**: `presentations/2026-04-17-progress-seminar.pptx` (~250 KB, gitignored).

Source: `presentations/2026-04-17-progress-seminar.md` (14 slides). Builder hand-lays per-slide coordinates; speaker notes are parsed from `::: notes` fenced divs and written to each slide's notes pane. Two-column layout on slide 12 (Methods + preliminary results).

**Known fragilities**:

- Pptx metadata has timestamps, so rebuilds are not byte-identical even with identical content. The output *content* is deterministic.
- Slide 12's preliminary-result table is hardcoded in `build_eu_seminar_pptx.py::slide_12_methods()`. If `outputs/preliminary_ols.md` coefficients drift, the pptx will not auto-update — re-edit `slide_12_methods()` and rebuild. (Candidate refactor: parse `outputs/preliminary_ols.md` at build time.)

---

## Pipeline graph

```
            [manual]
                │
                ▼
  collect_eurostat.py  ─────┐
  collect_wgi.py       ─────┤
  collect_eu_enforcement_tracker.py ─┤
  collect_lobbyfacts.py ─────┤   (IntegrityWatch current snapshot + meetings)
  collect_eu_lobbyfacts_history.py ─┤   (LobbyFacts annual cost series 2010–2025, entry 21)
  collect_sec_exhibit21.py ──┤
      [Orbis manual export] ─┤
         │                   │
         ▼                   │
  process_orbis.py ──────────┤
         │                   │
         ▼                   │
  validate_orbis.py          │
                             ▼
                    assemble_eu_panel.py
                             │
                             ▼
                   data/eu/processed/EU27_panel.csv
                             │
                             ▼
              ┌──────────────┴──────────────┐
              ▼                             ▼
    eu_eda_timeseries_ie_split.py    eu_run_preliminary_ols.py
              │                             │
              ▼                             ▼
    figures/enforcement_*.png     outputs/preliminary_ols.md
                                    + notebooks/eu_02_ols.ipynb
              │                             │
              └──────────────┬──────────────┘
                             ▼
                      build_eu_seminar_pptx.py
                             │
                             ▼
         presentations/2026-04-17-progress-seminar.pptx
```

Controls, enforcement, lobbying, and SEC collection are all independent — run them in any order. Orbis processing depends on the manual export file. `assemble_eu_panel.py` reads all of the above. Analysis scripts (`eu_eda_timeseries_ie_split.py`, `eu_run_preliminary_ols.py`) both read the assembled panel and write canonical outputs. `build_eu_seminar_pptx.py` reads the markdown deck + figures + coefficient table.

---

## Data currency

| Source | Last refreshed | Refresh method | Staleness risk |
|---|---|---|---|
| Eurostat | 2026-04-07 | Re-run `collect_eurostat.py` | Low — updated annually, lag ~1 year |
| World Bank WGI | 2026-04-19 | Re-run `collect_wgi.py` | Medium — annual revisions can move back-series values; 1-year lag for the most recent year |
| Enforcement Tracker | 2026-04-19 | Re-run `collect_eu_enforcement_tracker.py` | Low — daily updates |
| IntegrityWatch | 2026-04-07 | Re-run `collect_lobbyfacts.py` | Low — daily/weekly updates |
| LobbyFacts historical | 2026-04-19 | Re-run `collect_eu_lobbyfacts_history.py` | Low — back-series stable; current year fills in over months |
| SEC Exhibit 21 | 2026-04-07 | Re-run `collect_sec_exhibit21.py` | Low — filings only once per year |
| Orbis | 2026-04-16 | Manual export via Orbis UI | Medium — depends on library access |
| DMA/DSA designations | 2026-04-07 | Manual verification against EC page | Low — changes are rare and public |

---

## Paper-to-artifact map

Every numbered claim in the progress-seminar deck (`presentations/2026-04-17-progress-seminar.md`) and every coefficient in `outputs/preliminary_ols.md` traces to a specific command or data file below. External citations (Corporate Europe Observatory, Brussels Times) are called out separately.

### Seminar deck claims (14 slides)

| Slide | Claim | Producing script | Artifact |
|---|---|---|---|
| 2 | €151 M digital lobbying (2025); +56% since 2021; 733 orgs | External (Corporate Europe Observatory + Brussels Times 2025 report) | Not from this pipeline — citation |
| 5 | N = 216 country-years (EU-27 × 2018–2025) | `assemble_eu_panel.py` | `data/eu/processed/EU27_panel.csv` (216 × 28) |
| 6 | N = 13 non-EU firms (7 DMA + 6 DSA-only) | Manual coding | `data/eu/manual/hq_locations.csv` (per PROCESS_LOG entries 1, 2) |
| 7 | 2,900 fines / €5.93 B (2018–2025, filtered from 3,082 raw; NL-fix per entry 23) | `assemble_eu_panel.py` | `data/eu/processed/EU27_panel.csv` sum of `fine_count`, `fine_total_eur` |
| 7 | Ireland 72% / €4.04 B of EU-27 value | `eu_eda_timeseries_ie_split.py` | `data/eu/enforcement/enforcement_tracker_eu27.csv` groupby(`country_code="IE"`) |
| 7 | Spain 36% / 1,043 fines by count *(post-NL-fix; PROCESS_LOG entry 22 reported 1,055 pre-fix)* | Same | Same, groupby(`country_code="ES"`) |
| 8 | 184 unique EU-27 subsidiaries, deduplicated on BvD ID | `process_orbis.py` | `data/eu/orbis/subsidiaries_country_totals.csv` |
| 8 | 100% match against SEC Exhibit 21; 13-of-13 lobbyist coverage | `validate_orbis.py` | `data/eu/orbis/validation/{sec_crosscheck,integritywatch_crosscheck}.csv` |
| 8 | Belgium 10/8 parents, Sweden 10/6 parents (HQ/subsidiary split) | Orbis manual + post-processing | `data/eu/orbis/subsidiaries_country_totals.csv` |
| 9 | Per-firm lobbying cost + meetings table (Meta ≥€10M/273, …, ByteDance €2-2.2M/54) | `collect_lobbyfacts.py` | `data/eu/lobbying/bigtech_lobbying_summary.csv` |
| 10 | Control variables (Eurostat, WGI, legal tradition) coverage | `assemble_eu_panel.py` validation print | `data/eu/processed/EU27_panel.csv` column completeness |
| 10 | WGI coverage 2018–2024 (only 2025 pending) | `collect_wgi.py` | `data/eu/wgi/gov_effectiveness.csv` (189/216 per PROCESS_LOG entry 18) |
| 11 | IE-cross-border: 14 decisions / €4,035 M / 68.0% of EU-27 value *(post-entry-23)* | `eu_eda_timeseries_ie_split.py` | `figures/enforcement_timeseries_ie_split.png` + stdout |
| 11 | IE-domestic: 22 decisions / €3.3 M / 0.1% of EU-27 value | Same | Same |
| 11 | 9 of 13 sample firms received zero IE-issued fines | Same | Same (controller alias match against thesis sample) |
| 12 | H1 (suppression) + H2 (scrutiny-concentration) named | Manual framing per PROCESS_LOG entry 22 | Decision, not a number |
| 12 | N = 189 country-years, 2018–2024 | `eu_run_preliminary_ols.py` (listwise drop on `gov_effectiveness`) | `outputs/preliminary_ols.md` Sample section |
| 12 | `num_bigtech_subsidiaries` β = +0.43\*\*\* / +0.36\*\*\* | Same | `outputs/preliminary_ols.md` Baseline + R2 columns |
| 12 | `hosts_bigtech_hq` β = −16.3\*\*\* (both) | Same | Same |
| 12 | R1 NB chosen; Pearson χ²/df = 26.3 | Same | `outputs/preliminary_ols.md` R1 dispersion detail |
| 12 | 124 firm-yrs 2010/2011 (LobbyFacts historical) | `collect_eu_lobbyfacts_history.py` | `data/eu/lobbying/lobbyfacts_history.csv` |
| 13 | WGI 2025 missingness: 27/216 = 12.5% | `assemble_eu_panel.py` | `data/eu/processed/EU27_panel.csv` `gov_effectiveness.isna().sum()` |
| 13 | X Corp withdrew from TR post-Musk; meetings remain; costs stop | Narrative per PROCESS_LOG entries 7, 11 | `data/eu/lobbying/bigtech_lobbying_summary.csv` (X Corp absent) |

### `outputs/preliminary_ols.md` claims

All content in this file is produced end-to-end by `scripts/eu_run_preliminary_ols.py`. Specific numeric claims trace as follows:

| Claim | Producing section of the driver |
|---|---|
| Sample: 189 country-years after listwise drop on `gov_effectiveness` | `run()` → `pre - len(d)` |
| Identification-diagnostic table | `variance_table()` |
| Four-specification coefficient table | `fit_ols()` + `coef_rows()` + `fmt_coef()` |
| R1 dispersion test (Pearson χ²/df = 26.31; Poisson vs NB log-lik) | Inline Poisson + NB GLM fit; `poi.pearson_chi2 / poi.df_resid` |
| Sensitivity column (entry-16-literal full-FE) | `results["baseline_full_FE"]` |
| Interpretation + "Mixed signal" framing + Decision-log pointers | Hand-authored markdown emission in `run()` |

### External citations (not from this pipeline)

- **Corporate Europe Observatory / Brussels Times 2025 report** (slide 2, €151 M / 56% / 733 orgs) — not reproducible from this pipeline. Peer-review Moderate 6 (HANDOFF Day-2 Action #6) will add the CEO report URL to slide 2; until then, verify against the Corporate Europe Observatory public-facing report (spring 2025).
- **DPC former Meta lobbyist claim** (slide 2, currently uncited) — peer-review Moderate 6 item; needs a sourced URL.
- **Classical capture-theory references** (slides 4, 12): Stigler (1971); Dal Bó (2006). Citations only — no numeric claim.

---

## Reproducibility validation

Ship-grade empirical check performed 2026-04-20 during the `research-skills` pass. Each claim below was regenerated from source by re-running the pipeline end-to-end and compared to the value reported in the seminar deck / `outputs/preliminary_ols.md`.

| Element | Source | Reproduces? | Notes |
|---|---|---|---|
| Panel shape (216 × 28) | `assemble_eu_panel.py` | ✓ byte-identical | Deterministic given fixed input CSVs |
| 2,900 fines / €5,931,744,590 total *(post-NL-fix, entry 23)* | `assemble_eu_panel.py` | ✓ byte-identical | Post-fix; pre-fix was 2,868 / €5.58 B — see entry 23 |
| 14 IE-cross-border fines = €4,034,950,000 = 68.0% *(post-entry-23)* | `assemble_eu_panel.py` + `eu_eda_timeseries_ie_split.py` | ✓ byte-identical | Numerator unchanged; denominator grew after NL fix |
| 22 IE-domestic fines = €3.3 M = 0.1% | `eu_eda_timeseries_ie_split.py` | ✓ byte-identical | |
| Lobbying cost aggregate €48.27 M midpoint / €45 M lower (static, entry 17) | `assemble_eu_panel.py` | ✓ byte-identical | n=13 registrants; X Corp absent |
| LobbyFacts historical 124 firm-years, 2010–2025 | `collect_eu_lobbyfacts_history.py` | ✓ byte-identical | All 13 firms (X Corp absent); time-varying cost series |
| `num_bigtech_subsidiaries` β = 0.431*** (0.049) baseline | `eu_run_preliminary_ols.py` | ✓ byte-identical | Reported as "+0.43" on slide 12 |
| `num_bigtech_subsidiaries` β = 0.364*** (0.055) R2 | Same | ✓ byte-identical | Reported as "+0.36" on slide 12 |
| `hosts_bigtech_hq` β = −16.3*** in both baseline and R2 | Same | ✓ byte-identical | Slide 12 |
| Pearson χ²/df = 26.31 (Poisson dispersion) | Same | ✓ byte-identical | NB log-lik −540.1 vs Poisson −2023.0 |

**Summary:** Every numeric claim in the progress-seminar deck and `outputs/preliminary_ols.md` that originates in this pipeline reproduces **byte-identically** on a clean rerun from the current input CSVs. External citations (Corporate Europe Observatory, DPC, Stigler, Dal Bó) are outside pipeline scope and are the only items that cannot be regenerated from this repo.

Known drift risks (would break byte-identity on a *future* rerun against live sources):

- **Enforcement Tracker** refreshes daily — new fines post-2026-04-19 will change aggregates.
- **WGI** annual revisions can move back-series values (handled by entry 18's SUPERSEDES pattern).
- **LobbyFacts** 2025 values fill in over the year — 7/13 firms currently reporting 2025; total will rise.
- **IntegrityWatch meetings** update continuously — meeting-count aggregates drift weekly.

For the seminar deliverable, all inputs are frozen in the repo (`data/eu/enforcement/`, `data/eu/wgi/`, `data/eu/lobbying/`, `data/eu/orbis/`, `data/eu/eurostat/`). A fresh clone can reproduce every number without any external API call by running stages 6–8 only (panel assembly + analysis + presentation build).

---

## Running a validation check

After any re-run of the data pipeline, verify the final panel is sane:

```bash
source .venv/bin/activate
python -c "
import pandas as pd
p = pd.read_csv('data/eu/processed/EU27_panel.csv')
print(f'Shape: {p.shape}')
print(f'Countries: {p.country_code.nunique()}')
print(f'Years: {sorted(p.year.unique())}')
print(f'Total fines recorded: {p.fine_count.sum():,}')
print(f'Total fine value: €{p.fine_total_eur.sum():,.0f}')
print(f'Countries hosting Big Tech HQ: {p[p.hosts_bigtech_hq == 1].country_code.unique()}')
"
```

Expected output (as of 2026-04-19):

```
Shape: (216, 28)
Countries: 27
Years: [2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025]
Total fines recorded: 2,900
Total fine value: €5,931,744,590
Countries hosting Big Tech HQ: ['IE' 'LU' 'NL']
```

---

## Known issues and open items

See `data/data_collection_plan.md` → "Outstanding" section for the authoritative list. Current major items:

1. **FRA/EDPB DPA budgets** — script written (`collect_eu_dpa_resources.py`), never run; PDF extraction needs validation.
2. **DESI composite scores** — not yet scripted.
3. **Data centre locations** — not yet scripted.
4. **Revolving door** — lowest priority; exploratory only.

---

## Git workflow

- Main branch: `main`
- Repository: `sarahnovotny/research` (private)
- Commit early, commit often; include data files under ~10 MB. Large raw data (Orbis exports, IntegrityWatch full meetings JSON) should be re-fetchable from their source — consider `.gitignore`-ing them if the repo grows.
- Commit messages follow: `<scope>: <what> — <why>`. Example: `orbis: add validation tests — confirms 100% SEC coverage and detects intermediate holdings`.

---

## Stage 9 — IE pivot data collection (post-pivot, 2026-05-03)

> **Status (2026-05-03):** Stages 9–11 describe the *planned* post-pivot IE pipeline. As of this REPRODUCE.md update, no Stage 9–11 scripts have been built yet; collector implementations are queued in HANDOFF.md Day-1 + Week-1 actions. The schemas and runtimes documented below are design specs, not measured. Stages 1–8 above remain runnable and reproduce byte-identically per the validation block.

The EU-27 stages above produce the Chapter 1 backdrop dataset and remain reproducible end-to-end. The IE pivot (PROCESS_LOG entry 27, design spec `docs/superpowers/specs/2026-05-03-thesis-ie-pivot-design.md`) adds a parallel firm × year data pipeline.

### 9.1 — DPC FOI (REFUSED 16 June 2026 — superseded by public-source reconstruction)

**Status:** The FOI request (sent 2026-05-18) was **refused in full** on 16 June 2026 (Our Ref FOI-2026-28). The DPC is statutorily outside the FOI Act 2014 except for records of its own general administration (Schedule 1, Part 1(f); OIC precedent *Ms X and DPC*, OIC-148534-B8S7P2). The exclusion is not discretionary; no appeal pursued. See PROCESS_LOG entry 40.
**Inputs:** None.
**Outputs (as received):** `data/ie/dpc_foi/{FOI Request Thesis 20260518.pdf, foi_request_letter_2026-05-04.md, Sarah Novotny FOI-28-2026-OOS.pdf}` (request + refusal).
**Consequence for the pipeline:** DV4 dropped to descriptive (no public per-controller complaint denominator); DV3 redefined to inquiry-commencement → decision (reconstructed from the DPC decisions database at dataprotection.ie/en/dpc-guidance/decisions + the EDPB OSS register), with a complaint→decision overlay where disclosed; DV2_draft bounded to the public Article 65 corpus. DV1/DV2 reconstructed from the GDPR Enforcement Tracker cross-checked against the DPC decisions database. The decisions-database reconstruction replaces this stage as the DV source of record.

### 9.2 — CRO filings (Week-2)

**Script:** `scripts/collect_ie_cro_filings.py`
**Source:** Companies Registration Office (cro.ie). Per-document fee ~€2.50.
**Outputs:** `data/ie/cro/{firm_slug}/{year}.pdf` + `data/ie/cro/extracted_metrics.csv`.
**Schema of extracted_metrics.csv:** `firm_name | iso_year | ie_entity_name | turnover_eur | avg_employees | filing_date | source_doc_path`.

### 9.3 — lobbying.ie returns (Week-2)

**Script:** `scripts/collect_ie_lobbying.py`
**Source:** lobbying.ie public CSV/JSON exports.
**Outputs:** `data/ie/lobbying_ie/raw/` + `data/ie/lobbying_ie/aggregated.csv`.
**Schema of aggregated.csv:** `firm_name | iso_period | returns_count | distinct_dpos_count | distinct_subjects_count`.

### 9.4 — noyb + EDPB OSS register (Week-3)

**Script:** `scripts/collect_ie_noyb_edpb.py`
**Sources:** noyb.eu/cases (NGO complaints tracker); EDPB one-stop-shop register.
**Outputs:** `data/ie/noyb_edpb/{noyb_cases.csv,edpb_oss.csv,reconstructed_complaints.csv}`.
**Schema of reconstructed_complaints.csv:** `firm_name | iso_year | complaint_count_noyb | complaint_count_edpb_oss | complaint_count_combined | data_source`.

### 9.5 — CSO IE GNI* + headline GDP (scripted, Phase A 2026-06-21)

**Script:** `scripts/collect_cso_macro.py` (supersedes the earlier ad-hoc `gni_star.csv` download).
**Source:** CSO PxStat JSON-stat read API, table **NA001** ("Modified Gross National
Income at Current Market Prices"), which carries both series as items within dimension
`C03399V04176`: item `"10"` = Modified GNI\*, item `"01"` = GDP at current market prices.
Units EUR million, annual. API + item codes were resolved against the live PxStat
catalogue and are recorded (with the 2026-06-21 verification date) in the module
docstring — never constructed from memory (PROCESS_LOG entry 39; `feedback_verify_urls`).
**Outputs:** `data/ie/cso/cso_macro.csv` (`year, gnistar_eur_m, gdp_eur_m`; 2018–2024
populated, 2025 left NaN pending publication — never imputed).
**Re-run:** `python scripts/collect_cso_macro.py`. The parser is unit-tested
(`tests/test_collect_cso_macro.py`).

> **Reproducibility caveat — official-statistics vintage drift.** The collector is
> deterministic and re-runnable, but the CSO **revises** national-accounts vintages:
> a re-run in a later quarter can return slightly revised GNI\*/GDP figures for prior
> years and will eventually populate 2025. This is inherent to live official series,
> not a defect in the script. The committed `cso_macro.csv` snapshot is the pinned
> vintage the Big Tech panel (`bigtech_panel.csv`, IV2 / IV2_gdp) was built from —
> reproduce the *panel* from that snapshot; re-run the *collector* only to refresh to
> the current vintage (and re-record the snapshot if you do).

---

## Stage 10 — IE panel assembly (post-pivot)

**Script:** `scripts/assemble_ie_panel.py`
**Inputs:** All Stage 9 outputs + `data/eu/orbis/...` (global firm size from Orbis carries over).
**Outputs:** `data/ie/ie_panel.csv` (target shape: 13 firms × 8 years = 104 rows).
**Schema:** see design spec §4 variable table.

### Aggregation rules
- Multiple IE entities per firm (e.g., Apple Sales International + Apple Operations International + Apple Distribution International) → sum.
- Successor entities (X Corp ← Twitter International Co; ByteDance IE entity restructure 2023) → trace and treat as continuous unless legal demerger.
- Genuine zero-years (firm without any IE entity in a given year) → coded as 0, flagged in column `ie_presence_zero_flag = True`.

---

## Stage 11 — IE analysis (post-pivot)

**Notebooks:**
- `notebooks/ie_01_descriptive.ipynb` — per-firm summary statistics, gap inventory, coverage check
- `notebooks/ie_02_preliminary.ipynb` — pooled spec only (early public-data pass)
- `notebooks/ie_03_panel_analysis.ipynb` — three specs (pooled / firm-FE / RE), PPML + wild-cluster bootstrap, robustness ladder

**Outputs:** `outputs/ie/{descriptive.md, preliminary.md, panel_analysis.md, figures/}`.

---

## Stage 12 — Control-cohort panel build (built 2026-05-19/20)

> **Status:** Stage 12 is **built and committed** (branch `thesis/control-cohort-panel`), parallel to the still-planned Big Tech path in Stages 9–11. The 4-firm control cohort uses a distinct, smaller pipeline: Orbis financials (manual pull + isolated gap-fill) for IV1/IV3, GDPR Enforcement Tracker for DV1/DV2, and an independent corporate-group re-pull for the DV entity-name-match universe. DV3/DV4 were originally FOI-gated; after the FOI refusal (16 June 2026; §9.1) DV4 is dropped to descriptive and DV3 is reconstructed from the DPC decisions database + EDPB OSS register (inquiry duration).

**External credentials:** Orbis Europe via institutional access (TCD EZproxy + SSO). Required only to refresh the manual pull or collect additional gap-fill — *not* to run the assembler from already-collected files.

### 12.1 — Independent Orbis re-pull verification (collected 2026-05-18)

**Browser session:** debug Chrome on CDP port 9222, authenticated against Orbis Europe via `orbiseurope-r1-bvdinfo-com.elib.tcd.ie` (TCD SSO). Playwright MCP attached to the running browser.

**Procedure (per firm):**
1. `Companies/Search → Start again` (clear accumulated steps).
2. `Search/By/BvDId` → paste recorded GUO/anchor BvD ID → Search → OK.
3. Open company report → navigate to `Corporate group` section.
4. `Export to Excel` (Custom export) → name `verify_<firm>_<seed>_corpgroup_2026-05-18` → Export.
5. `Companies/Exports` → wait for ready → Download → move to `data/verification_repull_2026-05-18/controls/`.

**Scripts:**
- `scripts/build_controls_combined.py` — reads the 4 `.xlsx` exports, applies `Country ISO = IE AND (Total% > 50.00 OR Total% = WO OR edge_na_dir)` filter, dedupes to unique BvD ID, emits `controls/controls_combined.csv` + per-firm summary.
- `scripts/diff_controls_vs_cohort.py` — diffs `controls_combined.csv` against `data/ie/orbis/cohort_subsidiaries.csv`; emits `controls/DISCREPANCY_REPORT.md`.

**Result:** 0 cohort_only mismatches across all 4 firms (re-pull is a strict superset of the recorded cohort). See PROCESS_LOG entry 32.

**Re-run:** if the 4 `.xlsx` exports are present in `data/verification_repull_2026-05-18/controls/`:
```sh
source .venv/bin/activate
python scripts/build_controls_combined.py
python scripts/diff_controls_vs_cohort.py
```

### 12.2 — Centric Orbis gap-fill (collected 2026-05-20)

**Purpose:** supply the IV1/IV3 cells for the 3 Centric IE operating entities absent from the manual pull (`IE603980` Soursop, `IE473446` Centric Health Primary Care, `IE430319` Primacare).

**Procedure (Playwright MCP / authenticated browser):**
1. `Companies/Search/By/BvDId` → paste 6 IDs (3 priority + 3 light-touch to verify), newline-separated → Search → OK → List.
2. For each entity that resolves, open its report → `Key financials & employees` section → read turnover (`th USD`) and employees per year via JS evaluate (`BookSection=KEYFINANCIALS`).
3. Manually transcribe non-`n.a.` rows into the tidy CSV.

**Output:** `data/ie/orbis_gapfill_2026-05-19/centric_financials.csv` — tidy schema `bvd_id,year,turnover_th_usd,employees`. Light-touch entities not in Orbis are recorded in the dir's `README.md` as a documented coverage limitation, not imputed.

**Isolation guarantee:** the gap-fill directory NEVER overwrites `data/ie/orbis/`. The assembler reads `data/ie/orbis/` as primary and the gap-fill file only for cells absent from the primary, tagging gap-filled rows `iv_source = gapfill_2026-05-19`. See PROCESS_LOG entry 34.

### 12.3 — Control-cohort panel assembly

**Script:** `scripts/assemble_ie_control_panel.py` (235 lines, idempotent, read-only on `data/ie/orbis/`).

**Reads (all read-only):**
| File | Purpose |
|---|---|
| `data/ie/orbis/cohort_subsidiaries.csv` | IV1/IV3 primary source (manual pull) |
| `data/ie/orbis_gapfill_2026-05-19/centric_financials.csv` | IV1/IV3 gap-fill (optional; assembler degrades gracefully if absent) |
| `data/ie/manual/cohort_orbis_ids.csv` | per-firm IV rules + DV transcription-integrity check totals |
| `data/eu/enforcement/enforcement_tracker.csv` | DV1/DV2 single source (GDPR Enforcement Tracker) |
| `data/verification_repull_2026-05-18/controls/controls_combined.csv` | DV name-match universe (verified BvD set used in `validate()` assertion #3) |

**Writes:** `data/ie/processed/control_cohort_panel.csv` — 4 firms × 8 years = **32 rows × 24 columns** (identity + DV + IV + controls + provenance). Per-firm IV rule: BOI/VIEC consolidated (single-BvD), Centric/Vodafone enumerated standalone sum. Currencies held as-found (IV1 in `th USD`, DV2 in `EUR`; no conversion this pass).

**Verify (one-liner):**
```sh
source .venv/bin/activate && python -m pytest tests/test_assemble_ie_control_panel.py -q
```
Expected: 7 passed.

**Run end-to-end:**
```sh
source .venv/bin/activate
python scripts/assemble_ie_control_panel.py
```
Expected output: `Wrote .../control_cohort_panel.csv (32 rows)` + a 4-row coverage table + a pending-status line. Idempotent; re-running produces the same CSV.

**Tests:** `tests/test_assemble_ie_control_panel.py` (7 tests covering constants, DV reconciliation, Orbis cell parser, per-firm IV rule, panel shape + key cells, validator pass on good panel, validator reject on row-drop).

### 12.4 — Paper-to-artifact map (control cohort)

| Paper element | Producing script | Reads | Writes | Runtime |
|---|---|---|---|---|
| Control-cohort panel CSV | `scripts/assemble_ie_control_panel.py` | 5 sources above | `data/ie/processed/control_cohort_panel.csv` (32 × 24) | ~1 s |
| Verified entity sets | `scripts/build_controls_combined.py` | 4 `.xlsx` corp-group exports | `data/verification_repull_2026-05-18/controls/controls_combined.csv` | ~1 s |
| Cohort-vs-repull discrepancy report | `scripts/diff_controls_vs_cohort.py` | `controls_combined.csv` + `cohort_subsidiaries.csv` | `data/verification_repull_2026-05-18/controls/DISCREPANCY_REPORT.md` | ~1 s |

### 12.5 — Known limitations (this stage)

- **DV1/DV2 single-sourced** from the GDPR Enforcement Tracker (crowd-maintained secondary source); the `cohort_orbis_ids.csv` totals are a hand transcription of the same source — `validate()` reconciliation is a transcription-integrity check, NOT independent corroboration. Primary-source DV2 verification (against DPC published decisions / press releases / annual reports) is booked as a follow-up in `docs/superpowers/specs/2026-05-19-control-cohort-panel-design.md` §10.
- **DV3/DV4 after FOI refusal.** FOI sent 2026-05-18 (as-sent PDF: `data/ie/dpc_foi/FOI Request Thesis 20260518.pdf`) was **refused in full 16 June 2026** (`data/ie/dpc_foi/Sarah Novotny FOI-28-2026-OOS.pdf`; FOI-2026-28) — DPC statutorily outside the FOI Act except for general-administration records. **DV4 dropped to descriptive** (no public per-controller complaint denominator); **DV3 redefined** to inquiry-commencement → decision from the DPC decisions database + EDPB OSS register, with a complaint→decision overlay where disclosed. See PROCESS_LOG entry 40.
- **Centric IV1/IV3 2019–2025 coverage gap.** Two operating entities (`IE473446`, `IE430319`) switched to abridged-accounts filings under the Companies Act 2014 small/micro exemption post-FY 30/06/2018; Orbis cannot surface abridged accounts. Gap-fill recovers FY 2018 only; 2019–2025 remain `n.a.` (documented coverage limitation, not imputed). PROCESS_LOG entry 34.
- **`iv_source` is single-valued per firm-year**, assuming each entity is sourced wholly from `manual` OR wholly from `gapfill_2026-05-19` (true for the current Centric design). If gap-fill is ever expanded to partial per-metric fills, switch `load_iv()` to per-metric provenance (flagged in code comment and spec §10).
- **IV2 (receipts / GNI*) pending** the currency-path decision (IV1 currently in `th USD`, GNI* in EUR — no conversion this pass).
- **IV4 / IV5 (lobbying.ie) — all 17 firms collected (2026-07-03 re-pull).** collect_lobbying_ie.py pulls 13 Big Tech + 4 control firms in one run and writes lobbying_bigtech.csv + lobbying_controls.csv; the control assembler joins iv4/iv5 with a NaN fallback when the file is absent.
- **N = 4 controls** is a descriptive/robustness baseline, not an independently-powered inferential panel (parent design §129).

---

## Stage 13 — Big Tech panel build (Phase A 2026-06-22; entity-recovery + lobbying 2026-07-02)

13 EU-designated firms × 2018–2025 = 104 firm-years → `data/ie/processed/bigtech_panel.csv` (34 cols, EUR). Spec `docs/superpowers/specs/2026-06-19-bigtech-panel-design.md`; PROCESS_LOG entries 41–43.

### 13.1 — Orbis IE-entity pull (manual, authenticated)

| Item | Detail |
|------|--------|
| Source | Orbis Europe (Moody's), TCD EZproxy authentication |
| Method | Drive an authenticated debug-Chrome session over its CDP endpoint (`localhost:9222`) with Playwright (`connect_over_cdp`). Fresh search → **Identifiers ▸ BvD ID number** → paste the 46 IE BvD IDs → **VIEW RESULTS** → load the saved view **`BigTech IE panel EUR 2018-2025`** (absolute years 2018–2025, EUR at each closing date, thousands; identification + consolidation code + BvD ID + per-year turnover + per-year employees) → **Excel → Export → Download**. |
| Output | `data/ie/orbis_bigtech_2026-07-02/bigtech_ie_batch46_2026-07-02.xlsx` (46 rows, "Results" sheet). Provenance + the 46 IDs + exclusions in that dir's `README.md`. |
| Note | Not fully scriptable (authenticated GUI export). The 46-ID list, saved-view spec, and the LinkedIn `IE477441` / Snap / Alibaba negative findings are recorded so the pull is re-runnable by hand. Supersedes the 27-entity `orbis_bigtech_2026-06-19/` backbone. |

### 13.2 — Deterministic transforms (scripted, idempotent)

```bash
source .venv/bin/activate    # from the thesis root
python scripts/collect_bigtech_orbis.py    # xlsx → bigtech_orbis_tidy.csv (368 rows, EUR, prefers EUR cols)
python scripts/collect_cso_macro.py        # CSO PxStat NA001 → cso_macro.csv (GNI*/GDP)
python scripts/collect_lobbying_ie.py      # api.lobbying.ie → lobbying_bigtech.csv (IV4/IV5) + returns_raw/ + pull_manifest.json
python scripts/assemble_bigtech_panel.py   # → data/ie/processed/bigtech_panel.csv (104 × 34)
python -m pytest tests/ -q                 # 39/39 green at stage completion (2026-06-22); full suite is 70 tests as of 2026-07-03
```

### 13.3 — lobbying.ie (fully reproducible, no browser/auth)

`collect_lobbying_ie.py` hits the **public** `api.lobbying.ie` JSON API with plain HTTP GETs — no EZproxy, no login, no CDP. `LobbyistSearch/Get?name=` resolves org identities; `Search?lobbyist=<exact org name>` returns that org's returns (server-side exact-name filter, re-checked client-side against the committed `FIRM_ORG_NAMES`). IV4 = distinct returns per firm-year; IV5 = distinct senior DPOs (Ministers, Secretaries General, Special Advisers). 8 filers get real counts; 5 confirmed non-registrants get observed 0 (complete statutory register). Anyone can re-run it to regenerate `lobbying_bigtech.csv` (bounded by the pull date; later filings excluded).

2026-07-03 re-pull: scope extended to 17 firms (CONTROL_FIRM_ORG_NAMES resolved live); outputs split into lobbying_bigtech.csv (13 firms) and lobbying_controls.csv (4 firms); pull_manifest.json now carries pull_date. The re-pull also fixed a pagination bug (currentPage is 1-indexed on api.lobbying.ie; the earlier code truncated registrants with >100 returns) — a fail-loud shortfall guard now verifies fetched count == server Total; corrected values supersede the 2026-07-02 pull for microsoft-2025.

**Snapshot contract:** the register is live — returns are filed continuously — so re-running `collect_lobbying_ie.py` **overwrites** the committed dated snapshot and will legitimately move iv4/iv5 away from the values the panels (and thesis) report. The committed CSVs (dated by `pull_date` in `pull_manifest.json`) are the source of record; re-pull only deliberately, then regenerate all three panels and record the drift in a PROCESS_LOG supersession entry (the entry-47 drift table is the model). See §14.6 for the full live-source list.

### 13.4 — Known limitations (this stage)

- **Entity census is a judgement.** `iv1_ie_receipts` sums all IE entities per firm (spec §6); which affiliated entities "belong" is contestable. `consolidation_code` is captured for the Apple `IE076941` C1-dedup robustness pass (AOI C1 = €199.5bn; `iv2` peaks at 0.85, not >1.0). Amazon EU S.à r.l. / AWS EMEA S.à r.l. excluded as LU legal-form (documented in the pull README).
- **iv3 employment 67/104, wedge 66/104** — Irish ULCs frequently omit per-year headcount in Orbis; missing where the entity files no employee count.
- **Control-panel EUR reconciliation done (Stage 14.1, entry 44);** the imputed euro-split (`iv1_local_imputed` / `iv1_routed_imputed`) is populated as of 2026-07-03 (robustness/appendix only); `ctl1`/`ctl2`/`ctl3` populated 2026-07-04 (Stage 15 — public-filings GUO size, DPC capacity corpus, OSS flags); `iv6` (EU TR robustness join) remains pending.
- **DV3 built (Stage 14.3, entry 45); DV4 descriptive (entry 40).** DV3 inquiry-duration is reconstructed from a curated cited corpus and populated for 11/13 firm-years in `combined_panel.csv`.

---

## Stage 14 — Combined panel (control ⊕ Big Tech) + DV3 inquiry duration (2026-07-02/03; entries 44–45)

> **Status:** built and committed (entry 44) / built this session (entry 45). Produces the analysis-ready `data/ie/processed/combined_panel.csv` (136 firm-years × 37 cols).

### 14.1 — Control panel reconciled to EUR (entry 44)

The control panel was `th USD`; reconciled to EUR on the same Orbis-at-closing-date basis as the Big Tech panel so the two share a currency.

```bash
python scripts/collect_ecb_rates.py          # ECB year-end USD→EUR (Frankfurter API) → data/ie/manual/ecb_usd_eur_yearend.csv
python scripts/assemble_ie_control_panel.py  # turnover from data/ie/orbis_controls_eur_2026-07-02/, IV2/iv2_gdp vs CSO → control_cohort_panel.csv (32 × 25)
```

Turnover re-pulled fresh from Orbis in EUR (13/16 control BvD IDs; the 3 missing Centric entities file abridged accounts). Employees kept as-is (currency-independent). Centric FY2018 gap-fill is the sole synthetic conversion (ECB 31-Dec-2018 rate). Downstream ripple: the Big Tech `imputation_benchmark` re-bases to EUR (1505.42 → 1327.12; entry 44.3), no Big Tech IV/DV value changes.

### 14.2 — Combined 136-row panel (entry 44)

```bash
python scripts/build_combined_panel.py       # row-concat control (32) + Big Tech (104) → combined_panel.csv
```

Fail-loud invariants: control columns ⊆ Big Tech columns, disjoint `firm_id`, EUR-everywhere, `sample` ∈ {control, bigtech}. Big-Tech-only columns are NaN for control rows.

### 14.3 — DV3 inquiry-duration reconstruction (entry 45; **curated cited corpus, deterministic pipeline**)

DV3 = `decision_date − inquiry_commencement_date` (primary) + `complaint/incident → decision` overlay (where disclosed). Commencement dates live in prose in DPC/EDPB documents (no API), so the reproducible artifact is `data/ie/dpc_decisions/dv3_inquiry_durations.csv` — 20 decisions (19 verified 2026-07-03 + the IN-18-5-7 Instagram row added with the ETid-1543 split, §14.5), **every date carrying a source URL + verbatim quote**, hand-verified against primary sources on 2026-07-03 (see `data/ie/dpc_decisions/README.md`). The pipeline is offline/deterministic:

```bash
python scripts/collect_dv3_durations.py      # load corpus → per-decision durations → firm-year mean rollup → ±21d tracker cross-check
# build_combined_panel.py auto-applies DV3 (apply_dv3) when the corpus is present → dv3_proc_days + dv3_n_decisions_timed/_n_decisions/_complaint_days
python -m pytest tests/ -q                    # 56/56 green at stage completion (2026-07-03); full suite is 70 tests as of 2026-07-03
```

- **Decision date = adopted date** (true end of inquiry), not the tracker's announcement date; a ±21-day tracker cross-check guards against transcription error (announcement legitimately lags adoption ≤ ~3 wk).
- **Rollup = mean** of a firm-year's timed decisions; the per-decision `decision_durations()` table is the source of record (max/median a one-line swap).
- **Coverage:** 15/20 decisions timed → **11/13 firm-years** get `dv3_proc_days` (corpus grew 19 → 20 with the IN-18-5-7 Instagram row on 2026-07-03, §14.5; meta-2023 was already timed, so the firm-year count is unchanged). NaN by design: `boi`-2022 (no commencement disclosed), `vodafone_ie`-2021 (criminal prosecution, not a s.110 inquiry). Undisclosed anchors are blank, never guessed.

### 14.4 — Known limitations (this stage)

- **DV3 measures inquiry duration, not complaint latency** (the citizen-side wait is unobservable post-FOI except via the sparse 6-firm-year overlay).
- **Mixed date precision** — month-only starts (transfers €1.2B "Aug 2020"; passwords "Apr 2019") placed mid-month (±~15 d, immaterial at multi-year scale, flagged in the corpus).
- **€1.2B transfers inquiry was stayed by the High Court Aug 2020 → 20 May 2021 (~9 mo)** — raw duration overstates active regulator time (corpus note).
- **DV2 flag — RESOLVED 2026-07-03:** the tracker's €390M for ETid-1543 is the *combined* Facebook €210M + Instagram €180M announced together (a DV2 modelling question surfaced by the DV3 curation); it is now split into IN-18-5-5 (€210M) + IN-18-5-7 (€180M) via `DECISION_SPLITS` in `scripts/bigtech_dv.py`; see §14.5.
- **Control IV4/IV5 and euro-split — both done 2026-07-03:** control iv4/iv5 populated via `lobbying_controls.csv` from the 17-firm re-pull (§12.5); the imputed euro-split (`iv1_local_imputed` / `iv1_routed_imputed`) populated, robustness/appendix only (§13.4).

### 14.5 — Tidy-up triple (2026-07-03)

- **DV1/DV2 split:** tracker ETid-1543 (EUR 390M) split into IN-18-5-5
  Facebook EUR 210M + IN-18-5-7 Instagram EUR 180M via `DECISION_SPLITS`
  in `scripts/bigtech_dv.py` (fail-loud sum/uniqueness guards); DV3 corpus
  gains the matching Instagram row (20 decisions). meta-2023 dv1 = 4.
- **Apple C1-dedup robustness:** `python scripts/robustness_apple_c1.py`
  → `outputs/ie/apple_c1_dedup_robustness.{csv,md}` (sum-all vs ex-AOI
  `IE076941`; panel unchanged).
- **Euro split populated** (former Adaptation 2): see §13.4.

### 14.6 — IE-era live-source drift risks (snapshot contract)

The EU-27 freshness table (§Data currency) and drift-risk list (§Reproducibility validation) predate the IE pivot. The IE pipeline's live sources, their committed snapshots, and what a re-pull would do:

| Source | Committed snapshot | Refresh command | Drift risk on re-pull |
|---|---|---|---|
| lobbying.ie register | `data/ie/lobbying_ie/*.csv` + `returns_raw/` (pull_date 2026-07-03) | `python scripts/collect_lobbying_ie.py` | **High** — returns filed continuously; iv4/iv5 will rise. Fail-loud guard verifies pagination completeness. |
| CSO PxStat NA001 (GNI*/GDP) | `data/ie/cso/cso_macro.csv` | `python scripts/collect_cso_macro.py` | **Medium** — annual national-accounts revisions can move back-series GNI*/GDP → iv2/iv2_gdp shift; 2025 values fill in when published. |
| ECB/Frankfurter FX | `data/ie/manual/ecb_usd_eur_yearend.csv` | `python scripts/collect_ecb_rates.py` | **Low** — historical year-end reference rates are stable. |
| Enforcement Tracker (IE subset) | `data/eu/enforcement/enforcement_tracker.csv` (2026-04-19) | `python scripts/collect_eu_enforcement_tracker.py` | **Medium** — new DPC decisions post-snapshot change DV1/DV2; a re-pull that alters the ETid-1543 row trips the `DECISION_SPLITS` fail-loud guard by design. |
| Orbis (Big Tech 46-entity, controls EUR, GUO) | `data/ie/orbis_bigtech_2026-07-02/`, `data/ie/orbis_controls_eur_2026-07-02/` | Manual authenticated pull (Stages 13.1/14.1 procedures) | **Medium** — Orbis editions add/drop entities (e.g. LinkedIn `IE477441` vanished between April and July 2026 editions). |
| DPC annual reports (ctl2 capacity corpus) | `data/ie/dpc_capacity/dpc_capacity.csv` | `python scripts/collect_dpc_capacity.py` (curated corpus; not a scraper) | **Low** — annual publication; each year's budget/headcount figure is fixed once the AR is published. |
| EDPB Art-60 register (ctl3 OSS flags) | `data/ie/dpc_decisions/decision_oss_flags.csv` | `python scripts/collect_oss_flags.py` (curated corpus; not a scraper) | **Low** — decisions are final once published; flags do not change post-publication. |
| Public filings / GUO corpus (ctl1 global size) | `data/ie/guo_public/guo_size_public.csv` → `guo_size_th_eur.csv` | `python scripts/collect_ecb_rates.py` → `python scripts/collect_guo_size.py` | **Low** — annual filings (10-K/20-F); press-quality rows (private parents) are flagged in-corpus via `src_quality` and should be excluded in a robustness pass. |

**Rule:** committed snapshots are the dated source of record; every panel number regenerates from them offline. Re-pull a live source only deliberately; afterwards regenerate all three panels (`assemble_bigtech_panel` → `assemble_ie_control_panel` → `build_combined_panel`), re-run the suite, and file a PROCESS_LOG supersession entry for any changed value (entry 47's drift table is the model).

### 14.7 — IE-pipeline reproducibility validation (interim note, 2026-07-04)

The §Validation byte-identity rerun above covers the **EU-27** pipeline only (2026-04-20). For the **IE** pipeline, the equivalent assurance currently rests on three mechanisms rather than a tabulated clean rerun:

- the assembly layer is **deterministic from the frozen snapshots** (no RNG, no network at assembly time), so `assemble_bigtech_panel` → `assemble_ie_control_panel` → `build_combined_panel` reproduces `combined_panel.csv` byte-identically from a fresh clone (136 × 37 when this note was written; **136 × 42 as of Stage 18**, five columns added by entries 50–63 without changing a row);
- the **70-test pytest suite** (**449 as of Stage 18**) pins the load-bearing values (meta-2023 dv1/dv2, DV3 corpus counts and two hand-verified durations, euro-split identity/floor, panel shapes, currency tags, fail-loud guards);
- the 2026-07-03 whole-branch review **independently recomputed** the key derived cells (dv3 means, euro-split arithmetic, Apple iv2, corrected lobbying values from the raw JSONs) and matched the committed panels exactly.

**Pre-submission task:** run a full end-to-end clean rerun (fresh venv, fresh clone, stages 13–14) and tabulate byte-identity per paper element here, in the same format as the EU-27 validation table.

## Stage 15 — ctl batch (2026-07-04)

Populates the three control columns that block or weaken Spec B (the H2 capacity test) ahead of the three-spec analysis: `ctl2_dpc_budget`/`ctl2_dpc_headcount`, `ctl3_oss_share`, `ctl1_global_size`. Design spec `docs/superpowers/specs/2026-07-04-ctl-batch-design.md`. All three follow the same pattern established for DV3 (§14.3): a hand-curated, cited corpus (every value carries a source URL actually fetched at curation time plus a verbatim quote or precise figure reference; unverifiable values stay blank, never guessed) plus a deterministic, offline loader that joins it onto the panels.

### 15.1 — The three corpora

| ctl | Corpus | Rows | Citation contract | Curated |
|---|---|---|---|---|
| ctl2 (DPC capacity) | `data/ie/dpc_capacity/dpc_capacity.csv` | 8 (one per year 2018–2025) | Every `budget_eur`/`headcount` value cites the DPC's own Annual Report (`*_src` URL + `*_quote`); 2024/2025 corroborated against the Oireachtas Revised Estimates (Vote 44/43). | 2026-07-04 (2024/2025 rows re-fetched/re-verified same day — see "ctl2 fix" in `data/ie/dpc_capacity/README.md`). |
| ctl3 (OSS flags) | `data/ie/dpc_decisions/decision_oss_flags.csv` | 15 (one per Big Tech decision counted in DV1) | Each row's `oss` (1 = Article-60 cross-border, 0 = domestic) cites the EDPB Article-60 register entry or decision text (`oss_src` + `oss_quote`). | 2026-07-04. |
| ctl1 (GUO global size) | `data/ie/guo_public/guo_size_public.csv` → `guo_size_th_eur.csv` | 97 (13 firms × up to 8 years) | Each `revenue_m` cites the fetched 10-K/20-F/press URL + a verbatim quote or figure reference (`src` + `quote`); `src_quality` ∈ {`filing`, `press`} records the evidentiary tier. | 2026-07-04, via a four-way research fan-out (US large-cap 10-K filers; US mid-cap + Twitter 10-K filers; CN 20-F filers; private parents via press) with controller spot-verification of a sample from every group against the cited sources before commit. |

### 15.2 — Run commands

```bash
python scripts/collect_ecb_rates.py          # extends ecb_fx_yearend.csv (USD + CNY) alongside the existing ecb_usd_eur_yearend.csv
python scripts/collect_guo_size.py           # guo_size_public.csv + FX -> data/ie/guo_public/guo_size_th_eur.csv (assembler-expected schema)
python scripts/assemble_bigtech_panel.py     # GUO_SIZE repointed to guo_size_th_eur.csv -> ctl1_global_size
python scripts/assemble_ie_control_panel.py  # unchanged; re-run for freshness
python scripts/build_combined_panel.py       # applies DV3 -> ctl2 -> ctl3, in that order
python -m pytest tests/ -q                   # 85/85 green at stage completion (2026-07-04)
```

### 15.3 — Analytic notes for the analysis session

- **ctl2 is year-level, not firm-level**, so in the firm-FE + year-FE specification it is collinear with the year dummies and drops out; it identifies only in the pooled and RE specifications — precisely where Spec B's H2 conditional-null signature (β_footprint ≈ 0 ∧ β_capacity > 0) is read. This is inherent to the design, not a data defect.
- **ctl3 is NaN, not 0, for any firm-year with no enforcement** (`dv1_enf_count == 0`): a share of zero decisions is undefined, so it is left unguessed rather than coded as no-OSS. Control rows keep their existing 0 (all-domestic by construction).
- **ctl3 has zero within-Big-Tech variance:** every one of the 8 enforced Big Tech firm-years verifies as Article-60 cross-border (`ctl3_oss_share == 1.0` throughout; 15/15 cited decisions are OSS). ctl3 therefore only supports a **Big-Tech-vs-control contrast** (Big Tech = 1.0 vs. control = 0.0 by construction) — it carries no within-Big-Tech-panel identifying variation and cannot be used as a within-firm or within-Big-Tech-sample regressor.
- **ctl1 is public-filings-based, not Orbis-consolidated** — a documented deviation from the Big Tech spec §8 ("Orbis GUO consolidated"), taken because the July Orbis session never exported a GUO-size view and public filings are independently verifiable without an authenticated pull. Of the 97 populated firm-years, 84 rest on audited filings (`src_quality = filing`: 10-K/20-F) and 13 on named, dated press for private parents (`src_quality = press`: ByteDance, Roadget/SHEIN, X Corp post-2022) — **the analysis session should run a robustness pass excluding the 13 `press` rows**, per the design spec's recommendation (not implemented here). An Orbis GUO re-basing remains optional future work. See also the Roadget/SHEIN entity caveat (the 2022/2024 press figures describe the SHEIN group generally; Roadget Business Pte Ltd is the named GUO only in the 2021 Reuters exclusive) at `data/ie/guo_public/README.md`.
- **ctl1 × ctl3 sample interaction:** ctl1 is Big-Tech-only (0/32 control rows by scope), so any combined-sample specification that includes ctl1 listwise-drops all 32 control rows — which removes exactly the rows that give ctl3 its only variation. **ctl1 and ctl3 cannot enter the same combined-sample specification** without ctl3 degenerating to a constant; use them in separate specifications (or restrict ctl1 specs to the Big Tech sample, where ctl3 is constant anyway).

## Stage 16 — Three-spec analysis (2026-07-05)

Runs the committed three-specification analysis (pooled / firm-FE+year-FE / RE; Spec A/B;
PPML primary; score wild-cluster bootstrap, Kline & Santos 2012; MacKinnon-Webb 2018 weights)
on `data/ie/processed/combined_panel.csv` (entry-49 state, frozen). Design spec:
`docs/superpowers/specs/2026-07-04-three-spec-analysis-design.md`.

New dependency: `wildboottest==0.3.2` (OLS wild-cluster bootstrap, robustness R1) —
`pip install wildboottest==0.3.2` in the shared venv. Pinned: `ie_three_spec.ols_wcb_pvalue`'s
adapter targets 0.3.2's numba-jitted cluster path (`WildboottestCL.get_denom`, which requires
a numeric — not object/string — cluster array) and its `param`-indexed output frame
(`out.loc[coef, "p-value"]`, not a `param` column); an untested newer release could change
either without warning.

```sh
source .venv/bin/activate
python scripts/run_three_spec_analysis.py          # ~20 seconds (bootstrap is vectorized; CI bisection dominates); seed 20260704, deterministic
pytest tests/test_ie_three_spec.py tests/test_run_three_spec.py -q
```

Outputs: `outputs/ie/three_spec_primary.md` (headline grid + divergence verdicts),
`outputs/ie/three_spec_robustness.md` (R1–R9 + descriptives),
`outputs/ie/three_spec_results.csv` (machine-readable grid).
Idempotent: re-running regenerates byte-identical outputs.

**DV2 unit (2026-07-05, `thesis/dv2-rescale`):** DV2 (fine amount) enters every model in
**EUR millions**, not raw EUR (`ie_three_spec.DV_TRANSFORMS`, design-build time only — the
panel CSV is untouched). PPML slope coefficients and the score-WCB statistic are exactly
invariant to this scaling (verified by a dedicated regression test); the change is purely
numerical stability — it recovered 16 of 19 previously `not_estimable` primary dv2 PPML
cells (3 firm-FE cells with only 4 retained clusters remain infeasible). dv1 outputs are
byte-identical to the prior run.

### 16.1 — H2 companion table (2026-07-06)

The same driver run also writes the H2 companion outputs (spec
`docs/superpowers/specs/2026-07-06-h2-companion-table-design.md`):

- `outputs/ie/three_spec_h2_companion.md` — ctl2 (DPC capacity) coefficient from
  every variant-B fit (34 rows: 24 primary pooled-B/re-B, R3 ×2, R5 ×2, R6 ×4, R9 ×2),
  score-WCB p (Webb + Rademacher, seed 20260704) in PPML cells, analytic
  Mancl–DeRouen in GEE cells, alongside the headline-IV coefficient from the same
  fit (the H2 joint signature). `run_id` joins 1:1 to `three_spec_results.csv`.
- `outputs/ie/three_spec_h2_companion.csv` — machine-readable companion grid.

The three Stage-16 outputs regenerate byte-identical; the companion is additive
(verified 2026-07-06 by SHA-256 pre/post-run hashes on all three protected files —
the check doubles as the probe that no variant-B cell's companion computation
perturbs its main-grid row).

### 16.2 — DV1 unit correction + inference-presentation fixes (2026-07-06, entry 53)

Post-adversarial-review corrections (peer review 2026-07-06; PROCESS_LOG entry 53):

- **DV1 unit = concluded DPC decision.** `bigtech_dv.py` gains fail-loud
  `DRAFT_STAGE_EXCLUSIONS` (ETid-875, the EUR-0 draft stage of inquiry IN-18-5-5 —
  its final decision is the ETid-1543 Facebook split row) and a second
  `DECISION_SPLITS` entry (ETid-2484 EUR 251M → IN-18-10-1 EUR 11M + IN-18-11-1
  EUR 240M; verified against the DPC press release + decisions page). meta-2021
  dv1 = 1, meta-2024 dv1 = 3; firm-year fine totals unchanged. Both curated corpora
  (`dv3_inquiry_durations.csv`, `decision_oss_flags.csv`) amended to the same unit
  (still 20 decisions / 15 Big-Tech rows).
- **R8** reports coef + cluster SE only (p suppressed — analytic cluster-robust
  inference at G=4 is not meaningful); the R1–R9 legend states the 11 → 7
  iv2-missing attrition.
- **Presentation:** every results-table preamble now labels the 80% CI level
  (exclusion of 0 ↔ p < 0.20) and defines the verdict taxonomy (convergent =
  sign-only / divergent / uninformative).

All Stage-16 outputs regenerated deterministically under the corrected panel —
they **intentionally differ** from the entry-52 versions (the §16.1 SHA-256 stamp
is historical to the entry-52 state); result deltas are logged in PROCESS_LOG
entry 53.4 (headline: dv1×iv4 firm-FE Webb p 0.0577 → 0.1889; verdict.dv1.iv2
convergent → uninformative; H2 companion 28 estimable ctl2, min 2.166).

## Stage 17 — Review-major-fixes batch (2026-07-06/07)

Full-sweep response to the adversarial review's remaining Majors/Moderates
(`private_notes/peer_review_claude_2026-07-06.md`; design spec
`docs/superpowers/specs/2026-07-06-review-major-fixes-design.md`; branch
`thesis/review-major-fixes`). Three phases — data layer (17.1–17.3), estimation
layer (17.4), reporting (17.5) — landing in that order; commands below are
listed in dependency order, not commit order.

### 17.1 — DPC decisions census + R10 encoding

```sh
python scripts/collect_dpc_census.py    # LOCAL VALIDATOR, no network: reads the
                                         # already-committed, fully-cited
                                         # data/ie/dpc_decisions/dpc_decisions_census.csv
                                         # (28 rows, 17 sample firms searched; amended
                                         # 2026-07-28, entry 60) against
                                         # enforcement_tracker.csv and prints the
                                         # G2 reconciliation verdict:
                                         # "Census: 28 rows (19 fine, 23 dv1_encoding=adverse,
                                         #  5 dv1_encoding=no_violation). G2 reconciliation: clear."
                                         # G2 rule (Major 7, spec §1): a tracker-missing FINED
                                         # decision is a hard stop (human gate); zero missing here.
```

R10 confirmed-zero encoding (Major 10 / D3) is a data-layer edit, not a
separate script: Snap/Alibaba's `iv1`/`iv3` are set to genuine 0 (register-
verified absent, `data/ie/cro/core_absence_check_2026-07-06/`), promoting the
old NaN encoding to sensitivity rung R10. Both land through the panel
assemblers in §17.3.

### 17.2 — LinkedIn CRO gap-fill + lobbying client-field pull

```sh
# LinkedIn 477441 gap-fill (Mod 24) has NO collector script: the 8 purchased
# CRO filings (data/ie/cro/linkedin_477441/, 17 PDFs, 8 extraction targets)
# were extracted by hand (pdfplumber for digital-text PDFs; the Read tool's
# `pages` parameter, page-by-page, for scanned PDFs) into the cited corpus
# `data/ie/cro/linkedin_477441/linkedin_477441_financials.csv`. See that
# directory's README for the full extraction method, the FYE-change /
# 18-month-period mapping, and the FX-date sensitivity note. The corpus is
# read and merged automatically by assemble_bigtech_panel.py's
# load_linkedin_gapfill() in §17.3 — no separate invocation.

python scripts/collect_lobbying_ie.py --client-field
    # Supplementary pull (Mod 23): searches the api.lobbying.ie payload's
    # `client` field (a consultancy/lobbyist naming a firm as its client),
    # not just the registrant-name field the headline pull already covers.
    # Writes NEW additive columns only (iv4_client/iv5_client via
    # data/ie/lobbying_ie/lobbying_client_field.csv); headline iv4/iv5 stay
    # byte-identical. Runs cro_recall_audit() automatically over every
    # pre-filter candidate row's Clients[].Cro field before the exact-name
    # filter applies — this audit is what caught the bytedance/"TikTok
    # Technology Limited" (CRO 635755) name-variant miss on the 2026-07-06
    # pull (now in CLIENT_EXTRA_MATCH_NAMES) and motivated adding a
    # "LinkedIn" search token to microsoft's client-channel query.
```

### 17.3 — Panel regeneration (3 assemblers, incl. adoption-basis variants)

```sh
python scripts/assemble_bigtech_panel.py                          # -> bigtech_panel.csv (104 rows)
python scripts/assemble_bigtech_panel.py --year-basis adoption     # -> bigtech_panel_adoption.csv (104 rows; R21, Mod 14)
python scripts/assemble_ie_control_panel.py                        # -> control_cohort_panel.csv (32 rows)
python scripts/build_combined_panel.py                             # -> combined_panel.csv (136 rows; announcement basis, default)
python scripts/build_combined_panel.py \
    --bigtech-panel data/ie/processed/bigtech_panel_adoption.csv \
    --output data/ie/processed/combined_panel_adoption.csv \
    --year-basis adoption                                           # -> combined_panel_adoption.csv (136 rows)
```

`--year-basis adoption` is Moderate 14's R21 rung: `assemble_bigtech_panel.py`
buckets DV1/DV2 by `decision_adopted_year` instead of the tracker's
announcement year and writes a sibling file rather than overwriting the
primary panel; `build_combined_panel.py --year-basis adoption` passes the
same basis through to the ctl3 (OSS-flags) corpus join so the two panels'
DV1 rows and their OSS annotations agree on which year a decision belongs
to. Announcement year remains primary throughout the estimation layer
(§1 of the design spec); adoption year is read only by rung R21.

### 17.4 — Driver + power framing

```sh
python scripts/run_three_spec_analysis.py    # seed 20260704; deterministic;
                                              # ~72s user CPU time (74s wall) at this
                                              # stage — up from Stage 16's ~20s because
                                              # CI bisection reps rose 1999 -> 9999 and
                                              # the grid grew 106 -> 188 rows (72
                                              # primary-grid rows [60 primary cells +
                                              # 12 verdicts] + 116 robustness-ladder
                                              # rows R1-R22/stratified); printed
                                              # "primary grid: 72 rows; robustness
                                              # ladder: 116 rows; H2 companion: 38 rows"
                                              #
                                              # [SUPERSEDED 2026-08-02, Stage 18] Stage
                                              # 18's rungs R23/R24 take the ladder to
                                              # 120 rows (R1-R24) and the grid to 192;
                                              # the driver now prints "primary grid: 72
                                              # rows; robustness ladder: 120 rows; H2
                                              # companion: 38 rows" and runs ~97s.
python -m pytest tests/test_ie_three_spec.py tests/test_run_three_spec.py -q

python scripts/report_power_framing.py       # Major 1: per-SD / per-IQR rate-ratio
                                              # CIs + MDE for every footprint-IV
                                              # primary cell that wants a CI (pooled-A,
                                              # fe-A); applies the pre-specified
                                              # [0.80, 1.25] equivalence region and
                                              # states the confirmatory cell's verdict
                                              # ("underpowered null; H2's first
                                              # conjunct not certified") -> writes
                                              # outputs/ie/three_spec_power.md
```

Outputs regenerated: `outputs/ie/three_spec_primary.md`,
`outputs/ie/three_spec_robustness.md`, `outputs/ie/three_spec_results.csv`
(188 rows at this stage, up from 106; **192 after Stage 18**),
`outputs/ie/three_spec_h2_companion.{md,csv}`
(38 rows, up from 34), `outputs/ie/three_spec_power.md` (new),
`outputs/ie/three_spec_change_log.md` (new; the human-gate-3 cell-by-cell
old→new diff — read this before drafting results-chapter prose against the
new numbers). Re-running §17.4 regenerates every one of these byte-identical
(verified 2026-07-07 by re-running `run_three_spec_analysis.py` after this
stage's own commits landed: `git status` reported no changes to
`outputs/ie/`).

**SHA/byte-identity convention (unchanged from Stage 16.1):** where a change
is claimed to be additive-only (e.g. the §17.2 client-field columns, or a
prose/documentation commit that touches no data or estimation code), verify
with `sha256sum outputs/ie/*.md outputs/ie/*.csv` before and after — matching
hashes are the positive control that nothing downstream moved; any commit
that is *supposed* to change the grid (§17.1–§17.4) is instead checked against
the cell-by-cell diff in `three_spec_change_log.md`, not byte-identity.

### 17.5 — Full suite

```sh
source .venv/bin/activate
python -m pytest tests/ -q
```

Suite: 396/396 at this stage (`python -m pytest tests/ -q`; up from Stage 16's
153/153 — the batch's data-layer, inference-guard, verdict-taxonomy, and
rung-coverage tasks each added tests; verified 2026-07-07, ~244s).
**Now 449/449** after Stage 18 (verified 2026-08-02, ~302s).

## Stage 18 — External-review remediation batch (2026-08-02)

Response to the Fable-5 adversarial peer review of the draft
(`private_notes/thesis_adversarial_review_Fable5_20260802.md`; triage record
`private_notes/peer_review_fable5_triage_2026-08-02.md`; branch
`thesis/review2-fixes`; PROCESS_LOG entry 63). Adds one new estimation module
and two new rungs; **changes no existing number** except by adding the R18
intervals that had never been computed. Everything below is deterministic and
offline once the panels exist.

### 18.1 — Panel layer: `dv2_ex65`

R24's outcome is fine value net of the seven decisions that passed through
Article 65 dispute resolution (€2,570,500,000 of €4,034,950,000). The committed
constant `ART65_CORRECTED` in `scripts/bigtech_dv.py` is re-derived against the
census at every load and fail-loud on drift; the column rides through both
assemblers.

```sh
python scripts/assemble_bigtech_panel.py     # -> bigtech_panel.csv  (104 x 39; dv2_ex65 added
                                              #    immediately after dv2_fine_amount)
python scripts/assemble_ie_control_panel.py  # unchanged; re-run for freshness
python scripts/build_combined_panel.py       # -> combined_panel.csv (136 x 42)
```

Control rows carry `dv2_ex65 == dv2_fine_amount` by backfill (the Article-65
corpus has no control rows — every control decision is domestic), mirroring the
existing `dv1_all_enf_count` backfill. Every pre-existing column in both panels
is value- and order-identical to the pre-stage snapshot; only the one column is
added.

### 18.2 — Estimation layer: rungs R23 and R24, plus the R18 intervals

```sh
python scripts/run_three_spec_analysis.py    # seed 20260704; deterministic; ~97s
                                              # prints "primary grid: 72 rows;
                                              # robustness ladder: 120 rows;
                                              # H2 companion: 38 rows"
```

- **`three_spec_results.csv` 188 -> 192 rows.** The four appended rows are
  `r23.dv1.iv2.pooled.A_lsa9`, `r23.dv2.iv2.pooled.A_lsa9`,
  `r24.dv2_ex65.iv2.pooled.A`, `r24.dv2_ex65.iv2.fe.A`. The first 188 rows keep
  their order and their values; the **only** other change anywhere in the grid
  is `ci80_lo`/`ci80_hi` on the two `r18.*` rows, which were blank before
  because the hand-built R18 code path never requested a CI (it bypasses
  `_run_cell`, where `want_ci` lives). Both intervals invert on the real panel,
  so no non-invertibility stamp was needed.
- **Ladder range R1-R22 -> R1-R24; robustness legend family size 114 -> 118
  estimated cells.** `three_spec_robustness.md` gains one `## dv2_ex65 x iv2`
  section and the two R23/R24 legend bullets. Cosmetic side effect on that file
  only: 114 pre-existing rows render `ci80_lo`/`ci80_hi` as `nan` instead of
  blank, because those columns were all-`None` (object dtype) until R23/R24 made
  them float. The CSV is authoritative and its blanks are intact.
- R23 omits `ctl5` by necessity — on a sample defined by `ctl5 == 1` it is a
  column of ones and the fit is singular — through an explicit `omit_ctl5`
  kwarg that raises if requested on the firm-FE spec.

### 18.3 — Romano–Wolf step-down multiplicity correction

Closes protocol deviation (iii), which had shipped as "promised, never run".

```sh
python scripts/ie_rw_multiplicity.py         # ~4s; deterministic; idempotent
                                              # (two consecutive runs are byte-identical)
```

Run it **after** the driver: it reads the committed `three_spec_results.csv` and
rebuilds each family cell's design from `combined_panel.csv`. Outputs
`outputs/ie/three_spec_multiplicity.md` and `.csv`.

The module reuses `ie_three_spec`'s `build_design`, `fit_model`,
`_restricted_scores`, `_t_stats`, `draw_weights`, `SEED` and `REPS_P`, and
imports `CONFIRMATORY_RUN_ID` from the driver, so no numerical path is
reimplemented. One shared `(9999, 13)` Webb draw matrix is keyed **by firm
label**, not by column position, because family cells retain 13 or 11 clusters
depending on IV coverage. Family: the 35 `primary.*` rows whose inference is the
score wild-cluster bootstrap; the other 25 are itemised by run_id in the output
preamble (24 PA-GEE analytic-p cells with `reps = 0`, 1 not-estimable), never
silently dropped.

Expected headline (as committed): family **N = 35**, minimum adjusted p
**0.5653**, the grid's smallest unadjusted p **0.0361 -> 0.8164**, the
confirmatory cell 0.5103 -> **0.9992**, 0 invalid draws. Nothing survives.

**One guard to know about before re-running at a different seed.** The module
checks its shared-draw p-values against the grid's own p-values with a 0.02
tolerance; the committed run's worst disagreement is 0.0171, which is genuine
Monte-Carlo noise rather than misalignment (diagnosed by a seed sweep, recipe
recorded in the constant's comment). A re-run at a different seed could trip
this guard with nothing actually wrong. Diagnose before widening it.

### 18.4 — Full suite

```sh
source .venv/bin/activate
python -m pytest tests/ -q                   # 449/449, ~302s (verified 2026-08-02)
```

Up from Stage 17's 396. The branch inherited 399 (entries 57–62 added the
word-count guard and the census-amendment pins) and added 50: **+18** for the
Romano–Wolf module, **+30** across the R18/R23/R24 data, panel and estimation
layers, **+2** in the R24 fix round guarding the corrected construct wording.
Five pre-existing shape and legend pins were re-pinned rather than added
(panel shapes 41 -> 42 columns; ladder range R1-R22 -> R1-R24).

**Convention for this number going forward:** the current count lives here, in
the newest stage. Earlier stages record what was true when they ran and are not
retro-edited; neither are `PROCESS_LOG.md` entries. A future change that alters
the count updates this line and states the new figure in its own PROCESS_LOG
entry.

### 18.5 — Document-side artifacts (no code)

`draft/thesis.md` text corrections, the reference apparatus (list now 46 entries
plus a tracked "Candidates — OPEN" block in `draft/references.md`), and the
style pass are prose commits with no pipeline effect. Two document-side checks
belong to the close-out:

```sh
python scripts/thesis_wordcount.py           # body 10,768 / abstract 310;
                                              # EXITS 1 by design — the overage is an
                                              # accepted author decision (entry 65),
                                              # not a defect
python scripts/validate_thesis_registry.py   # 161 rows / 175 fragments;
                                              # 0 hard mismatches, 4 soft drift
```

**The registry fragment check now has a committed script** (`validate_thesis_registry.py`,
added 2026-08-03, entry 65; tests in `tests/test_validate_thesis_registry.py`).
Every quoted fragment in `draft/thesis_numbers.md` must appear in
`draft/thesis.md`, with no minimum length. Normalization folds quote glyphs,
dashes, markdown emphasis, escaped punctuation (`GNI\*`) and whitespace, and
honours the registry's `…` elision by requiring each segment to appear **in
order**. It exits 1 on a hard mismatch.

**Case is deliberately not folded for the pass/fail decision.** A fragment that
matches only case-insensitively, or only after stripping terminal punctuation,
is reported separately as *soft drift*: the claim is still in the document but
quoted at a different sentence boundary. Four rows (29, 68, 82, 89) have carried
soft drift since before the script existed, and `test_validate_thesis_registry.py`
pins that baseline so new drift is visible.

**This supersedes the pre-2026-08-03 description of the check**, which folded
case and applied a 12-character minimum. Earlier "0 mismatches" states were
therefore measured under a looser rule than the one now enforced.
