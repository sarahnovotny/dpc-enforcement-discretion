"""
Extract DPA budget and staffing data from FRA and EDPB reports.

Primary source: FRA (Fundamental Rights Agency) reports — best structured
source for comparative DPA resource data.

Secondary: EDPB Annual Reports for activity metrics.

Both are PDFs requiring extraction. This script:
1. Downloads known report PDFs
2. Extracts tables using pdfplumber
3. Saves structured data

Outputs to data/eu/dpa_resources/
"""

import os
import re
import requests
import pandas as pd
import pdfplumber
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
# Output root repointed to data/eu on 2026-08-03 (end-to-end reproduction test).
# The 2026-05-03 pivot moved the EU-27 tree under data/eu/ but this collector kept
# writing to the pre-pivot path, so re-running it created a stray directory and
# refreshed nothing -- assemble_eu_panel.py reads data/eu/. Override with ASDS_DATA_DIR.
DATA_ROOT = Path(os.environ.get("ASDS_DATA_DIR", BASE_DIR / "data" / "eu"))
DATA_DIR = DATA_ROOT / "dpa_resources"
PDF_DIR = DATA_DIR / "pdfs"
DATA_DIR.mkdir(parents=True, exist_ok=True)
PDF_DIR.mkdir(parents=True, exist_ok=True)

# Known FRA report URLs — these cover DPA resources comparatively
# URLs may need updating; check fra.europa.eu
FRA_REPORTS = {
    "fra_2024": {
        "url": "https://fra.europa.eu/sites/default/files/fra_uploads/fra-2024-fundamental-rights-report-2024_en.pdf",
        "year": 2024,
        "description": "FRA Fundamental Rights Report 2024",
    },
    "fra_2023": {
        "url": "https://fra.europa.eu/sites/default/files/fra_uploads/fra-2023-fundamental-rights-report-2023_en.pdf",
        "year": 2023,
        "description": "FRA Fundamental Rights Report 2023",
    },
}

# EDPB Annual Reports
EDPB_REPORTS = {
    "edpb_2023": {
        "url": "https://www.edpb.europa.eu/system/files/2024-05/edpb_annual_report_2023_en.pdf",
        "year": 2023,
        "description": "EDPB Annual Report 2023",
    },
    "edpb_2022": {
        "url": "https://www.edpb.europa.eu/system/files/2023-05/edpb_annual_report_2022_en_0.pdf",
        "year": 2022,
        "description": "EDPB Annual Report 2022",
    },
}


def download_pdf(url, filename):
    """Download a PDF to the pdfs directory."""
    out_path = PDF_DIR / filename
    if out_path.exists():
        print(f"  Already downloaded: {filename}")
        return out_path

    print(f"  Downloading {filename}...")
    try:
        resp = requests.get(url, timeout=120, stream=True)
        resp.raise_for_status()
        out_path.write_bytes(resp.content)
        print(f"  Saved ({len(resp.content) / 1_000_000:.1f} MB)")
        return out_path
    except Exception as e:
        print(f"  Download failed: {e}")
        return None


def extract_tables_from_pdf(pdf_path, keyword_pages=None):
    """
    Extract tables from a PDF using pdfplumber.
    If keyword_pages is provided, only search pages containing those keywords.
    """
    tables = []

    with pdfplumber.open(pdf_path) as pdf:
        print(f"  PDF has {len(pdf.pages)} pages")

        for i, page in enumerate(pdf.pages):
            text = page.extract_text() or ""

            # If filtering by keywords, skip non-matching pages
            if keyword_pages:
                text_lower = text.lower()
                if not any(kw in text_lower for kw in keyword_pages):
                    continue

            page_tables = page.extract_tables()
            if page_tables:
                for table in page_tables:
                    tables.append({
                        "page": i + 1,
                        "data": table,
                        "text_context": text[:200],
                    })
                print(f"  Found {len(page_tables)} table(s) on page {i + 1}")

    return tables


def extract_dpa_data(tables):
    """
    Try to parse DPA budget/staffing data from extracted tables.
    This is heuristic — table formats vary across reports.
    """
    dpa_rows = []

    for table_info in tables:
        table = table_info["data"]
        if not table or len(table) < 2:
            continue

        # Look for tables with country names and numeric data
        header = table[0] if table[0] else []
        header_str = " ".join(str(h) for h in header if h).lower()

        # Check if this looks like a DPA resources table
        is_relevant = any(kw in header_str for kw in [
            "budget", "staff", "dpa", "authority", "member state",
            "country", "resources", "personnel", "fte",
        ])

        if is_relevant:
            print(f"  Relevant table found on page {table_info['page']}: {header_str[:80]}")
            for row in table[1:]:
                if row and any(cell for cell in row if cell):
                    dpa_rows.append({
                        "page": table_info["page"],
                        "raw_row": row,
                    })

    return dpa_rows


if __name__ == "__main__":
    print("=" * 60)
    print("DPA RESOURCES DATA COLLECTION")
    print("=" * 60)

    # Download FRA reports
    print("\n--- FRA Reports ---")
    for report_id, info in FRA_REPORTS.items():
        pdf_path = download_pdf(info["url"], f"{report_id}.pdf")
        if pdf_path:
            print(f"  Extracting tables from {info['description']}...")
            tables = extract_tables_from_pdf(
                pdf_path,
                keyword_pages=["data protection", "dpa", "supervisory", "budget", "staff"],
            )
            if tables:
                rows = extract_dpa_data(tables)
                print(f"  Extracted {len(rows)} potential DPA data rows")

                # Save raw extraction for manual review
                if rows:
                    df = pd.DataFrame(rows)
                    out_path = DATA_DIR / f"{report_id}_extracted.csv"
                    df.to_csv(out_path, index=False)
                    print(f"  Saved to {out_path}")
            else:
                print("  No tables found matching DPA keywords.")
                print("  Manual PDF review may be needed.")

    # Download EDPB reports
    print("\n--- EDPB Reports ---")
    for report_id, info in EDPB_REPORTS.items():
        pdf_path = download_pdf(info["url"], f"{report_id}.pdf")
        if pdf_path:
            print(f"  Extracting tables from {info['description']}...")
            tables = extract_tables_from_pdf(
                pdf_path,
                keyword_pages=["complaint", "investigation", "cross-border", "one-stop", "fine"],
            )
            if tables:
                rows = extract_dpa_data(tables)
                print(f"  Extracted {len(rows)} potential rows")

                if rows:
                    df = pd.DataFrame(rows)
                    out_path = DATA_DIR / f"{report_id}_extracted.csv"
                    df.to_csv(out_path, index=False)
                    print(f"  Saved to {out_path}")
            else:
                print("  No matching tables found. Manual review needed.")

    print("\n" + "=" * 60)
    print(f"Done. Check {DATA_DIR} for outputs.")
    print()
    print("IMPORTANT: PDF table extraction is heuristic. You will likely")
    print("need to manually review and clean the extracted data. The raw")
    print(f"PDFs are saved in {DATA_DIR / 'pdfs'} for reference.")
    print("=" * 60)
