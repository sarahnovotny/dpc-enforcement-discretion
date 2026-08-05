# Three-spec analysis — CP2 change log (old → new)

**Human gate 3 deliverable** (spec `docs/superpowers/specs/2026-07-06-review-major-fixes-design.md` §3, CP2). Mechanical, cause-attributed, cell-by-cell diff of the full grid regenerated under the review-major-fixes batch. Read this to decide the results-chapter prose; the only interpretation below is rule-mandated (§ rule evaluations c/d).

## 1. Run metadata

| Field | Value |
|---|---|
| Branch | `thesis/review-major-fixes` |
| Commit range | `main` (`ea88e94`) `..` `HEAD` (`10fd379`) — 25 commits |
| Bootstrap seed | 20260704 (unchanged) |
| Reps | p-values 9999 (unchanged); **CI bisection reps 1999 → 9999** (spec §1; the `reps` CSV column shows 9999 in both editions — it stamps p-reps only) |
| Inference of record | score-WCB (Kline & Santos 2012), conservative implementation; FE cells with G_eff < 5 are descriptive |
| Outputs regenerated | 2026-07-07 05:43–05:44 (file mtimes) |
| Grid size | OLD `three_spec_results.csv` 106 rows → NEW 188 rows; `three_spec_h2_companion.csv` 34 → 38 rows |
| Runtime | driver documented at ~20 s in REPRODUCE §16 (entry-50 config); this run is larger (188 vs 106 rows, CI reps ×5) so wall time is higher — **not independently timed here**; the driver was not re-run (CP2 read-only mandate) |
| New CSV columns | `role`, `estimator_label`, `p_wbt_webb`, `p_wbt_rademacher`, `g_eff`, `wcb_invalid_draws`, `wcb_support`, `loglik`, `firms_in_sample` |

Cross-checks performed (CSV ↔ committed .md renders, ≥5 required): `primary.dv1.iv2.pooled.A` (coef 0.006293 / p 0.5103), `primary.dv2.iv2.fe.A` (−0.1066 / 0.3191 / "CI not invertible"), `primary.dv2.iv5.fe.A` (0.3559 / "FE p descriptive: G_eff < 5 | CI not invertible"), `primary.dv1.iv4.pooled.B` (0.1271 / 0.1234), `r18.dv2_home.iv2.pooled` (1.555 / 0.0585 / 0.1765), reps-9999 preamble, `r6.dv1.iv2.pooled.B` H2 companion (ctl2 3.714 / p 0.0486) — all seven matched.

## 2. G3 HEADLINES

- **Confirmatory cell `primary.dv1.iv2.pooled.A` (dv1×iv2, pooled-A; the sole confirmatory designation):** coef 9.88e-05 → **0.006293**, p_webb 0.9963 → **0.5103**, CI80 [−0.0336, 0.0488] → [−0.0056, 0.0509], nobs 65→79 / 11→13 firms (R10-encoding + census-DV1 + linkedin-merge). Still ≈0, still nowhere near any threshold — **H1 (footprint → enforcement count) remains an unsupported null on the confirmatory cell**; `verdict.dv1.iv2` stays **"uninformative"** (unchanged, one of only 2 unchanged verdicts).
- **`verdict.dv2.iv2` "divergent" → "uninformative | ci not invertible (fe)".** The old divergent call rested on `primary.dv2.iv2.fe.A` (−0.1576, CI [−0.254, −0.080]) disjoint from pooled-A (+0.0021). Under the NaN-t*/CI-invertibility guards that FE CI is now non-invertible (blank) and the FE coef moved to −0.1066 (p 0.1969→0.3191); the None-CI verdict rule reclassifies the pair as uninformative (tie-region/None-CI + guards).
- **`verdict.dv2.iv5` "divergent" → "uninformative | ci not invertible (fe)".** Same mechanism: `primary.dv2.iv5.fe.A` CI [−0.313, 0.062] → blank (guards); coef/p unchanged (−0.211 / 0.3559). **The two "divergent" verdicts in the old grid are both gone — no cell is verdicted "divergent" in the new grid.**
- **PLACEBO R18 was estimable, not not_estimable (spec expected not-estimable).** `r18.dv2_home.iv2.pooled`: coef **+1.555**, p_webb **0.0585**, p_rademacher 0.1765, n=28 / 4 firms; `r18.dv1_home.iv2.pooled`: +0.561, p_webb 0.3024. **Flag prominently for the G3 read: IE footprint "predicts" the four non-IE-LSA firms' HOME-regulator fine amounts at p≈0.06 where the DPC plays no role — this is a common-size-confound signal that the iv2 ratio carries firm-size/level structure rather than DPC-specific behaviour.** (Committed webb p is 0.0585; the pre-run trial's ≈0.045 is in the same near-0.05 band.)
- **Trend-falsification rule (Major 2): NOT TRIGGERED.** Both R11 cells match sign but fail the loglik-within-1% conjunct (dv1 1.99%, dv2 4.88%) — the linear year index does *not* reproduce the ctl2 Spec-B fits, so capacity is **not** reframed as pure descriptive co-trending by the mechanical rule. Numbers in §6(a).
- **Exploratory lobbying cells crossed 0.05 downward (pooled), collapsed under FE.** `primary.dv1.iv4.pooled.A` p 0.1558 → **0.0398**; `primary.dv1.iv5.pooled.A` 0.2125 → **0.0361** (also crosses 0.20); `primary.dv1.iv5.pooled.B` 0.3736 → **0.0435**; `primary.dv1.iv4.pooled.B` 0.2537 → 0.1234 (crosses 0.20). But the within-firm cell `primary.dv1.iv4.fe.A` **weakened** 0.1889 → **0.8399** (coef 0.0427→0.0153; census-DV1 grew the FE sample 32→40). All exploratory (family of 59; only iv2×pooled-A is confirmatory); pooled cells carry the common-size confound the placebo just flagged.
- **10 of 11 old not_estimable cells recovered; 2 new appeared.** Six re-B PA-GEE cells now converge (Mod 20 independence-working-correlation fallback), two FE-PPML cells and the R2 negbin (profiled α=2.0, Mod 21) now fit; only `primary.dv2.log_iv1.fe.A` stays not_estimable. New holes are the Mod-13 R20 "exclude-Meta" cells (`r20.dv2.iv2.fe.A_drop_meta`, `r20.dv2.log_iv1.fe.A_drop_meta`) — a reportable finding: Meta is load-bearing for dv2 firm-FE identification.
- **R1 headline swapped to score-WCB (R1-inversion).** `r1.dv1.iv2.fe.A` p 0.0497 → 0.4716 and `r1.dv1.iv2.pooled.A` 0.9484 → 0.3923: the old headline p's were the `wildboottest` implementation, now demoted to `p_wbt_*`; the conservative score-WCB is headline (+ the data changes). The one old sub-0.05 exploratory FE OLS cell (r1.dv1.iv2.fe.A) no longer clears 0.05.

