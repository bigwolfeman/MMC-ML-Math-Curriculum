"""Band 4/6/12/14/22 algebra generators must GENERATE, and be right while doing it.

Two things are asserted here, and both are needed. The pool-size assertion alone
would pass for a generator that produces two thousand distinct WRONG problems;
the correctness assertion alone would pass for the pre-repair code, which was
impeccably correct about the same 44 questions forever.

**What was wrong.** `scripts/audit_canned_instances.py --bands 4 6` flagged 26
generators owned by this file's scope on 2026-08-01. Each of them branched on a
`problem_type` string and mapped every case to a hardcoded constant tuple -- a
`cases = {...}` dict or an `rng.choice` over a two-to-four element literal list.
The instance space was therefore the number of named cases, not the number of
seeds: the whole 6.2 band replayed 44 questions and the whole 6.3 band 41, at
every seed, forever. A model memorises that in one pass and learns nothing.

Measured before/after (distinct questions in 2,000 seeded draws):

    poly_foil_diversity_{a,b}_6_2_1..5      44 -> >500 (audit bails)
    poly_factor_diversity_{a,b}_6_3_1..6    41 -> >500
    poly_factor_diversity_{a,b}_6_3_7      128 -> >500
    alg_foil_special                        24 -> >500
    alg_factor_cubes                        40 -> >500
    alg_factor_special                      96 -> >500
    alg_quad_factor_simple                 100 -> >500
    alg_quad_formula_rational               80 -> >500
    alg_quad_formula_irrational             96 -> >500
    alg_exp_power_zero_neg                  78 -> >500
    alg_exp_lg                              96 -> >500
    alg_log_properties                     140 -> >500
    multi_branch_fe_parameters_14_15        69 -> >500
    identity_construction_12_8             132 -> >500
    invalid_theorem_distractor_rejection_22_11  88 -> >500

**The repair shape, and why the correctness half of this file exists.** The case
name became the SHAPE of the instance and the numbers inside it are drawn. That
is the split the pretraining contract wants -- the question names the shape, so
the sequence of trace operations is fixed, while the values are not guessable --
but widening a numeric range is exactly how a generator starts emitting instances
its own arithmetic never anticipated. So every assertion below recomputes the
answer from the QUESTION with sympy or plain integer arithmetic and never trusts
the generator's own figures.

`test_the_gate_fails_against_the_pre_repair_generator` restores the old canned
tables through the real class and asserts the pool gate goes red on them. A
detector nobody has watched fail is not evidence of anything.
"""
from __future__ import annotations

import math
import random
import re
from fractions import Fraction

import pytest
import sympy

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.generators.registry import GeneratorRegistry

X = sympy.Symbol("x")

# Draws per generator. 600 is enough to separate a repaired generator (hundreds
# of distinct instances) from a canned one (tens) without making the file slow;
# the corpus-wide 2,000-draw measurement lives in the audit script.
DRAWS = 600

# Minimum distinct questions in DRAWS draws. Set at roughly two thirds of the
# measured value on 2026-08-01 so ordinary re-tuning does not trip the gate,
# while any return to a fixed pool (all of which were <= 128 at 2,000 draws, i.e.
# far below these numbers at 600) does. Only ever RAISE these.
MIN_DISTINCT = {
    "poly_foil_diversity_a_6_2_1": 300,
    "poly_foil_diversity_b_6_2_1": 300,
    "poly_foil_diversity_a_6_2_2": 340,
    "poly_foil_diversity_b_6_2_2": 340,
    "poly_foil_diversity_a_6_2_3": 350,
    "poly_foil_diversity_b_6_2_3": 350,
    "poly_foil_diversity_a_6_2_4": 360,
    "poly_foil_diversity_b_6_2_4": 360,
    "poly_foil_diversity_a_6_2_5": 380,
    "poly_foil_diversity_b_6_2_5": 380,
    "poly_factor_diversity_a_6_3_1": 240,
    "poly_factor_diversity_b_6_3_1": 160,
    "poly_factor_diversity_a_6_3_2": 240,
    "poly_factor_diversity_b_6_3_2": 170,
    "poly_factor_diversity_a_6_3_3": 260,
    "poly_factor_diversity_b_6_3_3": 190,
    "poly_factor_diversity_a_6_3_4": 240,
    "poly_factor_diversity_b_6_3_4": 190,
    "poly_factor_diversity_a_6_3_5": 260,
    "poly_factor_diversity_b_6_3_5": 190,
    "poly_factor_diversity_a_6_3_6": 260,
    "poly_factor_diversity_b_6_3_6": 190,
    "poly_factor_diversity_a_6_3_7": 240,
    "poly_factor_diversity_b_6_3_7": 380,
    "poly_factor_diversity_a_6_3_8": 350,
    "poly_factor_diversity_b_6_3_8": 390,
    "alg_foil_special": 310,
    "alg_factor_special": 360,
    "alg_factor_cubes": 340,
    "alg_quad_factor_simple": 360,
    "alg_quad_factor_lead": 390,
    "alg_quad_formula_rational": 330,
    "alg_quad_formula_irrational": 380,
    "alg_quad_lg": 360,
    "alg_exp_power_zero_neg": 330,
    "alg_exp_lg": 290,
    "alg_log_properties": 220,
    "decimal_dec_to_frac": 250,
    "decimal_frac_to_dec": 180,
    "multi_branch_fe_parameters_14_15": 300,
    "identity_construction_12_8": 300,
    "invalid_theorem_distractor_rejection_22_11": 360,
}

