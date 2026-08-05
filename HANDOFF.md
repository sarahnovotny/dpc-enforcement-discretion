# HANDOFF — ASDS Thesis (**SUBMITTED 2026-08-05**; public release pending)

**Scenario:** session → next session
**Author:** Sarah Novotny (assisted by Claude Code; sessions `thesis_reproduce-verify` = PROCESS_LOG entry 73, and `thesis_20260805` = the read of §6/§7/appendices and the PDF export path)
**Date:** 2026-08-05
**Status:** **The thesis and its associated files were submitted on 2026-08-05, five days inside the 2026-08-10 deadline.** Everything below is post-submission work.
**Last action:** Author completed the section-by-section review, built the submission set, and submitted.
**Next action:** Final reproduction run inside the soon-to-be-public repository. If it comes back clean, flip `sarahnovotny/dpc-enforcement-discretion` public using the runbook below.

**Submission set** (all A4, all in `draft/`, all gitignored):

| File | Pages | Provenance |
|---|---|---|
| `Dissertation_Novotny_25377750.pdf` | 47 | `./scripts/build_thesis_pdf.sh` |
| `Dissertation_Abstract_Novotny_25377750.pdf` | 1 | same command, extracted from `draft/thesis.md` at build time |
| `Dissertation_Cover_AIuse_Novotny_25377750.pdf` | 1 | signed by hand; **local-only, not in the repository, not backed up** |

Two of the three rebuild from one command. The cover sheet cannot — it exists on the author's
machine alone, and a copy elsewhere is the only protection against losing it.

**State at close (`main`, level with origin):**

| | |
|---|---|
| Body / abstract | **10,758** / **322**, measured at close. Limit **10,000 ±10%** (entry 68.3), so inside tolerance with ~242 words of headroom |
| Per section | §1 1,110 · §2 1,748 · §3 584 · §4 2,502 · §5 2,522 · §6 1,882 · §7 409 |
| Tests | **501 passed** (~4m40s), run against the changed collector |
| Registry | **163 rows**, 162 carrying quoted fragments; **0 hard mismatches**, the same 4 soft-drift rows (29, 68, 82, 89) pinned in a test |
| Prose colons | **16** in body prose. Was 35 at the 3 August session open and **115 as drafted** on 22 July |
| Paragraphs | **131**, mean 85, longest 163. Was 104 / mean 107 / longest 321 |
| Em dashes | 33, all inside Tables 4.1 and 5.1, none in prose |
| Cover sheet | Done, dated 03/08/2026, OTHER USE ticked with the analysis-code description. Gitignored (`c06075d`) |
| Reproduction | Parts 2, 3, 4 re-verified 2026-08-05 from a fresh clone at `75114c9` in a virgin venv |
| Push | **level with origin** — the parallel session's push carried entry 73's two commits up |

**What this session changed:** `2f139cb` (REPRODUCE corrections, entry 73, thesis decision-log
range 27–73) and `a0b2837` (pdd reclassification, entry 73.6, correction to 73.5).

## Carried from this session

- **`collect_ecb_rates.py` has no retry.** It calls `api.frankfurter.dev`, which is intermittently flaky — a run died on a transient HTTP 520 while the next two probes returned 200. Documented in REPRODUCE §5.2, deliberately not patched five days out from the deadline on a collector whose output is already frozen. A retry loop is the safe version if it is ever wanted.
- **The 2025 GNI\* premise has changed.** "Decided not to do" below rules the CSO window extension unlikely, and that ruling stands on cost, not on availability. But 2025 *is now published* (333,971 / 602,441 where the snapshot is blank), and a re-pull also revises every earlier year, largest at 2020 (−2.0%). The reasoning against it is unaffected; the factual premise is not what it was.
- **Palace filing is incomplete for this session.** Entry 73's drawer is filed; **73.6 and the 73.5 correction have no drawer**, and the transcript mine was refused because the MCP server held the palace lock. Both are queued verbatim in `private_notes/mempalace_recovery_2026-08-05.md`, to replay when no session holds the palace.
- **`/fewer-permission-prompts` was started and parked** at the transcript-scan step. Nothing was written to `.claude/settings.json`.

---

**Resume command:**
```sh
source ~/Github/python3.12-venv/bin/activate && cd ~/Github/research/ASDS_thesis
git checkout main && git pull
```

**Two gates after any edit to `draft/thesis.md`:**
```sh
python scripts/thesis_wordcount.py           # still hard-fails at 10,000 — see "Open" below
python scripts/validate_thesis_registry.py   # must be 0 hard mismatches
```

---

## What is actually left

Everything that gated submission is closed. Two items remain, in order.

1. **Final reproduction run inside the public repository.** The 2026-08-05 verification (entry 73)
   ran from a fresh clone of *this* repo. The public snapshot is a different tree — 279 files of
   this one, with 61 excluded — so Parts 2, 3 and 4 need to reproduce there before the repository
   is trusted by anyone outside. Build it with `scripts/build_public_snapshot.py`.
2. **Flip `sarahnovotny/dpc-enforcement-discretion` public**, barring anything the run turns up.
   Runbook below under "Public-release runbook". `date-released` in `CITATION.cff` is already set
   to 2026-08-05; move it if the flip slips and the date matters to you.

~~**The read: §6, §7, appendices.**~~ **Done 2026-08-05.** Section-by-section review complete
through the appendices.

~~**PDF export.**~~ **Done 2026-08-05.** This document had never been exported; the four PDFs in
`draft submission/` are Draft-1 artifacts from 2026-06-22. There is now a gated build script.

~~**Push.**~~ **Done** — `main` is level with origin.

## From session `thesis_20260805` (the read of §6/§7/appendices, and the PDF)

The parallel session's header said this state was not described here. It is now.

**The read is complete.** §6, §7 and Appendices A–E were reviewed section by section. Roughly a
dozen prose edits in §6, all author-approved, plus two structural passes. Body went 10,943 to
**10,758**, entirely from relocation rather than cutting: the November 2023 Meta notice and the
EDPB re-pull paragraph moved to Appendix B, and the comparison cohort was demoted to a design
mention plus appendix detail.

**Yu & Yu (2011) adopted at §6.3 only**, after reading the paper. It reports the same
association-channel blindness at p. 1870 that lobbying.ie has, which makes the gap a property of
lobbying registers rather than a defect of the Irish one. The 2026-08-03 decline stands for the
use it was queued against: §6.1 keeps its hedge and cites nothing. Two decisions on one source.

**Appendix B's census bullet split into three** (it was 347 words, 45% of the appendix), and
Appendix D's 264-word opening became Table D.1 plus three labelled paragraphs, with the rungs
table renumbered D.2. Longest block in the document is now 167 words, was 347.

**Staleness sweep** over 96 docs and 159 path references. Four real findings, all fixed: a
`draft/references.md` pointer to a path that has never existed, a HANDOFF claim that three log
entries were unfiled when they were filed, and two stale word-count stamps. Nine of eleven
stamped values re-derived correct — every script-produced number held, only hand-typed ones had
drifted.

**PDF export path built and brought to Trinity's paragraph 85.** `scripts/build_thesis_pdf.sh`
plus `scripts/thesis_pdf_header.tex`. Three failure modes it gates, each found by reading the
LaTeX log rather than guessing: silently dropped glyphs (Latin Modern has no β, α or ≈, and the
document uses 17 distinct non-ASCII characters), overfull boxes, and a two-page abstract. All
three gates were negative-tested. The first export was US Letter because pandoc's LaTeX default
is `letterpaper` and `papersize` was never set — it looks correct in every viewer.

**Also:** every path cited in the thesis now resolves from the repository root (six were bare;
`dv3_inquiry_durations.csv` had never appeared with a directory anywhere), the replication
repository URL is named in Appendix B as forthcoming on submission, and the signed cover sheet is
gitignored with its reason recorded.

**Paragraphs 91 and 93 do not apply.** Checked against the ASDS handbook. Its section 3.1.3 puts
the declaration on the coversheet for taught programmes, which is the form already signed; the
research-degree declaration and the formal-acknowledgements requirement are for higher degrees.
The handbook states no word count, font, margin, spacing or page size anywhere in its 23 pages,
so nothing departmental overrides paragraph 85 — and the 10,000 ±10% limit remains sourced to the
module, not to either document.

**Left alone deliberately:** the left margin is 35 mm against 20 mm on the right, a 1.79:1 ratio
that looks wrong and is correct. Paragraph 85 requires a 35 mm gutter. Balancing it fails the
overflow gate at `right=25mm` and passes by 0.34pt at `right=30mm`, which is too thin to hold.

## Open, and genuinely undecided

- **The word-count guard vs the ±10% ruling.** `scripts/thesis_wordcount.py` exits 1 above 10,000, so it fails today at 10,943 even though the ruling puts the body inside tolerance. Either raise the guard to 11,000, or make it warn between 10,000 and 11,000 and fail above. The threshold is pinned in tests, so it is a small code change plus a test update. Left alone deliberately: it moves a number that governs a submission.

## What the read has been finding, and where to point it next

Two classes of defect surfaced repeatedly in §1–§5, and both will recur:

- **Rhetorical shape standing in for content.** The "X is A before it is B" frame appeared twice inside §3's 584 words and was cut both times, because in each case the sentence beside it had already made the point concretely. When a sentence is a symmetrical abstraction, check whether its neighbour already did the work.
- **Vocabulary collisions.** "Sharp test" primed Fisher's sharp null; "designation" carries both the EU-designation sense (6 uses) and the confirmatory-cell sense (3); "differentiates" would have collided with the calculus reading, and "direct" is already the defined H2 quantity. Before swapping a word in, check what family it already belongs to in this document.

**Neither is visible to the gates.** `validate_thesis_registry.py` checks pinned fragments, not referential integrity or register — a split can strand a pronoun and pass every check (entry 70.3). Only reading catches these.

## Decided not to do (do not re-open)

- **C2** per-firm designation-date table · **C3** home-regulator placebo comparability and leave-one-regulator-out. Declined 2026-08-03, on cost.
- **`ART65_CORRECTED` rename** — left as-is; it ripples through shipped note pointers, fail-loud messages and five tests.
- **IV6 join** — decided against (entry 68.2). The series exists (`data/eu/lobbying/lobbyfacts_history.csv`, 124 rows, 12 of 13 firms) but joining changes nothing while it enters no model, and making it count would mean a third late rung after R23 and R24.
- **The three undeliverable EDPB register files** — resolved, no action. All three identified and content-recovered by other routes.
- **CSO GNI\* 2025 window extension** — unlikely. Would move IV2 coverage off 79/104 and shift the confirmatory coefficient, its interval, the power framing and the multiplicity family. A re-analysis, not a correction.

## Post-submission

- **TCD Library Orbis licence query — SENT 2026-08-03**, awaiting reply. Gates whether the panels ship with Orbis-derived columns; the flip is post-submission, so there is slack.
- **Public-release runbook** below, and the `sarahnovotny/dpc-enforcement-discretion` flip.
- **Externally depositing the dated decision log**, which would convert §4.3's timing claim from asserted to auditable.
- **The memory mirror is current through entry 71.** Entries 69, 70 and 71 were filed once the MCP server came back (commit `02d67c5`), and the recovery queue that held them is closed; every entry from 1 to 71 now has a filing line. Entries from this session are not yet filed. The session-transcript mine is still owed across several sessions. Note that MemPalace vector reads were disabled on 5 August — the HNSW index holds 122,625 elements against 122,682 in sqlite, so `mempalace_search` returns nothing until `mempalace repair` rebuilds it; graph queries and sqlite integrity are unaffected.


## Open decisions — the read-through checklist (opened 2026-08-02, entry 64) — FULLY CLOSED 2026-08-03

> Every item below is resolved. Kept for the record because each carries the original framing and the reasoning that closed it. The live picture is the tables at the top of this file, not this section.

Everything the two external reviews left undecided, in the order it is cheapest to work. **Nothing here is committed.**

### A. Settle while reading (author calls, no new work)

