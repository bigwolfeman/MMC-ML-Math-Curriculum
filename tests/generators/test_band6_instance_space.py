"""Band 6 `*_diversity_*`: the generators must GENERATE, and be right.

Sixteen substages across five files replayed a fixed list. `6.10.5`,
`6.10.6`, `6.12.1`, `6.12.2` and `6.12.3` had **eight** distinct questions each
-- one per named case, every one a hardcoded tuple -- so 2,000 seeds produced
eight problems and the model memorises the substage in a single pass. `6.11.2`
had 17, `6.11.3`/`6.11.4` 22, `6.10.1-3` 41, `6.10.4` 38, `6.9.1-4` 72.

Worse, each substage is served by TWO registrations (`_a`/`_b`, or
`linear_ineq_diversity_6_12_1` and `..._b_6_12_1`) that differed only in
`__name__`. Measured 2026-08-01: union pool == individual pool at every one of
the sixteen substages, so the second registration contributed exactly zero
instances. They now own disjoint shape sets, which is what
`test_the_two_registrations_are_not_the_same_generator` pins.

**Pool size alone is not enough and never was.** A wider pool that answers its
own questions incorrectly is worse than a narrow one -- 5.6 shipped a wrong
answer on 100% of draws and certified clean, because nothing ever solved the
question independently (see `test_inequality_family_traces.py`). So every draw
here is re-solved FROM THE QUESTION TEXT, by code that shares nothing with the
generator: integer logs by repeated multiplication, radicals by trial division,
inequalities through `Fraction`, and the symbolic log/ln families by evaluating
the answer as a float and checking it actually satisfies the equation.
"""
from __future__ import annotations

import math
import random
import re
from fractions import Fraction

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.generators.registry import GeneratorRegistry

DRAWS = 800

# Lowest measured distinct count at `DRAWS` was 440 (`radical_diversity_a_6_11_4`,
# whose two shapes are bounded by the 60 squarefree radicands below 99). The
# floor sits below that with margin, and an order of magnitude above the largest
# pre-repair pool (72), so it fails loudly on a reverted generator without
# flaking on a legitimately narrow shape.
MIN_DISTINCT = 350

STAGE_REGISTRATIONS = {
    "6.9.1": ("exp_diversity_a_6_9_1", "exp_diversity_b_6_9_1"),
    "6.9.2": ("exp_diversity_a_6_9_2", "exp_diversity_b_6_9_2"),
    "6.9.3": ("exp_diversity_a_6_9_3", "exp_diversity_b_6_9_3"),
    "6.9.4": ("exp_diversity_a_6_9_4", "exp_diversity_b_6_9_4"),
    "6.10.1": ("log_diversity_a_6_10_1", "log_diversity_b_6_10_1"),
    "6.10.2": ("log_diversity_a_6_10_2", "log_diversity_b_6_10_2"),
    "6.10.3": ("log_diversity_a_6_10_3", "log_diversity_b_6_10_3"),
    "6.10.4": ("exp_equation_diversity_a_6_10_4", "exp_equation_diversity_b_6_10_4"),
    "6.10.5": ("exp_equation_diversity_a_6_10_5", "exp_equation_diversity_b_6_10_5"),
    "6.10.6": ("exp_equation_diversity_a_6_10_6", "exp_equation_diversity_b_6_10_6"),
    "6.11.2": ("radical_diversity_a_6_11_2", "radical_diversity_b_6_11_2"),
    "6.11.3": ("radical_diversity_a_6_11_3", "radical_diversity_b_6_11_3"),
    "6.11.4": ("radical_diversity_a_6_11_4", "radical_diversity_b_6_11_4"),
    "6.12.1": ("linear_ineq_diversity_6_12_1", "linear_ineq_diversity_b_6_12_1"),
    "6.12.2": ("abs_value_diversity_a_6_12_2", "abs_value_diversity_b_6_12_2"),
    "6.12.3": ("abs_value_diversity_a_6_12_3", "abs_value_diversity_b_6_12_3"),
}

