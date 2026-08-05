"""DV1/DV2 for the Big Tech panel from the GDPR Enforcement Tracker (Ireland
rows), via a controller-name -> firm_id alias map. Cross-checked against the DPC
decisions database in Task 6 (independent corroboration, different source).

Per PROCESS_LOG entry 40: DPC FOI refused 2026-06-16; DV layer reconstructed
from public sources only (Enforcement Tracker + EDPB Art-65 corpus).

--- year_basis + census joins (peer review Major 10/6; review-major-fixes
Task 2, 2026-07-06) ---
`load_bigtech_fines(year_basis=...)` supports two firm-year bucketings for
tracker-derived rows:
  - "announcement" (default): the tracker's own `year` column (announcement
    date), unchanged behaviour.
  - "adoption": the DPC decision-ADOPTED year, taken from the census
    (data/ie/dpc_decisions/dpc_decisions_census.csv) via an ETid join. Every
    ETid present in the (post-split, post-draft-exclusion) tracker rows must
    resolve to exactly one adopted year in the census -- fail-loud otherwise.

Independent of year_basis, two census-only joins run unconditionally (these
rows carry no tracker announcement date, so the census adopted-year is the
only year basis available for them under EITHER convention):
  - Extension D: adverse census decisions with no tracker ETid (`in_tracker`
    blank) enter DV1 as +1 decision, fine=0, keyed on adopted_date.year.
    Expected additions: xcorp-2022, microsoft-2023, apple-2024,
    microsoft-2025 (author-ratified 2026-07-06).
  - Extension E: `dv1_all_enf_count` = dv1_enf_count + per-firm-year count of
    `dv1_encoding == "no_violation"` census rows -- a dual-encoding robustness
    column (does NOT feed dv1_enf_count itself). Adds +1 to apple-2023,
    apple-2024, microsoft-2025, meta-2025.

--- dv2_ex65 (review2 Task 2, R24) ---
`dv2_ex65` is DV2 with the fines of the seven decisions that went through an
EDPB Article 65 binding decision removed from their attributed firm-years,
leaving the fine value the DPC concluded without the Board's binding
involvement. The cut is JURISDICTIONAL (was this decision subject to Article 65
dispute resolution?), not a measure of how much the Board moved the amount --
in 2 of the 7 the EDPB upheld the DPC's amount unchanged, and in 1 the DPC's
draft amount is undisclosed. See ART65_CORRECTED below.
"""
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
ENF_TRACKER = BASE / "data" / "eu" / "enforcement" / "enforcement_tracker.csv"
CENSUS = BASE / "data" / "ie" / "dpc_decisions" / "dpc_decisions_census.csv"
ART65_CORPUS = BASE / "data" / "ie" / "noyb_edpb" / "edpb_art65_corpus.csv"

