"""Tests for bigtech_dv.py — DV1/DV2 layer from the GDPR Enforcement Tracker.

TDD: write tests FIRST (RED), then implement (GREEN).

conftest.py puts scripts/ on sys.path, so imports are bare module names.
"""
import pandas as pd
import pytest

import bigtech_dv as dv


def test_alias_map_covers_name_variants():
    """Alias map must contain all test-pinned strings (from task brief)
    AND the real tracker strings verified 2026-06-21."""
    # Test-pinned strings (exact, as specified in the task brief)
    assert dv.BIGTECH_FINE_ALIASES["Meta Platforms Ireland Limited"] == "meta"
    assert dv.BIGTECH_FINE_ALIASES["Facebook Ireland Limited"] == "meta"
    assert dv.BIGTECH_FINE_ALIASES["WhatsApp Ireland Limited"] == "meta"   # test-pinned spelling
    assert dv.BIGTECH_FINE_ALIASES["Twitter International Company"] == "xcorp"
    assert dv.BIGTECH_FINE_ALIASES["TikTok Technology Limited"] == "bytedance"
    assert dv.BIGTECH_FINE_ALIASES["LinkedIn Ireland Unlimited Company"] == "microsoft"  # test-pinned

    # Real tracker strings (verified against enforcement_tracker.csv)
    assert dv.BIGTECH_FINE_ALIASES["Meta Platforms, Inc."] == "meta"
    assert dv.BIGTECH_FINE_ALIASES["WhatsApp Ireland Ltd."] == "meta"      # real tracker string
    assert dv.BIGTECH_FINE_ALIASES["TikTok Limited"] == "bytedance"
    assert dv.BIGTECH_FINE_ALIASES["LinkedIn"] == "microsoft"              # real tracker string


def test_load_bigtech_fines_aggregates():
    fines = dv.load_bigtech_fines()
    got = {(r.firm_id, int(r.year)): (int(r.dv1_enf_count), float(r.dv2_fine_amount))
           for r in fines.itertuples()}

    # Meta 2023: EUR 1.2bn SCC decision (ETid-1844) + WhatsApp 5.5m (ETid-1578) = 2 decisions
    assert ("meta", 2023) in got
    meta_2023_count, meta_2023_fine = got[("meta", 2023)]
    assert meta_2023_count >= 1
    # At minimum the 1.2bn SCC fine is there
    assert meta_2023_fine >= 1_200_000_000

    # All fine amounts are in EUR
    assert (fines["dv2_fine_ccy"] == "EUR").all()

    # Every mapped firm_id is one of the 13 primary-sample firms
    assert set(fines["firm_id"]) <= {
        "alphabet", "apple", "bytedance", "meta", "microsoft",
        "pdd", "pinterest", "roadget", "xcorp",
        "amazon", "booking", "snap", "alibaba",
    }

    # bytedance row present (TikTok Limited €345m in 2023)
    assert ("bytedance", 2023) in got

    # microsoft row present (LinkedIn €310m in 2024)
    assert ("microsoft", 2024) in got

    # xcorp row present (Twitter €450k in 2020)
    assert ("xcorp", 2020) in got

    # dv1_enf_count is non-negative; dv1_all_enf_count (Extension E,
    # review-major-fixes Task 2, 2026-07-06) is always >= 1 for every row this
    # function returns -- a firm-year only appears here because SOME
    # enforcement (adverse census/tracker) or no_violation decision was
    # recorded for it. apple-2023 and meta-2025 are census-only no_violation
    # additions with dv1_enf_count == 0 but dv1_all_enf_count == 1.
    assert (fines["dv1_enf_count"] >= 0).all()
    assert (fines["dv1_all_enf_count"] > 0).all()

    # dv2_fine_amount is non-negative
    assert (fines["dv2_fine_amount"] >= 0).all()


