"""
Assemble the 4-firm control-cohort panel (firm x year, 2018-2025 = 32 rows).

Spec: docs/superpowers/specs/2026-05-19-control-cohort-panel-design.md

Sources (all read-only):
- data/ie/orbis/2026-07-02_controls_eur/controls_eur_2026-07-02.xlsx (EUR turnover; Stage 14)
- data/ie/orbis/2026-05-04_cohort_pull/cohort_subsidiaries.csv          (user manual pull -> IV3 employees; USD turnover fallback)
- data/ie/orbis/2026-05-19_centric_gapfill/centric_financials.csv (isolated gap-fill, optional)
- data/ie/manual/ecb_usd_eur_yearend.csv         (ECB year-end rates -> gap-fill USD->EUR)
- data/ie/cso/cso_macro.csv                      (GNI*/GDP -> IV2)
- data/ie/manual/cohort_orbis_ids.csv            (per-firm totals -> reconciliation)
- data/ie/lobbying_ie/lobbying_controls.csv      (IV4/IV5, 2026-07-03 pull)
- data/eu/enforcement/enforcement_tracker.csv    (DV1/DV2)
- data/ie/orbis/2026-05-18_verification_repull/controls/controls_combined.csv (verified BvD set)
- data/ie/guo_public/guo_size_controls.csv       (ctl1, boi + vodafone_ie; Mod 22 / Task 4)

Output: data/ie/processed/control_cohort_panel.csv

Currency (Stage 14, PROCESS_LOG entry 44): IV1 reconciled to **EUR** to match the
Big Tech panel. Turnover is the Orbis EUR re-pull (controls_eur_2026-07-02.xlsx,
Orbis EUR at closing date); the Centric FY2018 gap-fill (th USD; entity no longer
in Orbis) is converted at the ECB year-end rate. Employees (IV3) are
currency-independent and kept from the original manual pull. DV2 in 'EUR'.

ctl1 (Mod 22 / Task 4, PROCESS_LOG ctl1 batch): global-parent size control,
populated for boi + vodafone_ie from data/ie/guo_public/guo_size_controls.csv
(cited public-filings corpus, mirroring the Big Tech panel's ctl1 join from
guo_size_public.csv — see assemble_bigtech_panel.py). Both firms report
natively in EUR so no FX conversion is applied; ctl1_global_size is in th EUR
(revenue_m * 1000) to match the Big Tech panel's unit convention. centric and
viec get NO rows (documented unobservable — see the corpus's comment block):
centric is private-equity-held with no public consolidated accounts at the
Primary Slainte level; viec's GUO (Newco Emera, FR) has no public consolidated
FS.
"""

from pathlib import Path

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA = BASE_DIR / "data"
ORBIS_MANUAL = DATA / "ie" / "orbis" / "2026-05-04_cohort_pull" / "cohort_subsidiaries.csv"
ORBIS_EUR = (DATA / "ie" / "orbis" / "2026-07-02_controls_eur"
             / "controls_eur_2026-07-02.xlsx")
ECB_RATES = DATA / "ie" / "manual" / "ecb_usd_eur_yearend.csv"
CSO_MACRO = DATA / "ie" / "cso" / "cso_macro.csv"
GUO_CONTROLS = DATA / "ie" / "guo_public" / "guo_size_controls.csv"
COHORT_IDS = DATA / "ie" / "manual" / "cohort_orbis_ids.csv"
ENF_TRACKER = DATA / "eu" / "enforcement" / "enforcement_tracker.csv"
VERIFIED_SET = (DATA / "ie" / "orbis" / "2026-05-18_verification_repull" / "controls"
                / "controls_combined.csv")
GAPFILL_CSV = DATA / "ie" / "orbis" / "2026-05-19_centric_gapfill" / "centric_financials.csv"
LOBBY_CTRL = DATA / "ie" / "lobbying_ie" / "lobbying_controls.csv"
OUT_DIR = DATA / "ie" / "processed"
OUT_CSV = OUT_DIR / "control_cohort_panel.csv"

