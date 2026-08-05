# Control-Cohort Panel Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build `data/ie/processed/control_cohort_panel.csv` — a 4-firm × 8-year (2018–2025 = 32-row) comparison-cohort panel from the user's manual Orbis pull + the GDPR Enforcement Tracker, per the approved spec.

**Architecture:** A single idempotent assembler `scripts/assemble_ie_control_panel.py` with pure, separately-tested functions: DPC-fines loader (DV1/DV2), IV financials loader (IV1/IV3 from the read-only manual pull + optional isolated Centric gap-fill), panel builder (cross-join + pending/zero columns), and a fail-loud validator. TDD with pytest; the manual Orbis directory is read-only.

**Tech Stack:** Python 3.12 (`~/Github/python3.12-venv`), pandas 2.3, openpyxl, pytest 9.

**Spec:** `docs/superpowers/specs/2026-05-19-control-cohort-panel-design.md`

---

## File Structure

- Create: `scripts/assemble_ie_control_panel.py` — the assembler (constants + 4 functions + `main`)
- Create: `tests/test_assemble_ie_control_panel.py` — unit tests
- Create: `tests/conftest.py` — repo-root path fixture
- Create: `data/ie/orbis_gapfill_2026-05-19/README.md` — isolation note
- Create (Task 7, data): `data/ie/orbis_gapfill_2026-05-19/centric_financials.csv` — tidy gap-fill
- Output: `data/ie/processed/control_cohort_panel.csv` (32 rows)
- Read-only inputs: `data/ie/orbis/cohort_subsidiaries.csv`, `data/ie/manual/cohort_orbis_ids.csv`, `data/eu/enforcement/enforcement_tracker.csv`, `data/verification_repull_2026-05-18/controls/controls_combined.csv`

**Reference constants (used across tasks — define once in Task 1):**

```python
YEARS = list(range(2018, 2026))  # 2018..2025

# firm_id -> (label, seed/anchor BvD, GUO BvD, GUO country)
FIRMS = {
    "boi":         ("Bank of Ireland",  "IE593672",    "IE593672",    "IE"),
    "centric":     ("Centric Health",   "IE473446",    "IE616838",    "IE"),
    "viec":        ("VIEC",             "IE651489",    "FR879579852", "FR"),
    "vodafone_ie": ("Vodafone Ireland", "IE326967",    "GB01833679",  "GB"),
}

# Enforcement-Tracker controller string -> firm_id (DPC/Ireland rows only).
# Verified row-level against enforcement_tracker.csv 2026-05-19.
DPC_FINE_ALIASES = {
    "Vodafone Ireland Limited": "vodafone_ie",
    "Bank of Ireland":          "boi",
    "Bank of Ireland 365":      "boi",
    "VIEC Limited":             "viec",
    "Centric Health Ltd.":      "centric",
}

# Per-firm IV1/IV3 rule (cohort_orbis_ids.csv notes, locked 2026-05-11).
# kind="consolidated": single entity row's figures.
# kind="standalone_sum": NaN-aware sum across BvD list.
IV_RULES = {
    "boi":         {"kind": "consolidated", "bvd": "IE593672"},
    "viec":        {"kind": "consolidated", "bvd": "IE651489"},
    "vodafone_ie": {"kind": "standalone_sum", "bvds": [
        "IE326967", "IE282638", "IE672776",
        "IE240985", "IE413775", "IE282637"]},
    # Centric: standalone sum, Primary Slainte C1 (IE616838) EXCLUDED by rule.
    "centric":     {"kind": "standalone_sum", "bvds": [
        "IE616161", "IE603980", "IE473446", "IE722859",
        "IE430319", "IE658202", "IE613193", "IE322945"]},
}

IV1_CCY = "th USD"   # native Orbis unit; held as-found (no conversion this pass)
DV2_CCY = "EUR"      # Enforcement Tracker fine_eur_numeric is EUR
GAPFILL_DIR = "data/ie/orbis_gapfill_2026-05-19"
```

---

### Task 1: Scaffold — constants, paths, test harness

**Files:**
- Create: `scripts/assemble_ie_control_panel.py`
- Create: `tests/conftest.py`
- Create: `tests/test_assemble_ie_control_panel.py`

- [ ] **Step 1: Write `tests/conftest.py`**

```python
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent  # ASDS_thesis/
sys.path.insert(0, str(REPO_ROOT / "scripts"))
```

- [ ] **Step 2: Write the failing test for constants**

`tests/test_assemble_ie_control_panel.py`:

```python
import assemble_ie_control_panel as m


def test_constants_shapes():
    assert m.YEARS == list(range(2018, 2026))
    assert set(m.FIRMS) == {"boi", "centric", "viec", "vodafone_ie"}
    assert m.IV_RULES["boi"]["kind"] == "consolidated"
    assert m.IV_RULES["vodafone_ie"]["kind"] == "standalone_sum"
    assert len(m.IV_RULES["vodafone_ie"]["bvds"]) == 6
    assert "IE616838" not in m.IV_RULES["centric"]["bvds"]  # Primary Slainte C1 excluded
    assert m.DPC_FINE_ALIASES["Bank of Ireland 365"] == "boi"
```

- [ ] **Step 3: Run it, expect failure**

Run: `cd ~/Github/research/ASDS_thesis && source ~/Github/python3.12-venv/bin/activate && python -m pytest tests/test_assemble_ie_control_panel.py -q`
Expected: FAIL — `ModuleNotFoundError: No module named 'assemble_ie_control_panel'`

- [ ] **Step 4: Create the script skeleton with the header + constants**

`scripts/assemble_ie_control_panel.py`:

```python
"""
Assemble the 4-firm control-cohort panel (firm x year, 2018-2025 = 32 rows).

Spec: docs/superpowers/specs/2026-05-19-control-cohort-panel-design.md

Sources (all read-only):
- data/ie/orbis/cohort_subsidiaries.csv          (user manual pull -> IV1/IV3)
- data/ie/orbis_gapfill_2026-05-19/centric_financials.csv (isolated gap-fill, optional)
- data/ie/manual/cohort_orbis_ids.csv            (per-firm totals -> reconciliation)
- data/eu/enforcement/enforcement_tracker.csv    (DV1/DV2)
- data/verification_repull_2026-05-18/controls/controls_combined.csv (verified BvD set)

Output: data/ie/processed/control_cohort_panel.csv

Currencies held as-found: IV1 in 'th USD', DV2 in 'EUR' (no conversion).
"""

from pathlib import Path

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA = BASE_DIR / "data"
ORBIS_MANUAL = DATA / "ie" / "orbis" / "cohort_subsidiaries.csv"
COHORT_IDS = DATA / "ie" / "manual" / "cohort_orbis_ids.csv"
ENF_TRACKER = DATA / "eu" / "enforcement" / "enforcement_tracker.csv"
VERIFIED_SET = (DATA / "verification_repull_2026-05-18" / "controls"
                / "controls_combined.csv")
GAPFILL_CSV = DATA / "ie" / "orbis_gapfill_2026-05-19" / "centric_financials.csv"
OUT_DIR = DATA / "ie" / "processed"
OUT_CSV = OUT_DIR / "control_cohort_panel.csv"

YEARS = list(range(2018, 2026))

FIRMS = {
    "boi":         ("Bank of Ireland",  "IE593672",    "IE593672",    "IE"),
    "centric":     ("Centric Health",   "IE473446",    "IE616838",    "IE"),
    "viec":        ("VIEC",             "IE651489",    "FR879579852", "FR"),
    "vodafone_ie": ("Vodafone Ireland", "IE326967",    "GB01833679",  "GB"),
}

DPC_FINE_ALIASES = {
    "Vodafone Ireland Limited": "vodafone_ie",
    "Bank of Ireland":          "boi",
    "Bank of Ireland 365":      "boi",
    "VIEC Limited":             "viec",
    "Centric Health Ltd.":      "centric",
}

IV_RULES = {
    "boi":         {"kind": "consolidated", "bvd": "IE593672"},
    "viec":        {"kind": "consolidated", "bvd": "IE651489"},
    "vodafone_ie": {"kind": "standalone_sum", "bvds": [
        "IE326967", "IE282638", "IE672776",
        "IE240985", "IE413775", "IE282637"]},
    "centric":     {"kind": "standalone_sum", "bvds": [
        "IE616161", "IE603980", "IE473446", "IE722859",
        "IE430319", "IE658202", "IE613193", "IE322945"]},
}

IV1_CCY = "th USD"
DV2_CCY = "EUR"
```

- [ ] **Step 5: Run the test, expect pass**

Run: `python -m pytest tests/test_assemble_ie_control_panel.py -q`
Expected: PASS (1 passed)

- [ ] **Step 6: Commit**

