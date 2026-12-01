"""Bands 81-84 sibling stages (topology lite, category lite, cross-domain
synthesis II, broad proof capstone). SIB-71-W81, per
``docs/specs/02-track-b-curriculum-and-rl/traces/QUESTIONS-71-84.md`` §6-§8.

All 34 old stages get a sibling. Most reuse the parent's certified builder
and checks unchanged (``beside_of`` set, no ``build=``): the "NEW" tag some
carried in the measurement note turned out to mean "state the claim/quantity
the checks already carry", not "the checks lack the data" (see the per-stage
comments for 84.3/84.4/84.7, the three the note flagged hardest). Three draw a
NEW instance because the parent check cannot carry an honest answer: 81.12
(below), 81.15 (the parent certifies only |T_X|=|T_Y|, not a homeomorphism)
and 82.16 (the parent 82.8 draws 82.5's instance seed for seed and checks no
identity). Their ops are certified in ``certification/oracles/_ops_siblings.py``.

Two D-16 (wording-predicts-verdict) traps found while building this file, both
from a check-level ``kind`` field that is 1:1 with the verdict:

* 81.3 (connectedness): an interval and a finite point set look different in
  ANY honest wording. Fixed by describing BOTH as a union of closed blocks
  (a point is the degenerate block ``[p,p]``) -- the connected branch is
  always split at its own midpoint into 2 (occasionally 3) touching blocks,
  so the masked template overlaps the disconnected branch's block count
  instead of being a structural tell.
* 81.4 (compactness): the PARENT's own instance mix ties "finite set" to
  compact and "the interval (0,1)" to not_compact 100% of the time, and no
  honest wording of THAT instance erases the tie. Registering 81.12 as
  ``shape="VAL"`` to dodge the D-16 gate (an earlier version of this file)
  was theater, not a fix (SIB-71 review note, 2026-09-26): the gate was later
  made shape-agnostic specifically because a declared shape must not be able
  to skip it. The real fix is a NEW instance (``build=``): 81.12 now draws its
  own bounded interval S=[lo,hi]/(lo,hi)/[lo,hi)/(lo,hi] with the two endpoint
  brackets drawn independently (compact iff both closed, Heine-Borel), so the
  question is one fixed sentence for every draw ("a bounded interval, brackets
  mark which endpoints are included") and the verdict is a real ~50/50 split
  the model must read off the brackets, not off which kind of set it is. Op
  ``interval_compact`` in ``_ops_siblings.py``; renderer below.

84.2's answer drops the theorem name (``applies``/``blocked`` only, not
``rolle_applies``): the name is already pinned by the disclosed precondition
set, and keeping it in the answer made every ledger its own masked template
with only 2 of the stage's 18 name-verdicts, failing the same D-16 gate for a
reason that has nothing to do with a real tell.
"""
from __future__ import annotations

import itertools
import random
from fractions import Fraction
from typing import Optional, Sequence

from olympiad_data.generators.verified_goal_siblings_base import (
    LABEL_SEP, Ask, find_check, grp, rat, sibling,
)
from olympiad_data.generators.verified_goal_steps import renders
from olympiad_data.generators.verified_goal_steps_c4 import _HYPOTHESIS, _INDUCTION, _induction_value

__all__: list[str] = []


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------


def _ops(checks: Sequence[dict], op: str) -> list[dict]:
    """Every check of one op, in payload order (some ops occur >1x per stage)."""
    return [c for c in checks if isinstance(c, dict) and c.get("op") == op]


def _lbl(value) -> str:
    """A finite-set element label, exactly as the shared renderer prints it."""
    if isinstance(value, (list, tuple)):
        return "(" + ",".join(_lbl(v) for v in value) + ")"
    return str(value)


def _maptext(rows) -> str:
    """``0↦y1,1↦y0`` -- a finite function already in ``_fn``'s ``[[k,v],...]`` form."""
    return ",".join(f"{_lbl(row[0])}↦{_lbl(row[1])}" for row in rows or [])


def _frac(pair) -> Fraction:
    if isinstance(pair, (list, tuple)):
        return Fraction(int(pair[0]), int(pair[1]))
    return Fraction(int(pair))


def _glist(values) -> str:
    return "[" + ", ".join(grp(int(v)) for v in values) + "]"


# ===========================================================================
# Band 81 -- topology of spaces lite
# ===========================================================================


@sibling("81.9", "81.1", "VERD", inputs={"metric_axioms_table": ("points", "d")})
def _ask_81_9(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "metric_axioms_table")
    points = list(c["points"])
    pairs = ", ".join(f"d({a},{b})={grp(int(_frac(v)))}" for a, b, v in c["d"])
    is_metric = bool(c["is_metric"])
    return Ask(
        question=(f"Points {points[0]}..{points[-1]} with distances {pairs}. "
                   f"Decide whether d is a metric on these points. Answer metric or not_metric."),
        given=pairs,
        goal="d metric?",
        answer="metric" if is_metric else "not_metric",
    )


@sibling("81.10", "81.2", "VAL",
         inputs={"ball_membership": ("kind", "points", "d", "center", "radius", "open")})
