**Dissertation Project Proposal**

Sarah Novotny

*MSc Political Science*

*May 2026*

# **Inside the One-Stop-Shop: Big Tech's Irish Footprint and DPC Enforcement Discretion**

**Sarah Novotny** (Student ID 25377750)

> **STATUS — ACTIVE 2026-05-04.**
> This proposal supersedes an earlier EU-27 cross-national design dated 2026-04-07
> following the 2026-04-22 progress seminar. The EU-27 work is preserved as
> Chapter 1 backdrop motivating the present Ireland-focused deep-dive;
> it is not abandoned, but reframed.
>
> **UPDATE — 2026-06-19: DPC FOI request refused.** The Freedom of Information
> request central to this proposal's data plan (sent 2026-05-18) was refused in
> full on 16 June 2026 (Our Ref FOI-2026-28). The DPC is statutorily outside the
> FOI Act 2014 except for records of its own general administration (Schedule 1,
> Part 1(f); OIC precedent *Ms X and DPC*, OIC-148534-B8S7P2), and no appeal is
> available. Consequences for the dependent-variable layer below — DV4 dropped to
> descriptive, DV3 redefined to inquiry-commencement → decision, DV2_draft bounded
> to the public Article 65 corpus, DV1/DV2 reconstructed from the GDPR Enforcement
> Tracker and the DPC's published decisions database — are carried in the thesis
> chapters (`draft/01_research_design.md`, `draft/02_data_and_protocol.md`) and
> PROCESS_LOG entry 40. The FOI-dependent passages in this proposal are retained
> as the design as originally proposed.

## **Abstract**

The EU-27 panel built for the original design returned a striking empirical regularity: Ireland alone accounts for 68% of GDPR fine value (€4.04B of €5.93B), with France a distant second at 14%. Spain leads by *count* (36% of EU-27 fines, mostly small) but contributes only 2.3% of fine value. Most Irish fines are cross-border one-stop-shop cases adjudicated by the Irish Data Protection Commission (DPC) acting as Lead Supervisory Authority for firms whose European headquarters are domiciled in Ireland. Cross-national suppression (H1) was not supported in any specification; a scrutiny-concentration alternative (H2) was. This dissertation pivots to ask the question the data points to: *does Big Tech's economic footprint in Ireland predict the intensity of DPC enforcement against those firms?* The unit of analysis is firm × year for the thirteen EU-designated DMA gatekeepers and DSA-only VLOPs across 2018–2025. The expected contribution is a tightly identified case study of regulatory discretion inside the institution that adjudicates the bulk of EU-wide GDPR cases against the largest digital platforms.

## **Background**

The original dissertation design was a cross-national EU-27 panel (216 country-years, 2018–2025) testing whether Big Tech's structural market power suppresses GDPR, DMA, and DSA enforcement. Seven preliminary OLS specifications were shipped. H1 — that high-footprint host states (IE, LU, NL) under-enforce — was not supported in any specification; the central coefficient on `hosts_bigtech_hq` was statistically indistinguishable from zero after a corrective data-quality fix to the Dutch enforcement series. An alternative H2 — that scrutiny concentrates on firms with the largest subsidiary networks — was supported cross-sectionally and in dynamic interactions with the post-GDPR and post-DMA/DSA periods.

What the cross-national reading masked, the underlying data made unmistakable: enforcement value is not distributed across 27 member states. Ireland alone accounts for 68% of EU-27 GDPR fine value; France, the next-largest enforcer by value, is at 14%. The remaining 25 member states share less than 20% of fine value between them. (Spain leads by *count* — 36% of EU-27 fines, the largest case-volume in the bloc — but its fines are predominantly small consumer-protection actions and contribute only 2.3% of fine value.) The mechanism behind the Irish concentration is institutional, not behavioural. Under the GDPR's one-stop-shop architecture, complaints against firms whose European main establishment is in Ireland are routed to the DPC as Lead Supervisory Authority (LSA). Nine of the thirteen EU-designated firms in this study — Alphabet/Google, Apple, Meta, Microsoft, ByteDance/TikTok, X Corp, Pinterest, PDD/Temu, and Roadget/SHEIN — list their EEA main establishment in Ireland (Apple's principal IE entities are in Cork; the others in Dublin), making the DPC their LSA for cross-border GDPR enforcement. The remaining four (Amazon in Luxembourg, Booking Holdings in the Netherlands, Snap in the United Kingdom, Alibaba in the Netherlands) operate IE-domiciled subsidiaries but are adjudicated by other DPAs as their LSAs; they are retained in the design as a within-panel structural contrast group, treated explicitly in §Unit. The DPC therefore adjudicates the bulk of GDPR enforcement against the firms that EU digital regulation was substantially designed to constrain.

