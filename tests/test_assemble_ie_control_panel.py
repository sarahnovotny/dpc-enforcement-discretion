import pandas as pd
import pytest

import assemble_ie_control_panel as m


def test_constants_shapes():
    assert m.YEARS == list(range(2018, 2026))
    assert set(m.FIRMS) == {"boi", "centric", "viec", "vodafone_ie"}
    assert m.IV_RULES["boi"]["kind"] == "consolidated"
    assert m.IV_RULES["vodafone_ie"]["kind"] == "standalone_sum"
    assert len(m.IV_RULES["vodafone_ie"]["bvds"]) == 6
    assert "IE616838" not in m.IV_RULES["centric"]["bvds"]  # Primary Slainte C1 excluded
    assert m.DPC_FINE_ALIASES["Bank of Ireland 365"] == "boi"


def test_load_dpc_fines_reconciles():
    fines = m.load_dpc_fines()
    got = {(r.firm_id, int(r.year)): (r.dv1_enf_count, r.dv2_fine_amount)
           for r in fines.itertuples()}
    assert got[("vodafone_ie", 2021)] == (1, 1400.0)
    assert got[("boi", 2022)] == (1, 463000.0)
    assert got[("boi", 2023)] == (1, 750000.0)
    assert got[("viec", 2022)] == (1, 100000.0)
    assert got[("centric", 2023)] == (1, 460000.0)
    tot = fines.groupby("firm_id")["dv2_fine_amount"].sum().to_dict()
    assert tot["boi"] == 1213000.0
    assert tot["centric"] == 460000.0
    assert tot["viec"] == 100000.0
    assert tot["vodafone_ie"] == 1400.0
    assert (fines["dv2_fine_ccy"] == "EUR").all()


def test_num_and_entity_series():
    assert m._num("3,290,732") == 3290732.0
    assert m._num("n.a.") is None
    assert m._num(None) is None
    assert m._num("") is None
    man = m._load_manual_orbis()
    s = m._entity_series(man, "IE593672")  # BOI Group plc
    assert s["turnover"][2018] == 3290732.0
    assert s["employees"][2024] == 11188.0
    assert m._entity_series(man, "ZZ_NOT_THERE") == {"turnover": {}, "employees": {}}


def test_load_iv_rules():
    # Stage 14 (entry 44): IV1 turnover reconciled to EUR (Orbis EUR re-pull),
    # employees kept from the manual pull (currency-independent).
    iv = m.load_iv()
    g = {(r.firm_id, int(r.year)): r for r in iv.itertuples()}
    # BOI consolidated IE593672 — EUR turnover, EUR ccy, mixed provenance
    assert g[("boi", 2018)].iv1_ie_receipts == pytest.approx(2874000.0)
    assert g[("boi", 2024)].iv3_ie_employment == 11188.0
    assert g[("boi", 2018)].iv1_ccy == "EUR"
    assert g[("boi", 2018)].iv_source == "manual+orbis_eur_2026-07-02"
    # Vodafone standalone sum 2018 (EUR)
    assert g[("vodafone_ie", 2018)].iv1_ie_receipts == pytest.approx(1609502.162)
    # VIEC consolidated IE651489 (EUR)
    assert g[("viec", 2022)].iv1_ie_receipts == pytest.approx(104018.078)
    # all 4 firms x 8 years present
    assert len(iv) == 32
    allowed = {"orbis_eur_2026-07-02", "gapfill_2026-05-19_eur",
               "manual", "gapfill_2026-05-19"}
    seen = {s for cell in iv["iv_source"].dropna() for s in cell.split("+")}
    assert seen <= allowed


def test_build_panel_shape_and_cells():
    p = m.build_panel()
    assert len(p) == 32
    assert set(p["firm_id"]) == set(m.FIRMS)
    assert sorted(p["year"].unique()) == list(range(2018, 2026))
    boi = p[(p.firm_id == "boi")].set_index("year")
    assert boi.loc[2022, "dv1_enf_count"] == 1
    assert boi.loc[2022, "dv2_fine_amount"] == 463000.0
    assert boi.loc[2019, "dv1_enf_count"] == 0
    assert boi.loc[2019, "dv2_fine_amount"] == 0.0
    assert p["dv3_proc_days"].isna().all()
    assert p["dv4_conv_ratio"].isna().all()
    # Stage 14: IV1 in EUR; IV2 computed vs CSO GNI*/GDP (populated where both exist)
    assert (p["iv1_ccy"] == "EUR").all()
    assert "iv2_gdp" in p.columns
    assert p["iv2_receipts_over_gnistar"].notna().sum() > 0
    assert boi.loc[2022, "iv2_receipts_over_gnistar"] == pytest.approx(0.011996, rel=1e-3)
    # iv4/iv5 populated from lobbying_controls.csv (spec 2026-07-03 §2)
    assert p["iv4_lobby_activity"].notna().all()
    assert p["iv5_lobby_reach"].notna().all()
    assert (p["iv4_lobby_activity"] >= 0).all()
    assert (p["iv5_lobby_reach"] >= 0).all()
    assert (p["iv6_eu_tr_spend"] == 0).all()
    assert (p["ctl5_dpc_lsa_flag"] == 1).all()
    assert p["ctl3_oss_share"].isna().all()  # Mod 25: symmetric NaN, no 0.0 imputation
    assert (p["ctl6_art65_flag"] == 0).all()
    assert (p["sample"] == "control").all()
    # dv_match_basis assertions
    assert "dv_match_basis" in p.columns
    assert boi.loc[2022, "dv_match_basis"] == "Bank of Ireland"
    assert boi.loc[2023, "dv_match_basis"] == "Bank of Ireland 365"
    centric = p[(p.firm_id == "centric")].set_index("year")
    assert centric.loc[2023, "dv_match_basis"] == "Centric Health Ltd."
    viec = p[(p.firm_id == "viec")].set_index("year")
    assert viec.loc[2022, "dv_match_basis"] == "VIEC Limited"
    vodafone = p[(p.firm_id == "vodafone_ie")].set_index("year")
    assert vodafone.loc[2021, "dv_match_basis"] == "Vodafone Ireland Limited"
    # non-fine rows have NaN dv_match_basis
    assert p.loc[p["dv1_enf_count"] == 0, "dv_match_basis"].isna().all()


