"""Collect lobbying.ie returns for the Big Tech panel + control cohort →
IV4 (return count) and IV5 (distinct senior designated public officials
lobbied). Scope: 13 Big Tech firms + 4 control-cohort firms (boi, viec,
vodafone_ie, centric).

=== Reproducible, standalone, no browser/auth required (2026-07-02) ===

The June 2026 note that the register was "not externally scriptable" was wrong
about the *host*: it probed `www.lobbying.ie/api/...` (the AngularJS SPA host,
which 404s) instead of the real public JSON API at **`api.lobbying.ie`**. That
API is reachable with a plain HTTP GET — no EZproxy, no login, no CDP browser —
so this collector is fully self-contained and re-runnable by anyone.

Endpoints used (all public, verified 2026-07-02):
  GET api.lobbying.ie/api/LobbyistSearch/Get?name=<str>
      → {Results:[{Id,Name}], TotalResults}   — resolve org identities
  GET api.lobbying.ie/api/Search?lobbyist=<exact org name>&pageSize=<n>&currentPage=<p>&...
      → {Total, Data:[<return>...]}            — server-side EXACT-name filter
      (verified: lobbyist='Google Ireland Limited' → Total 95, every row Google)

Reproducibility contract:
  * The firm→registered-org-name map (FIRM_ORG_NAMES) is committed below and is
    the sole filter spec. Every pulled record is additionally re-checked
    client-side against that name set (defensive; the server filter is trusted
    but verified).
  * Non-filers are confirmed by asserting BOTH LobbyistSearch and Search return
    zero rows across a documented list of name variants (NON_FILER_QUERIES).
    lobbying.ie is a complete statutory register, so a confirmed non-registrant
    is an OBSERVED zero (iv4=iv5=0), not missing data — distinct from the
    Orbis-side deferred NaNs.
  * main() writes, all pull-date-stamped for provenance:
      data/ie/lobbying_ie/returns_raw/<firm_id>.json  (slim per-firm returns)
      data/ie/lobbying_ie/lobbying_bigtech.csv         (firm_id,year,iv4,iv5; 13 firms)
      data/ie/lobbying_ie/lobbying_controls.csv        (firm_id,year,iv4,iv5; 4 control firms)
      data/ie/lobbying_ie/pull_manifest.json           (per-firm names + Totals)

IV definitions (spec §6):
  IV4 iv4_lobby_activity = count of DISTINCT returns filed per firm-year.
  IV5 iv5_lobby_reach    = count of DISTINCT senior DPOs (Ministers, Secretaries
                           General, Special Advisers) named per firm-year.
"""

from __future__ import annotations

import json
import time
from collections import defaultdict
from pathlib import Path
from typing import Any

BASE = Path(__file__).resolve().parent.parent
LOBBY_DIR = BASE / "data" / "ie" / "lobbying_ie"
RAW_DIR = LOBBY_DIR / "returns_raw"
OUT_CSV = LOBBY_DIR / "lobbying_bigtech.csv"
MANIFEST = LOBBY_DIR / "pull_manifest.json"
OUT_CTRL_CSV = LOBBY_DIR / "lobbying_controls.csv"

API_HOST = "https://api.lobbying.ie"
SEARCH_URL = f"{API_HOST}/api/Search"
LOBBYIST_SEARCH_URL = f"{API_HOST}/api/LobbyistSearch/Get"
HTTP_HEADERS = {"Accept": "application/json", "User-Agent": "asds-thesis-research/1.0"}
PAGE_SIZE = 100
REQUEST_PAUSE_S = 0.3  # politeness between requests

PANEL_YEARS = list(range(2018, 2026))  # 2018–2025 inclusive

# ---------------------------------------------------------------------------
# Regulation of Lobbying Act 2015 — senior designated public official (DPO)
# categories (spec §6). Matched as substrings against the DPO job-title text.
# ---------------------------------------------------------------------------
SENIOR_DPO_PATTERNS: list[str] = [
    "minister",
    "secretary general",
    "special adviser",
    "special advisor",
]

# ---------------------------------------------------------------------------
# Firm → lobbying.ie registered organisation name(s).  RESOLVED 2026-07-02 via
# LobbyistSearch/Get; multiple entries capture renames/predecessor names and
# affiliated registrant entities.  This map is the committed, reproducible
# filter spec.  Empty list = confirmed non-registrant (observed zero).
# ---------------------------------------------------------------------------
FIRM_ORG_NAMES: dict[str, list[str]] = {
    "alphabet":  ["Google Ireland Limited"],
    "apple":     ["Apple Distribution International",
                  "Apple Distribution International Ltd."],
    "amazon":    ["Amazon Web Services",
                  "Amazon Ireland Support Services Limited",
                  "Amazon UK Services Ltd."],
    "meta":      ["Meta Platforms Ireland Ltd", "Facebook Ireland Limited"],
    "microsoft": ["Microsoft Ireland Operations Ltd"],
    "bytedance": ["TikTok"],
    "xcorp":     ["Twitter International Company"],
    "roadget":   ["Infinite Styles Ecommerce Limited T/A SHEIN"],
    # Confirmed non-registrants (observed zero) — see NON_FILER_QUERIES:
    "booking":   [],
    "pinterest": [],
    "snap":      [],
    "alibaba":   [],
    # Registered, but has filed nothing. "Whaleco Technology Limited"
    # (LobbyistSearch Id 9242) appeared on the register between the 2026-07-03
    # pull, which confirmed pdd absent under every variant, and 2026-08-05, and
    # has zero returns. IV4 counts returns and IV5 counts senior contacts, so
    # both stay observed zero for every panel year — firm_year_ivs emits a row
    # per year regardless, so the values are unchanged by this reclassification.
    # Kept in this position deliberately: pull_group iterates insertion order,
    # so moving the key would reorder the emitted CSV rows for no gain.
    "pdd":       ["Whaleco Technology Limited"],
}

