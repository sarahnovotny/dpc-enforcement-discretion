"""Build the public-release snapshot tree for sarahnovotny/dpc-enforcement-discretion.

Copies every git-tracked file under the thesis root into a target directory,
excluding the licence-restricted raw files decided in PROCESS_LOG entry 62
(make-public prep, 2026-08-02). The script only BUILDS the tree — it never
creates a repo, commits, or pushes; those steps are in the HANDOFF flip-day
runbook and stay manual.

Fail-loud guarantees:
  - every exclusion pattern must match at least one tracked file (a zero-match
    pattern means a rename broke the list — abort);
  - after copying, no excluded file may exist in the target;
  - no Orbis-class file may ship undeclared: any xlsx, or any data/ path naming
    "orbis" that is neither a README nor a KEEP_EXCEPTIONS entry, aborts the
    build (canary added 2026-08-05 after the verification-re-pull near-miss);
  - if private_notes/pii_needles.txt exists (gitignored, one needle per line),
    no needle may appear in any text-extractable file in the target — this
    re-verifies the FOI redaction without committing the needles themselves.

Usage (from the thesis root):
    python scripts/build_public_snapshot.py [--target ../dpc-enforcement-discretion]
"""
from __future__ import annotations

import argparse
import fnmatch
import shutil
import subprocess
import sys
from pathlib import Path

THESIS_ROOT = Path(__file__).resolve().parent.parent

# Exclusion patterns, relative to the thesis root. Rationale per pattern; the
# licence verdicts are in DATA_SOURCES.md and the 2026-08-02 audit
# (PROCESS_LOG entry 62).
EXCLUDE_PATTERNS: dict[str, str] = {
    # --- Author-excluded (not a licence matter) ---
    "CLAUDE.md": "internal AI-assisted-session orientation doc (author decision 2026-08-05); PROCESS_LOG is the public process record",
    # --- Orbis (Bureau van Dijk / Moody's): raw exports + entity-level tidies ---
    "data/eu/orbis/Export *": "Orbis raw export (subscription data)",
    "data/eu/orbis/bigtech_eu_subsidiaries.csv": "Orbis entity-level extract",
    "data/eu/orbis/subsidiaries_company_country.csv": "Orbis entity-level extract",
    "data/eu/orbis/validation/*.csv": "validation crosschecks embed Orbis entity-level values (regenerable via validate_orbis.py)",
    # IE tree restructured 2026-08-05: data/ie/orbis/<date>_<description>/
    # (PROCESS_LOG entry 72). NOTE fnmatch "*" crosses "/" — never reintroduce a
    # bare "data/ie/orbis/*" pattern; it would exclude every README in the tree.
    "data/ie/orbis/2026-05-04_cohort_pull/*": "Orbis raw exports + cohort books (subscription data; capture holds no README — whole directory excluded)",
    "data/ie/orbis/2026-05-18_verification_repull/controls/verify_*.xlsx": "Orbis raw corporate-group exports (verification re-pull)",
    "data/ie/orbis/2026-05-18_verification_repull/controls/controls_combined.csv": "Orbis entity-level ownership extract",
    "data/ie/orbis/2026-05-18_verification_repull/controls/DISCREPANCY_REPORT.md": "script-generated diff transcribing Orbis entity-level ownership rows",
    "data/ie/orbis/2026-05-19_centric_gapfill/centric_financials.csv": "Orbis entity-level extract",
    "data/ie/orbis/2026-06-19_bigtech_backbone27/bigtech_ie_batch27_2026-06-19.xlsx": "Orbis raw export",
    "data/ie/orbis/2026-06-19_bigtech_backbone27/bigtech_orbis_tidy.csv": "Orbis entity-level tidy",
    "data/ie/orbis/2026-07-02_bigtech_batch46/bigtech_ie_batch46_2026-07-02.xlsx": "Orbis raw export",
    "data/ie/orbis/2026-07-02_bigtech_batch46/bigtech_orbis_tidy.csv": "Orbis entity-level tidy",
    "data/ie/orbis/2026-07-02_controls_eur/controls_eur_2026-07-02.xlsx": "Orbis raw export",
    # --- LobbyFacts.eu: no reuse licence stated on the site ---
    "data/eu/lobbying/_raw_history/lobbyfacts_*.html": "LobbyFacts raw HTML capture (no licence stated; underlying TR data retained in derived CSVs)",
    # --- CRO: filed financial statements (PSI charging clause) ---
    "data/ie/cro/linkedin_477441/CR*.pdf": "CRO filed financial statement (PSI redistribution restricted; transcribed facts retained)",
}

