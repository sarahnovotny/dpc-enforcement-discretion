# Big Tech Orbis pull — 2026-07-02 (entity-recovery follow-up)

Authenticated Orbis Europe follow-up pull that resolves the entity-continuity
gaps left open by the 2026-06-19 backbone (PROCESS_LOG entries 41–42, HANDOFF
"Next action 1"). Isolated directory — never commingle with `data/eu/orbis/`
(April 2026) or the 2026-06-19 backbone.

Spec: `docs/superpowers/specs/2026-06-19-bigtech-panel-design.md`.

## Session
- Authenticated Orbis Europe via TCD EZproxy, driven over a debug-Chrome CDP
  endpoint (`localhost:9222`) with Playwright (`connect_over_cdp`). Same method
  class as the 2026-05-18 verification re-pull (entry 32); this time driven from
  repo scripts rather than the Playwright MCP.
- Orbis software version 20260316-7-3 (same edition as the June backbone).
- **Named Orbis format saved this session:** `BigTech IE panel EUR 2018-2025`
  (absolute years 2018–2025, EUR at each closing date, thousands, values with
  estimates; identification + BvD ID + consolidation code). Resolves the entry-41
  "absolute-year column layout does not persist across searches" blocker — the
  layout is now a reusable saved view for future pulls.

## Files
- `bigtech_ie_batch46_2026-07-02.xlsx` — **backbone v2**: BvD-ID batch search of
  46 IE entities (the 27 June-backbone IDs + 19 newly-discovered operating/finance
  entities). Data on the **"Results" sheet**; read with the `calamine` engine
  (openpyxl chokes on Orbis xlsx styling). Currency/units **th EUR** (a parallel
  **th USD** column per year is also present — the collector selects EUR by name).
  46 rows × 30 cols.

## What this pull resolves
1. **Alphabet 0/8 → resolved.** The June backbone captured only Google's holding
   shell (Google EMEA `IE657921`, NACE 7010, `n.a.` turnover). This pull adds
   **Google Ireland Limited `IE368047`** — Alphabet's IE operating establishment,
   **€86.6bn turnover 2024 (U1 unconsolidated)** — plus Google Cloud EMEA
   `IE660412` (€8.6bn), Google Commerce `IE512080` (€2.9bn), Google Payment
   `IE598776`, Google Voice `IE459359`, Google Europe Intl Tech `IE479109`.
2. **LinkedIn `IE477441` — CONFIRMED GONE from this Orbis edition.** Direct BvD-ID
   quick-search returns "no results found"; the April-pull LinkedIn Ireland
   Unlimited Company (`IE477441`, ~$8.9bn / 2,135 emp) does not resolve. The name
   "LinkedIn Ireland Unlimited Company" now resolves only to a **Brazilian** entity
   (`BR13442784000150`, name collision). Only **LinkedIn Technology `IE477442`**
   (in the backbone; €16m, minor) survives under the LinkedIn name in IE. The
   operating LinkedIn revenue is **not separately recoverable** in this edition
   (post-Microsoft-restructure rename/dissolution). Microsoft's IE footprint rests
   on Microsoft Ireland Operations `IE256796` (€74.6bn) + Research `IE342235`
   (€58.8bn) + Investments `IE686775` (€21.7bn) + others — not LinkedIn-dependent.
3. **Snap and Alibaba — CONFIRMED zero IE entities** (falsification group, Ctl5).
   Name+brand sweep (`Snap`, `Snapchat`, `Alibaba`, `AliExpress`, `Aliyun` +
   `Ireland`) returns no Snap/Alibaba-group IE operating entity — only unrelated
   name collisions (Snap-on tools, Snap Print franchises). Structural-zero
   footprint expected: Snap's main establishment is GB, Alibaba's is NL.

## The 19 newly-added entities (supplementary parent map)
All hand-verified as subsidiaries of a designated parent by company name; each is
added to the collector's supplementary parent map (`collect_bigtech_orbis.py`),
fail-loud preserved.

| Parent | New entities |
|--------|--------------|
| alphabet | Google Ireland `IE368047`, Google Cloud EMEA `IE660412`, Google Commerce `IE512080`, Google Payment `IE598776`, Google Voice `IE459359`, Google Europe Intl Tech `IE479109` |
| microsoft | MS Investments `IE686775`, MS Payments `IE499865` |
| meta | Meta Platforms Technologies `IE550858`, WhatsApp Ireland `IE607470`, Facebook Intl Services `IE624986`, Facebook Intl Treasury `IE628410` |
| amazon | Amazon Support Services `IE413291`, Amazon Dev Centre `IE566018`, Amazon Kuiper `IE720809`, Amazon MCS `IE719090` |
| booking | Booking Fin Svcs Intl `IE674204`, Priceline Booking `IE417690` |
| pinterest | Pinterest Europe Holding `IE675607` |

## Deliberately EXCLUDED (documented, not silently dropped)
- **Amazon EU S.à r.l. `IE909967` (~€73bn) and AWS EMEA S.à r.l. `IE908705`
  (~€17.7bn)** surfaced in the name sweep with Irish addresses but are **Luxembourg
  legal-form S.à r.l. entities** operating through Irish establishments, not
  IE-domiciled companies. Excluded from the IE-domiciled census (they are the LU
  routing layer; Amazon's GDPR main establishment is Amazon LU — falsification
  group). Recorded here so the exclusion is auditable.
- Dissolved / holding shells with no turnover were kept if they resolved (they
  contribute NaN to the sum-all, never a false 0).