A cross-national design that treats this as a country-level outcome has the wrong unit of analysis. The actor with the alleged regulatory relationship is the firm; the discretionary venue is the DPC; the variation that matters is between firms within Ireland and within firms across years. Narrowing to the IE case trades cross-national breadth for a sample where the unit of analysis matches the theoretical claim and the data sources (CRO returns, lobbying.ie, DPC FOI, EDPB OSS register) are richer per unit than any cross-national assembly.

A note on the limit of DPC discretion. Under GDPR Article 65, concerned DPAs in other member states may raise objections to a Lead Supervisory Authority's draft decision; where consensus cannot be reached the European Data Protection Board issues a binding decision that the LSA must implement. Several of the largest IE-issued fines in the panel window — most prominently the 2022 and 2023 Meta cases — resulted from EDPB-imposed adjustments to the DPC's draft decision, not from the DPC's unconstrained choice. The dissertation therefore treats the final fine amount and the DPC's draft fine amount as distinct quantities where Article 65 was invoked, and reports the DPC-draft amount as the discretion-relevant DV alongside the final amount as a robustness check (see §Variables Ctl6 and §Estimation).

## **Research question and hypotheses**

**RQ.** Does Big Tech's economic footprint in Ireland predict the intensity of GDPR enforcement actions against those firms by the Irish Data Protection Commission?

**H1 — Suppression.** Greater per-firm IE economic footprint (turnover, employment, lobbying activity) predicts *lower* DPC enforcement intensity per complaint received. Empirical signature: β_footprint < 0 in the conditional spec.

**H2 — Capacity-binding (conditional null).** H2 is the formal conditional null: after conditioning on DPC capacity (Ctl2) and case complexity (Ctl3), per-firm IE economic footprint is unrelated to DPC enforcement intensity. Empirical signature: β_footprint indistinguishable from zero, *paired with* a positive partial elasticity of enforcement on capacity (β_capacity > 0). Both conditions are required for H2 to be supported in a substantive sense — a footprint-coefficient null alone is consistent with low statistical power, footprint mismeasurement, or capacity mis-specification, none of which are evidence for capacity-binding. The dissertation reports the joint pattern (β_footprint, β_capacity) and treats H2 as supported only when β_capacity > 0 *and* β_footprint ≈ 0; absent either condition, the result is read as "evidence inconclusive between H1 and H2," not as positive evidence for either.

**H3 — descoped to the EU-27 backdrop chapter.** [2026-07-07, PROCESS_LOG entry 54] The concentrated-scrutiny carry-over hypothesis originally proposed here as H3 — enforcement intensity rising with EU-wide regulatory salience (post-GDPR, post-DMA/DSA) regardless of firm-level footprint, empirical signature a positive interaction of footprint with post-GDPR and post-DMA/DSA period dummies — is retired from the firm-level design. The 2018–2025 firm-year panel begins at the GDPR's effective date, so a post-GDPR period dummy is degenerate (≡ 1 for every observation) with no within-panel variation to interact against; the firm-level DV1 panel is also 88.5 per cent zero (92 of 104 cells), which is a poor setting for detecting a period-interaction effect. H3 remains valid and is tested only in the EU-27 backdrop chapter (Chapter 1), where it is specified as that design's own H2 and was supported cross-sectionally and in dynamic period interactions at the country level. The firm-level design tests H1 and H2 only.

