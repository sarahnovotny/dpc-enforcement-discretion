# Big Tech firm × year panel — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build `data/ie/processed/bigtech_panel.csv` — 13 EU-designated Big Tech firms × 2018–2025 = 104 firm-years, schema-compatible with `control_cohort_panel.csv`, with a three-track IE footprint and a revenue-per-employee disparity (wedge) measure.

**Architecture:** Standalone collectors produce intermediate CSVs (Orbis tidy, CSO macro, lobbying.ie); a classification module tags each IE entity operating/holding; a monolithic assembler (mirroring `assemble_ie_control_panel.py`) joins everything into the validated 104-row panel. Pure transforms are unit-tested; live fetches are thin `main()`s verified procedurally.

**Tech Stack:** Python 3.12 (`~/Github/python3.12-venv`), pandas, numpy, openpyxl (xlsx), requests (CSO PxStat / lobbying.ie), pytest, Playwright MCP (Orbis pull).

## Global Constraints

- Spec of record: `docs/superpowers/specs/2026-06-19-bigtech-panel-design.md`. Every task's requirements implicitly include it.
- Panel shape: exactly **104 rows** = 13 firms × years `2018..2025`.
- Currency: Orbis turnover pulled **in EUR**; `iv1_ccy='EUR'` and `dv2_fine_ccy='EUR'` on every row.
- Schema: keep every `control_cohort_panel.csv` column (identical name + dtype) for clean row-concat; add only the spec §9 Big-Tech columns. `sample='bigtech'`.
- Provenance: every present IV cell carries an `iv_source` tag. Missing entity-years are `n.a.` / NaN — **never imputed** (except the explicit robustness imputation columns).
- Isolation: Orbis exports go to `data/ie/orbis_bigtech_2026-06-19/`, never commingled with `data/eu/orbis/` or control data.
- Downloads: all scripted + re-runnable. URLs, CSO PxStat table codes, lobbying.ie query params, and Orbis column headers are **verified at implementation, never constructed from memory** (PROCESS_LOG entry 39; `feedback_verify_urls`).
- All source reads read-only; assemblers idempotent.
- Tests import bare module names (`tests/conftest.py` puts `scripts/` on `sys.path`). Turnover values are in **thousands** of EUR (`th EUR`); the €5m/employee threshold is therefore `5000` in th-EUR units.
- Commit trailer: `Co-Authored-By: Claude Opus 4.8 (1M context) <noreply@anthropic.com>` (this is the thesis repo, not a CoSAI repo).

---

## Phase A — pure-Python modules + collectors (no live Orbis session required)

### Task 1: Entity classification module

**Files:**
- Create: `scripts/bigtech_entity_class.py`
- Test: `tests/test_bigtech_entity_class.py`

**Interfaces:**
- Produces: `classify_entity(bvd_id: str, nace_code: str, rep_turnover_th: float|None, rep_employees: float|None) -> str` returning `"operating"` or `"holding"`; module constants `OPERATING_NACE`, `HOLDING_NACE`, `MAIN_ESTABLISHMENTS`, `EMPLOYEE_FLOOR`, `REV_PER_EMP_THRESHOLD_TH` used by the assembler (Task 7).

- [ ] **Step 1: Write the failing test**

```python
# tests/test_bigtech_entity_class.py
import bigtech_entity_class as c


def test_main_establishment_forced_operating():
    # Meta Platforms Ireland: huge rev/emp, but it is the named GDPR establishment
    assert c.classify_entity("IE462932", "6311", 88_612_000, 1738) == "operating"
    # Microsoft Ireland Operations likewise
    assert c.classify_entity("IE256796", "2620", 79_817_000, 2808) == "operating"


def test_holding_by_nace():
    # Apple Operations International: NACE 6499 other financial services
    assert c.classify_entity("IE076941", "6499", 223_360_000, 5) == "holding"
    # Microsoft Global Finance: NACE 7010 head offices, 3 employees
    assert c.classify_entity("IE348351", "7010", 912_000, 3) == "holding"


def test_operating_by_nace_and_floor():
    # TikTok Technology: data processing, 2708 staff
    assert c.classify_entity("IE635755", "6311", 865_000, 2708) == "operating"


def test_pass_through_signature_no_employees():
    # revenue present, employees ~0 -> holding even if NACE not in holding set
    assert c.classify_entity("IE999001", "4791", 1_000_000, 0) == "holding"
    assert c.classify_entity("IE999002", "4791", 1_000_000, None) == "holding"


def test_rev_per_emp_threshold():
    # rev/emp above 5000 th EUR (= EUR5m) -> holding for ambiguous NACE
    assert c.classify_entity("IE999003", "8299", 600_000, 10) == "holding"   # 60000 th/emp
    # below threshold, ambiguous NACE with staff -> operating-minor
    assert c.classify_entity("IE999004", "8299", 30_000, 20) == "operating"  # 1500 th/emp


def test_constants_present():
    assert "7010" in c.HOLDING_NACE and "6499" in c.HOLDING_NACE
    assert "6311" in c.OPERATING_NACE
    assert c.EMPLOYEE_FLOOR == 10
    assert c.REV_PER_EMP_THRESHOLD_TH == 5000
    assert "IE462932" in c.MAIN_ESTABLISHMENTS
```

- [ ] **Step 2: Run test to verify it fails**

Run: `source ~/Github/python3.12-venv/bin/activate && pytest tests/test_bigtech_entity_class.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'bigtech_entity_class'`.

- [ ] **Step 3: Write minimal implementation**

```python
# scripts/bigtech_entity_class.py
"""Per-entity, time-invariant operating/holding classification for the Big Tech
IE panel. Drives the secondary NACE decomposition (spec section 6); the primary
disparity measure (wedge) does not use it.

Turnover is in THOUSANDS of EUR (Orbis 'th EUR'); the EUR5m/employee threshold is
therefore 5000 in these units.
"""

# Real-activity NACE (4-digit): operating
OPERATING_NACE = {
    "6311",  # data processing, hosting
    "6209", "6201", "6202", "6312",  # IT services / programming
    "5829",  # software publishing
    "4791",  # internet retail
    "6399",  # other information service activities
    "7111",  # architectural (Apple IC Mask Design)
    "6010",  # broadcasting (Snap-type media), kept conservative
}

# Head-office / financial / holding NACE: pass-through
HOLDING_NACE = {
    "7010",  # head offices
    "6499",  # other financial service activities (Double-Irish IP cos)
    "6420",  # activities of holding companies
    "6619", "6630",  # fund mgmt / other finance
    "6492",  # other credit granting
    "6810",  # buying/selling own real estate
}

# Named GDPR main establishments — always operating regardless of rev/emp.
# Resolve/extend at implementation against the Orbis pull + EDPB OSS register;
# do not guess BvD IDs not confirmed in the pull.
MAIN_ESTABLISHMENTS = {
    "IE462932",  # Meta Platforms Ireland
    "IE256796",  # Microsoft Ireland Operations
    "IE635755",  # TikTok Technology
    # alphabet/google IE, apple distribution intl, amazon data services IE,
    # booking, pinterest, x internet, roadget, snap, alibaba, pdd/whaleco
    # -> add confirmed BvD IDs during Task 6.
}

EMPLOYEE_FLOOR = 10
REV_PER_EMP_THRESHOLD_TH = 5000  # th EUR per employee == EUR5m/employee


def _nace4(nace_code) -> str:
    s = "" if nace_code is None else str(nace_code).strip()
    return s[:4]


def classify_entity(bvd_id, nace_code, rep_turnover_th, rep_employees) -> str:
    """Return 'operating' or 'holding' for one IE entity using representative
    (across-year max) turnover and employees."""
    if str(bvd_id).strip() in MAIN_ESTABLISHMENTS:
        return "operating"
    nace = _nace4(nace_code)
    if nace in HOLDING_NACE:
        return "holding"
    emp = rep_employees if rep_employees not in (None, "") else 0
    try:
        emp = float(emp)
    except (TypeError, ValueError):
        emp = 0.0
    if nace in OPERATING_NACE and emp >= EMPLOYEE_FLOOR:
        return "operating"
    if rep_turnover_th is not None:
        t = float(rep_turnover_th)
        if emp <= 0 or (t / emp) > REV_PER_EMP_THRESHOLD_TH:
            return "holding"
    return "operating"  # operating-minor
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_bigtech_entity_class.py -v`
Expected: PASS (6 tests).

