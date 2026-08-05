> **Draft 1 — superseded as thesis text by `draft/thesis.md`
> (2026-07-08).** Retained as protocol documentation and appendix
> source. Numbers here may be stale; the thesis and its
> `draft/thesis_numbers.md` sidecar are authoritative.

# Chapter B — Data and Analysis Protocol

> Draft 1 (2026-05-20). Skeleton depth; iterative. See
> `docs/superpowers/specs/2026-05-20-thesis-draft-1-design.md` for scope.

## 1. Variables and sources

The design uses three inferential DPC-enforcement-intensity DVs (enforcement
count, fine value, processing time), one robustness DV (DV2_draft), a
descriptive complaint-conversion measure (DV4, retained outside the inferential
design — see below and §6), six IE-footprint and lobbying IVs, and six controls.
The table summarises role, operationalisation, and source; §2 walks each source
and §3 documents per-firm aggregation rules. All DV sources are public: the DPC's
16 June 2026 refusal of the Freedom of Information request (§2) means the entire
dependent-variable layer is reconstructed from the GDPR Enforcement Tracker, the
DPC's own published decisions database, and the EDPB's binding-decision and
one-stop-shop registers.

| Role | Variable | Operationalisation | Source |
|---|---|---|---|
| DV1 | Enforcement count | DPC decisions naming firm as controller (incl. OSS cross-border) | Enforcement Tracker × DPC decisions census-reconciled (`data/ie/dpc_decisions/dpc_decisions_census.csv`; PROCESS_LOG entries 53, 55) |
| DV2 | Enforcement € | Total fines per firm-year | Enforcement Tracker × DPC decisions census-reconciled (final fine per decision; same census artifact) |
| DV3 | Processing time | Days from inquiry commencement to decision (primary); complaint receipt to decision where disclosed (overlay) | DPC decisions database + EDPB OSS register (inquiry-open + decision dates); complaint/incident dates where disclosed in the decision or EDPB text |
| DV4 | Conversion ratio (descriptive only) | Enforcement count ÷ complaints received | No public per-controller complaint denominator exists; dropped from the inferential design and retained descriptively only — see §6 |
| IV1 | IE receipts | Turnover of IE-domiciled entity | CRO annual returns / Orbis |
| IV2 | IE receipts / IE GNI* | Relative footprint (primary; multinational-distortion-stripped denominator) | CRO + CSO modified GNI* |
| IV2_gdp | IE receipts / IE GDP | Relative footprint (robustness; headline-economy denominator) | CRO + CSO headline GDP |
| IV3 | IE employment | Avg. employees per CRO filing | CRO / Orbis |
| IV4 | Lobbying activity | Count of returns filed by firm per period | lobbying.ie |
| IV5 | Lobbying reach | Distinct senior Designated Public Officials (Ministers, Secretaries-General, special advisors) named in returns | lobbying.ie |
| IV6 | EU lobbying spend (robustness) | EU TR midpoint per firm-year | LobbyFacts (carry-over from EU-27 design) |
| Ctl1 | Global firm size | Global revenue (USD) | Orbis (carry-over) |
| Ctl2 | DPC capacity | Annual budget (€) + headcount | DPC annual reports / EDPB |
| Ctl3 | OSS share | % of firm-year DPC cases that are cross-border one-stop-shop | EDPB OSS register |
| Ctl4 | Year FE | 2018–2025 dummies | — |
| Ctl5 | DPC LSA assignment | =1 if firm's EU main establishment is in IE; =0 otherwise (constant within firm; varies cross-firm) | EDPB OSS register / firm corporate filings |
| Ctl6 | EDPB Article 65 flag | =1 for firm-year decisions where the final fine resulted from an EDPB binding decision under Article 65; supports the DV2_draft robustness DV | EDPB Article 65 binding decisions (published) cross-referenced with Enforcement Tracker |

A robustness measure, **DV2_draft**, captures the DPC's draft fine amount
before any EDPB or Article 60 cooperation-procedure adjustment. Where
Ctl6 = 1, DV2_draft is derived from the DPC draft amount documented in the
published EDPB Article 65 binding decision; it is left unpopulated
(not backfilled with DV2) elsewhere. **[Corrected 2026-07-07, PROCESS_LOG
entry 55: an earlier version of this paragraph stated "elsewhere DV2_draft
equals DV2" and described DV2_draft as run through the H1 / H2 test grid
alongside DV2 — neither matches the executed design.]** DV2_draft is
populated for exactly three Big Tech firm-years, all Meta (2021–2023), the
only cases where a published Article 65 binding decision documents both a
draft and a final amount; it is reported as a **descriptive table only**
(entry-50 decision 3), not estimated through the PPML / OLS / negative-
binomial grid that DV1 and DV2 receive. Quiet Article 60 cooperation-
procedure revisions — draft fines amended through relevant-and-reasoned
objections without escalation to Article 65 — are not published; the DPC
FOI request that would have extended DV2_draft's coverage was refused
(§2), so DV2_draft does not reach them. See PROCESS_LOG entry 55 for the
full reconciliation of this and every other promised robustness item
against what was executed.

