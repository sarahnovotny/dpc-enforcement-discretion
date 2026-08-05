---
title: Thesis Draft 1 — Research Design + Data and Analysis Protocol
date: 2026-05-20
status: APPROVED (design); spec under user review
author: Sarah Novotny (with Claude Code, session `thesis_draft-1`)
scope: First end-to-end prose draft of the dissertation's design and protocol chapters. Excludes intro, conclusion, literature review, and broader framing argument.
related:
  - proposals/Dissertation_Proposal_IE_Pivot_Novotny_25377750.md          # primary source text
  - docs/superpowers/specs/2026-05-03-thesis-ie-pivot-design.md           # parent design spec
  - docs/superpowers/specs/2026-05-19-control-cohort-panel-design.md      # control-cohort panel spec
  - HANDOFF.md                                                            # current operational state (4 pending Sarah decisions enumerated here)
  - DATA_SOURCES.md                                                       # data-source provenance
  - REPRODUCE.md                                                          # pipeline reproducibility
  - PROCESS_LOG.md                                                        # decision-log entries 27–34
---

# Thesis Draft 1 — Research Design + Data and Analysis Protocol

> **Post-Draft-1 supersessions (2026-05-22).** This spec captures the design state at draft-time. After Draft 1 was written, four claims in the spec / draft were superseded during the 2026-05-22 thesis-draft-discussion session — see PROCESS_LOG entries 36 (dual IV2 denominator: GNI\* primary + GDP robustness), 37 (FOI primary-source confirmation extended to DV1 / DV2 / DV3 + Article 60 extension of DV2_draft), 38 (Ch B §4 coverage-gap reframe from "zero quick-search coverage" to "discovery vs. coverage existence"), and 39 (citation pass: Hausman cite swap to Wooldridge 2010, EDPB binding-decisions citation added, Cohn DOI correction). The corresponding prose in `draft/01_research_design.md` and `draft/02_data_and_protocol.md` has been updated; this spec is preserved as the historical design record.

## 1. Purpose & scope

Produce the first end-to-end prose draft of the dissertation's design and
protocol chapters: a clear research question and hypothesis set, the
methodology, the data collection, and the analysis protocol. Excludes the
introduction, the conclusion, the literature review, and broader framing
argument (those are out of scope for Draft 1 and live in Chapters 1 and 4 of
the dissertation, drafted separately).

This is a draft for iteration, not a submission-target chapter. Goal: a
coherent end-to-end first pass that promotes the proposal text and the design
specs into chapter prose register, fills the gaps the proposal does not
cover (verified-cohort detail, FOI status, peer-review-Major resolutions),
and stays at skeleton depth (~3–5k words across both chapters).

### Out of scope for this draft (explicit)

- Chapter 1 (EU-27 backdrop) — drafted separately from existing EU-27 assets.
- Chapter 4 (Discussion + Limitations as a standalone chapter) — Draft 1
  consolidates known limitations into the protocol chapter; Chapter 4
  discussion is its own pass.
- Results / inferential findings — the analysis pipeline is not yet
  populated (FOI sent 2026-05-18, response window open; Big Tech panel
  coverage gap unresolved). Draft 1's Analysis section is the *protocol*,
  not the *results*. A later draft will fill the Results chapter once data
  lands.
- Literature review — Mantelero discretion typology citation is carried as a
  pointer from the proposal pending the verification flagged in HANDOFF;
  Draft 1 does not re-litigate the literature.

## 2. Approach

**Approach A (chosen): two-chapter conceptual/operational split, Markdown in
`draft/` at repo root.**

- `draft/01_research_design.md` — purely conceptual. No data sources, no
  validation prose, no operational detail. The reader can stop after Ch A and
  understand the design.
- `draft/02_data_and_protocol.md` — purely operational. Variables, sources,
  panel builds, FOI dependency, protocol, limitations.

Rejected: (B) RQ-and-context / methods-data-analysis split — mixes
methodology and table-level operational detail in one chapter, weaker
narrative separation. (C) Four chapters one-per-item — over-fragmented for
skeleton depth; risks repetition.

