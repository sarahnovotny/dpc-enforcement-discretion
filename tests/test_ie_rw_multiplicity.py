"""Romano-Wolf step-down multiplicity tests.

Fixture-driven (toy_panel + tiny hand-built results frames) except the last
block, which pins the committed real outputs -- the same split
test_ie_three_spec.py / test_run_three_spec.py use.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import ie_rw_multiplicity as rw
import ie_three_spec as ts
from run_three_spec_analysis import CONFIRMATORY_RUN_ID

REPO_ROOT = Path(__file__).resolve().parent.parent
REAL_CSV = REPO_ROOT / "outputs" / "ie" / "three_spec_multiplicity.csv"
REAL_MD = REPO_ROOT / "outputs" / "ie" / "three_spec_multiplicity.md"


# --- Family selection -------------------------------------------------------


def _fake_results():
    """A tiny stand-in for three_spec_results.csv covering every selection branch."""
    return pd.DataFrame([
        # in family: bootstrap inference with a p
        {"run_id": "primary.dv1.iv2.pooled.A", "reps": 9999, "p_wcb_webb": 0.51,
         "notes": "some caveat"},
        {"run_id": "primary.dv1.iv4.fe.A", "reps": 9999, "p_wcb_webb": 0.08,
         "notes": ""},
        # excluded: analytic p (gee), reps = 0
        {"run_id": "primary.dv1.iv2.re.A", "reps": 0, "p_wcb_webb": 0.6865,
         "notes": "analytic p: Mancl-DeRouen bias-reduced sandwich, t(G-1) reference"},
        # excluded: analytic p AND no p at all
        {"run_id": "primary.dv1.iv2.re.B", "reps": 0, "p_wcb_webb": np.nan,
         "notes": "gee_degenerate_cov | analytic p: Mancl-DeRouen ..."},
        # excluded: not_estimable (blank reps/p)
        {"run_id": "primary.dv2.log_iv1.fe.A", "reps": np.nan, "p_wcb_webb": np.nan,
         "notes": "not_estimable: LinAlgError: Singular matrix"},
        # excluded: bootstrap cell whose observed t was non-finite
        {"run_id": "primary.dv2.wedge.fe.A", "reps": 9999, "p_wcb_webb": np.nan,
         "notes": "p undefined: observed t non-finite (degenerate variance)"},
        # not primary at all -- never a family member
        {"run_id": "verdict.dv1.iv2", "reps": "", "p_wcb_webb": np.nan, "notes": ""},
        {"run_id": "r1.dv1.iv2.pooled.A", "reps": 9999, "p_wcb_webb": 0.02, "notes": ""},
        {"run_id": "r6.dv1.iv2.pooled.A", "reps": 9999, "p_wcb_webb": 0.01, "notes": ""},
    ])


def test_select_family_keeps_only_primary_bootstrap_cells():
    family, exclusions = rw.select_family(_fake_results())
    assert list(family["run_id"]) == ["primary.dv1.iv2.pooled.A", "primary.dv1.iv4.fe.A"]
    # robustness-ladder and verdict rows never enter, however small their p
    assert not family["run_id"].str.startswith(("r1.", "r6.", "verdict.")).any()


def test_select_family_exclusions_are_counted_and_partition_the_primary_rows():
    results = _fake_results()
    family, exclusions = rw.select_family(results)
    counts = {label: len(frame) for label, frame in exclusions}
    assert sum(counts.values()) + len(family) == \
        int(results["run_id"].str.startswith("primary.").sum())
    labels = list(counts)
    assert counts[labels[0]] == 1   # not_estimable
    assert counts[labels[1]] == 2   # reps = 0 analytic (re.A and re.B)
    assert counts[labels[2]] == 1   # bootstrap cell with undefined p
    # a row that is BOTH not_estimable and reps<=0 is reported once, as not_estimable
    ne_ids = list(exclusions[0][1]["run_id"])
    assert ne_ids == ["primary.dv2.log_iv1.fe.A"]
    assert "primary.dv2.log_iv1.fe.A" not in set(exclusions[1][1]["run_id"])


def test_run_rejects_a_family_below_the_committed_floor():
    """MIN_FAMILY_SIZE is a fail-loud guard on the FILTER, not on the data."""
    with pytest.raises(rw.MultiplicityError, match="below the committed floor"):
        rw.run(ts.toy_panel(), _fake_results(), reps=99, seed=1)


# --- Step-down algebra (pure, no fitting) -----------------------------------


def _toy_stats(seed=0, n_cells=6, reps=400):
    rng = np.random.default_rng(seed)
    t_star = rng.standard_normal((n_cells, reps))
    t_obs = rng.standard_normal(n_cells) * 1.5
    return t_obs, t_star


def test_adjusted_p_is_monotone_in_the_stepdown_ordering():
    t_obs, t_star = _toy_stats()
    p_unadj, p_adj, order = rw.romano_wolf_adjust(t_obs, t_star)
    ordered = p_adj[order]
    assert np.all(np.diff(ordered) >= 0)
    # the ordering is |t_obs| descending
    assert np.all(np.diff(np.abs(t_obs)[order]) <= 0)


def test_adjusted_p_never_below_its_own_unadjusted_p():
    for seed in range(5):
        t_obs, t_star = _toy_stats(seed=seed)
        p_unadj, p_adj, _ = rw.romano_wolf_adjust(t_obs, t_star)
        assert np.all(p_adj >= p_unadj - 1e-12)


def test_single_hypothesis_adjustment_is_the_unadjusted_p():
    """With one cell in the family the max-T step is that cell's own statistic."""
    t_obs, t_star = _toy_stats(n_cells=1)
    p_unadj, p_adj, _ = rw.romano_wolf_adjust(t_obs, t_star)
    assert p_adj[0] == pytest.approx(p_unadj[0])