# 14.10 is deliberately absent. It is still canned at 96 instances and cannot be
# widened from the generator side: `certification/oracles/algebra.py:949` pins
# its domain to {0,1,2} with `re.findall(r"f\(([0-2])\)=([0-2])", ...)` and
# `len(table) != 3`, so every wider draw fails C2. See the comment in
# `olympiad_expansion._fe_10` for the three-line oracle change that unblocks it.
KNOWN_STILL_CANNED = {"surjective_preimage_picking_14_10"}


# ---------------------------------------------------------------------------
# Parsing the generator's own output back into sympy, so the check is
# independent of the arithmetic that produced it.
# ---------------------------------------------------------------------------

def _math_segments(text: str) -> list[str]:
    return re.findall(r"\$(.+?)\$", text)


def _to_expr(text: str) -> sympy.Expr:
    """Turn a rendered polynomial/product into a sympy expression.

    Deliberately dumb and total: it must fail loudly on anything it does not
    understand rather than quietly returning a plausible wrong expression.
    """
    body = text.replace("\u2212", "-").replace(",", "").replace("$", "").strip()
    body = body.replace("\\cdot", "*").replace("\u00d7", "*").replace("\u00b7", "*")
    body = body.replace("^", "**")
    body = re.sub(r"\)\s*\(", ")*(", body)
    body = re.sub(r"(\d)\s*([a-zA-Z(])", r"\1*\2", body)
    body = re.sub(r"([a-zA-Z])\s*\(", r"\1*(", body)
    body = re.sub(r"\)\s*([a-zA-Z0-9])", r")*\1", body)
    return sympy.sympify(body, rational=True)


def _draws(name: str, count: int = DRAWS):
    generator = GeneratorRegistry.get(name)
    for seed in range(count):
        # `polynomial_expansion` and friends still reach the GLOBAL rng from
        # helpers outside `generate()` (D-18), so `_rng` alone does not pin the
        # sample and this file would flake between runs.
        random.seed(seed)
        yield generator.generate(_rng=random.Random(seed))


# ---------------------------------------------------------------------------
# Pool size
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("name", sorted(MIN_DISTINCT))
def test_repaired_generator_has_a_real_instance_space(name: str) -> None:
    distinct = {problem.question_template for problem in _draws(name)}
    assert len(distinct) >= MIN_DISTINCT[name], (
        f"{name} produced only {len(distinct)} distinct questions in {DRAWS} "
        f"seeded draws (floor {MIN_DISTINCT[name]}). A generator whose instance "
        f"space saturates is a lookup table the model memorises in one pass. "
        f"Widen the numeric ranges inside the existing SHAPES -- do not add an "
        f"undisclosed case branch, which breaks the trace-shape contract."
    )


def test_the_still_canned_stage_is_still_the_only_one() -> None:
    """A blocked repair has to stay visible, and stay blocked for its stated reason."""
    for name in KNOWN_STILL_CANNED:
        generator = GeneratorRegistry.get(name)
        assert generator is not None
        distinct = {generator.generate(_rng=random.Random(s)).question_template
                    for s in range(DRAWS)}
        assert len(distinct) < 200, (
            f"{name} is no longer canned ({len(distinct)} distinct). If the "
            f"certification oracle was generalised, move it into MIN_DISTINCT."
        )


