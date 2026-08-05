"""Download IE modified GNI* and headline GDP annual series (current prices, EUR
million) from the CSO PxStat JSON-stat read API into data/ie/cso/cso_macro.csv.

Table codes (resolved against the live PxStat catalogue on 2026-06-21,
verified at https://ws.cso.ie/public/api.restful/PxStat.Data.Cube_API.ReadDataset/NA001/JSON-stat/2.0/en):

    NA001   — "Modified Gross National Income at Current Market Prices"
              Multi-dimensional table: STATISTIC × TLIST(A1) × C03399V04176
              Contains both GDP (item 01) and Modified GNI* (item 10) as rows
              in the same table. Units: Euro Million. Years: 1995–2024.

              Item codes within C03399V04176:
                "01" → GDP at current market prices
                "10" → Modified gross national income at current market prices (GNI*)

API host verified: https://ws.cso.ie (not data.cso.ie which redirects)
API URL format:
    https://ws.cso.ie/public/api.restful/PxStat.Data.Cube_API.ReadDataset/{code}/JSON-stat/2.0/en

Sanity ranges (EUR million, 2018–2024):
    GNI* ≈ 190,000–325,000
    GDP  ≈ 330,000–550,000
"""
from pathlib import Path

import pandas as pd
import requests

BASE = Path(__file__).resolve().parent.parent
OUT_CSV = BASE / "data" / "ie" / "cso" / "cso_macro.csv"
YEARS = list(range(2018, 2026))

API = "https://ws.cso.ie/public/api.restful/PxStat.Data.Cube_API.ReadDataset/{code}/JSON-stat/2.0/en"

# Single table containing both GDP and modified GNI* at current prices
NA001_TABLE = "NA001"

# Item category codes within NA001's C03399V04176 dimension
ITEM_GDP = "01"    # "1. Gross domestic product at current market prices"
ITEM_GNI = "10"   # "10. Modified gross national income at current market prices"


def parse_jsonstat(payload: dict, value_label: str = "") -> dict:
    """Return {year:int -> value:float} from a single-time-dimension JSON-stat 2.0.

    Handles the simple case where the only dimension is a time list (TLIST*).
    For multi-dimensional tables use parse_jsonstat_item() instead.
    """
    tdim = next(d for d in payload["id"] if d.upper().startswith("TLIST"))
    idx = payload["dimension"][tdim]["category"]["index"]
    # idx maps year-string -> position in the flat value array (single dimension)
    values = payload["value"]
    out = {}
    for ystr, pos in idx.items():
        try:
            y = int(str(ystr)[:4])
        except ValueError:
            continue
        v = values[pos] if isinstance(values, list) else values.get(str(pos))
        if v is not None:
            out[y] = float(v)
    return out


def _cat_index_to_dict(idx) -> dict:
    """Normalise JSON-stat category index to {code: position} dict.

    The PxStat API returns the index as either:
      - a list  ["01", "02", ...] where position = list index
      - a dict  {"01": 0, "02": 1, ...} (JSON-stat spec form)
    Both are valid JSON-stat 2.0; normalise to dict form for consistent lookup.
    """
    if isinstance(idx, dict):
        return idx
    # list form: position is the list index
    return {code: pos for pos, code in enumerate(idx)}


def parse_jsonstat_item(payload: dict, item_code: str) -> dict:
    """Return {year:int -> value:float} for one item from a multi-dim JSON-stat 2.0.

    Handles NA001's 3-dimensional structure: STATISTIC × TLIST(A1) × C03399V04176.
    The value array is row-major (rightmost dim varies fastest):
        flat_index = stat_pos * (n_years * n_items) + year_pos * n_items + item_pos
    """
    dim_ids = payload["id"]
    size = payload["size"]
    values = payload["value"]

    # Identify dimension roles
    tlist_id = next(d for d in dim_ids if d.upper().startswith("TLIST"))
    item_dim_id = next(
        d for d in dim_ids if d != tlist_id and not d.upper().startswith("STATISTIC")
    )

    year_idx = _cat_index_to_dict(
        payload["dimension"][tlist_id]["category"]["index"]
    )   # year_str -> pos
    item_idx = _cat_index_to_dict(
        payload["dimension"][item_dim_id]["category"]["index"]
    )  # code -> pos

    # Dimension sizes in order
    dim_sizes = dict(zip(dim_ids, size))
    n_years = dim_sizes[tlist_id]
    n_items = dim_sizes[item_dim_id]

    item_pos = item_idx[item_code]
    out = {}
    for ystr, yr_pos in year_idx.items():
        try:
            y = int(str(ystr)[:4])
        except ValueError:
            continue
        # All non-time/non-item dims (STATISTIC) have only 1 category each → pos=0
        flat = yr_pos * n_items + item_pos
        v = values[flat] if isinstance(values, list) else values.get(str(flat))
        if v is not None:
            out[y] = float(v)
    return out


def _fetch(code: str) -> dict:
    r = requests.get(API.format(code=code), timeout=60)
    r.raise_for_status()
    return r.json()


def main():
    print(f"Fetching NA001 (GDP + modified GNI*) from CSO PxStat ...")
    payload = _fetch(NA001_TABLE)

    gni = parse_jsonstat_item(payload, ITEM_GNI)
    gdp = parse_jsonstat_item(payload, ITEM_GDP)

    rows = [
        {"year": y, "gnistar_eur_m": gni.get(y), "gdp_eur_m": gdp.get(y)}
        for y in YEARS
    ]
    out = pd.DataFrame(rows)
    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT_CSV, index=False)
    print(f"Wrote {OUT_CSV}")
    print(out.to_string(index=False))

    # Sanity checks
    for y in range(2018, 2025):
        row = out[out["year"] == y]
        if row.empty or pd.isna(row["gnistar_eur_m"].values[0]):
            print(f"WARNING: GNI* missing for {y}")
            continue
        g = row["gnistar_eur_m"].values[0]
        d = row["gdp_eur_m"].values[0]
        if not (150_000 < g < 400_000):
            print(f"WARNING: GNI* for {y} = {g:,.0f} — outside expected range")
        if not (250_000 < d < 700_000):
            print(f"WARNING: GDP for {y} = {d:,.0f} — outside expected range")
        if g > d:
            print(f"WARNING: GNI* ({g:,.0f}) > GDP ({d:,.0f}) for {y} — unexpected")


if __name__ == "__main__":
    main()
