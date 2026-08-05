"""Three-spec analysis module tests. Fixture-driven; real-panel pins live in test_run_three_spec.py."""
import numpy as np
import pandas as pd
import pytest

import ie_three_spec as ts

FIRMS_BT = ["alibaba", "alphabet", "amazon", "apple", "booking", "bytedance", "linkedin_ms",
            "meta", "microsoft", "pinterest", "snap", "xcorp", "zalando"]  # placeholder ids: fixture only
FIRMS_CTL = ["boi", "centric", "viec", "vodafone_ie"]


def test_toy_panel_schema():
    p = ts.toy_panel()
    assert set(["firm_id", "year", "sample", "dv1_enf_count", "dv2_fine_amount",
                "iv2_receipts_over_gnistar", "iv1_ie_receipts", "iv3_ie_employment",
                "iv4_lobby_activity", "iv5_lobby_reach", "wedge_rev_per_emp",
                "ctl1_global_size", "ctl2_dpc_budget", "ctl2_dpc_headcount",
                "ctl3_oss_share", "ctl5_dpc_lsa_flag"]).issubset(p.columns)
    assert p.groupby("firm_id").size().nunique() == 1  # balanced


def test_build_design_pooled_A_bigtech_columns():
    d = ts.build_design(ts.toy_panel(), dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    assert list(d.X.columns) == ["const", "iv2_pp", "ctl5_dpc_lsa_flag"]
    assert d.meta["dv_col"] == "dv1_enf_count"
    assert (d.cluster.isin(FIRMS_BT + FIRMS_CTL)).all()


def test_build_design_pooled_B_bigtech_adds_ctl1_ctl2():
    d = ts.build_design(ts.toy_panel(), dv="dv1", iv="iv2", spec="pooled", variant="B", sample="bigtech")
    assert list(d.X.columns) == ["const", "iv2_pp", "ctl5_dpc_lsa_flag", "log_ctl1", "log_ctl2_budget"]


def test_dv2_enters_in_millions():
    """DV2 rescale (spec section 4, 2026-07-05): dv2 enters every design in EUR
    millions (dv2_fine_amount * 1e-6), row-for-row against the panel's raw column;
    dv1 is untouched; meta carries the unit for both DVs."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    d2 = ts.build_design(p, dv="dv2", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    expected = p.loc[d2.y.index, "dv2_fine_amount"] * 1e-6
    pd.testing.assert_series_equal(d2.y, expected, check_names=False)
    assert d2.meta["dv_unit"] == "EUR millions"

    d1 = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    expected1 = p.loc[d1.y.index, "dv1_enf_count"]
    pd.testing.assert_series_equal(d1.y, expected1, check_names=False)
    assert d1.meta["dv_unit"] == "count"


def test_ppml_scale_invariance(monkeypatch):
    """DV2 rescale estimand-neutrality regression (spec section 4): PPML slope
    coefficients and the studentized score-WCB statistic are exactly invariant
    to y-scaling. Build the SAME design at raw-EUR scale (temporarily disabling
    the dv2 transform) and at the committed EUR-millions scale, on a toy panel
    where dv2 is estimable at both scales, and assert they agree."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    d_millions = ts.build_design(p, dv="dv2", iv="iv2", spec="pooled", variant="A", sample="bigtech")

    monkeypatch.setitem(ts.DV_TRANSFORMS, "dv2", None)
    d_raw = ts.build_design(p, dv="dv2", iv="iv2", spec="pooled", variant="A", sample="bigtech")

    f_millions = ts.fit_model(d_millions, "ppml")
    f_raw = ts.fit_model(d_raw, "ppml")
    assert f_millions.params["iv2_pp"] == pytest.approx(f_raw.params["iv2_pp"], rel=1e-8)

    p_millions = ts.score_wcb_pvalue(d_millions, "ppml", "iv2_pp", kind="webb", reps=499, seed=7)
    p_raw = ts.score_wcb_pvalue(d_raw, "ppml", "iv2_pp", kind="webb", reps=499, seed=7)
    assert p_millions == p_raw


def test_write_markdown_tables_states_dv2_unit(tmp_path):
    """The DV2-EUR-millions boilerplate sentence must appear in every rendered
    table (primary + robustness share this formatter)."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv2", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    f = ts.fit_model(d, "ppml")
    row = ts.result_row(f, p_webb=0.04, p_rademacher=0.05, ci80=None,
                        reps=9999, seed=20260704, run_id="primary.dv2.iv2.pooled.A")
    md_p = tmp_path / "t.md"
    ts.write_markdown_tables([row], md_p, title="T")
    text = md_p.read_text()
    assert "EUR millions" in text


def test_build_design_fe_has_firm_and_year_dummies_no_ctl():
    d = ts.build_design(ts.toy_panel(), dv="dv1", iv="iv2", spec="fe", variant="A", sample="bigtech")
    assert any(c.startswith("firm_") for c in d.X.columns)
    assert any(c.startswith("year_") for c in d.X.columns)
    assert "log_ctl2_budget" not in d.X.columns and "ctl5_dpc_lsa_flag" not in d.X.columns


def test_guard_fe_variant_B_refuses():
    with pytest.raises(ts.DesignConstraintError):
        ts.build_design(ts.toy_panel(), dv="dv1", iv="iv2", spec="fe", variant="B", sample="bigtech")


def test_guard_year_fe_variant_B_refuses():
    with pytest.raises(ts.DesignConstraintError):
        ts.build_design(ts.toy_panel(), dv="dv1", iv="iv2", spec="pooled", variant="B",
                        sample="bigtech", year_fe=True)


def test_year_fe_pooled_A_adds_year_dummies():
    d = ts.build_design(ts.toy_panel(), dv="dv1", iv="iv2", spec="pooled", variant="A",
                        sample="bigtech", year_fe=True)
    assert any(c.startswith("year_") for c in d.X.columns)
    assert "ctl5_dpc_lsa_flag" in d.X.columns  # pooled-A controls still present alongside year FE


def test_guard_combined_B_uses_ctl3_not_ctl1():
    d = ts.build_design(ts.toy_panel(), dv="dv1", iv="iv2", spec="pooled", variant="B", sample="combined")
    assert "ctl3_oss_share" in d.X.columns and "log_ctl1" not in d.X.columns


def test_guard_ctl3_on_bigtech_refuses():
    # variant="A" so only ctl3 is forced in and guard (iii) itself fires
    with pytest.raises(ts.DesignConstraintError):
        ts.build_design(ts.toy_panel(), dv="dv1", iv="iv2", spec="pooled", variant="A",
                        sample="bigtech", ctl2_col="ctl2_dpc_budget", force_ctl3=True)


def test_guard_ctl1_ctl3_never_coenter():
    with pytest.raises(ts.DesignConstraintError):
        ts.build_design(ts.toy_panel(), dv="dv1", iv="iv2", spec="pooled", variant="B",
                        sample="bigtech", force_ctl3=True)  # B derives ctl1; forced ctl3 -> co-enter fires first


def test_guard_ctl1_in_combined_refuses():
    with pytest.raises(ts.DesignConstraintError):
        ts.build_design(ts.toy_panel(), dv="dv1", iv="iv2", spec="pooled", variant="A",
                        sample="combined", force_ctl1=True)


def test_guard_fe_rejects_any_control():
    with pytest.raises(ts.DesignConstraintError):
        ts.build_design(ts.toy_panel(), dv="dv1", iv="iv2", spec="fe", variant="A",
                        sample="bigtech", force_ctl3=True)


def test_sample_typo_raises():
    with pytest.raises(ValueError):
        ts.build_design(ts.toy_panel(), dv="dv1", iv="iv2", spec="pooled", variant="A", sample="Bigtech")


def test_re_columns_match_pooled():
    p = ts.toy_panel()
    d_re = ts.build_design(p, dv="dv1", iv="iv2", spec="re", variant="B", sample="bigtech")
    d_po = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="B", sample="bigtech")
    assert list(d_re.X.columns) == list(d_po.X.columns)


def test_listwise_deletion_and_meta_counts():
    p = ts.toy_panel()
    p.loc[p["year"] == 2025, "iv2_receipts_over_gnistar"] = np.nan  # mimic CSO hole
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    assert d.meta["nobs"] == len(d.y) and (d.X.index == d.y.index).all()
    assert 2025 not in set(p.loc[d.y.index, "year"])


def test_dummies_built_after_listwise_deletion_no_empty_year_column():
    """0a: firm/year dummies must be constructed on the POST-listwise-deletion
    estimation sample. A year with zero surviving rows (e.g. iv2 all-NaN, as on
    the real panel's 2025 rows — entry 49) must not leave an all-zero dummy
    column: pre-fix, that column was built from the full unfiltered panel and
    left a degenerate all-zero column among the survivors, singular for PPML
    under a pooled+year_fe design (the real R7 rung)."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p.loc[p["year"] == 2025, "iv2_receipts_over_gnistar"] = np.nan

    d_fe = ts.build_design(p, dv="dv1", iv="iv2", spec="fe", variant="A", sample="bigtech")
    assert "year_2025" not in d_fe.X.columns

    d_yfe = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A",
                            sample="bigtech", year_fe=True)
    assert "year_2025" not in d_yfe.X.columns
    f = ts.fit_model(d_yfe, "ppml")  # must not raise LinAlgError (singular pre-fix)
    assert np.isfinite(f.params).all() and np.isfinite(f.bse).all()


def test_ppml_recovers_beta_on_synthetic():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)  # per pp of GNI*
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    f = ts.fit_model(d, "ppml")
    assert f.estimator == "ppml" and f.nobs == d.meta["nobs"]
    assert abs(f.params["iv2_pp"] - 0.02) < 0.01