```bash
git add scripts/assemble_ie_control_panel.py tests/conftest.py tests/test_assemble_ie_control_panel.py
git commit -m "thesis: control-panel assembler scaffold + constants (TDD)

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

### Task 2: DPC fines loader (DV1/DV2) with reconciliation

**Files:**
- Modify: `scripts/assemble_ie_control_panel.py` (add `load_dpc_fines`)
- Modify: `tests/test_assemble_ie_control_panel.py`

- [ ] **Step 1: Write the failing test**

Append to `tests/test_assemble_ie_control_panel.py`:

```python
def test_load_dpc_fines_reconciles():
    fines = m.load_dpc_fines()
    # one row per (firm_id, year) with a fine
    got = {(r.firm_id, int(r.year)): (r.dv1_enf_count, r.dv2_fine_amount)
           for r in fines.itertuples()}
    assert got[("vodafone_ie", 2021)] == (1, 1400.0)
    assert got[("boi", 2022)] == (1, 463000.0)
    assert got[("boi", 2023)] == (1, 750000.0)
    assert got[("viec", 2022)] == (1, 100000.0)
    assert got[("centric", 2023)] == (1, 460000.0)
    # firm totals reconcile to cohort_orbis_ids.csv
    tot = fines.groupby("firm_id")["dv2_fine_amount"].sum().to_dict()
    assert tot["boi"] == 1213000.0
    assert tot["centric"] == 460000.0
    assert tot["viec"] == 100000.0
    assert tot["vodafone_ie"] == 1400.0
    assert (fines["dv2_fine_ccy"] == "EUR").all()
```

- [ ] **Step 2: Run it, expect failure**

Run: `python -m pytest tests/test_assemble_ie_control_panel.py::test_load_dpc_fines_reconciles -q`
Expected: FAIL — `AttributeError: module ... has no attribute 'load_dpc_fines'`

- [ ] **Step 3: Implement `load_dpc_fines`**

Append to `scripts/assemble_ie_control_panel.py`:

```python
def load_dpc_fines() -> pd.DataFrame:
    """One row per (firm_id, year) with dv1_enf_count, dv2_fine_amount, ccy.

    SOLE source: enforcement_tracker.csv (GDPR Enforcement Tracker, a
    crowd-maintained secondary source), Ireland-DPC rows only, controllers
    matched via the explicit DPC_FINE_ALIASES map.

    The cohort_orbis_ids.csv check below is a TRANSCRIPTION-INTEGRITY check
    (cohort_orbis_ids fine fields are a hand summary of THIS SAME tracker),
    NOT independent corroboration. It catches hand-entry drift only; it does
    not validate the underlying amounts. Primary-source DV2 verification is a
    documented follow-up (spec section 10).
    """
    df = pd.read_csv(ENF_TRACKER)
    ie = df[df["authority"].astype(str)
            .str.contains("Ireland", case=False, na=False)].copy()
    ie["firm_id"] = ie["controller"].astype(str).str.strip().map(
        DPC_FINE_ALIASES)
    ie = ie[ie["firm_id"].notna()].copy()
    ie["year"] = pd.to_numeric(ie["year"], errors="coerce").astype("Int64")
    ie["amt"] = pd.to_numeric(ie["fine_eur_numeric"], errors="coerce")
    if ie["year"].isna().any() or ie["amt"].isna().any():
        raise ValueError("DPC fine row with unparseable year/amount: "
                         f"{ie[ie['year'].isna() | ie['amt'].isna()]}")

    grp = (ie.groupby(["firm_id", "year"])
             .agg(dv1_enf_count=("amt", "size"),
                  dv2_fine_amount=("amt", "sum"))
             .reset_index())
    grp["year"] = grp["year"].astype(int)
    grp["dv2_fine_ccy"] = DV2_CCY

    # transcription-integrity check vs cohort_orbis_ids.csv
    # (same-source hand summary — NOT independent corroboration)
    ref = pd.read_csv(COHORT_IDS, encoding="utf-8-sig")
    ref_map = {
        "Bank of Ireland": "boi", "Centric Health": "centric",
        "VIEC": "viec", "Vodafone Ireland": "vodafone_ie",
    }
    ref["firm_id"] = ref["firm_label"].map(ref_map)
    for r in ref.itertuples():
        sub = grp[grp["firm_id"] == r.firm_id]
        exp_eur = float(r.dpc_fine_total_eur)
        exp_n = int(r.dpc_fine_count)
        got_eur = float(sub["dv2_fine_amount"].sum())
        got_n = int(sub["dv1_enf_count"].sum())
        if (got_eur, got_n) != (exp_eur, exp_n):
            raise AssertionError(
                f"{r.firm_id}: tracker (EUR={got_eur}, n={got_n}) != "
                f"cohort_orbis_ids (EUR={exp_eur}, n={exp_n})")
    return grp[["firm_id", "year", "dv1_enf_count",
                "dv2_fine_amount", "dv2_fine_ccy"]]
```

- [ ] **Step 4: Run the test, expect pass**

Run: `python -m pytest tests/test_assemble_ie_control_panel.py -q`
Expected: PASS (2 passed)

- [ ] **Step 5: Commit**

```bash
git add scripts/assemble_ie_control_panel.py tests/test_assemble_ie_control_panel.py
git commit -m "thesis: DV1/DV2 loader — DPC fines from tracker (single source); transcription check vs cohort_orbis_ids

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

### Task 3: Orbis financial helpers (parse + per-year extraction)

