> **Draft 1 — superseded as thesis text by `draft/thesis.md`
> (2026-07-08).** Retained as protocol documentation and appendix
> source. Numbers here may be stale; the thesis and its
> `draft/thesis_numbers.md` sidecar are authoritative.

# Chapter A — Research Design

> Draft 1 (2026-05-20). Skeleton depth; iterative. See
> `docs/superpowers/specs/2026-05-20-thesis-draft-1-design.md` for scope.

## 1. Motivation

An EU-27 panel built for the superseded cross-national version of this
project returned a striking empirical regularity: Ireland alone accounts for
68 per cent of GDPR fine value across the bloc (€4.04 billion of €5.93
billion), with France a distant second at 14 per cent. Spain leads by
*count* — 36 per cent of EU-27 enforcement actions, the largest case-volume
in the bloc — but its actions are predominantly small consumer-protection
fines and contribute only 2.3 per cent of fine value. The country of most
cases is therefore not the country of most value, and the value gap between
Ireland and the rest of the EU is large enough that any cross-national
reading risks averaging away the phenomenon it is trying to explain. That
EU-27 finding sits in the dissertation's Chapter 1 backdrop and motivates
the firm-level deep-dive developed here.

The mechanism behind the Irish concentration is institutional, not
behavioural. Under the GDPR's one-stop-shop architecture, complaints against
firms whose European main establishment is in Ireland are routed to the
Irish Data Protection Commission as Lead Supervisory Authority. Nine of the
thirteen EU-designated firms in this study — Alphabet/Google, Apple, Meta,
Microsoft, ByteDance/TikTok, X Corp, Pinterest, PDD/Temu, and Roadget/SHEIN
— list their EEA main establishment in Ireland (Apple's principal entities
in Cork, the others in Dublin), making the DPC their LSA for cross-border
GDPR enforcement. The remaining four — Amazon, Booking Holdings, Snap, and
Alibaba — are adjudicated by other DPAs as their LSAs and are retained in
the design as a within-panel structural contrast group. The DPC therefore
adjudicates the bulk of EU-wide GDPR enforcement against the largest digital
platforms. This makes the IE case the right unit for the
regulatory-discretion question and motivates the firm × year panel design
developed in the rest of this chapter.

## 2. Research question and hypotheses

The research question is whether Big Tech's economic footprint in Ireland
predicts the intensity of GDPR enforcement actions against those firms by
the Irish Data Protection Commission. Footprint is operationalised as a
composite of per-firm IE-domiciled turnover, IE employment, and (potentially) lobbying
activity registered on lobbying.ie; intensity as a composite of DPC
enforcement count, total fine value, and processing time. (A
complaint-conversion ratio was specified but could not be operationalised:
the DPC refused the supporting Freedom of Information request on
jurisdictional grounds in June 2026, and no public source provides
per-controller complaint counts; it is retained descriptively only — see
Chapter B §6.) The variables, sources, and aggregation rules are set out in
Chapter B §1.

**H1 — Suppression.** Big Tech firms with a larger Irish economic
footprint receive lighter DPC enforcement, per complaint, than smaller
firms in the same panel.
*Formal signature.* β_footprint < 0 in Spec A (the total-effect
specification, defined in §4).
*Reading.* This is the regulatory-capture reading of the IE concentration:
the country in which Big Tech's largest economic stake sits is also the
country whose regulator under-enforces against those firms, conditional on
complaint volume.

**H2 — Capacity-binding (conditional null).** The DPC under-enforces
against high-footprint firms because it lacks the resources to enforce,
not because it chooses to.
*Formal signature.* In Spec B (with capacity Ctl2 and case-complexity Ctl3
included), β_footprint ≈ 0 *and* β_capacity > 0.
*Reading.* H2 is a joint claim, and the conjunction matters. A null on
β_footprint alone is consistent with low statistical power, footprint
mismeasurement, or a wrong capacity proxy — none of which are evidence
for capacity-binding. If β_footprint ≈ 0 holds but β_capacity > 0 does
not, the verdict is "inconclusive between H1 and H2," not positive
evidence for either.

