# tests/test_assemble_bigtech_panel.py
"""TDD tests for assemble_bigtech_panel (Task 7).

RED phase: written before implementation exists.
GREEN phase: all 4 tests pass after scripts/assemble_bigtech_panel.py is implemented.
"""
import pandas as pd
import pytest
import assemble_bigtech_panel as m


def test_firm_and_year_constants():
    """FIRMS has 13 entries; YEARS covers 2018-2025; LSA partition is 9/4."""
    assert m.YEARS == list(range(2018, 2026))
    assert len(m.FIRMS) == 13
    lsa1 = {k for k, v in m.FIRMS.items() if v["dpc_lsa_flag"] == 1}
    lsa0 = {k for k, v in m.FIRMS.items() if v["dpc_lsa_flag"] == 0}
    assert len(lsa1) == 9 and len(lsa0) == 4
    assert lsa0 == {"amazon", "booking", "snap", "alibaba"}


def test_wedge_and_layers():
    """wedge == iv1_ie_receipts/iv3_ie_employment where both present; layers sum correctly."""
    p = m.build_panel()
    assert len(p) == 104

    # wedge == receipts / employment where both present and employment > 0
    sub = p[
        p["iv1_ie_receipts"].notna()
        & p["iv3_ie_employment"].notna()
        & (p["iv3_ie_employment"] > 0)
    ]
    for r in sub.itertuples():
        assert abs(r.wedge_rev_per_emp - (r.iv1_ie_receipts / r.iv3_ie_employment)) < 1e-6, (
            f"{r.firm_id} {r.year}: wedge mismatch "
            f"({r.wedge_rev_per_emp} vs {r.iv1_ie_receipts / r.iv3_ie_employment})"
        )

    # holding + staffed == total receipts where both layer columns are present
    lay = p[p["iv1_holding_receipts"].notna() & p["iv1_staffed_receipts"].notna()]
    for r in lay.itertuples():
        assert abs(
            (r.iv1_holding_receipts + r.iv1_staffed_receipts) - r.iv1_ie_receipts
        ) < 1.0, (
            f"{r.firm_id} {r.year}: layer sum mismatch "
            f"({r.iv1_holding_receipts} + {r.iv1_staffed_receipts} != {r.iv1_ie_receipts})"
        )


def test_schema_concat_compat_with_control():
    """Every control panel column exists in the bigtech panel; sample and CCY tags are correct."""
    p = m.build_panel()
    ctrl = pd.read_csv("data/ie/processed/control_cohort_panel.csv")
    # every column in the control panel must appear in bigtech panel
    assert set(ctrl.columns) <= set(p.columns), (
        f"Missing columns: {set(ctrl.columns) - set(p.columns)}"
    )
    # sample tag
    assert (p["sample"] == "bigtech").all()
    # currency columns
    assert (p["iv1_ccy"] == "EUR").all()
    assert (p["dv2_fine_ccy"] == "EUR").all()


def test_lsa_partition_and_dv_resolves_to_entity():
    """LSA=0 firms are exactly {amazon, booking, snap, alibaba}; validate() passes."""
    p = m.build_panel()
    assert set(p.loc[p.ctl5_dpc_lsa_flag == 0, "firm_id"]) == {
        "amazon", "booking", "snap", "alibaba"
    }
    # fail-loud validation must pass without raising
    m.validate(p)


def test_art65_blank_draft_stays_nan_and_ctl6_from_presence():
    """Fix 1 integrity checks:

    bytedance 2023: Art-65 BD exists (EDPB 2/2023) but draft fine is unknown.
      → dv2_draft must be NaN (not 0.0 — that would fabricate a verified zero)
      → ctl6_art65_flag must be 1 (BD present in corpus)

    meta 2023: three BDs with known drafts (36M + 23M + 5.5M) and one BD with
      an OBSERVED zero draft (EDPB 1/2023 where DPC proposed €0/no fine --
      recoded from blank to 0 per Mod 15; see test_dv2_draft_zero_is_zero_not_nan).
      → dv2_draft must equal 64_500_000 (known parts summed; the recoded 0
        participates in the sum but adds nothing numerically)
      → ctl6_art65_flag must be 1
    """
    p = m.build_panel()

    bd = p[(p["firm_id"] == "bytedance") & (p["year"] == 2023)].iloc[0]
    assert pd.isna(bd["dv2_draft"]), (
        f"bytedance 2023 dv2_draft should be NaN (unknown draft), got {bd['dv2_draft']!r}"
    )
    assert bd["ctl6_art65_flag"] == 1, (
        f"bytedance 2023 ctl6_art65_flag should be 1 (BD present), got {bd['ctl6_art65_flag']}"
    )

    me = p[(p["firm_id"] == "meta") & (p["year"] == 2023)].iloc[0]
    assert me["dv2_draft"] == 64_500_000, (
        f"meta 2023 dv2_draft should be 64_500_000, got {me['dv2_draft']!r}"
    )
    assert me["ctl6_art65_flag"] == 1, (
        f"meta 2023 ctl6_art65_flag should be 1, got {me['ctl6_art65_flag']}"
    )


