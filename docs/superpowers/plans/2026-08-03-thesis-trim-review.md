# Thesis Trim and Review Pass — Implementation Plan

> **For agentic workers:** this plan is executed **inline** with the author at every review gate (`superpowers:executing-plans`), not by subagents. Sarah reviews each section's diff before it is committed. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Bring `draft/thesis.md`'s body from 11,114 words to ≤9,960 and the abstract from 310 to ≤250, without deleting any disclosure, caveat, pinned number, citation or headline finding.

**Architecture:** Three passes. Pass 1 collapses four cross-cutting redundancy classes, which is where the cheap words are. Pass 2 compresses what remains, section by section, and is deliberately last so its true size is known before any of it is spent. Pass 3 handles the abstract, after upstream wording has settled. Ride-along checklist items are folded into the section where each one lives rather than batched.

**Tech Stack:** Markdown prose. `scripts/thesis_wordcount.py` (fence-aware section counter, exits 1 over 10,000), the scratchpad fragment checker, `pytest` (451 baseline), `git`.

**Spec:** `docs/superpowers/specs/2026-08-03-thesis-trim-review-design.md`

## Global Constraints

Every task's requirements implicitly include this section. Values are copied verbatim from the spec.

**Prose rules (spec §2a).** Simple sentences, the governing rule. No em dashes in body prose. No colon or semicolon concatenation, one idea per sentence, a single reveal colon permitted. No comma concatenation, a comma joins a genuine list and not two clauses. Limit "X, not Y" antithesis, the density must fall and may not hold. *A compressed sentence that breaks any of these is not a saving. It is a defect that happens to be shorter.*

**Never deleted, only relocated or compressed (spec §2).** Any disclosure, caveat or limitation. Any pinned number or citation. Any hedge that qualifies a claim.

**Headline restatement is protected (spec §2).** The abstract, §1 and §7 carry findings in light-touch headline form while §4, §5 and §6 carry the full form. A recurrence is a trim candidate only when both statements sit at the **same level of detail**. Test: if removing the earlier mention would force a reader to reach §5 before knowing what the study found, it is a headline and it stays.

**Registry as duplication map (spec §3, class 4a).** Where an edit touches a claim `draft/thesis_numbers.md` pins and would reduce duplication, surface it as an **explicit option** to Sarah rather than take it or skip it silently.

**Collapse form.** Demotion, never deletion. The fullest statement stays where it reads best; other occurrences become **a gloss plus a pointer**, never a bare cross-reference. Body-to-appendix moves keep the sentence stating the *result* in the body and move only the *mechanics*.

**Numbers are immutable.** Compression may move a number's sentence, never its value.

**Baselines measured on this branch, 2026-08-03** (not inherited from the log):

| Gate | Baseline |
|---|---|
| Body / abstract | 11,114 / 310 |
| pytest | 451 passed, exit 0 |
| Fragment checker | 161 rows, 175 fragments, 0 hard mismatches, 4 soft drift (rows 29, 68, 82, 89) |
| Prose-only em dashes | 0 (must stay 0) |
| Prose-only semicolons | 17 (must not rise) |
| Prose-only mid-sentence colons | 29 (must not rise) |
| Prose-only "X, not Y" | 35 (must fall) |

**Session setup.** The fragment checker lives in this session's scratchpad, so define it once before Task 1 and reuse the variable in every task:

```bash
export FRAGCHECK="/private/tmp/claude-501/-Users-sarahnovotny-Github-research-ASDS-thesis/21a8434d-83d2-45c7-8bb8-0be072d8fb44/scratchpad/check_fragments.py"
```

If a later session resumes this plan, the scratchpad path differs. The checker is ~110 lines and is reproducible from spec §6 gate 1; re-baseline it against `bd24a66` before trusting it.

**Per-task cycle.** Every task follows the same five steps: measure, edit, show Sarah the diff plus word delta, run the fragment checker, commit on her approval. No task commits without her explicit accept.

**Commit discipline.** Stage explicit paths only. Never `git add -A` — the parent repo carries unrelated untracked projects (`../ACM/`, `../technical_sovereignty_index/`).