**H3 — descoped to the EU-27 backdrop chapter.** [2026-07-07, PROCESS_LOG
entry 54] The concentrated-scrutiny carry-over hypothesis originally
numbered H3 here is retired from the firm-level design. Its formal
signature — a positive interaction of footprint with post-GDPR and
post-DMA / DSA period dummies — is not estimable on this panel: the
2018–2025 window begins at the GDPR's effective date, so a post-GDPR
period dummy is degenerate (≡ 1 for every firm-year) and carries no
within-panel variation to interact against. The Ch A prose describing H3
also contradicted its own formal signature ("regardless of how large any
given firm's Irish footprint is" versus a *positive interaction with*
footprint), and the 88.5 per cent zero firm-level DV1 panel (92 of 104
cells) is poorly suited to identifying a period-interaction effect in any
case. H3 remains
valid and tested only in the EU-27 backdrop chapter (Chapter 1), where it
was originally specified as the EU-27 design's H2 and was supported
cross-sectionally and in dynamic period interactions at the country
level. The firm-level design developed in this chapter tests H1 and H2
only.

**Scope of the hypotheses across the panel.** H1 and H2 are claims about
discretion exercised by the DPC and apply meaningfully only to the nine
firms in the primary sample for which the DPC is the Lead Supervisory
Authority. The four non-IE-LSA firms (Amazon, Booking Holdings, Snap,
Alibaba) are adjudicated by other DPAs and serve as a within-panel
structural contrast group: under H1 the predictive relationship between IE
footprint and DPC enforcement should disappear for them because the channel
of discretion does not exist; under H2 the footprint-enforcement null
should hold for them by construction. (H3, the concentrated-scrutiny
carry-over, is descoped from this firm-level design — PROCESS_LOG entry
54 — and applies only to the EU-27 backdrop chapter's full country panel,
not to this scope note.) Inferential firm-fixed-effects results
identify on the IE-LSA subset; cross-firm pooled readings use the full
sample with `dpc_lsa_flag` (Ctl5) as a control. The two readings are
reported separately and not collapsed into a single preferred estimate.

## 3. Unit, sample, geography, time

The unit of analysis is firm × year. A *firm* is the aggregate of all
IE-domiciled legal entities operating under one ultimate parent. Apple Sales
International, Apple Operations International, and Apple Distribution
International therefore collapse into a single Apple firm-year row;
ByteDance's pre- and post-2023 IE entities collapse into a single ByteDance
firm-year row; X Internet Unlimited Company (the IE successor to Twitter
International Company) is part of the X Corp firm-year row. Aggregation is
done by ultimate-parent identification in Orbis, with successor-entity
tracing through CRO records and a sum across IE-domiciled entities as the
default IV1 / IV3 rule. Per-firm exceptions to the default rule
(consolidated accounts where the parent files in IE; standalone-sum where
the corporate group is transnational) are documented in Chapter B §3 for
the comparison cohort and will be documented for the Big Tech panel as
those exports are completed.

The primary sample is the thirteen firms named in the prior EU-27 panel:
the seven DMA gatekeepers (Alphabet / Google, Amazon, Apple, Meta,
Microsoft, ByteDance / TikTok, Booking.com) and the six DSA-only VLOPs
(X Corp, Snap, Pinterest, Alibaba, PDD / Temu, Roadget / SHEIN). Nine of
the thirteen — Alphabet, Apple, Meta, Microsoft, ByteDance, X Corp,
Pinterest, PDD, and Roadget — have their EEA main establishment in
Ireland, and the DPC is therefore their natural Lead Supervisory Authority
for cross-border GDPR enforcement. The other four are adjudicated by
non-DPC LSAs: Amazon by Luxembourg's CNPD, Booking and Alibaba by the
Dutch Autoriteit Persoonsgegevens, and Snap (whose EMEA HQ is in London)
operates without a directly-designated EU LSA post-Brexit. A binary
`dpc_lsa_flag` (Ctl5 in Chapter B §1) carries this distinction across the
panel: it equals one for the nine IE-LSA firms and zero for the four
non-IE-LSA firms. The four serve as a within-panel structural contrast
group, as set out in §2.