## 3. Primary grid — old → new (60 cells)

Coefs/p's to 4 significant figures; "unchanged" = coef, p_webb, both CI endpoints and nobs identical within 4 s.f. (6 primary cells qualify → 6 collapsed below). CI shown as [lo,hi] at the 80% level (exclusion of 0 ↔ p < 0.20). Cause tags per the batch taxonomy.

| run_id | coef old→new | p_webb old→new | CI80 old→new | nobs old→new | cause tags |
|---|---|---|---|---|---|
| primary.dv1.iv2.pooled.A | 9.884e-05 → 0.006293 | 0.9963 → 0.5103 | [-0.0336,0.0488] → [-0.0056,0.0509] | 65 → 79 | R10-encoding,census-DV1,linkedin-merge,enumeration |
| primary.dv1.iv2.pooled.B | -0.01711 → -0.008217 | 0.4604 → 0.6642 | NaN → NaN | 64 → 78 | R10-encoding,census-DV1,linkedin-merge,enumeration |
| primary.dv1.iv2.fe.A | -0.01132 → -0.07606 | 0.7915 → 0.4351 | [-0.137,2.2] → [-0.236,0.181] | 24 → 31 | R10-encoding,census-DV1,linkedin-merge,enumeration |
| primary.dv1.iv2.re.A | 0.01413 → 0.01507 | 0.7111 → 0.6865 | NaN → NaN | 65 → 79 | R10-encoding,census-DV1,linkedin-merge,t(G-1),enumeration |
| primary.dv1.iv2.re.B | -0.01532 → 0.001971 | 0.6206 → NaN | NaN → NaN | 64 → 78 | R10-encoding,census-DV1,linkedin-merge,t(G-1),enumeration |
| primary.dv1.log_iv1.pooled.A | 0.2283 → 0.3019 | 0.4932 → 0.2258 | [-0.417,0.479] → [-0.0322,0.59] | 67 → 67 | census-DV1,linkedin-merge,enumeration |
| primary.dv1.log_iv1.pooled.B | 0.3587 → 0.4422 | 0.5083 → 0.3137 | NaN → NaN | 66 → 66 | census-DV1,linkedin-merge,enumeration |
| primary.dv1.log_iv1.fe.A | 2.148 → 1.25 | 0.4379 → 0.6219 | [-6.46,5.19] → [-4.77,3.18] | 25 → 33 | census-DV1,linkedin-merge,enumeration |
| primary.dv1.log_iv1.re.A | 0.3865 → 0.4763 | NaN → 0.136 | NaN → NaN | 67 → 67 | census-DV1,linkedin-merge,t(G-1),enumeration |
| primary.dv1.log_iv1.re.B | 0.3148 → 0.4026 | 0.5585 → 0.4924 | NaN → NaN | 66 → 66 | census-DV1,linkedin-merge,t(G-1),enumeration |
| primary.dv1.log_iv3.pooled.A | 0.09488 → 0.1369 | 0.5471 → 0.2394 | [-0.234,0.759] → [-0.0158,0.687] | 67 → 67 | census-DV1,linkedin-merge,enumeration |
| primary.dv1.log_iv3.pooled.B | -0.01437 → 0.0003133 | 0.9335 → 0.998 | NaN → NaN | 66 → 66 | census-DV1,linkedin-merge,enumeration |
| primary.dv1.log_iv3.fe.A | not_estimable → 3.627 | — → 0.0746 | NaN → NaN | — → 33 | census-DV1,linkedin-merge,guards,enumeration (recovered) |
| primary.dv1.log_iv3.re.A | 0.2157 → 0.2463 | 0.4182 → 0.399 | NaN → NaN | 67 → 67 | census-DV1,linkedin-merge,t(G-1),enumeration |
| primary.dv1.log_iv3.re.B | -0.01685 → 0.007022 | 0.9562 → 0.9844 | NaN → NaN | 66 → 66 | census-DV1,linkedin-merge,t(G-1),enumeration |
| primary.dv1.iv4.pooled.A | 0.1623 → 0.1666 | 0.1558 → 0.0398 | [0.0298,0.256] → [0.109,0.257] | 104 → 104 | census-DV1,enumeration (**p crosses 0.05↓**) |
| primary.dv1.iv4.pooled.B | 0.1108 → 0.1271 | 0.2537 → 0.1234 | NaN → NaN | 97 → 97 | census-DV1,enumeration (**p crosses 0.20↓**) |
| primary.dv1.iv4.fe.A | 0.04274 → 0.01527 | 0.1889 → 0.8399 | [0.000483,0.09] → [-0.119,0.111] | 32 → 40 | census-DV1,enumeration (**p crosses 0.20↑; CI now spans 0**) |
| primary.dv1.iv4.re.A | 0.1298 → 0.1389 | 0.0001152 → 0.002717 | NaN → NaN | 104 → 104 | census-DV1,t(G-1),enumeration (GEE analytic, diagnostic only) |
| primary.dv1.iv4.re.B | 0.01457 → 0.04522 | 0.8333 → 0.5432 | NaN → NaN | 97 → 97 | census-DV1,t(G-1),enumeration |
| primary.dv1.iv5.pooled.A | 0.1151 → 0.1208 | 0.2125 → 0.0361 | [-0.0273,0.274] → [0.0987,0.252] | 104 → 104 | census-DV1,enumeration (**p crosses 0.20 & 0.05↓; CI now excludes 0**) |
| primary.dv1.iv5.pooled.B | 0.06442 → 0.07437 | 0.3736 → 0.0435 | NaN → NaN | 97 → 97 | census-DV1,enumeration (**p crosses 0.20 & 0.05↓**) |
| primary.dv1.iv5.fe.A | -0.05175 → 0.006445 | 0.6281 → 0.9054 | [-0.272,0.698] → [-0.0758,0.205] | 32 → 40 | census-DV1,enumeration (sign flip, both ≈0) |
| primary.dv1.iv5.re.A | 0.0717 → 0.09257 | 0.09368 → 0.008557 | NaN → NaN | 104 → 104 | census-DV1,t(G-1),enumeration (GEE analytic, diagnostic only) |
| primary.dv1.iv5.re.B | -0.004024 → 0.02642 | 0.9511 → 0.4878 | NaN → NaN | 97 → 97 | census-DV1,t(G-1),enumeration |
| primary.dv1.wedge.pooled.A | -2.431e-06 → -1.696e-06 | 0.5469 → 0.6789 | [-2.45e-05,1.2e-05] → [-1.02e-05,9.17e-06] | 66 → 66 | census-DV1,linkedin-merge,enumeration |
| primary.dv1.wedge.pooled.B | -3.057e-06 → -2.543e-06 | 0.4645 → 0.5439 | NaN → NaN | 65 → 65 | census-DV1,linkedin-merge,enumeration |
| primary.dv1.wedge.fe.A | -5.125e-06 → -1.644e-05 | 0.9156 → 0.8018 | [-0.000104,7.27e-05] → NaN | 24 → 32 | census-DV1,linkedin-merge,guards,enumeration |
| primary.dv1.wedge.re.A | -1.189e-06 → 1.316e-06 | 0.7216 → NaN | NaN → NaN | 66 → 66 | census-DV1,linkedin-merge,t(G-1),enumeration |
| primary.dv1.wedge.re.B | -1.747e-06 → -2.543e-06 | 0.6945 → 0.7127 | NaN → NaN | 65 → 65 | census-DV1,linkedin-merge,t(G-1),enumeration |
| primary.dv2.iv2.pooled.A | 0.002114 → 0.002153 | 0.9026 → 0.8997 | [-0.0257,0.0741] → [-0.0261,0.0775] | 65 → 79 | R10-encoding,linkedin-merge,enumeration |
| primary.dv2.iv2.pooled.B | -0.02119 → -0.0208 | 0.3742 → 0.3788 | NaN → NaN | 64 → 78 | R10-encoding,linkedin-merge,enumeration |
| primary.dv2.iv2.fe.A | -0.1576 → -0.1066 | 0.1969 → 0.3191 | [-0.254,-0.08] → NaN | 24 → 24 | linkedin-merge,guards,enumeration (**CI → non-invertible; drives verdict flip**) |
| primary.dv2.iv2.re.A | 0.01063 → 0.01073 | 0.7808 → 0.7717 | NaN → NaN | 65 → 79 | R10-encoding,linkedin-merge,t(G-1),enumeration |
| primary.dv2.iv2.re.B | not_estimable → -0.0208 | — → 0.5381 | NaN → NaN | 64 → 78 | R10-encoding,linkedin-merge,t(G-1),enumeration (recovered, Mod 20) |
| primary.dv2.log_iv1.pooled.A | 0.2737 → 0.2724 | 0.4209 → 0.4194 | [-0.39,2.06] → [-0.407,2.64] | 67 → 67 | linkedin-merge,enumeration |
| primary.dv2.log_iv1.pooled.B | 0.238 → 0.235 | 0.7703 → 0.7677 | NaN → NaN | 66 → 66 | linkedin-merge,enumeration |
| primary.dv2.log_iv1.fe.A | **unchanged (not_estimable both)** | | | | — |
| primary.dv2.log_iv1.re.A | 0.4 → 0.3995 | 0.2326 → 0.2393 | NaN → NaN | 67 → 67 | linkedin-merge,t(G-1),enumeration |
| primary.dv2.log_iv1.re.B | not_estimable → 0.235 | — → 0.7431 | NaN → NaN | 66 → 66 | linkedin-merge,t(G-1),enumeration (recovered, Mod 20) |
| primary.dv2.log_iv3.pooled.A | 0.1327 → 0.1212 | 0.4252 → 0.4434 | [-0.182,0.948] → [-0.177,1.03] | 67 → 67 | linkedin-merge,enumeration |
| primary.dv2.log_iv3.pooled.B | -0.04308 → -0.05723 | 0.791 → 0.7421 | NaN → NaN | 66 → 66 | linkedin-merge,enumeration |
| primary.dv2.log_iv3.fe.A | not_estimable → 6.929 | — → 0.1067 | NaN → NaN | — → 25 | linkedin-merge,guards,enumeration (recovered) |
| primary.dv2.log_iv3.re.A | 0.2333 → 0.16 | 0.5563 → NaN | NaN → NaN | 67 → 67 | linkedin-merge,t(G-1),enumeration |
| primary.dv2.log_iv3.re.B | not_estimable → -0.01334 | — → 0.9737 | NaN → NaN | 66 → 66 | linkedin-merge,t(G-1),enumeration (recovered, Mod 20) |
| primary.dv2.iv4.pooled.A | 0.2163 → 0.2163 | 0.1058 → 0.1058 | [0.134,0.944] → [0.14,0.872] | 104 → 104 | reps-9999,enumeration (CI-only) |
| primary.dv2.iv4.pooled.B | **unchanged** | | | | — |
| primary.dv2.iv4.fe.A | **unchanged** | | | | — |
| primary.dv2.iv4.re.A | 0.1982 → 0.1982 | 1.965e-05 → 0.00109 | NaN → NaN | 104 → 104 | t(G-1),enumeration (GEE analytic weakens, diagnostic) |
| primary.dv2.iv4.re.B | 0.07215 → 0.07215 | 0.3698 → 0.3875 | NaN → NaN | 97 → 97 | t(G-1),enumeration |
| primary.dv2.iv5.pooled.A | 0.1299 → 0.1299 | 0.1379 → 0.1379 | [0.0818,0.374] → [0.0846,0.375] | 104 → 104 | reps-9999,enumeration (CI-only) |
| primary.dv2.iv5.pooled.B | **unchanged** | | | | — |
| primary.dv2.iv5.fe.A | -0.211 → -0.211 | 0.3559 → 0.3559 | [-0.313,0.0623] → NaN | 32 → 32 | guards,reps-9999,enumeration (**CI → non-invertible; drives verdict flip**) |
| primary.dv2.iv5.re.A | 0.09928 → 0.09928 | 0.005605 → 0.01696 | NaN → NaN | 104 → 104 | t(G-1),enumeration (GEE analytic weakens, diagnostic) |
| primary.dv2.iv5.re.B | not_estimable → 0.06007 | — → 0.4517 | NaN → NaN | 97 → 97 | t(G-1),enumeration (recovered, Mod 20) |
| primary.dv2.wedge.pooled.A | -2.599e-06 → -1.709e-06 | 0.5322 → 0.6725 | [-1.82e-05,1.3e-05] → NaN | 66 → 66 | linkedin-merge,guards,enumeration |
| primary.dv2.wedge.pooled.B | -3.045e-06 → -2.462e-06 | 0.5036 → 0.5798 | NaN → NaN | 65 → 65 | linkedin-merge,enumeration |
| primary.dv2.wedge.fe.A | not_estimable → -0.0001114 | — → 0.2915 | NaN → NaN | — → 24 | linkedin-merge,guards,enumeration (recovered) |
| primary.dv2.wedge.re.A | -2.438e-06 → -1.709e-06 | 0.4904 → 0.8078 | NaN → NaN | 66 → 66 | linkedin-merge,t(G-1),enumeration |
| primary.dv2.wedge.re.B | not_estimable → -2.462e-06 | — → 0.7353 | NaN → NaN | 65 → 65 | linkedin-merge,t(G-1),enumeration (recovered, Mod 20) |

