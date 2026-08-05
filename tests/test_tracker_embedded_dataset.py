"""The Enforcement Tracker's embedded-dataset collection path.

Added 2026-08-03. The site stopped serving its table over XHR at some point before this
date and now renders server-side, inlining the whole dataset as a JSON array in a
<script> block. Every XHR-interception strategy therefore found nothing and the run fell
through to a Playwright DOM scrape that captures one page (50 rows against 3,082).

`fetch_embedded_dataset()` reads the inlined array. These tests pin its contract offline:
the key mapping, the fail-loud schema check, UTF-8 decoding, and summary carry-forward.
"""

import json
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from collect_eu_enforcement_tracker import (  # noqa: E402
    EMBEDDED_KEY_MAP,
    backfill_summaries,
    fetch_embedded_dataset,
)

# One record in the site's real shape, keys and all.
REC = {"e": 1844, "c": "IRELAND", "C": "Ireland", "F": "/flags/flag_ireland.png",
       "a": "Data Protection Authority of Ireland", "d": "2023-05-12", "y": "2023",
       "f": "1200000000", "p": "Meta Platforms Ireland Limited",
       "s": "Media, Telecoms and Broadcasting", "r": "Art. 46 (1) GDPR",
       "t": "Insufficient legal basis for data processing", "u": "https://example.org/x"}


class _Resp:
    def __init__(self, text, status=200):
        self._text, self.status_code, self.encoding = text, status, "ISO-8859-1"
    @property
    def text(self):
        # mimic requests: re-decode the underlying bytes using .encoding
        return self._text.encode("utf-8").decode(self.encoding, errors="replace")
    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(self.status_code)


class _Session:
    def __init__(self, text, status=200):
        self._r = _Resp(text, status)
    def get(self, *a, **k):
        return self._r


def _page(records, extra=""):
    return ("<html><script>var a=1;</script>"
            f"<script>{json.dumps(records)}</script>{extra}</html>")


def test_maps_the_sites_keys_to_canonical_columns():
    rows = fetch_embedded_dataset(session=_Session(_page([REC])))
    assert len(rows) == 1
    r = rows[0]
    assert r["etid"] == "ETid-1844"
    assert r["tracker_link"] == "https://www.enforcementtracker.com/ETid-1844"
    assert r["country"] == "IRELAND"                      # uppercase, for the ISO2 map
    assert r["controller"] == "Meta Platforms Ireland Limited"
    assert r["source_link"] == "https://example.org/x"    # real URL, not the anchor text
    assert r["summary"] is None                           # not inlined; backfilled later


def test_decodes_as_utf8_regardless_of_declared_charset():
    """Regression: the server declares no charset, so requests guessed latin-1 and every
    accented name arrived mojibaked -- 'Espana' as 'EspaA+-a'. Caught by diffing a fresh
    pull against the committed snapshot."""
    rec = dict(REC, p="Vodafone España, S.A.U.", a="Persónuvernd")
    rows = fetch_embedded_dataset(session=_Session(_page([rec])))
    assert rows[0]["controller"] == "Vodafone España, S.A.U."
    assert rows[0]["authority"] == "Persónuvernd"


def test_picks_the_largest_script_block():
    small = "<script>{\"not\":\"it\"}</script>"
    rows = fetch_embedded_dataset(session=_Session(_page([REC, dict(REC, e=2)], extra=small)))
    assert [r["etid"] for r in rows] == ["ETid-1844", "ETid-2"]


def test_fails_loud_when_a_mapped_key_disappears():
    """A partial parse is exactly the failure mode this path exists to avoid."""
    stripped = {k: v for k, v in REC.items() if k != "f"}     # drop the fine
    with pytest.raises(RuntimeError, match="missing expected keys"):
        fetch_embedded_dataset(session=_Session(_page([stripped])))


def test_tolerates_new_unrecognised_keys(capsys):
    rows = fetch_embedded_dataset(session=_Session(_page([dict(REC, z="new")])))
    assert len(rows) == 1
    assert "ignoring unrecognised keys" in capsys.readouterr().out


@pytest.mark.parametrize("page,reason", [
    ("<html>no scripts here</html>", "no inline"),
    ("<html><script>var x = 1;</script></html>", "not a JSON array"),
    ("<html><script>[not json</script></html>", "malformed"),
    ("<html><script>[]</script></html>", "empty array"),
])
def test_returns_none_rather_than_guessing(page, reason):
    assert fetch_embedded_dataset(session=_Session(page)) is None, reason


def test_returns_none_on_http_error():
    assert fetch_embedded_dataset(session=_Session(_page([REC]), status=503)) is None


def test_summaries_carry_forward_from_the_existing_snapshot(tmp_path):
    """A refresh must not lose narrative text the repo already holds."""
    prev = tmp_path / "enforcement_tracker.csv"
    pd.DataFrame({"etid": ["ETid-1844"], "summary": ["The Irish DPA fined Meta."]}).to_csv(prev, index=False)
    rows = [{"etid": "ETid-1844", "summary": None, "tracker_link": "x"},
            {"etid": "ETid-9999", "summary": None, "tracker_link": "y"}]
    out = backfill_summaries(rows, prev, fetch_new=False)
    assert out[0]["summary"] == "The Irish DPA fined Meta."
    assert out[1]["summary"] is None          # genuinely new, left blank when not fetching


def test_backfill_survives_a_missing_previous_snapshot(tmp_path):
    rows = [{"etid": "ETid-1", "summary": None, "tracker_link": "x"}]
    assert backfill_summaries(rows, tmp_path / "absent.csv", fetch_new=False)[0]["summary"] is None


def test_key_map_covers_every_canonical_column_the_pipeline_needs():
    canon = set(EMBEDDED_KEY_MAP.values()) - {"etid_num"}
    assert {"country", "authority", "date", "fine_eur", "controller",
            "sector", "articles", "violation_type", "source_link"} <= canon
