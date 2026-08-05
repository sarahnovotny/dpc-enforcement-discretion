# Reference Candidates and Citation Gaps — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Close HANDOFF "Session B" — integrate the reference candidates Sarah has adopted, record the declines with reasons, fix two missing reference entries and one wrong citation year, and stage the remaining reads behind falsifiable gate checks.

**Architecture:** Two phases. Phase 1 (Tasks 1–4) needs no reading from Sarah and can complete immediately; it covers the Culpepper year correction, the §5.4 hedge, the ECB and LobbyFacts entries, and the already-adopted Lakens cite. Phase 2 (Tasks 5–6) fetches the two missing sources, runs one falsifiable check per remaining candidate, and integrates only what survives Sarah's reads. Task 7 closes the record.

**Tech Stack:** Markdown prose editing; Python 3.12 (`~/Github/python3.12-venv`); pytest; `curl` + Crossref/OpenLibrary REST for identifier verification.

## Global Constraints

- **Design spec:** `docs/superpowers/specs/2026-08-03-reference-candidates-design.md`. Read it before starting.
- **Read-first protocol:** no scholarly source enters `draft/thesis.md` until Sarah has read it in full. Task 6 is gated on her decisions and must not be started early.
- **Commit with `git commit --only <paths>`, never `git add` + `git commit`.** Session A is live in the **same working tree** and keeps files staged. `git commit` commits the whole index; `--only` commits just the named paths and leaves the rest staged. Verify every commit afterwards with `git show --stat --format="" HEAD`.
- **Never `git add -A` or `git add .`** — the repo shares a parent with untracked `../ACM/` and `../technical_sovereignty_index/`.
- **Co-editing protocol (adopted 2026-07-27):** `draft/thesis.md`, `HANDOFF.md` and `PROCESS_LOG.md` are shared with Session A. **Re-read the file immediately before every edit.** Never edit from an in-context copy that predates the last tool result.
- **Session A's Appendix B edits ride along — do NOT isolate them.** `git commit --only draft/thesis.md` takes the whole working-tree file, which includes Session A's uncommitted Appendix B changes (REPRODUCE cross-reference pointers, `Stages 9–18` → `Part 2.4` and siblings). **Sarah ruled on 2026-08-03 that these should simply be committed along with the first thesis edit** — they are text pointers, not substance. Task 1's reset-and-restore dance is therefore **superseded**; do not repeat it. Name their inclusion in your commit message so the record is honest about whose work it is.
- **Do NOT run pytest per task.** Sarah's instruction, 2026-08-03: the suite takes over two minutes and was dominating task time. It runs **once**, in Task 7. The per-task gates are word count, registry validator, and em-dash count. (For the record: the suite was 462 at session open and 500 as of 2026-08-03, because Session A is adding test files; the binding pin is 0 failed, not a fixed total.)
- **Prose style, non-negotiable:** **no em dashes in prose.** Current total in `draft/thesis.md` is **33**, all of them in Table 4.1 and Table 5.1 captions and row labels. That total must not increase. No new "X, not Y" antithesis (currently 30). No new mid-sentence colons or semicolons.
- **Word count:** body is **10,768** against a 10,000 limit. The 768 overage is an **accepted decision** (entry 65: clarity outranks the target). Report the number after every change; never cut for the target alone.
- **Never write an unverified identifier.** Every URL, DOI and ISBN must be fetch-verified in-session before it is written, including ones already present in another repo file.
- **Crossref/HTTP user agent, exact:** `ASDS-thesis-Novotny/1.0 (academic use; snovotny@tcd.ie)`
- **Three reference files stay in lockstep:** `draft/thesis.md` §References (`- **Author, X. (year).**`), `draft/references.md`, master `references.md` (`**Key.** Author, Full Name. Year.`).
- **Records of delivered artifacts are never rewritten:** `PROCESS_LOG.md`, `HANDOFF.md` history blocks, `private_notes/`, `docs/superpowers/specs/`, `docs/superpowers/plans/`, `proposals/`, `presentations/`, `scripts/build_eu_seminar_10min_pptx.py`.

**Gates after every task:**

```sh
source ~/Github/python3.12-venv/bin/activate && cd ~/Github/research/ASDS_thesis
python scripts/thesis_wordcount.py           # exits 1 by design while the overage stands; record BODY TOTAL
python scripts/validate_thesis_registry.py   # 0 hard mismatches; 4 known soft-drift rows: 29, 68, 82, 89
grep -o "—" draft/thesis.md | wc -l          # must equal 33
```

---

## File Structure

| File | Responsibility | Tasks |
|---|---|---|
| `draft/thesis.md` | The thesis. Body §2.1/§4.3/§5.4/§6.2, §References, Appendix D | 1, 2, 3, 4, 6 |
| `references.md` | Master reference list + verification record + slide-map table | 1, 3, 4, 6 |
| `draft/references.md` | Draft-scoped list + the "Candidates — OPEN" block | 3, 4, 6, 7 |
| `draft/outline.md` | Working outline | 1 |
| `outline with standards.md` | Root-level sidecar copy of the outline | 1 |
| `private_notes/reference_candidates_2026-08-02.md` | Candidate queue, now also the decision record and gate-check sheet | 5, 7 |
| `data/ie/legal_pages_archive_2026-08-03/` | New: EDPB Guidelines PDF, closing an evidence-freeze gap | 5 |
| `PROCESS_LOG.md`, `HANDOFF.md` | Session record and handoff | 7 |

---

## Task 1: Correct Culpepper 2011 → 2010

**Files:**
- Modify: `draft/thesis.md` (body cite in §2.2; reference entry in §References)
- Modify: `references.md` (master entry; its "Publisher:" link; slide-map row annotation)
- Modify: `draft/outline.md`
- Modify: `outline with standards.md`

**Interfaces:**
- Consumes: nothing.
- Produces: the citation key **`Culpepper 2010`** in the master file. Later tasks referring to this work use 2010.