### Verdict rows (12) old → new

| run_id | old | new | cause |
|---|---|---|---|
| verdict.dv1.iv2 | uninformative | uninformative | — (confirmatory cell null holds) |
| verdict.dv1.log_iv1 | convergent | same-sign | Major-3 rename |
| verdict.dv1.log_iv3 | not_estimable | same-sign | recovered FE cell (dv1.log_iv3.fe.A now fits) + rename |
| verdict.dv1.iv4 | convergent | same-sign | Major-3 rename |
| verdict.dv1.iv5 | uninformative | same-sign | sign now agrees pooled/FE (FE flipped +) + rename |
| verdict.dv1.wedge | convergent | same-sign | Major-3 rename |
| verdict.dv2.iv2 | **divergent** | **uninformative \| ci not invertible (fe)** | tie-region/None-CI + guards |
| verdict.dv2.log_iv1 | not_estimable | not_estimable | FE cell still not_estimable |
| verdict.dv2.log_iv3 | not_estimable | same-sign | recovered FE cell + rename |
| verdict.dv2.iv4 | convergent | same-sign | Major-3 rename |
| verdict.dv2.iv5 | **divergent** | **uninformative \| ci not invertible (fe)** | tie-region/None-CI + guards |
| verdict.dv2.wedge | not_estimable | same-sign | recovered FE cell + rename |