---

## File Structure

| File | Responsibility | Touched by |
|---|---|---|
| `draft/thesis.md` | The document. Body §1–§7, abstract, appendices A–E | Tasks 1–10 |
| `draft/thesis_numbers.md` | 162-row claim→artifact registry. Re-synced whenever a quoted fragment is reworded | Tasks 1–9, verified in 11 |
| `$FRAGCHECK` (scratchpad) | Registry gate. Already written and baselined | Every task |
| `PROCESS_LOG.md` | Entry 65, the decision record for this pass | Task 11 |
| `HANDOFF.md` | Next-session state, checklist A1 closure | Task 11 |
| `docs/superpowers/specs/2026-08-03-...-design.md` | Spec. Amended only if a decision changes | As needed |

No script or test file changes are planned. If `scripts/thesis_wordcount.py` needs a change, that is a spec deviation and goes to Sarah first.

---

### Task 1: Class 2 — body passages duplicating their own appendix (−330)

**Files:**
- Modify: `draft/thesis.md` (§4.2, §4.3, §5.2, §5.4)
- Modify: `draft/thesis_numbers.md` (rows quoting the reworded passages)

**Interfaces:**
- Consumes: nothing. First task.
- Produces: a body whose §4/§5 no longer restate Appendices A, C and D. Later tasks compress what remains and must not re-import the moved mechanics.

Five passages, each anchored by its opening phrase because line numbers shift as edits land.

| Anchor | Now | Target | Appendix already carrying it | Must survive in body |
|---|---|---|---|---|
| "The variables the design wanted most are not public." (§4.2) | 194 | ~90 | Appendix C, in full | The refusal, its jurisdictional ground, and the three consequences (DV4 descriptive, DV3 redefined, DV2_draft bounded). §6.2 builds a headline claim on these |
| "The footprint ratio needs a denominator" (§4.2) | 152 | ~65 | Appendix A "Dual denominator for IV2", near-verbatim | That GNI\* strips out these firms' own activity, and that IV2 runs both denominators |
| "Three deviations between the written protocol" (§4.3) | 115 | ~60 | Appendix D "Three documented deviations" | The Romano–Wolf result. Nothing survives, 0.036 → 0.82, confirmatory → 0.9992. R23/R24 added late with results known |
| "The rest of the ladder moves nothing." (§5.4) | 187 | ~95 | Table D.1, rung by rung | The confirmatory null never budges, the ±0.04 bound scoped to the dv1 × footprint pooled rungs, three not-estimable cells, three rungs retired |
| "One objection has an arithmetic answer." (§5.2) | 80 | ~45 | Table D.1 R23 row | That restricting to the DPC-supervised nine reproduces the coefficient, and why (ctl5 already absorbed the four zeros) |

- [ ] **Step 1: Measure**

```bash
source ~/Github/python3.12-venv/bin/activate && python scripts/thesis_wordcount.py
```
Expected: `BODY TOTAL: 11114`. Record §4 (2,672) and §5 (2,644).

- [ ] **Step 2: Rewrite the five passages**

Each becomes a gloss plus a pointer. The pointer names the appendix. The gloss states the result so a reader who never opens the appendix still has the finding. Apply the prose rules in Global Constraints to every replacement sentence.

**Surface as an option to Sarah before editing:** the §4.3 deviations passage quotes the three Romano–Wolf p-values that `tests/test_ie_rw_multiplicity.py` pins as literals (0.5653 / 0.8164 / 0.9992). They may be reworded but must survive somewhere in the body. Confirm which of the three she wants kept in §4.3 versus carried only in Appendix D.

- [ ] **Step 3: Re-measure and show Sarah**

```bash
source ~/Github/python3.12-venv/bin/activate && python scripts/thesis_wordcount.py
git diff draft/thesis.md
```
Expected: body ≈ 10,784, a delta of about −330. Present the diff, the delta, and the running total against 9,960. **Gate: Sarah accepts, revises or rejects each of the five.**

- [ ] **Step 4: Fragment checker**

