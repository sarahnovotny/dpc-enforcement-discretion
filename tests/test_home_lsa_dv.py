"""Tests for collect_home_lsa_dv.py — R18 home-LSA placebo DV (Major 10,
spec 2026-07-06 sec 1/3c/D3).

TDD: written before the implementation (RED), then made GREEN.
conftest.py puts scripts/ on sys.path, so imports are bare module names.
"""
import pandas as pd
import pytest

import collect_home_lsa_dv as hl

TRACKER_COLS = ["etid", "country", "controller", "year", "fine_eur_numeric"]


def _fixture_tracker(tmp_path, rows):
    path = tmp_path / "tracker_fixture.csv"
    pd.DataFrame(rows, columns=TRACKER_COLS).to_csv(path, index=False)
    return path


def _base_rows():
    return [
        # booking-2020: real tracker row (ETid-612), used verbatim (no override)
        ("ETid-612", "THE NETHERLANDS", "Booking.com B.V.", 2020, 475000.0),
        # amazon-2021: real tracker row (ETid-778) carries fine_eur_numeric=0.0
        # in the tracker; FINE_OVERRIDES corrects it to the SEC-disclosed
        # EUR 746,000,000 CNPD fine.
        ("ETid-778", "LUXEMBOURG", "Amazon Europe Core S.à r.l.", 2021, 0.0),
        # distractor: Amazon, but NOT Luxembourg (home LSA scoping must exclude this)
        ("ETid-1073", "SPAIN", "Amazon Road Transport Spain S.L.", 2022, 2000000.0),
        # distractor: Netherlands, but not a Booking-aliased controller
        ("ETid-63", "THE NETHERLANDS", "Haga Hospital", 2019, 350000.0),
    ]


def test_home_lsa_constant():
    assert hl.HOME_LSA == {
        "amazon": "LUXEMBOURG",
        "booking": "THE NETHERLANDS",
        "snap": "UNITED KINGDOM",
        "alibaba": "THE NETHERLANDS",
    }


def test_fine_overrides_etid778_cites_sec_edgar():
    amt, url, quote = hl.FINE_OVERRIDES["ETid-778"]
    assert amt == 746_000_000.0
    assert url.startswith("https://www.sec.gov/")
    assert "746 million" in quote
    assert "CNPD" in quote


def test_build_home_lsa_panel_shape_and_zero_fill(tmp_path):
    path = _fixture_tracker(tmp_path, _base_rows())
    out = hl.build_home_lsa_panel(tracker_path=path)
    assert list(out.columns) == ["firm_id", "year", "dv1_home_count", "dv2_home_eur"]
    assert len(out) == 4 * 8  # 4 firms x 2018-2025
    assert set(out["firm_id"]) == {"amazon", "booking", "snap", "alibaba"}
    assert set(out["year"]) == set(range(2018, 2026))
    # zero-filled, not NaN, everywhere unobserved
    assert out["dv1_home_count"].notna().all()
    assert out["dv2_home_eur"].notna().all()
    assert (out["dv1_home_count"] >= 0).all()


def test_build_home_lsa_panel_booking_2020(tmp_path):
    path = _fixture_tracker(tmp_path, _base_rows())
    out = hl.build_home_lsa_panel(tracker_path=path)
    row = out[(out["firm_id"] == "booking") & (out["year"] == 2020)].iloc[0]
    assert (int(row["dv1_home_count"]), float(row["dv2_home_eur"])) == (1, 475000.0)
    # every other booking year is zero
    other = out[(out["firm_id"] == "booking") & (out["year"] != 2020)]
    assert (other["dv1_home_count"] == 0).all()
    assert (other["dv2_home_eur"] == 0.0).all()


def test_build_home_lsa_panel_amazon_2021_override_applied(tmp_path):
    path = _fixture_tracker(tmp_path, _base_rows())
    out = hl.build_home_lsa_panel(tracker_path=path)
    row = out[(out["firm_id"] == "amazon") & (out["year"] == 2021)].iloc[0]
    assert (int(row["dv1_home_count"]), float(row["dv2_home_eur"])) == (1, 746_000_000.0)
    # the Spain distractor row must never enter amazon's LU-scoped count
    other = out[(out["firm_id"] == "amazon") & (out["year"] != 2021)]
    assert (other["dv1_home_count"] == 0).all()