# ---------------------------------------------------------------------------
# Alias map: Enforcement Tracker controller string -> firm_id
#
# GROUND TRUTH verified 2026-06-21 against enforcement_tracker.csv
# (authority == "Data Protection Authority of Ireland", country_code == "IE").
#
# UNION of:
#   (a) real strings present in the tracker (verified row-by-row)
#   (b) test-pinned strings from tests/test_bigtech_dv.py
#
# Non-Big-Tech IE controllers (BOI, Tusla, Vodafone IE, universities, etc.)
# are intentionally absent -> map returns None -> rows are dropped.
# ---------------------------------------------------------------------------
BIGTECH_FINE_ALIASES: dict[str, str] = {
    # --- Meta / Facebook family ---
    # Real tracker strings:
    "Meta Platforms Ireland Limited": "meta",   # 6 rows (ETid-1094, 1502, 1543, 1844, 2461, 2484)
    "Meta Platforms, Inc.": "meta",             # 1 row (ETid-1373, Instagram €405m)
    "Facebook Ireland Limited": "meta",         # 1 row (ETid-875, €0 / intention only)
    "WhatsApp Ireland Ltd.": "meta",            # 2 rows (ETid-820 €225m, ETid-1578 €5.5m)
    # Test-pinned strings (different spelling from tracker):
    "WhatsApp Ireland Limited": "meta",         # pinned by test_alias_map_covers_name_variants
    # Additional variants for robustness:
    "Meta Platforms Ireland Ltd.": "meta",
    "Instagram": "meta",                        # bare name fallback

    # --- TikTok / ByteDance ---
    # Real tracker strings:
    "TikTok Technology Limited": "bytedance",   # 1 row (ETid-2584, €530m, 2025)
    "TikTok Limited": "bytedance",              # 1 row (ETid-2032, €345m, 2023)
    # Additional variants:
    "TikTok": "bytedance",

    # --- Twitter / X Corp ---
    # Real tracker string:
    "Twitter International Company": "xcorp",   # 1 row (ETid-485, €450k, 2020)
    # Additional variant:
    "Twitter International Unlimited Company": "xcorp",

    # --- LinkedIn / Microsoft ---
    # Real tracker string:
    "LinkedIn": "microsoft",                    # 1 row (ETid-2469, €310m, 2024)
    # Test-pinned string (different from tracker):
    "LinkedIn Ireland Unlimited Company": "microsoft",   # pinned by test

    # --- Google / Alphabet ---
    # (No IE-LSA DPC decisions against Google in current tracker snapshot,
    #  but included for completeness / future rows)
    "Google Ireland Limited": "alphabet",
    "Google LLC": "alphabet",
    "Google": "alphabet",

    # --- Apple ---
    # (No IE-LSA DPC decisions against Apple in current tracker snapshot)
    "Apple Distribution International Ltd.": "apple",
    "Apple Inc.": "apple",
}

# Canonical set of 13 primary-sample firm_ids
BIGTECH_FIRM_IDS = frozenset({
    "alphabet", "apple", "bytedance", "meta", "microsoft",
    "pdd", "pinterest", "roadget", "xcorp",
    "amazon", "booking", "snap", "alibaba",
})


# ---------------------------------------------------------------------------
# Tracker rows that conflate multiple DPC decisions, split per primary sources.
#
# ETid-1543: the tracker's EUR 390M row (announced 2023-01-04) is the COMBINED
# total of two DPC decisions adopted 2022-12-31 and announced together:
#   IN-18-5-5 Facebook  EUR 210M (EDPB Binding Decision 3/2022)
#   IN-18-5-7 Instagram EUR 180M (EDPB Binding Decision 4/2022)
# Sources (verified during entry-45 DV3 curation, 2026-07-03):
#   https://www.dataprotection.ie/en/news-media/data-protection-commission-announces-conclusion-two-inquiries-meta-ireland
#   (names both inquiries and both fine amounts). Same granularity as
#   data/ie/noyb_edpb/edpb_art65_corpus.csv (separate BD 3/2022 + 4/2022 rows).
# Spec: docs/superpowers/specs/2026-07-03-tidyup-dv2split-lobbying-apple-design.md §1
# ---------------------------------------------------------------------------
# ETid-2484: the tracker's EUR 251M row (announced 2024-12-17) is the COMBINED
# total of two own-volition decisions adopted 2024-12-12 ('View As'/token
# breach, ~29M accounts):
#   IN-18-10-1  Art. 33(3) EUR 8M + Art. 33(5) EUR 3M   = EUR  11M
#   IN-18-11-1  Art. 25(1) EUR 130M + Art. 25(2) EUR 110M = EUR 240M
# Sources (verified 2026-07-06, peer-review quick-wins / PROCESS_LOG entry 53):
#   https://www.dataprotection.ie/en/news-media/press-releases/irish-data-protection-commission-fines-meta-eu251-million
#   (per-article amounts under "Decision 1" / "Decision 2")
#   https://www.dataprotection.ie/en/dpc-guidance/decisions/inquiries-meta-platforms-ireland-limited-token-breach
#   (maps IN-18-10-1 -> Art. 33 findings, IN-18-11-1 -> Art. 25 findings;
#   "DPC Reference: IN-18-10-1 and IN-18-11-1", "Decision Date: 12 December 2024")
DECISION_SPLITS: dict[str, list[dict]] = {
    "ETid-1543": [
        {"inquiry": "IN-18-5-5 (Facebook)",  "fine_eur": 210_000_000},
        {"inquiry": "IN-18-5-7 (Instagram)", "fine_eur": 180_000_000},
    ],
    "ETid-2484": [
        {"inquiry": "IN-18-10-1 (Art. 33 breach notification)", "fine_eur": 11_000_000},
        {"inquiry": "IN-18-11-1 (Art. 25 design/default)",      "fine_eur": 240_000_000},
    ],
}

