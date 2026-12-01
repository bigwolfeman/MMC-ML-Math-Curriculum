"""verified_goal ops for stages 78 (information/learning lite), 79
(modeling/dimensional) and 80 (measure/probability bridge).

Recompute specs: PLAN §3.8/§3.9/§3.10. Dyadic exactness rule (78): log2 is
evaluated only on exact powers of two, where it is an integer; non-dyadic MI
terms are certified as symbolic (coefficient, ratio) pairs rather than
floating values. Dimensions travel as integer exponent 4-vectors (M, L, T,
Theta). Integrals are exact polynomial antiderivatives (degree <= 2 density
families), so nonnegativity on the support is decidable at endpoints + vertex.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Any

from olympiad_data.certification.oracles._ops_util import (
    OpFn,
    as_bool,
    as_int,
    flat_rat,
    poly,
    poly_degree,
    poly_eval,
    poly_integrate,
    rat,
    rat_list,
    rat_or_int,
    require,
)

_MAX_LIKELIHOOD_N = 30
_DIM_AXES = 4


def _is_power_of_two(value: int) -> bool:
    return value >= 1 and value & (value - 1) == 0


def _dyadic_log2(value: Fraction, label: str) -> int:
    """Exact log2 of a positive rational that is a power of two."""

    require(value > 0, f"{label} must be positive for log2")
    if not (_is_power_of_two(value.numerator) and _is_power_of_two(value.denominator)):
        raise ValueError(f"{label} = {value} is not a power of two; log2 is not exact")
    return value.numerator.bit_length() - value.denominator.bit_length()


def _distribution(value: Any, label: str, *, dyadic: bool = False) -> list[Fraction]:
    probs = rat_list(value, label)
    require(bool(probs), f"{label} must be nonempty")
    require(all(p >= 0 for p in probs), f"{label} entries must be nonnegative")
    require(sum(probs) == 1, f"{label} sums to {sum(probs)}, not 1")
    if dyadic:
        for index, p in enumerate(probs):
            if p != 0:
                _dyadic_log2(p, f"{label}[{index}]")
    return probs


# ---------------------------------------------------------------------------
# Stage 78 — information theory and statistical learning lite
# ---------------------------------------------------------------------------


def _entropy_dyadic(check: dict[str, Any]) -> None:
    """H(p) = -sum p*log2(p), exact because every nonzero p is 2^-k."""

    probs = _distribution(check.get("probs"), "probs", dyadic=True)
    entropy = rat(check.get("H"), "H")
    actual = sum(
        (-p * _dyadic_log2(p, "p") for p in probs if p != 0),
        Fraction(0),
    )
    require(entropy == actual, f"H = {entropy} != recomputed {actual}")


def _cross_entropy_dyadic(check: dict[str, Any]) -> None:
    """H(p, q) = -sum p*log2(q) with dyadic q; support(p) must be inside
    support(q) for finiteness."""

    p = _distribution(check.get("p"), "p")
    q = _distribution(check.get("q"), "q", dyadic=True)
    require(len(p) == len(q), "p and q must have equal length")
    total = Fraction(0)
    for index, (pi, qi) in enumerate(zip(p, q)):
        if pi == 0:
            continue
        require(qi != 0, f"support gate: p[{index}] > 0 but q[{index}] = 0 (infinite)")
        total += -pi * _dyadic_log2(qi, f"q[{index}]")
    declared = rat(check.get("H_pq"), "H_pq")
    require(declared == total, f"H(p,q) = {declared} != recomputed {total}")


def _kl_support_gate(check: dict[str, Any]) -> None:
    """KL(p || q) finite iff support(p) is contained in support(q)."""

    p = _distribution(check.get("p"), "p")
    q = _distribution(check.get("q"), "q")
    require(len(p) == len(q), "p and q must have equal length")
    finite = all(qi != 0 for pi, qi in zip(p, q) if pi != 0)
    require(
        as_bool(check.get("finite"), "finite") is finite,
        f"KL finiteness is {finite}",
    )


def _mi_table_dyadic(check: dict[str, Any]) -> None:
    """MI decomposition: marginals recomputed; zero cells listed; dyadic
    log-ratio terms summed exactly; non-dyadic terms matched symbolically as
    (coefficient, ratio) pairs — no floating value ever enters."""

    joint_raw = check.get("joint")
    if not isinstance(joint_raw, list) or not joint_raw:
        raise ValueError("joint must be a nonempty list of rows")
    joint = [rat_list(row, f"joint[{index}]") for index, row in enumerate(joint_raw)]
    cols = len(joint[0])
    require(all(len(row) == cols for row in joint), "joint rows must have equal length")
    require(all(cell >= 0 for row in joint for cell in row), "joint entries must be nonnegative")
    require(sum(cell for row in joint for cell in row) == 1, "joint must sum to 1")
    row_marg = rat_list(check.get("row_marg"), "row_marg")
    col_marg = rat_list(check.get("col_marg"), "col_marg")
    require(len(row_marg) == len(joint) and len(col_marg) == cols, "marginal shapes mismatch")
    for i, row in enumerate(joint):
        require(row_marg[i] == sum(row), f"row_marg[{i}] != recomputed {sum(row)}")
    for j in range(cols):
        actual = sum(row[j] for row in joint)
        require(col_marg[j] == actual, f"col_marg[{j}] != recomputed {actual}")
    dyadic_part = Fraction(0)
    symbolic: list[tuple[Fraction, Fraction]] = []
    zero_cells: list[list[int]] = []
    for i, row in enumerate(joint):
        for j, cell in enumerate(row):
            if cell == 0:
                zero_cells.append([i, j])
                continue
            ratio = cell / (row_marg[i] * col_marg[j])
            if _is_power_of_two(ratio.numerator) and _is_power_of_two(ratio.denominator):
                dyadic_part += cell * _dyadic_log2(ratio, "ratio")
            else:
                symbolic.append((cell, ratio))
    require(
        rat(check.get("dyadic_part"), "dyadic_part") == dyadic_part,
        f"dyadic MI part != recomputed {dyadic_part}",
    )
    declared_terms_raw = check.get("symbolic_terms", [])
    if not isinstance(declared_terms_raw, list):
        raise ValueError("symbolic_terms must be a list")
    declared_terms = []
    for index, term in enumerate(declared_terms_raw):
        if not isinstance(term, list) or len(term) != 2:
            raise ValueError(f"symbolic_terms[{index}] must be [coef, ratio]")
        declared_terms.append(
            (rat(term[0], "term coef"), rat(term[1], "term ratio"))
        )
    require(
        sorted(declared_terms) == sorted(symbolic),
        f"non-dyadic MI terms mismatch: recomputed {sorted(symbolic)}",
    )
    require(
        check.get("omitted_cells", []) == zero_cells,
        f"omitted zero cells must be exactly {zero_cells}",
    )


def _likelihood_compare(check: dict[str, Any]) -> None:
    """Binomial-kernel likelihood theta^k (1-theta)^(n-k) over a finite
    candidate set; the argmax must be the unique maximiser."""

    k = as_int(check.get("k"), "k")
    n = as_int(check.get("n"), "n")
    require(0 <= k <= n <= _MAX_LIKELIHOOD_N, f"need 0 <= k <= n <= {_MAX_LIKELIHOOD_N}")
    candidates = rat_list(check.get("candidates"), "candidates")
    require(bool(candidates), "candidates must be nonempty")
    require(all(0 <= theta <= 1 for theta in candidates), "candidates must lie in [0, 1]")
    likelihoods = rat_list(check.get("likelihoods"), "likelihoods")
    require(len(likelihoods) == len(candidates), "likelihoods must match candidates")
    for index, theta in enumerate(candidates):
        actual = theta**k * (1 - theta) ** (n - k)
        require(
            likelihoods[index] == actual,
            f"likelihood[{index}] = {likelihoods[index]} != recomputed {actual}",
        )
    argmax = as_int(check.get("argmax"), "argmax")
    require(0 <= argmax < len(candidates), "argmax out of range")
    best = likelihoods[argmax]
    for index, value in enumerate(likelihoods):
        if index != argmax:
            require(value < best, f"argmax is not unique: likelihood[{index}] = {value} >= {best}")


def _bias_variance_mse(check: dict[str, Any]) -> None:
    """E[T], bias, variance and MSE recomputed exactly (PLAN §2/78.4)."""

    theta = flat_rat(check, "theta")
    support = rat_list(check.get("support"), "support")
    probs = _distribution(check.get("probs"), "probs")
    require(len(support) == len(probs), "support and probs must match")
    mean = sum((p * x for p, x in zip(probs, support)), Fraction(0))
    second = sum((p * x * x for p, x in zip(probs, support)), Fraction(0))
    require(rat(check.get("mean"), "mean") == mean, f"mean != recomputed {mean}")
    bias = mean - theta
    require(rat(check.get("bias"), "bias") == bias, f"bias != recomputed {bias}")
    variance = second - mean * mean
    require(rat(check.get("var"), "var") == variance, f"var != recomputed {variance}")
    require(
        rat(check.get("mse"), "mse") == variance + bias * bias,
        f"mse != var + bias^2 = {variance + bias * bias}",
    )


def _regularized_risk_argmin(check: dict[str, Any]) -> None:
    """objective_i = loss_i + lambda * norm2_i over a finite model set; the
    argmin must be the unique minimiser."""

    lam = rat(check.get("lam"), "lam")
    require(lam >= 0, "lambda must be nonnegative")
    models_raw = check.get("models")
    if not isinstance(models_raw, list) or not models_raw:
        raise ValueError("models must be a nonempty list")
    objectives = rat_list(check.get("objectives"), "objectives")
    require(len(objectives) == len(models_raw), "objectives must match models")
    for index, model in enumerate(models_raw):
        if not isinstance(model, dict):
            raise ValueError(f"models[{index}] must be an object")
        loss = rat(model.get("loss"), f"models[{index}].loss")
        norm2 = rat(model.get("norm2"), f"models[{index}].norm2")
        require(norm2 >= 0, "norm2 must be nonnegative")
        actual = loss + lam * norm2
        require(
            objectives[index] == actual,
            f"objectives[{index}] = {objectives[index]} != recomputed {actual}",
        )
    argmin = as_int(check.get("argmin"), "argmin")
    require(0 <= argmin < len(objectives), "argmin out of range")
    best = objectives[argmin]
    for index, value in enumerate(objectives):
        if index != argmin:
            require(value > best, f"argmin is not unique: objectives[{index}] = {value} <= {best}")


def _brier_calibration(check: dict[str, Any]) -> None:
    """Sample Brier score, forecast bins, and the proper-scoring comparison
    e(p) = q(1-p)^2 + (1-q)p^2 — all exact."""

    saw_section = False
    forecasts: list[tuple[Fraction, int]] = []
    if "forecasts" in check:
        forecasts_raw = check.get("forecasts")
        if not isinstance(forecasts_raw, list) or not forecasts_raw:
            raise ValueError("forecasts must be a nonempty list")
        for index, row in enumerate(forecasts_raw):
            if not isinstance(row, list) or len(row) != 2:
                raise ValueError(f"forecasts[{index}] must be [prob, outcome]")
            p = rat(row[0], f"forecasts[{index}].prob")
            require(0 <= p <= 1, "forecast probabilities must lie in [0, 1]")
            outcome = row[1]
            require(outcome in (0, 1), "outcomes must be 0 or 1")
            forecasts.append((p, outcome))
        saw_section = True
    if "sample_brier" in check:
        require(bool(forecasts), "sample_brier needs forecasts")
        actual = sum(((p - y) ** 2 for p, y in forecasts), Fraction(0)) / len(forecasts)
        require(
            rat(check.get("sample_brier"), "sample_brier") == actual,
            f"sample Brier != recomputed {actual}",
        )
    if "bins" in check:
        require(bool(forecasts), "bins need forecasts")
        bins_raw = check.get("bins")
        if not isinstance(bins_raw, list) or not bins_raw:
            raise ValueError("bins must be a nonempty list")
        seen: set[Fraction] = set()
        for index, bin_row in enumerate(bins_raw):
            if not isinstance(bin_row, dict):
                raise ValueError(f"bins[{index}] must be an object")
            p = rat(bin_row.get("p"), f"bins[{index}].p")
            require(p not in seen, "duplicate forecast bin")
            seen.add(p)
            members = [(fp, y) for fp, y in forecasts if fp == p]
            require(
                as_int(bin_row.get("count"), "count") == len(members),
                f"bins[{index}] count != recomputed {len(members)}",
            )
            positives = sum(y for _, y in members)
            require(
                as_int(bin_row.get("positives"), "positives") == positives,
                f"bins[{index}] positives != recomputed {positives}",
            )
        require(len(forecasts) == sum(1 for fp, _ in forecasts if fp in seen), "bins must cover every forecast")
    if "expected_compare" in check:
        compare = check.get("expected_compare")
        if not isinstance(compare, dict):
            raise ValueError("expected_compare must be an object")
        q = rat(compare.get("q"), "q")
        require(0 <= q <= 1, "true probability q must lie in [0, 1]")
        expected = lambda p: q * (1 - p) ** 2 + (1 - q) * p**2  # noqa: E731
        for tag in ("1", "2"):
            p_val = rat(compare.get(f"p{tag}"), f"p{tag}")
            e_val = rat(compare.get(f"e{tag}"), f"e{tag}")
            require(
                e_val == expected(p_val),
                f"e{tag} != expected Brier {expected(p_val)}",
            )
        saw_section = True
    require(saw_section, "brier_calibration needs forecasts and/or expected_compare")


# --- VC dimension over a drawn hypothesis class ------------------------------
#
# class -> (ambient dimension of a point, VC dimension of the class).
#
# threshold {x >= t}: one point is shattered (t below it labels 1, t above it
#   labels 0) and no two are, so VC = 1.
# interval {a <= x <= b}: two points are shattered, and 1,0,1 on three sorted
#   points is unrealizable, so VC = 2.
# halfplane {u*x + v*y >= w}: three points in general position are shattered,
#   and Radon's theorem blocks every 4-point set, so VC = 3.
_VC_CLASSES: dict[str, tuple[int, int]] = {
    "threshold": (1, 1),
    "interval": (1, 2),
    "halfplane": (2, 3),
}
_VC_WITNESS_ARITY = {"threshold": 1, "interval": 2, "halfplane": 3}


def _vc_point(value: Any, label: str, dimension: int) -> tuple[Fraction, ...]:
    if dimension == 1:
        return (rat(value, label),)
    if not isinstance(value, list) or len(value) != dimension:
        raise ValueError(f"{label} must be {dimension} coordinates, got {value!r}")
    return tuple(rat(part, f"{label}[{axis}]") for axis, part in enumerate(value))


def _vc_membership(kind: str, witness: list[Fraction], point: tuple[Fraction, ...]) -> int:
    """Replay the class's membership predicate on one witness and one point."""

    if kind == "threshold":
        return 1 if point[0] >= witness[0] else 0
    if kind == "interval":
        require(witness[0] <= witness[1], "interval witness needs a <= b")
        return 1 if witness[0] <= point[0] <= witness[1] else 0
    u, v, w = witness
    require((u, v) != (Fraction(0), Fraction(0)), "half-plane normal must be nonzero")
    return 1 if u * point[0] + v * point[1] >= w else 0