GENERATORS = [name for pair in STAGE_REGISTRATIONS.values() for name in pair]

MINUS = "\u2212"


def _draw(name: str, draws: int = DRAWS):
    generator = GeneratorRegistry.get(name)
    problems = []
    for seed in range(draws):
        # Seed the global RNG too: helpers in these files historically reached
        # for `random.*` directly, and an unpinned draw makes this file flake.
        random.seed(seed)
        problems.append(generator.generate(_rng=random.Random(seed), difficulty=1.0))
    return problems


def _math(problem) -> str:
    """The `$...$` payload of the question, which is where the instance lives."""
    match = re.search(r"\$(.+)\$", problem.question_template)
    assert match, f"no math span in question: {problem.question_template!r}"
    return match.group(1)


# ---------------------------------------------------------------------------
# independent arithmetic -- nothing here is imported from the generators
# ---------------------------------------------------------------------------

def _integer_log(value: int, base: int) -> int:
    """`k` with `base**k == value`, by repeated multiplication. Asserts exactness."""
    assert value >= 1 and base >= 2, (value, base)
    power, exponent = 1, 0
    while power < value:
        power *= base
        exponent += 1
    assert power == value, f"{value} is not a power of {base}"
    return exponent


def _is_power(value: int, base: int) -> bool:
    power = 1
    while power < value:
        power *= base
    return power == value


def _simplify_radical(radicand: int) -> tuple[int, int]:
    """`sqrt(n) = outside*sqrt(inside)` with `inside` squarefree, by trial division."""
    outside, inside, divisor = 1, radicand, 2
    while divisor * divisor <= inside:
        while inside % (divisor * divisor) == 0:
            outside *= divisor
            inside //= divisor * divisor
        divisor += 1
    return outside, inside


def _number(text: str) -> Fraction:
    """A signed integer, decimal or `p/q` from question or answer text."""
    text = text.strip().replace(MINUS, "-").replace(" ", "")
    if "/" in text:
        numerator, denominator = text.split("/")
        return Fraction(int(numerator), int(denominator))
    if "." in text:
        return Fraction(text)
    return Fraction(int(text))


# `p + q*sqrt(r)`, the exact value of every radical answer in bands 6.11.x.
def _surd_value(text: str) -> float:
    """Evaluate a radical answer numerically, without trusting its structure."""
    body = text.replace(MINUS, "-")
    frac = re.fullmatch(r"\\frac\{(.+)\}\{(-?\d+)\}", body)
    if frac:
        return _surd_value(frac.group(1)) / int(frac.group(2))
    grouped = re.fullmatch(r"(-?\d+)\((.+)\)", body)
    if grouped:
        return int(grouped.group(1)) * _surd_value(grouped.group(2))
    total, index = 0.0, 0
    for match in re.finditer(r"([+-]?)\s*(\d*)\s*(\\sqrt\{(\d+)\})?", body):
        if match.start() == match.end():
            continue
        index = match.end()
        sign = -1.0 if match.group(1) == "-" else 1.0
        coefficient = float(match.group(2)) if match.group(2) else 1.0
        root = math.sqrt(int(match.group(4))) if match.group(3) else 1.0
        total += sign * coefficient * root
    assert index == len(body), f"unparsed radical answer {text!r}"
    return total


def _log_value(text: str) -> float:
    """Evaluate `\\log_{b}v`, `\\ln(v)`, `-\\ln(v)`, `\\ln(v)/k`, `m\\ln(v)`."""
    body = text.replace(MINUS, "-")
    match = re.fullmatch(r"\\log_\{(\d+)\}(.+)", body)
    if match:
        return math.log(float(_number(match.group(2)))) / math.log(int(match.group(1)))
    match = re.fullmatch(r"(-?)(\d*)\\ln\((.+?)\)(?:/(-?\d+))?", body)
    assert match, f"unparsed logarithmic answer {text!r}"
    value = math.log(float(_number(match.group(3))))
    if match.group(2):
        value *= int(match.group(2))
    if match.group(4):
        value /= int(match.group(4))
    return -value if match.group(1) else value