Format: Markdown. Easy to diff, git-friendly, convertible to PDF/LaTeX via
Pandoc later. Same workflow as the proposal and design specs.

## 3. Chapter A — Research Design

Target ~1.5–2.5k words.

### §1. Motivation (2 paragraphs)

Two-paragraph opener.

- Paragraph 1: the EU-27 enforcement-concentration finding. IE = 68% of
  GDPR fine value; FR a distant second at 14%; ES leads by *count* (36%)
  but only 2.3% by value. Source: the original EU-27 panel built for the
  superseded design (preserved as Chapter 1 backdrop).
- Paragraph 2: the institutional mechanism. GDPR Article 56 one-stop-shop
  routes cross-border complaints to the firm's main-establishment Lead
  Supervisory Authority. 9 of 13 EU-designated firms in this study have
  their EEA main establishment in Ireland, making the DPC their LSA. The
  DPC therefore adjudicates the bulk of EU-wide GDPR enforcement against
  the largest digital platforms. This makes the IE case the right unit
  for the discretion question.

No lit review, no framing argument. Pure setup.

### §2. Research question and hypotheses

Lift the RQ and H1/H2/H3 from the active proposal, with minor edits for
chapter register (no "RQ." / "H1." labels — full prose; expand H2 conditional
null treatment with one sentence on the joint signature requirement). Carry:

- RQ: the firm-level IE-footprint → DPC enforcement intensity question.
- H1 suppression: β_footprint < 0.
- H2 capacity-binding (conditional null): β_footprint ≈ 0 ∧ β_capacity > 0
  jointly. Substantive support requires the joint pattern; a footprint null
  alone is "evidence inconclusive between H1 and H2."
- H3 concentrated-scrutiny carry-over: positive interaction with post-GDPR
  and post-DMA/DSA period dummies.
- Note on labelling: the EU-27 H2 (scrutiny-concentration, supported in the
  country panel) is restated here as H3 to free H2 for the capacity-binding
  conditional null at the IE firm level.
- LSA-scope note: H1 and H2 apply meaningfully only to the 9 IE-LSA firms.
  The 4 non-IE-LSA firms (Amazon LU, Booking NL, Snap GB, Alibaba NL) serve
  as a within-panel falsification group. H3 applies to the full 13-firm
  panel plus the comparison cohort.

### §3. Unit, sample, geography, time

- Unit: firm × year. Firm = aggregate of all IE-domiciled legal entities
  under one ultimate parent.
- Primary sample: 13 EU-designated firms (DMA gatekeepers + DSA-only VLOPs)
  enumerated.
- LSA partition: `dpc_lsa_flag` Ctl5 = 1 for the 9 IE-LSA firms; = 0 for the
  4 non-IE-LSA firms. The 4 are retained as a falsification group.
- Comparison cohort: 4 IE-domiciled non-Big-Tech controllers
  (Bank of Ireland Group plc, Centric Health under Primary Slainte, VIEC
  under Newco Emera FR-parent, Vodafone Ireland under Vodafone Group plc).
  Cohort verification: fully verified against Orbis per-company corporate-
  group exports (PROCESS_LOG entry 30 lock + entry 32 independent re-pull
  verification, 0 cohort_only mismatches). Cohort N = 4 (below the original
  8–10 target — see §5 provisional decision (d) and Ch B §6).
- Time: 2018–2025 (8 years), aligned to GDPR effective date.
- Resulting panel: 13 × 8 = 104 primary firm-years + 4 × 8 = 32 control
  firm-years = 136 firm-years total.

### §4. Methodology — estimation strategy

- Three specifications side-by-side: pooled OLS / firm-FE + year-FE / random
  effects. Reported as interpretive alternatives (cross-firm vs within-firm
  readings), not collapsed into a single preferred estimate.
- Hausman test reported for transparency; not used as a gate (statistically
  underpowered at N=13 cluster regime; Cameron & Trivedi 2013).
