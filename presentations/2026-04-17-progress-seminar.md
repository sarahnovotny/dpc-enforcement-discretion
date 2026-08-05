# Does Market Power Suppress Regulation?

**Big Tech Lobbying and the Enforcement Gap in EU Digital Sovereignty**

Sarah Novotny · MSc Political Science (ASDS) · Trinity College Dublin · 2026

> **Presentation format:** 15-minute progress-seminar talk. ~13 content slides with speaker notes. Audience assumed: supervisors and peers in a methods-oriented seminar. For a proposal defense or general-audience version, emphasis points are flagged in each slide's speaker notes.
>
> **To export:** render with `pandoc` or similar — e.g. `pandoc presentations/2026-04-17-progress-seminar.md -t beamer -o talk.pdf` for a Beamer PDF, or copy sections into Marp / Quarto / Reveal.js.

---

## Slide 1 — Title

**Does Market Power Suppress Regulation?**
Big Tech Lobbying and the Enforcement Gap in EU Digital Sovereignty

*Preliminary evidence (as of 2026-04-20): H1 suppression not supported in baseline; single H2 signal present. Full reading on slide 12.*

Sarah Novotny · MSc Political Science (Applied Social Data Science)
Trinity College Dublin · Progress seminar · April 2026

::: notes
"This is a progress update on my dissertation research. I'm looking at whether Big Tech's structural market power in EU member states systematically reduces enforcement of EU digital regulation. Today I'll cover the question, the research design, the data I've collected, and where the project is heading."
:::

---

## Slide 2 — The puzzle

**A specific case, and a pattern**

- Ireland hosts the EU headquarters of Meta, Google, Apple, Microsoft, ByteDance — and is the one-stop-shop supervisor under GDPR
- €151 million in digital industry lobbying in Brussels by 2025 — a 56% increase since 2021
- 733 organisations registered as lobbying on EU digital policy
- Ireland's Data Protection Commissioner: a former Meta lobbyist

::: notes
"The puzzle starts with Ireland, but the question is whether Ireland is a one-off or a pattern. Ireland's Data Protection Commission is responsible for first-line supervision of most major US Big Tech firms under the GDPR's one-stop-shop mechanism. It has been repeatedly criticised for slow investigations, preference for amicable settlements over sanctions, and most pointedly the appointment of a former Meta lobbyist as Commissioner.

Meanwhile, Corporate Europe Observatory and Brussels Times tracked digital lobbying at €151 million annually by 2025 — a 56% jump since 2021 — with over 700 organisations trying to influence EU digital policy. The question isn't whether Big Tech lobbies. It's whether structural market power, combined with that lobbying, systematically converts into weaker enforcement — and whether we can detect that pattern empirically across all 27 member states, not just in the Irish case."

*For general audience: spend more time on the Irish DPC story — it's sticky. For a defense panel: skip ahead quickly and get to the RQ.*
:::

---

## Slide 3 — Research question

**Do member states where Big Tech has greater economic presence and lobbying investment exhibit weaker enforcement of EU digital regulation?**

Scope: GDPR, DMA, DSA.
Design: large-N observational, cross-national, EU-27.
Period: 2018–2025.

::: notes
"The research question is explicit: do member states where Big Tech has a greater structural footprint show weaker enforcement of EU digital regulation? The regulations in scope are the three headline instruments — GDPR since 2018, and the DMA and DSA since 2023–2024. The design is large-N observational: I look across all 27 member states for the period 2018 to 2025, rather than doing a single-country case study of Ireland."
:::

---

## Slide 4 — Why this matters

**Regulatory capture in a multi-level governance system**

- EU writes the rules; member states enforce them
- Enforcement variation is a *feature*, not a bug — but it creates leverage
- If structural power converts to enforcement suppression, the EU's digital sovereignty agenda may be legislation without enforcement
- Tests classical regulatory-capture theory (Stigler 1971, Dal Bó 2006) in a transnational multi-level setting

::: notes
"Why does this matter theoretically and practically? The EU has a multi-level governance structure: the Commission and Parliament write the rules, but enforcement under GDPR, DMA, and DSA happens at the member-state level through national authorities. Variation in enforcement is actually by design, but it also creates leverage — Big Tech can concentrate pressure on the weakest enforcer.

