"""
Collect control variables from Eurostat.

Downloads:
- GDP per capita in PPS (nama_10_pc)
- Population (demo_pjan)

Outputs CSVs to data/eu/eurostat/
"""

import os
import io
import requests
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
# Output root repointed to data/eu on 2026-08-03 (end-to-end reproduction test).
# The 2026-05-03 pivot moved the EU-27 tree under data/eu/ but this collector kept
# writing to the pre-pivot path, so re-running it created a stray directory and
# refreshed nothing -- assemble_eu_panel.py reads data/eu/. Override with ASDS_DATA_DIR.
DATA_ROOT = Path(os.environ.get("ASDS_DATA_DIR", BASE_DIR / "data" / "eu"))
DATA_DIR = DATA_ROOT / "eurostat"
DATA_DIR.mkdir(parents=True, exist_ok=True)

EU27_CODES = [
    "AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR",
    "DE", "EL", "HU", "IE", "IT", "LV", "LT", "LU", "MT", "NL",
    "PL", "PT", "RO", "SK", "SI", "ES", "SE",
]

# Eurostat uses EL for Greece
CODE_MAP = {"EL": "GR"}

YEARS = list(range(2018, 2026))


def fetch_eurostat_json(dataset_code, params):
    """Fetch data from Eurostat's JSON API."""
    base_url = f"https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/{dataset_code}"
    resp = requests.get(base_url, params=params, timeout=60)
    resp.raise_for_status()
    return resp.json()


def parse_eurostat_json(data, value_label):
    """Parse Eurostat JSON-stat format into a DataFrame."""
    dimensions = data["dimension"]
    size = data["size"]
    values = data["value"]

    # Get dimension labels and indices
    dim_ids = list(dimensions.keys())
    dim_labels = {}
    for dim_id in dim_ids:
        cat = dimensions[dim_id]["category"]
        index = cat["index"]
        label = cat.get("label", index)
        if isinstance(index, dict):
            dim_labels[dim_id] = {v: k for k, v in index.items()}
        else:
            dim_labels[dim_id] = {i: v for i, v in enumerate(index)}

    # Build rows from flat value dict
    rows = []
    for flat_idx_str, val in values.items():
        flat_idx = int(flat_idx_str)
        indices = []
        remainder = flat_idx
        for s in reversed(size):
            indices.append(remainder % s)
            remainder //= s
        indices.reverse()

        row = {}
        for i, dim_id in enumerate(dim_ids):
            row[dim_id] = dim_labels[dim_id].get(indices[i], indices[i])
        row[value_label] = val
        rows.append(row)

    return pd.DataFrame(rows)


def collect_gdp_per_capita():
    """GDP per capita in PPS (Purchasing Power Standards)."""
    print("Fetching GDP per capita (PPS)...")

    # Eurostat API requires individual country codes, not comma-separated
    # Unit code is CP_PPS_EU27_2020_HAB (not CP_PPS_HAB)
    all_rows = []
    for geo in EU27_CODES:
        params = {
            "freq": "A",
            "geo": geo,
            "unit": "CP_PPS_EU27_2020_HAB",
            "na_item": "B1GQ",
        }
        try:
            data = fetch_eurostat_json("nama_10_pc", params)
            values = data.get("value", {})
            time_dim = data.get("dimension", {}).get("time", {}).get("category", {}).get("index", {})
            for time_key, time_idx in time_dim.items():
                year = int(time_key)
                if year in YEARS and str(time_idx) in values:
                    all_rows.append({
                        "country_code": CODE_MAP.get(geo, geo),
                        "year": year,
                        "gdp_per_capita_pps": values[str(time_idx)],
                    })
        except Exception as e:
            print(f"  Failed for {geo}: {e}")

    if all_rows:
        df_out = pd.DataFrame(all_rows)
        df_out = df_out.sort_values(["country_code", "year"]).reset_index(drop=True)
        out_path = DATA_DIR / "gdp_per_capita_pps.csv"
        df_out.to_csv(out_path, index=False)
        print(f"  Saved {len(df_out)} rows to {out_path}")
        return df_out
    else:
        print("  No data collected!")
        return None


def collect_population():
    """Total population on 1 January."""
    print("Fetching population...")

    all_rows = []
    for geo in EU27_CODES:
        params = {
            "freq": "A",
            "geo": geo,
            "sex": "T",
            "age": "TOTAL",
        }
        try:
            data = fetch_eurostat_json("demo_pjan", params)
            values = data.get("value", {})
            time_dim = data.get("dimension", {}).get("time", {}).get("category", {}).get("index", {})
            for time_key, time_idx in time_dim.items():
                year = int(time_key)
                if year in YEARS and str(time_idx) in values:
                    all_rows.append({
                        "country_code": CODE_MAP.get(geo, geo),
                        "year": year,
                        "population": values[str(time_idx)],
                    })
        except Exception as e:
            print(f"  Failed for {geo}: {e}")

    if all_rows:
        df_out = pd.DataFrame(all_rows)
        df_out = df_out.sort_values(["country_code", "year"]).reset_index(drop=True)
        out_path = DATA_DIR / "population.csv"
        df_out.to_csv(out_path, index=False)
        print(f"  Saved {len(df_out)} rows to {out_path}")
        return df_out
    else:
        print("  No data collected!")
        return None


if __name__ == "__main__":
    collect_gdp_per_capita()
    collect_population()
    print(f"\nDone. Check {DATA_DIR} for outputs.")
