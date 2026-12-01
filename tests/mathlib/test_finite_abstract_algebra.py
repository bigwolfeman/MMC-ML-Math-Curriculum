from __future__ import annotations

import random

import pytest

from olympiad_data.mathlib import polynomials_mod as poly
from olympiad_data.mathlib.finite_groups import (
    cyclic_group,
    quotient_group,
    symmetric_group,
    validate_group,
    validate_group_isomorphism,
    validate_subgroup,
)
from olympiad_data.mathlib.finite_rings import (
    multiples_ideal_zn,
    quotient_ring,
    validate_field,
    validate_ideal,
    validate_ring_isomorphism,
    zero_divisors,
    zn_ring,
)


def test_finite_group_validators_reject_bad_subgroup_and_nonnormal_quotient():
    z6 = cyclic_group(6)
    assert validate_group(z6).valid
    assert validate_subgroup(z6, {0, 3}).valid
    assert not validate_subgroup(z6, {0, 2}).valid

    s3 = symmetric_group(3)
    with pytest.raises(ValueError, match="normal"):
        quotient_group(s3, {(0, 1, 2), (1, 0, 2)})


def test_bijective_group_map_still_must_preserve_operation():
    z4 = cyclic_group(4)
    bad_bijection = {0: 0, 1: 1, 2: 3, 3: 2}

    result = validate_group_isomorphism(z4, z4, bad_bijection)

    assert not result.valid
    assert any("homomorphism failed" in error for error in result.errors)


def test_finite_ring_field_ideal_and_bad_isomorphism_checks():
    assert validate_field(zn_ring(7)).valid
    assert not validate_field(zn_ring(8)).valid
    assert zero_divisors(zn_ring(8)) == frozenset({2, 4, 6})

    ideal = multiples_ideal_zn(6, 3)
    assert validate_ideal(zn_ring(6), ideal).valid
    assert len(quotient_ring(zn_ring(6), ideal).elements) == 3

    bad_bijection = {0: 0, 1: 1, 2: 3, 3: 2}
    assert not validate_ring_isomorphism(zn_ring(4), zn_ring(4), bad_bijection).valid


def test_polynomial_arithmetic_over_finite_fields():
    assert poly.add((1, 2), (4, 0, 1), 5) == (0, 2, 1)
    assert poly.mul((1, 2), (4, 0, 1), 5) == (4, 3, 1, 2)

    division = poly.divmod_poly((1, 1, 0, 1), (1, 1), 2)
    assert poly.add(poly.mul(division.quotient, (1, 1), 2), division.remainder, 2) == (1, 1, 0, 1)
    assert poly.is_irreducible((1, 1, 1), 2)
    assert poly.quotient_multiply((1, 1), (0, 1), (1, 1, 1), 2) == (1,)


def test_long_division_records_one_step_per_degree_and_agrees_with_divmod():
    """The step record is the algorithm; ``divmod_poly`` is its trimmed view.

    Zero-lead degrees are kept as ``coeff == 0`` steps so the step count is a
    function of ``(deg f, deg g)`` alone -- a trace rendered from the record
    then has a shape fixed by the question, never by an intermediate value.
    """
    rng = random.Random(3911)
    for _ in range(500):
        p = rng.choice([2, 3, 5, 7])
        deg_g = rng.choice([1, 2])
        g = tuple(rng.randrange(p) for _ in range(deg_g)) + (rng.randrange(1, p),)
        f = tuple(rng.randrange(p) for _ in range(rng.randint(1, 4))) + (rng.randrange(1, p),)
        if poly.degree(f, p) < deg_g:
            continue
        div = poly.long_division(f, g, p)
        assert len(div.steps) == poly.degree(f, p) - deg_g + 1
        assert [s.shift for s in div.steps] == list(range(poly.degree(f, p) - deg_g, -1, -1))
        assert (div.lead_g * div.lead_g_inv) % p == 1
        running = poly.normalize(f, p)
        for step in div.steps:
            assert step.remainder_before == running
            assert step.coeff == (step.lead * div.lead_g_inv) % p
            assert step.subtractor == tuple(v % p for v in step.raw_subtractor)
            assert step.remainder_after == tuple((a - b) % p for a, b in zip(running, step.subtractor))
            assert len(step.remainder_after) == len(running)
            running = step.remainder_after
        assert poly.normalize(running, p) == div.remainder
        result = poly.divmod_poly(f, g, p)
        assert (result.quotient, result.remainder) == (div.quotient, div.remainder)
        assert poly.add(poly.mul(div.quotient, g, p), div.remainder, p) == poly.normalize(f, p)
        assert poly.degree(div.remainder, p) < deg_g
        assert poly.normalize(div.quotient_padded, p) == div.quotient


def test_long_division_keeps_zero_lead_steps():
    # f = x^3 + x^2 = x^2 (x + 1) over F_2. The degree-3 step clears everything,
    # so the degree-2 and degree-1 steps both carry coeff 0 -- and must still
    # appear, because the step count is fixed by (deg f, deg g).
    div = poly.long_division((0, 0, 1, 1), (1, 1), 2)
    assert [s.coeff for s in div.steps] == [1, 0, 0]
    assert [s.remainder_after for s in div.steps] == [(0, 0, 0, 0)] * 3
    assert div.quotient == (0, 0, 1) and div.remainder == (0,)


def test_convolution_terms_sum_to_mul():
    rng = random.Random(7)
    for _ in range(200):
        p = rng.choice([2, 3, 5, 7])
        a = tuple(rng.randrange(p) for _ in range(rng.randint(1, 4)))
        b = tuple(rng.randrange(p) for _ in range(rng.randint(1, 4)))
        terms = poly.convolution_terms(a, b)
        assert len(terms) == len(a) + len(b) - 1
        assert poly.normalize(tuple(sum(t) for t in terms), p) == poly.mul(a, b, p)