def _ask_81_10(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "ball_membership")
    open_ball = bool(c["open"])
    kind_word = "open" if open_ball else "closed"
    # The question asks |B∩P| (how many of the listed points P lie in B) and the
    # answer is that count, bare, in both kinds. It used to answer `inside=k/n`, a
    # fraction the question never asked for (COV-C, 2026-09-27). One answer
    # template for both kinds keeps the fix for the earlier D-16 defect (the kind,
    # visible in the wording, used to pick the answer template too). The count is
    # the number of `∈B` lines the shared renderer writes, one per point.
    if c["kind"] == "real_line":
        center, radius = _frac(c["center"]), _frac(c["radius"])
        xs = [center, center + radius, center - radius, center + radius + 1, center + radius / 2]
        inside = sum(1 for x in xs if (abs(x - center) < radius if open_ball else abs(x - center) <= radius))
        p_txt = "{" + ", ".join(rat(x) for x in xs) + "}"
        given = f"center={rat(center)}, radius={rat(radius)}, {kind_word}, P={p_txt}"
        question = (f"On the real line, let B be the {kind_word} ball of radius {rat(radius)} "
                    f"centered at {rat(center)}, and P={p_txt}. Find |B∩P|, the number of points "
                    f"of P that lie in B.")
    else:
        points = list(c["points"])
        gaps = ", ".join(f"d({a},{b})={grp(int(_frac(v)))}" for a, b, v in c["d"])
        center = c["center"]
        inside = len(c["members"])
        p_txt = "{" + ", ".join(str(p) for p in points) + "}"
        given = f"P={p_txt}, {gaps}, center={center}, radius={rat(_frac(c['radius']))}, {kind_word}"
        question = (f"Finite metric space P={p_txt} with {gaps}. Let B be the {kind_word} ball of "
                    f"radius {rat(_frac(c['radius']))} centered at {center}. Find |B∩P|, the number "
                    f"of points of P that lie in B.")
    return Ask(question=question, given=given, goal="|B∩P|", answer=grp(inside))


def _split_blocks(lo: Fraction, hi: Fraction) -> list[tuple[Fraction, Fraction]]:
    span = hi - lo
    if span == 0:
        return [(lo, hi)]
    nsplit = 3 if int(span.numerator) % 3 == 0 else 2
    cuts = [lo + span * Fraction(k, nsplit) for k in range(nsplit + 1)]
    return [(cuts[i], cuts[i + 1]) for i in range(nsplit)]


@sibling("81.11", "81.3", "VERD",
         inputs={"subspace_separation": ("kind", "lo", "hi", "X")})
def _ask_81_11(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "subspace_separation")
    if c["kind"] == "interval":
        lo, hi = _frac(c["lo"]), _frac(c["hi"])
        blocks = _split_blocks(lo, hi)
    else:
        pts = [_frac(x) for x in c["X"]]
        blocks = [(p, p) for p in pts]
    text = "∪".join(f"[{rat(a)},{rat(b)}]" for a, b in blocks)
    connected = bool(c["connected"])
    return Ask(
        question=(f"X={text} (a subset of ℝ, subspace topology). Decide whether X is connected. "
                  f"Answer connected or disconnected."),
        given=f"X={text}",
        goal="S connected?",
        answer="connected" if connected else "disconnected",
    )


def _build_81_12(rng: random.Random) -> tuple[list[dict], str]:
    lo = rng.randint(-9, 9)
    hi = lo + rng.randint(1, 12)
    if rng.random() < 0.5:
        left_closed, right_closed = True, True  # compact half
    else:
        left_closed, right_closed = rng.choice([(True, False), (False, True), (False, False)])
    compact = left_closed and right_closed
    check = {"op": "interval_compact", "lo": lo, "hi": hi,
             "left_closed": left_closed, "right_closed": right_closed, "compact": compact}
    return [check], ("compact" if compact else "not_compact")


def _bracket_txt(lo: int, hi: int, left_closed: bool, right_closed: bool) -> str:
    return f"{'[' if left_closed else '('}{grp(lo)},{grp(hi)}{']' if right_closed else ')'}"


@renders("interval_compact", goal="S compact?")
def _render_interval_compact(c: dict) -> tuple[str, ...]:
    lo, hi = int(c["lo"]), int(c["hi"])
    left_closed, right_closed = bool(c["left_closed"]), bool(c["right_closed"])
    return (
        f"fact: S={_bracket_txt(lo, hi, left_closed, right_closed)} bounded",
        f"gate: closed(S)⇔left_closed∧right_closed",
        f"eval: left_closed={1 if left_closed else 0}, right_closed={1 if right_closed else 0}",
    )


@sibling("81.12", "81.4", "VERD", build=_build_81_12,
         inputs={"interval_compact": ("lo", "hi", "left_closed", "right_closed")})
def _ask_81_12(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "interval_compact")
    lo, hi = int(c["lo"]), int(c["hi"])
    left_closed, right_closed = bool(c["left_closed"]), bool(c["right_closed"])
    text = _bracket_txt(lo, hi, left_closed, right_closed)
    return Ask(
        question=(f"S={text}⊂ℝ, a bounded interval (brackets mark which endpoints are included). "
                  f"Decide whether S is compact. Answer compact or not_compact."),
        given=f"S={text}",
        goal="S compact?",
        answer="compact" if bool(c["compact"]) else "not_compact",
    )


@sibling("81.13", "81.5", "VERD",
         inputs={"preimage_open_gate": ("X", "Y", "opens_X", "opens_Y", "f_table")})
def _ask_81_13(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "preimage_open_gate")

    def family(sets) -> str:
        return "⟨" + ",".join(("{" + ",".join(str(x) for x in s) + "}") if s else "∅" for s in sets) + "⟩"

    tx, ty = family(c["opens_X"]), family(c["opens_Y"])
    fmap = _maptext(c["f_table"])
    return Ask(
        question=(f"T_X={tx}; T_Y={ty}; f={{{fmap}}}. Decide whether f:X→Y is continuous "
                  f"(every preimage of an open set of Y is open in X). Answer continuous or discontinuous."),
        given=f"T_X={tx}; T_Y={ty}; f={{{fmap}}}",
        goal="f⁻¹(U)∈T ∀U?",
        answer="continuous" if bool(c["continuous"]) else "discontinuous",
    )


