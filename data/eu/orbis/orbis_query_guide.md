# Orbis Query Guide — Big Tech EU Subsidiaries

Step-by-step instructions to extract the data for all 13 designated companies.

Orbis search terminology: the left-hand filter panel is called "Search Strategy" or "Search Criteria" depending on interface version. Filters are combined with AND. Each filter step adds a new row.

---

## Part 1: Identify the Global Ultimate Owners (GUOs)

In Orbis, first find each parent company's BvD ID. You'll use these IDs in Part 2 to pull all subsidiaries.

**Navigate to:** Search > Company name

**Search for each of the 13 parents. Record the BvD ID for each:**

| Search term | Expected BvD ID format | Notes |
|---|---|---|
| Alphabet Inc | US* | Filter: Country = United States. Pick the ultimate parent (not Google LLC) |
| Amazon.com Inc | US* | |
| Apple Inc | US* | |
| ByteDance Ltd | KY* or CN* | Cayman-incorporated parent; mainland China operations |
| Meta Platforms Inc | US* | |
| Microsoft Corporation | US* | |
| Booking Holdings Inc | US* | |
| X Corp | US* | Private; may appear as "X Holdings Corp" or still "Twitter Inc" |
| Snap Inc | US* | |
| Pinterest Inc | US* | |
| Alibaba Group Holding Ltd | KY* | Cayman-incorporated |
| PDD Holdings Inc | IE* or KY* | Re-domiciled to Ireland in 2023; check current status |
| Roadget Business Pte Ltd | SG* | Singapore-incorporated; Shein's legal parent |

Save these IDs into a file (Orbis lets you save a set of company IDs as a "Favourite list" or "Booklist"). You'll reference the list in Part 2.

---

## Part 2: Pull all EU-27 subsidiaries

**Navigate to:** Search > (new search) > build the following criteria stack:

### Filter 1: Corporate structure — Global Ultimate Owner
- Path: `Ownership data` > `Global Ultimate Owner` > `GUO BvD ID number`
- Operator: `is one of`
- Value: paste the 13 BvD IDs from Part 1 (comma-separated or upload the saved list)

### Filter 2: Country
- Path: `Location` > `Country/region in detail` > `Country ISO code`
- Operator: `is one of`
- Value: `AT, BE, BG, HR, CY, CZ, DK, EE, FI, FR, DE, GR, HU, IE, IT, LV, LT, LU, MT, NL, PL, PT, RO, SK, SI, ES, SE`

### Filter 3: Status
- Path: `Status` > `Active/inactive status`
- Operator: `is`
- Value: `Active`

### Filter 4 (optional): Ownership threshold
- Path: `Ownership data` > `Independence indicator` > `GUO direct percentage`
- Operator: `>=`
- Value: `50.01`
- (Skip this if it excludes too many entities — some subsidiaries are held below 50% through intermediate holding companies)

Click **Search**. Result should be roughly 1,000–5,000 entities.

---

## Part 3: Configure the export

Orbis needs you to specify which fields to include before exporting.

**Navigate to:** `Add/remove columns` (or `List format` in some versions)

### Required columns (identification)
- BvD ID number
- Company name
- Country ISO code
- City
- Date of incorporation
- NACE Rev. 2 core code (4 digits)
- NACE Rev. 2 core description
- Status (active/inactive)

### Required columns (ownership linkage)
- GUO name
- GUO BvD ID number
- GUO country ISO code
- Direct ownership % of GUO in this entity (or: Total ownership % via all paths)

### Required columns (employment — time series)
- Number of employees (last available year)
- Number of employees (10-year history: select years 2015–2024)

### Required columns (financials — time series)
- Operating revenue / Turnover (EUR) — 10-year history 2015–2024
- Operating P/L (EUR) — 10-year history 2015–2024
- Total assets (EUR) — 10-year history (optional, useful for size controls)

---

## Part 4: Export

**Navigate to:** `Export` button (top right)

