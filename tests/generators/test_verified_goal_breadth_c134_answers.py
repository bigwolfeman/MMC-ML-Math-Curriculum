"""Every c1/c3/c4 answer re-derived from the QUESTION SURFACE, independently.

The certification oracles already recompute each payload -- but they recompute
it from the payload, using the same op implementations the builders were written
against, and `_answer_bind_*` binds the answer string through yet another shared
module. A transcription slip that lands in the payload and the answer together
survives all of that.

So this file recomputes every answer from the `surface` string alone, in plain
Python, importing nothing from `olympiad_data` except the registry needed to
draw a problem: no generator helper, no oracle op, no answer binder. If a
widened draw range ever produces an instance whose stated answer is not the one
the stated question implies, this is what says so.

Written for the D-12 instance-space repair (2026-08-01), which took these 21
stages from replaying 4-114 fixed problems to drawing 16-1,743 -- exactly the
change that can turn a formula that happened to hold on a narrow grid into one
that does not.
"""
from __future__ import annotations

import math
import random
import re
from fractions import Fraction

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.generators.registry import GeneratorRegistry

DRAWS = 300


# --- surface-parsing primitives (plain Python; nothing project-side) ---------


def _fr(text: str) -> Fraction:
    return Fraction(text.strip())


def _fs(value: Fraction | int) -> str:
    """How the builders print an exact rational: `n` or `n/d`."""
    value = Fraction(value)
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def _gaussian(text: str) -> tuple[Fraction, Fraction]:
    """`-41+38i` / `2-1i` / `3/2+0i` -> (re, im)."""
    match = re.fullmatch(r"(-?[\d/]+)([+-][\d/]+)i", text.strip())
    assert match, f"unparsed Gaussian rational {text!r}"
    return _fr(match.group(1)), _fr(match.group(2))


def _gfmt(re_part: Fraction, im_part: Fraction) -> str:
    sign = "+" if im_part >= 0 else "-"
    return f"{_fs(re_part)}{sign}{_fs(abs(im_part))}i"


# --- per-stage recomputation -------------------------------------------------
#
# Each function takes the surface and returns the answer string it implies.


def _a_72_7(s: str) -> str:
    match = re.fullmatch(r"uniform slope=(-?[\d/]+), eps=(-?[\d/]+)", s)
    slope, eps = _fr(match.group(1)), _fr(match.group(2))
    return f"delta={_fs(eps / abs(slope))}"


def _a_73_2(s: str) -> str:
    match = re.fullmatch(r"z=(\S+), n=(\d+)", s)
    z = _gaussian(match.group(1))
    n = int(match.group(2))
    acc = (Fraction(1), Fraction(0))
    for _ in range(n):
        acc = (acc[0] * z[0] - acc[1] * z[1], acc[0] * z[1] + acc[1] * z[0])
    return f"z^{n}={_gfmt(*acc)}"


def _a_73_6(s: str) -> str:
    # Lane A states a real quadratic, lane B a linear factor with a
    # non-real coefficient. The conjugate is forced exactly when every
    # coefficient is real, which the two written forms decide outright.
    if s.startswith("p=x^2-"):
        assert re.fullmatch(r"p=x\^2-\((-?\d+)\)x\+\((\d+)\), root=(-?\d+)([+-]\d+)i", s)
        return "conj_forced"
    match = re.fullmatch(r"p=x-\((-?\d+)([+-]\d+)i\), root=(-?\d+)([+-]\d+)i", s)
    assert match, s
    assert int(match.group(2)), "a linear factor with real coefficient is lane A"
    return "conj_not_forced"


