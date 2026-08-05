"""Assemble the 13-firm Big Tech panel (firm x year, 2018-2025 = 104 rows).

Spec: docs/superpowers/specs/2026-06-19-bigtech-panel-design.md
Sources (all read-only):
- data/ie/orbis/2026-07-02_bigtech_batch46/bigtech_orbis_tidy.csv   (IV1/IV3/layers/wedge)
- data/ie/cso/cso_macro.csv                                  (IV2/IV2_gdp)
- data/ie/lobbying_ie/lobbying_bigtech.csv                   (IV4/IV5)
- data/eu/enforcement/enforcement_tracker.csv  (via bigtech_dv)  (DV1/DV2)
- data/ie/noyb_edpb/edpb_art65_corpus.csv                    (dv2_draft, ctl6)
Currency: turnover/fines in EUR (th EUR for receipts).

--- IV4/IV5 lobbying: POPULATED (2026-07-02, PROCESS_LOG entry 43) ---
lobbying_bigtech.csv is now produced by collect_lobbying_ie.py (standalone pull
of the public api.lobbying.ie register). iv4_lobby_activity (return count) and
iv5_lobby_reach (distinct senior DPOs) are observed for all 13 firms × 2018–2025:
real counts for the 8 registered filers, observed 0 for the 5 confirmed
non-registrants (the statutory register is complete, so absence = true zero).
If the file is ever absent the loader falls back to NaN (unobserved), never 0.

--- Euro split (former Adaptation 2 — POPULATED 2026-07-03) ---
iv1_local_imputed = iv3_ie_employment x imputation_benchmark (Vodafone-anchored
EUR th/employee, control panel EUR since entry 44); iv1_routed_imputed =
max(iv1_ie_receipts - iv1_local_imputed, 0). NaN where iv3/iv1 unobserved.
Robustness/appendix only (spec §6).

--- orbis_entity_captured: coverage-legibility column ---
New column (not in control_cohort_panel.csv) indicating whether >= 1 IE entity
was pulled for this firm from bigtech_orbis_tidy.csv.  Distinguishes structural-
zero IE footprint (snap/alibaba, orbis_entity_captured=0 — no IE main-
establishment exists) from unpulled-operating-entity or holding-shell-only cases
(alphabet/booking, orbis_entity_captured=1 — entity captured but iv1 may be
NaN because the entity is a shell with no reported turnover).

--- ADAPTATION 3: C1 consolidation caveat for Apple ---
iv1_ie_receipts is the SUM across ALL IE entities for each firm-year (sum-all
behaviour preserved). Apple's primary IE entity IE076941 (Apple Operations
International Limited) carries a C1 (global consolidated) accounting code, with
turnover figures in the ~€134-228bn range that likely absorb receipts from other
Apple IE subsidiaries (Apple Distribution International, Apple Sales International,
etc.). This is a known double-count risk flagged in PROCESS_LOG entry 41. The
sum-all behaviour is kept for the primary panel; a robustness pass should exclude
IE076941 from the Apple sum and re-run IV1 with standalone (U1/U2) entities only.

--- R10 confirmed-absent encoding (peer review Major 10; review-major-fixes
Task 2, 2026-07-06) ---
snap and alibaba have NO Irish entity in-window, register-verified by the CORE
check (data/ie/cro/core_absence_check_2026-07-06/): iv1_ie_receipts and
iv3_ie_employment are observed zeros of the same evidential class as the
lobbying non-registrant zeros, not missing data (the prior NaN encoding
under-weighted these firms as "unobserved" in specs that skip NaN rows).
iv_source == "confirmed_absent_core_2026-07-06" flags the provenance.
iv2_receipts_over_gnistar / iv2_staffed_over_gnistar compute as genuine 0
wherever the CSO GNI* denominator is published (NaN only for 2025, where GNI*
is itself unpublished).

--- iv2_staffed_over_gnistar (peer review Major 6) ---
Staffed-receipts analog of iv2_receipts_over_gnistar: same denominator
(CSO GNI*, EUR m) and the same th-EUR -> EUR-m units handling, with the
numerator swapped from iv1_ie_receipts (all layers) to iv1_staffed_receipts
(operating-tagged entities only). Robustness companion to iv2 -- distinguishes
"IE footprint including holding-company pass-through" from "IE footprint from
staffed operating entities only."

--- LinkedIn 477441 CRO gap-fill (peer review Moderate 24, 2026-07-06) ---
Microsoft's DV1/DV2 already include LinkedIn Ireland Unlimited Company's
(CRO 477441) DPC decision, but the Orbis-sourced IV1/IV3 layer never captured
an IE477441 record (entry 43: "gone" from the 2026-07-02 Orbis census; the
2026-07-06 Orbis re-check confirms the record that DOES reappear, IE477442,
is a separate non-operating shell) -- a numerator/denominator perimeter
mismatch. data/ie/cro/linkedin_477441/linkedin_477441_financials.csv is a
cited corpus (CRO-filed accounts, purchased 2026-07-06) of LinkedIn Ireland's
own turnover (USD, converted to th EUR via the repo's ECB year-end
convention) and average employees, merged into microsoft's iv1_ie_receipts,
iv1_staffed_receipts, and iv3_ie_employment for every panel year where the
Orbis base is already observed (controller rule: never manufacture a value
onto a NaN base). Calendar 2023 gets no addition -- no LinkedIn financial
year closes in 2023 (FYE change to 30 June; see the corpus README). iv_source
gets "+cro_gapfill_477441" appended for merged rows. wedge_rev_per_emp is
recomputed after the merge so it stays consistent with the new totals.

--- dv2_draft zero-recode + endpoint convention (peer review Mod 15,
review-major-fixes Task 6, 2026-07-06) ---
The Art-65 corpus's meta/2023/EDPB 1/2023 row (Facebook EU-US transfers,
€1.2B final fine) is recoded blank -> 0: the DPC's draft genuinely proposed
no fine at all, an OBSERVED zero, not an unknown -- it now participates in
dv2_draft sums. bytedance/2023's blank stays blank (genuinely unverified
from public sources, a true unknown). The corpus also gains dv2_draft_lo_eur/
dv2_draft_hi_eur (range/"up to"-bound endpoints, populated only for the two
rows whose own notes document such semantics: WhatsApp 2021's €30-50M range
and Instagram 2022's "up to €405M" ceiling); load_art65 recomputes dv2_draft
as the midpoint where both endpoints are known, carrying dv2_draft_lo/
dv2_draft_hi through to the panel as a descriptive endpoint-sensitivity view.
"""
from pathlib import Path