def _vc_realizable_1d(kind: str, count: int) -> set[tuple[int, ...]]:
    """EVERY labeling the 1-D class can realize on ``count`` sorted points.

    Exhaustive by structure, not by search: ``{x >= t}`` cuts the sorted points
    into a suffix, and ``[a, b]`` cuts out a contiguous run (possibly empty).
    Enumerating suffixes / runs therefore enumerates the full restriction of
    the class to the point set, so a pattern absent from this set is
    unrealizable — for these points and, since the argument only used the
    ordering, for any others.
    """

    if kind == "threshold":
        return {tuple(1 if j >= i else 0 for j in range(count)) for i in range(count + 1)}
    patterns = {tuple([0] * count)}
    for start in range(count):
        for stop in range(start, count):
            patterns.add(tuple(1 if start <= j <= stop else 0 for j in range(count)))
    return patterns


def _vc_radon_blocks(
    check: dict[str, Any], points: list[tuple[Fraction, ...]], pattern: list[int]
) -> None:
    """Verify a Radon certificate blocking ``pattern`` for the half-plane class.

    ``radon`` splits the point indices into disjoint A (``pos``) and B
    (``neg``) with convex weights whose combinations coincide at a point z. Any
    closed half-plane ``u.p >= w`` containing all of A has ``u.z >= w`` (the
    weights are nonnegative and sum to 1), and one excluding all of B has
    ``u.z < w``. So neither "1 on A, 0 on B" nor its complement is realizable.
    """

    radon = check.get("radon")
    if not isinstance(radon, dict):
        raise ValueError("half-plane upper bound needs a radon certificate")
    sides = []
    for side, weight_key in (("pos", "pos_weights"), ("neg", "neg_weights")):
        indices = radon.get(side)
        if not isinstance(indices, list) or not indices:
            raise ValueError(f"radon.{side} must be a nonempty index list")
        require(
            all(isinstance(i, int) and not isinstance(i, bool) and 0 <= i < len(points)
                for i in indices),
            f"radon.{side} indices out of range",
        )
        require(len(set(indices)) == len(indices), f"radon.{side} repeats an index")
        weights = rat_list(radon.get(weight_key), f"radon.{weight_key}")
        require(len(weights) == len(indices), f"radon.{weight_key} length mismatch")
        require(all(weight >= 0 for weight in weights), f"radon.{weight_key} must be nonnegative")
        require(sum(weights) == 1, f"radon.{weight_key} must sum to 1")
        sides.append((indices, weights))
    (pos, pos_weights), (neg, neg_weights) = sides
    require(not set(pos) & set(neg), "radon sides must be disjoint")
    require(set(pos) | set(neg) == set(range(len(points))), "radon sides must cover every point")
    for axis in range(len(points[0])):
        left = sum((w * points[i][axis] for i, w in zip(pos, pos_weights)), Fraction(0))
        right = sum((w * points[i][axis] for i, w in zip(neg, neg_weights)), Fraction(0))
        require(left == right, f"radon hulls do not meet on axis {axis}: {left} != {right}")
    on_pos = [1 if i in set(pos) else 0 for i in range(len(points))]
    on_neg = [1 - bit for bit in on_pos]
    require(
        pattern in (on_pos, on_neg),
        f"the radon partition blocks {on_pos} and {on_neg}, not {pattern}",
    )