def test_adjusted_p_respects_the_bootstrap_floor_and_ceiling():
    t_obs, t_star = _toy_stats()
    _, p_adj, _ = rw.romano_wolf_adjust(t_obs, t_star)
    reps = t_star.shape[1]
    assert p_adj.min() >= 1.0 / (1.0 + reps)
    assert p_adj.max() <= 1.0


def test_romano_wolf_rejects_non_finite_statistics():
    t_obs, t_star = _toy_stats()
    bad = t_star.copy()
    bad[2, 7] = np.inf
    with pytest.raises(rw.MultiplicityError, match="non-finite bootstrap"):
        rw.romano_wolf_adjust(t_obs, bad)
    bad_obs = t_obs.copy()
    bad_obs[1] = np.nan
    with pytest.raises(rw.MultiplicityError, match="non-finite observed"):
        rw.romano_wolf_adjust(bad_obs, t_star)


def test_drop_invalid_draws_removes_a_draw_from_every_cell_jointly():
    stats = [{"t_star": np.ones(6)}, {"t_star": np.array([1., np.nan, 1., 1., 1., 1.])}]
    t_star, n_dropped = rw.drop_invalid_draws(stats)
    assert n_dropped == 1
    assert t_star.shape == (2, 5)          # the column is gone from BOTH cells
    assert np.isfinite(t_star).all()


# --- Shared draws + determinism on real designs ------------------------------


def _toy_family_frame(panel, cells, reps, seed):
    """Run `cells` through the driver's own machinery to get a results-frame shaped
    like three_spec_results.csv, so select_family/cell_statistics see real input."""
    import run_three_spec_analysis as drv
    rows = []
    for dv, iv, spec, variant in cells:
        row, _, _, _ = drv._run_cell(panel, dv, iv, spec, variant, "bigtech",
                                     reps, reps, seed,
                                     run_id=f"primary.{dv}.{iv}.{spec}.{variant}")
        rows.append(row)
    return pd.DataFrame(rows)


TOY_CELLS = [("dv1", "iv2", "pooled", "A"), ("dv1", "iv4", "pooled", "A"),
             ("dv1", "iv5", "pooled", "A"), ("dv1", "iv2", "fe", "A"),
             ("dv2", "iv2", "pooled", "A")]


@pytest.fixture(scope="module")
def toy_setup():
    panel = ts.toy_panel(seed=3, beta_iv2=0.02)
    results = _toy_family_frame(panel, TOY_CELLS, reps=199, seed=1)
    return panel, results


