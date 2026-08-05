# Design — reference candidates and citation gaps

**Session:** `thesis_reference_additions_20260803`
**Date:** 2026-08-03
**Author:** Sarah Novotny (assisted by Claude Code)
**Branch:** none — work on `main` with explicit-path commits (see §7, "Co-editing")
**Deadline context:** submission 2026-08-10
**Supersedes nothing.** Closes HANDOFF "Session B — reference candidates and citation gaps".

> All `draft/thesis.md` line numbers in this spec are as of 2026-08-03 at commit
> `6d6286d` and will drift once edits land. They are locators for this session,
> not durable pins; the durable pins live in `draft/thesis_numbers.md`.

---

## 1. What this session decides

Seven candidate reference decisions have been queued and unread since 2026-08-02
(`private_notes/reference_candidates_2026-08-02.md`), alongside two reference
gaps and three presentation calls. The standing protocol is that **no scholarly
source enters `draft/thesis.md` until Sarah has read it in full**. This session
does not change that. It stages every decision so the reading is short and
targeted, then integrates whatever survives.

Decisions taken with Sarah at the top of the session:

| Decision | Ruling |
|---|---|
| Read scope | Read candidates **1, 2, 3, 7**. Decline **4, 5, 6** unread, with reasons recorded |
| Gentile & Lynskey framing | A one-clause cite, framed *"an argument the legal literature has also made on doctrinal grounds"* |
| Lee & Liang (candidate 4) | **Hedge §5.4 with no new citation** |
| Also in scope | ECB + LobbyFacts reference entries; Culpepper 2010 vs 2011; reference-list sectioning |
| Out of scope | Appendix B replication-repo URL (gated on the post-submission flip) |
| Execution shape | **Approach A** — two phases: apparatus batch first (no reading), candidates second |
| Culpepper (§1.3) | **2010**, consistent across live apparatus and working documents. Reverses this design's first recommendation; §1.3 gives why the reversal is right on the merits |
| Sectioning (§1.4) | **Flat list stands.** No Legislation heading |
| Hedge variant (§1.5) | **(a)** — "a direction that literature contests" (+7), over (b) at +9 |
| Candidate 2 | **ADOPTED. Sarah's read completed 2026-08-03.** Lakens 2017 in, Wellek 2010 out. The Appendix D disclaimer remains required, since it states a fact about the pipeline rather than about Lakens |

## 2. Two findings that reshaped the queue

Both were established by reading the current body, not by accepting the queue's
framing.

**2.1 The §1 novelty claim already survives candidate 3.** The queue was written
when §1 said the argument "has run on country aggregates and anecdote". §1 now
reads "country aggregates and **public commentary**" (line 34), and §2.1's two
claims are narrow: *"Public argument about DPC enforcement has coalesced into
these two registers without testing either at the firm level"* and *"What
neither side has produced is a firm-level test of whether economic footprint
predicts enforcement"* (line 50). Ruohonen & Hjerppe and Wolff & Atallah pool
across authorities and do not join enforcement to firm-level economic exposure,
so as worded these sentences hold.

Consequence: candidate 3 is a **literature-coverage gap**, not a falsified
claim. It attaches at §2.1 only. The queue's plan to also touch §1 is one
section too many, and §1 is left alone.

**2.2 The queue verified identifiers, not content.** Every "what it says"
paragraph for candidates 1–6 rests on the prior session's background knowledge;
only candidate 7's PDF was fetched and read. The characterizations being adopted
on are therefore exactly what the read-first protocol exists to test. Section 6
of this spec turns each into a falsifiable check.

## 3. Phase 1 — the apparatus batch (no reading required)

References and appendices sit outside the 10,000-word count, so only item 1.5
touches the counted body.

### 1.1 ECB reference entry

