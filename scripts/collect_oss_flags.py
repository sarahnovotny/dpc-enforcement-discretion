"""ctl3 — per-decision Article-60 (one-stop-shop) cross-border flags for the
Big Tech DPC decisions, and the firm-year OSS-share rollup.

Curated cited corpus: one row per Big Tech decision counted in DV1 (19 rows;
inquiry_ref disambiguates the two split rows sharing etid ETid-1543 and the
two sharing ETid-2484). oss=1 means an Article-60 cross-border decision (EDPB
register / decision text cited); oss=0 means a purely domestic case.
ctl3_oss_share = mean(oss) per firm-year; NaN where a firm-year has no
enforcement (share undefined). Control-cohort rows keep whatever the
assembler set (NaN since Mod 25, 2026-07-06, symmetric with Big Tech's
non-enforced rows -- previously a constant 0.0 imputation). apply_ctl3 only
ever writes to sample=="bigtech" rows below, so this module is unaffected
either way.

--- year_basis (R21 fix round, 2026-07-07; Moderate 14) ---
The corpus carries BOTH year columns per decision: `year` (the tracker's
ANNOUNCEMENT year -- the original, still-default rollup key) and
`adopted_year` (the DPC decision-ADOPTED year, copied from
dpc_decisions_census.csv adopted_date -- see the corpus's own comment
block). firm_year_oss/apply_ctl3 take year_basis="announcement"|"adoption"
selecting which column keys the firm-year aggregation, so the fail-loud
DV1-count guard in apply_ctl3 compares like-with-like against whichever
panel basis it is handed (the adoption-basis panel books the two ETid-1543
decisions to meta-2022, which the announcement-keyed join used to mismatch
-- the CP2 integration crash this parameter closes).

Spec: docs/superpowers/specs/2026-07-04-ctl-batch-design.md §2
"""
from io import StringIO
from pathlib import Path

import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
CORPUS = BASE / "data" / "ie" / "dpc_decisions" / "decision_oss_flags.csv"

REQUIRED_COLUMNS = [
    "etid", "inquiry_ref", "firm_id", "year", "controller",
    "oss", "oss_src", "oss_quote", "note", "adopted_year",
]

# firm_year_oss/apply_ctl3 year_basis -> corpus column keying the rollup
_YEAR_BASIS_COL = {"announcement": "year", "adoption": "adopted_year"}


def _blank(v) -> bool:
    if v is None:
        return True
    if isinstance(v, float) and np.isnan(v):
        return True
    return str(v).strip() == ""


def load_oss_flags(path: Path = CORPUS) -> pd.DataFrame:
    with open(path) as fh:
        body = "".join(ln for ln in fh if not ln.lstrip().startswith("#"))
    df = pd.read_csv(StringIO(body), dtype=str)
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    assert not missing, f"OSS corpus missing columns: {missing}"
    df["year"] = df["year"].astype(int)
    df["adopted_year"] = df["adopted_year"].astype(int)  # fail-loud on blank/NaN
    df["oss"] = pd.to_numeric(df["oss"])
    assert df["oss"].isin([0, 1]).all(), "oss flag must be 0/1"
    for r in df.itertuples():
        assert not _blank(r.oss_src) and not _blank(r.oss_quote), (
            f"{r.etid}/{r.inquiry_ref}: oss flag without src/quote")
    assert not df.duplicated(["etid", "inquiry_ref"]).any(), (
        "duplicate (etid, inquiry_ref) row")
    return df


def firm_year_oss(df: pd.DataFrame, year_basis: str = "announcement") -> pd.DataFrame:
    """Firm-year OSS rollup, keyed on the chosen year basis (R21 fix round).

    year_basis="announcement" (default) groups on the corpus's `year` column
    (tracker announcement year -- unchanged pre-fix behaviour);
    "adoption" groups on `adopted_year` (DPC decision-adopted year). The
    output column is always named `year` so apply_ctl3's join/guard code is
    basis-agnostic. Fail-loud on an unknown basis.
    """
    if year_basis not in _YEAR_BASIS_COL:
        raise ValueError(f"unknown year_basis {year_basis!r} "
                         f"(expected one of {sorted(_YEAR_BASIS_COL)})")
    year_col = _YEAR_BASIS_COL[year_basis]
    fy = (df.groupby(["firm_id", year_col])
            .agg(ctl3_oss_share=("oss", "mean"),
                 oss_n_decisions=("oss", "size"))
            .reset_index()
            .rename(columns={year_col: "year"}))
    return fy


def apply_ctl3(panel: pd.DataFrame, path: Path = CORPUS,
               year_basis: str = "announcement") -> pd.DataFrame:
    """Fill ctl3_oss_share for Big Tech rows; NaN where dv1==0; controls kept.

    Fail-loud both directions: every enforced Big Tech firm-year must have
    exactly dv1_enf_count corpus rows, and every corpus firm-year must match
    an enforced Big Tech panel row (guards corpus/tracker divergence).

    `year_basis` (R21 fix round, 2026-07-07): must match the basis the PANEL's
    DV1 was built on -- "announcement" (default; tracker year) or "adoption"
    (census decision-adopted year, for a panel built via
    assemble_bigtech_panel --year-basis adoption). The guard then compares
    like-with-like under either basis; a basis-mixed pairing fails it loudly
    (that IS the CP2 crash this parameter exists to resolve correctly, not
    suppress). Unknown basis raises ValueError via firm_year_oss.
    """
    fy = firm_year_oss(load_oss_flags(path), year_basis=year_basis)
    out = panel.copy()
    n = len(out)
    bt = out["sample"] == "bigtech"

    enforced = out[bt & (out["dv1_enf_count"] > 0)][
        ["firm_id", "year", "dv1_enf_count"]]
    chk = enforced.merge(fy, on=["firm_id", "year"], how="outer",
                         indicator=True)
    bad = chk[(chk["_merge"] != "both")
              | (chk["dv1_enf_count"] != chk["oss_n_decisions"])]
    assert bad.empty, (
        f"OSS corpus / panel DV1 mismatch:\n"
        f"{bad[['firm_id', 'year', 'dv1_enf_count', 'oss_n_decisions']]}")

    out = out.merge(fy[["firm_id", "year", "ctl3_oss_share"]]
                    .rename(columns={"ctl3_oss_share": "_oss_share"}),
                    on=["firm_id", "year"], how="left")
    out.loc[bt, "ctl3_oss_share"] = out.loc[bt, "_oss_share"]
    out = out.drop(columns=["_oss_share"])
    assert len(out) == n, "apply_ctl3 changed row count"
    return out[list(panel.columns)]


def main() -> None:
    df = load_oss_flags()
    fy = firm_year_oss(df)
    print(f"OSS corpus: {len(df)} decisions across {len(fy)} firm-years; "
          f"share of OSS decisions: {df['oss'].mean():.2f}")
    print(fy.to_string(index=False))


if __name__ == "__main__":
    main()
