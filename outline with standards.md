# Outline — Thesis

> **Superseded (2026-07-08):** the continuous seven-section structure of
> `draft/thesis.md` (per spec `docs/superpowers/specs/2026-07-08-thesis-full-draft-design.md`)
> supersedes the chaptered plan below, retained as history.

> Top-level structure for the full thesis (introduction through conclusion)
> plus a detailed section-by-section outline of the two drafted chapters
> (`draft/01_research_design.md` and `draft/02_data_and_protocol.md`).
>
> **Drafted** (Draft 1, skeleton depth): Chapter A and Chapter B — outlined
> in detail in the second half of this file.
> **Rough-outline only**: introduction, literature review, EU-27 background
> chapter, results, discussion, limitations, further work, conclusion. The
> top-level structure below records intended placement, rough scope, and
> the rationale for each.
>
> Chapter labels "A" and "B" are placeholders carried from the drafting
> phase; final chapter numbering will be set at compile time.

---

## Full thesis structure

The default structure for an empirical quantitative social-science MSc
thesis is the IMRaD-derived template that is standard across political
science, public policy, and applied econometric work: an introduction
establishing the puzzle and contribution, a literature chapter situating
the work and deriving testable hypotheses, methods and data chapters
describing how the study is conducted, a results chapter reporting
findings, a discussion chapter interpreting them against theory, and a
conclusion. This outline applies that template with two project-specific
adaptations.

1. **A "background" chapter sits between the literature review and the
   research-design chapter** to carry the EU-27 enforcement landscape that
   motivated the IE pivot. This is non-standard but appropriate when the
   empirical motivation for the design comes from a prior dataset. The
   chapter is descriptive only — it establishes the stylised facts (IE =
   68% of EU-27 fine value) without testing a model, so it does not
   duplicate the methods chapter.
2. **Methods (Chapter A) and Data (Chapter B) are split into separate
   chapters rather than combined.** This is conventional when the
   data-collection protocol is methodologically substantive — variable
   construction, aggregation rules, verification work — and is the more
   conservative choice given Chapter B's detail. A combined methods-and-
   data chapter is the alternative at the lower end of the MSc word-count
   range.

Percentage targets below are typical ranges, not hard quotas. Applied to
a 15,000–20,000-word MSc dissertation they are scope guidance, not gates.

### 0. Front matter
- Title page; declaration of original work; abstract (200–300 words);
  acknowledgements; table of contents; lists of tables / figures /
  abbreviations.
- *Standard practice:* required at Trinity submission. The abstract is
  the most-read part of the dissertation and warrants a separate
  revision pass after the main text is locked.

### 1. Introduction (~6–8% of word count)
- Hook + puzzle: open with the IE 68% concentration as the stylised fact
  the dissertation is built around.
- Research question (one sentence, paraphrasing Chapter A §2).
- Contribution: empirical (firm-level deep-dive on the one-stop-shop),
  methodological (Spec A / Spec B decomposition for capacity-as-
  mediator; DV2_draft for the Article 65 constraint), theoretical (a
  falsifiable joint signature for the capacity-binding conditional
  null).
- Roadmap (one paragraph naming the chapters in order).
- *Standard practice:* an empirical-thesis introduction states the
  puzzle, the RQ, the contribution, and the roadmap, in that order. It
  does not develop theory or present results — those belong in the
  literature and results chapters respectively.

### 2. Literature review and theoretical framework (~20–25%)
- Two-section template: (i) state of the field, (ii) gap + theoretical
  framework + hypothesis derivation.
- State-of-the-field clusters:
  - Regulatory capture (Stigler 1971; Carpenter & Moss 2014; Dal Bó
    2006; Culpepper 2010; Culpepper & Reinke 2014).
  - Lobbying and policy outcomes (Dür, Marshall & Bernhagen 2019; Lee
    & Liang 2025; Culpepper & Thelen 2020).
  - DPA and GDPR enforcement scholarship (Lynskey 2014; Veale &
    Borgesius 2021). [Corrected 2026-07-07, PROCESS_LOG entry 56 /
    citation-verification research: Mantelero (2017) is about the CoE
    Big Data Guidelines and does not contain a
    procedural/substantive/strategic discretion typology; the
    three-form construct below is the dissertation's own synthesis
    drawing on the regulatory-discretion literature (Galligan 1990;
    Hawkins 2002; Black 2001), and the Mantelero citation is dropped
    for this claim — see the proposal's "Literature" section and
    `references.md`.]
  - One-stop-shop / EDPB architecture: Article 56 LSA designation
    literature; the Schrems / noyb litigation record.