def _vc_class_shatter(check: dict[str, Any]) -> None:
    """VC dimension of a drawn hypothesis class, both halves verified.

    Lower bound: the ``labelings`` witnesses are replayed through the class's
    own membership predicate on ``shatter_points`` and must realize all 2^d
    distinct labelings, giving VC >= d. Upper bound: ``impossible_pattern`` on
    the d+1 ``upper_points`` must be structurally unrealizable — by exhaustive
    enumeration of the class's restriction for the 1-D classes, by a Radon
    certificate for half-planes — giving VC < d+1.

    Neither half is taken on trust and neither is class-agnostic: an earlier
    version of this op accepted only the interval class and hardcoded the
    impossible pattern as ``[1, 0, 1]``, which is exactly why stage 78.8
    answered ``VC=2`` on every draw.
    """

    kind = check.get("class")
    if not isinstance(kind, str) or kind not in _VC_CLASSES:
        raise ValueError(f"unknown hypothesis class {check.get('class')!r}")
    dimension, class_vc = _VC_CLASSES[kind]
    arity = _VC_WITNESS_ARITY[kind]
    shattered = blocked = None
    if "shatter_points" in check:
        raw = check.get("shatter_points")
        if not isinstance(raw, list) or not raw:
            raise ValueError("shatter_points must be a nonempty list")
        points = [_vc_point(p, f"shatter_points[{i}]", dimension) for i, p in enumerate(raw)]
        require(len(set(points)) == len(points), "shatter_points must be distinct")
        if dimension == 1:
            require(
                all(a < b for a, b in zip(points, points[1:])),
                "1-D shatter_points must be strictly increasing",
            )
        width = len(points)
        labelings_raw = check.get("labelings")
        if not isinstance(labelings_raw, list) or len(labelings_raw) != 2**width:
            raise ValueError(f"labelings must list exactly {2**width} label patterns")
        seen_patterns: set[tuple[int, ...]] = set()
        for index, entry in enumerate(labelings_raw):
            if not isinstance(entry, dict):
                raise ValueError(f"labelings[{index}] must be an object")
            labels_raw = entry.get("labels")
            if not isinstance(labels_raw, list) or len(labels_raw) != width:
                raise ValueError(f"labelings[{index}].labels must be {width} bits")
            require(all(bit in (0, 1) for bit in labels_raw), "labels must be bits")
            witness = rat_list(entry.get("witness"), f"labelings[{index}].witness")
            require(len(witness) == arity, f"a {kind} witness has {arity} parameters")
            for point, bit in zip(points, labels_raw):
                actual = _vc_membership(kind, witness, point)
                require(
                    actual == bit,
                    f"labelings[{index}]: witness labels {point} as {actual}, claimed {bit}",
                )
            seen_patterns.add(tuple(labels_raw))
        require(
            len(seen_patterns) == 2**width,
            f"the {2**width} labelings must be pairwise distinct",
        )
        shattered = width
    if "upper_points" in check:
        raw = check.get("upper_points")
        if not isinstance(raw, list) or not raw:
            raise ValueError("upper_points must be a nonempty list")
        points = [_vc_point(p, f"upper_points[{i}]", dimension) for i, p in enumerate(raw)]
        require(len(set(points)) == len(points), "upper_points must be distinct")
        if dimension == 1:
            require(
                all(a < b for a, b in zip(points, points[1:])),
                "1-D upper_points must be strictly increasing",
            )
        pattern = check.get("impossible_pattern")
        if not isinstance(pattern, list) or len(pattern) != len(points):
            raise ValueError("impossible_pattern must carry one bit per upper point")
        require(all(bit in (0, 1) for bit in pattern), "impossible_pattern must be bits")
        require(
            as_bool(check.get("shatterable"), "shatterable") is False,
            "the upper-bound point set is claimed non-shatterable",
        )
        if dimension == 1:
            realizable = _vc_realizable_1d(kind, len(points))
            require(
                tuple(pattern) not in realizable,
                f"{kind} realizes {pattern} on these points, so it is no upper bound",
            )
        else:
            _vc_radon_blocks(check, points, pattern)
        blocked = len(points) - 1
    require(shattered is not None or blocked is not None,
            "vc_class_shatter needs shatter_points and/or upper_points")
    if shattered is not None and blocked is not None:
        # Only the two halves TOGETHER pin a dimension, and they must pin the
        # same one: d shattered points give VC >= d, a blocked (d+1)-set gives
        # VC < d+1. The class table is an independent cross-check on top.
        require(
            shattered == blocked,
            f"lower bound VC>={shattered} and upper bound VC<{blocked + 1} do not pin one value",
        )
        require(
            shattered == class_vc,
            f"VC({kind}) is {class_vc}, the payload proves {shattered}",
        )


