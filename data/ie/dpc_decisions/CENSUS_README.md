# `dpc_decisions_census.csv` — verified census of concluded DPC decisions (Major 7)

## What this is

A hand-curated, cited corpus of **28 concluded DPC decisions** (2018-01-01 →
2025-12-31) naming any of the 17 target firms (13 `BIGTECH_FIRM_IDS` in
`scripts/bigtech_dv.py` + the four control-cohort firms `boi`/`centric`/
`viec`/`vodafone_ie`) as controller. It is the enumerating artifact behind
DV1/DV2's cross-check claim: previously the repo asserted "every fine in the
tracker matches a DPC decision" without an independent, from-first-principles
enumeration of the DPC's own decisions to check that claim *against*. This
census is that independent enumeration.

**Amended 2026-07-28 (PROCESS_LOG entry 60).** The 2026-07-27 register
re-pull's one candidate miss, `EDPBI:IE:OSS:D:2023:701` (Meta no-violation
complaint decision, 2023-03-29), was ruled unit-consistent and added — the
census grew 27 → 28 rows, `dv1_all` only; adverse DV1 and every fine number
are unchanged. The same amendment corrected the Apple 2024 no-violation date
to 2024-02-28 (decision letterhead; AR2024 prints 29 February 2024, off by
one) and documented the Microsoft 2025-02-20 register label mapping (below).

Every row carries a primary-source URL and a verbatim quote
(`source_url`, `source_quote`); zero rows were dropped for verifiability —
see "Rows below full citation standard" below for the handful that carry
sub-HIGH confidence (date precision, missing inquiry references, or
single-source annual-report provenance).

**Governing unit** (PROCESS_LOG entry 53): a census row = **one concluded DPC
decision** (a statutory inquiry or complaint decision that reached a formal
final decision). Draft stages, amicable settlements, and enforcement notices
implementing an *earlier* decision are not fresh rows — see "Excluded
categories" below.

## Method

Three independent enumerations were reconciled into this one verified
census, keyed by real-world concluded decision:

1. **DPC decisions database** (`dataprotection.ie/en/dpc-guidance/decisions`
   — the paginated public listing, all pages, all years 2018–2025).
2. **DPC annual reports 2018–2025** — all eight reports read in full for
   their concluded/"decisions taken in [year]" tables (two AR2023 editions
   exist; the 2026-02 "ACO1" reprint was used and its page numbers cited).
3. **EDPB Article 60/65 one-stop-shop register** — Irish-LSA entries, used
   only as corroboration (see the register-transparency gap below).

Cross-source conflicts were resolved against primary sources — the DPC's own
decision pages/PDFs and its consolidated **Fines table** (fetched live
2026-07-06, last updated 20/04/2026 per that table, total €4,038,254,500) —
and cross-checked against the repo's existing cited corpora
(`decision_oss_flags.csv`, `dv3_inquiry_durations.csv`) and the GDPR
Enforcement Tracker (`data/eu/enforcement/enforcement_tracker.csv`).
Executed by web-capable subagent fan-out (one subagent per source, a fourth
doing reverse-verification of every candidate row against its cited URL),
controller-verified 2026-07-06 — the same pattern used for the entry-45 DV3
corpus.

**G2 status: CLEAR.** Every row with `fine_eur > 0` (19 rows) maps to a
tracker ETid — verified one-by-one against both the tracker and the DPC's own
Fines table. Two ETids are each shared by exactly 2 rows (the tracker
recorded one combined fine for two decisions announced together):
`ETid-1543` = IN-18-5-5 (Facebook, €210M) + IN-18-5-7 (Instagram, €180M);
`ETid-2484` = IN-18-10-1 (Art-33 breach notification, €11M) + IN-18-11-1
(Art-25 design/default, €240M). This is the same split documented in
`DECISION_SPLITS` (`scripts/bigtech_dv.py`) and is the *only* permitted
ETid-sharing; `scripts/collect_dpc_census.py`'s `reconcile_with_tracker`
imports that constant directly so the two modules cannot drift apart, and
hard-stops on any other repeated ETid.

