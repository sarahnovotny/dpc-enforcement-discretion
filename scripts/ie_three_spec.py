"""Three-spec analysis module (spec: docs/superpowers/specs/2026-07-04-three-spec-analysis-design.md).

Design builders with fail-loud constraint guards, estimator wrappers, score
wild-cluster bootstrap (Kline & Santos 2012), divergence verdicts, formatters.
Panel of record: data/ie/processed/combined_panel.csv (entry-49 state, frozen).
"""
import itertools
from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from tabulate import tabulate

import statsmodels.api as sm
from statsmodels.tools.sm_exceptions import PerfectSeparationError

SEED = 20260704
REPS_P = 9999
REPS_CI = 9999  # was 1999 (Major 3 residual, spec 2026-07-06 sec 1/3b): CI reps == p reps

# dv2_ex65 (review2 Task 2, R24): DV2 net of the seven decisions that went
# through an EDPB Article 65 binding decision (scripts/bigtech_dv.py
# ART65_CORRECTED) -- a jurisdictional cut, not a measure of how much the Board
# moved the amount. Same euro units and the same EUR-millions rescale as dv2
# below -- it is the same estimand on a narrower outcome, not a new scale.
DV_COLS = {"dv1": "dv1_enf_count", "dv2": "dv2_fine_amount", "dv2_ex65": "dv2_ex65"}

# The euro-denominated DVs, which share the EUR-millions rescale and the
# "EUR millions" unit stamp below.
EUR_DVS = ("dv2", "dv2_ex65")

# DV rescale (spec section 4, 2026-07-05): dv2 (fine amount) enters every model
# in EUR millions, not raw EUR. The raw-EUR scale made 19/30 primary dv2 PPML
# cells numerically infeasible via IRLS overflow (heavy-tailed y spanning 0 to
# 1.2e9 on 8 nonzero observations). PPML slope coefficients and the studentized
# score-WCB statistic are exactly invariant to y-scaling, so this is a
# numerical-stability parameterization of the same estimand, not a new one.
# Parallel to IV_SPECS's transform pattern, keyed by dv rather than iv; applied
# at design-build time only (never mutates the panel CSV or a collector).
DV_TRANSFORMS = {"dv1": None, "dv2": lambda s: s * 1e-6, "dv2_ex65": lambda s: s * 1e-6}

# iv key -> (source column, derived name, transform)
IV_SPECS = {
    "iv2":     ("iv2_receipts_over_gnistar", "iv2_pp",   lambda s: s * 100.0),  # pp of GNI*
    "iv2_gdp": ("iv2_gdp",                   "iv2gdp_pp", lambda s: s * 100.0),  # R3 variant
    "log_iv1": ("iv1_ie_receipts",           "log_iv1",  np.log),
    "log_iv3": ("iv3_ie_employment",         "log_iv3",  np.log),
    "iv4":     ("iv4_lobby_activity",        "iv4",      None),
    "iv5":     ("iv5_lobby_reach",           "iv5",      None),
    "wedge":   ("wedge_rev_per_emp",         "wedge",    None),  # th EUR / employee
    # R13 (Major 6, spec 2026-07-06 sec 3c): staffed-receipts variant of iv2 --
    # see CAVEATS["apple_scope"] for the consolidated-scope caveat this rung
    # addresses (Apple/PDD/Roadget all-holding entities; Microsoft's holding-flow jump).
    "iv2_staffed": ("iv2_staffed_over_gnistar", "iv2staffed_pp", lambda s: s * 100.0),
    # R16/R17 (Major 12 / D7, spec 2026-07-06 sec 1/3c): lagged (t-1) and lead
    # (t+1) lobbying variants. Source columns are produced by the driver's
    # add_lag_columns(panel) below, never by a collector; no transform (the
    # source column IS the regressor scale, same convention as R11/R12's
    # year_index/ctl2_resid_budget in CONTROL_COLS).
    "iv4_lag1":  ("iv4_lag1",  "iv4_lag1",  None),
    "iv5_lag1":  ("iv5_lag1",  "iv5_lag1",  None),
    "iv4_lead1": ("iv4_lead1", "iv4_lead1", None),
    "iv5_lead1": ("iv5_lead1", "iv5_lead1", None),
}

