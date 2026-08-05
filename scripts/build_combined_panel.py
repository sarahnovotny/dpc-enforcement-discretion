"""Stage 14 — combined panel: row-concatenate the control-cohort panel (32) and
the Big Tech panel (104) into one 136-row firm x year frame.

Both panels now carry IV1/fines in EUR (control reconciled to EUR in entry 44),
so they share a currency basis. The control panel's columns are a subset of the
Big Tech panel's (verified by the schema-concat test); Big-Tech-only columns
(wedge, holding/staffed splits, imputed euro split, dv2_draft, ctl1,
orbis_entity_captured) are NaN for control rows. The `sample` column
('control' | 'bigtech') carries the partition.

Inputs:  data/ie/processed/control_cohort_panel.csv  (32)
         data/ie/processed/bigtech_panel.csv          (104)
Output:  data/ie/processed/combined_panel.csv          (136)
"""

import argparse
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
CTRL = BASE / "data" / "ie" / "processed" / "control_cohort_panel.csv"
BIGTECH = BASE / "data" / "ie" / "processed" / "bigtech_panel.csv"
OUT = BASE / "data" / "ie" / "processed" / "combined_panel.csv"


def build_combined(ctrl: pd.DataFrame, bigtech: pd.DataFrame) -> pd.DataFrame:
    """Row-concat the two panels; column order follows the Big Tech superset."""
    # fail-loud invariants
    assert set(ctrl.columns) <= set(bigtech.columns), (
        "control columns must be a subset of Big Tech columns")
    assert set(ctrl["firm_id"]).isdisjoint(set(bigtech["firm_id"])), (
        "control and Big Tech firm_id sets must be disjoint")
    assert (ctrl["sample"] == "control").all(), "control sample tag"
    assert (bigtech["sample"] == "bigtech").all(), "bigtech sample tag"
    for df, name in [(ctrl, "control"), (bigtech, "bigtech")]:
        assert (df["iv1_ccy"].dropna() == "EUR").all(), f"{name} iv1 not EUR"

    combined = pd.concat([bigtech, ctrl], ignore_index=True)
    combined = combined[bigtech.columns]  # Big Tech superset order

    # dv1_all_enf_count (Extension E robustness column, review-major-fixes
    # CP1): for control rows this is NOT a Big-Tech-only NaN column. The DPC
    # decisions census (data/ie/dpc_decisions/dpc_decisions_census.csv) has
    # no no_violation-outcome rows for any control firm (boi/centric/viec/
    # vodafone_ie are all-adverse in-census), so "all decisions incl.
    # no-violation" collapses to the already-verified dv1_enf_count for
    # controls; backfill it explicitly rather than leaving the concat NaN.
    # dv2_draft_lo/dv2_draft_hi (Art-65 draft-fine corpus endpoints) and
    # iv2_staffed_over_gnistar (staffed-receipts denominator split) have no
    # control-firm analog (no Art-65 corpus rows, no staffed/holding split
    # for controls) and remain NaN via the concat above.
    is_ctrl = combined["sample"] == "control"
    combined.loc[is_ctrl, "dv1_all_enf_count"] = combined.loc[is_ctrl, "dv1_enf_count"]

    # dv2_ex65 (review2 Task 2, R24): same reasoning as dv1_all_enf_count above.
    # The EDPB Article-65 corpus contains only meta and bytedance rows -- every
    # control decision is a domestic, non-Article-60 DPC decision, so "DV2 net of
    # Article-65 decisions" collapses to dv2_fine_amount for controls.
    # Backfilled explicitly rather than left NaN by the concat, which would
    # silently listwise-drop all 32 control rows from any combined-sample fit.
    if "dv2_ex65" in combined.columns:
        combined.loc[is_ctrl, "dv2_ex65"] = combined.loc[is_ctrl, "dv2_fine_amount"]

    return combined.sort_values(["sample", "firm_id", "year"]).reset_index(drop=True)