Net: 10 of 12 verdict labels changed; 0 "divergent" remain (was 2); 2 unchanged (dv1.iv2 uninformative, dv2.log_iv1 not_estimable).

## 4. Matched robustness rungs R1–R9 old → new (46 cells)

| run_id | coef old→new | p_webb old→new | nobs old→new | cause tags |
|---|---|---|---|---|
| r1.dv1.iv2.fe.A | 0.007813 → 0.006812 | 0.0497 → 0.4716 | 65 → 79 | R1-inversion,R10-encoding,census-DV1,linkedin-merge,enumeration (**headline swap; crosses 0.05↑**) |
| r1.dv1.iv2.pooled.A | -0.0001386 → 0.001316 | 0.9484 → 0.3923 | 65 → 79 | R1-inversion,R10-encoding,census-DV1,linkedin-merge,enumeration |
| r1.dv2.iv2.fe.A | 0.04255 → 0.05805 | 0.0209 → 0.0282 | 65 → 79 | R1-inversion,R10-encoding,linkedin-merge,enumeration (OLS-FE sign opposite PPML-FE; Mod 18) |
| r1.dv2.iv2.pooled.A | 0.001488 → 0.001723 | 0.9092 → 0.8902 | 65 → 79 | R1-inversion,R10-encoding,linkedin-merge,enumeration |
| r2.dv1.iv2.pooled.A | not_estimable → 0.008636 | — → 0.567 | — → 79 | recovered (negbin profiled α=2.0, Mod 21),t(G-1) |
| r3.dv1.iv2_gdp.fe.A | 0.04618 → -0.0904 | 0.8376 → 0.5612 | 24 → 31 | R10-encoding,census-DV1,enumeration (sign flip) |
| r3.dv1.iv2_gdp.pooled.A | 0.0009929 → 0.0131 | 0.9753 → 0.4461 | 65 → 79 | R10-encoding,census-DV1,enumeration |
| r3.dv1.iv2_gdp.pooled.B | -0.0311 → -0.01393 | 0.4716 → 0.6918 | 64 → 78 | R10-encoding,census-DV1,enumeration |
| r3.dv2.iv2_gdp.fe.A | -0.2317 → -0.1472 | 0.1306 → 0.1311 | 24 → 24 | enumeration |
| r3.dv2.iv2_gdp.pooled.A | 0.004751 → 0.004849 | 0.8834 → 0.8765 | 65 → 79 | R10-encoding,enumeration |
| r3.dv2.iv2_gdp.pooled.B | -0.03906 → -0.03827 | 0.3788 → 0.3829 | 64 → 78 | R10-encoding,enumeration |
| r4.dv1.iv2.fe.A | -0.01132 → -0.008009 | 0.7874 → 0.8186 | 24 → 24 | census-DV1,linkedin-merge,guards,enumeration |
| r4.dv1.iv2.pooled.A | 0.02323 → 0.02676 | 0.3943 → 0.1712 | 58 → 72 | R10-encoding,census-DV1,linkedin-merge,enumeration |
| r4.dv1.log_iv1.fe.A | 2.148 → 1.909 | 0.4132 → 0.4101 | 25 → 25 | census-DV1,linkedin-merge,guards,enumeration |
| r4.dv1.log_iv1.pooled.A | 0.3601 → 0.4247 | 0.3838 → 0.1994 | 59 → 59 | census-DV1,linkedin-merge,enumeration |
| r4.dv2.iv2.fe.A | -0.1576 → -0.1066 | 0.1975 → 0.3124 | 24 → 24 | linkedin-merge,enumeration |
| r4.dv2.iv2.pooled.A | 0.02676 → 0.02545 | 0.2838 → 0.2684 | 58 → 72 | R10-encoding,linkedin-merge,enumeration |
| r4.dv2.log_iv1.fe.A | -0.2116 → 0.1264 | 0.893 → 0.902 | 25 → 25 | linkedin-merge,guards,enumeration (sign flip) |
| r4.dv2.log_iv1.pooled.A | 0.4243 → 0.4196 | 0.3237 → 0.3226 | 59 → 59 | linkedin-merge,enumeration |
| r5.dv1.iv2.pooled.B | -0.03908 → -0.02361 | 0.4308 → 0.5424 | 55 → 69 | R10-encoding,census-DV1,linkedin-merge,enumeration |
| r5.dv2.iv2.pooled.B | -0.04217 → -0.04098 | 0.422 → 0.4324 | 55 → 69 | R10-encoding,linkedin-merge,enumeration |
| r6.dv1.iv2.pooled.A | 0.003265 → 0.009079 | 0.7724 → 0.3567 | 87 → 101 | R10-encoding,census-DV1,linkedin-merge,enumeration |
| r6.dv1.iv2.pooled.B | 0.0009721 → 0.007073 | 0.951 → 0.416 | 87 → 101 | R10-encoding,census-DV1,linkedin-merge,enumeration |
| r6.dv1.iv2.re.A | 0.01293 → 0.01501 | 0.7125 → 0.6533 | 87 → 101 | R10-encoding,census-DV1,linkedin-merge,t(G-1),enumeration |
| r6.dv1.iv2.re.B | 0.0054 → 0.01057 | 0.8369 → 0.5977 | 87 → 101 | R10-encoding,census-DV1,linkedin-merge,t(G-1),enumeration |
| r6.dv2.iv2.pooled.A | 0.0124 → 0.0124 | 0.4338 → 0.4106 | 87 → 101 | R10-encoding,enumeration |
| r6.dv2.iv2.pooled.B | 0.003312 → 0.003318 | 0.824 → 0.8198 | 87 → 101 | R10-encoding,linkedin-merge,enumeration |
| r6.dv2.iv2.re.A | 0.01898 → 0.01911 | 0.6866 → 0.8724 | 87 → 101 | R10-encoding,linkedin-merge,t(G-1),enumeration |
| r6.dv2.iv2.re.B | not_estimable → 0.003318 | — → 0.8978 | 87 → 101 | recovered (Mod 20),R10-encoding,linkedin-merge,t(G-1) |
| r7.dv1.iv2.pooled.A | -0.0001295 → 0.006296 | 0.9932 → 0.4615 | 65 → 79 | R10-encoding,census-DV1,linkedin-merge,enumeration |
| r7.dv2.iv2.pooled.A | 0.001285 → 0.001438 | 0.9318 → 0.9261 | 65 → 79 | R10-encoding,linkedin-merge,enumeration |
| r8.dv3.iv2.exploratory | 0.02507 → 0.024 | — → — (p suppressed) | 7 → 7 | linkedin-merge (7 obs/4 clusters; p suppressed since entry 53) |
| r9.dv1.iv2.pooled.B | -0.01888 → -0.009743 | 0.4412 → 0.6207 | 64 → 78 | R10-encoding,census-DV1,linkedin-merge,enumeration |
| r9.dv2.iv2.pooled.B | -0.0249 → -0.02447 | 0.3433 → 0.3466 | 64 → 78 | R10-encoding,linkedin-merge,enumeration |

