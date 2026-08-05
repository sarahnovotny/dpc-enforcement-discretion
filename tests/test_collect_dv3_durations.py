"""Tests for collect_dv3_durations.py.

Two layers:
  (A) Logic tests on synthetic fixtures -- research-independent; pin the
      normalization / duration / rollup / cross-check behaviour.
  (B) Corpus-validation tests on the real curated file -- structural invariants
      (schema, every date cited, non-negative, tracker cross-check, row count).
"""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import collect_dv3_durations as dv3

CORPUS = Path(dv3.CORPUS)


# --------------------------------------------------------------------------- #
# (A) Logic tests on synthetic fixtures
# --------------------------------------------------------------------------- #
def _row(**kw):
    """Build a synthetic decision row carrying the *_dt columns the pure
    functions read (mimics what load_corpus produces)."""
    base = {
        "etid": "", "firm_id": "meta", "year": 2022, "controller": "X",
        "decision_dt": pd.NaT, "commencement_dt": pd.NaT, "incident_dt": pd.NaT,
    }
    base.update(kw)
    return base


def test_normalize_date_precision():
    assert dv3.normalize_date("2019-01-22", "day") == pd.Timestamp("2019-01-22")
    # month precision -> mid-month (15th)
    assert dv3.normalize_date("2021-09", "month") == pd.Timestamp("2021-09-15")
    # year precision -> mid-year (1 Jul)
    assert dv3.normalize_date("2018", "year") == pd.Timestamp("2018-07-01")
    # blank -> NaT
    assert pd.isna(dv3.normalize_date("", "day"))
    assert pd.isna(dv3.normalize_date(None, "day"))
    assert pd.isna(dv3.normalize_date(np.nan, "day"))


def test_decision_durations_days_and_overlay():
    df = pd.DataFrame([
        _row(etid="ETid-485", firm_id="xcorp", year=2020,
             decision_dt=pd.Timestamp("2020-12-09"),
             commencement_dt=pd.Timestamp("2019-01-22"),
             incident_dt=pd.Timestamp("2019-01-08")),
    ])
    out = dv3.decision_durations(df)
    assert out.loc[0, "dv3_inquiry_days"] == 687   # 2019-01-22 -> 2020-12-09
    assert out.loc[0, "dv3_complaint_days"] == 701  # 2019-01-08 -> 2020-12-09


def test_decision_durations_nan_when_anchor_missing():
    df = pd.DataFrame([_row(decision_dt=pd.Timestamp("2022-03-15"))])  # no start
    out = dv3.decision_durations(df)
    assert pd.isna(out.loc[0, "dv3_inquiry_days"])
    assert pd.isna(out.loc[0, "dv3_complaint_days"])


def test_negative_duration_raises():
    df = pd.DataFrame([
        _row(decision_dt=pd.Timestamp("2020-01-01"),
             commencement_dt=pd.Timestamp("2021-01-01")),  # start after end
    ])
    with pytest.raises(AssertionError):
        dv3.decision_durations(df)


def test_firm_year_rollup_mean_excludes_untimed():
    # meta-2022: three decisions; one has no commencement (intention-style) ->
    # excluded from the mean; dv3_n_decisions_timed counts only timed ones.
    df = pd.DataFrame([
        _row(firm_id="meta", year=2022, decision_dt=pd.Timestamp("2022-12-31"),
             commencement_dt=pd.Timestamp("2022-01-01")),   # 364 days
        _row(firm_id="meta", year=2022, decision_dt=pd.Timestamp("2022-12-31"),
             commencement_dt=pd.Timestamp("2022-07-01")),   # 183 days
        _row(firm_id="meta", year=2022, decision_dt=pd.Timestamp("2022-12-31"),
             commencement_dt=pd.NaT),                        # untimed -> excluded
    ])
    fy = dv3.firm_year_dv3(df)
    assert len(fy) == 1
    r = fy.iloc[0]
    assert r["dv3_n_decisions"] == 3
    assert r["dv3_n_decisions_timed"] == 2
    assert r["dv3_proc_days"] == pytest.approx((364 + 183) / 2)


