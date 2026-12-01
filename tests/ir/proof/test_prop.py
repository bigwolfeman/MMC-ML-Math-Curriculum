"""Tests for the proof IR's proposition language.

Same discipline as ``tests/ir/test_typed_ir.py``: every constructor and every
parse rule is exercised with BOTH something it must accept and something it
must reject. A parser that cannot fail is theater.

The load-bearing property under test is design decision D2 — the proposition
language admits only what the discharge backends can decide, so every
unbounded construct must be REJECTED, not silently accepted and then quietly
undecidable later.
"""

from __future__ import annotations

import random
from fractions import Fraction

import pytest

from olympiad_data.ir.proof.prop import (
    MAX_DOMAIN_SIZE,
    And,
    Compare,
    Congruent,
    Divides,
    Exists,
    FiniteSet,
    Forall,
    Implies,
    IntRange,
    Member,
    Not,
    Or,
    PropEvaluationError,
    PropSyntaxError,
    Residues,
    bound_variables,
    canonicalize_prop,
    domain_values,
    evaluate_prop,
    free_variables,
    parse_prop,
    render_prop,
)

F = Fraction


# --------------------------------------------------------------------------
# Round trip and canonical form
# --------------------------------------------------------------------------

ROUND_TRIP_CASES = [
    "n ≥ 0",
    "n ^ 2 ≡ 0 (mod 4)",
    "n ^ 2 + 1 ≡ 3 (mod n + 2)",
    "3 ∣ n",
    "x ∈ {0, 1, 4}",
    "x ∈ [0..8]",
    "x ∈ ℤ/9",
    "¬(x < 0)",
    "¬(¬(x < 0))",
    "¬(a = 1 ∧ b = 2)",
    "a = 1 ∧ b = 2 ∧ c = 3",
    "a = 1 ∨ b = 2 ∧ c = 3",
    "a = 1 → b = 2 → c = 3",
    "(a = 1 → b = 2) → c = 3",
    "∀r∈ℤ/9: r ^ 3 % 9 ∈ {0, 1, 8}",
    "∃k∈[0..5]: 2 × k = 8",
    "∀n∈[1..3]: ∃k∈[0..9]: k = n × 2",
    "(x + 1) × 2 = 6",
    "∀r∈ℤ/4: r ^ 2 % 4 ∈ {0, 1} ∧ r ≥ 0",
]


@pytest.mark.parametrize("text", ROUND_TRIP_CASES)
def test_render_parse_round_trip(text: str) -> None:
    assert canonicalize_prop(text) == text


@pytest.mark.parametrize("text", ROUND_TRIP_CASES)
def test_canonicalization_is_a_fixed_point(text: str) -> None:
    once = canonicalize_prop(text)
    assert canonicalize_prop(once) == once


@pytest.mark.parametrize(
    "alias,canonical",
    [
        ("n >= 0", "n ≥ 0"),
        ("n <= 0", "n ≤ 0"),
        ("n != 0", "n ≠ 0"),
        ("3 | n", "3 ∣ n"),
        ("~(n = 0)", "¬(n = 0)"),
        ("a = 1 /\\ b = 2", "a = 1 ∧ b = 2"),
        ("a = 1 \\/ b = 2", "a = 1 ∨ b = 2"),
        ("a = 1 -> b = 2", "a = 1 → b = 2"),
        ("x in {1, 2}", "x ∈ {1, 2}"),
        ("forall k in [0..2]: k >= 0", "∀k∈[0..2]: k ≥ 0"),
        ("exists k in [0..2]: k = 1", "∃k∈[0..2]: k = 1"),
    ],
)
def test_ascii_aliases_normalize(alias: str, canonical: str) -> None:
    assert canonicalize_prop(alias) == canonical


def test_word_alias_does_not_eat_an_identifier_containing_it() -> None:
    """``min`` contains ``in``; the word-boundary guard must protect it."""

    assert canonicalize_prop("min(a, b) = 2") == "min(a, b) = 2"


def test_congruence_modulus_group_is_not_swallowed_as_arithmetic() -> None:
    """``(mod m)`` opens a paren but belongs to the congruence, not the operand."""

    from olympiad_data.ir.expr import render_expression

    node = parse_prop("n ^ 2 ≡ 0 (mod 4)")
    assert isinstance(node, Congruent)
    assert render_expression(node.left) == "n ^ 2"
    assert render_expression(node.right) == "0"
    assert render_expression(node.modulus) == "4"


