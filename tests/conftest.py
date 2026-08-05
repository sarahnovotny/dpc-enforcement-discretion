import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent  # ASDS_thesis/
sys.path.insert(0, str(REPO_ROOT / "scripts"))


# ---------------------------------------------------------------------------
# Orbis-aware skipping
#
# The Orbis exports under data/eu/orbis/ and data/ie/orbis/ are subscription
# data (Bureau van Dijk / Moody's, via the TCD/IReL licence) and are excluded
# from the public snapshot by scripts/build_public_snapshot.py. Everything
# derived from them ships; the raw exports and entity-level tidies do not.
#
# 38 tests read those inputs. Without this hook they fail with FileNotFoundError
# on the public snapshot, which reads as "this project is broken" when the real
# situation is "this part of the suite is not runnable without a subscription".
# A skip states that honestly and keeps the public-snapshot suite green.
#
# The hook fires only for a FileNotFoundError whose path sits under an `orbis`
# directory, so a genuine missing-file bug elsewhere still fails loudly. On the
# private archive, where the exports are present, it never fires and the suite
# reports the full 501 passed.
#
# This is deliberately a runtime hook rather than per-test skipif markers: all
# six affected modules are only partly Orbis-dependent (17/18, 9/12, 1/15, 1/8,
# 5/31, 5/15), so module-level marks would over-skip, and per-test marks would
# need hand-maintaining as tests are added.
# ---------------------------------------------------------------------------

_ORBIS_DIR_PARTS = {"orbis"}


def _orbis_path(exc: FileNotFoundError) -> str | None:
    """Return the offending path if it lives under an `orbis` directory."""
    for candidate in (getattr(exc, "filename", None), getattr(exc, "filename2", None)):
        if not candidate:
            continue
        parts = {p.lower() for p in Path(str(candidate)).parts}
        if parts & _ORBIS_DIR_PARTS:
            return str(candidate)
    return None


def _skip_if_orbis(exc: FileNotFoundError) -> None:
    path = _orbis_path(exc)
    if path is not None:
        pytest.skip(
            "Orbis input not present — subscription data, excluded from the "
            f"public snapshot (see REPRODUCE.md Part 4): {path}"
        )


@pytest.hookimpl(wrapper=True)
def pytest_runtest_setup(item):
    try:
        return (yield)
    except FileNotFoundError as exc:
        _skip_if_orbis(exc)
        raise


@pytest.hookimpl(wrapper=True)
def pytest_runtest_call(item):
    try:
        return (yield)
    except FileNotFoundError as exc:
        _skip_if_orbis(exc)
        raise