# Extra name variants searched to CONFIRM a firm has no registration at all.
# If any of these ever returns a match, main() fails loud so the map is revisited.
NON_FILER_QUERIES: dict[str, list[str]] = {
    "booking":   ["Booking", "Booking.com", "Priceline"],
    "pinterest": ["Pinterest"],
    "snap":      ["Snap Inc", "Snapchat", "Snap Group"],
    "alibaba":   ["Alibaba", "AliExpress"],
    # "pdd" sat here until 2026-08-05, when this guard fired on it for real:
    # Whaleco Technology Limited had registered. It is now carried in
    # FIRM_ORG_NAMES as a registrant with zero returns, so the guard no longer
    # applies to it. The guard behaved correctly and is unchanged.
}

# ---------------------------------------------------------------------------
# Control-cohort firms (spec 2026-07-03 §2). Same reproducibility contract as
# FIRM_ORG_NAMES. Names RESOLVED LIVE via LobbyistSearch/Get on 2026-07-03;
# empty list = confirmed non-registrant (observed zero via confirm_non_filer).
#   boi: LobbyistSearch("Bank of Ireland") returned two registrant identities —
#     "The Governor and Company of the Bank of Ireland" (Id 1449, 0 returns)
#     and "Bank of Ireland Group plc" (Id 2982, 93 returns, active 2015-2026).
#     Both kept, matching the FIRM_ORG_NAMES multi-variant convention.
#   viec: LobbyistSearch("VIEC") -> "VIEC Ltd" (Id 8003, 7 returns, 2024-2026).
#   vodafone_ie: LobbyistSearch("Vodafone") -> "Vodafone Ireland" (Id 556,
#     290 returns, 2015+).
#   centric: LobbyistSearch("Centric"/"Centric Health"/"Primacare") all empty
#     -> confirmed non-registrant.
# ---------------------------------------------------------------------------
CONTROL_FIRM_ORG_NAMES: dict[str, list[str]] = {
    "boi":         ["The Governor and Company of the Bank of Ireland",
                     "Bank of Ireland Group plc"],
    "viec":        ["VIEC Ltd"],
    "vodafone_ie": ["Vodafone Ireland"],
    "centric":     [],
}
CONTROL_NON_FILER_QUERIES: dict[str, list[str]] = {
    "centric": ["Centric Health", "Primacare", "Centric"],
}


# ---------------------------------------------------------------------------
# Pure aggregation functions (pinned by tests; no network dependency)
# ---------------------------------------------------------------------------

def is_senior(role: str) -> bool:
    """True if a DPO job-title text denotes a senior official (spec §6)."""
    r = str(role).lower()
    return any(p in r for p in SENIOR_DPO_PATTERNS)


def count_returns(records: list[dict[str, Any]]) -> int:
    """Return the number of lobbying records (one per DPO contact)."""
    return len(records)


def senior_reach(records: list[dict[str, Any]]) -> int:
    """Return count of DISTINCT senior DPOs across all records.

    'Senior' means the dpo_role contains a term from SENIOR_DPO_PATTERNS
    (Minister, Secretary General, Special Adviser/Advisor).  Duplicates
    (same dpo_name appearing multiple times) are counted once.
    """
    seen: set[str] = set()
    for r in records:
        if is_senior(r.get("dpo_role", "")):
            seen.add(str(r.get("dpo_name", "")).strip().lower())
    return len(seen)


def firm_period_rows(
    records: list[dict[str, Any]], firm_id: str
) -> list[dict[str, Any]]:
    """Aggregate DPO-contact records by year → one row per year.

    NOTE: this counts records (DPO contacts), not distinct returns; it is the
    generic contact-granularity helper retained for the pure-function tests.
    The panel IV4 (count of *returns*) is built by firm_year_ivs() below, which
    de-duplicates on return id.
    """
    by_year: dict[int, list[dict]] = defaultdict(list)
    for r in records:
        by_year[int(r["year"])].append(r)
    return [
        {
            "firm_id": firm_id,
            "year": y,
            "iv4_lobby_activity": count_returns(rs),
            "iv5_lobby_reach": senior_reach(rs),
        }
        for y, rs in sorted(by_year.items())
    ]


def firm_year_ivs(
    slim_returns: list[dict[str, Any]],
    firm_id: str,
    years: list[int] = PANEL_YEARS,
) -> list[dict[str, Any]]:
    """Build spec IV4/IV5 rows for one firm across *years*.

    slim_returns: output of slim_return() — each has 'year', 'return_id', and
    'dpos' (list of {dpo_name, dpo_role}).  IV4 = distinct return ids per year;
    IV5 = distinct senior DPO names per year.  A row is emitted for EVERY year
    in *years* (0 where the firm filed nothing that year) so the register's
    completeness is reflected as observed zeros, not missing rows.
    """
    ret_ids: dict[int, set] = defaultdict(set)
    seniors: dict[int, set] = defaultdict(set)
    for r in slim_returns:
        y = r["year"]
        if y not in years:
            continue
        ret_ids[y].add(r["return_id"])
        for dp in r.get("dpos", []):
            if is_senior(dp.get("dpo_role", "")):
                seniors[y].add(str(dp.get("dpo_name", "")).strip().lower())
    return [
        {
            "firm_id": firm_id,
            "year": y,
            "iv4_lobby_activity": len(ret_ids.get(y, ())),
            "iv5_lobby_reach": len(seniors.get(y, ())),
        }
        for y in years
    ]


