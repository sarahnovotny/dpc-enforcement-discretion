"""Tests for collect_lobbying_ie.py — pure aggregation functions only.
All tests run offline (no network); live collection is exercised via main().
"""
import pandas as pd
import collect_lobbying_ie as lob


RECS = [
    {"firm": "meta", "year": 2022, "dpo_name": "Minister for Enterprise",
     "dpo_role": "Minister"},
    {"firm": "meta", "year": 2022, "dpo_name": "Secretary General, D/Taoiseach",
     "dpo_role": "Secretary General"},
    {"firm": "meta", "year": 2022, "dpo_name": "Minister for Enterprise",
     "dpo_role": "Minister"},  # duplicate official, same period
]


def test_count_returns():
    assert lob.count_returns(RECS) == 3


def test_senior_reach_distinct():
    # two distinct senior officials despite 3 records
    assert lob.senior_reach(RECS) == 2


def test_firm_period_rows():
    rows = lob.firm_period_rows(RECS, "meta")
    r = [x for x in rows if x["year"] == 2022][0]
    assert r["iv4_lobby_activity"] == 3 and r["iv5_lobby_reach"] == 2
    assert r["firm_id"] == "meta"


# --- is_senior -------------------------------------------------------------

def test_is_senior_matches_and_rejects():
    assert lob.is_senior("Minister")
    assert lob.is_senior("Minister of State")          # substring 'minister'
    assert lob.is_senior("Secretary General")
    assert lob.is_senior("Special Adviser")
    assert lob.is_senior("Special Advisor")
    assert not lob.is_senior("TD")
    assert not lob.is_senior("Assistant Secretary")    # not 'secretary general'
    assert not lob.is_senior("Taoiseach")              # not in locked set


# --- year_of / slim_return -------------------------------------------------

RAW_RETURN = {
    "Id": 555,
    "LobbyistId": 1427,
    "Lobbyist": {"Name": "Google Ireland Limited", "NameForUrl": "google-ireland",
                 "CompanyRegistrationNumber": "368047"},
    "Period": {"Id": 30, "StartDate": "2022-09-01T00:00:00+00:00",
               "EndDate": "2022-12-31T00:00:00+00:00"},
    "SubjectMatterName": "Legislation",
    "PublicPolicyAreaName": "Justice",
    "NilReturn": False, "CeasedLobbying": False, "IsPublished": True,
    "Dpos": [
        {"Dpo": {"Name": "Jane Minister", "JobTitle": "Minister", "PublicBody": "DETE"}},
        {"Dpo": {"Name": "Joe TD", "JobTitle": "TD", "PublicBody": "Oireachtas"}},
    ],
}


def test_year_of():
    assert lob.year_of(RAW_RETURN) == 2022
    assert lob.year_of({"Period": {"EndDate": ""}}) is None


def test_slim_return_shape():
    s = lob.slim_return(RAW_RETURN)
    assert s["return_id"] == 555
    assert s["lobbyist_name"] == "Google Ireland Limited"
    assert s["year"] == 2022
    assert len(s["dpos"]) == 2
    assert s["dpos"][0] == {"dpo_name": "Jane Minister", "dpo_role": "Minister",
                            "public_body": "DETE"}


# --- firm_year_ivs (spec IV4 = distinct returns; IV5 = distinct seniors) ----

def _slim(rid, year, dpos):
    return {"return_id": rid, "year": year, "dpos": dpos}


def test_firm_year_ivs_counts_distinct_returns_and_seniors():
    returns = [
        _slim(1, 2022, [{"dpo_name": "Jane Minister", "dpo_role": "Minister"},
                        {"dpo_name": "Sam SG", "dpo_role": "Secretary General"}]),
        _slim(2, 2022, [{"dpo_name": "Jane Minister", "dpo_role": "Minister"},  # dup senior
                        {"dpo_name": "Joe TD", "dpo_role": "TD"}]),            # not senior
        _slim(3, 2019, [{"dpo_name": "Ann Adviser", "dpo_role": "Special Adviser"}]),
    ]
    rows = {r["year"]: r for r in lob.firm_year_ivs(returns, "alphabet")}
    # 2022: two distinct returns (1,2); two distinct seniors (Jane, Sam)
    assert rows[2022]["iv4_lobby_activity"] == 2
    assert rows[2022]["iv5_lobby_reach"] == 2
    # 2019: one return, one senior
    assert rows[2019]["iv4_lobby_activity"] == 1
    assert rows[2019]["iv5_lobby_reach"] == 1
    # a year with no returns is still emitted as observed zero
    assert rows[2025]["iv4_lobby_activity"] == 0
    assert rows[2025]["iv5_lobby_reach"] == 0
    assert rows[2022]["firm_id"] == "alphabet"


