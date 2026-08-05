"""
Validate the Orbis Big Tech subsidiary extract.

Runs three validation tests:
1. IntegrityWatch cross-check: every registered lobbyist entity should appear in Orbis.
2. SEC Exhibit 21 cross-check: every SEC-listed EU subsidiary should appear in Orbis.
3. Intermediate holding detection: check whether Orbis returned a multi-level tree
   (inflating subsidiary counts for some companies like Microsoft).

Outputs a validation report and flags any issues.
"""

import re
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "eu"

ORBIS_CLEAN = DATA_DIR / "orbis" / "bigtech_eu_subsidiaries.csv"
ORBIS_RAW = DATA_DIR / "orbis" / "Export 16_04_2026 22_01.csv"
INTEGRITYWATCH = DATA_DIR / "lobbying" / "bigtech_lobbying_summary.csv"
SEC = DATA_DIR / "corporate_presence" / "sec_exhibit21_eu_subsidiaries.csv"


def normalize_name(s):
    """Normalize a company name for fuzzy matching."""
    if pd.isna(s):
        return ""
    s = str(s).upper()
    # Drop legal suffixes and punctuation
    s = re.sub(r"[.,]", " ", s)
    for suffix in [
        "LIMITED", "LTD", "UNLIMITED COMPANY", "B V", "BV", "SARL", "SAS",
        "GMBH", "INC", "CORP", "S A", "SA", "PLC", "AG", "LLC", "SRL",
        "DAC", "PRIVATE", "HOLDING", "HOLDINGS", "GROUP",
    ]:
        s = re.sub(rf"\b{suffix}\b", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def test_integritywatch_crosscheck():
    """Test 1: Every IntegrityWatch-registered lobbyist entity should appear in Orbis."""
    print("=" * 60)
    print("TEST 1: IntegrityWatch ↔ Orbis cross-check")
    print("=" * 60)
    print("Premise: every company registered as a lobbyist under its own EU legal")
    print("entity (per IntegrityWatch) should have a matching subsidiary in Orbis.")
    print("A miss means Orbis coverage has a gap.\n")

    iw = pd.read_csv(INTEGRITYWATCH)
    orbis = pd.read_csv(ORBIS_CLEAN)

    # Normalize both sides
    iw["name_norm"] = iw["registrant_name"].apply(normalize_name)
    orbis["sub_name_norm"] = orbis["subsidiary_name"].apply(normalize_name)

    # Also normalize any Orbis "Company name" (intermediate parents in raw file)
    raw = pd.read_csv(ORBIS_RAW)
    all_orbis_names = set(orbis["sub_name_norm"])
    all_orbis_names.update(raw["Company name Latin alphabet"].dropna().apply(normalize_name).tolist())

    results = []
    for _, row in iw.iterrows():
        lobbyist = row["registrant_name"]
        lob_norm = row["name_norm"]
        if not lob_norm:
            continue

        # Direct match
        direct = lob_norm in all_orbis_names
        # Substring match (e.g., "Google Ireland" in "Google Ireland Limited and its affiliates")
        substring = any(lob_norm in name or name in lob_norm for name in all_orbis_names if name)

        status = "MATCH" if (direct or substring) else "MISSING"
        results.append({
            "company_group": row["company_group"],
            "iw_registrant": lobbyist,
            "orbis_status": status,
        })
        symbol = "✓" if status == "MATCH" else "✗"
        print(f"  [{symbol}] {row['company_group']:20s} | {lobbyist}")

    df = pd.DataFrame(results)
    n_match = (df["orbis_status"] == "MATCH").sum()
    n_miss = (df["orbis_status"] == "MISSING").sum()
    print(f"\n  Result: {n_match}/{len(df)} matched, {n_miss} missing")

    if n_miss > 0:
        print(f"\n  MISSING entities (Orbis has no match for these registered lobbyists):")
        for _, r in df[df["orbis_status"] == "MISSING"].iterrows():
            print(f"    - {r['iw_registrant']} ({r['company_group']})")

    return df


def test_sec_crosscheck():
    """Test 2: Every SEC Exhibit 21 EU subsidiary should appear in Orbis."""
    print("\n" + "=" * 60)
    print("TEST 2: SEC Exhibit 21 ↔ Orbis cross-check")
    print("=" * 60)
    print("Premise: every EU subsidiary named in a SEC 10-K Exhibit 21 filing")
    print("should appear in the Orbis extract. A miss means Orbis missed a")
    print("known significant subsidiary.\n")

    sec = pd.read_csv(SEC)
    orbis = pd.read_csv(ORBIS_CLEAN)

    sec["name_norm"] = sec["subsidiary_name"].apply(normalize_name)
    orbis["sub_name_norm"] = orbis["subsidiary_name"].apply(normalize_name)

    # Also match against raw "Company name" field (intermediate parents)
    raw = pd.read_csv(ORBIS_RAW)
    all_orbis_names = set(orbis["sub_name_norm"])
    all_orbis_names.update(raw["Company name Latin alphabet"].dropna().apply(normalize_name).tolist())

    results = []
    for _, row in sec.iterrows():
        sec_name = row["subsidiary_name"]
        sec_norm = row["name_norm"]
        country = row["country_code"]

        direct = sec_norm in all_orbis_names
        substring = any(sec_norm in name or name in sec_norm for name in all_orbis_names if name and len(sec_norm) > 5)

        status = "MATCH" if (direct or substring) else "MISSING"
        results.append({
            "company_group": row["company_group"],
            "sec_subsidiary": sec_name,
            "country_code": country,
            "orbis_status": status,
        })
        symbol = "✓" if status == "MATCH" else "✗"
        print(f"  [{symbol}] {row['company_group']:18s} | {country} | {sec_name}")

    df = pd.DataFrame(results)
    n_match = (df["orbis_status"] == "MATCH").sum()
    n_miss = (df["orbis_status"] == "MISSING").sum()
    print(f"\n  Result: {n_match}/{len(df)} matched, {n_miss} missing")

    if n_miss > 0:
        print(f"\n  MISSING SEC-disclosed subsidiaries:")
        for _, r in df[df["orbis_status"] == "MISSING"].iterrows():
            print(f"    - {r['sec_subsidiary']} ({r['country_code']})")

    return df


def test_intermediate_holdings():
    """Test 3: Detect multi-level ownership tree inflation."""
    print("\n" + "=" * 60)
    print("TEST 3: Intermediate holding detection")
    print("=" * 60)
    print("Premise: the raw Orbis export may return a multi-level tree — the")
    print("13 parents, plus their intermediate holding companies treated as")
    print("sub-parents. This inflates the subsidiary count for companies like")
    print("Microsoft. Detect by finding entities that appear both as a")
    print("'Company name' (parent of a block) AND as a 'SUB - Name' (subsidiary).\n")

    raw = pd.read_csv(ORBIS_RAW)

    # Normalize both sides
    raw["parent_name_norm"] = raw["Company name Latin alphabet"].apply(normalize_name)
    raw["sub_name_norm"] = raw["SUB - Name"].apply(normalize_name)

    parent_names = set(raw["parent_name_norm"].dropna())
    parent_names.discard("")
    sub_names = set(raw["sub_name_norm"].dropna())
    sub_names.discard("")

    # Intersection = entities that are both parents of one block and subs of another
    intermediates = parent_names & sub_names

    # Exclude the 13 "true" top-level parents
    top_level = {normalize_name(n) for n in [
        "ALPHABET INC.", "AMAZON.COM, INC.", "APPLE INC.", "BYTEDANCE LTD",
        "META PLATFORMS, INC.", "MICROSOFT CORPORATION", "BOOKING HOLDINGS INC.",
        "X CORP.", "X HOLDINGS, CORP.", "TWITTER, INC.", "SNAP INC.",
        "PINTEREST, INC.", "ALIBABA GROUP HOLDING LIMITED", "PDD HOLDINGS INC.",
        "ROADGET BUSINESS PTE. LTD.",
    ]}
    true_intermediates = intermediates - top_level

    print(f"  Entities appearing as both 'parent of block' and 'subsidiary': {len(intermediates)}")
    print(f"  Of those, non-top-level (true intermediate holdings): {len(true_intermediates)}\n")

    if true_intermediates:
        print(f"  Intermediate holdings detected (these are listed twice in the export —")
        print(f"  once as a parent of their own sub-block, once as a subsidiary of the GUO):\n")
        for name in sorted(true_intermediates):
            # Find the original casing by looking up an example
            example = raw[raw["parent_name_norm"] == name]["Company name Latin alphabet"].iloc[0]
            # How many subs does this intermediate have in its block?
            sub_block_size = (raw["parent_name_norm"] == name).sum()
            print(f"    - {example:60s} (block size: {sub_block_size})")

    # Now quantify: for each GUO, how many subs are "first level" vs "second level"?
    print("\n  Inflation analysis per company:")
    orbis = pd.read_csv(ORBIS_CLEAN)

    orbis["sub_name_norm"] = orbis["subsidiary_name"].apply(normalize_name)
    per_company = orbis.groupby("company_group").agg(
        total_subs=("subsidiary_bvd_id", "count"),
        intermediate_subs=("sub_name_norm", lambda x: x.isin(true_intermediates).sum()),
    ).reset_index()
    per_company["first_level_est"] = per_company["total_subs"] - per_company["intermediate_subs"]
    per_company = per_company.sort_values("total_subs", ascending=False)
    print(per_company.to_string(index=False))

    return true_intermediates, per_company


if __name__ == "__main__":
    iw_results = test_integritywatch_crosscheck()
    sec_results = test_sec_crosscheck()
    intermediates, per_company = test_intermediate_holdings()

    # Save validation outputs
    out_dir = DATA_DIR / "orbis" / "validation"
    out_dir.mkdir(parents=True, exist_ok=True)
    iw_results.to_csv(out_dir / "integritywatch_crosscheck.csv", index=False)
    sec_results.to_csv(out_dir / "sec_crosscheck.csv", index=False)
    per_company.to_csv(out_dir / "intermediate_holding_analysis.csv", index=False)

    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"  IntegrityWatch match rate: {(iw_results['orbis_status'] == 'MATCH').mean()*100:.1f}%")
    print(f"  SEC Exhibit 21 match rate: {(sec_results['orbis_status'] == 'MATCH').mean()*100:.1f}%")
    print(f"  Intermediate holdings detected: {len(intermediates)}")
    print(f"\n  Validation outputs saved to {out_dir}")