def test_parenthesized_group_disambiguation() -> None:
    """A leading ``(`` may open a proposition or an arithmetic group."""

    assert isinstance(parse_prop("(a = 1) ∧ (b = 2)"), And)
    assert isinstance(parse_prop("(x + 1) × 2 = 6"), Compare)


def test_negation_is_always_parenthesized_for_the_reader() -> None:
    """``¬x < 0`` parses fine but reads as ``(¬x) < 0`` to a human auditor."""

    assert render_prop(Not(parse_prop("x < 0"))) == "¬(x < 0)"


# --------------------------------------------------------------------------
# Rejection — the unbounded constructs D2 forbids
# --------------------------------------------------------------------------

REJECT_CASES = [
    ("", "empty"),
    ("   ", "whitespace only"),
    ("x", "a bare term is not a proposition"),
    ("x = ", "missing right operand"),
    ("= 3", "missing left operand"),
    ("∀n∈ℤ: n > 0", "UNBOUNDED domain — the whole point of D2"),
    ("∀n∈ℝ: n > 0", "unbounded domain"),
    ("∀n: n > 0", "quantifier with no domain"),
    ("∀n∈[5..1]: n > 0", "empty integer range"),
    ("x ∈ {}", "empty finite set"),
    ("x ∈ ℤ/0", "zero modulus"),
    ("x ∈ ℤ/-3", "negative modulus"),
    ("(a = 1", "unbalanced parenthesis"),
    ("a = 1)", "unbalanced parenthesis"),
    ("x ≡ 1 (mod)", "congruence with no modulus"),
    ("x ≡ 1", "congruence with no modulus group"),
    ("∀9x∈[0..2]: x = x", "invalid bound variable"),
    ("∀X∈[0..2]: X = X", "uppercase bound variable"),
    ("x ∈ [a..b]", "range bounds must be closed values"),
    ("x ∈ [0.5..2]", "range bounds must be integers"),
    ("a = 1 ∧", "dangling connective"),
    ("¬", "dangling negation"),
    ("a = 1 = 2", "chained comparison"),
]


@pytest.mark.parametrize("text,why", REJECT_CASES)
def test_parser_rejects(text: str, why: str) -> None:
    with pytest.raises(PropSyntaxError):
        parse_prop(text)


def test_quantifier_constructor_rejects_an_invalid_bound_variable() -> None:
    """The parser rejects ``∀X∈…`` via the arithmetic identifier rule; the
    constructor must reject it independently, or a builder could sidestep it."""

    body = parse_prop("x = x")
    for bad in ("X", "9x", "", "n-1"):
        with pytest.raises(PropSyntaxError):
            Forall(bad, IntRange(0, 2), body)
        with pytest.raises(PropSyntaxError):
            Exists(bad, IntRange(0, 2), body)


def test_unbounded_quantifier_has_no_constructor_either() -> None:
    """Rejection must not be a parser-only accident — there is no node for a
    domain larger than the backends can enumerate."""

    with pytest.raises(PropSyntaxError):
        Forall("n", IntRange(0, MAX_DOMAIN_SIZE + 5), parse_prop("x = x"))


@pytest.mark.parametrize(
    "domain_factory,why",
    [
        (lambda: FiniteSet(()), "empty finite set"),
        (lambda: FiniteSet(tuple(F(i) for i in range(MAX_DOMAIN_SIZE + 1))), "over cap"),
        (lambda: IntRange(5, 1), "empty range"),
        (lambda: IntRange(0, MAX_DOMAIN_SIZE + 1), "over cap"),
        (lambda: Residues(0), "zero modulus"),
        (lambda: Residues(-3), "negative modulus"),
        (lambda: Residues(MAX_DOMAIN_SIZE + 1), "over cap"),
    ],
)
def test_domain_constructors_reject(domain_factory, why: str) -> None:
    with pytest.raises(PropSyntaxError):
        domain_factory()


def test_connective_arity_is_enforced() -> None:
    only_one = (parse_prop("a = 1"),)
    with pytest.raises(PropSyntaxError):
        And(only_one)
    with pytest.raises(PropSyntaxError):
        Or(only_one)


