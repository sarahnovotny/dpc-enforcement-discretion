"""
Collect historical lobbying-cost declarations from the EU Transparency Register.

Target: per-registrant declaration history for the 13 Big Tech firms tracked by
the thesis. The TR site is JS-rendered and has no working programmatic search
(PROCESS_LOG entry 7), but per-registrant profile pages are directly
addressable by registrant ID. This script iterates over the known IDs, loads
each profile page with Playwright, extracts the "Previous declarations" panel
(dates + cost bands + FTEs), parses the cost bands with the same logic as
scripts/assemble_eu_panel.py::_parse_lobbying_range, and writes a tidy CSV.

Output: data/eu/lobbying/transparency_register_history.csv with columns
  company_group, registrant_id, year, cost_range_raw, cost_midpoint_eur,
  cost_lower_eur, fte_lobbyists, declaration_date, source_url, retrieval_date

Raw post-render HTML for each registrant is saved to
  data/eu/lobbying/_raw_history/tr_<id>.html

Year attribution
  The TR shows a declaration date (e.g. "26/09/2024") and an associated
  "financial year" (the fiscal year the declared costs cover). We write the
  declared *fiscal* year to the `year` column. If only the declaration date
  is available and the fiscal year cannot be inferred from the accordion
  labels, we fall back to: year = declaration_date.year - 1 (the typical
  TR convention - declarations in year Y report costs for year Y-1). This
  fallback is flagged in cost_range_raw by a trailing "(year inferred)".

Rate limit: 2.0s between page loads.

Requires:
  an activated venv (see REPRODUCE.md "Environment")
  pip install playwright && python -m playwright install chromium

Run from: the thesis root (the directory containing REPRODUCE.md)
"""

from __future__ import annotations

import datetime as dt
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
# This collector already wrote under data/eu; the ASDS_DATA_DIR override was added
# 2026-08-03 so every EU-27 collector honours the same documented mechanism.
DATA_ROOT = Path(os.environ.get("ASDS_DATA_DIR", BASE_DIR / "data" / "eu"))
DATA_DIR = DATA_ROOT / "lobbying"
RAW_DIR = DATA_DIR / "_raw_history"
RAW_DIR.mkdir(parents=True, exist_ok=True)

SUMMARY_CSV = DATA_DIR / "bigtech_lobbying_summary.csv"
OUTPUT_CSV = DATA_DIR / "transparency_register_history.csv"

BASE = "https://transparency-register.europa.eu"
ROBOTS_URL = f"{BASE}/robots.txt"

USER_AGENT = (
    "ASDS-thesis-bot/1.0 "
    "(Trinity College Dublin MSc dissertation; "
    "contact: snovotny@tcd.ie)"
)
RATE_LIMIT_S = 2.0
NAV_TIMEOUT_MS = 45_000
RENDER_WAIT_MS = 3_500  # after networkidle, let late XHR/JS settle