YEARS = list(range(2018, 2026))

FIRMS = {
    "boi":         ("Bank of Ireland",  "IE593672",    "IE593672",    "IE"),
    "centric":     ("Centric Health",   "IE473446",    "IE616838",    "IE"),
    "viec":        ("VIEC",             "IE651489",    "FR879579852", "FR"),
    "vodafone_ie": ("Vodafone Ireland", "IE326967",    "GB01833679",  "GB"),
}

DPC_FINE_ALIASES = {
    "Vodafone Ireland Limited": "vodafone_ie",
    "Bank of Ireland":          "boi",
    "Bank of Ireland 365":      "boi",
    "VIEC Limited":             "viec",
    "Centric Health Ltd.":      "centric",
}

IV_RULES = {
    "boi":         {"kind": "consolidated", "bvd": "IE593672"},
    "viec":        {"kind": "consolidated", "bvd": "IE651489"},
    "vodafone_ie": {"kind": "standalone_sum", "bvds": [
        "IE326967", "IE282638", "IE672776",
        "IE240985", "IE413775", "IE282637"]},
    "centric":     {"kind": "standalone_sum", "bvds": [
        "IE616161", "IE603980", "IE473446", "IE722859",
        "IE430319", "IE658202", "IE613193", "IE322945"]},
}

IV1_CCY = "EUR"        # Stage 14: reconciled from th USD to EUR (entry 44)
DV2_CCY = "EUR"


def _num(v):
    """Parse an Orbis cell to float; 'n.a.'/blank/None -> None."""
    if v is None:
        return None
    s = str(v).strip().replace(",", "")
    if s in ("", "n.a.", "nan", "NaN"):
        return None
    try:
        return float(s)
    except ValueError:
        return None


def _load_manual_orbis() -> pd.DataFrame:
    """Read the user's manual pull READ-ONLY (never written by this script)."""
    return pd.read_csv(ORBIS_MANUAL, encoding="utf-8-sig", dtype=str)


def _load_eur_turnover() -> dict:
    """{bvd: {year: eur_th_turnover}} from the 2026-07-02 Orbis EUR re-pull.

    Prefers the 'th EUR <year>' columns; the export also carries USD columns,
    which are ignored here. Returns {} if the file is absent (assembler then
    falls back to the USD manual pull, unconverted — flagged loud in main()).
    """
    if not ORBIS_EUR.exists():
        return {}
    df = pd.read_excel(ORBIS_EUR, sheet_name="Results", engine="calamine", dtype=str)
    bvd_col = next((c for c in df.columns
                    if str(c).strip().lower().startswith("bvd id")), None)
    out: dict = {}
    for _, r in df.iterrows():
        bvd = str(r[bvd_col]).strip() if bvd_col else None
        if not bvd:
            continue
        yr_map = {}
        for y in YEARS:
            v = _num(r.get(f"Operating revenue (Turnover) th EUR {y}"))
            if v is not None:
                yr_map[y] = v
        out[bvd] = yr_map
    return out


def _load_ecb_rates() -> dict:
    """{year: eur_per_usd} from the committed ECB year-end rates CSV."""
    if not ECB_RATES.exists():
        return {}
    r = pd.read_csv(ECB_RATES)
    return dict(zip(r["year"].astype(int), r["eur_per_usd"].astype(float)))


def _entity_series(df: pd.DataFrame, bvd: str) -> dict:
    """{'turnover': {year: float}, 'employees': {year: float}} for one BvD.

    Missing entity -> empty dicts. Missing/n.a. year -> absent key.
    """
    rows = df[df["BvD ID number"].astype(str).str.strip() == bvd]
    out = {"turnover": {}, "employees": {}}
    if rows.empty:
        return out
    r = rows.iloc[0]
    for y in YEARS:
        t = _num(r.get(f"Operating revenue (Turnover) th USD {y}"))
        e = _num(r.get(f"Number of employees {y}"))
        if t is not None:
            out["turnover"][y] = t
        if e is not None:
            out["employees"][y] = e
    return out


