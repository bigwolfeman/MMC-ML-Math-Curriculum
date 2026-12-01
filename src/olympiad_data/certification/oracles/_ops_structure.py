"""verified_goal ops for stages 81 (topology of spaces lite) and 82 (category
and structure-preserving maps lite).

Recompute specs: PLAN §3.11 — everything is finite enumeration: metric axiom
tables replay all ordered triangle triples, finite topologies are checked for
the actual axioms (empty set, full set, closure under pairwise union and
intersection) before any continuity verdict, and the category ops are
pointwise finite-function table replays with witness fields on reject
branches.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Any

from olympiad_data.certification.oracles._ops_util import (
    OpFn,
    as_bool,
    as_int,
    as_str,
    rat,
    rat_list,
    require,
)

_MAX_POINTS = 8


def _point_id(value: Any, label: str) -> Any:
    if isinstance(value, bool) or not isinstance(value, (int, str)):
        raise ValueError(f"{label} must be an int or string id, got {value!r}")
    return value


def _point_list(value: Any, label: str) -> list[Any]:
    if not isinstance(value, list) or not value or len(value) > _MAX_POINTS:
        raise ValueError(f"{label} must be a nonempty list of at most {_MAX_POINTS} points")
    points = [_point_id(item, f"{label}[{index}]") for index, item in enumerate(value)]
    require(len(set(points)) == len(points), f"{label} contains duplicates")
    return points


def _fn_table(value: Any, label: str) -> dict[Any, Any]:
    """Finite function as [[x, y], ...]: total on its keys, single-valued."""

    if not isinstance(value, list) or not value:
        raise ValueError(f"{label} must be a nonempty list of [x, y] pairs")
    table: dict[Any, Any] = {}
    for index, row in enumerate(value):
        if not isinstance(row, list) or len(row) != 2:
            raise ValueError(f"{label}[{index}] must be [x, y]")
        key = row[0] if not isinstance(row[0], list) else tuple(row[0])
        if isinstance(key, bool) or not isinstance(key, (int, str, tuple)):
            raise ValueError(f"{label}[{index}] key must be an int, string or tag pair")
        if key in table and table[key] != row[1]:
            raise ValueError(f"{label} is not single-valued at {key!r}")
        table[key] = row[1]
    return table


def _compose(f: dict[Any, Any], g: dict[Any, Any], label: str) -> dict[Any, Any]:
    """g after f; refuses when some f-value is outside g's domain."""

    out: dict[Any, Any] = {}
    for x, y in f.items():
        key = y if not isinstance(y, list) else tuple(y)
        require(key in g, f"{label}: value {y!r} is outside the second map's domain")
        out[x] = g[key]
    return out


# ---------------------------------------------------------------------------
# Stage 81 — topology lite
# ---------------------------------------------------------------------------


def _metric_axioms_table(check: dict[str, Any]) -> None:
    """Full axiom table: positivity for distinct pairs, symmetric storage,
    and the triangle inequality over ALL ordered triples; optional tight
    triple where equality holds."""

    points = _point_list(check.get("points"), "points")
    d_raw = check.get("d")
    if not isinstance(d_raw, list):
        raise ValueError("d must be a list of [i, j, value] rows")
    distances: dict[frozenset, Fraction] = {}
    for index, row in enumerate(d_raw):
        if not isinstance(row, list) or len(row) != 3:
            raise ValueError(f"d[{index}] must be [i, j, value]")
        i = _point_id(row[0], "d.i")
        j = _point_id(row[1], "d.j")
        require(i in points and j in points and i != j, f"d[{index}] must join two distinct points")
        key = frozenset((i, j))
        require(key not in distances, f"duplicate distance entry for {sorted(map(str, key))}")
        distances[key] = rat(row[2], f"d[{index}].value")
    expected_pairs = {
        frozenset((points[a], points[b]))
        for a in range(len(points))
        for b in range(a + 1, len(points))
    }
    require(set(distances) == expected_pairs, "d must cover every unordered pair exactly once")

    def dist(i: Any, j: Any) -> Fraction:
        return Fraction(0) if i == j else distances[frozenset((i, j))]

    positive = all(value > 0 for value in distances.values())
    triangle = all(
        dist(i, k) <= dist(i, j) + dist(j, k)
        for i in points
        for j in points
        for k in points
    )
    is_metric = positive and triangle
    require(
        as_bool(check.get("is_metric"), "is_metric") is is_metric,
        f"metric axioms compute {is_metric} (positive={positive}, triangle={triangle})",
    )
    if "tight_triple" in check:
        triple = check.get("tight_triple")
        if not isinstance(triple, list) or len(triple) != 3:
            raise ValueError("tight_triple must be [i, j, k]")
        i, j, k = triple
        require(all(p in points for p in (i, j, k)), "tight_triple uses unknown points")
        require(
            dist(i, k) == dist(i, j) + dist(j, k),
            "tight_triple does not attain triangle equality",
        )


