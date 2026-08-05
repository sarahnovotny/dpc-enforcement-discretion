"""ctl3 — OSS-share loader tests (fixtures offline; real-corpus pins at end)."""
import numpy as np
import pandas as pd
import pytest

import collect_oss_flags as oss

# R21 fix round (2026-07-07): the corpus carries an adopted_year column
# (DPC decision-ADOPTED year, copied from the census) beside the tracker
# ANNOUNCEMENT year. The fixture mirrors the real corpus's only divergence:
# the two ETid-1543 split rows (announced 2023, adopted 2022).
FIXTURE = """\
# per-decision Article-60 cross-border flags
etid,inquiry_ref,firm_id,year,controller,oss,oss_src,oss_quote,note,adopted_year
ETid-1543,IN-18-5-5,meta,2023,Meta Platforms Ireland Limited,1,https://example/bd3,"cross-border",,2022
ETid-1543,IN-18-5-7,meta,2023,Meta Platforms Ireland Limited,1,https://example/bd4,"cross-border",,2022
ETid-9001,IN-X,meta,2023,Meta Platforms Ireland Limited,0,https://example/dom,"domestic",,2023
ETid-9002,IN-Y,meta,2023,Meta Platforms Ireland Limited,1,https://example/x,"cross-border",,2023
ETid-485,IN-19-1-1,xcorp,2020,Twitter International Company,1,https://example/t,"cross-border",,2020
"""


def _write(tmp_path, text=FIXTURE):
    p = tmp_path / "oss.csv"
    p.write_text(text)
    return p


def _panel():
    return pd.DataFrame({
        "firm_id": ["meta", "xcorp", "apple", "boi"],
        "year": [2023, 2020, 2020, 2022],
        "sample": ["bigtech", "bigtech", "bigtech", "control"],
        "dv1_enf_count": [4, 1, 0, 1],
        "ctl3_oss_share": [np.nan, np.nan, np.nan, 0.0],
    })


def test_firm_year_oss_share(tmp_path):
    fy = oss.firm_year_oss(oss.load_oss_flags(_write(tmp_path)))
    m = fy.set_index(["firm_id", "year"])
    assert m.loc[("meta", 2023), "ctl3_oss_share"] == pytest.approx(0.75)
    assert m.loc[("meta", 2023), "oss_n_decisions"] == 4
    assert m.loc[("xcorp", 2020), "ctl3_oss_share"] == 1.0


def test_apply_ctl3_fills_bigtech_only(tmp_path):
    out = oss.apply_ctl3(_panel(), _write(tmp_path))
    assert out.loc[0, "ctl3_oss_share"] == pytest.approx(0.75)   # meta enforced
    assert out.loc[1, "ctl3_oss_share"] == 1.0                    # xcorp
    assert pd.isna(out.loc[2, "ctl3_oss_share"])                  # apple dv1=0 -> NaN
    assert out.loc[3, "ctl3_oss_share"] == 0.0                    # control untouched
    assert list(out.columns) == list(_panel().columns)


def test_apply_ctl3_fails_on_count_mismatch(tmp_path):
    p = _panel()
    p.loc[0, "dv1_enf_count"] = 5      # corpus has 4 meta-2023 rows
    with pytest.raises(AssertionError):
        oss.apply_ctl3(p, _write(tmp_path))


def test_apply_ctl3_fails_on_orphan_corpus_rows(tmp_path):
    extra = FIXTURE + 'ETid-9003,IN-Z,pdd,2021,PDD,1,https://example/p,"q",,2021\n'
    with pytest.raises(AssertionError):
        oss.apply_ctl3(_panel(), _write(tmp_path, extra))


def test_load_rejects_bad_flag_and_missing_citation(tmp_path):
    with pytest.raises(AssertionError):
        oss.load_oss_flags(_write(tmp_path, FIXTURE.replace(
            'ETid-485,IN-19-1-1,xcorp,2020,Twitter International Company,1',
            'ETid-485,IN-19-1-1,xcorp,2020,Twitter International Company,2')))
    with pytest.raises(AssertionError):
        oss.load_oss_flags(_write(tmp_path, FIXTURE.replace(
            'https://example/t,"cross-border"', ',')))


# --- R21 fix round (2026-07-07): basis-aware corpus join ---------------------


def _panel_adoption():
    """Adoption-basis panel shape: the two ETid-1543 decisions book to
    meta-2022 (5 total there in the real panel; 3 in this fixture's subset),
    leaving meta-2023 with the two announcement-2023 non-1543 fixture rows."""
    return pd.DataFrame({
        "firm_id": ["meta", "meta", "xcorp", "boi"],
        "year": [2022, 2023, 2020, 2022],
        "sample": ["bigtech", "bigtech", "bigtech", "control"],
        "dv1_enf_count": [2, 2, 1, 1],
        "ctl3_oss_share": [np.nan, np.nan, np.nan, 0.0],
    })