If structural power translates into enforcement suppression, the EU's digital sovereignty legislation risks being rules without enforcement — precisely the outcome that substantial lobbying investment is designed to produce. The dissertation tests whether that conversion is empirically detectable, contributing to the regulatory capture literature by examining transnational corporate power in a multi-level system."
:::

---

## Slide 5 — Research design

**Panel design: EU-27 × 2018–2025 (N = 216 country-years)**

Two sources of identifying variation:
1. **Cross-sectional**: hosts of Big Tech EU HQ (IE, LU, NL) vs. states with no presence
2. **Temporal**: staggered regulation (GDPR 2018 · DSA 2024 · DMA 2024)

Core test: does enforcement lag in high-footprint states *after* new regulation kicks in?

**Threats addressed:**
- Reverse causality → lagged specifications
- Omitted variables → country fixed effects + institutional capacity controls

::: notes
"The panel is 27 member states by 8 years — 216 country-year observations. Causal identification relies on two sources of variation. Cross-sectionally, some states host major Big Tech headquarters — Ireland, Luxembourg, the Netherlands — while others have minimal direct corporate presence. That gives natural variation in structural exposure.

Temporally, the staggered introduction of these regulations — GDPR in 2018, then the DSA and DMA in 2023–24 — creates multiple moments against which enforcement trajectories can be measured. The core test is whether enforcement lags more in high-footprint states after new regulation is introduced.

The main threats to this design are reverse causality — maybe weak enforcement attracts Big Tech rather than the other way around — and omitted variables. I address the first with lagged specifications and the temporal design, and the second with country fixed effects plus explicit controls for institutional capacity, legal tradition, and development level."
:::

---

## Slide 6 — Company scope

**Anchored on the EU's own designations (N = 13 non-EU companies)**

**DMA gatekeepers (7):** Alphabet · Amazon · Apple · ByteDance · Meta · Microsoft · Booking Holdings

**DSA-only VLOPs (6):** X Corp · Snap · Pinterest · Alibaba · PDD (Temu) · Roadget (Shein)

**Why anchor on EC designations?**
- Principled and replicable — no "why X not Y?" critique
- Directly aligned with the RQ (these *are* the regulatory targets)
- EU-headquartered firms (Zalando) excluded — framing is about *foreign* pressure
- Non-commercial (Wikimedia) and adult platforms excluded — different regulatory logic

::: notes
"Rather than pick companies ad hoc — the FAANG five, the S&P tech sector, a size threshold — I anchor the sample on the EU's own designations. The DMA has designated seven gatekeepers; the DSA has designated additional Very Large Online Platforms. Filtering to non-EU-headquartered entities gives 13 companies.

This matters because it makes the selection rule principled and replicable. If a reviewer asks 'why not Oracle?' or 'why not Spotify?', the answer is 'because the Commission hasn't designated them'. The sample becomes what the EU itself has already determined is Big Tech for regulatory purposes, which directly aligns with the RQ.

A few exclusions are documented: Zalando is EU-headquartered, so including it would undermine the 'foreign Big Tech' framing. Wikimedia is a non-profit — different lobbying logic. Adult platforms are regulated under DSA but the core regulatory concern is content moderation, not market power."
:::

---

## Slide 7 — Dependent variable: GDPR enforcement

**CMS Enforcement Tracker — 2,900 EU-27 fines, 2018–2025** *(filtered from 3,082 raw; includes the 42 NL fines restored by the 2026-04-20 mapping fix — PROCESS_LOG entry 23)*

- Total fine value: **€5.93 billion**
- **Ireland: 68% of all EU-27 fine value** (€4.04 B) — almost entirely cross-border cases against Meta, TikTok, LinkedIn, X/Twitter. *68.0% is the IE-cross-border share, unpacked on slide 11.*
- **Spain: 36% of all fines by count** (1,055 small domestic actions)
![Annual GDPR fine count + total value, EU-27, 2018–2025, stacked by country](figures/enforcement_timeseries.png)
- Constructed DV measures: fines count, total value, value-per-capita, DPA budget per capita

**Known limitation:** CMS is curated; smaller DPA decisions may be missing. Cross-validated against GDPRhub (noyb) where possible.

::: notes
"The dependent variable is enforcement intensity, operationalised via GDPR fines. I use the CMS Enforcement Tracker — the most comprehensive public dataset of GDPR enforcement actions. 2,900 EU-27 decisions between 2018 and 2025, totalling €5.93 billion. I'll flag one data-collection correction that landed two days ago: a case-sensitive name-mapping bug silently dropped 42 Dutch fines — the CMS tracker writes 'THE NETHERLANDS' with the definite article and my normaliser only matched 'NETHERLANDS'. Caught during a pre-seminar peer-review pass; fix is in PROCESS_LOG entry 23. The corrected totals are what's on the slide.

