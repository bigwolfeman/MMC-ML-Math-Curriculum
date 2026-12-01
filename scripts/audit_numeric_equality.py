"""Is every numeric equality a trace prints true?

A trace line such as ``x₁=2−(−11)/4=−11/4=19/4`` teaches ``2−(−11)/4 = −11/4``
to every model trained on it. Certification cannot see this: it checks the
answer, not the lines on the way to it. This harness reads every trace line of
a draw, evaluates each pure-numeric piece of each ``=`` chain with exact
fractions, and reports every adjacent pair that differs.

Q-DSL (2026-11-06) found nine false-line classes in trained stages with this
check (``ignored/spec03/audit/q-dsl/tools/inline_check.py``); this is its port,
made strict enough to be a CI gate (``tests/generators/test_trace_numeric_equality.py``).

## What a line means

A line splits into clauses on ``, `` ``;`` ``→`` ``⇒`` ``⟹`` `` and `` ``\\quad``
and runs of two spaces. A leading ``label:`` is dropped. Each clause splits on
``=``; a piece is checked only when it is a pure numeric expression (digits,
``+ − × · * ÷ / ^`` and brackets, thousands commas, ``\\frac``). A piece with a
letter, a function or a set is skipped, so ``f(3)=7`` checks nothing, while
``x=3+4=8`` checks ``3+4=8``.

Notation the checker reads as a reader does:

* ``/`` is a fraction bar and binds tighter than ``÷``, ``×`` and ``·``:
  ``1/2 ÷ 4/15`` is ``(1/2)÷(4/15)``, the band-3 notation. A chain of bars
  (``1/27/16``) reads left to right, so it must carry brackets.
* ``÷`` and ``×`` share one level and read left to right.
* ``^`` is a power, except on a line of propositional logic (``->``, ``∧``,
  ``∨``, ``¬``, ``!P``, ``P^Q``, ``0|1``, ``&``), where it is a connective (34.1
  writes ``(Q^P)=0^0=0`` for AND) and the piece is skipped.
* ``[`` ``]`` are not brackets: ``[1]`` is the area of triangle 1 (9.6) and
  ``[P]`` an Iverson bracket (2.20-2.26), so a piece holding them is skipped.
* Juxtaposition before a bracket multiplies: ``7(8)`` is 56.

Lines the checker skips whole: ``≈``, ``≡``, ``mod``/``\\bmod``/``\\pmod``,
``%`` and ``==`` (congruence, rounding and code). A line that starts with
``=`` continues an earlier line; only its own chain is checked, never its
link to the line above (2.5 ``$94 = 8 × 11 + 6$`` then ``$= 6$`` continues the
first line, ``$94 \\bmod 8$``, not the second).

Usage::

    python scripts/audit_numeric_equality.py --seeds 30 --workers 2 --out flags.json
    python scripts/audit_numeric_equality.py --stages 77.4 2.11.1 --seeds 400
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
import time
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Iterable, Iterator, List, Optional, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

# ----------------------------------------------------------------------------- notation

_DASHES = "\u2212\u2012\u2013\u2014\u2010\u2011"
_SKIP_LINE = re.compile(r"≈|≡|\\?b?mod\b|\\pmod|%|==|≅|∼")
_CLAUSE_SPLIT = re.compile(r",\s+|;|→|⇒|⟹|\\quad|\s{2,}|\band\b")
_LABEL = re.compile(r"^\s*[^=]*?:\s*")
_BOOLEAN = re.compile(r"->|∧|∨|¬|![A-Za-z]|⊕|\bxor\b|\bXOR\b|[A-Z]\s*\^\s*[A-Z]|\d\|\d|&")
_FRAC = re.compile(r"\\[dt]?frac\{([^{}]*)\}\{([^{}]*)\}")
_THOUSANDS = re.compile(r"(?<![\d.,])\d{1,3}(?:,\d{3})+(?![\d,])")
_REPLACE = (
    ("\\left", ""), ("\\right", ""), ("\\cdot", "·"), ("\\times", "×"), ("\\div", "÷"),
    ("\\,", ""), ("\\ ", ""), ("\\!", ""), ("{", "("), ("}", ")"),
)
_ALLOWED = re.compile(r"[0-9.+\-*/×·÷^() ]+")


def _normalise(expr: str) -> Optional[str]:
    s = expr.strip().strip("$").strip()
    for dash in _DASHES:
        s = s.replace(dash, "-")
    for _ in range(3):
        s = _FRAC.sub(r"((\1)/(\2))", s)
    for old, new in _REPLACE:
        s = s.replace(old, new)
    s = _THOUSANDS.sub(lambda m: m.group(0).replace(",", ""), s)
    s = s.strip()
    if not s or not _ALLOWED.fullmatch(s) or not re.search(r"\d", s):
        return None
    if re.search(r"\d\s+\d", s) or re.search(r"\d\.(?!\d)|(?<!\d)\.\d", s):
        return None  # "2 1" juxtaposition, "3." or ".5": not arithmetic we read
    return s


class _Unreadable(Exception):
    pass


_TOKEN = re.compile(r"\s*(\d+(?:\.\d+)?|[-+*/×·÷^()])")
_POW_CAP = 400


class _Parser:
    """Precedence, loosest first: + -  |  × · * ÷  |  unary -  |  /  |  ^."""

    def __init__(self, text: str) -> None:
        self.toks: List[str] = []
        pos = 0
        while pos < len(text):
            m = _TOKEN.match(text, pos)
            if not m:
                raise _Unreadable(text)
            self.toks.append(m.group(1))
            pos = m.end()
        self.i = 0

    def peek(self) -> Optional[str]:
        return self.toks[self.i] if self.i < len(self.toks) else None

    def take(self) -> str:
        tok = self.peek()
        if tok is None:
            raise _Unreadable("eof")
        self.i += 1
        return tok

    def parse(self) -> Fraction:
        value = self.additive()
        if self.peek() is not None:
            raise _Unreadable("trailing")
        return value

    def additive(self) -> Fraction:
        value = self.multiplicative()
        while self.peek() in ("+", "-"):
            op = self.take()
            rhs = self.multiplicative()
            value = value + rhs if op == "+" else value - rhs
        return value

    def multiplicative(self) -> Fraction:
        value = self.unary()
        while True:
            tok = self.peek()
            if tok in ("*", "×", "·", "÷"):
                self.take()
                rhs = self.unary()
                if tok == "÷":
                    if rhs == 0:
                        raise ZeroDivisionError
                    value = value / rhs
                else:
                    value = value * rhs
            elif tok == "(":  # juxtaposition: 7(8)
                value = value * self.unary()
            else:
                return value

    def unary(self) -> Fraction:
        if self.peek() == "-":
            self.take()
            return -self.unary()
        if self.peek() == "+":
            self.take()
            return self.unary()
        return self.bar()

    def bar(self) -> Fraction:
        value = self.power()
        while self.peek() == "/":
            self.take()
            if self.peek() == "-":  # a/−b
                self.take()
                rhs = -self.power()
            else:
                rhs = self.power()
            if rhs == 0:
                raise ZeroDivisionError
            value = value / rhs
        return value

    def power(self) -> Fraction:
        base = self.atom()
        if self.peek() == "^":
            self.take()
            if self.peek() == "-":
                self.take()
                exp = -self.power()
            else:
                exp = self.power()
            if exp.denominator != 1 or abs(exp) > _POW_CAP:
                raise _Unreadable("power")
            if base == 0 and exp < 0:
                raise ZeroDivisionError
            return base ** int(exp)
        return base

    def atom(self) -> Fraction:
        tok = self.take()
        if tok == "(":
            value = self.additive()
            if self.take() != ")":
                raise _Unreadable("bracket")
            return value
        if tok[0].isdigit():
            return Fraction(tok)
        raise _Unreadable(tok)


def evaluate(expr: str, *, boolean_line: bool = False) -> Optional[Fraction]:
    """The exact value of a pure-numeric piece, or None when it is not one."""
    s = _normalise(expr)
    if s is None or (boolean_line and "^" in s):
        return None
    try:
        return _Parser(s).parse()
    except (_Unreadable, ZeroDivisionError, OverflowError):
        return None


def _split_clauses(text: str) -> List[str]:
    """Split on the clause separators that sit outside every bracket, so the
    comma of ``\\gcd(5, 5)`` or ``(1, 2)`` does not cut a piece in two."""
    clauses: List[str] = []
    depth = start = 0
    pos = 0
    while pos < len(text):
        ch = text[pos]
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth = max(0, depth - 1)
        elif depth == 0:
            m = _CLAUSE_SPLIT.match(text, pos)
            if m and m.end() > pos:
                clauses.append(text[start:pos])
                start = pos = m.end()
                continue
        pos += 1
    clauses.append(text[start:])
    return clauses


def _strip_label(segment: str) -> str:
    head = segment.split("=", 1)[0]
    if ":" in head:
        return _LABEL.sub("", segment, count=1)
    return segment


@dataclass(frozen=True)
class FalseEquality:
    line_index: int
    line: str
    lhs: str
    rhs: str
    lhs_value: Fraction
    rhs_value: Fraction


def check_line(line: str, line_index: int = 0) -> Tuple[List[FalseEquality], int]:
    """(false equalities, equalities checked) of one trace line."""
    text = line.replace("$", "")
    if _SKIP_LINE.search(text):
        return [], 0
    boolean_line = bool(_BOOLEAN.search(text))
    bad: List[FalseEquality] = []
    checked = 0
    for segment in _split_clauses(text):
        pieces = _strip_label(segment).split("=")
        values = [evaluate(piece, boolean_line=boolean_line) for piece in pieces]
        for j in range(len(pieces) - 1):
            a, b = values[j], values[j + 1]
            if a is None or b is None:
                continue
            checked += 1
            if a != b:
                bad.append(FalseEquality(line_index, line, pieces[j].strip(), pieces[j + 1].strip(), a, b))
    return bad, checked


def check_steps(steps: Sequence[str]) -> Tuple[List[FalseEquality], int]:
    bad: List[FalseEquality] = []
    checked = 0
    for index, line in enumerate(steps):
        line_bad, line_checked = check_line(line, index)
        bad += line_bad
        checked += line_checked
    return bad, checked


# ----------------------------------------------------------------------------- drawing

def scheduled_stages(config_root: Path = ROOT / "configs") -> List[str]:
    """Every stage a production curriculum samples (old schedule + sibling fragments)."""
    from olympiad_data.curriculum.phase_compose import production_coverage

    coverage = production_coverage(config_root)  # owners: stage id -> the configs that schedule it
    return sorted(coverage.owners, key=stage_key)


def stage_key(stage: str) -> Tuple[int, ...]:
    return tuple(int(part) for part in stage.split("."))


@dataclass
class Draw:
    stage: str
    generator: str
    seed: int
    steps: Tuple[str, ...] = ()
    answer: str = ""
    question: str = ""
    error: str = ""


def draw_stage(stage: str, seeds: Iterable[int], *, certify: bool = True) -> Iterator[Draw]:
    """Every generator of `stage` at every seed, generated as a training shard
    generates it (difficulty 1.0 under the stage digit limits) and certified
    under the training policy. A draw that fails certification is reported as
    an error: the shard would resample it, so its lines never train."""
    import olympiad_data.generators  # noqa: F401  registers every generator
    from olympiad_data.datasets.sample_draw import generate_sample, stage_generator_names
    from olympiad_data.datasets.shard_manager import _certify_problem_for_training, _unwrap_certified_problem
    from olympiad_data.generators.registry import GeneratorRegistry

    names = stage_generator_names(stage)
    generators = [(name, GeneratorRegistry.get(name)) for name in names]
    for seed in seeds:
        for name, generator in generators:
            try:
                problem = generate_sample(generator, stage=stage, difficulty=1.0, rng=random.Random(seed))
                if certify:
                    problem = _unwrap_certified_problem(
                        _certify_problem_for_training(problem, required_level=None, policy="olympiad_certified"))
            except Exception as exc:  # noqa: BLE001 - reported, not hidden
                yield Draw(stage, name, seed, error=f"{type(exc).__name__}: {exc}"[:300])
                continue
            yield Draw(stage, name, seed, tuple(s.content for s in problem.steps), str(problem.answer),
                       str(problem.question_template))


def audit_stage(stage: str, seeds: Iterable[int], *, certify: bool = True) -> dict:
    flags = []
    draws = errors = checked = 0
    for draw in draw_stage(stage, seeds, certify=certify):
        draws += 1
        if draw.error:
            errors += 1
            continue
        bad, n = check_steps(draw.steps)
        checked += n
        for item in bad:
            flags.append(dict(generator=draw.generator, seed=draw.seed, line=item.line, lhs=item.lhs, rhs=item.rhs,
                              lhs_value=str(item.lhs_value), rhs_value=str(item.rhs_value)))
    return dict(stage=stage, draws=draws, errors=errors, checked=checked, flags=flags)


def _worker(args: Tuple[List[str], List[int], bool]) -> List[dict]:
    stages, seeds, certify = args
    return [audit_stage(stage, seeds, certify=certify) for stage in stages]


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--stages", nargs="*", help="stage ids (default: every scheduled stage)")
    parser.add_argument("--seeds", type=int, default=30, help="seeds 0..N-1 per generator")
    parser.add_argument("--seed-start", type=int, default=0)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--no-certify", action="store_true")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)

    stages = args.stages or scheduled_stages()
    seeds = list(range(args.seed_start, args.seed_start + args.seeds))
    t0 = time.time()
    if args.workers > 1:
        import multiprocessing as mp

        chunks = [stages[i::args.workers] for i in range(args.workers)]
        with mp.get_context("fork").Pool(args.workers) as pool:
            results = [r for chunk in pool.map(_worker, [(c, seeds, not args.no_certify) for c in chunks]) for r in chunk]
    else:
        results = _worker((stages, seeds, not args.no_certify))
    results.sort(key=lambda r: stage_key(r["stage"]))
    flagged = [r for r in results if r["flags"]]
    total = dict(stages=len(results), draws=sum(r["draws"] for r in results),
                 errors=sum(r["errors"] for r in results), checked=sum(r["checked"] for r in results),
                 flagged_stages=len(flagged), flags=sum(len(r["flags"]) for r in results),
                 seconds=round(time.time() - t0, 1))
    print(json.dumps(total))
    for r in flagged:
        first = r["flags"][0]
        print(f"{r['stage']:>10} {len(r['flags']):4d} | {first['line'][:140]} | {first['lhs_value']} vs {first['rhs_value']}")
    if args.out:
        args.out.write_text(json.dumps(dict(total=total, stages=results), ensure_ascii=False, indent=1))
    return 1 if flagged else 0


if __name__ == "__main__":
    sys.exit(main())