# ---------------------------------------------------------------------------
# Record projection (semi-pure; input is one raw API return dict)
# ---------------------------------------------------------------------------

def year_of(raw_return: dict) -> int | None:
    """Reporting year of a return = the year of its period EndDate."""
    period = raw_return.get("Period") or {}
    end = period.get("EndDate") or ""
    return int(end[:4]) if end[:4].isdigit() else None


def slim_return(raw_return: dict) -> dict[str, Any]:
    """Project one raw API return to the slim, committed shape.

    Keeps only what IV4/IV5 + provenance need; drops the large nested payload.
    """
    dpos = []
    for dp in (raw_return.get("Dpos") or []):
        d = dp.get("Dpo") or {}
        dpos.append({
            "dpo_name": d.get("Name"),
            "dpo_role": d.get("JobTitle"),
            "public_body": d.get("PublicBody"),
        })
    lob = raw_return.get("Lobbyist") or {}
    # Clients[] (Mod 23): populated on consultancy-filed returns — the
    # payload field the registrant-name pull never searches (peer-review
    # Moderate 23). Captured here so fetch_org_returns_by_client's exact-
    # match filter and the committed returns_raw_client/<firm>.json corpus
    # both have it available. `cro` + `client_id` (Mod 23 fix round): the
    # client record's company registration number and register-internal
    # Client.Id — `cro` feeds the CRO-number recall audit (cro_recall_audit).
    clients = [
        {"name": c.get("Name"), "cro": c.get("Cro"), "client_id": c.get("Id")}
        for c in (raw_return.get("Clients") or [])
    ]
    return {
        "return_id": raw_return.get("Id"),
        "lobbyist_id": raw_return.get("LobbyistId"),
        "lobbyist_name": lob.get("Name"),
        "lobbyist_name_for_url": lob.get("NameForUrl"),
        "company_reg_no": lob.get("CompanyRegistrationNumber"),
        "period_id": (raw_return.get("Period") or {}).get("Id"),
        "period_start": (raw_return.get("Period") or {}).get("StartDate"),
        "period_end": (raw_return.get("Period") or {}).get("EndDate"),
        "year": year_of(raw_return),
        "subject_matter": raw_return.get("SubjectMatterName"),
        "public_policy_area": raw_return.get("PublicPolicyAreaName"),
        "nil_return": raw_return.get("NilReturn"),
        "ceased_lobbying": raw_return.get("CeasedLobbying"),
        "is_published": raw_return.get("IsPublished"),
        "dpos": dpos,
        "clients": clients,
    }


# ---------------------------------------------------------------------------
# Network layer (isolated; not unit-tested — exercised by main())
# ---------------------------------------------------------------------------

def _search_params(lobbyist_name: str, page: int) -> dict[str, Any]:
    return {
        "currentPage": page, "pageSize": PAGE_SIZE,
        "queryText": "", "subjectMatters": "", "subjectMatterAreas": "",
        "publicBodys": "", "jobTitles": "", "returnDateFrom": "", "returnDateTo": "",
        "period": "", "dpo": "", "client": "", "responsible": "",
        "lobbyist": lobbyist_name, "lobbyistId": "",
    }


def _paged_search(session, params_fn, label: str = "") -> list[dict]:
    """Page the Search API using *params_fn(page) -> params dict*; return ALL
    raw returns across pages, UNFILTERED (callers apply their own name-match
    filter — see fetch_org_returns / fetch_org_returns_by_client below).

    Shared pagination core (Mod 23 DRY factor: both the registrant-name and
    client-name fetchers page identically; only the params and the post-hoc
    filter differ).

    PAGINATION (fixed 2026-07-03): the API's `currentPage` is **1-indexed** —
    currentPage=0 and currentPage=1 both return the FIRST page (live-verified:
    lobbyist='Vodafone Ireland', Total=290 → pages 1/2/3 hold 100/100/90 rows;
    page 0 duplicates page 1; page 4 is empty). A 0-indexed loop fetches the
    first page twice and stops early, silently dropping the newest returns
    (server sort is oldest-first) for any query with Total > PAGE_SIZE.

    Stop condition counts RAW fetched rows against the server's Total (a
    client-side filter applied downstream may legitimately drop rows, so
    filtered counts must not drive the arithmetic). If the server stops
    serving data before Total is reached, raises RuntimeError (fail-loud:
    never write a silently truncated corpus).
    """
    out: list[dict] = []
    page, n_raw, total = 1, 0, 0
    while True:
        r = session.get(SEARCH_URL, params=params_fn(page),
                        headers=HTTP_HEADERS, timeout=60)
        r.raise_for_status()
        j = r.json()
        data = j.get("Data") or []
        total = j.get("Total", 0)
        n_raw += len(data)
        out.extend(data)
        if not data or n_raw >= total:
            break
        page += 1
        time.sleep(REQUEST_PAUSE_S)
    if n_raw < total:
        raise RuntimeError(
            f"Pagination shortfall for {label!r}: fetched {n_raw} raw "
            f"rows but the API reports Total={total}. Refusing to write a "
            "truncated corpus — investigate before re-running."
        )
    return out


