"""Exact finite oracle for verified generator payloads (stages 27 and 58-62).

Stage 27 (GEO) routes its geometry-predicate certificates through the same
base64 JSON payload surface (`check: verified_goal data=b64:...`) with
check id ``verified_geometry_predicates`` and the exact-integer predicate ops
``concyclic_det``, ``directed_angle_eq``, ``tangent_line_circle``,
``ratio_product_one``, ``cross_ratio_eq`` and ``similar_orientation``
(TRACES.md Appendix A.2). All predicate arithmetic is integer-exact; there is
no float tolerance anywhere in this module's op table.
"""

from __future__ import annotations

import base64
import json
import math
import re
from typing import Any

from olympiad_data.certification.levels import CertificationLevel
from olympiad_data.certification.oracles import (
    OracleCertification,
    refuted_check,
    unknown_check,
    verified_check,
)
from olympiad_data.certification.oracles._answer_bind import expected_answer
from olympiad_data.generators.base import Problem
from olympiad_data.traces.strategy import StrategyTraceValidationReport

_CHECK_PREFIX = "check: verified_goal data="
_CHECK_IDS = {
    27: "verified_geometry_predicates",
    58: "verified_geometry_exact",
    59: "verified_inequality_exact",
    60: "verified_fe_exact",
    61: "verified_combinatorics_exact",
    62: "verified_mixed_assembly_exact",
    # Breadth band (PLAN §4.3, .agents/notes/archived/ai-notes/07-10-2026/Stage-71-84-Breadth-Plan).
    71: "verified_analysis_sequences_exact",
    72: "verified_analysis_functions_exact",
    73: "verified_complex_exact",
    74: "verified_discrete_algorithms_exact",
    75: "verified_automata_logic_exact",
    76: "verified_dynamics_exact",
    77: "verified_numerical_exact",
    78: "verified_information_learning_exact",
    79: "verified_modeling_exact",
    80: "verified_measure_probability_exact",
    81: "verified_topology_exact",
    82: "verified_category_exact",
    83: "verified_synthesis2_exact",
    84: "verified_broad_proof_exact",
}


def certify(
    problem: Problem,
    trace_report: StrategyTraceValidationReport,
) -> OracleCertification:
    if not trace_report.valid:
        return OracleCertification()
    root = _root_stage(problem.stage)
    if root is None or root not in _CHECK_IDS:
        return OracleCertification()

    # Stages 27 and 58-62 (and the 71-84 breadth band) carry the
    # machine-verification payload out-of-band on ``problem.cert_payload`` so the
    # base64 blob never enters the supervised trace. A single-leaf payload is a
    # JSON object; a multi-leaf assembly whose leaves are independent single-leaf
    # payloads (stage 27.15) is a JSON list of such objects. The legacy in-trace
    # ``check: verified_goal data=`` line is still accepted as a fallback when no
    # out-of-band payload is present (kept for oracle-level tests).
    cert_payload = getattr(problem, "cert_payload", None)
    if cert_payload:
        decoded = _decode_payload(cert_payload.strip())
        if isinstance(decoded, dict) and "sibling_family" in decoded:
            # A beside sibling (generators/beside_siblings) in a verified_goal band:
            # its payload belongs to oracles/beside_siblings.py, not to this checker.
            return OracleCertification()
        payload_datas: list[Any] = list(decoded) if isinstance(decoded, list) else [decoded]
    else:
        payload_datas = [
            _decode_payload(line.removeprefix(_CHECK_PREFIX).strip())
            for line in _trace_lines(problem)
            if line.startswith(_CHECK_PREFIX)
        ]
    if not payload_datas:
        return OracleCertification(
            checks=(
                unknown_check(
                    id="verified_goal",
                    backend="python_exact",
                    kind="verified_goal_payload",
                    message="no verified_goal payload check was emitted",
                ),
            )
        )

    checks = []
    achieved = CertificationLevel.C2_PROOF_LEAF
    recompute_root = root in _RECOMPUTE_ROOTS
    legacy_checks: list[Any] = []
    for index, data in enumerate(payload_datas):
        if not isinstance(data, dict):
            checks.append(
                refuted_check(
                    id="verified_goal",
                    backend="python_exact",
                    kind="verified_goal_payload",
                    message="verified_goal payload is not a JSON object",
                )
            )
            achieved = None
            continue

        check_id = str(data.get("check_id", "verified_goal"))

        # Stages 58-62 carry an independently-recomputable ``leaves`` DAG. The
        # oracle recomputes every leaf value from the RAW givens (grounded in
        # the visible question surface) with a SEPARATE reimplementation, so a
        # wrong generator refutes itself (closes the self-certification trap of
        # the 12.9 oracle-theater pattern). Stage 27 and the 71-84 breadth band
        # keep the legacy single-payload op path unchanged.
        if recompute_root:
            errors, leaf_details = _recompute_verified_goal(problem, data)
            if errors:
                checks.append(
                    refuted_check(
                        id=check_id,
                        backend="python_exact",
                        kind="verified_goal_payload",
                        message="verified_goal leaf recompute failed exact checks",
                        details=tuple(errors),
                    )
                )
                achieved = None
                continue
            for leaf_id, detail in leaf_details:
                checks.append(
                    verified_check(
                        id=check_id,
                        backend="python_exact",
                        kind="verified_goal_payload",
                        message=f"verified_goal leaf {leaf_id} recomputed independently",
                        details=(
                            f"certifies_leaf={leaf_id}",
                            detail,
                            f"substage={data.get('substage', '')}",
                        ),
                    )
                )
            continue

        errors = _payload_errors(problem, data)
        if errors:
            checks.append(
                refuted_check(
                    id=check_id,
                    backend="python_exact",
                    kind="verified_goal_payload",
                    message="verified_goal payload failed exact checks",
                    details=tuple(errors),
                )
            )
            achieved = None
            continue

        payload_checks = data.get("checks")
        if isinstance(payload_checks, list):
            legacy_checks.extend(payload_checks)

        leaf = str(data.get("certifies_leaf", ""))
        checks.append(
            verified_check(
                id=check_id,
                backend="python_exact",
                kind="verified_goal_payload",
                message=f"verified_goal payload {index} recomputed exactly",
                details=(
                    f"certifies_leaf={leaf}",
                    f"family={data.get('family', '')}",
                    f"substage={data.get('substage', '')}",
                ),
            )
        )

    # Independent answer-binding for the legacy roots (27 + 71-84). The
    # consistency path above never binds ``problem.answer`` to a RECOMPUTED
    # value -- it only echoes ``data["answer"]`` (AuditC: a coordinated
    # wrong-answer + self-consistent checks certifies). Recompute the canonical
    # answer from the verified check surface and refuse on mismatch. Families
    # with no registered binder return ``None`` (unbound) and are left on the
    # legacy path unchanged (honest lower-assurance, not a false verify).
    if achieved is not None and not recompute_root and root in _ANSWER_BIND_ROOTS:
        expected = expected_answer(str(problem.stage), legacy_checks)
        if expected is not None and expected != str(problem.answer):
            checks.append(
                refuted_check(
                    id=_CHECK_IDS[root],
                    backend="python_exact",
                    kind="verified_goal_payload",
                    message="verified_goal answer is not bound to the recomputed value",
                    details=(
                        f"recomputed_answer={expected!r}",
                        f"problem_answer={str(problem.answer)!r}",
                        f"substage={problem.stage}",
                    ),
                )
            )
            achieved = None

    return OracleCertification(checks=tuple(checks), achieved_level=achieved)