# ---------------------------------------------------------------------------
# Stage 79 — modeling and dimensional reasoning
# ---------------------------------------------------------------------------


def _dim_vector(value: Any, label: str) -> list[int]:
    if (
        not isinstance(value, list)
        or len(value) != _DIM_AXES
        or not all(isinstance(part, int) and not isinstance(part, bool) for part in value)
    ):
        raise ValueError(f"{label} must be an integer exponent {_DIM_AXES}-vector")
    return list(value)


def _dim_vector_check(check: dict[str, Any]) -> None:
    """add: valid iff all terms share one dimension vector; mul: result is
    the componentwise exponent sum.

    PLAN §3.9 names the selector field ``op``, but that key is the payload's
    op-dispatch name — the selector therefore travels as ``mode`` here.
    ``mode`` defaults to "add" when ``valid`` is present and "mul" when
    ``result`` is present, so payloads stay terse.
    """

    terms_raw = check.get("terms")
    if not isinstance(terms_raw, list) or not terms_raw:
        raise ValueError("terms must be a nonempty list")
    terms = [_dim_vector(term, f"terms[{index}]") for index, term in enumerate(terms_raw)]
    op_kind = check.get("mode", "add" if "valid" in check else "mul")
    if op_kind == "add":
        valid = all(term == terms[0] for term in terms)
        require(as_bool(check.get("valid"), "valid") is valid, f"additive consistency is {valid}")
        return
    if op_kind == "mul":
        combined = [sum(term[axis] for term in terms) for axis in range(_DIM_AXES)]
        require(
            _dim_vector(check.get("result"), "result") == combined,
            f"dimension product != recomputed {combined}",
        )
        return
    raise ValueError(f"unsupported dim_vector_check mode {op_kind!r}")


