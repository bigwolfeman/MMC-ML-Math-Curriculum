"""Exact combinatorics certification oracles."""

from __future__ import annotations

import math
import re
from collections.abc import Callable

from olympiad_data.certification.levels import CertificationLevel
from olympiad_data.certification.oracles import (
    OracleCertification,
    refuted_check,
    unknown_check,
    verified_check,
)
from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem
from olympiad_data.traces.strategy import StrategyTraceValidationReport


_INT_RE = r"-?\d[\d,]*"
_C2_LEAF_PREFIXES = (
    "count_total:",
    "subtract_bad:",
    "check_overcount:",
    "model_as:",
    "recurrence_state:",
    "bound:",
    "check:",
)


class _NotApplicable(Exception):
    """Raised when this oracle intentionally declines a trace."""


class _OracleRefuted(Exception):
    """Raised when a supported exact check contradicts the trace."""


class _OracleUnknown(Exception):
    """Raised when a supported family lacks enough exact structure."""


def certify(
    problem: Problem,
    trace_report: StrategyTraceValidationReport,
) -> OracleCertification:
    """Certify exact combinatorics leaves by independent recomputation.

    This module only handles concrete generated families whose trace exposes
    enough structured parameters to recompute the count. It deliberately avoids
    certifying generic counting prose or proof assembly.
    """

    if problem.domain is not Domain.COMBINATORICS:
        return OracleCertification()
    if not trace_report.valid:
        return OracleCertification()

    complement_assembly = _certify_regular_complement_assembly(problem)
    if complement_assembly is not None:
        return complement_assembly

    decision = _certify_decision_problem(problem)
    if decision is not None:
        return decision

    try:
        result = _expected_count(problem)
    except _NotApplicable:
        return OracleCertification()
    except _OracleUnknown as exc:
        return OracleCertification(
            checks=(
                unknown_check(
                    id="combinatorics_exact_count",
                    backend="python",
                    kind="combinatorics_exact_count",
                    message=str(exc),
                ),
            )
        )
    except _OracleRefuted as exc:
        return OracleCertification(
            checks=(
                refuted_check(
                    id="combinatorics_exact_count",
                    backend="python",
                    kind="combinatorics_exact_count",
                    message=str(exc),
                ),
            )
        )

    answer = _parse_answer_int(problem.answer)
    if answer is None:
        return OracleCertification(
            checks=(
                refuted_check(
                    id="combinatorics_exact_count",
                    backend="python",
                    kind="combinatorics_exact_count",
                    message=f"answer {problem.answer!r} is not an integer count",
                ),
            )
        )
    if answer != result.value:
        return OracleCertification(
            checks=(
                refuted_check(
                    id="combinatorics_exact_count",
                    backend="python",
                    kind="combinatorics_exact_count",
                    message=f"answer={answer} independently_recomputed={result.value}",
                    details=result.details,
                ),
            )
        )

    details = _bind_exact_count_leaf(problem, result.family, result.details)
    checks = [
        verified_check(
            id="combinatorics_exact_count",
            backend="python",
            kind="combinatorics_exact_count",
            message=f"exact {result.family} count independently recomputed",
            details=details,
        )
    ]
    if result.family == "finite_interval_count":
        interval_details = _bind_interval_cardinality_leaf(problem, result.value)
        if interval_details:
            checks.append(
                verified_check(
                    id="combinatorics_interval_cardinality",
                    backend="python",
                    kind="combinatorics_interval_cardinality",
                    message="finite interval representation cardinality independently recomputed",
                    details=interval_details,
                )
            )
    level = (
        CertificationLevel.C2_PROOF_LEAF
        if _has_exact_leaf(problem, result.value)
        else CertificationLevel.C1_ANSWER_ORACLE
    )
    return OracleCertification(
        checks=tuple(checks),
        achieved_level=level,
    )


def _certify_regular_complement_assembly(problem: Problem) -> OracleCertification | None:
    """Honest 2-leaf assembly for the graph/complement edge partition (30.6).

    For a d-regular graph G on V vertices, its complement is (V-1-d)-regular, and
    |E(G)| + |E(complement)| = C(V,2) (the complete graph's edges partition into G
    and its complement). Two GENUINELY-DIFFERENT independently-recomputed
    load-bearing leaves:
      L_edges = V*d/2         (regular edge count)
      L_comp  = V*(V-1-d)/2   (complement edge count)
    The answer C(V,2) is reconstructed as their sum, so tampering either count
    refutes. Fires only on the ``regular_edges`` + ``complement_edges`` prove_leaf
    signature, so ordinary combinatorics counts are untouched."""

    lines = tuple(step.content.strip() for step in problem.steps)
    edges_leaf = next((line for line in lines if line.startswith("prove_leaf:") and "regular_edges" in line), None)
    comp_leaf = next((line for line in lines if line.startswith("prove_leaf:") and "complement_edges" in line), None)
    if edges_leaf is None or comp_leaf is None:
        return None

    given = next((line for line in lines if line.startswith("given:")), None)
    if given is None:
        return None
    v_match = re.search(r"vertices=(\d+)", given)
    d_match = re.search(r"degree=(\d+)", given)
    if v_match is None or d_match is None:
        return _combo_unknown("could not parse vertices/degree for the complement assembly")
    vertices = int(v_match.group(1))
    degree = int(d_match.group(1))
    if not (0 <= degree <= vertices - 1):
        return _combo_refuted(f"degree {degree} is out of range for {vertices} vertices")
    if (vertices * degree) % 2 != 0:
        return _combo_refuted(f"no {degree}-regular graph exists on {vertices} vertices (odd V*d)")

    comp_degree = vertices - 1 - degree
    expected_edges = vertices * degree // 2
    expected_comp = vertices * comp_degree // 2
    total = vertices * (vertices - 1) // 2

    claimed_edges = _field_after(edges_leaf, "edges=")
    claimed_comp = _field_after(comp_leaf, "edges=")
    if claimed_edges is None or claimed_comp is None:
        return _combo_unknown("regular/complement leaf is missing an edges= value")
    if claimed_edges != expected_edges:
        return _combo_refuted(f"regular edges {claimed_edges} != V*d/2={expected_edges}")
    if claimed_comp != expected_comp:
        return _combo_refuted(f"complement edges {claimed_comp} != V*(V-1-d)/2={expected_comp}")
    if expected_edges + expected_comp != total:
        return _combo_refuted("edge partition identity |E(G)|+|E(complement)|=C(V,2) failed")
    answer = _parse_answer_int(problem.answer)
    if answer != total:
        return _combo_refuted(f"answer={problem.answer!r} != C({vertices},2)=E(G)+E(comp)={total}")

    checks = (
        verified_check(
            id="combinatorics_regular_edges",
            backend="python",
            kind="combinatorics_exact_count",
            message=f"regular edge count independently recomputed V*d/2={expected_edges}",
            details=("certifies_leaf=L_edges", f"vertices={vertices}", f"degree={degree}"),
        ),
        verified_check(
            id="combinatorics_complement_edges",
            backend="python",
            kind="combinatorics_exact_count",
            message=f"complement edge count independently recomputed V*(V-1-d)/2={expected_comp}; sum=C(V,2)={total}",
            details=("certifies_leaf=L_comp", f"vertices={vertices}", f"complement_degree={comp_degree}"),
        ),
    )
    return OracleCertification(checks=checks, achieved_level=CertificationLevel.C2_PROOF_LEAF)