# ---------------------------------------------------------------------------
# Tracker rows that are NOT concluded DPC decisions and must not enter DV1.
#
# DV1's unit of count is "concluded DPC decision (inquiry)". ETid-875 is the
# 2021 EUR-0 "intention to issue fine" (draft) stage of inquiry IN-18-5-5;
# the inquiry's FINAL decision (adopted 2022-12-31) enters DV1 via the
# ETid-1543 split above. Counting the draft row double-counts the inquiry
# and injects a spurious EUR-0 enforcement event into meta-2021.
# Peer review 2026-07-06 Major 5 / PROCESS_LOG entry 53; the same-inquiry
# identity is documented in data/ie/dpc_decisions/decision_oss_flags.csv.
# ---------------------------------------------------------------------------
DRAFT_STAGE_EXCLUSIONS: dict[str, str] = {
    "ETid-875": "EUR-0 intention-to-fine (draft) stage of IN-18-5-5; final "
                "decision counted via the ETid-1543 split",
}

# ---------------------------------------------------------------------------
# DPC decisions that went through an EDPB Article 65 binding decision -- the
# Board's dispute-resolution procedure (review2 Task 2, rung R24).
#
# WHAT THE NAME MEANS. "CORRECTED" here is procedural, not arithmetic: the
# decision passed through the Article 65 correction procedure. It does NOT
# assert that the Board moved the fine amount. Of the seven:
#   - 4 the EDPB raised (BD 1/2021 EUR 30-50M draft -> 225M; BD 3/2022 36M ->
#     210M; BD 4/2022 23M -> 180M; BD 1/2023 no fine proposed -> 1.2bn)
#   - 2 the EDPB UPHELD UNCHANGED, adding an infringement finding but leaving
#     the DPC's amount alone (BD 2/2022, EUR 405M; BD 5/2022, EUR 5.5M)
#   - 1 is unknown (BD 2/2023, TikTok EUR 345M: the DPC's draft amount is not
#     publicly disclosed, so whether the Board moved it cannot be established)
#
# Peer review point: DV2 mixes fine value the DPC arrived at on its own with
# fine value settled under the Board's binding involvement -- and the Article-65
# flag the panel already carries (ctl6_art65_flag) entered no estimated model.
# `dv2_ex65` is DV2 net of these seven decisions' fines, so the footprint
# coefficient can be read on the decisions the DPC concluded alone.
#
# The cut is therefore JURISDICTIONAL (was this decision subject to Article 65?)
# rather than an uplift measure. It is deliberately the broader of the two: it
# removes the two upheld-unchanged fines and the one unknown as well as the four
# raised ones, i.e. it errs toward removing more DPC-set value, not less. A
# narrower "exclude only where the Board demonstrably raised the amount" variant
# is not constructible from public sources anyway, because BD 2/2023's draft is
# undisclosed.
#
# Keyed by census dpc_ref. Derived (and re-derived at every load, see
# resolve_art65_corrected) by matching each row of the Article-65 corpus
# data/ie/noyb_edpb/edpb_art65_corpus.csv -- 7 binding decisions, dv2_final_eur
# = the fine imposed following the BD -- to the DPC decisions census on
# (firm_id, fine_eur). Every one of the 7 matches exactly one census row; the
# committed mapping below is that derivation, frozen so a corpus or census
# re-pull that changes it hard-stops instead of silently moving the DV.
#
# All 7 sit on meta or bytedance, and all 7 carry a tracker ETid (they are
# fine-bearing decisions). ETid-1543 is shared by two of them (IN-18-5-5 EUR
# 210M and IN-18-5-7 EUR 180M, the DECISION_SPLITS pair), so the tracker-side
# key is (etid, fine amount), never the ETid alone -- see mark_art65_corrected.
# ---------------------------------------------------------------------------
ART65_CORRECTED: dict[str, dict] = {
    "IN-18-12-2": {"binding_decision": "EDPB 1/2021", "firm_id": "meta",
                   "fine_eur": 225_000_000},
    "IN-20-7-4":  {"binding_decision": "EDPB 2/2022", "firm_id": "meta",
                   "fine_eur": 405_000_000},
    "IN-18-5-5":  {"binding_decision": "EDPB 3/2022", "firm_id": "meta",
                   "fine_eur": 210_000_000},
    "IN-18-5-7":  {"binding_decision": "EDPB 4/2022", "firm_id": "meta",
                   "fine_eur": 180_000_000},
    "IN-18-5-6":  {"binding_decision": "EDPB 5/2022", "firm_id": "meta",
                   "fine_eur": 5_500_000},
    "IN-20-8-1":  {"binding_decision": "EDPB 1/2023", "firm_id": "meta",
                   "fine_eur": 1_200_000_000},
    "IN-21-9-1":  {"binding_decision": "EDPB 2/2023", "firm_id": "bytedance",
                   "fine_eur": 345_000_000},
}