def fetch_org_returns(session, lobbyist_name: str) -> list[dict]:
    """Page the Search API for one exact registered-org name; return raw returns.

    Defensive: keeps only rows whose Lobbyist.Name equals *lobbyist_name*
    (case-insensitive), so an over-broad server match cannot leak other orgs in.
    See _paged_search for the shared pagination/fail-loud-guard contract.
    """
    raw = _paged_search(session, lambda page: _search_params(lobbyist_name, page),
                        label=lobbyist_name)
    out = []
    for rec in raw:
        nm = ((rec.get("Lobbyist") or {}).get("Name") or "").strip().lower()
        if nm == lobbyist_name.strip().lower():
            out.append(rec)
    return out


def lobbyist_search(session, name: str) -> list[dict]:
    """LobbyistSearch/Get?name= → list of {Id, Name}."""
    r = session.get(LOBBYIST_SEARCH_URL, params={"name": name},
                    headers=HTTP_HEADERS, timeout=60)
    r.raise_for_status()
    return (r.json() or {}).get("Results", []) or []


def _fetch_group_firm(firm_id: str, orgs: list[str], session) -> list[dict]:
    """fetch_firm_returns generalised to an explicit org-name list."""
    slim: dict[Any, dict] = {}
    for org in orgs:
        for raw in fetch_org_returns(session, org):
            s = slim_return(raw)
            slim[s["return_id"]] = s  # de-dup across name variants by return id
    return list(slim.values())


def fetch_firm_returns(firm_id: str, session) -> list[dict]:
    """All slim returns for a firm across its registered org name(s)."""
    return _fetch_group_firm(firm_id, FIRM_ORG_NAMES.get(firm_id, []), session)


# ---------------------------------------------------------------------------
# Client-field supplementary pull (peer-review Moderate 23) -----------------
#
# Consultancy-filed returns name the firm in the payload's Clients[] field
# (a list of {Name, ...} dicts on the raw return), not Lobbyist.Name — the
# registrant-name pull above never searches that field, so consultancy-
# intermediated lobbying on a Big Tech / control firm's behalf is invisible
# to IV4/IV5. This section adds a SUPPLEMENTARY channel that searches for it.
#
# API-CONTRACT DISCOVERY (live-verified 2026-07-06): the Search API's `client`
# query parameter filters on a numeric Client-record ID, NOT a name string —
#   client="GOOGLE IRELAND LIMITED"  -> Total 0
#   client="263"  (Google's Client.Id, read off a matched return)  -> Total 1
# There is no ClientSearch/Get-by-name endpoint analogous to
# LobbyistSearch/Get (GET /api/ClientSearch/Get -> 404), so a client name
# cannot be resolved to that ID without already having a matching return.
# _client_search_params below therefore builds the naively-expected
# {client: <name>} shape (kept for its regression test — it documents the
# assumption and is intentionally NOT wired into a live request, since doing
# so silently ANDs the query to zero: verified queryText=name AND
# client=name together also returns Total 0). The live channel instead goes
# through queryText (see _client_queryText_params), which the register's
# full-text index does cover the Clients field: queryText="Google" surfaces
# Ryan Meade's Google-client returns (id 3187 etc.) even though "Google"
# appears nowhere in that return's SubjectMatterText/IntendedResultsText/
# Lobbyist.Name — only in ClientsText.
#
# queryText is OR-tokenized full-text search, not a phrase/substring match
# (live-verified: queryText="Google Ireland Limited" -> Total 60,529, because
# "Ireland" alone matches 40,308 of the register's 118,669 returns and
# "Limited" alone matches 33,584 — the multi-word legal name is USELESS as a
# search term). CLIENT_QUERY_TOKENS below hand-picks the distinctive
# (non-generic-suffix) brand token(s) per firm instead, keeping each query's
# Total in the tens-to-low-thousands. The mandatory client-side exact-match
# filter against the firm's full committed name variant(s) (mirroring the
# registrant path's defensive convention) then discards any false-positive
# full-text hits regardless of how broad the search token was.
# ---------------------------------------------------------------------------

CLIENT_RAW_DIR = LOBBY_DIR / "returns_raw_client"
OUT_CLIENT_CSV = LOBBY_DIR / "lobbying_client_field.csv"
CLIENT_MANIFEST = LOBBY_DIR / "pull_manifest_client.json"

# Distinctive queryText search token(s) per firm (curated + live-verified
# 2026-07-06; Totals checked to stay tractable — see docstring above).
# Firms not listed here fall back to their own _client_match_names() in
# pull_client_field() (single-word legal names double as their own token).
CLIENT_QUERY_TOKENS: dict[str, list[str]] = {
    "alphabet":    ["Google"],
    "apple":       ["Apple"],
    "amazon":      ["Amazon"],
    "meta":        ["Meta", "Facebook"],
    # "LinkedIn" (fix round): LinkedIn Ireland is microsoft's IE establishment
    # (entries 43/53; CRO 477441 in EXTRA_FIRM_CROS) — the token makes the
    # CRO audit actionable for consultancy returns naming LinkedIn as client.
    "microsoft":   ["Microsoft", "LinkedIn"],
    "bytedance":   ["TikTok"],
    "xcorp":       ["Twitter", "X Corp"],
    "roadget":     ["SHEIN"],
    "booking":     ["Booking", "Priceline"],
    "pinterest":   ["Pinterest"],
    "snap":        ["Snap", "Snapchat"],
    "alibaba":     ["Alibaba", "AliExpress"],
    # Tokens deliberately kept broad after pdd's 2026-08-05 reclassification:
    # candidate discovery still sweeps the commercial names, while the
    # exact-match filter now uses the registered name from FIRM_ORG_NAMES.
    # pdd's client channel is 0/8 firm-years, so nothing observed changes.
    "pdd":         ["Temu", "PDD", "Whaleco"],
    "boi":         ["Bank", "Governor"],
    "viec":        ["VIEC"],
    "vodafone_ie": ["Vodafone"],
    "centric":     ["Centric", "Primacare"],
}