def _field_after(line: str, key: str) -> int | None:
    match = re.search(re.escape(key) + r"(\d+)", line)
    return int(match.group(1)) if match is not None else None


def _combo_unknown(message: str) -> OracleCertification:
    return OracleCertification(
        checks=(unknown_check(id="combinatorics_regular_edges", backend="python", kind="combinatorics_exact_count", message=message),)
    )


def _combo_refuted(message: str) -> OracleCertification:
    return OracleCertification(
        checks=(refuted_check(id="combinatorics_regular_edges", backend="python", kind="combinatorics_exact_count", message=message),)
    )


def _certify_decision_problem(problem: Problem) -> OracleCertification | None:
    try:
        family, expected, details = _expected_decision(problem)
    except _NotApplicable:
        return None
    except _OracleUnknown as exc:
        return OracleCertification(
            checks=(
                unknown_check(
                    id="combinatorics_decision",
                    backend="python",
                    kind="combinatorics_decision",
                    message=str(exc),
                ),
            )
        )
    except _OracleRefuted as exc:
        return OracleCertification(
            checks=(
                refuted_check(
                    id="combinatorics_decision",
                    backend="python",
                    kind="combinatorics_decision",
                    message=str(exc),
                ),
            )
        )

    answer = problem.answer.strip().lower()
    if answer != expected:
        return OracleCertification(
            checks=(
                refuted_check(
                    id="combinatorics_decision",
                    backend="python",
                    kind="combinatorics_decision",
                    message=f"answer={answer!r} independently_recomputed={expected!r}",
                    details=details,
                ),
            )
        )

    return OracleCertification(
        checks=(
            verified_check(
                id="combinatorics_decision",
                backend="python",
                kind="combinatorics_decision",
                message=f"exact {family} decision independently recomputed",
                details=details,
            ),
        ),
        achieved_level=(
            CertificationLevel.C2_PROOF_LEAF
            if _has_decision_leaf(problem, expected)
            else CertificationLevel.C1_ANSWER_ORACLE
        ),
    )


class _Result:
    __slots__ = ("details", "family", "value")

    def __init__(self, *, family: str, value: int, details: tuple[str, ...]) -> None:
        self.family = family
        self.value = value
        self.details = details


def _gint(given: str, pattern: str, field: str) -> int:
    """Parse a single grounded integer from a concrete given line (commas ok)."""
    m = re.search(pattern, given)
    if m is None:
        raise _OracleUnknown(f"could not parse {field} from {given!r}")
    return int(m.group(1).replace(",", ""))


def _gint_any(given: str, patterns: tuple[str, ...], field: str) -> int:
    """Parse the first grounded integer matching any of ``patterns`` (dual-format)."""
    for pattern in patterns:
        m = re.search(pattern, given)
        if m is not None:
            return int(m.group(1).replace(",", ""))
    raise _OracleUnknown(f"could not parse {field} from {given!r}")


def _expected_decision(problem: Problem) -> tuple[str, str, tuple[str, ...]]:
    lines = _lines(problem)
    given = _line_with_prefix(lines, "given:")
    if given is None:
        raise _OracleUnknown("combinatorics trace has no given line")
    if str(problem.stage) == "15.16":
        # 15.16 degree feasibility: the infeasible verdict is a decision; feasible
        # cases carry an integer edge count handled by the count path.
        m_v = re.search(r"(\d+) vertices", given)
        m_d = re.search(r"degree (\d+)", given)
        if m_v is not None and m_d is not None:
            v, d = int(m_v.group(1)), int(m_d.group(1))
            if d > v - 1 or (v * d) % 2 != 0:
                return ("degree_feasibility", "infeasible", (f"vertices={v}", f"degree={d}"))
        raise _NotApplicable()  # feasible: fall through to the integer edge-count path
    if problem.problem_type == "domino_coloring_obstruction":
        # given: "{b} black, {w} white, domino = 1B+1W"
        black = _gint(given, r"(\d[\d,]*) black", "black")
        white = _gint(given, r"(\d[\d,]*) white", "white")
        _require_nonnegative(black, "black")
        _require_nonnegative(white, "white")
        expected = "possible" if black == white else "not possible"
        return (
            "domino_color_balance",
            expected,
            (f"black={black}", f"white={white}", f"difference={black - white}"),
        )
    if problem.problem_type == "parity_reachability":
        # given: "start {s}, moves ±2, target {t}"
        start = _gint(given, r"start (\d[\d,]*)", "start")
        target = _gint(given, r"target (\d[\d,]*)", "target")
        expected = "reachable" if start % 2 == target % 2 else "not reachable"
        return (
            "parity_reachability",
            expected,
            (f"start={start}", f"target={target}", f"start_parity={start % 2}", f"target_parity={target % 2}"),
        )
    if problem.problem_type == "checker_jump_color":
        # given: "({sx},{sy})→({tx},{ty})"
        m = re.search(r"\((\d+),(\d+)\)→\((\d+),(\d+)\)", given)
        if m is None:
            raise _OracleUnknown(f"could not parse checker coordinates from {given!r}")
        sx, sy, tx, ty = (int(g) for g in m.groups())
        start_sum, target_sum = sx + sy, tx + ty
        expected = "same color" if start_sum % 2 == target_sum % 2 else "opposite color"
        return (
            "checker_color_parity",
            expected,
            (f"start_sum={start_sum}", f"target_sum={target_sum}"),
        )
    raise _NotApplicable()