# The only firms an Article-65 exclusion may touch. Every corpus row names one
# of these two; a dv2_ex65 that differs from dv2 for any other firm means the
# match rule has drifted, and hard-stops the load.
ART65_CORRECTED_FIRMS = frozenset({"meta", "bytedance"})

# Euro tolerance for the dv2_ex65 fail-loud sum/ordering guards (fine amounts
# are whole euros; this only absorbs float-summation dust).
_EUR_TOL = 1.0


def apply_draft_exclusions(ie: pd.DataFrame) -> pd.DataFrame:
    """Drop tracker rows that are draft-stage events, not concluded decisions.

    Fail-loud: each exclusion key must match exactly one row (guards against
    tracker re-pull drift, mirroring apply_decision_splits).
    """
    out = ie
    for etid, reason in DRAFT_STAGE_EXCLUSIONS.items():
        mask = out["etid"].astype(str).str.strip() == etid
        n = int(mask.sum())
        assert n == 1, (
            f"DRAFT_STAGE_EXCLUSIONS['{etid}'] matched {n} rows (expected "
            f"exactly 1) — tracker snapshot changed; re-verify ({reason})."
        )
        out = out[~mask].copy()
    return out


def apply_decision_splits(ie: pd.DataFrame) -> pd.DataFrame:
    """Replace each DECISION_SPLITS tracker row with its per-decision rows.

    Requires columns 'etid' and 'fine_amt'. All other columns are copied
    verbatim onto every replacement row (each contributes 1 to dv1_enf_count).
    Fail-loud: a split key must match exactly one row, and the split amounts
    must sum to that row's fine_amt (guards against tracker re-pull drift).
    """
    out = ie
    for etid, splits in DECISION_SPLITS.items():
        mask = out["etid"].astype(str).str.strip() == etid
        n = int(mask.sum())
        assert n == 1, (
            f"DECISION_SPLITS['{etid}'] matched {n} rows (expected exactly 1) — "
            "tracker snapshot changed; re-verify the split."
        )
        row = out[mask].iloc[0]
        total = float(sum(s["fine_eur"] for s in splits))
        assert float(row["fine_amt"]) == total, (
            f"{etid}: tracker fine {row['fine_amt']} != split sum {total} — "
            "re-verify amounts against primary sources."
        )
        reps = []
        for s in splits:
            r = row.copy()
            r["fine_amt"] = float(s["fine_eur"])
            reps.append(r)
        out = pd.concat([out[~mask], pd.DataFrame(reps)], ignore_index=True)
    return out


def load_art65_corpus(path=None) -> pd.DataFrame:
    """The EDPB Article-65 corpus (7 binding decisions), `#`-comment header."""
    return pd.read_csv(Path(path) if path else ART65_CORPUS, comment="#")


