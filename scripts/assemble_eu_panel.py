"""
Assemble the EU-27 country-year panel dataset.

Merges all collected data into a single panel:
- Enforcement data (DV)
- Corporate presence and lobbying data (IV)
- Control variables

Output: data/eu/processed/EU27_panel.csv
"""

import re

import numpy as np
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "eu"
OUT_DIR = DATA_DIR / "processed"
OUT_DIR.mkdir(parents=True, exist_ok=True)

EU27_CODES = [
    "AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR",
    "DE", "GR", "HU", "IE", "IT", "LV", "LT", "LU", "MT", "NL",
    "PL", "PT", "RO", "SK", "SI", "ES", "SE",
]

YEARS = list(range(2018, 2026))

# Inline duplicate of the alias list in scripts/eu_eda_timeseries_ie_split.py.
# Used to exclude IE-cross-border fines (controller ∈ 13 thesis-sample companies)
# from the R2 aggregate per PROCESS_LOG entry 16. Kept in-file deliberately —
# refactoring both call sites onto data/eu/manual/hq_locations.csv is a peer-review
# item (not scheduled for the OLS unblock). If you edit one list, edit both.
THESIS_ALIASES_IE_SPLIT = [
    "alphabet", "google",
    "amazon",
    "apple",
    "bytedance", "tiktok",
    "meta", "facebook", "instagram", "whatsapp",
    "microsoft", "linkedin",
    "booking",
    "x corp", "twitter",
    "snap",
    "pinterest",
    "alibaba", "aliexpress",
    "pdd", "temu",
    "shein", "roadget",
]


def _is_thesis_sample_controller(controller) -> bool:
    if not isinstance(controller, str):
        return False
    low = controller.lower()
    return any(a in low for a in THESIS_ALIASES_IE_SPLIT)


def _midpoint_from_lower(lower) -> float:
    """Approximate TR band midpoint from its lower bound.

    Transparency Register band widths are not uniform across the scale: ~10-15k
    at the bottom, 50k-100k in the mid range, 250k-500k at the upper end, and
    open-topped above 10M. This lookup is a best-fit approximation for the
    midpoint from a known lower bound — accurate to ~5% of the value in the
    5–10M range where band widths are inconsistent (some registrants declared
    pre-2024 1M-wide bands; others use the post-2024 500k-wide bands).

    Open-topped band (≥ 10M) uses the CEO-convention midpoint (lower + 1M),
    matching PROCESS_LOG entry 17.
    """
    if lower is None or (isinstance(lower, float) and np.isnan(lower)):
        return np.nan
    v = int(lower)
    if v < 10_000:      width = 10_000
    elif v < 25_000:    width = 15_000
    elif v < 50_000:    width = 25_000
    elif v < 100_000:   width = 50_000
    elif v < 1_000_000: width = 100_000
    elif v < 5_000_000: width = 250_000
    elif v < 10_000_000: width = 500_000
    else:               # open-topped ≥ 10M
        return float(v + 1_000_000)
    return float(v + width / 2)


def _parse_lobbying_range(s):
    """Transparency Register range string → (midpoint_eur, lower_bound_eur).

    Per PROCESS_LOG entry 17 (Resolution):
      - closed range "A - B" → midpoint = (A + B) / 2, lower = A
      - open-topped "≥ 10 000 000" / ">= 10 000 000" → midpoint = A + 1M (CEO
        convention), lower = A
      - unparseable / NaN → (NaN, NaN)
    """
    if not isinstance(s, str):
        return (np.nan, np.nan)
    t = s.strip()
    m = re.match(r"(?:≥|>=)\s*([\d\s]+)", t)
    if m:
        low = int(m.group(1).replace(" ", ""))
        return (float(low + 1_000_000), float(low))
    m = re.match(r"([\d\s]+?)\s*-\s*([\d\s]+)", t)
    if m:
        low = int(m.group(1).replace(" ", ""))
        high = int(m.group(2).replace(" ", ""))
        return ((low + high) / 2.0, float(low))
    return (np.nan, np.nan)


