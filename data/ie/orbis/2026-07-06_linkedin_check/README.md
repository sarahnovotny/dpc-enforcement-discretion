# Orbis LinkedIn entity check — 2026-07-06

**Session:** `thesis_adversarial-review`; authenticated Orbis Europe session (Sarah's TCD
library login), **edition `version-20260316-7-3`** — a newer vintage than the 2026-07-02
census pull. Driven via the repo's debug-Chrome CDP + Playwright workflow; accessibility
snapshots of the three probe steps are committed alongside this README.

**Trigger:** Sarah observed LinkedIn visible in Orbis again as "LINKEDIN TECHNOLOGY
UNLIMITED COMPANY". Question: does this recover the Microsoft footprint perimeter
(peer-review 2026-07-06 Moderate 24 — microsoft-2024's DV includes LinkedIn's €310M
decision while iv1/iv3 exclude LinkedIn's Irish footprint)?

## Findings

1. **IE477442 — LINKEDIN TECHNOLOGY UNLIMITED COMPANY: present, but a non-operating
   shell.** (`orbis_477442_report.md`) BvD ID IE477442, Orbis ID 082310196; GUO =
   MICROSOFT CORPORATION (confirms group membership); registered office 70 Sir John
   Rogerson's Quay (LinkedIn's Dublin campus); previous name "LINKEDIN TECHNOLOGY
   until 11/11/2009". **Operating revenue (2025): "No data available"; modelled
   revenue $10.0 th; employees 0**; total assets ≈ $163.5M; net income ≈ $1.13M
   (FY to 30/06/2025); unconsolidated local-registry filings (30/06/2025, 30/06/2024,
   31/12/2022, 31/12/2021, 31/12/2020). Carries nothing usable for iv1 (turnover) or
   iv3 (employment).

2. **IE477441 — LINKEDIN IRELAND UNLIMITED COMPANY: still absent from this edition.**
   (`orbis_477441_lookup.md`) Direct quick-search on the BvD ID `IE477441` returns
   "**-- no results found --**". The name-suggestion list (`orbis_linkedin_suggest.md`)
   surfaces the entity only as its **Brazilian branch record** (BR13442784000150;
   3.64m USD / 3 employees — branch-level, not the Irish company). LinkedIn Technology's
   own Brazilian branch (BR13442795000130) also appears.

3. CRO register status of both entities (from `data/ie/cro/core_absence_check_2026-07-06/`,
   same day): 477441 and 477442 both **live** ("Normal", registered 2009-11-11). The
   statutory register and Orbis still disagree about 477441.

## Consequence

- Sarah's sighting is confirmed and identified: the visible entity is the **477442
  shell**, not the operating company. "LinkedIn is back in Orbis" does **not** restore
  the entity the panel needs.
- Entry 43's finding — LinkedIn Ireland `IE477441` not recoverable from Orbis — **stands
  in the 20260316 edition as well**, now verified by direct BvD-ID lookup rather than
  census non-appearance.
- **Moderate 24's fix therefore remains the CRO accounts gap-fill**: LinkedIn Ireland
  Unlimited Company's revenue-bearing financial statements are filed at the CRO under
  company number 477441 (`iv_source = cro_gapfill` when populated). Queued with the
  next fixes batch alongside R10.
