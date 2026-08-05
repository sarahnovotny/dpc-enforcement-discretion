# Design Spec — IE Pivot: Big Tech Footprint and DPC Enforcement Discretion

**Date:** 2026-05-03
**Status:** Draft (pending Sarah's review before implementation)
**Author:** Sarah Novotny, with Claude Code (session `thesis pivot`)
**Supersedes (in part):** `proposals/Dissertation_Proposal_Lobbying_Novotny_25377750.md` (2026-04-07). The original proposal's EU-27 cross-national design is reframed as Chapter 1 backdrop, not abandoned.

---

## 1. Background and motivation

### Where the prior design landed
The original dissertation design was a cross-national EU-27 panel (216 country-years, 2018–2025) testing whether Big Tech's structural market power suppresses GDPR/DMA/DSA enforcement. Preliminary OLS (entries 20–24 in `PROCESS_LOG.md`) shipped 7 specifications:

- **H1 (suppression) was not supported in any specification.** `hosts_bigtech_hq` β = −5.0 (n.s.) post the entry-23 NL data fix.
- **H2 (scrutiny-concentration, alternative) was supported** cross-sectionally and dynamically. `num_bigtech_subsidiaries` β = +0.42 baseline; positive interaction with `post_gdpr` and `post_dmadsa`; positive interaction with EU-level lobbying and HQ status.
- **Empirical regularity surfaced:** Ireland and Spain together account for ~80% of EU-27 fine value; Ireland alone accounts for 68% (€4.04B / €5.93B post-NL-fix). Most Irish fines are cross-border one-stop-shop (OSS) cases where the DPC is the Lead Supervisory Authority (LSA).

### Why pivot
Three pressures converged:

1. **Seminar feedback (2026-04-22)** surfaced direction toward narrower, deeper engagement with the IE case. (Specific committee/audience commentary not yet logged in this repo's diary; pivot proposal is also a stakeholder conversation — see Open Questions.)
2. **N=27 with 3 treated clusters is structurally weak for inference** — peer-review entry 26 committed to wild-cluster bootstrap precisely because of this. Going to firm × year inside one country trades cross-national variation for a sample where (a) the unit of analysis is the actor with the alleged regulatory relationship, and (b) the data sources are richer per unit (CRO filings, lobbying.ie returns, DPC FOI).
3. **The most distinctive empirical asset of the existing work** is the IE concentration finding. Building a dissertation around investigating *why* IE carries the weight is intellectually unified with what the data actually shows.

---

## 2. Revised research question and hypotheses

### RQ
*Does Big Tech's economic footprint in Ireland predict the intensity of GDPR enforcement actions against those firms by the Irish Data Protection Commission?*

### Hypotheses
- **H1 (suppression).** Greater per-firm IE economic footprint (receipts, employment, lobbying activity) predicts *lower* DPC enforcement intensity per complaint received.
- **H2 (capacity-binding, conditional null).** H2 is the formal conditional null: after conditioning on DPC capacity (Ctl2) and case complexity (Ctl3), per-firm IE economic footprint is unrelated to DPC enforcement intensity. Empirical signature: β_footprint indistinguishable from zero, *paired with* a positive partial elasticity of enforcement on capacity (β_capacity > 0). Both conditions are required for substantive support; absent either, the result is read as "evidence inconclusive between H1 and H2," not as positive evidence for either mechanism. (Reframed in PROCESS_LOG entry 29 from earlier "capacity-not-capture" wording, which was operationally a null but did not name itself as one.)
- **H3 (concentrated-scrutiny, carry-over).** Within Big Tech, enforcement intensity rises with EU-wide regulatory salience (post-GDPR, post-DMA/DSA) regardless of firm-level footprint — aggregate DPC capacity is the binding constraint, not firm-level discretion.

### Claim shape
**C-primary** (firm × year panel, firm + year FE, PPML, wild-cluster-bootstrap inference) with **B-fallback** (cross-firm correlations with rank tests) if per-firm complaint data is unavailable. FOI to the DPC is the path-critical week-1 deliverable.

### Provisional working title
*Inside the One-Stop-Shop: Big Tech's Irish Footprint and DPC Enforcement Discretion.*

---

## 3. Unit of analysis, sample, geography

### Unit
Firm × year, where "firm" = aggregate of all IE-domiciled legal entities operating under one ultimate parent (e.g., Apple Sales International + Apple Operations International + Apple Distribution International → one "Apple" firm-year row).

### Sample
Primary sample: 13 EU-designated firms from the existing panel.
- **DMA gatekeepers (7):** Alphabet (Google), Amazon, Apple, Meta, Microsoft, ByteDance (TikTok), Booking Holdings
- **DSA-only VLOPs (6):** X Corp, Snap, Pinterest, Alibaba, PDD Holdings (Temu), Roadget (SHEIN)

Canonical list: `data/eu/manual/hq_locations.csv` (13 rows; pre-pivot drafts of this spec and the proposal substituted "LinkedIn" for Snap, in error — LinkedIn is a Microsoft Ireland subsidiary, not a separately-designated panel firm; corrected in the cascade decision filed as PROCESS_LOG entry 28).

**LSA partition.** Of the thirteen, nine have their EEA main establishment in Ireland and the DPC is therefore their LSA: Alphabet, Apple, ByteDance, Meta, Microsoft, X Corp, Pinterest, PDD/Temu, Roadget/SHEIN. The other four are adjudicated by non-DPC LSAs: Amazon (Luxembourg's CNPD), Booking Holdings (Dutch AP), Alibaba (Dutch AP), Snap (UK ICO; post-Brexit operates without a directly-designated EU LSA, EU-representative arrangement to be documented in the data layer). All thirteen are retained in the panel with a binary control `dpc_lsa_flag` (Ctl5; see §4); the four non-IE-LSA firms are a within-panel falsification group.

**Comparison cohort.** Constructed by rule, not enumeration. Rule:
1. Every IE-domiciled controller named in the GDPR Enforcement Tracker as the subject of one or more DPC-issued decisions in 2018–2025 (the "fined-by-DPC" set).
2. Supplementary zero-fine controls drawn from the largest IE-domiciled corporates by Orbis-recorded IE-entity turnover that do not appear in (1), to a total cohort size of approximately 8–10 firms.

Every cohort firm is fully IE-domiciled with the DPC as its natural LSA (`dpc_lsa_flag` = 1) and is not Big-Tech-designated. Construction of the cohort by this rule is a Week-1 deliverable; the resulting list is locked in PROCESS_LOG before any inferential analysis runs. The cohort tests whether patterns identified in the Big Tech panel generalise across IE-domiciled controllers or are Big-Tech-specific.

### Geography
- **Primary:** Ireland-only firm × year analysis (Chapters 2–4)
- **Backdrop:** EU-27 enforcement landscape (Chapter 1) — reuses existing panel and the IE+ES concentration finding to motivate the IE deep-dive

### Time window
2018–2025 (8 years; matches existing panel; GDPR effective 2018-05-25). Pre-2018 included only as institutional-history backdrop.

### Methodological note on IE presence
All 13 firms have *some* IE legal entity (CRO filings + lobbying.ie returns expected for all). IE presence is operationalized as a **continuous variable** (turnover, employment, lobbying activity), not a binary. **Cross-border OSS fines count toward the DV** because the DPC is the LSA adjudicating — that is the empirical phenomenon the dissertation is investigating. First-week verification task: confirm CRO filings exist for all 13 across 2018–2025; flag genuine zero-years explicitly.

---

## 4. Variables

| Role | Variable | Operationalization | Source |
|---|---|---|---|
| **DV1** | Enforcement count | DPC decisions naming firm as controller (incl. OSS cross-border) | Enforcement Tracker + DPC press releases |
| **DV2** | Enforcement € | Total fines per firm-year | Enforcement Tracker |
| **DV3** | Processing time | Days from complaint receipt to decision | EDPB OSS register (decision dates) + DPC FOI (complaint-receipt dates) |
| **DV4** | Conversion ratio | Enforcement count ÷ complaint count | FOI-dependent (E-hybrid path) |
| **IV1** | IE receipts | Turnover of IE-domiciled entity (EUR) | CRO annual returns |
| **IV2** | IE receipts / IE GNI* | Relative footprint | CRO + CSO |
| **IV3** | IE employment | Avg. employees per CRO filing | CRO |
| **IV4** | Lobbying activity (A) | Count of returns filed by firm per period | lobbying.ie |
| **IV5** | Lobbying reach (B) | Distinct senior DPOs (Ministers, Sec-Gens, special advisors) named in returns | lobbying.ie |
| **IV6** | EU lobbying spend (C, robustness) | EU TR midpoint per firm-year | LobbyFacts (carry-over) |
| **Ctl1** | Global firm size | Global revenue (USD) | Orbis (carry-over) |
| **Ctl2** | DPC capacity | Annual budget (€) + headcount | DPC annual reports / EDPB |
| **Ctl3** | OSS share | % of firm's DPC cases that are cross-border OSS | EDPB OSS register |
| **Ctl4** | Year FE | 2018–2025 dummies | — |
| **Ctl5** | DPC LSA assignment | =1 if firm's EU main establishment is in IE; =0 otherwise | EDPB OSS register / `data/eu/manual/hq_locations.csv` |
| **Ctl6** | EDPB Article 65 flag | =1 for firm-year decisions where the final fine resulted from an EDPB binding decision under Article 65; supports DV2_draft robustness DV (added in PROCESS_LOG entry 29) | EDPB Article 65 binding decisions cross-referenced with Enforcement Tracker |

### IE GDP denominator
Use **modified GNI* (GNI-star)** — the CSO's adjusted measure designed to remove multinational distortions from headline IE GDP. Headline IE GDP is inflated by IP-asset relocations and aircraft-leasing balance-sheet effects; GNI* is the CSO-recommended denominator for analyses involving multinational receipts.

---

## 5. Estimation approach

### Specifications (run side-by-side)
1. **Pooled** (no firm FE) — cross-firm reading: do high-footprint firms see less enforcement-per-complaint?
2. **Firm FE + year FE** — within-firm reading: when a firm's footprint changes, does its enforcement intensity change?
3. **Random effects** — reported alongside pooled and firm-FE; choice between specs is interpretive (cross-firm reading vs within-firm reading), not gated by an asymptotic test that lacks power at N=13 (Hausman test reported for transparency only)

### Estimator
**PPML primary** (count and € DVs). Committed in PROCESS_LOG entry 26 from peer review; carries directly into the IE design.

### Inference
**Wild-cluster bootstrap** for SE inference. Even more important than in the EU-27 design because N=13 firms is smaller than N=27 countries. MacKinnon-Webb (2018) committed in PROCESS_LOG entry 26.

### Robustness ladder
- Negative binomial for count DV (overdispersion)
- OLS log(y+1) for comparison with prior EU-27 work
- Drop X Corp (post-Musk data quality)
- Drop firm-years with missing CRO filings
- Substitute footprint measures (employment-only / receipts-only / composite)
- Drop OSS cross-border cases (domestic-only DV) as sensitivity

### Cross-firm vs within-firm interpretation
The cross-firm reading lives in the pooled spec. Identification-style reading lives in the firm-FE spec. Both are reported and interpreted explicitly in the methodology chapter — not collapsed into a "preferred" specification. Reviewers get to see what each spec adds.

### Stratified reporting by LSA assignment
The methodology chapter reports per-firm enforcement count and value by `dpc_lsa_flag` descriptively, and the same statistics for the comparison cohort, before any inferential pass. The inferential firm-FE result identifies on the nine-firm IE-LSA subset where DPC discretion is the empirical phenomenon under investigation; the cross-firm pooled reading uses the full panel including the four non-IE-LSA firms (falsification group) and the comparison cohort, with `dpc_lsa_flag` entered as Ctl5. The two readings are reported separately in the results chapter.

### DPC capacity treated as mediator (paired-spec decomposition)
DPC capacity (Ctl2) is plausibly endogenous to the lobbying activity captured in IV4–IV5 (the legislative-starvation channel from the capture literature: Stigler 1971; Carpenter & Moss 2014). Treating Ctl2 as an exogenous control would absorb the very mechanism the dissertation tests (M-bias / mediator problem; Cinelli, Forney & Pearl 2024). Estimation responds with a paired decomposition: **Spec A** estimates the *total* effect of footprint on enforcement *without* Ctl2 and is the primary spec for the H1 directional test; **Spec B** estimates the *direct* effect *with* Ctl2 (and Ctl3) included and is the primary spec for the H2 conditional-null test. The difference β_total − β_direct is interpreted as a lower bound on the indirect effect operating through capacity. Both specs reported with bootstrapped CIs. (Added in PROCESS_LOG entry 29.)

### EDPB Article 65: draft vs final fine
Per Ctl6 in §4, firm-year decisions flagged with `edpb_article_65_flag = 1` are those where the final fine reflects EDPB-imposed adjustments under Article 65, not DPC unilateral choice. The methodology chapter therefore reports a draft-fine robustness DV (**DV2_draft**) for the IE-LSA subset, computed from the DPC's draft amount where it is documented in the published Article 65 binding decision and equal to DV2 elsewhere. H1 and H2 tests run against both DV2 and DV2_draft; convergence supports the discretion claim, divergence is reported as a substantive finding about the limits of LSA discretion in the one-stop-shop architecture. (Added in PROCESS_LOG entry 29.)

### Power and identification caveats (state up front in methodology chapter)
- N=13 firm clusters is below the asymptotic regime for cluster-robust inference. Wild-cluster bootstrap (committed) is the remedy but acknowledges the limit, not transcends it.
- IE turnover and IE employment from CRO filings are slow-moving year over year. Firm FE absorbs the level; identifying variation in the within-firm spec comes from year-over-year *changes* — these are small. Lobbying activity (lobbying.ie returns count) is more time-variable and likely carries the within-firm identifying signal more than turnover/employment.
- Pooled spec is more powerful but susceptible to firm-level confounders (sector, business model). Both readings need to converge in sign for the H1 claim to hold.

---

## 6. Literature pivot

### Carry-over from EU-27 design
- Stigler (1971) — economic theory of regulation
- Culpepper (2011) — *Quiet Politics and Business Power*
- Dür, Marshall & Bernhagen (2019) — interest groups and policy outcomes

### New core readings
- **Carpenter & Moss (2014)** *Preventing Regulatory Capture* (eds.) — definitive contemporary treatment of capture; distinguishes "material" from "cultural" forms
- **Bamberger & Mulligan (2015)** *Privacy on the Ground* — agency-firm interaction in privacy enforcement; closest US precedent for the IE/DPC question
- **Lynskey (multiple, LSE)** — DPC-specific scholarship
- **Veale & Borgesius (2021)** — GDPR enforcement architecture
- **Bennett & Raab (2006)** *The Governance of Privacy*
- **Kwak (2014)** "cultural capture" — relevant to the DPC's professional-network embeddedness with the firms it regulates
- **ICCL reports (2020–2024)** — Irish Council for Civil Liberties; aggressive empirical critiques of DPC enforcement pace; primary source material
- **Schrems / noyb litigation** — case law as evidence of DPC discretion
- **Mantelero (2017)** on DPA discretion specifically

### DPA discretion construct
Three forms; all in scope but **procedural discretion is primary**:
- **Procedural (primary):** which complaints to investigate, processing speed, case-prioritization → directly speaks to DV4 conversion ratio and DV3 processing time
- **Substantive:** fine amount within statutory range → speaks to DV2
- **Strategic:** case selection as signaling → narrative/qualitative reading

---

## 7. Repository decision and restructure

### Decision: pivot in place, do NOT start a new repo
Reasons:
- 522 MemPalace drawers pinned to the `asds_thesis` wing; new repo = either context split across two wings or hours of migration
- Existing data assets are load-bearing material for the IE-deep-dive motivation, not legacy clutter
- Git trajectory is itself thesis-relevant (defensible design evolution)
- Already-working pipeline (REPRODUCE.md, DATA_SOURCES.md, scripts, venv) carries forward at zero cost
- One canonical pivot moment (PROCESS_LOG entry 27 + dated proposal supersedure) marks the pivot cleanly

### Restructure: Option 3 (symmetric-but-minimal)

**Move (data subdirs):**
- `data/lobbying/` → `data/eu/lobbying/`
- `data/enforcement/` → `data/eu/enforcement/`
- `data/orbis/` → `data/eu/orbis/`
- `data/wgi/` → `data/eu/wgi/`
- `data/manual/` → `data/eu/manual/` (it's the EU-27 IE-CB classifier)

**Rename (clearly scope-specific scripts):**
- `scripts/assemble_panel.py` → `scripts/assemble_eu_panel.py`
- `scripts/collect_enforcement_tracker.py` → `scripts/collect_eu_enforcement_tracker.py`
- `scripts/run_preliminary_ols.py` → `scripts/eu_run_preliminary_ols.py`
- `scripts/build_pptx.py` → `scripts/build_eu_seminar_pptx.py`
- `scripts/build_pptx_10min.py` → `scripts/build_eu_seminar_10min_pptx.py`
- `scripts/eda_timeseries_ie_split.py` → `scripts/eu_eda_timeseries_ie_split.py`
- `scripts/collect_lobbyfacts_history.py` → `scripts/collect_eu_lobbyfacts_history.py`
- `scripts/collect_transparency_register_history.py` → `scripts/collect_eu_transparency_register_history.py`
- `scripts/collect_dpa_resources.py` → `scripts/collect_eu_dpa_resources.py`

**Rename (notebooks):**
- `notebooks/01_eda.ipynb` → `notebooks/eu_01_eda.ipynb`
- `notebooks/02_ols.ipynb` → `notebooks/eu_02_ols.ipynb`

**Leave alone (scope-agnostic):**
- `scripts/build_nascar_figure.py` (figure builder; could be used for IE later)
- `scripts/collect_wgi.py` (WGI is a generic dataset; lives in `data/eu/wgi/`)

**Add (new IE structure):**
- `data/ie/cro/`
- `data/ie/lobbying_ie/`
- `data/ie/dpc_foi/`
- `data/ie/noyb_edpb/`
- `data/ie/cso/`
- `outputs/ie/`

**Untouched:**
- `PROCESS_LOG.md` historical entries (canonical snapshots in time)
- `private_notes/` contents (gitignored)
- All top-level docs get *augmented* in step 5 below, not torn down

**Staleness sweep (research-check-staleness skill):**
After restructure, run sweep against `CLAUDE.md`, `README.md`, `REPRODUCE.md`, `DATA_SOURCES.md`, `HANDOFF.md`, `references.md`, and any notebook markdown cells citing renamed paths.

---

## 8. Implementation sequence

These steps run after Sarah approves this spec. They are not implementation actions of the brainstorming skill; they get planned in the writing-plans skill that follows.

### In-session work (this transition session, today)
1. **Restructure (Option 3)** + commit. ~45 min including staleness sweep.
2. **Write new proposal** → `proposals/Dissertation_Proposal_IE_Pivot_Novotny_25377750.md`. Header-link old proposal as superseded. ~1 hour.
3. **PROCESS_LOG entry 27** — formal pivot decision; file to MemPalace `asds_thesis/decisions`.
4. **Update top-level docs** — `CLAUDE.md` (new RQ, scope, hypotheses); `README.md` (new orientation); `HANDOFF.md` (post-pivot Day-1 actions); `REPRODUCE.md` (Stages 9–11 for IE collection / panel / analysis); `DATA_SOURCES.md` (new IE-specific section); `references.md` (new lit added).

### Post-session (week 1 onward, planned in writing-plans)
5. **File DPC FOI** (week-1 critical path; long lead time).
6. **Build CRO collector** — `scripts/collect_ie_cro_filings.py`.
7. **Build lobbying.ie collector** — `scripts/collect_ie_lobbying.py`.
8. **Build noyb/EDPB complaints reconstruction** — `scripts/collect_ie_noyb_edpb.py`.
9. **Assemble IE panel** — `scripts/assemble_ie_panel.py`.
10. **Run analysis** — three specs side-by-side, PPML, WCB.
11. **Draft Chapters 1 (EU backdrop), 2 (IE design), 3 (results), 4 (discussion / limitations).**

Steps 1–4 close out the pivot transition. Steps 5–11 are the dissertation work. Steps 1–4 are sequential prerequisites for 5–11; 6–8 can run in parallel.

---

## 9. Open questions / flags for Sarah

These are not blockers on the spec itself but need attention before or during implementation:

- **Stakeholder alignment.** Has the supervisor / committee been told the EU-27 design is being narrowed to IE? The seminar Q&A may have surfaced direction; if not, the new proposal is also a stakeholder conversation, not just a doc revision.
- **CRO data cost.** ~13 firms × 8 years × ~€2.50/document = ~€260. Confirm budget.
- **DV4 fallback discipline.** If FOI fails, the design degrades from C-primary to B-fallback. Spec the degradation criteria explicitly: at what point in the FOI timeline (e.g., week 8 with no useful response) do we lock in B-fallback? Default proposal: at the 8-week mark, lock B-fallback and proceed.
- **lobbying.ie historical depth.** The register has been live since 2015 — this gives 2015–2025 coverage, exceeding the 2018–2025 panel window. Lead-up data (2015–2017) provides a pre-treatment baseline.
- **CRO entity aggregation rules.** Apple has 3+ IE entities. Decide aggregation rule explicitly: sum all IE entities under one parent, or pick the single-largest, or report each separately as a robustness check. Default proposal: sum.
- **X Corp + ByteDance entity continuity.** X Corp is post-Musk Twitter International successor. ByteDance/TikTok IE entity changed structure 2023. Decide entity-history rules. Default proposal: trace successor entities; treat as continuous unless legal demerger.
- **LinkedIn-as-Microsoft aggregation: explicit acknowledgement in methodology chapter.** LinkedIn is a separately-designated DSA VLOP and a separately-registered EU TR / LobbyFacts entity, but is treated in this design as a Microsoft Ireland subsidiary under the "sum all IE entities under one ultimate parent" aggregation rule. Consequence: LinkedIn's DPC enforcement (e.g., the €310M 2024 decision) and LinkedIn's lobbying spend roll up into Microsoft's firm-year rows. The methodology chapter should disclose this aggregation explicitly with a one-paragraph acknowledgement, including a sensitivity-check option to report LinkedIn separately if a viva examiner probes "is the Microsoft DPC signal really LinkedIn?" (`scripts/eu_eda_timeseries_ie_split.py` already encodes the alias mapping per PROCESS_LOG entry 15.)

---

## 10. Success criteria

The IE pivot is successful at the end of the dissertation when:

- Per-firm, per-year DV (enforcement count, €, processing time) populated for ≥80% of cells in the 13×8 panel
- Per-firm, per-year IV (IE turnover, employment, lobbying activity, lobbying reach) populated for ≥80% of cells
- At minimum, pooled + firm-FE specs run with PPML + wild-cluster-bootstrap inference
- Chapter 1 (EU backdrop) draftable from existing assets without rerunning analysis
- Three forms of DPA discretion (procedural / substantive / strategic) discussed in Chapter 2 lit review, with procedural as the construct most directly tested

The IE pivot is successful at the end of *this transition session* when:

- This spec is committed to git
- Repo restructure is complete and tested (no broken references)
- New proposal is drafted and committed
- PROCESS_LOG entry 27 is filed
- All top-level docs reflect the pivot
- HANDOFF.md gives a future session a clean Day-1 task list
