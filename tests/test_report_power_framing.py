"""Tests for scripts/report_power_framing.py (Task 14, Major 1, spec
docs/superpowers/specs/2026-07-06-review-major-fixes-design.md sec 1/4a).

Covers the four pinned interface functions (worked example: the review's own
Major-1 numbers), main()'s footprint-IV cell selection + not_estimable/
CI-not-invertible handling, idempotency, and (skipif-guarded) structural pins
against the real committed outputs/ie/three_spec_results.csv +
data/ie/processed/combined_panel.csv.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy.stats import norm

import report_power_framing as rpf

REPO_ROOT = Path(__file__).resolve().parent.parent


# --- sd_iqr_of_iv -------------------------------------------------------


def _toy_panel():
    """Small synthetic panel matching combined_panel.csv's column names for
    the IVs this module touches. 6 bigtech rows + 2 control rows (control
    rows must never enter a sample='bigtech' computation); one bigtech row
    has iv2 missing (2025-style GNI* gap) and must be excluded from sd/iqr.
    """
    return pd.DataFrame({
        "firm_id": ["a", "a", "b", "b", "c", "c", "ctl1", "ctl2"],
        "sample": ["bigtech"] * 6 + ["control"] * 2,
        "iv2_receipts_over_gnistar": [0.01, 0.02, 0.03, 0.04, 0.05, np.nan, 0.5, 0.6],
        "iv1_ie_receipts": [1.0, np.e, np.e**2, np.e**3, 0.0, np.e**4, 10.0, 20.0],
        "iv3_ie_employment": [10, 20, 30, 40, 50, 60, 5, 5],
        "wedge_rev_per_emp": [100.0, 200.0, 300.0, 400.0, 500.0, 600.0, 1.0, 2.0],
    })


def test_sd_iqr_of_iv_applies_pp_transform_and_bigtech_filter():
    p = _toy_panel()
    sd, iqr = rpf.sd_iqr_of_iv(p, "iv2", sample="bigtech")
    # iv2_pp on the 5 finite bigtech rows (nan row + both control rows excluded)
    expected = pd.Series([0.01, 0.02, 0.03, 0.04, 0.05]) * 100.0
    assert sd == pytest.approx(expected.std())
    assert iqr == pytest.approx(expected.quantile(0.75) - expected.quantile(0.25))


def test_sd_iqr_of_iv_log_transform_drops_log_of_zero():
    p = _toy_panel()
    # iv1_ie_receipts has a bigtech row = 0.0 -> log(0) = -inf, must be excluded
    sd, iqr = rpf.sd_iqr_of_iv(p, "log_iv1", sample="bigtech")
    finite_logs = np.log(pd.Series([1.0, np.e, np.e**2, np.e**3, np.e**4]))
    assert sd == pytest.approx(finite_logs.std())
    assert iqr == pytest.approx(finite_logs.quantile(0.75) - finite_logs.quantile(0.25))


def test_sd_iqr_of_iv_wedge_untransformed():
    p = _toy_panel()
    sd, iqr = rpf.sd_iqr_of_iv(p, "wedge", sample="bigtech")
    vals = pd.Series([100.0, 200.0, 300.0, 400.0, 500.0, 600.0])
    assert sd == pytest.approx(vals.std())
    assert iqr == pytest.approx(vals.quantile(0.75) - vals.quantile(0.25))


def test_sd_iqr_of_iv_control_sample():
    p = _toy_panel()
    sd, iqr = rpf.sd_iqr_of_iv(p, "iv2", sample="control")
    vals = pd.Series([0.5, 0.6]) * 100.0
    assert sd == pytest.approx(vals.std())
    assert iqr == pytest.approx(vals.quantile(0.75) - vals.quantile(0.25))


# --- rate_ratio_ci --------------------------------------------------------


def test_rate_ratio_ci_worked_example_major1_numbers():
    """The review's own Major-1 numbers, pinned to 4 decimals."""
    lo, hi = rpf.rate_ratio_ci((-0.0335, 0.0488), 24.0)
    assert round(lo, 4) == 0.4475
    assert round(hi, 4) == 3.2259


def test_rate_ratio_ci_zero_coef_is_unity():
    lo, hi = rpf.rate_ratio_ci((0.0, 0.0), 10.0)
    assert lo == pytest.approx(1.0)
    assert hi == pytest.approx(1.0)


def test_rate_ratio_ci_scale_zero_collapses_to_unity():
    lo, hi = rpf.rate_ratio_ci((-1.0, 1.0), 0.0)
    assert lo == pytest.approx(1.0)
    assert hi == pytest.approx(1.0)


# --- mde -------------------------------------------------------------------