```bash
source ~/Github/python3.12-venv/bin/activate && python "$FRAGCHECK"
```
Expected: 0 hard mismatches, soft drift still 4. Any new mismatch means a registry row quoted a sentence this task reworded. Re-sync that row's "Claim (as written)" to the new wording in the same commit, leaving its Value, Source artifact and Verified date untouched.

- [ ] **Step 5: Commit**

```bash
git add draft/thesis.md draft/thesis_numbers.md
git commit -m "thesis: trim class 2 — five body passages demoted to gloss + appendix pointer"
```

---

### Task 2: Class 3 — "capacity is not an innocent control", stated four times (−150)

**Files:**
- Modify: `draft/thesis.md` (§2.1, §2.3, §4.2)
- Modify: `draft/thesis_numbers.md` (if a quoted fragment moves)

**Interfaces:**
- Consumes: Task 1's body. §4.2 has already shortened, so measure before assuming its size.
- Produces: one full statement of the mediator argument at §4.2. Tasks 5 and 7 must not re-expand it.

Occurrences and their disposition:

| Anchor | Now | Disposition |
|---|---|---|
| "The separation is imperfect." (§2.1 tail) | 200 (whole para) | Keep one gloss. The theory section needs the reader to know the problem exists |
| "A total effect counts every channel at once" (§2.3, H1 gloss) | short | Keep. It licenses H1's no-controls design and is load-bearing |
| "Again, because influence can work by keeping the regulator poor" (§2.3 close) | 109 | Strongest candidate. It re-derives what §2.1 and §4.2 both state |
| "The capacity control does the heaviest theoretical lifting." (§4.2) | 191 | **Keep in full.** The Spec A / Spec B split depends on it |

- [ ] **Step 1: Measure** — `python scripts/thesis_wordcount.py`, record §2 and §4.

- [ ] **Step 2: Collapse §2.1's tail and §2.3's closing paragraph**

§2.3's closing paragraph carries one thing §2.1 and §4.2 do not: the sentence beginning "The tests can establish which signatures the enforcement record carries and which it lacks", which sets up the Discussion's judgement call. That survives. The re-derivation of the mediator problem ahead of it goes, replaced by a gloss pointing to §4.

- [ ] **Step 3: Re-measure and show Sarah** — expected body ≈ 10,634, delta ≈ −150. **Gate: Sarah accepts.**

- [ ] **Step 4: Fragment checker** — expected 0 hard, 4 soft.

- [ ] **Step 5: Commit**

```bash
git add draft/thesis.md draft/thesis_numbers.md
git commit -m "thesis: trim class 3 — mediator argument stated once in full at §4.2, glossed in §2"
```

---

### Task 3: Class 4 — EU-27 fine totals, stated three times (−60)