**Background.** Crossref `published-print` is 2010-11-22; LCCN 2010014153; Sarah's Zotero export says 2010; and OpenLibrary resolves ISBN 9780521118590 to Cambridge University Press, **2010**, 248pp. The entry as it stands pairs a 2011 year with an ISBN whose own edition record is 2010. The 2011 came from the master file's "Publisher:" URL, which is a *Perspectives on Politics* **book review** whose title string embeds "New York: Cambridge University Press, 2011, 248p."

- [ ] **Step 1: Record baselines**

```sh
source ~/Github/python3.12-venv/bin/activate && cd ~/Github/research/ASDS_thesis
python scripts/thesis_wordcount.py | tail -3
grep -o "—" draft/thesis.md | wc -l
```

Expected: `BODY TOTAL: 10768 (limit 10000)`; em dashes `33`.

- [ ] **Step 2: Verify the replacement publisher link**

```sh
UA="ASDS-thesis-Novotny/1.0 (academic use; snovotny@tcd.ie)"
curl -sIL -A "$UA" "https://doi.org/10.1017/CBO9780511760716" | grep -E "^HTTP|^location" | tail -4
```

Expected: a 200 at a `cambridge.org/core/books/...` URL. **Record the final resolved URL** — that is what gets written. If it does not resolve to a Cambridge book page, write the DOI form `https://doi.org/10.1017/CBO9780511760716` instead and note why.

- [ ] **Step 3: Re-read `draft/thesis.md` before editing**

Read the file. Confirm both strings are still present verbatim:
- `Culpepper (2011) finds business power strongest`
- `- **Culpepper, P. D. (2011).**`

- [ ] **Step 4: Edit `draft/thesis.md`, both sites**

Body cite (§2.2):
```
Culpepper (2011) finds business power strongest
→
Culpepper (2010) finds business power strongest
```

Reference entry (§References) — change the year only, leave title, publisher and ISBN untouched:
```
- **Culpepper, P. D. (2011).**
→
- **Culpepper, P. D. (2010).**
```

- [ ] **Step 5: Edit `references.md` — master entry**

```
**Culpepper 2011.** Culpepper, Pepper D. 2011. *Quiet Politics and Business
→
**Culpepper 2010.** Culpepper, Pepper D. 2010. *Quiet Politics and Business
```

- [ ] **Step 6: Repair the master entry's "Publisher:" link**

Replace the `Publisher: [https://www.cambridge.org/core/journals/perspectives-on-politics/article/abs/quiet-politics-and-business-power...]` URL (a book review) with the URL verified in Step 2. Replace the existing "— verified 2026-07-08 (direct fetch, HTTP 200): the recorded link is a *Perspectives on ..." note with:

```
— year corrected 2011 → 2010 on 2026-08-03. Crossref `published-print` 2010-11-22;
LCCN 2010014153; OpenLibrary resolves ISBN 9780521118590 to Cambridge University
Press, 2010, 248pp. The prior 2011 came from the previously-recorded publisher
link, which was a *Perspectives on Politics* book review rather than the book,
and whose title string embeds "New York: Cambridge University Press, 2011, 248p."
Link replaced with the book's own record, fetch-verified 2026-08-03.
```

- [ ] **Step 7: Annotate the slide-map row, do NOT rewrite it**

The row `| Culpepper 2011 | — | Slide 3, 4 |` records what appeared on delivered April 2026 seminar slides. Follow the precedent three rows below it (the Lee & Liang row records the on-slide form with a since-corrected note):

```
| Culpepper 2011 | — | Slide 3, 4 |
→
| Culpepper 2011 | — | Slide 3, 4 (on-slide as "2011"; corrected to 2010 on 2026-08-03) |
```

- [ ] **Step 8: Edit both outline files**

In `draft/outline.md` and `outline with standards.md`, the same fragment appears once in each:
```
2006; Culpepper 2011; Culpepper & Reinke 2014).
→
2006; Culpepper 2010; Culpepper & Reinke 2014).
```

- [ ] **Step 9: Verify no stale 2011 remains in live apparatus**

```sh
grep -rn "Culpepper (2011)\|Culpepper, P\. D\. (2011)\|Culpepper, Pepper D\. 2011\|Culpepper 2011" \
  draft/thesis.md references.md draft/references.md draft/outline.md "outline with standards.md"
```

Expected: exactly **one** hit — the annotated slide-map row in `references.md`. Any other hit is a miss.

- [ ] **Step 10: Run gates**

```sh
python scripts/thesis_wordcount.py | tail -3
python scripts/validate_thesis_registry.py 2>&1 | tail -6
grep -o "—" draft/thesis.md | wc -l
```

Expected: `BODY TOTAL: 10768` (word-neutral — four characters changed); registry 0 hard mismatches with rows 29/68/82/89 soft; em dashes `33`.

- [ ] **Step 11: Commit**

```sh
cd ~/Github/research/ASDS_thesis
git commit --only draft/thesis.md references.md draft/outline.md "outline with standards.md" -m "thesis: correct Culpepper to 2010 across live apparatus (Sarah's ruling)

Crossref published-print 2010-11-22, LCCN 2010014153, and OpenLibrary's
record for ISBN 9780521118590 all say Cambridge University Press, 2010.
The entry paired a 2011 year with a 2010-dated ISBN.

Provenance of the 2011: the master file's publisher link was a
Perspectives on Politics book review, not the book, and its title string
embeds \"New York: Cambridge University Press, 2011, 248p.\" Link replaced
with the book's own record, fetch-verified.

Delivered-artifact records are left alone; the seminar slide-map row is
annotated rather than rewritten, per the Lee & Liang precedent in that
same table.

Co-Authored-By: Claude Opus 5 (1M context) <noreply@anthropic.com>"
git show --stat --format="" HEAD
```

Expected: exactly 4 files. **If any other path appears, stop** — the index was polluted; `git reset --soft HEAD~1` and re-commit with `--only`.

---

## Task 2: Hedge the §5.4 Lee & Liang sentence

**Files:**
- Modify: `draft/thesis.md` (§5.4)

**Interfaces:**
- Consumes: nothing.
- Produces: nothing later tasks depend on.

