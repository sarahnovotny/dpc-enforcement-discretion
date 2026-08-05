"""Tests for build_combined_panel.py — the Stage 14 row-concat join."""
from pathlib import Path

import pandas as pd
import pytest

import build_combined_panel as cp

BASE = Path(__file__).resolve().parent.parent
CTRL_CSV = BASE / "data" / "ie" / "processed" / "control_cohort_panel.csv"
BIGTECH_CSV = BASE / "data" / "ie" / "processed" / "bigtech_panel.csv"
COMBINED_CSV = BASE / "data" / "ie" / "processed" / "combined_panel.csv"


def _ctrl():
    return pd.DataFrame({
        "firm_id": ["boi", "boi"], "year": [2018, 2019], "sample": ["control"] * 2,
        "dv1_enf_count": [0, 1], "iv1_ie_receipts": [2874000.0, 3001000.0],
        "iv1_ccy": ["EUR"] * 2,
    })


def _bigtech():
    return pd.DataFrame({
        "firm_id": ["meta", "meta"], "year": [2018, 2019], "sample": ["bigtech"] * 2,
        "dv1_enf_count": [0, 0], "iv1_ie_receipts": [50000000.0, 55000000.0],
        "iv1_ccy": ["EUR"] * 2,
        "wedge_rev_per_emp": [30000.0, 31000.0],  # Big-Tech-only column
        "dv1_all_enf_count": [0, 1],  # census no_violation robustness column
        "dv2_draft_lo": [float("nan"), 12000000.0],
        "dv2_draft_hi": [float("nan"), 18000000.0],
        "iv2_staffed_over_gnistar": [0.01, 0.012],
    })


def test_combined_shape_and_partition():
    combined = cp.build_combined(_ctrl(), _bigtech())
    assert len(combined) == 4
    assert set(combined["sample"]) == {"control", "bigtech"}
    # Big-Tech-only column present; control rows are NaN there
    assert "wedge_rev_per_emp" in combined.columns
    ctrl_rows = combined[combined["sample"] == "control"]
    assert ctrl_rows["wedge_rev_per_emp"].isna().all()
    # column order follows the Big Tech superset
    assert list(combined.columns) == list(_bigtech().columns)


def test_disjoint_firm_ids_enforced():
    ctrl = _ctrl()
    ctrl["firm_id"] = "meta"  # collide with Big Tech
    with pytest.raises(AssertionError):
        cp.build_combined(ctrl, _bigtech())


def test_subset_columns_enforced():
    bad = _bigtech().drop(columns=["iv1_ccy"])  # control has a col bigtech lacks
    with pytest.raises(AssertionError):
        cp.build_combined(_ctrl(), bad)


def test_control_dv1_all_enf_count_backfilled_from_dv1():
    """Control rows get dv1_all_enf_count = dv1_enf_count, not NaN. The DPC
    decisions census (data/ie/dpc_decisions/dpc_decisions_census.csv) has no
    no_violation-outcome rows for any control firm (boi/centric/viec/
    vodafone_ie all-adverse), so the census-derived 'all decisions incl.
    no-violation' count collapses to the concluded-decision count already
    captured in dv1_enf_count for controls."""
    combined = cp.build_combined(_ctrl(), _bigtech())
    ctrl_rows = combined[combined["sample"] == "control"]
    assert (ctrl_rows["dv1_all_enf_count"] == ctrl_rows["dv1_enf_count"]).all()
    assert ctrl_rows["dv1_all_enf_count"].notna().all()


def test_control_staffed_and_draft_endpoints_remain_nan():
    """No staffed/holding receipts split or Art-65 draft-fine corpus exists
    for control firms, so these three Big-Tech-only columns stay NaN for
    control rows (unlike dv1_all_enf_count, which is backfilled)."""
    combined = cp.build_combined(_ctrl(), _bigtech())
    ctrl_rows = combined[combined["sample"] == "control"]
    assert ctrl_rows["iv2_staffed_over_gnistar"].isna().all()
    assert ctrl_rows["dv2_draft_lo"].isna().all()
    assert ctrl_rows["dv2_draft_hi"].isna().all()


