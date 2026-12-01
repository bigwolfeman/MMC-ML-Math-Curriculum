"""Stages 67-68 optimization theory generators."""

from __future__ import annotations

import itertools
import random
import re
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from typing import Callable, Optional

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry

__all__: list[str] = []

Point = tuple[Fraction, Fraction]
Edge = tuple[str, str, Fraction]
Builder = Callable[[str, random.Random], tuple[str, str, tuple[str, ...]]]
_STEP_TOKEN_RE = re.compile(r"^<\|\d+\|>\s*")


def _q(value: int | str | Fraction) -> Fraction:
    return value if isinstance(value, Fraction) else Fraction(value)


def _fmt(value: Fraction | int | str) -> str:
    if isinstance(value, str):
        return value
    value = _q(value)
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def _point(point: Point) -> str:
    return f"({_fmt(point[0])},{_fmt(point[1])})"


def _step(content: str, operation: str) -> ReasoningStep:
    content = _STEP_TOKEN_RE.sub("", content)
    return ReasoningStep(content=f"${content}$", operation=operation)


def _dot(c: Point, p: Point) -> Fraction:
    return c[0] * p[0] + c[1] * p[1]


def _line_intersection(
    left: tuple[Fraction, Fraction, Fraction],
    right: tuple[Fraction, Fraction, Fraction],
) -> Point | None:
    a1, b1, c1 = left
    a2, b2, c2 = right
    det = a1 * b2 - a2 * b1
    if det == 0:
        return None
    return ((c1 * b2 - c2 * b1) / det, (a1 * c2 - a2 * c1) / det)


def _lp_vertices(constraints: tuple[tuple[int, int, int], ...]) -> tuple[Point, ...]:
    rows = tuple((_q(a), _q(b), _q(c)) for a, b, c in constraints)
    vertices: set[Point] = set()
    for left, right in itertools.combinations(rows, 2):
        point = _line_intersection(left, right)
        if point is None:
            continue
        x, y = point
        if all(a * x + b * y <= c for a, b, c in rows):
            vertices.add(point)
    return tuple(sorted(vertices))


def _best_lp(
    constraints: tuple[tuple[int, int, int], ...],
    objective: tuple[int, int],
    *,
    maximize: bool,
) -> tuple[Fraction, tuple[Point, ...], tuple[Point, ...]]:
    vertices = _lp_vertices(constraints)
    if not vertices:
        raise ValueError("no finite LP vertices")
    c = (_q(objective[0]), _q(objective[1]))
    values = tuple((_dot(c, point), point) for point in vertices)
    best_value = (max if maximize else min)(value for value, _ in values)
    best_points = tuple(point for value, point in values if value == best_value)
    return best_value, best_points, vertices


def _simple_paths(
    nodes: tuple[str, ...],
    edges: tuple[tuple[str, str, int], ...],
    start: str,
    target: str,
) -> tuple[tuple[Fraction, tuple[str, ...]], ...]:
    adjacency: dict[str, list[tuple[str, Fraction]]] = defaultdict(list)
    for u, v, w in edges:
        adjacency[u].append((v, _q(w)))
    paths: list[tuple[Fraction, tuple[str, ...]]] = []

    def visit(node: str, seen: tuple[str, ...], cost: Fraction) -> None:
        if node == target:
            paths.append((cost, seen))
            return
        for nxt, weight in adjacency[node]:
            if nxt in seen:
                continue
            visit(nxt, (*seen, nxt), cost + weight)

    visit(start, (start,), Fraction(0))
    return tuple(paths)


def _has_negative_cycle(nodes: tuple[str, ...], edges: tuple[tuple[str, str, int], ...], start: str) -> bool:
    dist = {node: Fraction(10**9) for node in nodes}
    dist[start] = Fraction(0)
    for _ in range(len(nodes) - 1):
        changed = False
        for u, v, w in edges:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                changed = True
        if not changed:
            break
    return any(dist[u] + w < dist[v] for u, v, w in edges)


def _kruskal_ledger(
    nodes: tuple[str, ...],
    edges: tuple[Edge, ...],
) -> tuple[tuple[Fraction, tuple[Edge, ...]] | None, tuple[str, ...]]:
    """Run Kruskal and emit one trace line per examined edge.

    The accept lines carry the running weight accumulation and the reject lines
    carry the component collision that caused the rejection, so the search is
    visible rather than asserted.
    """

    parent = {node: node for node in nodes}

    def find(node: str) -> str:
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    ordered = sorted(edges, key=lambda item: (item[2], item[0], item[1]))
    lines = ["sort=" + ",".join(f"{u}{v}{_fmt(w)}" for u, v, w in ordered)]
    tree: list[Edge] = []
    total = Fraction(0)
    for u, v, weight in ordered:
        ru, rv = find(u), find(v)
        if ru == rv:
            lines.append(f"{u}{v}: c({u})=c({v}) ✗")
            continue
        parent[rv] = ru
        previous = total
        total += weight
        tree.append((u, v, weight))
        names = ",".join(f"{a}{b}" for a, b, _ in tree)
        lines.append(
            f"{u}{v}: c({u})≠c({v}) ✓; T={{{names}}}; "
            f"w={_fmt(previous)}+{_fmt(weight)}={_fmt(total)}"
        )
    needed = len(nodes) - 1
    if len(tree) != needed:
        lines.append(f"|T|={len(tree)}<{needed}=|V|−1")
        return None, tuple(lines)
    lines.append(f"|T|={len(tree)}=|V|−1")
    return (total, tuple(tree)), tuple(lines)


def _assignment_ledger(
    costs: tuple[tuple[int, ...], ...],
) -> tuple[Fraction, tuple[tuple[int, ...], ...], tuple[str, ...]]:
    """Enumerate every permutation of an assignment problem with its cost sum."""

    n = len(costs)
    lines = ["M=[" + ",".join("[" + ",".join(str(v) for v in row) + "]" for row in costs) + "]"]
    lines.append(f"|S_{n}|={_factorial(n)}")
    scored: list[tuple[Fraction, tuple[int, ...]]] = []
    for perm in itertools.permutations(range(n)):
        terms = tuple(costs[i][perm[i]] for i in range(n))
        value = Fraction(sum(terms))
        label = "".join(chr(ord("A") + p) for p in perm)
        lines.append(f"{label}: " + "+".join(str(t) for t in terms) + f"={_fmt(value)}")
        scored.append((value, perm))
    best = min(value for value, _ in scored)
    lines.append("min{" + ",".join(_fmt(value) for value, _ in scored) + "}=" + _fmt(best))
    argmin = tuple(perm for value, perm in scored if value == best)
    return best, argmin, tuple(lines)


def _factorial(n: int) -> int:
    result = 1
    for k in range(2, n + 1):
        result *= k
    return result


def _fmt_set(values) -> str:
    return "{" + ",".join(str(v) for v in sorted(values)) + "}"


def _numbered(lines: tuple[str, ...] | list[str]) -> tuple[str, ...]:
    return tuple(f"<|{index}|> {line}" for index, line in enumerate(lines))


def _coin_greedy_chain(coins: tuple[int, ...], amount: int) -> tuple[str, int]:
    """Largest-first greedy subtraction chain plus the coin count it spends."""

    rest = amount
    parts: list[str] = []
    for coin in sorted(coins, reverse=True):
        while rest >= coin:
            parts.append(f"{rest}−{coin}={rest - coin}")
            rest -= coin
    return "; ".join(parts), len(parts)