def _roots(answer: str) -> set[Fraction]:
    """The solution set from `x = A` or `x = A \\text{ or } x = B`."""
    parts = re.findall(r"x = (-?[\d./]+)", answer)
    assert parts, f"unparsed root answer {answer!r}"
    return {_number(part) for part in parts}


# ---------------------------------------------------------------------------
# per-shape verifiers: question text in, expected answer out
# ---------------------------------------------------------------------------

def _verify_exponent(problem) -> None:
    body, answer = _math(problem), problem.answer
    shape = problem.problem_type

    if shape == "product_rule":
        base, left, right = re.fullmatch(
            r"(\d+)\^\{(\d+)\} \\cdot \1\^\{(\d+)\}", body
        ).groups()
        assert answer == f"{base}^{{{int(left) + int(right)}}}", (body, answer)
    elif shape == "quotient_rule":
        base, left, right = re.fullmatch(
            r"\\frac\{(\d+)\^\{(\d+)\}\}\{\1\^\{(\d+)\}\}", body
        ).groups()
        assert answer == f"{base}^{{{int(left) - int(right)}}}", (body, answer)
    elif shape == "power_of_power":
        base, inner, outer = re.fullmatch(
            r"\((\d+)\^\{(\d+)\}\)\^\{(\d+)\}", body
        ).groups()
        assert answer == f"{base}^{{{int(inner) * int(outer)}}}", (body, answer)
    elif shape == "zero_exponent":
        _, addend = re.fullmatch(r"(\d+)\^0 \+ (\d+)", body).groups()
        assert answer == str(int(addend) + 1), (body, answer)
    elif shape == "one_base":
        _, addend = re.fullmatch(r"1\^\{(\d+)\} \+ (\d+)", body).groups()
        assert answer == str(int(addend) + 1), (body, answer)
    elif shape == "minus_one_base":
        exponent, addend = re.fullmatch(r"\(-1\)\^\{(\d+)\} \+ (\d+)", body).groups()
        sign = 1 if int(exponent) % 2 == 0 else -1
        assert answer == str(int(addend) + sign), (body, answer)
    elif shape == "negative_exponent":
        base, exponent = re.fullmatch(r"(\d+)\^\{-(\d+)\}", body).groups()
        assert answer == f"1/{int(base) ** int(exponent)}", (body, answer)
    elif shape == "boundary_power":
        base, exponent = re.fullmatch(r"(\d+)\^\{(\d+)\}", body).groups()
        assert answer == str(int(base) ** int(exponent)), (body, answer)
    else:  # pragma: no cover - a new shape must be verified, not waved through
        raise AssertionError(f"6.9.x shape {shape!r} has no independent check")