def _ball_membership(check: dict[str, Any]) -> None:
    """Open/closed balls on the rational line (labelled sample points) or in
    a finite metric space (exact member set)."""

    kind = as_str(check.get("kind"), "kind")
    open_ball = as_bool(check.get("open"), "open")
    radius = rat(check.get("radius"), "radius")
    require(radius > 0, "ball radius must be positive")
    if kind == "real_line":
        center = rat(check.get("center"), "center")
        samples = check.get("points")
        if not isinstance(samples, list) or not samples:
            raise ValueError("points must be a nonempty list of [x, in] pairs")
        for index, row in enumerate(samples):
            if not isinstance(row, list) or len(row) != 2:
                raise ValueError(f"points[{index}] must be [x, in]")
            x = rat(row[0], f"points[{index}].x")
            member = as_bool(row[1], f"points[{index}].in")
            gap = abs(x - center)
            actual = gap < radius if open_ball else gap <= radius
            require(actual is member, f"points[{index}]: membership of {x} is {actual}")
        return
    if kind == "finite":
        points = _point_list(check.get("points"), "points")
        distances = {}
        d_raw = check.get("d")
        if not isinstance(d_raw, list):
            raise ValueError("d must be a list of [i, j, value] rows")
        for index, row in enumerate(d_raw):
            if not isinstance(row, list) or len(row) != 3:
                raise ValueError(f"d[{index}] must be [i, j, value]")
            distances[frozenset((row[0], row[1]))] = rat(row[2], f"d[{index}].value")
        center = _point_id(check.get("center"), "center")
        require(center in points, "center must be a space point")
        members_raw = check.get("members")
        if not isinstance(members_raw, list):
            raise ValueError("members must be a list")
        computed = set()
        for point in points:
            if point == center:
                gap = Fraction(0)
            else:
                key = frozenset((center, point))
                require(key in distances, f"missing distance for {sorted(map(str, key))}")
                gap = distances[key]
            if gap < radius if open_ball else gap <= radius:
                computed.add(point)
        require(
            set(members_raw) == computed,
            f"ball members mismatch: recomputed {sorted(computed, key=str)}",
        )
        return
    raise ValueError(f"unsupported ball_membership kind {kind!r}")


def _subspace_separation(check: dict[str, Any]) -> None:
    """Witness form: U, V cut out by disjoint open intervals genuinely
    separate the finite subspace X of the line (-> connected=false).
    Interval form: a real interval is connected (structural accept)."""

    kind = as_str(check.get("kind"), "kind")
    connected = as_bool(check.get("connected"), "connected")
    if kind == "interval":
        lo = rat(check.get("lo"), "lo")
        hi = rat(check.get("hi"), "hi")
        require(lo <= hi, "interval needs lo <= hi")
        require(connected, "real intervals are connected")
        return
    if kind == "witness":
        require(not connected, "a separation witness proves disconnectedness")
        x_points = rat_list(check.get("X"), "X")
        require(len(set(x_points)) == len(x_points), "X contains duplicate points")

        def interval(name: str) -> tuple[Fraction, Fraction]:
            raw = check.get(name)
            if not isinstance(raw, list) or len(raw) != 2:
                raise ValueError(f"{name} must be [lo, hi]")
            lo = rat(raw[0], f"{name}.lo")
            hi = rat(raw[1], f"{name}.hi")
            require(lo < hi, f"{name} needs lo < hi")
            return lo, hi

        u_lo, u_hi = interval("U_interval")
        v_lo, v_hi = interval("V_interval")
        require(u_hi <= v_lo or v_hi <= u_lo, "separating intervals must be disjoint")
        declared_u = set(rat_list(check.get("U"), "U"))
        declared_v = set(rat_list(check.get("V"), "V"))
        computed_u = {p for p in x_points if u_lo < p < u_hi}
        computed_v = {p for p in x_points if v_lo < p < v_hi}
        require(declared_u == computed_u, "U != X intersected with U_interval")
        require(declared_v == computed_v, "V != X intersected with V_interval")
        require(bool(computed_u) and bool(computed_v), "both separation parts must be nonempty")
        require(computed_u | computed_v == set(x_points), "U and V must cover X")
        return
    raise ValueError(f"unsupported subspace_separation kind {kind!r}")