(All 46 matched R1–R9 rows shown; r3–r9 each carry 2–8 cells as listed. Every row changed except none — all 46 moved, most via R10-encoding sample growth 65→79 / 64→78 / 87→101 and enumeration on the rademacher p.)

## 5. H2 companion old → new (DPC-capacity ctl2)

| Metric | OLD (34 rows) | NEW (38 rows) |
|---|---|---|
| Estimable ctl2 rows | 28 / 34 (6 re-B GEE NaN) | **38 / 38 (all estimable)** |
| Added rows | — | `r13.dv1.iv2_staffed.pooled.B`, `r13.dv2.iv2_staffed.pooled.B`, `r15.dv1.iv2.pooled.B_commonsample`, `r15.dv2.iv2.pooled.B_commonsample` |
| Removed rows | — | none |
| ctl2 coef sign | all 28 positive | all 38 positive |
| ctl2 coef range (all estimable) | 2.166 … 4.875 | **2.436 … 4.875** |
| ctl2 coef range (pooled-B cells only) | 2.166 … 4.875 (n=20) | 2.436 … 4.875 (n=24) |
| ctl2 p_webb (pooled-B, WCB) | 0.0739 … 0.4031 | **0.0486 … 0.3272** |
| ctl2 p_webb (re-B, GEE analytic) | 8.5e-05 … 0.0266 (n=8) | 3.6e-05 … 0.0423 (n=14; weaker under t(G-1)) |
| `r6.dv1.iv2.pooled.B` ctl2 | coef 3.384, p 0.0739 | coef 3.714, **p 0.0486 (crosses 0.05↓)** |