def test_mde_pinned_z_quantiles():
    """mde(1.0) = z_0.9 + z_0.8 = 1.2816 + 0.8416 = 2.1232 (scipy norm.ppf)."""
    assert round(rpf.mde(1.0), 4) == 2.1232
    assert rpf.mde(1.0) == pytest.approx(norm.ppf(0.9) + norm.ppf(0.8), abs=1e-9)


def test_mde_scales_linearly_with_se_eff():
    base = rpf.mde(1.0)
    assert rpf.mde(2.5) == pytest.approx(2.5 * base)
    assert rpf.mde(0.0) == pytest.approx(0.0)


def test_mde_respects_alpha_power_kwargs():
    custom = rpf.mde(1.0, alpha=0.10, power=0.90)
    expected = (norm.ppf(0.95) + norm.ppf(0.90)) * 1.0
    assert custom == pytest.approx(expected)


# --- equivalence_verdict -----------------------------------------------


def test_equivalence_verdict_within():
    assert rpf.equivalence_verdict((0.9, 1.1)) == "within"


def test_equivalence_verdict_exceeds():
    assert rpf.equivalence_verdict((0.45, 3.2)) == "exceeds"


def test_equivalence_verdict_boundary_inclusive():
    assert rpf.equivalence_verdict((0.80, 1.25)) == "within"


def test_equivalence_verdict_exceeds_on_lower_bound_only():
    assert rpf.equivalence_verdict((0.5, 1.0)) == "exceeds"


def test_equivalence_verdict_custom_region():
    assert rpf.equivalence_verdict((0.5, 1.5), region=(0.4, 1.6)) == "within"


# --- main() --------------------------------------------------------------


def _write_synth_inputs(tmp_path):
    """A synthetic results.csv covering: the confirmatory cell (finite CI,
    exceeds the region on these numbers), an ordinary exploratory cell with a
    finite CI, a CI-not-invertible exploratory cell (coef present, ci80 NaN),
    a fully not_estimable cell (coef NaN too), and two DISTRACTOR rows that
    main() must exclude: an r1.-prefixed robustness rung sharing (iv2,
    pooled, A) with the confirmatory cell, and a primary iv4 (lobbying, not
    footprint) pooled.A row.
    """
    rows = [
        dict(run_id="primary.dv1.iv2.pooled.A", role="confirmatory", dv="dv1", iv="iv2",
             spec="pooled", variant="A", coef=0.006293, ci80_lo=-0.0056, ci80_hi=0.050943,
             notes=""),
        dict(run_id="primary.dv1.log_iv1.pooled.A", role="exploratory", dv="dv1", iv="log_iv1",
             spec="pooled", variant="A", coef=0.301919, ci80_lo=-0.032166, ci80_hi=0.589895,
             notes=""),
        dict(run_id="primary.dv1.log_iv3.fe.A", role="exploratory", dv="dv1", iv="log_iv3",
             spec="fe", variant="A", coef=3.627078, ci80_lo=np.nan, ci80_hi=np.nan,
             notes="CI not invertible (weak identification / non-monotone p(b0))"),
        dict(run_id="primary.dv2.log_iv1.fe.A", role="exploratory", dv="dv2", iv="log_iv1",
             spec="fe", variant="A", coef=np.nan, ci80_lo=np.nan, ci80_hi=np.nan,
             notes="not_estimable: ValueError: NaN, inf or invalid value detected in weights"),
        dict(run_id="r1.dv1.iv2.pooled.A", role="exploratory", dv="dv1", iv="iv2",
             spec="pooled", variant="A", coef=0.5, ci80_lo=-0.1, ci80_hi=0.9, notes=""),
        dict(run_id="primary.dv1.iv4.pooled.A", role="exploratory", dv="dv1", iv="iv4",
             spec="pooled", variant="A", coef=0.02, ci80_lo=-0.01, ci80_hi=0.05, notes=""),
    ]
    results = pd.DataFrame(rows)
    results_path = tmp_path / "three_spec_results.csv"
    results.to_csv(results_path, index=False)

    panel = _toy_panel()
    # extend so log_iv3/log_iv1 both have enough finite rows post-transform
    panel_path = tmp_path / "combined_panel.csv"
    panel.to_csv(panel_path, index=False)
    return results_path, panel_path


