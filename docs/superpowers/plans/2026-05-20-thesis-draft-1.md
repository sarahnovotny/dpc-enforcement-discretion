# Thesis Draft 1 Implementation Plan

> **Post-Draft-1 supersessions (2026-05-22).** This plan describes the implementation state at draft-time. After Draft 1 was written, four prose claims targeted by this plan were superseded during the 2026-05-22 thesis-draft-discussion session — see PROCESS_LOG entries 36–39. The corresponding text in `draft/01_research_design.md` and `draft/02_data_and_protocol.md` has been updated; this plan is preserved as the historical implementation record.

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Produce a skeleton-depth, end-to-end first prose draft of the dissertation's Research Design (Chapter A) and Data + Analysis Protocol (Chapter B), promoting the proposal and design-specs into chapter register without re-designing anything.

**Architecture:** Two markdown files in `draft/` at repo root. Each chapter is built section-by-section as its own task. Each section task = write per content checklist → run editorial assertion → commit. A final consolidated editorial pass runs the 5 spec §6 validation rules across both files before the PROCESS_LOG entry closes the work.

**Tech Stack:** Markdown only. No code. Git for version control.

**Source-of-truth files (engineer MUST read first):**
- `docs/superpowers/specs/2026-05-20-thesis-draft-1-design.md` — this plan's spec
- `proposals/Dissertation_Proposal_IE_Pivot_Novotny_25377750.md` — primary source prose
- `docs/superpowers/specs/2026-05-03-thesis-ie-pivot-design.md` — parent design spec
- `docs/superpowers/specs/2026-05-19-control-cohort-panel-design.md` — control-cohort spec
- `HANDOFF.md` — current state, 4 pending Sarah decisions
- `DATA_SOURCES.md` — data-source provenance

**Style conventions (apply to every section task):**
- Chapter prose register: more formal than the proposal, less formal than a journal article. Past tense for what's been done; present tense for the design's claims.
- No bullet lists in section bodies unless the proposal already used one (e.g., variables table, hypothesis labels). Convert bullet-style spec content to prose paragraphs.
- Cross-references between Ch A and Ch B use the form "(see Ch B §3)" — no LaTeX, no anchor links.
- Cite the proposal references inline as `(Author Year)`. Do not add new references in Draft 1.
- Variables introduced in prose are written as `IV1 (IE receipts)` on first mention, then `IV1` thereafter.

**Word budgets (skeleton depth):**
- Chapter A total: ~1.5–2.5k words
- Chapter B total: ~1.5–2.5k words
- Combined: ~3–5k words

**Branching decision:** Stay on `thesis/control-cohort-panel` for Draft 1 work. After Task 14 (PROCESS_LOG + final commit), the branch decision (merge to main, hold for FOI, or fork to `thesis/draft-1`) becomes a separate task list outside this plan.

---

## File Structure

| File | Purpose | Created in task |
|---|---|---|
| `draft/01_research_design.md` | Chapter A — Research Design (conceptual: motivation, RQ/H, sample, estimation, provisional decisions) | Task 1 |
| `draft/02_data_and_protocol.md` | Chapter B — Data and Analysis Protocol (operational: variables, data, cohort, Big Tech, protocol, limitations) | Task 7 |

Both files are pure prose Markdown. No code blocks, no notebooks. Files are written section-by-section so partial commits remain coherent for review.

---

## Task 1: Scaffold Chapter A file

**Files:**
- Create: `draft/01_research_design.md`

- [ ] **Step 1: Create the `draft/` directory and the Chapter A file with header + section stubs**

Write to `draft/01_research_design.md`:

```markdown
# Chapter A — Research Design

> Draft 1 (2026-05-20). Skeleton depth; iterative. See
> `docs/superpowers/specs/2026-05-20-thesis-draft-1-design.md` for scope.

## 1. Motivation

_(Task 2)_

## 2. Research question and hypotheses

_(Task 3)_

## 3. Unit, sample, geography, time

_(Task 4)_

## 4. Methodology — estimation strategy

_(Task 5)_

## 5. Decisions provisional pending supervisor input

_(Task 6)_
```

- [ ] **Step 2: Editorial check**

Run: `test -f draft/01_research_design.md && head -20 draft/01_research_design.md`
Expected: file exists with the five `## N. <heading>` lines visible.

- [ ] **Step 3: Commit**

```bash
git add draft/01_research_design.md
git commit -m "thesis draft 1: scaffold Chapter A (Research Design)"
```

---

## Task 2: Chapter A §1 — Motivation (2 paragraphs)

**Files:**
- Modify: `draft/01_research_design.md` (replace `_(Task 2)_` under §1)

