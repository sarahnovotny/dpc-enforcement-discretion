# H2 Companion Table Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a companion table reporting ctl2's (DPC capacity) coefficient from every variant-B fit in the three-spec grid, so the H2 conditional-null signature (β_footprint ≈ 0 ∧ β_capacity > 0) is readable per row — with zero byte changes to the three existing output files.

**Architecture:** Companion collection inside the driver's `_run_cell` (the fit is already in hand there); one new module formatter + one new module writer; two new output files (`three_spec_h2_companion.md` / `.csv`); the main grid's `result_row`, `_ROW_KEYS`, and `write_markdown_tables` are never touched. Spec: `docs/superpowers/specs/2026-07-06-h2-companion-table-design.md`.

**Tech Stack:** Python 3.12 (`~/Github/python3.12-venv/`), pandas, statsmodels, tabulate, pytest. Panel of record `data/ie/processed/combined_panel.csv` (entry-49 state, frozen).

## Global Constraints

- Seed **20260704**, reps 9999 (p) / 1999 (CI) — same as the committed grid; deterministic re-run only, no re-estimation of anything else.
- `outputs/ie/three_spec_primary.md`, `three_spec_robustness.md`, `three_spec_results.csv` must regenerate **byte-identical** (spec §5.1 — the regression check).
- `result_row`, `_ROW_KEYS`, `write_markdown_tables`'s signature and column list: **untouched**.
- `DesignConstraintError` is never caught by the not_estimable policy — design violations crash the driver.
- ctl2 inference: score-WCB (Webb + Rademacher) in PPML cells; analytic Mancl–DeRouen in GEE cells (reps=0 stamped). Every companion row carries the year-level-ctl2 caveat.
- Companion `run_id` is reused **verbatim** from the source cell (1:1 join key into `three_spec_results.csv`).
- Git: **explicit paths only — never `git add -A`** (shared repo; auto-memory rule). All work on branch `thesis/h2-companion-table`.
- Working directory for all commands: `~/Github/research/ASDS_thesis`, venv activated: `source ~/Github/python3.12-venv/bin/activate`.
- Test count baseline: 135 green before this plan; every task ends green.

---

### Task 1: Module companion primitives — `ctl2_column`, `CAVEATS["ctl2_year_level"]`, `h2_companion_row`

**Files:**
- Modify: `scripts/ie_three_spec.py` (append to `CAVEATS` dict ~line 388; new functions after `result_row`, ~line 444)
- Test: `tests/test_ie_three_spec.py` (append at end)

**Interfaces:**
- Consumes: existing `Fit` dataclass (`fit.design.meta`, `fit.design.X`, `fit.params`, `fit.bse`, `fit.nobs`, `fit.retained_firms`, `fit.n_clusters`, `fit.estimator`), `DesignConstraintError`.
- Produces: `ctl2_column(X) -> str` (fail-loud unless exactly one `log_ctl2_*` column); `h2_companion_row(fit, ctl2_p_webb, ctl2_p_rademacher, iv_p_webb, reps, seed, run_id, notes="", wcb_clusters=None) -> dict` with keys, in order: `run_id, dv, iv, spec, variant, sample, estimator, ctl2_col, ctl2_coef, ctl2_se_cluster, ctl2_p_wcb_webb, ctl2_p_wcb_rademacher, iv_col, iv_coef, iv_p_wcb_webb, nobs, retained_firms, n_clusters, reps, seed, wcb_clusters, notes` — Task 3's `_COMPANION_KEYS` must match this order exactly; `CAVEATS["ctl2_year_level"]` containing the substring "year-level".

- [ ] **Step 1: Create the branch**

```bash
git checkout -b thesis/h2-companion-table
```

- [ ] **Step 2: Write the failing tests**

Append to `tests/test_ie_three_spec.py`:

```python
# --- H2 companion primitives (spec 2026-07-06) --------------------------------


def _pooled_b_fit(ctl2_col="ctl2_dpc_budget"):
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="B",
                        sample="bigtech", ctl2_col=ctl2_col)
    return ts.fit_model(d, "ppml")


def test_ctl2_column_locates_budget_and_headcount():
    f = _pooled_b_fit()
    assert ts.ctl2_column(f.design.X) == "log_ctl2_budget"
    f9 = _pooled_b_fit(ctl2_col="ctl2_dpc_headcount")
    assert ts.ctl2_column(f9.design.X) == "log_ctl2_headcount"


def test_ctl2_column_fail_loud():
    f = _pooled_b_fit()
    X = f.design.X
    with pytest.raises(ts.DesignConstraintError, match="exactly one"):
        ts.ctl2_column(X.drop(columns=["log_ctl2_budget"]))
    X2 = X.copy()
    X2["log_ctl2_headcount"] = 1.0
    with pytest.raises(ts.DesignConstraintError, match="exactly one"):
        ts.ctl2_column(X2)


def test_h2_companion_row_reads_same_fit():
    f = _pooled_b_fit()
    row = ts.h2_companion_row(f, ctl2_p_webb=0.5, ctl2_p_rademacher=0.6,
                              iv_p_webb=0.9, reps=199, seed=1, run_id="x")
    assert row["ctl2_col"] == "log_ctl2_budget"
    assert row["ctl2_coef"] == float(f.params["log_ctl2_budget"])
    assert row["ctl2_se_cluster"] == float(f.bse["log_ctl2_budget"])
    assert row["iv_col"] == "iv2_pp"
    assert row["iv_coef"] == float(f.params["iv2_pp"])
    assert row["iv_p_wcb_webb"] == 0.9
    assert row["estimator"] == "ppml"
    assert (row["nobs"], row["n_clusters"]) == (f.nobs, f.n_clusters)


def test_h2_companion_row_refuses_variant_A():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    d = ts.build_design(p, dv="dv1", iv="iv2", spec="pooled", variant="A",
                        sample="bigtech")
    f = ts.fit_model(d, "ppml")
    with pytest.raises(ts.DesignConstraintError, match="variant-B"):
        ts.h2_companion_row(f, 0.5, 0.6, iv_p_webb=0.9, reps=199, seed=1, run_id="x")


def test_caveat_ctl2_year_level_present():
    assert "year-level" in ts.CAVEATS["ctl2_year_level"]
```

- [ ] **Step 3: Run tests to verify they fail**

Run: `python -m pytest tests/test_ie_three_spec.py -k "ctl2_column or h2_companion or ctl2_year_level" -v`
Expected: 5 FAIL (`AttributeError: module 'ie_three_spec' has no attribute 'ctl2_column'` / no `h2_companion_row` / `KeyError: 'ctl2_year_level'`)

- [ ] **Step 4: Implement**

In `scripts/ie_three_spec.py`, add to the `CAVEATS` dict (after the `"ctl1_press"` entry):

```python
    "ctl2_year_level": ("ctl2 (DPC capacity) is year-level — 8 distinct values shared by "
                        "all firms — so firm-clustered inference on it is generous; H2's "
                        "capacity read identifies in pooled/RE only (entry 49.1)."),
```

After `result_row` (before `write_results_csv`), add:

```python
def ctl2_column(X):
    """The capacity regressor of a Spec-B design matrix (log_ctl2_budget, or
    log_ctl2_headcount under R9). Fail-loud: exactly one must be present."""
    cands = [c for c in X.columns if c.startswith("log_ctl2_")]
    if len(cands) != 1:
        raise DesignConstraintError(
            f"H2 companion requires exactly one log_ctl2_* column, found {cands!r}")
    return cands[0]


def h2_companion_row(fit, ctl2_p_webb, ctl2_p_rademacher, iv_p_webb,
                     reps, seed, run_id, notes="", wcb_clusters=None):
    """H2 companion row (spec 2026-07-06): ctl2's coefficient from a variant-B fit
    alongside the headline-IV coefficient from the SAME fit, so each row displays
    the H2 joint signature (beta_footprint, beta_capacity) directly. Key order
    must match the driver's _COMPANION_KEYS (column-order stability across
    estimable and not_estimable row types)."""
    m = fit.design.meta
    if m["variant"] != "B":
        raise DesignConstraintError("H2 companion rows are variant-B fits only")
    c2 = ctl2_column(fit.design.X)
    iv_col = m["iv_col"]
    return {
        "run_id": run_id, "dv": m["dv"], "iv": m["iv"], "spec": m["spec"],
        "variant": m["variant"], "sample": m["sample"], "estimator": fit.estimator,
        "ctl2_col": c2,
        "ctl2_coef": float(fit.params[c2]),
        "ctl2_se_cluster": float(fit.bse[c2]),
        "ctl2_p_wcb_webb": ctl2_p_webb, "ctl2_p_wcb_rademacher": ctl2_p_rademacher,
        "iv_col": iv_col, "iv_coef": float(fit.params[iv_col]), "iv_p_wcb_webb": iv_p_webb,
        "nobs": fit.nobs, "retained_firms": fit.retained_firms,
        "n_clusters": fit.n_clusters, "reps": reps, "seed": seed,
        "wcb_clusters": wcb_clusters, "notes": notes,
    }
```