def main(argv=None) -> None:
    """Build and write the combined panel.

    `--bigtech-panel` / `--output` (R21, Moderate 14, review-major-fixes
    Task 12, spec 2026-07-06 sec 3c): let an ADOPTION-year combined panel be
    produced (assemble_bigtech_panel.py --year-basis adoption's output as
    `--bigtech-panel`, `combined_panel_adoption.csv` as `--output`) without
    touching the primary combined_panel.csv. The control panel input (CTRL)
    is not overridable here: controls' DV1/DV2 are not year-basis-sensitive
    (they come from a separate, already-fixed pipeline), so there is no
    adoption-year variant of it to swap in.

    `--year-basis` (R21 fix round, 2026-07-07): the DV1 year-bucketing basis
    the INPUT bigtech panel was built on, passed through to
    collect_oss_flags.apply_ctl3 so the ctl3 corpus join keys on the matching
    year column (announcement `year` vs census `adopted_year`) -- apply_ctl3's
    fail-loud DV1-count guard otherwise correctly rejects the basis-mixed
    pairing (the CP2 integration crash this flag closes). `--bigtech-panel`
    and `--year-basis` must therefore be chosen CONSISTENTLY: an adoption
    bigtech panel under the announcement basis (or vice versa) is a build
    error, and a cheap filename-based footgun guard below catches the common
    case before any file is read. Default "announcement" -- the default
    output stays byte-identical to the pre-flag behaviour.
    """
    ap = argparse.ArgumentParser()
    ap.add_argument("--bigtech-panel", default=str(BIGTECH))
    ap.add_argument("--output", default=str(OUT))
    ap.add_argument("--year-basis", choices=("announcement", "adoption"),
                    default="announcement",
                    help="DV1 year basis of the input bigtech panel; passed "
                         "through to the ctl3 corpus join (R21 fix round)")
    args = ap.parse_args(argv)

    # Footgun guard (assert-lite): an adoption-named bigtech panel paired with
    # the announcement basis would crash later in apply_ctl3's DV1 guard with
    # a less actionable message -- catch the common mistake up front, before
    # any file is read.
    if "adoption" in Path(args.bigtech_panel).name and args.year_basis == "announcement":
        raise ValueError(
            f"--bigtech-panel {Path(args.bigtech_panel).name!r} looks like an "
            "adoption-basis panel but --year-basis is 'announcement'; pass "
            "--year-basis adoption so the ctl3 corpus join keys on the "
            "decision-adopted year the panel's DV1 was built on")

    ctrl = pd.read_csv(CTRL)
    bigtech = pd.read_csv(args.bigtech_panel)
    combined = build_combined(ctrl, bigtech)

    # DV3 (inquiry duration) — projected on from the curated corpus if present.
    import collect_dv3_durations as dv3
    if dv3.CORPUS.exists():
        dv3.crosscheck_tracker(dv3.load_corpus())  # QC gate
        combined = dv3.apply_dv3(combined)
        n_dv3 = int(combined["dv3_proc_days"].notna().sum())
        print(f"DV3 applied: {n_dv3} firm-years with an inquiry-duration value")
    else:
        print("DV3 corpus not present — dv3_proc_days left NaN")

    # ctl2 (DPC capacity, year-level) — from the curated corpus if present.
    import collect_dpc_capacity as cap
    if cap.CORPUS.exists():
        combined = cap.apply_ctl2(combined)
        n_ctl2 = int(combined["ctl2_dpc_budget"].notna().sum())
        print(f"ctl2 applied: {n_ctl2} rows with a DPC budget value")
    else:
        print("ctl2 corpus not present — ctl2 columns left NaN")

    # ctl3 (OSS share, Big Tech decisions) — from the curated flags if present.
    # year_basis passes through so the corpus join keys on the same year
    # convention the input bigtech panel's DV1 was built on (R21 fix round).
    import collect_oss_flags as oss
    if oss.CORPUS.exists():
        combined = oss.apply_ctl3(combined, year_basis=args.year_basis)
        n_ctl3 = int(combined.loc[combined["sample"] == "bigtech",
                                  "ctl3_oss_share"].notna().sum())
        print(f"ctl3 applied: {n_ctl3} Big Tech firm-years with an OSS share")
    else:
        print("ctl3 corpus not present — Big Tech ctl3 left NaN")

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    combined.to_csv(out_path, index=False)
    print(f"Wrote {out_path} ({len(combined)} rows x {len(combined.columns)} cols)")
    print(combined.groupby("sample").agg(
        firms=("firm_id", "nunique"), rows=("firm_id", "size"),
        iv1_years=("iv1_ie_receipts", lambda s: int(s.notna().sum())),
    ).to_string())


if __name__ == "__main__":
    main()