def _expected_count(problem: Problem) -> _Result:
    lines = _lines(problem)
    given = _line_with_prefix(lines, "given:")
    if given is None:
        raise _OracleUnknown("combinatorics trace has no given line")

    handlers: dict[str, Callable[[str], tuple[str, int, tuple[str, ...]]]] = {
        "not_divisible_count": _not_divisible_count,
        "at_least_one_fixed_point": _at_least_one_fixed_point,
        "named_people_not_adjacent": _named_people_not_adjacent,
        "regular_graph_edges": _regular_graph_edges,
        "tree_degree_sum": _tree_degree_sum,
        "committee_incidence": _committee_incidence,
        "subsets_containing_marked_element": _subsets_containing_marked_element,
        "boundary_set_subset_assembly": _subsets_containing_marked_element,
        "small_set_subset_assembly": _subsets_containing_marked_element,
        "large_set_subset_assembly": _subsets_containing_marked_element,
        "lattice_paths": _lattice_paths,
        "partition_conjugation": _partition_conjugation,
        "monomer_domino_tilings": _monomer_domino_tilings,
        "compositions_1_2_3": _compositions_1_2_3,
        "generating_function_two_coin_partitions": _two_coin_partitions,
        "minimize_max_box_load": _minimize_max_box_load,
        "turan_triangle_free_edges": _turan_triangle_free_edges,
        "max_edges_bounded_degree": _max_edges_bounded_degree,
        "some_box_at_least": _some_box_at_least,
        "duplicate_residue": _duplicate_residue,
        "force_box_at_least_k": _force_box_at_least_k,
        "complete_graph_edges": _complete_graph_edges,
        "imo_lite_combinatorics_proof": _regular_graph_edges,
        "tree_edges": _tree_edges,
        "tree_colorings": _tree_colorings,
        "perfect_matchings": _perfect_matchings,
        "three_divisibility_sets": _three_divisibility_sets,
        "derangements_inclusion_exclusion": _derangements_inclusion_exclusion,
        "rook_forbidden_diagonal": _rook_forbidden_diagonal,
    }
    handler = handlers.get(problem.problem_type)
    if handler is not None:
        family, value, details = handler(given)
        return _Result(family=family, value=value, details=details)

    stage_handler = _DEEP_STAGE_HANDLERS.get(str(problem.stage))
    if stage_handler is None:
        raise _NotApplicable()
    family, value, details = stage_handler(problem, given)
    return _Result(family=family, value=value, details=details)


def _not_divisible_count(given: str) -> tuple[str, int, tuple[str, ...]]:
    # given: "1 to {n}, exclude ÷{divisor}"
    n = _gint(given, r"1 to (\d[\d,]*)", "n")
    divisor = _gint(given, r"÷(\d[\d,]*)", "divisor")
    if divisor <= 0:
        raise _OracleRefuted(f"divisor must be positive, got {divisor}")
    _require_nonnegative(n, "n")
    return "complement_not_divisible", n - n // divisor, (f"n={n}", f"divisor={divisor}")


def _at_least_one_fixed_point(given: str) -> tuple[str, int, tuple[str, ...]]:
    # given: "perm of {n}, ≥1 fixed point"
    n = _gint(given, r"perm of (\d[\d,]*)", "n")
    _require_nonnegative(n, "n")
    total = math.factorial(n)
    deranged = _derangements(n)
    return "complement_fixed_point", total - deranged, (f"n={n}", f"derangements={deranged}")


def _named_people_not_adjacent(given: str) -> tuple[str, int, tuple[str, ...]]:
    # given: "{n} in line, A,B not adjacent"
    n = _gint(given, r"given: (\d[\d,]*) in line", "n")
    if n < 2:
        raise _OracleRefuted(f"not-adjacent lineup needs n>=2, got {n}")
    adjacent = 2 * math.factorial(n - 1)
    return "nonadjacent_named_pair", math.factorial(n) - adjacent, (f"n={n}",)


def _regular_graph_edges(given: str) -> tuple[str, int, tuple[str, ...]]:
    # dual-format: 15.2 "simple graph, {v} vertices, degree {d}" and imo_lite
    # "vertices={v}, degree={d}".
    vertices = _gint_any(given, (r"vertices=(-?\d[\d,]*)", r"(-?\d[\d,]*) vertices"), "vertices")
    degree = _gint_any(given, (r"degree=(-?\d[\d,]*)", r"degree (-?\d[\d,]*)"), "degree")
    return _regular_graph_edge_count(vertices, degree)