def resolve_art65_corrected(census: pd.DataFrame, corpus: pd.DataFrame) -> pd.DataFrame:
    """Resolve each Article-65 corpus row to its census decision, and verify the
    result against the committed ART65_CORRECTED mapping (constant-plus-guard,
    the DECISION_SPLITS pattern).

    Match rule: one corpus row -> exactly one census row on
    (firm_id, dv2_final_eur == fine_eur). Fail-loud on a missing or ambiguous
    match, on a derived dpc_ref set that differs from ART65_CORRECTED, on a
    per-ref firm/fine/binding-decision disagreement with the constant, or on a
    resolved row with no tracker ETid (all 7 are fine-bearing, so all 7 must
    carry one -- a blank would mean the exclusion could not be applied to the
    tracker-derived DV2 at all).

    Returns columns: dpc_ref, firm_id, binding_decision, fine_eur, in_tracker.
    """
    resolved = []
    for r in corpus.itertuples():
        fine = float(r.dv2_final_eur)
        hits = census[(census["firm_id"] == r.firm_id)
                      & (pd.to_numeric(census["fine_eur"], errors="coerce") == fine)]
        assert len(hits) == 1, (
            f"Art-65 corpus row {r.binding_decision!r} ({r.firm_id}, EUR {fine:,.0f}) "
            f"matched {len(hits)} census rows (expected exactly 1) -- corpus or "
            "census changed; re-verify the ART65_CORRECTED mapping."
        )
        h = hits.iloc[0]
        etid = str(h["in_tracker"]).strip()
        assert etid and etid.lower() != "nan", (
            f"Art-65 corpus row {r.binding_decision!r} resolves to census "
            f"{h['dpc_ref']!r}, which carries no tracker ETid -- the exclusion "
            "cannot be applied to the tracker-derived DV2."
        )
        resolved.append({"dpc_ref": str(h["dpc_ref"]), "firm_id": str(r.firm_id),
                         "binding_decision": str(r.binding_decision),
                         "fine_eur": fine, "in_tracker": etid})
    out = pd.DataFrame(resolved)

    derived = set(out["dpc_ref"])
    assert derived == set(ART65_CORRECTED), (
        "derived Article-65 dpc_refs "
        f"{sorted(derived)} != committed ART65_CORRECTED {sorted(ART65_CORRECTED)} "
        "-- re-verify against primary sources before amending the constant."
    )
    # Reachability note (review2 Task 2 fix round 1): a corpus row-count change
    # is ALL this can catch. Two corpus rows collapsing onto one census ref would
    # shrink `derived` and trip the set-equality assert above first, so by the
    # time control reaches here the ref SET already matches the constant exactly;
    # only the number of corpus rows that produced it can still disagree.
    assert len(out) == len(ART65_CORRECTED), (
        f"the Article-65 corpus supplied {len(out)} rows but they resolve onto the "
        f"{len(ART65_CORRECTED)} committed ART65_CORRECTED refs -- the corpus row "
        "count no longer matches the constant (a row was added or removed that "
        "maps onto an already-mapped census decision)."
    )
    for r in out.itertuples():
        want = ART65_CORRECTED[r.dpc_ref]
        assert (r.firm_id == want["firm_id"]
                and float(r.fine_eur) == float(want["fine_eur"])
                and r.binding_decision == want["binding_decision"]), (
            f"Art-65 resolution for {r.dpc_ref} disagrees with ART65_CORRECTED: "
            f"derived {(r.firm_id, r.fine_eur, r.binding_decision)!r} vs committed "
            f"{(want['firm_id'], want['fine_eur'], want['binding_decision'])!r}."
        )
    return out