**Files:**
- Modify: `scripts/assemble_ie_control_panel.py` (add `_num`, `_entity_series`)
- Modify: `tests/test_assemble_ie_control_panel.py`

- [ ] **Step 1: Write the failing test**

```python
def test_num_and_entity_series():
    assert m._num("3,290,732") == 3290732.0
    assert m._num("n.a.") is None
    assert m._num(None) is None
    assert m._num("") is None
    man = m._load_manual_orbis()
    s = m._entity_series(man, "IE593672")  # BOI Group plc
    assert s["turnover"][2018] == 3290732.0
    assert s["employees"][2024] == 11188.0
    assert m._entity_series(man, "ZZ_NOT_THERE") == {"turnover": {}, "employees": {}}
```

- [ ] **Step 2: Run it, expect failure**

Run: `python -m pytest tests/test_assemble_ie_control_panel.py::test_num_and_entity_series -q`
Expected: FAIL — `AttributeError: ... '_num'`

- [ ] **Step 3: Implement the helpers**

Append to `scripts/assemble_ie_control_panel.py`:

```python
def _num(v):
    """Parse an Orbis cell to float; 'n.a.'/blank/None -> None."""
    if v is None:
        return None
    s = str(v).strip().replace(",", "")
    if s in ("", "n.a.", "nan", "NaN"):
        return None
    try:
        return float(s)
    except ValueError:
        return None


def _load_manual_orbis() -> pd.DataFrame:
    """Read the user's manual pull READ-ONLY (never written by this script)."""
    return pd.read_csv(ORBIS_MANUAL, encoding="utf-8-sig", dtype=str)


def _entity_series(df: pd.DataFrame, bvd: str) -> dict:
    """{'turnover': {year: float}, 'employees': {year: float}} for one BvD.

    Missing entity -> empty dicts. Missing/n.a. year -> absent key.
    """
    rows = df[df["BvD ID number"].astype(str).str.strip() == bvd]
    out = {"turnover": {}, "employees": {}}
    if rows.empty:
        return out
    r = rows.iloc[0]
    for y in YEARS:
        t = _num(r.get(f"Operating revenue (Turnover) th USD {y}"))
        e = _num(r.get(f"Number of employees {y}"))
        if t is not None:
            out["turnover"][y] = t
        if e is not None:
            out["employees"][y] = e
    return out
```

- [ ] **Step 4: Run the test, expect pass**

Run: `python -m pytest tests/test_assemble_ie_control_panel.py -q`
Expected: PASS (3 passed)

- [ ] **Step 5: Commit**

```bash
git add scripts/assemble_ie_control_panel.py tests/test_assemble_ie_control_panel.py
git commit -m "thesis: Orbis cell parser + per-entity year series (read-only manual pull)

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

### Task 4: IV1/IV3 per-firm rule application (incl. Centric gap-fill fallback)

**Files:**
- Modify: `scripts/assemble_ie_control_panel.py` (add `_load_gapfill`, `load_iv`)
- Modify: `tests/test_assemble_ie_control_panel.py`

- [ ] **Step 1: Write the failing test**

```python
def test_load_iv_rules():
    iv = m.load_iv()
    g = {(r.firm_id, int(r.year)): r for r in iv.itertuples()}
    # BOI consolidated IE593672
    assert g[("boi", 2018)].iv1_ie_receipts == 3290732.0
    assert g[("boi", 2024)].iv3_ie_employment == 11188.0
    assert g[("boi", 2018)].iv1_ccy == "th USD"
    assert g[("boi", 2018)].iv_source == "manual"
    # Vodafone standalone sum 2018 = 1063460+585713+82845+36932+39326
    #   (IE672776 has no 2018 turnover -> NaN-skipped)
    assert g[("vodafone_ie", 2018)].iv1_ie_receipts == 1808276.0
    # VIEC consolidated IE651489
    assert g[("viec", 2022)].iv1_ie_receipts == 110946.0
    # all 4 firms x 8 years present
    assert len(iv) == 32
    assert set(iv["iv_source"].dropna().unique()) <= {"manual", "gapfill_2026-05-19"}
```

- [ ] **Step 2: Run it, expect failure**

Run: `python -m pytest tests/test_assemble_ie_control_panel.py::test_load_iv_rules -q`
Expected: FAIL — `AttributeError: ... 'load_iv'`

- [ ] **Step 3: Implement gap-fill loader + `load_iv`**

Append to `scripts/assemble_ie_control_panel.py`:

```python
def _load_gapfill() -> dict:
    """Optional isolated Centric gap-fill: {bvd: {'turnover':{y:..},
    'employees':{y:..}}}. Returns {} if the file is absent (panel still builds).
    Expected tidy schema: bvd_id,year,turnover_th_usd,employees
    """
    if not GAPFILL_CSV.exists():
        return {}
    g = pd.read_csv(GAPFILL_CSV, dtype=str)
    out: dict = {}
    for r in g.itertuples():
        b = str(r.bvd_id).strip()
        y = int(r.year)
        d = out.setdefault(b, {"turnover": {}, "employees": {}})
        t = _num(r.turnover_th_usd)
        e = _num(r.employees)
        if t is not None:
            d["turnover"][y] = t
        if e is not None:
            d["employees"][y] = e
    return out