import numpy as np
import pandas as pd

import bigtech_entity_class as cls
from bigtech_dv import load_bigtech_fines

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data"
ORBIS_TIDY = DATA / "ie" / "orbis" / "2026-07-02_bigtech_batch46" / "bigtech_orbis_tidy.csv"
CSO = DATA / "ie" / "cso" / "cso_macro.csv"
LOBBY = DATA / "ie" / "lobbying_ie" / "lobbying_bigtech.csv"
ART65 = DATA / "ie" / "noyb_edpb" / "edpb_art65_corpus.csv"
# ctl1 basis: PUBLIC FILINGS (data/ie/guo_public/, cited corpus + ECB FX), not
# Orbis GUO consolidated — see PROCESS_LOG (2026-07-04). Orbis re-basing is
# optional future work.
GUO_SIZE = DATA / "ie" / "guo_public" / "guo_size_th_eur.csv"
CTRL_PANEL = DATA / "ie" / "processed" / "control_cohort_panel.csv"
# LinkedIn 477441 CRO gap-fill (Mod 24): cited corpus of LinkedIn Ireland's
# own turnover + average employees, merged into microsoft's iv1/iv3.
LINKEDIN_CORPUS = DATA / "ie" / "cro" / "linkedin_477441" / "linkedin_477441_financials.csv"
ECB_FX = DATA / "ie" / "manual" / "ecb_fx_yearend.csv"
LINKEDIN_MIN_TURNOVER_USD = 1e9  # fail-loud plausibility guard (unit-mistake catch)
OUT = DATA / "ie" / "processed" / "bigtech_panel.csv"

YEARS = list(range(2018, 2026))
IV1_CCY = "EUR"
DV2_CCY = "EUR"

# Register-verified absence (CORE check 2026-07-06, data/ie/cro/core_absence_check_2026-07-06/;
# review-major-fixes Task 2 spec sec 2b): snap and alibaba have NO Irish entity
# in-window -- iv1/iv3 are observed zeros of the same evidential class as the
# lobbying non-registrant zeros, not missing data. R10 (a sensitivity rung that
# re-masks these as NaN for robustness) is deferred to the three-spec analysis
# module and is NOT implemented in this script.
CONFIRMED_ABSENT = {
    "snap": "confirmed_absent_core_2026-07-06",
    "alibaba": "confirmed_absent_core_2026-07-06",
}

FIRMS = {
    "alphabet":  {"label": "Alphabet/Google",  "dpc_lsa_flag": 1},
    "apple":     {"label": "Apple",            "dpc_lsa_flag": 1},
    "bytedance": {"label": "ByteDance/TikTok", "dpc_lsa_flag": 1},
    "meta":      {"label": "Meta",             "dpc_lsa_flag": 1},
    "microsoft": {"label": "Microsoft",        "dpc_lsa_flag": 1},
    "pdd":       {"label": "PDD/Temu",         "dpc_lsa_flag": 1},
    "pinterest": {"label": "Pinterest",        "dpc_lsa_flag": 1},
    "roadget":   {"label": "Roadget/SHEIN",    "dpc_lsa_flag": 1},
    "xcorp":     {"label": "X Corp",           "dpc_lsa_flag": 1},
    "amazon":    {"label": "Amazon",           "dpc_lsa_flag": 0},
    "booking":   {"label": "Booking Holdings", "dpc_lsa_flag": 0},
    "snap":      {"label": "Snap",             "dpc_lsa_flag": 0},
    "alibaba":   {"label": "Alibaba",          "dpc_lsa_flag": 0},
}