def test_firm_year_all_untimed_is_nan():
    df = pd.DataFrame([_row(firm_id="meta", year=2021,
                            decision_dt=pd.Timestamp("2021-10-06"))])
    fy = dv3.firm_year_dv3(df)
    assert pd.isna(fy.iloc[0]["dv3_proc_days"])
    assert fy.iloc[0]["dv3_n_decisions_timed"] == 0


def test_crosscheck_tracker_tolerance(tmp_path):
    tracker = tmp_path / "t.csv"
    pd.DataFrame({"etid": ["ETid-1"], "date": ["2020-12-15"]}).to_csv(tracker, index=False)
    # within tolerance (adopted 6 days before announcement)
    ok = pd.DataFrame([_row(etid="ETid-1", decision_dt=pd.Timestamp("2020-12-09"))])
    deltas = dv3.crosscheck_tracker(ok, tracker_path=tracker, tol_days=14)
    assert deltas == [("ETid-1", 6)]
    # outside tolerance -> raises
    bad = pd.DataFrame([_row(etid="ETid-1", decision_dt=pd.Timestamp("2020-06-01"))])
    with pytest.raises(AssertionError):
        dv3.crosscheck_tracker(bad, tracker_path=tracker, tol_days=14)


def _write_corpus(path, rows):
    """Write a minimal full-schema corpus CSV for join tests."""
    df = pd.DataFrame(rows)
    for c in dv3.REQUIRED_COLUMNS:
        if c not in df.columns:
            df[c] = ""
    df[dv3.REQUIRED_COLUMNS].to_csv(path, index=False)


def test_apply_dv3_join(tmp_path):
    corpus = tmp_path / "c.csv"
    _write_corpus(corpus, [
        # meta-2022: two timed decisions (364 and 183 days)
        dict(etid="", firm_id="meta", year=2022, controller="A",
             decision_date="2022-12-31", decision_date_src="u",
             commencement_date="2022-01-01", commencement_precision="day",
             commencement_src="u", commencement_quote="q"),
        dict(etid="", firm_id="meta", year=2022, controller="B",
             decision_date="2022-12-31", decision_date_src="u",
             commencement_date="2022-07-01", commencement_precision="day",
             commencement_src="u", commencement_quote="q"),
    ])
    panel = pd.DataFrame({
        "firm_id": ["meta", "apple"], "year": [2022, 2020],
        "dv3_proc_days": [np.nan, np.nan],  # placeholder to be filled
        "iv1_ie_receipts": [1.0, 2.0],
    })
    out = dv3.apply_dv3(panel, corpus_path=corpus)
    assert len(out) == 2                       # row count unchanged
    meta = out[out.firm_id == "meta"].iloc[0]
    assert meta["dv3_proc_days"] == pytest.approx((364 + 183) / 2)
    assert meta["dv3_n_decisions_timed"] == 2
    apple = out[out.firm_id == "apple"].iloc[0]
    assert pd.isna(apple["dv3_proc_days"])     # no enforcement -> NaN
    assert apple["dv3_n_decisions"] == 0


# --------------------------------------------------------------------------- #
# (B) Corpus-validation tests on the real curated file
# --------------------------------------------------------------------------- #
requires_corpus = pytest.mark.skipif(
    not CORPUS.exists(), reason="curated DV3 corpus not yet populated"
)


@requires_corpus
def test_corpus_schema_and_rowcount():
    df = dv3.load_corpus()
    assert len(df) == 20  # 15 Big Tech + 5 control decisions
    for c in dv3.REQUIRED_COLUMNS:
        assert c in df.columns


@requires_corpus
def test_corpus_every_date_has_source():
    df = dv3.load_corpus()
    for r in df.itertuples():
        if not dv3._blank(r.commencement_date):
            assert not dv3._blank(r.commencement_src), f"{r.etid}: commencement no src"
            assert not dv3._blank(r.commencement_quote), f"{r.etid}: commencement no quote"
        if not dv3._blank(r.incident_date):
            assert not dv3._blank(r.incident_src), f"{r.etid}: incident no src"
        if not dv3._blank(r.decision_date):
            assert not dv3._blank(r.decision_date_src), f"{r.etid}: decision no src"