def _verify_exponential_equation(problem) -> None:
    body, answer, shape = _math(problem), problem.answer, problem.problem_type

    if shape.startswith("natural_"):
        coefficient, value = re.fullmatch(r"e\^\{(.+?)\}=([\d.]+)", body).groups()
        solution = _log_value(answer)
        if coefficient == "x":
            multiplier = 1.0
        elif coefficient == "-x":
            multiplier = -1.0
        else:
            fraction = re.fullmatch(r"\(1/(\d+)\)x", coefficient)
            multiplier = (
                1.0 / int(fraction.group(1)) if fraction
                else float(re.fullmatch(r"(-?\d+)x", coefficient).group(1))
            )
        assert math.isclose(
            math.exp(multiplier * solution), float(value), rel_tol=1e-9
        ), (body, answer)
        return

    base, exponent_expression, value = re.fullmatch(
        r"(\d+)\^(?:\{(.+?)\}|x)=(.+)", body
    ).groups()
    base = int(base)

    if shape.startswith("log_"):
        assert exponent_expression is None, body
        assert math.isclose(
            base ** _log_value(answer), float(_number(value)), rel_tol=1e-9
        ), (body, answer)
        # A power of the base would make the symbolic answer a plain integer in
        # disguise, which is the defect this family exists to avoid.
        if re.fullmatch(r"\d+", value):
            assert not _is_power(int(value), base), (body, answer)
        return

    if shape == "shifted_exponent":
        shift = int(re.fullmatch(r"x\+(\d+)", exponent_expression).group(1))
        assert int(answer) == _integer_log(int(value), base) - shift, (body, answer)
        return
    if shape == "scaled_exponent":
        multiplier = int(re.fullmatch(r"(\d+)x", exponent_expression).group(1))
        exponent = _integer_log(int(value), base)
        assert exponent % multiplier == 0, body
        assert int(answer) == exponent // multiplier, (body, answer)
        return

    assert exponent_expression is None, body
    if value.startswith("1/"):
        expected = -_integer_log(int(value[2:]), base)
    else:
        expected = _integer_log(int(value), base)
    assert int(answer) == expected, (body, answer)


def _verify_logarithm(problem) -> None:
    body, answer, shape = _math(problem), problem.answer, problem.problem_type

    if shape == "log_one":
        base = int(re.fullmatch(r"\\log_\{(\d+)\}1", body).group(1))
        assert base >= 2 and answer == "0", (body, answer)
    elif shape == "log_base":
        base, argument = re.fullmatch(r"\\log_\{(\d+)\}(\d+)", body).groups()
        assert base == argument and answer == "1", (body, answer)
    elif shape == "log_fraction":
        base, value = re.fullmatch(
            r"\\log_\{(\d+)\}\\frac\{1\}\{(\d+)\}", body
        ).groups()
        assert int(answer) == -_integer_log(int(value), int(base)), (body, answer)
    elif shape == "log_boundary_1000":
        base, value = re.fullmatch(r"\\log_\{(\d+)\}(\d+)", body).groups()
        assert int(answer) == _integer_log(int(value), int(base)), (body, answer)
    elif shape == "product_rule":
        base, left, right = re.fullmatch(
            r"\\log_\{(\d+)\}(\d+)\+\\log_\{\1\}(\d+)", body
        ).groups()
        expected = _integer_log(int(left), int(base)) + _integer_log(int(right), int(base))
        assert int(answer) == expected, (body, answer)
    elif shape == "quotient_rule":
        base, left, right = re.fullmatch(
            r"\\log_\{(\d+)\}(\d+)-\\log_\{\1\}(\d+)", body
        ).groups()
        expected = _integer_log(int(left), int(base)) - _integer_log(int(right), int(base))
        assert int(answer) == expected, (body, answer)
    elif shape == "power_rule":
        base, value, multiplier = re.fullmatch(
            r"\\log_\{(\d+)\}\((\d+)\^\{(-?\d+)\}\)", body
        ).groups()
        expected = _integer_log(int(value), int(base)) * int(multiplier)
        assert int(answer) == expected, (body, answer)
    elif shape == "change_of_base":
        helper, value, helper_again, base = re.fullmatch(
            r"\\frac\{\\log_\{(\d+)\}(\d+)\}\{\\log_\{(\d+)\}(\d+)\}", body
        ).groups()
        assert helper == helper_again, body
        assert int(answer) == _integer_log(int(value), int(base)), (body, answer)
    elif shape == "log_equation":
        base, exponent = re.fullmatch(r"\\log_\{(\d+)\}x = (\d+)", body).groups()
        assert int(answer) == int(base) ** int(exponent), (body, answer)
    elif shape == "affine_domain":
        coefficient, sign, constant, exponent = re.fullmatch(
            r"\\log_\{(?:\d+)\}\((-?\d+)x ([+-]) (\d+)\) = (\d+)", body
        ).groups()
        base = int(re.fullmatch(r"\\log_\{(\d+)\}.*", body).group(1))
        offset = int(constant) * (1 if sign == "+" else -1)
        target = base ** int(exponent)
        assert (target - offset) % int(coefficient) == 0, body
        assert int(answer) == (target - offset) // int(coefficient), (body, answer)
    else:  # pragma: no cover
        raise AssertionError(f"6.10.1-3 shape {shape!r} has no independent check")


