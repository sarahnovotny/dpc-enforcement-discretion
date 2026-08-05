"""Driver tests: fixture smoke run + (after Task 7 first real run) structural pins."""
import dataclasses
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

import ie_three_spec as ts
import run_three_spec_analysis as drv


def test_primary_grid_shape_and_verdicts():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    rows, _ = drv.run_primary(p, reps_p=199, reps_ci=199, seed=1)
    df = pd.DataFrame(rows)
    # 2 DVs x 6 IVs x 5 model cells (pooled-A, pooled-B, fe-A, re-A, re-B)
    assert len(df[df["run_id"].str.startswith("primary.")]) == 2 * 6 * 5
    v = df[df["run_id"].str.startswith("verdict.")]
    assert len(v) == 2 * 6  # one divergence verdict per DV x IV
    # notes may carry a trailing " | seed_sweep: ..." on a divergent verdict
    # (Task 9 item 4); strip it before checking the taxonomy label itself
    # (plain str.split, not pandas' regex-flavored .str.split -- "|" is a
    # regex metacharacter and would split on any single space instead).
    labels = {n.split(" ")[0] for n in v["notes"]}
    assert labels.issubset({"same-sign", "uninformative", "divergent"})


def test_singular_cell_reported_not_estimable_others_unaffected():
    """0b: a numerically infeasible cell must not crash the driver — it is
    reported as a not_estimable row, and every other cell in the grid still
    estimates normally. Rig: force ctl5 identical to iv2_pp so the pooled/re
    designs for iv=='iv2' are perfectly collinear (singular XtWX); fe (which
    carries no controls) and every other IV are untouched by the rig."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p["ctl5_dpc_lsa_flag"] = p["iv2_receipts_over_gnistar"] * 100.0
    rows, _ = drv.run_primary(p, reps_p=199, reps_ci=199, seed=1)
    df = pd.DataFrame(rows)
    primary = df[df["run_id"].str.startswith("primary.")]
    assert len(primary) == 2 * 6 * 5  # grid still completes in full, nothing skipped

    broken = primary[primary["run_id"] == "primary.dv1.iv2.pooled.A"].iloc[0]
    assert broken["notes"].startswith("not_estimable: LinAlgError")
    assert pd.isna(broken["coef"]) and pd.isna(broken["se_cluster"])
    # the attempted estimator is stamped even on a not_estimable row
    assert broken["estimator"] == "ppml"
    broken_re = primary[primary["run_id"] == "primary.dv1.iv2.re.A"].iloc[0]
    if str(broken_re["notes"]).startswith("not_estimable"):
        assert broken_re["estimator"] == "gee"

    # unaffected: same dv/iv but fe spec carries no ctl5 -> untouched by the rig
    fe_ok = primary[primary["run_id"] == "primary.dv1.iv2.fe.A"].iloc[0]
    assert pd.notna(fe_ok["coef"])

    # unaffected: a different IV entirely
    other_iv_ok = primary[primary["run_id"] == "primary.dv1.log_iv3.pooled.A"].iloc[0]
    assert pd.notna(other_iv_ok["coef"])

    # verdict for the broken dv/iv pair surfaces the not_estimable outcome
    v = df[df["run_id"] == "verdict.dv1.iv2"].iloc[0]
    assert v["notes"] == "not_estimable"
    # a healthy dv/iv pair still gets a real verdict
    v_ok = df[df["run_id"] == "verdict.dv1.log_iv3"].iloc[0]
    assert v_ok["notes"].split(" ")[0] in {"same-sign", "uninformative", "divergent"}


def test_run_cell_safe_raises_on_validation_bugs():
    """0b scope fix: build_design/fit_model raise bare ValueError for unknown
    spec/variant/sample/estimator — programming bugs, not data conditions.
    Those must ESCAPE _run_cell_safe (pre-validated outside the try block),
    never masquerade as not_estimable rows."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    with pytest.raises(ValueError, match="unknown spec"):
        drv._run_cell_safe(p, "dv1", "iv2", "poolde", "A", "bigtech",
                           199, 199, 1, run_id="x")
    with pytest.raises(ValueError, match="unknown variant"):
        drv._run_cell_safe(p, "dv1", "iv2", "pooled", "C", "bigtech",
                           199, 199, 1, run_id="x")
    with pytest.raises(ValueError, match="unknown sample"):
        drv._run_cell_safe(p, "dv1", "iv2", "pooled", "A", "Bigtech",
                           199, 199, 1, run_id="x")
    with pytest.raises(ValueError, match="unknown estimator"):
        drv._run_cell_safe(p, "dv1", "iv2", "pooled", "A", "bigtech",
                           199, 199, 1, run_id="x", estimator="ppmll")


def test_flag_convergence():
    # non-converged fit: flag appended, existing notes preserved
    assert (drv._flag_convergence("existing note", SimpleNamespace(converged=False))
            == "existing note | gee_not_converged")
    # non-converged fit with empty notes: flag stands alone, no leading separator
    assert drv._flag_convergence("", SimpleNamespace(converged=False)) == "gee_not_converged"
    # converged fit: notes unchanged
    assert drv._flag_convergence("existing note", SimpleNamespace(converged=True)) == "existing note"
    assert drv._flag_convergence("", SimpleNamespace(converged=True)) == ""
    # result without a `converged` attribute is treated as converged
    assert drv._flag_convergence("existing note", object()) == "existing note"


def test_flag_degenerate_cov():
    """IMPORTANT 4: a finite coef paired with non-finite bse or p (the
    `primary.dv1.iv2.re.B` shape) must be flagged 'gee_degenerate_cov'."""
    # non-finite bse: flag appended, existing notes preserved
    assert (drv._flag_degenerate_cov("existing note", np.nan, 0.05)
            == "existing note | gee_degenerate_cov")
    # non-finite p, empty notes: flag stands alone, no leading separator
    assert drv._flag_degenerate_cov("", 0.5, np.nan) == "gee_degenerate_cov"
    # both finite: notes unchanged
    assert drv._flag_degenerate_cov("existing note", 0.5, 0.05) == "existing note"
    assert drv._flag_degenerate_cov("", 0.5, 0.05) == ""


def _guo_fixture(tmp_path):
    p = tmp_path / "guo.csv"
    p.write_text("# comment\nfirm_id,year,revenue_m,revenue_ccy,employees,fiscal_year_end,src,quote,src_quality,note\n"
                 "meta,2023,134902,USD,67317,2023-12-31,https://example,q,filing,\n"
                 "xcorp,2023,3400,USD,1500,2023-12-31,https://example,q,press,\n")
    return p


def test_driver_writes_outputs_and_is_deterministic(tmp_path):
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p["iv2_gdp"] = p["iv2_receipts_over_gnistar"] * 0.8  # R3 source column, not in the base fixture
    p.loc[(p.firm_id == "meta") & (p.year == 2020), "dv3_proc_days"] = 500.0  # R8 needs >=1 dv3 obs
    p.loc[(p.firm_id == "apple") & (p.year == 2021), "dv3_proc_days"] = 900.0
    panel_path = tmp_path / "panel.csv"
    p.to_csv(panel_path, index=False)
    guo_path = _guo_fixture(tmp_path)
    for _ in range(2):
        drv.main(["--panel", str(panel_path), "--outdir", str(tmp_path), "--fast",
                  "--guo-public", str(guo_path)])
    assert (tmp_path / "three_spec_primary.md").exists()
    assert (tmp_path / "three_spec_robustness.md").exists()
    assert (tmp_path / "three_spec_results.csv").exists()
    assert (tmp_path / "three_spec_h2_companion.md").exists()
    assert (tmp_path / "three_spec_h2_companion.csv").exists()
    first = (tmp_path / "three_spec_primary.md").read_text()
    first_rob = (tmp_path / "three_spec_robustness.md").read_text()
    first_csv = (tmp_path / "three_spec_results.csv").read_text()
    # combined CSV carries both primary and robustness rows
    csv_df = pd.read_csv(tmp_path / "three_spec_results.csv")
    assert csv_df["run_id"].str.startswith("primary.").any()
    assert csv_df["run_id"].str.startswith("r1.").any()
    first_h2 = (tmp_path / "three_spec_h2_companion.md").read_text()
    first_h2_csv = (tmp_path / "three_spec_h2_companion.csv").read_text()
    comp_df = pd.read_csv(tmp_path / "three_spec_h2_companion.csv")
    # 34 per the amended spec (docs/superpowers/specs/
    # 2026-07-06-h2-companion-table-design.md sec 2, amended 2026-07-06):
    # the original itemization said 32, omitting R3's own pooled-B cells
    # (dv1+dv2 x iv2_gdp x pooled-B) — genuine variant-B cells under the
    # spec's pre-specified "one mechanical rule, no cherry-picking" policy.
    # Task 11 (rungs R10-R15) adds R13's genuine pooled-B cells (dv1+dv2) and
    # R15's genuine B_commonsample cells (dv1+dv2) -- R10/R14 are variant-A
    # only (no companion), R11/R12 explicitly suppress it (companion=False).
    assert len(comp_df) == 38  # 24 primary B + R3 2 + R5 2 + R6 4 + R9 2 + R13 2 + R15 2
    assert set(comp_df["run_id"]).issubset(set(csv_df["run_id"]))

    # Task 11: every new rung's run_ids actually surface through the driver's
    # --fast path (not just when run_robustness is called directly in a unit test).
    ids = set(csv_df["run_id"])
    for dv in ("dv1", "dv2"):
        for spec in ("pooled", "fe"):
            assert f"r10.{dv}.iv2.{spec}.A" in ids
        assert f"r11.{dv}.iv2.pooled.B_yearindex" in ids
        assert f"r12.{dv}.iv2.pooled.B_ctl2resid" in ids
        for spec, variant in (("pooled", "A"), ("pooled", "B"), ("fe", "A")):
            assert f"r13.{dv}.iv2_staffed.{spec}.{variant}" in ids
        for spec in ("pooled", "fe"):
            assert f"r14.{dv}.iv2.{spec}.A_exallholding" in ids
        for suffix in ("A", "Actl1", "Actl2", "B"):
            assert f"r15.{dv}.iv2.pooled.{suffix}_commonsample" in ids
    # R11/R12 companion suppression holds through the full --fast path too
    comp_ids = set(comp_df["run_id"])
    assert not any(rid.startswith("r11.") or rid.startswith("r12.") for rid in comp_ids)

    drv.main(["--panel", str(panel_path), "--outdir", str(tmp_path), "--fast",
              "--guo-public", str(guo_path)])
    assert (tmp_path / "three_spec_primary.md").read_text() == first  # idempotent
    assert (tmp_path / "three_spec_robustness.md").read_text() == first_rob  # idempotent
    assert (tmp_path / "three_spec_results.csv").read_text() == first_csv  # idempotent
    assert (tmp_path / "three_spec_h2_companion.md").read_text() == first_h2  # idempotent
    assert (tmp_path / "three_spec_h2_companion.csv").read_text() == first_h2_csv  # idempotent


def test_wcb_clusters_reports_pre_attrition_cluster_count():
    """IMPORTANT 5: FE-PPML cells run the score bootstrap on the pre-attrition
    design; wcb_clusters must report ITS (larger) cluster count, kept distinct
    from retained_firms/n_clusters (the trimmed fit's)."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p.loc[p["firm_id"] == "snap", "dv1_enf_count"] = 0
    row, _, _, _ = drv._run_cell(p, "dv1", "iv2", "fe", "A", "bigtech", 199, 199, 1, run_id="x")
    assert row["retained_firms"] < row["wcb_clusters"]
    assert row["wcb_clusters"] == 13  # pre-attrition: all 13 bigtech firms


def test_wcb_clusters_blank_for_non_ppml_rows():
    p = ts.toy_panel(seed=5, beta_iv2=0.02)
    row_gee, _, _, _ = drv._run_cell(p, "dv1", "iv2", "re", "A", "bigtech", 199, 199, 1, run_id="x")
    row_nb, _, _, _ = drv._run_cell(p, "dv1", "iv2", "pooled", "A", "bigtech", 199, 199, 1,
                                    run_id="x", estimator="negbin")
    assert row_gee["wcb_clusters"] is None
    assert row_nb["wcb_clusters"] is None


def test_gee_and_negbin_rows_stamp_reps_zero_with_analytic_note():
    """IMPORTANT 3: gee/negbin cells draw zero bootstrap replicates; reps must
    be stamped 0 (not reps_p) with a named analytic-p method in notes."""
    p = ts.toy_panel(seed=5, beta_iv2=0.02)
    row_gee, _, _, _ = drv._run_cell(p, "dv1", "iv2", "re", "A", "bigtech", 199, 199, 1, run_id="x")
    assert row_gee["reps"] == 0
    assert "analytic p: Mancl-DeRouen bias-reduced sandwich" in row_gee["notes"]
    row_nb, _, _, _ = drv._run_cell(p, "dv1", "iv2", "pooled", "A", "bigtech", 199, 199, 1,
                                    run_id="x", estimator="negbin")
    assert row_nb["reps"] == 0
    # Mod 20(a): the analytic p now uses a t(G-1) reference, not the normal --
    # the note names the reference so a reader knows which distribution the
    # printed p came from.
    assert "analytic p: cluster-robust t(G-1)" in row_nb["notes"]


def test_primary_spec_b_rows_carry_ctl1_press_caveat():
    """MINOR 8: primary Spec-B (pooled-B / re-B, bigtech) rows enter ctl1
    directly, so they carry the same public-filings caveat R5 exists for."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    rows, _ = drv.run_primary(p, reps_p=199, reps_ci=199, seed=1)
    df = pd.DataFrame(rows)
    spec_b = df[df["run_id"].str.match(r"primary\..*\.(pooled|re)\.B$")]
    assert len(spec_b) > 0
    assert spec_b["notes"].str.contains("ctl1 is public-filings based").all()
    spec_a = df[df["run_id"].str.match(r"primary\..*\.(pooled|fe|re)\.A$")]
    assert not spec_a["notes"].str.contains("ctl1 is public-filings based").any()