def load_orbis_layers(tidy_path=None):
    """Per (firm, year): total/holding/staffed receipts, total employment, wedge.

    Returns a DataFrame with columns:
        firm_id, year, iv1_ie_receipts, iv3_ie_employment,
        iv1_holding_receipts, iv1_staffed_receipts, wedge_rev_per_emp,
        iv_source, iv_rule
    """
    path = Path(tidy_path) if tidy_path else ORBIS_TIDY
    t = pd.read_csv(path, dtype={"bvd_id": str, "nace_code": str})

    # Compute representative (across-year max) values per entity for time-invariant classify
    rep = (
        t.groupby(["parent", "bvd_id", "nace_code"])
        .agg(
            rep_turn=("turnover_th_eur", "max"),
            rep_emp=("employees", "max"),
        )
        .reset_index()
    )
    rep["tag"] = rep.apply(
        lambda r: cls.classify_entity(r.bvd_id, r.nace_code, r.rep_turn, r.rep_emp),
        axis=1,
    )
    tag = dict(zip(rep["bvd_id"], rep["tag"]))
    t["tag"] = t["bvd_id"].map(tag)

    recs = []
    for fid in FIRMS:
        sub = t[t["parent"] == fid]
        for y in YEARS:
            sy = sub[sub["year"] == y]
            # sum(min_count=1) returns NaN if no non-NaN values
            tot = sy["turnover_th_eur"].sum(min_count=1)
            emp = sy["employees"].sum(min_count=1)
            hold = sy.loc[sy["tag"] == "holding", "turnover_th_eur"].sum(min_count=1)
            staff = sy.loc[sy["tag"] == "operating", "turnover_th_eur"].sum(min_count=1)
            has_data = pd.notna(tot) or pd.notna(emp)

            if fid in CONFIRMED_ABSENT and not has_data:
                # Register-verified zero, not an Orbis data gap: no IE
                # main-establishment exists for this firm (R10, Major 10).
                tot, emp, staff = 0.0, 0.0, 0.0
                has_data = True
                src = CONFIRMED_ABSENT[fid]
            else:
                src = "orbis_bigtech_2026-07-02" if has_data else None  # capture label in panel data, not a path; predates the 2026-08-05 orbis/ restructure

            wedge = (
                (tot / emp)
                if (pd.notna(tot) and pd.notna(emp) and emp > 0)
                else np.nan
            )
            recs.append(
                {
                    "firm_id": fid,
                    "year": y,
                    "iv1_ie_receipts": tot if pd.notna(tot) else np.nan,
                    "iv3_ie_employment": emp if pd.notna(emp) else np.nan,
                    "iv1_holding_receipts": hold if pd.notna(hold) else np.nan,
                    "iv1_staffed_receipts": staff if pd.notna(staff) else np.nan,
                    "wedge_rev_per_emp": wedge,
                    "iv_source": src,
                    "iv_rule": "total_ie_sum",
                }
            )
    return pd.DataFrame(recs)


def load_lobby():
    """Load lobbying returns; return empty DataFrame if file absent (Adaptation 1).

    When lobbying_bigtech.csv is absent, iv4/iv5 will remain NaN in the panel,
    representing UNOBSERVED data (not zero activity).
    """
    if not LOBBY.exists():
        print(
            f"[DEFERRED] {LOBBY.name} not found — "
            "iv4_lobby_activity and iv5_lobby_reach will be NaN (Adaptation 1)"
        )
        return pd.DataFrame(
            columns=["firm_id", "year", "iv4_lobby_activity", "iv5_lobby_reach"]
        )
    return pd.read_csv(LOBBY)


def load_cso():
    """Load CSO macro data (GNI*, GDP)."""
    if not CSO.exists():
        return pd.DataFrame(columns=["year", "gnistar_eur_m", "gdp_eur_m"])
    return pd.read_csv(CSO)