def _unit_product(check: dict[str, Any]) -> None:
    factors_raw = check.get("factors")
    if not isinstance(factors_raw, list) or not factors_raw:
        raise ValueError("factors must be a nonempty list")
    factors = [_dim_vector(item, f"factors[{index}]") for index, item in enumerate(factors_raw)]
    combined = [sum(factor[axis] for factor in factors) for axis in range(_DIM_AXES)]
    require(
        _dim_vector(check.get("result"), "result") == combined,
        f"unit product != recomputed {combined}",
    )


def _scale_power_law(check: dict[str, Any]) -> None:
    """Q ~ x^e: scaling x by `factor` scales Q by factor^e, exact."""

    exponent = as_int(check.get("exponent"), "exponent")
    require(-6 <= exponent <= 6, "exponent must be in -6..6")
    factor = rat(check.get("factor"), "factor")
    if exponent < 0:
        require(factor != 0, "negative exponent needs a nonzero factor")
    result = rat(check.get("result"), "result")
    require(result == factor**exponent, f"factor^exponent = {factor**exponent}")


def _balance_eval(check: dict[str, Any]) -> None:
    """Conservation balance dS/dt = in_rate - out_coef * state, exact."""

    in_rate = rat(check.get("in_rate"), "in_rate")
    out_coef = rat(check.get("out_coef"), "out_coef")
    state = rat(check.get("state"), "state")
    net = rat(check.get("net"), "net")
    require(net == in_rate - out_coef * state, f"net != recomputed {in_rate - out_coef * state}")


