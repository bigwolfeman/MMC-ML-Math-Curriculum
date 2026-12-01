"""Exact number-theory oracle checks for generated strategy traces."""

from __future__ import annotations

import ast
import math
import re
from collections.abc import Iterable

from olympiad_data.certification.levels import CertificationLevel
from olympiad_data.certification.oracles import (
    OracleCertification,
    refuted_check,
    unknown_check,
    verified_check,
)
from olympiad_data.certification.report import CertificationCheck
from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem
from olympiad_data.traces.strategy import StrategyTraceValidationReport
from olympiad_data.traces.tools import VerificationStatus


_BACKEND = "python_number_theory"
_INT_RE = r"-?\d[\d,]*"


def certify(
    problem: Problem,
    trace_report: StrategyTraceValidationReport,
) -> OracleCertification:
    """Certify exact, parseable number-theory leaves.

    This oracle is intentionally narrow: it promotes only traces whose emitted
    numeric claims can be independently recomputed from explicit data in the
    problem and trace. Prose theorem-family arguments remain uncertified here.
    """

    if not trace_report.valid:
        return OracleCertification()

    lines = tuple(_clean_line(step.content) for step in problem.steps)
    if problem.domain is not Domain.NUMBER_THEORY and not _has_explicit_nt_certificate(lines):
        return OracleCertification()
    checks: list[CertificationCheck] = []
    checks.extend(_crt_checks(problem, lines))
    checks.extend(_crt_compatibility_checks(problem, lines))
    checks.extend(_linear_diophantine_gcd_checks(problem, lines))
    checks.extend(_linear_congruence_checks(problem, lines))
    checks.extend(_inverse_checks(problem, lines))
    checks.extend(_euler_fermat_wilson_checks(problem, lines))
    checks.extend(_residue_checks(problem, lines))
    checks.extend(_legendre_nonresidue_checks(problem, lines))
    checks.extend(_multiplicative_order_checks(problem, lines))
    checks.extend(_exponential_diophantine_checks(problem, lines))
    checks.extend(_bounded_integer_solution_checks(problem, lines))
    checks.extend(_recognition_choice_checks(problem, lines))
    checks.extend(_contradiction_checks(lines))
    checks.extend(_vieta_checks(problem, lines))
    checks.extend(_pell_checks(problem, lines))
    checks.extend(_multiplicative_function_checks(problem, lines))
    checks.extend(_valuation_checks(problem, lines))
    checks.extend(_descent_checks(problem, lines))
    checks.extend(_euclid_witness_checks(lines))
    checks.extend(_squarefree_descent_checks(problem, lines))
    checks.extend(_prime_square_descent_checks(problem, lines))
    checks.extend(_multi_lemma_assembly_checks(problem, lines))
    checks.extend(_sum_two_squares_obstruction_witness_checks(problem, lines))
    checks.extend(_stage16_1_solve_or_reject_checks(problem, lines))
    checks.extend(_stage16_misc_checks(problem, lines))

    if not checks:
        if _looks_like_target_family(problem, lines):
            checks.append(
                unknown_check(
                    id="nt_oracle_unparsed",
                    backend=_BACKEND,
                    kind="number_theory_exact_oracle",
                    message="number-theory trace family is recognized but no exact parseable certificate was found",
                )
            )
        return OracleCertification(checks=tuple(checks))

    if all(check.status is VerificationStatus.VERIFIED for check in checks):
        return OracleCertification(
            checks=tuple(checks),
            achieved_level=CertificationLevel.C2_PROOF_LEAF,
        )
    return OracleCertification(checks=tuple(checks))


def _crt_checks(problem: Problem, lines: tuple[str, ...]) -> list[CertificationCheck]:
    checks: list[CertificationCheck] = []
    if problem.problem_type in {"choose_crt", "choose_valuation", "choose_residue"}:
        return checks
    given = _first_line(lines, "given:")
    if given is None:
        return checks

    graph = _parse_crt_graph(given)
    if graph is not None:
        if len(graph) == 2:
            checks.append(_check_crt_pair(problem, lines, (graph[0][0], graph[0][1], graph[1][0], graph[1][1])))
            return checks
        checks.append(_check_crt_graph(problem, lines, graph))
        return checks

    pair = _parse_crt_pair(given)
    if pair is None:
        return checks

    checks.append(_check_crt_pair(problem, lines, pair))
    return checks


def _crt_compatibility_checks(problem: Problem, lines: tuple[str, ...]) -> list[CertificationCheck]:
    """Honest second leaf for the non-coprime CRT assembly (30.5).

    The CRT residue leaf (``nt_crt_pair``) constructs x mod lcm(m1,m2). This
    checker independently recomputes the SOLVABILITY lemma -- g=gcd(m1,m2) and
    the divisibility g | (b-a) -- from the two congruences. It is a genuinely
    DIFFERENT computation (gcd + divisibility, not residue construction) and it
    is load-bearing: the residue answer only exists because the system is
    compatible. Tampering the stated gcd, residue-gap, or verdict refutes. Fires
    only when the trace declares an explicit ``crt_compatibility`` prove_leaf."""

    leaf = _first_line_containing(lines, "crt_compatibility")
    if leaf is None or "prove_leaf:" not in leaf:
        return []
    given = _first_line(lines, "given:")
    if given is None:
        return []
    pair = _parse_crt_pair(given)
    if pair is None:
        return [_unknown("nt_crt_compatibility", "crt_compatibility_leaf", "could not parse the CRT congruence pair")]
    a, m1, b, m2 = pair
    if m1 <= 1 or m2 <= 1:
        return [_refuted("nt_crt_compatibility", "crt_compatibility_leaf", "CRT moduli must be greater than 1")]
    gcd = math.gcd(m1, m2)
    residue_gap = b - a
    compatible = residue_gap % gcd == 0

    claimed_gcd = _field_int(leaf, "gcd")
    claimed_gap = _field_int(leaf, "residue_gap")
    if claimed_gcd is None or claimed_gap is None:
        return [_unknown("nt_crt_compatibility", "crt_compatibility_leaf", "crt_compatibility leaf is missing gcd or residue_gap")]
    divisible_true = "divisible=true" in leaf

    # Pin the assembled answer to the recomputed CRT class here: in a proof
    # assembly, nt_crt_pair skips the answer==residue check (the assembled answer
    # may combine leaves), so without this the mod-class answer channel would be
    # unpinned for 30.5. This checker is 30.5-specific (fires only on a
    # crt_compatibility leaf), so pinning the answer here is safe.
    answer_class = _parse_answer_mod_class(problem.answer)
    expected_class = _crt_pair(a, m1, b, m2)
    answer_ok = answer_class is not None and answer_class == expected_class

    ok = (
        claimed_gcd == gcd
        and claimed_gap == residue_gap
        and divisible_true
        and compatible
        and answer_ok
    )
    leaf_id = _matching_lemma_leaf(lines, ("solvability",))
    if ok:
        return [
            _verified(
                "nt_crt_compatibility",
                "crt_compatibility_leaf",
                f"solvability recomputed: gcd({m1},{m2})={gcd} divides (b-a)={residue_gap}",
                _certified_leaf_details(leaf_id),
            )
        ]
    return [
        _refuted(
            "nt_crt_compatibility",
            "crt_compatibility_leaf",
            f"claimed gcd={claimed_gcd}, gap={claimed_gap}, divisible={divisible_true}, "
            f"answer={problem.answer!r}; recomputed gcd={gcd}, gap={residue_gap}, "
            f"compatible={compatible}, expected_class={expected_class}",
        )
    ]