# Files kept deliberately despite sitting in excluded neighbourhoods — listed
# so a reviewer can see the keep-vs-drop line explicitly.
KEEP_NOTES = [
    "data/eu/orbis/orbis_data_request.md / orbis_query_guide.md / orbis_company_list.txt (author-authored)",
    "data/eu/orbis/subsidiaries_country_totals.csv (country-level aggregate — reportable)",
    "data/ie/orbis/*/README.md (author-authored provenance; the batch46 README carries the 46-ID roster, the verification README the method, seed IDs and zero-mismatch finding)",
    "data/ie/orbis/2026-07-06_linkedin_check/ (author-written lookup reports; reported findings; named in KEEP_EXCEPTIONS for the canary)",
    "data/ie/cro/linkedin_477441/README.md + linkedin_477441_financials.csv (transcribed facts, per-cell citations)",
    "data/ie/processed/*.csv panels (decision 2026-08-02: ship, pending TCD Library confirmation of Orbis-derived columns)",
    "data/eu/enforcement/*.csv (CC BY-NC-SA 4.0 with attribution — see LICENSE tier 3a)",
]

# Keep-list overrides: patterns above are pruned of these exact survivors.
KEEP_EXCEPTIONS = {
    "data/eu/orbis/orbis_data_request.md",
    "data/eu/orbis/orbis_query_guide.md",
    "data/eu/orbis/orbis_company_list.txt",
    "data/eu/orbis/subsidiaries_country_totals.csv",
    # linkedin_check lookup reports: author-written findings, kept deliberately;
    # named here so the orbis-canary recognises them as intentional.
    "data/ie/orbis/2026-07-06_linkedin_check/orbis_477441_lookup.md",
    "data/ie/orbis/2026-07-06_linkedin_check/orbis_477442_report.md",
    "data/ie/orbis/2026-07-06_linkedin_check/orbis_linkedin_suggest.md",
    # canary catches 2026-08-05, ruled keepers: the author's 13-name parent query
    # list, and the hand-curated cohort construction record (identifiers, public
    # CRO/fine facts and author notes — no Orbis data values).
    "data/eu/orbis_company_list.txt",
    "data/ie/manual/cohort_orbis_ids.csv",
}


def tracked_files() -> list[str]:
    out = subprocess.run(
        ["git", "ls-files", "--", "."],
        cwd=THESIS_ROOT, capture_output=True, text=True, check=True,
    ).stdout
    return [line for line in out.splitlines() if line.strip()]


def is_excluded(relpath: str) -> str | None:
    if relpath in KEEP_EXCEPTIONS:
        return None
    for pattern, reason in EXCLUDE_PATTERNS.items():
        if fnmatch.fnmatch(relpath, pattern):
            return reason
    return None


