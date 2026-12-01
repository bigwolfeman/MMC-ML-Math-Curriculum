"""Exact finite-domain helpers for post-IMO generators and oracles."""

from __future__ import annotations

from collections import deque
from fractions import Fraction
from itertools import product
from math import comb
from typing import Iterable, Mapping, Sequence


Pair = tuple[int | str, int | str]


def fraction_text(value: Fraction | int) -> str:
    value = value if isinstance(value, Fraction) else Fraction(value, 1)
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def sorted_unique(items: Iterable[int | str]) -> tuple[int | str, ...]:
    return tuple(sorted(set(items), key=lambda item: (str(type(item)), item)))


# --- clean brace-free renderers (shared by the stage-35 generator and oracle so
# their answer strings are byte-identical; no Python-repr / JSON-quote noise) ---
def render_list(xs: Iterable[object]) -> str:
    return "[" + ",".join(str(x) for x in xs) + "]"


def render_rel(pairs: Iterable[Sequence[object]]) -> str:
    return "[" + ",".join(f"({a},{b})" for a, b in pairs) + "]"


def render_map(mapping: Mapping[object, object]) -> str:
    return "(" + ",".join(f"{k}:{mapping[k]}" for k in sorted(mapping, key=str)) + ")"


def canonical_relation(pairs: Iterable[Sequence[int | str]]) -> tuple[Pair, ...]:
    return tuple(sorted({(pair[0], pair[1]) for pair in pairs}, key=lambda pair: (pair[0], pair[1])))


def cartesian_product(left: Iterable[int | str], right: Iterable[int | str]) -> tuple[Pair, ...]:
    return tuple(product(sorted_unique(left), sorted_unique(right)))


def finite_probability(favorable: Iterable[int | str], sample_space: Iterable[int | str]) -> Fraction:
    space = sorted_unique(sample_space)
    if not space:
        raise ValueError("sample space must be non-empty")
    fav = set(favorable)
    if not fav.issubset(set(space)):
        raise ValueError("favorable outcomes must be a subset of the sample space")
    return Fraction(len(fav), len(space))


def conditional_probability(event: Iterable[int | str], condition: Iterable[int | str]) -> Fraction | None:
    condition_set = set(condition)
    if not condition_set:
        return None
    return Fraction(len(set(event) & condition_set), len(condition_set))


def binomial_probability(n: int, k: int, p: Fraction) -> Fraction:
    if n < 0 or k < 0 or k > n:
        raise ValueError("binomial requires 0 <= k <= n")
    if p < 0 or p > 1:
        raise ValueError("probability must lie in [0, 1]")
    return Fraction(comb(n, k), 1) * (p**k) * ((1 - p) ** (n - k))


def geometric_probability(k: int, p: Fraction) -> Fraction:
    if k <= 0:
        raise ValueError("first-success index must be positive")
    if p < 0 or p > 1:
        raise ValueError("probability must lie in [0, 1]")
    return ((1 - p) ** (k - 1)) * p


def finite_mean(values: Sequence[int], weights: Sequence[int] | None = None) -> Fraction:
    if not values:
        raise ValueError("mean requires at least one value")
    if weights is None:
        return Fraction(sum(values), len(values))
    if len(values) != len(weights):
        raise ValueError("weights must match values")
    if any(weight < 0 for weight in weights):
        raise ValueError("weights must be non-negative")
    total_weight = sum(weights)
    if total_weight <= 0:
        raise ValueError("total weight must be positive")
    return Fraction(sum(value * weight for value, weight in zip(values, weights)), total_weight)


def finite_variance(values: Sequence[int], weights: Sequence[int] | None = None) -> Fraction:
    mean = finite_mean(values, weights)
    if weights is None:
        return sum((Fraction(value) - mean) ** 2 for value in values) / len(values)
    total_weight = sum(weights)
    return sum(weight * ((Fraction(value) - mean) ** 2) for value, weight in zip(values, weights)) / total_weight


def finite_median(values: Sequence[int]) -> Fraction:
    if not values:
        raise ValueError("median requires at least one value")
    ordered = sorted(values)
    mid = len(ordered) // 2
    if len(ordered) % 2:
        return Fraction(ordered[mid], 1)
    return Fraction(ordered[mid - 1] + ordered[mid], 2)


def finite_modes(values: Sequence[int]) -> tuple[int, ...]:
    if not values:
        raise ValueError("mode requires at least one value")
    counts = {value: values.count(value) for value in set(values)}
    high = max(counts.values())
    return tuple(sorted(value for value, count in counts.items() if count == high))


def covariance(xs: Sequence[int], ys: Sequence[int]) -> Fraction:
    if len(xs) != len(ys) or not xs:
        raise ValueError("covariance requires equally sized non-empty samples")
    mean_x = finite_mean(xs)
    mean_y = finite_mean(ys)
    return sum((Fraction(x) - mean_x) * (Fraction(y) - mean_y) for x, y in zip(xs, ys)) / len(xs)