def test_robustness_ladder_runs_and_tags(tmp_path):
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p["iv2_gdp"] = p["iv2_receipts_over_gnistar"] * 0.8
    p.loc[(p.firm_id == "meta") & (p.year == 2020), "dv3_proc_days"] = 500.0
    p.loc[(p.firm_id == "apple") & (p.year == 2021), "dv3_proc_days"] = 900.0
    rows, _, _ = drv.run_robustness(p, guo_public_path=_guo_fixture(tmp_path),
                                    reps_p=199, reps_ci=199, seed=1)
    df = pd.DataFrame(rows)
    prefixes = {r.split(".")[0] for r in df["run_id"]}
    # re-pinned r1-r22 -> r1-r24 (review2 Task 2 adds r23 LSA-9 + r24 dv2_ex65)
    assert prefixes == {f"r{i}" for i in range(1, 25)}
    r4 = df[df["run_id"].str.startswith("r4.")]
    assert (r4["notes"].str.contains("consolidated-scope")).all()
    r8 = df[df["run_id"].str.startswith("r8.")]
    assert len(r8) == 1 and "exploratory" in r8["notes"].iloc[0]
    # entry 53 (peer review Moderate 19): R8's p is suppressed — cluster-robust
    # inference at G~4 is not meaningful; coef/se stay, p columns are empty.
    assert pd.isna(r8["p_wcb_webb"].iloc[0])
    assert pd.isna(r8["p_wcb_rademacher"].iloc[0])
    assert "p suppressed" in r8["notes"].iloc[0]


def test_markdown_outputs_carry_legend_footnote_and_caveat(tmp_path):
    """MINOR 6 + IMPORTANT 5(c) + MINOR 8: robustness preamble carries the
    R1-R24 legend (Task 11 renamed the header when it added R10-R15; Task 12
    renamed it again for R16-R22; review2 Task 2 again for R23-R24); both
    tables carry the pre-attrition/wcb_clusters footnote; primary Spec-B rows
    carry the ctl1_press caveat text in the rendered md."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p["iv2_gdp"] = p["iv2_receipts_over_gnistar"] * 0.8
    p.loc[(p.firm_id == "meta") & (p.year == 2020), "dv3_proc_days"] = 500.0
    p.loc[(p.firm_id == "apple") & (p.year == 2021), "dv3_proc_days"] = 900.0
    panel_path = tmp_path / "panel.csv"
    p.to_csv(panel_path, index=False)
    guo_path = _guo_fixture(tmp_path)
    drv.main(["--panel", str(panel_path), "--outdir", str(tmp_path), "--fast",
              "--guo-public", str(guo_path)])
    primary_md = (tmp_path / "three_spec_primary.md").read_text()
    rob_md = (tmp_path / "three_spec_robustness.md").read_text()
    assert "R1-R24 legend" in rob_md
    assert "pre-attrition design" in primary_md and "wcb_clusters" in primary_md
    assert "pre-attrition design" in rob_md and "wcb_clusters" in rob_md
    assert ts.CAVEATS["ctl1_press"] in primary_md
    # entry 53 (peer review Moderate 19 + Minor 36 + Major 3):
    assert "N=11" not in rob_md                    # stale R8 legend N fixed
    assert "p < 0.20" in primary_md                # 80% CI level labelled loudly
    assert "sign agreement only" in primary_md     # 'same-sign' meaning stated
    # Task 9 (Major 3 residuals + Major 12): 'convergent' renamed as the LIVE
    # taxonomy label (the old label survives only in the historical "-> 'same-
    # sign'" rename note); D4 disclosure + family-size sentence ship in both.
    assert "'convergent' certifies" not in primary_md
    assert "same-sign" in primary_md
    assert ts.DISCLOSURE in primary_md and ts.DISCLOSURE in rob_md
    assert "Family size: this grid comprises" in primary_md
    assert "Family size: this grid comprises" in rob_md


def test_r5_masks_press_rows_only(tmp_path):
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    masked = drv.mask_press_ctl1(p, _guo_fixture(tmp_path))
    assert np.isnan(masked.loc[(masked.firm_id == "xcorp") & (masked.year == 2023),
                               "ctl1_global_size"]).all()
    assert masked.loc[(masked.firm_id == "meta") & (masked.year == 2023),
                      "ctl1_global_size"].notna().all()


def test_descriptives_markdown():
    p = ts.toy_panel(seed=3)
    p.loc[(p.firm_id == "meta") & (p.year == 2020), "dv3_proc_days"] = 500.0
    p.loc[(p.firm_id == "meta") & (p.year == 2020), "dv2_draft"] = 1e8
    md = drv.run_descriptives(p)
    assert "DV3" in md and "DV2_draft" in md and "DV4" in md


# --- H2 companion table (spec 2026-07-06) -------------------------------------


def test_h2_companion_emitted_for_all_and_only_B_cells():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    _, comp = drv.run_primary(p, reps_p=199, reps_ci=199, seed=1)
    assert len(comp) == 2 * 6 * 2  # pooled-B + re-B per DV x IV
    assert all(c["run_id"].endswith(".B") for c in comp)
    assert {c["spec"] for c in comp} == {"pooled", "re"}


def test_h2_companion_joins_main_grid_and_matches_iv_coef():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    rows, comp = drv.run_primary(p, reps_p=199, reps_ci=199, seed=1)
    main = {r["run_id"]: r for r in rows if str(r["run_id"]).startswith("primary.")}
    for c in comp:
        assert c["run_id"] in main
        m = main[c["run_id"]]
        assert c["iv_coef"] == m["coef"]        # same fit, exact float equality
        assert c["iv_p_wcb_webb"] == m["p_wcb_webb"]
        assert c["estimator"] == m["estimator"]
        assert c["nobs"] == m["nobs"]


def test_h2_companion_inference_split_ppml_wcb_gee_analytic():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    _, comp = drv.run_primary(p, reps_p=199, reps_ci=199, seed=1)
    ppml = [c for c in comp if c["spec"] == "pooled"]
    gee = [c for c in comp if c["spec"] == "re"]
    assert ppml and gee
    assert all(c["reps"] == 199 and c["wcb_clusters"] == 13 for c in ppml)
    assert all(0.0 < c["ctl2_p_wcb_webb"] <= 1.0 for c in ppml)
    assert all(c["reps"] == 0 and c["wcb_clusters"] is None for c in gee)
    assert all("Mancl-DeRouen" in c["notes"] for c in gee)


def test_h2_companion_rows_carry_year_level_caveat_and_key_order():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    _, comp = drv.run_primary(p, reps_p=199, reps_ci=199, seed=1)
    assert all("year-level" in c["notes"] for c in comp)
    assert all(list(c.keys()) == list(drv._COMPANION_KEYS) for c in comp)


def test_h2_companion_not_estimable_policy():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p["ctl5_dpc_lsa_flag"] = p["iv2_receipts_over_gnistar"] * 100.0  # singular rig
    _, comp = drv.run_primary(p, reps_p=199, reps_ci=199, seed=1)
    assert len(comp) == 2 * 6 * 2  # companion grid completes, nothing skipped
    broken = [c for c in comp if c["run_id"] == "primary.dv1.iv2.pooled.B"]
    assert len(broken) == 1
    assert str(broken[0]["notes"]).startswith("not_estimable")
    assert broken[0]["ctl2_coef"] is None
    assert list(broken[0].keys()) == list(drv._COMPANION_KEYS)


def test_h2_companion_robustness_cells(tmp_path):
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p["iv2_gdp"] = p["iv2_receipts_over_gnistar"] * 0.8
    p.loc[(p.firm_id == "meta") & (p.year == 2020), "dv3_proc_days"] = 500.0
    _, comp, _ = drv.run_robustness(p, guo_public_path=_guo_fixture(tmp_path),
                                    reps_p=199, reps_ci=199, seed=1)
    # R3 (iv2_gdp denominator) also carries a genuine pooled-B cell (dv1+dv2)
    # under the spec's "no cherry-picking" rule; the spec's originally-itemized
    # 32 omitted it and was amended to 34 on 2026-07-06 — see the companion
    # note in test_driver_writes_outputs_and_is_deterministic. Task 11 (rungs
    # R10-R15) adds R13's genuine pooled-B cells and R15's genuine
    # B_commonsample cells (2 each) under the same rule; R10/R14 are variant-A
    # only and R11/R12 explicitly suppress the companion (companion=False).
    assert sorted({c["run_id"].split(".")[0] for c in comp}) == ["r13", "r15", "r3", "r5", "r6", "r9"]
    assert len(comp) == 2 + 2 + 4 + 2 + 2 + 2
    r9 = [c for c in comp if c["run_id"].startswith("r9.")]
    assert len(r9) == 2 and all(c["ctl2_col"] == "log_ctl2_headcount" for c in r9)
    r6 = [c for c in comp if c["run_id"].startswith("r6.")]
    assert len(r6) == 4 and all("selected on the DV" in c["notes"] for c in r6)
    r13 = [c for c in comp if c["run_id"].startswith("r13.")]
    assert len(r13) == 2
    r15 = [c for c in comp if c["run_id"].startswith("r15.")]
    assert len(r15) == 2 and all(c["run_id"].endswith("B_commonsample") for c in r15)


# --- WCB inference-integrity guards (Major 4 + Minors 32/33) ---------------


def test_row_keys_extended_after_wcb_clusters():
    idx = drv._ROW_KEYS.index("wcb_clusters")
    assert drv._ROW_KEYS[idx + 1:idx + 4] == ("g_eff", "wcb_invalid_draws", "wcb_support")
    assert drv._ROW_KEYS[-1] == "notes"


def test_run_cell_ppml_stamps_diagnostics_from_single_webb_call():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    row, _, _, _ = drv._run_cell(p, "dv1", "iv2", "pooled", "A", "bigtech", 199, 199, 1, run_id="x")
    assert row["g_eff"] == 13          # pooled cell, no attrition
    assert row["wcb_invalid_draws"] == 0
    assert row["wcb_support"] is not None and row["wcb_support"] > 0
    assert "wcb_unreliable" not in row["notes"]
    assert "FE p descriptive" not in row["notes"]  # not an fe cell


def test_run_cell_flags_low_geff_and_invalid_draws_via_stub(monkeypatch):
    """Driver stamping/notes logic in isolation from the real diagnostics
    computation (that computation is unit-tested directly in
    test_ie_three_spec.py). Stubs score_wcb_pvalue's diagnostics=True branch."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    real_pvalue = ts.score_wcb_pvalue

    def fake(design, estimator, coef, b0=0.0, kind="webb", reps=ts.REPS_P,
            seed=ts.SEED, weights=None, diagnostics=False):
        if diagnostics:
            return 0.5, {"g_eff": 3, "invalid_draws": 5, "support_size": 20,
                         "enumerated": False, "t_obs_invalid": False}
        return real_pvalue(design, estimator, coef, b0=b0, kind=kind, reps=reps,
                           seed=seed, weights=weights)
    monkeypatch.setattr(ts, "score_wcb_pvalue", fake)

    row_fe, _, _, _ = drv._run_cell(p, "dv1", "iv2", "fe", "A", "bigtech", 199, 199, 1, run_id="x")
    assert row_fe["g_eff"] == 3
    assert row_fe["wcb_invalid_draws"] == 5
    assert row_fe["wcb_support"] == 20
    assert "FE p descriptive: G_eff < 5" in row_fe["notes"]
    assert "wcb_unreliable: >1% invalid draws" in row_fe["notes"]  # 5/199 > 1%

    row_pooled, _, _, _ = drv._run_cell(p, "dv1", "iv2", "pooled", "A", "bigtech", 199, 199, 1, run_id="y")
    assert row_pooled["g_eff"] == 3
    assert "FE p descriptive" not in row_pooled["notes"]  # note is fe-only
    assert "wcb_unreliable: >1% invalid draws" in row_pooled["notes"]  # unreliable-draws note is spec-agnostic