def mark_art65_corrected(ie: pd.DataFrame, art65: pd.DataFrame) -> pd.DataFrame:
    """Flag the tracker rows whose decision went through an Article 65 binding
    decision, adding a boolean `art65_corrected` column. The flag records that
    the decision was SUBJECT TO the Board's procedure, not that the Board
    changed the amount (see ART65_CORRECTED: 2 of the 7 were upheld unchanged).

    Must run AFTER apply_decision_splits: the key is (etid, fine_amt), not the
    ETid alone, because ETid-1543 carries two Article-65 decisions (IN-18-5-5
    EUR 210M, IN-18-5-7 EUR 180M) that only exist as separate rows post-split.
    Fail-loud: each key must match exactly one tracker row.
    """
    out = ie.copy()
    out["art65_corrected"] = False
    etid_s = out["etid"].astype(str).str.strip()
    for r in art65.itertuples():
        mask = (etid_s == r.in_tracker) & (out["fine_amt"].astype(float) == float(r.fine_eur))
        n = int(mask.sum())
        assert n == 1, (
            f"Article-65 exclusion {r.dpc_ref} ({r.in_tracker}, EUR "
            f"{r.fine_eur:,.0f}) matched {n} tracker rows (expected exactly 1) "
            "-- tracker snapshot or DECISION_SPLITS changed; re-verify."
        )
        out.loc[mask, "art65_corrected"] = True
    return out


def _load_census() -> pd.DataFrame:
    """Local import to avoid a module-load-order circular import: collect_dpc_census
    imports DECISION_SPLITS from this module, so this module must not import
    collect_dpc_census at module scope."""
    from collect_dpc_census import load_census
    return load_census(CENSUS)


def _etid_adopted_year_map(census: pd.DataFrame) -> dict:
    """ETid -> adopted year, from census rows with a non-blank `in_tracker`.

    Fail-loud: an ETid must map to exactly one adopted year (split ETids
    IN-18-5-5/IN-18-5-7 both adopt 2022-12-31; IN-18-10-1/IN-18-11-1 both
    adopt 2024-12-12 -- ambiguity here would mean the two modules' split
    registries have drifted apart).
    """
    mapped = census[census["in_tracker"].astype(str).str.strip() != ""].copy()
    mapped["adopted_year"] = pd.to_datetime(mapped["adopted_date"]).dt.year
    grouped = mapped.groupby("in_tracker")["adopted_year"].agg(lambda s: set(s))
    ambiguous = grouped[grouped.apply(len) > 1]
    assert ambiguous.empty, (
        f"census ETids with ambiguous adopted years: {dict(ambiguous)}"
    )
    return {etid: next(iter(years)) for etid, years in grouped.items()}


def _census_adverse_untracked(census: pd.DataFrame) -> pd.DataFrame:
    """Extension D: adverse census decisions absent from the Enforcement
    Tracker (`in_tracker` blank). These have no announcement date, so the
    census adopted_date year is used under BOTH year bases.

    Returns columns: firm_id, year, dv1_census_extra (count), dv_match_basis_census.
    """
    only = census[
        (census["dv1_encoding"] == "adverse")
        & (census["in_tracker"].astype(str).str.strip() == "")
    ].copy()
    only["year"] = pd.to_datetime(only["adopted_date"]).dt.year
    if only.empty:
        return pd.DataFrame(
            columns=["firm_id", "year", "dv1_census_extra", "dv_match_basis_census"]
        )
    return (
        only.groupby(["firm_id", "year"])
        .agg(
            dv1_census_extra=("dpc_ref", "size"),
            dv_match_basis_census=(
                "dpc_ref", lambda s: " | ".join(sorted(set(s.astype(str))))
            ),
        )
        .reset_index()
    )


def _census_no_violation_counts(census: pd.DataFrame) -> pd.DataFrame:
    """Extension E: per firm-year count of `dv1_encoding == 'no_violation'`
    census rows, feeding the dv1_all_enf_count robustness column only."""
    nv = census[census["dv1_encoding"] == "no_violation"].copy()
    nv["year"] = pd.to_datetime(nv["adopted_date"]).dt.year
    if nv.empty:
        return pd.DataFrame(columns=["firm_id", "year", "no_violation_count"])
    return (
        nv.groupby(["firm_id", "year"])
        .size()
        .rename("no_violation_count")
        .reset_index()
    )


