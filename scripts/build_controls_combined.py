#!/usr/bin/env python3
"""Assemble controls_combined.csv from the 4 verification corporate-group exports.

Independent Orbis re-pull verification (2026-05-18). Reads the 4 controls/
*.xlsx corporate-group ownership exports, applies the verification filter
(Country ISO = IE AND Total % > 50.00, Orbis GUO def = min path 50.01%),
and emits a unified entity/BvD/ownership table for diffing against
data/ie/orbis/2026-05-04_cohort_pull/cohort_subsidiaries.csv.

Filter classification (stop-and-verify; nothing silently dropped):
  numeric_gt50  Total% is numeric and > 50.00            -> KEEP
  wholly_owned  Total% == 'WO' (wholly owned, = 100%)    -> KEEP
                (README BOI-verified set explicitly kept WO rows)
  edge_na_dir   Total% is n.a./blank but Direct% > 50      -> FLAG (human decides)
                or Direct% == 'WO'
  excluded      Total% numeric <= 50.00, or otherwise     -> EXCLUDE
"""
import csv
import glob
import os

import openpyxl

CONTROLS = os.path.join(
    os.path.dirname(__file__), "..",
    "data", "ie", "orbis", "2026-05-18_verification_repull", "controls",
)
OUT = os.path.join(CONTROLS, "controls_combined.csv")

# seed BvD id -> human firm label (controls taken as given)
SEED_FIRM = {
    "IE593672": "Bank of Ireland",
    "IE473446": "Centric Health",          # anchor; GUO Primary Slainte IE616838
    "FR879579852": "VIEC",                  # GUO Newco Emera
    "GB01833679": "Vodafone Ireland",       # GUO Vodafone Group plc
}

# corporate-group export column layout (0-based) after the 2 header rows:
# 0 GUO-Name 1 GUO-BvDID 2 GUO-Country
# 3 Sub-Level 4 Sub-Name 5 Sub-BvDID 6 Sub-Country 7 Direct% 8 Total% 9 Source 10 Date


def num(v):
    if v is None:
        return None
    s = str(v).strip().replace(",", "")
    try:
        return float(s)
    except ValueError:
        return None


def classify(total_raw, direct_raw):
    t = (str(total_raw).strip() if total_raw is not None else "")
    d = (str(direct_raw).strip() if direct_raw is not None else "")
    tn = num(total_raw)
    dn = num(direct_raw)
    if tn is not None and tn > 50.00:
        return "numeric_gt50", True
    if t.upper() == "WO":
        return "wholly_owned", True
    if (tn is None or t in ("", "n.a.")) and (
        (dn is not None and dn > 50.00) or d.upper() == "WO"
    ):
        return "edge_na_dir", False  # flagged: human decides at checkpoint
    return "excluded", False


def seed_from_filename(fn):
    # verify_<firm>_<SEED>_corpgroup_2026-05-18.xlsx
    parts = os.path.basename(fn).split("_")
    for p in parts:
        if p in SEED_FIRM:
            return p
    # fallback: scan
    for s in SEED_FIRM:
        if s in os.path.basename(fn):
            return s
    return None


def main():
    rows = []
    for f in sorted(glob.glob(os.path.join(CONTROLS, "verify_*.xlsx"))):
        seed = seed_from_filename(f)
        firm = SEED_FIRM.get(seed, "?")
        wb = openpyxl.load_workbook(f, data_only=True)
        ws = wb[wb.sheetnames[-1]]
        data = [r for r in list(ws.iter_rows(values_only=True))[2:]
                if any(c is not None for c in r)]
        if not data:
            continue
        guo_name, guo_bvd, guo_country = data[0][0], data[0][1], data[0][2]
        # GUO row itself (the cohort parent / seed entity)
        rows.append({
            "firm": firm, "seed_bvdid": seed, "role": "GUO",
            "level": "0", "name": guo_name, "bvd_id": guo_bvd,
            "sub_country": guo_country, "direct_pct": "", "total_pct": "",
            "source": "", "date": "",
            "guo_name": guo_name, "guo_bvdid": guo_bvd,
            "guo_country": guo_country,
            "filter_class": "guo", "is_ie": str(guo_country == "IE"),
            "source_file": os.path.basename(f),
        })
        for r in data:
            sub_country = (str(r[6]).strip() if len(r) > 6 and r[6] is not None
                           else "")
            cls, _keep = classify(r[8] if len(r) > 8 else None,
                                  r[7] if len(r) > 7 else None)
            rows.append({
                "firm": firm, "seed_bvdid": seed, "role": "subsidiary",
                "level": r[3], "name": r[4], "bvd_id": r[5],
                "sub_country": sub_country,
                "direct_pct": r[7] if len(r) > 7 else "",
                "total_pct": r[8] if len(r) > 8 else "",
                "source": r[9] if len(r) > 9 else "",
                "date": r[10] if len(r) > 10 else "",
                "guo_name": guo_name, "guo_bvdid": guo_bvd,
                "guo_country": guo_country,
                "filter_class": cls,
                "is_ie": str(sub_country == "IE"),
                "source_file": os.path.basename(f),
            })

    cols = ["firm", "seed_bvdid", "role", "level", "name", "bvd_id",
            "sub_country", "direct_pct", "total_pct", "source", "date",
            "guo_name", "guo_bvdid", "guo_country", "filter_class",
            "is_ie", "source_file"]
    with open(OUT, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)

    # ---- summary for the stop-and-verify checkpoint -------------------------
    print(f"Wrote {OUT}  ({len(rows)} rows)\n")
    KEEP = {"numeric_gt50", "wholly_owned"}
    for seed, firm in SEED_FIRM.items():
        fr = [r for r in rows if r["seed_bvdid"] == seed]
        guo = next((r for r in fr if r["role"] == "GUO"), None)
        ie_keep = [r for r in fr if r["is_ie"] == "True"
                   and r["filter_class"] in KEEP]
        ie_edge = [r for r in fr if r["is_ie"] == "True"
                   and r["filter_class"] == "edge_na_dir"]
        print(f"### {firm}  (seed {seed})")
        if guo:
            print(f"  GUO: {guo['name']} [{guo['bvd_id']}] "
                  f"({guo['guo_country']})")
        print(f"  IE entities passing filter "
              f"(Total% >50.00 or WO): {len(ie_keep)}")
        for r in ie_keep:
            print(f"    {r['bvd_id']:<14} {str(r['name'])[:48]:<48} "
                  f"L{r['level']}  D={r['direct_pct']} T={r['total_pct']}")
        if ie_edge:
            print(f"  -- EDGE (Total%=n.a., Direct%>50) — "
                  f"NEEDS DECISION: {len(ie_edge)}")
            for r in ie_edge:
                print(f"    {r['bvd_id']:<14} {str(r['name'])[:48]:<48} "
                      f"L{r['level']}  D={r['direct_pct']} T={r['total_pct']}")
        print()


if __name__ == "__main__":
    main()