Two things jump out. Ireland issues 68% of all euro value — roughly €4 billion — concentrated in just a handful of cross-border decisions against Meta, TikTok, LinkedIn, and Twitter/X. Spain issues 36% of all fines by count — over a thousand smaller domestic actions. 'Enforcement intensity' has a count dimension and a value dimension, and they tell completely different stories about which member states are doing the enforcing.

I'll unpack what that Irish 68% actually is on slide 11 — because most of it isn't domestic enforcement at all.

DMA and DSA enforcement data is much thinner — those regimes started in 2024 — so GDPR enforcement is the analytical workhorse, with DMA and DSA as supplementary outcomes where available."
:::

---

## Slide 8 — Independent variable: corporate presence

**Orbis-sourced subsidiary mapping — 184 unique EU-27 entities across all 13 parents**

Coverage by country (top):
| Country | Subsidiaries | Parents present |
|---|---|---|
| Ireland | 37 | 11 of 13 |
| Germany | 21 | 6 |
| France | 17 | 7 |
| Netherlands | 16 | 6 |
| Belgium | 10 | 8 |
| Sweden | 10 | 6 |

**Validation:** 100% match against SEC Exhibit 21 disclosures; 13-of-13 companies appear as registered lobbyists.

::: notes
"The first independent variable is corporate presence — legal entities that each Big Tech parent controls in each member state. I source this from Orbis, which maps 184 unique EU-27 subsidiaries across all 13 parent companies, deduplicated on Bureau van Dijk ID.

Ireland's dominance is striking and confirms the Irish exceptionalism argument: 37 subsidiaries — more than twice the second-most-hosting country — and it hosts subsidiaries of 11 of the 13 designated parents. Germany, France, and the Netherlands form a clear second tier. Small economies have one or two subsidiaries each.

I validated the Orbis data three ways: a 100% match against SEC Exhibit 21 disclosures for US-listed parents, a cross-check against every company that registered as a lobbyist under IntegrityWatch, and explicit detection of multi-level ownership trees — Microsoft, for instance, uses deep holding structures while Alphabet consolidates flat, so deduplication on BvD ID matters."
:::

---

## Slide 9 — Independent variable: lobbying

**IntegrityWatch.eu — 1,452 Big Tech Commissioner meetings**

| Company | Registered entity | Declared cost (range) | Meetings |
|---|---|---|---|
| Meta | Meta Platforms Ireland | $\geq$ €10 M | 273 |
| Amazon | Amazon Europe Core | €9.0–9.9 M | 206 |
| Apple | Apple Inc. | €8.0–8.9 M | 163 |
| Microsoft | Microsoft Corp + LinkedIn | €7.0–7.9 M (+ LinkedIn IE) | 319 |
| Alphabet | Google Ireland | €5.5–5.9 M | 431 |
| ByteDance | TikTok Technology | €2.0–2.2 M | 54 |

**Across 3 Commissions:** Juncker (2014–19), von der Leyen I (2019–24), von der Leyen II (2024– )

::: notes
"The second IV is lobbying. I discovered that the canonical sources — LobbyFacts and the EU Transparency Register itself — are either dead or non-functional for programmatic access. The working path is IntegrityWatch, run by Transparency International EU, which mirrors the Transparency Register and adds Commissioner meeting tracking.

I have 1,452 individual Commissioner meetings involving the 13 Big Tech firms, spread across three Commission periods. Meta, Amazon, Apple, Microsoft, and Alphabet all disclose multi-million-euro lobbying budgets — in ranges, because the Transparency Register requires ranges rather than exact figures. Meta is the single biggest spender.

Two wrinkles worth flagging. First, X Corp withdrew from the Transparency Register after the Musk acquisition — their historical Twitter meetings are in the data but current spend is missing. Substantively interesting, empirically awkward. Second, lobbying data is EU-level, not country-level — firms lobby Brussels, not individual DPAs. That shapes how I use this variable."
:::

---

## Slide 10 — Controls

**Institutional, economic, and legal context**