- [ ] **Step 5: Run tests to verify they pass, then the full module file**

Run: `python -m pytest tests/test_ie_three_spec.py -v`
Expected: all PASS (existing + 5 new)

- [ ] **Step 6: Commit**

```bash
git add scripts/ie_three_spec.py tests/test_ie_three_spec.py
git commit -m "thesis: H2 companion primitives — ctl2_column (fail-loud), h2_companion_row, year-level caveat"
```

---

### Task 2: Module writer — `write_h2_companion_md`

**Files:**
- Modify: `scripts/ie_three_spec.py` (append after `write_markdown_tables`; also two module-level constants)
- Test: `tests/test_ie_three_spec.py` (append at end)

**Interfaces:**
- Consumes: Task 1's `h2_companion_row` dicts; module constants `SEED`, `REPS_P`, `CAVEATS`.
- Produces: `write_h2_companion_md(rows, path) -> None` — markdown with title `H2 companion table — ctl2 (DPC capacity) coefficients from the Spec-B fits`, preamble constants `H2_TITLE` / `H2_PREAMBLE`, dv × iv grouped `tabulate` github tables. `write_markdown_tables` is NOT modified.

- [ ] **Step 1: Write the failing test**

Append to `tests/test_ie_three_spec.py`:

```python
def test_write_h2_companion_md(tmp_path):
    f = _pooled_b_fit()
    row = ts.h2_companion_row(f, 0.5, 0.6, iv_p_webb=0.9, reps=199, seed=1,
                              run_id="primary.dv1.iv2.pooled.B",
                              notes=ts.CAVEATS["ctl2_year_level"])
    out = tmp_path / "h2.md"
    ts.write_h2_companion_md([row], out)
    text = out.read_text()
    assert "# H2 companion table" in text
    assert "beta_capacity > 0" in text          # H2 signature stated in preamble
    assert "year-level" in text                  # caveat in preamble
    assert "three_spec_results.csv" in text      # join-key pointer
    assert "## dv1 x iv2" in text
    assert "ctl2_coef" in text and "iv_coef" in text
    assert f"seed {ts.SEED}" in text
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/test_ie_three_spec.py::test_write_h2_companion_md -v`
Expected: FAIL with `AttributeError: module 'ie_three_spec' has no attribute 'write_h2_companion_md'`

- [ ] **Step 3: Implement**

Append to `scripts/ie_three_spec.py` (after `write_markdown_tables`):

```python
H2_TITLE = "H2 companion table — ctl2 (DPC capacity) coefficients from the Spec-B fits"

H2_PREAMBLE = (
    "H2 (capacity-binding conditional null; PROCESS_LOG entry 29) predicts the joint "
    "signature beta_footprint ~ 0 AND beta_capacity > 0 in the Spec-B (direct-effect) "
    "fits. Each row reports ctl2's coefficient and the headline-IV coefficient from "
    "the SAME fit; `run_id` joins 1:1 to `three_spec_results.csv`, where the headline "
    "IV's full inference (both weight types, CIs where computed) lives. Spec: "
    "docs/superpowers/specs/2026-07-06-h2-companion-table-design.md.")


def write_h2_companion_md(rows, path):
    df = pd.DataFrame(rows)
    lines = [f"# {H2_TITLE}", "", H2_PREAMBLE, "", CAVEATS["ctl2_year_level"], "",
             f"All inference clustered on firm. Bootstrap seed {SEED}; reps as stated "
             f"per row (p-values {REPS_P}; reps=0 rows use an analytic p, named in "
             "notes). DV2 (fine amount) enters all models in EUR millions.", ""]
    show = ["run_id", "estimator", "ctl2_col", "ctl2_coef", "ctl2_se_cluster",
            "ctl2_p_wcb_webb", "ctl2_p_wcb_rademacher", "iv_coef", "iv_p_wcb_webb",
            "nobs", "retained_firms", "n_clusters", "wcb_clusters", "reps", "notes"]
    for (dv, iv), g in df.groupby(["dv", "iv"], sort=False):
        lines += [f"## {dv} x {iv}", "",
                  tabulate(g[show], headers="keys", tablefmt="github",
                           showindex=False, floatfmt=".4g"), ""]
    path.write_text("\n".join(lines))
```