def _client_search_params(client_name: str, page: int) -> dict[str, Any]:
    """Naively-expected params shape for a by-client search: `_search_params`
    with `client=<name>, lobbyist=""`. NOT used to build the live request —
    see the module-level note above (the API's `client` param takes a
    numeric ID, not a name string). Kept because this exact shape is the
    pinned regression-test contract documenting that discovery.
    """
    p = _search_params("", page)
    p["client"] = client_name
    return p


def _client_queryText_params(query_token: str, page: int) -> dict[str, Any]:
    """Live-request param builder for the client-field channel: routes
    *query_token* through the free-text `queryText` field instead of the
    non-functional `client` field (see module-level note above)."""
    p = _search_params("", page)
    p["queryText"] = query_token
    return p


# Register-attested client-name variants surfaced by the CRO recall audit
# (fix round): names under which a firm appears in consultancy returns'
# Clients[] records that differ from its registered lobbyist name(s). Every
# entry MUST cite the attesting return + Cro — an audit failure is resolved
# by extending this map with the exact register-attested spelling, never by
# loosening the exact-match rule.
CLIENT_EXTRA_MATCH_NAMES: dict[str, list[str]] = {
    # Return 93149 (Q4PR, 2022) names client "TIKTOK TECHNOLOGY LIMITED",
    # Cro 635755 = TikTok Technology Limited (IE635755, Orbis backbone) —
    # caught by cro_recall_audit on the 2026-07-06 fix-round pull; the
    # registrant name "TikTok" alone does not exact-match it.
    "bytedance": ["TikTok Technology Limited"],
}


def _client_match_names(firm_id: str, org_map: dict, non_filer_map: dict) -> list[str]:
    """Name variant(s) to exact-match against a return's Clients[].Name for
    one firm. Filers use their own registered lobbyist name(s) (a firm can
    be a direct registrant AND separately named as a consultancy's client,
    under the same legal name). Confirmed non-registrants (empty org list)
    fall back to their non-filer confirmation query variants — the
    best-attested commercial name(s) on record for that firm. Audit-attested
    extra variants (CLIENT_EXTRA_MATCH_NAMES) are appended in both cases.
    """
    names = org_map.get(firm_id, [])
    base = list(names) if names else list(non_filer_map.get(firm_id, [firm_id]))
    return base + CLIENT_EXTRA_MATCH_NAMES.get(firm_id, [])


def _fetch_client_candidates(session, query_tokens: list[str],
                             label_prefix: str = "") -> list[dict]:
    """Raw candidate rows across *query_tokens*, de-duplicated by return Id,
    UNFILTERED. Each token is paged independently via _paged_search (same
    1-indexed pagination + fail-loud shortfall guard as fetch_org_returns).
    Callers apply the exact-match client-name filter (_filter_client_name);
    the full pre-filter candidate set additionally feeds the CRO recall
    audit (cro_recall_audit), which is why it is exposed separately.
    """
    seen: dict[Any, dict] = {}
    for token in query_tokens:
        raw = _paged_search(
            session, lambda page, t=token: _client_queryText_params(t, page),
            label=f"{label_prefix}token={token!r}",
        )
        for rec in raw:
            seen.setdefault(rec.get("Id"), rec)
    return list(seen.values())


def _filter_client_name(rows: list[dict], client_name: str) -> list[dict]:
    """Keep raw rows whose Clients[] contains an entry with Name equal to
    *client_name* (case-insensitive, whitespace-stripped) — mirrors
    fetch_org_returns's lobbyist-name exact-match convention, so an
    over-broad full-text token match cannot leak unrelated organisations'
    returns in."""
    target = client_name.strip().lower()
    return [
        rec for rec in rows
        if any((c.get("Name") or "").strip().lower() == target
               for c in (rec.get("Clients") or []))
    ]


def fetch_org_returns_by_client(session, client_name: str,
                                 query_tokens: list[str] | None = None) -> list[dict]:
    """Raw API returns whose Clients[] field names *client_name* exactly.

    Searches via the free-text queryText channel using *query_tokens*
    (distinctive brand words — defaults to [client_name] for single-word
    legal names, e.g. 'TikTok', 'Pinterest') because the API's `client`
    parameter does not accept a name string (see module-level note above).
    Composition of _fetch_client_candidates + _filter_client_name.
    """
    tokens = query_tokens or [client_name]
    candidates = _fetch_client_candidates(session, tokens,
                                          label_prefix=f"client={client_name!r} ")
    return _filter_client_name(candidates, client_name)


