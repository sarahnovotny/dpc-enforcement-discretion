"""Normalise the Orbis Big Tech IE batch export (single 'Results' sheet) into one
tidy long CSV.

Input:  data/ie/orbis/2026-07-02_bigtech_batch46/bigtech_ie_batch46_2026-07-02.xlsx
Output: data/ie/orbis/2026-07-02_bigtech_batch46/bigtech_orbis_tidy.csv

The 46-entity 2026-07-02 pull (PROCESS_LOG entry 43) supersedes the 27-entity
2026-06-19 backbone: it recovers Google Ireland's operating entity (Alphabet was
0/8 IV1) plus 18 further IE operating/finance entities. Parent attribution is the
April EU subsidiaries pull (data/eu/orbis/bigtech_eu_subsidiaries.csv) merged with
SUPPLEMENTARY_PARENT_MAP (the 19 recovery entities not in the April CSV); every
IE-domiciled BvD ID must resolve — the script raises immediately if any are missing.

The export carries dual EUR+USD turnover columns per year; find_turnover_col()
prefers EUR. Calamine engine reads the xlsx (openpyxl chokes on Orbis styling).
"""

from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
# 2026-07-02 recovery pull (46 entities: 27-entity June backbone + 19 recovered
# operating/finance entities, incl. Google Ireland IE368047). Supersedes the
# 2026-06-19 27-entity backbone. See data/ie/orbis/2026-07-02_bigtech_batch46/README.md.
ORBIS_DIR = BASE / "data" / "ie" / "orbis" / "2026-07-02_bigtech_batch46"
BATCH_FILE = ORBIS_DIR / "bigtech_ie_batch46_2026-07-02.xlsx"
EU_SUBS_CSV = BASE / "data" / "eu" / "orbis" / "bigtech_eu_subsidiaries.csv"
OUT_CSV = ORBIS_DIR / "bigtech_orbis_tidy.csv"

YEARS = list(range(2018, 2026))

# Supplementary bvd_id -> firm_id for the 19 entities recovered in the
# 2026-07-02 pull that are NOT in the April subsidiaries CSV (hand-verified by
# company name; see data/ie/orbis/2026-07-02_bigtech_batch46/README.md). Merged into
# build_parent_map() on top of the April-derived map (fail-loud preserved).
SUPPLEMENTARY_PARENT_MAP: dict[str, str] = {
    # Alphabet — Google Ireland operating establishment + affiliated IE entities
    "IE368047": "alphabet",   # Google Ireland Limited (operating; €86.6bn 2024)
    "IE660412": "alphabet",   # Google Cloud EMEA Limited
    "IE512080": "alphabet",   # Google Commerce Limited
    "IE598776": "alphabet",   # Google Payment Ireland Limited
    "IE459359": "alphabet",   # Google Voice Limited
    "IE479109": "alphabet",   # Google Europe International Technology UC
    # Microsoft
    "IE686775": "microsoft",  # Microsoft Ireland Investments UC
    "IE499865": "microsoft",  # Microsoft Payments UC
    # Meta
    "IE550858": "meta",       # Meta Platforms Technologies Ireland Limited
    "IE607470": "meta",       # WhatsApp Ireland Limited
    "IE624986": "meta",       # Facebook International Services Limited
    "IE628410": "meta",       # Facebook International Treasury Operations Limited
    # Amazon
    "IE413291": "amazon",     # Amazon Ireland Support Services Limited
    "IE566018": "amazon",     # Amazon Development Centre Ireland Limited
    "IE720809": "amazon",     # Amazon Kuiper Ireland Limited
    "IE719090": "amazon",     # Amazon MCS Ireland Limited
    # Booking
    "IE674204": "booking",    # Booking Holdings Financial Services International Ltd
    "IE417690": "booking",    # Priceline Booking (Ireland) Limited
    # Pinterest
    "IE675607": "pinterest",  # Pinterest Europe Holding UC
}


# Maps Orbis company_group label -> canonical firm_id used throughout the panel
COMPANY_GROUP_TO_FIRM: dict[str, str] = {
    "Alphabet": "alphabet",
    "Apple": "apple",
    "Amazon": "amazon",
    "Booking Holdings": "booking",
    "ByteDance": "bytedance",
    "Meta": "meta",
    "Microsoft": "microsoft",
    "PDD Holdings": "pdd",
    "Pinterest": "pinterest",
    "Shein": "roadget",
    "Snap": "snap",
    "X Corp": "xcorp",
    "Alibaba": "alibaba",
}


# ---------------------------------------------------------------------------
# Column resolvers
# ---------------------------------------------------------------------------

def find_turnover_col(df: pd.DataFrame, year: int) -> str | None:
    """Return the turnover column for *year*, or None if absent.

    The 2026-07-02 export carries dual EUR+USD turnover columns per year, so
    prefer the EUR column; fall back to the first turnover match otherwise.
    """
    matches = [
        c for c in df.columns
        if str(c).strip().lower().startswith("operating revenue")
        and str(c).strip().lower().endswith(str(year))
    ]
    if not matches:
        return None
    for c in matches:
        if " eur " in f" {str(c).lower()} ":
            return c
    return matches[0]


def find_employees_col(df: pd.DataFrame, year: int) -> str | None:
    """Return the employees column for *year*, or None if absent."""
    for c in df.columns:
        cl = str(c).strip().lower()
        if cl.startswith("number of employees") and cl.endswith(str(year)):
            return c
    return None


# ---------------------------------------------------------------------------
# Numeric parser
# ---------------------------------------------------------------------------

def _num(v) -> float | None:
    """Parse Orbis numeric strings; return NaN for n.a. / dash / blank."""
    if v is None:
        return float("nan")
    s = str(v).strip().replace(",", "")
    if s in ("", "n.a.", "nan", "NaN", "-"):
        return float("nan")
    try:
        return float(s)
    except ValueError:
        return float("nan")