- [ ] **Step 4: Run tests to verify pass**

Run: `python -m pytest tests/test_ie_three_spec.py -v`
Expected: all PASS

- [ ] **Step 5: Commit**

```bash
git add scripts/ie_three_spec.py tests/test_ie_three_spec.py
git commit -m "thesis: H2 companion markdown writer (separate writer; write_markdown_tables untouched)"
```

---

### Task 3: Driver — companion emission, threading, not_estimable policy, output writing

**Files:**
- Modify: `scripts/run_three_spec_analysis.py` (`_run_cell`, `_run_cell_safe`, `run_primary`, `run_robustness`, `main`; new `_COMPANION_KEYS`, `_not_estimable_companion_row`)
- Modify: `tests/test_run_three_spec.py` (update 8 existing call-site unpackings; append new tests)

**Interfaces:**
- Consumes: Task 1's `ts.ctl2_column`, `ts.h2_companion_row`, `ts.CAVEATS["ctl2_year_level"]`; Task 2's `ts.write_h2_companion_md`; existing `ts.score_wcb_pvalue`, `ts.write_results_csv`, `_flag_convergence`, `_flag_degenerate_cov`.
- Produces: `_run_cell(...) -> (row, fit, ci, companion)` and `_run_cell_safe(...) -> (row, fit, ci, companion)` — `companion` is a dict for variant-B cells (estimable or not_estimable), `None` otherwise; `run_primary(panel, reps_p, reps_ci, seed) -> (rows, comp_rows)`; `run_robustness(...) -> (rows, comp_rows)`; `main(...) -> (rows, rob_rows, comp_rows)` and writes `three_spec_h2_companion.md` + `.csv` to outdir; `_COMPANION_KEYS` tuple matching Task 1's key order exactly.

- [ ] **Step 1: Update existing tests for the new arities, and write the failing new tests**

In `tests/test_run_three_spec.py`, change these exact lines (all other lines of those tests stay as they are):

```python
# line 15 (test_primary_grid_shape_and_verdicts):
    rows, _ = drv.run_primary(p, reps_p=199, reps_ci=199, seed=1)
# line 32 (test_singular_cell_reported_not_estimable_others_unaffected):
    rows, _ = drv.run_primary(p, reps_p=199, reps_ci=199, seed=1)
# line 150 (test_wcb_clusters_reports_pre_attrition_cluster_count):
    row, _, _, _ = drv._run_cell(p, "dv1", "iv2", "fe", "A", "bigtech", 199, 199, 1, run_id="x")
# lines 157-159 (test_wcb_clusters_blank_for_non_ppml_rows):
    row_gee, _, _, _ = drv._run_cell(p, "dv1", "iv2", "re", "A", "bigtech", 199, 199, 1, run_id="x")
    row_nb, _, _, _ = drv._run_cell(p, "dv1", "iv2", "pooled", "A", "bigtech", 199, 199, 1,
                                    run_id="x", estimator="negbin")
# line 168 (test_gee_and_negbin_rows_stamp_reps_zero_with_analytic_note):
    row_gee, _, _, _ = drv._run_cell(p, "dv1", "iv2", "re", "A", "bigtech", 199, 199, 1, run_id="x")
# line 171 (same test):
    row_nb, _, _, _ = drv._run_cell(p, "dv1", "iv2", "pooled", "A", "bigtech", 199, 199, 1,
                                    run_id="x", estimator="negbin")
# line 181 (test_primary_spec_b_rows_carry_ctl1_press_caveat):
    rows, _ = drv.run_primary(p, reps_p=199, reps_ci=199, seed=1)
# line 195 (test_robustness_ladder_runs_and_tags):
    rows, _ = drv.run_robustness(p, guo_public_path=_guo_fixture(tmp_path),
                                 reps_p=199, reps_ci=199, seed=1)
```

Extend `test_driver_writes_outputs_and_is_deterministic` — after the three existing `assert (tmp_path / ...).exists()` lines add:

```python
    assert (tmp_path / "three_spec_h2_companion.md").exists()
    assert (tmp_path / "three_spec_h2_companion.csv").exists()
```

after the existing `assert csv_df["run_id"].str.startswith("r1.").any()` line (so `csv_df` is already defined) add:

```python
    first_h2 = (tmp_path / "three_spec_h2_companion.md").read_text()
    first_h2_csv = (tmp_path / "three_spec_h2_companion.csv").read_text()
    comp_df = pd.read_csv(tmp_path / "three_spec_h2_companion.csv")
    assert len(comp_df) == 34  # 24 primary B + R3 2 + R5 2 + R6 4 + R9 2 (amended 2026-07-06)
    assert set(comp_df["run_id"]).issubset(set(csv_df["run_id"]))
```

and after the final three idempotence asserts add:

```python
    assert (tmp_path / "three_spec_h2_companion.md").read_text() == first_h2  # idempotent
    assert (tmp_path / "three_spec_h2_companion.csv").read_text() == first_h2_csv  # idempotent
```

Then append the new tests at the end of the file (before the structural-pins section):

```python
# --- H2 companion table (spec 2026-07-06) -------------------------------------


def test_h2_companion_emitted_for_all_and_only_B_cells():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    _, comp = drv.run_primary(p, reps_p=199, reps_ci=199, seed=1)
    assert len(comp) == 2 * 6 * 2  # pooled-B + re-B per DV x IV
    assert all(c["run_id"].endswith(".B") for c in comp)
    assert {c["spec"] for c in comp} == {"pooled", "re"}


def test_h2_companion_joins_main_grid_and_matches_iv_coef():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    rows, comp = drv.run_primary(p, reps_p=199, reps_ci=199, seed=1)
    main = {r["run_id"]: r for r in rows if str(r["run_id"]).startswith("primary.")}
    for c in comp:
        assert c["run_id"] in main
        m = main[c["run_id"]]
        assert c["iv_coef"] == m["coef"]        # same fit, exact float equality
        assert c["iv_p_wcb_webb"] == m["p_wcb_webb"]
        assert c["estimator"] == m["estimator"]
        assert c["nobs"] == m["nobs"]


def test_h2_companion_inference_split_ppml_wcb_gee_analytic():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    _, comp = drv.run_primary(p, reps_p=199, reps_ci=199, seed=1)
    ppml = [c for c in comp if c["spec"] == "pooled"]
    gee = [c for c in comp if c["spec"] == "re"]
    assert ppml and gee
    assert all(c["reps"] == 199 and c["wcb_clusters"] == 13 for c in ppml)
    assert all(0.0 < c["ctl2_p_wcb_webb"] <= 1.0 for c in ppml)
    assert all(c["reps"] == 0 and c["wcb_clusters"] is None for c in gee)
    assert all("Mancl-DeRouen" in c["notes"] for c in gee)


def test_h2_companion_rows_carry_year_level_caveat_and_key_order():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    _, comp = drv.run_primary(p, reps_p=199, reps_ci=199, seed=1)
    assert all("year-level" in c["notes"] for c in comp)
    assert all(list(c.keys()) == list(drv._COMPANION_KEYS) for c in comp)


def test_h2_companion_not_estimable_policy():
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p["ctl5_dpc_lsa_flag"] = p["iv2_receipts_over_gnistar"] * 100.0  # singular rig
    _, comp = drv.run_primary(p, reps_p=199, reps_ci=199, seed=1)
    assert len(comp) == 2 * 6 * 2  # companion grid completes, nothing skipped
    broken = [c for c in comp if c["run_id"] == "primary.dv1.iv2.pooled.B"]
    assert len(broken) == 1
    assert str(broken[0]["notes"]).startswith("not_estimable")
    assert broken[0]["ctl2_coef"] is None
    assert list(broken[0].keys()) == list(drv._COMPANION_KEYS)


def test_h2_companion_robustness_cells(tmp_path):
    p = ts.toy_panel(seed=3, beta_iv2=0.02)
    p["iv2_gdp"] = p["iv2_receipts_over_gnistar"] * 0.8
    p.loc[(p.firm_id == "meta") & (p.year == 2020), "dv3_proc_days"] = 500.0
    _, comp = drv.run_robustness(p, guo_public_path=_guo_fixture(tmp_path),
                                 reps_p=199, reps_ci=199, seed=1)
    assert sorted({c["run_id"].split(".")[0] for c in comp}) == ["r3", "r5", "r6", "r9"]
    assert len(comp) == 2 + 2 + 4 + 2  # R3 B-cells included (amended 2026-07-06)
    r9 = [c for c in comp if c["run_id"].startswith("r9.")]
    assert len(r9) == 2 and all(c["ctl2_col"] == "log_ctl2_headcount" for c in r9)
    r6 = [c for c in comp if c["run_id"].startswith("r6.")]
    assert len(r6) == 4 and all("selected on the DV" in c["notes"] for c in r6)
```

