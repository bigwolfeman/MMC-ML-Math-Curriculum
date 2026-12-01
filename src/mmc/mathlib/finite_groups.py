"""Brute-force finite group validators for executable algebra traces."""

from __future__ import annotations

import itertools
from dataclasses import dataclass
from math import factorial
from typing import Callable, Hashable, Iterable, Mapping

Element = Hashable
Operation = Callable[[Element, Element], Element]


@dataclass(frozen=True, slots=True)
class ValidationResult:
    valid: bool
    errors: tuple[str, ...] = ()
    details: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class FiniteGroup:
    elements: tuple[Element, ...]
    op: Operation
    identity: Element | None = None
    name: str = "G"

    def __post_init__(self) -> None:
        if len(set(self.elements)) != len(self.elements):
            raise ValueError("finite group carrier has duplicate elements")
        if not self.elements:
            raise ValueError("finite group carrier must be nonempty")

    @property
    def element_set(self) -> frozenset[Element]:
        return frozenset(self.elements)

    def operate(self, left: Element, right: Element) -> Element:
        return self.op(left, right)


def cyclic_group(n: int) -> FiniteGroup:
    if n < 1:
        raise ValueError("cyclic group order must be positive")
    return FiniteGroup(
        elements=tuple(range(n)),
        op=lambda a, b, modulus=n: (int(a) + int(b)) % modulus,
        identity=0,
        name=f"Z_{n}",
    )


def permutation_compose(left: tuple[int, ...], right: tuple[int, ...]) -> tuple[int, ...]:
    """Return left after right for permutations encoded by images of 0..n-1."""

    if len(left) != len(right):
        raise ValueError("permutations must have the same degree")
    return tuple(left[right[index]] for index in range(len(left)))


def permutation_inverse(perm: tuple[int, ...]) -> tuple[int, ...]:
    inverse = [0] * len(perm)
    for index, image in enumerate(perm):
        inverse[image] = index
    return tuple(inverse)


def symmetric_group(degree: int) -> FiniteGroup:
    if degree < 1:
        raise ValueError("permutation degree must be positive")
    elements = tuple(itertools.permutations(range(degree)))
    if len(elements) != factorial(degree):
        raise AssertionError("permutation enumeration failed")
    identity = tuple(range(degree))
    return FiniteGroup(
        elements=elements,
        op=permutation_compose,
        identity=identity,
        name=f"S_{degree}",
    )


def validate_group(group: FiniteGroup) -> ValidationResult:
    errors: list[str] = []
    errors.extend(_closure_errors(group))
    errors.extend(_associativity_errors(group))
    identity = find_identity(group)
    if identity is None:
        errors.append("no two-sided identity")
    else:
        errors.extend(_inverse_errors(group, identity))
    details = (f"identity={identity!r}",) if identity is not None else ()
    return ValidationResult(valid=not errors, errors=tuple(errors), details=details)


def _closure_errors(group: FiniteGroup) -> list[str]:
    carrier = group.element_set
    errors: list[str] = []
    for a, b in itertools.product(group.elements, repeat=2):
        value = group.operate(a, b)
        if value not in carrier:
            errors.append(f"closure failed at {a!r}*{b!r}={value!r}")
            break
    return errors


def _associativity_errors(group: FiniteGroup) -> list[str]:
    errors: list[str] = []
    for a, b, c in itertools.product(group.elements, repeat=3):
        left = group.operate(group.operate(a, b), c)
        right = group.operate(a, group.operate(b, c))
        if left != right:
            errors.append(f"associativity failed at {a!r},{b!r},{c!r}")
            break
    return errors


def find_identity(group: FiniteGroup) -> Element | None:
    for e in group.elements:
        if all(group.operate(e, a) == a and group.operate(a, e) == a for a in group.elements):
            return e
    return None


def _inverse_errors(group: FiniteGroup, identity: Element) -> list[str]:
    errors: list[str] = []
    for a in group.elements:
        if not any(group.operate(a, b) == identity and group.operate(b, a) == identity for b in group.elements):
            errors.append(f"no two-sided inverse for {a!r}")
    return errors


