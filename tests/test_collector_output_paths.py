"""Every EU-27 collector must write where assemble_eu_panel.py reads.

Added 2026-08-03 (end-to-end reproduction test, `private_notes/e2e_reproduction_test_2026-08-03.md`).

The failure being pinned: the 2026-05-03 pivot moved the EU-27 tree under `data/eu/`,
but four collectors kept writing to the pre-pivot paths (`data/eurostat/`, `data/wgi/`,
`data/lobbying/`, `data/corporate_presence/`). Re-running them created stray directories
and refreshed nothing; the panel then silently rebuilt from the stale committed files and
looked fine, which is the dangerous part. It survived the restructure and every later
staleness sweep because those swept markdown, not script defaults.
"""

import importlib.util
import os
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

# collector module -> subdirectory of data/eu it must own
COLLECTOR_DIRS = {
    "collect_eurostat": "eurostat",
    "collect_wgi": "wgi",
    "collect_lobbyfacts": "lobbying",
    "collect_sec_exhibit21": "corporate_presence",
    "collect_eu_enforcement_tracker": "enforcement",
    "collect_eu_transparency_register_history": "lobbying",
    "collect_eu_dpa_resources": "dpa_resources",
}


def _load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.parametrize("name,subdir", sorted(COLLECTOR_DIRS.items()))
def test_collector_writes_under_data_eu(name, subdir):
    mod = _load(name)
    got = Path(mod.DATA_DIR).resolve()
    assert got == (ROOT / "data" / "eu" / subdir).resolve(), (
        f"{name}.DATA_DIR is {got}, expected data/eu/{subdir}. "
        "A collector writing outside data/eu/ refreshes nothing the assembler reads."
    )


@pytest.mark.parametrize("name", sorted(COLLECTOR_DIRS))
def test_collector_honours_asds_data_dir_override(name, monkeypatch, tmp_path):
    """REPRODUCE.md documents ASDS_DATA_DIR; every collector must actually honour it."""
    monkeypatch.setenv("ASDS_DATA_DIR", str(tmp_path))
    mod = _load(name)
    assert Path(mod.DATA_DIR).resolve().is_relative_to(tmp_path.resolve()), (
        f"{name} ignored ASDS_DATA_DIR"
    )


def test_assembler_reads_the_directories_the_collectors_write():
    """The two halves of the contract, checked against each other rather than a constant."""
    src = (SCRIPTS / "assemble_eu_panel.py").read_text()
    assert 'DATA_DIR = BASE_DIR / "data" / "eu"' in src, (
        "assemble_eu_panel.py's data root moved; update COLLECTOR_DIRS to match"
    )
    for subdir in {"eurostat", "wgi", "lobbying", "corporate_presence", "enforcement"}:
        assert f'DATA_DIR / "{subdir}"' in src, (
            f"assembler no longer reads data/eu/{subdir}; collector mapping is stale"
        )


PRE_PIVOT = re.compile(r"\bdata/(wgi|eurostat|lobbying|corporate_presence|dpa_resources)/")


def test_no_collector_mentions_a_pre_pivot_path_anywhere_in_the_file():
    """Docstrings AND print statements AND comments — the whole file, every line.

    An earlier version of this test read only the first 1200 characters, which caught
    the module docstrings and nothing else. Five collectors still told the user
    "Done. Check data/wgi/ for output." from a print at the bottom of the file, long
    after DATA_DIR had been repointed. A replicator following that message looks in a
    directory the pipeline never writes and finds nothing.
    """
    stale = []
    for name in COLLECTOR_DIRS:
        for i, line in enumerate((SCRIPTS / f"{name}.py").read_text().splitlines(), 1):
            m = PRE_PIVOT.search(line)
            if m and "data/eu/" not in line:
                stale.append(f"{name}.py:{i}: {line.strip()[:70]}")
    assert not stale, "pre-pivot output paths still named in collector source:\n  " + "\n  ".join(stale)


def test_collectors_report_their_real_output_dir_not_a_hardcoded_string():
    """Prints should interpolate DATA_DIR so they cannot drift from it again."""
    offenders = []
    for name in COLLECTOR_DIRS:
        for i, line in enumerate((SCRIPTS / f"{name}.py").read_text().splitlines(), 1):
            s = line.strip()
            if s.startswith("print(") and "Check data/" in s:
                offenders.append(f"{name}.py:{i}")
    assert not offenders, ("these prints hardcode an output path instead of interpolating "
                           "DATA_DIR: " + ", ".join(offenders))