def transformed_gitignore() -> str:
    """Public-repo .gitignore: thesis-scoped entries with the prefix stripped."""
    src = (THESIS_ROOT.parent / ".gitignore").read_text().splitlines()
    lines: list[str] = []
    for line in src:
        stripped = line.strip()
        if stripped.startswith("ASDS_thesis/"):
            lines.append(stripped.removeprefix("ASDS_thesis/"))
        elif stripped.startswith("technical_sovereignty_index/"):
            continue  # other private project, not part of the release
        else:
            lines.append(line)
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", default=str(THESIS_ROOT.parent.parent / "dpc-enforcement-discretion"))
    args = ap.parse_args()
    target = Path(args.target).resolve()
    if target.exists() and any(target.iterdir()):
        print(f"ABORT: target {target} exists and is not empty", file=sys.stderr)
        return 1

    files = tracked_files()

    # fail-loud: every pattern must match something
    dead_patterns = [
        p for p in EXCLUDE_PATTERNS
        if not any(fnmatch.fnmatch(f, p) for f in files)
    ]
    if dead_patterns:
        print(f"ABORT: exclusion patterns match no tracked file (rename?): {dead_patterns}", file=sys.stderr)
        return 1

    ship, excluded = [], []
    for rel in files:
        reason = is_excluded(rel)
        if reason:
            excluded.append((rel, reason))
        else:
            ship.append(rel)

    # fail-loud canary: no Orbis-class artifact ships undeclared. Every tracked
    # xlsx in this repo is an Orbis raw (census 2026-08-05, PROCESS_LOG entry 72),
    # so there is no xlsx allowlist; a data/ path containing "orbis" ships only
    # as a README or a named KEEP_EXCEPTIONS entry. This catches a future stray
    # capture wherever in the tree it lands — the 2026-05-18 verification
    # re-pull sat outside every audited tree and shipped unnoticed until then.
    suspicious = []
    for rel in ship:
        low = rel.lower()
        if low.endswith((".xlsx", ".xls")):
            suspicious.append(rel)
        elif (rel.startswith("data/") and "orbis" in low
                and Path(rel).name != "README.md" and rel not in KEEP_EXCEPTIONS):
            suspicious.append(rel)
    if suspicious:
        print(f"ABORT: Orbis-class files would ship (extend EXCLUDE_PATTERNS, or add to KEEP_EXCEPTIONS deliberately): {suspicious}", file=sys.stderr)
        return 1

    copied = []
    for rel in ship:
        dst = target / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(THESIS_ROOT / rel, dst)
        copied.append(rel)

    (target / ".gitignore").write_text(transformed_gitignore())

    # verify: no excluded path present in target
    leaked = [rel for rel, _ in excluded if (target / rel).exists()]
    if leaked:
        print(f"ABORT: excluded files present in target: {leaked}", file=sys.stderr)
        return 1

    # verify: PII needles (if the local needle file exists) absent from target
    needle_file = THESIS_ROOT / "private_notes" / "pii_needles.txt"
    if needle_file.exists():
        needles = [n.strip() for n in needle_file.read_text().splitlines() if n.strip()]
        hits = []
        for path in target.rglob("*"):
            if not path.is_file():
                continue
            try:
                text = path.read_bytes().decode("utf-8", errors="ignore")
            except OSError:
                continue
            hits += [(str(path.relative_to(target)), n) for n in needles if n in text]
        # PDFs need text-layer extraction, not byte scan
        try:
            import fitz  # PyMuPDF
            for pdf in target.rglob("*.pdf"):
                doc = fitz.open(pdf)
                text = "".join(page.get_text() for page in doc)
                doc.close()
                hits += [(str(pdf.relative_to(target)), n) for n in needles if n in text]
        except ImportError:
            print("WARN: PyMuPDF unavailable — PDF text layers not needle-checked", file=sys.stderr)
        if hits:
            print(f"ABORT: PII needles found in target: {[(f, 'needle #%d' % needles.index(n)) for f, n in hits]}", file=sys.stderr)
            return 1
        print(f"PII needle check: {len(needles)} needles, 0 hits (bytes + PDF text layers)")
    else:
        print("NOTE: private_notes/pii_needles.txt not found — PII needle check skipped")

    manifest = target / "SNAPSHOT_MANIFEST.md"
    lines = [
        "# Public snapshot manifest",
        "",
        f"Built from the private archive by scripts/build_public_snapshot.py.",
        f"Files copied: {len(copied)} · files excluded: {len(excluded)}",
        "",
        "## Excluded (licence-restricted or author-excluded; see LICENSE tier 3 and DATA_SOURCES.md)",
        "",
    ]
    lines += [f"- `{rel}` — {reason}" for rel, reason in excluded]
    lines += ["", "## Kept deliberately (the keep-vs-drop line)", ""]
    lines += [f"- {note}" for note in KEEP_NOTES]
    manifest.write_text("\n".join(lines) + "\n")

    print(f"copied {len(copied)} files, excluded {len(excluded)}, target: {target}")
    print(f"manifest: {manifest}")
    print("\nNext steps are manual — see HANDOFF.md 'Public-release runbook'.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
