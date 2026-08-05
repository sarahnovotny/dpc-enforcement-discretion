# Data Collection Plan

> **SUPERSEDED — pre-pivot EU-27 document. Kept as a record, not as a description of the shipped work.**
>
> Written before the 2026-05-03 pivot (PROCESS_LOG entry 27), when the unit of analysis
> was the country-year and the project carried the title below. The dissertation is now a
> firm-year panel of Big Tech's Irish footprint against DPC enforcement. Three things in
> here will mislead a current reader:
>
> - **The paths are pre-restructure.** `data/wgi/`, `data/lobbying/`, `data/manual/`, `data/processed/` all moved under `data/eu/` at the pivot.
> - **The status block is stamped 2026-04-07** and its "Outstanding" section lists EU-27-era items (DESI, data-centre locations, OpenCorporates, revolving door), none of which the final design uses.
> - **The title and research question are the superseded ones.**
>
> For the current pipeline use [`../REPRODUCE.md`](../REPRODUCE.md). For variable
> definitions as shipped, see Appendix A of `draft/thesis.md`. For open items, see
> REPRODUCE's "Known limitations of the reproduction path".

**Project**: Does Market Power Suppress Regulation? Big Tech Lobbying and the Enforcement Gap in EU Digital Sovereignty
**Author**: Sarah Novotny (25377750)
**Date**: April 2026

---

## Panel Structure

- **Unit of analysis**: Country-year (EU-27 x 2018–2025)
- **Observations**: ~216 (27 countries x 8 years)
- **Company scope**: 13 non-EU companies anchored on EC regulatory designations

### DMA Gatekeepers (7)

| Company | HQ | Designated Services |
|---|---|---|
| Alphabet (Google) | US | Search, Maps, Play, Shopping, YouTube, Android, Chrome, Ads |
| Amazon | US | Marketplace, Ads |
| Apple | US | App Store, iOS, iPadOS, Safari |
| ByteDance | China | TikTok |
| Meta | US | Facebook, Instagram, WhatsApp, Messenger, Ads |
| Microsoft | US | Windows, LinkedIn |
| Booking Holdings | US | Booking.com |

### DSA-only VLOPs (6)

| Company | HQ | Platform |
|---|---|---|
| X Corp | US | X/Twitter |
| Snap Inc. | US | Snapchat |
| Pinterest Inc. | US | Pinterest |
| Alibaba | China | AliExpress |
| PDD Holdings | China | Temu |
| Roadget (Shein) | Singapore | Shein |

### Excluded

- EU-headquartered: Zalando (Germany)
- Non-commercial: Wikimedia Foundation
- Adult content platforms: Pornhub, XVideos, XNXX, Stripchat

---

## Phase 1: Dependent Variable — Enforcement Intensity

### 1a. GDPR Fines (granular)

- **Source**: CMS GDPR Enforcement Tracker (enforcementtracker.com)
- **Method**: Scrape via Playwright (JS-rendered table) or intercept JSON endpoint
- **Fields**: Country, DPA, date, fine amount (EUR), GDPR articles violated, entity fined, sector
- **Script**: `scripts/collect_eu_enforcement_tracker.py`

### 1b. DPA Decisions (supplement)

- **Source**: GDPRhub.eu (noyb)
- **Method**: Scrape MediaWiki structure
- **Fields**: Country, date, outcome, legal basis
- **Purpose**: Decision counts beyond just fines
- **Script**: `scripts/collect_gdprhub.py`

### 1c. DPA Budgets and Staffing

- **Source**: FRA Fundamental Rights Reports (primary), EDPB Annual Reports (supplement)
- **Method**: PDF extraction with `pdfplumber` / `tabula-py`, plus any Excel files from FRA
- **Fields**: Budget (EUR), staff FTE, by country-year
- **Script**: `scripts/collect_eu_dpa_resources.py`

### 1d. DPA Activity Metrics

- **Source**: EDPB Annual Reports
- **Method**: PDF extraction
- **Fields**: Complaints received, investigations opened, cross-border cases
- **Script**: `scripts/collect_edpb_reports.py`

### Constructed DV Measures

| Measure | Construction |
|---|---|
| Total fines (EUR) per country-year | Sum from Enforcement Tracker |
| Fine count per country-year | Count from Enforcement Tracker |
| Mean processing time | From Enforcement Tracker if available |
| DPA budget per capita | FRA budget / Eurostat population |
| DPA staff per capita | FRA staff / Eurostat population |