def test_run_cell_ci_none_flags_not_invertible_note(monkeypatch):
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    monkeypatch.setattr(ts, "score_wcb_ci", lambda *a, **k: None)
    row, _, ci, _ = drv._run_cell(p, "dv1", "iv2", "pooled", "A", "bigtech", 199, 199, 1,
                                  run_id="x", want_ci=True)
    assert ci is None
    assert row["ci80_lo"] is None and row["ci80_hi"] is None
    assert "CI not invertible (weak identification / non-monotone p(b0))" in row["notes"]


def test_not_estimable_rows_carry_new_wcb_columns_as_none():
    """0b policy: not_estimable rows are built from _ROW_KEYS, so the three new
    columns must be present (blank) rather than missing from the row shape."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p["ctl5_dpc_lsa_flag"] = p["iv2_receipts_over_gnistar"] * 100.0  # singular rig
    rows, _ = drv.run_primary(p, reps_p=199, reps_ci=199, seed=1)
    df = pd.DataFrame(rows)
    broken = df[df["run_id"] == "primary.dv1.iv2.pooled.A"].iloc[0]
    assert broken["notes"].startswith("not_estimable")
    assert pd.isna(broken["g_eff"]) and pd.isna(broken["wcb_invalid_draws"]) and pd.isna(broken["wcb_support"])


def test_run_cell_nan_tobs_renders_undefined_note(monkeypatch):
    """Fix round 1: a non-finite observed t makes the p undefined -- the row must
    carry NaN in both p columns and a loud note, never a small spurious p."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    real_t = ts._t_stats

    def poisoned(S_g, bread, j, weights):
        out = real_t(S_g, bread, j, weights)
        if len(weights) == 1 and np.all(weights == 1.0):
            out[:] = np.nan  # observed-statistic row only
        return out
    monkeypatch.setattr(ts, "_t_stats", poisoned)
    row, _, _, _ = drv._run_cell(p, "dv1", "iv2", "pooled", "A", "bigtech", 199, 199, 1, run_id="x")
    assert np.isnan(row["p_wcb_webb"])
    assert np.isnan(row["p_wcb_rademacher"])
    assert "p undefined: observed t non-finite (degenerate variance)" in row["notes"]


def test_h2_companion_ppml_rows_carry_g_eff_gee_rows_none():
    """Fix round 1: companion rows stamp ctl2's own g_eff (from its
    diagnostics=True webb call) on ppml cells; gee cells stay None (analytic p,
    no bootstrap)."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    _, comp = drv.run_primary(p, reps_p=199, reps_ci=199, seed=1)
    ppml = [c for c in comp if c["spec"] == "pooled"]
    gee = [c for c in comp if c["spec"] == "re"]
    assert ppml and gee
    assert all(c["g_eff"] == 13 for c in ppml)  # pooled toy cells: no attrition
    assert all(c["g_eff"] is None for c in gee)


# --- Verdict layer v2 + confirmatory stamps (Task 9, spec 2026-07-06 sec 1/3b) -


def test_confirmatory_run_id_constant():
    assert drv.CONFIRMATORY_RUN_ID == "primary.dv1.iv2.pooled.A"


def test_row_keys_role_after_run_id():
    assert drv._ROW_KEYS[0] == "run_id"
    assert drv._ROW_KEYS[1] == "role"


@pytest.fixture
def fixture_results_rows():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    rows, _ = drv.run_primary(p, reps_p=199, reps_ci=199, seed=1)
    return rows


def test_confirmatory_role_column(fixture_results_rows):
    df = pd.DataFrame(fixture_results_rows)
    conf = df[df["role"] == "confirmatory"]
    assert list(conf["run_id"]) == ["primary.dv1.iv2.pooled.A"]


def test_exploratory_role_on_every_other_estimable_cell(fixture_results_rows):
    df = pd.DataFrame(fixture_results_rows)
    primary = df[df["run_id"].str.startswith("primary.") &
                (df["run_id"] != drv.CONFIRMATORY_RUN_ID)]
    assert len(primary) > 0
    assert (primary["role"] == "exploratory").all()


def test_verdict_rows_role_blank(fixture_results_rows):
    df = pd.DataFrame(fixture_results_rows)
    v = df[df["run_id"].str.startswith("verdict.")]
    assert len(v) > 0
    assert (v["role"] == "").all()


def test_not_estimable_row_stamps_role():
    """A not_estimable cell still gets an exploratory/confirmatory role stamp --
    role reflects run_id, independent of whether the cell was numerically
    estimable (Task 9 item 6)."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p["ctl5_dpc_lsa_flag"] = p["iv2_receipts_over_gnistar"] * 100.0  # singular rig
    rows, _ = drv.run_primary(p, reps_p=199, reps_ci=199, seed=1)
    df = pd.DataFrame(rows)
    broken = df[df["run_id"] == "primary.dv1.iv2.pooled.A"].iloc[0]
    assert broken["notes"].startswith("not_estimable")
    assert broken["role"] == "confirmatory"  # this IS the confirmatory run_id


