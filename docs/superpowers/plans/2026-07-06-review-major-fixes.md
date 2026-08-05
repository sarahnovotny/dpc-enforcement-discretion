# Review Major-Fixes Batch Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Close every open Major finding (1, 2, 3-residuals, 4, 6, 7, 8, 9, 10, 11, 12) plus Moderate riders 13, 14, 15, 17, 18, 20, 21, 22, 23, 24, 25, 27 and Minors 32/33 from `private_notes/peer_review_claude_2026-07-06.md`, in three phases with one grid regeneration, so the results chapter drafts against review-hardened numbers.

**Architecture:** Phase 1 (Tasks 1–7) lands every data-layer change and closes with checkpoint CP1 (panel invariants). Phase 2 (Tasks 8–13) modifies `scripts/ie_three_spec.py` + `scripts/run_three_spec_analysis.py` — guards first, then verdict layer, hygiene, and rungs R10–R22 — and closes with CP2 (one full regeneration + cell-by-cell change log; human gate). Phase 3 (Tasks 14–16) writes the power framing, prose reconciliations, limitations, and close-out.

**Tech Stack:** Python 3.12 (`~/Github/python3.12-venv`), pandas, numpy, statsmodels 0.14, scipy, wildboottest 0.3.2, tabulate, pytest. CORE (core.cro.ie) + dataprotection.ie + api.lobbying.ie for collections.

## Global Constraints

- Spec of record: `docs/superpowers/specs/2026-07-06-review-major-fixes-design.md` (decisions D1–D7 + pre-registered interpretation rules in its §1 — read it before any task).
- Branch: `thesis/review-major-fixes`. **Explicit git paths only — never `git add -A`** (shared repo; auto-memory rule).
- Bootstrap seed **20260704** unchanged. CI reps go **1999 → 9999** (Task 9); p reps stay 9999.
- Every new data row carries `source_url` + `source_quote` (verbatim). **Never construct DOIs/URLs/identifiers from memory** (`feedback_verify_urls`).
- Human gates: **G1** = Sarah purchases CRO accounts (Task 3); **G2** = census finds a tracker-missing *fined* decision → STOP (Task 1 validator asserts); **G3** = Sarah reviews the CP2 change log before Phase 3 (Task 13).
- Fail-loud: guards `raise`; nothing is silently skipped or filled.
- Existing structural pins on outputs change only with line-by-line justification from the CP1/CP2 diffs — no blanket regeneration of expected values.
- Run pytest from repo root with the venv active: `source ~/Github/python3.12-venv/bin/activate && cd ~/Github/research/ASDS_thesis && python -m pytest tests/ -q`. Suite is 153 green at branch point.
- Prose-only tasks (15, 16) still commit per sub-deliverable; PROCESS_LOG entries are numbered consecutively from 54.

## File Structure

| File | Responsibility |
|---|---|
| `data/ie/dpc_decisions/dpc_decisions_census.csv` (new) | Census of concluded DPC decisions for the 17 firms, cited per row |
| `scripts/collect_dpc_census.py` (new) | Census schema/citation validation + tracker reconciliation (`in_tracker`, G2 assert) |
| `scripts/assemble_bigtech_panel.py` | R10 confirmed-zero encoding; `iv2_staffed_over_gnistar`; LinkedIn CRO gap-fill merge |
| `data/ie/cro/linkedin_477441/` (new) | CRO-filed accounts extraction corpus (Task 3; G1) |
| `scripts/bigtech_dv.py` | `year_basis` parameter (announcement/adoption) fed by the census |
| `scripts/assemble_ie_control_panel.py` | ctl1 for BOI/Vodafone; ctl3 symmetric encoding (NaN, no 0.0 imputation) |
| `data/ie/guo_public/guo_size_controls.csv` (new) | BOI/Vodafone group revenue, cited per row |
| `scripts/collect_lobbying_ie.py` | Client-field supplementary pull → `iv4_client`/`iv5_client` |
| `data/ie/noyb_edpb/edpb_art65_corpus.csv` | €0-draft recode + endpoint convention (comment lines document it) |
| `scripts/ie_three_spec.py` | Guards (G_eff, NaN-t*, invertibility, enumeration), verdict taxonomy v2, lag/lead transforms, `force_ctl2`/`ctl2_col` extensions, `loglik` in rows |
| `scripts/run_three_spec_analysis.py` | Rungs R10–R22, confirmatory/exploratory stamps, hygiene relabels, `_r18_placebo_rows` |
| `scripts/collect_home_lsa_dv.py` (new) | Home-LSA placebo DV for the 4 non-IE-LSA firms (incl. ETid-778 override) |
| `scripts/report_power_framing.py` (new) | Per-SD/IQR rescale, rate-ratio CIs, MDE, equivalence verdict → `outputs/ie/three_spec_power.md` |
| `outputs/ie/three_spec_change_log.md` (new) | CP2 cell-by-cell old→new diff with cause attribution |
| `tests/test_dpc_census.py`, `tests/test_home_lsa_dv.py`, `tests/test_report_power_framing.py` (new) + extensions to `tests/test_ie_three_spec.py`, `tests/test_run_three_spec.py`, `tests/test_assemble_bigtech_panel.py`, `tests/test_assemble_ie_control_panel.py`, `tests/test_bigtech_dv.py`, `tests/test_collect_lobbying_ie.py` | TDD coverage |
| `draft/01_research_design.md`, `draft/02_data_and_protocol.md`, `draft/outline.md`, `proposals/Dissertation_Proposal_IE_Pivot_Novotny_25377750.md`, `PROCESS_LOG.md`, `REPRODUCE.md`, `references.md` | Phase-3 prose |

---

# PHASE 1 — DATA LAYER

### Task 1: Branch + DPC decisions census (Major 7)

**Files:**
- Create: `data/ie/dpc_decisions/dpc_decisions_census.csv`
- Create: `scripts/collect_dpc_census.py`
- Create: `tests/test_dpc_census.py`

**Interfaces:**
- Produces: `load_census(path=CENSUS) -> pd.DataFrame` (validated); `reconcile_with_tracker(census, tracker) -> pd.DataFrame` (census + `in_tracker` verified); `CENSUS_COLUMNS` tuple. Downstream: Task 2 (adoption years), Task 7 (CP1), Task 12 (R21).

This task has a **research half** (enumerate the DPC decisions database) and a **code half** (validator). The research half is executed by web-capable subagent fan-out with controller verification, exactly like the entry-45 DV3 corpus.

- [ ] **Step 1: Create branch**

```bash
cd ~/Github/research/ASDS_thesis && git checkout -b thesis/review-major-fixes
```

- [ ] **Step 2: Enumerate the DPC decisions database (research; controller-verified)**

Sources, in priority order: (1) https://www.dataprotection.ie/en/dpc-guidance/decisions (paginated listing — enumerate ALL pages, all years 2018–2025); (2) DPC annual reports 2018–2025 decision/inquiry tables (already partly in `data/ie/dpc_capacity/` — the ARs list concluded inquiries including non-fine outcomes); (3) EDPB Article 60 final-decision register entries naming the DPC as LSA. For each concluded decision naming any of the 17 firms (13 `BIGTECH_FIRM_IDS` in `scripts/bigtech_dv.py` + boi/centric/viec/vodafone_ie — match on legal-name aliases incl. subsidiaries: Meta/Facebook/WhatsApp/Instagram, TikTok, Twitter/X, LinkedIn, Google, Apple, Airbnb is NOT in sample, etc.), record one CSV row. Fan out one subagent per source; a fourth subagent does reverse-verification of every candidate row against its cited URL. Rows for decisions already in the tracker carry their ETid.

Schema (header + `#`-comment provenance block at top, matching `dv3_inquiry_durations.csv` conventions):

```
dpc_ref,controller,firm_id,adopted_date,outcome_type,fine_eur,in_tracker,cross_border_flag,source_url,source_quote
```

`outcome_type` ∈ {fine, reprimand, order, ban, no_violation, other}; `in_tracker` = ETid string or empty; `fine_eur` = 0 for non-fine outcomes; dates ISO.

- [ ] **Step 3: Write failing validator tests**