---

## Phase 2: Independent Variable — Big Tech Structural Footprint

### 2a. Corporate Presence (categorical + count)

**Subsidiary locations:**

- **Source**: SEC Exhibit 21 (10-K filings) for US companies; OpenCorporates API for all
- **Method**: Download from EDGAR and parse; OpenCorporates free API
- **Fields**: Company, subsidiary name, country/jurisdiction
- **Script**: `scripts/collect_sec_exhibit21.py`, `scripts/collect_opencorporates.py`

**EU/EMEA HQ designations:**

- **Source**: Company websites (manual coding)
- **Method**: Desk research
- **Output**: `data/manual/hq_locations.csv`

**Data centre locations:**

- **Source**: Cloud provider region pages (AWS, GCP, Azure) + Cloudscene
- **Method**: Scrape/manual collection
- **Fields**: Company, country, facility count
- **Script**: `scripts/collect_datacentres.py`

**Constructed IV measures (per country-year):**

| Measure | Construction |
|---|---|
| Presence category | HQ state / subsidiary present / no presence (per company, then aggregated) |
| Subsidiary count | Number of Big Tech subsidiaries in country |
| Data centre count | Number of Big Tech data centre facilities in country |
| HQ binary | Hosts EU/EMEA HQ of any designated company (0/1) |
| Footprint index | Composite of above measures |

### 2b. Lobbying Expenditure

- **Source**: LobbyFacts.eu (primary, historical 2012–present), EU Transparency Register via Open Data Portal (current snapshot), IntegrityWatch.eu (Commissioner meetings)
- **Method**: CSV/JSON download from LobbyFacts; XML bulk download from Transparency Register; CSV + JSON API from IntegrityWatch
- **Fields**: Company, year, declared spend (EUR), FTEs, EP pass holders, DG meetings
- **Scripts**: `scripts/collect_lobbyfacts.py`, `scripts/collect_transparency_register.py`, `scripts/collect_integritywatch.py`

**Constructed IV measures:**

| Measure | Construction |
|---|---|
| Company lobbying spend per year | From LobbyFacts |
| Total Big Tech lobbying spend per year | Sum across 13 companies |
| Commission meeting frequency | From IntegrityWatch, per company-year |

**Limitation**: Lobbying data is EU-level, not country-level. The model links country-level presence to country-level enforcement, with EU-level lobbying as contextual measure.

### 2c. Revolving Door (exploratory)

- **Source**: IntegrityWatch revolving door DB; national registers (lobbying.ie, HATVP)
- **Method**: Scrape JSON endpoints; CSV/API from national sources
- **Status**: Lowest priority. Treat as descriptive/qualitative unless data is richer than expected.
- **Script**: `scripts/collect_revolving_door.py`

---

## Phase 3: Controls

| Variable | Source | Method | Coverage |
|---|---|---|---|
| GDP per capita (PPS) | Eurostat `nama_10_pc` | Direct CSV download | EU-27, annual |
| Government effectiveness | World Bank WGI | Direct CSV download | EU-27, annual |
| Legal tradition | La Porta et al. classification | Manual coding | Time-invariant |
| EU membership duration | Accession dates | Manual coding | Time-invariant |
| DESI composite score | EC Digital Decade dashboard | Direct download | EU-27, annual |
| Population | Eurostat `demo_pjan` | Direct CSV download | EU-27, annual |
| DPA budget/GDP ratio | Constructed | Phase 1c budget / Eurostat GDP | EU-27, annual |

**Scripts**: `scripts/collect_eurostat.py`, `scripts/collect_wgi.py`
**Manual files**: `data/manual/legal_tradition.csv`, `data/manual/eu_membership.csv`

---

## Phase 4: Panel Assembly

- **Script**: `scripts/assemble_eu_panel.py`
- **Output**: `data/processed/EU27_panel.csv`
- **Process**: Merge all datasets on country-year keys, validate coverage, flag missing values

---

## Collection Order