**Source material:**
- Proposal lines 19–31 (Abstract + Background): EU-27 enforcement-concentration figures (IE 68% of fine value; FR 14%; ES 36% by count but 2.3% by value); DPC one-stop-shop institutional role; the 9 IE-LSA / 4 non-IE-LSA partition.
- Spec §3.1 (this draft's spec): "Two-paragraph opener" content checklist.

**Word target:** ~200–300 words total (≈100–150 per paragraph).

- [ ] **Step 1: Write Paragraph 1 — EU-27 enforcement-concentration**

Replace `_(Task 2)_` under `## 1. Motivation`. Paragraph 1 must contain:
- The pivot's empirical anchor: IE = 68% of EU-27 GDPR fine value (€4.04B of €5.93B).
- FR a distant second by value at 14%.
- ES leads by count (36%) but only 2.3% by value — i.e., the country-of-most-cases is not the country-of-most-value.
- A one-sentence pointer that this finding came from the EU-27 panel built for the superseded design (preserved as Ch 1 backdrop) — no further detail on Ch 1.

- [ ] **Step 2: Write Paragraph 2 — DPC institutional role**

Paragraph 2 must contain:
- The mechanism is institutional, not behavioural: GDPR Article 56 one-stop-shop routes cross-border complaints to the firm's main-establishment Lead Supervisory Authority.
- 9 of the 13 EU-designated firms in this study have their EEA main establishment in Ireland (name them or summarise as "nine of the thirteen"; Apple in Cork, the rest in Dublin per proposal line 27).
- The DPC therefore adjudicates the bulk of EU-wide GDPR enforcement against the largest digital platforms.
- Closing sentence: this makes the IE case the right unit for the discretion question, motivating the firm × year design that follows.

**Hard rules:**
- No lit review.
- No reference to capture theory.
- No reference to Mantelero / Stigler / Carpenter & Moss — those belong in the literature review chapter (out of scope).
- Numbers must match HANDOFF / proposal verbatim.

- [ ] **Step 3: Editorial check**

Read `draft/01_research_design.md` §1. Assert:
- Exactly two paragraphs under `## 1. Motivation`.
- "68%" appears (or "68 per cent").
- "9" or "nine" appears in connection with IE-LSA firms.
- Word count between 180 and 320: `sed -n '/^## 1\./,/^## 2\./p' draft/01_research_design.md | wc -w`

- [ ] **Step 4: Commit**

```bash
git add draft/01_research_design.md
git commit -m "thesis draft 1: Ch A §1 Motivation"
```

---

## Task 3: Chapter A §2 — Research question and hypotheses

**Files:**
- Modify: `draft/01_research_design.md` (replace `_(Task 3)_` under §2)

**Source material:**
- Proposal lines 33–47 (Research question + H1/H2/H3 + scope note on LSA assignment).
- Spec §3.2 of this draft's spec.

**Word target:** ~400–550 words.

- [ ] **Step 1: Write the RQ**

Replace `_(Task 3)_` under `## 2. Research question and hypotheses`. Lead with a single-sentence RQ in prose (no "RQ:" label):

> The research question is whether Big Tech's economic footprint in Ireland predicts the intensity of GDPR enforcement actions against those firms by the Irish Data Protection Commission.

Follow with one short paragraph framing what "footprint" and "intensity" will mean operationally (forward-pointer to Ch B §1).

- [ ] **Step 2: Write H1 — Suppression**

One paragraph. Must include:
- The claim: greater per-firm IE footprint (turnover, employment, lobbying activity) predicts *lower* DPC enforcement intensity per complaint received.
- The empirical signature: β_footprint < 0 in the Spec A (without Ctl2) reading.

- [ ] **Step 3: Write H2 — Capacity-binding conditional null**

One paragraph (the longest of the three). Must include:
- H2 is the formal conditional null: after conditioning on DPC capacity (Ctl2) and case complexity (Ctl3), per-firm IE footprint is unrelated to DPC enforcement intensity.
- The joint empirical signature: β_footprint ≈ 0 *paired with* β_capacity > 0. Both required.
- A footprint-null alone is consistent with low statistical power, footprint mismeasurement, or capacity mis-specification — not evidence for capacity-binding.
- The reporting rule: H2 is supported only when β_capacity > 0 *and* β_footprint ≈ 0; absent either condition the result is "evidence inconclusive between H1 and H2."

- [ ] **Step 4: Write H3 — Concentrated-scrutiny carry-over**

One short paragraph. Must include:
- Within Big Tech, enforcement intensity rises with EU-wide regulatory salience (post-GDPR, post-DMA/DSA) regardless of firm-level footprint.
- Empirical signature: positive interaction of footprint with post-GDPR and post-DMA/DSA period dummies.
- One sentence on the labelling rationale: the EU-27 H2 (scrutiny-concentration, supported in the country panel) was restated as H3 here to free H2 for the capacity-binding conditional null at the IE firm level.

- [ ] **Step 5: Write the LSA-scope note**

One short paragraph closing the section. Must state:
- H1 and H2 apply meaningfully only to the nine IE-LSA firms.
- The four non-IE-LSA firms (Amazon LU, Booking NL, Snap GB, Alibaba NL) serve as a within-panel falsification group.
- H3 applies to the full thirteen-firm panel plus the comparison cohort.

- [ ] **Step 6: Editorial check**

Assert:
- "H1", "H2", "H3" each appear at least once (or "first hypothesis" / etc., if Sarah prefers the no-label register — keep H1/H2/H3 for clarity in Draft 1).
- "conditional null" appears in the H2 paragraph.
- "falsification" appears in the LSA-scope paragraph.
- Word count 380–600: `sed -n '/^## 2\./,/^## 3\./p' draft/01_research_design.md | wc -w`

- [ ] **Step 7: Commit**

```bash
git add draft/01_research_design.md
git commit -m "thesis draft 1: Ch A §2 RQ and hypotheses"
```

---

## Task 4: Chapter A §3 — Unit, sample, geography, time

**Files:**
- Modify: `draft/01_research_design.md` (replace `_(Task 4)_` under §3)

**Source material:**
- Proposal lines 49–57 (Unit, sample, geography, time).
- HANDOFF lines 22–25 (current scope summary) and 27–37 (panel + cohort pointers).
- Control-cohort spec §1 (the verified 4-firm cohort table).
- Spec §3.3 of this draft.

**Word target:** ~350–500 words.

- [ ] **Step 1: Write the unit paragraph**

Must state:
- Unit is firm × year.
- Firm = aggregate of all IE-domiciled legal entities under one ultimate parent (with the Apple Sales / Operations / Distribution International example collapsing into a single Apple firm-year row, from proposal line 50).

- [ ] **Step 2: Write the primary-sample paragraph**

Must state:
- 13 EU-designated firms: 7 DMA gatekeepers (Alphabet/Google, Amazon, Apple, Meta, Microsoft, ByteDance/TikTok, Booking.com) + 6 DSA-only VLOPs (X Corp, Snap, Pinterest, Alibaba, PDD/Temu, Roadget/SHEIN).
- 9 IE-LSA firms: DPC is their natural Lead Supervisory Authority.
- 4 non-IE-LSA firms: adjudicated by Luxembourg's CNPD (Amazon), the Dutch Autoriteit Persoonsgegevens (Booking, Alibaba), and no directly-designated EU LSA for Snap (post-Brexit). Retained as a within-panel falsification group; `dpc_lsa_flag` Ctl5 = 1 for the nine, = 0 for the four.

- [ ] **Step 3: Write the comparison-cohort paragraph**

Must state:
- 4 IE-domiciled non-Big-Tech controllers form the comparison cohort: Bank of Ireland Group plc, Centric Health (under Primary Slainte), VIEC Holdings (under Newco Emera, FR parent), Vodafone Ireland (under Vodafone Group plc, GB parent).
- Cohort lock date: 2026-05-04 (PROCESS_LOG entry 30); verification date: 2026-05-18 (entry 32); 0 cohort_only mismatches against Orbis per-company corporate-group exports.
- Cohort N = 4 is below the original 8–10 target — addressed in §5(d) below and Ch B §6.
- Purpose: vary firm-type (non-Big-Tech) while holding the LSA dimension constant (all four are IE-domiciled with DPC as their natural LSA). Tests whether patterns identified in the Big Tech panel generalise across IE-domiciled controllers or are Big-Tech-specific.

- [ ] **Step 4: Write the time + panel-size paragraph**

Must state:
- Time window: 2018–2025 (8 years), aligned to GDPR effective date.
- Resulting panel: 13 × 8 = 104 primary firm-years + 4 × 8 = 32 control firm-years = 136 firm-years total.

- [ ] **Step 5: Editorial check**

Assert:
- All four cohort firms named.
- "13" appears (count of primary firms).
- "104" and "32" and "136" all appear.
- Word count 320–550: `sed -n '/^## 3\./,/^## 4\./p' draft/01_research_design.md | wc -w`

- [ ] **Step 6: Commit**

```bash
git add draft/01_research_design.md
git commit -m "thesis draft 1: Ch A §3 unit, sample, geography, time"
```

---

## Task 5: Chapter A §4 — Methodology / estimation strategy

**Files:**
- Modify: `draft/01_research_design.md` (replace `_(Task 5)_` under §4)

**Source material:**
- Proposal lines 82–94 (Estimation approach + paired Spec A / Spec B + Article 65 + power caveats).
- 2026-05-03 design spec for any expanded methodology detail (read selectively if proposal coverage is sufficient).
- Spec §3.4 of this draft.

**Word target:** ~550–800 words.

- [ ] **Step 1: Write the three-spec paragraph**

Must state:
- Three specifications side-by-side: pooled OLS / firm-FE + year-FE / random effects.
- Reported as interpretive alternatives (cross-firm vs within-firm readings), not collapsed into a single preferred estimate.
- Hausman reported for transparency but not used as a gate (statistically underpowered at N=13 clusters; Cameron & Trivedi 2013).

- [ ] **Step 2: Write the estimator paragraph**

Must state:
- Primary estimator: Poisson PPML for the count (DV1) and euro (DV2) DVs. Reason: 60–70% of firm-year cells in the IE panel are expected to be zero (proposal line 86), PPML accommodates this regime without log-transformation.
- Robustness ladder: negative-binomial for DV1; OLS log(y+1) for comparison with the prior EU-27 work, flagged with the Chen & Roth (2024) caveat.

- [ ] **Step 3: Write the inference paragraph**

Must state:
- Wild-cluster bootstrap (MacKinnon & Webb 2018) for all reported standard errors.
- N=13 clusters is below the asymptotic regime; the bootstrap is the appropriate remedy at this scale, not a transcendence of it.
- Over-rejection at N≤15 documented in the small-cluster bootstrap literature; the dissertation reports the residual concern in §6 limitations of Ch B.

- [ ] **Step 4: Write the Spec A / Spec B mediator paragraph (the central methodological contribution)**

Must state:
- DPC capacity (Ctl2) is treated as a mediator, not an exogenous control. Reason: the regulatory-capture literature predicts captured regulators are partly under-resourced *by political design* (Stigler 1971; Carpenter & Moss 2014); treating capacity as exogenous absorbs the mechanism being tested (Cinelli, Forney & Pearl 2024 M-bias / mediator problem).
- Spec A (without Ctl2) estimates the *total* effect of footprint on enforcement → primary spec for the H1 test.
- Spec B (with Ctl2 and Ctl3) estimates the *direct* effect → primary spec for the H2 conditional-null test.
- The gap β_total − β_direct is interpreted as a lower bound on the capacity-mediated indirect channel.
- Both are reported with bootstrapped CIs; the gap is interpreted qualitatively, not as structural identification.

- [ ] **Step 5: Write the EDPB Article 65 / DV2_draft paragraph**

Must state:
- For firm-year decisions flagged with `edpb_article_65_flag` Ctl6 = 1, the final fine reflects EDPB-imposed adjustments rather than DPC choice.
- DV2_draft = the DPC's draft fine where documented in the published Article 65 binding decision; equal to DV2 elsewhere.
- H1 and H2 tests are run against both DV2 and DV2_draft for the IE-LSA subset. Convergence is evidence that Article 65 review does not drive the DPC-discretion claim; divergence is a substantive finding about the limits of DPC discretion within the one-stop-shop architecture.

- [ ] **Step 6: Editorial check**

Assert:
- "Spec A" and "Spec B" both appear.
- "wild-cluster bootstrap" or "wild cluster bootstrap" appears.
- "PPML" appears.
- "DV2_draft" appears.
- "Article 65" appears.
- Word count 500–850: `sed -n '/^## 4\./,/^## 5\./p' draft/01_research_design.md | wc -w`

- [ ] **Step 7: Commit**

```bash
git add draft/01_research_design.md
git commit -m "thesis draft 1: Ch A §4 estimation strategy"
```

---

## Task 6: Chapter A §5 — Decisions provisional pending supervisor input

**Files:**
- Modify: `draft/01_research_design.md` (replace `_(Task 6)_` under §5)

**Source material:**
- HANDOFF "Pending Sarah's decision" section (lines 62–68 of HANDOFF.md).
- Spec §3.5 of this draft (the 4 committed leans).

**Word target:** ~300–450 words.

- [ ] **Step 1: Write the section preamble**

One short paragraph stating that the chapter commits to a current lean on four open methodology choices; each is named, the choice is given, and the choice is flagged as provisional pending supervisor input. Where supervisor input changes a lean, Draft 2 revises the affected section.

- [ ] **Step 2: Write decision (a) — cohort case-control sampling on the DV**

One paragraph. Must state:
- Source: peer-review Major #2, 2026-05-04.
- The choice space: drop the cohort from the inferential pooled spec entirely (descriptive context + falsification only); apply inverse-probability-of-selection weighting; redraw the cohort by random sampling.
- The current lean: drop the cohort from the inferential pooled spec. Make explicit rather than de-facto.
- Why: the cohort is rule-built from "every IE controller named in the GDPR Enforcement Tracker"; including it in inferential pooled estimation conditions on the DV, contaminating identification. Treating it as descriptive context + a falsification baseline for cross-firm generalisation preserves the inferential analysis on the Big Tech subset where the design's identification logic holds.

- [ ] **Step 3: Write decision (b) — divergence-handling protocol**

One paragraph. Must state:
- Source: peer-review Major #3, 2026-05-04.
- The choice space: pre-register a divergence rule (e.g., 80% bootstrap CI overlap → "uninformative"); replace with Mundlak (1978) auxiliary-regression test; make firm-FE the primary spec and pooled descriptive.
- The current lean: pre-register an 80% bootstrap CI overlap rule. If the pooled Spec and firm-FE Spec produce coefficients whose 80% bootstrap CIs do not overlap, the result is reported as "uninformative" and the H1 / H2 reading defers to a stratified per-cluster reading.

- [ ] **Step 4: Write decision (c) — BOI Leopardstown CLG inclusion**

One short paragraph. Must state:
- IE087370 is a Company Limited by Guarantee (non-commercial).
- The current lean: exclude from IV1 / IV3 with a footnote.
- Why: CLGs do not declare turnover or employee-count in the comparable form that drives IE-receipts measurement.

- [ ] **Step 5: Write decision (d) — cohort rule (b) zero-fine controls activation**

One short paragraph. Must state:
- Cohort N = 4 is below the design's original 8–10 target.
- Rule (b) supplementation (top up to 6–8 via Orbis IE-entity-turnover ranking) requires additional Orbis pull work and a category-classification pass.
- The current lean: accept N = 4 and document the size limitation in Ch B §6. Do not activate rule (b) for Draft 1. Rationale: the four verified cohort firms already provide the falsification baseline; an extra 2–4 zero-fine controls would marginally improve descriptive power but not change inferential power (the cohort is descriptive-only per decision (a)), and the supervisor input on (a) may itself shift this calculus.

- [ ] **Step 6: Editorial check**

Assert that the file contains exactly four labelled decisions `(a)`, `(b)`, `(c)`, `(d)` within §5, in that order:
```bash
sed -n '/^## 5\./,/^---/p' draft/01_research_design.md | grep -E '^\(?[abcd]\)' | wc -l
```
Expected: 4.

Word count 280–500: `sed -n '/^## 5\./,/^---/p' draft/01_research_design.md | wc -w`

- [ ] **Step 7: Commit**

```bash
git add draft/01_research_design.md
git commit -m "thesis draft 1: Ch A §5 provisional decisions (a)-(d)"
```

---

## Task 7: Scaffold Chapter B file

**Files:**
- Create: `draft/02_data_and_protocol.md`

- [ ] **Step 1: Create the Chapter B file with header + section stubs**

Write to `draft/02_data_and_protocol.md`:

```markdown
# Chapter B — Data and Analysis Protocol

> Draft 1 (2026-05-20). Skeleton depth; iterative. See
> `docs/superpowers/specs/2026-05-20-thesis-draft-1-design.md` for scope.

## 1. Variables and sources

_(Task 8)_

## 2. Data collection

_(Task 9)_

## 3. Control-cohort panel: composition, verification, currency, follow-up

_(Task 10)_

## 4. Big Tech panel: coverage-gap status and LSA partition

_(Task 11)_

## 5. Analysis protocol

_(Task 12)_

## 6. Known limitations

_(Task 13)_
```

- [ ] **Step 2: Editorial check**

Run: `test -f draft/02_data_and_protocol.md && head -25 draft/02_data_and_protocol.md`
Expected: file exists with the six `## N. <heading>` lines visible.

- [ ] **Step 3: Commit**

```bash
git add draft/02_data_and_protocol.md
git commit -m "thesis draft 1: scaffold Chapter B (Data and Analysis Protocol)"
```

---

## Task 8: Chapter B §1 — Variables and sources

**Files:**
- Modify: `draft/02_data_and_protocol.md` (replace `_(Task 8)_` under §1)
- Read: `proposals/Dissertation_Proposal_IE_Pivot_Novotny_25377750.md` lines 59–80 (the variables table + GNI* paragraph)
- Read: `DATA_SOURCES.md` for verification of source URLs and provenance

**Word target:** ~350–500 words including the table.

- [ ] **Step 1: Write the section opener (1 paragraph)**

One short paragraph naming the four DVs as enforcement-intensity measures, the six IVs as IE-footprint and lobbying measures, and the six controls. Point forward: the table below summarises operationalisation and source; §2 then walks each source in turn.

- [ ] **Step 2: Reproduce the variables table**

Copy the variables table from proposal lines 61–78 verbatim, then add one row beneath the table for `Ctl6` (EDPB Article 65 flag — already in the proposal) and confirm `DV2_draft` and `Ctl5` are present. The table should be:

```
| Role | Variable | Operationalisation | Source |
|---|---|---|---|
| DV1 | Enforcement count | ... | ... |
...
```

Match the proposal's wording exactly. Do not introduce new variables.

- [ ] **Step 3: Write the modified GNI* paragraph**

One paragraph (≈100 words). Must state:
- Headline Irish GDP is inflated by intellectual-property asset relocations and aircraft-leasing balance-sheet effects to the point of statistical incomparability.
- The dissertation uses modified GNI* (GNI-star), the Central Statistics Office's adjusted measure designed to remove multinational distortions, as the denominator for IV2.
- The CSO-recommended series is non-negotiable for any analysis involving multinational receipts in the IE case.

- [ ] **Step 4: Write the currency-as-found paragraph**

One paragraph (≈80 words). Must state:
- IV1 (IE receipts) is carried in its native Orbis unit (`th USD` in `data/ie/orbis/cohort_subsidiaries.csv`); per-cell unit is recorded as `iv1_ccy`.
- DV2 fines are carried in source currency (`dv2_fine_ccy`).
- Common-currency conversion is a dedicated follow-up after the FOI return clarifies the basis for the DPC's recorded fine and complaint figures.
- Until then IV2 is a `pending` column.
- Decision date: 2026-05-19; rationale: avoid silent USD↔EUR conversion entering the panel before the basis is set.

- [ ] **Step 5: Editorial check**

Assert:
- Table has 17 rows (DV1–DV4, IV1–IV6, Ctl1–Ctl6, DV2_draft) — count with `grep -c "^|" draft/02_data_and_protocol.md` within §1 range.

Note: `DV2_draft` is described in the methodology chapter (Ch A §4) and as a derived robustness DV, not necessarily a separate table row in the proposal. Decide at write-time whether DV2_draft is a row or a note under DV2. If a note, count is 16 rows.
- "GNI*" appears.
- "currency" or "ccy" appears.
- Word count 320–520: `sed -n '/^## 1\./,/^## 2\./p' draft/02_data_and_protocol.md | wc -w`

- [ ] **Step 6: Commit**

```bash
git add draft/02_data_and_protocol.md
git commit -m "thesis draft 1: Ch B §1 variables and sources"
```

---

## Task 9: Chapter B §2 — Data collection (per-source description)

**Files:**
- Modify: `draft/02_data_and_protocol.md` (replace `_(Task 9)_` under §2)
- Read: `DATA_SOURCES.md` (231 lines) for provenance + access pattern of each source

**Word target:** ~500–700 words (≈50–80 words per source × 9 sources).

- [ ] **Step 1: Write 9 short subsections (one paragraph each) for the 9 sources**

For each source, write one paragraph (3–5 sentences) covering: what it provides, access pattern (URL or FOI), key caveat.

The 9 sources (use ### subheadings):
1. **GDPR Enforcement Tracker** (DV1, DV2) — enforcementtracker.com / CMS; crowd-maintained secondary source; Ireland-DPC rows filtered; primary-source verification booked for the 5 control fines as a follow-up.
2. **EDPB OSS register** (DV3 decision dates) — public register; provides decision dates for cross-border one-stop-shop cases but not complaint-receipt dates.
3. **DPC FOI** (DV3 complaint-receipt dates + DV4 complaint counts) — sent 2026-05-18 with 17 controllers; statutory clock acknowledgement ≈ 2026-06-01, §13 substantive decision by ≈ 2026-06-15, §14 extension closes 2026-07-13. Path-critical for DV4.
4. **EDPB Article 65 binding decisions** (Ctl6 + DV2_draft) — published binding decisions cross-referenced with Enforcement Tracker to identify firm-years where the final fine reflects EDPB-imposed adjustments.
5. **CRO / Orbis** (IV1, IV3) — per-firm IV aggregation rules locked 2026-05-11 (consolidated accounts for BOI / VIEC; standalone sum for Centric / Vodafone — see §3 cohort detail). Independent re-pull verification 2026-05-18 (PROCESS_LOG entry 32); 0 cohort_only mismatches.
6. **lobbying.ie** (IV4, IV5) — Irish lobbying register; per-firm returns + named Designated Public Officials; unified collection pending.
7. **EU Transparency Register / LobbyFacts** (IV6 robustness) — carry-over from EU-27 work; firm-year midpoint spend.
8. **DPC annual reports / EDPB** (Ctl2 capacity) — annual budget + headcount for the DPC; sources for the capacity time-series.
9. **CSO modified GNI*** (IV2 denominator) — CSO website; pending collection; will be added to `data/ie/cso/`.

- [ ] **Step 2: Editorial check**

Assert:
- Section contains exactly 9 `###` subheadings (one per source): `sed -n '/^## 2\./,/^## 3\./p' draft/02_data_and_protocol.md | grep -c '^### '` → 9.
- "2026-05-18" appears in the FOI subsection.
- "2026-07-13" appears (B-fallback lock).
- Word count 450–750: `sed -n '/^## 2\./,/^## 3\./p' draft/02_data_and_protocol.md | wc -w`

- [ ] **Step 3: Commit**

```bash
git add draft/02_data_and_protocol.md
git commit -m "thesis draft 1: Ch B §2 data collection (9 sources)"
```

---

## Task 10: Chapter B §3 — Control-cohort panel

**Files:**
- Modify: `draft/02_data_and_protocol.md` (replace `_(Task 10)_` under §3)
- Read for verification: `docs/superpowers/specs/2026-05-19-control-cohort-panel-design.md` §1, §6, §10

**Word target:** ~500–700 words.

- [ ] **Step 1: Write the composition paragraph + table**

Lead with one paragraph naming the four firms (BOI, Centric Health, VIEC, Vodafone Ireland) and the rule by which they were selected: every IE-domiciled controller named in the GDPR Enforcement Tracker as the subject of one or more DPC-issued decisions in 2018–2025, subject to categorical exclusions (gov/state-agency/NGO, mutual cooperatives, liquidated/consortium-owned, entity-fragmented) recorded in PROCESS_LOG entry 30.

Reproduce the 4-firm composition table from control-cohort spec §1 (Firm / Operating-anchor entity / GUO BvD / Recorded DPC fines).

- [ ] **Step 2: Write the verification paragraph**

One paragraph (≈100 words). Must state:
- Independent Orbis re-pull on 2026-05-18 (PROCESS_LOG entry 32).
- Four corporate-group `.xlsx` exports + `controls_combined.csv` + `DISCREPANCY_REPORT.md` saved to `data/verification_repull_2026-05-18/controls/`.
- 0 cohort_only mismatches across all four firms (the re-pull is a strict superset of the recorded cohort).
- Two rules locked: `edge_na_dir` kept as controlled (avoids dropping the VIEC anchor); dedupe to unique BvD ID.
- The earlier "IE616838 stale/incorrect" claim is **superseded** — recorded GUO ID is valid.

- [ ] **Step 3: Write the per-firm IV-rule paragraph**

One paragraph (≈100 words). Must state:
- BOI: `IE593672` C2 consolidated turnover + employees (already aggregates the entire controlled group).
- VIEC: `IE651489` C1 consolidated (entirely IE-domiciled tree).
- Centric: standalone sum per rule; manual pull lacks Soursop, Centric Health Primary Care IE473446, Primacare → isolated Centric-only gap-fill pull 2026-05-20 → `data/ie/orbis_gapfill_2026-05-19/`. Panel uses manual as primary; gap-fill fills only cells absent from the manual pull; each cell carries `iv_source`. FY2018 captured (IE473446 turnover 27,726,283 th USD + 222 employees; IE430319 turnover 7,883,758 + 72 employees). FY2019–2025 documented as abridged-accounts coverage gap (recorded `n.a.`, not imputed).
- Vodafone: standalone sum of the 6 IE entities; SPV/financing-entity employee counts inherently `n.a.`, not a defect.

- [ ] **Step 4: Write the currency-as-found note (1–2 sentences)**

Cross-reference §1 currency-as-found paragraph; state that the cohort panel inherits the currency-as-found rule and reports IV1 in `th USD` per-cell.

- [ ] **Step 5: Write the primary-source DV2 verification follow-up paragraph**

One short paragraph. Must state:
- The 5 control fines are scheduled for primary-source verification against the DPC's own published decisions / annual reports / press releases.
- Listed: BOI 2022-04-05 (€463k) + 2023-02-27 (€750k "Bank of Ireland 365"); Centric Health 2023-01-23 (€460k); Vodafone Ireland 2021-09-07 (€1,400); VIEC 2022-12-22 (€100k).
- Pairs naturally with the FOI return; cheap, high-value, and shifts DV2 off a single secondary source.
- Centric €460k is the one fine already partially primary-sourced (Centric's own published statement archived 2026-05-11 to `data/web_artifacts/`).

- [ ] **Step 6: Editorial check**

Assert:
- All four cohort firms named in §3.
- "0 cohort_only mismatches" appears.
- "2026-05-18" appears (verification date).
- "th USD" appears (currency-as-found).
- Five fine amounts appear: 463, 750, 460, 1,400, 100 (in any format).
- Word count 450–750: `sed -n '/^## 3\./,/^## 4\./p' draft/02_data_and_protocol.md | wc -w`

- [ ] **Step 7: Commit**

```bash
git add draft/02_data_and_protocol.md
git commit -m "thesis draft 1: Ch B §3 control-cohort panel"
```

---

## Task 11: Chapter B §4 — Big Tech panel: coverage-gap status and LSA partition

**Files:**
- Modify: `draft/02_data_and_protocol.md` (replace `_(Task 11)_` under §4)
- Read for verification: HANDOFF lines 50, 99–102 (Big Tech panel block + week-1 priority action)

**Word target:** ~350–500 words.

- [ ] **Step 1: Write the coverage-gap paragraph**

One paragraph (≈150 words). Must state:
- 6 of 13 Big Tech parents have zero IE-subsidiary coverage in current Orbis quick-search: Alphabet, Booking Holdings, ByteDance, X Corp, PDD/Temu, Roadget/SHEIN.
- Apple at 1 of 7 only (only IC Mask Design returns; the major IE entities Apple Operations International, Apple Distribution International, Apple Sales International all missing).
- Likely drivers: Apple State Aid CJEU ruling Sep-2024 → IE entity restructure; ByteDance 2023 restructure; X Corp post-Musk evolution; Shein / PDD recent platform IE-structure changes.
- This is substantively part of the dissertation's entity-continuity story (cross-reference Ch A §3 unit definition), not just a data-collection inconvenience.

- [ ] **Step 2: Write the resolution-method paragraph**

One paragraph (≈100 words). Must state:
- Resolution: per-parent corporate-group exports from each parent's Orbis Europe profile; same column set as the cohort exports; Yearly history 2017–2026.
- Methodology validated on the 4 controls (PROCESS_LOG entry 32, 0 cohort_only mismatches).
- Priority order: 6 zero-coverage parents first → Apple → Microsoft / Meta (already well-covered).
- Outputs saved per-parent to `data/eu/orbis/bigtech_company_books/`.

- [ ] **Step 3: Write the LSA-partition paragraph**

One short paragraph. Must state:
- 9 IE-LSA firms: Alphabet, Apple, ByteDance, Meta, Microsoft, X Corp, Pinterest, PDD, Roadget — `dpc_lsa_flag` = 1.
- 4 non-IE-LSA firms: Amazon, Booking Holdings, Snap, Alibaba — `dpc_lsa_flag` = 0.
- Cross-reference Ch A §3 (sample); the flag enters Ctl5 in the inferential pooled spec.

- [ ] **Step 4: Write the status paragraph**

One short paragraph. Must state:
- Big Tech panel build is in-progress and is not blocking Draft 1's protocol because Draft 1 is not reporting results.
- Draft 2 will report panel completion status once per-parent exports are done.
- The coverage gap itself is preserved in §6 limitations.

- [ ] **Step 5: Editorial check**

Assert:
- All 6 zero-coverage parents named.
- "9" and "4" both appear in the LSA-partition paragraph.
- "in-progress" or "in progress" appears.
- Word count 320–550: `sed -n '/^## 4\./,/^## 5\./p' draft/02_data_and_protocol.md | wc -w`

- [ ] **Step 6: Commit**

```bash
git add draft/02_data_and_protocol.md
git commit -m "thesis draft 1: Ch B §4 Big Tech panel coverage-gap + LSA partition"
```

---

## Task 12: Chapter B §5 — Analysis protocol

**Files:**
- Modify: `draft/02_data_and_protocol.md` (replace `_(Task 12)_` under §5)

**Word target:** ~400–600 words.

- [ ] **Step 1: Write the opener**

One short paragraph: the analysis proceeds in three stages (descriptive → inferential → robustness), gated by data availability (FOI return for DV3 / DV4; Big Tech panel completion for the full N=13 inferential). Draft 1 fixes the protocol; results are populated in a later draft.

- [ ] **Step 2: Write the Stage 0 paragraph — Panel assembly status**

Must state:
- Control-cohort panel: built (32 rows × 24 cols, 7 pytest tests green, idempotent, validated — PROCESS_LOG entry 31).
- Big Tech panel: pending per-parent exports (see §4).
- IV4 / IV5: pending unified lobbying.ie collection.
- IV2: pending CSO GNI* download + currency-basis decision.

- [ ] **Step 3: Write the Stage 1 paragraph — Descriptive**

Must state:
- Per-firm enforcement count and value by `dpc_lsa_flag` and by sample (Big Tech / control), reported before any inferential pass.
- Coverage tables per DV / IV (which firm-years have which data; what is missing and why).
- Stratified reporting by LSA assignment makes the structural-zero pattern visible in the data layer rather than buried by an estimator that "handles zeros."

- [ ] **Step 4: Write the Stage 2 paragraph — Inferential**

Must state:
- Three-spec PPML (pooled / firm-FE + year-FE / RE) for DV1 and DV2.
- Spec A (without Ctl2) for the H1 total-effect read; Spec B (with Ctl2 and Ctl3) for the H2 direct-effect conditional-null read.
- Wild-cluster bootstrap inference (MacKinnon & Webb 2018).
- 80% bootstrap CI overlap rule (per Ch A §5(b)) for the convergence-in-sign reading across pooled and firm-FE; non-overlap → "uninformative."

- [ ] **Step 5: Write the Stage 3 paragraph — Robustness**

Must state:
- Negative-binomial for DV1.
- OLS log(y+1) for comparison with the EU-27 prior work (Chen & Roth 2024 caveat).
- Exclusion of X Corp post-Musk.
- Exclusion of firm-years missing CRO filings.
- Alternative footprint composites.
- Domestic-only DV (drops cross-border OSS cases).
- DV2_draft for the IE-LSA subset (per Ch A §4 Article 65 paragraph).

- [ ] **Step 6: Write the FOI dependency + B-fallback paragraph**

Must state:
- DV3 (processing time) and DV4 (conversion ratio) are not computable until the FOI returns.
- Statutory windows: acknowledgement ≈ 2026-06-01; §13 substantive decision by ≈ 2026-06-15; §14 extension closes 2026-07-13.
- B-fallback trigger: if no useful FOI response by 2026-07-13, the design degrades to B-fallback (cross-firm correlations with rank tests) — hard date, no further delay.

- [ ] **Step 7: Editorial check**

Assert:
- Stages 0–3 all referenced (or §5 contains numbered stage paragraphs).
- "B-fallback" appears.
- "2026-07-13" appears.
- "Spec A" and "Spec B" both appear in this section.
- Word count 360–650: `sed -n '/^## 5\./,/^## 6\./p' draft/02_data_and_protocol.md | wc -w`

- [ ] **Step 8: Commit**

```bash
git add draft/02_data_and_protocol.md
git commit -m "thesis draft 1: Ch B §5 analysis protocol"
```

---

## Task 13: Chapter B §6 — Known limitations

**Files:**
- Modify: `draft/02_data_and_protocol.md` (replace `_(Task 13)_` under §6)

**Source material:**
- Proposal lines 110–126 (Risks and mitigations).
- Control-cohort spec §9 (known limitations).
- This draft's spec §7 (known limitations of Draft 1 itself — NOT the dissertation limitations; the two are distinct).

**Word target:** ~400–550 words.

- [ ] **Step 1: Write the §6 opener**

One short paragraph naming the section as "limitations of the design and data layer at Draft 1" (not Draft 1's own limitations, which sit in the design spec). Forward-pointer: where supervisor input or downstream verification shifts a limitation, Draft 2 revises.

- [ ] **Step 2: Write the limitations as 9 short labelled paragraphs**

Use bold-label-prose form ("**Cluster smallness.** N=13 firm clusters …") for each:

- **Cluster smallness.** N=13 firm clusters is below the asymptotic regime for cluster-robust inference; wild-cluster bootstrap is the remedy, not a transcendence.
- **Slow-moving IE turnover / employment IVs.** Year-over-year variation in CRO turnover and employment is small; within-firm identifying variation is therefore small; lobbying-activity IVs are more time-variable and likely carry the within-firm signal.
- **Structural near-zero DV for non-IE-LSA firms.** 4 of 13 sample firms have their EU main establishment outside Ireland; the DPC does not fine them regardless of IE footprint, producing structural zeros in the DV for ~32 of 104 primary firm-year cells. Handled by `dpc_lsa_flag` Ctl5 partition + the within-panel falsification framing.
- **Centric IE coverage gap.** Centric IV1 / IV3 has a documented FY2019–2025 abridged-accounts coverage gap (six light-touch entities filing abridged accounts not in Orbis); the cohort row's Centric IV1 is therefore a lower-bound estimate of the IE footprint.
- **DV1 / DV2 single-source.** Control-cohort DV1 / DV2 derive solely from the GDPR Enforcement Tracker (crowd-maintained secondary). Primary-source verification booked for the 5 control fines (see §3); Centric €460k partially primary-sourced (Centric's own published statement archived 2026-05-11).
- **Filing-lag sparseness in 2025.** 2025 financial year is largely unfiled across controls (`n.a.` recorded); 2025 firm-years carry DV but sparse IV1 / IV3.
- **Cohort N=4 below original 8–10 target.** The cohort is a descriptive / falsification baseline, not an independently-powered inferential panel; addressed in Ch A §5(d).
- **Endogenous DPC capacity to lobbying.** The Spec A / Spec B decomposition bounds the capacity-mediated indirect channel; it does not identify the structural decomposition of capture vs capacity-binding from observational data. Qualitative case-study interpretation (ICCL reports; Schrems / noyb litigation record) supplements the bound.
- **EDPB Article 65 constrains DPC discretion in cross-border cases.** DV2_draft is the discretion-relevant robustness DV. Convergence between DV2 and DV2_draft = evidence that Article 65 does not drive the DPC-discretion claim; divergence = substantive finding about the limits of DPC discretion.

- [ ] **Step 3: Editorial check**

Assert:
- 9 `**Bolded label.**` paragraph openings within §6:
  ```bash
  sed -n '/^## 6\./,/^---/p' draft/02_data_and_protocol.md | grep -cE '^\*\*[A-Z]'
  ```
  Expected: 9.

- Word count 350–600: `sed -n '/^## 6\./,$p' draft/02_data_and_protocol.md | wc -w`

- [ ] **Step 4: Commit**

```bash
git add draft/02_data_and_protocol.md
git commit -m "thesis draft 1: Ch B §6 known limitations"
```

---

## Task 14: Consolidated editorial validation pass (spec §6 rules)

**Files:**
- Read: `draft/01_research_design.md` (full file)
- Read: `draft/02_data_and_protocol.md` (full file)
- Read for verification: `HANDOFF.md`, `proposals/Dissertation_Proposal_IE_Pivot_Novotny_25377750.md`, `docs/superpowers/specs/2026-05-19-control-cohort-panel-design.md`, `PROCESS_LOG.md` entries 27–34

**No new prose in this task — only verification and any required corrective edits.**

- [ ] **Step 1: Spec §6 rule 1 — variable / control coverage**

Every variable and control referenced in either chapter must resolve to a row in the proposal's variables table OR to the post-proposal additions (Ctl5, Ctl6, DV2_draft, `dv_match_basis`, `iv_source`, `iv_rule`, `iv1_ccy`, `dv2_fine_ccy`).

Build the union set from both chapter files:
```bash
grep -oE '(DV[0-9]+(_draft)?|IV[0-9]+|Ctl[0-9]+|dv_match_basis|iv_source|iv_rule|iv1_ccy|dv2_fine_ccy|edpb_article_65_flag|dpc_lsa_flag|ie_presence_zero_flag)' draft/*.md | sort -u
```
Then cross-check each result against the proposal table + the listed post-proposal additions. Flag any reference that does not resolve — fix the draft (either remove the orphan reference or add the variable to Ch B §1 table).

- [ ] **Step 2: Spec §6 rule 2 — every dated claim cross-checks HANDOFF / PROCESS_LOG**

Extract every date in the two draft files:
```bash
grep -oE '202[0-9]-[0-9]{2}-[0-9]{2}' draft/*.md | sort -u
```
For each date, verify it appears in HANDOFF.md or a PROCESS_LOG entry's date header, with the same operational meaning. Flag drift; fix.

- [ ] **Step 3: Spec §6 rule 3 — every "current lean" in Ch A §5 matches HANDOFF**

Open `draft/01_research_design.md` §5 side-by-side with `HANDOFF.md` "Pending Sarah's decision" block (lines ~62–68). Confirm:
- (a) cohort case-control sampling lean matches.
- (b) divergence-handling protocol lean matches (80% bootstrap CI overlap rule, per spec; HANDOFF current lean is "(a) pre-register a divergence rule (e.g., 80% bootstrap CI overlap → 'uninformative')" — the spec made the threshold explicit, which is intentional; the lean still matches).
- (c) BOI Leopardstown CLG inclusion lean matches (exclude with footnote).
- (d) cohort gap-fill activation lean matches (keep N=4).

If any drifts, edit the draft section to match HANDOFF (or, if Sarah has updated HANDOFF since the spec, surface for resolution).

- [ ] **Step 4: Spec §6 rule 4 — operational counts and IDs match**

Verify the following match HANDOFF + control-cohort spec verbatim:
- Cohort firm count: 4.
- Cohort firm-year count: 32 (4 × 8).
- Cohort BvD IDs: IE593672 (BOI), IE616838 (Centric Primary Slainte), FR879579852 (VIEC Newco Emera) — note this is the GUO; the operating-entity BvD ID is IE651489 for the VIEC fine; spec §1 shows both. Verify the draft is unambiguous.
- Vodafone GUO BvD: GB01833679.
- Panel row × col count: 32 × 24.
- Primary sample count: 13 (9 IE-LSA + 4 non-IE-LSA).
- Total firm-years: 136 (104 primary + 32 control).

Run a sanity grep:
```bash
grep -E '\b(13|9|4|104|32|136|24)\b' draft/*.md
```
Visually confirm each occurrence is used correctly.

- [ ] **Step 5: Spec §6 rule 5 — no new methodological claim**

Read both draft files end-to-end. Confirm every methodological claim is traceable to the proposal, the parent design spec, the control-cohort spec, or PROCESS_LOG entries 27–34. Draft 1 is a promotion pass, not a re-design — flag any novel claim (an estimator, a robustness check, a control variable, an inference rule) not previously recorded.

If a novel claim is found:
- If it is implicit in source material but never stated → keep, note it for supervisor review at PROCESS_LOG entry.
- If it is genuinely new → either remove or move to a PROCESS_LOG decision entry first, then re-add.

- [ ] **Step 6: Final word-count check**

```bash
wc -w draft/01_research_design.md draft/02_data_and_protocol.md
```
Expected: Ch A in 1500–2500 range; Ch B in 1500–2500 range; combined 3000–5000.

If outside the band, decide whether to trim or expand (recommended: leave at-or-near band; flag in handoff if substantially below 3000).

- [ ] **Step 7: Commit any corrective edits as a single tidy-up commit (if any)**

If §1–6 above produced edits, commit:
```bash
git add draft/01_research_design.md draft/02_data_and_protocol.md
git commit -m "thesis draft 1: editorial validation pass — spec §6 corrections"
```

If no edits were required, no commit. Move to Task 15.

---

## Task 15: PROCESS_LOG entry + MemPalace drawer + final HANDOFF refresh

**Files:**
- Modify: `PROCESS_LOG.md` (append a new entry)
- Modify: `HANDOFF.md` (refresh Next-action and Recently-closed)

- [ ] **Step 1: Append PROCESS_LOG entry 35 (Draft 1 written)**

Open `PROCESS_LOG.md` and find the date header for 2026-05-20. Append a new entry under that header:

```markdown
### Entry 35 — Thesis Draft 1: Research Design + Data and Analysis Protocol chapters written

**Date:** 2026-05-20
**Branch:** thesis/control-cohort-panel
**Spec:** docs/superpowers/specs/2026-05-20-thesis-draft-1-design.md
**Plan:** docs/superpowers/plans/2026-05-20-thesis-draft-1.md

**Decision:** Produced the first end-to-end prose draft of the dissertation's
Research Design (Ch A) and Data + Analysis Protocol (Ch B) chapters at
skeleton depth (~3-5k words combined). Two markdown files in `draft/` at
repo root. Scope: RQ + H, methodology, data collection, analysis protocol.
Out of scope: intro, conclusion, literature review, results.

**Provisional decisions committed in Ch A §5 (each flagged pending supervisor):**

- (a) Cohort case-control sampling — drop cohort from inferential pooled spec
  entirely; descriptive context + falsification only.
- (b) Divergence-handling protocol — pre-register an 80% bootstrap CI overlap
  rule; non-overlap → "uninformative" verdict.
- (c) BOI Leopardstown CLG — exclude from IV1 / IV3 with footnote.
- (d) Cohort rule (b) zero-fine controls — accept N=4; do not activate;
  document size limitation.

**Validation:** All 5 spec §6 rules passed in Task 14:
- variable/control references all resolve;
- all dated claims cross-check HANDOFF / PROCESS_LOG;
- all 4 current-leans match HANDOFF;
- all operational counts and IDs match HANDOFF / control-cohort spec;
- no novel methodological claim introduced.

**Pointer:** draft/01_research_design.md, draft/02_data_and_protocol.md.
```

- [ ] **Step 2: Update HANDOFF.md**

In HANDOFF.md:
- Move the prior "Next action #1" (commit + push tidy-up batch) to "Recently closed" if 654eb33 is already pushed; otherwise leave.
- Add to "Recently closed": `[x] **Thesis Draft 1 written (2026-05-20, PROCESS_LOG entry 35).** Ch A (Research Design) + Ch B (Data and Analysis Protocol) at skeleton depth in draft/. 4 provisional decisions committed.`
- Update "Last action" sentence to reflect Draft 1.

- [ ] **Step 3: File a MemPalace drawer for the Draft 1 design decision**

Use `mempalace_add_drawer` with:
- wing: `asds_thesis`
- room: `design` (or `decisions`)
- title: `Thesis Draft 1 — chapter structure + provisional methodology decisions`
- body: 2–4 sentences summarising the two-chapter split, the four provisional leans, and the spec/plan paths so a future session can resume from the drawer without rebuilding context.

- [ ] **Step 4: Commit PROCESS_LOG + HANDOFF together**

```bash
git add PROCESS_LOG.md HANDOFF.md
git commit -m "thesis: PROCESS_LOG entry 35 — Draft 1 written + HANDOFF refresh"
```

- [ ] **Step 5: Verify final working tree state**

```bash
git status
git log --oneline -20
```
Expected: clean working tree; Draft 1 commits visible in log; branch ahead of origin by N commits (push decision is a separate task list).

---

## Self-review (run after writing this plan)

Already completed before saving — listed here for traceability:

1. **Spec coverage:** Spec §3 (Ch A 5 sections) → Tasks 2–6. Spec §4 (Ch B 6 sections) → Tasks 8–13. Spec §5 (outputs) → Tasks 1 + 7 + 14 + 15. Spec §6 (validation) → Task 14. Spec §7 (this draft's limitations) → consolidated into Task 14 §5 + carried in Task 15 PROCESS_LOG. Spec §8 (downstream follow-ups) → out of scope for this plan by design.

2. **Placeholder scan:** No "TBD", "TODO", "implement later" found. The placeholder strings `_(Task N)_` in chapter scaffolds are *intentional* section-stub markers that each downstream task replaces — they are visible to the writer, not silently incomplete prose.

3. **Type consistency:** Variable name forms checked: `dpc_lsa_flag`, `edpb_article_65_flag`, `iv_source`, `iv_rule`, `dv_match_basis`, `iv1_ccy`, `dv2_fine_ccy` — all match the control-cohort spec + parent design spec. DV/IV/Ctl numbering matches the proposal table.

4. **No method drift:** Plan does not introduce any methodology not already in the spec — it only structures the writing of the spec into chapter prose.