**Background.** Candidate 4 was declined unread: Yu & Yu (2011) and de Figueiredo & Richter (2014) are US securities-fraud papers, and adopting either imports a sign expectation across a jurisdiction, a regulator type and a statute. But §5.4 presents a contested direction as settled. The fix is to hedge the sentence and cite nothing. Variant (a) selected by Sarah over the longer (b).

- [ ] **Step 1: Re-read `draft/thesis.md` §5.4**

Confirm the sentence is present verbatim:
```
Firms that are already large, visible and enforced also lobby, Lee and Liang's (2026) pattern rather than Stigler's (1971).
```

- [ ] **Step 2: Apply the hedge**

```
…also lobby, Lee and Liang's (2026) pattern rather than Stigler's (1971).
→
…also lobby, Lee and Liang's (2026) pattern rather than Stigler's (1971), a direction that literature contests.
```

Note: "rather than" is pre-existing and is not a new antithesis. The added clause introduces no em dash, colon or semicolon.

- [ ] **Step 3: Run gates**

```sh
python scripts/thesis_wordcount.py | tail -3
python scripts/validate_thesis_registry.py 2>&1 | tail -6
grep -o "—" draft/thesis.md | wc -l
```

Expected: `BODY TOTAL: 10775` (+7); §5 Results **2567**; registry 0 hard mismatches; em dashes `33`.

- [ ] **Step 4: Commit**

```sh
git commit --only draft/thesis.md -m "thesis: hedge the 5.4 lobbying-direction sentence (+7)

Candidate 4 was declined unread. Yu & Yu (2011) and de Figueiredo &
Richter (2014) are US securities-fraud papers, and adopting either would
import a sign expectation across a jurisdiction, a regulator type and a
statute. But the sentence presented a contested direction as settled, so
it is hedged directly rather than propped up with a borrowed cite.

Body 10,768 -> 10,775 against the accepted overage.

Co-Authored-By: Claude Opus 5 (1M context) <noreply@anthropic.com>"
git show --stat --format="" HEAD
```

Expected: exactly 1 file.

---

## Task 3: Add the ECB and LobbyFacts reference entries

**Files:**
- Modify: `draft/thesis.md` (§References — alphabetical insertion)
- Modify: `references.md`
- Modify: `draft/references.md`

**Interfaces:**
- Consumes: nothing.
- Produces: reference entries keyed `European Central Bank` and `LobbyFacts`.

**Background.** Both are cited with no reference entry. ECB appears twice in Appendix A (the Table 4.1 Ctl1 row, and the currency-basis note). LobbyFacts appears once, in Appendix A's IV6 row — it left Table 4.1 in entry 65 but survives in the appendix. Both citations are **appendix-only**, so entries cost **zero counted words**.

**Two things must be resolved live before writing:**

1. **The ECB rates were never fetched from the ECB.** `scripts/collect_ecb_rates.py` hits the **Frankfurter API** (`api.frankfurter.dev`), which redistributes ECB euro foreign-exchange reference rates. The entry must name the ECB as publisher *and* disclose the retrieval route, following the house precedent set by the Standards in Public Office Commission entry, which names both `lobbying.ie` and its JSON API.
2. **LobbyFacts' maintainer is disputed.** `DATA_SOURCES.md` says Transparency International EU; the candidate queue says Corporate Europe Observatory / LobbyControl. Neither may be copied. Resolve against the site itself.

- [ ] **Step 1: Verify the ECB and Frankfurter URLs**

```sh
UA="ASDS-thesis-Novotny/1.0 (academic use; snovotny@tcd.ie)"
curl -sI -A "$UA" "https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html" | head -1
curl -sI -A "$UA" "https://api.frankfurter.dev/" | head -1
```

Expected: HTTP 200 for both. **If the ECB path 404s, find the current reference-rates landing page and use that.** Do not write a URL that did not return 200 in this session.

- [ ] **Step 2: Resolve the LobbyFacts maintainer from the site itself**

```sh
UA="ASDS-thesis-Novotny/1.0 (academic use; snovotny@tcd.ie)"
curl -sL -A "$UA" "https://www.lobbyfacts.eu/" | python3 -c "
import sys,re,html
t=sys.stdin.read()
t=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S)
t=html.unescape(re.sub(r'<[^>]+>',' ',t))
t=re.sub(r'\s+',' ',t)
for kw in ('Corporate Europe','LobbyControl','Transparency International','maintained','operated','partnership','project of'):
    for m in re.finditer(kw,t,flags=re.I):
        print(kw.upper(),'::',t[max(0,m.start()-140):m.start()+200])
        break
"
```

Write whichever organisation the site names. If the page does not state it, check the site's about/imprint page. **If it cannot be resolved, write the entry without an attribution clause** rather than guessing, and note the unresolved attribution in the commit message.

- [ ] **Step 3: Write both entries into `draft/thesis.md` §References**

Insert alphabetically. `European Central Bank` sorts before `European Commission`; `LobbyFacts` sorts after `Lee, D. & Liang, Y.`. Use the resolved URLs and attribution from Steps 1–2:

```
- **European Central Bank.** *Euro foreign exchange reference rates.* <VERIFIED_ECB_URL>. Year-end USD and CNY rates; retrieved via the Frankfurter API (<https://api.frankfurter.dev/>).
```

```
- **LobbyFacts.** *EU lobbying transparency database*, <RESOLVED_ATTRIBUTION>. <https://www.lobbyfacts.eu/>. Declared EU Transparency Register spend, accessed 2026-04-19.
```

- [ ] **Step 4: Mirror both into `references.md` in that file's format**

That file uses `**Key.** Author, Full Name. Year. …` followed by a `— verified …` line. Add a verification line to each stating the method and date, for example: `— verified 2026-08-03: landing page fetched live (HTTP 200); retrieval route confirmed against scripts/collect_ecb_rates.py, which uses the Frankfurter API rather than the ECB directly.`

- [ ] **Step 5: Mirror both into `draft/references.md`**

Match that file's existing entry format.

- [ ] **Step 6: Run gates**

```sh
python scripts/thesis_wordcount.py | tail -3
python scripts/validate_thesis_registry.py 2>&1 | tail -6
grep -o "—" draft/thesis.md | wc -l
```