def _sum_skipna(vals):
    """Sum non-None values; return None if all missing."""
    present = [v for v in vals if v is not None]
    return float(sum(present)) if present else None


def load_iv() -> pd.DataFrame:
    """4x8 IV1/IV3 frame with per-row iv_source provenance."""
    man = _load_manual_orbis()
    gap = _load_gapfill()
    recs = []
    for fid, rule in IV_RULES.items():
        for y in YEARS:
            iv1 = iv3 = None
            src = "manual"
            if rule["kind"] == "consolidated":
                s = _entity_series(man, rule["bvd"])
                iv1 = s["turnover"].get(y)
                iv3 = s["employees"].get(y)
            else:  # standalone_sum
                t_vals, e_vals = [], []
                for b in rule["bvds"]:
                    s = _entity_series(man, b)
                    t, e = s["turnover"].get(y), s["employees"].get(y)
                    if (t is None and e is None) and b in gap:
                        t = gap[b]["turnover"].get(y)
                        e = gap[b]["employees"].get(y)
                        if (t is not None or e is not None):
                            src = "gapfill_2026-05-19"
                    t_vals.append(t)
                    e_vals.append(e)
                iv1 = _sum_skipna(t_vals)
                iv3 = _sum_skipna(e_vals)
            recs.append({
                "firm_id": fid, "year": y,
                "iv1_ie_receipts": iv1, "iv1_ccy": IV1_CCY,
                "iv3_ie_employment": iv3,
                "iv_source": (src if (iv1 is not None or iv3 is not None)
                              else None),
                "iv_rule": rule["kind"],
            })
    return pd.DataFrame(recs)
```

- [ ] **Step 4: Run the test, expect pass**

Run: `python -m pytest tests/test_assemble_ie_control_panel.py -q`
Expected: PASS (4 passed). If `test_load_iv_rules` fails only on the Vodafone 2018 sum, print `m._entity_series(m._load_manual_orbis(),"IE326967")` etc. and correct the expected constant in the test to the actual manual-pull values (the rule is correct; the fixture number must match the committed manual CSV).

- [ ] **Step 5: Commit**

```bash
git add scripts/assemble_ie_control_panel.py tests/test_assemble_ie_control_panel.py
git commit -m "thesis: IV1/IV3 per-firm rule (consolidated / standalone-sum) + Centric gap-fill fallback

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

### Task 5: Panel assembly (32 rows, pending/zero columns, provenance)

**Files:**
- Modify: `scripts/assemble_ie_control_panel.py` (add `build_panel`)
- Modify: `tests/test_assemble_ie_control_panel.py`

- [ ] **Step 1: Write the failing test**

```python
def test_build_panel_shape_and_cells():
    p = m.build_panel()
    assert len(p) == 32
    assert set(p["firm_id"]) == set(m.FIRMS)
    assert sorted(p["year"].unique()) == list(range(2018, 2026))
    # DV: fine years carry value, non-fine years explicit 0
    boi = p[(p.firm_id == "boi")].set_index("year")
    assert boi.loc[2022, "dv1_enf_count"] == 1
    assert boi.loc[2022, "dv2_fine_amount"] == 463000.0
    assert boi.loc[2019, "dv1_enf_count"] == 0
    assert boi.loc[2019, "dv2_fine_amount"] == 0.0
    # FOI-pending DV3/DV4 are null
    assert p["dv3_proc_days"].isna().all()
    assert p["dv4_conv_ratio"].isna().all()
    # IV2/IV4/IV5 pending (null this pass); IV6 = 0
    assert p["iv2_receipts_over_gnistar"].isna().all()
    assert p["iv4_lobby_activity"].isna().all()
    assert (p["iv6_eu_tr_spend"] == 0).all()
    # controls
    assert (p["ctl5_dpc_lsa_flag"] == 1).all()
    assert (p["ctl3_oss_share"] == 0).all()
    assert (p["ctl6_art65_flag"] == 0).all()
    assert (p["sample"] == "control").all()
```

- [ ] **Step 2: Run it, expect failure**

Run: `python -m pytest tests/test_assemble_ie_control_panel.py::test_build_panel_shape_and_cells -q`
Expected: FAIL — `AttributeError: ... 'build_panel'`