def test_fe_ppml_drops_allzero_firms_and_reports():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p.loc[p["firm_id"] == "snap", "dv1_enf_count"] = 0
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="fe", variant="A", sample="bigtech")
    f = ts.fit_model(d, "ppml")
    assert "snap" in f.dropped_allzero
    assert f.retained_firms == 13 - len(f.dropped_allzero)
    assert not any(c == "firm_snap" for c in f.params.index)


def test_fe_ols_log1p_retains_allzero_firms():
    """CRITICAL 1: FE OLS log(1+y) must NOT drop all-zero firms (the R1 FE
    coefficient's sign flips if it does — a trimmed-fit coefficient must never
    ship paired with an untrimmed-design p-value). ppml attrition is untouched
    (see test_fe_ppml_drops_allzero_firms_and_reports)."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p.loc[p["firm_id"] == "snap", "dv1_enf_count"] = 0
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="fe", variant="A", sample="bigtech")
    f = ts.fit_model(d, "ols_log1p")
    assert f.retained_firms == d.meta["n_clusters"]
    assert f.dropped_allzero == []


def test_ctl3_combined_B_cohort_fill_retains_non_enforced_rows():
    """IMPORTANT 2: ctl3 is NaN in every non-enforced firm-year on the real
    panel. Raw entry listwise-selects the combined-B sample on the DV; the
    cohort-contrast fill (spec section 4) must keep non-enforced rows and
    every observed ctl3 value is unchanged (it already equals its cohort
    value), so ctl5 keeps its cross-firm variation instead of degenerating
    toward the enforced-only subsample."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    # Mimic the real panel: ctl3 observed ONLY where dv1 > 0 (entry 49.2).
    p["ctl3_oss_share"] = np.where(p["dv1_enf_count"] > 0,
                                   np.where(p["sample"] == "bigtech", 1.0, 0.0), np.nan)
    p_before = p.copy(deep=True)
    enforced_n = int((p["dv1_enf_count"] > 0).sum())

    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="B", sample="combined")

    pd.testing.assert_frame_equal(p, p_before)  # input panel never mutated
    assert d.meta["nobs"] > enforced_n
    assert d.X["ctl5_dpc_lsa_flag"].nunique() > 1


