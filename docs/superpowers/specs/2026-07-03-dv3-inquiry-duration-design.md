# DV3 — Inquiry-Duration Reconstruction (design)

**Date:** 2026-07-03
**Status:** design (pending Sarah's review)
**Scope:** the last unbuilt DV layer. Reconstruct DV3 (regulator-side processing time) for the 19 DPC decisions across the 13 enforcement firm-years, from public sources only, per PROCESS_LOG entry 40 (post-FOI-refusal, B-fallback active).

---

## 1. What DV3 is (per entry 40)

The FOI refusal (entry 40) made complaint-receipt dates unobtainable (they are exactly the excluded records). DV3 was therefore **re-specified**:

- **Primary measure — inquiry duration:** `decision_date − inquiry_commencement_date`, both publicly reconstructable. Measures *regulator-side inquiry duration*, not citizen-side complaint latency.
- **Overlay — complaint/incident latency (where disclosed only):** `decision_date − incident_or_complaint_date`, populated only where a decision or EDPB document discloses a start anchor (e.g. Centric: Dec-2019 incident → Jan-2023 decision ≈ 37 months). Retained so the two readings can be compared where both endpoints exist; never imputed.

DV3 is a **secondary/robustness DV** — the central RQ (does IE footprint predict enforcement count and fine value) rests on DV1/DV2. DV3 adds a discretion-texture reading (how long the DPC took), not a headline result.

## 2. Why a curated cited corpus, not a scraper

Feasibility probe (2026-07-03) established:
- **Decision (end) dates** are already in `enforcement_tracker.csv` (`date` column) and repeated on the DPC decisions database — day-precise.
- **Inquiry-commencement (start) dates** are **not** in any API or listing. They live in prose inside DPC decision PDFs, EDPB binding decisions, and DPC press releases (e.g. Twitter "inquiry commenced 22 January 2019"; TikTok "own-volition inquiry launched September 2021"). The DPC decisions-database listing does **not** carry them.

So the reproducible artifact is a **curated corpus CSV where every date carries a source URL + a verbatim quote** — hand-verifiable against public documents, exactly the pattern the repo already uses for `data/ie/noyb_edpb/edpb_art65_corpus.csv`. "Reproducible" here means *independently verifiable from cited primary sources*, not *re-runnable scraper* (the sources 403 on direct PDF fetch and encode dates in prose, so a scraper would be fragile and no more trustworthy than a cited table).

This is a deliberate, disclosed departure from the lobbying.ie / Orbis pulls (which *are* scriptable) and is the honest model for prose-encoded dates.

## 3. Decision inventory (19 rows, per-decision)

The corpus is **per-decision** (not per-firm-year), keyed by Enforcement Tracker `etid` where available. Reconciles exactly with the panel `dv1_enf_count`.

**Big Tech (14):**
| etid | firm_id | year | controller | decision_date | fine_eur |
|---|---|---|---|---|---|
| ETid-485 | xcorp | 2020 | Twitter International Company | 2020-12-15 | 450,000 |
| ETid-820 | meta | 2021 | WhatsApp Ireland Ltd. | 2021-09-02 | 225,000,000 |
| ETid-875 | meta | 2021 | Facebook Ireland Limited | 2021-10-06 | 0 (intention only) |
| ETid-1094 | meta | 2022 | Meta Platforms Ireland Limited | 2022-03-15 | 17,000,000 |
| ETid-1373 | meta | 2022 | Meta Platforms, Inc. (Instagram) | 2022-09-05 | 405,000,000 |
| ETid-1502 | meta | 2022 | Meta Platforms Ireland Limited | 2022-11-25 | 265,000,000 |
| ETid-1543 | meta | 2023 | Meta Platforms Ireland Limited (Facebook) | 2023-01-04 | 390,000,000 |
| ETid-1578 | meta | 2023 | WhatsApp Ireland Ltd. | 2023-01-19 | 5,500,000 |
| ETid-1844 | meta | 2023 | Meta Platforms Ireland Limited (transfers) | 2023-05-12 | 1,200,000,000 |
| ETid-2032 | bytedance | 2023 | TikTok Limited | 2023-09-01 | 345,000,000 |
| ETid-2461 | meta | 2024 | Meta Platforms Ireland Limited | 2024-09-27 | 91,000,000 |
| ETid-2469 | microsoft | 2024 | LinkedIn | 2024-10-24 | 310,000,000 |
| ETid-2484 | meta | 2024 | Meta Platforms Ireland Limited | 2024-12-17 | 251,000,000 |
| ETid-2584 | bytedance | 2025 | TikTok Technology Limited | 2025-05-02 | 530,000,000 |

**Control cohort (5):**
| firm_id | year | controller | decision_date | fine_eur |
|---|---|---|---|---|
| vodafone_ie | 2021 | Vodafone Ireland Limited | 2021-09-07 | 1,400 |
| boi | 2022 | Bank of Ireland | 2022-04-05 | 463,000 |
| viec | 2022 | VIEC Limited | 2022-12-22 | 100,000 |
| boi | 2023 | Bank of Ireland 365 | 2023 | 750,000 |
| centric | 2023 | Centric Health Ltd. | 2023 | 460,000 |

## 4. Data model

### 4.1 Curated corpus — `data/ie/dpc_decisions/dv3_inquiry_durations.csv`

One row per decision (19). Columns:

| column | type | meaning |
|---|---|---|
| `etid` | str | Enforcement Tracker id where present; blank for control rows without one |
| `firm_id` | str | panel firm_id |
| `year` | int | decision year (panel key) |
| `controller` | str | controller name as in the decision |
| `decision_date` | date (ISO) | end anchor — **curated + cited** (decision-adopted date), cross-checked against tracker |
| `decision_date_src` | url | source for decision_date |
| `commencement_date` | date (ISO) or blank | start anchor (inquiry opening), normalized to a day |
| `commencement_precision` | enum `day`\|`month`\|`` | disclosed granularity of the start anchor; blank if unobserved |
| `commencement_src` | url | source for commencement_date |
| `commencement_quote` | str | verbatim sentence stating the commencement date |
| `incident_date` | date (ISO) or blank | overlay start anchor (breach/incident/complaint), where disclosed |
| `incident_precision` | enum | as above |
| `incident_src` | url | source for incident_date |
| `incident_quote` | str | verbatim sentence |
| `note` | str | edge-case handling, ambiguity, own-volition vs complaint-led |

**Provenance discipline:** every non-blank date has a `*_src` URL and (for commencement/incident) a `*_quote`. Unverifiable → blank (NaN downstream), never guessed. Follows the `feedback_verify_urls` rule: URLs are fetched and confirmed before being written.

### 4.2 Date-precision normalization

Disclosed anchors come at mixed granularity:
- `day` — e.g. "22 January 2019" → use as-is.
- `month` — e.g. "September 2021" → normalize to the **15th of the month** (mid-month), record `precision=month`. At the ~2-year scale of these inquiries a ±15-day placement is immaterial to the duration in days; the flag lets any consumer widen the error bar or drop month-only rows for a sensitivity check.
- unobserved → blank.

Durations are reported in **days**; a `_months` convenience is derivable (`days/30.44`).

## 5. Pipeline — `scripts/collect_dv3_durations.py` (+ assembler hook)

Deterministic, no network at run time (the network work is the one-time curation, captured in the CSV). Pure functions, TDD.

1. `load_corpus()` → read the curated CSV, parse dates, apply precision normalization.
2. `decision_durations()` → per-decision `dv3_inquiry_days = decision_date − commencement_date`; `dv3_complaint_days = decision_date − incident_date` (overlay); NaN where the start anchor is blank. Assert non-negative.
3. `firm_year_dv3()` → roll up per-decision to firm-year:
   - `dv3_proc_days` = **mean** inquiry duration across that firm-year's decisions with an observed commencement (Sarah's fork; the per-decision long table is source of record, so max/median are one line to swap).
   - `dv3_n_decisions_timed` = count of decisions in that firm-year with an observed commencement (transparency on coverage).
   - `dv3_complaint_days` = mean overlay duration where observed (else NaN).