def test_shared_draws_are_deterministic_under_a_fixed_seed(toy_setup, monkeypatch):
    """Same seed twice -> byte-identical adjusted p vector."""
    panel, results = toy_setup
    monkeypatch.setattr(rw, "MIN_FAMILY_SIZE", 1)
    a = rw.run(panel, results, reps=199, seed=1)[0]
    b = rw.run(panel, results, reps=199, seed=1)[0]
    pd.testing.assert_frame_equal(a, b)
    assert np.array_equal(a["p_rw_adjusted"].to_numpy(), b["p_rw_adjusted"].to_numpy())


def test_a_different_seed_changes_the_draws(toy_setup):
    """Determinism is seed-determinism, not a constant: the shared matrix and the
    statistics read out of it move when the seed does. Checked below the `run`
    boundary, since a fresh seed deliberately fails run's grid-agreement guard."""
    panel, results = toy_setup
    labels = rw.big_tech_labels(panel)
    label_index = {f: i for i, f in enumerate(labels)}
    row = results[results["run_id"] == CONFIRMATORY_RUN_ID].iloc[0]
    w1 = ts.draw_weights(len(labels), 199, "webb", 1)
    w7 = ts.draw_weights(len(labels), 199, "webb", 7)
    assert not np.array_equal(w1, w7)
    s1 = rw.cell_statistics(panel, row, w1, label_index)
    s7 = rw.cell_statistics(panel, row, w7, label_index)
    assert s1["t_obs"] == pytest.approx(s7["t_obs"])       # observed t is seed-free
    assert not np.array_equal(s1["t_star"], s7["t_star"])  # the bootstrap draws are not


def test_full_family_adjusted_p_dominates_unadjusted_and_is_flagged(toy_setup, monkeypatch):
    panel, results = toy_setup
    monkeypatch.setattr(rw, "MIN_FAMILY_SIZE", 1)
    table = rw.run(panel, results, reps=199, seed=1)[0]
    assert len(table) == len(TOY_CELLS)
    assert (table["p_rw_adjusted"] >= table["p_shared_unadj"] - 1e-12).all()
    assert table["p_rw_adjusted"].is_monotonic_increasing      # output sort order
    assert table["confirmatory_flag"].sum() == 1
    conf = table[table["confirmatory_flag"]].iloc[0]
    assert conf["run_id"] == CONFIRMATORY_RUN_ID


def test_weight_subvector_is_keyed_by_firm_label_not_position(toy_setup):
    """A cell retaining fewer than 13 clusters must read the columns of the firms it
    actually retains -- not the first G columns of the shared matrix."""
    panel, _ = toy_setup
    labels = rw.big_tech_labels(panel)
    label_index = {f: i for i, f in enumerate(labels)}
    weights = ts.draw_weights(len(labels), 199, "webb", 1)

    # drop two firms from the panel so the rebuilt design retains 11 clusters
    dropped = ("alibaba", "meta")
    trimmed = panel[~panel["firm_id"].isin(dropped)]
    design = ts.build_design(trimmed, dv="dv1", iv="iv2", spec="pooled", variant="A",
                             sample="bigtech")
    retained = sorted(design.cluster.unique())
    assert len(retained) == len(labels) - len(dropped)
    cols = [label_index[f] for f in retained]
    assert cols != list(range(len(retained)))          # positional slicing would differ

    row = pd.Series({"run_id": "primary.dv1.iv2.pooled.A", "estimator": "ppml",
                     "sample": "bigtech", "dv": "dv1", "iv": "iv2", "spec": "pooled",
                     "variant": "A", "wcb_clusters": len(retained), "coef": np.nan})
    stats = rw.cell_statistics(trimmed, row, weights, label_index)
    coef_name = design.meta["iv_col"]
    expected = ts._t_stats(*ts._restricted_scores(design, "ppml", coef_name, 0.0),
                           weights[:, cols])
    assert np.allclose(stats["t_star"], expected)
    # and the positional slice is a genuinely different vector
    wrong = ts._t_stats(*ts._restricted_scores(design, "ppml", coef_name, 0.0),
                        weights[:, :len(retained)])
    assert not np.allclose(stats["t_star"], wrong)