def test_decision_splits_constant():
    """ETid-1543 splits into IN-18-5-5 (€210M) + IN-18-5-7 (€180M) = €390M."""
    splits = dv.DECISION_SPLITS["ETid-1543"]
    assert len(splits) == 2
    assert sum(s["fine_eur"] for s in splits) == 390_000_000
    inquiries = {s["inquiry"] for s in splits}
    assert any("IN-18-5-5" in i for i in inquiries)
    assert any("IN-18-5-7" in i for i in inquiries)


def test_apply_decision_splits_on_fixture():
    """Split replaces the matched row with n rows; totals preserved; fail-loud."""
    ie = pd.DataFrame({
        "etid": ["ETid-1543", "ETid-2484", "ETid-9999"],
        "fine_amt": [390_000_000.0, 251_000_000.0, 5_000_000.0],
        "controller": ["Meta Platforms Ireland Limited",
                       "Meta Platforms Ireland Limited", "Other Ltd"],
    })
    out = dv.apply_decision_splits(ie)
    assert len(out) == 5
    split_rows = out[out["etid"] == "ETid-1543"]
    assert sorted(split_rows["fine_amt"]) == [180_000_000.0, 210_000_000.0]
    split_rows_2484 = out[out["etid"] == "ETid-2484"]
    assert sorted(split_rows_2484["fine_amt"]) == [11_000_000.0, 240_000_000.0]
    # untouched row survives unchanged
    assert out[out["etid"] == "ETid-9999"]["fine_amt"].iloc[0] == 5_000_000.0

    # fail-loud: wrong total
    bad = ie.copy()
    bad.loc[bad["etid"] == "ETid-1543", "fine_amt"] = 400_000_000.0
    with pytest.raises(AssertionError):
        dv.apply_decision_splits(bad)

    # fail-loud: stale key (etid absent from data)
    with pytest.raises(AssertionError):
        dv.apply_decision_splits(ie[ie["etid"] != "ETid-1543"])


def test_meta_2023_split_in_real_tracker():
    """meta-2023 = 4 decisions post-split; firm-year fine total unchanged."""
    fines = dv.load_bigtech_fines()
    row = fines[(fines["firm_id"] == "meta") & (fines["year"] == 2023)].iloc[0]
    assert int(row["dv1_enf_count"]) == 4   # 1543a, 1543b, 1578, 1844
    assert float(row["dv2_fine_amount"]) == pytest.approx(1_595_500_000.0)


def test_draft_exclusions_constant():
    """ETid-875 is the EUR-0 draft (intention-to-fine) stage of inquiry
    IN-18-5-5; the inquiry's final decision enters DV1 via the ETid-1543
    split. Counting both double-counts the inquiry, and a draft notice is
    not a concluded decision (peer review 2026-07-06, Major 5 / entry 53)."""
    assert "ETid-875" in dv.DRAFT_STAGE_EXCLUSIONS


def test_apply_draft_exclusions_on_fixture():
    """Exclusion drops exactly the matched row; fail-loud on a stale key."""
    ie = pd.DataFrame({
        "etid": ["ETid-875", "ETid-9999"],
        "fine_amt": [0.0, 5_000_000.0],
        "controller": ["Facebook Ireland Limited", "Other Ltd"],
    })
    out = dv.apply_draft_exclusions(ie)
    assert list(out["etid"]) == ["ETid-9999"]
    # fail-loud: key absent from data (tracker re-pull drift)
    with pytest.raises(AssertionError):
        dv.apply_draft_exclusions(out)


def test_meta_2021_draft_stage_excluded():
    """meta-2021 = 1 concluded decision (WhatsApp ETid-820, EUR 225M); the
    ETid-875 draft notice contributes neither a count nor a fine."""
    fines = dv.load_bigtech_fines()
    row = fines[(fines["firm_id"] == "meta") & (fines["year"] == 2021)].iloc[0]
    assert int(row["dv1_enf_count"]) == 1
    assert float(row["dv2_fine_amount"]) == pytest.approx(225_000_000.0)
    assert "Facebook Ireland Limited" not in row["dv_match_basis"]


