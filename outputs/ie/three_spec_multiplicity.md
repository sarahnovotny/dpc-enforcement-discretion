# Romano–Wolf step-down multiplicity correction — primary score-WCB family

Closes documented deviation (iii) (PROCESS_LOG entry 56.3; spec 2026-07-06 §3e): the protocol promised a Romano–Wolf correction over the results grid and it was never run. This table is that correction, run on the committed grid with the committed machinery. It ADDS to the record; no existing output file is altered by it.

## Family

The family is all rows of `three_spec_results.csv` with `run_id` starting `primary.` whose inference is score-WCB (bootstrap `reps` > 0 and a non-empty `p_wcb_webb`).

**Family size: N = 35** (of 60 `primary.*` rows in the grid).

Excluded from the family, with counts — every `primary.*` row is either in the family or listed here, so nothing is silently dropped:

- **1** — not_estimable (cell failed numerically; no coefficient, no p)
  - `primary.dv2.log_iv1.fe.A`
- **24** — analytic p, no bootstrap (`reps` = 0: the two PA-GEE `re` cells per DV x IV pair, whose p is the Mancl-DeRouen sandwich on a t(G-1) reference, not a score-WCB p)
  - `primary.dv1.iv2.re.A`, `primary.dv1.iv2.re.B`, `primary.dv1.iv4.re.A`, `primary.dv1.iv4.re.B`, `primary.dv1.iv5.re.A`, `primary.dv1.iv5.re.B`, `primary.dv1.log_iv1.re.A`, `primary.dv1.log_iv1.re.B`, `primary.dv1.log_iv3.re.A`, `primary.dv1.log_iv3.re.B`, `primary.dv1.wedge.re.A`, `primary.dv1.wedge.re.B`, `primary.dv2.iv2.re.A`, `primary.dv2.iv2.re.B`, `primary.dv2.iv4.re.A`, `primary.dv2.iv4.re.B`, `primary.dv2.iv5.re.A`, `primary.dv2.iv5.re.B`, `primary.dv2.log_iv1.re.A`, `primary.dv2.log_iv1.re.B`, `primary.dv2.log_iv3.re.A`, `primary.dv2.log_iv3.re.B`, `primary.dv2.wedge.re.A`, `primary.dv2.wedge.re.B`
- **0** — bootstrap cell with an empty `p_wcb_webb` (undefined p: observed t non-finite)

## Method

Romano & Wolf (2005) step-down max-T, applied to the studentized score wild-cluster-bootstrap statistic (Kline & Santos 2012) that is this thesis's inference of record. Each family cell's design is rebuilt exactly as the driver builds it, refit, and its statistic evaluated at the null b₀ = 0; firm-FE cells bootstrap on the pre-attrition design, the same convention the grid stamps as `wcb_clusters`.

**Weights.** Webb six-point weights, reps = 9,999, seed 20260704. One weight matrix of shape (9,999, 13) is drawn ONCE, its columns keyed to the 13 Big Tech firm labels. Every cell reads its own clusters' weight sub-vector out of that one matrix BY FIRM LABEL, so bootstrap replicate r is the same randomization of the same firms in every cell it touches. That shared indexing is what makes the max-T distribution a joint one; per-cell independent redraws would not control the familywise error rate across a grid this positively dependent (same 13 firms, two DVs, six IVs).

**Step-down.** Cells are ordered by |t_obs| descending. The adjusted p for the leading cell counts the draws whose maximum |t\*| over the whole family reaches that cell's |t_obs|; the cell is then removed and the maximum recomputed over what remains, down the ordering. Adjusted p-values are forced non-decreasing down that ordering. Each adjusted p is ≥ the same cell's unadjusted p by construction.

**Reading the ordering.** max-T ranks cells by |t_obs|, which is not quite the ranking by unadjusted p: each cell's own bootstrap null has its own spread at these cluster counts, so studentization does not make the statistics exactly comparable across cells. A cell can therefore carry a smaller unadjusted p than the cell above it and still receive a larger adjusted p. That is a property of the max-T family, not an error, and it does not affect the headline below: monotonicity makes the smallest adjusted p in the family the leading cell's, so the family minimum is a valid familywise-error statement whichever cell attains it.

**Shared-draw agreement.** `p_shared_unadj` recomputes each cell's unadjusted p from the shared draws. Cells retaining all 13 clusters reproduce the grid's `p_wcb_webb` exactly; cells retaining fewer differ by Monte-Carlo noise. Maximum absolute deviation across the family: **0.0171** (tolerance 0.02).

**Invalid draws.** 0 of 9,999 shared draws were dropped (a draw is kept only if its statistic is finite in every family cell).

## Headline

- Minimum Romano–Wolf adjusted p across the family: **0.5653** (`primary.dv1.iv5.pooled.B`).
- Minimum Romano–Wolf adjusted p among EXPLORATORY family members (all but the confirmatory cell): **0.5653** (`primary.dv1.iv5.pooled.B`).
- The cell carrying the family's smallest UNADJUSTED p (`primary.dv1.iv5.pooled.A`, p = 0.0361) adjusts to 0.8164.
- The pre-specified confirmatory cell `primary.dv1.iv2.pooled.A` is a family member (flagged in the table): unadjusted p 0.5103, adjusted p 0.9992.

The confirmatory designation was made on 2026-07-06, after the entry-50–53 results had been seen but before the post-correction grid of this batch was run; all other cells are exploratory.

