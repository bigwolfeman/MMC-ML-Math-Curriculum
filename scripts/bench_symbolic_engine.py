#!/usr/bin/env python
"""Benchmark the symbolic derivation engine against the generator envelope.

Reference numbers (same machine, single core, ./.venv/bin/python):
    stage 2.1 arithmetic      103,137 /s    9.7 µs
    stage 36.4 calculus         9,342 /s  107 µs
    stage 36.9 definite int.    9,128 /s  110 µs
Contract: hard floor 5,000 complete problems/s/core; target ≥ ~9,000/s.

"Complete" = full symbolic work + the emitted step ledger for a
representative calculus problem.  Run:

    ./.venv/bin/python scripts/bench_symbolic_engine.py
"""

from __future__ import annotations

import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from olympiad_data.symbolic import (  # noqa: E402
    E, NEG_ONE, ONE, TWO, ZERO,
    add, antiderivative_ledger, definite_integral_ledger, derivative_ledger,
    fun, mul, num, pow_, taylor_ledger, var,
)

x = var("x")


def p_by_parts(r: random.Random):
    """∫ a·x·e^(kx) dx by parts, full ledger."""
    a, k = num(r.randint(1, 5)), num(r.randint(1, 3))
    return antiderivative_ledger(mul(a, x, pow_(E, mul(k, x))))


def p_chain_rule(r: random.Random):
    """d/dx sin(ax² + bx + c), full ledger."""
    a, b, c = num(r.randint(1, 5)), num(r.randint(-4, 4)), num(r.randint(1, 4))
    return derivative_ledger(fun("sin", add(mul(a, pow_(x, TWO)), mul(b, x), c)))


def p_taylor(r: random.Random):
    """Degree-3 Maclaurin of e^(kx) (4 terms) with remainder, full ledger."""
    return taylor_ledger(pow_(E, mul(num(r.randint(1, 3)), x)), ZERO, 3)


def p_definite(r: random.Random):
    """∫_a^b quadratic dx via FTC incl. the re-differentiation check."""
    f = add(mul(num(r.randint(1, 5)), pow_(x, TWO)),
            mul(num(r.randint(-5, 5)), x), num(r.randint(-5, 5)))
    a = num(r.randint(-3, 0))
    b = num(r.randint(1, 3))
    return definite_integral_ledger(f, a, b)


CASES = [
    ("by-parts integral (36.4-class)", p_by_parts),
    ("chain-rule derivative", p_chain_rule),
    ("taylor n=3 + remainder", p_taylor),
    ("definite integral (36.9-class)", p_definite),
]

FLOOR = 5_000
TARGET = 9_000


def main() -> int:
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 5_000
    print(f"{'case':34s} {'prob/s':>10s} {'µs/prob':>9s}  verdict")
    worst = float("inf")
    for label, fn in CASES:
        rng = random.Random(42)
        for _ in range(200):
            fn(rng)
        rng = random.Random(43)
        t0 = time.perf_counter()
        for _ in range(n):
            fn(rng)
        dt = time.perf_counter() - t0
        rate = n / dt
        worst = min(worst, rate)
        verdict = ("MEETS TARGET" if rate >= TARGET
                   else "above floor, below target" if rate >= FLOOR
                   else "BELOW FLOOR")
        print(f"{label:34s} {rate:10.0f} {dt / n * 1e6:9.1f}  {verdict}")
    print(f"\nworst case {worst:.0f}/s vs floor {FLOOR}/s, target {TARGET}/s")
    return 0 if worst >= FLOOR else 1


if __name__ == "__main__":
    raise SystemExit(main())