| Variable | Source | Coverage |
|---|---|---|
| GDP per capita (PPS) | Eurostat | EU-27 × 2018–2025, complete |
| Population | Eurostat | Complete |
| Government effectiveness | World Bank WGI | EU-27 × 2018–2024 (only 2025 pending) |
| Legal tradition | La Porta et al. classification | Time-invariant |
| EU accession year / duration | Manual | Time-invariant |

**Not yet collected (deferred):** FRA/EDPB DPA budgets and staffing (PDF extraction); DESI composite score; data centre locations; revolving door (qualitative only).

::: notes
"Controls handle the obvious confounders: economic development via GDP per capita, political-institutional quality via the World Bank's government effectiveness indicator, legal tradition via the standard La Porta classification, and EU membership duration. All free, all complete for the EU-27.

A few controls are deferred: DPA budget and staffing data from the Fundamental Rights Agency requires PDF extraction I haven't validated yet; the DESI digital economy index is trivial to add; data centre locations are scraped from AWS, GCP, and Azure region pages. Revolving door data I've downgraded to qualitative evidence — there's no comprehensive structured source."
:::

---

## Slide 11 — What the data already shows

**Descriptive patterns (pre-analysis)**

- **Ireland is not an enforcement *leader*; it is an enforcement *conduit*.** The Irish DPC issues 68.0% of EU-27 fine value in just **14 cross-border decisions** against 4 multinationals: Meta (+Facebook/WhatsApp/Instagram), ByteDance (TikTok), Microsoft (LinkedIn), X Corp. Domestic Irish enforcement: **€3.3 M / 0.1% of EU-27 value**.
- **9 of 13 thesis-sample companies received *zero* IE-issued fines** (2018–2025): Alphabet, Amazon, Apple, Booking, Snap, Pinterest, Alibaba, PDD/Temu, Shein. This is the **H1-consistent** pattern in descriptives (see slide 12 for H1 / H2 named and regression-tested).
- **Spain generates order-of-magnitude more fines with small values** — enforcement *intensity* depends on how you count
- **Meeting frequency** spans 3 orders of magnitude across the 13 companies. Alphabet, Microsoft, Meta dominate

![IE split into cross-border (thesis-sample multinationals) vs. domestic controllers; same 2-panel layout as slide 7](figures/enforcement_timeseries_ie_split.png)

**Note:** These are descriptive patterns only. No inferential claims yet.

::: notes
"A few descriptive patterns already visible. Start with Ireland. Ireland issues 68% of all EU-27 fine value — but I want to unpack what that *is*. It's 14 cross-border decisions against four companies: Meta, TikTok, LinkedIn, and X. Everything else the Irish DPC has done over eight years — enforcement against Irish banks, universities, public bodies, Tusla — adds up to three million euros. A tenth of one percent of EU-27 totals. So Ireland is not enforcing a lot. It is the one-stop-shop conduit for a handful of multinationals that chose Ireland as their EU headquarters.

The second pattern is the mirror image: nine of my thirteen sample companies received zero Irish fines across the entire period — Alphabet, Amazon, Apple, Booking, Snap, Pinterest, Alibaba, Temu, and Shein. That is the pattern H1 (suppression, named formally on slide 12) predicts: concentrated attention on a few controllers, others escape. The alternative H2 — scrutiny-concentration — also gets descriptive support from the converse (big subsidiary presence ⇒ more attention). I want to be careful: zero fines is not the same as zero wrongdoing, and the pattern here is consistent with H1, not a confirmation of it. The regression on slide 12 tells the fuller story.

Spain, by contrast, generates an order of magnitude more fines by count, at much smaller average values. So the operationalisation of 'enforcement intensity' matters: count, value, and value-per-capita will tell different stories, and I'll report both as parallel dependent variables.

Meeting frequency across the 13 companies spans three orders of magnitude — Alphabet tops 400, Pinterest has 14. A Pareto distribution; the lobbying variable has to respect that skew.

No causal claims yet. The analysis hasn't started."
:::

---

## Slide 12 — Methods & preliminary results

**Hypotheses (named for this seminar)**

- **H1 (suppression):** β_Presence **< 0** — more Big Tech presence ⇒ weaker enforcement. Regulatory-capture reading (Stigler 1971, Dal Bó 2006).
- **H2 (scrutiny-concentration, alt.):** β_Presence **> 0** — more presence ⇒ more enforcement attention. Bigger-target / enforcement-follows-harm reading.

**Primary specification** (year FE + cluster-robust SE on country):

