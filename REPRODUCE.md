# Reproducing the thesis

How to regenerate every number in `draft/thesis.md` from the committed data.

*Last updated: 2026-08-05.*

Everything named in this file exists on disk today, and every command runs. Nothing here
is superseded, planned, or historical. The record of how the pipeline got to this state,
including the parts that were designed and then built differently or not at all, is in
[`REPRODUCE_HISTORY.md`](REPRODUCE_HISTORY.md). You do not need that file to reproduce
anything.

Read this one top to bottom. **Parts 1 to 3 need nothing but this repository and a Python
interpreter.** They contain no network calls and no subscription data, and they produce
every number the thesis reports. Parts 4 and 5 are gated, and each gate is stated before
you reach it.

---

## Which path are you on?

Two things divide replicators: whether you hold the Orbis exports, and whether you intend
to re-collect from live sources. Run this to find out which applies to you:

```bash
test -f data/ie/orbis/2026-07-02_bigtech_batch46/bigtech_orbis_tidy.csv \
  && echo "FULL — Parts 1 to 4 all run" \
  || echo "PUBLIC SNAPSHOT — Parts 1 to 3 run; Part 4 needs an Orbis subscription"
```

| Path | You have | Run | Skip |
|---|---|---|---|
| **Public snapshot** | this repository | **Parts 1, 2, 3** | Parts 4, 5 |
| **Full archive** | Orbis exports (private repo or institutional pull) | Parts 1, 2, 3, **4** | Part 5 |
| **Refresh** | Orbis *and* a deliberate decision to move the numbers | Parts 1 to 5 | — |

The public-snapshot path is not a reduced reproduction. **Every result in the thesis comes
out of Parts 1 to 3**, because the estimation layer runs from the committed panels. Part 4
rebuilds those panels from the Orbis exports the licence forbids redistributing; it is a
provenance step, not a results step.

---

## Quick start

The panels and results are committed. To confirm the thesis reproduces without touching
any external source:

```bash
source .venv/bin/activate
python scripts/run_three_spec_analysis.py    # ~97 s, regenerates the results grid
python scripts/report_power_framing.py
python scripts/ie_rw_multiplicity.py
git status --short outputs/                  # expect: no .md changes
```

**Byte-identical `.md` output is the reproduction claim.** Every rendered table under
`outputs/ie/` regenerates character for character, and every number the thesis cites is
read from those tables. The estimation layer is deterministic at seed 20260704 and
regenerates from the committed panels.

