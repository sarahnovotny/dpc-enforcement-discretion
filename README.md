# Inside the One-Stop-Shop: Big Tech's Irish Footprint and DPC Enforcement Discretion

MSc Political Science dissertation · Trinity College Dublin (Applied Social Data Science) · Sarah Novotny · 2026

---

> **PIVOT — 2026-05-03**
> The active dissertation design is Ireland-focused (firm × year, 2018–2025).
> The original EU-27 cross-national design is preserved as Chapter 1 backdrop and documented below under "EU-27 backdrop results".
>
> - **Active proposal:** [`proposals/Dissertation_Proposal_IE_Pivot_Novotny_25377750.md`](proposals/Dissertation_Proposal_IE_Pivot_Novotny_25377750.md)
> - **Superseded proposal:** [`proposals/Dissertation_Proposal_Lobbying_Novotny_25377750.md`](proposals/Dissertation_Proposal_Lobbying_Novotny_25377750.md) (SUPERSEDED 2026-05-03)
> - **Pivot decision:** PROCESS_LOG entry 27 (2026-05-03)
> - **Design spec:** [`docs/superpowers/specs/2026-05-03-thesis-ie-pivot-design.md`](docs/superpowers/specs/2026-05-03-thesis-ie-pivot-design.md)

---

## What this is

This repository contains the data collection pipeline, decision records, and analysis for a dissertation investigating whether Big Tech's economic footprint in Ireland predicts the intensity of GDPR enforcement actions against those firms by the Irish Data Protection Commission (DPC).

**Research question:** Does Big Tech's economic footprint in Ireland predict the intensity of GDPR enforcement actions against those firms by the Irish Data Protection Commission?

**Design:** Firm × year panel. 13 EU-designated firms (DMA gatekeepers + DSA-only VLOPs) × 2018–2025 = ~104 firm-years, plus a rule-built comparison cohort of 4 large IE-domiciled non-Big-Tech controllers (locked at N=4 per PROCESS_LOG entry 30; entry 28 has the cohort rule). Three specifications run side-by-side: pooled / firm-FE + year-FE / random effects (interpretive alternatives, not Hausman-gated). PPML primary; wild-cluster bootstrap inference.

The thirteen primary-sample firms are the same anchored sample from the original EU-27 design: seven DMA gatekeepers (Alphabet/Google, Amazon, Apple, Meta, Microsoft, ByteDance/TikTok, Booking Holdings) and six DSA-only VLOPs (X Corp, Snap, Pinterest, Alibaba, PDD/Temu, Roadget/SHEIN). Of the thirteen, nine have IE main establishments — the DPC is their LSA; four (Amazon LU, Booking NL, Snap GB, Alibaba NL) are adjudicated by other DPAs and serve as a within-panel structural contrast group, distinguished by `dpc_lsa_flag` (Ctl5).

---

## Status