**Finding:** the ECB rates were never fetched from the ECB.
`scripts/collect_ecb_rates.py` hits the **Frankfurter API**
(`api.frankfurter.dev`), a third-party service redistributing ECB euro
foreign-exchange reference rates. `DATA_SOURCES.md` carries no ECB row at all.
ECB is cited twice in the thesis, both in Appendix A (Table 4.1 Ctl1 row,
line 368; the currency-basis note, line 379).

**Resolution:** name the ECB as publisher of the data *and* disclose the
retrieval route, following the house precedent already set by the SIPO entry,
which names both `lobbying.ie` and its JSON API:

> **European Central Bank.** *Euro foreign exchange reference rates.*
> `<ECB URL — fetch-verified before writing>`. Year-end USD and CNY rates;
> retrieved via the Frankfurter API (`https://api.frankfurter.dev/`).

Both URLs are fetch-verified before the entry is written. No URL is copied from
another repo file (standing rule: identifiers are never propagated unverified,
including from files already in the repo).

**Coordination:** Session A's brief includes `DATA_SOURCES.md`. If an ECB row is
warranted there, this session **flags rather than edits**, to avoid a two-session
collision on a shared file.

### 1.2 LobbyFacts reference entry

LobbyFacts is cited once, in Appendix A's IV6 row (line 367). It left Table 4.1
in entry 65 but survives in the appendix, so the entry is still owed.

**Open conflict to resolve first:** `DATA_SOURCES.md:74` attributes the database
to **Transparency International EU**; the candidate queue's prose says
**Corporate Europe Observatory / LobbyControl**. These cannot both be right. The
attribution is resolved against the site itself before anything is written.
Entry 62's licence audit found LobbyFacts licence-less, which is noted but does
not affect the citation.

### 1.3 Culpepper 2010 vs 2011 — **RULED: change to 2010**

Sarah's ruling, 2026-08-03. This **reverses** the recommendation first made in
this design (keep 2011 as the field convention). The reversal is correct on the
merits, not merely on authority:

- Crossref `published-print` 2010-11-22; LCCN 2010014153; Sarah's Zotero export
  says 2010.
- **OpenLibrary resolves ISBN 9780521118590 to Cambridge University Press,
  2010, 248pp.** The entry as it stands pairs a 2011 year with an ISBN whose own
  edition record is dated 2010. It is internally inconsistent today, and 2010
  makes it consistent.
- The provenance of the 2011 claim is now identified: the master entry's
  "Publisher:" URL is not the Cambridge book page but a *Perspectives on
  Politics* **book review**, whose title string embeds "New York: Cambridge
  University Press, 2011, 248p." A review citation is the weakest available
  authority for a publication year, and it is what the master file rested on.

**Change scope (ruled).** Live apparatus and working documents change; records
of what was actually delivered do not.

| Action | Files |
|---|---|
| Change 2011 → 2010 | `draft/thesis.md` body cite (§2.2); `draft/thesis.md` reference entry; `references.md` master entry; `draft/outline.md`; `outline with standards.md` |
| Repair while there | The master entry's "Publisher:" link — replace the review URL with the book's own page or DOI (`10.1017/CBO9780511760716`), fetch-verified before writing |
| Annotate, do not rewrite | The `references.md` slide-map row for the April 2026 progress seminar, following the precedent three rows below it, which records Lee & Liang as on-slide "2025" with a since-published note |
| Leave untouched | `PROCESS_LOG.md`, `HANDOFF.md`, `private_notes/`, `docs/superpowers/specs/`, `docs/superpowers/plans/`, `proposals/`, `presentations/`, `scripts/build_eu_seminar_10min_pptx.py` — rewriting these would falsify records of delivered artifacts |
| Needs nothing | `draft/references.md` — carries no Culpepper entry (Draft-1-scoped) |

Word-neutral: the body cite changes four characters.

### 1.4 Reference-list sectioning — **recommend keep flat**

The list is 47 entries, flat alphabetical. A "Legislation" heading is not a
one-line change because the non-scholarly entries do not partition into two
clean classes. They span:

- primary legislation (Regulation (EU) 2016/679; Regulation (EC) No 1049/2001)
- case law (one entry covering Cases C-362/14 and C-311/18)
- regulator decisions (CNPD 2021; DPC; seven EDPB binding decisions; OIC *Ms X*)
- an official report (European Commission 2024, COM(2024) 357 final)
- a statutory register (Standards in Public Office Commission)

A heading forces judgment calls on roughly a dozen entries and creates a
taxonomy that then has to be defended. A flat alphabetical list is standard and
needs no defence. Recommendation: keep flat, close the item.

### 1.5 §5.4 Lee & Liang hedge — the only counted-body change in Phase 1

Candidate 4 is declined unread, but §5.4 currently presents a contested
direction as settled. Current text (line 251):

> …also lobby, Lee and Liang's (2026) pattern rather than Stigler's (1971).

Two variants:

- **(a)** …rather than Stigler's (1971), a direction that literature contests. **[+7]**
- **(b)** …rather than Stigler's (1971), though that literature does not run all one way. **[+9]**

**Recommend (a)** — tighter, and "contests" carries the same work.

### Phase 1 verification note (completed during design)

Sarah's Zotero export surfaced three apparent year discrepancies against the
thesis. All three were checked and **none is a thesis defect**:

| Source | Zotero | Thesis | Resolution |
|---|---|---|---|
| Culpepper, *Quiet Politics* | 2010 | 2011 | Crossref print 2010-11-22 confirmed; 2011 is the field convention. See 1.3 |
| Hawkins, *Law as Last Resort* | 2003 | 2002 | Crossref says 2003-01-16 but types the book `edited-book`, which is wrong for a Hawkins monograph. OUP Scholarship Online metadata unreliable; 2002 stands |
| Lee & Liang, JAAR 27(1) | 2025 **and** 2026 (duplicate) | 2026 | Crossref: online 2025-06-12, print 2026-01-20. 2026 is the print-issue year and is defensible; the duplication is Zotero's |

All three reference files agree with each other on Lee & Liang (2026) and
Hawkins (2002). No three-file disagreement exists.

**Phase 1 word effect: +7 (variant a; +9 if b). Body 10,768 → 10,775.**

## 4. Phase 2 — the four candidates

Each draft below is **text to read against**, not a decision. The read decides.
Caveats are placed in Appendix D, which is outside the word count; the counted
body carries only the cite.

### #1 Gentile & Lynskey 2022 → §6.2  `+12`

> …it feeds the one-stop-shop reform debate the Commission's second application
> report (European Commission 2024) has kept alive, **an argument the legal
> literature has also made on doctrinal grounds (Gentile & Lynskey 2022).**

### #2 Lakens 2017 → §4.3 clause + Appendix D disclaimer  `+5 counted`

Body (§4.3):

> …standard bioequivalence bounds committed in advance rather than fitted to the
> result, **in the equivalence-testing sense (Lakens 2017)** (Appendix D
> discusses their fit to this domain).

Appendix D, appended to the existing equivalence paragraph (0 counted words):

> …not against their being wrong for this domain. **The logic borrowed is
> equivalence testing's, that a null claim needs a stated bound before it means
> anything. Its procedure is not borrowed: the rule here compares the estimated
> 80% interval to the region rather than running two one-sided tests.**

### #3 Ruohonen & Hjerppe 2022 + Wolff & Atallah 2021 → §2.1 only  `+34`

> **Quantitative work on the GDPR fines record exists, pooling across
> authorities to describe the distribution of penalties and the articles they
> rest on (Ruohonen & Hjerppe 2022; Wolff & Atallah 2021). What neither side has
> produced, and that work does not supply,** is a firm-level test of whether
> economic footprint predicts enforcement.

§1 is **not** changed. See finding 2.1.

### #7 EDPB Guidelines 04/2022 → §4.3  `+21, expected decline`

> …a function of size before any regulator decides anything. **The Board's
> fining guidelines make size bear on the starting amount as well as the ceiling
> (EDPB 2023).**