def test_ctl3_symmetric_nan():
    """Mod 25: ctl3_oss_share must be NaN everywhere on the control panel, not
    the constant 0.0 imputation the assembler previously wrote. Big Tech's
    ctl3 is already NaN in every non-enforced firm-year (entry 49.2 — it is
    a per-decision OSS share, undefined absent a decision); the control
    assembler's unconditional 0.0 fill broke that symmetry by asserting a
    value ("purely domestic") the corpus never actually observed for
    controls. ie_three_spec.build_design's cohort_fill path (spec sect 4)
    is the documented place where the Big-Tech-vs-control CONTRAST gets
    constructed from the `sample` column at analysis time -- not here."""
    p = m.build_panel()
    assert p["ctl3_oss_share"].isna().all()


def test_validate_passes_on_good_panel():
    p = m.build_panel()
    m.validate(p)  # must not raise


def test_validate_rejects_row_drop():
    import pytest
    p = m.build_panel().iloc[:-1]
    with pytest.raises(AssertionError):
        m.validate(p)


def test_iv45_nan_fallback_when_file_absent(monkeypatch, tmp_path):
    monkeypatch.setattr(m, "LOBBY_CTRL", tmp_path / "absent.csv")
    p = m.build_panel()
    assert p["iv4_lobby_activity"].isna().all()
    assert p["iv5_lobby_reach"].isna().all()


# --- ctl1 (Mod 22 / Task 4): BOI + Vodafone public-filings GUO-size corpus ---

def test_ctl1_corpus_schema_and_coverage():
    corpus = pd.read_csv(m.GUO_CONTROLS, comment="#")
    pub = pd.read_csv(
        m.BASE_DIR / "data" / "ie" / "guo_public" / "guo_size_public.csv",
        comment="#")
    assert list(corpus.columns) == list(pub.columns)
    assert (corpus["revenue_ccy"] == "EUR").all()
    assert (corpus["src_quality"] == "filing").all()
    assert corpus["src"].astype(str).str.startswith("http").all()
    boi = corpus[corpus["firm_id"] == "boi"]
    voda = corpus[corpus["firm_id"] == "vodafone_ie"]
    assert sorted(boi["year"]) == list(range(2018, 2026))  # 8/8, calendar FY
    # Vodafone: FY-end-year-minus-1 mapping -> calendar 2018-2024 (7/8); 2025
    # NaN (FY2026 unpublished); collected FY2018 maps to 2017, out of window.
    assert sorted(voda["year"]) == list(range(2018, 2025))
    assert len(corpus) == 15


def test_ctl1_populated_for_boi_vodafone():
    p = m.build_panel()
    boi = p[p["firm_id"] == "boi"].set_index("year")
    assert boi["ctl1_global_size"].notna().all()
    voda = p[p["firm_id"] == "vodafone_ie"].set_index("year")
    for y in range(2018, 2025):
        assert pd.notna(voda.loc[y, "ctl1_global_size"]), y
    assert pd.isna(voda.loc[2025, "ctl1_global_size"])  # FY2026 unpublished
    for fid in ("centric", "viec"):
        rows = p[p["firm_id"] == fid]
        assert rows["ctl1_global_size"].isna().all(), fid  # documented unobservable


def test_ctl1_values_th_eur():
    # ctl1_global_size is in th EUR (revenue_m * 1000), same unit convention
    # as the Big Tech panel's guo_size_th_eur.csv (no FX needed, both EUR-native).
    p = m.build_panel().set_index(["firm_id", "year"])
    assert p.loc[("boi", 2018), "ctl1_global_size"] == pytest.approx(3747 * 1000)
    # as-originally-reported (IFRS4) figure, not the IFRS17-restated 3,114
    assert p.loc[("boi", 2022), "ctl1_global_size"] == pytest.approx(3609 * 1000)
    assert p.loc[("vodafone_ie", 2018), "ctl1_global_size"] == pytest.approx(43666 * 1000)
    # as-originally-reported (full-group) figure, not the restated 37,010
    assert p.loc[("vodafone_ie", 2021), "ctl1_global_size"] == pytest.approx(45580 * 1000)
    # continuing-operations-only basis (no full-group equivalent exists)
    assert p.loc[("vodafone_ie", 2023), "ctl1_global_size"] == pytest.approx(36717 * 1000)