# ---------------------------------------------------------------------------
# Column-name finder helpers (private)
# ---------------------------------------------------------------------------

def _find_col(df: pd.DataFrame, *prefixes: str) -> str | None:
    for c in df.columns:
        cl = str(c).strip().lower()
        if any(cl.startswith(p.lower()) for p in prefixes):
            return c
    return None


# ---------------------------------------------------------------------------
# Core transform
# ---------------------------------------------------------------------------

def melt_orbis_export(
    df: pd.DataFrame,
    parent_map: dict,
    years: list[int] | range = YEARS,
) -> pd.DataFrame:
    """Melt a wide Orbis DataFrame into tidy long format.

    Parameters
    ----------
    df:
        Wide DataFrame read from the Orbis 'Results' sheet (all columns str).
    parent_map:
        Mapping of BvD ID -> firm_id string (built by build_parent_map()).
    years:
        Iterable of integer years to extract.

    Returns
    -------
    DataFrame with columns:
        parent, bvd_id, entity_name, nace_code, country_code,
        consolidation_code, year, turnover_th_eur, employees
    """
    bvd_col = _find_col(df, "BvD ID")
    name_col = _find_col(df, "Company name")
    nace_col = _find_col(df, "NACE Rev. 2,", "NACE Rev. 2 core", "NACE core", "NACE")
    ctry_col = _find_col(df, "Country ISO", "Country")
    cons_col = _find_col(df, "Consolidation code")

    # Precompute {year: (turnover_col, employees_col)} once, before row loop
    year_cols = {y: (find_turnover_col(df, y), find_employees_col(df, y)) for y in years}

    recs = []
    for _, row in df.iterrows():
        bvd_id = str(row[bvd_col]).strip() if bvd_col else None
        parent = parent_map.get(bvd_id) if bvd_id else None
        nace_raw = str(row[nace_col]).strip() if nace_col else None
        nace_code = nace_raw[:4] if nace_raw and nace_raw not in ("nan", "") else None

        for y in years:
            tc, ec = year_cols[y]
            recs.append({
                "parent": parent,
                "bvd_id": bvd_id,
                "entity_name": row[name_col] if name_col else None,
                "nace_code": nace_code,
                "country_code": (str(row[ctry_col]).strip() if ctry_col else None),
                "consolidation_code": (
                    str(row[cons_col]).strip() if cons_col else None
                ),
                "year": y,
                "turnover_th_eur": _num(row[tc]) if tc else float("nan"),
                "employees": _num(row[ec]) if ec else float("nan"),
            })
    return pd.DataFrame(recs, columns=[
        "parent", "bvd_id", "entity_name", "nace_code", "country_code",
        "consolidation_code", "year", "turnover_th_eur", "employees",
    ])


# ---------------------------------------------------------------------------
# Parent map builder
# ---------------------------------------------------------------------------

def build_parent_map() -> dict[str, str]:
    """Build bvd_id -> firm_id from the April EU subsidiaries pull.

    Reads data/eu/orbis/bigtech_eu_subsidiaries.csv, filters to IE entities,
    and maps company_group -> firm_id via COMPANY_GROUP_TO_FIRM.
    """
    subs = pd.read_csv(EU_SUBS_CSV, dtype=str)
    ie_subs = (
        subs[subs["country_code"] == "IE"][["subsidiary_bvd_id", "company_group"]]
        .drop_duplicates("subsidiary_bvd_id")
    )
    parent_map: dict[str, str] = {}
    for _, row in ie_subs.iterrows():
        firm_id = COMPANY_GROUP_TO_FIRM.get(row["company_group"])
        if firm_id:
            parent_map[str(row["subsidiary_bvd_id"]).strip()] = firm_id
    # Merge the 2026-07-02 recovery entities (not present in the April CSV).
    parent_map.update(SUPPLEMENTARY_PARENT_MAP)
    return parent_map


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    parent_map = build_parent_map()

    df = pd.read_excel(
        BATCH_FILE,
        sheet_name="Results",
        engine="calamine",
        dtype=str,
    )

    # Sanity-check: every BvD ID in the batch must resolve
    bvd_col = _find_col(df, "BvD ID")
    if bvd_col is None:
        raise RuntimeError("BvD ID column not found in Results sheet")
    batch_bvds = set(df[bvd_col].dropna().str.strip().tolist())
    missing = batch_bvds - set(parent_map)
    if missing:
        raise RuntimeError(
            f"BvD IDs not in parent_map (data drift?): {sorted(missing)}"
        )

    long = melt_orbis_export(df, parent_map)

    # Keep IE entities only
    long = long[long["country_code"].str.upper().eq("IE")].reset_index(drop=True)

    ORBIS_DIR.mkdir(parents=True, exist_ok=True)
    long.to_csv(OUT_CSV, index=False)

    n_rows = len(long)
    n_entities = long["bvd_id"].nunique()
    n_parents = long["parent"].nunique()
    print(
        f"Wrote {OUT_CSV}\n"
        f"  {n_rows} rows | {n_entities} entities | {n_parents} parents"
    )

    # Spot-check
    for bvd, year, label in [
        ("IE462932", 2024, "Meta IE462932 2024 turnover"),
        ("IE076941", 2024, "Apple IE076941 2024 turnover"),
    ]:
        mask = (long["bvd_id"] == bvd) & (long["year"] == year)
        if mask.any():
            val = long.loc[mask, "turnover_th_eur"].iloc[0]
            print(f"  Spot-check {label}: {val:,.0f} th EUR")
        else:
            print(f"  Spot-check {label}: NOT FOUND")


if __name__ == "__main__":
    main()
