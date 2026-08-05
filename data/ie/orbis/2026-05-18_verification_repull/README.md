# Independent Orbis Re-Pull — Verification (2026-05-18)

**Purpose:** Independently reproduce, from Orbis Europe, the IE-domiciled entity sets for
the dissertation's 13 Big Tech primary firms and 4 control-cohort firms, so the result
can be diffed against the previously-collected `data/ie/orbis/` (moved to
`data/ie/orbis/2026-05-04_cohort_pull/`, 2026-08-05) and `data/eu/orbis/`
files. This directory is **isolated by design** — nothing here overwrites prior pulls.

- Session: `robot_data_verification` (Claude Code, Playwright MCP attached via CDP to
  Sarah's authenticated Trinity Orbis Europe session).
- Orbis instance: `orbiseurope-r1-bvdinfo-com.elib.tcd.ie/version-20260316-5-2`
- Constraints honoured: verifiable, repeatable, exact-ID joins only; no name-similarity
  inference; no invented data; stop-and-verify before comparison.

```
verification_repull_2026-05-18/
├── README.md            # this file — method, status, findings
├── controls/            # 4 control-cohort firms
└── big_tech/            # 13 EU-designated primary firms (deferred)
```

## Validated method (reproducible)

1. **Seed** the firm's GUO/anchor by **exact BvD ID** in
   `Companies/Search/By/BvDId` (deterministic; no name matching).
2. Open that entity's profile → **Current subsidiaries** section.
3. Set depth to **10 levels** → Apply (full recursive controlled group).
4. Keep rows where **Country = IE** and **Total % > 50.00** (Orbis's own GUO
   definition is "min. path of 50.01%", confirmed on-screen).
5. Export to Excel (carries BvD IDs + financial template — the comparable artifact).

### Operational gotchas (confirmed this session)

- **Search steps accumulate.** Each firm requires "Start again" first, or prior
  steps AND-in and silently zero the result.
- **Orbis auto-injects a `Status: Active companies` step.** It can zero a *valid*
  seed; must be removed for the seed search.
- The profile "Current subsidiaries" page-text view does **not** include BvD IDs —
  those come from the Excel export.
- Orbis Europe's search builder has **no GUO-BvD-ID Boolean criterion**; the only
  entity-specific ownership step ("Ultimate Owners by name") returns the *owner
  itself*, not its subsidiaries. Hence the profile-subsidiaries route.

## Status (2026-05-18) — CONTROLS VERIFICATION COMPLETE

All 4 controls pulled, exported, downloaded to `controls/`, combined into
`controls/controls_combined.csv`, and diffed against
`data/ie/orbis/cohort_subsidiaries.csv` (moved to
`data/ie/orbis/2026-05-04_cohort_pull/cohort_subsidiaries.csv`, 2026-08-05). Full result:
`controls/DISCREPANCY_REPORT.md`.

**Headline: 0 recorded cohort entities failed to reproduce (cohort_only = 0
for all 4 firms). The independent re-pull is a strict superset of the
recorded cohort.**

| Control | Recorded seed | BvD ID | Resolves? | Cohort IE | Re-pull IE | Matched | Cohort-only |
|---|---|---|---|---|---|---|---|
| Bank of Ireland | Bank of Ireland Group plc (GUO) | `IE593672` | ✅ | 5 | 52 | 5 | **0** |
| Centric Health | Primary Slainte Limited (GUO) | `IE616838` | ✅ (via anchor `IE473446`) | 2 | 8 | 2 | **0** |
| VIEC | Newco Emera (GUO, FR parent) | `FR879579852` | ✅ | 1 | 28 | 1 | **0** |
| Vodafone Ireland | Vodafone Group plc (UK parent) | `GB01833679` | ✅ | 6 | 7 | 6 | **0** |

The large re-pull-only expansion (BOI +47, Centric +6, VIEC +27, Vodafone +1)
is a **depth/scope difference, not a contradiction**: `cohort_subsidiaries.csv`
was built from a shallower pull (principal/named subsidiaries); the
corporate-group full-tree export captures the entire controlled IE group.
The recorded cohort *undercounts* the true IE controlled group.

**Decisions in force (Sarah, 2026-05-18):** `edge_na_dir` rows
(Total% = n.a. with Direct% > 50, e.g. VIEC anchor `IE651489`,
Centric Spectrum `IE613193`) counted as controlled; verified set
deduplicated to unique BvD ID (shallowest ownership path kept).

### Centric `IE616838` discrepancy — RESOLVED (recorded ID was correct)

The earlier session recorded `IE616838` as "does not resolve / stale". This
is **superseded**: the corporate-group export seeded from anchor `IE473446`
returns GUO = `PRIMARY SLAINTE LIMITED` **with BvD ID `IE616838`** (Orbis data
update n°389006, 15/05/2026), and `IE616838` matches the cohort exact-ID join.
The original "does not resolve" was a *By/BvDId direct-search-path quirk*, not
a stale or invalid ID. No deviation stands — the recorded GUO is corroborated.

### Bank of Ireland — VERIFIED (exact match)

`IE593672` → BANK OF IRELAND GROUP PLC (IE, Bank, op-rev 5.03 bn USD 2025, 11,287 emp).
Current subsidiaries @ 10 levels, IE-domiciled, Total % > 50.00:

| Name | Country | Type | Total % |
|---|---|---|---|
| BANK OF IRELAND MORTGAGE BANK | IE | Bank | 100.00 |
| NEW IRELAND ASSURANCE CO. PLC | IE | Insurance | 100.00 |
| BANK OF IRELAND | IE | Bank | WO |
| BANK OF IRELAND NOMINEE 3 LIMITED | IE | Nominee | WO |
| LEOPARDSTOWN OFFICES MGMT CO. LTD BY GUARANTEE | IE | Nominee | WO |
| + GUO: BANK OF IRELAND GROUP PLC (IE593672) | IE | Bank | — |

- `ENTERPRISE 2000 FUND LIMITED` (IE) appears at exactly **50.00%** → correctly
  **excluded** by the strict ≥50.01% rule (independently corroborates the
  cohort_orbis_ids.csv exclusion of Enterprise 2000 Fund IE286339).
- Non-IE entities correctly outside the IE filter: Bank of Ireland (UK) plc (GB),
  N.I.I.B. Group Ltd (GB), BOI European Holdings (LU), Bank of Ireland (US),
  BOI Global Markets Stamford (US), Hilco/Vendor Funding cluster (US),
  First Rate Exchange Services Holdings (GB, 50%).
- **Conclusion:** the recorded BOI canonical set (GUO + 5 IE subs:
  IE593672, IERC000206, IE007336, IE386415, IE509085, IE087370) is reproduced
  structurally. BvD-ID-level confirmation pending the Excel export.

### Centric Health — GUO discrepancy CONFIRMED + structure verified

> **SUPERSEDED 2026-05-18** — the claim below that `IE616838` "does not
> resolve" / is "stale/incorrect for this Orbis Europe edition" was wrong;
> the recorded GUO ID is valid and matches in_both per the resolution
> recorded earlier in this README. The original failure was a `By/BvDId`
> direct-search-path quirk. Section retained as the historical investigation
> record; the *resolved* state is the canonical one. See also PROCESS_LOG
> entry 32 (2026-05-20).

- Recorded GUO `IE616838` (Primary Slainte Limited) **does not resolve** in Orbis
  Europe by BvD-ID search (0 candidates). Re-seeded from anchor `IE473446`
  (Centric Health Primary Care Limited) per Sarah's decision — **deviation logged**.
- `IE473446` resolves cleanly (Active, Orbis ID 075236952). Orbis explicitly states:
  *"The Global Ultimate Owner of this controlled subsidiary is PRIMARY SLAINTE
  LIMITED"* — so Orbis Europe **knows Primary Slainte as the GUO**, but **not under
  BvD ID `IE616838`**. → The recorded `IE616838` is stale/incorrect for this Orbis
  Europe edition; Primary Slainte's actual Orbis BvD ID still to be captured from
  the export.
- Corporate group view (GUO = Primary Slainte Limited): **22 companies in the
  group**. Visible IE hierarchy (Total %):
  Centric Health Holdings Ltd (L1, 100%) → Soursop Ltd (L2, 100%) →
  Centric Health Primary Care Ltd (L3, 100%), Eledee Ltd (L3, 100%),
  Spectrum Mental Health Ltd (L3, **69.96%**). Structurally consistent with the
  `cohort_orbis_ids.csv` Centric Health 8-IE-entity notes (incl. Spectrum at
  69.96%, the transnational DE/NL arms making up the balance to 22).
- Excel export submitted to Orbis Exports queue as
  `verify_centric_health_IE473446_corpgroup_2026-05-18` (Corporate group,
  IE473446_U). **Generating server-side; available until 01/06/2026.**

### Export mechanic (validated)

Orbis exports are **asynchronous & server-side**: `Export to Excel` → names the job
→ saved to `Companies/Exports` queue (NOT a direct browser download) → available 14
days → `Download` link on the Exports page fetches the .xlsx to Chrome's download
folder. Custom export from the Corporate group / Current subsidiaries section
carries BvD IDs + selectable columns (the comparable artifact).

### Big Tech — DEFERRED (per Sarah, 2026-05-18)

Orbis Europe does not surface the US ultimate parents (e.g. "ALPHABET INC."
returns 0 subsidiaries; the two US "ALPHABET INC." records are not in the company
table). "Alphabet" name-collides with BMW's fleet-leasing brand (incl. an Irish
DAC, IE635982) — a name-match here would be a false join. Parent-resolution
strategy for the 13 (supplied BvD IDs vs anchor entities) is a separate decision,
to be taken after controls are complete.