# ---------------------------------------------------------------------------
# Determinism: the question must fix the answer AND the trace
# ---------------------------------------------------------------------------

_DETERMINISM_NAMES = [
    "poly_foil_diversity_a_6_2_3",
    "poly_foil_diversity_b_6_2_3",
    "poly_factor_diversity_a_6_3_2",
    "poly_factor_diversity_b_6_3_2",
    "poly_factor_diversity_a_6_3_4",
    "poly_factor_diversity_b_6_3_8",
    "alg_quad_factor_simple",
    "alg_quad_factor_lead",
    "alg_quad_formula_rational",
    "alg_quad_formula_irrational",
]


@pytest.mark.parametrize("name", _DETERMINISM_NAMES)
def test_one_question_has_one_trace(name: str) -> None:
    """Same question -> same answer AND the same sequence of trace lines.

    Factor ORDER is the trap this catches. `(x+3)(x-5)` and `(x-5)(x+3)` factor
    the same polynomial and `x = 10, -1` versus `x = -1, 10` solve the same
    equation, so an unsorted renderer makes the target at that position a coin
    flip -- unlearnable no matter how correct both renderings are.
    """
    seen: dict[str, tuple[str, tuple[str, ...]]] = {}
    for problem in _draws(name, 1500):
        body = (problem.answer, tuple(step.content for step in problem.steps))
        previous = seen.setdefault(problem.question_template, body)
        assert previous == body, (
            f"{name} gave two different traces for one question:\n"
            f"  {problem.question_template}\n  {previous}\n  {body}"
        )


@pytest.mark.parametrize("stage", ["6.2.1", "6.2.3", "6.2.5", "6.3.1", "6.3.5", "6.3.8"])
def test_the_two_registrations_of_a_substage_are_not_one_generator(stage: str) -> None:
    """The `_a` and `_b` copies were byte-identical -- 12 dead registrations.

    `type(name_a, (Base,), {...})` and `type(name_b, (Base,), {...})` differed
    only in `__name__`, so the second registration contributed ZERO instances
    (measured: union pool == individual pool at 200 draws) while doubling the
    stage's sampling weight on the same questions. They now carry disjoint shape
    rosters.
    """
    names = [n for n in GeneratorRegistry.for_stage(stage, instantiate=False)
             if n.startswith(("poly_foil_diversity", "poly_factor_diversity"))]
    assert len(names) == 2, names
    first, second = (GeneratorRegistry.get(n) for n in names)
    assert not set(first.problem_types) & set(second.problem_types), (
        f"{names} share problem types {set(first.problem_types) & set(second.problem_types)}"
    )
    pools = [{p.question_template for p in _draws(n, 250)} for n in names]
    assert not pools[0] & pools[1], f"{names} still draw overlapping instances"
    assert len(pools[0] | pools[1]) > len(pools[0]) * 1.5


# ---------------------------------------------------------------------------
# Independent recomputation
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("name", [f"poly_foil_diversity_{c}_6_2_{s}"
                                  for s in range(1, 6) for c in "ab"])
def test_foil_diversity_answer_is_the_expansion(name: str) -> None:
    for problem in _draws(name, 250):
        expr = _math_segments(problem.question_template)[0]
        expected = sympy.expand(_to_expr(expr))
        got = sympy.expand(_to_expr(problem.answer))
        assert sympy.simplify(expected - got) == 0, (
            f"{name}: {problem.question_template} -> {problem.answer} "
            f"(expansion is {expected})"
        )


@pytest.mark.parametrize("name", [f"poly_factor_diversity_{c}_6_3_{s}"
                                  for s in range(1, 7) for c in "ab"])
def test_factor_diversity_answer_multiplies_back(name: str) -> None:
    for problem in _draws(name, 250):
        polynomial = _to_expr(_math_segments(problem.question_template)[0])
        product = _to_expr(problem.answer)
        assert sympy.simplify(sympy.expand(product) - sympy.expand(polynomial)) == 0, (
            f"{name}: {problem.question_template} -> {problem.answer}"
        )
        assert sympy.factor(polynomial) != polynomial or polynomial.is_number, (
            f"{name} asked to factor something irreducible: {polynomial}"
        )


