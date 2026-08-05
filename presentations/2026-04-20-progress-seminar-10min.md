# Does Market Power Suppress Regulation?

**Big Tech Lobbying and the Enforcement Gap in EU Digital Sovereignty**

Sarah Novotny · MSc Political Science (ASDS) · Trinity College Dublin · 2026

> **Presentation format:** 10-minute progress-seminar talk. 9 content slides + 1 backup for Q&A. Audience: same panel as 17 April — supervisors and ASDS peers, methods-oriented. Findings-forward recut. Companion to `2026-04-17-progress-seminar.md` (15-min version); this is a new deliverable, not a replacement.
>
> **To export:** `pandoc presentations/2026-04-20-progress-seminar-10min.md -t beamer -o talk.pdf`

---

## Slide 1 — Title

**Does Market Power Suppress Regulation?**
Big Tech Lobbying and the Enforcement Gap in EU Digital Sovereignty

*Preliminary: H2 (scrutiny-concentration) supported; H1 (suppression) not supported in baseline.*

Sarah Novotny · MSc Political Science (Applied Social Data Science)
Trinity College Dublin · Progress seminar · April 2026

::: notes
"This is a 10-minute progress update — a compressed recut of what I showed last week. I'm leaning in on the piece of the project that has moved most: what the preliminary data is telling me, and how that reads against the literature. Quick flow — RQ, competing hypotheses, what the literature says about which should win, how I operationalise, where the data comes from and what's awkward about it, what I'm seeing, and what's next."
:::

---

## Slide 2 — Research question

**Do member states where Big Tech has greater economic presence and lobbying investment exhibit weaker enforcement of EU digital regulation?**

- Scope: GDPR, DMA, DSA · EU-27 · 2018–2025
- Motivating case: Ireland — one-stop-shop supervisor under GDPR, hosts the EU HQs of Meta, Google, Apple, Microsoft, TikTok
- Design: large-N observational; cross-sectional × temporal variation

::: notes
"The question is explicit: do member states where Big Tech has a greater structural footprint show weaker enforcement of EU digital regulation? Regulations in scope are the three headline instruments — GDPR since 2018, DMA and DSA since 2024. The motivating case is Ireland, which is the one-stop-shop supervisor for GDPR and hosts the EU HQs of most major US Big Tech. The design is large-N observational across all 27 member states — the question is whether Ireland is a one-off or a pattern."
:::

---

## Slide 3 — Competing hypotheses

**Two traditions, opposite predictions.**

- **H1 (suppression):** β_Presence **< 0** — more Big Tech presence ⇒ weaker enforcement.
  *Regulatory-capture reading* (Stigler 1971; Dal Bó 2006; Culpepper 2011).
- **H2 (scrutiny-concentration):** β_Presence **> 0** — more presence ⇒ more enforcement attention.
  *Enforcement-follows-harm / bigger-target reading* (Dür, Marshall & Bernhagen 2019; Lee & Liang 2025; Culpepper & Thelen 2020).

Named as competing, not nested. The empirics arbitrate.

::: notes
"Two hypotheses, named explicitly as competing not nested. H1 is the suppression hypothesis that motivates the thesis title — more Big Tech structural presence, weaker enforcement. That's the classical capture reading. H2 is the alternative — more presence, more enforcement attention, because regulators go where the targets are. I hadn't formalised H2 in the proposal, but the preliminary results force me to put it on the table as a real competitor, not as a fallback. The next slide lays out why the literature doesn't pre-determine which one should win."
:::

---

## Slide 4 — Literature gap

**The two traditions — and the gap they leave.**

*Capture side:*
- Stigler 1971 · Dal Bó 2006 — classical regulatory capture
- Culpepper 2011 *Quiet Politics*; Culpepper & Reinke 2014 — structural business power in low-salience technical venues

*Complicating side:*
- Dür, Marshall & Bernhagen 2019 — business *less* influential than citizen groups on EU outcomes
- Culpepper & Thelen 2020 *Amazon Primed* — platform power runs via consumer allegiance, not lobbying spend
- Lee & Liang 2025 — published *scrutiny-concentration* analog: lobbying firms attract more scrutiny, not less

