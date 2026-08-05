"""Collect historical annual lobbying-cost values from LobbyFacts.eu datacards.

Each LobbyFacts datacard (https://www.lobbyfacts.eu/datacard/any?rid=<tr_id>)
embeds a hidden <div id="graph_info"> with a JSON blob mapping year → declared
lobbying cost in EUR for every fiscal year the registrant has ever declared,
back to 2011. LobbyFacts derives these values from the EU Transparency
Register's declaration history — so this is a second-hand feed but directly
sourced from the same underlying declarations.

What the graph_info value represents
  Empirically, the graph_info value for a given year equals the **lower bound**
  of the TR band declared for that fiscal year. Verification (2026-04-19):
  Google Ireland 2025 declared band "5,500,000€ – 5,999,999€" → graph_info
  2025 = 5,500,000. Meta 2024 declared band "≥ 10,000,000€" → graph_info
  2024 = 10,000,000. So the column is lower-bound convention, not midpoint.
  Downstream pipeline can either treat it as a lower-bound time series or
  approximate midpoint via a band-width lookup; both options left to the
  integration step (see `scripts/assemble_eu_panel.py`).

Input
  data/eu/lobbying/bigtech_lobbying_summary.csv (13 thesis-sample firms)
Output
  data/eu/lobbying/lobbyfacts_history.csv with columns
    company_group, registrant_id, registrant_name, year, cost_eur_lower,
    source_url, retrieval_date
  data/eu/lobbying/_raw_history/lobbyfacts_<id>.html per firm

Compliance
  robots.txt allows /datacard/ (only /admin/, /comment/reply/, /filter/tips,
  /node/add/, /search/, /core/, /profiles/, /README.txt, /web.config are
  disallowed). Crawl-delay 2s is respected.
"""
from __future__ import annotations

import datetime as dt
import html
import json
import re
import time
import urllib.request
import urllib.error
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
LOBBY_DIR = ROOT / "data" / "eu" / "lobbying"
RAW_DIR = LOBBY_DIR / "_raw_history"
RAW_DIR.mkdir(parents=True, exist_ok=True)

SUMMARY_CSV = LOBBY_DIR / "bigtech_lobbying_summary.csv"
OUTPUT_CSV = LOBBY_DIR / "lobbyfacts_history.csv"

UA = (
    "ASDS-thesis-bot/1.0 (Trinity College Dublin MSc dissertation; "
    "contact: snovotny@tcd.ie)"
)
BASE_URL = "https://www.lobbyfacts.eu/datacard/x?rid={rid}"
CRAWL_DELAY_S = 2.0

GRAPH_INFO_RE = re.compile(
    r'id="graph_info"[^>]*>(\{[^<]+\})<',
    re.DOTALL,
)


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8", errors="replace")


def extract_year_map(page_html: str) -> dict[int, int]:
    """Parse the graph_info JSON blob → {year_int: cost_eur_int}."""
    m = GRAPH_INFO_RE.search(page_html)
    if not m:
        return {}
    raw = html.unescape(m.group(1))
    try:
        obj = json.loads(raw)
    except json.JSONDecodeError:
        return {}
    out: dict[int, int] = {}
    for k, v in obj.items():
        try:
            out[int(k)] = int(v)
        except (TypeError, ValueError):
            continue
    return out


def main() -> None:
    summary = pd.read_csv(SUMMARY_CSV)
    print(f"{len(summary)} registrants from bigtech_lobbying_summary.csv")
    retrieval_date = dt.datetime.now(dt.UTC).strftime("%Y-%m-%d")

    rows: list[dict] = []
    failures: list[tuple[str, str]] = []

    for i, reg in summary.iterrows():
        rid = str(reg["transparency_register_id"]).strip()
        url = BASE_URL.format(rid=rid)
        try:
            page = fetch(url)
        except urllib.error.HTTPError as e:
            failures.append((rid, f"HTTP {e.code}"))
            continue
        except Exception as e:
            failures.append((rid, f"{type(e).__name__}: {e}"))
            continue

        (RAW_DIR / f"lobbyfacts_{rid}.html").write_text(page)
        years = extract_year_map(page)

        if not years:
            failures.append((rid, "no graph_info JSON"))
            continue

        for year, cost in sorted(years.items()):
            rows.append(
                {
                    "company_group": reg["company_group"],
                    "registrant_id": rid,
                    "registrant_name": reg["registrant_name"],
                    "year": year,
                    "cost_eur_lower": cost,
                    "source_url": url,
                    "retrieval_date": retrieval_date,
                }
            )
        print(
            f"  [{i+1:2d}/{len(summary)}] {reg['company_group']:<18s} "
            f"{rid:<20s} {len(years)} years "
            f"({min(years)}–{max(years)})"
        )
        time.sleep(CRAWL_DELAY_S)

    out = pd.DataFrame(rows)
    out = out.sort_values(["company_group", "registrant_id", "year"]).reset_index(drop=True)
    out.to_csv(OUTPUT_CSV, index=False)
    print(f"\nwrote {OUTPUT_CSV.relative_to(ROOT)} ({len(out)} rows)")

    if failures:
        print("\nFailures:")
        for rid, why in failures:
            print(f"  {rid}: {why}")
    else:
        print("\nNo failures.")


if __name__ == "__main__":
    main()