@requires_corpus
def test_corpus_durations_nonnegative_and_crosscheck():
    df = dv3.load_corpus()
    dv3.decision_durations(df)      # raises on negative
    dv3.crosscheck_tracker(df)      # raises if any decision_date off tracker by >14d


@requires_corpus
def test_corpus_firm_year_keys_valid():
    fy = dv3.firm_year_dv3(dv3.load_corpus())
    # every firm-year must be one of the 13 enforcement firm-years
    enforcement = {
        ("bytedance", 2023), ("bytedance", 2025), ("meta", 2021), ("meta", 2022),
        ("meta", 2023), ("meta", 2024), ("microsoft", 2024), ("xcorp", 2020),
        ("boi", 2022), ("boi", 2023), ("centric", 2023), ("viec", 2022),
        ("vodafone_ie", 2021),
    }
    got = {(r.firm_id, r.year) for r in fy.itertuples()}
    assert got == enforcement


@requires_corpus
def test_corpus_pinned_inquiry_durations():
    """Regression guard on independently hand-verified durations."""
    by_etid = dv3.decision_durations(dv3.load_corpus()).set_index("etid")
    # Twitter: commenced 2019-01-22 -> adopted 2020-12-09
    assert by_etid.loc["ETid-485", "dv3_inquiry_days"] == 687
    # TikTok children: commenced 2021-09-14 -> adopted 2023-09-01
    assert by_etid.loc["ETid-2032", "dv3_inquiry_days"] == 717
    # TikTok EEA->China transfers: commenced 2021-09-14 -> ADOPTED 2025-04-30
    # (review-major-fixes Task 2, Extension F: corrected from the tracker
    # ANNOUNCEMENT date 2025-05-02; the DPC decision page ("DPC Reference:
    # IN-21-9-2 | Decision Date: 30 April 2025") was live-verified 2026-07-06
    # by two independent agents; corpus convention is adopted date, entry 45).
    assert by_etid.loc["ETid-2584", "dv3_inquiry_days"] == 1324


@requires_corpus
def test_corpus_coverage_and_edge_cases():
    fy = dv3.firm_year_dv3(dv3.load_corpus()).set_index(["firm_id", "year"])
    # 11 of 13 firm-years timed; two are NaN by design
    assert (fy["dv3_proc_days"].notna().sum()) == 11
    assert pd.isna(fy.loc[("boi", 2022), "dv3_proc_days"])        # commencement NOT FOUND
    assert pd.isna(fy.loc[("vodafone_ie", 2021), "dv3_proc_days"])  # prosecution, not an inquiry
    # meta-2022: 3 decisions but only 2 timed (12-breach ETid-1094 has no commencement)
    assert fy.loc[("meta", 2022), "dv3_n_decisions"] == 3
    assert fy.loc[("meta", 2022), "dv3_n_decisions_timed"] == 2
    # meta-2021: 1 concluded decision (WhatsApp ETid-820). The ETid-875
    # intention-notice row was removed 2026-07-06 (entry 53): a draft-stage
    # event is not a concluded decision, and its inquiry IN-18-5-5 is counted
    # at final decision (the ETid-1543 Facebook split row, meta-2023).
    assert fy.loc[("meta", 2021), "dv3_n_decisions"] == 1
    assert fy.loc[("meta", 2021), "dv3_n_decisions_timed"] == 1
    # meta-2024: 3 decisions post-ETid-2484-split (ETid-2461 + IN-18-10-1 +
    # IN-18-11-1); neither 2484 decision has a disclosed commencement.
    assert fy.loc[("meta", 2024), "dv3_n_decisions"] == 3
    # meta-2023: 4 decisions post-ETid-1543-split (IN-18-5-5, IN-18-5-7,
    # ETid-1578, ETid-1844)
    assert fy.loc[("meta", 2023), "dv3_n_decisions"] == 4
    # Instagram (IN-18-5-7) commencement WAS verified (EDPB BD 4/2022, 20 Aug
    # 2018, same as its Facebook twin) -> all 4 meta-2023 decisions are timed.
    assert fy.loc[("meta", 2023), "dv3_n_decisions_timed"] == 4