def _verify_radical(problem) -> None:
    body, answer, shape = _math(problem), problem.answer, problem.problem_type

    if shape in {"perfect_square", "small_extract", "mixed_extract", "large_radicand"}:
        radicand = int(re.fullmatch(r"\\sqrt\{(\d+)\}", body).group(1))
        outside, inside = _simplify_radical(radicand)
        assert math.isclose(_surd_value(answer), math.sqrt(radicand), rel_tol=1e-12), (
            body, answer
        )
        assert _simplify_radical(inside)[0] == 1, (body, answer)
        if inside == 1:
            assert answer == str(outside), (body, answer)
    elif shape in {"add_like", "subtract_like"}:
        left, radicand, operator, right, radicand_again = re.fullmatch(
            r"(\d+)\\sqrt\{(\d+)\} ([+-]) (\d+)\\sqrt\{(\d+)\}", body
        ).groups()
        assert radicand == radicand_again, body
        coefficient = int(left) + (int(right) if operator == "+" else -int(right))
        expected = coefficient * math.sqrt(int(radicand))
        assert math.isclose(_surd_value(answer), expected, rel_tol=1e-12), (body, answer)
    elif shape in {"multiply_radicals", "multiply_to_integer"}:
        left, right = re.fullmatch(
            r"\\sqrt\{(\d+)\} \\cdot \\sqrt\{(\d+)\}", body
        ).groups()
        product = int(left) * int(right)
        assert math.isclose(_surd_value(answer), math.sqrt(product), rel_tol=1e-12), (
            body, answer
        )
        if shape == "multiply_to_integer":
            root = math.isqrt(product)
            assert root * root == product and answer == str(root), (body, answer)
    elif shape in {"unit_numerator", "integer_numerator", "multiple_numerator"}:
        numerator, radicand = re.fullmatch(
            r"\\frac\{(\d+)\}\{\\sqrt\{(\d+)\}\}", body
        ).groups()
        expected = int(numerator) / math.sqrt(int(radicand))
        assert math.isclose(_surd_value(answer), expected, rel_tol=1e-12), (body, answer)
        fraction = re.fullmatch(r"\\frac\{.+\}\{(.+)\}", answer)
        if fraction:
            assert "\\sqrt" not in fraction.group(1), (
                f"{answer!r} still has a radical in the denominator"
            )
    elif shape == "conjugate_denominator":
        numerator, whole, radicand = re.fullmatch(
            r"\\frac\{(\d+)\}\{(\d+) \+ \\sqrt\{(\d+)\}\}", body
        ).groups()
        expected = int(numerator) / (int(whole) + math.sqrt(int(radicand)))
        assert math.isclose(_surd_value(answer), expected, rel_tol=1e-12), (body, answer)
    else:  # pragma: no cover
        raise AssertionError(f"6.11.x shape {shape!r} has no independent check")


_LINEAR_LEFT_HAND_SIDES = (
    (r"x \+ (\d+)", lambda m: (Fraction(1), Fraction(int(m.group(1))))),
    (r"x - (\d+)", lambda m: (Fraction(1), Fraction(-int(m.group(1))))),
    (r"-(\d+)x", lambda m: (Fraction(-int(m.group(1))), Fraction(0))),
    (r"(\d+)x", lambda m: (Fraction(int(m.group(1))), Fraction(0))),
    (r"\\frac\{x\}\{-(\d+)\}", lambda m: (Fraction(1, -int(m.group(1))), Fraction(0))),
    (r"\\frac\{x\}\{(\d+)\}", lambda m: (Fraction(1, int(m.group(1))), Fraction(0))),
    (
        r"\\frac\{(\d+)\}\{(\d+)\}x",
        lambda m: (Fraction(int(m.group(1)), int(m.group(2))), Fraction(0)),
    ),
    (r"0\.(\d)x", lambda m: (Fraction(int(m.group(1)), 10), Fraction(0))),
)