def create_skeleton():
    """Create the base country-year skeleton."""
    rows = [{"country_code": c, "year": y} for c in EU27_CODES for y in YEARS]
    df = pd.DataFrame(rows)
    print(f"Skeleton: {len(df)} rows ({len(EU27_CODES)} countries x {len(YEARS)} years)")
    return df


def merge_if_exists(panel, filepath, merge_on, label):
    """Merge a dataset if the file exists, otherwise warn."""
    path = Path(filepath)
    if path.exists():
        df = pd.read_csv(path)
        # Ensure consistent types
        if "year" in df.columns:
            df["year"] = df["year"].astype(int)
        if "country_code" in df.columns:
            df["country_code"] = df["country_code"].astype(str)

        panel = panel.merge(df, on=merge_on, how="left")
        matched = panel[df.columns[-1]].notna().sum()
        print(f"  Merged {label}: {matched}/{len(panel)} rows matched")
    else:
        print(f"  MISSING: {label} ({path})")
    return panel


def load_manual_files(panel):
    """Merge time-invariant manual coding files."""

    # Legal tradition
    lt_path = DATA_DIR / "manual" / "legal_tradition.csv"
    if lt_path.exists():
        lt = pd.read_csv(lt_path)
        panel = panel.merge(lt[["country_code", "legal_tradition"]], on="country_code", how="left")
        print(f"  Merged legal tradition: {panel['legal_tradition'].notna().sum()} matched")

    # EU membership
    eu_path = DATA_DIR / "manual" / "eu_membership.csv"
    if eu_path.exists():
        eu = pd.read_csv(eu_path)
        panel = panel.merge(eu[["country_code", "accession_year"]], on="country_code", how="left")
        panel["eu_membership_years"] = panel["year"] - panel["accession_year"]
        print(f"  Merged EU membership: {panel['accession_year'].notna().sum()} matched")

    # HQ locations — create binary indicator
    hq_path = DATA_DIR / "manual" / "hq_locations.csv"
    if hq_path.exists():
        hq = pd.read_csv(hq_path)
        hq_countries = hq["eu_emea_hq_country"].unique()
        panel["hosts_bigtech_hq"] = panel["country_code"].isin(hq_countries).astype(int)
        hq_count = hq.groupby("eu_emea_hq_country").size().reset_index(name="num_bigtech_hqs")
        hq_count = hq_count.rename(columns={"eu_emea_hq_country": "country_code"})
        panel = panel.merge(hq_count, on="country_code", how="left")
        panel["num_bigtech_hqs"] = panel["num_bigtech_hqs"].fillna(0).astype(int)
        print(f"  Merged HQ locations: {panel['hosts_bigtech_hq'].sum()} country-years hosting HQs")

    return panel