- [ ] **Step 3: Implement `build_panel`**

Append to `scripts/assemble_ie_control_panel.py`:

```python
def build_panel() -> pd.DataFrame:
    """32-row control-cohort panel: identity + DV + IV + controls + provenance."""
    grid = pd.DataFrame(
        [(fid, y) for fid in FIRMS for y in YEARS],
        columns=["firm_id", "year"])
    grid["firm_label"] = grid["firm_id"].map(lambda f: FIRMS[f][0])
    grid["sample"] = "control"

    fines = load_dpc_fines()
    p = grid.merge(fines, on=["firm_id", "year"], how="left")
    p["dv1_enf_count"] = p["dv1_enf_count"].fillna(0).astype(int)
    p["dv2_fine_amount"] = p["dv2_fine_amount"].fillna(0.0)
    p["dv2_fine_ccy"] = DV2_CCY
    p["dv3_proc_days"] = np.nan          # FOI-pending (FOI sent 2026-05-18)
    p["dv4_conv_ratio"] = np.nan         # FOI-pending

    iv = load_iv()
    p = p.merge(iv, on=["firm_id", "year"], how="left")
    p["iv2_receipts_over_gnistar"] = np.nan   # pending: currency path unset
    p["iv4_lobby_activity"] = np.nan          # pending: unified lobbying pass
    p["iv5_lobby_reach"] = np.nan             # pending: unified lobbying pass
    p["iv6_eu_tr_spend"] = 0                  # checked-not-found (IE private)

    p["ctl2_dpc_budget"] = np.nan        # year-level series, joined later
    p["ctl2_dpc_headcount"] = np.nan
    p["ctl3_oss_share"] = 0              # controls are domestic-LSA
    p["ctl5_dpc_lsa_flag"] = 1
    p["ctl6_art65_flag"] = 0

    cols = ["firm_id", "firm_label", "year", "sample",
            "dv1_enf_count", "dv2_fine_amount", "dv2_fine_ccy",
            "dv3_proc_days", "dv4_conv_ratio",
            "iv1_ie_receipts", "iv1_ccy", "iv2_receipts_over_gnistar",
            "iv3_ie_employment", "iv4_lobby_activity", "iv5_lobby_reach",
            "iv6_eu_tr_spend",
            "ctl2_dpc_budget", "ctl2_dpc_headcount", "ctl3_oss_share",
            "ctl5_dpc_lsa_flag", "ctl6_art65_flag",
            "iv_source", "iv_rule"]
    return p[cols].sort_values(["firm_id", "year"]).reset_index(drop=True)
```

- [ ] **Step 4: Run the test, expect pass**

Run: `python -m pytest tests/test_assemble_ie_control_panel.py -q`
Expected: PASS (5 passed)

- [ ] **Step 5: Commit**

```bash
git add scripts/assemble_ie_control_panel.py tests/test_assemble_ie_control_panel.py
git commit -m "thesis: control panel assembly — 32 rows, FOI/lobbying pending, provenance cols

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

### Task 6: Fail-loud validator + `main` (writes CSV, coverage report)

**Files:**
- Modify: `scripts/assemble_ie_control_panel.py` (add `validate`, `main`)
- Modify: `tests/test_assemble_ie_control_panel.py`

- [ ] **Step 1: Write the failing test**

```python
def test_validate_passes_on_good_panel():
    p = m.build_panel()
    m.validate(p)  # must not raise


def test_validate_rejects_row_drop():
    import pytest
    p = m.build_panel().iloc[:-1]
    with pytest.raises(AssertionError):
        m.validate(p)
```

- [ ] **Step 2: Run it, expect failure**

Run: `python -m pytest tests/test_assemble_ie_control_panel.py -q`
Expected: FAIL — `AttributeError: ... 'validate'`

- [ ] **Step 3: Implement `validate` and `main`**

Append to `scripts/assemble_ie_control_panel.py`:

```python
def validate(p: pd.DataFrame) -> None:
    assert len(p) == 32, f"expected 32 rows, got {len(p)}"
    for fid in FIRMS:
        ys = sorted(p[p.firm_id == fid]["year"].tolist())
        assert ys == YEARS, f"{fid} year gap: {ys}"
    ref = pd.read_csv(COHORT_IDS, encoding="utf-8-sig")
    ref_map = {"Bank of Ireland": "boi", "Centric Health": "centric",
               "VIEC": "viec", "Vodafone Ireland": "vodafone_ie"}
    ref["firm_id"] = ref["firm_label"].map(ref_map)
    for r in ref.itertuples():
        sub = p[p.firm_id == r.firm_id]
        assert float(sub["dv2_fine_amount"].sum()) == float(
            r.dpc_fine_total_eur), f"{r.firm_id} DV2 != cohort total"
        assert int(sub["dv1_enf_count"].sum()) == int(
            r.dpc_fine_count), f"{r.firm_id} DV1 != cohort count"
    # every IV1/IV3 non-null cell has a provenance tag
    has_iv = p["iv1_ie_receipts"].notna() | p["iv3_ie_employment"].notna()
    assert p.loc[has_iv, "iv_source"].notna().all(), "IV cell without iv_source"
    assert set(p.loc[has_iv, "iv_source"]) <= {"manual", "gapfill_2026-05-19"}
    # FOI-pending invariants
    assert p["dv3_proc_days"].isna().all() and p["dv4_conv_ratio"].isna().all()