| Priority | Task | Est. effort | Script(s) |
|---|---|---|---|
| 1 | Controls (Eurostat, WGI, DESI, manual coding) | 1 day | `collect_eurostat.py`, `collect_wgi.py` |
| 2 | Lobbying (LobbyFacts, Transparency Register, IntegrityWatch) | 2–3 days | `collect_lobbyfacts.py`, `collect_transparency_register.py`, `collect_integritywatch.py` |
| 3 | GDPR enforcement (Enforcement Tracker, GDPRhub) | 2–3 days | `collect_enforcement_tracker.py`, `collect_gdprhub.py` |
| 4 | DPA resources (FRA, EDPB PDFs) | 2–3 days | `collect_dpa_resources.py`, `collect_edpb_reports.py` |
| 5 | Corporate presence (SEC EDGAR, OpenCorporates, data centres) | 3–4 days | `collect_sec_exhibit21.py`, `collect_opencorporates.py`, `collect_datacentres.py` |
| 6 | Revolving door (exploratory) | 1–2 days | `collect_revolving_door.py` |
| 7 | Panel assembly & validation | 2–3 days | `assemble_panel.py` |

---

## Collection Status (updated 2026-04-07)

### Collected — ready to use

| Dataset | File | Rows | Notes |
|---|---|---|---|
| **GDPR fines (DV)** | `data/enforcement/enforcement_tracker_eu27.csv` | 2,923 | Full enforcement decisions, 26 EU countries, 2018–2026. Sourced from hidden JSON endpoint (`data4sfk3j4hwe324kjhfdwe.json`) — no Playwright needed. Fields: country, DPA, date, fine amount, entity fined, sector, articles violated, violation type, summary. Total fine value: €5.6B. Ireland leads by value (€4.0B — largely Meta/WhatsApp). Spain leads by count (1,055). Full dataset (including non-EU): `data/enforcement/enforcement_tracker.csv` (3,074 rows). |
| **Big Tech lobbying summary** | `data/lobbying/bigtech_lobbying_summary.csv` | 13 | All 13 designated companies with current lobbying costs (ranges), FTE lobbyists, EP accreditations, and Commissioner meeting counts across three Commissions (Juncker, von der Leyen I & II). Source: IntegrityWatch organizations dataset. |
| **Commissioner meetings** | `data/lobbying/bigtech_commissioner_meetings.csv` | 1,452 | Individual meeting records for all 13 companies with EC Commissioners/cabinet members. Fields: date, host, organization, subject, location, portfolio. Covers 2014–2026 (Juncker + von der Leyen I + II). Full dataset: `data/lobbying/integritywatch_meetings_all.csv` (78,029 meetings all orgs). |
| **IntegrityWatch organizations** | `data/lobbying/integritywatch_organizations.csv` | 16,979 | Full Transparency Register mirror with lobbying costs, meetings, FTE, EP accreditations per registrant. Source: IntegrityWatch auto-updated data files. |
| GDP per capita (PPS) | `data/eurostat/gdp_per_capita_pps.csv` | 216 | Full EU-27 x 2018–2025. Eurostat JSON API, unit `CP_PPS_EU27_2020_HAB`. |
| Population | `data/eurostat/population.csv` | 216 | Full EU-27 x 2018–2025. |
| Government effectiveness | `data/wgi/gov_effectiveness.csv` | 189 | EU-27 x 2018–2024. World Bank WGI 2025-revision vintage (retrieved 2026-04-19). 2025 pending (27 rows, 12.5%). |
| Legal tradition | `data/manual/legal_tradition.csv` | 27 | La Porta et al. classification. Time-invariant. |
| EU membership | `data/manual/eu_membership.csv` | 27 | Accession years + duration. Time-invariant. |
| HQ locations | `data/manual/hq_locations.csv` | 13 | All 13 companies. Some DSA-only entries need verification (marked). |

### Collected — partial, needs supplementation