def _sensitivity_percent(check: dict[str, Any]) -> None:
    """First-order log-sensitivity: result_pct = sum e_i * delta_i."""

    exponents_raw = check.get("exponents")
    if not isinstance(exponents_raw, list) or not exponents_raw:
        raise ValueError("exponents must be a nonempty list")
    exponents = [rat_or_int(item, f"exponents[{index}]") for index, item in enumerate(exponents_raw)]
    deltas = rat_list(check.get("deltas_pct"), "deltas_pct")
    require(len(deltas) == len(exponents), "deltas_pct must match exponents")
    actual = sum((e * d for e, d in zip(exponents, deltas)), Fraction(0))
    require(
        rat(check.get("result_pct"), "result_pct") == actual,
        f"sensitivity != recomputed {actual}",
    )


def _model_fit_inverse_square(check: dict[str, Any]) -> None:
    """I * r^2 = C substitution check on every data point + prediction
    C / r^2 (PLAN §2/79.7 worked example)."""

    data_raw = check.get("data")
    if not isinstance(data_raw, list) or not data_raw:
        raise ValueError("data must be a nonempty list of [r, I] pairs")
    constant = rat_or_int(check.get("C"), "C")
    for index, row in enumerate(data_raw):
        if not isinstance(row, list) or len(row) != 2:
            raise ValueError(f"data[{index}] must be [r, I]")
        radius = rat_or_int(row[0], f"data[{index}].r")
        intensity = rat_or_int(row[1], f"data[{index}].I")
        require(radius != 0, "r must be nonzero")
        require(
            intensity * radius**2 == constant,
            f"data[{index}]: I*r^2 = {intensity * radius**2} != C = {constant}",
        )
    predict_r = rat_or_int(check.get("predict_r"), "predict_r")
    require(predict_r != 0, "predict_r must be nonzero")
    predict = flat_rat(check, "predict")
    require(
        predict == constant / predict_r**2,
        f"prediction != C/r^2 = {constant / predict_r ** 2}",
    )


# ---------------------------------------------------------------------------
# Stage 80 — measure/integration and probability bridge
# ---------------------------------------------------------------------------


def _measure_atoms(value: Any, label: str) -> dict[Any, Fraction]:
    if not isinstance(value, list) or not value:
        raise ValueError(f"{label} must be a nonempty list of [atom, mass] pairs")
    atoms: dict[Any, Fraction] = {}
    for index, row in enumerate(value):
        if not isinstance(row, list) or len(row) != 2:
            raise ValueError(f"{label}[{index}] must be [atom, mass]")
        atom = row[0]
        if isinstance(atom, bool) or not isinstance(atom, (int, str)):
            raise ValueError(f"{label}[{index}] atom id must be an int or string")
        require(atom not in atoms, f"duplicate atom {atom!r}")
        mass = rat(row[1], f"{label}[{index}].mass")
        require(mass >= 0, "atom masses must be nonnegative")
        atoms[atom] = mass
    return atoms


def _atom_subset(value: Any, label: str, atoms: dict[Any, Fraction]) -> set[Any]:
    if not isinstance(value, list):
        raise ValueError(f"{label} must be a list of atom ids")
    subset = set(value)
    require(len(subset) == len(value), f"{label} contains duplicates")
    require(subset <= set(atoms), f"{label} references unknown atoms")
    return subset


def _finite_additivity(check: dict[str, Any]) -> None:
    """mu(A u B), mu(A) + mu(B) and the disjointness flag all recomputed."""

    atoms = _measure_atoms(check.get("atoms"), "atoms")
    set_a = _atom_subset(check.get("A"), "A", atoms)
    set_b = _atom_subset(check.get("B"), "B", atoms)
    disjoint = not (set_a & set_b)
    require(
        as_bool(check.get("disjoint"), "disjoint") is disjoint,
        f"disjointness is {disjoint}",
    )
    mu_union = sum((atoms[a] for a in set_a | set_b), Fraction(0))
    mu_sum = sum((atoms[a] for a in set_a), Fraction(0)) + sum(
        (atoms[a] for a in set_b), Fraction(0)
    )
    require(rat(check.get("mu_union"), "mu_union") == mu_union, f"mu(AuB) != {mu_union}")
    require(rat(check.get("mu_sum"), "mu_sum") == mu_sum, f"mu(A)+mu(B) != {mu_sum}")