`tests/test_dpc_census.py`:

```python
"""Census validator tests (Major 7). Fixture rows + the real committed corpus."""
import pandas as pd
import pytest

import collect_dpc_census as cc


def _fixture_census():
    return pd.DataFrame([
        {"dpc_ref": "IN-18-5-5", "controller": "Meta Platforms Ireland Limited",
         "firm_id": "meta", "adopted_date": "2022-12-31", "outcome_type": "fine",
         "fine_eur": 210000000, "in_tracker": "ETid-1543", "cross_border_flag": 1,
         "source_url": "https://www.dataprotection.ie/x", "source_quote": "q"},
        {"dpc_ref": "IN-XX-1-1", "controller": "Example Ltd", "firm_id": "meta",
         "adopted_date": "2023-05-01", "outcome_type": "reprimand", "fine_eur": 0,
         "in_tracker": "", "cross_border_flag": 1,
         "source_url": "https://www.dataprotection.ie/y", "source_quote": "q2"},
    ])


def test_validate_requires_citation_on_every_row():
    df = _fixture_census()
    df.loc[1, "source_url"] = ""
    with pytest.raises(AssertionError, match="source_url"):
        cc.validate_census(df)


def test_validate_rejects_unknown_outcome_type():
    df = _fixture_census()
    df.loc[0, "outcome_type"] = "warning_letter"
    with pytest.raises(AssertionError, match="outcome_type"):
        cc.validate_census(df)


def test_reconcile_flags_missing_fined_decision_as_G2():
    """A census fine row with no tracker match must STOP the pipeline (human gate G2)."""
    df = _fixture_census()
    df.loc[0, "in_tracker"] = ""   # a fined decision claiming to be tracker-missing
    tracker = pd.DataFrame({"etid": ["ETid-1543"], "fine_eur_numeric": [390000000.0]})
    with pytest.raises(AssertionError, match="G2"):
        cc.reconcile_with_tracker(df, tracker)


def test_reconcile_passes_nonfine_missing():
    df = _fixture_census()
    tracker = pd.DataFrame({"etid": ["ETid-1543"], "fine_eur_numeric": [390000000.0]})
    out = cc.reconcile_with_tracker(df, tracker)
    assert (out.loc[out["dpc_ref"] == "IN-XX-1-1", "in_tracker"] == "").all()


def test_real_census_loads_and_validates():
    df = cc.load_census()
    cc.validate_census(df)
    assert set(df["firm_id"]) <= cc.KNOWN_FIRM_IDS
    # Every tracker Big-Tech decision must appear in the census (census >= tracker)
    assert (df["outcome_type"] == "fine").sum() >= 15
```

- [ ] **Step 4: Run tests to verify they fail** — `python -m pytest tests/test_dpc_census.py -q`; expected: import error / failures.

- [ ] **Step 5: Implement `scripts/collect_dpc_census.py`**

```python
"""DPC decisions census validator (peer review Major 7; spec 2026-07-06 §2a).

The census CSV is a curated cited corpus (enumerated from the public DPC
decisions database + annual reports). This module validates schema and
citations, and reconciles against the Enforcement Tracker. A census FINE row
absent from the tracker breaks the DV2 invariant -> hard stop (human gate G2).
Tracker-missing NON-fine rows are legitimate: they enter DV1 with fine=0.
"""
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
CENSUS = BASE / "data" / "ie" / "dpc_decisions" / "dpc_decisions_census.csv"
TRACKER = BASE / "data" / "eu" / "enforcement" / "enforcement_tracker.csv"

CENSUS_COLUMNS = ("dpc_ref", "controller", "firm_id", "adopted_date", "outcome_type",
                  "fine_eur", "in_tracker", "cross_border_flag", "source_url", "source_quote")
OUTCOME_TYPES = frozenset({"fine", "reprimand", "order", "ban", "no_violation", "other"})
KNOWN_FIRM_IDS = frozenset({
    "alphabet", "apple", "bytedance", "meta", "microsoft", "pdd", "pinterest",
    "roadget", "xcorp", "amazon", "booking", "snap", "alibaba",
    "boi", "centric", "viec", "vodafone_ie"})


def load_census(path=CENSUS):
    return pd.read_csv(path, comment="#").fillna({"in_tracker": ""})


def validate_census(df):
    assert list(df.columns) == list(CENSUS_COLUMNS), f"schema drift: {list(df.columns)}"
    for col in ("source_url", "source_quote"):
        bad = df[df[col].astype(str).str.strip().isin(("", "nan"))]
        assert bad.empty, f"{col} missing on rows: {bad['dpc_ref'].tolist()}"
    assert df["source_url"].str.startswith("https://").all(), "source_url must be https"
    bad_o = set(df["outcome_type"]) - OUTCOME_TYPES
    assert not bad_o, f"unknown outcome_type: {bad_o}"
    assert set(df["firm_id"]) <= KNOWN_FIRM_IDS, "unknown firm_id"
    pd.to_datetime(df["adopted_date"])  # raises on bad dates
    assert not df.duplicated("dpc_ref").any(), "duplicate dpc_ref"


def reconcile_with_tracker(census, tracker):
    validate_census(census)
    fined = census[census["outcome_type"] == "fine"]
    missing = fined[fined["in_tracker"].astype(str).str.strip() == ""]
    assert missing.empty, (
        "G2: census fine decisions absent from the tracker — DV2 invariant broken; "
        f"STOP and escalate to Sarah: {missing['dpc_ref'].tolist()}")
    known_etids = set(tracker["etid"].astype(str).str.strip())
    claimed = set(fined["in_tracker"]) - {""}
    ghost = claimed - known_etids
    assert not ghost, f"census cites ETids not in tracker snapshot: {ghost}"
    return census
```

- [ ] **Step 6: Run tests to verify green** — `python -m pytest tests/test_dpc_census.py -q`; expected: all pass (the real-census test runs against the committed corpus from Step 2).

- [ ] **Step 7: Commit**

```bash
git add data/ie/dpc_decisions/dpc_decisions_census.csv scripts/collect_dpc_census.py tests/test_dpc_census.py
git commit -m "thesis: DPC decisions census — cited corpus + validator with G2 fined-missing stop (Major 7)"
```

### Task 2: R10 confirmed-zero encoding + staffed-iv2 column + adoption-year basis (Majors 10/6-data, Moderate 14)

**Files:**
- Modify: `scripts/assemble_bigtech_panel.py` (encoding + `iv2_staffed_over_gnistar`)
- Modify: `scripts/bigtech_dv.py` (`year_basis` parameter)
- Test: `tests/test_assemble_bigtech_panel.py`, `tests/test_bigtech_dv.py`

**Interfaces:**
- Produces: panel columns `iv2_staffed_over_gnistar` (float) and snap/alibaba rows with `iv1_ie_receipts == 0.0`, `iv3_ie_employment == 0.0`, `iv_source == "confirmed_absent_core_2026-07-06"`; `load_bigtech_fines(year_basis="announcement")` with `year_basis="adoption"` reading adopted years from the Task-1 census via `in_tracker` ETid join (split rows: both ETid-1543 decisions adopt 2022-12-31 → year 2022).

- [ ] **Step 1: Write failing tests**

Add to `tests/test_assemble_bigtech_panel.py`:

```python
def test_confirmed_absent_encoding_snap_alibaba(panel):
    """Register-verified zeros (CORE check 2026-07-06; spec §2b): snap/alibaba are
    observed 0, not missing, for every panel year."""
    for fid in ("snap", "alibaba"):
        rows = panel[panel["firm_id"] == fid]
        assert (rows["iv1_ie_receipts"] == 0.0).all()
        assert (rows["iv3_ie_employment"] == 0.0).all()
        assert (rows["iv_source"] == "confirmed_absent_core_2026-07-06").all()
        assert (rows["iv2_receipts_over_gnistar"].dropna() == 0.0).all()  # NaN only where GNI* unpublished (2025)


def test_iv2_staffed_column(panel):
    """iv2_staffed = staffed-operating receipts / GNI* (Major 6). NaN where
    iv1_staffed_receipts is NaN; equal to iv2 where holding share is zero."""
    assert "iv2_staffed_over_gnistar" in panel.columns
    meta = panel[(panel["firm_id"] == "meta") & panel["iv2_staffed_over_gnistar"].notna()]
    assert not meta.empty
```