def test_dv2_draft_zero_is_zero_not_nan():
    """Mod 15 (1): EDPB 1/2023 (meta/2023, Facebook EU-US transfers) — the DPC's
    draft proposed no fine (an OBSERVED zero: EDPB instructed the fine from
    scratch). The corpus recodes the formerly-blank dv2_draft_eur cell to 0,
    so it participates in the firm-year sum instead of being silently excluded
    by min_count=1. bytedance/2023 (draft amount genuinely unverifiable from
    public sources, NOT an observed zero) must stay NaN -- distinguishing an
    observed 0 from a true unknown is the entire point of Mod 15."""
    p = m.build_panel()
    me = p[(p["firm_id"] == "meta") & (p["year"] == 2023)].iloc[0]
    assert pd.notna(me["dv2_draft"]), (
        f"meta 2023 dv2_draft should be numeric (0 now participates), got {me['dv2_draft']!r}"
    )
    # meta 2023 sum unchanged: 36M + 23M + 5.5M + 0 (recoded) = 64.5M
    assert me["dv2_draft"] == 64_500_000, (
        f"meta 2023 dv2_draft should still be 64_500_000 (0 adds nothing), got {me['dv2_draft']!r}"
    )
    # lo/hi endpoint sums for meta 2023 (Task 6 fix round): all four
    # constituent rows carry degenerate lo=hi endpoints (36M + 23M + 5.5M,
    # plus the recoded observed zero as lo=hi=0), so both endpoint sums pin
    # at the same 64.5M as dv2_draft -- the observed 0 participates in the
    # lo/hi sums exactly as it does in the point sum.
    assert me["dv2_draft_lo"] == 64_500_000, (
        f"meta 2023 dv2_draft_lo should be 64_500_000, got {me['dv2_draft_lo']!r}"
    )
    assert me["dv2_draft_hi"] == 64_500_000, (
        f"meta 2023 dv2_draft_hi should be 64_500_000, got {me['dv2_draft_hi']!r}"
    )
    bd = p[(p["firm_id"] == "bytedance") & (p["year"] == 2023)].iloc[0]
    assert pd.isna(bd["dv2_draft"]), (
        f"bytedance 2023 dv2_draft should remain NaN (genuinely unverified), got {bd['dv2_draft']!r}"
    )


def test_dv2_draft_lo_hi_endpoint_columns():
    """Mod 15 (2): dv2_draft_lo/dv2_draft_hi carry the corpus's documented
    range/'up to' endpoints through to the panel, firm-year summed with the
    same min_count=1 semantics as dv2_draft.

    meta/2021 (WhatsApp EDPB 1/2021): sourced as a documented €30-50M range
    -> lo=30M, hi=50M, and dv2_draft is recomputed as the midpoint (40M),
    not the raw lower-bound value (30M) previously recorded.

    meta/2022 (Instagram EDPB 2/2022): sourced as an 'up to €405M' ceiling
    with NO documented floor -> hi=405M, lo stays unknown (NaN, not
    fabricated as 0), so dv2_draft is NOT recomputed and stays at the
    single recorded value (405M).
    """
    p = m.build_panel()
    assert "dv2_draft_lo" in p.columns and "dv2_draft_hi" in p.columns

    me21 = p[(p["firm_id"] == "meta") & (p["year"] == 2021)].iloc[0]
    assert me21["dv2_draft_lo"] == 30_000_000
    assert me21["dv2_draft_hi"] == 50_000_000
    assert me21["dv2_draft"] == 40_000_000, (
        f"meta 2021 dv2_draft should be the range midpoint (40M), got {me21['dv2_draft']!r}"
    )

    me22 = p[(p["firm_id"] == "meta") & (p["year"] == 2022)].iloc[0]
    assert pd.isna(me22["dv2_draft_lo"]), (
        "meta 2022 dv2_draft_lo should stay NaN -- 'up to' has no documented floor"
    )
    assert me22["dv2_draft_hi"] == 405_000_000
    assert me22["dv2_draft"] == 405_000_000, (
        "meta 2022 dv2_draft should stay at the single recorded ceiling value "
        "(no midpoint computed -- only one endpoint is documented)"
    )


