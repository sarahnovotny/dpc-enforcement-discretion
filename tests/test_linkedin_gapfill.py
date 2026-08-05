# tests/test_linkedin_gapfill.py
"""TDD tests for the LinkedIn 477441 CRO gap-fill (peer review Moderate 24).

RED phase: written before scripts/assemble_bigtech_panel.py's
load_linkedin_gapfill() and the build_panel() merge exist.
GREEN phase: all tests pass once implemented.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import assemble_bigtech_panel as m

CORPUS = Path("data/ie/cro/linkedin_477441/linkedin_477441_financials.csv")


# --- Corpus schema + citation completeness ---------------------------------


def test_corpus_file_exists_and_has_required_columns():
    assert CORPUS.exists(), f"{CORPUS} missing"
    df = pd.read_csv(CORPUS, comment="#")
    required = {
        "panel_year", "period_start", "period_end", "period_months",
        "turnover", "turnover_ccy", "avg_employees", "source_file",
        "source_page_turnover", "source_page_employees",
        "source_quote_turnover", "source_quote_employees",
    }
    assert required <= set(df.columns), f"missing columns: {required - set(df.columns)}"


def test_corpus_covers_expected_panel_years_and_skips_2023():
    df = pd.read_csv(CORPUS, comment="#")
    in_window = df[df["in_window"] == 1]
    assert set(in_window["panel_year"]) == {2018, 2019, 2020, 2021, 2022, 2024, 2025}, (
        "in-window panel years should be exactly 2018-2022, 2024, 2025 -- "
        "no LinkedIn financial year closes in calendar 2023 (FYE change to 30 Jun)"
    )
    assert 2023 not in set(df["panel_year"]), (
        "no row should exist for panel_year 2023 (structural absence, not a data gap)"
    )


def test_corpus_has_fy2017_context_row_flagged_out_of_window():
    df = pd.read_csv(CORPUS, comment="#")
    ctx = df[df["panel_year"] == 2017]
    assert len(ctx) == 1, "expected exactly one FY2017 context row"
    assert ctx.iloc[0]["in_window"] == 0, "FY2017 row must be flagged out-of-window"


def test_corpus_2024_row_carries_18_month_flag_and_no_prorating():
    df = pd.read_csv(CORPUS, comment="#")
    row = df[df["panel_year"] == 2024].iloc[0]
    assert row["period_months"] == 18
    assert row["period_start"] == "2023-01-01"
    assert row["period_end"] == "2024-06-30"
    # not pro-rated: the raw 18-month turnover, not divided by 1.5
    assert row["turnover"] == 8_936_461_616


def test_corpus_every_row_carries_page_number_and_nonempty_quote():
    df = pd.read_csv(CORPUS, comment="#")
    for col in ("source_page_turnover", "source_page_employees"):
        assert df[col].notna().all(), f"{col} has a blank cell"
        assert (df[col] > 0).all()
    for col in ("source_quote_turnover", "source_quote_employees"):
        assert df[col].notna().all(), f"{col} has a blank cell"
        assert (df[col].str.len() > 20).all(), f"{col} has an implausibly short quote"


def test_corpus_all_in_window_rows_are_usd():
    df = pd.read_csv(CORPUS, comment="#")
    in_window = df[df["in_window"] == 1]
    assert (in_window["turnover_ccy"] == "USD").all()


def test_corpus_no_estimated_values_every_row_has_source_file():
    df = pd.read_csv(CORPUS, comment="#")
    assert df["source_file"].notna().all()
    assert df["source_file"].str.endswith(".pdf").all()


# --- load_linkedin_gapfill() -------------------------------------------------


def test_load_linkedin_gapfill_returns_microsoft_only_in_window_rows():
    out = m.load_linkedin_gapfill()
    assert set(out["firm_id"]) == {"microsoft"}
    assert set(out["year"]) == {2018, 2019, 2020, 2021, 2022, 2024, 2025}
    assert 2023 not in set(out["year"])


def test_load_linkedin_gapfill_converts_usd_to_th_eur():
    out = m.load_linkedin_gapfill()
    row2018 = out[out["year"] == 2018].iloc[0]
    # 2018 ECB year-end rate: 0.87336 EUR/USD (data/ie/manual/ecb_fx_yearend.csv)
    expected_th_eur = 2_167_730_868 * 0.87336 / 1000.0
    assert abs(row2018["linkedin_turnover_th_eur"] - expected_th_eur) < 1.0
    assert row2018["linkedin_employees"] == 1296


def test_load_linkedin_gapfill_plausibility_guard_rejects_implausibly_low_turnover(tmp_path):
    bad = tmp_path / "bad_linkedin.csv"
    bad.write_text(
        "panel_year,period_start,period_end,period_months,turnover,turnover_ccy,"
        "avg_employees,source_file,source_page_turnover,source_page_employees,"
        "source_quote_turnover,source_quote_employees,in_window,note\n"
        "2018,2018-01-01,2018-12-31,12,2167730,USD,1296,x.pdf,1,1,"
        '"q","q",1,""\n'
    )
    with pytest.raises(AssertionError):
        m.load_linkedin_gapfill(path=bad)


# --- Panel merge --------------------------------------------------------------


def test_microsoft_iv1_iv3_increase_for_merged_years():
    """Merged years' iv_source must carry the gap-fill marker."""
    p = m.build_panel()
    ms = p[p["firm_id"] == "microsoft"].set_index("year")
    linkedin = m.load_linkedin_gapfill().set_index("year")
    for y in (2018, 2019, 2020, 2021, 2022, 2024, 2025):
        assert "cro_gapfill_477441" in ms.loc[y, "iv_source"], (
            f"microsoft {y} iv_source should carry the gap-fill marker"
        )


