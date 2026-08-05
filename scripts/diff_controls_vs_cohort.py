#!/usr/bin/env python3
"""Diff the independent re-pull verified IE entity sets against the recorded
data/ie/orbis/2026-05-04_cohort_pull/cohort_subsidiaries.csv.

Decisions in force (Sarah, 2026-05-18):
  * edge_na_dir (Total%=n.a., Direct%>50) is treated as CONTROLLED (kept).
  * Verified set is deduplicated to unique BvD ID (shallowest level kept).

Output: data/ie/orbis/2026-05-18_verification_repull/controls/DISCREPANCY_REPORT.md
"""
import csv
import os
from collections import defaultdict

BASE = os.path.join(os.path.dirname(__file__), "..")
CTRL = os.path.join(BASE, "data", "ie", "orbis", "2026-05-18_verification_repull", "controls")
COMBINED = os.path.join(CTRL, "controls_combined.csv")
COHORT = os.path.join(BASE, "data", "ie", "orbis", "2026-05-04_cohort_pull", "cohort_subsidiaries.csv")
OUT = os.path.join(CTRL, "DISCREPANCY_REPORT.md")

KEEP = {"numeric_gt50", "wholly_owned", "edge_na_dir"}

# GUO-BvD -> firm label (controls taken as given)
GUO_FIRM = {
    "IE593672": "Bank of Ireland",
    "IE616838": "Centric Health",     # Primary Slainte (GUO of IE473446 group)
    "FR879579852": "VIEC",            # Newco Emera
    "GB01833679": "Vodafone Ireland",
}
SEED_FIRM = {
    "IE593672": "Bank of Ireland", "IE473446": "Centric Health",
    "FR879579852": "VIEC", "GB01833679": "Vodafone Ireland",
}


def level_depth(lv):
    s = str(lv)
    return s.count(".") + (0 if s in ("0", "") else 1)


def load_verified():
    """firm -> {bvd: row}  deduped, IE-only, filter passed (or IE GUO)."""
    per = defaultdict(dict)
    names = {}
    with open(COMBINED, newline="") as fh:
        for r in csv.DictReader(fh):
            firm = SEED_FIRM.get(r["seed_bvdid"], r["firm"])
            bvd = (r["bvd_id"] or "").strip()
            if not bvd:
                continue
            is_ie = r["is_ie"] == "True"
            cls = r["filter_class"]
            keep = (is_ie and cls in KEEP) or (
                r["role"] == "GUO" and r["guo_country"] == "IE")
            if not keep:
                continue
            names[bvd] = r["name"]
            cur = per[firm].get(bvd)
            if cur is None or level_depth(r["level"]) < level_depth(
                    cur["level"]):
                per[firm][bvd] = r
    return per, names


def load_cohort():
    """firm -> {bvd: name}; plus unmapped rows list."""
    per = defaultdict(dict)
    unmapped = []
    with open(COHORT, encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            bvd = (r["BvD ID number"] or "").strip()
            if not bvd:
                continue
            nm = r["Company name Latin alphabet"]
            guo = (r["GUO - BvD ID number"] or "").strip()
            ctry = r["Country ISO code"]
            firm = GUO_FIRM.get(guo)
            if firm is None:
                unmapped.append((bvd, nm, guo or "(blank)",
                                 r["GUO - Name"], ctry))
                continue
            per[firm][bvd] = nm
    return per, unmapped


def main():
    ver, vnames = load_verified()
    coh, unmapped = load_cohort()
    firms = ["Bank of Ireland", "Centric Health", "VIEC", "Vodafone Ireland"]

    L = []
    w = L.append
    w("# Discrepancy Report — Independent Orbis Re-Pull vs cohort_subsidiaries.csv")
    w("")
    w("**Date:** 2026-05-18  ·  **Session:** thesis_orbis-verify-controls")
    w("")
    w("**Method:** each control seeded by its recorded GUO/anchor BvD ID, "
      "corporate-group custom Excel export, filtered Country ISO = IE.")
    w("**Decisions in force (Sarah, 2026-05-18):** `edge_na_dir` "
      "(Total% = n.a. with Direct% > 50) counted as controlled; verified "
      "set deduplicated to unique BvD ID (shallowest ownership path kept).")
    w("")
    w("Join key: **exact BvD ID**. No name-similarity inference.")
    w("")

    for firm in firms:
        vset = set(ver.get(firm, {}))
        cset = set(coh.get(firm, {}))
        both = sorted(vset & cset)
        cohort_only = sorted(cset - vset)
        repull_only = sorted(vset - cset)
        w(f"## {firm}")
        w("")
        w(f"- Re-pull verified IE entities (unique BvD): **{len(vset)}**")
        w(f"- Cohort IE entities (cohort_subsidiaries.csv): **{len(cset)}**")
        w(f"- Exact-ID matches in both: **{len(both)}**")
        w(f"- Cohort-only (recorded, NOT in re-pull): **{len(cohort_only)}**")
        w(f"- Re-pull-only (in re-pull, NOT recorded): **{len(repull_only)}**")
        w("")
        if both:
            w("**Matched (both):**")
            for b in both:
                w(f"- `{b}`  {vnames.get(b, coh[firm].get(b, ''))}")
            w("")
        if cohort_only:
            w("**Cohort-only — recorded but not reproduced:**")
            for b in cohort_only:
                w(f"- `{b}`  {coh[firm].get(b, '')}")
            w("")
        if repull_only:
            w(f"**Re-pull-only — reproduced but not in recorded cohort "
              f"({len(repull_only)}):**")
            for b in repull_only:
                r = ver[firm][b]
                w(f"- `{b}`  {vnames.get(b, '')}  "
                  f"(L{r['level']}, D={r['direct_pct']} T={r['total_pct']}, "
                  f"{r['filter_class']})")
            w("")

    if unmapped:
        w("## Cohort rows not mapping to the 4 control GUOs")
        w("")
        w("These rows in `cohort_subsidiaries.csv` have a GUO that is not "
          "one of the 4 recorded control seeds — recorded under a different "
          "ownership resolution. Listed for manual reconciliation:")
        w("")
        for bvd, nm, guo, gn, ctry in unmapped:
            w(f"- `{bvd}`  {nm}  — GUO `{guo}` {gn} (Country {ctry})")
        w("")

    with open(OUT, "w") as fh:
        fh.write("\n".join(L) + "\n")
    print("Wrote", OUT)
    print("\n".join(L))


if __name__ == "__main__":
    main()
