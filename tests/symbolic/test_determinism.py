"""Determinism gates — the pretraining contract's non-negotiables.

Same input → byte-identical ledger, within a process, across repeated calls,
and across interpreter invocations with DIFFERENT hash seeds (which is what
catches set-iteration order leaking into output)."""

import hashlib
import os
import random
import subprocess
import sys
import textwrap
from pathlib import Path

from olympiad_data.symbolic import (
    E, TWO, ZERO,
    add, antiderivative_ledger, derivative_ledger, exp, fun, mul, num, pow_,
    taylor_ledger, var,
)

x = var("x")


def _corpus_digest(seed: int, count: int = 150) -> str:
    """Generate a deterministic mini-corpus and hash every ledger byte."""
    rng = random.Random(seed)
    h = hashlib.sha256()
    for _ in range(count):
        kind = rng.randrange(3)
        if kind == 0:
            a, k = num(rng.randint(1, 5)), num(rng.randint(1, 3))
            _, L = antiderivative_ledger(mul(a, x, pow_(E, mul(k, x))))
        elif kind == 1:
            a, b, c = (num(rng.randint(1, 5)), num(rng.randint(-4, 4)),
                       num(rng.randint(1, 4)))
            _, L = derivative_ledger(
                fun("sin", add(mul(a, pow_(x, TWO)), mul(b, x), c)))
        else:
            _, L = taylor_ledger(pow_(E, mul(num(rng.randint(1, 3)), x)), ZERO, 3)
        h.update(L.render().encode("utf-8"))
    return h.hexdigest()


class TestDeterminism:
    def test_repeated_calls_identical(self):
        f = mul(x, exp(x))
        first = antiderivative_ledger(f)[1].render()
        for _ in range(5):
            assert antiderivative_ledger(f)[1].render() == first

    def test_corpus_hash_stable_within_process(self):
        assert _corpus_digest(1234) == _corpus_digest(1234)

    def test_corpus_hash_stable_across_hash_seeds(self):
        """Run the same corpus in two subprocesses with different
        PYTHONHASHSEED values — set/dict-hash iteration order leaking into a
        ledger shows up as differing digests here."""
        src_root = Path(__file__).resolve().parents[2] / "src"
        test_dir = Path(__file__).resolve().parents[1]
        script = textwrap.dedent(f"""
            import sys
            sys.path.insert(0, {str(src_root)!r})
            sys.path.insert(0, {str(test_dir)!r})
            from symbolic.test_determinism import _corpus_digest
            print(_corpus_digest(987, count=60))
        """)
        digests = []
        for hash_seed in ("1", "42"):
            env = dict(os.environ, PYTHONHASHSEED=hash_seed)
            out = subprocess.run([sys.executable, "-c", script], env=env,
                                 capture_output=True, text=True, timeout=120)
            assert out.returncode == 0, out.stderr
            digests.append(out.stdout.strip())
        assert digests[0] == digests[1]

    def test_no_global_state_leak(self):
        """A heavy computation must not change the ledger of an unrelated
        later computation."""
        f = fun("sin", pow_(x, TWO))
        before = derivative_ledger(f)[1].render()
        for i in range(1, 30):
            antiderivative_ledger(mul(num(i), pow_(x, TWO), exp(x)))
            taylor_ledger(fun("cos", x), ZERO, 4)
        assert derivative_ledger(f)[1].render() == before


class TestBudgetGuards:
    def test_fits_rejects_overlong(self):
        _, L = antiderivative_ledger(mul(pow_(x, num(3)), exp(x)))  # 3 rounds
        assert L.line_count > 10
        assert not L.fits(max_lines=10)
        assert L.fits(max_lines=20, max_chars=2000)

    def test_char_len_counts_everything(self):
        _, L = derivative_ledger(fun("sin", pow_(x, TWO)))
        assert L.char_len() == sum(len(op) + len(p) + 2 for op, p in L.steps)