**Gap:** no large-N country-year operationalisation of digital-regulation enforcement as a DV.

::: notes
"The literature review gives me two traditions that predict opposite things. The capture tradition — Stigler, Dal Bó, Culpepper's *Quiet Politics* — predicts that in low-salience technical venues, which enforcement decisions by national DPAs very much are, business dominates. That's the H1 reading. Against that, three complicating pieces I want the panel to have in mind. Dür, Marshall and Bernhagen's 2019 large-N study finds business groups are actually *less* successful than citizen groups on EU policy outcomes. Culpepper and Thelen's 'Are We All Amazon Primed?' argues platform power runs through consumer allegiance, not lobbying spend, which means my lobbying-cost IV should be a weak proxy. And Lee and Liang 2025 published a study in a different setting — SEC fraud enforcement — showing that lobbying firms attract *more* scrutiny, not less, and that scrutiny-concentration, not capture, explains the observed lower enforcement risk. That's literally my H2 in another literature. The gap my thesis fills: no one has done a large-N country-year operationalisation of digital-regulation enforcement as a dependent variable. The capture-vs-scrutiny question for *digital* regulation is empirically open — and that's what I'm testing."
:::

---

## Slide 5 — Operationalization

**Panel: EU-27 × 2018–2025 (N = 189–216 country-years)**

| | Variable | Source | Coverage |
|---|---|---|---|
| **DV** | GDPR enforcement intensity (fines count, value, value-per-capita) | CMS Enforcement Tracker | 2,900 EU-27 fines · €5.93B |
| **IV₁** | Big Tech subsidiary count, HQ indicator | Orbis (184 entities, 13 parents) | Snapshot (time-invariant) |
| **IV₂** | Lobbying cost, Commissioner meetings | IntegrityWatch.eu / TR | 1,452 meetings · 3 Commissions |
| **Controls** | GDP per capita, govt effectiveness, legal tradition, EU tenure | Eurostat · WGI · La Porta · manual | EU-27 × 2018–2025 |

**Sample:** 13 non-EU companies formally designated by the EC as DMA gatekeepers or DSA VLOPs.

::: notes
"One slide for the whole empirical apparatus. Dependent variable: GDPR enforcement intensity, operationalised via the CMS Enforcement Tracker — 2,900 EU-27 fines across 2018–2025, totalling 5.93 billion euros. I use fine count and fine value as parallel DVs because they tell different stories. Two independent variables. First, corporate presence from Orbis — 184 unique EU-27 subsidiaries across the 13 designated parent companies. This is a snapshot, so time-invariant under the panel. Second, lobbying — 1,452 Commissioner meetings and declared lobbying costs from IntegrityWatch, which mirrors the Transparency Register. Controls are Eurostat GDP per capita, World Bank government effectiveness, La Porta legal tradition, and EU membership tenure. Sample is the 13 non-EU-headquartered companies that the Commission has formally designated as DMA gatekeepers or DSA VLOPs — principled and replicable, anchored on the EU's own definition of who counts."
:::

---

## Slide 6 — Data provenance, options, challenges

**Three things the data forces me to decide about.**

1. **Orbis snapshot ⇒ time-invariant IV.** Subsidiary counts are fixed at the pull date. Consequence: country FE mechanically absorbs the IV of interest. Resolution: primary spec is year FE only; country + year FE kept as sensitivity (PROCESS_LOG entry 20, La Porta/Shleifer 2008 template).
2. **LobbyFacts dead, TR API defunct ⇒ IntegrityWatch.** The canonical sources I'd planned to use are non-functional. IntegrityWatch (Transparency International EU) is the working path. Coverage complete; methodology trades exact figures for declared ranges.
3. **Three known data issues surfaced in peer review** — NL case-mapping fix (entry 23, +42 fines / €353M restored); WGI 2025 missing (12.5% of panel); X Corp withdrew from TR post-acquisition (meetings continue, costs stop).