@pytest.mark.skipif(not COMBINED_CSV.exists(), reason="combined_panel.csv not built")
def test_real_combined_panel_shape_and_columns():
    # 42 = the Big Tech panel's 39 columns + the 3 DV3-projection columns
    # main() adds (dv3_n_decisions_timed, dv3_n_decisions, dv3_complaint_days).
    # Re-pinned 41 -> 42 / 38 -> 39 (review2 Task 2): dv2_ex65 joins the Big
    # Tech panel as an additive-only R24 outcome column.
    combined = pd.read_csv(COMBINED_CSV)
    bigtech = pd.read_csv(BIGTECH_CSV)
    assert combined.shape == (136, 42)
    assert set(bigtech.columns) <= set(combined.columns)
    assert set(combined.columns) - set(bigtech.columns) == {
        "dv3_n_decisions_timed", "dv3_n_decisions", "dv3_complaint_days"}
    # the four CP1 carry-through columns are present
    for col in ["dv1_all_enf_count", "dv2_draft_lo", "dv2_draft_hi",
                "iv2_staffed_over_gnistar"]:
        assert col in combined.columns


@pytest.mark.skipif(not COMBINED_CSV.exists(), reason="combined_panel.csv not built")
def test_real_combined_control_rows_dv1_all_and_staffed():
    combined = pd.read_csv(COMBINED_CSV)
    ctrl_rows = combined[combined["sample"] == "control"]
    assert len(ctrl_rows) == 32
    assert (ctrl_rows["dv1_all_enf_count"] == ctrl_rows["dv1_enf_count"]).all()
    assert ctrl_rows["iv2_staffed_over_gnistar"].isna().all()
    assert ctrl_rows["dv2_draft_lo"].isna().all()
    assert ctrl_rows["dv2_draft_hi"].isna().all()


@pytest.mark.skipif(not (CTRL_CSV.exists() and BIGTECH_CSV.exists()),
                    reason="real panel inputs not present")
def test_main_output_flag_redirects_write(tmp_path):
    """R21 (Moderate 14, Task 12): --output redirects the write location
    without touching the primary combined_panel.csv."""
    out_path = tmp_path / "combined_out.csv"
    cp.main(["--output", str(out_path)])
    assert out_path.exists()
    written = pd.read_csv(out_path)
    assert len(written) > 0
    assert set(written["sample"]) <= {"control", "bigtech"}


@pytest.mark.skipif(not (CTRL_CSV.exists() and BIGTECH_CSV.exists()),
                    reason="real panel inputs not present")
def test_main_bigtech_panel_flag_reads_alternate_input(tmp_path):
    """--bigtech-panel threads through to build_combined: pointing it at a
    byte-identical copy of the real bigtech panel must reproduce the same
    output as the default input."""
    alt = tmp_path / "bigtech_copy.csv"
    alt.write_bytes(BIGTECH_CSV.read_bytes())
    out_default = tmp_path / "default.csv"
    out_alt = tmp_path / "alt.csv"
    cp.main(["--output", str(out_default)])
    cp.main(["--bigtech-panel", str(alt), "--output", str(out_alt)])
    pd.testing.assert_frame_equal(pd.read_csv(out_default), pd.read_csv(out_alt))


# --- R21 fix round (2026-07-07): basis-aware ctl3 join + footgun guard -------


def test_main_footgun_guard_adoption_filename_with_announcement_basis(tmp_path):
    """--bigtech-panel whose filename contains 'adoption' + the default
    announcement year-basis is a basis-mixed pairing that would (at best)
    crash later in apply_ctl3's DV1 guard -- the cheap guard raises up front
    with a clear message, BEFORE any file is read (the path here doesn't
    even exist)."""
    bogus = tmp_path / "bigtech_panel_adoption.csv"  # never created
    with pytest.raises(ValueError, match="year-basis"):
        cp.main(["--bigtech-panel", str(bogus),
                 "--output", str(tmp_path / "out.csv")])


def test_main_unknown_year_basis_rejected(tmp_path):
    """argparse's choices= constraint rejects an unknown basis at the CLI."""
    with pytest.raises(SystemExit):
        cp.main(["--year-basis", "adopted", "--output", str(tmp_path / "out.csv")])


@pytest.mark.skipif(not (CTRL_CSV.exists() and BIGTECH_CSV.exists()),
                    reason="real panel inputs not present")