A comparison cohort of four IE-domiciled non-Big-Tech controllers extends
the panel for cross-firm context: Bank of Ireland Group plc, Centric Health
(under Primary Slainte Limited), VIEC Holdings (under Newco Emera, a French
parent), and Vodafone Ireland (under Vodafone Group plc, a UK parent). The
cohort is rule-built rather than enumerated: every IE-domiciled controller
named in the GDPR Enforcement Tracker as the subject of one or more
DPC-issued decisions in 2018–2025, subject to categorical exclusions
(governmental and state-agency bodies, NGOs, mutual cooperatives,
liquidated or consortium-owned entities, and entity-fragmented groups)
recorded in PROCESS_LOG entry 30 (cohort lock, 2026-05-04). All four
firms' canonical IE-entity sets were verified against Orbis per-company
corporate-group exports on 2026-05-18 with zero cohort-only mismatches
(PROCESS_LOG entry 32). Every cohort firm is fully IE-domiciled with the
DPC as its natural LSA, so `dpc_lsa_flag` = 1 throughout the cohort; the
cohort therefore varies the firm-type dimension (non-Big-Tech) while
holding the LSA dimension constant. The cohort tests whether enforcement
patterns identified in the Big Tech panel generalise across IE-domiciled
controllers or are Big-Tech-specific. Cohort N = 4 is below the original 8–10 target; this is
addressed as a provisional decision in §6(d) and as a known limitation in
Chapter B §6.

The time window is 2018–2025, aligned to the GDPR's effective date of May
2018. The resulting panel is 13 × 8 = 104 primary firm-years
plus 4 × 8 = 32 control firm-years, for a total of 136 firm-year cells.

## 4. Methodology — estimation strategy

Three specifications are run side-by-side and reported jointly: a pooled
specification with no firm fixed effects (the cross-firm reading), a
firm-fixed-effects plus year-fixed-effects specification (the within-firm
reading, identifying year-over-year change), and a random-effects
specification. The Hausman test between fixed and random effects is reported
for transparency but is not used as a gate: at N = 13 firm clusters the test
is statistically underpowered (Hausman 1978; Wooldridge 2010, ch. 10), and the
choice between specifications is therefore interpretive — pooled for the
cross-firm reading, firm-FE for the within-firm identification — rather than
asymptotic-test-gated. The two readings are reported separately and not
collapsed into a single "preferred" estimate.

The primary estimator is Poisson PPML for both the count dependent variable
(DV1, enforcement count) and the euro dependent variable (DV2, total fine
amount). The choice of PPML is driven by the panel's zero-inflation regime:
the prior EU-27 panel found nine of the thirteen sample firms received zero
IE-issued fines across 2018–2025, and the built panel confirms the regime
more strongly than the proposal-stage 60–70 per cent expectation: 92 of 104
Big Tech firm-year cells (88.5 per cent) record no enforcement event under
the census-rebuilt DV1 (PROCESS_LOG entries 53, 55). PPML
accommodates
this regime without log-transformation; OLS log(y+1) is reported as a
robustness check despite the bias documented by Chen and Roth (2024) so that
results remain comparable to the prior EU-27 work, and a negative-binomial
estimator is reported as a count-data robustness check (Cohn, Liu and
Wardlaw 2022).

Inference uses wild-cluster bootstrap (MacKinnon and Webb 2018) for all
reported standard errors. N = 13 firm clusters is below the asymptotic
regime for cluster-robust inference, and over-rejection at N ≤ 15 is
documented in the small-cluster bootstrap literature; the wild-cluster
bootstrap is the appropriate remedy at this scale, not a transcendence of
it. The residual concern is preserved in the limitations section of
Chapter B.

The central methodological move in the estimation is to treat DPC capacity
(Ctl2) as a *mediator* between firm-level footprint and enforcement
intensity, rather than as an exogenous control. The regulatory-capture
literature that the dissertation engages — Stigler (1971), Carpenter and
Moss (2014) — predicts that captured regulators are partly under-resourced
*by political design*: capture operates not only through influence on
individual enforcement decisions but through legislative or administrative
starvation of the regulator. Treating DPC capacity as an exogenous control
therefore risks absorbing the very mechanism the dissertation tests — the
M-bias / mediator problem described by Cinelli, Forney and Pearl (2024). The
estimation responds with a paired-spec decomposition. **Spec A** estimates
the *total* effect of footprint on enforcement *without* Ctl2 and is the
primary spec for the H1 test. **Spec B** estimates the *direct* effect
*with* Ctl2 and Ctl3 included and is the primary spec for the H2
conditional-null test. The A-versus-B comparison is read as a
coefficient-stability diagnostic — evidence on how entangled capacity is
with the footprint–enforcement relationship — and deliberately not as a
causal mediation decomposition: identifying an indirect effect operating
through capacity would require sequential-ignorability assumptions and a
mediator with firm-level variation, neither of which a single year-level
capacity series can support, and Spec B additionally introduces Ctl1 and a
small sample change, so the raw A−B gap mixes mediator adjustment,
confounder adjustment, and composition. Both specifications are reported
with wild-cluster-bootstrap CIs; where the two coefficients differ in
magnitude or sign, both are reported and the difference is interpreted
qualitatively rather than as evidence that one specification is
mis-specified. The dissertation does not claim to identify the structural
decomposition of capture versus capacity-binding from observational data
alone; the comparison is interpreted qualitatively, supplemented in the
discussion chapter by the case-study material on DPC budget and staffing
trajectories.