def load_art65():
    """Load EDPB Art-65 corpus (DPC draft fine amounts), skipping comment lines.

    Returns a DataFrame with columns:
        firm_id, year, dv2_draft, dv2_draft_lo, dv2_draft_hi, art65_present

    dv2_draft aggregation uses min_count=1 so that an all-blank firm-year
    stays NaN (unknown) rather than collapsing to 0.0 (fabricated zero).
    A firm-year with some known components sums the known parts and leaves
    blank rows excluded from the sum. An OBSERVED zero (e.g. meta/2023/EDPB
    1/2023, recoded 2026-07-06 per Mod 15 -- the DPC's draft genuinely
    proposed no fine) is data and participates in the sum like any other
    value; it is NOT the same thing as a blank/NaN row (e.g. bytedance/2023,
    where the draft amount is genuinely unverifiable from public sources).

    Midpoint convention (Mod 15): where a row carries BOTH dv2_draft_lo_eur
    and dv2_draft_hi_eur (a corpus row sourced as a documented range, e.g.
    meta/2021's €30-50M WhatsApp draft), dv2_draft_eur is recomputed here as
    their midpoint -- superseding whatever point value the CSV's own
    dv2_draft_eur cell carried -- so the two never drift apart. Rows with
    only one endpoint documented (e.g. meta/2022's "up to €405M" ceiling,
    which has no documented floor) or neither (single-point rows, or
    genuinely-unknown rows like bytedance/2023) keep the CSV's own
    dv2_draft_eur value unchanged. dv2_draft_lo/dv2_draft_hi are carried
    through to the panel (same min_count=1 sum semantics as dv2_draft) for
    an endpoint-sensitivity robustness view of the same DV.

    art65_present = number of binding_decision rows for this firm-year
    (>= 1 means the firm-year appears in the Art-65 corpus, regardless of
    whether the draft fine is known).  This is the basis for ctl6_art65_flag.
    """
    if not ART65.exists():
        return pd.DataFrame(columns=["firm_id", "year", "dv2_draft",
                                      "dv2_draft_lo", "dv2_draft_hi",
                                      "art65_present"])
    a = pd.read_csv(ART65, comment="#")
    both_endpoints = a["dv2_draft_lo_eur"].notna() & a["dv2_draft_hi_eur"].notna()
    a.loc[both_endpoints, "dv2_draft_eur"] = (
        a.loc[both_endpoints, "dv2_draft_lo_eur"]
        + a.loc[both_endpoints, "dv2_draft_hi_eur"]
    ) / 2.0
    agg = (
        a.groupby(["firm_id", "year"])
        .agg(
            dv2_draft=("dv2_draft_eur", lambda s: s.sum(min_count=1)),
            dv2_draft_lo=("dv2_draft_lo_eur", lambda s: s.sum(min_count=1)),
            dv2_draft_hi=("dv2_draft_hi_eur", lambda s: s.sum(min_count=1)),
            art65_present=("binding_decision", "count"),
        )
        .reset_index()
    )
    return agg


def load_imputation_benchmark():
    """Compute benchmark th-EUR receipts per employee from Vodafone IE rows.

    Anchored to Vodafone IE (telecoms operating entity) — the only control-cohort
    firm with EUR-denominated turnover and plausible operating cost structure.

    Returns float or np.nan if Vodafone rows not found / insufficient data.
    """
    if not CTRL_PANEL.exists():
        return np.nan
    ctrl = pd.read_csv(CTRL_PANEL)
    v = ctrl[
        (ctrl["firm_id"] == "vodafone_ie")
        & ctrl["iv1_ie_receipts"].notna()
        & ctrl["iv3_ie_employment"].notna()
        & (ctrl["iv3_ie_employment"] > 0)
    ]
    if v.empty:
        return np.nan
    return float((v["iv1_ie_receipts"] / v["iv3_ie_employment"]).median())


def load_linkedin_gapfill(path=None, fx_path=None):
    """Load the LinkedIn 477441 CRO gap-fill corpus (Mod 24) and convert its
    raw-currency turnover to th EUR using the repo's ECB year-end FX
    convention (data/ie/manual/ecb_fx_yearend.csv -- same file
    collect_guo_size.py uses for ctl1).

    Returns a DataFrame with columns: firm_id ("microsoft" always),
    year (panel_year), linkedin_turnover_th_eur, linkedin_employees.
    Restricted to in_window == 1 rows (excludes the FY2017 context row and
    any future out-of-window rows). Returns an empty frame (same columns) if
    the corpus file is absent.

    Fail-loud plausibility guard: every in-window row's raw turnover must
    exceed LINKEDIN_MIN_TURNOVER_USD (catches unit mistakes, e.g. th-USD vs
    USD). Only USD conversion is implemented; any other currency raises.
    """
    cols = ["firm_id", "year", "linkedin_turnover_th_eur", "linkedin_employees"]
    corpus_path = Path(path) if path else LINKEDIN_CORPUS
    if not corpus_path.exists():
        return pd.DataFrame(columns=cols)

    df = pd.read_csv(corpus_path, comment="#")
    df = df[df["in_window"] == 1].copy()
    if df.empty:
        return pd.DataFrame(columns=cols)

    assert (df["turnover"] > LINKEDIN_MIN_TURNOVER_USD).all(), (
        "LinkedIn corpus: an in-window row's raw turnover is implausibly low "
        f"(< {LINKEDIN_MIN_TURNOVER_USD:.0e}) -- possible unit mistake"
    )
    assert df["turnover_ccy"].eq("USD").all(), (
        "LinkedIn corpus: only USD->EUR conversion is implemented; "
        f"found currencies {sorted(df['turnover_ccy'].unique())}"
    )

    fx_csv = Path(fx_path) if fx_path else ECB_FX
    fx = pd.read_csv(fx_csv)
    fx_map = {
        (int(r.year), str(r.ccy)): float(r.eur_per_ccy) for r in fx.itertuples()
    }

    def _to_th_eur(row):
        key = (int(row["panel_year"]), str(row["turnover_ccy"]))
        assert key in fx_map, f"LinkedIn corpus: missing ECB FX rate for {key}"
        return row["turnover"] * fx_map[key] / 1000.0

    df["linkedin_turnover_th_eur"] = df.apply(_to_th_eur, axis=1)
    df["linkedin_employees"] = df["avg_employees"]
    df["firm_id"] = "microsoft"
    df["year"] = df["panel_year"].astype(int)
    return df[cols].reset_index(drop=True)