def test_build_home_lsa_panel_snap_all_zero(tmp_path):
    """snap has zero rows in the tracker (no GB rows in the current EU-tracker
    snapshot, and no 'snap'-aliased controller anywhere) -- every one of its
    8 firm-years must be a genuine zero, not a missing row."""
    path = _fixture_tracker(tmp_path, _base_rows())
    out = hl.build_home_lsa_panel(tracker_path=path)
    snap = out[out["firm_id"] == "snap"]
    assert len(snap) == 8
    assert (snap["dv1_home_count"] == 0).all()
    assert (snap["dv2_home_eur"] == 0.0).all()


def test_build_home_lsa_panel_alibaba_all_zero(tmp_path):
    path = _fixture_tracker(tmp_path, _base_rows())
    out = hl.build_home_lsa_panel(tracker_path=path)
    alibaba = out[out["firm_id"] == "alibaba"]
    assert len(alibaba) == 8
    assert (alibaba["dv1_home_count"] == 0).all()
    assert (alibaba["dv2_home_eur"] == 0.0).all()


def test_build_home_lsa_panel_alibaba_aliexpress_alias_matches(tmp_path):
    """alibaba's alias pattern also matches 'aliexpress' (Major 10 brief)."""
    rows = _base_rows() + [
        ("ETid-9001", "THE NETHERLANDS", "AliExpress B.V.", 2023, 100000.0),
    ]
    path = _fixture_tracker(tmp_path, rows)
    out = hl.build_home_lsa_panel(tracker_path=path)
    row = out[(out["firm_id"] == "alibaba") & (out["year"] == 2023)].iloc[0]
    assert (int(row["dv1_home_count"]), float(row["dv2_home_eur"])) == (1, 100000.0)


def test_build_home_lsa_panel_country_scoping_excludes_wrong_country(tmp_path):
    """A 'booking'-aliased controller row filed in a country OTHER than the
    home LSA must not be counted (mirrors amazon's Spain-distractor test but
    exercises booking's own alias)."""
    rows = _base_rows() + [
        ("ETid-9002", "GERMANY", "Booking.com Deutschland GmbH", 2024, 999999.0),
    ]
    path = _fixture_tracker(tmp_path, rows)
    out = hl.build_home_lsa_panel(tracker_path=path)
    row = out[(out["firm_id"] == "booking") & (out["year"] == 2024)].iloc[0]
    assert int(row["dv1_home_count"]) == 0


def test_fine_override_fail_loud_on_duplicate_etid(tmp_path):
    """Fail-loud guard (mirrors bigtech_dv's DECISION_SPLITS/DRAFT_STAGE_EXCLUSIONS
    pattern): if a re-pulled tracker snapshot ever carries the override ETid
    more than once, the override is ambiguous and must raise, not silently
    apply to an arbitrary row."""
    rows = _base_rows() + [
        ("ETid-778", "LUXEMBOURG", "Amazon Europe Core S.à r.l.", 2021, 0.0),
    ]
    path = _fixture_tracker(tmp_path, rows)
    with pytest.raises(AssertionError, match="ETid-778"):
        hl.build_home_lsa_panel(tracker_path=path)


def test_build_home_lsa_panel_default_tracker_path_is_real_repo_file():
    """No tracker_path given -> reads the real production tracker; must not
    raise, and must reproduce the two real-data pins (booking-2020, amazon-2021
    override) that motivated this module in the first place."""
    out = hl.build_home_lsa_panel()
    assert len(out) == 32
    booking_2020 = out[(out["firm_id"] == "booking") & (out["year"] == 2020)].iloc[0]
    assert (int(booking_2020["dv1_home_count"]), float(booking_2020["dv2_home_eur"])) == (
        1, 475000.0)
    amazon_2021 = out[(out["firm_id"] == "amazon") & (out["year"] == 2021)].iloc[0]
    assert (int(amazon_2021["dv1_home_count"]), float(amazon_2021["dv2_home_eur"])) == (
        1, 746_000_000.0)