CONTROL_COLS = {
    "ctl5": ("ctl5_dpc_lsa_flag", "ctl5_dpc_lsa_flag", None),
    "ctl1": ("ctl1_global_size",  "log_ctl1",          np.log),
    "ctl2_budget":    ("ctl2_dpc_budget",    "log_ctl2_budget",    np.log),
    "ctl2_headcount": ("ctl2_dpc_headcount", "log_ctl2_headcount", np.log),  # R9
    # R11/R12 (Major 2 trend falsification, spec 2026-07-06 sec 3c): ctl2
    # replaced by a linear year index, or by ctl2 residualized on that same
    # trend -- both source columns are produced by the driver's
    # add_trend_columns(panel), never by a collector. No transform: year_index
    # is already the regressor scale, and ctl2_resid_budget is already a
    # residual (log-transforming a residual is meaningless).
    "ctl2_year_index": ("year_index",         "year_index", None),
    "ctl2_resid":      ("ctl2_resid_budget",  "ctl2_resid", None),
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
    # Deterministic (no rng draw -- computed before the firm/year loop, so
    # this never perturbs the rng-driven columns below). A small non-linear
    # wobble is added on top of the exponential trend so log(budget) is NOT
    # exactly linear in year -- R12's add_trend_columns residualizes
    # log(ctl2_dpc_budget) on year, and a perfectly log-linear budget would
    # leave residuals at pure floating-point noise (~1e-14), making
    # correlation-based orthogonality checks ill-conditioned.
    budget = {y: 10e6 * (1.1 ** (y - 2018)) * (1.0 + 0.02 * np.sin(y))
             for y in range(2018, 2026)}
    for f, s in firms:
        iv2_base = rng.uniform(0.001, 0.6)
        for y in range(2018, 2026):
            iv2 = iv2_base * rng.uniform(0.9, 1.1)
            lam = np.exp(-2.0 + beta_iv2 * iv2 * 100.0)
            dv1 = rng.poisson(lam)
            # Hoisted out of the dict literal below so dv2_ex65 can reuse the
            # SAME draw. The rng call order is unchanged (poisson, then this
            # lognormal, then the dict's own draws), so every pre-existing
            # fixture value stays byte-identical.
            fine = float(dv1) * float(rng.lognormal(15, 1))
            rows.append({
                "firm_id": f, "year": y, "sample": s,
                "dv1_enf_count": dv1,
                "dv2_fine_amount": fine,
                # R24: synthetic "DV2 net of Article-65 decisions' fines". A
                # fixed 0.6 share, deterministic from dv2 (no new rng draw), so
                # it satisfies the real column's 0 <= dv2_ex65 <= dv2 invariant
                # while staying distinguishable from dv2 in tests.
                "dv2_ex65": 0.6 * fine,
                "iv2_receipts_over_gnistar": iv2,  # real panel: controls have iv2 too (entry 44)
                # R13 (Major 6): synthetic staffed-receipts variant. Deterministic
                # from iv2 -- no new rng draw -- so every pre-existing test's
                # column values and downstream rng stream are byte-unchanged.
                "iv2_staffed_over_gnistar": iv2 * 0.95,
                "iv1_ie_receipts": float(rng.lognormal(20, 1)),
                "iv3_ie_employment": float(rng.integers(50, 9000)),
                "iv4_lobby_activity": int(rng.integers(0, 30)),
                "iv5_lobby_reach": int(rng.integers(0, 20)),
                "wedge_rev_per_emp": float(rng.lognormal(7, 0.5)),
                "ctl1_global_size": float(rng.lognormal(18, 1)) if s == "bigtech" else np.nan,
                "ctl2_dpc_budget": budget[y],
                "ctl2_dpc_headcount": 100 + 20 * (y - 2018),
                # real panel (post Mod-25 symmetric encoding, 2026-07-06): controls
                # carry NaN (no ctl3 imputation), same as Big Tech's non-enforced
                # rows; bigtech simplified to a constant 1.0 contrast dummy here
                # since cohort_fill (build_design) produces that value anyway.
                "ctl3_oss_share": 1.0 if s == "bigtech" else np.nan,
                "ctl5_dpc_lsa_flag": 0 if f in ("amazon", "booking", "snap", "alibaba") else 1,
                "dv3_proc_days": np.nan,
                "dv2_draft": np.nan,
                "dv4_conv_ratio": np.nan,
            })
    return pd.DataFrame(rows)


def add_lag_columns(panel):
    """R16/R17 (Major 12 / D7, spec 2026-07-06 sec 1 decision D7 + sec 3c):
    return a COPY of `panel` carrying four new columns -- `iv4_lag1`/
    `iv5_lag1` (t-1, R16's lagged-lobbying rung: does PRIOR-year lobbying
    predict CURRENT-year enforcement) and `iv4_lead1`/`iv5_lead1` (t+1, R17's
    direction diagnostic: FUTURE lobbying "predicting" current enforcement
    would indicate reverse causation -- reactive lobbying after being fined,
    not lobbying that suppresses enforcement).

    `panel` is sorted (firm_id, year) FIRST, then each
    `groupby("firm_id")[col].shift(...)` walks every firm's own year-ordered
    series in isolation -- pandas' groupby-shift never carries a value across
    a group boundary, so no firm's lag/lead can ever leak from a NEIGHBOURING
    firm's row, regardless of the input panel's original row order. NaN lands
    at each firm's first observed year (lag1) and last observed year (lead1).

    Footprint IVs (iv1/iv2/iv3) are deliberately NOT lagged here (D7: they are
    slow-moving CRO-filing variables; lagging them would only grow the test
    family without a corresponding identification argument). Never mutates
    the input panel.
    """
    out = panel.sort_values(["firm_id", "year"]).copy()
    for src, lag_name, lead_name in (
        ("iv4_lobby_activity", "iv4_lag1", "iv4_lead1"),
        ("iv5_lobby_reach", "iv5_lag1", "iv5_lead1"),
    ):
        g = out.groupby("firm_id")[src]
        out[lag_name] = g.shift(1)
        out[lead_name] = g.shift(-1)
    return out


def _apply(panel, key, table):
    src, name, fn = table[key]
    s = panel[src]
    return name, (fn(s) if fn is not None else s.astype(float))


def build_design(panel, dv, iv, spec, variant, sample,
                 ctl2_col="ctl2_dpc_budget", force_ctl3=False, force_ctl1=False,
                 force_ctl2=False, drop_firms=(), year_fe=False, dv2_raw=False,
                 omit_ctl5=False):
    """Assemble y, X, cluster for one model. Raises DesignConstraintError on any
    violation of the committed constraints (spec section 6).

    `omit_ctl5` (R23, review2 Task 2): drop ctl5 (the DPC-as-LSA indicator) from
    a pooled/RE design. Needed only for a sample restricted to one side of the
    LSA partition, where ctl5 is constant and therefore exactly collinear with
    the intercept -- the restriction itself absorbs the control, so keeping it
    would make the design singular rather than adjusted. The inverse of the
    force_ctl* flags above, and equally caller-declared: build_design never
    drops a degenerate control on its own initiative. Refused on the firm-FE
    spec, which carries no controls at all (the flag would be a silent no-op
    there, hiding a caller's misunderstanding).

    `dv2_raw` (R22, Mod 18, spec 2026-07-06 sec 3c): when True, bypasses
    DV_TRANSFORMS entirely so `y` is dv2_fine_amount in raw EUR, not the
    EUR-millions scaling every other dv2 cell uses -- the unit-dependence
    check on R1 (a PPML slope is exactly scale-invariant, but OLS log1p is
    NOT: log1p(raw EUR) and log1p(EUR millions) are different transforms of
    the same y, so this rung can disagree with R1's EUR-millions OLS log1p
    row even though both are "the same" nominal estimator). Only meaningful
    for dv='dv2' (dv1 has no DV_TRANSFORMS entry to bypass); requesting it
    for any other dv is a design-constraint violation, not a data condition.
    """
    if spec not in ("pooled", "fe", "re"):
        raise ValueError(f"unknown spec {spec!r}")
    if variant not in ("A", "B"):
        raise ValueError(f"unknown variant {variant!r}")
    if sample not in ("bigtech", "combined"):
        raise ValueError(f"unknown sample {sample!r}")
    if dv2_raw and dv != "dv2":
        raise DesignConstraintError(
            "dv2_raw=True bypasses the EUR-millions DV_TRANSFORMS rescale and "
            f"is only meaningful for dv='dv2' (R22); got dv={dv!r}")
    if omit_ctl5 and spec == "fe":
        raise DesignConstraintError(
            "omit_ctl5 is a pooled/RE flag: the firm-FE spec carries no controls "
            "(ctl5 is absorbed by the firm dummies), so requesting it there is "
            "a caller error, not a no-op")
    if spec == "fe" and variant == "B":
        raise DesignConstraintError("firm-FE Spec B refuses to run: ctl2 is collinear "
                                    "with year FE; H2 is read in pooled/RE (entry 49.1)")
    if year_fe and variant == "B":
        raise DesignConstraintError("year FE co-entering with ctl2 (variant B) is collinear "
                                    "at year level; R7-style year-FE designs are variant A only")
    df = panel[panel["sample"] == "bigtech"] if sample == "bigtech" else panel.copy()
    if drop_firms:
        df = df[~df["firm_id"].isin(drop_firms)]

    cols = {}
    name, series = _apply(df, iv, IV_SPECS)
    cols[name] = series

    controls = []
    if spec in ("pooled", "re"):
        if not omit_ctl5:
            controls.append("ctl5")
        if variant == "B":
            controls.append("ctl3" if sample == "combined" else "ctl1")
            # R11/R12 (Major 2): ctl2_col also accepts the two trend-falsification
            # source columns produced by add_trend_columns (year_index,
            # ctl2_resid_budget), mapping to the matching CONTROL_COLS keys.
            key2 = {"ctl2_dpc_budget": "ctl2_budget",
                    "ctl2_dpc_headcount": "ctl2_headcount",
                    "year_index": "ctl2_year_index",
                    "ctl2_resid_budget": "ctl2_resid"}[ctl2_col]
            controls.append(key2)
    if force_ctl3 and "ctl3" not in controls:
        controls.append("ctl3")
    if force_ctl1 and "ctl1" not in controls:
        controls.append("ctl1")
    # R15 (Major 9): force_ctl2 mirrors force_ctl1 -- adds ctl2 (log budget) to
    # a variant-A design with no ctl1, so the A->B gap can be decomposed into a
    # ctl1-only step and a ctl2-only step. A no-op if a ctl2 key is already
    # present (e.g. a variant-B design that already carries one via key2 above).
    # All four CONTROL_COLS ctl2 keys share the "ctl2_" prefix, so this check
    # catches every one of them, not just the default "ctl2_budget".
    if force_ctl2 and not any(c.startswith("ctl2_") for c in controls):
        controls.append("ctl2_budget")
    # Guard order matters for reachability: the FE no-controls guard must precede
    # guard (iii), or fe+bigtech+force_ctl3 would trip (iii) and leave it dead code.
    if spec == "fe" and controls:
        raise DesignConstraintError("firm-FE spec carries no controls: ctl2 never "
                                    "co-enters with year FE; ctl5/ctl1 absorbed")
    if "ctl1" in controls and "ctl3" in controls:
        raise DesignConstraintError("ctl1 and ctl3 never co-enter (entry 49)")
    if "ctl1" in controls and sample == "combined":
        raise DesignConstraintError("ctl1 never enters a combined-sample design "
                                    "(listwise-drops all 32 control rows; entry 49)")
    if "ctl3" in controls and sample == "bigtech":
        raise DesignConstraintError("ctl3 is constant 1.0 within Big Tech (entry 49.2)")
    for c in controls:
        n, s = _apply(df, c, CONTROL_COLS)
        if c == "ctl3":
            # ctl3 contrast encoding (clarified 2026-07-05, final review, spec sect 4):
            # the panel stores ctl3 as per-decision OSS shares, NaN in every
            # non-enforced firm-year. Entered raw, it would listwise-select the
            # combined-B sample on the DV (only enforced firm-years survive),
            # collapsing ctl5 to a near-constant and singularizing the design.
            # Per entry 49.2, ctl3 identifies as the Big-Tech-vs-control COHORT
            # contrast, not within-panel variation, so NaN is filled to the
            # cohort value here (1.0 bigtech / 0.0 control) — identical to every
            # OBSERVED value, so this changes no observed data. Operates on the
            # extracted series only; the input panel/df is never mutated.
            cohort_fill = df["sample"].map({"bigtech": 1.0, "control": 0.0}).astype(float)
            s = s.where(s.notna(), cohort_fill)
        cols[n] = s

    # 0a (2026-07-05): keep-mask is computed from y + the substantive (non-dummy)
    # regressors FIRST; firm/year dummy columns are then built only from the rows
    # that survive listwise deletion. Building dummies before deletion (the prior
    # order) could leave an all-zero dummy for a year/firm absent from the
    # estimation sample (e.g. iv2 missing for all of 2025 on the real panel),
    # which is singular for PPML — a reference category with zero members is not
    # part of the design, never a substantive regressor.
    X_base = pd.DataFrame(cols, index=df.index)
    dv_transform = None if dv2_raw else DV_TRANSFORMS.get(dv)
    y = dv_transform(df[DV_COLS[dv]]) if dv_transform is not None else df[DV_COLS[dv]]
    keep = y.notna() & X_base.notna().all(axis=1) & ~np.isinf(X_base).any(axis=1)
    y, X_base = y[keep], X_base[keep]
    df_keep = df.loc[y.index]

    X = X_base.copy()
    if spec == "fe":
        for f in sorted(df_keep["firm_id"].unique())[1:]:
            X[f"firm_{f}"] = (df_keep["firm_id"] == f).astype(float)
        for yr in sorted(df_keep["year"].unique())[1:]:
            X[f"year_{yr}"] = (df_keep["year"] == yr).astype(float)
    elif year_fe:  # pooled/re + year dummies (R7); guarded to variant A above
        for yr in sorted(df_keep["year"].unique())[1:]:
            X[f"year_{yr}"] = (df_keep["year"] == yr).astype(float)
    X.insert(0, "const", 1.0)

    cluster = df_keep["firm_id"]
    dv_unit = "count"
    if dv in EUR_DVS:
        dv_unit = "EUR (raw, R22 unit-dependence check)" if dv2_raw else "EUR millions"
    meta = {"dv": dv, "dv_col": DV_COLS[dv],
            "dv_unit": dv_unit,
            "iv": iv, "iv_col": list(cols)[0],
            "spec": spec, "variant": variant, "sample": sample,
            "nobs": int(len(y)), "n_clusters": int(cluster.nunique())}
    return Design(y=y, X=X, cluster=cluster, meta=meta)


@dataclass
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
    # Task 10 hygiene batch (Mods 20c/21): both optional, default None so every
    # pre-existing Fit(...) construction and comparison is unaffected.
    # `profiled_alpha`: the winning alpha from fit_negbin_profiled (Mod 21).
    # `fallback`: names which working-correlation structure actually fit a gee
    # model, when the requested one (Exchangeable) failed to converge (Mod 20c).
    profiled_alpha: object = None
    fallback: str = None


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
    # Attrition scope (clarified 2026-07-05, final review, spec sect 2d): all-zero-firm
    # attrition is a Poisson-family separation necessity (ppml/negbin) and does NOT
    # apply to ols_log1p — a firm with all-zero dv is still informative in OLS (its
    # zeros attenuate the slope); dropping it flips the R1 FE coefficient's sign.
    if design.meta["spec"] == "fe" and estimator in ("ppml", "negbin"):
        d, dropped = _drop_allzero_firms(design)
    cov = dict(cov_type="cluster", cov_kwds={"groups": d.cluster})
    fallback = None
    if estimator == "ppml":
        res = sm.GLM(d.y, d.X, family=sm.families.Poisson()).fit(**cov)
    elif estimator == "ols_log1p":
        res = sm.OLS(np.log1p(d.y), d.X).fit(**cov)
    elif estimator == "negbin":
        res = sm.NegativeBinomial(d.y, d.X).fit(disp=False, maxiter=200, **cov)
    elif estimator == "gee":
        res = sm.GEE(d.y, d.X, groups=d.cluster, family=sm.families.Poisson(),
                     cov_struct=sm.cov_struct.Exchangeable()).fit(cov_type="bias_reduced")
        if not getattr(res, "converged", True):
            # Mod 20(c) / peer review Moderate 20: the RE spec's Exchangeable
            # working correlation fails to converge on 7 of 12 primary Spec-B
            # cells. Retrying with Independence before the row ships unflagged
            # gives a usable fit instead of a silent non-convergence; `fallback`
            # names which structure actually produced the reported estimate so
            # a reader never mistakes it for the requested Exchangeable fit.
            res = sm.GEE(d.y, d.X, groups=d.cluster, family=sm.families.Poisson(),
                         cov_struct=sm.cov_struct.Independence()).fit(cov_type="bias_reduced")
            fallback = "independence working correlation"
    else:
        raise ValueError(f"unknown estimator {estimator!r}")
    return Fit(params=res.params, bse=res.bse, nobs=int(d.meta["nobs"]),
               n_clusters=int(d.meta["n_clusters"]),
               retained_firms=int(d.cluster.nunique()), dropped_allzero=dropped,
               estimator=estimator, design=d, result=res, fallback=fallback)


def fit_negbin_profiled(design, alphas=(0.5, 1.0, 1.5, 2.0)):
    """Profiled negative binomial (Mod 21 / peer review Moderate 21): the plain
    `sm.NegativeBinomial` MLE (estimator="negbin") is not_estimable on every
    primary dv1 x iv2 cell attempted so far (LinAlgError), leaving R2 empty.
    Profiling `sm.GLM(..., family=NegativeBinomial(alpha=a))` over a small
    fixed-alpha grid sidesteps the joint alpha/beta MLE that fails to converge:
    each alpha is a separate, better-behaved GLM fit, cluster-robust cov as
    elsewhere, and the alpha with the highest log-likelihood wins.

    Returns a Fit with `estimator="negbin_profiled"` and `profiled_alpha` set
    to the winning alpha (the caller stamps a `notes` mention; this function
    has no notes field of its own, mirroring how `result_row`'s `notes` is
    caller-composed). If every alpha in the grid fails numerically or lands on
    a non-finite fit, the last such exception is re-raised (synthesizing one if
    every failure was silent non-finiteness) -- the driver's existing
    not_estimable policy (`NOT_ESTIMABLE_EXC`) is the fail-loud backstop, not a
    second layer of exception-swallowing here.
    """
    cov = dict(cov_type="cluster", cov_kwds={"groups": design.cluster})
    best = None
    last_exc = None
    for a in alphas:
        try:
            res = sm.GLM(design.y, design.X,
                        family=sm.families.NegativeBinomial(alpha=a)).fit(**cov)
        except _PROFILE_EXC as e:
            last_exc = e
            continue
        if not (np.isfinite(res.params).all() and np.isfinite(res.bse).all()):
            last_exc = ValueError(f"negbin profiled: non-finite fit at alpha={a}")
            continue
        if best is None or res.llf > best[0]:
            best = (res.llf, a, res)
    if best is None:
        raise last_exc if last_exc is not None else ValueError(
            "negbin profiled: no alpha in the grid was estimable")
    _, alpha, res = best
    return Fit(params=res.params, bse=res.bse, nobs=int(design.meta["nobs"]),
               n_clusters=int(design.meta["n_clusters"]),
               retained_firms=int(design.cluster.nunique()), dropped_allzero=[],
               estimator="negbin_profiled", design=design, result=res,
               profiled_alpha=alpha)


# --- Score wild-cluster bootstrap (Kline & Santos 2012) ---------------------


def draw_weights(n_clusters, reps, kind, seed):
    rng = np.random.default_rng(seed)
    if kind == "rademacher":
        # Minor 32 (peer review): the Rademacher support has only 2**n_clusters
        # distinct vectors. When that support is small enough to enumerate
        # within the requested rep budget, do so exactly instead of sampling it
        # with replacement -- a deliberate inference change (full enumeration
        # is exact, not an approximation) that fires at n_clusters<=13 for the
        # primary grid's default REPS_P=9999 (2**13=8192<=9999).
        if 2 ** n_clusters <= reps:
            return np.array(list(itertools.product([-1.0, 1.0], repeat=n_clusters)))
        return rng.choice([-1.0, 1.0], size=(reps, n_clusters))
    if kind == "webb":
        vals = np.array([-np.sqrt(1.5), -1.0, -np.sqrt(0.5), np.sqrt(0.5), 1.0, np.sqrt(1.5)])
        return rng.choice(vals, size=(reps, n_clusters))
    raise ValueError(f"unknown weight kind {kind!r}")


def effective_clusters(S_g, tol=1e-8):
    """Clusters whose restricted-score row is materially nonzero -- the count
    the wild-cluster-bootstrap randomization actually operates on (peer review
    Major 4). Can be far smaller than n_clusters/retained_firms after
    FE-PPML all-zero-firm attrition, since the pre-attrition design is what
    the score bootstrap runs on (see _run_cell's wcb_clusters convention)."""
    return int((np.abs(S_g).max(axis=1) > tol).sum())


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
        resid = y - np.asarray(res_r.predict(X_r))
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
                     reps=REPS_P, seed=SEED, weights=None, diagnostics=False):
    """Score wild-cluster bootstrap p-value (Kline & Santos 2012).

    Major 4 (peer review): a bootstrap weight draw whose studentized statistic
    is non-finite (near-total separation on a subset of clusters, common on
    the FE-PPML pre-attrition design) must be EXCLUDED from both the numerator
    and the denominator, not silently counted as a non-exceedance -- the prior
    behavior (`np.abs(t_star) >= abs(t_obs)` over an array containing NaN)
    deflated p by inflating the denominator with draws that carry no evidence
    either way.

    Fix round 1 (review): when the OBSERVED statistic itself is non-finite
    (degenerate variance at the restricted estimate), the p-value is undefined
    and NaN is returned on both paths -- the old formula's NaN comparisons all
    evaluated False, so it returned p = 1/(1+n_valid), the MINIMUM attainable
    p, as silent spurious significance.

    `diagnostics=False` (default) returns a plain float so every existing call
    site is untouched. `diagnostics=True` returns `(p, diag)` with
    `diag = {"g_eff", "invalid_draws", "support_size", "enumerated",
    "t_obs_invalid"}`.
    """
    S_g, bread, j = _restricted_scores(design, estimator, coef, b0)
    n_clusters = design.meta["n_clusters"]
    if weights is None:
        weights = draw_weights(n_clusters, reps, kind, seed)
    t_obs = _t_stats(S_g, bread, j, np.ones((1, S_g.shape[0])))[0]
    t_star = _t_stats(S_g, bread, j, weights)
    valid = np.isfinite(t_star)
    n_valid = int(valid.sum())
    t_obs_invalid = not np.isfinite(t_obs)
    if t_obs_invalid:
        p = float("nan")
    else:
        p = float((1 + np.sum(np.abs(t_star[valid]) >= abs(t_obs))) / (1 + n_valid))
    if not diagnostics:
        return p
    diag = {
        "g_eff": effective_clusters(S_g),
        "invalid_draws": int(len(weights) - n_valid),
        "support_size": int(len(np.unique(np.round(np.abs(t_star[valid]), 10)))),
        "enumerated": bool(kind == "rademacher" and weights.shape[0] == 2 ** n_clusters),
        "t_obs_invalid": bool(t_obs_invalid),
    }
    return p, diag