def aggregate_enforcement(panel):
    """Aggregate GDPR enforcement data to country-year level."""
    enf_path = DATA_DIR / "enforcement" / "enforcement_tracker_eu27.csv"
    if not enf_path.exists():
        print("  MISSING: enforcement tracker data")
        return panel

    df = pd.read_csv(enf_path)
    print(f"  Raw enforcement data: {len(df)} fines")

    # Aggregate to country-year: fine count, total value, mean value
    # Filter to rows with valid country_code and year
    df_valid = df[df["country_code"].isin(EU27_CODES) & df["year"].notna()].copy()
    df_valid["year"] = df_valid["year"].astype(int)

    # IE-cross-border flag: IE-issued fines against the 13 thesis-sample
    # multinationals, matched against the inline alias list above. Drives the
    # R2 robustness aggregate per PROCESS_LOG entry 16.
    df_valid["_is_ie_cb"] = (df_valid["country_code"] == "IE") & df_valid["controller"].apply(
        _is_thesis_sample_controller
    )

    agg = (
        df_valid.groupby(["country_code", "year"])
        .agg(
            fine_count=("etid", "count"),
            fine_total_eur=("fine_eur_numeric", "sum"),
            fine_mean_eur=("fine_eur_numeric", "mean"),
            fine_max_eur=("fine_eur_numeric", "max"),
        )
        .reset_index()
    )

    # R2 aggregate: fine_total excluding IE-cross-border rows.
    agg_ex = (
        df_valid.loc[~df_valid["_is_ie_cb"]]
        .groupby(["country_code", "year"])["fine_eur_numeric"]
        .sum()
        .reset_index(name="fine_total_eur_ex_ie_cb")
    )

    panel = panel.merge(agg, on=["country_code", "year"], how="left")
    panel = panel.merge(agg_ex, on=["country_code", "year"], how="left")

    # Fill 0s for countries/years with no fines recorded
    panel["fine_count"] = panel["fine_count"].fillna(0).astype(int)
    panel["fine_total_eur"] = panel["fine_total_eur"].fillna(0)
    panel["fine_total_eur_ex_ie_cb"] = panel["fine_total_eur_ex_ie_cb"].fillna(0)
    # Log-transformed fine total (common for regression)
    panel["log_fine_total"] = np.log1p(panel["fine_total_eur"])
    panel["log_fine_total_ex_ie_cb"] = np.log1p(panel["fine_total_eur_ex_ie_cb"])

    total_fines = panel["fine_count"].sum()
    total_value = panel["fine_total_eur"].sum()
    ie_cb_dropped = panel["fine_total_eur"].sum() - panel["fine_total_eur_ex_ie_cb"].sum()
    ie_cb_count = int(df_valid["_is_ie_cb"].sum())
    print(f"  Aggregated: {total_fines:,} fines, €{total_value:,.0f} total")
    print(
        f"  R2: excluded {ie_cb_count} IE-cross-border fines = €{ie_cb_dropped:,.0f} "
        f"({ie_cb_dropped/total_value:.1%} of value)"
    )

    return panel


def aggregate_corporate_presence(panel):
    """Aggregate corporate presence to country level (time-invariant for now)."""
    # Prefer Orbis data (richer); fall back to SEC Exhibit 21
    orbis_path = DATA_DIR / "orbis" / "subsidiaries_country_totals.csv"
    sec_path = DATA_DIR / "corporate_presence" / "sec_exhibit21_eu_subsidiaries.csv"

    if orbis_path.exists():
        print("  Using Orbis subsidiary data (primary)")
        totals = pd.read_csv(orbis_path)
        panel = panel.merge(totals, on="country_code", how="left")
        panel["num_bigtech_subsidiaries"] = panel["num_bigtech_subsidiaries"].fillna(0).astype(int)
        panel["num_bigtech_parents"] = panel["num_bigtech_parents"].fillna(0).astype(int)
    elif sec_path.exists():
        print("  Using SEC Exhibit 21 data (fallback)")
        df = pd.read_csv(sec_path)
        sub_count = df.groupby("country_code").size().reset_index(name="num_bigtech_subsidiaries")
        panel = panel.merge(sub_count, on="country_code", how="left")
        panel["num_bigtech_subsidiaries"] = panel["num_bigtech_subsidiaries"].fillna(0).astype(int)
        panel["num_bigtech_parents"] = 0  # not computed from SEC data
    else:
        print("  MISSING: no corporate presence data")
        return panel

    # Create categorical presence variable
    panel["bigtech_presence"] = "none"
    panel.loc[panel["num_bigtech_subsidiaries"] > 0, "bigtech_presence"] = "subsidiary"
    panel.loc[panel["hosts_bigtech_hq"] == 1, "bigtech_presence"] = "hq_state"

    print(f"  Distribution by presence category:")
    print(f"    {panel.groupby('bigtech_presence')['country_code'].nunique().to_dict()}")

    return panel