def _finite_subcover_gate(check: dict[str, Any]) -> None:
    """Finite spaces are compact (structural); (0,1) under the cover
    {(1/n, 1)} rejects every finite subcover — the missing point 0 < m <= 1/N
    is verified exactly."""

    kind = as_str(check.get("kind"), "kind")
    compact = as_bool(check.get("compact"), "compact")
    if kind == "finite_space":
        _point_list(check.get("points"), "points")
        require(compact, "finite spaces are compact")
        return
    if kind == "unit_open_interval":
        require(not compact, "(0,1) is not compact")
        n = as_int(check.get("N"), "N")
        require(n >= 1, "N must be at least 1")
        missing = rat(check.get("missing_point"), "missing_point")
        require(
            0 < missing <= Fraction(1, n) and missing < 1,
            f"missing point {missing} is not in (0, 1] intersect (0, 1/N]",
        )
        return
    raise ValueError(f"unsupported finite_subcover_gate kind {kind!r}")


def _open_family(value: Any, label: str, points: list[Any]) -> list[frozenset]:
    if not isinstance(value, list):
        raise ValueError(f"{label} must be a list of open sets")
    family = []
    point_set = set(points)
    for index, subset in enumerate(value):
        if not isinstance(subset, list):
            raise ValueError(f"{label}[{index}] must be a list")
        as_set = frozenset(subset)
        require(len(as_set) == len(subset), f"{label}[{index}] contains duplicates")
        require(as_set <= point_set, f"{label}[{index}] uses unknown points")
        require(as_set not in family, f"{label} lists a set twice")
        family.append(as_set)
    require(frozenset() in family, f"{label} must contain the empty set")
    require(frozenset(points) in family, f"{label} must contain the whole space")
    for left in family:
        for right in family:
            require(left | right in family, f"{label} is not closed under union")
            require(left & right in family, f"{label} is not closed under intersection")
    return family


def _preimage_open_gate(check: dict[str, Any]) -> None:
    """Continuity of a finite map: both open families are checked to be
    actual topologies, then every preimage of an open set is tested."""

    x_points = _point_list(check.get("X"), "X")
    y_points = _point_list(check.get("Y"), "Y")
    opens_x = _open_family(check.get("opens_X"), "opens_X", x_points)
    opens_y = _open_family(check.get("opens_Y"), "opens_Y", y_points)
    f_table = _fn_table(check.get("f_table"), "f_table")
    require(set(f_table) == set(x_points), "f_table must be total on X")
    require(set(f_table.values()) <= set(y_points), "f_table values must lie in Y")
    failing = [
        open_set
        for open_set in opens_y
        if frozenset(x for x in x_points if f_table[x] in open_set) not in set(opens_x)
    ]
    continuous = not failing
    require(
        as_bool(check.get("continuous"), "continuous") is continuous,
        f"continuity computes {continuous}",
    )
    if not continuous and "witness" in check:
        witness_raw = check.get("witness")
        if not isinstance(witness_raw, list):
            raise ValueError("witness must be an open set of Y")
        witness = frozenset(witness_raw)
        require(witness in opens_y, "witness must be an open set of Y")
        preimage = frozenset(x for x in x_points if f_table[x] in witness)
        require(preimage not in set(opens_x), "witness preimage is actually open")


