"""Census validator tests (Major 7). Fixture rows + the real committed corpus.

Schema note (2026-07-06 adjustment to the brief): the census carries one
column beyond the brief's original 10 -- `dv1_encoding` in {adverse,
no_violation}, operationalising the author's dual-encoding decision (primary
DV1 = fine + adverse-non-fine rows; dv1_all robustness = all 28 rows). Fine
rows are always 'adverse'.
"""
import pandas as pd
import pytest

import collect_dpc_census as cc


def _fixture_census():
    return pd.DataFrame([
        {"dpc_ref": "IN-18-5-5", "controller": "Meta Platforms Ireland Limited",
         "firm_id": "meta", "adopted_date": "2022-12-31", "outcome_type": "fine",
         "fine_eur": 210000000, "in_tracker": "ETid-1543", "cross_border_flag": 1,
         "source_url": "https://www.dataprotection.ie/x", "source_quote": "q",
         "dv1_encoding": "adverse"},
        {"dpc_ref": "IN-XX-1-1", "controller": "Example Ltd", "firm_id": "meta",
         "adopted_date": "2023-05-01", "outcome_type": "reprimand", "fine_eur": 0,
         "in_tracker": "", "cross_border_flag": 1,
         "source_url": "https://www.dataprotection.ie/y", "source_quote": "q2",
         "dv1_encoding": "adverse"},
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


def test_validate_rejects_unknown_dv1_encoding():
    df = _fixture_census()
    df.loc[0, "dv1_encoding"] = "exonerated"
    with pytest.raises(AssertionError, match="dv1_encoding"):
        cc.validate_census(df)


def test_validate_rejects_fine_row_not_encoded_adverse():
    df = _fixture_census()
    df.loc[0, "dv1_encoding"] = "no_violation"
    with pytest.raises(AssertionError, match="dv1_encoding"):
        cc.validate_census(df)


def test_validate_allows_duplicate_unknown_dpc_ref():
    """UNKNOWN is a sentinel for 'no DPC ref printed', not a real key -- the
    real census has 8 such rows and this must NOT trip the duplicate guard."""
    df = _fixture_census()
    df["dpc_ref"] = "UNKNOWN"
    cc.validate_census(df)  # must not raise


def test_validate_rejects_duplicate_real_dpc_ref():
    df = _fixture_census()
    df.loc[1, "dpc_ref"] = df.loc[0, "dpc_ref"]
    with pytest.raises(AssertionError, match="duplicate dpc_ref"):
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


def test_reconcile_allows_registered_decision_split_etid_shared_by_two_rows():
    """ETid-1543 covers two real decisions (Facebook + Instagram); DECISION_SPLITS
    (bigtech_dv.py) pre-registers this as the only permitted sharing."""
    df = pd.DataFrame([
        {"dpc_ref": "IN-18-5-5", "controller": "Meta Platforms Ireland Limited",
         "firm_id": "meta", "adopted_date": "2022-12-31", "outcome_type": "fine",
         "fine_eur": 210000000, "in_tracker": "ETid-1543", "cross_border_flag": 1,
         "source_url": "https://www.dataprotection.ie/a", "source_quote": "q",
         "dv1_encoding": "adverse"},
        {"dpc_ref": "IN-18-5-7", "controller": "Meta Platforms Ireland Limited",
         "firm_id": "meta", "adopted_date": "2022-12-31", "outcome_type": "fine",
         "fine_eur": 180000000, "in_tracker": "ETid-1543", "cross_border_flag": 1,
         "source_url": "https://www.dataprotection.ie/b", "source_quote": "q",
         "dv1_encoding": "adverse"},
    ])
    tracker = pd.DataFrame({"etid": ["ETid-1543"], "fine_eur_numeric": [390000000.0]})
    out = cc.reconcile_with_tracker(df, tracker)
    assert len(out) == 2


def test_reconcile_rejects_unregistered_etid_shared_by_two_rows():
    """Any OTHER ETid appearing on >1 fine row is a genuine double-count, not
    a pre-registered split -- must hard-stop."""
    df = pd.DataFrame([
        {"dpc_ref": "IN-A", "controller": "X", "firm_id": "meta",
         "adopted_date": "2022-12-31", "outcome_type": "fine", "fine_eur": 100,
         "in_tracker": "ETid-9999", "cross_border_flag": 1,
         "source_url": "https://www.dataprotection.ie/a", "source_quote": "q",
         "dv1_encoding": "adverse"},
        {"dpc_ref": "IN-B", "controller": "X", "firm_id": "meta",
         "adopted_date": "2022-12-31", "outcome_type": "fine", "fine_eur": 200,
         "in_tracker": "ETid-9999", "cross_border_flag": 1,
         "source_url": "https://www.dataprotection.ie/b", "source_quote": "q",
         "dv1_encoding": "adverse"},
    ])
    tracker = pd.DataFrame({"etid": ["ETid-9999"], "fine_eur_numeric": [300.0]})
    with pytest.raises(AssertionError, match="ETid-9999"):
        cc.reconcile_with_tracker(df, tracker)


def test_real_census_loads_and_validates():
    df = cc.load_census()
    cc.validate_census(df)
    assert set(df["firm_id"]) <= cc.KNOWN_FIRM_IDS
    # Every tracker Big-Tech decision must appear in the census (census >= tracker)
    assert (df["outcome_type"] == "fine").sum() >= 15


def test_real_census_row_and_outcome_counts_pinned():
    """Pin: exactly 28 rows, 19 fine, 4 adverse non-fine, 5 no_violation
    (2026-07-06 verified census, amended 2026-07-28 entry 60 -- the
    register-recovered Meta 2023:701 no-violation row; see CENSUS_README.md)."""
    df = cc.load_census()
    assert len(df) == 28
    assert (df["outcome_type"] == "fine").sum() == 19
    nonfine = df[df["outcome_type"] != "fine"]
    assert len(nonfine) == 9
    assert (nonfine["dv1_encoding"] == "no_violation").sum() == 5
    assert (nonfine["dv1_encoding"] == "adverse").sum() == 4
    assert (df["dv1_encoding"] == "adverse").sum() == 23
    assert (df["dv1_encoding"] == "no_violation").sum() == 5


def test_real_census_reconciles_with_tracker():
    tracker = pd.read_csv(cc.TRACKER)
    out = cc.reconcile_with_tracker(cc.load_census(), tracker)
    assert len(out) == 28