_FLIP = {"<": ">", ">": "<", "\\leq": "\\geq", "\\geq": "\\leq"}


def _verify_linear_inequality(problem) -> None:
    body, answer = _math(problem), problem.answer
    for relation in ("\\leq", "\\geq", "<", ">"):
        if f" {relation} " in body:
            left, right = body.split(f" {relation} ")
            break
    else:  # pragma: no cover
        raise AssertionError(f"no relation in {body!r}")

    for pattern, extract in _LINEAR_LEFT_HAND_SIDES:
        match = re.fullmatch(pattern, left.strip())
        if match:
            coefficient, constant = extract(match)
            break
    else:  # pragma: no cover
        raise AssertionError(f"unparsed left-hand side {left!r}")

    bound = (_number(right) - constant) / coefficient
    solved = relation if coefficient > 0 else _FLIP[relation]
    assert bound.denominator == 1, (body, bound)
    assert answer == f"x {solved} {bound.numerator}", (body, answer, solved, bound)


def _verify_absolute_equation(problem) -> None:
    body, answer = _math(problem), problem.answer
    inner, radius = body.split("| = ")
    inner, radius = inner.lstrip("|"), _number(radius)

    match = re.fullmatch(r"(-?)x(?: ([+-]) ([\d./]+))?", inner)
    if match:
        sign = -1 if match.group(1) else 1
        offset = Fraction(0)
        if match.group(2):
            offset = _number(match.group(3)) * (1 if match.group(2) == "+" else -1)
        # sign*x + offset = +-radius
        expected = {(value - offset) / sign for value in (radius, -radius)}
    else:
        coefficient, shift = re.fullmatch(r"(\d+)x - (\d+)", inner).groups()
        expected = {
            (_number(shift) + value) / int(coefficient) for value in (radius, -radius)
        }
    assert _roots(answer) == expected, (body, answer, expected)


def _verify_absolute_inequality(problem) -> None:
    body, answer = _math(problem), problem.answer
    for relation in ("\\leq", "\\geq", "<", ">"):
        if f"| {relation} " in body:
            inner, radius = body.split(f"| {relation} ")
            break
    else:  # pragma: no cover
        raise AssertionError(f"no relation in {body!r}")
    inner, radius = inner.lstrip("|"), _number(radius)
    match = re.fullmatch(r"x(?: - (\d+))?", inner)
    assert match, inner
    centre = Fraction(int(match.group(1))) if match.group(1) else Fraction(0)
    low, high = centre - radius, centre + radius

    if relation in {"<", "\\leq"}:
        expected = f"{low.numerator} {relation} x {relation} {high.numerator}"
    else:
        flipped = _FLIP[relation]
        expected = (
            f"x {flipped} {low.numerator} \\text{{ or }} x {relation} {high.numerator}"
        )
    assert answer == expected, (body, answer, expected)


VERIFIERS = {
    "6.9.1": _verify_exponent,
    "6.9.2": _verify_exponent,
    "6.9.3": _verify_exponent,
    "6.9.4": _verify_exponent,
    "6.10.1": _verify_logarithm,
    "6.10.2": _verify_logarithm,
    "6.10.3": _verify_logarithm,
    "6.10.4": _verify_exponential_equation,
    "6.10.5": _verify_exponential_equation,
    "6.10.6": _verify_exponential_equation,
    "6.11.2": _verify_radical,
    "6.11.3": _verify_radical,
    "6.11.4": _verify_radical,
    "6.12.1": _verify_linear_inequality,
    "6.12.2": _verify_absolute_equation,
    "6.12.3": _verify_absolute_inequality,
}