**Dual denominator for IV2: modified GNI\* primary, headline GDP robustness.**
Headline Irish GDP is inflated by intellectual-property asset relocations
and aircraft-leasing balance-sheet effects to the point of statistical
incomparability across years (the 2015 26 per cent discontinuity — the
"leprechaun economics" episode — is the canonical case). Modified GNI\*
(GNI-star) is the CSO's adjusted national-income measure that strips this
multinational-distortion component and is the standard denominator for
macro-economic analyses of the IE case. The dissertation is, however, a
firm-level study of regulatory discretion in which the multinational
receipts are themselves the subject: stripping the IP-relocation component
from the denominator risks circularity with the H1 capture reading, because
the removed component is part of what the IE state nominally regulates.
IV2 is therefore reported with both denominators side-by-side.
**IV2 (primary)** uses modified GNI\* — the more measurement-stable series,
especially for within-firm identification in the firm-FE specification.
**IV2_gdp (robustness)** uses headline IE GDP — the substantively-headline
series for the cross-firm pooled-spec interpretation. Convergence across
denominators is reported as robust evidence for the H1 / H2 reading;
divergence is itself a finding about where in the IE economy the gradient
lives. The Stage 3 robustness ladder (§5) carries IV2_gdp alongside IV2
across all three specifications.

**Currency held as-found.** IV1 is carried in its native Orbis unit
(`th USD` in `data/ie/orbis/cohort_subsidiaries.csv`) with per-cell
`iv1_ccy` provenance; DV2 fines are carried in source currency with
`dv2_fine_ccy`. DPC fines are recorded in euro in the DPC decisions database,
which fixes the DV2 currency basis; common-currency conversion of IV1 against
that basis is deferred until the panel-assembly stage, and no silent USD↔EUR
conversion enters the data layer in the interim (decision 2026-05-19,
control-cohort spec §6).

## 2. Data collection

Nine sources feed the panel; each is described in one paragraph below.

### GDPR Enforcement Tracker (DV1, DV2)

