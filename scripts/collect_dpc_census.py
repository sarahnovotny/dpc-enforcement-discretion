"""DPC decisions census validator (peer review Major 7; spec 2026-07-06 §2a).

The census CSV is a curated cited corpus (enumerated from the public DPC
decisions database, the DPC's annual reports, and the EDPB Article 60/65
register). This module validates schema and citations, and reconciles it
against the Enforcement Tracker. A census FINE row absent from the tracker
breaks the DV2 invariant -> hard stop (human gate G2). Tracker-missing
NON-fine rows are legitimate: they enter DV1 with fine=0.

Schema note (2026-07-06 adjustment): the census carries `dv1_encoding` in
{adverse, no_violation} beyond the brief's original 10 columns, operationalising
the author's dual-encoding decision for DV1 -- primary DV1 = adverse rows
(fine + reprimand + order + ban); dv1_all robustness = every row including
no_violation. Fine rows are always 'adverse'.

G2 reconciliation note: a tracker ETid normally maps to exactly one census
fine row. ETid-1543 and ETid-2484 are pre-registered exceptions -- the
tracker recorded one combined fine for two DPC decisions announced together
(Facebook/Instagram; Art-33/Art-25 token-breach). These are the same splits
documented in `DECISION_SPLITS` (scripts/bigtech_dv.py); reconcile_with_tracker
imports that constant so the two modules cannot drift apart. Any OTHER ETid
shared by >1 fine row is a genuine double-count and hard-stops the validator.
"""
from pathlib import Path

import pandas as pd

from bigtech_dv import DECISION_SPLITS

BASE = Path(__file__).resolve().parent.parent
CENSUS = BASE / "data" / "ie" / "dpc_decisions" / "dpc_decisions_census.csv"
TRACKER = BASE / "data" / "eu" / "enforcement" / "enforcement_tracker.csv"

CENSUS_COLUMNS = ("dpc_ref", "controller", "firm_id", "adopted_date", "outcome_type",
                  "fine_eur", "in_tracker", "cross_border_flag", "source_url",
                  "source_quote", "dv1_encoding")
OUTCOME_TYPES = frozenset({"fine", "reprimand", "order", "ban", "no_violation", "other"})
DV1_ENCODINGS = frozenset({"adverse", "no_violation"})
KNOWN_FIRM_IDS = frozenset({
    "alphabet", "apple", "bytedance", "meta", "microsoft", "pdd", "pinterest",
    "roadget", "xcorp", "amazon", "booking", "snap", "alibaba",
    "boi", "centric", "viec", "vodafone_ie"})

# 'UNKNOWN' is a sentinel for "no DPC inquiry reference printed on the primary
# source" (9 of the 28 real rows), not a real key -- it must never trip the
# duplicate-dpc_ref guard.
UNKNOWN_REF = "UNKNOWN"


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
    bad_e = set(df["dv1_encoding"]) - DV1_ENCODINGS
    assert not bad_e, f"unknown dv1_encoding: {bad_e}"
    bad_fine = df[(df["outcome_type"] == "fine") & (df["dv1_encoding"] != "adverse")]
    assert bad_fine.empty, (
        f"fine rows must have dv1_encoding='adverse': {bad_fine['dpc_ref'].tolist()}")
    assert set(df["firm_id"]) <= KNOWN_FIRM_IDS, "unknown firm_id"
    pd.to_datetime(df["adopted_date"])  # raises on bad dates
    real_refs = df.loc[df["dpc_ref"] != UNKNOWN_REF, "dpc_ref"]
    dup = real_refs[real_refs.duplicated()]
    assert dup.empty, f"duplicate dpc_ref: {dup.tolist()}"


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

    # A tracker ETid normally maps to exactly one census fine row. The
    # DECISION_SPLITS ETids (bigtech_dv.py) are the only pre-registered
    # exception, each covering exactly 2 rows.
    counts = fined["in_tracker"].value_counts()
    shared = counts[counts > 1]
    for etid, n in shared.items():
        allowed = len(DECISION_SPLITS.get(etid, []))
        assert allowed and n == allowed, (
            f"census ETid '{etid}' appears on {n} fine rows but is not a "
            f"registered DECISION_SPLITS entry (or the count doesn't match) — "
            f"possible double-count; registered splits: {list(DECISION_SPLITS)}")
    return census


def main() -> None:
    df = load_census()
    validate_census(df)
    tracker = pd.read_csv(TRACKER)
    reconcile_with_tracker(df, tracker)
    print(f"Census: {len(df)} rows "
          f"({(df['outcome_type'] == 'fine').sum()} fine, "
          f"{(df['dv1_encoding'] == 'adverse').sum()} dv1_encoding=adverse, "
          f"{(df['dv1_encoding'] == 'no_violation').sum()} dv1_encoding=no_violation). "
          "G2 reconciliation: clear.")


if __name__ == "__main__":
    main()