def test_ctl3_combined_B_cohort_fill_when_control_ctl3_all_nan():
    """Mod 25 regression: assemble_ie_control_panel.py no longer imputes
    ctl3_oss_share = 0.0 for controls (deleted; controls now carry NaN
    unconditionally, symmetric with Big Tech's non-enforced rows -- see
    scripts/assemble_ie_control_panel.py and
    tests/test_assemble_ie_control_panel.py::test_ctl3_symmetric_nan).

    This proves the cohort_fill path in build_design (spec sect 4, entry
    49.2) is unaffected by that deletion: cohort_fill maps from the `sample`
    column, not from any observed ctl3 value, so an all-NaN control ctl3
    fills to the exact same cohort constant (0.0) that the old imputation
    produced -- the combined-B contrast (and ctl5's cross-firm variation)
    is unchanged, and no row is dropped on ctl3's account alone."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    assert p.loc[p["sample"] == "control", "ctl3_oss_share"].isna().all(), (
        "toy_panel fixture should mirror the real post-Mod-25 control state "
        "(all-NaN, no 0.0 imputation) -- update the fixture if this fails"
    )
    p_before = p.copy(deep=True)

    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="B", sample="combined")

    pd.testing.assert_frame_equal(p, p_before)  # input panel never mutated
    assert "ctl3_oss_share" in d.X.columns
    ctl_idx = p.index[p["sample"] == "control"].intersection(d.X.index)
    bt_idx = p.index[p["sample"] == "bigtech"].intersection(d.X.index)
    assert not ctl_idx.empty and not bt_idx.empty
    assert (d.X.loc[ctl_idx, "ctl3_oss_share"] == 0.0).all(), (
        "control rows should cohort-fill to 0.0 even though the source is NaN"
    )
    assert (d.X.loc[bt_idx, "ctl3_oss_share"] == 1.0).all()
    assert d.meta["nobs"] == len(p)  # nothing listwise-dropped on ctl3 alone
    assert d.X["ctl5_dpc_lsa_flag"].nunique() > 1


def test_ols_log1p_and_negbin_and_gee_run():
    p = ts.toy_panel(seed=5, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    for est in ("ols_log1p", "negbin"):
        f = ts.fit_model(d, est)
        assert np.isfinite(f.params["iv2_pp"]) and np.isfinite(f.bse["iv2_pp"])
    d_re = ts.build_design(p, dv="dv1", iv="iv2", spec="re", variant="A", sample="bigtech")
    f = ts.fit_model(d_re, "gee")
    assert f.estimator == "gee" and np.isfinite(f.bse["iv2_pp"])  # bias_reduced sandwich


def test_gee_refused_for_fe_and_ppml_refused_nothing():
    p = ts.toy_panel(seed=5)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="fe", variant="A", sample="bigtech")
    with pytest.raises(ts.DesignConstraintError):
        ts.fit_model(d, "gee")  # RE estimator only for spec == "re"


def test_fit_preserves_declared_columns():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    f = ts.fit_model(d, "ppml")
    assert list(f.params.index) == list(d.X.columns)


def test_re_spec_requires_gee():
    p = ts.toy_panel(seed=5)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="re", variant="A", sample="bigtech")
    with pytest.raises(ts.DesignConstraintError):
        ts.fit_model(d, "ppml")


def test_weights_shapes_and_values():
    w_r = ts.draw_weights(13, 100, "rademacher", seed=1)
    w_w = ts.draw_weights(13, 100, "webb", seed=1)
    assert w_r.shape == (100, 13) and set(np.unique(w_r)) <= {-1.0, 1.0}
    assert w_w.shape == (100, 13)
    assert set(np.round(np.unique(np.abs(w_w)), 6)) <= {round(np.sqrt(0.5), 6), 1.0, round(np.sqrt(1.5), 6)}


def test_score_wcb_detects_strong_effect_and_respects_null():
    p_alt = ts.toy_panel(seed=11, beta_iv2=0.05)
    d_alt = ts.build_design(p_alt, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    p_null = ts.toy_panel(seed=11, beta_iv2=0.0)
    d_null = ts.build_design(p_null, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    pv_alt = ts.score_wcb_pvalue(d_alt, "ppml", "iv2_pp", kind="webb", reps=999, seed=42)
    pv_null = ts.score_wcb_pvalue(d_null, "ppml", "iv2_pp", kind="webb", reps=999, seed=42)
    assert pv_alt < 0.05
    assert pv_null > 0.10


def test_score_wcb_deterministic():
    p = ts.toy_panel(seed=11, beta_iv2=0.05)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    a = ts.score_wcb_pvalue(d, "ppml", "iv2_pp", reps=499, seed=7)
    b = ts.score_wcb_pvalue(d, "ppml", "iv2_pp", reps=499, seed=7)
    assert a == b


def test_score_wcb_ci_brackets_estimate_and_inverts_p():
    p = ts.toy_panel(seed=11, beta_iv2=0.05)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    f = ts.fit_model(d, "ppml")
    lo, hi = ts.score_wcb_ci(d, "ppml", "iv2_pp", level=0.80, reps=499, seed=7)
    assert lo < f.params["iv2_pp"] < hi
    for endpoint in (lo, hi):
        pv = ts.score_wcb_pvalue(d, "ppml", "iv2_pp", b0=endpoint, reps=499, seed=7)
        assert abs(pv - 0.20) < 0.06  # inversion tolerance at 499 reps


def test_effective_clusters_counts_nonzero_scores():
    S_g = np.array([[5.4, 0.1], [1.7, 0.2], [1e-12, 1e-12], [0.8, 0.3]])
    assert ts.effective_clusters(S_g) == 3


def test_effective_clusters_all_below_tol_is_zero():
    S_g = np.zeros((5, 2))
    assert ts.effective_clusters(S_g) == 0


def test_nan_tstar_excluded_not_counted(monkeypatch):
    """A NaN t* draw must reduce the denominator, not count as non-exceedance (Major 4)."""
    panel = ts.toy_panel(seed=3)
    d = ts.build_design(panel, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    real_t = ts._t_stats
    def poisoned(S_g, bread, j, weights):
        out = real_t(S_g, bread, j, weights)
        if len(out) > 1:
            out[::7] = np.nan  # poison ~14% of draws
        return out
    monkeypatch.setattr(ts, "_t_stats", poisoned)
    p, diag = ts.score_wcb_pvalue(d, "ppml", d.meta["iv_col"], reps=499, diagnostics=True)
    assert diag["invalid_draws"] > 0
    assert 0 < p <= 1


def test_score_wcb_pvalue_diagnostics_false_is_default_and_returns_float():
    """Backward compatibility: every existing call site omits `diagnostics` and
    must keep getting a plain float back (Major 4 interface contract)."""
    p = ts.toy_panel(seed=11, beta_iv2=0.05)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    out = ts.score_wcb_pvalue(d, "ppml", "iv2_pp", reps=199, seed=7)
    assert isinstance(out, float)


def test_score_wcb_pvalue_diagnostics_true_returns_expected_keys():
    p = ts.toy_panel(seed=11, beta_iv2=0.05)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    out, diag = ts.score_wcb_pvalue(d, "ppml", "iv2_pp", reps=199, seed=7, diagnostics=True)
    assert isinstance(out, float)
    assert set(diag) == {"g_eff", "invalid_draws", "support_size", "enumerated", "t_obs_invalid"}
    assert diag["g_eff"] == 13          # no attrition on a pooled cell; all clusters score-nonzero
    assert diag["invalid_draws"] == 0   # no poisoning in this test
    assert diag["support_size"] > 0
    assert diag["enumerated"] is False  # 2**13 > 199 reps
    assert diag["t_obs_invalid"] is False


def _poison_tobs(real_t):
    """Poison only the OBSERVED-statistic call (the ones((1, G)) weight row);
    bootstrap draws are left finite."""
    def poisoned(S_g, bread, j, weights):
        out = real_t(S_g, bread, j, weights)
        if len(weights) == 1 and np.all(weights == 1.0):
            out[:] = np.nan
        return out
    return poisoned


def test_nan_tobs_p_undefined_returns_nan_and_flags(monkeypatch):
    """Fix round 1 (review): a non-finite OBSERVED t (degenerate variance) made
    the old formula return p = 1/(1+n_valid) -- the minimum attainable p,
    unflagged spurious significance. The p is undefined and must return NaN on
    both the plain-float and diagnostics paths, with the diagnostics flag set."""
    panel = ts.toy_panel(seed=3)
    d = ts.build_design(panel, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    monkeypatch.setattr(ts, "_t_stats", _poison_tobs(ts._t_stats))
    p_plain = ts.score_wcb_pvalue(d, "ppml", d.meta["iv_col"], reps=199)
    assert isinstance(p_plain, float) and np.isnan(p_plain)
    p, diag = ts.score_wcb_pvalue(d, "ppml", d.meta["iv_col"], reps=199, diagnostics=True)
    assert np.isnan(p)
    assert diag["t_obs_invalid"] is True


def test_rademacher_enumerates_at_small_G():
    w = ts.draw_weights(4, reps=999, kind="rademacher", seed=1)
    assert w.shape == (16, 4)  # 2^4 full enumeration, not 999 draws
    assert len(np.unique(w, axis=0)) == 16


def test_rademacher_still_samples_when_reps_below_full_enumeration():
    """13 clusters: 2**13 = 8192 > 199 reps, so the enumeration branch must not
    fire and existing shape-pinned behavior (random draws sized `reps`) holds."""
    w = ts.draw_weights(13, reps=199, kind="rademacher", seed=1)
    assert w.shape == (199, 13)


def test_score_wcb_pvalue_diagnostics_reports_enumerated_when_full_grid_used():
    p = ts.toy_panel(seed=11, beta_iv2=0.05)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    out, diag = ts.score_wcb_pvalue(d, "ppml", "iv2_pp", kind="rademacher",
                                    reps=9999, seed=7, diagnostics=True)
    assert diag["enumerated"] is True  # 2**13 = 8192 <= 9999 reps -> full enumeration


def test_check_p_profile_true_for_well_behaved_design():
    p = ts.toy_panel(seed=11, beta_iv2=0.05)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    f = ts.fit_model(d, "ppml")
    est, se = float(f.params["iv2_pp"]), float(f.bse["iv2_pp"])
    weights = ts.draw_weights(d.meta["n_clusters"], 499, "webb", seed=7)
    assert ts.check_p_profile(d, "ppml", "iv2_pp", weights, est, se) is True


def test_check_p_profile_false_on_numerical_crash(monkeypatch):
    """An IRLS crash inside the 9-point grid is itself a profile failure."""
    p = ts.toy_panel(seed=11, beta_iv2=0.05)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    weights = ts.draw_weights(d.meta["n_clusters"], 199, "webb", seed=7)
    def boom(*a, **k):
        raise np.linalg.LinAlgError("synthetic crash")
    monkeypatch.setattr(ts, "score_wcb_pvalue", boom)
    assert ts.check_p_profile(d, "ppml", "iv2_pp", weights, 0.02, 0.01) is False


def test_check_p_profile_false_on_nan_p(monkeypatch):
    """Fix round 1: a grid point whose p comes back NaN (undefined -- e.g. the
    new NaN-t_obs guard fired at that b0) is a profile failure, never a NaN
    comparison inside the monotonicity walk."""
    p = ts.toy_panel(seed=11, beta_iv2=0.05)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    weights = ts.draw_weights(d.meta["n_clusters"], 199, "webb", seed=7)
    monkeypatch.setattr(ts, "score_wcb_pvalue", lambda *a, **k: float("nan"))
    assert ts.check_p_profile(d, "ppml", "iv2_pp", weights, 0.02, 0.01) is False


def test_ci_not_invertible_flagged(monkeypatch):
    """When p(b0) is non-monotone beyond tolerance, score_wcb_ci returns None + reason."""
    panel = ts.toy_panel(seed=5)
    d = ts.build_design(panel, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    monkeypatch.setattr(ts, "check_p_profile", lambda *a, **k: False)
    out = ts.score_wcb_ci(d, "ppml", d.meta["iv_col"], reps=199)
    assert out is None


def test_score_wcb_ci_shares_weight_draws_with_check_p_profile(monkeypatch):
    """score_wcb_ci's own reps_ci weight draws (not a fresh sample) must be the
    ones passed to check_p_profile."""
    panel = ts.toy_panel(seed=5, beta_iv2=0.02)
    d = ts.build_design(panel, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    seen = {}
    real_check = ts.check_p_profile
    def spy(design, estimator, coef, weights, est, se):
        seen["weights"] = weights
        return real_check(design, estimator, coef, weights, est, se)
    monkeypatch.setattr(ts, "check_p_profile", spy)
    ts.score_wcb_ci(d, "ppml", "iv2_pp", reps=199, seed=7)
    expected = ts.draw_weights(d.meta["n_clusters"], 199, "webb", seed=7)
    assert seen["weights"].shape == expected.shape
    np.testing.assert_array_equal(seen["weights"], expected)


def test_result_row_new_wcb_columns_default_none_and_settable():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    f = ts.fit_model(d, "ppml")
    row_default = ts.result_row(f, p_webb=0.04, p_rademacher=0.05, ci80=None,
                                reps=199, seed=1, run_id="x")
    assert row_default["g_eff"] is None
    assert row_default["wcb_invalid_draws"] is None
    assert row_default["wcb_support"] is None
    row_set = ts.result_row(f, p_webb=0.04, p_rademacher=0.05, ci80=None,
                            reps=199, seed=1, run_id="x",
                            g_eff=7, wcb_invalid_draws=2, wcb_support=40)
    assert (row_set["g_eff"], row_set["wcb_invalid_draws"], row_set["wcb_support"]) == (7, 2, 40)
    # key order: new columns land between wcb_clusters and notes
    keys = list(row_set)
    assert keys.index("wcb_clusters") < keys.index("g_eff") < keys.index("notes")
    assert keys.index("g_eff") < keys.index("wcb_invalid_draws") < keys.index("wcb_support") < keys.index("notes")


def test_write_markdown_tables_states_inference_of_record_and_se_convention(tmp_path):
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    f = ts.fit_model(d, "ppml")
    row = ts.result_row(f, p_webb=0.04, p_rademacher=0.05, ci80=None,
                        reps=199, seed=1, run_id="x")
    md_p = tmp_path / "t.md"
    ts.write_markdown_tables([row], md_p, title="T")
    text = md_p.read_text()
    assert "inference of record" in text
    assert "G_eff" in text
    assert "CR1" in text and "1.026" in text


def _rendered_header_cols(text):
    """Column names from the first github-format table header row."""
    line = next(l for l in text.splitlines() if l.startswith("| run_id"))
    return [c.strip() for c in line.strip().strip("|").split("|")]


def test_write_markdown_tables_renders_g_eff_beside_wcb_clusters(tmp_path):
    """Fix round 1 (spec section 3a): the effective-cluster count is printed in the
    rendered table immediately after wcb_clusters; wcb_invalid_draws and
    wcb_support stay CSV-only."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    f = ts.fit_model(d, "ppml")
    row = ts.result_row(f, p_webb=0.04, p_rademacher=0.05, ci80=None,
                        reps=199, seed=1, run_id="x", g_eff=13,
                        wcb_invalid_draws=0, wcb_support=40)
    md_p = tmp_path / "t.md"
    ts.write_markdown_tables([row], md_p, title="T")
    cols = _rendered_header_cols(md_p.read_text())
    assert "g_eff" in cols
    assert cols.index("g_eff") == cols.index("wcb_clusters") + 1
    assert "wcb_invalid_draws" not in cols and "wcb_support" not in cols