def _simple_integral(check: dict[str, Any]) -> None:
    """Integral of a simple function: sum f(a) * mu(a); optional
    normalization bridge P_norm = integral / total mass (80.3)."""

    atoms = _measure_atoms(check.get("atoms_mu"), "atoms_mu")
    f_table_raw = check.get("f_table")
    if not isinstance(f_table_raw, list):
        raise ValueError("f_table must be a list of [atom, value] pairs")
    f_map: dict[Any, Fraction] = {}
    for index, row in enumerate(f_table_raw):
        if not isinstance(row, list) or len(row) != 2:
            raise ValueError(f"f_table[{index}] must be [atom, value]")
        require(row[0] in atoms, f"f_table[{index}] references unknown atom")
        require(row[0] not in f_map, f"duplicate f_table entry for {row[0]!r}")
        f_map[row[0]] = rat(row[1], f"f_table[{index}].value")
    require(set(f_map) == set(atoms), "f_table must cover every atom")
    integral = sum((f_map[a] * atoms[a] for a in atoms), Fraction(0))
    require(rat(check.get("integral"), "integral") == integral, f"integral != {integral}")
    if "total_mass" in check or "P_norm" in check:
        total = sum(atoms.values())
        require(rat(check.get("total_mass"), "total_mass") == total, f"total mass != {total}")
        require(total > 0, "normalization needs positive total mass")
        require(
            rat(check.get("P_norm"), "P_norm") == integral / total,
            f"P_norm != integral/mass = {integral / total}",
        )


def _cdf_survival(check: dict[str, Any]) -> None:
    """F(t) = P(X <= t), P(X > t), P(X >= t) with boundary mass separated."""

    support_raw = check.get("support_probs")
    if not isinstance(support_raw, list) or not support_raw:
        raise ValueError("support_probs must be a nonempty list of [x, p] pairs")
    entries: list[tuple[Fraction, Fraction]] = []
    seen: set[Fraction] = set()
    for index, row in enumerate(support_raw):
        if not isinstance(row, list) or len(row) != 2:
            raise ValueError(f"support_probs[{index}] must be [x, p]")
        x = rat(row[0], f"support_probs[{index}].x")
        p = rat(row[1], f"support_probs[{index}].p")
        require(p >= 0, "probabilities must be nonnegative")
        require(x not in seen, f"duplicate support point {x}")
        seen.add(x)
        entries.append((x, p))
    require(sum(p for _, p in entries) == 1, "support probabilities must sum to 1")
    t = rat(check.get("t"), "t")
    cdf = sum((p for x, p in entries if x <= t), Fraction(0))
    p_gt = sum((p for x, p in entries if x > t), Fraction(0))
    p_ge = sum((p for x, p in entries if x >= t), Fraction(0))
    require(rat(check.get("F_t"), "F_t") == cdf, f"F(t) != recomputed {cdf}")
    require(rat(check.get("P_gt"), "P_gt") == p_gt, f"P(X>t) != recomputed {p_gt}")
    require(rat(check.get("P_ge"), "P_ge") == p_ge, f"P(X>=t) != recomputed {p_ge}")


def _quadratic_nonneg_on(coeffs: list[Fraction], lo: Fraction, hi: Fraction) -> bool:
    """Exact nonnegativity of a degree <= 2 polynomial on [lo, hi]:
    endpoints plus the interior vertex decide it."""

    if poly_eval(coeffs, lo) < 0 or poly_eval(coeffs, hi) < 0:
        return False
    if poly_degree(coeffs) == 2 and coeffs[2] > 0:
        vertex = -coeffs[1] / (2 * coeffs[2])
        if lo < vertex < hi and poly_eval(coeffs, vertex) < 0:
            return False
    return True


def _poly_density_normalize(check: dict[str, Any]) -> None:
    """f = c*g on [lo, hi]: c solves the exact normalization integral (deg g
    <= 2), the probability query is an exact antiderivative difference, and
    nonnegativity on the support is decided at endpoints + vertex
    (PLAN §2/80.5). c_exists=false certifies the integral-zero rejection."""

    g_coeffs = poly(check.get("poly_c_coeffs"), "poly_c_coeffs")
    require(len(g_coeffs) <= 3, "density family is degree <= 2")
    lo = rat_or_int(check.get("lo"), "lo")
    hi = rat_or_int(check.get("hi"), "hi")
    require(lo < hi, "support needs lo < hi")
    mass = poly_integrate(g_coeffs, lo, hi)
    if check.get("c_exists") is False:
        require(mass == 0, f"c_exists=false requires integral 0, got {mass}")
        return
    c = flat_rat(check, "c")
    require(mass != 0, "no c can normalize a zero-mass density")
    require(c * mass == 1, f"c * integral = {c * mass} != 1")
    scaled = [c * coefficient for coefficient in g_coeffs]
    actual_nonneg = _quadratic_nonneg_on(scaled, lo, hi)
    require(
        as_bool(check.get("nonneg_on_support"), "nonneg_on_support") is actual_nonneg,
        f"nonnegativity on the support is {actual_nonneg}",
    )
    # Nonnegativity is half the definition of a density. Normalizing the mass
    # is not sufficient: if c*g dips below zero anywhere on the support then
    # c*g is not a density and no window of it is a probability. This oracle
    # previously recorded the nonnegativity verdict but did not act on it, so
    # a sign-changing instance certified cleanly while reporting a NEGATIVE
    # probability (`P[0,1]=-1/8`, 15 of 600 samples at 80.5).
    if not actual_nonneg:
        for field in ("prob_num", "prob_den", "prob_lo", "prob_hi"):
            require(
                field not in check,
                f"c*g is negative somewhere on the support, so it is not a density; "
                f"{field!r} claims a probability that does not exist",
            )
        return
    prob_lo = rat_or_int(check.get("prob_lo"), "prob_lo")
    prob_hi = rat_or_int(check.get("prob_hi"), "prob_hi")
    require(lo <= prob_lo < prob_hi <= hi, "probability window must sit inside the support")
    prob = flat_rat(check, "prob")
    require(
        prob == c * poly_integrate(g_coeffs, prob_lo, prob_hi),
        f"probability != recomputed {c * poly_integrate(g_coeffs, prob_lo, prob_hi)}",
    )
    require(prob >= 0, f"probability {prob} is negative")