Read: **every DPC-capacity ctl2 coefficient is positive in both editions** (higher capacity → more/larger enforcement, the H2 co-movement signature); the minimum pooled-B coef rose 2.166 → 2.436 and the smallest pooled-B WCB p tightened past 0.05 (`r6.dv1.iv2.pooled.B`). The 6 previously-NaN re-B GEE cells all recovered (Mod 20 independence fallback); new `g_eff` column added. Caveat unchanged: ctl2 is year-level (8 distinct values), so firm-clustered inference on it is generous — it identifies in pooled/RE only, and the trend rule below governs whether capacity is coefficient-carried or descriptive.

## 6. Rule evaluations (spec §1)

### (a) TREND RULE (Major 2) — R11 vs matched primary pooled-B — **NOT TRIGGERED**

Rule: an R11 cell (year-index replacing ctl2) reproduces the Spec-B fit iff **same-signed** headline-IV coef **AND** |loglik difference| within **1%** of the ctl2 fit's loglik. Rule triggers (capacity → descriptive co-trending) only if **both** dv1 and dv2 cells reproduce.

| dv | primary pooled-B (ctl2 fit) coef / loglik | R11 year-index coef / loglik | same sign? | \|Δloglik\| / \|ctl2 loglik\| | within 1%? |
|---|---|---|---|---|---|
| dv1 | −0.008217 / −33.21 | −0.008540 / −33.88 | yes | 0.662 / 33.21 = **1.99%** | **NO** |
| dv2 | −0.020800 / −6098.4 | −0.022430 / −6396.2 | yes | 297.8 / 6098.4 = **4.88%** | **NO** |