::: notes
"Three data-side decisions I want on the record. First: the Orbis data is a snapshot. Subsidiary counts are fixed at the date I pulled them, which means my key IV is time-invariant under the panel. That has a real methodological consequence — country fixed effects would mechanically absorb the variation I'm trying to identify. My primary spec drops country FE and uses year FE only, with country plus year FE as a sensitivity column. That follows the La Porta and Shleifer 2008 template for cross-country regression with structurally time-invariant IVs. Documented in PROCESS_LOG entry 20. Second: the canonical lobbying sources I was planning to use — LobbyFacts, the Transparency Register's programmatic API — are dead or defunct. The working path is IntegrityWatch, run by Transparency International EU. Coverage is complete; the trade is that lobbying costs are declared in ranges rather than exact values. Third: three data issues I want to flag transparently. There was a case-sensitivity bug in my name-mapper that was silently dropping 42 Dutch fines — caught in peer review Monday, fixed, documented in entry 23. The World Bank's WGI 2025 methodology revision closed the 2024 gap but 2025 is still pending, so 12.5 percent of my panel is missing on that control. And X Corp withdrew from the Transparency Register after the Musk acquisition, so meeting records continue but declared costs stop. I'd welcome panel guidance on the last two on slide 8."
:::

---

## Slide 7 — Preliminary findings

**Ireland is a conduit, not an enforcer — and the signal points H2, not H1.**

**The Ireland pattern (descriptive):**
- Irish DPC issues **68% of EU-27 fine value** = €4.04B
- = **14 cross-border decisions** vs. 4 firms (Meta, TikTok, LinkedIn, X)
- Domestic IE enforcement: **€3.3M / 0.1% of EU-27 value**
- **9 of 13 sample firms got zero IE fines** across 2018–2025

**Baseline regression** (N = 189; log(fine_total+1) OLS; year FE; cluster-robust SE on country):

| IV | Baseline β | R2 ex-IE-CB β | Reads as |
|---|---|---|---|
| `num_bigtech_subsidiaries` | **+0.42**\*\*\* | **+0.35**\*\*\* | **H2 supported** |
| `hosts_bigtech_hq` | −5.0 (3.9) | −5.0 (3.9) | n.s. |

Dynamic interactions (backup slide 10) point the same direction. Under H1 we should see β<0; we see β>0.

::: notes
"What the data is actually showing. Start with Ireland. The Irish DPC issues 68 percent of all EU-27 fine value — roughly 4 billion euros. But that's 14 cross-border decisions against four companies: Meta, TikTok, LinkedIn, and X. Everything else the Irish DPC has done over eight years — enforcement against Irish banks, universities, public bodies — adds up to 3.3 million euros. A tenth of one percent of EU-27 totals. Ireland is not enforcing a lot. It is the one-stop-shop conduit for a handful of multinationals. The mirror image is striking too: 9 of my 13 sample companies received zero Irish fines across the entire period. Now the regression. The primary specification is log fine total plus one OLS with year fixed effects and cluster-robust standard errors on country. Subsidiary count enters at plus 0.42 in the baseline, plus 0.35 with the 14 Irish cross-border fines excluded — both highly significant. The sign is *positive*. That's H2, not H1. More Big Tech presence, more enforcement, not less. HQ-hosting is not statistically significant. So the honest preliminary reading: single signal, and it points H2. Dynamic interactions on backup slide 10 — subsidiary count times post-GDPR, times post-DMA/DSA — all point the same direction. Under H1 the interaction coefficient should be negative. All three observed are positive. And to return to the literature slide: this is consistent with Dür-Marshall-Bernhagen, Lee and Liang, Culpepper-Thelen. Not an orphan finding."
:::

![Ireland split into cross-border vs. domestic controllers](figures/enforcement_timeseries_ie_split.png)

---

## Slide 8 — Limitations, open questions, next steps

**Known limitations**
- Lobbying is EU-level, not country-level — core IV is presence; lobbying is contextual
- Orbis snapshot ⇒ cross-country identification, not within-country temporal
- DMA/DSA enforcement data thin — GDPR is the analytical workhorse