$$\log(\text{fine\_total}_{ct}+1) = \beta_1 \text{subs}_c + \beta_2 \text{hq}_c + \beta_3 \text{lobby}\_\text{yr}_t + \beta_4 \text{meet}\_\text{yr}_t + X_{ct}\gamma + \tau_t + \varepsilon_{ct}$$

*Country + year FE kept as sensitivity column; absorbs time-invariant IVs under the Orbis + TR snapshot (PROCESS_LOG entry 20).*

**Robustness ladder (shipped, `outputs/preliminary_ols.md`)**

- **R1 — count DV:** NB chosen over Poisson (Pearson χ²/df = 25.5 ⇒ strong over-dispersion)
- **R2 — value DV, IE-cross-border excluded:** drops 14 DPC cross-border fines = 68% of EU-27 fine value
- **R3 — lobbying cost at TR lower-bound** (primary uses midpoint; entry 17)
- **Dynamic interaction specs** (entry 17 identification, ran 2026-04-20): three interactions (subs × post-GDPR, subs × post-DMA/DSA, lobbying × EU-HQ). All identified under year FE + cluster-robust SE. **See backup slide 15** — I'll pull it up for Q&A if the panel wants the dynamic evidence.

**Preliminary result** (N = 189 country-years, 2018–2024; listwise on WGI 2025; post-NL-fix per entry 23)

| IV | Baseline β | R2 ex-IE-CB β | Reads as |
|---|---|---|---|
| `num_bigtech_subsidiaries` | **+0.42**\*\*\* | **+0.35**\*\*\* | H2 (scrutiny-concentration) |
| `hosts_bigtech_hq` | −5.0 (3.9) | −5.0 (3.9) | not significant |

Single-signal preliminary: **H2 supported; H1 not supported** in the main-effect baseline. All three dynamic interactions (backup slide 15) also point opposite the H1 direction — the presence-enforcement link *amplifies* with each regulatory wave.

::: notes
"On methods — and what we already see.

Two competing hypotheses, named explicitly for the record. H1 is the suppression hypothesis that motivates the thesis title: more Big Tech structural presence, weaker enforcement. H2 is the alternative: more presence, more enforcement attention, because regulators go where the targets are. I hadn't formalised H2 in the proposal, but the preliminary regression forces me to put it on the table.

The primary specification is a log-fine-total OLS with year fixed effects and cluster-robust standard errors on country. I've deliberately dropped country fixed effects from the *primary* because my key IVs — subsidiary count from Orbis, HQ status, legal tradition, lobbying cost — are time-invariant in a single Orbis snapshot, and country FE would absorb them. Country + year FE is kept as a sensitivity column. This deviation from the proposal-era spec is documented in PROCESS_LOG entry 20.

One honest note on identification before I report the coefficients: with time-invariant subsidiary counts and HQ indicators, the identifying variation for the primary IV is cross-country — 27 country anchors — rather than within-country over time. The 7 years per country provide replication under year FE, not temporal identification. Within-country temporal identification is reserved for the interaction spec per entry 17, which I'll return to at the end of this slide.

Robustness is the four-spec ladder that's already shipped in `outputs/preliminary_ols.md`. R1 is the count DV — Poisson fails the over-dispersion test by a factor of 25, so I report the negative-binomial instead. R2 re-runs the value regression with the 14 Irish DPC cross-border fines dropped — these are 68 percent of EU-27 fine value and the core one-stop-shop concern. R3 replaces the lobbying-cost midpoint with the TR lower-bound. The interaction specification — lobbying times post-GDPR per entry 17 — is unblocked by the LobbyFacts historical scrape (entry 21) but **not yet run**; that's the immediate next analytical step.

Now the preliminary table — and I want to flag a data-collection fix that changed these numbers since Saturday evening. An earlier version had 2,868 fines and β_hq = −16.3; a peer-review pass Monday morning caught that the Netherlands was silently dropped from the tracker by a case-sensitive name-mapping miss ('THE NETHERLANDS' vs 'NETHERLANDS'). With the 42 Dutch fines and their €353 M of value correctly included, the HQ coefficient collapses to non-significant. PROCESS_LOG entry 23 documents the fix; the numbers on this slide are post-correction.

Two coefficients worth reporting from the corrected table.