## Artifacts (controls/)

- `verify_bankofireland_IE593672_corpgroup_2026-05-18.xlsx`
- `verify_centric_health_IE473446_corpgroup_2026-05-18.xlsx`
- `verify_viec_FR879579852_corpgroup_2026-05-18.xlsx`
- `verify_vodafone_GB01833679_corpgroup_2026-05-18.xlsx`
- `controls_combined.csv` — unified entity/BvD/ownership table, all 4 firms
  (built by `scripts/build_controls_combined.py`)
- `DISCREPANCY_REPORT.md` — full diff vs cohort_subsidiaries.csv
  (built by `scripts/diff_controls_vs_cohort.py`)

## Next actions (resume here)

1. **Big Tech — DEFERRED** (per Sarah). Resume once the parent-resolution
   method is decided (Orbis-Europe US-parent coverage gap documented above).
2. **Open scope question — financial template.** The corporate-group custom
   export carries ownership columns only (GUO, level, BvD ID, country,
   Direct/Total %), NOT the ~140-col financial template that
   `cohort_subsidiaries.csv` holds. Entity-SET verification (the goal here) is
   complete and clean; if the dissertation needs financials for the
   newly-surfaced IE entities, a separate `Companies/List` → financial-template
   export per entity set is required (not blocking for the cohort-vs-repull
   identity verification).