def test_score_wcb_cross_validates_wildboottest_on_ols():
    p = ts.toy_panel(seed=13, beta_iv2=0.05)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    pv_score = ts.score_wcb_pvalue(d, "ols_log1p", "iv2_pp", kind="rademacher", reps=1999, seed=9)
    pv_wbt = ts.ols_wcb_pvalue(d, "iv2_pp", kind="rademacher", reps=1999, seed=9)
    assert (pv_score < 0.05) == (pv_wbt < 0.05)          # agree at strong effect
    p0 = ts.toy_panel(seed=13, beta_iv2=0.0)
    d0 = ts.build_design(p0, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    pv_score0 = ts.score_wcb_pvalue(d0, "ols_log1p", "iv2_pp", kind="rademacher", reps=1999, seed=9)
    pv_wbt0 = ts.ols_wcb_pvalue(d0, "iv2_pp", kind="rademacher", reps=1999, seed=9)
    assert abs(pv_score0 - pv_wbt0) <= 0.15              # loose: different bootstrap flavours


def test_divergence_verdicts():
    """Backward-compatible 4-positional-arg call (no p_fe_at0): falls straight
    to the sign check / CI-overlap rule, same as before the 'same-sign' rename."""
    assert ts.divergence_verdict(0.5, (0.1, 0.9), 0.3, (0.05, 0.6)) == "same-sign"
    assert ts.divergence_verdict(0.5, (-0.1, 1.1), -0.2, (-0.8, 0.4)) == "uninformative"  # overlap
    assert ts.divergence_verdict(0.5, (0.3, 0.7), -0.4, (-0.6, -0.2)) == "divergent"


def test_reps_ci_is_9999():
    """Major 3 residual (spec 2026-07-06 sec 1): CI reps 1999 -> 9999 (== p reps)."""
    assert ts.REPS_CI == 9999


def test_verdict_renamed_same_sign():
    """Task 9 Step 1 (brief rmf-task-9): 'convergent' -> 'same-sign', rule unchanged."""
    assert ts.divergence_verdict(0.5, (0.1, 0.9), 0.2, (0.05, 0.4)) == "same-sign"


def test_tie_region_uninformative():
    """Opposite signs + disjoint CIs, but p(0) within 2 MC SEs of 0.20 -> uninformative
    (spec 2026-07-06 sec 1 verdict rules). MC SE at 9999 reps ~ 0.004."""
    v = ts.divergence_verdict(0.5, (0.2, 0.9), -0.3, (-0.6, -0.1), p_fe_at0=0.195, reps=9999)
    assert v == "uninformative"
    v2 = ts.divergence_verdict(0.5, (0.2, 0.9), -0.3, (-0.6, -0.1), p_fe_at0=0.10, reps=9999)
    assert v2 == "divergent"


def test_tie_region_nan_p_is_uninformative():
    """Defensive (Task 8's fix-round-1 comment): a NaN FE p(b0=0) cannot certify
    disjointness on a sign disagreement -- treated like inside the tie region,
    never compared numerically against 0.20."""
    v = ts.divergence_verdict(0.5, (0.2, 0.9), -0.3, (-0.6, -0.1),
                              p_fe_at0=float("nan"), reps=9999)
    assert v == "uninformative"


def test_none_ci_is_uninformative():
    """Task 8/9 integration fix: score_wcb_ci returns None when its
    CI-invertibility guard fails; divergence_verdict must not subscript a None
    CI. A non-invertible CI cannot certify disjointness, so it classifies
    uninformative on either side (symmetric)."""
    v_fe_none = ts.divergence_verdict(0.5, (0.2, 0.9), -0.3, None)
    assert v_fe_none == "uninformative"
    v_pooled_none = ts.divergence_verdict(0.5, None, -0.3, (-0.6, -0.1))
    assert v_pooled_none == "uninformative"
    v_both_none = ts.divergence_verdict(0.5, None, -0.3, None)
    assert v_both_none == "uninformative"


def test_disclosure_constant_matches_spec_d4_sentence():
    """Verbatim from spec 2026-07-06 sec 1 D4 row -- must ship byte-identical in
    every rendered outputs table."""
    assert ts.DISCLOSURE == (
        "The confirmatory designation was made on 2026-07-06, after the "
        "entry-50–53 results had been seen but before the post-correction "
        "grid of this batch was run; all other cells are exploratory."
    )


def test_caveats_present():
    for key in ("case_control", "meta_2023_split", "apple_scope", "iv2_2025", "ctl1_press"):
        assert key in ts.CAVEATS and len(ts.CAVEATS[key]) > 30


def test_result_row_and_writers(tmp_path):
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    f = ts.fit_model(d, "ppml")
    row = ts.result_row(f, p_webb=0.04, p_rademacher=0.05, ci80=(0.01, 0.03),
                        reps=9999, seed=20260704, run_id="primary.dv1.iv2.pooled.A")
    for k in ("run_id", "dv", "iv", "spec", "variant", "sample", "estimator", "coef",
              "se_cluster", "p_wcb_webb", "p_wcb_rademacher", "ci80_lo", "ci80_hi",
              "nobs", "retained_firms", "n_clusters", "reps", "seed", "notes"):
        assert k in row
    csv_p, md_p = tmp_path / "r.csv", tmp_path / "r.md"
    ts.write_results_csv([row], csv_p)
    ts.write_markdown_tables([row], md_p, title="Primary", preamble=ts.CAVEATS["meta_2023_split"])
    assert pd.read_csv(csv_p).shape[0] == 1
    text = md_p.read_text()
    assert "Primary" in text and "9999" in text and "retained" in text.lower()


def test_result_row_role_kwarg_defaults_blank_and_positions_after_run_id():
    """Major 12 (spec 2026-07-06 sec 3e): role defaults to '' when the caller
    doesn't supply one (backward compatible with pre-Task-9 callers), and is
    caller-set otherwise -- result_row does not know CONFIRMATORY_RUN_ID."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    f = ts.fit_model(d, "ppml")
    row = ts.result_row(f, p_webb=0.04, p_rademacher=0.05, ci80=(0.01, 0.03),
                        reps=9999, seed=20260704, run_id="primary.dv1.iv2.pooled.A")
    assert row["role"] == ""
    keys = list(row)
    assert keys.index("role") == keys.index("run_id") + 1
    row2 = ts.result_row(f, p_webb=0.04, p_rademacher=0.05, ci80=(0.01, 0.03),
                         reps=9999, seed=20260704, run_id="primary.dv1.iv2.pooled.A",
                         role="confirmatory")
    assert row2["role"] == "confirmatory"


def test_write_markdown_tables_carries_disclosure_and_family_size(tmp_path):
    """Major 12 / D4 (spec 2026-07-06 sec 3e): the verbatim disclosure sentence
    and a family-size sentence (N = estimable non-verdict rows) ship in every
    rendered outputs table."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    f = ts.fit_model(d, "ppml")
    row = ts.result_row(f, p_webb=0.04, p_rademacher=0.05, ci80=(0.01, 0.03),
                        reps=9999, seed=20260704, run_id="primary.dv1.iv2.pooled.A",
                        role="confirmatory")
    row2 = ts.result_row(f, p_webb=0.5, p_rademacher=0.5, ci80=None,
                         reps=9999, seed=20260704, run_id="primary.dv1.iv2.pooled.B",
                         role="exploratory")
    md_p = tmp_path / "r.md"
    ts.write_markdown_tables([row, row2], md_p, title="T")
    text = md_p.read_text()
    assert ts.DISCLOSURE in text
    assert "Family size: this grid comprises 2 estimated cells" in text


def test_write_markdown_tables_family_size_excludes_verdict_and_not_estimable_rows(tmp_path):
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    f = ts.fit_model(d, "ppml")
    est_row = ts.result_row(f, p_webb=0.04, p_rademacher=0.05, ci80=(0.01, 0.03),
                            reps=9999, seed=20260704, run_id="primary.dv1.iv2.pooled.A",
                            role="confirmatory")
    verdict_row = {**{k: "" for k in est_row}, "run_id": "verdict.dv1.iv2",
                   "dv": "dv1", "iv": "iv2", "notes": "same-sign"}
    not_est_row = {**{k: None for k in est_row}, "run_id": "primary.dv1.iv2.fe.A",
                  "notes": "not_estimable: LinAlgError: singular", "role": "exploratory"}
    md_p = tmp_path / "r.md"
    ts.write_markdown_tables([est_row, verdict_row, not_est_row], md_p, title="T")
    text = md_p.read_text()
    assert "Family size: this grid comprises 1 estimated cells" in text


def _pooled_b_fit(ctl2_col="ctl2_dpc_budget"):
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="B",
                        sample="bigtech", ctl2_col=ctl2_col)
    return ts.fit_model(d, "ppml")


