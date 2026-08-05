"""Per-entity, time-invariant operating/holding classification for the Big Tech
IE panel. Drives the secondary NACE decomposition (spec section 6); the primary
disparity measure (wedge) does not use it.

Turnover is in THOUSANDS of EUR (Orbis 'th EUR'); the EUR5m/employee threshold is
therefore 5000 in these units.
"""

# Real-activity NACE (4-digit): operating
OPERATING_NACE = {
    "6311",  # data processing, hosting
    "6209", "6201", "6202", "6312",  # IT services / programming
    "5829",  # software publishing
    "4791",  # internet retail
    "6399",  # other information service activities
    "7111",  # architectural (Apple IC Mask Design)
    "6010",  # broadcasting (Snap-type media), kept conservative
}

# Head-office / financial / holding NACE: pass-through
HOLDING_NACE = {
    "7010",  # head offices
    "6499",  # other financial service activities (Double-Irish IP cos)
    "6420",  # activities of holding companies
    "6619", "6630",  # fund mgmt / other finance
    "6492",  # other credit granting
    "6810",  # buying/selling own real estate
}

# Named GDPR main establishments — always operating regardless of rev/emp.
# These 7 are the confirmed named-GDPR-main-establishment BvD IDs captured in
# the 2026-06-19 Orbis backbone (locked controller decision).
MAIN_ESTABLISHMENTS = {
    "IE462932",  # Meta Platforms Ireland
    "IE256796",  # Microsoft Ireland Operations
    "IE635755",  # TikTok Technology (ByteDance)
    "IE657921",  # Google EMEA (Alphabet)
    "IE503351",  # X Internet (X Corp)
    "IE536944",  # Pinterest Europe
    "IE390566",  # Amazon Data Services Ireland
}

EMPLOYEE_FLOOR = 10
REV_PER_EMP_THRESHOLD_TH = 5000  # th EUR per employee == EUR5m/employee


def _nace4(nace_code) -> str:
    s = "" if nace_code is None else str(nace_code).strip()
    return s[:4]


def classify_entity(bvd_id, nace_code, rep_turnover_th, rep_employees) -> str:
    """Return 'operating' or 'holding' for one IE entity using representative
    (across-year max) turnover and employees."""
    if str(bvd_id).strip() in MAIN_ESTABLISHMENTS:
        return "operating"
    nace = _nace4(nace_code)
    if nace in HOLDING_NACE:
        return "holding"
    emp = rep_employees if rep_employees not in (None, "") else 0
    try:
        emp = float(emp)
    except (TypeError, ValueError):
        emp = 0.0
    if nace in OPERATING_NACE and emp >= EMPLOYEE_FLOOR:
        return "operating"
    if rep_turnover_th is not None:
        t = float(rep_turnover_th)
        if emp <= 0 or (t / emp) > REV_PER_EMP_THRESHOLD_TH:
            return "holding"
    return "operating"  # operating-minor