# Numerical failure modes an IRLS refit can hit evaluating a grid point far
# from the true parameter (near-total separation, non-convergence) -- these
# are themselves evidence of profile failure (weak identification), not bugs
# to propagate. Mirrors the driver's NOT_ESTIMABLE_EXC policy.
_PROFILE_EXC = (np.linalg.LinAlgError, ValueError, PerfectSeparationError)


def check_p_profile(design, estimator, coef, weights, est, se):
    """Validate the monotonicity assumption score_wcb_ci's bisection relies on
    (Major 4): p(b0) should be non-increasing moving outward from its peak.
    Near weak identification this can fail, which silently produces a
    nonsensical inverted CI; evaluated on a 9-point grid around the point
    estimate, sharing the SAME weight draws the CI search will use, within a
    Monte-Carlo tolerance set by the number of draws. A numerical crash
    evaluating any grid point (e.g. IRLS separation) is itself a profile
    failure -- both symptoms of the same underlying weak-identification
    problem -- and returns False rather than propagating."""
    grid = est + se * np.array([-4.0, -3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0, 4.0])
    p_vals = []
    for b0 in grid:
        try:
            p_vals.append(score_wcb_pvalue(design, estimator, coef, b0=float(b0), weights=weights))
        except _PROFILE_EXC:
            return False
    p_vals = np.array(p_vals)
    # Fix round 1: an undefined p at any grid point (NaN -- e.g. score_wcb_pvalue's
    # NaN-t_obs guard fired at that b0) is a profile failure; never let NaN
    # into the monotonicity comparisons below (NaN compares False, which would
    # silently pass the walk).
    if not np.all(np.isfinite(p_vals)):
        return False
    tol = 2 * np.sqrt(0.2 * 0.8 / len(weights))
    peak = int(np.argmax(p_vals))
    for i in range(peak, len(p_vals) - 1):
        if p_vals[i + 1] > p_vals[i] + tol:
            return False
    for i in range(peak, 0, -1):
        if p_vals[i - 1] > p_vals[i] + tol:
            return False
    return True


