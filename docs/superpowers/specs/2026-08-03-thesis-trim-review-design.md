# Design: word-count trim and review pass — `draft/thesis.md` 11,114 → ≤9,960

**Date:** 2026-08-03
**Session:** `thesis_review_20260803`
**Branch:** `thesis/review2-fixes` (16 ahead of `main`, in sync with origin)
**Status:** ACTIVE
**Purpose:** Bring the thesis body under the module's 10,000-word limit, which it has exceeded since the entry-63 remediation batch, without deleting any disclosure, caveat, pinned number or citation. Closes HANDOFF checklist item **A1**, the ruling every other open item was downstream of.

**Decisions taken with Sarah (AskUserQuestion, 2026-08-03):**

1. **Trim to under 10,000.** Not the counting-rule change, not accepting the overage. The limit has no documented tolerance and the only file in `instructions/` is a seminar announcement, so ±10% could not be established from the repo.
2. **Claude edits, Sarah reviews each section.** Diff plus word delta at every stop.
3. **Least-cost cuts wherever they are** — explicitly *not* returning each section to its entry-57 design budget. Section balance is allowed to shift.
4. **Abstract to ≤250** (from 310).
5. **Ride-alongs:** checklist items A2–A5, A7 and C1. Reference candidates (group B) deferred — three of the seven cost 30–40 words each and would fight the target.
6. **The AI-use declaration (C1) sits outside the word count.** True by construction: `thesis_wordcount.py` counts §1–§7 as the body and the abstract separately, so front matter is excluded without a rule change.
7. **Approach A, redundancy-first**, with the rider that collapsed material keeps **a gloss plus a light forward pointer** where one makes sense. A bare cross-reference with no gloss is not an acceptable collapse.

---

## 0. Amendment, 2026-08-03 — the target is relaxed and an analysis pass is inserted

**Decided with Sarah after class 4 (body 10,897).** Two changes supersede parts of §1 and §5 below.

**(a) Clarity and cohesion outrank the word target.** The instruction on record: *"I want to err on the side of clarity and cohesion in this trim. If it ends up over budget, that will be ok."* ≤9,960 remains the aim and the running number is still reported at every stop, but no cut is made for the count alone. This supersedes decision 1's framing of the limit as binding. **The risk is stated and accepted:** the module documents no tolerance, so an overage is a real exposure rather than a soft one.

**(b) A new pass runs before pass 2: does this piece of the analysis earn its place?** Rationale, in Sarah's framing: some analysis apparatus does not add substantively to the story. Sequenced **before** the section-compression pass, because polishing prose that may be deleted wholesale is wasted work.

**Treatment (Sarah): demote to appendix with a body pointer.** The body states the rule and the fact that it produced nothing, then points to the appendix reporting it in full.

**The line that governs what may go.** This thesis's methodological claim is pre-specification: rules fixed before estimates, everything promised reported. Removing a *reported result* because it came out empty is the behaviour that apparatus exists to prevent.

- **Fair game:** apparatus that produced nothing and was never promised as a headline; and presentation depth, meaning how many words the body spends re-explaining machinery, and how often the same rule is restated.
- **Not fair game:** dropping DV3, the cohort sensitivity, or the GEE from the reporting. They were run and promised, so they stay reported. Only their body footprint changes.

**Confirmed item list (Sarah, 2026-08-03).** Yield estimated at 300–350 words.

| Piece | Analytic output | Body cost | Treatment |
|---|---|---|---|
| IV6, EU lobbying spend | None, enters no model | 0 words (Table 4.1 + App A rows) | **Remove.** Never promised, no result depends on it |
| §5.2 taxonomy archaeology | None | ~45 | **Remove.** Breaks the standing no-project-history rule; App E carries the mapping |
| §5.2 taxonomy explanation | A rule that fired zero times | ~135 | **Demote** to a statement plus App E pointer |
| Cohort selection rule (§4.1) | One discounted sensitivity (R6) | ~110 | **Demote** the rule to App B; descriptive role and Table 5.1 stay |
| DV2_draft variable framing | None, three descriptive firm-years | ~40 | **Demote.** §3's Article 60/65 narrative stays |

