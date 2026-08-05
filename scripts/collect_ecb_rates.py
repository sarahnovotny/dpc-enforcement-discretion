"""Fetch ECB year-end reference rates (2018-2025) → committed CSVs.

Reproducible, standalone: hits the public Frankfurter API (api.frankfurter.dev),
which serves the ECB euro foreign-exchange reference rates with no key. For a
year Y the rate is the ECB reference rate on 31 Dec Y (or the nearest prior
business day, which the API resolves and reports).

Two outputs:

1. USD->EUR only, used to convert the Centric FY2018 gap-fill turnover
   (recorded in th USD; the entity no longer resolves in Orbis so a fresh EUR
   pull is impossible) into EUR for the control-cohort panel. All other
   control turnover comes from the Orbis EUR re-pull directly.
   Output: data/ie/manual/ecb_usd_eur_yearend.csv (year, rate_date, eur_per_usd).

2. ctl1 — USD+CNY -> EUR, used by collect_guo_size.py to convert the
   public-filings GUO corpus (revenue in native USD or CNY) into th EUR.
   Output: data/ie/manual/ecb_fx_yearend.csv (year, ccy, eur_per_ccy).
"""

from pathlib import Path
import csv

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "data" / "ie" / "manual" / "ecb_usd_eur_yearend.csv"
FX_OUT = BASE / "data" / "ie" / "manual" / "ecb_fx_yearend.csv"
YEARS = range(2018, 2026)
FX_CCY = ["USD", "CNY"]
API = "https://api.frankfurter.dev/v1"


def fetch_year_end(session, year: int) -> dict:
    r = session.get(f"{API}/{year}-12-31",
                    params={"base": "USD", "symbols": "EUR"},
                    headers={"Accept": "application/json",
                             "User-Agent": "asds-thesis-research/1.0"},
                    timeout=30)
    r.raise_for_status()
    j = r.json()
    return {"year": year, "rate_date": j["date"], "eur_per_usd": j["rates"]["EUR"]}


def fetch_year_end_fx(session, year: int, ccy: str) -> dict:
    r = session.get(f"{API}/{year}-12-31",
                    params={"base": ccy, "symbols": "EUR"},
                    headers={"Accept": "application/json",
                             "User-Agent": "asds-thesis-research/1.0"},
                    timeout=30)
    r.raise_for_status()
    j = r.json()
    return {"year": year, "ccy": ccy, "eur_per_ccy": j["rates"]["EUR"]}


def main() -> None:
    import requests
    session = requests.Session()
    rows = [fetch_year_end(session, y) for y in YEARS]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["year", "rate_date", "eur_per_usd"])
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(f"  {r['year']}: {r['rate_date']} -> {r['eur_per_usd']} EUR/USD")
    print(f"Wrote {OUT}")

    fx_rows = [fetch_year_end_fx(session, y, c) for y in YEARS for c in FX_CCY]
    FX_OUT.parent.mkdir(parents=True, exist_ok=True)
    with FX_OUT.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["year", "ccy", "eur_per_ccy"])
        w.writeheader()
        w.writerows(fx_rows)
    for r in fx_rows:
        print(f"  {r['year']} {r['ccy']}: {r['eur_per_ccy']} EUR/{r['ccy']}")
    print(f"Wrote {FX_OUT}")


if __name__ == "__main__":
    main()
