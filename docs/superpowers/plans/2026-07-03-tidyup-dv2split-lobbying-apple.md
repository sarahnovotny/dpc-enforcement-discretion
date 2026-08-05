# Tidy-up Triple Implementation Plan (DV2 split · 17-firm lobbying re-pull · Apple C1-dedup + euro-split)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement spec `docs/superpowers/specs/2026-07-03-tidyup-dv2split-lobbying-apple-design.md` — split tracker row ETid-1543 into its two underlying DPC decisions, re-pull lobbying.ie for all 17 firms (13 Big Tech + 4 controls), and run the Apple C1-dedup robustness pass + populate the imputed euro-split.

**Architecture:** Three independent workstreams touching the existing collector→assembler pipeline: (1) a committed `DECISION_SPLITS` constant in `scripts/bigtech_dv.py` + one new row in the DV3 corpus; (2) control-firm maps + two-CSV output in `scripts/collect_lobbying_ie.py` + an iv4/iv5 loader in `scripts/assemble_ie_control_panel.py`; (3) a new read-only robustness script + removal of the Adaptation-2 deferral in `scripts/assemble_bigtech_panel.py`. Panels regenerate once at the end.

**Tech Stack:** Python 3.12 (venv `~/Github/python3.12-venv/`), pandas, pytest, requests (network pull only).

## Global Constraints

- Working dir for all commands: `/Users/sarahnovotny/Github/research/ASDS_thesis`. Activate venv first: `source ~/Github/python3.12-venv/bin/activate`.
- `tests/conftest.py` puts `scripts/` on `sys.path` — tests import bare module names (`import bigtech_dv as dv`).
- Raw source files are READ-ONLY: `data/eu/enforcement/enforcement_tracker.csv`, everything under `data/ie/orbis_*`. Corrections live in code or curated corpora, never in raw snapshots.
- **Never construct URLs, DOIs, or dates from memory** (auto-memory `feedback_verify_urls`). Every new corpus date needs a live-verified source URL + verbatim quote. URLs already present in committed corpora may be reused as-is (they were verified at curation).
- Git: stage **explicit paths only**, never `git add -A` (auto-memory `feedback_subagent_explicit_git_add`). End commit messages with `Co-Authored-By: Claude Fable 5 <noreply@anthropic.com>`.
- All money EUR; receipts in th EUR; fines in EUR units.
- Full suite must be green at every commit: `python -m pytest tests/ -q` (56 tests pre-plan; ~69 after).

---

### Task 1: `DECISION_SPLITS` — split ETid-1543 in `bigtech_dv.py`

**Files:**
- Modify: `scripts/bigtech_dv.py` (constant after `BIGTECH_FINE_ALIASES`; helper + call inside `load_bigtech_fines`)
- Test: `tests/test_bigtech_dv.py` (append)

**Interfaces:**
- Consumes: existing `load_bigtech_fines()` internals — the `ie` frame after alias-map filtering has columns `etid`, `controller`, `firm_id`, `fine_amt` (float, NaN→0.0 already applied), plus all raw tracker columns.
- Produces: `DECISION_SPLITS: dict[str, list[dict]]` and `apply_decision_splits(ie: pd.DataFrame) -> pd.DataFrame` (pure; requires only `etid` + `fine_amt` columns). Task 7 relies on meta-2023 `dv1_enf_count == 4` in the regenerated panels.

- [ ] **Step 1: Write the failing tests** — append to `tests/test_bigtech_dv.py`:

```python
import pandas as pd
import pytest


def test_decision_splits_constant():
    """ETid-1543 splits into IN-18-5-5 (€210M) + IN-18-5-7 (€180M) = €390M."""
    splits = dv.DECISION_SPLITS["ETid-1543"]
    assert len(splits) == 2
    assert sum(s["fine_eur"] for s in splits) == 390_000_000
    inquiries = {s["inquiry"] for s in splits}
    assert any("IN-18-5-5" in i for i in inquiries)
    assert any("IN-18-5-7" in i for i in inquiries)


def test_apply_decision_splits_on_fixture():
    """Split replaces the matched row with n rows; totals preserved; fail-loud."""
    ie = pd.DataFrame({
        "etid": ["ETid-1543", "ETid-9999"],
        "fine_amt": [390_000_000.0, 5_000_000.0],
        "controller": ["Meta Platforms Ireland Limited", "Other Ltd"],
    })
    out = dv.apply_decision_splits(ie)
    assert len(out) == 3
    split_rows = out[out["etid"] == "ETid-1543"]
    assert sorted(split_rows["fine_amt"]) == [180_000_000.0, 210_000_000.0]
    # untouched row survives unchanged
    assert out[out["etid"] == "ETid-9999"]["fine_amt"].iloc[0] == 5_000_000.0

    # fail-loud: wrong total
    bad = ie.copy()
    bad.loc[bad["etid"] == "ETid-1543", "fine_amt"] = 400_000_000.0
    with pytest.raises(AssertionError):
        dv.apply_decision_splits(bad)

    # fail-loud: stale key (etid absent from data)
    with pytest.raises(AssertionError):
        dv.apply_decision_splits(ie[ie["etid"] != "ETid-1543"])


def test_meta_2023_split_in_real_tracker():
    """meta-2023 = 4 decisions post-split; firm-year fine total unchanged."""
    fines = dv.load_bigtech_fines()
    row = fines[(fines["firm_id"] == "meta") & (fines["year"] == 2023)].iloc[0]
    assert int(row["dv1_enf_count"]) == 4   # 1543a, 1543b, 1578, 1844
    assert float(row["dv2_fine_amount"]) == pytest.approx(1_595_500_000.0)


def test_split_preserves_grand_total_vs_raw_tracker():
    """Sum of dv2 across all firm-years equals the raw mapped-IE tracker sum."""
    raw = pd.read_csv(dv.ENF_TRACKER)
    ie_mask = (
        raw["authority"].astype(str).str.contains("Ireland", case=False, na=False)
        | (raw["country_code"].astype(str).str.strip() == "IE")
    )
    ie = raw[ie_mask].copy()
    ie["firm_id"] = ie["controller"].astype(str).str.strip().map(dv.BIGTECH_FINE_ALIASES)
    raw_total = (
        pd.to_numeric(ie.loc[ie["firm_id"].notna(), "fine_eur_numeric"], errors="coerce")
        .fillna(0.0).sum()
    )
    fines = dv.load_bigtech_fines()
    assert float(fines["dv2_fine_amount"].sum()) == pytest.approx(float(raw_total))
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest tests/test_bigtech_dv.py -v`
Expected: 4 new tests FAIL (`AttributeError: module 'bigtech_dv' has no attribute 'DECISION_SPLITS'` / count 3 != 4); 2 pre-existing tests PASS.

- [ ] **Step 3: Implement** — in `scripts/bigtech_dv.py`, insert after the `BIGTECH_FIRM_IDS` block:

```python
# ---------------------------------------------------------------------------
# Tracker rows that conflate multiple DPC decisions, split per primary sources.
#
# ETid-1543: the tracker's EUR 390M row (announced 2023-01-04) is the COMBINED
# total of two DPC decisions adopted 2022-12-31 and announced together:
#   IN-18-5-5 Facebook  EUR 210M (EDPB Binding Decision 3/2022)
#   IN-18-5-7 Instagram EUR 180M (EDPB Binding Decision 4/2022)
# Sources (verified during entry-45 DV3 curation, 2026-07-03):
#   https://www.dataprotection.ie/en/news-media/data-protection-commission-announces-conclusion-two-inquiries-meta-ireland
#   (names both inquiries and both fine amounts). Same granularity as
#   data/ie/noyb_edpb/edpb_art65_corpus.csv (separate BD 3/2022 + 4/2022 rows).
# Spec: docs/superpowers/specs/2026-07-03-tidyup-dv2split-lobbying-apple-design.md §1
# ---------------------------------------------------------------------------
DECISION_SPLITS: dict[str, list[dict]] = {
    "ETid-1543": [
        {"inquiry": "IN-18-5-5 (Facebook)",  "fine_eur": 210_000_000},
        {"inquiry": "IN-18-5-7 (Instagram)", "fine_eur": 180_000_000},
    ],
}


def apply_decision_splits(ie: pd.DataFrame) -> pd.DataFrame:
    """Replace each DECISION_SPLITS tracker row with its per-decision rows.

    Requires columns 'etid' and 'fine_amt'. All other columns are copied
    verbatim onto every replacement row (each contributes 1 to dv1_enf_count).
    Fail-loud: a split key must match exactly one row, and the split amounts
    must sum to that row's fine_amt (guards against tracker re-pull drift).
    """
    out = ie
    for etid, splits in DECISION_SPLITS.items():
        mask = out["etid"].astype(str).str.strip() == etid
        n = int(mask.sum())
        assert n == 1, (
            f"DECISION_SPLITS['{etid}'] matched {n} rows (expected exactly 1) — "
            "tracker snapshot changed; re-verify the split."
        )
        row = out[mask].iloc[0]
        total = float(sum(s["fine_eur"] for s in splits))
        assert float(row["fine_amt"]) == total, (
            f"{etid}: tracker fine {row['fine_amt']} != split sum {total} — "
            "re-verify amounts against primary sources."
        )
        reps = []
        for s in splits:
            r = row.copy()
            r["fine_amt"] = float(s["fine_eur"])
            reps.append(r)
        out = pd.concat([out[~mask], pd.DataFrame(reps)], ignore_index=True)
    return out
```

Then in `load_bigtech_fines()`, insert one line directly after `ie["fine_amt"] = ...fillna(0.0)` and before the `# Aggregate per (firm_id, year)` block:

```python
    # Split conflated tracker rows into their underlying DPC decisions
    ie = apply_decision_splits(ie)
```

Also update the docstring of `load_bigtech_fines()`: change the `dv1_enf_count` line to `dv1_enf_count     int   (number of DPC decisions for this firm-year, after DECISION_SPLITS)`.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest tests/test_bigtech_dv.py -v`
Expected: all 6 PASS.

- [ ] **Step 5: Run the full suite** (downstream tests must not break — no test pins meta-2023 dv1==3)

Run: `python -m pytest tests/ -q`
Expected: all green (56 + 4 = 60). Note: `tests/test_assemble_bigtech_panel.py` re-builds the panel in memory and has no meta-2023 count pin; `tests/test_collect_dv3_durations.py` corpus pins are untouched until Task 2.

- [ ] **Step 6: Commit**

```bash
git add scripts/bigtech_dv.py tests/test_bigtech_dv.py
git commit -m "thesis: DV1/DV2 — split ETid-1543 into IN-18-5-5 (€210M) + IN-18-5-7 (€180M)

Committed DECISION_SPLITS constant + apply_decision_splits() in
bigtech_dv.py; meta-2023 dv1 3→4, dv2 unchanged. Spec §1.

Co-Authored-By: Claude Fable 5 <noreply@anthropic.com>"
```

---

### Task 2: DV3 corpus — add the IN-18-5-7 (Instagram) row

**Files:**
- Modify: `data/ie/dpc_decisions/dv3_inquiry_durations.csv` (append 1 row; rewrite the existing ETid-1543 row's `note`)
- Modify: `data/ie/dpc_decisions/README.md` (row count + split provenance)
- Test: `tests/test_collect_dv3_durations.py` (update pinned counts)

**Interfaces:**
- Consumes: corpus schema (`REQUIRED_COLUMNS` in `scripts/collect_dv3_durations.py`): `etid,firm_id,year,controller,decision_date,decision_date_src,commencement_date,commencement_precision,commencement_src,commencement_quote,incident_date,incident_precision,incident_src,incident_quote,note`.
- Produces: corpus with 20 decision rows; meta-2023 `dv3_n_decisions == 4` (matches Task 1's dv1). Task 7 relies on `crosscheck_tracker()` passing.

- [ ] **Step 1: Verify the Instagram decision's dates against primary sources (live).** This step is RESEARCH, not transcription — do it before touching the CSV:
  1. Fetch `https://www.dataprotection.ie/en/news-media/data-protection-commission-announces-conclusion-two-inquiries-meta-ireland` (already-verified corpus URL). Extract verbatim: the Instagram (IN-18-5-7) fine amount (€180M expected), the adopted date for the Instagram decision (31 Dec 2022 expected), and any commencement statement.
  2. Locate the EDPB Binding Decision 4/2022 page and/or the final IN-18-5-7 decision document by navigating/searching `edpb.europa.eu` (e.g. the EDPB news item "EDPB adopts... Art. 65 decisions... Meta"; the BD 4/2022 register page links the final national decision). **Do NOT construct the PDF URL by pattern-matching the Facebook one** (`facebook-18-5-5_final_decision_redacted_en.pdf`) — find the real link on the page and record the URL you actually fetched.
  3. From the final decision (or the DPC announcement if the decision is unfetchable), extract a verbatim sentence disclosing the inquiry commencement date. The Facebook twin (IN-18-5-5) commenced 2018-08-20 per its decision text; the Instagram inquiry's own date must be independently sourced. If **no primary source** discloses it, leave `commencement_date` blank (NOT FOUND pattern, like ETid-1094).
  4. Likewise extract the complaint/incident overlay anchor if disclosed (the IN-18-5-7 complaint was lodged 2018-05-25 per the noyb complaint campaign **only if a fetched primary source says so** — otherwise leave incident fields blank).

- [ ] **Step 2: Update the pinned tests** — in `tests/test_collect_dv3_durations.py`:

Change line 162:
```python
    assert len(df) == 20  # 15 Big Tech + 5 control decisions
```

