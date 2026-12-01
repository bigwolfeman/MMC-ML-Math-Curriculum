"""The 41-56 rounded-closure stages must GENERATE, not replay a fixed pool.

`scripts/audit_canned_instances.py` found 19 generators in this band whose
whole instance space was a cross-product of two short literal lists: 43.6 had
FOUR instances (`a0 in {0,1}` x `a1 in {1,2}`), 50.3.3 had five (a five-prime
list), the Pell lane had five to nine (a hardcoded D list). Drawn 2,000 times
with 2,000 seeds they returned the same handful of problems, so the model
memorises them in one pass no matter how the question is spun -- the audit keys
on the question, and the heavy spinner was manufacturing ~8 phrasings per
instance and hiding the pool behind them.

This file is the standing gate. It asserts two things per stage, and the second
is the one that makes the first safe:

1. **Width.** At least MIN_INSTANCES distinct instances in 400 draws, keyed on
   `cert_payload` (the generated DATA, not its phrasing -- keying on the
   question is exactly the mistake that let 79.3 replay 29 instances behind
   2,000 distinct question strings).
2. **Correctness, recomputed here.** Every draw's answer is recomputed in this
   file by a DIFFERENT method than the generator uses -- Catalan by the
   convolution recurrence rather than the central binomial, Turan by the
   balanced complete bipartite product rather than the floor formula, Wilson by
   multiplying (p-1)! out, the Pell fundamental by an upward scan, coin change
   by brute-force enumeration of multiplicities. A wider pool of WRONG problems
   is worse than a narrow pool of right ones, so width without this is not a
   pass.

The floors are set well below what the repair measures (see MIN_INSTANCES), so
routine sampling variance cannot fail them; they exist to catch a REGRESSION to
a literal list, which drops the count by an order of magnitude.
"""
from __future__ import annotations

import base64
import json
import math
import random
from fractions import Fraction

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.generators.registry import GeneratorRegistry

DRAWS = 400

# stage -> (floor on distinct instances in DRAWS draws, measured at the repair)
MIN_INSTANCES = {
    "41.4": (80, 118),
    "41.5": (130, 190),
    "41.6": (130, 185),
    "42.4": (110, 166),
    "42.6": (120, 171),
    "43.3": (30, 38),     # single-parameter family; see BOUNDED below
    "43.4": (95, 139),
    "43.6": (40, 52),     # single-parameter family; see BOUNDED below
    "45.1": (120, 172),
    "50.3.3": (65, 92),
    "51.5": (120, 173),
    "51.5.1": (130, 193),
    "51.5.2": (95, 136),
    "51.5.3": (120, 173),
    "51.5.4": (120, 173),
    "55.1": (160, 229),
    "55.5": (30, 38),     # single-parameter family; see BOUNDED below
    "55.5.1": (250, 360),
    "56.6": (45, 67),
}

# Stages whose instance space is genuinely bounded, with the argument:
#
#   43.3  the oracle (`_rc_catalan_ballot`) recomputes
#         binom(2n,n)-binom(2n,n+1) from `n` ALONE, so the (a,b) ballot
#         generalisation cannot be certified; n is the only axis and its
#         ceiling is where the binomial stops being a sane numeral (n=40 is
#         24 digits). 38 instances is the whole space.
#   43.6  a_5 = 3*a0 + 5*a1, and the Catalan index it feeds bounds the pair to
#         3*a0+5*a1 <= 40. 52 pairs is the whole space.
#   55.5  `_rc_alg_dp_steps` recomputes from `n` alone (the step SET is not a
#         parameter it sees) and the trace prints the entire DP row, so the
#         ceiling is the 512-token budget: n=40 measures 427 tokens. 38
#         instances is the whole space.
#
# These three clear the canned-instance detector by NOT SATURATING (a ~300-item
# question pool is above its ~200 detection ceiling), not by being wide. That
# is a measurement, and it is recorded here so nobody reads their small floor
# as an oversight.
BOUNDED = {"43.3", "43.6", "55.5"}


