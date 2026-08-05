# Three-Spec Analysis Implementation Plan

> **EXECUTED 2026-07-04/05 (PROCESS_LOG entry 50); retained as history.** Two elements of this plan were superseded during execution — the spec of record (`docs/superpowers/specs/2026-07-04-three-spec-analysis-design.md`) carries the current versions: (1) Task 2's FE attrition set included `ols_log1p`; attrition is **Poisson-family (ppml/negbin) only** as of `76fd24a` (spec §2d, entry 50.4 — all-zero firms are informative in OLS). (2) The not_estimable policy, ctl3 contrast encoding, and `wcb_clusters` stamp were added by spec amendments `3d52d1a`/`16f44a7` after the real-panel run surfaced them.

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Run the dissertation's committed three-specification analysis (pooled / firm-FE+year-FE / RE; Spec A/B; PPML primary; wild-cluster-bootstrap inference) on `data/ie/processed/combined_panel.csv` and write the primary + robustness result tables.

**Architecture:** One tested estimation module (`scripts/ie_three_spec.py`) holding spec builders with fail-loud design-constraint guards, estimator wrappers, and a score wild-cluster bootstrap; one driver (`scripts/run_three_spec_analysis.py`) that runs the primary grid and robustness ladder R1–R9 and writes three output artifacts. Tests extend the existing 85-test pytest suite via `tests/conftest.py`'s `scripts/` sys.path convention.

**Tech Stack:** Python 3.12 (`~/Github/python3.12-venv`), pandas, numpy, statsmodels 0.14 (GLM Poisson, OLS, NegativeBinomial, GEE), `wildboottest` (new dependency), tabulate, pytest.

## Global Constraints

- Spec of record: `docs/superpowers/specs/2026-07-04-three-spec-analysis-design.md`. The panel is **frozen at the entry-49 state** — no data collection, no panel regeneration.
- Branch: `thesis/three-spec-analysis`. **Explicit git paths only — never `git add -A`** (shared repo; auto-memory rule).
- Headline sample: `sample == "bigtech"` (104 rows). Combined sample (136 rows) appears **only** in R6.
- Fail-loud guards (all tested): ctl1 and ctl3 never co-enter; ctl2 never co-enters with year FE; combined-sample runs never include ctl1; ctl3 never enters a bigtech-only design; firm-FE Spec B refuses to run.
- Every results row carries: N, retained firms, cluster count, bootstrap reps, seed, weight type.
- Bootstrap: seed **20260704**, p-values at **9999** reps (Rademacher AND Webb), 80% CIs by test inversion at **1999** reps (Webb).
- All model fits and bootstrap draws are deterministic; the driver is idempotent (re-run ⇒ byte-identical outputs).
- Run every pytest invocation from the repo root (`~/Github/research/ASDS_thesis`) with the venv active: `source ~/Github/python3.12-venv/bin/activate`.

## File Structure

| File | Responsibility |
|---|---|
| `scripts/ie_three_spec.py` | Module: transforms, `build_design` + guards, `fit_model`, score-WCB (p-value + CI), `wildboottest` adapter, divergence verdicts, caveat constants, row/markdown/CSV formatters |
| `scripts/run_three_spec_analysis.py` | Driver: primary grid + R1–R9 + descriptives → `outputs/ie/three_spec_primary.md`, `outputs/ie/three_spec_robustness.md`, `outputs/ie/three_spec_results.csv` |
| `tests/test_ie_three_spec.py` | Module tests (guards, design matrices, estimators, FE attrition, WCB) |
| `tests/test_run_three_spec.py` | Driver smoke test on fixture panel + real-output structural pins |
| `REPRODUCE.md` | Stage 16 |

---

### Task 1: Branch, dependency, design builder with guards

**Files:**
- Create: `scripts/ie_three_spec.py`
- Create: `tests/test_ie_three_spec.py`

**Interfaces:**
- Produces: `DesignConstraintError`; `Design` dataclass (`y: pd.Series`, `X: pd.DataFrame`, `cluster: pd.Series`, `meta: dict`); `build_design(panel, dv, iv, spec, variant, sample) -> Design`; `IV_SPECS`, `CONTROL_COLS`, `toy_panel(seed=0, beta_iv2=0.0) -> pd.DataFrame` (test fixture factory, exported for reuse).

- [ ] **Step 1: Create branch and install dependency**

```bash
cd ~/Github/research/ASDS_thesis && git checkout -b thesis/three-spec-analysis
source ~/Github/python3.12-venv/bin/activate && pip install wildboottest && pip show wildboottest | head -3
python -c "import wildboottest; print(getattr(wildboottest, '__version__', 'installed'))"
```
Expected: version prints. If the install fails on numpy/numba compatibility, STOP and report — do not work around silently (spec commits to this package for OLS WCB).

- [ ] **Step 2: Write failing tests for `build_design` + guards**

`tests/test_ie_three_spec.py`:

```python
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


def test_build_design_fe_has_firm_and_year_dummies_no_ctl():
    d = ts.build_design(ts.toy_panel(), dv="dv1", iv="iv2", spec="fe", variant="A", sample="bigtech")
    assert any(c.startswith("firm_") for c in d.X.columns)
    assert any(c.startswith("year_") for c in d.X.columns)
    assert "log_ctl2_budget" not in d.X.columns and "ctl5_dpc_lsa_flag" not in d.X.columns


def test_guard_fe_variant_B_refuses():
    with pytest.raises(ts.DesignConstraintError):
        ts.build_design(ts.toy_panel(), dv="dv1", iv="iv2", spec="fe", variant="B", sample="bigtech")


def test_guard_combined_B_uses_ctl3_not_ctl1():
    d = ts.build_design(ts.toy_panel(), dv="dv1", iv="iv2", spec="pooled", variant="B", sample="combined")
    assert "ctl3_oss_share" in d.X.columns and "log_ctl1" not in d.X.columns


def test_guard_ctl3_on_bigtech_refuses():
    with pytest.raises(ts.DesignConstraintError):
        ts.build_design(ts.toy_panel(), dv="dv1", iv="iv2", spec="pooled", variant="B",
                        sample="bigtech", ctl2_col="ctl2_dpc_budget", force_ctl3=True)


def test_listwise_deletion_and_meta_counts():
    p = ts.toy_panel()
    p.loc[p["year"] == 2025, "iv2_receipts_over_gnistar"] = np.nan  # mimic CSO hole
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A", sample="bigtech")
    assert d.meta["nobs"] == len(d.y) and (d.X.index == d.y.index).all()
    assert 2025 not in set(p.loc[d.y.index, "year"])
```