- [ ] **Step 5: Commit**

```bash
git add scripts/bigtech_entity_class.py tests/test_bigtech_entity_class.py
git commit -m "thesis: Big Tech entity classification module (operating/holding, NACE + wedge)

Co-Authored-By: Claude Opus 4.8 (1M context) <noreply@anthropic.com>"
```

---

### Task 2: Orbis collector (xlsx → tidy long CSV)

**Files:**
- Create: `scripts/collect_bigtech_orbis.py`
- Test: `tests/test_collect_bigtech_orbis.py`

**Interfaces:**
- Produces: `melt_orbis_export(df: pd.DataFrame, parent: str, years=range(2018,2026)) -> pd.DataFrame` with columns `parent, bvd_id, entity_name, nace_code, country_code, year, turnover_th_eur, employees`; `find_turnover_col(df, year)` / `find_employees_col(df, year)` header resolvers; `main()` iterating `data/ie/orbis_bigtech_2026-06-19/*.xlsx` → `data/ie/orbis_bigtech_2026-06-19/bigtech_orbis_tidy.csv`.

- [ ] **Step 1: Write the failing test** (transform tested against a synthetic Orbis-shaped frame)

```python
# tests/test_collect_bigtech_orbis.py
import pandas as pd
import collect_bigtech_orbis as oc


def _fixture():
    return pd.DataFrame([
        {"BvD ID number": "IE462932", "Company name Latin alphabet": "META PLATFORMS IRELAND",
         "NACE Rev. 2 core code (4 digits)": "6311", "Country ISO code": "IE",
         "Operating revenue (Turnover) th EUR 2024": "88,612,000",
         "Operating revenue (Turnover) th EUR 2023": "n.a.",
         "Number of employees 2024": "1,738", "Number of employees 2023": "n.a."},
    ])


def test_header_resolvers():
    df = _fixture()
    assert oc.find_turnover_col(df, 2024) == "Operating revenue (Turnover) th EUR 2024"
    assert oc.find_employees_col(df, 2024) == "Number of employees 2024"
    assert oc.find_turnover_col(df, 2019) is None  # absent year -> None


def test_melt_long_shape_and_values():
    out = oc.melt_orbis_export(_fixture(), parent="meta", years=[2023, 2024])
    assert set(out.columns) >= {"parent", "bvd_id", "entity_name", "nace_code",
                                "country_code", "year", "turnover_th_eur", "employees"}
    r24 = out[(out.bvd_id == "IE462932") & (out.year == 2024)].iloc[0]
    assert r24.turnover_th_eur == 88_612_000.0 and r24.employees == 1738.0
    assert r24.parent == "meta" and r24.nace_code == "6311"
    r23 = out[(out.bvd_id == "IE462932") & (out.year == 2023)].iloc[0]
    assert pd.isna(r23.turnover_th_eur) and pd.isna(r23.employees)  # n.a. -> NaN
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_collect_bigtech_orbis.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'collect_bigtech_orbis'`.

- [ ] **Step 3: Write minimal implementation**

```python
# scripts/collect_bigtech_orbis.py
"""Normalise the 13 per-parent Orbis corporate-group .xlsx exports into one tidy
long CSV. Read-only over the .xlsx; writes only bigtech_orbis_tidy.csv.

Orbis column headers vary by export template; the find_*_col resolvers match by
prefix so 'th EUR'/'EUR'/'th USD' and NACE-column naming differences are tolerated.
VERIFY the actual headers in the first real export before trusting the resolvers.
"""
import re
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
ORBIS_DIR = BASE / "data" / "ie" / "orbis_bigtech_2026-06-19"
OUT_CSV = ORBIS_DIR / "bigtech_orbis_tidy.csv"
YEARS = list(range(2018, 2026))

# parent label <- source .xlsx stem (filled per actual filenames in Task 6)
PARENT_FROM_STEM = {}  # e.g. {"META": "meta", ...}; fallback: lowercased stem


def _col(df, *prefixes):
    for c in df.columns:
        cl = str(c).strip().lower()
        if any(cl.startswith(p) for p in prefixes):
            return c
    return None


def find_turnover_col(df, year):
    for c in df.columns:
        cl = str(c).strip().lower()
        if cl.startswith("operating revenue") and cl.endswith(str(year)):
            return c
    return None


def find_employees_col(df, year):
    for c in df.columns:
        cl = str(c).strip().lower()
        if cl.startswith("number of employees") and cl.endswith(str(year)):
            return c
    return None


def _num(v):
    if v is None:
        return None
    s = str(v).strip().replace(",", "")
    if s in ("", "n.a.", "nan", "NaN", "-"):
        return None
    try:
        return float(s)
    except ValueError:
        return None


def melt_orbis_export(df, parent, years=YEARS):
    bvd = _col(df, "bvd id")
    name = _col(df, "company name")
    nace = _col(df, "nace rev. 2 core", "nace rev. 2, core", "nace core", "nace")
    ctry = _col(df, "country iso", "country")
    recs = []
    for _, row in df.iterrows():
        for y in years:
            tc, ec = find_turnover_col(df, y), find_employees_col(df, y)
            recs.append({
                "parent": parent,
                "bvd_id": str(row[bvd]).strip() if bvd else None,
                "entity_name": row[name] if name else None,
                "nace_code": (str(row[nace]).strip()[:4] if nace else None),
                "country_code": (str(row[ctry]).strip() if ctry else None),
                "year": y,
                "turnover_th_eur": _num(row[tc]) if tc else None,
                "employees": _num(row[ec]) if ec else None,
            })
    return pd.DataFrame(recs)


def main():
    frames = []
    for xlsx in sorted(ORBIS_DIR.glob("*.xlsx")):
        stem = xlsx.stem
        parent = PARENT_FROM_STEM.get(stem, stem.split()[0].lower())
        df = pd.read_excel(xlsx, dtype=str)
        df = df[df.apply(lambda r: any("ie" == str(v).strip().lower()
                                       for v in r.values), axis=1) | True]  # keep all; IE filter below
        long = melt_orbis_export(df, parent)
        long = long[long["country_code"].astype(str).str.upper().eq("IE")]
        frames.append(long)
    out = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT_CSV, index=False)
    print(f"Wrote {OUT_CSV} ({len(out)} rows, "
          f"{out['bvd_id'].nunique()} entities, {out['parent'].nunique()} parents)")


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_collect_bigtech_orbis.py -v`
Expected: PASS (2 tests). (`main()` is exercised for real in Task 6.)