def test_etid_2484_split_constant():
    """ETid-2484 (EUR 251M, announced 2024-12-17) = two decisions adopted
    2024-12-12: IN-18-10-1 (Art. 33, EUR 11M) + IN-18-11-1 (Art. 25, EUR
    240M), per the DPC press release and decisions page."""
    splits = dv.DECISION_SPLITS["ETid-2484"]
    assert len(splits) == 2
    assert sum(s["fine_eur"] for s in splits) == 251_000_000
    inquiries = {s["inquiry"] for s in splits}
    assert any("IN-18-10-1" in i for i in inquiries)
    assert any("IN-18-11-1" in i for i in inquiries)


def test_meta_2024_split_in_real_tracker():
    """meta-2024 = 3 decisions post-split (2461, 2484a, 2484b); firm-year
    fine total unchanged."""
    fines = dv.load_bigtech_fines()
    row = fines[(fines["firm_id"] == "meta") & (fines["year"] == 2024)].iloc[0]
    assert int(row["dv1_enf_count"]) == 3
    assert float(row["dv2_fine_amount"]) == pytest.approx(342_000_000.0)


def test_adoption_year_basis_moves_etid1543_to_2022():
    ann = dv.load_bigtech_fines(year_basis="announcement")
    ado = dv.load_bigtech_fines(year_basis="adoption")
    # Announcement basis: the two ETid-1543 split decisions sit in meta-2023.
    # Adoption basis (census adopted_date 2022-12-31): they move to meta-2022.
    m23_ann = ann.query("firm_id=='meta' and year==2023")["dv1_enf_count"].iloc[0]
    m22_ado = ado.query("firm_id=='meta' and year==2022")["dv1_enf_count"].iloc[0]
    m23_ado_rows = ado.query("firm_id=='meta' and year==2023")
    m23_ado = m23_ado_rows["dv1_enf_count"].iloc[0] if len(m23_ado_rows) else 0
    assert m23_ann - m23_ado == 2 and m22_ado >= 2
    # Totals invariant: fine value is conserved across bases.
    assert abs(ann["dv2_fine_amount"].sum() - ado["dv2_fine_amount"].sum()) < 1.0


def test_unknown_year_basis_raises():
    with pytest.raises(ValueError, match="year_basis"):
        dv.load_bigtech_fines(year_basis="fiscal")


def test_etid_adopted_year_map_rejects_ambiguous_years():
    """Fail-loud negative path (Task 2 fix round): an ETid mapping to two
    DIFFERENT adopted years means the census/split registries have drifted
    apart — the uniqueness guard must raise, mirroring the fixture-based
    negative tests for apply_decision_splits / apply_draft_exclusions."""
    census = pd.DataFrame({
        "in_tracker": ["ETid-1543", "ETid-1543", "ETid-820"],
        "adopted_date": ["2022-12-31", "2023-01-04", "2021-08-20"],  # 2022 vs 2023
    })
    with pytest.raises(AssertionError, match="ambiguous"):
        dv._etid_adopted_year_map(census)
    # sanity: same-year sharing (the real split situation) does NOT raise
    ok = pd.DataFrame({
        "in_tracker": ["ETid-1543", "ETid-1543"],
        "adopted_date": ["2022-12-31", "2022-12-31"],
    })
    assert dv._etid_adopted_year_map(ok) == {"ETid-1543": 2022}


def test_adoption_basis_unmapped_etid_raises(monkeypatch):
    """Fail-loud negative path (Task 2 fix round): a tracker-derived DV row
    whose ETid is absent from the census adopted-year map must hard-stop
    under year_basis='adoption'. Census fixture injected via monkeypatch —
    the committed corpus is not touched."""
    synthetic = dv._load_census()
    synthetic = synthetic[synthetic["in_tracker"] != "ETid-485"].copy()
    monkeypatch.setattr(dv, "_load_census", lambda: synthetic)
    with pytest.raises(AssertionError, match="ETid-485"):
        dv.load_bigtech_fines(year_basis="adoption")