Notes for the implementer: `force_ctl3=True` is a test-only escape hatch — `build_design` normally *derives* the control set and must raise if derivation would put ctl3 in a bigtech design or ctl1 in a combined design; the flag lets the guard itself be exercised.

- [ ] **Step 3: Run tests, verify they fail**

```bash
pytest tests/test_ie_three_spec.py -v 2>&1 | tail -5
```
Expected: FAIL / ERROR with `ModuleNotFoundError: No module named 'ie_three_spec'`.

- [ ] **Step 4: Implement the module skeleton**

`scripts/ie_three_spec.py`:

```python
"""Three-spec analysis module (spec: docs/superpowers/specs/2026-07-04-three-spec-analysis-design.md).

Design builders with fail-loud constraint guards, estimator wrappers, score
wild-cluster bootstrap (Kline & Santos 2012), divergence verdicts, formatters.
Panel of record: data/ie/processed/combined_panel.csv (entry-49 state, frozen).
"""
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

SEED = 20260704
REPS_P = 9999
REPS_CI = 1999

DV_COLS = {"dv1": "dv1_enf_count", "dv2": "dv2_fine_amount"}

# iv key -> (source column, derived name, transform)
IV_SPECS = {
    "iv2":     ("iv2_receipts_over_gnistar", "iv2_pp",   lambda s: s * 100.0),  # pp of GNI*
    "iv2_gdp": ("iv2_gdp",                   "iv2gdp_pp", lambda s: s * 100.0),  # R3 variant
    "log_iv1": ("iv1_ie_receipts",           "log_iv1",  np.log),
    "log_iv3": ("iv3_ie_employment",         "log_iv3",  np.log),
    "iv4":     ("iv4_lobby_activity",        "iv4",      None),
    "iv5":     ("iv5_lobby_reach",           "iv5",      None),
    "wedge":   ("wedge_rev_per_emp",         "wedge",    None),  # th EUR / employee
}

CONTROL_COLS = {
    "ctl5": ("ctl5_dpc_lsa_flag", "ctl5_dpc_lsa_flag", None),
    "ctl1": ("ctl1_global_size",  "log_ctl1",          np.log),
    "ctl2_budget":    ("ctl2_dpc_budget",    "log_ctl2_budget",    np.log),
    "ctl2_headcount": ("ctl2_dpc_headcount", "log_ctl2_headcount", np.log),  # R9
    "ctl3": ("ctl3_oss_share", "ctl3_oss_share", None),
}


class DesignConstraintError(ValueError):
    """A requested design violates a committed constraint of the analysis spec."""


@dataclass
class Design:
    y: pd.Series
    X: pd.DataFrame
    cluster: pd.Series
    meta: dict = field(default_factory=dict)


def toy_panel(seed=0, beta_iv2=0.0):
    """Balanced synthetic panel matching combined_panel.csv column names.

    13 'bigtech' + 4 'control' firms x 2018-2025. dv1 ~ Poisson(exp(a + beta_iv2*iv2_pp)),
    dv2 = dv1 * lognormal fine. Used by tests; exported so the driver smoke test reuses it.
    """
    rng = np.random.default_rng(seed)
    firms = ([("alibaba", "bigtech"), ("alphabet", "bigtech"), ("amazon", "bigtech"),
              ("apple", "bigtech"), ("booking", "bigtech"), ("bytedance", "bigtech"),
              ("linkedin_ms", "bigtech"), ("meta", "bigtech"), ("microsoft", "bigtech"),
              ("pinterest", "bigtech"), ("snap", "bigtech"), ("xcorp", "bigtech"),
              ("zalando", "bigtech"),
              ("boi", "control"), ("centric", "control"), ("viec", "control"),
              ("vodafone_ie", "control")])
    rows = []
    budget = {y: 10e6 * (1.1 ** (y - 2018)) for y in range(2018, 2026)}
    for f, s in firms:
        iv2_base = rng.uniform(0.001, 0.6)
        for y in range(2018, 2026):
            iv2 = iv2_base * rng.uniform(0.9, 1.1)
            lam = np.exp(-2.0 + beta_iv2 * iv2 * 100.0)
            dv1 = rng.poisson(lam)
            rows.append({
                "firm_id": f, "year": y, "sample": s,
                "dv1_enf_count": dv1,
                "dv2_fine_amount": float(dv1) * float(rng.lognormal(15, 1)),
                "iv2_receipts_over_gnistar": iv2,  # real panel: controls have iv2 too (entry 44)
                "iv1_ie_receipts": float(rng.lognormal(20, 1)),
                "iv3_ie_employment": float(rng.integers(50, 9000)),
                "iv4_lobby_activity": int(rng.integers(0, 30)),
                "iv5_lobby_reach": int(rng.integers(0, 20)),
                "wedge_rev_per_emp": float(rng.lognormal(7, 0.5)),
                "ctl1_global_size": float(rng.lognormal(18, 1)) if s == "bigtech" else np.nan,
                "ctl2_dpc_budget": budget[y],
                "ctl2_dpc_headcount": 100 + 20 * (y - 2018),
                "ctl3_oss_share": 1.0 if s == "bigtech" else 0.0,  # real panel: pure contrast dummy
                "ctl5_dpc_lsa_flag": 0 if f in ("amazon", "booking", "snap", "alibaba") else 1,  # real non-LSA group (entry 28)
                "dv3_proc_days": np.nan,
                "dv2_draft": np.nan,
                "dv4_conv_ratio": np.nan,
            })
    p = pd.DataFrame(rows)
    return p


def _apply(panel, key, table):
    src, name, fn = table[key]
    s = panel[src]
    return name, (fn(s) if fn is not None else s.astype(float))


def build_design(panel, dv, iv, spec, variant, sample,
                 ctl2_col="ctl2_dpc_budget", force_ctl3=False, drop_firms=()):
    """Assemble y, X, cluster for one model. Raises DesignConstraintError on any
    violation of the committed constraints (spec section 6)."""
    if spec not in ("pooled", "fe", "re"):
        raise ValueError(f"unknown spec {spec!r}")
    if variant not in ("A", "B"):
        raise ValueError(f"unknown variant {variant!r}")
    if spec == "fe" and variant == "B":
        raise DesignConstraintError("firm-FE Spec B refuses to run: ctl2 is collinear "
                                    "with year FE; H2 is read in pooled/RE (entry 49.1)")
    df = panel[panel["sample"] == "bigtech"] if sample == "bigtech" else panel.copy()
    if drop_firms:
        df = df[~df["firm_id"].isin(drop_firms)]

    cols = {}
    name, series = _apply(df, iv, IV_SPECS)
    cols[name] = series

    controls = []
    if spec in ("pooled", "re"):
        controls.append("ctl5")
        if variant == "B":
            key2 = {"ctl2_dpc_budget": "ctl2_budget",
                    "ctl2_dpc_headcount": "ctl2_headcount"}[ctl2_col]
            controls.append(key2)
            controls.append("ctl3" if sample == "combined" else "ctl1")
    if force_ctl3 and "ctl3" not in controls:
        controls.append("ctl3")
    if "ctl1" in controls and sample == "combined":
        raise DesignConstraintError("ctl1 never enters a combined-sample design "
                                    "(listwise-drops all 32 control rows; entry 49)")
    if "ctl3" in controls and sample == "bigtech":
        raise DesignConstraintError("ctl3 is constant 1.0 within Big Tech (entry 49.2)")
    if "ctl1" in controls and "ctl3" in controls:
        raise DesignConstraintError("ctl1 and ctl3 never co-enter (entry 49)")
    for c in controls:
        n, s = _apply(df, c, CONTROL_COLS)
        cols[n] = s

    X = pd.DataFrame(cols, index=df.index)
    if spec == "fe":
        if any(c.startswith("log_ctl2") for c in X.columns):
            raise DesignConstraintError("ctl2 never co-enters with year FE")
        for f in sorted(df["firm_id"].unique())[1:]:
            X[f"firm_{f}"] = (df["firm_id"] == f).astype(float)
        for yr in sorted(df["year"].unique())[1:]:
            X[f"year_{yr}"] = (df["year"] == yr).astype(float)
    X.insert(0, "const", 1.0)

    y = df[DV_COLS[dv]]
    keep = y.notna() & X.notna().all(axis=1) & ~np.isinf(X).any(axis=1)
    y, X = y[keep], X[keep]
    cluster = df.loc[y.index, "firm_id"]
    meta = {"dv": dv, "dv_col": DV_COLS[dv], "iv": iv, "iv_col": list(cols)[0],
            "spec": spec, "variant": variant, "sample": sample,
            "nobs": int(len(y)), "n_clusters": int(cluster.nunique())}
    return Design(y=y, X=X, cluster=cluster, meta=meta)
```

