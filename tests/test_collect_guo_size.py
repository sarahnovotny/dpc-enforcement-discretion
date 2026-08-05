"""ctl1 — GUO-size conversion tests (offline fixtures)."""
import pandas as pd
import pytest

import collect_guo_size as guo


def _corpus():
    return pd.DataFrame({
        "firm_id": ["apple", "alibaba"], "year": [2022, 2022],
        "revenue_m": [394328.0, 853062.0], "revenue_ccy": ["USD", "CNY"],
        "employees": [164000.0, 254941.0],
        "fiscal_year_end": ["2022-09-24", "2022-03-31"],
        "src": ["https://x", "https://y"], "quote": ["q1", "q2"],
        "src_quality": ["filing", "filing"], "note": ["", ""],
    })


FX = {(2022, "USD"): 0.9376, (2022, "CNY"): 0.1344}


def test_convert_usd_and_cny():
    out = guo.convert(_corpus(), FX).set_index("firm_id")
    # revenue_m * 1000 * eur_per_ccy = th EUR
    assert out.loc["apple", "guo_turnover_th_eur"] == pytest.approx(
        394328.0 * 1000 * 0.9376)
    assert out.loc["alibaba", "guo_turnover_th_eur"] == pytest.approx(
        853062.0 * 1000 * 0.1344)
    assert list(out.columns) == ["year", "guo_turnover_th_eur"]


def test_convert_fails_on_missing_rate():
    with pytest.raises(AssertionError):
        guo.convert(_corpus(), {(2022, "USD"): 0.9376})   # CNY rate absent


def test_load_guo_corpus_validates(tmp_path):
    p = tmp_path / "c.csv"
    _corpus().assign(src_quality=["filing", "bogus"]).to_csv(p, index=False)
    with pytest.raises(AssertionError):
        guo.load_guo_corpus(p)