| Dataset | File | Rows | Gap |
|---|---|---|---|
| EU subsidiaries (SEC) | `data/corporate_presence/sec_exhibit21_eu_subsidiaries.csv` | 18 | 7 of 9 US-listed companies returned results across 5 countries (IE: 10, NL: 3, DE: 2, FR: 2, ES: 1). **Alphabet** lists only US holding subs (Google LLC consolidates). **Amazon** Exhibit 21 HTML is malformed (table contains only "%"). **Pinterest** CIK fixed to `0001506293` but Exhibit 21 document not locatable in their filing. **Snap** found (2 subs: IE, FR). Non-US companies (ByteDance, Alibaba, PDD, Shein) don't file with SEC. Raw Exhibit 21 files saved in `data/corporate_presence/exhibit21_raw/`. Supplement with OpenCorporates or Orbis. |
| LobbyFacts entities | `data/lobbying/lobbyfacts_entities.csv` | 5 | Big 5 only (Alphabet, Amazon, Apple, Meta, Microsoft). LobbyFacts API (`data.lobbyfacts.eu`) DNS is dead. Website search confirmed: the 8 smaller companies (ByteDance, Booking, X Corp, Snap, Pinterest, Alibaba, PDD, Shein) are genuinely not in LobbyFacts. **Superseded by IntegrityWatch** which covers all 13 companies. |
| LobbyFacts datacards | `data/lobbying/lobbyfacts_datacards.csv` | 5 | FTE counts captured but spending amounts not rendered (JS-only). **Superseded by IntegrityWatch** `bigtech_lobbying_summary.csv` which has cost ranges for all 13 companies. |

### Not yet collected — scripts written, untested

| Dataset | Script | Notes |
|---|---|---|
| FRA DPA budgets/staffing | `scripts/collect_eu_dpa_resources.py` | Downloads FRA + EDPB annual report PDFs and extracts tables via `pdfplumber`. PDF URLs may have changed. Table formats vary across years — expect manual cleanup. |
| DESI composite scores | Not yet scripted | Direct download from EC Digital Decade dashboard. Low effort. |
| GDPRhub decisions | Not yet scripted | MediaWiki scrape. Lower priority supplement to Enforcement Tracker — may not be needed given 2,923 decisions already collected. |
| OpenCorporates subsidiaries | Not yet scripted | Free API. Needed to fill gaps from SEC Exhibit 21 (Alphabet, Amazon, Pinterest, and all non-US companies). |
| Data centre locations | Not yet scripted | Cloud provider region pages (AWS, GCP, Azure) are static and scrapeable. Cloudscene may need account. |
| Revolving door | Not yet scripted | Lowest priority. Exploratory/qualitative. |

### Not yet collected — needs manual action

| Dataset | Action needed |
|---|---|
| Orbis corporate data | Request document at `data/orbis_data_request.md`. Submit to university library/data services. Would provide comprehensive subsidiary mapping, employee counts, and financials for all 13 companies across EU-27 — filling all gaps in SEC Exhibit 21 data. |
| ~~LobbyFacts historical time-series~~ | **Resolved 2026-04-19** — `scripts/collect_eu_lobbyfacts_history.py` scrapes the `<div id="graph_info">` JSON blob from each registrant's LobbyFacts datacard, yielding 124 firm-year declarations back to 2010/2011 for all 13 firms (X Corp absent per entry 11). See PROCESS_LOG entry 21. |

---

## Revised collection priorities (updated 2026-04-07)

| Priority | Task | Status | Next step |
|---|---|---|---|
| ~~1~~ | ~~Install Playwright~~ | **Done** | Playwright 1.58.0 + Chromium installed in venv |
| ~~2~~ | ~~GDPR Enforcement Tracker~~ | **Done** | 2,923 EU-27 decisions collected via JSON endpoint |
| ~~3~~ | ~~Lobbying data for all 13 companies~~ | **Done** | IntegrityWatch provided costs + meetings for all 13. EU Transparency Register site is non-functional for programmatic access. LobbyFacts only has big 5. |
| ~~4~~ | ~~IntegrityWatch meetings~~ | **Done** | 1,452 Big Tech meetings + 78,029 total meetings across 3 Commissions |
| **5** | OpenCorporates subsidiaries | Script not written | Fill gaps from SEC Exhibit 21 for the full corporate presence variable |
| **6** | FRA/EDPB PDFs | Script written, untested | Run `collect_dpa_resources.py`, expect manual cleanup |
| **7** | DESI scores | Not scripted | Quick download from EC |
| **8** | Data centre locations | Not scripted | Static pages, straightforward |
| **9** | Submit Orbis request | Manual | Take `data/orbis_data_request.md` to library |
| **10** | Panel assembly | Script written | Run `assemble_panel.py` — can do a first pass now with available data |

---

## Technical notes

### Data access methods discovered