def is_total_map(domain: Iterable[int | str], codomain: Iterable[int | str], mapping: Mapping[int | str, int | str]) -> bool:
    domain_set = set(domain)
    codomain_set = set(codomain)
    return set(mapping) == domain_set and set(mapping.values()).issubset(codomain_set)


def image_set(mapping: Mapping[int | str, int | str]) -> tuple[int | str, ...]:
    return sorted_unique(mapping.values())


def is_injective(domain: Iterable[int | str], mapping: Mapping[int | str, int | str]) -> bool:
    values = [mapping[item] for item in domain if item in mapping]
    return len(values) == len(set(values))


def is_surjective(codomain: Iterable[int | str], mapping: Mapping[int | str, int | str]) -> bool:
    return set(codomain) == set(mapping.values())


def compose_maps(
    first: Mapping[int | str, int | str],
    second: Mapping[int | str, int | str],
) -> dict[int | str, int | str]:
    return {key: second[value] for key, value in first.items() if value in second}


def inverse_map(mapping: Mapping[int | str, int | str]) -> dict[int | str, int | str] | None:
    if len(set(mapping.values())) != len(mapping):
        return None
    return {value: key for key, value in mapping.items()}


def is_reflexive(domain: Iterable[int | str], relation: Iterable[Sequence[int | str]]) -> bool:
    rel = set(canonical_relation(relation))
    return all((item, item) in rel for item in domain)


def is_symmetric(relation: Iterable[Sequence[int | str]]) -> bool:
    rel = set(canonical_relation(relation))
    return all((b, a) in rel for a, b in rel)


def is_antisymmetric(relation: Iterable[Sequence[int | str]]) -> bool:
    rel = set(canonical_relation(relation))
    return all(a == b or (b, a) not in rel for a, b in rel)


def is_transitive(relation: Iterable[Sequence[int | str]]) -> bool:
    rel = set(canonical_relation(relation))
    return all((a, d) in rel for a, b in rel for c, d in rel if b == c)


def equivalence_classes(domain: Iterable[int | str], relation: Iterable[Sequence[int | str]]) -> tuple[tuple[int | str, ...], ...]:
    rel = set(canonical_relation(relation))
    unseen = set(domain)
    classes: list[tuple[int | str, ...]] = []
    while unseen:
        start = min(unseen)
        block = {item for item in unseen if (start, item) in rel and (item, start) in rel}
        classes.append(sorted_unique(block))
        unseen -= block
    return tuple(classes)


def is_partition(domain: Iterable[int | str], blocks: Iterable[Iterable[int | str]]) -> bool:
    domain_set = set(domain)
    seen: set[int | str] = set()
    for block in blocks:
        block_set = set(block)
        if not block_set or seen & block_set:
            return False
        seen |= block_set
    return seen == domain_set


def reflexive_closure(domain: Iterable[int | str], relation: Iterable[Sequence[int | str]]) -> tuple[Pair, ...]:
    return canonical_relation(tuple(relation) + tuple((item, item) for item in domain))


def transitive_closure(relation: Iterable[Sequence[int | str]]) -> tuple[Pair, ...]:
    closure = set(canonical_relation(relation))
    changed = True
    while changed:
        changed = False
        additions = {(a, d) for a, b in closure for c, d in closure if b == c and (a, d) not in closure}
        if additions:
            closure |= additions
            changed = True
    return canonical_relation(closure)


def cover_relations(domain: Iterable[int | str], relation: Iterable[Sequence[int | str]]) -> tuple[Pair, ...]:
    rel = set(canonical_relation(relation))
    covers: list[Pair] = []
    for a, b in rel:
        if a == b:
            continue
        if not any(c not in {a, b} and (a, c) in rel and (c, b) in rel for c in domain):
            covers.append((a, b))
    return canonical_relation(covers)


def graph_degrees(vertices: Iterable[int | str], edges: Iterable[Sequence[int | str]]) -> dict[int | str, int]:
    degrees = {vertex: 0 for vertex in vertices}
    for a, b in canonical_relation(edges):
        if a == b:
            degrees[a] += 2
        else:
            degrees[a] += 1
            degrees[b] += 1
    return degrees


def graph_connected(vertices: Iterable[int | str], edges: Iterable[Sequence[int | str]]) -> bool:
    vertex_tuple = sorted_unique(vertices)
    if not vertex_tuple:
        return True
    adjacency = {vertex: set() for vertex in vertex_tuple}
    for a, b in canonical_relation(edges):
        adjacency.setdefault(a, set()).add(b)
        adjacency.setdefault(b, set()).add(a)
    seen = {vertex_tuple[0]}
    queue: deque[int | str] = deque([vertex_tuple[0]])
    while queue:
        node = queue.popleft()
        for neighbor in adjacency.get(node, ()):
            if neighbor not in seen:
                seen.add(neighbor)
                queue.append(neighbor)
    return seen == set(vertex_tuple)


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
            raise ValueError(f"missing DFA transition for state={state!r}, symbol={symbol!r}") from exc
    return state, state in set(accept)