def test_orbis_entity_captured_coverage_flag():
    """Fix 3 — orbis_entity_captured distinguishes structural-zero from data-gap firms.

    snap and alibaba: no IE entity in bigtech_orbis_tidy.csv → 0
    alphabet and booking: entity captured in Orbis (iv1 may still be NaN
      because the entity is a holding shell) → 1
    meta: entity present and iv1 is populated → 1
    """
    p = m.build_panel()
    assert "orbis_entity_captured" in p.columns, (
        "orbis_entity_captured column missing from panel"
    )

    snap_vals = p.loc[p["firm_id"] == "snap", "orbis_entity_captured"].unique()
    assert list(snap_vals) == [0], (
        f"snap orbis_entity_captured should be 0, got {snap_vals}"
    )

    alibaba_vals = p.loc[p["firm_id"] == "alibaba", "orbis_entity_captured"].unique()
    assert list(alibaba_vals) == [0], (
        f"alibaba orbis_entity_captured should be 0, got {alibaba_vals}"
    )

    alphabet_vals = p.loc[p["firm_id"] == "alphabet", "orbis_entity_captured"].unique()
    assert list(alphabet_vals) == [1], (
        f"alphabet orbis_entity_captured should be 1 (entity captured), got {alphabet_vals}"
    )

    booking_vals = p.loc[p["firm_id"] == "booking", "orbis_entity_captured"].unique()
    assert list(booking_vals) == [1], (
        f"booking orbis_entity_captured should be 1 (entity captured), got {booking_vals}"
    )

    meta_vals = p.loc[p["firm_id"] == "meta", "orbis_entity_captured"].unique()
    assert list(meta_vals) == [1], (
        f"meta orbis_entity_captured should be 1, got {meta_vals}"
    )


def test_euro_split_populated_identity_floor_and_nan():
    """Adaptation-2 removal (spec 2026-07-03 §3b): euro split computed from the
    EUR benchmark; floored at 0; NaN where inputs are unobserved."""
    p = m.build_panel()
    bench = p["imputation_benchmark"].iloc[0]
    assert pd.notna(bench) and bench > 0

    both = p[p["iv3_ie_employment"].notna() & p["iv1_ie_receipts"].notna()]
    assert not both.empty
    for r in both.itertuples():
        exp_local = r.iv3_ie_employment * bench
        assert abs(r.iv1_local_imputed - exp_local) < 1e-6
        assert abs(r.iv1_routed_imputed - max(r.iv1_ie_receipts - exp_local, 0.0)) < 1e-6

    # the floor binds somewhere in the real panel (e.g. Amazon: wedge << benchmark)
    assert (both["iv1_routed_imputed"] == 0.0).any()

    # NaN propagation: no employment -> both imputed columns NaN
    no_emp = p[p["iv3_ie_employment"].isna()]
    assert no_emp["iv1_local_imputed"].isna().all()
    assert no_emp["iv1_routed_imputed"].isna().all()


def test_confirmed_absent_encoding_snap_alibaba():
    """Register-verified zeros (CORE check 2026-07-06; spec sec 2b, Major 10):
    snap/alibaba are observed 0, not missing, for every panel year."""
    p = m.build_panel()
    for fid in ("snap", "alibaba"):
        rows = p[p["firm_id"] == fid]
        assert (rows["iv1_ie_receipts"] == 0.0).all()
        assert (rows["iv3_ie_employment"] == 0.0).all()
        assert (rows["iv_source"] == "confirmed_absent_core_2026-07-06").all()
        # NaN only where GNI* is unpublished (2025); genuine 0 everywhere else
        assert (rows["iv2_receipts_over_gnistar"].dropna() == 0.0).all()


def test_iv2_staffed_column():
    """iv2_staffed = staffed-operating receipts / GNI* (Major 6). NaN where
    iv1_staffed_receipts is NaN; units handling identical to
    iv2_receipts_over_gnistar (same denominator, numerator swapped to
    iv1_staffed_receipts)."""
    p = m.build_panel()
    assert "iv2_staffed_over_gnistar" in p.columns
    meta = p[(p["firm_id"] == "meta") & p["iv2_staffed_over_gnistar"].notna()]
    assert not meta.empty

    cso = pd.read_csv("data/ie/cso/cso_macro.csv")
    gni = dict(zip(cso["year"], cso["gnistar_eur_m"]))
    both = p[p["iv1_staffed_receipts"].notna() & p["year"].map(gni).notna()]
    assert not both.empty
    for r in both.itertuples():
        expected = (r.iv1_staffed_receipts / 1000.0) / gni[r.year]
        assert abs(r.iv2_staffed_over_gnistar - expected) < 1e-9

    # rows with no staffed receipts and a known GNI* denominator: NaN (not 0)
    no_staff = p[p["iv1_staffed_receipts"].isna() & p["year"].map(gni).notna()]
    assert no_staff["iv2_staffed_over_gnistar"].isna().all()