def _load_gapfill() -> dict:
    """Optional isolated Centric gap-fill: {bvd: {'turnover':{y:..},
    'employees':{y:..}}}. Returns {} if the file is absent (panel still builds).
    Expected tidy schema: bvd_id,year,turnover_th_usd,employees
    """
    if not GAPFILL_CSV.exists():
        return {}
    g = pd.read_csv(GAPFILL_CSV, dtype=str)
    out: dict = {}
    for r in g.itertuples():
        b = str(r.bvd_id).strip()
        y = int(r.year)
        d = out.setdefault(b, {"turnover": {}, "employees": {}})
        t = _num(r.turnover_th_usd)
        e = _num(r.employees)
        if t is not None:
            d["turnover"][y] = t
        if e is not None:
            d["employees"][y] = e
    return out


def _load_lobbying_controls() -> pd.DataFrame:
    """IV4/IV5 for the 4 control firms from the 2026-07-03 lobbying.ie pull.

    Absent file -> empty frame -> iv4/iv5 stay NaN (UNOBSERVED, never 0) —
    same loader contract as the Big Tech assembler's load_lobby().
    """
    if not LOBBY_CTRL.exists():
        print(f"[DEFERRED] {LOBBY_CTRL.name} not found — iv4/iv5 will be NaN")
        return pd.DataFrame(
            columns=["firm_id", "year", "iv4_lobby_activity", "iv5_lobby_reach"])
    return pd.read_csv(LOBBY_CTRL)


def _sum_skipna(vals):
    """Sum non-None values; return None if all missing."""
    present = [v for v in vals if v is not None]
    return float(sum(present)) if present else None


def _load_guo_controls() -> dict:
    """{(firm_id, year): ctl1_global_size} from the cited GUO-size corpus.

    Mirrors assemble_bigtech_panel.py's ctl1 join from guo_size_th_eur.csv:
    ctl1_global_size is in th EUR (revenue_m * 1000). Both boi and vodafone_ie
    report natively in EUR (fail-loud check below), so no FX conversion is
    needed here (unlike the Big Tech corpus's USD/CNY rows, which go through
    collect_guo_size.py's ECB-rate converter). Absent file -> {} -> ctl1 stays
    NaN for every firm (UNOBSERVED, never guessed/zero).
    """
    if not GUO_CONTROLS.exists():
        print(f"[DEFERRED] {GUO_CONTROLS.name} not found — ctl1_global_size will be NaN")
        return {}
    g = pd.read_csv(GUO_CONTROLS, comment="#")
    assert (g["revenue_ccy"] == "EUR").all(), (
        "guo_size_controls.csv: non-EUR row found — FX conversion is not "
        "implemented for this corpus (see module docstring)")
    assert not g.duplicated(["firm_id", "year"]).any(), "duplicate firm-year"
    return {(r.firm_id, int(r.year)): float(r.revenue_m) * 1000.0
            for r in g.itertuples()}