*Note on hypothesis labelling:* the EU-27 design's H2 (scrutiny-concentration, supported in the country panel) was originally restated at the firm level as H3 to make room for capacity-binding as the conditional null; H3's firm-level restatement is now withdrawn per the descope above, and the EU-27 chapter's own H2 numbering for the concentration finding stands unaffected. *Note on H2 as a null:* a substantive contribution emerges either way. If H1 is rejected and H2 is supported (β_capacity > 0 ∧ β_footprint ≈ 0), the dissertation reports a capacity-binding finding with the IE case as evidence. If both H1 and H2 fail their empirical signatures, the dissertation reports the conditional null as honest uncertainty between mechanisms, with the case-study material (Schrems / noyb / ICCL) interpreting which mechanism is more plausible *qualitatively*. The proposal is not staked on rejecting any one alternative.

*Scope note on LSA assignment.* H1 (suppression) and H2 (capacity-binding null) are claims about discretion exercised by the DPC and apply meaningfully only to the nine firms in the panel for which the DPC is the Lead Supervisory Authority. The four non-IE-LSA firms (Amazon, Booking Holdings, Snap, Alibaba) are adjudicated by other DPAs and serve as a structural contrast group (term corrected from "falsification group" — the group's DV is structurally zero by LSA assignment, so no specification could register a falsification failure): under H1 the predictive relationship between IE footprint and DPC enforcement should disappear for them because the channel of discretion does not exist; under H2 the footprint-enforcement null should hold for them by construction. Inferential firm-FE results identify on the IE-LSA subset; cross-firm pooled readings use the full sample with `dpc_lsa_flag` as a control. The two readings are reported separately and not collapsed into a single preferred estimate.

**Claim shape.** The primary claim (C-primary) is a firm × year panel with firm and year fixed effects, PPML estimation, and wild-cluster-bootstrap inference. A B-fallback (cross-firm correlations with rank tests) is held in reserve if per-firm complaint data cannot be obtained.

## **Unit, sample, geography, time**

The unit of analysis is firm × year, where "firm" aggregates all IE-domiciled legal entities operating under one ultimate parent (e.g., Apple Sales International, Apple Operations International, and Apple Distribution International collapse into a single Apple firm-year row). The primary sample is the thirteen firms named in the existing EU-27 panel: the seven DMA gatekeepers (Alphabet/Google, Amazon, Apple, Meta, Microsoft, ByteDance/TikTok, Booking.com) and the six DSA-only VLOPs (X Corp, Snap, Pinterest, Alibaba, PDD/Temu, Roadget/SHEIN).

Of the thirteen, nine have their EEA main establishment in Ireland — the DPC is therefore their Lead Supervisory Authority for cross-border GDPR enforcement. The other four are adjudicated through a non-DPC LSA: Amazon (Luxembourg's CNPD), Booking Holdings (the Dutch Autoriteit Persoonsgegevens), Alibaba (also the Dutch AP), and Snap (whose EMEA HQ is in London; post-Brexit the firm operates without a directly-designated EU LSA and its EU representative arrangement is documented in the data layer). The DPC effectively does not fine these four firms regardless of the IE-domiciled subsidiaries they operate. They are retained in the panel with a binary `dpc_lsa_flag` (=1 for the nine IE-LSA firms, =0 for the four non-IE-LSA firms) and constitute a within-panel structural contrast group: under H1 the predictive relationship between IE footprint and DPC enforcement should disappear for them because the channel of discretion does not exist; under H2 they should look like the rest of the panel after capacity controls.

A comparison cohort of large IE-domiciled non-Big-Tech controllers extends the panel for cross-firm context. The cohort is constructed by rule rather than by enumeration: (a) every IE-domiciled controller named in the GDPR Enforcement Tracker as the subject of one or more DPC-issued decisions in 2018–2025; (b) supplementary zero-fine controls drawn from the largest IE-domiciled corporates by Orbis-recorded IE-entity turnover that do not appear in (a), to a total cohort size of approximately eight to ten firms. Every cohort firm is fully IE-domiciled with the DPC as its natural LSA (`dpc_lsa_flag` = 1) and is not Big-Tech-designated; the cohort therefore varies the firm-type dimension while holding the LSA dimension constant. It tests whether patterns identified in the Big Tech panel generalise across IE-domiciled controllers or are Big-Tech-specific. Construction of the cohort by this rule is a Week-1 deliverable; the resulting list will be locked in the project decision log before any inferential analysis runs.

A methodological note bears emphasis. Preliminary inspection of the EU Transparency Register and Orbis subsidiary data suggests the thirteen firms operate through one or more IE-domiciled entities across the panel window. A Week-1 inventory pass against CRO filings and lobbying.ie returns will verify continuity per firm-year and flag any genuine zero-years for explicit treatment via an `ie_presence_zero_flag` indicator; the design accommodates structural zeros where they occur rather than assuming they do not. IE presence is operationalised as a continuous variable, not a binary host/non-host indicator. Cross-border one-stop-shop fines count toward the DV for IE-LSA firms: the DPC is the Lead Supervisory Authority adjudicating those cases, and that adjudication is the empirical phenomenon under investigation. The time window is 2018–2025 (eight years), aligned to GDPR effective date.

## **Variables and data sources**

| Role | Variable | Operationalisation | Source |
|---|---|---|---|
| **DV1** | Enforcement count | DPC decisions naming firm as controller (incl. OSS cross-border) | Enforcement Tracker + DPC press releases |
| **DV2** | Enforcement € | Total fines per firm-year | Enforcement Tracker |
| **DV3** | Processing time | Days from complaint receipt to decision | EDPB OSS register (decision dates) + DPC FOI (complaint-receipt dates) |
| **DV4** | Conversion ratio | Enforcement count ÷ complaint count | FOI-dependent (E-hybrid path) |
| **IV1** | IE receipts | Turnover of IE-domiciled entity (EUR) | CRO annual returns |
| **IV2** | IE receipts / IE GNI* | Relative footprint | CRO + CSO |
| **IV3** | IE employment | Avg. employees per CRO filing | CRO |
| **IV4** | Lobbying activity | Count of returns filed by firm per period | lobbying.ie |
| **IV5** | Lobbying reach | Distinct senior Designated Public Officials — DPOs in the lobbying.ie register sense, distinct from the GDPR Data Protection Officer; Ministers, Sec-Gens, special advisors — named in returns | lobbying.ie |
| **IV6** | EU lobbying spend (robustness) | EU TR midpoint per firm-year | LobbyFacts (carry-over) |
| **Ctl1** | Global firm size | Global revenue (USD) | Orbis (carry-over) |
| **Ctl2** | DPC capacity | Annual budget (€) + headcount | DPC annual reports / EDPB |
| **Ctl3** | OSS share | % of firm-year DPC cases that are cross-border one-stop-shop | EDPB OSS register |
| **Ctl4** | Year FE | 2018–2025 dummies | — |
| **Ctl5** | DPC LSA assignment | =1 if firm's EU main establishment is in IE; =0 otherwise (constant within firm; varies cross-firm) | EDPB OSS register / firm corporate filings |
| **Ctl6** | EDPB Article 65 flag | =1 for firm-year decisions where the final fine resulted from an EDPB binding decision under Article 65; supports a draft-fine robustness DV (DV2_draft) | EDPB Article 65 binding decisions (published) cross-referenced with Enforcement Tracker |

The IE GDP denominator deserves explicit treatment. Headline Irish GDP is inflated by intellectual-property asset relocations and aircraft-leasing balance-sheet effects to the point of statistical incomparability. The dissertation uses **modified GNI* (GNI-star)**, the Central Statistics Office's adjusted measure designed to remove multinational distortions, as the denominator for IV2. This is the CSO-recommended series for any analysis involving multinational receipts and is non-negotiable for the IE case.

## **Estimation approach**

Three specifications are run side-by-side and reported jointly: a pooled specification (no firm fixed effects, cross-firm reading), a firm-FE plus year-FE specification (within-firm, identifying year-over-year changes), and a random-effects specification. The Hausman test is reported for transparency, but at N=13 firm clusters it is statistically underpowered (Hausman 1978; Wooldridge 2010, ch. 10); the choice between specifications is interpretive — pooled for the cross-firm reading, firm-FE for the within-firm identification — rather than gated by an asymptotic test that lacks power in this regime. The two readings are reported separately and not collapsed into a single "preferred" estimate. The estimator is Poisson PPML for the count and euro DVs. Inference uses wild-cluster bootstrap (MacKinnon & Webb 2018) for all reported standard errors. A robustness ladder includes negative-binomial for the count DV, OLS log(y+1) for comparison with prior EU-27 work, exclusion of X Corp post-Musk, exclusion of firm-years missing CRO filings, alternative footprint composites, and a domestic-only DV that drops cross-border OSS cases.

The EU-27 panel work found that nine of thirteen sample firms received zero IE-issued fines across 2018–2025; the built panel bears this out more strongly than the proposal-stage 60–70% expectation — 92 of 104 Big Tech firm-year cells (88.5%) record no enforcement event under the census-rebuilt DV1 (PROCESS_LOG entries 53, 55). PPML accommodates this regime without log-transformation; OLS log(y+1) is reported as a robustness check despite known bias (Chen & Roth 2024) for comparison with the EU-27 prior work.

**DPC capacity treated as a mediator, not as an exogenous control.** The regulatory-capture literature this dissertation engages (Stigler 1971; Carpenter & Moss 2014) predicts that captured regulators are partly under-resourced *by political design* — capture operates not only through influence on individual decisions but through legislative or administrative starvation of the regulator. Treating DPC capacity (Ctl2) as an exogenous control therefore risks absorbing the very mechanism the dissertation tests (the M-bias / mediator problem; Cinelli, Forney & Pearl 2024). The estimation responds with a paired-spec decomposition: **Spec A** estimates the *total* effect of footprint on enforcement *without* Ctl2; **Spec B** estimates the *direct* effect *with* Ctl2 (and Ctl3) included. The A-versus-B comparison is read as a coefficient-stability diagnostic — evidence on how entangled capacity is with the footprint–enforcement relationship — not as a causal mediation decomposition: identifying an indirect effect through capacity would require assumptions (sequential ignorability, a mediator with firm-level variation) that a single year-level capacity series cannot support. Spec A is the primary spec for the H1 test; Spec B is the primary spec for the H2 conditional-null test. Both are reported with bootstrapped CIs. Where the two coefficients differ in magnitude or sign, the dissertation reports both and interprets the difference qualitatively rather than as evidence that one specification is mis-specified.

**EDPB Article 65 draft vs final fine.** For firm-year decisions flagged with `edpb_article_65_flag` = 1 (Ctl6), the final fine amount partly reflects EDPB-imposed adjustments rather than DPC choice. The methodology chapter therefore reports a draft-fine robustness DV (DV2_draft) for the IE-LSA subset, computed from the DPC's draft amount where it is documented in the published Article 65 binding decision and equal to DV2 elsewhere. The H1 and H2 tests are run against both DV2 and DV2_draft; convergence between the two is reported as evidence that Article 65 review does not drive the DPC-discretion claim, and divergence is reported as a substantive finding about the limits of DPC discretion in the IE one-stop-shop architecture.

**Stratified reporting by LSA assignment.** The methodology chapter reports per-firm enforcement count and value by `dpc_lsa_flag` descriptively, and the same statistics for the comparison cohort, before any inferential pass. The inferential firm-FE result identifies on the nine-firm IE-LSA subset where DPC discretion is the empirical phenomenon under investigation; the cross-firm pooled reading uses the full panel including the four non-IE-LSA firms (structural contrast group) and the comparison cohort, with `dpc_lsa_flag` entered as a control. The two readings are reported separately in the results chapter and not collapsed into a single preferred specification.

**Power and identification caveats.** The methodology chapter must state these up front. First, N=13 firm clusters is below the asymptotic regime for cluster-robust inference; wild-cluster bootstrap is the remedy but acknowledges the limit, not transcends it. Second, IE turnover and employment from CRO filings are slow-moving year over year, so within-firm identifying variation is small — lobbying.ie returns are more time-variable and likely carry the within-firm signal more than turnover or employment. Third, the pooled specification is more powerful but susceptible to firm-level confounders (sector, business model); both readings need to converge in sign for an H1 claim to hold. The dissertation does not paper over the small-N regime; it commits to the inference machinery appropriate to it.

## **Literature**

Three works carry over from the EU-27 design as the regulatory-capture backbone: Stigler (1971), Culpepper (2011), and Dür, Marshall & Bernhagen (2019). The IE pivot adds a new core. Carpenter & Moss (2014) provide the contemporary treatment of capture, distinguishing material from cultural forms — the latter fitting the DPC's professional-network embeddedness with the firms it regulates. Bamberger & Mulligan (2015) supply the closest precedent for the DPC question, mapping agency–firm interaction in privacy enforcement on the ground. Lynskey's DPC-specific scholarship and Veale & Borgesius (2021) on GDPR enforcement architecture map the institutional terrain; Bennett & Raab (2006) supply the classical privacy-governance frame; Kwak (2014) supplies the cultural-capture construct directly. Empirical critique of DPC enforcement pace comes from successive ICCL reports (2020–2024) and the Schrems / noyb litigation record, treated as case-law evidence of DPC discretion.

The dissertation operationalises **DPA discretion as a three-form construct**, drawing on the regulatory-discretion literature (Galligan 1990; Hawkins 2002; Black 2001): procedural (which complaints to investigate, processing speed, case prioritisation), substantive (fine amount within statutory range), and strategic (case selection as signalling). All three are in scope, but **procedural discretion is the primary construct**, because it speaks directly to DV4 (conversion ratio) and DV3 (processing time) — the two outcomes most plausibly under DPC control and most plausibly responsive to firm-level footprint. [Corrected 2026-07-07, PROCESS_LOG entry 56: an earlier version of this paragraph attributed the three-form construct to Mantelero (2017); a citation-verification pass found that paper is about the Council of Europe's Big Data Guidelines and contains no procedural/substantive/strategic discretion typology (no occurrences of "discretion" or "substantive," and "procedural"/"strategic" appear only in unrelated senses in a same-year companion piece on the identical Guidelines). The construct is restated here as the dissertation's own synthesis of the cited discretion literature, none of which was verbatim-confirmed to use this exact three-way label either — Galligan, Hawkins, and Black are cited as on-topic grounding for the discretion concept, not as the typology's origin.]

## **Timeline**

The dissertation deadline is the standard ASDS dissertation submission, anchored to programme calendar. The post-pivot work plan, in weeks-from-pivot:

- **Weeks 1–4 (post-pivot data-collection phase).** Week 1: file DPC FOI request (long lead time; this is the critical-path deliverable). Build CRO collector, lobbying.ie collector, and noyb/EDPB complaints reconstruction in parallel across weeks 2–4.
- **Weeks 5–8.** Assemble the IE panel. Begin three-spec analysis as data populates. Hold lock-in decision on B-fallback at week 8 if FOI has not yielded usable data (see Risks).
- **Post-Week-8 / dissertation arc.** Run analysis (PPML, three specifications, wild-cluster bootstrap). Draft Chapter 1 (EU backdrop, drawn from existing EU-27 assets without rerunning analysis), Chapter 2 (IE design and literature), Chapter 3 (results), Chapter 4 (discussion and limitations). Iterate to submission.

## **Risks and mitigations**

**DPC FOI dependency.** DV4 (conversion ratio) requires per-firm complaint counts that are not in any public register, and DV3 (processing time) requires complaint-receipt dates that the EDPB OSS register does not publish — both depend on the FOI request as the substantive source. *Mitigation:* an E-hybrid data path runs FOI in parallel with noyb/EDPB-register reconstruction, with enforcement-only counts retained as a floor. The Day-1 FOI letter asks for `(controller, year, complaint count, complaint receipt dates, decision dates)` jointly so that DV3 and DV4 share one request. A hard 8-week lock-in criterion: if FOI has produced no useful response by week 8 of the post-pivot period, the design degrades to B-fallback (cross-firm correlations with rank tests) without further delay.

> **Outcome (2026-06-19): the FOI was refused** (FOI-2026-28; see the status note at the head of this proposal). Because the refusal is jurisdictional rather than discretionary, no appeal is available and the mitigation above resolved on the public-data side: DV4 is dropped to descriptive (no public per-controller complaint denominator), DV3 is redefined to inquiry-commencement → decision from the DPC decisions database + EDPB OSS register, and DV1/DV2 are reconstructed from the Enforcement Tracker cross-checked against the DPC's published decisions. The refusal itself becomes a substantive finding on one-stop-shop accountability (PROCESS_LOG entry 40).

**Structural near-zero DV for non-IE-LSA firms.** Four of the thirteen sample firms (Amazon, Booking Holdings, Snap, Alibaba) have their EU main establishment outside Ireland and are adjudicated by other DPAs as their LSAs. The DPC therefore does not fine these firms regardless of their IE economic footprint, producing structural zeros in the DV for ~32 of the 104 firm-year cells. *Mitigation:* retain all thirteen with `dpc_lsa_flag` (Ctl5) so the inferential firm-FE result identifies on the nine-firm IE-LSA subset; treat the four non-IE-LSA firms as a structural contrast group whose DV pattern under H1 should differ from the IE-LSA subset because the discretion channel does not exist; introduce the comparison cohort of large IE-domiciled non-Big-Tech controllers (see §Unit) to vary firm-type while holding LSA constant. The methodology chapter reports enforcement statistics by LSA status descriptively before any inferential analysis, so the structural-zero pattern is visible in the data layer rather than buried by an estimator that "handles zeros."

**CRO data cost.** The CRO charges per-document fees of approximately €2.50 each. With thirteen firms across eight years and an average of roughly 1.5 IE-domiciled entities per firm (Apple operates three; most have one), the upper-bound cost is approximately €390. The budgeted estimate is around €260, accommodating firms with single-entity coverage and overlapping fiscal-year filings. *Mitigation:* a Day-1 inventory of existing Orbis coverage of IE-entity turnover and employment will reduce the CRO ask if Orbis already covers the panel; full budget approval secured before any pull begins.

**Entity continuity.** X Internet Unlimited Company (the post-acquisition successor to Twitter International Company in Ireland) operates under the X Corp parent; ByteDance's IE entity restructured in 2023; Apple operates three or more IE legal entities. *Mitigation:* trace successor entities through CRO records and treat firm-years as continuous unless a legal demerger is documented. Aggregation rule: sum all IE entities under one ultimate parent (default), with single-largest-entity and per-entity reporting as robustness checks.

**Small-N inference.** N=13 firm clusters is below the asymptotic regime. *Mitigation:* wild-cluster bootstrap (MacKinnon & Webb 2018) for all reported standard errors. The bootstrap is the remedy appropriate to the regime, not a transcendence of it; over-rejection at N≤15 is documented in the small-cluster bootstrap literature and the dissertation reports the residual concern in the Limitations chapter.

**DPC capacity is plausibly endogenous to the lobbying activity it is meant to control for.** The regulatory-capture mechanism the dissertation tests includes the channel "industry lobbies for under-resourcing of the regulator" (Stigler 1971; Carpenter & Moss 2014). Treating DPC capacity (Ctl2) as an exogenous control absorbs that channel and biases β_footprint toward zero. *Mitigation:* the paired Spec A (without Ctl2) and Spec B (with Ctl2) decomposition described in §Estimation reports both the total and direct effects of footprint on enforcement; the difference is interpreted as a lower bound on the indirect-via-capacity channel. The dissertation does not claim to identify the structural decomposition of capture vs capacity-binding from observational data alone; it reports the bounding decomposition and interprets the gap qualitatively, supplemented by the case-study material (ICCL reports, Schrems / noyb litigation record) on DPC budget and staffing trajectories.

**EDPB Article 65 review constrains DPC discretion in cross-border cases.** Several of the largest IE-issued fines in the panel window resulted from EDPB-imposed adjustments to the DPC's draft decision rather than from DPC choice. *Mitigation:* code `edpb_article_65_flag` (Ctl6) per firm-year decision and report DV2_draft (the DPC's draft fine amount, where documented in the published Article 65 binding decision) as a robustness DV alongside DV2 (final fine). The discretion-relevant test is run against DV2_draft for the IE-LSA subset; divergence from the DV2 result is reported as a substantive finding about the limits of DPC discretion within the one-stop-shop architecture, not as a methodological inconvenience.

**H2 is operationalised as the conditional null and may fail to be supported substantively even if H1 is rejected.** Failing to reject β_footprint = 0 after capacity controls does not by itself constitute evidence for capacity-binding; the dissertation requires the joint pattern β_footprint ≈ 0 *and* β_capacity > 0 for H2 to be substantively supported. *Mitigation:* report both coefficients and their bootstrapped CIs explicitly; if β_capacity is itself indistinguishable from zero, characterise the result as "evidence inconclusive between H1 and H2" rather than as positive evidence for either mechanism. The dissertation's contribution is the conditional null check and the qualitative interpretation of the case-study material, not a structural identification claim that observational data cannot support at this sample size.

---

## References

Bamberger, Kenneth A., and Deirdre K. Mulligan. 2015. *Privacy on the Ground: Driving Corporate Behavior in the United States and Europe.* MIT Press.

Bennett, Colin J., and Charles D. Raab. 2006. *The Governance of Privacy: Policy Instruments in Global Perspective.* MIT Press.

Black, Julia. 2001. "Managing Discretion." Paper presented to the Australian Law Reform Commission Conference on Penalties: Policy, Principles and Practice in Government Regulation, Sydney, 7–9 June 2001.

Carpenter, Daniel, and David A. Moss, eds. 2014. *Preventing Regulatory Capture: Special Interest Influence and How to Limit It.* Cambridge University Press.

Chen, Jiafeng, and Jonathan Roth. 2024. "Logs with Zeros? Some Problems and Solutions." *Quarterly Journal of Economics* 139 (2): 891–936. DOI: [10.1093/qje/qjad054](https://doi.org/10.1093/qje/qjad054).

Cinelli, Carlos, Andrew Forney, and Judea Pearl. 2024. "A Crash Course in Good and Bad Controls." *Sociological Methods & Research* 53 (3): 1071–1104. DOI: [10.1177/00491241221099552](https://doi.org/10.1177/00491241221099552).

Cohn, Jonathan B., Zack Liu, and Malcolm I. Wardlaw. 2022. "Count (and Count-Like) Data in Finance." *Journal of Financial Economics* 146 (2): 529–551. DOI: [10.1016/j.jfineco.2022.08.004](https://doi.org/10.1016/j.jfineco.2022.08.004).

Culpepper, Pepper D. 2011. *Quiet Politics and Business Power: Corporate Control in Europe and Japan.* Cambridge University Press.

Dür, Andreas, David Marshall, and Patrick Bernhagen. 2019. *The Political Influence of Business in the European Union.* University of Michigan Press.

Galligan, D. J. 1990. *Discretionary Powers: A Legal Study of Official Discretion.* Oxford: Clarendon Press.

Hawkins, Keith. 2002. *Law as Last Resort: Prosecution Decision-Making in a Regulatory Agency.* Oxford: Oxford University Press.

Irish Council for Civil Liberties (ICCL). 2020–2024. Successive reports on DPC enforcement pace and capacity. Available at [iccl.ie](https://www.iccl.ie).

Kwak, James. 2014. "Cultural Capture and the Financial Crisis." In *Preventing Regulatory Capture: Special Interest Influence and How to Limit It*, edited by Daniel Carpenter and David A. Moss, 71–98. Cambridge University Press.

Lynskey, Orla. 2014. "Deconstructing Data Protection: The 'Added-Value' of a Right to Data Protection in the EU Legal Order." *International and Comparative Law Quarterly* 63 (3): 569–597.

MacKinnon, James G., and Matthew D. Webb. 2018. "The Wild Bootstrap for Few (Treated) Clusters." *The Econometrics Journal* 21 (2): 114–135. DOI: [10.1111/ectj.12107](https://doi.org/10.1111/ectj.12107).

noyb (European Center for Digital Rights). Various complaint filings and litigation records, 2018–2025. Available at [noyb.eu](https://noyb.eu).

Schrems v. Data Protection Commissioner (multiple proceedings, including CJEU C-362/14 *Schrems I* and C-311/18 *Schrems II*).

Stigler, George J. 1971. "The Theory of Economic Regulation." *Bell Journal of Economics and Management Science* 2 (1): 3–21. DOI: [10.2307/3003160](https://doi.org/10.2307/3003160).

Veale, Michael, and Frederik Zuiderveen Borgesius. 2021. "Demystifying the Draft EU Artificial Intelligence Act." *Computer Law Review International* 22 (4): 97–112.