def score_wcb_ci(design, estimator, coef, level=0.80, kind="webb",
                 reps=REPS_CI, seed=SEED):
    """CI by test inversion: bisect b0 on each side of the point estimate until
    p(b0) crosses 1 - level. Weight draws fixed across evaluations (assumed
    monotone in b0 -- verified by check_p_profile before the search runs;
    Major 4). Returns None when the profile check fails: the bisection would
    otherwise silently invert a non-monotone p(b0), which is not a valid CI."""
    fit = fit_model(design, estimator)
    est, se = float(fit.params[coef]), float(fit.bse[coef])
    weights = draw_weights(design.meta["n_clusters"], reps, kind, seed)
    if not check_p_profile(design, estimator, coef, weights, est, se):
        return None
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
    """wildboottest adapter for the OLS log1p specs (R1).

    wildboottest 0.3.2's numba-jitted cluster path (WildboottestCL.get_denom)
    requires a numeric cluster array — an object/string dtype fails to compile
    under nopython mode. design.cluster is firm_id (str), so it is factorized
    to integer codes here; the codes are arbitrary labels, so the bootstrap is
    unaffected. The result is indexed by `param` (not a column), so the lookup
    is `out.loc[coef, "p-value"]`, not `out.loc[out["param"] == coef, ...]`.
    """
    from wildboottest.wildboottest import wildboottest as _wbt
    model = sm.OLS(np.log1p(design.y), design.X)
    cluster_codes = pd.Series(pd.factorize(design.cluster)[0], index=design.cluster.index)
    out = _wbt(model, param=coef, cluster=cluster_codes, B=reps,
               weights_type=kind, seed=seed, show=False)
    return float(out.loc[coef, "p-value"])