- Primary estimator: Poisson PPML for count and euro DVs. Robustness ladder:
  negative-binomial for the count DV; OLS log(y+1) for comparison with the
  EU-27 prior work (with Chen & Roth 2024 caveat).
- Inference: wild-cluster bootstrap (MacKinnon & Webb 2018) for all reported
  standard errors. Remedy for N=13 cluster smallness; not a transcendence
  of it.
- **DPC capacity as mediator, not exogenous control.** Spec A (without Ctl2)
  estimates the *total* effect of footprint on enforcement for the H1 test.
  Spec B (with Ctl2 and Ctl3) estimates the *direct* effect for the H2
  conditional-null test. The gap β_total − β_direct is interpreted as a
  lower bound on the capacity-mediated indirect channel. Frame: Cinelli,
  Forney & Pearl 2024 M-bias / mediator problem applied to the
  regulatory-capture literature (Stigler 1971; Carpenter & Moss 2014).
- **EDPB Article 65 robustness DV.** For firm-year decisions flagged with
  `edpb_article_65_flag` Ctl6 = 1, the final fine reflects EDPB-imposed
  adjustments rather than DPC choice. DV2_draft (DPC's draft fine where
  documented in the published Article 65 binding decision) is reported
  alongside DV2 (final fine) for the IE-LSA subset; convergence is
  evidence that Article 65 review does not drive the DPC-discretion claim;
  divergence is a substantive finding about the limits of DPC discretion.

### §5. Decisions provisional pending supervisor

Four items currently open per HANDOFF. Draft 1 commits each to its current
lean and flags as provisional in a single subsection:

(a) **Cohort case-control sampling on the DV** (peer-review Major #2,
    2026-05-04). Current lean: drop the cohort from the inferential pooled
    spec entirely (descriptive context + falsification only). Make this
    explicit rather than de-facto.