# --- control-firm extension (spec 2026-07-03 §2) ----------------------------

def test_control_map_contract():
    assert set(lob.CONTROL_FIRM_ORG_NAMES) == {"boi", "viec", "vodafone_ie", "centric"}
    # non-registrants have an empty org list AND a non-filer query list
    for fid, orgs in lob.CONTROL_FIRM_ORG_NAMES.items():
        if not orgs:
            assert fid in lob.CONTROL_NON_FILER_QUERIES and lob.CONTROL_NON_FILER_QUERIES[fid]
    # no firm_id collision with the Big Tech map
    assert set(lob.CONTROL_FIRM_ORG_NAMES).isdisjoint(set(lob.FIRM_ORG_NAMES))


def test_write_rows_csv(tmp_path):
    rows = [{"firm_id": "boi", "year": 2020, "iv4_lobby_activity": 2,
             "iv5_lobby_reach": 1}]
    out = tmp_path / "x.csv"
    lob.write_rows_csv(rows, out)
    text = out.read_text().splitlines()
    assert text[0] == "firm_id,year,iv4_lobby_activity,iv5_lobby_reach"
    assert text[1] == "boi,2020,2,1"


# --- fetch_org_returns pagination (regression: currentPage is 1-INDEXED) ----
# Live-verified 2026-07-03 (lobbyist='Vodafone Ireland', Total=290):
# currentPage=0 and currentPage=1 return IDENTICAL data (the first page);
# real pages are 1..ceil(Total/pageSize); pages beyond that return no Data.
# The pre-fix collector started at page=0, fetched the first page twice, and
# stopped early — silently dropping the NEWEST returns (server sort is
# oldest-first) for any registrant with Total > pageSize.

class _FakeResp:
    def __init__(self, payload):
        self._payload = payload

    def raise_for_status(self):
        pass

    def json(self):
        return self._payload


class _FakeSearchSession:
    """Simulates api.lobbying.ie/api/Search 1-indexed pagination.

    Total=250 records served on pages 1/2/3 (100/100/50); currentPage=0
    aliases page 1 (the live server quirk); pages > 3 return no Data.
    """

    def __init__(self, records):
        self.total = len(records)
        self._pages = {
            1: records[:100], 2: records[100:200], 3: records[200:],
        }
        self.pages_requested: list[int] = []

    def get(self, url, params=None, headers=None, timeout=None):
        page = params["currentPage"]
        self.pages_requested.append(page)
        data = self._pages.get(1 if page == 0 else page, [])
        return _FakeResp({"Total": self.total, "Data": data})


def _fake_record(i, name="Acme Ltd"):
    return {"Id": i, "Lobbyist": {"Name": name},
            "Period": {"EndDate": "2022-12-31T00:00:00+00:00"}}


def test_fetch_org_returns_paginates_one_indexed():
    session = _FakeSearchSession([_fake_record(i) for i in range(250)])
    out = lob.fetch_org_returns(session, "Acme Ltd")
    assert 0 not in session.pages_requested       # page 0 must never be requested
    assert session.pages_requested == [1, 2, 3]   # all real pages, no extras
    assert len(out) == 250                        # every raw record consumed
    assert len({r["Id"] for r in out}) == 250     # no first-page duplicates


def test_fetch_org_returns_stop_counts_raw_not_filtered_rows():
    # 10 foreign-name rows scattered in: the client-side exact-name filter
    # drops them, but the STOP arithmetic must count RAW fetched rows, so the
    # loop still ends after page 3 without requesting an empty page 4.
    records = [_fake_record(i, name="Other Org" if i % 25 == 0 else "Acme Ltd")
               for i in range(250)]
    session = _FakeSearchSession(records)
    out = lob.fetch_org_returns(session, "Acme Ltd")
    assert session.pages_requested == [1, 2, 3]
    assert len(out) == 240                        # foreign rows filtered out
    assert all(r["Lobbyist"]["Name"] == "Acme Ltd" for r in out)


