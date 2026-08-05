# Power framing -- footprint-IV rate ratios, MDE, and the pre-specified equivalence verdict (Major 1)

**Equivalence region:** [0.80, 1.25] (rate ratio). Pre-specified 2026-07-06 (docs/superpowers/specs/2026-07-06-review-major-fixes-design.md sec 1), before the post-correction grid of this batch was run -- standard bioequivalence bounds (80-125% of the null rate ratio of 1.0), not fitted to this result.

**MDE method:** minimum detectable effect at alpha=0.20/power=0.80 -- `(z_{1-alpha/2} + z_power) * se_eff`, `se_eff = ci80_halfwidth / z_{0.9}` (the cell's OWN realized 80% score-WCB CI half-width, not an assumed SE); reported per one raw unit of the regressor and per one SD. Where a cell's CI failed to invert (weak identification / non-monotone p(b0)) or the cell itself was not_estimable, MDE is reported as NaN with the reason carried over from that row's own `notes` field -- never silently dropped from the table.

**Units:** iv2 (and iv2_staffed) are in percentage points of GNI* (x100), exactly as every PPML model sees them. log_iv1/log_iv3 are log-transformed; their "per-SD" scaling below is the SD of the LOG-transformed regressor, not of the raw-EUR/headcount variable -- a one-SD move in log-space is a multiplicative move in levels, not an additive one. wedge is untransformed (EUR per employee).

## Confirmatory cell -- `primary.dv1.iv2.pooled.A`

The confirmatory designation was made on 2026-07-06, after the entry-50–53 results had been seen but before the post-correction grid of this batch was run; all other cells are exploratory.

- coef (per pp of GNI*): 0.00629305
- SD of iv2 (pp) on the estimation sample: 23.0428
- Per-SD rate ratio, 80% score-WCB CI: (0.8789, 3.2345)
- Equivalence verdict: **exceeds** (region [0.8, 1.25])

**H1 verdict: underpowered null; H2's first conjunct not certified.**


## Full footprint-IV grid (primary, want_ci cells: pooled-A, fe-A)

| run_id                       | role         | dv   | iv      | spec   |        coef |         sd |        iqr |    rr_sd_lo |     rr_sd_hi |   rr_iqr_lo |   rr_iqr_hi |    mde_unit |   mde_sd | verdict                 | reason                                                                                           |
|------------------------------|--------------|------|---------|--------|-------------|------------|------------|-------------|--------------|-------------|-------------|-------------|----------|-------------------------|--------------------------------------------------------------------------------------------------|
| primary.dv1.iv2.pooled.A     | confirmatory | dv1  | iv2     | pooled |   0.006293  | 23.04      | 25.78      |   0.8789    |    3.234     |   0.8656    |   3.718     |   0.04684   |    1.079 | exceeds                 |                                                                                                  |
| primary.dv1.iv2.fe.A         | exploratory  | dv1  | iv2     | fe     |  -0.07606   | 23.04      | 25.78      |   0.004345  |   65.13      |   0.002278  | 106.9       |   0.3457    |    7.965 | exceeds                 |                                                                                                  |
| primary.dv1.log_iv1.pooled.A | exploratory  | dv1  | log_iv1 | pooled |   0.3019    |  3.24      |  4.836     |   0.901     |    6.763     |   0.856     |  17.33      |   0.5153    |    1.67  | exceeds                 |                                                                                                  |
| primary.dv1.log_iv1.fe.A     | exploratory  | dv1  | log_iv1 | fe     |   1.25      |  3.24      |  4.836     |   1.938e-07 |    3.033e+04 |   9.611e-11 |   4.878e+06 |   6.589     |   21.35  | exceeds                 |                                                                                                  |
| primary.dv1.log_iv3.pooled.A | exploratory  | dv1  | log_iv3 | pooled |   0.1369    |  2.611     |  3.258     |   0.9596    |    6.008     |   0.9498    |   9.364     |   0.5819    |    1.519 | exceeds                 |                                                                                                  |
| primary.dv1.log_iv3.fe.A     | exploratory  | dv1  | log_iv3 | fe     |   3.627     |  2.611     |  3.258     | nan         |  nan         | nan         | nan         | nan         |  nan     | n/a (CI not invertible) | CI not invertible (weak identification / non-monotone p(b0))                                     |
| primary.dv1.wedge.pooled.A   | exploratory  | dv1  | wedge   | pooled |  -1.696e-06 |  7.363e+04 |  1.844e+04 |   0.4723    |    1.964     |   0.8288    |   1.184     |   1.603e-05 |    1.181 | exceeds                 |                                                                                                  |
| primary.dv1.wedge.fe.A       | exploratory  | dv1  | wedge   | fe     |  -1.644e-05 |  7.363e+04 |  1.844e+04 | nan         |  nan         | nan         | nan         | nan         |  nan     | n/a (CI not invertible) | CI not invertible (weak identification / non-monotone p(b0))                                     |
| primary.dv2.iv2.pooled.A     | exploratory  | dv2  | iv2     | pooled |   0.002153  | 23.04      | 25.78      |   0.5479    |    5.961     |   0.5102    |   7.368     |   0.0858    |    1.977 | exceeds                 |                                                                                                  |
| primary.dv2.iv2.fe.A         | exploratory  | dv2  | iv2     | fe     |  -0.1066    | 23.04      | 25.78      | nan         |  nan         | nan         | nan         | nan         |  nan     | n/a (CI not invertible) | CI not invertible (weak identification / non-monotone p(b0))                                     |
| primary.dv2.log_iv1.pooled.A | exploratory  | dv2  | log_iv1 | pooled |   0.2724    |  3.24      |  4.836     |   0.2678    | 5219         |   0.14      |   3.529e+05 |   2.525     |    8.182 | exceeds                 |                                                                                                  |
| primary.dv2.log_iv1.fe.A     | exploratory  | dv2  | log_iv1 | fe     | nan         |  3.24      |  4.836     | nan         |  nan         | nan         | nan         | nan         |  nan     | n/a (not estimable)     | not_estimable: ValueError: NaN, inf or invalid value detected in weights, estimation infeasible. |
| primary.dv2.log_iv3.pooled.A | exploratory  | dv2  | log_iv3 | pooled |   0.1212    |  2.611     |  3.258     |   0.6306    |   14.68      |   0.5626    |  28.54      |   0.9985    |    2.607 | exceeds                 |                                                                                                  |
| primary.dv2.log_iv3.fe.A     | exploratory  | dv2  | log_iv3 | fe     |   6.929     |  2.611     |  3.258     | nan         |  nan         | nan         | nan         | nan         |  nan     | n/a (CI not invertible) | FE p descriptive: G_eff < 5 | CI not invertible (weak identification / non-monotone p(b0))       |
| primary.dv2.wedge.pooled.A   | exploratory  | dv2  | wedge   | pooled |  -1.709e-06 |  7.363e+04 |  1.844e+04 | nan         |  nan         | nan         | nan         | nan         |  nan     | n/a (CI not invertible) | CI not invertible (weak identification / non-monotone p(b0))                                     |
| primary.dv2.wedge.fe.A       | exploratory  | dv2  | wedge   | fe     |  -0.0001114 |  7.363e+04 |  1.844e+04 | nan         |  nan         | nan         | nan         | nan         |  nan     | n/a (CI not invertible) | CI not invertible (weak identification / non-monotone p(b0))                                     |