A second move accommodates the EDPB's role as a constraint on DPC
discretion in cross-border cases. Under GDPR Article 65, concerned DPAs in
other member states may raise objections to the LSA's draft decision; where
consensus cannot be reached, the EDPB issues a binding decision the LSA
must implement. Several of the largest IE-issued fines in the panel window
— most prominently the 2022 and 2023 Meta cases — resulted from
EDPB-imposed adjustments to the DPC's draft decision rather than from the
DPC's unconstrained choice (EDPB Binding Decisions 2/2022, 3/2022, 4/2022,
and 1/2023; listed at https://www.edpb.europa.eu/our-work-tools/consistency-findings/binding-decisions_en). The dissertation therefore codes
`edpb_article_65_flag` (Ctl6) per firm-year decision and reports a draft-
fine measure, DV2_draft, computed from the DPC's draft amount where it is
documented in the published Article 65 binding decision. **[Corrected
2026-07-07, PROCESS_LOG entry 55: an earlier version of this paragraph
described DV2_draft as populated "for the IE-LSA subset" and equal to DV2
elsewhere, with the H1 / H2 tests run against both DV2 and DV2_draft as
equal partners; neither matches the executed design.]** DV2_draft is
populated for exactly three Big Tech firm-years — Meta 2021, 2022, and
2023, the only cases where a published Article 65 binding decision
documents both a draft and a final amount — and is reported as a
**descriptive table**, not estimated through the PPML / OLS / negative-
binomial grid that DV1 and DV2 receive (entry-50 decision 3; Chapter B §1,
§5 Stage 3). At N = 3, DV2 and DV2_draft are compared qualitatively rather
than tested for statistical convergence: the comparison speaks to whether
Article 65 review moved the DPC's draft amount materially in the small set
of cases where the public record discloses both figures, not to a
general claim about the limits of DPC discretion across the panel.

## 5. Alternative explanations and residual identification threats

A finding consistent with H1 can arise from mechanisms that have nothing
to do with DPC discretion. Three alternative readings deserve explicit
treatment before the estimation is run.

**Complaint composition.** A high-profile platform with hundreds of
millions of EU data subjects receives complaints from a different
population than a mid-sized IE-domiciled controller does. Vexatious
filers, data-subject confusion, and opportunistic legal probes timed to
public events are concentrated where attention is concentrated. If
high-footprint firms therefore face a higher *rate* of low-merit
complaints than smaller firms in the panel, a conversion-ratio measure
would fall without any actual under-enforcement. The mechanism is
selection on complaint quality; the DPC is not exercising discretion at
all. A sharp test requires per-controller complaint-disposition data, which
the DPC does not publish and which the Freedom of Information request that
sought it could not obtain — the DPC is statutorily outside the FOI Act for
these records (Chapter B §2). This confounder therefore cannot be closed
empirically and is carried as an acknowledged limitation into the discussion
chapter, read against the noyb and ICCL litigation record on DPC complaint
triage. It bears less directly on the headline DVs the design does estimate
(enforcement count and fine value), which do not divide by a complaint
denominator.

**Time-varying firm-level unobservables.** Firm-fixed effects absorb
time-invariant heterogeneity — a firm's long-run compliance posture, the
baseline scale of its data-processing footprint, the size of its
legal-and-policy team. They do not absorb within-firm change in any of
those dimensions over the panel window. Meta's data-protection function
in 2018 is not its data-protection function in 2025; Apple's
privacy-engineering apparatus expanded materially across the same period.
The within-firm reading therefore identifies on year-over-year change
conditional on an untestable assumption — that firm-level compliance
investment is uncorrelated with year-over-year change in IE footprint.
The structural contrast group (the four non-IE-LSA firms) gives partial
protection: it isolates threats that operate through DPC discretion from
threats that operate through any DPA's adjudication. A confound that
pushes all DPAs in the same direction — secular improvement in Big Tech
compliance, for instance — would survive the contrast. (The term
"structural contrast" replaces the earlier "falsification group" label:
the group's DV is structurally zero by LSA assignment, so no specification
could register a falsification failure — a test that cannot fail is not a
falsification test.)