def test_fetch_org_returns_raises_on_pagination_shortfall():
    # If the server stops serving data before Total is reached, fail loud
    # rather than silently writing a truncated corpus.
    import pytest
    session = _FakeSearchSession([_fake_record(i) for i in range(250)])
    session._pages.pop(3)                         # page 3 now returns no Data
    with pytest.raises(RuntimeError, match="shortfall"):
        lob.fetch_org_returns(session, "Acme Ltd")


# ---------------------------------------------------------------------------
# Client-field supplementary pull (Moderate 23) ------------------------------
# Consultancy-filed returns list the firm in the payload's Clients[] field
# (a list of {"Name": ..., ...} dicts), not Lobbyist.Name — the registrant
# pull above never searches that field, so consultancy-intermediated
# lobbying on a firm's behalf is invisible to iv4/iv5. This section covers
# the supplementary channel: _client_search_params (pinned param shape),
# _client_queryText_params (the live-request builder — see its docstring for
# why: the API's `client` param takes a numeric Client-record ID, not a name
# string, live-verified 2026-07-06), fetch_org_returns_by_client (paginate +
# exact-match filter on Clients[].Name, deduped across query tokens), the
# dedup-against-registrant-pull split, and write_rows_csv genericised to
# also emit the iv4_client/iv5_client column shape.
# ---------------------------------------------------------------------------

def test_client_search_params_use_client_not_lobbyist():
    p = lob._client_search_params("Google Ireland Limited", page=1)
    assert p["client"] == "Google Ireland Limited" and p["lobbyist"] == ""
    assert p["currentPage"] == 1  # 1-indexed (entry 47)


def test_client_pull_does_not_touch_headline_columns(tmp_path):
    # write_rows_csv on client rows produces iv4_client/iv5_client, never iv4_lobby_activity
    rows = [{"firm_id": "alphabet", "year": 2024, "iv4_client": 3, "iv5_client": 2}]
    out = tmp_path / "c.csv"
    lob.write_rows_csv(rows, out)
    df = pd.read_csv(out)
    assert "iv4_lobby_activity" not in df.columns
    assert list(df.columns) == ["firm_id", "year", "iv4_client", "iv5_client"]


def test_write_rows_csv_headline_shape_unaffected():
    # the original registrant-pull row shape must still round-trip exactly
    # (byte-identical-CSV requirement for lobbying_bigtech/controls.csv)
    rows = [{"firm_id": "boi", "year": 2020, "iv4_lobby_activity": 2,
             "iv5_lobby_reach": 1}]
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        out = __import__("pathlib").Path(d) / "x.csv"
        lob.write_rows_csv(rows, out)
        text = out.read_text().splitlines()
    assert text[0] == "firm_id,year,iv4_lobby_activity,iv5_lobby_reach"
    assert text[1] == "boi,2020,2,1"


def test_client_queryText_params_shape():
    p = lob._client_queryText_params("Google", page=2)
    assert p["queryText"] == "Google"
    assert p["client"] == "" and p["lobbyist"] == ""
    assert p["currentPage"] == 2


def test_client_match_names_uses_org_names_when_present():
    # a filer's client-side match set is its own registered lobbyist name(s)
    # (a firm can be a direct registrant AND separately named as a
    # consultancy's client under the same legal name)
    names = lob._client_match_names("alphabet", lob.FIRM_ORG_NAMES, lob.NON_FILER_QUERIES)
    assert names == ["Google Ireland Limited"]


def test_client_match_names_falls_back_to_non_filer_queries():
    # a confirmed non-registrant has no org_names; fall back to its
    # non-filer confirmation name variants as the best-attested client name
    names = lob._client_match_names("booking", lob.FIRM_ORG_NAMES, lob.NON_FILER_QUERIES)
    assert set(names) == {"Booking", "Booking.com", "Priceline"}


def test_client_match_names_includes_audit_attested_extras():
    # CRO-audit-attested client-name variants (CLIENT_EXTRA_MATCH_NAMES) are
    # appended: return 93149 (Q4PR, 2022) names bytedance's IE entity as
    # client "TIKTOK TECHNOLOGY LIMITED" (Cro 635755), which the registrant
    # name "TikTok" alone does not exact-match.
    names = lob._client_match_names("bytedance", lob.FIRM_ORG_NAMES, lob.NON_FILER_QUERIES)
    assert "TikTok" in names
    assert "TikTok Technology Limited" in names