The queue's own analysis concludes *"the mechanism §4.3 needs is therefore still
the statutory ceiling, exactly as the current sentence says."* ¶65's turnover
bands adjust **downward** for small undertakings and do nothing for a panel of
very large ones; Version 2.1 was adopted May 2023, past the midpoint of a
2018–2025 panel; and the Guidelines are non-binding soft law. This is read to
**confirm the decline**, not to find the clause.

### Word budget

| | Counted body words |
|---|---|
| Phase 1 (§5.4 hedge) | +7 |
| #1 · #2 · #3 | +12 · +5 · +34 |
| #7 if adopted | +21 |
| **Body 10,768 →** | **~10,826**, or ~10,847 with #7 |

The 768-word overage standing at session open is an accepted decision (entry 65:
clarity outranks the target). These additions are reported, not defended against
the target.

## 5. Declines, with reasons on record

- **#4 Yu & Yu 2011 / de Figueiredo & Richter 2014** — declined unread. Both are
  US-setting finance papers on securities-fraud enforcement; adopting either
  imports a sign expectation across a jurisdiction, a regulator type and a
  statute. §5.4 is hedged instead (1.5), which costs 7 words and cites nothing.
- **#5 Black 1997, *Rules and Regulators*** — declined unread. It is about
  rule-form and interpretation, not about managing discretion, which is the
  construct §2.2 uses. Citing it beside Black (2001) risks implying support it
  does not give. Black 2001's provenance was spot-checked directly by Sarah on
  2026-07-27, so only its published-ness is soft, not its existence.
- **#6 MacKinnon, Nielsen & Webb 2023** — declined unread. A survey citation on
  top of three derivation citations (Cameron, Gelbach & Miller 2008;
  MacKinnon & Webb 2018; Kline & Santos 2012) adds authority the thesis already
  has. It would earn its place only if §4.1 came to lean on a practice
  recommendation no derivation paper states.

## 6. Pre-read verification pass

Three PDFs are already on disk in `papers/` (git-ignored, `.gitignore:63`):
Gentile & Lynskey, Lakens, Wolff & Atallah. Two are fetched first: Ruohonen &
Hjerppe 2022, and the EDPB Guidelines 04/2022 PDF (which also restores an
evidence-freeze gap — the entry-63 copy lived in a scratchpad and is gone; the
legal-pages archive holds UBD 01/2023 but not Guidelines 04/2022).

Each candidate then gets **one falsifiable check**, phrased so it can come back
*no*. Anything that fails is withdrawn before Sarah spends reading time on it.

| # | Claim the draft rests on | Withdrawn if |
|---|---|---|
| 1 | Gentile & Lynskey locate the defect in the **architecture**, not in resourcing | They argue under-resourcing. §6.2 has refused that framing since entry 64, so the clause would contradict its own section |
| 2 | Lakens frames equivalence bounds as a **general requirement on null claims**, not solely a TOST procedure | He frames bounds strictly procedurally, in which case even the clause overreaches |
| 3 | Both **pool across authorities**, and neither joins enforcement to **firm-level economic exposure** | Either works at controller level, in which case the §2.1 sentence gets worse rather than better |
| 7 | ¶65's turnover bands are **downward-only** and do no work for very large undertakings | The bands scale upward, in which case the decline reasoning collapses |

**Output:** a verification memo appended to
`private_notes/reference_candidates_2026-08-02.md` — one paragraph per
candidate, each naming what was checked and the page it appears on. Sarah reads
against that memo.

## 7. Integration contract

**Three reference files stay in lockstep.** Every adopted source lands in all
three, in each file's own format:

- `draft/thesis.md` §References — 47 entries, `- **Author, X. (year).**`
- `draft/references.md`
- master `references.md` — `**Key.** Author, Full Name. Year.`

Each carries a verification line naming the method used.

**The queue file becomes a decision record.** A ruling is written against each of
the seven in `private_notes/reference_candidates_2026-08-02.md` (adopt / decline
/ decline-unread, with the reason), and `draft/references.md`'s "Candidates —
OPEN" block flips to resolved. The item closes rather than re-queueing.

