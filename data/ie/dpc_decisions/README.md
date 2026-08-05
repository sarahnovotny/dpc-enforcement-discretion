# `data/ie/dpc_decisions/` — DV3 inquiry-duration corpus + ctl3 OSS-flags corpus

## What's here

`dv3_inquiry_durations.csv` — a hand-curated, cited corpus of the **20 DPC
enforcement decisions** (15 Big Tech + 5 control-cohort) across the 13
enforcement firm-years, used to reconstruct **DV3 (processing time)**.

`decision_oss_flags.csv` — a sibling hand-curated, cited corpus, one row per
**Big Tech decision counted in DV1** (15 rows; the two ETid-1543 split rows
disambiguated by `inquiry_ref`), flagging whether each is an **Article-60
cross-border / one-stop-shop (OSS) decision** (`oss=1`) or purely domestic
(`oss=0`), used to populate `ctl3_oss_share`. Curated and verified 2026-07-04
against live-fetched DPC decision pages/PDFs (`dataprotection.ie`) — direct
`edpb.europa.eu` PDF fetches 403'd/aborted throughout, so every citation is a
`dataprotection.ie`-hosted decision page or final-decision PDF instead. **All
15 decisions verified `oss=1`** (each carries an explicit "Article 60" /
"Concerned Supervisory Authorities" / "cross-border processing" quote — never
inferred from an EDPB Binding Decision number alone). See
`scripts/collect_oss_flags.py` and the design spec:
`docs/superpowers/specs/2026-07-04-ctl-batch-design.md` §2.

DV3 was re-specified after the DPC FOI refusal (PROCESS_LOG entry 40) to
`decision_date − inquiry_commencement_date` (regulator-side inquiry duration),
with a `complaint/incident → decision` overlay where a public document discloses
a start anchor. See the design spec:
`docs/superpowers/specs/2026-07-03-dv3-inquiry-duration-design.md`.

## Why a curated corpus (and what "reproducible" means here)

Decision (end) dates are in the Enforcement Tracker, but **inquiry-commencement
(start) dates live only in prose** inside DPC decision PDFs, EDPB binding
decisions, and DPC press releases — not in any API, and not in the DPC
decisions-database listing. So the reproducible artifact is this corpus, where
**every date carries a `*_src` URL and a `*_quote`** (verbatim sentence from that
source). Reproducibility = *independently verifiable from cited primary sources*,
not a re-runnable scraper. This mirrors the repo's `edpb_art65_corpus.csv`.

Every date was verified against a primary source (dataprotection.ie /
edpb.europa.eu, or the decision PDF text) on 2026-07-03 before entry. Unverifiable
or undisclosed anchors are left **blank** (→ NaN downstream), never guessed.

## Columns

| column | meaning |
|---|---|
| `etid` | Enforcement Tracker id (Big Tech rows); blank for controls (curated from decision PDFs) |
| `firm_id`, `year`, `controller` | panel keys + controller name |
| `decision_date` (+`_src`) | decision-**adopted** date (true end of inquiry), cited. Blank for the one intention-notice row (ETid-875) |
| `commencement_date`, `commencement_precision` (+`_src`, `_quote`) | inquiry-opening date; `day`/`month`/`year`; blank = not disclosed / not applicable |
| `incident_date`, `incident_precision` (+`_src`, `_quote`) | overlay start (complaint/breach/incident); blank where none or no single anchor |
| `note` | edge-case handling, own-volition vs complaint-led, discrepancies, caveats |

## How it's consumed

`scripts/collect_dv3_durations.py` reads this file, computes per-decision
durations (`day`-normalized; month→15th, year→1 Jul), rolls up to firm-year
(`dv3_proc_days` = **mean** of that firm-year's timed decisions; long table is
the source of record), cross-checks each `decision_date` against the tracker
(±21 days), and `apply_dv3()` projects it onto `combined_panel.csv`. Tests:
`tests/test_collect_dv3_durations.py`.

## Coverage & known gaps (as of 2026-07-03)

- 15 of 20 decisions have an observed commencement → **11 of 13 firm-years** get
  a `dv3_proc_days`.
- NaN by design: **boi-2022** (IN-19-9-5, no commencement disclosed);
  **vodafone_ie-2021** (a criminal *prosecution* under the ePrivacy Regs, not a
  s.110 inquiry).
- No commencement, excluded from their firm-year mean: **ETid-1094**
  (twelve-breaches), **ETid-2484** (token breach). **ETid-875** is an
  intention-to-fine notice (draft stage), carried for the decision count but
  contributing no duration.
- **ETid-1844** (€1.2B transfers) was **stayed by the High Court Aug 2020 →
  20 May 2021 (~9 mo)**; the raw duration overstates active regulator time (see
  its `note`).
- **2026-07-03**: ETid-1543 split into IN-18-5-5 + IN-18-5-7 rows
  (`DECISION_SPLITS`, spec 2026-07-03-tidyup); meta-2023 `dv3_n_decisions` =
  panel `dv1` = 4.