**Current stage:** Combined panel complete (136 firm-years × 42 cols; 37 at the entry-49 row freeze, columns added since by entries 50–63 without changing a row) and the **three-spec analysis built and run** (PROCESS_LOG entry 50, 2026-07-05): pooled / firm-FE+year-FE / RE, PPML primary with score wild-cluster bootstrap, Spec A/B, robustness R1–R9 — results in `outputs/ie/three_spec_*`, byte-reproducible via REPRODUCE.md Part 1. DV2 rescaled to EUR millions (entry 51); H2 companion table (entry 52). **Review-major-fixes batch merged 2026-07-07 (entries 54–56):** census-reconciled DV1 (27 verified DPC decisions), guarded WCB inference, verdict taxonomy v2, robustness ladder R1–R22, power framing (`outputs/ie/three_spec_power.md` — H1 "underpowered null" rule-certified), cell-by-cell change log (`outputs/ie/three_spec_change_log.md`); 396/396 tests. **Draft 2 written (2026-07-08, entry 57):** the full thesis as one continuous 10,000-word document — `draft/thesis.md` (7 sections + abstract + appendices A–E + compiled references; body 9,996 words; 399/399 tests incl. the new word-count guard), incorporating the 2026-05-25 supervisor feedback; every numeric claim mapped to a pipeline artifact in `draft/thesis_numbers.md`. Draft-1 chapters retained as protocol documentation. Voice-pass complete 2026-07-30 (13/13 sections). **External peer-review remediation completed 2026-08-02 on branch `thesis/review2-fixes`, not yet merged to `main` (entry 63):** a Fable-5 adversarial review triaged against the artifacts, then a six-task batch — Romano–Wolf step-down multiplicity correction over the 35 bootstrap-inference primary cells (`outputs/ie/three_spec_multiplicity.{md,csv}`; nothing survives), the R18 placebo's missing 80% CIs computed, two new rungs (R23 LSA-9 confirmatory sample, R24 fine value excluding Article-65 decisions) taking the results grid to **192 rows** and the ladder to **R1–R24 / 118 estimated cells**, "pre-registered" corrected to "pre-specified" document-wide, the reference list rebuilt (47 entries as of entry 64), and a style pass stripping every workflow comment. A final whole-branch fix pass then disclosed the R23/R24 provenance (both rungs were added after the results were known) and extended the terminology sweep into the shipped outputs. **Merged to `main` 2026-08-03.** **Trim and review pass completed 2026-08-03 (entry 65):** body **11,114 → 10,768** through four redundancy classes, an analysis pass asking which apparatus earns its place, and section-level compression, each step gated by the author; the checklist's A items and the AI-use declaration are closed, and the residual 768-word overage is an accepted decision rather than an open one. **501 tests** (the registry fragment check is now a committed, tested script; 39 added 2026-08-03 by the reproduction test's remediations, including the repaired Enforcement Tracker collector). **Reproducibility and staleness sweep completed 2026-08-03:** `REPRODUCE.md` split into a current, runnable reproducer and `REPRODUCE_HISTORY.md`, the pre-split record; the whole doc surface swept. Remaining: the queued reference candidates and the PDF re-export.

### IE pivot (active)
- Active proposal committed: [`proposals/Dissertation_Proposal_IE_Pivot_Novotny_25377750.md`](proposals/Dissertation_Proposal_IE_Pivot_Novotny_25377750.md)
- Design specs: [`docs/superpowers/specs/2026-05-03-thesis-ie-pivot-design.md`](docs/superpowers/specs/2026-05-03-thesis-ie-pivot-design.md) (design) · [`docs/superpowers/specs/2026-07-04-three-spec-analysis-design.md`](docs/superpowers/specs/2026-07-04-three-spec-analysis-design.md) (analysis)
- Panel: `data/ie/processed/combined_panel.csv` (Big Tech 104 + controls 32); all IV/DV/ctl layers populated from public sources (the DPC FOI was refused in full 2026-06-16 — entry 40 — and the DV layer reconstructed from Enforcement Tracker × DPC decisions × EDPB registers)
- Results: `outputs/ie/three_spec_primary.md`, `three_spec_robustness.md`, `three_spec_results.csv` (192 rows), `three_spec_h2_companion.{md,csv}` (38 fits), `three_spec_power.md`, `three_spec_change_log.md`, `three_spec_multiplicity.{md,csv}` (Romano–Wolf, 35-cell family)
- Outstanding: PDF export. The reference candidates closed 2026-08-03 (entry 67), the reproducibility/staleness sweep closed the same day (entry 66), and the iv6 join closed as a decision not to join (entry 68.2 — the series was collected for the EU-27 phase but never joined to the firm panel, so the column is unpopulated and enters no estimated model)

### EU-27 backdrop results (preserved, motivates IE design)
- Panel assembled: `data/eu/processed/EU27_panel.csv` (216 rows × 28 columns)
- 2,900 EU-27 GDPR fines in panel window (2018–2025, €5.93B total); 3,082 raw *(post-2026-04-20 NL-mapping fix per PROCESS_LOG entry 23)*
- 1,452 Big Tech Commissioner meetings tracked (Juncker + both von der Leyen Commissions; `data/eu/lobbying/bigtech_commissioner_meetings.csv`)
- 184 EU-27 Big Tech subsidiaries mapped via Orbis
- 124 firm-year lobbying-cost declarations 2010–2025 via LobbyFacts historical
- Preliminary OLS: [`outputs/preliminary_ols.md`](outputs/preliminary_ols.md), notebook at [`notebooks/eu_02_ols.ipynb`](notebooks/eu_02_ols.ipynb)
- **H1 (country-level suppression) was not supported** in any specification. `hosts_bigtech_hq` β = −5.0 (n.s.) after entry-23 NL data fix.
- **H2 (scrutiny concentration) was supported** cross-sectionally and dynamically.
- **Key regularity:** Ireland alone accounts for 68% of EU GDPR fine value (€4.04B / €5.93B). Most Irish fines are cross-border OSS cases. This concentration finding motivates the IE firm × year design — not the country-level story.
- Decision history: [`PROCESS_LOG.md`](PROCESS_LOG.md) (65 entries to date; entries 1–26 cover the EU-27 phase)

---

## Orientation

| Document | Read when you want to... |
|---|---|
| [`PROCESS_LOG.md`](PROCESS_LOG.md) | Understand *why* the methodology is what it is — dated decision log including the pivot decision (entry 27) |
| [`REPRODUCE.md`](REPRODUCE.md) | Re-run the pipeline and regenerate every number in the thesis |
| [`REPRODUCE_HISTORY.md`](REPRODUCE_HISTORY.md) | See how the pipeline reached its current shape, including work planned but built differently. Not instructions |
| [`DATA_SOURCES.md`](DATA_SOURCES.md) | Understand data provenance, licensing, and access constraints |
| [`CLAUDE.md`](CLAUDE.md) | (Claude Code sessions) project context and conventions |
| [`proposals/`](proposals/) | Read the formal dissertation proposals (active IE pivot + superseded EU-27) |
| [`docs/superpowers/specs/2026-05-03-thesis-ie-pivot-design.md`](docs/superpowers/specs/2026-05-03-thesis-ie-pivot-design.md) | Full IE pivot design spec: variables, estimation, identification, open questions |
| [`data/data_collection_plan.md`](data/data_collection_plan.md) | Read the original EU-27 data-collection plan. Pre-pivot (status block 2026-04-07) and superseded by `REPRODUCE.md`; kept as a record |

---

## Layout

```
.                           # thesis root
├── README.md               # This file
├── CLAUDE.md               # Project context for Claude Code
├── PROCESS_LOG.md          # Dated decision log (entry 27 = pivot)
├── REPRODUCE.md            # Pipeline re-run instructions (current, runnable)
├── REPRODUCE_HISTORY.md    # Pre-split reproducibility record; not instructions
├── DATA_SOURCES.md         # Provenance, licensing, retrieval
├── proposals/
│   ├── Dissertation_Proposal_Lobbying_Novotny_25377750.md   (SUPERSEDED 2026-05-03)
│   └── Dissertation_Proposal_IE_Pivot_Novotny_25377750.md   (active)
├── docs/superpowers/
│   ├── specs/2026-05-03-thesis-ie-pivot-design.md
│   └── plans/2026-05-03-thesis-ie-pivot-transition.md
├── instructions/           # Course brief
├── data/
│   ├── eu/                 # EU-27 data (Chapter 1 backdrop)
│   │   ├── lobbying/, enforcement/, orbis/, wgi/, manual/,
│   │   ├── _staging/, corporate_presence/, eurostat/, processed/
│   │   └── orbis_company_list.txt
│   └── ie/                 # IE pivot data (post-pivot)
│       ├── cro/            # CRO filings per firm-year
│       ├── lobbying_ie/    # lobbying.ie returns
│       ├── dpc_foi/        # DPC FOI request + responses
│       ├── noyb_edpb/      # complaints reconstruction
│       └── cso/            # IE GNI*, sector employment
├── notebooks/
│   ├── eu_01_eda.ipynb     # EU-27 EDA
│   ├── eu_02_ols.ipynb     # EU-27 preliminary OLS
│   └── ie_*.ipynb          # IE pivot notebooks (post-pivot)
├── scripts/
│   ├── assemble_eu_panel.py, eu_run_preliminary_ols.py,
│   │   collect_eu_*.py, build_eu_seminar_*pptx.py,
│   │   eu_eda_timeseries_ie_split.py  (EU-27 collectors/builders)
│   ├── collect_wgi.py, collect_eurostat.py,
│   │   collect_lobbyfacts.py, collect_sec_exhibit21.py,
│   │   process_orbis.py, validate_orbis.py,
│   │   eda_timeseries.py, build_nascar_figure.py  (scope-agnostic)
│   ├── collect_bigtech_orbis.py, collect_lobbying_ie.py, collect_cso_macro.py,
│   │   collect_guo_size.py, collect_dpc_capacity.py, collect_oss_flags.py,
│   │   collect_dpc_census.py, collect_dv3_durations.py  (IE collectors)
│   ├── assemble_bigtech_panel.py, assemble_ie_control_panel.py,
│   │   build_combined_panel.py                          (IE assemblers)
│   └── ie_three_spec.py, run_three_spec_analysis.py,
│       report_power_framing.py, ie_rw_multiplicity.py   (estimation)
├── outputs/
│   ├── preliminary_ols.md  # EU-27 results (preserved)
│   └── ie/                 # IE results (post-pivot)
└── private_notes/          # Gitignored scratch
```

---

## Related repositories and the private archive

- [`sarahnovotny/QTA`](https://github.com/sarahnovotny/QTA) (public) — Quantitative Text Analysis coursework (precursor project). The QTA final project analysed 1,658 public submissions to the EC's Open Digital Ecosystems consultation and identified seven stakeholder framings. The "Strategic Sovereignty & Procurement" and "Mobile Platform Gatekeeping" framings inform the theoretical background.

This repository is a snapshot of the author's private development archive. Commit hashes cited in `PROCESS_LOG.md` and `CLAUDE.md` refer to that archive's history, not to this repository's. The snapshot excludes a small set of licence-restricted raw data files — see "Data availability" below.

---

## Academic context

- **Programme:** MSc Political Science, Trinity College Dublin (ASDS stream — Applied Social Data Science)
- **Module:** POP77100 — Dissertation
- **Student ID:** 25377750
- **Deadline:** 2026-08-10

---

## License

See [`LICENSE`](LICENSE) for the full text. Three tiers:

- **Code** (`scripts/`, `tests/`, `notebooks/`): [MIT License](https://opensource.org/licenses/MIT) · © 2026 Sarah Novotny
- **Text, figures, and documentation** (`draft/`, `docs/`, `outputs/`, top-level markdown): [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · © 2026 Sarah Novotny
- **Data** (`data/`): per-source terms. Notably, Enforcement Tracker–derived files (including the assembled panels' enforcement columns) are [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), attribution "enforcementtracker.com, provided by CMS". Irish public-sector and EU sources are CC BY 4.0 or PSI equivalents with attribution. Full per-source detail in [`LICENSE`](LICENSE) and [`DATA_SOURCES.md`](DATA_SOURCES.md).

---

## Data availability

Everything needed to regenerate the reported results is either in this repository or re-fetchable via the collectors documented in [`REPRODUCE.md`](REPRODUCE.md). The public snapshot excludes a small set of licence-restricted raw files:

- **Raw Orbis exports** (Bureau van Dijk / Moody's; subscription data) — the assembled panels retain the derived firm-year values, which are also printed in the dissertation's tables; replicators with institutional Orbis access can refresh the pull (REPRODUCE.md Part 4.1).
- **LobbyFacts.eu raw HTML captures** — the site states no reuse licence; the extracted values are retained (the underlying data is EU Transparency Register data, CC BY 4.0).
- **CRO filed financial statements (PDFs)** — Irish PSI terms restrict redistribution of filing images; the transcribed firm-year facts with per-cell source citations are retained.
- **Local reference copies of published papers** — third-party copyright; see `references.md` for the full citation records.

Two on-disk evidence-freeze archives (EDPB register pull 2026-07-27; legal landing pages 2026-07-29) are local-only by design; their tracked manifests (`data/ie/edpb_archive_manifest_2026-07-27.md`, `data/ie/legal_pages_archive_manifest_2026-07-29.md`) document contents and re-derivation.

---

## How to cite

If you use this work, please cite:

> Novotny, S. (2026). *Inside the One-Stop-Shop: Big Tech's Irish Footprint and DPC Enforcement Discretion*. MSc dissertation, Trinity College Dublin.

BibTeX:

```bibtex
@mastersthesis{novotny2026onestopshop,
  author = {Novotny, Sarah},
  title  = {Inside the One-Stop-Shop: Big Tech's Irish Footprint and
            DPC Enforcement Discretion},
  school = {Trinity College Dublin},
  year   = {2026},
  type   = {MSc dissertation},
  note   = {ORCID: 0009-0007-3178-4847},
  url    = {https://github.com/sarahnovotny/dpc-enforcement-discretion}
}
```

A machine-readable [`CITATION.cff`](CITATION.cff) is included; GitHub renders it as a "Cite this repository" button.

---

## Contact

Sarah Novotny — snovotny@tcd.ie · ORCID: [0009-0007-3178-4847](https://orcid.org/0009-0007-3178-4847) · Trinity College Dublin

Questions, issues, or reuse requests: open a GitHub issue on this repository.

---

## AI-assistance disclosure

This project was developed with substantial AI assistance (Claude Code, Anthropic). Data-collection scripts, panel assembly, estimation code, and document drafts were produced in AI-assisted sessions directed and reviewed by the author. Every analytical decision is recorded with its rationale in [`PROCESS_LOG.md`](PROCESS_LOG.md); every numeric claim in the dissertation text is mapped to a pipeline artifact in `draft/thesis_numbers.md`; the dissertation's argument, design decisions, and final wording are the author's (per-section voice-pass completed 2026-07-30). The process records shipped in this repository (`PROCESS_LOG.md`, `CLAUDE.md`, `docs/superpowers/`) are the working receipts of that workflow.
