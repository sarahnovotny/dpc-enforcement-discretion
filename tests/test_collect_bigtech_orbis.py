"""Tests for collect_bigtech_orbis.py — TDD suite with real column headers."""
import math
import pandas as pd
import pytest
import collect_bigtech_orbis as oc


# ---------------------------------------------------------------------------
# Fixture — uses the EXACT column headers from the real "Results" sheet
# ---------------------------------------------------------------------------

def _fixture():
    """Minimal synthetic Orbis export matching the real sheet's column names."""
    return pd.DataFrame([
        {
            "BvD ID number": "IE462932",
            "Company name Latin alphabet": "META PLATFORMS IRELAND",
            "NACE Rev. 2, core code (4 digits)": "6311",
            "Country ISO code": "IE",
            "Consolidation code": "C2",
            "Operating revenue (Turnover) th EUR 2024": "85,294,942",
            "Operating revenue (Turnover) th EUR 2023": "n.a.",
            "Number of employees 2024": "1,738",
            "Number of employees 2023": "n.a.",
        },
        {
            "BvD ID number": "IE076941",
            "Company name Latin alphabet": "APPLE DISTRIBUTION INTERNATIONAL",
            "NACE Rev. 2, core code (4 digits)": "4652",
            "Country ISO code": "IE",
            "Consolidation code": "U1",
            "Operating revenue (Turnover) th EUR 2024": "199,500,135",
            "Operating revenue (Turnover) th EUR 2023": "-",
            "Number of employees 2024": "500",
            "Number of employees 2023": "",
        },
    ])


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

def test_header_resolver_present_year():
    df = _fixture()
    assert oc.find_turnover_col(df, 2024) == "Operating revenue (Turnover) th EUR 2024"
    assert oc.find_employees_col(df, 2024) == "Number of employees 2024"


def test_header_resolver_absent_year_returns_none():
    df = _fixture()
    assert oc.find_turnover_col(df, 2019) is None   # absent year -> None
    assert oc.find_employees_col(df, 2019) is None


def test_find_turnover_prefers_eur_over_usd():
    """The 2026-07-02 export carries dual EUR+USD turnover columns per year;
    the resolver must pick EUR regardless of column order."""
    df = pd.DataFrame([{
        "BvD ID number": "IE368047",
        "Operating revenue (Turnover) th USD 2024": "90,000,000",
        "Operating revenue (Turnover) th EUR 2024": "86,629,137",
    }])
    assert oc.find_turnover_col(df, 2024) == "Operating revenue (Turnover) th EUR 2024"


def test_build_parent_map_includes_supplementary():
    """Newly-recovered entities (not in the April pull) resolve via the
    committed supplementary parent map."""
    pmap = oc.build_parent_map()
    assert pmap["IE368047"] == "alphabet"   # Google Ireland Limited (recovered)
    assert pmap["IE660412"] == "alphabet"   # Google Cloud EMEA
    assert pmap["IE550858"] == "meta"       # Meta Platforms Technologies
    assert pmap["IE719090"] == "amazon"     # Amazon MCS


def test_melt_long_shape():
    parent_map = {"IE462932": "meta", "IE076941": "apple"}
    out = oc.melt_orbis_export(_fixture(), parent_map, years=[2023, 2024])
    # 2 entities × 2 years = 4 rows
    assert len(out) == 4
    assert set(out.columns) == {
        "parent", "bvd_id", "entity_name", "nace_code",
        "country_code", "consolidation_code", "year",
        "turnover_th_eur", "employees",
    }


def test_melt_numeric_values():
    parent_map = {"IE462932": "meta", "IE076941": "apple"}
    out = oc.melt_orbis_export(_fixture(), parent_map, years=[2023, 2024])

    r24_meta = out[(out.bvd_id == "IE462932") & (out.year == 2024)].iloc[0]
    assert r24_meta.turnover_th_eur == 85_294_942.0
    assert r24_meta.employees == 1_738.0
    assert r24_meta.parent == "meta"
    assert r24_meta.nace_code == "6311"
    assert r24_meta.consolidation_code == "C2"

    r24_apple = out[(out.bvd_id == "IE076941") & (out.year == 2024)].iloc[0]
    assert r24_apple.turnover_th_eur == 199_500_135.0
    assert r24_apple.parent == "apple"


def test_melt_na_values_become_nan():
    parent_map = {"IE462932": "meta", "IE076941": "apple"}
    out = oc.melt_orbis_export(_fixture(), parent_map, years=[2023, 2024])

    r23_meta = out[(out.bvd_id == "IE462932") & (out.year == 2023)].iloc[0]
    assert math.isnan(r23_meta.turnover_th_eur)
    assert math.isnan(r23_meta.employees)

    # "-" and "" also become NaN
    r23_apple = out[(out.bvd_id == "IE076941") & (out.year == 2023)].iloc[0]
    assert math.isnan(r23_apple.turnover_th_eur)
    assert math.isnan(r23_apple.employees)


def test_melt_nace_truncated_to_4_chars():
    """NACE code truncated to 4 chars (guards against longer strings)."""
    parent_map = {"IE462932": "meta"}
    df = _fixture().head(1).copy()
    df["NACE Rev. 2, core code (4 digits)"] = "63111"  # 5-char edge case
    out = oc.melt_orbis_export(df, parent_map, years=[2024])
    assert out.iloc[0].nace_code == "6311"