def build_panel(year_basis="announcement"):
    """Build the 104-row Big Tech panel (13 firms x 8 years, 2018-2025).

    Column order matches spec §9 and is a superset of control_cohort_panel.csv.
    Adaptations from controller notes:
      - iv4/iv5 lobbying POPULATED (entry 43) — observed for all firm-years
      - Euro split POPULATED (2026-07-03; robustness/appendix only)
      - Adaptation 3: iv1_ie_receipts = sum-all (C1 Apple caveat documented)

    `year_basis` (R21, Moderate 14, review-major-fixes Task 12, spec
    2026-07-06 sec 3c): passed straight through to
    bigtech_dv.load_bigtech_fines. Default "announcement" is unchanged
    behaviour (the tracker's own `year` column); "adoption" buckets DV1/DV2
    by the DPC decision-adoption year instead (read from the census via an
    ETid join -- fail-loud if any ETid is unmapped, see load_bigtech_fines).
    """
    # --- Skeleton: 13 firms x 8 years = 104 rows ---
    grid = pd.DataFrame(
        [(f, y) for f in FIRMS for y in YEARS],
        columns=["firm_id", "year"],
    )
    grid["firm_label"] = grid["firm_id"].map(lambda f: FIRMS[f]["label"])
    grid["sample"] = "bigtech"

    # --- IV1/IV3/wedge/layers from Orbis ---
    p = grid.merge(load_orbis_layers(), on=["firm_id", "year"], how="left")

    # --- LinkedIn 477441 CRO gap-fill (Mod 24): merge into microsoft's
    # iv1_ie_receipts / iv1_staffed_receipts / iv3_ie_employment. Controller
    # rule: never manufacture a value onto a NaN Orbis base -- only merge
    # where the base is already observed. wedge_rev_per_emp is recomputed
    # after the merge (for every row, not just microsoft's) so it stays
    # identical to iv1_ie_receipts / iv3_ie_employment throughout the panel.
    linkedin = load_linkedin_gapfill()
    if not linkedin.empty:
        p = p.merge(linkedin, on=["firm_id", "year"], how="left")
        can_merge = (
            p["linkedin_turnover_th_eur"].notna()
            & p["iv1_ie_receipts"].notna()
            & p["iv3_ie_employment"].notna()
        )
        p.loc[can_merge, "iv1_ie_receipts"] = (
            p.loc[can_merge, "iv1_ie_receipts"] + p.loc[can_merge, "linkedin_turnover_th_eur"]
        )
        # iv1_staffed_receipts: only add where already observed too (never
        # manufacture this sub-layer onto a NaN base either).
        can_merge_staffed = can_merge & p["iv1_staffed_receipts"].notna()
        p.loc[can_merge_staffed, "iv1_staffed_receipts"] = (
            p.loc[can_merge_staffed, "iv1_staffed_receipts"]
            + p.loc[can_merge_staffed, "linkedin_turnover_th_eur"]
        )
        p.loc[can_merge, "iv3_ie_employment"] = (
            p.loc[can_merge, "iv3_ie_employment"] + p.loc[can_merge, "linkedin_employees"]
        )
        p.loc[can_merge, "iv_source"] = (
            p.loc[can_merge, "iv_source"].astype(str) + "+cro_gapfill_477441"
        )
        p = p.drop(columns=["linkedin_turnover_th_eur", "linkedin_employees"])

        # Recompute wedge from the post-merge totals (identity must hold
        # everywhere, not just for merged rows).
        wedge_mask = (
            p["iv1_ie_receipts"].notna()
            & p["iv3_ie_employment"].notna()
            & (p["iv3_ie_employment"] > 0)
        )
        p.loc[wedge_mask, "wedge_rev_per_emp"] = (
            p.loc[wedge_mask, "iv1_ie_receipts"] / p.loc[wedge_mask, "iv3_ie_employment"]
        )
        p.loc[~wedge_mask, "wedge_rev_per_emp"] = np.nan

    # --- DV1/DV2 from Enforcement Tracker (via bigtech_dv) ---
    fines = load_bigtech_fines(year_basis=year_basis)
    p = p.merge(fines, on=["firm_id", "year"], how="left")
    p["dv1_enf_count"] = p["dv1_enf_count"].fillna(0).astype(int)
    # dv1_all_enf_count (Extension E, dual-encoding robustness column; does
    # NOT feed dv1_enf_count or any downstream spec) — adds census
    # no_violation rows on top of dv1_enf_count for the same firm-year.
    p["dv1_all_enf_count"] = p["dv1_all_enf_count"].fillna(0).astype(int)
    p["dv2_fine_amount"] = p["dv2_fine_amount"].fillna(0.0)
    # dv2_ex65 (review2 Task 2, R24): DV2 net of the fines of the seven
    # decisions that went through an EDPB Article 65 binding decision
    # (bigtech_dv.ART65_CORRECTED -- a jurisdictional cut, not an uplift
    # measure). A firm-year with no tracker row at all has no fine of either
    # kind, so 0.0 is the same observed zero dv2_fine_amount gets on the line
    # above, not a fabricated value.
    p["dv2_ex65"] = p["dv2_ex65"].fillna(0.0)
    p["dv2_fine_ccy"] = DV2_CCY
    # DV3/DV4: deferred (per PROCESS_LOG entry 40, public endpoints only)
    p["dv3_proc_days"] = np.nan
    p["dv4_conv_ratio"] = np.nan

    # --- dv2_draft + ctl6 from EDPB Art-65 corpus ---
    # art65_present = count of binding_decision rows (presence flag, independent of
    # whether the draft fine amount is known). ctl6_art65_flag is set from presence,
    # NOT from dv2_draft.notna(), so bytedance 2023 gets ctl6=1 even though its
    # draft fine is unknown (dv2_draft stays NaN).
    art65 = load_art65()
    p = p.merge(art65, on=["firm_id", "year"], how="left")
    p["ctl6_art65_flag"] = (p["art65_present"].fillna(0) >= 1).astype(int)
    p = p.drop(columns=["art65_present"])

    # --- IV2/IV2_gdp from CSO macro ---
    cso = load_cso()
    gni = dict(zip(cso.get("year", []), cso.get("gnistar_eur_m", [])))
    gdp = dict(zip(cso.get("year", []), cso.get("gdp_eur_m", [])))
    # receipts in th EUR -> EUR m = divide by 1000; GNI*/GDP already in EUR m
    p["iv2_receipts_over_gnistar"] = p.apply(
        lambda r: (r["iv1_ie_receipts"] / 1000.0) / gni[r["year"]]
        if pd.notna(r["iv1_ie_receipts"]) and gni.get(r["year"])
        else np.nan,
        axis=1,
    )
    p["iv2_gdp"] = p.apply(
        lambda r: (r["iv1_ie_receipts"] / 1000.0) / gdp[r["year"]]
        if pd.notna(r["iv1_ie_receipts"]) and gdp.get(r["year"])
        else np.nan,
        axis=1,
    )
    # iv2_staffed_over_gnistar (Major 6): staffed-receipts analog of
    # iv2_receipts_over_gnistar — identical denominator/units handling,
    # numerator swapped to iv1_staffed_receipts. Confirmed-absent firms
    # (snap/alibaba) have iv1_staffed_receipts == 0.0, so this is a genuine 0
    # wherever GNI* is published.
    p["iv2_staffed_over_gnistar"] = p.apply(
        lambda r: (r["iv1_staffed_receipts"] / 1000.0) / gni[r["year"]]
        if pd.notna(r["iv1_staffed_receipts"]) and gni.get(r["year"])
        else np.nan,
        axis=1,
    )

    # --- IV4/IV5 lobbying: POPULATED from lobbying_bigtech.csv (entry 43) ---
    lobby = load_lobby()
    if lobby.empty:
        # Fallback only if the collector output is missing: NaN, not zero.
        p["iv4_lobby_activity"] = np.nan
        p["iv5_lobby_reach"] = np.nan
    else:
        p = p.merge(lobby, on=["firm_id", "year"], how="left")

    # --- IV6 EU TR spend: deferred (join from data/eu/lobbying in alignment step) ---
    p["iv6_eu_tr_spend"] = np.nan

    # --- Imputation benchmark + euro split (Adaptation 2 removed 2026-07-03) ---
    # Control panel is EUR since entry 44, so the Vodafone-anchored EUR
    # benchmark is apples-to-apples with Big Tech EUR receipts. Robustness/
    # appendix columns ONLY (spec §6) — never in a headline specification.
    bench = load_imputation_benchmark()
    p["imputation_benchmark"] = bench
    if pd.notna(bench):
        p["iv1_local_imputed"] = p["iv3_ie_employment"] * bench
        p["iv1_routed_imputed"] = (
            p["iv1_ie_receipts"] - p["iv1_local_imputed"]
        ).clip(lower=0.0)
    else:
        p["iv1_local_imputed"] = np.nan
        p["iv1_routed_imputed"] = np.nan

    # --- Currency tag ---
    p["iv1_ccy"] = IV1_CCY

    # --- Controls ---
    p["ctl1_global_size"] = np.nan  # filled from GUO_SIZE (public-filings basis, entry 49.3) if present
    if GUO_SIZE.exists():
        g = pd.read_csv(GUO_SIZE)
        gmap = {
            (r.firm_id, int(r.year)): r.guo_turnover_th_eur
            for r in g.itertuples()
        }
        p["ctl1_global_size"] = p.apply(
            lambda r: gmap.get((r["firm_id"], r["year"]), np.nan), axis=1
        )
    p["ctl2_dpc_budget"] = np.nan     # joined year-level in build_combined_panel (entry 49.1)
    p["ctl2_dpc_headcount"] = np.nan  # joined year-level in build_combined_panel (entry 49.1)
    p["ctl3_oss_share"] = np.nan      # joined per firm-year in build_combined_panel (entry 49.2)
    p["ctl5_dpc_lsa_flag"] = p["firm_id"].map(lambda f: FIRMS[f]["dpc_lsa_flag"])

    # --- orbis_entity_captured: coverage-legibility / provenance flag ---
    # 1 if the firm has >= 1 IE entity in bigtech_orbis_tidy.csv, else 0.
    # Distinguishes structural-zero IE footprint (snap/alibaba: no entity pulled,
    # genuinely no IE main-establishment) from unpulled-operating-entity
    # (alphabet/booking: entity captured in Orbis but iv1 is NaN because turnover
    # is absent or the entity is a holding shell with no reported receipts).
    # This column does NOT break schema-concat compatibility because it is a
    # new column not present in control_cohort_panel.csv (that test only requires
    # control columns ⊆ bigtech columns, not the reverse).
    if ORBIS_TIDY.exists():
        tidy = pd.read_csv(ORBIS_TIDY, dtype={"bvd_id": str})
        firms_with_entities = set(tidy["parent"].dropna().unique())
    else:
        firms_with_entities = set()
    p["orbis_entity_captured"] = p["firm_id"].apply(
        lambda f: 1 if f in firms_with_entities else 0
    )

    # --- Column order: superset of control_cohort_panel.csv (all 24 control cols present) ---
    # dv1_all_enf_count and iv2_staffed_over_gnistar are new supplementary/
    # robustness columns (review-major-fixes Task 2, Extensions B/E) not
    # present in control_cohort_panel.csv — additive only, does not break the
    # schema-superset invariant checked by test_schema_concat_compat_with_control.
    # dv2_draft_lo/dv2_draft_hi (review-major-fixes Task 6, Mod 15) are the
    # same kind of additive-only robustness column: an endpoint-sensitivity
    # view of dv2_draft, Big-Tech-only (Art-65 corpus has no control rows).
    # dv2_ex65 (review2 Task 2, R24) is likewise additive-only.
    cols = [
        "firm_id", "firm_label", "year", "sample",
        "dv1_enf_count", "dv1_all_enf_count", "dv2_fine_amount", "dv2_ex65", "dv2_fine_ccy",
        "dv3_proc_days", "dv4_conv_ratio", "dv2_draft",
        "dv2_draft_lo", "dv2_draft_hi",
        "iv1_ie_receipts", "iv1_ccy", "iv2_receipts_over_gnistar", "iv2_gdp",
        "iv2_staffed_over_gnistar",
        "iv3_ie_employment", "wedge_rev_per_emp",
        "iv1_holding_receipts", "iv1_staffed_receipts",
        "iv1_local_imputed", "iv1_routed_imputed", "imputation_benchmark",
        "iv4_lobby_activity", "iv5_lobby_reach", "iv6_eu_tr_spend",
        "ctl1_global_size", "ctl2_dpc_budget", "ctl2_dpc_headcount",
        "ctl3_oss_share", "ctl5_dpc_lsa_flag", "ctl6_art65_flag",
        "iv_source", "orbis_entity_captured", "dv_match_basis", "iv_rule",
    ]
    return p[cols].sort_values(["firm_id", "year"]).reset_index(drop=True)