@sibling("81.14", "81.6", "VERD", inputs={"bfs_frontiers": ("edges", "start")})
def _ask_81_14(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "bfs_frontiers")
    edges = c["edges"]
    n = max(v for e in edges for v in e) + 1
    start = int(c["start"])
    edge_txt = ";".join(f"{u}-{v}" for u, v in edges)
    reachable = set(c["reachable"])
    connected = reachable == set(range(n))
    return Ask(
        question=(f"Graph on vertices 0..{n - 1}, edges={edge_txt} (undirected). Decide whether every "
                  f"vertex is reachable from vertex {start} by a path. Answer path_connected or disconnected."),
        given=f"graph 0..{n - 1}, edges={edge_txt}, root={start}",
        goal="reach(s)=V?",
        answer="path_connected" if connected else "disconnected",
    )


# 81.15 beside 81.7 (NEW instance). The question asks whether X and Y are
# homeomorphic. The first version answered from the parent's check alone,
# |T_X|=|T_Y|, which is necessary and not sufficient: 57/200 draws said
# "possible" for a pair no bijection carries onto each other (COV-C s8: {0} is
# open in X, no single point is open in Y, both have 3 open sets). The parent
# check cannot carry the answer, so this stage draws its own pair on P={0,1,2}
# and the op `finite_homeomorphism` (oracle in `_ops_siblings.py`) recomputes the
# verdict by brute force over all 6 bijections.
#
# The draw is 1/2 homeomorphic (T_Y = sigma(T_X) for a random sigma), 7/20 equal
# open-set counts but not homeomorphic, 3/20 different counts, so the count gate
# (the parent's invariant, kept as the first step) decides only a minority of
# the negatives and the bijection search is what the stage teaches.


def _all_topologies_on(points: tuple[int, ...]) -> tuple[tuple[frozenset, ...], ...]:
    """Every topology on ``points``, each as its open sets in canonical order (size, then elements)."""
    space = frozenset(points)
    proper = [frozenset(c) for r in range(1, len(points)) for c in itertools.combinations(points, r)]
    found = []
    for mask in range(1 << len(proper)):
        family = {frozenset(), space} | {proper[i] for i in range(len(proper)) if mask >> i & 1}
        if all(u | v in family and u & v in family for u in family for v in family):
            found.append(tuple(sorted(family, key=lambda u: (len(u), sorted(u)))))
    return tuple(found)


_POINTS_81_15 = (0, 1, 2)
_TOPOLOGIES_81_15 = _all_topologies_on(_POINTS_81_15)


def _image(sigma: Sequence[int], family) -> frozenset:
    return frozenset(frozenset(sigma[x] for x in u) for u in family)


def _homeomorphic(tx, ty) -> bool:
    return any(_image(s, tx) == frozenset(ty) for s in itertools.permutations(_POINTS_81_15))


def _open_lists(family) -> list[list[int]]:
    return [sorted(u) for u in family]


def _build_81_15(rng: random.Random) -> tuple[list[dict], str]:
    lane = rng.random()
    tx = rng.choice(_TOPOLOGIES_81_15)
    if lane < 0.5:
        sigma = list(_POINTS_81_15)
        rng.shuffle(sigma)
        image = _image(sigma, tx)
        ty = next(t for t in _TOPOLOGIES_81_15 if frozenset(t) == image)
    else:
        same_count = lane < 0.85
        pool = [t for t in _TOPOLOGIES_81_15
                if (len(t) == len(tx)) is same_count and not _homeomorphic(tx, t)]
        while not pool:  # tx has no equal-count non-homeomorphic partner (indiscrete, discrete)
            tx = rng.choice(_TOPOLOGIES_81_15)
            pool = [t for t in _TOPOLOGIES_81_15
                    if (len(t) == len(tx)) is same_count and not _homeomorphic(tx, t)]
        ty = rng.choice(pool)
    first = next((list(s) for s in itertools.permutations(_POINTS_81_15)
                  if _image(s, tx) == frozenset(ty)), None)
    check = {"op": "finite_homeomorphism", "points": list(_POINTS_81_15),
             "opens_x": _open_lists(tx), "opens_y": _open_lists(ty),
             "count_x": len(tx), "count_y": len(ty),
             "homeomorphic": first is not None, "sigma": first}
    return [check], ("homeomorphic" if first is not None else "not_homeomorphic")


def _fam(sets) -> str:
    return "⟨" + ",".join(("{" + ",".join(str(x) for x in u) + "}") if u else "∅" for u in sets) + "⟩"


def _pset(u) -> str:
    return "{" + ",".join(str(x) for x in sorted(u)) + "}" if u else "∅"


@renders("finite_homeomorphism", goal="X≅Y?")
def _render_finite_homeomorphism(c: dict) -> tuple[str, ...]:
    """Count gate first (X≅Y ⇒ |T_X|=|T_Y|), then the bijections of P in lexicographic
    order: each failing σ shows the first open set of T_X (listed order) whose image is
    not open in Y; the first σ that carries T_X onto T_Y stops the search."""
    points = [int(x) for x in c["points"]]
    opens_x = [frozenset(u) for u in c["opens_x"]]
    opens_y = [frozenset(u) for u in c["opens_y"]]
    count_x, count_y = len(opens_x), len(opens_y)
    lines = [f"eval: |T_X|={grp(count_x)}, |T_Y|={grp(count_y)}", "fact: X≅Y⇒|T_X|=|T_Y|"]
    if count_x != count_y:
        lines.append(f"gate: {grp(count_x)}≠{grp(count_y)} ⇒ X≇Y")
        return tuple(lines)
    lines.append(f"gate: {grp(count_x)}={grp(count_y)}")
    target = set(opens_y)
    for images in itertools.permutations(points):
        sigma = dict(zip(points, images))
        name = "σ=(" + ",".join(str(y) for y in images) + ")"
        mapped = [frozenset(sigma[x] for x in u) for u in opens_x]
        miss = next((i for i, v in enumerate(mapped) if v not in target), None)
        if miss is None:
            lines.append(f"eval: {name}: σ(T_X)={_fam([sorted(v) for v in mapped])}=T_Y")
            lines.append("gate: X≅Y")
            return tuple(lines)
        lines.append(f"wit: {name}: σ({_pset(opens_x[miss])})={_pset(mapped[miss])}∉T_Y")
    lines.append("gate: ∀σ σ(T_X)≠T_Y ⇒ X≇Y")
    return tuple(lines)