def _tree_degree_sum(given: str) -> tuple[str, int, tuple[str, ...]]:
    # given: "tree, {v} vertices"
    vertices = _gint(given, r"tree, (\d[\d,]*) vertices", "vertices")
    if vertices < 1:
        raise _OracleRefuted(f"tree degree sum needs vertices>=1, got {vertices}")
    return "tree_degree_sum", 2 * (vertices - 1), (f"vertices={vertices}",)


def _committee_incidence(given: str) -> tuple[str, int, tuple[str, ...]]:
    # given: "{c} committees ×{m} members, each person in {r}"
    committees = _gint(given, r"(\d[\d,]*) committees", "committees")
    members = _gint(given, r"×(\d[\d,]*) members", "members")
    rate = _gint(given, r"in (\d[\d,]*)$", "rate")
    _require_positive(committees, "committees")
    _require_positive(members, "members")
    _require_positive(rate, "rate")
    product = committees * members
    if product % rate != 0:
        raise _OracleRefuted(
            f"membership count {product} not divisible by per-person rate {rate}; population not integral"
        )
    return "committee_double_count", product // rate, (
        f"committees={committees}",
        f"members={members}",
        f"rate={rate}",
    )


def _subsets_containing_marked_element(given: str) -> tuple[str, int, tuple[str, ...]]:
    # dual-format: 15.3 "set size {n}" and aime "set_size={n}".
    n = _gint_any(given, (r"set_size=(\d[\d,]*)", r"set size (\d[\d,]*)"), "set_size")
    if n < 1:
        raise _OracleRefuted(f"marked subset count needs set_size>=1, got {n}")
    return "forced_element_subsets", 2 ** (n - 1), (f"set_size={n}",)


def _lattice_paths(given: str) -> tuple[str, int, tuple[str, ...]]:
    # given: "paths (0,0)→({r},{u}), steps R,U"
    m = re.search(r"→\((\d[\d,]*),(\d[\d,]*)\)", given)
    if m is None:
        raise _OracleUnknown(f"could not parse lattice endpoint from {given!r}")
    right = int(m.group(1).replace(",", ""))
    up = int(m.group(2).replace(",", ""))
    _require_nonnegative(right, "right")
    _require_nonnegative(up, "up")
    return "lattice_paths", math.comb(right + up, right), (f"right={right}", f"up={up}")


def _partition_conjugation(given: str) -> tuple[str, int, tuple[str, ...]]:
    # given: "partitions of {n}, ≤{m} parts"
    n = _gint(given, r"partitions of (\d[\d,]*)", "n")
    max_parts = _gint(given, r"≤(\d[\d,]*) parts", "max_parts")
    _require_nonnegative(n, "n")
    if max_parts < 1:
        raise _OracleRefuted(f"max_parts must be positive, got {max_parts}")
    return "bounded_partitions", _partitions_at_most(n, max_parts), (f"n={n}", f"max_parts={max_parts}")


def _monomer_domino_tilings(given: str) -> tuple[str, int, tuple[str, ...]]:
    # given: "1×{n} board, tiles 1×1, 1×2"
    n = _gint(given, r"1×(\d[\d,]*) board", "board_length")
    _require_nonnegative(n, "board_length")
    return "monomer_domino_tilings", _tilings(n), (f"board_length={n}",)


def _compositions_1_2_3(given: str) -> tuple[str, int, tuple[str, ...]]:
    # given: "compositions of {n}, parts 1,2,3"
    n = _gint(given, r"compositions of (\d[\d,]*)", "n")
    _require_nonnegative(n, "n")
    return "compositions_parts_123", _tribonacci(n), (f"n={n}",)


def _two_coin_partitions(given: str) -> tuple[str, int, tuple[str, ...]]:
    # given: "a+2b={n}, a,b≥0"
    n = _gint(given, r"a\+2b=(\d[\d,]*)", "n")
    _require_nonnegative(n, "n")
    return "two_coin_partitions", n // 2 + 1, (f"n={n}",)


def _minimize_max_box_load(given: str) -> tuple[str, int, tuple[str, ...]]:
    # given: "{i} objects, {b} boxes"
    objects = _gint(given, r"(\d[\d,]*) objects", "objects")
    boxes = _gint(given, r"(\d[\d,]*) boxes", "boxes")
    _require_nonnegative(objects, "objects")
    if boxes <= 0:
        raise _OracleRefuted(f"boxes must be positive, got {boxes}")
    return "pigeonhole_load_bound", math.ceil(objects / boxes), (f"objects={objects}", f"boxes={boxes}")


def _turan_triangle_free_edges(given: str) -> tuple[str, int, tuple[str, ...]]:
    # given: "{n} vertices, triangle-free simple"
    vertices = _gint(given, r"(\d[\d,]*) vertices", "vertices")
    _require_nonnegative(vertices, "vertices")
    left = vertices // 2
    return "turan_triangle_free_edges", left * (vertices - left), (f"vertices={vertices}",)


def _max_edges_bounded_degree(given: str) -> tuple[str, int, tuple[str, ...]]:
    # given: "{v} vertices, degree ≤ {d}, simple"
    vertices = _gint(given, r"(\d[\d,]*) vertices", "vertices")
    degree_cap = _gint(given, r"degree ≤ (\d[\d,]*)", "degree_cap")
    if vertices < 1:
        raise _OracleRefuted(f"vertices must be positive, got {vertices}")
    if degree_cap < 0 or degree_cap > vertices - 1:
        raise _OracleRefuted(f"degree_cap={degree_cap} incompatible with vertices={vertices}")
    return "bounded_degree_edge_max", vertices * degree_cap // 2, (f"vertices={vertices}", f"degree_cap={degree_cap}")