- [ ] **Step 5: Commit**

```bash
git add scripts/collect_bigtech_orbis.py tests/test_collect_bigtech_orbis.py
git commit -m "thesis: Big Tech Orbis collector (xlsx corporate-group exports -> tidy long CSV)

Co-Authored-By: Claude Opus 4.8 (1M context) <noreply@anthropic.com>"
```

---

### Task 3: CSO macro collector (modified GNI* + headline GDP)

**Files:**
- Create: `scripts/collect_cso_macro.py`
- Test: `tests/test_collect_cso_macro.py`
- Output: `data/ie/cso/cso_macro.csv`

**Interfaces:**
- Produces: `parse_jsonstat(payload: dict, value_label: str) -> dict[int, float]` (year→value); `main()` writing `data/ie/cso/cso_macro.csv` with columns `year, gnistar_eur_m, gdp_eur_m`.

> **Implementation note — verify before coding the fetch.** Ireland's CSO publishes National Income & Expenditure via the **PxStat JSON-stat API** (`https://ware.cso.ie/.../PxStat...` / `data.cso.ie` read API). The exact **table codes** for modified GNI\* and headline GDP (current prices, annual) must be looked up in the live PxStat catalogue at implementation time — do **not** hard-code a guessed code. Record the resolved codes in a module docstring comment.

- [ ] **Step 1: Write the failing test** (parser tested against a minimal JSON-stat fixture; no network)

```python
# tests/test_collect_cso_macro.py
import collect_cso_macro as cso


def test_parse_jsonstat_year_value():
    payload = {
        "dimension": {
            "TLIST(A1)": {"category": {"index": {"2022": 0, "2023": 1},
                                       "label": {"2022": "2022", "2023": "2023"}}},
        },
        "id": ["TLIST(A1)"], "size": [2],
        "value": [273000.0, 312000.0],
    }
    out = cso.parse_jsonstat(payload, value_label="modified GNI")
    assert out[2022] == 273000.0 and out[2023] == 312000.0
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_collect_cso_macro.py -v`
Expected: FAIL — `ModuleNotFoundError`.

- [ ] **Step 3: Write minimal implementation**

```python
# scripts/collect_cso_macro.py
"""Download IE modified GNI* and headline GDP annual series (current prices, EUR
million) from the CSO PxStat JSON-stat read API into data/ie/cso/cso_macro.csv.

Table codes (resolved against the live PxStat catalogue at implementation,
NOT guessed):
    GNISTAR_TABLE = "<verify>"   # modified GNI*, annual, current prices
    GDP_TABLE     = "<verify>"   # GDP at current market prices, annual
"""
from pathlib import Path

import pandas as pd
import requests

BASE = Path(__file__).resolve().parent.parent
OUT_CSV = BASE / "data" / "ie" / "cso" / "cso_macro.csv"
YEARS = list(range(2018, 2026))
API = "https://ware.cso.ie/api/nemo/ReadDataset/{code}/JSON-stat/2.0/en"  # verify host
GNISTAR_TABLE = "VERIFY_AT_IMPL"
GDP_TABLE = "VERIFY_AT_IMPL"


def parse_jsonstat(payload, value_label=""):
    """Return {year:int -> value:float} from a single-time-dimension JSON-stat 2.0."""
    tdim = next(d for d in payload["id"] if d.upper().startswith("TLIST"))
    idx = payload["dimension"][tdim]["category"]["index"]
    # idx maps year-string -> position in the flat value array (single dimension)
    values = payload["value"]
    out = {}
    for ystr, pos in idx.items():
        try:
            y = int(str(ystr)[:4])
        except ValueError:
            continue
        v = values[pos] if isinstance(values, list) else values.get(str(pos))
        if v is not None:
            out[y] = float(v)
    return out


def _fetch(code):
    r = requests.get(API.format(code=code), timeout=60)
    r.raise_for_status()
    return r.json()


def main():
    gni = parse_jsonstat(_fetch(GNISTAR_TABLE))
    gdp = parse_jsonstat(_fetch(GDP_TABLE))
    rows = [{"year": y, "gnistar_eur_m": gni.get(y), "gdp_eur_m": gdp.get(y)}
            for y in YEARS]
    out = pd.DataFrame(rows)
    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT_CSV, index=False)
    print(f"Wrote {OUT_CSV}\n{out.to_string(index=False)}")


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run test, then resolve table codes + live fetch**

Run: `pytest tests/test_collect_cso_macro.py -v` → Expected: PASS (1 test).
Then, at implementation: look up the two PxStat table codes in the live catalogue, fill `GNISTAR_TABLE`/`GDP_TABLE` and confirm `API` host, run `python scripts/collect_cso_macro.py`, and verify `cso_macro.csv` has 8 rows (2018–2025) with non-null GNI\* and GDP for at least 2018–2024 (2025 may be provisional/absent → leave NaN, do not impute).

- [ ] **Step 5: Commit**

```bash
git add scripts/collect_cso_macro.py tests/test_collect_cso_macro.py data/ie/cso/cso_macro.csv
git commit -m "thesis: CSO macro collector (modified GNI* + headline GDP via PxStat JSON-stat)

Co-Authored-By: Claude Opus 4.8 (1M context) <noreply@anthropic.com>"
```

---

### Task 4: lobbying.ie collector (IV4 activity, IV5 reach)

**Files:**
- Create: `scripts/collect_lobbying_ie.py`
- Test: `tests/test_collect_lobbying_ie.py`
- Output: `data/ie/lobbying_ie/lobbying_bigtech.csv`

**Interfaces:**
- Produces: `SENIOR_DPO_PATTERNS` (list); `count_returns(records: list[dict]) -> int`; `senior_reach(records: list[dict]) -> int` (distinct senior public officials lobbied); `firm_period_rows(records, firm_id) -> list[dict]` → `firm_id, year, iv4_lobby_activity, iv5_lobby_reach`; `main()` writing `lobbying_bigtech.csv`.

> **Implementation note — verify access path.** lobbying.ie exposes returns via its public register search (and a results export). Confirm the **search endpoint / export format** and the firm name strings (Google Ireland, Meta, Microsoft Ireland, Apple, TikTok, Amazon, etc.) live at implementation; do not assume an API shape. IV5 "senior DPO" = Minister / Secretary-General / special adviser per the Regulation of Lobbying Act 2015 designated-public-official categories.

- [ ] **Step 1: Write the failing test** (pure aggregation tested against fixture records)

```python
# tests/test_collect_lobbying_ie.py
import collect_lobbying_ie as lob