def test_run_primary_passes_fe_p_as_p_fe_at0(monkeypatch):
    """Task 9 item 3: run_primary must pass the fe-A cell's ALREADY-COMPUTED
    p_wcb_webb into divergence_verdict as p_fe_at0 -- not recompute it, not
    omit it. Spy on ts.divergence_verdict and compare against the fe-A row's
    own p_wcb_webb for the same (dv, iv) pair."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    real_verdict = ts.divergence_verdict
    calls = []

    def spy(beta_pooled, ci_pooled, beta_fe, ci_fe, p_fe_at0=None, reps=ts.REPS_CI):
        calls.append(p_fe_at0)
        return real_verdict(beta_pooled, ci_pooled, beta_fe, ci_fe,
                            p_fe_at0=p_fe_at0, reps=reps)
    monkeypatch.setattr(ts, "divergence_verdict", spy)
    rows, _ = drv.run_primary(p, reps_p=199, reps_ci=199, seed=1)
    df = pd.DataFrame(rows)
    assert len(calls) == 2 * 6  # one call per (dv, iv) pair
    fe_dv1_iv2 = df[df["run_id"] == "primary.dv1.iv2.fe.A"].iloc[0]
    first_call_p = calls[0]  # PRIMARY_IVS order: dv1 x iv2 is first
    if pd.isna(fe_dv1_iv2["p_wcb_webb"]):
        assert first_call_p is None or pd.isna(first_call_p)
    else:
        assert first_call_p == fe_dv1_iv2["p_wcb_webb"]


def test_seed_sweep_ci_returns_one_ci_per_seed():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    out = drv.seed_sweep_ci(p, "dv1", "iv2", reps_ci=199, seeds=(1, 2, 3))
    assert len(out) == 3
    for ci in out:
        assert ci is None or (isinstance(ci, tuple) and len(ci) == 2)


def test_format_ci_list_renders_4_sig_figs_and_none():
    text = drv._format_ci_list([(0.012345, 0.98765), None])
    assert text == "[(0.01235,0.9877),None]"


def test_lofo_refits_one_row_per_retained_firm_with_expected_run_ids():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="fe", variant="A", sample="bigtech")
    fit = ts.fit_model(d, "ppml")
    retained = sorted(fit.design.cluster.unique())
    rows = drv.lofo_refits(p, "dv1", "iv2", retained, reps_p=199, reps_ci=199, seed=1)
    assert len(rows) == len(retained)
    assert {r["run_id"] for r in rows} == {
        f"verdictstrat.dv1.iv2.fe.A_drop_{f}" for f in retained}
    assert all(r["spec"] == "fe" and r["variant"] == "A" for r in rows)
    assert all(r["role"] == "exploratory" for r in rows)  # none is the confirmatory run_id


def test_run_primary_none_ci_yields_uninformative_verdict_with_breadcrumb(monkeypatch):
    """Task 8/9 integration fix: score_wcb_ci returns None when its
    CI-invertibility guard fails (weak identification / non-monotone p(b0)).
    A real-panel run hit exactly this on a want_ci cell and crashed inside
    divergence_verdict's CI-subscripting line. run_primary must instead
    complete with the verdict 'uninformative' and a breadcrumb note on the
    verdict row naming which side(s) failed to invert -- the pooled/fe cell's
    OWN row already carries the Task-8 'CI not invertible' note, but the
    verdict row is a separate summary a reader may see in isolation.

    dv1 x log_iv1 is a real sign-disagreement pair on this toy panel (verdict
    'uninformative' via the real CI-overlap rule, confirmed unpatched) -- the
    call-order-3rd want_ci call is its pooled-A cell (confirmed against
    ts.score_wcb_ci's design.meta), so patching just that call to None forces
    the pair through the new None-CI branch instead of the ordinary overlap
    check, while every other (dv, iv) pair still uses the real CI."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    real_ci = ts.score_wcb_ci
    state = {"n": 0}

    def stub(design, estimator, coef, level=0.80, kind="webb", reps=ts.REPS_CI, seed=ts.SEED):
        state["n"] += 1
        if state["n"] == 3:  # dv1 x log_iv1 pooled-A (PRIMARY_IVS/PRIMARY_CELLS order)
            return None
        return real_ci(design, estimator, coef, level=level, kind=kind, reps=reps, seed=seed)
    monkeypatch.setattr(ts, "score_wcb_ci", stub)

    rows, _ = drv.run_primary(p, reps_p=199, reps_ci=199, seed=1)
    df = pd.DataFrame(rows)

    v = df[df["run_id"] == "verdict.dv1.log_iv1"].iloc[0]
    assert v["notes"].startswith("uninformative")
    assert "ci not invertible (pooled): verdict uninformative by rule" in v["notes"]

    # every other (dv, iv) pair used the real CI and rule -- no breadcrumb noise
    other = df[df["run_id"].str.startswith("verdict.") & (df["run_id"] != "verdict.dv1.log_iv1")]
    assert not other["notes"].str.contains("ci not invertible").any()


def test_run_primary_divergent_verdict_gets_seed_sweep_and_lofo_rows(monkeypatch):
    """Task 9 items 4-5, integration: force exactly the first (dv, iv) pair
    (dv1 x iv2, per PRIMARY_IVS order) 'divergent' via a stub -- every other
    pair uses the real rule. The divergent pair's verdict row must carry a
    seed_sweep diagnostic in its notes, and verdictstrat.* rows (one per firm
    retained in the fe-A cell) must land in PRIMARY rows immediately after the
    verdict row. Every other pair gets neither."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    real_verdict = ts.divergence_verdict
    state = {"n": 0}

    def stub(*a, **kw):
        state["n"] += 1
        return "divergent" if state["n"] == 1 else real_verdict(*a, **kw)
    monkeypatch.setattr(ts, "divergence_verdict", stub)
    rows, _ = drv.run_primary(p, reps_p=199, reps_ci=199, seed=1)
    df = pd.DataFrame(rows)

    v_dv1_iv2 = df[df["run_id"] == "verdict.dv1.iv2"].iloc[0]
    assert v_dv1_iv2["notes"].startswith("divergent | seed_sweep: fe_ci@seeds1-5=[")

    strat = df[df["run_id"].str.startswith("verdictstrat.dv1.iv2.")]
    assert len(strat) > 0
    assert (strat["role"] == "exploratory").all()
    assert all(r.startswith("verdictstrat.dv1.iv2.fe.A_drop_") for r in strat["run_id"])

    # verdictstrat rows for dv1 x iv2 land directly after that pair's verdict row
    idx_v = df.index[df["run_id"] == "verdict.dv1.iv2"][0]
    assert df.iloc[idx_v + 1]["run_id"].startswith("verdictstrat.dv1.iv2.")

    # every OTHER pair used the real rule -> no seed_sweep / verdictstrat noise
    other_verdicts = df[df["run_id"].str.startswith("verdict.") &
                        (df["run_id"] != "verdict.dv1.iv2")]
    assert not other_verdicts["notes"].str.contains("seed_sweep").any()
    assert not df["run_id"].str.startswith("verdictstrat.dv2.").any()
    assert not df["run_id"].str.match(r"verdictstrat\.dv1\.(?!iv2\.)").any()


# --- Structural pins on the first real-panel run (Task 7 Step 2) -----------
# Filled from outputs/ie/three_spec_results.csv (2026-07-05 real run, reps
# 9999/1999, seed 20260704): FE-PPML on dv1 x iv2 retains the 4 ever-fined
# firms (meta, bytedance, microsoft, xcorp); pooled-A on dv1 x iv2 estimates
# on 65 of 104 bigtech firm-years (iv2 coverage, entry 49).
# CP2 re-pin (2026-07-07, review-major-fixes batch; see outputs/ie/three_spec_change_log.md):
# retained 4->5 — apple joins the FE-identifying set via its census-added 2024
# reprimand (DV1 unit rule, author-ratified 2026-07-06); nobs 65->79 — snap/alibaba
# register-verified zeros enter the iv2 estimation sample (R10 encoding, 11->13 firms).
EXPECTED_FE_DV1_RETAINED = 5
EXPECTED_POOLED_DV1_IV2_NOBS = 79

# DV2-rescale re-run pin (2026-07-05, same seed/reps): dv2 now enters in EUR
# millions (ie_three_spec.DV_TRANSFORMS); primary.dv2.iv2.pooled.A went from
# not_estimable (raw-EUR IRLS overflow) to a finite pooled-A PPML estimate on
# the same 65-row estimation sample as its dv1 counterpart (iv2 coverage is
# dv-invariant; only the estimator's numerical feasibility changed).
EXPECTED_POOLED_DV2_IV2_NOBS = 79  # CP2 re-pin: R10 encoding (see above)

REAL_CSV = Path(__file__).resolve().parent.parent / "outputs" / "ie" / "three_spec_results.csv"


@pytest.mark.skipif(not REAL_CSV.exists(), reason="real outputs not generated")
def test_real_output_structural_pins():
    df = pd.read_csv(REAL_CSV)
    primary = df[df["run_id"].str.startswith("primary.")]
    assert len(primary) == 60
    fe_dv1 = df[df["run_id"] == "primary.dv1.iv2.fe.A"]
    assert int(fe_dv1["retained_firms"].iloc[0]) == EXPECTED_FE_DV1_RETAINED  # from real run
    pooled = df[df["run_id"] == "primary.dv1.iv2.pooled.A"]
    assert int(pooled["nobs"].iloc[0]) == EXPECTED_POOLED_DV1_IV2_NOBS        # from real run
    assert (df[df["run_id"].str.startswith("r6.")]["sample"] == "combined").all()

    pooled_dv2 = df[df["run_id"] == "primary.dv2.iv2.pooled.A"]
    assert int(pooled_dv2["nobs"].iloc[0]) == EXPECTED_POOLED_DV2_IV2_NOBS    # from real run
    assert pd.notna(pooled_dv2["coef"].iloc[0])  # DV2 rescale recovery: no longer not_estimable


REAL_COMP_CSV = Path(__file__).resolve().parent.parent / "outputs" / "ie" / "three_spec_h2_companion.csv"


@pytest.mark.skipif(not (REAL_CSV.exists() and REAL_COMP_CSV.exists()),
                    reason="real outputs not generated")
def test_real_h2_companion_structural_pins():
    comp = pd.read_csv(REAL_COMP_CSV)
    res = pd.read_csv(REAL_CSV)
    # CP2 re-pin (2026-07-07): 34 -> 38 — R13 pooled-B (2) + R15 B_commonsample (2)
    # join the companion under the pre-specified all-variant-B rule (entry 52.3);
    # R11/R12 trend rungs are companion-suppressed by design (Task 11).
    assert len(comp) == 38
    assert set(comp["run_id"]).issubset(set(res["run_id"]))
    assert set(comp["estimator"].dropna()) <= {"ppml", "gee"}
    # iv_coef must equal the main grid's coef for the same run_id (same fit)
    joined = comp.merge(res[["run_id", "coef"]], on="run_id", how="left")
    est = joined[joined["iv_coef"].notna()]
    assert len(est) > 0
    assert (est["iv_coef"] == est["coef"]).all()
    r9 = comp[comp["run_id"].str.startswith("r9.")]
    assert (r9["ctl2_col"] == "log_ctl2_headcount").all()


# --- Task 10 hygiene batch (Moderates 17, 18, 20, 21, 25-label) -------------


def test_row_keys_carries_new_task10_columns_in_order():
    """estimator_label sits right after estimator; p_wbt_* right after
    p_wcb_rademacher; firms_in_sample right before notes (CSV-only additions,
    matching result_row's own key order one-for-one)."""
    keys = drv._ROW_KEYS
    assert keys.index("estimator_label") == keys.index("estimator") + 1
    assert (keys.index("p_wcb_rademacher") < keys.index("p_wbt_webb")
            < keys.index("p_wbt_rademacher") < keys.index("ci80_lo"))
    assert keys.index("firms_in_sample") == keys.index("notes") - 1
    assert keys[-1] == "notes"
    # Mod 17/Task 10 additions must not disturb the existing wcb-diagnostics
    # contiguous block (Major 4 / Minors 32-33 pin, still binding).
    idx = keys.index("wcb_clusters")
    assert keys[idx + 1:idx + 4] == ("g_eff", "wcb_invalid_draws", "wcb_support")


def test_run_cell_stamps_firms_in_sample_from_fit_design():
    """Mod 17: firms_in_sample is the FIT's (post-attrition, for FE-PPML) design
    cluster list, comma-joined and sorted -- not the pre-attrition design d."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p.loc[p["firm_id"] == "snap", "dv1_enf_count"] = 0
    row, fit, _, _ = drv._run_cell(p, "dv1", "iv2", "fe", "A", "bigtech", 199, 199, 1, run_id="x")
    expected = ",".join(sorted(fit.design.cluster.unique()))
    assert row["firms_in_sample"] == expected
    firms = row["firms_in_sample"].split(",")
    assert firms == sorted(firms)
    assert "snap" not in firms


def test_run_cell_firms_in_sample_pooled_full_cohort():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    row, fit, _, _ = drv._run_cell(p, "dv1", "iv2", "pooled", "A", "bigtech", 199, 199, 1, run_id="x")
    assert len(row["firms_in_sample"].split(",")) == fit.n_clusters


def test_not_estimable_rows_carry_firms_in_sample_and_new_columns_as_none():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p["ctl5_dpc_lsa_flag"] = p["iv2_receipts_over_gnistar"] * 100.0  # singular rig
    rows, _ = drv.run_primary(p, reps_p=199, reps_ci=199, seed=1)
    df = pd.DataFrame(rows)
    broken = df[df["run_id"] == "primary.dv1.iv2.pooled.A"].iloc[0]
    assert broken["notes"].startswith("not_estimable")
    assert pd.isna(broken["firms_in_sample"])
    # Fix round 1: estimator_label is now STAMPED on not_estimable rows (the
    # rendered table shows estimator_label, so the attempted estimator must
    # stay identifiable there) -- superseding this test's original None pin.
    assert broken["estimator_label"] == "ppml"
    assert pd.isna(broken["p_wbt_webb"]) and pd.isna(broken["p_wbt_rademacher"])


def test_gee_analytic_p_uses_t_g_minus_1_not_normal():
    """Mod 20(a) Step 1(b): a fixture GEE fit at G=13 must use t(12), not the
    normal reference -- pin both values and assert the row carries the t one."""
    from scipy.stats import norm
    from scipy.stats import t as t_dist

    p = ts.toy_panel(seed=5, beta_iv2=0.02)
    row, fit, _, _ = drv._run_cell(p, "dv1", "iv2", "re", "A", "bigtech", 199, 199, 1, run_id="x")
    assert fit.n_clusters == 13
    z = fit.params["iv2_pp"] / fit.bse["iv2_pp"]
    expected_t = float(2 * (1 - t_dist.cdf(abs(z), df=12)))
    expected_norm = float(2 * (1 - norm.cdf(abs(z))))
    assert row["p_wcb_webb"] == pytest.approx(expected_t)
    assert expected_t != pytest.approx(expected_norm)
    assert row["p_wcb_webb"] != pytest.approx(expected_norm)
    assert "t(G-1) reference" in row["notes"]


def test_estimator_label_column_on_driver_rows():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    row_ppml, _, _, _ = drv._run_cell(p, "dv1", "iv2", "pooled", "A", "bigtech", 199, 199, 1, run_id="x")
    assert row_ppml["estimator_label"] == "ppml"
    row_gee, _, _, _ = drv._run_cell(p, "dv1", "iv2", "re", "A", "bigtech", 199, 199, 1, run_id="y")
    assert row_gee["estimator_label"] == "pa_gee"
    assert row_gee["run_id"] == "y"  # run_id strings unchanged (join stability)


def test_r1_headline_is_score_wcb_wildboottest_in_new_columns():
    """Mod 18: R1 rows invert which implementation is headline -- score-WCB
    (conservative) in p_wcb_webb/p_wcb_rademacher, wildboottest demoted to
    p_wbt_webb/p_wbt_rademacher. The old per-row notes-based comparison text
    is dropped (replaced by the static ROBUSTNESS_LEGEND prose)."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    row, _, _, _ = drv._run_cell(p, "dv1", "iv2", "pooled", "A", "bigtech", 199, 199, 1,
                                 run_id="r1.dv1.iv2.pooled.A", estimator="ols_log1p")
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    expected_score_webb = ts.score_wcb_pvalue(d, "ols_log1p", "iv2_pp", kind="webb", reps=199, seed=1)
    expected_score_rad = ts.score_wcb_pvalue(d, "ols_log1p", "iv2_pp", kind="rademacher", reps=199, seed=1)
    expected_wbt_webb = ts.ols_wcb_pvalue(d, "iv2_pp", kind="webb", reps=199, seed=1)
    expected_wbt_rad = ts.ols_wcb_pvalue(d, "iv2_pp", kind="rademacher", reps=199, seed=1)
    assert row["p_wcb_webb"] == pytest.approx(expected_score_webb)
    assert row["p_wcb_rademacher"] == pytest.approx(expected_score_rad)
    assert row["p_wbt_webb"] == pytest.approx(expected_wbt_webb)
    assert row["p_wbt_rademacher"] == pytest.approx(expected_wbt_rad)
    assert "wildboottest webb=" not in row["notes"]  # old notes-based text dropped
    assert "score_wcb rademacher=" not in row["notes"]


def test_p_wbt_columns_none_for_non_ols_estimators():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    row_ppml, _, _, _ = drv._run_cell(p, "dv1", "iv2", "pooled", "A", "bigtech", 199, 199, 1, run_id="x")
    assert row_ppml["p_wbt_webb"] is None and row_ppml["p_wbt_rademacher"] is None
    row_gee, _, _, _ = drv._run_cell(p, "dv1", "iv2", "re", "A", "bigtech", 199, 199, 1, run_id="y")
    assert row_gee["p_wbt_webb"] is None and row_gee["p_wbt_rademacher"] is None


def test_fit_model_gee_retry_surfaces_as_notes_fallback_flag(monkeypatch):
    """Mod 20(c) driver-side: when fit_model's Fit carries a fallback stamp,
    _run_cell appends 'gee_fallback: independence working correlation' to the
    row's notes (the module-level retry mechanics are pinned directly in
    test_ie_three_spec.py; this pins the driver's notes-surfacing side)."""
    p = ts.toy_panel(seed=5, beta_iv2=0.02)
    real_fit_model = ts.fit_model

    def fake_fit_model(design, estimator):
        f = real_fit_model(design, estimator)
        if estimator == "gee":
            f = dataclasses.replace(f, fallback="independence working correlation")
        return f

    monkeypatch.setattr(ts, "fit_model", fake_fit_model)
    row, _, _, _ = drv._run_cell(p, "dv1", "iv2", "re", "A", "bigtech", 199, 199, 1, run_id="x")
    assert "gee_fallback: independence working correlation" in row["notes"]


def test_r2_uses_negbin_profiled_estimator(tmp_path):
    """Mod 21: R2's call site switches to the profiled negbin estimator."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p["iv2_gdp"] = p["iv2_receipts_over_gnistar"] * 0.8  # R3 source column
    rows, _, _ = drv.run_robustness(p, guo_public_path=_guo_fixture(tmp_path),
                                    reps_p=199, reps_ci=199, seed=1)
    r2 = [r for r in rows if r["run_id"] == "r2.dv1.iv2.pooled.A"][0]
    assert r2["estimator"] == "negbin_profiled"
    assert "negbin profiled alpha=" in r2["notes"]
    assert "analytic p: cluster-robust t(G-1)" in r2["notes"]


def test_run_cell_safe_accepts_negbin_profiled_in_validation_set():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    row, fit, _, _ = drv._run_cell_safe(p, "dv1", "iv2", "pooled", "A", "bigtech",
                                        199, 199, 1, run_id="x", estimator="negbin_profiled")
    assert fit is not None and fit.estimator == "negbin_profiled"


def test_r2_negbin_profiled_not_estimable_when_all_alphas_fail(monkeypatch):
    """Mod 21: if fit_negbin_profiled raises for every alpha, the existing
    not_estimable policy in _run_cell_safe catches it -- R2 never crashes the
    driver even when the profiled grid is wholly infeasible."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)

    def boom(design, alphas=(0.5, 1.0, 1.5, 2.0)):
        raise ValueError("synthetic: all alphas failed")

    monkeypatch.setattr(ts, "fit_negbin_profiled", boom)
    row, fit, ci, comp = drv._run_cell_safe(p, "dv1", "iv2", "pooled", "A", "bigtech",
                                            199, 199, 1, run_id="r2.dv1.iv2.pooled.A",
                                            estimator="negbin_profiled")
    assert row["notes"].startswith("not_estimable: ValueError")
    assert fit is None


def test_r6_variant_b_notes_relabel_ctl3_as_bigtech_contrast(tmp_path):
    """Mod 25-label: R6's variant-B rows (the only R6 rows where ctl3 actually
    enters the design) carry the bigtech_contrast relabel in notes; variant-A
    rows (no ctl3 in the design) do not."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p["iv2_gdp"] = p["iv2_receipts_over_gnistar"] * 0.8  # R3 source column
    rows, _, _ = drv.run_robustness(p, guo_public_path=_guo_fixture(tmp_path),
                                    reps_p=199, reps_ci=199, seed=1)
    r6_b = [r for r in rows if r["run_id"].startswith("r6.") and r["run_id"].endswith(".B")]
    r6_a = [r for r in rows if r["run_id"].startswith("r6.") and r["run_id"].endswith(".A")]
    assert len(r6_b) == 4 and len(r6_a) == 4  # dv1+dv2 x (pooled/re) split by variant
    for r in r6_b:
        assert "ctl3 enters as bigtech_contrast" in r["notes"]
    for r in r6_a:
        assert "bigtech_contrast" not in r["notes"]


# --- Task 10 fix round 1 ----------------------------------------------------


def test_not_estimable_row_stamps_estimator_label():
    """Fix round 1: the rendered table now shows estimator_label, so a
    not_estimable row must stamp the attempted estimator's label (previously
    it carried only `estimator`, which would render blank post-swap)."""
    row = drv._not_estimable_row("x", "dv1", "iv2", "re", "B", "bigtech",
                                 "gee", 1, ValueError("boom"))
    assert row["estimator"] == "gee"
    assert row["estimator_label"] == "pa_gee"
    row2 = drv._not_estimable_row("y", "dv1", "iv2", "pooled", "A", "bigtech",
                                  "ppml", 1, ValueError("boom"))
    assert row2["estimator_label"] == "ppml"


def test_r8_row_carries_full_row_key_set():
    """Fix round 1: _r8_dv3_row is hand-built (not via result_row) and had
    fallen behind the Task-10 _ROW_KEYS extensions -- it must carry every
    _ROW_KEYS column (estimator_label for the rendered table; p_wbt_* None;
    its own firms_in_sample)."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p.loc[(p.firm_id == "meta") & (p.year == 2020), "dv3_proc_days"] = 500.0
    p.loc[(p.firm_id == "apple") & (p.year == 2021), "dv3_proc_days"] = 900.0
    row = drv._r8_dv3_row(p, seed=1)
    assert list(row.keys()) == list(drv._ROW_KEYS)
    assert row["estimator_label"] == "ols_exploratory"  # passthrough
    assert row["p_wbt_webb"] is None and row["p_wbt_rademacher"] is None
    firms = row["firms_in_sample"].split(",")
    assert firms == sorted(firms)
    assert set(firms) == {"apple", "meta"}