def test_unknown_comparison_is_rejected() -> None:
    sample = parse_prop("x = x")
    with pytest.raises(PropSyntaxError):
        Compare("~=", sample.left, sample.right)


# --------------------------------------------------------------------------
# Structure
# --------------------------------------------------------------------------


def test_and_or_flatten_so_rendering_is_a_fixed_point() -> None:
    a, b, c = (parse_prop(t) for t in ("a = 1", "b = 2", "c = 3"))
    nested = And((And((a, b)), c))
    assert len(nested.operands) == 3
    assert render_prop(nested) == "a = 1 ∧ b = 2 ∧ c = 3"


def test_operand_order_is_preserved_not_sorted() -> None:
    """Order is semantic for trace determinism, exactly as ``a + b`` is not
    reordered by the arithmetic canonicalizer."""

    assert canonicalize_prop("b = 2 ∧ a = 1") == "b = 2 ∧ a = 1"


def test_free_and_bound_variables() -> None:
    node = parse_prop("∀r∈ℤ/9: r ^ 3 % m ∈ {0, 1, 8}")
    assert free_variables(node) == ("m",)
    assert bound_variables(node) == ("r",)


def test_bound_variable_shadowing_is_not_reported_free() -> None:
    node = parse_prop("∀x∈[0..2]: x ≥ 0")
    assert free_variables(node) == ()


def test_free_variables_are_first_seen_order() -> None:
    node = parse_prop("b = 1 ∧ a = 2 ∧ b = c")
    assert free_variables(node) == ("b", "a", "c")


@pytest.mark.parametrize(
    "domain,expected",
    [
        (FiniteSet((F(0), F(1), F(4))), (F(0), F(1), F(4))),
        (IntRange(2, 5), (F(2), F(3), F(4), F(5))),
        (Residues(3), (F(0), F(1), F(2))),
    ],
)
def test_domain_values(domain, expected) -> None:
    assert domain_values(domain) == expected


# --------------------------------------------------------------------------
# Evaluation
# --------------------------------------------------------------------------


@pytest.mark.parametrize(
    "text,env,expected",
    [
        ("n ≥ 0", {"n": F(0)}, True),
        ("n ≥ 0", {"n": F(-1)}, False),
        ("n ≠ 3", {"n": F(3)}, False),
        ("3 ∣ n", {"n": F(6)}, True),
        ("3 ∣ n", {"n": F(7)}, False),
        ("3 ∣ n", {"n": F(-9)}, True),
        ("10 ≡ 4 (mod 3)", {}, True),
        ("10 ≡ 5 (mod 3)", {}, False),
        ("−1 ≡ 6 (mod 7)", {}, True),
        ("x ∈ {0, 1, 4}", {"x": F(4)}, True),
        ("x ∈ {0, 1, 4}", {"x": F(2)}, False),
        ("¬(x < 0)", {"x": F(1)}, True),
        ("a = 1 ∧ b = 2", {"a": F(1), "b": F(2)}, True),
        ("a = 1 ∧ b = 2", {"a": F(1), "b": F(3)}, False),
        ("a = 1 ∨ b = 2", {"a": F(9), "b": F(2)}, True),
        ("a = 1 → b = 2", {"a": F(9), "b": F(9)}, True),
        ("a = 1 → b = 2", {"a": F(1), "b": F(9)}, False),
        ("∃k∈[0..5]: 2 × k = 8", {}, True),
        ("∃k∈[0..5]: 2 × k = 9", {}, False),
        ("∀k∈[0..5]: k ≥ 0", {}, True),
        ("∀k∈[0..5]: k ≥ 1", {}, False),
    ],
)
def test_evaluate(text: str, env, expected: bool) -> None:
    assert evaluate_prop(parse_prop(text), env) is expected


def test_the_band_24_6_claim_decides() -> None:
    """Band 24.6 renders ``n^3 mod 9 in {0,1,8}`` and discharges nothing.

    This is that exact claim, machine-decided.
    """

    true_claim = parse_prop("∀r∈ℤ/9: r ^ 3 % 9 ∈ {0, 1, 8}")
    assert evaluate_prop(true_claim, {}) is True

    # And the checker must be able to say NO, or it is not a checker.
    false_claim = parse_prop("∀r∈ℤ/9: r ^ 3 % 9 ∈ {0, 1}")
    assert evaluate_prop(false_claim, {}) is False