def _open_set_count_invariant(check: dict[str, Any]) -> None:
    """|T_X| = |T_Y| is necessary for homeomorphism (PLAN §2/81.7 example)."""

    opens_x_raw = check.get("opens_x")
    opens_y_raw = check.get("opens_y")
    for label, family in (("opens_x", opens_x_raw), ("opens_y", opens_y_raw)):
        if not isinstance(family, list) or not family:
            raise ValueError(f"{label} must be a nonempty list")
        seen = set()
        for subset in family:
            if not isinstance(subset, list):
                raise ValueError(f"{label} entries must be lists")
            key = frozenset(subset)
            require(key not in seen, f"{label} lists a set twice")
            seen.add(key)
    count_x = as_int(check.get("count_x"), "count_x")
    count_y = as_int(check.get("count_y"), "count_y")
    require(count_x == len(opens_x_raw), f"count_x != |opens_x| = {len(opens_x_raw)}")
    require(count_y == len(opens_y_raw), f"count_y != |opens_y| = {len(opens_y_raw)}")
    require(
        as_bool(check.get("homeomorphic_possible"), "homeomorphic_possible")
        is (count_x == count_y),
        f"open-set-count invariant gives possible={count_x == count_y}",
    )


# ---------------------------------------------------------------------------
# Stage 82 — category lite
# ---------------------------------------------------------------------------


def _finite_compose_eq(check: dict[str, Any]) -> None:
    """g after f as a table replay; the middle-object mismatch reject is the
    composable=false form."""

    f_table = _fn_table(check.get("f"), "f")
    g_table = _fn_table(check.get("g"), "g")
    composable = as_bool(check.get("composable", True), "composable")
    actually_composable = all(value in g_table for value in f_table.values())
    require(
        actually_composable is composable,
        f"composability is {actually_composable}",
    )
    if not composable:
        return
    composite = _fn_table(check.get("composite"), "composite")
    computed = _compose(f_table, g_table, "finite_compose_eq")
    expected = as_bool(check.get("expected", True), "expected")
    require(
        (composite == computed) is expected,
        f"composite table equality is {composite == computed}, recomputed {computed}",
    )


def _diagram_commute_table(check: dict[str, Any]) -> None:
    """Square: right after top vs bottom after left, pointwise; broken squares
    must cite a witness element."""

    top = _fn_table(check.get("top"), "top")
    right = _fn_table(check.get("right"), "right")
    left = _fn_table(check.get("left"), "left")
    bottom = _fn_table(check.get("bottom"), "bottom")
    require(set(top) == set(left), "top and left must share their domain")
    path_a = _compose(top, right, "right after top")
    path_b = _compose(left, bottom, "bottom after left")
    commutes = path_a == path_b
    require(
        as_bool(check.get("commutes"), "commutes") is commutes,
        f"square commutes = {commutes}",
    )
    if not commutes:
        witness = check.get("witness")
        require(witness is not None, "broken squares must cite a witness element")
        key = witness if not isinstance(witness, list) else tuple(witness)
        require(key in path_a, "witness must be a domain element")
        require(path_a[key] != path_b[key], "witness does not break the square")


def _functor_preserves_composite(check: dict[str, Any]) -> None:
    """F(g after f) = F(g) after F(f) as table replays on the images."""

    f_table = _fn_table(check.get("f"), "f")
    g_table = _fn_table(check.get("g"), "g")
    _compose(f_table, g_table, "g after f")  # composability of the source pair
    ff_table = _fn_table(check.get("Ff"), "Ff")
    fg_table = _fn_table(check.get("Fg"), "Fg")
    fgf_table = _fn_table(check.get("Fgf"), "Fgf")
    computed = _compose(ff_table, fg_table, "Fg after Ff")
    preserved = fgf_table == computed
    require(
        as_bool(check.get("preserved"), "preserved") is preserved,
        f"functoriality computes preserved={preserved}, recomputed {computed}",
    )