Add to `tests/test_bigtech_dv.py`:

```python
def test_adoption_year_basis_moves_etid1543_to_2022():
    ann = bigtech_dv.load_bigtech_fines(year_basis="announcement")
    ado = bigtech_dv.load_bigtech_fines(year_basis="adoption")
    # Announcement basis: the two ETid-1543 split decisions sit in meta-2023.
    # Adoption basis (census adopted_date 2022-12-31): they move to meta-2022.
    m23_ann = ann.query("firm_id=='meta' and year==2023")["dv1_enf_count"].iloc[0]
    m22_ado = ado.query("firm_id=='meta' and year==2022")["dv1_enf_count"].iloc[0]
    m23_ado_rows = ado.query("firm_id=='meta' and year==2023")
    m23_ado = m23_ado_rows["dv1_enf_count"].iloc[0] if len(m23_ado_rows) else 0
    assert m23_ann - m23_ado == 2 and m22_ado >= 2
    # Totals invariant: fine value is conserved across bases.
    assert abs(ann["dv2_fine_amount"].sum() - ado["dv2_fine_amount"].sum()) < 1.0


def test_unknown_year_basis_raises():
    with pytest.raises(ValueError, match="year_basis"):
        bigtech_dv.load_bigtech_fines(year_basis="fiscal")
```

- [ ] **Step 2: Run to verify RED** — `python -m pytest tests/test_assemble_bigtech_panel.py tests/test_bigtech_dv.py -q`.

- [ ] **Step 3: Implement**

In `assemble_bigtech_panel.py`, module constant + change inside the per-firm-year loop (currently builds `recs`, around line 128):

```python
# Register-verified absence (CORE check 2026-07-06, data/ie/cro/core_absence_check_2026-07-06/;
# spec 2026-07-06 §2b): snap and alibaba have NO Irish entity in-window — iv1/iv3
# are observed zeros of the same evidential class as the lobbying non-registrant
# zeros, not missing data. The old NaN encoding is preserved as rung R10 via
# run_three_spec_analysis.mask_confirmed_zero().
CONFIRMED_ABSENT = {
    "snap": "confirmed_absent_core_2026-07-06",
    "alibaba": "confirmed_absent_core_2026-07-06",
}
```

and in the loop, after `has_data` is computed:

```python
            if fid in CONFIRMED_ABSENT and not has_data:
                tot, emp, staff = 0.0, 0.0, 0.0
                has_data = True
                src = CONFIRMED_ABSENT[fid]
            else:
                src = "orbis_bigtech_2026-07-02" if has_data else None
```

(then use `src` for `iv_source`, `tot`/`emp`/`staff` as before; `hold` stays NaN-safe). Where iv2 is computed from CSO GNI\*, add the staffed variant in the same place:

```python
    panel["iv2_staffed_over_gnistar"] = panel["iv1_staffed_receipts"] / (panel["gnistar_eur_m"] * 1000.0)
```

(match the exact iv2 denominator expression already used for `iv2_receipts_over_gnistar` — copy its units handling verbatim; for confirmed-absent rows `iv1_staffed_receipts` is 0.0 so iv2_staffed is genuine 0 where GNI\* exists).

In `bigtech_dv.py`, extend `load_bigtech_fines`:

```python
def load_bigtech_fines(year_basis: str = "announcement") -> pd.DataFrame:
    if year_basis not in ("announcement", "adoption"):
        raise ValueError(f"unknown year_basis {year_basis!r}")
```