4. **Cross-check gate:** assert each corpus `decision_date` is within ±14 days of the tracker `date` for the same etid (catches a mis-keyed or mis-transcribed decision date). Log any delta.

### 5.1 Integration into panels

`dv3_proc_days` is already a column in both `bigtech_panel.csv` and `control_cohort_panel.csv` (currently all-NaN). Cleanest integration: a **post-merge join on `combined_panel.csv`** so DV3 lands in one place without editing both assemblers:
- `build_combined_panel.py` (or a thin `apply_dv3.py` step after it) left-joins `firm_year_dv3()` onto the combined panel by `(firm_id, year)`, filling `dv3_proc_days` and adding `dv3_n_decisions_timed` + `dv3_complaint_days`.
- The per-decision long table ships alongside as the source of record.

This keeps the two upstream assemblers currency/DV-agnostic (they already emit NaN dv3) and localizes DV3 to the combined stage where analysis happens. Rows without enforcement keep `dv3_proc_days = NaN` (correct — no inquiry).

## 6. Edge cases (documented, not silently handled)

1. **Intention-to-fine notice (ETid-875, Facebook 2021-10-06, €0).** An Article-58 *intention* notice, not a completed inquiry outcome. It carries a `dv1` count in the panel but has no distinct "inquiry duration" in the DV3 sense. Policy: record the row, set `commencement_date` blank with a `note` explaining it is an intention notice → excluded from the firm-year mean (NaN), so meta-2021's `dv3_proc_days` reflects the WhatsApp inquiry only. Disclosed in the note + limitations.
2. **Month-precision starts** — §4.2 (normalize to 15th, flag).
3. **Own-volition vs complaint-led inquiries.** Own-volition inquiries (TikTok, Instagram-child) have no complaint anchor → `incident_date` blank; the primary inquiry-duration measure still applies. Complaint/breach-led ones (Twitter breach, Centric incident) can carry the overlay. Recorded in `note`.
4. **Adopted date vs announcement date.** DPC "decision adopted" date (e.g. TikTok 1 Sep 2023) can differ from the press-release/announcement date (15 Sep 2023) and from the tracker `date`. Use the **decision-adopted date** for `decision_date` where disclosed; the ±14-day tracker cross-check absorbs the small announcement lag.
5. **Undisclosed commencement.** Some decisions may not state an inquiry-opening date in any public source → `commencement_date` blank → that decision contributes no timed duration; if a whole firm-year is undisclosed, its `dv3_proc_days` is NaN. Coverage is reported via `dv3_n_decisions_timed`.