def _a_77_3(s: str) -> str:
    match = re.fullmatch(r"f=x\^2-(\d+) on \[(-?[\d/]+),(-?[\d/]+)\], (\d+) halvings", s)
    c = int(match.group(1))
    lo, hi = _fr(match.group(2)), _fr(match.group(3))
    halvings = int(match.group(4))
    f = lambda x: x * x - c  # noqa: E731
    if halvings == 0:
        assert f(lo) * f(hi) > 0, "a 0-halving instance must have no sign change"
        return "no_sign_change"
    assert f(lo) * f(hi) < 0
    for _ in range(halvings):
        mid = (lo + hi) / 2
        if f(lo) * f(mid) < 0:
            hi = mid
        else:
            lo = mid
    return f"bracket={_fs(lo)}..{_fs(hi)}"


def _a_77_8(s: str) -> str:
    match = re.fullmatch(
        r"sqrt\((\d+)\) from \[(-?[\d/]+),(-?[\d/]+)\], 1 halving, "
        r"Newton x0=(-?[\d/]+), tol (-?[\d/]+)", s)
    c = int(match.group(1))
    x0 = _fr(match.group(4))
    x1 = x0 - (x0 * x0 - c) / (2 * x0)
    assert abs(x1 * x1 - c) < _fr(match.group(5)), "x1 must meet the stated tolerance"
    return f"x1={_fs(x1)}"


def _a_78_7(s: str) -> str:
    match = re.fullmatch(r"forecasts \(p,y\)=\[(.*)\]", s)
    pairs = []
    for item in match.group(1).split(";"):
        p_txt, y_txt = item.strip("()").split(",")
        pairs.append((_fr(p_txt), int(y_txt)))
    brier = sum(((p - y) ** 2 for p, y in pairs), Fraction(0)) / len(pairs)
    return f"brier={_fs(brier)}"


def _a_78_9(s: str) -> str:
    match = re.fullmatch(r"p=\((.*?)\), k=(\d+), n=(\d+), theta=\[(.*)\]", s)
    probs = [_fr(x) for x in match.group(1).split(",")]
    k, n = int(match.group(2)), int(match.group(3))
    thetas = [_fr(x) for x in match.group(4).split(",")]
    # H(p) in bits; every prob here is a power of two, so log2 is exact.
    entropy = Fraction(0)
    for p in probs:
        if p:
            bits = round(math.log2(p.denominator / p.numerator))
            assert Fraction(1, 2**bits) == p, "non-dyadic probability"
            entropy += p * bits
    likelihoods = [t**k * (1 - t) ** (n - k) for t in thetas]
    best = max(likelihoods)
    assert likelihoods.count(best) == 1, "the MLE must be unique"
    return f"H={_fs(entropy)};theta={_fs(thetas[likelihoods.index(best)])}"


def _a_79_2(s: str) -> str:
    match = re.fullmatch(r"x->(-?[\d/]+)x, Q~x\^(-?\d+)", s)
    return f"scale={_fs(_fr(match.group(1)) ** int(match.group(2)))}"


def _a_81_4(s: str) -> str:
    space, cover = s.split("; F=")
    indices = [int(x) for x in re.findall(r"\(1/(\d+),1\)", cover)]
    assert indices == list(range(1, len(indices) + 1)), "F is {(1/k,1): k<=N}"
    largest = max(indices)
    if space == "space=(0,1)":
        # The union of F is (1/N,1), which omits 1/(N+1) in (0,1).
        assert Fraction(1, largest + 1) <= Fraction(1, largest)
        return "not_compact"
    match = re.fullmatch(r"space=\{(.*)\}⊂\(0,1\)", space)
    points = [_fr(x) for x in match.group(1).split(",")]
    assert all(Fraction(1, largest) < p < 1 for p in points), (
        "every stated point must lie in the union of F"
    )
    return "compact"


def _a_81_7(s: str) -> str:
    x_txt, y_txt = s.split("; ")
    counts = [family.count("{") + family.count("∅") for family in (x_txt, y_txt)]
    return "possible" if counts[0] == counts[1] else "impossible"


