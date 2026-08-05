"""
Scrape GDPR Enforcement Tracker (enforcementtracker.com).

Three strategies, tried in order:
1. Read the dataset the homepage inlines in a <script> block (current; plain HTTP)
2. Intercept a JSON/XHR endpoint (all known ones dead as of 2026-08-03)
3. Playwright DOM scrape — LAST RESORT, captures one page only

Requires for strategy 3 only: pip install playwright && python -m playwright install chromium

Outputs CSV to data/eu/enforcement/

2026-08-03: the site stopped serving its table over XHR and now inlines the whole
dataset as a JSON array in a <script> block on the homepage. fetch_embedded_dataset()
reads that and is the primary strategy; the old endpoint list and the Playwright DOM
scrape are retained as fallbacks. The DOM scrape captures ONE PAGE ONLY, which is why
guard_against_shrink() exists.
"""

import argparse
import json
import os
import re
import time

import requests
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_ROOT = Path(os.environ.get("ASDS_DATA_DIR", BASE_DIR / "data" / "eu"))
DATA_DIR = DATA_ROOT / "enforcement"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# EU-27 country name (as appearing in ET's flag alt attribute, uppercase) → ISO2 code.
EU27_NAME_TO_ISO2 = {
    "AUSTRIA": "AT", "BELGIUM": "BE", "BULGARIA": "BG", "CROATIA": "HR",
    "CYPRUS": "CY", "CZECHIA": "CZ", "CZECH REPUBLIC": "CZ", "DENMARK": "DK",
    "ESTONIA": "EE", "FINLAND": "FI", "FRANCE": "FR", "GERMANY": "DE",
    "GREECE": "GR", "HUNGARY": "HU", "IRELAND": "IE", "ITALY": "IT",
    "LATVIA": "LV", "LITHUANIA": "LT", "LUXEMBOURG": "LU", "MALTA": "MT",
    "NETHERLANDS": "NL", "THE NETHERLANDS": "NL", "POLAND": "PL", "PORTUGAL": "PT", "ROMANIA": "RO",
    "SLOVAKIA": "SK", "SLOVENIA": "SI", "SPAIN": "ES", "SWEDEN": "SE",
}

# Positional mapping for the site's 2025/2026 JSON schema (13 integer-indexed columns).
# Column 0 is a blank row-index; the rest map to named fields. If the site revises
# the column order, inspect enforcement_tracker_raw.csv and update.
POSITIONAL_SCHEMA_13 = {
    1: "etid", 2: "country_cell", 3: "authority", 4: "date", 5: "fine_eur",
    6: "controller", 7: "sector", 8: "articles", 9: "violation_type",
    10: "summary", 11: "source_link_cell", 12: "tracker_link_cell",
}


SHRINK_GUARD_MIN_RATIO = 0.5
"""Refuse to overwrite an existing snapshot with a set this much smaller.

Added 2026-08-03 after the end-to-end reproduction test. See the module docstring
note on the dead endpoint: the Playwright fallback returns only the tracker's first
page (50 rows against a committed 3,082) and the script previously wrote that over
the committed snapshot and exited 0. Every Section 3 number in the thesis derives
from that file. Recovery was `git checkout -- data/eu/enforcement/`, if you noticed.
"""


class SnapshotShrinkError(RuntimeError):
    """Raised when a fetch would replace a snapshot with a drastically smaller one."""


def guard_against_shrink(new_df, target_path, min_ratio=SHRINK_GUARD_MIN_RATIO):
    """Fail loudly rather than overwrite `target_path` with a much smaller set.

    Returns silently when the target does not exist (first collection), is
    unreadable, or the new set is at least `min_ratio` of the existing one.
    """
    if not target_path.exists():
        return
    try:
        existing = len(pd.read_csv(target_path))
    except Exception as exc:                      # unreadable -> nothing to protect
        print(f"  shrink guard: could not read {target_path.name} ({exc}); skipping check")
        return
    if existing == 0:
        return
    ratio = len(new_df) / existing
    if ratio < min_ratio:
        raise SnapshotShrinkError(
            f"REFUSING TO WRITE {target_path.name}: fetched {len(new_df):,} rows against "
            f"{existing:,} already on disk ({ratio:.1%} of the snapshot).\n"
            f"  This is the signature of a partial collection, not a shrinking register.\n"
            f"  Most likely fetch_embedded_dataset() returned None and the run fell all\n"
            f"  the way through to the Playwright DOM scrape, which captures one page.\n"
            f"  Check whether the homepage still inlines its dataset as a JSON array in\n"
            f"  a <script> block, and whether EMBEDDED_KEY_MAP still matches its keys.\n"
            f"  Nothing was written. The committed snapshot is intact."
        )