# ---------------------------------------------------------------------------
# CRO-number recall audit (Mod 23 fix round) ---------------------------------
#
# The raw Clients[] payload carries a `Cro` field (live-verified: Google
# Ireland's client record shows Cro "368047" = its CRO company number). This
# audit backstops the name-match filter's recall: for every fetched
# client-channel candidate row (PRE name-filter), if a client's Cro matches
# a known panel/control-firm CRO number but the name filter did NOT capture
# that row into the owning firm's results, that is a recall miss and the
# pull FAILS LOUD (never silently under-count a firm's client-channel
# lobbying because the register spelled its name differently). Name matching
# stays PRIMARY and unchanged; the CRO check is an audit layer only.
#
# The firm→CRO map is built FROM EXISTING REPO DATA (no hand-typed numbers):
#   * data/ie/orbis/2026-07-02_bigtech_batch46/bigtech_orbis_tidy.csv — the Orbis
#     46-entity backbone (entry 43); IE-prefixed BvD IDs ARE CRO numbers
#     (Orbis convention for IE companies: bvd_id = "IE" + CRO number).
#   * data/ie/manual/cohort_orbis_ids.csv — control cohort; the IE-prefixed
#     operating-entity + GUO BvD IDs (non-IE GUOs, e.g. FR/GB, are skipped).
#   * EXTRA_FIRM_CROS: LinkedIn Ireland Unlimited Company CRO 477441 →
#     microsoft — LinkedIn's operating entity is absent from the 2026-07-02
#     Orbis edition (entries 43/53: IE477441 not recoverable; only the
#     IE477442 non-operating shell appears), so its CRO is added manually
#     per controller decision (the one documented hand-typed entry).
#
# Known accepted risk (documented): the register's Cro field is free-text
# and can hold non-IE registration numbers (e.g. a UK companies-house
# number) that could numerically collide with a mapped IE CRO. A collision
# would surface as an audit FAILURE (fail-loud), prompting manual
# inspection — it can suppress nothing.
# ---------------------------------------------------------------------------

ORBIS_TIDY_CSV = BASE / "data" / "ie" / "orbis" / "2026-07-02_bigtech_batch46" / "bigtech_orbis_tidy.csv"
COHORT_IDS_CSV = BASE / "data" / "ie" / "manual" / "cohort_orbis_ids.csv"

# cohort_orbis_ids.csv firm_label → panel firm_id (labels as committed there)
CONTROL_LABEL_TO_FIRM_ID: dict[str, str] = {
    "Bank of Ireland": "boi",
    "Centric Health": "centric",
    "VIEC": "viec",
    "Vodafone Ireland": "vodafone_ie",
}

# Documented manual additions (see block comment above for provenance).
EXTRA_FIRM_CROS: dict[str, list[str]] = {
    "microsoft": ["477441"],   # LinkedIn Ireland Unlimited Company
}


def _norm_cro(value) -> str | None:
    """Normalise a company-registration-number string for comparison:
    digits only, leading zeros stripped (Orbis pads IE CRO numbers to six
    digits — IE076941 ↔ register Cro '76941'); None if no digits remain."""
    digits = "".join(ch for ch in str(value or "") if ch.isdigit())
    digits = digits.lstrip("0")
    return digits or None


def known_cro_map() -> dict[str, str]:
    """normalised CRO number → firm_id, built from committed repo data (see
    the provenance block comment above). Only all-digit IE BvD suffixes are
    accepted (defensive: skips regulated-register IDs like IERC000206)."""
    import csv
    mapping: dict[str, str] = {}
    with ORBIS_TIDY_CSV.open() as f:
        for row in csv.DictReader(f):
            bvd = (row.get("bvd_id") or "").strip()
            if bvd.startswith("IE") and bvd[2:].isdigit():
                cro = _norm_cro(bvd[2:])
                if cro:
                    mapping[cro] = row["parent"]
    with COHORT_IDS_CSV.open() as f:
        for row in csv.DictReader(f):
            firm_id = CONTROL_LABEL_TO_FIRM_ID[row["firm_label"].strip()]
            for col in ("ie_operating_entity_bvd_id", "guo_bvd_id"):
                bvd = (row.get(col) or "").strip()
                if bvd.startswith("IE") and bvd[2:].isdigit():
                    cro = _norm_cro(bvd[2:])
                    if cro:
                        mapping[cro] = firm_id
    for firm_id, cros in EXTRA_FIRM_CROS.items():
        for c in cros:
            cro = _norm_cro(c)
            if cro:
                mapping[cro] = firm_id
    return mapping


def cro_recall_audit(candidates_by_firm: dict[str, list[dict]],
                     matched_ids_by_firm: dict[str, set],
                     cro_map: dict[str, str]) -> int:
    """Fail-loud recall audit over SLIM candidate rows (pre name-filter).

    For every candidate row fetched during any firm's token search: if one
    of its clients' Cro numbers (normalised) maps to a known firm and that
    row's return_id is NOT in that firm's name-matched set, raise with the
    row's details — a recall miss is a hard error, not a warning (the fix
    is to extend the owning firm's client match names / query tokens).
    Returns n_checked (candidate rows audited, summed across firms).
    """
    n_checked = 0
    failures: list[dict] = []
    for fetch_firm, rows in candidates_by_firm.items():
        for r in rows:
            n_checked += 1
            for c in r.get("clients", []):
                cro = _norm_cro(c.get("cro"))
                owner = cro_map.get(cro) if cro else None
                if owner and r["return_id"] not in matched_ids_by_firm.get(owner, set()):
                    failures.append({
                        "return_id": r["return_id"],
                        "fetched_under_firm": fetch_firm,
                        "cro_owner_firm": owner,
                        "client_name": c.get("name"),
                        "client_cro": c.get("cro"),
                        "lobbyist_name": r.get("lobbyist_name"),
                        "year": r.get("year"),
                    })
    if failures:
        raise RuntimeError(
            f"CRO recall audit FAILED — {len(failures)} client-channel row(s) "
            "carry a known firm CRO number but were NOT captured by that "
            f"firm's name filter: {failures}. Extend the owning firm's client "
            "match names / query tokens and re-run — a recall miss must never "
            "be written silently."
        )
    return n_checked