def validate(p):
    """Fail-loud validation: check all structural invariants of the panel.

    Raises AssertionError or ValueError if any check fails.
    """
    # Row count
    assert len(p) == 104, f"expected 104 rows, got {len(p)}"

    # Every firm has all 8 years
    for fid in FIRMS:
        ys = sorted(p[p["firm_id"] == fid]["year"].tolist())
        assert ys == YEARS, f"{fid} year gap: got {ys}, expected {YEARS}"

    # LSA partition
    lsa1_count = (p["ctl5_dpc_lsa_flag"] == 1).sum()
    lsa0_count = (p["ctl5_dpc_lsa_flag"] == 0).sum()
    assert lsa1_count == 9 * len(YEARS), (
        f"Expected {9 * len(YEARS)} LSA=1 rows, got {lsa1_count}"
    )
    assert lsa0_count == 4 * len(YEARS), (
        f"Expected {4 * len(YEARS)} LSA=0 rows, got {lsa0_count}"
    )

    # Currency columns
    assert (p["iv1_ccy"] == IV1_CCY).all(), "iv1_ccy is not all EUR"
    assert (p["dv2_fine_ccy"] == DV2_CCY).all(), "dv2_fine_ccy is not all EUR"

    # Wedge consistency: where receipts and employment both present and emp > 0
    mask = (
        p["iv1_ie_receipts"].notna()
        & p["iv3_ie_employment"].notna()
        & (p["iv3_ie_employment"] > 0)
    )
    expected_wedge = p.loc[mask, "iv1_ie_receipts"] / p.loc[mask, "iv3_ie_employment"]
    assert np.allclose(p.loc[mask, "wedge_rev_per_emp"], expected_wedge), (
        "wedge_rev_per_emp does not equal iv1_ie_receipts / iv3_ie_employment"
    )

    # Every cell with IV data must have iv_source
    has_iv = p["iv1_ie_receipts"].notna() | p["iv3_ie_employment"].notna()
    assert p.loc[has_iv, "iv_source"].notna().all(), (
        "IV data present but iv_source is NaN"
    )

    # Every fined firm-year must have at least one IE entity in the Orbis tidy pull
    if ORBIS_TIDY.exists():
        tidy = pd.read_csv(ORBIS_TIDY, dtype={"bvd_id": str})
        firms_with_entities = set(tidy["parent"].dropna())
        fined_firms = set(p.loc[p["dv1_enf_count"] > 0, "firm_id"])
        for fid in fined_firms:
            assert fid in firms_with_entities, (
                f"{fid} has DPC enforcement count > 0 but no IE entity in Orbis tidy pull"
            )