**Two methodological questions for the panel**
1. **WGI 2025 missingness** (12.5% of panel): drop 2025 from WGI-controlled specs / forward-fill from 2024 / multiple imputation?
2. **X Corp post-TR-withdrawal**: listwise delete / impute from last Twitter cost / structural-zero-plus-disclosure-dummy?

**Next steps**
1. Country-varying lobbying from national registers (FR HATVP · IE lobbying.ie · DE Lobbyregister)
2. Method fixes: Poisson-PPML as primary (Cohn/Liu/Wardlaw 2022; Chen & Roth 2024); wild-cluster-bootstrap for N=27 (MacKinnon & Webb 2018)
3. DPA budget/staffing extraction (FRA/EDPB)

::: notes
"Three limitations I'm honest about. Lobbying data is EU-level, not country-level — there's no principled way to disaggregate aggregate EU lobbying spend across 27 member states. So my main country-level IV is structural presence, with lobbying as a time-varying contextual variable. Second, the Orbis snapshot means my identification is cross-country rather than within-country — the 7 years per country provide replication under year FE, not temporal identification. Third, DMA and DSA enforcement is too new for serious panel analysis, so GDPR is carrying the analytical load. Two methodological questions I'd genuinely value panel input on. First, the WGI 2025 missingness — drop, forward-fill, or impute, each with a different cost. Second, X Corp's post-acquisition withdrawal from the Transparency Register — listwise deletion loses a substantively interesting case, imputation assumes continuity across a disclosure discontinuity, structural-zero-with-dummy treats non-disclosure as itself a signal. Views welcome. Next steps in priority order. Top is country-varying lobbying data from national registers — HATVP in France, lobbying.ie in Ireland, the German Lobbyregister. IE plus FR plus DE is tractable post-seminar and unblocks a clean country-level lobbying-channel test. Second, two method fixes that came out of a pass over the econometrics literature since last week — moving Poisson-PPML to the primary specification over log-plus-one OLS, following Cohn-Liu-Wardlaw and Chen-Roth, and running wild-cluster-bootstrap inference given I'm at 27 clusters with only IE, LU, and NL as 'treated' HQ states. Third, DPA budget and staffing data from FRA and EDPB reports as an institutional-capacity control."
:::

---

## Slide 9 — Questions

**Thank you.**

- Full pipeline + decision log: `github.com/sarahnovotny/research` (private); 24 PROCESS_LOG entries
- Preliminary regression + dynamic interactions: `outputs/preliminary_ols.md`
- Precursor: QTA final project on EU consultation framings
- Backup slide 10 available for dynamic-interaction evidence

Happy to discuss.

::: notes
"Thank you. Two specific things I'm seeking feedback on beyond general questions — the WGI 2025 missingness strategy, and how to handle X Corp's post-acquisition withdrawal. Also happy to talk about the identification strategy, the Irish one-stop-shop problem, data sources for DPA resources, or anything else. Slide 10 is a backup with dynamic-interaction specifications — I'll pull it up if anyone asks."
:::

---

## Slide 10 — Backup: Dynamic interaction evidence

*(Not part of the 10-minute talk — reserve for Q&A)*

**Identification.** Interact a country-varying IV with a year-varying treatment dummy → the product creates country × year variation that year FE does not absorb. Cluster-robust SE on `country_code`.

| Spec | Interaction term | β (SE) | p | Direction under H1 |
|---|---|---|---|---|
| 5 | `subs × post-GDPR` (year ≥ 2019) | **+0.343** (0.129) | 0.008 | opposite — H1 predicts < 0 |
| 6 | `subs × post-DMA/DSA` (year ≥ 2024) | **+0.263** (0.096) | 0.006 | opposite — H1 predicts < 0 |
| 7 | `lobbying × hosts_bigtech_hq` (IE/LU/NL) | **+5.24e-7** (1.83e-7) | 0.004 | opposite — H1 predicts < 0 |