@pytest.mark.parametrize("name", [f"poly_factor_diversity_{c}_6_3_{s}"
                                  for s in ("7", "8") for c in "ab"])
def test_completing_the_square_answer_solves_the_equation(name: str) -> None:
    pattern = re.compile(r"x = (-?[\d/\u2212]+)(?: \\pm \\sqrt\{(-?[\d/\u2212]+)\})?")
    for problem in _draws(name, 250):
        equation = _math_segments(problem.question_template)[0]
        polynomial = _to_expr(equation.split("=")[0])
        match = pattern.fullmatch(problem.answer)
        assert match, f"{name}: unparseable answer {problem.answer!r}"
        centre = Fraction(match.group(1).replace("\u2212", "-"))
        radicand = (Fraction(match.group(2).replace("\u2212", "-"))
                    if match.group(2) else Fraction(0))
        assert radicand >= 0, f"{name}: negative radicand in {problem.answer!r}"
        root = sympy.Rational(centre) + sympy.sqrt(sympy.Rational(radicand))
        assert sympy.simplify(polynomial.subs(X, root)) == 0, (
            f"{name}: {problem.answer} is not a root of {equation}"
        )
        other = sympy.Rational(centre) - sympy.sqrt(sympy.Rational(radicand))
        assert sympy.simplify(polynomial.subs(X, other)) == 0


def test_alg_foil_special_expands_correctly() -> None:
    for problem in _draws("alg_foil_special", 250):
        display = _math_segments(problem.question_template)[0]
        expected = sympy.expand(_to_expr(display))
        assert sympy.simplify(expected - sympy.expand(_to_expr(problem.answer))) == 0, (
            f"{display} -> {problem.answer}"
        )


@pytest.mark.parametrize("name", ["alg_factor_special", "alg_factor_cubes"])
def test_special_factoring_answers_multiply_back(name: str) -> None:
    for problem in _draws(name, 250):
        polynomial = _to_expr(_math_segments(problem.question_template)[0])
        product = _to_expr(problem.answer)
        assert sympy.simplify(sympy.expand(product) - sympy.expand(polynomial)) == 0, (
            f"{name}: {problem.question_template} -> {problem.answer}"
        )
        assert sympy.expand(product) != product or product.is_number, (
            f"{name} returned an unfactored answer: {problem.answer}"
        )


@pytest.mark.parametrize("name", ["alg_quad_factor_simple", "alg_quad_factor_lead"])
def test_quadratic_roots_solve_the_equation_and_are_sorted(name: str) -> None:
    for problem in _draws(name, 250):
        equation = _math_segments(problem.question_template)[0]
        polynomial = _to_expr(equation.split("=")[0])
        roots = [int(part.replace("\u2212", "-").replace(",", ""))
                 for part in problem.answer.removeprefix("x = ").split(",")]
        assert roots == sorted(roots), f"{name}: unsorted roots {problem.answer}"
        for root in roots:
            assert polynomial.subs(X, root) == 0, (
                f"{name}: {root} is not a root of {equation}"
            )
        assert len(sympy.solve(polynomial, X)) == len(set(roots))


@pytest.mark.parametrize("name", ["alg_quad_formula_rational",
                                  "alg_quad_formula_irrational", "alg_quad_lg"])
def test_quadratic_formula_answer_matches_the_real_discriminant(name: str) -> None:
    pattern = re.compile(r"x = \((-?[\d,\u2212]+) \u00b1 \u221a([\d,]+)\)/(\d+)")
    for problem in _draws(name, 250):
        equation = _math_segments(problem.question_template)[0]
        polynomial = sympy.Poly(_to_expr(equation.split("=")[0]), X)
        a, b, c = (int(coeff) for coeff in polynomial.all_coeffs())
        match = pattern.fullmatch(problem.answer)
        assert match, f"{name}: unparseable answer {problem.answer!r}"
        stated_num = int(match.group(1).replace("\u2212", "-").replace(",", ""))
        stated_disc = int(match.group(2).replace(",", ""))
        stated_den = int(match.group(3))

        assert stated_disc == b * b - 4 * a * c, (
            f"{name}: {equation} has discriminant {b * b - 4 * a * c}, "
            f"answer states {stated_disc}"
        )
        assert stated_num == -b and stated_den == 2 * a
        assert stated_disc >= 0, f"{name}: complex roots rendered as real"

        root = math.isqrt(stated_disc)
        is_square = root * root == stated_disc
        if "irrational" in problem.problem_type:
            assert not is_square, (
                f"{name}: lane {problem.problem_type} produced the RATIONAL "
                f"discriminant {stated_disc} = {root}^2"
            )
        elif "formula_rational" in problem.problem_type:
            assert is_square, (
                f"{name}: lane {problem.problem_type} produced the IRRATIONAL "
                f"discriminant {stated_disc}"
            )
        # c must be the integer the formula implies; a non-integer would have
        # been silently floored by `(b*b - d) // (4*a)`.
        assert (b * b - stated_disc) % (4 * a) == 0