def test_h2_companion_gee_fallback_note(monkeypatch):
    """Fix 2 (review Minor): the H2 companion's variant-B gee branch appends
    the same gee_fallback note as the headline branch -- mirror of
    test_fit_model_gee_retry_surfaces_as_notes_fallback_flag on the companion
    row's notes."""
    p = ts.toy_panel(seed=5, beta_iv2=0.02)
    real_fit_model = ts.fit_model

    def fake_fit_model(design, estimator):
        f = real_fit_model(design, estimator)
        if estimator == "gee":
            f = dataclasses.replace(f, fallback="independence working correlation")
        return f

    monkeypatch.setattr(ts, "fit_model", fake_fit_model)
    row, _, _, comp = drv._run_cell(p, "dv1", "iv2", "re", "B", "bigtech",
                                    199, 199, 1, run_id="x")
    assert comp is not None
    assert "gee_fallback: independence working correlation" in comp["notes"]
    assert "gee_fallback: independence working correlation" in row["notes"]


# --- Task 11: Rungs R10-R15 (Majors 2, 6, 9, 10-sensitivity) ---------------


def test_mask_confirmed_zero_nans_exactly_snap_alibaba_iv_cells():
    """Step 1(a): mask_confirmed_zero NaNs exactly the snap/alibaba iv cells
    and nothing else -- every other firm's iv1/iv2/iv2_staffed/iv3, and every
    firm's other columns, are untouched."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p_before = p.copy(deep=True)
    masked = drv.mask_confirmed_zero(p)
    pd.testing.assert_frame_equal(p, p_before)  # input never mutated

    iv_cols = ("iv1_ie_receipts", "iv2_receipts_over_gnistar",
              "iv2_staffed_over_gnistar", "iv3_ie_employment")
    zero_rows = masked["firm_id"].isin(("snap", "alibaba"))
    for col in iv_cols:
        assert masked.loc[zero_rows, col].isna().all()
        assert masked.loc[~zero_rows, col].equals(p.loc[~zero_rows, col])

    other_cols = [c for c in p.columns if c not in iv_cols]
    pd.testing.assert_frame_equal(masked[other_cols], p[other_cols])


def test_add_trend_columns_year_index_and_orthogonal_residual():
    """Step 1(b): year_index spans 0-7; ctl2_resid_budget is orthogonal to
    year (abs(corr) < 1e-8, OLS orthogonality on the 8-point fit)."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p_before = p.copy(deep=True)
    out = drv.add_trend_columns(p)
    pd.testing.assert_frame_equal(p, p_before)  # input never mutated

    assert out["year_index"].min() == 0.0
    assert out["year_index"].max() == 7.0
    assert (out["year_index"] == out["year"].astype(float) - 2018.0).all()

    corr = out["ctl2_resid_budget"].corr(out["year_index"])
    assert abs(corr) < 1e-8
    # mean residual ~0 (OLS intercept guarantee on the 8-point fit)
    agg = out[["year", "ctl2_resid_budget"]].drop_duplicates()
    assert abs(agg["ctl2_resid_budget"].mean()) < 1e-8


def test_run_r15_common_sample_equal_nobs_with_ctl1_nan_injected():
    """Step 1(e): run_r15's four cells (A, Actl1, Actl2, B) all fit on the
    same common non-missing sample. Injecting a single ctl1 NaN into an
    otherwise-complete bigtech row must reduce ALL FOUR cells' nobs by
    exactly one (the pre-mask excludes that row uniformly), not raise, and
    not create any nobs mismatch."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    full_common = p[p["sample"].eq("bigtech") & p["ctl1_global_size"].notna()
                    & p["iv2_receipts_over_gnistar"].notna()
                    & p["ctl2_dpc_budget"].notna()
                    & p["ctl5_dpc_lsa_flag"].notna()]
    n_before = len(full_common)

    victim = p.index[(p["firm_id"] == "alphabet") & (p["year"] == 2020)]
    p.loc[victim, "ctl1_global_size"] = np.nan

    rows, comps = drv.run_r15(p, "dv1", reps_p=199, reps_ci=199, seed=1)
    assert len(rows) == 4
    nobs = {r["nobs"] for r in rows}
    assert len(nobs) == 1
    assert nobs == {n_before - 1}
    assert {r["run_id"] for r in rows} == {
        "r15.dv1.iv2.pooled.A_commonsample",
        "r15.dv1.iv2.pooled.Actl1_commonsample",
        "r15.dv1.iv2.pooled.Actl2_commonsample",
        "r15.dv1.iv2.pooled.B_commonsample",
    }
    # only the B cell (variant B) carries an H2 companion row
    assert len(comps) == 1
    assert comps[0]["run_id"] == "r15.dv1.iv2.pooled.B_commonsample"


def test_run_r15_raises_on_nobs_mismatch(monkeypatch):
    """Fail-loud unit proof: if the four cells somehow disagreed on nobs
    (a hypothetical masking/design regression), run_r15 must raise
    DesignConstraintError rather than silently ship a broken decomposition."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)

    call_count = {"n": 0}
    real_run_cell_safe = drv._run_cell_safe

    def fake_run_cell_safe(*args, **kwargs):
        row, fit, ci, comp = real_run_cell_safe(*args, **kwargs)
        call_count["n"] += 1
        if call_count["n"] == 2:  # perturb exactly one of the four cells
            row = dict(row)
            row["nobs"] = row["nobs"] - 1
        return row, fit, ci, comp

    monkeypatch.setattr(drv, "_run_cell_safe", fake_run_cell_safe)
    with pytest.raises(ts.DesignConstraintError, match="R15 sample-equality guard"):
        drv.run_r15(p, "dv1", reps_p=199, reps_ci=199, seed=1)


def test_r10_masks_snap_alibaba_out_of_the_pooled_a_estimation_sample():
    """R10 reverts snap/alibaba's iv2 to NaN, so the pooled-A design built on
    the masked panel must listwise-drop both firms entirely (their iv2_pp is
    NaN in every year) -- proving the masking actually reaches build_design,
    not just the panel copy."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    masked = drv.mask_confirmed_zero(p)
    row, fit, _, _ = drv._run_cell_safe(masked, "dv1", "iv2", "pooled", "A", "bigtech",
                                        199, 199, 1, run_id="r10.dv1.iv2.pooled.A")
    firms = set(fit.design.cluster.unique())
    assert "snap" not in firms and "alibaba" not in firms
    # the unmasked panel's pooled-A cell, by contrast, retains both
    row_primary, fit_primary, _, _ = drv._run_cell_safe(p, "dv1", "iv2", "pooled", "A", "bigtech",
                                                        199, 199, 1, run_id="primary.dv1.iv2.pooled.A")
    firms_primary = set(fit_primary.design.cluster.unique())
    assert {"snap", "alibaba"}.issubset(firms_primary)


def test_r13_r14_r15_and_r10_r11_r12_run_ids_present(tmp_path):
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p["iv2_gdp"] = p["iv2_receipts_over_gnistar"] * 0.8
    p.loc[(p.firm_id == "meta") & (p.year == 2020), "dv3_proc_days"] = 500.0
    p.loc[(p.firm_id == "apple") & (p.year == 2021), "dv3_proc_days"] = 900.0
    rows, comp, _ = drv.run_robustness(p, guo_public_path=_guo_fixture(tmp_path),
                                       reps_p=199, reps_ci=199, seed=1)
    ids = {r["run_id"] for r in rows}

    for dv in ("dv1", "dv2"):
        for spec in ("pooled", "fe"):
            assert f"r10.{dv}.iv2.{spec}.A" in ids
        assert f"r11.{dv}.iv2.pooled.B_yearindex" in ids
        assert f"r12.{dv}.iv2.pooled.B_ctl2resid" in ids
        for spec, variant in (("pooled", "A"), ("pooled", "B"), ("fe", "A")):
            assert f"r13.{dv}.iv2_staffed.{spec}.{variant}" in ids
        for spec in ("pooled", "fe"):
            assert f"r14.{dv}.iv2.{spec}.A_exallholding" in ids
        for suffix in ("A", "Actl1", "Actl2", "B"):
            assert f"r15.{dv}.iv2.pooled.{suffix}_commonsample" in ids

    # R11/R12 never emit an H2 companion row (companion=False)
    comp_ids = {c["run_id"] for c in comp}
    assert not any(rid.startswith("r11.") or rid.startswith("r12.") for rid in comp_ids)
    # R13's pooled-B and R15's B_commonsample cells DO emit one (normal ctl2)
    assert "r13.dv1.iv2_staffed.pooled.B" in comp_ids
    assert "r15.dv1.iv2.pooled.B_commonsample" in comp_ids


def test_r14_drops_all_holding_firms():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    row, fit, _, _ = drv._run_cell_safe(p, "dv1", "iv2", "pooled", "A", "bigtech",
                                        199, 199, 1,
                                        run_id="r14.dv1.iv2.pooled.A_exallholding",
                                        notes=ts.CAVEATS["apple_scope"],
                                        drop_firms=drv.ALL_HOLDING_FIRMS)
    assert "apple" not in set(fit.design.cluster.unique())
    assert row["notes"] == ts.CAVEATS["apple_scope"]


def test_r11_r12_companion_false_suppresses_companion_and_notes_stamped():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    trended = drv.add_trend_columns(p)
    row, _, _, comp = drv._run_cell_safe(trended, "dv1", "iv2", "pooled", "B", "bigtech",
                                         199, 199, 1,
                                         run_id="r11.dv1.iv2.pooled.B_yearindex",
                                         notes="trend-falsification rung: capacity column "
                                               "replaced (Major 2); compare loglik vs matched "
                                               "pooled-B fit",
                                         ctl2_col="year_index", companion=False)
    assert comp is None
    assert "trend-falsification rung" in row["notes"]


def test_run_cell_companion_false_suppresses_on_not_estimable_path():
    """companion=False must suppress the companion row on BOTH the estimable
    and not_estimable branches of _run_cell_safe."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p["ctl5_dpc_lsa_flag"] = p["iv2_receipts_over_gnistar"] * 100.0  # singular rig
    row, fit, ci, comp = drv._run_cell_safe(p, "dv1", "iv2", "pooled", "B", "bigtech",
                                            199, 199, 1, run_id="x", companion=False)
    assert fit is None and str(row["notes"]).startswith("not_estimable")
    assert comp is None