@sibling("81.15", "81.7", "VERD", build=_build_81_15,
         inputs={"finite_homeomorphism": ("points", "opens_x", "opens_y")})
def _ask_81_15(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "finite_homeomorphism")
    tx, ty = _fam(c["opens_x"]), _fam(c["opens_y"])
    p_txt = "{" + ",".join(str(x) for x in c["points"]) + "}"
    return Ask(
        question=(f"On P={p_txt}, X has topology T_X={tx} and Y has T_Y={ty}. Decide whether X≅Y: "
                  f"compare |T_X| with |T_Y|, then test the bijections σ of P in lexicographic order "
                  f"for σ(T_X)=T_Y. Answer homeomorphic or not_homeomorphic."),
        given=f"T_X={tx}; T_Y={ty}",
        goal="X≅Y?",
        answer="homeomorphic" if bool(c["homeomorphic"]) else "not_homeomorphic",
    )


@sibling("81.16", "81.8", "VAL",
         inputs={"metric_axioms_table": ("points", "d"),
                 "ball_membership": ("kind", "points", "d", "center", "radius", "open")})
def _ask_81_16(checks, old: Optional[str]) -> Ask:
    m = find_check(checks, "metric_axioms_table")
    b = find_check(checks, "ball_membership")
    dtext = ", ".join(f"d({a},{b_})={grp(int(_frac(v)))}" for a, b_, v in m["d"])
    kind_word = "open" if b["open"] else "closed"
    radius = _frac(b["radius"])
    center = b["center"]
    return Ask(
        question=(f"Points 0,1,2 with {dtext} (a metric). Let B be the {kind_word} ball of radius "
                  f"{rat(radius)} centered at {center}. Find |B|."),
        given=f"{dtext}; ball center={center}, radius={rat(radius)}, {kind_word}",
        goal="|B(c,r)|",
        answer=f"|B|={grp(len(b['members']))}",
    )


# ===========================================================================
# Band 82 -- category and structure-preserving maps lite
# ===========================================================================


@sibling("82.9", "82.1", "VERD", inputs={"finite_compose_eq": ("f", "g", "composite")})
def _ask_82_9(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "finite_compose_eq")
    f_txt, g_txt, c_txt = _maptext(c["f"]), _maptext(c["g"]), _maptext(c["composite"])
    holds = c.get("expected", True) is not False
    return Ask(
        question=(f"f={{{f_txt}}}; g=id; declared c={{{c_txt}}}. Decide whether c=id∘f (i.e. c=f). "
                  f"Answer id_law_holds or id_law_violated."),
        given=f"f={{{f_txt}}}; g=id; c={{{c_txt}}}",
        goal="c=id∘f?",
        answer="id_law_holds" if holds else "id_law_violated",
    )


def _composable(checks: Sequence[dict]) -> bool:
    return find_check(checks, "finite_compose_eq").get("composable", True) is True


@sibling("82.10", "82.2", "VERD", accept=_composable,
         inputs={"finite_compose_eq": ("f", "g", "composite")})
def _ask_82_10(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "finite_compose_eq")
    f_txt, g_txt, c_txt = _maptext(c["f"]), _maptext(c["g"]), _maptext(c["composite"])
    matches = c.get("expected", True) is not False
    return Ask(
        question=(f"f={{{f_txt}}}; g={{{g_txt}}}; declared c={{{c_txt}}}. Decide whether c=g∘f. "
                  f"Answer composed or composite_neq."),
        given=f"f={{{f_txt}}}; g={{{g_txt}}}; c={{{c_txt}}}",
        goal="c=g∘f?",
        answer="composed" if matches else "composite_neq",
    )


@sibling("82.11", "82.3", "VERD",
         inputs={"diagram_commute_table": ("top", "right", "left", "bottom")})
def _ask_82_11(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "diagram_commute_table")
    top, right = _maptext(c["top"]), _maptext(c["right"])
    left, bottom = _maptext(c["left"]), _maptext(c["bottom"])
    return Ask(
        question=(f"top={{{top}}}; right={{{right}}}; left={{{left}}}; bottom={{{bottom}}}. "
                  f"Decide whether the square commutes (ρ∘τ=β∘λ). Answer commutes or broken."),
        given=f"top={{{top}}}; right={{{right}}}; left={{{left}}}; bottom={{{bottom}}}",
        goal="ρ∘τ=β∘λ?",
        answer="commutes" if bool(c["commutes"]) else "broken",
    )


def _product_kind(checks: Sequence[dict]) -> bool:
    """Restrict 82.12 to the product lane (drops ~50% of parent draws, its coproduct half).

    Both lanes share ONE wording-invariant reason to exist as siblings, but not
    ONE answer shape: the product answer is always a pair of labels drawn from
    two fixed alphabets ("a0".."a2" for f, "x0".."x2" for g), so its masked
    class is always the constant ``(a#, x#)``; the coproduct answer is always a
    single label from whichever alphabet the tag selects, a different constant
    shape. Each lane is wording-distinct (82.4's own D-16 note above explains
    why "product"/"coproduct" must stay in the words), so within either lane's
    wording the class never varies -- not a wrong verdict, but the SAME
    kind-predicts-answer-shape defect 81.10 had above. Splitting the two lanes
    into their own answer template each is the honest fix; this stage keeps the
    product lane (a genuine 2-coordinate value) and 82.16 already exercises a
    coproduct-flavored structure-preserving assembly, so nothing here goes
    untaught.
    """
    return find_check(checks, "product_pairing").get("kind", "product") == "product"


@sibling("82.12", "82.4", "VAL", accept=_product_kind,
         inputs={"product_pairing": ("kind", "f", "g", "query")})