(b) **Divergence-handling protocol for the "convergence in sign" rule**
    (peer-review Major #3, 2026-05-04). Current lean: pre-register an
    80% bootstrap CI overlap rule → "uninformative" verdict if pooled
    and firm-FE CIs do not overlap.

(c) **BOI Leopardstown CLG inclusion in IV1/IV3.** IE087370 is a Company
    Limited by Guarantee (non-commercial). Current lean: exclude with
    footnote.

(d) **Cohort rule (b) zero-fine controls activation.** Cohort N=4 is below
    the original 8–10 target. Current lean: accept N=4 and document the
    size limitation in the limitations section; do not activate rule (b)
    for Draft 1.

Each is named in the chapter, presented with current lean as the design
choice, and flagged "provisional pending supervisor input." The chapter
reads as committed but contestable; supervisor can override.

## 4. Chapter B — Data and Analysis Protocol

Target ~1.5–2.5k words.

### §1. Variables and sources

The operational variables table (DV1–DV4, IV1–IV6, Ctl1–Ctl6) carried from
the proposal with one update: the GNI* note expanded to ~3 sentences (why
headline IE GDP is unusable, what GNI* is, that the CSO-recommended series
is non-negotiable for the IE case). Currency-as-found rule (2026-05-19
decision per control-cohort spec §6) noted.

### §2. Data collection: per-source description

Per-source ~3-sentence descriptions:

- GDPR Enforcement Tracker (DV1, DV2) — crowd-maintained secondary source;
  DV2 primary-source verification follow-up booked for the 5 control fines.
- EDPB OSS register (DV3 decision dates) and DPC FOI (DV3 complaint-receipt
  dates + DV4 complaint counts) — DV3 partially constructible without FOI;
  DV4 path-critical.
- DPC FOI (sent 2026-05-18; 17 controllers; case ref pending; §13 4-week
  clock to ~2026-06-15, §14 8-week to 2026-07-13).
- EDPB Article 65 binding decisions (Ctl6 + DV2_draft).
- CRO / Orbis (IV1, IV3) — per-firm IV aggregation rules locked
  2026-05-11 (consolidated for BOI / VIEC; standalone sum for Centric /
  Vodafone). Verified 2026-05-18 (0 cohort_only mismatches).
- lobbying.ie (IV4, IV5) — pending unified collection.
- EU Transparency Register / LobbyFacts (IV6) — robustness; carry-over from
  EU-27 work.
- DPC annual reports / EDPB (Ctl2 capacity).
- CSO modified GNI* (IV2 denominator) — pending collection.

### §3. Control-cohort panel: composition, verification, currency, follow-up

- Composition table: the 4 firms with operating/anchor entity + GUO BvD +
  recorded DPC fines.
- Verification: independent Orbis re-pull 2026-05-18; 4 corp-group exports
  + DISCREPANCY_REPORT.md; 0 cohort_only mismatches across all 4 firms.
- Currency-as-found rule: IV1 carried in `th USD` (Orbis native);
  DV2 fines carried in source currency. Common-currency conversion is a
  dedicated follow-up after the FOI return clarifies the basis.
- Centric isolated gap-fill (2026-05-20): FY2018 captured for IE473446 +
  IE430319; FY2019–2025 documented as abridged-accounts coverage gap.
- Primary-source DV2 verification follow-up: 5 control fines to be
  cross-checked against the DPC's own published decisions / annual reports /
  press releases (cheap, high-value, pairs with FOI return).

### §4. Big Tech panel: coverage-gap status and dpc_lsa_flag partition

- Coverage gap: 6 of 13 Big Tech parents have zero IE-subsidiary coverage in
  current Orbis quick-search (Alphabet, Booking, ByteDance, X Corp, PDD,
  Shein). Apple at 1 of 7 only. Likely drivers: Apple State Aid CJEU
  ruling Sep-2024 → IE entity restructure; ByteDance 2023 restructure;
  X Corp post-Musk evolution; Shein/PDD recent platform IE-structure
  changes — substantively part of the dissertation's entity-continuity
  story.
- Resolution method: per-parent corporate-group exports (Orbis Europe
  parent-profile view, same column set as cohort exports, Yearly history
  2017–2026). Methodology validated on the 4 controls (PROCESS_LOG entry 32).
- Priority order: 6 zero-coverage parents first → Apple → Microsoft / Meta
  (well-covered already).
- `dpc_lsa_flag` Ctl5 tagging: 9 IE-LSA firms (Alphabet, Apple, ByteDance,
  Meta, Microsoft, X Corp, Pinterest, PDD, Roadget) → flag = 1; 4 non-IE-LSA
  firms (Amazon, Booking Holdings, Snap, Alibaba) → flag = 0.
- Status: in-progress task; not blocking Draft 1's protocol because
  Draft 1 is not reporting results.

### §5. Analysis protocol

Order of operations and gating conditions.

- Stage 0: panel assembly. Control-cohort panel complete (32 rows × 24
  cols, validated). Big Tech panel pending per-parent exports. IV4/IV5
  pending unified lobbying collection. IV2 pending GNI* + currency basis.
- Stage 1 (descriptive): per-firm enforcement count and value by
  `dpc_lsa_flag` and by sample (Big Tech / control); coverage tables per
  DV/IV.
- Stage 2 (inferential): three-spec PPML (pooled / firm-FE+year-FE / RE)
  for DV1 and DV2; Spec A and Spec B paired; wild-cluster bootstrap
  inference; H1 / H2 / H3 read off per the empirical signatures.
- Stage 3 (robustness): negative-binomial; OLS log(y+1); excluding X Corp
  post-Musk; excluding firm-years missing CRO filings; alternative
  footprint composites; domestic-only DV; DV2_draft for IE-LSA subset.
- FOI dependency: DV3, DV4 not computable until FOI returns. Statutory
  windows: acknowledgement ≈ 2026-06-01; §13 substantive decision by
  ≈ 2026-06-15; §14 extension closes 2026-07-13.
- B-fallback trigger: if no useful FOI response by 2026-07-13, lock B-fallback
  (cross-firm correlations with rank tests). Hard date, no further delay.

### §6. Known limitations

Consolidated from proposal §Risks + control-cohort spec §9 + post-build
spec-gap items. Skeleton-depth listing:

- N=13 firm clusters below the asymptotic regime for cluster-robust
  inference. Wild-cluster bootstrap is the remedy, not a transcendence.
- Slow-moving IE turnover / employment IVs reduce within-firm identifying
  variation. Lobbying-activity IVs likely carry the within-firm signal.
- Structural near-zero DV for the 4 non-IE-LSA firms. Handled by
  `dpc_lsa_flag` partition + falsification framing.
- Centric IV1/IV3 has a documented FY2019–2025 abridged-accounts coverage
  gap. Lower-bound IE footprint for Centric.
- DV1/DV2 rest on a single secondary source (Enforcement Tracker) pre-FOI.
  Primary-source verification follow-up booked for the 5 control fines.
- 2025 financial year sparse across controls (filing lag).
- Cohort N=4 below the original 8–10 target. Descriptive / falsification
  baseline; not an independently-powered inferential panel.
- Endogenous DPC capacity to lobbying. Spec A / Spec B decomposition
  bounds the indirect channel; does not identify it.
- EDPB Article 65 constrains DPC discretion in cross-border cases.
  DV2_draft is the discretion-relevant robustness DV.

## 5. Outputs

- `draft/01_research_design.md` — Chapter A (~1.5–2.5k words).
- `draft/02_data_and_protocol.md` — Chapter B (~1.5–2.5k words).
- Both files committed to `thesis/control-cohort-panel` branch (or a fresh
  `thesis/draft-1` branch — branching decision at writing-plans stage).
- PROCESS_LOG entry recording the Draft 1 design + the 4 provisional
  decision commits (a–d above) for traceability.

## 6. Validation (this draft)

This is prose, not code. Validation is editorial:

1. Every variable and control referenced in either chapter resolves to a
   row in the proposal's variables table (or to the post-proposal additions
   already captured in the design spec: Ctl5, Ctl6, DV2_draft,
   `dv_match_basis`, `iv_source`, `iv_rule`, `iv1_ccy`, `dv2_fine_ccy`).
