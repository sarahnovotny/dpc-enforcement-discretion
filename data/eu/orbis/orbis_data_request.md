# Orbis (Bureau van Dijk) Data Request

**Researcher:** Sarah Novotny
**Student ID:** 25377750
**Programme:** MSc Political Science (Applied Social Data Science)
**Purpose:** Dissertation research -- academic use only
**Date:** April 2026

---

## Project summary

This dissertation investigates whether the structural market power of large technology companies in EU member states suppresses national enforcement of EU digital regulation (specifically the GDPR, Digital Markets Act, and Digital Services Act). The study uses a cross-national panel design across the EU-27, and requires firm-level data from Orbis to construct a country-year measure of "Big Tech structural footprint" as the main independent variable.

The thirteen parent companies of interest are those formally designated by the European Commission as DMA gatekeepers or DSA Very Large Online Platforms/Search Engines (non-EU headquartered only):

### DMA Gatekeepers (7)

| Parent company | HQ | Designated services |
|---|---|---|
| Alphabet Inc. (Google) | US (GOOGL) | Search, Maps, Play, Shopping, YouTube, Android, Chrome, Ads |
| Amazon.com Inc. | US (AMZN) | Marketplace, Ads |
| Apple Inc. | US (AAPL) | App Store, iOS, iPadOS, Safari |
| ByteDance Ltd. | China (private) | TikTok |
| Meta Platforms Inc. | US (META) | Facebook, Instagram, WhatsApp, Messenger, Ads |
| Microsoft Corporation | US (MSFT) | Windows, LinkedIn |
| Booking Holdings Inc. | US (BKNG) | Booking.com |

### DSA-only VLOPs (6)

| Parent company | HQ | Designated platform |
|---|---|---|
| X Corp (formerly Twitter) | US (private) | X/Twitter |
| Snap Inc. | US (SNAP) | Snapchat |
| Pinterest Inc. | US (PINS) | Pinterest |
| Alibaba Group Holding Ltd. | China (BABA) | AliExpress |
| PDD Holdings Inc. | China (PDD) | Temu |
| Roadget Business Pte. Ltd. (Shein) | Singapore (private) | Shein |

---

## 1. Subsidiary mapping

For each of the thirteen parent companies listed above, I need a complete list of **all active subsidiaries incorporated in EU-27 member states**.

### Fields required per subsidiary

| Field | Notes |
|---|---|
| BvD ID number | Bureau van Dijk's unique entity identifier |
| Subsidiary name | Legal entity name |
| Country of incorporation | Must be an EU-27 member state |
| City | Registered office location |
| Incorporation date | To track when entities were established |
| NACE Rev. 2 code | Primary activity classification |
| Ownership percentage | Share held (directly or indirectly) by the GUO |
| Active / inactive status | Only active entities needed, but the field itself is useful for verification |
| Global Ultimate Owner (GUO) | To confirm linkage to parent company |

### Search strategy in Orbis

The recommended approach uses Orbis's **corporate ownership module**:

1. **Search by Global Ultimate Owner (GUO):** For each of the thirteen parent companies, search using the GUO filter. This identifies all entities worldwide where the company is the ultimate controlling shareholder (typically at the 50.01%+ ownership threshold). Note: some companies are privately held (ByteDance, X Corp, Shein) and may require name-based rather than ticker-based searches.
2. **Filter by country:** Restrict results to the 27 EU member states (Austria, Belgium, Bulgaria, Croatia, Cyprus, Czech Republic, Denmark, Estonia, Finland, France, Germany, Greece, Hungary, Ireland, Italy, Latvia, Lithuania, Luxembourg, Malta, Netherlands, Poland, Portugal, Romania, Slovakia, Slovenia, Spain, Sweden).
3. **Filter by status:** Active companies only.
4. **Export** with all fields listed in the table above.

This search should be repeated for each of the thirteen parent companies, or run as a single search if Orbis allows multiple GUOs in one query.

---

## 2. Employee headcounts

For every subsidiary identified in step 1, I need:

- **Most recent available employee count** (number of employees)
- **Time series if available**, ideally annual figures for **2015--2025** (or whatever years are populated)

This data will be aggregated to the country-year level to construct a "Big Tech employment share" variable for each EU member state.

---

## 3. Financial data

For every subsidiary identified in step 1, I need:

- **Operating revenue / turnover** (annual, 2015--2025 if available)
- **Operating profit / loss** (annual, same time range)

### Important caveat

Revenue and profit figures for multinational tech subsidiaries are heavily shaped by **transfer pricing and tax-routing structures** (e.g., the well-known concentration of revenue in Ireland, Luxembourg, and the Netherlands). This is a known limitation. The data will still be useful as a measure of formal corporate presence, but the dissertation will address this distortion explicitly. Financial data is a secondary priority behind subsidiary mapping and employee headcounts.

---

## How the data will be used

- All firm-level data will be **aggregated to the country-year level** (e.g., total Big Tech employees in Germany in 2020). No individual firm-level data will be published.
- The aggregated measures form a **"Big Tech structural footprint" index** per EU member state, used as the independent variable in a cross-national panel regression.
- This is for an **MSc dissertation only** -- academic, non-commercial use.

---

## Questions for the data services team

I would be grateful for guidance on the following:

1. **Subscription access:** Does the university have a full Orbis subscription, or a limited/teaching licence? A full subscription with the ownership module is needed for the GUO-based subsidiary search.
2. **Custom extract:** If the university's licence does not support the ownership search or has restricted export capacity, is it possible for the data services team to run a custom extract on my behalf?
3. **Student research request process:** Is there a formal application or request form for student research data access?
4. **Export format:** Can results be exported as **CSV or Excel**? Either format works for my analysis pipeline (Python/pandas).
5. **Export row limits:** Are there row-count limits on data exports under the university's licence tier? The total number of subsidiaries across thirteen companies and 27 countries is likely in the range of 1,000--5,000 entities, and with a 10-year panel the financial/employment data could be tens of thousands of rows.

---

## Contact

Please feel free to reach out with any questions about the scope of this request.

**Sarah Novotny**
Student ID: 25377750
MSc Political Science (Applied Social Data Science)

---

## Appendix: Required Orbis variables for reproducibility

The data processing pipeline reads a specific, named set of Orbis columns. If an extract is prepared on my behalf, please configure the export with at minimum the following **15 columns** (13 required + 2 strongly recommended extras). Column names below are the exact strings as they appear in Orbis export headers.

### Required (pipeline will fail without these)

**Parent (Global Ultimate Owner) fields:**

- `GUO - Name`
- `GUO - BvD ID number`
- `GUO - Ticker symbol`

**Subsidiary fields:**

- `SUB - Name`
- `SUB - BvD ID number`
- `SUB - Country ISO code`
- `SUB - City`
- `SUB - NACE,Core code`
- `SUB - NACE,text description`
- `SUB - Direct %`
- `SUB - Total %`
- `SUB - Status`
- `SUB - Operating revenue (Turnover) m USD`
- `SUB - Total assets m USD`
- `SUB - Number of employees`

**Block-structure column (used for intermediate holding detection):**

- `Company name Latin alphabet`

### Strongly recommended extras (time-series analysis)

The pipeline currently uses latest-year values only, but the research design may require annual observations. Including these columns now avoids needing a second extract later.

- `Number of employees` for each year 2015–2024 (one column per year — Orbis labels these `Number of employees 2015`, `Number of employees 2016`, etc.)
- `Operating revenue (Turnover) th USD` for each year 2015–2024 (one column per year)
- `GUO - Number of employees`
- `SUB - Orbis ID number`
- `SUB - Legal Entity Identifier (LEI)`

### Expected export size

- Approximately 1,000–5,000 subsidiary rows
- 15 base columns + 20 time-series columns (2 variables × 10 years) ≈ 35 total columns
- Final file size: likely under 10 MB in Excel or CSV format

### Search strategy summary

In Orbis, the query that populates this extract is:

1. **Corporate structure filter:** Global Ultimate Owner BvD ID is one of the 13 GUOs listed in this document
2. **Location filter:** Country is one of the EU-27 member states
3. **Status filter:** Active companies
4. **Optional ownership threshold:** GUO direct percentage ≥ 50.01% (can relax if too restrictive)

If running the search via the Orbis UI rather than a programmatic extract, a step-by-step guide (`orbis_query_guide.md`) is available in the same repository. That guide includes troubleshooting for privately-held parents (ByteDance, X Corp, Shein) where the GUO-BvD-ID search may miss entities.