- [x] **A1 — CLOSED (entry 65).** Trimmed 11,114 → 10,768; the residual 768 accepted as the price of clarity. Original text: Body **11,114** vs 10,000. Four routes: trim §1/§2/§6 substance; rule the 64-word `[^amazon]` footnote outside the count (one line in `scripts/thesis_wordcount.py`); establish whether the module tolerates ±10%; or accept the overage as the price of the disclosure load. Remaining *scaffolding* relocatable is ≈390 words (itemised in the entry-63 block below); past that it is author-owned substance.
- [x] **A2 — CLOSED (entry 65),** in §6.3 rather than §6.2. Both overclaims now carry their limits. Original text: Elicit #17, and it is right: consolidated scope and differential missingness can bias either way, and the claim that missingness "follows corporate-structure opacity rather than enforcement" is asserted, not demonstrated. One clause fixes it, ~+10 words.
- [x] **A3 — CLOSED (entry 65).** Sarah's edit: "The outcome is a null…". "honest" is now 0 in the body. Original text: The last survivor of the original nine "honest"s. Keep or cut.
- [x] **A4 — CLOSED (entry 65),** delivered early in the class-2 collapse. Original text: Elicit's "don't announce sections". Cutting saves words.
- [x] **A5 — CLOSED (entry 65).** Now "H2: capacity, supported but not proven". Original text: ("…with the caveat attached"). Carried unresolved since entry 61.
- [x] **CLOSED (entry 67.6, 2026-08-03). Ruled 2010; body and all three reference files updated, and the 2011 traced to a book-review link now replaced. Original: A6 — still open (author's call, no action needed).** Crossref `published-print` 2010-11-22 and LCCN 2010014153 both say 2010; the field cites 2011 and so do all three reference files plus the body. Changing a citation year is the author's call (detail: triage file item 8).
- [x] **A7 — CLOSED (entry 65).** Read; one sentence removed. Original text: Unread by Sarah. §6.2 is a headline claim and grew by 98 words.

### B. Reference candidates (7 queued, read-first protocol, `private_notes/reference_candidates_2026-08-02.md`)

- [x] **CLOSED (entry 67). Gentile & Lynskey 2022 and Lakens 2017 both adopted after reading, Lakens with the reworded sentence and an Appendix D disclaimer. Original: B1 — Adopt, ~word-neutral:** Gentile & Lynskey 2022 (§6.2 clause); Lakens 2017 over Wellek 2010 — **only with the reworded sentence**, since the pipeline runs interval-inclusion, not TOST.
- [x] **CLOSED (entry 67). Ruohonen & Hjerppe and Wolff & Atallah adopted at §2.1 only (§1 already read "public commentary", so it was left alone). EDPB Guidelines 04/2022 declined and replaced by EDPB Binding Decision 1/2021 ¶412, which needed no new reference line. Original: B2 — Adopt, costs words:** Ruohonen & Hjerppe 2022 + Wolff & Atallah 2021 — **forces the §1/§2.1 novelty claim to soften, 30–40 words** (the resulting claim is stronger for being specific); EDPB Guidelines 04/2022 v2.1 — only with the corrected §4.3 sentence ("scales with turnover" is wrong; ¶65 gives downward-only bands).
- [x] **CLOSED (entry 67). Both declined unread, reasons recorded. Original: B3 — Recommended decline:** Black 1997 *Rules and Regulators*; MacKinnon, Nielsen & Webb 2023.
- [x] **CLOSED (entry 67.9). Hedged in the text with no new citation ("a direction that literature contests"). The sentence is in §6.1, not §5.4 — the label below is wrong. Original: B4 — Genuinely open: the Lee & Liang hedge.** No corroborating source exists and the papers measuring the lobbying–enforcement link *directly* find the opposite sign (Yu & Yu 2011; de Figueiredo & Richter 2014). Either hedge §5.4 or adopt Yu & Yu as an explicit contrast.
- [x] **CLOSED (entry 67.7). Both entries added to all three reference files; the ECB rates traced to the Frankfurter API and LobbyFacts re-attributed to Corporate Europe Observatory and LobbyControl. Original: B5 — Not a candidate, a gap: `ECB` and `LobbyFacts` are used in the body and have no reference entry.** Found in entry 64's triage of Elicit #12. Low effort; recommend just closing it.

### C. Larger, and arguably out of scope for an MSc at this deadline

- [x] **C1 — CLOSED (entry 65).** Declaration in front matter, outside the word count; cover sheet should tick OTHER USE. Original text: The repo discloses the workflow; the thesis text is silent. **The one item in group C I would not let slide.**
- [x] **CLOSED — declined by ruling, 2026-08-03. Original: C2** — per-firm designation-date / legal-entity / effective-dates table (Elicit #5; appendix, word cost).
- [x] **CLOSED — declined by ruling, 2026-08-03. Original: C3** — home-regulator placebo comparability protocol and leave-one-regulator-out (Elicit #10).
- [x] **CLOSED (entry 68.1, 2026-08-03). Answered in §4.2 in 44 words; the risk set is not enumerable, so a hazard model fitted to concluded cases would condition on announcement. Evidence in a new Appendix A block. Original: C4** — DV3 censored-duration / discrete-time hazard, or a §4.2 sentence saying why not (declined-and-carried since the Fable-5 triage, review 4.5).
- [x] **CLOSED. Reference-list sectioning ruled flat with reasons (entry 67.8); the `ART65_CORRECTED` rename left as-is by ruling 2026-08-03; the Appendix B replication-repo URL stays gated on the post-submission flip. Original: C5** — reference-list sectioning; naming the replication repo URL in Appendix B post-flip; the `ART65_CORRECTED` rename. (Carried items 11a–11c.)

**Judged NOT open, recorded so it is not re-litigated:** Elicit #3b (an explicit footprint × LSA interaction) is **not estimable** rather than missing — R23 established that `ctl5` perfectly separates the four zero-outcome firms, so the interaction slope has no variation to identify it.

### D. Notes for the URL spot-check pass

Every URL in the reference apparatus was **fetch-verified live on 2026-08-02** (entry 63 Task 4, entry 58 before it), including both Regulation entries added in entry 64. Spot-checks are therefore confirmatory. Four **documented quirks** — these are expected, not findings:

| URL | Behaviour | Why the citation looks as it does |
|---|---|---|
| `www.cro.ie` | 403 to every automated client | CORE (`core.cro.ie`) is cited instead |
| `data.cso.ie/table/NA001` | JS single-page app; 301s to site root for non-browsers | the PxStat API endpoint is cited as the stable address |
| `irishstatutebook.ie` | 403 to plain clients | needs a browser user-agent |
| `noyb.eu/en/imprint` | 404 | content lives at `/en/legal` |

The only genuinely unverified set is the **7 queued candidates** — DOIs resolved, but unread and not yet in the list, so there is nothing to spot-check there.

---

**Newest (2026-08-02, session `thesis_peer_review_20260802` — EXTERNAL-REVIEW REMEDIATION; PROCESS_LOG entry 63):** A Fable-5 adversarial peer review of the draft (text-only, no repo access) was triaged against the artifacts before anything was written — record at `private_notes/peer_review_fable5_triage_2026-08-02.md`. Of its concerns, 21 were valid and are remedied on this branch, 3 are valid but gated on Sarah, 1 was valid in substance but **wrong in a stated detail** (EDPB Guidelines 04/2022 ¶65 gives downward-only turnover bands, not upward scaling of starting amounts — verified against the document itself, so the clause was deliberately not written), 1 was **a numeric coincidence rather than an error** (Appendix B's 19 fine-bearing census rows and §5.1's 19 adverse Big Tech decisions are different quantities that share a value), 1 was already handled in-body (the GEE analytic-p flag travels with the row as `reps = 0`, not only in preambles), and 1 — a censored-duration/survival model for DV3 — was **not attempted** and is carried openly. Four estimation additions, none of which moved an existing number: **Romano–Wolf step-down** over the 35 primary cells carrying bootstrap inference (`scripts/ie_rw_multiplicity.py`; min adjusted p 0.5653, the grid's smallest unadjusted p 0.0361 → 0.8164, confirmatory 0.5103 → 0.9992 — **nothing survives**, closing protocol deviation (iii), which had shipped as "promised, never run"); the **R18 placebo's 80% CIs**, which had never been computed because the hand-built rung bypasses the code path where `want_ci` lives — both invert, and `r18.dv2_home` comes back **(1.181, 27.499), excluding zero**; **R23**, the confirmatory cell on the DPC-supervised nine, which **reproduces the confirmatory coefficient to 3.6e-16** because `ctl5` already separates the four zero-outcome firms perfectly (only the inference changes); and **R24**, fine value net of the seven Article-65 decisions (€2,570.5M of €4,034.95M), pooled +0.0148 p 0.35 — described on the record as a **jurisdictional cut, not an uplift measure**, since the Board raised the amount in only 4 of the 7, upheld Dublin's own figure in 2, and left 1 draft undisclosed. Text: `pre-registered` → `pre-specified` document-wide with "not a registered report" stated plainly; Table 5.1's exoneration total corrected 4 → 5; the 4-July/6-July timeline reconciled at both ends; the one-sided structure of the null surfaced (the interval's lower bound 0.88 sits above the 0.80 equivalence bound, so the power problem is almost entirely on the amplification side); the placebo demoted to corroboration behind the Article 83(4)–(5) statutory ceiling and R15. References: 4 repaired, 10 added, the EDPB binding-decisions entry expanded 4 → 7 (BD 1/2021 and 5/2022 had no entry while the analysis rested on all seven), 7 candidate entries queued unread under the standing protocol (6 scholarly, 1 soft-law; entries 2, 3 and 4 each pair two works, so 7 decisions over 10 sources). Style: all 15 HTML workflow comments gone, "honest" 9 → 1, antithesis 48 → 37, meta-commentary → 0, two overlong paragraphs split. **Discovered en route: the Amazon €746M fine was annulled on 12 March 2026** (Luxembourg Administrative Court, on post-decision CJEU case law, while confirming that Amazon's legitimate-interests reliance was not justified) — outside the window, so nothing is falsified, but §5.1 now carries the document's first footnote saying so.

**Next actions (Day-1 next session) — in this order.** *Items 1 and 2 are superseded by the "Open decisions — the read-through checklist" section above (entry 64), which supersets them; the detail below is retained because the ≈390-word relocation itemisation lives here and nowhere else.*
1. **Sarah's ruling on the word overage, and the per-section re-read.** Body **11,114** vs 10,000 (was 11,023 at entry 63; +91 in entry 64 — see checklist A1). Remaining relocatable is **≈390 words** — §4.2 FOI narrative → App C ~100; §4.3 timing rules → App E ~150; §5.3 trend mechanics → App D ~100; §5.2 R23 mechanics → App D ~40 — which lands ≈10,59x, still over. (The itemisation came from the session-local build report at `research/.superpowers/sdd/drifting-coalescing-hanrahan/task-5-report.md`, which is git-ignored and one level above this repo; the four items above are the whole of it.) Everything past that is author-owned substance in §§1, 2 and 6, not scaffolding. Three alternatives to cutting: rule the `[^amazon]` footnote's 64 words outside the body (one line in `scripts/thesis_wordcount.py`), establish whether the module tolerates ±10%, or accept the overage as the price of the disclosure load. **Paired with this:** a re-read of every section the style pass touched — intensity ranked in that same session-local report (§1 and §4 heavy, abstract/§2/§5/§6 moderate, §3 light-moderate, §7 light; §5 also carries new footnote prose). All 13 sections were voice-passed on 2026-07-30 and every one has been edited since. Also for her word: the **§5.3 heading rename** ("…with honest uncertainty" → "…with the caveat attached") and the **abstract**, which absorbed three changes on a 310-word ceiling with zero headroom.
2. **Candidates decisions.** **7 candidate entries** queued in `private_notes/reference_candidates_2026-08-02.md` (tracked summary in `draft/references.md`), read-first protocol. Recommendations on record: adopt Gentile & Lynskey, Ruohonen & Hjerppe, Wolff & Atallah; Lakens over Wellek but only with the rewording noted (the thesis compares an interval to a region, it does not run TOST); decline Black 1997, MacKinnon/Nielsen/Webb 2023, de Figueiredo & Richter; EDPB Guidelines 04/2022 only with a corrected sentence. Two riders: **Ruohonen & Hjerppe falsifies the wording of the novelty claim** (already softened pre-emptively to "public commentary", but adopting the source wants a 30–40 word clause in §1/§2.1 — and the resulting claim is stronger for being specific), and the **Lee & Liang hedge** needs a decision, since no source runs the same direction and the direct-measurement papers run the other way.
3. **PDF re-export** before any circulation (the 2026-06-22 exports are stale against entries 53–63).
4. **Merge `thesis/review2-fixes` + push.** Then push `main`, which has been ahead of origin since entry 62.

**Carried:** (1) the censored-duration question for DV3 (review 4.5 — either build the inquiry-opening corpus and run a discrete-time hazard, or say in §4.2 why not; currently neither); (2) externally depositing the dated decision log (would convert §4.3's timing claim from asserted to auditable); (3) the TCD Library Orbis email (`private_notes/tcd_library_orbis_email_2026-08-02.md`) gating whether the panels ship; (4) the AI-use declaration check against TCD rules; (5) the 3 undeliverable EDPB register files; (6) the post-submission Public-release runbook below; (7) the Lee & Liang hedge (item 2 above).

**Carried, added 2026-08-02 by the final whole-branch fix pass** — each of these was on record only in git-ignored notes, so it is promoted here to survive:

8. **Culpepper print year, 2010 vs 2011.** Every machine-readable record puts first print at **2010** (Crossref `published-print` 2010-11-22; LCCN 2010014153); the field conventionally cites *Quiet Politics and Business Power* as 2011, and all three reference files plus the thesis body currently say 2011. Left at 2011 deliberately — changing a citation year is the author's call, not a fix. Detail in `private_notes/peer_review_fable5_triage_2026-08-02.md` (item 8).
9. **CSO GNI\* for 2025 is now published** (PxStat NA001, updated 2026-07-02, €333,971m). §4.2 and Appendix A say the IV2 ratio models run 2018–2024 because 2025 GNI\* was unpublished, which is true **as a statement about the data freeze** and is a snapshot fact, not a standing one. No correction is owed; extending the window is a post-submission option that would move IV2 coverage (79/104 at the confirmatory cell) and every downstream count. Detail in the same triage file (item 9).
10. **Artifact terminology after the final fix pass.** The `pre-registered` → `pre-specified` sweep now covers the shipped outputs as well as the thesis: `three_spec_power.md` (title + provenance line), `three_spec_primary.md` (legend), `three_spec_robustness.md` (R18 bullet + legend) and `three_spec_multiplicity.md` (confirmatory-cell bullet) were regenerated, and only those 6 preamble/legend lines changed (every CSV byte-identical). **Deliberately left as written:** `outputs/ie/three_spec_change_log.md` lines 186 and 208 (a hand-written human-gate-3 record, and both occurrences are historical prose about what the spec said at the time); `scripts/report_power_framing.py` line 61, which quotes the spec heading "Pre-registered interpretation rules" verbatim; `scripts/collect_dpc_census.py` lines 17/87 and `tests/test_dpc_census.py` line 111, internal comments about the DECISION_SPLITS pre-commitment that reach no reader-facing artifact; and PROCESS_LOG / older specs, which entry 63.4 already ruled are records.
11. **Three presentation calls, all author's.** (a) Whether the reference list becomes sectioned so a visible "Legislation" heading is possible — a one-line change that implies sectioning the whole currently-flat alphabetical list. (b) Whether to name the replication repository by URL in Appendix B once `sarahnovotny/dpc-enforcement-discretion` is flipped post-submission. (c) Whether `ART65_CORRECTED` and its sibling symbols should be renamed — they read arithmetically while the construct is procedural; a mechanical rename deferred because it ripples through shipped note pointers, fail-loud messages and five tests, and the definition-site comment now carries the meaning.

12. **RESOLVED 2026-08-02 (entry 64 session).** The MemPalace recovery queue was **replayed in full** at that session's open: all 9 drawers filed into wing `asds_thesis` (decisions ×5, sources ×2, problems ×2) plus the diary entry, with `mempalace_checkpoint` returning 9 added / **0 duplicates** / 0 errors — confirming none of the batch had landed before the crash. Read-back verified by ID and by semantic search. **A process restart was the whole fix**, as the queue file's own diagnosis predicted: `mempalace_status` now reports 116,821 drawers, sqlite integrity OK, no divergence block, and vector search live rather than the `bm25_only_via_sqlite` fallback. The escalation path (`repair --mode from-sqlite --archive-existing`) was not needed and not run. Queue file stamped REPLAYED so it cannot run twice. **Two things still pending:** (a) the session-transcript mine, still outstanding from the last three sessions; (b) drawers for the `thesis_review2_final_fix` session and for entry 64 itself — the queue covered only `thesis_peer_review_20260802`, so the palace is one-and-a-bit sessions behind the PROCESS_LOG. *Original text follows for the record:* MemPalace session-close writes did NOT land — recovery queue reopened at `private_notes/mempalace_recovery_2026-08-02.md` (git-ignored). The MCP server closed the connection on every `mempalace_checkpoint` call (9-item batch, retry after reconnect, and a single-item batch alike — size is not the cause). CLI `mempalace repair` was run and `repair-status` now reports divergence 0; `mempalace status` reports **116,821 drawers, up from 116,766 at session open, so nothing was lost**. The MCP server process still holds the pre-repair index (its own reports say 236 missing, vector reads disabled, search falling back to BM25) and needs a restart before writes will work. The recovery file carries all 9 drawers plus the diary entry ready to replay, and the escalation path if a restart is not enough (`mempalace repair --mode from-sqlite --archive-existing`, deliberately not run unprompted because it re-embeds ~116k drawers; never re-mine from source files, which would drop MCP-added drawers and diary entries). Also pending: the session-transcript mine.

---

## Previous HANDOFF header (2026-08-05, session `thesis_whats_left_20260803`) — retained for context

**Author:** Sarah Novotny (assisted by Claude Code; PROCESS_LOG entries 68–71)
**Last action:** A pre-deadline inventory, then four entries of work. Two carried items closed (the censored-duration objection answered in §4.2; IV6 documented as collected-but-never-joined). Four author rulings taken. A prose pass that cut body colons 35 → 18 and re-paragraphed the document 104 → 131 paragraphs. The consolidated GDPR archived, which immediately found two wording errors in the thesis, both now fixed.
**Next action at that close:** continue the read at §6, then §7, then the appendices; §1–§5 had been read and worked.
**State at that close:** body 10,758 / abstract 322; 501 tests; registry 163 rows, 0 hard mismatches; `main` then ahead of origin by more than a dozen commits.

## Previous HANDOFF header (2026-08-02, session `thesis_repo_prep_20260802`) — retained for context

**Date:** 2026-08-02
**Last action:** Make-public prep executed end-to-end (entry 62): full sensitive-content scan (clean), data-licence audit of all 11 sources (verified terms URLs), FOI PII redaction (address/mobile/gmail out of the tracked PDF + markdown, verified against text-layer extraction), LICENSE (3-tier) + CITATION.cff (ORCID 0009-0007-3178-4847) + README public block (license / data availability / citation / contact / AI-assistance disclosure), portability sweep (venv + `ASDS_thesis/` prefix out of README/REPRODUCE/DATA_SOURCES/script docstrings), and `scripts/build_public_snapshot.py` (dry-run verified: 264 copied / 54 excluded / PII needle check 0 hits). Decisions on record: dedicated snapshot repo `sarahnovotny/dpc-enforcement-discretion`; prep now, flip only after submission; panels ship pending TCD Library confirmation; all process docs ship.
**Next action:** Trims (§4 2,509 / §2 1,788; body ledger 306) + PDF re-export — unchanged critical path. Then, post-submission: the Public-release runbook below.
**Resume command:**
```sh
source ~/Github/python3.12-venv/bin/activate && cd ~/Github/research/ASDS_thesis
```

**Newest (2026-08-02, session `thesis_repo_prep_20260802` — PUBLIC-RELEASE PREP; PROCESS_LOG entry 62):** The repository is now flip-ready without having flipped anything. Scans: zero credential patterns in tracked files and across all git history; ~50 space-bearing filenames ruled as-captured evidence artifacts (no renames — accept-quoting-cost, since manifests and the registry pin those paths). The data-licence audit (subagent, all URLs fetch-verified 2026-08-02) reclassified the Enforcement Tracker as **CC BY-NC-SA 4.0** (shippable with attribution + ShareAlike note — supersedes DATA_SOURCES' "cite but don't redistribute" line), confirmed Orbis raws unpublishable on public evidence (TCD/IReL agreement non-public), found no licence on LobbyFacts, and cleared everything else with attribution. PII: the FOI request PDF and markdown letter carried home address + personal mobile + gmail; both redacted in place (PyMuPDF true redaction, text-layer verified; originals remain in private history only), collector User-Agent contact strings swapped gmail → TCD. The snapshot excludes 54 files (24 Orbis raw/entity-level, 13 LobbyFacts HTML, 17 CRO filing PDFs) — every one re-derivable via documented collectors or institutional access; 19/20 test files run clean in the snapshot (`test_assemble_bigtech_panel.py` needs the excluded Orbis tidy). Open flag for Sarah: the thesis text itself contains no AI-use declaration while the shipped PROCESS_LOG documents the workflow — check TCD/module rules before submission.

**Next actions (Day-1 next session):**
1. **Trims** — body 10,306/10,000 (ledger 306; §4 2,509 vs 2,300 and §2 1,788 are the targets) and abstract 310 vs 200–300 (`python scripts/thesis_wordcount.py draft/thesis.md`).
2. **PDF re-export** before any circulation (2026-06-22 exports stale against entries 53–62).
3. **Send the TCD Library Orbis email** (draft at `private_notes/tcd_library_orbis_email_2026-08-02.md`) — answer gates whether the panels ship with or without the Orbis-derived columns.
4. **AI-use declaration check** — TCD/module rules vs the thesis text's silence (the public repo discloses the workflow; the dissertation currently doesn't).
5. **Carried:** the 3 undeliverable EDPB register files (consider notifying the secretariat); `main` push state after this session's commit.

---

## Public-release runbook (staged 2026-08-02 — execute post-submission)

Everything below is manual and deliberately NOT automated. The snapshot builder only builds a tree.

**Status 2026-08-05: steps 2–5 executed.** Snapshot built (278/60, canary green, needles 0), committed as `faf315e` ("PROCESS_LOG entries 1–72"), and `sarahnovotny/dpc-enforcement-discretion` created **private** with `main` pushed. Remaining for flip day: step 1's preconditions (submission + TCD Library reply), step 4's `date-released` in CITATION.cff, step 6 (the flip), step 7 (post-flip verification). If the archive changes before the flip, rebuild into a fresh tree with the builder and push the refreshed snapshot over `main` — the snapshot repo has no history worth preserving until it is public.

1. **Preconditions.** Dissertation submitted (deadline 2026-08-10). TCD Library reply in hand: if the Orbis-derived panel columns are not cleared, add `data/ie/processed/*.csv` + `data/eu/processed/*.csv` exclusion patterns to `scripts/build_public_snapshot.py` (or strip the columns) before building.
2. **Build:** `python scripts/build_public_snapshot.py` (default target `~/Github/dpc-enforcement-discretion`). Expect: **279 copied / 61 excluded** (as of the 2026-08-05 entry-73 tree: CLAUDE.md author-excluded, PDF-build scripts added) (verified by a full scratch build 2026-08-05 after the Orbis-tree restructure and the verification-re-pull exclusions, entry 72; the builder now also runs an Orbis canary — any xlsx, or any undeclared orbis-named data path, aborts the build; the copied count grows as later sessions track new files — adjust per step 1) and "PII needle check: … 0 hits". Any ABORT is a real failure — do not override. Cross-check on record (2026-08-05): every file path cited in `draft/thesis.md` resolves to a tracked file that ships in the snapshot; the one directory citation touching excluded content (`data/ie/orbis/2026-07-02_bigtech_batch46/`, Appendix A) ships its README, which documents the excluded Orbis raws by name.
3. **Review** `SNAPSHOT_MANIFEST.md` in the target: exclusions list + keep-notes are the reviewer-facing record.
4. **Set** `date-released` in the target's `CITATION.cff` (that day's date).
5. **Repo (private first):** in the target dir: `git init -b main && git add -A && git commit` (message: "Public release snapshot — built from the private archive, PROCESS_LOG entries 1–63"; `git add -A` is safe here — fresh isolated tree). Then `gh repo create sarahnovotny/dpc-enforcement-discretion --private --source . --push`.
6. **Flip (the one-way step):** `gh repo edit sarahnovotny/dpc-enforcement-discretion --visibility public --accept-visibility-change-consequences`.
7. **Post-flip verification:** open the repo URL logged-out/private-window (README renders, LICENSE shown, "Cite this repository" button present); `git clone` into a temp dir and confirm; click through README links (LICENSE, DATA_SOURCES, REPRODUCE, manifests). Known caveat to leave as-is: `tests/test_assemble_bigtech_panel.py` requires the excluded Orbis tidy — documented in the README data-availability section.
8. **Afterward:** record the public URL + license summary in the next HANDOFF; the private `research` repo remains the hash-authoritative archive (commit hashes cited in PROCESS_LOG/CLAUDE.md resolve only there).

---

## Previous HANDOFF header (2026-07-30, session `thesis_edit_20260728`) — retained for context

**Date:** 2026-07-30
**Last action:** Voice-pass confirmed COMPLETE (13/13) and the ledger corrected across HANDOFF/PROCESS_LOG/CLAUDE.md (`234d4a2`); before that, the full-document editing pass, abstract through §7 (Sarah editing, Claude suggesting inline; committed `526b390` mid-session): sentence-structure and plain-language sweep across every section, terminology fully normalized (conjunct → half; did-not-fire; binds hardest; scores divergent), a §5.1 Amazon home-fine sentence added (€746M, CNPD 2021), the §7 reform paragraph completed across all three discretion forms, registry re-synced twice (144 rows, 0 mismatches, new row 144), and the legal landing-pages evidence-freeze archive built (23 files, 24.9 MB, tracked manifest) — closing the entry-58.2 archival limitation, fiscal extensions included.
**Next action:** Trims — body 10,306/10,000 (ledger 306; §4 at 2,509 vs 2,300 and §2 at 1,788 are the targets) and abstract 310 vs its 200–300 budget. Voice-pass COMPLETE (13/13 — confirmed by Sarah 2026-07-30; all markers flipped in `526b390`: the editing pass was the voice-pass). Then PDF re-export.
**Resume command:**
```sh
source ~/Github/python3.12-venv/bin/activate && cd ~/Github/research/ASDS_thesis
```

**Newest (2026-07-28/29, session `thesis_edit_20260728` — FULL EDITING PASS + ARCHIVAL; PROCESS_LOG entry 61):** The whole body got its first structural editing pass with Sarah applying every thesis edit by hand: colon/semicolon chains unwound section by section, garden paths and danglers repaired (the §4.2 decision/judgement-call collision, the §4.3 truncated confirmatory-cell disclosure restored, the §6.2 stale "operative form"), duplicated phrasings de-cloned across sections (the four-station stability-diagnostic thread now varies by site; "has no business" reduced to a §4.3→§5.4 promise-payoff pair), and the abstract simplified to 310 words with the Abstract marked voice-passed (1/13). Substantive additions: the §5.1 Amazon home-regulator sentence (the four contrast firms' zeros are jurisdictional, not clean records), §4.1's ladder coinage ("first two rungs of a pre-registered robustness ladder (R1–R22; Appendix D)"), §4.3's 80%-level convention sentence, and §7's reform asymmetry completed across substantive/procedural/strategic discretion. Registry: two dated re-sync passes (2026-07-28 zero-change appendix sweep; 2026-07-29 batch of 43 row rewordings + case fixes), new row 144 (Amazon €746M), checker at 0 mismatches. Archival: `data/ie/legal_pages_archive_2026-07-29/` (git-ignored) + tracked manifest — OIC *Ms X*, EDPB UBD 01/2023 landing + decision PDF, COM(2024) 357 landing + full-text, both Schrems judgment pages (EUR-Lex JS-challenge captured via browser; ECLIs verified in-page), and all 16 fiscal per-edition PDFs. Supervisor-email item DROPPED (Sarah, 2026-07-29 — no further mail planned). **Word state: body 10,306/10,000 (ledger 306), abstract 310.**

**Next actions (Day-1 next session):**
1. **Trims** — body 10,306/10,000 (ledger 306; §4 2,509 vs 2,300 budget and §2 1,788 are the targets; today's §7 triad +28 and §4 apparatus +19 were deliberate spends) and abstract 310 vs 200–300 (`python scripts/thesis_wordcount.py draft/thesis.md` for authoritative counts). Pair insertions with cuts.
2. **Voice-pass — DONE (13/13).** All markers `voice-passed` in `526b390`; Sarah confirmed 2026-07-30 that the section-by-section editing pass was the voice-pass. Registry rider satisfied (checker at 0 mismatches post-pass). *[Corrected 2026-07-30: the close-out originally recorded 1/13.]*
3. **Carried:** PDF re-export before any circulation (2026-06-22 exports stale against entries 53–61); `draft submission/` untracked decision; the 3 undeliverable register files (consider notifying the EDPB secretariat).

---

## Previous HANDOFF header (2026-07-28, session `thesis_polish_20260728`) — retained for context

**Newest (2026-07-28, session `thesis_polish_20260728` — CENSUS AMENDMENT + §6.3 APPLIED; PROCESS_LOG entry 60):** The entry-59 handoff's gated pair was decided by Sarah and executed end-to-end. (60.1) `EDPBI:IE:OSS:D:2023:701` (Meta no-violation, 2023-03-29) ruled unit-consistent and added to the census — 28 rows (19 fine / 4 adverse non-fine / 5 no_violation); new row cited to the register-published decision PDF (verbatim operative quote from the archive's OCR); panels regenerated with exactly one changed row each (meta-2023 `dv1_all` 4 → 5; adoption basis 3); `dv1_all` feeds no estimated model, so every inferential number, the zero-share pins (90/104, 92/104), and the whole results grid are untouched; census/Extension-E test pins updated, **399/399 green**. (60.2) Apple 2024:1140 date corrected 2024-02-29 → 2024-02-28 per the decision letterhead; source swapped from AR2024 (off-by-one documented). (60.3) Microsoft 2025:1659 register "dismissal_of_the_case" vs census `no_violation` documented as a label mapping (the AR2025 quote is itself a s.113(2)(a) dismissal); row now register-corroborated. (60.4) §6.3 replaced with the approved 44-word closed form ("…The one decision the census had missed, a Meta exoneration from March 2023, is now a census row."); body pins updated (§4 28-rows/five-exonerations/all-24-cross-border, §5 28/24/five, Table 5.1 Meta no-violation 1 → 2, Appendix A, Appendix B + one-sentence amendment disclosure); registry rows 1/2/5/15/19/72/73/83/141 re-pinned, tallies recomputed live. Staleness sweep: REPRODUCE §17.1 (validator output re-verified verbatim), `test_bigtech_dv.py` docstring, `draft/outline.md`; drafts file marked APPLIED/historical. **Word state: body 10,271/10,000 (ledger 271), abstract 348.**

**Next action (Day-1 next session):** *[historical list — item 3 (archival) completed 2026-07-29 (entry 61); item 4 (supervisor email) dropped by Sarah 2026-07-29; item 5's commit done as `7a59300`; items 1/2/6 carried into the new header above.]*
1. **Trims** — body 10,271/10,000 (ledger 271; growth in §4 and §2, §6.3 +14) and abstract 348 vs 200–300 (`python scripts/thesis_wordcount.py draft/thesis.md` for authoritative counts). Voice-pass territory; pair insertions with cuts.
2. **Voice-pass, section by section** (0/13). Rider: if the pass rewords numbered claims, re-run the registry quote-sync before the close-out cited-numbers review (entry 58.7 limitation).
3. **Remaining archival (small):** copies of the newly cited legal/official landing pages — OIC *Ms X*, EDPB UBD 01/2023, EUR-Lex COM(2024) 357, CURIA Schrems (entry 58.2 limitation).
4. **Supervisor email re-verification** (carried; the letter should now cover Draft 2, the references close, the register-claim supersession, and the census amendment).
5. **Git state:** this session's changes uncommitted at close-out time — census CSV + CENSUS_README + validator comment + 2 test files + 3 panel CSVs + PROCESS_LOG + REPRODUCE + outline + thesis.md + thesis_numbers.md + HANDOFF + CLAUDE.md. Commit (explicit paths, never `git add -A`), then push — `main` is ahead of origin from before.
6. **Carried:** PDF re-export before any circulation (2026-06-22 exports stale against entries 53–60); `draft submission/` untracked decision; the 3 undeliverable register files (consider notifying the EDPB secretariat). MemPalace recovery queue CLOSED 2026-07-28 (repair + directory mine done, wing 2,500 → 3,397; `mempalace_recovery.md` deleted).

---

## Previous HANDOFF header (2026-07-27 later, session `thesis_edpb-evidence-freeze`) — retained for context

**Newest (2026-07-27, session `thesis_edpb-evidence-freeze` — REGISTER CLAIM SUPERSEDED; PROCESS_LOG entry 59):** The archival pull HANDOFF asked for (freeze the 30 "corrupted at source" register files) found there is nothing corrupt to freeze. EDPB's server truncates non-gzip fetches at 64-KiB boundaries; fetched correctly, 487 of 490 IE-LSA register entries arrive complete and verified, and the register has grown (427 → 490 entries, IE rows now through 2025 — the publication backlog cleared, newly corroborating AR2025-only census rows). Three entries remain undeliverable from two networks; their content was recovered anyway (BD-page copy, truncation salvage, DPC decisions database — the hand-recovered file proved our truncation was an exact byte-prefix of the intact original). The special-outcome set is 13, not 11, and **every controller is now identified**: Airbnb Ireland UC ×6, Microsoft ×2, Apple ×2, X Corp, Meta, Ryanair. Archive at `data/ie/edpb_archive_2026-07-27/` (kept out of git with its 145 MB tarball, per decision this date; tracked manifest snapshot at `data/ie/edpb_archive_manifest_2026-07-27.md`). `CENSUS_README.md`'s register-gaps block is revised in place. **Two decisions wait:** (1) `EDPBI:IE:OSS:D:2023:701`, a Meta no-violation complaint decision of 2023-03-29, is a candidate census miss (unit-consistent with existing rows; `dv1_all` 27 → 28 if added; adverse DV1 and all fine numbers unchanged); (2) which §6.3 replacement variant to apply — drafts, word counts, and the row-141 registry text are in `private_notes/edpb_register_revision_drafts_2026-07-27.md`. Two small reconciliations noted there too (Microsoft 2025-02-20 outcome label; Apple 2024-02-28 vs -29 date).

**Next action (Day-1 next session):** *[historical list — item 1 completed 2026-07-28 (entry 60: Meta row ADDED, Variant-A length applied in closed form, both reconciliations done); items 2–7 carried into the new header above.]*
1. **Meta-row census decision, then §6.3.** Decide whether 2023:701 enters the census (`dv1_all` only). Then pick §6.3 Variant A (41 words, +13 net) or B (26 words, −2 net), apply it with the `thesis_numbers.md` row-141 replacement, and reconcile the two label/date discrepancies. All materials in `private_notes/edpb_register_revision_drafts_2026-07-27.md`.
2. **Trims** — body 10,257/10,000 (ledger 257; growth in §4 and §2); abstract over budget (~344–348 vs 200–300; re-run `python scripts/thesis_wordcount.py draft/thesis.md` for the authoritative counts).
3. **Voice-pass, section by section** (0/13). Rider: if the pass rewords numbered claims, re-run the registry quote-sync before the close-out cited-numbers review (entry 58.7 limitation).
4. **Remaining archival (small):** copies of the newly cited legal/official landing pages — OIC *Ms X*, EDPB UBD 01/2023, EUR-Lex COM(2024) 357, CURIA Schrems (entry 58.2 limitation). The EDPB register/BD portion of the old archival item is DONE (entry 59).
5. **Supervisor email re-verification** (carried; the letter should now cover Draft 2, the references close, and the register-claim supersession).
6. **Git state:** close-out commit this date covers the shared docs + census README + manifest snapshot + `.gitignore`; `main` ahead of origin — push when ready. Draft-file changes from the refs session (`draft/thesis.md`, `draft/references.md`, `draft/thesis_numbers.md`, `references.md`) were left uncommitted for Sarah's own commit.
7. **Carried:** PDF re-export before any circulation (2026-06-22 exports stale against entries 53–59); `draft submission/` untracked decision; if the 3 undeliverable register files matter for the record, consider notifying the EDPB secretariat (EDPBI IDs + URLs in the manifest).

---

## Previous HANDOFF header (2026-07-27 earlier, session `thesis_refs-appendices-review`) — retained for context

**Newest (2026-07-27, session `thesis_refs-appendices-review` — REFERENCES CLOSED; PROCESS_LOG entry 58):** Three parallel verification sweeps (citation two-way cross-check, appendix numbers vs pipeline artifacts, terminology/cross-reference staleness) surfaced and fixed: the Appendix E→D pointer error, the App C "reproduces" overclaim, the phantom DV2_draft "descriptive table", Table E.1's wrong entry-40 date (2026-06-16 → 2026-06-19), the census "one-to-one" ETid wording, and R20's overbroad one-liner. Citation gates all closed with per-decision approvals: *Ms X* (OIC entry), Schrems promoted to formal cites (one CJEU entry, ECLIs from CURIA), EDPB Urgent Binding Decision 01/2023 (separate entry), Commission second GDPR-application report (COM(2024) 357 final), the fiscal-dependence claim moved into §1 with a visible citation (DoF Fiscal Monitors + Revenue CT papers; abstract denominator corrected to "Exchequer tax revenue"), SST2006 + KS2012 promoted after Sarah's read (score-WCB and PPML-on-€ anchors — accuracy, not social proof), and Black 2001 spot-checked directly by Sarah. **Zero open reference items remain.** Policy set: no verification stamps in the thesis — the verification record lives in `draft/references.md` (and the master). Style: numerals+% throughout (percentage-point units kept); App A's per-firm paragraph unwound plain; App D's record paragraphs exempt; R8's "suppressed" glossed; ", not p < 0.05" added to App D's convention statement. The pin registry (143 rows) had 52 rows' quoted wording re-synced to the current body — values/artifacts untouched, and the unlocatable-quote audit came back empty (no silently dropped claims). Working protocol adopted after a twice-struck incident (stale parallel-editor buffers silently reverting disk writes; a subagent was wrongly blamed first): Sarah announces saves, Claude re-reads before editing, Sarah reloads after Claude writes.

**Next action (Day-1 next session):** *[historical list — item 3's EDPB register/BD portion completed the same day (entry 59); the legal-landing-pages portion, and items 1/2/4/5, are carried into the new header above.]*
1. **Trims** — body 10,257/10,000 (§4 and §2 carry the post-review growth) and abstract 348 vs its 200–300 budget. Voice-pass territory; pair insertions with cuts.
2. **Voice-pass, section by section** (0/13; all markers restored and `drafted`). Rider: if the pass rewords numbered claims, re-run the registry quote-sync before the close-out cited-numbers review (entry 58.7 limitation).
3. **Evidence-freeze archival — largely DONE by Sarah in parallel this session:** EDPB archive pulled 2026-07-27 (gitignored `data/ie/edpb_archive_2026-07-27/` + committed manifest `data/ie/edpb_archive_manifest_2026-07-27.md`, 218 lines; CENSUS_README register-gaps block extended to match). **Residual:** the manifest does not mention Urgent Binding Decision 01/2023 (cited only today) — verify coverage of the newly cited legal/official pages (OIC *Ms X*, EDPB UBD 01/2023, EUR-Lex COM(2024) 357, CURIA Schrems; entry 58.2 limitation) and add any misses to the same archive.
4. **Supervisor email re-verification** (carried; draft's numbers superseded three times now) — the letter should also cover Draft 2 + the completed references pass.
5. **Carried:** PDF re-export before any circulation (2026-06-22 exports stale against entries 53–58); `draft submission/` untracked decision.

---

## Previous HANDOFF header (2026-07-22, session `draft review QA`) — retained for context

**Newest (2026-07-21/22, session `draft review QA` — FIRST REVIEW PASS THROUGH CONCLUSION; commit `3cc65b4`; main ahead of origin by 3):** Sarah's first full review pass of the Draft-2 body, run as documented-record Q&A (each passage explained from repo artifacts before any edit) plus a plain-language sweep. Sentence structure simplified across abstract + §1–§7: colon/semicolon chains unwound, em dashes out of body prose, verbless list clauses given verbs. Substantive restructures: §2.1 (standard-telling hedge; triage-imperfection clause — H2 verdict read from the capacity coefficient, not the footprint gradient; single deeper complication); §2.3's third-signature paragraph re-derived from theory instead of project history; "the DPC scholarship" reframed as the argument over the DPC (the cited works are not DPC-specific scholarship); divergent-label history removed from §5 (final-grid facts only). Terminology normalized: **gross/grossest** capture family, **salience**, **stamped**, **tracks**, **worldwide turnover** (Art. 83 term). Editing damage caught and repaired (duplicated §6.3 closer, lost five-zeros antecedent, cohort-shortfall payoff clause, abstract fragment). All `thesis_numbers.md` pins preserved verbatim; the six candidate-cite / verify-on-cite markers deliberately retained. **Not yet reviewed: References + Appendices A–E.** New follow-up surfaced: §6.3's "EDPB register corrupted at source" claim rests on the live register — the 30 corrupted files (8 of the 11 special-outcome IE entries) are archived nowhere (repo and surviving scratchpads checked 2026-07-22); a small archival pull with a dated manifest under `data/ie/` would freeze that evidence before submission.

**Next action (Day-1 next session):**
1. **References + Appendices review pass** — same treatment as the body. While there, spot-check appendix cross-references against renamed body phrasings (operative form, written protocol, gross family).
2. **Word-count guard re-run + trim** — Draft 2 closed at 9,996/10,000 with 4 words of headroom; this session's edits ignored the count on instruction. Run the guard; pair any overage with cuts.
3. **Citation gates (submission blockers):** (a) candidate reads — Santos Silva & Tenreyro 2006, Kline & Santos 2012 (markers in §4.1 + §5.2); (b) verify-on-cite — Schrems I/II ECLIs (§2.1, §6.2) and the 2024 Commission GDPR-application report (§6.2); (c) the master `references.md` DOI checkbox below (carried).
4. **Voice-pass status flags — open question:** every section still carries `<!-- status: drafted -->`. Decide whether this joint review pass flips them, or whether the solo voice read the gate describes comes first.
5. **Push to origin** — `git push origin main` (ahead 3: `ec24525`, `ac5d8b7`, `3cc65b4`).
6. **Carried:** supervisor-email number re-verification before sending; PDF re-export before any circulation (2026-06-22 exports now stale against entries 53–57 + this pass); `draft submission/` untracked decision.

---

## Previous HANDOFF header (2026-07-08, entry 57) — retained for context

**Newest (2026-07-08, entry 57 — DRAFT 2 WRITTEN; 399/399 pytest):** the **full thesis exists as one continuous 10,000-word document** — `draft/thesis.md` (title, abstract 266w, §1 Introduction 1,169 / §2 Theory 1,737 / §3 Background 595 / §4 Design&Data 2,368 / §5 Results 2,045 / §6 Discussion 1,706 / §7 Conclusion 376 = body 9,996/10,000; compiled 28-entry references; appendices A–E outside the count) — built on branch `thesis/full-draft` per spec `docs/superpowers/specs/2026-07-08-thesis-full-draft-design.md` + plan, 13-task subagent-driven build with per-task reviews and a whole-branch final review (READY after an 8-item fix round). Incorporates the supervisor's 2026-05-25 feedback (`private_notes/supervisor_feedback_2026-5-25.pdf`): continuous structure, voice engineering (`draft/voice_reference.md`), stakes-first introduction, plain-language hypotheses, causal-inference threats in prose. Module rules on record: **10,000 words excl. bibliography/appendices; deadline 2026-08-10; journal-standards assessment.** Every numeric claim in the body maps to a pipeline artifact via `draft/thesis_numbers.md` (141 rows). Draft-1 chapters demoted to protocol documentation (supersession headers). **NOTHING IS VOICE-PASSED YET:** every section carries `<!-- status: drafted -->`; the per-section gate (Sarah rewrites/edits, then flips to `voice-passed`) is the remaining work between here and submission. Only 4 words of body headroom — voice-pass insertions need paired cuts (`python scripts/thesis_wordcount.py draft/thesis.md` to check).

**Next action (Day-1 next session):** *[historical list — item 1's first full body pass completed 2026-07-21/22 (session `draft review QA`); References/Appendices remain; item 5 closed 2026-07-21; items 2–4 carried into the new header above.]*
1. **Sarah's voice-pass, section by section** (any order; Results §5 and Introduction §1 are the highest-leverage). Known voice-pass items are listed in the session ledger's Minor roll-up (`.superpowers/sdd/progress.md`, gitignored): §6 "under-resourced" conditionalization, abstract's two compressions (late-designation asterisk; placebo phrasing), percent-style drift in §5, optional §3 single-post-DMA-year caveat.
2. **Candidate references** — Sarah reads before they can be cited: Santos Silva & Tenreyro 2006 (PPML anchor) + Kline & Santos 2012 (score WCB) — links in `draft/references.md` "Candidates" block. Plus the Black 2001 manual spot-check (AustLII blocked automated fetch).
3. **Supervisor email re-verification** (unchanged from previous HANDOFF; `private_notes/supervisor_email_draft_2026-07-06.md` carries entry-53 numbers, superseded twice — re-verify against `outputs/ie/three_spec_change_log.md` + `three_spec_power.md` before sending; the letter should now also mention Draft 2).
4. **PDF export** deferred until circulation (draft-submission PDFs from 2026-06-22 are triply stale now).
5. **MemPalace repair — DONE 2026-07-21** (session `thesis_next-actions`). Palace integrity restored; all `mempalace_recovery.md` items closed and the file deleted: five session-transcript mines (via directory mine, 184 files → `claude_imports`; this version's CLI cannot mine single files), entry 54–57 drawers (via full-repo projects mine → `asds_thesis` wing, verified by search), review-fixes diary written. Side effect on record: the repo mine filed ~58k drawers into `asds_thesis` (includes data files; one file skipped at the 50k-chunk cap) — prune/compress later if that proves noisy.

---

## Previous HANDOFF header (2026-07-07, entries 54–56) — retained for context
**Newest (2026-07-07, entries 54–56 — REVIEW-MAJOR-FIXES BATCH MERGED; 396/396 pytest):** the full fixes batch closing every open adversarial-review Major (1,2,3-residuals,4,6,7,8,9,10,11,12) + 12 Moderate riders is **merged to main `6bfebd2`** (37 commits + final-review fixes; spec `docs/superpowers/specs/2026-07-06-review-major-fixes-design.md`, decisions D1–D7 + 4 census encoding decisions pre-registered with Sarah; whole-branch final review READY-TO-MERGE after one recorded-deviation fix). **PUSH TO ORIGIN PENDING** (permission-gated — run `git push origin main`). Data layer: verified 27-decision DPC census (`data/ie/dpc_decisions/dpc_decisions_census.csv` + CENSUS_README, G2 clear — every fine tracker-matched; 8 non-fine decisions found; DV1 unit ratified: 4 adverse enter DV1 (xcorp-2022, microsoft-2023, apple-2024, microsoft-2025), 4 no-violation → `dv1_all` dual encoding); Snap/Alibaba register-verified zeros (iv2 11→13 firms); LinkedIn 477441 CRO gap-fill (17 PDFs purchased+committed; 7 years merged into microsoft iv1/iv3; calendar-2023 structural gap documented); control ctl1 15/32; lobbying client-field channel (amazon 2/8/10) + CRO recall audit; DV2_draft observed-€0 + midpoint convention; ctl3 symmetric. Estimation: WCB integrity guards, verdict taxonomy v2, rungs R10–R22, hygiene batch. **CP2 headline results (`outputs/ie/three_spec_change_log.md`): NO divergent cells remain** (both former divergent → "uninformative | ci not invertible (fe)"); confirmatory dv1×iv2 pooled-A coef 0.0063, p 0.51 — **H1 verdict "underpowered null" rule-certified** (per-SD rate-ratio CI 0.8789–3.2345 vs pre-registered [0.80,1.25]; `outputs/ie/three_spec_power.md`); **trend rule NOT triggered** (loglik gaps 1.99%/4.88% vs 1% bar — ctl2 retains content beyond a year trend); **R18 home-LSA placebo estimable: dv2_home×iv2 p_webb 0.0585** — IE footprint "predicts" other regulators' fines ⇒ common-size-confound discipline on all pooled footprint/lobbying readings; lobbying pooled cells crossed below .05 (exploratory, family 60) while firm-FE collapsed to 0.84; FE retention 4→5 (dv1; apple joins), 4 (dv2); **Meta load-bearing** (exclude-Meta dv2-FE not_estimable — a reportable finding); H3 descoped (entry 54); ladder reconciled incl. 3 documented deviations (entry 55 + 56.3); Ch A gains a 13-item post-batch limitations block (§7); Mantelero removed as misattributed (→ Galligan/Hawkins/Black own-synthesis).

**Next action (Day-1 next session):** *[historical list — items 1 and 2 closed 2026-07-08: main pushed with the Draft-2 merge; the results chapter became `draft/thesis.md` §5 and its drafting riders were absorbed into Draft 2 (Mod 26 died with Ch B's prose; Ch A §7 → §6.3; M-4 family sizes stated in §5/Appendix D; Art-66 explanation in §6.2) — EXCEPT M-3/M-5 (companion preamble inference-of-record line + power-table SD note), which still ride with the next driver regeneration. Items 3–6 carried into the new header above.]*
1. **Push main to origin** (`git push origin main`) — merge is local-only (classifier-gated).
2. **Results chapter — the gate is OPEN** (HANDOFF's former gate items: Majors 1, 2, 11, 12 all closed; R10 + LinkedIn gap-fill done). Draft against `outputs/ie/three_spec_change_log.md` (the old→new record), `three_spec_primary.md`/`three_spec_power.md`, PROCESS_LOG entries 54–56, and Ch A §7's limitations block. Drafting-session riders: Mod 26 (Ch B §2–§4 staleness pass — the peer review's cited-numbers table is the worklist); Ch A "§7" placement/relabel decision; family-size phrasing harmonization (M-4); companion preamble inference-of-record line + power-table SD note (M-3/M-5, ride with next driver regeneration); Art-66 discussion footnote (flag in `draft/outline.md` Discussion + CENSUS_README).
3. **Supervisor email — numbers now superseded twice.** The draft (`private_notes/supervisor_email_draft_2026-07-06.md`) carries entry-53 numbers; CP2 changed them again (lobbying FE p 0.19 → 0.84; both divergent cells dissolved into CI-non-invertibility; underpowered-null now rule-certified with the [0.80,1.25] region; the placebo finding is new and belongs in the letter). **Re-verify every number against the change log + power.md before sending** (decoupled per D1 — Sarah's schedule).
4. **Post-session:** transcript mines in `mempalace_recovery.md` (five pending incl. this session) + replay the entry 54–56 palace drawers (MemPalace MCP was disconnected during this session; recovery file carries the filing calls). Then delete the file.
5. **Working-tree items (carried from 2026-07-06):** (a) untracked `draft submission/` (4 exported PDFs, 2026-06-22) — commit, gitignore, or leave; (b) those PDFs are now doubly stale (sources changed entries 53–56) — re-export before any circulation; (c) `mempalace_recovery.md` (gitignored) — delete after the five pending mines + entry 54–56 drawer replays.
6. **Cosmetic backlog** (ship-as-is, documented in the final review + ledger): 13-URLs-corpus-checked bulk-refetch option pre-submission; wcb "nan" rendering (prior); toy_panel iv2_gdp; T5 label fragility; T2 fillna repetition; T14 within-region sentence wording if it ever fires.

**Done this session (2026-07-06/07, `thesis_review-fixes`):** brainstorm (D1–D7) → spec+plan → 16-task subagent-driven build (per-task reviews with fix rounds; 2 CP2 integration catches — basis-aware ctl3 join, None-CI verdict) → CP1/CP2 checkpoints (all invariants green; cell-by-cell change log) → G1 (CRO purchase, Sarah), G2 (census clear), G3 (change-log review, Sarah) → whole-branch final review (fable; 1 Important fixed: Romano–Wolf substitution recorded as third documented deviation) → merged `6bfebd2`, branch deleted, 396/396 on merged result. Six read-only research fan-outs (census ×3 + CORE + ctl1 + citations) all controller-verified.

**Resume command:**
```sh
source ~/Github/python3.12-venv/bin/activate && cd ~/Github/research/ASDS_thesis && git status && cat HANDOFF.md | less
```

---

## What this project is

> **Historical snapshot (2026-07-07, entries 54–56), retained for orientation.** The project description below is still accurate. The Blockers / Open questions / Next actions that follow it were written before the draft existed and are all settled — each is annotated in place. The live picture is the tables at the top of this file.

- **Research question:** Does Big Tech's economic footprint in Ireland predict the intensity of GDPR enforcement actions against those firms by the Irish Data Protection Commission?
- **Scope:** 13 EU-designated firms (DMA gatekeepers + DSA-only VLOPs), 2018–2025, firm × year unit. Ireland-only primary analysis; EU-27 enforcement landscape preserved as Chapter 1 backdrop.
- **Comparison cohort (locked 2026-05-04, fully verified 2026-05-18):** 4 IE-domiciled private-commercial controllers — Bank of Ireland Group plc (`IE593672`, IE-parent), Centric Health under Primary Slainte Limited (`IE616838`, IE-parent), VIEC Holdings under Newco Emera (`FR879579852`, FR-parent), Vodafone Ireland under Vodafone Group plc (`GB01833679`, UK-parent). 2 IE-parent / 2 foreign-parent.
- **Hypotheses:** H1 suppression (β_footprint < 0); H2 capacity-binding conditional null (joint signature β_footprint ≈ 0 ∧ β_capacity > 0). H3 (concentrated-scrutiny carry-over) is **descoped to the EU-27 backdrop chapter** (PROCESS_LOG entry 54; no firm-level test).
- **Estimation:** Three specs side-by-side (pooled, firm-FE + year-FE, RE) with PPML primary + wild-cluster bootstrap inference. **Spec A** (footprint + Ctl5 only) for total-effect H1; **Spec B** (Ctl5 + Ctl1 + Ctl2, as executed — the "Ctl2 + Ctl3" formulation carried from the Draft-1 chapters was stale, entry 57) for direct-effect H2 conditional-null; the A−B gap is a coefficient-stability diagnostic (mediation/bound language withdrawn, entry 53.5; decomposed A+ctl1/A+ctl2 reruns = R15). DV1 unit = concluded DPC decision, census-reconciled (entries 53/56; dual `dv1_all` encoding); confirmatory cell dv1×iv2 pooled-A (D4) with the [0.80,1.25] per-SD rate-ratio equivalence region. EDPB Article 65 robustness DV (DV2_draft). **IV2 reported with dual denominator** — modified GNI\* primary, headline IE GDP robustness — per PROCESS_LOG entry 36.
- **Current stage:** Thesis Draft 1 written (2026-05-20, entry 35) and revised post-discussion (2026-05-22, entries 36–39). Control-cohort panel built and verified (32 × 24, 7 pytest green pre-edit, 0 cohort_only mismatches). **DPC FOI refused 2026-06-16 (entry 40)** → DV layer pivoted to public-data reconstruction (DV4 descriptive, DV3 inquiry-duration, DV2_draft Article-65-bounded). **Big Tech panel Phase A built (entry 42) and its three data gaps closed (entry 43):** the full pipeline (collector → classification → CSO → lobbying → DV → assembler) runs green, `bigtech_panel.csv` = 104 × 34 with iv1/iv3/wedge (Orbis 46-entity census) and iv4/iv5 (lobbying.ie) all populated. **Stage 14 complete (entries 44–45)**, **tidy-up triple complete (entries 46–48)**, **ctl batch complete (entry 49)**, the **three-spec analysis built and run (entry 50, 2026-07-05; merged `c847bac`)**, **DV2 rescaled to EUR millions (entry 51; merged `09da474`)**, and the **H2 companion table built and run (entry 52, 2026-07-06; merged `0753cb6`)**. **Adversarial review + quick wins (entry 53, 2026-07-06):** full peer review filed (12 Major / 16 Moderate / 8 Minor); DV1 unit corrected (ETid-875 out, ETid-2484 split — meta-2021 dv1=1, meta-2024 dv1=3); R8 p suppressed; CI/verdict labelling; all outputs regenerated (REPRODUCE §16.2); 153/153 tests at entry 53. **Review-major-fixes batch (entries 54–56, 2026-07-06/07): merged to main `6bfebd2`** — every open review Major closed, census-reconciled DV1, guarded inference, R1–R22 ladder, power framing, 13-item limitations block; **396/396 tests**; REPRODUCE Stage 17. **Draft 2 written (2026-07-08, entry 57): the full thesis as one continuous document — `draft/thesis.md`, body 9,996/10,000 words, 399/399 tests.** Then: references + appendices review pass (entry 58), EDPB evidence-freeze archive (entry 59), census amendment + §6.3 closed (entry 60), full-document editing pass with the voice-pass completed 13/13 (entry 61), public-release prep (entry 62), and the **external-review remediation batch (entry 63, 2026-08-02, branch `thesis/review2-fixes`, not merged)** — Romano–Wolf run, R18 CIs, rungs R23/R24, grid **192 rows**, ladder **R1–R24**, `pre-registered` → `pre-specified`, references to 46 entries, style pass; **449/449 tests**; body **10,989**/10,000, abstract 310. Critical path is now **Sarah's word-count ruling + per-section re-read**, then candidates, then PDF re-export, then merge + push (see the header list at the top of this file, which governs). Deadline 2026-08-10.
- **Pointers:**
    - Proposal: [`proposals/Dissertation_Proposal_IE_Pivot_Novotny_25377750.md`](proposals/Dissertation_Proposal_IE_Pivot_Novotny_25377750.md)
    - Design spec (Draft 1): [`docs/superpowers/specs/2026-05-20-thesis-draft-1-design.md`](docs/superpowers/specs/2026-05-20-thesis-draft-1-design.md) — carries post-Draft-1 supersessions header pointing to PROCESS_LOG entries 36–39
    - Draft 1 chapters (revised 2026-05-22):
        - [`draft/01_research_design.md`](draft/01_research_design.md) — Chapter A, 5 sections
        - [`draft/02_data_and_protocol.md`](draft/02_data_and_protocol.md) — Chapter B, 6 sections
        - [`draft/references.md`](draft/references.md) — Draft-1-scoped verified reference list
        - [`draft/outline.md`](draft/outline.md) — full-thesis structure + Ch A / B detail, for supervisor handoff (added 2026-05-22 `8e802d1`)
    - Decision log: [`PROCESS_LOG.md`](PROCESS_LOG.md) — entries 27 (IE pivot), 28 (DPC-LSA + cohort rule), 29 (H2 cascade), 30 (cohort lock), 31 (control-cohort panel built), 32 (Orbis re-pull verification + IE616838 SUPERSEDES), 33 (FOI Article 60 item 6 sent), 34 (Centric gap-fill), 35 (Draft 1 written), **36 (dual IV2 denominator), 37 (FOI coverage reframe), 38 (Ch B §4 reframe), 39 (citation pass), 40 (FOI refused → public-data reconstruction; supersedes 37's FOI framing)**
    - Master references: [`references.md`](references.md) — fully verified as of 2026-07-27 (entry 58.2), extended and re-verified 2026-08-02 (entry 63.7); agrees with `draft/references.md` and the thesis's **47-entry** list, plus a tracked "Candidates — OPEN" block of **7 candidate entries** (6 scholarly, 1 soft-law; entries 2/3/4 each pair two works, so 7 decisions over 10 sources — see the entry-63 correction block)
    - Cohort lookup: [`data/ie/manual/cohort_orbis_ids.csv`](data/ie/manual/cohort_orbis_ids.csv)
    - Cohort Orbis financial export (read-only): [`data/ie/orbis/2026-05-04_cohort_pull/cohort_subsidiaries.csv`](data/ie/orbis/2026-05-04_cohort_pull/cohort_subsidiaries.csv)
    - Centric isolated gap-fill: [`data/ie/orbis/2026-05-19_centric_gapfill/`](data/ie/orbis/2026-05-19_centric_gapfill/)
    - Verified entity sets: [`data/ie/orbis/2026-05-18_verification_repull/controls/`](data/ie/orbis/2026-05-18_verification_repull/controls/)
    - Control-cohort panel: [`data/ie/processed/control_cohort_panel.csv`](data/ie/processed/control_cohort_panel.csv)
    - Reproducibility: [`REPRODUCE.md`](REPRODUCE.md) Part 4.4
    - Big Tech panel lookup: [`data/eu/orbis/bigtech_eu_subsidiaries.csv`](data/eu/orbis/bigtech_eu_subsidiaries.csv) — April 2026 baseline, 37 IE entities across 13 parents; read-only as historical comparison point in the new build
    - **Big Tech panel spec + plan (ACTIVE, 2026-06-19, entry 41):** [`docs/superpowers/specs/2026-06-19-bigtech-panel-design.md`](docs/superpowers/specs/2026-06-19-bigtech-panel-design.md) + [`docs/superpowers/plans/2026-06-19-bigtech-panel.md`](docs/superpowers/plans/2026-06-19-bigtech-panel.md) — three-track footprint + wedge; Orbis backbone pulled, Phase A build pending. **Supersedes** the 2026-05-20 big-tech spec/plan (two-track, never executed; retained as history).
    - **Big Tech Orbis pull (SOURCE OF RECORD, 2026-07-02, entry 43):** [`data/ie/orbis/2026-07-02_bigtech_batch46/`](data/ie/orbis/2026-07-02_bigtech_batch46/) — 46-entity `bigtech_ie_batch46_2026-07-02.xlsx` + README (Alphabet recovery, LinkedIn-gone finding, LU-SARL exclusions). Supersedes the 27-entity [`data/ie/orbis/2026-06-19_bigtech_backbone27/`](data/ie/orbis/2026-06-19_bigtech_backbone27/) backbone (retained as history).
    - **Lobbying.ie IV4/IV5 (re-pulled 2026-07-03, entry 47; supersedes the 2026-07-02 pull for microsoft-2025):** [`data/ie/lobbying_ie/lobbying_bigtech.csv`](data/ie/lobbying_ie/lobbying_bigtech.csv) + **[`data/ie/lobbying_ie/lobbying_controls.csv`](data/ie/lobbying_ie/lobbying_controls.csv)** + `returns_raw/<firm>.json` + `pull_manifest.json`; collector `scripts/collect_lobbying_ie.py` (standalone `api.lobbying.ie` pull, pagination-corrected + fail-loud shortfall guard). REPRODUCE.md Stage 13.3.
    - **Tidy-up triple spec + plan (2026-07-03, entries 46–48):** [`docs/superpowers/specs/2026-07-03-tidyup-dv2split-lobbying-apple-design.md`](docs/superpowers/specs/2026-07-03-tidyup-dv2split-lobbying-apple-design.md) + plan; Apple robustness outputs [`outputs/ie/apple_c1_dedup_robustness.md`](outputs/ie/apple_c1_dedup_robustness.md) (+ `.csv`). REPRODUCE.md §14.5.
    - **Three-spec analysis (2026-07-04/05, entry 50):** spec [`docs/superpowers/specs/2026-07-04-three-spec-analysis-design.md`](docs/superpowers/specs/2026-07-04-three-spec-analysis-design.md) (4 pre-registered decisions + all amendments) + plan [`docs/superpowers/plans/2026-07-04-three-spec-analysis.md`](docs/superpowers/plans/2026-07-04-three-spec-analysis.md); module `scripts/ie_three_spec.py` + driver `scripts/run_three_spec_analysis.py`; results [`outputs/ie/three_spec_primary.md`](outputs/ie/three_spec_primary.md) / [`outputs/ie/three_spec_robustness.md`](outputs/ie/three_spec_robustness.md) / [`outputs/ie/three_spec_results.csv`](outputs/ie/three_spec_results.csv); REPRODUCE.md Stage 16 (venv gains `wildboottest==0.3.2`; seed 20260704).
    - **H2 companion table (2026-07-06, entry 52):** spec [`docs/superpowers/specs/2026-07-06-h2-companion-table-design.md`](docs/superpowers/specs/2026-07-06-h2-companion-table-design.md) (2 pre-registered decisions + the 32→34 amendment) + plan [`docs/superpowers/plans/2026-07-06-h2-companion-table.md`](docs/superpowers/plans/2026-07-06-h2-companion-table.md); outputs [`outputs/ie/three_spec_h2_companion.md`](outputs/ie/three_spec_h2_companion.md) / [`outputs/ie/three_spec_h2_companion.csv`](outputs/ie/three_spec_h2_companion.csv) (38 rows post-batch — 34 + R13/R15 variant-B cells, entry 56; `run_id` 1:1 join); REPRODUCE.md §16.1 + Stage 17.
    - Supervisor brief: `private_notes/supervisor_email_draft_2026-05-22.md` (gitignored) — **sent 2026-05-22; historical record** (predates the FOI refusal)
    - FOI letter (sent 2026-05-18): [`data/ie/dpc_foi/foi_request_letter_2026-05-04.md`](data/ie/dpc_foi/foi_request_letter_2026-05-04.md) — as-sent PDF: `data/ie/dpc_foi/FOI Request Thesis 20260518.pdf`; **refusal (FOI-2026-28, 2026-06-16): `data/ie/dpc_foi/Sarah Novotny FOI-28-2026-OOS.pdf`**
    - Methodological findings (gitignored): `private_notes/methodological_findings_2026-05-11.md`
    - Peer reviews (gitignored): `private_notes/peer_review_claude_2026-05-03.md` + `peer_review_claude_2026-05-04.md`
    - Web-source archive: `data/web_artifacts/` — Centric Health About Us + DPC Inquiry Update (substantively important — reveals incident date Dec 2019 + DV3 ≈ 37 months + Primacare 2016 acquisition context)

---

## Blockers

- **DPC FOI — RESOLVED (refused).** Received 2026-06-16 (Our Ref FOI-2026-28): refused in full on the jurisdictional ground that the DPC is outside the FOI Act 2014 except for general-administration records (Schedule 1, Part 1(f)). No appeal (statutory exclusion, OIC-settled). No longer a blocker; the DV layer is reconstructed from public sources per PROCESS_LOG entry 40. The refusal PDF is in `data/ie/dpc_foi/`.
- **Stakeholder alignment — CLOSED (entry 61.4, 2026-07-29).** Supervisor brief sent 2026-05-22 (covered the design through entry 39; predates the FOI refusal). Sarah has since ruled that **no further supervisor mail is planned**, so the "tell him about the FOI refusal + DV-layer revision" item is dropped rather than carried. The 4 provisional Ch A §5/§6 leans and the 2 supervisor-input items below are therefore author decisions, not pending correspondence.
- **Big Tech panel entity-continuity — RESOLVED (entry 43).** The authenticated Orbis pull recovered Alphabet's operating entity (Google Ireland `IE368047`), expanded the census to 46 entities, confirmed LinkedIn `IE477441` gone and Snap/Alibaba zero, and saved a reusable named Orbis view. Lobbying IV4/IV5 collected from the public `api.lobbying.ie` API. No Orbis blocker remains for the Big Tech panel. **Residual:** control-panel EUR reconciliation (blocks the imputed euro-split + control IV2_gdp) and the Apple C1-dedup robustness pass are scripted follow-ups, not blockers.
---

## Open questions

### Pending supervisor input

- [x] **Title revision — SETTLED.** `draft/thesis.md` carries "Inside the One-Stop-Shop: Big Tech's Irish Footprint and DPC Enforcement Discretion" as the final title. Original: **Title revision** — "Inside the One-Stop-Shop: Big Tech's Irish Footprint and DPC Enforcement Discretion" is the working title.
- [x] **DPA discretion construct primary — SETTLED as procedural.** §2 reads "I treat procedural discretion as the theoretically primary form because the DPC exercises it with the least outside constraint." Original: **DPA discretion construct primary** — procedural is the spec default; supervisor may prefer substantive or strategic as Chapter 2 lead.

### Pending Sarah's decision

- [x] **Cohort case-control sampling on the DV** (peer-review Major #2, 2026-05-04) — **RESOLVED 2026-07-04 (entry 50.1a):** both samples with split roles — headline results on Big-Tech-only; one labelled combined-sample sensitivity (R6) with the selection caveat stamped in the outputs. Decided before any estimate was seen.
- [x] **Divergence-handling protocol for the "convergence-in-sign" rule** (peer-review Major #3, 2026-05-04) — **RESOLVED 2026-07-04 (entry 50.1b):** option (a) pre-registered — 80% wild-cluster-bootstrap CI-overlap rule → "uninformative". Now operating: it classified dv1×iv5 "uninformative" and dv2×iv2 "divergent" in the first run.
- [x] **Cohort rule (b) — SETTLED: N = 4 accepted.** The thesis reports a four-firm cohort throughout. Original: **Activate cohort rule (b) zero-fine controls?** Cohort N = 4 below the original 8–10 target. Rule (b) supplementation requires Orbis IE-entity-turnover data. Draft 1 current lean (Ch A §5(d)): accept N = 4. Supervisor input on (a) above may shift the calculus.
- [x] **BOI Leopardstown CLG — RESOLVED IN EFFECT, no explicit closing record found.** `IE087370` appears nowhere in the scripts or data, and Appendix A's per-firm rule states that Bank of Ireland enters through the `IE593672` consolidated series, which makes entity-level inclusion moot. The Appendix A rule is the operative disclosure; the "footnote in Ch B §3" named below refers to a Draft-1 chapter since superseded. Original: **BOI Leopardstown CLG inclusion in IV1 / IV3.** `IE087370` is a Company Limited by Guarantee (non-commercial); Draft 1 current lean (Ch A §5(c)): exclude with footnote in Ch B §3.
- [x] **Big Tech panel parent-resolution + Orbis pull** — RESOLVED 2026-06-19 (entry 41), entity-recovery completed 2026-07-02 (entry 43). Backbone expanded to 46 IE entities (`data/ie/orbis/2026-07-02_bigtech_batch46/`, now source of record). Alphabet operating entity recovered; **LinkedIn `IE477441` confirmed gone** (not recoverable in this Orbis edition — closed); Snap/Alibaba confirmed zero; 7 Apple/Microsoft entities remain dissolved (immaterial — AOI C1 absorbs Apple activity).
- [x] **Verify remaining master `references.md` DOIs** (task #3, opened 2026-05-22) — **RESOLVED**: the five carried entries were Crossref/OpenLibrary-verified 2026-07-08; the last unstamped four (Chen & Roth, Cohn et al., MacKinnon & Webb, Wooldridge) plus six new legal/official entries verified 2026-07-27 (PROCESS_LOG entry 58.2); Black 2001 spot-checked directly by Sarah 2026-07-27. All three reference files agree; zero open verification items. *(Original text below retained for context.)* Five DOIs / URLs not in Draft 1 scope were not verified in the citation pass: Dal Bó 2006 (`10.1093/oxrep/grj013`), Culpepper 2011 (Cambridge URL), Culpepper & Reinke 2014 (`10.1177/0032329214547342`), Dür / Marshall / Bernhagen 2019 (Michigan URL), Culpepper & Thelen 2020 (`10.1177/0010414019852687`), Lee & Liang 2025 (SSRN URL). The Cohn fix surfaced one constructed-from-memory DOI in the master file; others may share the problem.

### Pending verification

- [x] **Mantelero (2017) typology attribution — RESOLVED 2026-07-07 (entry 56 / T16):** verified misattributed (the paper is about CoE Big Data Guidelines, no discretion typology); removed as orphaned; typology now presented as the dissertation's own synthesis drawing on Galligan (1990), Hawkins (2002), Black (2001) — all verified real.
- [x] **Emera ↔ VIEC acquisition date — RESOLVED IN EFFECT, no explicit closing record found.** The relationship is carried in the code as a GUO mapping (`FR879579852`, no public consolidated financial statements), and Appendix A states VIEC enters through the `IE651489` all-IE consolidated series, so a mid-window GUO change does not move IV1 or IV3 as computed. The date itself was never confirmed on the record. Nothing reported depends on it. Original: **Emera ↔ VIEC acquisition date.** Confirm via Emera's press releases / corporate news. Affects entity-continuity record (whether mid-window GUO change).

---

## Next actions

> **The header's numbered list at the top of this file governs.** The list below is the original May/June dependency plan, kept for its DONE annotations and its record of what was sequenced against what. Items still marked open here are legacy unless the header repeats them.

Ordered by dependency. Day-1 = first hour of next session.

### Day-1 (immediate)

1. **Supervisor brief — sent 2026-05-22 (historical; no action).** Covered the design through entry 39. The FOI refusal (entry 40) post-dates it and has not been communicated — fold into the next supervisor contact (see Blockers → Stakeholder alignment).
2. **DPC FOI — resolved (refused 2026-06-16, entry 40).** No further action; DV layer reconstructed from public sources. Refusal PDF saved in `data/ie/dpc_foi/`.
3. **Stale-branch decision.** The `thesis/control-cohort-panel` branch (tip `be3222b`, behind main after the `f643eec` merge) is a history marker only. Delete or retain — defer until a session has a reason to touch branches.

### Week 1 — Big Tech panel build + verifications

4. **Execute Big Tech panel plan** — **DONE** (entry 42 Phase A + entry 43 entity-recovery/lobbying). `bigtech_panel.csv` fully populated (iv1/iv3/wedge/iv4/iv5), 39/39 green. Remaining scripted follow-ups: control-panel EUR reconciliation, Apple C1-dedup, control lobbying (see header Next actions 1–3).
5. **Verify remaining master `references.md` DOIs** (task #3): use Crossref REST API with polite UA per the citation-pass method in entry 39; flag any further constructed-from-memory DOIs. New rule (auto-memory `feedback_verify_urls`): never construct DOIs or archive URLs from memory.
6. **Optional cohort gap-fill via CRO** for the 13 light-touch entities. ~€260 budget per proposal §Risks. Decision deferred per Centric finding B6.
7. ~~Mantelero (2017) typology verification~~ — **DONE 2026-07-07** (misattribution confirmed + fixed, entry 56).

### Non-Orbis collections

8. **lobbying.ie IV4/IV5 — DONE for all 17 firms** (entry 43 Big Tech; entry 47 controls + pagination fix + full re-pull, 2026-07-03). No remaining lobbying collection.
9. **CSO IE GNI\* + headline GDP — DONE** (Phase A, `scripts/collect_cso_macro.py`, PxStat NA001). Sector employment not yet needed.
10. **EDPB Article 65 binding decisions** cross-reference with Enforcement Tracker for IE-LSA cases; populate Ctl6 + DV2_draft per firm-year decision. (DV2_draft corpus built in Phase A; broader cross-check pending.)

### Week 2

11. **Stage-14 combined panel join** — row-concatenate `control_cohort_panel.csv` (32) + `bigtech_panel.csv` (104) into `combined_panel.csv` (136), and join DV1 / DV2 from the Enforcement Tracker via the alias map (cohort + Big Tech in the same pass per spec §10).
12. **DV1/DV2/DV3 reconstruction from the DPC decisions database** (dataprotection.ie/en/dpc-guidance/decisions) + EDPB OSS/Article 65 documents: cross-check Enforcement Tracker counts/fines, extract inquiry-commencement + decision dates for DV3 (inquiry-duration), populate DV2_draft for the Article 65 subset. `scripts/collect_ie_noyb_edpb.py` (noyb/EDPB) now feeds this primary reconstruction, not a fallback.

### Week 3 onward

13. **Three-spec analysis — DONE** (entry 50, 2026-07-05; branch `thesis/three-spec-analysis` at `76fd24a`). Spec A/B × pooled/FE/RE ran with PPML + score-WCB; robustness R1–R9 including IV2_gdp (R3) and the DV2_draft/DV4 descriptives; results in `outputs/ie/three_spec_*`. See header Next actions 1–3 for the follow-ons (merge, DV2 rescale, H2 companion table).

---

## Recently closed (for context, not action)

- [x] **2026-07-04 `thesis tidy up` session (continued) — ctl batch (PROCESS_LOG entry 49; branch `thesis/ctl-batch`; 85/85 pytest).** (49.1) ctl2 DPC budget+headcount 8/8 years, curated cited corpus from the DPC's own annual reports (`data/ie/dpc_capacity/`); review caught + fixed a fallback-premise error (AR2024/25 do state funding figures); gross vs net-of-AiA basis wrinkle documented. (49.2) ctl3 per-decision Article-60 flags, 15/15 cited (`decision_oss_flags.csv`) — all cross-border, so ctl3 is constant 1.0 within Big Tech (contrast-only). (49.3) ctl1 re-based to public filings (97/104; `data/ie/guo_public/` + ECB USD/CNY year-end FX; SUPERSEDES the spec §8 Orbis-GUO claim). Panels regenerated; REPRODUCE Stage 15; Spec A + Spec B both runnable.

- [x] **2026-07-03 `thesis tidy up` session — tidy-up triple (PROCESS_LOG entries 46–48; branch `thesis/tidyup-triple`, subagent-driven, per-task + whole-branch reviews, 70/70 pytest).** (46) ETid-1543 €390M split into IN-18-5-5 Facebook €210M + IN-18-5-7 Instagram €180M via committed `DECISION_SPLITS` in `bigtech_dv.py`; DV3 corpus 19→20 decisions (Instagram row primary-sourced against the DPC announcement + EDPB BD 4/2022 PDF); meta-2023 dv1=4, dv3_proc_days 1,448.5 — resolves entry 45's DV2 flag. (47) lobbying.ie re-pulled for all 17 firms; controls resolved live (BOI Group plc / VIEC Ltd / Vodafone Ireland filers, Centric non-registrant) → `lobbying_controls.csv`, control iv4/iv5 32/32; **critical inherited pagination bug fixed** (`currentPage` 1-indexed; >100-return registrants were truncated — microsoft-2025 iv4 4→12 / iv5 8→21 supersedes entry 43; vodafone_ie 2022–25 recovered); fail-loud Total==fetched guard + 3 regression tests. (48) Apple C1-dedup: ex-AOI IV1 **unobservable** (AOI is the only Apple IE entity with Orbis turnover) — Apple iv2 is consolidated-scope-only, flag in Ch B; euro-split populated 66/104 (Adaptation-2 closed). Panels regenerated (136 × 37); REPRODUCE.md §13.3/§14.5 + `tabulate` dep; staleness sweep + CLAUDE.md session history updated.

- [x] **2026-07-03 `thesis_state-review-next-phase` session — DV3 (inquiry duration) reconstructed; the last unbuilt DV layer (PROCESS_LOG entry 45, commit `a41a075`).** Curated cited corpus `data/ie/dpc_decisions/dv3_inquiry_durations.csv` (19 decisions; every date carries a source URL + verbatim quote; all verified against primary DPC/EDPB sources 2026-07-03 — four research subagents fanned out, controller verified each date). `scripts/collect_dv3_durations.py` (per-decision durations, firm-year mean rollup, ±21d tracker cross-check, `apply_dv3` projection) → `dv3_proc_days` on 11/13 firm-years in `combined_panel.csv` (136 × 37). Decision date = adopted date (not tracker announcement). NaN by design: `boi`-2022 (no commencement disclosed), `vodafone_ie`-2021 (criminal prosecution, not a s.110 inquiry). 56/56 pytest. Notable: LinkedIn inquiry 2,255 days (~6.2 yr); €1.2B transfers inquiry stayed by High Court ~9 mo (raw duration overstates active time). Surfaced a DV2 question (€390M = combined FB €210M + IG €180M). Design-first (spec written before code); logged as PROCESS_LOG entry 45.
- [x] **2026-07-02 `thesis_state-review-next-phase` session — Stage 14: control panel reconciled to EUR + combined 136-row panel (PROCESS_LOG entry 44, commit `296d8e0`).** `assemble_ie_control_panel.py` reads control turnover from a fresh Orbis EUR re-pull (`data/ie/orbis/2026-07-02_controls_eur/`), keeps employees from the manual pull, converts the sole Orbis-unavailable value (Centric FY2018) at the ECB year-end rate (`collect_ecb_rates.py`), sets `iv1_ccy='EUR'`, computes IV2 + `iv2_gdp` vs CSO → `control_cohort_panel.csv` (32 × 25). `build_combined_panel.py` row-concats control (32) + Big Tech (104) → `combined_panel.csv`. Downstream ripple (entry 44.3): Big Tech `imputation_benchmark` re-based to EUR 1505.42→1327.12 (no IV/DV value changes; SUPERSEDES entry 42.3's th-USD benchmark).
- [x] **2026-07-02 `thesis_state-review-next-phase` session — Phase A's three data gaps closed (PROCESS_LOG entry 43).** Authenticated Orbis pull (debug-Chrome CDP + Playwright from repo scripts) + standalone lobbying.ie pull. Orbis census 27→46 entities (Alphabet IV1 recovered NaN→€98.2bn via Google Ireland `IE368047`; Microsoft/Meta/Amazon/Booking gains; LinkedIn `IE477441` confirmed gone; Snap/Alibaba zero; per-year employees re-exported; named Orbis view saved); `SUPPLEMENTARY_PARENT_MAP` + EUR-preference added to `collect_bigtech_orbis.py`; `data/ie/orbis/2026-07-02_bigtech_batch46/` now source of record. Lobbying IV4/IV5 populated via a rewritten standalone `collect_lobbying_ie.py` against the **public `api.lobbying.ie`** API (June "not scriptable" note had hit the wrong host) — 8 filers + 5 confirmed non-registrants (observed 0). Panel regenerated (iv4/iv5 104/104, iv3 67/104, wedge 66/104); 39/39 pytest. Ran `research-decision-log` (entry 43 + MemPalace mirror; SUPERSEDES entry 42's lobbying-deferral, Alphabet 0/8 gap, and Apple iv2>1.0 claim — iv2 maxes 0.85) and `research-check-staleness` (CLAUDE.md session history, REPRODUCE.md Stage 13 added + line-609 refined, collector docstring; specs/plans preserved as historical). REPRODUCE.md Stage 13 documents the full Big Tech pipeline.

- [x] **2026-06-19 `thesis progress 19June` session — DPC FOI refusal incorporated; DV layer pivoted to public-data reconstruction (PROCESS_LOG entry 40).** FOI refused in full 2026-06-16 (FOI-2026-28) on the jurisdictional ground that the DPC is outside the FOI Act 2014 except for general-administration records (Schedule 1, Part 1(f); OIC precedent *Ms X and DPC*). Decided with Sarah (AskUserQuestion): accept without appeal; DV4 dropped to descriptive; DV3 redefined to inquiry-commencement → decision (public endpoints) + complaint→decision overlay where disclosed; DV2_draft bounded to the public Article 65 corpus. Ran `research-decision-log` (entry 40 filed + mirrored to MemPalace, SUPERSEDES entries 28/33/37 + the 2026-07-13 B-fallback hard-lock) and `research-check-staleness` (swept Ch A, Ch B, outline, CLAUDE.md, DATA_SOURCES.md, REPRODUCE.md, assemble_ie_control_panel.py clean of FOI-pending/path-critical/hard-lock language; specs/plans/PROCESS_LOG prior entries preserved as historical). Reframed the refusal itself as a substantive discussion-chapter finding on one-stop-shop accountability. Critical path is now the Big Tech panel build (Orbis session).

- [x] **2026-05-22 `big tech panel` session — Big Tech panel spec + plan brainstormed and committed (`2a5062f`).** Used `superpowers:brainstorming` to scope four open methodology decisions (seed strategy: 5 parent-BvD-first + 4 IE-anchor + 4 CRO-name-search; build scope: full parallel to cohort end-state; entity continuity: end-2025 snapshot + per-firm restructuring footnotes; financial pull: fresh all 13 — uniform `standalone_sum_ie` IV rule). Wrote spec `docs/superpowers/specs/2026-05-20-big-tech-panel-design.md` (10 sections; mirrors cohort spec structure) and plan `docs/superpowers/plans/2026-05-20-big-tech-panel.md` (10 tasks, two-track architecture, Microsoft canary first, TDD with synthetic Orbis-format .xlsx fixtures). Surfaced one factual correction: Sarah noted that Orbis Exports' "14 days" is the *download retention window*, not generation lag — collapses the build calendar from "2 weeks queue + assemble" to "one afternoon + same-day assemble." Surfaced one substantive observation (no spec change): the April 2026 baseline records X Corp's GUO as `X.AI LLC US412448293L`, which is Musk's AI company — either a post-acquisition Orbis restructure or a baseline quirk; the IE-anchor seed `IE503351` sidesteps either reading. Execution mode chosen: Subagent-Driven; kick-off deferred to a later session. Spec + plan committed alongside `draft/outline.md` (`8e802d1`).

- [x] **2026-05-22 `thesis_draft-final` session — full-thesis outline + supervisor-handoff email package (commit `8e802d1`, pushed).**
    - `draft/outline.md` written: top-level full-thesis structure (front matter → introduction → literature review → EU-27 backdrop → Chapter A → Chapter B → results → discussion → limitations → further work → conclusion → references → appendices) with section-by-section scope notes, typical word-count percentages, and a `*Standard practice:*` rationale line per chapter; the existing detailed Ch A / Ch B section-by-section outline sits underneath as the second half of the file. Root-level sidecar copy `outline with standards.md` added per Sarah's preference.
    - Supervisor email draft written to `private_notes/supervisor_email_draft_2026-05-22.md` (gitignored). Covers pivot summary, revised-proposal pointer + Draft 1 file list, the 4 provisional methodology leans with provisional-direction context (cohort inferential inclusion §5a, divergence-handling §5b, cohort N=4 §5d, BOI Leopardstown CLG §5c), the 2 supervisor-input questions (title, DPA discretion construct), FOI time-sensitive item + B-fallback hard-lock 2026-07-13, `PROCESS_LOG` pointer, red-team status paragraph (4 of 5 majors addressed in Draft 1 — H2 framing, capacity-as-mediator Spec A/B, EDPB Article 65 + DV2_draft, cohort case-control documented; the divergence-handling rule remains in the open list), repository read order, calendly link for follow-up call, and an AI-usage notice as a postscript after the sign-off.
    - Commit `8e802d1` shipped + pushed to `origin/main`.
    - Email is copy-paste-ready for supervisor Thomas; attaches the four key files (outline + Ch A + Ch B + proposal) as a single zip.

- [x] **2026-05-22 thesis-draft-discussion session — Draft 1 revisions + citation pass + staleness sweep + PROCESS_LOG entries 36–39 + HANDOFF refresh.**
    - Walked Draft 1 chapter-by-chapter with Sarah; six revision items flagged as she read.
    - Five prose tasks completed: (1) Ch B §4 Big Tech coverage-gap reframed from "zero coverage" to "Coverage discovery vs. coverage existence" — clarifies April pull found 37 IE entities across 13 parents, quick-search is a lossy discovery method; (2) Ch A §4 Hausman cite swapped from C&T 2013 ch. 21 (hallucinated chapter) to "Hausman 1978; Wooldridge 2010, ch. 10"; (3) Ch A §4 EDPB-adjustment claim cited to Binding Decisions 2/2022 / 3/2022 / 4/2022 / 1/2023; (4) Dual IV2 denominator adopted — modified GNI\* primary + headline IE GDP robustness; (5) FOI coverage reframed across Ch B §1 / §2 / §6 — FOI now positioned as primary-source confirmation for DV1 / DV2 / DV3 + Article 60 extension of DV2_draft, not just DV3 (partial) + DV4. One task remains open: task #3, verify remaining master `references.md` DOIs.
    - `draft/references.md` created with verified DOIs / ISBNs and per-section usage table.
    - Cohn / Liu / Wardlaw DOI corrected: `10.1016/j.jfineco.2022.09.002` → `10.1016/j.jfineco.2022.08.004` in `references.md` line 67, `draft/references.md` line 18, and `proposals/Dissertation_Proposal_IE_Pivot_Novotny_25377750.md` line 142. The old DOI resolved via Crossref to a different paper (Gokkaya / Liu / Stulz on M&A staff).
    - PROCESS_LOG entries 36 (dual IV2 denominator), 37 (FOI coverage reframe), 38 (Ch B §4 reframe), 39 (citation pass) appended; each carries explicit SUPERSEDES line naming the Draft 1 framing it withdraws.
    - Staleness sweep updated 5 files: CLAUDE.md (DV / IV section enriched with FOI scope + dual denominator + DV2_draft), `docs/superpowers/specs/2026-05-20-thesis-draft-1-design.md` (post-Draft-1 supersession header), `docs/superpowers/plans/2026-05-20-thesis-draft-1.md` (same), `proposals/Dissertation_Proposal_IE_Pivot_Novotny_25377750.md` (Cohn DOI), `draft/02_data_and_protocol.md` (§4 section heading + Status pointer); HANDOFF deferred to this refresh.
    - Standing rule saved (author-local auto-memory): never construct DOIs / archive_urls / external identifiers from memory; verify each against an authoritative source; do not propagate unverified IDs from existing files.

- [x] **Thesis Draft 1 written (2026-05-20, PROCESS_LOG entry 35).** Skeleton-depth Chapter A (Research Design, 2,568 words, 5 sections) + Chapter B (Data and Analysis Protocol, 3,423 words, 6 sections) in `draft/` at repo root. RQ + H, methodology, data collection, analysis protocol; no intro / conclusion / lit-review / results. Four methodology decisions committed at current leans in Ch A §5 (cohort case-control sampling, divergence-handling rule, BOI CLG inclusion, cohort N = 4 size acceptance), flagged provisional pending supervisor input. Built via superpowers brainstorming → writing-plans → executing-plans; 5-rule editorial validation pass clean. Spec `3a77857`, plan `be3222b`, merge `f643eec`, 13 draft commits.

- [x] **Tidy-up batch committed (`654eb33`, 2026-05-20).** PROCESS_LOG entries 32–34 + REPRODUCE Stage 12 + staleness sweep + HANDOFF refresh; originally on `thesis/control-cohort-panel`, brought onto `main` via the `f643eec` merge during the Draft 1 session.

- [x] **Branch merge: `thesis/control-cohort-panel` → `main` (2026-05-20, commit `f643eec`).** Non-fast-forward merge bringing spec, plan, control-cohort panel artefacts, scripts, and tests onto main alongside the Draft 1 work. `thesis/control-cohort-panel` is now stale (tip `be3222b`, behind main) and a candidate for deletion or retention as a history marker per Day-1 next action #2.

- [x] **Session close-out tidy-up (2026-05-20).** Ran four `research-*` skills end-to-end: decision-log (3 new PROCESS_LOG entries 32–34), check-staleness (sweep after entry-32 SUPERSEDES + Centric-gap-fill state change; added forward pointers in entry 31 + verification README + plan), reproducibility (REPRODUCE.md Stage 12 added covering verification + gap-fill + assembler + paper-to-artifact map + known limitations), project-handoff (prior HANDOFF refresh).

- [x] **Centric Orbis gap-fill collected (2026-05-20, PROCESS_LOG entry 34).** FY2018 captured for `IE473446` Centric Health Primary Care (turnover 27,726,283 th USD; 222 employees) and `IE430319` Primacare (7,883,758 / 72). `IE603980` Soursop confirmed pure-holding (n.a., omitted). Three light-touch entities (`IE722859`, `IE658202`, `IE613193`) confirmed not in Orbis. Panel regenerated: Centric 2018 IV1 = 35,615,634 th USD / IV3 = 305 via `iv_source = gapfill_2026-05-19`. Years 2019–2025 documented as abridged-accounts coverage limitation (not imputed).

- [x] **Control-cohort panel built end-to-end (2026-05-19, PROCESS_LOG entry 31).** `scripts/assemble_ie_control_panel.py` writes `data/ie/processed/control_cohort_panel.csv` (32 rows × 24 cols). 7 pytest tests green; assembler idempotent; read-only on `data/ie/orbis/` (now `data/ie/orbis/2026-05-04_cohort_pull/`). 8-task TDD plan executed via subagent-driven workflow on branch `thesis/control-cohort-panel`; Decision #3 resolution (IVs on per-firm rules; fuller verified set = DV name-match universe only); currencies held as-found (IV1 `th USD`, DV2 `EUR`); DV3 / DV4 FOI-pending; IV2 / IV4 / IV5 pending; `dv_match_basis` + verified-set assertion + ccy assertion added as post-review spec-gap fixes.

- [x] **DPC FOI letter sent (2026-05-18, PROCESS_LOG entry 33).** New records-requested item 6 inserted (Article 60 cooperation-procedure draft-fine revisions); pre-existing Article 65 item renumbered to 7; status DRAFT → SENT; as-sent PDF `data/ie/dpc_foi/FOI Request Thesis 20260518.pdf`. Statutory §13 4-week clock starts 2026-05-18; §14 extension closes 2026-07-13 (B-fallback hard-lock).

- [x] **Independent Orbis re-pull verification (2026-05-18, PROCESS_LOG entry 32).** All 4 control-cohort firms reproduced from authenticated Orbis Europe via Playwright MCP; 4 corp-group `.xlsx` exports + `controls_combined.csv` + `DISCREPANCY_REPORT.md` in `data/ie/orbis/2026-05-18_verification_repull/controls/`. **0 cohort_only mismatches across all 4 firms** (re-pull is a strict superset of the recorded cohort). Two rules locked: `edge_na_dir` kept as controlled (avoids dropping the VIEC anchor); dedupe to unique BvD ID. **SUPERSEDES** the earlier "IE616838 stale / incorrect" claim — recorded GUO ID is valid.

- [x] **PROCESS_LOG entry 29 filed (2026-05-04).** H2 reframed as conditional null with falsifiable joint signature; EDPB Article 65 acknowledged via Ctl6 + DV2_draft; DPC capacity (Ctl2) treated as mediator with paired Spec A / Spec B decomposition; proposal made standalone; Cinelli, Forney & Pearl (2024) added to references for the M-bias framing.

- [x] **PROCESS_LOG entry 30 filed (2026-05-04).** Comparison cohort locked at four firms after categorical exclusions of gov / state-agency / NGO (12 firms), mutual cooperative Slane Credit Union, liquidated / consortium-owned Irish Credit Bureau DAC, entity-fragmented Fastway-IE. VIEC reclassified as foreign-parent (FR GUO Newco Emera).

- [x] **Cohort firm composition fully verified against Orbis per-company corporate-group exports (2026-05-11).** All four cohort firms' canonical IE-entity sets resolved: BOI 6, Centric Health 8, VIEC 10, Vodafone 6. The originally-recorded "VIEC single-entity tree" finding was wrong — VIEC Holdings has 9 IE subsidiaries underneath. Centric Health is a transnational primary-care group (11 DE-domiciled MVZ subsidiaries + 1 NL holding under Primary Slainte's consolidated perimeter).

- [x] **DPC fine recipient resolutions (2026-05-11).** Three patterns documented: Centric Health = Centric Health Primary Care Limited `IE473446` (operating-subsidiary fine); VIEC = VIEC Holdings Limited `IE651489` trading as "Virtue Integrated Care" alias (holding-entity fine under trading-name alias); BOI = Bank of Ireland regulated banking entity `IERC000206`. DPC Enforcement Tracker controller-name labels are colloquial; DPC's published decision document on `dataprotection.ie` is canonical.

- [x] **Per-firm IV1 / IV3 aggregation rules established (2026-05-11).** BOI uses C2 consolidated (drop `IERC000206` duplicate); Centric Health sums U1 / U2 standalones to avoid DE + NL contamination; VIEC uses C1 consolidated (entirely IE-domiciled tree); Vodafone sums U1 / U2 standalones. SUPERSEDES the earlier "always use standalone U1 / U2 sum" rule from finding A7.

- [x] **Methodological findings file extended (2026-05-11).** `private_notes/methodological_findings_2026-05-11.md` gained 7 findings beyond the 2026-05-04 initial set: A2 RESOLVED; A4 CORROBORATED with corporate-group-view-canonical rule; A6 REVISED (Soursop is IE-domiciled at `IE603980`); new A7 (Centric Health transnational structure); new A8 (corporate-group view canonical vs search-step builder); new B5 (DPC tracker name vs CRO legal name pattern, three exemplars); new B6 (Orbis light-touch records, per-firm coverage table); new B7 (Big Tech panel re-pull required, 22-of-37 coverage gap).

- [x] **Centric Health DPC fine timeline + Primacare acquisition context captured (2026-05-11, finding D3).** Centric Health's own published media statement (`centrichealth.ie/health-wellness-blog/dpc-inquiry-update/`, archived 2026-05-11 to `data/web_artifacts/`) reveals: the 2023-01-23 €460k DPC fine was for a **December 2019** ransomware incident at the Primacare GP-practice network (acquired by Centric Health in 2016, mid-IT-integration at time of attack). **DV3 processing time = ~37 months** — a publicly verifiable anchor point for DV3 calibration that doesn't require the FOI. Substantively relevant for the dissertation discussion chapter as a "DPC fining the acquirer for an incident at an acquired-entity's practices" case study.