def test_main_writes_confirmatory_cell_first_with_verdict_sentence(tmp_path):
    results_path, panel_path = _write_synth_inputs(tmp_path)
    out_path = tmp_path / "three_spec_power.md"
    rpf.main(["--results", str(results_path), "--panel", str(panel_path),
             "--out", str(out_path)])
    text = out_path.read_text()
    assert "primary.dv1.iv2.pooled.A" in text
    conf_idx = text.index("primary.dv1.iv2.pooled.A")
    log_iv1_idx = text.index("primary.dv1.log_iv1.pooled.A")
    assert conf_idx < log_iv1_idx
    # one of the two pre-specified verbatim sentences must appear
    assert ("H1 verdict: underpowered null; H2's first conjunct not certified." in text
           or "H1 verdict: equivalence certified" in text)
    # region + provenance stated
    assert "0.80" in text and "1.25" in text
    assert "2026-07-06" in text


def test_main_excludes_non_footprint_and_non_primary_distractors(tmp_path):
    results_path, panel_path = _write_synth_inputs(tmp_path)
    out_path = tmp_path / "three_spec_power.md"
    rpf.main(["--results", str(results_path), "--panel", str(panel_path),
             "--out", str(out_path)])
    text = out_path.read_text()
    assert "r1.dv1.iv2.pooled.A" not in text
    assert "primary.dv1.iv4.pooled.A" not in text


def test_main_reports_ci_not_invertible_row_with_nan_mde_and_reason(tmp_path):
    results_path, panel_path = _write_synth_inputs(tmp_path)
    out_path = tmp_path / "three_spec_power.md"
    rpf.main(["--results", str(results_path), "--panel", str(panel_path),
             "--out", str(out_path)])
    text = out_path.read_text()
    assert "primary.dv1.log_iv3.fe.A" in text
    assert "CI not invertible" in text


def test_main_reports_not_estimable_row(tmp_path):
    results_path, panel_path = _write_synth_inputs(tmp_path)
    out_path = tmp_path / "three_spec_power.md"
    rpf.main(["--results", str(results_path), "--panel", str(panel_path),
             "--out", str(out_path)])
    text = out_path.read_text()
    assert "primary.dv2.log_iv1.fe.A" in text
    assert "not_estimable" in text


def test_main_is_idempotent(tmp_path):
    results_path, panel_path = _write_synth_inputs(tmp_path)
    out_a = tmp_path / "a.md"
    out_b = tmp_path / "b.md"
    rpf.main(["--results", str(results_path), "--panel", str(panel_path), "--out", str(out_a)])
    rpf.main(["--results", str(results_path), "--panel", str(panel_path), "--out", str(out_b)])
    assert out_a.read_text() == out_b.read_text()


# --- Real-output structural pins (Task 14 confirmatory finding) ------------

REAL_RESULTS = REPO_ROOT / "outputs" / "ie" / "three_spec_results.csv"
REAL_PANEL = REPO_ROOT / "data" / "ie" / "processed" / "combined_panel.csv"


@pytest.mark.skipif(not (REAL_RESULTS.exists() and REAL_PANEL.exists()),
                    reason="real outputs/panel not generated")
def test_real_confirmatory_cell_sd_iqr_pinned():
    panel = pd.read_csv(REAL_PANEL)
    sd, iqr = rpf.sd_iqr_of_iv(panel, "iv2", sample="bigtech")
    assert sd == pytest.approx(23.04280449557237, abs=1e-6)
    assert iqr == pytest.approx(25.778493040466284, abs=1e-6)


@pytest.mark.skipif(not (REAL_RESULTS.exists() and REAL_PANEL.exists()),
                    reason="real outputs/panel not generated")
def test_real_confirmatory_cell_verdict_is_exceeds():
    """The Task-14 finding: at these numbers the confirmatory cell's per-SD
    rate-ratio CI does NOT fit inside [0.80, 1.25] -- an underpowered null,
    not a certified equivalence. This pin is the whole point of the task; if
    it ever flips, the change must be deliberate (CP2 diff / re-run), not
    silent drift."""
    results = pd.read_csv(REAL_RESULTS)
    panel = pd.read_csv(REAL_PANEL)
    row = results[results["run_id"] == rpf.CONFIRMATORY_RUN_ID].iloc[0]
    sd, _ = rpf.sd_iqr_of_iv(panel, "iv2", sample="bigtech")
    rr = rpf.rate_ratio_ci((row["ci80_lo"], row["ci80_hi"]), sd)
    assert rpf.equivalence_verdict(rr) == "exceeds"


@pytest.mark.skipif(not (REAL_RESULTS.exists() and REAL_PANEL.exists()),
                    reason="real outputs/panel not generated")
def test_real_main_runs_and_emits_confirmatory_sentence(tmp_path):
    out_path = tmp_path / "three_spec_power.md"
    rpf.main(["--results", str(REAL_RESULTS), "--panel", str(REAL_PANEL),
             "--out", str(out_path)])
    text = out_path.read_text()
    assert "H1 verdict: underpowered null; H2's first conjunct not certified." in text