**Verdict: NOT TRIGGERED.** Both cells match sign but neither is within the 1% loglik band — the linear year index fits meaningfully worse than ctl2 in both DVs, so ctl2 (capacity) carries explanatory content beyond a pure linear trend. The pre-registered capacity-as-descriptive-co-trending reframe does **not** fire on this mechanical test; the year-level ctl2 identification caveat (§4d) still applies on its own terms.

R12 (ctl2 residualized on trend) alongside: `r12.dv1.iv2.pooled.B_ctl2resid` coef −0.01807, p 0.4832, loglik −36.01; `r12.dv2.iv2.pooled.B_ctl2resid` coef −0.03273, p 0.2956, loglik −6034. (The residualized-ctl2 headline-IV coefs move away from the primary pooled-B values, consistent with ctl2 and trend being distinct — reinforcing the not-triggered read.)

### (b) R15 DECOMPOSITION — A → B gap attribution (common non-missing sample, n=78, 13 firms)

Headline iv2 coefficient across the four nested Spec-B builds, all on the identical 78-obs sample:

| dv | A (iv2 only) | A+ctl1 | A+ctl2 | B (A+ctl1+ctl2) |
|---|---|---|---|---|
| dv1 | +0.005756 | −0.019625 | +0.006213 | −0.008217 |
| dv2 | +0.001607 | −0.035329 | +0.002328 | −0.020800 |

Mechanical read: in both DVs the A→B sign change is driven by **ctl1 (global firm size)** — adding ctl1 alone (A+ctl1) already pushes the coef negative and past B, while adding ctl2 alone (A+ctl2) barely moves it from A. ctl2 (capacity) contributes little to the A→B footprint-coefficient movement. Logliks: dv1 A −40.81 / Actl1 −37.72 / Actl2 −34.29 / B −33.21; dv2 A −8388 / Actl1 −7072 / Actl2 −6679 / B −6098.

### (c) R18 PLACEBO — home-LSA falsification — ESTIMABLE (spec expected not-estimable)

| run_id | coef | p_webb | p_rademacher | CI80 | nobs | firms |
|---|---|---|---|---|---|---|
| r18.dv1_home.iv2.pooled | +0.5613 | 0.3024 | 0.5294 | NaN | 28 | 4 |
| r18.dv2_home.iv2.pooled | **+1.5553** | **0.0585** | 0.1765 | NaN | 28 | 4 |

The spec pre-registered not-estimable with a descriptive fallback; **the cells were in fact estimable** (matching the pre-run trial where dv2_home×iv2 sat near 0.05 — committed webb p is 0.0585). **MANDATED INTERPRETATION: this is a common-size-confound signal for the G3 read — the IE-footprint ratio "predicts" the four non-IE-LSA firms' HOME-regulator fine amounts (where the DPC has no enforcement role) at p ≈ 0.06, which is evidence that iv2 loads on firm size / common-size denominator structure rather than DPC-specific enforcement behaviour.** Any positive footprint→DPC-enforcement reading in the pooled cells must be discounted against this placebo.

### (d) R16/R17 LAG vs LEAD — iv4/iv5 direction diagnostic

Lagged (t−1, R16) vs lead (t+1, R17) lobbying coefficient / p, side by side:

| cell | R16 lag coef / p | R17 lead coef / p |
|---|---|---|
| dv1 iv4 pooled.A | 0.1844 / 0.0576 | 0.1755 / 0.0645 |
| dv1 iv4 fe.A | 0.1128 / 0.3398 | 0.0173 / 0.7558 |
| dv1 iv5 pooled.A | 0.2156 / 0.0545 | 0.1481 / 0.0382 |
| dv1 iv5 fe.A | 0.1187 / 0.3002 | 0.0426 / 0.7371 |
| dv2 iv4 pooled.A | 0.2269 / 0.1461 | 0.1723 / 0.0914 |
| dv2 iv4 fe.A | 0.2022 / 0.4256 | 0.0481 / 0.7253 |
| dv2 iv5 pooled.A | 0.3182 / 0.0725 | 0.1565 / 0.0276 |
| dv2 iv5 fe.A | 0.2473 / 0.1093 | 0.1179 / 0.8625 |

Direction read: in the **pooled** cells lag and lead are both positive and comparable (lead sometimes slightly smaller) — no clean temporal ordering, consistent with the level/common-size confound. In the **firm-FE** cells the lag coefficient is consistently larger than the lead, and the lead collapses toward 0 (p 0.72–0.86): within-firm, *past* lobbying tracks enforcement more than *future* lobbying does — mildly against a pure reverse-causation (enforcement → later lobbying) story, though the FE cells are underpowered (G_eff small, all p descriptive).

## 7. Attrition / estimability audit

Substantive not_estimable = coef NaN excluding the 12 verdict rows (NaN by design).

| Edition | Total rows | NaN-coef | verdict (by design) | substantive not_estimable | run_ids |
|---|---|---|---|---|---|
| OLD | 106 | 23 | 12 | **11** | primary: log_iv3.fe.A, dv2.iv2.re.B, dv2.iv5.re.B, dv2.log_iv1.fe.A, dv2.log_iv1.re.B, dv2.log_iv3.fe.A, dv2.log_iv3.re.B, dv2.wedge.fe.A, dv2.wedge.re.B; r2.dv1.iv2.pooled.A; r6.dv2.iv2.re.B |
| NEW | 188 | 15 | 12 | **3** | primary.dv2.log_iv1.fe.A (persists); r20.dv2.iv2.fe.A_drop_meta; r20.dv2.log_iv1.fe.A_drop_meta |

Recovered (10 of 11 old holes → estimable): six re-B PA-GEE cells (dv2.iv2/iv5/log_iv1/log_iv3/wedge.re.B + r6.dv2.iv2.re.B) via the Mod-20 independence-working-correlation fallback + t(G−1); two FE-PPML cells (dv1.log_iv3.fe.A, dv2.log_iv3.fe.A, dv2.wedge.fe.A — three, with CIs still non-invertible); and r2.dv1.iv2.pooled.A via Mod-21 profiled negbin (α=2.0). Only `primary.dv2.log_iv1.fe.A` remains not_estimable in both editions.

New-rung not_estimable: only **R20** carries holes — 2 of its 24 cells (`_drop_meta` on dv2.iv2 and dv2.log_iv1). All other new rungs (R10–R19, R21, R22) are fully estimable, including the R18 placebo (loglik column NaN for R18 by construction — hand-built PPML design — but coef/p present).

**Non-random-holes note (Mod 21):** the surviving/new not_estimable are non-random — they concentrate on the **fine-value DV under firm-FE** (`primary.dv2.log_iv1.fe.A`, and the two `r20.*.fe.A_drop_meta` cells). Positive fine events under firm-FE are sparse (only ~4 firms carry within-firm variation on DV2), and **removing Meta collapses identification** — "exclude-Meta not estimable" is itself the Mod-13 reportable finding. NB remains infeasible at these counts except under profiled/fixed α (r2). The pattern belongs in the methods/limitations text, not read as missing-at-random.

## 8. Completeness stamp

- OLD rows compared: **106** (`git show main:…/three_spec_results.csv`)
- NEW rows: **188** (`outputs/ie/three_spec_results.csv`)
- Matched run_ids: **106** (every OLD run_id present in NEW)
- Changed: **100** (coef/p/CI/nobs beyond 4 s.f., or verdict-label text)
- Unchanged: **6** (`verdict.dv1.iv2`, `verdict.dv2.log_iv1`, `primary.dv2.log_iv1.fe.A`, `primary.dv2.iv4.pooled.B`, `primary.dv2.iv4.fe.A`, `primary.dv2.iv5.pooled.B`)
- Added: **82** (R10×4, R11×2, R12×2, R13×6, R14×4, R15×8, R16×8, R17×8, R18×2, R19×8, R20×24, R21×4, R22×2)
- Removed: **0**
- Identity checks: 100 + 6 = 106 matched ✓; 106 + 82 = 188 NEW ✓
- H2 companion: OLD 34 → NEW 38; matched 34 (all changed via reps/enumeration/t(G−1)); added 4 (r13×2, r15×2); removed 0; estimable ctl2 28 → 38.

Every changed row appears in §3, §4, §5 or is enumerated in §7; no row silently dropped.
