"""ctl2 — DPC capacity series (annual budget EUR + year-end headcount).

Curated cited corpus (the dv3_inquiry_durations.csv pattern): every non-blank
value carries a source URL fetched at curation time + a verbatim quote.
Primary source: the DPC's own annual reports (dataprotection.ie). Budget =
the year's funding/grant allocation in EUR; headcount = staff at year-end
(measure recorded in `note` if the report publishes WTE instead).

ANALYTIC NOTE: ctl2 is year-level -> collinear with year FE; it identifies
only in the pooled/RE specifications (spec 2026-07-04 §1).

Spec: docs/superpowers/specs/2026-07-04-ctl-batch-design.md §1
"""
from io import StringIO
from pathlib import Path

import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
CORPUS = BASE / "data" / "ie" / "dpc_capacity" / "dpc_capacity.csv"

REQUIRED_COLUMNS = [
    "year", "budget_eur", "budget_src", "budget_quote",
    "headcount", "headcount_src", "headcount_quote", "note",
]


def _blank(v) -> bool:
    if v is None:
        return True
    if isinstance(v, float) and np.isnan(v):
        return True
    return str(v).strip() == ""


def load_capacity(path: Path = CORPUS) -> pd.DataFrame:
    """Read the corpus (stripping '#' comment lines), validate, type."""
    with open(path) as fh:
        body = "".join(ln for ln in fh if not ln.lstrip().startswith("#"))
    df = pd.read_csv(StringIO(body), dtype=str)
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    assert not missing, f"capacity corpus missing columns: {missing}"
    df["year"] = df["year"].astype(int)
    assert df["year"].is_unique, "duplicate year in capacity corpus"
    for col in ("budget_eur", "headcount"):
        df[col] = pd.to_numeric(df[col])
        bad = df[df[col].notna() & (df[col] <= 0)]
        assert bad.empty, f"non-positive {col}: {bad['year'].tolist()}"
    # citation contract: every non-blank value has src + quote
    for r in df.itertuples():
        if not pd.isna(r.budget_eur):
            assert not _blank(r.budget_src) and not _blank(r.budget_quote), (
                f"{r.year}: budget without src/quote")
        if not pd.isna(r.headcount):
            assert not _blank(r.headcount_src) and not _blank(r.headcount_quote), (
                f"{r.year}: headcount without src/quote")
    return df


def apply_ctl2(panel: pd.DataFrame, path: Path = CORPUS) -> pd.DataFrame:
    """Fill ctl2_dpc_budget / ctl2_dpc_headcount by year (all rows — capacity
    is a property of the year, not the firm). Shape and column order kept."""
    cap = load_capacity(path)[["year", "budget_eur", "headcount"]].rename(
        columns={"budget_eur": "ctl2_dpc_budget",
                 "headcount": "ctl2_dpc_headcount"})
    out = panel.drop(columns=["ctl2_dpc_budget", "ctl2_dpc_headcount"])
    n = len(out)
    out = out.merge(cap, on="year", how="left")
    assert len(out) == n, "apply_ctl2 changed row count"
    return out[list(panel.columns)]


def main() -> None:
    df = load_capacity()
    print(f"DPC capacity corpus: {len(df)} years, "
          f"budget {int(df['budget_eur'].notna().sum())}/8, "
          f"headcount {int(df['headcount'].notna().sum())}/8")
    print(df[["year", "budget_eur", "headcount"]].to_string(index=False))


if __name__ == "__main__":
    main()