def _split_by_dedup(returns: list[dict], existing_ids: set) -> tuple[list[dict], int]:
    """Split client-matched slim returns into (additional, overlap_count).

    Mod 23 dedup rule: a return already counted by the registrant-name pull
    (same return_id) is EXCLUDED from client counts — client channel =
    ADDITIONAL returns only. Returns the overlap count for the manifest.
    """
    additional = [r for r in returns if r["return_id"] not in existing_ids]
    overlap = len(returns) - len(additional)
    return additional, overlap


def _confirm_non_filer_with(firm_id: str, queries: dict, session) -> dict:
    """Assert a firm has no registration/returns under any known name variant.

    Returns a manifest dict; raises RuntimeError if any variant matches (so the
    observed-zero assumption is never silently wrong).
    """
    findings = {}
    for q in queries.get(firm_id, [firm_id]):
        hits = lobbyist_search(session, q)
        findings[q] = [{"Id": h["Id"], "Name": h["Name"]} for h in hits]
        time.sleep(REQUEST_PAUSE_S)
    matched = {q: v for q, v in findings.items() if v}
    if matched:
        raise RuntimeError(
            f"Non-filer {firm_id} unexpectedly matched a registrant: {matched}. "
            "Update the org-name map and reclassify."
        )
    return {"confirmed_non_filer": True, "queries": findings}


def confirm_non_filer(firm_id: str, session) -> dict:
    """Assert a firm has no registration/returns under any known name variant."""
    return _confirm_non_filer_with(firm_id, NON_FILER_QUERIES, session)


def write_rows_csv(rows: list[dict], path: Path) -> None:
    """Write firm-year rows to CSV. Fieldnames are taken from the first row's
    key order (genericised for Mod 23: the same writer serves both the
    registrant-pull shape — firm_id,year,iv4_lobby_activity,iv5_lobby_reach —
    and the client-pull shape — firm_id,year,iv4_client,iv5_client — without
    touching either column set). Falls back to the registrant shape for an
    empty *rows* (preserves the pre-Mod-23 header-only-file behaviour).
    """
    import csv
    fieldnames = list(rows[0].keys()) if rows else [
        "firm_id", "year", "iv4_lobby_activity", "iv5_lobby_reach"
    ]
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def pull_group(firm_names: dict, non_filer_queries: dict, session,
               manifest: dict) -> list[dict]:
    """Pull one firm→org-names group; returns firm-year IV rows, updates manifest."""
    all_rows: list[dict] = []
    for firm_id in firm_names:
        orgs = firm_names[firm_id]
        if orgs:
            returns = _fetch_group_firm(firm_id, orgs, session)
            (RAW_DIR / f"{firm_id}.json").write_text(
                json.dumps(sorted(returns, key=lambda r: (r["year"] or 0, r["return_id"])),
                           indent=1)
            )
            rows = firm_year_ivs(returns, firm_id)
            n_in_window = sum(1 for r in returns if r["year"] in PANEL_YEARS)
            manifest["firms"][firm_id] = {
                "org_names": orgs, "returns_total": len(returns),
                "returns_in_2018_2025": n_in_window,
            }
            print(f"{firm_id:12s} {len(returns):3d} returns "
                  f"({n_in_window} in 2018–2025) via {orgs}")
        else:
            info = _confirm_non_filer_with(firm_id, non_filer_queries, session)
            rows = [
                {"firm_id": firm_id, "year": y,
                 "iv4_lobby_activity": 0, "iv5_lobby_reach": 0}
                for y in PANEL_YEARS
            ]
            manifest["firms"][firm_id] = {
                "org_names": [], "returns_total": 0, "returns_in_2018_2025": 0,
                **info,
            }
            print(f"{firm_id:12s} NON-FILER confirmed (observed 0)")
        all_rows.extend(rows)
    return all_rows


def _existing_registrant_ids(firm_id: str) -> set:
    """Return_ids already counted by the registrant-name pull for *firm_id*
    (read from the committed returns_raw/<firm_id>.json, if any) — the dedup
    source for the client channel (Mod 23 rule: client = ADDITIONAL only)."""
    p = RAW_DIR / f"{firm_id}.json"
    if not p.exists():
        return set()
    return {r["return_id"] for r in json.loads(p.read_text())}