def test_split_by_dedup_excludes_registrant_pull_ids():
    returns = [{"return_id": 1}, {"return_id": 2}, {"return_id": 3}]
    additional, overlap = lob._split_by_dedup(returns, existing_ids={2, 3, 99})
    assert additional == [{"return_id": 1}]
    assert overlap == 2


def test_slim_return_captures_clients_field():
    raw = dict(RAW_RETURN)
    raw["Clients"] = [{"Name": "GOOGLE IRELAND LIMITED", "Cro": "368047", "Id": 263}]
    s = lob.slim_return(raw)
    assert s["clients"] == [{"name": "GOOGLE IRELAND LIMITED",
                             "cro": "368047", "client_id": 263}]


def test_slim_return_clients_defaults_empty():
    s = lob.slim_return(RAW_RETURN)   # RAW_RETURN has no "Clients" key
    assert s["clients"] == []


# --- fetch_org_returns_by_client: pagination + exact-match + token dedup ----

def _fake_client_record(i, client_name="Google Ireland Limited", lobbyist_name="Ryan Meade"):
    return {"Id": i, "Lobbyist": {"Name": lobbyist_name},
            "Period": {"EndDate": "2022-12-31T00:00:00+00:00"},
            "Clients": [{"Name": client_name}]}


class _FakeClientSession:
    """Simulates api.lobbying.ie/api/Search queried via queryText tokens.

    Each token maps to its own small record set (mirrors the live discovery
    that queryText is an OR-tokenized full-text search, so the two brand
    tokens for one firm surface overlapping-but-not-identical result sets).
    """

    def __init__(self, token_records: dict[str, list[dict]]):
        self._token_records = token_records
        self.requested_tokens: list[str] = []

    def get(self, url, params=None, headers=None, timeout=None):
        token = params["queryText"]
        page = params["currentPage"]
        self.requested_tokens.append(token)
        records = self._token_records.get(token, [])
        total = len(records)
        pages = {1: records[:100], 2: records[100:]}
        data = pages.get(1 if page == 0 else page, [])
        return _FakeResp({"Total": total, "Data": data})


def test_fetch_org_returns_by_client_filters_and_dedups_across_tokens():
    # Id 10 surfaces under BOTH tokens (e.g. "Meta" and "Facebook" queryText
    # hits) but must be counted once; Id 11 is a false-positive full-text hit
    # (client-side filter drops it because its Clients[] names a different
    # org); Id 12 only shows up under the second token.
    session = _FakeClientSession({
        "Meta": [
            _fake_client_record(10, client_name="Meta Platforms Ireland Ltd"),
            _fake_client_record(11, client_name="Some Other Company"),
        ],
        "Facebook": [
            _fake_client_record(10, client_name="Meta Platforms Ireland Ltd"),
            _fake_client_record(12, client_name="Meta Platforms Ireland Ltd"),
        ],
    })
    out = lob.fetch_org_returns_by_client(
        session, "Meta Platforms Ireland Ltd", query_tokens=["Meta", "Facebook"]
    )
    assert {r["Id"] for r in out} == {10, 12}
    assert set(session.requested_tokens) == {"Meta", "Facebook"}


def test_fetch_org_returns_by_client_defaults_query_tokens_to_client_name():
    session = _FakeClientSession({
        "Pinterest": [_fake_client_record(20, client_name="Pinterest")],
    })
    out = lob.fetch_org_returns_by_client(session, "Pinterest")
    assert {r["Id"] for r in out} == {20}


def test_fetch_org_returns_by_client_raises_on_pagination_shortfall():
    import pytest

    class _ShortfallSession:
        def get(self, url, params=None, headers=None, timeout=None):
            return _FakeResp({"Total": 5, "Data": []})  # never actually delivers

    with pytest.raises(RuntimeError, match="shortfall"):
        lob.fetch_org_returns_by_client(_ShortfallSession(), "Acme", query_tokens=["Acme"])


# --- CRO-number recall audit (Mod 23 fix round) ------------------------------
# The raw Clients[] payload carries a `Cro` field (e.g. Google Ireland's
# client record shows Cro "368047"). The audit backstops the name-match
# filter: any fetched candidate whose client Cro belongs to a panel firm but
# was NOT captured by that firm's name filter is a recall miss = hard error.

def test_norm_cro():
    assert lob._norm_cro("368047") == "368047"
    assert lob._norm_cro("076941") == "76941"     # leading zeros stripped
    assert lob._norm_cro(" 368047 ") == "368047"  # non-digits stripped
    assert lob._norm_cro("") is None
    assert lob._norm_cro(None) is None
    assert lob._norm_cro("RC000206") == "206"     # digits-only projection