def _naturality_table(check: dict[str, Any]) -> None:
    """G(f) after eta_src vs eta_dst after F(f), pointwise on F(X)."""

    ff_table = _fn_table(check.get("Ff"), "Ff")
    gf_table = _fn_table(check.get("Gf"), "Gf")
    eta_src = _fn_table(check.get("eta_src"), "eta_src")
    eta_dst = _fn_table(check.get("eta_dst"), "eta_dst")
    require(set(ff_table) == set(eta_src), "Ff and eta_src must share their domain F(X)")
    path_a = _compose(eta_src, gf_table, "Gf after eta_src")
    path_b = _compose(ff_table, eta_dst, "eta_dst after Ff")
    natural = path_a == path_b
    require(
        as_bool(check.get("natural"), "natural") is natural,
        f"naturality computes {natural}",
    )
    if not natural:
        witness = check.get("witness")
        require(witness is not None, "broken naturality must cite a witness element")
        key = witness if not isinstance(witness, list) else tuple(witness)
        require(key in path_a and path_a[key] != path_b[key], "witness does not break the square")


def _quotient_factor_gate(check: dict[str, Any]) -> None:
    """k factors through q iff k is constant on q-fibers; the induced map is
    recomputed on the image of q (PLAN §2/82.7 example)."""

    q_table = _fn_table(check.get("q"), "q")
    k_table = _fn_table(check.get("k"), "k")
    require(set(q_table) == set(k_table), "q and k must share their domain")
    induced_computed: dict[Any, Any] = {}
    factors = True
    for x, fiber_label in q_table.items():
        value = k_table[x]
        if fiber_label in induced_computed and induced_computed[fiber_label] != value:
            factors = False
        induced_computed[fiber_label] = value
    require(
        as_bool(check.get("factors"), "factors") is factors,
        f"fiber-constancy computes factors={factors}",
    )
    if factors:
        induced = _fn_table(check.get("induced"), "induced")
        require(
            induced == induced_computed,
            f"induced map mismatch: recomputed {induced_computed}",
        )
    else:
        require("induced" not in check, "no induced map exists when k does not factor")


def _product_pairing(check: dict[str, Any]) -> None:
    """Product pairing <f, g>(x) = [f(x), g(x)]; coproduct copairing routes
    tagged elements ["inl", x] -> f(x), ["inr", y] -> g(y)."""

    kind = as_str(check.get("kind", "product"), "kind")
    f_table = _fn_table(check.get("f"), "f")
    g_table = _fn_table(check.get("g"), "g")
    if kind == "product":
        require(set(f_table) == set(g_table), "f and g must share their domain")
        pairing = _fn_table(check.get("pairing"), "pairing")
        computed = {x: [f_table[x], g_table[x]] for x in f_table}
        require(pairing == computed, f"pairing mismatch: recomputed {computed}")
        _require_query_in(check, pairing, "pairing")
        return
    if kind == "coproduct":
        copair = _fn_table(check.get("copair"), "copair")
        computed = {("inl", x): value for x, value in f_table.items()}
        computed.update({("inr", y): value for y, value in g_table.items()})
        require(copair == computed, "copairing mismatch on the tagged sum")
        _require_query_in(check, copair, "copair")
        return
    raise ValueError(f"unsupported product_pairing kind {kind!r}")


def _require_query_in(check: dict[str, Any], table: dict[Any, Any], label: str) -> None:
    """`query` names the element 82.4 reports, so it must be in the domain.

    Optional, because the hand-written oracle tests build these checks without
    one. When present it is verified here, which is what lets
    ``_answer_bind_c81_84._b_82_4`` read the answer out of the recomputed table
    rather than trusting a field nothing checked. That binder used to return the
    answer straight from `kind`, which gave each lane exactly ONE possible
    answer -- see the 82.4 comment in `verified_goal_breadth_c4.py`.
    """
    if "query" not in check:
        return
    raw = check.get("query")
    key = tuple(raw) if isinstance(raw, list) else raw
    require(key in table, f"query {key!r} is not an element of {label}")


OPS: dict[str, OpFn] = {
    "metric_axioms_table": _metric_axioms_table,
    "ball_membership": _ball_membership,
    "subspace_separation": _subspace_separation,
    "finite_subcover_gate": _finite_subcover_gate,
    "preimage_open_gate": _preimage_open_gate,
    "open_set_count_invariant": _open_set_count_invariant,
    "finite_compose_eq": _finite_compose_eq,
    "diagram_commute_table": _diagram_commute_table,
    "functor_preserves_composite": _functor_preserves_composite,
    "naturality_table": _naturality_table,
    "quotient_factor_gate": _quotient_factor_gate,
    "product_pairing": _product_pairing,
}
