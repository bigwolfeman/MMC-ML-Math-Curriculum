"""Every numeric equality a trace prints must be true.

Q-DSL (2026-11-06) recomputed every `=` chain in 37,560 drawn rows with exact
fractions and found nine classes of false lines in TRAINED stages, all of them
certified: the certification oracles check the answer, not the lines on the
way to it. Examples, each a line a model would learn as a fact:

    $22 ÷ 7 = 3$                        floor quotient written as division (bands 2, 4)
    $1,822,093 = 1,822,094$ / $= 0$     a false relation restated (2.20-2.26)
    eval: x₁=2−(−11)/4=−11/4=19/4       Newton quotient as a middle term (77.x)
    |Aᶜ|=6−2=4/6 → P(Aᶜ)=2/3            count and probability glued (31.15)
    1/(1−(−11/16))=1/27/16=16/27        a fraction divisor without brackets (71.x, 74.x, 77.x, 80.14)
    $10000.05 = 10,000$                 rounding written with `=` (5.9.3, 6.21.2, 6.22.2)

This file keeps the class from returning. The checker is
`scripts/audit_numeric_equality.py` (its docstring states how a line is read).
The gate draws EVERY scheduled stage through the training path (every
generator of the stage, difficulty 1.0 under the stage digit limits, certified
under the training policy) and fails on any false equality, naming the stage,
generator, seed and line.

* Default run: seeds 0..9 of every generator of every scheduled stage
  (about 13,000 draws, 6 s on one core).
* Full run: ``OLYMPIAD_FULL_EQUALITY=1 pytest -m slow tests/generators/test_trace_numeric_equality.py``
  draws seeds 0..199 (263,000 draws, about 90 s on one core; the script
  ``python scripts/audit_numeric_equality.py --seeds 200 --workers 2`` does it in about 60 s).

The unit tests below are the falsification: the checker must fire on every
audited false line, and must not fire on the notation the curriculum uses on
purpose.
"""
from __future__ import annotations

import os

import pytest

from olympiad_data.core.types import Domain, Problem, ReasoningStep
from scripts import audit_numeric_equality as gate

DEFAULT_SEEDS = range(10)
FULL_SEEDS = range(200)

# --------------------------------------------------------------------------- the checker fires

AUDITED_FALSE_LINES = [
    # (line, a false pair it must report)
    ("$22 ÷ 7 = 3$, $7 × 3 = 21$, $22 − 21 = 1$", ("22 ÷ 7", "3")),
    ("$1,822,093 = 1,822,094$", ("1,822,093", "1,822,094")),
    ("$−4,386 = −8,046$", ("−4,386", "−8,046")),
    ("eval: x₁=2−(−11)/4=−11/4=19/4", ("2−(−11)/4", "−11/4")),
    ("eval: x₁=6−9/12=3/4=21/4", ("6−9/12", "3/4")),
    ("lemma: L_pac |Aᶜ|=6−2=4/6 → P(Aᶜ)=2/3", ("6−2", "4/6")),
    ("eval: Σ_(n≥0)r^n=1/(1−(−11/16))=1/27/16=16/27", ("1/(1−(−11/16))", "1/27/16")),
    ("eval: 1−1/3=2/3, B=2/2/3=3", ("2/2/3", "3")),
    ("eval: ρ=(1/25)/3/2=2/75", ("(1/25)/3/2", "2/75")),
    ("eval: u₀=(3/4−1)/−1/2=1/2", ("(3/4−1)/−1/2", "1/2")),
    ("eval: 2/3^4=16/81, x₄=(−11)·16/81+15=1039/81", ("2/3^4", "16/81")),
    ("$10000.05 = 10,000$", ("10000.05", "10,000")),
    ("$(99 ÷ 2) × 1.73 = 85.64$", ("(99 ÷ 2) × 1.73", "85.64")),
    ("$(1.53)^2 = 2.341$", ("(1.53)^2", "2.341")),
    ("$1000 ÷ 3.00 = 333.3333333333333333333333333333333333333$",
     ("1000 ÷ 3.00", "333.3333333333333333333333333333333333333")),
    ("= 4/5 + 1/5 = (4 + 1)/5 = 5/5, $\\gcd(5, 5) = 5$ = 1", ("5", "1")),
    ("$m = 0 → 0 = 99 → ∅$", ("0", "99")),
    ("wit: f(1)+f(2)=1+2=0", ("1+2", "0")),
    ("$7(8)-18 = 39$", ("7(8)-18", "39")),
]


@pytest.mark.parametrize("line,pair", AUDITED_FALSE_LINES)
def test_checker_reports_every_audited_false_line(line, pair):
    bad, checked = gate.check_line(line)
    assert checked, f"the checker read no equality in {line!r}; it is blind to this class"
    assert pair in [(b.lhs, b.rhs) for b in bad], f"{line!r}: reported {[(b.lhs, b.rhs) for b in bad]}"


# --------------------------------------------------------------------------- ...and only on false lines