- [ ] **Step 5: Run tests, verify they pass**

```bash
pytest tests/test_ie_three_spec.py -v 2>&1 | tail -12
```
Expected: 8 passed.

- [ ] **Step 6: Commit**

```bash
git add scripts/ie_three_spec.py tests/test_ie_three_spec.py
git commit -m "thesis: three-spec module — design builder with fail-loud constraint guards"
```

---

### Task 2: Estimator wrappers + FE-PPML attrition

**Files:**
- Modify: `scripts/ie_three_spec.py` (append)
- Modify: `tests/test_ie_three_spec.py` (append)

**Interfaces:**
- Consumes: `Design`, `build_design`, `toy_panel` (Task 1).
- Produces: `Fit` dataclass (`params: pd.Series`, `bse: pd.Series`, `nobs: int`, `n_clusters: int`, `retained_firms: int`, `dropped_allzero: list[str]`, `estimator: str`, `design: Design`, `result` = statsmodels results object); `fit_model(design, estimator) -> Fit` with `estimator in {"ppml", "ols_log1p", "negbin", "gee"}`.

- [ ] **Step 1: Write failing tests**

Append to `tests/test_ie_three_spec.py`:

```python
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
```

- [ ] **Step 2: Run, verify failure**

```bash
pytest tests/test_ie_three_spec.py -k "ppml or gee or negbin" -v 2>&1 | tail -6
```
Expected: FAIL with `AttributeError: ... no attribute 'fit_model'`.

- [ ] **Step 3: Implement**

Append to `scripts/ie_three_spec.py`:

```python
from dataclasses import dataclass as _dc

import statsmodels.api as sm


@_dc
class Fit:
    params: pd.Series
    bse: pd.Series
    nobs: int
    n_clusters: int
    retained_firms: int
    dropped_allzero: list
    estimator: str
    design: Design
    result: object


def _drop_allzero_firms(design):
    """FE-PPML: firms with all-zero DV are dropped (separation); returns trimmed design + names."""
    tot = design.y.groupby(design.cluster).transform("sum")
    dropped = sorted(design.cluster[tot == 0].unique())
    keep = tot > 0
    y, cluster = design.y[keep], design.cluster[keep]
    X = design.X.loc[y.index].copy()
    X = X.drop(columns=[c for c in X.columns
                        if c.startswith("firm_") and c[len("firm_"):] in dropped])
    X = X.loc[:, (X.nunique() > 1) | (X.columns == "const")]
    d = Design(y=y, X=X, cluster=cluster,
               meta={**design.meta, "nobs": int(len(y)), "n_clusters": int(cluster.nunique())})
    return d, dropped


def fit_model(design, estimator):
    if estimator == "gee" and design.meta["spec"] != "re":
        raise DesignConstraintError("gee estimator is the RE spec only")
    if estimator != "gee" and design.meta["spec"] == "re":
        raise DesignConstraintError("re spec uses the gee estimator")
    d, dropped = (design, [])
    if design.meta["spec"] == "fe" and estimator in ("ppml", "negbin", "ols_log1p"):
        d, dropped = _drop_allzero_firms(design)
    cov = dict(cov_type="cluster", cov_kwds={"groups": d.cluster})
    if estimator == "ppml":
        res = sm.GLM(d.y, d.X, family=sm.families.Poisson()).fit(**cov)
    elif estimator == "ols_log1p":
        res = sm.OLS(np.log1p(d.y), d.X).fit(**cov)
    elif estimator == "negbin":
        res = sm.NegativeBinomial(d.y, d.X).fit(disp=False, maxiter=200, **cov)
    elif estimator == "gee":
        res = sm.GEE(d.y, d.X, groups=d.cluster, family=sm.families.Poisson(),
                     cov_struct=sm.cov_struct.Exchangeable()).fit(cov_type="bias_reduced")
    else:
        raise ValueError(f"unknown estimator {estimator!r}")
    return Fit(params=res.params, bse=res.bse, nobs=int(d.meta["nobs"]),
               n_clusters=int(d.meta["n_clusters"]),
               retained_firms=int(d.cluster.nunique()), dropped_allzero=dropped,
               estimator=estimator, design=d, result=res)
```

- [ ] **Step 4: Run tests, verify pass**

```bash
pytest tests/test_ie_three_spec.py -v 2>&1 | tail -6
```
Expected: 12 passed. (If `negbin` emits a ConvergenceWarning on the toy DGP, tune the fixture seed, not the tolerance.)

- [ ] **Step 5: Commit**