# ---------------------------------------------------------------------------
# the gates
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("name", GENERATORS)
def test_the_instance_space_is_not_a_lookup_table(name: str) -> None:
    questions = {problem.question_template for problem in _draw(name)}
    assert len(questions) >= MIN_DISTINCT, (
        f"{name} produced only {len(questions)} distinct questions from {DRAWS} "
        f"seeds. A generator that replays a fixed list is memorised in one pass; "
        f"widen the shape's numeric range rather than adding an undisclosed case."
    )


@pytest.mark.parametrize("stage,names", sorted(STAGE_REGISTRATIONS.items()))
def test_the_two_registrations_are_not_the_same_generator(stage, names) -> None:
    """The `_b` copy used to be `_a` with a different `__name__`."""
    first, second = (
        {problem.question_template for problem in _draw(name, draws=200)}
        for name in names
    )
    assert not (first & second), (
        f"{stage}: {names[0]} and {names[1]} both emit "
        f"{len(first & second)} of the same questions; the second registration "
        f"is meant to own a disjoint set of shapes, not duplicate the first."
    )
    assert len(first | second) >= len(first) + len(second), stage


@pytest.mark.parametrize("stage,names", sorted(STAGE_REGISTRATIONS.items()))
def test_every_answer_survives_an_independent_recomputation(stage, names) -> None:
    verify = VERIFIERS[stage]
    for name in names:
        for problem in _draw(name, draws=300):
            assert problem.stage == stage, (name, problem.stage)
            verify(problem)


@pytest.mark.parametrize("stage,names", sorted(STAGE_REGISTRATIONS.items()))
def test_the_lanes_together_cover_every_shape(stage, names) -> None:
    """A split that drops a shape silently narrows the substage."""
    covered = set()
    for name in names:
        generator = GeneratorRegistry.get(name)
        declared = set(generator.problem_types)
        assert declared, name
        drawn = {problem.problem_type for problem in _draw(name, draws=200)}
        assert drawn == declared, (name, declared - drawn, drawn - declared)
        covered |= declared
    registered = set(GeneratorRegistry.for_stage(stage, instantiate=False))
    assert set(names) <= registered, (stage, registered)
    assert len(covered) >= 4, (stage, covered)


@pytest.mark.parametrize("name", GENERATORS)
def test_traces_use_one_minus_glyph(name: str) -> None:
    """Inside a derivation, subtraction is U+2212. The question stays ASCII."""
    for problem in _draw(name, draws=200):
        for step in problem.steps:
            stripped = re.sub(r"\\[a-zA-Z]+", "", step.content)
            assert "-" not in stripped, (
                f"{name}: ASCII hyphen in a trace line: {step.content!r}"
            )


@pytest.mark.parametrize("name", GENERATORS)
def test_traces_are_well_formed_and_transform_something(name: str) -> None:
    for problem in _draw(name, draws=200):
        assert problem.steps, problem.question_template
        contents = [step.content for step in problem.steps]
        for content in contents:
            assert content.startswith("$") and content.endswith("$"), (name, content)
            assert content.count("$") % 2 == 0, (name, content)
            assert "$$" not in content, (name, content)
            # `\leq` run into `x` is the undefined control sequence `\leqx`;
            # digits terminate a LaTeX command name, letters do not. 6.12.3
            # emitted `\leqx-777\leq54` before this assertion existed.
            assert not re.search(r"\\(leq|geq|lor|pm|mp|cdot|times|frac|sqrt|log|ln|bmod)[a-zA-Z]", content), (
                name, f"command run into a letter: {content!r}"
            )
        for earlier, later in zip(contents, contents[1:]):
            normalise = lambda text: re.sub(r"[\s$]|\\quad|\\lor", "", text)
            assert normalise(earlier) != normalise(later), (
                f"{name}: consecutive trace lines are identical: {earlier!r}"
            )