**Files:**
- Modify: `draft/thesis.md` (§1 ¶2)
- Modify: `draft/thesis_numbers.md` (rows quoting §1's figures)

**Interfaces:**
- Consumes: Task 2's body.
- Produces: §3 as the single full statement of the EU-27 record.

§3's paragraph beginning "Routing at this scale should mark the enforcement record" **keeps the full breakdown**: €5.93bn, €4.04bn, 68%, 36 actions, France at 14%, Spain at 1,043 actions and 36% of count against 2.3% of value, and the count-versus-value gap. That gap is what motivates the whole design.

§1's paragraph beginning "The distortion concern and the defence of the current system" keeps the **headline figure only** — the 68% and the €4.04bn — and drops the restated per-country detail. Under the headline rule this is a legitimate §1 use, so the claim stays and only its supporting detail goes.

- [ ] **Step 1: Measure** — record §1 (1,114) and §3 (639).

- [ ] **Step 2: Trim §1's restatement to headline form.**

- [ ] **Step 3: Re-measure and show Sarah** — expected body ≈ 10,574, delta ≈ −60. **Gate: Sarah accepts.**

- [ ] **Step 4: Fragment checker.**

- [ ] **Step 5: Commit**

```bash
git add draft/thesis.md draft/thesis_numbers.md
git commit -m "thesis: trim class 4 — §3 keeps the EU-27 breakdown, §1 keeps the headline"
```

---

### Task 4: Class 1 — findings restated at the same level of detail (−250 target, may underdeliver)

**Files:**
- Modify: `draft/thesis.md` (§1 bullets, §5.4 close, §6.1 opening)
- Modify: `draft/thesis_numbers.md`

**Interfaces:**
- Consumes: Task 3's body.
- Produces: §6.1 as the single place findings are scored against the contest. Task 7 compresses §6 further and must not undo this.

**This is the task the headline rule most constrains, so it is scoped narrowly.**

**4a. §5.4's close against §6.1's opening.** §5.4's "The section reduces to four facts" (95w) and §6.1's opening (383w) sit at the same level of detail and both restate the same four findings. §6.1 is where findings are *scored against the contest*, which is the job §5.4's close only previews. Collapse §5.4's close to a short forward pointer with a gloss. Expected ≈ −70.

**4b. §1 ↔ §6.1 on capacity and falsification.** Registry rows r136/r108 and r137/r109 carry the *same headline form* in both places, with the full statement in §5.3. This is the one registry-identified pair clearing the same-level test. **Surface as an option:** either §6.1 points back to §1's statement, or §1 keeps it and §6.1 compresses. Recommend the latter, since §6.1's job is scoring rather than announcing. Expected ≈ −40.

**4c. §1's bullets (192w), prose economy only.** Every claim stays. Only sentence economy changes. Expected ≈ −40.

**4d. Apple's 0.8535 in §1 and §4.2.** **Surface as an option, recommend keep both** — §1 uses it as motivation, §4.2 as a measurement caveat. Expected 0.

Realistic total ≈ −150, against a −250 target. **The spec says the shortfall moves to class 5 (Task 5–8), which is sized to absorb it.** Report the actual figure rather than forcing the target.

- [ ] **Step 1: Measure** — record §1, §5, §6.

- [ ] **Step 2: Put 4b and 4d to Sarah as options before editing.** Present each with its word cost and my recommendation.

- [ ] **Step 3: Apply 4a, 4c, and whichever of 4b/4d she chose.**

- [ ] **Step 4: Re-measure and show Sarah** — report the real delta and the revised class-5 requirement. **Gate: Sarah accepts.**

- [ ] **Step 5: Fragment checker.**

- [ ] **Step 6: Commit**

```bash
git add draft/thesis.md draft/thesis_numbers.md
git commit -m "thesis: trim class 1 — §6.1 scores the findings once; §5.4 points forward"
```

---

### Task 4b: The analysis pass — does this piece earn its place?

**Inserted 2026-08-03 after class 4, per spec §0.** Runs **before** Tasks 5–8, because compressing prose that may be deleted wholesale is wasted work. Five confirmed items, each its own review stop. Treatment throughout is demote-with-pointer, never silent deletion.

**Files:**
- Modify: `draft/thesis.md` (Table 4.1, §4.1, §4.2, §5.2, Appendices A and B)
- Modify: `draft/thesis_numbers.md`

**Interfaces:**
- Consumes: the body at 10,897 after Task 3.
- Produces: a body whose remaining prose is worth compressing. Tasks 5–8 then compress only what survives.

**4b.1 — IV6.** Remove the Table 4.1 row and the Appendix A row. Zero body words, so this is clarity rather than saving. Check first that no prose sentence references IV6; if one does, it goes too.

**4b.2 — §5.2 taxonomy archaeology.** Remove:

> Both, fine value on footprint and on lobbying reach, had scored divergent under the earlier grid. The invertibility guard dissolved both labels, the footprint pair's coefficient having also moved under the data corrections, and Appendix E records the mapping.

This describes a superseded version of the analysis to the reader. The standing style rule keeps internal project history out of reader-facing text, and the 2026-07-21 session already removed divergent-label history from §5 once. Appendix E keeps the full mapping. Replace with a pointer only if §5.2 still needs one after 4b.3.

**4b.3 — §5.2 taxonomy explanation.** Compress to: the two estimates, the taxonomy's score, the fact that no pair anywhere scores divergent, and that two pairs could not invert. Drop the re-explanation of what "uninformative" means, which §4.3 already establishes.

**4b.4 — Cohort selection rule.** Move the 4 May 2026 rule detail from §4.1 to Appendix B. §4.1 keeps that the cohort exists, its size, its role, and the selection caveat. Table 5.1 and its caption are untouched.

**4b.5 — DV2_draft variable framing.** Drop the variable framing from §4.2's prose. §3's Article 60/65 narrative stays whole, including the €1.2 billion Meta fine that began as a no-fine draft. The Table 4.1 row stays, since the panel carries the column.

- [ ] **Step 1: Measure.** Record body, §4, §5.
- [ ] **Step 2: Apply 4b.1 through 4b.5, one at a time.**
- [ ] **Step 3: Show Sarah each item's diff and delta. Gate: accepts each.**
- [ ] **Step 4: Fragment checker + style counts.**
- [ ] **Step 5: Commit**

```bash
git add draft/thesis.md draft/thesis_numbers.md
git commit -m "thesis: analysis pass — five pieces demoted or removed"
```

---

### Task 5: Pass 2 — §4 residual compression

**Files:**
- Modify: `draft/thesis.md` (§4.1, §4.2, §4.3)
- Modify: `draft/thesis_numbers.md`

**Interfaces:**
- Consumes: the body after pass 1, with §4 already reduced by Tasks 1 and 2.
- Produces: §4 at or near its 2,300 budget.

**Ride-along A4** lands here: §4.3's closing "With the machinery and its rules on the table, Section 5 reports what came out" is Elicit's don't-announce-sections point. Cutting it saves ~8 words. Show Sarah in place.

Compression targets, in descending confidence: §4.1's estimation paragraph and §4.2's DV1-unit paragraph (192w) both carry sentences whose content is in Appendix A or B. §4.3's four timing rules (253w) can lose connective tissue without losing a rule. Every one of the four rules must survive, and so must the confirmatory-cell provenance disclosure and the "80% level is a committed convention" sentence.

- [ ] **Step 1: Measure §4.**
- [ ] **Step 2: Compress, applying the prose rules to every rewritten sentence.**
- [ ] **Step 3: Show Sarah the diff and delta. Gate: accepts.**
- [ ] **Step 4: Fragment checker.**
- [ ] **Step 5: Commit**

```bash
git add draft/thesis.md draft/thesis_numbers.md
git commit -m "thesis: §4 compression pass (+ A4, section-announcement sentence cut)"
```

---

### Task 6: Pass 2 — §5 residual compression

**Files:**
- Modify: `draft/thesis.md` (§5.1–§5.4)
- Modify: `draft/thesis_numbers.md`

**Interfaces:**
- Consumes: §5 after Tasks 1 and 4.
- Produces: §5 at or near its 2,200 budget.

**Ride-along A5** lands here: the §5.3 heading, "H2: capacity, with the caveat attached", carried unresolved since entry 61. Present options to Sarah, word-neutral.

Every number in §5 is pinned. Nothing may be dropped: the confirmatory cell's coefficient, p, CI and sample; the equivalence region and MDE; the FE retention counts; the placebo's coefficient and interval; the Romano–Wolf adjustment; the descriptive-p stamps. Compression here is connective tissue only. §5.1's Table 5.1 and the `[^amazon]` footnote are untouched.

- [ ] **Step 1: Measure §5.**
- [ ] **Step 2: Compress. Put the A5 heading options to Sarah.**
- [ ] **Step 3: Show Sarah the diff and delta. Gate: accepts.**
- [ ] **Step 4: Fragment checker — highest risk task for registry drift, since §5 carries the most pinned rows.**
- [ ] **Step 5: Commit**

```bash
git add draft/thesis.md draft/thesis_numbers.md
git commit -m "thesis: §5 compression pass (+ A5, §5.3 heading resolved)"
```

---

### Task 7: Pass 2 — §6 residual compression, and ride-along A2

**Files:**
- Modify: `draft/thesis.md` (§6.1, §6.2, §6.3)
- Modify: `draft/thesis_numbers.md`

**Interfaces:**
- Consumes: §6 after Task 4.
- Produces: §6 at or near its 1,600 budget.

**Ride-along A2 (the one item that adds words).** §6.3's "These faults mostly attenuate. They make effects harder to find, which makes the null less informative." is asserted, and Elicit #17 is right that consolidated scope and differential missingness can bias either way. The preceding "The missingness follows corporate-structure opacity rather than enforcement" is also asserted rather than shown. Rewrite to admit both directions, or drop the unsupported clause. Cost ≈ +10 words.

**Ride-along A7.** §6.2 was rewritten in entry 64 and Sarah has not read it. This task's review gate is where she reads it in full, not skimmed. §6.2's Articles 76(2), 70(1)(y), 59 and 54(2) and the peer-versus-public split are load-bearing and stay.

§6.3's three limitation groups (487w) are the 13-item limitations block. **No limitation may be dropped.** Compression is sentence-level only.

- [ ] **Step 1: Measure §6.**
- [ ] **Step 2: Compress §6.1 and §6.3. Apply A2.**
- [ ] **Step 3: Show Sarah the diff and delta, and present §6.2 in full for her A7 read. Gate: accepts.**
- [ ] **Step 4: Fragment checker.**
- [ ] **Step 5: Commit**

```bash
git add draft/thesis.md draft/thesis_numbers.md
git commit -m "thesis: §6 compression pass (+ A2 bidirectional bias, A7 §6.2 read)"
```

---

### Task 8: Pass 2 — §1, §2, §3, §7 residual, and ride-along A3

**Files:**
- Modify: `draft/thesis.md` (§1, §2, §3, §7)
- Modify: `draft/thesis_numbers.md`

**Interfaces:**
- Consumes: the body after Tasks 5–7. **Measure first**: if the body is already ≤9,960, this task compresses nothing and only handles A3.
- Produces: the body under target.

**Ride-along A3.** §7's "The honest verdict is a null too imprecise to certify, not an acquittal" is the last survivor of the original nine "honest"s. Sarah's call: keep or cut. Note it is also an "X, not Y" construction, so cutting it helps the §2a antithesis count as well as the word count.

§7 is at budget (410 vs 400) and its restatement is protected. §2 is 1,717 against 1,700 and has already lost Task 2's collapse. §3 is 639 against 600 and keeps the EU-27 breakdown.

- [ ] **Step 1: Measure. If body ≤9,960, skip to A3 and the gate.**
- [ ] **Step 2: Compress only as far as the target requires.**
- [ ] **Step 3: Put A3 to Sarah. Show diff and delta. Gate: accepts.**
- [ ] **Step 4: Fragment checker.**
- [ ] **Step 5: Commit**

```bash
git add draft/thesis.md draft/thesis_numbers.md
git commit -m "thesis: §1–§3 and §7 residual pass (+ A3)"
```

---

### Task 9: Pass 3 — abstract to ≤250

**Files:**
- Modify: `draft/thesis.md` (abstract)
- Modify: `draft/thesis_numbers.md` (abstract-quoting rows, e.g. r135)

**Interfaces:**
- Consumes: the finished body. Runs last so the abstract reflects settled wording.
- Produces: abstract ≤250.

310 → ≤250 is 60 words out. The abstract's four paragraphs are: the setting and dependence figures; the question and panel; the three things that outlast the answer; the findings. The headline rule protects the findings paragraph. The dependence figures (1.4–2.1× GNI\*, 87% of corporation tax, under a fifth to nearly a third of Exchequer tax revenue) are pinned and stay as values, though their prose can tighten.

- [ ] **Step 1: Measure** — `python scripts/thesis_wordcount.py`, read `ABSTRACT: 310`.
- [ ] **Step 2: Compress to ≤250.**
- [ ] **Step 3: Show Sarah. Gate: accepts.**
- [ ] **Step 4: Fragment checker.**
- [ ] **Step 5: Commit**

```bash
git add draft/thesis.md draft/thesis_numbers.md
git commit -m "thesis: abstract 310 → ≤250"
```

---

### Task 10: C1 — AI-use declaration

**Files:**
- Modify: `draft/thesis.md` (front matter, after the student/supervisor block, before `## Abstract`)

**Interfaces:**
- Consumes: nothing from earlier tasks. Independent, and may run at any point.
- Produces: a declaration outside the word count. `thesis_wordcount.py` counts §1–§7 as body and the abstract separately, so front matter is excluded by construction. **Verify this by running the guard before and after and confirming both numbers are unchanged.**

- [ ] **Step 1: Research TCD's public academic-integrity and AI guidance.**

Use WebFetch on TCD's published policy pages. Verify every URL before citing it, per the standing rule that no URL is constructed from memory.

- [ ] **Step 2: Draft the declaration** describing the actual workflow: Claude Code used for drafting under per-section author review, for analysis code under test, and for verification passes; all decisions, interpretations and the final text the author's.

- [ ] **Step 3: Run the guard before and after.** Expected: body and abstract counts identical. If either moves, the declaration landed inside a counted section and must be relocated.

- [ ] **Step 4: Show Sarah, flagged for her confirmation against the module rule on Blackboard**, which is not reachable from this session. **Gate: Sarah accepts and confirms against the module rule.**

- [ ] **Step 5: Commit**

```bash
git add draft/thesis.md
git commit -m "thesis: AI-use declaration in front matter (outside the word count)"
```

---

### Task 11: Final gates, records, and handoff

**Files:**
- Modify: `PROCESS_LOG.md` (new entry 65)
- Modify: `HANDOFF.md` (state table, next actions, checklist A1 closed)
- Modify: `draft/thesis_numbers.md` (re-sync header note)

**Interfaces:**
- Consumes: everything. Runs only when Tasks 1–10 are accepted.
- Produces: the session's record.

- [ ] **Step 1: Run every gate and capture the output**

```bash
source ~/Github/python3.12-venv/bin/activate
python scripts/thesis_wordcount.py                     # body ≤9,960, abstract ≤250, exit 0
python "$FRAGCHECK"                   # 0 hard mismatches, soft drift ≤4
python -m pytest -q                                     # 451 passed
```

- [ ] **Step 2: Numbers diff**

Extract every numeral from the body at `bd24a66` and at HEAD, and diff the two sets. Expected: **empty**. Any difference is either a value that changed, which is a defect, or a number whose duplicate was removed by design, which must be traceable to an accepted task.

- [ ] **Step 3: Style counts**

Re-measure the four prose-only counts. Gates: em dashes 0, semicolons ≤17, mid-sentence colons ≤29, "X, not Y" **strictly below 35**.

- [ ] **Step 4: Registry header note**

Add a re-sync line to `draft/thesis_numbers.md`'s header, in the established format, recording the date, the pass, how many rows were re-quoted, and that values, artifacts and Verified dates were untouched.

- [ ] **Step 5: PROCESS_LOG entry 65**

Follow the established entry format: DECISION, Context, Why, Resolution, Limitation, and any SUPERSEDES. Record the seven pre-specified decisions, the headline-restatement rule and the registry-as-duplication-map rule as amendments, the final word state, every gate's output, and any class that underdelivered against its target.

- [ ] **Step 6: HANDOFF update**

Close checklist item **A1**. Update the state table's word and test rows. Carry forward what this session did not do: reference candidates (group B), PDF re-export, the merge to `main`, and C2–C5.

- [ ] **Step 7: Commit**

```bash
git add PROCESS_LOG.md HANDOFF.md draft/thesis_numbers.md
git commit -m "thesis: PROCESS_LOG 65 + HANDOFF — trim pass closed, checklist A1 resolved"
```

- [ ] **Step 8: Report to Sarah**, including anything that did not reach its target and any decision left open. Do not claim completion for a gate that was not run.

---

## Deferred, and deliberately not in this plan

Reference candidates (group B, 7 entries); the censored-duration DV3 question; checklist C2–C5; PDF re-export; the merge of `thesis/review2-fixes` into `main`. The merge stays gated on Sarah's read-through, which this plan's per-section gates substantially discharge but do not formally close.
