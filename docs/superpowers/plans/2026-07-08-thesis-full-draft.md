# Thesis Full Draft ("Draft 2") Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Produce the first full continuous thesis draft (`draft/thesis.md`, 10,000-word body + appendices), incorporating the 2026-05-25 supervisor feedback, drafted in dependency order with per-section voice-pass gates.

**Architecture:** One markdown file built section-by-section in dependency order (Results first, Introduction near the end). Each section task = read named sources → write to a content checklist against the voice reference → verify every number against current artifacts and log it in the numbers sidecar → word-count check → commit → release to Sarah for voice-pass. A close-out task runs the staleness sweep, PROCESS_LOG entry, and adversarial review.

**Tech Stack:** Markdown prose. One small Python tool (`scripts/thesis_wordcount.py`) with a pytest test. Git.

**Spec:** `docs/superpowers/specs/2026-07-08-thesis-full-draft-design.md` — read it first; its §4 word budget, §6 voice protocol, and §8 numbers/citations discipline govern every task below.

**Source-of-truth files (drafter MUST read before any prose task):**
- `docs/superpowers/specs/2026-07-08-thesis-full-draft-design.md` — the governing spec
- `draft/voice_reference.md` — voice rules (created in Task 1; verbatim in every drafting prompt)
- `private_notes/supervisor_feedback_2026-5-25.pdf` — the feedback being incorporated (gitignored; extract with `pdftotext`)
- `outputs/ie/three_spec_primary.md`, `three_spec_robustness.md`, `three_spec_h2_companion.md`, `three_spec_power.md`, `three_spec_change_log.md`, `three_spec_results.csv` — results artifacts of record
- `data/ie/dpc_decisions/dpc_decisions_census.csv` + `CENSUS_README.md` — DV1/DV2 basis
- `PROCESS_LOG.md` entries 50–56 — analysis decisions + supersessions
- `draft/01_research_design.md` + `draft/02_data_and_protocol.md` — Draft-1 chapters (mine, never copy unverified numbers)
- `draft/outline.md` — Draft-1 structure (historical; the spec's structure supersedes it)
- `references.md` + `draft/references.md` — citation universe
- `outputs/preliminary_ols.md` + `notebooks/eu_01_eda.ipynb` outputs — EU-27 backdrop numbers

## Global Constraints

- **Body ≤ 10,000 words** (hard); per-section budgets ±10% (spec §4): Intro 1,200 / Theory 1,700 / Background 600 / Design&Data 2,300 / Results 2,200 / Discussion 1,600 / Conclusion 400.
- **Word count excludes:** abstract, references, appendices, headings, tables, HTML comments.
- **Voice:** every drafting prompt includes `draft/voice_reference.md` verbatim. No bullet-stacked argument in body prose; connections stated, not implied; tables for data, prose for argument. Sections carry `<!-- status: skeleton | drafted | voice-passed -->`; only Sarah flips a section to `voice-passed`.
- **Numbers:** every number written into `draft/thesis.md` is verified at write time against a named current artifact and logged as a row in `draft/thesis_numbers.md`. Never copy a number from Draft-1 prose (Ch A/Ch B) without re-verification.
- **Citations:** only works in `references.md`/`draft/references.md` with verified DOI/URL may be cited. Candidate new references go under a "candidate — pending Sarah's read" marker and MUST NOT be cited in `draft/thesis.md` until Sarah confirms she has read them. Never construct a DOI/URL from memory.
- **Git:** work on branch `thesis/full-draft`. Stage explicit paths only — **never `git add -A`** (shared repo; unrelated untracked projects). Commit message prefix: `thesis draft 2:`.
- **No "Chapter A/B" labels** anywhere in `draft/thesis.md`. Cross-references are to numbered sections ("Section 4") or appendices ("Appendix A").
- **Terminology guards (from entries 53–56):** "structural contrast group" (never "falsification group" — the falsification test is the R18 home-LSA placebo); "coefficient-stability diagnostic" for the Spec A−B gap (never "lower bound on the indirect effect"); H1 verdict is "underpowered null" with the per-SD equivalence framing; DV1 unit is "concluded DPC decision".

---

## File Structure

| File | Purpose | Task |
|---|---|---|
| `draft/voice_reference.md` | One-page voice rules + anti-tell checklist | 1 |
| `scripts/thesis_wordcount.py` | Per-section body word counter | 2 |
| `tests/test_thesis_wordcount.py` | Counter test | 2 |
| `draft/thesis.md` | The thesis (single continuous file, incl. appendices) | 3–12 |
| `draft/thesis_numbers.md` | Numeric-claim → artifact map | 3, grows 5–12 |
| `draft/references.md` | Thesis bibliography (verified only) + candidates | 4, grows 5–12 |

---

## Task 1: Voice reference

**Files:**
- Create: `draft/voice_reference.md`

**Interfaces:**
- Produces: the voice document included verbatim in every later drafting prompt.

- [ ] **Step 1: Read the two voice samples**

Read `private_notes/supervisor_email_draft_2026-05-22.md` and `private_notes/supervisor_email_draft_2026-07-06.md` in full. These are Sarah's own register: the target.

- [ ] **Step 2: Write `draft/voice_reference.md`**

Required contents (one page, ~400–600 words):

```markdown
# Voice reference — thesis Draft 2

> Distilled from Sarah's own writing (supervisor emails 2026-05-22 and
> 2026-07-06). Every thesis drafting prompt includes this file verbatim.
> Purpose: the supervisor's 2026-05-25 feedback said Draft 1 "reads as
> though it were generated rather than written." This file is the fix's
> first half; Sarah's per-section voice-pass is the second.

## Register (do)
- Direct declarative sentences; first person singular where the author acts
  ("I estimate", "I pre-registered", "I read this cautiously").
- Concrete numbers in-line, with plain-language glosses
  ("only 8 of the 104 firm-years have any enforcement at all").
- Honest hedging as argument, not decoration ("the sign pattern survives,
  the near-significance did not").
- Transitions that carry logic: each paragraph opens by connecting to what
  the reader just learned and closes pointing at what follows.
- Occasional dry aside where it earns its place ("leprechaun economics").
- Varied sentence length; paragraphs 3–6 sentences.

## Anti-tells (don't)
- No bullet-stacked argument in body prose (tables for data, prose for reasoning).
- No formulaic transition chains (Moreover / Furthermore / Additionally / In addition).
- No triadic filler ("comprehensive, rigorous, and robust").
- No unglossed jargon on first use; no acronym soup.
- No hedging stacks ("may potentially suggest the possibility").
- No section that opens by announcing itself ("This section discusses...").
- Never leave the reader to infer a connection (feedback pt 3): if two ideas
  relate, write the sentence that says how.

## Test
Read the paragraph aloud. If it could open with any topic and still scan,
it is filler. If a reader must look back two paragraphs to know why it is
here, the connective sentence is missing.
```

Adjust and extend with 3–5 verbatim exemplar sentences quoted from the two emails (choose ones showing transitions and hedging-as-argument).

- [ ] **Step 3: Editorial check**

Run: `wc -w draft/voice_reference.md`
Expected: 400–700 words; file contains "Register", "Anti-tells", and at least 3 quoted exemplars.

- [ ] **Step 4: Commit**

```bash
git checkout -b thesis/full-draft
git add draft/voice_reference.md
git commit -m "thesis draft 2: voice reference (feedback pt 2 — register + anti-tell rules)"
```

---

## Task 2: Word-count tool (TDD)

**Files:**
- Create: `scripts/thesis_wordcount.py`
- Test: `tests/test_thesis_wordcount.py`

**Interfaces:**
- Produces: `python scripts/thesis_wordcount.py draft/thesis.md` → per-section counts + body total; exit code 1 if body > 10,000. Function `count_sections(text: str) -> dict[str, int]` (section title → word count, plus keys `_body_total`, `_abstract`).

**Counting rules (must match spec §10.4):** body = text from the `## 1.` heading up to (excluding) the `## References` heading. Excluded everywhere: heading lines, HTML comments (`<!-- ... -->`, multiline), markdown table lines (starting with `|`), code fences and their contents. The abstract (between `## Abstract` and `## 1.`) is counted separately as `_abstract`. Everything from `## References` on (references, appendices) is ignored.

- [ ] **Step 1: Write the failing test**

Before writing it, open one existing test in `tests/` that exercises a `scripts/` module and copy its import convention (path-insert, package import, or conftest fixture — whatever the suite already does). The code below assumes `from scripts.thesis_wordcount import count_sections`; adapt that one line to match the repo.

```python
"""Tests for scripts/thesis_wordcount.py."""
import textwrap

from scripts.thesis_wordcount import count_sections

FIXTURE = textwrap.dedent("""\
    # Title of Thesis

    ## Abstract

    Ten words exactly are in this abstract sentence right here.

    ## 1. Introduction

    <!-- status: drafted -->
    Five words in this paragraph.

    | col | col2 |
    |---|---|
    | tables | ignored |

    ## 2. Theory

    Three words here. And four more words.

    ## References

    - Never counted (2026). *Ignored.*

    ## Appendix A

    Appendix words never count.
    """)


def test_section_counts():
    counts = count_sections(FIXTURE)
    assert counts["1. Introduction"] == 5
    assert counts["2. Theory"] == 7


def test_body_total_excludes_abstract_refs_appendices():
    counts = count_sections(FIXTURE)
    assert counts["_body_total"] == 12
    assert counts["_abstract"] == 10
```

- [ ] **Step 2: Run test to verify it fails**

Run: `source ~/Github/python3.12-venv/bin/activate && python -m pytest tests/test_thesis_wordcount.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'scripts.thesis_wordcount'` (or import error).

- [ ] **Step 3: Write the implementation**

```python
"""Per-section body word counter for draft/thesis.md.

Counting rules (spec 2026-07-08-thesis-full-draft-design.md §10.4):
body = sections from '## 1.' up to '## References'; headings, HTML
comments, table lines, and code fences never count; the abstract is
reported separately; references and appendices are ignored.
"""
import re
import sys

WORD_LIMIT = 10_000


def _strip_noncounting(text: str) -> str:
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.DOTALL)
    kept = []
    in_fence = False
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence or stripped.startswith("|") or stripped.startswith("#"):
            continue
        kept.append(line)
    return "\n".join(kept)


def count_sections(text: str) -> dict:
    counts: dict = {}
    # Split the document at every H2 heading, keeping the titles.
    parts = re.split(r"^## +(.+?)\s*$", text, flags=re.MULTILINE)
    # parts = [preamble, title1, body1, title2, body2, ...]
    body_total = 0
    in_body = False
    for title, body in zip(parts[1::2], parts[2::2]):
        n = len(_strip_noncounting(body).split())
        if title == "Abstract":
            counts["_abstract"] = n
            continue
        if re.match(r"1\.", title):
            in_body = True
        if title == "References" or title.startswith("Appendix") or title.startswith("Appendices"):
            in_body = False
        if in_body:
            counts[title] = n
            body_total += n
    counts["_body_total"] = body_total
    return counts


def main(path: str) -> int:
    with open(path, encoding="utf-8") as fh:
        counts = count_sections(fh.read())
    for title, n in counts.items():
        if not title.startswith("_"):
            print(f"{title}: {n}")
    print(f"ABSTRACT: {counts.get('_abstract', 0)}")
    total = counts["_body_total"]
    print(f"BODY TOTAL: {total} (limit {WORD_LIMIT})")
    return 1 if total > WORD_LIMIT else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "draft/thesis.md"))
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/test_thesis_wordcount.py -v`
Expected: 2 passed. Then run the full suite to confirm no regression: `python -m pytest -q` → 398 passed (396 + 2).

- [ ] **Step 5: Commit**

```bash
git add scripts/thesis_wordcount.py tests/test_thesis_wordcount.py
git commit -m "thesis draft 2: per-section word-count tool (10k body limit guard)"
```

---

## Task 3: Scaffold `draft/thesis.md` + numbers sidecar

**Files:**
- Create: `draft/thesis.md`
- Create: `draft/thesis_numbers.md`

**Interfaces:**
- Produces: the section skeleton every drafting task writes into; the sidecar table every drafting task appends rows to.

- [ ] **Step 1: Create `draft/thesis.md`**

```markdown
# Inside the One-Stop-Shop: Big Tech's Irish Footprint and DPC Enforcement Discretion

<!-- Draft 2 (started 2026-07-08). Continuous thesis per
     docs/superpowers/specs/2026-07-08-thesis-full-draft-design.md.
     Working title pending supervisor input (HANDOFF open question).
     Section budgets are body words, ±10%; check with
     `python scripts/thesis_wordcount.py draft/thesis.md`. -->

MSc Applied Social Data Science, Trinity College Dublin.
Student 25377750. Supervisor: Thomas Chadefaux.

## Abstract

<!-- status: skeleton | budget 200-300 | Task 11 -->

## 1. Introduction

<!-- status: skeleton | budget 1200 | Task 10 -->

## 2. Theory and hypotheses

<!-- status: skeleton | budget 1700 | Task 7 -->

## 3. Institutional background

<!-- status: skeleton | budget 600 | Task 8 -->

## 4. Research design and data

<!-- status: skeleton | budget 2300 | Task 6 -->

## 5. Results

<!-- status: skeleton | budget 2200 | Task 5 -->

## 6. Discussion

<!-- status: skeleton | budget 1600 | Task 9 -->

## 7. Conclusion

<!-- status: skeleton | budget 400 | Task 11 -->

## References

<!-- compiled from draft/references.md at close-out (Task 12) -->

## Appendix A — Variables and measurement

<!-- status: skeleton | Task 12 -->

## Appendix B — Data collection and verification

<!-- status: skeleton | Task 12 -->

## Appendix C — DPC FOI request and refusal

<!-- status: skeleton | Task 12 -->

## Appendix D — Robustness ladder (R1–R22)

<!-- status: skeleton | Task 12 -->

## Appendix E — Decision-log excerpt

<!-- status: skeleton | Task 12 -->
```

- [ ] **Step 2: Create `draft/thesis_numbers.md`**

```markdown
# Numbers map — draft/thesis.md

> Every numeric claim in the thesis body, mapped to its source artifact.
> One row per claim; added at write time (spec §8). Feeds the close-out
> cited-numbers-vs-pipeline review.

| # | Claim (as written) | Value | Source artifact | Locator (section/row/field) | Verified |
|---|---|---|---|---|---|
```

- [ ] **Step 3: Editorial check**

Run: `python scripts/thesis_wordcount.py draft/thesis.md`
Expected: all listed sections at 0–20 words (front-matter lines only); `BODY TOTAL` under 50; exit 0.

- [ ] **Step 4: Commit**

```bash
git add draft/thesis.md draft/thesis_numbers.md
git commit -m "thesis draft 2: scaffold continuous thesis + numbers sidecar"
```

---

## Task 4: Reference verification + early candidate list

**Files:**
- Modify: `references.md` (verification annotations only)
- Modify: `draft/references.md` (add verified entries + candidate block)

**Interfaces:**
- Produces: the citation universe for Tasks 5–11; the candidate list Sarah reads early.

- [ ] **Step 1: Verify the six flagged master-file references**

For each of: Dal Bó 2006; Culpepper 2011; Culpepper & Reinke 2014; Dür, Marshall & Bernhagen 2019; Culpepper & Thelen 2020; Lee & Liang 2025 — resolve the recorded DOI/URL via the Crossref REST API with a polite User-Agent (method of PROCESS_LOG entry 39), or fetch the recorded URL, and confirm the metadata (title, authors, venue) matches the entry. Record the outcome inline in `references.md` as `— verified 2026-07-08 (Crossref)` or, on mismatch, correct the identifier and note the correction (Cohn-style; entry 39 precedent).

- [ ] **Step 2: Verify-on-first-cite sweep for the works the thesis will actually cite**

The Draft-1 list (`draft/references.md`) is already verified. From the master file, the thesis will additionally cite some of: Galligan 1990, Hawkins 2002, Black 2001 (verified real in entry 56 — confirm a canonical link/ISBN for each), Lynskey 2014, Veale & Borgesius 2021, Bennett & Raab 2006, Wilson 1980, Croley 2008, Kwak 2014, Bamberger & Mulligan 2015, ICCL 2021/2023 reports, Cameron, Gelbach & Miller 2008, Cameron & Trivedi 2013, Hausman 1978. Verify DOI/ISBN/URL for each of these NOW (they are all plausible theory/methods citations) and copy the verified entries into `draft/references.md`.

- [ ] **Step 3: Candidate new references (few, load-bearing, verified)**

Evaluate — and only propose if the drafting genuinely needs them — candidates such as:
- **Santos Silva & Tenreyro (2006), "The Log of Gravity", *REStat* 88(4)** — the canonical PPML-under-zeros citation; the results/design sections currently lean on Cameron & Trivedi 2013 alone.
- **Kline & Santos (2012), "A Score Based Approach to Wild Bootstrap Inference", *Journal of Econometric Methods* 1(1)** — the pipeline's WCB is Kline–Santos score bootstrap; citing the method it actually implements is more honest than MacKinnon & Webb alone.
- At most 1–2 further candidates if a Task-5–10 drafter hits a claim with no citable anchor — routed back to this list, never cited directly.

For each candidate: verify the DOI/URL resolves to the claimed work, then append to `draft/references.md` under:

```markdown
## Candidates — pending Sarah's read (spec §8 protocol)

> Suggested 2026-07-08. Sarah reads each in full before it may be cited in
> draft/thesis.md. Each entry: verified link + one sentence on the exact
> claim it would anchor.
```

- [ ] **Step 4: Editorial check**

Run: `grep -c "verified 2026-07-08" references.md draft/references.md`
Expected: ≥ 6 in the master file; candidate block present in `draft/references.md` (or an explicit "no candidates needed" note).

- [ ] **Step 5: Commit + release to Sarah**

```bash
git add references.md draft/references.md
git commit -m "thesis draft 2: reference verification pass + candidate reading list for Sarah"
```

Report the candidate list to Sarah in the session immediately (reading time protection — spec §8).

---

## Task 5: Section 5 — Results (~2,200 words)

**Files:**
- Modify: `draft/thesis.md` (Section 5)
- Modify: `draft/thesis_numbers.md` (one row per number)

**Interfaces:**
- Consumes: voice reference (Task 1), scaffold (Task 3), verified references (Task 4).
- Produces: the findings narrative Tasks 6, 9, 10 (design, discussion, intro) read from.

**Sources (read in this order):** `outputs/ie/three_spec_primary.md`; `three_spec_power.md`; `three_spec_h2_companion.md`; `three_spec_change_log.md` (old→new record — the *current* values are authoritative); `three_spec_robustness.md`; `data/ie/dpc_decisions/dpc_decisions_census.csv` + README; PROCESS_LOG entries 50–56.

- [ ] **Step 1: Write the descriptive opening (~450 words)**

Content checklist (every number verified against the census/panel artifacts at write time, then logged in the sidecar):
- The enforcement landscape as observed: 27 concluded DPC decisions against sample firms 2018–2025; how they distribute across the 8 firms that appear as controllers; the zero-inflation headline (~88.5% of Big Tech firm-year cells have zero concluded decisions — verify exact share from current descriptives).
- Fine-value concentration (Meta-dominance in €) and the count/value distinction.
- The structural contrast group (4 non-IE-LSA firms) shows the LSA partition in raw data, not model output.
- One table maximum (per-firm counts/fines by LSA flag) — the prose must still read without it.

- [ ] **Step 2: Write the H1 confirmatory result (~550 words)**

Content checklist:
- The pre-registered confirmatory cell (dv1 × iv2, pooled Spec A): coefficient ≈ 0 (verify exact coef and Webb p from `three_spec_primary.md`; entry-56-era values were coef 0.0063, p ≈ 0.51 — re-read, don't trust this plan).
- The power discipline (feedback pt 5 / Ch A §7): per-SD rate-ratio CI vs the pre-registered [0.80, 1.25] equivalence region (verify CI from `three_spec_power.md`; ~0.88–3.23) → the rule-certified verdict is **underpowered null**: no evidence of suppression in either direction, and the data cannot rule suppression out. Write both halves in plain sentences.
- The three-spec convergence picture on DV1 (pooled / FE / RE), incl. that no divergent cells remain after the review-fixes batch (former divergent cells resolved to uninformative / CI-not-invertible — verify against `three_spec_change_log.md`).
- FE retention (5 firms on DV1) stated plainly: within-firm evidence comes from the ever-enforced few.

- [ ] **Step 3: Write the H2 capacity result (~500 words)**

Content checklist:
- The conditional-null joint signature restated in one sentence (footprint ≈ 0 given capacity ∧ capacity > 0).
- Capacity coefficients: all estimable ctl2 coefficients positive (verify count, min, Webb p range from `three_spec_h2_companion.md`); the year-level-series caveat (8 distinct values; Webb p 0.12–0.29; GEE analytic p far smaller — the honest-inference contrast).
- The trend falsification (R11–R12): rule NOT triggered — ctl2 retains content beyond a year trend (verify loglik gap figures vs the 1% bar from the robustness output).
- Verdict language: signature points the right way with honest uncertainty; capacity half reported as supported-with-caveats, not "significant".

- [ ] **Step 4: Write lobbying + placebo + robustness ladder (~700 words)**

Content checklist:
- Lobbying (IV4/IV5): consistently positive signs, pooled cells that crossed .05 flagged as exploratory in a 60-model family (no multiplicity correction), firm-FE collapse (p ≈ 0.84 — verify); the scrutiny/response reading with the lag/lead rungs (R16–R17) reported.
- R18 home-LSA placebo: IE footprint "predicts" other regulators' fines (p_webb ≈ 0.059 — verify) ⇒ common-size-confound discipline applied to every pooled footprint/lobbying reading. This is the falsification test that *could* fail — and what its result means.
- DV2 (fine value): the former "divergent" cell's fate (CI-not-invertible → uninformative); Meta load-bearing (exclude-Meta dv2-FE not estimable — verify R20/LOFO).
- Ladder summary in ≤ 2 paragraphs: what R1–R22 covers, which classes of rungs move nothing, pointer to Appendix D. Name the three retired/moot original items in one sentence (entry 55).
- Close the section with 2–3 sentences of plain summary the Discussion will pick up.

- [ ] **Step 5: Verify, count, commit, release**

Every number in the section has a sidecar row with artifact + locator. Run: `python scripts/thesis_wordcount.py draft/thesis.md` → Section 5 within 1,980–2,420. Set `<!-- status: drafted -->`.

```bash
git add draft/thesis.md draft/thesis_numbers.md
git commit -m "thesis draft 2: Section 5 Results drafted (pending voice-pass)"
```

Tell Sarah Section 5 is ready for voice-pass.

---

## Task 6: Section 4 — Research design and data (~2,300 words)

**Files:**
- Modify: `draft/thesis.md` (Section 4)
- Modify: `draft/thesis_numbers.md`

**Interfaces:**
- Consumes: Results section (Task 5) — design prose must set up exactly what Results reports.
- Produces: the design description Tasks 7 and 10 reference.

**Sources:** `draft/01_research_design.md` §2–§5, §7; `draft/02_data_and_protocol.md` §1–§5; the spec's compression rider (Ch A §7 limitations block + peer-review cited-numbers table as mining checklists); PROCESS_LOG entries 40 (FOI), 54–56.

- [ ] **Step 1: Write design core (~800 words)**

Content checklist:
- Unit (firm × year; firm = aggregate of IE-domiciled entities under one ultimate parent), sample (13 EU-designated firms: 7 DMA gatekeepers + 6 DSA-only VLOPs; 9 IE-LSA / 4 structural contrast), window (2018–2025, 104 firm-years), comparison cohort (4 firms, descriptive role — selected on the DV, hence outside headline inference; one labelled sensitivity).
- Three specifications side-by-side as *interpretive alternatives* (pooled = cross-firm; firm-FE = within-firm; RE), Hausman reported not gating — in plain language, one paragraph each on what question each answers.
- PPML as primary estimator and why (zero-heavy outcome); OLS log(1+y) and negative binomial as robustness; wild-cluster bootstrap inference and why N = 13 forces it.

- [ ] **Step 2: Write variables + measurement (~700 words + 1 table)**

Content checklist:
- One table: DV1/DV2/DV3 (+DV4 descriptive, DV2_draft descriptive), IV1–IV6, Ctl1–Ctl6 — name, one-line definition, source.
- Prose carries only what needs argument: DV1 unit (concluded DPC decision, census-reconciled, dual `dv1_all` encoding); IV2's dual denominator (GNI* primary vs GDP robustness — the leprechaun-economics circularity point in 3–4 sentences); lobbying IVs as the time-variable footprint component; Apple consolidated-scope caveat; capacity (Ctl2) as mediator → Spec A (total effect, H1) vs Spec B (direct effect, H2), A−B gap as coefficient-stability diagnostic only.
- FOI refusal in one paragraph: what was asked, the statutory ground, what died (DV4 inferential), what was rebuilt from public sources — pointer to Appendix C and the Discussion.

- [ ] **Step 3: Write identification threats in prose (~600 words; feedback pt 5 verbatim target)**

Content checklist — each threat gets: the threat in plain language → what the design does about it → what remains:
- Complaint composition (the supervisor's frivolous-complaints example, near-verbatim as motivation): why it cannot be closed empirically (no per-controller disposition data; FOI refused), why it bears least on count/€ DVs, where it survives (discussion).
- Time-varying firm unobservables: firm-FE absorb levels, not trajectories; contrast group isolates DPC-channel from any-DPA-channel threats.
- Reverse causality (lobbying ← enforcement heat): mechanical bounds + R16–R17 lag/lead rungs.
- Common-size confound: named here because R18 exists to test it (sets up Results).
- Pre-registration discipline: the decisions fixed before estimates were seen (cohort role, divergence rule, confirmatory cell, equivalence region) + the three documented deviations recorded in the ladder reconciliation (entry 55–56) — one honest paragraph.

- [ ] **Step 4: Verify, count, commit, release**

Numbers → sidecar rows. Run wordcount → Section 4 within 2,070–2,530. Status `drafted`; commit `thesis draft 2: Section 4 Research design and data drafted (pending voice-pass)`; release to Sarah.

---

## Task 7: Section 2 — Theory and hypotheses (~1,700 words)

**Files:**
- Modify: `draft/thesis.md` (Section 2)

**Interfaces:**
- Consumes: verified references (Task 4) — cite ONLY verified entries; candidates only if Sarah has confirmed reading them.
- Produces: the theoretical contest Section 6 interprets against; H1/H2 statements Sections 4–5 use.

**Sources:** master `references.md` (regulatory capture, discretion, privacy-enforcement clusters); `draft/01_research_design.md` §2; proposal "Literature" section; outline §2.

- [ ] **Step 1: Write the capture-vs-capacity contest (~700 words)**

Content checklist:
- Regulatory capture from Stigler through Carpenter & Moss; cultural capture (Kwak) as the mechanism most plausible for a small agency embedded with large regulatees; counter-capture (Croley) as the live alternative.
- Capacity-binding as the rival explanation: under-resourcing produces under-enforcement without any capture mechanism; the two theories' *observationally different* signatures motivate the design (this is the paragraph that makes H2 parseable later).
- Business power / lobbying literature (the verified subset of Culpepper, Dal Bó, Dür et al.) on when economic weight translates into regulatory forbearance.
- GDPR enforcement scholarship (Lynskey; Veale & Borgesius; ICCL empirics; Schrems litigation record) to place the DPC case.

- [ ] **Step 2: Write the discretion construct (~400 words)**

Content checklist:
- Three-form construct — procedural / substantive / strategic — presented as this dissertation's own synthesis drawing on Galligan 1990, Hawkins 2002, Black 2001 (NOT attributed to Mantelero — entry 56). Procedural as the operative primary (with the supervisor-input flag now resolved into a stated choice + one-sentence justification).
- Map each discretion form to an observable in this design (procedural → DV3 durations; substantive → DV2 sizing; strategic → DV1 selection).

- [ ] **Step 3: Write the hypotheses, plainly (~600 words; feedback pt 5)**

Content checklist — each hypothesis gets: one italicised formal statement + a plain-English paragraph + what evidence would count against it:
- **H1 (suppression):** *Greater Irish economic footprint predicts lower DPC enforcement intensity (β_footprint < 0, total effect, Spec A).* Plain gloss; the capture reading.
- **H2 (capacity-binding conditional null):** *Conditional on DPC capacity, footprint has no effect (β_footprint ≈ 0) AND capacity positively predicts enforcement (β_capacity > 0), jointly (Spec B).* Plain gloss: if the DPC is constrained rather than captured, money-for-the-regulator should matter and firm-weight should not; both halves are required; a bare footprint null alone is *not* support (low power, mismeasurement).
- H3's descoping to the EU-27 backdrop in two sentences (entry 54) so no reader looks for a third firm-level test.
- What the design cannot adjudicate (capture-vs-capacity structural decomposition) stated once, honestly — sets up the Discussion.

- [ ] **Step 4: Count, commit, release**

Run wordcount → Section 2 within 1,530–1,870. Status `drafted`; commit `thesis draft 2: Section 2 Theory and hypotheses drafted (pending voice-pass)`; release to Sarah.

---

## Task 8: Section 3 — Institutional background (~600 words)

**Files:**
- Modify: `draft/thesis.md` (Section 3)
- Modify: `draft/thesis_numbers.md`

**Interfaces:**
- Consumes: Theory section (Task 7) hands off to it; Results/Design sections already reference the LSA partition it explains.
- Produces: the EU-27 stylised facts the Introduction reuses in compressed form.

**Sources:** `outputs/preliminary_ols.md`; EU-27 notebook outputs; `draft/01_research_design.md` §1; outline §3.

- [ ] **Step 1: Write the OSS architecture paragraph (~250 words)**

Content checklist: Article 56 one-stop-shop routing (main establishment → LSA); Article 60 cooperation + Article 65 EDPB override in one breath each (they matter later for DV2_draft and Ctl6); why this makes Ireland the enforcement chokepoint for US platforms.

- [ ] **Step 2: Write the EU-27 stylised facts + pivot (~350 words)**

Content checklist (numbers verified against `outputs/preliminary_ols.md` / EU EDA outputs, logged in sidecar):
- IE ≈ 68% of EU-27 GDPR fine value (€4.04B of €5.93B), FR ≈ 14%; ES leads by count (~36%) at ~2.3% of value — country-of-most-cases ≠ country-of-most-value.
- The country-level test of suppression (prior design) returned no support; the cross-national unit averages away the phenomenon → the firm-level Irish design, stated as motivation, not autobiography (one sentence on the pivot, no process narrative).
- H3 (concentrated scrutiny) is the backdrop's own finding — one sentence, verdict from the EU-27 work.

- [ ] **Step 3: Count, commit, release**

Run wordcount → Section 3 within 540–660. Status `drafted`; commit `thesis draft 2: Section 3 Institutional background drafted (pending voice-pass)`; release to Sarah.

---

## Task 9: Section 6 — Discussion (~1,600 words)

**Files:**
- Modify: `draft/thesis.md` (Section 6)
- Modify: `draft/thesis_numbers.md`

**Interfaces:**
- Consumes: Results (Task 5) verbatim findings; Theory (Task 7) contest framing; Ch A §7 limitations block.
- Produces: the interpretation the Introduction (Task 10) and Conclusion (Task 11) compress.

**Sources:** `draft/01_research_design.md` §7 (13-item limitations block); `outputs/ie/three_spec_change_log.md`; `data/ie/dpc_decisions/CENSUS_README.md` item 5 (Article 66); outline §7 (discussion content flags incl. the FOI-as-finding block + Centric case anchor); PROCESS_LOG entry 40.

- [ ] **Step 1: Write the verdict interpretation (~600 words)**

Content checklist:
- What the underpowered null on H1 does and does not license, against the capture-vs-capacity contest: no evidence of suppression in either direction; the design cannot rule capture out; what *would* have shown capture and didn't.
- H2 read: capacity signature present with honest uncertainty; the co-trending caveat (budget ≈ time trend) stated as the reason the capacity half is supported-not-proven.
- The positive lobbying signs read as scrutiny/response, disciplined by the R18 placebo (a "result" that survives a placebo it shouldn't beat is a confound, not a finding).
- Meta-dominance: within-firm evidence is mostly Meta's history; one paragraph on what that concentration means for external validity of the within-firm reading.

- [ ] **Step 2: Write the FOI-refusal-as-finding + case texture (~450 words)**

Content checklist:
- The DPC's statutory exclusion from the FOI Act 2014 (Schedule 1, Part 1(f); OIC precedent) as primary-source evidence on OSS accountability architecture — the regulator acting as LSA for most of the world's largest controllers is outside the State's transparency statute for exactly the records an auditor would need. Connect to noyb/ICCL critique + 2024 Commission GDPR report reform debate. (This is the outline §7 block, compressed.)
- The Article 66 explanation (flagged rider): why the well-known November 2023 Meta enforcement notice is *not* in DV1 (enforces the already-counted December 2022 decisions; counting it would double-count) — one footnote-register paragraph so its absence is explained on the page.
- One case anchor (choose the strongest for the argument): LinkedIn's ~6.2-year inquiry or the Centric ~37-month complaint→decision overlay — durations as the procedural-discretion texture.

- [ ] **Step 3: Write the limitations passage (~550 words)**

Content checklist — distil the Ch A §7 13-item block to the items a journal reviewer would demand (grouped, prose, not a list): cluster smallness + WCB as remedy-not-transcendence; underpowered-null equivalence framing; Meta-load-bearing FE identification; year-level capacity inference; Apple measurement; slow-moving CRO IVs; selection-on-DV cohort (descriptive role); multiple testing across the ladder (exploratory labelling); generalisability (IE-LSA specificity, window, Big-Tech selection). Each stated with its consequence for interpretation, not as a disclaimer.

- [ ] **Step 4: Count, commit, release**

Numbers → sidecar. Run wordcount → Section 6 within 1,440–1,760. Status `drafted`; commit `thesis draft 2: Section 6 Discussion drafted (pending voice-pass)`; release to Sarah.

---

## Task 10: Section 1 — Introduction (~1,200 words)

**Files:**
- Modify: `draft/thesis.md` (Section 1)
- Modify: `draft/thesis_numbers.md`

**Interfaces:**
- Consumes: ALL drafted sections (5, 4, 2, 3, 6) — the introduction motivates the story they actually tell.
- Produces: the frame the Abstract (Task 11) compresses.

**Sources:** the drafted sections themselves; supervisor feedback pt 4 (the checklist); outline §1.

- [ ] **Step 1: Write the stakes-first opening (~500 words; feedback pt 4 is the acceptance test)**

Content checklist — in order:
- Open with what is at stake and for whom, before any dataset: the GDPR is the world's most ambitious privacy regime; its enforcement against the largest platforms runs through a single national regulator; whether that regulator's discretion is bent by the economic weight of the firms it hosts is a question about regulatory legitimacy for ~450m EU citizens — and the answer shapes the live one-stop-shop reform debate.
- Then the puzzle made concrete: Ireland holds ~68% of EU GDPR fine value; the same state hosts the European headquarters of the firms it polices; Big Tech receipts rival a meaningful share of Ireland's modified national income (verify share from panel descriptives). Capture reading vs capacity reading — both fit the same surface facts; which is it?
- RQ in one plain sentence.

- [ ] **Step 2: Write approach + contribution + roadmap (~700 words)**

Content checklist:
- Approach in one paragraph: firm × year panel, footprint vs enforcement, three specifications, pre-registered decision rules, small-sample-honest inference.
- Findings preview in one paragraph, honestly framed (underpowered null on suppression; capacity signature with caveats; placebo discipline) — the introduction promises what the thesis delivers, no more.
- Contribution against the examiners' criteria: empirical (first firm-level footprint×enforcement panel inside the OSS chokepoint), methodological (pre-registered verdict rules + equivalence framing for a null at N=13), institutional (the FOI-refusal transparency finding).
- Roadmap: one short paragraph, sections named in order.

- [ ] **Step 3: Count, commit, release**

Run wordcount → Section 1 within 1,080–1,320. Status `drafted`; commit `thesis draft 2: Section 1 Introduction drafted (pending voice-pass)`; release to Sarah.

---

## Task 11: Section 7 — Conclusion (~400 words) + Abstract (200–300)

**Files:**
- Modify: `draft/thesis.md` (Section 7 + Abstract)

**Interfaces:**
- Consumes: Introduction (Task 10) and Discussion (Task 9) — mirrors, never contradicts.

- [ ] **Step 1: Write the conclusion (~400 words)**

Content checklist: RQ recap in one sentence → the empirical answer in two (underpowered null + capacity signature, stated with their discipline) → contribution recap → implications (capture theory at firm-LSA level; DPC capacity debate; Article 65 as discretion constraint; OSS transparency reform). No new material, no new numbers.

- [ ] **Step 2: Write the abstract (200–300 words)**

One paragraph: question, setting, design (panel, PPML, WCB, pre-registration), findings (both hypotheses' verdicts in honest language), contribution. Verify the abstract's numbers match the sidecar entries.

- [ ] **Step 3: Full-document transition pass (feedback pt 3)**

Read `draft/thesis.md` §1→§7 start to finish. At every section seam and any paragraph that opens without connecting, add the connective sentence. This is a single editing pass, not a redraft; log nothing, just fix.

- [ ] **Step 4: Count, commit, release**

Run wordcount → BODY TOTAL ≤ 10,000 with every section in its ±10% band; abstract 200–300. Status `drafted` on §7 + Abstract; commit `thesis draft 2: Conclusion + Abstract drafted; transition pass (pending voice-pass)`; release to Sarah.

---

## Task 12: Appendices + supersession headers + references compile

**Files:**
- Modify: `draft/thesis.md` (Appendices A–E, References section)
- Modify: `draft/01_research_design.md`, `draft/02_data_and_protocol.md`, `draft/outline.md`, `outline with standards.md` (header notes only)
- Modify: `draft/references.md` (final state check)

**Interfaces:**
- Consumes: all body sections drafted; the cuts Tasks 5–10 pushed "to appendix".

- [ ] **Step 1: Fill Appendix A — Variables and measurement**

Mine Ch B §1 + §3: full variable table (all DVs/IVs/Ctls with definitions, sources, units, provenance flags); per-firm IV1/IV3 aggregation rules; dual-denominator rationale in full; currency-basis rules. Prose already verified in Draft 1 may be reused here *with numbers re-verified*.

- [ ] **Step 2: Fill Appendix B — Data collection and verification**

Mine Ch B §2–§4: source-by-source collection notes (census method; lobbying.ie pull + pagination-bug fix + fail-loud guard; CRO gap-fills incl. LinkedIn 477441; cohort verification; Orbis 46-entity census) — compressed to ~1 page with pointers to `REPRODUCE.md` stages for the full protocol.

- [ ] **Step 3: Fill Appendix C — FOI request and refusal**

One-paragraph preface + the as-sent letter reference (`data/ie/dpc_foi/foi_request_letter_2026-05-04.md`, sent 2026-05-18) + refusal summary (FOI-2026-28, 2026-06-16, Schedule 1 Part 1(f) ground, OIC precedent) + pointer to the PDFs in `data/ie/dpc_foi/`.

- [ ] **Step 4: Fill Appendix D — Robustness ladder**

R1–R22 table: rung id, what it varies, headline outcome (from `three_spec_robustness.md` + change log), one line each; the three retired/moot original items with their entry-55 dispositions; the three documented deviations. Point to `outputs/ie/` for full coefficient tables rather than duplicating 60-model grids.

- [ ] **Step 5: Fill Appendix E — Decision-log excerpt**

Table of load-bearing decisions: pivot (entry 27), cohort lock (30), capacity-as-mediator (29), FOI pivot (40), DV1 unit (53/56), pre-registered analysis decisions (50), verdict taxonomy v2 (54–56) — entry number, date, one-line decision, one-line consequence.

- [ ] **Step 6: Compile the References section**

Copy verified entries actually cited in the body from `draft/references.md` into `## References` (alphabetical, consistent format). Assert: every `(Author Year)` in the body has an entry; every entry is cited; zero candidates-pending-read present.

- [ ] **Step 7: Supersession headers**

Add at the top of `draft/01_research_design.md` and `draft/02_data_and_protocol.md`:

```markdown
> **Draft 1 — superseded as thesis text by `draft/thesis.md` (2026-07-XX,
> fill landing date).** Retained as protocol documentation and appendix
> source. Numbers here may be stale; the thesis and its
> `draft/thesis_numbers.md` sidecar are authoritative.
```

Add at the top of `draft/outline.md` and `outline with standards.md`: a two-line note that the continuous structure of `draft/thesis.md` (per the 2026-07-08 spec) supersedes the chaptered plan below, which is retained as history.

- [ ] **Step 8: Count, commit**

Run wordcount (appendices must not change BODY TOTAL). Run full pytest (398 passing).

```bash
git add draft/thesis.md draft/references.md draft/01_research_design.md draft/02_data_and_protocol.md draft/outline.md "outline with standards.md"
git commit -m "thesis draft 2: appendices A-E, references compile, Draft-1 supersession headers"
```

---

## Task 13: Close-out — verification, staleness, decision log, adversarial review

**Files:**
- Modify: `PROCESS_LOG.md` (new entry), `HANDOFF.md`, `CLAUDE.md` (session history), `draft/thesis_numbers.md` (final check column)

- [ ] **Step 1: Numbers-map completeness check**

Walk `draft/thesis.md` body + abstract; confirm every numeric claim has a sidecar row whose artifact/locator still yields that value. Fix or flag any miss.

- [ ] **Step 2: Word-count verification**

Run: `python scripts/thesis_wordcount.py draft/thesis.md`
Expected: BODY TOTAL ≤ 10,000; every section within ±10%; exit 0. Record the per-section table in the PROCESS_LOG entry.

- [ ] **Step 3: Staleness sweep**

Invoke `research-check-staleness` scoped to the restructure: CLAUDE.md (session history + critical path), HANDOFF.md (results-chapter gate → drafted state; riders absorbed), README.md if it names draft files, any doc pointing at "results chapter" as pending.

- [ ] **Step 4: PROCESS_LOG entry**

New entry (research-decision-log form): the continuous-restructure decision (supervisor feedback 2026-05-25 + module requirements as drivers), the four pre-registered design decisions, the voice-protocol, riders absorbed (Mod 26 via re-verification, Ch A §7 → §6, Art-66 note, family-size phrasing where encountered), sections' voice-pass status at session close, SUPERSEDES line for the outline's chaptered plan.

- [ ] **Step 5: Adversarial review**

Invoke `research-peer-review` on `draft/thesis.md` against: the four examiner criteria (RQ importance/formulation; evidence + tools; interpretation justified by results; contribution), the five feedback points (esp. pt 3 connective prose, pt 5 hypothesis parseability), and the cited-numbers-vs-pipeline dimension (sidecar as worklist). Triage findings; fix Critical/Major inline; file the review to `private_notes/`.

- [ ] **Step 6: Final commit + merge + push**

```bash
git add PROCESS_LOG.md HANDOFF.md CLAUDE.md draft/thesis_numbers.md
git commit -m "thesis draft 2: close-out — staleness sweep, PROCESS_LOG entry, adversarial review fixes"
git checkout main && git merge --no-ff thesis/full-draft
git log --stat -1   # controller verifies no foreign paths (auto-memory rule)
git push origin main
```

(The push also delivers the pending entries 54–56 merge — HANDOFF Day-1 item 1.)

- [ ] **Step 7: Report voice-pass ledger to Sarah**

List every section's status (`drafted` vs `voice-passed`). The thesis is submission-ready only when all are `voice-passed` — remaining passes are Sarah's queue, tracked in HANDOFF.

---

## Execution notes

- **Voice-pass gating is asynchronous:** drafting proceeds to the next task while Sarah's voice-pass on released sections happens in parallel. Her edits to `draft/thesis.md` are merged before any task that touches the same section text (only Task 11's transition pass and Task 13's checks do); if a section changes under a later task, re-verify only the seams.
- **Subagent drafters** get: the spec §4/§6/§8 constraints, the voice reference verbatim, their task's content checklist, and explicit git paths to stage. They must NOT read other sections' prompts — cross-section flow is Task 11's job.
- **If a number in an artifact contradicts this plan's parenthetical values**, the artifact wins; the parentheticals are orientation, dated 2026-07-08.