RECS = [
    {"firm": "meta", "year": 2022, "dpo_name": "Minister for Enterprise",
     "dpo_role": "Minister"},
    {"firm": "meta", "year": 2022, "dpo_name": "Secretary General, D/Taoiseach",
     "dpo_role": "Secretary General"},
    {"firm": "meta", "year": 2022, "dpo_name": "Minister for Enterprise",
     "dpo_role": "Minister"},  # duplicate official, same period
]


def test_count_returns():
    assert lob.count_returns(RECS) == 3


def test_senior_reach_distinct():
    # two distinct senior officials despite 3 returns
    assert lob.senior_reach(RECS) == 2


def test_firm_period_rows():
    rows = lob.firm_period_rows(RECS, "meta")
    r = [x for x in rows if x["year"] == 2022][0]
    assert r["iv4_lobby_activity"] == 3 and r["iv5_lobby_reach"] == 2
    assert r["firm_id"] == "meta"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_collect_lobbying_ie.py -v`
Expected: FAIL — `ModuleNotFoundError`.

- [ ] **Step 3: Write minimal implementation**

```python
# scripts/collect_lobbying_ie.py
"""Collect lobbying.ie returns for the 13 Big Tech firms -> per firm-year IV4
(return count) and IV5 (distinct senior designated public officials lobbied).

Register access path + firm name strings VERIFIED at implementation (see plan).
"""
from collections import defaultdict
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
OUT_CSV = BASE / "data" / "ie" / "lobbying_ie" / "lobbying_bigtech.csv"

# Regulation of Lobbying Act 2015 designated senior categories
SENIOR_DPO_PATTERNS = ["minister", "secretary general", "special adviser",
                       "special advisor"]

# firm name strings on lobbying.ie -> firm_id (verified/extended at impl)
FIRM_NAME_MAP = {}  # e.g. {"Google Ireland Limited": "alphabet", ...}


def count_returns(records):
    return len(records)


def senior_reach(records):
    seen = set()
    for r in records:
        role = str(r.get("dpo_role", "")).lower()
        if any(p in role for p in SENIOR_DPO_PATTERNS):
            seen.add(str(r.get("dpo_name", "")).strip().lower())
    return len(seen)


def firm_period_rows(records, firm_id):
    by_year = defaultdict(list)
    for r in records:
        by_year[int(r["year"])].append(r)
    return [{"firm_id": firm_id, "year": y,
             "iv4_lobby_activity": count_returns(rs),
             "iv5_lobby_reach": senior_reach(rs)}
            for y, rs in sorted(by_year.items())]


def fetch_firm_returns(firm_name):
    """Live register fetch -> list[dict] with keys firm,year,dpo_name,dpo_role.
    Implemented at Task 4 impl against the verified lobbying.ie register."""
    raise NotImplementedError("fill in at implementation against lobbying.ie")


def main():
    rows = []
    for firm_name, firm_id in FIRM_NAME_MAP.items():
        recs = fetch_firm_returns(firm_name)
        rows.extend(firm_period_rows(recs, firm_id))
    out = pd.DataFrame(rows)
    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT_CSV, index=False)
    print(f"Wrote {OUT_CSV} ({len(out)} firm-period rows)")


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run test, then live collection**

Run: `pytest tests/test_collect_lobbying_ie.py -v` → Expected: PASS (3 tests).
At implementation: fill `FIRM_NAME_MAP` + `fetch_firm_returns` against the verified register, run `python scripts/collect_lobbying_ie.py`, verify `lobbying_bigtech.csv` has rows for firms with returns (firms/years with no returns are simply absent → assembler fills `iv4=0`).

- [ ] **Step 5: Commit**

```bash
git add scripts/collect_lobbying_ie.py tests/test_collect_lobbying_ie.py data/ie/lobbying_ie/lobbying_bigtech.csv
git commit -m "thesis: lobbying.ie collector (IV4 activity, IV5 senior-official reach)

Co-Authored-By: Claude Opus 4.8 (1M context) <noreply@anthropic.com>"
```

---

### Task 5: DV layer — Enforcement Tracker alias map + EDPB Article-65 corpus

**Files:**
- Create: `data/ie/noyb_edpb/edpb_art65_corpus.csv` (hand-curated from public EDPB binding decisions)
- Modify: this logic lives inside the assembler (Task 7); this task builds + tests the alias map and the EDPB corpus file as standalone fixtures consumed there.
- Test: `tests/test_bigtech_dv.py`

**Interfaces:**
- Produces: `BIGTECH_FINE_ALIASES: dict[str,str]` (Enforcement-Tracker controller string → firm_id) and `load_bigtech_fines() -> pd.DataFrame[firm_id, year, dv1_enf_count, dv2_fine_amount, dv2_fine_ccy, dv_match_basis]`, both defined in `scripts/assemble_bigtech_panel.py` (created in Task 7). To keep Task 5 independently testable, put these two in a small module `scripts/bigtech_dv.py` and have the assembler import them.

- [ ] **Step 1: Create the EDPB Article-65 corpus file** (public, verified per entry 39)

```csv
# data/ie/noyb_edpb/edpb_art65_corpus.csv
firm_id,year,binding_decision,dv2_draft_eur,dv2_final_eur,note
meta,2022,EDPB 2/2022,,405000000,Instagram child data; draft vs final from BD 2/2022
meta,2023,EDPB 3/2022,,210000000,Facebook legal basis (part of Jan-2023 390m)
meta,2023,EDPB 4/2022,,180000000,Instagram legal basis (part of Jan-2023 390m)
meta,2023,EDPB 1/2023,,1200000000,Facebook SCC/IDTO May-2023
```

> Fill `dv2_draft_eur` with the DPC's **draft** fine as recorded in each EDPB binding decision PDF (verify each figure against the public PDF at implementation; leave blank where the BD does not state a numeric draft). Add WhatsApp (BD 1/2021, 5/2022) and TikTok rows as the PDFs confirm. This file is the **only** source of `dv2_draft` (Article-65 corpus only, per entry 40).

- [ ] **Step 2: Write the failing test**