def test_microsoft_2024_iv3_exceeds_pre_merge_census_employees():
    """Pre-merge Orbis census employees for microsoft/2024 was 4159 (entry-42
    plan baseline); post-merge iv3 must exceed it once LinkedIn's 2,135
    average employees (18-month period) are added."""
    p = m.build_panel()
    row = p[(p["firm_id"] == "microsoft") & (p["year"] == 2024)].iloc[0]
    assert row["iv3_ie_employment"] > 4159, (
        f"microsoft 2024 iv3_ie_employment should exceed 4159, got {row['iv3_ie_employment']}"
    )


def test_microsoft_2023_untouched_no_linkedin_addition():
    """Calendar 2023: no LinkedIn financial year closes -- iv_source must NOT
    carry the gap-fill marker, and iv1/iv3 must equal the pure-Orbis values."""
    orbis_only = m.load_orbis_layers()
    orbis_2023 = orbis_only[(orbis_only["firm_id"] == "microsoft") & (orbis_only["year"] == 2023)].iloc[0]
    p = m.build_panel()
    row = p[(p["firm_id"] == "microsoft") & (p["year"] == 2023)].iloc[0]
    assert "cro_gapfill_477441" not in str(row["iv_source"])
    assert abs(row["iv1_ie_receipts"] - orbis_2023["iv1_ie_receipts"]) < 1e-6
    assert abs(row["iv3_ie_employment"] - orbis_2023["iv3_ie_employment"]) < 1e-6


def test_microsoft_layers_and_wedge_stay_consistent_after_merge():
    """holding + staffed == total, and wedge == total/employment, must still
    hold for microsoft rows after the LinkedIn merge (recomputed wedge)."""
    p = m.build_panel()
    ms = p[p["firm_id"] == "microsoft"]
    lay = ms[ms["iv1_holding_receipts"].notna() & ms["iv1_staffed_receipts"].notna()]
    assert not lay.empty
    for r in lay.itertuples():
        assert abs(
            (r.iv1_holding_receipts + r.iv1_staffed_receipts) - r.iv1_ie_receipts
        ) < 1.0
    wedge_rows = ms[
        ms["iv1_ie_receipts"].notna()
        & ms["iv3_ie_employment"].notna()
        & (ms["iv3_ie_employment"] > 0)
    ]
    assert not wedge_rows.empty
    for r in wedge_rows.itertuples():
        assert abs(r.wedge_rev_per_emp - (r.iv1_ie_receipts / r.iv3_ie_employment)) < 1e-6


def test_no_merge_onto_nan_base_controller_rule(monkeypatch):
    """If a firm-year's Orbis base is NaN, the LinkedIn value must not be
    merged onto it (never manufacture a value onto a missing base)."""
    real_orbis = m.load_orbis_layers

    def fake_orbis(*args, **kwargs):
        out = real_orbis(*args, **kwargs)
        out = out.copy()
        mask = (out["firm_id"] == "microsoft") & (out["year"] == 2019)
        out.loc[mask, "iv1_ie_receipts"] = np.nan
        out.loc[mask, "iv3_ie_employment"] = np.nan
        out.loc[mask, "iv1_staffed_receipts"] = np.nan
        out.loc[mask, "iv_source"] = None
        return out

    monkeypatch.setattr(m, "load_orbis_layers", fake_orbis)
    p = m.build_panel()
    row = p[(p["firm_id"] == "microsoft") & (p["year"] == 2019)].iloc[0]
    assert pd.isna(row["iv1_ie_receipts"]), (
        "LinkedIn value must not be manufactured onto a NaN Orbis base"
    )
