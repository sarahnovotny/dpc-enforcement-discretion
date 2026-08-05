"""Tests for scripts/validate_thesis_registry.py.

The fixture cases are the three markdown conventions that made a naive
substring check unusable on the real registry, plus the hard/soft split that
tells a reworded sentence apart from a deleted claim.
"""
import textwrap
from pathlib import Path

import validate_thesis_registry as vtr

REPO_ROOT = Path(__file__).resolve().parent.parent

THESIS = textwrap.dedent("""\
    # Title

    ## 1. Introduction

    The confirmatory cell estimates a coefficient of 0.0063 per percentage
    point of GNI*, which is the wrong direction for suppression.

    So the rule-certified verdict is an **underpowered null**.

    A year-level series with eight values supports neither assumption.

    ## References
    """)

REGISTRY = textwrap.dedent("""\
    # Numbers map

    | # | Claim (as written) | Value | Source artifact | Locator | Verified |
    |---|---|---|---|---|---|
    | 1 | "a coefficient of 0.0063 per percentage point of GNI\\*" | 0.006293 | a.md | x | 2026-07-08 |
    | 2 | "the rule-certified verdict is an underpowered null" | text | b.md | y | 2026-07-08 |
    | 3 | "The confirmatory cell estimates … the wrong direction for suppression" | n/a | c.md | z | 2026-07-08 |
    | 4 | Table 5.1 per-firm counts, no quoted fragment | as printed | d.md | w | 2026-07-08 |
    """)


def _check(thesis=THESIS, registry=REGISTRY):
    return vtr.check(thesis, registry)


def test_escaped_punctuation_matches_bare_body_text():
    """Registry writes GNI\\* so the asterisk does not italicise the row."""
    assert _check()["hard"] == []


def test_emphasis_in_body_does_not_break_a_plain_quote():
    """Body has **underpowered null**; the registry quotes it plain."""
    result = _check()
    assert not any(row == 2 for row, _ in result["hard"])


def test_elision_spans_intervening_text():
    """A quote elided with … must match segment by segment, in order."""
    result = _check()
    assert not any(row == 3 for row, _ in result["hard"])


def test_elided_segments_must_appear_in_order():
    """Reversing the segments is a mismatch, not a match."""
    reversed_registry = REGISTRY.replace(
        '"The confirmatory cell estimates … the wrong direction for suppression"',
        '"the wrong direction for suppression … The confirmatory cell estimates"',
    )
    result = _check(registry=reversed_registry)
    assert any(row == 3 for row, _ in result["hard"])


def test_rows_without_a_quoted_fragment_are_skipped():
    """Row 4 pins a value but quotes nothing, so it is not checked."""
    result = _check()
    assert result["rows"] == 3
    assert result["fragments"] == 3


def test_reworded_sentence_is_a_hard_mismatch():
    thesis = THESIS.replace("the wrong direction for suppression",
                            "not the direction suppression predicts")
    result = _check(thesis=thesis)
    assert any(row == 3 for row, _ in result["hard"])


def test_case_only_difference_is_soft_drift_not_hard():
    """A claim quoted at a different sentence boundary is present, not lost."""
    registry = REGISTRY.replace(
        '"the rule-certified verdict is an underpowered null"',
        '"The rule-certified verdict is an underpowered null"',
    )
    result = _check(registry=registry)
    assert result["hard"] == []
    assert any(row == 2 for row, _ in result["soft"])


def test_trailing_punctuation_difference_is_soft_drift():
    registry = REGISTRY.replace(
        '"a coefficient of 0.0063 per percentage point of GNI\\*"',
        '"a coefficient of 0.0063 per percentage point of GNI\\*;"',
    )
    result = _check(registry=registry)
    assert result["hard"] == []
    assert any(row == 1 for row, _ in result["soft"])


def test_deleted_claim_is_reported_hard():
    thesis = THESIS.replace(
        "A year-level series with eight values supports neither assumption.\n", "")
    registry = REGISTRY + '| 5 | "A year-level series with eight values" | 8 | e.md | v | 2026-07-08 |\n'
    result = _check(thesis=thesis, registry=registry)
    assert any(row == 5 for row, _ in result["hard"])


# --- Real-artifact pins -------------------------------------------------
# Structural guards on the shipped files, in the pattern the other test
# modules use. These fail loudly if an editing pass detaches the registry.

def test_real_registry_has_no_hard_mismatches():
    result = vtr.check(
        (REPO_ROOT / "draft/thesis.md").read_text(encoding="utf-8"),
        (REPO_ROOT / "draft/thesis_numbers.md").read_text(encoding="utf-8"),
    )
    assert result["hard"] == [], (
        "A registry row quotes wording no longer in the thesis. Re-sync the "
        "row's Claim column, leaving Value/artifact/Verified untouched."
    )


def test_real_registry_soft_drift_stays_at_the_known_baseline():
    """Four rows carried soft drift before this checker existed (entry 65).

    New soft drift is not a failure in itself, but it should be a deliberate
    choice rather than a surprise, so the baseline is pinned.
    """
    result = vtr.check(
        (REPO_ROOT / "draft/thesis.md").read_text(encoding="utf-8"),
        (REPO_ROOT / "draft/thesis_numbers.md").read_text(encoding="utf-8"),
    )
    assert sorted({row for row, _ in result["soft"]}) == list(
        vtr.KNOWN_SOFT_DRIFT_ROWS)