def _generator(stage: str):
    name = "rounded_closure_" + stage.replace(".", "_")
    return GeneratorRegistry.get(name)


def _payload(problem) -> dict:
    """The generated instance, off-trace on cert_payload."""
    raw = problem.cert_payload
    assert isinstance(raw, str) and raw.startswith("b64:"), (
        "band-C stages carry their instance on cert_payload; without it this "
        "test would be keying on the question and measuring the phrase banks"
    )
    return json.loads(base64.urlsafe_b64decode(raw[4:]).decode("utf-8"))


def _instance_key(problem) -> str:
    data = _payload(problem)
    data.pop("answer", None)
    data.pop("substage", None)
    return json.dumps(data, sort_keys=True)


# --------------------------------------------------------------------------
# independent recomputation, one per family
# --------------------------------------------------------------------------
def _catalan_by_recurrence(n: int) -> int:
    """C_0=1, C_{m+1}=sum C_i C_{m-i}. Never touches binom(2n,n)/(n+1)."""
    c = [1]
    for m in range(n):
        c.append(sum(c[i] * c[m - i] for i in range(m + 1)))
    return c[n]


def _paths_below_diagonal(up: int, right: int) -> int:
    """DP over the grid, not the reflection identity.

    A path takes `right` steps east and `up` steps north and must never rise
    above the diagonal, i.e. every prefix has north <= east.
    """
    grid = [[0] * (up + 1) for _ in range(right + 1)]
    grid[0][0] = 1
    for e in range(right + 1):
        for n in range(min(up, e) + 1):
            if e == 0 and n == 0:
                continue
            total = grid[e - 1][n] if e else 0
            if n and n <= e:
                total += grid[e][n - 1]
            grid[e][n] = total
    return grid[right][up]


def _cycle_colorings(L: int, k: int) -> int:
    """Transfer DP over the path, closed at the end -- not the chromatic
    polynomial the generator quotes.

    a_i = colourings of v1..vi with v_i == v_1, b_i = with v_i != v_1.
    """
    a, b = 1, 0
    for _ in range(L - 1):
        a, b = b, a * (k - 1) + b * (k - 2)
    return k * b