def test_census_adverse_untracked_decisions_join():
    """Extension D: adverse census decisions absent from the Enforcement
    Tracker (no fine, in_tracker blank) enter DV1 directly as +1 decision,
    fine=0, keyed on the census adopted_date year (both year bases — these
    rows have no announcement date). Author-ratified 2026-07-06."""
    expected = {
        ("xcorp", 2022): 1,
        ("microsoft", 2023): 1,
        ("apple", 2024): 1,
        ("microsoft", 2025): 1,
    }
    for basis in ("announcement", "adoption"):
        fines = dv.load_bigtech_fines(year_basis=basis)
        for (fid, year), n in expected.items():
            row = fines[(fines["firm_id"] == fid) & (fines["year"] == year)]
            assert len(row) == 1, f"{fid}-{year} missing from DV1 ({basis} basis)"
            assert int(row["dv1_enf_count"].iloc[0]) == n
            assert float(row["dv2_fine_amount"].iloc[0]) == 0.0


def test_apple_2024_no_violation_row_not_double_counted():
    """apple-2024 carries TWO census rows: 2024-02-28 no_violation and
    2024-03-07 reprimand (adverse). Only the adverse row enters DV1 —
    dv1_enf_count must be exactly 1, not 2."""
    fines = dv.load_bigtech_fines()
    row = fines[(fines["firm_id"] == "apple") & (fines["year"] == 2024)]
    assert len(row) == 1
    assert int(row["dv1_enf_count"].iloc[0]) == 1


def test_census_extra_rows_dv_match_basis_includes_dpc_ref():
    """dv_match_basis for census-sourced DV1 additions carries the census
    dpc_ref (Extension D/E note)."""
    fines = dv.load_bigtech_fines()
    row = fines[(fines["firm_id"] == "xcorp") & (fines["year"] == 2022)].iloc[0]
    assert "UNKNOWN" in row["dv_match_basis"]


def test_dv1_all_enf_count_adds_no_violation_rows():
    """Extension E: dv1_all_enf_count = dv1_enf_count + count of no_violation
    census rows per firm-year (dual-encoding robustness column)."""
    fines = dv.load_bigtech_fines()
    assert "dv1_all_enf_count" in fines.columns
    checks = {
        ("apple", 2023): 1,      # dv1_enf_count 0 + no_violation 1
        ("apple", 2024): 2,      # dv1_enf_count 1 (D reprimand) + no_violation 1
        ("microsoft", 2025): 2,  # dv1_enf_count 1 (D order) + no_violation 1
        ("meta", 2025): 1,       # dv1_enf_count 0 + no_violation 1
        ("meta", 2023): 5,       # dv1_enf_count 4 + no_violation 1 (the
                                 # register-recovered 2023:701 row, entry 60)
    }
    for (fid, year), expected_all in checks.items():
        row = fines[(fines["firm_id"] == fid) & (fines["year"] == year)]
        assert len(row) == 1, f"{fid}-{year} missing"
        assert int(row["dv1_all_enf_count"].iloc[0]) == expected_all
    assert (fines["dv1_all_enf_count"] >= fines["dv1_enf_count"]).all()
    # No unexpected inflation elsewhere: total gap == exactly 5 no_violation rows
    # not already covered by an adverse row at the same firm-year (apple-2023
    # and meta-2025 are new rows; apple-2024, microsoft-2025 and meta-2023 are
    # +1 on top of existing adverse rows).
    gap = int((fines["dv1_all_enf_count"] - fines["dv1_enf_count"]).sum())
    assert gap == 5