def pull_client_field() -> None:
    """Mod 23 supplementary pull: consultancy-filed (Clients[]-attributed)
    returns for the same 17 firms, additional to the registrant-name pull.
    Writes lobbying_client_field.csv (iv4_client/iv5_client), per-firm slim
    JSON under returns_raw_client/, and pull_manifest_client.json (match
    names, query tokens, matched/overlap/additional counts per firm, plus
    the CRO recall-audit stamp). Never touches OUT_CSV / OUT_CTRL_CSV /
    MANIFEST (the registrant-pull outputs).

    Fix round (CRO audit): every firm's full pre-name-filter candidate set
    is retained (slimmed) and, after all pulls, cro_recall_audit() verifies
    that no candidate carrying a known firm CRO escaped that firm's name
    filter — fail-loud BEFORE any output is written. If a previous manifest
    exists and a firm's matched count changed, both counts are stamped.
    """
    import requests
    from datetime import date

    CLIENT_RAW_DIR.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    prev_firms: dict[str, Any] = {}
    prev_date = None
    if CLIENT_MANIFEST.exists():
        prev = json.loads(CLIENT_MANIFEST.read_text())
        prev_firms = prev.get("firms", {})
        prev_date = prev.get("pull_date")
    manifest: dict[str, Any] = {
        "api_host": API_HOST, "page_size": PAGE_SIZE, "panel_years": PANEL_YEARS,
        "pull_date": date.today().isoformat(),
        "channel": "client_field_supplementary (Mod 23)",
        "note": ("Searches queryText=<distinctive brand token> (the API's "
                 "`client` param takes a numeric ID, not a name string — see "
                 "fetch_org_returns_by_client docstring), then keeps only "
                 "rows whose raw Clients[].Name exact-matches the firm's own "
                 "committed name variant(s). Returns already present in the "
                 "registrant-name pull's returns_raw/<firm>.json are excluded "
                 "(client channel = additional returns only); overlap counts "
                 "are stamped per firm below. The CRO recall audit "
                 "(cro_recall_audit) checks every pre-filter candidate row's "
                 "client Cro against the repo-derived firm CRO map and fails "
                 "loud on any name-filter recall miss."),
        "firms": {},
    }
    # staged per-firm outputs — written only after the audit passes
    staged: dict[str, dict[str, Any]] = {}
    candidates_by_firm: dict[str, list[dict]] = {}
    matched_ids_by_firm: dict[str, set] = {}
    for org_map, non_filer_map in (
        (FIRM_ORG_NAMES, NON_FILER_QUERIES),
        (CONTROL_FIRM_ORG_NAMES, CONTROL_NON_FILER_QUERIES),
    ):
        for firm_id in org_map:
            match_names = _client_match_names(firm_id, org_map, non_filer_map)
            tokens = CLIENT_QUERY_TOKENS.get(firm_id, match_names)
            candidates_raw = _fetch_client_candidates(session, tokens,
                                                      label_prefix=f"{firm_id}: ")
            matched_raw: dict[Any, dict] = {}
            for name in match_names:
                for rec in _filter_client_name(candidates_raw, name):
                    matched_raw.setdefault(rec.get("Id"), rec)
            matched = [slim_return(r) for r in matched_raw.values()]
            candidates_by_firm[firm_id] = [slim_return(r) for r in candidates_raw]
            matched_ids_by_firm[firm_id] = set(matched_raw)
            existing = _existing_registrant_ids(firm_id)
            additional, overlap = _split_by_dedup(matched, existing)
            firm_entry: dict[str, Any] = {
                "match_names": match_names, "query_tokens": tokens,
                "client_matched_total": len(matched),
                "overlap_with_registrant_pull": overlap,
                "additional_returns": len(additional),
            }
            prev_total = prev_firms.get(firm_id, {}).get("client_matched_total")
            if prev_total is not None and prev_total != len(matched):
                firm_entry["previous_client_matched_total"] = prev_total
                firm_entry["previous_pull_date"] = prev_date
            manifest["firms"][firm_id] = firm_entry
            staged[firm_id] = {"additional": additional}
            print(f"{firm_id:12s} client-matched {len(matched):3d} "
                  f"(overlap {overlap}, additional {len(additional)}) via {tokens}")
    # --- CRO recall audit: fail-loud BEFORE any output is written ---
    n_checked = cro_recall_audit(candidates_by_firm, matched_ids_by_firm,
                                 known_cro_map())
    manifest["cro_audit"] = {"result": "pass", "n_checked": n_checked}
    print(f"CRO recall audit: pass (n_checked={n_checked})")
    # --- write outputs ---
    all_rows: list[dict] = []
    for firm_id, st in staged.items():
        additional = st["additional"]
        (CLIENT_RAW_DIR / f"{firm_id}.json").write_text(
            json.dumps(sorted(additional, key=lambda r: (r["year"] or 0, r["return_id"])),
                       indent=1)
        )
        all_rows.extend(
            {"firm_id": r["firm_id"], "year": r["year"],
             "iv4_client": r["iv4_lobby_activity"], "iv5_client": r["iv5_lobby_reach"]}
            for r in firm_year_ivs(additional, firm_id)
        )
    write_rows_csv(all_rows, OUT_CLIENT_CSV)
    CLIENT_MANIFEST.write_text(json.dumps(manifest, indent=1))
    print(f"\nWrote {OUT_CLIENT_CSV}  ({len(all_rows)} firm-year rows)")
    print(f"Wrote {CLIENT_MANIFEST}")


def _main_default() -> None:
    import requests  # local import so the pure functions stay import-light
    from datetime import date

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    manifest: dict[str, Any] = {
        "api_host": API_HOST, "page_size": PAGE_SIZE, "panel_years": PANEL_YEARS,
        "pull_date": date.today().isoformat(), "firms": {},
    }
    bigtech_rows = pull_group(FIRM_ORG_NAMES, NON_FILER_QUERIES, session, manifest)
    control_rows = pull_group(CONTROL_FIRM_ORG_NAMES, CONTROL_NON_FILER_QUERIES,
                              session, manifest)
    write_rows_csv(bigtech_rows, OUT_CSV)
    write_rows_csv(control_rows, OUT_CTRL_CSV)
    MANIFEST.write_text(json.dumps(manifest, indent=1))
    print(f"\nWrote {OUT_CSV}  ({len(bigtech_rows)} firm-year rows)")
    print(f"Wrote {OUT_CTRL_CSV}  ({len(control_rows)} firm-year rows)")
    print(f"Wrote {MANIFEST}")


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--client-field", action="store_true",
        help="Run the Mod 23 supplementary client-field pull instead of the "
             "default registrant-name pull (does not touch lobbying_bigtech."
             "csv / lobbying_controls.csv / pull_manifest.json).",
    )
    args = parser.parse_args()
    if args.client_field:
        pull_client_field()
    else:
        _main_default()


if __name__ == "__main__":
    main()
