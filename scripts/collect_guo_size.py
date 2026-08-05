"""ctl1 — convert the public-filings GUO corpus to the assembler's shape.

Reads data/ie/guo_public/guo_size_public.csv (revenue in MILLIONS of native
currency; see that directory's README for fiscal-year mapping and the
filing/press src_quality vocabulary) and data/ie/manual/ecb_fx_yearend.csv
(ECB year-end reference rates, written by collect_ecb_rates.py), and writes
data/ie/guo_public/guo_size_th_eur.csv with exactly the columns the Big Tech
assembler's GUO hook expects: firm_id, year, guo_turnover_th_eur.

guo_turnover_th_eur = revenue_m * 1000 * eur_per_ccy(year). Year-end FX (vs
fiscal-period average) is a documented simplification — immaterial for a
log-scale control (spec 2026-07-04 §3).

Basis note: PUBLIC FILINGS, not Orbis GUO consolidated (PROCESS_LOG entry,
2026-07-04, supersedes the Big Tech spec §8 source claim).
"""
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
CORPUS = BASE / "data" / "ie" / "guo_public" / "guo_size_public.csv"
FX_CSV = BASE / "data" / "ie" / "manual" / "ecb_fx_yearend.csv"
OUT = BASE / "data" / "ie" / "guo_public" / "guo_size_th_eur.csv"

ALLOWED_CCY = {"USD", "CNY"}
ALLOWED_QUALITY = {"filing", "press"}


def load_guo_corpus(path: Path = CORPUS) -> pd.DataFrame:
    df = pd.read_csv(path, comment="#")
    assert not df.duplicated(["firm_id", "year"]).any(), "duplicate firm-year"
    assert df["revenue_ccy"].isin(ALLOWED_CCY).all(), "unknown revenue_ccy"
    assert df["src_quality"].isin(ALLOWED_QUALITY).all(), "unknown src_quality"
    df["revenue_m"] = pd.to_numeric(df["revenue_m"])
    assert (df["revenue_m"] > 0).all(), "non-positive revenue"
    assert df["src"].astype(str).str.startswith("http").all(), "uncited row"
    df["year"] = df["year"].astype(int)
    return df


def load_fx(path: Path = FX_CSV) -> dict:
    fx = pd.read_csv(path)
    return {(int(r.year), str(r.ccy)): float(r.eur_per_ccy)
            for r in fx.itertuples()}


def convert(corpus: pd.DataFrame, fx: dict) -> pd.DataFrame:
    recs = []
    for r in corpus.itertuples():
        key = (int(r.year), str(r.revenue_ccy))
        assert key in fx, f"missing ECB rate for {key}"
        recs.append({
            "firm_id": r.firm_id, "year": int(r.year),
            "guo_turnover_th_eur": float(r.revenue_m) * 1000.0 * fx[key],
        })
    return pd.DataFrame(recs)


def main() -> None:
    out = convert(load_guo_corpus(), load_fx())
    out.sort_values(["firm_id", "year"]).to_csv(OUT, index=False)
    print(f"Wrote {OUT} ({len(out)} firm-years, "
          f"{out['firm_id'].nunique()} firms)")


if __name__ == "__main__":
    main()
