"""
Collect lobbying expenditure data from LobbyFacts.eu.

Strategy:
1. Search LobbyFacts for each designated company
2. Scrape individual datacards for detailed lobbying data
3. Try EU Transparency Register Open Data Portal as supplement

Outputs CSV to data/eu/lobbying/
"""

import os
import json
import re
import time
import requests
from bs4 import BeautifulSoup
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
# Output root repointed to data/eu on 2026-08-03 (end-to-end reproduction test).
# The 2026-05-03 pivot moved the EU-27 tree under data/eu/ but this collector kept
# writing to the pre-pivot path, so re-running it created a stray directory and
# refreshed nothing -- assemble_eu_panel.py reads data/eu/. Override with ASDS_DATA_DIR.
DATA_ROOT = Path(os.environ.get("ASDS_DATA_DIR", BASE_DIR / "data" / "eu"))
DATA_DIR = DATA_ROOT / "lobbying"
DATA_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; academic research)",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

# The 13 designated companies and their known LobbyFacts search terms
COMPANY_SEARCH_TERMS = {
    "Alphabet": ["google", "alphabet"],
    "Amazon": ["amazon"],
    "Apple": ["apple-inc", "apple"],
    "ByteDance": ["bytedance", "tiktok"],
    "Meta": ["meta-platforms", "facebook"],
    "Microsoft": ["microsoft"],
    "Booking Holdings": ["booking"],
    "X Corp": ["twitter", "x-corp"],
    "Snap": ["snap"],
    "Pinterest": ["pinterest"],
    "Alibaba": ["alibaba", "aliexpress"],
    "PDD Holdings": ["pdd", "temu"],
    "Shein": ["shein", "roadget"],
}


def search_lobbyfacts(search_term):
    """Search LobbyFacts and return entity links with registry IDs."""
    url = f"https://www.lobbyfacts.eu/datacard/{search_term}"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=30)
        if resp.status_code != 200:
            return []

        soup = BeautifulSoup(resp.text, "html.parser")
        links = soup.find_all("a", href=True)
        entities = []
        for link in links:
            href = link.get("href", "")
            if "/datacard/" in href and "rid=" in href:
                name = link.get_text(strip=True)
                rid_match = re.search(r"rid=([^&]+)", href)
                rid = rid_match.group(1) if rid_match else ""
                entities.append({
                    "name": name,
                    "url": href if href.startswith("http") else f"https://www.lobbyfacts.eu{href}",
                    "rid": rid,
                })
        return entities
    except Exception as e:
        print(f"    Search failed for '{search_term}': {e}")
        return []


def scrape_datacard(url, company_group):
    """Scrape a LobbyFacts datacard page for lobbying details."""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=30)
        if resp.status_code != 200:
            return None

        soup = BeautifulSoup(resp.text, "html.parser")
        text = soup.get_text(separator="\n")

        data = {"company_group": company_group, "url": url}

        # Extract registrant name
        h1 = soup.find("h1")
        if h1:
            data["registrant_name"] = h1.get_text(strip=True)

        # Extract registry ID from URL
        rid_match = re.search(r"rid=([^&]+)", url)
        if rid_match:
            data["transparency_register_id"] = rid_match.group(1)

        # Extract key data points from the page text
        # Look for lobbying costs
        cost_match = re.search(r"(?:lobby|lobbying)\s*costs?\s*:?\s*€?([\d,\.]+(?:\s*(?:million|m))?)", text, re.I)
        if cost_match:
            data["lobbying_costs_raw"] = cost_match.group(1)

        # Look for financial data in tables
        tables = soup.find_all("table")
        for table in tables:
            rows = table.find_all("tr")
            for row in rows:
                cells = row.find_all(["td", "th"])
                cell_texts = [c.get_text(strip=True) for c in cells]
                row_text = " ".join(cell_texts).lower()
                if "cost" in row_text or "expenditure" in row_text or "€" in row_text:
                    data["financial_row"] = cell_texts

        # Extract all € amounts on the page
        amounts = re.findall(r"€\s*([\d,\.]+(?:\s*(?:million|m))?)", text)
        if amounts:
            data["amounts_found"] = amounts

        # Look for EP passes
        ep_match = re.search(r"(?:EP|European Parliament)\s*(?:access\s*)?passes?\s*:?\s*(\d+)", text, re.I)
        if ep_match:
            data["ep_passes"] = int(ep_match.group(1))

        # Look for FTE
        fte_match = re.search(r"(?:FTE|lobbyists?)\s*:?\s*([\d\.]+)", text, re.I)
        if fte_match:
            data["fte_lobbyists"] = float(fte_match.group(1))

        # Look for head office
        office_match = re.search(r"(?:head\s*office|country)\s*:?\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)", text)
        if office_match:
            data["head_office"] = office_match.group(1)

        return data

    except Exception as e:
        print(f"    Scrape failed for {url}: {e}")
        return None