def test_ctl2_column_locates_budget_and_headcount():
    f = _pooled_b_fit()
    assert ts.ctl2_column(f.design.X) == "log_ctl2_budget"
    f9 = _pooled_b_fit(ctl2_col="ctl2_dpc_headcount")
    assert ts.ctl2_column(f9.design.X) == "log_ctl2_headcount"


def test_ctl2_column_fail_loud():
    f = _pooled_b_fit()
    X = f.design.X
    with pytest.raises(ts.DesignConstraintError, match="exactly one"):
        ts.ctl2_column(X.drop(columns=["log_ctl2_budget"]))
    X2 = X.copy()
    X2["log_ctl2_headcount"] = 1.0
    with pytest.raises(ts.DesignConstraintError, match="exactly one"):
        ts.ctl2_column(X2)


def test_h2_companion_row_reads_same_fit():
    f = _pooled_b_fit()
    row = ts.h2_companion_row(f, ctl2_p_webb=0.5, ctl2_p_rademacher=0.6,
                              iv_p_webb=0.9, reps=199, seed=1, run_id="x")
    assert row["ctl2_col"] == "log_ctl2_budget"
    assert row["ctl2_coef"] == float(f.params["log_ctl2_budget"])
    assert row["ctl2_se_cluster"] == float(f.bse["log_ctl2_budget"])
    assert row["iv_col"] == "iv2_pp"
    assert row["iv_coef"] == float(f.params["iv2_pp"])
    assert row["iv_p_wcb_webb"] == 0.9
    assert row["estimator"] == "ppml"
    assert (row["nobs"], row["n_clusters"]) == (f.nobs, f.n_clusters)


def test_h2_companion_row_refuses_variant_A():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A",
                        sample="bigtech")
    f = ts.fit_model(d, "ppml")
    with pytest.raises(ts.DesignConstraintError, match="variant-B"):
        ts.h2_companion_row(f, 0.5, 0.6, iv_p_webb=0.9, reps=199, seed=1, run_id="x")


def test_h2_companion_row_g_eff_default_and_position():
    """Fix round 1: companion rows carry ctl2's own effective-cluster count,
    keyed after wcb_clusters (mirrors result_row)."""
    f = _pooled_b_fit()
    row = ts.h2_companion_row(f, 0.5, 0.6, iv_p_webb=0.9, reps=199, seed=1, run_id="x")
    assert row["g_eff"] is None
    row2 = ts.h2_companion_row(f, 0.5, 0.6, iv_p_webb=0.9, reps=199, seed=1,
                               run_id="x", g_eff=11)
    assert row2["g_eff"] == 11
    keys = list(row2)
    assert keys.index("g_eff") == keys.index("wcb_clusters") + 1
    assert keys.index("g_eff") < keys.index("notes")


def test_caveat_ctl2_year_level_present():
    assert "year-level" in ts.CAVEATS["ctl2_year_level"]
    # Major 2 (spec 2026-07-06 sec 4d, not-triggered branch): the caveat must
    # also name IDENTIFICATION, not just inference -- capacity is collinear
    # with a linear year trend (r ~= 0.98; verified corr(year, log budget) =
    # 0.9806 on the panel), so positive ctl2 coefficients are observationally
    # equivalent to a secular enforcement ramp. Pin added 2026-07-07.
    assert "collinear (r≈0.98) with a linear year trend" in ts.CAVEATS["ctl2_year_level"]
    assert ("observationally equivalent to a secular enforcement ramp"
            in ts.CAVEATS["ctl2_year_level"])