def test_squares_mod_4_decides() -> None:
    assert evaluate_prop(parse_prop("∀r∈ℤ/4: r ^ 2 % 4 ∈ {0, 1}"), {}) is True
    assert evaluate_prop(parse_prop("∀r∈ℤ/4: r ^ 2 % 4 ∈ {0}"), {}) is False


@pytest.mark.parametrize(
    "text,env,why",
    [
        ("0 ∣ n", {"n": F(5)}, "divisibility by zero is not a proposition"),
        ("1 ≡ 1 (mod 0)", {}, "congruence modulo zero"),
        ("3 ∣ n", {"n": F(1, 2)}, "divisibility needs integers"),
        ("n ≡ 0 (mod 3)", {"n": F(1, 2)}, "congruence needs integers"),
    ],
)
def test_evaluation_raises_rather_than_guessing(text: str, env, why: str) -> None:
    """An ill-typed proposition must never be silently ``False``."""

    with pytest.raises(PropEvaluationError):
        evaluate_prop(parse_prop(text), env)


def test_missing_binding_raises() -> None:
    from olympiad_data.ir.expr import IREvaluationError

    with pytest.raises((PropEvaluationError, IREvaluationError)):
        evaluate_prop(parse_prop("n ≥ 0"), {})


# --------------------------------------------------------------------------
# Seeded fuzz — the same shape as the arithmetic IR's DAG fuzz
# --------------------------------------------------------------------------


def _random_prop(rng: random.Random, depth: int = 0) -> str:
    if depth >= 2 or rng.random() < 0.45:
        kind = rng.choice(["cmp", "div", "cong", "mem"])
        a, b = rng.randint(0, 20), rng.randint(1, 20)
        if kind == "cmp":
            return f"{a} {rng.choice(['=', '≠', '<', '≤', '>', '≥'])} {b}"
        if kind == "div":
            return f"{b} ∣ {a}"
        if kind == "cong":
            return f"{a} ≡ {rng.randint(0, 20)} (mod {b})"
        values = sorted({rng.randint(0, 9) for _ in range(rng.randint(1, 4))})
        return f"{a} ∈ {{{', '.join(str(v) for v in values)}}}"
    kind = rng.choice(["not", "and", "or", "implies", "forall", "exists"])
    if kind == "not":
        return f"¬({_random_prop(rng, depth + 1)})"
    if kind in {"and", "or"}:
        glyph = "∧" if kind == "and" else "∨"
        left = _random_prop(rng, depth + 1)
        right = _random_prop(rng, depth + 1)
        return f"({left}) {glyph} ({right})"
    if kind == "implies":
        return f"({_random_prop(rng, depth + 1)}) → ({_random_prop(rng, depth + 1)})"
    glyph = "∀" if kind == "forall" else "∃"
    return f"{glyph}v∈[0..{rng.randint(1, 6)}]: {_random_prop(rng, depth + 1)}"


def test_fuzz_round_trip_and_decidability() -> None:
    """200 random propositions must parse, render to a fixed point, and DECIDE.

    Deciding is the point: a proposition this language accepts but cannot
    evaluate would be exactly the wishful-notation failure D2 forbids.
    """

    rng = random.Random(20260821)
    for _ in range(200):
        text = _random_prop(rng)
        node = parse_prop(text)
        once = render_prop(node)
        assert render_prop(parse_prop(once)) == once, text
        assert isinstance(evaluate_prop(node, {}), bool), text


def test_fuzz_mutations_are_rejected() -> None:
    """Truncating a valid proposition must not silently produce another one."""

    rng = random.Random(7)
    rejected = 0
    for _ in range(200):
        text = _random_prop(rng)
        cut = text[: max(1, len(text) - rng.randint(1, 3))]
        try:
            parse_prop(cut)
        except PropSyntaxError:
            rejected += 1
    # Some truncations land on a shorter valid proposition (dropping a digit),
    # so this is a floor, not an equality. Measured 186/200 at this seed; the
    # floor is set just under it so the assert is a real gate rather than a
    # number no regression could ever trip.
    assert rejected >= 175