## Adjusted p-values

| run_id                       |       coef |     t_obs |   p_grid |   p_shared_unadj |   p_rw_adjusted | confirmatory_flag   |
|------------------------------|------------|-----------|----------|------------------|-----------------|---------------------|
| primary.dv1.iv5.pooled.B     |  0.07437   |  1.827    |   0.0435 |           0.0435 |          0.5653 | False               |
| primary.dv1.iv4.pooled.A     |  0.1666    |  1.784    |   0.0398 |           0.0398 |          0.6339 | False               |
| primary.dv1.log_iv3.fe.A     |  3.627     |  1.708    |   0.0746 |           0.0719 |          0.7819 | False               |
| primary.dv2.iv4.fe.A         |  0.1594    |  1.69     |   0.0811 |           0.0811 |          0.7819 | False               |
| primary.dv1.iv5.pooled.A     |  0.1208    |  1.615    |   0.0361 |           0.0361 |          0.8164 | False               |
| primary.dv1.iv4.pooled.B     |  0.1271    |  1.591    |   0.1234 |           0.1234 |          0.8354 | False               |
| primary.dv2.iv4.pooled.A     |  0.2163    |  1.537    |   0.1058 |           0.1058 |          0.8646 | False               |
| primary.dv2.iv5.pooled.A     |  0.1299    |  1.352    |   0.1379 |           0.1379 |          0.9708 | False               |
| primary.dv2.log_iv3.fe.A     |  6.929     |  1.271    |   0.1067 |           0.1161 |          0.9904 | False               |
| primary.dv1.log_iv1.pooled.A |  0.3019    |  1.284    |   0.2258 |           0.2325 |          0.9904 | False               |
| primary.dv2.iv5.fe.A         | -0.211     | -1.286    |   0.3559 |           0.3559 |          0.9904 | False               |
| primary.dv1.log_iv3.pooled.A |  0.1369    |  1.196    |   0.2394 |           0.2474 |          0.9949 | False               |
| primary.dv2.wedge.fe.A       | -0.0001114 | -1.135    |   0.2915 |           0.3086 |          0.9949 | False               |
| primary.dv1.log_iv1.pooled.B |  0.4422    |  1.171    |   0.3137 |           0.3094 |          0.9949 | False               |
| primary.dv2.iv2.fe.A         | -0.1066    | -1.204    |   0.3191 |           0.3191 |          0.9949 | False               |
| primary.dv2.iv4.pooled.B     |  0.1343    |  1.013    |   0.3799 |           0.3799 |          0.9965 | False               |
| primary.dv1.iv2.fe.A         | -0.07606   | -1        |   0.4351 |           0.4351 |          0.9973 | False               |
| primary.dv2.iv2.pooled.B     | -0.0208    | -0.9689   |   0.3788 |           0.3788 |          0.9974 | False               |
| primary.dv2.log_iv1.pooled.A |  0.2724    |  0.9653   |   0.4194 |           0.4145 |          0.9974 | False               |
| primary.dv2.log_iv3.pooled.A |  0.1212    |  0.82     |   0.4434 |           0.4406 |          0.999  | False               |
| primary.dv2.iv5.pooled.B     |  0.06007   |  0.8645   |   0.4659 |           0.4659 |          0.999  | False               |
| primary.dv1.iv2.pooled.A     |  0.006293  |  0.7304   |   0.5103 |           0.5103 |          0.9992 | True                |
| primary.dv1.wedge.pooled.B   | -2.543e-06 | -0.7108   |   0.5439 |           0.5387 |          0.9992 | False               |
| primary.dv2.wedge.pooled.B   | -2.462e-06 | -0.6489   |   0.5798 |           0.5828 |          0.9992 | False               |
| primary.dv1.log_iv1.fe.A     |  1.25      |  0.748    |   0.6219 |           0.6138 |          0.9992 | False               |
| primary.dv2.log_iv1.pooled.B |  0.235     |  0.6477   |   0.7677 |           0.765  |          0.9992 | False               |
| primary.dv1.wedge.pooled.A   | -1.696e-06 | -0.5441   |   0.6789 |           0.67   |          0.9995 | False               |
| primary.dv1.iv2.pooled.B     | -0.008217  | -0.4714   |   0.6642 |           0.6642 |          0.9997 | False               |
| primary.dv2.wedge.pooled.A   | -1.709e-06 | -0.5208   |   0.6725 |           0.6763 |          0.9997 | False               |
| primary.dv2.log_iv3.pooled.B | -0.05723   | -0.3385   |   0.7421 |           0.7455 |          0.9997 | False               |
| primary.dv1.wedge.fe.A       | -1.644e-05 | -0.4256   |   0.8018 |           0.7864 |          0.9997 | False               |
| primary.dv1.iv4.fe.A         |  0.01527   |  0.2689   |   0.8399 |           0.8399 |          0.9997 | False               |
| primary.dv2.iv2.pooled.A     |  0.002153  |  0.1749   |   0.8997 |           0.8997 |          0.9997 | False               |
| primary.dv1.iv5.fe.A         |  0.006445  |  0.1281   |   0.9054 |           0.9054 |          0.9997 | False               |
| primary.dv1.log_iv3.pooled.B |  0.0003133 |  0.001974 |   0.998  |           0.9986 |          0.9997 | False               |