Expected: `BODY TOTAL: 10775` (unchanged — references sit outside the count); registry 0 hard mismatches; em dashes `33`.

- [ ] **Step 7: Confirm the reference list grew by exactly two**

```sh
sed -n '/^## References/,/^## Appendix A/p' draft/thesis.md | grep -c "^- \*\*"
```

Expected: **49** (was 47).

- [ ] **Step 8: Commit**

```sh
git commit --only draft/thesis.md references.md draft/references.md -m "thesis: add ECB and LobbyFacts reference entries

Both were cited in Appendix A with no entry in any of the three reference
files. Appendix-only citations, so zero counted words.

The ECB entry discloses its retrieval route: collect_ecb_rates.py hits the
Frankfurter API, which redistributes ECB reference rates, rather than the
ECB directly. Naming only the ECB would overstate the provenance. This
follows the SIPO entry's precedent of naming both the source and its API.

LobbyFacts' maintainer was resolved against the site itself; DATA_SOURCES
and the candidate queue disagreed and neither was copied.

Reference list 47 -> 49.

Co-Authored-By: Claude Opus 5 (1M context) <noreply@anthropic.com>"
git show --stat --format="" HEAD
```

---

## Task 4: Integrate Lakens 2017 (adopted — read completed)

**Files:**
- Modify: `draft/thesis.md` (§4.3 clause; Appendix D disclaimer; §References entry)
- Modify: `references.md`
- Modify: `draft/references.md`

**Interfaces:**
- Consumes: nothing.
- Produces: the citation `(Lakens 2017)` in §4.3.

**Background.** Sarah completed the read on 2026-08-03 and adopted Lakens; Wellek 2010 is declined. Citation verified this session against Crossref with the repo UA: Daniël Lakens, "Equivalence Tests", *Social Psychological and Personality Science* **8(4): 355–362**, published 2017-05, SAGE, DOI `10.1177/1948550617697177`. Crossref stores the short title; the printed subtitle is "A Practical Primer for *t* Tests, Correlations, and Meta-Analyses". A 2016 preprint exists at `10.31234/osf.io/97gpc` — **cite the journal version**.

**The Appendix D disclaimer is mandatory and is not contingent on what Lakens says.** It states a fact about the pipeline: the code compares an 80% bootstrap interval to a pre-specified region and never runs TOST. Without it the cite implies a procedure the code does not implement.

- [ ] **Step 1: Re-read `draft/thesis.md`, §4.3 and Appendix D**

Confirm both anchors are present verbatim:
- §4.3: `standard bioequivalence bounds committed in advance rather than fitted to the result (Appendix D discusses their fit to this domain).`
- Appendix D: `Committing in advance protects against tuning them to the answer, not against their being wrong for this domain.`

**Registry note:** row 86 pins `"Two more were fixed on 6 July 2026. The equivalence region for certifying a null is 0.80 to 1.25 on the per-standard-deviation rate ratio"`. The clause below inserts **past the end** of that fragment, so it survives. Verify with the validator in Step 4, not by assumption.

- [ ] **Step 2: Add the §4.3 clause (+5 counted words)**

```
standard bioequivalence bounds committed in advance rather than fitted to the result (Appendix D discusses their fit to this domain).
→
standard bioequivalence bounds committed in advance rather than fitted to the result, in the equivalence-testing sense (Lakens 2017) (Appendix D discusses their fit to this domain).
```

- [ ] **Step 3: Add the Appendix D disclaimer (0 counted words)**

Appendices sit outside the 10,000-word limit. **No em dashes.**

```
Committing in advance protects against tuning them to the answer, not against their being wrong for this domain.
→
Committing in advance protects against tuning them to the answer, not against their being wrong for this domain. The logic borrowed is equivalence testing's, that a null claim needs a stated bound before it means anything. Its procedure is not borrowed: the rule here compares the estimated 80% interval to the region rather than running two one-sided tests.
```

- [ ] **Step 4: Run gates before touching the reference files**

```sh
python scripts/thesis_wordcount.py | tail -3
python scripts/validate_thesis_registry.py 2>&1 | tail -6
grep -o "—" draft/thesis.md | wc -l
```

Expected: `BODY TOTAL: 10780` (+5); §4 **2489**; registry **0 hard mismatches**, soft rows still 29/68/82/89; em dashes `33`.

**If row 86 now reports a hard mismatch, stop and re-place the clause** — it must go after `fitted to the result`, not inside the pinned fragment.

- [ ] **Step 5: Add the entry to all three reference files**

`draft/thesis.md` §References, inserted alphabetically (after `Kwak` / before `Lee`):
```
- **Lakens, D. (2017).** "Equivalence Tests: A Practical Primer for *t* Tests, Correlations, and Meta-Analyses." *Social Psychological and Personality Science*, 8(4): 355–362. DOI: [10.1177/1948550617697177](https://doi.org/10.1177/1948550617697177).
```

Mirror into `references.md` and `draft/references.md` in each file's own format, each with a verification line: `— verified 2026-08-03 (Crossref by DOI, repo UA): author, journal, volume, issue and pages all match. Crossref stores the short title "Equivalence Tests"; the subtitle above is the journal's printed one. A 2016 preprint exists at 10.31234/osf.io/97gpc; the journal version is cited.`

- [ ] **Step 6: Run gates again**

```sh
python scripts/thesis_wordcount.py | tail -3
python scripts/validate_thesis_registry.py 2>&1 | tail -6
sed -n '/^## References/,/^## Appendix A/p' draft/thesis.md | grep -c "^- \*\*"
```

Expected: `BODY TOTAL: 10780`; registry 0 hard mismatches; reference count **50**.

- [ ] **Step 7: Commit**

```sh
git commit --only draft/thesis.md references.md draft/references.md -m "thesis: cite Lakens 2017 for the equivalence region (candidate 2, adopted)

Sarah completed the read on 2026-08-03. Wellek 2010 declined.