- Theoretical framework:
  - Three-form construct of DPA discretion: **procedural** (process,
    timing, OSS routing) / **substantive** (fine sizing, finding of
    infringement) / **strategic** (case selection, deprioritisation).
    Current lean: procedural as primary, pending supervisor input
    (Chapter A §6 open question).
  - Hypothesis derivation grounded in the framework: H1 suppression;
    H2 capacity-binding conditional null with positive joint
    signature. (H3, concentrated-scrutiny carry-over, is descoped from
    the firm-level design — PROCESS_LOG entry 54 — and is derived and
    tested only in the EU-27 backdrop chapter, where it is specified as
    that chapter's own H2.)
- *Standard practice:* in theory-driven empirical work the literature
  review and hypothesis derivation are combined into a single chapter;
  the "literature → framework → hypotheses" ordering is the
  conventional template and makes each H falsifiable on the page where
  it is introduced.

### 3. Chapter 1 — EU-27 enforcement landscape (background) (~10–12%)
- Descriptive cross-national analysis of EU-27 GDPR enforcement,
  2018–2025: fine-value, count, and processing-time distributions by
  DPA.
- Headline finding: IE = 68% of fine value (€4.04B / €5.93B); FR =
  14%; Spain leads by count (36%) but contributes only 2.3% by value.
- Country-level OLS result on the prior design; H1 (suppression) not
  supported at the country level.
- Pivot motivation: the cross-national reading averaged away the
  phenomenon; the firm-level IE deep-dive is the appropriate unit.
- Pointers to preserved EU-27 assets: `data/eu/`; EU-27 notebooks
  `eu_01_eda.ipynb` and `eu_02_ols.ipynb`.
- *Standard practice:* a descriptive "background" chapter sitting
  between the literature review and the research-design chapter is
  defensible when the empirical motivation for the design comes from
  a prior dataset and would otherwise be relegated to an appendix.
  Convention is to keep it strictly descriptive — no models, no tests
  — so it does not duplicate the methods chapter.

### 4. Chapter A — Research Design (~12–14%) [DRAFTED — see detail below]
- Six sections: motivation; RQ + hypotheses; unit / sample /
  geography / time; methodology and estimation strategy; provisional
  decisions pending supervisor input.
- *Standard practice:* the design chapter covers unit of analysis,
  sample definition, time window, identification strategy, and the
  key estimation choices. It is the methodological centre of the
  dissertation and is the chapter most often pre-registered or
  externally reviewed before results.

### 5. Chapter B — Data and Analysis Protocol (~15–18%) [DRAFTED — see detail below]
- Six sections: variables and sources; data collection; control-cohort
  panel; Big Tech panel; analysis protocol; known limitations.
- *Standard practice:* the data chapter documents every source, every
  aggregation rule, and every coverage limitation a replicator would
  need. The analysis-protocol subsection pre-registers Stages 1
  (descriptive) / 2 (inferential) / 3 (robustness) so the reporting
  order is fixed before any result is computed.

### 6. Results (~15–18%)
- **Stage 1 — Descriptive.** Per-firm enforcement count and total fine
  value stratified by `dpc_lsa_flag` (Ctl5) and by sample (Big Tech /
  cohort); coverage tables; data-availability matrix per firm-year
  cell.
- **Stage 2 — Inferential.** PPML estimates for Spec A (without Ctl2)
  and Spec B (with Ctl2 + Ctl3) across pooled / firm-FE + year-FE /
  RE specifications; wild-cluster-bootstrap CIs; convergence-in-sign
  verdict per the 80% CI overlap test pre-registered in Chapter A
  §6(b); H1 / H2 verdicts (H3 is descoped from the firm-level design —
  entry 54 — and reported only in the Chapter 1 backdrop).
- **Stage 3 — Robustness ladder** per Chapter B §5: **R1–R22** as executed
  (full item-by-item reconciliation of every promised ladder item against
  its executed rung or documented retirement in PROCESS_LOG entry 55,
  2026-07-07). Superseded/retired items from the original protocol:
  "firm-years with missing CRO filings excluded" → superseded by R10's
  confirmed-zero encoding + the declared 2018–2024 IV2 window;
  "alternative footprint composites" → retired in favour of R13
  (staffed-receipts) + R14 (all-holding exclusion); "domestic-only DV
  dropping cross-border OSS" → moot (all 19 primary-DV1 Big Tech decisions
  are cross-border per the DPC decisions census); "DV2_draft on the
  IE-LSA subset" → descriptive table only, N = 3, never an estimated rung.
- **Visualisation.** Coefficient tables per spec; specification-curve
  plot across the ladder.
- *Standard practice:* descriptive → inferential → robustness is the
  standard reporting order in econometrics-flavoured empirical work.
  The results chapter *reports* findings; it does not interpret them.
  Interpretation belongs in Discussion.

### 7. Discussion (~12–15%)
- Headline interpretation: H1 / H2 verdicts read against the
  capture-vs-capacity-binding theoretical contest from Chapter 2 (H3's
  concentrated-scrutiny verdict is the Chapter 1 backdrop's own finding,
  discussed there — not re-litigated here).
- Spec A vs Spec B gap: the indirect-via-capacity bound interpreted
  qualitatively, with reference to DPC budget and staffing
  trajectories (ICCL reports; Schrems / noyb litigation record;
  EDPB pan-DPA reports).
- Article 65 channel: DV2 vs DV2_draft compared qualitatively on the
  three Meta firm-years where both amounts are public (N = 3,
  descriptive only — entry 55); read as context on how far Article 65
  review moved the DPC's draft amounts, not as an evidentiary
  convergence test.
- Dual-denominator: IV2 vs IV2_gdp convergence / divergence as
  evidence on where in the IE economy the footprint–enforcement
  gradient lives.
- **DPC opacity as a finding (FOI refusal).** The DPC's refusal of the
  FOI request (FOI-2026-28, 1 June 2026) is not merely a data-collection
  setback but primary-source evidence for the thesis. The DPC is
  statutorily excluded from the Freedom of Information Act 2014 except for
  records of its own *general administration* (Schedule 1, Part 1(f); OIC
  precedent *Ms X and DPC*, OIC-148534-B8S7P2) — i.e. the regulator that
  acts as Lead Supervisory Authority for most of the EU's largest platforms
  sits outside the State's principal transparency statute for precisely the
  enforcement records an external auditor would need to scrutinise its
  discretion. This strengthens, rather than weakens, the thesis's
  motivation: it is direct evidence on the accountability architecture of
  the one-stop-shop, it explains why enforcement intensity must be inferred
  from the public traces the regulator does leave, and it connects to the
  noyb / ICCL critique of DPC opacity and to one-stop-shop reform debates
  (2024 Commission GDPR report). Read alongside the capacity-binding
  reading: a regulator that is both under-resourced and structurally opaque
  is harder to hold to account regardless of whether under-enforcement is
  capture or capacity.