In `test_corpus_coverage_and_edge_cases`, append (choose the branch matching Step 1's outcome):
```python
    # meta-2023: 4 decisions post-ETid-1543-split (IN-18-5-5, IN-18-5-7,
    # ETid-1578, ETid-1844)
    assert fy.loc[("meta", 2023), "dv3_n_decisions"] == 4
    # If the Instagram commencement WAS verified: timed == 4
    assert fy.loc[("meta", 2023), "dv3_n_decisions_timed"] == 4
    # If NOT FOUND instead use:  == 3
```

- [ ] **Step 3: Run tests to verify they fail**

Run: `python -m pytest tests/test_collect_dv3_durations.py -v`
Expected: `test_corpus_schema_and_rowcount` FAILS (19 != 20); coverage test FAILS (n_decisions 3 != 4).

- [ ] **Step 4: Append the corpus row + rewrite the ETid-1543 note.**

New row (fill `<...>` ONLY with Step-1-verified values — commencement/incident cells stay empty if not disclosed):
```csv
ETid-1543,meta,2023,Meta Platforms Ireland Limited,<verified adopted date>,<URL actually fetched>,<verified commencement or blank>,day,<URL>,<verbatim quote>,<verified incident or blank>,day,<URL>,<verbatim quote>,"Instagram behavioural-advertising legal basis; IN-18-5-7 / EDPB BD 4/2022. SPLIT ROW: tracker ETid-1543 (EUR 390M) = Facebook IN-18-5-5 EUR 210M + this decision EUR 180M, split via DECISION_SPLITS in bigtech_dv.py (spec 2026-07-03). Adopted 31 Dec 2022 (announced 4 Jan 2023)."
```

Rewrite the existing ETid-1543 row's `note` field (replace the "DV2 FLAG: ..." sentence) with:
```text
Facebook behavioural-advertising legal basis; IN-18-5-5 / EDPB BD 3/2022; complaint-based (noyb/Schrems). Adopted 31 Dec 2022 (announced 4 Jan 2023). SPLIT APPLIED (2026-07-03): tracker EUR 390M = this decision EUR 210M + Instagram IN-18-5-7 EUR 180M (separate corpus row), via DECISION_SPLITS in bigtech_dv.py; DV3 duration here is for the Facebook inquiry.
```

Update `data/ie/dpc_decisions/README.md`: change every "19 decisions" to "20 decisions"; add one provenance line: `2026-07-03: ETid-1543 split into IN-18-5-5 + IN-18-5-7 rows (DECISION_SPLITS, spec 2026-07-03-tidyup); meta-2023 dv3_n_decisions = panel dv1 = 4.`

- [ ] **Step 5: Run the DV3 pipeline + tests**

Run: `python scripts/collect_dv3_durations.py && python -m pytest tests/test_collect_dv3_durations.py tests/test_bigtech_dv.py -v`
Expected: script prints `DV3 corpus: 20 decisions across 13 firm-years`, crosscheck passes (both ETid-1543 rows within ±21d of the tracker's 2023-01-04 date); all tests PASS.

- [ ] **Step 6: Commit**

```bash
git add data/ie/dpc_decisions/dv3_inquiry_durations.csv data/ie/dpc_decisions/README.md tests/test_collect_dv3_durations.py
git commit -m "thesis: DV3 corpus — IN-18-5-7 Instagram row (ETid-1543 split); 19→20 decisions

Dates verified against DPC announcement + EDPB BD 4/2022 primary sources;
meta-2023 dv3_n_decisions now matches post-split dv1 = 4.

Co-Authored-By: Claude Fable 5 <noreply@anthropic.com>"
```

---

### Task 3: Lobbying collector — control maps, two-CSV output, 17-firm re-pull

**Files:**
- Modify: `scripts/collect_lobbying_ie.py`
- Test: `tests/test_collect_lobbying_ie.py` (append)
- Data (written by the pull): `data/ie/lobbying_ie/lobbying_bigtech.csv`, `data/ie/lobbying_ie/lobbying_controls.csv` (new), `data/ie/lobbying_ie/returns_raw/*.json`, `data/ie/lobbying_ie/pull_manifest.json`

**Interfaces:**
- Consumes: existing pure functions `firm_year_ivs`, `slim_return`, `confirm_non_filer`, `fetch_firm_returns` (unchanged); `FIRM_ORG_NAMES` / `NON_FILER_QUERIES` (unchanged).
- Produces: `CONTROL_FIRM_ORG_NAMES: dict[str, list[str]]`, `CONTROL_NON_FILER_QUERIES: dict[str, list[str]]`, `OUT_CTRL_CSV: Path`, `write_rows_csv(rows: list[dict], path: Path) -> None`, `pull_group(firm_names: dict, non_filer_queries: dict, session, manifest: dict) -> list[dict]`. Task 4 reads `lobbying_controls.csv` (schema `firm_id,year,iv4_lobby_activity,iv5_lobby_reach`, 32 rows).

- [ ] **Step 1: Resolve the control firms' registered names LIVE** (fail-loud groundwork; do not trust the HANDOFF strings):

```bash
python - <<'EOF'
import requests
H = {"Accept": "application/json", "User-Agent": "asds-thesis-research/1.0"}
for q in ["Bank of Ireland", "VIEC", "Virtue Integrated", "Vodafone",
          "Centric", "Primacare"]:
    r = requests.get("https://api.lobbying.ie/api/LobbyistSearch/Get",
                     params={"name": q}, headers=H, timeout=60).json()
    print(f"{q!r:25s} -> {[(h['Id'], h['Name']) for h in (r or {}).get('Results', [])]}")
EOF
```

Record the exact `Name` strings for BOI / VIEC / Vodafone Ireland registrants (expected per HANDOFF: "Bank of Ireland Group plc", "VIEC Ltd"-like, "Vodafone Ireland"-like — commit whatever the API actually returns). Confirm Centric/Primacare return no registrant. **Contingency:** if a HANDOFF-named firm is actually a non-registrant, put it in `CONTROL_NON_FILER_QUERIES` instead and note it for the PROCESS_LOG entry.

- [ ] **Step 2: Write the failing tests** — append to `tests/test_collect_lobbying_ie.py`:

```python
# --- control-firm extension (spec 2026-07-03 §2) ----------------------------

def test_control_map_contract():
    assert set(lob.CONTROL_FIRM_ORG_NAMES) == {"boi", "viec", "vodafone_ie", "centric"}
    # non-registrants have an empty org list AND a non-filer query list
    for fid, orgs in lob.CONTROL_FIRM_ORG_NAMES.items():
        if not orgs:
            assert fid in lob.CONTROL_NON_FILER_QUERIES and lob.CONTROL_NON_FILER_QUERIES[fid]
    # no firm_id collision with the Big Tech map
    assert set(lob.CONTROL_FIRM_ORG_NAMES).isdisjoint(set(lob.FIRM_ORG_NAMES))


def test_write_rows_csv(tmp_path):
    rows = [{"firm_id": "boi", "year": 2020, "iv4_lobby_activity": 2,
             "iv5_lobby_reach": 1}]
    out = tmp_path / "x.csv"
    lob.write_rows_csv(rows, out)
    text = out.read_text().splitlines()
    assert text[0] == "firm_id,year,iv4_lobby_activity,iv5_lobby_reach"
    assert text[1] == "boi,2020,2,1"
```

- [ ] **Step 3: Run tests to verify they fail**

Run: `python -m pytest tests/test_collect_lobbying_ie.py -v`
Expected: 2 new tests FAIL (`AttributeError: ... CONTROL_FIRM_ORG_NAMES`); 8 pre-existing PASS.

- [ ] **Step 4: Implement collector changes.** In `scripts/collect_lobbying_ie.py`:

(a) After `MANIFEST = ...` add:
```python
OUT_CTRL_CSV = LOBBY_DIR / "lobbying_controls.csv"
```

(b) After `NON_FILER_QUERIES` add (with the Step-1 verified strings in place of the examples):
```python
# ---------------------------------------------------------------------------
# Control-cohort firms (spec 2026-07-03 §2). Same reproducibility contract as
# FIRM_ORG_NAMES. Names RESOLVED LIVE via LobbyistSearch/Get on 2026-07-03;
# empty list = confirmed non-registrant (observed zero via confirm_non_filer).
# ---------------------------------------------------------------------------
CONTROL_FIRM_ORG_NAMES: dict[str, list[str]] = {
    "boi":         ["<exact registered name from Step 1>"],
    "viec":        ["<exact registered name from Step 1>"],
    "vodafone_ie": ["<exact registered name from Step 1>"],
    "centric":     [],
}
CONTROL_NON_FILER_QUERIES: dict[str, list[str]] = {
    "centric": ["Centric Health", "Primacare", "Centric"],
}
```

(c) Replace `main()`'s body with a two-group loop by extracting the per-firm logic (identical behaviour for the Big Tech group):
```python
def write_rows_csv(rows: list[dict], path: Path) -> None:
    import csv
    with path.open("w", newline="") as f:
        w = csv.DictWriter(
            f, fieldnames=["firm_id", "year", "iv4_lobby_activity", "iv5_lobby_reach"]
        )
        w.writeheader()
        w.writerows(rows)


def pull_group(firm_names: dict, non_filer_queries: dict, session,
               manifest: dict) -> list[dict]:
    """Pull one firm→org-names group; returns firm-year IV rows, updates manifest."""
    all_rows: list[dict] = []
    for firm_id in firm_names:
        orgs = firm_names[firm_id]
        if orgs:
            returns = _fetch_group_firm(firm_id, orgs, session)
            (RAW_DIR / f"{firm_id}.json").write_text(
                json.dumps(sorted(returns, key=lambda r: (r["year"] or 0, r["return_id"])),
                           indent=1)
            )
            rows = firm_year_ivs(returns, firm_id)
            n_in_window = sum(1 for r in returns if r["year"] in PANEL_YEARS)
            manifest["firms"][firm_id] = {
                "org_names": orgs, "returns_total": len(returns),
                "returns_in_2018_2025": n_in_window,
            }
            print(f"{firm_id:12s} {len(returns):3d} returns "
                  f"({n_in_window} in 2018–2025) via {orgs}")
        else:
            info = _confirm_non_filer_with(firm_id, non_filer_queries, session)
            rows = [
                {"firm_id": firm_id, "year": y,
                 "iv4_lobby_activity": 0, "iv5_lobby_reach": 0}
                for y in PANEL_YEARS
            ]
            manifest["firms"][firm_id] = {
                "org_names": [], "returns_total": 0, "returns_in_2018_2025": 0,
                **info,
            }
            print(f"{firm_id:12s} NON-FILER confirmed (observed 0)")
        all_rows.extend(rows)
    return all_rows


def _fetch_group_firm(firm_id: str, orgs: list[str], session) -> list[dict]:
    """fetch_firm_returns generalised to an explicit org-name list."""
    slim: dict = {}
    for org in orgs:
        for raw in fetch_org_returns(session, org):
            s = slim_return(raw)
            slim[s["return_id"]] = s
    return list(slim.values())


def _confirm_non_filer_with(firm_id: str, queries: dict, session) -> dict:
    findings = {}
    for q in queries.get(firm_id, [firm_id]):
        hits = lobbyist_search(session, q)
        findings[q] = [{"Id": h["Id"], "Name": h["Name"]} for h in hits]
        time.sleep(REQUEST_PAUSE_S)
    matched = {q: v for q, v in findings.items() if v}
    if matched:
        raise RuntimeError(
            f"Non-filer {firm_id} unexpectedly matched a registrant: {matched}. "
            "Update the org-name map and reclassify."
        )
    return {"confirmed_non_filer": True, "queries": findings}


def main() -> None:
    import requests
    from datetime import date

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    manifest: dict = {
        "api_host": API_HOST, "page_size": PAGE_SIZE, "panel_years": PANEL_YEARS,
        "pull_date": date.today().isoformat(), "firms": {},
    }
    bigtech_rows = pull_group(FIRM_ORG_NAMES, NON_FILER_QUERIES, session, manifest)
    control_rows = pull_group(CONTROL_FIRM_ORG_NAMES, CONTROL_NON_FILER_QUERIES,
                              session, manifest)
    write_rows_csv(bigtech_rows, OUT_CSV)
    write_rows_csv(control_rows, OUT_CTRL_CSV)
    MANIFEST.write_text(json.dumps(manifest, indent=1))
    print(f"\nWrote {OUT_CSV}  ({len(bigtech_rows)} firm-year rows)")
    print(f"Wrote {OUT_CTRL_CSV}  ({len(control_rows)} firm-year rows)")
    print(f"Wrote {MANIFEST}")
```

Keep `fetch_firm_returns` and `confirm_non_filer` as thin wrappers delegating to `_fetch_group_firm(firm_id, FIRM_ORG_NAMES.get(firm_id, []), session)` and `_confirm_non_filer_with(firm_id, NON_FILER_QUERIES, session)` so nothing else breaks. Update the module docstring: outputs now include `lobbying_controls.csv`; scope is 13 Big Tech + 4 control firms.

- [ ] **Step 5: Run the offline tests**

Run: `python -m pytest tests/test_collect_lobbying_ie.py -v`
Expected: all 10 PASS.

- [ ] **Step 6: Run the live pull** (network; ~1–2 min with politeness pauses)

Run: `python scripts/collect_lobbying_ie.py`
Expected: 17 firm lines; `Wrote .../lobbying_bigtech.csv (104 firm-year rows)`; `Wrote .../lobbying_controls.csv (32 firm-year rows)`. If a control non-filer assertion fires, stop and reclassify per Step 1's contingency.

- [ ] **Step 7: Drift diff (Big Tech supersession check)**

Run: `git diff --stat data/ie/lobbying_ie/lobbying_bigtech.csv && git diff data/ie/lobbying_ie/lobbying_bigtech.csv | head -50`
Record every changed iv4/iv5 value for the PROCESS_LOG entry (Task 8). No code action either way.

- [ ] **Step 8: Commit** (code + tests + refreshed data)

```bash
git add scripts/collect_lobbying_ie.py tests/test_collect_lobbying_ie.py \
  data/ie/lobbying_ie/lobbying_bigtech.csv data/ie/lobbying_ie/lobbying_controls.csv \
  data/ie/lobbying_ie/pull_manifest.json data/ie/lobbying_ie/returns_raw
git commit -m "thesis: lobbying.ie 17-firm re-pull — control firms added, two-CSV output

CONTROL_FIRM_ORG_NAMES resolved live via LobbyistSearch; new
lobbying_controls.csv (32 rows); Big Tech CSV refreshed (drift vs
entry-43 recorded for PROCESS_LOG).

Co-Authored-By: Claude Fable 5 <noreply@anthropic.com>"
```

---

### Task 4: Control assembler — populate iv4/iv5 from `lobbying_controls.csv`

**Files:**
- Modify: `scripts/assemble_ie_control_panel.py`
- Test: `tests/test_assemble_ie_control_panel.py`

**Interfaces:**
- Consumes: `data/ie/lobbying_ie/lobbying_controls.csv` from Task 3 (`firm_id,year,iv4_lobby_activity,iv5_lobby_reach`).
- Produces: `LOBBY_CTRL: Path` and `_load_lobbying_controls() -> pd.DataFrame` in the assembler; `control_cohort_panel.csv` rows carry populated iv4/iv5 (regenerated in Task 7).

- [ ] **Step 1: Update/add tests.** In `tests/test_assemble_ie_control_panel.py`, replace line 84 (`assert p["iv4_lobby_activity"].isna().all()`) with:

```python
    # iv4/iv5 populated from lobbying_controls.csv (spec 2026-07-03 §2)
    assert p["iv4_lobby_activity"].notna().all()
    assert p["iv5_lobby_reach"].notna().all()
    assert (p["iv4_lobby_activity"] >= 0).all()
    assert (p["iv5_lobby_reach"] >= 0).all()
```

Append a fallback test:

```python
def test_iv45_nan_fallback_when_file_absent(monkeypatch, tmp_path):
    monkeypatch.setattr(m, "LOBBY_CTRL", tmp_path / "absent.csv")
    p = m.build_panel()
    assert p["iv4_lobby_activity"].isna().all()
    assert p["iv5_lobby_reach"].isna().all()
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest tests/test_assemble_ie_control_panel.py -v`
Expected: `test_build_panel_shape_and_cells` FAILS (iv4 all NaN); fallback test FAILS (`AttributeError: ... LOBBY_CTRL`).

- [ ] **Step 3: Implement.** In `scripts/assemble_ie_control_panel.py`:

(a) Path constant after `GAPFILL_CSV = ...`:
```python
LOBBY_CTRL = DATA / "ie" / "lobbying_ie" / "lobbying_controls.csv"
```

(b) Loader after `_load_gapfill()`:
```python
def _load_lobbying_controls() -> pd.DataFrame:
    """IV4/IV5 for the 4 control firms from the 2026-07-03 lobbying.ie pull.

    Absent file -> empty frame -> iv4/iv5 stay NaN (UNOBSERVED, never 0) —
    same loader contract as the Big Tech assembler's load_lobby().
    """
    if not LOBBY_CTRL.exists():
        print(f"[DEFERRED] {LOBBY_CTRL.name} not found — iv4/iv5 will be NaN")
        return pd.DataFrame(
            columns=["firm_id", "year", "iv4_lobby_activity", "iv5_lobby_reach"])
    return pd.read_csv(LOBBY_CTRL)
```

(c) In `build_panel()`, replace the two lines
```python
    p["iv4_lobby_activity"] = np.nan          # pending: unified lobbying pass
    p["iv5_lobby_reach"] = np.nan             # pending: unified lobbying pass
```
with:
```python
    lobby = _load_lobbying_controls()
    if lobby.empty:
        p["iv4_lobby_activity"] = np.nan
        p["iv5_lobby_reach"] = np.nan
    else:
        p = p.merge(lobby, on=["firm_id", "year"], how="left")
```

(d) In `validate()`, after the `dv3/dv4` assertion add:
```python
    # iv4/iv5: observed (incl. observed zeros) when the collector output exists
    if LOBBY_CTRL.exists():
        assert p["iv4_lobby_activity"].notna().all(), "iv4 NaN despite collector output"
        assert p["iv5_lobby_reach"].notna().all(), "iv5 NaN despite collector output"
        assert (p["iv4_lobby_activity"] >= 0).all() and (p["iv5_lobby_reach"] >= 0).all()
```

(e) In `main()`'s closing print, replace `"IV4/IV5: pending (unified lobbying pass)."` with `"IV4/IV5: populated from lobbying_controls.csv (2026-07-03 pull)."`. Update the module docstring's Sources list to include `data/ie/lobbying_ie/lobbying_controls.csv  (IV4/IV5, 2026-07-03 pull)`.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest tests/test_assemble_ie_control_panel.py -v`
Expected: all PASS (8 tests).

- [ ] **Step 5: Commit**

```bash
git add scripts/assemble_ie_control_panel.py tests/test_assemble_ie_control_panel.py
git commit -m "thesis: control assembler — iv4/iv5 populated from lobbying_controls.csv

NaN-fallback loader mirrors the Big Tech pattern; validate() asserts
observed values when the collector output exists.

Co-Authored-By: Claude Fable 5 <noreply@anthropic.com>"
```

---

### Task 5: Apple C1-dedup robustness script

**Files:**
- Create: `scripts/robustness_apple_c1.py`
- Test: `tests/test_robustness_apple_c1.py` (new)

**Interfaces:**
- Consumes: `data/ie/orbis_bigtech_2026-07-02/bigtech_orbis_tidy.csv` (columns `parent,bvd_id,entity_name,nace_code,country_code,consolidation_code,year,turnover_th_eur,employees`); `data/ie/cso/cso_macro.csv` (`year,gnistar_eur_m,gdp_eur_m`); `data/ie/processed/bigtech_panel.csv` (cross-check only).
- Produces: `AOI_BVD = "IE076941"`, `apple_iv1_two_ways(tidy: pd.DataFrame) -> pd.DataFrame` (columns `year, iv1_primary, iv1_ex_aoi, n_entities_primary, n_entities_ex_aoi`), `add_iv2(df: pd.DataFrame, cso: pd.DataFrame) -> pd.DataFrame` (adds `iv2_primary, iv2_ex_aoi, iv2_gdp_primary, iv2_gdp_ex_aoi`); outputs `outputs/ie/apple_c1_dedup_robustness.csv` + `.md` (written in Task 7).

- [ ] **Step 1: Write the failing tests** — create `tests/test_robustness_apple_c1.py`:

```python
"""Tests for robustness_apple_c1.py — pure computation on fixture data."""
import pandas as pd
import pytest

import robustness_apple_c1 as rob


def _tidy():
    return pd.DataFrame([
        # AOI: C1 consolidated (the dedup target)
        {"parent": "apple", "bvd_id": "IE076941", "nace_code": "6499",
         "year": 2020, "turnover_th_eur": 100_000_000.0, "employees": 50_000.0},
        # standalone operating entity
        {"parent": "apple", "bvd_id": "IE349587", "nace_code": "7111",
         "year": 2020, "turnover_th_eur": 2_000.0, "employees": 21.0},
        # standalone with no turnover (must not break sums)
        {"parent": "apple", "bvd_id": "IE999999", "nace_code": "6201",
         "year": 2020, "turnover_th_eur": None, "employees": 10.0},
        # another firm's row (must be ignored by caller filtering; the function
        # itself asserts single-parent input)
    ])


def test_apple_iv1_two_ways():
    out = rob.apple_iv1_two_ways(_tidy()).set_index("year")
    assert out.loc[2020, "iv1_primary"] == pytest.approx(100_002_000.0)
    assert out.loc[2020, "iv1_ex_aoi"] == pytest.approx(2_000.0)
    assert out.loc[2020, "n_entities_primary"] == 2   # entities with turnover
    assert out.loc[2020, "n_entities_ex_aoi"] == 1


def test_apple_iv1_rejects_mixed_parents():
    bad = _tidy()
    bad.loc[len(bad)] = {"parent": "meta", "bvd_id": "IE462932",
                         "nace_code": "6311", "year": 2020,
                         "turnover_th_eur": 1.0, "employees": 1.0}
    with pytest.raises(AssertionError):
        rob.apple_iv1_two_ways(bad)


def test_add_iv2():
    df = pd.DataFrame({"year": [2020], "iv1_primary": [100_000_000.0],
                       "iv1_ex_aoi": [2_000.0],
                       "n_entities_primary": [2], "n_entities_ex_aoi": [1]})
    cso = pd.DataFrame({"year": [2020], "gnistar_eur_m": [200_000.0],
                        "gdp_eur_m": [400_000.0]})
    out = rob.add_iv2(df, cso).iloc[0]
    # th EUR -> EUR m = /1000; 100_000 EUR m / 200_000 EUR m = 0.5
    assert out["iv2_primary"] == pytest.approx(0.5)
    assert out["iv2_ex_aoi"] == pytest.approx(2.0 / 200_000.0)
    assert out["iv2_gdp_primary"] == pytest.approx(0.25)
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest tests/test_robustness_apple_c1.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'robustness_apple_c1'`.

- [ ] **Step 3: Implement** — create `scripts/robustness_apple_c1.py`:

```python
"""Apple C1-dedup robustness pass (Adaptation-3 follow-through; spec
2026-07-03-tidyup §3a).

Apple's primary IE entity IE076941 (Apple Operations International Ltd) files
C1 GLOBAL CONSOLIDATED accounts (~EUR 134-228bn across 2018-2025) that likely
absorb the other Apple IE subsidiaries' receipts, so the panel's sum-all
iv1_ie_receipts double-counts for Apple. The primary panel keeps sum-all
(documented caveat); this script quantifies the alternative:

  (i)  primary : sum-all across Apple IE entities  (reproduces the panel)
  (ii) ex-AOI  : exclude IE076941, sum the remaining standalone entities

and recomputes iv2 (vs GNI*) and iv2_gdp under both. READ-ONLY on all inputs;
the panel is NOT modified. Outputs an appendix-ready table:

  outputs/ie/apple_c1_dedup_robustness.csv
  outputs/ie/apple_c1_dedup_robustness.md
"""
from pathlib import Path

import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
ORBIS_TIDY = BASE / "data" / "ie" / "orbis_bigtech_2026-07-02" / "bigtech_orbis_tidy.csv"
CSO = BASE / "data" / "ie" / "cso" / "cso_macro.csv"
PANEL = BASE / "data" / "ie" / "processed" / "bigtech_panel.csv"
OUT_CSV = BASE / "outputs" / "ie" / "apple_c1_dedup_robustness.csv"
OUT_MD = BASE / "outputs" / "ie" / "apple_c1_dedup_robustness.md"

AOI_BVD = "IE076941"  # Apple Operations International Ltd (C1 consolidated)


def apple_iv1_two_ways(tidy: pd.DataFrame) -> pd.DataFrame:
    """Per-year IV1 under sum-all vs ex-AOI. Input must be single-parent rows."""
    parents = set(tidy["parent"].dropna().unique())
    assert parents == {"apple"}, f"expected only apple rows, got {parents}"
    recs = []
    for y, g in tidy.groupby("year"):
        ex = g[g["bvd_id"].astype(str).str.strip() != AOI_BVD]
        recs.append({
            "year": int(y),
            "iv1_primary": g["turnover_th_eur"].sum(min_count=1),
            "iv1_ex_aoi": ex["turnover_th_eur"].sum(min_count=1),
            "n_entities_primary": int(g["turnover_th_eur"].notna().sum()),
            "n_entities_ex_aoi": int(ex["turnover_th_eur"].notna().sum()),
        })
    return pd.DataFrame(recs).sort_values("year").reset_index(drop=True)


def add_iv2(df: pd.DataFrame, cso: pd.DataFrame) -> pd.DataFrame:
    """iv2 (vs GNI*) and iv2_gdp under both IV1 variants (th EUR / 1000 = EUR m)."""
    gni = dict(zip(cso["year"], cso["gnistar_eur_m"]))
    gdp = dict(zip(cso["year"], cso["gdp_eur_m"]))
    out = df.copy()
    for variant in ("primary", "ex_aoi"):
        col = f"iv1_{variant}"
        out[f"iv2_{variant}"] = out.apply(
            lambda r: (r[col] / 1000.0) / gni[r["year"]]
            if pd.notna(r[col]) and gni.get(r["year"]) else np.nan, axis=1)
        out[f"iv2_gdp_{variant}"] = out.apply(
            lambda r: (r[col] / 1000.0) / gdp[r["year"]]
            if pd.notna(r[col]) and gdp.get(r["year"]) else np.nan, axis=1)
    return out


def main() -> None:
    tidy = pd.read_csv(ORBIS_TIDY, dtype={"bvd_id": str, "nace_code": str})
    apple = tidy[tidy["parent"] == "apple"].copy()
    out = add_iv2(apple_iv1_two_ways(apple), pd.read_csv(CSO))

    # Fail-loud cross-check: 'primary' must reproduce the panel's apple iv1
    panel = pd.read_csv(PANEL)
    pan = panel[panel["firm_id"] == "apple"].set_index("year")["iv1_ie_receipts"]
    for r in out.itertuples():
        pv = pan.get(r.year, np.nan)
        assert (pd.isna(pv) and pd.isna(r.iv1_primary)) or np.isclose(pv, r.iv1_primary), (
            f"apple {r.year}: robustness primary {r.iv1_primary} != panel {pv}")

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT_CSV, index=False)

    peak_p = out["iv2_primary"].max()
    peak_x = out["iv2_ex_aoi"].max()
    lines = [
        "# Apple C1-dedup robustness (Adaptation 3)",
        "",
        "Primary panel keeps sum-all IV1 (incl. AOI `IE076941` C1 consolidated);",
        "this table quantifies the ex-AOI alternative (standalone entities only).",
        "Generated by `scripts/robustness_apple_c1.py` (read-only; panel unchanged).",
        "",
        out.to_markdown(index=False),
        "",
        f"iv2 (receipts/GNI*) peaks at **{peak_p:.2f}** under sum-all vs "
        f"**{peak_x:.4f}** ex-AOI — the Apple relative-footprint signal is "
        "driven almost entirely by the AOI consolidated filing. Robustness/",
        "appendix use only; see PROCESS_LOG (2026-07-03) and spec §3a.",
    ]
    OUT_MD.write_text("\n".join(lines))
    print(f"Wrote {OUT_CSV} and {OUT_MD}")
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest tests/test_robustness_apple_c1.py -v`
Expected: 3 PASS. (Do NOT run `main()` yet — the panel cross-check needs the Task-7 regenerated `bigtech_panel.csv`.)

- [ ] **Step 5: Commit**

```bash
git add scripts/robustness_apple_c1.py tests/test_robustness_apple_c1.py
git commit -m "thesis: Apple C1-dedup robustness script (sum-all vs ex-AOI IE076941)

Read-only pass per Adaptation 3; outputs generated at panel-regeneration
time (spec §3a).

Co-Authored-By: Claude Fable 5 <noreply@anthropic.com>"
```

---

### Task 6: Euro-split population (Adaptation-2 removal) in `assemble_bigtech_panel.py`

**Files:**
- Modify: `scripts/assemble_bigtech_panel.py` (docstring block; `build_panel()` imputation section; `main()` closing note)
- Test: `tests/test_assemble_bigtech_panel.py` (append)

**Interfaces:**
- Consumes: existing `load_imputation_benchmark()` (unchanged — returns the Vodafone-anchored EUR benchmark ≈ 1327.12 th EUR/employee).
- Produces: `iv1_local_imputed` / `iv1_routed_imputed` populated in `bigtech_panel.csv` (regenerated in Task 7). Formula: `local = iv3 × benchmark`; `routed = clip(iv1 − local, min 0)`.

- [ ] **Step 1: Write the failing test** — append to `tests/test_assemble_bigtech_panel.py`:

```python
def test_euro_split_populated_identity_floor_and_nan():
    """Adaptation-2 removal (spec 2026-07-03 §3b): euro split computed from the
    EUR benchmark; floored at 0; NaN where inputs are unobserved."""
    p = m.build_panel()
    bench = p["imputation_benchmark"].iloc[0]
    assert pd.notna(bench) and bench > 0

    both = p[p["iv3_ie_employment"].notna() & p["iv1_ie_receipts"].notna()]
    assert not both.empty
    for r in both.itertuples():
        exp_local = r.iv3_ie_employment * bench
        assert abs(r.iv1_local_imputed - exp_local) < 1e-6
        assert abs(r.iv1_routed_imputed - max(r.iv1_ie_receipts - exp_local, 0.0)) < 1e-6

    # the floor binds somewhere in the real panel (e.g. Amazon: wedge << benchmark)
    assert (both["iv1_routed_imputed"] == 0.0).any()

    # NaN propagation: no employment -> both imputed columns NaN
    no_emp = p[p["iv3_ie_employment"].isna()]
    assert no_emp["iv1_local_imputed"].isna().all()
    assert no_emp["iv1_routed_imputed"].isna().all()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/test_assemble_bigtech_panel.py::test_euro_split_populated_identity_floor_and_nan -v`
Expected: FAIL (iv1_local_imputed is NaN everywhere).

- [ ] **Step 3: Implement.** In `scripts/assemble_bigtech_panel.py`, replace the Adaptation-2 section of `build_panel()`:

```python
    # --- Imputation benchmark + euro split (Adaptation 2 removed 2026-07-03) ---
    # Control panel is EUR since entry 44, so the Vodafone-anchored EUR
    # benchmark is apples-to-apples with Big Tech EUR receipts. Robustness/
    # appendix columns ONLY (spec §6) — never in a headline specification.
    bench = load_imputation_benchmark()
    p["imputation_benchmark"] = bench
    if pd.notna(bench):
        p["iv1_local_imputed"] = p["iv3_ie_employment"] * bench
        p["iv1_routed_imputed"] = (
            p["iv1_ie_receipts"] - p["iv1_local_imputed"]
        ).clip(lower=0.0)
    else:
        p["iv1_local_imputed"] = np.nan
        p["iv1_routed_imputed"] = np.nan
```

Update the module docstring: replace the whole "ADAPTATION 2 ... DEFERRED" block with:

```text
--- Euro split (former Adaptation 2 — POPULATED 2026-07-03) ---
iv1_local_imputed = iv3_ie_employment x imputation_benchmark (Vodafone-anchored
EUR th/employee, control panel EUR since entry 44); iv1_routed_imputed =
max(iv1_ie_receipts - iv1_local_imputed, 0). NaN where iv3/iv1 unobserved.
Robustness/appendix only (spec §6).
```

Update `load_imputation_benchmark()`'s docstring: drop the "Per Adaptation 2 ... set to NaN pending" paragraph (benchmark role unchanged). In `build_panel()`'s docstring change the Adaptation-2 bullet to `- Euro split POPULATED (2026-07-03; robustness/appendix only)`. In `main()`, replace the closing `print("Note: iv1_local_imputed / iv1_routed_imputed = NaN (Adaptation 2)")` with:

```python
    n_split = int(p["iv1_local_imputed"].notna().sum())
    print(f"Note: euro split populated ({n_split}/104 firm-years; robustness/appendix only)")
```

Also delete the now-stale `[DEFERRED] iv1_local_imputed...` print block that preceded it.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest tests/test_assemble_bigtech_panel.py -v`
Expected: all 7 PASS.

- [ ] **Step 5: Commit**

```bash
git add scripts/assemble_bigtech_panel.py tests/test_assemble_bigtech_panel.py
git commit -m "thesis: euro split populated (Adaptation-2 removal) — iv1_local/routed_imputed

Vodafone-anchored EUR benchmark now apples-to-apples post-entry-44;
floored at 0, NaN where iv3/iv1 unobserved; robustness/appendix only.

Co-Authored-By: Claude Fable 5 <noreply@anthropic.com>"
```

---

### Task 7: Regenerate panels + robustness outputs, full suite, REPRODUCE.md

**Files:**
- Regenerate: `data/ie/processed/bigtech_panel.csv`, `data/ie/processed/control_cohort_panel.csv`, `data/ie/processed/combined_panel.csv`, `outputs/ie/apple_c1_dedup_robustness.csv`, `outputs/ie/apple_c1_dedup_robustness.md`
- Modify: `REPRODUCE.md` (§12.5 bullet at line ~609; §13.3; §13.4 bullet at line ~647; new §14.5)

**Interfaces:**
- Consumes: all Task 1–6 outputs.
- Produces: the analysis-ready artefacts for the three-spec analysis session.

- [ ] **Step 1: Regenerate in dependency order**

```bash
python scripts/assemble_bigtech_panel.py
python scripts/assemble_ie_control_panel.py
python scripts/build_combined_panel.py
python scripts/robustness_apple_c1.py
```
Expected: bigtech 104 × 34 (meta-2023 dv1=4; euro split populated); control 32 × 25 (iv4/iv5 populated); combined 136 × 37 (DV3 applied, crosscheck passes); robustness cross-check passes and writes both outputs.

- [ ] **Step 2: Spot-check the regenerated values**

```bash
python - <<'EOF'
import pandas as pd
c = pd.read_csv("data/ie/processed/combined_panel.csv")
m23 = c[(c.firm_id == "meta") & (c.year == 2023)].iloc[0]
assert m23["dv1_enf_count"] == 4 and m23["dv2_fine_amount"] == 1_595_500_000.0
assert m23["dv3_n_decisions"] == 4
ctrl = c[c["sample"] == "control"]
assert ctrl["iv4_lobby_activity"].notna().all()
print("combined:", c.shape, "| meta-2023 dv1/dv2/dv3_n OK | control iv4/iv5 OK")
EOF
```
Expected: `combined: (136, 37) | ... OK`.

- [ ] **Step 3: Full test suite**

Run: `python -m pytest tests/ -q`
Expected: all green (~69 tests, 0 failures).

- [ ] **Step 4: Update REPRODUCE.md** (four edits):
  1. §12.5 bullet (line ~609): replace the "controls pending" bullet with: `**IV4 / IV5 (lobbying.ie) — all 17 firms collected (2026-07-03 re-pull).** collect_lobbying_ie.py pulls 13 Big Tech + 4 control firms in one run and writes lobbying_bigtech.csv + lobbying_controls.csv; the control assembler joins iv4/iv5 with a NaN fallback when the file is absent.`
  2. §13.3: append: `2026-07-03 re-pull: scope extended to 17 firms (CONTROL_FIRM_ORG_NAMES resolved live); outputs split into lobbying_bigtech.csv (13 firms) and lobbying_controls.csv (4 firms); pull_manifest.json now carries pull_date.`
  3. §13.4 bullet (line ~647): replace "the imputed euro-split ... remains an optional robustness step (still NaN)" with "the imputed euro-split (`iv1_local_imputed` / `iv1_routed_imputed`) is populated as of 2026-07-03 (robustness/appendix only)". Keep the ctl1/ctl2/ctl3/iv6 clause.
  4. Add new subsection after §14.4:
     ```markdown
     ### 14.5 — Tidy-up triple (2026-07-03)

     - **DV1/DV2 split:** tracker ETid-1543 (EUR 390M) split into IN-18-5-5
       Facebook EUR 210M + IN-18-5-7 Instagram EUR 180M via `DECISION_SPLITS`
       in `scripts/bigtech_dv.py` (fail-loud sum/uniqueness guards); DV3 corpus
       gains the matching Instagram row (20 decisions). meta-2023 dv1 = 4.
     - **Apple C1-dedup robustness:** `python scripts/robustness_apple_c1.py`
       → `outputs/ie/apple_c1_dedup_robustness.{csv,md}` (sum-all vs ex-AOI
       `IE076941`; panel unchanged).
     - **Euro split populated** (former Adaptation 2): see §13.4.
     ```

- [ ] **Step 5: Commit**

```bash
git add data/ie/processed/bigtech_panel.csv data/ie/processed/control_cohort_panel.csv \
  data/ie/processed/combined_panel.csv outputs/ie/apple_c1_dedup_robustness.csv \
  outputs/ie/apple_c1_dedup_robustness.md REPRODUCE.md
git commit -m "thesis: regenerate panels post tidy-up triple + REPRODUCE.md updates

meta-2023 dv1=4 (split); control iv4/iv5 populated; euro split live;
Apple C1-dedup outputs written; full suite green.

Co-Authored-By: Claude Fable 5 <noreply@anthropic.com>"
```

---

### Task 8: Close-out documentation (controller-level; NOT a subagent task)

**Files:**
- Modify: `PROCESS_LOG.md` (new entries), `HANDOFF.md` (refresh), `CLAUDE.md` (session history), plus whatever the staleness sweep surfaces.

- [ ] **Step 1:** Run the `research-decision-log` skill → PROCESS_LOG entries for: (i) DV2 split (SUPERSEDES the entry-45 "DV2 FLAG" open question); (ii) 17-firm lobbying re-pull incl. the Big Tech drift table from Task 3 Step 7 and the live-resolved control names (supersession note if any iv4/iv5 changed vs entry 43); (iii) Apple C1-dedup results + euro-split population (SUPERSEDES entry 42's Adaptation-2 deferral). Mirror to MemPalace per skill.
- [ ] **Step 2:** Run the `research-check-staleness` skill for: "19 decisions", "11/13 firm-years", "IV4/IV5: pending", "Adaptation 2", "€390M"/"390M" mentions, HANDOFF header, CLAUDE.md session history.
- [ ] **Step 3:** Refresh `HANDOFF.md` (items 2/3/4 done; critical path = three-spec analysis + supervisor brief). Commit docs with explicit paths.

---

## Self-Review (completed at plan time)

- **Spec coverage:** §1 → Tasks 1–2; §2 → Tasks 3–4; §3a → Task 5; §3b → Task 6; §4 (run order, regeneration, docs) → Tasks 7–8. No gaps.
- **Placeholders:** the `<...>` markers in Task 2 Step 4 and Task 3 Step 4(b) are deliberate live-verification slots mandated by the spec's verification protocol (values MUST come from the fetch/API at execution time, not from this plan). Everything else is complete code.
- **Type consistency:** `apply_decision_splits(ie: pd.DataFrame)` consumes `etid`/`fine_amt` — matches `load_bigtech_fines()` internals; `write_rows_csv`/`pull_group` signatures consistent between Task 3 steps; `LOBBY_CTRL` name consistent between Task 4 code and tests; `apple_iv1_two_ways`/`add_iv2` consistent between Task 5 tests and implementation.