HOMEPAGE = "https://www.enforcementtracker.com/"
BROWSER_UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/126 Safari/537.36"
)

# The site's embedded-dataset keys -> canonical column names.
# Discovered 2026-08-03: the tracker no longer fetches its table over XHR. It renders
# server-side and inlines the whole dataset as a JSON array in a <script> block, which
# is why every XHR-interception strategy below finds nothing. Keys are single letters
# and case-sensitive: 'c' is the uppercase country, 'C' the title-case one.
EMBEDDED_KEY_MAP = {
    "e": "etid_num",        # integer id; canonical etid is "ETid-<n>"
    "c": "country",         # uppercase, matches EU27_NAME_TO_ISO2
    "a": "authority",
    "d": "date",
    "f": "fine_eur",
    "p": "controller",
    "s": "sector",
    "r": "articles",
    "t": "violation_type",
    "u": "source_link",     # real URL (the old scrape captured the anchor text, "link")
}
EMBEDDED_IGNORED_KEYS = {"C", "F", "y"}   # title-case country, flag path, year (re-derived)


def fetch_embedded_dataset(session=None):
    """Primary strategy: pull the dataset the homepage inlines in a <script> block.

    Returns a list of canonical-column dicts, or None if the blob is absent or the
    key schema has changed. Fails loudly on an unrecognised schema rather than
    silently returning a partial set -- a partial set is what the Playwright
    fallback produces, and that is the failure this whole path exists to avoid.
    """
    print("Attempting embedded-dataset fetch...")
    get = (session or requests).get
    try:
        resp = get(HOMEPAGE, headers={"User-Agent": BROWSER_UA}, timeout=60)
        resp.raise_for_status()
    except Exception as exc:
        print(f"  homepage fetch failed: {exc}")
        return None

    # The server does not declare a charset, so requests falls back to latin-1 and
    # every accented name arrives mojibaked ("Espana" -> "EspaA+-a"). Decode as UTF-8
    # explicitly. Caught 2026-08-03 by diffing a fresh pull against the snapshot.
    resp.encoding = "utf-8"

    blocks = re.findall(r"<script(?![^>]*src)[^>]*>(.*?)</script>", resp.text, re.S)
    if not blocks:
        print("  no inline <script> blocks found")
        return None

    blob = max(blocks, key=len).strip()
    if not blob.startswith("["):
        print("  largest inline script is not a JSON array; site layout may have changed")
        return None
    try:
        records = json.loads(blob)
    except json.JSONDecodeError as exc:
        print(f"  inline blob did not parse as JSON: {exc}")
        return None
    if not isinstance(records, list) or not records:
        print("  inline blob parsed but is not a non-empty list")
        return None

    seen = set().union(*(r.keys() for r in records))
    unknown = seen - set(EMBEDDED_KEY_MAP) - EMBEDDED_IGNORED_KEYS
    missing = set(EMBEDDED_KEY_MAP) - seen
    if missing:
        raise RuntimeError(
            f"Embedded dataset is missing expected keys {sorted(missing)}. "
            f"The site's schema changed; inspect the inline <script> array and update "
            f"EMBEDDED_KEY_MAP. Refusing to emit a partial parse."
        )
    if unknown:
        print(f"  note: ignoring unrecognised keys {sorted(unknown)}")

    out = []
    for r in records:
        row = {canon: r.get(k) for k, canon in EMBEDDED_KEY_MAP.items()}
        n = row.pop("etid_num")
        row["etid"] = f"ETid-{n}"
        row["tracker_link"] = f"https://www.enforcementtracker.com/ETid-{n}"
        row["country"] = (row["country"] or "").upper() or None
        row["summary"] = None            # not inlined; see backfill_summaries()
        out.append(row)

    print(f"  Got {len(out):,} records from the inlined dataset")
    return out


