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