**Registry.** `draft/thesis_numbers.md` holds 162 rows. Exactly one pinned row
touches anything changed here: **row 86**, pinning §4.3's *"Two more were fixed
on 6 July 2026. The equivalence region for certifying a null is 0.80 to 1.25 on
the per-standard-deviation rate ratio"*. The #2 clause inserts past the end of
that fragment, so it survives intact. §2.1, §5.4 and §6.2 carry no pinned rows,
and no draft introduces a number. The validator is still run.

**Gates, before any completion claim:**

```sh
python scripts/thesis_wordcount.py           # exits 1 by design; the number is reported
python scripts/validate_thesis_registry.py   # must be 0 hard mismatches
pytest                                        # 462 passing at session open
```

Style pins: **em dashes 0** document-wide, and no new "X, not Y" antithesis
(30 at session open). A draft written during this design used two em dashes in
the Appendix D sentence and was corrected before it reached this spec; the same
check applies to every drafted passage.

**Commits use explicit paths.** Never `git add -A`. This repo shares a parent
with `../ACM/` and `../technical_sovereignty_index/`, both untracked, and a
sweep would pull them into history.

**Co-editing.** Session A (reproducibility and staleness) is live in this repo,
in the **same working tree** — `git worktree list` shows one entry. This has two
consequences.

*No branch.* The design originally called for `thesis/reference-candidates`.
That was dropped: a shared worktree means switching branches moves HEAD under a
live session, and any commit Session A makes would land on this session's
branch. Work proceeds on `main` with explicit-path commits instead.

*`draft/thesis.md` is a shared surface, not this session's alone.* At the time
of writing, Session A holds nine uncommitted modifications, including
`draft/thesis.md` — an Appendix B edit rewriting REPRODUCE stage pointers
(`Stages 9–18` → `Part 2.4` and siblings) after `REPRODUCE.md` was split into
`REPRODUCE.md` + `REPRODUCE_HISTORY.md`. It does not touch the counted body, and
the 10,768 baseline is unaffected. But both sessions now edit one file.

The co-editing protocol adopted on 2026-07-27 therefore applies in full:
**re-read `draft/thesis.md` immediately before every edit**, announce writes, and
never assume an in-context copy is current. The 2026-07-27 incident (stale
buffers silently reverting disk writes, with a subagent wrongly blamed first) is
the precedent this guards against.

File surfaces: Session A holds `REPRODUCE.md`, `REPRODUCE_HISTORY.md`,
`CLAUDE.md`, `DATA_SOURCES.md`, `README.md`, `LICENSE`, `requirements.txt`,
`data/data_collection_plan.md`. This session holds `references.md`,
`draft/references.md`, `draft/thesis_numbers.md`, `private_notes/`, and the spec.
`draft/thesis.md`, `HANDOFF.md` and `PROCESS_LOG.md` are shared.

**Close-out:** PROCESS_LOG entry 66, HANDOFF updated, MemPalace drawer.

## 8. Order of work

1. Phase 1 — apparatus batch (1.1–1.5), commit.
2. Fetch Ruohonen & Hjerppe and EDPB Guidelines 04/2022.
3. Pre-read verification pass; write the memo; withdraw anything that fails.
4. **Gate: Sarah reads.** Nothing is cited before this.
5. Integration — adopted sources into thesis + three reference files.
6. Gates: word count, registry validator, pytest, style pins.
7. Close-out: queue file rulings, PROCESS_LOG 66, HANDOFF, MemPalace.

## 9. Success criteria

- All seven candidate decisions recorded with reasons; zero left open.
- ECB and LobbyFacts entries exist, with attributions verified live rather than
  copied.
- Culpepper and sectioning items closed, not carried.
- Every adopted source appears in all three reference files, consistently.
- Registry: 0 hard mismatches. Tests: 462 passing. Em dashes: 0.
- Word count reported at every step; no cut made for the target alone.
