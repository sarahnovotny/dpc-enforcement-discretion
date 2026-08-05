"""
Collect subsidiary data from SEC EDGAR Exhibit 21 filings.

Each US-listed company must disclose significant subsidiaries in their
annual 10-K filing (Exhibit 21). This script fetches the most recent
Exhibit 21 for each of the designated companies and parses subsidiary
names and jurisdictions.

Outputs CSV to data/eu/corporate_presence/
"""

import os
import re
import time
import requests
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
# Output root repointed to data/eu on 2026-08-03 (end-to-end reproduction test).
# The 2026-05-03 pivot moved the EU-27 tree under data/eu/ but this collector kept
# writing to the pre-pivot path, so re-running it created a stray directory and
# refreshed nothing -- assemble_eu_panel.py reads data/eu/. Override with ASDS_DATA_DIR.
DATA_ROOT = Path(os.environ.get("ASDS_DATA_DIR", BASE_DIR / "data" / "eu"))
DATA_DIR = DATA_ROOT / "corporate_presence"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# SEC EDGAR requires a User-Agent with contact info
EDGAR_HEADERS = {
    "User-Agent": "AcademicResearch sarah.novotny@student.example.com",
    "Accept": "application/json",
}

# CIK numbers for each company (Central Index Key on EDGAR)
COMPANIES = {
    "Alphabet": {"cik": "0001652044", "ticker": "GOOGL"},
    "Amazon": {"cik": "0001018724", "ticker": "AMZN"},
    "Apple": {"cik": "0000320193", "ticker": "AAPL"},
    "Meta": {"cik": "0001326801", "ticker": "META"},
    "Microsoft": {"cik": "0000789019", "ticker": "MSFT"},
    "Booking Holdings": {"cik": "0001075531", "ticker": "BKNG"},
    "X Corp": {"cik": "0001418091", "ticker": ""},  # Twitter's old CIK; X Corp is private now
    "Snap": {"cik": "0001564408", "ticker": "SNAP"},
    "Pinterest": {"cik": "0001506293", "ticker": "PINS"},
}
# Note: ByteDance, Alibaba (AliExpress parent), PDD Holdings, Shein
# are not US-domiciled and may not file 10-K with SEC.
# Alibaba and PDD may have 20-F filings (foreign private issuer).

EU27_JURISDICTIONS = {
    "austria", "belgium", "bulgaria", "croatia", "cyprus",
    "czech republic", "czechia", "denmark", "estonia", "finland",
    "france", "germany", "greece", "hungary", "ireland", "italy",
    "latvia", "lithuania", "luxembourg", "malta", "netherlands",
    "poland", "portugal", "romania", "slovakia", "slovenia",
    "spain", "sweden",
}

# Map jurisdiction strings to ISO codes
JURISDICTION_TO_ISO = {
    "austria": "AT", "belgium": "BE", "bulgaria": "BG", "croatia": "HR",
    "cyprus": "CY", "czech republic": "CZ", "czechia": "CZ",
    "denmark": "DK", "estonia": "EE", "finland": "FI", "france": "FR",
    "germany": "DE", "greece": "GR", "hungary": "HU", "ireland": "IE",
    "italy": "IT", "latvia": "LV", "lithuania": "LT", "luxembourg": "LU",
    "malta": "MT", "netherlands": "NL", "poland": "PL", "portugal": "PT",
    "romania": "RO", "slovakia": "SK", "slovenia": "SI", "spain": "ES",
    "sweden": "SE",
}