def test_cell_statistics_fails_loud_on_a_mismatched_rebuild(toy_setup):
    panel, _ = toy_setup
    labels = rw.big_tech_labels(panel)
    label_index = {f: i for i, f in enumerate(labels)}
    weights = ts.draw_weights(len(labels), 199, "webb", 1)
    base = {"run_id": "primary.dv1.iv2.pooled.A", "estimator": "ppml",
            "sample": "bigtech", "dv": "dv1", "iv": "iv2", "spec": "pooled",
            "variant": "A", "wcb_clusters": 13, "coef": np.nan}

    bad_clusters = pd.Series({**base, "wcb_clusters": 12})
    with pytest.raises(rw.MultiplicityError, match="wcb_clusters"):
        rw.cell_statistics(panel, bad_clusters, weights, label_index)

    bad_coef = pd.Series({**base, "coef": 999.0})
    with pytest.raises(rw.MultiplicityError, match="refit coefficient"):
        rw.cell_statistics(panel, bad_coef, weights, label_index)

    bad_est = pd.Series({**base, "estimator": "gee"})
    with pytest.raises(rw.MultiplicityError, match="score-WCB covers"):
        rw.cell_statistics(panel, bad_est, weights, label_index)

    bad_sample = pd.Series({**base, "sample": "combined"})
    with pytest.raises(rw.MultiplicityError, match="Big Tech firm"):
        rw.cell_statistics(panel, bad_sample, weights, label_index)


def test_p_agreement_guard_blocks_a_wrong_rebuild():
    table = pd.DataFrame({"run_id": ["a", "b"], "p_grid": [0.10, 0.50],
                          "p_shared_unadj": [0.105, 0.90]})
    with pytest.raises(rw.MultiplicityError, match="BLOCKED"):
        rw.check_p_agreement(table, tol=0.02)
    ok = pd.DataFrame({"run_id": ["a"], "p_grid": [0.10], "p_shared_unadj": [0.105]})
    assert rw.check_p_agreement(ok, tol=0.02) == pytest.approx(0.005)


# --- Structural pins on the committed real outputs ---------------------------

# Filled from the 2026-08-02 real run (reps 9999, seed 20260704) on the
# committed outputs/ie/three_spec_results.csv: 60 primary rows, of which 24 are
# analytic-p `re` cells and 1 is not_estimable, leaving 35 score-WCB cells.
EXPECTED_FAMILY_N = 35
EXPECTED_CSV_COLUMNS = ["run_id", "coef", "t_obs", "p_grid", "p_shared_unadj",
                        "p_rw_adjusted", "confirmatory_flag"]

# Literal headline pins (review2 final-fix pass, M-8). These three adjusted
# p-values are quoted verbatim in draft/thesis.md (§4.3 and Appendix D) and in
# draft/thesis_numbers.md, so a regeneration that drifts them must fail here
# rather than silently detach the thesis from its artifact. Values are the
# committed 2026-08-02 run (Webb weights, reps 9,999, seed 20260704).
PIN_MIN_ADJUSTED_P = 0.5653            # family minimum, primary.dv1.iv5.pooled.B
PIN_MIN_ADJUSTED_P_RUN_ID = "primary.dv1.iv5.pooled.B"
PIN_SMALLEST_UNADJ_P = 0.0361          # family's smallest unadjusted p ...
PIN_SMALLEST_UNADJ_RUN_ID = "primary.dv1.iv5.pooled.A"
PIN_SMALLEST_UNADJ_ADJUSTED_P = 0.8164  # ... which adjusts to this
PIN_CONFIRMATORY_UNADJ_P = 0.5103
PIN_CONFIRMATORY_ADJUSTED_P = 0.9992


@pytest.mark.skipif(not REAL_CSV.exists(), reason="real outputs not generated")
def test_real_multiplicity_csv_structural_pins():
    df = pd.read_csv(REAL_CSV)
    assert list(df.columns) == EXPECTED_CSV_COLUMNS
    assert len(df) == EXPECTED_FAMILY_N
    assert df["run_id"].str.startswith("primary.").all()
    assert df["run_id"].is_unique
    assert df["p_rw_adjusted"].is_monotonic_increasing
    assert (df["p_rw_adjusted"] >= df["p_shared_unadj"] - 1e-12).all()
    assert (df["p_shared_unadj"] - df["p_grid"]).abs().max() <= rw.P_AGREEMENT_TOL
    assert df["confirmatory_flag"].sum() == 1
    assert df.loc[df["confirmatory_flag"], "run_id"].iloc[0] == CONFIRMATORY_RUN_ID


