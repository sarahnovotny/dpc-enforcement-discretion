"""Power framing report (Task 14, Major 1; spec
docs/superpowers/specs/2026-07-06-review-major-fixes-design.md sec 1/4a).

The primary grid's footprint-IV coefficients (iv2, log_iv1, log_iv3, wedge;
iv2_staffed for completeness -- see FOOTPRINT_IVS) are per one raw unit of a
regressor whose scale a reader has no intuition for (a percentage point of
GNI*, a log-EUR unit, a log-headcount unit, raw EUR-per-employee). This module
re-expresses each `want_ci` primary-grid cell (pooled-A, fe-A -- the only cell
types the driver ever inverts a score-WCB CI for; see
run_three_spec_analysis.py's `want_ci` local) as:

  - a rate ratio per one SD of the regressor, and per its IQR, with the same
    80% score-WCB CI carried through (exact under PPML's log link: exp(coef *
    scale) is monotone in `scale`, so the CI transforms endpoint-by-endpoint,
    never re-estimated);
  - a minimum detectable effect (MDE) at alpha=0.20/power=0.80, computed from
    the cell's OWN 80% CI half-width (so a cell's realized precision, not an
    assumed one, drives its MDE);
  - the pre-specified equivalence verdict (spec sec 1): "within" [0.80, 1.25]
    certifies beta_footprint ~ 0; "exceeds" states the honest alternative --
    "H1 verdict: underpowered null; H2's first conjunct not certified" --
    verbatim, never softened.

Reads outputs/ie/three_spec_results.csv (CP2, committed at 65d52e0) +
data/ie/processed/combined_panel.csv; writes outputs/ie/three_spec_power.md.
No RNG; reads committed CSVs only; idempotent (byte-identical output on
repeated runs against the same inputs).
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm
from tabulate import tabulate

import ie_three_spec as ts

RESULTS_DEFAULT = "outputs/ie/three_spec_results.csv"
PANEL_DEFAULT = "data/ie/processed/combined_panel.csv"
OUT_DEFAULT = "outputs/ie/three_spec_power.md"

# The "footprint" IV family (Major 1): structural/slow-moving measures of a
# firm's Irish economic presence, as opposed to the lobbying-ACTIVITY IVs
# (iv4/iv5), which are flow/behavioural, not footprint, and are out of scope
# for this report. iv2_staffed is listed for completeness (it belongs to the
# same conceptual family as iv2 -- see ie_three_spec.CAVEATS["apple_scope"])
# but no `primary.*` run_id ever requests a CI for it today -- R13
# (run_three_spec_analysis.py's iv2_staffed block) never passes want_ci=True
# -- so it contributes zero rows to the emitted table until/unless that
# changes; nothing here needs updating if it does, since the filter below is
# driven by the results CSV, not a hardcoded row count.
FOOTPRINT_IVS = ("iv2", "iv2_staffed", "log_iv1", "log_iv3", "wedge")

# want_ci cell types (mirrors run_three_spec_analysis.run_primary's local of
# the same name): pooled-A and fe-A are the only (spec, variant) pairs the
# driver ever inverts an 80% score-WCB CI for.
WANT_CI_CELLS = (("pooled", "A"), ("fe", "A"))

# Pre-specified equivalence region (spec 2026-07-06 sec 1, D-none -- listed
# under "Pre-registered interpretation rules"): standard bioequivalence
# bounds (80-125% of the null rate ratio), fixed 2026-07-06 before this
# batch's grid was re-run, so the region itself cannot be tuned to the result.
EQUIVALENCE_REGION = (0.80, 1.25)
EQUIVALENCE_REGION_PROVENANCE = (
    "Pre-specified 2026-07-06 (docs/superpowers/specs/"
    "2026-07-06-review-major-fixes-design.md sec 1), before the post-"
    "correction grid of this batch was run -- standard bioequivalence bounds "
    "(80-125% of the null rate ratio of 1.0), not fitted to this result."
)

CONFIRMATORY_RUN_ID = "primary.dv1.iv2.pooled.A"

# The two pre-specified verdict sentences (spec sec 1); main() writes
# whichever branch the confirmatory cell's OWN numbers select -- never both,
# never edited to hedge.
SENTENCE_EXCEEDS = "H1 verdict: underpowered null; H2's first conjunct not certified."
SENTENCE_WITHIN = (
    "H1 verdict: equivalence certified -- the per-SD rate ratio's 80% score-WCB "
    "CI lies within the pre-specified [0.80, 1.25] region; beta_footprint ~ 0 "
    "is certified and H2's first conjunct is certified."
)

_Z90 = norm.ppf(0.9)  # z_{1 - 0.20/2}: converts an 80% CI half-width to an SE


def sd_iqr_of_iv(panel, iv_key, sample="bigtech"):
    """SD and IQR of the model-facing (IV_SPECS-transformed) regressor, on the
    rows of `sample` where that transform is finite.

    This mirrors (without importing the private helper) `ie_three_spec._apply`
    + `build_design`'s listwise-deletion mask on the IV column: iv2/iv2_staffed
    come out in pp x100, exactly as every PPML model sees them (Major 1's
    per-SD/per-IQR scaling must use the SAME units as `coef`, or the rate
    ratios below would silently mis-scale); log_iv1/log_iv3 come out
    log-transformed (log(0) -> -inf is dropped by the finite filter, same as
    build_design's `~np.isinf(X_base)` guard); wedge is untransformed.

    Deliberately independent of `dv`/`spec`/`variant`: the interface (spec sec
    4a) is `sd_iqr_of_iv(panel, iv_key, sample)`, a property of the panel and
    the regressor's own transform, not of any one model cell's own listwise
    deletion (which could drop a handful of additional rows on the DV side,
    e.g. a firm-FE cell's all-zero-firm attrition). This is a stated
    simplification, not a bug: it is the same iv2 sample size (79/104 bigtech
    firm-years) as the confirmatory cell's own `nobs`, since dv1 has no
    missingness of its own.
    """
    src, _, fn = ts.IV_SPECS[iv_key]
    s = panel.loc[panel["sample"] == sample, src]
    s = fn(s) if fn is not None else s.astype(float)
    s = s[np.isfinite(s)]
    return float(s.std()), float(s.quantile(0.75) - s.quantile(0.25))


def rate_ratio_ci(coef_ci, scale):
    """(exp(lo * scale), exp(hi * scale)) -- a PPML log-link coefficient's CI
    transforms to a rate-ratio CI endpoint-by-endpoint (exp is monotone), so
    this is exact, never a re-estimation or an approximation."""
    lo, hi = coef_ci
    return float(np.exp(lo * scale)), float(np.exp(hi * scale))


def mde(se_eff, alpha=0.20, power=0.80):
    """Minimum detectable effect at the stated alpha/power, in the SAME units
    as `se_eff` (spec sec 4a): (z_{1-alpha/2} + z_power) * se_eff.

    Pin: mde(1.0) with the defaults = norm.ppf(0.9) + norm.ppf(0.8) =
    1.2816 + 0.8416 = 2.1232 (the review's own worked example)."""
    z_alpha = norm.ppf(1 - alpha / 2)
    z_power = norm.ppf(power)
    return float((z_alpha + z_power) * se_eff)


def equivalence_verdict(rr_ci, region=EQUIVALENCE_REGION):
    """"within" iff the WHOLE rate-ratio CI sits inside `region` (both
    endpoints); "exceeds" otherwise. The pre-specified rule (spec sec 1)
    reads the CI as a set, not its point estimate: a CI that straddles the
    region's edge has not certified equivalence any more than one that misses
    it entirely -- both are "exceeds"."""
    lo, hi = rr_ci
    return "within" if (region[0] <= lo and hi <= region[1]) else "exceeds"


def _se_eff_from_ci80(ci80_lo, ci80_hi):
    """80% CI half-width -> effective SE, via z_{0.9} (spec sec 4a: "se_eff =
    ci80_halfwidth / 1.2816")."""
    return (ci80_hi - ci80_lo) / 2.0 / _Z90


def _select_footprint_cells(results):
    """Primary-grid, want_ci-cell-type, footprint-IV rows (spec sec 4a): the
    `primary.` run_id prefix scopes this to the confirmatory/exploratory
    primary grid (never the R1-R24 robustness ladder, which reuses the same
    (iv, spec, variant) tuples under different exclusions/samples and would
    otherwise duplicate every row many times over -- see FOOTPRINT_IVS'
    docstring for why iv2_staffed still belongs in the filter despite
    contributing nothing today)."""
    is_primary = results["run_id"].astype(str).str.startswith("primary.")
    is_footprint_iv = results["iv"].isin(FOOTPRINT_IVS)
    is_want_ci_cell = pd.Series(False, index=results.index)
    for spec, variant in WANT_CI_CELLS:
        is_want_ci_cell |= (results["spec"] == spec) & (results["variant"] == variant)
    matched = results.loc[is_primary & is_footprint_iv & is_want_ci_cell].copy()
    is_conf = matched["run_id"] == CONFIRMATORY_RUN_ID
    # THE CONFIRMATORY CELL FIRST; everything else keeps the results CSV's
    # own (dv, iv, spec) grouping order.
    return pd.concat([matched[is_conf], matched[~is_conf]], ignore_index=True)


def _cell_metrics(row, sd, iqr):
    """One footprint-IV cell's power-framing numbers, or the stated reason its
    numbers are unavailable (spec sec 4a: "where a cell's CI is blank
    (non-invertible), MDE is NaN with a stated reason" -- extended here to the
    fully not_estimable case, which is the same failure at an earlier stage).
    Never editorializes past the row's OWN `notes` field for the reason text.
    """
    coef = row["coef"]
    ci_lo, ci_hi = row.get("ci80_lo"), row.get("ci80_hi")
    nan_pair = (float("nan"), float("nan"))
    if pd.isna(coef):
        return dict(status="not_estimable", coef=np.nan, rr_sd=nan_pair, rr_iqr=nan_pair,
                    mde_unit=np.nan, mde_sd=np.nan, verdict="n/a (not estimable)",
                    reason=str(row.get("notes") or "not_estimable"))
    if pd.isna(ci_lo) or pd.isna(ci_hi):
        return dict(status="ci_not_invertible", coef=float(coef), rr_sd=nan_pair,
                    rr_iqr=nan_pair, mde_unit=np.nan, mde_sd=np.nan,
                    verdict="n/a (CI not invertible)",
                    reason=str(row.get("notes") or "CI not invertible"))
    rr_sd = rate_ratio_ci((ci_lo, ci_hi), sd)
    rr_iqr = rate_ratio_ci((ci_lo, ci_hi), iqr)
    se_eff = _se_eff_from_ci80(ci_lo, ci_hi)
    mde_unit = mde(se_eff)
    mde_sd = mde_unit * sd
    verdict = equivalence_verdict(rr_sd)
    return dict(status="estimated", coef=float(coef), rr_sd=rr_sd, rr_iqr=rr_iqr,
               mde_unit=mde_unit, mde_sd=mde_sd, verdict=verdict, reason="")


def _preamble():
    return (
        f"**Equivalence region:** [{EQUIVALENCE_REGION[0]:.2f}, {EQUIVALENCE_REGION[1]:.2f}] "
        f"(rate ratio). {EQUIVALENCE_REGION_PROVENANCE}\n\n"
        "**MDE method:** minimum detectable effect at alpha=0.20/power=0.80 -- "
        "`(z_{1-alpha/2} + z_power) * se_eff`, `se_eff = ci80_halfwidth / z_{0.9}` "
        "(the cell's OWN realized 80% score-WCB CI half-width, not an assumed "
        "SE); reported per one raw unit of the regressor and per one SD. "
        "Where a cell's CI failed to invert (weak identification / "
        "non-monotone p(b0)) or the cell itself was not_estimable, MDE is "
        "reported as NaN with the reason carried over from that row's own "
        "`notes` field -- never silently dropped from the table.\n\n"
        "**Units:** iv2 (and iv2_staffed) are in percentage points of GNI* "
        "(x100), exactly as every PPML model sees them. log_iv1/log_iv3 are "
        "log-transformed; their \"per-SD\" scaling below is the SD of the "
        "LOG-transformed regressor, not of the raw-EUR/headcount variable -- "
        "a one-SD move in log-space is a multiplicative move in levels, not "
        "an additive one. wedge is untransformed (EUR per employee)."
    )


def _confirmatory_section(row, sd, iqr):
    m = _cell_metrics(row, sd, iqr)
    lines = [f"## Confirmatory cell -- `{CONFIRMATORY_RUN_ID}`", "",
            ts.DISCLOSURE, ""]
    if m["status"] != "estimated":
        lines += [f"Not estimable / CI not invertible: {m['reason']}", ""]
        return "\n".join(lines), m
    rr_sd_lo, rr_sd_hi = m["rr_sd"]
    sentence = SENTENCE_WITHIN if m["verdict"] == "within" else SENTENCE_EXCEEDS
    lines += [
        f"- coef (per pp of GNI*): {m['coef']:.6g}",
        f"- SD of iv2 (pp) on the estimation sample: {sd:.6g}",
        f"- Per-SD rate ratio, 80% score-WCB CI: ({rr_sd_lo:.4f}, {rr_sd_hi:.4f})",
        f"- Equivalence verdict: **{m['verdict']}** "
        f"(region [{EQUIVALENCE_REGION[0]}, {EQUIVALENCE_REGION[1]}])",
        "", f"**{sentence}**", "",
    ]
    return "\n".join(lines), m


def _build_table_rows(matched, panel):
    sd_iqr_cache = {}
    table = []
    for _, row in matched.iterrows():
        iv = row["iv"]
        if iv not in sd_iqr_cache:
            sd_iqr_cache[iv] = sd_iqr_of_iv(panel, iv, sample="bigtech")
        sd, iqr = sd_iqr_cache[iv]
        m = _cell_metrics(row, sd, iqr)
        rr_sd_lo, rr_sd_hi = m["rr_sd"]
        rr_iqr_lo, rr_iqr_hi = m["rr_iqr"]
        table.append({
            "run_id": row["run_id"], "role": row.get("role", ""), "dv": row["dv"],
            "iv": iv, "spec": row["spec"], "variant": row["variant"],
            "coef": m["coef"], "sd": sd, "iqr": iqr,
            "rr_sd_lo": rr_sd_lo, "rr_sd_hi": rr_sd_hi,
            "rr_iqr_lo": rr_iqr_lo, "rr_iqr_hi": rr_iqr_hi,
            "mde_unit": m["mde_unit"], "mde_sd": m["mde_sd"],
            "verdict": m["verdict"], "reason": m["reason"],
        })
    return table


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default=RESULTS_DEFAULT)
    ap.add_argument("--panel", default=PANEL_DEFAULT)
    ap.add_argument("--out", default=OUT_DEFAULT)
    args = ap.parse_args(argv)

    results = pd.read_csv(args.results)
    panel = pd.read_csv(args.panel)

    matched = _select_footprint_cells(results)

    conf_rows = matched.loc[matched["run_id"] == CONFIRMATORY_RUN_ID]
    lines = ["# Power framing -- footprint-IV rate ratios, MDE, and the "
            "pre-specified equivalence verdict (Major 1)", "", _preamble(), ""]
    if len(conf_rows):
        conf_row = conf_rows.iloc[0]
        conf_sd, conf_iqr = sd_iqr_of_iv(panel, conf_row["iv"], sample="bigtech")
        section, _ = _confirmatory_section(conf_row, conf_sd, conf_iqr)
        lines += [section, ""]
    else:
        lines += [f"Confirmatory run_id `{CONFIRMATORY_RUN_ID}` not present in "
                  f"{args.results}.", ""]

    table = _build_table_rows(matched, panel)
    lines += ["## Full footprint-IV grid (primary, want_ci cells: pooled-A, fe-A)", ""]
    if table:
        df = pd.DataFrame(table)
        show = ["run_id", "role", "dv", "iv", "spec", "coef", "sd", "iqr",
                "rr_sd_lo", "rr_sd_hi", "rr_iqr_lo", "rr_iqr_hi",
                "mde_unit", "mde_sd", "verdict", "reason"]
        lines += [tabulate(df[show], headers="keys", tablefmt="github",
                           showindex=False, floatfmt=".4g"), ""]
    else:
        lines += ["(no footprint-IV want_ci cells found in the results CSV)", ""]

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines))
    print(f"power framing: {len(table)} footprint-IV cells -> {out_path}")
    return table


if __name__ == "__main__":
    main()