# --- Divergence verdicts, caveats, and formatters ----------------------------


CAVEATS = {
    "case_control": ("Combined-sample sensitivity: the 4-firm control cohort was partly "
                     "selected on the DV (named in the Enforcement Tracker) — peer-review "
                     "Major #2, 2026-05-04. Estimates on this sample inherit that selection; "
                     "headline results are the Big-Tech-only sample."),
    "meta_2023_split": ("Count-DV results use the post-split DV1 (meta-2023 dv1 = 4 after the "
                        "ETid-1543 EUR 390M split into IN-18-5-5 / IN-18-5-7; PROCESS_LOG entry 46). "
                        "Not comparable to any pre-split exploratory run."),
    "apple_scope": ("Apple's iv1/iv2 is consolidated-scope only (AOI IE076941 is the sole Apple "
                    "IE entity with Orbis turnover; entry 48); the same consolidated-scope "
                    "problem extends to iv3 (AOI's Orbis-reported headcount is a consolidated "
                    "figure, roughly 8-9x Apple's actual Irish workforce), to iv1 for PDD and "
                    "Roadget (both all-holding entities whose Orbis turnover is the group's -- "
                    "SHEIN/Temu -- not an Irish operating subsidiary's), and to Microsoft's "
                    "2021->2022 iv1 jump (EUR 2.49bn -> 54.6bn), which is an intra-group "
                    "holding-flow re-routing, not organic growth (Major 6). R4 re-runs "
                    "IV1/IV2-sensitive specs excluding Apple; R13 re-runs the iv2 cells on a "
                    "staffed-receipts variant; R14 excludes all three all-holding firms "
                    "(Apple, PDD, Roadget)."),
    "iv2_2025": ("iv2 is missing for all 2025 rows (CSO GNI*/GDP unpublished at entry-49 "
                 "panel freeze); IV2 models estimate on 2018-2024."),
    "ctl1_press": ("ctl1 is public-filings based, 97/104 firm-years (84 filing / 13 press; "
                   "entry 49.3). R5 re-runs Spec B with press-sourced rows excluded; "
                   "xcorp-2023 is a two-hop estimate; roadget figures describe the SHEIN group."),
    # Major 2 (spec 2026-07-06 sec 4d): the identification clause below is
    # mandated whether or not the trend rule triggered (it did NOT -- R11
    # loglik gaps 1.99%/4.88% vs the 1% band); r ~= 0.98 verified against the
    # panel (corr(year, log ctl2_budget) = 0.9806; entry 53.5's figure).
    "ctl2_year_level": ("ctl2 (DPC capacity) is year-level — 8 distinct values shared by "
                        "all firms — so firm-clustered inference on it is generous; H2's "
                        "capacity read identifies in pooled/RE only (entry 49.1) — and is "
                        "collinear (r≈0.98) with a linear year trend: positive capacity "
                        "coefficients are observationally equivalent to a secular "
                        "enforcement ramp under any trend-like confounder the year index "
                        "does not span."),
}