```bash
git add scripts/ie_three_spec.py tests/test_ie_three_spec.py
git commit -m "thesis: three-spec module — PPML/OLS/NB/GEE wrappers + FE-PPML attrition accounting"
```

---

### Task 3: Score wild-cluster bootstrap (p-values + 80% CI) + wildboottest cross-validation

**Files:**
- Modify: `scripts/ie_three_spec.py` (append)
- Modify: `tests/test_ie_three_spec.py` (append)

**Interfaces:**
- Consumes: `Design`, `Fit`, `build_design`, `fit_model`.
- Produces: `draw_weights(n_clusters, reps, kind, seed) -> np.ndarray  # (reps, G)`; `score_wcb_pvalue(design, estimator, coef, b0=0.0, kind="webb", reps=REPS_P, seed=SEED, weights=None) -> float`; `score_wcb_ci(design, estimator, coef, level=0.80, kind="webb", reps=REPS_CI, seed=SEED) -> tuple[float, float]`; `ols_wcb_pvalue(design, coef, kind, reps, seed) -> float` (wildboottest adapter, OLS log1p only).

- [ ] **Step 1: Write failing tests**

Append to `tests/test_ie_three_spec.py`:

```python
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
```

- [ ] **Step 2: Run, verify failure**

```bash
pytest tests/test_ie_three_spec.py -k "wcb or weights" -v 2>&1 | tail -6
```
Expected: FAIL with missing attributes.

- [ ] **Step 3: Implement score-WCB**

Append to `scripts/ie_three_spec.py`:

```python
def draw_weights(n_clusters, reps, kind, seed):
    rng = np.random.default_rng(seed)
    if kind == "rademacher":
        return rng.choice([-1.0, 1.0], size=(reps, n_clusters))
    if kind == "webb":
        vals = np.array([-np.sqrt(1.5), -1.0, -np.sqrt(0.5), np.sqrt(0.5), 1.0, np.sqrt(1.5)])
        return rng.choice(vals, size=(reps, n_clusters))
    raise ValueError(f"unknown weight kind {kind!r}")


def _restricted_scores(design, estimator, coef, b0):
    """Fit the model with coef constrained to b0 (offset trick); return per-cluster
    score sums S_g (G x k) of the FULL model at the restricted estimate, plus bread."""
    X = design.X
    j = list(X.columns).index(coef)
    x_j = X[coef].to_numpy()
    X_r = X.drop(columns=[coef])
    if estimator == "ppml":
        res_r = sm.GLM(design.y, X_r, family=sm.families.Poisson(),
                       offset=b0 * x_j).fit()
        mu = res_r.predict(X_r, offset=b0 * x_j)
        resid = design.y.to_numpy() - mu.to_numpy()
        W = mu.to_numpy()
    elif estimator == "ols_log1p":
        y = np.log1p(design.y.to_numpy()) - b0 * x_j
        res_r = sm.OLS(y, X_r).fit()
        resid = y - res_r.predict(X_r)
        W = np.ones(len(y))
    else:
        raise ValueError("score-WCB covers ppml and ols_log1p only (spec section 3)")
    Xn = X.to_numpy()
    S = Xn * resid[:, None]                                   # n x k score contributions
    groups = design.cluster.to_numpy()
    order = np.argsort(groups, kind="stable")
    S_sorted, g_sorted = S[order], groups[order]
    cuts = np.flatnonzero(np.r_[True, g_sorted[1:] != g_sorted[:-1]])
    S_g = np.add.reduceat(S_sorted, cuts, axis=0)             # G x k
    bread = np.linalg.pinv(Xn.T @ (Xn * W[:, None]))          # (X'WX)^-1
    return S_g, bread, j


def _t_stats(S_g, bread, j, weights):
    """Studentized score statistic for each bootstrap weight vector (row of `weights`).
    weights row of ones -> observed statistic."""
    out = np.empty(len(weights))
    for i, w in enumerate(weights):
        Sw = S_g * w[:, None]
        beta_dir = bread @ Sw.sum(axis=0)
        V = bread @ (Sw.T @ Sw) @ bread
        out[i] = beta_dir[j] / np.sqrt(V[j, j])
    return out


def score_wcb_pvalue(design, estimator, coef, b0=0.0, kind="webb",
                     reps=REPS_P, seed=SEED, weights=None):
    S_g, bread, j = _restricted_scores(design, estimator, coef, b0)
    if weights is None:
        weights = draw_weights(design.meta["n_clusters"], reps, kind, seed)
    t_obs = _t_stats(S_g, bread, j, np.ones((1, S_g.shape[0])))[0]
    t_star = _t_stats(S_g, bread, j, weights)
    return float((1 + np.sum(np.abs(t_star) >= abs(t_obs))) / (1 + len(weights)))


def score_wcb_ci(design, estimator, coef, level=0.80, kind="webb",
                 reps=REPS_CI, seed=SEED):
    """CI by test inversion: bisect b0 on each side of the point estimate until
    p(b0) crosses 1 - level. Weight draws fixed across evaluations (monotone in b0)."""
    fit = fit_model(design, "ppml" if estimator == "ppml" else estimator)
    est, se = float(fit.params[coef]), float(fit.bse[coef])
    weights = draw_weights(design.meta["n_clusters"], reps, kind, seed)
    alpha = 1 - level

    def p_at(b0):
        return score_wcb_pvalue(design, estimator, coef, b0=b0, weights=weights)

    def solve(direction):
        step, b_in = se, est
        b_out = est + direction * step
        while p_at(b_out) > alpha and abs(b_out - est) < 50 * se:
            b_out += direction * step
        for _ in range(40):
            mid = 0.5 * (b_in + b_out)
            if p_at(mid) > alpha:
                b_in = mid
            else:
                b_out = mid
            if abs(b_out - b_in) < 0.005 * se:
                break
        return 0.5 * (b_in + b_out)

    return solve(-1.0), solve(+1.0)


def ols_wcb_pvalue(design, coef, kind="rademacher", reps=REPS_P, seed=SEED):
    """wildboottest adapter for the OLS log1p specs (R1)."""
    from wildboottest.wildboottest import wildboottest as _wbt
    model = sm.OLS(np.log1p(design.y), design.X)
    out = _wbt(model, param=coef, cluster=design.cluster, B=reps,
               weights_type=kind, seed=seed)
    return float(out.loc[out["param"] == coef, "p-value"].iloc[0])
```

Implementer note on `ols_wcb_pvalue`: verify the installed `wildboottest` version's exact call signature and result shape with `python -c "from wildboottest.wildboottest import wildboottest; help(wildboottest)"` and adapt the adapter (only the adapter) to match. The test in Step 1 is the contract.