def test_split_preserves_grand_total_vs_raw_tracker():
    """Sum of dv2 across all firm-years equals the raw mapped-IE tracker sum."""
    raw = pd.read_csv(dv.ENF_TRACKER)
    ie_mask = (
        raw["authority"].astype(str).str.contains("Ireland", case=False, na=False)
        | (raw["country_code"].astype(str).str.strip() == "IE")
    )
    ie = raw[ie_mask].copy()
    ie["firm_id"] = ie["controller"].astype(str).str.strip().map(dv.BIGTECH_FINE_ALIASES)
    raw_total = (
        pd.to_numeric(ie.loc[ie["firm_id"].notna(), "fine_eur_numeric"], errors="coerce")
        .fillna(0.0).sum()
    )
    fines = dv.load_bigtech_fines()
    assert float(fines["dv2_fine_amount"].sum()) == pytest.approx(float(raw_total))


# --- dv2_ex65: DV2 net of the Article-65-corrected decisions (review2 Task 2, R24) ---


def test_art65_corrected_constant_shape_and_total():
    """Seven Article-65-corrected decisions, all on meta/bytedance, summing to
    the corpus's total final-fine value (EUR 2,570,500,000)."""
    assert len(dv.ART65_CORRECTED) == 7
    assert {v["firm_id"] for v in dv.ART65_CORRECTED.values()} == {"meta", "bytedance"}
    assert set(dv.ART65_CORRECTED) == {
        "IN-18-12-2", "IN-20-7-4", "IN-18-5-5", "IN-18-5-7",
        "IN-18-5-6", "IN-20-8-1", "IN-21-9-1"}
    assert sum(v["fine_eur"] for v in dv.ART65_CORRECTED.values()) == 2_570_500_000
    # the two DECISION_SPLITS halves are both corrected, and they are distinct refs
    assert dv.ART65_CORRECTED["IN-18-5-5"]["fine_eur"] == 210_000_000
    assert dv.ART65_CORRECTED["IN-18-5-7"]["fine_eur"] == 180_000_000


def test_resolve_art65_corrected_matches_committed_mapping():
    """Each corpus row resolves to exactly one census row on (firm_id, fine),
    and the derived refs equal the committed constant."""
    census = dv._load_census()
    corpus = dv.load_art65_corpus()
    out = dv.resolve_art65_corrected(census, corpus)
    assert len(out) == 7
    assert set(out["dpc_ref"]) == set(dv.ART65_CORRECTED)
    assert out["in_tracker"].notna().all() and (out["in_tracker"] != "").all()
    # ETid-1543 is shared by exactly the two split halves; every other ETid is unique
    assert sorted(out["in_tracker"]).count("ETid-1543") == 2
    assert float(out["fine_eur"].sum()) == pytest.approx(
        float(corpus["dv2_final_eur"].sum()))


def test_resolve_art65_corrected_fails_loud_on_ambiguous_match():
    """A census carrying two rows with the same (firm_id, fine_eur) as a corpus
    row is a real ambiguity and must hard-stop, not pick one silently."""
    census = dv._load_census()
    dupe = pd.concat([census, census[census["dpc_ref"] == "IN-20-8-1"]], ignore_index=True)
    with pytest.raises(AssertionError, match="matched 2 census rows"):
        dv.resolve_art65_corrected(dupe, dv.load_art65_corpus())


def test_resolve_art65_corrected_fails_loud_on_constant_drift():
    """A corpus final-fine amount that no longer matches any census row means
    the committed mapping is stale -- raise rather than silently shrink it."""
    corpus = dv.load_art65_corpus().copy()
    corpus.loc[corpus["binding_decision"] == "EDPB 5/2022", "dv2_final_eur"] = 5_500_001
    with pytest.raises(AssertionError, match="matched 0 census rows"):
        dv.resolve_art65_corrected(dv._load_census(), corpus)