def test_loglik_populated_on_ppml_row():
    p = ts.toy_panel(seed=5, beta_iv2=0.02)
    row_ppml, _, _, _ = drv._run_cell(p, "dv1", "iv2", "pooled", "A", "bigtech",
                                      199, 199, 1, run_id="x")
    assert row_ppml["loglik"] is not None and np.isfinite(row_ppml["loglik"])


def test_run_cell_loglik_none_when_result_object_lacks_llf(monkeypatch):
    """Task 11 (Major 2): loglik is computed as
    `getattr(fit.result, "llf", None)` -- an estimator whose result object
    doesn't expose `llf` degrades to None rather than raising AttributeError.
    Every estimator statsmodels gives us today happens to expose llf, so this
    exercises the fallback directly rather than relying on one not existing."""
    p = ts.toy_panel(seed=5, beta_iv2=0.02)
    real_fit_model = ts.fit_model

    def fake_fit_model(design, estimator):
        f = real_fit_model(design, estimator)
        return dataclasses.replace(f, result=SimpleNamespace())  # no .llf attribute

    monkeypatch.setattr(ts, "fit_model", fake_fit_model)
    row, _, _, _ = drv._run_cell(p, "dv1", "iv2", "pooled", "A", "bigtech",
                                 199, 199, 1, run_id="x")
    assert row["loglik"] is None


def test_row_keys_loglik_position():
    keys = drv._ROW_KEYS
    idx = keys.index("wcb_support")
    assert keys[idx + 1] == "loglik"
    assert keys.index("loglik") < keys.index("firms_in_sample")


# --- Task 12: R16/R17 lag/lead, R18 placebo, R19 X-Corp, R20 LOFO, R21
# adoption-year, R22 raw-EUR log1p -------------------------------------------


def test_r16_r17_run_ids_present_with_expected_notes(tmp_path):
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p["iv2_gdp"] = p["iv2_receipts_over_gnistar"] * 0.8  # R3 source column
    rows, _, _ = drv.run_robustness(p, guo_public_path=_guo_fixture(tmp_path),
                                    reps_p=199, reps_ci=199, seed=1)
    df = pd.DataFrame(rows)
    for dv in ("dv1", "dv2"):
        for iv in ("iv4_lag1", "iv5_lag1"):
            for spec in ("pooled", "fe"):
                run_id = f"r16.{dv}.{iv}.{spec}.A"
                row = df[df["run_id"] == run_id].iloc[0]
                assert "lagged lobbying (t-1)" in row["notes"]
                assert "Major 12 / D7" in row["notes"]
        for iv in ("iv4_lead1", "iv5_lead1"):
            for spec in ("pooled", "fe"):
                run_id = f"r17.{dv}.{iv}.{spec}.A"
                row = df[df["run_id"] == run_id].iloc[0]
                assert "reverse causation" in row["notes"]
                assert "Major 12 / D7" in row["notes"]


def test_r19_run_ids_drop_xcorp_and_carry_note(tmp_path):
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p["iv2_gdp"] = p["iv2_receipts_over_gnistar"] * 0.8  # R3 source column
    rows, _, _ = drv.run_robustness(p, guo_public_path=_guo_fixture(tmp_path),
                                    reps_p=199, reps_ci=199, seed=1)
    df = pd.DataFrame(rows)
    for dv in ("dv1", "dv2"):
        for iv in ("iv2", "log_iv1"):
            for spec in ("pooled", "fe"):
                run_id = f"r19.{dv}.{iv}.{spec}.A_exxcorp"
                row = df[df["run_id"] == run_id].iloc[0]
                assert "X-Corp post-Musk exclusion" in row["notes"]
                assert "mirror of R4" in row["notes"]
    # a directly-built fit on the same rig proves xcorp is actually excluded
    row, fit, _, _ = drv._run_cell_safe(p, "dv1", "iv2", "pooled", "A", "bigtech",
                                        199, 199, 1,
                                        run_id="r19.dv1.iv2.pooled.A_exxcorp",
                                        drop_firms=("xcorp",))
    assert "xcorp" not in set(fit.design.cluster.unique())


def test_not_estimable_exc_covers_zerodivisionerror_from_single_cluster_fit():
    """Regression test surfaced while writing R20's test rig: dropping a firm
    can shrink a cell's retained-cluster count to 1, at which point
    statsmodels' cluster-robust small-sample correction (n_groups /
    (n_groups - 1)) divides by zero -- a real ZeroDivisionError, not a
    hand-waved mock. Before this task, NOT_ESTIMABLE_EXC did not include
    ZeroDivisionError, so this would have crashed the driver uncaught rather
    than reporting a not_estimable row -- exactly the failure mode R20's
    per-iv, per-firm LOFO ladder is newly exposed to (a genuinely new small-N
    combinatorial surface: no prior rung iterated fe-A attrition across every
    PRIMARY_IVS member with per-firm dropping)."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    keep_firms = {"meta", "bytedance", "microsoft", "xcorp"}
    zero_mask = p["sample"].eq("bigtech") & ~p["firm_id"].isin(keep_firms)
    p.loc[zero_mask, "dv2_fine_amount"] = 0.0
    p.loc[zero_mask, "dv1_enf_count"] = 0
    # meta/xcorp are left at their natural (all-zero at this seed) draw, so
    # only bytedance/microsoft retain for dv2 x iv2 fe-A -- dropping either
    # one leaves a single-cluster (n_groups=1) design.
    row, fit, ci, comp = drv._run_cell_safe(p, "dv2", "iv2", "fe", "A", "bigtech",
                                            199, 199, 1, run_id="x",
                                            drop_firms=("bytedance",))
    assert fit is None
    assert row["notes"].startswith("not_estimable: ZeroDivisionError")


def test_r20_run_ids_enumerate_four_drops_per_cell(tmp_path):
    """Step 1(e): rig exactly 4 of the 13 bigtech firms with a nonzero dv2 (in
    some year) so the dv2 fe-A all-zero-firm attrition retains EXACTLY 4 firms
    for every one of PRIMARY_IVS's cells (attrition depends only on dv2/cluster,
    not on iv -- confirmed by _drop_allzero_firms's own implementation -- and
    the toy panel fixture has no per-iv missingness, so every iv sees the
    identical row-set and hence the identical retained-firm set)."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p["iv2_gdp"] = p["iv2_receipts_over_gnistar"] * 0.8  # R3 source column
    keep_firms = {"meta", "bytedance", "microsoft", "xcorp"}
    zero_mask = p["sample"].eq("bigtech") & ~p["firm_id"].isin(keep_firms)
    p.loc[zero_mask, "dv2_fine_amount"] = 0.0
    p.loc[zero_mask, "dv1_enf_count"] = 0
    # Ensure EVERY kept firm has at least one nonzero dv2 value deterministically:
    # the toy panel's random Poisson draw can independently zero out a "kept"
    # firm too (at this seed, meta and xcorp both draw all-zero dv1/dv2 across
    # all 8 years by chance), which would silently shrink the retained set
    # below 4 without this override.
    for firm in keep_firms:
        victim = p.index[(p["firm_id"] == firm) & (p["year"] == 2020)]
        p.loc[victim, "dv2_fine_amount"] = 1_000_000.0
        p.loc[victim, "dv1_enf_count"] = 1

    rows, _, _ = drv.run_robustness(p, guo_public_path=_guo_fixture(tmp_path),
                                    reps_p=199, reps_ci=199, seed=1)
    df = pd.DataFrame(rows)
    r20 = df[df["run_id"].str.startswith("r20.")]
    for iv in drv.PRIMARY_IVS:
        cell = r20[r20["run_id"].str.startswith(f"r20.dv2.{iv}.fe.A_drop_")]
        assert len(cell) == 4, f"{iv}: expected 4 drops, got {len(cell)}"
        assert set(cell["run_id"]) == {
            f"r20.dv2.{iv}.fe.A_drop_{f}" for f in keep_firms
        }
        assert (cell["notes"].str.contains(r"leave-one-firm-out \(Mod 13\)")).all()
        assert (cell["notes"].str.contains("is a reportable finding")).all()


def test_r20_reuses_lofo_refits_with_run_id_prefix():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv2", iv="iv2", spec="fe", variant="A", sample="bigtech")
    fit = ts.fit_model(d, "ppml")
    retained = sorted(fit.design.cluster.unique())
    rows = drv.lofo_refits(p, "dv2", "iv2", retained, reps_p=199, reps_ci=199, seed=1,
                           run_id_prefix="r20")
    assert {r["run_id"] for r in rows} == {f"r20.dv2.iv2.fe.A_drop_{f}" for f in retained}
    for r in rows:
        dropped_firm = r["run_id"].rsplit("_drop_", 1)[-1]
        assert f"exclude-{dropped_firm}" in r["notes"]
    # default prefix (Task 9's divergent-cell follow-up) is unchanged: blank notes
    default_rows = drv.lofo_refits(p, "dv1", "iv2", retained, reps_p=199, reps_ci=199, seed=1)
    assert all(r["notes"] == "" for r in default_rows)
    assert all(r["run_id"].startswith("verdictstrat.") for r in default_rows)


def test_r21_not_estimable_when_adoption_panel_absent(tmp_path):
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p["iv2_gdp"] = p["iv2_receipts_over_gnistar"] * 0.8  # R3 source column
    missing_path = tmp_path / "does_not_exist.csv"
    rows, _, _ = drv.run_robustness(p, guo_public_path=_guo_fixture(tmp_path),
                                    reps_p=199, reps_ci=199, seed=1,
                                    adoption_panel_path=str(missing_path))
    df = pd.DataFrame(rows)
    for dv in ("dv1", "dv2"):
        for spec in ("pooled", "fe"):
            run_id = f"r21.{dv}.iv2.{spec}.A_adoptionyear"
            row = df[df["run_id"] == run_id].iloc[0]
            assert row["notes"].startswith("not_estimable")
            assert "adoption panel not generated" in row["notes"]
            assert "--year-basis adoption" in row["notes"]


def test_r21_runs_on_adoption_panel_when_present(tmp_path):
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p["iv2_gdp"] = p["iv2_receipts_over_gnistar"] * 0.8  # R3 source column
    adoption_path = tmp_path / "combined_panel_adoption.csv"
    p.to_csv(adoption_path, index=False)  # any valid panel-shaped CSV suffices
    rows, _, _ = drv.run_robustness(p, guo_public_path=_guo_fixture(tmp_path),
                                    reps_p=199, reps_ci=199, seed=1,
                                    adoption_panel_path=str(adoption_path))
    df = pd.DataFrame(rows)
    for dv in ("dv1", "dv2"):
        for spec in ("pooled", "fe"):
            run_id = f"r21.{dv}.iv2.{spec}.A_adoptionyear"
            row = df[df["run_id"] == run_id].iloc[0]
            assert not str(row["notes"]).startswith("not_estimable")
            assert "DPC decision-adoption year" in row["notes"]