def test_alg_exp_lg_answer_is_the_power() -> None:
    pattern = re.compile(r"([\d,]+)\*\*\{?(\d+)\}?")
    for problem in _draws("alg_exp_lg", 250):
        expr = _to_expr.__wrapped__ if False else _math_segments(problem.question_template)[0]
        match = re.fullmatch(r"([\d,]+)\^\{?(\d+)\}?", expr)
        assert match, f"unparseable {expr!r}"
        base = int(match.group(1).replace(",", ""))
        exponent = int(match.group(2))
        assert int(problem.answer.replace(",", "")) == base ** exponent
        assert 1_000 <= base ** exponent <= 999_999, (
            f"6.9.4 promises a 4-6 digit result, got {base ** exponent}"
        )
        assert pattern is not None


def test_alg_log_properties_answer_is_the_exponent() -> None:
    for problem in _draws("alg_log_properties", 250):
        expr = _math_segments(problem.question_template)[0]
        base = int(re.search(r"\\log_\{(\d+)\}", expr).group(1))
        answer = int(problem.answer.replace(",", ""))
        product = re.match(
            r"\\log_\{\d+\}\(([\d,]+)\) \+ \\log_\{\d+\}\(([\d,]+)\)$", expr)
        quotient = re.match(
            r"\\log_\{\d+\}\(([\d,]+)\) \u2212 \\log_\{\d+\}\(([\d,]+)\)$", expr)
        power = re.match(r"(\d+) \u00d7 \\log_\{\d+\}\(([\d,]+)\)$", expr)
        if product:
            left, right = (int(g.replace(",", "")) for g in product.groups())
            assert base ** answer == left * right
        elif quotient:
            left, right = (int(g.replace(",", "")) for g in quotient.groups())
            assert left % right == 0
            assert base ** answer == left // right
        elif power:
            factor, value = (int(g.replace(",", "")) for g in power.groups())
            assert base ** answer == value ** factor
        else:  # pragma: no cover - a new lane must be given a check here
            pytest.fail(f"unrecognised log lane: {expr!r}")


def test_alg_exp_power_zero_neg_is_algebraically_right() -> None:
    for problem in _draws("alg_exp_power_zero_neg", 250):
        expr = _math_segments(problem.question_template)[0]
        answer = problem.answer
        nested = re.fullmatch(r"\(([a-z])\^(\d+)\)\^(\d+)", expr)
        zero_pure = re.fullmatch(r"\((\d+)[a-z]\^\d+\)\^0", expr)
        zero_coefficient = re.fullmatch(r"([\d,]+)([a-z])\^0", expr)
        negative = re.fullmatch(r"([\d,]*)([a-z])\^\{\u2212(\d+)\}", expr)
        if nested:
            var, outer, inner = nested.groups()
            assert answer == f"{var}^{{{int(outer) * int(inner)}}}"
        elif zero_pure:
            assert answer == "1"
        elif zero_coefficient:
            assert answer.replace(",", "") == zero_coefficient.group(1).replace(",", "")
        elif negative:
            head, var, power = negative.groups()
            coefficient = head.replace(",", "") or "1"
            assert answer == f"\\frac{{{coefficient}}}{{{var}^{power}}}", answer
        else:  # pragma: no cover
            pytest.fail(f"unrecognised exponent lane: {expr!r}")


def test_decimal_dec_to_frac_answer_is_the_exact_fraction() -> None:
    for problem in _draws("decimal_dec_to_frac", 250):
        decimal = _math_segments(problem.question_template)[0].split()[0]
        expected = Fraction(decimal)
        got = (Fraction(problem.answer) if "/" in problem.answer
               else Fraction(int(problem.answer)))
        assert got == expected, f"{decimal} -> {problem.answer}"
        assert math.gcd(got.numerator, got.denominator) == 1