The body carries a clause only (+5 words). The honest limit goes in
Appendix D, which sits outside the word count: the logic borrowed is
equivalence testing's, that a null claim needs a stated bound before it
means anything, but the procedure is not borrowed. The pipeline compares
an 80% bootstrap interval to a pre-specified region and never runs TOST,
so the cite must not imply otherwise. That disclaimer is a fact about the
code, not a contingency on the source.

Body 10,775 -> 10,780. Reference list 49 -> 50.

Co-Authored-By: Claude Opus 5 (1M context) <noreply@anthropic.com>"
git show --stat --format="" HEAD
```

---

## Task 5: Fetch the two missing sources and run the gate checks

**Files:**
- Create, **git-ignored**: `data/ie/legal_pages_archive_2026-08-03/edpb_guidelines_04-2022_v2.1.pdf`
- Create, **git-ignored**: `data/ie/legal_pages_archive_2026-08-03/_fetch_log.tsv`
- Create, **tracked**: `data/ie/legal_pages_archive_manifest_2026-08-03.md`
- Modify, **tracked**: `../.gitignore` (repo root) — ignore rule for the new archive
- Modify, **git-ignored**: `private_notes/reference_candidates_2026-08-02.md` (gate results)

Only the manifest and `.gitignore` are committable. See Steps 8 and 9.

**Interfaces:**
- Consumes: the gate checks already written into the candidate queue by this session.
- Produces: a **verified / withdrawn** verdict per candidate that Task 6 acts on.

**Background.** Candidates 1, 3 and 7 remain unread. The queue verified identifiers, never content — every "what it says" paragraph rests on the 2026-08-02 session's background knowledge. Each candidate therefore carries one falsifiable check. **A check that comes back "no" withdraws the candidate before Sarah spends reading time on it.**

Three PDFs are already on disk in `papers/` (git-ignored, `.gitignore:63`):
`deficient-by-design-the-transnational-enforcement-of-the-gdpr.pdf` (Gentile & Lynskey), `lakens-2017-equivalence-tests.pdf`, `jinfopoli_11_2021_63.pdf` (Wolff & Atallah).

- [ ] **Step 1: Fetch the EDPB Guidelines 04/2022 PDF**

This also closes an evidence-freeze gap: the entry-63 copy lived in a scratchpad and is gone, and `data/ie/legal_pages_archive_2026-07-29/` holds UBD 01/2023 but not this document.

```sh
cd ~/Github/research/ASDS_thesis
mkdir -p data/ie/legal_pages_archive_2026-08-03
UA="ASDS-thesis-Novotny/1.0 (academic use; snovotny@tcd.ie)"
curl -sL -A "$UA" --compressed \
  -o data/ie/legal_pages_archive_2026-08-03/edpb_guidelines_04-2022_v2.1.pdf \
  "https://www.edpb.europa.eu/system/files/2023-06/edpb_guidelines_042022_calculationofadministrativefines_en.pdf"
ls -l data/ie/legal_pages_archive_2026-08-03/
python3 -c "
import hashlib,pathlib
p=pathlib.Path('data/ie/legal_pages_archive_2026-08-03/edpb_guidelines_04-2022_v2.1.pdf')
print('bytes:',p.stat().st_size); print('sha256:',hashlib.sha256(p.read_bytes()).hexdigest())
"
```

Expected: a PDF of roughly 48 pages. **EDPB truncates non-gzip fetches at 64-KiB boundaries** (entry 59) — `--compressed` is what avoids that. If the size is an exact multiple of 65536, the fetch was truncated; retry.

- [ ] **Step 2: Confirm Ruohonen & Hjerppe 2022 is on disk — no fetch needed**

Sarah supplied it on 2026-08-03. It is at `papers/1-s2.0-S0306437921001009-main.pdf` (Elsevier PII on journal 0306-4379). Page 1 was checked this session and reads: *"The GDPR enforcement fines at glance"*, Jukka Ruohonen and Kalle Hjerppe, Department of Future Technologies, University of Turku; *Information Systems* **106 (2022) 101876**; DOI `10.1016/j.is.2021.101876`.

```sh
cd ~/Github/research/ASDS_thesis && ls -l papers/1-s2.0-S0306437921001009-main.pdf
```

**Two facts from page 1 that the reference entry must carry:**

1. **The paper is open access under CC BY 4.0** — "© 2021 The Authors. Published by Elsevier Ltd. This is an open access article under the CC BY license". Worth recording, since entry 62's licence audit tracks redistribution terms per source.
2. **It is an extended version of an earlier conference paper** presented at COUrT–CAiSE, cited as its own reference [2]. Cite the journal version.

All four candidate sources are therefore on disk: this one, `deficient-by-design-the-transnational-enforcement-of-the-gdpr.pdf`, `lakens-2017-equivalence-tests.pdf`, and `jinfopoli_11_2021_63.pdf`. Only the EDPB Guidelines PDF (Step 1) needed fetching.

- [ ] **Step 3: Run gate check 7 (EDPB Guidelines ¶65)**

Read paragraphs 64 and 65 of the fetched PDF. **The check:** are ¶65's turnover bands **downward-only** — adjustments for undertakings at or below €2m, €10m and €50m turnover — with **no corresponding upward scaling** for large undertakings?

- **Confirmed downward-only** → the expected decline holds. §4.3's statutory-ceiling sentence is already correct and sufficient, and the Guidelines add nuance rather than a stronger claim.
- **Bands scale upward** → the decline reasoning collapses; flag it as a live adoption candidate for Sarah.

Record the paragraph numbers and a verbatim quote either way.

- [ ] **Step 4: Run gate check 1 (Gentile & Lynskey)**

Read the abstract, introduction and conclusion of the Gentile & Lynskey PDF. **The check:** do they locate the defect in the **architecture** — the one-stop-shop, the lead-authority rule, the Article 60 procedure — or in the authorities' **resourcing**?

- **Architecture** → the drafted §6.2 clause stands.
- **Resourcing** → **withdraw.** §6.2 has deliberately refused "under-resourced" framing since entry 64, so the clause would contradict its own section.

- [ ] **Step 5: Gate check 3 — ALREADY RUN 2026-08-03. Do not repeat.**

Both papers were read in full during planning, after Sarah rejected the first
gate wording. **Result: PASS, decisively.** The full record, including the
comparison table and the page citations, is in
`private_notes/reference_candidates_2026-08-02.md` under candidate 3.

The gate was **rewritten** before it was run. The original asked whether either
paper "works at controller level", which conflates data granularity with unit of
inference — both datasets do carry controller-level rows, since CMS names the
controller. The corrected gate: **does either take the firm as the unit of
inference, and does either join enforcement outcomes to firm economic
characteristics?** Neither does. R&H's independent variables are `year`,
`country` as a dummy, `sector` in five coarse categories, articles referenced,
and text k-grams; no firm identifier, no turnover, no employment, no panel over
controllers. W&A disclaims the ground explicitly at p. 66.

Nothing to do in this step beyond confirming the record is present.

- [ ] **Step 6: Write the verification memo into the candidate queue**

Under each of candidates 1, 3 and 7 in `private_notes/reference_candidates_2026-08-02.md`, beneath the existing `**GATE CHECK (2026-08-03).**` block, add:

```
**GATE RESULT (2026-08-03):** PASS | FAIL | UNVERIFIABLE — <one sentence>.
Checked: <section or paragraph number, page>. Quote: "<verbatim>".
```

State only what was checked and where. Do not restate the recommendation.

- [ ] **Step 7: Write the fetch log and commit**

The header and column order below are copied verbatim from
`data/ie/legal_pages_archive_2026-07-29/_fetch_log.tsv`, which is the format of
record: tab-separated, `file  http_code  bytes  sha256  url_effective`.

```sh
cd ~/Github/research/ASDS_thesis
printf "file\thttp_code\tbytes\tsha256\turl_effective\n" > data/ie/legal_pages_archive_2026-08-03/_fetch_log.tsv
python3 - <<'PY' >> data/ie/legal_pages_archive_2026-08-03/_fetch_log.tsv
import hashlib, pathlib
D = pathlib.Path("data/ie/legal_pages_archive_2026-08-03")
URLS = {
    "edpb_guidelines_04-2022_v2.1.pdf":
        "https://www.edpb.europa.eu/system/files/2023-06/edpb_guidelines_042022_calculationofadministrativefines_en.pdf",
}
for f in sorted(D.iterdir()):
    if f.name.startswith("_"):
        continue
    b = f.read_bytes()
    print("\t".join([f.name, "200", str(len(b)),
                     hashlib.sha256(b).hexdigest(), URLS.get(f.name, "")]))