- [ ] **Step 4: Run tests, verify pass**

```bash
pytest tests/test_ie_three_spec.py -v 2>&1 | tail -8
```
Expected: 17 passed. The CI-inversion test is the slow one (~tens of restricted refits on a 104-row panel — seconds, not minutes).

- [ ] **Step 5: Commit**

```bash
git add scripts/ie_three_spec.py tests/test_ie_three_spec.py
git commit -m "thesis: three-spec module — score wild-cluster bootstrap (Kline-Santos) + wildboottest adapter"
```

---

### Task 4: Divergence verdicts, caveats, formatters

**Files:**
- Modify: `scripts/ie_three_spec.py` (append)
- Modify: `tests/test_ie_three_spec.py` (append)

**Interfaces:**
- Consumes: everything above.
- Produces: `divergence_verdict(beta_pooled, ci_pooled, beta_fe, ci_fe) -> str` in `{"convergent", "uninformative", "divergent"}`; `CAVEATS: dict[str, str]`; `result_row(fit, p_webb, p_rademacher, ci80, reps, seed, run_id, notes="") -> dict`; `write_results_csv(rows, path)`; `write_markdown_tables(rows, path, title, preamble)`.

- [ ] **Step 1: Write failing tests**

Append to `tests/test_ie_three_spec.py`:

```python
def test_divergence_verdicts():
    assert ts.divergence_verdict(0.5, (0.1, 0.9), 0.3, (0.05, 0.6)) == "convergent"
    assert ts.divergence_verdict(0.5, (-0.1, 1.1), -0.2, (-0.8, 0.4)) == "uninformative"  # overlap
    assert ts.divergence_verdict(0.5, (0.3, 0.7), -0.4, (-0.6, -0.2)) == "divergent"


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
```

- [ ] **Step 2: Run, verify failure**

```bash
pytest tests/test_ie_three_spec.py -k "divergence or caveats or result_row" -v 2>&1 | tail -5
```
Expected: FAIL with missing attributes.

- [ ] **Step 3: Implement**

Append to `scripts/ie_three_spec.py`:

```python
from tabulate import tabulate

CAVEATS = {
    "case_control": ("Combined-sample sensitivity: the 4-firm control cohort was partly "
                     "selected on the DV (named in the Enforcement Tracker) — peer-review "
                     "Major #2, 2026-05-04. Estimates on this sample inherit that selection; "
                     "headline results are the Big-Tech-only sample."),
    "meta_2023_split": ("Count-DV results use the post-split DV1 (meta-2023 dv1 = 4 after the "
                        "ETid-1543 EUR 390M split into IN-18-5-5 / IN-18-5-7; PROCESS_LOG entry 46). "
                        "Not comparable to any pre-split exploratory run."),
    "apple_scope": ("Apple's iv1/iv2 is consolidated-scope only (AOI IE076941 is the sole Apple "
                    "IE entity with Orbis turnover; entry 48). R4 re-runs IV1/IV2-sensitive "
                    "specs excluding Apple."),
    "iv2_2025": ("iv2 is missing for all 2025 rows (CSO GNI*/GDP unpublished at entry-49 "
                 "panel freeze); IV2 models estimate on 2018-2024."),
    "ctl1_press": ("ctl1 is public-filings based, 97/104 firm-years (84 filing / 13 press; "
                   "entry 49.3). R5 re-runs Spec B with press-sourced rows excluded; "
                   "xcorp-2023 is a two-hop estimate; roadget figures describe the SHEIN group."),
}


def divergence_verdict(beta_pooled, ci_pooled, beta_fe, ci_fe):
    """Pre-registered rule (spec decision 2): same sign -> convergent; opposite sign with
    overlapping 80% WCB CIs -> uninformative; opposite sign, disjoint CIs -> divergent."""
    if np.sign(beta_pooled) == np.sign(beta_fe):
        return "convergent"
    overlap = (ci_pooled[0] <= ci_fe[1]) and (ci_fe[0] <= ci_pooled[1])
    return "uninformative" if overlap else "divergent"


def result_row(fit, p_webb, p_rademacher, ci80, reps, seed, run_id, notes=""):
    m = fit.design.meta
    coef_name = m["iv_col"]
    return {
        "run_id": run_id, "dv": m["dv"], "iv": m["iv"], "spec": m["spec"],
        "variant": m["variant"], "sample": m["sample"], "estimator": fit.estimator,
        "coef": float(fit.params[coef_name]), "se_cluster": float(fit.bse[coef_name]),
        "p_wcb_webb": p_webb, "p_wcb_rademacher": p_rademacher,
        "ci80_lo": None if ci80 is None else ci80[0],
        "ci80_hi": None if ci80 is None else ci80[1],
        "nobs": fit.nobs, "retained_firms": fit.retained_firms,
        "n_clusters": fit.n_clusters, "dropped_allzero": ";".join(fit.dropped_allzero),
        "reps": reps, "seed": seed, "notes": notes,
    }


def write_results_csv(rows, path):
    pd.DataFrame(rows).to_csv(path, index=False)


def write_markdown_tables(rows, path, title, preamble=""):
    df = pd.DataFrame(rows)
    lines = [f"# {title}", "", preamble, "",
             f"All inference clustered on firm. Bootstrap seed {SEED}; "
             f"reps as stated per row (p-values {REPS_P}, CIs {REPS_CI}). "
             "'retained firms' counts clusters surviving FE-PPML all-zero attrition.", ""]
    show = ["run_id", "estimator", "coef", "se_cluster", "p_wcb_webb", "p_wcb_rademacher",
            "ci80_lo", "ci80_hi", "nobs", "retained_firms", "n_clusters", "reps", "notes"]
    for (dv, iv), g in df.groupby(["dv", "iv"], sort=False):
        lines += [f"## {dv} x {iv}", "",
                  tabulate(g[show], headers="keys", tablefmt="github",
                           showindex=False, floatfmt=".4g"), ""]
    path.write_text("\n".join(lines))
```

- [ ] **Step 4: Run tests, verify pass**

```bash
pytest tests/test_ie_three_spec.py -v 2>&1 | tail -6
```
Expected: 20 passed.

- [ ] **Step 5: Commit**

```bash
git add scripts/ie_three_spec.py tests/test_ie_three_spec.py
git commit -m "thesis: three-spec module — divergence rule, caveat constants, table writers"
```

---

### Task 5: Driver — primary grid

**Files:**
- Create: `scripts/run_three_spec_analysis.py`
- Create: `tests/test_run_three_spec.py`

