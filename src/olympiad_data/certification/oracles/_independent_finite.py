"""Oracle-side INDEPENDENT recompute of the finite discrete-structures and
probability predicates used by stages 31 and 35.

These are deliberately a *separate implementation* from
``olympiad_data.core.exact_finite`` (which the generators use). An oracle that
recomputes an answer by calling the very same function the generator called is
verification theater: any bug (or monkeypatch) in that shared function makes the
generator emit a wrong answer AND makes the oracle "confirm" it, because both
evaluate identical code.

By grounding the oracle's recompute in this independent module, a wrong
generator (whether from a real bug in ``core.exact_finite`` or a deliberate
monkeypatch of it) is caught: the oracle computes the true answer here and
refutes the mismatch.

Every function is written to produce output that is byte-identical to its
``core.exact_finite`` counterpart on valid inputs, so certification of a
*correct* generator is unchanged.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Iterable, Mapping, Sequence


Pair = tuple[int | str, int | str]


# --- formatting (byte-identical to core.exact_finite renderers) -------------
def fraction_text(value: Fraction | int) -> str:
    frac = value if isinstance(value, Fraction) else Fraction(value, 1)
    return str(frac.numerator) if frac.denominator == 1 else f"{frac.numerator}/{frac.denominator}"


def sorted_unique(items: Iterable[int | str]) -> tuple[int | str, ...]:
    return tuple(sorted(set(items), key=lambda item: (str(type(item)), item)))


def render_list(xs: Iterable[object]) -> str:
    return "[" + ",".join(str(x) for x in xs) + "]"


def render_rel(pairs: Iterable[Sequence[object]]) -> str:
    return "[" + ",".join(f"({a},{b})" for a, b in pairs) + "]"


def render_map(mapping: Mapping[object, object]) -> str:
    return "(" + ",".join(f"{key}:{mapping[key]}" for key in sorted(mapping, key=str)) + ")"


def canonical_relation(pairs: Iterable[Sequence[int | str]]) -> tuple[Pair, ...]:
    unique = {(pair[0], pair[1]) for pair in pairs}
    return tuple(sorted(unique, key=lambda pair: (pair[0], pair[1])))


# --- set / relation / map predicates (independent recompute) ----------------
def cartesian_product(left: Iterable[int | str], right: Iterable[int | str]) -> tuple[Pair, ...]:
    return tuple((a, b) for a in sorted_unique(left) for b in sorted_unique(right))


def image_set(mapping: Mapping[int | str, int | str]) -> tuple[int | str, ...]:
    return sorted_unique(mapping.values())


def is_surjective(codomain: Iterable[int | str], mapping: Mapping[int | str, int | str]) -> bool:
    return set(codomain) == set(mapping.values())


def is_total_map(
    domain: Iterable[int | str],
    codomain: Iterable[int | str],
    mapping: Mapping[int | str, int | str],
) -> bool:
    return set(mapping) == set(domain) and set(mapping.values()) <= set(codomain)


def compose_maps(
    first: Mapping[int | str, int | str],
    second: Mapping[int | str, int | str],
) -> dict[int | str, int | str]:
    composed: dict[int | str, int | str] = {}
    for key, value in first.items():
        if value in second:
            composed[key] = second[value]
    return composed


def inverse_map(mapping: Mapping[int | str, int | str]) -> dict[int | str, int | str] | None:
    values = list(mapping.values())
    if len(set(values)) != len(values):
        return None
    return {value: key for key, value in mapping.items()}


def is_reflexive(domain: Iterable[int | str], relation: Iterable[Sequence[int | str]]) -> bool:
    rel = set(canonical_relation(relation))
    return all((item, item) in rel for item in domain)


def is_symmetric(relation: Iterable[Sequence[int | str]]) -> bool:
    rel = set(canonical_relation(relation))
    return all((b, a) in rel for (a, b) in rel)


def is_antisymmetric(relation: Iterable[Sequence[int | str]]) -> bool:
    rel = set(canonical_relation(relation))
    for a, b in rel:
        if a != b and (b, a) in rel:
            return False
    return True


def is_transitive(relation: Iterable[Sequence[int | str]]) -> bool:
    rel = set(canonical_relation(relation))
    for a, b in rel:
        for c, d in rel:
            if b == c and (a, d) not in rel:
                return False
    return True


def is_partition(domain: Iterable[int | str], blocks: Iterable[Iterable[int | str]]) -> bool:
    domain_set = set(domain)
    seen: set[int | str] = set()
    for block in blocks:
        block_set = set(block)
        if not block_set:
            return False
        if seen & block_set:
            return False
        seen |= block_set
    return seen == domain_set


def reflexive_closure(
    domain: Iterable[int | str],
    relation: Iterable[Sequence[int | str]],
) -> tuple[Pair, ...]:
    pairs = {(p[0], p[1]) for p in relation}
    pairs |= {(item, item) for item in domain}
    return canonical_relation(pairs)


def transitive_closure(relation: Iterable[Sequence[int | str]]) -> tuple[Pair, ...]:
    # Warshall-style fixpoint over the nodes appearing in the relation. Distinct
    # in structure from core.exact_finite's pair-join loop, but the transitive
    # closure of a relation is unique, so the canonical output matches exactly.
    closure = {(p[0], p[1]) for p in relation}
    nodes = {x for pair in closure for x in pair}
    for k in nodes:
        for i in nodes:
            if (i, k) in closure:
                for j in nodes:
                    if (k, j) in closure:
                        closure.add((i, j))
    return canonical_relation(closure)


def cover_relations(
    domain: Iterable[int | str],
    relation: Iterable[Sequence[int | str]],
) -> tuple[Pair, ...]:
    rel = set(canonical_relation(relation))
    domain_list = list(domain)
    covers: list[Pair] = []
    for a, b in rel:
        if a == b:
            continue
        mediated = any(
            c not in (a, b) and (a, c) in rel and (c, b) in rel
            for c in domain_list
        )
        if not mediated:
            covers.append((a, b))
    return canonical_relation(covers)


def graph_degrees(
    vertices: Iterable[int | str],
    edges: Iterable[Sequence[int | str]],
) -> dict[int | str, int]:
    degrees = {vertex: 0 for vertex in vertices}
    for a, b in canonical_relation(edges):
        if a == b:
            degrees[a] += 2
        else:
            degrees[a] += 1
            degrees[b] += 1
    return degrees


def graph_connected(
    vertices: Iterable[int | str],
    edges: Iterable[Sequence[int | str]],
) -> bool:
    verts = sorted_unique(vertices)
    if not verts:
        return True
    adjacency: dict[int | str, set[int | str]] = {vertex: set() for vertex in verts}
    for a, b in canonical_relation(edges):
        adjacency.setdefault(a, set()).add(b)
        adjacency.setdefault(b, set()).add(a)
    stack = [verts[0]]
    seen = {verts[0]}
    while stack:
        node = stack.pop()
        for neighbor in adjacency.get(node, ()):
            if neighbor not in seen:
                seen.add(neighbor)
                stack.append(neighbor)
    return seen == set(verts)


def dfa_run(
    *,
    start: str,
    accept: Iterable[str],
    transitions: Mapping[str, Mapping[str, str]],
    word: str,
) -> tuple[str, bool]:
    state = start
    for symbol in word:
        try:
            state = transitions[state][symbol]
        except KeyError as exc:
            raise ValueError(
                f"missing DFA transition for state={state!r}, symbol={symbol!r}"
            ) from exc
    return state, state in set(accept)


# --- probability (independent recompute) ------------------------------------
def _n_choose_k(n: int, k: int) -> int:
    # Independent binomial coefficient (multiplicative form) so the oracle does
    # not depend on the same math.comb path the generator's helper uses.
    if k < 0 or k > n:
        return 0
    k = min(k, n - k)
    result = 1
    for i in range(k):
        result = result * (n - i) // (i + 1)
    return result


def binomial_probability(n: int, k: int, p: Fraction) -> Fraction:
    if n < 0 or k < 0 or k > n:
        raise ValueError("binomial requires 0 <= k <= n")
    if p < 0 or p > 1:
        raise ValueError("probability must lie in [0, 1]")
    return Fraction(_n_choose_k(n, k), 1) * (p ** k) * ((1 - p) ** (n - k))


def geometric_probability(k: int, p: Fraction) -> Fraction:
    if k <= 0:
        raise ValueError("first-success index must be positive")
    if p < 0 or p > 1:
        raise ValueError("probability must lie in [0, 1]")
    return ((1 - p) ** (k - 1)) * p