def _some_box_at_least(given: str) -> tuple[str, int, tuple[str, ...]]:
    # given: "{i} objects, {b} boxes"
    objects = _gint(given, r"(\d[\d,]*) objects", "objects")
    boxes = _gint(given, r"(\d[\d,]*) boxes", "boxes")
    _require_nonnegative(objects, "objects")
    if boxes <= 0:
        raise _OracleRefuted(f"boxes must be positive, got {boxes}")
    return "pigeonhole_guaranteed_load", math.ceil(objects / boxes), (f"objects={objects}", f"boxes={boxes}")


def _duplicate_residue(given: str) -> tuple[str, int, tuple[str, ...]]:
    # given: "mod {m}, force duplicate residue" (computed threshold m+1)
    modulus = _gint(given, r"mod (\d[\d,]*)", "modulus")
    if modulus < 1:
        raise _OracleRefuted(f"residue-class count must be positive, got {modulus}")
    return "duplicate_residue_threshold", modulus + 1, (f"modulus={modulus}",)


def _force_box_at_least_k(given: str) -> tuple[str, int, tuple[str, ...]]:
    # given: "{b} boxes, force ≥ {k} in one" (b·(k−1)+1)
    boxes = _gint(given, r"(\d[\d,]*) boxes", "boxes")
    target = _gint(given, r"≥ (\d[\d,]*) in one", "target")
    if boxes < 1:
        raise _OracleRefuted(f"boxes must be positive, got {boxes}")
    if target < 1:
        raise _OracleRefuted(f"target load must be positive, got {target}")
    return "generalized_pigeonhole_threshold", boxes * (target - 1) + 1, (f"boxes={boxes}", f"target={target}")


def _complete_graph_edges(given: str) -> tuple[str, int, tuple[str, ...]]:
    # given: "{n} players, 1 game per pair"
    vertices = _gint(given, r"(\d[\d,]*) players", "players")
    _require_nonnegative(vertices, "players")
    return "complete_graph_edges", vertices * (vertices - 1) // 2, (f"vertices={vertices}",)


def _tree_edges(given: str) -> tuple[str, int, tuple[str, ...]]:
    # given: "tree, {n} vertices"
    vertices = _gint(given, r"tree, (\d[\d,]*) vertices", "vertices")
    if vertices < 1:
        raise _OracleRefuted(f"tree edge count needs vertices>=1, got {vertices}")
    return "tree_edges", vertices - 1, (f"vertices={vertices}",)


def _tree_colorings(given: str) -> tuple[str, int, tuple[str, ...]]:
    # given: "tree, {v} vertices, {c} colors"
    vertices = _gint(given, r"(\d[\d,]*) vertices", "vertices")
    colors = _gint(given, r"(\d[\d,]*) colors", "colors")
    if vertices < 1:
        raise _OracleRefuted(f"tree coloring count needs vertices>=1, got {vertices}")
    _require_nonnegative(colors, "colors")
    return "tree_colorings", colors * ((colors - 1) ** (vertices - 1)), (f"vertices={vertices}", f"colors={colors}")


def _perfect_matchings(given: str) -> tuple[str, int, tuple[str, ...]]:
    # given: "{2p} vertices, split into pairs"
    vertices = _gint(given, r"(\d[\d,]*) vertices", "vertices")
    _require_nonnegative(vertices, "vertices")
    if vertices % 2:
        raise _OracleRefuted(f"perfect matching count needs even vertices, got {vertices}")
    pairs = vertices // 2
    value = math.factorial(vertices) // ((2 ** pairs) * math.factorial(pairs))
    return "perfect_matchings", value, (f"vertices={vertices}",)


def _three_divisibility_sets(given: str) -> tuple[str, int, tuple[str, ...]]:
    # given: "1 to {n}, divisors {a},{b},{c}"
    n = _gint(given, r"1 to (\d[\d,]*)", "n")
    m = re.search(r"divisors (\d+),(\d+),(\d+)", given)
    if m is None:
        raise _OracleUnknown(f"could not parse divisor triple from {given!r}")
    a, b, c = (int(g) for g in m.groups())
    _require_nonnegative(n, "n")
    for name, value in (("a", a), ("b", b), ("c", c)):
        if value <= 0:
            raise _OracleRefuted(f"divisor {name} must be positive, got {value}")
    value = sum(1 for item in range(1, n + 1) if item % a == 0 or item % b == 0 or item % c == 0)
    return "three_set_inclusion_exclusion", value, (f"n={n}", f"sets={a},{b},{c}")


def _derangements_inclusion_exclusion(given: str) -> tuple[str, int, tuple[str, ...]]:
    # given: "{n} objects, no fixed point"
    n = _gint(given, r"(\d[\d,]*) objects", "n")
    _require_nonnegative(n, "n")
    return "derangements_inclusion_exclusion", _derangements(n), (f"n={n}",)


def _rook_forbidden_diagonal(given: str) -> tuple[str, int, tuple[str, ...]]:
    # given: "{n} positions, {f} forbidden diagonal"
    n = _gint(given, r"(\d[\d,]*) positions", "n")
    forbidden = _gint(given, r"(\d[\d,]*) forbidden", "forbidden_diagonal_cells")
    _require_nonnegative(n, "n")
    if forbidden < 0 or forbidden > n:
        raise _OracleRefuted(f"forbidden_diagonal_cells={forbidden} incompatible with n={n}")
    value = sum(((-1) ** k) * math.comb(forbidden, k) * math.factorial(n - k) for k in range(forbidden + 1))
    return "rook_inclusion_exclusion", value, (f"n={n}", f"forbidden={forbidden}")


# 2026-07-19 grammar rewrite (band A): 15.10-18 emit concrete word data (no n=/k=).
# The silent min(n,10)/min(n,20) CLAMPS are DELETED — these recompute from the honest
# sampled data and refute out-of-range claims instead of mirroring a clamp.
def _dint(pattern: str, given: str, field: str) -> int:
    m = re.search(pattern, given)
    if m is None:
        raise _OracleUnknown(f"could not parse {field} from {given!r}")
    return int(m.group(1))