def _ask_82_12(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "product_pairing")
    f_map = {row[0]: row[1] for row in c["f"]}
    g_map = {row[0]: row[1] for row in c["g"]}
    f_txt, g_txt = _maptext(c["f"]), _maptext(c["g"])
    query = c["query"]
    return Ask(
        question=(f"f={{{f_txt}}}; g={{{g_txt}}} (same domain). Find the pairing ⟨f,g⟩ at x={query}, "
                  f"i.e. (f({query}),g({query}))."),
        given=f"f={{{f_txt}}}; g={{{g_txt}}}",
        goal="⟨f,g⟩(x)",
        answer=f"({f_map[query]}, {g_map[query]})",
    )


@sibling("82.13", "82.5", "VERD",
         inputs={"functor_preserves_composite": ("f", "g", "Fgf")})
def _ask_82_13(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "functor_preserves_composite")
    f_txt, g_txt, c_txt = _maptext(c["f"]), _maptext(c["g"]), _maptext(c["Fgf"])
    preserved = bool(c["preserved"])
    return Ask(
        question=(f"f={{{f_txt}}}; g={{{g_txt}}} (a relabeling functor F: i↦x_i). Declared c=F(g∘f)="
                  f"{{{c_txt}}}. Decide whether c=F(g)∘F(f). Answer functorial or violated."),
        given=f"f={{{f_txt}}}; g={{{g_txt}}}; F: i↦x_i; c={{{c_txt}}}",
        goal="F(g∘f)=F(g)∘F(f)?",
        answer="functorial" if preserved else "violated",
    )


@sibling("82.14", "82.6", "VERD",
         inputs={"naturality_table": ("Ff", "Gf", "eta_src", "eta_dst")})
def _ask_82_14(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "naturality_table")
    ff, gf = _maptext(c["Ff"]), _maptext(c["Gf"])
    src, dst = _maptext(c["eta_src"]), _maptext(c["eta_dst"])
    return Ask(
        question=(f"Ff={{{ff}}}; Gf={{{gf}}}; η at the source objects: {{{src}}}; the declared η at the "
                  f"target objects: {{{dst}}}. Decide whether the square commutes (Gf∘η=η∘Ff on every "
                  f"element). Answer commutes or broken."),
        given=f"Ff={{{ff}}}; Gf={{{gf}}}; η_src={{{src}}}; η_dst={{{dst}}}",
        goal="Gf∘η=η∘Ff?",
        answer="commutes" if bool(c["natural"]) else "broken",
    )


@sibling("82.15", "82.7", "VERD", inputs={"quotient_factor_gate": ("q", "k")})
def _ask_82_15(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "quotient_factor_gate")
    q_txt, k_txt = _maptext(c["q"]), _maptext(c["k"])
    return Ask(
        question=(f"q={{{q_txt}}}; k={{{k_txt}}}. Decide whether k factors through q "
                  f"(∃k̄ with k=k̄∘q). Answer factors or no_factor."),
        given=f"q={{{q_txt}}}; k={{{k_txt}}}",
        goal="k̄: k=k̄∘q ∃?",
        answer="factors" if bool(c["factors"]) else "no_factor",
    )


# 82.16 beside 82.8 (NEW instance): both functor laws, each able to fail alone.
# The first version reused the parent's builder, and 82.8's builder draws exactly
# what 82.5's does (same f, g, declared c, seed for seed), so 82.16 was 82.13 with
# relabelled verdicts (COV-C: 200/200 same instance, labels 1:1). 82.8 is titled
# "objects plus identities plus compositions", but its checks never test an
# identity. This stage does: the relabelling functor F (i↦x_i) is declared on two
# morphisms, id_A and g∘f, and each declared table is corrupted independently with
# probability 1/2, so the four (id_law, comp_law) outcomes are equally likely and
# neither leaf decides the other. Op `functor_laws`, oracle in `_ops_siblings.py`.


def _build_82_16(rng: random.Random) -> tuple[list[dict], str]:
    n = rng.randint(2, 3)
    f_map = {i: 10 + rng.randrange(n) for i in range(n)}
    g_map = {10 + j: 20 + rng.randrange(n) for j in range(n)}
    fid = {f"x{i}": f"x{i}" for i in range(n)}
    id_law = rng.random() < 0.5
    if not id_law:
        i0 = rng.randrange(n)
        fid[f"x{i0}"] = f"x{rng.choice([j for j in range(n) if j != i0])}"
    fgf = {f"x{i}": f"x{g_map[f_map[i]]}" for i in range(n)}
    comp_law = rng.random() < 0.5
    if not comp_law:
        i0 = rng.randrange(n)
        honest = g_map[f_map[i0]]
        fgf[f"x{i0}"] = f"x{rng.choice([20 + j for j in range(n) if 20 + j != honest])}"
    check = {"op": "functor_laws", "n": n,
             "f": [[k, v] for k, v in f_map.items()], "g": [[k, v] for k, v in g_map.items()],
             "Fid": [[k, v] for k, v in fid.items()], "Fgf": [[k, v] for k, v in fgf.items()],
             "id_law": id_law, "comp_law": comp_law}
    return [check], f"id_law={str(id_law).lower()}{LABEL_SEP}comp_law={str(comp_law).lower()}"