def _turan(n: int) -> int:
    """The balanced complete bipartite graph's edge count, not floor(n^2/4)."""
    return (n // 2) * (n - n // 2)


def _mobius(n: int) -> int:
    result, m = 1, n
    p = 2
    while p * p <= m:
        if m % p == 0:
            m //= p
            if m % p == 0:
                return 0
            result = -result
        p += 1
    return -result if m > 1 else result


def _necklaces_by_moreau(n: int, k: int) -> int:
    """Sum over divisors of the APERIODIC necklace counts (Moreau), which is a
    different decomposition from the Burnside orbit average the generator uses.
    """
    total = 0
    for d in range(1, n + 1):
        if n % d:
            continue
        total += sum(_mobius(e) * k ** (d // e) for e in range(1, d + 1) if d % e == 0) // d
    return total


def _factorial_mod(n: int, m: int) -> int:
    out = 1
    for i in range(2, n + 1):
        out = (out * i) % m
    return out


def _is_prime(n: int) -> bool:
    return n > 1 and all(n % d for d in range(2, math.isqrt(n) + 1))


def _pell_fundamental_scan(D: int):
    """Smallest y with D y^2 + 1 a perfect square. Scanning upward means the
    first hit IS fundamental, which is also what proves minimality here."""
    y = 1
    while y < 10_000:
        v = D * y * y + 1
        x = math.isqrt(v)
        if x * x == v:
            return x, y
        y += 1
    raise AssertionError(f"no small fundamental solution for D={D}")


def _coin_change_bruteforce(coins, T: int) -> int:
    """Enumerate multiplicity vectors directly instead of running the DP."""
    def rec(i: int, rest: int) -> int:
        if i == len(coins):
            return 1 if rest == 0 else 0
        c = coins[i]
        return sum(rec(i + 1, rest - c * m) for m in range(rest // c + 1))

    return rec(0, T)


def _compositions_by_matrix(n: int) -> int:
    """[[1,1],[1,0]]^n -- a different route to the step-composition count than
    the additive DP row the generator prints."""
    def mul(a, b):
        return [[a[0][0] * b[0][0] + a[0][1] * b[1][0], a[0][0] * b[0][1] + a[0][1] * b[1][1]],
                [a[1][0] * b[0][0] + a[1][1] * b[1][0], a[1][0] * b[0][1] + a[1][1] * b[1][1]]]

    result = [[1, 0], [0, 1]]
    base = [[1, 1], [1, 0]]
    e = n
    while e:
        if e & 1:
            result = mul(result, base)
        base = mul(base, base)
        e >>= 1
    return result[0][0]


def _expected_answer(stage: str, data: dict) -> str:
    family = data["family"]
    if family in ("catalan",):
        return str(_catalan_by_recurrence(data["n"]))
    if family == "catalan_assembly":
        return str(_catalan_by_recurrence(data["a"] + data["b"] + 1))
    if family == "catalan_ballot":
        return str(_catalan_by_recurrence(data["n"]))
    if family == "catalan_from_recurrence":
        seq = [data["a0"], data["a1"]]
        while len(seq) <= 5:
            seq.append(seq[-1] + seq[-2])
        return str(_catalan_by_recurrence(max(seq[5], 3)))
    if family == "lattice_reflection":
        return str(_paths_below_diagonal(data["up"], data["right"]))
    if family == "cycle_coloring":
        return str(_cycle_colorings(data["L"], data["k"]))
    if family == "extremal_turan":
        return str(_turan(data["n"]))
    if family == "burnside_necklace":
        return str(_necklaces_by_moreau(data["n"], data["k"]))
    if family == "equality_min":
        s = data["s"]
        value = Fraction(s * s, 2)
        return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"
    if family == "nt_wilson":
        p = data["p"]
        assert _is_prime(p), f"Wilson lane drew a composite p={p}"
        # The theorem itself, verified rather than quoted.
        assert _factorial_mod(p - 1, p) == p - 1
        return str(p - 1)
    if family in ("nt_pell_step", "nt_pell_ledger"):
        D = data["D"]
        x, y = (data["x"], data["y"]) if "x" in data else (data["x0"], data["y0"])
        assert (x, y) == _pell_fundamental_scan(D), "surface claims a non-fundamental seed"
        return f"{x * x + D * y * y};{2 * x * y}"
    if family == "nt_pell_gate":
        D = data["D"]
        root = math.isqrt(D)
        if root * root == D:
            return "undefined"
        x, y = _pell_fundamental_scan(D)
        return f"{x};{y}"
    if family == "nt_pell_seed":
        x, y = _pell_fundamental_scan(data["D"])
        return f"{x};{y}"
    if family == "nt_pell_recur":
        D, x0, y0, x1, y1 = data["D"], data["x0"], data["y0"], data["x1"], data["y1"]
        assert (x0, y0) == _pell_fundamental_scan(D)
        assert x1 * x1 - D * y1 * y1 == 1
        return f"{x0 * x1 + D * y0 * y1};{x0 * y1 + y0 * x1}"
    if family == "alg_recurrence_triangular":
        n = data["n"]
        return str(sum(range(1, n + 1)))  # the sum itself, not n(n+1)/2
    if family == "alg_dp_steps":
        return str(_compositions_by_matrix(data["n"]))
    if family == "alg_dp_coin_change":
        return str(_coin_change_bruteforce(list(data["coins"]), data["T"]))
    if family == "aa_irreducibility":
        p, c = data["p"], data["c"]
        roots = [r for r in range(p) if (r * r + c) % p == 0]
        for r in roots:
            assert (r * r + c) % p == 0
        return ",".join(str(r) for r in roots) if roots else "irreducible"
    raise AssertionError(f"{stage}: no independent recomputation for family {family!r}")


# --------------------------------------------------------------------------
# the gates
# --------------------------------------------------------------------------
@pytest.mark.parametrize("stage", sorted(MIN_INSTANCES))
def test_instance_space_is_not_a_fixed_pool(stage):
    floor, measured = MIN_INSTANCES[stage]
    generator = _generator(stage)
    # NEVER pass problem_type= (numerical_sequential.py:1351 routes an explicit
    # problem_type to frozen smoke-test instances) and leave difficulty at the
    # generate() default.
    seen = {_instance_key(generator.generate(_rng=random.Random(seed)))
            for seed in range(DRAWS)}
    assert len(seen) >= floor, (
        f"{stage} produced {len(seen)} distinct instances in {DRAWS} draws "
        f"(floor {floor}, measured {measured} at the 2026-08-01 repair). A "
        f"collapse this size means a parameter went back to a literal list; "
        f"widen the DRAW, do not lower this floor."
    )


@pytest.mark.parametrize("stage", sorted(MIN_INSTANCES))
def test_every_answer_recomputes_independently(stage):
    generator = _generator(stage)
    for seed in range(DRAWS):
        problem = generator.generate(_rng=random.Random(seed))
        data = _payload(problem)
        expected = _expected_answer(stage, data)
        assert problem.answer == expected, (
            f"{stage} seed={seed}: generator answered {problem.answer!r} but an "
            f"independent recomputation gives {expected!r} for {data!r}"
        )
        # The trace's own answer line must carry the same value -- a widened
        # instance that renders one number and returns another is poison.
        tail = [s.content for s in problem.steps if s.operation == "answer"]
        assert tail and tail[-1].split(":", 1)[1].strip() == problem.answer, (
            f"{stage} seed={seed}: trace answer line {tail!r} disagrees with "
            f"Problem.answer {problem.answer!r}"
        )


@pytest.mark.parametrize("stage", sorted(BOUNDED))
def test_the_bounded_stages_are_still_the_only_bounded_ones(stage):
    """A floor under 60 is a claim about the mathematics, not a shrug.

    If one of these gains a second certified parameter its floor should rise
    and it should leave BOUNDED; if a NEW stage needs a floor this low, the
    argument for it belongs in the comment above, not in this list.
    """
    assert stage in MIN_INSTANCES
    assert MIN_INSTANCES[stage][0] < 60
    assert all(MIN_INSTANCES[s][0] >= 45 for s in MIN_INSTANCES if s not in BOUNDED), (
        "an unbounded stage has a floor in the bounded range -- either it "
        "regressed or it belongs in BOUNDED with an argument"
    )


@pytest.mark.parametrize("stage", sorted(MIN_INSTANCES))
def test_widened_instances_stay_inside_the_token_ceiling(stage):
    """Wider numerals mean longer traces, and truncation is RIGHT-side.

    Worst-of-400 through the real spin+format path. 55.5 is the tightest at
    427 of 512 because it prints the whole DP row; 43.3 is 402.
    """
    transformers = pytest.importorskip("transformers")
    from olympiad_data.core.formatter import ProblemFormatter
    from olympiad_data.core.tokenizer import create_special_tokens_dict
    from olympiad_data.language import PHRASE_BANKS
    from olympiad_data.language.spinner import WordSpinner

    try:
        tokenizer = transformers.AutoTokenizer.from_pretrained("bigcode/starcoder2-15b")
    except Exception as exc:  # no cached tokenizer on this machine
        pytest.skip(f"StarCoder2 tokenizer unavailable: {exc}")
    tokenizer.add_special_tokens(create_special_tokens_dict())
    formatter = ProblemFormatter()
    spinner = WordSpinner(PHRASE_BANKS, seed=0)

    generator = _generator(stage)
    worst = 0
    for seed in range(DRAWS):
        problem = generator.generate(_rng=random.Random(seed))
        text = formatter.format(spinner.spin_problem(problem)).text
        worst = max(worst, len(tokenizer(text, add_special_tokens=False)["input_ids"]) + 1)
    assert worst <= 512, (
        f"{stage} widened past the 512-token ceiling at {worst} tokens. "
        f"Truncation is right-side, so the answer block is what gets cut. "
        f"Shrink the instance bound, never a derivation line."
    )