def backfill_summaries(rows, existing_path, fetch_new=True, session=None,
                       pause_s=0.4, limit=None):
    """Restore the `summary` column, which the inlined dataset does not carry.

    Summaries for ETids already in `existing_path` are carried across from it, so a
    refresh never loses narrative text the repo already holds. Genuinely new cases
    are fetched one page each (schema.org JSON-LD `description`), rate-limited.
    """
    by_id = {}
    if existing_path.exists():
        try:
            prev = pd.read_csv(existing_path)
            if {"etid", "summary"} <= set(prev.columns):
                by_id = dict(zip(prev["etid"].astype(str), prev["summary"]))
        except Exception as exc:
            print(f"  summary carry-forward skipped ({exc})")

    carried = 0
    for row in rows:
        val = by_id.get(row["etid"])
        if isinstance(val, str) and val.strip():
            row["summary"] = val
            carried += 1
    print(f"  summaries carried forward from the existing snapshot: {carried:,}")

    new_rows = [r for r in rows if not r["summary"]]
    if not new_rows:
        return rows
    if not fetch_new:
        print(f"  {len(new_rows):,} case(s) without a summary; --no-summaries set, leaving blank")
        return rows

    targets = new_rows[:limit] if limit else new_rows
    print(f"  fetching {len(targets):,} new case summaries (~{pause_s}s apart)...")
    get = (session or requests).get
    ok = 0
    for i, row in enumerate(targets, 1):
        try:
            r = get(row["tracker_link"], headers={"User-Agent": BROWSER_UA}, timeout=30)
            r.encoding = "utf-8"          # same undeclared-charset issue as the homepage
            if r.status_code == 200:
                # first description is MonetaryAmount boilerplate; take the longest
                cands = [json.loads(f'"{c}"') for c in
                         re.findall(r'"description"\s*:\s*"((?:[^"\\]|\\.)*)"', r.text)]
                if cands:
                    row["summary"] = max(cands, key=len)
                    ok += 1
        except Exception as exc:
            print(f"    {row['etid']}: {exc}")
        if i % 25 == 0:
            print(f"    {i}/{len(targets)}")
        time.sleep(pause_s)
    print(f"  fetched {ok:,} of {len(targets):,}")
    return rows


def try_direct_json():
    """
    Attempt to fetch enforcement data from known API/JSON endpoints.
    The site often loads table data via XHR — inspect network tab to find current endpoint.
    """
    print("Attempting direct JSON fetch...")

    # Known/likely endpoints (these may change — inspect network traffic if they fail)
    #
    # DEAD as of 2026-08-03: the obfuscated slug documented in REPRODUCE.md and
    # DATA_SOURCES.md, https://www.enforcementtracker.com/data4sfk3j4hwe324kjhfdwe.json,
    # returns 404 on both the apex and www hosts. It was never in this list. Every
    # endpoint below also fails, so this function currently always returns None and
    # the Playwright fallback takes over — see SHRINK_GUARD_MIN_RATIO for why that
    # is dangerous rather than merely useless.
    endpoints = [
        "https://www.enforcementtracker.com/data.json",
        "https://www.enforcementtracker.com/api/fines",
        "https://www.enforcementtracker.com/statistics/data",
    ]

    headers = {
        "User-Agent": "Mozilla/5.0 (academic research)",
        "Accept": "application/json",
    }

    for url in endpoints:
        try:
            resp = requests.get(url, headers=headers, timeout=30)
            if resp.status_code == 200 and resp.headers.get("content-type", "").startswith("application/json"):
                data = resp.json()
                print(f"  Got JSON from {url}")
                return data
        except Exception as e:
            print(f"  {url}: {e}")

    print("  No direct JSON endpoint found.")
    return None