def _affine_change_of_var(check: dict[str, Any]) -> None:
    """Y = a*X + b: f_Y(y) = f_X((y - b)/a) / |a| verified coefficientwise;
    the image interval accounts for negative scale."""

    fx_coeffs = poly(check.get("fX_coeffs"), "fX_coeffs")
    support_raw = check.get("support")
    if not isinstance(support_raw, list) or len(support_raw) != 2:
        raise ValueError("support must be [lo, hi]")
    lo = rat_or_int(support_raw[0], "support.lo")
    hi = rat_or_int(support_raw[1], "support.hi")
    require(lo < hi, "support needs lo < hi")
    a = rat(check.get("a"), "a")
    b = rat(check.get("b"), "b")
    require(a != 0, "affine change of variable needs a != 0")
    # Compose f_X with (y - b)/a via Horner over polynomial coefficients.
    inner = [-b / a, 1 / a]  # (y - b)/a as a polynomial in y

    def poly_mul(left: list[Fraction], right: list[Fraction]) -> list[Fraction]:
        out = [Fraction(0)] * (len(left) + len(right) - 1)
        for i, ci in enumerate(left):
            for j, cj in enumerate(right):
                out[i + j] += ci * cj
        return out

    composed = [Fraction(0)]
    for coefficient in reversed(fx_coeffs):
        composed = poly_mul(composed, inner)
        composed[0] += coefficient
    expected = [coefficient / abs(a) for coefficient in composed]
    fy_coeffs = poly(check.get("fY_coeffs"), "fY_coeffs")
    width = max(len(expected), len(fy_coeffs))
    pad = lambda coeffs: list(coeffs) + [Fraction(0)] * (width - len(coeffs))  # noqa: E731
    require(
        pad(fy_coeffs) == pad(expected),
        f"f_Y coefficients != recomputed {[str(c) for c in expected]}",
    )
    image_raw = check.get("image")
    if not isinstance(image_raw, list) or len(image_raw) != 2:
        raise ValueError("image must be [lo, hi]")
    endpoints = sorted([a * lo + b, a * hi + b])
    declared = [rat_or_int(image_raw[0], "image.lo"), rat_or_int(image_raw[1], "image.hi")]
    require(declared == endpoints, f"image != recomputed {[str(e) for e in endpoints]}")


def _total_expectation(check: dict[str, Any]) -> None:
    """Law of total expectation over a declared partition: weights sum to 1
    and total = sum p_i * E_i."""

    parts_raw = check.get("parts")
    if not isinstance(parts_raw, list) or not parts_raw:
        raise ValueError("parts must be a nonempty list")
    weights: list[Fraction] = []
    total = Fraction(0)
    for index, part in enumerate(parts_raw):
        if not isinstance(part, dict):
            raise ValueError(f"parts[{index}] must be an object")
        p = rat(part.get("p"), f"parts[{index}].p")
        require(p >= 0, "partition weights must be nonnegative")
        e = rat(part.get("e"), f"parts[{index}].e")
        weights.append(p)
        total += p * e
    require(sum(weights) == 1, f"partition weights sum to {sum(weights)}, not 1")
    require(rat(check.get("total"), "total") == total, f"total expectation != {total}")


OPS: dict[str, OpFn] = {
    "entropy_dyadic": _entropy_dyadic,
    "cross_entropy_dyadic": _cross_entropy_dyadic,
    "kl_support_gate": _kl_support_gate,
    "mi_table_dyadic": _mi_table_dyadic,
    "likelihood_compare": _likelihood_compare,
    "bias_variance_mse": _bias_variance_mse,
    "regularized_risk_argmin": _regularized_risk_argmin,
    "brier_calibration": _brier_calibration,
    "vc_class_shatter": _vc_class_shatter,
    "dim_vector_check": _dim_vector_check,
    "unit_product": _unit_product,
    "scale_power_law": _scale_power_law,
    "balance_eval": _balance_eval,
    "sensitivity_percent": _sensitivity_percent,
    "model_fit_inverse_square": _model_fit_inverse_square,
    "finite_additivity": _finite_additivity,
    "simple_integral": _simple_integral,
    "cdf_survival": _cdf_survival,
    "poly_density_normalize": _poly_density_normalize,
    "affine_change_of_var": _affine_change_of_var,
    "total_expectation": _total_expectation,
}