## `dv1_encoding` — the dual-encoding decision (author + controller, 2026-07-06)

The census contains 5 pure `no_violation` (exoneration) decisions across 5
distinct firm-years (apple-2023, apple-2024, meta-2023, microsoft-2025,
meta-2025; the meta-2023 row was added 2026-07-28, entry 60). This
creates a construct-definition choice for DV1 (enforcement count): does a
decision that finds *no* infringement still count as an enforcement event?

**Decision: dual encoding.** `dv1_encoding` ∈ {`adverse`, `no_violation`}:
- **`adverse`** — fine, reprimand, order, or ban outcomes (23 rows: the 19
  fine rows + 4 non-fine rows that are still adverse — Twitter erasure
  reprimand xcorp-2022, Microsoft reprimand microsoft-2023, Apple reprimand
  apple-2024, Microsoft order microsoft-2025). This is the **primary DV1**
  construct (enforcement-intensity).
- **`no_violation`** — the 5 pure exonerations. Excluded from primary DV1;
  included only in the `dv1_all` robustness construct (all 28 rows,
  scrutiny-output reading: "did the DPC conclude a decision about this firm
  this year," irrespective of outcome).

Fine rows are **always** `adverse` (enforced fail-loud by
`validate_census`). Adopting the census's **concluded-decision** unit
(rather than the repo's prior fine-only DV1 of 15 rows) also adds the 4
adverse-but-fineless rows to DV1 regardless of the no_violation choice —
that fine-vs-decision unit question is logically prior to the no_violation
question, and is the reason DV1 grows from 15 (fine-only) to 23 (adverse) to
28 (`dv1_all`).

## Excluded categories (documented, NOT census rows)

1. **Article-60 amicable settlements** — 236 IE-LSA register entries naming a
   17-firm controller (Google 28, Apple 9, TikTok 5, Meta/WhatsApp ~150,
   Twitter ~30+). These are informal DPC-brokered withdrawals of individual
   Article-77 complaints, register-tagged "Amicable settlement" — no finding
   on the merits, no corrective measure. Excluded by the unit rule. (Google
   Ireland's only appearances in the whole corpus are these amicable
   settlements + ongoing inquiries — zero concluded decisions → `alphabet`
   DV1 = 0.)
2. **EDPB register "Dismissal/Rejection," Apple
   `EDPBI:IE:OSS:D:2024:1095` (2024-01-09).** A Danish Data Protection Agency
   letter to a Danish complainant about call-recording, forwarded through the
   OSS — not a DPC decision (a different SA's Article-77 complaint outcome on
   a different subject-matter than the transparency/erasure decisions in the
   census).
3. **Criminal ePrivacy prosecutions (Vodafone Ireland Limited)** — three
   events, all excluded: 2018-10-22 (€2,000), 2019-07-29 (€4,500), 2023-09-11
   (€500). These are S.I. 336/2011 Reg-13 marketing prosecutions in the
   District Court, **not** s.110 GDPR statutory-inquiry decisions. (Tracker
   `ETid-825`, €1,400, dated 2021-09-07, is the announcement of the 2021
   conviction batch — same criminal-prosecution class, excluded.)
4. **Vodafone 2025 complaint-handling reprimand** (AR2025 pp.27–28) — a
   reprimand issued "as part of its complaint-handling procedures" under the
   amended 2018 Act, a power AR2025 notes was "previously reserved for
   statutory inquiries only." Presented as a case study with **no decision
   date printed** and **not in the AR2025 Final-Decisions table** —
   mechanism-caveated like the Art-66 item below, excluded from census rows.
   `vodafone_ie` DV1 (s.110 decisions) therefore = 0. Flag for controller
   judgment if the DV1 unit is later broadened to "any DPC corrective
   measure."
5. **Meta Article-66 behavioural-ads enforcement notice (November 2023) —
   EXCLUDED; must surface as an analysis-chapter discussion footnote.** This
   stems from an EDPB Article 66(2) urgent binding decision adopted 27
   October 2023 (Urgent Binding Decision 01/2023, requested by the Norwegian
   SA), which the DPC then implemented via an "enforcement notice" banning
   behavioural-advertising processing. It is **not** a fresh s.110 concluded
   DPC decision — it enforces the findings of the *earlier* December-2022
   behavioural-ads decisions (IN-18-5-5/IN-18-5-7, already census rows).
   DPC's AR2023 lists it in the "concluded in 2023" table, but the mechanism
   is an ancillary enforcement notice on existing findings, not a decision
   reaching a formal final decision on new subject-matter. Excluding it
   avoids double-counting the same behavioural-ads infringement already
   captured by the Dec-2022 fine rows. **The author's explicit instruction:
   this exclusion must be surfaced as a discussion footnote in the analysis
   chapter** — it is a real, well-known DPC enforcement action against Meta
   that a reader may expect to see counted, and its absence from DV1 needs an
   explanation on the page, not just in this data README.
6. **Draft-stage events** — e.g. tracker `ETid-875` (Facebook, 2021-10-06,
   "Only intention to issue fine," the €28–36M NOYB draft): a draft of what
   became IN-18-5-5. Already excluded by the repo (entry 53
   `DRAFT_STAGE_EXCLUSIONS` in `scripts/bigtech_dv.py`). Not a census row.
7. **Open/ongoing inquiries** (as at 31 Dec 2025, the DPC held 87 statutory
   inquiries) — e.g. X Internet Unlimited Company (Grok AI training,
   commenced April 2025); TikTok (new EEA-data-in-China inquiry, commenced 4
   July 2025); Meta (2018 access/portability complaint, under Judicial
   Review); Google location-data + RTB/adtech (long-running). None
   concluded → not census rows.

## Completeness limitations

> **Register-transparency gaps (REVISED 2026-07-27; supersedes the
> 2026-07-06/07 version of this block).** The 2026-07-27 evidence-freeze
> re-pull (`data/ie/edpb_archive_2026-07-27/`, git-ignored; tracked manifest
> snapshot at `data/ie/edpb_archive_manifest_2026-07-27.md`) re-tested all
> three claims this block previously made. Results:
>
> 1. *Corruption claim superseded.* The census-time finding "30 of 427
>    IE-LSA entries (7%) corrupted at source, including 8 of the 11
>    special-outcome entries" was a **transfer-layer artifact**, not
>    stored-file corruption. EDPB's delivery stack truncates
>    identity-encoding (non-gzip) fetches, often at exact 64-KiB
>    boundaries; the same URLs fetched with gzip transfer plus retries
>    deliver complete files. The three independent parsers used at census
>    time agreed with each other because they all read the same truncated
>    bytes. Re-pull result: 490 distinct IE-LSA entries (493 listing rows),
>    **487 complete and verified, zero corrupt**; 3 entries remain
>    undeliverable from the register across all clients and two networks
>    (delivery cuts of intact origin objects: the one recovered by hand
>    was an exact byte-prefix match). All three undeliverable decisions'
>    content was recovered by other routes (BD 1/2021 page copy;
>    truncation salvage + EDPB summary; DPC decisions database).
>    **Controller identities of all 13 special-outcome entries are now
>    recovered** — see
>    `edpb_archive_2026-07-27/art60_register/special_outcome_controllers_2026-07-27.csv`.
> 2. *Respondent-name blanking, reframed.* The current register UI exposes
>    no respondent/controller field for any entry; identity requires
>    reading the decision PDFs. With the delivery fix this is now possible
>    (most special-outcome PDFs are image scans; OCR sidecars are in the
>    archive), so the gap is an inconvenience rather than an irrecoverable
>    source defect.
> 3. *Publication-backlog claim superseded.* IE-LSA entries now run
>    through 2025 (e.g. `EDPBI:IE:OSS:D:2025:1659`, register date
>    2025-02-20, Microsoft Ireland Operations Limited), with decision PDFs
>    uploaded 2026-07. The register now independently corroborates 2025
>    census rows that previously rested on AR2025 alone.
>
> **Census cross-check (2026-07-27; reconciliations applied 2026-07-28,
> entry 60).** Of the 13 special-outcome register entries: the census
> already contains the X Corp 2022-04-27 reprimand (register adds a
> compliance-order tag), the Microsoft 2023-11-15 reprimand, and the
> Microsoft 2025-02-20 row. That last row's labels are a **documented
> mapping, not a conflict**: the register facet is "dismissal_of_the_case"
> while the census encodes `no_violation` per AR2025 — but the AR2025 quote
> itself reads "No infringement found. Complaint dismissed in accordance
> with Section 113(2)(a) of the Data Protection Act 2018", i.e. the same
> statutory dismissal-on-no-infringement the register tags; the census
> keeps `no_violation` (outcome substance) with this mapping on record.
> The Apple `2024:1140` "no sanction" entry is the census Apple
> no-violation row: the one-day date discrepancy was resolved 2026-07-28
> in favour of the decision letterhead (28 February 2024, archived PDF +
> OCR) and the census row's date and source were corrected accordingly
> (AR2024's "29 February 2024" is off by one). The Danish Apple dismissal
> `2024:1095` remains excluded category 2 above. Six entries name
> non-target controllers (Airbnb Ireland UC ×6 — all Berlin/BfDI-channel
> complaint decisions — and Ryanair DAC), outside the census target set.
> **The one candidate census miss is now IN the census:**
> `EDPBI:IE:OSS:D:2023:701`, a **Meta Platforms Ireland Limited
> no-violation complaint decision adopted 2023-03-29** (s.113(2)(a)
> dismissal on a finding of no infringement, Article-60 procedure printed
> in the decision text). Same decision class as census rows xcorp
> 2022-04-27 and microsoft 2023-11-15; ruled unit-consistent and added
> 2026-07-28 (entry 60). It enters `dv1_all` only (27 → 28); adverse DV1
> and every fine number are unchanged. Conversely, four census non-fine
> rows (Apple 2023-11-15 and 2024-03-07, Meta 2025-08-05, Microsoft
> 2025-09-01) have no special-outcome register entry, so the register
> remains incomplete relative to the census's primary sources. The
> census's multi-source design (DPC decisions database + Fines table +
> annual reports primary, register as corroboration) stands, with the
> register upgraded from "largely unusable for special outcomes" to
> "usable, corroborating, and — uniquely for 2023:701 — row-contributing".

> **Annual-report coverage.** All eight DPC annual reports (2018–2025) were
> ultimately obtained and read; AR2022 and AR2025 initially failed with
> repeated mid-transfer connection resets and were recovered on later
> retries, with byte counts verified against Content-Length. The
> concluded/"decisions-taken-in-[year]" tables were read in full for every
> year; ongoing-inquiry side-lists for 2020, 2023 and 2024 were grep-scoped
> rather than exhaustively enumerated (they do not affect the
> concluded-decision census). Two AR2023 PDF editions exist (an original
> 2024-05 release and a 2026-02 "ACO1" reprint); the reprint was used and
> page-number citations key to it.

> **Non-fine decision visibility.** The DPC's online decisions database
> publishes only a subset of concluded decisions (it omits, in particular,
> no-violation outcomes and some reprimand-only outcomes). Four of the nine
> non-fine census rows (the Apple November-2023 no-violation and all three
> 2025 Microsoft/Meta outcomes) are sourced solely from the annual-report
> Final-Decisions tables, which give month-or-day and articles but no
> inquiry reference — their `dpc_ref` is `UNKNOWN` and, for the Apple
> November-2023 row, `adopted_date` is month-precision only. Two further
> non-fine rows (Meta 2023-03-29, Apple 2024-02-28) are sourced from the
> DPC's own decision documents as published in the EDPB Article 60
> register (2026-07-27 archive); the Meta row appears in neither the
> online decisions database nor any annual-report Final-Decisions table.

## Rows below full citation standard (flagged, not silently included)

All 28 rows are retained, but the following carry sub-HIGH confidence and are
flagged for reader/controller judgment. **Zero rows were dropped** — these
flags concern date precision, missing inquiry references, and single-source
provenance, not verifiability of the decision's existence.

| row | issue |
|---|---|
| Apple no-violation `2023-11-15` | AR2023 table prints **month only** ("November 2023"); the day-of-month in the CSV is a placeholder copied verbatim from the verified census — treat `adopted_date` as month-precision for this row. No inquiry ref; not in the online decisions database. |
| Meta no-violation 2025-08-05; Microsoft no-violation 2025-02-20; Microsoft order 2025-09-01 | Sole source = AR2025 Final-Decisions table. Day-precise and quoted, but not independently corroborated in the online decisions database. `cross_border_flag` is inferred (no explicit Article-60 quote per row). 2026-07-28 update: the Microsoft 2025-02-20 row is now register-corroborated (`EDPBI:IE:OSS:D:2025:1659`, matching date; register facet "dismissal_of_the_case" — label mapping documented in the census cross-check block above); the other two remain AR2025-only. |
| Meta no-violation 2023-03-29 (added 2026-07-28, entry 60) | Sole source = the DPC decision document as published in the EDPB Article 60 register (`EDPBI:IE:OSS:D:2023:701`; image-scan PDF, OCR sidecar in the 2026-07-27 archive). Absent from the online decisions database and every annual-report Final-Decisions table. Complaint reference redacted in the published document → `dpc_ref = UNKNOWN`. Date and outcome are day-precise from the decision letterhead and operative paragraphs. |
| Meta token-breach pair, `IN-18-10-1` / `IN-18-11-1` | The DPC Fines table lists "12/12/2024 and 17/12/2024" for the pair without mapping a date to each reference; the dedicated decision page states both were adopted 12 December 2024. `adopted_date = 2024-12-12` is used for both (per the dedicated page); a ±5-day per-reference ambiguity is not resolved. Does not affect fine totals or DV1/DV2. |
| Twitter erasure reprimand 2022-04-27; Apple reprimand 2024-03-07; Microsoft reprimand 2023-11-15 | **No DPC inquiry reference printed** on any of the three decision pages — `dpc_ref = UNKNOWN` for all three. |
| Twitter TIC 2020 fine (`IN-19-1-1`) | Fine denominated **USD $500,000**; the €450,000 in `fine_eur` is the DPC's own printed estimate, not a fixed FX conversion. Flag for any EUR-denominated DV join that assumes a consistent conversion methodology across rows. |

## How it's consumed

`scripts/collect_dpc_census.py`:
- `load_census(path=CENSUS) -> pd.DataFrame` — reads the CSV (skipping the
  `#`-comment provenance block), fills blank `in_tracker` with `""`.
- `validate_census(df)` — schema, citation completeness, `outcome_type` and
  `dv1_encoding` vocabulary, fine-rows-must-be-adverse, known `firm_id`,
  parseable dates, and a duplicate-`dpc_ref` guard that **exempts the
  `UNKNOWN` sentinel** (9 rows legitimately share it — see "dpc_ref" note in
  the CSV header — while any other repeated real reference is a genuine
  data error).
- `reconcile_with_tracker(census, tracker) -> pd.DataFrame` — G2 gate: any
  fine row without a tracker ETid hard-stops (DV2 invariant broken, escalate
  to Sarah); any tracker ETid claimed by the census but absent from the
  tracker snapshot hard-stops; any ETid shared by more than one fine row
  must be one of the two `DECISION_SPLITS` entries (imported from
  `scripts/bigtech_dv.py`) with a matching row count, or the pipeline stops.

Tests: `tests/test_dpc_census.py` (fixture-level validator/reconciler
behaviour + real-corpus pins: 28 rows, 19 fine, 4 adverse non-fine, 5
no_violation, and a live reconciliation against the committed tracker
snapshot).
