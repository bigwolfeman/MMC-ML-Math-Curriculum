"""Brute-force finite ring and quotient-ring validators."""

from __future__ import annotations

import itertools
from dataclasses import dataclass
from math import gcd
from typing import Callable, Hashable, Iterable, Mapping

from olympiad_data.mathlib.finite_groups import (
    Element,
    FiniteGroup,
    ValidationResult,
    validate_group,
    validate_member_subset,
    validate_subgroup,
)

RingOp = Callable[[Hashable, Hashable], Hashable]


@dataclass(frozen=True, slots=True)
class FiniteRing:
    elements: tuple[Element, ...]
    add: RingOp
    mul: RingOp
    zero: Element | None = None
    one: Element | None = None
    name: str = "R"

    def __post_init__(self) -> None:
        if len(set(self.elements)) != len(self.elements):
            raise ValueError("finite ring carrier has duplicate elements")
        if not self.elements:
            raise ValueError("finite ring carrier must be nonempty")

    @property
    def element_set(self) -> frozenset[Element]:
        return frozenset(self.elements)


def zn_ring(n: int) -> FiniteRing:
    if n < 1:
        raise ValueError("Z/nZ requires n >= 1")
    one = 0 if n == 1 else 1
    return FiniteRing(
        elements=tuple(range(n)),
        add=lambda a, b, modulus=n: (int(a) + int(b)) % modulus,
        mul=lambda a, b, modulus=n: (int(a) * int(b)) % modulus,
        zero=0,
        one=one,
        name=f"Z_{n}",
    )


def additive_group(ring: FiniteRing) -> FiniteGroup:
    return FiniteGroup(ring.elements, ring.add, identity=ring.zero, name=f"{ring.name}_add")


def find_zero(ring: FiniteRing) -> Element | None:
    for z in ring.elements:
        if all(ring.add(z, a) == a and ring.add(a, z) == a for a in ring.elements):
            return z
    return None


def find_one(ring: FiniteRing) -> Element | None:
    for e in ring.elements:
        if all(ring.mul(e, a) == a and ring.mul(a, e) == a for a in ring.elements):
            return e
    return None


def validate_ring(ring: FiniteRing) -> ValidationResult:
    errors: list[str] = []
    carrier = ring.element_set
    for a, b in itertools.product(ring.elements, repeat=2):
        if ring.add(a, b) not in carrier:
            errors.append(f"addition closure failed at {a!r}+{b!r}")
            break
        if ring.mul(a, b) not in carrier:
            errors.append(f"multiplication closure failed at {a!r}*{b!r}")
            break
    add_group = validate_group(additive_group(ring))
    if not add_group.valid:
        errors.extend(f"additive group: {error}" for error in add_group.errors)
    for a, b in itertools.product(ring.elements, repeat=2):
        if ring.add(a, b) != ring.add(b, a):
            errors.append(f"addition is not commutative at {a!r},{b!r}")
            break
    for a, b, c in itertools.product(ring.elements, repeat=3):
        if ring.mul(ring.mul(a, b), c) != ring.mul(a, ring.mul(b, c)):
            errors.append(f"multiplication associativity failed at {a!r},{b!r},{c!r}")
            break
    for a, b, c in itertools.product(ring.elements, repeat=3):
        if ring.mul(a, ring.add(b, c)) != ring.add(ring.mul(a, b), ring.mul(a, c)):
            errors.append(f"left distributivity failed at {a!r},{b!r},{c!r}")
            break
        if ring.mul(ring.add(a, b), c) != ring.add(ring.mul(a, c), ring.mul(b, c)):
            errors.append(f"right distributivity failed at {a!r},{b!r},{c!r}")
            break
    details = tuple(detail for detail in (f"zero={find_zero(ring)!r}", f"one={find_one(ring)!r}") if detail)
    return ValidationResult(valid=not errors, errors=tuple(errors), details=details)


def is_multiplication_commutative(ring: FiniteRing) -> bool:
    return all(ring.mul(a, b) == ring.mul(b, a) for a, b in itertools.product(ring.elements, repeat=2))


def units(ring: FiniteRing) -> frozenset[Element]:
    one = find_one(ring)
    if one is None:
        return frozenset()
    result = {
        a
        for a in ring.elements
        if any(ring.mul(a, b) == one and ring.mul(b, a) == one for b in ring.elements)
    }
    return frozenset(result)


def zero_divisors(ring: FiniteRing) -> frozenset[Element]:
    zero = find_zero(ring)
    if zero is None:
        return frozenset()
    return frozenset(
        a
        for a in ring.elements
        if a != zero
        and any(b != zero and (ring.mul(a, b) == zero or ring.mul(b, a) == zero) for b in ring.elements)
    )


def nilpotents(ring: FiniteRing) -> frozenset[Element]:
    zero = find_zero(ring)
    if zero is None:
        return frozenset()
    result: set[Element] = set()
    for a in ring.elements:
        value = a
        for _ in range(1, len(ring.elements) + 1):
            if value == zero:
                if a != zero:
                    result.add(a)
                break
            value = ring.mul(value, a)
    return frozenset(result)


def validate_field(ring: FiniteRing) -> ValidationResult:
    ring_result = validate_ring(ring)
    errors = list(ring_result.errors)
    zero = find_zero(ring)
    one = find_one(ring)
    if zero is None or one is None:
        errors.append("field requires zero and one")
    elif zero == one:
        errors.append("field requires 0 != 1")
    if not is_multiplication_commutative(ring):
        errors.append("field multiplication must be commutative")
    unit_set = units(ring)
    if zero is not None:
        for a in ring.elements:
            if a != zero and a not in unit_set:
                errors.append(f"nonzero element {a!r} is not a unit")
                break
    return ValidationResult(valid=not errors, errors=tuple(errors), details=(f"units={len(unit_set)}",))