def _linear_diophantine_gcd_checks(problem: Problem, lines: tuple[str, ...]) -> list[CertificationCheck]:
    if problem.problem_type not in {"linear_diophantine_normalize", "linear_diophantine_obstruction"}:
        return []
    given = _first_line(lines, "given:")
    leaf = _first_line_containing(lines, "prove_leaf: linear_diophantine_gcd")
    if given is None or leaf is None or "linear_diophantine_gcd" not in leaf:
        return []
    match = re.search(rf"equation=({_INT_RE})x\+({_INT_RE})y=({_INT_RE}) over integers", given)
    if match is None:
        return [_unknown("nt_linear_diophantine_gcd", "linear_diophantine_gcd", "could not parse integer linear equation")]
    a, b, c = (_parse_int(group) for group in match.groups())
    claimed_a = _field_int(leaf, "a")
    claimed_b = _field_int(leaf, "b")
    claimed_c = _field_int(leaf, "c")
    claimed_gcd = _field_int(leaf, "gcd")
    if None in (claimed_a, claimed_b, claimed_c, claimed_gcd):
        return [_unknown("nt_linear_diophantine_gcd", "linear_diophantine_gcd", "leaf is missing a, b, c, or gcd")]
    gcd = math.gcd(a, b)
    base_ok = (claimed_a, claimed_b, claimed_c, claimed_gcd) == (a, b, c, gcd) and gcd > 0
    if "verdict=no_solution" in leaf:
        ok = base_ok and c % gcd != 0 and problem.answer.strip().lower() == "no integer solutions"
        return [
            _verified(
                "nt_linear_diophantine_gcd",
                "linear_diophantine_gcd",
                f"gcd({a}, {b})={gcd} does not divide {c}",
            )
            if ok
            else _refuted(
                "nt_linear_diophantine_gcd",
                "linear_diophantine_gcd",
                "linear Diophantine obstruction failed recomputation",
                (f"gcd={gcd}", f"answer={problem.answer!r}"),
            )
        ]
    normalized = re.search(rf"normalized=({_INT_RE})x\+({_INT_RE})y=({_INT_RE})", leaf)
    if normalized is None:
        return [_unknown("nt_linear_diophantine_gcd", "linear_diophantine_gcd", "normalized branch has no normalized equation")]
    reduced_a, reduced_b, reduced_c = (_parse_int(group) for group in normalized.groups())
    expected = (a // gcd, b // gcd, c // gcd) if c % gcd == 0 else None
    ok = (
        base_ok
        and expected is not None
        and (reduced_a, reduced_b, reduced_c) == expected
        and math.gcd(reduced_a, reduced_b) == 1
        and _ints(problem.answer) == [*expected]
    )
    return [
        _verified(
            "nt_linear_diophantine_gcd",
            "linear_diophantine_gcd",
            f"dividing by gcd {gcd} gives {reduced_a}x+{reduced_b}y={reduced_c}",
        )
        if ok
        else _refuted(
            "nt_linear_diophantine_gcd",
            "linear_diophantine_gcd",
            "linear Diophantine normalization failed recomputation",
            (f"expected={expected}", f"answer={problem.answer!r}"),
        )
    ]


def _linear_congruence_checks(problem: Problem, lines: tuple[str, ...]) -> list[CertificationCheck]:
    given = _first_line(lines, "given:")
    if given is None or "solve" not in given or "x==" not in given:
        return []
    match = re.search(rf"solve\s+({_INT_RE})x==({_INT_RE})\s+mod\s+({_INT_RE})", given)
    if match is None:
        return []
    a, b, modulus = (_parse_int(group) for group in match.groups())
    construct = _first_line_containing(lines, "solutions mod")
    if construct is None:
        expected = _linear_congruence_solutions(a, b, modulus)
        reject = _first_prefixed(lines, "reject:")
        ok = not expected and reject is not None and problem.answer.strip().lower() == "no solution"
        return [
            _verified(
                "nt_linear_congruence",
                "linear_congruence",
                f"gcd divisibility gate proves {a}x == {b} mod {modulus} has no solutions",
            )
            if ok
            else _refuted(
                "nt_linear_congruence",
                "linear_congruence",
                f"missing solution-set witness while recomputation gives {expected}",
            )
        ]
    claimed_solutions = _parse_int_set(construct)
    if claimed_solutions is None:
        return [
            _unknown(
                "nt_linear_congruence",
                "linear_congruence",
                "could not parse claimed linear-congruence solution set",
            )
        ]
    if modulus <= 1:
        return [_refuted("nt_linear_congruence", "linear_congruence", "modulus must be greater than 1")]

    expected = _linear_congruence_solutions(a, b, modulus)
    ok = claimed_solutions == expected and _answer_set(problem.answer) == expected
    return [
        _verified(
            "nt_linear_congruence",
            "linear_congruence",
            f"solutions to {a}x == {b} mod {modulus} recompute to {expected}",
        )
        if ok
        else _refuted(
            "nt_linear_congruence",
            "linear_congruence",
            f"claimed {claimed_solutions} but recomputed {expected}",
            (f"answer={problem.answer!r}",),
        )
    ]


def _inverse_checks(problem: Problem, lines: tuple[str, ...]) -> list[CertificationCheck]:
    given = _first_line(lines, "given:")
    if given is None or "solve" not in given or "u==1" not in given:
        return []
    match = re.search(rf"solve\s+({_INT_RE})u==1\s+mod\s+({_INT_RE})", given)
    if match is None:
        return []
    value, modulus = (_parse_int(group) for group in match.groups())
    if modulus <= 1:
        return [_refuted("nt_mod_inverse", "modular_inverse", "modulus must be greater than 1")]

    gcd = math.gcd(value, modulus)
    construct = _first_prefixed(lines, "construct:") or _first_line_matching(lines, r"→\s*u=(-?\d[\d,]*)")
    reject = _first_prefixed(lines, "reject:") or _first_line_containing(lines, "reject inverse")
    if construct is not None:
        inv_match = re.search(rf"\bu=({_INT_RE})\b", construct)
        if inv_match is None:
            return [_unknown("nt_mod_inverse", "modular_inverse", "could not parse inverse witness")]
        inverse = _parse_int(inv_match.group(1))
        expected = pow(value % modulus, -1, modulus) if gcd == 1 else None
        ok = expected is not None and inverse == expected and _answer_int(problem.answer) == expected
        return [
            _verified(
                "nt_mod_inverse",
                "modular_inverse",
                f"{value} inverse mod {modulus} recomputes to {expected}",
            )
            if ok
            else _refuted(
                "nt_mod_inverse",
                "modular_inverse",
                f"claimed inverse {inverse} but recomputed {expected}",
                (f"gcd={gcd}", f"answer={problem.answer!r}"),
            )
        ]
    if reject is not None and (
        any(token in reject.lower() for token in ("inverse", "invert"))
        or ("gcd" in reject.lower() and problem.answer.strip().lower() == "no inverse")
    ):
        ok = gcd != 1 and problem.answer.strip().lower() == "no inverse"
        return [
            _verified(
                "nt_mod_inverse",
                "modular_inverse",
                f"gcd({value}, {modulus})={gcd}, so no inverse exists",
            )
            if ok
            else _refuted(
                "nt_mod_inverse",
                "modular_inverse",
                f"trace rejects inverse but gcd({value}, {modulus})={gcd}",
                (f"answer={problem.answer!r}",),
            )
        ]
    return []


def _stage16_1_solve_or_reject_checks(problem: Problem, lines: tuple[str, ...]) -> list[CertificationCheck]:
    """16.1 modular obstruction, solve-or-reject mix. Recomputes the residue table
    / two-squares representation and pins the witness answer or the ``no solution``
    verdict, refuting a wrong witness set or a wrong verdict."""
    pt = problem.problem_type
    if pt not in {"square_obstruction", "sum_two_squares_obstruction", "legendre_lite_nonresidue"}:
        return []
    given = _first_line(lines, "given:")
    if given is None:
        return []

    if pt == "sum_two_squares_obstruction":
        match = re.search(rf"x²\+y²\s*=\s*({_INT_RE})", given)
        if match is None:
            return [_unknown("nt_two_squares_solve", "sum_two_squares", "could not parse x²+y²=n")]
        n = _parse_int(match.group(1))
        pair = None
        for x in range(math.isqrt(n) + 1):
            rem = n - x * x
            y = math.isqrt(rem)
            if y * y == rem:
                pair = tuple(sorted((x, y)))
                break
        if pair is not None:
            expected = f"({pair[0]}, {pair[1]})"
            ok = problem.answer.strip() == expected
            detail = f"witness {expected}"
        else:
            ok = problem.answer.strip().lower() == "no solution"
            detail = f"{n} ≡ {n % 4} (mod 4) has no two-square representation"
        return [
            _verified("nt_two_squares_solve", "sum_two_squares", f"x²+y²={n}: {detail}")
            if ok
            else _refuted("nt_two_squares_solve", "sum_two_squares", "two-square solve/reject failed recomputation", (f"n={n}", f"answer={problem.answer!r}"))
        ]

    # square_obstruction / legendre_lite_nonresidue: x² ≡ t (mod m)
    match = re.search(rf"x²\s*≡\s*({_INT_RE})\s*\(mod\s*({_INT_RE})\)", given)
    if match is None:
        return [_unknown("nt_square_solve", "quadratic_residue", "could not parse x² ≡ t (mod m)")]
    target = _parse_int(match.group(1)) % _parse_int(match.group(2))
    modulus = _parse_int(match.group(2))
    squares = {r * r % modulus for r in range(modulus)}
    ident = "nt_legendre_solve" if pt == "legendre_lite_nonresidue" else "nt_square_solve"
    if target in squares:
        roots = sorted(x for x in range(modulus) if x * x % modulus == target)
        expected = "{" + ", ".join(str(r) for r in roots) + "}" + f" mod {modulus}"
        ok = problem.answer.strip() == expected
        detail = f"roots {expected}"
    else:
        ok = problem.answer.strip().lower() == "no solution"
        detail = f"{target} ∉ squares mod {modulus}"
    return [
        _verified(ident, "quadratic_residue", f"x² ≡ {target} (mod {modulus}): {detail}")
        if ok
        else _refuted(ident, "quadratic_residue", "square solve/reject failed recomputation", (f"target={target}", f"modulus={modulus}", f"answer={problem.answer!r}"))
    ]


def _stage16_misc_checks(problem: Problem, lines: tuple[str, ...]) -> list[CertificationCheck]:
    # Despite the historical name, the same exact generator families recur in
    # Stage 23. Dispatch by problem_type and parseable certificate, not parent id.
    problem_type = problem.problem_type
    given = _first_line(lines, "given:")
    if given is None:
        return []

    if problem_type == "integral_root_gate":
        pre = _first_line_containing(lines, "root_sum=")
        jump = _first_line_containing(lines, "roots t")
        if pre is None or jump is None:
            return []
        total = _field_int(pre, "root_sum")
        product = _field_int(pre, "root_product")
        roots = tuple(_ints(jump))
        ok = (
            total is not None
            and product is not None
            and len(roots) == 2
            and sum(roots) == total
            and roots[0] * roots[1] == product
            and _answer_pair(problem.answer) == roots
        )
        return [_verified("nt_vieta_integral_roots", "vieta_gate", "integer roots match Vieta sum/product") if ok else _refuted("nt_vieta_integral_roots", "vieta_gate", "Vieta integral-root gate failed recomputation")]

    if problem_type == "smaller_positive_root":
        match = re.search(rf"t\^2-({_INT_RE})t\+({_INT_RE})=0 include ({_INT_RE})", given)
        jump = _first_line_containing(lines, "t′=")
        if match is None or jump is None:
            return []
        total, product, large = (_parse_int(group) for group in match.groups())
        jumped = _ints(jump)
        answer = _ints(problem.answer)
        small = jumped[-1] if jumped else None
        ok = small is not None and answer == [small] and small == total - large and small * large == product and 0 < small < large
        return [_verified("nt_vieta_smaller_root", "vieta_gate", f"smaller root recomputes to {small}") if ok else _refuted("nt_vieta_smaller_root", "vieta_gate", "smaller-root Vieta gate failed recomputation")]

    if problem_type == "nonmonic_gate_reject":
        match = re.search(rf"({_INT_RE})t\^2-({_INT_RE})t\+({_INT_RE})=0 has root ({_INT_RE})", given)
        if match is None:
            return []
        a, _b, c, root = (_parse_int(group) for group in match.groups())
        ok = a != 1 and root != 0 and c % (a * root) != 0 and problem.answer == "integer jump invalid"
        return [_verified("nt_vieta_nonmonic_gate", "vieta_gate", "nonmonic second root is nonintegral") if ok else _refuted("nt_vieta_nonmonic_gate", "vieta_gate", "nonmonic Vieta gate failed recomputation")]

    if problem_type == "factor_3mod4_obstruct":
        match = re.search(
            rf"n=({_INT_RE}) factor contains p=({_INT_RE}) exponent=({_INT_RE})",
            given,
        )
        if match is None:
            return []
        n, prime, exponent = (_parse_int(group) for group in match.groups())
        ok = (
            n > 0
            and _is_prime(prime)
            and prime % 4 == 3
            and exponent > 0
            and exponent % 2 == 1
            and n % (prime**exponent) == 0
            and n % (prime ** (exponent + 1)) != 0
            and problem.answer == "no representation"
        )
        return [
            _verified(
                "nt_sum_two_squares_factor_obstruction",
                "sum_two_squares_obstruction",
                f"prime {prime} == 3 mod 4 has odd exact exponent {exponent} in {n}",
            )
            if ok
            else _refuted(
                "nt_sum_two_squares_factor_obstruction",
                "sum_two_squares_obstruction",
                "3 mod 4 prime-factor obstruction failed exact recomputation",
            )
        ]

    if problem_type in {"coprime_linear_gate", "zero_rhs_normalize"}:
        match = re.search(rf"equation=({_INT_RE})x\+({_INT_RE})y=({_INT_RE}) over integers", given)
        if match is None:
            return []
        a, b, c = (_parse_int(group) for group in match.groups())
        gcd = math.gcd(a, b)
        if problem_type == "coprime_linear_gate":
            ok = gcd == 1 and c % gcd == 0 and problem.answer == "integer solutions exist"
        else:
            reduced = (a // gcd, b // gcd, c // gcd)
            ok = c == 0 and problem.answer == f"{reduced[0]}x+{reduced[1]}y=0"
        return [_verified("nt_gcd_normalization_gate", "gcd_normalization", f"gcd gate recomputes gcd={gcd}") if ok else _refuted("nt_gcd_normalization_gate", "gcd_normalization", "gcd-normalization gate failed recomputation")]

    if problem_type in {"coprime_product", "noncoprime_product_gate"}:
        a = _field_int(given, "a")
        b = _field_int(given, "b")
        if a is None or b is None:
            return []
        values = _parse_named_values(problem.answer, ("phi", "tau", "sigma"))
        factors = _factorize(a * b)
        expected = {
            "phi": _euler_phi_from_factors(factors),
            "tau": _tau_from_factors(factors),
            "sigma": _sigma_from_factors(factors),
        }
        ok = values == expected
        if problem_type == "coprime_product":
            ok = ok and math.gcd(a, b) == 1
        else:
            ok = ok and math.gcd(a, b) > 1 and any(line.startswith("reject:") for line in lines)
        return [_verified("nt_multiplicative_gate", "multiplicative_functions", f"merged factorization recomputes {expected}") if ok else _refuted("nt_multiplicative_gate", "multiplicative_functions", "multiplicative-function gate failed recomputation")]

    if problem_type in {"square_d_reject", "negative_d_reject"}:
        match = re.search(r"x\^2-(-?\d[\d,]*)y\^2=1", given)
        if match is None:
            return []
        d = _parse_int(match.group(1))
        if problem_type == "square_d_reject":
            root = math.isqrt(d)
            ok = d > 0 and root * root == d and problem.answer == "Pell recurrence invalid"
        else:
            ok = d < 0 and problem.answer == "positive-D branch invalid"
        return [_verified("nt_pell_precondition_gate", "pell_recurrence", f"Pell precondition rejection recomputes D={d}") if ok else _refuted("nt_pell_precondition_gate", "pell_recurrence", "Pell precondition gate failed recomputation")]

    if problem_type == "zero_construct":
        n = _field_int(given, "n")
        construct = _first_line(lines, "construct:")
        values = tuple(_ints(construct or ""))
        ok = n is not None and len(values) >= 2 and values[0] * values[0] + values[1] * values[1] == n and _answer_pair(problem.answer) == (values[0], values[1])
        return [_verified("nt_sum_two_squares_zero", "sum_two_squares", "zero-term construction recomputes n") if ok else _refuted("nt_sum_two_squares_zero", "sum_two_squares", "zero-term two-squares construction failed recomputation")]

    if problem_type in {"mod3_reject", "mod4_reject"}:
        modulus = _modulus_from_line(_first_line(lines, "choose_modulus:") or "")
        rhs_values = _ints(given)
        rhs = rhs_values[-1] if rhs_values else None
        ok = modulus is not None and rhs is not None and rhs % modulus != 0 and problem.answer == "no solution"
        return [_verified("nt_exponential_mod_reject", "exponential_diophantine", f"right side is nonzero mod {modulus}") if ok else _refuted("nt_exponential_mod_reject", "exponential_diophantine", "exponential modular rejection failed recomputation")]

    if problem_type == "p2_odd_exponent_invalid":
        prime = _field_int(given, "prime")
        base = _field_int(given, "base")
        exponent = _field_int(given, "exponent")
        ok = prime == 2 and base is not None and base % 2 == 1 and exponent is not None and exponent % 2 == 1 and problem.answer == "LTE invalid"
        return [_verified("nt_p2_lte_parity_gate", "valuation", "odd exponent rejects p=2 even-exponent LTE branch") if ok else _refuted("nt_p2_lte_parity_gate", "valuation", "p=2 LTE parity gate failed recomputation")]

    if problem_type == "choose_inverse":
        match = re.search(rf"solve\s+({_INT_RE})u==1\s+mod\s+({_INT_RE})", given)
        check = _first_line(lines, "check:")
        if match is None or check is None:
            return []
        value, modulus = (_parse_int(group) for group in match.groups())
        gcd = math.gcd(value, modulus)
        ok = gcd == _field_int(check, "gcd") and gcd > 1 and problem.answer == "gcd invertibility gate"
        return [_verified("nt_theorem_choice_inverse", "theorem_precondition_choice", "noninvertible congruence selects gcd gate") if ok else _refuted("nt_theorem_choice_inverse", "theorem_precondition_choice", "inverse theorem-choice gate failed recomputation")]

    # 16.15 sum-of-two-squares obstruction verdicts: pin the "no representation"
    # answer against a fresh brute check. Keyed to 16.15's given format (a literal
    # target after "="), which distinguishes it from stage-23.10's overrides
    # (given "x^2+y^2=n with n=..." / integer witness answers).
    if problem_type == "obstruct":
        match = re.search(rf"x\^2\+y\^2=({_INT_RE})\s*$", given)
        if match is not None:
            n = _parse_int(match.group(1))
            representable = any(x * x + y * y == n for x in range(math.isqrt(n) + 1) for y in range(x, math.isqrt(n) + 1))
            ok = n > 0 and not representable and problem.answer.strip() == "no representation"
            return [
                _verified("nt_two_squares_obstruct", "sum_two_squares_obstruction", f"{n} is not a sum of two squares")
                if ok
                else _refuted("nt_two_squares_obstruct", "sum_two_squares_obstruction", f"two-square obstruction failed recomputation for n={n}", (f"answer={problem.answer!r}",))
            ]

    # 16.15's prime lane (identified by its choose_modulus trace; stage-23.10's
    # prime lane uses a fermat_prime= witness and a different answer). Gate on the
    # trace, not the answer, so a tampered answer is refuted rather than skipped.
    if problem_type == "prime_3_mod4_obstruct" and any("choose_modulus" in line for line in lines):
        match = re.search(rf"prime p=({_INT_RE}) and x\^2\+y\^2=p", given)
        if match is not None:
            p = _parse_int(match.group(1))
            ok = _is_prime(p) and p % 4 == 3 and problem.answer.strip() == "no representation"
            return [
                _verified("nt_two_squares_prime_obstruct", "sum_two_squares_obstruction", f"prime {p} ≡ 3 (mod 4) is not a sum of two squares")
                if ok
                else _refuted("nt_two_squares_prime_obstruct", "sum_two_squares_obstruction", f"prime two-square obstruction failed recomputation for p={p}", (f"answer={problem.answer!r}",))
            ]

    return []


def _euler_fermat_wilson_checks(problem: Problem, lines: tuple[str, ...]) -> list[CertificationCheck]:
    if problem.problem_type not in {
        "euler_valid",
        "euler_invalid",
        "euler_phi_reduction",
        "fermat_prime",
        "fermat_little_theorem",
        "wilson_prime",
        "wilson_factorial",
        "crt_then_euler",
    }:
        return []

    given = _first_line_matching(lines, r"given:.*(?:base=|prime=|compute\s+)")
    if given is None:
        return []

    if problem.problem_type in {"wilson_prime", "wilson_factorial"}:
        return [_check_wilson_factorial(problem, lines, given)]

    if problem.problem_type in {"fermat_prime", "fermat_little_theorem"}:
        return [_check_fermat_power(problem, lines, given)]

    return [_check_euler_power_or_rejection(problem, lines, given)]


def _check_euler_power_or_rejection(
    problem: Problem,
    lines: tuple[str, ...],
    given: str,
) -> CertificationCheck:
    parsed = _parse_euler_power_given(given)
    if parsed is None:
        return _unknown("nt_euler_power", "euler_fermat_wilson", "could not parse Euler power certificate")
    base, exponent, modulus = parsed
    if modulus <= 1:
        return _refuted("nt_euler_power", "euler_fermat_wilson", "Euler modulus must be greater than 1")

    gcd = math.gcd(base, modulus)
    claimed_gcd = _first_field_int(lines, "gcd")
    if problem.problem_type == "euler_invalid":
        ok = gcd != 1 and problem.answer.strip() == "Euler invalid" and _first_prefixed(lines, "reject:") is not None
        if claimed_gcd is not None:
            ok = ok and claimed_gcd == gcd
        return (
            _verified(
                "nt_euler_precondition",
                "euler_fermat_wilson",
                f"Euler reduction rejected because gcd({base}, {modulus})={gcd}",
            )
            if ok
            else _refuted(
                "nt_euler_precondition",
                "euler_fermat_wilson",
                "Euler invalid branch does not match the parsed gcd gate",
                (f"gcd={gcd}", f"claimed_gcd={claimed_gcd}", f"answer={problem.answer!r}"),
            )
        )

    phi = _euler_phi(modulus)
    claimed_phi = _first_field_int(lines, "phi")
    claimed_reduced = _parse_euler_reduced_exponent(lines)
    claimed_residue = _parse_power_residue_claim(lines, base=base, exponent=exponent, modulus=modulus)
    expected_residue = pow(base, exponent, modulus)
    answer = _answer_int(problem.answer)
    ok = (
        gcd == 1
        and (claimed_gcd is None or claimed_gcd == 1)
        and claimed_phi == phi
        and (claimed_reduced is None or claimed_reduced == exponent % phi)
        and claimed_residue == expected_residue
        and answer == expected_residue
    )
    return (
        _verified(
            "nt_euler_power",
            "euler_fermat_wilson",
            f"Euler power residue recomputes to {expected_residue} modulo {modulus}",
            (
                *_certified_leaf_details(
                    _matching_lemma_leaf(lines, ("euler",))
                    or _matching_lemma_leaf(lines, ("phi",))
                ),
                f"phi={phi}",
                f"exponent_mod_phi={exponent % phi}",
            ),
        )
        if ok
        else _refuted(
            "nt_euler_power",
            "euler_fermat_wilson",
            "Euler power certificate failed recomputation",
            (
                f"gcd={gcd}",
                f"claimed_phi={claimed_phi}",
                f"expected_phi={phi}",
                f"claimed_reduced={claimed_reduced}",
                f"claimed_residue={claimed_residue}",
                f"expected_residue={expected_residue}",
                f"answer={problem.answer!r}",
            ),
        )
    )


def _check_fermat_power(problem: Problem, lines: tuple[str, ...], given: str) -> CertificationCheck:
    match = re.search(rf"prime=({_INT_RE}),\s*base=({_INT_RE}),\s*exponent=({_INT_RE})", given)
    if match is None:
        return _unknown("nt_fermat_power", "euler_fermat_wilson", "could not parse Fermat power certificate")
    prime, base, exponent = (_parse_int(group) for group in match.groups())
    claimed_reduced = _parse_fermat_reduced_exponent(lines)
    claimed_residue = _parse_power_residue_claim(lines, base=base, exponent=exponent, modulus=prime)
    expected_residue = pow(base, exponent, prime) if prime > 1 else None
    answer = _answer_int(problem.answer)
    ok = (
        _is_prime(prime)
        and base % prime != 0
        and claimed_reduced == exponent % (prime - 1)
        and claimed_residue == expected_residue
        and answer == expected_residue
    )
    return (
        _verified(
            "nt_fermat_power",
            "euler_fermat_wilson",
            f"Fermat power residue recomputes to {expected_residue} modulo {prime}",
            (f"exponent_mod_p_minus_1={exponent % (prime - 1) if prime > 1 else None}",),
        )
        if ok
        else _refuted(
            "nt_fermat_power",
            "euler_fermat_wilson",
            "Fermat power certificate failed recomputation",
            (
                f"prime={prime}",
                f"base={base}",
                f"claimed_reduced={claimed_reduced}",
                f"claimed_residue={claimed_residue}",
                f"expected_residue={expected_residue}",
                f"answer={problem.answer!r}",
            ),
        )
    )


def _check_wilson_factorial(problem: Problem, lines: tuple[str, ...], given: str) -> CertificationCheck:
    match = re.search(rf"prime=({_INT_RE})", given)
    if match is None:
        return _unknown("nt_wilson_factorial", "euler_fermat_wilson", "could not parse Wilson certificate")
    prime = _parse_int(match.group(1))
    if prime <= 1:
        expected = None
    else:
        expected = math.prod(range(1, prime)) % prime
    claimed_rewrite = _parse_wilson_rewrite(lines)
    claimed_residue = _parse_simple_residue_claim(lines)
    answer = _answer_int(problem.answer)
    ok = _is_prime(prime) and expected == prime - 1 and claimed_rewrite == expected and claimed_residue == expected and answer == expected
    return (
        _verified(
            "nt_wilson_factorial",
            "euler_fermat_wilson",
            f"Wilson product (p-1)! recomputes to {expected} modulo {prime}",
        )
        if ok
        else _refuted(
            "nt_wilson_factorial",
            "euler_fermat_wilson",
            "Wilson factorial certificate failed recomputation",
            (
                f"prime={prime}",
                f"claimed_rewrite={claimed_rewrite}",
                f"claimed_residue={claimed_residue}",
                f"expected={expected}",
                f"answer={problem.answer!r}",
            ),
        )
    )


def _residue_checks(problem: Problem, lines: tuple[str, ...]) -> list[CertificationCheck]:
    checks: list[CertificationCheck] = []
    for index, line in enumerate(lines):
        if "square_residues" in line:
            checks.append(_check_square_residue_set(problem, lines, index, line))
        elif "pmod" in line and "^2" in line and "\\in" in line:
            checks.append(_check_square_residue_set(problem, lines, index, line))
        elif "^2" in line and "equiv" in line and "pmod" in line:
            table_check = _check_explicit_square_table(lines, index, line)
            if table_check is not None:
                checks.append(table_check)
    return _dedupe_checks(checks)


def _legendre_nonresidue_checks(problem: Problem, lines: tuple[str, ...]) -> list[CertificationCheck]:
    # 16.1 legendre_lite_nonresidue now uses the solve-or-reject checker
    # (_stage16_1_solve_or_reject_checks); only 16.13 legendre_reject stays here.
    if problem.problem_type not in {"legendre_reject"}:
        return []
    given = _first_line(lines, "given:")
    if given is None or "x^2" not in given:
        return []
    match = re.search(rf"x\^2\s*==\s*({_INT_RE})\s+mod\s+({_INT_RE})", given)
    if match is None:
        return [_unknown("nt_legendre_nonresidue", "quadratic_nonresidue", "could not parse quadratic congruence")]
    target, prime = (_parse_int(group) for group in match.groups())
    case_line = _first_prefixed(lines, "case:")
    claimed_euler = None
    if case_line is not None:
        values = _ints(case_line)
        if values:
            claimed_euler = values[-2] if "mod" in case_line and len(values) >= 2 else values[-1]
    expected_euler = pow(target % prime, (prime - 1) // 2, prime) if _is_prime(prime) and prime > 2 else None
    claimed_ok = (
        claimed_euler is None
        or claimed_euler == expected_euler
        or (claimed_euler == -1 and expected_euler == prime - 1)
    )
    ok = (
        expected_euler == prime - 1
        and claimed_ok
        and problem.answer.strip().lower() in {"no solution", "no integer solutions", "no representation"}
    )
    return [
        _verified(
            "nt_legendre_nonresidue",
            "quadratic_nonresidue",
            f"Euler criterion gives {target}^(({prime}-1)/2) == -1 mod {prime}",
        )
        if ok
        else _refuted(
            "nt_legendre_nonresidue",
            "quadratic_nonresidue",
            "Legendre-lite nonresidue claim failed recomputation",
            (f"prime={prime}", f"expected_euler={expected_euler}", f"claimed_euler={claimed_euler}"),
        )
    ]


def _multiplicative_order_checks(problem: Problem, lines: tuple[str, ...]) -> list[CertificationCheck]:
    if problem.problem_type != "multiplicative_order":
        return []
    given = _first_line(lines, "given:")
    case_line = _first_line_containing(lines, "first return occurs at k=")
    if case_line is None:
        case_line = _first_line_containing(lines, "candidate_order=")
    if given is None or case_line is None:
        return []
    base = _field_int(given, "base")
    modulus = _field_int(given, "modulus")
    claimed_order = _field_int(case_line, "k")
    if claimed_order is None:
        claimed_order = _field_int(case_line, "candidate_order")
    if base is None or modulus is None or claimed_order is None:
        return [_unknown("nt_multiplicative_order", "multiplicative_order", "could not parse order certificate")]
    if modulus <= 1 or math.gcd(base, modulus) != 1:
        return [_refuted("nt_multiplicative_order", "multiplicative_order", "base must be invertible modulo modulus")]
    expected = _multiplicative_order(base, modulus)
    answer = _answer_int(problem.answer)
    ok = claimed_order == expected and answer == expected
    return [
        _verified(
            "nt_multiplicative_order",
            "multiplicative_order",
            f"least positive return of {base} modulo {modulus} is {expected}",
        )
        if ok
        else _refuted(
            "nt_multiplicative_order",
            "multiplicative_order",
            "multiplicative order certificate failed recomputation",
            (f"expected={expected}", f"claimed={claimed_order}", f"answer={problem.answer!r}"),
        )
    ]


def _exponential_diophantine_checks(problem: Problem, lines: tuple[str, ...]) -> list[CertificationCheck]:
    if problem.problem_type not in {"bounded_unique", "parity_reject"}:
        return []
    given = _first_line(lines, "given:")
    if given is None:
        return []
    if problem.problem_type == "parity_reject":
        return [_check_exponential_parity_rejection(problem, lines, given)]
    return [_check_exponential_bounded_search(problem, lines, given)]


def _check_exponential_parity_rejection(
    problem: Problem,
    lines: tuple[str, ...],
    given: str,
) -> CertificationCheck:
    match = re.search(rf"({_INT_RE})\^x\+({_INT_RE})\^y=({_INT_RE}) with x,y>=({_INT_RE})", given)
    if match is None:
        return _unknown(
            "nt_exponential_parity",
            "exponential_diophantine",
            "could not parse exponential parity certificate",
        )
    base_x, base_y, target, lower = (_parse_int(group) for group in match.groups())
    modulus = _line_int_after_prefix(lines, "choose_modulus:")
    claimed_rhs = _field_int(_first_line_containing(lines, "right_side=") or "", "right_side")
    reject_seen = _first_prefixed(lines, "reject:") is not None or problem.answer.strip().lower() == "no solution"
    left_even = base_x % 2 == 0 and base_y % 2 == 0 and lower >= 1
    ok = (
        modulus == 2
        and left_even
        and target % 2 == 1
        and claimed_rhs == target
        and reject_seen
        and problem.answer.strip().lower() == "no solution"
    )
    return (
        _verified(
            "nt_exponential_parity",
            "exponential_diophantine",
            f"{base_x}^x+{base_y}^y is even for x,y>={lower}, but target {target} is odd",
        )
        if ok
        else _refuted(
            "nt_exponential_parity",
            "exponential_diophantine",
            "exponential parity rejection failed recomputation",
            (
                f"bases=({base_x},{base_y})",
                f"lower={lower}",
                f"modulus={modulus}",
                f"target={target}",
                f"claimed_rhs={claimed_rhs}",
                f"answer={problem.answer!r}",
            ),
        )
    )


def _check_exponential_bounded_search(
    problem: Problem,
    lines: tuple[str, ...],
    given: str,
) -> CertificationCheck:
    match = re.search(rf"({_INT_RE})\^x\+({_INT_RE})\^y=({_INT_RE}) with x,y>=({_INT_RE})", given)
    if match is None:
        return _unknown(
            "nt_exponential_bounded_search",
            "exponential_diophantine",
            "could not parse bounded exponential certificate",
        )
    base_x, base_y, target, lower = (_parse_int(group) for group in match.groups())
    bound_line = _first_prefixed(lines, "bound:")
    case_line = _first_line_containing(lines, "solution_candidates=")
    if bound_line is None or case_line is None:
        return _unknown(
            "nt_exponential_bounded_search",
            "exponential_diophantine",
            "bounded exponential certificate is missing bounds or candidate list",
        )
    bound_match = re.search(rf"{_INT_RE}<=x<=({_INT_RE}),\s*{_INT_RE}<=y<=({_INT_RE})", bound_line)
    if bound_match is None:
        return _unknown(
            "nt_exponential_bounded_search",
            "exponential_diophantine",
            "could not parse exponent bounds",
        )
    max_x, max_y = (_parse_int(group) for group in bound_match.groups())
    claimed_candidates = _parse_tuple_pair_list_after(case_line, "solution_candidates=")
    # The answer channel is a clean single pair "(x, y)" (no Python list repr); the
    # candidate ledger line keeps the list form the recompute below compares against.
    answer_candidates = _parse_tuple_pair_list(problem.answer)
    if answer_candidates is None:
        single = _answer_pair(problem.answer)
        answer_candidates = [single] if single is not None else None
    if claimed_candidates is None or answer_candidates is None:
        return _unknown(
            "nt_exponential_bounded_search",
            "exponential_diophantine",
            "could not parse exponential candidate list",
        )
    expected_max_x = _max_exponent_leq(base_x, target - pow(base_y, lower))
    expected_max_y = _max_exponent_leq(base_y, target - pow(base_x, lower))
    expected_candidates = [
        (x, y)
        for x in range(lower, expected_max_x + 1)
        for y in range(lower, expected_max_y + 1)
        if pow(base_x, x) + pow(base_y, y) == target
    ]
    ok = (
        base_x > 1
        and base_y > 1
        and lower >= 0
        and max_x == expected_max_x
        and max_y == expected_max_y
        and claimed_candidates == expected_candidates
        and answer_candidates == expected_candidates
    )
    return (
        _verified(
            "nt_exponential_bounded_search",
            "exponential_diophantine",
            f"bounded exponential search recomputes candidates {expected_candidates}",
            (f"bounds=({expected_max_x},{expected_max_y})",),
        )
        if ok
        else _refuted(
            "nt_exponential_bounded_search",
            "exponential_diophantine",
            "bounded exponential certificate failed recomputation",
            (
                f"bases=({base_x},{base_y})",
                f"target={target}",
                f"claimed_bounds=({max_x},{max_y})",
                f"expected_bounds=({expected_max_x},{expected_max_y})",
                f"claimed_candidates={claimed_candidates}",
                f"expected_candidates={expected_candidates}",
                f"answer={problem.answer!r}",
            ),
        )
    )


def _bounded_integer_solution_checks(problem: Problem, lines: tuple[str, ...]) -> list[CertificationCheck]:
    if problem.problem_type == "factor_pair_bound":
        return [_check_factor_pair_bound(problem, lines)]
    if problem.problem_type == "pell_first_solution":
        return [_check_pell_first_solution(problem, lines)]
    if problem.problem_type in {"sum_two_squares_representation", "construct"}:
        check = _check_sum_two_squares_witness(problem, lines)
        return [check] if check is not None else []
    if problem.problem_type == "exponential_diophantine_bound":
        return [_check_exponential_pair_bound(problem, lines)]
    return []


def _check_factor_pair_bound(problem: Problem, lines: tuple[str, ...]) -> CertificationCheck:
    given = _first_line(lines, "given:")
    if given is None:
        return _unknown("nt_factor_pair_bound", "bounded_integer_search", "missing product line")
    match = re.search(rf"xy=({_INT_RE})", given)
    if match is None:
        return _unknown("nt_factor_pair_bound", "bounded_integer_search", "could not parse product")
    product = _parse_int(match.group(1))
    answer_values = _ints(problem.answer)
    if len(answer_values) % 2:
        return _unknown("nt_factor_pair_bound", "bounded_integer_search", "answer has an odd number of pair entries")
    claimed = list(zip(answer_values[0::2], answer_values[1::2]))
    expected = [(x, product // x) for x in range(1, math.isqrt(product) + 1) if product % x == 0]
    ok = product > 0 and claimed == expected and all(x <= y and x * y == product for x, y in claimed)
    return (
        _verified("nt_factor_pair_bound", "bounded_integer_search", f"bounded divisor search finds {expected}")
        if ok
        else _refuted(
            "nt_factor_pair_bound",
            "bounded_integer_search",
            "factor-pair bound failed recomputation",
            (f"product={product}", f"claimed={claimed}", f"expected={expected}"),
        )
    )


def _check_pell_first_solution(problem: Problem, lines: tuple[str, ...]) -> CertificationCheck:
    given = _first_line(lines, "given:")
    construct = _first_line(lines, "construct:") or _first_line_containing(lines, "candidate=")
    if given is None or construct is None:
        return _unknown("nt_pell_first_solution", "pell_minimal_search", "missing Pell equation or candidate")
    given_match = re.search(rf"x\^2-({_INT_RE})y\^2=1 with x,y>0", given)
    construct_match = re.search(rf"candidate=\(({_INT_RE}),\s*({_INT_RE})\)", construct)
    if given_match is None or construct_match is None:
        return _unknown("nt_pell_first_solution", "pell_minimal_search", "could not parse Pell candidate")
    d = _parse_int(given_match.group(1))
    x, y = (_parse_int(group) for group in construct_match.groups())
    smaller_has_solution = any(_is_square(1 + d * yy * yy) for yy in range(1, y))
    ok = (
        d > 0
        and not _is_square(d)
        and x > 0
        and y > 0
        and x * x - d * y * y == 1
        and not smaller_has_solution
        and _answer_pair(problem.answer) == (x, y)
    )
    return (
        _verified(
            "nt_pell_first_solution",
            "pell_minimal_search",
            f"({x}, {y}) is the first positive Pell solution for D={d}",
        )
        if ok
        else _refuted(
            "nt_pell_first_solution",
            "pell_minimal_search",
            "Pell first-solution certificate failed bounded recomputation",
            (f"D={d}", f"candidate=({x},{y})", f"smaller_has_solution={smaller_has_solution}"),
        )
    )


def _check_sum_two_squares_witness(problem: Problem, lines: tuple[str, ...]) -> CertificationCheck | None:
    if "no" in problem.answer.lower():
        return None
    given = _first_line(lines, "given:")
    construct = _first_line(lines, "construct:") or _first_line(lines, "case:") or _first_line_containing(lines, "case: x=")
    if given is None or construct is None:
        return None
    n = _field_int(given, "n")
    if n is None:
        match = re.search(rf"x\^2\+y\^2=({_INT_RE})", given)
        n = _parse_int(match.group(1)) if match is not None else None
    x = _field_int(construct, "x")
    y = _field_int(construct, "y")
    if n is None or x is None or y is None:
        return _unknown("nt_sum_two_squares_witness", "sum_two_squares_witness", "could not parse n, x, or y")
    answer = _answer_pair(problem.answer)
    ok = n >= 0 and x >= 0 and y >= 0 and x * x + y * y == n and answer == (x, y)
    return (
        _verified(
            "nt_sum_two_squares_witness",
            "sum_two_squares_witness",
            f"{x}^2+{y}^2={n}",
        )
        if ok
        else _refuted(
            "nt_sum_two_squares_witness",
            "sum_two_squares_witness",
            "sum-of-two-squares witness failed recomputation",
            (f"n={n}", f"x={x}", f"y={y}", f"answer={problem.answer!r}"),
        )
    )


def _check_exponential_pair_bound(problem: Problem, lines: tuple[str, ...]) -> CertificationCheck:
    given = _first_line(lines, "given:")
    bound_line = _first_prefixed(lines, "bound:") or _first_line_matching(lines, rf"{_INT_RE}<=x<={_INT_RE},\s*{_INT_RE}<=y<={_INT_RE}")
    if given is None or bound_line is None:
        return _unknown("nt_exponential_pair_bound", "exponential_diophantine", "missing exponential equation or bounds")
    match = re.search(rf"({_INT_RE})\^x\+({_INT_RE})\^y=({_INT_RE}) with x,y>=({_INT_RE})", given)
    bound_match = re.search(rf"{_INT_RE}<=x<=({_INT_RE}),\s*{_INT_RE}<=y<=({_INT_RE})", bound_line)
    if match is None or bound_match is None:
        return _unknown("nt_exponential_pair_bound", "exponential_diophantine", "could not parse exponential certificate")
    base_x, base_y, target, lower = (_parse_int(group) for group in match.groups())
    max_x, max_y = (_parse_int(group) for group in bound_match.groups())
    answer = _answer_pair(problem.answer)
    expected_max_x = _max_exponent_leq(base_x, target - pow(base_y, lower))
    expected_max_y = _max_exponent_leq(base_y, target - pow(base_x, lower))
    expected = [
        (x, y)
        for x in range(lower, expected_max_x + 1)
        for y in range(lower, expected_max_y + 1)
        if pow(base_x, x) + pow(base_y, y) == target
    ]
    ok = (
        max_x == expected_max_x
        and max_y == expected_max_y
        and answer is not None
        and expected == [answer]
    )
    return (
        _verified(
            "nt_exponential_pair_bound",
            "exponential_diophantine",
            f"bounded exponential search has unique solution {expected}",
        )
        if ok
        else _refuted(
            "nt_exponential_pair_bound",
            "exponential_diophantine",
            "exponential pair-bound certificate failed recomputation",
            (f"expected={expected}", f"answer={problem.answer!r}"),
        )
    )


def _recognition_choice_checks(problem: Problem, lines: tuple[str, ...]) -> list[CertificationCheck]:
    if problem.problem_type not in {"choose_crt", "choose_valuation", "choose_residue"}:
        return []
    given = _first_line(lines, "given:")
    # The recognition leaf carries the route-selecting invariant; it may sit on a
    # prove_leaf: or a canonical check: line (16.18 sampled rewrite emits check:).
    leaf = _first_line_containing(lines, "nt_theorem_choice")
    if given is None or leaf is None:
        return []
    if problem.problem_type == "choose_crt":
        return [_check_crt_theorem_choice(problem, given, leaf)]
    if problem.problem_type == "choose_valuation":
        return [_check_valuation_theorem_choice(problem, given, leaf)]
    return [_check_residue_theorem_choice(problem, given, leaf)]


def _check_crt_theorem_choice(problem: Problem, given: str, leaf: str) -> CertificationCheck:
    graph = _parse_crt_graph(given)
    if graph is None or len(graph) != 2:
        return _unknown("nt_theorem_choice", "theorem_precondition_choice", "could not parse CRT choice givens")
    (a, m1), (b, m2) = graph
    gcd = math.gcd(m1, m2)
    residue_gap = b - a
    selected = _field_text(leaf, "choice") or _field_text(leaf, "selected")
    rejected = _field_text(leaf, "rejected")
    ok = (
        m1 > 1
        and m2 > 1
        and selected == "crt"
        and rejected == "euler"
        and _field_int(leaf, "gcd") == gcd
        and _field_int(leaf, "residue_gap") == residue_gap
        and problem.answer == "non-coprime CRT compatibility"
    )
    return (
        _verified("nt_theorem_choice", "theorem_precondition_choice", "CRT givens trigger the non-coprime CRT gate")
        if ok
        else _refuted(
            "nt_theorem_choice",
            "theorem_precondition_choice",
            "CRT theorem-choice leaf failed recomputation",
            (f"gcd={gcd}", f"residue_gap={residue_gap}", f"answer={problem.answer!r}"),
        )
    )


def _check_valuation_theorem_choice(problem: Problem, given: str, leaf: str) -> CertificationCheck:
    prime = _field_int(given, "prime")
    base = _field_int(given, "base")
    exponent = _field_int(given, "exponent")
    selected = _field_text(leaf, "choice") or _field_text(leaf, "selected")
    rejected = _field_text(leaf, "rejected")
    ok = (
        prime == 2
        and base is not None
        and exponent is not None
        and base % 2 == 1
        and exponent > 0
        and exponent % 2 == 0
        and selected == "p2_lte"
        and rejected == "crt"
        and _field_int(leaf, "base") == base
        and _field_int(leaf, "exponent") == exponent
        and problem.answer == "p=2 LTE branch"
    )
    return (
        _verified("nt_theorem_choice", "theorem_precondition_choice", "valuation givens trigger the p=2 LTE gate")
        if ok
        else _refuted(
            "nt_theorem_choice",
            "theorem_precondition_choice",
            "valuation theorem-choice leaf failed recomputation",
            (f"prime={prime}", f"base={base}", f"exponent={exponent}", f"answer={problem.answer!r}"),
        )
    )


def _check_residue_theorem_choice(problem: Problem, given: str, leaf: str) -> CertificationCheck:
    target = _field_int(given, "target")
    modulus = _field_int(given, "modulus")
    residues = _field_int_set(leaf, "residues")
    selected = _field_text(leaf, "choice") or _field_text(leaf, "selected")
    rejected = _field_text(leaf, "rejected")
    expected = sorted({(value * value) % modulus for value in range(modulus)}) if modulus and modulus > 1 else None
    ok = (
        target is not None
        and modulus is not None
        and expected is not None
        and residues == expected
        and target % modulus not in expected
        and selected == "residue_table"
        and rejected == "vieta"
        and problem.answer == "square residue table"
    )
    return (
        _verified("nt_theorem_choice", "theorem_precondition_choice", "quadratic congruence givens trigger residue table")
        if ok
        else _refuted(
            "nt_theorem_choice",
            "theorem_precondition_choice",
            "residue theorem-choice leaf failed recomputation",
            (f"target={target}", f"modulus={modulus}", f"residues={residues}", f"expected={expected}"),
        )
    )
def _contradiction_checks(lines: tuple[str, ...]) -> list[CertificationCheck]:
    checks: list[CertificationCheck] = []
    for line in lines:
        if "expected_refutation=quadratic_residue" in line:
            checks.append(_check_quadratic_residue_contradiction(lines, line))
        elif "expected_solution=quadratic_residue" in line:
            checks.append(_check_quadratic_residue_solvable(lines, line))
    return checks


def _check_quadratic_residue_contradiction(
    lines: tuple[str, ...],
    line: str,
) -> CertificationCheck:
    mode = _field_text(line, "mode")
    if mode != "assumption_to_contradiction":
        return _refuted(
            "nt_quadratic_residue_contradiction",
            "contradiction_certificate",
            "expected quadratic-residue refutation must declare mode=assumption_to_contradiction",
            (f"mode={mode!r}",),
        )

    modulus = _field_int(line, "modulus")
    target = _field_int(line, "target")
    claimed_residues = _field_int_set(line, "residues")
    if modulus is None or target is None or claimed_residues is None:
        return _refuted(
            "nt_quadratic_residue_contradiction",
            "contradiction_certificate",
            "quadratic-residue contradiction certificate is missing modulus, target, or residues",
        )
    if modulus <= 1:
        return _refuted(
            "nt_quadratic_residue_contradiction",
            "contradiction_certificate",
            "quadratic-residue contradiction modulus must be greater than 1",
        )

    expected_residues = sorted({(value * value) % modulus for value in range(modulus)})
    target_residue = target % modulus
    ok = claimed_residues == expected_residues and target_residue not in expected_residues
    return (
        _verified(
            "nt_quadratic_residue_contradiction",
            "contradiction_certificate",
            (
                f"assumption x^2 == {target} mod {modulus} is refuted "
                "by complete square-residue table"
            ),
            (
                *_certified_leaf_details(
                    _matching_lemma_leaf(lines, ("square-residue", "refuted"))
                    or _matching_lemma_leaf(lines, ("quadratic", "residue"))
                ),
                f"target_residue={target_residue}",
                f"residues={expected_residues}",
            ),
        )
        if ok
        else _refuted(
            "nt_quadratic_residue_contradiction",
            "contradiction_certificate",
            f"claimed residues {claimed_residues} modulo {modulus}; recomputed {expected_residues}",
            (f"target_residue={target_residue}",),
        )
    )


def _check_quadratic_residue_solvable(
    lines: tuple[str, ...],
    line: str,
) -> CertificationCheck:
    """Sibling of ``_check_quadratic_residue_contradiction`` for the DECIDE
    task's solvable branch (19.7 answer-collapse fix, 2026-07-23): a genuine
    solvable instance is drawn ~half the time, so this independently
    recomputes BOTH that ``target`` really is a quadratic residue mod
    ``modulus`` AND that the emitted witness ``root`` actually satisfies
    ``root^2 ≡ target (mod modulus)`` — a bogus witness or a coordinated wrong
    verdict refutes."""

    mode = _field_text(line, "mode")
    if mode != "residue_witness":
        return _refuted(
            "nt_quadratic_residue_solvable",
            "solvability_certificate",
            "expected quadratic-residue solvability must declare mode=residue_witness",
            (f"mode={mode!r}",),
        )

    modulus = _field_int(line, "modulus")
    target = _field_int(line, "target")
    claimed_residues = _field_int_set(line, "residues")
    root = _field_int(line, "root")
    if modulus is None or target is None or claimed_residues is None or root is None:
        return _refuted(
            "nt_quadratic_residue_solvable",
            "solvability_certificate",
            "quadratic-residue solvability certificate is missing modulus, target, residues, or root",
        )
    if modulus <= 1:
        return _refuted(
            "nt_quadratic_residue_solvable",
            "solvability_certificate",
            "quadratic-residue solvability modulus must be greater than 1",
        )

    expected_residues = sorted({(value * value) % modulus for value in range(modulus)})
    target_residue = target % modulus
    root_residue = (root * root) % modulus
    ok = (
        claimed_residues == expected_residues
        and target_residue in expected_residues
        and root_residue == target_residue
    )
    return (
        _verified(
            "nt_quadratic_residue_solvable",
            "solvability_certificate",
            (
                f"x^2 == {target} mod {modulus} is solvable: witness x={root} "
                "recomputed against the complete square-residue table"
            ),
            (
                *_certified_leaf_details(_matching_lemma_leaf(lines, ("witness", "verified"))),
                f"target_residue={target_residue}",
                f"residues={expected_residues}",
                f"root={root}",
                f"root_residue={root_residue}",
            ),
        )
        if ok
        else _refuted(
            "nt_quadratic_residue_solvable",
            "solvability_certificate",
            (
                f"claimed residues {claimed_residues} modulo {modulus} do not match recomputed "
                f"{expected_residues}, or witness root {root} fails root^2={root_residue} "
                f"!= target_residue={target_residue}"
            ),
            (f"target_residue={target_residue}", f"root_residue={root_residue}"),
        )
    )


# Accepted verdict answers for descent-impossibility lanes (25.13 coprime_descent,
# 26.9 even_descent). The canonical symbolic form "∄ ℤ⁺ solution" replaced the old
# 4-word English constant (prose-gate). Both are accepted so a checkpoint/dataset
# generated with the legacy string still certifies; new data uses the symbolic form.
_DESCENT_NO_SOLUTION_VERDICTS = frozenset(
    {"∄ ℤ⁺ solution", "no positive integer solutions"}
)


def _descent_checks(problem: Problem, lines: tuple[str, ...]) -> list[CertificationCheck]:
    checks: list[CertificationCheck] = []
    for line in lines:
        if not line.startswith("descent_step:"):
            continue
        if "measure_before=" not in line and "measure_after=" not in line:
            continue
        checks.append(_check_descent_measure_decrease(line))
    # Stage 23.7: the answer carries the smaller descended object y'=minimal//prime
    # (the substage's stated deliverable), recomputed and pinned here.
    given = _first_line(lines, "given:") or ""
    if "assume minimal y=" in given:
        checks.append(_check_descent_smaller_object(problem, lines, given))
    if checks or problem.problem_type not in {"even_descent", "coprime_descent"}:
        return checks

    given = _first_line(lines, "given:") or ""
    descent = "\n".join(line for line in lines if line.startswith("descent_step:"))
    if problem.problem_type == "even_descent":
        match = re.search(r"x\^2=([2-9]\d*)y\^2", given)
        coefficient = int(match.group(1)) if match else None
        ok = (
            coefficient == 2
            and "x=2z forces y even" in descent
            and problem.answer in _DESCENT_NO_SOLUTION_VERDICTS
        )
        message = "parity descent for x^2=2y^2 forces a smaller positive solution"
    else:
        match = re.search(r"x\^2=([2-9]\d*)y\^2", given)
        coefficient = int(match.group(1)) if match else None
        ok = (
            coefficient is not None
            and _is_prime(coefficient)
            and f"{coefficient}|x" in descent
            and f"{coefficient}|y" in descent
            and "gcd(x,y)=1" in given
            and problem.answer in _DESCENT_NO_SOLUTION_VERDICTS
        )
        message = "prime divisibility descent contradicts the primitive gcd premise"
    checks.append(
        _verified("nt_symbolic_descent", "descent", message)
        if ok
        else _refuted("nt_symbolic_descent", "descent", "symbolic descent certificate is incomplete")
    )
    return checks


def _fermat_obstruction_prime(n: int) -> int | None:
    """Smallest prime p == 3 (mod 4) dividing n to an ODD power (or None).

    Fermat's two-square theorem: n is a sum of two squares iff every prime
    == 3 (mod 4) in its factorization appears to an even power. Such a prime is
    the canonical obstruction witness.
    """
    if n <= 0:
        return None
    m = n
    witness: int | None = None
    d = 2
    while d * d <= m:
        if m % d == 0:
            exp = 0
            while m % d == 0:
                m //= d
                exp += 1
            if d % 4 == 3 and exp % 2 == 1 and witness is None:
                witness = d
        d += 1 if d == 2 else 2
    if m > 1 and m % 4 == 3:  # leftover prime factor to power 1 (odd)
        if witness is None or m < witness:
            witness = m if witness is None else min(witness, m)
    return witness


def _sum_two_squares_obstruction_witness_checks(
    problem: Problem, lines: tuple[str, ...]
) -> list[CertificationCheck]:
    """Stage 23.10: recompute and pin the obstruction witness.

    Two witness kinds, both parsed from a ``reject:`` line unique to the stage's
    new traces (so the shared stage-16.15 base and its oracle pins are
    untouched): the blocking Fermat prime and the forbidden residue.
    """
    checks: list[CertificationCheck] = []
    for line in lines:
        if line.startswith("reject: fermat_prime="):
            match = re.search(
                rf"fermat_prime=({_INT_RE}) exponent=({_INT_RE}) in n=({_INT_RE})", line
            )
            if match is None:
                checks.append(_unknown("nt_two_square_fermat_witness", "sum_two_squares_obstruction", "could not parse Fermat obstruction witness"))
                continue
            prime, exponent, n = (_parse_int(g) for g in match.groups())
            expected = _fermat_obstruction_prime(n)
            answer = _answer_int(problem.answer)
            ok = (
                _is_prime(prime)
                and prime % 4 == 3
                and exponent > 0
                and exponent % 2 == 1
                and n % (prime**exponent) == 0
                and n % (prime ** (exponent + 1)) != 0
                and expected == prime
                and answer == prime
            )
            checks.append(
                _verified(
                    "nt_two_square_fermat_witness",
                    "sum_two_squares_obstruction",
                    f"blocking prime {prime} == 3 mod 4 to odd power {exponent} in {n}",
                )
                if ok
                else _refuted(
                    "nt_two_square_fermat_witness",
                    "sum_two_squares_obstruction",
                    "Fermat obstruction witness failed exact recomputation",
                    (f"prime={prime}", f"exponent={exponent}", f"n={n}", f"expected={expected}", f"answer={problem.answer!r}"),
                )
            )
        elif line.startswith("reject: forbidden_residue="):
            match = re.search(
                rf"forbidden_residue=({_INT_RE}) mod ({_INT_RE})", line
            )
            if match is None:
                checks.append(_unknown("nt_two_square_residue_witness", "sum_two_squares_obstruction", "could not parse forbidden-residue witness"))
                continue
            residue, modulus = (_parse_int(g) for g in match.groups())
            if modulus <= 1:
                checks.append(_refuted("nt_two_square_residue_witness", "sum_two_squares_obstruction", "residue modulus must exceed 1"))
                continue
            square_sums = {(a * a + b * b) % modulus for a in range(modulus) for b in range(modulus)}
            answer = _answer_int(problem.answer)
            ok = 0 <= residue < modulus and residue not in square_sums and answer == residue
            checks.append(
                _verified(
                    "nt_two_square_residue_witness",
                    "sum_two_squares_obstruction",
                    f"residue {residue} absent from pairwise square sums modulo {modulus}",
                )
                if ok
                else _refuted(
                    "nt_two_square_residue_witness",
                    "sum_two_squares_obstruction",
                    "forbidden-residue witness failed exact recomputation",
                    (f"residue={residue}", f"modulus={modulus}", f"square_sums={sorted(square_sums)}", f"answer={problem.answer!r}"),
                )
            )
    return checks


def _check_descent_smaller_object(
    problem: Problem, lines: tuple[str, ...], given: str
) -> CertificationCheck:
    """Recompute the descended smaller object y'=minimal//prime (stage 23.7).

    The infinite-descent step divides both variables by the descent factor
    (2 for even_descent, the multiplier prime otherwise), producing a strictly
    smaller positive solution. The answer channel carries that smaller object.
    """
    prime_match = re.search(r"x\^2=([2-9]\d*)y\^2", given)
    minimal_match = re.search(rf"assume minimal y=({_INT_RE})", given)
    if prime_match is None or minimal_match is None:
        return _unknown(
            "nt_descent_smaller_object",
            "descent_smaller_object",
            "could not parse descent multiplier or assumed-minimal size",
        )
    prime = int(prime_match.group(1))
    minimal = _parse_int(minimal_match.group(1))
    measure_after = None
    for line in lines:
        if line.startswith("descent_step:") and "measure_after=" in line:
            measure_after = _field_int(line, "measure_after")
    expected = minimal // prime if prime else None
    answer = _answer_int(problem.answer)
    ok = (
        prime > 1
        and minimal % prime == 0
        and expected is not None
        and 0 < expected < minimal
        and measure_after == expected
        and answer == expected
    )
    return (
        _verified(
            "nt_descent_smaller_object",
            "descent_smaller_object",
            f"descent maps minimal y={minimal} to smaller y'={expected} (divide by {prime})",
        )
        if ok
        else _refuted(
            "nt_descent_smaller_object",
            "descent_smaller_object",
            "descended smaller object failed exact recomputation",
            (
                f"prime={prime}",
                f"minimal={minimal}",
                f"expected={expected}",
                f"measure_after={measure_after}",
                f"answer={problem.answer!r}",
            ),
        )
    )


def _check_descent_measure_decrease(line: str) -> CertificationCheck:
    before = _field_int(line, "measure_before")
    after = _field_int(line, "measure_after")
    if before is None or after is None:
        return _refuted(
            "nt_descent_measure_decrease",
            "descent_measure",
            "descent certificate is missing integer measure_before or measure_after",
        )
    ok = before >= 0 and after >= 0 and after < before
    return (
        _verified(
            "nt_descent_measure_decrease",
            "descent_measure",
            f"descent measure decreases from {before} to {after}",
        )
        if ok
        else _refuted(
            "nt_descent_measure_decrease",
            "descent_measure",
            "descent measure must be nonnegative before and after, with strict decrease",
            (f"measure_before={before}", f"measure_after={after}"),
        )
    )


def _euclid_witness_checks(lines: tuple[str, ...]) -> list[CertificationCheck]:
    """Exact Euclid infinitude witness (TRACES.md Appendix A.8, stage 25.14).

    Recomputes N = p1*...*pk + 1, primality of every listed prime, and the
    remainder-1 obligations. The conclusion ("some prime outside the list
    divides N") is trace content; the certified part is the witness arithmetic.
    """

    checks: list[CertificationCheck] = []
    for line in lines:
        if not line.startswith("check: euclid_witness"):
            continue
        primes = _field_int_set(line, "primes")
        witness = _field_int(line, "N")
        remainders = _field_int_set(line, "remainders")
        errors: list[str] = []
        if not primes or witness is None or remainders is None:
            errors.append(
                f"euclid_witness requires primes={{...}}, N= and remainders={{...}}: {line}"
            )
        else:
            if len(set(primes)) != len(primes):
                errors.append(f"prime list must be distinct: {primes}")
            composite = [p for p in primes if not _is_prime(p)]
            if composite:
                errors.append(f"listed values {composite} are not prime")
            product = 1
            for p in primes:
                product *= p
            if product + 1 != witness:
                errors.append(f"product of primes + 1 = {product + 1} != N = {witness}")
            bad_remainders = [p for p in primes if witness % p != 1]
            if bad_remainders:
                errors.append(f"N does not leave remainder 1 by {bad_remainders}")
            if len(remainders) != len(primes) or any(r != 1 for r in remainders):
                errors.append(f"remainders must be one 1 per listed prime: {remainders}")
            construct = _first_line_containing(lines, "+1=")
            if construct is not None and construct.startswith("construct:"):
                match = re.search(rf"\+1=({_INT_RE})\s*$", construct)
                if match is not None and _parse_int(match.group(1)) != witness:
                    errors.append(
                        f"construct line total {match.group(1)} disagrees with N={witness}"
                    )
        if errors:
            checks.append(
                _refuted(
                    "nt_euclid_witness",
                    "euclid_witness",
                    "Euclid witness certificate failed exact recomputation",
                    tuple(errors),
                )
            )
            continue
        details = [f"primes={primes}", f"N={witness}"]
        leaf = re.search(r"prove_leaf:\s+([A-Z][A-Za-z0-9_]*)\s+euclid_witness\b", "\n".join(lines))
        if leaf is not None:
            details.append(f"certifies_leaf={leaf.group(1)}")
        checks.append(
            _verified(
                "nt_euclid_witness",
                "euclid_witness",
                f"Euclid witness N={witness} recomputed from the prime list",
                tuple(details),
            )
        )
    return checks


def _squarefree_descent_checks(problem: Problem, lines: tuple[str, ...]) -> list[CertificationCheck]:
    if problem.problem_type not in {
        "squarefree_descent",
        "coprime_squarefree_descent",
        "square_multiplier_reject",
        "zero_measure_reject",
    }:
        return []
    given = _first_line(lines, "given:")
    if given is None:
        return []
    # Stage 23.7 reuses problem_type "squarefree_descent" but with the descended-
    # smaller-object design ("assume minimal y=…", answer = y/prime); that lane is
    # certified by _check_descent_smaller_object, not this no-solution schema.
    if "assume minimal y=" in given:
        return []
    match = re.search(rf"x\^2=({_INT_RE})y\^2", given)
    if match is None:
        return [_unknown("nt_squarefree_descent", "squarefree_descent", "could not parse x^2=p*y^2")]
    prime = _parse_int(match.group(1))
    if problem.problem_type == "square_multiplier_reject":
        root = math.isqrt(prime)
        ok = (
            root * root == prime
            and any("squarefree(" in line and "false" in line for line in lines)
            and any(f"x={root}y" in line for line in lines)
            and problem.answer == "descent invalid"
        )
        return [
            _verified(
                "nt_square_multiplier_reject",
                "squarefree_descent",
                f"square multiplier {prime} has witness family x={root}y",
            )
            if ok
            else _refuted(
                "nt_square_multiplier_reject",
                "squarefree_descent",
                "square-multiplier rejection certificate failed recomputation",
                (f"multiplier={prime}", f"root={root}", f"answer={problem.answer!r}"),
            )
        ]
    if problem.problem_type == "zero_measure_reject":
        ok = (
            _is_prime(prime)
            and "x=y=0 allowed" in given
            and any("(x,y)=(0,0)" in line for line in lines)
            and any("measure=0" in line for line in lines)
            and problem.answer == "positive precondition missing"
        )
        return [
            _verified(
                "nt_zero_measure_reject",
                "squarefree_descent",
                "zero witness blocks positive-minimality descent",
            )
            if ok
            else _refuted(
                "nt_zero_measure_reject",
                "squarefree_descent",
                "zero-measure rejection certificate failed recomputation",
                (f"multiplier={prime}", f"answer={problem.answer!r}"),
            )
        ]
    if problem.problem_type == "coprime_squarefree_descent":
        ok = (
            _is_prime(prime)
            and "gcd(x,y)=1" in given
            and any(f"{prime}|x^2 -> {prime}|x" in line for line in lines)
            and any(f"{prime}|y contradicts gcd(x,y)=1" in line for line in lines)
            and problem.answer == "no primitive solutions"
        )
        return [
            _verified(
                "nt_squarefree_descent",
                "squarefree_descent",
                f"prime {prime} contradicts primitive coprime solution",
            )
            if ok
            else _refuted(
                "nt_squarefree_descent",
                "squarefree_descent",
                "coprime squarefree descent certificate failed recomputation",
                (f"prime={prime}", f"answer={problem.answer!r}"),
            )
        ]
    # squarefree_descent (minimal-solution infinite descent). The measure is the
    # symbolic sum x+y, which divides by exactly `prime` each descent step:
    # z+w = (x+y)/prime < x+y for a prime >= 2. There is no concrete (x,y) in a
    # no-solution proof, so an INTEGER measure_before/after would be fabricated
    # (the 2026-07-19 audit found exactly that). The honest certificate recomputes
    # the descent STRUCTURE from the actual prime: p|x -> x=pz, y^2=p z^2, p|y,
    # and the exhibited smaller pair (z,w)=(x/p,y/p) with strict-decrease factor p.
    descent = "\n".join(lines)
    errors: list[str] = []
    if not _is_prime(prime):
        errors.append(f"multiplier {prime} is not prime; descent argument does not apply")
    if f"{prime}|x^2 -> {prime}|x -> x={prime}z" not in descent:
        errors.append("descent does not derive p|x and x=pz from p|x^2")
    if f"y^2 = {prime} z^2" not in descent:
        errors.append("descent does not rewrite the equation to y^2 = p z^2")
    if f"{prime}|y^2 -> {prime}|y" not in descent:
        errors.append("descent does not derive p|y from p|y^2")
    if f"(z,w)=(x/{prime},y/{prime})" not in descent:
        errors.append("descent does not exhibit the smaller pair (z,w)=(x/p,y/p)")
    if f"(x+y)/{prime} < x+y" not in descent:
        errors.append("descent does not show the measure x+y strictly decreases by factor p")
    if problem.answer != "no positive solutions":
        errors.append(f"answer {problem.answer!r} is not the descent conclusion")
    if errors:
        return [
            _refuted(
                "nt_squarefree_descent",
                "squarefree_descent",
                "squarefree descent certificate failed recomputation",
                tuple([f"prime={prime}", *errors]),
            )
        ]
    return [
        _verified(
            "nt_squarefree_descent",
            "squarefree_descent",
            f"prime {prime} forces a strict descent (measure x+y -> (x+y)/{prime}) in x^2={prime}y^2",
        )
    ]


def _prime_square_descent_checks(problem: Problem, lines: tuple[str, ...]) -> list[CertificationCheck]:
    if problem.problem_type != "residue_then_descent":
        return []

    given = _first_line(lines, "given:")
    if given is None:
        return [
            _refuted(
                "nt_prime_square_descent",
                "prime_square_descent",
                "prime-square descent certificate is missing the equation line",
            )
        ]
    match = re.search(rf"positive integers x,y satisfy x\^2=({_INT_RE})y\^2", given)
    if match is None:
        return [
            _refuted(
                "nt_prime_square_descent",
                "prime_square_descent",
                "prime-square descent certificate could not parse x^2=p*y^2",
            )
        ]
    prime = _parse_int(match.group(1))

    required_lines = (
        f"lemma: L1 prime_divides_square -> {prime}|x",
        f"lemma: L2 substituting x={prime}z forces {prime}|y",
        "depends_on: L2 <- {L1}",
        "verified_by: L1 <- nt_prime_square_descent",
        "verified_by: L2 <- nt_prime_square_descent",
        "assemble: target <- {L1,L2}",
        f"check: infinite_descent scale_factor={prime}; deps={{L1,L2}}",
    )
    missing = tuple(line for line in required_lines if line not in lines)
    errors: list[str] = []
    if not _is_prime(prime):
        errors.append(f"scale factor {prime} is not prime")
    if prime <= 1:
        errors.append(f"scale factor {prime} must be greater than 1")
    if missing:
        errors.append(f"missing required descent trace lines: {missing}")
    if problem.answer.strip() != "no positive-integer solutions":
        errors.append(f"answer={problem.answer!r}, expected no positive-integer solutions")

    if errors:
        return [
            _refuted(
                "nt_prime_square_descent",
                "prime_square_descent",
                "prime-square infinite descent schema failed exact checks",
                tuple(errors),
            )
        ]
    return [
        _verified(
            "nt_prime_square_descent",
            "prime_square_descent",
            f"verified prime-square descent schema for x^2={prime}y^2",
            ("certifies_leaf=L1", "certifies_leaf=L2"),
        )
    ]


def _vieta_checks(problem: Problem, lines: tuple[str, ...]) -> list[CertificationCheck]:
    if problem.problem_type not in {
        "second_root_descent",
        "second_root_jump",
        "minimality_contradiction",
        "positive_gate",
        "integrality_gate",
    }:
        return []
    given = _first_line(lines, "given:")
    jump = _first_line(lines, "jump:")
    if given is None:
        return []
    if problem.problem_type in {"positive_gate", "integrality_gate"} and jump is None:
        return []
    if problem.problem_type == "positive_gate":
        match = re.search(
            rf"sum=({_INT_RE}), product=({_INT_RE})", given
        )
        jump_match = re.search(rf"t'=({_INT_RE})-({_INT_RE})=({_INT_RE})", jump)
        if match is None or jump_match is None:
            return [_unknown("nt_vieta_positive_gate", "vieta_descent", "could not parse positivity certificate")]
        total, product = (_parse_int(group) for group in match.groups())
        jump_total, large, small = (_parse_int(group) for group in jump_match.groups())
        ok = (
            total == jump_total
            and 0 < small < large
            and small + large == total
            and small * large == product
            and _answer_int(problem.answer) == small
        )
        return [
            _verified("nt_vieta_positive_gate", "vieta_descent", f"positive descent root recomputes to {small}")
            if ok
            else _refuted("nt_vieta_positive_gate", "vieta_descent", "Vieta positivity gate failed recomputation")
        ]

    if problem.problem_type == "integrality_gate":
        match = re.search(rf"monic quadratic t\^2-({_INT_RE})t\+({_INT_RE})=0", given)
        jump_match = re.search(rf"t'=({_INT_RE})//({_INT_RE})=({_INT_RE})", jump)
        if match is None or jump_match is None:
            return [_unknown("nt_vieta_integrality_gate", "vieta_descent", "could not parse integrality certificate")]
        total, product = (_parse_int(group) for group in match.groups())
        jump_product, large, small = (_parse_int(group) for group in jump_match.groups())
        ok = (
            product == jump_product
            and large != 0
            and product % large == 0
            and small == product // large
            and small + large == total
            and _answer_int(problem.answer) == small
        )
        return [
            _verified("nt_vieta_integrality_gate", "vieta_descent", f"integral second root recomputes to {small}")
            if ok
            else _refuted("nt_vieta_integrality_gate", "vieta_descent", "Vieta integrality gate failed recomputation")
        ]

    given_match = re.search(
        rf"t\^2-({_INT_RE})t\+({_INT_RE})=0 has root(?: t=)?\s*({_INT_RE})",
        given,
    )
    if given_match is None:
        given_match = re.search(
            rf"minimal root candidate\s*({_INT_RE})\s+in\s+t\^2-({_INT_RE})t\+({_INT_RE})=0",
            given,
        )
        if given_match is not None:
            large, total, product = (_parse_int(group) for group in given_match.groups())
        else:
            return [_unknown("nt_vieta_second_root_descent", "vieta_descent", "could not parse Vieta second-root certificate")]
    else:
        total, product, large = (_parse_int(group) for group in given_match.groups())
    jump_match = re.search(rf"t'?=({_INT_RE})-({_INT_RE})=({_INT_RE})", jump) if jump is not None else None
    if jump_match is not None:
        jump_total, jump_large, small = (_parse_int(group) for group in jump_match.groups())
    else:
        smaller = re.search(rf"smaller=({_INT_RE})", jump) if jump is not None else None
        if smaller is not None:
            jump_total, jump_large, small = total, large, _parse_int(smaller.group(1))
        else:
            jump_total, jump_large, small = total, large, total - large
    answer = _answer_int(problem.answer)
    ok = (
        total == jump_total
        and large == jump_large
        and large * large - total * large + product == 0
        and small == total - large
        and small * large == product
        and 0 <= small < large
        and answer == small
    )
    return [
        _verified("nt_vieta_second_root_descent", "vieta_descent", f"Vieta second root recomputes to {small}")
        if ok
        else _refuted(
            "nt_vieta_second_root_descent",
            "vieta_descent",
            "Vieta second-root descent certificate failed recomputation",
            (
                f"total={total}",
                f"product={product}",
                f"large={large}",
                f"small={small}",
                f"answer={problem.answer!r}",
            ),
        )
    ]


def _multi_lemma_assembly_checks(
    problem: Problem, lines: tuple[str, ...]
) -> list[CertificationCheck]:
    if problem.problem_type == "lte_then_residue":
        given = _first_line(lines, "given:")
        lemma = _first_line_matching(lines, r"lemma:\s*L_lte\b")
        if given is None or lemma is None:
            return []
        given_match = re.search(
            rf"prime=({_INT_RE}), base=({_INT_RE}), exponent=({_INT_RE}), target residue mod 4",
            given,
        )
        lemma_match = re.search(rf"v_2\(base\^exponent-1\)=({_INT_RE})", lemma)
        if given_match is None or lemma_match is None:
            return [_unknown("nt_lte_residue_assembly", "proof_assembly", "could not parse LTE assembly leaves")]
        prime, base, exponent = (_parse_int(group) for group in given_match.groups())
        claimed = _parse_int(lemma_match.group(1))
        actual = _valuation(pow(base, exponent) - 1, prime)
        ok = (
            prime == 2
            and base % 2 == 1
            and exponent > 0
            and claimed == actual
            and actual >= 2
            and _answer_int(problem.answer) == actual
        )
        details = ("certifies_leaf=L_lte", "certifies_leaf=L_res")
        return [
            _verified("nt_lte_residue_assembly", "proof_assembly", f"valuation {actual} fixes the value modulo 4", details)
            if ok
            else _refuted("nt_lte_residue_assembly", "proof_assembly", "LTE-residue assembly failed recomputation", details)
        ]

    if problem.problem_type == "pell_then_modular":
        given = _first_line(lines, "given:")
        pell = _first_line_matching(lines, r"lemma:\s*L_pell\b")
        parity = _first_line_matching(lines, r"lemma:\s*L_parity\b")
        if given is None or pell is None or parity is None:
            return []
        given_match = re.search(rf"x\^2-({_INT_RE})y\^2=1", given)
        pell_match = re.search(rf"first witness \(({_INT_RE}),({_INT_RE})\)", pell)
        parity_match = re.search(rf"y mod 2=({_INT_RE})", parity)
        if given_match is None or pell_match is None or parity_match is None:
            return [_unknown("nt_pell_parity_assembly", "proof_assembly", "could not parse Pell assembly leaves")]
        d = _parse_int(given_match.group(1))
        x, y = (_parse_int(group) for group in pell_match.groups())
        claimed_parity = _parse_int(parity_match.group(1))
        smaller_has_solution = any(_is_square(1 + d * yy * yy) for yy in range(1, y))
        ok = (
            d > 0
            and not _is_square(d)
            and x > 0
            and y > 0
            and x * x - d * y * y == 1
            and not smaller_has_solution
            and claimed_parity == y % 2
            and _answer_pair(problem.answer) == (x, y)
        )
        details = ("certifies_leaf=L_pell", "certifies_leaf=L_parity")
        return [
            _verified("nt_pell_parity_assembly", "proof_assembly", f"minimal Pell witness ({x},{y}) has parity {claimed_parity}", details)
            if ok
            else _refuted("nt_pell_parity_assembly", "proof_assembly", "Pell-parity assembly failed recomputation", details)
        ]

    return []


def _pell_checks(problem: Problem, lines: tuple[str, ...]) -> list[CertificationCheck]:
    if problem.problem_type not in {"next_solution", "first_solution"}:
        return []
    given = _first_line(lines, "given:")
    construct = _first_line(lines, "construct:")
    if given is None or construct is None:
        return []
    if problem.problem_type == "next_solution":
        given_match = re.search(
            rf"minimal Pell solution \(({_INT_RE}),\s*({_INT_RE})\) for D=({_INT_RE})",
            given,
        )
        construct_match = re.search(rf"next=\(({_INT_RE}),\s*({_INT_RE})\)", construct)
        if given_match is None or construct_match is None:
            return [_unknown("nt_pell_recurrence", "pell_recurrence", "could not parse Pell recurrence certificate")]
        x, y, d = (_parse_int(group) for group in given_match.groups())
        next_x, next_y = (_parse_int(group) for group in construct_match.groups())
        expected_x, expected_y = x * x + d * y * y, 2 * x * y
        ok = (
            d > 0
            and math.isqrt(d) ** 2 != d
            and x * x - d * y * y == 1
            and (next_x, next_y) == (expected_x, expected_y)
            and next_x * next_x - d * next_y * next_y == 1
            and _answer_pair(problem.answer) == (next_x, next_y)
        )
        return [
            _verified(
                "nt_pell_recurrence",
                "pell_recurrence",
                f"Pell recurrence preserves x^2-Dy^2=1 at ({next_x}, {next_y})",
                (f"D={d}", f"base=({x},{y})", f"next=({next_x},{next_y})"),
            )
            if ok
            else _refuted(
                "nt_pell_recurrence",
                "pell_recurrence",
                "Pell recurrence certificate failed recomputation",
                (f"D={d}", f"base=({x},{y})", f"next=({next_x},{next_y})", f"answer={problem.answer!r}"),
            )
        ]

    given_match = re.search(rf"x\^2-({_INT_RE})y\^2=1, x,y>0", given)
    construct_match = re.search(rf"candidate=\(({_INT_RE}),\s*({_INT_RE})\)", construct)
    if given_match is None or construct_match is None:
        return [_unknown("nt_pell_candidate", "pell_recurrence", "could not parse Pell candidate certificate")]
    d = _parse_int(given_match.group(1))
    x, y = (_parse_int(group) for group in construct_match.groups())
    ok = (
        d > 0
        and math.isqrt(d) ** 2 != d
        and x > 0
        and y > 0
        and x * x - d * y * y == 1
        and _answer_pair(problem.answer) == (x, y)
    )
    return [
        _verified("nt_pell_candidate", "pell_recurrence", f"Pell candidate satisfies x^2-{d}y^2=1", (f"D={d}", f"candidate=({x},{y})"))
        if ok
        else _refuted(
            "nt_pell_candidate",
            "pell_recurrence",
            "Pell candidate certificate failed recomputation",
            (f"D={d}", f"candidate=({x},{y})", f"answer={problem.answer!r}"),
        )
    ]


def _multiplicative_function_checks(problem: Problem, lines: tuple[str, ...]) -> list[CertificationCheck]:
    if problem.problem_type not in {"phi_divisor_count", "phi_tau_sigma", "n_equals_one"}:
        return []
    given = _first_line(lines, "given:")
    if given is None:
        return []
    n_match = re.search(rf"\bn=({_INT_RE})\b", given)
    if n_match is None:
        return []
    n = _parse_int(n_match.group(1))
    if problem.problem_type == "phi_divisor_count":
        # 16.3: single computed φ(n); trace shows factorization + local factors.
        factors = _factorize(n)
        expected = _euler_phi_from_factors(factors)
        answer = _answer_int(problem.answer)
        ok = n > 0 and answer == expected
        return [
            _verified("nt_multiplicative_functions", "multiplicative_functions", f"φ({n}) recomputes to {expected}")
            if ok
            else _refuted("nt_multiplicative_functions", "multiplicative_functions", f"claimed φ={answer}; recomputed {expected}", (f"n={n}", f"answer={problem.answer!r}"))
        ]
    factor_line = _first_line_containing(lines, "factorization=") or _first_line_matching(lines, r"construct:\s*n=")
    value_line = _first_line_matching(lines, r"(construct|rewrite):\s*.*\bphi=")
    if factor_line is None or value_line is None:
        return [
            _unknown(
                "nt_multiplicative_functions",
                "multiplicative_functions",
                "missing explicit factorization or arithmetic-function values",
            )
        ]
    factors = _parse_factorization(factor_line)
    values = _parse_named_values(value_line, ("phi", "tau", "sigma"))
    if factors is None or values is None:
        return [
            _unknown(
                "nt_multiplicative_functions",
                "multiplicative_functions",
                "could not parse factorization or named values",
            )
        ]

    factor_product = _factor_product(factors)
    expected_values: dict[str, int] = {
        "phi": _euler_phi_from_factors(factors),
        "tau": _tau_from_factors(factors),
    }
    if "sigma" in values:
        expected_values["sigma"] = _sigma_from_factors(factors)
    answer_values = _parse_named_values(problem.answer, tuple(values))
    ok = (
        n > 0
        and factor_product == n
        and all(_is_prime(prime) and exponent > 0 for prime, exponent in factors.items())
        and values == expected_values
        and answer_values == expected_values
    )
    return [
        _verified(
            "nt_multiplicative_functions",
            "multiplicative_functions",
            f"factorization of {n} recomputes {expected_values}",
        )
        if ok
        else _refuted(
            "nt_multiplicative_functions",
            "multiplicative_functions",
            f"claimed {values} from factors {factors}; recomputed {expected_values}",
            (f"n={n}", f"factor_product={factor_product}", f"answer={problem.answer!r}"),
        )
    ]


def _valuation_checks(problem: Problem, lines: tuple[str, ...]) -> list[CertificationCheck]:
    checks: list[CertificationCheck] = []
    if problem.problem_type in {"product_power_valuation", "divisibility_threshold"}:
        check = _check_stage8_product_valuation(problem, lines)
        if check is not None:
            checks.append(check)
    if problem.problem_type in {
        "lte_minus_one",
        "lte_p2_minus_one",
        "zero_valuation_invalid",
        "p2_lte",
        "zero_reject",
        "lte_invalid",
        "lte_precondition_invalid",
    }:
        check = _check_lte_or_domain_valuation(problem, lines)
        if check is not None:
            checks.append(check)
    return checks


def _check_crt_pair(
    problem: Problem,
    lines: tuple[str, ...],
    pair: tuple[int, int, int, int],
) -> CertificationCheck:
    a, m1, b, m2 = pair
    if m1 <= 1 or m2 <= 1:
        return _refuted("nt_crt_pair", "crt_compatibility", "CRT moduli must be greater than 1")
    gcd = math.gcd(m1, m2)
    compatible = (b - a) % gcd == 0
    construct = _last_line_matching(lines, r"(?:construct|lemma):\s*.*x==")
    reject = _first_prefixed(lines, "reject:") or (_first_line_containing(lines, "∤") if problem.answer.strip().lower() == "no solution" else None)

    if construct is not None:
        result = _parse_constructed_crt(construct)
        if result is None:
            return _unknown("nt_crt_pair", "crt_compatibility", "could not parse constructed CRT residue")
        residue, modulus = result
        expected = _crt_pair(a, m1, b, m2)
        answer_result = _parse_answer_mod_class(problem.answer)
        answer_ok = (
            answer_result == expected
            or problem.problem_type == "crt_then_euler"
            or _is_proof_assembly_trace(lines)
        )
        ok = expected is not None and (residue, modulus) == expected and answer_ok
        return (
            _verified(
                "nt_crt_pair",
                "crt_compatibility",
                f"CRT pair merges to x == {residue} mod {modulus}",
                _certified_leaf_details(
                    _matching_lemma_leaf(lines, ("crt",))
                ),
            )
            if ok
            else _refuted(
                "nt_crt_pair",
                "crt_compatibility",
                f"claimed {(residue, modulus)} but recomputed {expected}",
                (f"answer={problem.answer!r}", f"gcd={gcd}"),
            )
        )

    if reject is not None and ("incompatible" in reject or "no solution" in problem.answer.lower()):
        ok = not compatible and problem.answer.strip().lower() == "no solution"
        return (
            _verified(
                "nt_crt_pair",
                "crt_compatibility",
                f"residue gap {b - a} is not divisible by gcd {gcd}",
                _certified_leaf_details(
                    _matching_lemma_leaf(lines, ("crt",))
                ),
            )
            if ok
            else _refuted(
                "nt_crt_pair",
                "crt_compatibility",
                f"trace rejects CRT pair but compatible={compatible}",
                (f"answer={problem.answer!r}", f"gcd={gcd}"),
            )
        )
    # Canonical grammar (16.7 two_modulus_crt / compatible_non_coprime_crt): the
    # merged class is stated only in the answer channel. Pin it against the
    # recomputed CRT residue so a corrupted answer is refuted (the Z3 solver
    # obligation proves solvability but does not compare the emitted value).
    answer_result = _parse_answer_mod_class(problem.answer)
    if answer_result is not None:
        expected = _crt_pair(a, m1, b, m2)
        ok = expected is not None and answer_result == expected
        return (
            _verified("nt_crt_pair", "crt_compatibility", f"CRT pair merges to x == {expected[0]} mod {expected[1]}")
            if ok
            else _refuted(
                "nt_crt_pair",
                "crt_compatibility",
                f"answer {answer_result} does not match recomputed CRT class {expected}",
                (f"answer={problem.answer!r}", f"gcd={gcd}"),
            )
        )
    return _unknown("nt_crt_pair", "crt_compatibility", "CRT pair has no parseable construct or reject line")


def _check_crt_graph(
    problem: Problem,
    lines: tuple[str, ...],
    congruences: tuple[tuple[int, int], ...],
) -> CertificationCheck:
    if any(modulus <= 1 for _residue, modulus in congruences):
        return _refuted("nt_crt_graph", "crt_compatibility_graph", "all CRT graph moduli must be greater than 1")

    case_line = _first_line_containing(lines, "pairwise_compatibility=")
    if case_line is None:
        return _unknown("nt_crt_graph", "crt_compatibility_graph", "missing pairwise compatibility table")
    claimed_edges = _parse_literal_after(case_line, "pairwise_compatibility=")
    expected_edges = [
        (i, j, (congruences[j][0] - congruences[i][0]) % math.gcd(congruences[i][1], congruences[j][1]) == 0)
        for i in range(len(congruences))
        for j in range(i + 1, len(congruences))
    ]
    if claimed_edges != expected_edges:
        return _refuted(
            "nt_crt_graph",
            "crt_compatibility_graph",
            f"claimed edges {claimed_edges!r} but recomputed {expected_edges!r}",
        )

    merged = _crt_system(congruences)
    answer_result = _parse_answer_mod_class(problem.answer)
    if merged is None:
        ok = problem.answer.strip().lower() == "no solution"
        return (
            _verified("nt_crt_graph", "crt_compatibility_graph", "CRT graph has an incompatible edge")
            if ok
            else _refuted(
                "nt_crt_graph",
                "crt_compatibility_graph",
                "CRT graph is incompatible but answer is not no solution",
                (f"answer={problem.answer!r}",),
            )
        )
    ok = answer_result == merged
    return (
        _verified("nt_crt_graph", "crt_compatibility_graph", f"CRT graph merges to {merged}")
        if ok
        else _refuted(
            "nt_crt_graph",
            "crt_compatibility_graph",
            f"answer {answer_result} does not match merged CRT class {merged}",
        )
    )


def _check_square_residue_set(
    problem: Problem,
    lines: tuple[str, ...],
    index: int,
    line: str,
) -> CertificationCheck:
    modulus = _modulus_from_line(line)
    if modulus is None:
        modulus = _nearby_modulus(lines, index)
    claimed = _parse_square_residue_set(line)
    if modulus is None or claimed is None:
        return _unknown("nt_square_residues", "residue_table", "could not parse square-residue modulus or set")
    if modulus <= 1:
        return _refuted("nt_square_residues", "residue_table", "residue modulus must be greater than 1")

    expected = sorted({(value * value) % modulus for value in range(modulus)})
    answer_set = _answer_set(problem.answer)
    target = _square_target(lines)
    if target == "conflict":
        return _refuted(
            "nt_square_residues",
            "residue_table",
            "trace gives conflicting quadratic-residue targets",
        )
    answer_is_none = "no solution" in problem.answer.lower()
    if answer_is_none:
        if target is None:
            return _unknown(
                "nt_square_residues",
                "residue_table",
                "no-solution residue trace has no parseable target",
            )
        # A "no solution" verdict is legal only if the target is a nonresidue.
        target_ok = target not in expected
    elif target is not None:
        # A solution/witness claim is legal only if the target IS a residue —
        # pins the verdict against a flipped answer (nonresidue → "solution exists").
        target_ok = target in expected
    else:
        target_ok = True
    answer_ok = True if "possible residues" not in line and "\\in" not in line else answer_set == expected
    ok = claimed == expected and answer_ok and target_ok
    return (
        _verified(
            "nt_square_residues",
            "residue_table",
            f"square residues modulo {modulus} recompute to {expected}",
        )
        if ok
        else _refuted(
            "nt_square_residues",
            "residue_table",
            f"claimed residues {claimed} modulo {modulus}; recomputed {expected}",
            (f"target={target}", f"answer={problem.answer!r}"),
        )
    )


def _check_explicit_square_table(
    lines: tuple[str, ...],
    _index: int,
    line: str,
) -> CertificationCheck | None:
    modulus = _modulus_from_line(line)
    if modulus is None:
        return None
    entries = [
        (_parse_int(left), _parse_int(right))
        for left, right in re.findall(rf"({_INT_RE})\^2\\?equiv\s*({_INT_RE})", line)
    ]
    if not entries:
        return None
    expected_entries = [(value, (value * value) % modulus) for value in range(modulus)]
    if entries == expected_entries:
        return _verified(
            "nt_square_table_coverage",
            "residue_table",
            f"explicit square table covers all residues modulo {modulus}",
        )
    return _refuted(
        "nt_square_table_coverage",
        "residue_table",
        f"explicit square table {entries} does not match {expected_entries}",
    )


def _check_stage8_product_valuation(
    problem: Problem,
    lines: tuple[str, ...],
) -> CertificationCheck | None:
    factor_line = _first_line_containing(lines, ")=")
    sum_line = _first_line_containing(lines, "v_") and _first_line_containing(lines, ")+")
    if factor_line is None or sum_line is None:
        return None
    first = re.search(rf"v_({_INT_RE})\(({_INT_RE})\)=({_INT_RE}),\s*\\?\s*v_\1\(({_INT_RE})\)=({_INT_RE})", factor_line)
    second = re.search(rf"v_({_INT_RE})=\s*({_INT_RE})\(({_INT_RE})\)\+({_INT_RE})\(({_INT_RE})\)=({_INT_RE})", sum_line)
    if first is None or second is None:
        return _unknown("nt_product_valuation", "valuation", "could not parse product valuation trace")

    p = _parse_int(first.group(1))
    n1 = _parse_int(first.group(2))
    e1 = _parse_int(first.group(3))
    n2 = _parse_int(first.group(4))
    e2 = _parse_int(first.group(5))
    p2, a, e1_again, b, e2_again, total = (_parse_int(group) for group in second.groups())
    if p < 2:
        return _refuted("nt_product_valuation", "valuation", "valuation prime must be at least 2")
    expected_total = a * _valuation(n1, p) + b * _valuation(n2, p)
    ok = (
        p == p2
        and e1 == e1_again == _valuation(n1, p)
        and e2 == e2_again == _valuation(n2, p)
        and total == expected_total
        and (_answer_int(problem.answer) == total or problem.answer in {"yes", "no"})
    )
    if problem.problem_type == "divisibility_threshold":
        threshold_line = _first_line_matching(lines, rf"{_INT_RE}\s+(\\ge|<)\s+{_INT_RE}")
        if threshold_line is not None:
            threshold_values = _ints(threshold_line)
            if len(threshold_values) >= 2:
                threshold = threshold_values[-1]
                verdict = "yes" if expected_total >= threshold else "no"
                ok = ok and problem.answer == verdict
    return (
        _verified("nt_product_valuation", "valuation", f"product valuation recomputes to {expected_total}")
        if ok
        else _refuted(
            "nt_product_valuation",
            "valuation",
            f"claimed valuation {total}; recomputed {expected_total}",
            (f"answer={problem.answer!r}",),
        )
    )


def _check_lte_or_domain_valuation(
    problem: Problem,
    lines: tuple[str, ...],
) -> CertificationCheck | None:
    given = _first_line(lines, "given:")
    if given is None:
        return None
    if "value=0" in given:
        match = re.search(rf"prime=({_INT_RE}),\s*value=0", given)
        if match is None:
            return _unknown("nt_valuation_domain", "valuation", "could not parse zero valuation domain check")
        prime = _parse_int(match.group(1))
        ok = prime >= 2 and problem.answer.strip().lower() == "undefined" and any(("reject:" in line or "no maximal" in line) for line in lines)
        return (
            _verified("nt_valuation_domain", "valuation", f"v_{prime}(0) is not finite")
            if ok
            else _refuted("nt_valuation_domain", "valuation", "zero valuation trace did not satisfy domain gate")
        )

    match = re.search(rf"prime=({_INT_RE}),\s*base=({_INT_RE}),\s*exponent=({_INT_RE})", given)
    if match is None:
        return None
    prime, base, exponent = (_parse_int(group) for group in match.groups())
    if problem.problem_type in {"lte_invalid", "lte_precondition_invalid"}:
        ok = (
            prime >= 2
            and exponent > 0
            and base != 0
            and (base - 1) % prime != 0
            and problem.answer in {"LTE invalid", "odd-prime branch invalid", "odd-prime LTE branch invalid"}
        )
        return (
            _verified("nt_lte_legality", "valuation", "odd-prime LTE precondition failure is correctly rejected")
            if ok
            else _refuted("nt_lte_legality", "valuation", "LTE invalid branch does not fail the parsed precondition")
        )
    try:
        expected = _lte_power_difference(base, exponent, prime)
    except ValueError as exc:
        return _refuted("nt_lte_value", "valuation", str(exc))

    claimed = _parse_lte_claim(lines)
    answer = _answer_int(problem.answer)
    ok = claimed == expected and answer == expected
    return (
        _verified("nt_lte_value", "valuation", f"LTE valuation recomputes to {expected}")
        if ok
        else _refuted(
            "nt_lte_value",
            "valuation",
            f"claimed LTE value {claimed}; recomputed {expected}",
            (f"answer={problem.answer!r}",),
        )
    )


def _looks_like_target_family(problem: Problem, lines: tuple[str, ...]) -> bool:
    target_types = {
        "two_modulus_crt",
        "compatible_non_coprime_crt",
        "incompatible_non_coprime_crt",
        "compatible_pair",
        "incompatible_pair",
        "modular_inverse_exists",
        "modular_inverse_blocked",
        "inverse_exists",
        "inverse_blocked",
        "linear_congruence_many",
        "square_residue_set",
        "single_square_impossible",
        "small_table",
        "legendre_reject",
        "phi_divisor_count",
        "phi_tau_sigma",
        "n_equals_one",
        "product_power_valuation",
        "divisibility_threshold",
        "lte_minus_one",
        "lte_p2_minus_one",
        "zero_valuation_invalid",
        "p2_lte",
        "zero_reject",
        "lte_invalid",
        "compatible_graph",
        "incompatible_graph",
        "quadratic_residue_contradiction",
        "descent_measure_decrease",
        "second_root_descent",
        "second_root_jump",
        "next_solution",
        "first_solution",
        "euler_valid",
        "euler_invalid",
        "fermat_prime",
        "wilson_prime",
        "bounded_unique",
        "parity_reject",
        "crt_then_euler",
        "residue_then_descent",
    }
    return problem.problem_type in target_types or any(
        marker in "\n".join(lines)
        for marker in (
            "square_residues",
            "pairwise_compatibility",
            "factorization=",
            "valuation:",
            "expected_refutation=quadratic_residue",
            "measure_before=",
            "Pell solution",
            "t'=",
            "exponent mod",
            "solution_candidates=",
            "exponential_parity",
            "nt_multi_lemma",
        )
    )


def _has_explicit_nt_certificate(lines: tuple[str, ...]) -> bool:
    return any(
        marker in "\n".join(lines)
        for marker in (
            "expected_refutation=quadratic_residue",
            "measure_before=",
            "verified_by: L_qr <- nt_quadratic_residue_contradiction",
            "<- nt_crt_pair",
            "check: euclid_witness",
        )
    )


def _is_proof_assembly_trace(lines: tuple[str, ...]) -> bool:
    return (
        any(line.startswith("lemma:") for line in lines)
        and any(line.startswith("depends_on:") for line in lines)
        and any(line.startswith("assemble:") for line in lines)
    )


def _clean_line(text: str) -> str:
    return text.strip().strip("$").strip()


def _parse_int(text: str) -> int:
    return int(text.replace(",", ""))


def _ints(text: str) -> list[int]:
    return [_parse_int(value) for value in re.findall(_INT_RE, text)]


def _first_line(lines: tuple[str, ...], prefix: str) -> str | None:
    return next((line for line in lines if line.startswith(prefix)), None)


def _first_prefixed(lines: tuple[str, ...], prefix: str) -> str | None:
    return _first_line(lines, prefix)


def _first_line_containing(lines: tuple[str, ...], needle: str) -> str | None:
    return next((line for line in lines if needle in line), None)


def _first_line_matching(lines: tuple[str, ...], pattern: str) -> str | None:
    regex = re.compile(pattern)
    return next((line for line in lines if regex.search(line)), None)


def _last_line_matching(lines: tuple[str, ...], pattern: str) -> str | None:
    regex = re.compile(pattern)
    return next((line for line in reversed(lines) if regex.search(line)), None)


def _parse_crt_pair(line: str) -> tuple[int, int, int, int] | None:
    patterns = (
        rf"x==({_INT_RE})\s+mod\s+({_INT_RE}),\s*x==({_INT_RE})\s+mod\s+({_INT_RE})",
        rf"residue_a=({_INT_RE})\s+mod\s+({_INT_RE}),\s*residue_b=({_INT_RE})\s+mod\s+({_INT_RE})",
    )
    for pattern in patterns:
        match = re.search(pattern, line)
        if match is not None:
            return tuple(_parse_int(group) for group in match.groups())  # type: ignore[return-value]
    return None


def _parse_crt_graph(line: str) -> tuple[tuple[int, int], ...] | None:
    if "congruences=" not in line:
        return None
    value = _parse_literal_after(line, "congruences=")
    if not isinstance(value, tuple):
        return None
    congruences: list[tuple[int, int]] = []
    for item in value:
        if not isinstance(item, tuple) or len(item) != 2:
            return None
        residue, modulus = item
        if not isinstance(residue, int) or not isinstance(modulus, int):
            return None
        congruences.append((residue, modulus))
    return tuple(congruences)


def _parse_literal_after(line: str, marker: str) -> object | None:
    raw = line.split(marker, 1)[1].strip()
    if ";" in raw:
        raw = raw.split(";", 1)[0].strip()
    try:
        return ast.literal_eval(raw)
    except (SyntaxError, ValueError):
        return None


def _parse_tuple_pair_list_after(line: str, marker: str) -> list[tuple[int, int]] | None:
    value = _parse_literal_after(line, marker)
    return _normalize_tuple_pair_list(value)


def _parse_tuple_pair_list(text: str) -> list[tuple[int, int]] | None:
    try:
        value = ast.literal_eval(text.strip())
    except (SyntaxError, ValueError):
        return None
    return _normalize_tuple_pair_list(value)


def _normalize_tuple_pair_list(value: object) -> list[tuple[int, int]] | None:
    if not isinstance(value, list):
        return None
    pairs: list[tuple[int, int]] = []
    for item in value:
        if not isinstance(item, tuple) or len(item) != 2:
            return None
        left, right = item
        if not isinstance(left, int) or not isinstance(right, int):
            return None
        pairs.append((left, right))
    return pairs


def _line_int_after_prefix(lines: tuple[str, ...], prefix: str) -> int | None:
    line = _first_prefixed(lines, prefix)
    if line is None:
        return None
    values = _ints(line)
    return values[0] if values else None


def _first_field_int(lines: tuple[str, ...], key: str) -> int | None:
    for line in lines:
        value = _field_int(line, key)
        if value is not None:
            return value
        if key == "phi":
            match = re.search(rf"\bphi\([^)]*\)=({_INT_RE})\b", line)
            if match is not None:
                return _parse_int(match.group(1))
        if key == "gcd":
            match = re.search(rf"\bgcd(?:\([^)]*\))?=({_INT_RE})\b", line)
            if match is not None:
                return _parse_int(match.group(1))
    return None


def _parse_euler_power_given(line: str) -> tuple[int, int, int] | None:
    named = re.search(rf"base=({_INT_RE}),\s*exponent=({_INT_RE}),\s*modulus=({_INT_RE})", line)
    if named is not None:
        base, exponent, modulus = (_parse_int(group) for group in named.groups())
        return base, exponent, modulus
    computed = re.search(rf"compute\s+({_INT_RE})\^({_INT_RE})\s+mod\s+({_INT_RE})", line)
    if computed is not None:
        base, exponent, modulus = (_parse_int(group) for group in computed.groups())
        return base, exponent, modulus
    # 23.12 `crt_then_euler` (D-73): the base is the least x of the given CRT pair, recomputed here from the
    # pair, never read from the trace's L_crt leaf.
    crt_power = re.search(rf"compute\s+x\^({_INT_RE})\s+mod\s+({_INT_RE})", line)
    pair = _parse_crt_pair(line)
    if crt_power is not None and pair is not None:
        merged = _crt_pair(*pair)
        if merged is None:
            return None
        exponent, modulus = (_parse_int(group) for group in crt_power.groups())
        return merged[0], exponent, modulus
    return None


def _parse_euler_reduced_exponent(lines: tuple[str, ...]) -> int | None:
    line = _first_line_containing(lines, "exponent mod phi")
    if line is None:
        return None
    values = _ints(line)
    return values[-1] if values else None


def _parse_fermat_reduced_exponent(lines: tuple[str, ...]) -> int | None:
    line = _first_line_containing(lines, "exponent mod p-1")
    if line is None:
        line = _first_line_matching(lines, rf"exponent mod {_INT_RE}=({_INT_RE})")
    if line is None:
        return None
    values = _ints(line)
    return values[-1] if values else None


def _parse_power_residue_claim(
    lines: tuple[str, ...],
    *,
    base: int,
    exponent: int,
    modulus: int,
) -> int | None:
    residue = _parse_simple_residue_claim(lines)
    if residue is not None:
        return residue
    pow_pattern = rf"pow\({_fmt_re(base)},\s*{_fmt_re(exponent)},\s*{_fmt_re(modulus)}\)=({_INT_RE})"
    line = _first_line_matching(lines, pow_pattern)
    if line is not None:
        match = re.search(pow_pattern, line)
        if match is not None:
            return _parse_int(match.group(1))
    reduced_pattern = rf"{_fmt_re(base)}\^({_INT_RE})\s+mod\s+{_fmt_re(modulus)}=({_INT_RE})"
    line = _first_line_matching(lines, reduced_pattern)
    if line is not None:
        match = re.search(reduced_pattern, line)
        if match is not None:
            return _parse_int(match.group(2))
    line = _first_line_containing(lines, "exponent residue")
    if line is not None:
        values = _ints(line)
        return values[-1] if values else None
    return None


def _parse_simple_residue_claim(lines: tuple[str, ...]) -> int | None:
    line = _first_line_matching(lines, rf"\bresidue=({_INT_RE})\b")
    if line is None:
        line = _first_line_matching(lines, rf"\bresidue is ({_INT_RE})\b")
    if line is None:
        return None
    match = re.search(rf"\bresidue(?:=| is )({_INT_RE})\b", line)
    return _parse_int(match.group(1)) if match is not None else None


def _parse_wilson_rewrite(lines: tuple[str, ...]) -> int | None:
    line = _first_line_containing(lines, "(p-1)!==-1 mod p=")
    if line is None:
        line = _first_line_matching(lines, rf"\bresidue is ({_INT_RE})\b")
    if line is None:
        return None
    values = _ints(line)
    return values[-1] if values else None


def _fmt_re(value: int) -> str:
    return re.escape(f"{value:,}")


def _max_exponent_leq(base: int, limit: int) -> int:
    if base <= 1 or limit < 1:
        return -1
    exponent = 0
    value = 1
    while value * base <= limit:
        value *= base
        exponent += 1
    return exponent


def _parse_constructed_crt(line: str) -> tuple[int, int] | None:
    match = re.search(rf"x==({_INT_RE})\s+mod\s+({_INT_RE})", line)
    if match is None:
        return None
    return _parse_int(match.group(1)), _parse_int(match.group(2))


def _parse_answer_mod_class(answer: str) -> tuple[int, int] | None:
    match = re.search(rf"^({_INT_RE})\s+mod\s+({_INT_RE})$", answer.strip())
    if match is None:
        return None
    return _parse_int(match.group(1)), _parse_int(match.group(2))


def _crt_pair(a: int, m1: int, b: int, m2: int) -> tuple[int, int] | None:
    gcd = math.gcd(m1, m2)
    if (b - a) % gcd != 0:
        return None
    reduced_m1 = m1 // gcd
    reduced_m2 = m2 // gcd
    inverse = pow(reduced_m1, -1, reduced_m2)
    t = ((b - a) // gcd * inverse) % reduced_m2
    modulus = m1 * reduced_m2
    return (a + m1 * t) % modulus, modulus


def _crt_system(congruences: tuple[tuple[int, int], ...]) -> tuple[int, int] | None:
    residue, modulus = congruences[0]
    residue %= modulus
    for next_residue, next_modulus in congruences[1:]:
        merged = _crt_pair(residue, modulus, next_residue % next_modulus, next_modulus)
        if merged is None:
            return None
        residue, modulus = merged
    return residue, modulus


def _linear_congruence_solutions(a: int, b: int, modulus: int) -> list[int]:
    gcd = math.gcd(a, modulus)
    if b % gcd != 0:
        return []
    reduced_a = a // gcd
    reduced_b = b // gcd
    reduced_modulus = modulus // gcd
    inverse = pow(reduced_a % reduced_modulus, -1, reduced_modulus)
    base_solution = (reduced_b * inverse) % reduced_modulus
    return sorted((base_solution + k * reduced_modulus) % modulus for k in range(gcd))


def _parse_int_set(text: str) -> list[int] | None:
    match = re.search(r"\\?\{([^{}]*)\\?\}", text)
    if match is None:
        return None
    body = match.group(1).strip()
    if not body:
        return []
    return sorted(_ints(body))


def _answer_set(answer: str) -> list[int] | None:
    return _parse_int_set(answer)


def _answer_int(answer: str) -> int | None:
    match = re.fullmatch(_INT_RE, answer.strip())
    if match is None:
        return None
    return _parse_int(match.group(0))


def _answer_pair(answer: str) -> tuple[int, int] | None:
    values = _ints(answer)
    if len(values) != 2:
        return None
    return values[0], values[1]


def _modulus_from_line(line: str) -> int | None:
    patterns = (
        rf"modulo\s+({_INT_RE})",
        rf"mod\s+({_INT_RE})",
        rf"pmod\{{({_INT_RE})\}}",
        rf"choose_modulus:\s*({_INT_RE})",
    )
    for pattern in patterns:
        match = re.search(pattern, line)
        if match is not None:
            return _parse_int(match.group(1))
    return None


def _nearby_modulus(lines: tuple[str, ...], index: int) -> int | None:
    for line in lines[max(0, index - 2) : index + 3]:
        modulus = _modulus_from_line(line)
        if modulus is not None:
            return modulus
    return None


def _parse_square_residue_set(line: str) -> list[int] | None:
    if "square_residues=" in line:
        return _parse_int_set(line.split("square_residues=", 1)[1])
    if "\\in" in line:
        return _parse_int_set(line.split("\\in", 1)[1])
    return _parse_int_set(line)


def _square_target(lines: tuple[str, ...]) -> int | str | None:
    targets: set[int] = set()
    for line in lines:
        for pattern in (
            rf"x\^2==({_INT_RE})\s+mod",
            rf"x\^2\s*\\?equiv\s*({_INT_RE})\s*\\?pmod",
            rf"target(?: residue)?=({_INT_RE})\b",
        ):
            match = re.search(pattern, line)
            if match is not None:
                targets.add(_parse_int(match.group(1)))
    if not targets:
        return None
    if len(targets) > 1:
        return "conflict"
    return next(iter(targets))


def _parse_factorization(line: str) -> dict[int, int] | None:
    if "factorization=" in line:
        raw = line.split("factorization=", 1)[1].strip()
    else:
        match = re.search(r"construct:\s*n=(.+)$", line)
        if match is None:
            return None
        raw = match.group(1).strip()
    if raw == "1":
        return {}
    factors: dict[int, int] = {}
    for part in raw.split("*"):
        token = part.strip()
        if not token:
            return None
        match = re.fullmatch(rf"({_INT_RE})(?:\^({_INT_RE}))?", token)
        if match is None:
            return None
        prime = _parse_int(match.group(1))
        exponent = _parse_int(match.group(2) or "1")
        factors[prime] = factors.get(prime, 0) + exponent
    return factors


def _parse_named_values(text: str, names: Iterable[str]) -> dict[str, int] | None:
    values: dict[str, int] = {}
    for name in names:
        match = re.search(rf"\b{name}=({_INT_RE})\b", text)
        if match is not None:
            values[name] = _parse_int(match.group(1))
    return values or None


def _factor_product(factors: dict[int, int]) -> int:
    result = 1
    for prime, exponent in factors.items():
        result *= prime**exponent
    return result


def _factorize(value: int) -> dict[int, int]:
    if value <= 0:
        return {}
    factors: dict[int, int] = {}
    divisor = 2
    remaining = value
    while divisor * divisor <= remaining:
        while remaining % divisor == 0:
            factors[divisor] = factors.get(divisor, 0) + 1
            remaining //= divisor
        divisor += 1 if divisor == 2 else 2
    if remaining > 1:
        factors[remaining] = factors.get(remaining, 0) + 1
    return factors


def _euler_phi_from_factors(factors: dict[int, int]) -> int:
    result = 1
    for prime, exponent in factors.items():
        result *= (prime - 1) * prime ** (exponent - 1)
    return result


def _tau_from_factors(factors: dict[int, int]) -> int:
    result = 1
    for exponent in factors.values():
        result *= exponent + 1
    return result


def _sigma_from_factors(factors: dict[int, int]) -> int:
    result = 1
    for prime, exponent in factors.items():
        result *= (prime ** (exponent + 1) - 1) // (prime - 1)
    return result


def _euler_phi(value: int) -> int:
    if value <= 0:
        raise ValueError("phi requires a positive integer")
    result = value
    remaining = value
    prime = 2
    while prime * prime <= remaining:
        if remaining % prime == 0:
            result -= result // prime
            while remaining % prime == 0:
                remaining //= prime
        prime += 1 if prime == 2 else 2
    if remaining > 1:
        result -= result // remaining
    return result


def _valuation(value: int, prime: int) -> int:
    if prime < 2:
        raise ValueError("valuation prime must be at least 2")
    if value == 0:
        raise ValueError("valuation of zero is not finite")
    value = abs(value)
    count = 0
    while value % prime == 0:
        value //= prime
        count += 1
    return count


def _lte_power_difference(base: int, exponent: int, prime: int) -> int:
    if prime < 2:
        raise ValueError("LTE prime must be at least 2")
    if exponent <= 0:
        raise ValueError("LTE exponent must be positive")
    if base == 0:
        raise ValueError("LTE base must be nonzero")
    if prime == 2:
        if base % 2 == 0 or exponent % 2 == 1:
            raise ValueError("p=2 LTE branch requires odd base and even exponent")
        return _valuation(base - 1, 2) + _valuation(base + 1, 2) + _valuation(exponent, 2) - 1
    if (base - 1) % prime != 0:
        raise ValueError("odd-prime LTE branch requires prime dividing base-1")
    return _valuation(base - 1, prime) + _valuation(exponent, prime)


def _parse_lte_claim(lines: tuple[str, ...]) -> int | None:
    result_line = _first_line_matching(lines, rf"valuation:\s*result=({_INT_RE})")
    if result_line is not None:
        return _ints(result_line)[0]
    check_line = _first_line_containing(lines, "LTE gives")
    if check_line is None:
        return None
    values = _ints(check_line)
    return values[-1] if values else None


def _field_text(line: str, key: str) -> str | None:
    match = re.search(rf"\b{re.escape(key)}(?:=|:)([A-Za-z_][A-Za-z0-9_]*)\b", line)
    return match.group(1) if match is not None else None


def _field_int(line: str, key: str) -> int | None:
    match = re.search(rf"\b{re.escape(key)}=({_INT_RE})\b", line)
    return _parse_int(match.group(1)) if match is not None else None


def _field_int_set(line: str, key: str) -> list[int] | None:
    match = re.search(rf"\b{re.escape(key)}=\\?\{{([^}}]*)\\?\}}", line)
    if match is None:
        return None
    body = match.group(1).strip()
    if not body:
        return []
    return sorted(_parse_int(part.strip()) for part in body.split(",") if part.strip())


def _is_square(value: int) -> bool:
    if value < 0:
        return False
    root = math.isqrt(value)
    return root * root == value


def _is_prime(value: int) -> bool:
    if value < 2:
        return False
    return all(value % candidate for candidate in range(2, math.isqrt(value) + 1))


def _multiplicative_order(base: int, modulus: int) -> int:
    if modulus <= 1:
        raise ValueError("multiplicative order requires modulus greater than 1")
    if math.gcd(base, modulus) != 1:
        raise ValueError("multiplicative order requires an invertible base")
    value = 1
    for order in range(1, _euler_phi(modulus) + 1):
        value = (value * base) % modulus
        if value == 1:
            return order
    raise ValueError("multiplicative order not found inside Euler phi bound")


def _dedupe_checks(checks: list[CertificationCheck]) -> list[CertificationCheck]:
    seen: set[tuple[str, str]] = set()
    deduped: list[CertificationCheck] = []
    for check in checks:
        key = (check.id, check.message)
        if key in seen:
            continue
        seen.add(key)
        deduped.append(check)
    return deduped


def _matching_lemma_leaf(
    lines: tuple[str, ...],
    keywords: tuple[str, ...],
) -> str | None:
    for line in lines:
        lowered = line.lower()
        if not line.startswith("lemma:") or not all(
            keyword.lower() in lowered for keyword in keywords
        ):
            continue
        match = re.match(r"lemma:\s+([A-Z][A-Za-z0-9_]*)\b", line)
        if match is not None:
            return match.group(1)
    return None


def _certified_leaf_details(leaf_id: str | None) -> tuple[str, ...]:
    return (f"certifies_leaf={leaf_id}",) if leaf_id is not None else ()


def _verified(id: str, kind: str, message: str, details: tuple[str, ...] = ()) -> CertificationCheck:
    return verified_check(id=id, backend=_BACKEND, kind=kind, message=message, details=details)


def _refuted(id: str, kind: str, message: str, details: tuple[str, ...] = ()) -> CertificationCheck:
    return refuted_check(id=id, backend=_BACKEND, kind=kind, message=message, details=details)


def _unknown(id: str, kind: str, message: str, details: tuple[str, ...] = ()) -> CertificationCheck:
    return unknown_check(id=id, backend=_BACKEND, kind=kind, message=message, details=details)
