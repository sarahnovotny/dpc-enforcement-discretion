"""ctl2 — DPC capacity loader tests (fixtures offline; real-corpus pins at end)."""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import collect_dpc_capacity as cap

FIXTURE = """\
# comment line survives stripping
year,budget_eur,budget_src,budget_quote,headcount,headcount_src,headcount_quote,note
2018,11700000,https://example/ar2018,"funding of €11.7m",110,https://example/ar2018,"110 staff at year end",
2019,15200000,https://example/ar2019,"€15.2m allocation",140,https://example/ar2019,"140 staff",
2020,,,,,,,not yet curated
"""


def _write(tmp_path, text=FIXTURE):
    p = tmp_path / "cap.csv"
    p.write_text(text)
    return p


def test_load_capacity_schema_and_types(tmp_path):
    df = cap.load_capacity(_write(tmp_path))
    assert list(df["year"]) == [2018, 2019, 2020]
    assert df.loc[0, "budget_eur"] == 11_700_000.0
    assert pd.isna(df.loc[2, "budget_eur"]) and pd.isna(df.loc[2, "headcount"])


def test_load_capacity_fails_on_duplicate_year(tmp_path):
    dup = FIXTURE + '2018,1,https://x,"q",1,https://x,"q",\n'
    with pytest.raises(AssertionError):
        cap.load_capacity(_write(tmp_path, dup))


def test_load_capacity_fails_on_uncited_value(tmp_path):
    bad = FIXTURE.replace('https://example/ar2019,"€15.2m allocation"', ',')
    with pytest.raises(AssertionError):
        cap.load_capacity(_write(tmp_path, bad))


def test_apply_ctl2_year_join_and_order(tmp_path):
    panel = pd.DataFrame({
        "firm_id": ["a", "a", "b"], "year": [2018, 2020, 2019],
        "sample": ["bigtech", "bigtech", "control"],
        "ctl2_dpc_budget": [np.nan] * 3, "ctl2_dpc_headcount": [np.nan] * 3,
        "zz_last_col": [1, 2, 3],
    })
    out = cap.apply_ctl2(panel, _write(tmp_path))
    assert list(out.columns) == list(panel.columns)          # order preserved
    assert out.loc[0, "ctl2_dpc_budget"] == 11_700_000.0     # 2018
    assert pd.isna(out.loc[1, "ctl2_dpc_budget"])            # 2020 blank in corpus
    assert out.loc[2, "ctl2_dpc_headcount"] == 140.0         # control row filled too
    assert len(out) == 3


# --- real-corpus pins (fill the two pinned values from the curated corpus in
# --- Step 5; they are regression guards, not memory) -------------------------
requires_corpus = pytest.mark.skipif(
    not cap.CORPUS.exists(), reason="DPC capacity corpus not yet curated")


@requires_corpus
def test_real_corpus_coverage_and_citations():
    df = cap.load_capacity()
    assert set(df["year"]) <= set(range(2018, 2026))
    assert df["budget_eur"].notna().sum() >= 7   # 2025 may be blank
    # every non-blank value cited (load_capacity enforces this on load above)


@requires_corpus
def test_real_corpus_pinned_values():
    """Regression guards on hand-verified values (not memory -- see
    data/ie/dpc_capacity/dpc_capacity.csv and its README for the fetched
    source + verbatim quote behind each figure).

    2018 budget: DPC Annual Report "25 May - 31 December 2018", p.91:
    "The funding of the DPC by government has increased significantly in
    recent years from EUR1.7 million in 2013 to EUR11.7 million in 2018
    (comprising a EUR7.3 million pay and EUR4.4 million non-pay allocation)."
    -> EUR11,700,000.

    2024 headcount: DPC Annual Report 2024, Foreword p.4: "the DPC's
    workforce increase from 210 in January 2024 to 251 by December" ->
    251 at year-end (also the AR2024 HR table's "1st January 2025: 251").

    2024 budget (ctl2 fix, 2026-07-04): DPC Annual Report 2024, "Funding and
    Administration - Vote 44", p.17 (re-fetched and re-cited -- the row
    previously, incorrectly, claimed AR2024 stated no funding figure and
    cited the Revised Estimates instead): "The DPC's 2024 estimate provision
    was EUR28.126M of which EUR18.862M was allocated for pay related
    expenditure, and EUR9.439M of which was allocated to non-pay
    expenditure." -> EUR28,126,000. This AR figure is NET of
    Appropriations-in-Aid (see note column for the gross/net basis caveat
    against 2018-2023's gross-stated figures).

    2025 budget (ctl2 fix, 2026-07-04): DPC Annual Report 2025, "Funding and
    Administration-Vote 43 (Previously Vote 44)", p.16 (re-fetched and
    re-cited on the same grounds as 2024): "The DPC's 2025 funding was
    EUR29.12 million, of which EUR19.357 million was allocated for pay
    related expenditure, and EUR9.763 million was allocated to non-pay
    expenditure." -> EUR29,120,000.
    """
    df = cap.load_capacity().set_index("year")
    assert df.loc[2018, "budget_eur"] == 11_700_000.0
    assert df.loc[2024, "headcount"] == 251.0
    assert df.loc[2024, "budget_eur"] == 28_126_000.0
    assert df.loc[2025, "budget_eur"] == 29_120_000.0