## Composition note (flagged for supervisor review)
This pull expands the IE-entity census from **27 → 46**. Per spec §6, `iv1_ie_receipts`
= "sum across all IE entities", so a fuller census is what the design requires; the
27-entity backbone was lossy discovery (entry 38, "coverage discovery vs coverage
existence"). The expansion materially changes several firms' IV1 — **Alphabet most
of all (0 → €86.6bn 2024)**. Consolidation codes are captured; Apple `IE076941` C1
(€199.5bn) remains the flagged double-count candidate for the C1-dedup robustness
pass. Per-firm before/after IV1 is tabulated in PROCESS_LOG entry 43.

## The 46-ID roster (query recipe for the REPRODUCE §2.2 batch search)

The complete BvD-ID list behind `bigtech_ie_batch46_2026-07-02.xlsx`, recorded here so
the pull is repeatable by hand without the export itself. Identifiers only, no Orbis
data values: an Irish BvD ID is "IE" + the public CRO company number, entity names are
public-register facts, and the parent attribution is this census's own construction
(Orbis GUO map for the 27 June-backbone entities, entry 42; hand-verified by name for
the 19 additions above). Names as captured, including double spaces.

| Parent | BvD ID | Entity |
|--------|--------|--------|
| alphabet | `IE660412` | GOOGLE CLOUD EMEA LIMITED |
| alphabet | `IE512080` | GOOGLE COMMERCE LIMITED |
| alphabet | `IE479109` | GOOGLE EUROPE INTERNATIONAL TECHNOLOGY UNLIMITED COMPANY |
| alphabet | `IE657921` | GOOGLE EUROPE, MIDDLE EAST AND AFRICA UNLIMITED COMPANY |
| alphabet | `IE368047` | GOOGLE IRELAND LIMITED |
| alphabet | `IE598776` | GOOGLE PAYMENT IRELAND LIMITED |
| alphabet | `IE459359` | GOOGLE VOICE LIMITED |
| amazon | `IE390566` | AMAZON DATA SERVICES IRELAND LIMITED |
| amazon | `IE566018` | AMAZON DEVELOPMENT CENTRE IRELAND LIMITED |
| amazon | `IE413291` | AMAZON IRELAND SUPPORT SERVICES LIMITED |
| amazon | `IE720809` | AMAZON KUIPER IRELAND LIMITED |
| amazon | `IE719090` | AMAZON MCS IRELAND LIMITED |
| apple | `IE076941` | APPLE OPERATIONS INTERNATIONAL LIMITED |
| apple | `IE349587` | IC MASK DESIGN LIMITED |
| booking | `IE674204` | BOOKING HOLDINGS FINANCIAL SERVICES INTERNATIONAL LIMITED |
| booking | `IE679151` | BOOKING HOLDINGS FINANCIAL SERVICES LIMITED |
| booking | `IE417690` | PRICELINE BOOKING (IRELAND) LIMITED |
| bytedance | `IE635755` | TIKTOK TECHNOLOGY LIMITED |
| meta | `IE514292` | EDGE NETWORK SERVICES LIMITED |
| meta | `IE514293` | FACEBOOK INTERNATIONAL OPERATIONS LIMITED |
| meta | `IE624986` | FACEBOOK INTERNATIONAL SERVICES LIMITED |
| meta | `IE628410` | FACEBOOK INTERNATIONAL TREASURY OPERATIONS LIMITED |
| meta | `IE496091` | FACEBOOK PAYMENTS INTERNATIONAL LIMITED |
| meta | `IE557925` | FCL TECH LIMITED |
| meta | `IE462932` | META PLATFORMS IRELAND LIMITED |
| meta | `IE550858` | META PLATFORMS TECHNOLOGIES IRELAND LIMITED |
| meta | `IE553841` | RUNWAYS INFORMATION SERVICES LIMITED |
| meta | `IE607470` | WHATSAPP IRELAND LIMITED |
| microsoft | `IE477442` | LINKEDIN TECHNOLOGY UNLIMITED COMPANY |
| microsoft | `IE348351` | MICROSOFT GLOBAL FINANCE UNLIMITED COMPANY |
| microsoft | `IE568018` | MICROSOFT IRELAND ENERGY LIMITED |
| microsoft | `IE686775` | MICROSOFT IRELAND INVESTMENTS  UNLIMITED COMPANY |
| microsoft | `IE256796` | MICROSOFT IRELAND OPERATIONS LIMITED |
| microsoft | `IE342235` | MICROSOFT IRELAND RESEARCH UNLIMITED COMPANY |
| microsoft | `IE499865` | MICROSOFT PAYMENTS UNLIMITED COMPANY |
| microsoft | `IE626960` | MICROSOFT RL UNLIMITED COMPANY |
| microsoft | `IE348353` | MICROSOFT ROUND ISLAND ONE UNLIMITED COMPANY |
| microsoft | `IE348350` | MICROSOFT ROUND ISLAND THREE LIMITED |
| microsoft | `IE290284` | TELEKINESYS RESEARCH LIMITED |
| pdd | `IE723548` | WHALECO TECHNOLOGY LIMITED |
| pinterest | `IE675607` | PINTEREST EUROPE HOLDING UNLIMITED COMPANY |
| pinterest | `IE536944` | PINTEREST EUROPE LIMITED |
| roadget | `IE699170` | INFINITE FASHION ECOMMERCE LIMITED |
| roadget | `IE679064` | INFINITE STYLES ECOMMERCE CO., LIMITED |
| roadget | `IE732881` | INFINITE STYLES SERVICES CO.,  LIMITED |
| xcorp | `IE503351` | X INTERNET UNLIMITED COMPANY |