- Format: **Excel** (.xlsx) — preserves formatting of time-series columns better than CSV, but CSV also works
- Delivery: **Immediate download**
- Include: **all rows** (if there's a "limit to displayed rows" option, uncheck it)

If you hit a row limit (common on student licences — often 500 or 1,000 rows per export):
- Export once filtered by each GUO separately (13 exports, one per parent company)
- Or filter by country group (e.g., split EU-27 into two halves)
- Or ask the data services team to run the export on a higher-tier account

---

## Part 5: Save your search

In Orbis, save the search strategy so you can re-run it (and so the examiner can see exactly what query produced your data):

**Navigate to:** `Save search` (usually next to the search button)
- Name: `bigtech_eu27_subsidiaries_v1`
- Scope: Private (personal)

Also export the search strategy as a PDF or text description — this goes in your methodology appendix.

---

## Expected output

You should end up with one spreadsheet containing roughly:
- 1,000–5,000 rows (one per subsidiary)
- Each row identifies: parent company, subsidiary name, country, NACE, ownership %
- Time-series columns for employees, revenue, and P/L (2015–2024)

Save the file as `data/orbis/bigtech_eu_subsidiaries.xlsx` in this repo.

---

## Troubleshooting

**"GUO search returns 0 results for ByteDance/X Corp/Shein":** these are privately held, so the GUO field may be blank or set to an individual. In that case, skip the GUO filter and search by:
- Company name contains: `ByteDance` OR `TikTok`
- Company name contains: `X Corp` OR `Twitter International`
- Company name contains: `Shein` OR `Roadget` OR `Infinite Styles`

**"PDD Holdings moved to Ireland":** PDD re-domiciled in 2023. If Orbis hasn't updated, search for both the old Cayman entity and the new Irish entity.

**"Too many results for Amazon":** Amazon has a sprawling structure. You may need the ownership threshold filter at 50.01% to exclude minority stakes.

**"No employee data":** Many EU subsidiaries don't file employee numbers (Ireland, Luxembourg especially). Expect sparse coverage.

**"Revenue concentrated in Ireland/NL/LU":** This is the transfer pricing issue, not a bug. Note it and proceed.

---

## Appendix: Required variables for reproducibility

This is the authoritative list of columns the data processing pipeline (`scripts/process_orbis.py` and `scripts/validate_orbis.py`) actually reads. If any of these are missing, the pipeline will error or silently drop subsidiaries. Column names shown below are the exact strings as they appear in Orbis export headers — match them when configuring your export.

### Minimum reproducible set (13 columns — pipeline will fail without these)

**Parent (GUO) linkage:**

| Orbis column header | Purpose |
|---|---|
| `GUO - Name` | Maps each row to one of the 13 designated companies via the `GUO_TO_COMPANY` dict in `process_orbis.py` |
| `GUO - BvD ID number` | Confirms GUO identity; forward-filled across the block |
| `GUO - Ticker symbol` | Forward-filled for verification (not mapped, but checked) |

**Subsidiary fields:**

| Orbis column header | Pipeline variable | Purpose |
|---|---|---|
| `SUB - Name` | `subsidiary_name` | Entity identification; used in SEC/IntegrityWatch cross-validation |
| `SUB - BvD ID number` | `subsidiary_bvd_id` | **Critical — deduplication key** |
| `SUB - Country ISO code` | `country_code` | EU-27 filter; primary aggregation dimension |
| `SUB - City` | `city` | Descriptive |
| `SUB - NACE,Core code` | `nace_code` | Industry classification |
| `SUB - NACE,text description` | `nace_description` | Industry label |
| `SUB - Direct %` | `direct_pct` | Direct ownership share |
| `SUB - Total %` | `total_pct` | Total ownership share through all paths |
| `SUB - Status` | `sub_status` | Active/inactive flag |
| `SUB - Operating revenue (Turnover) m USD` | `sub_revenue_m_usd` | Revenue (single latest-year value) |
| `SUB - Total assets m USD` | `sub_total_assets_m_usd` | Size measure |
| `SUB - Number of employees` | `sub_employees` | Headcount (single latest-year value) |

**Block-structure column (used only by validation):**

| Orbis column header | Purpose |
|---|---|
| `Company name Latin alphabet` | Detecting intermediate holding companies in the multi-level ownership tree (see `validate_orbis.py` test 3, and `PROCESS_LOG.md` entry 6) |

### Strongly recommended extras (not used yet, but valuable)

Including these in the export enables time-varying IV construction without re-running the query later. The pipeline currently collapses to latest-year only, but the underlying data supports annual panels.

| Orbis column header | Why include |
|---|---|
| `Number of employees <year>` for 2015–2024 (one column per year) | Annual subsidiary-level employment time series |
| `Operating revenue (Turnover) th USD <year>` for 2015–2024 | Annual subsidiary-level revenue time series |
| `GUO - Number of employees` | Parent-level headcount for scale context |
| `SUB - Orbis ID number` | Alternate identifier; fallback if BvD ID matching fails |
| `SUB - Legal Entity Identifier (LEI)` | GLEIF global identifier, useful for linking to regulatory datasets |
| `No of subsidiaries` and `No of subsidiaries (ultimately-owned included)` | Parent-level totals for sanity-checking EU-27 coverage |

### Columns that can be dropped on re-run (noise)

Present in the April 2026 export but unused by the pipeline:

- `Unnamed: 0` (row separator artifact)
- Duplicate/repeated financial columns (e.g., `Operating revenue (Turnover) th USD 2015.1`)
- `SUB - Country ISO code.1`, `Territory ISO code` (duplicates)
- `SUB - State or province`, `SUB - US SIC Core code`, `SUB - US SIC text description` (non-EU classifications)
- `SUB - NAICS Core code`, `SUB - NAICS text description` (duplicates NACE for non-EU purposes)
- `SUB - Type`, `SUB - Level`, `SUB - Information Source`, `SUB - Information date`, `SUB - Company for which liability is held`, `SUB - Beneficially held` (not used)
- `Consolidation code`, `Last avail. year`, `BvD ID number` (at parent row — replaced by `GUO - BvD ID number`)

### If a column name doesn't match exactly

Orbis occasionally renames columns between interface versions (e.g., `NACE Rev. 2, Core code (4 digits)` vs. `SUB - NACE,Core code`). If the pipeline errors with a `KeyError`, compare the export's actual header row against the table above and update the column-name strings in `scripts/process_orbis.py` → `build_subsidiary_table()`.