def test_r22_raw_eur_ols_log1p_run_ids_and_estimator(tmp_path):
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p["iv2_gdp"] = p["iv2_receipts_over_gnistar"] * 0.8  # R3 source column
    rows, _, _ = drv.run_robustness(p, guo_public_path=_guo_fixture(tmp_path),
                                    reps_p=199, reps_ci=199, seed=1)
    df = pd.DataFrame(rows)
    for spec in ("pooled", "fe"):
        run_id = f"r22.dv2.iv2.{spec}.A_raweur"
        row = df[df["run_id"] == run_id].iloc[0]
        assert row["estimator"] == "ols_log1p"
        assert "raw-EUR log1p unit-dependence check" in row["notes"]
        assert "Mod 18" in row["notes"]


def test_r18_placebo_rows_estimable_on_toy_panel():
    """On the (unrigged) toy panel, R18's cells ARE estimable -- iv2 has real
    variance across all 4 home-LSA firms (unlike the real production panel,
    where snap/alibaba are register-verified zero), so no descriptive
    fallback fires."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    rows, md = drv._r18_placebo_rows(p, seed=1, reps_p=199, reps_ci=199)
    assert {r["run_id"] for r in rows} == {
        "r18.dv1_home.iv2.pooled", "r18.dv2_home.iv2.pooled"}
    for r in rows:
        assert not str(r["notes"]).startswith("not_estimable")
        assert r["role"] == "exploratory"
    assert md == ""


def test_r18_placebo_rows_not_estimable_triggers_descriptive_fallback(monkeypatch):
    """Step 1(c): a degenerate home-LSA fixture (every firm-year a genuine
    zero -- no home-regulator enforcement events at all) is a real numerical
    failure through the SAME fit_model/score_wcb_pvalue machinery (statsmodels'
    GLM raises ValueError -- 'first guess on the deviance function ... nan' --
    on an all-zero Poisson endog), not a hand-waved mock. Both cells become
    not_estimable rows, and the pre-specified descriptive contrast table
    (spec sec 1) is appended."""
    import collect_home_lsa_dv as hl

    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    degenerate = pd.DataFrame(
        [(f, y, 0, 0.0) for f in hl.HOME_LSA for y in hl.YEARS],
        columns=["firm_id", "year", "dv1_home_count", "dv2_home_eur"],
    )
    monkeypatch.setattr(hl, "build_home_lsa_panel", lambda *a, **k: degenerate)

    rows, md = drv._r18_placebo_rows(p, seed=1, reps_p=199, reps_ci=199)
    assert len(rows) == 2
    assert {r["run_id"] for r in rows} == {
        "r18.dv1_home.iv2.pooled", "r18.dv2_home.iv2.pooled"}
    for r in rows:
        assert str(r["notes"]).startswith("not_estimable")

    assert "R18 pre-specified descriptive fallback" in md
    assert "pre-specified fallback (spec" in md
    assert "placebo not estimable" in md
    assert "sum_dv1_home" in md and "sum_dv2_home" in md and "mean_iv2" in md
    for firm in hl.HOME_LSA:
        assert firm in md


def test_r18_wired_into_run_robustness_extra_md(monkeypatch, tmp_path):
    """The 3rd return value of run_robustness carries R18's fallback markdown
    (when it fires) so main() can append it to the robustness .md file."""
    import collect_home_lsa_dv as hl

    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p["iv2_gdp"] = p["iv2_receipts_over_gnistar"] * 0.8  # R3 source column
    degenerate = pd.DataFrame(
        [(f, y, 0, 0.0) for f in hl.HOME_LSA for y in hl.YEARS],
        columns=["firm_id", "year", "dv1_home_count", "dv2_home_eur"],
    )
    monkeypatch.setattr(hl, "build_home_lsa_panel", lambda *a, **k: degenerate)
    rows, _, extra_md = drv.run_robustness(p, guo_public_path=_guo_fixture(tmp_path),
                                           reps_p=199, reps_ci=199, seed=1)
    ids = {r["run_id"] for r in rows}
    assert "r18.dv1_home.iv2.pooled" in ids and "r18.dv2_home.iv2.pooled" in ids
    assert "R18 pre-specified descriptive fallback" in extra_md


def test_fast_smoke_run_carries_r16_through_r22_run_ids(tmp_path):
    """Extends the --fast smoke test (Task 12 scope item 10): every new rung's
    run_ids surface through main()'s full --fast path, including R21's
    not_estimable fallback (no adoption panel exists at the default path in
    this repo state) and R18's home-LSA placebo (estimable on the toy panel;
    covered separately, with the fallback path, in the tests above)."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p["iv2_gdp"] = p["iv2_receipts_over_gnistar"] * 0.8  # R3 source column
    panel_path = tmp_path / "panel.csv"
    p.to_csv(panel_path, index=False)
    guo_path = _guo_fixture(tmp_path)
    missing_adoption = tmp_path / "no_such_adoption_panel.csv"
    drv.main(["--panel", str(panel_path), "--outdir", str(tmp_path), "--fast",
              "--guo-public", str(guo_path), "--adoption-panel", str(missing_adoption)])
    csv_df = pd.read_csv(tmp_path / "three_spec_results.csv")
    ids = set(csv_df["run_id"])

    for dv in ("dv1", "dv2"):
        for iv in ("iv4_lag1", "iv5_lag1"):
            for spec in ("pooled", "fe"):
                assert f"r16.{dv}.{iv}.{spec}.A" in ids
        for iv in ("iv4_lead1", "iv5_lead1"):
            for spec in ("pooled", "fe"):
                assert f"r17.{dv}.{iv}.{spec}.A" in ids
        for iv in ("iv2", "log_iv1"):
            for spec in ("pooled", "fe"):
                assert f"r19.{dv}.{iv}.{spec}.A_exxcorp" in ids
        for spec in ("pooled", "fe"):
            assert f"r21.{dv}.iv2.{spec}.A_adoptionyear" in ids
    assert "r18.dv1_home.iv2.pooled" in ids and "r18.dv2_home.iv2.pooled" in ids
    for iv in drv.PRIMARY_IVS:
        assert any(rid.startswith(f"r20.dv2.{iv}.fe.A") for rid in ids)
    for spec in ("pooled", "fe"):
        assert f"r22.dv2.iv2.{spec}.A_raweur" in ids

    # R21's not_estimable fallback path is naturally exercised (no adoption
    # panel exists at the path we passed).
    r21_rows = csv_df[csv_df["run_id"].str.startswith("r21.")]
    assert r21_rows["notes"].str.startswith("not_estimable").all()

    rob_md = (tmp_path / "three_spec_robustness.md").read_text()
    assert "R16" in rob_md and "R22" in rob_md


# --- review2 Task 2: R18 CIs, R23 (LSA-9), R24 (dv2_ex65) -------------------


def test_r18_rows_carry_an_80pct_ci():
    """Part A: R18's two rows shipped with blank ci80_lo/ci80_hi because the
    hand-built path never called score_wcb_ci. Both now carry a CI (or, if the
    inversion genuinely fails, the standard 'CI not invertible' stamp) -- never
    a silently blank pair of fields."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    rows, _ = drv._r18_placebo_rows(p, seed=1, reps_p=199, reps_ci=199)
    for r in rows:
        has_ci = r["ci80_lo"] is not None and r["ci80_hi"] is not None
        stamped = "CI not invertible" in str(r["notes"])
        assert has_ci != stamped, f"{r['run_id']}: CI fields and stamp disagree"
        if has_ci:
            assert r["ci80_lo"] < r["ci80_hi"]
        assert "R18 home-LSA placebo" in str(r["notes"])


def test_r18_ci_matches_score_wcb_ci_under_standard_conventions():
    """The CI is the module's own score_wcb_ci recomputed on the SAME design --
    not a re-implementation. Written branch-agnostically: whether the profile
    inverts is a property of the data, and both outcomes must agree with what
    the row reports."""
    import collect_home_lsa_dv as hl

    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    rows, _ = drv._r18_placebo_rows(p, seed=1, reps_p=199, reps_ci=199)
    row = next(r for r in rows if r["run_id"] == "r18.dv1_home.iv2.pooled")

    home = hl.build_home_lsa_panel()
    ie = p.loc[p["sample"] == "bigtech",
               ["firm_id", "year", "iv2_receipts_over_gnistar"]]
    df = home.merge(ie, on=["firm_id", "year"], how="left")
    df["iv2_pp"] = df["iv2_receipts_over_gnistar"] * 100.0
    sub = df[df["iv2_pp"].notna() & df["dv1_home_count"].notna()]
    X = pd.DataFrame({"const": 1.0, "iv2_pp": sub["iv2_pp"].to_numpy()}, index=sub.index)
    d = ts.Design(y=sub["dv1_home_count"].astype(float), X=X, cluster=sub["firm_id"],
                  meta={"dv": "dv1_home", "dv_col": "dv1_home_count", "dv_unit": "count",
                        "iv": "iv2", "iv_col": "iv2_pp", "spec": "pooled", "variant": "A",
                        "sample": "bigtech", "nobs": int(len(sub)),
                        "n_clusters": int(sub["firm_id"].nunique())})
    expected = ts.score_wcb_ci(d, "ppml", "iv2_pp", level=0.80, reps=199, seed=1)
    if expected is None:
        assert row["ci80_lo"] is None and row["ci80_hi"] is None
        assert "CI not invertible" in row["notes"]
    else:
        assert row["ci80_lo"] == pytest.approx(expected[0])
        assert row["ci80_hi"] == pytest.approx(expected[1])


def test_r18_ci_uses_the_grid_ci_conventions(monkeypatch):
    """Pin the conventions the CI call must use: level 0.80, the module default
    Webb weights, `reps_ci` (not reps_p), and the run's own seed."""
    calls = []

    def fake_ci(design, estimator, coef, level=0.80, kind="webb",
                reps=ts.REPS_CI, seed=ts.SEED):
        calls.append({"estimator": estimator, "coef": coef, "level": level,
                      "kind": kind, "reps": reps, "seed": seed})
        return (-1.0, 2.0)

    monkeypatch.setattr(ts, "score_wcb_ci", fake_ci)
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    rows, _ = drv._r18_placebo_rows(p, seed=7, reps_p=199, reps_ci=99)
    assert len(calls) == 2
    for c in calls:
        assert c == {"estimator": "ppml", "coef": "iv2_pp", "level": 0.80,
                     "kind": "webb", "reps": 99, "seed": 7}
    for r in rows:
        assert (r["ci80_lo"], r["ci80_hi"]) == (-1.0, 2.0)


def test_restrict_lsa9_keeps_nine_bigtech_firms_and_drops_controls():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    out = drv.restrict_lsa9(p)
    firms = sorted(out["firm_id"].unique())
    assert len(firms) == drv.N_LSA_FIRMS == 9
    assert not set(firms) & set(drv.NON_LSA_FIRMS)
    # control firms carry ctl5 == 1 in the real panel too, so they must be
    # excluded by the sample filter, not left in by the flag filter
    assert set(out["sample"]) == {"bigtech"}
    assert "boi" not in firms
    assert p.equals(ts.toy_panel(seed=3, beta_iv2=0.02))  # input never mutated


def test_restrict_lsa9_fails_loud_when_partition_changes():
    """A panel whose LSA partition is not 9 firms is a design-constraint
    violation, not a data condition -- it must raise, never silently estimate
    on a differently-sized sample."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p.loc[p["firm_id"] == "pinterest", "ctl5_dpc_lsa_flag"] = 0
    with pytest.raises(ts.DesignConstraintError, match="retained 8 firms"):
        drv.restrict_lsa9(p)


def test_r23_rows_run_on_nine_firms_with_ci_and_rationale():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    rows, comps = drv._r23_lsa9_rows(p, reps_p=199, reps_ci=199, seed=1)
    assert [r["run_id"] for r in rows] == [
        "r23.dv1.iv2.pooled.A_lsa9", "r23.dv2.iv2.pooled.A_lsa9"]
    assert comps == []  # variant A carries no H2 companion row
    for r in rows:
        assert r["spec"] == "pooled" and r["variant"] == "A"
        assert r["estimator"] == "ppml"
        assert r["n_clusters"] == 9
        assert len(str(r["firms_in_sample"]).split(",")) == 9
        assert r["ci80_lo"] is not None and r["ci80_hi"] is not None
        assert "Pooled only by design" in r["notes"]
        assert r["role"] == "exploratory"


def test_r23_excludes_only_the_four_non_lsa_firms():
    """The R23 coefficient must equal a pooled-A fit that drops exactly the 4
    non-IE-LSA firms (and the now-degenerate ctl5) -- i.e. the restriction
    changes the sample and nothing else about the design."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    rows, _ = drv._r23_lsa9_rows(p, reps_p=199, reps_ci=199, seed=1)
    row = rows[0]
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A",
                        sample="bigtech", drop_firms=drv.NON_LSA_FIRMS,
                        omit_ctl5=True)
    fit = ts.fit_model(d, "ppml")
    assert row["coef"] == pytest.approx(float(fit.params["iv2_pp"]))
    assert row["nobs"] == fit.nobs