def _a_83_1(s: str) -> str:
    atoms = []
    # Matched rather than split: the atom separator and the coordinate
    # separator are both commas.
    # 2026-09-05: `±(6,6)@3/16` is the atom AND its negation at that
    # probability (the zero-mean lane prints its two negation pairs this way).
    for sign, x, y, p in re.findall(r"(±?)\((-?\d+),(-?\d+)\)@(-?[\d/]+)", s):
        atoms.append((int(x), int(y), _fr(p)))
        if sign:
            atoms.append((-int(x), -int(y), _fr(p)))
    assert sum(p for _, _, p in atoms) == 1, "the stated law must be a distribution"
    mx = sum(p * x for x, _, p in atoms)
    my = sum(p * y for _, y, p in atoms)
    s11 = sum(p * x * x for x, _, p in atoms) - mx * mx
    s22 = sum(p * y * y for _, y, p in atoms) - my * my
    s12 = sum(p * x * y for x, y, p in atoms) - mx * my
    # Both lanes build a matrix with equal diagonal entries, whose spectrum is
    # exactly {s11+s12, s11-s12} with eigenvectors (1,1) and (1,-1).
    assert s11 == s22, "83.1 states an equal-variance law in both lanes"
    return f"eigs={_fs(s11 + s12)},{_fs(s11 - s12)}"


def _a_83_4(s: str) -> str:
    match = re.fullmatch(r"x\^2 over integer range \[(-?\d+),(-?\d+)\]", s)
    lo, hi = int(match.group(1)), int(match.group(2))
    return f"min={min(x * x for x in range(lo, hi + 1))}"