def test_firm_year_oss_adoption_basis(tmp_path):
    """year_basis='adoption' keys the rollup on adopted_year: the two
    ETid-1543 rows move from meta-2023 to meta-2022; the output column is
    still named 'year' (the join key apply_ctl3 uses either way)."""
    fy = oss.firm_year_oss(oss.load_oss_flags(_write(tmp_path)),
                           year_basis="adoption")
    m = fy.set_index(["firm_id", "year"])
    assert m.loc[("meta", 2022), "oss_n_decisions"] == 2
    assert m.loc[("meta", 2022), "ctl3_oss_share"] == 1.0
    assert m.loc[("meta", 2023), "oss_n_decisions"] == 2
    assert m.loc[("meta", 2023), "ctl3_oss_share"] == pytest.approx(0.5)
    assert m.loc[("xcorp", 2020), "oss_n_decisions"] == 1


def test_firm_year_oss_announcement_default_unchanged(tmp_path):
    """Default basis is byte-for-byte the pre-fix behaviour (announcement)."""
    df = oss.load_oss_flags(_write(tmp_path))
    pd.testing.assert_frame_equal(oss.firm_year_oss(df),
                                  oss.firm_year_oss(df, year_basis="announcement"))


def test_firm_year_oss_unknown_basis_raises(tmp_path):
    df = oss.load_oss_flags(_write(tmp_path))
    with pytest.raises(ValueError, match="unknown year_basis"):
        oss.firm_year_oss(df, year_basis="adopted")


def test_apply_ctl3_unknown_basis_raises(tmp_path):
    with pytest.raises(ValueError, match="unknown year_basis"):
        oss.apply_ctl3(_panel(), _write(tmp_path), year_basis="adopted")


def test_apply_ctl3_adoption_basis_matches_adoption_panel(tmp_path):
    """The CP2 crash scenario in miniature: the announcement-basis join
    mismatches an adoption-shaped panel (guard fires), while the adoption
    basis joins cleanly and fills ctl3 for both meta firm-years."""
    path = _write(tmp_path)
    with pytest.raises(AssertionError, match="OSS corpus / panel DV1 mismatch"):
        oss.apply_ctl3(_panel_adoption(), path)  # default announcement basis
    out = oss.apply_ctl3(_panel_adoption(), path, year_basis="adoption")
    assert out.loc[0, "ctl3_oss_share"] == 1.0                   # meta-2022 (2x ETid-1543)
    assert out.loc[1, "ctl3_oss_share"] == pytest.approx(0.5)    # meta-2023 (9001 dom + 9002 oss)
    assert out.loc[2, "ctl3_oss_share"] == 1.0                   # xcorp-2020
    assert out.loc[3, "ctl3_oss_share"] == 0.0                   # control untouched


def test_apply_ctl3_announcement_panel_fails_under_adoption_basis(tmp_path):
    """Symmetry of the guard: the announcement-shaped panel mismatches the
    adoption-basis join too -- the guard compares like-with-like under
    either basis, it does not silently accept a basis-mixed pairing."""
    with pytest.raises(AssertionError, match="OSS corpus / panel DV1 mismatch"):
        oss.apply_ctl3(_panel(), _write(tmp_path), year_basis="adoption")


requires_corpus = pytest.mark.skipif(
    not oss.CORPUS.exists(), reason="OSS flags corpus not yet curated")


@requires_corpus
def test_real_corpus_shape():
    # 19 = 15 tracker-derived + 4 census-only decisions (Extension D, CP1 fix
    # 2026-07-07: apple-2024, microsoft-2023, microsoft-2025, xcorp-2022).
    df = oss.load_oss_flags()
    assert len(df) == 19                     # one row per Big Tech DV1 decision
    fy = oss.firm_year_oss(df).set_index(["firm_id", "year"])
    assert fy.loc[("meta", 2023), "oss_n_decisions"] == 4
    # the census-extension rows land as one decision each, all Article-60
    for key in [("apple", 2024), ("microsoft", 2023),
                ("microsoft", 2025), ("xcorp", 2022)]:
        assert fy.loc[key, "oss_n_decisions"] == 1
        assert fy.loc[key, "ctl3_oss_share"] == 1.0


@requires_corpus
def test_real_corpus_adopted_year_basis():
    """R21 fix round (2026-07-07): every corpus row carries an adopted_year
    copied from the census; the only announcement/adoption divergence is the
    two ETid-1543 split rows (announced 2023-01-04, adopted 2022-12-31), so
    the adoption rollup books meta-2022 = 5 decisions and meta-2023 = 2 --
    exactly the counts the adoption-basis panel's DV1 carries (the CP2
    integration crash this fix round closes)."""
    df = oss.load_oss_flags()
    assert df["adopted_year"].notna().all()
    div = df[df["year"] != df["adopted_year"]]
    assert (sorted(zip(div["etid"], div["inquiry_ref"]))
            == [("ETid-1543", "IN-18-5-5"), ("ETid-1543", "IN-18-5-7")])
    assert (div["adopted_year"] == 2022).all()
    fy = oss.firm_year_oss(df, year_basis="adoption").set_index(["firm_id", "year"])
    assert fy.loc[("meta", 2022), "oss_n_decisions"] == 5
    assert fy.loc[("meta", 2023), "oss_n_decisions"] == 2
    # total decision count is basis-invariant (rows only move between years)
    assert int(fy["oss_n_decisions"].sum()) == 19