**Reverse causality from enforcement to lobbying.** A firm facing
imminent enforcement may file more lobbying.ie returns than a firm in a
quiet enforcement period, making IV4 and IV5 partially endogenous to the
DV. The mechanical bound is small — returns are filed thrice-yearly with
a one-period reporting lag — but it is not zero. Treated as a known
limitation (Chapter B §6); a lagged-IV robustness check is named as
further work.

**What the design does rule out.** Time-invariant firm-level confounding
(firm-FE). Cross-DPA enforcement-culture confounding within the IE-LSA
subset (LSA held constant). DPC-capacity confounding of H1 specifically
(the Spec A / Spec B decomposition). Aggregate political-salience
confounding of both hypotheses is absorbed by year-FE in the firm-FE
specification; it is not tested as a named hypothesis at the firm level
now that H3 is descoped to the EU-27 backdrop chapter (PROCESS_LOG
entry 54).

**What it does not.** The dissertation does not claim to identify the
structural decomposition of capture versus capacity-binding from
observational data alone. The β_total − β_direct gap is a bound on the
capacity-mediated indirect effect, not a structural estimate. Where the
bound is large, the discussion chapter interprets the gap qualitatively
against the case-study material on DPC budget and staffing trajectories
(ICCL reports; the Schrems and noyb litigation record) and against the
Article 65 binding-decision corpus (Meta 2022 and 2023 as
constrained-discretion exemplars).

## 6. Decisions provisional pending supervisor input

Four methodology choices are currently open and each is discussed in this
chapter at its current lean rather than carried as an open item. Here, the writer's inclinations
are flagged as provisional pending supervisor input; where supervisor input
shifts a lean, the next draft of this chapter revises the affected section
accordingly. A fifth item, (e), records a *resolved* anticipated question
about the capacity control rather than an open choice; it is kept in this
section because it answers the same class of methodological challenge.

(a) **Cohort case-control sampling on the DV.** The comparison cohort is
rule-built from controllers named in the GDPR Enforcement Tracker as the
subject of DPC-issued decisions in 2018–2025 — a selection rule that
conditions on the DV. Including the cohort in the inferential pooled
specification would therefore contaminate identification. The current lean
is to drop the cohort from the inferential pooled spec entirely and use it
as descriptive context plus a cross-firm falsification baseline for the
Big Tech analysis. Alternatives considered and not chosen:
inverse-probability-of-selection weighting; redrawing the cohort by random
sampling from the population of IE-domiciled controllers.

