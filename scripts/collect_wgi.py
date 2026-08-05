"""
Collect World Bank Worldwide Governance Indicators (WGI).

Downloads Government Effectiveness estimates for EU-27 countries.
Source: https://info.worldbank.org/governance/wgi/

Outputs CSV to data/eu/wgi/
"""

import os
import pandas as pd
import requests
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
# Output root repointed to data/eu on 2026-08-03 (end-to-end reproduction test).
# The 2026-05-03 pivot moved the EU-27 tree under data/eu/ but this collector kept
# writing to the pre-pivot path, so re-running it created a stray directory and
# refreshed nothing -- assemble_eu_panel.py reads data/eu/. Override with ASDS_DATA_DIR.
DATA_ROOT = Path(os.environ.get("ASDS_DATA_DIR", BASE_DIR / "data" / "eu"))
DATA_DIR = DATA_ROOT / "wgi"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# ISO3 codes for EU-27
EU27_ISO3 = {
    "AUT": "AT", "BEL": "BE", "BGR": "BG", "HRV": "HR", "CYP": "CY",
    "CZE": "CZ", "DNK": "DK", "EST": "EE", "FIN": "FI", "FRA": "FR",
    "DEU": "DE", "GRC": "GR", "HUN": "HU", "IRL": "IE", "ITA": "IT",
    "LVA": "LV", "LTU": "LT", "LUX": "LU", "MLT": "MT", "NLD": "NL",
    "POL": "PL", "PRT": "PT", "ROU": "RO", "SVK": "SK", "SVN": "SI",
    "ESP": "ES", "SWE": "SE",
}

YEARS = list(range(2018, 2025))  # WGI typically lags 1-2 years


def collect_wgi():
    """
    Download WGI data from the World Bank API.
    Indicator: GOV_WGI_GE.EST under source 3 (Worldwide Governance Indicators).
    The pre-2025 short code `GE.EST` was retired in the WGI 2025 methodology revision;
    indicators now carry a source-prefix.
    """
    print("Fetching WGI Government Effectiveness...")

    countries = ";".join(EU27_ISO3.keys())
    url = f"https://api.worldbank.org/v2/country/{countries}/indicator/GOV_WGI_GE.EST"
    params = {
        "date": "2018:2025",
        "format": "json",
        "source": 3,
        "per_page": 1000,
    }

    resp = requests.get(url, params=params, timeout=60)
    resp.raise_for_status()

    result = resp.json()
    if not isinstance(result, list) or len(result) < 2 or not isinstance(result[1], list):
        raise RuntimeError(f"Unexpected WGI API response: {result}")

    records = result[1]
    rows = []
    for r in records:
        if r["value"] is not None:
            iso3 = r["country"]["id"]
            rows.append({
                "country_code": EU27_ISO3.get(iso3, iso3),
                "country_name": r["country"]["value"],
                "year": int(r["date"]),
                "gov_effectiveness": r["value"],
            })

    df = pd.DataFrame(rows)
    df = df.sort_values(["country_code", "year"]).reset_index(drop=True)

    out_path = DATA_DIR / "gov_effectiveness.csv"
    df.to_csv(out_path, index=False)
    print(f"  Saved {len(df)} rows to {out_path}")

    # Summary
    years_covered = sorted(df["year"].unique())
    countries_covered = df["country_code"].nunique()
    print(f"  Coverage: {countries_covered} countries, years {min(years_covered)}-{max(years_covered)}")

    return df


if __name__ == "__main__":
    collect_wgi()
    print(f"\nDone. Check {DATA_DIR} for output.")