```python
# tests/test_bigtech_dv.py
import bigtech_dv as dv


def test_alias_map_covers_name_variants():
    assert dv.BIGTECH_FINE_ALIASES["Meta Platforms Ireland Limited"] == "meta"
    assert dv.BIGTECH_FINE_ALIASES["Facebook Ireland Limited"] == "meta"
    assert dv.BIGTECH_FINE_ALIASES["WhatsApp Ireland Limited"] == "meta"
    assert dv.BIGTECH_FINE_ALIASES["Twitter International Company"] == "xcorp"
    assert dv.BIGTECH_FINE_ALIASES["TikTok Technology Limited"] == "bytedance"
    assert dv.BIGTECH_FINE_ALIASES["LinkedIn Ireland Unlimited Company"] == "microsoft"


def test_load_bigtech_fines_aggregates():
    fines = dv.load_bigtech_fines()
    got = {(r.firm_id, int(r.year)): (int(r.dv1_enf_count), float(r.dv2_fine_amount))
           for r in fines.itertuples()}
    # Meta 2023 EUR1.2bn decision present and mapped to 'meta'
    assert ("meta", 2023) in got
    assert (fines["dv2_fine_ccy"] == "EUR").all()
    # every mapped firm_id is one of the 13
    assert set(fines["firm_id"]) <= {
        "alphabet","apple","bytedance","meta","microsoft","pdd","pinterest",
        "roadget","xcorp","amazon","booking","snap","alibaba"}
```

- [ ] **Step 3: Run test to verify it fails**

Run: `pytest tests/test_bigtech_dv.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'bigtech_dv'`.

- [ ] **Step 4: Write minimal implementation**

```python
# scripts/bigtech_dv.py
"""DV1/DV2 for the Big Tech panel from the GDPR Enforcement Tracker (Ireland
rows), via a controller-name -> firm_id alias map. Cross-checked against the DPC
decisions database in Task 6 (independent corroboration, different source)."""
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
ENF_TRACKER = BASE / "data" / "eu" / "enforcement" / "enforcement_tracker.csv"

BIGTECH_FINE_ALIASES = {
    "Meta Platforms Ireland Limited": "meta",
    "Meta Platforms Ireland Ltd.": "meta",
    "Facebook Ireland Limited": "meta",
    "WhatsApp Ireland Limited": "meta",
    "Instagram": "meta",
    "Twitter International Company": "xcorp",
    "Twitter International Unlimited Company": "xcorp",
    "TikTok Technology Limited": "bytedance",
    "TikTok": "bytedance",
    "LinkedIn Ireland Unlimited Company": "microsoft",
    "Google Ireland Limited": "alphabet",
    "Google": "alphabet",
    # extend at impl as the tracker/decisions DB confirm exact strings
}


def load_bigtech_fines():
    df = pd.read_csv(ENF_TRACKER)
    ie = df[df["authority"].astype(str)
            .str.contains("Ireland", case=False, na=False)].copy()
    ie["firm_id"] = ie["controller"].astype(str).str.strip().map(BIGTECH_FINE_ALIASES)
    ie = ie[ie["firm_id"].notna()].copy()
    ie["year"] = pd.to_numeric(ie["year"], errors="coerce").astype("Int64")
    ie["amt"] = pd.to_numeric(ie["fine_eur_numeric"], errors="coerce").fillna(0.0)
    if ie["year"].isna().any():
        raise ValueError(f"unparseable year:\n{ie[ie['year'].isna()]}")
    grp = (ie.groupby(["firm_id", "year"])
             .agg(dv1_enf_count=("amt", "size"),
                  dv2_fine_amount=("amt", "sum"),
                  dv_match_basis=("controller",
                                  lambda s: " | ".join(sorted(set(s)))))
             .reset_index())
    grp["year"] = grp["year"].astype(int)
    grp["dv2_fine_ccy"] = "EUR"
    return grp[["firm_id", "year", "dv1_enf_count", "dv2_fine_amount",
                "dv2_fine_ccy", "dv_match_basis"]]
```

- [ ] **Step 5: Run test to verify it passes**

Run: `pytest tests/test_bigtech_dv.py -v`
Expected: PASS (2 tests). If a name variant in the tracker is missed, the test surfaces it — extend `BIGTECH_FINE_ALIASES` and re-run.

- [ ] **Step 6: Commit**

```bash
git add scripts/bigtech_dv.py tests/test_bigtech_dv.py data/ie/noyb_edpb/edpb_art65_corpus.csv
git commit -m "thesis: Big Tech DV layer (Enforcement Tracker alias map + EDPB Art-65 corpus)

Co-Authored-By: Claude Opus 4.8 (1M context) <noreply@anthropic.com>"
```

---

## Phase B — interactive Orbis collection (Sarah logged in)

### Task 6: Authenticated Orbis pull + run collector + cross-check DVs

**Files:**
- Create: `data/ie/orbis_bigtech_2026-06-19/<PARENT>.xlsx` (13 files) + `bigtech_orbis_tidy.csv` + `README.md`
- Modify: `scripts/bigtech_entity_class.py` (fill confirmed `MAIN_ESTABLISHMENTS` BvD IDs); `scripts/collect_bigtech_orbis.py` (`PARENT_FROM_STEM`)

> **This task is interactive and not subagent-friendly** — it needs Sarah's authenticated Orbis Europe session via Playwright MCP. Do it in the main session with Sarah present.