TRUE_LINES = [
    "$⌊22 ÷ 7⌋ = 3$, $7 × 3 = 21$, $22 − 21 = 1$",     # the repaired band-2/4 digit step
    "1/2 ÷ 4/15 = 1/2 × 15/4",                          # band 3: `/` is a fraction bar, ÷ is division
    "$x=4,851÷(99/100)=4,900$",
    "eval: x₁=2−(−11)/4=2−(−11/4)=19/4",
    "lemma: L_pac |Aᶜ|=6−2=4 → P(Aᶜ)=4/6=2/3",
    "eval: Σ_(n≥0)r^n=1/(1−(−11/16))=1/(27/16)=16/27",
    "eval: 1−1/3=2/3, B=2/(2/3)=3",
    "eval: (2/3)^4=16/81",
    "$7(8)-18 = 38$, $3(8)+14 = 38$",
    "$10000.05 ≈ 10,000$",                               # rounding says ≈: not an equality
    "$94 = 8 × 11 + 6$",
    "$= 6$",                                            # a continuation: no link to the line above
    "$[1]/99,900=99/100$",                              # [1] is the area of triangle 1
    "$[25 > 73] = 0$",                                  # Iverson bracket
    "eval: 00: P=0,Q=0,!P=1 → (P^Q)=0^0=0 → φ=0|1=1",   # 34.1: ^ is XOR, | is OR
    "eval: 10: P=1,Q=0 → (P&Q)=1&0=0 → φ=0^1=1",
    "$\\gcd(8, 10) = 2$ → 4/5",
    "wit: f(1)+f(2)=1+2=3≡0 mod 3",
    "$\\frac{3}{4} = 0.75$",
    "$1,000 = 10^3$",
]


@pytest.mark.parametrize("line", TRUE_LINES)
def test_checker_accepts_true_and_deliberate_notation(line):
    bad, _ = gate.check_line(line)
    assert not bad, f"{line!r}: false positive {[(b.lhs, b.rhs, str(b.lhs_value), str(b.rhs_value)) for b in bad]}"


def test_bar_binds_tighter_than_division_and_reads_left_to_right():
    assert gate.evaluate("1/2 ÷ 4/15") == gate.evaluate("15/8")
    assert gate.evaluate("1/27/16") == gate.evaluate("1/432")
    assert gate.evaluate("6 ÷ 2 × 3") == 9
    assert gate.evaluate("2^3^2") == 512
    assert gate.evaluate("−2^2") == -4
    assert gate.evaluate("x+1") is None and gate.evaluate("[1]") is None


# --------------------------------------------------------------------------- the gate sees a real draw

class _FalseNewton:
    """A generator that emits the pre-repair 77.x line on every draw."""

    def generate(self, *, difficulty, max_digits, min_digits, _rng):
        x0 = _rng.randint(2, 9)
        value, slope = x0 * x0 - 29, 2 * x0
        return Problem(
            question_template=f"Newton step for x²−29 from x₀={x0}.",
            steps=(ReasoningStep(f"eval: x₁={x0}−({value})/{slope}=−11/4=19/4"),),
            answer="19/4", stage=12, domain=Domain.ALGEBRA, problem_type="fixture", difficulty=difficulty)


def test_gate_fails_a_stage_whose_generator_emits_a_false_line(monkeypatch):
    """The integrated path (registry -> draw -> check) must report the stage,
    not only the unit checker. Certification is off: the fixture has no oracle."""
    from olympiad_data.generators.registry import GeneratorRegistry
    import olympiad_data.datasets.sample_draw as sample_draw

    monkeypatch.setattr(sample_draw, "stage_generator_names", lambda stage: ["fixture_newton"])
    monkeypatch.setattr(GeneratorRegistry, "get", staticmethod(lambda name: _FalseNewton()))
    monkeypatch.setattr(sample_draw, "stage_digit_limits", lambda stage: (None, None))
    result = gate.audit_stage("77.4", range(5), certify=False)
    assert result["draws"] == 5 and result["errors"] == 0
    assert len({f["seed"] for f in result["flags"]}) == 5, result


# --------------------------------------------------------------------------- the gate itself

def _sweep(seeds) -> None:
    stages = gate.scheduled_stages()
    assert len(stages) > 1000, f"only {len(stages)} scheduled stages: the schedule did not compose"
    flagged, draws, errors, checked = [], 0, 0, 0
    per_stage_checked = {}
    for stage in stages:
        result = gate.audit_stage(stage, seeds)
        draws += result["draws"]
        errors += result["errors"]
        checked += result["checked"]
        per_stage_checked[stage] = result["checked"]
        flagged += [dict(stage=stage, **f) for f in result["flags"]]
    # Not vacuous: most draws certify and the checker reads a real number of equalities.
    assert errors < 0.02 * draws, f"{errors}/{draws} draws failed to generate or certify"
    assert checked > 5 * len(stages), f"only {checked} equalities checked over {draws} draws"
    # Every stage of every repaired class still has equalities to check, so a
    # repair cannot pass by deleting the lines it was meant to make true.
    for stage in ("2.11.1", "2.30.3", "4.8.3", "3.13.1", "6.21.2", "6.22.2", "31.15",
                  "71.7", "74.11", "77.4", "77.8", "80.14"):
        assert per_stage_checked.get(stage), f"{stage}: no equality checked; the gate no longer sees it"
    assert not flagged, f"{len(flagged)} false equalities, first ones:\n" + "\n".join(
        f"  {f['stage']} {f['generator']} seed {f['seed']}: {f['line']!r} ({f['lhs_value']} vs {f['rhs_value']})"
        for f in flagged[:25])


def test_every_scheduled_stage_prints_only_true_equalities():
    _sweep(DEFAULT_SEEDS)


@pytest.mark.slow
@pytest.mark.skipif(not os.environ.get("OLYMPIAD_FULL_EQUALITY"), reason="full run: set OLYMPIAD_FULL_EQUALITY=1")
def test_every_scheduled_stage_prints_only_true_equalities_full():
    _sweep(FULL_SEEDS)