@renders("functor_laws", goal="F(id)=id∧F(g∘f)=Fg∘Ff?")
def _render_functor_laws(c: dict) -> tuple[str, ...]:
    """Identity leaf, then composition leaf. The identity leaf scans F(id_A) for the
    first x_i it moves; the composition leaf replays Fg∘Ff one element per line (the
    same line as the shared `functor_preserves_composite` renderer) and names the first
    element where the declared F(g∘f) disagrees."""
    n = int(c["n"])
    f_map = {int(k): int(v) for k, v in c["f"]}
    g_map = {int(k): int(v) for k, v in c["g"]}
    fid = dict((str(k), str(v)) for k, v in c["Fid"])
    fgf = dict((str(k), str(v)) for k, v in c["Fgf"])
    lines: list[str] = []
    moved = next((i for i in range(n) if fid[f"x{i}"] != f"x{i}"), None)
    if moved is None:
        lines.append("gate: F(id_A)=id_(F(A))")
    else:
        lines.append(f"wit: F(id_A)(x{moved})={fid[f'x{moved}']}≠x{moved}")
    mismatch = None
    for i in range(n):
        composed = f"x{g_map[f_map[i]]}"
        lines.append(f"eval: (Fg∘Ff)(x{i})=Fg(x{f_map[i]})={composed}")
        if mismatch is None and fgf[f"x{i}"] != composed:
            mismatch = (i, composed)
    if mismatch is None:
        lines.append("gate: F(g∘f)=Fg∘Ff")
    else:
        i, composed = mismatch
        lines.append(f"wit: F(g∘f)(x{i})={fgf[f'x{i}']}≠{composed}")
    return tuple(lines)


@sibling("82.16", "82.8", "VV", build=_build_82_16,
         inputs={"functor_laws": ("n", "f", "g", "Fid", "Fgf")})
def _ask_82_16(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "functor_laws")
    f_txt, g_txt = _maptext(c["f"]), _maptext(c["g"])
    fid_txt, fgf_txt = _maptext(c["Fid"]), _maptext(c["Fgf"])
    id_law, comp_law = bool(c["id_law"]), bool(c["comp_law"])
    return Ask(
        question=(f"f={{{f_txt}}}; g={{{g_txt}}}; F is the relabeling functor i↦x_i. Declared "
                  f"F(id_A)={{{fid_txt}}} and F(g∘f)={{{fgf_txt}}}. Check the identity law "
                  f"F(id_A)=id_(F(A)), then the composition law F(g∘f)=F(g)∘F(f). "
                  f"Answer id_law=true/false, comp_law=true/false."),
        given=f"f={{{f_txt}}}; g={{{g_txt}}}; F: i↦x_i; F(id_A)={{{fid_txt}}}; F(g∘f)={{{fgf_txt}}}",
        goal="F(id)=id∧F(g∘f)=Fg∘Ff?",
        answer=f"id_law={str(id_law).lower()}{LABEL_SEP}comp_law={str(comp_law).lower()}",
    )


# ===========================================================================
# Band 83 -- cross-domain synthesis II
# ===========================================================================


def _law_text(support, probs) -> str:
    atoms = [((int(p[0]), int(p[1])), _frac(pr)) for p, pr in zip(support, probs)]
    return ",".join(f"({x},{y})@{rat(pr)}" for (x, y), pr in atoms)


@sibling("83.9", "83.1", "VAL", inputs={"cov_matrix_psd": ("support", "probs")})
def _ask_83_9(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "cov_matrix_psd")
    law = _law_text(c["support"], c["probs"])
    eig = find_check(checks, "eig_2x2_rational")
    e0, e1 = _frac(eig["eigs"][0]), _frac(eig["eigs"][1])
    return Ask(
        question=f"Joint law P: {law} (each atom with its probability). Find the eigenvalues of Σ=Cov(x,y).",
        # No given echo: with it the DSL record reached 544 tokens (seeds 1-400).
        given=None,
        goal="λ(Σ)",
        answer=f"({rat(e0)}, {rat(e1)})",
    )


@sibling("83.10", "83.2", "VV", inputs={"normal_equations_2x2": ("A", "y")})
def _ask_83_10(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "normal_equations_2x2")
    ts = [int(row[1]) for row in c["A"]]
    ys = [int(v) for v in c["y"]]
    # Branch on the PRESENCE of "solution" (an input-poisoning test flips the
    # "unique" flag itself, and the rank-deficient check never carries a
    # "solution" field at all, so branching on that flag alone can look for a
    # field that is not there).
    if "solution" in c:
        b0, b1 = _frac(c["solution"][0]), _frac(c["solution"][1])
        answer = f"unique{LABEL_SEP}({rat(b0)}, {rat(b1)})"
    else:
        answer = "no_unique_solution"
    return Ask(
        question=(f"3-row design t={_glist(ts)}, y={_glist(ys)}. Decide whether the least-squares line "
                  f"y=b0+b1·t is unique (t values not all equal). If so, give (b0,b1); if not, give "
                  f"no_unique_solution."),
        given=f"t={_glist(ts)}, y={_glist(ys)}",
        goal="β ∃unique?",
        answer=answer,
    )


@sibling("83.11", "83.3", "VAL", inputs={"mod": ("value", "modulus")})
def _ask_83_11(checks, old: Optional[str]) -> Ask:
    mods = _ops(checks, "mod")
    v = int(mods[0]["value"])
    m1, m2 = int(mods[0]["modulus"]), int(mods[1]["modulus"])
    return Ask(
        question=f"v={grp(v)}. Find v mod ({m1}·{m2}) (combine v mod {m1} and v mod {m2} via CRT).",
        given=f"v={grp(v)}, m1={m1}, m2={m2}",
        goal="v mod (m₁m₂)",
        answer=f"x={grp(v % (m1 * m2))} mod {grp(m1 * m2)}",
    )


@sibling("83.12", "83.4", "VAL",
         inputs={"bounded_square_min": ("lo", "hi")})
def _ask_83_12(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "bounded_square_min")
    lo, hi = int(c["lo"]), int(c["hi"])
    minimum = min(x * x for x in range(lo, hi + 1))
    return Ask(
        question=f"Integer range [{grp(lo)},{grp(hi)}]. Find the minimum of x² over x in this range.",
        given=f"x∈[{grp(lo)},{grp(hi)}]∩ℤ",
        goal="min x²",
        answer=f"min={grp(minimum)}",
    )


@sibling("83.13", "83.5", "VAL",
         inputs={"burnside": ("fixed_counts", "group_order")})