**Reading.**
- Specs 5 + 6: presence-enforcement relationship *amplifies* post-treatment. Pre-GDPR (2018 only) the subsidiary-count effect is +0.12 (n.s.); post-GDPR +0.47 total. Pre-DMA/DSA baseline +0.38***; post-2024 +0.64.
- Spec 7: in EU-HQ-host states, each €1 of aggregate EU Big Tech lobbying is associated with *more* enforcement than in non-HQ states, not less.
- **All three interactions point opposite the H1 direction.** Under H1 we expect β_{int} < 0. All three observed β_{int} > 0.

**Important caveat on spec 7.** Lobbying is EU-level (same value every country in a given year). Spec 7 captures a *temporal correlation*, not a country-level lobbying effect. Directionally disconfirms H1; does not positively confirm an H2 *lobbying* mechanism. Clean lobbying-channel identification needs country-varying lobbying (dissertation scope).

**Identification caveats across specs 5/6.** (a) Spec 5 has one pre-GDPR year only. (b) Spec 6 has 6 pre vs. 1 post year. (c) Parallel-trends not formally tested; event-study deferred to dissertation.

::: notes
"If the panel asks. Three dynamic interactions, all pointing opposite H1. Spec 5 — subsidiary count times post-GDPR — plus 0.34 with a one-percent p-value. Spec 6 — subsidiary count times post-DMA-DSA — plus 0.26, also highly significant. Spec 7 — lobbying cost times EU-HQ-hosting — positive and significant. Under H1 every one of these should be negative. All three observed are positive. Caveat on spec 7 — lobbying cost is EU-level, one number per year, so spec 7 is really picking up the temporal correlation between aggregate EU lobbying rising 23 to 43 million over 2018 to 2024 and Ireland's cross-border enforcement ramp 2021 to 2025. Directionally disconfirms H1; doesn't positively confirm an H2 lobbying mechanism. Clean identification of a lobbying-channel effect needs country-varying lobbying, which is in dissertation scope. Spec 5 has only one pre-GDPR year. Spec 6 has 6 pre versus 1 post. Parallel trends not formally tested — that's dissertation work."
:::

---

## Meta: fit for 10 minutes

| Slide | Topic | Target (s) |
|---|---|---|
| 1 | Title | 30 |
| 2 | RQ | 45 |
| 3 | Hypotheses | 60 |
| 4 | Literature gap | 60 |
| 5 | Operationalization | 75 |
| 6 | Data provenance | 75 |
| 7 | Preliminary findings | 120 |
| 8 | Limitations + next | 60 |
| 9 | Questions | 30 |
| **Total (slides 1–9)** | | **555 s ≈ 9:15** |
| 10 | Backup — dynamic interactions | (Q&A only) |

~45s buffer for transitions. If running long, slide 4 cuts first (drop one literature strand and tighten the gap statement); slide 6 cuts second (fold the NL fix into a one-liner on slide 7).

---

## What's different from the 17 April version

| Changed | From (15-min) | To (10-min) |
|---|---|---|
| Frame | Puzzle → RQ → design → variables → findings | RQ → hypotheses → lit gap → operationalization → data → findings |
| Hypotheses | Introduced on the methods slide (#12) | Named up front on slide 3 as competing |
| Literature | Implicit (Stigler/Dal Bó only in speaker notes) | Explicit slide 4 with capture vs. complicating traditions; H2 motivated in advance |
| Operationalization | Three slides (DV, IV₁, IV₂) + separate controls slide | One slide (#5) |
| Data story | Folded into DV/IV slides | Dedicated slide 6 for provenance + choices + challenges |
| Findings emphasis | ~1.5 min across slides 11 + 12 | ~2 min on slide 7, Ireland-conduit + H2 signal front-and-center |
| Cuts | — | "Why it matters" (slide 4 of 15-min), company-scope detail (slide 6 of 15-min), separate controls slide (slide 10 of 15-min) |
| Method fixes next-steps | Mentioned lobbying data only | Adds PPML primary + wild-cluster-bootstrap (Cohn/Liu/Wardlaw · Chen & Roth · MacKinnon & Webb) |