ROBUSTNESS_LEGEND = (
    "**R1-R24 legend** (what varies from the primary PPML grid; spec section 5):\n"
    "- R1: OLS log(1+y) estimator in place of PPML. Headline p's (`p_wcb_webb`/"
    "`p_wcb_rademacher`) are score-WCB, the conservative implementation (same "
    "machinery as the primary grid); `wildboottest` p's land in `p_wbt_webb`/"
    "`p_wbt_rademacher` for comparison only — the two implementations disagree "
    "3-5x on FE cells (Mod 18, peer review Moderate 18). R1's FE-A cell can "
    "flip sign against the primary PPML FE-A cell for the same (dv, iv): read "
    "as evidence the within-firm estimate is not robust to functional form, "
    "not as a corroborating replication\n"
    "- R2: negative binomial estimator in place of PPML — `negbin_profiled`: "
    "GLM NegativeBinomial profiled over a fixed alpha grid (0.5, 1.0, 1.5, "
    "2.0), the highest-log-likelihood alpha wins (Mod 21, peer review "
    "Moderate 21; the plain MLE estimator is not_estimable at these counts)\n"
    "- R3: `iv2_gdp` denominator in place of `iv2` (GDP vs GNI* denominator)\n"
    "- R4: Apple excluded from the estimation sample (consolidated-scope iv1/iv2)\n"
    "- R5: ctl1 press-sourced firm-years excluded (filings-only)\n"
    "- R6: combined sample (Big Tech + control); `ctl3` (variant B only) is "
    "displayed as `bigtech_contrast` — it is arithmetically the Big-Tech-vs-"
    "control cohort dummy, not a case-complexity measure (Mod 25-label, peer "
    "review Moderate 25; panel column name unchanged); ctl1 out\n"
    "- R7: pooled Spec A with year FE added\n"
    "- R8: DV3 (inquiry duration) exploratory pooled OLS, no FE — descriptive only, "
    "p suppressed; the 11 timed firm-years fall to the row's stated nobs after the "
    "iv2-missing drop (entry 53)\n"
    "- R9: Spec B ctl2 = log(headcount) in place of log(budget)\n"
    "- R10: pre-encoding NaN sensitivity (Major 10) -- snap/alibaba iv1/iv2/"
    "iv2_staffed/iv3 reverted to NaN (the state before the register-verified-"
    "zero encoding, spec 2026-07-06 sec 2b, became the PRIMARY grid)\n"
    "- R11: Spec B with a linear year index in place of ctl2 -- trend "
    "falsification (Major 2); no H2 companion row (no ctl2 column in this design)\n"
    "- R12: Spec B with ctl2 residualized on that same linear year trend, in "
    "place of raw ctl2 -- trend falsification (Major 2); no H2 companion row\n"
    "- R13: `iv2_staffed` -- iv2 computed from staffed (not total registered) "
    "IE receipts over GNI* (Major 6; see the `apple_scope` caveat)\n"
    "- R14: Apple, PDD, and Roadget (the three all-holding firms) excluded "
    "from the estimation sample (Major 6)\n"
    "- R15: pooled A, A+ctl1-only, A+ctl2-only, and B refit on the SAME "
    "common non-missing sample, so the A->B gap decomposes without a "
    "composition change across the four cells (Major 9)\n"
    "- R16: lagged lobbying (t-1) -- iv4_lag1/iv5_lag1 replace iv4/iv5 in "
    "pooled-A and fe-A (Major 12 / D7)\n"
    "- R17: lead lobbying (t+1) direction diagnostic -- iv4_lead1/iv5_lead1, "
    "same cells; a sign/significance pattern here would indicate reverse "
    "causation (reactive lobbying after a fine), not a corroborating "
    "replication of R16\n"
    "- R18: home-LSA placebo -- the four non-IE-LSA firms' (amazon/booking/"
    "snap/alibaba) HOME-regulator enforcement (count + EUR) regressed on IE "
    "iv2, pooled PPML on a hand-built Design; not_estimable is the expected, "
    "reportable outcome (Major 10; the pre-specified fallback in spec sec 1 "
    "ships a descriptive contrast table when it fires)\n"
    "- R19: X-Corp excluded from the estimation sample, post-Musk (Major 11; "
    "mirror of R4)\n"
    "- R20: leave-one-firm-out on dv2 fe-A cells across every PRIMARY_IVS "
    "member -- one refit per firm retained in that cell's own fe-A fit; "
    "'not estimable without Meta' is itself a reportable finding (Moderate 13)\n"
    "- R21: DV basis rebuilt on the DPC decision-ADOPTION year in place of "
    "the tracker's announcement year (Moderate 14); not_estimable with an "
    "explanatory note if the adoption panel has not been generated yet\n"
    "- R22: raw-EUR (not EUR-millions) OLS log1p, dv2 x iv2 x pooled-A, "
    "fe-A -- unit-dependence check on R1's EUR-millions OLS log1p row "
    "(Moderate 18)\n"
    "- R23: LSA-9 sample -- the confirmatory cell (dv1/dv2 x iv2 x pooled-A) "
    "re-estimated on the 9 firms the DPC supervises as lead supervisory "
    "authority, with the 4 non-IE-LSA structural-contrast firms excluded. "
    "ctl5 leaves the design with them: it is the LSA partition, so on this "
    "sample it is constant and collinear with the intercept, and the "
    "restriction absorbs it (regressors: constant + iv2). Pooled only by "
    "design: the firm-FE cells already drop those same 4 firms "
    "through all-zero-DV attrition, so an FE variant would duplicate the "
    "primary FE cells\n"
    "- R24: `dv2_ex65` -- DV2 net of the 7 decisions that went through an EDPB "
    "Article 65 binding decision, the Board's dispute-resolution procedure "
    "(scripts/bigtech_dv.py ART65_CORRECTED); x iv2 x pooled-A, fe-A. The cut "
    "is jurisdictional (was this decision subject to Article 65?), NOT a "
    "measure of how much the Board moved the fine: it raised the amount in 4 "
    "of the 7, upheld the DPC's amount unchanged in 2 (BD 2/2022 EUR 405M, BD "
    "5/2022 EUR 5.5M), and in 1 (BD 2/2023, TikTok) the DPC's draft is "
    "undisclosed. The exclusion is therefore broader than an uplift measure "
    "and errs toward removing more DPC-set fine value, not less. FE remains "
    "identified (Meta retains fine value in 2022 and 2024 after the exclusion) "
    "but is weaker than the primary dv2 FE cell: retention falls 4 -> 3 as "
    "bytedance drops out (its only non-Article-65 fine is the 2025 TikTok "
    "decision, outside the 2018-2024 iv2 window), and at G_eff = 4 the FE "
    "p-value is descriptive only under this grid's G_eff < 5 rule. Puts the "
    "Article-65 information the panel already carried as `ctl6_art65_flag`, "
    "and never estimated with, into the outcome itself"
)


# D4 confirmatory-designation disclosure (spec 2026-07-06 sec 1, verbatim from
# the D4 row) -- ships in every rendered outputs table via write_markdown_tables.
DISCLOSURE = ("The confirmatory designation was made on 2026-07-06, after the "
             "entry-50–53 results had been seen but before the post-correction "
             "grid of this batch was run; all other cells are exploratory.")


def divergence_verdict(beta_pooled, ci_pooled, beta_fe, ci_fe, p_fe_at0=None, reps=REPS_CI):
    """Verdict taxonomy v2 (spec 2026-07-06 sec 1 'Verdict-layer changes (Major 3)'
    paragraph, detailed in sec 3b; supersedes the 2026-07-04 decision-2 label
    'convergent' -> 'same-sign', rule unchanged): same sign -> 'same-sign'.
    (Task 9 review rider: the prior citation combined this section number with
    row "D3" of the spec's decision table -- D3 is the LSA-group encoding
    decision, unrelated to verdicts; fixed to name the actual paragraph.)

    Edge case: `np.sign(0.0) == 0.0`, which never equals `np.sign` of any
    nonzero coefficient. An exact-zero pooled or FE coefficient therefore
    never short-circuits to 'same-sign' via the sign check above -- it always
    falls through to the tie-region/CI-disjoint branches below, i.e. routes
    conservatively toward 'uninformative'/'divergent' rather than being read
    as trivially sign-agreeing.

    Opposite sign: a tie region is checked FIRST. If the FE cell's own bootstrap
    p(b0=0) sits within 2 Monte-Carlo standard errors of alpha=0.20, the
    CI-disjointness call is inside bootstrap noise and the verdict is
    'uninformative' regardless of what the CIs show. An undefined/NaN p_fe_at0
    (e.g. Task 8's NaN-t_obs guard firing on the fe cell) cannot certify
    disjointness either, so it is treated the same as landing inside the tie
    region -- defensive per the fix-round-1 comment in the driver's _run_cell.

    Otherwise: disjoint 80% CIs -> 'divergent'; overlapping -> 'uninformative'.

    Non-invertible CI (Task 8/9 integration fix): `score_wcb_ci` returns None
    when its CI-invertibility guard fails (weak identification / non-monotone
    p(b0)) -- a real-panel run can therefore reach this function with
    ci_pooled=None and/or ci_fe=None on a sign-disagreement cell. A
    non-invertible CI cannot certify disjointness -- weak identification
    classifies uninformative, consistent with the NaN-p rule above. This check
    sits just before the CI subscripting below (same-sign and tie-region
    branches above never touch ci_pooled/ci_fe, so they still resolve first).
    """
    if np.sign(beta_pooled) == np.sign(beta_fe):
        return "same-sign"
    if p_fe_at0 is not None:
        if not np.isfinite(p_fe_at0):
            return "uninformative"
        mc_se = np.sqrt(0.20 * 0.80 / reps)
        if abs(p_fe_at0 - 0.20) <= 2 * mc_se:
            return "uninformative"
    if ci_pooled is None or ci_fe is None:
        return "uninformative"
    overlap = (ci_pooled[0] <= ci_fe[1]) and (ci_fe[0] <= ci_pooled[1])
    return "uninformative" if overlap else "divergent"