def _ask_83_13(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "burnside")
    fixed = [int(v) for v in c["fixed_counts"]]
    order = int(c["group_order"])
    return Ask(
        question=(f"A finite group of order {grp(order)} acts on a set X; the number of points fixed by "
                  f"each of its {grp(order)} elements, in order, is {_glist(fixed)}. Find |X/G| "
                  f"(Burnside's lemma)."),
        given=f"|G|={grp(order)}, fixed={_glist(fixed)}",
        goal="|X/G|",
        answer=f"orbits={grp(sum(fixed) // order)}",
    )


@sibling("83.14", "83.6", "VAL",
         inputs={"circle_membership": ("center", "point"), "dot_zero": ("u", "v")})
def _ask_83_14(checks, old: Optional[str]) -> Ask:
    circles = _ops(checks, "circle_membership")
    a, b = (int(v) for v in circles[0]["point"])
    pa, pb = (int(v) for v in circles[1]["point"])
    px, py = (int(v) for v in circles[2]["point"])
    r2 = a * a + b * b
    return Ask(
        question=(f"z=({grp(a)},{grp(b)}) rotated by i to ({grp(pa)},{grp(pb)}); probe=({grp(px)},{grp(py)}). "
                  f"Find |iz|² (the squared distance of iz from the origin)."),
        given=f"z=({grp(a)},{grp(b)}), iz=({grp(pa)},{grp(pb)}), probe=({grp(px)},{grp(py)})",
        goal="|iz|²",
        answer=f"|iz|^2={grp(r2)}",
    )


@sibling("83.15", "83.7", "VAL", inputs={"normal_equations_2x2": ("y",)})
def _ask_83_15(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "normal_equations_2x2")
    ys = [int(v) for v in c["y"]]
    total = sum(ys)
    b0, b1 = _frac(c["solution"][0]), _frac(c["solution"][1])
    return Ask(
        question=(f"Grid t=0,1,2,3 with y={_glist(ys)}, T=Σy={grp(total)}. Find (b0,b1), the "
                  f"least-squares line y=b0+b1·t."),
        given=f"t=0,1,2,3; y={_glist(ys)}; T={grp(total)}",
        goal="β",
        answer=f"({rat(b0)}, {rat(b1)})",
    )


@sibling("83.16", "83.8", "VAL", inputs={"cov_matrix_psd": ("support", "probs")})
def _ask_83_16(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "cov_matrix_psd")
    probs = c["probs"]
    agree = 2 * _frac(probs[0])
    scale = int(c["support"][0][0])
    top = find_check(checks, "rayleigh_max")["max"]
    return Ask(
        question=(f"A distribution on (±{grp(scale)},±{grp(scale)}) has P(x=y)={rat(agree)}, "
                  f"P(x≠y)={rat(1 - agree)}. Find the larger eigenvalue of Cov(x,y) "
                  f"(the maximum-variance direction)."),
        given=f"pm-{grp(scale)}, P(x=y)={rat(agree)}, P(x≠y)={rat(1 - agree)}",
        goal="max λ(Σ)",
        answer=f"max_var={rat(_frac(top))}",
    )


# ===========================================================================
# Band 84 -- broad proof and verification capstone
# ===========================================================================


@sibling("84.11", "84.1", "VAL", inputs={"bfs_frontiers": ("edges", "start")})
def _ask_84_11(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "bfs_frontiers")
    edges = c["edges"]
    n = max(v for e in edges for v in e) + 1
    start = int(c["start"])
    edge_txt = ";".join(f"{u}-{v}" for u, v in edges)
    return Ask(
        question=f"Graph 0..{n - 1}, edges={edge_txt}. Find the number of BFS layers from root {start}.",
        given=f"graph 0..{n - 1}, edges={edge_txt}, root={start}",
        goal="layers(s)",
        answer=f"layers={grp(len(c['frontiers']))}",
    )


@sibling("84.12", "84.2", "VERD",
         inputs={"hypothesis_ledger_bind": ("preconditions", "bindings")})
def _ask_84_12(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "hypothesis_ledger_bind")
    pre = list(c["preconditions"])
    bound = {pair[0] for pair in c["bindings"]}
    # Every hypothesis is ALWAYS listed, in its symbolic (single-letter-variable)
    # form, each tagged with a numeral bound flag; the wording never varies with
    # the ledger's identity or with which ones are bound (both a D-16 tell: 9
    # ledgers each named a different set of words, and a shorter "bound for"
    # list on its own predicted "blocked"). Only the 0/1 flags carry the verdict,
    # and digits are not part of the wording key.
    parts = [f"{_HYPOTHESIS[p]}:{1 if p in bound else 0}" for p in pre if p in _HYPOTHESIS]
    all_bound = bool(c["all_bound"])
    return Ask(
        question=(f"A theorem's hypotheses are {'; '.join(parts)} (1=bound to evidence, 0=not). "
                  f"Decide whether every hypothesis is bound. Answer applies or blocked."),
        given="; ".join(parts),
        goal="H⊨C?",
        answer="applies" if all_bound else "blocked",
    )


@sibling("84.13", "84.3", "VERD", inputs={"finite_compose_eq": ("f", "g")})
def _ask_84_13(checks, old: Optional[str]) -> Ask:
    composes = _ops(checks, "finite_compose_eq")
    original, candidate = composes[0], composes[1]
    f_txt, g_txt = _maptext(original["f"]), _maptext(original["g"])
    holds = candidate.get("expected", True) is not False
    return Ask(
        question=(f"f={{{f_txt}}}; g={{{g_txt}}} (permutations). Let h=g∘f. Decide whether the declared "
                  f"candidate g⁻¹∘f⁻¹ (reversed order) equals h⁻¹. Answer inverse_reversal_holds or "
                  f"inverse_reversal_violated."),
        given=f"f={{{f_txt}}}; g={{{g_txt}}}; cand g⁻¹∘f⁻¹",
        goal="h⁻¹=g⁻¹∘f⁻¹?",
        answer="inverse_reversal_holds" if holds else "inverse_reversal_violated",
    )