PY
cat data/ie/legal_pages_archive_2026-08-03/_fetch_log.tsv
```

Add a `URLS` entry for any additional file fetched in Step 2. If a fetch
returned a non-200, record the actual code rather than `200`.

- [ ] **Step 8: Follow the archive convention — git-ignore the archive, track a manifest**

**Do not commit the archive directory.** Entries 59 and 61 established the
convention and `.gitignore` enforces it: evidence-freeze archives are on-disk
only, and a **tracked manifest** is the record. `.gitignore:52` names the
2026-07-29 archive explicitly, and its tracked counterpart is
`data/ie/legal_pages_archive_manifest_2026-07-29.md`. Committing the new archive
would put a copyrighted EDPB PDF into a repo that is being prepared for public
release, against the entry-62 licence audit.

Two things are therefore required.

**(a) Add the ignore rule** to the repo-root `.gitignore` (`../.gitignore` from
the thesis directory), directly after the 2026-07-29 block, matching its comment
style:

```
# EDPB fining-guidelines archive 2026-08-03 (Guidelines 04/2022 v2.1; same
# on-disk-only convention as above; re-derivable via the fetch documented in
# the tracked manifest
# ASDS_thesis/data/ie/legal_pages_archive_manifest_2026-08-03.md)
ASDS_thesis/data/ie/legal_pages_archive_2026-08-03/
```

**(b) Write the tracked manifest** at
`data/ie/legal_pages_archive_manifest_2026-08-03.md`, following the 2026-07-29
manifest's structure exactly: a `**What:**` block, a `**Where:**` block stating
the archive is git-ignored and this manifest is the tracked record, a
`**Method:**` block, then the table with header
`| file | source URL | bytes | sha256 | method | content verification |`.

The content-verification cell for the PDF should state what was actually checked,
for example `%PDF header verified; "Version 2.1" and "Adopted on 24 May 2023" present`.

- [ ] **Step 9: Commit**

`private_notes/` is git-ignored (`.gitignore:39`), so it **cannot** appear in a
commit pathspec — naming it produces `did not match any file(s) known to git` and
the commit fails. The gate-check memo lives on disk only; its tracked record is
this plan plus PROCESS_LOG entry 66.

```sh
cd ~/Github/research/ASDS_thesis
git add ../.gitignore data/ie/legal_pages_archive_manifest_2026-08-03.md
git commit --only ../.gitignore data/ie/legal_pages_archive_manifest_2026-08-03.md \
  -m "thesis: EDPB fining-guidelines archive + manifest (gate check 7)

Fetched EDPB Guidelines 04/2022 v2.1, which also closes an evidence-freeze
gap: the entry-63 copy lived in a scratchpad and is gone, and the
2026-07-29 legal-pages archive holds UBD 01/2023 but not this document.
Fetched with --compressed, since EDPB truncates non-gzip fetches at 64-KiB
boundaries (entry 59).

Archive is git-ignored and this manifest is the tracked record, per the
convention entries 59 and 61 established. The gate-check results for
candidates 1 and 7 are recorded in the git-ignored candidate queue; their
tracked record is the plan and PROCESS_LOG entry 66.