## 7. Tests — `tests/test_collect_dv3_durations.py`

- `test_corpus_schema` — required columns present; every non-blank date has a `*_src`.
- `test_duration_nonnegative` — no decision has commencement after decision.
- `test_precision_normalization` — month-precision "September 2021" → 2021-09-15, flagged.
- `test_firm_year_rollup` — meta-2022 mean over its timed decisions; intention-only row excluded; `dv3_n_decisions_timed` correct.
- `test_tracker_crosscheck` — every etid decision_date within ±14 days of tracker.
- `test_two_pinned_durations` — Twitter (2019-01-22 → 2020-12-15 = 693 days) and TikTok 2023 (2021-09-15 → 2023-09-01 = 716 days) pinned to guard against regressions.
- `test_combined_join` — DV3 lands on combined_panel for enforcement rows; non-enforcement rows stay NaN; row count unchanged (136).

## 8. Reproducibility

- The corpus CSV is the reproducible artifact: every date is independently checkable from its cited URL + quote.
- The pipeline is deterministic and offline (no network at run time).
- `REPRODUCE.md` gains a DV3 stage documenting the curation method, the cited-corpus model, and the ±14-day cross-check.

## 9. Limitations

- **Measures inquiry duration, not complaint latency.** The citizen-side wait (complaint lodgement → decision) is unobservable post-FOI-refusal except via the sparse overlay.
- **Coverage depends on disclosure.** Commencement dates exist only where the DPC/EDPB stated them; undisclosed → NaN, reported honestly via `dv3_n_decisions_timed`.
- **Mixed precision.** Month-only starts carry ±~15-day placement uncertainty (immaterial at 2-year scale; flagged for sensitivity).
- **N is tiny.** 19 decisions, 13 firm-years; several firm-years have a single decision. DV3 is descriptive/robustness texture, not an inferential headline.
- **Rollup choice.** Mean can mask within-year spread (meta-2022 spans a €17M and a €405M inquiry); the per-decision long table is retained so max/median/spread are recomputable.

## 10. Deliverables

1. `data/ie/dpc_decisions/dv3_inquiry_durations.csv` — curated cited corpus (19 rows).
2. `scripts/collect_dv3_durations.py` — deterministic loader + duration + firm-year rollup + tracker cross-check.
3. DV3 join into `combined_panel.csv` (via `build_combined_panel.py` extension or `apply_dv3.py`).
4. `tests/test_collect_dv3_durations.py`.
5. PROCESS_LOG entry (DV3 built), HANDOFF refresh, REPRODUCE.md DV3 stage.
