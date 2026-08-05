"""DV3 — inquiry-duration reconstruction for the DPC enforcement decisions.

Per PROCESS_LOG entry 40 (post-FOI-refusal, B-fallback active): DV3 was
re-specified to inquiry-commencement -> decision (primary) with a
complaint/incident -> decision overlay populated only where a public document
discloses a start anchor.

Commencement dates live in prose inside DPC decision PDFs, EDPB binding
decisions, and DPC press releases -- not in any API -- so the reproducible
artifact is a *curated, cited corpus* where every date carries a source URL and a
verbatim quote (the same pattern as data/ie/noyb_edpb/edpb_art65_corpus.csv).
This module is the deterministic, offline half: it reads the corpus, computes
per-decision durations, rolls them up to firm-year, and cross-checks each
decision date against the Enforcement Tracker.

Design: docs/superpowers/specs/2026-07-03-dv3-inquiry-duration-design.md
"""
from io import StringIO
from pathlib import Path

import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
CORPUS = BASE / "data" / "ie" / "dpc_decisions" / "dv3_inquiry_durations.csv"
ENF_TRACKER = BASE / "data" / "eu" / "enforcement" / "enforcement_tracker.csv"

DAYS_PER_MONTH = 30.44

# Columns every corpus row must carry.
REQUIRED_COLUMNS = [
    "etid", "firm_id", "year", "controller",
    "decision_date", "decision_date_src",
    "commencement_date", "commencement_precision",
    "commencement_src", "commencement_quote",
    "incident_date", "incident_precision", "incident_src", "incident_quote",
    "note",
]


def _blank(v) -> bool:
    """True for None / NaN / empty-or-whitespace string."""
    if v is None:
        return True
    if isinstance(v, float) and np.isnan(v):
        return True
    return str(v).strip() == ""


def normalize_date(raw, precision="day"):
    """Normalize a disclosed date to a pandas Timestamp.

    - precision 'day'  : parse as-is (expects ISO YYYY-MM-DD).
    - precision 'month': parse and place at the 15th (mid-month) -- a +/-15-day
      placement, immaterial at the ~2-year scale of these inquiries and flagged
      via the precision column for any sensitivity check.
    - precision 'year' : place at 1 July (mid-year).
    - blank            : pd.NaT.
    """
    if _blank(raw):
        return pd.NaT
    ts = pd.to_datetime(str(raw).strip())
    p = str(precision).strip().lower()
    if p == "month":
        return ts.replace(day=15)
    if p == "year":
        return ts.replace(month=7, day=1)
    return ts


def load_corpus(path: Path = CORPUS) -> pd.DataFrame:
    """Read the curated corpus, stripping leading '#' comment lines (so '#'
    inside quoted fields survives), and add normalized-date columns."""
    with open(path) as fh:
        body = "".join(ln for ln in fh if not ln.lstrip().startswith("#"))
    df = pd.read_csv(StringIO(body), dtype=str)
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise AssertionError(f"corpus missing columns: {missing}")
    df["year"] = df["year"].astype(int)
    df["decision_dt"] = df["decision_date"].map(lambda d: normalize_date(d, "day"))
    df["commencement_dt"] = df.apply(
        lambda r: normalize_date(r["commencement_date"], r["commencement_precision"]),
        axis=1,
    )
    df["incident_dt"] = df.apply(
        lambda r: normalize_date(r["incident_date"], r["incident_precision"]), axis=1
    )
    return df


def decision_durations(df: pd.DataFrame) -> pd.DataFrame:
    """Per-decision inquiry & overlay durations in days; NaN where the start
    anchor is unobserved. Raises if any observed duration is negative."""
    out = df.copy()
    out["dv3_inquiry_days"] = (out["decision_dt"] - out["commencement_dt"]).dt.days
    out["dv3_complaint_days"] = (out["decision_dt"] - out["incident_dt"]).dt.days
    for col in ("dv3_inquiry_days", "dv3_complaint_days"):
        bad = out[out[col].notna() & (out[col] < 0)]
        if len(bad):
            raise AssertionError(
                f"negative {col} for "
                f"{bad[['etid', 'firm_id', 'year']].to_dict('records')}"
            )
    return out