2. Every claim with a date or count cross-checks against HANDOFF or
   PROCESS_LOG (no drift between draft and operational truth).
3. Every "current lean" in §5 of Ch A matches the lean recorded in HANDOFF
   "Pending Sarah's decision."
4. FOI dates, control-cohort verification dates, cohort BvD IDs, panel
   row × col counts match the HANDOFF + control-cohort spec verbatim.
5. No new methodological claim introduced that is not in the proposal +
   design specs + PROCESS_LOG entries 27–34. Draft 1 is a promotion pass,
   not a re-design.

## 7. Known limitations (this draft)

- Skeleton depth means each section gets ~3–8 paragraphs; submission-target
  chapters will need ~2–3× this. Draft 1 is the structural backbone; depth
  comes later.
- Results are absent by design. The Analysis section is the protocol.
- Provisional-decision flags assume supervisor will engage with the 4 open
  items in a future review pass. If supervisor input changes any of the 4
  leans, Draft 2 will need targeted edits to the affected sections.
- Big Tech panel coverage gap is acknowledged but not resolved in Draft 1.
  Draft 2 will report panel completion status once per-parent exports are
  done.
- DV2 primary-source verification is booked as follow-up; if it surfaces
  drift from the Enforcement Tracker for any of the 5 control fines, the
  control-cohort panel will need a regeneration pass and Draft 1 Ch B §3
  will need updating accordingly.

## 8. Downstream follow-ups (not this spec)

- After Draft 1 lands: send to supervisor with a one-paragraph cover note
  summarising entries 27–34 + the 4 provisional decisions; ask for input
  on (a)–(d).
- After FOI returns: re-run the assembler with DV3/DV4 populated;
  regenerate descriptive tables for Ch B §5 Stage 1; update Draft 2.
- After Big Tech per-parent exports: build the Big Tech panel; row-concat
  with control-cohort panel; update Draft 2 Ch B §4.
- Once IV2 currency basis is set and GNI* series is in: compute IV2;
  update Ch B §1 GNI* footnote.
- Eventually: results chapter as a separate draft pass after data
  populates and inferentials run.