def test_write_h2_companion_md(tmp_path):
    f = _pooled_b_fit()
    row = ts.h2_companion_row(f, 0.5, 0.6, iv_p_webb=0.9, reps=199, seed=1,
                              run_id="primary.dv1.iv2.pooled.B",
                              notes=ts.CAVEATS["ctl2_year_level"])
    out = tmp_path / "h2.md"
    ts.write_h2_companion_md([row], out)
    text = out.read_text()
    assert "# H2 companion table" in text
    assert "beta_capacity > 0" in text          # H2 signature stated in preamble
    assert "year-level" in text                  # caveat in preamble
    assert "three_spec_results.csv" in text      # join-key pointer
    assert "## dv1 x iv2" in text
    assert "ctl2_coef" in text and "iv_coef" in text
    assert f"seed {ts.SEED}" in text
    # Fix round 1: companion table renders g_eff beside wcb_clusters too
    cols = _rendered_header_cols(text)
    assert "g_eff" in cols
    assert cols.index("g_eff") == cols.index("wcb_clusters") + 1


# --- Task 10 hygiene batch (Moderates 17, 18, 20, 21, 25-label) -------------


def test_result_row_firms_in_sample_kwarg_default_none_and_settable():
    """Mod 17: firms_in_sample is a caller-supplied kwarg (result_row does not
    derive it itself, mirroring the notes convention), CSV-only (positioned
    right before notes, not rendered in write_markdown_tables' show list)."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    f = ts.fit_model(d, "ppml")
    row_default = ts.result_row(f, p_webb=0.04, p_rademacher=0.05, ci80=None,
                                reps=199, seed=1, run_id="x")
    assert row_default["firms_in_sample"] is None
    row_set = ts.result_row(f, p_webb=0.04, p_rademacher=0.05, ci80=None,
                            reps=199, seed=1, run_id="x",
                            firms_in_sample="alibaba,alphabet,amazon")
    assert row_set["firms_in_sample"] == "alibaba,alphabet,amazon"
    keys = list(row_set)
    assert keys.index("firms_in_sample") < keys.index("notes")


def test_write_markdown_tables_does_not_render_firms_in_sample(tmp_path):
    """Mod 17: firms_in_sample bloats the table (up to 13 firm names per row)
    -- CSV-only, never in the rendered show list."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    f = ts.fit_model(d, "ppml")
    row = ts.result_row(f, p_webb=0.04, p_rademacher=0.05, ci80=None,
                        reps=199, seed=1, run_id="x", firms_in_sample="a,b,c")
    md_p = tmp_path / "t.md"
    ts.write_markdown_tables([row], md_p, title="T")
    cols = _rendered_header_cols(md_p.read_text())
    assert "firms_in_sample" not in cols


def test_write_markdown_tables_states_iv2_window_and_pa_gee_relabel(tmp_path):
    """Mod 17 + Mod 20(b): the estimation-window sentence and the PA-GEE
    relabel sentence ship in every rendered table (shared boilerplate)."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    f = ts.fit_model(d, "ppml")
    row = ts.result_row(f, p_webb=0.04, p_rademacher=0.05, ci80=None,
                        reps=199, seed=1, run_id="x")
    md_p = tmp_path / "t.md"
    ts.write_markdown_tables([row], md_p, title="T")
    text = md_p.read_text()
    assert "iv2 cells estimate on 2018–2024: GNI* unpublished for 2025" in text
    assert "PA-GEE" in text and "not a random-intercept model" in text
    assert "t(G-1)" in text


def test_estimator_label_maps_gee_to_pa_gee_others_passthrough():
    """Mod 20(b): estimator_label is a display-only column; run_id strings are
    untouched (join stability with three_spec_h2_companion.csv preserved)."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    f_ppml = ts.fit_model(d, "ppml")
    row_ppml = ts.result_row(f_ppml, p_webb=0.1, p_rademacher=0.1, ci80=None,
                             reps=199, seed=1, run_id="x")
    assert row_ppml["estimator_label"] == "ppml"
    assert row_ppml["run_id"] == "x"

    d_re = ts.build_design(p, dv="dv1", iv="iv2", spec="re", variant="A", sample="bigtech")
    f_gee = ts.fit_model(d_re, "gee")
    row_gee = ts.result_row(f_gee, p_webb=0.1, p_rademacher=0.1, ci80=None,
                            reps=0, seed=1, run_id="primary.dv1.iv2.re.A")
    assert row_gee["estimator_label"] == "pa_gee"
    assert row_gee["run_id"] == "primary.dv1.iv2.re.A"
    keys = list(row_gee)
    assert keys.index("estimator_label") == keys.index("estimator") + 1


def test_result_row_p_wbt_kwargs_default_none_and_positioned(tmp_path):
    """Mod 18: p_wbt_webb/p_wbt_rademacher default None (every non-R1 estimator)
    and sit right after the p_wcb_* headline columns, before ci80_lo."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    f = ts.fit_model(d, "ppml")
    row = ts.result_row(f, p_webb=0.04, p_rademacher=0.05, ci80=None,
                        reps=199, seed=1, run_id="x")
    assert row["p_wbt_webb"] is None and row["p_wbt_rademacher"] is None
    keys = list(row)
    assert (keys.index("p_wcb_rademacher") < keys.index("p_wbt_webb")
            < keys.index("p_wbt_rademacher") < keys.index("ci80_lo"))
    row2 = ts.result_row(f, p_webb=0.04, p_rademacher=0.05, ci80=None,
                         reps=199, seed=1, run_id="x",
                         p_wbt_webb=0.11, p_wbt_rademacher=0.22)
    assert (row2["p_wbt_webb"], row2["p_wbt_rademacher"]) == (0.11, 0.22)


def test_robustness_legend_r1_headline_score_wcb_and_sign_flip_note():
    """Mod 18: R1's legend line states the headline/comparison split and the
    PPML-vs-OLS FE sign-flip caveat (the old per-row notes-based comparison
    text is dropped in favor of this static prose)."""
    assert "score-WCB" in ts.ROBUSTNESS_LEGEND
    assert "p_wbt_webb" in ts.ROBUSTNESS_LEGEND and "p_wbt_rademacher" in ts.ROBUSTNESS_LEGEND
    assert "sign" in ts.ROBUSTNESS_LEGEND.lower() and "flip" in ts.ROBUSTNESS_LEGEND.lower()


def test_robustness_legend_r2_names_negbin_profiled():
    """Mod 21: the R2 legend line names the profiled-alpha estimator."""
    assert "negbin_profiled" in ts.ROBUSTNESS_LEGEND


def test_robustness_legend_r6_mentions_bigtech_contrast():
    """Mod 25-label: R6's legend line relabels ctl3 for the reader."""
    assert "bigtech_contrast" in ts.ROBUSTNESS_LEGEND