**Interfaces:**
- Consumes: all module functions (Tasks 1–4).
- Produces: `run_primary(panel, reps_p, reps_ci, seed) -> list[dict]` (result rows incl. divergence verdict rows); `main(argv=None)` CLI writing `outputs/ie/three_spec_primary.md` + partial `three_spec_results.csv`. CLI: `python scripts/run_three_spec_analysis.py [--panel PATH] [--outdir PATH] [--reps 9999] [--reps-ci 1999] [--seed 20260704] [--fast]` (`--fast` = 199 reps, fixture-scale smoke).

- [ ] **Step 1: Write failing tests**

`tests/test_run_three_spec.py`:

```python
"""Driver tests: fixture smoke run + (after Task 7 first real run) structural pins."""
from pathlib import Path

import pandas as pd
import pytest

import ie_three_spec as ts
import run_three_spec_analysis as drv


def test_primary_grid_shape_and_verdicts():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    rows = drv.run_primary(p, reps_p=199, reps_ci=199, seed=1)
    df = pd.DataFrame(rows)
    # 2 DVs x 6 IVs x 5 model cells (pooled-A, pooled-B, fe-A, re-A, re-B)
    assert len(df[df["run_id"].str.startswith("primary.")]) == 2 * 6 * 5
    v = df[df["run_id"].str.startswith("verdict.")]
    assert len(v) == 2 * 6  # one divergence verdict per DV x IV
    assert set(v["notes"]).issubset({"convergent", "uninformative", "divergent"})


def test_driver_writes_outputs_and_is_deterministic(tmp_path):
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    panel_path = tmp_path / "panel.csv"
    p.to_csv(panel_path, index=False)
    for _ in range(2):
        drv.main(["--panel", str(panel_path), "--outdir", str(tmp_path), "--fast"])
    assert (tmp_path / "three_spec_primary.md").exists()
    assert (tmp_path / "three_spec_results.csv").exists()
    first = (tmp_path / "three_spec_primary.md").read_text()
    drv.main(["--panel", str(panel_path), "--outdir", str(tmp_path), "--fast"])
    assert (tmp_path / "three_spec_primary.md").read_text() == first  # idempotent
```

- [ ] **Step 2: Run, verify failure**

```bash
pytest tests/test_run_three_spec.py -v 2>&1 | tail -4
```
Expected: FAIL with `ModuleNotFoundError: No module named 'run_three_spec_analysis'`.

- [ ] **Step 3: Implement the driver (primary grid portion)**

`scripts/run_three_spec_analysis.py`:

```python
"""Three-spec analysis driver (spec: docs/superpowers/specs/2026-07-04-three-spec-analysis-design.md).

Reads data/ie/processed/combined_panel.csv (entry-49 state, frozen), runs the
primary grid + robustness ladder R1-R9 + descriptives, writes:
  outputs/ie/three_spec_primary.md, outputs/ie/three_spec_robustness.md,
  outputs/ie/three_spec_results.csv
Deterministic under fixed seed; idempotent.
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import ie_three_spec as ts

PRIMARY_IVS = ["iv2", "log_iv1", "log_iv3", "iv4", "iv5", "wedge"]
PRIMARY_CELLS = [("pooled", "A"), ("pooled", "B"), ("fe", "A"), ("re", "A"), ("re", "B")]


def _est_for(spec):
    return "gee" if spec == "re" else "ppml"


def _run_cell(panel, dv, iv, spec, variant, sample, reps_p, reps_ci, seed,
              run_id, notes="", want_ci=False, **design_kw):
    d = ts.build_design(panel, dv=dv, iv=iv, spec=spec, variant=variant,
                        sample=sample, **design_kw)
    est = _est_for(spec)
    f = ts.fit_model(d, est)
    coef = d.meta["iv_col"]
    if est == "ppml":
        p_w = ts.score_wcb_pvalue(d, est, coef, kind="webb", reps=reps_p, seed=seed)
        p_r = ts.score_wcb_pvalue(d, est, coef, kind="rademacher", reps=reps_p, seed=seed)
        ci = ts.score_wcb_ci(d, est, coef, level=0.80, reps=reps_ci, seed=seed) if want_ci else None
    else:  # gee: Mancl-DeRouen bias-reduced sandwich (spec section 3)
        z = f.params[coef] / f.bse[coef]
        from scipy.stats import norm
        p_w = p_r = float(2 * (1 - norm.cdf(abs(z))))
        ci = None
    return ts.result_row(f, p_webb=p_w, p_rademacher=p_r, ci80=ci,
                         reps=reps_p, seed=seed, run_id=run_id, notes=notes), f, ci


def run_primary(panel, reps_p, reps_ci, seed):
    rows = []
    for dv in ("dv1", "dv2"):
        for iv in PRIMARY_IVS:
            cell = {}
            for spec, variant in PRIMARY_CELLS:
                want_ci = (spec, variant) in (("pooled", "A"), ("fe", "A"))
                row, fit, ci = _run_cell(panel, dv, iv, spec, variant, "bigtech",
                                         reps_p, reps_ci, seed,
                                         run_id=f"primary.{dv}.{iv}.{spec}.{variant}",
                                         notes=ts.CAVEATS["meta_2023_split"] if dv == "dv1" and spec == "pooled" and variant == "A" else "",
                                         want_ci=want_ci)
                rows.append(row)
                cell[(spec, variant)] = (fit, ci, row)
            fp, cip, _ = cell[("pooled", "A")]
            ff, cif, _ = cell[("fe", "A")]
            coef_p = fp.params[fp.design.meta["iv_col"]]
            coef_f = ff.params[ff.design.meta["iv_col"]]
            verdict = ts.divergence_verdict(coef_p, cip, coef_f, cif)
            rows.append({**{k: "" for k in rows[-1]},
                         "run_id": f"verdict.{dv}.{iv}", "dv": dv, "iv": iv,
                         "notes": verdict})
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--panel", default="data/ie/processed/combined_panel.csv")
    ap.add_argument("--outdir", default="outputs/ie")
    ap.add_argument("--reps", type=int, default=ts.REPS_P)
    ap.add_argument("--reps-ci", type=int, default=ts.REPS_CI)
    ap.add_argument("--seed", type=int, default=ts.SEED)
    ap.add_argument("--fast", action="store_true", help="199 reps smoke run")
    args = ap.parse_args(argv)
    reps_p = 199 if args.fast else args.reps
    reps_ci = 199 if args.fast else args.reps_ci
    panel = pd.read_csv(args.panel)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    rows = run_primary(panel, reps_p, reps_ci, args.seed)
    ts.write_markdown_tables(rows, outdir / "three_spec_primary.md",
                             title="Three-spec analysis — primary results (Big-Tech-only sample)",
                             preamble=ts.CAVEATS["iv2_2025"])
    ts.write_results_csv(rows, outdir / "three_spec_results.csv")
    print(f"primary grid: {len(rows)} rows -> {outdir}")
    return rows


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run tests, verify pass**

```bash
pytest tests/test_run_three_spec.py -v 2>&1 | tail -4
```
Expected: 2 passed.

- [ ] **Step 5: Commit**

```bash
git add scripts/run_three_spec_analysis.py tests/test_run_three_spec.py
git commit -m "thesis: three-spec driver — primary grid + divergence verdicts"
```

---

### Task 6: Driver — robustness ladder R1–R9 + descriptives

**Files:**
- Modify: `scripts/run_three_spec_analysis.py`
- Modify: `tests/test_run_three_spec.py` (append)

**Interfaces:**
- Consumes: Task 5 driver internals (`_run_cell`), module functions.
- Produces: `run_robustness(panel, guo_public_path, reps_p, reps_ci, seed) -> list[dict]`; `run_descriptives(panel) -> str` (markdown: DV3 duration table, DV2_draft table, DV4 note, cohort descriptives); `main` extended to write `three_spec_robustness.md` and append robustness rows to the CSV.

The nine runs (each produces rows tagged `rN.`):

| run_id prefix | What | How |
|---|---|---|
| `r1.` | OLS log(1+y) | dv1+dv2 × iv2 × pooled-A and fe-A; estimator `ols_log1p`; p-values via `ts.ols_wcb_pvalue` (wildboottest) AND `ts.score_wcb_pvalue` for comparison, both in notes |
| `r2.` | Negative binomial | dv1 × iv2 × pooled-A; estimator `negbin`; cluster-robust p (no WCB) |
| `r3.` | IV2_gdp denominator | dv1+dv2 × `iv="iv2_gdp"` × pooled-A, pooled-B, fe-A |
| `r4.` | Exclude Apple | dv1+dv2 × {iv2, log_iv1} × pooled-A, fe-A with `drop_firms=("apple",)`; notes=`CAVEATS["apple_scope"]` |
| `r5.` | Press-excluded ctl1 | load `data/ie/guo_public/guo_size_public.csv` (comment='#'), find (firm_id, year) where `src_quality=="press"`, set `ctl1_global_size` NaN there, re-run dv1+dv2 × iv2 × pooled-B; notes=`CAVEATS["ctl1_press"]` |
| `r6.` | Combined sample | dv1+dv2 × iv2 × pooled-A, pooled-B, re-A, re-B with `sample="combined"`; notes=`CAVEATS["case_control"]` |
| `r7.` | Pooled-A + year FE | dv1+dv2 × iv2; implement via a `year_fe=True` flag on `build_design` that adds year dummies to a pooled design (guard still refuses ctl2+year-FE, so variant A only) |
| `r8.` | DV3 exploratory | pooled OLS of log(dv3_proc_days) on iv2_pp, const only, no FE, bigtech rows with dv3 present; cluster-robust p; run_id `r8.dv3.iv2.exploratory`; notes flag N and "exploratory — 11 obs cannot support FE" |
| `r9.` | ctl2 = headcount | dv1+dv2 × iv2 × pooled-B with `ctl2_col="ctl2_dpc_headcount"` |

- [ ] **Step 1: Write failing tests**

Append to `tests/test_run_three_spec.py`:

```python
def _guo_fixture(tmp_path):
    p = tmp_path / "guo.csv"
    p.write_text("# comment\nfirm_id,year,revenue_m,revenue_ccy,employees,fiscal_year_end,src,quote,src_quality,note\n"
                 "meta,2023,134902,USD,67317,2023-12-31,https://example,q,filing,\n"
                 "xcorp,2023,3400,USD,1500,2023-12-31,https://example,q,press,\n")
    return p