Two CSVs, `three_spec_results.csv` and `three_spec_h2_companion.csv`, may additionally show
as modified. That is expected on any environment other than the one the committed files
were written from. It is confined to eleven random-effects GEE p-values, it changes nothing
that is reported, and the bound is given under
[Reproducibility validation](#reproducibility-validation).

---

## Environment

- **Python** 3.12
- **Create and activate**: `python3.12 -m venv .venv && source .venv/bin/activate`
- **Install**: `pip install -r requirements.txt`

**External credentials: none required to reproduce.** Every source the pipeline reads in
Parts 1 to 3 is committed to this repository. The one commercial source is **Orbis**
(Bureau van Dijk / Moody's), reached through Trinity College Dublin's library licence, and
it is needed only for Part 4.

The pinned dependency list is [`requirements.txt`](requirements.txt). One pin is load-bearing:

```
wildboottest == 0.3.2        # HARD PIN. ie_three_spec.ols_wcb_pvalue targets 0.3.2's
                             # numba-jitted cluster path (WildboottestCL.get_denom, which
                             # needs a numeric not object cluster array) and its
                             # param-indexed output frame (out.loc[coef, "p-value"]).
                             # An untested newer release could change either silently.
```

Playwright plus Chromium is optional and belongs to Part 5 only. Two collectors can use it:
the Enforcement Tracker's fallback scraping path, and IntegrityWatch, whose plain-HTTP path
no longer returns data (see Part 5.1). Nothing in Parts 1 to 4 needs a browser.

**Verify before running anything:**

```bash
python -c "import pandas, numpy, scipy, statsmodels, patsy, matplotlib, requests, bs4, lxml, openpyxl, python_calamine, pdfplumber, pptx, PIL, jupyter, tabulate, wildboottest, pytest; print('ok')"
```

Expected output: `ok`.

**If a fresh install misbehaves, use the lockfile.** Every package except `wildboottest` is
pinned `>=` with no upper bound, so a normal install picks up whatever is current. The
2026-08-03 validation run drew pandas 3.0.5 against a `pandas>=2.3` line, a major-version
jump, and everything still worked. That was luck rather than design.

```bash
pip install -r requirements-lock.txt    # exact pins from the validated environment
```

[`requirements-lock.txt`](requirements-lock.txt) is a `pip freeze` of the venv the
validation register below was measured in. Frozen on macOS arm64; on another platform
install from `requirements.txt` and check the versions that matter against the register.

It is deliberately **not** a freeze of the environment the committed artifacts were written
from. Those are two different environments, and 64 of the lockfile's 130 pins differ
between them. Installing either reproduces every reported number. Only the
artifact-generating environment also reproduces the two CSVs byte for byte. Both are listed
under [Reproducibility validation](#reproducibility-validation).

---

## Directory layout

```
.
├── README.md · CLAUDE.md · PROCESS_LOG.md · DATA_SOURCES.md   # orientation, decisions, provenance
├── REPRODUCE.md                      # this file
├── REPRODUCE_HISTORY.md              # how the pipeline got here; not instructions
├── LICENSE · CITATION.cff · requirements.txt
├── draft/
│   ├── thesis.md                     # the dissertation
│   ├── thesis_numbers.md             # every numeric claim, mapped to its artifact
│   └── references.md                 # reference list plus open candidates
├── data/
│   ├── eu/                           # EU-27 backdrop (backs thesis Section 3)
│   │   ├── enforcement/ eurostat/ wgi/ lobbying/ corporate_presence/ orbis/ manual/
│   │   └── processed/EU27_panel.csv
│   └── ie/                           # IE firm-year pipeline (backs Sections 4 to 6)
│       ├── orbis/                            # all IE Orbis captures: <date>_<description>/
│       │   ├── 2026-05-18_verification_repull/  # cohort entity-set verification
│       │   ├── 2026-07-02_bigtech_batch46/      # IV1/IV3 source of record, 46 entities
│       │   └── 2026-07-02_controls_eur/         # control turnover, EUR
│       ├── cro/linkedin_477441/              # hand-extracted CRO gap-fill
│       ├── cro/core_absence_check_2026-07-06/
│       ├── cso/ lobbying_ie/ manual/ guo_public/ dpc_capacity/
│       ├── dpc_decisions/                    # census, DV3 durations, OSS flags
│       ├── dpc_foi/                          # FOI request and refusal
│       ├── noyb_edpb/edpb_art65_corpus.csv
│       ├── edpb_archive_2026-07-27/          # evidence freeze (git-ignored, manifest tracked)
│       ├── legal_pages_archive_2026-07-29/   # evidence freeze (git-ignored, manifest tracked)
│       └── processed/                        # bigtech_panel · control_cohort_panel · combined_panel
├── scripts/                          # collectors, assemblers, estimation, document checks
├── tests/                            # 501 tests
├── outputs/
│   ├── preliminary_ols.md            # EU-27 results, cited by Section 3
│   └── ie/                           # three_spec_* — the thesis results
├── docs/superpowers/specs/           # design specs, dated
├── notebooks/                        # eu_01_eda.ipynb, eu_02_ols.ipynb
├── figures/ · presentations/ · proposals/ · instructions/
└── private_notes/                    # git-ignored scratch (reviews, triage)
```

---

# Part 1 — Estimation

**Backs thesis Section 5 and Appendix D. Runs from the committed panels; no Orbis, no network.**

Pooled, firm-FE plus year-FE, and random effects, run side by side. PPML primary. Score
wild-cluster bootstrap for inference (Kline & Santos 2012), with Webb and Rademacher
weights (MacKinnon & Webb 2018).

Run in this order. The multiplicity module reads the committed grid, so it must come after
the driver.

```bash
python scripts/run_three_spec_analysis.py    # ~97 s, seed 20260704, deterministic
python scripts/report_power_framing.py       # per-SD and per-IQR rate-ratio CIs, MDE
python scripts/ie_rw_multiplicity.py         # ~4 s, Romano–Wolf step-down
```

The driver prints `primary grid: 72 rows; robustness ladder: 120 rows; H2 companion: 38 rows`.

| Output | What it holds |
|---|---|
| `outputs/ie/three_spec_primary.md` | headline grid plus verdicts |
| `outputs/ie/three_spec_results.csv` | machine-readable grid, 192 rows |
| `outputs/ie/three_spec_robustness.md` | ladder R1 to R24, 118 estimated cells |
| `outputs/ie/three_spec_h2_companion.{md,csv}` | ctl2 capacity coefficients, 38 fits |
| `outputs/ie/three_spec_power.md` | equivalence bounds and the underpowered-null verdict |
| `outputs/ie/three_spec_multiplicity.{md,csv}` | Romano–Wolf, 35-cell family |
| `outputs/ie/three_spec_change_log.md` | cell-by-cell old to new diff, hand-written |

Expected headline from the multiplicity run: family N = 35, minimum adjusted p **0.5653**,
the grid's smallest unadjusted p 0.0361 adjusting to **0.8164**, the confirmatory cell
0.5103 to **0.9992**. Nothing survives.

Two things to know before changing the seed. DV2 enters every model in **EUR millions**,
set in `ie_three_spec.DV_TRANSFORMS` at design-build time; the panel CSV is untouched.
PPML slopes and the score-WCB statistic are exactly invariant to this scaling, which a
dedicated regression test pins. Separately, `ie_rw_multiplicity.py` checks its shared-draw
p-values against the grid's own with a 0.02 tolerance; the committed run's worst
disagreement is 0.0171, which is Monte-Carlo noise rather than misalignment. A re-run at a
different seed could trip that guard with nothing actually wrong. Diagnose before widening it.

---

# Part 2 — Checks

**Two different kinds of check, neither needing Orbis or the network.** 2.1 asks whether
the *document* is internally consistent; 2.2 asks whether the *repository* is intact. They
are independent — a green suite says nothing about the thesis text, and a clean registry
says nothing about the code.

## 2.1 Document checks

Validates `draft/thesis.md` against its own numbers registry and the page budget. Runs from
the committed draft and outputs.

```bash
python scripts/thesis_wordcount.py           # body 10,758 / abstract 322
python scripts/validate_thesis_registry.py   # 162 rows / 177 fragments
./scripts/build_thesis_pdf.sh                # A4 47 pp + 1 pp abstract; fails on dropped glyphs, >5pt overflow, or a 2-page abstract
```

`thesis_wordcount.py` **exits 1 by design.** The body is over the 10,000-word limit and
the overage is an accepted author decision (PROCESS_LOG entry 65), not a defect.

`validate_thesis_registry.py` checks that every quoted fragment in `draft/thesis_numbers.md`
still appears in `draft/thesis.md`. Expect `0 hard mismatches, 4 soft drift`. It exits 0.
Normalization folds quote glyphs, dashes, markdown emphasis, escaped punctuation such as
`GNI\*`, and whitespace, and honours the registry's `…` elision by requiring segments to
appear in order. **Case is deliberately not folded** for pass or fail. Rows 29, 68, 82 and
89 have carried soft drift since before the script existed and are pinned as the baseline
so new drift is visible.

Run the registry check after any edit to `draft/thesis.md`.

## 2.2 Repository test suite

```bash
python -m pytest tests/ -q
```

This is the deep counterpart to the import one-liner in [Environment](#environment), and it
is **not** a document check. It exercises the whole repository — collectors, assemblers, DV
encoding, the estimation module and the document scripts — so it spans every Part rather
than belonging to one. Run it to confirm the codebase is intact, and after any change to it.

Reproducing the reported numbers does not depend on it: Parts 1 and 3 run green either way.

**It reports differently on the two paths, and both are green:**

| Path | Expected | Runtime |
|---|---|---|
| Public snapshot | `463 passed, 38 skipped` | ~5–7 min |
| Full archive | `501 passed` | ~5–7 min |

The 38 are the tests that read Orbis exports. `tests/conftest.py` turns a
`FileNotFoundError` raised under an `orbis/` directory into a skip carrying the reason, so
the public-snapshot suite states plainly that those tests need a subscription rather than
failing as if the code were broken. The hook is scoped to `orbis/` paths, so a genuine
missing-file bug anywhere else still fails loudly. **A failure in this suite is a real
failure on either path.**

---

# Part 3 — The offline data layer

**Backs thesis Section 3 and the variable definitions in Section 4. No Orbis, no network.**

## 3.1 The method that governs the IE half

Several inputs are **curated cited corpora, not scrapers**. The underlying facts live in
prose inside decision PDFs and annual reports, so there is nothing to parse. Each corpus
is a CSV where every value carries a source URL fetched at curation time plus a verbatim
quote, and anything unverifiable stays blank rather than guessed. A deterministic offline
loader joins it onto the panel.

| Corpus | Feeds | Rows |
|---|---|---|
| `data/ie/dpc_decisions/dpc_decisions_census.csv` | DV1, DV2 | 28 concluded decisions |
| `data/ie/dpc_decisions/dv3_inquiry_durations.csv` | DV3 | 20 decisions |
| `data/ie/dpc_decisions/decision_oss_flags.csv` | ctl3 | 19 Big Tech decisions, the panel DV1 count |
| `data/ie/dpc_capacity/dpc_capacity.csv` | ctl2 | 8 years |
| `data/ie/guo_public/guo_size_public.csv` | ctl1 | 97 firm-years |
| `data/ie/cro/linkedin_477441/linkedin_477441_financials.csv` | IV1, IV3 gap-fill | 8 targets |
| `data/ie/noyb_edpb/edpb_art65_corpus.csv` | DV2_draft, R24 | Article 65 set |

Re-running a loader does not re-verify a corpus. Verification is documented per directory
in its `README.md`. The two corpus loaders run offline:

```bash
python scripts/collect_dpc_capacity.py     # curated corpus loader (ctl2)
python scripts/collect_oss_flags.py        # curated corpus loader (ctl3)
```

## 3.2 Validate the census

```bash
python scripts/collect_dpc_census.py
```

A local validator, not a collector. No network. It reads the committed census against
`enforcement_tracker.csv` and prints the reconciliation verdict. Expected:

```
Census: 28 rows (19 fine, 23 dv1_encoding=adverse, 5 dv1_encoding=no_violation).
G2 reconciliation: clear.
```

A tracker-missing **fined** decision is a hard stop by design. Zero here.

## 3.3 EU-27 backdrop

The thesis cites these outputs: the €5.93 billion EU-27 fine total, Ireland's 68% share,
France at 14%, Spain's 1,043 actions, the 189 country-years, and the seven specifications
that did not support suppression at country level. See `draft/thesis_numbers.md` rows 99 to
105, 125 and 127.

```bash
python scripts/assemble_eu_panel.py            # ~3 s  → data/eu/processed/EU27_panel.csv (216 × 28)
python scripts/eu_run_preliminary_ols.py       # ~10 s → outputs/preliminary_ols.md
python scripts/eu_eda_timeseries_ie_split.py   # ~5 s  → figures/enforcement_timeseries_ie_split.png
```

`eu_run_preliminary_ols.py` is deterministic. Expect byte-identical reruns unless
statsmodels changes its pinv solver; the one known exception is recorded under
[Reproducibility validation](#reproducibility-validation).

One maintenance trap: `eu_eda_timeseries_ie_split.py` carries a hardcoded 23-entry alias
list for classifying Irish fines as cross-border or domestic, and **the same list is
inlined in `assemble_eu_panel.py`**. Edit one, edit both.

Sanity check:

```bash
python -c "
import pandas as pd
p = pd.read_csv('data/eu/processed/EU27_panel.csv')
print(f'Shape: {p.shape}')
print(f'Total fines: {p.fine_count.sum():,}')
print(f'Total value: €{p.fine_total_eur.sum():,.0f}')
"
```

Expected: `(216, 28)` · `2,900` · `€5,931,744,590`.

## 3.4 Combined panel

`build_combined_panel.py` reads the two committed panels, so it runs on the public-snapshot
path even though the panels it joins are themselves rebuilt in Part 4:

```bash
python scripts/build_combined_panel.py          # → combined_panel.csv (136 × 42)
```

It applies DV3, then ctl2, then ctl3, in that order. Fail-loud invariants hold across the
join: control columns are a subset of Big Tech columns, `firm_id` sets are disjoint,
currency is EUR everywhere, and `sample` is one of `control` or `bigtech`.

**This is the end of the ungated path.** Everything the thesis reports has now been
regenerated.

---

> ## ⚠ Orbis gate
>
> **Part 4 needs the Orbis exports.** They are subscription data (Bureau van Dijk /
> Moody's, via the TCD/IReL licence) and `scripts/build_public_snapshot.py` excludes them
> from the public snapshot — under **both** `data/eu/orbis/` and `data/ie/orbis/`. Derived
> panel columns ship; raw exports and entity-level tidies do not.
>
> On the public-snapshot path every command in Part 4 exits 1 with a `FileNotFoundError`
> under an `orbis/` directory. That is the licence working as intended, not a broken
> pipeline. **Stop here** — Parts 1 to 3 have already produced every reported number.
>
> Continue only with the private repository or institutional Orbis access.

---

# Part 4 — Rebuilding the panels from Orbis

**Gated on the Orbis exports.** This is the provenance layer: it rebuilds the panels that
Parts 1 and 3 consume as committed inputs.

## 4.1 The Orbis pull (manual, authenticated)

Not scriptable, because it is an authenticated GUI export. Already committed to the private
repository; repeat only to refresh.

Drive an authenticated debug-Chrome session over CDP (`localhost:9222`) with Playwright
`connect_over_cdp`. Fresh search → **Identifiers ▸ BvD ID number** → paste the 46 IE BvD
IDs → **VIEW RESULTS** → load the saved view `BigTech IE panel EUR 2018-2025` (absolute
years 2018 to 2025, EUR at each closing date, thousands) → **Excel → Export → Download**.

Output: `data/ie/orbis/2026-07-02_bigtech_batch46/bigtech_ie_batch46_2026-07-02.xlsx`. The 46 IDs,
the saved-view spec, and the negative findings for LinkedIn `IE477441`, Snap and Alibaba
are recorded in that directory's `README.md` so the pull is repeatable by hand.

Data cleaning:

```bash
python scripts/collect_bigtech_orbis.py    # xlsx → bigtech_orbis_tidy.csv (368 rows, 46 entities, EUR)
```

## 4.2 Rebuild the IE panels

Run in this order. Each is idempotent and offline once the exports are present.

```bash
python scripts/assemble_bigtech_panel.py        # → bigtech_panel.csv (104 × 39)
python scripts/assemble_ie_control_panel.py     # → control_cohort_panel.csv (32 × 26)
python scripts/build_combined_panel.py          # → combined_panel.csv (136 × 42)
```

The adoption-year variants feed robustness rung R21 only. Announcement year stays primary
everywhere else.

```bash
python scripts/assemble_bigtech_panel.py --year-basis adoption \
    # → bigtech_panel_adoption.csv
python scripts/build_combined_panel.py \
    --bigtech-panel data/ie/processed/bigtech_panel_adoption.csv \
    --output data/ie/processed/combined_panel_adoption.csv \
    --year-basis adoption
```

## 4.3 EU-27 corporate presence

Orbis EU-27 corporate presence is a manual export. Post-process with:

```bash
python scripts/process_orbis.py     # ~1 s
python scripts/validate_orbis.py    # ~1 s
```

These read `data/eu/orbis/Export 16_04_2026 22_01.csv` and `bigtech_eu_subsidiaries.csv`,
both excluded from the public snapshot. `subsidiaries_country_totals.csv`, the country-level
aggregate that `assemble_eu_panel.py` actually reads in Part 3.3, **does** ship — which is
why Part 3.3 runs without this step.

## 4.4 Control-cohort verification

The cohort's Orbis entity set was verified against an independent authenticated re-pull
(`data/ie/orbis/2026-05-18_verification_repull/`). The four corporate-group exports are
committed in the private archive. The public snapshot excludes them; the directory's README
ships and carries the method, the seed IDs and the zero-mismatch finding.

```bash
python scripts/build_controls_combined.py    # 4 xlsx exports → controls_combined.csv
python scripts/diff_controls_vs_cohort.py    # → controls/DISCREPANCY_REPORT.md
```

Result: **zero cohort-only mismatches** across all four firms. The re-pull is a strict
superset of the recorded cohort. Deduplication is on unique BvD identifier, never on
legal-name string.

The Centric gap-fill (`data/ie/orbis/2026-05-19_centric_gapfill/centric_financials.csv`) supplies
IV1/IV3 for three Centric operating entities absent from the manual pull. It **never
overwrites** `data/ie/orbis/2026-05-04_cohort_pull/`; the assembler reads the primary first and the gap-fill only
for cells the primary lacks, tagging those rows `iv_source = gapfill_2026-05-19`. Two of
the entities switched to abridged accounts after FY2018 under the Companies Act 2014 small
and micro exemption, which Orbis cannot surface, so 2019 to 2025 stay `n.a.` rather than
imputed.

## 4.5 Apple C1-dedup robustness

```bash
python scripts/robustness_apple_c1.py    # → outputs/ie/apple_c1_dedup_robustness.{csv,md}
```

Compares sum-all against ex-AOI (`IE076941`). The panel is unchanged by this; the output
is the sensitivity record cited in the limitations below.

---

> ## ⚠ Live-source gate
>
> **Part 5 re-collects from live sources, and that legitimately moves numbers.** The
> committed snapshots are the dated source of record; every panel number in Parts 1 to 4
> regenerates from them offline.
>
> Do not run Part 5 to reproduce. Run it only to deliberately refresh a source — then
> regenerate all three panels, re-run the suite, and file a PROCESS_LOG supersession entry
> for any changed value.

---

# Part 5 — Refreshing from live sources

## 5.1 EU-27 collectors

```bash
python scripts/collect_eurostat.py                 # ~30 s  → data/eu/eurostat/
python scripts/collect_wgi.py                      # ~10 s  → data/eu/wgi/
python scripts/collect_eu_enforcement_tracker.py   # ~5 s   → data/eu/enforcement/
python scripts/collect_lobbyfacts.py               # ~2 min → data/eu/lobbying/ (see caveat)
python scripts/collect_eu_lobbyfacts_history.py    # ~30 s  → lobbyfacts_history.csv
python scripts/collect_sec_exhibit21.py            # ~30 s  → data/eu/corporate_presence/
```

> **`collect_eu_enforcement_tracker.py` will refresh the snapshot, and that moves Section 3.**
> The committed file is the 2026-04-19 pull the thesis is pinned to. Re-running it collects
> the register as of today.

> **`collect_lobbyfacts.py` exits 0 even when its IntegrityWatch fetch fails.** As of
> 2026-08-05 the endpoint discovery dead-ends ("No API endpoint found") and the script
> saves `integritywatch_page.html` for manual inspection instead of data, then reports
> success. The LobbyFacts datacard half still works. The committed
> `bigtech_commissioner_meetings.csv` and `integritywatch_organizations.csv` — the files
> `assemble_eu_panel.py` actually reads — are therefore **not currently refreshable by this
> command**. Check `git status data/eu/lobbying/` after running it, and expect to need
> Playwright to restore the IntegrityWatch path.

Known fragilities worth knowing before a re-collect:

- **How the tracker is collected changed on 2026-08-03.** The site inlines its full dataset as a JSON array in a `<script>` block on the homepage. `fetch_embedded_dataset()` reads it over plain HTTP, no browser, and is the primary strategy; the old endpoint list and the DOM scrape remain as fallbacks. `guard_against_shrink()` refuses any write that would replace the snapshot with under half its rows. The snapshot-destroying incident behind all this is PROCESS_LOG entries 66.5–66.6.
- **The inlined dataset carries no `summary` field.** `backfill_summaries()` carries summaries forward from the existing snapshot by ETid and fetches only genuinely new cases, one page each, rate-limited. A refresh therefore loses no narrative text. Pass `--no-summaries` to skip the per-case fetches entirely.
- **The homepage declares no charset**, so `requests` guesses latin-1 and every accented name arrives mojibaked. Both fetch paths force UTF-8. Pinned by `tests/test_tracker_embedded_dataset.py`.
- **Testing a pull without touching the snapshot:** `python scripts/collect_eu_enforcement_tracker.py --out-dir /tmp/etpull`.
- **Output paths.** Every EU-27 collector writes under `data/eu/` and honours an `ASDS_DATA_DIR` override. `tests/test_collector_output_paths.py` pins each collector's output directory against what `assemble_eu_panel.py` reads. Four collectors silently wrote to pre-pivot roots until 2026-08-03; that incident is PROCESS_LOG entry 66.4.
- `collect_lobbyfacts.py` is misnamed. The LobbyFacts API is dead; this script pulls IntegrityWatch. Kept under the old name to preserve git history. `collect_eu_lobbyfacts_history.py` is the actual LobbyFacts scraper.
- Lobbying costs are declared as bands, not exact values. The midpoint is approximated in `assemble_eu_panel.py::_midpoint_from_lower()`.
- X Corp withdrew from the Transparency Register. Historical meetings survive under "Twitter International Unlimited Company"; current costs do not.

## 5.2 IE collectors

```bash
python scripts/collect_cso_macro.py        # CSO PxStat NA001 → cso_macro.csv (GNI*/GDP)
python scripts/collect_lobbying_ie.py      # api.lobbying.ie → lobbying_bigtech.csv + lobbying_controls.csv
python scripts/collect_lobbying_ie.py --client-field   # additive iv4_client/iv5_client columns — NEEDS ORBIS
python scripts/collect_ecb_rates.py        # ECB year-end USD and CNY → ecb_fx_yearend.csv
python scripts/collect_guo_size.py         # public filings + FX → guo_size_th_eur.csv
python scripts/collect_home_lsa_dv.py      # home-LSA fines for the R18 placebo
```

The `--client-field` pass reads `bigtech_orbis_tidy.csv` for its CRO recall audit, so it is
Orbis-gated even though the plain pass is not.

`collect_lobbying_ie.py` hits the **public** `api.lobbying.ie` JSON API with plain HTTP
GETs. No EZproxy, no login, no browser. Anyone can re-run it.

Two guards in that collector are worth knowing. `currentPage` on the Search endpoint is
**1-indexed**; an earlier version fetched page 1 twice and silently truncated any
registrant with more than 100 returns. A fail-loud check now verifies fetched count equals
the server's reported `Total` on every pull. The `--client-field` pass also runs a CRO
recall audit over every pre-filter candidate, which is what caught a ByteDance name
variant ("TikTok Technology Limited", CRO 635755) that exact-name matching had missed.

**A third guard fired for real on 2026-08-05, and `pdd` was reclassified because of it.**
Every firm recorded as a confirmed non-registrant is re-confirmed against the register on
each pull. `pdd` stopped passing: its Irish entity **Whaleco Technology Limited**
(LobbyistSearch Id 9242) appeared on the register between the 2026-07-03 pull and
2026-08-05, and the main pass halted with `Non-filer pdd unexpectedly matched a registrant`.
The guard was right, and it is unchanged.

`pdd` now carries that registered name in `FIRM_ORG_NAMES` instead of an empty list, so it
is pulled as **a registrant that has filed nothing**. No value moves. iv4 counts returns and
iv5 counts senior contacts, both are zero, and `firm_year_ivs` emits a row for every panel
year whether or not the firm filed, so `lobbying_bigtech.csv` and `lobbying_controls.csv`
re-pull byte-identical. What changes is provenance: the manifest now records
`org_names: ["Whaleco Technology Limited"]` rather than `confirmed_non_filer`, and
`returns_raw/pdd.json` exists as an empty list. See PROCESS_LOG entry 73.

Two further things a re-runner should expect. `collect_ecb_rates.py` calls
`api.frankfurter.dev` with no retry, and that host is intermittently flaky: a 2026-08-05 run
died on a transient HTTP 520 while the next two probes returned 200. Re-run it. And every
file under `returns_raw/` gains a `clients` key on any re-pull. Those files were last written
2026-07-02, before `slim_return` began emitting that field in the Mod-23 client-channel work,
so they show as modified while their records are otherwise identical. That is a code-shape
difference, not register drift.

## 5.3 Snapshot contract and live-source drift

| Source | Committed snapshot | Refresh with | Drift on re-pull |
|---|---|---|---|
| lobbying.ie register | `data/ie/lobbying_ie/` (`pull_date` 2026-07-03) | `collect_lobbying_ie.py` | **High.** Returns are filed continuously; iv4/iv5 will rise. Re-running overwrites the snapshot. Measured 2026-08-05: **no drift yet** — all 628 returns across the eight filers identical to the snapshot, and the IV CSVs re-pull byte-identical. One register change, `pdd`/Whaleco, prompted a reclassification that moves provenance but no value (§5.2). |
| Enforcement Tracker | `data/eu/enforcement/` (2026-04-19) | `collect_eu_enforcement_tracker.py` | **Medium.** As of 2026-08-05 the live register holds 3,202 rows against the snapshot's 3,082, and 2,917 EU-27 fines in window against 2,900. Ireland's own figures are unchanged (€4,038,205,900 across 36 actions), so a refresh moves the EU-27 denominator and Ireland's share (68.08% → 67.65%), not the Irish record. A re-pull that alters the ETid-1543 row trips the `DECISION_SPLITS` guard by design. |
| CSO PxStat NA001 | `data/ie/cso/cso_macro.csv` | `collect_cso_macro.py` | **Medium.** National-accounts revisions move back-series GNI*/GDP, shifting iv2. Confirmed 2026-08-05: a re-pull revises **every** year (largest 2020, GNI\* 198,283 → 194,308, −2.0%; 2024 +0.17%), and **2025 is now published** (333,971 / 602,441) where the snapshot is blank. Bounds a re-collected iv2 move at roughly 2%. |
| Eurostat | `data/eu/eurostat/` | `collect_eurostat.py` | **Low–medium.** Confirmed 2026-08-05: a re-pull revises `gdp_per_capita_pps.csv` and `population.csv`. Feeds EU-27 controls only; no thesis-cited value depends on them directly. |
| Orbis | `data/ie/orbis/2026-07-02_bigtech_batch46/`, `2026-07-02_controls_eur/` | manual pull, Part 4.1 | **Medium.** Editions add and drop entities. LinkedIn `IE477441` vanished between the April and July 2026 editions. |
| ECB / Frankfurter FX | `data/ie/manual/ecb_fx_yearend.csv` | `collect_ecb_rates.py` | **Low.** Historical year-end reference rates are stable. |
| DPC annual reports | `data/ie/dpc_capacity/dpc_capacity.csv` | `collect_dpc_capacity.py` | **Low.** Fixed once each report is published. |
| EDPB Article-60 register | `data/ie/dpc_decisions/decision_oss_flags.csv` | `collect_oss_flags.py` | **Low.** Decisions are final once published. |
| Public filings (ctl1) | `data/ie/guo_public/` | `collect_guo_size.py` | **Low.** Annual filings. Press-quality rows are flagged `src_quality`. |

---

## Thesis-to-artifact map

*Deliverable: `draft/thesis.md`, the MSc dissertation. Map current as of 2026-08-05.*

Every section of the thesis, the part of this file that produces it, and the artifact it
lands in. **Per-number provenance is one level down**, in `draft/thesis_numbers.md`, which
holds one row per numeric claim with its value, source artifact, locator and verification
date. `validate_thesis_registry.py` (Part 2.1) is the mechanical check that the two stay in sync.

| Thesis section | Produced by | Reads / lands in |
|---|---|---|
| Abstract, Section 1 | restatement of Sections 3 to 6 | no artifact of its own |
| Section 2 Theory | none | argument, not measurement |
| Section 3 Institutional background | **Part 3.3** | `enforcement_tracker_eu27.csv`, `outputs/preliminary_ols.md` |
| Section 4.1 Unit, sample, estimation | **Part 3.4**, **Part 1** | `combined_panel.csv`, design spec `docs/superpowers/specs/2026-07-04-three-spec-analysis-design.md` |
| Section 4.2 Variables | **Part 3.1**, **Part 4.1**, **Part 4.2**, **Part 5.2** | `bigtech_panel.csv`, the cited corpora, `data/ie/dpc_foi/` |
| Section 4.3 Confounders | **Part 1** | `three_spec_results.csv` |
| Section 5.1 Enforcement record | **Part 3.2** | `dpc_decisions_census.csv`, `CENSUS_README.md` |
| Section 5.2 H1 footprint | **Part 1** | `three_spec_primary.md`, `three_spec_power.md` |
| Section 5.3 H2 capacity | **Part 1** | `three_spec_h2_companion.{md,csv}` |
| Section 5.4 Lobbying, placebo, ladder | **Part 1** | `three_spec_robustness.md`, `three_spec_multiplicity.md` |
| Section 6 Discussion | Sections 3 to 5 | `three_spec_change_log.md`, `edpb_archive_manifest_2026-07-27.md` |
| Section 7 Conclusion | restatement | no artifact of its own |
| Appendix A Variables | **Parts 3 and 4** | `bigtech_panel.csv`, `combined_panel.csv` |
| Appendix B Collection and verification | **Parts 3, 4 and 5** | this file, the corpus READMEs |
| Appendix C FOI request and refusal | not a pipeline step | `data/ie/dpc_foi/` (request PDF, refusal PDF, letter) |
| Appendix D Robustness ladder R1–R24 | **Part 1** | `three_spec_robustness.md`, `three_spec_results.csv` |
| Appendix E Decision-log excerpt | not a pipeline step | `PROCESS_LOG.md` entries 27 to 71, the range the appendix itself names |

---

## Reproducibility validation

**Validated end to end on 2026-08-03, re-verified 2026-08-05**, both times from a fresh
`git clone` and a virgin Python 3.12.13 venv built from `requirements.txt` alone, on macOS.
Offline from the committed snapshots.

| Pipeline | Last validated | Method | Result |
|---|---|---|---|
| Estimation (Part 1) | 2026-08-05 | fresh clone + virgin venv, full chain, 94 s / 116 s | **every `.md` byte-identical**; CSVs differ only at float digit ~17 in GEE cells (below) |
| Document checks (Part 2.1) | 2026-08-05 | fresh clone + virgin venv | word count, registry and PDF gates all exact |
| Repository test suite (Part 2.2) | 2026-08-05 | fresh clone + virgin venv + Orbis exports | **501 passed**. Without the Orbis exports the same suite reports 463 passed / 38 skipped — see the public-snapshot row |
| Offline data layer (Part 3) | 2026-08-05 | fresh clone + virgin venv | EU panel **byte-identical**; `preliminary_ols.md` differs in 2 control-variable standard errors (below); census and corpus loaders exact |
| Panel rebuild (Part 4) | 2026-08-05 | fresh clone + virgin venv + Orbis exports | **byte-identical** across `bigtech_orbis_tidy` (368 rows / 46 entities), `bigtech_panel` (104 × 39), `control_cohort_panel` (32 rows), `combined_panel` (136 × 42), both adoption variants, the control-cohort diff (zero mismatches) and `apple_c1_dedup_robustness` |
| Public-snapshot path (Parts 1–3) | 2026-08-05 | fresh clone of the **public snapshot**, virgin venv, no Orbis | Parts 1–3 complete and byte-identical; every Part 4 command exits 1 as designed; suite **463 passed, 38 skipped** |
| Live-source drift (Part 5) | 2026-08-05 | deliberate re-pull, run last | drift measured per source in §5.3; `lobbying_bigtech.csv` and `lobbying_controls.csv` re-pulled byte-identical |

**Two environments matter here, and they are not the same one.**

*Artifact-generating environment.* The venv the committed files under `outputs/` were
written from, which is the author's shared `python3.12-venv/`. Python 3.12.13,
statsmodels 0.14.6, patsy 1.0.2, wildboottest 0.3.2, numpy 2.3.5, scipy 1.16.3,
pandas 2.3.3, python-calamine 0.6.2.

*Validation environment.* A virgin venv built from `requirements.txt` alone, and what
`requirements-lock.txt` pins. Python 3.12.13, statsmodels 0.14.6, wildboottest 0.3.2,
numpy 2.4.6, scipy 1.18.0, pandas 3.0.5, python-calamine 0.8.2.

Running the artifact-generating interpreter against a fresh clone leaves
`git status --short outputs/` empty, which is what identifies that environment as the
source of the committed bytes. Each environment is internally deterministic: a second pass
in the same venv reproduces the first byte for byte.

**Every number the thesis cites reproduced exactly.** Two categories of drift appeared, and
neither touches a cited value.

- **`preliminary_ols.md`, 2 lines.** The R1 negative-binomial column's standard errors for `bigtech_eu_meetings_yr` (`6.1e+04` → `nan`) and `legal_tradition_c` (`0.58/0.49/0.57` → `0.7/0.68/1.1`, dropping one significance star). All coefficients are identical. The cause is pseudo-inverse tolerance on a near-singular design under a newer scipy/numpy, not a statsmodels change — statsmodels was the same version in both environments. The `6.1e+04` standard error is itself the signature of that near-singularity: the variable is absorbed by the year fixed effects. **The thesis cites neither variable.** Its three claims from this file — 189 country-years, none of seven specifications supporting suppression, and β ≈ +0.415 with interactions +0.343 and +0.263 — all reproduced character for character.
- **`three_spec_results.csv` and `three_spec_h2_companion.csv`.** Eleven rows, six in the results grid and five in the companion, every one of them a random-effects PA-GEE cell. The moving columns are `p_wcb_webb` and `p_wcb_rademacher` in the grid, and `iv_p_wcb_webb`, `ctl2_p_wcb_webb` and `ctl2_p_wcb_rademacher` in the companion, which on a GEE row carry the analytic p rather than a bootstrap p. Coefficients and standard errors are identical everywhere. **The largest relative difference across both files is 6.1e-12**, in `ctl2_p_wcb_webb` on `r6.dv2.iv2.re.B` (`3.634181939382586e-05` vs `3.6341819393603814e-05`); within the results grid alone the largest is 1.6e-15 (`0.1359590262541024` vs `0.13595902625410217`). The cause is the numpy, scipy and pandas gap between the two environments above, not a platform or BLAS difference: both were measured on the same macOS arm64 machine, and each is internally deterministic. The rendered `.md` files round these away and are byte-identical, which is why the reported grid is unaffected.

## Known limitations of the reproduction path

- **The public snapshot cannot rebuild the panels.** `build_public_snapshot.py` excludes the Orbis-derived inputs under **both `data/eu/orbis/`** (the raw `Export …csv`/`.xlsx`, `bigtech_eu_subsidiaries.csv`, `subsidiaries_company_country.csv`, `validation/*.csv`) **and `data/ie/orbis/`** (the batch xlsx and tidies, the cohort pull, `centric_financials.csv`, `controls_eur_2026-07-02.xlsx` and the verification re-pull's exports), under the subscription licence. An external replicator therefore runs **Parts 1 to 3**, which is where every reported result comes from. Part 4 needs either institutional Orbis access or the private repository.
- **Orbis exports cannot be redistributed.** Only verifiable public terms prohibit dissemination; the governing TCD/IReL agreement is not public. Derived panel columns ship; raw exports do not.
- **`collect_lobbyfacts.py` fails silently.** It exits 0 with a broken IntegrityWatch fetch (§5.1). Reproduction is unaffected — the files it would refresh are committed and read offline — but refreshing that source currently needs manual attention.
- **Figure PNGs are not byte-identical across environments.** `figures/enforcement_timeseries_ie_split.png` re-renders with matplotlib and font-stack differences. Content is deterministic; the bytes are not. The same holds for presentation rebuilds, where pptx metadata carries timestamps.
- **Apple's ex-AOI IV1 is unobservable.** `IE076941` is the only Apple IE entity with Orbis turnover, so the consolidated-scope figure cannot be separated into its Irish-domestic component. Apple's iv2 peak of 0.85 is a consolidated figure. `robustness_apple_c1.py` runs the sensitivity.
- **ctl2 is year-level, not firm-level**, so it is collinear with year dummies in the firm-FE specification and identifies only in the pooled and RE specs. Inherent to the design.
- **ctl3 has zero within-Big-Tech variance.** All 19 cited Big Tech decisions are Article-60 cross-border, so ctl3 is 1.0 throughout and supports only a Big-Tech-versus-control contrast. It is also NaN rather than 0 for any firm-year with no enforcement, since a share of zero decisions is undefined.
- **ctl1 and ctl3 cannot enter the same combined-sample specification.** ctl1 is Big-Tech-only, so including it listwise-drops all 32 control rows, which are exactly the rows giving ctl3 its variation.
- **DV3 is thin.** Eight Big Tech firm-year cells plus three cohort cells, 11 in total. Exploratory only. Two cells are NaN by design: `boi`-2022 discloses no commencement date, and `vodafone_ie`-2021 was a criminal prosecution rather than a section 110 inquiry.
- **DV4 (complaint-conversion) is descriptive only.** No public source gives per-controller complaint counts, and the FOI that would have supplied them was refused. See Appendix C.
- **Month-only date precision** in three DV3 anchors, placed mid-month, roughly ±15 days. Immaterial at multi-year scale and flagged in the corpus.
- **`iv6` (EU Transparency Register spend) is unjoined, and the column is empty.** A robustness-only IV. The series was collected for the EU-27 phase (`data/eu/lobbying/lobbyfacts_history.csv`, 124 rows 2010–2025) but was never joined to the firm panel, so `iv6_eu_tr_spend` is 0/104 non-null on the Big Tech panel and enters no estimated model; the 32 cohort cells are observed zeros. Decision not to join, with reasons: entry 68.2. Documented in Appendix A.

---

## Provenance

Design specs are dated under `docs/superpowers/specs/`. The decision trail is
`PROCESS_LOG.md`, entries 27 to 73 for the IE design. Data provenance and licensing are in
`DATA_SOURCES.md`. The pre-split reproducibility document, including the stages that
describe work planned but built differently, is `REPRODUCE_HISTORY.md`.

This file was reordered on 2026-08-05 from build order into runnable order, with the Orbis
and live-source gates made explicit, after a clean-room verification found that a
top-to-bottom reader on the public snapshot hit a `FileNotFoundError` before reaching any
result. The content of each stage is unchanged. `git log -- REPRODUCE.md` holds the trail.