def get_recent_10k_filings(cik):
    """Get recent 10-K filing URLs from EDGAR."""
    url = f"https://efts.sec.gov/LATEST/search-index?q=%22exhibit+21%22&dateRange=custom&startdt=2023-01-01&enddt=2026-12-31&forms=10-K&ciks={cik}"

    # Use the EDGAR full-text search API
    search_url = "https://efts.sec.gov/LATEST/search-index"
    params = {
        "q": '"exhibit 21"',
        "forms": "10-K",
        "dateRange": "custom",
        "startdt": "2023-01-01",
        "enddt": "2026-12-31",
    }

    # Simpler approach: use the submissions API
    submissions_url = f"https://data.sec.gov/submissions/CIK{cik}.json"
    try:
        resp = requests.get(submissions_url, headers=EDGAR_HEADERS, timeout=30)
        resp.raise_for_status()
        data = resp.json()

        recent = data.get("filings", {}).get("recent", {})
        forms = recent.get("form", [])
        accessions = recent.get("accessionNumber", [])
        dates = recent.get("filingDate", [])

        filings = []
        for form, accession, date in zip(forms, accessions, dates):
            if form in ("10-K", "10-K/A", "20-F", "20-F/A"):
                filings.append({
                    "form": form,
                    "accession": accession,
                    "accession_nodash": accession.replace("-", ""),
                    "date": date,
                    "cik": cik,
                })

        return filings[:3]  # Most recent 3

    except Exception as e:
        print(f"    Failed to get filings for CIK {cik}: {e}")
        return []


def get_exhibit21_url(cik, accession_nodash):
    """Find the Exhibit 21 document within a filing."""
    cik_int = str(int(cik))
    index_url = f"https://www.sec.gov/Archives/edgar/data/{cik_int}/{accession_nodash}"
    try:
        resp = requests.get(f"{index_url}/index.json", headers=EDGAR_HEADERS, timeout=30)
        resp.raise_for_status()
        data = resp.json()

        for item in data.get("directory", {}).get("item", []):
            name = item.get("name", "").lower()
            # Match exhibit 21 filenames (various naming conventions)
            # Exclude exhibit 32.1 which can look like "ex321"
            name_clean = name.replace("-", "").replace("_", "").replace(" ", "")
            # Look for "21" preceded by "ex" or "exhibit", but not "321"
            if "exhibit21" in name_clean:
                return f"{index_url}/{item['name']}"
            # Handle patterns like: ex211, exx211, ex-21, ex21
            if re.search(r"ex+\.?-?_?21[^0-9]|ex+\.?-?_?211?\.", name):
                # Exclude exhibit 32.1 patterns
                if not re.search(r"ex?321|exhibit32", name_clean):
                    return f"{index_url}/{item['name']}"

    except Exception as e:
        print(f"    Could not find Exhibit 21 in {accession_nodash}: {e}")

    return None


def parse_exhibit21_text(text, company_name):
    """
    Parse Exhibit 21 to extract subsidiary names and jurisdictions.
    Handles both HTML tables and plain text formats.
    """
    from bs4 import BeautifulSoup

    subsidiaries = []

    # Parse as HTML first
    soup = BeautifulSoup(text, "html.parser")

    # Strategy 1: Extract from HTML tables
    for table in soup.find_all("table"):
        rows = table.find_all("tr")
        for row in rows:
            cells = row.find_all(["td", "th"])
            if len(cells) >= 2:
                cell_texts = [c.get_text(strip=True) for c in cells]
                row_text = " ".join(cell_texts).lower()
                for jurisdiction in EU27_JURISDICTIONS:
                    if jurisdiction in row_text:
                        sub_name = cell_texts[0]
                        sub_jurisdiction = next(
                            (c for c in cell_texts if jurisdiction in c.lower()),
                            jurisdiction.title(),
                        )
                        if any(skip in sub_name.lower() for skip in [
                            "exhibit", "subsidiaries", "name of", "jurisdiction",
                        ]):
                            continue
                        subsidiaries.append({
                            "company_group": company_name,
                            "subsidiary_name": sub_name,
                            "jurisdiction_raw": sub_jurisdiction,
                            "jurisdiction_matched": jurisdiction.title(),
                            "country_code": JURISDICTION_TO_ISO.get(jurisdiction, ""),
                        })
                        break

    # Strategy 2: If no tables found, try plain text parsing
    if not subsidiaries:
        plain_text = soup.get_text(separator="\n")
        lines = plain_text.split("\n")

        for line in lines:
            line = line.strip()
            if not line or len(line) < 5:
                continue

            if any(skip in line.lower() for skip in [
                "exhibit", "subsidiaries", "registrant", "name of",
                "jurisdiction", "state or", "organized", "incorporated",
            ]):
                continue

            line_lower = line.lower()
            for jurisdiction in EU27_JURISDICTIONS:
                if jurisdiction in line_lower:
                    parts = re.split(r"\t+|\s{3,}", line, maxsplit=1)
                    if len(parts) >= 2:
                        sub_name = parts[0].strip()
                        sub_jurisdiction = parts[1].strip()
                    else:
                        sub_name = line
                        sub_jurisdiction = jurisdiction.title()

                    subsidiaries.append({
                        "company_group": company_name,
                        "subsidiary_name": sub_name,
                        "jurisdiction_raw": sub_jurisdiction,
                        "jurisdiction_matched": jurisdiction.title(),
                        "country_code": JURISDICTION_TO_ISO.get(jurisdiction, ""),
                    })
                    break

    return subsidiaries