def test_known_cro_map_built_from_repo_data():
    m = lob.known_cro_map()
    # Big Tech side: Orbis backbone IE BvD IDs (IE-prefixed = CRO numbers)
    assert m["368047"] == "alphabet"      # Google Ireland Limited IE368047
    assert m["76941"] == "apple"          # Apple Operations Intl IE076941 (zero-stripped)
    assert m["256796"] == "microsoft"     # Microsoft Ireland Operations IE256796
    assert m["462932"] == "meta"          # Meta Platforms Ireland IE462932
    # controls side: cohort_orbis_ids.csv IE-prefixed operating/GUO IDs
    assert m["593672"] == "boi"           # Bank of Ireland Group plc IE593672
    assert m["473446"] == "centric"       # Centric Health Primary Care IE473446
    assert m["651489"] == "viec"          # VIEC Holdings IE651489
    assert m["326967"] == "vodafone_ie"   # Vodafone Ireland IE326967
    # documented manual addition: LinkedIn Ireland (CRO 477441) -> microsoft
    assert m["477441"] == "microsoft"
    # every mapped firm_id must be a known panel/control firm
    known_firms = set(lob.FIRM_ORG_NAMES) | set(lob.CONTROL_FIRM_ORG_NAMES)
    assert set(m.values()) <= known_firms


def _slim_client_row(rid, client_name, cro, year=2022):
    return {"return_id": rid, "year": year, "dpos": [],
            "clients": [{"name": client_name, "cro": cro, "client_id": None}]}


def test_cro_recall_audit_raises_on_cro_matched_name_missed():
    import pytest
    # Cro 368047 = Google Ireland Limited (alphabet), but the client Name is
    # a variant the name filter does not know -> the row is absent from
    # alphabet's matched set -> hard error, not a warning.
    candidates = {"alphabet": [
        _slim_client_row(900, "Google Irl. Ltd (variant)", "368047"),
    ]}
    with pytest.raises(RuntimeError, match="recall"):
        lob.cro_recall_audit(candidates, {"alphabet": set()}, lob.known_cro_map())


def test_cro_recall_audit_passes_when_row_is_name_matched():
    candidates = {"alphabet": [
        _slim_client_row(901, "Google Ireland Limited", "368047"),
        _slim_client_row(902, "Unrelated Org", ""),          # blank Cro: skipped
        _slim_client_row(903, "Another Org", "999999999"),   # unknown Cro: skipped
    ]}
    n = lob.cro_recall_audit(candidates, {"alphabet": {901}}, lob.known_cro_map())
    assert n == 3   # every fetched candidate row is checked


def test_cro_recall_audit_catches_cross_firm_miss():
    import pytest
    # a row fetched under alphabet's tokens carrying MICROSOFT's CRO must be
    # checked against microsoft's matched set, not alphabet's
    candidates = {"alphabet": [
        _slim_client_row(910, "MSFT Ireland (variant)", "256796"),
    ]}
    with pytest.raises(RuntimeError, match="microsoft"):
        lob.cro_recall_audit(candidates, {"alphabet": set(), "microsoft": set()},
                             lob.known_cro_map())


def test_cro_recall_audit_passes_on_committed_corpus():
    # The committed client-channel corpus must itself audit clean: every row
    # in returns_raw_client/<firm>.json was name-matched into that firm, so
    # treating each corpus as its own candidate+matched set must pass. Also
    # asserts the check is non-vacuous (at least one committed row carries a
    # CRO that is in the known map — e.g. alphabet's Google rows, Cro 368047).
    import json
    corpus_dir = lob.CLIENT_RAW_DIR
    candidates, matched = {}, {}
    n_known_cro_rows = 0
    cro_map = lob.known_cro_map()
    for p in sorted(corpus_dir.glob("*.json")):
        firm_id = p.stem
        rows = json.loads(p.read_text())
        candidates[firm_id] = rows
        matched[firm_id] = {r["return_id"] for r in rows}
        for r in rows:
            if any(lob._norm_cro(c.get("cro")) in cro_map for c in r["clients"]):
                n_known_cro_rows += 1
    n = lob.cro_recall_audit(candidates, matched, cro_map)
    assert n == sum(len(v) for v in candidates.values())
    assert n_known_cro_rows > 0   # non-vacuous: real CRO-mapped rows audited
