"""Cluster answer binders for the stage 71-84 breadth band (see _answer_bind).

Each binder recomputes the canonical answer for its substage from the payload's
VERIFIED check fields (op-recomputed => canonical for recompute ops; canonical
witness recomputed from grounded inputs for sufficiency ops) and returns the
answer STRING the generator emits. Return None (raise _Skip) when the payload
does not carry this substage's answer-bearing op, so oracle-level op fixtures
that reuse the substage name for a different op stay unbound (lenient).

Roots covered: 74 (discrete math/algorithms), 75 (automata/languages/boolean
structure), 76 (ODE/dynamics lite). Generator: verified_goal_breadth_c2.py.
Op contracts: _ops_discrete.py (74, 75), _ops_dynamics.py (76).
"""

from __future__ import annotations

from fractions import Fraction
from typing import Any

from olympiad_data.certification.oracles._answer_bind import (  # noqa: F401
    _Skip,
    _find,
    _fs,
    _g_from4,
    _gfmt,
    _has,
    _int,
    _rat,
    register_binders,
)

BINDERS: dict = {}


def _flat_rat(check: dict, key: str) -> Fraction:
    """Parse a flat ``<key>_num`` / ``<key>_den`` pair (affine_recurrence_solution)."""

    num = check.get(f"{key}_num")
    den = check.get(f"{key}_den")
    if (
        not isinstance(num, int) or isinstance(num, bool)
        or not isinstance(den, int) or isinstance(den, bool)
        or den <= 0
    ):
        raise _Skip(f"flat rat {key!r} shape")
    return Fraction(num, den)


def _dp_val(value: Any) -> Any:
    """A dp_table opt cell: a plain int, or (coin_min only) the literal 'inf'."""

    if isinstance(value, bool):
        raise _Skip("dp opt is bool")
    if isinstance(value, int) or value == "inf":
        return value
    raise _Skip(f"dp opt shape: {value!r}")


# ===========================================================================
# Stage 74 -- discrete math and algorithms.
# ===========================================================================


def _b_74_1(checks: list[dict]) -> str:
    c = _find(checks, "induction_affine_recurrence")
    a = _rat(c.get("a"))
    closed_a = _rat(c.get("closed_A"))
    closed_b = _rat(c.get("closed_B"))
    replay = _int(c.get("replay"))
    if a == 1:
        state = closed_a + closed_b * replay
    else:
        state = closed_a * a**replay + closed_b
    return f"x{replay}={_fs(state)}"


def _b_74_2(checks: list[dict]) -> str:
    c = _find(checks, "bfs_frontiers")
    reachable = c.get("reachable")
    if not isinstance(reachable, list):
        raise _Skip("bfs_frontiers reachable shape")
    return f"reachable={len(reachable)}"


def _b_74_3(checks: list[dict]) -> str:
    c = _find(checks, "topo_order")
    if "cycle" in c:
        return "cycle"
    order = c.get("order")
    if not isinstance(order, list) or not order:
        raise _Skip("topo_order order shape")
    return "order=" + "-".join(str(v) for v in order)


def _dijkstra_answer(c: dict) -> str:
    dists = c.get("dists")
    if not isinstance(dists, list) or not dists:
        raise _Skip("dijkstra_table dists shape")
    dist_map: dict[int, Any] = {}
    for entry in dists:
        if not isinstance(entry, list) or len(entry) != 2:
            raise _Skip("dijkstra_table dists entry shape")
        v = _int(entry[0])
        dist_map[v] = entry[1]
    target = max(dist_map)
    return f"d({target})={dist_map[target]}"


def _b_74_4(checks: list[dict]) -> str:
    return _dijkstra_answer(_find(checks, "dijkstra_table"))


def _b_74_5(checks: list[dict]) -> str:
    c = _find(checks, "mst_weight")
    total = _int(c.get("total"))
    return f"mst={total}"


def _b_74_6(checks: list[dict]) -> str:
    c = _find(checks, "dp_table_2d")
    if c.get("kind") != "edit":
        raise _Skip("74.6 requires dp_table_2d kind=edit")
    return f"edit={_dp_val(c.get('opt'))}"


def _b_74_7(checks: list[dict]) -> str:
    # 74.7 fans out across four dp families; dispatch on whichever is present.
    for c in checks:
        if not isinstance(c, dict):
            continue
        op = c.get("op")
        if op == "dp_table_1d":
            kind = c.get("kind")
            if kind == "coin_min":
                return f"coin_min={_dp_val(c.get('opt'))}"
            if kind == "knapsack01":
                return f"knapsack={_dp_val(c.get('opt'))}"
        elif op == "dp_table_2d":
            kind = c.get("kind")
            if kind == "grid_paths":
                return f"paths={_dp_val(c.get('opt'))}"
            if kind == "lcs":
                return f"lcs={_dp_val(c.get('opt'))}"
    raise _Skip("74.7: no matching dp_table_1d/2d kind")