def _deep_restricted_permutations(problem: Problem, given: str) -> tuple[str, int, tuple[str, ...]]:
    n = _dint(r"(\d+) runners", given, "runners")
    value = 1 if n == 0 else math.factorial(n) - math.factorial(n - 1)
    return "restricted_one_forbidden_position", value, (f"stage={problem.stage}", f"n={n}")


def _deep_derangements(problem: Problem, given: str) -> tuple[str, int, tuple[str, ...]]:
    n = _dint(r"(\d+) letters", given, "letters")
    return "derangement_recurrence", _derangements(n), (f"stage={problem.stage}", f"n={n}")


def _deep_stars_bars(problem: Problem, given: str) -> tuple[str, int, tuple[str, ...]]:
    if "0 boxes" in given:
        total = _dint(r"summing to (\d+)", given, "total")
        return "stars_and_bars", (1 if total == 0 else 0), (f"stage={problem.stage}", f"total={total}", "boxes=0")
    lhs = re.search(r"given: ([a-e+]+)=", given)
    total_m = re.search(r"=(\d+)", given)
    if lhs is None or total_m is None:
        raise _OracleUnknown(f"stars-and-bars data not parseable from {given!r}")
    boxes = lhs.group(1).count("+") + 1
    total = int(total_m.group(1))
    value = _stars(total, boxes)
    bound_m = re.search(r"≤(\d+)", given) or re.search(r"<=(\d+)", given)
    if bound_m is not None:
        over = total - (int(bound_m.group(1)) + 1)
        if over >= 0:
            value -= _stars(over, boxes)
    return "stars_and_bars", value, (f"stage={problem.stage}", f"total={total}", f"boxes={boxes}")


def _deep_catalan(problem: Problem, given: str) -> tuple[str, int, tuple[str, ...]]:
    n = _dint(r"(\d+) up", given, "up-steps")
    return "catalan_recurrence", _catalan(n), (f"stage={problem.stage}", f"n={n}")


def _deep_generating_function(problem: Problem, given: str) -> tuple[str, int, tuple[str, ...]]:
    n = _dint(r"x\^(\d+)", given, "coefficient index")
    k = _dint(r"\(1−x\)\^\(−(\d+)\)", given.replace("-", "−"), "negative power")
    return "generating_function_coefficient", _stars(n, k), (f"stage={problem.stage}", f"n={n}", f"k={k}")


def _deep_expectation(problem: Problem, given: str) -> tuple[str, int, tuple[str, ...]]:
    if "permutation" in given:
        return "expectation_linearity", 1, (f"stage={problem.stage}", "expected_fixed_points")
    if "dice" in given:
        n = _dint(r"(\d+) dice", given, "dice")
        if n % 6 != 0:
            raise _OracleRefuted(f"expected dice count divisible by 6, got {n}")
        return "expectation_linearity", n // 6, (f"stage={problem.stage}", f"dice={n}")
    n = _dint(r"(\d+) coins", given, "coins")
    if n % 2 != 0:
        raise _OracleRefuted(f"expected coin count even, got {n}")
    return "expectation_linearity", n // 2, (f"stage={problem.stage}", f"coins={n}")


def _deep_graph_degree(problem: Problem, given: str) -> tuple[str, int, tuple[str, ...]]:
    vertices = _dint(r"(\d+) vertices", given, "vertices")
    degree = _dint(r"degree (\d+)", given, "degree")
    if degree > vertices - 1:
        raise _OracleRefuted(f"degree {degree} exceeds vertices-1={vertices - 1}")
    if (vertices * degree) % 2 != 0:
        raise _OracleRefuted(f"odd degree sum {vertices * degree}; no simple graph")
    return "regular_graph_edges", vertices * degree // 2, (f"stage={problem.stage}", f"vertices={vertices}", f"degree={degree}")


def _deep_tree_degree_sum_15_17(problem: Problem, given: str) -> tuple[str, int, tuple[str, ...]]:
    n = _dint(r"tree, (\d+) vertices", given, "vertices")
    return "tree_degree_sum", 2 * (n - 1), (f"stage={problem.stage}", f"vertices={n}")


def _deep_extremal_pairs(problem: Problem, given: str) -> tuple[str, int, tuple[str, ...]]:
    n = _dint(r"(\d+) points", given, "points")
    return "disjoint_pair_witness", n // 2, (f"stage={problem.stage}", f"n={n}")


def _deep_rook_board(problem: Problem, given: str) -> tuple[str, int, tuple[str, ...]]:
    n = _required_int(given, "n")
    _require_nonnegative(n, "n")
    if n > 8:
        raise _OracleRefuted(f"stage 20.1 exact rook oracle expects n<=8, got {n}")
    return "rook_board_permutations", math.factorial(n), (f"stage={problem.stage}", f"n={n}")


def _deep_burnside(problem: Problem, given: str) -> tuple[str, int, tuple[str, ...]]:
    n = _required_int(given, "n")
    colors = _required_int(given, "colors")
    length = 8 if str(problem.stage) == "20.2" else 6
    length = max(1, min(n, length))
    _require_positive(colors, "colors")
    return "cycle_orbit_colorings", _cycle_colorings(colors, length), (
        f"stage={problem.stage}",
        f"length={length}",
        f"colors={colors}",
    )


def _deep_cycle_coloring(problem: Problem, given: str) -> tuple[str, int, tuple[str, ...]]:
    n = _required_int(given, "n")
    colors = _required_int(given, "colors")
    length = max(1, min(n, 12))
    _require_positive(colors, "colors")
    value = 0 if colors == 1 and length > 1 else (colors - 1) ** length + (colors - 1) * ((-1) ** length)
    return "cycle_proper_colorings", value, (f"stage={problem.stage}", f"length={length}", f"colors={colors}")


