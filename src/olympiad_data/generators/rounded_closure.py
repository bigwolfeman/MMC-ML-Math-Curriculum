"""Stages 41-57 rounded math coverage closure generators.

These generators intentionally keep traces canonical and compact.  Diversity is
carried by the finite objects in the question/payload and by the reachable case
families, not by randomized scratchpad prose.
"""

from __future__ import annotations

import base64
import json
import math
import random
from dataclasses import dataclass
from fractions import Fraction
from typing import Optional

from olympiad_data.core.types import Domain
from olympiad_data.curriculum.stages import SUBSTAGE_CONFIGS
from olympiad_data.generators import rounded_closure_bandc as _bandc
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry

__all__: list[str] = []

_CASE_TYPES = ("standard", "zero", "one", "boundary", "wide", "reject")
_ROOT_CASE_HINTS: dict[str, tuple[str, ...]] = {
    "41": ("empty object", "single object", "9/10 border", "encoding width", "fixed point"),
    "42": ("degree zero", "one color", "99/100 border", "extremal witness", "impossible graph"),
    "43": ("constant coefficient", "first recurrence", "999/1000 border", "fixed table", "invalid orbit"),
    "44": ("zero scale", "positive pair", "denominator gate", "equality contact", "invalid sign"),
    "45": ("equality case", "boundary approach", "smoothing pair", "ordered pair", "excluded endpoint"),
    "46": ("identity value", "fixed point", "preimage gate", "finite orbit", "illegal substitution"),
    "47": ("zero table", "one generator", "period clash", "parameter split", "partial table"),
    "48": ("cyclic precondition", "tangent point", "parallel helper", "midpoint border", "missing predicate"),
    "49": ("unit rotation", "inversion radius", "mass ratio", "root of unity", "degenerate transform"),
    "50": ("v2 branch", "order gate", "prime gate", "residue table", "non-coprime reject"),
    "51": ("CRT gcd", "smaller witness", "second root", "Pell seed", "incompatible moduli"),
    "52": ("N witness", "monotone bound", "delta gate", "sup endpoint", "bad epsilon"),
    "53": ("zero probability", "probability one", "support edge", "variance gate", "bad support"),
    "54": ("zero matrix", "identity basis", "singular gate", "orthogonal residual", "bad dimension"),
    "55": ("base case", "empty frontier", "DAG source", "relaxation edge", "cycle reject"),
    "56": ("trivial action", "Sylow congruence", "quotient gate", "ideal absorption", "reducible polynomial"),
    "57": ("hypothesis split", "rewrite edge", "base case", "case cover", "counterexample"),
}


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=content, operation=operation)


def _payload(data: dict[str, object]) -> str:
    raw = json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "b64:" + base64.urlsafe_b64encode(raw).decode("ascii")


def _case(selected: str) -> str:
    return selected if selected in _CASE_TYPES else "standard"


def _case_pick(case_name: str, fixed: dict[str, object], rng: random.Random, standard: tuple[object, ...]) -> object:
    if case_name in fixed:
        return fixed[case_name]
    return rng.choice(standard)


def _fmt_frac(value: Fraction) -> str:
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def _root(stage: str) -> str:
    return stage.split(".", 1)[0]


def _domain(config) -> Domain:
    return sorted(config.allowed_domains, key=lambda item: item.value)[0]


def _safe_class_name(stage: str) -> str:
    return "RoundedClosure" + "".join(part.zfill(2) for part in stage.split(".")) + "Generator"


def _registry_name(stage: str) -> str:
    return "rounded_closure_" + stage.replace(".", "_")


def _title_case(text: str) -> str:
    return " ".join(word if word.isupper() else word.lower() for word in text.split())


def _question(
    title: str,
    stage: str,
    case_name: str,
    rng: random.Random,
    data: dict[str, object],
) -> str:
    root = _root(stage)
    subject = _title_case(title)
    hint = rng.choice(_ROOT_CASE_HINTS.get(root, ("finite check", "edge case")))
    surface = _object_surface(data)
    templates = (
        "{title}. Given {surface}, return the exact certified conclusion.",
        "Resolve the {subject} instance with {surface}.",
        "Audit {subject}: {surface}. Give the canonical answer.",
        "For {subject}, validate the {hint} branch from {surface}.",
        "Compute the verifier-owned conclusion for {subject} with {surface}.",
        "Use exact finite checks on {surface} to close {subject}.",
        "Return the answer after validating {hint} in {subject}: {surface}.",
        "Check the finite {subject} record {surface} before the final answer.",
    )
    if case_name in {"zero", "one", "boundary", "reject"}:
        templates = templates + (
            "Boundary {subject}: {surface}. Validate the {hint} condition first.",
            "Edge-case {subject}: use {surface}; reject invalid data or certify the value.",
            "Do the {hint} audit for {subject} from {surface}.",
        )
    return rng.choice(templates).format(
        title=title,
        subject=subject,
        hint=hint,
        surface=surface,
    )


def _object_surface(data: dict[str, object]) -> str:
    for key in (
        "geometry_closure",
        "number_theory_closure",
        "analysis",
        "probability_stats",
        "linear_algebra",
        "algorithms",
        "abstract_algebra",
        "formal_atom",
    ):
        payload = data.get(key)
        if isinstance(payload, dict) and isinstance(payload.get("surface"), str):
            return str(payload["surface"])

    inequality = data.get("inequality")
    if isinstance(inequality, dict):
        family = str(inequality.get("kind", "finite_inequality"))
        if family == "normalization":
            return f"normalization={inequality.get('mode')}, values={inequality.get('values')}, total={inequality.get('total')}"
        if family == "amgm":
            return f"terms={inequality.get('terms')}, lhs={inequality.get('lhs')}, rhs={inequality.get('rhs')}"
        if family == "cauchy":
            return f"numerators={inequality.get('numerators')}, denominators={inequality.get('denominators')}"
        if family == "jensen":
            return f"interval={inequality.get('interval')}, points={inequality.get('points')}, weights={inequality.get('weights')}"
        if family == "sign_gate":
            return f"relation={inequality.get('left')}<={inequality.get('right')}, multiplier={inequality.get('multiplier')}, flip={inequality.get('flip')}"
        if family == "sos":
            return f"residual_coeffs={inequality.get('residual_coeffs')}, squares={inequality.get('squares')}"
        if family == "equality":
            return f"candidate={inequality.get('candidate')}, constraint_sum={inequality.get('constraint_sum')}, attained={inequality.get('attained')}"
        if family == "symmetric":
            return f"vars={inequality.get('vars')}, s={inequality.get('s')}, p={inequality.get('p')}, q={inequality.get('q')}"
        if family == "smoothing":
            return f"before={inequality.get('before')}, after={inequality.get('after')}, square_gap={inequality.get('square_gap')}"
        if family == "boundary":
            return f"interval={inequality.get('interval')}, boundary={inequality.get('boundary')}, status={inequality.get('status')}"
        if family == "rearrangement":
            return f"a={inequality.get('a')}, b={inequality.get('b')}, order={inequality.get('order')}, dot={inequality.get('dot')}"

    fe = data.get("functional_equation")
    if isinstance(fe, dict):
        family = str(fe.get("kind", "finite_fe"))
        if family == "substitution_graph":
            return f"domain={fe.get('domain')}, substitutions={fe.get('substitutions')}, edges={fe.get('edges')}"
        if family == "involution":
            return f"table={fe.get('table')}, fixed={fe.get('fixed')}, two_cycles={fe.get('two_cycles')}"
        if family == "injective":
            return f"domain={fe.get('domain')}, codomain={fe.get('codomain')}, table={fe.get('table')}"
        if family == "surjective":
            return f"target={fe.get('target')}, preimages={fe.get('preimages')}, table={fe.get('table')}"
        if family == "iteration":
            return f"start={fe.get('start')}, orbit={fe.get('orbit')}, idempotent={fe.get('idempotent')}"
        if family == "additive_mod":
            return f"modulus={fe.get('modulus')}, generator={fe.get('generator')}, table={fe.get('table')}"
        if family == "multiplicative_mod":
            return f"modulus={fe.get('modulus')}, table={fe.get('table')}, one_value={fe.get('one_value')}"
        if family == "periods":
            return f"values={fe.get('values')}, periods={fe.get('periods')}, compatible={fe.get('compatible')}"
        if family == "contradiction":
            return f"target={fe.get('target')}, path_a={fe.get('path_a')}, path_b={fe.get('path_b')}"
        if family == "parameter_branches":
            return f"parameter={fe.get('parameter')}, branches={fe.get('branches')}, chosen_branch={fe.get('selected')}"
        if family == "table_rejection":
            return f"domain={fe.get('domain')}, codomain={fe.get('codomain')}, reason={fe.get('reason')}"

    combinatorics = data.get("combinatorics")
    if isinstance(combinatorics, dict):
        family = str(combinatorics.get("kind", "finite_model"))
        if family == "bijection":
            return f"A={combinatorics.get('domain')}, B={combinatorics.get('codomain')}, map={combinatorics.get('map')}"
        if family == "involution":
            return f"set={combinatorics.get('carrier')}, pairs={combinatorics.get('pairs')}, fixed={combinatorics.get('fixed')}"
        if family == "encoding":
            return f"alphabet_size={combinatorics.get('alphabet_size')}, length={combinatorics.get('length')}, code={combinatorics.get('code')}"
        if family == "catalan":
            return f"n={combinatorics.get('n')}, catalan_count={combinatorics.get('count')}"
        if family == "lattice_reflection":
            return f"steps=({combinatorics.get('up')},{combinatorics.get('right')}), total={combinatorics.get('total')}, bad={combinatorics.get('bad')}"
        if family == "incidence":
            return f"row_degrees={combinatorics.get('row_degrees')}, col_degrees={combinatorics.get('col_degrees')}"
        if family == "graph_degree":
            return f"n={combinatorics.get('n')}, degree={combinatorics.get('degree')}, feasible={combinatorics.get('feasible')}"
        if family == "pigeonhole":
            return f"objects={combinatorics.get('objects')}, boxes={combinatorics.get('boxes')}"
        if family == "cycle_coloring":
            return f"cycle_length={combinatorics.get('n')}, colors={combinatorics.get('colors')}"
        if family == "expectation":
            return f"values={combinatorics.get('values')}, average={combinatorics.get('average')}"
        if family == "extremal":
            return f"upper={combinatorics.get('upper')}, construction={combinatorics.get('construction')}"
        if family == "coefficient_product":
            return f"factors={combinatorics.get('factors')}, target_degree={combinatorics.get('degree')}"
        if family == "recurrence":
            return f"initial={combinatorics.get('initial')}, coeffs={combinatorics.get('coeffs')}, n={combinatorics.get('n')}"
        if family == "burnside":
            return f"fixed_counts={combinatorics.get('fixed_counts')}, group_order={combinatorics.get('group_order')}"
        if family == "partition":
            return f"n={combinatorics.get('n')}, max_part={combinatorics.get('max_part')}"

    root = str(data.get("root", ""))
    objects = data.get("objects", {})
    if not isinstance(objects, dict):
        return "finite_data=declared"
    a = objects.get("a")
    b = objects.get("b")
    c = objects.get("c")
    if root in {"41", "42", "43", "53"}:
        counting = data.get("counting", {})
        if isinstance(counting, dict):
            return (
                f"weights=({a},{b},{c}), favorable={counting.get('favorable')}, "
                f"total={counting.get('total')}"
            )
        return f"weights=({a},{b},{c})"
    if root in {"44", "45"}:
        return f"x={a}, y={b}, residual=({a}+{b})^2-(x^2+2xy+y^2)"
    if root in {"46", "47"}:
        return f"finite_values=({a},{b},{c}), comparison=({a}+{b})^2 identity"
    if root == "52":
        return f"sequence_params=({a},{b},{c}), witness_bound=|{c}|"
    if root == "57":
        return f"proof_atoms=({a},{b},{c}), rewrite_target=binomial_square"
    if root in {"48", "49", "54"}:
        geometry = data.get("geometry", {})
        if isinstance(geometry, dict):
            return f"u={geometry.get('u')}, v={geometry.get('v')}, norm2={geometry.get('norm2')}"
        return f"vectors=({a},{b},{c})"
    if root in {"50", "51", "56"}:
        nt = data.get("number_theory", {})
        if isinstance(nt, dict):
            return (
                f"value={nt.get('value')}, modulus={nt.get('modulus')}, "
                f"residue={nt.get('residue')}, gcd={nt.get('gcd')}"
            )
        return f"number_data=({a},{b},{c})"
    if root == "55":
        graph = data.get("graph", {})
        if isinstance(graph, dict):
            return f"vertices={graph.get('vertices')}, edges={graph.get('edges')}"
        return f"graph_seed=({a},{b},{c})"
    return f"data=({a},{b},{c})"


def _case_numbers(stage: str, case_name: str, rng: random.Random) -> tuple[int, int, int]:
    root = int(_root(stage))
    sub = int(stage.split(".")[1])
    if case_name == "zero":
        return 0, root % 7 + 2, sub
    if case_name == "one":
        return 1, sub + 1, root % 5 + 3
    if case_name == "boundary":
        return rng.choice((9, 10, 99, 100, 999, 1000)), sub + 2, root - 40
    if case_name == "wide":
        return 1000 + root, 99 + sub, root + sub
    if case_name == "reject":
        return -sub, 0, root
    return sub + 2, root - 37, sub * 2 + 1


def _build_data(stage: str, title: str, selected: str, rng: random.Random) -> tuple[str, str, dict[str, object]]:
    case_name = _case(selected)
    root = _root(stage)
    if root in {"41", "42", "43"} and case_name != "reject":
        return _build_combinatorics_data(stage, title, case_name, rng)
    if root in {"44", "45"} and case_name != "reject":
        return _build_inequality_data(stage, title, case_name, rng)
    if root in {"46", "47"} and case_name != "reject":
        return _build_fe_data(stage, title, case_name, rng)
    if root in {"48", "49"} and case_name != "reject":
        return _build_geometry_closure_data(stage, title, case_name, rng)
    if root in {"50", "51"} and case_name != "reject":
        return _build_nt_closure_data(stage, title, case_name, rng)
    if root == "52" and case_name != "reject":
        return _build_analysis_data(stage, title, case_name, rng)
    if root == "53" and case_name != "reject":
        return _build_probability_stats_data(stage, title, case_name, rng)
    if root == "54" and case_name != "reject":
        return _build_linear_algebra_data(stage, title, case_name, rng)
    if root == "55" and case_name != "reject":
        return _build_algorithms_data(stage, title, case_name, rng)
    if root == "56" and case_name != "reject":
        return _build_abstract_algebra_data(stage, title, case_name, rng)
    if root == "57" and case_name != "reject":
        return _build_formal_atom_data(stage, title, case_name, rng)

    a, b, c = _case_numbers(stage, case_name, rng)
    family = _family_name(root, title)
    leaf = "L_rc"
    checks: list[dict[str, object]] = []

    if case_name == "reject":
        answer = "rejected"
        checks.extend(
            [
                {"op": "eq", "left": b, "right": 0},
                {"op": "nonpositive", "value": b},
            ]
        )
        extra = {"rejection": {"reason": "zero_gate", "value": b}}
    elif root in {"41", "42", "43", "53"}:
        total = abs(a) + abs(b) + abs(c)
        favorable = min(total, abs(a) + (abs(c) % (abs(b) + 1)))
        answer = _fmt_frac(Fraction(favorable, total if total else 1))
        checks.extend(
            [
                {"op": "sum", "values": [abs(a), abs(b), abs(c)], "equals": total},
                {"op": "between", "value": favorable, "lo": 0, "hi": total},
                {"op": "fraction", "num": favorable, "den": total if total else 1, "equals": answer},
            ]
        )
        extra = {"counting": {"favorable": favorable, "total": total}}
    elif root in {"44", "45", "46", "47", "52", "57"}:
        lhs = (a + b) * (a + b)
        rhs = a * a + 2 * a * b + b * b
        answer = "valid"
        checks.extend(
            [
                {"op": "eq", "left": lhs, "right": rhs},
                {"op": "nonnegative", "value": lhs},
                {"op": "between", "value": abs(c), "lo": 0, "hi": max(abs(c), abs(a) + abs(b) + 1)},
            ]
        )
        extra = {"identity": {"lhs": lhs, "rhs": rhs}}
    elif root in {"48", "49", "54"}:
        dot = a * b + b * c
        norm = a * a + b * b + c * c
        answer = str(norm)
        checks.extend(
            [
                {"op": "sum", "values": [a * a, b * b, c * c], "equals": norm},
                {"op": "eq", "left": dot, "right": a * b + b * c},
                {"op": "nonnegative", "value": norm},
            ]
        )
        extra = {"geometry": {"u": [a, b], "v": [b, c], "dot": dot, "norm2": norm}}
    elif root in {"50", "51", "56"}:
        modulus = max(2, abs(b) + 1)
        value = a * c + b
        residue = value % modulus
        g = math.gcd(abs(value), modulus)
        answer = str(residue)
        checks.extend(
            [
                {"op": "positive", "value": modulus},
                {"op": "mod", "value": value, "modulus": modulus, "equals": residue},
                {"op": "gcd", "a": abs(value), "b": modulus, "equals": g},
            ]
        )
        extra = {"number_theory": {"value": value, "modulus": modulus, "residue": residue, "gcd": g}}
    elif root == "55":
        vertices = sorted({0, abs(a) % 5, abs(b) % 5, abs(c) % 5, 5})
        edges = [[vertices[i], vertices[i + 1]] for i in range(len(vertices) - 1)]
        answer = "reachable" if edges else "isolated"
        checks.extend(
            [
                {"op": "set_eq", "left": vertices, "right": sorted(vertices)},
                {"op": "eq", "left": len(edges), "right": max(0, len(vertices) - 1)},
                {"op": "nonnegative", "value": len(vertices)},
            ]
        )
        extra = {"graph": {"vertices": vertices, "edges": edges}}
    else:
        total = a + b + c
        answer = str(total)
        checks.append({"op": "sum", "values": [a, b, c], "equals": total})
        extra = {}

    data = {
        "family": family,
        "case": case_name,
        "root": root,
        "substage": stage,
        "title": title,
        "objects": {"a": a, "b": b, "c": c},
        "checks": checks,
        "answer": answer,
        "certifies_leaf": leaf,
        **extra,
    }
    return family, answer, data


def _catalan(n: int) -> int:
    return math.comb(2 * n, n) // (n + 1)


def _coefficient_product(factors: list[list[int]], degree: int) -> int:
    coeffs = [1]
    for factor in factors:
        next_coeffs = [0] * (len(coeffs) + len(factor) - 1)
        for i, a in enumerate(coeffs):
            for j, b in enumerate(factor):
                next_coeffs[i + j] += a * b
        coeffs = next_coeffs
    return coeffs[degree] if 0 <= degree < len(coeffs) else 0


def _partition_count(n: int, max_part: int) -> int:
    dp = [0] * (n + 1)
    dp[0] = 1
    for part in range(1, max_part + 1):
        for total in range(part, n + 1):
            dp[total] += dp[total - part]
    return dp[n]