| Source | Expected method | Actual method |
|---|---|---|
| CMS Enforcement Tracker | Playwright scrape of JS table | Direct JSON endpoint: `enforcementtracker.com/data4sfk3j4hwe324kjhfdwe.json` (4.2MB, 3,074 records) |
| IntegrityWatch | Playwright scrape of Vue.js app | Direct data files behind JS frontend: `integritywatch.eu/autoupdate_data_eu/lobbyists_ecmeetings/latest/*.json` and `*.csv`. Discovered via Playwright network interception. |
| LobbyFacts | API at `data.lobbyfacts.eu` | API is dead (DNS failure). Website works for browsing but has no programmatic access. Only covers big 5 companies. |
| EU Transparency Register | Bulk XML download from Open Data Portal | Old site (`ec.europa.eu/transparencyregister`) is fully dead. New site (`transparency-register.europa.eu`) is JS-rendered with no working search for programmatic use. Both old and new sites failed to return search results even with Playwright. |
| Eurostat | Direct CSV download | JSON API works but requires per-country iteration (no batch geo parameter). Unit code changed from `CP_PPS_HAB` to `CP_PPS_EU27_2020_HAB`. |
| SEC EDGAR | Parse Exhibit 21 text files | HTML tables with varied structures. Required BeautifulSoup HTML parsing, not plain text. Filing index at `www.sec.gov` (not `data.sec.gov`). Filename patterns vary wildly (e.g., `snap-20251231xexx211.htm`). |

### Key findings from data collection

1. **IntegrityWatch is the single best lobbying data source** — covers all 13 companies, has meeting-level granularity, and provides Transparency Register cost ranges. Supersedes both LobbyFacts and direct Transparency Register access for this project.
2. **8 of 13 companies are absent from LobbyFacts** — ByteDance, Booking, X Corp, Snap, Pinterest, Alibaba, PDD, Shein. These smaller/newer designated companies either register under different entity names, lobby exclusively through consultancies, or have limited EU lobbying presence.
3. **X Corp/Twitter has withdrawn from the Transparency Register** — not found in the IntegrityWatch organizations table, though 27 historical Commissioner meetings exist under "Twitter International Unlimited Company". This post-Musk withdrawal is itself analytically relevant.
4. **SEC Exhibit 21 is unreliable for EU subsidiary mapping** — Alphabet and Amazon list essentially no foreign subsidiaries due to corporate consolidation. The 18 subsidiaries found (dominated by Ireland) represent only the largest legal entities. Orbis or OpenCorporates is essential for comprehensive coverage.
5. **Ireland dominates** — 10 of 18 SEC-identified subsidiaries, €4.0B of €5.6B in GDPR fines, and EU/EMEA HQ for 8+ of 13 companies. This concentration is both a data feature and a core analytical finding.

---

## Known Risks

1. **Lobbying data is EU-level, not country-level** — design limitation to discuss in methodology. The model links country-level presence to country-level enforcement, with EU-level lobbying spend as a contextual/aggregate measure.
2. **Lobbying costs are self-declared ranges** — expenditure reported in broad bands (e.g., "€5,500,000 – €5,999,999"). Systematic underreporting documented in literature (Chari et al., Greenwood & Dreger). IntegrityWatch reproduces these ranges from the Transparency Register.
3. ~~**No historical lobbying time-series**~~ — **Resolved 2026-04-19** (PROCESS_LOG entry 21): LobbyFacts datacards embed annual cost values in a hidden `graph_info` JSON blob, now scraped by `scripts/collect_eu_lobbyfacts_history.py`. 124 firm-year rows 2010–2025. Midpoint approximated from band lower-bound via TR band-width lookup.
4. **FRA/EDPB PDFs** have inconsistent formatting across years — budget extra time for extraction and manual cleanup of DPA budget/staffing data.
5. **DSA/DMA enforcement data** is very new (2024 onward) — GDPR enforcement is the only usable time series for the panel.
6. **SEC Exhibit 21 is sparse** — Alphabet and Amazon list almost no foreign subsidiaries. Orbis or OpenCorporates needed for comprehensive EU-27 corporate presence data.
7. **WGI government effectiveness** — 2025 values pending (12.5% of panel rows). WGI 2025 methodology revision (published 2026-03-18) closed the 2024 gap and retroactively revised 2018–2023 estimates; treatment decision for 2025 rows documented in PROCESS_LOG entry 18 and slide 13.
8. **EU Transparency Register is effectively non-functional** for programmatic access — both old and new sites failed. All lobbying data flows through IntegrityWatch instead.