def test_robustness_ladder_runs_and_tags(tmp_path):
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p["iv2_gdp"] = p["iv2_receipts_over_gnistar"] * 0.8
    p.loc[(p.firm_id == "meta") & (p.year == 2020), "dv3_proc_days"] = 500.0
    p.loc[(p.firm_id == "apple") & (p.year == 2021), "dv3_proc_days"] = 900.0
    rows = drv.run_robustness(p, guo_public_path=_guo_fixture(tmp_path),
                              reps_p=199, reps_ci=199, seed=1)
    df = pd.DataFrame(rows)
    prefixes = {r.split(".")[0] for r in df["run_id"]}
    assert prefixes == {f"r{i}" for i in range(1, 10)}
    r4 = df[df["run_id"].str.startswith("r4.")]
    assert (r4["notes"].str.contains("consolidated-scope")).all()
    r8 = df[df["run_id"].str.startswith("r8.")]
    assert len(r8) == 1 and "exploratory" in r8["notes"].iloc[0]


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
```

(`import numpy as np` joins the imports at the top of the test file.)

- [ ] **Step 2: Run, verify failure**

```bash
pytest tests/test_run_three_spec.py -k "robustness or r5 or descriptives" -v 2>&1 | tail -5
```
Expected: FAIL with missing attributes.

- [ ] **Step 3: Implement**

Additions to `scripts/run_three_spec_analysis.py` — `mask_press_ctl1(panel, guo_public_path)` (read csv with `comment="#"`, build press (firm_id, year) set, return copy with those `ctl1_global_size` set to NaN); `run_robustness(...)` executing the R1–R9 table above via `_run_cell` (R7 needs `build_design(..., year_fe=True)`: add that keyword in `ie_three_spec.py` — pooled/re only, guard raises if any `log_ctl2*` column would co-enter; R8 is a direct `sm.OLS` on the dv3 subset — build it inline, produce the row with `result_row`-compatible keys filled manually); `run_descriptives(panel)` returning a markdown string with (a) DV3 per-decision durations table (firm-year rows with `dv3_proc_days`, `dv3_n_decisions`), (b) DV2_draft non-null rows, (c) a DV4 line stating it is descriptive-only (entry 40: no public per-controller complaint counts), (d) Big-Tech vs control descriptive means for dv1/dv2/iv4/iv5. `main` gains the robustness + descriptives calls and writes `three_spec_robustness.md` (preamble = `CAVEATS["case_control"]` + `CAVEATS["ctl1_press"]`) and the combined CSV.

Every code path here reuses `_run_cell`/`result_row` — no new estimation logic outside R8's inline OLS.

- [ ] **Step 4: Run the full suite, verify pass**

```bash
pytest tests/ -q 2>&1 | tail -3
```
Expected: **all green** (85 pre-existing + ~25 new). No pre-existing test may break.

- [ ] **Step 5: Commit**

```bash
git add scripts/run_three_spec_analysis.py scripts/ie_three_spec.py tests/test_run_three_spec.py tests/test_ie_three_spec.py
git commit -m "thesis: three-spec driver — robustness ladder R1-R9 + descriptives"
```

---

### Task 7: Real run, structural pins, REPRODUCE Stage 16, close-out docs

**Files:**
- Modify: `scripts/ie_three_spec.py` (dummies post-deletion), `scripts/run_three_spec_analysis.py` (not_estimable policy)
- Modify: `tests/test_ie_three_spec.py`, `tests/test_run_three_spec.py` (new tests + pins)
- Modify: `REPRODUCE.md` (Stage 16)
- Create: `outputs/ie/three_spec_primary.md`, `outputs/ie/three_spec_robustness.md`, `outputs/ie/three_spec_results.csv` (driver outputs)

**Pre-steps (added 2026-07-05 after Task 6's real-data probe found the driver crashes on the real unbalanced panel; spec "Real-panel estimability policy"):**

- [ ] **Step 0a: Build FE dummies on the post-listwise-deletion estimation sample.** In `build_design`, apply the keep-mask (listwise deletion) BEFORE constructing firm/year dummy columns, so no dummy is created for a firm/year absent from the estimation sample (today an empty dummy column → LinAlgError). Only dummy construction moves; substantive regressors are untouched. Test: unbalanced fixture where one year's iv2 is all-NaN → design contains no `year_<that year>` column and PPML fits without LinAlgError.
- [ ] **Step 0b: Per-cell not_estimable policy in the drivers.** Wrap each grid cell's `_run_cell` call (primary + robustness) in a scoped try/except catching `np.linalg.LinAlgError`, `ValueError`, and statsmodels convergence/separation errors — NEVER `DesignConstraintError`. On catch, emit a row with the cell's run_id/dv/iv/spec/variant/sample, blank numerics, and `notes = "not_estimable: <ExceptionType>: <first 120 chars>"`. Test: rig a fixture that makes one cell singular; assert the run completes, the not_estimable row appears, and other cells are unaffected.

- [ ] **Step 1: Run the driver on the real panel**

```bash
source ~/Github/python3.12-venv/bin/activate && cd ~/Github/research/ASDS_thesis
python scripts/run_three_spec_analysis.py 2>&1 | tail -5
```
Expected: completes without DesignConstraintError; three files under `outputs/ie/`. Skim both `.md` files: every table row must show nobs, retained_firms, n_clusters, reps, seed-stamped preamble; FE rows on dv1 should show retained_firms ≈ 4 (the ever-fined firms) — if retained_firms equals 13 there, the attrition logic is wrong; iv2 rows must show no 2025 observations.

- [ ] **Step 2: Add structural regression pins (structure, NOT coefficients)**

Append to `tests/test_run_three_spec.py` — fill the two `EXPECTED` values from the real run's output, then:

```python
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
```

Run: `pytest tests/test_run_three_spec.py -v 2>&1 | tail -4` — expected: all pass.

- [ ] **Step 3: REPRODUCE.md Stage 16**

Append after Stage 15, matching house format:

```markdown
## Stage 16 — Three-spec analysis (2026-07-04)