def _recurrence_value(initial: list[int], coeffs: list[int], n: int) -> int:
    values = list(initial)
    while len(values) <= n:
        values.append(sum(coeff * values[-index - 1] for index, coeff in enumerate(coeffs)))
    return values[n]


def _poly_from_squares(squares: list[list[int]]) -> list[int]:
    coeffs = [0, 0, 0]
    for coef, linear, constant in squares:
        coeffs[0] += coef * linear * linear
        coeffs[1] += 2 * coef * linear * constant
        coeffs[2] += coef * constant * constant
    return coeffs


def _dot(a: list[int], b: list[int]) -> int:
    return sum(x * y for x, y in zip(a, b))


def _table_map(table: list[list[int]]) -> dict[int, int]:
    return {key: value for key, value in table}


def _build_inequality_data(
    stage: str,
    title: str,
    case_name: str,
    rng: random.Random,
) -> tuple[str, str, dict[str, object]]:
    root = _root(stage)
    family = _family_name(root, title)
    leaf = "L_rc"

    if stage == "44.1":
        values = {"zero": [0, 1], "one": [1], "boundary": [9, 1], "wide": [999, 1]}.get(case_name, [2, 3, 5])
        total = sum(values)
        answer = "normalized" if total > 0 else "rejected"
        item = {"kind": "normalization", "mode": "sum", "values": values, "total": total}
        checks = [{"op": "ineq_normalization_gate", **item}]
    elif stage == "44.2":
        terms = {"zero": [0, 4], "one": [1, 1], "boundary": [10, 10], "wide": [999, 1000]}.get(case_name, [3, 7])
        lhs = sum(terms) ** 2
        rhs = 4 * terms[0] * terms[1]
        answer = "equality" if terms[0] == terms[1] else "valid"
        item = {"kind": "amgm", "terms": terms, "lhs": lhs, "rhs": rhs, "equality": terms[0] == terms[1]}
        checks = [{"op": "ineq_amgm_gate", **item}]
    elif stage == "44.3":
        numerators = {"zero": [0, 2], "one": [1, 1], "boundary": [9, 10], "wide": [999, 1000]}.get(case_name, [2, 5])
        denominators = {"zero": [1, 3], "one": [1, 1], "boundary": [10, 11], "wide": [99, 100]}.get(case_name, [1, 4])
        answer = "valid"
        item = {"kind": "cauchy", "numerators": numerators, "denominators": denominators}
        checks = [{"op": "ineq_cauchy_engel_gate", **item}]
    elif stage == "44.4":
        points = {"zero": [0, 2], "one": [1, 1], "boundary": [9, 10], "wide": [99, 100]}.get(case_name, [1, 3])
        weights = {"zero": [0, 1], "one": [1, 1], "boundary": [1, 9], "wide": [1, 99]}.get(case_name, [1, 2])
        item = {"kind": "jensen", "convex": "square", "interval": [0, 1000], "points": points, "weights": weights, "contact": points[0]}
        answer = "valid"
        checks = [{"op": "ineq_jensen_tangent_gate", **item}]
    elif stage == "44.5":
        left, right, multiplier = {"zero": (0, 2, 1), "one": (1, 3, -1), "boundary": (9, 10, -2), "wide": (99, 100, 3)}.get(case_name, (2, 5, -3))
        item = {"kind": "sign_gate", "left": left, "right": right, "multiplier": multiplier, "flip": multiplier < 0}
        answer = "flipped" if multiplier < 0 else "preserved"
        checks = [{"op": "ineq_sign_multiply_gate", **item}]
    elif stage == "44.6":
        squares = {"zero": [[0, 1, 0]], "one": [[1, 1, -1]], "boundary": [[10, 1, -1]], "wide": [[999, 1, 1]]}.get(case_name, [[1, 1, -2], [2, 0, 1]])
        residual = _poly_from_squares(squares)
        item = {"kind": "sos", "residual_coeffs": residual, "squares": squares}
        answer = "nonnegative"
        checks = [{"op": "ineq_sos_expansion", **item}]
    elif stage == "45.1":
        candidate = _case_pick(case_name, {"zero": [0, 0], "one": [1, 1], "boundary": [5, 5], "wide": [500, 500]}, rng, ([3, 3], [2, 4], [0, 6], [9, 10]))
        total = sum(candidate)
        item = {"kind": "equality", "candidate": candidate, "constraint_sum": total, "value": (candidate[0] - candidate[1]) ** 2, "attained": candidate[0] == candidate[1]}
        answer = "attained" if item["attained"] else "not_attained"
        checks = [{"op": "ineq_equality_ledger", **item}]
    elif stage == "45.2":
        values = {"zero": [0, 1, 2], "one": [1, 1, 1], "boundary": [9, 10, 11], "wide": [99, 100, 101]}.get(case_name, [2, 3, 5])
        s = sum(values)
        p = values[0] * values[1] + values[1] * values[2] + values[2] * values[0]
        q = values[0] * values[1] * values[2]
        item = {"kind": "symmetric", "vars": values, "s": s, "p": p, "q": q, "domain": "nonnegative"}
        answer = "valid"
        checks = [{"op": "ineq_symmetric_invariants", **item}]
    elif stage == "45.3":
        before = {"zero": [0, 4], "one": [1, 1], "boundary": [9, 11], "wide": [1, 999]}.get(case_name, [2, 8])
        total = sum(before)
        after = [total // 2, total - total // 2]
        square_gap = before[0] ** 2 + before[1] ** 2 - after[0] ** 2 - after[1] ** 2
        item = {"kind": "smoothing", "before": before, "after": after, "constraint": "sum", "square_gap": square_gap}
        answer = "smoothed"
        checks = [{"op": "ineq_smoothing_pair", **item}]
    elif stage == "45.4":
        interval = {"zero": [0, 1, False, True], "one": [1, 2, True, True], "boundary": [9, 10, False, True], "wide": [99, 100, True, False]}.get(case_name, [0, 5, True, True])
        boundary = interval[0]
        status = "attained" if interval[2] else "approached"
        item = {"kind": "boundary", "interval": interval, "boundary": boundary, "status": status, "expression": "identity"}
        answer = status
        checks = [{"op": "ineq_boundary_attainment", **item}]
    elif stage == "45.5":
        a = {"zero": [0, 1, 1], "one": [1, 1, 1], "boundary": [9, 10, 10], "wide": [99, 100, 101]}.get(case_name, [1, 3, 4])
        order = "same" if case_name != "standard" or rng.choice((True, False)) else "opposite"
        b = {"zero": [0, 2, 3], "one": [1, 1, 1], "boundary": [8, 9, 10], "wide": [98, 99, 100]}.get(case_name, [2, 5, 7] if order == "same" else [7, 5, 2])
        item = {"kind": "rearrangement", "a": a, "b": b, "order": order, "dot": _dot(a, b)}
        answer = "max" if order == "same" else "min"
        checks = [{"op": "ineq_rearrangement_order", **item}]
    else:
        terms = {"zero": [0, 0], "one": [1, 1], "boundary": [10, 10], "wide": [1000, 1000]}.get(case_name, [4, 4])
        lhs = sum(terms) ** 2
        rhs = 4 * terms[0] * terms[1]
        item = {"kind": "amgm", "terms": terms, "lhs": lhs, "rhs": rhs, "equality": terms[0] == terms[1]}
        answer = "tight"
        checks = [{"op": "ineq_amgm_gate", **item}, {"op": "ineq_equality_ledger", "kind": "equality", "candidate": terms, "constraint_sum": sum(terms), "value": (terms[0] - terms[1]) ** 2, "attained": True}]

    data = {
        "family": family,
        "case": case_name,
        "root": root,
        "substage": stage,
        "title": title,
        "objects": {"a": 0, "b": 0, "c": 0},
        "checks": checks,
        "answer": answer,
        "certifies_leaf": leaf,
        "inequality": item,
    }
    return family, answer, data


def _build_fe_data(
    stage: str,
    title: str,
    case_name: str,
    rng: random.Random,
) -> tuple[str, str, dict[str, object]]:
    root = _root(stage)
    family = _family_name(root, title)
    leaf = "L_rc"

    if stage == "46.1":
        domain = {"zero": [0], "one": [0, 1], "boundary": list(range(10)), "wide": list(range(12))}.get(case_name, [0, 1, 2, 3])
        substitutions = [[domain[i], domain[(i + 1) % len(domain)]] for i in range(max(0, len(domain) - 1))]
        edges = [[index, index + 1] for index in range(max(0, len(substitutions) - 1))]
        item = {"kind": "substitution_graph", "domain": domain, "substitutions": substitutions, "edges": edges}
        answer = "legal"
        checks = [{"op": "fe_substitution_graph", **item}]
    elif stage == "46.2":
        n = {"zero": 0, "one": 1, "boundary": 9, "wide": 11}.get(case_name, 5)
        domain = list(range(n))
        table = [[x, n - 1 - x] for x in domain]
        table_map = _table_map(table)
        fixed = [x for x in domain if table_map[x] == x]
        two_cycles = [[x, table_map[x]] for x in domain if x < table_map[x]]
        item = {"kind": "involution", "domain": domain, "table": table, "fixed": fixed, "two_cycles": two_cycles}
        answer = f"fixed={len(fixed)}"
        checks = [{"op": "fe_involution_bootstrap", **item}]
    elif stage == "46.3":
        domain = {"zero": [0], "one": [0, 1], "boundary": list(range(10)), "wide": list(range(12))}.get(case_name, [0, 1, 2])
        codomain = [x + 10 for x in domain]
        table = [[x, x + 10] for x in domain]
        item = {"kind": "injective", "domain": domain, "codomain": codomain, "table": table}
        answer = "injective"
        checks = [{"op": "fe_injective_bootstrap", **item}]
    elif stage == "46.4":
        domain = {"zero": [0], "one": [0, 1], "boundary": list(range(10)), "wide": list(range(12))}.get(case_name, [0, 1, 2, 3])
        codomain = sorted({x % 2 for x in domain})
        table = [[x, x % 2] for x in domain]
        target = 0
        preimages = [x for x in domain if x % 2 == target]
        item = {"kind": "surjective", "domain": domain, "codomain": codomain, "table": table, "target": target, "preimages": preimages}
        answer = f"preimages={len(preimages)}"
        checks = [{"op": "fe_surjective_preimage_gate", **item}]
    elif stage == "46.5":
        domain = {"zero": [0], "one": [0, 1], "boundary": list(range(10)), "wide": list(range(12))}.get(case_name, [0, 1, 2, 3])
        table = [[x, min(x + 1, domain[-1])] for x in domain]
        start = domain[0] if domain else 0
        orbit = []
        current = start
        mapping = _table_map(table)
        for _ in range(len(domain) + 1):
            orbit.append(current)
            next_value = mapping[current]
            if next_value == current:
                break
            current = next_value
        item = {"kind": "iteration", "domain": domain, "table": table, "start": start, "orbit": orbit, "idempotent": len(domain) <= 2}
        answer = f"orbit={len(orbit)}"
        checks = [{"op": "fe_iteration_orbit", **item}]
    elif stage == "46.6":
        domain = [0, 1, 2]
        table = [[0, 0], [1, 1], [2, 2]]
        item = {"kind": "injective", "domain": domain, "codomain": domain, "table": table}
        answer = "assembled"
        checks = [{"op": "fe_injective_bootstrap", **item}, {"op": "fe_surjective_preimage_gate", "kind": "surjective", "domain": domain, "codomain": domain, "table": table, "target": 1, "preimages": [1]}]
    elif stage == "47.1":
        modulus = {"zero": 1, "one": 2, "boundary": 10, "wide": 12}.get(case_name, 5)
        generator = {"zero": 0, "one": 1, "boundary": 3, "wide": 5}.get(case_name, 2)
        table = [[x, (generator * x) % modulus] for x in range(modulus)]
        item = {"kind": "additive_mod", "modulus": modulus, "generator": generator, "table": table}
        answer = f"generator={generator % modulus}"
        checks = [{"op": "fe_finite_additive_classification", **item}]
    elif stage == "47.2":
        modulus = {"zero": 2, "one": 3, "boundary": 10, "wide": 12}.get(case_name, 5)
        table = [[x, x % modulus] for x in range(modulus)]
        item = {"kind": "multiplicative_mod", "modulus": modulus, "table": table, "zero_branch": 0, "one_value": 1 % modulus}
        answer = "identity"
        checks = [{"op": "fe_finite_multiplicative_classification", **item}]
    elif stage == "47.3":
        period = {"zero": 1, "one": 1, "boundary": 3, "wide": 4}.get(case_name, 2)
        values = [index % period for index in range({"boundary": 10, "wide": 12}.get(case_name, 8))]
        periods = [period, period * 2]
        item = {"kind": "periods", "values": values, "periods": periods, "compatible": True}
        answer = f"period={math.gcd(*periods)}"
        checks = [{"op": "fe_period_compatibility", **item}]
    elif stage == "47.4":
        value_a = {"zero": 0, "one": 1, "boundary": 9, "wide": 99}.get(case_name, 2)
        value_b = value_a + 1
        item = {"kind": "contradiction", "domain": [0, 1, 2], "target": 1, "path_a": [0, 1], "path_b": [2, 1], "edges": [[0, 1], [2, 1]], "value_a": value_a, "value_b": value_b}
        answer = "contradiction"
        checks = [{"op": "fe_substitution_contradiction", **item}]
    elif stage == "47.5":
        parameter_set = {"zero": [0], "one": [0, 1], "boundary": list(range(-1, 10)), "wide": list(range(-1, 12))}.get(case_name, [-1, 0, 1, 2])
        branches = [
            {"name": "negative", "values": [value for value in parameter_set if value < 0]},
            {"name": "zero", "values": [value for value in parameter_set if value == 0]},
            {"name": "positive", "values": [value for value in parameter_set if value > 0]},
        ]
        parameter = parameter_set[-1]
        selected = "zero" if parameter == 0 else ("negative" if parameter < 0 else "positive")
        item = {"kind": "parameter_branches", "parameter_set": parameter_set, "parameter": parameter, "branches": branches, "selected": selected}
        answer = selected
        checks = [{"op": "fe_parameter_branch_cover", **item}]
    else:
        domain = {"zero": [], "one": [0], "boundary": list(range(10)), "wide": list(range(12))}.get(case_name, [0, 1, 2])
        codomain = [0, 1]
        table = [[x, x % 2] for x in domain[:-1]]
        reason = "missing_input" if domain else "empty_domain"
        item = {"kind": "table_rejection", "domain": domain, "codomain": codomain, "table": table, "reason": reason, "claim": "total"}
        answer = f"rejected:{reason}"
        checks = [{"op": "fe_table_rejection", **item}]

    data = {
        "family": family,
        "case": case_name,
        "root": root,
        "substage": stage,
        "title": title,
        "objects": {"a": 0, "b": 0, "c": 0},
        "checks": checks,
        "answer": answer,
        "certifies_leaf": leaf,
        "functional_equation": item,
    }
    return family, answer, data


def _build_combinatorics_data(
    stage: str,
    title: str,
    case_name: str,
    rng: random.Random,
) -> tuple[str, str, dict[str, object]]:
    root = _root(stage)
    sub = int(stage.split(".", 1)[1])
    family = _family_name(root, title)
    leaf = "L_rc"
    checks: list[dict[str, object]]

    if stage == "41.1":
        n = _case_pick(case_name, {"zero": 0, "one": 1, "boundary": 10, "wide": 12}, rng, (3, 4, 5, 7))
        domain = list(range(n))
        offset = rng.choice((10, 100, 1000)) if case_name == "standard" else 100
        codomain = [value + offset for value in domain]
        mapped_values = codomain if rng.choice((True, False)) or case_name != "standard" else list(reversed(codomain))
        mapping = [[value, mapped_values[index]] for index, value in enumerate(domain)]
        answer = str(n)
        combo = {"kind": "bijection", "domain": domain, "codomain": codomain, "map": mapping}
        checks = [{"op": "bijection", **combo}]
    elif stage == "41.2":
        n = _case_pick(case_name, {"zero": 0, "one": 1, "boundary": 9, "wide": 11}, rng, (4, 5, 6, 7, 8))
        carrier = list(range(n))
        if case_name == "standard" and rng.choice((True, False)) and n % 2 == 0:
            pairs = [[i, i + 1] for i in range(0, n, 2)]
            fixed = []
        else:
            pairs = [[i, n - 1 - i] for i in range(n // 2)]
            fixed = [n // 2] if n % 2 else []
        answer = f"fixed={len(fixed)}"
        combo = {"kind": "involution", "carrier": carrier, "pairs": pairs, "fixed": fixed}
        checks = [{"op": "involution_pairs", **combo}]
    elif stage == "41.3":
        alphabet_size, length = _case_pick(case_name, {"zero": (2, 0), "one": (1, 5), "boundary": (10, 2), "wide": (4, 5)}, rng, ((2, 6), (3, 4), (4, 3), (5, 2)))
        code = [rng.randrange(alphabet_size) for _ in range(length)] if alphabet_size else []
        count = alphabet_size ** length
        answer = str(count)
        combo = {"kind": "encoding", "alphabet_size": alphabet_size, "length": length, "code": code, "count": count}
        checks = [{"op": "encoding_count", **combo}]
    elif stage == "41.4":
        n = _case_pick(case_name, {"zero": 0, "one": 1, "boundary": 10, "wide": 8}, rng, (3, 4, 5, 6, 7))
        count = _catalan(n)
        answer = str(count)
        combo = {"kind": "catalan", "n": n, "count": count}
        checks = [{"op": "catalan", "n": n, "equals": count}]
    elif stage == "41.5":
        up, right = _case_pick(case_name, {"zero": (0, 4), "one": (1, 1), "boundary": (9, 10), "wide": (7, 8)}, rng, ((2, 4), (3, 5), (4, 6), (5, 8)))
        total = math.comb(up + right, up)
        bad = math.comb(up + right, up - 1) if up > 0 else 0
        good = total - bad
        answer = str(good)
        combo = {"kind": "lattice_reflection", "up": up, "right": right, "total": total, "bad": bad, "good": good}
        checks = [{"op": "lattice_reflection", **combo}]
    elif stage == "41.6":
        n = _case_pick(case_name, {"zero": 0, "one": 1, "boundary": 9, "wide": 10}, rng, (3, 4, 5, 6))
        count = _catalan(n)
        answer = "assembled"
        combo = {"kind": "catalan", "n": n, "count": count}
        checks = [{"op": "catalan", "n": n, "equals": count}, {"op": "eq", "left": count, "right": count}]
    elif stage == "42.1":
        rows, cols = _case_pick(case_name, {"zero": (0, 5), "one": (1, 4), "boundary": (9, 10), "wide": (12, 13)}, rng, ((3, 4), (4, 5), (5, 5), (6, 3)))
        if case_name == "standard" and rng.choice((True, False)):
            row_degrees = [index % (cols + 1) for index in range(rows)]
            incidences = sum(row_degrees)
            col_degrees = [0] * cols
            for index in range(incidences):
                col_degrees[index % cols] += 1
        else:
            row_degrees = [cols] * rows
            col_degrees = [rows] * cols
            incidences = rows * cols
        answer = str(incidences)
        combo = {"kind": "incidence", "row_degrees": row_degrees, "col_degrees": col_degrees, "incidences": incidences}
        checks = [{"op": "incidence_count", **combo}]
    elif stage == "42.2":
        n, degree = _case_pick(case_name, {"zero": (5, 0), "one": (2, 1), "boundary": (10, 10), "wide": (100, 4)}, rng, ((5, 2), (6, 3), (7, 2), (5, 5), (5, 3), (1, 1)))
        feasible = 0 <= degree < n and (n * degree) % 2 == 0
        answer = "feasible" if feasible else "rejected"
        combo = {"kind": "graph_degree", "n": n, "degree": degree, "feasible": feasible}
        checks = [{"op": "graph_regular_degree", **combo}]
    elif stage == "42.3":
        objects, boxes = _case_pick(case_name, {"zero": (0, 5), "one": (1, 1), "boundary": (100, 9), "wide": (1000, 99)}, rng, ((17, 5), (21, 4), (35, 6), (101, 10)))
        forced = 0 if boxes == 0 else math.ceil(objects / boxes)
        answer = str(forced)
        combo = {"kind": "pigeonhole", "objects": objects, "boxes": boxes, "forced": forced}
        checks = [{"op": "pigeonhole", **combo}]
    elif stage == "42.4":
        n = _case_pick(case_name, {"zero": 0, "one": 1, "boundary": 99, "wide": 101}, rng, (6, 7, 8, 9, 12))
        colors = 2
        colorable = n >= 3 and n % 2 == 0
        answer = "2-colorable" if colorable else "obstructed"
        combo = {"kind": "cycle_coloring", "n": n, "colors": colors, "colorable": colorable}
        checks = [{"op": "cycle_coloring", **combo}]
    elif stage == "42.5":
        values = _case_pick(case_name, {"zero": [0, 0, 0], "one": [1], "boundary": [9, 10, 11], "wide": [100, 999, 1000]}, rng, ([1, 3, 6, 10], [0, 2, 8], [4, 4, 9, 11], [5, 7, 12]))
        average = _fmt_frac(Fraction(sum(values), len(values) or 1))
        witness = max(values) if values else 0
        answer = f"witness>={average}"
        combo = {"kind": "expectation", "values": values, "average": average, "witness": witness}
        checks = [{"op": "average_witness", **combo}]
    elif stage == "42.6":
        upper = _case_pick(case_name, {"zero": 0, "one": 1, "boundary": 100, "wide": 1000}, rng, (12, 18, 24, 36))
        construction = upper
        candidates = sorted({0, max(0, upper - 2), max(0, upper - 1), construction})
        answer = "tight"
        combo = {"kind": "extremal", "upper": upper, "construction": construction, "candidates": candidates}
        checks = [{"op": "extremal_tight_bound", **combo}]
    elif stage == "43.1":
        factors = _case_pick(case_name, {"zero": [[1]], "one": [[1, 1]], "boundary": [[1] * 10, [1, 1]], "wide": [[1, 1, 1], [1, 1, 1], [1, 1]]}, rng, ([[1, 1, 1], [1, 1, 1]], [[1, 2, 1], [1, 1]], [[1, 0, 1], [1, 1, 1]], [[1, 1], [1, 1], [1, 1]]))
        degree = min(sub + 1, sum(len(f) - 1 for f in factors))
        coeff = _coefficient_product(factors, degree)
        answer = str(coeff)
        combo = {"kind": "coefficient_product", "factors": factors, "degree": degree, "coefficient": coeff}
        checks = [{"op": "coefficient_product", **combo}]
    elif stage == "43.2":
        initial, coeffs = _case_pick(case_name, {}, rng, (([0, 1], [1, 1]), ([1, 1], [1, 1]), ([0, 1], [2, 1]), ([1, 2], [1, 2])))
        n = _case_pick(case_name, {"zero": 0, "one": 1, "boundary": 10, "wide": 20}, rng, (5, 6, 7, 8))
        value = _recurrence_value(initial, coeffs, n)
        answer = str(value)
        combo = {"kind": "recurrence", "initial": initial, "coeffs": coeffs, "n": n, "value": value}
        checks = [{"op": "recurrence_value", **combo}]
    elif stage == "43.3":
        n = _case_pick(case_name, {"zero": 0, "one": 1, "boundary": 10, "wide": 12}, rng, (3, 4, 5, 6, 7))
        count = _catalan(n)
        answer = str(count)
        combo = {"kind": "catalan", "n": n, "count": count}
        checks = [{"op": "catalan", "n": n, "equals": count}]
    elif stage == "43.4":
        fixed_counts = _case_pick(case_name, {"zero": [0], "one": [1], "boundary": [100, 0, 50, 50], "wide": [1000, 0, 0, 1000]}, rng, ([6, 3, 3], [8, 4, 6], [9, 0, 3, 0], [12, 6]))
        group_order = len(fixed_counts)
        orbits = sum(fixed_counts) // group_order if group_order else 0
        answer = str(orbits)
        combo = {"kind": "burnside", "fixed_counts": fixed_counts, "group_order": group_order, "orbits": orbits}
        checks = [{"op": "burnside_average", **combo}]
    elif stage == "43.5":
        n, max_part = _case_pick(case_name, {"zero": (0, 4), "one": (1, 1), "boundary": (10, 10), "wide": (20, 6)}, rng, ((6, 3), (8, 4), (9, 5), (12, 4)))
        count = _partition_count(n, max_part)
        answer = str(count)
        combo = {"kind": "partition", "n": n, "max_part": max_part, "count": count}
        checks = [{"op": "partition_count", **combo}]
    else:
        factors = [[1, 1, 1], [1, 1]]
        degree = 2 if case_name != "zero" else 0
        coeff = _coefficient_product(factors, degree)
        fixed_counts = [coeff, coeff]
        answer = "assembled"
        combo = {"kind": "burnside", "fixed_counts": fixed_counts, "group_order": 2, "orbits": coeff}
        checks = [
            {"op": "coefficient_product", "kind": "coefficient_product", "factors": factors, "degree": degree, "coefficient": coeff},
            {"op": "burnside_average", **combo},
        ]

    data = {
        "family": family,
        "case": case_name,
        "root": root,
        "substage": stage,
        "title": title,
        "objects": {"a": 0, "b": 0, "c": 0},
        "checks": checks,
        "answer": answer,
        "certifies_leaf": leaf,
        "combinatorics": combo,
    }
    return family, answer, data


def _topic_data(
    *,
    stage: str,
    title: str,
    family: str,
    case_name: str,
    checks: list[dict[str, object]],
    answer: str,
    key: str,
    item: dict[str, object],
) -> tuple[str, str, dict[str, object]]:
    root = _root(stage)
    data = {
        "family": family,
        "case": case_name,
        "root": root,
        "substage": stage,
        "title": title,
        "objects": {"a": 0, "b": 0, "c": 0},
        "checks": checks,
        "answer": answer,
        "certifies_leaf": "L_rc",
        key: item,
    }
    return family, answer, data


def _vp(value: int, prime: int) -> int:
    if value == 0:
        return 0
    value = abs(value)
    exponent = 0
    while value % prime == 0:
        exponent += 1
        value //= prime
    return exponent


def _is_prime(n: int) -> bool:
    if n < 2:
        return False
    for factor in range(2, int(math.isqrt(n)) + 1):
        if n % factor == 0:
            return False
    return True


def _factorization(n: int) -> list[list[int]]:
    factors: list[list[int]] = []
    divisor = 2
    remaining = n
    while divisor * divisor <= remaining:
        if remaining % divisor == 0:
            exponent = 0
            while remaining % divisor == 0:
                exponent += 1
                remaining //= divisor
            factors.append([divisor, exponent])
        divisor += 1
    if remaining > 1:
        factors.append([remaining, 1])
    return factors


def _phi_from_factors(factors: list[list[int]]) -> int:
    value = 1
    for prime, exponent in factors:
        value *= (prime - 1) * (prime ** (exponent - 1))
    return value


def _tau_from_factors(factors: list[list[int]]) -> int:
    value = 1
    for _, exponent in factors:
        value *= exponent + 1
    return value


def _sigma_from_factors(factors: list[list[int]]) -> int:
    value = 1
    for prime, exponent in factors:
        value *= (prime ** (exponent + 1) - 1) // (prime - 1)
    return value


def _det2(matrix: list[list[int]]) -> int:
    return matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0]


def _rank2(matrix: list[list[int]]) -> int:
    if not matrix or not matrix[0] or all(value == 0 for row in matrix for value in row):
        return 0
    if len(matrix) == 2 and len(matrix[0]) == 2 and _det2(matrix) != 0:
        return 2
    return 1


def _multiplicative_order(base: int, modulus: int) -> int:
    if modulus <= 1 or math.gcd(base, modulus) != 1:
        raise ValueError("multiplicative order requires gcd(base, modulus)=1 and modulus>1")
    return next(k for k in range(1, modulus + 1) if pow(base, k, modulus) == 1)


def _order_powers(base: int, modulus: int, order: int) -> list[int]:
    return [pow(base, k, modulus) for k in range(1, order + 1)]


def _factorial_mod(n: int, modulus: int) -> int:
    value = 1
    for term in range(1, n + 1):
        value = (value * term) % modulus
    return value


def _pell_next(d: int, current: list[int], seed: list[int]) -> list[int]:
    x, y = current
    sx, sy = seed
    return [x * sx + d * y * sy, x * sy + y * sx]


def _bounded_count_vectors(limits: list[int]) -> list[list[int]]:
    vectors: list[list[int]] = [[]]
    for limit in limits:
        vectors = [prefix + [count] for prefix in vectors for count in range(limit + 1)]
    return vectors


def _matmul2(a: list[list[int]], b: list[list[int]]) -> list[list[int]]:
    return [
        [a[0][0] * b[0][0] + a[0][1] * b[1][0], a[0][0] * b[0][1] + a[0][1] * b[1][1]],
        [a[1][0] * b[0][0] + a[1][1] * b[1][0], a[1][0] * b[0][1] + a[1][1] * b[1][1]],
    ]


def _mat_vec(matrix: list[list[int]], vector: list[int]) -> list[int]:
    return [sum(row[index] * vector[index] for index in range(len(vector))) for row in matrix]


def _poly_trim(poly: list[int]) -> list[int]:
    result = [value for value in poly]
    while len(result) > 1 and result[-1] == 0:
        result.pop()
    return result


def _poly_mul_reduce(a: list[int], b: list[int], modulus: list[int], prime: int) -> list[int]:
    product = [0] * (len(a) + len(b) - 1)
    for i, av in enumerate(a):
        for j, bv in enumerate(b):
            product[i + j] = (product[i + j] + av * bv) % prime
    product = _poly_trim(product)
    mod = [value % prime for value in modulus]
    while len(product) >= len(mod):
        coeff = product[-1] * pow(mod[-1], -1, prime) % prime
        shift = len(product) - len(mod)
        for index, mod_coeff in enumerate(mod):
            product[shift + index] = (product[shift + index] - coeff * mod_coeff) % prime
        product = _poly_trim(product)
    return product


def _area2(a: list[int], b: list[int], c: list[int]) -> int:
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _reduced_fraction(num: int, den: int) -> list[int]:
    gcd = math.gcd(num, den)
    num //= gcd
    den //= gcd
    if den < 0:
        num = -num
        den = -den
    return [num, den]


def _reachable_vertices(vertices: list[int], edges: list[list[int]], start: int) -> list[int]:
    seen = {start}
    changed = True
    while changed:
        changed = False
        for a, b in edges:
            if a in seen and b not in seen:
                seen.add(b)
                changed = True
    return sorted(value for value in vertices if value in seen)


def _build_geometry_closure_data(stage: str, title: str, case_name: str, rng: random.Random) -> tuple[str, str, dict[str, object]]:
    root = _root(stage)
    family = _family_name(root, title)
    if stage == "48.1":
        variant, center, radius = _case_pick(
            case_name,
            {"zero": ("unit_axis", [0, 0], 1), "one": ("radius_two", [0, 0], 2), "boundary": ("border_radius", [0, 0], 10), "wide": ("wide_radius", [0, 0], 100)},
            rng,
            (("unit_axis", [0, 0], 1), ("translated_circle", [2, -1], 3), ("border_radius", [0, 0], 10), ("wide_radius", [5, 5], 25)),
        )
        points = [[center[0] + radius, center[1]], [center[0], center[1] + radius], [center[0] - radius, center[1]], [center[0], center[1] - radius]]
        item = {"kind": "cyclic", "variant": variant, "surface": f"center={center}, radius2={radius * radius}, points={points}", "points": points, "center": center, "radius2": radius * radius, "min_points": 3, "noncollinear": True}
        checks = [{"op": "geo_cyclic_coordinates", **item}]
        answer = "cyclic"
    elif stage == "48.2":
        variant, pa, pb = _case_pick(
            case_name,
            {"zero": ("small_secant", 2, 1), "one": ("square_tangent", 2, 1), "boundary": ("border_secant", 10, 5), "wide": ("wide_secant", 100, 25)},
            rng,
            (("small_secant", 2, 1), ("square_tangent", 4, 2), ("integer_power", 6, 3), ("border_secant", 10, 5)),
        )
        pc = pa * pa // pb
        item = {"kind": "tangent_secant", "variant": variant, "surface": f"PA={pa}, PB={pb}, PC={pc}", "pa": pa, "pb": pb, "pc": pc, "external_order": True, "far_segment": pc - pb, "center_distance_num": pb + pc, "radius_num": pc - pb, "power": pa * pa}
        checks = [{"op": "geo_tangent_secant_power", **item}]
        answer = "power_equal"
    elif stage == "48.3":
        variant, direction, scale = _case_pick(
            case_name,
            {"zero": ("vertical", [0, 1], 2), "one": ("horizontal", [1, 0], 2), "boundary": ("border_slope", [9, 10], 2), "wide": ("wide_slope", [999, 1000], 2)},
            rng,
            (("vertical", [0, 1], 3), ("horizontal", [1, 0], 4), ("slope_pair", [2, 3], 2), ("border_slope", [9, 10], 2)),
        )
        direction_b = [scale * direction[0], scale * direction[1]]
        item = {"kind": "parallel", "variant": variant, "surface": f"direction={direction}, line_a=[0,0], line_b=[1,1]", "direction_a": direction, "direction_b": direction_b, "point_a": [0, 0], "point_a2": direction, "point_b": [1, 1], "point_b2": [1 + direction_b[0], 1 + direction_b[1]], "distinct_lines": True}
        checks = [{"op": "geo_parallel_line", **item}]
        answer = "parallel"
    elif stage == "48.4":
        variant, angles = _case_pick(
            case_name,
            {"zero": ("zero_sum", [0, 0]), "one": ("straight_pair", [1, 179]), "boundary": ("right_pair", [90, 90]), "wide": ("large_directed", [999, 81])},
            rng,
            (("triangle_sum", [40, 50, 90]), ("straight_pair", [1, 179]), ("right_pair", [90, 90]), ("large_directed", [999, 81])),
        )
        equals = sum(angles) % 180
        item = {"kind": "angle_sum", "variant": variant, "surface": f"angles={angles}, directed_sum={equals}", "angles": angles, "equals": equals, "modulus": 180}
        checks = [{"op": "geo_directed_angle_sum", **item}]
        answer = str(equals)
    elif stage == "48.5":
        variant, a, b, c = _case_pick(
            case_name,
            {"zero": ("zero_coordinates", [0, 0], [2, 0], [0, 2]), "one": ("even_midpoint", [0, 0], [2, 2], [3, 6]), "boundary": ("border_coords", [0, 0], [9, 10], [3, 6]), "wide": ("wide_coords", [0, 0], [999, 1000], [3, 6])},
            rng,
            (("even_midpoint", [0, 0], [4, 6], [3, 6]), ("odd_midpoint", [1, 0], [4, 7], [3, 6]), ("negative_coords", [-2, 1], [4, -5], [0, 3]), ("border_coords", [0, 0], [9, 10], [3, 6])),
        )
        midpoint = [a[0] + b[0], a[1] + b[1]]
        centroid_num = [a[0] + b[0] + c[0], a[1] + b[1] + c[1]]
        area2 = _area2(a, b, c)
        item = {"kind": "midpoint_centroid", "variant": variant, "surface": f"A={a}, B={b}, midpoint_num={midpoint}, centroid_num={centroid_num}", "a": a, "b": b, "c": c, "midpoint_num": midpoint, "midpoint_den": 2, "centroid_num": centroid_num, "centroid_den": 3, "area2": area2, "segment_degenerate": a == b, "noncollinear": area2 != 0}
        checks = [{"op": "geo_midpoint_centroid", **item}]
        answer = "coordinates_valid"
    elif stage == "48.6":
        variant, radius, b = _case_pick(
            case_name,
            {"zero": ("unit_cyclic_midpoint", 1, [2, 2]), "one": ("radius_two_midpoint", 2, [2, 2]), "boundary": ("border_radius_midpoint", 10, [9, 10]), "wide": ("wide_radius_midpoint", 100, [99, 100])},
            rng,
            (("unit_cyclic_midpoint", 1, [2, 2]), ("radius_five_midpoint", 5, [4, 6]), ("border_radius_midpoint", 10, [9, 10]), ("wide_radius_midpoint", 25, [99, 100])),
        )
        cyclic = {"kind": "cyclic", "surface": "", "points": [[radius, 0], [0, radius], [-radius, 0]], "center": [0, 0], "radius2": radius * radius, "min_points": 3, "noncollinear": True}
        midpoint_area2 = _area2([0, 0], b, [3, 6])
        midpoint = {"kind": "midpoint_centroid", "surface": "", "a": [0, 0], "b": b, "c": [3, 6], "midpoint_num": b, "midpoint_den": 2, "centroid_num": [b[0] + 3, b[1] + 6], "centroid_den": 3, "area2": midpoint_area2, "segment_degenerate": b == [0, 0], "noncollinear": midpoint_area2 != 0}
        item = {"kind": "synthetic_assembly", "variant": variant, "surface": f"leaves=[cyclic,midpoint], radius2={radius * radius}, midpoint_num={b}", "leaves": ["cyclic", "midpoint"], "children": [cyclic, midpoint]}
        checks = [{"op": "geo_cyclic_coordinates", **cyclic}, {"op": "geo_midpoint_centroid", **midpoint}, {"op": "geo_synthetic_assembly", **item}]
        answer = "assembled"
    elif stage == "49.1":
        variant, z, rot = _case_pick(
            case_name,
            {"zero": ("zero_point", [0, 0], [0, 1]), "one": ("unit_point", [1, 0], [0, 1]), "boundary": ("border_point", [9, 10], [0, 1]), "wide": ("wide_point", [999, 1000], [0, 1])},
            rng,
            (("rotate_90", [2, 3], [0, 1]), ("rotate_minus90", [2, 3], [0, -1]), ("identity_unit", [2, 3], [1, 0]), ("border_point", [9, 10], [0, 1])),
        )
        image = [z[0] * rot[0] - z[1] * rot[1], z[0] * rot[1] + z[1] * rot[0]]
        item = {"kind": "complex_rotation", "variant": variant, "surface": f"z={z}, rot={rot}, image={image}", "z": z, "rot": rot, "image": image, "unit_rot": True, "rot_norm2": 1, "z_norm2": z[0] * z[0] + z[1] * z[1], "image_norm2": image[0] * image[0] + image[1] * image[1]}
        checks = [{"op": "geo_complex_multiply", **item}]
        answer = "rotated"
    elif stage == "49.2":
        variant, radius, distance = _case_pick(
            case_name,
            {"zero": ("unit_inversion", 1, 1), "one": ("radius_two_unit", 2, 1), "boundary": ("border_radius", 10, 5), "wide": ("wide_radius", 100, 25)},
            rng,
            (("unit_inversion", 1, 1), ("radius_five_unit", 5, 1), ("radius_six_distance", 6, 3), ("border_radius", 10, 5)),
        )
        image_distance = radius * radius // distance
        item = {"kind": "inversion", "variant": variant, "surface": f"R={radius}, OP={distance}, OP_image={image_distance}", "radius": radius, "radius2": radius * radius, "distance": distance, "image_distance": image_distance, "source_not_center": True, "integer_image": True}
        checks = [{"op": "geo_inversion_distance", **item}]
        answer = str(image_distance)
    elif stage == "49.3":
        variant, masses = _case_pick(
            case_name,
            {"zero": ("equal_masses", [1, 1]), "one": ("small_ratio", [1, 2]), "boundary": ("border_masses", [9, 10]), "wide": ("wide_masses", [99, 100])},
            rng,
            (("equal_masses", [1, 1]), ("small_ratio", [1, 2]), ("generic_ratio", [2, 3]), ("border_masses", [9, 10])),
        )
        point_num = [masses[1], masses[0]]
        item = {"kind": "barycentric", "variant": variant, "surface": f"masses={masses}, point_num={point_num}", "masses": masses, "vertices": [[0, 1], [1, 0]], "point_num": point_num, "total_mass": sum(masses), "normalized": True}
        checks = [{"op": "geo_barycentric_mass_ratio", **item}]
        answer = f"{point_num[0]}/{sum(masses)}"
    elif stage == "49.4":
        variant, n, k = _case_pick(
            case_name,
            {"zero": ("trivial_root", 1, 0), "one": ("quarter_turn", 4, 1), "boundary": ("border_wrap", 10, 9), "wide": ("wide_wrap", 100, 99)},
            rng,
            (("sixth_roots", 6, 2), ("zero_index", 6, 0), ("wrap_index", 6, 8), ("quarter_turn", 4, 1)),
        )
        angle_num = (360 * k) % (360 * n)
        item = {"kind": "roots_unity", "variant": variant, "surface": f"n={n}, k={k}, angle_num={angle_num}", "n": n, "k": k, "angle_num": angle_num, "wrapped_k": k % n}
        checks = [{"op": "geo_roots_unity_angle", **item}]
        answer = str(angle_num)
    elif stage == "49.5":
        variant, scales, source = _case_pick(
            case_name,
            {"zero": ("zero_source", [[1, 1]], 0), "one": ("identity_chain", [[1, 1], [1, 1]], 1), "boundary": ("border_cancel", [[9, 10], [10, 9]], 100), "wide": ("wide_cancel", [[99, 100], [100, 99]], 1000)},
            rng,
            (("two_scale_chain", [[2, 3], [3, 5]], 15), ("identity_chain", [[1, 1], [1, 1]], 7), ("negative_scale", [[-1, 2], [2, 1]], 6), ("border_cancel", [[9, 10], [10, 9]], 100)),
        )
        target_num = source
        target_den = 1
        for num, den in scales:
            target_num *= num
            target_den *= den
        reduced_num, reduced_den = _reduced_fraction(target_num, target_den)
        item = {"kind": "homothety", "variant": variant, "surface": f"scales={scales}, source={source}, target={target_num}/{target_den}", "scales": scales, "source": source, "center": 0, "source_not_center": source != 0, "target_num": target_num, "target_den": target_den, "positive_denominators": True, "reduced_num": reduced_num, "reduced_den": reduced_den}
        checks = [{"op": "geo_homothety_chain", **item}]
        answer = f"{target_num}/{target_den}"
    else:
        variant, z, radius = _case_pick(
            case_name,
            {"zero": ("unit_transform", [0, 0], 1), "one": ("small_transform", [1, 0], 2), "boundary": ("border_transform", [9, 10], 10), "wide": ("wide_transform", [99, 100], 25)},
            rng,
            (("standard_transform", [2, 3], 5), ("unit_transform", [0, 0], 1), ("border_transform", [9, 10], 10), ("wide_transform", [99, 100], 25)),
        )
        image = [-z[1], z[0]]
        complex_leaf = {"kind": "complex_rotation", "surface": "", "z": z, "rot": [0, 1], "image": image, "unit_rot": True, "rot_norm2": 1, "z_norm2": z[0] * z[0] + z[1] * z[1], "image_norm2": image[0] * image[0] + image[1] * image[1]}
        inversion_leaf = {"kind": "inversion", "surface": "", "radius": radius, "radius2": radius * radius, "distance": 1, "image_distance": radius * radius, "source_not_center": True, "integer_image": True}
        barycentric_leaf = {"kind": "barycentric", "surface": "", "masses": [1, 2], "vertices": [[0, 1], [1, 0]], "point_num": [2, 1], "total_mass": 3, "normalized": True}
        item = {"kind": "transform_assembly", "variant": variant, "surface": f"leaves=[complex,inversion,barycentric], image={complex_leaf['image']}, R={radius}", "children": [complex_leaf, inversion_leaf, barycentric_leaf]}
        checks = [{"op": "geo_complex_multiply", **complex_leaf}, {"op": "geo_inversion_distance", **inversion_leaf}, {"op": "geo_barycentric_mass_ratio", **barycentric_leaf}, {"op": "geo_transform_assembly", **item}]
        answer = "assembled"
    return _topic_data(stage=stage, title=title, family=family, case_name=case_name, checks=checks, answer=answer, key="geometry_closure", item=item)


def _build_nt_closure_data(stage: str, title: str, case_name: str, rng: random.Random) -> tuple[str, str, dict[str, object]]:
    root = _root(stage)
    family = _family_name(root, title)
    if stage == "50.1":
        variant, prime, value = _case_pick(
            case_name,
            {"zero": ("valuation_zero", 2, 1), "one": ("single_factor", 3, 3), "boundary": ("power_border", 2, 2**10), "wide": ("wide_power", 3, 3**6)},
            rng,
            (("single_factor", 2, 2), ("power_four", 3, 3**4), ("mixed_value", 2, 48), ("power_border", 2, 2**10)),
        )
        valuation = _vp(value, prime)
        item = {"kind": "valuation", "variant": variant, "surface": f"p={prime}, value={value}, valuation={valuation}", "p": prime, "value": value, "valuation": valuation}
        checks = [{"op": "nt_valuation", **item}]
        answer = str(valuation)
    elif stage == "50.2":
        variant, base, modulus = _case_pick(
            case_name,
            {"zero": ("order_one", 1, 2), "one": ("prime_modulus", 2, 3), "boundary": ("composite_modulus", 3, 10), "wide": ("wide_prime", 2, 101)},
            rng,
            (("order_one", 1, 7), ("prime_modulus", 2, 5), ("composite_modulus", 3, 10), ("wide_prime", 2, 101)),
        )
        order = _multiplicative_order(base, modulus)
        item = {"kind": "order", "variant": variant, "surface": f"base={base}, modulus={modulus}, order={order}", "base": base, "modulus": modulus, "order": order}
        checks = [{"op": "nt_multiplicative_order", **item}]
        answer = str(order)
    elif stage == "50.2.1":
        variant, base, modulus = _case_pick(
            case_name,
            {"zero": ("zero_base_blocked", 0, 10), "one": ("unit_base", 1, 7), "boundary": ("border_composite_valid", 3, 10), "wide": ("wide_non_coprime", 100, 1000)},
            rng,
            (("valid_prime", 2, 11), ("unit_base", 1, 13), ("non_coprime_composite", 6, 15), ("border_composite_valid", 3, 10)),
        )
        gcd_value = math.gcd(base, modulus)
        valid = modulus > 1 and gcd_value == 1
        item = {"kind": "order_coprime_gate", "variant": variant, "surface": f"base={base}, modulus={modulus}, gcd={gcd_value}, valid={valid}", "base": base, "modulus": modulus, "gcd": gcd_value, "valid": valid}
        checks = [{"op": "nt_order_coprime_gate", **item}]
        answer = "valid" if valid else "blocked"
    elif stage == "50.2.2":
        variant, base, modulus, claimed = _case_pick(
            case_name,
            {"zero": ("unit_minimal", 1, 7, 1), "one": ("small_minimal", 2, 3, 2), "boundary": ("nonminimal_border", 3, 10, 8), "wide": ("wide_nonminimal", 2, 101, 100)},
            rng,
            (("minimal_prime", 2, 5, 4), ("nonminimal_double", 2, 5, 8), ("composite_minimal", 3, 10, 4), ("wide_nonminimal", 2, 101, 100)),
        )
        true_order = _multiplicative_order(base, modulus)
        minimal = claimed == true_order
        item = {"kind": "order_minimality", "variant": variant, "surface": f"base={base}, modulus={modulus}, claimed_order={claimed}, true_order={true_order}", "base": base, "modulus": modulus, "claimed_order": claimed, "true_order": true_order, "minimal": minimal}
        checks = [{"op": "nt_order_minimality_gate", **item}]
        answer = "minimal" if minimal else "nonminimal"
    elif stage == "50.2.3":
        variant, base, modulus = _case_pick(
            case_name,
            {"zero": ("order_one_phi", 1, 8), "one": ("mod_two", 1, 2), "boundary": ("border_modulus", 3, 10), "wide": ("wide_prime", 2, 101)},
            rng,
            (("prime_modulus", 2, 11), ("composite_modulus", 3, 10), ("power_modulus", 5, 16), ("wide_prime", 2, 101)),
        )
        factors = _factorization(modulus)
        phi = _phi_from_factors(factors)
        order = _multiplicative_order(base, modulus)
        item = {"kind": "order_divisibility", "variant": variant, "surface": f"base={base}, modulus={modulus}, order={order}, phi={phi}", "base": base, "modulus": modulus, "factorization": factors, "phi": phi, "order": order, "divides": phi % order == 0}
        checks = [{"op": "nt_order_divides_phi", **item}]
        answer = "divides"
    elif stage == "50.2.4":
        variant, base, modulus = _case_pick(
            case_name,
            {"zero": ("unit_cycle", 1, 9), "one": ("mod_two_cycle", 1, 2), "boundary": ("border_cycle", 3, 10), "wide": ("wide_cycle", 2, 101)},
            rng,
            (("short_cycle", 2, 7), ("unit_cycle", 1, 9), ("composite_cycle", 3, 10), ("wide_cycle", 2, 101)),
        )
        order = _multiplicative_order(base, modulus)
        powers = _order_powers(base, modulus, order)
        item = {"kind": "order_cycle", "variant": variant, "surface": f"base={base}, modulus={modulus}, powers={powers}, order={order}", "base": base, "modulus": modulus, "powers": powers, "order": order}
        checks = [{"op": "nt_order_cycle_ledger", **item}]
        answer = str(order)
    elif stage == "50.3":
        variant, prime, a = _case_pick(
            case_name,
            {"zero": ("p2_unit", 2, 1), "one": ("small_prime", 3, 2), "boundary": ("border_prime", 11, 10), "wide": ("wide_prime", 101, 99)},
            rng,
            (("small_prime", 7, 3), ("p2_unit", 2, 1), ("border_prime", 11, 10), ("wide_prime", 101, 99)),
        )
        residue = pow(a, prime - 1, prime)
        item = {"kind": "fermat", "variant": variant, "surface": f"a={a}, p={prime}, residue={residue}", "a": a, "p": prime, "residue": residue}
        checks = [{"op": "nt_fermat_power", **item}]
        answer = str(residue)
    elif stage == "50.3.1":
        variant, prime, a = _case_pick(
            case_name,
            {"zero": ("p2_unit", 2, 1), "one": ("a_one", 7, 1), "boundary": ("border_prime", 11, 10), "wide": ("wide_prime", 101, 99)},
            rng,
            (("small_prime", 7, 3), ("a_one", 13, 1), ("border_prime", 11, 10), ("wide_prime", 101, 99)),
        )
        residue = pow(a, prime - 1, prime)
        item = {"kind": "fermat_gate", "variant": variant, "surface": f"a={a}, p={prime}, residue={residue}", "a": a, "p": prime, "residue": residue}
        checks = [{"op": "nt_fermat_power", **item}]
        answer = str(residue)
    elif stage == "50.3.2":
        variant, modulus, a = _case_pick(
            case_name,
            {"zero": ("mod_two", 2, 1), "one": ("a_one_composite", 12, 1), "boundary": ("border_composite", 100, 9), "wide": ("wide_composite", 1000, 999)},
            rng,
            (("composite_euler", 12, 5), ("prime_euler", 11, 3), ("border_composite", 100, 9), ("wide_composite", 1000, 999)),
        )
        factors = _factorization(modulus)
        phi = _phi_from_factors(factors)
        residue = pow(a, phi, modulus)
        item = {"kind": "euler_gate", "variant": variant, "surface": f"a={a}, modulus={modulus}, phi={phi}, residue={residue}", "a": a, "modulus": modulus, "factorization": factors, "phi": phi, "residue": residue}
        checks = [{"op": "nt_euler_power", **item}]
        answer = str(residue)
    elif stage == "50.3.3":
        variant, prime = _case_pick(
            case_name,
            {"zero": ("p2", 2), "one": ("p3", 3), "boundary": ("border_prime", 11), "wide": ("wide_prime", 101)},
            rng,
            (("p5", 5), ("p7", 7), ("border_prime", 11), ("wide_prime", 101)),
        )
        residue = _factorial_mod(prime - 1, prime)
        item = {"kind": "wilson_gate", "variant": variant, "surface": f"p={prime}, factorial_mod={residue}", "p": prime, "factorial_mod": residue}
        checks = [{"op": "nt_wilson_prime_gate", **item}]
        answer = str(residue)
    elif stage == "50.3.4":
        variant, theorem, n, a = _case_pick(
            case_name,
            {"zero": ("blocked_n_one", "euler", 1, 1), "one": ("fermat_p2", "fermat", 2, 1), "boundary": ("blocked_non_coprime", "euler", 100, 10), "wide": ("wilson_wide", "wilson", 101, 0)},
            rng,
            (("fermat_valid", "fermat", 7, 3), ("euler_valid", "euler", 12, 5), ("wilson_valid", "wilson", 11, 0), ("blocked_composite_wilson", "wilson", 9, 0), ("blocked_non_coprime", "euler", 12, 6)),
        )
        factors = _factorization(n) if n > 1 else []
        phi = _phi_from_factors(factors) if factors else 0
        valid = (theorem == "wilson" and _is_prime(n)) or (theorem == "fermat" and _is_prime(n) and math.gcd(a, n) == 1) or (theorem == "euler" and n > 1 and math.gcd(a, n) == 1)
        residue = _factorial_mod(n - 1, n) if theorem == "wilson" and n > 1 else (pow(a, n - 1, n) if theorem == "fermat" and n > 1 else (pow(a, phi, n) if theorem == "euler" and n > 1 else 0))
        reason = "" if valid else ("bad_modulus" if n <= 1 else ("composite" if theorem in {"fermat", "wilson"} and not _is_prime(n) else "non_coprime"))
        item = {"kind": "power_theorem_selection", "variant": variant, "surface": f"theorem={theorem}, n={n}, a={a}, valid={valid}, residue={residue}", "theorem": theorem, "n": n, "a": a, "factorization": factors, "phi": phi, "residue": residue, "valid": valid, "reason": reason}
        checks = [{"op": "nt_power_theorem_selection", **item}]
        answer = str(residue) if valid else "blocked"
    elif stage == "50.4":
        variant, value, moduli = _case_pick(
            case_name,
            {"zero": ("zero_value", 0, [3, 4, 5, 8, 9, 11]), "one": ("unit_value", 1, [3, 4, 5, 8, 9, 11]), "boundary": ("border_value", 999, [3, 4, 5, 8, 9, 11]), "wide": ("wide_value", 1000, [3, 4, 5, 8, 9, 11])},
            rng,
            (("generic_value", 347, [3, 4, 5, 8, 9, 11]), ("negative_value", -1, [3, 4, 5]), ("border_value", 999, [8, 9, 11]), ("wide_value", 1000, [7, 11, 13])),
        )
        residues = [[m, value % m] for m in moduli]
        item = {"kind": "residue_table", "variant": variant, "surface": f"value={value}, residues={residues}", "value": value, "moduli": moduli, "residues": residues}
        checks = [{"op": "nt_residue_table_selection", **item}]
        answer = str(value % moduli[-1])
    elif stage == "50.5":
        variant, modulus = _case_pick(
            case_name,
            {"zero": ("mod_two", 2), "one": ("mod_four", 4), "boundary": ("mod_nine", 9), "wide": ("wide_prime_mod", 11)},
            rng,
            (("mod_eight", 8), ("mod_four", 4), ("mod_nine", 9), ("wide_prime_mod", 11)),
        )
        residues = sorted({(x * x) % modulus for x in range(modulus)})
        query = residues[-1]
        item = {"kind": "quadratic_residue", "variant": variant, "surface": f"modulus={modulus}, residues={residues}, query={query}", "modulus": modulus, "residues": residues, "query": query}
        checks = [{"op": "nt_quadratic_residue_table", **item}]
        answer = "residue"
    elif stage == "50.6":
        variant, n = _case_pick(
            case_name,
            {"zero": ("n_one", 1), "one": ("prime", 2), "boundary": ("border_composite", 100), "wide": ("wide_composite", 1000)},
            rng,
            (("n_one", 1), ("prime_power", 32), ("mixed_composite", 72), ("border_composite", 100)),
        )
        factors = _factorization(n)
        item = {"kind": "divisor_functions", "variant": variant, "surface": f"n={n}, factors={factors}", "n": n, "factorization": factors, "phi": 1 if n == 1 else _phi_from_factors(factors), "tau": _tau_from_factors(factors), "sigma": _sigma_from_factors(factors)}
        checks = [{"op": "nt_divisor_functions", **item}]
        answer = str(item["tau"])
    elif stage == "51.1":
        variant, congruences = _case_pick(
            case_name,
            {"zero": ("zero_residue", [[0, 2], [0, 4]]), "one": ("unit_residue", [[1, 2], [1, 4]]), "boundary": ("border_non_coprime", [[9, 10], [19, 20]]), "wide": ("wide_non_coprime", [[99, 100], [199, 300]])},
            rng,
            (("coprime_crt", [[2, 5], [3, 7]]), ("noncoprime_compatible", [[2, 6], [5, 9]]), ("identical_residue", [[1, 2], [1, 4]]), ("border_non_coprime", [[9, 10], [19, 20]])),
        )
        solution = next(x for x in range(0, math.lcm(*(m for _, m in congruences))) if all(x % m == a % m for a, m in congruences))
        item = {"kind": "noncoprime_crt", "variant": variant, "surface": f"congruences={congruences}, solution={solution}", "congruences": congruences, "solution": solution}
        checks = [{"op": "nt_non_coprime_crt", **item}]
        answer = str(solution)
    elif stage == "51.2":
        variant, before, after = _case_pick(
            case_name,
            {"zero": ("drop_to_one", 2, 1), "one": ("small_drop", 3, 2), "boundary": ("border_drop", 1000, 999), "wide": ("wide_drop", 10000, 9999)},
            rng,
            (("unit_drop", 17, 16), ("halve_drop", 18, 9), ("border_drop", 1000, 999), ("drop_to_zero", 1, 0)),
        )
        item = {"kind": "descent", "variant": variant, "surface": f"measure_before={before}, measure_after={after}", "before": before, "after": after}
        checks = [{"op": "nt_descent_measure", **item}]
        answer = "smaller"
    elif stage == "51.2.1":
        variant, before, after = _case_pick(
            case_name,
            {"zero": ("drop_to_zero", 1, 0), "one": ("drop_to_one", 2, 1), "boundary": ("border_drop", 1000, 999), "wide": ("wide_halve", 10000, 5000)},
            rng,
            (("unit_drop", 17, 16), ("halve_drop", 18, 9), ("border_drop", 1000, 999), ("drop_to_zero", 1, 0)),
        )
        item = {"kind": "descent_scalar", "variant": variant, "surface": f"measure_before={before}, measure_after={after}", "before": before, "after": after}
        checks = [{"op": "nt_descent_measure", **item}]
        answer = "smaller"
    elif stage == "51.2.2":
        variant, before_pair = _case_pick(
            case_name,
            {"zero": ("unit_remainder", [2, 1]), "one": ("small_pair", [3, 2]), "boundary": ("border_pair", [1000, 999]), "wide": ("wide_pair", [10000, 9999])},
            rng,
            (("euclidean_pair", [17, 5]), ("unit_remainder", [8, 1]), ("border_pair", [1000, 999]), ("wide_pair", [10000, 9999])),
        )
        after_pair = [before_pair[1], before_pair[0] % before_pair[1]]
        item = {"kind": "descent_euclidean", "variant": variant, "surface": f"before_pair={before_pair}, after_pair={after_pair}", "before_pair": before_pair, "after_pair": after_pair}
        checks = [{"op": "nt_descent_euclidean_pair", **item}]
        answer = "smaller"
    elif stage == "51.2.3":
        variant, prime, before = _case_pick(
            case_name,
            {"zero": ("two_to_one", 2, 2), "one": ("single_three", 3, 3), "boundary": ("border_power", 2, 1024), "wide": ("wide_power", 5, 5**6)},
            rng,
            (("halve_even", 2, 48), ("divide_three", 3, 81), ("border_power", 2, 1024), ("wide_power", 5, 5**6)),
        )
        after = before // prime
        item = {"kind": "descent_valuation", "variant": variant, "surface": f"p={prime}, before={before}, after={after}, vp=({_vp(before, prime)},{_vp(after, prime)})", "p": prime, "before": before, "after": after, "vp_before": _vp(before, prime), "vp_after": _vp(after, prime)}
        checks = [{"op": "nt_descent_valuation_step", **item}]
        answer = "smaller"
    elif stage == "51.2.4":
        variant, before_pair, after_pair = _case_pick(
            case_name,
            {"zero": ("drop_second_to_zero", [1, 1], [1, 0]), "one": ("drop_first_to_zero", [1, 0], [0, 9]), "boundary": ("border_lex", [1000, 1], [999, 1000]), "wide": ("wide_lex", [10000, 9999], [9999, 10000])},
            rng,
            (("drop_first", [8, 99], [7, 1000]), ("drop_second", [8, 5], [8, 4]), ("border_lex", [1000, 1], [999, 1000]), ("drop_second_to_zero", [1, 1], [1, 0])),
        )
        item = {"kind": "descent_lex", "variant": variant, "surface": f"before_pair={before_pair}, after_pair={after_pair}", "before_pair": before_pair, "after_pair": after_pair}
        checks = [{"op": "nt_descent_lex_pair", **item}]
        answer = "smaller"
    elif stage == "51.3":
        variant, large, small = _case_pick(
            case_name,
            {"zero": ("small_root_one", 2, 1), "one": ("small_root_one", 3, 1), "boundary": ("border_large", 10, 1), "wide": ("wide_large", 100, 1)},
            rng,
            (("small_root_one", 7, 1), ("small_root_two", 8, 2), ("border_large", 10, 1), ("wide_large", 100, 1)),
        )
        total = large + small
        product = large * small
        item = {"kind": "vieta", "variant": variant, "surface": f"sum={total}, product={product}, roots=({large},{small})", "sum": total, "product": product, "large": large, "small": small}
        checks = [{"op": "nt_vieta_second_root", **item}]
        answer = str(small)
    elif stage == "51.3.1":
        variant, large, small = _case_pick(
            case_name,
            {"zero": ("root_pair_one", 2, 1), "one": ("unit_small", 3, 1), "boundary": ("border_large", 10, 1), "wide": ("wide_large", 100, 1)},
            rng,
            (("small_root_one", 7, 1), ("small_root_two", 8, 2), ("border_large", 10, 1), ("wide_large", 100, 1)),
        )
        total = large + small
        product = large * small
        item = {"kind": "vieta_second_root", "variant": variant, "surface": f"sum={total}, product={product}, roots=({large},{small})", "sum": total, "product": product, "large": large, "small": small}
        checks = [{"op": "nt_vieta_second_root", **item}]
        answer = str(small)
    elif stage == "51.3.2":
        variant, total, product = _case_pick(
            case_name,
            {"zero": ("zero_root_integral", 3, 0), "one": ("unit_integral", 3, 2), "boundary": ("border_nonsquare", 10, 21), "wide": ("wide_integral", 101, 100)},
            rng,
            (("integral_roots", 9, 14), ("nonsquare_discriminant", 7, 10), ("parity_block", 8, 15), ("wide_integral", 101, 100)),
        )
        discriminant = total * total - 4 * product
        sqrt_disc = math.isqrt(discriminant) if discriminant >= 0 else -1
        integral = discriminant >= 0 and sqrt_disc * sqrt_disc == discriminant and (total + sqrt_disc) % 2 == 0
        item = {"kind": "vieta_integrality", "variant": variant, "surface": f"sum={total}, product={product}, discriminant={discriminant}, integral={integral}", "sum": total, "product": product, "discriminant": discriminant, "sqrt_discriminant": sqrt_disc, "integral": integral}
        checks = [{"op": "nt_vieta_integrality_gate", **item}]
        answer = "integral" if integral else "blocked"
    elif stage == "51.3.3":
        variant, large, small = _case_pick(
            case_name,
            {"zero": ("zero_small_block", 5, 0), "one": ("unit_positive", 3, 1), "boundary": ("equal_roots_block", 10, 10), "wide": ("wide_positive", 1000, 1)},
            rng,
            (("positive_descends", 7, 1), ("zero_small_block", 5, 0), ("negative_block", 7, -1), ("equal_roots_block", 10, 10)),
        )
        descends = 0 < small < large
        item = {"kind": "vieta_positive_gate", "variant": variant, "surface": f"large={large}, small={small}, descends={descends}", "large": large, "small": small, "positive": small > 0, "descends": descends}
        checks = [{"op": "nt_vieta_positivity_gate", **item}]
        answer = "descends" if descends else "blocked"
    elif stage == "51.3.4":
        variant, large, small = _case_pick(
            case_name,
            {"zero": ("unit_jump", 2, 1), "one": ("small_jump", 3, 1), "boundary": ("border_jump", 10, 1), "wide": ("wide_jump", 1000, 1)},
            rng,
            (("standard_jump", 7, 1), ("two_jump", 8, 2), ("border_jump", 10, 1), ("wide_jump", 1000, 1)),
        )
        total = large + small
        product = large * small
        item = {"kind": "vieta_descent", "variant": variant, "surface": f"before_root={large}, after_root={small}, sum={total}, product={product}", "sum": total, "product": product, "large": large, "small": small, "before_pair": [large, product], "after_pair": [small, product]}
        checks = [{"op": "nt_vieta_descent_step", **item}]
        answer = str(small)
    elif stage == "51.4":
        variant, a, b = _case_pick(
            case_name,
            {"zero": ("left_identity", 1, 5), "one": ("small_coprime", 2, 3), "boundary": ("border_coprime", 25, 4), "wide": ("wide_coprime", 125, 8)},
            rng,
            (("small_coprime", 2, 3), ("left_identity", 1, 5), ("mixed_coprime", 8, 9), ("border_coprime", 25, 4)),
        )
        n = a * b
        factors = _factorization(n)
        item = {"kind": "multiplicative_merge", "variant": variant, "surface": f"a={a}, b={b}, gcd={math.gcd(a,b)}, factors={factors}", "a": a, "b": b, "gcd": math.gcd(a, b), "factorization": factors, "tau": _tau_from_factors(factors)}
        checks = [{"op": "nt_multiplicative_function_merge", **item}]
        answer = str(item["tau"])
    elif stage == "51.5":
        variant, d, x, y = _case_pick(
            case_name,
            {"zero": ("identity_solution", 2, 1, 0), "one": ("fundamental_solution", 2, 3, 2), "boundary": ("border_solution", 2, 99, 70), "wide": ("wide_solution", 2, 577, 408)},
            rng,
            (("fundamental_solution", 2, 3, 2), ("next_solution", 2, 17, 12), ("border_solution", 2, 99, 70), ("wide_solution", 2, 577, 408)),
        )
        item = {"kind": "pell", "variant": variant, "surface": f"D={d}, solution=({x},{y})", "d": d, "x": x, "y": y}
        checks = [{"op": "nt_pell_solution", **item}]
        answer = "pell"
    elif stage == "51.5.1":
        variant, d = _case_pick(
            case_name,
            {"zero": ("zero_block", 0), "one": ("square_block", 1), "boundary": ("border_nonsquare", 10), "wide": ("wide_nonsquare", 999)},
            rng,
            (("d2", 2), ("d3", 3), ("square_block", 9), ("wide_nonsquare", 999)),
        )
        valid = d > 0 and math.isqrt(d) ** 2 != d
        item = {"kind": "pell_nonsquare_gate", "variant": variant, "surface": f"D={d}, valid={valid}", "d": d, "valid": valid}
        checks = [{"op": "nt_pell_nonsquare_gate", **item}]
        answer = "valid" if valid else "blocked"
    elif stage == "51.5.2":
        variant, d, x, y = _case_pick(
            case_name,
            {"zero": ("d2_seed", 2, 3, 2), "one": ("d3_seed", 3, 2, 1), "boundary": ("d5_seed", 5, 9, 4), "wide": ("d6_seed", 6, 5, 2)},
            rng,
            (("d2_seed", 2, 3, 2), ("d3_seed", 3, 2, 1), ("d5_seed", 5, 9, 4), ("d6_seed", 6, 5, 2)),
        )
        item = {"kind": "pell_fundamental", "variant": variant, "surface": f"D={d}, seed=({x},{y}), bound={y}", "d": d, "x": x, "y": y, "bound": y}
        checks = [{"op": "nt_pell_fundamental_seed", **item}]
        answer = f"{x},{y}"
    elif stage == "51.5.3":
        variant, d, seed, current = _case_pick(
            case_name,
            {"zero": ("identity_to_seed", 2, [3, 2], [1, 0]), "one": ("seed_to_next", 2, [3, 2], [3, 2]), "boundary": ("border_step", 2, [3, 2], [99, 70]), "wide": ("wide_step", 2, [3, 2], [577, 408])},
            rng,
            (("identity_to_seed", 2, [3, 2], [1, 0]), ("seed_to_next", 2, [3, 2], [3, 2]), ("d3_step", 3, [2, 1], [2, 1]), ("border_step", 2, [3, 2], [99, 70])),
        )
        next_solution = _pell_next(d, current, seed)
        item = {"kind": "pell_recurrence", "variant": variant, "surface": f"D={d}, seed={seed}, current={current}, next={next_solution}", "d": d, "seed": seed, "current": current, "next": next_solution}
        checks = [{"op": "nt_pell_recurrence_step", **item}]
        answer = f"{next_solution[0]},{next_solution[1]}"
    elif stage == "51.5.4":
        variant, d, solutions = _case_pick(
            case_name,
            {"zero": ("identity_only", 2, [[1, 0]]), "one": ("first_two", 2, [[1, 0], [3, 2]]), "boundary": ("border_prefix", 2, [[1, 0], [3, 2], [17, 12], [99, 70]]), "wide": ("wide_prefix", 2, [[1, 0], [3, 2], [17, 12], [99, 70], [577, 408]])},
            rng,
            (("d2_prefix", 2, [[1, 0], [3, 2], [17, 12]]), ("d3_prefix", 3, [[1, 0], [2, 1], [7, 4]]), ("identity_only", 2, [[1, 0]]), ("border_prefix", 2, [[1, 0], [3, 2], [17, 12], [99, 70]])),
        )
        item = {"kind": "pell_ledger", "variant": variant, "surface": f"D={d}, solutions={solutions}", "d": d, "solutions": solutions}
        checks = [{"op": "nt_pell_solution_ledger", **item}]
        answer = str(len(solutions))
    else:
        variant, congruences, solution, value = _case_pick(
            case_name,
            {"zero": ("zero_crt_divisor", [[0, 2], [0, 4]], 0, 1), "one": ("unit_crt_divisor", [[1, 2], [1, 4]], 1, 2), "boundary": ("border_crt_divisor", [[9, 10], [19, 20]], 19, 100), "wide": ("wide_crt_divisor", [[99, 100], [199, 300]], 199, 1000)},
            rng,
            (("standard_crt_divisor", [[2, 6], [5, 9]], 14, 72), ("coprime_crt_divisor", [[2, 5], [3, 7]], 17, 32), ("border_crt_divisor", [[9, 10], [19, 20]], 19, 100), ("wide_crt_divisor", [[99, 100], [199, 300]], 199, 1000)),
        )
        factors = _factorization(value)
        item = {"kind": "nt_assembly", "variant": variant, "surface": f"leaves=[crt,divisor], solution={solution}, n={value}", "congruences": congruences, "solution": solution, "n": value, "factorization": factors}
        checks = [{"op": "nt_non_coprime_crt", "kind": "noncoprime_crt", "surface": "", "congruences": congruences, "solution": solution}, {"op": "nt_divisor_functions", "kind": "divisor_functions", "surface": "", "n": value, "factorization": factors, "phi": _phi_from_factors(factors), "tau": _tau_from_factors(factors), "sigma": _sigma_from_factors(factors)}]
        answer = "assembled"
    return _topic_data(stage=stage, title=title, family=family, case_name=case_name, checks=checks, answer=answer, key="number_theory_closure", item=item)


def _build_analysis_data(stage: str, title: str, case_name: str, rng: random.Random) -> tuple[str, str, dict[str, object]]:
    root = _root(stage)
    family = _family_name(root, title)
    if stage == "52.1":
        variant, limit, numerator, shift, epsilon_num, epsilon_den = _case_pick(
            case_name,
            {
                "zero": ("zero_tail", 2, 0, 1, 1, 1),
                "one": ("unit_tail", 2, 1, 1, 1, 10),
                "boundary": ("border_epsilon", 2, 9, 1, 1, 100),
                "wide": ("large_tail", 2, 999, 1, 1, 1000),
            },
            rng,
            (
                ("unit_tail", 2, 1, 1, 1, 10),
                ("shifted_tail", 3, 5, 2, 1, 10),
                ("large_tail", 2, 25, 1, 1, 100),
                ("zero_tail", 4, 0, 3, 1, 10),
            ),
        )
        n_witness = 0 if numerator == 0 else numerator * epsilon_den // epsilon_num + 1
        item = {"kind": "sequence_limit", "variant": variant, "surface": f"a_n={limit}+{numerator}/(n+{shift}), epsilon={epsilon_num}/{epsilon_den}, N={n_witness}", "limit": limit, "numerator": numerator, "shift": shift, "epsilon_num": epsilon_num, "epsilon_den": epsilon_den, "n_witness": n_witness}
        checks = [{"op": "analysis_sequence_limit_witness", **item}]
        answer = str(n_witness)
    elif stage == "52.2":
        variant, scale, shift = _case_pick(
            case_name,
            {"zero": ("constant_zero", 0, 1), "one": ("unit_scale", 1, 1), "boundary": ("border_scale", 10, 1), "wide": ("wide_scale", 100, 1)},
            rng,
            (("unit_scale", 1, 1), ("shifted_bound", 3, 2), ("border_scale", 10, 3), ("wide_scale", 25, 4)),
        )
        item = {"kind": "monotone_bounded", "variant": variant, "surface": f"a_n={scale}*n/(n+{shift}), lower=0, upper={scale}", "scale": scale, "shift": shift, "lower": 0, "upper": scale, "direction": "increasing"}
        checks = [{"op": "analysis_monotone_bounded", **item}]
        answer = "increasing"
    elif stage == "52.3":
        variant, slope, epsilon = _case_pick(
            case_name,
            {"zero": ("constant_map", 0, 1), "one": ("unit_slope", 1, 1), "boundary": ("border_slope", 10, 10), "wide": ("wide_slope", 100, 100)},
            rng,
            (("unit_slope", 1, 5), ("negative_slope", -2, 8), ("border_slope", 10, 30), ("constant_map", 0, 7)),
        )
        delta = epsilon if slope == 0 else max(1, epsilon // slope)
        if slope < 0:
            delta = max(1, epsilon // abs(slope))
        item = {"kind": "epsilon_delta", "variant": variant, "surface": f"slope={slope}, epsilon={epsilon}, delta={delta}", "slope": slope, "epsilon": epsilon, "delta": delta}
        checks = [{"op": "analysis_epsilon_delta_linear", **item}]
        answer = str(delta)
    elif stage == "52.4":
        variant, left, right, point = _case_pick(
            case_name,
            {"zero": ("continuous_zero", 0, 0, 0), "one": ("removable_unit", 1, 1, 0), "boundary": ("jump_border", 9, 10, 9), "wide": ("removable_wide", 99, 99, 100)},
            rng,
            (("continuous", 2, 2, 2), ("removable", 2, 2, 3), ("jump", 2, 3, 2), ("continuous_zero", 0, 0, 0)),
        )
        classification = "continuous" if left == right == point else ("removable" if left == right else "jump")
        item = {"kind": "continuity", "variant": variant, "surface": f"left={left}, right={right}, point={point}, class={classification}", "left": left, "right": right, "point": point, "classification": classification}
        checks = [{"op": "analysis_continuity_classification", **item}]
        answer = classification
    elif stage == "52.5":
        variant, lo, hi, closed_lo, closed_hi = _case_pick(
            case_name,
            {"zero": ("singleton_closed", 0, 0, True, True), "one": ("closed_unit", 0, 1, True, True), "boundary": ("left_open_border", 9, 10, False, True), "wide": ("right_open_wide", 99, 100, True, False)},
            rng,
            (("open_interval", 0, 5, False, False), ("closed_interval", 0, 5, True, True), ("left_open_border", 9, 10, False, True), ("right_open_wide", 99, 100, True, False)),
        )
        item = {"kind": "sup_inf", "variant": variant, "surface": f"interval=({lo},{hi}), closed=({closed_lo},{closed_hi})", "lo": lo, "hi": hi, "closed_lo": closed_lo, "closed_hi": closed_hi, "infimum": lo, "supremum": hi}
        checks = [{"op": "analysis_sup_inf_ledger", **item}]
        answer = f"{lo},{hi}"
    else:
        variant, ratio_num, ratio_den = _case_pick(
            case_name,
            {"zero": ("zero_ratio", 0, 1), "one": ("half_ratio", 1, 2), "boundary": ("near_convergent", 9, 10), "wide": ("divergent_border", 10, 9)},
            rng,
            (("zero_ratio", 0, 1), ("half_ratio", 1, 2), ("near_convergent", 9, 10), ("divergent_border", 10, 9)),
        )
        converges = abs(ratio_num) < abs(ratio_den)
        item = {"kind": "series", "variant": variant, "surface": f"ratio={ratio_num}/{ratio_den}, converges={converges}", "ratio_num": ratio_num, "ratio_den": ratio_den, "converges": converges}
        checks = [{"op": "analysis_series_test", **item}]
        answer = "converges" if converges else "diverges"
    if stage == "52.6.1":
        variant, ratio_num, ratio_den = _case_pick(
            case_name,
            {"zero": ("zero_ratio", 0, 1), "one": ("ratio_one", 1, 1), "boundary": ("near_convergent", 9, 10), "wide": ("divergent_border", 10, 9)},
            rng,
            (("zero_ratio", 0, 1), ("half_ratio", 1, 2), ("negative_half", -1, 2), ("near_convergent", 9, 10), ("divergent_border", 10, 9)),
        )
        converges = abs(ratio_num) < abs(ratio_den)
        item = {"kind": "geometric_series", "variant": variant, "surface": f"ratio={ratio_num}/{ratio_den}, converges={converges}", "ratio_num": ratio_num, "ratio_den": ratio_den, "converges": converges}
        checks = [{"op": "analysis_series_test", **item}]
        answer = "converges" if converges else "diverges"
    elif stage == "52.6.2":
        variant, first_num, first_den, ratio_num, ratio_den, terms = _case_pick(
            case_name,
            {"zero": ("empty_sum", 1, 1, 1, 2, 0), "one": ("ratio_one", 1, 1, 1, 1, 4), "boundary": ("near_ratio", 1, 1, 9, 10, 5), "wide": ("wide_terms", 2, 3, 10, 9, 8)},
            rng,
            (("half_sum", 1, 1, 1, 2, 5), ("ratio_zero", 3, 4, 0, 1, 6), ("ratio_one", 2, 3, 1, 1, 4), ("near_ratio", 1, 1, 9, 10, 5)),
        )
        total = sum(Fraction(first_num, first_den) * Fraction(ratio_num, ratio_den) ** k for k in range(terms))
        item = {"kind": "finite_geometric_sum", "variant": variant, "surface": f"first={first_num}/{first_den}, ratio={ratio_num}/{ratio_den}, terms={terms}, sum={_fmt_frac(total)}", "first_num": first_num, "first_den": first_den, "ratio_num": ratio_num, "ratio_den": ratio_den, "terms": terms, "sum_num": total.numerator, "sum_den": total.denominator}
        checks = [{"op": "analysis_finite_geometric_sum", **item}]
        answer = _fmt_frac(total)
    elif stage == "52.6.3":
        variant, p_num, p_den = _case_pick(
            case_name,
            {"zero": ("p_zero", 0, 1), "one": ("p_one", 1, 1), "boundary": ("p_near_one", 10, 9), "wide": ("p_large", 100, 1)},
            rng,
            (("p_half", 1, 2), ("p_one", 1, 1), ("p_two", 2, 1), ("p_near_one", 10, 9)),
        )
        converges = p_num > p_den
        item = {"kind": "p_series", "variant": variant, "surface": f"p={p_num}/{p_den}, converges={converges}", "p_num": p_num, "p_den": p_den, "converges": converges}
        checks = [{"op": "analysis_p_series_threshold", **item}]
        answer = "converges" if converges else "diverges"
    elif stage == "52.6.4":
        variant, relation, known_converges = _case_pick(
            case_name,
            {"zero": ("zero_upper_converges", "target_le_known", True), "one": ("equal_upper_converges", "target_le_known", True), "boundary": ("lower_diverges", "target_ge_known", False), "wide": ("blocked_upper_divergent", "target_le_known", False)},
            rng,
            (("upper_by_p2", "target_le_known", True), ("lower_by_harmonic", "target_ge_known", False), ("blocked_upper_divergent", "target_le_known", False), ("blocked_lower_convergent", "target_ge_known", True)),
        )
        conclusion = "converges" if relation == "target_le_known" and known_converges else ("diverges" if relation == "target_ge_known" and not known_converges else "blocked")
        item = {"kind": "comparison_series", "variant": variant, "surface": f"relation={relation}, known_converges={known_converges}, conclusion={conclusion}", "relation": relation, "known_converges": known_converges, "terms_nonnegative": True, "conclusion": conclusion}
        checks = [{"op": "analysis_comparison_series_gate", **item}]
        answer = conclusion
    return _topic_data(stage=stage, title=title, family=family, case_name=case_name, checks=checks, answer=answer, key="analysis", item=item)


def _build_probability_stats_data(stage: str, title: str, case_name: str, rng: random.Random) -> tuple[str, str, dict[str, object]]:
    root = _root(stage)
    family = _family_name(root, title)
    if stage == "53.1":
        variant, prior, lr = _case_pick(
            case_name,
            {"zero": ("zero_prior_odds", [0, 1], [1, 1]), "one": ("neutral_likelihood", [1, 1], [1, 1]), "boundary": ("border_likelihood", [9, 10], [10, 9]), "wide": ("large_odds", [99, 100], [100, 99])},
            rng,
            (("plain_odds", [2, 3], [5, 2]), ("neutral_likelihood", [3, 4], [1, 1]), ("zero_prior_odds", [0, 1], [7, 3]), ("large_odds", [99, 100], [100, 99])),
        )
        post = [prior[0] * lr[0], prior[1] * lr[1]]
        item = {"kind": "bayes_odds", "variant": variant, "surface": f"prior_odds={prior}, likelihood_ratio={lr}, posterior_odds={post}", "prior": prior, "likelihood": lr, "posterior": post}
        checks = [{"op": "prob_bayes_odds", **item}]
        answer = f"{post[0]}/{post[1]}"
    elif stage == "53.2":
        variant, total, a, b, inter = _case_pick(
            case_name,
            {"zero": ("empty_A", 10, 0, 5, 0), "one": ("full_A", 10, 10, 3, 3), "boundary": ("independent_border", 100, 10, 20, 2), "wide": ("independent_wide", 1000, 100, 200, 20)},
            rng,
            (("dependent_overlap", 12, 6, 4, 3), ("disjoint", 12, 3, 4, 0), ("independent", 12, 6, 4, 2), ("full_A", 10, 10, 3, 3)),
        )
        independent = inter * total == a * b
        disjoint = inter == 0
        item = {"kind": "events", "variant": variant, "surface": f"total={total}, A={a}, B={b}, intersection={inter}", "total": total, "a": a, "b": b, "intersection": inter, "independent": independent, "disjoint": disjoint}
        checks = [{"op": "prob_independence_disjointness", **item}]
        answer = "independent" if independent else ("disjoint" if disjoint else "dependent")
    elif stage == "53.3":
        variant, values = _case_pick(
            case_name,
            {"zero": ("zero_variance", [0, 0]), "one": ("singleton", [1]), "boundary": ("border_spread", [9, 10, 11]), "wide": ("wide_spread", [99, 100, 101])},
            rng,
            (("symmetric_spread", [1, 3, 5]), ("zero_variance", [4, 4, 4]), ("border_spread", [9, 10, 11]), ("wide_spread", [99, 100, 101])),
        )
        mean_num = sum(values)
        variance_num = sum((len(values) * value - mean_num) ** 2 for value in values)
        item = {"kind": "variance", "variant": variant, "surface": f"values={values}, mean_num={mean_num}, variance_num={variance_num}", "values": values, "mean_num": mean_num, "variance_num": variance_num}
        checks = [{"op": "prob_variance_population", **item}]
        answer = str(variance_num)
    elif stage == "53.4":
        variant, n, k, p_num, p_den = _case_pick(
            case_name,
            {"zero": ("zero_success_prob", 5, 0, 0, 1), "one": ("certain_success", 5, 5, 1, 1), "boundary": ("border_support", 10, 9, 1, 2), "wide": ("wide_support", 12, 10, 1, 2)},
            rng,
            (("middle_support", 6, 2, 1, 2), ("left_endpoint", 6, 0, 1, 3), ("right_endpoint", 6, 6, 2, 3), ("outside_support", 6, 7, 1, 2)),
        )
        in_support = 0 <= k <= n
        item = {"kind": "binomial", "variant": variant, "surface": f"Bin(n={n},k={k},p={p_num}/{p_den}), in_support={in_support}", "n": n, "k": k, "p_num": p_num, "p_den": p_den, "in_support": in_support}
        checks = [{"op": "prob_binomial_support", **item}]
        answer = "in_support" if in_support else "out_support"
    elif stage == "53.5":
        variant, sample = _case_pick(
            case_name,
            {"zero": ("singleton_zero", [0]), "one": ("flat_unit", [1, 1]), "boundary": ("border_sample", [9, 10, 11]), "wide": ("wide_sample", [99, 100, 101])},
            rng,
            (("even_sample", [2, 4, 6]), ("flat_unit", [1, 1, 1]), ("border_sample", [9, 10, 11]), ("wide_sample", [99, 100, 101])),
        )
        mean_num = sum(sample)
        margin = {"zero": 0, "one": 1, "boundary": 10, "wide": 100}.get(case_name, 2)
        item = {"kind": "estimator", "variant": variant, "surface": f"sample={sample}, mean_num={mean_num}, margin={margin}", "sample": sample, "mean_num": mean_num, "margin": margin}
        checks = [{"op": "prob_estimator_interval", **item}]
        answer = str(mean_num)
    else:
        variant, n, mu, sigma2, observed = _case_pick(
            case_name,
            {"zero": ("zero_centered", 1, 0, 1, 0), "one": ("unit_centered", 1, 1, 1, 1), "boundary": ("border_shift", 100, 1, 1, 110), "wide": ("wide_shift", 100, 10, 4, 1040)},
            rng,
            (("sample_mean", 25, 2, 4, 60), ("exact_centered", 25, 2, 4, 50), ("border_shift", 100, 1, 1, 110), ("wide_shift", 100, 10, 4, 1040)),
        )
        item = {"kind": "clt", "variant": variant, "surface": f"n={n}, mu={mu}, sigma2={sigma2}, observed={observed}", "n": n, "mu": mu, "sigma2": sigma2, "observed": observed, "z_num": observed - n * mu, "z_den2": n * sigma2}
        checks = [{"op": "prob_clt_standardization", **item}]
        answer = str(item["z_num"])
    return _topic_data(stage=stage, title=title, family=family, case_name=case_name, checks=checks, answer=answer, key="probability_stats", item=item)


def _build_linear_algebra_data(stage: str, title: str, case_name: str, rng: random.Random) -> tuple[str, str, dict[str, object]]:
    root = _root(stage)
    family = _family_name(root, title)
    if stage == "54.1":
        variant, matrix = _case_pick(
            case_name,
            {"zero": ("zero_matrix", [[0, 0], [0, 0]]), "one": ("identity_rank2", [[1, 0], [0, 1]]), "boundary": ("border_rank1", [[10, 0], [0, 0]]), "wide": ("wide_rank2", [[999, 0], [0, 1000]])},
            rng,
            (("zero_matrix", [[0, 0], [0, 0]]), ("rank1_multiple_rows", [[1, 2], [2, 4]]), ("rank2_triangular", [[1, 2], [0, 3]]), ("border_rank1", [[10, 0], [0, 0]])),
        )
        rank = _rank2(matrix)
        item = {"kind": "rank_nullity", "variant": variant, "surface": f"A={matrix}, rank={rank}, nullity={2-rank}", "matrix": matrix, "rank": rank, "nullity": 2 - rank}
        checks = [{"op": "la_rank_nullity", **item}]
        answer = str(rank)
    elif stage == "54.2":
        variant, diag = _case_pick(
            case_name,
            {"zero": ("zero_eigenvalues", [0, 0]), "one": ("repeated_unit", [1, 1]), "boundary": ("border_distinct", [9, 10]), "wide": ("wide_distinct", [99, 100])},
            rng,
            (("distinct_diagonal", [2, 3]), ("repeated_unit", [1, 1]), ("zero_eigenvalues", [0, 0]), ("border_distinct", [9, 10])),
        )
        matrix = [[diag[0], 0], [0, diag[1]]]
        item = {"kind": "diagonal", "variant": variant, "surface": f"A={matrix}, eigenvalues={diag}", "matrix": matrix, "eigenvalues": diag}
        checks = [{"op": "la_diagonalization_gate", **item}]
        answer = "diagonal"
    elif stage == "54.2.1":
        variant, diag = _case_pick(
            case_name,
            {"zero": ("zero_eigenvalues", [0, 0]), "one": ("repeated_unit", [1, 1]), "boundary": ("border_distinct", [9, 10]), "wide": ("wide_distinct", [99, 100])},
            rng,
            (("distinct_diagonal", [2, 3]), ("repeated_unit", [1, 1]), ("zero_eigenvalues", [0, 0]), ("border_distinct", [9, 10])),
        )
        matrix = [[diag[0], 0], [0, diag[1]]]
        item = {"kind": "diagonal_eigenbasis", "variant": variant, "surface": f"A={matrix}, eigenvalues={diag}, eigenvectors=[[1,0],[0,1]]", "matrix": matrix, "eigenvalues": diag, "eigenvectors": [[1, 0], [0, 1]], "diagonalizable": True}
        checks = [{"op": "la_eigenbasis_size_gate", **item}]
        answer = "diagonalizable"
    elif stage == "54.2.2":
        variant, matrix, eigenvalue, eigenvectors = _case_pick(
            case_name,
            {"zero": ("zero_scalar", [[0, 0], [0, 0]], 0, [[1, 0], [0, 1]]), "one": ("unit_scalar", [[1, 0], [0, 1]], 1, [[1, 0], [0, 1]]), "boundary": ("jordan_border", [[10, 1], [0, 10]], 10, [[1, 0]]), "wide": ("jordan_wide", [[100, 1], [0, 100]], 100, [[1, 0]])},
            rng,
            (("scalar_two_vectors", [[2, 0], [0, 2]], 2, [[1, 0], [0, 1]]), ("jordan_one_vector", [[2, 1], [0, 2]], 2, [[1, 0]]), ("zero_scalar", [[0, 0], [0, 0]], 0, [[1, 0], [0, 1]]), ("jordan_border", [[10, 1], [0, 10]], 10, [[1, 0]])),
        )
        diagonalizable = len(eigenvectors) == 2 and _det2(eigenvectors) != 0
        item = {"kind": "eigenbasis_size", "variant": variant, "surface": f"A={matrix}, eigenvalue={eigenvalue}, basis_size={len(eigenvectors)}, diagonalizable={diagonalizable}", "matrix": matrix, "eigenvalue": eigenvalue, "eigenvectors": eigenvectors, "basis_size": len(eigenvectors), "diagonalizable": diagonalizable}
        checks = [{"op": "la_eigenbasis_size_gate", **item}]
        answer = "diagonalizable" if diagonalizable else "blocked"
    elif stage == "54.2.3":
        variant, p, d = _case_pick(
            case_name,
            {"zero": ("identity_zero", [[1, 0], [0, 1]], [[0, 0], [0, 0]]), "one": ("identity_unit", [[1, 0], [0, 1]], [[1, 0], [0, 1]]), "boundary": ("triangular_border", [[1, 1], [0, 1]], [[9, 0], [0, 10]]), "wide": ("triangular_wide", [[1, 1], [0, 1]], [[99, 0], [0, 100]])},
            rng,
            (("identity_distinct", [[1, 0], [0, 1]], [[2, 0], [0, 3]]), ("triangular_distinct", [[1, 1], [0, 1]], [[2, 0], [0, 3]]), ("triangular_border", [[1, 1], [0, 1]], [[9, 0], [0, 10]]), ("identity_zero", [[1, 0], [0, 1]], [[0, 0], [0, 0]])),
        )
        p_inv = [[1, -p[0][1]], [0, 1]] if p[0][0] == 1 and p[1] == [0, 1] else [[1, 0], [0, 1]]
        a = _matmul2(_matmul2(p, d), p_inv)
        item = {"kind": "pdp_reconstruction", "variant": variant, "surface": f"A={a}, P={p}, D={d}, P_inv={p_inv}", "a": a, "p": p, "d": d, "p_inv": p_inv}
        checks = [{"op": "la_pdp_reconstruction", **item}]
        answer = "reconstructed"
    elif stage == "54.2.4":
        variant, matrix, eigenvalue = _case_pick(
            case_name,
            {"zero": ("zero_scalar", [[0, 0], [0, 0]], 0), "one": ("unit_scalar", [[1, 0], [0, 1]], 1), "boundary": ("jordan_border", [[10, 1], [0, 10]], 10), "wide": ("jordan_wide", [[100, 1], [0, 100]], 100)},
            rng,
            (("scalar", [[2, 0], [0, 2]], 2), ("jordan", [[2, 1], [0, 2]], 2), ("zero_scalar", [[0, 0], [0, 0]], 0), ("jordan_border", [[10, 1], [0, 10]], 10)),
        )
        diagonalizable = matrix == [[eigenvalue, 0], [0, eigenvalue]]
        item = {"kind": "repeated_eigen_gate", "variant": variant, "surface": f"A={matrix}, lambda={eigenvalue}, diagonalizable={diagonalizable}", "matrix": matrix, "eigenvalue": eigenvalue, "algebraic_multiplicity": 2, "geometric_multiplicity": 2 if diagonalizable else 1, "diagonalizable": diagonalizable}
        checks = [{"op": "la_repeated_eigen_gate", **item}]
        answer = "diagonalizable" if diagonalizable else "blocked"
    elif stage == "54.2.5":
        variant, eigenvalue = _case_pick(
            case_name,
            {"zero": ("zero_jordan", 0), "one": ("unit_jordan", 1), "boundary": ("border_jordan", 10), "wide": ("wide_jordan", 100)},
            rng,
            (("jordan_two", 2), ("zero_jordan", 0), ("border_jordan", 10), ("wide_jordan", 100)),
        )
        matrix = [[eigenvalue, 1], [0, eigenvalue]]
        item = {"kind": "nondiagonalizable_block", "variant": variant, "surface": f"A={matrix}, eigenvalue={eigenvalue}, available_vectors=1", "matrix": matrix, "eigenvalue": eigenvalue, "needed_vectors": 2, "available_vectors": 1, "diagonalizable": False}
        checks = [{"op": "la_nondiagonalizable_block", **item}]
        answer = "blocked"
    elif stage == "54.3":
        variant, u, v = _case_pick(
            case_name,
            {"zero": ("zero_target", [1, 0], [0, 0]), "one": ("parallel_target", [1, 0], [1, 0]), "boundary": ("border_residual", [10, 0], [9, 10]), "wide": ("wide_residual", [1000, 0], [999, 1000])},
            rng,
            (("generic_axis", [2, 0], [3, 4]), ("zero_target", [1, 0], [0, 0]), ("parallel_target", [5, 0], [10, 0]), ("border_residual", [10, 0], [9, 10])),
        )
        projection = [v[0], 0]
        residual = [0, v[1]]
        item = {"kind": "projection", "variant": variant, "surface": f"u={u}, v={v}, projection={projection}, residual={residual}", "u": u, "v": v, "projection": projection, "residual": residual}
        checks = [{"op": "la_projection_orthogonality", **item}]
        answer = "orthogonal"
    elif stage == "54.4":
        variant, matrix = _case_pick(
            case_name,
            {"zero": ("zero_semidefinite", [[0, 0], [0, 0]]), "one": ("identity_positive", [[1, 0], [0, 1]]), "boundary": ("border_positive", [[10, 0], [0, 1]]), "wide": ("wide_indefinite", [[100, 0], [0, -1]])},
            rng,
            (("positive_diagonal", [[2, 0], [0, 3]]), ("zero_semidefinite", [[0, 0], [0, 0]]), ("rank1_semidefinite", [[1, 0], [0, 0]]), ("indefinite_diagonal", [[2, 0], [0, -3]])),
        )
        det = _det2(matrix)
        classification = "positive_definite" if matrix[0][0] > 0 and det > 0 else ("indefinite" if det < 0 else "semidefinite")
        item = {"kind": "quadratic_form", "variant": variant, "surface": f"A={matrix}, det={det}, class={classification}", "matrix": matrix, "classification": classification}
        checks = [{"op": "la_quadratic_form_definiteness", **item}]
        answer = classification
    elif stage == "54.5":
        variant, basis, coords = _case_pick(
            case_name,
            {"zero": ("zero_vector_identity", [[1, 0], [0, 1]], [0, 0]), "one": ("unit_identity", [[1, 0], [0, 1]], [1, 1]), "boundary": ("border_identity", [[1, 0], [0, 1]], [9, 10]), "wide": ("wide_identity", [[1, 0], [0, 1]], [999, 1000])},
            rng,
            (("identity_basis", [[1, 0], [0, 1]], [3, 5]), ("triangular_basis", [[1, 1], [0, 1]], [2, 3]), ("swapped_basis", [[0, 1], [1, 0]], [4, 7]), ("border_identity", [[1, 0], [0, 1]], [9, 10])),
        )
        vector = [basis[0][0] * coords[0] + basis[0][1] * coords[1], basis[1][0] * coords[0] + basis[1][1] * coords[1]]
        item = {"kind": "change_basis", "variant": variant, "surface": f"B={basis}, coords={coords}, vector={vector}", "basis": basis, "coords": coords, "vector": vector}
        checks = [{"op": "la_change_of_basis", **item}]
        answer = "coordinates_valid"
    else:
        variant, lower, pivot, upper_right, lower_pivot = _case_pick(
            case_name,
            {"zero": ("zero_pivot_payload", 0, 0, 4, 5), "one": ("unit_payload", 1, 1, 4, 5), "boundary": ("border_payload", 10, 9, 4, 5), "wide": ("wide_payload", 100, 99, 4, 5)},
            rng,
            (("standard_lu", 2, 3, 4, 5), ("unit_payload", 1, 1, 4, 5), ("border_payload", 10, 9, 10, 1), ("wide_payload", 100, 99, 4, 5)),
        )
        l = [[1, 0], [lower, 1]]
        u = [[pivot, upper_right], [0, lower_pivot]]
        a = [[l[0][0] * u[0][0], l[0][0] * u[0][1]], [l[1][0] * u[0][0], l[1][0] * u[0][1] + u[1][1]]]
        item = {"kind": "lu", "variant": variant, "surface": f"A={a}, L={l}, U={u}", "a": a, "l": l, "u": u}
        checks = [{"op": "la_lu_factorization", **item}]
        answer = "factorized"
    return _topic_data(stage=stage, title=title, family=family, case_name=case_name, checks=checks, answer=answer, key="linear_algebra", item=item)


def _build_algorithms_data(stage: str, title: str, case_name: str, rng: random.Random) -> tuple[str, str, dict[str, object]]:
    root = _root(stage)
    family = _family_name(root, title)
    if stage == "55.1":
        variant, n = _case_pick(
            case_name,
            {"zero": ("base_zero", 0), "one": ("base_one", 1), "boundary": ("border_n", 10), "wide": ("wide_n", 20)},
            rng,
            (("small_n", 4), ("medium_n", 6), ("border_n", 10), ("wide_n", 20)),
        )
        value = n * (n + 1) // 2
        item = {"kind": "recurrence_induction", "variant": variant, "surface": f"n={n}, triangular={value}", "n": n, "value": value}
        checks = [{"op": "alg_recurrence_induction", **item}]
        answer = str(value)
    elif stage == "55.2":
        variant, vertices, edges, start = _case_pick(
            case_name,
            {"zero": ("isolated_start", [0, 1, 2, 3], [], 0), "one": ("single_edge", [0, 1, 2, 3], [[0, 1]], 0), "boundary": ("chain_all", [0, 1, 2, 3], [[0, 1], [1, 2], [2, 3]], 0), "wide": ("branching", [0, 1, 2, 3], [[0, 1], [0, 2], [2, 3]], 0)},
            rng,
            (("short_chain", [0, 1, 2, 3], [[0, 1], [1, 2]], 0), ("isolated_start", [0, 1, 2, 3], [], 0), ("branching", [0, 1, 2, 3], [[0, 1], [0, 2], [2, 3]], 0), ("shifted_start", [0, 1, 2, 3], [[1, 2], [2, 3]], 1)),
        )
        reachable = _reachable_vertices(vertices, edges, start)
        item = {"kind": "bfs", "variant": variant, "surface": f"vertices={vertices}, edges={edges}, start={start}, reachable={reachable}", "vertices": vertices, "edges": edges, "start": start, "reachable": reachable}
        checks = [{"op": "alg_bfs_reachability", **item}]
        answer = str(len(reachable))
    elif stage == "55.3":
        variant, vertices, edges, order = _case_pick(
            case_name,
            {"zero": ("edgeless", [0, 1, 2], [], [0, 1, 2]), "one": ("chain", [0, 1, 2], [[0, 1], [1, 2]], [0, 1, 2]), "boundary": ("diamond", [0, 1, 2, 3], [[0, 1], [0, 2], [1, 3], [2, 3]], [0, 1, 2, 3]), "wide": ("long_chain", [0, 1, 2, 3], [[0, 1], [1, 2], [2, 3]], [0, 1, 2, 3])},
            rng,
            (("edgeless", [0, 1, 2], [], [0, 1, 2]), ("chain", [0, 1, 2], [[0, 1], [1, 2]], [0, 1, 2]), ("diamond", [0, 1, 2, 3], [[0, 1], [0, 2], [1, 3], [2, 3]], [0, 2, 1, 3]), ("two_sources", [0, 1, 2], [[0, 2], [1, 2]], [1, 0, 2])),
        )
        item = {"kind": "toposort", "variant": variant, "surface": f"vertices={vertices}, edges={edges}, order={order}", "vertices": vertices, "edges": edges, "order": order}
        checks = [{"op": "alg_topological_order", **item}]
        answer = "acyclic"
    elif stage == "55.4":
        variant, vertices, edges, source, distances = _case_pick(
            case_name,
            {
                "zero": ("zero_weight_edge", [0, 1, 2], [[0, 1, 1], [1, 2, 0]], 0, [0, 1, 1]),
                "one": ("unit_chain", [0, 1, 2], [[0, 1, 1], [1, 2, 1]], 0, [0, 1, 2]),
                "boundary": ("border_chain", [0, 1, 2], [[0, 1, 1], [1, 2, 9]], 0, [0, 1, 10]),
                "wide": ("wide_chain", [0, 1, 2], [[0, 1, 1], [1, 2, 99]], 0, [0, 1, 100]),
            },
            rng,
            (
                ("chain", [0, 1, 2], [[0, 1, 1], [1, 2, 4]], 0, [0, 1, 5]),
                ("competing_paths", [0, 1, 2], [[0, 1, 5], [0, 2, 3], [2, 1, 1]], 0, [0, 4, 3]),
                ("zero_weight_edge", [0, 1, 2], [[0, 1, 1], [1, 2, 0]], 0, [0, 1, 1]),
                ("border_chain", [0, 1, 2], [[0, 1, 1], [1, 2, 9]], 0, [0, 1, 10]),
            ),
        )
        item = {"kind": "shortest_path", "variant": variant, "surface": f"edges={edges}, distances={distances}", "vertices": vertices, "edges": edges, "source": source, "distances": distances}
        checks = [{"op": "alg_shortest_path", **item}]
        answer = str(distances[-1])
    elif stage == "55.5":
        variant, coins, target = _case_pick(
            case_name,
            {"zero": ("target_zero", [1, 2], 0), "one": ("unit_target", [1, 2], 1), "boundary": ("border_target", [1, 2], 10), "wide": ("wide_target", [1, 2], 20)},
            rng,
            (("unit_coin_pair", [1, 2], 6), ("odd_coin_pair", [1, 3], 7), ("three_coins", [1, 2, 5], 10), ("wide_target", [1, 2], 20)),
        )
        dp = [1] + [0] * target
        for coin in coins:
            for amount in range(coin, target + 1):
                dp[amount] += dp[amount - coin]
        item = {"kind": "dp_coin", "variant": variant, "surface": f"coins={coins}, target={target}, ways={dp[target]}", "coins": coins, "target": target, "ways": dp[target]}
        checks = [{"op": "alg_dp_coin_change", **item}]
        answer = str(dp[target])
    elif stage == "55.5.1":
        variant, coins, target = _case_pick(
            case_name,
            {"zero": ("target_zero", [2, 3], 0), "one": ("unit_no_solution", [2, 3], 1), "boundary": ("border_target", [1, 2, 5], 10), "wide": ("wide_target", [2, 5, 10], 20)},
            rng,
            (("unit_coin_pair", [1, 2], 6), ("no_solution_gcd", [4, 6], 7), ("three_coins", [1, 2, 5], 10), ("wide_target", [2, 5, 10], 20)),
        )
        dp = [1] + [0] * target
        for coin in coins:
            for amount in range(coin, target + 1):
                dp[amount] += dp[amount - coin]
        item = {"kind": "dp_coin", "variant": variant, "surface": f"coins={coins}, target={target}, ways={dp[target]}", "coins": coins, "target": target, "ways": dp[target]}
        checks = [{"op": "alg_dp_coin_change", **item}]
        answer = str(dp[target])
    elif stage == "55.5.2":
        variant, rows, cols, blocked = _case_pick(
            case_name,
            {"zero": ("single_cell", 1, 1, []), "one": ("one_row", 1, 4, []), "boundary": ("center_block", 3, 3, [[1, 1]]), "wide": ("wide_grid", 4, 5, [[1, 2], [2, 3]])},
            rng,
            (("small_grid", 3, 3, []), ("center_block", 3, 3, [[1, 1]]), ("one_row", 1, 4, []), ("wide_grid", 4, 5, [[1, 2], [2, 3]])),
        )
        blocked_set = {tuple(cell) for cell in blocked}
        dp_grid = [[0 for _ in range(cols)] for _ in range(rows)]
        for r in range(rows):
            for c in range(cols):
                if (r, c) in blocked_set:
                    continue
                if r == 0 and c == 0:
                    dp_grid[r][c] = 1
                else:
                    dp_grid[r][c] = (dp_grid[r - 1][c] if r else 0) + (dp_grid[r][c - 1] if c else 0)
        item = {"kind": "dp_grid_paths", "variant": variant, "surface": f"rows={rows}, cols={cols}, blocked={blocked}, ways={dp_grid[-1][-1]}", "rows": rows, "cols": cols, "blocked": blocked, "dp": dp_grid, "ways": dp_grid[-1][-1]}
        checks = [{"op": "alg_dp_grid_paths", **item}]
        answer = str(dp_grid[-1][-1])
    elif stage == "55.5.3":
        variant, weights, values, limits, capacity = _case_pick(
            case_name,
            {"zero": ("zero_capacity", [2, 3], [5, 7], [1, 1], 0), "one": ("unit_capacity", [1, 3], [2, 7], [1, 1], 1), "boundary": ("border_capacity", [2, 5], [6, 11], [3, 1], 10), "wide": ("wide_capacity", [3, 7, 9], [4, 12, 15], [2, 2, 1], 20)},
            rng,
            (("two_items", [2, 3], [5, 7], [2, 2], 6), ("zero_capacity", [2, 3], [5, 7], [1, 1], 0), ("border_capacity", [2, 5], [6, 11], [3, 1], 10), ("wide_capacity", [3, 7, 9], [4, 12, 15], [2, 2, 1], 20)),
        )
        best = 0
        for counts in _bounded_count_vectors(limits):
            weight = sum(count * weights[index] for index, count in enumerate(counts))
            if weight <= capacity:
                best = max(best, sum(count * values[index] for index, count in enumerate(counts)))
        item = {"kind": "dp_bounded_knapsack", "variant": variant, "surface": f"weights={weights}, values={values}, limits={limits}, capacity={capacity}, best={best}", "weights": weights, "values": values, "limits": limits, "capacity": capacity, "best_value": best}
        checks = [{"op": "alg_dp_bounded_knapsack", **item}]
        answer = str(best)
    elif stage == "55.5.4":
        variant, left, right = _case_pick(
            case_name,
            {"zero": ("empty_left", "", "abc"), "one": ("unit_match", "a", "a"), "boundary": ("border_words", "abcde", "ace"), "wide": ("wide_words", "ababab", "bababa")},
            rng,
            (("classic_small", "abc", "ac"), ("no_match", "ab", "cd"), ("unit_match", "a", "a"), ("wide_words", "ababab", "bababa")),
        )
        table = [[0 for _ in range(len(right) + 1)] for _ in range(len(left) + 1)]
        for i, left_char in enumerate(left, start=1):
            for j, right_char in enumerate(right, start=1):
                table[i][j] = table[i - 1][j - 1] + 1 if left_char == right_char else max(table[i - 1][j], table[i][j - 1])
        item = {"kind": "dp_lcs", "variant": variant, "surface": f"left={left!r}, right={right!r}, length={table[-1][-1]}", "left": left, "right": right, "table": table, "length": table[-1][-1]}
        checks = [{"op": "alg_dp_lcs_table", **item}]
        answer = str(table[-1][-1])
    else:
        variant, word = _case_pick(
            case_name,
            {"zero": ("empty_word", ""), "one": ("single_symbol", "a"), "boundary": ("border_even", "aaaaaaaaaa"), "wide": ("wide_even", "a" * 20)},
            rng,
            (("empty_word", ""), ("single_symbol", "a"), ("mixed_odd", "aba"), ("mixed_even", "abab")),
        )
        accepted = len(word) % 2 == 0
        item = {"kind": "dfa", "variant": variant, "surface": f"word={word!r}, accepted={accepted}", "states": [0, 1], "alphabet": ["a", "b"], "start": 0, "accepting": [0], "transitions": [[0, "a", 1], [1, "a", 0], [0, "b", 1], [1, "b", 0]], "word": word, "accepted": accepted}
        checks = [{"op": "alg_dfa_run", **item}]
        answer = "accepted" if accepted else "rejected"
    return _topic_data(stage=stage, title=title, family=family, case_name=case_name, checks=checks, answer=answer, key="algorithms", item=item)


def _build_abstract_algebra_data(stage: str, title: str, case_name: str, rng: random.Random) -> tuple[str, str, dict[str, object]]:
    root = _root(stage)
    family = _family_name(root, title)
    if stage == "56.1":
        variant, group_order, set_size, step = _case_pick(
            case_name,
            {"zero": ("trivial_action", 1, 5, 0), "one": ("regular_cyclic", 5, 5, 1), "boundary": ("border_stabilizer", 10, 10, 2), "wide": ("large_stabilizer", 100, 100, 10)},
            rng,
            (("trivial_action", 6, 6, 0), ("regular_cyclic", 6, 6, 1), ("nontrivial_stabilizer", 6, 3, 1), ("border_stabilizer", 10, 10, 2)),
        )
        point = 0
        orbit = sorted({(point + step * g) % set_size for g in range(group_order)})
        stabilizer = [g for g in range(group_order) if (point + step * g) % set_size == point]
        item = {"kind": "orbit_stabilizer", "variant": variant, "surface": f"group_order={group_order}, orbit={orbit}, stabilizer={stabilizer}", "group_order": group_order, "set_size": set_size, "step": step, "point": point, "orbit": orbit, "stabilizer": stabilizer}
        checks = [{"op": "aa_orbit_stabilizer", **item}]
        answer = str(len(orbit))
    elif stage == "56.2":
        variant, group_order, prime, count = _case_pick(
            case_name,
            {"zero": ("unique_sylow", 2, 2, 1), "one": ("odd_prime", 3, 3, 1), "boundary": ("p2_large_cofactor", 100, 2, 25), "wide": ("unique_sylow", 1000, 5, 1)},
            rng,
            (("multiple_valid", 12, 2, 3), ("unique_sylow", 21, 3, 1), ("p2_large_cofactor", 24, 2, 3), ("odd_prime", 45, 3, 1)),
        )
        p_power = 1
        rest = group_order
        while rest % prime == 0:
            p_power *= prime
            rest //= prime
        item = {"kind": "sylow", "variant": variant, "surface": f"|G|={group_order}, p={prime}, count={count}, cofactor={rest}", "group_order": group_order, "p": prime, "count": count, "p_power": p_power, "cofactor": rest}
        checks = [{"op": "aa_sylow_count_constraints", **item}]
        answer = "valid"
    elif stage == "56.3":
        variant, n, d, m = _case_pick(
            case_name,
            {"zero": ("trivial_subgroup", 1, 1, 1), "one": ("full_subgroup", 2, 1, 3), "boundary": ("proper_quotient", 10, 5, 10), "wide": ("proper_quotient", 100, 10, 10)},
            rng,
            (("trivial_subgroup", 8, 8, 2), ("full_subgroup", 8, 1, 3), ("proper_quotient", 12, 3, 5), ("index_two", 10, 2, 4)),
        )
        subgroup = list(range(0, n, d))
        cosets = [sorted({(r + h) % n for h in subgroup}) for r in range(d)]
        item = {"kind": "quotient_group", "variant": variant, "surface": f"Z_{n}, subgroup={subgroup}, cosets={cosets}, product_order={n*m}", "n": n, "d": d, "m": m, "subgroup": subgroup, "cosets": cosets, "product_order": n * m}
        checks = [{"op": "aa_product_quotient_zn", **item}]
        answer = str(n // len(subgroup))
    elif stage == "56.4":
        variant, n, d = _case_pick(
            case_name,
            {"zero": ("whole_ring", 1, 1), "one": ("zero_ideal", 2, 2), "boundary": ("proper_principal", 10, 5), "wide": ("composite_ring", 100, 10)},
            rng,
            (("whole_ring", 12, 1), ("zero_ideal", 12, 12), ("proper_principal", 12, 3), ("composite_ring", 18, 6)),
        )
        ideal = list(range(0, n, d))
        item = {"kind": "ideal_zn", "variant": variant, "surface": f"Z_{n}, ideal={ideal}, quotient_size={d}", "n": n, "d": d, "ideal": ideal, "quotient_size": d}
        checks = [{"op": "aa_ideal_quotient_zn", **item}]
        answer = str(d)
    elif stage == "56.5":
        variant, p, modulus, a, b = _case_pick(
            case_name,
            {"zero": ("zero_factor", 2, [1, 1, 1], [0], [1, 1]), "one": ("identity_factor", 2, [1, 1, 1], [1], [1, 1]), "boundary": ("quadratic_p3", 3, [1, 0, 1], [2, 1], [1, 1]), "wide": ("quadratic_p3", 3, [1, 0, 1], [2, 2], [1, 1])},
            rng,
            (("quadratic_p2", 2, [1, 1, 1], [1, 1], [1, 1]), ("identity_factor", 2, [1, 1, 1], [1], [1, 1]), ("zero_factor", 3, [1, 0, 1], [0], [2, 1]), ("quadratic_p3", 3, [1, 0, 1], [1, 2], [2, 1])),
        )
        product_reduced = _poly_mul_reduce(a, b, modulus, p)
        item = {"kind": "field_extension", "variant": variant, "surface": f"p={p}, modulus={modulus}, a={a}, b={b}, product_reduced={product_reduced}", "p": p, "modulus": modulus, "a": a, "b": b, "product_reduced": product_reduced}
        checks = [{"op": "aa_field_extension_poly_mul", **item}]
        answer = "reduced"
    else:
        variant, p, poly = _case_pick(
            case_name,
            {"zero": ("root_at_zero", 2, [0, 1, 1]), "one": ("reducible_quadratic", 2, [1, 0, 1]), "boundary": ("irreducible_quadratic", 3, [1, 0, 1]), "wide": ("irreducible_quadratic", 3, [1, 0, 1])},
            rng,
            (("irreducible_quadratic", 2, [1, 1, 1]), ("reducible_quadratic", 3, [2, 0, 1]), ("root_at_zero", 3, [0, 1, 1]), ("irreducible_cubic", 2, [1, 1, 0, 1])),
        )
        roots = [x for x in range(p) if sum(coeff * (x**power) for power, coeff in enumerate(poly)) % p == 0]
        irreducible = len(roots) == 0
        item = {"kind": "irreducible", "variant": variant, "surface": f"p={p}, poly={poly}, roots={roots}", "p": p, "poly": poly, "roots": roots, "irreducible": irreducible}
        checks = [{"op": "aa_poly_irreducible_root_test", **item}]
        answer = "irreducible" if irreducible else "reducible"
    return _topic_data(stage=stage, title=title, family=family, case_name=case_name, checks=checks, answer=answer, key="abstract_algebra", item=item)


def _formal_predicate_eval(kind: str, x: int) -> bool:
    """Honest truth of a 57.6 predicate on its witness (mirrors the oracle)."""
    if kind == "even":
        return x % 2 == 0
    if kind == "positive":
        return x > 0
    if kind == "divisible_by_3":
        return x % 3 == 0
    if kind == "less_than_10":
        return x < 10
    raise ValueError(f"unknown predicate kind {kind!r}")


def _build_formal_atom_data(stage: str, title: str, case_name: str, rng: random.Random) -> tuple[str, str, dict[str, object]]:
    root = _root(stage)
    family = _family_name(root, title)
    if stage == "57.1":
        # Outcome-first ~50/50 well-formed vs malformed (dup var / free symbol
        # outside vars). Verdict is oracle-recomputed from the surfaced fields.
        _valid = (
            ("single_var", ["n"], ["n>=0"], "sum_formula", ["n"], {"n": "Nat"}),
            ("two_var", ["a", "b"], ["a>=0", "b>=0"], "pair_bound", ["a", "b"], {"a": "Nat", "b": "Nat"}),
            ("typed_nat", ["k"], ["k>0"], "positive_nat", ["k"], {"k": "Nat"}),
            ("typed_int", ["z"], ["z*z>=0"], "square_nonneg", ["z"], {"z": "Int"}),
        )
        if rng.random() < 0.5:
            variant, vars_, hypotheses, target, free_symbols, types = rng.choice(_valid)
            well_formed = True
        elif rng.random() < 0.5:  # duplicate variable
            variant, vars_, hypotheses, target, free_symbols, types = (
                "dup_var", ["n", "n"], ["n>=0"], "dup_case", ["n"], {"n": "Nat"})
            well_formed = False
        else:  # free symbol not declared among vars
            variant, vars_, hypotheses, target, free_symbols, types = (
                "free_outside", ["n"], ["n>=0"], "free_case", ["n", "m"], {"n": "Nat"})
            well_formed = False
        item = {"kind": "statement", "variant": variant, "surface": f"vars={vars_}, hypotheses={hypotheses}, target={target}, well_formed={well_formed}", "vars": vars_, "hypotheses": hypotheses, "target": target, "free_symbols": free_symbols, "types": types, "well_formed": well_formed}
        checks = [{"op": "formal_statement_decomposition", **item}]
        answer = "decomposed" if well_formed else "malformed"
    elif stage == "57.2":
        _valid = (
            ("identity_chain", [[1, 2, 1], [1, 2, 1]], [1, 2, 1]),
            ("trim_zero_coeffs", [[1, 2, 1, 0], [1, 2, 1]], [1, 2, 1]),
            ("constant_fold", [[5, 0], [5]], [5]),
            ("negative_coeffs", [[1, -2, 1], [1, -2, 1, 0]], [1, -2, 1]),
        )
        _invalid = (
            ("divergent_row", [[1, 2, 1], [1, 3, 1]], [1, 2, 1]),
            ("wrong_target", [[2, 0], [2, 0]], [3]),
            ("mixed_chain", [[4, 1], [4, 2]], [4, 1]),
        )
        if rng.random() < 0.5:
            variant, chain, target = rng.choice(_valid)
            reduces = True
        else:  # a row does not reduce to the target
            variant, chain, target = rng.choice(_invalid)
            reduces = False
        item = {"kind": "rewrite", "variant": variant, "surface": f"chain={chain}, target={target}, reduces={reduces}", "chain": chain, "target": target, "reduces": reduces}
        checks = [{"op": "formal_rewrite_chain_polynomial", **item}]
        answer = "rewritten" if reduces else "unreachable"
    elif stage == "57.3":
        _valid = (
            ("nat_from_zero", 0, "P(n)", "P(n+1)", "forall n>=0 P(n)", [0]),
            ("nat_from_one", 1, "P(n)", "P(n+1)", "forall n>=1 P(n)", [1]),
            ("two_base_cases", 0, "P(n)", "P(n+1)", "forall n>=0 P(n)", [0, 1]),
            ("strong_induction", 0, "P(n) and forall k<n P(k)", "P(n+1)", "forall n>=0 P(n)", [0]),
        )
        if rng.random() < 0.5:
            variant, base, ih, step, target, base_cases = rng.choice(_valid)
            complete = True
        else:  # base cases do not cover the declared base (min(base_cases) != base)
            variant, base, ih, step, target = "missing_base", 0, "P(n)", "P(n+1)", "forall n>=0 P(n)"
            base_cases = rng.choice(([1], [2], [1, 2], [3]))
            complete = False
        item = {"kind": "induction", "variant": variant, "surface": f"base={base}, ih={ih}, step={step}, base_cases={base_cases}, complete={complete}", "base": base, "ih": ih, "step": step, "target": target, "base_cases": base_cases, "covers_from": base, "complete": complete}
        checks = [{"op": "formal_induction_skeleton", **item}]
        answer = "skeleton" if complete else "incomplete"
    elif stage == "57.4":
        universe = list(range(rng.choice((6, 8, 9))))
        even = [x for x in universe if x % 2 == 0]
        odd = [x for x in universe if x % 2 == 1]
        if rng.random() < 0.5:  # genuine partition
            variant = rng.choice(("parity", "residue_mod3", "interval_halves"))
            if variant == "residue_mod3":
                cases = [[x for x in universe if x % 3 == residue] for residue in range(3)]
            elif variant == "interval_halves":
                midpoint = len(universe) // 2
                cases = [universe[:midpoint], universe[midpoint:]]
            else:
                cases = [even, odd]
            partitions = True
        elif rng.random() < 0.5:  # gap: an element is covered by no block
            variant = "gapped"
            drop = rng.choice(universe)
            cases = [[x for x in even if x != drop], [x for x in odd if x != drop]]
            partitions = False
        else:  # overlap: an element is covered by two blocks
            variant = "overlapping"
            dup = rng.choice(universe)
            cases = [even, odd + [dup]] if dup % 2 == 0 else [even + [dup], odd]
            partitions = False
        item = {"kind": "case_split", "variant": variant, "surface": f"universe={universe}, cases={cases}, partitions={partitions}", "universe": universe, "cases": cases, "partitions": partitions}
        checks = [{"op": "formal_case_split_partition", **item}]
        answer = "exhaustive" if partitions else "not_partition"
    elif stage == "57.5":
        # answer = "applicable" iff no precondition is missing. The uniform
        # standard tuple was 3/4 applicable (only "one_missing" is blocked),
        # yielding a 79% "applicable" majority. Outcome-first: pick the verdict
        # ~50/50, then a variant of that outcome (blocked variants added for
        # within-verdict diversity), so neither verdict is guessable.
        _applicable_variants = (
            ("all_known", ["nonzero", "positive"], ["nonzero", "positive"], []),
            ("known_plus_supplied", ["nonzero", "positive"], ["nonzero"], ["positive"]),
            ("redundant_supplied", ["bounded"], ["bounded"], ["bounded", "nonzero"]),
        )
        _blocked_variants = (
            ("one_missing", ["nonzero", "positive", "integer"], ["nonzero"], ["positive"]),
            ("bound_missing", ["positive", "bounded"], ["positive"], []),
            ("positive_missing", ["nonzero", "positive"], [], ["nonzero"]),
        )
        _standard_pool = _applicable_variants if rng.random() < 0.5 else _blocked_variants
        variant, required, known, supplied = _case_pick(
            case_name,
            {
                "zero": ("empty_required", [], [], []),
                "one": ("all_known", ["nonzero"], ["nonzero"], []),
                "boundary": ("known_plus_supplied", ["nonzero", "positive"], ["nonzero"], ["positive"]),
                "wide": ("redundant_supplied", ["bounded"], ["bounded"], ["bounded", "nonzero"]),
            },
            rng,
            _standard_pool,
        )
        missing = sorted(set(required) - (set(known) | set(supplied)))
        item = {"kind": "precondition_match", "variant": variant, "surface": f"required={required}, known={known}, supplied={supplied}, missing={missing}", "required": required, "known": known, "supplied": supplied, "missing": missing, "applicable": not missing}
        checks = [{"op": "formal_theorem_precondition_match", **item}]
        answer = "applicable" if not missing else "blocked"
    elif stage == "57.6":
        # A genuine refutation needs the predicate FALSE on the witness; the
        # "unrefuted" negative uses a witness where the predicate actually HOLDS.
        # predicate_value is the honest evaluation; the oracle recomputes it.
        _false_witness = {"even": (1, 3, 5, 7), "positive": (0, -1, -2, -5),
                          "divisible_by_3": (1, 2, 4, 5), "less_than_10": (10, 11, 15, 20)}
        _true_witness = {"even": (0, 2, 4, 6), "positive": (1, 2, 3, 5),
                         "divisible_by_3": (0, 3, 6, 9), "less_than_10": (1, 2, 5, 8)}
        predicate_kind, domain = rng.choice(
            (("even", "Nat"), ("positive", "Int"), ("divisible_by_3", "Nat"), ("less_than_10", "Nat")))
        refutes = rng.random() < 0.5
        witness = rng.choice(_false_witness[predicate_kind] if refutes else _true_witness[predicate_kind])
        predicate_value = _formal_predicate_eval(predicate_kind, witness)
        item = {"kind": "counterexample", "variant": predicate_kind, "surface": f"domain={domain}, counterexample={witness}, predicate_kind={predicate_kind}, predicate={str(predicate_value).lower()}, refutes={refutes}", "domain": domain, "counterexample": witness, "hypotheses_true": True, "predicate_value": predicate_value, "predicate_kind": predicate_kind, "refutes": refutes}
        checks = [{"op": "formal_typed_counterexample", **item}]
        answer = "refuted" if refutes else "unrefuted"
    else:
        _valid = (
            ("poly_eq_zero", ["x"], ["x"], [0]),
            ("linear_relation", ["x"], ["x"], [1, -2]),
            ("quadratic_relation", ["x"], ["x"], [1, -2, 1]),
            ("binder_two_vars", ["x", "y"], ["x", "y"], [1, 0, -1]),
        )
        if rng.random() < 0.5:
            variant, binders, free_symbols, coeffs = rng.choice(_valid)
            well_formed = True
        elif rng.random() < 0.5:  # duplicate binder
            variant, binders, free_symbols, coeffs = "dup_binder", ["x", "x"], ["x"], [1, -1]
            well_formed = False
        else:  # free symbol outside the binders
            variant, binders, free_symbols, coeffs = "free_outside", ["x"], ["x", "y"], [1, 0]
            well_formed = False
        item = {"kind": "lean_normal", "variant": variant, "surface": f"lean_form=normal, binders={binders}, normalized_coeffs={coeffs}, well_formed={well_formed}", "binders": binders, "free_symbols": free_symbols, "normalized_coeffs": coeffs, "relation_kind": variant, "well_formed": well_formed}
        checks = [{"op": "formal_lean_normal_form", **item}]
        answer = "normal" if well_formed else "malformed"
    return _topic_data(stage=stage, title=title, family=family, case_name=case_name, checks=checks, answer=answer, key="formal_atom", item=item)


def _family_name(root: str, title: str) -> str:
    token = "".join(ch.lower() if ch.isalnum() else "_" for ch in title)
    token = "_".join(part for part in token.split("_") if part)
    return f"rounded_{root}_{token}"


@dataclass(frozen=True, slots=True)
class _Spec:
    stage: str
    registry: str
    class_name: str
    title: str
    domain: Domain
    problem_type: str


class _RoundedClosureBase(ProblemGenerator):
    _spec: _Spec

    @property
    def stage(self) -> str:
        return self._spec.stage

    @property
    def domain(self) -> Domain:
        return self._spec.domain

    @property
    def problem_types(self) -> list[str]:
        return [self._spec.problem_type, *_CASE_TYPES]

    def generate_reasoning(self, problem_data):
        return ()

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 1.0,
        *,
        max_digits=None,
        min_digits=None,
        **kwargs,
    ) -> Problem:
        # Honor an explicit seed= when the loader has not supplied _rng
        # (production passes _rng; the _b_* builders draw from rng).
        rng = kwargs.get("_rng")
        if rng is None:
            seed = kwargs.get("seed")
            rng = random.Random(seed) if seed is not None else random
        selected = problem_type or self._spec.problem_type
        if selected not in self.problem_types:
            raise ValueError(f"unsupported problem_type {selected!r}; expected one of {self.problem_types!r}")

        # Band-C migrated stages (41-49): new trace-grammar path with off-trace
        # cert_payload. Legacy 50-57 fall through to the b64-in-trace path below
        # until their band-D migration.
        built = _bandc.build(self._spec.stage, rng)
        if built is not None:
            q_core, surface, answer, data, steps_fn = built
            question = _bandc.spin(q_core, surface, self._spec.title, rng)
            steps = steps_fn(question)
            payload = _payload({**data, "answer": answer, "substage": str(self._spec.stage)})
            return Problem(
                question_template=question,
                steps=steps,
                answer=answer,
                stage=self._spec.stage,
                domain=self._spec.domain,
                problem_type=self._spec.problem_type,
                difficulty=difficulty,
                symbolic_answer=answer,
                cert_payload=payload,
            )

        family, answer, data = _build_data(self._spec.stage, self._spec.title, selected, rng)
        payload = _payload(data)
        is_assembly = "Assembly" in self._spec.title or self._spec.stage.startswith(("43.6", "45.6", "46.6", "47.6", "48.6", "49.6", "51.6"))
        leaf = str(data["certifies_leaf"])
        surface = _object_surface(data)
        steps = (
            _step(f"given: family={family}; {surface}", "given"),
            _step(f"goal: certify {family}", "goal"),
            _step(f"case: {family}/{data['case']}", "case"),
            _step("route: rounded_closure", "route"),
            _step("claim: P0 finite_data declared", "claim"),
            _step(f"prove_leaf: {leaf} rounded_closure family={family}", "prove_leaf"),
            # Payload travels OFF-trace on ``Problem.cert_payload``; the trace
            # keeps only a symbolic recompute marker so no base64 blob reaches
            # the training target. The oracle recomputes from cert_payload.
            _step(f"check: rounded_closure recompute leaf={leaf} via rounded_closure", "check"),
            _step(f"verified_by: {leaf} <- rounded_closure", "verified_by"),
            *(
                (
                    _step(f"lemma: {leaf} exact_leaf recomputable", "lemma"),
                    _step(f"depends_on: {leaf} <- {{P0}}", "depends_on"),
                    _step(f"assemble: target <- {{{leaf}}}", "assemble"),
                    _step(f"check: deps={{{leaf}}}; branches_exhaustive=single", "check"),
                )
                if is_assembly
                else ()
            ),
            _step(f"answer: {answer}", "answer"),
        )
        return Problem(
            question_template=_question(self._spec.title, self._spec.stage, _case(selected), rng, data),
            steps=steps,
            answer=answer,
            stage=self._spec.stage,
            domain=self._spec.domain,
            problem_type=self._spec.problem_type,
            difficulty=difficulty,
            symbolic_answer=answer,
            cert_payload=payload,
        )


def _specs() -> tuple[_Spec, ...]:
    specs: list[_Spec] = []
    stage_configs = [
        (stage, config)
        for stage, config in SUBSTAGE_CONFIGS.items()
        if "." in stage and stage.replace(".", "").isdigit() and 41 <= config.parent_stage <= 57
    ]
    for stage, config in sorted(
        stage_configs,
        key=lambda item: tuple(int(part) for part in item[0].split(".")),
    ):
        specs.append(
            _Spec(
                stage=stage,
                registry=_registry_name(stage),
                class_name=_safe_class_name(stage),
                title=config.name,
                domain=_domain(config),
                problem_type=_registry_name(stage),
            )
        )
    return tuple(specs)


def _register(spec: _Spec) -> None:
    cls = type(
        spec.class_name,
        (_RoundedClosureBase,),
        {"__module__": __name__, "_spec": spec, "__doc__": f"Generator for {spec.stage}: {spec.title}."},
    )
    globals()[spec.class_name] = GeneratorRegistry.register(spec.registry)(cls)
    __all__.append(spec.class_name)


for _spec in _specs():
    _register(_spec)