@sibling("84.14", "84.4", "VAL",
         inputs={"induction_certificate": ("statement_family", "base_n", "replay_to", "instances", "r")})
def _ask_84_14(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "induction_certificate")
    fam = str(c["statement_family"])
    sigma, closed, _term, _step = _INDUCTION[fam]
    base_n = int(c["base_n"])
    replay_to = int(c["replay_to"])
    ratio = _frac(c["r"]) if "r" in c else None
    picks = sorted(int(row[0]) for row in c["instances"])
    n_ask = picks[-1]
    value = _induction_value(fam, n_ask, ratio)
    r_txt = f", r={rat(ratio)}" if ratio is not None else ""
    picks_txt = ",".join(grp(p) for p in picks)
    # BOTH sampled points are disclosed, not only the one asked about: the
    # renderer replays every entry in the check's ``instances`` list, so the
    # other (otherwise hidden) pick still changes the trace even though the
    # question never named it -- a trace-shape non-determinism the question
    # alone must rule out (two draws with the same visible question but a
    # different hidden second pick produced two different derivations).
    return Ask(
        question=(f"S(n)={sigma}, C(n)={closed}{r_txt}. S(n)=C(n) for all n≥{grp(base_n)} up to "
                  f"n={grp(replay_to)} (proved by induction, sampled at n={picks_txt}). "
                  f"Find C({grp(n_ask)})."),
        given=(f"S(n)={sigma}, C(n)={closed}{r_txt}, base n={grp(base_n)}, window to {grp(replay_to)}, "
               f"sampled at n={picks_txt}"),
        goal="C(n)",
        answer=rat(value),
    )


@sibling("84.15", "84.5", "VERD",
         inputs={"exhaustive_residue_cases": ("modulus", "expr", "target")})
def _ask_84_15(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "exhaustive_residue_cases")
    modulus = int(c["modulus"])
    expr = str(c["expr"])
    power = {"square": 2, "cube": 3, "fourth_power": 4}[expr]
    target = int(c["target"])
    hit = any(pow(r, power, modulus) == target for r in range(modulus))
    return Ask(
        question=(f"For r=0..{modulus - 1}, f(r)=r to the {expr.replace('_', ' ')}, taken mod {modulus}. "
                  f"target={target}. Decide whether target is attained by some f(r). Answer attained or "
                  f"no_solution."),
        given=f"f(r)=r^{power} mod {modulus}, r=0..{modulus - 1}, target={target}",
        goal="∃r: f(r)=t (mod m)?",
        answer="attained" if hit else "no_solution",
    )


@sibling("84.16", "84.6", "VAL", inputs={"ext_euclid_witness": ("a", "m")})
def _ask_84_16(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "ext_euclid_witness")
    a, m = int(c["a"]), int(c["m"])
    inverse = pow(a, -1, m)
    return Ask(
        question=f"a={a} mod m={m}. Find the modular inverse of a mod m (the unique inv with a·inv≡1 mod m).",
        given=f"a={a}, m={m}",
        goal="a⁻¹ mod m",
        answer=f"inv={grp(inverse)}",
    )


@sibling("84.17", "84.7", "VAL", inputs={"square": ("value",)})
def _ask_84_17(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "square")
    n = int(c["value"])
    residue = (n * n) % 8
    return Ask(
        question=f"n={grp(n)}. Find n² mod 8.",
        given=f"n={grp(n)}, m=8",
        goal="n² mod m",
        answer=grp(residue),
    )


@sibling("84.18", "84.8", "VERD", inputs={"handoff_eq": ("source", "target")})
def _ask_84_18(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "handoff_eq")
    source, target = str(c["source"]), str(c["target"])
    accepted = source == target
    # The hex digest is disclosed as its own decimal value (an exact,
    # collision-free re-encoding of the same 16 hex characters, not a
    # truncation), never as hex: hex letters are ASCII alpha runs that the D-16
    # wording key reads as words, so two random digests almost always produced
    # two different masked templates even though the wording never changes.
    manifest_dec, consumer_dec = int(source, 16), int(target, 16)
    return Ask(
        question=(f"Manifest tag={grp(manifest_dec)}, consumer tag={grp(consumer_dec)}. Decide whether "
                  f"the consumer's tag matches the manifest's. Answer artifact_accepted or artifact_stale."),
        given=f"manifest tag {grp(manifest_dec)}, consumer tag {grp(consumer_dec)}",
        goal="manifest≡consumer?",
        answer="artifact_accepted" if accepted else "artifact_stale",
    )


@sibling("84.19", "84.9", "VAL", inputs={"sum": ("values",)})
def _ask_84_19(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "sum")
    values = [int(v) for v in c["values"]]
    m, k = len(values), values[0]
    return Ask(
        question=(f"A cyclic group acts on a set of size m={grp(m)} (translation on Z_m) with stabilizer "
                  f"order k={grp(k)} at each point. Find |orbit|·|stabilizer| (=|G|)."),
        given=f"translation on Z_{m}, stabilizer order {grp(k)}",
        goal="|orbit|·|stab|",
        answer=grp(m * k),
    )


@sibling("84.20", "84.10", "VAL", inputs={"bfs_frontiers": ("edges", "start")})
def _ask_84_20(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "bfs_frontiers")
    edges = c["edges"]
    n = max(v for e in edges for v in e) + 1
    start = int(c["start"])
    edge_txt = ";".join(f"{u}-{v}" for u, v in edges)
    return Ask(
        question=(f"Random tree on vertices 0..{n - 1}, edges={edge_txt}. Find the number of BFS layers "
                  f"from root {start}."),
        given=f"tree 0..{n - 1}, edges={edge_txt}, root={start}",
        goal="layers(s)",
        answer=f"layers={grp(len(c['frontiers']))}",
    )