and after `apply_decision_splits`, when `year_basis == "adoption"`, join adopted years from the census: load `data/ie/dpc_decisions/dpc_decisions_census.csv` (via `collect_dpc_census.load_census()`), build `etid -> adopted_year` from rows with non-empty `in_tracker` (for split ETids, both census decisions share the tracker ETid — both adopt 2022-12-31, so the mapping is unambiguous; assert exactly this: every mapped ETid's census adopted-years must be unique per ETid, else raise), and replace `year_int` where a mapping exists. Fail-loud: every DV row's ETid must be found in the census map (`assert not unmapped, ...`).

- [ ] **Step 4: Run tests green**, including full suite: `python -m pytest tests/ -q` (panel-regeneration-dependent pins are NOT yet regenerated — only run module tests here if panel pins fail; panel regenerates in Task 7).

- [ ] **Step 5: Commit** — `git add scripts/assemble_bigtech_panel.py scripts/bigtech_dv.py tests/test_assemble_bigtech_panel.py tests/test_bigtech_dv.py && git commit -m "thesis: R10 confirmed-zero encoding + iv2_staffed column + adoption-year DV basis (Majors 10/6, Mod 14)"`

### Task 3: LinkedIn CRO gap-fill (Moderate 24) — human gate G1

**Files:**
- Create: `data/ie/cro/linkedin_477441/` (README + extracted values CSV + document list)
- Modify: `scripts/assemble_bigtech_panel.py` (gap-fill merge)
- Test: `tests/test_assemble_bigtech_panel.py`

**Interfaces:**
- Produces (if filings exist): `data/ie/cro/linkedin_477441/linkedin_477441_financials.csv` with columns `fy_year, turnover_eur, avg_employees, doc_ref, source_quote`; panel microsoft rows gain LinkedIn amounts with `iv_source` extended to `"orbis_bigtech_2026-07-02+cro_gapfill_477441"`.

- [ ] **Step 1: Feasibility check (free).** Query CORE for company 477441's submissions list (same `POST /api/entity/search` + entity-detail endpoints used by `data/ie/cro/core_absence_check_2026-07-06/` — its README documents the method). Record the filed-documents list (B1 annual returns with/without financial statements, FS filings) per year 2018–2025 to `data/ie/cro/linkedin_477441/document_list.json` + README.

- [ ] **Step 2: STOP — human gate G1.** If financial statements ARE filed for the window: report the per-document list and cost to Sarah; she purchases via CORE and provides the PDFs (drop into `data/ie/cro/linkedin_477441/`). If NOT filed (non-designated ULC exemption): skip to Step 6 (fallback), documenting the exemption finding with the CORE evidence in the README.

- [ ] **Step 3: Extract.** From each purchased FS: turnover (EUR) + average monthly employees per FY → `linkedin_477441_financials.csv`, each row carrying `doc_ref` (CRO document id) + `source_quote` (the P&L/note line). Write failing test first:

```python
def test_linkedin_gapfill_merged(panel):
    """microsoft iv1/iv3 include LinkedIn Ireland (477441) via CRO gap-fill (Mod 24)."""
    ms24 = panel.query("firm_id=='microsoft' and year==2024").iloc[0]
    assert "cro_gapfill_477441" in str(ms24["iv_source"])
    assert ms24["iv3_ie_employment"] > 4159  # pre-gap-fill census employees
```

- [ ] **Step 4: Implement the merge** in `assemble_bigtech_panel.py`: after the Orbis per-firm-year aggregation, if `data/ie/cro/linkedin_477441/linkedin_477441_financials.csv` exists, add its per-FY turnover to microsoft's `iv1_ie_receipts` and `iv1_staffed_receipts` (LinkedIn Ireland is an operating entity) and employees to `iv3_ie_employment`, and append `+cro_gapfill_477441` to `iv_source` for affected rows. CRO turnover arrives in EUR units — convert to the panel's `th EUR` basis (`/1000.0`) and assert the input magnitude is plausible (`turnover_eur > 1e8`, LinkedIn Ireland is multi-billion) to catch unit mistakes fail-loud.

- [ ] **Step 5: Tests green + commit** — `git add data/ie/cro/linkedin_477441/ scripts/assemble_bigtech_panel.py tests/test_assemble_bigtech_panel.py && git commit -m "thesis: LinkedIn 477441 CRO gap-fill into microsoft iv1/iv3 (Mod 24)"`

- [ ] **Step 6 (fallback only):** If exempt/unfiled: commit the README documenting the finding + the pre-drafted limitation ships in Task 16 instead; no panel change; the Step-3 test is not added.

### Task 4: ctl1 for controls + press-run commit (Moderate 22)

**Files:**
- Create: `data/ie/guo_public/guo_size_controls.csv`
- Modify: `scripts/assemble_ie_control_panel.py` (ctl1 join) and `scripts/assemble_ie_control_panel.py` ctl3 encoding (see Task 6)
- Test: `tests/test_assemble_ie_control_panel.py`

**Interfaces:**
- Produces: control panel `ctl1_global_size` populated for boi + vodafone_ie (16/32 rows), NaN for centric/viec with documented reason; corpus columns match `guo_size_public.csv` (`firm_id, year, guo_value, guo_ccy, src_quality, source_url, source_quote`).

- [ ] **Step 1: Collect (research).** BOI Group plc total income and Vodafone Group plc revenue per FY 2018–2025 from their audited annual reports (boi: bankofireland.com investor relations; vodafone: vodafone.com/investors — note Vodafone's FY ends 31 March; map FY to calendar year by FY-end year minus 1 matching the ctl1 convention used for the Big Tech corpus — copy the convention documented in `data/ie/guo_public/` README and state the mapping in the new CSV's comment block). GBP values converted with the ECB year-end rates already in `data/ie/processed/` (entry 49.3 convention; extend `collect_ecb_rates.py` output to GBP if not present). Every row: `source_url` + `source_quote`.

- [ ] **Step 2: Failing test**

```python
def test_ctl1_populated_for_boi_vodafone(control_panel):
    for fid in ("boi", "vodafone_ie"):
        rows = control_panel[control_panel["firm_id"] == fid]
        assert rows["ctl1_global_size"].notna().all(), fid
    for fid in ("centric", "viec"):
        rows = control_panel[control_panel["firm_id"] == fid]
        assert rows["ctl1_global_size"].isna().all(), fid  # documented unobservable
```

- [ ] **Step 3: Implement** the join in `assemble_ie_control_panel.py` mirroring the Big Tech panel's ctl1 join from `guo_size_public.csv` (same EUR conversion, same `src_quality` flag column). Document centric (private-equity, no public consolidated accounts at Primary Slainte level) + viec (Newco Emera FR, no public consolidated FS) in the corpus comment block.

- [ ] **Step 4:** Tests green; commit `data/ie/guo_public/guo_size_controls.csv scripts/assemble_ie_control_panel.py tests/test_assemble_ie_control_panel.py scripts/collect_ecb_rates.py` (if touched).

Note: the "commit the press-excluded run" half of Mod 22 is satisfied by R5 already existing as a committed output — verify at CP2 that `r5.*` rows appear in the regenerated `three_spec_results.csv` and say so in the change log; no separate artifact.

### Task 5: Lobbying client-field pull (Moderate 23)

**Files:**
- Modify: `scripts/collect_lobbying_ie.py`
- Create: `data/ie/lobbying_ie/lobbying_client_field.csv` + `returns_raw_client/<firm>.json`
- Test: `tests/test_collect_lobbying_ie.py`

**Interfaces:**
- Produces: `fetch_org_returns_by_client(session, client_name) -> list[dict]` (mirror of `fetch_org_returns` with `client=<name>, lobbyist=""` in `_search_params`-style params); `lobbying_client_field.csv` with columns `firm_id, year, iv4_client, iv5_client`; the headline `lobbying_bigtech.csv`/`lobbying_controls.csv` are **untouched** (byte-identical).

- [ ] **Step 1: Failing tests** (monkeypatched session, following the existing pagination-test pattern in `tests/test_collect_lobbying_ie.py`):

```python
def test_client_search_params_use_client_not_lobbyist():
    p = cl._client_search_params("Google Ireland Limited", page=1)
    assert p["client"] == "Google Ireland Limited" and p["lobbyist"] == ""
    assert p["currentPage"] == 1  # 1-indexed (entry 47)


def test_client_pull_does_not_touch_headline_columns(tmp_path):
    # write_rows_csv on client rows produces iv4_client/iv5_client, never iv4_lobby_activity
    rows = [{"firm_id": "alphabet", "year": 2024, "iv4_client": 3, "iv5_client": 2}]
    out = tmp_path / "c.csv"
    cl.write_rows_csv(rows, out)
    df = pd.read_csv(out)
    assert "iv4_lobby_activity" not in df.columns
```

- [ ] **Step 2: Implement** `_client_search_params` (copy `_search_params`, swap the two fields) + `fetch_org_returns_by_client` (reuse the pagination loop + Total==fetched fail-loud guard verbatim — factor the loop into a shared `_paged_search(session, params_fn) -> list[dict]` used by both fetchers to stay DRY), and a `pull_client_field()` entry point writing the CSV + raw JSONs for the same 17-firm name sets already in the module. Dedup rule: a return already counted in the registrant-name pull (same return id) is **excluded** from `iv4_client` (client-channel = additional returns only); stamp counts of overlaps in the manifest.

- [ ] **Step 3: Run the live pull** (public API, no auth): `python scripts/collect_lobbying_ie.py --client-field` (add the argparse flag). Verify manifest totals; commit data + code + tests:

```bash
git add scripts/collect_lobbying_ie.py tests/test_collect_lobbying_ie.py data/ie/lobbying_ie/lobbying_client_field.csv data/ie/lobbying_ie/returns_raw_client/ data/ie/lobbying_ie/pull_manifest_client.json
git commit -m "thesis: lobbying.ie client-field supplementary pull -> iv4_client/iv5_client (Mod 23)"
```

### Task 6: DV2_draft convention + ctl3 symmetric encoding (Moderates 15, 25 data-side)

**Files:**
- Modify: `data/ie/noyb_edpb/edpb_art65_corpus.csv` (€0 recode + convention comment)
- Modify: `scripts/assemble_bigtech_panel.py` `load_art65` (midpoint convention)
- Modify: `scripts/assemble_ie_control_panel.py` (ctl3: NaN, not 0.0)
- Test: `tests/test_assemble_bigtech_panel.py`, `tests/test_assemble_ie_control_panel.py`

**Interfaces:**
- Produces: panel `dv2_draft` for meta-2023 (the €1.2B transfers decision year) includes the recoded 0; corpus gains `dv2_draft_lo`/`dv2_draft_hi` columns where a range/`up to` is sourced, with `dv2_draft = (lo+hi)/2` and endpoints preserved; control panel `ctl3_oss_share` is NaN everywhere (`ie_three_spec.build_design`'s cohort_fill already constructs the contrast at analysis time — verify, don't re-implement).

- [ ] **Step 1: Failing tests**

```python
def test_dv2_draft_zero_is_zero_not_nan(panel):
    """EDPB 1/2023: DPC draft proposed no fine; the observed 0 is data (Mod 15)."""
    row = panel.query("firm_id=='meta' and year==2023").iloc[0]
    assert pd.notna(row["dv2_draft"])  # 0 participates in the sum, no longer suppressed


def test_ctl3_symmetric_nan(control_panel):
    assert control_panel["ctl3_oss_share"].isna().all()  # no 0.0 imputation (Mod 25)
```

Plus a `test_ie_three_spec.py` regression proving `build_design(..., "combined", variant="B")` still fills the contrast from `sample` (existing cohort_fill path) when ctl3 is all-NaN on controls.

- [ ] **Step 2: Implement.** Corpus edit with a dated comment line citing EDPB Binding Decision 1/2023 (the existing row's own note documents the €0 — recode in place). `load_art65`: where `dv2_draft_lo`/`hi` present, `dv2_draft = midpoint`; endpoints carried into the panel as `dv2_draft_lo`/`dv2_draft_hi` for the descriptive table. Control assembler: delete the 0.0 fill, leave NaN.

- [ ] **Step 3:** Tests green; commit the four files.

### Task 7: CP1 — regenerate panels + invariant checkpoint

**Files:**
- Regenerate: `data/ie/processed/bigtech_panel.csv`, `data/ie/processed/control_cohort_panel.csv`, `data/ie/processed/combined_panel.csv`
- Test: full suite

**Steps:**

- [ ] **Step 1: Regenerate** — `python scripts/assemble_bigtech_panel.py && python scripts/assemble_ie_control_panel.py && python scripts/build_combined_panel.py`.

- [ ] **Step 2: Verify invariants (controller; record each with numbers in the commit message):**
  1. DV2 firm-year totals unchanged vs `main` (unless G2 fired — it must not have, or the batch stopped at Task 1).
  2. DV1 changes only on firm-years with census non-fine additions; list them.
  3. snap/alibaba iv1/iv3 = 0, `iv_source = confirmed_absent_core_2026-07-06`; iv2 nonmissing count rises from 65 to expected (13 firms × 7 years with GNI\*, minus remaining CRO holes); record exact count.
  4. microsoft iv1/iv3 strictly larger iff Task 3 landed.
  5. ctl1 controls 16/32 (or documented); iv4/iv5 headline byte-identical; `iv4_client` present.
  6. Panel shapes recorded (was 136 × 37).

- [ ] **Step 3: Full suite** — `python -m pytest tests/ -q`. Update panel-pinning tests ONLY where a Task-1–6 change explains the delta (justify per pin in the commit message).

- [ ] **Step 4: Commit** regenerated CSVs + any pin updates: `git add data/ie/processed/*.csv tests/ && git commit -m "thesis: CP1 — panels regenerated post data-layer batch; invariants verified (spec §2 CP1)"` — list every invariant + number in the body.

---

# PHASE 2 — ESTIMATION LAYER

### Task 8: Inference-integrity guards (Major 4 + Minors 32, 33)

**Files:**
- Modify: `scripts/ie_three_spec.py` (`draw_weights`, `_t_stats`, `score_wcb_pvalue`, `score_wcb_ci`, `result_row`, `write_markdown_tables` preamble)
- Modify: `scripts/run_three_spec_analysis.py` (`_run_cell` stamps)
- Test: `tests/test_ie_three_spec.py`

**Interfaces:**
- Produces: `effective_clusters(S_g, tol=1e-8) -> int`; `score_wcb_pvalue(..., diagnostics=False)` → when `diagnostics=True` returns `(p, {"g_eff": int, "invalid_draws": int, "support_size": int, "enumerated": bool})`; `check_p_profile(design, estimator, coef, weights, est, se) -> bool`; `result_row(..., g_eff=None, wcb_invalid_draws=None, wcb_support=None)` — three new CSV columns; `_ROW_KEYS` in the driver extended to match (order: insert after `wcb_clusters`).

- [ ] **Step 1: Failing tests**

```python
def test_effective_clusters_counts_nonzero_scores():
    S_g = np.array([[5.4, 0.1], [1.7, 0.2], [1e-12, 1e-12], [0.8, 0.3]])
    assert ts.effective_clusters(S_g) == 3


def test_nan_tstar_excluded_not_counted(monkeypatch):
    """A NaN t* draw must reduce the denominator, not count as non-exceedance (Major 4)."""
    panel = ts.toy_panel(seed=3)
    d = ts.build_design(panel, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    real_t = ts._t_stats
    def poisoned(S_g, bread, j, weights):
        out = real_t(S_g, bread, j, weights)
        if len(out) > 1:
            out[::7] = np.nan  # poison ~14% of draws
        return out
    monkeypatch.setattr(ts, "_t_stats", poisoned)
    p, diag = ts.score_wcb_pvalue(d, "ppml", d.meta["iv_col"], reps=499, diagnostics=True)
    assert diag["invalid_draws"] > 0
    assert 0 < p <= 1


def test_rademacher_enumerates_at_small_G():
    w = ts.draw_weights(4, reps=999, kind="rademacher", seed=1)
    assert w.shape == (16, 4)  # 2^4 full enumeration, not 999 draws
    assert len(np.unique(w, axis=0)) == 16


def test_ci_not_invertible_flagged(monkeypatch):
    """When p(b0) is non-monotone beyond tolerance, score_wcb_ci returns None + reason."""
    panel = ts.toy_panel(seed=5)
    d = ts.build_design(panel, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    monkeypatch.setattr(ts, "check_p_profile", lambda *a, **k: False)
    out = ts.score_wcb_ci(d, "ppml", d.meta["iv_col"], reps=199)
    assert out is None
```

- [ ] **Step 2: RED**, then implement:

```python
def effective_clusters(S_g, tol=1e-8):
    """Clusters whose restricted-score row is materially nonzero — the count WCB
    randomization actually operates on (peer review Major 4)."""
    return int((np.abs(S_g).max(axis=1) > tol).sum())
```

`draw_weights`: for rademacher, when `2 ** n_clusters <= reps`, return the full enumeration (`np.array(list(itertools.product([-1.0, 1.0], repeat=n_clusters)))`).

`score_wcb_pvalue`: compute `t_star`, then `valid = np.isfinite(t_star)`; `p = (1 + np.sum(np.abs(t_star[valid]) >= abs(t_obs))) / (1 + valid.sum())`; diagnostics dict per Interfaces (`support_size = len(np.unique(np.round(np.abs(t_star[valid]), 10)))`, `g_eff = effective_clusters(S_g)`, `enumerated` flag from draw_weights via shape). Keep the plain-float return by default so every existing call site is untouched.

`check_p_profile`: evaluate `p_at(b0)` on the 9-point grid `est + se * array([-4,-3,-2,-1,0,1,2,3,4])` (shared weight draws); require p non-increasing moving outward from its argmax on each side within tolerance `2 * sqrt(0.2*0.8/len(weights))`; wrap each evaluation in `try/except` over `NOT_ESTIMABLE`-style numerical exceptions — an IRLS crash inside the grid is itself a profile failure (`return False`). `score_wcb_ci` calls it first; on `False` returns `None` (driver stamps the reason in notes: `"CI not invertible (weak identification / non-monotone p(b0))"`).

Driver `_run_cell` (ppml branch): call `score_wcb_pvalue(..., diagnostics=True)` once for webb, reuse `diag`; stamp `g_eff`, `wcb_invalid_draws`, `wcb_support` into the row; if `diag["invalid_draws"] / reps > 0.01`, append `" | wcb_unreliable: >1% invalid draws"` to notes; if `g_eff < 5`, append `" | FE p descriptive: G_eff < 5"` for fe cells. Preamble additions (in `write_markdown_tables`): the inference-of-record sentence, the G_eff explanation, and the SE convention note: `"Cluster SEs use statsmodels' small-sample-corrected CR1 convention (×~1.026 vs uncorrected on this design)."`

- [ ] **Step 3:** GREEN + full suite; commit the three files.

### Task 9: Verdict layer + confirmatory stamps (Major 3 residuals + Major 12 labels)

**Files:**
- Modify: `scripts/ie_three_spec.py` (`REPS_CI`, `divergence_verdict`, preamble), `scripts/run_three_spec_analysis.py` (verdict call sites, seed sweep, `role` column)
- Test: `tests/test_ie_three_spec.py`, `tests/test_run_three_spec.py`

**Interfaces:**
- Produces: `REPS_CI = 9999`; `divergence_verdict(beta_pooled, ci_pooled, beta_fe, ci_fe, p_fe_at0=None, reps=REPS_CI) -> str` returning `"same-sign" | "uninformative" | "divergent"`; `seed_sweep_ci(panel, dv, iv, seeds=(1,2,3,4,5)) -> list[tuple]` in the driver; result rows gain `role` column (`"confirmatory"` for `primary.dv1.iv2.pooled.A`, else `"exploratory"`; verdict rows blank); `CONFIRMATORY_RUN_ID = "primary.dv1.iv2.pooled.A"` and `DISCLOSURE` constants.

- [ ] **Step 1: Failing tests**

```python
def test_verdict_renamed_same_sign():
    assert ts.divergence_verdict(0.5, (0.1, 0.9), 0.2, (0.05, 0.4)) == "same-sign"


def test_tie_region_uninformative():
    """Opposite signs + disjoint CIs, but p(0) within 2 MC SEs of 0.20 -> uninformative
    (spec §1 verdict rules). MC SE at 9999 reps ~ 0.004."""
    v = ts.divergence_verdict(0.5, (0.2, 0.9), -0.3, (-0.6, -0.1), p_fe_at0=0.195, reps=9999)
    assert v == "uninformative"
    v2 = ts.divergence_verdict(0.5, (0.2, 0.9), -0.3, (-0.6, -0.1), p_fe_at0=0.10, reps=9999)
    assert v2 == "divergent"


def test_reps_ci_is_9999():
    assert ts.REPS_CI == 9999


def test_confirmatory_role_column(fixture_results_rows):
    df = pd.DataFrame(fixture_results_rows)
    conf = df[df["role"] == "confirmatory"]
    assert list(conf["run_id"]) == ["primary.dv1.iv2.pooled.A"]
```

- [ ] **Step 2: RED**, then implement:

```python
def divergence_verdict(beta_pooled, ci_pooled, beta_fe, ci_fe, p_fe_at0=None, reps=REPS_CI):
    """Verdict taxonomy v2 (spec 2026-07-06 §1; supersedes the 07-04 label
    'convergent' -> 'same-sign', rule unchanged). Tie region: a sign disagreement
    whose FE p(b0=0) sits within 2 Monte-Carlo SEs of alpha=0.20 is classified
    'uninformative' — the CI-disjointness call is inside bootstrap noise there."""
    if np.sign(beta_pooled) == np.sign(beta_fe):
        return "same-sign"
    if p_fe_at0 is not None:
        mc_se = np.sqrt(0.20 * 0.80 / reps)
        if abs(p_fe_at0 - 0.20) <= 2 * mc_se:
            return "uninformative"
    overlap = (ci_pooled[0] <= ci_fe[1]) and (ci_fe[0] <= ci_pooled[1])
    return "uninformative" if overlap else "divergent"
```

Driver: `run_primary` passes the fe cell's already-computed `p_wcb_webb` as `p_fe_at0`. `seed_sweep_ci` re-runs `score_wcb_ci` for the fe cell of any divergent (dv, iv) at seeds 1–5 and appends `"seed_sweep: ci_hi@seeds1-5=[...]"` to the verdict row's notes; the stratified per-cluster follow-up (Ch A promise) = for each retained firm, the fe cell re-fit dropping that firm (reuses R20 machinery from Task 12 — if Task 12 not yet merged, implement the 4-refit loop here and let Task 12 reuse it: `lofo_refits(panel, dv, iv) -> list[row]`). `role` column: set in `result_row` via a `role=` kwarg; driver passes `"confirmatory" if run_id == CONFIRMATORY_RUN_ID else "exploratory"`. Preamble gains: the D4 disclosure sentence verbatim from the spec §1 + `"Family size: the full grid comprises ~{n} estimated cells; only the confirmatory cell carries confirmatory weight."` with n computed from the rows.

- [ ] **Step 3:** GREEN + full suite; commit.

### Task 10: Hygiene batch (Moderates 17, 18, 20, 21, 25-label)

**Files:**
- Modify: `scripts/ie_three_spec.py`, `scripts/run_three_spec_analysis.py`
- Test: `tests/test_ie_three_spec.py`, `tests/test_run_three_spec.py`

**Interfaces:**
- Produces: rows gain `firms_in_sample` (comma-joined sorted); GEE/negbin analytic p uses `scipy.stats.t.cdf(..., df=G-1)`; GEE display label `pa_gee` in a new `estimator_label` column (`run_id` strings unchanged — join stability); `fit_model` GEE branch retries `cov_struct=sm.cov_struct.Independence()` when Exchangeable fails to converge (note stamped `"gee_fallback: independence working correlation"`); `fit_negbin_profiled(design, alphas=(0.5, 1.0, 1.5, 2.0))` — GLM NegativeBinomial at fixed alpha, best log-likelihood wins, `notes` stamps the alpha; R1 rows: `p_wcb_webb`/`p_wcb_rademacher` become the **score-WCB** p's (the conservative implementation) with wildboottest p's in new `p_wbt_webb`/`p_wbt_rademacher` columns; R6 output rows relabel the ctl3 display name `bigtech_contrast` (Mod 25 label-side; panel column name unchanged); preamble states the estimation window (`"iv2 cells estimate on 2018–2024: GNI* unpublished for 2025"`) and the PPML-vs-OLS FE sign-flip sentence.

- [ ] **Step 1: Failing tests** — (a) `firms_in_sample` present and sorted on a fixture row; (b) `t(G-1)`: for a fixture GEE fit with G=13, p must equal `2*(1-t.cdf(|z|, df=12))` not the normal (pin both, assert the row carries the t version); (c) `fit_negbin_profiled` returns a Fit with finite params on `toy_panel` and stamps alpha; (d) R1 rows carry both p families with score-WCB in the headline columns; (e) `estimator_label` maps `gee -> pa_gee`.

- [ ] **Step 2: Implement.** All are localized: `_run_cell`'s gee/negbin branches (`from scipy.stats import t as t_dist`; `df = f.n_clusters - 1`); `fit_model` gee retry wrapped in `try` + convergence check; negbin: R2 call site becomes `estimator="negbin_profiled"` handled in `_run_cell_safe`'s validation set + `_run_cell` calling `fit_negbin_profiled`; R1 branch reorders which p's land where (keep both computations that already exist — this is a column re-mapping, not new estimation); `firms_in_sample = ",".join(sorted(d.cluster.unique()))` in `result_row` via kwarg.

- [ ] **Step 3:** GREEN + full suite; commit.

### Task 11: Rungs R10–R15 (Majors 2, 6, 9, 10-sensitivity)

**Files:**
- Modify: `scripts/ie_three_spec.py` (`CONTROL_COLS` entries, `build_design` `ctl2_col` extension + `force_ctl2`, `loglik` in `result_row`), `scripts/run_three_spec_analysis.py` (rung blocks + `mask_confirmed_zero` + `add_trend_columns`)
- Test: `tests/test_ie_three_spec.py`, `tests/test_run_three_spec.py`

**Interfaces:**
- Produces: `mask_confirmed_zero(panel) -> panel copy` (snap/alibaba iv1/iv2/iv2_staffed/iv3 → NaN — the pre-R10-encoding state); `add_trend_columns(panel) -> panel copy` adding `year_index` (year − 2018, float) and `ctl2_resid_budget` (residual of log ctl2_budget on year, fit once on the 8 aggregate pairs); `CONTROL_COLS` gains `"ctl2_year_index": ("year_index", "year_index", None)` and `"ctl2_resid": ("ctl2_resid_budget", "ctl2_resid", None)`; `build_design(..., ctl2_col=...)` accepts the two new keys (extend the `key2` map); `build_design(..., force_ctl2=False)` adds ctl2 to a variant-A design without ctl1 (guarded: pooled/re only); `IV_SPECS` gains `"iv2_staffed": ("iv2_staffed_over_gnistar", "iv2staffed_pp", lambda s: s * 100.0)`; `result_row(..., loglik=None)` from `res.llf` where available.
- Run-ids: `r10.<dv>.iv2.<spec>.A` (masked panel; pooled-A + fe-A, dv1+dv2), `r11.<dv>.iv2.pooled.B_yearindex`, `r12.<dv>.iv2.pooled.B_ctl2resid`, `r13.<dv>.iv2_staffed.{pooled.A,pooled.B,fe.A}`, `r14.<dv>.iv2.{pooled,fe}.A_exallholding` (drop apple+pdd+roadget), `r15.<dv>.iv2.pooled.{A,A+ctl1,A+ctl2,B}_commonsample` (dv1+dv2).

- [ ] **Step 1: Failing tests** — (a) `mask_confirmed_zero` NaNs exactly the snap/alibaba iv cells and nothing else; (b) `add_trend_columns` residual is orthogonal to year (`abs(corr) < 1e-8`) and year_index spans 0–7; (c) `build_design(ctl2_col="ctl2_year_index", variant="B", spec="pooled")` design has `year_index` and no `log_ctl2_*` column; (d) `force_ctl2` on variant A adds exactly one ctl2 column, no ctl1; (e) R15 sample-equality guard: driver helper `run_r15(panel, dv, ...)` asserts identical `nobs` across its four cells (fail-loud), tested on `toy_panel` with one ctl1 NaN injected.

- [ ] **Step 2: Implement.** `build_design` `key2` map extension; `force_ctl2` mirrors `force_ctl1` (append `"ctl2_budget"` unless a ctl2 key already present; raise `DesignConstraintError` for fe spec). R11/R12 cells: **no H2 companion row** is generated (the companion's `ctl2_column()` would fail-loud on zero `log_ctl2_*` columns — pass an explicit `companion=False` flag through `_run_cell`/`_run_cell_safe` for these run-ids and stamp `notes` with `"trend-falsification rung: capacity column replaced; loglik comparison vs matched pooled-B fit"`). R15: driver pre-masks `panel_b = panel[panel["ctl1_global_size"].notna() & panel["iv2_receipts_over_gnistar"].notna() & panel["ctl2_dpc_budget"].notna()]`, then runs pooled A (plain), A+ctl1 (`force_ctl1=True`), A+ctl2 (`force_ctl2=True`), B — asserting equal `nobs` across the four rows before appending. The trend-rule comparison (spec §1): after R11 rows compute, the driver writes into the change-log input a small dict `{cell: (llf_ctl2, llf_yearindex, same_sign: bool)}` — Task 13 formats it. Also in this task: extend `CAVEATS["apple_scope"]` to cover iv3 (AOI's consolidated ~8–9× workforce), PDD/Roadget (all-holding iv1), and Microsoft's 2021→2022 holding-flow jump (€2.49bn→€54.6bn intra-group; Major 6) — R13/R14 are the rungs this caveat points at.

- [ ] **Step 3:** GREEN + full suite (`--fast` driver smoke on `toy_panel` extended to touch each new rung path); commit.

### Task 12: Rungs R16–R22 (Majors 10-placebo, 11-runitem, 12-lags; Moderates 13, 14, 18)

**Files:**
- Create: `scripts/collect_home_lsa_dv.py`, `tests/test_home_lsa_dv.py`
- Modify: `scripts/ie_three_spec.py` (`add_lag_columns`, `IV_SPECS` lag/lead entries, `DV_TRANSFORMS` raw bypass), `scripts/run_three_spec_analysis.py` (rung blocks)
- Test: `tests/test_ie_three_spec.py`, `tests/test_run_three_spec.py`, `tests/test_home_lsa_dv.py`

**Interfaces:**
- Produces: `add_lag_columns(panel) -> panel copy` adding `iv4_lag1`, `iv5_lag1`, `iv4_lead1`, `iv5_lead1` (`groupby("firm_id")[col].shift(±1)`, panel sorted firm/year first); `IV_SPECS` entries `"iv4_lag1"`, `"iv5_lag1"`, `"iv4_lead1"`, `"iv5_lead1"` (source = same-named columns, no transform); `collect_home_lsa_dv.build_home_lsa_panel(tracker_path=...) -> pd.DataFrame` with columns `firm_id, year, dv1_home_count, dv2_home_eur` for amazon/booking/snap/alibaba 2018–2025 (zeros filled; `HOME_LSA = {"amazon": "LUXEMBOURG", "booking": "THE NETHERLANDS", "snap": "UNITED KINGDOM", "alibaba": "THE NETHERLANDS"}` — home-LSA convention per the panel's ctl5 assignment, PROCESS_LOG entry 28; controller aliases per firm documented in-module); `FINE_OVERRIDES = {"ETid-778": (746_000_000.0, "<source_url>", "<quote>")}` — the CNPD amount is public via Amazon's 2021 10-Q disclosure; the implementer verifies the URL live and records the verbatim quote (never construct it).
- Run-ids: `r16.<dv>.{iv4_lag1,iv5_lag1}.{pooled,fe}.A`, `r17.<dv>.{iv4_lead1,iv5_lead1}.{pooled,fe}.A` (notes: `"direction diagnostic: future lobbying 'predicting' current enforcement indicates reverse causation"`), `r18.dv1_home.iv2.pooled` + `r18.dv2_home.iv2.pooled` (built by `_r18_placebo_rows` on the R8 pattern — direct statsmodels PPML `dv_home ~ const + iv2_pp` on the 4-firm subsample, score-WCB p via the module machinery on a hand-built `Design`; on `NOT_ESTIMABLE_EXC` → not_estimable row + a descriptive contrast table appended to the robustness md: firm × Σdv1_home × Σdv2_home × mean iv2), `r19.<dv>.{iv2,log_iv1}.{pooled,fe}.A_exxcorp` (drop_firms=("xcorp",)), `r20.dv2.<iv>.fe.A_drop_<firm>` for iv in PRIMARY_IVS × the 4 FE-retained firms, `r21.<dv>.iv2.{pooled,fe}.A_adoptionyear` (panel rebuilt via `load_bigtech_fines(year_basis="adoption")` — implemented in THIS task: `assemble_bigtech_panel.py` gains a `--year-basis` flag writing `bigtech_panel_adoption.csv` beside the primary, `build_combined_panel.py` a matching optional output, and the driver an `--adoption-panel <path>` argument), `r22.dv2.iv2.{pooled,fe}.A_raweur` (estimator `ols_log1p` with `dv2_raw=True` — `build_design` gains the kwarg bypassing `DV_TRANSFORMS`).

- [ ] **Step 1: Failing tests** — (a) `add_lag_columns`: hand-built 2-firm × 3-year frame, assert lag/lead alignment and NaN at edges, and **no cross-firm leakage** (firm boundaries produce NaN, not the neighbour's value); (b) `build_home_lsa_panel` on a fixture tracker: booking-2020 = (1, 475000.0), amazon-2021 = (1, 746000000.0) via override, snap all-zero rows present; (c) placebo fallback: `_r18_placebo_rows` on a degenerate fixture returns not_estimable rows + a descriptive block string; (d) `dv2_raw=True` design y equals raw EUR (pin one fixture value); (e) r20 run-ids enumerate exactly 4 drops per cell.

- [ ] **Step 2: Implement**, following the Interfaces block exactly. `_r18_placebo_rows` documents in its docstring the pre-registered fallback (spec §1) and cites `data/eu/enforcement/enforcement_tracker.csv` + the override provenance. The 4-firm placebo panel joins IE iv2 from the main panel (post-R10 encoding: snap/alibaba iv2 = 0 where GNI\* exists).

- [ ] **Step 3:** GREEN + full suite; commit (code, tests, and the new script; no outputs yet — CP2 regenerates).

### Task 13: CP2 — full regeneration + change log (human gate G3)

**Files:**
- Regenerate: `outputs/ie/three_spec_primary.md`, `outputs/ie/three_spec_robustness.md`, `outputs/ie/three_spec_results.csv`, `outputs/ie/three_spec_h2_companion.md`, `outputs/ie/three_spec_h2_companion.csv`
- Create: `outputs/ie/three_spec_change_log.md`
- Test: `tests/test_run_three_spec.py` structural pins

**Steps:**

- [ ] **Step 1: Full run** — `python scripts/run_three_spec_analysis.py` (default reps; expect materially longer runtime with CI reps 9999 + new rungs; do NOT use `--fast`). Record wall time.

- [ ] **Step 2: Change log.** Compare `git show main:outputs/ie/three_spec_results.csv` vs regenerated, cell-by-cell on `run_id`: coefficient/p/CI/verdict changes, each attributed to a cause from {R10 encoding (sample 11→13), census DV1 additions, CI reps 9999, tie region, NaN-t\* guard, invertibility stamp, GNI\*-window, gap-fill}; new rungs listed with their headline reads (mechanical, no interpretation); the R11 trend-rule evaluation stated per cell (`llf_ctl2` vs `llf_yearindex`, same-sign flag) with the spec-§1 rule's verdict: **triggered or not**. Also verify + state: R5 rows present (Mod 22 note), byte-identical `iv4`/`iv5` headline columns, verdict taxonomy labels now "same-sign".

- [ ] **Step 3: Update structural pins** in `tests/test_run_three_spec.py` line-by-line with the change-log justification; full suite green.

- [ ] **Step 4: Commit** outputs + change log + pins.

- [ ] **Step 5: STOP — human gate G3.** Present `outputs/ie/three_spec_change_log.md` to Sarah. Phase 3 does not start until she has reviewed it (the capacity reframe decision 4d and the equivalence-verdict wording depend on what the numbers say).

---

# PHASE 3 — REPORTING AND PROSE

### Task 14: Power framing (Major 1)

**Files:**
- Create: `scripts/report_power_framing.py`, `tests/test_report_power_framing.py`
- Create: `outputs/ie/three_spec_power.md`

**Interfaces:**
- Produces: `sd_iqr_of_iv(panel, iv_key, sample="bigtech") -> (sd, iqr)` on the estimation sample (rows where the derived IV is finite); `rate_ratio_ci(coef_ci, scale) -> (exp(lo*scale), exp(hi*scale))`; `mde(se_eff, alpha=0.20, power=0.80) -> float` = `(z_{1-alpha/2} + z_{power}) * se_eff` with `se_eff = ci80_halfwidth / 1.2816`; `equivalence_verdict(rr_ci, region=(0.80, 1.25)) -> "within" | "exceeds"`; main() reads `outputs/ie/three_spec_results.csv` + `data/ie/processed/combined_panel.csv`, emits per-SD and per-IQR rate-ratio CIs + MDE + the equivalence verdict for every footprint-IV cell with a CI (iv2, iv2_staffed, log_iv1, log_iv3, wedge), and prints the confirmatory cell's verdict sentence first.

- [ ] **Step 1: Failing tests** — pin `mde(1.0)` = `1.2816 + 0.8416 = 2.1232` (scipy z-quantiles at α=0.20/power .80); `rate_ratio_ci((-0.0335, 0.0488), 24.0)` ≈ `(exp(-0.804), exp(1.171))` (the review's own Major-1 numbers as the worked example); `equivalence_verdict((0.9, 1.1))` = "within", `((0.45, 3.2))` = "exceeds".

- [ ] **Step 2: Implement + run** on the CP2 outputs → `outputs/ie/three_spec_power.md` with a preamble stating the pre-registered region [0.80, 1.25] (spec §1) and the honest sentence: if the confirmatory CI exceeds it, "H1 verdict: underpowered null; H2's first conjunct not certified" — the module writes whichever branch the numbers dictate, verbatim from these two pre-registered alternatives.

- [ ] **Step 3:** GREEN; commit script + tests + output; REPRODUCE.md gains the invocation (folded into Task 16's stage write-up).

### Task 15: H3 descope + protocol reconciliation (Majors 8, 11) + capacity reframe if triggered (Major 2)

**Files:**
- Modify: `PROCESS_LOG.md` (entries: H3 descope; ladder reconciliation), `draft/01_research_design.md`, `draft/02_data_and_protocol.md`, `draft/outline.md`, `proposals/Dissertation_Proposal_IE_Pivot_Novotny_25377750.md`

**Steps (each its own commit):**

- [ ] **Step 1: H3 descope entry + prose.** PROCESS_LOG entry (next number): DECISION = H3 retired from the firm-level design to the EU-27 backdrop chapter (D2; rationale: post-GDPR dummy ≡ 1 in-window, prose/signature contradiction at `draft/01_research_design.md:74-84`, 92.3%-zero panel). Edit Ch A §2 (hypotheses list) + §6, outline, and proposal so H3 appears only as an EU-27 backdrop claim; delete the firm-level interaction signature text. SUPERSEDES line naming the Ch A H3 paragraphs.

- [ ] **Step 2: Ladder reconciliation entry + Ch B §5.** PROCESS_LOG entry: a table mapping every promised robustness item across proposal / Ch B §5 / 07-04 spec → its R-number (R1–R22) or documented retirement (domestic-only DV: moot, all 15 decisions cross-border; DV2_draft regressions: descriptive-only per entry-50 decision 3, N=3; missing-CRO-exclusion: superseded by R10 encoding + Mod-17 window declaration; footprint composites: retired — R13/R14 supersede as the mismeasurement probes). Rewrite Ch B §5 against the executed grid ("on the IE-LSA-firm subset" → all 13 firms with ctl5; dated correction note), outline Stage 2–3 to match, and Ch A §4's DV2_draft paragraph to the N=3 descriptive reality. Also: Ch B §2's "cross-checked against the DPC decisions database" claim rewritten to cite the Task-1 census artifact (DV1/DV2 are now tracker × census-reconciled — Major 7's prose half), and H2's "conditional on case complexity" clause rewritten per Mod 25 (the clause is vacuous within Big Tech where ctl3 ≡ 1.0 — state it, don't imply it).

- [ ] **Step 3: Capacity text per the trend rule.** Read the CP2 change log's R11 verdict. If **triggered**: rewrite the H2 capacity claims in Ch A §2/§6 + proposal to descriptive co-trending (pre-registered wording direction, spec §1/§4d) and extend the ctl2 caveat in `ie_three_spec.py` `CAVEATS["ctl2_year_level"]` to name identification (`"...and is collinear (r≈0.98) with a linear year trend: positive capacity coefficients are observationally equivalent to a secular enforcement ramp"` — one-line code change, no re-run needed since it's display text; regenerate the two md files only, verify CSV byte-identical). If **not triggered**: add the R11/R12 result as the answer to the viva question in Ch A §6 instead.

### Task 16: Limitations, citations, prose sweep, close-out (Majors 1-prose; Moderate 27; hygiene)

**Files:**
- Modify: `draft/01_research_design.md` (limitations block), `references.md`, `proposals/...` (if Mantelero swap), `REPRODUCE.md` (Stage 17), `CLAUDE.md` (session history), `HANDOFF.md`, `PROCESS_LOG.md` (batch entry)

**Steps (each its own commit):**

- [ ] **Step 1: "Precisely-estimated" sweep.** `grep -rn "precisely.estimated\|precise zero\|precisely estimated" --include="*.md" .` (excluding PROCESS_LOG history + private_notes) → replace with the underpowered-null framing consistent with Task 14's verdict. Also sweep `"falsification group"` → "structural contrast" outside PROCESS_LOG history.

- [ ] **Step 2: Limitations block.** Into Ch A's limitations feeder section: the 12 items from `private_notes/peer_review_claude_2026-07-06.md` §"Limitations to Disclose", updated: #1 with Task-14 numbers; #2 with the CP2 G_eff stamps; #4 → cite the census artifact (Major 7 fix); #6 → drop if Task 3 landed, else verbatim; #10 → the D4 designation + post-batch family size; #11 → softened per R16/R17 results; #12 → the tie-region rule + post-CP2 seed-sweep facts.

- [ ] **Step 3: Citations (Moderate 27).** Crossref REST (polite UA, entry-39 method) on the six: Dal Bó 2006 `10.1093/oxrep/grj013`; Culpepper 2011 (Cambridge URL); Culpepper & Reinke 2014 `10.1177/0032329214547342`; Dür/Marshall/Bernhagen 2019 (Michigan URL); Culpepper & Thelen 2020 `10.1177/0010414019852687`; Lee & Liang 2025 (SSRN URL). Fix or flag each in `references.md`. Mantelero (2017): read the paper's abstract/intro; if the procedural/substantive/strategic typology is absent, swap the proposal's attribution to Galligan (1990) / Hawkins (2002) / Black (2001) — verified cites only.

- [ ] **Step 4: Close-out.** PROCESS_LOG batch entry (decisions D1–D7 recap, per-phase results, CP1/CP2 invariants, result deltas — mechanical record); REPRODUCE.md Stage 17 (census, gap-fill, client-field pull, adoption panel, driver, power framing — exact commands + SHA notes); `research-check-staleness` sweep; CLAUDE.md session history; HANDOFF refresh (next: results chapter — gate now open; Mod 26 Ch B §2–§4 pass rides with drafting); MemPalace filing per the PROCESS_LOG filing procedure. Merge decision via `superpowers:finishing-a-development-branch`.

---

## Execution notes

- Tasks 1–6 are parallelizable across subagents (distinct files) — Task 2 depends on Task 1's census only for the adoption-year join (its Step-3 census read); if run concurrently, Task 2's implementer stubs the join against the fixture and the real join is verified at CP1.
- Tasks 8→9→10→11→12 are sequential (same two files).
- Tasks 14–16 only start after G3.
- Per-task review gates per superpowers:subagent-driven-development; whole-branch final review before merge.