def load_iv() -> pd.DataFrame:
    """4x8 IV1/IV3 frame with per-row iv_source provenance.

    Stage 14 (entry 44): IV1 turnover is EUR. Per entity-year the turnover comes
    from the Orbis EUR re-pull (`eur[bvd][year]`); where that is absent but the
    Centric FY2018 gap-fill has a th-USD value, it is converted at the ECB
    year-end rate. IV3 employees are currency-independent and read from the
    original manual USD pull (plus gap-fill employees), unchanged.
    """
    man = _load_manual_orbis()
    gap = _load_gapfill()
    eur = _load_eur_turnover()
    rates = _load_ecb_rates()

    def turnover_eur(bvd, y):
        """EUR turnover for one entity-year: re-pull first, else converted gap-fill."""
        v = eur.get(bvd, {}).get(y)
        if v is not None:
            return v, "orbis_eur_2026-07-02"
        g = gap.get(bvd, {}).get("turnover", {}).get(y)  # gap-fill is th USD
        if g is not None and y in rates:
            return g * rates[y], "gapfill_2026-05-19_eur"
        return None, None

    recs = []
    for fid, rule in IV_RULES.items():
        for y in YEARS:
            iv1 = iv3 = None
            srcs: set = set()
            if rule["kind"] == "consolidated":
                iv1, s1 = turnover_eur(rule["bvd"], y)
                if s1:
                    srcs.add(s1)
                iv3 = _entity_series(man, rule["bvd"])["employees"].get(y)
                if iv3 is not None:
                    srcs.add("manual")
            else:  # standalone_sum
                t_vals, e_vals = [], []
                for b in rule["bvds"]:
                    t, s1 = turnover_eur(b, y)
                    if s1:
                        srcs.add(s1)
                    e = _entity_series(man, b)["employees"].get(y)
                    if e is not None:
                        srcs.add("manual")
                    else:  # gap-fill employees (currency-independent)
                        e = gap.get(b, {}).get("employees", {}).get(y)
                        if e is not None:
                            srcs.add("gapfill_2026-05-19")
                    t_vals.append(t)
                    e_vals.append(e)
                iv1 = _sum_skipna(t_vals)
                iv3 = _sum_skipna(e_vals)
            recs.append({
                "firm_id": fid, "year": y,
                "iv1_ie_receipts": iv1, "iv1_ccy": IV1_CCY,
                "iv3_ie_employment": iv3,
                "iv_source": ("+".join(sorted(srcs)) if srcs else None),
                "iv_rule": rule["kind"],
            })
    return pd.DataFrame(recs)


def load_dpc_fines() -> pd.DataFrame:
    """One row per (firm_id, year) with dv1_enf_count, dv2_fine_amount, ccy.

    SOLE source: enforcement_tracker.csv (GDPR Enforcement Tracker, a
    crowd-maintained secondary source), Ireland-DPC rows only, controllers
    matched via the explicit DPC_FINE_ALIASES map.

    The cohort_orbis_ids.csv check below is a TRANSCRIPTION-INTEGRITY check
    (cohort_orbis_ids fine fields are a hand summary of THIS SAME tracker),
    NOT independent corroboration. It catches hand-entry drift only; it does
    not validate the underlying amounts. Primary-source DV2 verification is a
    documented follow-up (spec section 10).
    """
    df = pd.read_csv(ENF_TRACKER)
    ie = df[df["authority"].astype(str)
            .str.contains("Ireland", case=False, na=False)].copy()
    ie["firm_id"] = ie["controller"].astype(str).str.strip().map(
        DPC_FINE_ALIASES)
    ie = ie[ie["firm_id"].notna()].copy()
    ie["year"] = pd.to_numeric(ie["year"], errors="coerce").astype("Int64")
    ie["amt"] = pd.to_numeric(ie["fine_eur_numeric"], errors="coerce")
    if ie["year"].isna().any() or ie["amt"].isna().any():
        raise ValueError("DPC fine row with unparseable year/amount: "
                         f"{ie[ie['year'].isna() | ie['amt'].isna()]}")

    grp = (ie.groupby(["firm_id", "year"])
             .agg(dv1_enf_count=("amt", "size"),
                  dv2_fine_amount=("amt", "sum"),
                  dv_match_basis=("controller", lambda s: " | ".join(sorted(set(s)))))
             .reset_index())
    grp["year"] = grp["year"].astype(int)
    grp["dv2_fine_ccy"] = DV2_CCY

    # transcription-integrity check vs cohort_orbis_ids.csv
    # (same-source hand summary — NOT independent corroboration)
    ref = pd.read_csv(COHORT_IDS, encoding="utf-8-sig")
    ref_map = {
        "Bank of Ireland": "boi", "Centric Health": "centric",
        "VIEC": "viec", "Vodafone Ireland": "vodafone_ie",
    }
    ref["firm_id"] = ref["firm_label"].map(ref_map)
    for r in ref.itertuples():
        sub = grp[grp["firm_id"] == r.firm_id]
        exp_eur = float(r.dpc_fine_total_eur)
        exp_n = int(r.dpc_fine_count)
        got_eur = float(sub["dv2_fine_amount"].sum())
        got_n = int(sub["dv1_enf_count"].sum())
        if (got_eur, got_n) != (exp_eur, exp_n):
            raise AssertionError(
                f"{r.firm_id}: tracker (EUR={got_eur}, n={got_n}) != "
                f"cohort_orbis_ids (EUR={exp_eur}, n={exp_n})")
    return grp[["firm_id", "year", "dv1_enf_count",
                "dv2_fine_amount", "dv2_fine_ccy", "dv_match_basis"]]