Runs the committed three-specification analysis (pooled / firm-FE+year-FE / RE; Spec A/B;
PPML primary; score wild-cluster bootstrap, Kline & Santos 2012; MacKinnon-Webb 2018 weights)
on `data/ie/processed/combined_panel.csv` (entry-49 state, frozen). Design spec:
`docs/superpowers/specs/2026-07-04-three-spec-analysis-design.md`.

New dependency: `wildboottest` (OLS wild-cluster bootstrap, robustness R1) —
`pip install wildboottest` in the shared venv.

```sh
source ~/Github/python3.12-venv/bin/activate
python scripts/run_three_spec_analysis.py          # ~minutes; seed 20260704, deterministic
pytest tests/test_ie_three_spec.py tests/test_run_three_spec.py -q
```

Outputs: `outputs/ie/three_spec_primary.md` (headline grid + divergence verdicts),
`outputs/ie/three_spec_robustness.md` (R1–R9 + descriptives),
`outputs/ie/three_spec_results.csv` (machine-readable grid).
Idempotent: re-running regenerates byte-identical outputs.
```

- [ ] **Step 4: Full suite + commit**

```bash
pytest tests/ -q 2>&1 | tail -3
git add outputs/ie/three_spec_primary.md outputs/ie/three_spec_robustness.md outputs/ie/three_spec_results.csv tests/test_run_three_spec.py REPRODUCE.md
git commit -m "thesis: three-spec analysis — real-panel run, structural pins, REPRODUCE Stage 16"
```

- [ ] **Step 5: Close-out (controller-level, with Sarah)**

Not delegated to a subagent: PROCESS_LOG entry 50 (via research-decision-log), HANDOFF refresh, CLAUDE.md session-history line, staleness check (research-check-staleness), merge decision (superpowers:finishing-a-development-branch). The substantive results reading — H1/H2 verdicts, divergence outcomes — is discussed with Sarah before any interpretation is written into PROCESS_LOG.

---

## Self-Review

1. **Spec coverage:** §1 samples → Tasks 1/5/6 (R6); §2 specs + guards → Tasks 1/2; §2c year-FE resolution → Task 1 guard + R7; §2d attrition → Task 2 + Task 7 pin; §3 inference → Task 3 (score-WCB, wildboottest, CIs) + GEE bias-reduced in Task 5; §4 variables incl. ctl2 operationalization → Task 1 tables + R9; §5 ladder R1–R9 → Task 6; §6 outputs/guards → Tasks 4/5/6; §7 tests → throughout; §8 workflow → Task 1 Step 1 + Task 7 Step 5. No gaps found.
2. **Placeholder scan:** Task 6 Step 3 describes rather than shows full code for `run_robustness`/`run_descriptives` — deliberate: every estimation path reuses `_run_cell`/`result_row` shown in full in Task 5, and the R-table gives exact parameters per run; the two writer functions follow Task 4's shown patterns. R7's `year_fe=True` keyword is specified with its guard behaviour. Contract tests are complete code.
3. **Type consistency:** `build_design(panel, dv, iv, spec, variant, sample, ctl2_col=..., force_ctl3=..., drop_firms=...)` consistent across Tasks 1/5/6 (Task 6 adds `year_fe=True` — flagged explicitly); `Fit` fields used by `result_row` match Task 2's dataclass; `score_wcb_pvalue(design, estimator, coef, b0, kind, reps, seed, weights)` consistent between Tasks 3 and 5.