- [ ] **Step 2: Run the driver tests to verify the new ones fail**

Run: `python -m pytest tests/test_run_three_spec.py -v`
Expected: new `test_h2_companion_*` tests FAIL (arity / missing `_COMPANION_KEYS`); the updated existing tests also FAIL until the driver changes land (unpack arity). That is expected at this step.

- [ ] **Step 3: Implement the driver changes**

In `scripts/run_three_spec_analysis.py`:

**(a)** After `_ROW_KEYS`, add (order must equal `h2_companion_row`'s key order from Task 1):

```python
_COMPANION_KEYS = ("run_id", "dv", "iv", "spec", "variant", "sample", "estimator",
                   "ctl2_col", "ctl2_coef", "ctl2_se_cluster", "ctl2_p_wcb_webb",
                   "ctl2_p_wcb_rademacher", "iv_col", "iv_coef", "iv_p_wcb_webb",
                   "nobs", "retained_firms", "n_clusters", "reps", "seed",
                   "wcb_clusters", "notes")
```

**(b)** In `_run_cell`: after `coef = d.meta["iv_col"]` add `notes_in = notes` (pre-mutation copy — companion notes are built from this, so the GEE branch's appended analytic note is not duplicated). Then, after the estimator `if/elif/else` chain and before the return, add:

```python
    companion = None
    if variant == "B":
        # H2 companion (spec 2026-07-06): ctl2's coefficient from this same fit.
        # PPML cells get score-WCB on the ctl2 column (same machinery, same seed);
        # GEE cells the analytic Mancl-DeRouen p — mirroring the headline convention.
        ctl2_col = ts.ctl2_column(d.X)
        comp_notes = ts.CAVEATS["ctl2_year_level"]
        if notes_in:
            comp_notes += " | " + notes_in
        if est == "ppml":
            c2_pw = ts.score_wcb_pvalue(d, est, ctl2_col, kind="webb", reps=reps_p, seed=seed)
            c2_pr = ts.score_wcb_pvalue(d, est, ctl2_col, kind="rademacher", reps=reps_p, seed=seed)
            comp_reps, comp_wcb = reps_p, d.meta["n_clusters"]
        elif est == "gee":
            z2 = f.params[ctl2_col] / f.bse[ctl2_col]
            c2_pw = c2_pr = float(2 * (1 - norm.cdf(abs(z2))))
            comp_notes = _flag_convergence(comp_notes, f.result)
            comp_notes = _flag_degenerate_cov(comp_notes, f.bse[ctl2_col], c2_pw)
            comp_notes += " | analytic p: Mancl-DeRouen bias-reduced sandwich"
            comp_reps, comp_wcb = 0, None
        else:
            raise ts.DesignConstraintError(
                f"H2 companion covers ppml and gee variant-B cells only, got {est!r}")
        companion = ts.h2_companion_row(f, ctl2_p_webb=c2_pw, ctl2_p_rademacher=c2_pr,
                                        iv_p_webb=p_w, reps=comp_reps, seed=seed,
                                        run_id=run_id, notes=comp_notes,
                                        wcb_clusters=comp_wcb)
```

and change the return to:

```python
    return (ts.result_row(f, p_webb=p_w, p_rademacher=p_r, ci80=ci,
                          reps=reps_used, seed=seed, run_id=run_id, notes=notes,
                          wcb_clusters=wcb_clusters), f, ci, companion)
```

**(c)** After `_not_estimable_row`, add:

```python
def _not_estimable_companion_row(run_id, dv, iv, spec, variant, sample, estimator, seed, exc):
    """not_estimable H2 companion row for a failed variant-B cell — the companion
    grid completes in full, nothing is silently skipped (spec 2026-07-06 section 2)."""
    msg = f"{type(exc).__name__}: {str(exc)[:120]}"
    row = {k: None for k in _COMPANION_KEYS}
    row.update(run_id=run_id, dv=dv, iv=iv, spec=spec, variant=variant, sample=sample,
               estimator=estimator, seed=seed, notes=f"not_estimable: {msg}")
    return row
```

**(d)** In `_run_cell_safe`, replace the `except NOT_ESTIMABLE_EXC` branch's return with:

```python
    except NOT_ESTIMABLE_EXC as e:
        comp = (_not_estimable_companion_row(run_id, dv, iv, spec, variant, sample,
                                             estimator or _est_for(spec), seed, e)
                if variant == "B" else None)
        return (_not_estimable_row(run_id, dv, iv, spec, variant, sample,
                                   estimator or _est_for(spec), seed, e),
                None, None, comp)
```

(the try-branch return needs no edit — it already forwards `_run_cell`'s tuple, now 4-ary; update `_run_cell_safe`'s docstring first line to say "Returns (row, fit, ci, companion)".)

**(e)** In `run_primary`: initialize `rows, comp_rows = [], []`; change the cell call to

```python
                row, fit, ci, comp = _run_cell_safe(panel, dv, iv, spec, variant, "bigtech",
                                                    reps_p, reps_ci, seed,
                                                    run_id=f"primary.{dv}.{iv}.{spec}.{variant}",
                                                    notes=" | ".join(cell_notes),
                                                    want_ci=want_ci)
                rows.append(row)
                if comp is not None:
                    comp_rows.append(comp)
```

(the `cell[(spec, variant)] = (fit, ci, row)` line and the verdict block are unchanged) and change the final line to `return rows, comp_rows`.

**(f)** In `run_robustness`: initialize `rows, comp_rows = [], []` at the top. At every `_run_cell_safe` call site (R1, R2, R3, R4, R5, R6, R7, R9), change the unpacking from `row, _, _ =` to `row, _, _, comp =` and follow each `rows.append(row)` with:

```python
            if comp is not None:
                comp_rows.append(comp)
```

(R8 is built directly, not via `_run_cell_safe` — no companion; leave both its branches alone.) Change the final line to `return rows, comp_rows`. Update the docstring's first line to mention the companion collection.

**(g)** In `main`: change the two run calls and add the companion outputs:

```python
    rows, comp_primary = run_primary(panel, reps_p, reps_ci, args.seed)
```

```python
    rob_rows, comp_rob = run_robustness(panel, args.guo_public, reps_p, reps_ci, args.seed)
```

and after the `write_results_csv` call add:

```python
    comp_rows = comp_primary + comp_rob
    ts.write_h2_companion_md(comp_rows, outdir / "three_spec_h2_companion.md")
    ts.write_results_csv(comp_rows, outdir / "three_spec_h2_companion.csv")
```

change the print to:

```python
    print(f"primary grid: {len(rows)} rows; robustness ladder: {len(rob_rows)} rows; "
          f"H2 companion: {len(comp_rows)} rows -> {outdir}")
```

and the return to `return rows, rob_rows, comp_rows`. Update the module docstring's output list (lines 4–6) to name the two new files.

- [ ] **Step 4: Run the full suite**

Run: `python -m pytest tests/ -q`
Expected: all PASS (135 baseline + Task 1–2's 6 + this task's 6 new; no skips beyond the pre-existing real-output skipif)

- [ ] **Step 5: Commit**

```bash
git add scripts/run_three_spec_analysis.py tests/test_run_three_spec.py
git commit -m "thesis: H2 companion emission through the driver — 34 variant-B rows, not_estimable policy, two new output files"
```

---

### Task 4: Full-reps real run — byte-identity verification, real-output pins, REPRODUCE.md

**Files:**
- Create (generated): `outputs/ie/three_spec_h2_companion.md`, `outputs/ie/three_spec_h2_companion.csv`
- Modify: `tests/test_run_three_spec.py` (append one pin test), `REPRODUCE.md` (Stage 16 section)

**Interfaces:**
- Consumes: Task 3's driver; the frozen real panel `data/ie/processed/combined_panel.csv`.
- Produces: the two real companion outputs; `test_real_h2_companion_structural_pins` (skipif-guarded like the existing pin test).

- [ ] **Step 1: Record the pre-run hashes of the three protected outputs**

```bash
HASHES="/private/tmp/claude-501/-Users-sarahnovotny-Github-research-ASDS-thesis/965d985e-3e8c-4554-ba9f-41cfa7a332fe/scratchpad/h2_pre_hashes.txt"
shasum -a 256 outputs/ie/three_spec_primary.md outputs/ie/three_spec_robustness.md outputs/ie/three_spec_results.csv | tee "$HASHES"
```

- [ ] **Step 2: Full-reps run (default reps 9999/1999, seed 20260704 — no flags needed)**

```bash
python scripts/run_three_spec_analysis.py
```

Expected stdout: `primary grid: 72 rows; robustness ladder: 34 rows; H2 companion: 34 rows -> outputs/ie` (72 = 60 primary + 12 verdicts; ladder 34 = R1–R9; companion 34 per the amended count). Takes minutes (bootstrap CIs dominate).

- [ ] **Step 3: Verify byte-identity + new files**

```bash
HASHES="/private/tmp/claude-501/-Users-sarahnovotny-Github-research-ASDS-thesis/965d985e-3e8c-4554-ba9f-41cfa7a332fe/scratchpad/h2_pre_hashes.txt"
shasum -a 256 -c "$HASHES"
git status --porcelain outputs/ie/
```

Expected: all three `OK` from shasum; git status shows exactly two untracked files (`?? .../three_spec_h2_companion.md`, `?? .../three_spec_h2_companion.csv`) and **no modified files** under `outputs/ie/`. If any protected file changed: STOP — this is a defect; do not commit; report which file diverged.

- [ ] **Step 4: Append the real-output pin test**

Append to `tests/test_run_three_spec.py` (after `test_real_output_structural_pins`):

```python
REAL_COMP_CSV = Path(__file__).resolve().parent.parent / "outputs" / "ie" / "three_spec_h2_companion.csv"


@pytest.mark.skipif(not (REAL_CSV.exists() and REAL_COMP_CSV.exists()),
                    reason="real outputs not generated")
def test_real_h2_companion_structural_pins():
    comp = pd.read_csv(REAL_COMP_CSV)
    res = pd.read_csv(REAL_CSV)
    assert len(comp) == 34  # 24 primary B + R3 2 + R5 2 + R6 4 + R9 2 (amended 2026-07-06)
    assert set(comp["run_id"]).issubset(set(res["run_id"]))
    assert set(comp["estimator"].dropna()) <= {"ppml", "gee"}
    # iv_coef must equal the main grid's coef for the same run_id (same fit)
    joined = comp.merge(res[["run_id", "coef"]], on="run_id", how="left")
    est = joined[joined["iv_coef"].notna()]
    assert len(est) > 0
    assert (est["iv_coef"] == est["coef"]).all()
    r9 = comp[comp["run_id"].str.startswith("r9.")]
    assert (r9["ctl2_col"] == "log_ctl2_headcount").all()
```

- [ ] **Step 5: Run the full suite (pin test now live)**

Run: `python -m pytest tests/ -q`
Expected: all PASS, including `test_real_h2_companion_structural_pins`

- [ ] **Step 6: Extend REPRODUCE.md Stage 16**

Read the existing Stage 16 section of `REPRODUCE.md` and add, at its end, a short subsection:

```markdown
### 16.1 — H2 companion table (2026-07-06)

The same driver run also writes the H2 companion outputs (spec
`docs/superpowers/specs/2026-07-06-h2-companion-table-design.md`):

- `outputs/ie/three_spec_h2_companion.md` — ctl2 (DPC capacity) coefficient from
  every variant-B fit (34 rows: 24 primary pooled-B/re-B, R3 ×2, R5 ×2, R6 ×4, R9 ×2),
  score-WCB p (Webb + Rademacher, seed 20260704) in PPML cells, analytic
  Mancl–DeRouen in GEE cells, alongside the headline-IV coefficient from the same
  fit (the H2 joint signature). `run_id` joins 1:1 to `three_spec_results.csv`.
- `outputs/ie/three_spec_h2_companion.csv` — machine-readable companion grid.

The three Stage-16 outputs regenerate byte-identical; the companion is additive.
```

(Adjust the heading level/numbering to match how REPRODUCE.md actually structures stages — follow the file's existing convention.)

- [ ] **Step 7: Commit**

```bash
git add outputs/ie/three_spec_h2_companion.md outputs/ie/three_spec_h2_companion.csv tests/test_run_three_spec.py REPRODUCE.md
git commit -m "thesis: H2 companion real run — 34 rows, three protected outputs byte-identical, pins + REPRODUCE 16b"
```

---

### Task 5 (controller, not subagent): Close-out

- [ ] Whole-branch review (subagent-driven-development final review step) against the spec.
- [ ] PROCESS_LOG entry 52 (research-decision-log): what the companion reports, the two pre-registered decisions (score-WCB on ctl2; all-B-cells scope), the byte-identity verification result, and the first substantive H2 read (ctl2 coefficient signs/p-values — record, don't interpret beyond sign).
- [ ] Staleness sweep (research-check-staleness): HANDOFF Day-1 item 1 marked done; CLAUDE.md session history line; spec status header if needed.
- [ ] Merge `thesis/h2-companion-table` → `main` (explicit-path hygiene: verify `git merge --stat` shows only intended files), push.
- [ ] HANDOFF refresh (research-project-handoff) at session close.