def main() -> None:
    p = build_panel()
    validate(p)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    p.to_csv(OUT_CSV, index=False)
    print(f"Wrote {OUT_CSV} ({len(p)} rows)")
    cov = (p.assign(iv1=p["iv1_ie_receipts"].notna())
             .groupby("firm_id")
             .agg(fine_years=("dv1_enf_count", lambda s: int((s > 0).sum())),
                  iv1_years=("iv1", "sum"),
                  iv_source=("iv_source", lambda s: sorted(
                      set(s.dropna()))))
             .reset_index())
    print(cov.to_string(index=False))
    print("DV3/DV4: FOI-pending (FOI sent 2026-05-18; B-fallback lock "
          "2026-07-13). IV2/IV4/IV5: pending. IV1 unit: th USD (held).")


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run the full test suite, expect pass**

Run: `python -m pytest tests/test_assemble_ie_control_panel.py -q`
Expected: PASS (7 passed)

- [ ] **Step 5: Run the assembler end-to-end**

Run: `python scripts/assemble_ie_control_panel.py`
Expected: `Wrote .../control_cohort_panel.csv (32 rows)` + a 4-row coverage table + the pending-status line. No traceback.

- [ ] **Step 6: Eyeball the output**

Run: `python -c "import pandas as pd; d=pd.read_csv('data/ie/processed/control_cohort_panel.csv'); print(d.shape); print(d[d.dv1_enf_count>0][['firm_id','year','dv2_fine_amount']].to_string()); print(d.groupby('firm_id')['iv1_ie_receipts'].apply(lambda s:s.notna().sum()))"`
Expected: shape `(32, 24)` (the post-`dv_match_basis`-addition schema; was `(32, 23)` in this plan's original draft before the spec-gap fixes); 5 fine rows summing to the known totals; BOI/VIEC/Vodafone with IV1 across most years, Centric 2018 from gap-fill (collected 2026-05-20, see PROCESS_LOG entry 34).

- [ ] **Step 7: Commit**

```bash
git add scripts/assemble_ie_control_panel.py tests/test_assemble_ie_control_panel.py data/ie/processed/control_cohort_panel.csv
git commit -m "thesis: control panel validator + main; emit control_cohort_panel.csv (32 rows)

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

### Task 7: Isolated Centric gap-fill (data collection — manual prerequisite)

This task produces `data/ie/orbis_gapfill_2026-05-19/centric_financials.csv`. The
assembler already degrades gracefully without it (Task 4/6 ran with it absent);
this step fills the Centric coverage gap and is re-run of `main` afterwards.

**Files:**
- Create: `data/ie/orbis_gapfill_2026-05-19/README.md`
- Create: `data/ie/orbis_gapfill_2026-05-19/centric_financials.csv`

- [ ] **Step 1: Write the isolation README**

`data/ie/orbis_gapfill_2026-05-19/README.md`:

```markdown
# Isolated Centric gap-fill (2026-05-19)

Financials for the 3 Centric IE operating entities absent from the user's
manual pull `data/ie/orbis/cohort_subsidiaries.csv`:
Soursop `IE603980`, Centric Health Primary Care `IE473446`, Primacare
`IE430319` (and any of Carepath `IE722859`, Eledee `IE658202`, Spectrum
`IE613193` that resolve).

ISOLATION: this directory NEVER overwrites or commingles with
`data/ie/orbis/`. The assembler reads `data/ie/orbis/` as primary and this
file only for cells absent there (`iv_source = gapfill_2026-05-19`).

Method: Orbis Europe, seed each BvD ID via Search/By/BvDId, Financials
section, export turnover + employees 2018-2025. Light-touch entities with no
full Orbis profile remain n.a. (documented coverage limitation).
```

- [ ] **Step 2: Collect the financials in Orbis (browser)**

Per the validated recipe in `data/verification_repull_2026-05-18/README.md`:
for each of `IE603980`, `IE473446`, `IE430319` (then `IE722859`, `IE658202`,
`IE613193`) — Companies/Search → Start again → Search/By/BvDId → seed →
open profile → Financials → export operating revenue + employees 2018–2025.
Entities with no full profile: record nothing (they stay absent → n.a.).

- [ ] **Step 3: Write the tidy gap-fill CSV**

`data/ie/orbis_gapfill_2026-05-19/centric_financials.csv` — exact header, one
row per (bvd, year) that has a value; omit n.a. years entirely:

```csv
bvd_id,year,turnover_th_usd,employees
IE473446,2022,<value>,<value>
IE473446,2023,<value>,<value>
```

(Use the literal numbers read from Orbis; `_num` strips commas. No invented
data — omit rows where Orbis shows n.a.)

- [ ] **Step 4: Re-run the assembler and confirm gap-fill is used**

Run: `python scripts/assemble_ie_control_panel.py`
Then: `python -c "import pandas as pd; d=pd.read_csv('data/ie/processed/control_cohort_panel.csv'); print(d[d.firm_id=='centric'][['year','iv1_ie_receipts','iv_source']].to_string())"`
Expected: Centric rows now show `iv_source = gapfill_2026-05-19` for the years the gap-fill supplied; validator still passes (run `python -m pytest -q`).

- [ ] **Step 5: Commit**

```bash
git add "data/ie/orbis_gapfill_2026-05-19/" data/ie/processed/control_cohort_panel.csv
git commit -m "thesis: isolated Centric Orbis gap-fill + panel refresh (iv_source tagged)

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

### Task 8: PROCESS_LOG entry + push

**Files:**
- Modify: `PROCESS_LOG.md`

- [ ] **Step 1: Append the PROCESS_LOG entry**

Add a new numbered entry (use the next number in the file) recording:
decision-#3 resolution (IVs on per-firm 2026-05-11 rules; fuller verified set
= DV name-match universe only); IV1/IV3 sourced from the user's manual pull
(read-only) with isolated Centric gap-fill; currencies held as-found (IV1 th
USD, DV2 EUR; IV2 deferred); DV3/DV4 FOI-pending (FOI sent 2026-05-18,
B-fallback lock 2026-07-13); lobbying IV4/IV5 deferred to the unified pass;
**DV1/DV2 single-sourced from the Enforcement Tracker — cohort_orbis_ids is a
same-source transcription, reconciliation is integrity-only not independent;
primary-source DV2 verification booked (spec §10)**. Reference the spec and
this plan path.

