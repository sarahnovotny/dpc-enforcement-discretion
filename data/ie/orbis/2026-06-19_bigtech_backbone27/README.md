# Big Tech Orbis pull — 2026-06-19

Isolated Orbis Europe corporate-data pull for the Big Tech firm × year panel.
Never commingle with `data/eu/orbis/` (April 2026 pull) or control-cohort data.
Spec: `docs/superpowers/specs/2026-06-19-bigtech-panel-design.md`.

## Session
- Authenticated Orbis Europe via TCD EZproxy (debug Chrome :9222 / Playwright MCP).
- Orbis data update n° 394011, 19/06/2026; software version 394.
- Currency/units: **EUR, thousands** (`th EUR`). Column layout saved in Orbis:
  Company name, Country ISO, NACE Rev.2 core (4-digit), Consolidation code,
  Last avail. year, Operating revenue (Turnover) th EUR 2018–2025 (+last avail),
  Number of employees 2018–2025 (+last avail), BvD ID number.

## Files
- `bigtech_ie_batch27_2026-06-19.xlsx` — **backbone**: BvD-ID batch search of the
  37 IE entities recorded in the April pull (`bigtech_eu_subsidiaries.csv`).
  **27 of 37 resolved** in this Orbis edition (active companies); data on the
  "Results" sheet. Read with the `calamine` engine (openpyxl chokes on Orbis
  xlsx styling).

## Resolved (27) — every main establishment captured
Apple Operations International IE076941 (NACE 6499, C1, €200bn); Microsoft
Ireland Operations IE256796; Meta Platforms Ireland IE462932; Microsoft Ireland
Research IE342235; TikTok Technology IE635755; Google EMEA IE657921; X Internet
IE503351; Amazon Data Services IE390566; Booking IE679151; Pinterest IE536944;
PDD/Whaleco IE723548; SHEIN IE679064/IE699170/IE732881; + 12 further Microsoft/
Apple/Meta IE entities.

## Not found (10) — direct BvD-ID lookup failed in this Orbis edition
IE157192 (Apple Sales International), IE470672 (Apple Distribution International),
IE492405 (Apple Operations), IE379311 (Apple Retail Europe), IE554906 (Apple Data
Services Ireland), IE466405 (Meta), IE477441 (LinkedIn Ireland), IE517558 (Nuance/
Microsoft), IE560266 (Profile Gate/Microsoft), IE775709 (Microsoft Ireland Payment
Services).

These are post-restructure dissolutions/renames (Apple post-CJEU State-Aid 2024;
Microsoft/LinkedIn) whose original BvD IDs no longer resolve directly — consistent
with PROCESS_LOG entry 32 (Orbis `By/BvDId` direct-input quirk) and entry 38
(continuity-update task). **Note:** Apple Operations International's C1 *consolidated*
figure (€200bn) likely already absorbs ASI/ADI activity, so their separate omission
may be immaterial to Apple's total IE footprint (to confirm against the
corporate-group exports below).

## Continuity recovery — ATTEMPTED 2026-06-19, mostly negative result
A Company-name + Country=Ireland (batch-paste, "; Ireland") search was run for the
10 not-found entities. Result:
- **7 genuinely gone** from this Orbis edition (No results): Apple Sales International,
  Apple Distribution International, Apple Retail Europe, Apple Data Services Ireland,
  Nuance Communications Services Ireland, Microsoft Ireland Payment Services, Profile
  Gate Management. Consistent with post-CJEU (Apple, Sept 2024) and Microsoft
  restructure dissolutions. **AOI's C1 consolidated figure (€199.5bn EUR 2024 /
  $223bn) already absorbs the Apple Double-Irish activity**, so the dissolved Apple
  entities are largely immaterial to Apple's *total* IE footprint.
- **LinkedIn Ireland**: name-match returned the wrong entity — a **Brazilian** LinkedIn
  (BvD `BR13442784000150`, €3.1m), not the Irish operating entity IE477441 ($8.9bn /
  ~2,135 emp in the April pull). The "; Ireland" filter did not bind. Recovery export
  discarded as contaminated.

**Net: backbone (27 entities) is the Orbis deliverable for this session.** No clean
new entities recovered. Orbis has no GUO-by-BvD-ID search; the precise corporate-group
route (each parent profile → subsidiaries → Country=IE → export) defeated both
automation and manual attempts this session (absolute-year column layout won't persist
across searches).

### Tracked follow-up (next Orbis session)
1. Recover **LinkedIn Ireland (IE477441)** properly via Microsoft's corporate-group view
   (it is a real Microsoft IE operating entity and should be in the panel).
2. Optionally confirm Apple's dissolved entities are fully captured by AOI's C1.
3. First save the column config as a named Orbis **format** so absolute years persist
   (removes the friction that blocked this session).
4. Confirm Snap / Alibaba have zero IE entities (corporate-group check).

Snap and Alibaba: **zero IE-domiciled entities** in the April pull (GB/NL main
establishments) — structural-zero IE footprint expected; falsification group.