def _deep_hall_lite(problem: Problem, given: str) -> tuple[str, int, tuple[str, ...]]:
    n = _required_int(given, "n")
    colors = _required_int(given, "colors")
    left = max(1, min(n, 6))
    right = max(1, min(colors, 6))
    return "hall_lite_feasibility", int(left <= right), (f"stage={problem.stage}", f"left={left}", f"right={right}")


def _deep_tree_degree_sum(problem: Problem, given: str) -> tuple[str, int, tuple[str, ...]]:
    n = _required_int(given, "n")
    vertices = max(1, n)
    return "tree_degree_sum", 2 * (vertices - 1), (f"stage={problem.stage}", f"vertices={vertices}")


def _deep_ramsey_seed(problem: Problem, given: str) -> tuple[str, int, tuple[str, ...]]:
    return "ramsey_r3_3_seed", 6, (f"stage={problem.stage}",)


def _deep_generating_functions_ii(problem: Problem, given: str) -> tuple[str, int, tuple[str, ...]]:
    total = min(_required_int(given, "n"), 20)
    colors = max(1, _required_int(given, "colors"))
    _require_nonnegative(total, "n")
    return "generating_functions_ii_coefficient", _stars(total, colors), (
        f"stage={problem.stage}",
        f"total={total}",
        f"colors={colors}",
    )


def _deep_probabilistic_seed(problem: Problem, given: str) -> tuple[str, int, tuple[str, ...]]:
    colors = _required_int(given, "colors")
    return "probabilistic_method_expectation_seed", max(0, colors - 1), (f"stage={problem.stage}", f"colors={colors}")


def _deep_extremal_proof(problem: Problem, given: str) -> tuple[str, int, tuple[str, ...]]:
    n = _required_int(given, "n")
    vertices = max(1, n)
    return "extremal_tree_witness", vertices - 1, (f"stage={problem.stage}", f"vertices={vertices}")


def _deep_invariant_coloring(problem: Problem, given: str) -> tuple[str, int, tuple[str, ...]]:
    n = _required_int(given, "n")
    _require_nonnegative(n, "n")
    return "parity_coloring_invariant", n % 2, (f"stage={problem.stage}", f"n={n}")


def _deep_partitions_q(problem: Problem, given: str) -> tuple[str, int, tuple[str, ...]]:
    total = min(_required_int(given, "n"), 20)
    _require_nonnegative(total, "n")
    return "distinct_odd_partition_count", _distinct_partitions(total), (f"stage={problem.stage}", f"total={total}")


def _deep_catalan_reflection(problem: Problem, given: str) -> tuple[str, int, tuple[str, ...]]:
    total = min(_required_int(given, "n"), 10)
    _require_nonnegative(total, "n")
    return "catalan_reflection", _catalan(total), (f"stage={problem.stage}", f"n={total}")


def _deep_bijection_construction(problem: Problem, given: str) -> tuple[str, int, tuple[str, ...]]:
    n = _required_int(given, "n")
    colors = _required_int(given, "colors")
    _require_nonnegative(n, "n")
    _require_nonnegative(colors, "colors")
    value = math.comb(n, colors) if colors <= n else 0
    return "binomial_bijection", value, (f"stage={problem.stage}", f"n={n}", f"colors={colors}")


def _deep_multi_lemma_count(problem: Problem, given: str) -> tuple[str, int, tuple[str, ...]]:
    n = _required_int(given, "n")
    value = max(1, min(n, 10))
    return "finite_interval_count", value, (f"stage={problem.stage}", f"n={n}", f"interval=1..{value}")


def _capstone_regular_graph_edges(problem: Problem, given: str) -> tuple[str, int, tuple[str, ...]]:
    vertices = _required_int(given, "vertices")
    degree = _required_int(given, "degree")
    family, value, details = _regular_graph_edge_count(vertices, degree)
    return family, value, (f"stage={problem.stage}", *details)


_DEEP_STAGE_HANDLERS: dict[str, Callable[[Problem, str], tuple[str, int, tuple[str, ...]]]] = {
    "15.10": _deep_restricted_permutations,
    "15.11": _deep_derangements,
    "15.12": _deep_stars_bars,
    "15.13": _deep_catalan,
    "15.14": _deep_generating_function,
    "15.15": _deep_expectation,
    "15.16": _deep_graph_degree,
    "15.17": _deep_tree_degree_sum_15_17,
    "15.18": _deep_extremal_pairs,
    "20.1": _deep_rook_board,
    "20.2": _deep_burnside,
    "20.3": _deep_burnside,
    "20.4": _deep_cycle_coloring,
    "20.5": _deep_hall_lite,
    "20.6": _deep_tree_degree_sum,
    "20.7": _deep_ramsey_seed,
    "20.8": _deep_generating_functions_ii,
    "20.9": _deep_partitions_q,
    "20.10": _deep_catalan_reflection,
    "20.11": _deep_probabilistic_seed,
    "20.12": _deep_extremal_proof,
    "20.13": _deep_invariant_coloring,
    "20.14": _deep_bijection_construction,
    "20.15": _deep_multi_lemma_count,
    "28.6": _capstone_regular_graph_edges,
}


def _regular_graph_edge_count(vertices: int, degree: int) -> tuple[str, int, tuple[str, ...]]:
    if vertices < 0:
        raise _OracleRefuted(f"vertices must be nonnegative, got {vertices}")
    max_degree = max(0, vertices - 1)
    if degree < 0 or degree > max_degree:
        raise _OracleRefuted(f"degree={degree} incompatible with vertices={vertices}")
    if (vertices * degree) % 2:
        raise _OracleRefuted(f"regular graph degree sum is odd: vertices={vertices}, degree={degree}")
    return "regular_graph_edges", vertices * degree // 2, (f"vertices={vertices}", f"degree={degree}")


def _lines(problem: Problem) -> tuple[str, ...]:
    return tuple(step.content.strip() for step in problem.steps)