def collect_from_lobbyfacts():
    """Search LobbyFacts for all designated companies and scrape datacards."""
    all_entities = []
    all_datacards = []

    for company, search_terms in COMPANY_SEARCH_TERMS.items():
        print(f"\n  {company}...")
        found = False

        for term in search_terms:
            entities = search_lobbyfacts(term)

            # Filter to relevant entities (match company name)
            relevant = []
            for entity in entities:
                name_lower = entity["name"].lower()
                # Check if any search term appears in the entity name
                if any(t.replace("-", " ") in name_lower for t in search_terms):
                    relevant.append(entity)
                    entity["company_group"] = company

            if relevant:
                print(f"    Found {len(relevant)} entities for '{term}':")
                for e in relevant[:5]:
                    print(f"      {e['name']} (RID: {e['rid']})")
                all_entities.extend(relevant)
                found = True
                break  # Don't search additional terms if we found results

        if not found:
            print(f"    No results found")

    # Save entity list
    if all_entities:
        df_entities = pd.DataFrame(all_entities)
        out_path = DATA_DIR / "lobbyfacts_entities.csv"
        df_entities.to_csv(out_path, index=False)
        print(f"\n  Saved {len(df_entities)} entities to {out_path}")

    # Scrape individual datacards
    print("\n  Scraping datacards...")
    seen_urls = set()
    for entity in all_entities:
        url = entity["url"]
        if url in seen_urls:
            continue
        seen_urls.add(url)

        print(f"    {entity['name'][:50]}...")
        data = scrape_datacard(url, entity["company_group"])
        if data:
            all_datacards.append(data)
        time.sleep(1)  # Be polite

    if all_datacards:
        df_cards = pd.DataFrame(all_datacards)
        out_path = DATA_DIR / "lobbyfacts_datacards.csv"
        df_cards.to_csv(out_path, index=False)
        print(f"\n  Saved {len(df_cards)} datacards to {out_path}")

    return all_entities, all_datacards


def collect_integritywatch_meetings():
    """
    Collect Commissioner meeting data from IntegrityWatch.eu.
    The site uses a JS frontend — try to find the data API endpoint.
    """
    print("\nFetching IntegrityWatch Commissioner meetings...")

    # Try various API endpoint patterns
    api_urls = [
        "https://www.integritywatch.eu/api/ecmeetings",
        "https://www.integritywatch.eu/data/ecmeetings.json",
        "https://www.integritywatch.eu/api/v1/ecmeetings",
        "https://api.integritywatch.eu/ecmeetings",
    ]

    for url in api_urls:
        try:
            resp = requests.get(url, headers=HEADERS, timeout=30)
            if resp.status_code == 200:
                content_type = resp.headers.get("content-type", "")
                if "json" in content_type:
                    data = resp.json()
                    print(f"  Found API at {url}")
                    raw_path = DATA_DIR / "integritywatch_raw.json"
                    raw_path.write_text(json.dumps(data, indent=2)[:100000])
                    print(f"  Saved sample to {raw_path}")
                    return data
        except Exception:
            continue

    # If no API found, try scraping the meetings page directly
    print("  No API endpoint found. Trying page scrape...")
    try:
        resp = requests.get(
            "https://www.integritywatch.eu/ecmeetings.php",
            headers=HEADERS,
            timeout=30,
        )
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, "html.parser")

            # Look for data in script tags (Vue.js apps often embed initial data)
            scripts = soup.find_all("script")
            for script in scripts:
                text = script.string or ""
                if "meetings" in text.lower() or "data" in text.lower():
                    # Try to find JSON data
                    json_matches = re.findall(r'(?:data|meetings)\s*[:=]\s*(\[[\s\S]*?\])', text)
                    if json_matches:
                        raw_path = DATA_DIR / "integritywatch_scraped.json"
                        raw_path.write_text(json_matches[0][:50000])
                        print(f"  Found embedded data, saved to {raw_path}")
                        return json_matches[0]

            # Save the raw page for manual inspection
            raw_path = DATA_DIR / "integritywatch_page.html"
            raw_path.write_text(resp.text)
            print(f"  Saved raw page to {raw_path} for manual inspection")
            print("  The site likely loads data dynamically via JS.")
            print("  Consider using Playwright or checking browser DevTools for the API endpoint.")

    except Exception as e:
        print(f"  Page scrape failed: {e}")

    return None


if __name__ == "__main__":
    print("=" * 60)
    print("LOBBYING DATA COLLECTION")
    print("=" * 60)

    # 1. LobbyFacts
    print("\n--- LobbyFacts ---")
    entities, datacards = collect_from_lobbyfacts()

    # 2. IntegrityWatch
    print("\n--- IntegrityWatch ---")
    collect_integritywatch_meetings()

    print("\n" + "=" * 60)
    print(f"Done. Check {DATA_DIR} for outputs.")
    print()
    print("NOTES:")
    print("- For historical lobbying-cost time-series (annual, 2010/2011-present),")
    print("  run scripts/collect_eu_lobbyfacts_history.py — scrapes the graph_info JSON")
    print("  blob from each firm's LobbyFacts datacard. See PROCESS_LOG entry 21.")
    print("- IntegrityWatch may require Playwright for full data extraction.")
    print("- EU Transparency Register bulk data URL has changed;")
    print("  check data.europa.eu for the current dataset location.")
    print("=" * 60)