def build_panel() -> pd.DataFrame:
    """32-row control-cohort panel: identity + DV + IV + controls + provenance."""
    grid = pd.DataFrame(
        [(fid, y) for fid in FIRMS for y in YEARS],
        columns=["firm_id", "year"])
    grid["firm_label"] = grid["firm_id"].map(lambda f: FIRMS[f][0])
    grid["sample"] = "control"

    fines = load_dpc_fines()
    p = grid.merge(fines, on=["firm_id", "year"], how="left")
    p["dv1_enf_count"] = p["dv1_enf_count"].fillna(0).astype(int)
    p["dv2_fine_amount"] = p["dv2_fine_amount"].fillna(0.0)
    p["dv2_fine_ccy"] = DV2_CCY
    p["dv3_proc_days"] = np.nan          # pending public-source reconstruction (inquiry-commencement -> decision; DPC decisions DB + EDPB OSS register) — FOI refused 2026-06-16, see PROCESS_LOG entry 40
    p["dv4_conv_ratio"] = np.nan         # dropped to descriptive: no public per-controller complaint denominator (FOI refused 2026-06-16, PROCESS_LOG entry 40)

    iv = load_iv()
    p = p.merge(iv, on=["firm_id", "year"], how="left")
    # IV2 (currency path set in Stage 14): iv1 th EUR / 1000 = EUR million,
    # over CSO GNI* (primary) and headline GDP (robustness). Same formula as
    # the Big Tech panel; dual denominator per PROCESS_LOG entry 36.
    cso = pd.read_csv(CSO_MACRO) if CSO_MACRO.exists() else pd.DataFrame(
        columns=["year", "gnistar_eur_m", "gdp_eur_m"])
    gni = dict(zip(cso.get("year", []), cso.get("gnistar_eur_m", [])))
    gdp = dict(zip(cso.get("year", []), cso.get("gdp_eur_m", [])))
    p["iv2_receipts_over_gnistar"] = p.apply(
        lambda r: (r["iv1_ie_receipts"] / 1000.0) / gni[r["year"]]
        if pd.notna(r["iv1_ie_receipts"]) and gni.get(r["year"]) else np.nan,
        axis=1)
    p["iv2_gdp"] = p.apply(
        lambda r: (r["iv1_ie_receipts"] / 1000.0) / gdp[r["year"]]
        if pd.notna(r["iv1_ie_receipts"]) and gdp.get(r["year"]) else np.nan,
        axis=1)
    lobby = _load_lobbying_controls()
    if lobby.empty:
        p["iv4_lobby_activity"] = np.nan
        p["iv5_lobby_reach"] = np.nan
    else:
        p = p.merge(lobby, on=["firm_id", "year"], how="left")
    p["iv6_eu_tr_spend"] = 0                  # checked-not-found (IE private)

    # ctl1: global-parent size, boi + vodafone_ie only (Mod 22 / Task 4).
    # centric/viec stay NaN — documented unobservable, see GUO_CONTROLS
    # comment block and _load_guo_controls() docstring.
    guo_map = _load_guo_controls()
    p["ctl1_global_size"] = p.apply(
        lambda r: guo_map.get((r["firm_id"], r["year"]), np.nan), axis=1)

    p["ctl2_dpc_budget"] = np.nan        # year-level series, joined later
    p["ctl2_dpc_headcount"] = np.nan
    # ctl3_oss_share: NaN, not the constant 0.0 previously imputed here (Mod 25,
    # review-major-fixes Task 6, 2026-07-06). Big Tech's ctl3 is a per-decision
    # OSS share, defined only in enforced firm-years and NaN elsewhere (entry
    # 49.2) -- controls never have an Article-60 decision to compute a share
    # from, so asserting 0.0 ("purely domestic") fabricated a value the corpus
    # never actually observed. Symmetric NaN here matches that same "undefined
    # absent a decision" semantics. ie_three_spec.build_design's cohort_fill
    # path (spec sect 4) is the documented place where the Big-Tech-vs-control
    # CONTRAST is constructed from the `sample` column at analysis time --
    # cohort_fill maps NaN to the same 0.0/1.0 cohort constants regardless of
    # whether the source value was NaN or an already-matching observed 0.0, so
    # this deletion changes no downstream design (verified in
    # tests/test_ie_three_spec.py::test_ctl3_combined_B_cohort_fill_when_control_ctl3_all_nan).
    p["ctl3_oss_share"] = np.nan
    p["ctl5_dpc_lsa_flag"] = 1
    p["ctl6_art65_flag"] = 0

    cols = ["firm_id", "firm_label", "year", "sample",
            "dv1_enf_count", "dv2_fine_amount", "dv2_fine_ccy",
            "dv3_proc_days", "dv4_conv_ratio",
            "iv1_ie_receipts", "iv1_ccy", "iv2_receipts_over_gnistar", "iv2_gdp",
            "iv3_ie_employment", "iv4_lobby_activity", "iv5_lobby_reach",
            "iv6_eu_tr_spend",
            "ctl1_global_size", "ctl2_dpc_budget", "ctl2_dpc_headcount", "ctl3_oss_share",
            "ctl5_dpc_lsa_flag", "ctl6_art65_flag",
            "iv_source", "dv_match_basis", "iv_rule"]
    return p[cols].sort_values(["firm_id", "year"]).reset_index(drop=True)