Co-Authored-By: Claude Opus 5 (1M context) <noreply@anthropic.com>"
git show --stat --format="" HEAD
git status --short | head -5
```

Expected: exactly 2 files. Confirm the archive directory itself does **not**
appear in `git status` as untracked — if it does, the ignore rule in (a) is wrong.

---

## Task 6: Integrate the candidates that survive Sarah's reads

> **GATED.** Do not start until Sarah has read the surviving candidates and recorded adopt/decline against each. The read-first protocol is not satisfied by Task 5's gate checks — those test the *drafted sentence's premise*, not the source's fitness. **Sarah reads before anything is cited.**

**Files:**
- Modify: `draft/thesis.md` (§2.1 and/or §6.2 and/or §4.3; §References)
- Modify: `references.md`, `draft/references.md`

**Interfaces:**
- Consumes: gate results from Task 5; Sarah's adopt/decline per candidate.
- Produces: the final reference list and body text.

- [ ] **Step 1: Read the decisions**

Read `private_notes/reference_candidates_2026-08-02.md`. Act only on candidates marked adopted. Skip any marked declined or withdrawn.

- [ ] **Step 2: If candidate 1 adopted — add the §6.2 clause (+12)**

Re-read `draft/thesis.md` first. Anchor:
```
it feeds the one-stop-shop reform debate the Commission's second application report (European Commission 2024) has kept alive.
→
it feeds the one-stop-shop reform debate the Commission's second application report (European Commission 2024) has kept alive, an argument the legal literature has also made on doctrinal grounds (Gentile & Lynskey 2022).
```

Reference entry for all three files:
```
- **Gentile, G. & Lynskey, O. (2022).** "Deficient by Design? The Transnational Enforcement of the GDPR." *International and Comparative Law Quarterly*, 71(4): 799–830. DOI: [10.1017/S0020589322000355](https://doi.org/10.1017/S0020589322000355).
```
Verification line: `— verified 2026-08-02 (Crossref by DOI) and re-checked 2026-08-03. Crossref stores the title in block capitals, which is the journal's house style and not part of the title.`

- [ ] **Step 3: If candidate 3 adopted — add the §2.1 sentence (+51)**

Re-read `draft/thesis.md` first. Anchor:
```
What neither side has produced is a firm-level test of whether economic footprint predicts enforcement.
→
Quantitative work on the GDPR fines record exists, pooling decisions across authorities and taking the decision as its unit (Ruohonen & Hjerppe 2022; Wolff & Atallah 2021), the latter stating that it does not study how those fines bear on the controllers that receive them. What neither side has produced, and that work does not supply, is a firm-level test of whether economic footprint predicts enforcement.
```

**Do not describe either paper as merely describing the fines record.** R&H runs
OLS on log(fine) plus three regularised prediction models; only W&A is
descriptive. An earlier draft of this sentence flattened the pair and was
corrected on 2026-08-03 for exactly that reason.

The clause "the latter stating that it does not study how those fines bear on
the controllers that receive them" paraphrases Wolff & Atallah p. 66: "this
analysis does not aim to study the dissuasive effects of fines on data
controllers or processors or draw any conclusions about links between the
severity of offenses and the size of the resulting fines." Sarah selected this
variant so the novelty boundary is cited rather than asserted. **Verify the
paraphrase against p. 66 before writing it.**

**§1 is not changed.** It already reads "country aggregates and public commentary", which accommodates both works.

If only Wolff & Atallah was adopted, drop `Ruohonen & Hjerppe 2022; ` from the citation and recount the words.

Reference entries for all three files:
```
- **Ruohonen, J. & Hjerppe, K. (2022).** "The GDPR enforcement fines at glance." *Information Systems*, 106: 101876. DOI: [10.1016/j.is.2021.101876](https://doi.org/10.1016/j.is.2021.101876).
- **Wolff, J. & Atallah, N. (2021).** "Early GDPR Penalties: Analysis of Implementation and Fines Through May 2020." *Journal of Information Policy*, 11: 63–103. DOI: [10.5325/jinfopoli.11.2021.0063](https://doi.org/10.5325/jinfopoli.11.2021.0063).
```
The Ruohonen & Hjerppe title's missing article ("at glance") is the published form. **Do not silently correct it.** An SSRN preprint of Wolff & Atallah exists at `10.2139/ssrn.3748837`; cite the journal version.

- [ ] **Step 4: Candidate 7 — RULED 2026-08-03. Decline the Guidelines; cite EDPB Binding Decision 1/2021 instead. Add the §4.3 sentence (+29).**

Gate 7 was run during planning and **passed**: ¶65 and ¶66 of Guidelines 04/2022 give turnover bands only for undertakings *not exceeding* €2m, €10m, €50m, €100m, €250m and €500m, each a percentage of the identified starting amount, every one a reduction, with no band above €500m and no upward multiplier. They do nothing for this panel. **The Guidelines are declined and get no reference entry.**

But ¶64 pointed at a better source for the same proposition, and Sarah ruled to cite that instead: **EDPB Binding Decision 1/2021** (WhatsApp Ireland, adopted 28 July 2021). It is binding rather than soft law, sits inside the panel window, is a DPC case, and is **already covered by the thesis's existing "EDPB Article 65 Binding Decisions (2021–2023)" reference entry — so it needs no new entry in any of the three files.**

Re-read `draft/thesis.md` first. Anchor:

```
so the ceiling a decision works under is a function of size before any regulator decides anything.
→
so the ceiling a decision works under is a function of size before any regulator decides anything. The Board has held that turnover bears on the calculation of the fine itself as well as on its ceiling, and instructed the DPC to weigh it (EDPB Binding Decision 1/2021).
```

**The warrant, verified against the primary source** at `data/ie/edpb_archive_2026-07-27/art65_binding_decisions/edpb_bindingdecision_202101_ie_sa_whatsapp_redacted_en.pdf` (on disk from the entry-59 evidence freeze), **¶412**:

> "In light of all of the above, the EDPB takes the view that the turnover of an undertaking is not exclusively relevant for the determination of the maximum fine amount in accordance with Article 83(4)-(6) GDPR, but it may also be considered for the calculation of the fine itself, where appropriate, to ensure the fine is effective, proportionate and dissuasive in accordance with Article 83(1) GDPR. The EDPB therefore instructs the IE SA to take this into account in the present case in the context of amending its Draft Decision on the basis of this binding decision."

**Do not quote the Guidelines' footnote 28 rendering of this passage.** It interpolates "[as one relevant element among others]", which belongs to **¶411** (about competition-law practice), not ¶412. Using the footnote's composite would misquote a binding decision.

**Do not write that starting amounts scale up with size.** They do not; the bands are downward-only. The claim is that turnover bears on the calculation as well as on the ceiling, which is what ¶412 says.

- [ ] **Step 5: Run gates**

```sh
python scripts/thesis_wordcount.py | tail -3
python scripts/validate_thesis_registry.py 2>&1 | tail -6
grep -o "—" draft/thesis.md | wc -l
sed -n '/^## References/,/^## Appendix A/p' draft/thesis.md | grep -c "^- \*\*"
```

Expected with all three adopted: `BODY TOTAL: 10874`. Deltas measured by whitespace tokenisation on 2026-08-03, from 10,780 after Task 4:

| Addition | Words | Running |
|---|---|---|
| Candidate 1, §6.2 clause | +12 | 10,792 |
| Candidate 3, §2.1 variant (c) | +51 | 10,843 |
| Candidate 7, §4.3 BD 1/2021 | +31 | **10,874** |

Also: registry 0 hard mismatches; em dashes `33`; reference count **53** — candidates 1 and 3 add three entries (Gentile & Lynskey, Ruohonen & Hjerppe, Wolff & Atallah), and candidate 7 adds none because BD 1/2021 is already covered.

A shorter candidate-7 form dropping "and instructed the DPC to weigh it" costs 24 words instead of 31, landing the body at 10,867. The DPC instruction is the thesis-relevant half, so the longer form is the one drafted. **Report the actual measured number; do not cut to hit a target.**

Recompute if the adoption set differs. **Report the actual number; do not cut to hit a target.**

- [ ] **Step 6: Commit**

```sh
git commit --only draft/thesis.md references.md draft/references.md -m "thesis: integrate the reference candidates Sarah adopted

<list each adopted candidate, its attachment point and word cost>
<list each declined candidate and the reason>

Body <before> -> <after> against the accepted overage.

Co-Authored-By: Claude Opus 5 (1M context) <noreply@anthropic.com>"
git show --stat --format="" HEAD
```

---

## Task 7: Close the record

**Files:**
- Modify: `draft/references.md` (the "Candidates — OPEN" block)
- Modify: `PROCESS_LOG.md` (entry 66)
- Modify: `HANDOFF.md`
- Modify: `private_notes/reference_candidates_2026-08-02.md` (final rulings)

**Interfaces:**
- Consumes: every decision from Tasks 1–6.
- Produces: a closed HANDOFF Session B.

- [ ] **Step 1: Flip the "Candidates — OPEN" block in `draft/references.md`**

Retitle it `## Candidates — RESOLVED 2026-08-03` and replace the body with the decision table: adopted, declined-unread, and declined-after-gate-check, one line each with its reason. **Correct the count while there** — the block's "Seven scholarly candidates plus one soft-law document" implies an eighth entry that does not exist. It is **seven decisions over ten sources** (nine scholarly works plus one soft-law document; entries 2, 3 and 4 each pair two works).

- [ ] **Step 2: Write PROCESS_LOG entry 66**

Follow the file's existing entry format. Cover:
- The seven candidate decisions and the reason for each.
- **Two findings that reshaped the queue:** §1's novelty claim already survives candidate 3 (it reads "public commentary", not "anecdote"), so candidate 3 attaches at §2.1 only; and the queue verified identifiers but never content, which is why gate checks were added.
- **Culpepper 2011 → 2010**, including that the 2011 traced to a *Perspectives on Politics* book review while ISBN 9780521118590 resolves to Cambridge, 2010.
- **The ECB provenance finding:** rates come from the Frankfurter API, not the ECB directly.
- **The LobbyFacts attribution conflict** and how it was resolved.
- **Three Zotero year discrepancies checked and dismissed** (Culpepper, Hawkins, Lee & Liang) — only Culpepper was a real defect.
- The reference-list sectioning decision (stays flat, because the non-scholarly entries span five classes).
- Final word count and test count.
- **The git incident:** a spec commit swept Session A's staged `REPRODUCE.md` rename because `git commit` commits the whole index. Recovered with `reset --soft` + `commit --only`. The standing rule is now: check for a pre-populated index and use `--only`.

- [ ] **Step 3: Update `HANDOFF.md`**

Re-read it first — Session A also edits it. Mark **Session B closed**. Remove the reference-candidate items, the ECB/LobbyFacts gap, and the Culpepper and sectioning presentation calls from the open lists. Leave the Appendix B replication-repo URL open (post-flip gated). Update the state table's word count, reference count and test count.

- [ ] **Step 4: Final gates**

```sh
python scripts/thesis_wordcount.py | tail -12
python scripts/validate_thesis_registry.py 2>&1 | tail -6
grep -o "—" draft/thesis.md | wc -l
grep -c "^- \*\*" <(sed -n '/^## References/,/^## Appendix A/p' draft/thesis.md)
```

- [ ] **Step 5: Commit**

```sh
git commit --only draft/references.md PROCESS_LOG.md HANDOFF.md -m "thesis: PROCESS_LOG 66 + HANDOFF — reference candidates closed

Seven candidate decisions recorded with reasons, zero left open. Two
reference gaps closed (ECB, LobbyFacts). Culpepper corrected to 2010.
Reference list stays flat.

Co-Authored-By: Claude Opus 5 (1M context) <noreply@anthropic.com>"
git show --stat --format="" HEAD
```

- [ ] **Step 6: File the MemPalace drawer**

Wing `asds_thesis`, room `decisions`. Record the seven decisions, the two queue-reshaping findings, the Culpepper provenance chain, and the ECB retrieval-route finding.

---

## Definition of Done

- All seven candidate decisions recorded with reasons; zero open.
- ECB and LobbyFacts entries exist in all three reference files, with attributions verified live rather than copied.
- Culpepper reads 2010 across live apparatus and working documents; the slide-map row is annotated, not rewritten; no live file still says 2011.
- Every adopted source appears in all three reference files consistently.
- Registry: **0 hard mismatches**. Tests: **500 passed**. Em dashes in `draft/thesis.md`: **33**.
- Word count reported at every step, with no cut made for the target alone.
- Every commit verified with `git show --stat` to contain only its intended paths.