**Examined and explicitly kept:** Hausman (one sentence answering a question every methods examiner asks), the GEE (already lean, and a reported specification), DV3 (thin as a variable, but §6.2's 2,255-day passage is load-bearing).

---

## 1. Target

| | Now | Target |
|---|---|---|
| Body (§1–§7) | 11,114 | **≤9,960** |
| Abstract | 310 | **≤250** |

The body target is 40 words under the limit rather than at it, because A2 adds roughly 10 words back and landing at 9,998 leaves no room for a later correction.

Current section state, from `scripts/thesis_wordcount.py` on this branch:

| Section | Words | Entry-57 budget |
|---|---|---|
| 1. Introduction | 1,114 | 1,200 |
| 2. Theory and hypotheses | 1,717 | 1,700 |
| 3. Institutional background | 639 | 600 |
| 4. Research design and data | 2,672 | 2,300 |
| 5. Results | 2,644 | 2,200 |
| 6. Discussion | 1,918 | 1,600 |
| 7. Conclusion | 410 | 400 |

Under decision 3 these budgets are diagnostic, not binding. §1 is expected to end further below its budget than it started.

## 2. The cut rule

**Never deleted, only relocated or compressed:**

- any disclosure, caveat or limitation (the 13-item limitations block, the confirmatory-cell provenance, the R23/R24 late-addition statement, the year-level capacity caveat, the descriptive-p stamps);
- any pinned number or citation. Every value in the body maps to a row of `draft/thesis_numbers.md`;
- any hedge that qualifies a claim ("underpowered null", "not an acquittal", "supported rather than proven").

**Headline restatement is protected (Sarah, 2026-08-03).** The abstract, the Introduction and the Conclusion are *supposed* to carry findings in light-touch headline form while §4, §5 and §6 carry the full form with intervals, p-values and mechanism. A number appearing in both places is the document working, not waste. So a recurrence is only a trim candidate when the two statements are at **the same level of detail**. Two headline forms of one claim is duplication. A headline plus its full statement is structure.

The working test: if removing the earlier mention would force a reader to reach §5 before knowing what the study found, it is a headline and it stays.

**De-duplication works by demotion.** The fullest statement stays wherever it reads best. Every other occurrence becomes a gloss plus a pointer, never a bare pointer. The document already uses this pattern natively (§4.1's "Section 5 counts who survives"; §4.3's "Section 5.4 shows both checks doing that work"), so collapses should match that voice.

**Body-to-appendix moves** keep the sentence stating the *result* in the body and move only the *mechanics*. A reader who never opens an appendix must still get the finding.

## 2a. Prose rules governing every rewrite

Restated by Sarah on 2026-08-03 and binding on all replacement text, not only on new sentences. `draft/voice_reference.md` and the standing style memory carry the same rules.

- **Simple sentences.** This is the governing rule and the others serve it.
- **No em dashes** in body prose. Split into two sentences.
- **No colon or semicolon concatenation.** One idea per sentence. A single reveal colon is acceptable ("this confound has a name: firm size"), as are the parallel-structure colons already kept by explicit exception in §2 and §4.1.
- **No comma concatenation.** A comma joins a genuine list. It does not join two clauses that should be two sentences.
- **Limit "X, not Y" antithesis.** The entry-63 pass took the body from 48 to 37. Compression tempts this construction because it packs a contrast into one clause, so every rewrite is checked against the count and the density must fall, not hold.

A compressed sentence that breaks any of these is not a saving. It is a defect that happens to be shorter.

## 3. Where the 1,154 words come from

Measured candidate sizes are from the current file; per-class targets are the design commitment.

### Class 1 — the four findings, stated five times (−250)

Occurrences: abstract ¶4; §1 bullets (192w, L27–31); §5.4's four-facts close (95w, L239); §6.1's opening (383w, L245–249); §7's opening paragraph (L275, inside a 410w section).

Per §2's headline-restatement rule, the abstract, §1 and §7 keep their findings. What changes is prose economy around them, not their presence. §1's bullets tighten as sentences while keeping every claim they make.

The real overlap is **§5.4's close against §6.1's opening**. §6.1 scores the findings against the contest, which is the job §5.4's close only previews, and both sit at the same level of detail. That is the pair §2's test admits.

**§7's restatement stays intact.** A conclusion restating findings is doing its job.

### Class 2 — body duplicating its own appendix (−330)

| Body passage | Words | Appendix that already carries it |
|---|---|---|
| §4.2 FOI narrative (L131–133) | 194 | Appendix C, in full |
| §4.2 dual-denominator (L135) | 152 | Appendix A "Dual denominator for IV2", near-verbatim |
| §4.3 deviations (L161) | 115 | Appendix D "Three documented deviations" |
| §5.4 ladder paragraph (L237) | 187 | Table D.1, rung by rung |
| §5.2 R23 mechanics (L203) | 80 | Table D.1 R23 row |

Each keeps its result sentence in the body. The FOI passage keeps the refusal, its ground, and the three consequences, because §6.2 later builds a headline claim on them.

### Class 3 — "capacity is not an innocent control", stated four times (−150)

Occurrences: §2.1 tail (200w, L45); §2.3's H1 gloss (L63); §2.3's closing paragraph (109w, L75); §4.2's capacity paragraph (191w, L141).

The full argument stays at **§4.2**, where the Spec A / Spec B split depends on it. §2.1 and §2.3 keep one gloss each — the theory sections need the reader to know the problem exists, not to re-derive it.

### Class 4 — EU-27 fine totals, stated three times (−60)

Abstract; §1 ¶2 (L21); §3 ¶3 (L83). **§3 keeps the full breakdown** (France second at 14%, Spain leading by count at 36% against 2.3% of value, and the count-versus-value gap that motivates the design). §1 keeps the headline figure only.

### Class 4a — registry-driven duplication (Sarah, 2026-08-03)

**Rule.** Wherever a candidate edit touches a claim that `draft/thesis_numbers.md` pins, and the edit would reduce duplication, it is **surfaced as an explicit option** rather than taken silently or skipped silently. The registry is the only mechanical record of which numbers the body states more than once, so it is treated as a duplication map and not merely as a verification target.

Measured on this branch, 14 pinned values occupy more than one registry row, across 31 rows:

| Pinned value | Rows | Sections |
|---|---|---|
| MDE 1.079, exp ≈ 2.94 (the "roughly tripling" floor) | r29, r135 | §5.2, §1 |
| Underpowered-null verdict text | r30, r134 | §5.2, §1 |
| 38 capacity coefficients, all positive (2.436–4.875) | r108, r136 | §6.1, §1 |
| Log-likelihood gap 1.99% / 4.88% against the 1% band | r109, r137 | §6.1, §1 |
| Apple footprint 0.8535 (2022) | r77, r128 | §4.2, §1 |
| 9 / 4 lead-authority split | r63, r97, r131 | §4.1, §3, §1 |
| 92/104 = 88.46% zero firm-years | r6, r67 | §5.1, §4.1 |
| 19 adverse decisions | r4, r59 | §5.1, §5.4 |
| 2018–2024 ratio-model window | r24, r79 | §5.2, §4.2 |
| thirteen (firms / clusters) | r68, r95, r121, r132 | §4.1, §2.3, §6.3, §1 |
| five exonerations | r5, r73 | §5.1, §4.2 |
| four (contrast firms / cohort) | r54, r94 | §5.4, §2.3 |
| three (retired rungs / deviations) | r60, r84 | §5.4, §4.3 |
| eight (year-series values) | r82, r124 | §4.2, §6.3 |

**Read against the headline-restatement rule in §2, most of this table is not duplication.** Inspecting the rows shows the pattern:

| Row | Section | Form |
|---|---|---|
| r136 | §1 | "Every capacity coefficient that could be estimated is positive" — headline |
| r108 | §6.1 | "Every capacity coefficient Section 5 could estimate is positive" — headline |
| r36 | §5.3 | "positive in every fit that estimates it, all 38 in the companion table, running 2.44 to 4.88" — full |

Only §5.3 carries the numbers. The other two carry the claim. A registry row pinning §1's qualitative sentence to the artifact behind it is the registry doing its job, not evidence of a repeated number. The same holds for the falsification pair (§1 and §6.1 say "did not fire"; §5.3 has the 1.99% and 4.88%) and for the verdict and tripling-floor pairs.

**What survives as a genuine candidate:**

- **§1 ↔ §6.1**, on capacity and on the falsification. Both carry the *same headline form*, and neither is the full statement. Two headlines of one claim is the case §2's rule admits, so one can point rather than restate. This is the only registry-identified pair that clears the test.
- **§5.4's close ↔ §6.1's opening**, found independently as class 1.
- **Apple's 0.8535 (r128 §1, r77 §4.2)** is a number written twice, but §1 uses it as motivation and §4.2 as a measurement caveat. Surfaced as an option under the rule below, with a recommendation to keep both.

The bare cardinals ("thirteen firms", "four", "three", "eight") recur as ordinary English and are not candidates.

**Consequence for the targets.** Class 1's −250 cannot come from deleting §1's headline claims. It comes from the §5.4 ↔ §6.1 overlap and from tightening §1's prose around headlines that stay. If class 1 underdelivers, the shortfall moves to class 5, which is sized to absorb it. The **1,154 total binds; the per-class figures are indicative**.

### Class 5 — residual sentence-level compression (−364)

Spread across §4, §5 and §6, the three sections furthest over budget. This is the expensive tranche and is deliberately last, so its true size is known before any of it is spent.

## 4. Ride-along items

| Item | What happens | Word effect |
|---|---|---|
| **A2** | §6.3's "These faults mostly attenuate" rewritten to admit that consolidated scope and differential missingness can bias in either direction. The asserted "missingness follows corporate-structure opacity rather than enforcement" is either supported or dropped. | ~+10 |
| **A3** | "The honest verdict" (§7) — keep or cut, shown in place | −0 to −2 |
| **A4** | "Section 5 reports what came out" (§4.3 close) — Elicit's don't-announce-sections point | −8 |
| **A5** | §5.3 heading, carried unresolved since entry 61 | 0 |
| **A7** | §6.2 and §7 read in full at their review stop, not skimmed. §6.2 grew 91 words in entry 64 and is unread. | 0 |
| **C1** | AI-use declaration drafted against TCD's public academic-integrity guidance, placed in front matter. **Sarah confirms against the module rule on Blackboard, which is not reachable from here.** | 0 (outside count) |

Group B (reference candidates) is explicitly **out of scope** this session.

## 5. Execution

**Pass 1 — the four redundancy classes.** One review stop per class. Each stop shows the collapse, the gloss-and-pointer that replaces it, and the running body total.

**Pass 2 — residual compression.** One review stop per section, in document order. Sections that pass 1 already brought near budget get proportionally less.

**Pass 3 — abstract to ≤250**, run last so it can reflect any wording that changed upstream.

At every stop: the diff, the word delta, the running total. Sarah accepts, revises or rejects each.

## 6. Verification gates

Run before any completion claim, evidence shown:

1. **Fragment checker** over `draft/thesis_numbers.md`. Each row's quoted claim must still appear in the body, or the row is re-synced in the same commit. No committed checker existed, since past sessions did this by hand; this session wrote one to the scratchpad and runs it as a gate. It honours the registry's three markdown conventions and separates hard mismatches from soft drift where only case or terminal punctuation moved. The conventions are elision with `…`, emphasis inside a quoted span (the body's `**underpowered null**` against the registry's plain quote), and escaped punctuation (the registry writes `GNI\*` so a bare asterisk does not italicise the rest of the line, against the body's `GNI*`). Each of the three, unhandled, produces false failures: elision alone accounts for 32 of them.

   **Baseline on this branch, 2026-08-03:** 161 rows carrying 175 quoted fragments, **0 hard mismatches**, 4 soft drift (rows 29, 68, 82, 89, all pre-existing). The gate is 0 hard mismatches and no new soft drift.
2. **`python scripts/thesis_wordcount.py`** exits 0, with body ≤9,960 and abstract ≤250.
3. **Full pytest suite** green (451 at last run, which predates entry 64's last two prose fixes — a fresh baseline is taken before editing so any delta is attributable).
4. **Numbers diff.** Every numeral in the body before and after, proving no value changed. Compression is allowed to move a number's sentence, never its value.
5. **Style counts, before and after.** Measured on prose lines only, excluding tables, captions, headings and the footnote, since all 21 em dashes in the body sit in Table 4.1's variable names and two captions. Baseline measured on this branch 2026-08-03:

   | Measure | Baseline | Gate |
   |---|---|---|
   | Em dashes | 0 | must stay 0 |
   | Semicolons | 17 | must not rise |
   | Mid-sentence colons | 29 | must not rise |
   | "X, not / rather than / never Y" | 35 | must fall |

   Reported at the final stop as numbers, so the §2a rules are audited rather than asserted. The whole-body antithesis count including tables and captions is 37, which is the figure entry 63 recorded.

`tests/test_ie_rw_multiplicity.py` pins the three Romano–Wolf p-values (0.5653 / 0.8164 / 0.9992) that §4.3 and Appendix D quote. Those sentences may be reworded but the values must survive somewhere in the body.

## 7. Out of scope

Reference candidates (group B); the censored-duration DV3 question (carried); C2–C5; PDF re-export; the merge to `main`. The merge stays gated on Sarah's read-through, which this session's per-section stops substantially discharge but do not formally close.

## 8. Risks

- **Over-collapse.** A gloss that assumes the appendix has been read. Mitigated by the rule in §2 and by per-class review.
- **Voice drift.** All 13 sections were voice-passed on 2026-07-30 and every one has been edited since. Compression is the highest-risk edit type for register, because the shortest way to say something is often the most mannered. §2a governs and gate 5 measures it.
- **Registry drift.** 162 quoted fragments against a document losing ~10% of its words. The fragment checker is the control, run as a gate rather than at the end.
- **Landing over.** If pass 2 cannot reach 9,960 without cutting protected content, the shortfall is reported to Sarah as a decision rather than resolved by cutting a disclosure.