(b) **Divergence-handling protocol for the convergence-in-sign rule.** The
proposal requires "convergence in sign" between the pooled and firm-FE
specifications for an H1 claim to hold but does not specify how to handle
divergence. The rule as pre-registered (analysis spec 2026-07-04, decision
2, locked before any estimate was seen) is: if the pooled and firm-FE
estimates agree in sign, the joint reading is "convergent" — a same-sign
classification only, which does not certify that the magnitudes agree; if
they disagree in sign and their 80 per cent wild-cluster-bootstrap
confidence intervals overlap, the joint reading is "uninformative" and
neither specification is picked as a winner; if they disagree in sign and
the intervals are disjoint, the joint reading is "divergent", both
estimates are reported, and the H1 / H2 verdict defers to a stratified
per-cluster reading conditioning on `dpc_lsa_flag` and on the cohort / Big
Tech sample split. [Corrected 2026-07-06: an earlier version of this
subsection inverted the overlap condition ("do not overlap →
uninformative") relative to the governing spec text; the spec text governed
at estimation time and matches the implementation in
`scripts/ie_three_spec.py`.] Alternatives considered and not chosen: a Mundlak (1978)
auxiliary-regression test; elevating firm-FE to primary and treating
pooled as descriptive.

(c) **Bank of Ireland Leopardstown CLG inclusion in IV1 / IV3.** IE087370
is a Company Limited by Guarantee, a non-commercial vehicle that does not
declare turnover or employee count in the comparable form that drives the
IE-receipts and IE-employment IVs for the rest of the cohort. The current
lean is to exclude IE087370 from BOI's IV1 and IV3 with a footnote in
Chapter B §3; the BOI cohort row remains a consolidation of the
commercial entities in the group.

(d) **Activation of the cohort's zero-fine-controls supplementation rule.**
The proposal's cohort-construction rule (b) allows supplementing the
fine-receiving cohort with zero-fine controls drawn from the largest
IE-domiciled corporates by Orbis-recorded turnover, to top up the cohort
toward the design's original 8–10 target. The current lean is to accept
N = 4 for Draft 1 and document the size limitation in Chapter B §6.
Reasoning: the cohort is descriptive-only under decision (a), so additional
zero-fine controls would not change inferential power; and supervisor input
on (a) may shift the calculus on whether 6–8 controls add anything
substantive.

(e) **Capacity measure versus a bare time trend (resolved 2026-07-07;
Major 2, pre-registered rule).** Ctl2 (DPC capacity, log annual budget) is
year-level and nearly collinear with a linear year trend — the correlation
between year and log budget is r ≈ 0.98 across the 2018–2025 window — which
invites the anticipated examiner's question: if log-budget were replaced
with a bare year index, would the Spec-B fits reproduce, making "capacity"
just a renamed time trend? The pre-registered trend-falsification rule
(review-fixes design spec 2026-07-06 §1, fixed before the refits were run)
answers this mechanically, and the answer is **no**: the R11 refits (linear
year index in place of Ctl2) match the sign of the headline-IV coefficient
in both the DV1 and DV2 cells but fail the log-likelihood conjunct — the
year-index fit is 1.99 per cent (DV1) and 4.88 per cent (DV2) worse in
log-likelihood than the corresponding Ctl2 fit, against a pre-registered
1 per cent equivalence band — so Ctl2 retains explanatory content beyond a
pure linear trend and the capacity half of H2 is *not* reframed as
descriptive co-trending. R12 (Ctl2 residualized on the same trend) is
consistent with that reading: the residualized-capacity refits move the
headline-IV coefficients away from the primary Spec-B values, as expected
when Ctl2 and the trend are distinct regressors. The identification caveat
nevertheless stands and is extended in the estimation module's stamped
output caveat: because Ctl2 is collinear with the year trend at r ≈ 0.98,
positive capacity coefficients are observationally equivalent to a secular
enforcement ramp under any trend-like confounder the year index does not
span — R11/R12 rule out "capacity is *only* a linear trend," not "the
capacity coefficient is causally capacity."

## 7. Limitations to disclose (dated block, review-major-fixes batch, 2026-07-07)

The adversarial review (`private_notes/peer_review_claude_2026-07-06.md`,
"Limitations to Disclose") drafted twelve items against the pre-batch grid.
The block below restates all twelve against post-batch reality — every
number below is read directly from the regenerated artifacts, not carried
over from the review's draft language — and adds a thirteenth item the
batch's own placebo rung surfaced. This is the canonical limitations
disclosure for the firm-level design; Chapter B §6 and `draft/outline.md`'s
limitations line cross-reference it rather than duplicating it in full.

1. **Power, not precision.** The confirmatory cell (`primary.dv1.iv2.pooled.A`,
   dv1 × iv2 pooled-A) has an 80% score-wild-cluster-bootstrap rate-ratio CI
   of (0.8789, 3.2345) per standard deviation of footprint, against the
   pre-registered bioequivalence region [0.80, 1.25] (`outputs/ie/three_spec_power.md`,
   Major 1). The CI exceeds the region: **"H1 verdict: underpowered null;
   H2's first conjunct not certified."** The design cannot certify absence
   of suppression, only absence of evidence for it at the achieved power.
   This replaces every earlier "precisely-estimated ≈0" framing.
2. **Effective inference base.** Firm-FE identifies from 5 firms on DV1
   (`retained_firms` = `g_eff` = 5: apple, bytedance, meta, microsoft,
   xcorp) and 4 firms on DV2 (`retained_firms` = 4, `g_eff` = 5; Apple
   drops because its sole enforcement event carries no fine). The
   FE-retained sample is Meta-dominated: 11 of the 19 concluded
   enforcement events (57.9%) and €2,849.5M of €4,035.0M total fine value
   (70.6%) among the FE-retained firms are Meta's (`data/ie/processed/bigtech_panel.csv`).
   Wild-cluster-bootstrap p-values in these cells rest on this small
   effective-cluster count and are reported descriptively (Major 4). The
   leave-one-firm-out rung (R20) confirms Meta is load-bearing rather than
   incidental: excluding Meta leaves both `r20.dv2.iv2.fe.A_drop_meta` and
   `r20.dv2.log_iv1.fe.A_drop_meta` not_estimable.
3. **Capacity–trend equivalence.** DPC capacity (Ctl2, log annual budget)
   correlates with a linear year index at r = 0.9806 across the panel
   window (computed on `data/ie/processed/combined_panel.csv`). The
   pre-registered trend-falsification rule (Major 2, §6(e) above) answers
   mechanically that the linear year index does **not** reproduce the
   Spec-B fits (loglik gap 1.99% on DV1, 4.88% on DV2, against a 1%
   equivalence band) — capacity is not reframed as descriptive
   co-trending. The identification caveat nevertheless stands on its own
   terms, independent of that rule's outcome: positive capacity
   coefficients remain observationally equivalent to a secular enforcement
   ramp under any trend-like confounder the year index does not span.
4. **DV source bias — now with a citable reconciliation artifact.** DV1/DV2
   are "tracker × census-reconciled": every entry in the GDPR Enforcement
   Tracker for the 17 sample firms is checked against
   `data/ie/dpc_decisions/dpc_decisions_census.csv` (27 cited rows, every
   row sourced to a primary DPC/EDPB URL and verbatim quote). The census
   itself carries residual limits, disclosed in its own README: of 427
   Irish-LSA EDPB Article-60 register entries pulled, 30 (7%) are corrupted
   at source, and 8 of the register's 11 special-outcome (non-amicable) IE
   entries are among the corrupted files, so their controller identities
   could not be recovered from the register itself; separately, roughly 46
   pre-mid-2022 register entries use an older template that blanks the
   respondent name entirely (`data/ie/dpc_decisions/CENSUS_README.md`).
   Decisions concluding in reprimands or orders without fines may still be
   undercounted where neither the tracker nor the census's own
   annual-report cross-check surfaces them.
5. **Consolidated-scope footprint.** For Apple, PDD, and Roadget, IE
   receipts (and, for Apple, IE employment) remain consolidated-group-scope
   figures: Apple's entire `iv1_ie_receipts` series is Apple Operations
   International's global consolidated filing — no ex-AOI standalone Irish
   series is observable in Orbis, so Apple's iv2 peak (0.85, 2022) is an
   upper bound, not a domestic estimate (PROCESS_LOG entry 48.1). Microsoft
   carries a smaller version of the same concern: its `iv1_ie_receipts`
   steps up from €88.72bn (2021) to €168.14bn (2022) partly because MS
   Investments (`IE686775`), a finance/holding vehicle with no reported
   Orbis turnover before 2022, contributes €52.37bn (~31%) of the 2022
   total (`data/ie/orbis_bigtech_2026-07-02/bigtech_orbis_tidy.csv`). The
   LinkedIn 18-month gap-fill period (microsoft/2024) adds a bounded,
   single-row FX-date sensitivity of ≈3.0% to `iv1_ie_receipts`
   (€8,601,880.5 th EUR at the committed Dec-31-2024 year-end rate versus
   €8,347,906.3 th EUR at the period-end rate; PROCESS_LOG Task-3 fix
   round, `data/ie/cro/linkedin_477441/README.md`).
6. **LinkedIn perimeter — closed except one structural gap.** The
   numerator/denominator mismatch flagged in the pre-batch review (DV1/DV2
   include LinkedIn's 2022 €310M decision; IV1/IV3 excluded LinkedIn
   Ireland) is closed for 7 of Microsoft's 8 panel years: the purchased CRO
   filings for LinkedIn Ireland Unlimited Company (CRO 477441) are merged
   into `iv1_ie_receipts`, `iv1_staffed_receipts`, and `iv3_ie_employment`
   for 2018, 2019, 2020, 2021, 2022, 2024, and 2025. **Calendar 2023 is
   left untouched, structurally, not as a data gap:** LinkedIn Ireland
   changed its financial year end from 31 December to 30 June during the
   transition, so no LinkedIn financial year closes in calendar 2023 — the
   period is subsumed into an 18-month filing (1 Jan 2023–30 Jun 2024)
   that books, unprorated (`period_months=18`, no division by 1.5), to
   panel year 2024.
7. **DV3 survivorship** (unchanged). Inquiry durations are observed only
   for concluded inquiries; open inquiries — including all inquiries
   against firms never fined in-window — are right-censored out of the
   measure.
8. **Lobbying measurement perimeter.** IV4/IV5 now cover two channels:
   the headline registrant-name-filed returns, and a supplementary
   client-field pull (`iv4_client`/`iv5_client`, additive columns; the
   headline columns are byte-identical to the pre-pull values). The
   client-field pull's CRO-number recall audit caught one client-name
   mismatch the exact-match filter would otherwise have missed (bytedance
   / "TikTok Technology Limited", CRO 635755, Return 93149) and added a
   "LinkedIn" search token to Microsoft's client-channel query. The five
   Big Tech firms observed at zero under the headline registrant channel
   (alibaba, booking, pdd, pinterest, snap) are also zero under the client
   channel (`data/ie/lobbying_ie/lobbying_client_field.csv`) — consistent
   with, though not dispositive of, the statutory-registration-threshold
   reading. The association channel (IBEC, Technology Ireland) remains
   entirely outside the perimeter.
9. **Estimation window.** iv2 specifications estimate on 2018–2024 (CSO
   GNI\*/GDP unpublished for 2025); iv1 is observed for 83 of 104 Big Tech
   firm-years (67 positive) and iv2 for 79 of 104 (all 13 firms, up from
   65/104 across 11 firms pre-R10-encoding). Missingness correlates with
   corporate-structure opacity and consolidated-scope choices (item 5), not
   with the enforcement DV.
10. **Multiplicity.** `primary.dv1.iv2.pooled.A` was designated the sole
    confirmatory cell ex ante (D4, 2026-07-06); the disclosure sentence —
    "The confirmatory designation was made on 2026-07-06, after the
    entry-50–53 results had been seen but before the post-correction grid
    of this batch was run; all other cells are exploratory" — ships beside
    every output that reports it. The remaining primary grid is a 60-cell
    family (59 exploratory + 1 confirmatory); the minimum score-WCB p among
    the bootstrap-inference-of-record cells in that family is 0.0361
    (`primary.dv1.iv5.pooled.A`), consistent with a global null at this
    family size. No multiplicity correction is applied.
11. **Direction of the lobbying association — now with a lag/lead read.**
    R16 (t−1 lag) versus R17 (t+1 lead), read mechanically
    (`outputs/ie/three_spec_results.csv`): in the pooled cells lag and lead
    coefficients are both positive and of comparable magnitude (e.g. dv1 ×
    iv4 pooled-A: lag coef 0.1844 / p 0.0576 versus lead coef 0.1755 / p
    0.0645) — no clean temporal ordering, consistent with a level /
    common-size confound (item 13). In the firm-FE cells the lag
    coefficient is consistently larger than the lead, which collapses
    toward zero (p 0.72–0.86 across the four dv × iv pairs) — mildly
    against a pure reverse-causation (enforcement → later lobbying) story,
    though these FE cells are underpowered (small `g_eff`, descriptive p's
    only). This softens, but does not resolve, the contemporaneity concern.
12. **Verdict conventions.** Verdict taxonomy v2 (same-sign / uninformative
    / divergent / not_estimable) with CI reps raised 1999 → 9999, a tie
    region (CI-endpoint inversion-p within 2 Monte Carlo standard errors of
    α = 0.20 classifies "uninformative"), and a None-CI rule (a
    non-invertible CI also classifies "uninformative"). Under this
    machinery **no cell in the post-batch grid is verdicted "divergent"**
    (`outputs/ie/three_spec_results.csv`, 12 verdict rows; was 2 pre-batch
    — dv2×iv2 and dv2×iv5, both now "uninformative | ci not invertible
    (fe)"). Every results table states the CI level explicitly: all
    reported intervals are 80% score-WCB intervals (exclusion of 0 ↔ p <
    0.20, not p < 0.05).
13. **The R18 placebo — a common-size-confound discipline (new, this
    batch).** The home-LSA placebo (Major 10 / D3) regresses the four
    non-IE-LSA firms' *home*-regulator fine value on IE footprint, where
    the DPC has no enforcement role: `r18.dv2_home.iv2.pooled` coef
    +1.5553, p_webb **0.0585** (n = 28, 4 firms); `r18.dv1_home.iv2.pooled`
    coef +0.5613, p_webb 0.3024. The pre-registered spec expected this rung
    to be not-estimable; it was estimable, and the dv2 cell sits at the
    edge of conventional significance. Any positive footprint→enforcement
    reading in the pooled cells (including the item-11 lobbying cells that
    cross 0.05 downward) must be discounted against this signal that iv2
    carries firm-size / common-size structure rather than DPC-specific
    behaviour.

---