def test_main_announcement_default_byte_identical_to_committed(tmp_path):
    """The default (announcement) build must remain BYTE-IDENTICAL to the
    committed combined_panel.csv after the basis-aware ctl3 change -- the
    new year_basis parameter defaults to the pre-fix behaviour exactly."""
    out_path = tmp_path / "combined_default.csv"
    cp.main(["--output", str(out_path)])
    assert out_path.read_bytes() == COMBINED_CSV.read_bytes()


@pytest.mark.skipif(not (CTRL_CSV.exists() and BIGTECH_CSV.exists()),
                    reason="real panel inputs not present")
def test_main_adoption_build_end_to_end(tmp_path):
    """The CP2 integration scenario, end-to-end on real corpora: assemble the
    adoption-basis bigtech panel, build the adoption combined panel through
    main() (dv3 + ctl2 + ctl3 joins included), and verify the shape (136 x 42)
    and that meta-2022 (dv1=5 under the adoption basis: IN-18-11-5, IN-20-7-4,
    IN-21-4-2, IN-18-5-5, IN-18-5-7) is ctl3-covered -- the exact cell whose
    announcement-keyed join crashed the pre-fix build."""
    import assemble_bigtech_panel as abp

    bigtech_adoption = tmp_path / "bigtech_panel_adoption.csv"
    abp.build_panel(year_basis="adoption").to_csv(bigtech_adoption, index=False)
    out_path = tmp_path / "combined_panel_adoption.csv"
    cp.main(["--bigtech-panel", str(bigtech_adoption),
             "--year-basis", "adoption", "--output", str(out_path)])

    combined = pd.read_csv(out_path)
    assert combined.shape == (136, 42)
    meta_2022 = combined[(combined["firm_id"] == "meta") & (combined["year"] == 2022)]
    assert len(meta_2022) == 1
    assert int(meta_2022["dv1_enf_count"].iloc[0]) == 5
    assert meta_2022["ctl3_oss_share"].notna().all()
    meta_2023 = combined[(combined["firm_id"] == "meta") & (combined["year"] == 2023)]
    assert int(meta_2023["dv1_enf_count"].iloc[0]) == 2
    assert meta_2023["ctl3_oss_share"].notna().all()
    # DV1 grand total is basis-invariant (decisions only move between years)
    announcement = pd.read_csv(BIGTECH_CSV)
    adoption_bt = combined[combined["sample"] == "bigtech"]
    assert int(adoption_bt["dv1_enf_count"].sum()) == int(announcement["dv1_enf_count"].sum())


@pytest.mark.skipif(not COMBINED_CSV.exists(), reason="combined_panel.csv not built")
def test_real_combined_bigtech_passthrough():
    combined = pd.read_csv(COMBINED_CSV)
    apple_2023 = combined[(combined["firm_id"] == "apple") & (combined["year"] == 2023)]
    assert len(apple_2023) == 1
    assert apple_2023["dv1_enf_count"].iloc[0] == 0
    assert apple_2023["dv1_all_enf_count"].iloc[0] == 1

    microsoft_2022 = combined[(combined["firm_id"] == "microsoft") & (combined["year"] == 2022)]
    assert len(microsoft_2022) == 1
    assert pd.notna(microsoft_2022["iv2_staffed_over_gnistar"].iloc[0])


@pytest.mark.skipif(not COMBINED_CSV.exists(), reason="combined_panel.csv not built")
def test_real_combined_dv2_ex65_control_backfill():
    """review2 Task 2 (R24): dv2_ex65 is NOT a Big-Tech-only NaN column. The
    EDPB Article-65 corpus has no control rows (every control decision is a
    domestic, non-Article-60 DPC decision), so for controls "DV2 net of
    EDPB-corrected decisions" is just DV2 -- backfilled explicitly rather than
    left NaN, which would listwise-drop all 32 control rows."""
    combined = pd.read_csv(COMBINED_CSV)
    assert "dv2_ex65" in combined.columns
    assert combined["dv2_ex65"].notna().all()
    ctrl = combined[combined["sample"] == "control"]
    assert len(ctrl) == 32
    assert (ctrl["dv2_ex65"] == ctrl["dv2_fine_amount"]).all()
    bt = combined[combined["sample"] == "bigtech"]
    changed = set(bt.loc[bt["dv2_ex65"] < bt["dv2_fine_amount"], "firm_id"])
    assert changed == {"meta", "bytedance"}