def validate(p: pd.DataFrame) -> None:
    """Fail-loud assertions on the control panel: shape, coverage, and
    cross-file consistency.
    """
    assert len(p) == 32, f"expected 32 rows, got {len(p)}"
    for fid in FIRMS:
        ys = sorted(p[p.firm_id == fid]["year"].tolist())
        assert ys == YEARS, f"{fid} year gap: {ys}"
    ref = pd.read_csv(COHORT_IDS, encoding="utf-8-sig")
    ref_map = {"Bank of Ireland": "boi", "Centric Health": "centric",
               "VIEC": "viec", "Vodafone Ireland": "vodafone_ie"}
    ref["firm_id"] = ref["firm_label"].map(ref_map)
    for r in ref.itertuples():
        sub = p[p.firm_id == r.firm_id]
        assert float(sub["dv2_fine_amount"].sum()) == float(
            r.dpc_fine_total_eur), f"{r.firm_id} DV2 != cohort total"
        assert int(sub["dv1_enf_count"].sum()) == int(
            r.dpc_fine_count), f"{r.firm_id} DV1 != cohort count"
    has_iv = p["iv1_ie_receipts"].notna() | p["iv3_ie_employment"].notna()
    assert p.loc[has_iv, "iv_source"].notna().all(), "IV cell without iv_source"
    allowed_src = {"orbis_eur_2026-07-02", "gapfill_2026-05-19_eur",
                   "manual", "gapfill_2026-05-19"}
    seen_src = {s for cell in p.loc[has_iv, "iv_source"] for s in str(cell).split("+")}
    assert seen_src <= allowed_src, f"unexpected iv_source component: {seen_src - allowed_src}"
    # Stage 14: IV1 reconciled to EUR
    assert (p["iv1_ccy"] == "EUR").all(), "iv1_ccy must be EUR (Stage 14)"
    assert p["dv3_proc_days"].isna().all() and p["dv4_conv_ratio"].isna().all()

    # iv4/iv5: observed (incl. observed zeros) when the collector output exists
    if LOBBY_CTRL.exists():
        assert p["iv4_lobby_activity"].notna().all(), "iv4 NaN despite collector output"
        assert p["iv5_lobby_reach"].notna().all(), "iv5 NaN despite collector output"
        assert (p["iv4_lobby_activity"] >= 0).all() and (p["iv5_lobby_reach"] >= 0).all()

    # ctl1: boi is 8/8 (calendar FY); vodafone_ie is 7/8 (FY-end-year-minus-1
    # mapping leaves calendar 2025 NaN); centric/viec are NaN everywhere
    # (documented unobservable — see GUO_CONTROLS comment block).
    if GUO_CONTROLS.exists():
        assert p.loc[p.firm_id == "boi", "ctl1_global_size"].notna().all(), (
            "boi ctl1_global_size should be fully populated (8/8)")
        voda = p[p.firm_id == "vodafone_ie"].set_index("year")
        assert voda.loc[[y for y in YEARS if y != 2025], "ctl1_global_size"].notna().all(), (
            "vodafone_ie ctl1_global_size should be populated for 2018-2024")
        assert pd.isna(voda.loc[2025, "ctl1_global_size"]), (
            "vodafone_ie 2025 ctl1_global_size should be NaN (FY2026 unpublished)")
        for fid in ("centric", "viec"):
            assert p.loc[p.firm_id == fid, "ctl1_global_size"].isna().all(), (
                f"{fid} ctl1_global_size should be NaN (documented unobservable)")

    # spec section 8 assertion 3: every firm-year with dv1_enf_count > 0
    # resolves to a verified BvD ID in controls_combined.csv (or a logged
    # alias). Implemented as: every firm with fines has >= 1 verified IE
    # entity in controls_combined.csv. The DPC_FINE_ALIASES map (used in
    # load_dpc_fines) is the logged-alias mechanism.
    vset = pd.read_csv(VERIFIED_SET)
    cc_firm_map = {"Bank of Ireland": "boi", "Centric Health": "centric",
                   "VIEC": "viec", "Vodafone Ireland": "vodafone_ie"}
    vset["firm_id"] = vset["firm"].map(cc_firm_map)
    firms_with_fines = set(p.loc[p["dv1_enf_count"] > 0, "firm_id"])
    for fid in firms_with_fines:
        assert (vset["firm_id"] == fid).any(), (
            f"firm {fid} has fines but no entities in controls_combined.csv")

    assert (p["dv2_fine_ccy"] == DV2_CCY).all(), "dv2_fine_ccy must be EUR everywhere"