def _b_74_8(checks: list[dict]) -> str:
    c = _find(checks, "char_root_recurrence")
    c1 = _rat(c.get("c1"))
    c2 = _rat(c.get("c2"))
    x0 = _rat(c.get("x0"))
    x1 = _rat(c.get("x1"))
    x2 = c1 * x1 + c2 * x0
    return f"x2={_fs(x2)}"


def _b_74_9(checks: list[dict]) -> str:
    # WITNESS family: the op only requires c >= sum|coeffs| (sufficiency), so
    # recompute the CANONICAL minimal witness (c = sum|coeffs|, n0 = 1) rather
    # than trusting the payload's c field.
    c = _find(checks, "bigO_witness")
    if c.get("is_bigO") is False:
        return "not_O"
    coeffs = c.get("poly")
    if not isinstance(coeffs, list) or not coeffs:
        raise _Skip("bigO_witness poly shape")
    total = sum(abs(_int(coefficient)) for coefficient in coeffs)
    return f"c={total},n0=1"


def _b_74_10(checks: list[dict]) -> str:
    return _dijkstra_answer(_find(checks, "dijkstra_table"))


# ===========================================================================
# Stage 75 -- automata, languages, boolean structure.
# ===========================================================================


def _b_75_1(checks: list[dict]) -> str:
    c = _find(checks, "dfa_run")
    if "invalid_symbol" in c:
        witness = c.get("invalid_symbol")
        if not isinstance(witness, dict):
            raise _Skip("dfa_run invalid_symbol shape")
        index = _int(witness.get("index"))
        return f"stuck@{index}"
    accepted = c.get("accepted")
    if not isinstance(accepted, bool):
        raise _Skip("dfa_run accepted flag missing")
    return "accept" if accepted else "reject"


def _b_75_2(checks: list[dict]) -> str:
    c = _find(checks, "nfa_subset_step")
    subsets = c.get("subsets")
    if not isinstance(subsets, list):
        raise _Skip("nfa_subset_step subsets shape")
    return f"subsets={len(subsets)}"


def _b_75_3(checks: list[dict]) -> str:
    c = _find(checks, "regex_lite_accept")
    accepted = c.get("accepted")
    if not isinstance(accepted, bool):
        raise _Skip("regex_lite_accept accepted flag missing")
    return "accept" if accepted else "reject"


def _b_75_4(checks: list[dict]) -> str:
    c = _find(checks, "grammar_anbn")
    derivable = c.get("derivable")
    if not isinstance(derivable, bool):
        raise _Skip("grammar_anbn derivable flag missing")
    if derivable:
        return "derivable"
    reason = c.get("reason")
    if reason not in ("count", "order", "bad_char"):
        raise _Skip("grammar_anbn reason shape")
    return f"reject:{reason}"


def _b_75_5(checks: list[dict]) -> str:
    c = _find(checks, "circuit_eval")
    output = c.get("output")
    if output not in (0, 1):
        raise _Skip("circuit_eval output shape")
    return f"out={output}"


def _b_75_6(checks: list[dict]) -> str:
    # 75.6 fans out across cnf_model (satisfied/falsified) and cnf_unsat_enum
    # (sat/unsat); dispatch on whichever is present.
    for c in checks:
        if not isinstance(c, dict):
            continue
        if c.get("op") == "cnf_model":
            satisfied = c.get("satisfied")
            if not isinstance(satisfied, bool):
                raise _Skip("cnf_model satisfied flag missing")
            return "satisfied" if satisfied else "falsified"
        if c.get("op") == "cnf_unsat_enum":
            expected_sat = c.get("expected_sat")
            if not isinstance(expected_sat, bool):
                raise _Skip("cnf_unsat_enum expected_sat flag missing")
            return "sat" if expected_sat else "unsat"
    raise _Skip("75.6: no cnf_model/cnf_unsat_enum present")


def _b_75_7(checks: list[dict]) -> str:
    c = _find(checks, "resolution_step")
    resolvent = c.get("resolvent")
    if not isinstance(resolvent, list):
        raise _Skip("resolution_step resolvent shape")
    return f"width={len(resolvent)}"