def main(argv=None):
    """Assemble panel, validate, and write to data/ie/processed/bigtech_panel.csv
    (or, under --year-basis adoption, to bigtech_panel_adoption.csv beside it --
    R21, Moderate 14, review-major-fixes Task 12)."""
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--year-basis", choices=("announcement", "adoption"),
                    default="announcement",
                    help="R21 (Moderate 14): DV1/DV2 year-bucketing basis. "
                         "'adoption' writes bigtech_panel_adoption.csv beside "
                         "the primary bigtech_panel.csv instead of overwriting it.")
    args = ap.parse_args(argv)

    print("=" * 60)
    print("Assembling Big Tech panel (13 firms x 8 years = 104 rows)")
    print("=" * 60)

    p = build_panel(year_basis=args.year_basis)
    validate(p)

    out_path = OUT if args.year_basis == "announcement" else OUT.parent / "bigtech_panel_adoption.csv"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    p.to_csv(out_path, index=False)
    print(f"\nWrote {out_path} ({len(p)} rows, {len(p.columns)} columns)")

    # Per-firm coverage summary
    cov = (
        p.assign(has_iv=p["iv1_ie_receipts"].notna())
        .groupby("firm_id")
        .agg(
            fine_years=("dv1_enf_count", lambda s: int((s > 0).sum())),
            iv1_years=("has_iv", "sum"),
            med_iv1_th_eur=("iv1_ie_receipts", "median"),
            med_wedge=("wedge_rev_per_emp", "median"),
            dpc_lsa=("ctl5_dpc_lsa_flag", "first"),
        )
        .reset_index()
    )
    print("\nPer-firm coverage:")
    print(cov.to_string(index=False))
    print(
        "\nNote: Apple med_iv1_th_eur ~200,000,000 (C1 consolidated, Adaptation 3 caveat)"
    )
    n_iv4 = int(p["iv4_lobby_activity"].notna().sum())
    print(f"Note: iv4_lobby_activity / iv5_lobby_reach POPULATED ({n_iv4}/104 firm-years, entry 43)")
    n_split = int(p["iv1_local_imputed"].notna().sum())
    print(f"Note: euro split populated ({n_split}/104 firm-years; robustness/appendix only)")


if __name__ == "__main__":
    main()