def _trace_lines(problem: Problem) -> tuple[str, ...]:
    return tuple(str(step.content).strip() for step in problem.steps)


def _root_stage(stage: int | str) -> int | None:
    try:
        return int(str(stage).split(".", 1)[0])
    except ValueError:
        return None


def _decode_payload(payload: str) -> Any:
    if not payload.startswith("b64:"):
        return None
    try:
        raw = base64.urlsafe_b64decode(payload.removeprefix("b64:").encode("ascii"))
        return json.loads(raw.decode("utf-8"))
    except Exception:  # noqa: BLE001 - invalid payload is a refuted check
        return None


# ==========================================================================
# Stages 58-62: independent leaf recompute (question-surface grounded)
#
# These functions are a SEPARATE reimplementation from the generator's
# ``_g_*`` arithmetic on purpose: the two must not be able to share a bug. The
# recompute derives every leaf value from the raw givens and binds the answer
# leaf to ``problem.answer``; it never trusts a generator-asserted value.
# ==========================================================================

_RECOMPUTE_ROOTS = frozenset({58, 59, 60, 61, 62})
# Legacy roots that carry a recomputable answer bound via ``_answer_bind``.
_ANSWER_BIND_ROOTS = frozenset({27} | set(range(71, 85)))
_GROUNDING_FREE = frozenset({0, 1, 2})
_NUMBER_RE = re.compile(r"-?\d+")


def _rg_det(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])


def _rg_dist2(a, b):
    dx = a[0] - b[0]
    dy = a[1] - b[1]
    return dx * dx + dy * dy


def _rg_dot_diff(p, q, r):
    return (p[0] - r[0]) * (q[0] - r[0]) + (p[1] - r[1]) * (q[1] - r[1])


def _rg_power(o, p, r):
    return _rg_dist2(o, p) - r * r