def collect_exhibit21():
    """Main collection function."""
    all_subsidiaries = []

    for company_name, info in COMPANIES.items():
        cik = info["cik"]
        print(f"\n  {company_name} (CIK: {cik})...")

        filings = get_recent_10k_filings(cik)
        if not filings:
            print(f"    No 10-K filings found")
            continue

        filing = filings[0]  # Most recent
        print(f"    Most recent {filing['form']}: {filing['date']}")

        # Respect SEC rate limit (10 requests/sec)
        time.sleep(0.2)

        exhibit_url = get_exhibit21_url(cik, filing["accession_nodash"])
        if not exhibit_url:
            print(f"    Could not locate Exhibit 21 document")
            continue

        print(f"    Exhibit 21: {exhibit_url}")
        time.sleep(0.2)

        try:
            resp = requests.get(exhibit_url, headers=EDGAR_HEADERS, timeout=30)
            resp.raise_for_status()

            # Save raw
            raw_dir = DATA_DIR / "exhibit21_raw"
            raw_dir.mkdir(exist_ok=True)
            raw_path = raw_dir / f"{company_name.lower().replace(' ', '_')}_exhibit21.txt"
            raw_path.write_text(resp.text)

            # Parse
            subs = parse_exhibit21_text(resp.text, company_name)
            all_subsidiaries.extend(subs)
            print(f"    Found {len(subs)} EU-27 subsidiaries")

        except Exception as e:
            print(f"    Failed to fetch Exhibit 21: {e}")

        time.sleep(0.5)  # Be polite to SEC

    if all_subsidiaries:
        df = pd.DataFrame(all_subsidiaries)
        out_path = DATA_DIR / "sec_exhibit21_eu_subsidiaries.csv"
        df.to_csv(out_path, index=False)
        print(f"\n  Saved {len(df)} EU subsidiaries to {out_path}")

        # Summary by country
        print("\n  Subsidiaries by country:")
        print(df.groupby("country_code").size().sort_values(ascending=False).to_string())
    else:
        print(f"\n  No EU subsidiaries found. Check raw files in {DATA_DIR / 'exhibit21_raw'}")

    return all_subsidiaries


if __name__ == "__main__":
    print("=" * 60)
    print("SEC EDGAR EXHIBIT 21 COLLECTION")
    print("=" * 60)

    collect_exhibit21()

    print("\n" + "=" * 60)
    print(f"Done. Check {DATA_DIR} for outputs.")
    print("Note: Exhibit 21 only lists 'significant' subsidiaries.")
    print("Cross-validate with OpenCorporates for completeness.")
    print("=" * 60)