The Enforcement Tracker (enforcementtracker.com, maintained by CMS Hasche
Sigle) is a crowd-curated register of EU GDPR enforcement actions. Rows are
filtered to Ireland-DPC decisions and matched to firms by an explicit
controller-name alias map. The tracker is a *secondary* source. **[Updated
2026-07-07, PROCESS_LOG entries 53/55, Major 7's prose half]** The
cross-check against the DPC's own published decisions database
(dataprotection.ie/en/dpc-guidance/decisions) is no longer an informal
comparison: it is a hand-curated, independently enumerated, fully-cited
census of every concluded DPC decision naming any of the seventeen
panel/cohort firms as controller, 2018–2025
(`data/ie/dpc_decisions/dpc_decisions_census.csv`), reconciled against the
tracker row by row. DV1 and DV2 are therefore **tracker × census-reconciled**,
not tracker-only-with-a-spot-check; the census is the official register that
the DPC itself pointed to in its FOI response (§ DPC FOI below), consolidated
into one verifiable artifact. Where a firm has no DPC fine in a panel year,
that firm-year carries an explicit zero, not a null.

### DPC decisions database (DV1, DV2, DV3, DV2_draft)

The DPC's published decisions database (dataprotection.ie/en/dpc-guidance/decisions)
is a searchable listing of decisions issued by the Commission against named
data controllers, with full-text summaries recording fines imposed, the
status of investigations, and the corrective powers exercised. Together
with the DPC's annual reports and the EDPB Article 60/65 one-stop-shop
register, it was reconciled against the crowd-maintained Enforcement
Tracker into the `dpc_decisions_census.csv` artifact (27 concluded
decisions; the search covered all seventeen sample firms, of which eight
appear as controllers; every row cited with a source URL and verbatim
quote) for DV1 (enforcement count) and DV2 (fine value); it separately supplies
inquiry-commencement and decision dates for DV3. Together with the DPC's
annual reports (which summarise decisions taken under the Article 60 and
Article 65 mechanisms), it is the public substitute for the refused FOI
request.

### EDPB OSS register (DV3 dates)

The European Data Protection Board's one-stop-shop register publishes
decision dates and, for many cases, inquiry-commencement dates for
cross-border cases adjudicated under GDPR Article 60. With the DPC decisions
database it supplies both endpoints of the redefined DV3 (processing time =
decision date − inquiry-commencement date) for cross-border OSS cases. The
complaint-receipt date — the original left endpoint — is not in any public
register; where a decision or EDPB document discloses the underlying
complaint or incident date, it is recorded as a complaint→decision overlay
(§3, §5), but the primary DV3 measure is inquiry duration.

### DPC FOI — refused (16 June 2026)

A Freedom of Information request was sent to the DPC on 2026-05-18 covering
seventeen named controllers (thirteen primary-sample plus four cohort) for
2018–2025, seeking aggregate complaint-handling statistics (complaint counts
and dates, disposition counts, OSS/LSA status, and Article 60/65 draft-fine
records). The DPC refused the request in full on 16 June 2026 (Our Ref
FOI-2026-28). The refusal was not made on administrative-burden or
personal-data grounds but on a jurisdictional ground: under Schedule 1,
Part 1(f) of the Freedom of Information Act 2014, the DPC and its officers
are excluded from the Act except in respect of records concerning the DPC's
own *general administration*, and complaint-handling statistics are not
general-administration records. The DPC cited the settled Office of the
Information Commissioner decision *Ms X and Data Protection Commissioner*
(OIC-148534-B8S7P2). The exclusion is statutory, not a discretionary refusal
the Commission could waive or that an appeal could overturn, so no internal
review or OIC appeal was pursued. The dependent-variable layer is
accordingly reconstructed entirely from the public sources above; the
consequences for DV3, DV4, and DV2_draft are recorded in §5 and §6, and the
refusal itself — that the DPC sits outside the State's principal transparency
statute for its enforcement records — is taken up as a substantive point on
one-stop-shop accountability in the discussion chapter.

### EDPB Article 65 binding decisions (Ctl6 + DV2_draft)

Article 65 binding decisions are published as standalone documents on the
EDPB website and are cross-referenced with the Enforcement Tracker to
identify firm-years in which the final fine reflects EDPB-imposed
adjustments rather than the DPC's unconstrained draft. The DPC's draft
fine amount, where the binding decision documents it, feeds Ctl6 and
DV2_draft for the IE-LSA subset.

### CRO / Orbis (IV1, IV3)

Companies Registration Office annual returns provide turnover and employee
counts per IE-domiciled legal entity. Orbis (Bureau van Dijk) aggregates
the CRO filings and provides the corporate-group view used to identify the
canonical IE-entity set per firm. Per-firm IV aggregation rules were locked
on 2026-05-11: consolidated accounts for the BOI and VIEC cohort rows
(parent files consolidated accounts in IE); standalone sum across IE-
domiciled entities for the Centric Health and Vodafone Ireland rows
(parents file consolidated accounts outside the IE perimeter). An
independent Orbis re-pull on 2026-05-18 verified all four control-cohort
firms with zero cohort-only mismatches (PROCESS_LOG entry 32). The Big
Tech panel is being built by the same per-parent corporate-group export
method, prioritising the six parents with current zero IE-entity coverage
in Orbis quick-search (see §4).

### lobbying.ie (IV4, IV5)

The Standards in Public Office Commission's lobbying register provides
per-firm returns and the named Designated Public Officials (Ministers,
Secretaries-General, special advisors) approached in each return. IV4 is
the count of returns filed per firm per panel year; IV5 is the count of
distinct senior DPOs named across a firm's returns. A unified collection
covering the thirteen Big Tech firms and the four cohort firms is pending
and will be implemented as a single scripted pass for method consistency. If this data proves incomplete or onerous, these IVs may be dropped.

### EU Transparency Register / LobbyFacts (IV6, robustness)

The EU Transparency Register publishes registrants' declared annual
lobbying spend in EUR; LobbyFacts.eu provides a snapshotted history of
those declarations going back to 2012. IV6 is the per-firm-year midpoint
of the declared spend band, carried over from the prior EU-27 design as a
robustness check. The IE cohort firms are not expected to appear (they are
IE-domiciled private firms, not EU-level registrants); IV6 is reported as
zero with a checked-not-found provenance note for cohort firms. If this data proves incomplete or onerous, these IVs may be dropped.

### DPC annual reports + EDPB (Ctl2 capacity)

The DPC publishes an annual report each spring covering the prior calendar
year, including agency budget and staff headcount. Where the DPC report is
silent on a given year, the EDPB's pan-DPA reports cross-fill. Ctl2 is the
per-year DPC operating budget (€) and total headcount.

### CSO modified GNI\* and headline GDP (IV2 / IV2_gdp denominators)

The CSO publishes both the modified GNI\* series and the headline GDP
series annually in the National Income and Expenditure release. Both
annual series are downloaded and added to `data/ie/cso/`; IV2
(GNI\*-denominated) and IV2_gdp (GDP-denominated) are computed in parallel
per §1. Computation is held pending until the IV1 currency basis is set
(see §1 currency-held-as-found).

## 3. Control-cohort panel: composition, verification, currency, follow-up

The comparison cohort comprises four IE-domiciled non-Big-Tech controllers
selected by rule from the GDPR Enforcement Tracker (Chapter A §3). The
canonical IE-entity sets, GUO BvD identifiers, and recorded DPC fines are
summarised below; entity-level provenance is held in
`data/ie/manual/cohort_orbis_ids.csv` and `data/ie/orbis/cohort_subsidiaries.csv`.

| Firm | Operating / anchor entity | GUO BvD | Recorded DPC fines |
|---|---|---|---|
| Bank of Ireland | Bank of Ireland Group plc `IE593672` | `IE593672` (IE) | €1,213,000 — 2 fines, 2022 & 2023 |
| Centric Health | Centric Health Primary Care Ltd `IE473446` | `IE616838` Primary Slainte (IE) | €460,000 — 1 fine, 2023 |
| VIEC | VIEC Holdings Ltd `IE651489` | `FR879579852` Newco Emera (FR) | €100,000 — 1 fine, 2022 |
| Vodafone Ireland | Vodafone Ireland Ltd `IE326967` | `GB01833679` Vodafone Group plc (GB) | €1,400 — 1 fine, 2021 |

**Verification.** Investigator made a manual extraction from Orbis and programmatically derived a second list of subsidiaries from the four corporate-group views
via an authenticated Orbis Europe connection on 2026-05-18 (PROCESS_LOG
entry 32). Four per-firm `.xlsx` exports, a `controls_combined.csv`, and a
`DISCREPANCY_REPORT.md` were written to `data/verification_repull_2026-05-18/controls/`.
The re-pull returned 0 cohort_only mismatches across all four firms —
i.e., every IE-domiciled entity in the recorded cohort was reproduced in
the re-pull, which is a strict superset of the recorded cohort. Two
verification rules were locked in the process: edge `n.a.` direction is
retained as controlled (dropping it would lose the VIEC anchor entity);
and deduplication is to unique BvD identifier, not to legal-name string.

**Per-firm IV1 / IV3 aggregation rules.** Locked 2026-05-11. BOI uses the
`IE593672` C2 consolidated account series, which already aggregates the
entire controlled group regardless of the count of constituent entities.
VIEC uses the `IE651489` C1 consolidated series, which is entirely
IE-domiciled. Vodafone Ireland uses a standalone sum across its six IE
entities; SPV and financing entities carry `n.a.` employees by
construction, recorded as such rather than imputed. Centric Health uses a
standalone sum across the IE-domiciled operating entities to avoid
contaminating the IE-receipts measure with the parent group's eleven
DE-domiciled MVZ subsidiaries and one NL holding. The manual Orbis pull
lacked three Centric entities (Soursop, Centric Health Primary Care
`IE473446`, Primacare `IE430319`); an isolated Centric-only gap-fill pull
on 2026-05-20 captured FY2018 for IE473446 (turnover 27,726,283 th USD;
222 employees) and IE430319 (turnover 7,883,758 th USD; 72 employees) into
`data/ie/orbis_gapfill_2026-05-19/` with `iv_source = gapfill_2026-05-19`
per-cell provenance, while years 2019–2025 remain a documented
abridged-accounts coverage gap recorded as `n.a.` and not imputed. Soursop
was confirmed as a pure holding entity (omitted); three further light-touch
entities are confirmed not in Orbis at all (documented as coverage limit).

**Currency.** The cohort panel inherits the currency-held-as-found rule
documented in §1: IV1 cells are carried in `th USD`, DV2 fines in source
currency, with `iv1_ccy` and `dv2_fine_ccy` provenance per cell. 

**Primary-source DV2 verification follow-up.** The five recorded cohort
fines will be cross-checked against the DPC's own published decisions,
annual reports, and press releases as a cheap, high-value follow-up that
shifts DV2 off a single secondary source: BOI 2022-04-05 (€463,000) and
2023-02-27 (€750,000, "Bank of Ireland 365"); Centric Health 2023-01-23
(€460,000); Vodafone Ireland 2021-09-07 (€1,400); and VIEC 2022-12-22
(€100,000). Centric €460k is already partially primary-sourced via
Centric Health's own published statement (centrichealth.ie/health-wellness-blog/dpc-inquiry-update),
archived 2026-05-11 to `data/web_artifacts/`; the same statement reveals a
December 2019 ransomware incident at acquired Primacare GP practices as
the underlying basis for the fine, fixing a complaint→decision overlay of
approximately 37 months as a publicly verifiable anchor independent of any
DPC cooperation. The remaining four fines are cross-checked against the DPC
decisions database and the DPC's published press releases.

## 4. Big Tech panel: coverage discovery and LSA partition

**Coverage discovery vs. coverage existence.** The April 2026 manual
corporate-tree pull (`data/eu/orbis/bigtech_eu_subsidiaries.csv`)
identified thirty-seven IE-domiciled subsidiaries across all thirteen
Big Tech parents, with at least one IE entity for each. A current Orbis
quick-search, by contrast, surfaces only fifteen of those thirty-seven
BvD identifiers: six parents — Alphabet, Booking Holdings, ByteDance,
X Corp, PDD / Temu, and Roadget / SHEIN — return zero IE subsidiaries by
quick-search alone, and Apple returns only one of seven (IC Mask Design;
the three Double-Irish entities Apple Operations International, Apple
Distribution International, and Apple Sales International are absent from
the quick-search index). The quick-search shortfall is a discovery-method
artefact, not a substantive loss of IE footprint: the corporate-group
export method (which produced the April pull and was validated on the
four control firms in PROCESS_LOG entry 32 with zero cohort-only
mismatches) reaches the entities the quick-search index excludes. The
dissertation's data layer uses corporate-group export, not quick-search.

The driver of the quick-search shortfall is the cluster of recent
corporate-structure events: the Apple State Aid CJEU ruling of September
2024 triggered an IE-entity restructure; ByteDance restructured its
European corporate map in 2023; X Corp evolved through the post-Musk
acquisition; PDD and SHEIN restructured their IE platform entities as
their European platform businesses scaled. The substantive task surfaced
by the shortfall is therefore an entity-continuity update — which IE
entities have been dissolved, renamed, or successor-traced since April
2026 — and is part of the dissertation's entity-continuity story
(Chapter A §3 unit aggregation), not a question of whether IE entities
exist.

**Resolution method.** The Big Tech panel is built using the same
per-parent corporate-group export methodology that was validated on the
four control firms (PROCESS_LOG entry 32, 0 cohort_only mismatches). For
each of the thirteen parents, the corporate-group view is pulled from the
parent's Orbis Europe profile with the same column set as the cohort
exports and Yearly history 2017–2026. Outputs are saved per-parent to
`data/eu/orbis/bigtech_company_books/`. The priority order is the six
zero-coverage parents first, then Apple, then Microsoft and Meta (which
are already well-covered in the April 2026 quick-search and serve as
controls on the method).

**LSA partition.** The `dpc_lsa_flag` (Ctl5) tags nine of the thirteen
firms as IE-LSA: Alphabet, Apple, ByteDance, Meta, Microsoft, X Corp,
Pinterest, PDD, and Roadget. The remaining four (Amazon, Booking Holdings,
Snap, Alibaba) carry `dpc_lsa_flag` = 0. The flag enters the inferential
pooled spec as a control and partitions the firm-FE inferential sample as
set out in Chapter A §2 and §3. LSA assignment sources from the EDPB OSS
register and from each firm's corporate filings on EEA main establishment
(§1, Ctl5 source line), not from Orbis. A firm's Lead Supervisory Authority
under GDPR Article 56 turns on its declared EEA main establishment, not on
the count or composition of its IE-domiciled subsidiaries returning in
Orbis on a given day; the quick-search shortfall above therefore does not
affect the partition, and the nine IE-LSA firms named in Chapter A §1
retain their assignment regardless of whether quick-search surfaces their
IE entities.

**Status.** The Big Tech panel build was in-progress at the time of Draft 1
and does not block this draft: the analysis chapter is the protocol, not
the results, and no inferential output depends on a complete Big Tech
panel for Draft 1. **Update (PROCESS_LOG entry 42):** Phase A is now built —
`data/ie/processed/bigtech_panel.csv` (104 firm-years, EUR, schema-compatible
with the control-cohort panel) from a 27-entity Orbis backbone. Two layers
are deferred to a future authenticated-session pull and carried as NaN, not
zero: lobbying IV4/IV5 (the lobbying.ie register is not externally scriptable)
and the imputed euro routed/local split (pending control-panel EUR
reconciliation). Coverage gaps (Google's operating entity and LinkedIn Ireland
`IE477441` not yet captured) are logged follow-ups, not protocol limitations.
Draft 2 will report panel completion once those follow-ups land.

## 5. Analysis protocol

The analysis proceeds in three stages — descriptive, inferential, and
robustness — preceded by a panel-assembly stage (Stage 0) that gates the
inferential reading on data availability. Draft 1 fixes the protocol;
results are populated by a later draft once the Big Tech panel build
completes and the public-source DV population (Enforcement Tracker × DPC
decisions database) is done.

**Stage 0 — Panel assembly.** The control-cohort panel is built and
validated (32 rows × 24 columns; assembler idempotent
and read-only on `data/ie/orbis/`; PROCESS_LOG entry 31). The Big Tech
panel is pending per-parent corporate-group exports (§4). The IV4 / IV5
lobbying-activity columns are pending unified lobbying.ie collection
across the 17 firms. IV2 and IV2_gdp are pending the CSO downloads
(modified GNI\* and headline GDP) and the currency-basis decision (§1). Stage 1 onward consumes the assembled
panel; gaps are reported as `n.a.` with per-cell provenance and are not
imputed.

**Stage 1 — Descriptive.** Per-firm enforcement count and total fine value
are reported by `dpc_lsa_flag` and by sample (Big Tech / cohort) before
any inferential pass. Coverage tables report, for each firm-year cell,
which DVs and IVs are populated and which are pending or absent, with the
reason recorded. Stratified reporting by LSA assignment is deliberate: it
makes the structural-zero pattern for the four non-IE-LSA firms visible
in the data layer rather than buried inside an estimator that "handles
zeros."

**Stage 2 — Inferential.** The three specifications described in
Chapter A §4 — pooled, firm-FE + year-FE, and random effects — are
estimated by Poisson PPML for DV1 and DV2. **[Corrected 2026-07-07,
PROCESS_LOG entry 55: an earlier version of this paragraph read "on the
IE-LSA-firm subset of the Big Tech panel" for all three specifications;
that was never the executed design.]** Pooled and random-effects run on
**all thirteen Big Tech firms**, with `dpc_lsa_flag` (Ctl5) entered as a
control rather than used to subset the sample. The spec that governed at
estimation time (`docs/superpowers/specs/2026-07-04-three-spec-analysis-design.md`
§1) states: "pooled/RE run on all 13 Big Tech firms with
`ctl5_dpc_lsa_flag` as a control; the firm-FE reading identifies on the 9
IE-LSA firms." The second clause describes the intended scope of the
within-firm reading, not a sample filter: as executed, the firm-FE
narrowing is mechanical — Poisson-family PPML drops all-zero-outcome firms
under firm-FE (the same spec's §2d anticipated identification "from ~4
firms' within-variation") — and under the census-rebuilt DV1 the firm-FE
cells retain **five** firms with within-firm DV1 variation (Apple,
ByteDance, Meta, Microsoft, X Corp; `retained_firms` = 5 on every primary
DV1 firm-FE cell), all of them IE-LSA and none of the four non-IE-LSA
firms. The DV2 firm-FE cells retain **four** (ByteDance, Meta, Microsoft,
X Corp — Apple's enforcement events carry no fine, so it drops from the
fine-value FE sample). Spec A (without Ctl2) is
reported for the H1 total-effect reading; Spec B (with Ctl2 and Ctl3) for
the H2 direct-effect conditional-null reading. **On Ctl3 specifically
(Mod 25, PROCESS_LOG entries 49.2, 55):** within the thirteen-firm Big Tech
sample, Ctl3 (OSS share) is constant at 1.0 for every firm-year — all
concluded DPC decisions against Big Tech firms in this panel are
cross-border one-stop-shop cases (§2's census reconciliation) — so Ctl3
carries **no within-panel variation** to condition H2 on; "H2 conditional
on case complexity" is therefore a vacuous clause within Big Tech, not an
operative control. Case-complexity conditioning becomes substantive only
in the combined Big-Tech-plus-cohort sensitivity sample (R6, §5 Stage 3
below), where Ctl3 varies as the Big-Tech-vs-control contrast
(`bigtech_contrast` in the results columns) rather than as a measure of
case complexity that varies within Big Tech. Wild-cluster-bootstrap
confidence intervals are reported for every estimate. The convergence-in-
sign rule between pooled and firm-FE is operationalised by the 80 per cent
bootstrap CI overlap test pre-registered in Chapter A §6(b): if the pooled
and firm-FE CIs for β_footprint do not overlap, the joint reading is
reported as "uninformative" and the H1 / H2 verdict defers to a stratified
per-cluster reading.

**Stage 3 — Robustness.** The robustness ladder as executed runs **R1–R22**;
PROCESS_LOG entry 55 is the full reconciliation of every item promised in
the proposal, this protocol, and the 2026-07-04 estimation spec against its
executed rung or documented retirement. In concise form: R1 OLS log(1+y)
for DV1/DV2 (Chen & Roth 2024 caveat; score-WCB headline, `wildboottest`
comparison-only); R2 negative binomial (profiled α, Mod 21); R3 IV2_gdp
alongside IV2 across all three specifications (§1 dual-denominator rule);
R4 Apple excluded (consolidated-scope iv1/iv2, entry 48); R5 press-sourced
Ctl1 firm-years excluded; R6 combined Big-Tech-plus-cohort sample; R7
pooled Spec A with year FE added; R8 DV3 exploratory pooled OLS
(descriptive, p suppressed per entry 53.2); R9 Ctl2 as log(headcount) in
place of log(budget); R10 the pre-encoding Snap/Alibaba NaN sensitivity
(the state before the register-verified-zero encoding became primary,
Major 10); R11–R12 the capacity-vs-trend falsification (linear year index
in place of Ctl2, and Ctl2 residualized on that trend — Major 2; see Ch A
§6 for the result); R13 a staffed-receipts IV2 variant (Major 6); R14
exclusion of the three all-holding firms (Apple, PDD, Roadget — Major 6);
R15 a decomposed A / A+Ctl1-only / A+Ctl2-only / B refit on one common
sample (Major 9); R16–R17 lagged (t−1) and lead (t+1) lobbying IVs
(Major 12); R18 a home-LSA placebo on the four non-IE-LSA firms' own
regulators (Major 10); R19 X Corp excluded post-Musk (Major 11 — this is
the executed form of the item this protocol originally promised as
"exclusion of X Corp post-Musk"); R20 leave-one-firm-out on the DV2
firm-FE cells (Moderate 13); R21 the DPC decision-adoption-year DV basis
in place of the tracker's announcement year (Moderate 14); R22 a raw-EUR
unit-dependence check on R1 (Moderate 18).

Three items promised in the proposal and in earlier drafts of this
protocol were retired or superseded rather than run as separate rungs
(full rationale in PROCESS_LOG entry 55): **exclusion of firm-years
missing CRO filings** is superseded by the R10 register-verified confirmed-
zero encoding (Snap/Alibaba are genuine zeros, not missing observations)
together with the Mod-17 declared 2018–2024 IV2 estimation window (2025 is
excluded wholesale, not firm-by-firm, because CSO GNI\*/GDP is unpublished
for that year); **alternative footprint composites** (turnover-only;
turnover + employment; lobbying-only) are retired in favour of R13
(staffed-receipts IV2) and R14 (all-holding exclusion), which probe the
same footprint-mismeasurement concern the composites were meant to catch,
directly rather than by construct substitution; and **a domestic-only DV
that drops cross-border OSS cases** is moot — the DPC decisions census
(§2) shows that all nineteen decisions comprising the primary DV1 count for
Big Tech, 2018–2025, are cross-border one-stop-shop cases, so there is no
domestic subset of Big Tech decisions to compare against. The **DV2_draft
robustness DV** (§1) was never promoted to this ladder: it remains a
descriptive table (N = 3, entry-50 decision 3), not an estimated rung.
**IV6** (EU Transparency Register lobbying spend, carried over from the
EU-27 design as a robustness IV) remains joined to the panel but unused in
any rung to date — an open item, not a retirement.

**DV3 and DV4 after the FOI refusal.** The DPC's 16 June 2026 refusal of the
FOI request (§2) removed the only route to per-controller complaint-receipt
dates and complaint counts. Two consequences follow. **DV4 (conversion
ratio)** is dropped from the inferential design: its denominator — complaints
received per controller-year — exists in no public source, and a year-level
aggregate proxy would not measure the per-firm funnel the ratio is meant to
capture; DV4 is retained descriptively only (§6). **DV3 (processing time)**
is re-specified to inquiry-commencement → decision date, both reconstructable
from the DPC decisions database and the EDPB OSS register; the original
complaint-receipt → decision interval is retained as an overlay populated
only where a decision or EDPB document discloses a complaint or incident date
(e.g. the Centric case, ≈ 37 months; §3). The inferential analysis runs on
DV1 and DV2 (PPML, three specifications) plus the redefined DV3 (one
exploratory pooled regression, R8) and the descriptive-only DV2_draft
table (N = 3; §1, §5 Stage 3); this public-data design is the design of
record, not a contingency, the FOI fallback having resolved on receipt of
the refusal.

## 6. Known limitations

The limitations below apply to the design and data layer as Draft 1 stands.
They are distinct from the limitations of Draft 1 itself (e.g., skeleton
depth; absent results), which are recorded in the design spec. Where
supervisor input or downstream verification shifts a limitation, the next
draft revises the affected section.

**Cluster smallness.** N = 13 firm clusters is below the asymptotic regime
for cluster-robust inference. The wild-cluster bootstrap (MacKinnon and
Webb 2018) is the appropriate remedy at this scale, not a transcendence of
it; over-rejection at N ≤ 15 is documented in the small-cluster bootstrap
literature and is preserved as a residual concern in the discussion
chapter.

**Slow-moving IE turnover and employment IVs.** Year-over-year variation
in CRO-derived IE turnover and employment is small, so within-firm
identifying variation in the firm-FE specification is small. Lobbying.ie
returns are more time-variable across the panel window and are expected to
carry the bulk of the within-firm identifying signal for the lobbying
components of the footprint composite.

**Structural near-zero DV for non-IE-LSA firms.** Four of thirteen primary
sample firms have their EU main establishment outside Ireland; the DPC
does not fine them regardless of IE footprint, producing structural zeros
in the DV for approximately 32 of the 104 primary firm-year cells. Handled
by the `dpc_lsa_flag` (Ctl5) partition and the within-panel falsification
framing (Chapter A §2 and §3).

**Centric IE coverage gap.** Centric Health's IV1 / IV3 carry a documented
FY2019–2025 coverage gap because the underlying Primary Slainte group
files abridged accounts for several light-touch entities not represented
in Orbis. The cohort row's Centric IE-receipts series is therefore a
lower-bound estimate of the IE footprint. FY2018 is gap-filled
(2026-05-20); other years are recorded as `n.a.` and not imputed.

**FOI refusal: DV4 dropped, DV3 redefined, DV2_draft bounded.** The DPC
refused the FOI request in full on 16 June 2026 on the jurisdictional ground
that it is outside the Freedom of Information Act 2014 except for records of
its own general administration (§2). Three measurement consequences follow.
First, **DV4 (complaint-conversion ratio) is lost** as an inferential
variable — no public source gives per-controller complaint counts — and is
retained only as a descriptive note; the thesis therefore cannot speak to
the complaint-to-enforcement funnel at the firm level. Second, **DV3 measures
inquiry duration, not end-to-end complaint latency**: the redefined
inquiry-commencement → decision interval omits the citizen-side wait from
complaint lodgement to inquiry opening, and its coverage depends on
inquiry-opening dates being disclosed in each decision. Third, **DV2_draft
reaches only the escalated Article 65 subset**; the quiet Article 60
draft-fine revisions the FOI would have surfaced are not in the public record.
None of these touches the central question (whether IE footprint predicts
enforcement count and fine value), which is answered from public data. The
refusal is also a substantive finding in its own right and is carried into
the discussion chapter as evidence on one-stop-shop accountability.

**DV1 / DV2 corroboration.** Control-cohort DV1 and DV2 originate in the
GDPR Enforcement Tracker, a crowd-maintained secondary source; the
`cohort_orbis_ids.csv` summary transcribes the same source, so the
build-time reconciliation is an internal-consistency check, not independent
corroboration. With the FOI refused, independent corroboration comes from
the DPC's own published decisions database (§2) — the official register of
named-controller decisions, fines, and status — against which every panel
DV1/DV2 cell is cross-checked, supplemented by primary-source verification
of the five cohort fines against the DPC's published decisions and press
releases (§3). The Centric €460,000 fine is already partially
primary-sourced via Centric Health's own published statement.

**Filing-lag sparseness in 2025.** The 2025 financial year is largely
unfiled across cohort firms (recorded `n.a.`), as expected given typical
CRO filing lag. 2025 firm-years therefore carry DV1 and DV2 from the
Enforcement Tracker but sparse IV1 and IV3; the panel does not impute the
missing IVs.

**Cohort N = 4 below original 8–10 target.** The cohort is small enough
that it functions as a descriptive and falsification baseline, not as an
independently-powered inferential panel. Activation of the cohort's
zero-fine-controls supplementation rule is deferred per Chapter A §6(d).

**Endogenous DPC capacity to lobbying.** The Spec A / Spec B decomposition
in Chapter A §4 bounds the capacity-mediated indirect channel but does
not identify the structural decomposition of regulatory capture versus
capacity binding from the observational data alone. Qualitative
interpretation in the discussion chapter draws on the ICCL reports and
the Schrems / noyb litigation record on DPC budget and staffing
trajectories.

**EDPB Article 65 constrains DPC discretion in cross-border cases.** The
DV2_draft measure (Chapter A §4) is the discretion-relevant variant, but
it is populated for only three Big Tech firm-years (all Meta, 2021–2023)
and is reported descriptively, not run through the inferential grid
(§5 Stage 3; PROCESS_LOG entry 55). Comparison of DV2 and DV2_draft on
those three rows is read qualitatively as evidence on whether Article 65
review moved the DPC's draft amount materially; it is not a convergence
test with the statistical weight of the H1 / H2 grid, and the discussion
chapter treats it accordingly.