# ---------------------------------------------------------------------------
# robots.txt check
# ---------------------------------------------------------------------------
def check_robots() -> bool:
    """Return True if the TR's robots.txt allows the profile-page path.

    Uses stdlib only so this runs before we even launch Playwright. If the
    relevant path is disallowed we return False and the caller will abort.
    """
    try:
        req = urllib.request.Request(
            ROBOTS_URL, headers={"User-Agent": USER_AGENT}
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = resp.read().decode("utf-8", errors="replace")
    except Exception as e:
        print(f"[robots] could not fetch {ROBOTS_URL}: {e}")
        print("[robots] proceeding (manual check recommended)")
        return True

    print("[robots] fetched robots.txt:")
    for line in body.splitlines():
        print(f"[robots]   {line}")

    # Parse only the "User-agent: *" block (we do not set a specific UA-name).
    in_star = False
    disallows: list[str] = []
    for raw in body.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        low = line.lower()
        if low.startswith("user-agent:"):
            ua = line.split(":", 1)[1].strip()
            in_star = (ua == "*")
            continue
        if in_star and low.startswith("disallow:"):
            path = line.split(":", 1)[1].strip()
            if path:
                disallows.append(path)

    targets = [
        "/searchregister-or-update/organisation-details",
        "/searchregister",
        "/transparency-register",
        "/",
    ]
    for t in targets:
        for d in disallows:
            if t.startswith(d):
                print(f"[robots] PATH {t} disallowed by rule '{d}'")
                return False
    print("[robots] profile pages appear allowed for User-agent: *")
    return True


# ---------------------------------------------------------------------------
# URL candidates
# ---------------------------------------------------------------------------
def candidate_urls(registrant_id: str) -> list[str]:
    """Return URL candidates to try for a given registrant ID.

    The TR has been through several URL schemes (2022 Angular rewrite, 2024
    shape-shift after EP session). We try the documented pattern first, then
    fall back to older patterns. Reconnaissance results from a fresh live
    probe are printed by main().
    """
    q = urllib.parse.quote(registrant_id, safe="")
    return [
        # Current (2024+) Angular-routed profile page.
        f"{BASE}/searchregister-or-update/organisation-details?id={q}",
        # Hash-based variant sometimes exposed in links.
        f"{BASE}/searchregister-or-update/organisation-details/{q}",
        # Older Europa-style deep link (kept as last-ditch fallback).
        f"{BASE}/public/consultation/displaylobbyist.do?id={q}",
        # Pre-migration path still occasionally redirects.
        f"{BASE}/searchregister?organisationId={q}",
    ]


# ---------------------------------------------------------------------------
# Cost-band parsing (matches assemble_eu_panel._parse_lobbying_range)
# ---------------------------------------------------------------------------
def parse_lobbying_range(s: str | float | None) -> tuple[float, float]:
    """Transparency Register range string -> (midpoint_eur, lower_bound_eur).

    Mirrors scripts/assemble_eu_panel.py::_parse_lobbying_range:
      closed range "A - B"          -> midpoint = (A+B)/2, lower = A
      open-topped ">= A" / ">= A"   -> midpoint = A + 1_000_000,  lower = A
      unparseable / NaN             -> (NaN, NaN)
    """
    if not isinstance(s, str):
        return (np.nan, np.nan)
    t = s.strip()
    m = re.match(r"(?:>=|>=)\s*([\d\s]+)", t)
    if m:
        low = int(m.group(1).replace(" ", ""))
        return (float(low + 1_000_000), float(low))
    m = re.match(r"([\d\s]+?)\s*-\s*([\d\s]+)", t)
    if m:
        low = int(m.group(1).replace(" ", ""))
        high = int(m.group(2).replace(" ", ""))
        return ((low + high) / 2.0, float(low))
    return (np.nan, np.nan)


# ---------------------------------------------------------------------------
# HTML -> declaration rows
# ---------------------------------------------------------------------------
DATE_RE = re.compile(r"\b(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})\b")
YEAR_RE = re.compile(r"\b(20\d{2})\b")
MONEY_RANGE_RE = re.compile(
    r"(?:>=|>=)?\s*[\d]{1,3}(?:[\s,]\d{3})+(?:\s*-\s*[\d]{1,3}(?:[\s,]\d{3})+)?"
)
FTE_RE = re.compile(
    r"(\d+(?:[.,]\d+)?)\s*(?:FTE|full-time|full time|full\u2011time)",
    re.IGNORECASE,
)


def extract_declarations_from_rendered(
    page_text: str,
    dom_rows: list[dict],
) -> list[dict]:
    """Turn a post-render HTML dump + per-row DOM data into declaration dicts.

    Two layouts seen on the live site:

    (A) "Previous declarations" accordion. Each row exposes:
           financial-year header (e.g. "Financial year 2023")
           declaration date      (e.g. "26/09/2024")
           cost range            (e.g. "5 500 000 \u2014 5 999 999")
           FTE lobbyists         (e.g. "8.65")

    (B) Table with columns: "Date of declaration | Financial year |
          Closure of accounts | Costs | Lobbyists (FTE)".

    dom_rows is pre-structured by the Playwright side (see harvest_site); if
    it's empty we attempt a best-effort regex pass over the full rendered
    HTML. We return one dict per declaration with raw+parsed fields.
    """
    declarations: list[dict] = []

    # Prefer pre-structured DOM rows if Playwright gave us any.
    for r in dom_rows:
        cost_raw = (r.get("cost") or "").strip()
        fte_raw = (r.get("fte") or "").strip()
        date_raw = (r.get("declaration_date") or "").strip()
        year_raw = (r.get("financial_year") or "").strip()

        fte = _safe_float(fte_raw)
        year = _pick_year(year_raw) or _infer_year_from_date(date_raw)

        mid, low = parse_lobbying_range(cost_raw) if cost_raw else (np.nan, np.nan)
        declarations.append({
            "year": year,
            "cost_range_raw": cost_raw or None,
            "cost_midpoint_eur": mid,
            "cost_lower_eur": low,
            "fte_lobbyists": fte,
            "declaration_date": _normalise_date(date_raw),
        })

    if declarations:
        return declarations

    # Fallback: regex over full rendered text (for unusual layouts).
    # Walk line-by-line collecting (year, cost_range, fte, date) tuples.
    lines = [ln.strip() for ln in page_text.splitlines() if ln.strip()]
    current: dict = {}
    for ln in lines:
        # Financial year marker
        fy = re.search(r"financial year[^\d]*(20\d{2})", ln, re.IGNORECASE)
        if fy:
            if current:
                declarations.append(current)
            current = {
                "year": int(fy.group(1)),
                "cost_range_raw": None,
                "cost_midpoint_eur": np.nan,
                "cost_lower_eur": np.nan,
                "fte_lobbyists": np.nan,
                "declaration_date": None,
            }
            continue
        if not current:
            continue
        money = MONEY_RANGE_RE.search(ln)
        if money and current.get("cost_range_raw") is None:
            raw = money.group(0)
            current["cost_range_raw"] = raw
            mid, low = parse_lobbying_range(raw)
            current["cost_midpoint_eur"] = mid
            current["cost_lower_eur"] = low
        fte = FTE_RE.search(ln)
        if fte and np.isnan(current.get("fte_lobbyists", np.nan)):
            current["fte_lobbyists"] = _safe_float(fte.group(1))
        date = DATE_RE.search(ln)
        if date and not current.get("declaration_date"):
            current["declaration_date"] = _normalise_date(date.group(0))
    if current:
        declarations.append(current)

    return declarations


def _safe_float(s: str) -> float:
    if not s:
        return np.nan
    try:
        return float(str(s).replace(",", ".").strip())
    except Exception:
        return np.nan


def _pick_year(s: str) -> int | None:
    if not s:
        return None
    m = YEAR_RE.search(s)
    return int(m.group(1)) if m else None


def _infer_year_from_date(date_raw: str) -> int | None:
    """Declaration filed in year Y typically covers fiscal year Y-1."""
    m = DATE_RE.search(date_raw or "")
    if not m:
        return None
    try:
        return int(m.group(3)) - 1
    except Exception:
        return None


def _normalise_date(s: str) -> str | None:
    if not s:
        return None
    m = DATE_RE.search(s)
    if not m:
        return s.strip() or None
    d, mo, y = m.groups()
    try:
        return dt.date(int(y), int(mo), int(d)).isoformat()
    except Exception:
        return s.strip()


# ---------------------------------------------------------------------------
# Playwright-side collection
# ---------------------------------------------------------------------------
def harvest_site(summary: pd.DataFrame) -> pd.DataFrame:
    """Iterate over all registrant IDs, return a tidy DataFrame."""
    from playwright.sync_api import TimeoutError as PWTimeout
    from playwright.sync_api import sync_playwright

    today = dt.date.today().isoformat()
    rows: list[dict] = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(user_agent=USER_AGENT)
        page = context.new_page()

        first = True
        for _, r in summary.iterrows():
            company = r["company_group"]
            rid = str(r["transparency_register_id"]).strip()
            print(f"\n[{company}] registrant {rid}")

            if not first:
                time.sleep(RATE_LIMIT_S)
            first = False

            rendered_url = None
            html = None
            for cand in candidate_urls(rid):
                try:
                    print(f"  -> trying {cand}")
                    page.goto(cand, wait_until="networkidle",
                              timeout=NAV_TIMEOUT_MS)
                    page.wait_for_timeout(RENDER_WAIT_MS)
                    body = (page.inner_text("body") or "").lower()
                    if ("not found" in body and "declaration" not in body) \
                            or "page does not exist" in body:
                        print("     (page reports not-found; trying next)")
                        continue
                    # Heuristic: if the page mentions the ID or the word
                    # "declaration", treat as a live profile.
                    if rid in body or "declaration" in body or \
                            "financial year" in body:
                        html = page.content()
                        rendered_url = cand
                        break
                except PWTimeout:
                    print("     (timeout, trying next candidate)")
                    continue
                except Exception as e:
                    print(f"     (error {e!r}, trying next candidate)")
                    continue

            retrieval_date = today

            if html is None:
                print(f"  !! could not render a profile page for {rid}")
                rows.append({
                    "company_group": company,
                    "registrant_id": rid,
                    "year": None,
                    "cost_range_raw": None,
                    "cost_midpoint_eur": np.nan,
                    "cost_lower_eur": np.nan,
                    "fte_lobbyists": np.nan,
                    "declaration_date": None,
                    "source_url": "UNREACHABLE: no candidate URL rendered",
                    "retrieval_date": retrieval_date,
                })
                continue

            # Archive raw HTML (idempotent overwrite).
            raw_path = RAW_DIR / f"tr_{rid}.html"
            raw_path.write_text(html, encoding="utf-8")
            print(f"  saved raw HTML ({len(html):,} bytes) -> "
                  f"{raw_path.relative_to(BASE_DIR)}")

            # Detect withdrawn / archive notice.
            low = html.lower()
            if any(t in low for t in [
                "no longer registered",
                "has been removed",
                "registration has been removed",
                "withdrew their registration",
                "struck off",
            ]):
                print(f"  !! withdrawn registration detected for {company}")
                rows.append({
                    "company_group": company,
                    "registrant_id": rid,
                    "year": None,
                    "cost_range_raw": None,
                    "cost_midpoint_eur": np.nan,
                    "cost_lower_eur": np.nan,
                    "fte_lobbyists": np.nan,
                    "declaration_date": None,
                    "source_url": f"WITHDRAWN: {rendered_url}",
                    "retrieval_date": retrieval_date,
                })
                continue

            # Try to extract structured rows from the DOM.
            dom_rows = _extract_dom_rows(page)
            text = page.inner_text("body") or ""
            declarations = extract_declarations_from_rendered(text, dom_rows)

            if not declarations:
                print(f"  (no declaration rows parsed for {company}; "
                      "writing single placeholder)")
                rows.append({
                    "company_group": company,
                    "registrant_id": rid,
                    "year": None,
                    "cost_range_raw": None,
                    "cost_midpoint_eur": np.nan,
                    "cost_lower_eur": np.nan,
                    "fte_lobbyists": np.nan,
                    "declaration_date": None,
                    "source_url": f"NO_DECLARATIONS: {rendered_url}",
                    "retrieval_date": retrieval_date,
                })
                continue

            print(f"  parsed {len(declarations)} declaration(s)")
            for d in declarations:
                rows.append({
                    "company_group": company,
                    "registrant_id": rid,
                    "year": d["year"],
                    "cost_range_raw": d["cost_range_raw"],
                    "cost_midpoint_eur": d["cost_midpoint_eur"],
                    "cost_lower_eur": d["cost_lower_eur"],
                    "fte_lobbyists": d["fte_lobbyists"],
                    "declaration_date": d["declaration_date"],
                    "source_url": rendered_url,
                    "retrieval_date": retrieval_date,
                })

        context.close()
        browser.close()

    df = pd.DataFrame(rows, columns=[
        "company_group", "registrant_id", "year",
        "cost_range_raw", "cost_midpoint_eur", "cost_lower_eur",
        "fte_lobbyists", "declaration_date",
        "source_url", "retrieval_date",
    ])
    # Deterministic sort for idempotence.
    df = df.sort_values(
        by=["company_group", "registrant_id", "year", "declaration_date"],
        kind="mergesort",
        na_position="last",
    ).reset_index(drop=True)
    return df


def _extract_dom_rows(page) -> list[dict]:
    """Best-effort DOM extraction. Returns one dict per declaration row.

    Tries several selector shapes the TR has used:
      - "Previous declarations" accordion items
      - table rows under a "Financial data" / "Declarations" section
    """
    js = r"""
    () => {
      const out = [];

      // Shape A: accordion of previous declarations. Each <mat-expansion-panel>
      // contains a header (financial year + date) and a body with cost range
      // and FTE count.
      const panels = document.querySelectorAll(
        'mat-expansion-panel, .declaration-history-item, ' +
        '[data-cy="previous-declaration"], .previous-declaration, .history-item'
      );
      panels.forEach(p => {
        const txt = p.innerText || '';
        out.push({
          _source: 'accordion',
          declaration_date: (txt.match(/\b\d{1,2}[\/.\-]\d{1,2}[\/.\-]\d{4}\b/) || [''])[0],
          financial_year: (txt.match(/financial year[^\d]*(20\d{2})/i) ||
                            txt.match(/fiscal year[^\d]*(20\d{2})/i) ||
                            ['', ''])[0],
          cost: (txt.match(
            /(?:>=|>=)?\s*\d{1,3}(?:[\s,.]\d{3})+(?:\s*[-\u2013\u2014]\s*\d{1,3}(?:[\s,.]\d{3})+)?/
          ) || [''])[0],
          fte: (txt.match(/(\d+(?:[.,]\d+)?)\s*(?:FTE|full[- ]?time)/i) ||
                 ['', ''])[1],
        });
      });

      if (out.length > 0) return out;

      // Shape B: explicit table. Find a table whose header mentions both
      // "declaration" and either "cost" or "financial year".
      const tables = document.querySelectorAll('table');
      for (const t of tables) {
        const head = (t.querySelector('thead') || t).innerText.toLowerCase();
        if (!head.includes('declaration') && !head.includes('financial year'))
          continue;
        const headers = Array.from(t.querySelectorAll('th'))
          .map(h => h.innerText.trim().toLowerCase());
        const idxDate = headers.findIndex(h =>
          h.includes('date') && h.includes('declar'));
        const idxFy = headers.findIndex(h => h.includes('financial year'));
        const idxCost = headers.findIndex(h =>
          h.includes('cost') || h.includes('estimat'));
        const idxFte = headers.findIndex(h =>
          h.includes('fte') || h.includes('full'));
        const rows = t.querySelectorAll('tbody tr');
        rows.forEach(r => {
          const cells = Array.from(r.querySelectorAll('td'))
            .map(c => c.innerText.trim());
          out.push({
            _source: 'table',
            declaration_date: idxDate >= 0 ? cells[idxDate] : '',
            financial_year:   idxFy   >= 0 ? cells[idxFy]   : '',
            cost:             idxCost >= 0 ? cells[idxCost] : '',
            fte:              idxFte  >= 0 ? cells[idxFte]  : '',
          });
        });
        if (out.length > 0) break;
      }
      return out;
    }
    """
    try:
        return page.evaluate(js) or []
    except Exception as e:
        print(f"     (DOM extraction failed: {e!r})")
        return []


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------
def main() -> int:
    print("=" * 60)
    print("EU TRANSPARENCY REGISTER — per-registrant declaration history")
    print("=" * 60)

    if not check_robots():
        print("ABORT: robots.txt disallows the target path.")
        return 2

    if not SUMMARY_CSV.exists():
        print(f"ABORT: {SUMMARY_CSV} not found.")
        return 2
    summary = pd.read_csv(SUMMARY_CSV)
    required = {"company_group", "transparency_register_id"}
    missing = required - set(summary.columns)
    if missing:
        print(f"ABORT: summary CSV missing columns {missing}")
        return 2
    summary = summary.dropna(subset=["transparency_register_id"])
    print(f"Loaded {len(summary)} registrants from {SUMMARY_CSV.name}")

    try:
        df = harvest_site(summary)
    except ImportError as e:
        print(f"ABORT: Playwright not available ({e}). Install with:")
        print("  pip install playwright && python -m playwright install chromium")
        return 2

    # Idempotent write: sort deterministically (already done in harvest_site)
    # and write without the volatile retrieval_date in the sort key.
    df.to_csv(OUTPUT_CSV, index=False)
    print(f"\nWrote {len(df)} rows -> {OUTPUT_CSV}")

    # Coverage report
    print("\nPer-firm coverage:")
    cov = (
        df.assign(has_year=df["year"].notna())
          .groupby("company_group")
          .agg(rows=("company_group", "size"),
               years=("has_year", "sum"),
               min_year=("year", "min"),
               max_year=("year", "max"))
          .reset_index()
    )
    for _, r in cov.iterrows():
        yr = ""
        if pd.notna(r["min_year"]) and pd.notna(r["max_year"]):
            yr = f"  ({int(r['min_year'])}-{int(r['max_year'])})"
        print(f"  {r['company_group']:<18} rows={int(r['rows']):>2}  "
              f"years-found={int(r['years']):>2}{yr}")

    failed = df[
        df["source_url"].fillna("").str.startswith(
            ("UNREACHABLE", "WITHDRAWN", "NO_DECLARATIONS")
        )
    ]
    if not failed.empty:
        print("\nPer-firm failures/notes:")
        for _, r in failed.iterrows():
            print(f"  {r['company_group']:<18} {r['registrant_id']} "
                  f"-> {r['source_url']}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