def scrape_with_playwright():
    """
    Use Playwright to load the page and extract table data.
    Intercepts network requests to capture the data payload.
    """
    print("Launching Playwright scraper...")

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("  Playwright not installed. Run:")
        print("    pip install playwright")
        print("    python -m playwright install chromium")
        return None

    captured_data = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        # Intercept XHR responses to capture data
        def handle_response(response):
            if response.status == 200:
                content_type = response.headers.get("content-type", "")
                if "json" in content_type:
                    try:
                        body = response.json()
                        if isinstance(body, list) and len(body) > 10:
                            captured_data.append(body)
                            print(f"  Captured JSON response: {len(body)} items from {response.url}")
                        elif isinstance(body, dict) and any(k in body for k in ["data", "results", "fines"]):
                            captured_data.append(body)
                            print(f"  Captured JSON response from {response.url}")
                    except Exception:
                        pass

        page.on("response", handle_response)

        print("  Loading enforcementtracker.com...")
        page.goto("https://www.enforcementtracker.com/", wait_until="networkidle", timeout=60000)

        # Wait for table to render
        page.wait_for_timeout(5000)

        # If no XHR captured, try extracting from the DOM
        if not captured_data:
            print("  No XHR captured. Extracting from DOM...")
            rows = page.query_selector_all("table tbody tr")
            if rows:
                table_data = []
                for row in rows:
                    cells = row.query_selector_all("td")
                    if len(cells) >= 5:
                        table_data.append({
                            "country": cells[0].inner_text().strip() if len(cells) > 0 else "",
                            "authority": cells[1].inner_text().strip() if len(cells) > 1 else "",
                            "date": cells[2].inner_text().strip() if len(cells) > 2 else "",
                            "fine_eur": cells[3].inner_text().strip() if len(cells) > 3 else "",
                            "controller": cells[4].inner_text().strip() if len(cells) > 4 else "",
                            "sector": cells[5].inner_text().strip() if len(cells) > 5 else "",
                            "articles_violated": cells[6].inner_text().strip() if len(cells) > 6 else "",
                            "type": cells[7].inner_text().strip() if len(cells) > 7 else "",
                        })
                captured_data.append(table_data)
                print(f"  Extracted {len(table_data)} rows from DOM")

        browser.close()

    return captured_data[0] if captured_data else None


def parse_enforcement_data(raw_data):
    """Parse raw enforcement data into a clean DataFrame."""
    if isinstance(raw_data, list) and len(raw_data) > 0:
        df = pd.DataFrame(raw_data)
    elif isinstance(raw_data, dict):
        # Try common wrapper keys
        for key in ["data", "results", "fines", "items"]:
            if key in raw_data:
                df = pd.DataFrame(raw_data[key])
                break
        else:
            df = pd.DataFrame([raw_data])
    else:
        return None

    # Save raw columns for inspection
    print(f"  Columns found: {list(df.columns)}")
    print(f"  Shape: {df.shape}")

    return df


def clean_fine_amount(val):
    """Parse fine amount string to float."""
    if pd.isna(val):
        return None
    val_str = str(val)
    # Remove currency symbols, commas, spaces
    cleaned = re.sub(r"[€$£,\s]", "", val_str)
    try:
        return float(cleaned)
    except ValueError:
        return None


FLAG_ALT_RE = re.compile(r"alt='([^']+)'")
ANCHOR_TEXT_RE = re.compile(r">([^<]+)</a>")
YEAR_RE = re.compile(r"(\d{4})")


def extract_country(cell):
    """Pull the country name out of the flag-image HTML cell."""
    if pd.isna(cell):
        return None
    m = FLAG_ALT_RE.search(str(cell))
    return m.group(1).upper() if m else None


def extract_link_text(cell):
    """Pull the inner text out of an HTML anchor cell ('link', a short URL, etc.)."""
    if pd.isna(cell):
        return None
    m = ANCHOR_TEXT_RE.search(str(cell))
    return m.group(1) if m else str(cell)


def extract_year(date_val):
    """First four-digit number in the date field (handles '2018-12-09' and '2018')."""
    if pd.isna(date_val):
        return None
    m = YEAR_RE.search(str(date_val))
    return int(m.group(1)) if m else None


def normalize_columns(df):
    """If the scraped JSON returns positional integer columns, remap to the canonical
    named schema used downstream. Raises if the shape is unfamiliar."""
    if all(isinstance(c, int) for c in df.columns):
        if len(df.columns) != 13:
            raise RuntimeError(
                f"Unexpected positional column count: got {len(df.columns)}, "
                f"expected 13. Inspect enforcement_tracker_raw.csv and update "
                f"POSITIONAL_SCHEMA_13."
            )
        df = df.rename(columns=POSITIONAL_SCHEMA_13)
        # Drop column 0 (blank row-index placeholder).
        if 0 in df.columns:
            df = df.drop(columns=[0])
    return df


