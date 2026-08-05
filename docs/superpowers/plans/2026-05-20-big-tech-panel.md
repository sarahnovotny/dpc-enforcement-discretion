# Big Tech Panel Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build `data/ie/processed/bigtech_panel.csv` — a 13-firm × 8-year (2018–2025 = 104-row) Big Tech IE-footprint panel from a fresh Orbis Europe re-pull (Sarah, one Playwright session, ~one afternoon) and an idempotent offline assembler (Claude, concurrent), per the approved spec.

**Architecture:** Two concurrent tracks. Track 1 = Sarah-driven Orbis Playwright session producing 26 .xlsx exports (13 corp-group entity-set + 13 financial-template) into `data/ie/orbis/bigtech_repull_2026-05-20/`. Track 2 (this plan, Claude) = three scripts (`build_bigtech_combined.py`, `diff_bigtech_vs_baseline.py`, `assemble_ie_bigtech_panel.py`) with TDD against small synthetic fixtures pre-Track-1, then re-run against fresh data post-Track-1. The cohort panel is the architectural sibling; same 24-column schema, row-concatenated at analysis time. Uniform per-firm IV rule: `standalone_sum_ie` across IE-domiciled entities (every Big Tech parent files non-IE-consolidated accounts).

**Tech Stack:** Python 3.12 (`~/Github/python3.12-venv`), pandas 2.3, openpyxl, pytest 9.

**Spec:** `docs/superpowers/specs/2026-05-20-big-tech-panel-design.md`

**Sibling references:**
- Cohort spec: `docs/superpowers/specs/2026-05-19-control-cohort-panel-design.md`
- Cohort plan: `docs/superpowers/plans/2026-05-19-control-cohort-panel.md`
- Cohort scripts: `scripts/assemble_ie_control_panel.py`, `scripts/build_controls_combined.py`, `scripts/diff_controls_vs_cohort.py`
- Verification recipe: `data/verification_repull_2026-05-18/README.md` §"Per-firm browser recipe (validated)"

---

## File Structure

**Create (Track 2 code):**
- `scripts/build_bigtech_combined.py` — corp-group .xlsx → `bigtech_combined.csv` (mirrors `build_controls_combined.py`)
- `scripts/diff_bigtech_vs_baseline.py` — combined.csv vs April baseline → `DISCREPANCY_REPORT.md` (mirrors `diff_controls_vs_cohort.py`)
- `scripts/assemble_ie_bigtech_panel.py` — financial-template .xlsx + `bigtech_orbis_ids.csv` → `bigtech_panel.csv` (mirrors `assemble_ie_control_panel.py`)
- `tests/test_build_bigtech_combined.py`
- `tests/test_diff_bigtech_vs_baseline.py`
- `tests/test_assemble_ie_bigtech_panel.py`
- `tests/fixtures/bigtech/microsoft_corpgroup.xlsx` (2-row synthetic fixture, parent-BvD-first class)
- `tests/fixtures/bigtech/alphabet_corpgroup.xlsx` (2-row synthetic fixture, IE-anchor class)
- `tests/fixtures/bigtech/microsoft_financials.xlsx` (1-entity × 3-year synthetic financial fixture)
- `tests/fixtures/bigtech/alphabet_financials.xlsx` (1-entity × 3-year synthetic financial fixture)

**Create (Track 1 prep, data/docs):**
- `data/ie/orbis/bigtech_repull_2026-05-20/README.md` — directory overview + validated recipe pointer
- `data/ie/orbis/bigtech_repull_2026-05-20/SESSION_CHECKLIST.md` — per-firm action checklist for Sarah
- `data/ie/orbis/bigtech_repull_2026-05-20/corpgroup/.gitkeep` — empty placeholder (real .xlsx land here in Task 8)
- `data/ie/orbis/bigtech_repull_2026-05-20/financials/.gitkeep` — same
- `data/ie/manual/bigtech_orbis_ids.csv` — IDs lookup, header-only template pre-Track-1; populated in Task 9
- `data/verification_repull_2026-05-18/big_tech/README.md` — one-line redirect to the new location

**Modify (Track 2 docs):**
- `REPRODUCE.md` — add Stage 13 (Big Tech panel)
- `PROCESS_LOG.md` — add entry 36 (or next number)
- `HANDOFF.md` — refresh

**Outputs (produced post-Track-1):**
- `data/ie/orbis/bigtech_repull_2026-05-20/corpgroup/bigtech_<firm>_<seed>_corpgroup_2026-05-20.xlsx` (13 files)
- `data/ie/orbis/bigtech_repull_2026-05-20/financials/bigtech_<firm>_<seed>_financials_2026-05-20.xlsx` (13 files)
- `data/ie/orbis/bigtech_repull_2026-05-20/bigtech_combined.csv` (combined entity-set output)
- `data/ie/orbis/bigtech_repull_2026-05-20/DISCREPANCY_REPORT.md` (diff vs April baseline)
- `data/ie/processed/bigtech_panel.csv` (104 rows × 24 cols)

**Read-only inputs:**
- `data/eu/orbis/bigtech_eu_subsidiaries.csv` — April 2026 baseline (historical comparison)

**Reference constants (used across tasks — define once in Task 3):**

```python
YEARS = list(range(2018, 2026))  # 2018..2025

# firm_id -> (label, dpc_lsa_flag, class, parent_bvd, anchor_bvd)
# class ∈ {"parent_bvd_first", "ie_anchor", "cro_name_search"}
# anchor_bvd is the IE entity used as seed (ie_anchor) or fallback
# (parent_bvd_first). CRO-name-search firms carry anchor_bvd=None
# until Task 9 fills it from the Orbis session results.
FIRMS = {
    "microsoft": ("Microsoft",        1, "parent_bvd_first", "US911144442",    "IE256796"),
    "alphabet":  ("Alphabet",         1, "ie_anchor",        "US611767919",    "IE657921"),
    "apple":     ("Apple",            1, "parent_bvd_first", "US942404110",    "IE076941"),
    "meta":      ("Meta",             1, "parent_bvd_first", "US201665019",    "IE462932"),
    "bytedance": ("ByteDance",        1, "ie_anchor",        "KYLEI1410238",   "IE635755"),
    "x_corp":    ("X Corp",           1, "ie_anchor",        "US412448293L",   "IE503351"),
    "pinterest": ("Pinterest",        1, "parent_bvd_first", "US263607129",    "IE536944"),
    "pdd":       ("PDD / Temu",       1, "cro_name_search",  None,             None),
    "roadget":   ("Roadget / SHEIN",  1, "ie_anchor",        "VG*L000000560991","IE699170"),
    "amazon":    ("Amazon",           0, "parent_bvd_first", "US911646860",    "IE390566"),
    "booking":   ("Booking Holdings", 0, "cro_name_search",  None,             None),
    "snap":      ("Snap",             0, "cro_name_search",  "US*110295700691",None),
    "alibaba":   ("Alibaba",          0, "cro_name_search",  "KY40368WB",      None),
}

IV1_CCY = "th USD"
IV_RULE = "standalone_sum_ie"   # uniform across all 13 firms
DV2_CCY = "EUR"
REPULL_TAG = "repull_2026-05-20"
```

---

### Task 1: Track 1 prep — directory + SESSION_CHECKLIST + IDs template + redirect

**Files:**
- Create: `data/ie/orbis/bigtech_repull_2026-05-20/README.md`
- Create: `data/ie/orbis/bigtech_repull_2026-05-20/SESSION_CHECKLIST.md`
- Create: `data/ie/orbis/bigtech_repull_2026-05-20/corpgroup/.gitkeep`
- Create: `data/ie/orbis/bigtech_repull_2026-05-20/financials/.gitkeep`
- Create: `data/ie/manual/bigtech_orbis_ids.csv` (header-only template)
- Create: `data/verification_repull_2026-05-18/big_tech/README.md` (redirect)

- [ ] **Step 1: Make the directory tree**

```bash
mkdir -p data/ie/orbis/bigtech_repull_2026-05-20/corpgroup \
         data/ie/orbis/bigtech_repull_2026-05-20/financials
touch data/ie/orbis/bigtech_repull_2026-05-20/corpgroup/.gitkeep \
      data/ie/orbis/bigtech_repull_2026-05-20/financials/.gitkeep
```

- [ ] **Step 2: Write the directory README**

`data/ie/orbis/bigtech_repull_2026-05-20/README.md`:

````markdown
# Big Tech IE Re-Pull (2026-05-20)

**Purpose:** Independent Orbis Europe re-pull for the 13 EU-designated Big
Tech firms in the dissertation's primary sample. Produces the IV1 (IE
turnover) and IV3 (IE employment) spine of `data/ie/processed/bigtech_panel.csv`.