def aggregate_lobbying(panel):
    """Add EU-level lobbying aggregates as year-varying contextual measure.

    Lobbying data is EU-level (per company), not country-level. We add
    aggregated Big Tech meeting counts per Commission period as a contextual
    variable that shifts by year.
    """
    summary_path = DATA_DIR / "lobbying" / "bigtech_lobbying_summary.csv"
    meetings_path = DATA_DIR / "lobbying" / "bigtech_commissioner_meetings.csv"

    if not summary_path.exists():
        print("  MISSING: Big Tech lobbying summary")
        return panel

    # Aggregate meeting counts — available by Commission period in summary
    summary = pd.read_csv(summary_path)
    total_meetings = summary["meetings_total"].sum()
    total_juncker = summary["meetings_juncker"].fillna(0).sum()
    total_vdl1 = summary["meetings_vdl1"].fillna(0).sum()
    total_vdl2 = summary["meetings_vdl2"].fillna(0).sum()

    # Parse lobbying-cost ranges per PROCESS_LOG entry 17.
    # The Transparency Register snapshot is current-only (no time series), so
    # the sum of midpoints / sum of lower bounds is time-invariant and
    # replicated across every country-year in the panel. X Corp is absent from
    # the registrant file (withdrew post-Musk, per entry 11) and is therefore
    # simply not summed — it is not imputed.
    parsed = summary["lobbying_costs"].apply(_parse_lobbying_range)
    midpoints = parsed.apply(lambda t: t[0]).astype(float)
    lowers = parsed.apply(lambda t: t[1]).astype(float)
    sum_midpoint = float(np.nansum(midpoints))
    sum_lower = float(np.nansum(lowers))
    panel["lobbying_cost_eur_midpoint"] = sum_midpoint
    panel["lobbying_cost_eur_lower"] = sum_lower
    n_registrants = int(midpoints.notna().sum())
    print(
        f"  Lobbying cost aggregates (n={n_registrants} registrants parsed; "
        f"X Corp absent per entry 11): "
        f"midpoint €{sum_midpoint:,.0f} / lower €{sum_lower:,.0f}"
    )

    # Assign meetings-per-year by Commission period (approximate)
    # Juncker: 2014–2019, vdl1: 2019–2024, vdl2: 2024–2029
    def meetings_for_year(year):
        if year <= 2019:
            return total_juncker / 5  # rough per-year average
        elif year <= 2024:
            return total_vdl1 / 5
        else:
            return total_vdl2 / 5  # partial period

    panel["bigtech_eu_meetings_yr"] = panel["year"].apply(meetings_for_year)

    # Time-varying lobbying cost from LobbyFacts historical datacards.
    # Collected by scripts/collect_eu_lobbyfacts_history.py. The LobbyFacts
    # graph_info value equals the lower bound of the TR declared band for
    # the relevant fiscal year; midpoint is approximated via band-width
    # lookup. PROCESS_LOG entry 21 documents this integration.
    history_path = DATA_DIR / "lobbying" / "lobbyfacts_history.csv"
    if history_path.exists():
        hist = pd.read_csv(history_path)
        hist["year"] = hist["year"].astype(int)
        hist = hist.dropna(subset=["cost_eur_lower"])
        hist["cost_eur_midpoint"] = hist["cost_eur_lower"].apply(_midpoint_from_lower)
        yearly_cost = (
            hist.groupby("year")
            .agg(
                lobbying_cost_eur_lower_yr=("cost_eur_lower", "sum"),
                lobbying_cost_eur_midpoint_yr=("cost_eur_midpoint", "sum"),
                lobbying_cost_firms_reporting_yr=("cost_eur_lower", "count"),
            )
            .reset_index()
        )
        panel = panel.merge(yearly_cost, on="year", how="left")
        # Zero-fill pre-registrant years (e.g. 2018 when a firm hadn't yet
        # registered) rather than leaving as NaN — a firm absent from the TR
        # in year Y had zero declared EU lobbying cost for that year.
        for col in ("lobbying_cost_eur_lower_yr", "lobbying_cost_eur_midpoint_yr"):
            panel[col] = panel[col].fillna(0)
        panel["lobbying_cost_firms_reporting_yr"] = (
            panel["lobbying_cost_firms_reporting_yr"].fillna(0).astype(int)
        )
        yr_summary = yearly_cost.set_index("year")[
            ["lobbying_cost_eur_midpoint_yr", "lobbying_cost_firms_reporting_yr"]
        ]
        print(
            "  Time-varying lobbying cost (LobbyFacts):\n"
            + yr_summary.to_string().replace("\n", "\n    ")
        )
    else:
        print(f"  MISSING: {history_path.name} — run collect_eu_lobbyfacts_history.py")

    # Total from actual meetings data (richer)
    if meetings_path.exists():
        meetings = pd.read_csv(meetings_path)
        meetings["year"] = pd.to_datetime(meetings["date"], errors="coerce").dt.year
        yearly = meetings.groupby("year").size().reset_index(name="bigtech_eu_meetings_actual")
        panel = panel.merge(yearly, on="year", how="left")
        panel["bigtech_eu_meetings_actual"] = panel["bigtech_eu_meetings_actual"].fillna(0).astype(int)
        print(f"  Added Big Tech meetings per year: {panel['bigtech_eu_meetings_actual'].unique()[:10]}")

    print(f"  Aggregate lobbying context added ({total_meetings:,} total meetings across all companies)")
    return panel


