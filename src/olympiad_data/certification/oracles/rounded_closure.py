"""Exact finite oracle for stages 41-57 rounded closure payloads."""

from __future__ import annotations

import base64
import json
import math
import re
from fractions import Fraction
from typing import Any

import sympy
from sympy.ntheory.modular import crt as _sympy_crt
from sympy.ntheory.residue_ntheory import n_order as _sympy_n_order
from sympy.solvers.diophantine.diophantine import diop_DN as _sympy_diop_DN

from olympiad_data.certification.levels import CertificationLevel
from olympiad_data.certification.oracles import (
    OracleCertification,
    refuted_check,
    unknown_check,
    verified_check,
)
from olympiad_data.generators.base import Problem
from olympiad_data.traces.strategy import StrategyTraceValidationReport

# ---------------------------------------------------------------------------
# Independent primitive recomputation (verification-theater fix).
#
# This oracle MUST NOT import the generator's compute functions. If a generator
# primitive is buggy, importing it would make oracle and generator agree on the
# same wrong answer and certify it VERIFIED — a wrong Catalan C_6=113 (true 132)
# was demonstrated to certify this way. Every math primitive the oracle uses is
# reimplemented below independently (stdlib / sympy) so the recompute is a
# genuine second opinion. ``_is_prime`` and ``_vp`` (defined later) already
# followed this pattern; the remaining nine now do too.
# ---------------------------------------------------------------------------


def _isqrt(n: int) -> int:
    """Integer floor square root; -1 for negatives (generator contract)."""
    return math.isqrt(n) if n >= 0 else -1


def binom(n: int, k: int) -> int:
    return math.comb(n, k) if 0 <= k <= n else 0


def ff(x) -> str:
    """Render an int/Fraction with a proper unicode minus."""
    x = Fraction(x)
    s = str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"
    return s.replace("-", "−")


def _factorize(n: int) -> dict[int, int]:
    """Prime factorization as {prime: exponent} (independent of generator)."""
    return {int(prime): int(exp) for prime, exp in sympy.factorint(n).items()}


def _phi(n: int) -> int:
    """Euler's totient (independent of generator)."""
    return int(sympy.totient(n))


def _mult_order(a: int, n: int) -> int:
    """Multiplicative order of a mod n; requires gcd(a, n) == 1."""
    return int(_sympy_n_order(a, n))


def _crt(a1: int, m1: int, a2: int, m2: int):
    """Least nonnegative x < lcm(m1, m2) with x ≡ a_i (mod m_i), else None."""
    result = _sympy_crt([m1, m2], [a1, a2])
    if result is None:
        return None
    residue, _modulus = result
    lcm = m1 * m2 // math.gcd(m1, m2)
    return int(residue % lcm)


def _pell_step(D: int, x: int, y: int) -> tuple[int, int]:
    """(x + y√D)^2 = (x² + Dy²) + 2xy√D — exact algebra, independent."""
    return x * x + D * y * y, 2 * x * y


def _pell_fundamental(D: int) -> tuple[int, int]:
    """Fundamental solution of x² − Dy² = 1 (independent, via sympy diop_DN)."""
    solutions = _sympy_diop_DN(D, 1)
    candidates = [(int(x), int(y)) for x, y in solutions if x > 0 and y > 0]
    x, y = min(candidates, key=lambda pair: pair[1])
    return x, y

_CHECK_PREFIX = "check: rounded_closure data="


def certify(
    problem: Problem,
    trace_report: StrategyTraceValidationReport,
) -> OracleCertification:
    if not trace_report.valid:
        return OracleCertification()
    root = _root_stage(problem.stage)
    if root is None or not 41 <= root <= 57:
        return OracleCertification()

    # Band-C migrated families (41-49): off-trace cert_payload, independent
    # recompute (no b64 training target). Legacy 50-57 fall through below.
    bandc = _certify_bandc(problem)
    if bandc is not None:
        return bandc

    # Stage 57 carries its exact-finite payload out-of-band on
    # ``problem.cert_payload`` (no base64 blob in the supervised trace); prefer
    # it and fall back to the legacy in-trace ``check: rounded_closure data=``
    # line only when no out-of-band payload is present.
    cert_payload = getattr(problem, "cert_payload", None)
    if cert_payload:
        payloads: tuple[str, ...] = (cert_payload.strip(),)
    else:
        payloads = tuple(
            line.removeprefix(_CHECK_PREFIX).strip()
            for line in _trace_lines(problem)
            if line.startswith(_CHECK_PREFIX)
        )
    if not payloads:
        return OracleCertification(
            checks=(
                unknown_check(
                    id="rounded_closure",
                    backend="python_exact",
                    kind="rounded_closure_payload",
                    message="no rounded_closure payload check was emitted",
                ),
            )
        )

    checks = []
    achieved = CertificationLevel.C2_PROOF_LEAF
    for index, payload in enumerate(payloads):
        data = _decode_payload(payload)
        if not isinstance(data, dict):
            checks.append(
                refuted_check(
                    id="rounded_closure",
                    backend="python_exact",
                    kind="rounded_closure_payload",
                    message="rounded_closure payload is not a JSON object",
                )
            )
            achieved = None
            continue

        errors = _payload_errors(problem, data)
        if errors:
            checks.append(
                refuted_check(
                    id="rounded_closure",
                    backend="python_exact",
                    kind="rounded_closure_payload",
                    message="rounded_closure payload failed exact finite checks",
                    details=tuple(errors),
                )
            )
            achieved = None
            continue

        leaf = str(data.get("certifies_leaf", ""))
        checks.append(
            verified_check(
                id="rounded_closure",
                backend="python_exact",
                kind="rounded_closure_payload",
                message=f"rounded_closure payload {index} recomputed exactly",
                details=(f"certifies_leaf={leaf}", f"family={data.get('family', '')}"),
            )
        )

    return OracleCertification(
        checks=tuple(checks),
        achieved_level=achieved,
    )


def _trace_lines(problem: Problem) -> tuple[str, ...]:
    return tuple(str(step.content).strip() for step in problem.steps)


def _root_stage(stage: int | str) -> int | None:
    head = str(stage).split(".", 1)[0]
    try:
        return int(head)
    except ValueError:
        return None


def _decode_payload(payload: str) -> Any:
    if not payload.startswith("b64:"):
        return None
    try:
        raw = base64.urlsafe_b64decode(payload.removeprefix("b64:").encode("ascii"))
        return json.loads(raw.decode("utf-8"))
    except Exception:  # noqa: BLE001 - invalid payload becomes a refuted check
        return None


