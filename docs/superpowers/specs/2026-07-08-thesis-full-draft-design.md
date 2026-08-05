# Design — First Full Thesis Draft ("Draft 2"): continuous document, 10,000 words

**Date:** 2026-07-08
**Session:** `thesis draft`
**Status:** ACTIVE
**Decided with:** Sarah (brainstorming session; approach + 4 design decisions pre-registered below)

---

## 1. Why this document exists

Draft 1 (2026-05-20/22) shipped as two skeleton chapters (`draft/01_research_design.md`,
`draft/02_data_and_protocol.md`) plus an outline. Supervisor feedback (Thomas Chadefaux,
2026-05-25, `private_notes/supervisor_feedback_2026-5-25.pdf`, gitignored) made five points:

1. **Drop the chapter format** — present a continuous thesis; the divisions "fragment the
   argument more than they organise it."
2. **Voice** — the text "reads as though it were generated rather than written"; he wants
   Sarah's phrasing, transitions, and connections, and finds the draft "very hard to read
   as it is." Repeated as the overall recommendation.
3. **Reader guidance** — each paragraph should guide the reader, not leave connections to
   be inferred.
4. **Introduction** — does not yet motivate the project: why does the question matter,
   what is at stake, for whom. The reader must be convinced before reaching methods.
5. **Hypotheses too hard to parse; causal inference needs explicit careful discussion**
   (his examples: unobservable drivers of enforcement intensity; larger firms attracting
   more frivolous complaints, which would *look like* preferential treatment).