def test_build_panel_default_year_basis_is_announcement():
    """R21 (Moderate 14): build_panel()'s default `year_basis` param must be
    'announcement' -- byte-identical to the pre-Task-12 behaviour (no args)."""
    default = m.build_panel()
    explicit = m.build_panel(year_basis="announcement")
    pd.testing.assert_frame_equal(default, explicit)


def test_build_panel_adoption_year_basis_differs_from_announcement():
    """R21: the adoption basis re-buckets DV1/DV2 by the DPC decision-adoption
    year (via bigtech_dv.load_bigtech_fines(year_basis="adoption")) -- still a
    valid 104-row panel, but not identical to the announcement basis (ETid-1543
    moves meta's dv1/dv2 from 2023-announced to 2022-adopted; test_bigtech_dv.py
    pins this exact move independently)."""
    announcement = m.build_panel(year_basis="announcement")
    adoption = m.build_panel(year_basis="adoption")
    assert len(adoption) == 104
    m.validate(adoption)
    dv_cols = ["dv1_enf_count", "dv2_fine_amount"]
    assert not announcement[dv_cols].equals(adoption[dv_cols])
    # meta's 2022/2023 dv1 counts differ between the two bases (ETid-1543 move)
    meta_ann = announcement[announcement["firm_id"] == "meta"].set_index("year")
    meta_ado = adoption[adoption["firm_id"] == "meta"].set_index("year")
    assert not meta_ann[dv_cols].equals(meta_ado[dv_cols])


def test_main_year_basis_adoption_writes_separate_file(tmp_path, monkeypatch):
    """R21: --year-basis adoption writes bigtech_panel_adoption.csv beside the
    primary output path, and never touches (or creates) the primary file."""
    tmp_out = tmp_path / "bigtech_panel.csv"
    monkeypatch.setattr(m, "OUT", tmp_out)
    m.main(["--year-basis", "adoption"])
    adoption_path = tmp_path / "bigtech_panel_adoption.csv"
    assert adoption_path.exists()
    assert not tmp_out.exists()
    written = pd.read_csv(adoption_path)
    assert len(written) == 104


def test_main_default_year_basis_writes_primary_path(tmp_path, monkeypatch):
    tmp_out = tmp_path / "bigtech_panel.csv"
    monkeypatch.setattr(m, "OUT", tmp_out)
    m.main([])
    assert tmp_out.exists()
    assert not (tmp_path / "bigtech_panel_adoption.csv").exists()


def test_confirmed_absent_wedge_and_layers_stay_nan_safe():
    """snap/alibaba: iv1_holding_receipts stays NaN (no entity rows to tag as
    holding); iv1_staffed_receipts is the same observed 0.0 as iv1/iv3 (feeds
    iv2_staffed as a genuine 0, per Major 6); wedge stays NaN (0 employment
    guards the 0/0 division)."""
    p = m.build_panel()
    for fid in ("snap", "alibaba"):
        rows = p[p["firm_id"] == fid]
        assert rows["iv1_holding_receipts"].isna().all()
        assert (rows["iv1_staffed_receipts"] == 0.0).all()
        assert rows["wedge_rev_per_emp"].isna().all()


def test_dv2_ex65_column_in_panel():
    """review2 Task 2 (R24): dv2_ex65 rides through the assembler as an
    additive-only column -- present for all 104 firm-years, bounded by
    dv2_fine_amount, differing from it only on meta/bytedance."""
    p = m.build_panel()
    assert "dv2_ex65" in p.columns
    assert p["dv2_ex65"].notna().all()
    assert (p["dv2_ex65"] >= 0).all()
    assert (p["dv2_ex65"] <= p["dv2_fine_amount"]).all()
    changed = set(p.loc[p["dv2_ex65"] < p["dv2_fine_amount"], "firm_id"])
    assert changed == {"meta", "bytedance"}
    drop = float(p["dv2_fine_amount"].sum() - p["dv2_ex65"].sum())
    assert drop == pytest.approx(2_570_500_000.0)
    # non-enforced firm-years carry the same observed zero on both DVs
    zeros = p[p["dv2_fine_amount"] == 0]
    assert (zeros["dv2_ex65"] == 0).all()


def test_dv2_ex65_column_position_beside_dv2():
    """Column order: dv2_ex65 sits immediately after dv2_fine_amount, so the
    two euro DVs read together in the panel."""
    p = m.build_panel()
    cols = list(p.columns)
    assert cols[cols.index("dv2_fine_amount") + 1] == "dv2_ex65"