def firm_year_dv3(df: pd.DataFrame) -> pd.DataFrame:
    """Roll per-decision durations up to firm-year.

    dv3_proc_days           = MEAN inquiry duration over that firm-year's
                              decisions that have an observed commencement date.
                              (Rollup is a documented choice; the per-decision
                              long table from decision_durations() is the source
                              of record, so max/median are a one-line swap.)
    dv3_n_decisions_timed   = # decisions in the firm-year with an observed
                              commencement (coverage transparency).
    dv3_n_decisions         = # decisions in the firm-year (total).
    dv3_complaint_days      = MEAN overlay duration where observed, else NaN.
    """
    d = decision_durations(df)
    rows = []
    for (firm, yr), g in d.groupby(["firm_id", "year"]):
        timed = g["dv3_inquiry_days"].dropna()
        overlay = g["dv3_complaint_days"].dropna()
        rows.append(
            {
                "firm_id": firm,
                "year": int(yr),
                "dv3_proc_days": float(timed.mean()) if len(timed) else np.nan,
                "dv3_n_decisions_timed": int(len(timed)),
                "dv3_n_decisions": int(len(g)),
                "dv3_complaint_days": float(overlay.mean()) if len(overlay) else np.nan,
            }
        )
    return pd.DataFrame(rows).sort_values(["firm_id", "year"]).reset_index(drop=True)


def crosscheck_tracker(
    df: pd.DataFrame, tracker_path: Path = ENF_TRACKER, tol_days: int = 21
) -> list[tuple[str, int]]:
    """Assert each corpus decision_date (where an etid is present) is within
    tol_days of the Enforcement Tracker date for that etid. A data-quality guard
    against a mis-keyed / mis-transcribed decision date, not a semantic gate:
    the corpus stores the decision-*adopted* date (the true end of the inquiry),
    which legitimately precedes the tracker's *announcement* date by up to ~3
    weeks for some decisions, so the tolerance is set accordingly. Control rows
    carry no etid (curated directly from decision PDFs) and are not checked.
    Returns [(etid, delta_days), ...]."""
    t = pd.read_csv(tracker_path)[["etid", "date"]].dropna()
    t["tracker_dt"] = pd.to_datetime(t["date"], errors="coerce")
    keyed = df[~df["etid"].map(_blank)].merge(t, on="etid", how="left")
    deltas: list[tuple[str, int]] = []
    for r in keyed.itertuples():
        if pd.isna(r.tracker_dt) or pd.isna(r.decision_dt):
            continue  # intention-notice rows carry no decision_date
        delta = abs((r.decision_dt - r.tracker_dt).days)
        deltas.append((r.etid, delta))
        if delta > tol_days:
            raise AssertionError(
                f"{r.etid}: corpus decision_date {r.decision_dt.date()} vs "
                f"tracker {r.tracker_dt.date()} = {delta}d > {tol_days}d tol"
            )
    return deltas


DV3_PANEL_COLS = [
    "dv3_proc_days",          # already present in the panels (was all-NaN); filled here
    "dv3_n_decisions_timed",
    "dv3_n_decisions",
    "dv3_complaint_days",
]


def apply_dv3(panel: pd.DataFrame, corpus_path: Path = CORPUS) -> pd.DataFrame:
    """Project the firm-year DV3 rollup onto a firm x year panel.

    Left-joins firm_year_dv3() onto `panel` by (firm_id, year), FILLING the
    existing (all-NaN) dv3_proc_days column and adding dv3_n_decisions_timed /
    dv3_n_decisions / dv3_complaint_days. Rows with no enforcement stay NaN /
    0-count (correct -- no inquiry). Row count is unchanged.
    """
    fy = firm_year_dv3(load_corpus(corpus_path))
    out = panel.copy()
    n_before = len(out)
    # drop the old placeholder dv3_proc_days so the join brings the filled one
    out = out.drop(columns=[c for c in DV3_PANEL_COLS if c in out.columns])
    out = out.merge(fy[["firm_id", "year"] + DV3_PANEL_COLS], on=["firm_id", "year"], how="left")
    # non-enforcement rows: no decisions -> counts are 0, durations NaN
    out["dv3_n_decisions_timed"] = out["dv3_n_decisions_timed"].fillna(0).astype(int)
    out["dv3_n_decisions"] = out["dv3_n_decisions"].fillna(0).astype(int)
    assert len(out) == n_before, "apply_dv3 changed row count"
    return out


def main() -> None:
    df = load_corpus()
    crosscheck_tracker(df)  # QC gate
    fy = firm_year_dv3(df)
    n_timed = int((fy["dv3_n_decisions_timed"] > 0).sum())
    print(f"DV3 corpus: {len(df)} decisions across {fy.shape[0]} firm-years")
    print(f"  firm-years with >=1 timed inquiry: {n_timed}/{fy.shape[0]}")
    print(fy.to_string(index=False))


if __name__ == "__main__":
    main()