3. **Open analytical question — cohort depth.** The recorded
   `cohort_subsidiaries.csv` undercounts the true IE controlled group
   (BOI 5→52, VIEC 1→28). Decide whether the dissertation cohort should adopt
   the fuller corporate-group set or retain the principal-subsidiary set;
   record the choice in PROCESS_LOG before inferential analysis.

## Recorded-cohort roster (identifiers only; added 2026-08-05)

The recorded cohort's entity list, transcribed from
`cohort_subsidiaries.csv` (excluded from the public snapshot as an Orbis
financial-template export) so the cohort census recipe survives publicly.
Identifiers and public-register names only, no Orbis data values — the same
licence class as the batch46 README's 46-ID roster. Names as captured,
double spaces included. The Centric operating entities `IE473446` and
`IE430319` are absent here by design; they arrive via the 2026-05-19 gap-fill.
The SIRO rows are the Vodafone/ESB joint venture, captured for context.

| Group (GUO) | BvD ID | Entity |
|---|---|---|
| BANK OF IRELAND GROUP PLC | `IERC000206` | BANK OF IRELAND |
| BANK OF IRELAND GROUP PLC | `IE593672` | BANK OF IRELAND GROUP PLC |
| BANK OF IRELAND GROUP PLC | `IE386415` | BANK OF IRELAND MORTGAGE BANK |
| BANK OF IRELAND GROUP PLC | `IE509085` | BANK OF IRELAND NOMINEE 3 LIMITED |
| BANK OF IRELAND GROUP PLC | `IE007336` | NEW IRELAND ASSURANCE CO. PLC |
| NEWCO EMERA | `IE651489` | VIEC HOLDINGS LIMITED |
| PRIMARY SLAINTE LIMITED | `IE616161` | CENTRIC HEALTH HOLDINGS LIMITED |
| PRIMARY SLAINTE LIMITED | `IE616838` | PRIMARY SLAINTE LIMITED |
| SIRO JV HOLDCO  LIMITED | `IE540946` | SIRO DESIGNATED ACTIVITY COMPANY |
| SIRO JV HOLDCO  LIMITED | `IE700772` | SIRO JV HOLDCO  LIMITED |
| SOURSOP LIMITED | `IE322945` | LOCUMOTION LIMITED |
| VODAFONE GROUP PLC | `IE282638` | VODAFONE ENTERPRISE GLOBAL LIMITED |
| VODAFONE GROUP PLC | `IE282637` | VODAFONE GLOBAL NETWORK LIMITED |
| VODAFONE GROUP PLC | `IE413775` | VODAFONE GROUP SERVICES IRELAND LIMITED |
| VODAFONE GROUP PLC | `IE672776` | VODAFONE INTERNATIONAL FINANCING DESIGNATED ACTIVITY COMPANY |
| VODAFONE GROUP PLC | `IE326967` | VODAFONE IRELAND LIMITED |
| VODAFONE GROUP PLC | `IE240985` | VODAFONE IRELAND RETAIL LIMITED |

## Per-firm browser recipe (validated)

1. `Companies/Search` → **Start again** (clear accumulated steps — critical).
2. `Search/By/BvDId` → paste seed BvD ID → Search → OK.
3. `Companies/List` → click the company → report `seq/0`.
4. Click TOC `Current subsidiaries` (or `Corporate group`) → loads with `sl=` token.
5. Subsidiaries: set **10 levels** → Apply. (Corporate group shows full tree by default.)
6. `Export to Excel` → name `verify_<firm>_<seed>_<section>_<date>` → Export.
7. `Companies/Exports` → wait for ready → `Download` → file lands in Chrome downloads.
8. Read .xlsx from disk; keep `Country ISO = IE` AND `Total % > 50.00`.