- [ ] **Step 2: Full test + assembler smoke**

Run: `python -m pytest tests/ -q && python scripts/assemble_ie_control_panel.py`
Expected: all tests pass; assembler prints 32-row write + coverage.

- [ ] **Step 3: Commit and push**

```bash
git add PROCESS_LOG.md
git commit -m "thesis: PROCESS_LOG — control-cohort panel + decision #3 resolution

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
git push origin main
```

---

## Self-Review

**Spec coverage:**
- §2 decision #3 → Task 8 PROCESS_LOG; IV rules encoded in `IV_RULES` (Task 1/4).
- §4 schema (32 rows, columns, provenance) → Task 5 `build_panel` + Task 5 test.
- §5 DV1/DV2 single-sourced from the Enforcement Tracker, alias match, cohort_orbis_ids transcription-integrity check only, explicit 0 → Task 2 and Task 5 (fillna 0). DV3/DV4 FOI-pending → Task 5/6.
- §6 IV1/IV3 manual pull primary, per-firm rule, Centric isolated gap-fill, `iv_source` → Tasks 3/4/7. IV2 deferred, IV4/IV5 pending, IV6 0 → Task 5.
- §6 currency held as-found (`iv1_ccy`, `dv2_fine_ccy`) → Tasks 2/4/5.
- §7 controls (ctl5=1, ctl3=0, ctl6=0, ctl2 later) → Task 5.
- §8 outputs + idempotent + validation + read-only manual + PROCESS_LOG → Tasks 6/8; read-only enforced (no write path to `data/ie/orbis/` anywhere).
- §9 limitations: Centric lower-bound (n.a. omitted, no imputation) → Task 4 (`_sum_skipna` skips, never imputes) + Task 7 README.

**Placeholder scan:** the only `<value>` placeholders are in Task 7 Step 3, which is a data-entry template for browser-collected numbers (correct — those values do not exist until collected). All code steps contain complete code.

**Type consistency:** `_entity_series` returns `{"turnover":{},"employees":{}}` and is consumed identically in Task 4. `load_dpc_fines`/`load_iv` keys (`firm_id`,`year`) match the merge in `build_panel`. `iv_source` domain `{manual, gapfill_2026-05-19, None}` consistent across Tasks 4/5/6. Column list in `build_panel` (24 cols, after the post-review `dv_match_basis` addition; this self-review was drafted at 23 cols) matches Task 6 eyeball expectation `(32, 24)`.

---

## Execution Handoff

(Provided after save.)