def _a_83_5(s: str) -> str:
    match = re.fullmatch(
        r"(\d+)-color necklaces on (\d+) beads under (.+), fixed=\[(.*)\]", s)
    colours, beads = int(match.group(1)), int(match.group(2))
    label = match.group(3)
    stated = [int(x) for x in match.group(4).split(",")]
    # Recompute the fixed-point counts from the stated group, rather than
    # trusting the list: a colouring is fixed by a permutation exactly when it
    # is constant on each cycle, so |Fix(g)| = colours**(number of cycles of g).
    if label == "rotation":
        expected = [colours ** math.gcd(j, beads) for j in range(beads)]
    elif label == "rotation+reflection":
        expected = [colours ** math.gcd(j, beads) for j in range(beads)]
        if beads % 2:
            expected += [colours ** ((beads + 1) // 2)] * beads
        else:
            expected += ([colours ** (beads // 2 + 1)] * (beads // 2)
                         + [colours ** (beads // 2)] * (beads // 2))
    else:
        sub = re.fullmatch(r"rotation by (\d+) \(order (\d+)\)", label)
        step, order = int(sub.group(1)), int(sub.group(2))
        assert step * order == beads, "a rotation subgroup's step times its order is n"
        expected = [colours ** math.gcd(j * step, beads) for j in range(order)]
    assert stated == expected, f"stated Fix(g) list {stated} != recomputed {expected}"
    assert sum(expected) % len(expected) == 0, "Burnside's average must be integral"
    return f"orbits={sum(expected) // len(expected)}"


def _a_83_6(s: str) -> str:
    match = re.fullmatch(
        r"z=\((-?\d+),(-?\d+)\) rotated by i to \((-?\d+),(-?\d+)\), "
        r"probe=\((-?\d+),(-?\d+)\)", s)
    a, b = int(match.group(1)), int(match.group(2))
    assert (int(match.group(3)), int(match.group(4))) == (-b, a), "iz = (-b, a)"
    return f"|iz|^2={a * a + b * b}"


def _a_83_8(s: str) -> str:
    match = re.fullmatch(r"pm-(\d+), P\(x=y\)=(-?[\d/]+), P\(x≠y\)=(-?[\d/]+)", s)
    scale = int(match.group(1))
    agree, differ = _fr(match.group(2)), _fr(match.group(3))
    assert agree + differ == 1
    second = Fraction(scale * scale)              # E[x^2] = E[y^2]
    cov = second * (agree - differ)               # E[xy] with zero means
    return f"max_var={_fs(max(second + cov, second - cov))}"


def _a_84_2(s: str) -> str:
    match = re.fullmatch(r"(\w+) ledger: needs (.+); evidence for (.+)", s)
    name = match.group(1)
    needed = set(match.group(2).split(","))
    have = set() if match.group(3) == "∅" else set(match.group(3).split(","))
    assert have <= needed, "evidence must bind a stated precondition"
    return f"{name}_{'applies' if have == needed else 'blocked'}"


def _a_84_3(s: str) -> str:
    f_txt, g_txt, candidate = s.split("; ")
    assert candidate == "cand g⁻¹∘f⁻¹"

    def table(text: str) -> dict[int, int]:
        return {int(k): int(v) for k, v in re.findall(r"(\d+)↦(\d+)", text)}

    f, g = table(f_txt), table(g_txt)
    domain = sorted(f)
    assert sorted(g) == domain and sorted(f.values()) == domain
    # (g∘f)^-1 = f^-1∘g^-1 always; the naive g^-1∘f^-1 equals it iff f and g
    # commute, which is what the stage decides.
    commute = all(g[f[x]] == f[g[x]] for x in domain)
    return f"inverse_reversal_{'holds' if commute else 'violated'}"


def _a_84_5(s: str) -> str:
    match = re.fullmatch(r"(\w+) residues mod (\d+) exhausted, target (\d+)", s)
    power = {"square": 2, "cube": 3, "fourth_power": 4}[match.group(1)]
    modulus, target = int(match.group(2)), int(match.group(3))
    attained = {pow(r, power, modulus) for r in range(modulus)}
    return "attained" if target in attained else "no_solution"


def _a_84_6(s: str) -> str:
    match = re.fullmatch(r"a=(\d+) mod (\d+)", s)
    a, modulus = int(match.group(1)), int(match.group(2))
    inverse = next(x for x in range(modulus) if a * x % modulus == 1)
    return f"inv={inverse}"


def _a_84_7(s: str) -> str:
    match = re.fullmatch(r"repair inserts (even|odd)-square lemma at n=(\d+)", s)
    n = int(match.group(2))
    assert (n % 2 == 0) is (match.group(1) == "even"), "the lemma must match n's parity"
    return "n2=0 mod 4" if n % 2 == 0 else "n2=1 mod 8"


def _a_84_9(s: str) -> str:
    match = re.fullmatch(r"translation on Z_(\d+), stabilizer order (\d+)", s)
    orbit, stabilizer = int(match.group(1)), int(match.group(2))
    return f"orbit_stab={orbit * stabilizer}"


RECOMPUTE = {
    "72.7": _a_72_7, "73.2": _a_73_2, "73.6": _a_73_6,
    "77.3": _a_77_3, "77.8": _a_77_8, "78.7": _a_78_7, "78.9": _a_78_9,
    "79.2": _a_79_2, "81.4": _a_81_4, "81.7": _a_81_7,
    "83.1": _a_83_1, "83.4": _a_83_4, "83.5": _a_83_5, "83.6": _a_83_6,
    "83.8": _a_83_8, "84.2": _a_84_2, "84.3": _a_84_3, "84.5": _a_84_5,
    "84.6": _a_84_6, "84.7": _a_84_7, "84.9": _a_84_9,
}


@pytest.mark.parametrize("stage", sorted(RECOMPUTE))
def test_answer_follows_from_the_question(stage):
    import base64
    import json

    generator = GeneratorRegistry.get(
        GeneratorRegistry.for_stage(stage, instantiate=False)[0])
    recompute = RECOMPUTE[stage]
    for seed in range(DRAWS):
        problem = generator.generate(_rng=random.Random(seed))
        payload = json.loads(
            base64.urlsafe_b64decode(problem.cert_payload[4:]).decode("utf-8"))
        surface = payload["surface"]
        assert recompute(surface) == problem.answer, (
            f"{stage} seed {seed}: question {surface!r} implies "
            f"{recompute(surface)!r} but the generator answered "
            f"{problem.answer!r}. Recomputed here from the surface alone, with "
            f"no generator helper, oracle op or answer binder in the path."
        )
