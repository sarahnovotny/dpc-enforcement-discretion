"""
Process Orbis export of Big Tech EU subsidiaries.

The export is in "block" format: each parent has a header row, then its
subsidiaries below. This script:
1. Forward-fills the GUO (Global Ultimate Owner) across each block
2. Filters to EU-27 subsidiaries only
3. Deduplicates (subsidiaries that appear multiple times through different
   ownership paths)
4. Produces a clean per-subsidiary table and a country-level aggregation

Outputs to data/orbis/
"""

import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ORBIS_DIR = BASE_DIR / "data" / "eu" / "orbis"

EU27 = {
    "AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR",
    "DE", "GR", "HU", "IE", "IT", "LV", "LT", "LU", "MT", "NL",
    "PL", "PT", "RO", "SK", "SI", "ES", "SE",
}

# Map each of the 13 designated parent GUOs to a canonical label.
# Orbis may return slight variations (e.g. X Holdings Corp vs X Corp).
GUO_TO_COMPANY = {
    "ALPHABET INC.": "Alphabet",
    "ALPHABET HOLDING COMPANY, INC.": "Alphabet",
    "AMAZON.COM, INC.": "Amazon",
    "APPLE INC.": "Apple",
    "BYTEDANCE LTD": "ByteDance",
    "BYTEDANCE LTD.": "ByteDance",
    "BYTEDANCE TECHNOLOGY LTD.": "ByteDance",
    "META PLATFORMS, INC.": "Meta",
    "MICROSOFT CORPORATION": "Microsoft",
    "BOOKING HOLDINGS INC.": "Booking Holdings",
    "X CORP.": "X Corp",
    "X HOLDINGS, CORP.": "X Corp",
    "X.AI LLC": "X Corp",  # X's AI arm, still Musk-controlled
    "TWITTER, INC.": "X Corp",
    "SNAP INC.": "Snap",
    "MR EVAN THOMAS SPIEGEL": "Snap",  # Snap's UO sometimes resolved to Spiegel personally
    "PINTEREST, INC.": "Pinterest",
    "ALIBABA GROUP HOLDING LIMITED": "Alibaba",
    "PDD HOLDINGS INC.": "PDD Holdings",
    "ROADGET BUSINESS PTE. LTD.": "Shein",
    "BEAUTY OF FASHION INVESTMENT CO., LTD": "Shein",  # Known Shein-related holding
}


def load_and_clean(filepath):
    """Load the Orbis CSV and forward-fill GUO."""
    df = pd.read_csv(filepath)
    print(f"Loaded {len(df)} rows, {len(df.columns)} columns")

    # Forward-fill GUO-related columns so every row inherits its block's GUO
    for col in ["GUO - Name", "GUO - BvD ID number", "GUO - Ticker symbol"]:
        df[col] = df[col].ffill()

    # Drop rows that are "No data fulfill your filter criteria" placeholders
    mask = df["SUB - Country ISO code"].astype(str).str.contains("No data", case=False, na=False)
    placeholders = mask.sum()
    df = df[~mask].copy()
    print(f"Dropped {placeholders} placeholder rows")

    # Map GUO → canonical company group
    df["company_group"] = df["GUO - Name"].map(GUO_TO_COMPANY)
    unmapped = df[df["company_group"].isna() & df["GUO - Name"].notna()]["GUO - Name"].unique()
    if len(unmapped) > 0:
        print(f"WARNING: unmapped GUOs: {list(unmapped)}")

    return df


def build_subsidiary_table(df):
    """Build one row per (GUO, subsidiary) pair."""
    # Keep only the SUB columns we care about
    wanted = {
        "company_group": "company_group",
        "GUO - Name": "guo_name",
        "GUO - BvD ID number": "guo_bvd_id",
        "SUB - Name": "subsidiary_name",
        "SUB - BvD ID number": "subsidiary_bvd_id",
        "SUB - Country ISO code": "country_code",
        "SUB - City": "city",
        "SUB - NACE,Core code": "nace_code",
        "SUB - NACE,text description": "nace_description",
        "SUB - Direct %": "direct_pct",
        "SUB - Total %": "total_pct",
        "SUB - Status": "sub_status",
        "SUB - Operating revenue (Turnover) m USD": "sub_revenue_m_usd",
        "SUB - Total assets m USD": "sub_total_assets_m_usd",
        "SUB - Number of employees": "sub_employees",
    }
    subset = df[list(wanted.keys())].rename(columns=wanted)

    # Filter to EU-27 only
    subset = subset[subset["country_code"].isin(EU27)].copy()

    # Deduplicate on (GUO, subsidiary BvD ID) — a sub can appear via multiple paths
    before = len(subset)
    subset = subset.drop_duplicates(subset=["company_group", "subsidiary_bvd_id"])
    print(f"Deduplicated: {before} → {len(subset)} rows")

    return subset


def build_country_panel(subsidiaries):
    """Aggregate to country level for panel merge."""
    # Per company × country counts
    company_country = (
        subsidiaries.groupby(["company_group", "country_code"])
        .size()
        .reset_index(name="subsidiary_count")
    )

    # Total Big Tech subsidiaries per country
    country_totals = (
        subsidiaries.groupby("country_code")
        .agg(
            num_bigtech_subsidiaries=("subsidiary_bvd_id", "count"),
            num_bigtech_parents=("company_group", "nunique"),
        )
        .reset_index()
    )

    return company_country, country_totals


if __name__ == "__main__":
    src = ORBIS_DIR / "Export 16_04_2026 22_01.csv"
    df = load_and_clean(src)

    # Per-subsidiary clean table
    subs = build_subsidiary_table(df)
    subs_path = ORBIS_DIR / "bigtech_eu_subsidiaries.csv"
    subs.to_csv(subs_path, index=False)
    print(f"\nSaved {len(subs)} EU-27 subsidiaries to {subs_path}")

    # Coverage summary
    print("\n=== COVERAGE BY COMPANY ===")
    print(subs["company_group"].value_counts().to_string())

    print("\n=== COVERAGE BY COUNTRY ===")
    print(subs["country_code"].value_counts().to_string())

    # Panel aggregations
    company_country, country_totals = build_country_panel(subs)

    cc_path = ORBIS_DIR / "subsidiaries_company_country.csv"
    company_country.to_csv(cc_path, index=False)
    print(f"\nSaved company-country matrix to {cc_path}")

    ct_path = ORBIS_DIR / "subsidiaries_country_totals.csv"
    country_totals.to_csv(ct_path, index=False)
    print(f"Saved country totals to {ct_path}")

    print("\n=== COUNTRY TOTALS (top 15) ===")
    print(country_totals.sort_values("num_bigtech_subsidiaries", ascending=False).head(15).to_string(index=False))