- Session: `big tech panel` (Claude Code, Playwright MCP attached via CDP
  to Sarah's authenticated Trinity Orbis Europe session).
- Spec: `docs/superpowers/specs/2026-05-20-big-tech-panel-design.md`
- Plan: `docs/superpowers/plans/2026-05-20-big-tech-panel.md`
- Recipe: same as the May-18 controls verification —
  `data/verification_repull_2026-05-18/README.md` §"Per-firm browser recipe (validated)".

```
bigtech_repull_2026-05-20/
├── README.md             # this file
├── SESSION_CHECKLIST.md  # per-firm Orbis action checklist (Track 1)
├── corpgroup/            # 13 corp-group entity-set .xlsx exports
└── financials/           # 13 Yearly-history 2017–2026 financial .xlsx exports
```

**Seed strategy (3 classes; spec §2):**

- **Parent-BvD-first** (5 firms: Microsoft, Apple, Meta, Amazon, Pinterest):
  seed by parent BvD ID; fallback to IE anchor on 0-result.
- **IE-anchor** (4 firms: Alphabet, ByteDance, X Corp, Roadget/SHEIN):
  seed by IE entity BvD ID; walk up to GUO via corp-group view.
- **CRO-name-search-first** (4 firms: Booking, PDD, Snap, Alibaba): no
  IE entity in April baseline; identify anchor by CRO search before seeding.

**Outputs of this re-pull are read-only to `scripts/assemble_ie_bigtech_panel.py`.**
````

- [ ] **Step 3: Write the SESSION_CHECKLIST.md**

`data/ie/orbis/bigtech_repull_2026-05-20/SESSION_CHECKLIST.md`:

````markdown
# Big Tech Orbis Session Checklist (2026-05-20)

**Sequence:** Microsoft canary first (validates the recipe + the May-2026
Orbis-edition reproduces the April baseline for a "known good" firm). Then
the 4 IE-anchor firms (no parent-BvD attempt needed). Then the 4 remaining
parent-BvD-first firms. Then the 4 CRO-name-search firms (CRO lookup
happens at the start of each of those four).

**Per-firm protocol** (validated, `data/verification_repull_2026-05-18/README.md`
§"Per-firm browser recipe"):

1. `Companies/Search` → **Start again** (clear accumulated steps — critical).
2. `Search/By/BvDId` → paste the seed BvD from the table below → Search → OK.
3. `Companies/List` → click the company → report `seq/0`.
4. Click TOC `Corporate group` (10 levels default).
5. **Export A (entity set):** Export to Excel → name
   `bigtech_<firm>_<seed>_corpgroup_2026-05-20` → use the ownership template
   (Sub-Level, Sub-Name, Sub-BvDID, Sub-Country, Direct%, Total%).
6. **Export B (financial template):** from the same Corporate group view,
   re-export with the financial template selected (Operating revenue
   (Turnover) th USD + Number of employees, Yearly history 2017–2026,
   matching `data/ie/orbis/cohort_subsidiaries.csv` column headers).
   Name: `bigtech_<firm>_<seed>_financials_2026-05-20`.
7. `Companies/Exports` → wait for ready → Download both files → drop into
   `corpgroup/` and `financials/` respectively.
8. Record outcome below.

**Per-firm seed table:**

| # | Firm | Class | Seed BvD | Anchor (fallback) |
|---|---|---|---|---|
| 1 | Microsoft (canary) | parent-BvD-first | `US911144442` | `IE256796` |
| 2 | Alphabet | IE-anchor | `IE657921` | — |
| 3 | ByteDance | IE-anchor | `IE635755` | — |
| 4 | X Corp | IE-anchor | `IE503351` | — |
| 5 | Roadget / SHEIN | IE-anchor | `IE699170` | — |
| 6 | Apple | parent-BvD-first | `US942404110` | `IE076941` |
| 7 | Meta | parent-BvD-first | `US201665019` | `IE462932` |
| 8 | Amazon | parent-BvD-first | `US911646860` | `IE390566` |
| 9 | Pinterest | parent-BvD-first | `US263607129` | `IE536944` |
| 10 | Booking Holdings | CRO-search-first | (CRO TBD) | — |
| 11 | PDD / Temu | CRO-search-first | (CRO TBD; try "Whaleco") | — |
| 12 | Snap | CRO-search-first | (CRO TBD) | — |
| 13 | Alibaba | CRO-search-first | (CRO TBD) | — |

**Microsoft canary checkpoint (after firm #1):** compare the corp-group
export's IE-entity count and BvD IDs against the April baseline rows for
Microsoft in `data/eu/orbis/bigtech_eu_subsidiaries.csv`. Acceptable
difference: depth/scope (May-18 controls had +47 BOI, +6 Centric, +27 VIEC
extra IE entities — these were re-pull-additions, not contradictions). Stop
and diagnose if Microsoft re-pull *loses* an entity present in April or shows
a different GUO BvD.

**CRO-search firms (4):** before seeding, search CRO at
`https://search.cro.ie/company/CompanySearch.aspx` for the IE-domiciled
trading entity. Candidates: Whaleco Ireland (PDD/Temu), Booking.com B.V. IE
branch, Snap IE branch, Alibaba.com Ireland Limited. If no IE entity exists,
record the firm as "no IE entity" and skip Export A/B; the panel will carry
`iv1_ie_receipts = n.a.` and `iv3_ie_employment = n.a.` for that firm.

**Results log (fill in as you go):**

| # | Firm | Seed used | Corp-group .xlsx | Financials .xlsx | IE entity count | Notes |
|---|---|---|---|---|---|---|
| 1 | Microsoft | | | | | |
| 2 | Alphabet | | | | | |
| 3 | ByteDance | | | | | |
| 4 | X Corp | | | | | |
| 5 | Roadget / SHEIN | | | | | |
| 6 | Apple | | | | | |
| 7 | Meta | | | | | |
| 8 | Amazon | | | | | |
| 9 | Pinterest | | | | | |
| 10 | Booking | | | | | |
| 11 | PDD / Temu | | | | | |
| 12 | Snap | | | | | |
| 13 | Alibaba | | | | | |

**Restructure-event watch list** (record anything observed):
- Apple: State Aid CJEU September 2024 → expect changes vs IE076941
  / IE470672 / IE157192 / IE492405 (the four Cork-IE entities in the
  April baseline).
- ByteDance: 2023 European restructure → expect IE635755 may be
  successor / predecessor entity to one not in baseline.
- X Corp: post-Musk (October 2022) → expect baseline-recorded GUO
  `X.AI LLC US412448293L` may be replaced by a Twitter-named or
  xAI-Holdings-named GUO. Substantive Chapter B §4 finding if so.
- PDD/SHEIN: recent IE platform restructures — entity may exist now
  even if absent from April baseline.

When Track 1 is done, return to the CLI session and Track 2 finishes the build.
````

- [ ] **Step 4: Write the IDs CSV template (header-only)**

`data/ie/manual/bigtech_orbis_ids.csv` (header row only; rows added in Task 9 after Track 1 returns):

```csv
firm_id,firm_label,dpc_lsa_flag,seed_class,parent_bvd,anchor_bvd,guo_name,guo_bvd_id,guo_country_code,iv_rule,canonical_ie_bvds,restructure_notes,orbis_coverage_notes
```

- [ ] **Step 5: Write the redirect README**

`data/verification_repull_2026-05-18/big_tech/README.md`:

```markdown
# Big Tech re-pull — relocated

The Big Tech Orbis re-pull moved out of the May-18 verification frame and
into the IE-pivot collection frame on 2026-05-20.

**Current location:** `data/ie/orbis/bigtech_repull_2026-05-20/`

**Why:** the May-18 work was scoped as *verification* of the controls.
Big Tech is fresh *collection* (the April 2026 baseline at
`data/eu/orbis/bigtech_eu_subsidiaries.csv` has known coverage gaps for 6
parents), not verification of a prior pull, so it lives with the rest of
the IE-pivot data layer under `data/ie/`.

See `docs/superpowers/specs/2026-05-20-big-tech-panel-design.md` and the
parent `data/verification_repull_2026-05-18/README.md` for context.
```

- [ ] **Step 6: Commit**

```bash
git add data/ie/orbis/bigtech_repull_2026-05-20/ \
        data/ie/manual/bigtech_orbis_ids.csv \
        data/verification_repull_2026-05-18/big_tech/README.md
git commit -m "thesis: bigtech repull dir + SESSION_CHECKLIST + IDs template + redirect

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

### Task 2: Test fixtures — synthetic .xlsx files for TDD

Two synthetic .xlsx fixtures (corp-group + financials) for two firms (Microsoft as parent-BvD-first canary; Alphabet as IE-anchor canary). Small enough to commit; structured to mirror the real Orbis export layout.

**Files:**
- Create: `tests/fixtures/bigtech/microsoft_corpgroup.xlsx`
- Create: `tests/fixtures/bigtech/alphabet_corpgroup.xlsx`
- Create: `tests/fixtures/bigtech/microsoft_financials.xlsx`
- Create: `tests/fixtures/bigtech/alphabet_financials.xlsx`
- Create: `tests/fixtures/bigtech/build_fixtures.py` (script that builds the .xlsx files; checked into the repo for reproducibility)

- [ ] **Step 1: Write `tests/fixtures/bigtech/build_fixtures.py`**

```python
"""Build synthetic Orbis-format .xlsx fixtures for TDD of the Big Tech
panel scripts. Mirrors the export layout from
data/verification_repull_2026-05-18/controls/verify_*.xlsx (corp-group)
and data/ie/orbis/cohort_subsidiaries.csv (financial template).
"""
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent

# ---- corp-group fixtures -------------------------------------------------

# Row layout per scripts/build_controls_combined.py (data starts at row 3):
# 0 GUO-Name 1 GUO-BvDID 2 GUO-Country
# 3 Sub-Level 4 Sub-Name 5 Sub-BvDID 6 Sub-Country 7 Direct% 8 Total%
# 9 Source 10 Date

CORPGROUP_HEADERS_ROW1 = [
    "GUO Name", "GUO BvD ID", "GUO Country",
    "Sub Level", "Sub Name", "Sub BvD ID", "Sub Country",
    "Sub Direct %", "Sub Total %", "Source", "Date",
]


def write_corpgroup(path: Path, guo_name, guo_bvd, guo_country, rows):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Corporate group"
    ws.append(CORPGROUP_HEADERS_ROW1)             # row 1: headers
    ws.append([""] * len(CORPGROUP_HEADERS_ROW1)) # row 2: blank
    for r in rows:
        ws.append([
            guo_name, guo_bvd, guo_country,
            r["level"], r["name"], r["bvd"], r["country"],
            r["direct"], r["total"], r.get("source", ""),
            r.get("date", "2026-05-20"),
        ])
    wb.save(path)


# Microsoft: parent-BvD-first; corp-group has 2 IE entities
write_corpgroup(
    HERE / "microsoft_corpgroup.xlsx",
    "MICROSOFT CORPORATION", "US911144442", "US",
    [
        {"level": "1", "name": "MICROSOFT IRELAND OPERATIONS LIMITED",
         "bvd": "IE256796", "country": "IE",
         "direct": "100.00", "total": "100.00"},
        {"level": "1", "name": "LINKEDIN IRELAND UNLIMITED COMPANY",
         "bvd": "IE477441", "country": "IE",
         "direct": "100.00", "total": "100.00"},
        # one non-IE row to test the country filter
        {"level": "1", "name": "MICROSOFT DEUTSCHLAND GMBH",
         "bvd": "DE8330001687", "country": "DE",
         "direct": "100.00", "total": "100.00"},
        # one IE row with Total% = n.a. + Direct% > 50 (edge_na_dir)
        {"level": "2", "name": "TELEKINESYS RESEARCH LIMITED",
         "bvd": "IE290284", "country": "IE",
         "direct": "100.00", "total": "n.a."},
    ],
)

# Alphabet: IE-anchor seed (IE657921), so the GUO column shows Alphabet US
# but walked up from the IE entity. We mirror that here.
write_corpgroup(
    HERE / "alphabet_corpgroup.xlsx",
    "ALPHABET INC.", "US611767919", "US",
    [
        {"level": "1", "name": "GOOGLE EMEA UNLIMITED COMPANY",
         "bvd": "IE657921", "country": "IE",
         "direct": "100.00", "total": "WO"},   # tests wholly_owned branch
        # a sub-50 row to confirm exclusion
        {"level": "2", "name": "SOME JOINT VENTURE IRELAND",
         "bvd": "IE999999", "country": "IE",
         "direct": "50.00", "total": "50.00"},
    ],
)


# ---- financial template fixtures -----------------------------------------

# Schema mirrors data/ie/orbis/cohort_subsidiaries.csv column headers:
#   "Company name Latin alphabet", "BvD ID number", "Country ISO code",
#   "Operating revenue (Turnover) th USD 2018", ..., "th USD 2025",
#   "Number of employees 2018", ..., "Number of employees 2025"
# For the fixture we just need 2018 + 2019 + 2020 to validate parsing.

def write_financials(path: Path, rows):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Companies"
    headers = ["Company name Latin alphabet", "BvD ID number",
               "Country ISO code"]
    for y in (2018, 2019, 2020):
        headers.append(f"Operating revenue (Turnover) th USD {y}")
    for y in (2018, 2019, 2020):
        headers.append(f"Number of employees {y}")
    ws.append(headers)
    for r in rows:
        ws.append([
            r["name"], r["bvd"], r["country"],
            r.get("rev_2018", ""), r.get("rev_2019", ""),
            r.get("rev_2020", ""),
            r.get("emp_2018", ""), r.get("emp_2019", ""),
            r.get("emp_2020", ""),
        ])
    wb.save(path)


write_financials(
    HERE / "microsoft_financials.xlsx",
    [
        {"name": "MICROSOFT IRELAND OPERATIONS LIMITED", "bvd": "IE256796",
         "country": "IE",
         "rev_2018": "75,000,000", "rev_2019": "77,500,000",
         "rev_2020": "79,817,000",
         "emp_2018": "2,500", "emp_2019": "2,700", "emp_2020": "2,808"},
        {"name": "LINKEDIN IRELAND UNLIMITED COMPANY", "bvd": "IE477441",
         "country": "IE",
         "rev_2018": "5,000,000", "rev_2019": "7,000,000",
         "rev_2020": "8,931,000",
         "emp_2018": "1,500", "emp_2019": "1,800", "emp_2020": "2,135"},
        # non-IE row: should be filtered out by IE-only IV rule
        {"name": "MICROSOFT DEUTSCHLAND GMBH", "bvd": "DE8330001687",
         "country": "DE",
         "rev_2018": "9,000,000", "rev_2019": "9,011,000",
         "rev_2020": "9,023,000",
         "emp_2018": "2,853", "emp_2019": "2,853", "emp_2020": "2,853"},
    ],
)

write_financials(
    HERE / "alphabet_financials.xlsx",
    [
        {"name": "GOOGLE EMEA UNLIMITED COMPANY", "bvd": "IE657921",
         "country": "IE",
         "rev_2018": "n.a.", "rev_2019": "n.a.", "rev_2020": "n.a.",
         # n.a. all the way down — tests the n.a.-handling path
         "emp_2018": "n.a.", "emp_2019": "n.a.", "emp_2020": "n.a."},
    ],
)

print(f"Wrote 4 fixture .xlsx files in {HERE}")
```

- [ ] **Step 2: Run the fixture builder**

```bash
cd ~/Github/research/ASDS_thesis && \
source ~/Github/python3.12-venv/bin/activate && \
python tests/fixtures/bigtech/build_fixtures.py
```

Expected: `Wrote 4 fixture .xlsx files in .../tests/fixtures/bigtech`. Confirm 4 .xlsx files exist:

```bash
ls tests/fixtures/bigtech/
```

Expected: `alphabet_corpgroup.xlsx  alphabet_financials.xlsx  build_fixtures.py  microsoft_corpgroup.xlsx  microsoft_financials.xlsx`

- [ ] **Step 3: Commit**

```bash
git add tests/fixtures/bigtech/
git commit -m "thesis: synthetic Orbis-format fixtures for Big Tech panel TDD

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

### Task 3: Scaffold — `build_bigtech_combined.py` + tests against fixtures

**Files:**
- Create: `scripts/build_bigtech_combined.py`
- Create: `tests/test_build_bigtech_combined.py`

- [ ] **Step 1: Write the failing test**

`tests/test_build_bigtech_combined.py`:

```python
import csv
from pathlib import Path

import build_bigtech_combined as m

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "bigtech"


def test_classify_branches():
    assert m.classify("75.00", "75.00") == ("numeric_gt50", True)
    assert m.classify("WO", "-") == ("wholly_owned", True)
    assert m.classify("n.a.", "100.00") == ("edge_na_dir", False)
    assert m.classify("50.00", "50.00") == ("excluded", False)
    assert m.classify("", "") == ("excluded", False)


def test_seed_from_filename():
    # bigtech_<firm>_<seed>_corpgroup_2026-05-20.xlsx
    fn = "bigtech_microsoft_US911144442_corpgroup_2026-05-20.xlsx"
    firm_id, seed = m.seed_from_filename(fn)
    assert firm_id == "microsoft"
    assert seed == "US911144442"
    fn2 = "bigtech_alphabet_IE657921_corpgroup_2026-05-20.xlsx"
    firm_id, seed = m.seed_from_filename(fn2)
    assert firm_id == "alphabet"
    assert seed == "IE657921"


def test_build_from_fixtures(tmp_path):
    # Stage the fixtures as if they were Track-1 outputs.
    corp = tmp_path / "corpgroup"
    corp.mkdir()
    import shutil
    shutil.copy(FIXTURES / "microsoft_corpgroup.xlsx",
                corp / "bigtech_microsoft_US911144442_corpgroup_2026-05-20.xlsx")
    shutil.copy(FIXTURES / "alphabet_corpgroup.xlsx",
                corp / "bigtech_alphabet_IE657921_corpgroup_2026-05-20.xlsx")
    out = tmp_path / "bigtech_combined.csv"
    m.build_combined(corp, out)

    with open(out) as fh:
        rows = list(csv.DictReader(fh))

    # Microsoft: 2 IE entities pass (IE256796 numeric_gt50,
    # IE477441 numeric_gt50); IE290284 edge_na_dir is flagged not kept.
    # Alphabet: 1 IE entity passes (IE657921 wholly_owned); IE999999 = 50.00 excluded.
    keep = [r for r in rows
            if r["is_ie"] == "True"
            and r["filter_class"] in {"numeric_gt50", "wholly_owned"}]
    bvds = {r["bvd_id"] for r in keep}
    assert bvds == {"IE256796", "IE477441", "IE657921"}

    # edge_na_dir flagged separately (not dropped, not kept)
    edge = [r for r in rows
            if r["is_ie"] == "True" and r["filter_class"] == "edge_na_dir"]
    assert {r["bvd_id"] for r in edge} == {"IE290284"}

    # firm_id column populated correctly
    assert {r["firm_id"] for r in keep} == {"microsoft", "alphabet"}
```

- [ ] **Step 2: Run it, expect failure**

```bash
python -m pytest tests/test_build_bigtech_combined.py -q
```

Expected: FAIL — `ModuleNotFoundError: No module named 'build_bigtech_combined'`

- [ ] **Step 3: Implement `build_bigtech_combined.py`**

`scripts/build_bigtech_combined.py`:

```python
#!/usr/bin/env python3
"""Build bigtech_combined.csv from per-firm Orbis corp-group .xlsx exports.

Mirrors scripts/build_controls_combined.py (May-18 verification recipe).
Reads data/ie/orbis/bigtech_repull_2026-05-20/corpgroup/*.xlsx, applies the
verification filter (Country ISO = IE AND Total % > 50.00, plus
wholly_owned (WO); edge_na_dir flagged separately), emits a unified
entity/BvD/ownership table.

Filter classes (stop-and-verify; nothing silently dropped):
  numeric_gt50  Total% is numeric and > 50.00            -> KEEP
  wholly_owned  Total% == 'WO' (= 100%)                  -> KEEP
  edge_na_dir   Total% is n.a./blank but Direct% > 50    -> FLAG (kept in CSV,
                                                            not in default-keep)
  excluded      Total% numeric <= 50.00, or otherwise    -> EXCLUDE
"""
import csv
import glob
import os
import re
from pathlib import Path

import openpyxl

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DIR = (REPO_ROOT / "data" / "ie" / "orbis"
               / "bigtech_repull_2026-05-20" / "corpgroup")
DEFAULT_OUT = DEFAULT_DIR.parent / "bigtech_combined.csv"

# firm_id slug used in spec/plan FIRMS table
FIRM_ORDER = [
    "microsoft", "alphabet", "apple", "meta", "bytedance", "x_corp",
    "pinterest", "pdd", "roadget", "amazon", "booking", "snap", "alibaba",
]

# corp-group export column layout (0-based) after the 2 header rows:
# 0 GUO-Name 1 GUO-BvDID 2 GUO-Country
# 3 Sub-Level 4 Sub-Name 5 Sub-BvDID 6 Sub-Country 7 Direct% 8 Total%
# 9 Source 10 Date

FNAME_RE = re.compile(r"^bigtech_(?P<firm>[a-z_]+)_(?P<seed>[A-Za-z0-9*]+)"
                      r"_corpgroup_2026-05-20\.xlsx$")


def num(v):
    if v is None:
        return None
    s = str(v).strip().replace(",", "")
    try:
        return float(s)
    except ValueError:
        return None


def classify(total_raw, direct_raw):
    t = (str(total_raw).strip() if total_raw is not None else "")
    d = (str(direct_raw).strip() if direct_raw is not None else "")
    tn = num(total_raw)
    dn = num(direct_raw)
    if tn is not None and tn > 50.00:
        return "numeric_gt50", True
    if t.upper() == "WO":
        return "wholly_owned", True
    if (tn is None or t in ("", "n.a.")) and (
        (dn is not None and dn > 50.00) or d.upper() == "WO"
    ):
        return "edge_na_dir", False
    return "excluded", False


def seed_from_filename(fn):
    m = FNAME_RE.match(os.path.basename(fn))
    if not m:
        return None, None
    return m.group("firm"), m.group("seed")


def build_combined(corp_dir: Path, out_csv: Path) -> None:
    rows = []
    for f in sorted(glob.glob(str(corp_dir / "bigtech_*_corpgroup_*.xlsx"))):
        firm_id, seed = seed_from_filename(f)
        if firm_id is None:
            continue
        wb = openpyxl.load_workbook(f, data_only=True)
        ws = wb[wb.sheetnames[-1]]
        data = [r for r in list(ws.iter_rows(values_only=True))[2:]
                if any(c is not None for c in r)]
        if not data:
            continue
        guo_name, guo_bvd, guo_country = data[0][0], data[0][1], data[0][2]
        # GUO row itself
        rows.append({
            "firm_id": firm_id, "seed_bvdid": seed, "role": "GUO",
            "level": "0", "name": guo_name, "bvd_id": guo_bvd,
            "sub_country": guo_country, "direct_pct": "", "total_pct": "",
            "source": "", "date": "",
            "guo_name": guo_name, "guo_bvdid": guo_bvd,
            "guo_country": guo_country,
            "filter_class": "guo", "is_ie": str(guo_country == "IE"),
            "source_file": os.path.basename(f),
        })
        for r in data:
            sub_country = (str(r[6]).strip() if len(r) > 6 and r[6] is not None
                           else "")
            cls, _keep = classify(r[8] if len(r) > 8 else None,
                                  r[7] if len(r) > 7 else None)
            rows.append({
                "firm_id": firm_id, "seed_bvdid": seed, "role": "subsidiary",
                "level": r[3], "name": r[4], "bvd_id": r[5],
                "sub_country": sub_country,
                "direct_pct": r[7] if len(r) > 7 else "",
                "total_pct": r[8] if len(r) > 8 else "",
                "source": r[9] if len(r) > 9 else "",
                "date": r[10] if len(r) > 10 else "",
                "guo_name": guo_name, "guo_bvdid": guo_bvd,
                "guo_country": guo_country,
                "filter_class": cls,
                "is_ie": str(sub_country == "IE"),
                "source_file": os.path.basename(f),
            })

    cols = ["firm_id", "seed_bvdid", "role", "level", "name", "bvd_id",
            "sub_country", "direct_pct", "total_pct", "source", "date",
            "guo_name", "guo_bvdid", "guo_country", "filter_class",
            "is_ie", "source_file"]
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with open(out_csv, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {out_csv}  ({len(rows)} rows)")

    KEEP = {"numeric_gt50", "wholly_owned"}
    for fid in FIRM_ORDER:
        fr = [r for r in rows if r["firm_id"] == fid]
        if not fr:
            continue
        guo = next((r for r in fr if r["role"] == "GUO"), None)
        ie_keep = [r for r in fr if r["is_ie"] == "True"
                   and r["filter_class"] in KEEP]
        ie_edge = [r for r in fr if r["is_ie"] == "True"
                   and r["filter_class"] == "edge_na_dir"]
        print(f"### {fid}")
        if guo:
            print(f"  GUO: {guo['name']} [{guo['bvd_id']}] "
                  f"({guo['guo_country']})")
        print(f"  IE entities kept (Total% >50 or WO): {len(ie_keep)}")
        for r in ie_keep:
            print(f"    {r['bvd_id']:<14} {str(r['name'])[:48]:<48}  "
                  f"L{r['level']}  D={r['direct_pct']} T={r['total_pct']}")
        if ie_edge:
            print(f"  -- EDGE (Total%=n.a., Direct%>50) — "
                  f"NEEDS DECISION: {len(ie_edge)}")
            for r in ie_edge:
                print(f"    {r['bvd_id']:<14} {str(r['name'])[:48]:<48}  "
                      f"L{r['level']}  D={r['direct_pct']} T={r['total_pct']}")
        print()


def main() -> None:
    build_combined(DEFAULT_DIR, DEFAULT_OUT)


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run the test, expect pass**

```bash
python -m pytest tests/test_build_bigtech_combined.py -q
```

Expected: PASS (3 passed)

- [ ] **Step 5: Commit**

```bash
git add scripts/build_bigtech_combined.py tests/test_build_bigtech_combined.py
git commit -m "thesis: build_bigtech_combined.py + TDD against synthetic fixtures

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

### Task 4: `diff_bigtech_vs_baseline.py` — DISCREPANCY_REPORT vs April 2026

The April 2026 baseline at `data/eu/orbis/bigtech_eu_subsidiaries.csv` has different column names than the cohort's `cohort_subsidiaries.csv` (`company_group, guo_bvd_id, subsidiary_bvd_id, country_code, total_pct`). The diff joins on exact BvD ID per firm.

**Files:**
- Create: `scripts/diff_bigtech_vs_baseline.py`
- Create: `tests/test_diff_bigtech_vs_baseline.py`

- [ ] **Step 1: Write the failing test**

`tests/test_diff_bigtech_vs_baseline.py`:

```python
import csv
from pathlib import Path

import diff_bigtech_vs_baseline as m

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "bigtech"


def _stage_combined(tmp_path):
    """Build a combined.csv equivalent to running build_bigtech_combined."""
    out = tmp_path / "bigtech_combined.csv"
    cols = ["firm_id", "seed_bvdid", "role", "level", "name", "bvd_id",
            "sub_country", "direct_pct", "total_pct", "source", "date",
            "guo_name", "guo_bvdid", "guo_country", "filter_class", "is_ie",
            "source_file"]
    rows = [
        # Microsoft: 2 IE entities pass
        {"firm_id": "microsoft", "seed_bvdid": "US911144442",
         "role": "subsidiary", "level": "1",
         "name": "MICROSOFT IRELAND OPERATIONS LIMITED",
         "bvd_id": "IE256796", "sub_country": "IE",
         "direct_pct": "100.00", "total_pct": "100.00",
         "guo_bvdid": "US911144442",
         "filter_class": "numeric_gt50", "is_ie": "True",
         "guo_name": "MICROSOFT", "guo_country": "US",
         "source": "", "date": "", "source_file": "fixture"},
        {"firm_id": "microsoft", "seed_bvdid": "US911144442",
         "role": "subsidiary", "level": "1",
         "name": "LINKEDIN IRELAND UNLIMITED COMPANY",
         "bvd_id": "IE477441", "sub_country": "IE",
         "direct_pct": "100.00", "total_pct": "100.00",
         "guo_bvdid": "US911144442",
         "filter_class": "numeric_gt50", "is_ie": "True",
         "guo_name": "MICROSOFT", "guo_country": "US",
         "source": "", "date": "", "source_file": "fixture"},
    ]
    with open(out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    return out


def _stage_baseline(tmp_path):
    """Minimal April-baseline CSV — same schema as bigtech_eu_subsidiaries.csv."""
    out = tmp_path / "bigtech_eu_subsidiaries.csv"
    cols = ["company_group", "guo_name", "guo_bvd_id", "subsidiary_name",
            "subsidiary_bvd_id", "country_code", "city", "nace_code",
            "nace_description", "direct_pct", "total_pct", "sub_status",
            "sub_revenue_m_usd", "sub_total_assets_m_usd", "sub_employees"]
    rows = [
        # Microsoft baseline: includes IE256796 (matched) and one
        # baseline-only entity to test the diff
        {"company_group": "Microsoft", "guo_bvd_id": "US911144442",
         "subsidiary_name": "MICROSOFT IRELAND OPERATIONS LIMITED",
         "subsidiary_bvd_id": "IE256796", "country_code": "IE",
         "total_pct": "100.00",
         "guo_name": "MICROSOFT", "city": "", "nace_code": "",
         "nace_description": "", "direct_pct": "100.00", "sub_status": "",
         "sub_revenue_m_usd": "", "sub_total_assets_m_usd": "",
         "sub_employees": ""},
        {"company_group": "Microsoft", "guo_bvd_id": "US911144442",
         "subsidiary_name": "MICROSOFT IRELAND PAYMENT SERVICES LIMITED",
         "subsidiary_bvd_id": "IE775709", "country_code": "IE",
         "total_pct": "100.00",
         "guo_name": "MICROSOFT", "city": "", "nace_code": "",
         "nace_description": "", "direct_pct": "100.00", "sub_status": "",
         "sub_revenue_m_usd": "", "sub_total_assets_m_usd": "",
         "sub_employees": ""},
    ]
    with open(out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    return out


def test_diff_reports_baseline_only_and_repull_only(tmp_path):
    combined = _stage_combined(tmp_path)
    baseline = _stage_baseline(tmp_path)
    out_md = tmp_path / "DISCREPANCY_REPORT.md"
    counts = m.build_report(combined, baseline, out_md)
    # Microsoft: repull has IE256796, IE477441; baseline has IE256796, IE775709.
    # in_both = {IE256796}; repull_only = {IE477441}; baseline_only = {IE775709}.
    assert counts["microsoft"]["in_both"] == 1
    assert counts["microsoft"]["repull_only"] == 1
    assert counts["microsoft"]["baseline_only"] == 1
    body = out_md.read_text()
    assert "Microsoft" in body
    assert "IE256796" in body
    assert "IE775709" in body
    assert "IE477441" in body
```

- [ ] **Step 2: Run it, expect failure**

```bash
python -m pytest tests/test_diff_bigtech_vs_baseline.py -q
```

Expected: FAIL — `ModuleNotFoundError: No module named 'diff_bigtech_vs_baseline'`

- [ ] **Step 3: Implement `diff_bigtech_vs_baseline.py`**

`scripts/diff_bigtech_vs_baseline.py`:

```python
#!/usr/bin/env python3
"""Diff the fresh Big Tech re-pull's IE entity sets vs the April 2026
baseline (data/eu/orbis/bigtech_eu_subsidiaries.csv).

Decisions in force (Sarah, 2026-05-20):
  * edge_na_dir kept (same as May-18 controls verification).
  * Verified set deduplicated to unique BvD ID (shallowest level kept).
  * The April baseline is read-only; entities appearing only there are
    candidate restructure events (Apple State Aid, ByteDance 2023, etc.).

Output: data/ie/orbis/bigtech_repull_2026-05-20/DISCREPANCY_REPORT.md
"""
import csv
from collections import defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_COMBINED = (REPO_ROOT / "data" / "ie" / "orbis"
                    / "bigtech_repull_2026-05-20" / "bigtech_combined.csv")
DEFAULT_BASELINE = (REPO_ROOT / "data" / "eu" / "orbis"
                    / "bigtech_eu_subsidiaries.csv")
DEFAULT_OUT = DEFAULT_COMBINED.parent / "DISCREPANCY_REPORT.md"

KEEP_CLASSES = {"numeric_gt50", "wholly_owned", "edge_na_dir"}

# baseline company_group -> firm_id used in the spec/plan FIRMS table
BASELINE_FIRM_MAP = {
    "Microsoft": "microsoft", "Alphabet": "alphabet", "Apple": "apple",
    "Meta": "meta", "ByteDance": "bytedance", "X Corp": "x_corp",
    "Pinterest": "pinterest", "PDD Holdings": "pdd",
    "Roadget": "roadget", "Shein": "roadget",   # baseline uses "Shein"
    "Amazon": "amazon", "Booking Holdings": "booking",
    "Snap": "snap", "Alibaba": "alibaba",
}

FIRM_LABEL = {
    "microsoft": "Microsoft", "alphabet": "Alphabet", "apple": "Apple",
    "meta": "Meta", "bytedance": "ByteDance", "x_corp": "X Corp",
    "pinterest": "Pinterest", "pdd": "PDD / Temu",
    "roadget": "Roadget / SHEIN", "amazon": "Amazon",
    "booking": "Booking Holdings", "snap": "Snap", "alibaba": "Alibaba",
}


def _level_depth(lv):
    s = str(lv)
    return s.count(".") + (0 if s in ("0", "") else 1)


def load_repull(combined_csv: Path):
    """firm_id -> {bvd: row} deduped IE-only entities passing KEEP_CLASSES."""
    per = defaultdict(dict)
    names = {}
    with open(combined_csv, newline="") as fh:
        for r in csv.DictReader(fh):
            bvd = (r["bvd_id"] or "").strip()
            if not bvd:
                continue
            keep = (r["is_ie"] == "True"
                    and r["filter_class"] in KEEP_CLASSES) or (
                r["role"] == "GUO" and r["guo_country"] == "IE")
            if not keep:
                continue
            names[bvd] = r["name"]
            cur = per[r["firm_id"]].get(bvd)
            if cur is None or _level_depth(r["level"]) < _level_depth(
                    cur["level"]):
                per[r["firm_id"]][bvd] = r
    return per, names


def load_baseline(baseline_csv: Path):
    """firm_id -> {bvd: name}; IE rows only."""
    per = defaultdict(dict)
    with open(baseline_csv, newline="") as fh:
        for r in csv.DictReader(fh):
            if r.get("country_code", "").strip() != "IE":
                continue
            bvd = (r.get("subsidiary_bvd_id") or "").strip()
            if not bvd:
                continue
            firm_id = BASELINE_FIRM_MAP.get(r.get("company_group", ""))
            if firm_id is None:
                continue
            per[firm_id][bvd] = r.get("subsidiary_name", "")
    return per


def build_report(combined_csv: Path, baseline_csv: Path,
                 out_md: Path) -> dict:
    """Write the DISCREPANCY_REPORT.md and return per-firm counts."""
    rep, vnames = load_repull(combined_csv)
    base = load_baseline(baseline_csv)
    firms = list(FIRM_LABEL)

    counts: dict = {}
    L = []
    w = L.append
    w("# Big Tech Re-Pull — Discrepancy Report vs April 2026 Baseline")
    w("")
    w("**Date:** 2026-05-20  ·  **Re-pull dir:** "
      "`data/ie/orbis/bigtech_repull_2026-05-20/`  ·  "
      "**Baseline:** `data/eu/orbis/bigtech_eu_subsidiaries.csv`")
    w("")
    w("**Method:** each firm seeded per spec §2 seed strategy; corp-group "
      "custom Excel export (10 levels); filter `country_iso = IE AND "
      "total_pct > 50.00`, plus `wholly_owned` (WO) and `edge_na_dir` "
      "(Total% n.a., Direct% > 50). Verified set deduplicated to unique BvD "
      "ID (shallowest level kept).")
    w("")
    w("**Join key:** exact BvD ID. No name-similarity inference.")
    w("")
    w("**Entries listed under *baseline-only* are candidate restructure / "
      "deregistration events (Apple State Aid 2024, ByteDance 2023, X Corp "
      "post-Musk, PDD / SHEIN platform changes). Substantive Chapter B §4 "
      "material; should be cross-checked against CRO filings.")
    w("")

    for fid in firms:
        rset = set(rep.get(fid, {}))
        bset = set(base.get(fid, {}))
        in_both = sorted(rset & bset)
        repull_only = sorted(rset - bset)
        baseline_only = sorted(bset - rset)
        counts[fid] = {
            "in_both": len(in_both),
            "repull_only": len(repull_only),
            "baseline_only": len(baseline_only),
        }
        w(f"## {FIRM_LABEL[fid]}")
        w("")
        w(f"- Re-pull IE entities (unique BvD): **{len(rset)}**")
        w(f"- Baseline IE entities: **{len(bset)}**")
        w(f"- In both: **{len(in_both)}**")
        w(f"- Re-pull-only: **{len(repull_only)}**")
        w(f"- Baseline-only: **{len(baseline_only)}**")
        w("")
        if in_both:
            w("**Matched:**")
            for b in in_both:
                w(f"- `{b}`  {vnames.get(b, base[fid].get(b, ''))}")
            w("")
        if repull_only:
            w(f"**Re-pull-only ({len(repull_only)}) — newly surfaced or "
              "post-baseline incorporations:**")
            for b in repull_only:
                r = rep[fid][b]
                w(f"- `{b}`  {vnames.get(b, '')}  "
                  f"(L{r['level']}, D={r['direct_pct']} T={r['total_pct']}, "
                  f"{r['filter_class']})")
            w("")
        if baseline_only:
            w(f"**Baseline-only ({len(baseline_only)}) — candidate "
              "restructure / deregistration:**")
            for b in baseline_only:
                w(f"- `{b}`  {base[fid].get(b, '')}")
            w("")

    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text("\n".join(L) + "\n")
    print(f"Wrote {out_md}")
    return counts


def main() -> None:
    build_report(DEFAULT_COMBINED, DEFAULT_BASELINE, DEFAULT_OUT)


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run the test, expect pass**

```bash
python -m pytest tests/test_diff_bigtech_vs_baseline.py -q
```

Expected: PASS (1 passed)

- [ ] **Step 5: Commit**

```bash
git add scripts/diff_bigtech_vs_baseline.py tests/test_diff_bigtech_vs_baseline.py
git commit -m "thesis: diff_bigtech_vs_baseline.py — DISCREPANCY_REPORT vs April 2026

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

### Task 5: Scaffold `assemble_ie_bigtech_panel.py` — constants + Orbis financial helpers

**Files:**
- Create: `scripts/assemble_ie_bigtech_panel.py`
- Create: `tests/test_assemble_ie_bigtech_panel.py`

- [ ] **Step 1: Write the failing test**

`tests/test_assemble_ie_bigtech_panel.py`:

```python
from pathlib import Path

import assemble_ie_bigtech_panel as m

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "bigtech"


def test_constants_shapes():
    assert m.YEARS == list(range(2018, 2026))
    assert set(m.FIRMS) == {
        "microsoft", "alphabet", "apple", "meta", "bytedance", "x_corp",
        "pinterest", "pdd", "roadget", "amazon", "booking", "snap",
        "alibaba",
    }
    # LSA partition: 9 IE-LSA + 4 non-IE-LSA
    lsa = sum(1 for v in m.FIRMS.values() if v[1] == 1)
    assert lsa == 9
    assert m.IV1_CCY == "th USD"
    assert m.IV_RULE == "standalone_sum_ie"


def test_num_parser():
    assert m._num("3,290,732") == 3290732.0
    assert m._num("n.a.") is None
    assert m._num(None) is None
    assert m._num("") is None


def test_load_entity_financials_from_fixture():
    f = FIXTURES / "microsoft_financials.xlsx"
    rows = m._load_entity_financials_xlsx(f)
    # 3 entities × {turnover, employees} per year
    assert {"IE256796", "IE477441", "DE8330001687"} == set(rows)
    s = rows["IE256796"]
    assert s["turnover"][2018] == 75000000.0
    assert s["turnover"][2020] == 79817000.0
    assert s["employees"][2020] == 2808.0
    assert s["country"] == "IE"
```

- [ ] **Step 2: Run it, expect failure**

```bash
python -m pytest tests/test_assemble_ie_bigtech_panel.py -q
```

Expected: FAIL — `ModuleNotFoundError: No module named 'assemble_ie_bigtech_panel'`

- [ ] **Step 3: Write the script — constants + Orbis financial loader**

`scripts/assemble_ie_bigtech_panel.py`:

```python
"""Assemble the 13-firm Big Tech panel (firm × year, 2018–2025 = 104 rows).

Spec: docs/superpowers/specs/2026-05-20-big-tech-panel-design.md
Plan: docs/superpowers/plans/2026-05-20-big-tech-panel.md

Sources (all read-only):
- data/ie/orbis/bigtech_repull_2026-05-20/financials/*.xlsx  (IV1/IV3)
- data/ie/manual/bigtech_orbis_ids.csv                       (canonical IE-entity sets per firm)
- data/eu/enforcement/enforcement_tracker.csv                (DV1/DV2 — separate Stage-14 join, pending here)

Output: data/ie/processed/bigtech_panel.csv

Currencies held as-found: IV1 in 'th USD' (no conversion this pass).
Uniform IV rule across all 13 firms: standalone_sum_ie.
"""
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA = BASE_DIR / "data"
REPULL_DIR = DATA / "ie" / "orbis" / "bigtech_repull_2026-05-20"
FIN_DIR = REPULL_DIR / "financials"
IDS_CSV = DATA / "ie" / "manual" / "bigtech_orbis_ids.csv"
OUT_DIR = DATA / "ie" / "processed"
OUT_CSV = OUT_DIR / "bigtech_panel.csv"

YEARS = list(range(2018, 2026))

# firm_id -> (label, dpc_lsa_flag, class, parent_bvd, anchor_bvd)
FIRMS = {
    "microsoft": ("Microsoft",        1, "parent_bvd_first", "US911144442",     "IE256796"),
    "alphabet":  ("Alphabet",         1, "ie_anchor",        "US611767919",     "IE657921"),
    "apple":     ("Apple",            1, "parent_bvd_first", "US942404110",     "IE076941"),
    "meta":      ("Meta",             1, "parent_bvd_first", "US201665019",     "IE462932"),
    "bytedance": ("ByteDance",        1, "ie_anchor",        "KYLEI1410238",    "IE635755"),
    "x_corp":    ("X Corp",           1, "ie_anchor",        "US412448293L",    "IE503351"),
    "pinterest": ("Pinterest",        1, "parent_bvd_first", "US263607129",     "IE536944"),
    "pdd":       ("PDD / Temu",       1, "cro_name_search",  None,              None),
    "roadget":   ("Roadget / SHEIN",  1, "ie_anchor",        "VG*L000000560991","IE699170"),
    "amazon":    ("Amazon",           0, "parent_bvd_first", "US911646860",     "IE390566"),
    "booking":   ("Booking Holdings", 0, "cro_name_search",  None,              None),
    "snap":      ("Snap",             0, "cro_name_search",  "US*110295700691", None),
    "alibaba":   ("Alibaba",          0, "cro_name_search",  "KY40368WB",       None),
}

IV1_CCY = "th USD"
IV_RULE = "standalone_sum_ie"
DV2_CCY = "EUR"
REPULL_TAG = "repull_2026-05-20"

# fixed column order for the financial template — column header substrings
TURNOVER_PREFIX = "Operating revenue (Turnover) th USD"
EMPLOYEES_PREFIX = "Number of employees"


def _num(v):
    if v is None:
        return None
    s = str(v).strip().replace(",", "")
    if s in ("", "n.a.", "nan", "NaN"):
        return None
    try:
        return float(s)
    except ValueError:
        return None


def _load_entity_financials_xlsx(path: Path) -> dict:
    """Read one financial-template .xlsx, return:
       {bvd: {'name':..,'country':..,'turnover':{year:..},'employees':{year:..}}}.

    Header row 1 carries column names; data starts row 2.
    Expects 'Company name Latin alphabet', 'BvD ID number',
    'Country ISO code', then per-year turnover + employee columns.
    """
    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb[wb.sheetnames[0]]
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return {}
    header = [str(c).strip() if c is not None else "" for c in rows[0]]
    # locate the fixed columns
    try:
        i_name = header.index("Company name Latin alphabet")
        i_bvd = header.index("BvD ID number")
        i_country = header.index("Country ISO code")
    except ValueError as e:
        raise ValueError(f"Missing required column in {path.name}: {e}")
    # locate per-year turnover + employee columns
    turn_cols = {}
    emp_cols = {}
    for idx, h in enumerate(header):
        if h.startswith(TURNOVER_PREFIX):
            # parse trailing year
            try:
                y = int(h.split()[-1])
                turn_cols[y] = idx
            except (ValueError, IndexError):
                pass
        elif h.startswith(EMPLOYEES_PREFIX):
            try:
                y = int(h.split()[-1])
                emp_cols[y] = idx
            except (ValueError, IndexError):
                pass

    out: dict = {}
    for r in rows[1:]:
        if r is None or all(c is None for c in r):
            continue
        bvd = (str(r[i_bvd]).strip() if r[i_bvd] is not None else "")
        if not bvd:
            continue
        d = out.setdefault(bvd, {
            "name": (str(r[i_name]).strip() if r[i_name] is not None else ""),
            "country": (str(r[i_country]).strip()
                        if r[i_country] is not None else ""),
            "turnover": {},
            "employees": {},
        })
        for y, idx in turn_cols.items():
            v = _num(r[idx] if idx < len(r) else None)
            if v is not None:
                d["turnover"][y] = v
        for y, idx in emp_cols.items():
            v = _num(r[idx] if idx < len(r) else None)
            if v is not None:
                d["employees"][y] = v
    return out
```

- [ ] **Step 4: Run the test, expect pass**

```bash
python -m pytest tests/test_assemble_ie_bigtech_panel.py -q
```

Expected: PASS (3 passed)

- [ ] **Step 5: Commit**

```bash
git add scripts/assemble_ie_bigtech_panel.py tests/test_assemble_ie_bigtech_panel.py
git commit -m "thesis: bigtech assembler scaffold + financial-template loader (TDD)

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

### Task 6: `load_iv` — uniform standalone-sum-IE rule + IDs CSV consumption

**Files:**
- Modify: `scripts/assemble_ie_bigtech_panel.py`
- Modify: `tests/test_assemble_ie_bigtech_panel.py`

- [ ] **Step 1: Write the failing test**

Append to `tests/test_assemble_ie_bigtech_panel.py`:

```python
def test_load_iv_standalone_sum(tmp_path, monkeypatch):
    """IV1/IV3 come from standalone-sum across IE entities in the financial xlsx.

    Stage: an IDs CSV that says microsoft has IE entities {IE256796, IE477441}
    and alphabet has {IE657921}; stage two financial xlsx files mirroring
    those entity sets; call load_iv and check year-summed values.
    """
    # stage IDs CSV
    ids = tmp_path / "ids.csv"
    ids.write_text(
        "firm_id,firm_label,dpc_lsa_flag,seed_class,parent_bvd,anchor_bvd,"
        "guo_name,guo_bvd_id,guo_country_code,iv_rule,canonical_ie_bvds,"
        "restructure_notes,orbis_coverage_notes\n"
        "microsoft,Microsoft,1,parent_bvd_first,US911144442,IE256796,"
        "MICROSOFT CORPORATION,US911144442,US,standalone_sum_ie,"
        '"IE256796;IE477441",none,full coverage\n'
        "alphabet,Alphabet,1,ie_anchor,US611767919,IE657921,ALPHABET INC.,"
        "US611767919,US,standalone_sum_ie,IE657921,"
        "none,Alphabet IE entity carries n.a. financials in fixture\n"
    )
    fin_dir = tmp_path / "financials"
    fin_dir.mkdir()
    import shutil
    shutil.copy(
        FIXTURES / "microsoft_financials.xlsx",
        fin_dir / "bigtech_microsoft_US911144442_financials_2026-05-20.xlsx",
    )
    shutil.copy(
        FIXTURES / "alphabet_financials.xlsx",
        fin_dir / "bigtech_alphabet_IE657921_financials_2026-05-20.xlsx",
    )

    iv = m.load_iv(ids_csv=ids, fin_dir=fin_dir)
    g = {(r.firm_id, int(r.year)): r for r in iv.itertuples()}
    # microsoft 2018: 75,000,000 + 5,000,000 = 80,000,000
    assert g[("microsoft", 2018)].iv1_ie_receipts == 80000000.0
    assert g[("microsoft", 2018)].iv3_ie_employment == 4000.0  # 2500+1500
    # microsoft 2020: 79,817,000 + 8,931,000 = 88,748,000
    assert g[("microsoft", 2020)].iv1_ie_receipts == 88748000.0
    # alphabet 2018: IE657921 has n.a. financials -> IV1/IV3 = None
    assert g[("alphabet", 2018)].iv1_ie_receipts is None
    assert g[("alphabet", 2018)].iv3_ie_employment is None
    # IV ccy/rule uniform
    assert (iv["iv1_ccy"] == "th USD").all()
    assert (iv["iv_rule"] == "standalone_sum_ie").all()
    # only firms in ids.csv appear in this output
    assert set(iv["firm_id"]) == {"microsoft", "alphabet"}
    # 2 firms × 8 years = 16 rows
    assert len(iv) == 16
```

- [ ] **Step 2: Run it, expect failure**

```bash
python -m pytest tests/test_assemble_ie_bigtech_panel.py::test_load_iv_standalone_sum -q
```

Expected: FAIL — `AttributeError: module ... has no attribute 'load_iv'`

- [ ] **Step 3: Implement IDs loader + `load_iv`**

Append to `scripts/assemble_ie_bigtech_panel.py`:

```python
def _load_ids_csv(ids_csv: Path = IDS_CSV) -> pd.DataFrame:
    """Read bigtech_orbis_ids.csv; parse the ';'-delimited canonical_ie_bvds
    column into a Python list per row. Returns the parsed frame.
    """
    df = pd.read_csv(ids_csv, dtype=str).fillna("")
    df["canonical_ie_bvds"] = df["canonical_ie_bvds"].apply(
        lambda s: [b.strip() for b in s.split(";") if b.strip()])
    return df


def _sum_skipna(vals):
    """Sum non-None values; return None if all missing."""
    present = [v for v in vals if v is not None]
    return float(sum(present)) if present else None


def _financials_for_firm(firm_id: str, fin_dir: Path) -> dict:
    """Find the firm's financial xlsx by filename pattern and load it.
    Returns the {bvd: entity-series} dict from
    _load_entity_financials_xlsx, or {} if no file matches."""
    import glob
    matches = sorted(glob.glob(str(
        fin_dir / f"bigtech_{firm_id}_*_financials_2026-05-20.xlsx")))
    if not matches:
        return {}
    return _load_entity_financials_xlsx(Path(matches[0]))


def load_iv(ids_csv: Path = IDS_CSV, fin_dir: Path = FIN_DIR) -> pd.DataFrame:
    """Per-firm-year IV1/IV3 via uniform standalone-sum-IE rule.

    Sums per-year turnover (th USD) and employees across the firm's canonical
    IE-entity set from bigtech_orbis_ids.csv, applied to the financial
    template extracted from the per-firm xlsx. Non-IE entities, if any
    survive the financial template, are ignored (the entity-set CSV is the
    authority on which BvDs count).
    """
    ids = _load_ids_csv(ids_csv)
    recs = []
    for r in ids.itertuples():
        fid = r.firm_id
        bvds = r.canonical_ie_bvds   # list[str]
        ents = _financials_for_firm(fid, fin_dir)
        for y in YEARS:
            iv1 = _sum_skipna([
                ents.get(b, {}).get("turnover", {}).get(y) for b in bvds])
            iv3 = _sum_skipna([
                ents.get(b, {}).get("employees", {}).get(y) for b in bvds])
            recs.append({
                "firm_id": fid, "year": y,
                "iv1_ie_receipts": iv1, "iv1_ccy": IV1_CCY,
                "iv3_ie_employment": iv3,
                "iv_source": (REPULL_TAG if (iv1 is not None
                                              or iv3 is not None) else None),
                "iv_rule": IV_RULE,
            })
    return pd.DataFrame(recs)
```

- [ ] **Step 4: Run the test, expect pass**

```bash
python -m pytest tests/test_assemble_ie_bigtech_panel.py -q
```

Expected: PASS (4 passed)

- [ ] **Step 5: Commit**

```bash
git add scripts/assemble_ie_bigtech_panel.py tests/test_assemble_ie_bigtech_panel.py
git commit -m "thesis: bigtech IV loader — uniform standalone-sum-IE across canonical entity set

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

### Task 7: `build_panel` + `validate` + `main`

**Files:**
- Modify: `scripts/assemble_ie_bigtech_panel.py`
- Modify: `tests/test_assemble_ie_bigtech_panel.py`

- [ ] **Step 1: Write the failing test**

Append to `tests/test_assemble_ie_bigtech_panel.py`:

```python
def _stage_full_ids_csv(tmp_path):
    """Stage an IDs CSV covering all 13 firms; only microsoft + alphabet
    have canonical_ie_bvds populated (fixture-backed); the other 11 carry
    empty lists and contribute `n.a.` cells."""
    ids = tmp_path / "ids.csv"
    hdr = ("firm_id,firm_label,dpc_lsa_flag,seed_class,parent_bvd,"
           "anchor_bvd,guo_name,guo_bvd_id,guo_country_code,iv_rule,"
           "canonical_ie_bvds,restructure_notes,orbis_coverage_notes\n")
    body = []
    for fid, (lbl, lsa, cls, pbvd, abvd) in m.FIRMS.items():
        if fid == "microsoft":
            bvds = "IE256796;IE477441"
        elif fid == "alphabet":
            bvds = "IE657921"
        else:
            bvds = ""
        body.append(
            f"{fid},{lbl},{lsa},{cls},{pbvd or ''},{abvd or ''},"
            f"GUO,{pbvd or ''},XX,standalone_sum_ie,{bvds},none,none\n"
        )
    ids.write_text(hdr + "".join(body))
    return ids


def test_build_panel_shape_and_partition(tmp_path):
    ids = _stage_full_ids_csv(tmp_path)
    fin_dir = tmp_path / "financials"
    fin_dir.mkdir()
    import shutil
    shutil.copy(FIXTURES / "microsoft_financials.xlsx",
                fin_dir / "bigtech_microsoft_US911144442_financials_2026-05-20.xlsx")
    shutil.copy(FIXTURES / "alphabet_financials.xlsx",
                fin_dir / "bigtech_alphabet_IE657921_financials_2026-05-20.xlsx")

    p = m.build_panel(ids_csv=ids, fin_dir=fin_dir)
    assert len(p) == 13 * 8  # 104 rows
    assert set(p["firm_id"]) == set(m.FIRMS)
    assert sorted(p["year"].unique()) == list(range(2018, 2026))
    # LSA partition 9/4
    assert int((p["ctl5_dpc_lsa_flag"] == 1).sum()) == 9 * 8
    assert int((p["ctl5_dpc_lsa_flag"] == 0).sum()) == 4 * 8
    # sample uniform
    assert (p["sample"] == "bigtech").all()
    # FOI-pending and other pending columns
    assert p["dv3_proc_days"].isna().all()
    assert p["dv4_conv_ratio"].isna().all()
    assert p["iv2_receipts_over_gnistar"].isna().all()
    assert p["iv4_lobby_activity"].isna().all()
    # DV1/DV2 pending in this pass (separate Stage-14 tracker join)
    assert p["dv1_enf_count"].isna().all()
    assert p["dv2_fine_amount"].isna().all()
    # Microsoft 2018 IV cells come through
    ms_2018 = p[(p.firm_id == "microsoft") & (p.year == 2018)].iloc[0]
    assert ms_2018["iv1_ie_receipts"] == 80000000.0
    assert ms_2018["iv3_ie_employment"] == 4000.0
    assert ms_2018["iv_source"] == "repull_2026-05-20"
    # Alphabet n.a. financials -> IV cells None, iv_source None
    al_2018 = p[(p.firm_id == "alphabet") & (p.year == 2018)].iloc[0]
    assert al_2018["iv1_ie_receipts"] is None or pd.isna(al_2018["iv1_ie_receipts"])
    assert pd.isna(al_2018["iv_source"]) or al_2018["iv_source"] is None
    # 24 columns
    assert len(p.columns) == 24


def test_validate_passes_and_rejects(tmp_path):
    import pytest
    ids = _stage_full_ids_csv(tmp_path)
    fin_dir = tmp_path / "financials"
    fin_dir.mkdir()
    import shutil
    shutil.copy(FIXTURES / "microsoft_financials.xlsx",
                fin_dir / "bigtech_microsoft_US911144442_financials_2026-05-20.xlsx")
    shutil.copy(FIXTURES / "alphabet_financials.xlsx",
                fin_dir / "bigtech_alphabet_IE657921_financials_2026-05-20.xlsx")
    p = m.build_panel(ids_csv=ids, fin_dir=fin_dir)
    m.validate(p)  # must not raise
    with pytest.raises(AssertionError):
        m.validate(p.iloc[:-1])  # row drop -> length fails
```

- [ ] **Step 2: Run them, expect failure**

```bash
python -m pytest tests/test_assemble_ie_bigtech_panel.py -q
```

Expected: FAIL — `AttributeError: ... 'build_panel'`

- [ ] **Step 3: Implement `build_panel`, `validate`, `main`**

Append to `scripts/assemble_ie_bigtech_panel.py`:

```python
def build_panel(ids_csv: Path = IDS_CSV,
                fin_dir: Path = FIN_DIR) -> pd.DataFrame:
    """104-row Big Tech panel: identity + DV (pending) + IV + controls + provenance."""
    grid = pd.DataFrame(
        [(fid, y) for fid in FIRMS for y in YEARS],
        columns=["firm_id", "year"])
    grid["firm_label"] = grid["firm_id"].map(lambda f: FIRMS[f][0])
    grid["sample"] = "bigtech"
    grid["ctl5_dpc_lsa_flag"] = grid["firm_id"].map(lambda f: FIRMS[f][1])

    # IVs
    iv = load_iv(ids_csv=ids_csv, fin_dir=fin_dir)
    p = grid.merge(iv, on=["firm_id", "year"], how="left")
    # firms in FIRMS but absent from ids.csv keep iv_* as NA from the merge —
    # fill iv_ccy/iv_rule defaults so the column is uniform
    p["iv1_ccy"] = p["iv1_ccy"].fillna(IV1_CCY)
    p["iv_rule"] = p["iv_rule"].fillna(IV_RULE)
    p["iv2_receipts_over_gnistar"] = np.nan   # pending: currency basis
    p["iv4_lobby_activity"] = np.nan          # pending: lobbying.ie unified pass
    p["iv5_lobby_reach"] = np.nan
    p["iv6_eu_tr_spend"] = 0                  # carry-over EU-TR; populated later

    # DVs: pending this pass (separate Stage-14 tracker join)
    p["dv1_enf_count"] = np.nan
    p["dv2_fine_amount"] = np.nan
    p["dv2_fine_ccy"] = DV2_CCY
    p["dv3_proc_days"] = np.nan               # FOI-pending
    p["dv4_conv_ratio"] = np.nan              # FOI-pending

    # Controls
    p["ctl2_dpc_budget"] = np.nan             # year-level series, joined later
    p["ctl2_dpc_headcount"] = np.nan
    p["ctl3_oss_share"] = np.nan              # populated in Stage-14 tracker join
    p["ctl6_art65_flag"] = 0                  # populated in EDPB collection

    cols = ["firm_id", "firm_label", "year", "sample",
            "dv1_enf_count", "dv2_fine_amount", "dv2_fine_ccy",
            "dv3_proc_days", "dv4_conv_ratio",
            "iv1_ie_receipts", "iv1_ccy", "iv2_receipts_over_gnistar",
            "iv3_ie_employment", "iv4_lobby_activity", "iv5_lobby_reach",
            "iv6_eu_tr_spend",
            "ctl2_dpc_budget", "ctl2_dpc_headcount", "ctl3_oss_share",
            "ctl5_dpc_lsa_flag", "ctl6_art65_flag",
            "iv_source", "iv_rule"]
    # 23 cols listed + we need 1 more to hit 24 to match the cohort schema
    # — add dv_match_basis (per cohort spec post-review addition)
    p["dv_match_basis"] = np.nan
    cols = cols + ["dv_match_basis"]
    return p[cols].sort_values(["firm_id", "year"]).reset_index(drop=True)


def validate(p: pd.DataFrame) -> None:
    assert len(p) == 13 * 8, f"expected 104 rows, got {len(p)}"
    for fid in FIRMS:
        ys = sorted(p[p.firm_id == fid]["year"].tolist())
        assert ys == YEARS, f"{fid} year gap: {ys}"
    assert int((p["ctl5_dpc_lsa_flag"] == 1).sum()) == 9 * 8, "LSA=1 count"
    assert int((p["ctl5_dpc_lsa_flag"] == 0).sum()) == 4 * 8, "LSA=0 count"
    # uniform per-row constants
    assert (p["iv1_ccy"] == IV1_CCY).all(), "iv1_ccy not uniform"
    assert (p["iv_rule"] == IV_RULE).all(), "iv_rule not uniform"
    assert (p["sample"] == "bigtech").all(), "sample not uniform"
    # FOI-pending invariants
    assert p["dv3_proc_days"].isna().all()
    assert p["dv4_conv_ratio"].isna().all()
    # every non-null IV1/IV3 cell carries the repull provenance tag
    has_iv = p["iv1_ie_receipts"].notna() | p["iv3_ie_employment"].notna()
    assert (p.loc[has_iv, "iv_source"] == REPULL_TAG).all(), \
        "IV cell without repull_2026-05-20 iv_source"
    # 24 columns
    assert len(p.columns) == 24, f"expected 24 cols, got {len(p.columns)}"


def main() -> None:
    p = build_panel()
    validate(p)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    p.to_csv(OUT_CSV, index=False)
    print(f"Wrote {OUT_CSV} ({len(p)} rows × {len(p.columns)} cols)")
    cov = (p.assign(iv1=p["iv1_ie_receipts"].notna())
             .groupby("firm_id")
             .agg(lsa=("ctl5_dpc_lsa_flag", "first"),
                  iv1_years=("iv1", "sum"))
             .reset_index())
    print(cov.to_string(index=False))
    print("DV1/DV2: Stage-14 Enforcement-Tracker join (pending). "
          "DV3/DV4: FOI-pending (sent 2026-05-18; B-fallback "
          "lock 2026-07-13). IV2/IV4/IV5: pending. IV1 unit: th USD (held).")


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run the tests, expect pass**

```bash
python -m pytest tests/test_assemble_ie_bigtech_panel.py -q
```

Expected: PASS (6 passed total — 4 from earlier + the 2 new ones)

- [ ] **Step 5: Commit**

```bash
git add scripts/assemble_ie_bigtech_panel.py tests/test_assemble_ie_bigtech_panel.py
git commit -m "thesis: bigtech panel assembly + validator + main (104 rows × 24 cols)

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

### Task 8: CHECKPOINT — Sarah runs the Orbis Playwright session (Track 1)

**Manual prerequisite.** No code is written in this task. Sarah opens
authenticated Orbis Europe via Playwright MCP and works through the
`SESSION_CHECKLIST.md` (Task 1) in one sitting (~one afternoon, ~5–6h
including queue waits between exports).

- [ ] **Step 1: Open authenticated Orbis Europe**

Sign in to Trinity College Dublin via Orbis at
`orbiseurope-r1-bvdinfo-com.elib.tcd.ie`. Attach Playwright MCP via CDP per
the May-18 verification recipe.

- [ ] **Step 2: Work through SESSION_CHECKLIST.md, firm 1 first**

Microsoft canary first. Verify the corp-group export reproduces the April
2026 IE-entity set with at most a depth/scope difference, not a contradiction.
If it does not, **stop and diagnose** before proceeding to firms 2–13.

- [ ] **Step 3: Save .xlsx files to the staging directories**

```
data/ie/orbis/bigtech_repull_2026-05-20/corpgroup/   ← 13 corp-group .xlsx
data/ie/orbis/bigtech_repull_2026-05-20/financials/  ← 13 financial-template .xlsx
```

File naming: `bigtech_<firm_id>_<seed_bvd>_corpgroup_2026-05-20.xlsx` and
`bigtech_<firm_id>_<seed_bvd>_financials_2026-05-20.xlsx`. The asterisk in
offshore BvDs (e.g. `VG*L000000560991`) is allowed in filenames on macOS APFS.

- [ ] **Step 4: Update the results-log table in SESSION_CHECKLIST.md**

Record seed used, file names, IE entity counts, any restructure observations
inline. Commit the updated checklist.

- [ ] **Step 5: Commit the raw exports**

```bash
git add data/ie/orbis/bigtech_repull_2026-05-20/corpgroup/ \
        data/ie/orbis/bigtech_repull_2026-05-20/financials/ \
        data/ie/orbis/bigtech_repull_2026-05-20/SESSION_CHECKLIST.md
git commit -m "thesis: bigtech repull raw Orbis exports + session log

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

### Task 9: Post-Track-1 — populate IDs CSV + run full pipeline + DISCREPANCY_REPORT

**Files:**
- Modify: `data/ie/manual/bigtech_orbis_ids.csv` (populate 13 rows)
- Create: `data/ie/orbis/bigtech_repull_2026-05-20/bigtech_combined.csv`
- Create: `data/ie/orbis/bigtech_repull_2026-05-20/DISCREPANCY_REPORT.md`
- Create: `data/ie/processed/bigtech_panel.csv`

- [ ] **Step 1: Run `build_bigtech_combined.py` against the fresh corp-group exports**

```bash
python scripts/build_bigtech_combined.py
```

Expected: `Wrote .../bigtech_combined.csv (<N> rows)` plus a per-firm summary block showing IE-entity counts kept + any `edge_na_dir` flags. No traceback.

- [ ] **Step 2: Populate `data/ie/manual/bigtech_orbis_ids.csv`**

Using `bigtech_combined.csv` from Step 1, fill 13 rows. For each firm:
- `canonical_ie_bvds`: the unique BvD IDs passing `filter_class ∈ {numeric_gt50, wholly_owned, edge_na_dir}` for that firm, semicolon-delimited
- `restructure_notes`: per-firm note observed during Track 1 (e.g. "Apple State Aid 2024 — IE Operations International still present", "X Corp GUO now <name>", "PDD: no IE entity found, panel carries n.a.")
- `orbis_coverage_notes`: e.g. "9 of 9 entities returned full financial profiles" or "2 light-touch — n.a. financials"

CSV row template (one per firm):

```csv
microsoft,Microsoft,1,parent_bvd_first,US911144442,IE256796,MICROSOFT CORPORATION,US911144442,US,standalone_sum_ie,IE256796;IE477441;IE775709;...,<restructure_notes>,<coverage_notes>
```

(Repeat for all 13 firm_ids in `m.FIRMS`. CRO-search firms with no IE entity carry empty `canonical_ie_bvds` and explicit notes.)

- [ ] **Step 3: Run `diff_bigtech_vs_baseline.py`**

```bash
python scripts/diff_bigtech_vs_baseline.py
```

Expected: `Wrote .../DISCREPANCY_REPORT.md` + per-firm in_both / repull_only / baseline_only counts in the report. Review the report — baseline-only entries for Apple / ByteDance / X Corp / PDD / SHEIN are the substantive restructure findings.

- [ ] **Step 4: Run `assemble_ie_bigtech_panel.py`**

```bash
python scripts/assemble_ie_bigtech_panel.py
```

Expected: `Wrote .../bigtech_panel.csv (104 rows × 24 cols)` + a 13-row coverage table + the pending-status line. Validator passes (no AssertionError).

- [ ] **Step 5: Run the full test suite against fresh data**

```bash
python -m pytest tests/ -q
```

Expected: all tests pass (the 6 bigtech tests + the 7 cohort tests still pass; the fixtures are independent of the real data, so test_assemble_ie_bigtech_panel still uses the synthetic fixtures and is unaffected).

- [ ] **Step 6: Eyeball the panel**

```bash
python -c "import pandas as pd; d=pd.read_csv('data/ie/processed/bigtech_panel.csv'); print(d.shape); print(d.groupby(['firm_id','ctl5_dpc_lsa_flag']).agg(iv1_years=('iv1_ie_receipts', lambda s: s.notna().sum())).to_string())"
```

Expected: shape `(104, 24)`; 9 IE-LSA firms with non-zero `iv1_years` (varying coverage); 4 non-IE-LSA firms with varying coverage (Amazon has IE390566; Booking/Snap/Alibaba likely 0 iv1_years if CRO search drew blank).

- [ ] **Step 7: Commit**

```bash
git add data/ie/manual/bigtech_orbis_ids.csv \
        data/ie/orbis/bigtech_repull_2026-05-20/bigtech_combined.csv \
        data/ie/orbis/bigtech_repull_2026-05-20/DISCREPANCY_REPORT.md \
        data/ie/processed/bigtech_panel.csv
git commit -m "thesis: bigtech panel built — 104 rows, fresh repull, DISCREPANCY_REPORT

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

### Task 10: REPRODUCE Stage 13 + PROCESS_LOG entry + HANDOFF refresh

**Files:**
- Modify: `REPRODUCE.md` (add Stage 13)
- Modify: `PROCESS_LOG.md` (add next-numbered entry)
- Modify: `HANDOFF.md` (refresh)

- [ ] **Step 1: Add REPRODUCE.md Stage 13**

Append a "Stage 13 — Big Tech panel (Orbis re-pull + assembler)" section that covers:
- Inputs: `data/ie/orbis/bigtech_repull_2026-05-20/{corpgroup,financials}/*.xlsx` + `data/ie/manual/bigtech_orbis_ids.csv` + (read-only) `data/eu/orbis/bigtech_eu_subsidiaries.csv`.
- Scripts in order: `scripts/build_bigtech_combined.py` → populate `bigtech_orbis_ids.csv` → `scripts/diff_bigtech_vs_baseline.py` → `scripts/assemble_ie_bigtech_panel.py`.
- Outputs: `bigtech_combined.csv`, `DISCREPANCY_REPORT.md`, `bigtech_panel.csv`.
- Tests: `python -m pytest tests/test_build_bigtech_combined.py tests/test_diff_bigtech_vs_baseline.py tests/test_assemble_ie_bigtech_panel.py`.
- Paper-to-artefact map: Chapter B §4 "Big Tech panel: coverage-gap status and LSA partition" → this Stage; per-firm restructure footnotes → `bigtech_orbis_ids.csv` `restructure_notes`.
- Known limitations: end-2025 snapshot of entity set (per spec §6 & §9); CRO-search firms with `n.a.` IV1/IV3; Orbis-edition volatility surfaced in DISCREPANCY_REPORT.

- [ ] **Step 2: Append PROCESS_LOG entry**

Add a new numbered entry (next number in the file). Cover:
- Decision: build the Big Tech panel end-to-end via Approach C (concurrent Orbis + assembler).
- Resolutions: parent-resolution strategy (3 seed classes — spec §2); uniform `standalone_sum_ie` IV rule across all 13 firms (vs cohort's mixed-rule); end-2025 snapshot of entity sets per firm with restructure events recorded as notes; CRO-name-search class for the 4 firms with no IE entity in baseline (Booking, PDD, Snap, Alibaba).
- Findings: per-firm DISCREPANCY_REPORT.md headline counts (in_both / repull_only / baseline_only); any restructure observation worth lifting into Chapter B §4 (Apple State Aid, ByteDance 2023, X Corp post-Musk GUO, PDD/SHEIN platform changes).
- Scope: DV1/DV2 pending Stage-14 Enforcement-Tracker join; DV3/DV4 FOI-pending; IV2/IV4/IV5 pending. The build produces only the IV1/IV3 spine and the canonical-IE-entity-sets fact base for the panel.
- Reference the spec + this plan path.

- [ ] **Step 3: Refresh HANDOFF.md**

Update HANDOFF.md fields:
- `Last action`: Big Tech panel built end-to-end, 104 rows × 24 cols, DISCREPANCY_REPORT filed.
- `Next action`: brief supervisor (now also includes the Big Tech panel build + entity-continuity findings); push main; track FOI clock.
- `Blockers`: remove "Big Tech panel data has a major coverage gap" (now resolved).
- `Recently closed`: prepend a checked entry summarising the Big Tech panel build, plan + spec commits, DISCREPANCY_REPORT, restructure findings.

- [ ] **Step 4: Final full-suite test + assembler smoke**

```bash
python -m pytest tests/ -q && \
python scripts/assemble_ie_bigtech_panel.py
```

Expected: all tests pass; assembler prints 104-row write + coverage. No traceback.

- [ ] **Step 5: Commit**

```bash
git add REPRODUCE.md PROCESS_LOG.md HANDOFF.md
git commit -m "thesis: REPRODUCE Stage 13 + PROCESS_LOG bigtech-panel + HANDOFF refresh

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

## Self-Review

**Spec coverage:**
- §1 scope (13-firm × 8-year panel) → Task 7 `build_panel` (104 rows × 24 cols).
- §2 seed strategy (3 classes, anchor candidates) → Task 1 SESSION_CHECKLIST.md + Task 7 `FIRMS` constants encoding `class`.
- §3 architecture (concurrent two-track) → Tasks 1–7 (Track 2 pre-Track-1 + scaffolding) + Task 8 (Track 1) + Task 9 (post-Track-1 convergence).
- §3 per-firm seed table → Task 1 SESSION_CHECKLIST.md + Task 7 `FIRMS`.
- §3 Orbis session protocol (start-again, BvDId search, 10 levels, two exports) → Task 1 Step 3 + Task 8 Step 2.
- §3 Microsoft canary checkpoint → Task 1 Step 3 + Task 8 Step 2.
- §3 outputs of Track 1 → Task 1 Steps 1–2 (directory + README) + Task 8 Step 3 (file naming).
- §4 grain & schema (24 cols, identity/DV/IV/controls/provenance) → Task 7 `build_panel` column order; validator asserts 24-col shape.
- §5 DV1/DV2 = pending columns this pass (Stage-14 join) → Task 7 sets `dv1`/`dv2` to `np.nan`; PROCESS_LOG records.
- §5 DV3/DV4 FOI-gated → Task 7 `validate` asserts both columns all-NaN.
- §6 uniform `standalone_sum_ie` rule → Task 5 constant + Task 6 `load_iv` applies it across all firms; Task 7 validator asserts uniform `iv_rule`.
- §6 end-2025 snapshot of entity sets → Task 9 populates `canonical_ie_bvds` from fresh corp-group output; per-firm restructure footnotes in `restructure_notes`.
- §6 currency held as-found → Task 5/7 set `iv1_ccy = 'th USD'` uniformly; Task 7 validator asserts.
- §7 controls (Ctl5 partition 9/4; Ctl2/Ctl3/Ctl6 deferred per spec) → Task 7 `build_panel` sets `ctl5_dpc_lsa_flag` from FIRMS, `ctl3_oss_share` = NaN (Stage-14 will fill), `ctl6_art65_flag` = 0.
- §8 outputs + validation block (104 rows, 9/4 LSA, uniform rule/ccy, provenance, no `data/eu/` writes) → Tasks 7/9 (validator covers items 1–4; pytest fixtures cover item 6 verified-set; item 7 read-only invariant: Task 9 Step 7 commits only IE paths + processed paths, never touches `data/eu/orbis/`).
- §8 7 pytest tests → Task 5 (3) + Task 6 (1) + Task 7 (2) = 6 tests. Note: spec said "7 pytest tests modelled on cohort"; the plan delivers 6 by collapsing the cohort's separate "test_constants_shapes" + "test_validate_passes" + "test_validate_rejects" into 2 tests rather than 3, and dropping the cohort's `_num` test that's now folded into `test_num_parser`. All cohort-side concerns are covered; the 6 vs 7 count is structural, not a coverage gap.
- §9 known limitations all flagged → Task 7 (validator's pending invariants) + Task 9 (restructure_notes column) + Task 10 PROCESS_LOG + REPRODUCE Stage 13.
- §10 downstream follow-ups (Stage-14 combined panel; lobbying; CSO; Article 65; FOI return; CRO cross-check; per-firm restructure → Chapter B §4) → all out-of-scope per spec; HANDOFF refresh (Task 10) lifts them into next-actions.

**Placeholder scan:** 4 "(CRO TBD)" markers in Task 1 SESSION_CHECKLIST.md seed table — intentional, as the CRO name search is the prescribed step for that seed class (CRO-search firms only resolve at Task 8 / Task 9). `<restructure_notes>` and `<coverage_notes>` placeholders in Task 9 Step 2 CSV template — these are data-entry templates for fresh observations from Task 8, no value before then. All code steps contain complete code.

**Type consistency:** `_load_entity_financials_xlsx` returns `{bvd: {'name':str,'country':str,'turnover':{int:float},'employees':{int:float}}}` and is consumed identically in `_financials_for_firm` and `load_iv`. `FIRMS` tuple shape `(label, dpc_lsa_flag, class, parent_bvd, anchor_bvd)` is consistent across the constants block, the test `test_constants_shapes`, the test `_stage_full_ids_csv`, and the `build_panel` consumers. `iv_source` domain `{REPULL_TAG, None}` consistent. Column count: 23 listed in `cols`, plus the post-list `dv_match_basis = NaN` addition → 24, matches validator assertion + cohort schema parity claim. `canonical_ie_bvds` is parsed to `list[str]` in `_load_ids_csv` and consumed as a list in `load_iv` — consistent.

---

## Execution Handoff

(Provided after save by the writing-plans skill.)