# Mod 20(b): the 're' spec's estimator is 'gee' internally (join stability,
# run_id strings, existing call sites all keep using 'gee'); this is a
# display-only relabel so a reader of the outputs table isn't misled into
# thinking 're' is a random-intercept model. Passthrough for every other
# estimator (ppml, ols_log1p, negbin, negbin_profiled).
_ESTIMATOR_LABELS = {"gee": "pa_gee"}


def estimator_label(estimator):
    """Display label for an estimator name (Mod 20b; fix round 1). Shared by
    result_row, the driver's not_estimable rows, and write_h2_companion_md's
    render-time mapping so the three can never drift apart."""
    return _ESTIMATOR_LABELS.get(estimator, estimator)


def result_row(fit, p_webb, p_rademacher, ci80, reps, seed, run_id, notes="", wcb_clusters=None,
              g_eff=None, wcb_invalid_draws=None, wcb_support=None, role="",
              p_wbt_webb=None, p_wbt_rademacher=None, firms_in_sample=None, loglik=None):
    """`role` (Major 12 / spec 2026-07-06 sec 3e): 'confirmatory' | 'exploratory' |
    '' (blank on verdict rows). The caller decides the value -- this function does
    not know CONFIRMATORY_RUN_ID, mirroring how `notes` is caller-composed.

    `p_wbt_webb`/`p_wbt_rademacher` (Mod 18, peer review Moderate 18): the R1
    (OLS log1p) rung's `wildboottest` p's, demoted to these comparison-only
    columns now that score-WCB is the headline (`p_wcb_webb`/
    `p_wcb_rademacher`, the conservative implementation); None for every
    other estimator, where no wildboottest is ever run.

    `firms_in_sample` (Mod 17, peer review Moderate 17): comma-joined sorted
    cluster list from the FIT's design -- the trimmed one for FE-PPML/NB
    all-zero-firm attrition -- so each row is self-describing about which
    firms it estimates over. Caller-computed from `fit.design.cluster`,
    mirroring how `notes` is caller-composed; CSV-only (bloats the rendered
    table at up to 13 names per row -- never added to write_markdown_tables'
    `show` list).

    `loglik` (Task 11 / Major 2, spec 2026-07-06 sec 3c): the fitted model's
    log-likelihood, `getattr(fit.result, "llf", None)` -- None where the
    estimator's result object doesn't expose one (a defensive fallback;
    every estimator this module currently uses does expose `llf`).
    Caller-computed from `fit.result`, same convention as `firms_in_sample`; CSV-only. Exists
    so the R11-vs-primary-B loglik comparison (trend-falsification rule,
    spec sec 1) is a mechanical join on `run_id`, not a re-fit.
    """
    m = fit.design.meta
    coef_name = m["iv_col"]
    return {
        "run_id": run_id, "role": role, "dv": m["dv"], "iv": m["iv"], "spec": m["spec"],
        "variant": m["variant"], "sample": m["sample"], "estimator": fit.estimator,
        "estimator_label": estimator_label(fit.estimator),
        "coef": float(fit.params[coef_name]), "se_cluster": float(fit.bse[coef_name]),
        "p_wcb_webb": p_webb, "p_wcb_rademacher": p_rademacher,
        "p_wbt_webb": p_wbt_webb, "p_wbt_rademacher": p_wbt_rademacher,
        "ci80_lo": None if ci80 is None else ci80[0],
        "ci80_hi": None if ci80 is None else ci80[1],
        "nobs": fit.nobs, "retained_firms": fit.retained_firms,
        "n_clusters": fit.n_clusters, "dropped_allzero": ";".join(fit.dropped_allzero),
        "reps": reps, "seed": seed, "wcb_clusters": wcb_clusters,
        "g_eff": g_eff, "wcb_invalid_draws": wcb_invalid_draws, "wcb_support": wcb_support,
        "loglik": loglik,
        "firms_in_sample": firms_in_sample,
        "notes": notes,
    }


def ctl2_column(X):
    """The capacity regressor of a Spec-B design matrix (log_ctl2_budget, or
    log_ctl2_headcount under R9). Fail-loud: exactly one must be present."""
    cands = [c for c in X.columns if c.startswith("log_ctl2_")]
    if len(cands) != 1:
        raise DesignConstraintError(
            f"H2 companion requires exactly one log_ctl2_* column, found {cands!r}")
    return cands[0]


def h2_companion_row(fit, ctl2_p_webb, ctl2_p_rademacher, iv_p_webb,
                     reps, seed, run_id, notes="", wcb_clusters=None, g_eff=None):
    """H2 companion row (spec 2026-07-06): ctl2's coefficient from a variant-B fit
    alongside the headline-IV coefficient from the SAME fit, so each row displays
    the H2 joint signature (beta_footprint, beta_capacity) directly. Key order
    must match the driver's _COMPANION_KEYS (column-order stability across
    estimable and not_estimable row types). `g_eff` (fix round 1) is ctl2's own
    effective-cluster count from its diagnostics=True webb call; None on
    analytic (gee) rows."""
    m = fit.design.meta
    if m["variant"] != "B":
        raise DesignConstraintError("H2 companion rows are variant-B fits only")
    c2 = ctl2_column(fit.design.X)
    iv_col = m["iv_col"]
    return {
        "run_id": run_id, "dv": m["dv"], "iv": m["iv"], "spec": m["spec"],
        "variant": m["variant"], "sample": m["sample"], "estimator": fit.estimator,
        "ctl2_col": c2,
        "ctl2_coef": float(fit.params[c2]),
        "ctl2_se_cluster": float(fit.bse[c2]),
        "ctl2_p_wcb_webb": ctl2_p_webb, "ctl2_p_wcb_rademacher": ctl2_p_rademacher,
        "iv_col": iv_col, "iv_coef": float(fit.params[iv_col]), "iv_p_wcb_webb": iv_p_webb,
        "nobs": fit.nobs, "retained_firms": fit.retained_firms,
        "n_clusters": fit.n_clusters, "reps": reps, "seed": seed,
        "wcb_clusters": wcb_clusters, "g_eff": g_eff, "notes": notes,
    }