def _line_with_prefix(lines: tuple[str, ...], prefix: str) -> str | None:
    for line in lines:
        if line.startswith(prefix):
            return line
    return None


def _required_int(text: str, key: str) -> int:
    match = re.search(rf"(?<![A-Za-z0-9_]){re.escape(key)}=({_INT_RE})(?![A-Za-z0-9_])", text)
    if match is None:
        raise _OracleUnknown(f"missing integer field {key!r}")
    return int(match.group(1).replace(",", ""))


def _parse_answer_int(answer: str) -> int | None:
    text = answer.strip().replace(",", "")
    if not re.fullmatch(r"-?\d+", text):
        return None
    return int(text)


def _require_nonnegative(value: int, name: str) -> None:
    if value < 0:
        raise _OracleRefuted(f"{name} must be nonnegative, got {value}")


def _require_positive(value: int, name: str) -> None:
    if value <= 0:
        raise _OracleRefuted(f"{name} must be positive, got {value}")


def _has_exact_leaf(problem: Problem, value: int) -> bool:
    value_texts = {str(value), f"{value:,}"}
    for line in _lines(problem):
        if not line.startswith(_C2_LEAF_PREFIXES):
            continue
        normalized = line.replace(",", "")
        if any(text in line or text.replace(",", "") in normalized for text in value_texts):
            return True
    return False


def _has_decision_leaf(problem: Problem, expected: str) -> bool:
    for line in _lines(problem):
        if not line.startswith(("check:", "bound:", "invariant:")):
            continue
        lowered = line.lower()
        if expected in lowered:
            return True
    return False


def _bind_exact_count_leaf(
    problem: Problem,
    family: str,
    details: tuple[str, ...],
) -> tuple[str, ...]:
    leaf = _semantic_exact_count_leaf(problem, family)
    if leaf is None:
        return details
    return (*details, f"certifies_leaf={leaf}")


def _bind_interval_cardinality_leaf(problem: Problem, expected_value: int) -> tuple[str, ...]:
    valid: list[tuple[str, int, int, int]] = []
    for line in _lines(problem):
        match = re.fullmatch(r"(?:lemma|prove_leaf):\s+([A-Z][A-Za-z0-9_]*)\b(.*)", line)
        if match is None:
            continue
        leaf, body = match.groups()
        if "finite interval representation" not in body:
            continue
        lower = _required_int(body, "lower")
        upper = _required_int(body, "upper")
        cardinality = _required_int(body, "cardinality")
        if upper < lower:
            continue
        if upper - lower + 1 == cardinality == expected_value:
            valid.append((leaf, lower, upper, cardinality))
    unique = tuple(dict.fromkeys(valid))
    if len(unique) != 1:
        return ()
    leaf, lower, upper, cardinality = unique[0]
    return (
        f"lower={lower}",
        f"upper={upper}",
        f"cardinality={cardinality}",
        f"certifies_leaf={leaf}",
    )


def _semantic_exact_count_leaf(problem: Problem, family: str) -> str | None:
    candidates: list[str] = []
    for line in _lines(problem):
        match = re.fullmatch(r"(?:lemma|prove_leaf):\s+([A-Za-z]\w*)\b(.*)", line)
        if match is None:
            continue
        leaf, body = match.groups()
        if _semantic_leaf_matches_family(body.lower(), family):
            candidates.append(leaf)

    unique = tuple(dict.fromkeys(candidates))
    if len(unique) != 1:
        return None
    return unique[0]


def _semantic_leaf_matches_family(body: str, family: str) -> bool:
    if family == "forced_element_subsets":
        return "subset" in body and (
            "independent choice" in body
            or "independent choices" in body
            or "forced" in body
            or "marked" in body
        )
    if family == "regular_graph_edges":
        return "regular graph" in body and (
            "edge count" in body
            or "degree sum" in body
        )
    if family == "finite_interval_count":
        return "finite interval count" in body
    return False


def _derangements(n: int) -> int:
    if n == 0:
        return 1
    if n == 1:
        return 0
    previous, current = 1, 0
    for k in range(2, n + 1):
        previous, current = current, (k - 1) * (previous + current)
    return current


def _tilings(n: int) -> int:
    previous, current = 1, 1
    for _ in range(n):
        previous, current = current, previous + current
    return previous


def _tribonacci(n: int) -> int:
    """Compositions of n into parts {1,2,3}: C(0)=1, C(1)=1, C(2)=2."""
    vals = [1, 1, 2]
    if n < 3:
        return vals[n]
    for k in range(3, n + 1):
        vals.append(vals[k - 1] + vals[k - 2] + vals[k - 3])
    return vals[n]


def _partitions_at_most(n: int, max_parts: int) -> int:
    dp = [[0] * (max_parts + 1) for _ in range(n + 1)]
    dp[0] = [1] * (max_parts + 1)
    for total in range(1, n + 1):
        for largest in range(1, max_parts + 1):
            without_largest = dp[total][largest - 1]
            with_largest = dp[total - largest][largest] if total >= largest else 0
            dp[total][largest] = without_largest + with_largest
    return dp[n][max_parts]


def _distinct_partitions(total: int) -> int:
    if total < 0:
        return 0
    dp = [0] * (total + 1)
    dp[0] = 1
    for part in range(1, total + 1):
        for value in range(total, part - 1, -1):
            dp[value] += dp[value - part]
    return dp[total]


def _catalan(n: int) -> int:
    return math.comb(2 * n, n) // (n + 1)


def _stars(total: int, boxes: int) -> int:
    if boxes <= 0:
        raise _OracleRefuted(f"boxes must be positive, got {boxes}")
    return math.comb(total + boxes - 1, boxes - 1)


def _cycle_colorings(colors: int, length: int) -> int:
    total_fixed = sum(colors ** math.gcd(length, rotation) for rotation in range(length))
    return total_fixed // length