def _coin_enumeration(coins: tuple[int, ...], amount: int) -> tuple[tuple[str, ...], int]:
    """Every representation of ``amount`` over a 3-coin system containing 1.

    The last emitted line is the explicit minimum over the enumerated totals, so
    the optimum is read off the search rather than asserted.
    """

    big, mid, unit = sorted(coins, reverse=True)
    if unit != 1:
        raise ValueError("coin enumeration requires a unit coin")
    lines: list[str] = []
    totals: list[int] = []
    for a in range(amount // big, -1, -1):
        remainder = amount - a * big
        for b in range(remainder // mid, -1, -1):
            c = remainder - b * mid
            total = a + b + c
            lines.append(f"{big}·{a}+{mid}·{b}+1·{c}={amount}; {a}+{b}+{c}={total}")
            totals.append(total)
    if not totals:
        raise ValueError("empty coin enumeration")
    best = min(totals)
    lines.append("min{" + ",".join(str(t) for t in totals) + "}=" + str(best))
    return tuple(lines), best


def _max_bipartite_matching(
    left: tuple[str, ...],
    right: tuple[str, ...],
    edges: tuple[tuple[str, str], ...],
) -> tuple[int, tuple[tuple[str, str], ...]]:
    allowed = set(edges)
    best: tuple[tuple[str, str], ...] = ()
    for size in range(1, min(len(left), len(right)) + 1):
        for chosen_left in itertools.combinations(left, size):
            for chosen_right in itertools.permutations(right, size):
                match = tuple(zip(chosen_left, chosen_right, strict=True))
                if all(pair in allowed for pair in match) and size > len(best):
                    best = match
    return len(best), best


def _binary_vectors(n: int) -> tuple[tuple[int, ...], ...]:
    return tuple(itertools.product((0, 1), repeat=n))


def _random_intervals(rng: random.Random, n: int = 5) -> tuple[tuple[str, int, int], ...]:
    """Draw ``n`` intervals with genuine, data-dependent overlaps.

    Each interval's start is pulled back from the previous finish by a random
    amount so the greedy scheduler in ``_b_68_1`` sees a mix of accepted and
    rejected candidates on every draw, not a fixed collision pattern.
    """

    intervals: list[tuple[str, int, int]] = []
    t = 0
    for index in range(n):
        start = max(0, t - rng.randint(0, 2))
        length = rng.randint(1, 3)
        finish = start + length
        intervals.append((chr(ord("A") + index), start, finish))
        t = finish
    return tuple(intervals)


def _question(title: str, surface: str, rng: random.Random) -> str:
    templates = (
        "{title}. Data: {surface}. Return the exact optimum.",
        "Compute the exact {title} result for {surface}.",
        "Resolve {title} with the finite/exact data {surface}.",
        "{title}: use exact arithmetic on {surface}.",
    )
    return rng.choice(templates).format(title=title, surface=surface)


@dataclass(frozen=True, slots=True)
class _Spec:
    stage: str
    registry: str
    class_name: str
    title: str
    domain: Domain
    problem_types: tuple[str, ...]
    builder: Builder


class _OptimizationBase(ProblemGenerator):
    _spec: _Spec

    @property
    def stage(self) -> str:
        return self._spec.stage

    @property
    def domain(self) -> Domain:
        return self._spec.domain

    @property
    def problem_types(self) -> list[str]:
        return list(self._spec.problem_types)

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
        rng = kwargs.get("_rng", random)
        selected = problem_type or rng.choice(self.problem_types)
        if selected not in self.problem_types:
            raise ValueError(f"unsupported problem_type {selected!r}; expected one of {self.problem_types!r}")
        surface, answer, lines = self._spec.builder(selected, rng)
        steps = tuple(_step(line, f"s{i}") for i, line in enumerate(lines))
        return Problem(
            question_template=_question(self._spec.title, surface, rng),
            steps=steps,
            answer=answer,
            stage=self._spec.stage,
            domain=self._spec.domain,
            problem_type=selected,
            difficulty=1.0,
            symbolic_answer=answer,
        )


def _b_67_1(selected: str, _rng: random.Random) -> tuple[str, str, tuple[str, ...]]:
    if selected == "line_quadratic_min":
        c = Fraction(_rng.randint(2, 20))
        x = y = c / 2
        value = x * x + y * y
        answer = f"{_fmt(value)} at {_point((x, y))}"
        return f"min x^2+y^2, x+y={_fmt(c)}", answer, (
            f"<|0|> obj=x^2+y^2; h=x+y-{_fmt(c)}=0",
            "<|1|> stationarity: 2x+lambda=0; 2y+lambda=0",
            f"<|2|> x=y; x+y={_fmt(c)}",
            f"<|3|> C={{{_point((x, y))}}}",
            f"<|4|> f{_point((x, y))}={_fmt(value)}",
            f"<|5|> min={_fmt(value)} at {_point((x, y))}",
        )
    if selected == "product_line_max":
        c = Fraction(_rng.randint(2, 20))
        x = y = c / 2
        value = x * y
        answer = f"{_fmt(value)} at {_point((x, y))}"
        return f"max xy, x+y={_fmt(c)}", answer, (
            f"<|0|> obj=xy; h=x+y-{_fmt(c)}=0",
            "<|1|> stationarity: y+lambda=0; x+lambda=0",
            f"<|2|> x=y; x+y={_fmt(c)}",
            f"<|3|> C={{{_point((x, y))}}}",
            f"<|4|> xy={_fmt(value)}",
            f"<|5|> max={_fmt(value)} at {_point((x, y))}",
        )
    if selected == "two_candidate_constraint":
        m = _rng.randint(2, 9)
        k = m * m
        points = (Fraction(-m), Fraction(m))
        value = Fraction(k)
        answer = f"{k} at x=-{m},{m}"
        return f"min x^2, x^2={k}", answer, (
            f"<|0|> obj=x^2; h=x^2-{k}=0",
            "<|1|> stationarity: 2x+lambda 2x=0",
            f"<|2|> h=0 -> x=-{m},{m}",
            f"<|3|> C={{{','.join(_fmt(v) for v in points)}}}",
            f"<|4|> f(-{m})={k}; f({m})={k}",
            f"<|5|> min={_fmt(value)} at x=-{m},{m}",
        )
    a = _rng.randint(1, 9)
    answer = "0 at x=0; singular"
    return f"min {a}x, x^2=0", answer, (
        f"<|0|> obj={a}x; h=x^2=0",
        "<|1|> feasible: x=0",
        "<|2|> grad_h(0)=0",
        "<|3|> regularity=0",
        "<|4|> f(0)=0",
        "<|5|> opt=0 at x=0; singular",
    )


def _b_67_2(selected: str, _rng: random.Random) -> tuple[str, str, tuple[str, ...]]:
    if selected == "active_lower_bound":
        target = Fraction(_rng.randint(0, 9))
        gap = _rng.randint(1, 6)
        bound = target + gap
        lam = 2 * gap
        value = Fraction(gap) ** 2
        return f"min (x-{_fmt(target)})^2, x>={_fmt(bound)}", f"{_fmt(value)} at x={_fmt(bound)}", (
            f"<|0|> g={_fmt(bound)}-x<=0",
            f"<|1|> x={_fmt(bound)}; g=0",
            f"<|2|> stationarity: 2(x-{_fmt(target)})-lambda=0 -> lambda={_fmt(lam)}",
            f"<|3|> lambda={_fmt(lam)}>=0; lambda g=0",
            f"<|4|> f({_fmt(bound)})={_fmt(value)}",
            f"<|5|> min={_fmt(value)} at x={_fmt(bound)}",
        )
    if selected == "inactive_upper_bound":
        target = Fraction(_rng.randint(0, 9))
        slack = _rng.randint(1, 6)
        bound = target + slack
        return f"min (x-{_fmt(target)})^2, x<={_fmt(bound)}", f"0 at x={_fmt(target)}", (
            f"<|0|> g=x-{_fmt(bound)}<=0",
            f"<|1|> x={_fmt(target)}; g=-{slack}<0",
            f"<|2|> stationarity: 2(x-{_fmt(target)})+lambda=0",
            "<|3|> lambda=0>=0; lambda g=0",
            f"<|4|> f({_fmt(target)})=0",
            f"<|5|> min=0 at x={_fmt(target)}",
        )
    if selected == "box_left_active":
        lo = Fraction(_rng.randint(1, 6))
        hi = lo + _rng.randint(1, 6)
        lam1 = 2 * lo
        value = lo * lo
        return f"min x^2, {_fmt(lo)}<=x<={_fmt(hi)}", f"{_fmt(value)} at x={_fmt(lo)}", (
            f"<|0|> g1={_fmt(lo)}-x<=0; g2=x-{_fmt(hi)}<=0",
            f"<|1|> x={_fmt(lo)}; g1=0; g2={_fmt(lo - hi)}",
            f"<|2|> stationarity: 2x-lambda1+lambda2=0 -> lambda1={_fmt(lam1)},lambda2=0",
            "<|3|> lambda>=0; lambda1 g1=0; lambda2 g2=0",
            f"<|4|> f({_fmt(lo)})={_fmt(value)}",
            f"<|5|> min={_fmt(value)} at x={_fmt(lo)}",
        )
    b1 = _rng.randint(0, 5)
    b2 = b1 + _rng.randint(1, 6)
    return f"min x, x<={b1} and x>={b2}", "no feasible x", (
        f"<|0|> g1=x-{b1}<=0; g2={b2}-x<=0",
        f"<|1|> g1<=0 -> x<={b1}",
        f"<|2|> g2<=0 -> x>={b2}",
        "<|3|> D=empty",
        "<|4|> opt=no feasible x",
    )


def _b_67_3(selected: str, _rng: random.Random) -> tuple[str, str, tuple[str, ...]]:
    if selected == "polygon_max":
        s = _rng.randint(4, 10)
        t = _rng.randint(2, s - 1)
        c1 = _rng.randint(1, 6)
        c2 = _rng.randint(1, 6)
        constraints = ((-1, 0, 0), (0, -1, 0), (1, 1, s), (1, 0, t))
        value, points, vertices = _best_lp(constraints, (c1, c2), maximize=True)
        vals = ",".join(_fmt(_dot((Fraction(c1), Fraction(c2)), v)) for v in vertices)
        return f"max {c1}x+{c2}y, x>=0,y>=0,x+y<={s},x<={t}", f"{_fmt(value)} at {_point(points[0])}", (
            f"<|0|> obj={c1}x+{c2}y",
            f"<|1|> D: x>=0,y>=0,x+y<={s},x<={t}",
            "<|2|> V={" + ",".join(_point(v) for v in vertices) + "}",
            f"<|3|> c^T V={vals}",
            f"<|4|> max={_fmt(value)} at {_point(points[0])}",
        )
    if selected == "tie_edge":
        s = _rng.randint(3, 12)
        constraints = ((-1, 0, 0), (0, -1, 0), (1, 1, s))
        value, points, vertices = _best_lp(constraints, (1, 1), maximize=True)
        pts_txt = ",".join(_point(p) for p in points)
        vals = ",".join(_fmt(_dot((Fraction(1), Fraction(1)), v)) for v in vertices)
        return f"max x+y, x>=0,y>=0,x+y<={s}", f"{_fmt(value)} at {pts_txt}", (
            "<|0|> obj=x+y",
            f"<|1|> D: x>=0,y>=0,x+y<={s}",
            "<|2|> V={" + ",".join(_point(v) for v in vertices) + "}",
            f"<|3|> c^T V={vals}",
            f"<|4|> max={_fmt(value)} at {pts_txt}",
        )
    if selected == "infeasible_polytope":
        b1 = _rng.randint(2, 8)
        b2 = _rng.randint(0, b1 - 1)
        return f"max x, x>={b1},x<={b2}", "no feasible point", (
            f"<|0|> D: x>={b1},x<={b2}",
            f"<|1|> x>={b1} and x<={b2}",
            "<|2|> V=empty",
            "<|3|> opt=no feasible point",
        )
    c1 = _rng.randint(1, 6)
    c2 = _rng.randint(1, 6)
    return f"max {c1}x+{c2}y, x>=0,y>=0", "unbounded", (
        f"<|0|> obj={c1}x+{c2}y",
        "<|1|> D: x>=0,y>=0",
        "<|2|> ray=(t,t), t>=0",
        f"<|3|> c^T ray=({c1}+{c2})t={c1 + c2}t",
        "<|4|> opt=unbounded",
    )


def _b_67_4(selected: str, _rng: random.Random) -> tuple[str, str, tuple[str, ...]]:
    if selected == "lp_upper_bound":
        t = _rng.randint(1, 6)
        b = t + _rng.randint(1, 6)
        c1 = _rng.randint(1, 6)
        c2 = _rng.randint(1, 6)
        u = c2 + _rng.randint(0, 4)
        v = max(0, c1 - u) + _rng.randint(0, 3)
        x_pt = (Fraction(t), Fraction(b - t))
        primal = _dot((Fraction(c1), Fraction(c2)), x_pt)
        dual = Fraction(b) * u + Fraction(t) * v
        # D-11 (2026-07-30): the primal RHS `b` and `t` are DRAWN and the answer
        # is `b*u + t*v`, but the surface stated only c1,c2,u,v -- so one
        # question carried up to 15 different answers and the lane's exact
        # ceiling was 6.64%. `0e6ec0c` parameterised a previously hardcoded
        # instance and threaded four of the six draws into the question. State
        # the primal.
        surface = f"max {c1}x+{c2}y, x+y<={b}, x<={t}, x,y>=0; dual u={u},v={v}"
        return surface, f"upper bound {_fmt(dual)}", (
            f"<|0|> primal: x+y<={b}, x<={t}, x,y>=0",
            f"<|1|> dual: u+v>={c1}, u>={c2}, u,v>=0",
            f"<|2|> y=({u},{v}); dual_feasible=1",
            f"<|3|> c^T{_point(x_pt)}={_fmt(primal)}",
            f"<|4|> b^T y={b}*{u}+{t}*{v}={_fmt(dual)}",
            f"<|5|> c^T x<=b^T y -> upper_bound={_fmt(dual)}",
        )
    if selected == "tight_upper_bound":
        a = _rng.randint(1, 8)
        b = _rng.randint(1, 8)
        c1 = _rng.randint(1, 6)
        c2 = _rng.randint(1, 6)
        value = Fraction(c1 * a + c2 * b)
        return f"max {c1}x+{c2}y; x=({a},{b}), y=({c1},{c2})", f"upper bound {_fmt(value)}", (
            f"<|0|> primal_feasible: x=({a},{b})",
            f"<|1|> dual_feasible: y=({c1},{c2})",
            f"<|2|> c^T x={_fmt(value)}",
            f"<|3|> b^T y={a}*{c1}+{b}*{c2}={_fmt(value)}",
            f"<|4|> c^T x<=b^T y -> upper_bound={_fmt(value)}",
        )
    if selected == "min_lower_bound":
        c1 = _rng.randint(1, 6)
        c2 = _rng.randint(1, 6)
        b = _rng.randint(2, 10)
        u = min(c1, c2)
        primal = Fraction(c1) * b
        dual = Fraction(b) * u
        return f"min {c1}x+{c2}y, x+y>={b}; dual u={u}", f"lower bound {_fmt(dual)}", (
            f"<|0|> primal: x+y>={b}, x,y>=0",
            f"<|1|> dual: u<={c1},u<={c2},u>=0",
            f"<|2|> u={u}; dual_feasible=1",
            f"<|3|> c^T({b},0)={_fmt(primal)}",
            f"<|4|> b^T u={b}*{u}={_fmt(dual)}",
            f"<|5|> b^T u<=c^T x -> lower_bound={_fmt(dual)}",
        )
    upper = _rng.randint(1, 6)
    neg = -_rng.randint(1, 5)
    return f"dual gate u<={upper}, u={neg}", "dual infeasible", (
        f"<|0|> dual: u<={upper},u>=0",
        f"<|1|> u={neg}",
        "<|2|> u>=0 false",
        "<|3|> bound=invalid",
        "<|4|> opt=dual infeasible",
    )


def _b_67_5(selected: str, _rng: random.Random) -> tuple[str, str, tuple[str, ...]]:
    if selected == "max_lp_match":
        a = _rng.randint(1, 8)
        b = _rng.randint(1, 8)
        c1 = _rng.randint(1, 6)
        c2 = _rng.randint(1, 6)
        value = Fraction(c1 * a + c2 * b)
        return f"max {c1}x+{c2}y, x<={a},y<={b}", f"{_fmt(value)}", (
            f"<|0|> primal_feasible: x=({a},{b})",
            f"<|1|> dual_feasible: y=({c1},{c2})",
            f"<|2|> c^T x={c1}*{a}+{c2}*{b}={_fmt(value)}",
            f"<|3|> b^T y={a}*{c1}+{b}*{c2}={_fmt(value)}",
            "<|4|> gap=0",
            f"<|5|> opt={_fmt(value)}",
        )
    if selected == "min_lp_match":
        c1 = _rng.randint(1, 6)
        c2 = _rng.randint(1, 6)
        b = _rng.randint(2, 10)
        u = min(c1, c2)
        x_pt = (b, 0) if c1 <= c2 else (0, b)
        value = Fraction(c1) * x_pt[0] + Fraction(c2) * x_pt[1]
        return f"min {c1}x+{c2}y, x+y>={b}", f"{_fmt(value)}", (
            f"<|0|> primal_feasible: x=({x_pt[0]},{x_pt[1]})",
            f"<|1|> dual_feasible: u={u}",
            f"<|2|> c^T x={c1}*{x_pt[0]}+{c2}*{x_pt[1]}={_fmt(value)}",
            f"<|3|> b^T u={b}*{u}={_fmt(value)}",
            "<|4|> gap=0",
            f"<|5|> opt={_fmt(value)}",
        )
    if selected == "degenerate_face":
        s = _rng.randint(2, 12)
        return f"max x+y, x+y<={s}", f"{s}", (
            f"<|0|> primal_feasible: x=({s},0)",
            "<|1|> dual_feasible: u=1",
            f"<|2|> c^T x={s}",
            f"<|3|> b^T u={s}*1={s}",
            f"<|4|> face={{{_point((Fraction(s), Fraction(0)))},{_point((Fraction(0), Fraction(s)))}}}",
            f"<|5|> opt={s}",
        )
    s = _rng.randint(1, 12)
    return f"zero objective strong duality, x+y<={s}", "0", (
        "<|0|> primal_feasible: x=(0,0)",
        "<|1|> dual_feasible: y=(0,0)",
        "<|2|> c^T x=0",
        "<|3|> b^T y=0",
        "<|4|> gap=0",
        "<|5|> opt=0",
    )


def _b_67_6(selected: str, _rng: random.Random) -> tuple[str, str, tuple[str, ...]]:
    if selected == "quadratic_kkt_assembly":
        a = _rng.randint(0, 9)
        b = _rng.randint(0, 9)
        gap = _rng.randint(1, 8)
        s = a + b + gap
        x = Fraction(a) + Fraction(gap, 2)
        y = Fraction(b) + Fraction(gap, 2)
        lam = Fraction(gap)
        value = (x - a) ** 2 + (y - b) ** 2
        point = (x, y)
        return f"min (x-{a})^2+(y-{b})^2, x+y>={s}", f"{_fmt(value)} at {_point(point)}", (
            f"<|0|> g={s}-x-y<=0",
            f"<|1|> stationarity: 2(x-{a})-lambda=0; 2(y-{b})-lambda=0",
            f"<|2|> x-y={a - b}; x+y={s}",
            f"<|3|> x*={_point(point)}; lambda={_fmt(lam)}",
            "<|4|> lambda>=0; lambda g=0",
            f"<|5|> opt={_fmt(value)} at {_point(point)}",
        )
    if selected == "lp_dual_vertex_assembly":
        a = _rng.randint(1, 8)
        b = _rng.randint(1, 8)
        c1 = _rng.randint(1, 6)
        c2 = _rng.randint(1, 6)
        vertices = (
            (Fraction(0), Fraction(0)), (Fraction(0), Fraction(b)),
            (Fraction(a), Fraction(0)), (Fraction(a), Fraction(b)),
        )
        vals = tuple(_dot((Fraction(c1), Fraction(c2)), v) for v in vertices)
        value = max(vals)
        surface = f"LP vertex plus dual certificate, x<={a},y<={b}, obj {c1}x+{c2}y"
        return surface, f"{_fmt(value)} at ({a},{b})", (
            "<|0|> V={" + ",".join(_point(v) for v in vertices) + "}",
            f"<|1|> c^T V={','.join(_fmt(v) for v in vals)}",
            f"<|2|> primal x=({a},{b}); value={_fmt(value)}",
            f"<|3|> dual y=({c1},{c2}); value={_fmt(value)}",
            "<|4|> gap=0",
            f"<|5|> opt={_fmt(value)} at ({a},{b})",
        )
    if selected == "equality_nonnegative_assembly":
        c = _rng.randint(2, 20)
        point = (Fraction(c, 2), Fraction(c, 2))
        value = point[0] ** 2 + point[1] ** 2
        return f"min x^2+y^2, x+y={c}, x,y>=0", f"{_fmt(value)} at {_point(point)}", (
            f"<|0|> h=x+y-{c}=0; x,y>=0",
            "<|1|> stationarity: 2x+lambda=0; 2y+lambda=0",
            f"<|2|> x=y={_fmt(point[0])}",
            f"<|3|> inequality_slack=({_fmt(point[0])},{_fmt(point[1])})",
            f"<|4|> f{_point(point)}={_fmt(value)}",
            f"<|5|> opt={_fmt(value)} at {_point(point)}",
        )
    b1 = _rng.randint(2, 8)
    b2 = _rng.randint(0, b1 - 1)
    return f"constraints x>={b1},x<={b2}", "no feasible point", (
        f"<|0|> gates: x>={b1}; x<={b2}",
        "<|1|> D=empty",
        "<|2|> C=empty",
        "<|3|> dual_cert=not needed",
        "<|4|> opt=no feasible point",
    )


def _b_68_1(selected: str, _rng: random.Random) -> tuple[str, str, tuple[str, ...]]:
    if selected == "interval_schedule":
        intervals = _random_intervals(_rng)
        ordered = sorted(intervals, key=lambda item: (item[2], item[1]))
        lines = ["sort_f=" + ",".join(f"{n}[{s},{f}]" for n, s, f in ordered)]
        chosen: list[str] = []
        end: int | None = None
        for name, start, finish in ordered:
            if end is None:
                lines.append(f"{name}: {start}≥−∞ ✓; e={finish}")
            elif start >= end:
                lines.append(f"{name}: {start}≥{end} ✓; e={finish}")
            else:
                lines.append(f"{name}: {start}<{end} ✗")
                continue
            chosen.append(name)
            end = finish
        answer = f"{len(chosen)}: " + ",".join(chosen)
        lines.append(f"|S|={len(chosen)}")
        lines.append(f"opt={answer}")
        surface = "intervals " + ",".join(f"{n}[{s},{f}]" for n, s, f in intervals)
        return surface, answer, _numbered(lines)
    if selected == "coin_counterexample":
        coins = (1, 3, 4)
        # amount capped to [5,12] (was [5,14], token-budget fix 2026-07-26):
        # amount=14 is a genuine (1,3,4) counterexample (greedy=5, opt=4) but
        # its 13-line exhaustive `_coin_enumeration` dump renders to 555
        # tokens, over the 512 ceiling (proven by direct measurement, not
        # sampling -- every (amount, question-frame) pair in [5,14] was
        # checked). The only counterexamples in [5,14] are amount in
        # {6, 10, 14}; dropping 14 leaves {6, 10} (worst 390 tokens at
        # amount=10), still exercising the retry loop and the
        # greedy-fails-here fact the stage teaches. This is the INSTANCE
        # shrinking (smaller amount -> fewer enumerated combinations), not
        # the derivation: every (a,b,c) combination for the amounts that
        # remain is still enumerated in full.
        for _ in range(50):
            amount = _rng.randint(5, 12)
            chain, greedy_count = _coin_greedy_chain(coins, amount)
            enumeration, optimum = _coin_enumeration(coins, amount)
            if greedy_count != optimum:
                break
        else:  # pragma: no cover - (1,3,4) has counterexamples throughout this range
            amount = 6
            chain, greedy_count = _coin_greedy_chain(coins, amount)
            enumeration, optimum = _coin_enumeration(coins, amount)
        lines = [
            f"C={_fmt_set(coins)}; n={amount}",
            chain,
            f"|greedy|={greedy_count}",
            f"{max(coins)}a+{sorted(coins)[1]}b+1c={amount}; min a+b+c",
            *enumeration,
            f"{greedy_count}−{optimum}={greedy_count - optimum}≠0",
            f"opt={optimum}",
        ]
        return f"coins 1,3,4; amount {amount}", f"greedy={greedy_count}; opt={optimum}", _numbered(lines)
    if selected == "canonical_coin":
        coins = (1, 5, 10)
        # amount capped to [11,24] (was [11,47], token-budget fix 2026-07-26):
        # `_coin_enumeration`'s nested (a,b) loop over a 3-coin system is
        # quadratic in amount (30 enumerated lines at amount=47 vs 4 at
        # amount=11), and the worst draw at amount=47 measured 1176 tokens --
        # more than double the 512 ceiling. Direct per-amount measurement
        # (not sampling) shows amount<=24 tops out at 456 tokens (a 56-token
        # margin) while amount=25 jumps to 528 (over), so 24 is the real
        # cliff edge, not an arbitrary round number. [11,24] still draws 14
        # distinct amounts spanning optimal coin counts 2-6. This is the
        # INSTANCE shrinking, not the derivation: every (a,b,c) combination
        # for the amounts that remain is still enumerated in full.
        amount = _rng.randint(11, 24)
        chain, greedy_count = _coin_greedy_chain(coins, amount)
        enumeration, optimum = _coin_enumeration(coins, amount)
        lines = [
            f"C={_fmt_set(coins)}; n={amount}",
            chain,
            f"|greedy|={greedy_count}",
            f"{max(coins)}a+{sorted(coins)[1]}b+1c={amount}; min a+b+c",
            *enumeration,
            f"{greedy_count}−{optimum}={greedy_count - optimum}",
            f"opt={optimum}",
        ]
        return f"coins 1,5,10; amount {amount}", f"{optimum} coins", _numbered(lines)
    values = tuple(_rng.sample(range(2, 12), 3))
    weights = tuple(zip((chr(ord("A") + i) for i in range(3)), values))
    slots = _rng.randint(1, 2)
    lines = ["w: " + ",".join(f"{n}={v}" for n, v in weights) + f"; k={slots}"]
    scored: list[tuple[int, tuple[str, ...]]] = []
    for combo in itertools.combinations(weights, slots):
        names = tuple(n for n, _ in combo)
        total = sum(v for _, v in combo)
        lines.append(
            "{" + ",".join(names) + "}: " + "+".join(str(v) for _, v in combo) + f"={total}"
        )
        scored.append((total, names))
    best = max(total for total, _ in scored)
    chosen_names = next(names for total, names in scored if total == best)
    lines.append("max{" + ",".join(str(total) for total, _ in scored) + "}=" + str(best))
    answer = f"{best}: " + ",".join(chosen_names)
    lines.append(f"opt={answer}")
    surface = f"unit-time tasks weights {','.join(str(v) for v in values)} with {slots} slots"
    return surface, answer, _numbered(lines)


def _b_68_2(selected: str, _rng: random.Random) -> tuple[str, str, tuple[str, ...]]:
    nodes = ("S", "A", "B", "T")
    if selected == "dijkstra_nonnegative":
        w = {key: _rng.randint(1, 9) for key in ("SA", "SB", "AB", "AT", "BT")}
        edges = (
            ("S", "A", w["SA"]), ("S", "B", w["SB"]), ("A", "B", w["AB"]),
            ("A", "T", w["AT"]), ("B", "T", w["BT"]),
        )
        paths = _simple_paths(nodes, edges, "S", "T")
        cost, path = min(paths)
        dA = w["SA"]
        dB0 = w["SB"]
        dB = min(dB0, dA + w["AB"])
        dT0 = dA + w["AT"]
        dT = min(dT0, dB + w["BT"])
        assert Fraction(dT) == cost
        surface = f"S->A {w['SA']},S->B {w['SB']},A->B {w['AB']},A->T {w['AT']},B->T {w['BT']}"
        return surface, f"{_fmt(cost)} via {'->'.join(path)}", (
            "<|0|> edge_weights>=0",
            "<|1|> d(S)=0",
            f"<|2|> relax S: d(A)={dA},d(B)={dB0}",
            f"<|3|> relax A: d(B)={dB},d(T)={dT0}",
            f"<|4|> relax B: d(T)={dT}",
            f"<|5|> opt={_fmt(cost)}; path={'->'.join(path)}",
        )
    if selected == "negative_edge_no_cycle":
        w = {
            "SA": _rng.randint(1, 9),
            "SB": _rng.randint(1, 9),
            "AB": -_rng.randint(1, 6),
            "BT": _rng.randint(1, 9),
            "AT": _rng.randint(1, 9),
        }
        edges = (
            ("S", "A", w["SA"]), ("S", "B", w["SB"]), ("A", "B", w["AB"]),
            ("B", "T", w["BT"]), ("A", "T", w["AT"]),
        )
        assert not _has_negative_cycle(nodes, edges, "S")
        paths = _simple_paths(nodes, edges, "S", "T")
        cost, path = min(paths)
        dA = w["SA"]
        dB1 = min(w["SB"], dA + w["AB"])
        dT1 = min(dA + w["AT"], dB1 + w["BT"])
        assert Fraction(dT1) == cost
        surface = f"S->A {w['SA']},S->B {w['SB']},A->B {w['AB']},B->T {w['BT']},A->T {w['AT']}"
        return surface, f"{_fmt(cost)} via {'->'.join(path)}", (
            "<|0|> negative_edge=1",
            f"<|1|> BF pass1: d(A)={dA},d(B)={dB1},d(T)={dT1}",
            "<|2|> BF pass2: no_change",
            "<|3|> neg_cycle=0",
            f"<|4|> opt={_fmt(cost)}; path={'->'.join(path)}",
        )
    if selected == "negative_cycle":
        sub_nodes = ("S", "A", "B")
        s_a = _rng.randint(0, 5)
        ab = -_rng.randint(2, 7)
        ba = _rng.randint(1, abs(ab) - 1)
        edges = (("S", "A", s_a), ("A", "B", ab), ("B", "A", ba))
        assert _has_negative_cycle(sub_nodes, edges, "S")
        cycle_weight = ab + ba
        surface = f"S->A {s_a},A->B {ab},B->A {ba}"
        return surface, "negative cycle", (
            "<|0|> cycle=A->B->A",
            f"<|1|> weight={ab}+{ba}={cycle_weight}",
            "<|2|> reachable=1",
            "<|3|> shortest=undefined",
            "<|4|> opt=negative cycle",
        )
    w1 = _rng.randint(1, 9)
    w2 = _rng.randint(1, 9)
    return f"S->A {w1}, B->T {w2}", "no path", (
        "<|0|> source=S; target=T",
        "<|1|> reach={S,A}",
        "<|2|> T notin reach",
        "<|3|> opt=no path",
    )


def _b_68_3(selected: str, _rng: random.Random) -> tuple[str, str, tuple[str, ...]]:
    nodes = ("A", "B", "C", "D")
    if selected == "kruskal_unique":
        pairs = (("A", "B"), ("B", "C"), ("A", "C"), ("C", "D"), ("B", "D"))
        raw_weights = _rng.sample(range(1, 20), 5)
        edges = tuple((u, v, Fraction(w)) for (u, v), w in zip(pairs, raw_weights))
        result, lines = _kruskal_ledger(nodes, edges)
        assert result is not None
        total, tree = result
        names = ",".join(f"{u}{v}" for u, v, _ in tree)
        answer = f"{_fmt(total)}: {names}"
        surface = ",".join(f"{u}{v}{_fmt(w)}" for u, v, w in edges)
        return surface, answer, _numbered([*lines, f"MST={answer}"])
    if selected == "kruskal_tie":
        unit = _rng.randint(1, 9)
        diag = unit + _rng.randint(1, 9)
        edges = (
            ("A", "B", Fraction(unit)), ("B", "C", Fraction(unit)), ("C", "D", Fraction(unit)),
            ("D", "A", Fraction(unit)), ("A", "C", Fraction(diag)),
        )
        result, lines = _kruskal_ledger(nodes, edges)
        assert result is not None
        total, tree = result
        names = ",".join(f"{u}{v}" for u, v, _ in tree)
        answer = f"{_fmt(total)}: {names}"
        surface = ",".join(f"{u}{v}{_fmt(w)}" for u, v, w in edges)
        return surface, answer, _numbered([*lines, f"MST={answer}"])
    if selected == "disconnected_graph":
        sub_nodes = ("A", "B", "C")
        weight = _rng.randint(1, 9)
        edges = (("A", "B", Fraction(weight)),)
        result, lines = _kruskal_ledger(sub_nodes, edges)
        assert result is None
        prefix = ["V=" + _fmt_set(sub_nodes) + "; E={" + ",".join(f"{u}{v}" for u, v, _ in edges) + "}"]
        surface = f"AB{weight} with isolated C"
        return surface, "no spanning tree", _numbered([*prefix, *lines, "MST=no spanning tree"])
    sub_nodes = ("A", "B", "C")
    triangle_weights = _rng.sample(range(1, 20), 3)
    edges = (
        ("A", "B", Fraction(triangle_weights[0])),
        ("B", "C", Fraction(triangle_weights[1])),
        ("A", "C", Fraction(triangle_weights[2])),
    )
    heaviest = max(edges, key=lambda item: item[2])
    kept = tuple(item for item in edges if item is not heaviest)
    total = sum((w for _, _, w in kept), Fraction(0))
    names = ",".join(f"{u}{v}" for u, v, _ in kept)
    answer = f"{_fmt(total)}: {names}"
    lines = [
        "E=" + ",".join(f"{u}{v}{_fmt(w)}" for u, v, w in edges),
        # `->` joins node names, as 68.2 writes its paths (maintainer 2026-11-06): U+2212
        # folds to `-` in the comparator (`fold_dashes`), the ambiguous hyphen.
        "cycle=" + "->".join((*sub_nodes, sub_nodes[0])),
        "max{" + ",".join(_fmt(w) for _, _, w in edges) + "}=" + _fmt(heaviest[2])
        + f"={heaviest[0]}{heaviest[1]}",
        f"T=E∖{{{heaviest[0]}{heaviest[1]}}}={{{names}}}",
        f"|T|={len(kept)}=|V|−1",
        "w(T)=" + "+".join(_fmt(w) for _, _, w in kept) + f"={_fmt(total)}",
        f"MST={answer}",
    ]
    surface = f"triangle AB{triangle_weights[0]},BC{triangle_weights[1]},AC{triangle_weights[2]}"
    return surface, answer, _numbered(lines)


def _bijection_ledger(
    left: tuple[str, ...],
    right: tuple[str, ...],
    allowed: tuple[tuple[str, str], ...],
) -> tuple[tuple[tuple[str, str], ...] | None, tuple[str, ...]]:
    """Enumerate every left→right bijection and check it edge by edge."""

    allowed_set = set(allowed)
    lines = [
        "L=" + _fmt_set(left) + "; R=" + _fmt_set(right)
        + "; E={" + ",".join(f"{a}{b}" for a, b in allowed) + "}"
    ]
    found: tuple[tuple[str, str], ...] | None = None
    for perm in itertools.permutations(right, len(left)):
        pairs = tuple(zip(left, perm, strict=True))
        marks = ",".join(f"{a}→{b}" for a, b in pairs)
        checks = "; ".join(
            f"{a}{b}∈E ✓" if (a, b) in allowed_set else f"{a}{b}∉E ✗" for a, b in pairs
        )
        lines.append(f"{marks}: {checks}")
        if found is None and all(pair in allowed_set for pair in pairs):
            found = pairs
    return found, tuple(lines)


def _b_68_4(selected: str, _rng: random.Random) -> tuple[str, str, tuple[str, ...]]:
    if selected == "assignment_3x3":
        costs = tuple(tuple(_rng.randint(0, 9) for _ in range(3)) for _ in range(3))
        value, perms, lines = _assignment_ledger(costs)
        labels = tuple(chr(ord("A") + p) for p in perms[0])
        answer = f"{_fmt(value)}: {','.join(labels)}"
        surface = "costs " + str([list(row) for row in costs])
        return surface, answer, _numbered([*lines, f"opt={answer}"])
    if selected == "perfect_matching":
        left, right = ("L1", "L2"), ("R1", "R2")
        r_pick = _rng.choice(right)
        edges = (("L1", "R1"), ("L1", "R2"), ("L2", r_pick))
        size, match = _max_bipartite_matching(left, right, edges)
        found, lines = _bijection_ledger(left, right, edges)
        assert found == match
        # One notation for a matched pair: `L1→R2`, as the bijection ledger above
        # writes it (2026-11-06, W-GFIX39; the answer wrote `L1-R2`, a hyphen).
        text = ",".join(f"{a}→{b}" for a, b in match)
        answer = f"{size}: {text}"
        lines = [*lines, f"|M|={size}=min(|L|,|R|)", f"opt={answer}"]
        surface = "edges " + ",".join(f"{a}{b}" for a, b in edges)
        return surface, answer, _numbered(lines)
    if selected == "impossible_perfect":
        left, right = ("L1", "L2"), ("R1", "R2")
        r_pick = _rng.choice(right)
        edges = (("L1", r_pick), ("L2", r_pick))
        size, match = _max_bipartite_matching(left, right, edges)
        found, lines = _bijection_ledger(left, right, edges)
        assert found is None
        neighbors = sorted({b for a, b in edges if a in left})
        text = ",".join(f"{a}→{b}" for a, b in match)
        lines = [
            *lines,
            f"N({_fmt_set(left)})={_fmt_set(neighbors)}; |N|={len(neighbors)}<{len(left)}",
            f"max|M|={size}: {text}",
            "opt=no perfect matching",
        ]
        surface = "edges " + ",".join(f"{a}{b}" for a, b in edges)
        return surface, "no perfect matching", _numbered(lines)
    a = b = c = d = 0
    for _ in range(50):
        a = _rng.randint(0, 9)
        b = _rng.randint(0, 9)
        c = _rng.randint(0, 9)
        d = b + c - a
        if 0 <= d <= 9:
            break
    costs = ((a, b), (c, d))
    value, perms, lines = _assignment_ledger(costs)
    answer = f"{_fmt(value)}; ties={len(perms)}"
    lines = [*lines, f"|argmin|={len(perms)}", f"opt={answer}"]
    surface = "costs " + str([[a, b], [c, d]])
    return surface, answer, _numbered(lines)


def _b_68_5(selected: str, _rng: random.Random) -> tuple[str, str, tuple[str, ...]]:
    if selected == "binary_knapsack":
        weights = tuple(_rng.randint(1, 6) for _ in range(3))
        values = tuple(_rng.randint(1, 9) for _ in range(3))
        total_w = sum(weights)
        lo_cap = max(weights)
        hi_cap = max(lo_cap, total_w - 1)
        cap = _rng.randint(lo_cap, hi_cap)
        lines = [
            f"x∈{{0,1}}^{len(weights)}; w=({','.join(str(v) for v in weights)});"
            f" v=({','.join(str(v) for v in values)}); W={cap}"
        ]
        feasible: list[tuple[int, tuple[int, ...]]] = []
        for x in _binary_vectors(len(weights)):
            label = "".join(str(bit) for bit in x)
            w_terms = tuple(a for a, bit in zip(weights, x, strict=True) if bit)
            v_terms = tuple(a for a, bit in zip(values, x, strict=True) if bit)
            w = sum(w_terms)
            w_expr = "+".join(str(t) for t in w_terms) if w_terms else "0"
            if len(w_terms) > 1:
                w_expr = f"{w_expr}={w}"
            if w > cap:
                lines.append(f"{label}: w={w_expr}>{cap} ✗")
                continue
            value = sum(v_terms)
            v_expr = "+".join(str(t) for t in v_terms) if v_terms else "0"
            if len(v_terms) > 1:
                v_expr = f"{v_expr}={value}"
            lines.append(f"{label}: w={w_expr}≤{cap} ✓; v={v_expr}")
            feasible.append((value, x))
        best_value, best_x = max(feasible)
        lines.append("max{" + ",".join(str(v) for v, _ in feasible) + "}=" + str(best_value))
        answer = f"{best_value}: x={best_x}"
        lines.append(f"opt={answer}")
        surface = (
            f"weights {','.join(str(v) for v in weights)}; "
            f"values {','.join(str(v) for v in values)}; cap {cap}"
        )
        return surface, answer, _numbered(lines)
    if selected == "set_cover":
        m = 4
        universe = frozenset(range(1, m + 1))
        names = ("A", "B", "C", "D")
        sets: dict[str, set[int]] = {}
        for name in names:
            k = _rng.randint(1, m)
            sets[name] = set(_rng.sample(range(1, m + 1), k))
        union_all: set[int] = set()
        for name in names:
            union_all |= sets[name]
        missing = universe - union_all
        if missing:
            sets[names[-1]] |= missing
        lines = [
            "U=" + _fmt_set(universe) + "; "
            + ",".join(f"{name}={_fmt_set(sets[name])}" for name in names)
        ]
        best: tuple[str, ...] | None = None
        for r in range(1, len(names) + 1):
            for combo in itertools.combinations(names, r):
                covered: set[int] = set()
                for name in combo:
                    covered |= sets[name]
                expr = "∪".join(combo)
                if covered == universe:
                    best = combo
                    lines.append(f"{expr}={_fmt_set(covered)}=U ✓")
                    break
                lines.append(f"{expr}={_fmt_set(covered)}≠U")
            if best is not None:
                break
        assert best is not None
        answer = f"{len(best)}: {','.join(best)}"
        lines.append(f"opt={answer}")
        surface = "U=" + _fmt_set(universe) + "; " + ",".join(
            f"{name}" + "".join(str(v) for v in sorted(sets[name])) for name in names
        )
        return surface, answer, _numbered(lines)
    if selected == "lp_relaxation_gap":
        a = _rng.randint(2, 6)
        c = _rng.randint(1, 6)
        rhs = Fraction(_rng.randint(a + 1, 2 * a - 1))
        lines = [f"max {c}x+{c}y; {a}x+{a}y≤{_fmt(rhs)}; x,y∈{{0,1}}"]
        feasible_values: list[Fraction] = []
        for x in _binary_vectors(2):
            label = "".join(str(bit) for bit in x)
            used = Fraction(a * x[0] + a * x[1])
            used_expr = f"{a}·{x[0]}+{a}·{x[1]}"
            if used > rhs:
                lines.append(f"{label}: {used_expr}={_fmt(used)}>{_fmt(rhs)} ✗")
                continue
            value = Fraction(c * x[0] + c * x[1])
            value_expr = f"{c}·{x[0]}+{c}·{x[1]}"
            lines.append(
                f"{label}: {used_expr}={_fmt(used)}≤{_fmt(rhs)} ✓;"
                f" {value_expr}={_fmt(value)}"
            )
            feasible_values.append(value)
        ip = max(feasible_values)
        bound = rhs / a
        lp = c * bound
        lines.append("IP=max{" + ",".join(_fmt(v) for v in feasible_values) + "}=" + _fmt(ip))
        lines.append(f"0≤x,y≤1: {a}(x+y)≤{_fmt(rhs)} → x+y≤{_fmt(bound)}")
        lines.append(f"{c}(x+y)≤{c}·{_fmt(bound)}={_fmt(lp)}")
        lines.append(
            f"x=1,y={_fmt(bound - 1)}: {a}+{_fmt(a * (bound - 1))}={_fmt(rhs)}≤{_fmt(rhs)} ✓;"
            f" {c}+{_fmt(c * (bound - 1))}={_fmt(lp)}"
        )
        answer = f"IP={_fmt(ip)}; LP={_fmt(lp)}"
        lines.append(f"LP−IP={_fmt(lp)}−{_fmt(ip)}={_fmt(lp - ip)}")
        lines.append(f"opt={answer}")
        surface = f"max {c}x+{c}y; {a}x+{a}y<={_fmt(rhs)}; x,y binary"
        return surface, answer, _numbered(lines)
    threshold = _rng.randint(3, 5)
    lines = [f"x∈{{0,1}}^2; x₁+x₂≥{threshold}"]
    for x in _binary_vectors(2):
        label = "".join(str(bit) for bit in x)
        total = sum(x)
        lines.append(f"{label}: {x[0]}+{x[1]}={total}<{threshold} ✗")
    lines.append("opt=no feasible binary vector")
    return f"x1+x2>={threshold}, x in {{0,1}}^2", "no feasible binary vector", _numbered(lines)


def _b_68_6(selected: str, _rng: random.Random) -> tuple[str, str, tuple[str, ...]]:
    if selected == "vertex_cover_matching_bound":
        n = _rng.randint(3, 6)
        vertices = tuple(range(1, n + 1))
        edges = tuple((i, i + 1) for i in range(1, n))
        min_covers: list[tuple[int, ...]] = []
        for r in range(len(vertices) + 1):
            for candidate in itertools.combinations(vertices, r):
                if all(u in candidate or v in candidate for u, v in edges):
                    min_covers.append(candidate)
            if min_covers:
                break
        assert min_covers
        cover = min_covers[0]
        lines = ["E={" + ",".join(f"{u}{v}" for u, v in edges) + "}"]
        matching: list[tuple[int, int]] = []
        matched: set[int] = set()
        for u, v in edges:
            clash = sorted({u, v} & matched)
            if clash:
                lines.append(f"{u}{v}: {u}{v}∩M={_fmt_set(clash)}≠∅ ✗")
                continue
            matching.append((u, v))
            matched |= {u, v}
            names = ",".join(f"{a}{b}" for a, b in matching)
            lines.append(f"{u}{v}: {u}{v}∩M=∅ ✓; M={{{names}}}")
        lines.append(f"τ≥|M|={len(matching)}")
        lines.append("S=" + _fmt_set(cover))
        for u, v in edges:
            hit = sorted({u, v} & set(cover))
            lines.append(f"{u}{v}∩S={_fmt_set(hit)}≠∅ ✓")
        lines.append(f"τ≤|S|={len(cover)}")
        lines.append(f"{len(matching)}≤τ≤{len(cover)}")
        answer = f"{len(cover)}: {_fmt_set(cover)}"
        lines.append(f"opt={answer}")
        surface = "path edges " + ",".join(f"{u}{v}" for u, v in edges)
        return surface, answer, _numbered(lines)
    if selected == "tsp_cycle":
        nodes = ("A", "B", "C", "D")
        pairs = (("A", "B"), ("A", "C"), ("A", "D"), ("B", "C"), ("B", "D"), ("C", "D"))
        raw_weights = tuple(_rng.randint(1, 9) for _ in pairs)
        weighted = tuple((u, v, weight) for (u, v), weight in zip(pairs, raw_weights))
        w = {frozenset((u, v)): weight for u, v, weight in weighted}
        lines = ["w: " + ",".join(f"{u}{v}={weight}" for u, v, weight in weighted)]
        lines.append(f"|S_{len(nodes) - 1}|={_factorial(len(nodes) - 1)}")
        scored: list[tuple[int, tuple[str, ...]]] = []
        for perm in itertools.permutations(nodes[1:]):
            cycle = (nodes[0], *perm, nodes[0])
            terms = tuple(w[frozenset((cycle[i], cycle[i + 1]))] for i in range(len(cycle) - 1))
            value = sum(terms)
            lines.append(
                "->".join(cycle) + ": " + "+".join(str(t) for t in terms) + f"={value}"
            )
            scored.append((value, cycle))
        best_value = min(value for value, _ in scored)
        argmin = tuple(cycle for value, cycle in scored if value == best_value)
        best_cycle = min(argmin)
        lines.append("min{" + ",".join(str(value) for value, _ in scored) + "}=" + str(best_value))
        lines.append("argmin={" + ",".join("->".join(c) for c in argmin) + "}")
        if len(argmin) > 1:
            lines.append("≺".join("->".join(c) for c in sorted(argmin)))
        answer = f"{best_value}: {'->'.join(best_cycle)}"
        lines.append(f"opt={best_value}; cycle={'->'.join(best_cycle)}")
        # 2026-11-06 (W-GFIX39): every tour has an equal-weight reverse, so the
        # optimum is never one tour; the answer is the alphabetically first
        # optimal tour written from A (`min(argmin)`, the `≺` line). The question
        # now states the task and that form; before, it stated neither.
        surface = ("shortest tour from A on " + ",".join(f"{u}{v}{weight}" for u, v, weight in weighted)
                   + "; give the alphabetically first optimal tour")
        return surface, answer, _numbered(lines)
    if selected == "max_cut":
        order = 3
        pairs = ((0, 1), (1, 2), (0, 2))
        raw_weights = tuple(_rng.randint(1, 9) for _ in pairs)
        edges = tuple((u, v, weight) for (u, v), weight in zip(pairs, raw_weights))
        lines = [
            "V=" + _fmt_set(range(order)) + "; "
            + ",".join(f"w{u}{v}={weight}" for u, v, weight in edges),
            f"2^{order}={1 << order}",
        ]
        scored_masks: list[tuple[int, int]] = []
        for mask in range(1 << order):
            cut = tuple(
                (u, v, weight)
                for u, v, weight in edges
                if ((mask >> u) & 1) != ((mask >> v) & 1)
            )
            value = sum(weight for _, _, weight in cut)
            label = f"{mask:0{order}b}"
            if not cut:
                lines.append(f"{label}: ∅; 0")
            else:
                expr = "+".join(str(weight) for _, _, weight in cut)
                if len(cut) > 1:
                    expr = f"{expr}={value}"
                lines.append(
                    f"{label}: {{{','.join(f'{u}{v}' for u, v, _ in cut)}}}; {expr}"
                )
            scored_masks.append((value, mask))
        best_value = max(value for value, _ in scored_masks)
        argmax = tuple(mask for value, mask in scored_masks if value == best_value)
        best_mask = min(argmax)
        lines.append(
            "max{" + ",".join(str(value) for value, _ in scored_masks) + "}=" + str(best_value)
        )
        lines.append("argmax={" + ",".join(f"{m:0{order}b}" for m in argmax) + "}")
        if len(argmax) > 1:
            lines.append("≺".join(f"{m:0{order}b}" for m in sorted(argmax)))
        answer = f"{best_value}: mask={best_mask:0{order}b}"
        lines.append(f"opt={answer}")
        surface = "triangle weights " + ",".join(f"{u}{v}={weight}" for u, v, weight in edges)
        return surface, answer, _numbered(lines)
    m = _rng.randint(3, 5)
    universe = frozenset(range(1, m + 1))
    miss = _rng.randint(1, m)
    covered_pool = tuple(sorted(universe - {miss}))
    k = min(2, len(covered_pool))
    a_set = set(_rng.sample(covered_pool, k)) if k else set()
    b_set = set(_rng.sample(covered_pool, k)) if k else set()
    sets = {"A": a_set, "B": b_set}
    union: set[int] = set()
    for members in sets.values():
        union |= members
    missing = sorted(universe - union)
    lines = [
        "U=" + _fmt_set(universe) + "; "
        + ",".join(f"{name}={_fmt_set(members)}" for name, members in sets.items()),
        "∪".join(sets) + "=" + _fmt_set(union),
        "; ".join(f"{v}∈U; {v}∉" + "∪".join(sets) for v in missing),
        "opt=no exact cover",
    ]
    surface = (
        "exact cover U=" + _fmt_set(universe) + "; sets A"
        + "".join(str(v) for v in sorted(a_set)) + ",B" + "".join(str(v) for v in sorted(b_set))
    )
    return surface, "no exact cover", _numbered(lines)


_SPECS = (
    _Spec("67.1", "optimization_lagrange_67_1", "LagrangeEquality67_1Generator", "Lagrange equality constraints", Domain.ALGEBRA, ("line_quadratic_min", "product_line_max", "two_candidate_constraint", "singular_constraint_gate"), _b_67_1),
    _Spec("67.2", "optimization_kkt_67_2", "KKTInequality67_2Generator", "KKT inequality gates", Domain.ALGEBRA, ("active_lower_bound", "inactive_upper_bound", "box_left_active", "infeasible_gate"), _b_67_2),
    _Spec("67.3", "optimization_lp_vertices_67_3", "LPVertices67_3Generator", "linear programming vertices", Domain.ALGEBRA, ("polygon_max", "tie_edge", "infeasible_polytope", "unbounded_ray"), _b_67_3),
    _Spec("67.4", "optimization_dual_bounds_67_4", "DualBounds67_4Generator", "dual bounds", Domain.ALGEBRA, ("lp_upper_bound", "tight_upper_bound", "min_lower_bound", "dual_infeasible_gate"), _b_67_4),
    _Spec("67.5", "optimization_strong_duality_67_5", "StrongDuality67_5Generator", "strong duality lite", Domain.ALGEBRA, ("max_lp_match", "min_lp_match", "degenerate_face", "zero_objective"), _b_67_5),
    _Spec("67.6", "optimization_constrained_assembly_67_6", "ConstrainedAssembly67_6Generator", "constrained optimization assembly", Domain.ALGEBRA, ("quadratic_kkt_assembly", "lp_dual_vertex_assembly", "equality_nonnegative_assembly", "infeasible_assembly"), _b_67_6),
    _Spec("68.1", "optimization_greedy_68_1", "GreedyGates68_1Generator", "greedy choice gates", Domain.COMBINATORICS, ("interval_schedule", "coin_counterexample", "canonical_coin", "weight_independence"), _b_68_1),
    _Spec("68.2", "optimization_shortest_path_68_2", "ShortestPath68_2Generator", "shortest path optimization", Domain.COMBINATORICS, ("dijkstra_nonnegative", "negative_edge_no_cycle", "negative_cycle", "unreachable_target"), _b_68_2),
    _Spec("68.3", "optimization_mst_68_3", "MST68_3Generator", "minimum spanning tree", Domain.COMBINATORICS, ("kruskal_unique", "kruskal_tie", "disconnected_graph", "cycle_property"), _b_68_3),
    _Spec("68.4", "optimization_matching_68_4", "MatchingAssignment68_4Generator", "matching and assignment", Domain.COMBINATORICS, ("assignment_3x3", "perfect_matching", "impossible_perfect", "assignment_tie"), _b_68_4),
    _Spec("68.5", "optimization_integer_programming_68_5", "IntegerProgramming68_5Generator", "integer programming tiny cases", Domain.COMBINATORICS, ("binary_knapsack", "set_cover", "lp_relaxation_gap", "binary_infeasible"), _b_68_5),
    _Spec("68.6", "optimization_combinatorial_assembly_68_6", "CombinatorialAssembly68_6Generator", "combinatorial optimization assembly", Domain.COMBINATORICS, ("vertex_cover_matching_bound", "tsp_cycle", "max_cut", "exact_cover_infeasible"), _b_68_6),
)


def _register(spec: _Spec) -> None:
    cls = type(
        spec.class_name,
        (_OptimizationBase,),
        {"__module__": __name__, "_spec": spec, "__doc__": f"Generator for {spec.stage}: {spec.title}."},
    )
    globals()[spec.class_name] = GeneratorRegistry.register(spec.registry)(cls)
    __all__.append(spec.class_name)


for _spec in _SPECS:
    _register(_spec)