def write_results_csv(rows, path):
    pd.DataFrame(rows).to_csv(path, index=False)


def write_markdown_tables(rows, path, title, preamble=""):
    df = pd.DataFrame(rows)
    # Major 12 / D4 (spec 2026-07-06 sec 3e): family size counts estimable,
    # non-verdict rows -- verdict.* summary rows and not_estimable cells carry
    # no confirmatory/exploratory weight of their own.
    is_verdict = df["run_id"].astype(str).str.startswith("verdict.")
    is_not_estimable = df["notes"].astype(str).str.startswith("not_estimable")
    n_estimable = int((~is_verdict & ~is_not_estimable).sum())
    family_size = (f"Family size: this grid comprises {n_estimable} estimated cells; "
                  "only the confirmatory cell carries confirmatory weight.")
    lines = [f"# {title}", "", preamble, "",
             DISCLOSURE, "", family_size, "",
             f"All inference clustered on firm. Bootstrap seed {SEED}; "
             f"reps as stated per row (p-values {REPS_P}, CIs {REPS_CI}; reps=0 rows use "
             "an analytic p, named in notes). "
             "'retained firms' counts clusters surviving FE-PPML/NB all-zero attrition. "
             "For firm-FE PPML cells the score bootstrap runs on the pre-attrition design; "
             "wcb_clusters reports its cluster count (retained_firms reports the fit's). "
             "DV2 (fine amount) enters all models in EUR millions; PPML slope coefficients "
             "are invariant to this scaling. "
             "All CIs are 80% score-WCB intervals: an interval excluding 0 corresponds to "
             "p < 0.20, NOT p < 0.05. Verdict rows use the pre-specified taxonomy v2 "
             "(spec 2026-07-06 sec 1/3b; supersedes the 2026-07-04 decision-2 label "
             "'convergent' -> 'same-sign', rule unchanged): 'same-sign' certifies sign "
             "agreement only (magnitudes may differ); 'divergent' = opposite signs, "
             "disjoint 80% CIs, AND the FE cell's own bootstrap p(b0=0) outside a tie "
             "region around alpha=0.20 (2 Monte-Carlo SEs at CI reps); 'uninformative' = "
             "opposite signs with overlapping 80% CIs, OR the FE p(b0=0) inside that tie "
             "region (an undefined/NaN FE p is treated the same way). A (dv, iv) pair "
             "still verdicted 'divergent' carries a seed-sweep diagnostic (seeds 1-5) in "
             "its notes and a leave-one-firm-out stratified follow-up (verdictstrat.* rows) "
             "in this table. "
             "Score-WCB (Kline & Santos 2012) is the inference of record; for firm-FE cells "
             "with G_eff < 5 the WCB p-value is descriptive only, not a calibrated test "
             "(peer review Major 4). G_eff (`g_eff`) counts clusters whose restricted score "
             "is materially nonzero at the null -- the effective number of clusters the "
             "wild-cluster-bootstrap randomization actually operates on, which can be far "
             "smaller than n_clusters/retained_firms after FE-PPML all-zero-firm attrition. "
             "Cluster SEs use statsmodels' small-sample-corrected CR1 convention "
             "(×~1.026 vs uncorrected on this design). "
             "iv2 cells estimate on 2018–2024: GNI* unpublished for 2025 (peer "
             "review Moderate 17); all 13 firms enter iv2 cells (snap/alibaba as "
             "register-verified zeros, R10 encoding); residual CRO-coverage holes "
             "leave 79/104 firm-years at the primary dv1 x iv2 pooled-A cell. "
             "`firms_in_sample` (CSV only) "
             "stamps each row's own estimation cohort. "
             "The 're' spec is population-averaged GEE (PA-GEE), not a "
             "random-intercept model (`estimator_label` = `pa_gee`; peer review "
             "Moderate 20); its analytic p, and the negbin rungs' analytic p, "
             "use a t(G-1) reference (not the normal) -- score-WCB remains the "
             "inference of record wherever it is computed.", ""]
    # Fix round 1 (spec 3a): g_eff renders beside wcb_clusters -- the effective
    # count is what the bootstrap randomization operates on, so it belongs in
    # the human-facing table; wcb_invalid_draws/wcb_support stay CSV-only.
    # Task 10 fix round 1 (review Moderate): estimator_label replaces estimator
    # in the RENDERED table (the CSV keeps both) so the pa_gee relabel is
    # visible where a reader actually looks; values are identical for every
    # non-gee estimator.
    show = ["run_id", "role", "estimator_label", "coef", "se_cluster", "p_wcb_webb",
            "p_wcb_rademacher", "ci80_lo", "ci80_hi", "nobs", "retained_firms",
            "n_clusters", "wcb_clusters", "g_eff", "reps", "notes"]
    for (dv, iv), g in df.groupby(["dv", "iv"], sort=False):
        lines += [f"## {dv} x {iv}", "",
                  tabulate(g[show], headers="keys", tablefmt="github",
                           showindex=False, floatfmt=".4g"), ""]
    path.write_text("\n".join(lines))


H2_TITLE = "H2 companion table — ctl2 (DPC capacity) coefficients from the Spec-B fits"

H2_PREAMBLE = (
    "H2 (capacity-binding conditional null; PROCESS_LOG entry 29) predicts the joint "
    "signature beta_footprint ~ 0 AND beta_capacity > 0 in the Spec-B (direct-effect) "
    "fits. Each row reports ctl2's coefficient and the headline-IV coefficient from "
    "the SAME fit; `run_id` joins 1:1 to `three_spec_results.csv`, where the headline "
    "IV's full inference (both weight types, CIs where computed) lives. Spec: "
    "docs/superpowers/specs/2026-07-06-h2-companion-table-design.md.")


def write_h2_companion_md(rows, path):
    df = pd.DataFrame(rows)
    # Task 10 fix round 1 (review Moderate): the companion table renders
    # estimator_label too. Companion rows carry only `estimator` (the
    # _COMPANION_KEYS CSV contract is unchanged), so the label is derived at
    # render time -- same estimator_label() mapping as result_row, applied to
    # estimable and not_estimable rows alike.
    df["estimator_label"] = df["estimator"].map(estimator_label)
    lines = [f"# {H2_TITLE}", "", H2_PREAMBLE, "", CAVEATS["ctl2_year_level"], "",
             f"All inference clustered on firm. Bootstrap seed {SEED}; reps as stated "
             f"per row (p-values {REPS_P}; reps=0 rows use an analytic p, named in "
             "notes). DV2 (fine amount) enters all models in EUR millions.", ""]
    show = ["run_id", "estimator_label", "ctl2_col", "ctl2_coef", "ctl2_se_cluster",
            "ctl2_p_wcb_webb", "ctl2_p_wcb_rademacher", "iv_coef", "iv_p_wcb_webb",
            "nobs", "retained_firms", "n_clusters", "wcb_clusters", "g_eff",
            "reps", "notes"]
    for (dv, iv), g in df.groupby(["dv", "iv"], sort=False):
        lines += [f"## {dv} x {iv}", "",
                  tabulate(g[show], headers="keys", tablefmt="github",
                           showindex=False, floatfmt=".4g"), ""]
    path.write_text("\n".join(lines))