def test_identity_construction_12_8_answer_is_the_reciprocal_power() -> None:
    for problem in _draws("identity_construction_12_8", 250):
        s = int(re.search(r"x\+1/x=(-?[\d,]+)", problem.question_template.replace(" ", ""))
                .group(1).replace(",", ""))
        answer = int(problem.answer.replace("\u2212", "-").replace(",", ""))
        expected = s ** 3 - 3 * s if problem.problem_type == "reciprocal_cube" else s * s - 2
        assert answer == expected, (problem.question_template, problem.answer)


def test_stage22_11_gap_is_the_square_of_the_difference() -> None:
    for problem in _draws("invalid_theorem_distractor_rejection_22_11", 250):
        match = re.search(r"a=([\d,]+)\$?, \$?b=([\d,]+)", problem.question_template)
        assert match, problem.question_template
        a, b = (int(g.replace(",", "")) for g in match.groups())
        assert int(problem.answer.replace(",", "")) == (a - b) ** 2


def test_multi_branch_fe_parameters_14_15_iterates_the_real_map() -> None:
    def step(value: int) -> int:
        return value // 2 if value % 2 == 0 else 3 * value + 1

    for problem in _draws("multi_branch_fe_parameters_14_15", 250):
        start = int(re.search(r"f\(f\((\d+)\)\)", problem.question_template).group(1))
        assert int(problem.answer) == step(step(start))


# ---------------------------------------------------------------------------
# Mutation check: the gate has to be able to fail
# ---------------------------------------------------------------------------

def test_the_gate_fails_against_the_pre_repair_generator(monkeypatch) -> None:
    """Reinstate the pre-repair `_factors` table and watch the pool gate go red.

    This is the exact code that shipped until 2026-08-01 (polynomials.py, the
    `_Stage6FoilDiversityGenerator._factors` branch), restored onto the live
    class so the failure is the real one and not a straw man.
    """
    from olympiad_data.generators.algebra import polynomials

    old_shapes = ("zero_constant", "unit_coefficient", "minus_unit_coefficient",
                  "repeated_factor", "cancelling_middle", "fraction_constants",
                  "decimal_constants", "boundary_coefficients")

    def canned(self, problem_type, rng):
        if problem_type == "zero_constant":
            return 1, 0, 1, rng.choice([9, 10, -10])
        if problem_type == "unit_coefficient":
            return 1, rng.choice([1, -1]), rng.choice([2, 3]), rng.choice([9, 10])
        if problem_type == "minus_unit_coefficient":
            return -1, rng.choice([9, 10]), rng.choice([1, 2]), rng.choice([-1, 1])
        if problem_type == "repeated_factor":
            n = rng.choice([1, 9, 10])
            return 1, n, 1, n
        if problem_type == "cancelling_middle":
            n = rng.choice([9, 10, 99])
            return 1, n, 1, -n
        if problem_type == "fraction_constants":
            return 1, Fraction(1, 2), 1, rng.choice([Fraction(-3, 2), Fraction(5, 3)])
        if problem_type == "decimal_constants":
            return Fraction(1, 2), Fraction(1, 10), 2, Fraction(-9, 10)
        return (rng.choice([9, 10]), rng.choice([99, 100]),
                rng.choice([1, -1]), rng.choice([999, -1000]))

    monkeypatch.setattr(polynomials._Stage6FoilDiversityGenerator, "_factors", canned)
    monkeypatch.setattr(polynomials, "_FOIL_SHAPES",
                        {"a": old_shapes, "b": old_shapes})

    canned_pool = {p.question_template for p in _draws("poly_foil_diversity_a_6_2_1")}
    assert len(canned_pool) < 60, (
        "the pre-repair table should replay ~44 questions; if it no longer does, "
        "this mutation no longer reproduces the defect and proves nothing"
    )
    with pytest.raises(AssertionError, match="distinct questions"):
        test_repaired_generator_has_a_real_instance_space("poly_foil_diversity_a_6_2_1")

    # ...and the two registrations collapse back into one generator.
    with pytest.raises(AssertionError, match="share problem types"):
        test_the_two_registrations_of_a_substage_are_not_one_generator("6.2.1")