def load_bigtech_fines(year_basis: str = "announcement") -> pd.DataFrame:
    """Load Enforcement Tracker, filter Irish DPC rows, map to firm_id,
    and aggregate per (firm_id, year).

    Parameters
    ----------
    year_basis : {"announcement", "adoption"}
        "announcement" (default): bucket tracker rows by the tracker's own
        `year` column (unchanged behaviour).
        "adoption": bucket tracker rows by the DPC decision-adopted year,
        read from the census via an ETid join. Fail-loud if any tracker
        ETid (post-split, post-draft-exclusion) has no census mapping.

    Returns
    -------
    DataFrame with columns:
        firm_id            str
        year               int
        dv1_enf_count      int   (DPC decisions for this firm-year, after
                                  DECISION_SPLITS + the Extension-D census join)
        dv1_all_enf_count  int   (dv1_enf_count + no_violation census rows;
                                  dual-encoding robustness column, Extension E)
        dv2_fine_amount    float (sum of fine_eur_numeric, NaN->0.0)
        dv2_ex65           float (dv2_fine_amount less the fines of the seven
                                  Article-65 decisions; R24)
        dv2_fine_ccy       str   ("EUR")
        dv_match_basis     str   (pipe-joined sorted unique controller strings
                                  matched, plus any census dpc_ref additions)

    Raises
    ------
    ValueError  if year_basis is not "announcement"/"adoption", or if any
                mapped IE row has an unparseable year.
    AssertionError if any resulting firm_id is not in BIGTECH_FIRM_IDS, or
                (adoption basis) if a tracker ETid has no census mapping.
    """
    if year_basis not in ("announcement", "adoption"):
        raise ValueError(f"unknown year_basis {year_basis!r}")

    df = pd.read_csv(ENF_TRACKER)

    # Filter: Irish DPC rows (authority contains "Ireland" OR country_code == "IE")
    ie_mask = (
        df["authority"].astype(str).str.contains("Ireland", case=False, na=False)
        | (df["country_code"].astype(str).str.strip() == "IE")
    )
    ie = df[ie_mask].copy()

    # Map controller -> firm_id (exact match after strip)
    ie["firm_id"] = (
        ie["controller"].astype(str).str.strip().map(BIGTECH_FINE_ALIASES)
    )

    # Drop non-Big-Tech rows (unmapped -> NaN)
    ie = ie[ie["firm_id"].notna()].copy()

    # Parse year; fail loud on any unparseable value
    ie["year_parsed"] = pd.to_numeric(ie["year"], errors="coerce")
    bad_year = ie[ie["year_parsed"].isna()]
    if not bad_year.empty:
        raise ValueError(
            f"Unparseable year in {len(bad_year)} IE Big-Tech rows:\n"
            f"{bad_year[['etid','controller','year']].to_string()}"
        )
    ie["year_int"] = ie["year_parsed"].astype(int)

    # Fine amount: NaN -> 0.0
    ie["fine_amt"] = pd.to_numeric(ie["fine_eur_numeric"], errors="coerce").fillna(0.0)

    # Drop draft-stage rows (not concluded decisions), then split conflated
    # tracker rows into their underlying DPC decisions
    ie = apply_draft_exclusions(ie)
    ie = apply_decision_splits(ie)

    census = _load_census()

    if year_basis == "adoption":
        etid_year = _etid_adopted_year_map(census)
        etids_present = set(ie["etid"].astype(str).str.strip())
        unmapped = etids_present - set(etid_year)
        assert not unmapped, (
            "year_basis='adoption': tracker ETids missing from the census "
            f"adopted-year map: {unmapped}"
        )
        ie["year_int"] = ie["etid"].astype(str).str.strip().map(etid_year)

    # --- dv2_ex65 (R24): zero out the fines of the seven decisions that went
    # through an EDPB Article 65 binding decision, leaving every other row's
    # fine untouched. Jurisdictional cut, not an uplift measure -- see
    # ART65_CORRECTED. ---
    corpus = load_art65_corpus()
    art65 = resolve_art65_corrected(census, corpus)
    ie = mark_art65_corrected(ie, art65)
    ie["fine_amt_ex65"] = ie["fine_amt"].astype(float).where(~ie["art65_corrected"], 0.0)

    excluded_total = float(ie.loc[ie["art65_corrected"], "fine_amt"].astype(float).sum())
    corpus_total = float(pd.to_numeric(corpus["dv2_final_eur"]).sum())
    assert abs(excluded_total - corpus_total) < _EUR_TOL, (
        f"dv2_ex65: excluded fines sum to EUR {excluded_total:,.0f} but the "
        f"Article-65 corpus's final fines sum to EUR {corpus_total:,.0f}."
    )

    # Aggregate per (firm_id, year)
    grp = (
        ie.groupby(["firm_id", "year_int"])
        .agg(
            dv1_enf_count=("fine_amt", "size"),
            dv2_fine_amount=("fine_amt", "sum"),
            dv2_ex65=("fine_amt_ex65", "sum"),
            dv_match_basis=(
                "controller",
                lambda s: " | ".join(sorted(set(s.astype(str).str.strip()))),
            ),
        )
        .reset_index()
        .rename(columns={"year_int": "year"})
    )
    grp["dv2_fine_ccy"] = "EUR"

    # --- Extension D: adverse census decisions absent from the tracker enter
    # DV1 directly (fine=0), keyed on the census adopted year under BOTH year
    # bases (these rows have no tracker announcement date at all). ---
    extra = _census_adverse_untracked(census)
    grp = grp.merge(extra, on=["firm_id", "year"], how="outer")
    grp["dv1_enf_count"] = grp["dv1_enf_count"].fillna(0) + grp["dv1_census_extra"].fillna(0)
    grp["dv2_fine_amount"] = grp["dv2_fine_amount"].fillna(0.0)
    grp["dv2_ex65"] = grp["dv2_ex65"].fillna(0.0)
    grp["dv2_fine_ccy"] = "EUR"
    base_basis = grp["dv_match_basis"].fillna("").astype(str)
    extra_basis = grp["dv_match_basis_census"].fillna("").astype(str)
    grp["dv_match_basis"] = [
        (a + " | " + b) if a and b else (a or b) for a, b in zip(base_basis, extra_basis)
    ]
    grp = grp.drop(columns=["dv1_census_extra", "dv_match_basis_census"])

    # --- Extension E: dv1_all_enf_count robustness column (does not feed
    # dv1_enf_count) -- adds census no_violation rows, which may introduce
    # new firm-years (e.g. meta-2025) with dv1_enf_count 0. ---
    nv = _census_no_violation_counts(census)
    grp = grp.merge(nv, on=["firm_id", "year"], how="outer")
    grp["dv1_enf_count"] = grp["dv1_enf_count"].fillna(0).astype(int)
    grp["dv2_fine_amount"] = grp["dv2_fine_amount"].fillna(0.0)
    grp["dv2_ex65"] = grp["dv2_ex65"].fillna(0.0)
    grp["dv2_fine_ccy"] = "EUR"
    grp["dv_match_basis"] = grp["dv_match_basis"].fillna("")
    grp["no_violation_count"] = grp["no_violation_count"].fillna(0).astype(int)
    grp["dv1_all_enf_count"] = grp["dv1_enf_count"] + grp["no_violation_count"]
    grp = grp.drop(columns=["no_violation_count"])

    # --- dv2_ex65 fail-loud invariants (R24) ---
    assert (grp["dv2_ex65"] >= -_EUR_TOL).all(), "dv2_ex65 went negative"
    assert (grp["dv2_ex65"] <= grp["dv2_fine_amount"] + _EUR_TOL).all(), (
        "dv2_ex65 exceeds dv2_fine_amount on at least one firm-year"
    )
    changed = set(grp.loc[grp["dv2_ex65"] < grp["dv2_fine_amount"] - _EUR_TOL, "firm_id"])
    assert changed <= ART65_CORRECTED_FIRMS, (
        f"dv2_ex65 differs from dv2_fine_amount for {sorted(changed - ART65_CORRECTED_FIRMS)}, "
        f"outside the Article-65 firms {sorted(ART65_CORRECTED_FIRMS)}"
    )

    # Sanity check
    assert set(grp["firm_id"]) <= BIGTECH_FIRM_IDS, (
        f"Unexpected firm_ids: {set(grp['firm_id']) - BIGTECH_FIRM_IDS}"
    )

    return grp[
        ["firm_id", "year", "dv1_enf_count", "dv1_all_enf_count", "dv2_fine_amount",
         "dv2_ex65", "dv2_fine_ccy", "dv_match_basis"]
    ]