def main() -> None:
    """Build, validate, and write control-cohort panel."""
    p = build_panel()
    validate(p)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    p.to_csv(OUT_CSV, index=False)
    print(f"Wrote {OUT_CSV} ({len(p)} rows)")
    cov = (p.assign(iv1=p["iv1_ie_receipts"].notna(),
                     ctl1=p["ctl1_global_size"].notna())
             .groupby("firm_id")
             .agg(fine_years=("dv1_enf_count", lambda s: int((s > 0).sum())),
                  iv1_years=("iv1", "sum"),
                  ctl1_years=("ctl1", "sum"),
                  iv_source=("iv_source", lambda s: sorted(
                      set(s.dropna()))))
             .reset_index())
    print(cov.to_string(index=False))
    print("DV3: pending public-source reconstruction (inquiry-duration). "
          "DV4: dropped to descriptive (FOI refused 2026-06-16, entry 40). "
          "IV4/IV5: populated from lobbying_controls.csv (2026-07-03 pull). IV1 unit: EUR "
          "(Stage 14, entry 44); IV2 computed vs CSO GNI*/GDP. ctl1: boi 8/8, "
          "vodafone_ie 7/8 (2025 NaN, FY2026 unpublished); centric/viec NaN "
          "(documented unobservable, Mod 22 / Task 4).")


if __name__ == "__main__":
    main()