- Case-study material:
  - Centric Health December 2019 ransomware incident →
    complaint→decision overlay ≈ 37 months as a publicly verifiable
    anchor independent of any DPC cooperation (per `data/web_artifacts/`).
  - Meta Article 65 cases (Binding Decisions 2/2022, 3/2022, 4/2022,
    1/2023) as constrained-discretion exemplars.
- *Standard practice:* the discussion chapter ties results to theory
  plus qualitative material; it is where the dissertation makes its
  contribution explicit. It does not re-litigate the methodology.

### 8. Challenges and limitations (~5–7%)
- Limitations are either folded into the discussion chapter or given
  their own chapter; the standalone treatment is more common in
  quantitative work where limitations are extensive and benefit from
  their own structure.
- Recommended grouping:
  - **Data limitations:** cluster smallness (N = 13 firms); FOI
    refused on jurisdictional grounds (DPC statutorily outside the FOI
    Act for enforcement records) — DV4 dropped to descriptive, DV3
    redefined to inquiry-duration, DV2_draft bounded to the Article 65
    corpus; DV1 / DV2 corroborated against the DPC decisions database;
    Centric IE coverage gap; 2025 filing-lag sparseness; cohort
    N = 4 vs original 8–10 target.
  - **Identification limitations:** capacity-as-mediator yields a
    qualitative bound, not a structural decomposition; lobbying-IV
    reverse causality (Moderate #7 parked); footprint IV
    multicollinearity (Moderate #6 parked); multiple testing across
    the robustness ladder (Moderate #11 parked).
  - **Generalisability limitations:** IE-LSA specificity (the 4
    non-IE-LSA firms serve as falsification, not as a parallel
    universe); 2018–2025 time-window scope; Big Tech selection (DMA
    gatekeepers + DSA-only VLOPs, not the digital sector at large).
- Chapter B §6 enumerates these in data-protocol form; this section
  restates them in dissertation-narrative form.
- *Standard practice:* limitations are required, and the convention
  is to acknowledge each limitation *and* state what would be
  required to overcome it. The "limitations as honest disclosure"
  framing is preferred to "limitations as apology."

### 9. Further research / future work (~3–5%)
- Items already identified:
  - Lagged lobbying-IV structure (Moderate #7 carried as research
    agenda).
  - Specification-curve formalisation across the robustness ladder
    (Moderate #11 carried as research agenda).
  - Entity-continuity update for Apple State Aid / ByteDance / X
    Corp / PDD / SHEIN restructures (Big Tech panel re-pull, in
    progress).
  - Substantive-discretion DV variant (depending on supervisor input
    on the discretion construct).
  - Article 60 cooperation-procedure draft amounts — unobtainable
    under the current FOI exclusion; would extend DV2_draft beyond the
    Article 65 corpus only via DPC voluntary disclosure or a change to
    the FOI Act's treatment of the DPC.
  - Cross-LSA comparison: CNPD (Luxembourg) and AP (Netherlands) as
    parallel LSAs with their own footprint-enforcement patterns.
- *Standard practice:* the future-work section converts identified
  limitations into research-agenda items, positioned as natural
  extensions of the dissertation's scope rather than apologetic
  patches. It is read by examiners as evidence that the author
  understands what the dissertation does *not* do.

### 10. Conclusion (~3–5%)
- Mirror the introduction's structure: RQ recap → empirical answer →
  contribution → broader implications.
- Implications for:
  - Regulatory-capture theory at the firm-LSA level (vs the
    country-level scale at which the literature has historically
    operated).
  - GDPR enforcement policy debate: DPC capacity-binding; one-stop-
    shop reform proposals in the 2024 European Commission GDPR
    report.
  - The EDPB Article 65 architecture as a discretion-constraint
    channel.
- *Standard practice:* the conclusion is the shortest substantive
  chapter. It does not introduce new evidence and does not relitigate
  limitations. The convention is to mirror the introduction so the
  reader closes the loop on the puzzle that opened the dissertation.

### 11. References (separate file: `references.md`)
- Single bibliography for the dissertation.
- Draft-1-scoped verified subset in `draft/references.md`; master
  `references.md` carries the full reference list with five DOIs
  still pending verification (task #3 from the 2026-05-22 citation
  pass).

### 12. Appendices
- A: Variable definitions + per-firm IV1 / IV3 aggregation rules.
- B: Control-cohort verification methodology + per-firm corporate-
  group exports.
- C: DPC FOI letter as sent + DPC refusal (Our Ref FOI-2026-28, 1 June 2026).
- D: Full coefficient tables for the robustness ladder.
- E: PROCESS_LOG excerpt with load-bearing decision entries (the
  pivot decision, the cohort lock, the capacity-as-mediator
  reframe).
- *Standard practice:* appendices carry replication materials and
  detailed tables that would overload the main text. They are
  optional but support the reproducibility expectations that have
  become standard at the MSc level in quantitative social science.

---

## Chapter A — Research Design (detailed outline)

### A.1 Motivation
- EU-27 panel returned a striking empirical regularity: Ireland alone holds 68% of EU-27 GDPR fine value (€4.04B of €5.93B); France a distant second at 14%; Spain leads by *count* (36% of EU-27 actions) but contributes only 2.3% by value.
- The country of most cases is therefore not the country of most value; any cross-national reading risks averaging away the phenomenon.
- Mechanism is institutional, not behavioural: GDPR Article 56 / one-stop-shop routes cross-border complaints to the LSA in the firm's EEA main establishment.
- Nine of the thirteen study firms — Alphabet, Apple, Meta, Microsoft, ByteDance, X Corp, Pinterest, PDD/Temu, Roadget/SHEIN — list IE main establishment; DPC is therefore their LSA.
- Justifies the firm × year deep-dive developed in the rest of the chapter.

### A.2 Research question and hypotheses
- **RQ.** Does Big Tech's economic footprint in Ireland predict the intensity of GDPR enforcement actions against those firms by the Irish Data Protection Commission?
- **Footprint** = composite of IE-domiciled turnover, IE employment, and lobbying.ie activity (variables in Ch B §1).
- **Intensity** = composite of enforcement count, total fine €, and processing time (inquiry-duration). Conversion ratio dropped to descriptive after the DPC refused the supporting FOI request (Ch B §2, §6).
- **H1 — Suppression.** β_footprint < 0 in Spec A (total effect). The capture reading.
- **H2 — Capacity-binding (conditional null).** Joint signature: β_footprint ≈ 0 ∧ β_capacity > 0 in Spec B (direct effect, with Ctl2 capacity + Ctl3 case complexity). *Both* required for H2 to be substantively supported; a footprint-coefficient null alone is consistent with low power, mismeasurement, or capacity mis-specification.
- **H3 — descoped to the EU-27 backdrop chapter (PROCESS_LOG entry 54, 2026-07-07).** The concentrated-scrutiny carry-over hypothesis (enforcement intensity rising with EU-wide regulatory salience regardless of firm-level footprint) is retired from the firm-level design: its post-GDPR period dummy is degenerate on a 2018–2025 panel (≡ 1 throughout), the Ch A prose contradicted its own formal signature, and the 88.5%-zero firm-level DV1 panel (92/104 cells) is ill-suited to a period-interaction test. H3 is tested only in the EU-27 backdrop chapter, where it is specified as that chapter's own H2. The firm-level design tests H1 and H2 only.
- **Scope across panel.** H1 and H2 apply only to the 9 IE-LSA firms (the channel of DPC discretion). The 4 non-IE-LSA firms (Amazon LU, Booking NL, Snap GB, Alibaba NL) serve as a within-panel structural contrast group (term corrected from "falsification group" — the group's DV is structurally zero by LSA assignment, so no specification could register a falsification failure). Inferential firm-FE reads identify on the IE-LSA subset; cross-firm pooled reads use the full sample with `dpc_lsa_flag` (Ctl5) as a control.

### A.3 Unit, sample, geography, time
- **Unit.** Firm × year. A *firm* is the aggregate of all IE-domiciled legal entities operating under one ultimate parent (Orbis GUO + CRO successor tracing).
- **Aggregation rule.** Sum across IE-domiciled entities as the default IV1 / IV3 rule; per-firm exceptions (consolidated where the parent files in IE; standalone-sum where the corporate group is transnational) documented in Ch B §3.
- **Primary sample.** 13 EU-designated firms: 7 DMA gatekeepers (Alphabet, Amazon, Apple, Meta, Microsoft, ByteDance, Booking) + 6 DSA-only VLOPs (X Corp, Snap, Pinterest, Alibaba, PDD, Roadget). 9 IE-LSA / 4 non-IE-LSA (per A.2 scope).
- **Comparison cohort.** 4 IE-domiciled non-Big-Tech controllers, rule-built from the GDPR Enforcement Tracker:
  - Bank of Ireland Group plc (`IE593672`, IE-parent)
  - Centric Health under Primary Slainte (`IE616838`, IE-parent)
  - VIEC Holdings under Newco Emera (`FR879579852`, FR-parent)
  - Vodafone Ireland under Vodafone Group plc (`GB01833679`, UK-parent)
- Cohort verified 2026-05-18 against Orbis per-firm corporate-group exports; zero cohort-only mismatches (PROCESS_LOG entry 32).
- Cohort N = 4 below original 8–10 target — addressed in §6(d) and Ch B §6.
- **Time.** 2018–2025, aligned to the GDPR effective date.
- **Panel size.** 13 × 8 = 104 primary firm-years + 4 × 8 = 32 cohort firm-years = **136 firm-year cells**.

### A.4 Methodology — estimation strategy
- **Three specifications side-by-side**, reported jointly, *not* collapsed:
  1. Pooled (cross-firm reading).
  2. Firm-FE + year-FE (within-firm reading; identifies year-over-year change).
  3. Random effects.
  Hausman test reported for transparency but *not* used as a gate (Hausman 1978; Wooldridge 2010, ch. 10) — statistically underpowered at N = 13 firm clusters; spec choice is interpretive.
- **Primary estimator.** Poisson PPML for both DV1 (count) and DV2 (€). Driven by 60–70% zero-inflation regime expected in the IE panel (9 of 13 firms received zero IE-issued fines across 2018–2025 in the prior EU-27 panel).
- **Robustness estimators.** OLS log(y+1) (with Chen & Roth 2024 caveat) for backwards-comparability with the EU-27 work; negative binomial (Cohn, Liu & Wardlaw 2022) as count-data robustness.
- **Inference.** Wild-cluster bootstrap (MacKinnon & Webb 2018) for all reported SEs. N = 13 is below the asymptotic regime for cluster-robust inference; wild-cluster bootstrap is the remedy at this scale, not a transcendence of it (residual concern preserved in Ch B §6).
- **Capacity-as-mediator decomposition (the central methodological move).** DPC capacity (Ctl2) is treated as a *mediator* between footprint and enforcement, not as an exogenous control — the regulatory-capture literature (Stigler 1971; Carpenter & Moss 2014) predicts captured regulators are partly under-resourced by political design, and exogenous-control framing absorbs the very mechanism the dissertation tests (M-bias; Cinelli, Forney & Pearl 2024).
  - **Spec A.** Without Ctl2. Total effect of footprint on enforcement. Primary spec for the H1 test.
  - **Spec B.** With Ctl2 + Ctl3. Direct effect. Primary spec for the H2 conditional-null test.
  - **β_total − β_direct gap.** Lower bound on the indirect effect of footprint operating through capacity. The dissertation reports the bound and interprets the gap qualitatively; it does *not* claim to identify the structural decomposition of capture vs capacity-binding from observational data alone.
- **Article 65 robustness.** Under GDPR Article 65, EDPB binding decisions may impose adjustments on the LSA's draft. Several of the largest IE-issued fines (Meta 2022/2023 in particular) resulted from EDPB-imposed upgrades rather than the DPC's unconstrained choice. The chapter therefore codes:
  - **Ctl6** (`edpb_article_65_flag`) per firm-year decision.
  - **DV2_draft** [Corrected 2026-07-07, entry 55]: DPC's draft fine, populated for exactly 3 Big Tech firm-years (Meta 2021–2023) where a published binding decision documents both draft and final amounts — not "equal to DV2 elsewhere." Reported as a descriptive table (entry-50 decision 3), not run through the H1/H2 inferential grid; DV2 vs DV2_draft is compared qualitatively on those 3 rows.
  - Cited to EDPB Binding Decisions 2/2022, 3/2022, 4/2022, and 1/2023.

### A.5 Alternative explanations and residual identification threats
- Three alternative readings of an H1-consistent finding that the design must engage explicitly:
  - **Complaint composition (selection on complaint quality).** Larger firms may attract a different mix of complaints — vexatious filers, data-subject confusion, opportunistic legal probes — that would depress a conversion ratio without any actual under-enforcement. A sharp test needs per-controller disposition data, which the DPC does not publish and the refused FOI could not obtain (statutory FOI exclusion; Ch B §2); the confounder cannot be closed empirically and is carried into the discussion against the noyb / ICCL litigation record on DPC complaint triage. It bears less directly on the headline DVs the design estimates (count, fine value), which do not divide by a complaint denominator.
  - **Time-varying firm-level unobservables.** Firm-FE absorb time-invariant heterogeneity; within-firm change in compliance posture, legal-team scale, or data-processing practice across 2018–2025 is not absorbed. The within-panel structural contrast group (4 non-IE-LSA firms) isolates threats operating through DPC discretion from threats operating through any DPA; a confound that pushes all DPAs the same way would survive.
  - **Reverse causality from enforcement to lobbying.** Mechanically bounded (lobbying.ie returns are thrice-yearly with a reporting lag) but not zero. Carried as a known limitation (Ch B §6); lagged-IV robustness named as further work.
- **What the design rules out:** time-invariant firm-level confounding (firm-FE); cross-DPA culture confounding within the IE-LSA subset (LSA constant); DPC-capacity confounding of H1 (Spec A / Spec B decomposition); aggregate political-salience confounding absorbed by year-FE (not tested as a named hypothesis at the firm level — H3 is descoped to the EU-27 backdrop chapter, entry 54).
- **What it does not:** structural decomposition of capture vs capacity-binding from observational data alone — the β_total − β_direct gap is a bound, not a structural estimate. Discussion chapter interprets the gap qualitatively against DPC budget / staffing material (ICCL; Schrems / noyb litigation record) and the Article 65 binding-decision corpus.
- *Standard practice:* a methodology chapter that does not pre-empt the most obvious alternative explanations of an H1-consistent finding gives the reader (and the examiner) the work of generating them. Naming the alternative reading, the threat to identification, and what the design rules out vs. carries as residual is the conventional move; it sets up the discussion chapter to engage them substantively rather than reactively.

### A.6 Decisions provisional pending supervisor input
Four methodology choices currently open and discussed at current lean rather than carried as open items. Each is flagged provisional pending supervisor input.

- **(a) Cohort case-control sampling on the DV.** The cohort selection rule conditions on the DV (controllers named in the Enforcement Tracker as DPC fine recipients), so inclusion in an inferential pooled spec contaminates identification. *Current lean:* drop the cohort from the inferential pooled spec entirely; use as descriptive context + within-LSA-class falsification baseline. *Alternatives:* IPW; redraw cohort by random sampling from the IE-controller population.
- **(b) Divergence-handling protocol for convergence-in-sign.** The proposal commits to "convergence in sign" between pooled and firm-FE specs for an H1 claim to hold but did not specify how to handle divergence. *Current lean:* pre-register an 80% wild-cluster-bootstrap CI overlap rule; non-overlap → "uninformative" and H1 / H2 defers to a stratified per-cluster reading on `dpc_lsa_flag` × sample. *Alternatives:* Mundlak (1978) auxiliary-regression test; elevate firm-FE to primary and treat pooled as descriptive.
- **(c) BOI Leopardstown CLG inclusion in IV1 / IV3.** `IE087370` is a Company Limited by Guarantee — non-commercial vehicle, doesn't declare turnover or employee count in the comparable form that drives the IE-receipts and IE-employment IVs. *Current lean:* exclude from BOI's IV1 / IV3 with a Ch B §3 footnote; the BOI cohort row remains a consolidation of the commercial entities.
- **(d) Activate cohort rule (b) zero-fine controls.** Cohort N = 4 below the original 8–10 target. Rule (b) supplementation would draw zero-fine controls from largest IE-domiciled corporates by Orbis turnover. *Current lean:* accept N = 4 for Draft 1 — under §6(a) the cohort is descriptive-only, so additional zero-fine controls would not change inferential power; supervisor input on (a) may shift the calculus.

---

## Chapter B — Data and Analysis Protocol (detailed outline)

### B.1 Variables and sources
- Layer summary: **4 DVs · 7 IVs · 6 controls** (table in Ch B §1).
  - DV1 enforcement count · DV2 fine € · DV3 processing time (inquiry-duration) · DV4 conversion ratio (descriptive only — FOI refused, no public complaint denominator).
  - DV2_draft (robustness): DPC's draft fine pre-EDPB / Article 60 adjustment.
  - IV1 IE receipts · IV2 IE receipts / IE GNI\* (primary) · IV2_gdp IE receipts / IE GDP (robustness) · IV3 IE employment · IV4 lobbying activity · IV5 lobbying reach · IV6 EU TR lobbying spend (carry-over robustness).
  - Ctl1 global firm size · Ctl2 DPC capacity (budget + headcount) · Ctl3 OSS share · Ctl4 year FE · Ctl5 `dpc_lsa_flag` · Ctl6 `edpb_article_65_flag`.
- **Dual denominator for IV2 (primary GNI\*, robustness GDP) — rationale.** Headline IE GDP is inflated by IP-asset relocations and aircraft-leasing balance-sheet effects to the point of statistical incomparability across years (2015 26% discontinuity = the "leprechaun economics" episode). Modified GNI\* strips this multinational-distortion component and is the standard macro denominator for IE analyses. But this is a firm-level study in which the multinational receipts *are themselves the subject* — stripping the IP-relocation component from the denominator risks circularity with the H1 capture reading. IV2 therefore reported with both denominators side-by-side; convergence = robust evidence; divergence = a substantive finding about where in the IE economy the gradient lives.
- **Currency held as-found.** IV1 in native Orbis unit (`th USD`) with per-cell `iv1_ccy` provenance; DV2 in source currency with `dv2_fine_ccy`. DPC fines are recorded in euro in the decisions database, fixing the DV2 basis; common-currency conversion of IV1 is deferred to panel assembly and no silent USD↔EUR conversion enters the data layer.

### B.2 Data collection (9 sources)
- **GDPR Enforcement Tracker** (DV1, DV2). Secondary source; [Corrected 2026-07-07, entry 55] reconciled row-by-row against the independently-enumerated, fully-cited `dpc_decisions_census.csv` (27 concluded decisions; all 17 sample firms searched, 8 appear as controllers) — DV1/DV2 are tracker × census-reconciled; primary-source verification of cohort fines is a separate follow-up (see §3).
- **EDPB OSS register** (DV3 decision dates for cross-border cases). Publishes decision dates but not complaint-receipt dates.
- **DPC decisions database** (DV1, DV2, DV3, DV2_draft). dataprotection.ie/en/dpc-guidance/decisions — official searchable register of named-controller decisions, fines, status, corrective powers. Reconciles the Enforcement Tracker for DV1/DV2 and supplies inquiry-commencement + decision dates for DV3. The public substitute the DPC itself pointed to in refusing the FOI.
- **DPC FOI — refused (1 June 2026, Our Ref FOI-2026-28).** Sent 2026-05-18; 17 controllers; 7 record items (complaint counts/dates, dispositions, OSS/LSA status, Article 60/65 draft-fine records). Refused **in full** on jurisdictional grounds: under Schedule 1, Part 1(f) FOI Act 2014 the DPC is outside the Act except for records of its own general administration; complaint-handling statistics are not general administration (OIC precedent *Ms X and DPC*, OIC-148534-B8S7P2). Statutory exclusion, not discretionary — no appeal pursued. DV layer reconstructed from public sources; refusal itself becomes a discussion-chapter finding on OSS opacity.
- **EDPB Article 65 binding decisions** (Ctl6 + DV2_draft). Standalone published decisions cross-referenced with Enforcement Tracker.
- **CRO / Orbis** (IV1, IV3). Per-firm aggregation rules locked 2026-05-11 (per Ch B §3); cohort verified 2026-05-18 against per-company corporate-group exports.
- **lobbying.ie** (IV4, IV5). Standards in Public Office Commission lobbying register. Unified collection across 17 firms pending. *If incomplete or onerous, these IVs may be dropped.*
- **EU Transparency Register / LobbyFacts** (IV6, robustness). Carry-over from EU-27 design. *If incomplete or onerous, these IVs may be dropped.*
- **DPC annual reports + EDPB** (Ctl2 capacity). DPC publishes annually; EDPB cross-fills.
- **CSO modified GNI\* + headline GDP** (IV2 / IV2_gdp denominators). National Income and Expenditure annual release.

### B.3 Control-cohort panel: composition, verification, currency, follow-up
- **Composition.**
  - Bank of Ireland: `IE593672` C2 consolidated; €1,213,000 across 2 fines (2022 + 2023).
  - Centric Health: `IE473446` operating, `IE616838` Primary Slainte GUO; €460,000 (2023).
  - VIEC: `IE651489` Holdings, `FR879579852` Newco Emera GUO; €100,000 (2022).
  - Vodafone Ireland: `IE326967`, `GB01833679` Vodafone Group plc GUO; €1,400 (2021).
- **Verification.** Independent Orbis re-pull 2026-05-18 against all four corporate-group views; 0 cohort-only mismatches (re-pull is a strict superset). Two rules locked in the process: edge `n.a.` direction retained as controlled (otherwise would drop the VIEC anchor); deduplication is to unique BvD identifier, not to legal-name string. SUPERSEDES the earlier "IE616838 stale / incorrect" claim — recorded GUO is valid.
- **Per-firm IV1 / IV3 aggregation rules.** Locked 2026-05-11.
  - BOI: C2 consolidated, drops `IERC000206` duplicate.
  - Centric: standalone sum across IE-domiciled operating entities (avoids transnational contamination from 11 DE-MVZ + 1 NL holding under Primary Slainte's consolidated perimeter).
  - VIEC: C1 consolidated (entirely IE-domiciled tree).
  - Vodafone Ireland: standalone sum across 6 IE entities; SPVs carry `n.a.` employees by construction, recorded as such not imputed.
- **Centric gap-fill (2026-05-20).** FY2018 captured: `IE473446` (turnover 27,726,283 th USD; 222 employees) + `IE430319` Primacare (7,883,758 / 72); `iv_source = gapfill_2026-05-19`. FY2019–2025 = documented abridged-accounts coverage gap, recorded as `n.a.`, not imputed. Soursop confirmed pure-holding (omitted); 3 further light-touch entities confirmed not in Orbis.
- **Currency.** Held as-found per §1.
- **Primary-source DV2 verification follow-up.** Booked for the 5 cohort fines: BOI 2022-04-05 (€463K) + 2023-02-27 (€750K "BOI 365"); Centric 2023-01-23 (€460K); Vodafone 2021-09-07 (€1.4K); VIEC 2022-12-22 (€100K). Centric €460K already partially primary-sourced via centrichealth.ie/dpc-inquiry-update (archived 2026-05-11 to `data/web_artifacts/`), which reveals a December 2019 ransomware incident at acquired Primacare GP practices as the underlying basis — a complaint→decision overlay ≈ 37 months, a publicly verifiable anchor independent of any DPC cooperation.

### B.4 Big Tech panel: coverage discovery vs coverage existence
- **April 2026 corporate-tree pull.** `data/eu/orbis/bigtech_eu_subsidiaries.csv` identified **37 IE-domiciled subsidiaries across all 13 parents**, with at least one IE entity for each.
- **Quick-search shortfall.** A current Orbis quick-search surfaces only 15 of those 37 BvD identifiers. Six parents (Alphabet, Booking, ByteDance, X Corp, PDD, SHEIN) return zero IE subsidiaries by quick-search; Apple returns only 1 of 7 (IC Mask Design; the three Double-Irish entities — Apple Operations International, Apple Distribution International, Apple Sales International — are absent from the quick-search index).
- **Interpretation.** The quick-search shortfall is a **discovery-method artefact**, not a substantive loss of IE footprint. The corporate-group export method (which produced the April pull and was validated on the 4 control firms in PROCESS_LOG entry 32 with zero cohort-only mismatches) reaches the entities quick-search excludes. The dissertation's data layer uses corporate-group export, *not* quick-search.
- **Driver of the shortfall.** Recent corporate-structure events: Apple State Aid CJEU Sept 2024 → entity restructure; ByteDance 2023 European corporate map; X Corp post-Musk evolution; PDD / SHEIN platform restructures. The substantive task is an entity-continuity update — which IE entities have been dissolved, renamed, or successor-traced since April 2026 — and is part of the dissertation's unit-aggregation story (Ch A §3), not a question of whether IE entities exist.
- **Resolution method.** Per-parent corporate-group exports, same column set + Yearly history 2017–2026, saved per-parent to `data/eu/orbis/bigtech_company_books/`. Priority order: 6 zero-coverage parents first; then Apple; then Microsoft + Meta as method controls.
- **LSA partition.** `dpc_lsa_flag` (Ctl5) tags 9 IE-LSA firms (Alphabet, Apple, ByteDance, Meta, Microsoft, X Corp, Pinterest, PDD, Roadget); 4 non-IE-LSA (Amazon, Booking, Snap, Alibaba). LSA assignment sourced from EDPB OSS register + each firm's corporate filings on EEA main establishment — *not* Orbis. A firm's LSA under Article 56 turns on declared EEA main establishment, not on the count / composition of its IE subsidiaries returning in Orbis on a given day; the quick-search shortfall therefore does not affect the partition.
- **Status.** Build in-progress at Draft 1; does not block this draft (the analysis chapter is the protocol, not the results). Draft 2 will report panel completion status. The entity-continuity update is scope of Draft 2 panel-build work, not a known limitation of the protocol itself.

### B.5 Analysis protocol
- **Stage 0 — Panel assembly.** Control-cohort panel built and validated (32 rows × 24 cols; assembler idempotent; read-only on `data/ie/orbis/`; 7 pytest green; PROCESS_LOG entry 31). Big Tech panel pending per-parent corporate-group exports (§4). IV4 / IV5 lobbying columns pending unified lobbying.ie collection. IV2 / IV2_gdp pending CSO downloads and the currency-basis decision. Gaps reported as `n.a.` with per-cell provenance — not imputed.
- **Stage 1 — Descriptive.** Per-firm enforcement count and total fine value reported by `dpc_lsa_flag` and by sample (Big Tech / cohort) *before* any inferential pass. Coverage tables per firm-year cell. Stratified reporting is deliberate: makes the structural-zero pattern for the 4 non-IE-LSA firms visible in the data layer rather than buried inside an estimator that "handles zeros."
- **Stage 2 — Inferential.** Three specs (pooled / firm-FE + year-FE / random effects) estimated by Poisson PPML for DV1 and DV2. **[Corrected 2026-07-07, entry 55]** Pooled and RE run on **all 13 Big Tech firms** with `dpc_lsa_flag` (Ctl5) entered as a control, not as a sample filter; only firm-FE narrows the estimation sample, and mechanically (Poisson PPML drops all-zero-outcome firms; the DV1 firm-FE cells retain 5 firms, the DV2 firm-FE cells 4), not by an IE-LSA-only design choice. Spec A (without Ctl2) for the H1 total-effect reading; Spec B (with Ctl2 + Ctl3) for the H2 direct-effect conditional-null reading — **on Ctl3 (Mod 25):** constant at 1.0 across every Big Tech firm-year (all concluded decisions are cross-border), so "conditional on case complexity" is vacuous within Big Tech; complexity conditioning is only substantive in the combined Big-Tech-plus-cohort sample (R6), where Ctl3 is the Big-Tech-vs-control `bigtech_contrast` dummy. Wild-cluster-bootstrap CIs for every estimate. Convergence-in-sign operationalised by the 80% bootstrap-CI-overlap test pre-registered in Ch A §6(b).
- **Stage 3 — Robustness ladder** (executed, R1–R22; full reconciliation in PROCESS_LOG entry 55): R1 OLS log(1+y); R2 negative binomial (profiled α); R3 IV2_gdp alongside IV2 (dual-denominator rule); R4 Apple excluded (consolidated-scope); R5 press-sourced Ctl1 excluded; R6 combined Big-Tech-plus-cohort sample; R7 pooled Spec A + year FE; R8 DV3 exploratory OLS (descriptive); R9 Ctl2 = log(headcount); R10 pre-encoding NaN sensitivity; R11–R12 capacity-vs-trend falsification; R13 staffed-receipts IV2; R14 all-holding exclusion; R15 decomposed A/A+Ctl1/A+Ctl2/B common sample; R16–R17 lagged/lead lobbying; R18 home-LSA placebo; R19 X Corp post-Musk exclusion (the executed form of the originally-promised "X Corp post-Musk exclusion" item); R20 leave-one-firm-out on DV2 firm-FE cells; R21 adoption-year DV basis; R22 raw-EUR unit-dependence check. Three originally-promised items are retired/moot rather than run as rungs: "exclusion of firm-years missing CRO filings" (superseded by R10 + the declared 2018–2024 IV2 window), "alternative footprint composites" (retired in favour of R13/R14), and "domestic-only DV dropping cross-border OSS cases" (moot — all 19 primary-DV1 Big Tech decisions are cross-border per the DPC decisions census). DV2_draft remains a descriptive table (N = 3), never promoted to this ladder.
- **DV3 / DV4 after the FOI refusal.** The DPC refused the FOI in full (1 June 2026; §B.2), removing the only route to complaint-receipt dates and per-controller complaint counts. **DV4 dropped** from the inferential design (no public denominator; descriptive only). **DV3 re-specified** to inquiry-commencement → decision (public endpoints), with a complaint→decision overlay where disclosed. The public-data design (DV1, DV2, redefined DV3, DV2_draft) is the design of record; the FOI fallback resolved on receipt of the refusal.

### B.6 Known limitations
Distinct from limitations of Draft 1 itself (skeleton depth; absent results — those are in the design spec).

1. **Cluster smallness.** N = 13 below the asymptotic regime; wild-cluster bootstrap is remedy not transcendence; over-rejection at N ≤ 15 is documented and preserved as a residual concern in the discussion chapter.
2. **Slow-moving CRO IVs.** Year-over-year variation in IE turnover / employment is small; within-firm identification in firm-FE is correspondingly limited. Lobbying.ie returns are more time-variable and expected to carry the bulk of within-firm identifying signal for the lobbying components.
3. **Structural near-zero DV for non-IE-LSA firms.** ~32 of 104 primary cells. Handled by Ctl5 partition + the within-panel falsification framing.
4. **Centric IE coverage gap.** FY2019–2025 abridged-accounts; cohort row is a lower-bound estimate of IE footprint; FY2018 gap-filled; other years recorded as `n.a.` not imputed.
5. **FOI refusal (DV4 dropped · DV3 redefined · DV2_draft bounded).** DPC outside the FOI Act for enforcement records (Schedule 1 Part 1(f); §B.2). DV4 lost as inferential variable (no public complaint denominator) — descriptive only; DV3 measures inquiry duration, not citizen-side complaint latency; DV2_draft reaches only the escalated Article 65 subset. Central RQ (footprint → count + fine value) unaffected. Refusal itself a discussion-chapter finding on OSS opacity.
6. **DV1 / DV2 corroboration.** Control-cohort DV1 / DV2 originate in the Enforcement Tracker (secondary, crowd-maintained); independent corroboration now comes from the DPC decisions database (official register) against which every panel cell is cross-checked, plus primary-source verification of the 5 cohort fines (§3).
7. **Filing-lag sparseness in 2025.** Expected given CRO filing lag; DV1 / DV2 carried from Tracker; IV1 / IV3 sparse; not imputed.
8. **Cohort N = 4 below original 8–10 target.** Functions as descriptive + falsification baseline, not an independently-powered inferential panel. Activation of zero-fine-controls supplementation deferred per Ch A §6(d).
9. **Endogenous DPC capacity to lobbying.** Spec A / Spec B decomposition bounds the capacity-mediated indirect channel but does not identify the structural decomposition of capture vs capacity-binding from observational data alone. Qualitative interpretation in the discussion chapter draws on ICCL reports and the Schrems / noyb litigation record on DPC budget and staffing trajectories.
10. **EDPB Article 65 constrains DPC discretion in cross-border cases.** [Corrected 2026-07-07, entry 55] DV2_draft is the discretion-relevant variant but is populated for only 3 Big Tech firm-years (Meta 2021–2023) and is reported descriptively, not run through the inferential grid; the DV2 / DV2_draft comparison on those 3 rows is read qualitatively, not as a statistical convergence test.

---

## Cross-chapter pointers

- **Pivot history.** PROCESS_LOG entry 27 (the 2026-05-03 pivot decision) + entry 28 (deferred-cascade follow-on, IE+ES framing correction, LSA partition).
- **Post-Draft-1 revisions.** PROCESS_LOG entries 36 (dual IV2 denominator), 37 (FOI coverage reframe), 38 (Ch B §4 reframe — discovery vs existence), 39 (citation pass + Cohn DOI correction), 40 (FOI refused → public-data reconstruction; supersedes 37's FOI framing).
- **Design spec.** `docs/superpowers/specs/2026-05-20-thesis-draft-1-design.md` — carries a post-Draft-1 supersession header pointing to entries 36–39.
- **Standalone proposal.** `proposals/Dissertation_Proposal_IE_Pivot_Novotny_25377750.md`.
- **References.** `draft/references.md` (Draft-1-scoped, verified DOIs / ISBNs).