def _payload_errors(problem: Problem, data: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if data.get("answer") != problem.answer:
        errors.append(f"answer binding mismatch payload={data.get('answer')!r} problem={problem.answer!r}")
    if data.get("substage") != str(problem.stage):
        errors.append(f"stage binding mismatch payload={data.get('substage')!r} problem={problem.stage!r}")
    if not re.fullmatch(r"[A-Z][A-Za-z0-9_]*", str(data.get("certifies_leaf", ""))):
        errors.append("certifies_leaf must be an uppercase proof leaf id")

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
    # Stage-57 formal atoms: bind the answer to the RECOMPUTED verdict (not the
    # generator's echoed string), so a mislabeled valid/invalid structure refuses.
    if _root_stage(data.get("substage")) == 57 and isinstance(checks[0], dict):
        try:
            expected = _formal_atom_expected_answer(checks[0])
        except ValueError:
            expected = None
        if expected is not None and str(problem.answer) != expected:
            errors.append(
                f"formal-atom answer {str(problem.answer)!r} does not match recomputed {expected!r}")
    if "geometry_closure" in data and _root_stage(data.get("substage")) in {48, 49}:
        errors.extend(_geometry_payload_binding_errors(str(problem.stage), data.get("geometry_closure"), checks))
    return errors


def _vec(a: list[int], b: list[int]) -> list[int]:
    return [b[0] - a[0], b[1] - a[1]]


def _det_points(a: list[int], b: list[int], c: list[int]) -> int:
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _has_noncollinear_triple(points: list[list[int]]) -> bool:
    for i, a in enumerate(points):
        for j, b in enumerate(points):
            if j <= i:
                continue
            for k, c in enumerate(points):
                if k <= j:
                    continue
                if _det_points(a, b, c) != 0:
                    return True
    return False


def _verify_geometry_child(child: dict[str, Any], expected_kind: str) -> None:
    if child.get("kind") != expected_kind:
        raise ValueError(f"geometry assembly child expected {expected_kind!r}, got {child.get('kind')!r}")
    _verify_check({"op": _geometry_op_for_kind(expected_kind), **child})


def _geometry_op_for_kind(kind: str) -> str:
    child_ops = {
        "cyclic": "geo_cyclic_coordinates",
        "tangent_secant": "geo_tangent_secant_power",
        "parallel": "geo_parallel_line",
        "angle_sum": "geo_directed_angle_sum",
        "midpoint_centroid": "geo_midpoint_centroid",
        "complex_rotation": "geo_complex_multiply",
        "inversion": "geo_inversion_distance",
        "barycentric": "geo_barycentric_mass_ratio",
        "roots_unity": "geo_roots_unity_angle",
        "homothety": "geo_homothety_chain",
        "synthetic_assembly": "geo_synthetic_assembly",
        "transform_assembly": "geo_transform_assembly",
    }
    if kind not in child_ops:
        raise ValueError(f"unsupported geometry kind {kind!r}")
    return child_ops[kind]


def _geometry_payload_binding_errors(stage: str, payload: Any, checks: list[Any]) -> list[str]:
    contracts: dict[str, tuple[str, tuple[str, ...], tuple[str, ...]]] = {
        "48.1": ("cyclic", ("geo_cyclic_coordinates",), ("min_points", "noncollinear")),
        "48.2": ("tangent_secant", ("geo_tangent_secant_power",), ("external_order", "far_segment", "center_distance_num", "radius_num", "power")),
        "48.3": ("parallel", ("geo_parallel_line",), ("point_a", "point_a2", "point_b", "point_b2", "distinct_lines")),
        "48.4": ("angle_sum", ("geo_directed_angle_sum",), ()),
        "48.5": ("midpoint_centroid", ("geo_midpoint_centroid",), ("midpoint_den", "centroid_den", "area2", "segment_degenerate", "noncollinear")),
        "48.6": ("synthetic_assembly", ("geo_cyclic_coordinates", "geo_midpoint_centroid", "geo_synthetic_assembly"), ("leaves", "children")),
        "49.1": ("complex_rotation", ("geo_complex_multiply",), ("unit_rot", "rot_norm2", "z_norm2", "image_norm2")),
        "49.2": ("inversion", ("geo_inversion_distance",), ("radius2", "source_not_center", "integer_image")),
        "49.3": ("barycentric", ("geo_barycentric_mass_ratio",), ("vertices", "total_mass")),
        "49.4": ("roots_unity", ("geo_roots_unity_angle",), ("wrapped_k",)),
        "49.5": ("homothety", ("geo_homothety_chain",), ("positive_denominators", "reduced_num", "reduced_den")),
        "49.6": ("transform_assembly", ("geo_complex_multiply", "geo_inversion_distance", "geo_barycentric_mass_ratio", "geo_transform_assembly"), ("children",)),
    }
    contract = contracts.get(stage)
    if contract is None:
        return []
    if not isinstance(payload, dict):
        return ["geometry_closure payload must be an object"]
    if not all(isinstance(check, dict) for check in checks):
        return []
    expected_kind, expected_ops, required_fields = contract
    errors: list[str] = []
    if payload.get("kind") != expected_kind:
        errors.append(f"geometry_closure kind {payload.get('kind')!r} does not match {expected_kind!r}")
    actual_ops = tuple(str(check.get("op")) for check in checks)
    if sorted(actual_ops) != sorted(expected_ops):
        errors.append(f"geometry check ops {sorted(actual_ops)} do not match expected {sorted(expected_ops)}")
    try:
        expected_op = _geometry_op_for_kind(str(payload.get("kind")))
    except ValueError as exc:
        return [str(exc)]
    root_checks = [check for check in checks if check.get("op") == expected_op]
    if len(root_checks) != 1 or not _geometry_check_matches_item(root_checks[0], expected_op, payload):
        errors.append("geometry_closure object is not bound to a matching certified check")
        return errors
    missing = [field for field in required_fields if field not in root_checks[0]]
    if missing:
        errors.append(f"geometry root check missing required fields {missing}")
    return errors


def _geometry_check_matches_item(check: dict[str, Any], expected_op: str, item: dict[str, Any]) -> bool:
    if check.get("op") != expected_op:
        return False
    for key, value in item.items():
        if key == "variant":
            continue
        if check.get(key) != value:
            return False
    return True


def _fa_predicate_eval(kind: str, x: int) -> bool | None:
    """Independent truth of a stage-57.6 predicate on its witness."""
    if kind == "positive":
        return x > 0
    if kind == "even":
        return x % 2 == 0
    if kind == "less_than_10":
        return x < 10
    if kind == "divisible_by_3":
        return x % 3 == 0
    return None


def _fa_decomposition_valid(check: dict[str, Any]) -> bool:  # 57.1
    vars_ = _str_list(check.get("vars"))
    free = _str_list(check.get("free_symbols"))
    hypotheses = _str_list(check.get("hypotheses"))
    target = check.get("target")
    ok = (bool(vars_) and len(set(vars_)) == len(vars_) and isinstance(target, str)
          and bool(target) and set(free) <= set(vars_)
          and len(set(hypotheses)) == len(hypotheses))
    if "types" in check:
        types = check.get("types")
        ok = ok and isinstance(types, dict) and set(types) == set(vars_) and all(
            value in {"Nat", "Int", "Real"} for value in types.values())
    return ok


def _fa_rewrite_valid(check: dict[str, Any]) -> bool:  # 57.2
    chain = _int_matrix(check.get("chain"))
    target = _int_list(check.get("target"))
    if not chain:
        return False
    normalized = [_poly_trim(row) for row in chain]
    normalized_target = _poly_trim(target)
    return normalized[-1] == normalized_target and all(row == normalized_target for row in normalized)


def _fa_induction_valid(check: dict[str, Any]) -> bool:  # 57.3
    base = _int(check.get("base"))
    ih = _string(check.get("ih"))
    step = _string(check.get("step"))
    target = _string(check.get("target"))
    ok = base >= 0 and "P(n)" in ih and "P(n+1)" in step and "forall" in target
    if "covers_from" in check:
        ok = ok and _int(check.get("covers_from")) == base
    if "base_cases" in check:
        base_cases = _int_list(check.get("base_cases"))
        ok = ok and bool(base_cases) and min(base_cases) == base
    return ok


def _fa_partition_valid(check: dict[str, Any]) -> bool:  # 57.4
    universe = _int_list(check.get("universe"))
    cases = _int_matrix_allow_empty_rows(check.get("cases"))
    flattened = [value for case in cases for value in case]
    return sorted(flattened) == sorted(universe) and len(flattened) == len(set(flattened))


def _fa_counterexample_valid(check: dict[str, Any]) -> bool:  # 57.6
    domain = check.get("domain")
    if domain not in {"Int", "Nat"}:
        return False
    counterexample = _int(check.get("counterexample"))
    if domain == "Nat" and counterexample < 0:
        return False
    predicate = _fa_predicate_eval(_string(check.get("predicate_kind")), counterexample)
    if predicate is None:
        return False
    if _bool(check.get("predicate_value")) != predicate:  # payload's predicate_value must be truthful
        return False
    # a genuine refutation: hypotheses hold but the (recomputed) predicate is False
    return _bool(check.get("hypotheses_true")) and not predicate


def _fa_lean_valid(check: dict[str, Any]) -> bool:  # 57.7
    binders = _str_list(check.get("binders"))
    free = _str_list(check.get("free_symbols"))
    coeffs = _int_list(check.get("normalized_coeffs"))
    return (bool(binders) and len(set(binders)) == len(binders) and bool(coeffs)
            and set(free) <= set(binders))


# op -> (recompute(valid: bool), flag_field, positive_label, negative_label).
# The op requires the declared flag to equal the recompute (a lying flag refutes);
# the stage-57 answer bind maps the recomputed verdict to the canonical answer.
_FORMAL_ATOM_SPECS: dict[str, tuple[Any, str, str, str]] = {
    "formal_statement_decomposition": (_fa_decomposition_valid, "well_formed", "decomposed", "malformed"),
    "formal_rewrite_chain_polynomial": (_fa_rewrite_valid, "reduces", "rewritten", "unreachable"),
    "formal_induction_skeleton": (_fa_induction_valid, "complete", "skeleton", "incomplete"),
    "formal_case_split_partition": (_fa_partition_valid, "partitions", "exhaustive", "not_partition"),
    "formal_typed_counterexample": (_fa_counterexample_valid, "refutes", "refuted", "unrefuted"),
    "formal_lean_normal_form": (_fa_lean_valid, "well_formed", "normal", "malformed"),
}


def _formal_atom_expected_answer(check: dict[str, Any]) -> str | None:
    """Canonical stage-57 answer recomputed from a formal-atom check's verdict."""
    spec = _FORMAL_ATOM_SPECS.get(check.get("op"))
    if spec is None:
        return None
    recompute, _flag, pos_label, neg_label = spec
    return pos_label if recompute(check) else neg_label


def _verify_check(check: dict[str, Any]) -> None:
    op = check.get("op")
    if op in _FORMAL_ATOM_SPECS:
        recompute, flag_field, _pos, _neg = _FORMAL_ATOM_SPECS[op]
        valid = recompute(check)
        declared = _bool(check.get(flag_field, valid))
        if declared != valid:
            raise ValueError(f"{op} {flag_field} flag {declared!r} != recomputed {valid!r}")
        return
    if op == "sum":
        values = _int_list(check.get("values"))
        expected = _int(check.get("equals"))
        actual = sum(values)
        if actual != expected:
            raise ValueError(f"sum {actual} != {expected}")
        return
    if op == "eq":
        left = check.get("left")
        right = check.get("right")
        if left != right:
            raise ValueError(f"{left!r} != {right!r}")
        return
    if op == "between":
        value = _number(check.get("value"))
        lo = _number(check.get("lo"))
        hi = _number(check.get("hi"))
        if not lo <= value <= hi:
            raise ValueError(f"{value} not in [{lo},{hi}]")
        return
    if op == "fraction":
        num = _int(check.get("num"))
        den = _int(check.get("den"))
        expected = str(check.get("equals"))
        if den == 0:
            raise ValueError("fraction denominator is zero")
        actual = Fraction(num, den)
        text = str(actual.numerator) if actual.denominator == 1 else f"{actual.numerator}/{actual.denominator}"
        if text != expected:
            raise ValueError(f"fraction {text} != {expected}")
        return
    if op == "nonnegative":
        if _number(check.get("value")) < 0:
            raise ValueError("value is negative")
        return
    if op == "positive":
        if _number(check.get("value")) <= 0:
            raise ValueError("value is not positive")
        return
    if op == "nonpositive":
        if _number(check.get("value")) > 0:
            raise ValueError("value is positive")
        return
    if op == "mod":
        value = _int(check.get("value"))
        modulus = _int(check.get("modulus"))
        expected = _int(check.get("equals"))
        if modulus <= 0:
            raise ValueError("modulus must be positive")
        actual = value % modulus
        if actual != expected:
            raise ValueError(f"{value} mod {modulus} = {actual}, expected {expected}")
        return
    if op == "gcd":
        a = _int(check.get("a"))
        b = _int(check.get("b"))
        expected = _int(check.get("equals"))
        actual = math.gcd(a, b)
        if actual != expected:
            raise ValueError(f"gcd({a},{b}) = {actual}, expected {expected}")
        return
    if op == "set_eq":
        left = sorted(_int_list(check.get("left")))
        right = sorted(_int_list(check.get("right")))
        if left != right:
            raise ValueError(f"sets {left} != {right}")
        return
    if op == "bijection":
        domain = _int_list(check.get("domain"))
        codomain = _int_list(check.get("codomain"))
        mapping = _int_pairs(check.get("map"))
        if len(set(domain)) != len(domain):
            raise ValueError("domain has duplicate elements")
        if len(set(codomain)) != len(codomain):
            raise ValueError("codomain has duplicate elements")
        if sorted(pair[0] for pair in mapping) != sorted(domain):
            raise ValueError("map keys do not cover domain exactly")
        if sorted(pair[1] for pair in mapping) != sorted(codomain):
            raise ValueError("map values do not cover codomain exactly")
        return
    if op == "involution_pairs":
        carrier = _int_list(check.get("carrier"))
        pairs = _int_pairs(check.get("pairs"))
        fixed = _int_list(check.get("fixed"))
        carrier_set = set(carrier)
        if len(carrier_set) != len(carrier):
            raise ValueError("carrier has duplicate elements")
        if len(set(fixed)) != len(fixed):
            raise ValueError("fixed set has duplicate elements")
        seen: set[int] = set()
        for left, right in pairs:
            if left == right:
                raise ValueError("involution pair contains a fixed point")
            if left not in carrier_set or right not in carrier_set:
                raise ValueError("involution pair leaves carrier")
            if left in seen or right in seen:
                raise ValueError("involution pairs overlap")
            seen.add(left)
            seen.add(right)
        fixed_set = set(fixed)
        if not fixed_set <= carrier_set:
            raise ValueError("fixed point leaves carrier")
        if seen & fixed_set:
            raise ValueError("fixed points overlap transposition pairs")
        if seen | fixed_set != carrier_set:
            raise ValueError("pairs plus fixed points do not partition carrier")
        return
    if op == "encoding_count":
        alphabet_size = _int(check.get("alphabet_size"))
        length = _int(check.get("length"))
        code = _int_list(check.get("code"))
        expected = _int(check.get("count"))
        if alphabet_size < 0 or length < 0:
            raise ValueError("alphabet size and length must be nonnegative")
        if len(code) != length:
            raise ValueError("code length mismatch")
        if any(digit < 0 or digit >= alphabet_size for digit in code):
            raise ValueError("code digit outside alphabet")
        actual = alphabet_size**length
        if actual != expected:
            raise ValueError(f"encoding count {actual} != {expected}")
        return
    if op == "catalan":
        n = _int(check.get("n"))
        expected = _int(check.get("equals"))
        if n < 0:
            raise ValueError("catalan index is negative")
        actual = math.comb(2 * n, n) // (n + 1)
        if actual != expected:
            raise ValueError(f"catalan {actual} != {expected}")
        return
    if op == "lattice_reflection":
        up = _int(check.get("up"))
        right = _int(check.get("right"))
        total = _int(check.get("total"))
        bad = _int(check.get("bad"))
        good = _int(check.get("good"))
        if up < 0 or right < 0:
            raise ValueError("lattice steps must be nonnegative")
        actual_total = math.comb(up + right, up)
        actual_bad = math.comb(up + right, up - 1) if up > 0 else 0
        actual_good = actual_total - actual_bad
        if (actual_total, actual_bad, actual_good) != (total, bad, good):
            raise ValueError("lattice reflection counts do not recompute")
        return
    if op == "incidence_count":
        row_degrees = _int_list(check.get("row_degrees"))
        col_degrees = _int_list(check.get("col_degrees"))
        incidences = _int(check.get("incidences"))
        if any(degree < 0 for degree in row_degrees + col_degrees):
            raise ValueError("incidence degrees must be nonnegative")
        if sum(row_degrees) != incidences or sum(col_degrees) != incidences:
            raise ValueError("row and column incidences disagree")
        return
    if op == "graph_regular_degree":
        n = _int(check.get("n"))
        degree = _int(check.get("degree"))
        feasible = _bool(check.get("feasible"))
        actual = 0 <= degree < n and (n * degree) % 2 == 0
        if actual != feasible:
            raise ValueError("regular graph degree feasibility mismatch")
        return
    if op == "pigeonhole":
        objects = _int(check.get("objects"))
        boxes = _int(check.get("boxes"))
        forced = _int(check.get("forced"))
        if objects < 0 or boxes < 0:
            raise ValueError("pigeonhole objects and boxes must be nonnegative")
        actual = 0 if boxes == 0 else math.ceil(objects / boxes)
        if actual != forced:
            raise ValueError(f"pigeonhole forced {actual} != {forced}")
        return
    if op == "cycle_coloring":
        n = _int(check.get("n"))
        colors = _int(check.get("colors"))
        colorable = _bool(check.get("colorable"))
        if n < 0 or colors < 0:
            raise ValueError("cycle size and color count must be nonnegative")
        actual = n >= 3 and colors >= 2 and n % 2 == 0
        if actual != colorable:
            raise ValueError("cycle coloring feasibility mismatch")
        return
    if op == "extremal_tight_bound":
        upper = _int(check.get("upper"))
        construction = _int(check.get("construction"))
        candidates = _int_list(check.get("candidates"))
        if upper < 0 or construction < 0 or not candidates:
            raise ValueError("extremal ledger needs nonnegative finite candidates")
        if max(candidates) != upper or construction != upper or construction not in candidates:
            raise ValueError("extremal construction does not attain the certified upper bound")
        return
    if op == "average_witness":
        values = _int_list(check.get("values"))
        average = _fraction_text(check.get("average"))
        witness = _int(check.get("witness"))
        if not values:
            raise ValueError("average witness needs nonempty support")
        actual_average = Fraction(sum(values), len(values))
        if _fmt_fraction(actual_average) != average:
            raise ValueError("average text mismatch")
        if Fraction(witness, 1) < actual_average:
            raise ValueError("witness is below average")
        return
    if op == "coefficient_product":
        factors = _int_matrix(check.get("factors"))
        degree = _int(check.get("degree"))
        coefficient = _int(check.get("coefficient"))
        if degree < 0:
            raise ValueError("coefficient degree is negative")
        actual = _coefficient_product(factors, degree)
        if actual != coefficient:
            raise ValueError(f"coefficient {actual} != {coefficient}")
        return
    if op == "recurrence_value":
        initial = _int_list(check.get("initial"))
        coeffs = _int_list(check.get("coeffs"))
        n = _int(check.get("n"))
        value = _int(check.get("value"))
        if not initial or not coeffs:
            raise ValueError("recurrence requires initial values and coefficients")
        if n < 0:
            raise ValueError("recurrence index is negative")
        actual = _recurrence_value(initial, coeffs, n)
        if actual != value:
            raise ValueError(f"recurrence value {actual} != {value}")
        return
    if op == "burnside_average":
        fixed_counts = _int_list(check.get("fixed_counts"))
        group_order = _int(check.get("group_order"))
        orbits = _int(check.get("orbits"))
        if group_order <= 0:
            raise ValueError("group order must be positive")
        if group_order != len(fixed_counts):
            raise ValueError("group order must match fixed-count table length")
        total = sum(fixed_counts)
        if total % group_order:
            raise ValueError("Burnside fixed-count sum is not divisible by group order")
        actual = total // group_order
        if actual != orbits:
            raise ValueError(f"Burnside average {actual} != {orbits}")
        return
    if op == "partition_count":
        n = _int(check.get("n"))
        max_part = _int(check.get("max_part"))
        count = _int(check.get("count"))
        if n < 0 or max_part < 0:
            raise ValueError("partition parameters must be nonnegative")
        actual = _partition_count(n, max_part)
        if actual != count:
            raise ValueError(f"partition count {actual} != {count}")
        return
    if op == "ineq_normalization_gate":
        values = _int_list(check.get("values"))
        total = _int(check.get("total"))
        mode = _literal(check.get("mode"), {"sum", "scale", "product"})
        if sum(values) != total:
            raise ValueError("normalization total mismatch")
        if mode == "sum" and total <= 0:
            raise ValueError("sum normalization requires positive total")
        if mode == "scale" and _number(check.get("scale")) <= 0:
            raise ValueError("scale normalization requires positive scale")
        if mode == "product" and any(value <= 0 for value in values):
            raise ValueError("product normalization requires positive values")
        return
    if op == "ineq_amgm_gate":
        terms = _int_list(check.get("terms"))
        lhs = _int(check.get("lhs"))
        rhs = _int(check.get("rhs"))
        equality = _bool(check.get("equality"))
        if len(terms) != 2:
            raise ValueError("AM-GM gate currently certifies two terms")
        if any(term < 0 for term in terms):
            raise ValueError("AM-GM terms must be nonnegative")
        actual_lhs = sum(terms) ** 2
        actual_rhs = 4 * terms[0] * terms[1]
        if (actual_lhs, actual_rhs) != (lhs, rhs):
            raise ValueError("AM-GM expansion mismatch")
        if lhs < rhs:
            raise ValueError("AM-GM inequality fails")
        if equality != (terms[0] == terms[1]):
            raise ValueError("AM-GM equality flag mismatch")
        return
    if op == "ineq_cauchy_engel_gate":
        numerators = _int_list(check.get("numerators"))
        denominators = _int_list(check.get("denominators"))
        if len(numerators) != len(denominators) or not numerators:
            raise ValueError("Cauchy lists must be nonempty and same length")
        if any(denominator <= 0 for denominator in denominators):
            raise ValueError("Cauchy denominators must be positive")
        lhs = sum(Fraction(a * a, b) for a, b in zip(numerators, denominators))
        rhs = Fraction(sum(numerators) ** 2, sum(denominators))
        if lhs < rhs:
            raise ValueError("Cauchy inequality fails")
        return
    if op == "ineq_jensen_tangent_gate":
        convex = _literal(check.get("convex"), {"square"})
        interval = _int_list(check.get("interval"))
        points = _int_list(check.get("points"))
        weights = _int_list(check.get("weights"))
        contact = _int(check.get("contact"))
        if convex != "square" or len(interval) != 2:
            raise ValueError("unsupported Jensen payload")
        lo, hi = interval
        if lo > hi:
            raise ValueError("interval is reversed")
        if len(points) != len(weights) or not points:
            raise ValueError("Jensen points and weights must align")
        if any(weight < 0 for weight in weights) or sum(weights) <= 0:
            raise ValueError("Jensen weights must be nonnegative with positive total")
        if any(point < lo or point > hi for point in points) or not lo <= contact <= hi:
            raise ValueError("Jensen point outside convex interval")
        weight_sum = sum(weights)
        mean = Fraction(sum(point * weight for point, weight in zip(points, weights)), weight_sum)
        lhs = sum(Fraction(weight, weight_sum) * point * point for point, weight in zip(points, weights))
        rhs = mean * mean
        if lhs < rhs:
            raise ValueError("Jensen square inequality fails")
        return
    if op == "ineq_sign_multiply_gate":
        left = _number(check.get("left"))
        right = _number(check.get("right"))
        multiplier = _number(check.get("multiplier"))
        flip = _bool(check.get("flip"))
        if multiplier == 0:
            raise ValueError("zero multiplier cannot preserve equivalent inequality")
        if left > right:
            raise ValueError("source relation must be left <= right")
        if flip != (multiplier < 0):
            raise ValueError("sign flip flag mismatch")
        transformed_ok = left * multiplier >= right * multiplier if flip else left * multiplier <= right * multiplier
        if not transformed_ok:
            raise ValueError("transformed relation mismatch")
        return
    if op == "ineq_sos_expansion":
        residual = _int_list(check.get("residual_coeffs"))
        squares = _int_matrix_width(check.get("squares"), 3)
        if any(row[0] < 0 for row in squares):
            raise ValueError("SOS coefficients must be nonnegative")
        actual = _poly_from_squares(squares)
        if residual != actual:
            raise ValueError("SOS expansion mismatch")
        return
    if op == "ineq_equality_ledger":
        candidate = _int_list(check.get("candidate"))
        constraint_sum = _int(check.get("constraint_sum"))
        value = _int(check.get("value"))
        attained = _bool(check.get("attained"))
        if len(candidate) != 2:
            raise ValueError("equality ledger expects two-variable candidate")
        if sum(candidate) != constraint_sum:
            raise ValueError("equality constraint sum mismatch")
        actual_value = (candidate[0] - candidate[1]) ** 2
        if actual_value != value:
            raise ValueError("equality residual mismatch")
        if attained != (actual_value == 0):
            raise ValueError("equality attained flag mismatch")
        return
    if op == "ineq_symmetric_invariants":
        values = _int_list(check.get("vars"))
        if len(values) != 3:
            raise ValueError("symmetric invariant check expects three variables")
        if check.get("domain") == "nonnegative" and any(value < 0 for value in values):
            raise ValueError("nonnegative domain violated")
        s = _int(check.get("s"))
        p = _int(check.get("p"))
        q = _int(check.get("q"))
        actual_p = values[0] * values[1] + values[1] * values[2] + values[2] * values[0]
        actual_q = values[0] * values[1] * values[2]
        if (sum(values), actual_p, actual_q) != (s, p, q):
            raise ValueError("symmetric invariant mismatch")
        return
    if op == "ineq_smoothing_pair":
        before = _int_list(check.get("before"))
        after = _int_list(check.get("after"))
        square_gap = _int(check.get("square_gap"))
        if len(before) != 2 or len(after) != 2:
            raise ValueError("smoothing expects pairs")
        if check.get("constraint") != "sum":
            raise ValueError("unsupported smoothing constraint")
        if sum(before) != sum(after):
            raise ValueError("smoothing sum is not preserved")
        if abs(after[0] - after[1]) > abs(before[0] - before[1]):
            raise ValueError("after pair is not smoother")
        actual_gap = before[0] ** 2 + before[1] ** 2 - after[0] ** 2 - after[1] ** 2
        if actual_gap != square_gap or square_gap < 0:
            raise ValueError("smoothing square gap mismatch")
        return
    if op == "ineq_boundary_attainment":
        interval = check.get("interval")
        if (
            not isinstance(interval, list)
            or len(interval) != 4
            or not isinstance(interval[0], int)
            or not isinstance(interval[1], int)
            or not isinstance(interval[2], bool)
            or not isinstance(interval[3], bool)
        ):
            raise ValueError("expected interval [lo,hi,left_closed,right_closed]")
        lo, hi, left_closed, right_closed = interval
        boundary = _int(check.get("boundary"))
        status = _literal(check.get("status"), {"attained", "approached"})
        if lo > hi or boundary not in {lo, hi}:
            raise ValueError("invalid boundary interval")
        closed = left_closed if boundary == lo else right_closed
        if status != ("attained" if closed else "approached"):
            raise ValueError("boundary attainment status mismatch")
        return
    if op == "ineq_rearrangement_order":
        a = _int_list(check.get("a"))
        b = _int_list(check.get("b"))
        order = _literal(check.get("order"), {"same", "opposite"})
        dot = _int(check.get("dot"))
        if len(a) != len(b) or not a:
            raise ValueError("rearrangement lists must be nonempty and same length")
        expected_a = sorted(a)
        expected_b = sorted(b) if order == "same" else sorted(b, reverse=True)
        if a != expected_a or b != expected_b:
            raise ValueError("declared ordering mismatch")
        actual = sum(x * y for x, y in zip(a, b))
        if actual != dot:
            raise ValueError("rearrangement dot mismatch")
        return
    if op == "fe_substitution_graph":
        domain = _int_list(check.get("domain"))
        substitutions = _int_pairs(check.get("substitutions"))
        edges = _int_pairs(check.get("edges"))
        domain_set = set(domain)
        if len(domain_set) != len(domain):
            raise ValueError("FE domain has duplicates")
        if any(x not in domain_set or y not in domain_set for x, y in substitutions):
            raise ValueError("substitution leaves domain")
        if any(src < 0 or dst < 0 or src >= len(substitutions) or dst >= len(substitutions) or src >= dst for src, dst in edges):
            raise ValueError("substitution dependency edge is illegal")
        return
    if op == "fe_involution_bootstrap":
        domain = _int_list(check.get("domain"))
        table = _int_pairs(check.get("table"))
        fixed = _int_list(check.get("fixed"))
        two_cycles = _int_pairs(check.get("two_cycles"))
        mapping = _validated_total_table(domain, domain, table)
        actual_fixed = sorted(x for x in domain if mapping[x] == x)
        actual_cycles = sorted(tuple(sorted((x, mapping[x]))) for x in domain if x < mapping[x])
        if any(mapping[mapping[x]] != x for x in domain):
            raise ValueError("table is not an involution")
        if sorted(fixed) != actual_fixed:
            raise ValueError("fixed points mismatch")
        if sorted(tuple(sorted(pair)) for pair in two_cycles) != actual_cycles:
            raise ValueError("two-cycles mismatch")
        return
    if op == "fe_injective_bootstrap":
        domain = _int_list(check.get("domain"))
        codomain = _int_list(check.get("codomain"))
        table = _int_pairs(check.get("table"))
        mapping = _validated_total_table(domain, codomain, table)
        if len(set(mapping.values())) != len(mapping):
            raise ValueError("table is not injective")
        return
    if op == "fe_surjective_preimage_gate":
        domain = _int_list(check.get("domain"))
        codomain = _int_list(check.get("codomain"))
        table = _int_pairs(check.get("table"))
        target = _int(check.get("target"))
        preimages = _int_list(check.get("preimages"))
        mapping = _validated_total_table(domain, codomain, table)
        if set(mapping.values()) != set(codomain):
            raise ValueError("table is not surjective")
        if target not in set(codomain):
            raise ValueError("target is outside codomain")
        actual_preimages = sorted(x for x, value in mapping.items() if value == target)
        if sorted(preimages) != actual_preimages:
            raise ValueError("preimage set mismatch")
        return
    if op == "fe_iteration_orbit":
        domain = _int_list(check.get("domain"))
        table = _int_pairs(check.get("table"))
        start = _int(check.get("start"))
        orbit = _int_list(check.get("orbit"))
        idempotent = _bool(check.get("idempotent"))
        mapping = _validated_total_table(domain, domain, table)
        if start not in set(domain):
            raise ValueError("iteration start outside domain")
        actual: list[int] = []
        current = start
        for _ in range(len(domain) + 1):
            actual.append(current)
            next_value = mapping[current]
            if next_value == current:
                break
            current = next_value
        if orbit != actual:
            raise ValueError("iteration orbit mismatch")
        actual_idempotent = all(mapping[mapping[x]] == mapping[x] for x in domain)
        if idempotent != actual_idempotent:
            raise ValueError("idempotent flag mismatch")
        return
    if op == "fe_finite_additive_classification":
        modulus = _int(check.get("modulus"))
        generator = _int(check.get("generator"))
        table = _int_pairs(check.get("table"))
        if modulus <= 0:
            raise ValueError("modulus must be positive")
        domain = list(range(modulus))
        mapping = _validated_total_table(domain, domain, table)
        for a in domain:
            if mapping[a] != (generator * a) % modulus:
                raise ValueError("additive classification table mismatch")
            for b in domain:
                if mapping[(a + b) % modulus] != (mapping[a] + mapping[b]) % modulus:
                    raise ValueError("additive FE law mismatch")
        return
    if op == "fe_finite_multiplicative_classification":
        modulus = _int(check.get("modulus"))
        table = _int_pairs(check.get("table"))
        zero_branch = _int(check.get("zero_branch"))
        one_value = _int(check.get("one_value"))
        if modulus <= 1:
            raise ValueError("multiplicative modulus must exceed one")
        domain = list(range(modulus))
        mapping = _validated_total_table(domain, domain, table)
        if mapping[0] != zero_branch or mapping[1] != one_value:
            raise ValueError("zero/one branch mismatch")
        for a in domain:
            for b in domain:
                if mapping[(a * b) % modulus] != (mapping[a] * mapping[b]) % modulus:
                    raise ValueError("multiplicative FE law mismatch")
        return
    if op == "fe_period_compatibility":
        values = _int_list(check.get("values"))
        periods = _int_list(check.get("periods"))
        compatible = _bool(check.get("compatible"))
        if not values or not periods or any(period <= 0 for period in periods):
            raise ValueError("period data must be nonempty and positive")
        actual = True
        for period in periods:
            for index, value in enumerate(values):
                if index + period < len(values) and values[index + period] != value:
                    actual = False
        if compatible != actual:
            raise ValueError("period compatibility mismatch")
        return
    if op == "fe_substitution_contradiction":
        domain = _int_list(check.get("domain"))
        target = _int(check.get("target"))
        path_a = _int_list(check.get("path_a"))
        path_b = _int_list(check.get("path_b"))
        value_a = _int(check.get("value_a"))
        value_b = _int(check.get("value_b"))
        domain_set = set(domain)
        if target not in domain_set or not path_a or not path_b or path_a[-1] != target or path_b[-1] != target:
            raise ValueError("contradiction paths do not reach target")
        if any(node not in domain_set for node in path_a + path_b):
            raise ValueError("contradiction path leaves domain")
        if "edges" in check:
            edges = {tuple(edge) for edge in _int_pairs(check.get("edges"))}
            path_edges = [tuple(pair) for path in (path_a, path_b) for pair in zip(path, path[1:])]
            if any(edge not in edges for edge in path_edges):
                raise ValueError("contradiction path uses an uncertified substitution edge")
        if value_a == value_b:
            raise ValueError("declared contradiction has equal values")
        return
    if op == "fe_parameter_branch_cover":
        parameter_set = _int_list(check.get("parameter_set"))
        parameter = _int(check.get("parameter"))
        selected = str(check.get("selected"))
        branches = check.get("branches")
        if not isinstance(branches, list) or not all(isinstance(branch, dict) for branch in branches):
            raise ValueError("branches must be objects")
        seen: list[int] = []
        selected_values: list[int] | None = None
        for branch in branches:
            name = str(branch.get("name"))
            values = _int_list(branch.get("values"))
            if name == selected:
                selected_values = values
            seen.extend(values)
        if sorted(seen) != sorted(parameter_set) or len(seen) != len(set(seen)):
            raise ValueError("parameter branches are not disjoint/exhaustive")
        if selected_values is None or parameter not in selected_values:
            raise ValueError("selected branch does not contain parameter")
        return
    if op == "fe_table_rejection":
        domain = _int_list(check.get("domain"))
        codomain = _int_list(check.get("codomain"))
        table = _int_pairs(check.get("table"))
        reason = _literal(check.get("reason"), {"missing_input", "empty_domain"})
        claim = _literal(check.get("claim"), {"total"})
        if claim != "total":
            raise ValueError("unsupported FE rejection claim")
        if reason == "empty_domain" and domain:
            raise ValueError("empty-domain rejection reason mismatch")
        if reason == "missing_input":
            keys = [key for key, _ in table]
            if not set(keys) < set(domain) or set(keys) == set(domain):
                raise ValueError("missing-input rejection reason mismatch")
            if any(value not in set(codomain) for _, value in table):
                raise ValueError("table output outside codomain")
        return
    if op == "geo_cyclic_coordinates":
        points = _int_matrix_width(check.get("points"), 2)
        center = _int_list_len(check.get("center"), 2)
        radius2 = _int(check.get("radius2"))
        if radius2 <= 0 or len({tuple(point) for point in points}) != len(points):
            raise ValueError("cyclic payload has degenerate points or radius")
        if "min_points" in check and len(points) < _int(check.get("min_points")):
            raise ValueError("cyclic payload has too few points for the claimed predicate")
        if any((point[0] - center[0]) ** 2 + (point[1] - center[1]) ** 2 != radius2 for point in points):
            raise ValueError("point does not lie on declared circle")
        if "noncollinear" in check and _bool(check.get("noncollinear")) != _has_noncollinear_triple(points):
            raise ValueError("cyclic noncollinearity flag mismatch")
        return
    if op == "geo_tangent_secant_power":
        pa = _int(check.get("pa"))
        pb = _int(check.get("pb"))
        pc = _int(check.get("pc"))
        if pa <= 0 or pb <= 0 or pc <= 0:
            raise ValueError("tangent/secant lengths must be positive")
        if "external_order" in check and _bool(check.get("external_order")) != (pb < pc):
            raise ValueError("secant order flag mismatch")
        if pa * pa != pb * pc:
            raise ValueError("tangent secant power mismatch")
        if "far_segment" in check and _int(check.get("far_segment")) != pc - pb:
            raise ValueError("secant far-segment mismatch")
        if "center_distance_num" in check and _int(check.get("center_distance_num")) != pb + pc:
            raise ValueError("secant center-distance numerator mismatch")
        if "radius_num" in check and _int(check.get("radius_num")) != pc - pb:
            raise ValueError("secant radius numerator mismatch")
        if "power" in check:
            power = _int(check.get("power"))
            if power != pa * pa or (pb + pc) ** 2 - (pc - pb) ** 2 != 4 * power:
                raise ValueError("tangent/secant power ledger mismatch")
        return
    if op == "geo_parallel_line":
        a = _int_list_len(check.get("direction_a"), 2)
        b = _int_list_len(check.get("direction_b"), 2)
        if a == [0, 0] or b == [0, 0]:
            raise ValueError("parallel direction vector is zero")
        if a[0] * b[1] - a[1] * b[0] != 0:
            raise ValueError("directions are not parallel")
        if {"point_a", "point_a2", "point_b", "point_b2"} <= set(check):
            point_a = _int_list_len(check.get("point_a"), 2)
            point_a2 = _int_list_len(check.get("point_a2"), 2)
            point_b = _int_list_len(check.get("point_b"), 2)
            point_b2 = _int_list_len(check.get("point_b2"), 2)
            if _vec(point_a, point_a2) != a or _vec(point_b, point_b2) != b:
                raise ValueError("declared line points do not match direction vectors")
            same_line = _det_points(point_a, point_a2, point_b) == 0
            if "distinct_lines" in check and _bool(check.get("distinct_lines")) != (not same_line):
                raise ValueError("parallel distinct-line flag mismatch")
        return
    if op == "geo_directed_angle_sum":
        angles = _int_list(check.get("angles"))
        modulus = _int(check.get("modulus"))
        equals = _int(check.get("equals"))
        if not angles or modulus != 180:
            raise ValueError("directed angle payload requires nonempty angles modulo 180")
        if not 0 <= equals < modulus:
            raise ValueError("directed angle residue is not canonical")
        if sum(angles) % modulus != equals % modulus:
            raise ValueError("directed angle sum mismatch")
        return
    if op == "geo_midpoint_centroid":
        a = _int_list_len(check.get("a"), 2)
        b = _int_list_len(check.get("b"), 2)
        c = _int_list_len(check.get("c"), 2)
        midpoint = _int_list_len(check.get("midpoint_num"), 2)
        centroid = _int_list_len(check.get("centroid_num"), 2)
        if midpoint != [a[0] + b[0], a[1] + b[1]]:
            raise ValueError("midpoint numerator mismatch")
        if "midpoint_den" in check and _int(check.get("midpoint_den")) != 2:
            raise ValueError("midpoint denominator mismatch")
        if centroid != [a[0] + b[0] + c[0], a[1] + b[1] + c[1]]:
            raise ValueError("centroid numerator mismatch")
        if "centroid_den" in check and _int(check.get("centroid_den")) != 3:
            raise ValueError("centroid denominator mismatch")
        area2 = _det_points(a, b, c)
        if "area2" in check and _int(check.get("area2")) != area2:
            raise ValueError("triangle area2 mismatch")
        if "segment_degenerate" in check and _bool(check.get("segment_degenerate")) != (a == b):
            raise ValueError("segment degeneracy flag mismatch")
        if "noncollinear" in check and _bool(check.get("noncollinear")) != (area2 != 0):
            raise ValueError("centroid triangle noncollinearity flag mismatch")
        return
    if op == "geo_complex_multiply":
        z = _int_list_len(check.get("z"), 2)
        rot = _int_list_len(check.get("rot"), 2)
        image = _int_list_len(check.get("image"), 2)
        if "unit_rot" in check and _bool(check.get("unit_rot")) != (rot[0] * rot[0] + rot[1] * rot[1] == 1):
            raise ValueError("unit rotation flag mismatch")
        if "rot_norm2" in check and _int(check.get("rot_norm2")) != rot[0] * rot[0] + rot[1] * rot[1]:
            raise ValueError("rotation norm mismatch")
        actual = [z[0] * rot[0] - z[1] * rot[1], z[0] * rot[1] + z[1] * rot[0]]
        if image != actual:
            raise ValueError("complex multiplication image mismatch")
        z_norm2 = z[0] * z[0] + z[1] * z[1]
        image_norm2 = image[0] * image[0] + image[1] * image[1]
        if "z_norm2" in check and _int(check.get("z_norm2")) != z_norm2:
            raise ValueError("source norm mismatch")
        if "image_norm2" in check and _int(check.get("image_norm2")) != image_norm2:
            raise ValueError("image norm mismatch")
        if check.get("unit_rot") is True and image_norm2 != z_norm2:
            raise ValueError("unit rotation failed to preserve norm")
        return
    if op == "geo_inversion_distance":
        radius = _int(check.get("radius"))
        distance = _int(check.get("distance"))
        image_distance = _int(check.get("image_distance"))
        if radius <= 0 or distance <= 0:
            raise ValueError("inversion radius and distance must be positive")
        if "radius2" in check and _int(check.get("radius2")) != radius * radius:
            raise ValueError("inversion radius-square mismatch")
        if "source_not_center" in check and _bool(check.get("source_not_center")) != (distance != 0):
            raise ValueError("inversion center-exclusion flag mismatch")
        if image_distance <= 0:
            raise ValueError("inversion image distance must be positive")
        if "integer_image" in check and _bool(check.get("integer_image")) != ((radius * radius) % distance == 0):
            raise ValueError("inversion integer-image flag mismatch")
        if distance * image_distance != radius * radius:
            raise ValueError("inversion distance mismatch")
        return
    if op == "geo_barycentric_mass_ratio":
        masses = _int_list_len(check.get("masses"), 2)
        point_num = _int_list_len(check.get("point_num"), 2)
        if any(mass <= 0 for mass in masses):
            raise ValueError("barycentric masses must be positive")
        if "vertices" in check:
            vertices = _int_matrix_width(check.get("vertices"), 2)
            if len(vertices) != 2 or vertices[0] == vertices[1]:
                raise ValueError("barycentric segment vertices are degenerate")
            expected_point_num = [
                masses[0] * vertices[0][0] + masses[1] * vertices[1][0],
                masses[0] * vertices[0][1] + masses[1] * vertices[1][1],
            ]
            if point_num != expected_point_num:
                raise ValueError("barycentric vertex numerator mismatch")
        if point_num != [masses[1], masses[0]]:
            raise ValueError("barycentric numerator mismatch")
        if "total_mass" in check and _int(check.get("total_mass")) != sum(masses):
            raise ValueError("barycentric denominator mismatch")
        if check.get("normalized") is True and math.gcd(math.gcd(abs(point_num[0]), abs(point_num[1])), sum(masses)) != 1:
            raise ValueError("barycentric coordinates are not normalized")
        return
    if op == "geo_roots_unity_angle":
        n = _int(check.get("n"))
        k = _int(check.get("k"))
        angle_num = _int(check.get("angle_num"))
        if n <= 0:
            raise ValueError("root of unity order must be positive")
        if "wrapped_k" in check and _int(check.get("wrapped_k")) != k % n:
            raise ValueError("root-of-unity wrapped index mismatch")
        if "wrapped_k" in check and not 0 <= _int(check.get("wrapped_k")) < n:
            raise ValueError("root-of-unity wrapped index outside range")
        if angle_num != (360 * k) % (360 * n):
            raise ValueError("root-of-unity angle mismatch")
        if "wrapped_k" in check and angle_num != 360 * _int(check.get("wrapped_k")):
            raise ValueError("root-of-unity canonical angle mismatch")
        return
    if op == "geo_homothety_chain":
        scales = _int_matrix_width(check.get("scales"), 2)
        source = _int(check.get("source"))
        target_num = _int(check.get("target_num"))
        target_den = _int(check.get("target_den"))
        num = source
        den = 1
        if "source_not_center" in check:
            center = _int(check.get("center"))
            if _bool(check.get("source_not_center")) != (source != center):
                raise ValueError("homothety center-exclusion flag mismatch")
        for scale_num, scale_den in scales:
            if scale_den == 0:
                raise ValueError("homothety scale denominator is zero")
            if scale_num == 0:
                raise ValueError("homothety scale numerator is zero")
            if check.get("positive_denominators") is True and scale_den <= 0:
                raise ValueError("homothety denominator sign precondition failed")
            num *= scale_num
            den *= scale_den
        if "positive_denominators" in check and _bool(check.get("positive_denominators")) != all(scale_den > 0 for _, scale_den in scales):
            raise ValueError("homothety denominator sign flag mismatch")
        if (num, den) != (target_num, target_den):
            raise ValueError("homothety chain mismatch")
        if "reduced_num" in check or "reduced_den" in check:
            reduced_num = _int(check.get("reduced_num"))
            reduced_den = _int(check.get("reduced_den"))
            gcd = math.gcd(target_num, target_den)
            expected_num = target_num // gcd
            expected_den = target_den // gcd
            if expected_den < 0:
                expected_num = -expected_num
                expected_den = -expected_den
            if (reduced_num, reduced_den) != (expected_num, expected_den):
                raise ValueError("homothety reduced target mismatch")
        return
    if op == "geo_synthetic_assembly":
        leaves = _str_list(check.get("leaves"))
        children = _dict_list(check.get("children"))
        if leaves != ["cyclic", "midpoint"] or len(children) != 2:
            raise ValueError("synthetic assembly leaves mismatch")
        _verify_geometry_child(children[0], "cyclic")
        _verify_geometry_child(children[1], "midpoint_centroid")
        return
    if op == "geo_transform_assembly":
        children = _dict_list(check.get("children"))
        if len(children) != 3:
            raise ValueError("transform assembly arity mismatch")
        _verify_geometry_child(children[0], "complex_rotation")
        _verify_geometry_child(children[1], "inversion")
        _verify_geometry_child(children[2], "barycentric")
        return
    if op == "nt_valuation":
        prime = _int(check.get("p"))
        value = _int(check.get("value"))
        valuation = _int(check.get("valuation"))
        if not _is_prime(prime) or value == 0:
            raise ValueError("valuation requires prime and nonzero value")
        if _vp(value, prime) != valuation:
            raise ValueError("valuation mismatch")
        return
    if op == "nt_multiplicative_order":
        base = _int(check.get("base"))
        modulus = _int(check.get("modulus"))
        order = _int(check.get("order"))
        if modulus <= 1 or math.gcd(base, modulus) != 1 or order <= 0:
            raise ValueError("multiplicative order preconditions fail")
        if pow(base, order, modulus) != 1:
            raise ValueError("declared order does not return 1")
        if any(pow(base, k, modulus) == 1 for k in range(1, order)):
            raise ValueError("declared order is not minimal")
        return
    if op == "nt_order_coprime_gate":
        base = _int(check.get("base"))
        modulus = _int(check.get("modulus"))
        gcd_value = _int(check.get("gcd"))
        valid = _bool(check.get("valid"))
        actual_valid = modulus > 1 and math.gcd(base, modulus) == 1
        if gcd_value != math.gcd(base, modulus) or valid != actual_valid:
            raise ValueError("order coprimality gate mismatch")
        return
    if op == "nt_order_minimality_gate":
        base = _int(check.get("base"))
        modulus = _int(check.get("modulus"))
        claimed = _int(check.get("claimed_order"))
        true_order = _int(check.get("true_order"))
        minimal = _bool(check.get("minimal"))
        actual_order = _multiplicative_order(base, modulus)
        if true_order != actual_order or minimal != (claimed == true_order):
            raise ValueError("order minimality gate mismatch")
        if claimed <= 0 or pow(base, claimed, modulus) != 1:
            raise ValueError("claimed order does not return one")
        return
    if op == "nt_order_divides_phi":
        base = _int(check.get("base"))
        modulus = _int(check.get("modulus"))
        factors = _int_matrix_width(check.get("factorization"), 2)
        phi = _int(check.get("phi"))
        order = _int(check.get("order"))
        divides = _bool(check.get("divides"))
        if _n_from_factors(factors) != modulus or _phi_from_factors(factors) != phi:
            raise ValueError("phi factorization mismatch")
        if _multiplicative_order(base, modulus) != order or divides != (phi % order == 0) or not divides:
            raise ValueError("order divisibility mismatch")
        return
    if op == "nt_order_cycle_ledger":
        base = _int(check.get("base"))
        modulus = _int(check.get("modulus"))
        powers = _int_list(check.get("powers"))
        order = _int(check.get("order"))
        if _multiplicative_order(base, modulus) != order or powers != _order_powers(base, modulus, order):
            raise ValueError("order cycle ledger mismatch")
        return
    if op == "nt_fermat_power":
        a = _int(check.get("a"))
        prime = _int(check.get("p"))
        residue = _int(check.get("residue"))
        if not _is_prime(prime) or math.gcd(a, prime) != 1:
            raise ValueError("Fermat preconditions fail")
        if pow(a, prime - 1, prime) != residue:
            raise ValueError("Fermat residue mismatch")
        return
    if op == "nt_euler_power":
        a = _int(check.get("a"))
        modulus = _int(check.get("modulus"))
        factors = _int_matrix_width(check.get("factorization"), 2)
        phi = _int(check.get("phi"))
        residue = _int(check.get("residue"))
        if modulus <= 1 or math.gcd(a, modulus) != 1 or _n_from_factors(factors) != modulus:
            raise ValueError("Euler preconditions fail")
        if _phi_from_factors(factors) != phi or pow(a, phi, modulus) != residue:
            raise ValueError("Euler residue mismatch")
        return
    if op == "nt_wilson_prime_gate":
        prime = _int(check.get("p"))
        residue = _int(check.get("factorial_mod"))
        if not _is_prime(prime) or _factorial_mod(prime - 1, prime) != residue or residue != (prime - 1) % prime:
            raise ValueError("Wilson prime gate mismatch")
        return
    if op == "nt_power_theorem_selection":
        theorem = _literal(check.get("theorem"), {"fermat", "euler", "wilson"})
        n = _int(check.get("n"))
        a = _int(check.get("a"))
        residue = _int(check.get("residue"))
        valid = _bool(check.get("valid"))
        factors = _int_matrix_width(check.get("factorization"), 2) if check.get("factorization") else []
        phi = _int(check.get("phi"))
        actual_valid = (theorem == "wilson" and _is_prime(n)) or (theorem == "fermat" and _is_prime(n) and math.gcd(a, n) == 1) or (theorem == "euler" and n > 1 and math.gcd(a, n) == 1)
        if valid != actual_valid:
            raise ValueError("power theorem selection validity mismatch")
        if theorem == "euler" and n > 1 and (_n_from_factors(factors) != n or _phi_from_factors(factors) != phi):
            raise ValueError("Euler selection factorization mismatch")
        if valid:
            actual = _factorial_mod(n - 1, n) if theorem == "wilson" else (pow(a, n - 1, n) if theorem == "fermat" else pow(a, phi, n))
            if residue != actual:
                raise ValueError("power theorem selection residue mismatch")
        elif not _string(check.get("reason")):
            raise ValueError("blocked theorem selection must carry a reason")
        return
    if op == "nt_residue_table_selection":
        value = _int(check.get("value"))
        moduli = _int_list(check.get("moduli"))
        residues = _int_pairs(check.get("residues"))
        if any(modulus <= 1 for modulus in moduli):
            raise ValueError("residue moduli must exceed one")
        if residues != [(modulus, value % modulus) for modulus in moduli]:
            raise ValueError("residue table mismatch")
        return
    if op == "nt_quadratic_residue_table":
        modulus = _int(check.get("modulus"))
        residues = _int_list(check.get("residues"))
        query = _int(check.get("query"))
        if modulus <= 1:
            raise ValueError("quadratic residue modulus must exceed one")
        actual = sorted({(x * x) % modulus for x in range(modulus)})
        if residues != actual or query not in actual:
            raise ValueError("quadratic residue table mismatch")
        return
    if op == "nt_divisor_functions":
        n = _int(check.get("n"))
        factors = _int_matrix_width(check.get("factorization"), 2)
        phi = _int(check.get("phi"))
        tau = _int(check.get("tau"))
        sigma = _int(check.get("sigma"))
        if n <= 0 or _n_from_factors(factors) != n:
            raise ValueError("factorization mismatch")
        actual_phi = 1 if n == 1 else _phi_from_factors(factors)
        if (actual_phi, _tau_from_factors(factors), _sigma_from_factors(factors)) != (phi, tau, sigma):
            raise ValueError("divisor function mismatch")
        return
    if op == "nt_non_coprime_crt":
        congruences = _int_matrix_width(check.get("congruences"), 2)
        solution = _int(check.get("solution"))
        if any(modulus <= 0 for _, modulus in congruences):
            raise ValueError("CRT moduli must be positive")
        for i, (ai, mi) in enumerate(congruences):
            for aj, mj in congruences[i + 1 :]:
                if (ai - aj) % math.gcd(mi, mj) != 0:
                    raise ValueError("CRT system is incompatible")
        if any(solution % modulus != residue % modulus for residue, modulus in congruences):
            raise ValueError("CRT solution mismatch")
        return
    if op == "nt_descent_measure":
        before = _int(check.get("before"))
        after = _int(check.get("after"))
        if before <= 0 or after < 0 or after >= before:
            raise ValueError("descent measure is not a strict nonnegative decrease")
        return
    if op == "nt_descent_euclidean_pair":
        before = _int_list_len(check.get("before_pair"), 2)
        after = _int_list_len(check.get("after_pair"), 2)
        if before[0] <= before[1] or before[1] <= 0 or after != [before[1], before[0] % before[1]]:
            raise ValueError("Euclidean descent map mismatch")
        if sum(after) >= sum(before):
            raise ValueError("Euclidean descent did not reduce measure")
        return
    if op == "nt_descent_valuation_step":
        prime = _int(check.get("p"))
        before = _int(check.get("before"))
        after = _int(check.get("after"))
        vp_before = _int(check.get("vp_before"))
        vp_after = _int(check.get("vp_after"))
        if not _is_prime(prime) or before <= 0 or before % prime != 0 or after != before // prime:
            raise ValueError("valuation descent preconditions fail")
        if _vp(before, prime) != vp_before or _vp(after, prime) != vp_after or vp_after != vp_before - 1:
            raise ValueError("valuation descent mismatch")
        return
    if op == "nt_descent_lex_pair":
        before = _int_list_len(check.get("before_pair"), 2)
        after = _int_list_len(check.get("after_pair"), 2)
        if any(value < 0 for value in before + after) or not (tuple(after) < tuple(before)):
            raise ValueError("lexicographic descent mismatch")
        return
    if op == "nt_vieta_second_root":
        total = _int(check.get("sum"))
        product = _int(check.get("product"))
        large = _int(check.get("large"))
        small = _int(check.get("small"))
        if large + small != total or large * small != product or not 0 < small < large:
            raise ValueError("Vieta second-root data mismatch")
        return
    if op == "nt_vieta_integrality_gate":
        total = _int(check.get("sum"))
        product = _int(check.get("product"))
        discriminant = _int(check.get("discriminant"))
        sqrt_disc = _int(check.get("sqrt_discriminant"))
        integral = _bool(check.get("integral"))
        actual_disc = total * total - 4 * product
        actual_integral = actual_disc >= 0 and sqrt_disc >= 0 and sqrt_disc * sqrt_disc == actual_disc and (total + sqrt_disc) % 2 == 0
        if discriminant != actual_disc or integral != actual_integral:
            raise ValueError("Vieta integrality gate mismatch")
        return
    if op == "nt_vieta_positivity_gate":
        large = _int(check.get("large"))
        small = _int(check.get("small"))
        positive = _bool(check.get("positive"))
        descends = _bool(check.get("descends"))
        if positive != (small > 0) or descends != (0 < small < large):
            raise ValueError("Vieta positivity gate mismatch")
        return
    if op == "nt_vieta_descent_step":
        total = _int(check.get("sum"))
        product = _int(check.get("product"))
        large = _int(check.get("large"))
        small = _int(check.get("small"))
        before_pair = _int_list_len(check.get("before_pair"), 2)
        after_pair = _int_list_len(check.get("after_pair"), 2)
        if large + small != total or large * small != product or not 0 < small < large:
            raise ValueError("Vieta descent root mismatch")
        if before_pair != [large, product] or after_pair != [small, product]:
            raise ValueError("Vieta descent pair binding mismatch")
        return
    if op == "nt_multiplicative_function_merge":
        a = _int(check.get("a"))
        b = _int(check.get("b"))
        g = _int(check.get("gcd"))
        factors = _int_matrix_width(check.get("factorization"), 2)
        tau = _int(check.get("tau"))
        if math.gcd(a, b) != g or g != 1:
            raise ValueError("multiplicativity requires coprime inputs")
        if _n_from_factors(factors) != a * b or _tau_from_factors(factors) != tau:
            raise ValueError("multiplicative function merge mismatch")
        return
    if op == "nt_pell_solution":
        d = _int(check.get("d"))
        x = _int(check.get("x"))
        y = _int(check.get("y"))
        if d <= 0 or int(math.isqrt(d)) ** 2 == d:
            raise ValueError("Pell D must be positive nonsquare")
        if x * x - d * y * y != 1:
            raise ValueError("Pell solution mismatch")
        return
    if op == "nt_pell_nonsquare_gate":
        d = _int(check.get("d"))
        valid = _bool(check.get("valid"))
        if valid != (d > 0 and math.isqrt(d) ** 2 != d):
            raise ValueError("Pell nonsquare gate mismatch")
        return
    if op == "nt_pell_fundamental_seed":
        d = _int(check.get("d"))
        x = _int(check.get("x"))
        y = _int(check.get("y"))
        bound = _int(check.get("bound"))
        if d <= 0 or math.isqrt(d) ** 2 == d or y <= 0 or bound != y or x * x - d * y * y != 1:
            raise ValueError("Pell seed preconditions fail")
        for smaller_y in range(1, y):
            candidate = 1 + d * smaller_y * smaller_y
            root = math.isqrt(candidate)
            if root * root == candidate:
                raise ValueError("Pell seed is not fundamental")
        return
    if op == "nt_pell_recurrence_step":
        d = _int(check.get("d"))
        seed = _int_list_len(check.get("seed"), 2)
        current = _int_list_len(check.get("current"), 2)
        next_solution = _int_list_len(check.get("next"), 2)
        if seed[0] * seed[0] - d * seed[1] * seed[1] != 1 or current[0] * current[0] - d * current[1] * current[1] != 1:
            raise ValueError("Pell recurrence inputs are not solutions")
        if _pell_next(d, current, seed) != next_solution or next_solution[0] * next_solution[0] - d * next_solution[1] * next_solution[1] != 1:
            raise ValueError("Pell recurrence output mismatch")
        return
    if op == "nt_pell_solution_ledger":
        d = _int(check.get("d"))
        solutions = _int_matrix_width(check.get("solutions"), 2)
        if d <= 0 or math.isqrt(d) ** 2 == d or not solutions:
            raise ValueError("Pell ledger preconditions fail")
        previous_y = -1
        for x, y in solutions:
            if y < previous_y or x * x - d * y * y != 1:
                raise ValueError("Pell ledger solution mismatch")
            previous_y = y
        return
    if op == "analysis_sequence_limit_witness":
        numerator = abs(_int(check.get("numerator")))
        epsilon_num = _int(check.get("epsilon_num"))
        epsilon_den = _int(check.get("epsilon_den"))
        n_witness = _int(check.get("n_witness"))
        if epsilon_num <= 0 or epsilon_den <= 0 or n_witness < 0:
            raise ValueError("invalid epsilon witness data")
        if numerator and Fraction(numerator, n_witness + _int(check.get("shift"))) >= Fraction(epsilon_num, epsilon_den):
            raise ValueError("sequence limit witness does not satisfy tail bound")
        return
    if op == "analysis_monotone_bounded":
        scale = _int(check.get("scale"))
        shift = _int(check.get("shift"))
        lower = _int(check.get("lower"))
        upper = _int(check.get("upper"))
        if scale < 0 or shift <= 0 or lower != 0 or upper != scale:
            raise ValueError("monotone bounded parameters mismatch")
        return
    if op == "analysis_epsilon_delta_linear":
        slope = _int(check.get("slope"))
        epsilon = _int(check.get("epsilon"))
        delta = _int(check.get("delta"))
        if epsilon <= 0 or delta <= 0:
            raise ValueError("epsilon and delta must be positive")
        if slope != 0 and abs(slope) * delta > epsilon:
            raise ValueError("delta too large for linear epsilon proof")
        return
    if op == "analysis_continuity_classification":
        left = _int(check.get("left"))
        right = _int(check.get("right"))
        point = _int(check.get("point"))
        classification = _literal(check.get("classification"), {"continuous", "removable", "jump"})
        actual = "continuous" if left == right == point else ("removable" if left == right else "jump")
        if classification != actual:
            raise ValueError("continuity classification mismatch")
        return
    if op == "analysis_sup_inf_ledger":
        lo = _int(check.get("lo"))
        hi = _int(check.get("hi"))
        if lo > hi or _int(check.get("infimum")) != lo or _int(check.get("supremum")) != hi:
            raise ValueError("sup/inf ledger mismatch")
        _bool(check.get("closed_lo"))
        _bool(check.get("closed_hi"))
        return
    if op == "analysis_series_test":
        num = _int(check.get("ratio_num"))
        den = _int(check.get("ratio_den"))
        converges = _bool(check.get("converges"))
        if den == 0:
            raise ValueError("series ratio denominator is zero")
        if converges != (abs(num) < abs(den)):
            raise ValueError("series convergence classification mismatch")
        return
    if op == "analysis_finite_geometric_sum":
        first_num = _int(check.get("first_num"))
        first_den = _int(check.get("first_den"))
        ratio_num = _int(check.get("ratio_num"))
        ratio_den = _int(check.get("ratio_den"))
        terms = _int(check.get("terms"))
        sum_num = _int(check.get("sum_num"))
        sum_den = _int(check.get("sum_den"))
        if first_den == 0 or ratio_den == 0 or terms < 0 or sum_den <= 0:
            raise ValueError("finite geometric parameters invalid")
        total = sum(Fraction(first_num, first_den) * Fraction(ratio_num, ratio_den) ** k for k in range(terms))
        if (total.numerator, total.denominator) != (sum_num, sum_den):
            raise ValueError("finite geometric sum mismatch")
        return
    if op == "analysis_p_series_threshold":
        p_num = _int(check.get("p_num"))
        p_den = _int(check.get("p_den"))
        converges = _bool(check.get("converges"))
        if p_den <= 0:
            raise ValueError("p-series denominator must be positive")
        if converges != (p_num > p_den):
            raise ValueError("p-series threshold mismatch")
        return
    if op == "analysis_comparison_series_gate":
        relation = _literal(check.get("relation"), {"target_le_known", "target_ge_known"})
        known_converges = _bool(check.get("known_converges"))
        terms_nonnegative = _bool(check.get("terms_nonnegative"))
        conclusion = _literal(check.get("conclusion"), {"converges", "diverges", "blocked"})
        if not terms_nonnegative:
            raise ValueError("comparison test requires nonnegative terms")
        actual = "converges" if relation == "target_le_known" and known_converges else ("diverges" if relation == "target_ge_known" and not known_converges else "blocked")
        if conclusion != actual:
            raise ValueError("comparison series conclusion mismatch")
        return
    if op == "prob_bayes_odds":
        prior = _int_list_len(check.get("prior"), 2)
        likelihood = _int_list_len(check.get("likelihood"), 2)
        posterior = _int_list_len(check.get("posterior"), 2)
        if prior[1] <= 0 or likelihood[1] <= 0:
            raise ValueError("odds denominators must be positive")
        if posterior != [prior[0] * likelihood[0], prior[1] * likelihood[1]]:
            raise ValueError("posterior odds mismatch")
        return
    if op == "prob_independence_disjointness":
        total = _int(check.get("total"))
        a = _int(check.get("a"))
        b = _int(check.get("b"))
        inter = _int(check.get("intersection"))
        if total <= 0 or not 0 <= inter <= min(a, b) or a > total or b > total:
            raise ValueError("event counts are invalid")
        if "independent" in check and _bool(check.get("independent")) != (inter * total == a * b):
            raise ValueError("event independence classification mismatch")
        if "disjoint" in check and _bool(check.get("disjoint")) != (inter == 0):
            raise ValueError("event disjointness classification mismatch")
        return
    if op == "prob_variance_population":
        values = _int_list(check.get("values"))
        mean_num = _int(check.get("mean_num"))
        variance_num = _int(check.get("variance_num"))
        if not values or sum(values) != mean_num:
            raise ValueError("mean numerator mismatch")
        actual = sum((len(values) * value - mean_num) ** 2 for value in values)
        if actual != variance_num:
            raise ValueError("population variance numerator mismatch")
        return
    if op == "prob_binomial_support":
        n = _int(check.get("n"))
        k = _int(check.get("k"))
        p_num = _int(check.get("p_num"))
        p_den = _int(check.get("p_den"))
        if n < 0 or p_den <= 0 or not 0 <= p_num <= p_den:
            raise ValueError("binomial parameters invalid")
        in_support = 0 <= k <= n
        if "in_support" in check:
            if _bool(check.get("in_support")) != in_support:
                raise ValueError("binomial support flag mismatch")
        elif not in_support:
            raise ValueError("binomial support invalid")
        return
    if op == "prob_estimator_interval":
        sample = _int_list(check.get("sample"))
        mean_num = _int(check.get("mean_num"))
        margin = _int(check.get("margin"))
        if not sample or margin < 0 or sum(sample) != mean_num:
            raise ValueError("estimator payload mismatch")
        return
    if op == "prob_clt_standardization":
        n = _int(check.get("n"))
        mu = _int(check.get("mu"))
        sigma2 = _int(check.get("sigma2"))
        observed = _int(check.get("observed"))
        if n <= 0 or sigma2 <= 0:
            raise ValueError("CLT standardization requires n>0 and variance>0")
        if _int(check.get("z_num")) != observed - n * mu or _int(check.get("z_den2")) != n * sigma2:
            raise ValueError("CLT standardization mismatch")
        return
    if op == "la_rank_nullity":
        matrix = _int_matrix_width(check.get("matrix"), 2)
        rank = _int(check.get("rank"))
        nullity = _int(check.get("nullity"))
        actual_rank = _rank2(matrix)
        if rank != actual_rank or nullity != 2 - actual_rank:
            raise ValueError("rank-nullity mismatch")
        return
    if op == "la_diagonalization_gate":
        matrix = _int_matrix_width(check.get("matrix"), 2)
        eigenvalues = _int_list_len(check.get("eigenvalues"), 2)
        if matrix != [[eigenvalues[0], 0], [0, eigenvalues[1]]]:
            raise ValueError("diagonalization gate mismatch")
        return
    if op == "la_eigenbasis_size_gate":
        matrix = _int_matrix_width(check.get("matrix"), 2)
        eigenvectors = _int_matrix_width(check.get("eigenvectors"), 2)
        diagonalizable = _bool(check.get("diagonalizable"))
        if not eigenvectors:
            raise ValueError("eigenbasis must include at least one vector")
        eigenvalues = check.get("eigenvalues")
        if eigenvalues is not None:
            lambdas = _int_list_len(eigenvalues, len(eigenvectors))
        else:
            lambdas = [_int(check.get("eigenvalue")) for _ in eigenvectors]
        for vector, eigenvalue in zip(eigenvectors, lambdas):
            if vector == [0, 0]:
                raise ValueError("zero vector cannot be an eigenvector")
            image = [matrix[0][0] * vector[0] + matrix[0][1] * vector[1], matrix[1][0] * vector[0] + matrix[1][1] * vector[1]]
            if image != [eigenvalue * vector[0], eigenvalue * vector[1]]:
                raise ValueError("eigenvector equation mismatch")
        actual_diagonalizable = len(eigenvectors) == 2 and _det2(eigenvectors) != 0
        if diagonalizable != actual_diagonalizable:
            raise ValueError("eigenbasis size classification mismatch")
        return
    if op == "la_pdp_reconstruction":
        a = _int_matrix_width(check.get("a"), 2)
        p = _int_matrix_width(check.get("p"), 2)
        d = _int_matrix_width(check.get("d"), 2)
        p_inv = _int_matrix_width(check.get("p_inv"), 2)
        identity = [[1, 0], [0, 1]]
        if _matmul2(p, p_inv) != identity or _matmul2(p_inv, p) != identity:
            raise ValueError("P inverse mismatch")
        if _matmul2(_matmul2(p, d), p_inv) != a:
            raise ValueError("PDP inverse reconstruction mismatch")
        return
    if op == "la_repeated_eigen_gate":
        matrix = _int_matrix_width(check.get("matrix"), 2)
        eigenvalue = _int(check.get("eigenvalue"))
        algebraic = _int(check.get("algebraic_multiplicity"))
        geometric = _int(check.get("geometric_multiplicity"))
        diagonalizable = _bool(check.get("diagonalizable"))
        scalar = matrix == [[eigenvalue, 0], [0, eigenvalue]]
        jordan = matrix == [[eigenvalue, 1], [0, eigenvalue]]
        if algebraic != 2 or not (scalar or jordan):
            raise ValueError("repeated eigen gate expects scalar or Jordan block")
        if geometric != (2 if scalar else 1) or diagonalizable != scalar:
            raise ValueError("repeated eigen gate classification mismatch")
        return
    if op == "la_nondiagonalizable_block":
        matrix = _int_matrix_width(check.get("matrix"), 2)
        eigenvalue = _int(check.get("eigenvalue"))
        needed = _int(check.get("needed_vectors"))
        available = _int(check.get("available_vectors"))
        diagonalizable = _bool(check.get("diagonalizable"))
        if matrix != [[eigenvalue, 1], [0, eigenvalue]] or needed != 2 or available != 1 or diagonalizable:
            raise ValueError("nondiagonalizable block mismatch")
        return
    if op == "la_projection_orthogonality":
        u = _int_list_len(check.get("u"), 2)
        v = _int_list_len(check.get("v"), 2)
        projection = _int_list_len(check.get("projection"), 2)
        residual = _int_list_len(check.get("residual"), 2)
        if u[0] == 0 or u[1] != 0:
            raise ValueError("projection oracle expects nonzero x-axis vector")
        if [projection[0] + residual[0], projection[1] + residual[1]] != v:
            raise ValueError("projection plus residual mismatch")
        if residual[0] * u[0] + residual[1] * u[1] != 0:
            raise ValueError("residual is not orthogonal")
        return
    if op == "la_quadratic_form_definiteness":
        matrix = _int_matrix_width(check.get("matrix"), 2)
        classification = _literal(check.get("classification"), {"positive_definite", "semidefinite", "indefinite"})
        if matrix[0][1] != matrix[1][0]:
            raise ValueError("quadratic form matrix must be symmetric")
        det = _det2(matrix)
        actual = "positive_definite" if matrix[0][0] > 0 and det > 0 else ("indefinite" if det < 0 else "semidefinite")
        if classification != actual:
            raise ValueError("quadratic form classification mismatch")
        return
    if op == "la_change_of_basis":
        basis = _int_matrix_width(check.get("basis"), 2)
        coords = _int_list_len(check.get("coords"), 2)
        vector = _int_list_len(check.get("vector"), 2)
        if _det2(basis) == 0:
            raise ValueError("basis is singular")
        if [basis[0][0] * coords[0] + basis[0][1] * coords[1], basis[1][0] * coords[0] + basis[1][1] * coords[1]] != vector:
            raise ValueError("basis reconstruction mismatch")
        return
    if op == "la_lu_factorization":
        a = _int_matrix_width(check.get("a"), 2)
        l = _int_matrix_width(check.get("l"), 2)
        u = _int_matrix_width(check.get("u"), 2)
        product = [[l[0][0] * u[0][0] + l[0][1] * u[1][0], l[0][0] * u[0][1] + l[0][1] * u[1][1]], [l[1][0] * u[0][0] + l[1][1] * u[1][0], l[1][0] * u[0][1] + l[1][1] * u[1][1]]]
        if product != a or l[0][1] != 0 or u[1][0] != 0:
            raise ValueError("LU factorization mismatch")
        return
    if op == "alg_recurrence_induction":
        n = _int(check.get("n"))
        value = _int(check.get("value"))
        if n < 0 or value != n * (n + 1) // 2:
            raise ValueError("triangular recurrence mismatch")
        return
    if op == "alg_bfs_reachability":
        vertices = _int_list(check.get("vertices"))
        edges = _int_pairs(check.get("edges"))
        start = _int(check.get("start"))
        reachable = _int_list(check.get("reachable"))
        if start not in set(vertices):
            raise ValueError("BFS start outside vertices")
        seen = {start}
        changed = True
        while changed:
            changed = False
            for a, b in edges:
                if a not in set(vertices) or b not in set(vertices):
                    raise ValueError("edge leaves graph")
                if a in seen and b not in seen:
                    seen.add(b)
                    changed = True
        if sorted(seen) != sorted(reachable):
            raise ValueError("BFS reachable set mismatch")
        return
    if op == "alg_topological_order":
        vertices = _int_list(check.get("vertices"))
        edges = _int_pairs(check.get("edges"))
        order = _int_list(check.get("order"))
        if sorted(order) != sorted(vertices):
            raise ValueError("topological order is not a full vertex ordering")
        pos = {vertex: index for index, vertex in enumerate(order)}
        if any(pos[a] >= pos[b] for a, b in edges):
            raise ValueError("topological order violates an edge")
        return
    if op == "alg_shortest_path":
        vertices = _int_list(check.get("vertices"))
        edges = _int_matrix_width(check.get("edges"), 3)
        source = _int(check.get("source"))
        distances = _int_list(check.get("distances"))
        if len(distances) != len(vertices) or any(weight < 0 for _, _, weight in edges):
            raise ValueError("shortest path payload invalid")
        actual = [10**9] * len(vertices)
        actual[source] = 0
        for _ in vertices:
            for a, b, weight in edges:
                actual[b] = min(actual[b], actual[a] + weight)
        if actual != distances:
            raise ValueError("shortest path distances mismatch")
        return
    if op == "alg_dp_coin_change":
        coins = _int_list(check.get("coins"))
        target = _int(check.get("target"))
        ways = _int(check.get("ways"))
        if target < 0 or any(coin <= 0 for coin in coins):
            raise ValueError("coin-change parameters invalid")
        dp = [1] + [0] * target
        for coin in coins:
            for amount in range(coin, target + 1):
                dp[amount] += dp[amount - coin]
        if dp[target] != ways:
            raise ValueError("coin-change count mismatch")
        return
    if op == "alg_dp_grid_paths":
        rows = _int(check.get("rows"))
        cols = _int(check.get("cols"))
        blocked = _int_matrix_width(check.get("blocked"), 2)
        dp = _int_matrix_width(check.get("dp"), cols)
        ways = _int(check.get("ways"))
        if rows <= 0 or cols <= 0 or len(dp) != rows:
            raise ValueError("grid dimensions invalid")
        blocked_set = {tuple(cell) for cell in blocked}
        if any(not (0 <= r < rows and 0 <= c < cols) for r, c in blocked_set):
            raise ValueError("blocked grid cell outside dimensions")
        actual = [[0 for _ in range(cols)] for _ in range(rows)]
        for r in range(rows):
            for c in range(cols):
                if (r, c) in blocked_set:
                    continue
                if r == 0 and c == 0:
                    actual[r][c] = 1
                else:
                    actual[r][c] = (actual[r - 1][c] if r else 0) + (actual[r][c - 1] if c else 0)
        if dp != actual or ways != actual[-1][-1]:
            raise ValueError("grid-path DP mismatch")
        return
    if op == "alg_dp_bounded_knapsack":
        weights = _int_list(check.get("weights"))
        values = _int_list(check.get("values"))
        limits = _int_list(check.get("limits"))
        capacity = _int(check.get("capacity"))
        best = _int(check.get("best_value"))
        if not weights or not (len(weights) == len(values) == len(limits)) or capacity < 0:
            raise ValueError("bounded knapsack dimensions invalid")
        if any(weight <= 0 for weight in weights) or any(limit < 0 for limit in limits):
            raise ValueError("bounded knapsack parameters invalid")
        actual = 0
        for counts in _bounded_count_vectors(limits):
            weight = sum(count * weights[index] for index, count in enumerate(counts))
            if weight <= capacity:
                actual = max(actual, sum(count * values[index] for index, count in enumerate(counts)))
        if best != actual:
            raise ValueError("bounded knapsack optimum mismatch")
        return
    if op == "alg_dp_lcs_table":
        left = _string(check.get("left"))
        right = _string(check.get("right"))
        table = _int_matrix_width(check.get("table"), len(right) + 1)
        length = _int(check.get("length"))
        if len(table) != len(left) + 1:
            raise ValueError("LCS table height mismatch")
        actual = [[0 for _ in range(len(right) + 1)] for _ in range(len(left) + 1)]
        for i, left_char in enumerate(left, start=1):
            for j, right_char in enumerate(right, start=1):
                actual[i][j] = actual[i - 1][j - 1] + 1 if left_char == right_char else max(actual[i - 1][j], actual[i][j - 1])
        if table != actual or length != actual[-1][-1]:
            raise ValueError("LCS DP table mismatch")
        return
    if op == "alg_dfa_run":
        states = _int_list(check.get("states"))
        alphabet = _str_list(check.get("alphabet"))
        start = _int(check.get("start"))
        accepting = _int_list(check.get("accepting"))
        transitions = _dfa_transitions(check.get("transitions"))
        word = _string(check.get("word"))
        accepted = _bool(check.get("accepted"))
        transition_map = {(src, symbol): dst for src, symbol, dst in transitions}
        if set(transition_map) != {(state, symbol) for state in states for symbol in alphabet}:
            raise ValueError("DFA transition function is not total")
        state = start
        for symbol in word:
            if symbol not in alphabet:
                raise ValueError("word symbol outside alphabet")
            state = transition_map[(state, symbol)]
        if (state in set(accepting)) != accepted:
            raise ValueError("DFA acceptance mismatch")
        return
    if op == "aa_orbit_stabilizer":
        group_order = _int(check.get("group_order"))
        set_size = _int(check.get("set_size"))
        step = _int(check.get("step"))
        point = _int(check.get("point"))
        orbit = _int_list(check.get("orbit"))
        stabilizer = _int_list(check.get("stabilizer"))
        if group_order <= 0 or set_size <= 0 or (step * group_order) % set_size != 0:
            raise ValueError("cyclic action is not well-defined")
        actual_orbit = sorted({(point + step * g) % set_size for g in range(group_order)})
        actual_stabilizer = [g for g in range(group_order) if (point + step * g) % set_size == point]
        if orbit != actual_orbit or stabilizer != actual_stabilizer or len(orbit) * len(stabilizer) != group_order:
            raise ValueError("orbit-stabilizer mismatch")
        return
    if op == "aa_sylow_count_constraints":
        group_order = _int(check.get("group_order"))
        prime = _int(check.get("p"))
        count = _int(check.get("count"))
        if not _is_prime(prime) or group_order <= 0 or count <= 0:
            raise ValueError("Sylow parameters invalid")
        p_power = 1
        rest = group_order
        while rest % prime == 0:
            p_power *= prime
            rest //= prime
        if "p_power" in check and _int(check.get("p_power")) != p_power:
            raise ValueError("declared Sylow p-power mismatch")
        if "cofactor" in check and _int(check.get("cofactor")) != rest:
            raise ValueError("declared Sylow cofactor mismatch")
        if count % prime != 1 or rest % count != 0:
            raise ValueError("Sylow count constraints fail")
        return
    if op == "aa_product_quotient_zn":
        n = _int(check.get("n"))
        d = _int(check.get("d"))
        m = _int(check.get("m"))
        subgroup = _int_list(check.get("subgroup"))
        product_order = _int(check.get("product_order"))
        if n <= 0 or d <= 0 or n % d or subgroup != list(range(0, n, d)) or product_order != n * m:
            raise ValueError("Z_n product/quotient mismatch")
        if "cosets" in check:
            cosets = _int_matrix_allow_empty_rows(check.get("cosets"))
            expected = [sorted({(r + h) % n for h in subgroup}) for r in range(d)]
            flattened = [value for coset in cosets for value in coset]
            if cosets != expected or sorted(flattened) != list(range(n)):
                raise ValueError("Z_n coset partition mismatch")
        return
    if op == "aa_ideal_quotient_zn":
        n = _int(check.get("n"))
        d = _int(check.get("d"))
        ideal = _int_list(check.get("ideal"))
        quotient_size = _int(check.get("quotient_size"))
        if n <= 0 or d <= 0 or n % d or ideal != list(range(0, n, d)) or quotient_size != d:
            raise ValueError("Z_n ideal quotient mismatch")
        ideal_set = set(ideal)
        if any((r * x) % n not in ideal_set for r in range(n) for x in ideal):
            raise ValueError("Z_n ideal absorption mismatch")
        return
    if op == "aa_field_extension_poly_mul":
        prime = _int(check.get("p"))
        modulus = _int_list(check.get("modulus"))
        a = _int_list(check.get("a"))
        b = _int_list(check.get("b"))
        product_reduced = _int_list(check.get("product_reduced"))
        if not _is_prime(prime) or not _poly_irreducible_small(modulus, prime):
            raise ValueError("field extension modulus is not irreducible")
        if _poly_mul_reduce(a, b, modulus, prime) != _poly_trim(product_reduced):
            raise ValueError("field extension product reduction mismatch")
        return
    if op == "aa_poly_irreducible_root_test":
        prime = _int(check.get("p"))
        poly = _int_list(check.get("poly"))
        irreducible = _bool(check.get("irreducible"))
        if not _is_prime(prime) or len(poly) not in {3, 4}:
            raise ValueError("root-test irreducibility only supports degree 2/3")
        if "roots" in check:
            roots = _int_list(check.get("roots"))
            actual_roots = [x for x in range(prime) if _poly_eval(poly, x, prime) == 0]
            if roots != actual_roots:
                raise ValueError("polynomial root table mismatch")
        actual = _poly_irreducible_small(poly, prime)
        if actual != irreducible:
            raise ValueError("irreducibility flag mismatch")
        return
    if op == "formal_theorem_precondition_match":
        required = set(_str_list(check.get("required")))
        known = set(_str_list(check.get("known")))
        supplied = set(_str_list(check.get("supplied")))
        missing = set(_str_list(check.get("missing")))
        if required - (known | supplied) != missing:
            raise ValueError("theorem precondition missing set mismatch")
        if "applicable" in check and _bool(check.get("applicable")) != (not missing):
            raise ValueError("theorem applicability flag mismatch")
        return
    raise ValueError(f"unsupported check op {op!r}")


def _int(value: Any) -> int:
    if not isinstance(value, int):
        raise ValueError(f"expected int, got {value!r}")
    return value


def _number(value: Any) -> int | float:
    if not isinstance(value, (int, float)):
        raise ValueError(f"expected number, got {value!r}")
    return value


def _int_list(value: Any) -> list[int]:
    if not isinstance(value, list) or not all(isinstance(item, int) for item in value):
        raise ValueError(f"expected list[int], got {value!r}")
    return value


def _bool(value: Any) -> bool:
    if not isinstance(value, bool):
        raise ValueError(f"expected bool, got {value!r}")
    return value


def _int_pairs(value: Any) -> list[tuple[int, int]]:
    if (
        not isinstance(value, list)
        or not all(isinstance(item, list) and len(item) == 2 and all(isinstance(term, int) for term in item) for item in value)
    ):
        raise ValueError(f"expected list[pair[int,int]], got {value!r}")
    return [(item[0], item[1]) for item in value]


def _int_matrix(value: Any) -> list[list[int]]:
    if not isinstance(value, list) or not all(isinstance(row, list) and all(isinstance(item, int) for item in row) for row in value):
        raise ValueError(f"expected list[list[int]], got {value!r}")
    if any(not row for row in value):
        raise ValueError("polynomial factors must be nonempty")
    return value


def _int_matrix_width(value: Any, width: int) -> list[list[int]]:
    matrix = _int_matrix(value)
    if any(len(row) != width for row in matrix):
        raise ValueError(f"expected matrix rows of width {width}")
    return matrix


def _int_matrix_allow_empty_rows(value: Any) -> list[list[int]]:
    if not isinstance(value, list) or not all(isinstance(row, list) and all(isinstance(item, int) for item in row) for row in value):
        raise ValueError(f"expected list[list[int]], got {value!r}")
    return value


def _int_list_len(value: Any, length: int) -> list[int]:
    result = _int_list(value)
    if len(result) != length:
        raise ValueError(f"expected list[int] of length {length}, got {value!r}")
    return result


def _string(value: Any) -> str:
    if not isinstance(value, str):
        raise ValueError(f"expected string, got {value!r}")
    return value


def _str_list(value: Any) -> list[str]:
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise ValueError(f"expected list[str], got {value!r}")
    return value


def _dict_list(value: Any) -> list[dict[str, Any]]:
    if not isinstance(value, list) or not all(isinstance(item, dict) for item in value):
        raise ValueError(f"expected list[dict], got {value!r}")
    return value


def _literal(value: Any, allowed: set[str]) -> str:
    if not isinstance(value, str) or value not in allowed:
        raise ValueError(f"expected one of {sorted(allowed)}, got {value!r}")
    return value


def _poly_from_squares(squares: list[list[int]]) -> list[int]:
    coeffs = [0, 0, 0]
    for coef, linear, constant in squares:
        coeffs[0] += coef * linear * linear
        coeffs[1] += 2 * coef * linear * constant
        coeffs[2] += coef * constant * constant
    return coeffs


def _validated_total_table(domain: list[int], codomain: list[int], table: list[tuple[int, int]]) -> dict[int, int]:
    domain_set = set(domain)
    codomain_set = set(codomain)
    if len(domain_set) != len(domain) or len(codomain_set) != len(codomain):
        raise ValueError("domain and codomain must not contain duplicates")
    keys = [key for key, _ in table]
    if sorted(keys) != sorted(domain):
        raise ValueError("table does not cover domain exactly")
    mapping = dict(table)
    if any(value not in codomain_set for value in mapping.values()):
        raise ValueError("table output outside codomain")
    return mapping


def _is_prime(n: int) -> bool:
    if n < 2:
        return False
    for factor in range(2, int(math.isqrt(n)) + 1):
        if n % factor == 0:
            return False
    return True


def _vp(value: int, prime: int) -> int:
    value = abs(value)
    exponent = 0
    while value and value % prime == 0:
        exponent += 1
        value //= prime
    return exponent


def _multiplicative_order(base: int, modulus: int) -> int:
    if modulus <= 1 or math.gcd(base, modulus) != 1:
        raise ValueError("multiplicative order preconditions fail")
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


def _n_from_factors(factors: list[list[int]]) -> int:
    value = 1
    for prime, exponent in factors:
        if not _is_prime(prime) or exponent <= 0:
            raise ValueError("invalid prime factorization")
        value *= prime**exponent
    return value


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
    if all(value == 0 for row in matrix for value in row):
        return 0
    if _det2(matrix) != 0:
        return 2
    return 1


def _matmul2(a: list[list[int]], b: list[list[int]]) -> list[list[int]]:
    return [
        [a[0][0] * b[0][0] + a[0][1] * b[1][0], a[0][0] * b[0][1] + a[0][1] * b[1][1]],
        [a[1][0] * b[0][0] + a[1][1] * b[1][0], a[1][0] * b[0][1] + a[1][1] * b[1][1]],
    ]


def _dfa_transitions(value: Any) -> list[tuple[int, str, int]]:
    if (
        not isinstance(value, list)
        or not all(
            isinstance(row, list)
            and len(row) == 3
            and isinstance(row[0], int)
            and isinstance(row[1], str)
            and isinstance(row[2], int)
            for row in value
        )
    ):
        raise ValueError(f"expected DFA transitions, got {value!r}")
    return [(row[0], row[1], row[2]) for row in value]


def _poly_eval(poly: list[int], x: int, modulus: int) -> int:
    total = 0
    power = 1
    for coeff in poly:
        total = (total + coeff * power) % modulus
        power = (power * x) % modulus
    return total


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
        if mod[-1] % prime == 0:
            raise ValueError("modulus leading coefficient is zero")
        coeff = product[-1] * pow(mod[-1], -1, prime) % prime
        shift = len(product) - len(mod)
        for index, mod_coeff in enumerate(mod):
            product[shift + index] = (product[shift + index] - coeff * mod_coeff) % prime
        product = _poly_trim(product)
    return product


def _poly_irreducible_small(poly: list[int], prime: int) -> bool:
    if len(poly) not in {3, 4} or poly[-1] % prime == 0:
        return False
    return all(_poly_eval(poly, x, prime) != 0 for x in range(prime))


def _fraction_text(value: Any) -> str:
    if not isinstance(value, str):
        raise ValueError(f"expected fraction text, got {value!r}")
    if not re.fullmatch(r"-?\d+(?:/[1-9]\d*)?", value):
        raise ValueError(f"invalid fraction text {value!r}")
    return value


def _fmt_fraction(value: Fraction) -> str:
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def _coefficient_product(factors: list[list[int]], degree: int) -> int:
    coeffs = [1]
    for factor in factors:
        next_coeffs = [0] * (len(coeffs) + len(factor) - 1)
        for i, a in enumerate(coeffs):
            for j, b in enumerate(factor):
                next_coeffs[i + j] += a * b
        coeffs = next_coeffs
    return coeffs[degree] if 0 <= degree < len(coeffs) else 0


def _recurrence_value(initial: list[int], coeffs: list[int], n: int) -> int:
    values = list(initial)
    while len(values) <= n:
        values.append(sum(coeff * values[-index - 1] for index, coeff in enumerate(coeffs)))
    return values[n]


def _partition_count(n: int, max_part: int) -> int:
    dp = [0] * (n + 1)
    dp[0] = 1
    for part in range(1, max_part + 1):
        for total in range(part, n + 1):
            dp[total] += dp[total - part]
    return dp[n]


# ==========================================================================
# Band-C (41-49) cert_payload-first oracle. Recomputes each family's answer
# INDEPENDENTLY from the stated inputs (the payload stores inputs only, never
# intermediate results), then checks answer + stage binding. No base64 lives in
# the trace; the payload is off-trace on Problem.cert_payload.
# ==========================================================================
from fractions import Fraction as _Fr

_BC_BACKEND = "python-rounded-bandc"


class _BCRefute(Exception):
    pass


def _bc_gcd(a: int, b: int) -> int:
    return math.gcd(a, b)


def _bc_phi(m: int) -> int:
    r, p, mm = m, 2, m
    while p * p <= mm:
        if mm % p == 0:
            while mm % p == 0:
                mm //= p
            r -= r // p
        p += 1
    if mm > 1:
        r -= r // mm
    return r


def _bc_polymul(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        for j, bj in enumerate(b):
            out[i + j] += ai * bj
    return out


def _bc_partition(n: int, max_part: int) -> int:
    dp = [1] + [0] * n
    for part in range(1, max_part + 1):
        for s in range(part, n + 1):
            dp[s] += dp[s - part]
    return dp[n]


def _bc_first_collision(seq):
    seen = {}
    for idx, v in enumerate(seq):
        if v in seen:
            return seen[v], idx
        seen[v] = idx
    return None


def _bc_orbit(f, start):
    orbit, seen, x = [], set(), start
    while x not in seen:
        seen.add(x)
        orbit.append(x)
        x = f[x]
    return orbit


def _bc_cplx_str(re: int, im: int) -> str:
    return f"{ff(re)}+{ff(im)}i" if im >= 0 else f"{ff(re)}−{ff(abs(im))}i"


def _rc_bijection_inverse(d):
    f, k = d["f"], d["k"]
    if len(set(f)) == len(f):
        return str(f.index(k))
    a, b = _bc_first_collision(f)
    return f"not_bijection@{a},{b}"


def _rc_involution_pairs(d):
    perm = d["perm"]
    n = len(perm)
    if any(perm[perm[x]] != x for x in range(n)):
        raise _BCRefute("perm is not an involution")
    fixed = sum(1 for x in range(n) if perm[x] == x)
    return f"fixed={fixed};pairs={(n - fixed) // 2}"


def _rc_encoding(d):
    a, L = d["a"], d["L"]
    return str(a * (a - 1) ** (L - 1) if d["no_repeat"] else a ** L)


def _rc_catalan(d):
    n = d["n"]
    return str(binom(2 * n, n) // (n + 1))


def _rc_lattice(d):
    up, right = d["up"], d["right"]
    return str(binom(up + right, up) - binom(up + right, up - 1))


def _rc_catalan_assembly(d):
    n = d["a"] + d["b"] + 1
    return str(binom(2 * n, n) // (n + 1))


def _rc_incidence(d):
    return str(sum(d["row_degrees"]))


def _rc_graph_regular(d):
    # Verdict plus certificate: the edge count a d-regular graph on n vertices
    # must have, or the odd handshake sum that refutes its existence.
    n, deg = d["n"], d["d"]
    product = n * deg
    if product % 2 != 0:
        return f"rejected,nd={product}"
    return f"feasible,m={product // 2}"


def _rc_pigeonhole(d):
    return str(-(-d["objects"] // d["boxes"]))


def _rc_cycle_coloring(d):
    L, k = d["L"], d["k"]
    return str((k - 1) ** L + (-1) ** L * (k - 1))


def _rc_expectation(d):
    # The LEAST value at or above the average (see the generator): `max` was
    # solvable by a heuristic that never computes the average.
    values = list(d["values"])
    average = Fraction(sum(values), len(values))
    return str(min(v for v in values if Fraction(v) >= average))


def _rc_turan(d):
    n = d["n"]
    return str((n * n) // 4)


def _rc_coeff_product(d):
    return str(_bc_polymul(d["f"], d["g"])[d["d"]])


def _rc_recurrence(d):
    seq = [d["a0"], d["a1"]]
    while len(seq) <= d["k"]:
        seq.append(seq[-1] + seq[-2])
    return str(seq[d["k"]])


def _rc_catalan_ballot(d):
    n = d["n"]
    return str(binom(2 * n, n) - binom(2 * n, n + 1))


def _rc_burnside(d):
    n, k = d["n"], d["k"]
    total = sum(_bc_phi(dv) * k ** (n // dv) for dv in range(1, n + 1) if n % dv == 0)
    return str(total // n)


def _rc_partition(d):
    return str(_bc_partition(d["m"], d["maxpart"]))


def _rc_catalan_from_rec(d):
    seq = [d["a0"], d["a1"]]
    while len(seq) <= 5:
        seq.append(seq[-1] + seq[-2])
    n = max(seq[5], 3)
    return str(binom(2 * n, n) // (n + 1))


def _rc_normalization(d):
    vals = d["values"]
    return ff(_Fr(max(vals), sum(vals)))


def _rc_amgm(d):
    return str((d["a"] - d["b"]) ** 2)


def _rc_cauchy_engel(d):
    a, b, x, y = d["a"], d["b"], d["x"], d["y"]
    return ff(_Fr(a * a, x) + _Fr(b * b, y) - _Fr((a + b) ** 2, x + y))


def _rc_jensen(d):
    return ff(_Fr((d["a"] - d["b"]) ** 2, 4))


def _rc_sign_gate(d):
    a, b, m = d["a"], d["b"], d["m"]
    rel = "<" if m > 0 else ">"
    return f"{ff(a * m)}{rel}{ff(b * m)}"


def _rc_sos(d):
    p, q = d["p"], d["q"]
    return ff(_Fr(4 * q - p * p, 4))


def _rc_equality_min(d):
    s = d["s"]
    return ff(_Fr(s * s, 2))


def _rc_symmetric(d):
    return str(d["p"] * d["p"] - 2 * d["q"])


def _rc_smoothing(d):
    x, y, m = d["x"], d["y"], d["m"]
    if x + y != 2 * m:
        raise _BCRefute("smoothing pair does not preserve the sum")
    return str(x * x + y * y - 2 * m * m)


def _rc_boundary(d):
    m, b, lo, hi = d["m"], d["b"], d["lo"], d["hi"]
    at, where = (hi, "hi") if m > 0 else (lo, "lo")
    return f"{ff(m * at + b)}@{where}"


def _rc_rearrangement(d):
    a, b = d["a"], d["b"]
    same = sum(ai * bi for ai, bi in zip(a, b))
    rev = sum(ai * bi for ai, bi in zip(a, b[::-1]))
    return f"same={same};rev={rev}"


def _rc_inequality_assembly(d):
    return str(d["p"] * d["p"] - 4 * d["q"])


def _rc_fe_composition(d):
    return str(d["f"][d["g"][d["x"]]])


def _rc_fe_involution(d):
    # Generalized 2026-07-26: recompute #fixed from the LISTED permutation
    # (same pattern as `_rc_involution_pairs` for 41.2), rather than deriving
    # it from n's parity via the old fixed reflection-map closed form. The
    # closed form was a real theorem for that ONE specific map, but it made
    # #fixed a pure function of the printed domain size -- reading no
    # permutation at all recovered the answer. This independently verifies
    # the permutation actually IS an involution before trusting its fixed
    # count, so a corrupted perm or a corrupted `fixed` both refute.
    perm = d["perm"]
    n = len(perm)
    if any(perm[perm[x]] != x for x in range(n)):
        raise _BCRefute("perm is not an involution")
    fixed = sum(1 for x in range(n) if perm[x] == x)
    return f"involution;fixed={fixed}"


def _rc_fe_injective(d):
    f = d["f"]
    if len(set(f)) == len(f):
        return "injective"
    a, b = _bc_first_collision(f)
    return f"collision@{a},{b}"


def _rc_fe_surjective(d):
    f, y, n = d["f"], d["y"], len(d["f"])
    image = set(f)
    if len(image) == n:
        return str(sum(1 for v in f if v == y))
    return f"not_surjective:missing={sorted(set(range(n)) - image)[0]}"


def _rc_fe_orbit(d):
    orbit = _bc_orbit(d["f"], d["start"])
    return f"orbit={orbit};length={len(orbit)}"


def _rc_fe_cycle(d):
    f, start = d["f"], d["start"]
    if len(set(f)) != len(f):
        raise _BCRefute("map is not a permutation")
    length, x = 0, start
    while True:
        x = f[x]
        length += 1
        if x == start:
            break
    return str(length)


def _rc_fe_additive(d):
    return str((d["c"] * d["k"]) % d["m"])


def _rc_fe_multiplicative(d):
    return str(pow(d["a"], d["e"], d["m"]))


def _rc_fe_period(d):
    return str(_bc_gcd(d["p"], d["q"]))


def _rc_fe_contradiction(d):
    return str(d["u1"]) if d["u1"] == d["u2"] else f"contradiction@{d['t']}"


def _rc_fe_parameter(d):
    m = d["m"]
    return str(sum(1 for t in range(m) if (t * t) % m == 1 % m))


def _rc_fe_table_rejection(d):
    m, table = d["m"], d["table"]
    for a in range(m):
        for b in range(m):
            if table[(a + b) % m] != (table[a] + table[b]) % m:
                return f"reject@{a},{b}"
    return "valid"


def _rc_geo_cyclic(d):
    r2 = d["r2"]
    return str(sum(1 for p in d["points"] if p[0] * p[0] + p[1] * p[1] == r2))


def _rc_geo_power(d):
    pa, pb = d["pa"], d["pb"]
    if (pa * pa) % pb != 0:
        raise _BCRefute("PB does not divide PA^2")
    return str(pa * pa // pb)


def _rc_geo_parallel(d):
    u, v = d["u"], d["v"]
    cross = u[0] * v[1] - u[1] * v[0]
    if cross == 0:
        k = _Fr(v[0], u[0]) if u[0] != 0 else _Fr(v[1], u[1])
        return ff(k)
    return f"not_parallel:cross={cross}"


def _rc_geo_angle(d):
    return str(180 - d["a"] - d["b"])


def _rc_geo_midcen(d):
    A, B, C = d["A"], d["B"], d["C"]
    mid = (_Fr(A[0] + B[0], 2), _Fr(A[1] + B[1], 2))
    cen = (_Fr(A[0] + B[0] + C[0], 3), _Fr(A[1] + B[1] + C[1], 3))
    return f"mid=({ff(mid[0])},{ff(mid[1])});centroid=({ff(cen[0])},{ff(cen[1])})"


def _rc_geo_centroid_assembly(d):
    A, B, C = d["A"], d["B"], d["C"]
    cen = (_Fr(A[0] + B[0] + C[0], 3), _Fr(A[1] + B[1] + C[1], 3))
    return f"({ff(cen[0])},{ff(cen[1])})"


def _rc_geo_complex(d):
    a, b, w = d["a"], d["b"], d["w"]
    return _bc_cplx_str(a * w[0] - b * w[1], a * w[1] + b * w[0])


def _rc_geo_inversion(d):
    r, op = d["r"], d["op"]
    if (r * r) % op != 0:
        raise _BCRefute("OP does not divide R^2")
    return str(r * r // op)


def _rc_geo_barycentric(d):
    masses, xs = d["masses"], d["xs"]
    return ff(_Fr(sum(m * x for m, x in zip(masses, xs)), sum(masses)))


def _rc_geo_roots(d):
    n, k = d["n"], d["k"]
    return ff(_Fr((k % n) * 360, n))


def _rc_geo_homothety(d):
    k = _Fr(d["n1"], d["d1"]) * _Fr(d["n2"], d["d2"])
    return ff(k * d["x"])


def _rc_geo_transform_assembly(d):
    a, b, k = d["a"], d["b"], d["k"]
    r1, i1 = -b, a
    return _bc_cplx_str(k * r1, k * i1)


_BC_RECOMPUTE = {
    "bijection_inverse": _rc_bijection_inverse,
    "involution_pairs": _rc_involution_pairs,
    "encoding_count": _rc_encoding,
    "catalan": _rc_catalan,
    "lattice_reflection": _rc_lattice,
    "catalan_assembly": _rc_catalan_assembly,
    "incidence_count": _rc_incidence,
    "graph_regular": _rc_graph_regular,
    "pigeonhole": _rc_pigeonhole,
    "cycle_coloring": _rc_cycle_coloring,
    "expectation_witness": _rc_expectation,
    "extremal_turan": _rc_turan,
    "coefficient_product": _rc_coeff_product,
    "recurrence_value": _rc_recurrence,
    "catalan_ballot": _rc_catalan_ballot,
    "burnside_necklace": _rc_burnside,
    "partition_count": _rc_partition,
    "catalan_from_recurrence": _rc_catalan_from_rec,
    "normalization": _rc_normalization,
    "amgm_gap": _rc_amgm,
    "cauchy_engel": _rc_cauchy_engel,
    "jensen_gap": _rc_jensen,
    "sign_gate": _rc_sign_gate,
    "sos_residual": _rc_sos,
    "equality_min": _rc_equality_min,
    "symmetric_powersum": _rc_symmetric,
    "smoothing": _rc_smoothing,
    "boundary_max": _rc_boundary,
    "rearrangement": _rc_rearrangement,
    "inequality_assembly": _rc_inequality_assembly,
    "fe_composition": _rc_fe_composition,
    "fe_involution": _rc_fe_involution,
    "fe_injective": _rc_fe_injective,
    "fe_surjective": _rc_fe_surjective,
    "fe_orbit": _rc_fe_orbit,
    "fe_cycle_length": _rc_fe_cycle,
    "fe_additive": _rc_fe_additive,
    "fe_multiplicative": _rc_fe_multiplicative,
    "fe_period": _rc_fe_period,
    "fe_contradiction": _rc_fe_contradiction,
    "fe_parameter_branch": _rc_fe_parameter,
    "fe_table_rejection": _rc_fe_table_rejection,
    "geo_cyclic": _rc_geo_cyclic,
    "geo_power": _rc_geo_power,
    "geo_parallel": _rc_geo_parallel,
    "geo_angle_sum": _rc_geo_angle,
    "geo_midpoint_centroid": _rc_geo_midcen,
    "geo_centroid_assembly": _rc_geo_centroid_assembly,
    "geo_complex_mul": _rc_geo_complex,
    "geo_inversion": _rc_geo_inversion,
    "geo_barycentric": _rc_geo_barycentric,
    "geo_roots_unity": _rc_geo_roots,
    "geo_homothety": _rc_geo_homothety,
    "geo_transform_assembly": _rc_geo_transform_assembly,
}


# -- band-D stage 50 (number theory) recompute -----------------------------
def _rc_nt_valuation(d):
    return str(_vp(d["n"], d["p"]))


def _rc_nt_lte(d):
    p, a, b, n = d["p"], d["a"], d["b"], d["n"]
    if p == 2 or (a - b) % p != 0 or a % p == 0 or b % p == 0:
        raise _BCRefute("LTE preconditions (p odd, p∣a−b, p∤a,b) fail")
    return str(_vp(a - b, p) + _vp(n, p))


def _rc_nt_order(d):
    if math.gcd(d["a"], d["n"]) != 1:
        raise _BCRefute("order needs gcd(a,n)=1")
    return str(_mult_order(d["a"], d["n"]))


def _rc_nt_order_coprime(d):
    if math.gcd(d["a"], d["n"]) != 1:
        return "undefined"
    return str(_mult_order(d["a"], d["n"]))


def _rc_nt_order_minimal(d):
    if math.gcd(d["a"], d["n"]) != 1:
        raise _BCRefute("order needs gcd(a,n)=1")
    return str(_mult_order(d["a"], d["n"]))


def _rc_nt_order_index(d):
    if math.gcd(d["a"], d["n"]) != 1:
        raise _BCRefute("order needs gcd(a,n)=1")
    return str(_phi(d["n"]) // _mult_order(d["a"], d["n"]))


def _rc_nt_order_cycle(d):
    if math.gcd(d["a"], d["n"]) != 1:
        raise _BCRefute("order needs gcd(a,n)=1")
    return str(_mult_order(d["a"], d["n"]))


def _rc_nt_power_select(d):
    a, E, n = d["a"], d["E"], d["n"]
    if math.gcd(a, n) != 1:
        return "no_theorem:gcd>1"
    return str(pow(a, E, n))


def _rc_nt_fermat(d):
    a, E, n = d["a"], d["E"], d["n"]
    if not _is_prime(n) or a % n == 0:
        raise _BCRefute("Fermat needs prime p and p∤a")
    return str(pow(a, E, n))


def _rc_nt_euler(d):
    a, E, n = d["a"], d["E"], d["n"]
    if math.gcd(a, n) != 1:
        raise _BCRefute("Euler needs gcd(a,n)=1")
    return str(pow(a, E, n))


def _rc_nt_wilson(d):
    p = d["p"]
    if not _is_prime(p):
        raise _BCRefute("Wilson needs a prime")
    return str(p - 1)


def _rc_nt_exponent_reduce(d):
    a, E, n = d["a"], d["E"], d["n"]
    if math.gcd(a, n) != 1:
        raise _BCRefute("needs gcd(a,n)=1")
    period = n - 1 if _is_prime(n) else _phi(n)
    return str(E % period)


def _rc_nt_modulus_select(d):
    r, m = d["r"], d["m"]
    for x in range(m):
        if (x * x) % m == r % m:
            return str(x)
    return "none"


def _rc_nt_qr(d):
    q, p = d["q"], d["p"]
    for x in range(1, p):
        if (x * x) % p == q % p:
            return str(x)
    return "none"


def _rc_nt_divisor_function(d):
    n, which = d["n"], d["which"]
    f = _factorize(n)
    if which == "tau":
        val = 1
        for e in f.values():
            val *= e + 1
    elif which == "sigma":
        val = 1
        for p, e in f.items():
            val *= (p ** (e + 1) - 1) // (p - 1)
    elif which == "phi":
        val = _phi(n)
    else:
        raise _BCRefute(f"unknown divisor function {which!r}")
    return str(val)


_BC_RECOMPUTE.update({
    "nt_valuation": _rc_nt_valuation,
    "nt_lte": _rc_nt_lte,
    "nt_order": _rc_nt_order,
    "nt_order_coprime": _rc_nt_order_coprime,
    "nt_order_minimal": _rc_nt_order_minimal,
    "nt_order_index": _rc_nt_order_index,
    "nt_order_cycle": _rc_nt_order_cycle,
    "nt_power_select": _rc_nt_power_select,
    "nt_fermat": _rc_nt_fermat,
    "nt_euler": _rc_nt_euler,
    "nt_wilson": _rc_nt_wilson,
    "nt_exponent_reduce": _rc_nt_exponent_reduce,
    "nt_modulus_select": _rc_nt_modulus_select,
    "nt_qr": _rc_nt_qr,
    "nt_divisor_function": _rc_nt_divisor_function,
})


# -- band-D stage 51 (CRT / descent / Vieta / Pell / assembly) recompute -----
def _tau(k):
    v = 1
    for e in _factorize(k).values():
        v *= e + 1
    return v


def _sigma(k):
    v = 1
    for p, e in _factorize(k).items():
        v *= (p ** (e + 1) - 1) // (p - 1)
    return v


def _rc_nt_crt(d):
    sol = _crt(d["a1"], d["m1"], d["a2"], d["m2"])
    return "none" if sol is None else str(sol)


def _euclid_steps(a, b):
    n, x, y = 0, a, b
    while y != 0:
        x, y = y, x % y
        n += 1
    return n, x


def _rc_nt_descent_euclid(d):
    return str(_euclid_steps(d["a"], d["b"])[1])


def _rc_nt_descent_halving(d):
    n, c = d["n"], 0
    while n > 1:
        n //= 2
        c += 1
    return str(c)


def _rc_nt_descent_steps(d):
    return str(_euclid_steps(d["a"], d["b"])[0])


def _rc_nt_descent_valuation(d):
    return str(_vp(d["n"], d["p"]))


def _rc_nt_descent_lex(d):
    return f"{_euclid_steps(d['a'], d['b'])[1]},0"


def _rc_nt_vieta_root(d):
    return str(d["S"] - d["r1"])


def _rc_nt_vieta_integral(d):
    S, P = d["S"], d["P"]
    disc = S * S - 4 * P
    if disc < 0:
        return "none"
    r = _isqrt(disc)
    if r * r != disc or (S + r) % 2 != 0:
        return "none"
    return f"{(S - r) // 2},{(S + r) // 2}"


def _rc_nt_mult_merge(d):
    m, n, which = d["m"], d["n"], d["which"]
    if math.gcd(m, n) != 1:
        raise _BCRefute("mult merge needs coprime m,n")
    fn = _tau if which == "tau" else _sigma
    return str(fn(m * n))


def _rc_nt_pell_step(d):
    D, x, y = d["D"], d["x"], d["y"]
    if x * x - D * y * y != 1:
        raise _BCRefute("given (x,y) is not a Pell solution")
    x1, y1 = _pell_step(D, x, y)
    return f"{x1};{y1}"


def _rc_nt_pell_gate(d):
    D = d["D"]
    r = _isqrt(D)
    if r * r == D:
        return "undefined"
    x0, y0 = _pell_fundamental(D)
    return f"{x0};{y0}"


def _rc_nt_pell_seed(d):
    x0, y0 = _pell_fundamental(d["D"])
    return f"{x0};{y0}"


def _rc_nt_pell_recur(d):
    D, x0, y0, x1, y1 = d["D"], d["x0"], d["y0"], d["x1"], d["y1"]
    if x1 * x1 - D * y1 * y1 != 1:
        raise _BCRefute("current (x1,y1) is not a Pell solution")
    return f"{x0 * x1 + D * y0 * y1};{x0 * y1 + y0 * x1}"


def _rc_nt_pell_ledger(d):
    D, x0, y0 = d["D"], d["x0"], d["y0"]
    x1, y1 = _pell_step(D, x0, y0)
    return f"{x1};{y1}"


def _rc_nt_crt_tau(d):
    sol = _crt(d["a1"], d["m1"], d["a2"], d["m2"])
    if sol is None or sol == 0:
        raise _BCRefute("assembly requires a positive CRT solution")
    return str(_tau(sol))


_BC_RECOMPUTE.update({
    "nt_crt": _rc_nt_crt,
    "nt_descent_euclid": _rc_nt_descent_euclid,
    "nt_descent_halving": _rc_nt_descent_halving,
    "nt_descent_steps": _rc_nt_descent_steps,
    "nt_descent_valuation": _rc_nt_descent_valuation,
    "nt_descent_lex": _rc_nt_descent_lex,
    "nt_vieta_root": _rc_nt_vieta_root,
    "nt_vieta_integral": _rc_nt_vieta_integral,
    "nt_mult_merge": _rc_nt_mult_merge,
    "nt_pell_step": _rc_nt_pell_step,
    "nt_pell_gate": _rc_nt_pell_gate,
    "nt_pell_seed": _rc_nt_pell_seed,
    "nt_pell_recur": _rc_nt_pell_recur,
    "nt_pell_ledger": _rc_nt_pell_ledger,
    "nt_crt_tau": _rc_nt_crt_tau,
})


# -- band-D stage 52 (analysis) recompute ----------------------------------
def _rc_an_minimal_witness(d):
    c, s, e_den = d["c"], d["s"], d["e_den"]
    N = c * e_den - s + 1
    if not (Fraction(c, N + s) < Fraction(1, e_den)):
        raise _BCRefute("witness N does not satisfy the bound")
    if Fraction(c, N - 1 + s) < Fraction(1, e_den):
        raise _BCRefute("witness N is not minimal (N-1 also works)")
    return str(N)


def _rc_an_monotone_limit(d):
    return ff(Fraction(d["p"], d["r"]))


def _rc_epsilon_delta_linear(d):
    m, eps = d["m"], d["eps"]
    if m == 0:
        return "any"
    return ff(Fraction(eps, abs(m)))


def _rc_continuity_classification(d):
    lL, lR, fc = d["lL"], d["lR"], d["fc"]
    if lL != lR:
        return "jump"
    return "continuous" if lL == fc else "removable"


def _rc_sup_inf_attainment(d):
    ask_sup = d["ask_sup"]
    val = d["hi"] if ask_sup else d["lo"]
    closed = d["right_closed"] if ask_sup else d["left_closed"]
    return f"{val},{'attained' if closed else 'approached'}"


def _rc_series_ratio_test(d):
    p, r = d["p"], d["r"]
    if math.gcd(p, r) != 1:
        raise _BCRefute("ratio p/r not in lowest terms")
    return ff(Fraction(p, r))


def _rc_geometric_infinite_sum(d):
    a, p, r = d["a"], d["p"], d["r"]
    if p >= r:
        return "diverges"
    return ff(Fraction(a * r, r - p))


def _rc_finite_geometric_sum(d):
    a, rd, k = d["a"], d["rd"], d["k"]
    return ff(sum((a * Fraction(1, rd ** i) for i in range(k)), Fraction(0)))


def _rc_p_series_threshold(d):
    # Recomputes both the verdict and its witness from the exponent, so a
    # generator that derived the wrong margin fails certification rather than
    # certifying its own arithmetic.
    margin = Fraction(d["pn"], d["pd"]) - 1
    verdict = "converges" if d["pn"] > d["pd"] else "diverges"
    return f"{verdict},p−1={ff(margin)}"


def _rc_comparison_test(d):
    s, below = d["s"], d["below"]
    b_conv = s >= 2
    if below:
        return "converges" if b_conv else "inconclusive"
    return "diverges" if not b_conv else "inconclusive"


_BC_RECOMPUTE.update({
    "an_minimal_witness": _rc_an_minimal_witness,
    "an_monotone_limit": _rc_an_monotone_limit,
    "epsilon_delta_linear": _rc_epsilon_delta_linear,
    "continuity_classification": _rc_continuity_classification,
    "sup_inf_attainment": _rc_sup_inf_attainment,
    "series_ratio_test": _rc_series_ratio_test,
    "geometric_infinite_sum": _rc_geometric_infinite_sum,
    "finite_geometric_sum": _rc_finite_geometric_sum,
    "p_series_threshold": _rc_p_series_threshold,
    "comparison_test": _rc_comparison_test,
})


# -- band-D stage 53 (probability/statistics) recompute --------------------
def _rc_bayes_odds(d):
    ac, bd = d["a"] * d["c"], d["b"] * d["d"]
    g = math.gcd(ac, bd)
    return f"{ac // g}:{bd // g}"


def _rc_independence_disjoint(d):
    O, A, B, I = d["O"], d["A"], d["B"], d["I"]
    if I == 0:
        return "disjoint"
    return "independent" if I * O == A * B else "dependent"


def _rc_variance_population(d):
    # Independent recompute by the pairwise identity
    # n²·Var = Σ_{i<j}(xᵢ−xⱼ)², which shares no intermediate with the
    # generator's n·Σx² − (Σx)² route. Exact for every sample, so the former
    # "mean is not integral" refute (a guard on a draw constraint the generator
    # no longer imposes, NOT a mathematical precondition) is gone.
    vals = d["vals"]
    n = len(vals)
    if n < 2:
        raise _BCRefute("population variance needs at least two observations")
    scaled = sum((a - b) ** 2 for i, a in enumerate(vals) for b in vals[i + 1:])
    return ff(Fraction(scaled, n * n))


def _rc_binomial_pmf(d):
    n, pn, pd, k = d["n"], d["pn"], d["pd"], d["k"]
    if not (0 <= k <= n):
        return "0"
    q = pd - pn
    num = math.comb(n, k) * pn ** k * q ** (n - k)
    return ff(Fraction(num, pd ** n))


def _rc_sample_mean_interval(d):
    vals = d["vals"]
    return ff(Fraction(sum(vals), len(vals)))


def _rc_clt_standardization(d):
    n, mu, s2, S = d["n"], d["mu"], d["s2"], d["S"]
    ns2 = n * s2
    R = _isqrt(ns2)
    if R * R != ns2:
        raise _BCRefute("nσ² is not a perfect square")
    return ff(Fraction(S - n * mu, R))


_BC_RECOMPUTE.update({
    "bayes_odds": _rc_bayes_odds,
    "independence_disjoint": _rc_independence_disjoint,
    "variance_population": _rc_variance_population,
    "binomial_pmf": _rc_binomial_pmf,
    "sample_mean_interval": _rc_sample_mean_interval,
    "clt_standardization": _rc_clt_standardization,
})


# -- band-D stage 54 (linear algebra) recompute ----------------------------
def _rc_la_rank_nullity(d):
    # A is now a full n×n matrix (3×3 since the 2026-07-25 widening off the
    # near-binary 2×2 rank∈{1,2} space). sympy's rank is a genuinely
    # independent recompute from the generator's hand-rolled cofactor/
    # proportional-row construction.
    rows = d["A"]
    n = len(rows)
    rank = sympy.Matrix(rows).rank()
    return f"{rank},{n - rank}"


def _rc_la_eigen_triangular(d):
    a, c, dd = d["a"], d["c"], d["d"]
    if a != dd:
        lo, hi = sorted((a, dd))
        return f"{lo},{hi}"
    return f"{a},{a}" if c == 0 else f"{a},{a}:blocked"


def _rc_la_eigen_full(d):
    a, b, c, dd = d["A"]
    tr = a + dd
    det = a * dd - b * c
    disc = tr * tr - 4 * det
    rt = _isqrt(disc) if disc >= 0 else -1
    if rt < 0 or rt * rt != disc:
        raise _BCRefute("characteristic discriminant is not a perfect square")
    lo, hi = (tr - rt) // 2, (tr + rt) // 2
    # U+2212, matching the trace that derives it (2026-07-25: the ASCII "-"
    # here was the reason 54.2.1 taught one minus glyph and graded another).
    return f"{ff(lo)},{ff(hi)}"


def _rc_la_eigenbasis_size(d):
    # A is now a full 3×3 upper-triangular matrix (2026-07-25 widening off the
    # near-binary 2×2 size∈{1,2} space). Total geometric multiplicity, summed
    # over DISTINCT eigenvalues, via sympy -- independent of the generator's
    # hand-picked Jordan-block construction.
    rows = d["A"]
    a_mat = sympy.Matrix(rows)
    n = a_mat.shape[0]
    total = 0
    for lam in a_mat.eigenvals().keys():
        total += n - (a_mat - lam * sympy.eye(n)).rank()
    return str(total)


def _rc_la_pdp_reconstruct(d):
    k, d1, d2 = d["k"], d["d1"], d["d2"]
    return f"{d1},{ff(k * (d2 - d1))},0,{d2}"


def _rc_la_repeated_eigen(d):
    # 2026-07-25: the payload now carries the whole 3×3 (the stage moved off
    # the give-away 2×2 [[L,c],[0,L]] shape). sympy decides diagonalizability
    # from the matrix itself -- fully independent of the generator's
    # minor-vanishing construction.
    a_mat = sympy.Matrix(d["A"])
    n = a_mat.shape[0]
    total = sum(n - (a_mat - lam * sympy.eye(n)).rank()
                for lam in a_mat.eigenvals())
    return "diagonalizable" if total == n else "defective"


def _rc_la_jordan_power(d):
    # Independent recompute: repeated 2×2 multiplication of [[L,b],[0,L]],
    # not the k·b·L^(k−1) closed form the generator uses.
    L, k, b = d["L"], d["k"], d.get("b", 1)
    acc = [[1, 0], [0, 1]]
    for _ in range(k):
        acc = [[acc[0][0] * L, acc[0][0] * b + acc[0][1] * L],
               [acc[1][0] * L, acc[1][0] * b + acc[1][1] * L]]
    return f"{acc[0][0]};{acc[0][1]}"


def _rc_la_projection(d):
    u0, u1 = d["u"]
    v0, v1 = d["v"]
    uu = u0 * u0 + u1 * u1
    if uu == 0:
        raise _BCRefute("projection base vector is zero")
    coeff = Fraction(v0 * u0 + v1 * u1, uu)
    return f"{ff(coeff * u0)},{ff(coeff * u1)}"


def _rc_la_definiteness(d):
    a, b, c = d["a"], d["b"], d["c"]
    det = a * c - b * b
    if det < 0:
        return "indefinite"
    if det == 0:
        return "semidefinite"
    return "positive_definite" if a > 0 else "negative_definite"


def _rc_la_change_basis(d):
    b00, b01, b10, b11 = d["B"]
    c0, c1 = d["c"]
    return f"{ff(b00 * c0 + b01 * c1)},{ff(b10 * c0 + b11 * c1)}"


def _rc_la_lu_forward(d):
    l10, b0, b1 = d["l10"], d["b0"], d["b1"]
    return f"{ff(b0)},{ff(b1 - l10 * b0)}"


_BC_RECOMPUTE.update({
    "la_rank_nullity": _rc_la_rank_nullity,
    "la_eigen_triangular": _rc_la_eigen_triangular,
    "la_eigen_full": _rc_la_eigen_full,
    "la_eigenbasis_size": _rc_la_eigenbasis_size,
    "la_pdp_reconstruct": _rc_la_pdp_reconstruct,
    "la_repeated_eigen": _rc_la_repeated_eigen,
    "la_jordan_power": _rc_la_jordan_power,
    "la_projection": _rc_la_projection,
    "la_definiteness": _rc_la_definiteness,
    "la_change_basis": _rc_la_change_basis,
    "la_lu_forward": _rc_la_lu_forward,
})


# -- band-D stage 55 (algorithms) recompute --------------------------------
def _rc_alg_recurrence_triangular(d):
    n = d["n"]
    return str(n * (n + 1) // 2)


def _rc_alg_bfs_reachability(d):
    n, edges = d["n"], d["edges"]
    adj = {u: set() for u in range(n)}
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    seen, frontier = {0}, [0]
    while frontier:
        frontier = [w for x in frontier for w in adj[x] if w not in seen]
        seen |= set(frontier)
    return str(len(seen))


def _rc_alg_topological_order(d):
    n, edges = d["n"], d["edges"]
    indeg = {x: 0 for x in range(n)}
    adj = {x: [] for x in range(n)}
    for u, v in edges:
        adj[u].append(v)
        indeg[v] += 1
    avail = sorted(x for x in range(n) if indeg[x] == 0)
    order = []
    while avail:
        x = avail.pop(0)
        order.append(x)
        for w in adj[x]:
            indeg[w] -= 1
            if indeg[w] == 0:
                avail.append(w)
        avail = sorted(avail)
    if len(order) != n:
        return "cycle"
    return ",".join(str(x) for x in order)


def _rc_alg_shortest_path(d):
    w1, w2, w3, w4, w5 = d["w"]
    d2 = w2
    d1 = min(w1, d2 + w3)
    return str(min(d1 + w4, d2 + w5))


def _rc_alg_dp_steps(d):
    n = d["n"]
    ways = [1, 1]
    while len(ways) <= n:
        ways.append(ways[-1] + ways[-2])
    return str(ways[n])


def _rc_alg_dp_coin_change(d):
    coins, T = d["coins"], d["T"]
    dp = [1] + [0] * T
    for c in coins:
        for s in range(c, T + 1):
            dp[s] += dp[s - c]
    return str(dp[T])


def _rc_alg_dp_grid_paths(d):
    R, C, br, bc = d["R"], d["C"], d["br"], d["bc"]
    grid = [[0] * C for _ in range(R)]
    for i in range(R):
        for j in range(C):
            if (i, j) == (br, bc):
                grid[i][j] = 0
            elif i == 0 and j == 0:
                grid[i][j] = 1
            else:
                grid[i][j] = (grid[i - 1][j] if i else 0) + (grid[i][j - 1] if j else 0)
    return str(grid[R - 1][C - 1])


def _rc_alg_dp_knapsack(d):
    items, cap = d["items"], d["cap"]
    dp = [0] * (cap + 1)
    for w, v in items:
        for s in range(w, cap + 1):
            dp[s] = max(dp[s], dp[s - w] + v)
    return str(dp[cap])


def _rc_alg_dp_lcs(d):
    s, t = d["s"], d["t"]
    m, k = len(s), len(t)
    dp = [[0] * (k + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, k + 1):
            dp[i][j] = dp[i - 1][j - 1] + 1 if s[i - 1] == t[j - 1] else max(dp[i - 1][j], dp[i][j - 1])
    return str(dp[m][k])


def _rc_alg_dfa_run(d):
    flip, accept_state, w = d["flip"], d["accept_state"], d["w"]
    state = 0
    for ch in w:
        if ch == "a" or flip:
            state = 1 - state
    return f"q{state}:{'accepted' if state == accept_state else 'rejected'}"


_BC_RECOMPUTE.update({
    "alg_recurrence_triangular": _rc_alg_recurrence_triangular,
    "alg_bfs_reachability": _rc_alg_bfs_reachability,
    "alg_topological_order": _rc_alg_topological_order,
    "alg_shortest_path": _rc_alg_shortest_path,
    "alg_dp_steps": _rc_alg_dp_steps,
    "alg_dp_coin_change": _rc_alg_dp_coin_change,
    "alg_dp_grid_paths": _rc_alg_dp_grid_paths,
    "alg_dp_knapsack": _rc_alg_dp_knapsack,
    "alg_dp_lcs": _rc_alg_dp_lcs,
    "alg_dfa_run": _rc_alg_dfa_run,
})


# -- band-D stage 56 (abstract algebra) recompute --------------------------
def _rc_aa_orbit_stabilizer(d):
    n, m, k, p = d["n"], d["m"], d["k"], d["p"]
    orbit = {(p + g * k) % m for g in range(n)}
    return str(len(orbit))


def _rc_aa_sylow_admissible(d):
    p, m = d["p"], d["m"]
    adm = [x for x in range(1, m + 1) if m % x == 0 and x % p == 1 % p]
    return ",".join(str(x) for x in adm)


def _rc_aa_quotient_group(d):
    n, h = d["n"], d["h"]
    hsize = n // math.gcd(h, n)
    return str(n // hsize)


def _rc_aa_quotient_ring(d):
    return str((d["a"] * d["b"]) % d["d"])


def _rc_aa_field_extension(d):
    p, a1, a0, b1, b0 = d["p"], d["a1"], d["a0"], d["b1"], d["b0"]
    c1 = (a1 * b0 + a0 * b1) % p
    c0 = (a0 * b0 - a1 * b1) % p
    return f"{c1},{c0}"


def _rc_aa_irreducibility(d):
    p, c = d["p"], d["c"]
    roots = [r for r in range(p) if (r * r + c) % p == 0]
    return ",".join(str(r) for r in roots) if roots else "irreducible"


_BC_RECOMPUTE.update({
    "aa_orbit_stabilizer": _rc_aa_orbit_stabilizer,
    "aa_sylow_admissible": _rc_aa_sylow_admissible,
    "aa_quotient_group": _rc_aa_quotient_group,
    "aa_quotient_ring": _rc_aa_quotient_ring,
    "aa_field_extension": _rc_aa_field_extension,
    "aa_irreducibility": _rc_aa_irreducibility,
})


def _bc_check(status, message, details=()):
    fn = {"verified": verified_check, "refuted": refuted_check, "unknown": unknown_check}[status]
    return OracleCertification(
        checks=(fn(id="rounded_closure", backend=_BC_BACKEND, kind="rounded_closure_bandc",
                   message=message, details=tuple(details)),),
        achieved_level=CertificationLevel.C2_PROOF_LEAF if status == "verified" else None,
    )


def _certify_bandc(problem: Problem) -> OracleCertification | None:
    cert_payload = getattr(problem, "cert_payload", None)
    if not cert_payload:
        return None
    data = _decode_payload(cert_payload)
    if not isinstance(data, dict):
        return None
    family = data.get("family")
    recompute = _BC_RECOMPUTE.get(family)
    if recompute is None:
        return None
    if str(data.get("substage")) != str(problem.stage):
        return _bc_check("refuted", f"stage binding mismatch payload={data.get('substage')!r} problem={problem.stage!r}")
    try:
        expected = recompute(data)
    except _BCRefute as exc:
        return _bc_check("refuted", f"{family} payload failed exact recompute: {exc}")
    except Exception as exc:  # noqa: BLE001 - malformed payload becomes refuted
        return _bc_check("refuted", f"{family} recompute error: {exc}")
    if str(problem.answer) != expected:
        return _bc_check("refuted", f"answer {problem.answer!r} does not match recomputed {expected!r}",
                         details=(f"family={family}", f"expected={expected}"))
    return _bc_check("verified", f"rounded_closure {family} recomputed exactly",
                     details=(f"family={family}", f"expected={expected}"))