def derive_clean_fields(df):
    """Extract country name, link text, year, country_code, numeric fine."""
    if "country_cell" in df.columns:
        df["country"] = df["country_cell"].apply(extract_country)
    if "source_link_cell" in df.columns:
        df["source_link"] = df["source_link_cell"].apply(extract_link_text)
    if "tracker_link_cell" in df.columns:
        df["tracker_link"] = df["tracker_link_cell"].apply(extract_link_text)
    df["fine_eur_numeric"] = df["fine_eur"].apply(clean_fine_amount)
    df["year"] = df["date"].apply(extract_year)
    df["country_code"] = df["country"].map(EU27_NAME_TO_ISO2)
    return df


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-dir", default=None,
                    help="write here instead of data/eu/enforcement (for testing a pull "
                         "without touching the committed snapshot)")
    ap.add_argument("--no-summaries", action="store_true",
                    help="skip per-case summary fetches for cases new since the snapshot")
    ap.add_argument("--summary-limit", type=int, default=None,
                    help="cap the number of new-case summary fetches")
    args = ap.parse_args()

    if args.out_dir:
        DATA_DIR = Path(args.out_dir)
        DATA_DIR.mkdir(parents=True, exist_ok=True)

    print("=" * 60)
    print("GDPR ENFORCEMENT TRACKER COLLECTION")
    print("=" * 60)

    # Strategy 1: the dataset the homepage inlines (current as of 2026-08-03)
    data = fetch_embedded_dataset()
    if data is not None:
        data = backfill_summaries(
            data,
            DATA_DIR / "enforcement_tracker.csv",
            fetch_new=not args.no_summaries,
            limit=args.summary_limit,
        )

    # Strategy 2: legacy XHR endpoints (all dead as of 2026-08-03; kept for the day
    # the site moves back to serving its table over an API)
    if data is None:
        data = try_direct_json()

    # Strategy 3: Playwright DOM scrape. WARNING: captures one page only. The shrink
    # guard below is what stops that from replacing a full snapshot.
    if data is None:
        data = scrape_with_playwright()

    if data is None:
        print("\nFailed to collect data. Options:")
        print("1. Inspect enforcementtracker.com network traffic manually")
        print("   (DevTools > Network > XHR) to find the current data endpoint")
        print("2. Install Playwright: pip install playwright && python -m playwright install chromium")
        print("3. Check if the site structure has changed")
    else:
        df = parse_enforcement_data(data)
        if df is not None:
            # Guard BEFORE any write, against the canonical snapshot rather than the
            # raw file, so a partial fetch cannot clobber either one.
            guard_against_shrink(df, DATA_DIR / "enforcement_tracker.csv")

            raw_path = DATA_DIR / "enforcement_tracker_raw.csv"
            df.to_csv(raw_path, index=False)
            print(f"\nSaved raw data: {raw_path} ({len(df)} rows)")

            df = normalize_columns(df)
            df = derive_clean_fields(df)

            canonical_cols = [
                "etid", "country", "authority", "date", "fine_eur",
                "controller", "sector", "articles", "violation_type",
                "summary", "source_link", "tracker_link",
                "fine_eur_numeric", "year", "country_code",
            ]
            present = [c for c in canonical_cols if c in df.columns]
            df_clean = df[present].copy()

            clean_path = DATA_DIR / "enforcement_tracker.csv"
            df_clean.to_csv(clean_path, index=False)
            print(f"Saved cleaned data: {clean_path} ({len(df_clean)} rows)")

            eu27 = df_clean[df_clean["country_code"].notna()].copy()
            eu27_path = DATA_DIR / "enforcement_tracker_eu27.csv"
            eu27.to_csv(eu27_path, index=False)
            print(f"Saved EU-27 subset: {eu27_path} ({len(eu27)} rows)")

            n_fines_period = eu27[
                eu27["year"].between(2018, 2025, inclusive="both")
            ].shape[0]
            fine_sum = eu27.loc[
                eu27["year"].between(2018, 2025, inclusive="both"),
                "fine_eur_numeric",
            ].sum()
            print(
                f"  EU-27, 2018–2025: {n_fines_period:,} fines, "
                f"\u20ac{fine_sum:,.0f}"
            )

    print(f"\nDone. Check {DATA_DIR} for outputs.")
