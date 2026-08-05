"""R18 home-LSA placebo DV (peer review Major 10; review-major-fixes Task 12,
spec 2026-07-06 sec 1 D3 + sec 3c).

Builds a firm x year panel of the four non-IE-LSA Big Tech firms' (amazon,
booking, snap, alibaba; PROCESS_LOG entry 28's ctl5 assignment) enforcement
by their OWN home-country supervisory authority (the "home LSA"), from the
same public GDPR Enforcement Tracker used for the IE DV1/DV2 layer
(bigtech_dv.py) -- but filtered to each firm's home country instead of
Ireland. This is a placebo test: these firms' HOME-regulator enforcement is
mechanically unrelated to the DPC, so if it appears to correlate with the
firm's IE footprint (iv2), that would flag iv2 as a general "big firm gets
fined a lot" proxy rather than something IE-DPC-specific; the expected/
reportable outcome (spec sec 1 "Placebo fallback") is that it does not (or
is too small-sample to estimate at all).

HOME_LSA maps firm_id -> the tracker's own `country` column value (the full,
upper-case country name -- NOT `country_code`, which is blank/NaN for the
United Kingdom in this tracker snapshot since GB has not been an EU/EEA
member since Brexit) for that firm's home-country LSA:
    amazon  -> LUXEMBOURG        (CNPD; Amazon Europe Core S.a r.l.)
    booking -> THE NETHERLANDS   (AP; Booking.com B.V.)
    snap    -> UNITED KINGDOM    (ICO; the tracker carries UK rows generally,
                                  but none naming Snap -- kept anyway per the
                                  task brief, so the panel documents a
                                  register-checked all-zero placebo row for
                                  Snap rather than silently omitting the firm)
    alibaba -> THE NETHERLANDS   (AP; no Alibaba/AliExpress row found either)

Controller-name matching is a case-insensitive substring test against the
tracker's `controller` column, scoped by the home-country filter above (so,
e.g., Amazon's non-LU logistics fines in Spain/Italy/France never enter the
amazon home-LSA count):
    amazon:  contains "amazon"
    booking: contains "booking"
    snap:    contains "snap"
    alibaba: contains "alibaba" or "aliexpress"

--- FINE_OVERRIDES: ETid-778 (Amazon Europe Core S.a r.l., LUXEMBOURG, 2021) ---
The tracker's own `fine_eur_numeric` for this row is 0.0, but the CNPD's
16 July 2021 decision against Amazon Europe Core S.a r.l. imposed a EUR 746
million fine, publicly disclosed in Amazon.com Inc.'s Form 10-Q for the
quarterly period ended June 30, 2021 (filed 2021-07-30, SEC accession
0001018724-21-000020). Verified live 2026-07-07 (this task) by fetching the
filing directly from SEC EDGAR with a descriptive User-Agent (SEC's fair-
access policy requires one; a bare `curl` without one returns HTTP 403):

    URL: https://www.sec.gov/Archives/edgar/data/1018724/000101872421000020/amzn-20210630.htm

    Quote (Part II, Item 1, Legal Proceedings): "On July 16, 2021, the
    Luxembourg National Commission for Data Protection (the "CNPD") issued a
    decision against Amazon Europe Core S.a r.l. claiming that Amazon's
    processing of personal data did not comply with the EU General Data
    Protection Regulation. The decision imposes a fine of EUR 746 million and
    corresponding practice revisions."

The override never edits the source tracker CSV; it is applied at load time
only, fail-loud (`_apply_overrides`): if the ETid appears in the loaded
tracker at all, it must appear EXACTLY once, else the tracker snapshot has
drifted since this override was recorded and needs re-verification.
"""
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
ENF_TRACKER = BASE / "data" / "eu" / "enforcement" / "enforcement_tracker.csv"

YEARS = list(range(2018, 2026))

# firm_id -> tracker `country` value for that firm's home-country LSA
# (per the panel's ctl5_dpc_lsa_flag assignment, PROCESS_LOG entry 28).
HOME_LSA: dict[str, str] = {
    "amazon": "LUXEMBOURG",
    "booking": "THE NETHERLANDS",
    "snap": "UNITED KINGDOM",
    "alibaba": "THE NETHERLANDS",
}

# firm_id -> tuple of case-insensitive substring patterns matched against the
# tracker's `controller` column (see module docstring for the per-firm
# rationale).
ALIASES: dict[str, tuple[str, ...]] = {
    "amazon": ("amazon",),
    "booking": ("booking",),
    "snap": ("snap",),
    "alibaba": ("alibaba", "aliexpress"),
}