def inverse(group: FiniteGroup, element: Element) -> Element | None:
    identity = find_identity(group)
    if identity is None:
        return None
    for candidate in group.elements:
        if group.operate(element, candidate) == identity and group.operate(candidate, element) == identity:
            return candidate
    return None


def element_order(group: FiniteGroup, element: Element) -> int:
    identity = find_identity(group)
    if identity is None:
        raise ValueError("element order requires a group identity")
    if element not in group.element_set:
        raise ValueError(f"{element!r} is not in {group.name}")
    value = identity
    for order in range(1, len(group.elements) + 1):
        value = group.operate(value, element)
        if value == identity:
            return order
    raise ValueError(f"{element!r} did not return to identity within |G| steps")


def generated_subgroup(group: FiniteGroup, generators: Iterable[Element]) -> frozenset[Element]:
    validate_member_subset(group, generators)
    identity = find_identity(group)
    if identity is None:
        raise ValueError("generated subgroup requires a group identity")
    seen: set[Element] = {identity}
    frontier = set(generators) | {identity}
    while frontier:
        current = frontier.pop()
        if current not in seen:
            seen.add(current)
        for a, b in itertools.product(tuple(seen), (current,)):
            for value in (group.operate(a, b), group.operate(b, a)):
                if value not in seen:
                    frontier.add(value)
    return frozenset(seen)


def validate_member_subset(group: FiniteGroup, subset: Iterable[Element]) -> frozenset[Element]:
    frozen = frozenset(subset)
    missing = frozen - group.element_set
    if missing:
        raise ValueError(f"subset contains nonmembers {sorted(missing, key=repr)!r}")
    return frozen


def validate_subgroup(group: FiniteGroup, subset: Iterable[Element]) -> ValidationResult:
    H = validate_member_subset(group, subset)
    errors: list[str] = []
    if not H:
        errors.append("subgroup subset is empty")
        return ValidationResult(False, tuple(errors))
    identity = find_identity(group)
    if identity is None:
        errors.append("ambient structure has no identity")
    elif identity not in H:
        errors.append("subgroup subset omits identity")
    for a, b in itertools.product(H, repeat=2):
        if group.operate(a, b) not in H:
            errors.append(f"subgroup closure failed at {a!r}*{b!r}")
            break
    if identity is not None:
        for a in H:
            inv = inverse(group, a)
            if inv not in H:
                errors.append(f"subgroup inverse failed for {a!r}")
                break
    return ValidationResult(valid=not errors, errors=tuple(errors), details=(f"order={len(H)}",))


def left_coset(group: FiniteGroup, element: Element, subset: Iterable[Element]) -> frozenset[Element]:
    H = validate_member_subset(group, subset)
    return frozenset(group.operate(element, h) for h in H)


def right_coset(group: FiniteGroup, subset: Iterable[Element], element: Element) -> frozenset[Element]:
    H = validate_member_subset(group, subset)
    return frozenset(group.operate(h, element) for h in H)


def cosets(group: FiniteGroup, subset: Iterable[Element], *, side: str = "left") -> tuple[frozenset[Element], ...]:
    H = validate_member_subset(group, subset)
    if not validate_subgroup(group, H).valid:
        raise ValueError("cosets require a subgroup")
    remaining = set(group.elements)
    result: list[frozenset[Element]] = []
    while remaining:
        representative = next(iter(remaining))
        coset = left_coset(group, representative, H) if side == "left" else right_coset(group, H, representative)
        result.append(coset)
        remaining -= set(coset)
    return tuple(result)


def validate_coset_partition(group: FiniteGroup, subset: Iterable[Element]) -> ValidationResult:
    subgroup = validate_subgroup(group, subset)
    if not subgroup.valid:
        return ValidationResult(False, ("cosets require subgroup", *subgroup.errors))
    parts = cosets(group, subset)
    union = frozenset().union(*parts)
    disjoint_size = sum(len(part) for part in parts)
    errors: list[str] = []
    if union != group.element_set:
        errors.append("cosets do not cover carrier")
    if disjoint_size != len(union):
        errors.append("cosets are not disjoint")
    return ValidationResult(valid=not errors, errors=tuple(errors), details=(f"index={len(parts)}",))