def zn_is_field_by_units(n: int) -> bool:
    if n <= 1:
        return False
    return validate_field(zn_ring(n)).valid


def validate_integral_domain(ring: FiniteRing) -> ValidationResult:
    field_like = validate_ring(ring)
    errors = list(field_like.errors)
    zero = find_zero(ring)
    one = find_one(ring)
    if zero is None or one is None or zero == one:
        errors.append("integral domain requires 0 != 1 and a multiplicative identity")
    if not is_multiplication_commutative(ring):
        errors.append("integral domain requires commutative multiplication")
    zds = zero_divisors(ring)
    if zds:
        errors.append(f"zero divisors present: {sorted(zds, key=repr)!r}")
    return ValidationResult(valid=not errors, errors=tuple(errors))


def zn_units_by_gcd(n: int) -> frozenset[int]:
    if n < 1:
        raise ValueError("modulus must be positive")
    return frozenset(a for a in range(n) if gcd(a, n) == 1)


def multiples_ideal_zn(n: int, divisor: int) -> frozenset[int]:
    if n < 1 or divisor < 0:
        raise ValueError("invalid modulus or divisor")
    if divisor == 0:
        return frozenset({0})
    return frozenset((k * divisor) % n for k in range(n))


def validate_ideal(ring: FiniteRing, subset: Iterable[Element]) -> ValidationResult:
    I = validate_member_subset(additive_group(ring), subset)
    subgroup = validate_subgroup(additive_group(ring), I)
    errors = list(subgroup.errors)
    if subgroup.valid:
        for r, a in itertools.product(ring.elements, I):
            if ring.mul(r, a) not in I or ring.mul(a, r) not in I:
                errors.append(f"absorption failed at r={r!r}, a={a!r}")
                break
    return ValidationResult(valid=not errors, errors=tuple(errors), details=(f"order={len(I)}",))


def quotient_ring(ring: FiniteRing, ideal: Iterable[Element]) -> FiniteRing:
    I = frozenset(ideal)
    ideal_result = validate_ideal(ring, I)
    if not ideal_result.valid:
        raise ValueError("; ".join(("quotient ring requires ideal", *ideal_result.errors)))
    add_group = additive_group(ring)
    remaining = set(ring.elements)
    cosets: list[frozenset[Element]] = []
    while remaining:
        representative = next(iter(remaining))
        coset = frozenset(ring.add(representative, i) for i in I)
        cosets.append(coset)
        remaining -= set(coset)
    coset_tuple = tuple(cosets)

    def containing_coset(values: frozenset[Element]) -> frozenset[Element]:
        for coset in coset_tuple:
            if values <= coset:
                return coset
        raise ValueError("quotient operation is not well-defined")

    def add(left: frozenset[Element], right: frozenset[Element]) -> frozenset[Element]:
        return containing_coset(frozenset(ring.add(a, b) for a in left for b in right))

    def mul(left: frozenset[Element], right: frozenset[Element]) -> frozenset[Element]:
        return containing_coset(frozenset(ring.mul(a, b) for a in left for b in right))

    zero = next(coset for coset in coset_tuple if find_zero(ring) in coset)
    one = None
    ring_one = find_one(ring)
    if ring_one is not None:
        one = next(coset for coset in coset_tuple if ring_one in coset)
    return FiniteRing(coset_tuple, add, mul, zero=zero, one=one, name=f"{ring.name}/I")


def validate_ring_homomorphism(
    domain: FiniteRing,
    codomain: FiniteRing,
    mapping: Mapping[Element, Element],
    *,
    require_one: bool = False,
) -> ValidationResult:
    errors: list[str] = []
    if set(mapping) != domain.element_set:
        errors.append("mapping domain does not match carrier")
    if not set(mapping.values()) <= codomain.element_set:
        errors.append("mapping value outside codomain")
    for a, b in itertools.product(domain.elements, repeat=2):
        if a not in mapping or b not in mapping:
            continue
        if mapping[domain.add(a, b)] != codomain.add(mapping[a], mapping[b]):
            errors.append(f"addition preservation failed at {a!r},{b!r}")
            break
        if mapping[domain.mul(a, b)] != codomain.mul(mapping[a], mapping[b]):
            errors.append(f"multiplication preservation failed at {a!r},{b!r}")
            break
    if require_one and domain.one is not None and codomain.one is not None and mapping.get(domain.one) != codomain.one:
        errors.append("multiplicative identity not preserved")
    return ValidationResult(valid=not errors, errors=tuple(errors))


def ring_kernel(domain: FiniteRing, codomain: FiniteRing, mapping: Mapping[Element, Element]) -> frozenset[Element]:
    zero = find_zero(codomain)
    if zero is None:
        raise ValueError("codomain zero required for kernel")
    return frozenset(element for element in domain.elements if mapping[element] == zero)


def ring_image(mapping: Mapping[Element, Element]) -> frozenset[Element]:
    return frozenset(mapping.values())


def validate_ring_isomorphism(
    domain: FiniteRing,
    codomain: FiniteRing,
    mapping: Mapping[Element, Element],
    *,
    require_one: bool = False,
) -> ValidationResult:
    errors: list[str] = []
    if set(mapping) != domain.element_set:
        errors.append("isomorphism mapping domain mismatch")
    if set(mapping.values()) != codomain.element_set or len(set(mapping.values())) != len(domain.elements):
        errors.append("isomorphism mapping is not bijective")
    hom = validate_ring_homomorphism(domain, codomain, mapping, require_one=require_one)
    if not hom.valid:
        errors.extend(hom.errors)
    return ValidationResult(valid=not errors, errors=tuple(errors))
