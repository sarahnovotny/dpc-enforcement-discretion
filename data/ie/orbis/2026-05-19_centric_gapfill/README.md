# Isolated Centric gap-fill (collected 2026-05-20)

Financials for the Centric IE operating entities absent from the user's
manual pull `data/ie/orbis/cohort_subsidiaries.csv` (moved to
`data/ie/orbis/2026-05-04_cohort_pull/cohort_subsidiaries.csv`, 2026-08-05). Targets:

| BvD | Name | Why we want it |
|---|---|---|
| `IE603980` | Soursop Limited | L2 intermediate, in cohort 8-entity standalone-sum rule |
| `IE473446` | Centric Health Primary Care Limited | L3 operating entity / DPC 2023 fine recipient |
| `IE430319` | Primacare Health Professionals Limited | L4 operating clinic network |
| `IE722859` | Carepath Connect DAC | L4 — light-touch (try) |
| `IE658202` | Eledee Limited | L3 — light-touch (try) |
| `IE613193` | Spectrum Mental Health Limited | L3, 69.96% — light-touch (try) |

**Isolation rule:** this directory NEVER overwrites or commingles with
`data/ie/orbis/` (the manual pull; now `data/ie/orbis/2026-05-04_cohort_pull/`,
2026-08-05). The assembler `scripts/assemble_ie_control_panel.py`
reads that pull as primary and this file ONLY for cells absent
there, tagging each gap-filled cell `iv_source = gapfill_2026-05-19`.

**Method:** Orbis Europe via Playwright MCP attached to a TCD-SSO-authenticated
debug Chrome (CDP :9222). Seed each BvD via Search/By/BvDId, open the
profile, capture turnover (`th USD`) and employees per year 2018–2025.
Entities returning no full-profile data remain absent → recorded as a
documented coverage limitation (not imputed).

**Output:** `centric_financials.csv` with tidy schema:
`bvd_id,year,turnover_th_usd,employees`. One row per (bvd, year) with at
least one non-`n.a.` value; omit n.a. years entirely.

## Collection result (2026-05-20)

Of the 6 targets:

- **`IE473446` Centric Health Primary Care Limited** — full Orbis profile
  but financial history ends FY 30/06/2018. FY 2018 captured
  (turnover 27,726,283 th USD; 222 employees). FY 2017 captured for
  provenance (pre-panel-window).
- **`IE430319` Primacare Health Professionals Limited** — full Orbis profile
  with same FY 30/06/2018 cutoff. FY 2018 captured (turnover 7,883,758
  th USD; 72 employees). FY 2017 18-month captured for provenance.
- **`IE603980` Soursop Limited** — full Orbis profile; pure holding entity
  with `n.a.` turnover and `n.a.` employees in every reported year.
  Correctly omitted from the tidy CSV (no non-`n.a.` cells in window).
- **`IE722859` Carepath Connect DAC** — not in Orbis (no full profile).
  Confirmed as light-touch; documented coverage limitation.
- **`IE658202` Eledee Limited** — not in Orbis. Confirmed light-touch.
- **`IE613193` Spectrum Mental Health Limited** — not in Orbis. Confirmed
  light-touch (and 69.96% direct, n.a. total per the verification re-pull).

**Panel-window impact:** the gap-fill supplies turnover + employees for
**2018 only** for the two operating entities Centric Health Primary Care
and Primacare. Years 2019–2025 remain `n.a.` (entities switched to
abridged-accounts filing post-2018 under the Companies Act 2014
small/micro-company exemption — a genuine coverage gap, recorded as such
in the methodology chapter; not imputed). The Centric standalone-sum IV1
for 2018 now becomes ≈ 35.6m th USD (Locumotion + Centric Health Primary
Care + Primacare), with IV3 ≈ 305 employees; earlier years remain sparse.