def is_normal_subgroup(group: FiniteGroup, subset: Iterable[Element]) -> ValidationResult:
    H = validate_member_subset(group, subset)
    subgroup = validate_subgroup(group, H)
    if not subgroup.valid:
        return ValidationResult(False, ("normality requires subgroup", *subgroup.errors))
    errors: list[str] = []
    for g in group.elements:
        if left_coset(group, g, H) != right_coset(group, H, g):
            errors.append(f"left/right cosets differ for {g!r}")
            break
    return ValidationResult(valid=not errors, errors=tuple(errors), details=(f"order={len(H)}",))


def quotient_group(group: FiniteGroup, normal_subset: Iterable[Element]) -> FiniteGroup:
    H = validate_member_subset(group, normal_subset)
    normal = is_normal_subgroup(group, H)
    if not normal.valid:
        raise ValueError("; ".join(("quotient group requires normal subgroup", *normal.errors)))
    quotient_elements = cosets(group, H)

    def operate(left: frozenset[Element], right: frozenset[Element]) -> frozenset[Element]:
        target = frozenset(group.operate(a, b) for a in left for b in right)
        for coset in quotient_elements:
            if target <= coset:
                return coset
        raise ValueError("quotient operation is not well-defined")

    identity = next(coset for coset in quotient_elements if find_identity(group) in coset)
    return FiniteGroup(
        elements=quotient_elements,
        op=operate,
        identity=identity,
        name=f"{group.name}/H",
    )


def validate_group_homomorphism(
    domain: FiniteGroup,
    codomain: FiniteGroup,
    mapping: Mapping[Element, Element],
) -> ValidationResult:
    errors: list[str] = []
    if set(mapping) != domain.element_set:
        errors.append("mapping domain does not match carrier")
    if not set(mapping.values()) <= codomain.element_set:
        errors.append("mapping value outside codomain")
    for a, b in itertools.product(domain.elements, repeat=2):
        if a not in mapping or b not in mapping:
            continue
        left = mapping[domain.operate(a, b)]
        right = codomain.operate(mapping[a], mapping[b])
        if left != right:
            errors.append(f"homomorphism failed at {a!r},{b!r}: {left!r}!={right!r}")
            break
    return ValidationResult(valid=not errors, errors=tuple(errors))


def kernel(domain: FiniteGroup, codomain: FiniteGroup, mapping: Mapping[Element, Element]) -> frozenset[Element]:
    identity = find_identity(codomain)
    if identity is None:
        raise ValueError("codomain identity required for kernel")
    return frozenset(element for element in domain.elements if mapping[element] == identity)


def image(mapping: Mapping[Element, Element]) -> frozenset[Element]:
    return frozenset(mapping.values())


def validate_group_isomorphism(
    domain: FiniteGroup,
    codomain: FiniteGroup,
    mapping: Mapping[Element, Element],
) -> ValidationResult:
    errors: list[str] = []
    if set(mapping) != domain.element_set:
        errors.append("isomorphism mapping domain mismatch")
    if set(mapping.values()) != codomain.element_set or len(set(mapping.values())) != len(domain.elements):
        errors.append("isomorphism mapping is not bijective")
    hom = validate_group_homomorphism(domain, codomain, mapping)
    if not hom.valid:
        errors.extend(hom.errors)
    return ValidationResult(valid=not errors, errors=tuple(errors))


def validate_group_action(
    group: FiniteGroup,
    points: Iterable[Element],
    action: Callable[[Element, Element], Element],
) -> ValidationResult:
    X = tuple(points)
    X_set = frozenset(X)
    identity = find_identity(group)
    errors: list[str] = []
    if identity is None:
        errors.append("action requires group identity")
        return ValidationResult(False, tuple(errors))
    for g, x in itertools.product(group.elements, X):
        if action(g, x) not in X_set:
            errors.append(f"action leaves point set at {g!r},{x!r}")
            break
    for x in X:
        if action(identity, x) != x:
            errors.append(f"identity action failed at {x!r}")
            break
    for g, h, x in itertools.product(group.elements, group.elements, X):
        if action(group.operate(g, h), x) != action(g, action(h, x)):
            errors.append(f"action law failed at {g!r},{h!r},{x!r}")
            break
    return ValidationResult(valid=not errors, errors=tuple(errors))