# etid -> (override fine_eur, source_url, verbatim_quote). See module
# docstring for the full citation; verified live against SEC EDGAR 2026-07-07.
FINE_OVERRIDES: dict[str, tuple] = {
    "ETid-778": (
        746_000_000.0,
        "https://www.sec.gov/Archives/edgar/data/1018724/000101872421000020/amzn-20210630.htm",
        "On July 16, 2021, the Luxembourg National Commission for Data "
        "Protection (the “CNPD”) issued a decision against Amazon "
        "Europe Core S.à r.l. claiming that Amazon’s processing of "
        "personal data did not comply with the EU General Data Protection "
        "Regulation. The decision imposes a fine of € 746 million and "
        "corresponding practice revisions.",
    ),
}


def _apply_overrides(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of `df` with a `fine_amt` column: fine_eur_numeric with
    NaN -> 0.0, then FINE_OVERRIDES applied on top. Fail-loud: an override
    ETid present in `df` must match EXACTLY one row (a re-pulled tracker
    snapshot that duplicates or drops the row has drifted and needs
    re-verification); an override ETid absent from `df` entirely is a no-op
    (lets this function run safely against small/synthetic fixtures that
    don't carry every override row)."""
    out = df.copy()
    out["fine_amt"] = pd.to_numeric(out["fine_eur_numeric"], errors="coerce").fillna(0.0)
    for etid, (amt, _url, _quote) in FINE_OVERRIDES.items():
        mask = out["etid"].astype(str).str.strip() == etid
        n = int(mask.sum())
        if n == 0:
            continue
        assert n == 1, (
            f"FINE_OVERRIDES[{etid!r}] matched {n} rows (expected exactly 1) -- "
            "tracker snapshot changed; re-verify the override."
        )
        out.loc[mask, "fine_amt"] = amt
    return out


def build_home_lsa_panel(tracker_path=None) -> pd.DataFrame:
    """Build the 4-firm x 2018-2025 (32-row) home-LSA placebo panel.

    Parameters
    ----------
    tracker_path : str | Path | None
        Path to a GDPR Enforcement Tracker CSV (same schema as
        data/eu/enforcement/enforcement_tracker.csv: at minimum `etid`,
        `country`, `controller`, `year`, `fine_eur_numeric`). Defaults to the
        real production tracker.

    Returns
    -------
    DataFrame[firm_id, year, dv1_home_count, dv2_home_eur] -- zero-filled
    (not NaN) for every (firm_id, year) combination with no matching tracker
    row: the register (this tracker) is treated as complete for the purposes
    of this placebo, so absence = a genuine zero, the same evidential
    convention as the panel's lobbying non-registrant zeros (entry 43) and
    the CORE register-verified snap/alibaba IE-footprint zeros (R10).
    """
    path = Path(tracker_path) if tracker_path else ENF_TRACKER
    df = pd.read_csv(path)
    df = _apply_overrides(df)
    df["year_int"] = pd.to_numeric(df["year"], errors="coerce")
    country_upper = df["country"].astype(str).str.strip().str.upper()
    controller_lower = df["controller"].astype(str).str.lower()

    grid = pd.DataFrame(
        [(f, y) for f in HOME_LSA for y in YEARS], columns=["firm_id", "year"]
    )

    obs_frames = []
    for firm_id, country in HOME_LSA.items():
        patterns = ALIASES[firm_id]
        mask = (country_upper == country) & controller_lower.apply(
            lambda s, pats=patterns: any(p in s for p in pats)
        )
        sub = df[mask]
        if sub.empty:
            continue
        bad_year = sub[sub["year_int"].isna()]
        assert bad_year.empty, (
            f"{firm_id}: unparseable year in home-LSA rows:\n"
            f"{bad_year[['etid', 'controller', 'year']].to_string()}"
        )
        agg = (
            sub.assign(year=sub["year_int"].astype(int))
            .groupby("year")
            .agg(dv1_home_count=("fine_amt", "size"), dv2_home_eur=("fine_amt", "sum"))
            .reset_index()
        )
        agg["firm_id"] = firm_id
        obs_frames.append(agg[["firm_id", "year", "dv1_home_count", "dv2_home_eur"]])

    obs = (
        pd.concat(obs_frames, ignore_index=True)
        if obs_frames
        else pd.DataFrame(columns=["firm_id", "year", "dv1_home_count", "dv2_home_eur"])
    )
    out = grid.merge(obs, on=["firm_id", "year"], how="left")
    out["dv1_home_count"] = out["dv1_home_count"].fillna(0).astype(int)
    out["dv2_home_eur"] = out["dv2_home_eur"].fillna(0.0)
    return out.sort_values(["firm_id", "year"]).reset_index(drop=True)
