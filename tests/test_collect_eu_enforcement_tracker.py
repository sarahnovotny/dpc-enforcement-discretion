"""Shrink guard on the Enforcement Tracker collector.

Added 2026-08-03 (end-to-end reproduction test, `private_notes/e2e_reproduction_test_2026-08-03.md`).

The failure being pinned: the collector's JSON endpoints are all dead, so it falls
through to Playwright DOM scraping, which captures only the tracker's first page --
50 rows against a committed 3,082 -- and it used to write that over the canonical
snapshot and exit 0. Every Section 3 number in the thesis derives from that file.
"""

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from collect_eu_enforcement_tracker import (  # noqa: E402
    SHRINK_GUARD_MIN_RATIO,
    SnapshotShrinkError,
    guard_against_shrink,
)


def _write(path, n):
    pd.DataFrame({"etid": range(n)}).to_csv(path, index=False)
    return path


def test_the_real_regression_50_rows_over_3082_is_refused(tmp_path):
    """The exact numbers observed on 2026-08-03."""
    target = _write(tmp_path / "enforcement_tracker.csv", 3082)
    with pytest.raises(SnapshotShrinkError) as exc:
        guard_against_shrink(pd.DataFrame({"etid": range(50)}), target)
    msg = str(exc.value)
    assert "50" in msg and "3,082" in msg
    assert "Nothing was written" in msg


def test_target_is_left_untouched_when_the_guard_fires(tmp_path):
    target = _write(tmp_path / "enforcement_tracker.csv", 3082)
    before = target.read_bytes()
    with pytest.raises(SnapshotShrinkError):
        guard_against_shrink(pd.DataFrame({"etid": range(50)}), target)
    assert target.read_bytes() == before


def test_first_collection_is_allowed(tmp_path):
    """No existing snapshot means nothing to protect."""
    guard_against_shrink(pd.DataFrame({"etid": range(10)}), tmp_path / "absent.csv")


def test_a_growing_register_passes(tmp_path):
    target = _write(tmp_path / "enforcement_tracker.csv", 3082)
    guard_against_shrink(pd.DataFrame({"etid": range(3200)}), target)


def test_a_modest_shrink_passes(tmp_path):
    """The register can legitimately lose rows; only a collapse is refused."""
    target = _write(tmp_path / "enforcement_tracker.csv", 1000)
    guard_against_shrink(pd.DataFrame({"etid": range(900)}), target)


def test_boundary_is_inclusive_at_the_ratio(tmp_path):
    target = _write(tmp_path / "enforcement_tracker.csv", 1000)
    n_at = int(1000 * SHRINK_GUARD_MIN_RATIO)
    guard_against_shrink(pd.DataFrame({"etid": range(n_at)}), target)      # exactly at
    with pytest.raises(SnapshotShrinkError):
        guard_against_shrink(pd.DataFrame({"etid": range(n_at - 1)}), target)  # just under


def test_unreadable_target_does_not_block_collection(tmp_path, capsys):
    """The guard protects a snapshot; it must never become the reason nothing collects.

    A directory at the target path is the portable way to make read_csv raise --
    pandas parses almost any byte sequence, including ragged rows, without error.
    """
    target = tmp_path / "enforcement_tracker.csv"
    target.mkdir()
    guard_against_shrink(pd.DataFrame({"etid": range(5)}), target)
    assert "shrink guard" in capsys.readouterr().out


def test_empty_target_does_not_block_collection(tmp_path):
    target = tmp_path / "enforcement_tracker.csv"
    pd.DataFrame({"etid": []}).to_csv(target, index=False)
    guard_against_shrink(pd.DataFrame({"etid": range(5)}), target)


def test_guard_runs_before_any_write_in_main():
    """Regression: the guard must precede the raw-file write, not sit between writes."""
    src = (Path(__file__).resolve().parents[1]
           / "scripts" / "collect_eu_enforcement_tracker.py").read_text()
    guard_at = src.index("guard_against_shrink(df, DATA_DIR")
    first_write = src.index("df.to_csv(raw_path")
    assert guard_at < first_write, "shrink guard must run before the first to_csv"
