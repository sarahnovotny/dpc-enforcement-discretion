"""Verify every quoted claim in `draft/thesis_numbers.md` still appears in `draft/thesis.md`.

The registry maps each numeric claim in the thesis to the pipeline artifact
that produces it, quoting the claim verbatim in its "Claim (as written)"
column. That quote is the join. When an editing pass rewords a sentence the
registry still quotes the old wording, and the mapping silently detaches: the
row still looks verified while pointing at text that no longer exists.

This script makes that check mechanical. Prior sessions ran it by eye, which
is unreliable at this scale — a naive substring check reports 37 false
failures on the current registry, so a human comparing by hand has to reason
past all of them before finding a real one.

Three markdown conventions in the registry must be honoured or they produce
those false failures:

1. **Elision.** Long quotes elide their middle with "…". Each segment must
   appear, in order, but the elided material is unconstrained. This alone
   accounts for 32 of the 37.
2. **Emphasis inside a quoted span.** The registry quotes "an underpowered
   null" where the body has "an **underpowered null**".
3. **Escaped punctuation.** The registry writes "GNI\\*" so a bare asterisk
   does not italicise the rest of the table row; the body writes "GNI*".

Two outcomes are distinguished, because they need different responses:

- **Hard mismatch** — the claim is not in the thesis at all. Either the text
  was reworded and the row needs re-syncing in the same commit, or a pinned
  claim was deleted, which is a defect. Exit code 1.
- **Soft drift** — the claim is present but quoted at a different sentence
  boundary, differing only in case or terminal punctuation. Worth reporting,
  not worth failing. Four rows (29, 68, 82, 89) have carried soft drift since
  before this script existed.

Usage:
    python scripts/validate_thesis_registry.py
    python scripts/validate_thesis_registry.py --verbose
    python scripts/validate_thesis_registry.py --thesis path --registry path

Exit 0 when no hard mismatch is found, 1 otherwise.
"""

from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from pathlib import Path

DEFAULT_THESIS = Path("draft/thesis.md")
DEFAULT_REGISTRY = Path("draft/thesis_numbers.md")

# Registry rows carrying soft drift before this script was written (2026-08-03,
# PROCESS_LOG entry 65). Recorded so a future run can tell the baseline from
# new drift. Not enforced — the script reports counts, it does not gate on them.
KNOWN_SOFT_DRIFT_ROWS = (29, 68, 82, 89)

_ELISION = re.compile(r"\s*(?:…|\.\.\.)\s*")
_ESCAPED_PUNCT = re.compile(r"\\([\\`*_{}\[\]()#+.!-])")
_EMPHASIS = re.compile(r"\*{1,3}")
_QUOTED = re.compile(r'"([^"]+)"')
_WHITESPACE = re.compile(r"\s+")

_GLYPHS = (
    ("’", "'"), ("‘", "'"),
    ("“", '"'), ("”", '"'),
    ("—", "--"), ("–", "-"),
    (" ", " "),
)


def normalise(text: str) -> str:
    """Fold away differences a reader cannot see.

    Unifies quote and dash glyphs, unescapes markdown punctuation, strips
    emphasis markers, and collapses whitespace so a reflowed paragraph still
    matches. Deliberately preserves case: a fragment matching only
    case-insensitively has drifted to a new sentence boundary, which is worth
    reporting rather than hiding.
    """
    text = unicodedata.normalize("NFC", text)
    for glyph, plain in _GLYPHS:
        text = text.replace(glyph, plain)
    text = _ESCAPED_PUNCT.sub(r"\1", text)
    text = _EMPHASIS.sub("", text)
    return _WHITESPACE.sub(" ", text).strip()


def loosen(text: str) -> str:
    """Case-folded, trailing-punctuation-stripped form.

    A fragment matching only after this has not detached from the document. It
    is quoted at a different sentence boundary or with different terminal
    punctuation.
    """
    return normalise(text).casefold().rstrip(" ,.;:")


def registry_rows(registry_text: str) -> list[tuple[int, str]]:
    """Yield (row_number, quoted_fragment) for every quoted claim.

    A row may quote more than once, e.g. when a claim is pinned at two
    locations; each quote is checked independently. Rows whose claim column
    holds no quoted string (pure-value rows such as "Table 5.1 per-firm
    counts") contribute nothing and are skipped.
    """
    rows: list[tuple[int, str]] = []
    for line in registry_text.splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2 or not cells[0].isdigit():
            continue
        for fragment in _QUOTED.findall(cells[1]):
            rows.append((int(cells[0]), fragment))
    return rows


def check(thesis_text: str, registry_text: str) -> dict:
    """Return {'rows', 'fragments', 'hard', 'soft'} for a thesis/registry pair."""
    haystack = normalise(thesis_text)
    haystack_loose = loosen(thesis_text)
    rows = registry_rows(registry_text)

    hard: list[tuple[int, str]] = []
    soft: list[tuple[int, str]] = []

    for number, fragment in rows:
        segments = [s for s in _ELISION.split(fragment) if s.strip()]
        cursor = loose_cursor = 0
        for segment in segments:
            needle = normalise(segment)
            found = haystack.find(needle, cursor)
            if found != -1:
                # Advance BOTH cursors. `loosen` only casefolds and strips the
                # document's trailing punctuation, so indices align between the
                # two haystacks. Leaving the loose cursor behind would let the
                # fallback match text before an already-matched segment, which
                # turns an out-of-order quote into spurious soft drift.
                cursor = loose_cursor = found + len(needle)
                continue
            # Exact match failed. Try the loose form before calling it missing.
            loose_needle = loosen(segment)
            loose_found = haystack_loose.find(loose_needle, loose_cursor)
            label = segment if len(segments) == 1 else f"[segment] {segment}"
            if loose_found != -1:
                soft.append((number, label))
                loose_cursor = loose_found + len(loose_needle)
            else:
                hard.append((number, label))
                break

    return {
        "rows": len({n for n, _ in rows}),
        "fragments": len(rows),
        "hard": hard,
        "soft": soft,
    }


def _report(label: str, items: list[tuple[int, str]]) -> None:
    print(f"\n{label}")
    for number, fragment in items:
        shown = fragment if len(fragment) <= 100 else fragment[:97] + "..."
        print(f'  row {number:>3}: "{shown}"')


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--thesis", type=Path, default=DEFAULT_THESIS)
    parser.add_argument("--registry", type=Path, default=DEFAULT_REGISTRY)
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args(argv)

    for path in (args.thesis, args.registry):
        if not path.exists():
            print(f"FAIL: missing {path}")
            return 1

    result = check(args.thesis.read_text(encoding="utf-8"),
                   args.registry.read_text(encoding="utf-8"))

    print(f"registry rows with quoted fragments: {result['rows']}")
    print(f"quoted fragments checked            : {result['fragments']}")
    print(f"hard mismatches (claim not in body) : {len(result['hard'])}")
    print(f"soft drift (case/punctuation only)  : {len(result['soft'])}")

    if result["soft"]:
        _report("SOFT DRIFT — claim present, quoted at a different boundary:",
                result["soft"])

    if result["hard"]:
        _report("HARD MISMATCH — fragment absent from the thesis:", result["hard"])
        print("\nRe-sync each row's \"Claim (as written)\" to the current wording "
              "in the same commit, leaving Value, Source artifact and Verified "
              "date untouched. If the claim was deleted rather than reworded, "
              "restore it or relocate it to an appendix.")
        return 1

    if args.verbose:
        print("\nall fragments located")
    return 0


if __name__ == "__main__":
    sys.exit(main())