def test_fit_negbin_profiled_returns_finite_fit_and_stamps_alpha():
    """Mod 21 Step 1(c): fit_negbin_profiled returns a Fit with finite params
    on toy_panel and records which alpha won on log-likelihood."""
    p = ts.toy_panel(seed=5, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    f = ts.fit_negbin_profiled(d)
    assert np.isfinite(f.params).all() and np.isfinite(f.bse).all()
    assert f.profiled_alpha in (0.5, 1.0, 1.5, 2.0)
    assert f.estimator == "negbin_profiled"
    assert f.nobs == d.meta["nobs"]


def test_fit_negbin_profiled_custom_alpha_grid():
    p = ts.toy_panel(seed=5, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    f = ts.fit_negbin_profiled(d, alphas=(1.0,))
    assert f.profiled_alpha == 1.0


def test_fit_negbin_profiled_all_alphas_fail_raises(monkeypatch):
    """Mod 21: if every alpha in the grid fails numerically, the function
    raises (never silently returns a degenerate fit) -- the driver's existing
    not_estimable policy is the fail-loud backstop."""
    p = ts.toy_panel(seed=5, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")

    class BoomGLM:
        def __init__(self, *a, **k):
            pass

        def fit(self, *a, **k):
            raise ValueError("synthetic: every alpha fails")

    monkeypatch.setattr(ts.sm, "GLM", BoomGLM)
    with pytest.raises(ValueError, match="synthetic"):
        ts.fit_negbin_profiled(d)


def test_fit_model_gee_retries_independence_on_non_convergence(monkeypatch):
    """Mod 20(c): fit_model's gee branch retries with an Independence working
    correlation when the Exchangeable fit reports converged=False, and stamps
    Fit.fallback so the driver can flag it in notes."""
    p = ts.toy_panel(seed=5, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="re", variant="A", sample="bigtech")
    calls = []

    class FakeResult:
        def __init__(self, converged):
            self.converged = converged
            self.params = pd.Series(0.0, index=d.X.columns)
            self.bse = pd.Series(1.0, index=d.X.columns)

    class FakeGEE:
        def __init__(self, y, X, groups, family, cov_struct):
            calls.append(type(cov_struct).__name__)
            self._cov_struct = cov_struct

        def fit(self, cov_type):
            is_first_call = len(calls) == 1
            return FakeResult(converged=not is_first_call)

    monkeypatch.setattr(ts.sm, "GEE", FakeGEE)
    f = ts.fit_model(d, "gee")
    assert calls == ["Exchangeable", "Independence"]
    assert f.fallback == "independence working correlation"
    assert f.result.converged is True


def test_fit_model_gee_no_retry_when_first_fit_converges(monkeypatch):
    p = ts.toy_panel(seed=5, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="re", variant="A", sample="bigtech")
    calls = []

    class FakeResult:
        def __init__(self):
            self.converged = True
            self.params = pd.Series(0.0, index=d.X.columns)
            self.bse = pd.Series(1.0, index=d.X.columns)

    class FakeGEE:
        def __init__(self, y, X, groups, family, cov_struct):
            calls.append(type(cov_struct).__name__)

        def fit(self, cov_type):
            return FakeResult()

    monkeypatch.setattr(ts.sm, "GEE", FakeGEE)
    f = ts.fit_model(d, "gee")
    assert calls == ["Exchangeable"]  # no retry
    assert f.fallback is None


def test_fit_model_gee_fallback_defaults_none_on_real_toy_fit():
    """Regression on the real (non-stubbed) toy panel: a well-behaved GEE fit
    converges on the first attempt and carries no fallback stamp."""
    p = ts.toy_panel(seed=5, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="re", variant="A", sample="bigtech")
    f = ts.fit_model(d, "gee")
    assert f.fallback is None


def test_write_markdown_tables_renders_estimator_label_not_estimator(tmp_path):
    """Fix round 1 (review Moderate): the PA-GEE relabel must be table-visible.
    The rendered `show` list carries estimator_label in place of estimator
    (the CSV keeps both columns); a gee row renders 'pa_gee'."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    d_re = ts.build_design(p, dv="dv1", iv="iv2", spec="re", variant="A", sample="bigtech")
    f_gee = ts.fit_model(d_re, "gee")
    row = ts.result_row(f_gee, p_webb=0.1, p_rademacher=0.1, ci80=None,
                        reps=0, seed=1, run_id="x")
    md_p = tmp_path / "t.md"
    ts.write_markdown_tables([row], md_p, title="T")
    text = md_p.read_text()
    cols = _rendered_header_cols(text)
    assert "estimator_label" in cols
    assert "estimator" not in cols  # exact-match list; estimator_label is a distinct entry
    assert "pa_gee" in text


def test_estimator_label_helper_maps_gee_only():
    """Fix round 1: public helper shared by result_row, the driver's
    not_estimable rows, and write_h2_companion_md's render-time mapping."""
    assert ts.estimator_label("gee") == "pa_gee"
    for e in ("ppml", "ols_log1p", "negbin", "negbin_profiled", "ols_exploratory"):
        assert ts.estimator_label(e) == e


def test_write_h2_companion_md_renders_estimator_label(tmp_path):
    """Fix round 1: the companion table renders estimator_label too (mapped at
    render time from the row's estimator; the companion CSV contract is
    unchanged -- no new column in _COMPANION_KEYS)."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    d_re = ts.build_design(p, dv="dv1", iv="iv2", spec="re", variant="B", sample="bigtech")
    f_gee = ts.fit_model(d_re, "gee")
    row = ts.h2_companion_row(f_gee, ctl2_p_webb=0.5, ctl2_p_rademacher=0.6,
                              iv_p_webb=0.9, reps=0, seed=1,
                              run_id="primary.dv1.iv2.re.B")
    out = tmp_path / "h2.md"
    ts.write_h2_companion_md([row], out)
    text = out.read_text()
    cols = _rendered_header_cols(text)
    assert "estimator_label" in cols
    assert "estimator" not in cols
    assert "pa_gee" in text
    # render-time mapping only: the row dict itself still has no estimator_label
    assert "estimator_label" not in row


def test_divergence_verdict_docstring_cites_correct_spec_paragraph():
    """Task 9 review rider: the prior 'sec 1 D3/3b' citation named the wrong
    spec row (D3 is the LSA-group decision, not the verdict-layer one) --
    fixed to name the actual 'Verdict-layer changes (Major 3)' paragraph."""
    doc = ts.divergence_verdict.__doc__
    assert "D3/3b" not in doc
    assert "Verdict-layer changes (Major 3)" in doc


def test_divergence_verdict_docstring_documents_exact_zero_sign_edge():
    doc = ts.divergence_verdict.__doc__
    assert "np.sign(0.0)" in doc


def test_divergence_verdict_exact_zero_coef_routes_to_sign_disagreement():
    """np.sign(0.0) == 0.0 never equals np.sign(a nonzero value), so an
    exact-zero pooled or FE coefficient always falls through to the
    tie-region/CI-disjoint branch rather than being short-circuited as
    'same-sign' -- conservative toward uninformative/divergent."""
    v = ts.divergence_verdict(0.0, (-0.1, 0.1), 0.5, (0.05, 0.9))
    assert v != "same-sign"


# --- Task 11: Rungs R10-R15 (Majors 2, 6, 9, 10-sensitivity) ---------------


def test_toy_panel_has_iv2_staffed_column():
    """R13 (Major 6): toy_panel must carry iv2_staffed_over_gnistar so the
    fixture-driven grid can exercise the rung."""
    p = ts.toy_panel()
    assert "iv2_staffed_over_gnistar" in p.columns
    assert p["iv2_staffed_over_gnistar"].notna().all()


def test_iv_specs_iv2_staffed_entry():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv1", iv="iv2_staffed", spec="pooled", variant="A", sample="bigtech")
    assert "iv2staffed_pp" in d.X.columns
    expected = p.loc[d.X.index, "iv2_staffed_over_gnistar"] * 100.0
    pd.testing.assert_series_equal(d.X["iv2staffed_pp"], expected, check_names=False)


def test_control_cols_ctl2_year_index_and_resid_entries():
    assert ts.CONTROL_COLS["ctl2_year_index"] == ("year_index", "year_index", None)
    assert ts.CONTROL_COLS["ctl2_resid"] == ("ctl2_resid_budget", "ctl2_resid", None)


def test_build_design_ctl2_col_year_index_variant_b_no_log_ctl2_column():
    """Step 1(c): a Spec-B design with ctl2_col='year_index' (R11) carries
    year_index and NO log_ctl2_* column -- ts.ctl2_column would fail-loud on
    this design, which is exactly why the driver passes companion=False for
    R11/R12."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p["year_index"] = p["year"].astype(float) - 2018.0
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="B",
                        sample="bigtech", ctl2_col="year_index")
    assert "year_index" in d.X.columns
    assert not any(c.startswith("log_ctl2_") for c in d.X.columns)
    with pytest.raises(ts.DesignConstraintError, match="exactly one"):
        ts.ctl2_column(d.X)


def test_build_design_ctl2_col_resid_variant_b_no_log_ctl2_column():
    """R12: ctl2_col='ctl2_resid_budget' maps to the 'ctl2_resid' CONTROL_COLS
    key (derived column name 'ctl2_resid'), also no log_ctl2_* column."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p["ctl2_resid_budget"] = 0.1 * (p["year"].astype(float) - 2021.5)  # any placeholder series
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="B",
                        sample="bigtech", ctl2_col="ctl2_resid_budget")
    assert "ctl2_resid" in d.X.columns
    assert not any(c.startswith("log_ctl2_") for c in d.X.columns)


def test_force_ctl2_variant_a_adds_only_ctl2_no_ctl1():
    """Step 1(d): force_ctl2 on a variant-A design adds exactly one ctl2
    column (log_ctl2_budget, the mirrored default) and no ctl1."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A",
                        sample="bigtech", force_ctl2=True)
    ctl2_cols = [c for c in d.X.columns if c.startswith("log_ctl2_") or c in
                ("year_index", "ctl2_resid")]
    assert ctl2_cols == ["log_ctl2_budget"]
    assert "log_ctl1" not in d.X.columns


def test_force_ctl2_noop_when_ctl2_already_present():
    """A variant-B design already carries a ctl2 column (via key2); force_ctl2
    must not add a second one."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="B",
                        sample="bigtech", force_ctl2=True)
    ctl2_cols = [c for c in d.X.columns if c.startswith("log_ctl2_")]
    assert ctl2_cols == ["log_ctl2_budget"]


def test_force_ctl2_fe_refuses():
    with pytest.raises(ts.DesignConstraintError):
        ts.build_design(ts.toy_panel(), dv="dv1", iv="iv2", spec="fe", variant="A",
                        sample="bigtech", force_ctl2=True)


def test_result_row_loglik_kwarg_default_none_and_settable():
    """Task 11 (Major 2): loglik is a caller-supplied kwarg (mirrors
    firms_in_sample's convention), CSV-only, positioned before firms_in_sample."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    f = ts.fit_model(d, "ppml")
    row_default = ts.result_row(f, p_webb=0.04, p_rademacher=0.05, ci80=None,
                                reps=199, seed=1, run_id="x")
    assert row_default["loglik"] is None
    row_set = ts.result_row(f, p_webb=0.04, p_rademacher=0.05, ci80=None,
                            reps=199, seed=1, run_id="x", loglik=-42.5)
    assert row_set["loglik"] == -42.5
    keys = list(row_set)
    assert keys.index("loglik") < keys.index("firms_in_sample") < keys.index("notes")


def test_caveats_apple_scope_extended_for_major_6():
    """Task 11 (Major 6 rider): apple_scope now also names iv3 (AOI's
    consolidated ~8-9x workforce), PDD/Roadget's all-holding iv1, and
    Microsoft's 2021->2022 holding-flow jump; still one paragraph, still
    references R4/R13/R14."""
    text = ts.CAVEATS["apple_scope"]
    assert "iv3" in text
    assert "PDD" in text and "Roadget" in text
    assert "Microsoft" in text and "2021" in text and "2022" in text
    assert "R13" in text and "R14" in text
    assert "\n\n" not in text  # one paragraph


def test_robustness_legend_mentions_r10_through_r24():
    for r in ("R10", "R11", "R12", "R13", "R14", "R15", "R16", "R17", "R18",
              "R19", "R20", "R21", "R22", "R23", "R24"):
        assert f"- {r}:" in ts.ROBUSTNESS_LEGEND
    # re-pinned R1-R22 -> R1-R24 (review2 Task 2: LSA-9 + DV2-ex-Art65 rungs)
    assert "R1-R24 legend" in ts.ROBUSTNESS_LEGEND


# --- Task 12: R16/R17 lag/lead columns, dv2_raw (R22) -----------------------


def test_add_lag_columns_two_firm_no_cross_firm_leakage():
    """Step 1(a): hand-built 2-firm x 3-year frame. lag1/lead1 align within
    each firm's own year-ordered series; NaN lands at each firm's edges;
    firm B's first-year lag1 must NOT pick up firm A's last-year value even
    though the two firms are adjacent once the frame is sorted."""
    p = pd.DataFrame({
        "firm_id": ["b", "b", "b", "a", "a", "a"],  # deliberately unsorted / interleaved
        "year": [2019, 2020, 2018, 2020, 2018, 2019],
        "iv4_lobby_activity": [20, 30, 10, 2, 0, 1],
        "iv5_lobby_reach": [200, 300, 100, 20, 0, 10],
    })
    p_before = p.copy(deep=True)
    out = ts.add_lag_columns(p)
    pd.testing.assert_frame_equal(p, p_before)  # input never mutated

    out = out.set_index(["firm_id", "year"])
    # firm a: 2018=0, 2019=1, 2020=2 -> lag1: 2018 NaN, 2019=0, 2020=1
    assert pd.isna(out.loc[("a", 2018), "iv4_lag1"])
    assert out.loc[("a", 2019), "iv4_lag1"] == 0
    assert out.loc[("a", 2020), "iv4_lag1"] == 1
    # firm a lead1: 2018=1, 2019=2, 2020 NaN
    assert out.loc[("a", 2018), "iv4_lead1"] == 1
    assert out.loc[("a", 2019), "iv4_lead1"] == 2
    assert pd.isna(out.loc[("a", 2020), "iv4_lead1"])
    # firm b: 2018=10, 2019=20, 2020=30 -> lag1: 2018 NaN (NOT firm a's 2020
    # value of 2 -- the no-cross-firm-leakage assertion), 2019=10, 2020=20
    assert pd.isna(out.loc[("b", 2018), "iv4_lag1"])
    assert out.loc[("b", 2019), "iv4_lag1"] == 10
    assert out.loc[("b", 2020), "iv4_lag1"] == 20
    # firm b lead1: 2018=20, 2019=30, 2020 NaN (not leaking into firm a's 2018)
    assert out.loc[("b", 2018), "iv4_lead1"] == 20
    assert out.loc[("b", 2019), "iv4_lead1"] == 30
    assert pd.isna(out.loc[("b", 2020), "iv4_lead1"])
    # iv5 mirrors iv4's alignment (same shift mechanics, different source col)
    assert out.loc[("a", 2019), "iv5_lag1"] == 0
    assert out.loc[("b", 2019), "iv5_lead1"] == 300


def test_iv_specs_lag_lead_entries_source_and_no_transform():
    for key in ("iv4_lag1", "iv5_lag1", "iv4_lead1", "iv5_lead1"):
        src, name, fn = ts.IV_SPECS[key]
        assert src == key == name
        assert fn is None


def test_build_design_on_lagged_panel_uses_lag_column_directly():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    lagged = ts.add_lag_columns(p)
    d = ts.build_design(lagged, dv="dv1", iv="iv4_lag1", spec="pooled", variant="A",
                        sample="bigtech")
    assert "iv4_lag1" in d.X.columns
    expected = lagged.loc[d.X.index, "iv4_lag1"].astype(float)
    pd.testing.assert_series_equal(d.X["iv4_lag1"], expected, check_names=False)
    # every firm loses exactly its first year to the lag NaN
    assert d.meta["nobs"] == len(p[p["sample"] == "bigtech"]) - 13


def test_build_design_dv2_raw_true_y_equals_raw_eur():
    """Step 1(d): dv2_raw=True bypasses DV_TRANSFORMS -- y is the untransformed
    dv2_fine_amount column (raw EUR), not the *1e-6 EUR-millions scaling every
    other dv2 design uses."""
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    d_raw = ts.build_design(p, dv="dv2", iv="iv2", spec="pooled", variant="A",
                            sample="bigtech", dv2_raw=True)
    d_scaled = ts.build_design(p, dv="dv2", iv="iv2", spec="pooled", variant="A",
                               sample="bigtech")
    pd.testing.assert_series_equal(
        d_raw.y, p.loc[d_raw.y.index, "dv2_fine_amount"].astype(float), check_names=False)
    # pin one fixture value directly against the raw panel column
    first_idx = d_raw.y.index[0]
    assert d_raw.y.loc[first_idx] == p.loc[first_idx, "dv2_fine_amount"]
    # same rows, but the scaled design's y is 1e-6x the raw design's y
    pd.testing.assert_series_equal(d_raw.y * 1e-6, d_scaled.y, check_names=False)
    assert d_raw.meta["dv_unit"] == "EUR (raw, R22 unit-dependence check)"


def test_build_design_dv2_raw_refuses_for_dv1():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    with pytest.raises(ts.DesignConstraintError, match="only meaningful for dv='dv2'"):
        ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A",
                        sample="bigtech", dv2_raw=True)