@pytest.mark.skipif(not (REAL_CSV.exists() and REAL_MD.exists()),
                    reason="real outputs not generated")
def test_real_multiplicity_md_matches_the_csv():
    df = pd.read_csv(REAL_CSV)
    md = REAL_MD.read_text()
    assert rw.FAMILY_DEFINITION in md
    assert f"**Family size: N = {len(df)}**" in md
    assert "Romano & Wolf (2005) step-down max-T" in md
    assert "Kline & Santos 2012" in md
    assert "Webb six-point weights, reps = 9,999, seed 20260704" in md
    assert CONFIRMATORY_RUN_ID in md
    # both headline numbers are stated, at the values the CSV carries
    expl = df[~df["confirmatory_flag"]]
    assert f"**{df['p_rw_adjusted'].min():.4f}**" in md
    assert f"**{expl['p_rw_adjusted'].min():.4f}**" in md
    # every family run_id is rendered in the table
    for run_id in df["run_id"]:
        assert run_id in md


@pytest.mark.skipif(not REAL_CSV.exists(), reason="real outputs not generated")
def test_real_multiplicity_headline_p_values_are_pinned_literally():
    """The three p-values the thesis quotes are pinned as literals.

    test_real_multiplicity_md_matches_the_csv only checks md/CSV agreement, so
    a drifted regeneration would move both together and stay green while the
    thesis prose went stale. These assertions are the tripwire."""
    df = pd.read_csv(REAL_CSV).set_index("run_id")

    assert df["p_rw_adjusted"].min() == pytest.approx(PIN_MIN_ADJUSTED_P, abs=1e-4)
    assert df["p_rw_adjusted"].idxmin() == PIN_MIN_ADJUSTED_P_RUN_ID

    smallest_unadj = df["p_shared_unadj"].idxmin()
    assert smallest_unadj == PIN_SMALLEST_UNADJ_RUN_ID
    assert df.loc[smallest_unadj, "p_shared_unadj"] == pytest.approx(
        PIN_SMALLEST_UNADJ_P, abs=1e-4)
    assert df.loc[smallest_unadj, "p_rw_adjusted"] == pytest.approx(
        PIN_SMALLEST_UNADJ_ADJUSTED_P, abs=1e-4)

    conf = df.loc[CONFIRMATORY_RUN_ID]
    assert bool(conf["confirmatory_flag"]) is True
    assert conf["p_shared_unadj"] == pytest.approx(PIN_CONFIRMATORY_UNADJ_P, abs=1e-4)
    assert conf["p_rw_adjusted"] == pytest.approx(PIN_CONFIRMATORY_ADJUSTED_P, abs=1e-4)


@pytest.mark.skipif(not REAL_MD.exists(), reason="real outputs not generated")
def test_real_multiplicity_md_states_the_pinned_headline_p_values():
    """The rendered markdown prints the same three literals the thesis quotes."""
    md = REAL_MD.read_text()
    assert f"**{PIN_MIN_ADJUSTED_P:.4f}** (`{PIN_MIN_ADJUSTED_P_RUN_ID}`)" in md
    assert (f"(`{PIN_SMALLEST_UNADJ_RUN_ID}`, p = {PIN_SMALLEST_UNADJ_P:.4f}) "
            f"adjusts to {PIN_SMALLEST_UNADJ_ADJUSTED_P:.4f}." in md)
    assert (f"unadjusted p {PIN_CONFIRMATORY_UNADJ_P:.4f}, "
            f"adjusted p {PIN_CONFIRMATORY_ADJUSTED_P:.4f}." in md)


@pytest.mark.skipif(not REAL_CSV.exists(), reason="real outputs not generated")
def test_real_multiplicity_family_matches_the_results_grid():
    """The committed family is exactly what select_family picks off the committed grid."""
    results = pd.read_csv(REPO_ROOT / "outputs" / "ie" / "three_spec_results.csv")
    family, exclusions = rw.select_family(results)
    df = pd.read_csv(REAL_CSV)
    assert set(family["run_id"]) == set(df["run_id"])
    assert len(family) == EXPECTED_FAMILY_N
    assert len(family) + sum(len(f) for _, f in exclusions) == 60