def test_r23_design_has_no_ctl5_column():
    """ctl5 is the LSA partition itself: on the LSA-9 sample it is constant 1,
    exactly collinear with the intercept. Keeping it would make pooled Spec A
    singular, so the restricted design is constant + iv2 only."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    lsa9 = drv.restrict_lsa9(p)
    assert (lsa9["ctl5_dpc_lsa_flag"] == 1).all()
    d = ts.build_design(lsa9, dv="dv1", iv="iv2", spec="pooled", variant="A",
                        sample="bigtech", omit_ctl5=True)
    assert list(d.X.columns) == ["const", "iv2_pp"]
    # and the un-omitted design really is singular (this is why the flag exists)
    d_bad = ts.build_design(lsa9, dv="dv1", iv="iv2", spec="pooled", variant="A",
                            sample="bigtech")
    assert d_bad.X["ctl5_dpc_lsa_flag"].nunique() == 1
    with pytest.raises(np.linalg.LinAlgError):
        ts.fit_model(d_bad, "ppml")


def test_omit_ctl5_keeps_the_full_sample_design_unchanged_otherwise():
    """The flag only removes ctl5: on the full 13-firm sample, an omit_ctl5
    design is the pooled-A design minus that one column, same rows, same y."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    base = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A",
                           sample="bigtech")
    out = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A",
                          sample="bigtech", omit_ctl5=True)
    assert list(base.X.columns) == ["const", "iv2_pp", "ctl5_dpc_lsa_flag"]
    assert list(out.X.columns) == ["const", "iv2_pp"]
    assert out.y.equals(base.y)
    pd.testing.assert_frame_equal(out.X, base.X.drop(columns=["ctl5_dpc_lsa_flag"]))


def test_omit_ctl5_refused_on_firm_fe():
    """firm-FE carries no controls at all, so the flag would be a silent no-op
    there -- it raises instead."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    with pytest.raises(ts.DesignConstraintError, match="omit_ctl5"):
        ts.build_design(p, dv="dv1", iv="iv2", spec="fe", variant="A",
                        sample="bigtech", omit_ctl5=True)


def test_dv2_ex65_is_a_known_dv_in_eur_millions():
    """ie_three_spec must know dv2_ex65 as a euro DV: same EUR-millions rescale
    and unit stamp as dv2, so R24's coefficient is on the same scale as the
    primary dv2 grid's."""
    assert ts.DV_COLS["dv2_ex65"] == "dv2_ex65"
    assert "dv2_ex65" in ts.EUR_DVS
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv2_ex65", iv="iv2", spec="pooled", variant="A",
                        sample="bigtech")
    assert d.meta["dv_unit"] == "EUR millions"
    raw = p.loc[d.y.index, "dv2_ex65"].astype(float)
    assert np.allclose(d.y.to_numpy(), raw.to_numpy() * 1e-6)


def test_dv2_ex65_rejects_the_raw_eur_bypass():
    """dv2_raw is R22's dv2-only unit-dependence check; asking for it on
    dv2_ex65 is a design-constraint violation, not a data condition."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    with pytest.raises(ts.DesignConstraintError, match="dv2_raw"):
        ts.build_design(p, dv="dv2_ex65", iv="iv2", spec="pooled", variant="A",
                        sample="bigtech", dv2_raw=True)


def test_r24_rows_pooled_and_fe_with_notes():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    rows, comps = drv._r24_ex65_rows(p, reps_p=199, reps_ci=199, seed=1)
    assert [r["run_id"] for r in rows] == [
        "r24.dv2_ex65.iv2.pooled.A", "r24.dv2_ex65.iv2.fe.A"]
    assert comps == []
    for r in rows:
        assert r["dv"] == "dv2_ex65" and r["iv"] == "iv2"
        assert "subject to an EDPB Article 65 binding decision" in r["notes"]
        assert "Ctl6-defined-but-unused" in r["notes"]


def test_r24_note_describes_a_jurisdictional_cut_not_an_uplift():
    """Fix round 1 (review Important-1): the rung excludes decisions SUBJECT TO
    Article 65, which is not the same thing as decisions the EDPB raised. Two of
    the seven (BD 2/2022 EUR 405M, BD 5/2022 EUR 5.5M) were upheld at the DPC's
    own amount and one (BD 2/2023) has an undisclosed draft, so the shipped note
    must say so rather than describe the exclusion as an uplift measure."""
    note = drv.R24_NOTE
    assert "Jurisdictional cut, not an uplift measure" in note
    assert "upheld the DPC's amount unchanged in 2" in note
    assert "BD 2/2022" in note and "BD 5/2022" in note
    assert "undisclosed" in note
    assert "removing more DPC-set value, not less" in note
    # the misdescription this replaced must not come back
    assert "EDPB-corrected" not in note
    assert "instruct" not in note.lower()


def test_r24_legend_carries_the_fe_qualifications():
    """Fix round 1 (review Minor-7): the legend's 'FE is informative here' claim
    must ship with the two qualifications the row notes already carried."""
    legend = ts.ROBUSTNESS_LEGEND
    r24 = legend[legend.index("- R24:"):]
    assert "retention falls 4 -> 3" in r24 and "bytedance" in r24
    assert "G_eff = 4" in r24 and "descriptive only" in r24
    # and the same construct correction as the row note
    assert "jurisdictional" in r24
    assert "upheld the DPC's amount unchanged in 2" in r24
    assert "Article-65-corrected" not in r24


def test_r24_fails_loud_on_a_panel_without_dv2_ex65():
    """A missing dv2_ex65 means the panel is stale relative to this code -- a
    build-order error that must raise, not report not_estimable."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02).drop(columns=["dv2_ex65"])
    with pytest.raises(ts.DesignConstraintError, match="dv2_ex65"):
        drv._r24_ex65_rows(p, reps_p=199, reps_ci=199, seed=1)


def test_fast_smoke_run_carries_r23_and_r24_run_ids(tmp_path):
    """Both new rungs surface through main()'s full --fast path, and neither
    adds an H2 companion row (both are variant A)."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p["iv2_gdp"] = p["iv2_receipts_over_gnistar"] * 0.8  # R3 source column
    panel_path = tmp_path / "panel.csv"
    p.to_csv(panel_path, index=False)
    drv.main(["--panel", str(panel_path), "--outdir", str(tmp_path), "--fast",
              "--guo-public", str(_guo_fixture(tmp_path)),
              "--adoption-panel", str(tmp_path / "no_such_adoption_panel.csv")])
    csv_df = pd.read_csv(tmp_path / "three_spec_results.csv")
    ids = set(csv_df["run_id"])
    for dv in ("dv1", "dv2"):
        assert f"r23.{dv}.iv2.pooled.A_lsa9" in ids
    for spec in ("pooled", "fe"):
        assert f"r24.dv2_ex65.iv2.{spec}.A" in ids
    comp = pd.read_csv(tmp_path / "three_spec_h2_companion.csv")
    assert not comp["run_id"].astype(str).str.startswith(("r23.", "r24.")).any()
    rob_md = (tmp_path / "three_spec_robustness.md").read_text()
    assert "R23" in rob_md and "R24" in rob_md
    assert "## dv2_ex65 x iv2" in rob_md


REAL_PANEL = Path(__file__).resolve().parent.parent / "data" / "ie" / "processed" / "combined_panel.csv"


@pytest.mark.skipif(not REAL_CSV.exists(), reason="real outputs not generated")
def test_real_output_row_count_and_new_rungs():
    """review2 Task 2: the grid grows 188 -> 192 -- 2 R23 + 2 R24 rows, and
    nothing else. The two R18 rows now carry an 80% CI (or the standard
    not-invertible stamp) instead of two blank fields."""
    df = pd.read_csv(REAL_CSV)
    assert len(df) == 192
    assert list(df[df["run_id"].str.startswith("r23.")]["run_id"]) == [
        "r23.dv1.iv2.pooled.A_lsa9", "r23.dv2.iv2.pooled.A_lsa9"]
    assert list(df[df["run_id"].str.startswith("r24.")]["run_id"]) == [
        "r24.dv2_ex65.iv2.pooled.A", "r24.dv2_ex65.iv2.fe.A"]
    for rid in ("r18.dv1_home.iv2.pooled", "r18.dv2_home.iv2.pooled"):
        row = df[df["run_id"] == rid].iloc[0]
        has_ci = pd.notna(row["ci80_lo"]) and pd.notna(row["ci80_hi"])
        assert has_ci != ("CI not invertible" in str(row["notes"]))
        assert has_ci, f"{rid}: CI inverted on the committed grid"
        assert row["ci80_lo"] < row["ci80_hi"]
    # the load-bearing placebo cell: p = 0.0585 with an interval that excludes 0
    dv2_home = df[df["run_id"] == "r18.dv2_home.iv2.pooled"].iloc[0]
    assert dv2_home["ci80_lo"] > 0


@pytest.mark.skipif(not REAL_CSV.exists(), reason="real outputs not generated")
def test_real_r23_and_r24_shapes():
    df = pd.read_csv(REAL_CSV).set_index("run_id")
    for rid in ("r23.dv1.iv2.pooled.A_lsa9", "r23.dv2.iv2.pooled.A_lsa9"):
        row = df.loc[rid]
        assert int(row["n_clusters"]) == 9 and int(row["nobs"]) == 51
        assert row["firms_in_sample"] == (
            "alphabet,apple,bytedance,meta,microsoft,pdd,pinterest,roadget,xcorp")
        assert pd.notna(row["ci80_lo"]) and pd.notna(row["ci80_hi"])
    pooled = df.loc["r24.dv2_ex65.iv2.pooled.A"]
    assert int(pooled["nobs"]) == 79 and int(pooled["n_clusters"]) == 13
    fe = df.loc["r24.dv2_ex65.iv2.fe.A"]
    # bytedance leaves the FE-identifying set: its only non-Article-65 fine
    # (IN-21-9-2, 2025) falls outside the iv2 estimation window, so its
    # dv2_ex65 is all-zero within the sample and it is dropped by attrition.
    assert fe["firms_in_sample"] == "meta,microsoft,xcorp"
    assert int(fe["retained_firms"]) == 3
    assert "FE p descriptive: G_eff < 5" in str(fe["notes"])


@pytest.mark.skipif(not REAL_PANEL.exists(), reason="real panel not built")
def test_real_r23_reproduces_the_confirmatory_coefficient():
    """A finding, pinned: on the real panel the LSA-9 restriction does not move
    the point estimate at all. The 4 non-IE-LSA firms have zero DPC enforcement
    in every year, so the ctl5 dummy separates them perfectly in the full-13
    pooled-A fit (const ~ -23, ctl5 ~ +22) and the iv2 slope is already
    identified off the LSA-9 subsample alone. R23 changes the inference (9
    bootstrap clusters instead of 13), not the coefficient."""
    panel = pd.read_csv(REAL_PANEL)
    for dv in ("dv1", "dv2"):
        full = ts.fit_model(ts.build_design(panel, dv=dv, iv="iv2", spec="pooled",
                                            variant="A", sample="bigtech"), "ppml")
        lsa9 = ts.fit_model(ts.build_design(drv.restrict_lsa9(panel), dv=dv, iv="iv2",
                                            spec="pooled", variant="A",
                                            sample="bigtech", omit_ctl5=True), "ppml")
        assert float(lsa9.params["iv2_pp"]) == pytest.approx(
            float(full.params["iv2_pp"]), abs=1e-12)
        # the separation that causes it
        assert full.params["ctl5_dpc_lsa_flag"] > 20
        assert (panel.loc[(panel["sample"] == "bigtech")
                          & panel["firm_id"].isin(drv.NON_LSA_FIRMS),
                          ts.DV_COLS[dv]].sum() == 0)