def validate_panel(panel):
    """Run validation checks on the assembled panel."""
    print("\n" + "=" * 40)
    print("PANEL VALIDATION")
    print("=" * 40)

    # Check dimensions
    expected_rows = len(EU27_CODES) * len(YEARS)
    print(f"  Rows: {len(panel)} (expected {expected_rows})")

    # Check completeness
    print(f"\n  Column completeness:")
    for col in panel.columns:
        if col in ("country_code", "year"):
            continue
        non_null = panel[col].notna().sum()
        pct = non_null / len(panel) * 100
        status = "OK" if pct > 80 else "GAPS" if pct > 50 else "SPARSE"
        print(f"    {col:35s} {non_null:4d}/{len(panel)} ({pct:5.1f}%) [{status}]")

    # Check for duplicate country-years
    dupes = panel.duplicated(subset=["country_code", "year"]).sum()
    if dupes > 0:
        print(f"\n  WARNING: {dupes} duplicate country-year rows!")
    else:
        print(f"\n  No duplicate country-year rows.")

    return panel


if __name__ == "__main__":
    print("=" * 60)
    print("PANEL ASSEMBLY")
    print("=" * 60)

    # 1. Create skeleton
    panel = create_skeleton()

    # 2. Merge controls
    print("\n--- Controls ---")
    panel = merge_if_exists(
        panel,
        DATA_DIR / "eurostat" / "gdp_per_capita_pps.csv",
        ["country_code", "year"],
        "GDP per capita (PPS)",
    )
    panel = merge_if_exists(
        panel,
        DATA_DIR / "eurostat" / "population.csv",
        ["country_code", "year"],
        "Population",
    )
    panel = merge_if_exists(
        panel,
        DATA_DIR / "wgi" / "gov_effectiveness.csv",
        ["country_code", "year"],
        "Government effectiveness",
    )
    panel = load_manual_files(panel)

    # 3. Merge enforcement (DV)
    print("\n--- Enforcement (DV) ---")
    panel = aggregate_enforcement(panel)

    # 4. Merge corporate presence (IV)
    print("\n--- Corporate Presence (IV) ---")
    panel = aggregate_corporate_presence(panel)

    # 5. Merge lobbying context (IV)
    print("\n--- Lobbying Context (IV) ---")
    panel = aggregate_lobbying(panel)

    # 6. Validate
    panel = validate_panel(panel)

    # 6. Save
    out_path = OUT_DIR / "EU27_panel.csv"
    panel.to_csv(out_path, index=False)
    print(f"\nSaved panel to {out_path}")
    print(f"Shape: {panel.shape}")
    print(f"Columns: {list(panel.columns)}")
