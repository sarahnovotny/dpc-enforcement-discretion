# Data Sources

Provenance, licensing, and retrieval for every data source used in this dissertation. The canonical pipeline and re-run instructions are in [`REPRODUCE.md`](REPRODUCE.md); this file is the provenance-focused view (access constraints, license, citation, known issues).

For how each variable is used in the final panel, see [`REPRODUCE.md`](REPRODUCE.md) and Appendix A of `draft/thesis.md`. (`data/data_collection_plan.md` is the original EU-27 plan, pre-pivot and superseded; it survives as a record, not as a description of the shipped panel.) For the reasoning behind source substitutions (e.g., IntegrityWatch over LobbyFacts), see the decision records in [`PROCESS_LOG.md`](PROCESS_LOG.md).

---

## Summary

| Role | Source | Organization | Access | License |
|---|---|---|---|---|
| DV — GDPR enforcement | CMS Enforcement Tracker | CMS Law | Public web, JSON endpoint | Curated public dataset, no explicit license |
| IV — lobbying & meetings | IntegrityWatch.eu | Transparency International EU | Public JSON/CSV files | Open data (mirrors EU Transparency Register) |
| IV — corporate presence | Orbis | Bureau van Dijk (Moody's) | University subscription | Commercial, per-institution licence |
| IV — corporate presence (supplement) | SEC EDGAR Exhibit 21 | US Securities and Exchange Commission | Public filings | Public domain (US government) |
| Control — GDP per capita | Eurostat `nama_10_pc` | European Commission | Public API | CC BY 4.0 |
| Control — population | Eurostat `demo_pjan` | European Commission | Public API | CC BY 4.0 |
| Control — governance | World Bank WGI | World Bank | Public API | CC BY 4.0 |
| Control — legal tradition | La Porta et al. classification | Author-coded from literature | Manual file | Scholarly reference |
| Control — EU accession | EUR-Lex / author-coded | Manual file | Public | Public |

---

## Dependent variable

### GDPR Enforcement Tracker (CMS Law)

- **What:** Curated dataset of GDPR enforcement decisions by national Data Protection Authorities across the EEA. Fields include country, DPA, date, fine amount, GDPR articles violated, controller/processor fined, sector, decision summary.
- **URL:** `https://www.enforcementtracker.com/`
- **Retrieval (historical, to 2026-08-03):** Direct HTTP GET from an internal JSON endpoint (`enforcementtracker.com/data4sfk3j4hwe324kjhfdwe.json`) discovered via browser network inspection. **That endpoint now returns 404 on both the apex and www hosts and is no longer how the tracker is collected** — see the next line. Script throughout: `scripts/collect_eu_enforcement_tracker.py`. No API key required, then or now.
- **Coverage:** 25 May 2018 (GDPR applicability) to present. **Snapshot of record: 2026-04-19** — the committed `data/eu/enforcement/enforcement_tracker.csv` holds 3,082 decisions, of which 2,972 are EU-27 and 2,900 are fines falling in the 2018–2025 panel window. *(The first pull, 2026-04-07, returned 3,074 / 2,923 and is superseded; the 2026-04-19 re-pull is the one every downstream artifact was built from — see `REPRODUCE.md` §14.6 and the §Data-currency table.)*
- **Retrieval method changed 2026-08-03.** The site stopped serving its table over XHR and now inlines the full dataset as a JSON array in a `<script>` block on the homepage; the previously documented obfuscated endpoint (`data4sfk3j4hwe324kjhfdwe.json`) returns 404. `scripts/collect_eu_enforcement_tracker.py` reads the inlined array over plain HTTP. The `summary` field is not inlined and is carried forward from the committed snapshot by ETid, with per-case fetches only for rows new since the snapshot. See REPRODUCE.md Part 1.1.
- **License / terms:** **CC BY-NC-SA 4.0.** The database is expressly licensed Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (`enforcementtracker.com/license`), attribution "enforcementtracker.com, provided by CMS"; ShareAlike propagates to derived files, including the assembled panels' enforcement columns. *(Supersedes the earlier "no explicit license / academic fair dealing" line — terms verified against the live licence page 2026-08-02; see the licensing summary below and `docs/data_licence_audit_2026-08-02.md`.)*
- **Citation:** CMS Law. *GDPR Enforcement Tracker*. https://www.enforcementtracker.com/. Snapshot of 19 April 2026.
- **Known limitations:**
    - Curated: CMS adds entries manually; smaller DPA decisions may be missing or delayed.
    - JSON endpoint slug is obfuscated and may rotate. If it changes, open DevTools → Network to find the new URL; script has a Playwright DOM-scraping fallback.
    - Fine amounts are strings (e.g., `4,800`) and require parsing; some decisions have no disclosed amount (recorded as `Unknown`).
- **Decision context:** See `PROCESS_LOG.md` entry 9.

---

## Independent variables

### IntegrityWatch.eu (Transparency International EU)

- **What:** Mirror of the EU Transparency Register plus Commissioner meeting log. Two datasets used:
    - `integritywatch_organizations.csv` — 16,979 registered lobby entities with costs (ranges), FTE, EP accreditations, meeting counts.
    - `ecmeetings_*.json` — 78,029 individual Commissioner/cabinet meetings across three Commission periods (Juncker 2014–2019, von der Leyen I 2019–2024, von der Leyen II 2024–2029).
- **URL:** `https://www.integritywatch.eu/` (frontend). Bulk data files:
    - `https://integritywatch.eu/autoupdate_data_eu/lobbyists_ecmeetings/latest/organizations_new.csv`
    - `https://integritywatch.eu/autoupdate_data_eu/lobbyists_ecmeetings/latest/ecmeetings_vonderleyen2.json`
    - `https://integritywatch.eu/autoupdate_data_eu/lobbyists_ecmeetings/latest/ecmeetings_vonderleyen1.json`
    - `https://integritywatch.eu/autoupdate_data_eu/lobbyists_ecmeetings/latest/ecmeetings_juncker.json`
- **Retrieval:** Direct HTTP GET from the auto-updated JSON/CSV file paths (discovered via Playwright network interception of the Vue.js frontend). Script: `scripts/collect_lobbyfacts.py` (misnamed; kept for git history — primarily pulls IntegrityWatch).
- **Coverage:** 2014–present, updated daily/weekly.
- **License / terms:** IntegrityWatch is a public-interest project (Transparency International EU). Underlying data mirrors the EU Transparency Register, which is public self-declared information. Contact for questions: rkergueno@transparency.org.
- **Citation:** Transparency International EU. *IntegrityWatch EU: Commissioners' meetings and lobby register*. https://www.integritywatch.eu/. Accessed 2026-04-07.
- **Known limitations:**
    - Costs are reported as ranges (e.g., `€5,500,000 – €5,999,999`), not exact values.
    - Register data is self-declared by lobbyists; systematic underreporting documented in literature (Chari et al., Greenwood & Dreger).
    - X Corp / Twitter has withdrawn from the Transparency Register post-Musk acquisition. Historical meetings (27) still appear under "Twitter International Unlimited Company"; current costs are missing.
    - The `_all.csv` file (41 MB) is gitignored; regenerate from the script.
- **Decision context:** See `PROCESS_LOG.md` entry 7. Both LobbyFacts and direct Transparency Register access failed; IntegrityWatch is the working path.

### LobbyFacts.eu — historical annual cost series (Corporate Europe Observatory + LobbyControl)

- **What:** Annual lobbying-cost declarations per registrant, back to 2010/2011 for mature firms. LobbyFacts archives every EU Transparency Register declaration and exposes the year-indexed cost series as a hidden JSON blob (`<div id="graph_info">`) on each firm's datacard. Value = lower bound of the TR band for that fiscal year.
- **URL pattern:** `https://www.lobbyfacts.eu/datacard/<any-slug>?rid=<transparency_register_id>` (slug is cosmetic; `rid` dispatches). robots.txt: `Crawl-delay: 2`; `/datacard/` not disallowed.
- **Retrieval:** `scripts/collect_eu_lobbyfacts_history.py` — fetches each firm's datacard via `urllib`, extracts the `graph_info` JSON with a regex, parses year→EUR map, writes `data/eu/lobbying/lobbyfacts_history.csv` (124 firm-year rows). Raw HTML saved to `data/eu/lobbying/_raw_history/lobbyfacts_<id>.html` per firm for provenance.
- **Coverage:** 124 firm-year rows 2010–2025, all 13 firms (X Corp absent per PROCESS_LOG entry 11 — withdrawn post-2022). Per-firm years: Alphabet 15 (2011–2025); Microsoft 15; Apple 14; Meta 14; Amazon 13; Booking 11; LinkedIn 10; Snap 8; ByteDance 7; Alibaba 7; Pinterest 5; Shein 4; PDD 1.
- **Retrieval date / vintage:** 2026-04-19.
- **License / terms:** LobbyFacts is a public-interest project of **Corporate Europe Observatory and LobbyControl**. No licence is stated on the site (entry 62's licence audit). Underlying data mirrors the EU Transparency Register (public self-declared). robots.txt-compliant scraping with 2.0s delay.
- **Citation:** LobbyFacts. *LobbyFacts — EU lobbying transparency*, a project of Corporate Europe Observatory and LobbyControl. https://www.lobbyfacts.eu/. Accessed 2026-04-19.
- **Attribution corrected 2026-08-03 (PROCESS_LOG entry 67.7).** This block previously named **Transparency International EU** as the operator, in the section heading, the licence line and the citation. That is wrong, and it was found while writing the thesis reference entry for LobbyFacts, when the queue's attribution and this file's disagreed and neither was taken on trust. The site states its own operators twice: the homepage reads "LobbyFacts is a joint project of Corporate Europe Observatory and LobbyControl", and the About page (`https://www.lobbyfacts.eu/about`, HTTP 200, fetched 2026-08-03) reads "LobbyFacts is a project of Corporate Europe Observatory and LobbyControl". Transparency International EU appears nowhere. **The IntegrityWatch.eu block above is a different source and its Transparency International EU attribution is unaffected by this correction.**
- **Known limitations:**
    - `graph_info` value is the *lower bound* of the declared TR band, not the midpoint. Midpoint is approximated via TR band-width lookup in `scripts/assemble_eu_panel.py::_midpoint_from_lower()` (~5% accuracy in 5–10M range where pre-2024 1M-wide and post-2024 500k-wide bands coexist).
    - Second-hand feed: LobbyFacts mirrors TR declarations; direct-TR cross-validation planned via `scripts/collect_eu_transparency_register_history.py` (stub exists; requires `playwright install chromium`; deferred post-seminar).
    - 2025 values incomplete (7/13 firms reporting as of retrieval) — late-year declarations not yet filed.
- **Decision context:** See `PROCESS_LOG.md` entry 21 (supersedes entry 7 "no historical time-series" limitation).

### Orbis (Bureau van Dijk / Moody's)

- **What:** Corporate ownership and financial database. Used to map EU-27 subsidiaries of the 13 designated parent companies (GUO-based search), with fields: entity name, BvD ID, country, NACE code, ownership percentage, employees, revenue, total assets.
- **URL:** `https://orbis.bvdinfo.com/` (subscription portal).
- **Retrieval:** **Manual** via the Orbis web interface. The query recipe and variable list are documented in:
    - [`data/eu/orbis/orbis_query_guide.md`](data/eu/orbis/orbis_query_guide.md) — step-by-step UI walkthrough
    - [`data/eu/orbis/orbis_data_request.md`](data/eu/orbis/orbis_data_request.md) — request doc for university library/data services
    - Both include an "Appendix: Required variables for reproducibility" specifying the 15-column minimum set the pipeline reads.
- **Coverage (current export):** 184 unique EU-27 subsidiaries across all 13 companies, deduplicated on BvD ID. Export date: 2026-04-16.
- **License / terms:** Commercial database accessed via the university's subscription. Per Bureau van Dijk's terms, data is for academic use only; no redistribution. Aggregated country-year counts may be reported; individual entity-level data may not be published verbatim.
- **Citation:** Bureau van Dijk (Moody's Analytics). *Orbis: Global company information*. Accessed via [University] licence, 2026-04-16.
- **Known limitations:**
    - Orbis returns a multi-level ownership tree — intermediate holding companies appear both as subsidiaries and as parents of their own sub-blocks. Pipeline deduplicates on BvD ID (see `PROCESS_LOG.md` entry 6).
    - Privately-held parents (ByteDance, X Corp, Shein, pre-2023 PDD) may have blank GUO fields; name-based fallback searches used (see `PROCESS_LOG.md` entry 12).
    - Revenue figures reflect transfer-pricing structures (concentrated in Ireland / Luxembourg / Netherlands), not economic geography. Use with care.
- **Decision context:** See `PROCESS_LOG.md` entries 5, 6, and 12 for Orbis-related decisions.

### SEC EDGAR Exhibit 21 (US Securities and Exchange Commission)

- **What:** Annual "significant subsidiaries" disclosures filed by US-listed companies as an exhibit to their 10-K filings. Used as a cross-validation source for Orbis (not a primary IV).
- **URL:** `https://www.sec.gov/cgi-bin/browse-edgar` (filings) and `https://www.sec.gov/Archives/edgar/data/<CIK>/<accession>/` (documents).
- **Retrieval:** Programmatic via `scripts/collect_sec_exhibit21.py`, which:
    1. Queries the SEC submissions API for each of the 9 US-listed parents' most recent 10-K filings
    2. Finds the Exhibit 21 HTML document in each filing's index
    3. Parses subsidiary tables with BeautifulSoup
- **Coverage:** 18 EU subsidiaries across 5 countries (IE: 10, NL: 3, DE: 2, FR: 2, ES: 1) from 7 of 9 US parents. Alphabet/Amazon Exhibit 21s list only US consolidated holdings; Pinterest's lacks an identifiable Exhibit 21.
- **License / terms:** US government work, public domain.
- **Citation:** US Securities and Exchange Commission. *EDGAR: Electronic Data Gathering, Analysis, and Retrieval system*. https://www.sec.gov/edgar. Filings accessed 2026-04-07.
- **Known limitations:**
    - "Significant subsidiaries" threshold means smaller entities are omitted.
    - Non-US parents (ByteDance, Alibaba, PDD, Shein) do not file with SEC and are absent.
    - See ADR for Pinterest CIK correction and SEC URL domain fix.

---

## Controls

### Eurostat — GDP per capita and population

- **What:**
    - GDP per capita in PPS (Purchasing Power Standards), unit code `CP_PPS_EU27_2020_HAB` from dataset `nama_10_pc`.
    - Total population on 1 January from dataset `demo_pjan`.
- **URL:** `https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/<dataset>`
- **Retrieval:** JSON API, per-country iteration (batch `geo` parameter not supported reliably). Script: `scripts/collect_eurostat.py`.
- **Coverage:** EU-27 × 2018–2025, 216 observations each, fully populated.
- **License:** CC BY 4.0 (Eurostat open data policy).
- **Citation:** Eurostat. *GDP and main components (nama_10_pc); Population on 1 January (demo_pjan)*. https://ec.europa.eu/eurostat. Accessed 2026-04-07.
- **Known limitations:** Eurostat restructured unit codes in 2023 — the script uses the post-2023 code. Earlier historical data may use different codes if the panel is extended backward.

### World Bank Worldwide Governance Indicators (WGI)

- **What:** Government Effectiveness estimate (indicator `GOV_WGI_GE.EST` under source 3; the pre-2025 short code `GE.EST` was retired in the WGI 2025 methodology revision).
- **URL:** `https://api.worldbank.org/v2/country/<ISO3>/indicator/GOV_WGI_GE.EST?source=3`
- **Retrieval:** Public REST API. Script: `scripts/collect_wgi.py`.
- **Coverage:** EU-27 × 2018–2024, 189 observations. 2025 pending (27 of 216 panel rows, 12.5%).
- **Vintage:** WGI 2025 methodology revision (published 2026-03-18); retrieved 2026-04-19. The revision recalculated all historical estimates back to 1996; values differ from pre-2025 vintages (matched-row mean |delta| 0.16 on a −2.5 to +2.5 scale vs. the 2026-04-07 snapshot).
- **License:** CC BY 4.0.
- **Citation:** Kaufmann, D. and Kraay, A. (2025). *Worldwide Governance Indicators: 2025 Methodology Revision*. World Bank. https://info.worldbank.org/governance/wgi/.
- **Known limitations:** One-year publication lag post-2025 revision means 2025 values are pending. Future annual WGI releases may again revise the back-series; replicators pulling at different times may see small differences.

### Manual reference tables

- **`data/eu/manual/legal_tradition.csv`** — La Porta et al. (1998, 2008) legal-origin classification for each EU-27 member state (French civil law / German civil law / Scandinavian civil law / English common law). Time-invariant, manually coded from the authors' published classification.
- **`data/eu/manual/eu_membership.csv`** — EU accession year for each member state and derived membership duration in years (relative to 2025). Time-invariant.
- **`data/eu/manual/hq_locations.csv`** — EU/EMEA headquarter country for each of the 13 designated companies. Manually coded from company websites and regulatory filings. Some entries for DSA-only VLOPs flagged for verification.

---

## Company scope

The 13 non-EU designated companies are anchored on the European Commission's own designations under the DMA and DSA. The canonical list is in `data/eu/manual/hq_locations.csv`.

- **DMA gatekeepers (7):** Alphabet, Amazon, Apple, ByteDance, Meta, Microsoft, Booking Holdings.
- **DSA-only VLOPs (6):** X Corp, Snap, Pinterest, Alibaba, PDD Holdings, Roadget (Shein).
- **Sources:** European Commission press releases and designation pages (September 2023, April 2024, May 2024). Verified April 2025.

Excluded (rationale in `PROCESS_LOG.md` entry 2):

- Zalando (EU-headquartered)
- Wikimedia Foundation (non-commercial)
- Adult content platforms (Pornhub, XVideos, XNXX, Stripchat) — different regulatory logic.

---

## Not collected

Sources considered and actively declined or deferred:

| Source | Status | Reason |
|---|---|---|
| LobbyFacts.eu (API `data.lobbyfacts.eu`) | Declined (dead) | DNS does not resolve; bulk API never restored after ~2023. Decision context: PROCESS_LOG entry 7. |
| LobbyFacts.eu (historical cost series, website) | **Primary** for annual lobbying cost (entry 21, 2026-04-19) | `<div id="graph_info">` JSON blob on each datacard gives year-indexed values 2010–2025 for all 13 firms. See the LobbyFacts.eu section above. |
| EU Transparency Register (direct) | Declined (non-functional) | Old site (`ec.europa.eu/transparencyregister`) is 404; new site (`transparency-register.europa.eu`) has no programmatic access. Superseded by IntegrityWatch mirror. |
| OpenCorporates | Deferred | Useful as a further supplement to fill SEC Exhibit 21 gaps if Orbis is unavailable. Not used because Orbis access was confirmed. |
| FRA DPA budgets | Deferred | Script written (`collect_eu_dpa_resources.py`) but not validated. PDF extraction from FRA / EDPB annual reports. Would enable a DPA-resources control variable. |
| DESI (Digital Economy and Society Index) | Deferred | Would be useful as a digital-infrastructure control. Not yet scripted. |
| Data centre location data | Deferred | Cloud provider pages (AWS / GCP / Azure) scrapeable; not yet scripted. |
| Revolving door data | Downgraded | No comprehensive database; treated as qualitative evidence in introduction/discussion rather than a panel variable. |

See [`REPRODUCE.md`](REPRODUCE.md) → "Known limitations of the reproduction path" for the authoritative list of open items. (`data/data_collection_plan.md`'s "Outstanding" section is pre-pivot and lists EU-27-era items.)

---

## Licensing summary for distribution

Terms re-verified against live source pages 2026-08-02 — full verdict table with quoted terms and verified URLs in [`docs/data_licence_audit_2026-08-02.md`](docs/data_licence_audit_2026-08-02.md); the per-tier licence position for this repository is in [`LICENSE`](LICENSE).

- **Redistribute with attribution (CC BY 4.0 or PSI equivalent):** Eurostat, WGI, SEC Exhibit 21 (public domain), EU Transparency Register / IntegrityWatch-derived, lobbying.ie (SIPO), CSO, DPC website content, EDPB documents.
- **Redistribute under CC BY-NC-SA 4.0:** CMS Enforcement Tracker — the database is expressly licensed CC BY-NC-SA 4.0 (enforcementtracker.com/license); attribution "enforcementtracker.com, provided by CMS"; ShareAlike propagates to derived files. *[Supersedes the earlier "cite but don't redistribute" line — the tracker's licence page states the licence explicitly.]*
- **Cannot redistribute:** Orbis raw exports and entity-level extracts (only verifiable public terms prohibit dissemination; the governing TCD/IReL agreement is non-public — TCD Library query pending re the derived panel columns). Country-year aggregates may be reported. LobbyFacts raw HTML captures (no licence stated on the site; the underlying data is Transparency Register CC BY 4.0). CRO filed financial statements as documents (PSI charging clause) — transcribed facts with citations are retained.

---

## Refresh / reproduction

See [`REPRODUCE.md`](REPRODUCE.md) for the full pipeline. Quick reference:

```bash
source .venv/bin/activate    # run from the thesis root
python scripts/collect_eurostat.py
python scripts/collect_wgi.py
python scripts/collect_eu_enforcement_tracker.py
python scripts/collect_lobbyfacts.py          # IntegrityWatch (current snapshot + meetings)
python scripts/collect_eu_lobbyfacts_history.py  # LobbyFacts annual cost series 2010–2025 (entry 21)
python scripts/collect_sec_exhibit21.py
# (manual Orbis export → data/eu/orbis/Export <date>.csv)
python scripts/process_orbis.py
python scripts/validate_orbis.py
python scripts/assemble_eu_panel.py
```

Last full refresh: 2026-04-07 (all programmatic sources) · 2026-04-16 (Orbis export).

---

## IE-specific sources (post-pivot 2026-05-03)

| Source | URL / Access | What It Provides | Used For |
|--------|-------------|------------------|----------|
| Companies Registration Office (CRO) | cro.ie | IE-domiciled entity annual filings (turnover, employment, directors) | IV1 (IE receipts), IV3 (IE employment) |
| lobbying.ie | lobbying.ie | Lobbying returns by firm × period (3 returns/year) — *no monetary spend figures published* | IV4 (lobbying activity), IV5 (lobbying reach) |
| Irish Data Protection Commission (DPC) — FOI | foi@dataprotection.ie | **FOI request REFUSED in full 16 June 2026** (FOI-2026-28): DPC statutorily outside the FOI Act 2014 except for general-administration records (Sch. 1 Pt 1(f)). Yields no enforcement statistics. | (none — refused; see PROCESS_LOG entry 40) |
| DPC decisions database | dataprotection.ie/en/dpc-guidance/decisions | Official searchable register of named-controller decisions: fines imposed, inquiry status, corrective powers, inquiry/decision dates | DV1, DV2 (cross-check vs Tracker), DV3 (inquiry-commencement + decision dates) |
| DPC annual reports | dataprotection.ie/en/dpc-guidance/publications/annual-reports | Article 60 / Article 65 decision summaries; aggregate complaint volumes; DPC budget + headcount | Ctl2 (DPC capacity), DV2_draft context |
| noyb.eu/cases | noyb.eu | NGO complaints tracker (Schrems-led; Meta/Google/Apple primary targets) | Qualitative discussion context (DPC complaint triage) |
| EDPB one-stop-shop register | edpb.europa.eu | Cross-border GDPR cases by LSA + controller (decision dates + many inquiry-commencement dates; complaint-receipt dates not published) | DV3 (inquiry + decision dates) |
| EDPB Article 65 binding decisions — curated corpus | edpb.europa.eu binding decisions + EDPB/DPC press releases, hand-curated to `data/ie/noyb_edpb/edpb_art65_corpus.csv` (7 binding decisions, verified 2026-06-21; every value carries a source URL and a verbatim quote) | DPC draft fine before EDPB adjustment and the final fine imposed after it, per decision | DV2_draft (descriptive); Ctl6 Article-65 flag; the R24 `dv2_ex65` exclusion (€2,570.5M of €4,034.95M) |
| Central Statistics Office (CSO) Ireland | cso.ie | IE GNI* (modified GNI), IE GDP, sector employment | IV2 (relative footprint denominator) |
| ECB euro foreign-exchange reference rates, **retrieved via the Frankfurter API** | api.frankfurter.dev (redistributes ECB reference rates); ECB's own page at ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html | Year-end USD→EUR and CNY→EUR reference rates, 2018–2025 | Ctl1 (worldwide revenue converted to euro); the Centric FY2018 control gap-fill |

### ECB euro foreign-exchange reference rates (via the Frankfurter API)

**Added 2026-08-03 (PROCESS_LOG entry 67.7).** This file had no row for the FX source at all, although the rates convert Ctl1 in the shipped panels. The gap was found while writing the thesis reference entry for the ECB.

- **What:** Year-end euro reference rates for USD and CNY, 2018–2025. Two committed outputs: `data/ie/manual/ecb_usd_eur_yearend.csv` (year, rate_date, eur_per_usd) and `data/ie/manual/ecb_fx_yearend.csv` (year, ccy, eur_per_ccy).
- **URL:** `https://api.frankfurter.dev/` (no key required). The rates themselves are published by the ECB at `https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html`. Both fetched live 2026-08-03, HTTP 200.
- **Retrieval:** `scripts/collect_ecb_rates.py`. For year Y the rate is the ECB reference rate on 31 December Y, or the nearest prior business day, which the API resolves and reports.
- **Provenance caveat, stated deliberately.** The pipeline **does not query the ECB**. It queries Frankfurter, a third-party service that redistributes the ECB's reference rates. Naming only the ECB would overstate the provenance, so both are named here and in all three reference files. The rates are the ECB's; the retrieval path is not.
- **License / terms:** ECB reference rates are published by the ECB for public reference use. Frankfurter is an open, key-less API redistributing them.
- **Used for:** Ctl1 (worldwide revenue from public filings, recorded in native USD or CNY, converted to euro by `collect_guo_size.py`) and the Centric FY2018 control-cohort gap-fill, whose turnover was recorded in USD and whose entity no longer resolves in Orbis, so a fresh EUR pull is impossible.

### GDPR consolidated text (EUR-Lex)

**Added 2026-08-03 (PROCESS_LOG entry 71).** The Regulation is the most-cited primary source in the thesis and had no row here and no archived copy. The gap surfaced twice on one day: `HANDOFF.md` records a §6.2 verification against "EUR-Lex consolidated GDPR, sha256 `bb9d269c…`" for a file that was never kept, and a §4.3 check on Article 83(4)/(5) could not be run from repository artifacts and ended on a mirror.

- **What:** The consolidated General Data Protection Regulation, CELEX `02016R0679-20160504`, incorporating the corrigendum of 23 May 2018 (OJ L 127, 23.5.2018). Article numbering matches the original publication; wording differs in places.
- **URL:** `https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:02016R0679-20160504` (full text) and `https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:02016R0679-20160504` (landing). Both fetched 2026-08-03, HTTP 200.
- **Retrieval:** `curl`, gzip transfer. Archived to the git-ignored `data/ie/legal_pages_archive_2026-08-03/`; the tracked record is `data/ie/legal_pages_archive_manifest_2026-08-03.md`, which carries per-file byte counts and full SHA-256 hashes.
- **Content verification:** every provision the thesis relies on was confirmed present before the hashes were recorded — Articles 54(2), 56, 59, 60, 65, 66, 70(1)(y), 76 and 83(4)–(5). Twelve checks, twelve passes; itemised in the manifest.
- **Version caveat.** This archive is the **consolidated** reading text. The reference-list entry cites the **original** publication (OJ L 119, 4.5.2016). The two are deliberately distinct and both are recorded.
- **License / terms:** EUR-Lex content is reusable under Commission Decision 2011/833/EU with source acknowledgement, so both files are publishable. The directory stays git-ignored on size grounds.
- **Used for:** §3 (Article 56 one-stop-shop routing, Article 60 cooperation, Article 65 dispute resolution), §4.2 (Article 60 amicable settlements), §4.3 (Article 83(4)–(5) statutory fine ceiling), §5.4 (the R24 Article 65 cut), and §6.2's enumeration of the Regulation's public-access duties (Articles 76(2), 70(1)(y), 59, 54(2)).

### Provenance notes
- **lobbying.ie returns**: data is qualitative (who, what, whom) — no spend figures. IE-specific monetary lobbying spend does not exist as a public dataset; the spec's IV4/IV5 measure activity volume and reach as parallel measures. EU TR / LobbyFacts spend (IV6, carry-over from `data/eu/lobbying/`) is the robustness check.
- **DPC FOI refused (16 June 2026)**: the FOI request (sent 2026-05-18; as-sent PDF + refusal in `data/ie/dpc_foi/`) was refused in full on jurisdictional grounds — the DPC is outside the FOI Act 2014 except for general-administration records (Schedule 1, Part 1(f); OIC precedent *Ms X and DPC*, OIC-148534-B8S7P2). Not a discretionary refusal; no appeal pursued. Consequences: **DV4 (conversion ratio) dropped** to descriptive (no public per-controller complaint denominator); **DV3 redefined** to inquiry-commencement → decision (DPC decisions database + EDPB OSS register), with a complaint→decision overlay where disclosed; **DV2_draft bounded** to the public Article 65 corpus. DV1/DV2 reconstructed and corroborated from the Enforcement Tracker × DPC decisions database. See PROCESS_LOG entry 40.
- **EDPB Article 65 corpus**: hand-curated, not scraped — the EDPB returns 403 on direct PDF fetch and the amounts are stated in prose, so the corpus is a cited table (source URL + verbatim quote per value) rather than a re-runnable collector, the same pattern as `dv3_inquiry_durations.csv`. A blank `dv2_draft_eur` is a genuinely unknown draft amount, never an implied zero; an observed €0 draft is recorded as `0` (Mod 15, 2026-07-06). It became outcome-defining in entry 63: the committed `ART65_CORRECTED` constant in `scripts/bigtech_dv.py` re-derives against the census at every load and is fail-loud on drift, and it defines the `dv2_ex65` column R24 estimates on.
- **CRO costs**: ~€2.50 per document × 13 firms × ~8 years × ~1.5 entities/firm avg ≈ €390 max; budgeted ~€260 estimate per spec §9.
- **CSO GNI* over headline GDP**: IE headline GDP is inflated by IP-asset relocations and aircraft-leasing balance-sheet effects from multinationals. CSO publishes "modified GNI" (GNI*) as the recommended denominator for analyses involving multinational receipts.