def test_mark_art65_corrected_keys_on_etid_and_amount():
    """ETid-1543 carries BOTH split halves, so the tracker key must be
    (etid, fine_amt): flagging on the ETid alone would hit two rows."""
    ie = pd.DataFrame({
        "etid": ["ETid-1543", "ETid-1543", "ETid-1502"],
        "fine_amt": [210_000_000.0, 180_000_000.0, 265_000_000.0],
    })
    art65 = pd.DataFrame([
        {"dpc_ref": "IN-18-5-5", "in_tracker": "ETid-1543", "fine_eur": 210_000_000.0},
    ])
    out = dv.mark_art65_corrected(ie, art65)
    assert list(out["art65_corrected"]) == [True, False, False]
    # fail-loud: a key that matches no tracker row (snapshot drift)
    stale = pd.DataFrame([
        {"dpc_ref": "IN-99-9-9", "in_tracker": "ETid-0000", "fine_eur": 1.0},
    ])
    with pytest.raises(AssertionError, match="matched 0 tracker rows"):
        dv.mark_art65_corrected(ie, stale)


def test_dv2_ex65_removes_exactly_the_art65_fines():
    """dv2_ex65 = dv2 less the 7 corrected fines; the drop lands only on meta
    and bytedance firm-years, and no firm-year goes negative or exceeds dv2."""
    fines = dv.load_bigtech_fines()
    assert "dv2_ex65" in fines.columns
    assert (fines["dv2_ex65"] >= 0).all()
    assert (fines["dv2_ex65"] <= fines["dv2_fine_amount"]).all()
    drop = float(fines["dv2_fine_amount"].sum() - fines["dv2_ex65"].sum())
    assert drop == pytest.approx(2_570_500_000.0)
    changed = set(fines.loc[fines["dv2_ex65"] < fines["dv2_fine_amount"], "firm_id"])
    assert changed == {"meta", "bytedance"}


def test_dv2_ex65_per_firm_year_values():
    """Pinned firm-years: meta-2021 and meta-2023 are wholly Article-65
    decisions (ex65 = 0); meta-2022 keeps the EUR 17M + EUR 265M non-corrected
    fines out of EUR 687M; meta-2024 and microsoft-2024 are untouched."""
    fines = dv.load_bigtech_fines()
    got = {(r.firm_id, int(r.year)): (float(r.dv2_fine_amount), float(r.dv2_ex65))
           for r in fines.itertuples()}
    assert got[("meta", 2021)] == pytest.approx((225_000_000.0, 0.0))
    assert got[("meta", 2022)] == pytest.approx((687_000_000.0, 282_000_000.0))
    assert got[("meta", 2023)] == pytest.approx((1_595_500_000.0, 0.0))
    assert got[("meta", 2024)] == pytest.approx((342_000_000.0, 342_000_000.0))
    assert got[("bytedance", 2023)] == pytest.approx((345_000_000.0, 0.0))
    assert got[("bytedance", 2025)] == pytest.approx((530_000_000.0, 530_000_000.0))
    assert got[("microsoft", 2024)] == pytest.approx((310_000_000.0, 310_000_000.0))
    assert got[("xcorp", 2020)] == pytest.approx((450_000.0, 450_000.0))


def test_dv2_ex65_meta_still_varies_within_firm():
    """R24's FE cell is only informative if Meta retains within-firm variation
    in dv2_ex65 -- pin that it does (2022 and 2024 both nonzero, unequal)."""
    fines = dv.load_bigtech_fines()
    meta = fines[fines["firm_id"] == "meta"].set_index("year")["dv2_ex65"]
    assert meta.loc[2022] > 0 and meta.loc[2024] > 0
    assert meta.loc[2022] != meta.loc[2024]


def test_dv2_ex65_survives_adoption_year_basis():
    """The exclusion is keyed on (etid, fine amount), not on the year bucket, so
    the total removed is invariant to year_basis."""
    for basis in ("announcement", "adoption"):
        fines = dv.load_bigtech_fines(year_basis=basis)
        drop = float(fines["dv2_fine_amount"].sum() - fines["dv2_ex65"].sum())
        assert drop == pytest.approx(2_570_500_000.0)