Subsidiary count enters at **plus 0.42** in the baseline, **plus 0.35** with IE-cross-border fines excluded. Both highly significant. That's H2 — scrutiny-concentration. Countries with more Big Tech subsidiaries get more enforcement action, not less. The R2 exclusion narrows the magnitude slightly but preserves the sign — the signal is not purely an Irish-DPC artefact.

HQ-hosting is not statistically significant — β ≈ −5.0 with SE 3.9. Before the NL fix this coefficient was β = −16 with narrow SE, which read as a clean H1-suppression signal. It was an artefact. Once Netherlands contributes its €350 M of fines across the panel, the HQ indicator doesn't carry a conditional effect you can read as suppression.

So the honest preliminary reading: **single signal, and it points H2, not H1**. More Big Tech presence, more enforcement — not less. I want to be careful — this is a cross-sectional identification on 27 country anchors, it doesn't speak to lobbying money's effect separately (that's absorbed by year FE at the main-effect level), and it doesn't speak to within-country temporal change because the Orbis snapshot is time-invariant. But it's what the data says right now.

If the panel wants the dynamic evidence, I have three interaction specifications on a backup slide — subsidiary count times post-GDPR, times post-DMA/DSA, and lobbying times EU-HQ-hosting. All three point opposite the H1 direction. Short version: H1 isn't supported either cross-sectionally or dynamically, and the presence-enforcement relationship amplifies as each regulatory wave kicks in. I'll flip to that slide if asked."
:::

---

## Slide 13 — Limitations, open questions, next steps

**Known limitations**

- **Lobbying is EU-level, not country-level** — can't test country-specific lobbying hypotheses directly. Core IV is presence; lobbying is contextual.
- **Self-declared lobbying data** — ranges, not exact values; known underreporting
- **Ireland is both sample leader and analytical challenge** — one-stop-shop mechanism confounds attribution
- **DMA/DSA enforcement data is thin** — GDPR is the primary DV

**Open methodological questions — seeking feedback today**

1. **WGI 2025 missingness.** The WGI 2025 methodology revision (published 2026-03-18) closed the 2024 gap; 27 of 216 country-year rows (12.5%) remain unavailable for 2025 only. Options: (a) drop 2025 from WGI-controlled specifications — shrinks the DSA/DMA treatment window by one year; (b) forward-fill from 2024 — assumes within-country stability over one period; (c) multiple-imputation target — adds complexity for a 12.5% gap. Which tradeoff does the panel prefer?
2. **X Corp lobbying data after Register withdrawal.** X withdrew from the Transparency Register after the 2022 acquisition. Meeting records continue; declared costs stop. Options: (a) listwise deletion for X — loses a substantively interesting case; (b) impute from last-observed Twitter cost — assumes continuity across an ownership/disclosure discontinuity; (c) structural zero with a "disclosure-refusal" dummy — treats non-disclosure as a meaningful signal. Views?

**Next steps (priority order)**

1. **Country-varying lobbying data** → unblocks identified lobbying-channel tests (spec 7 caveat on slide 15). Candidate sources: France HATVP (mandatory since 2017) · Ireland `lobbying.ie` (per-designated-official records) · Germany Lobbyregister (since 2022). IE + FR + DE compilation is tractable post-seminar.
2. DPA budget/staffing extraction from FRA/EDPB reports → institutional-capacity control
3. Analysis notebooks: descriptive EDA, baseline specification, robustness
4. Scope sensitivity: DMA-only sample, EU-native comparison (Zalando), sector decomposition

::: notes
"Honest about limitations. The biggest is that lobbying data is EU-level, not country-level — there is no principled way to disaggregate a company's total EU lobbying spend across 27 member states. So the main country-level IV is structural presence, with lobbying as a contextual and time-varying factor. I think this is defensible, but it's a genuine design constraint. Self-declared lobbying data and the one-stop-shop mechanism compound the measurement challenges. DMA and DSA enforcement is also too new for serious panel analysis.

Two methodological choices I have not yet resolved and would value input on. First: the World Bank's Government Effectiveness indicator. The WGI 2025 methodology revision was published last month and closed the 2024 gap — only 2025 is still pending, so about 12% of my panel. I can drop 2025 from WGI-controlled specifications, forward-fill from 2024, or impute. Each option has a different cost: dropping shrinks my DSA and DMA treatment window by a year; forward-filling assumes institutional quality doesn't move year-to-year; imputation adds a layer of modeling on a control variable for a small remaining gap. Worth also flagging that the 2025 methodology revision retroactively updated 2018–2023 estimates — the values in my panel reflect that revision, not the pre-2025 vintage. I'd genuinely value panel guidance on the missingness question.

Second: X Corp withdrew from the EU Transparency Register after the Musk acquisition. I still have historical meetings — Twitter registered consistently until 2022 — but declared lobbying costs stop. Listwise deletion loses one of my thirteen cases, which matters with a small sample. Imputing from pre-acquisition Twitter spend assumes a disclosure-policy discontinuity shouldn't affect the estimate. The third option — coding the missing cost as a structural zero with a dummy — treats X's refusal to disclose as itself a signal. That feels substantively right but is harder to defend statistically. Views welcome.

Next steps, in priority order. Top item is country-varying lobbying data — the methodological caveat on the spec 7 interaction that I have on slide 15 is that lobbying in my current panel is EU-level only, one number per year for all 27 countries. A proper country-level lobbying-channel test needs country-varying lobbying data. National registers are the route: France's HATVP, Ireland's lobbying.ie, and Germany's Lobbyregister all have structured per-firm records. IE + FR + DE covers the HQ state I care most about plus two big non-HQ markets. That's a tractable post-seminar data collection that unblocks the clean identification of whether lobbying spend dampens or amplifies enforcement. Second: DPA budget and staffing data from FRA and EDPB reports — institutional capacity control that addresses an omitted-variable threat. Then analysis notebooks beyond the preliminary OLS: event-study, parallel-trends test, and the scope sensitivities — DMA-only sample, Zalando as an EU-native comparator, sector decomposition."
:::

---

## Slide 14 — Questions

**Thank you.**

- Full data pipeline + decision log: `github.com/sarahnovotny/research` (private); 24 PROCESS_LOG entries
- Preliminary regression + dynamic interactions: `outputs/preliminary_ols.md`
- Precursor: QTA final project on EU consultation framings
- Backup slide 15 available for questions on dynamic interaction evidence

Happy to discuss.

::: notes
"Thank you. Two specific things I'm seeking feedback on, in addition to general questions: the WGI 2025 missingness strategy, and how to handle X Corp's post-acquisition withdrawal from the Transparency Register. I'd also welcome methods feedback on the identification strategy, views on handling the Irish one-stop-shop problem, and pointers on additional data sources for DPA resources if anyone has worked with FRA or EDPB reports. Slide 15 is a backup with three dynamic-interaction specifications — I'll pull it up if anyone asks about the presence-times-post-treatment or lobbying-times-HQ results."
:::

---

## Slide 15 — Backup: Dynamic interaction evidence

*(Not part of the 15-minute talk — reserve for Q&A)*

**Identification.** Interact a country-varying IV with a year-varying treatment dummy → the product creates country × year variation that year FE does not absorb. Cluster-robust SE on `country_code`.

| Spec | Interaction term | β (SE) | p | Direction under H1 |
|---|---|---|---|---|
| 5 | `subs × post-GDPR` (year ≥ 2019) | **+0.343** (0.129) | 0.008 | opposite — H1 predicts < 0 |
| 6 | `subs × post-DMA/DSA` (year ≥ 2024) | **+0.263** (0.096) | 0.006 | opposite — H1 predicts < 0 |
| 7 | `lobbying × hosts_bigtech_hq` (IE/LU/NL) | **+5.24e-7** (1.83e-7) | 0.004 | opposite — H1 predicts < 0 |

**Reading.**
- Specs 5 + 6: presence-enforcement relationship *amplifies* post-treatment. Pre-GDPR (2018 only) the subsidiary-count effect is +0.12 (n.s.); post-GDPR +0.47 total. Pre-DMA/DSA baseline +0.38***; post-2024 +0.64.
- Spec 7: in EU-HQ-host states (IE, LU, NL), each €1 of aggregate EU Big Tech lobbying is associated with *more* enforcement than in non-HQ states, not less.
- **All three interactions point opposite the H1 direction.** Under H1 (capture dampens post-treatment response / capture dampens enforcement in HQ states) we expect β_{int} < 0. All three observed β_{int} > 0.

**Important caveat on spec 7.** Lobbying is EU-level (same value every country in a given year). Spec 7 therefore captures a *temporal correlation* — aggregate EU lobbying rises €23M→€43M over 2018–2024, and IE's enforcement-ramp (14 cross-border fines 2021–2025) lands in the same window. Directionally disconfirms H1; does **not** positively confirm an H2 *lobbying* mechanism. Clean identification of a lobbying-channel effect needs country-varying lobbying (dissertation scope).

**Identification caveats across specs 5 / 6.** (a) Spec 5 has one pre-GDPR year only (2018, also partial-year since GDPR entered force 2018-05-25) — thin pre-period. (b) Spec 6 has 6 pre vs 1 post year — better-identified post, thin post. (c) Parallel-trends not formally tested; event-study deferred to dissertation.

::: notes
"Backup slide — dynamic interaction evidence. I'll use this if the panel asks about the committed identification strategy from my decision-log entry 17.

The idea is straightforward: interact a country-varying variable with a year-varying treatment dummy. The product varies both by country and by year, so year fixed effects don't absorb it. Three specs.

Spec 5: subsidiary count times post-GDPR, where post-GDPR is year greater than or equal to 2019. Interaction coefficient plus 0.34, significant at one percent. The presence-enforcement relationship is stronger after GDPR than before it.

Spec 6: subsidiary count times post-DMA-DSA, year greater than or equal to 2024. Interaction coefficient plus 0.26, significant at one percent. The effect strengthens further after the 2024 designations.

Spec 7: lobbying cost times EU-HQ-hosting — IE, LU, NL. Interaction coefficient positive, significant. In EU-HQ states, each euro of aggregate EU Big Tech lobbying correlates with more enforcement than in non-HQ states.

All three interactions point opposite the H1 direction. Under H1 — capture dampens post-treatment response, lobbying dampens enforcement in HQ states — every one of these interaction coefficients should be negative. All three observed are positive.

Important caveat on spec 7 — this is the one I'd lean into if a methodologically-minded reviewer pushes. Lobbying cost is EU-level: one number per year, same across all 27 countries. So spec 7 doesn't actually identify a country-level lobbying effect. What it picks up is the gap between HQ-state enforcement trajectories and non-HQ-state enforcement trajectories, as aggregate EU lobbying rises from 23 to 43 million over 2018 to 2024. Ireland's cross-border enforcement ramps 2021 to 2025 alongside rising aggregate lobbying. That correlation is what spec 7 measures. Directionally it disconfirms the H1 capture-in-HQ-states reading; it doesn't positively confirm an H2 lobbying mechanism. Clean identification needs country-varying lobbying — per-DPA meeting counts or similar — which isn't in this panel. I treat spec 7 as an H1 falsification check, not as evidence for H2's lobbying channel.

Other identification caveats: spec 5 has one pre-GDPR year (2018), which is thin. Spec 6 has 6 pre versus 1 post year. I haven't formally tested parallel trends — that and an event-study go in the dissertation, not here."
:::

---

## Meta: fit for 15 minutes

| Slide | Topic | Target (s) |
|---|---|---|
| 1 | Title | 30 |
| 2 | Puzzle | 90 |
| 3 | Research question | 45 |
| 4 | Why it matters | 60 |
| 5 | Research design | 90 |
| 6 | Company scope | 90 |
| 7 | DV: GDPR enforcement | 90 |
| 8 | IV: corporate presence | 90 |
| 9 | IV: lobbying | 90 |
| 10 | Controls | 60 |
| 11 | Descriptive patterns | 90 |
| 12 | Methods | 90 |
| 13 | Limitations + next | 90 |
| 14 | Questions | 30 |
| **Total (slides 1–14)** | | **~17 min** |
| 15 | Backup — dynamic interactions | (Q&A only) |

15-minute target means trimming ~2 minutes. Easiest cuts:
- Slide 4 ("Why it matters") → shorten to a sentence, fold into slide 2
- Slide 10 ("Controls") → shorten to one line on the next slide

If you have visuals to add later (maps, time series), those trim speaker notes further.

---

## What's missing for a polished talk

1. **Maps / visuals.** Ireland-vs-rest is the story; show it. A choropleth of fine totals and a choropleth of subsidiary counts, side by side, make the pattern immediately visible.
2. **Time series.** Enforcement fine count or value per year, stacked by country. Shows the GDPR ramp and any country divergence.
3. **Summary regression table.** Even preliminary OLS results from what's already assembled would strengthen the talk.
4. **A single memorable number/slide.** Ireland's 4-billion share, or 431 Alphabet meetings — pick one and foreground it.

I'd suggest running the panel through a first-pass EDA notebook before the talk to produce slides 11's visuals concretely.