def _rg_midpoint(a, b):
    if (a[0] + b[0]) % 2 or (a[1] + b[1]) % 2:
        raise ValueError("midpoint is not integral")
    return [(a[0] + b[0]) // 2, (a[1] + b[1]) // 2]


def _rg_amgm_gap(x, y):
    return (x + y) * (x + y) - 4 * x * y


def _rg_cauchy_gap(a, b, c, d):
    return (a * d - b * c) ** 2


def _rg_disc(a, b, c):
    return b * b - 4 * a * c


def _rg_bounded_min(p, q, lo, hi):
    # Brute force over the integers of [lo, hi]; the generator completes the square and clamps the vertex.
    if lo > hi:
        raise ValueError("empty interval")
    return min(x * x + p * x + q for x in range(lo, hi + 1))


def _rg_sum_list(vals):
    total = 0
    for v in vals:
        total += v
    return total


def _rg_mul(x, y):
    return x * y


def _rg_sign_legal(m, a, b):
    return m * (b - a)


def _rg_add(x, y):
    return x + y


def _rg_dec(v):
    return v - 1


def _rg_divide(c, k):
    if k == 0 or c % k != 0:
        raise ValueError("non-integral quotient")
    return c // k


def _rg_square(x):
    return x * x


def _rg_isqrt(v):
    r = math.isqrt(v)
    if r * r != v:
        raise ValueError("not a perfect square")
    return r


def _rg_mod(v, m):
    if m <= 0:
        raise ValueError("nonpositive modulus")
    return v % m


def _rg_derangement(n):
    if n < 0:
        raise ValueError("negative n")
    total = 0
    for k in range(n + 1):
        total += (-1) ** k * math.comb(n, k) * math.factorial(n - k)
    return total


def _rg_catalan(n):
    if n < 0:
        raise ValueError("negative n")
    return math.comb(2 * n, n) // (n + 1)


def _rg_burnside(fixed, order):
    if order <= 0:
        raise ValueError("nonpositive group order")
    if len(fixed) != order:
        raise ValueError("one fixed-point count per group element is required")
    if not _rg_action_exists(list(fixed), order):
        # W-GFIX58 (2026-11-06): an integral average is not enough -- the counts must be those of a real action,
        # or the orbit count counts the orbits of nothing (61.4 drew such lists on 250/400 draws).
        raise ValueError("no action of a group of this order has these fixed-point counts")
    total = sum(fixed)
    if total % order:
        raise ValueError("Burnside average is not integral")
    return total // order


def _rg_action_exists(fixed, order):
    """Whether some action of a group of order 2-4, identity listed first, has these fixed-point counts.

    Every such group is abelian (Z2, Z3, Z4, Z2xZ2), so in a G-set with n_H orbits of type G/H an element g fixes
    sum over H containing g of n_H [G:H] points. The orbit multiplicities are solved for from the counts (Moebius
    inversion over the subgroup lattice) and must be non-negative integers; the generator instead draws the
    multiplicities and sums them forward.
    """
    if order not in (2, 3, 4) or any(not isinstance(x, int) or x < 0 for x in fixed):
        return False
    ident, rest = fixed[0], fixed[1:]
    if order in (2, 3):
        if len(set(rest)) != 1:  # every non-identity element generates G
            return False
        free, rem = divmod(ident - rest[0], order)
        return rem == 0 and free >= 0
    for i in range(3):  # Z4: rest[i] is g^2, the other two are g and g^3
        gens = [rest[j] for j in range(3) if j != i]
        if gens[0] != gens[1]:
            continue
        pairs, rem2 = divmod(rest[i] - gens[0], 2)
        free, rem4 = divmod(ident - rest[i] - 2 * pairs, 4) if rem2 == 0 else (-1, 1)
        if rem2 == 0 and pairs >= 0 and rem4 == 0 and free >= 0:
            return True
    for fixed_points in range(min(rest) + 1):  # Z2xZ2: the three involutions
        halves = [x - fixed_points for x in rest]
        if any(h % 2 for h in halves):
            continue
        free, rem = divmod(ident - fixed_points - sum(halves), 4)
        if rem == 0 and free >= 0:
            return True
    return False


def _rg_regular_edges(v, k):
    if 0 <= k <= v - 1 and (v * k) % 2 == 0:
        return v * k // 2
    return "none"


def _rg_handshake(deg):
    total = sum(deg)
    if total % 2:
        return "none"
    # W-GFIX58 (2026-11-06): an even sum is not enough for an edge count -- the sequence must be some simple
    # graph's (61.2.4 drew non-graphical sequences on 281/400 draws). Havel-Hakimi decides it.
    rest = sorted(deg, reverse=True)
    while rest and rest[0] > 0:
        head, rest = rest[0], rest[1:]
        if head > len(rest):
            raise ValueError("degree sequence is not graphical")
        rest = sorted([x - 1 for x in rest[:head]] + rest[head:], reverse=True)
        if rest and rest[-1] < 0:
            raise ValueError("degree sequence is not graphical")
    return total // 2


def _rg_crt2(r1, m1, r2, m2):
    if m1 <= 0 or m2 <= 0:
        raise ValueError("nonpositive modulus")
    x = r1 % m1
    for _ in range(m1 * m2 + 1):
        if x % m2 == r2 % m2:
            return x
        x += m1
    raise ValueError("no CRT solution")


def _rg_affine_mod(x, a, b, n):
    if n <= 0:
        raise ValueError("nonpositive modulus")
    return (a * x + b) % n


def _rg_affine_compose2(x, a, b, n):
    return _rg_affine_mod(_rg_affine_mod(x, a, b, n), a, b, n)


def _rg_affine_fit(p0, p1):
    if p1[0] == p0[0]:
        raise ValueError("degenerate affine fit")
    if (p1[1] - p0[1]) % (p1[0] - p0[0]):
        raise ValueError("non-integral slope")
    a = (p1[1] - p0[1]) // (p1[0] - p0[0])
    b = p0[1] - a * p0[0]
    return [a, b]


def _rg_parity_partition(n):
    evens = 0
    for x in range(n):
        if x % 2 == 0:
            evens += 1
    return [evens, n - evens]


def _rg_table_compose2(table, x0):
    mapping: dict[int, int] = {}
    for pair in table:
        mapping[pair[0]] = pair[1]
    return mapping[mapping[x0]]


def _rg_odd_transport(c, k, v):
    # g = f - c odd => g(0) = 0, so f(0) = c; g(-k) = -g(k), so f(-k) = c - (v - c). Answer f(-k) + f(0).
    f0 = c
    f_minus_k = c - (v - c)
    return f_minus_k + f0


_RG: dict[str, Any] = {
    "det": _rg_det,
    "dist2": _rg_dist2,
    "dot_diff": _rg_dot_diff,
    "power": _rg_power,
    "midpoint": _rg_midpoint,
    "amgm_gap": _rg_amgm_gap,
    "cauchy_gap": _rg_cauchy_gap,
    "disc": _rg_disc,
    "bounded_min": _rg_bounded_min,
    "sum_list": _rg_sum_list,
    "mul": _rg_mul,
    "sign_legal": _rg_sign_legal,
    "add": _rg_add,
    "dec": _rg_dec,
    "divide": _rg_divide,
    "square": _rg_square,
    "isqrt": _rg_isqrt,
    "mod": _rg_mod,
    "derangement": _rg_derangement,
    "catalan": _rg_catalan,
    "burnside": _rg_burnside,
    "regular_edges": _rg_regular_edges,
    "handshake": _rg_handshake,
    "crt2": _rg_crt2,
    "affine_mod": _rg_affine_mod,
    "affine_compose2": _rg_affine_compose2,
    "affine_fit": _rg_affine_fit,
    "parity_partition": _rg_parity_partition,
    "table_compose2": _rg_table_compose2,
    "odd_transport": _rg_odd_transport,
}


def _surface_ints(surface: str) -> set[int]:
    return {int(m.group(0)) for m in _NUMBER_RE.finditer(surface)}


def _raw_ints(value: Any) -> list[int]:
    """Flatten the plain integer literals in a (possibly nested) arg value.

    ``{"$ref": ...}`` references and non-integer scalars contribute nothing.
    """

    if isinstance(value, bool):  # bool is an int subclass; never a raw literal
        return []
    if isinstance(value, int):
        return [value]
    if isinstance(value, list):
        out: list[int] = []
        for item in value:
            out.extend(_raw_ints(item))
        return out
    return []


def _stringify_leaf(value: Any) -> str:
    if isinstance(value, list):
        return ",".join(str(int(x)) for x in value)
    return str(value)


def _recompute_verified_goal(
    problem: Problem, data: dict[str, Any]
) -> tuple[list[str], list[tuple[str, str]]]:
    """Return (errors, [(leaf_id, detail), ...]) for a 58-62 payload.

    Independently recomputes each leaf from the raw givens, checks grounding in
    the visible surface, validates the dependency DAG, and binds the answer
    leaf to ``problem.answer``.
    """

    errors: list[str] = []
    root = _root_stage(problem.stage)
    if root is None:
        return (["problem stage is not a numeric verified_goal stage"], [])
    expected_check = _CHECK_IDS[root]

    if data.get("substage") != str(problem.stage):
        errors.append(
            f"stage binding mismatch payload={data.get('substage')!r} problem={problem.stage!r}"
        )
    if data.get("check_id") != expected_check:
        errors.append(
            f"check id mismatch payload={data.get('check_id')!r} expected={expected_check!r}"
        )
    if data.get("answer") != problem.answer:
        errors.append(
            f"answer field mismatch payload={data.get('answer')!r} problem={problem.answer!r}"
        )

    surface = data.get("surface")
    visible = problem.question_template + "\n" + "\n".join(_trace_lines(problem))
    if not isinstance(surface, str) or surface not in visible:
        errors.append("payload surface is not bound to the visible question or trace")
        surface = ""
    grounded = _surface_ints(surface) | _GROUNDING_FREE

    leaves = data.get("leaves")
    if not isinstance(leaves, list) or not leaves:
        errors.append("leaves must be a nonempty list")
        return (errors, [])

    env: dict[str, Any] = {}
    order: list[str] = []
    details: list[tuple[str, str]] = []
    for index, leaf in enumerate(leaves):
        if not isinstance(leaf, dict):
            errors.append(f"leaf {index} is not an object")
            continue
        leaf_id = leaf.get("id")
        op = leaf.get("op")
        args = leaf.get("args")
        claimed = leaf.get("value")
        if not isinstance(leaf_id, str) or not re.fullmatch(r"[A-Z][A-Za-z0-9_]*", leaf_id):
            errors.append(f"leaf {index} id must be an uppercase proof-leaf id")
            continue
        if op not in _RG:
            errors.append(f"leaf {leaf_id} uses unsupported recompute op {op!r}")
            continue
        if not isinstance(args, dict):
            errors.append(f"leaf {leaf_id} args must be an object")
            continue

        resolved: dict[str, Any] = {}
        arg_error = False
        for name, value in args.items():
            if isinstance(value, dict) and "$ref" in value:
                ref = value["$ref"]
                if ref not in env:
                    errors.append(f"leaf {leaf_id} references unknown leaf {ref!r}")
                    arg_error = True
                    break
                resolved[name] = env[ref]
                continue
            # Raw literal argument: every integer must be visible in the surface.
            for literal in _raw_ints(value):
                if literal not in grounded:
                    errors.append(
                        f"leaf {leaf_id} arg {name}={literal} is not grounded in the surface"
                    )
                    arg_error = True
            resolved[name] = value
        if arg_error:
            continue

        try:
            recomputed = _RG[op](**resolved)
        except TypeError as exc:
            errors.append(f"leaf {leaf_id} op {op} bad arguments: {exc}")
            continue
        except (ValueError, KeyError, ZeroDivisionError, IndexError) as exc:
            errors.append(f"leaf {leaf_id} op {op} recompute error: {type(exc).__name__}: {exc}")
            continue

        if recomputed != claimed:
            errors.append(
                f"leaf {leaf_id} recompute {recomputed!r} != asserted value {claimed!r}"
            )
            continue
        env[leaf_id] = recomputed
        order.append(leaf_id)
        details.append((leaf_id, f"op={op}"))

    if errors:
        return (errors, [])

    answer_leaf = data.get("answer_leaf")
    if answer_leaf not in env:
        return ([f"answer_leaf {answer_leaf!r} is not a recomputed leaf"], [])
    if answer_leaf != order[-1]:
        errors.append("answer_leaf must be the final (result) leaf")
    if _stringify_leaf(env[answer_leaf]) != str(problem.answer):
        errors.append(
            f"answer {problem.answer!r} does not match recomputed leaf "
            f"{answer_leaf}={_stringify_leaf(env[answer_leaf])!r}"
        )

    # Multi-leaf assemblies must form a real chain: every leaf after the first
    # consumes a prior leaf (otherwise a decorative second leaf would inflate a
    # single computation to C3). Single-leaf (C2) payloads skip this.
    if len(order) >= 2:
        for leaf in leaves:
            if leaf.get("id") == order[0]:
                continue
            refs = [v["$ref"] for v in leaf.get("args", {}).values() if isinstance(v, dict) and "$ref" in v]
            if not refs:
                errors.append(f"assembly leaf {leaf.get('id')} consumes no prior leaf (decorative)")

    if errors:
        return (errors, [])
    return ([], details)


def _payload_errors(problem: Problem, data: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    root = _root_stage(problem.stage)
    if root is None:
        return ["problem stage is not a numeric verified_goal stage"]
    expected_check = _CHECK_IDS[root]

    if data.get("answer") != problem.answer:
        errors.append(f"answer binding mismatch payload={data.get('answer')!r} problem={problem.answer!r}")
    if data.get("substage") != str(problem.stage):
        errors.append(f"stage binding mismatch payload={data.get('substage')!r} problem={problem.stage!r}")
    if data.get("check_id") != expected_check:
        errors.append(f"check id mismatch payload={data.get('check_id')!r} expected={expected_check!r}")
    if not re.fullmatch(r"[A-Z][A-Za-z0-9_]*", str(data.get("certifies_leaf", ""))):
        errors.append("certifies_leaf must be an uppercase proof leaf id")

    surface = data.get("surface")
    visible = problem.question_template + "\n" + "\n".join(_trace_lines(problem))
    if not isinstance(surface, str) or surface not in visible:
        errors.append("payload surface is not bound to the visible question or trace")

    checks = data.get("checks")
    if not isinstance(checks, list) or not checks:
        errors.append("checks must be a nonempty list")
        return errors
    for index, check in enumerate(checks):
        if not isinstance(check, dict):
            errors.append(f"check {index} is not an object")
            continue
        try:
            _verify_check(check)
        except ValueError as exc:
            errors.append(f"check {index}: {exc}")
    return errors


def _verify_check(check: dict[str, Any]) -> None:
    op = check.get("op")
    if op == "eq":
        if check.get("left") != check.get("right"):
            raise ValueError(f"{check.get('left')!r} != {check.get('right')!r}")
        return
    if op == "positive":
        if _number(check.get("value")) <= 0:
            raise ValueError("value is not positive")
        return
    if op == "nonzero":
        if _number(check.get("value")) == 0:
            raise ValueError("value is zero")
        return
    if op == "sum":
        values = _int_list(check.get("values"))
        expected = _int(check.get("equals"))
        actual = sum(values)
        if actual != expected:
            raise ValueError(f"sum {actual} != {expected}")
        return
    if op == "square":
        value = _int(check.get("value"))
        expected = _int(check.get("equals"))
        if value * value != expected:
            raise ValueError("square does not match")
        return
    if op == "compare_ge":
        if _number(check.get("left")) < _number(check.get("right")):
            raise ValueError("left is less than right")
        return
    if op == "bounded_square_min":
        lo = _int(check.get("lo"))
        hi = _int(check.get("hi"))
        minimum = _int(check.get("minimum"))
        if lo > hi:
            raise ValueError("bounded range has lo > hi")
        actual = min(x * x for x in range(lo, hi + 1))
        if actual != minimum:
            raise ValueError(f"bounded square minimum {actual} != {minimum}")
        return
    if op == "det_zero":
        actual = _det(_point(check.get("a")), _point(check.get("b")), _point(check.get("c"))) == 0
        if actual is not _bool(check.get("expected")):
            raise ValueError("det_zero expectation does not match")
        return
    if op == "dot_zero":
        actual = _dot(_int_list(check.get("u")), _int_list(check.get("v"))) == 0
        if actual is not _bool(check.get("expected")):
            raise ValueError("dot_zero expectation does not match")
        return
    if op == "circle_membership":
        actual = _dist2(_point(check.get("center")), _point(check.get("point"))) == _int(check.get("radius2"))
        if actual is not _bool(check.get("expected")):
            raise ValueError("circle membership expectation does not match")
        return
    if op == "ratio_equal":
        a = _int(check.get("a"))
        b = _int(check.get("b"))
        c = _int(check.get("c"))
        d = _int(check.get("d"))
        if b == 0 or d == 0:
            raise ValueError("ratio denominator is zero")
        _require_expected(check, a * d == c * b, "ratio equality")
        return
    if op == "midpoint_num":
        a = _point(check.get("a"))
        b = _point(check.get("b"))
        midpoint_num = _point(check.get("midpoint_num"))
        _require_expected(
            check,
            midpoint_num == [a[0] + b[0], a[1] + b[1]],
            "midpoint numerator equality",
        )
        return
    if op == "distance2":
        actual = _dist2(_point(check.get("a")), _point(check.get("b")))
        expected = _int(check.get("equals"))
        if actual != expected:
            raise ValueError(f"distance2 {actual} != {expected}")
        return
    if op == "substitution_legal":
        domain = set(_int_list(check.get("domain")))
        substitutions = _int_pairs(check.get("substitutions"))
        if not domain:
            raise ValueError("substitution domain is empty")
        actual = all(left in domain and right in domain for left, right in substitutions)
        _require_expected(check, actual, "substitution legality")
        return
    if op == "odd_zero":
        _require_expected(check, _int(check.get("f0")) == 0, "oddness at zero")
        return
    if op == "function_table":
        domain = set(_int_list(check.get("domain")))
        table = _int_pairs(check.get("table"))
        assigned: dict[int, int] = {}
        legal_inputs = True
        single_valued = True
        for arg, value in table:
            if arg not in domain:
                legal_inputs = False
                continue
            previous = assigned.get(arg)
            if previous is not None and previous != value:
                single_valued = False
            assigned[arg] = value
        actual = legal_inputs and single_valued and set(assigned) == domain
        _require_expected(check, actual, "function-table validity")
        return
    if op == "affine_table":
        domain = _int_list(check.get("domain"))
        a = _int(check.get("a"))
        b = _int(check.get("b"))
        table = _int_pairs(check.get("table"))
        if table != [(x, a * x + b) for x in domain]:
            raise ValueError("affine table mismatch")
        return
    if op == "partition":
        if not _partition_ok(_int_list(check.get("universe")), _list_of_int_lists(check.get("branches"))):
            raise ValueError("branches are not disjoint and exhaustive")
        return
    if op == "derangement":
        n = _int(check.get("n"))
        expected = _int(check.get("equals"))
        if n < 0:
            raise ValueError("derangement n is negative")
        actual = sum((-1) ** k * math.comb(n, k) * math.factorial(n - k) for k in range(n + 1))
        if actual != expected:
            raise ValueError(f"derangement {actual} != {expected}")
        return
    if op == "regular_graph_gate":
        vertices = _int(check.get("vertices"))
        degree = _int(check.get("degree"))
        feasible = 0 <= degree <= max(0, vertices - 1) and vertices >= 0 and vertices * degree % 2 == 0
        if feasible is not _bool(check.get("feasible")):
            raise ValueError("regular graph feasibility mismatch")
        return
    if op == "bipartite_edge_gate":
        left = _int(check.get("left"))
        right = _int(check.get("right"))
        edges = _int(check.get("edges"))
        actual = left >= 0 and right >= 0 and 0 <= edges <= left * right
        _require_expected(check, actual, "bipartite edge feasibility")
        return
    if op == "tree_edges":
        vertices = _int(check.get("vertices"))
        edges = _int(check.get("edges"))
        if vertices < 1 or edges != vertices - 1:
            raise ValueError("tree edge count mismatch")
        return
    if op == "burnside":
        fixed_counts = _int_list(check.get("fixed_counts"))
        group_order = _int(check.get("group_order"))
        expected = _int(check.get("equals"))
        if group_order <= 0:
            raise ValueError("group order is not positive")
        total = sum(fixed_counts)
        if total % group_order or total // group_order != expected:
            raise ValueError("Burnside average mismatch")
        return
    if op == "catalan":
        n = _int(check.get("n"))
        expected = _int(check.get("equals"))
        if n < 0:
            raise ValueError("Catalan index is negative")
        actual = math.comb(2 * n, n) // (n + 1)
        if actual != expected:
            raise ValueError(f"Catalan {actual} != {expected}")
        return
    if op == "mod":
        value = _int(check.get("value"))
        modulus = _int(check.get("modulus"))
        expected = _int(check.get("equals"))
        if modulus <= 0:
            raise ValueError("modulus is not positive")
        if value % modulus != expected:
            raise ValueError("mod residue mismatch")
        return
    if op == "handoff_eq":
        _require_expected(
            check,
            check.get("source") == check.get("target"),
            "leaf handoff equality",
        )
        return
    if op == "concyclic_det":
        points = [_point(check.get(key)) for key in ("a", "b", "c", "d")]
        rows = [[x * x + y * y, x, y, 1] for x, y in points]
        _require_expected(check, _det4(rows) == 0, "concyclicity determinant")
        return
    if op == "directed_angle_eq":
        u1 = _point(check.get("u1"))
        v1 = _point(check.get("v1"))
        u2 = _point(check.get("u2"))
        v2 = _point(check.get("v2"))
        for vector in (u1, v1, u2, v2):
            if vector == [0, 0]:
                raise ValueError("directed angle direction vector is zero")
        # tan-equality mod pi: cross(u1,v1)*dot(u2,v2) == cross(u2,v2)*dot(u1,v1)
        actual = _cross(u1, v1) * _dot(u2, v2) == _cross(u2, v2) * _dot(u1, v1)
        _require_expected(check, actual, "directed angle equality mod pi")
        return
    if op == "tangent_line_circle":
        p = _point(check.get("p"))
        q = _point(check.get("q"))
        center = _point(check.get("center"))
        radius2 = _int(check.get("radius2"))
        if p == q:
            raise ValueError("tangent line requires two distinct points")
        if radius2 <= 0:
            raise ValueError("tangent circle requires positive radius2")
        direction = [q[0] - p[0], q[1] - p[1]]
        offset = [center[0] - p[0], center[1] - p[1]]
        lhs = _cross(direction, offset) ** 2
        rhs = radius2 * _dot(direction, direction)
        _require_expected(check, lhs == rhs, "line-circle tangency")
        return
    if op == "ratio_product_one":
        ratios = _int_pairs(check.get("ratios"))
        sign = _int(check.get("sign"))
        if sign not in {1, -1}:
            raise ValueError("ratio product sign must be 1 or -1")
        if not ratios:
            raise ValueError("ratio product requires at least one ratio")
        if any(denominator == 0 for _numerator, denominator in ratios):
            raise ValueError("ratio denominator is zero")
        numerator_product = 1
        denominator_product = 1
        for numerator, denominator in ratios:
            numerator_product *= numerator
            denominator_product *= denominator
        _require_expected(
            check,
            numerator_product == sign * denominator_product,
            "signed ratio product",
        )
        return
    if op == "cross_ratio_eq":
        parameters = _int_list(check.get("t"))
        equals = _int_list(check.get("equals"))
        if len(parameters) != 4 or len(set(parameters)) != 4:
            raise ValueError("cross ratio requires four distinct parameters")
        if len(equals) != 2 or equals[1] == 0:
            raise ValueError("cross ratio target must be [p, q] with q != 0")
        t1, t2, t3, t4 = parameters
        p, q = equals
        actual = (t1 - t3) * (t2 - t4) * q == (t1 - t4) * (t2 - t3) * p
        _require_expected(check, actual, "cross ratio equality")
        return
    if op == "similar_orientation":
        a = _point(check.get("a"))
        b = _point(check.get("b"))
        c = _point(check.get("c"))
        a2 = _point(check.get("a2"))
        b2 = _point(check.get("b2"))
        c2 = _point(check.get("c2"))
        reflect = _bool(check.get("reflect", False))
        u = [b[0] - a[0], b[1] - a[1]]
        v = [c[0] - a[0], c[1] - a[1]]
        u2 = [b2[0] - a2[0], b2[1] - a2[1]]
        v2 = [c2[0] - a2[0], c2[1] - a2[1]]
        if reflect:
            u2 = [u2[0], -u2[1]]
            v2 = [v2[0], -v2[1]]
        for vector in (u, v, u2, v2):
            if vector == [0, 0]:
                raise ValueError("similarity requires nondegenerate side vectors")
        # Direct similarity over Z[i]: u * v2 == v * u2 as Gaussian integers.
        actual = _gaussian_mul(u, v2) == _gaussian_mul(v, u2)
        _require_expected(check, actual, "spiral similarity orientation")
        return
    breadth_op = _breadth_ops().get(op) if isinstance(op, str) else None
    if breadth_op is not None:
        try:
            breadth_op(check)
        except ValueError:
            raise
        except Exception as exc:
            # Payloads are hostile data: a malformed structure must REFUTE
            # (fail closed), never crash the certification pipeline.
            raise ValueError(
                f"malformed payload for op {op!r}: {type(exc).__name__}: {exc}"
            ) from exc
        return
    raise ValueError(f"unsupported verified_goal check op {op!r}")


_BREADTH_OPS: dict[str, Any] | None = None


def _breadth_ops() -> dict[str, Any]:
    """Lazy merged dispatch table for the stage 71-84 breadth-band ops.

    Ops live in per-family ``_ops_*`` modules (PLAN §3 recommends per-family
    modules over one giant if-chain). ``merge_ops`` raises on any duplicate
    op name, including collisions with the legacy if-chain ops above.
    """

    global _BREADTH_OPS
    if _BREADTH_OPS is None:
        from olympiad_data.certification.oracles import (
            _ops_analysis,
            _ops_complex,
            _ops_discrete,
            _ops_dynamics,
            _ops_information,
            _ops_siblings,
            _ops_structure,
            _ops_synthesis,
        )
        from olympiad_data.certification.oracles._ops_util import merge_ops

        merged = merge_ops(
            _ops_analysis.OPS,
            _ops_complex.OPS,
            _ops_discrete.OPS,
            _ops_dynamics.OPS,
            _ops_information.OPS,
            _ops_siblings.OPS,
            _ops_structure.OPS,
            _ops_synthesis.OPS,
        )
        legacy_collisions = merged.keys() & _LEGACY_OP_NAMES
        if legacy_collisions:
            raise ValueError(
                f"breadth ops shadow legacy verified_goal ops: {sorted(legacy_collisions)}"
            )
        _BREADTH_OPS = merged
    return _BREADTH_OPS


_LEGACY_OP_NAMES = frozenset(
    {
        "eq",
        "positive",
        "nonzero",
        "sum",
        "square",
        "compare_ge",
        "bounded_square_min",
        "det_zero",
        "dot_zero",
        "circle_membership",
        "ratio_equal",
        "midpoint_num",
        "distance2",
        "substitution_legal",
        "odd_zero",
        "function_table",
        "affine_table",
        "partition",
        "derangement",
        "regular_graph_gate",
        "bipartite_edge_gate",
        "tree_edges",
        "burnside",
        "catalan",
        "mod",
        "handoff_eq",
        "concyclic_det",
        "directed_angle_eq",
        "tangent_line_circle",
        "ratio_product_one",
        "cross_ratio_eq",
        "similar_orientation",
    }
)


def _int(value: Any) -> int:
    if not isinstance(value, int):
        raise ValueError(f"expected int, got {value!r}")
    return value


def _number(value: Any) -> int | float:
    if not isinstance(value, (int, float)):
        raise ValueError(f"expected number, got {value!r}")
    return value


def _bool(value: Any) -> bool:
    if not isinstance(value, bool):
        raise ValueError(f"expected bool, got {value!r}")
    return value


def _require_expected(check: dict[str, Any], actual: bool, label: str) -> None:
    expected = _bool(check.get("expected", True))
    if actual is not expected:
        raise ValueError(f"{label} actual={actual} expected={expected}")


def _int_list(value: Any) -> list[int]:
    if not isinstance(value, list) or not all(isinstance(item, int) for item in value):
        raise ValueError(f"expected int list, got {value!r}")
    return list(value)


def _point(value: Any) -> list[int]:
    point = _int_list(value)
    if len(point) != 2:
        raise ValueError(f"expected 2D point, got {value!r}")
    return point


def _int_pairs(value: Any) -> list[tuple[int, int]]:
    if not isinstance(value, list):
        raise ValueError(f"expected list of pairs, got {value!r}")
    pairs: list[tuple[int, int]] = []
    for item in value:
        if not isinstance(item, list) or len(item) != 2 or not all(isinstance(part, int) for part in item):
            raise ValueError(f"expected int pair, got {item!r}")
        pairs.append((item[0], item[1]))
    return pairs


def _list_of_int_lists(value: Any) -> list[list[int]]:
    if not isinstance(value, list):
        raise ValueError(f"expected list of int lists, got {value!r}")
    return [_int_list(item) for item in value]


def _det(a: list[int], b: list[int], c: list[int]) -> int:
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _dist2(a: list[int], b: list[int]) -> int:
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2


def _dot(left: list[int], right: list[int]) -> int:
    if len(left) != len(right):
        raise ValueError("dot product length mismatch")
    return sum(a * b for a, b in zip(left, right))


def _cross(left: list[int], right: list[int]) -> int:
    return left[0] * right[1] - left[1] * right[0]


def _gaussian_mul(left: list[int], right: list[int]) -> tuple[int, int]:
    return (
        left[0] * right[0] - left[1] * right[1],
        left[0] * right[1] + left[1] * right[0],
    )


def _det3(m: list[list[int]]) -> int:
    return (
        m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
        - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
        + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0])
    )


def _det4(rows: list[list[int]]) -> int:
    total = 0
    for column in range(4):
        minor = [[rows[row][col] for col in range(4) if col != column] for row in range(1, 4)]
        sign = -1 if column % 2 else 1
        total += sign * rows[0][column] * _det3(minor)
    return total


def _partition_ok(universe: list[int], branches: list[list[int]]) -> bool:
    universe_set = set(universe)
    if len(universe_set) != len(universe):
        return False
    seen: set[int] = set()
    for branch in branches:
        branch_set = set(branch)
        if not branch or len(branch_set) != len(branch):
            return False
        if branch_set - universe_set or seen & branch_set:
            return False
        seen.update(branch_set)
    return seen == universe_set