- [ ] **Step 1: Establish authenticated Orbis Europe session** (Playwright MCP; Sarah's TCD login).

- [ ] **Step 2: For each of the 13 parents** (spec §3): resolve GUO BvD ID → corporate-group view → filter `country = IE` → custom Excel export selecting columns: `BvD ID number`, `Company name`, `NACE Rev. 2 core code`, `Country ISO code`, ownership status, and **yearly** `Operating revenue (Turnover) EUR 2018..2025` + `Number of employees 2018..2025`. Also capture the GUO-consolidated parent turnover + employees (for `ctl1_global_size`) into the README or a `bigtech_guo_size.csv`. Save each as `<PARENT>.xlsx` in `data/ie/orbis_bigtech_2026-06-19/`.

- [ ] **Step 3: Verify the real Orbis headers** match the Task-2 resolvers (open one xlsx, confirm `Operating revenue (Turnover) ... 2024` and NACE column names). Adjust `find_turnover_col`/`_col(... "nace")` prefixes if the template differs. Fill `PARENT_FROM_STEM`.

- [ ] **Step 4: Confirm `MAIN_ESTABLISHMENTS`** — from the pull + EDPB OSS register, record each firm's named GDPR main establishment BvD ID and add to `bigtech_entity_class.MAIN_ESTABLISHMENTS`. Re-run `pytest tests/test_bigtech_entity_class.py`.

- [ ] **Step 5: Run the collector** on real data.

Run: `python scripts/collect_bigtech_orbis.py`
Expected: `bigtech_orbis_tidy.csv` written; print shows ≥13 parents and a plausible entity count (April pull had 37 IE entities; expect ≥ that). Spot-check Meta/Microsoft/Apple rows have non-null turnover for recent years.

- [ ] **Step 6: Cross-check DV1/DV2 against the DPC decisions database** (`dataprotection.ie/en/dpc-guidance/decisions/`): fetch the decisions list, confirm each Big Tech `dv1_enf_count>0` firm-year in `load_bigtech_fines()` corresponds to a published DPC decision; log any Tracker-only or DB-only discrepancies in the Orbis dir README. Extend `BIGTECH_FINE_ALIASES` for any missed controller strings.

- [ ] **Step 7: Write `data/ie/orbis_bigtech_2026-06-19/README.md`** — pull date, GUO BvD IDs resolved per parent, per-parent IE entity counts, any restructure/continuity notes (Apple/ByteDance/X/PDD/SHEIN), and the DV cross-check result.

- [ ] **Step 8: Commit** (data + the two filled modules)

```bash
git add data/ie/orbis_bigtech_2026-06-19/ scripts/bigtech_entity_class.py scripts/collect_bigtech_orbis.py
git commit -m "thesis: Big Tech Orbis corporate-group pull (13 parents, EUR yearly history) + tidy CSV

Co-Authored-By: Claude Opus 4.8 (1M context) <noreply@anthropic.com>"
```

---

## Phase C — assembler, validation, documentation

### Task 7: Assemble the 104-row Big Tech panel

**Files:**
- Create: `scripts/assemble_bigtech_panel.py`
- Test: `tests/test_assemble_bigtech_panel.py`
- Output: `data/ie/processed/bigtech_panel.csv`

**Interfaces:**
- Consumes: `bigtech_entity_class.classify_entity` + constants (Task 1); `bigtech_dv.load_bigtech_fines` + `BIGTECH_FINE_ALIASES` (Task 5); `bigtech_orbis_tidy.csv` (Task 6); `cso_macro.csv` (Task 3); `lobbying_bigtech.csv` (Task 4); `edpb_art65_corpus.csv` (Task 5).
- Produces: `FIRMS` (13-firm dict with `dpc_lsa_flag`), `YEARS`, `load_orbis_layers() -> pd.DataFrame`, `build_panel() -> pd.DataFrame`, `validate(p)`, `main()`; output column order per spec §9.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_assemble_bigtech_panel.py
import pandas as pd
import assemble_bigtech_panel as m


def test_firm_and_year_constants():
    assert m.YEARS == list(range(2018, 2026))
    assert len(m.FIRMS) == 13
    lsa1 = {k for k, v in m.FIRMS.items() if v["dpc_lsa_flag"] == 1}
    lsa0 = {k for k, v in m.FIRMS.items() if v["dpc_lsa_flag"] == 0}
    assert len(lsa1) == 9 and len(lsa0) == 4
    assert lsa0 == {"amazon", "booking", "snap", "alibaba"}


def test_wedge_and_layers():
    p = m.build_panel()
    assert len(p) == 104
    # wedge == receipts/employment where both present
    sub = p[p["iv1_ie_receipts"].notna() & p["iv3_ie_employment"].notna()
            & (p["iv3_ie_employment"] > 0)]
    for r in sub.itertuples():
        assert abs(r.wedge_rev_per_emp - (r.iv1_ie_receipts / r.iv3_ie_employment)) < 1e-6
    # holding + staffed == total receipts where layers present
    lay = p[p["iv1_holding_receipts"].notna() & p["iv1_staffed_receipts"].notna()]
    for r in lay.itertuples():
        assert abs((r.iv1_holding_receipts + r.iv1_staffed_receipts)
                   - r.iv1_ie_receipts) < 1.0


def test_schema_concat_compat_with_control():
    p = m.build_panel()
    ctrl = pd.read_csv("data/ie/processed/control_cohort_panel.csv")
    shared = set(ctrl.columns) & set(p.columns)
    # every control column exists in the bigtech panel
    assert set(ctrl.columns) <= set(p.columns)
    # sample tag distinguishes
    assert (p["sample"] == "bigtech").all()
    assert (p["iv1_ccy"] == "EUR").all() and (p["dv2_fine_ccy"] == "EUR").all()


def test_lsa_partition_and_dv_resolves_to_entity():
    p = m.build_panel()
    assert set(p.loc[p.ctl5_dpc_lsa_flag == 0, "firm_id"]) == \
        {"amazon", "booking", "snap", "alibaba"}
    m.validate(p)  # full fail-loud validation passes
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_assemble_bigtech_panel.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'assemble_bigtech_panel'`.

- [ ] **Step 3: Write the implementation**

```python
# scripts/assemble_bigtech_panel.py
"""Assemble the 13-firm Big Tech panel (firm x year, 2018-2025 = 104 rows).

Spec: docs/superpowers/specs/2026-06-19-bigtech-panel-design.md
Sources (all read-only):
- data/ie/orbis_bigtech_2026-06-19/bigtech_orbis_tidy.csv   (IV1/IV3/layers/wedge)
- data/ie/cso/cso_macro.csv                                  (IV2/IV2_gdp)
- data/ie/lobbying_ie/lobbying_bigtech.csv                   (IV4/IV5)
- data/eu/enforcement/enforcement_tracker.csv  (via bigtech_dv)  (DV1/DV2)
- data/ie/noyb_edpb/edpb_art65_corpus.csv                    (dv2_draft, ctl6)
Currency: turnover/fines in EUR (th EUR for receipts).
"""
from pathlib import Path

import numpy as np
import pandas as pd

import bigtech_entity_class as cls
from bigtech_dv import load_bigtech_fines

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data"
ORBIS_TIDY = DATA / "ie" / "orbis_bigtech_2026-06-19" / "bigtech_orbis_tidy.csv"
CSO = DATA / "ie" / "cso" / "cso_macro.csv"
LOBBY = DATA / "ie" / "lobbying_ie" / "lobbying_bigtech.csv"
ART65 = DATA / "ie" / "noyb_edpb" / "edpb_art65_corpus.csv"
GUO_SIZE = DATA / "ie" / "orbis_bigtech_2026-06-19" / "bigtech_guo_size.csv"
OUT = DATA / "ie" / "processed" / "bigtech_panel.csv"

YEARS = list(range(2018, 2026))
IV1_CCY = "EUR"
DV2_CCY = "EUR"

FIRMS = {
    "alphabet":  {"label": "Alphabet/Google", "dpc_lsa_flag": 1},
    "apple":     {"label": "Apple",           "dpc_lsa_flag": 1},
    "bytedance": {"label": "ByteDance/TikTok", "dpc_lsa_flag": 1},
    "meta":      {"label": "Meta",            "dpc_lsa_flag": 1},
    "microsoft": {"label": "Microsoft",       "dpc_lsa_flag": 1},
    "pdd":       {"label": "PDD/Temu",        "dpc_lsa_flag": 1},
    "pinterest": {"label": "Pinterest",       "dpc_lsa_flag": 1},
    "roadget":   {"label": "Roadget/SHEIN",   "dpc_lsa_flag": 1},
    "xcorp":     {"label": "X Corp",          "dpc_lsa_flag": 1},
    "amazon":    {"label": "Amazon",          "dpc_lsa_flag": 0},
    "booking":   {"label": "Booking Holdings","dpc_lsa_flag": 0},
    "snap":      {"label": "Snap",            "dpc_lsa_flag": 0},
    "alibaba":   {"label": "Alibaba",         "dpc_lsa_flag": 0},
}


def load_orbis_layers():
    """Per (firm, year): total/holding/staffed receipts, total employment, wedge."""
    t = pd.read_csv(ORBIS_TIDY, dtype={"bvd_id": str, "nace_code": str})
    # representative (across-year max) per entity, for time-invariant classify
    rep = (t.groupby(["parent", "bvd_id", "nace_code"])
             .agg(rep_turn=("turnover_th_eur", "max"),
                  rep_emp=("employees", "max")).reset_index())
    rep["tag"] = rep.apply(lambda r: cls.classify_entity(
        r.bvd_id, r.nace_code, r.rep_turn, r.rep_emp), axis=1)
    tag = dict(zip(rep["bvd_id"], rep["tag"]))
    t["tag"] = t["bvd_id"].map(tag)
    recs = []
    for fid in FIRMS:
        sub = t[t["parent"] == fid]
        for y in YEARS:
            sy = sub[sub["year"] == y]
            tot = sy["turnover_th_eur"].sum(min_count=1)
            emp = sy["employees"].sum(min_count=1)
            hold = sy.loc[sy.tag == "holding", "turnover_th_eur"].sum(min_count=1)
            staff = sy.loc[sy.tag == "operating", "turnover_th_eur"].sum(min_count=1)
            wedge = (tot / emp) if (pd.notna(tot) and pd.notna(emp) and emp > 0) else np.nan
            recs.append({"firm_id": fid, "year": y,
                         "iv1_ie_receipts": tot, "iv3_ie_employment": emp,
                         "iv1_holding_receipts": hold, "iv1_staffed_receipts": staff,
                         "wedge_rev_per_emp": wedge,
                         "iv_source": ("orbis_bigtech_2026-06-19"
                                       if pd.notna(tot) or pd.notna(emp) else None),
                         "iv_rule": "total_ie_sum"})
    return pd.DataFrame(recs)


def load_cso():
    if not CSO.exists():
        return pd.DataFrame(columns=["year", "gnistar_eur_m", "gdp_eur_m"])
    return pd.read_csv(CSO)


def load_lobby():
    if not LOBBY.exists():
        return pd.DataFrame(columns=["firm_id", "year", "iv4_lobby_activity",
                                     "iv5_lobby_reach"])
    return pd.read_csv(LOBBY)


def load_art65():
    if not ART65.exists():
        return pd.DataFrame(columns=["firm_id", "year", "dv2_draft_eur"])
    a = pd.read_csv(ART65, comment="#")
    return (a.groupby(["firm_id", "year"])
              .agg(dv2_draft=("dv2_draft_eur", "sum")).reset_index())


def load_imputation_benchmark():
    """Benchmark th-EUR receipts per employee from control-cohort real operators.
    Anchored to Vodafone IE (telecoms operating). Sensitivity-checked in robustness."""
    ctrl = pd.read_csv(DATA / "ie" / "processed" / "control_cohort_panel.csv")
    v = ctrl[(ctrl.firm_id == "vodafone_ie")
             & ctrl.iv1_ie_receipts.notna() & ctrl.iv3_ie_employment.notna()
             & (ctrl.iv3_ie_employment > 0)]
    if v.empty:
        return np.nan
    return float((v.iv1_ie_receipts / v.iv3_ie_employment).median())


def build_panel():
    grid = pd.DataFrame([(f, y) for f in FIRMS for y in YEARS],
                        columns=["firm_id", "year"])
    grid["firm_label"] = grid["firm_id"].map(lambda f: FIRMS[f]["label"])
    grid["sample"] = "bigtech"

    p = grid.merge(load_orbis_layers(), on=["firm_id", "year"], how="left")

    fines = load_bigtech_fines()
    p = p.merge(fines, on=["firm_id", "year"], how="left")
    p["dv1_enf_count"] = p["dv1_enf_count"].fillna(0).astype(int)
    p["dv2_fine_amount"] = p["dv2_fine_amount"].fillna(0.0)
    p["dv2_fine_ccy"] = DV2_CCY
    p["dv3_proc_days"] = np.nan      # deferred (inquiry-duration), entry 40
    p["dv4_conv_ratio"] = np.nan     # descriptive only, entry 40

    p = p.merge(load_art65(), on=["firm_id", "year"], how="left")
    p["dv2_draft"] = p["dv2_draft"].fillna(np.nan)
    p["ctl6_art65_flag"] = p["dv2_draft"].notna().astype(int)

    cso = load_cso()
    gni = dict(zip(cso.get("year", []), cso.get("gnistar_eur_m", [])))
    gdp = dict(zip(cso.get("year", []), cso.get("gdp_eur_m", [])))
    # receipts th EUR -> EUR m = /1000; GNI*/GDP already EUR m
    p["iv2_receipts_over_gnistar"] = p.apply(
        lambda r: (r.iv1_ie_receipts / 1000.0) / gni[r.year]
        if pd.notna(r.iv1_ie_receipts) and gni.get(r.year) else np.nan, axis=1)
    p["iv2_gdp"] = p.apply(
        lambda r: (r.iv1_ie_receipts / 1000.0) / gdp[r.year]
        if pd.notna(r.iv1_ie_receipts) and gdp.get(r.year) else np.nan, axis=1)

    p = p.merge(load_lobby(), on=["firm_id", "year"], how="left")
    p["iv4_lobby_activity"] = p["iv4_lobby_activity"].fillna(0).astype(int)
    p["iv5_lobby_reach"] = p["iv5_lobby_reach"].fillna(0).astype(int)
    p["iv6_eu_tr_spend"] = np.nan    # joined from data/eu/lobbying in alignment step

    bench = load_imputation_benchmark()
    p["imputation_benchmark"] = bench
    p["iv1_local_imputed"] = p["iv3_ie_employment"] * bench
    p["iv1_routed_imputed"] = (p["iv1_ie_receipts"] - p["iv1_local_imputed"]).clip(lower=0)

    p["iv1_ccy"] = IV1_CCY
    p["ctl1_global_size"] = np.nan   # filled from bigtech_guo_size.csv if present
    if GUO_SIZE.exists():
        g = pd.read_csv(GUO_SIZE)  # cols: firm_id, year, guo_turnover_th_eur
        gmap = {(r.firm_id, int(r.year)): r.guo_turnover_th_eur for r in g.itertuples()}
        p["ctl1_global_size"] = p.apply(
            lambda r: gmap.get((r.firm_id, r.year), np.nan), axis=1)
    p["ctl2_dpc_budget"] = np.nan    # deferred
    p["ctl2_dpc_headcount"] = np.nan
    p["ctl3_oss_share"] = np.nan     # populated from DV cross-check where determinable
    p["ctl5_dpc_lsa_flag"] = p["firm_id"].map(lambda f: FIRMS[f]["dpc_lsa_flag"])

    cols = ["firm_id", "firm_label", "year", "sample",
            "dv1_enf_count", "dv2_fine_amount", "dv2_fine_ccy",
            "dv3_proc_days", "dv4_conv_ratio", "dv2_draft",
            "iv1_ie_receipts", "iv1_ccy", "iv2_receipts_over_gnistar", "iv2_gdp",
            "iv3_ie_employment", "wedge_rev_per_emp",
            "iv1_holding_receipts", "iv1_staffed_receipts",
            "iv1_local_imputed", "iv1_routed_imputed", "imputation_benchmark",
            "iv4_lobby_activity", "iv5_lobby_reach", "iv6_eu_tr_spend",
            "ctl1_global_size", "ctl2_dpc_budget", "ctl2_dpc_headcount",
            "ctl3_oss_share", "ctl5_dpc_lsa_flag", "ctl6_art65_flag",
            "iv_source", "dv_match_basis", "iv_rule"]
    return p[cols].sort_values(["firm_id", "year"]).reset_index(drop=True)


def validate(p):
    assert len(p) == 104, f"expected 104 rows, got {len(p)}"
    for fid in FIRMS:
        ys = sorted(p[p.firm_id == fid]["year"].tolist())
        assert ys == YEARS, f"{fid} year gap: {ys}"
    assert (p["ctl5_dpc_lsa_flag"] == 1).sum() == 9 * len(YEARS)
    assert (p["ctl5_dpc_lsa_flag"] == 0).sum() == 4 * len(YEARS)
    assert (p["iv1_ccy"] == IV1_CCY).all()
    assert (p["dv2_fine_ccy"] == DV2_CCY).all()
    m = p["iv1_ie_receipts"].notna() & p["iv3_ie_employment"].notna() & (p["iv3_ie_employment"] > 0)
    assert np.allclose(p.loc[m, "wedge_rev_per_emp"],
                       p.loc[m, "iv1_ie_receipts"] / p.loc[m, "iv3_ie_employment"])
    has_iv = p["iv1_ie_receipts"].notna() | p["iv3_ie_employment"].notna()
    assert p.loc[has_iv, "iv_source"].notna().all(), "IV cell without iv_source"
    # every fined firm-year has at least one IE entity in the tidy pull
    if ORBIS_TIDY.exists():
        tidy = pd.read_csv(ORBIS_TIDY)
        firms_with_entities = set(tidy["parent"])
        for fid in set(p.loc[p.dv1_enf_count > 0, "firm_id"]):
            assert fid in firms_with_entities, f"{fid} fined but no IE entity pulled"


def main():
    p = build_panel()
    validate(p)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    p.to_csv(OUT, index=False)
    print(f"Wrote {OUT} ({len(p)} rows)")
    cov = (p.assign(has_iv=p.iv1_ie_receipts.notna())
             .groupby("firm_id")
             .agg(fine_years=("dv1_enf_count", lambda s: int((s > 0).sum())),
                  iv1_years=("has_iv", "sum"),
                  med_wedge=("wedge_rev_per_emp", "median"))
             .reset_index())
    print(cov.to_string(index=False))


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_assemble_bigtech_panel.py -v`
Expected: PASS (4 tests). Then `python scripts/assemble_bigtech_panel.py` → writes `bigtech_panel.csv` (104 rows) and prints per-firm coverage + median wedge.

- [ ] **Step 5: Run the full suite + re-run for idempotency**

Run: `pytest tests/ -v && python scripts/assemble_bigtech_panel.py && python scripts/assemble_bigtech_panel.py`
Expected: all tests green; two assembler runs produce identical output (idempotent).

- [ ] **Step 6: Commit**

```bash
git add scripts/assemble_bigtech_panel.py tests/test_assemble_bigtech_panel.py data/ie/processed/bigtech_panel.csv
git commit -m "thesis: assemble Big Tech 104-row panel (3-track footprint, wedge, DV1/DV2, IV2/IV4/IV5)

Co-Authored-By: Claude Opus 4.8 (1M context) <noreply@anthropic.com>"
```

---

### Task 8: PROCESS_LOG entry + staleness sweep + MemPalace filing

**Files:**
- Modify: `PROCESS_LOG.md` (append entry 41), `CLAUDE.md` (mark Big Tech panel built; update repo-structure tree)

- [ ] **Step 1: Append PROCESS_LOG entry 41** documenting: parent-resolution method resolved (closes entry-31 follow-up #6); the three-track footprint + wedge decision and why the binary classification was demoted; the rule-based classification thresholds (locked + sensitivity-checked); EUR-pull currency resolution; DV layer per entry 40; what was populated vs. deferred (DV3/Ctl2 NaN); the NaN-for-controls schema decision; the imputation benchmark anchor. Cross-reference spec + plan + entries 31/32/34/36/38/40.

- [ ] **Step 2: Run the staleness check** for any docs naming the Big Tech panel as "in-progress/TBD".

Run: invoke `research-check-staleness` skill (or `grep -rn "parent-resolution method TBD\|Big Tech panel build is in-progress\|Big Tech panel — parent" draft/ docs/ CLAUDE.md PROCESS_LOG.md`).
Expected: update Ch B §4 status language + entry-31 follow-up #6 to "resolved (entry 41)".

- [ ] **Step 3: File the decision to MemPalace** (`wing=asds_thesis, room=decisions`) per the PROCESS_LOG dual-store rule, and write a session diary entry.

- [ ] **Step 4: Commit**

```bash
git add PROCESS_LOG.md CLAUDE.md draft/
git commit -m "thesis: PROCESS_LOG entry 41 (Big Tech panel built); staleness sweep

Co-Authored-By: Claude Opus 4.8 (1M context) <noreply@anthropic.com>"
```

---

## Self-review (spec coverage)

- Spec §3 roster → Task 7 `FIRMS` (13, 9/4 partition) ✔
- Spec §4 Orbis pull (EUR, yearly, isolated dir) → Task 6 ✔
- Spec §5 classification rule (NACE + floor + main-establishment + rev/emp) → Task 1 ✔
- Spec §6 three-track footprint + wedge + decomposition + imputation → Task 7 `load_orbis_layers` + imputation ✔; IV2 dual denominator → Task 3 + Task 7 ✔; IV4/IV5 → Task 4 ✔; IV6 → deferred (assembler NaN, alignment step) — noted §14-adjacent ✔; ctl1 → Task 6/7 ✔
- Spec §7 DV layer (alias map, DPC cross-check, dv2_draft Art-65, dv3/dv4 NaN) → Tasks 5/6/7 ✔
- Spec §8 controls → Task 7 (ctl5/ctl6 populated; ctl2/ctl3 NaN/deferred) ✔
- Spec §9 schema + NaN decision → Task 7 column order + `test_schema_concat_compat_with_control` ✔
- Spec §11 validation → Task 7 `validate()` ✔
- Spec §12 tests → Tasks 1–7 test files ✔
- Spec §13 reproducibility (scripted downloads, isolation, idempotent, verify-don't-construct) → Global Constraints + Tasks 2/3/4/6 ✔
- Spec §14 out-of-scope (DV3, Ctl2, control EUR reconciliation, control backfill) → deferred in Task 7 + noted in Task 8 ✔