Module requirements (provided by Sarah from the course handbook, on the record 2026-07-08):
**10,000 words**, deadline **10 August 2026**, examiners assess by **peer-reviewed journal
standards** (importance/formulation of RQ; appropriateness of evidence and tools; whether
interpretations are justified by results; contribution to knowledge). Word count
**excludes bibliography and appendices** (Sarah's ruling, brainstorm Q2).

Point 5's causal-inference substance has largely been engineered into the design since May
(complaint-composition threat in Ch A §5; DV4 dropped with the FOI refusal; contrast group;
R18 home-LSA placebo; firm-FE). The drafting job is to make that work visible in flowing
prose. Points 1–4 are the work of this draft.

## 2. Approach (chosen from three, 2026-07-08)

**Fresh continuous draft in journal-article shape, written in dependency order.** The
existing Ch A / Ch B are source material to mine — their content survives where it earns
its place; their structure and prose do not. Rejected alternatives: (2) restructure-and-
condense the existing chapters (carries the fragmentation and register Thomas objected
to; trimming 10.9k→2.3k reads worse than writing 2.3k fresh); (3) results-first assembly
with structure decided late (starves the introduction — the heart of the feedback).

## 3. Target document

**`draft/thesis.md`** — single continuous file (Decision 1: single file over per-section
files, so transitions and flow stay visible while writing). Contents:

- Title + abstract (200–300 words; outside the body budget)
- 1. Introduction
- 2. Theory and hypotheses
- 3. Institutional background
- 4. Research design and data
- 5. Results
- 6. Discussion (limitations inside — Decision 3)
- 7. Conclusion
- References (from the verified list; outside budget)
- Appendices (outside budget; see §7)

No "Chapter A/B" labels anywhere. Section status tracked with an HTML comment per section
(`<!-- status: skeleton | drafted | voice-passed -->`), stripped at export.

## 4. Word budget (Decision 2: results+discussion-weighted)

| Section | Budget | Carries |
|---|---|---|
| 1. Introduction | ~1,200 | Stakes-first motivation (feedback pt 4): one-stop-shop accountability, IE 68% concentration, RQ, contribution, roadmap |
| 2. Theory and hypotheses | ~1,700 | Capture vs capacity-binding contest; discretion construct (own synthesis per entry 56); H1/H2 restated in plain parseable language (feedback pt 5) |
| 3. Institutional background | ~600 | GDPR/OSS architecture; EU-27 stylised facts (IE 68% of fine value, ES count-vs-value inversion); country-level H1 null → firm-level pivot |
| 4. Research design and data | ~2,300 | Condensed from Ch A+B (10.9k words → 2.3k): unit/sample/period, variables in prose + one table, three specs + PPML + WCB, identification threats in prose, FOI refusal; protocol detail → appendices |
| 5. Results | ~2,200 | Descriptives (88.5% zero cells); H1 confirmatory cell as rule-certified underpowered null (per-SD RR CI 0.88–3.23 vs [0.80,1.25]); H2 capacity signature (all-positive ctl2, Webb p 0.12–0.29, year-level caveat, trend rule not triggered); lobbying sign pattern (pooled exploratory vs FE collapse); R18 placebo discipline; ladder summary |
| 6. Discussion | ~1,600 | Interpretation against the theory contest; Meta-dominated identification; FOI-refusal-as-finding (OSS opacity); Article-66 exclusion explanation (flagged rider); compact limitations passage from Ch A §7's 13-item block |
| 7. Conclusion | ~400 | RQ recap → answer → contribution → implications |
| **Total** | **10,000** | |

Budgets are targets ±10% per section; the 10,000 total is the hard constraint.

## 5. Drafting order (dependency, not reading order)

1. **Results** (numbers fresh; everything downstream reads off the findings)
2. **Research design and data** (mined from Ch A/B, condensed)
3. **Theory and hypotheses**
4. **Institutional background**
5. **Discussion**
6. **Introduction** (written near the end *deliberately* — it motivates the full story)
7. **Conclusion + abstract**

## 6. Voice protocol (Decision: "Claude drafts, deep voice-pass" mode)

- **Before any drafting:** build a one-page voice reference distilled from Sarah's own
  writing — the 2026-05-22 sent supervisor email and the 2026-07-06 draft are the primary
  samples (direct, first-person, concrete numbers, honest hedging, narrative transitions,
  occasional wry asides) — plus an anti-tell checklist: no bullet-stacked argument in body
  prose; no formulaic transition chains (Moreover/Furthermore); varied sentence rhythm;
  connections stated, not implied (feedback pt 3); tables for data, prose for argument.
  Lives at `draft/voice_reference.md` (committed; it documents an editorial method, not
  private content).
- **Per-section gate:** Claude drafts → Sarah rewrites/edits → only then is the section
  marked `voice-passed`. No section is complete on Claude's draft alone. The gate is a
  workflow state, not a suggestion.
- Every draft section is written against the voice reference; subagent drafters (if used)
  receive it verbatim in their prompts.

## 7. Appendices (outside word count)

- **A — Variables and measurement:** full variable table; per-firm IV1/IV3 aggregation
  rules; dual-denominator rationale. (Mined from Ch B §1/§3 — this is where Draft-1
  protocol prose survives.)
- **B — Data collection and verification:** census method, lobbying.ie pull + pagination
  fix, CRO gap-fills, cohort verification; pointers to REPRODUCE.md stages.
- **C — DPC FOI request + refusal** (as-sent letter, FOI-2026-28 refusal).
- **D — Full robustness ladder:** R1–R22 tables with the three retired/moot items
  documented (entry 55 reconciliation).
- **E — Decision-log excerpt:** load-bearing PROCESS_LOG entries (pivot, cohort lock,
  capacity-as-mediator, DV1 unit, FOI pivot).

Appendix depth is mine-and-place, not fresh writing; cuts from §4 land here.

## 8. Numbers and citations discipline

- **Every number entering the draft is re-verified at write time** against current
  artifacts: `outputs/ie/three_spec_primary.md`, `three_spec_h2_companion.md`,
  `three_spec_power.md`, `three_spec_change_log.md`, `three_spec_results.csv`, the DPC
  census, and PROCESS_LOG entries 54–56. Nothing is copied from Ch A/Ch B prose without
  re-verification (this absorbs the Mod-26 staleness rider — Ch B's stale numbers die
  with Ch B's prose).
- **Sidecar numbers map** `draft/thesis_numbers.md`: each numeric claim in the thesis →
  source artifact + field. Feeds the final cited-numbers-vs-pipeline review.
- **Citations:** only works on the verified reference list may be cited. The six
  master-file references still unverified per HANDOFF (Dal Bó 2006; Culpepper 2011;
  Culpepper & Reinke 2014; Dür, Marshall & Bernhagen 2019; Culpepper & Thelen 2020;
  Lee & Liang 2025) are Crossref/URL-verified before any of them is cited (standing
  rule: never construct DOIs/URLs from memory). New literature additions follow the
  same rule.
- **New-reference protocol (Sarah, 2026-07-08):** where the draft genuinely needs a work
  not on the current list, Claude *suggests* it — verified real, with a working
  link/DOI — and Sarah reads the work in full before it may be cited. Every suggestion
  is therefore a reading commitment: candidates must be few, load-bearing, and surfaced
  as early in the session as possible (not held until the theory section is drafted),
  so reading time exists before the 10 August deadline. Candidate references live in
  `draft/references.md` under a "candidate — pending Sarah's read" marker until she
  confirms; unconfirmed candidates cannot appear in `draft/thesis.md`.

## 9. Existing files

- `draft/01_research_design.md`, `draft/02_data_and_protocol.md`: untouched except a
  header note added the day `draft/thesis.md` first lands — "Draft 1 (superseded as
  thesis text by `draft/thesis.md`; retained as protocol documentation and appendix
  source)."
- `draft/outline.md` + root `outline with standards.md`: header note pointing to the new
  structure; not rewritten (historical).
- `draft/references.md`: grows into the thesis bibliography (verified entries only).
- REPRODUCE.md, outputs, data layer: read-only for this work.

## 10. Close-out (after all sections voice-passed)

1. Staleness sweep (`research-check-staleness`): CLAUDE.md, HANDOFF.md, outline headers.
2. PROCESS_LOG entry: the continuous-restructure decision + feedback incorporation record.
3. Adversarial review (`research-peer-review`) against the four examiner criteria +
   cited-numbers-vs-pipeline dimension.
4. Word-count verification (strip headers/tables/status comments; body ≤ 10,000).
5. PDF export deferred until Sarah circulates (draft-submission PDFs are stale; re-export
   then, per HANDOFF item 5b).

## 11. Out of scope

- Supervisor email re-verification (`private_notes/supervisor_email_draft_2026-07-06.md`)
  — separate deliverable, decoupled per entry-54 D1; numbers in it are superseded twice.
- MemPalace palace repair (SQLite FTS5 integrity failure, discovered this session —
  MemPalace refuses all calls; session filing at close will fail unless repaired; recovery
  notes go to `mempalace_recovery.md` if still broken).
- `git push origin main` (HANDOFF Day-1 item 1) — run at next commit point, not a design
  concern.
- Any change to the analysis pipeline, outputs, or data layer.

## 12. Risks

- **Voice-pass throughput:** 7 sections × Sarah-pass before 10 August. Mitigation:
  sections released to Sarah in drafting order as they complete, not as a batch.
- **Compression fidelity:** condensing 10.9k→2.3k of methods/data risks dropping a
  reviewer-critical caveat. Mitigation: the Ch A §7 limitations block + peer-review
  cited-numbers table are treated as checklists during mining; final adversarial review
  checks against the original chapters.
- **Null-result framing:** the thesis's headline is an underpowered null plus a capacity
  signature with honest uncertainty. The introduction and discussion must frame this as
  evidence-with-discipline (what the design *can* say) — journal standards reward this;
  a weak frame reads as "nothing found."