def _b_75_8(checks: list[dict]) -> str:
    c = _find(checks, "circuit_eval")
    output = c.get("output")
    if output not in (0, 1):
        raise _Skip("circuit_eval output shape")
    return f"bit={output}"


# ===========================================================================
# Stage 76 -- ODE / dynamics lite.
# ===========================================================================


def _b_76_1(checks: list[dict]) -> str:
    """y′(x0)=C·p′(x0). Recomputed from op-verified fields only.

    The op requires p(x0)=0 and y0=C, which is exactly why y0 stopped being the
    answer (D-15: it was the question's own `C=` restated). Both `y0` and
    `p_prime_coeffs` are verified by ``_ops_dynamics._ode_exp_poly_check``
    before this runs, so the product is canonical.
    """
    c = _find(checks, "ode_exp_poly_check")
    y0 = _rat(c.get("y0"))
    x0 = _rat(c.get("x0"))
    p_prime = c.get("p_prime_coeffs")
    if not isinstance(p_prime, list) or not p_prime:
        raise _Skip("76.1 ode_exp_poly_check p_prime_coeffs shape")
    slope = Fraction(0)
    for coefficient in reversed(p_prime):
        slope = slope * x0 + _rat(coefficient)
    return f"dy={_fs(y0 * slope)}"


def _b_76_2(checks: list[dict]) -> str:
    c = _find(checks, "ode_linear_ic")
    y0 = _rat(c.get("y0"))
    return f"y0={_fs(y0)}"


def _b_76_3(checks: list[dict]) -> str:
    c = _find(checks, "affine_recurrence_solution")
    fixed = _flat_rat(c, "fixed")
    return f"L={_fs(fixed)}"


def _b_76_4(checks: list[dict]) -> str:
    stab = _find(checks, "stability_1d")
    classes = stab.get("classes")
    if not isinstance(classes, list) or len(classes) != 2:
        raise _Skip("76.4 stability_1d classes shape")
    eig = _find(checks, "eigen_stability_gate")
    stable = eig.get("asymptotically_stable")
    if not isinstance(stable, bool):
        raise _Skip("76.4 eigen_stability_gate flag missing")
    return f"classes={classes[0]},{classes[1]};sys={'stable' if stable else 'unstable'}"


def _b_76_5(checks: list[dict]) -> str:
    c = _find(checks, "stability_1d")
    classes = c.get("classes")
    if not isinstance(classes, list) or not classes:
        raise _Skip("76.5 stability_1d classes shape")
    return "classes=" + ",".join(classes)


def _b_76_6(checks: list[dict]) -> str:
    c = _find(checks, "matrix_power_2x2")
    xt = c.get("xt")
    if not isinstance(xt, list) or len(xt) != 2:
        raise _Skip("matrix_power_2x2 xt shape")
    x0v, x1v = _rat(xt[0]), _rat(xt[1])
    return f"xt={_fs(x0v)},{_fs(x1v)}"


def _b_76_7(checks: list[dict]) -> str:
    c = _find(checks, "logistic_closed_form")
    capacity_ratio = _rat(c.get("C"))
    return f"C={_fs(capacity_ratio)}"


def _b_76_8(checks: list[dict]) -> str:
    stab = _find(checks, "stability_1d")
    classes = stab.get("classes")
    if not isinstance(classes, list) or len(classes) != 2:
        raise _Skip("76.8 stability_1d classes shape")
    rec = _find(checks, "affine_recurrence_solution")
    fixed = _flat_rat(rec, "fixed")
    return f"L={_fs(fixed)};classes={classes[0]},{classes[1]}"


# ---------------------------------------------------------------------------
# Registry.
# ---------------------------------------------------------------------------

BINDERS.update({
    # Stage 74
    "74.1": _b_74_1, "74.2": _b_74_2, "74.3": _b_74_3, "74.4": _b_74_4,
    "74.5": _b_74_5, "74.6": _b_74_6, "74.7": _b_74_7, "74.8": _b_74_8,
    "74.9": _b_74_9, "74.10": _b_74_10,
    # Stage 75
    "75.1": _b_75_1, "75.2": _b_75_2, "75.3": _b_75_3, "75.4": _b_75_4,
    "75.5": _b_75_5, "75.6": _b_75_6, "75.7": _b_75_7, "75.8": _b_75_8,
    # Stage 76
    "76.1": _b_76_1, "76.2": _b_76_2, "76.3": _b_76_3, "76.4": _b_76_4,
    "76.5": _b_76_5, "76.6": _b_76_6, "76.7": _b_76_7, "76.8": _b_76_8,
})

register_binders(BINDERS)
