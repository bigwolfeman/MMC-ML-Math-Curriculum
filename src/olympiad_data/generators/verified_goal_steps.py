"""Derivation renderers for the verified-goal breadth generators (stages 71-84).

Why this module exists
----------------------
``verified_goal_breadth.py`` builders compute a *fully structured* record of the
mathematics they perform and hand it to ``data["checks"]``.  Until 2026-07-25
that record was routed only to ``cert_payload`` for the certification oracle and
never into ``Problem.steps`` -- ``generate_reasoning()`` literally returned
``()``.  The consequence was 138 stages whose trace body was byte-identical
across every sample: only ``given:`` and ``answer:`` varied, so the answer was an
unexplained jump from the givens.  Those stages were *certified correct and
unlearnable at the same time*.

This module turns each ``checks`` entry back into visible derivation lines, so
the trace shows the work the builder already did.

Contract for a renderer
-----------------------
``@renders("op_name", goal="…")`` registers a callable taking the check ``dict``
and returning a tuple of trace lines (without the ``<|k|>`` step prefix -- the
formatter adds those), together with the objective that op is solved for.  The
``goal`` is mandatory and feeds the trace's ``goal:`` line via
:func:`render_goal`; see that decorator for what the string may and may not
contain.  Requirements for the rendered lines, per ``generators/CLAUDE.md``:

* **Pure notation.** UTF-8 math symbols or LaTeX. No English words. ``\\gcd`` not
  ``gcd``.  Use ``MINUS`` below, never an ASCII hyphen, for a minus sign.
* **One transformation per line.** If a human would need mental math to check a
  line, split it.  This is the project's no-magic-jumps rule and it is the whole
  point of the module.
* **Exact arithmetic.** Use ``fractions.Fraction``; never float.
* **Derive, don't restate.** A line that merely repeats a value already present
  in ``given:`` or in the answer adds no signal.

Coverage
--------
An op with no registered renderer contributes no derivation lines -- i.e. it
degrades to the old (broken) behaviour rather than crashing generation.  That
gap is *not* silent: ``tests/generators/test_verified_goal_steps_coverage.py``
enumerates every op emitted across all stages and fails while any is
unrendered, and :func:`coverage_report` prints the outstanding list on demand.
Do not treat partial coverage as "done" -- check the report.
"""
from __future__ import annotations

from fractions import Fraction
from typing import Callable, Iterable, Sequence

# MINUS/num/signed live in trace_notation so this module and the bands-58-62
# leaf renderers cannot drift apart on glyphs or number formatting. Re-exported
# here because the four cluster modules already import them from this module.
from olympiad_data.generators.trace_notation import MINUS, num, paren, signed

__all__ = [
    "renders", "render_checks", "render_goal", "render_route", "unrendered_ops", "goal_for",
    "coverage_report", "MINUS", "num", "signed", "paren",
]

_RENDERERS: dict[str, Callable[[dict], tuple[str, ...]]] = {}
_GOALS: dict[str, str] = {}

#: Separator :func:`render_goal` uses between the objectives of a multi-check
#: record. A registered goal must not contain it.
GOAL_JOIN = " ∧ "
#: Separator :func:`render_route` uses between the ops of a multi-check record.
ROUTE_JOIN = ", "


def renders(
    *ops: str, goal: str
) -> Callable[[Callable[[dict], Iterable[str]]], Callable[[dict], Iterable[str]]]:
    """Register a renderer -- and its objective -- for one or more ``checks`` ops.

    ``goal`` is the mathematical objective this op is solved FOR, written as the
    ``goal:`` line's payload. It is **mandatory**, and it is mandatory here
    rather than in the builders on purpose: the op is the mathematics, so the
    objective belongs beside the renderer that draws that mathematics and cannot
    drift away from it. Adding an op without a goal is an ImportError, not a
    stage that quietly emits a contentless goal (see the module docstring).

    Rules for the string, all enforced by
    ``tests/generators/test_verified_goal_goals.py``:

    * **Names the unknown, never the value.** ``λ(M)`` -- not ``λ=1,1``. The
      question fixes the procedure; the computation produces the values, so a
      goal carrying an instance value is an answer leak (CLAUDE.md, the
      pretraining contract).
    * **No literals.** A goal is instance-independent, so any digit in it is
      either a leak or a constant nobody can ground.
    * **No stage/family identifier.** ``goal: certify verified_synth_83_1``
      -- the string this registry replaced -- named the generator rather than
      any mathematics, so it was constant per stage, taught nothing, and put
      the stage index in the trace as a memorisation handle.
    * **Short.** These traces already sit against the 512-token ceiling (80.8
      lands exactly on it), so a goal must not cost more than the ceremony
      string it replaced. Budget is ~32 characters.
    """

    def deco(fn: Callable[[dict], Iterable[str]]) -> Callable[[dict], Iterable[str]]:
        for op in ops:
            if op in _RENDERERS:
                raise ValueError(f"duplicate renderer for op {op!r}")
            _RENDERERS[op] = fn  # type: ignore[assignment]
            _GOALS[op] = goal
        return fn

    return deco


def render_checks(checks: Sequence[dict] | None) -> tuple[str, ...]:
    """Render every check that has a registered renderer, in order."""
    if not checks:
        return ()
    out: list[str] = []
    for check in checks:
        fn = _RENDERERS.get(str(check.get("op", "")))
        if fn is None:
            continue
        out.extend(fn(check))
    return tuple(out)


def render_goal(checks: Sequence[dict] | None) -> str:
    """The objective for a record: every obligation its checks discharge, in order.

    NOT just the last check. That was the obvious rule and it is measurably
    wrong: 31 of the 121 stages emit multi-check records, and in 11 of them the
    answer is bound to an EARLIER check than the final one -- 73.1 evaluates a
    Gaussian-rational expression and then computes ``|z|²`` as a cross-check,
    but answers with the expression; 83.7 solves the normal equations and then
    sums, but answers with ``β``. Keying the goal off ``checks[-1]`` therefore
    announced an objective the stage does not pursue, which is a worse defect
    than the ceremony string it replaced, not a smaller one.

    A multi-check record has a multi-part objective, which is exactly why those
    stages answer with a conjunction (71.1 -> ``decreasing_bounded``: the
    monotonicity check AND the bound check). Duplicate goals collapse -- 84.3
    composes three times and asks one question -- and order is preserved so the
    goal reads in the order the derivation below establishes it.

    Raises rather than substituting a placeholder. Every emitted op has a goal
    by construction -- ``renders`` will not register one without it -- so
    reaching the raise means a record carried an op no renderer owns, which is
    already a broken stage (its derivation lines are missing too). Failing loudly
    beats emitting a contentless goal, which is the exact defect this replaced.
    """
    if not checks:
        raise ValueError("cannot state a goal for a record with no checks")
    parts: list[str] = []
    for check in checks:
        op = str(check.get("op", ""))
        try:
            goal = _GOALS[op]
        except KeyError:
            raise ValueError(
                f"no goal registered for check op {op!r} -- register it with "
                f"@renders(..., goal=...) beside that op's renderer"
            ) from None
        if goal not in parts:
            parts.append(goal)
    # Joined with a conjunction glyph, not ';': a goal may legitimately contain a
    # semicolon (`I(X;Y)` is how mutual information is written), and ∧ says what
    # the join means -- every one of these objectives has to be met.
    return GOAL_JOIN.join(parts)


def render_route(checks: Sequence[dict] | None) -> str:
    """The techniques a record applies, in order: its check op names.

    This is the ``route:`` line. It used to read ``route: verified_goal`` on
    every one of the 121 stages -- the name of the generator machinery, not a
    mathematical tactic. The op name IS the tactic (``total_expectation``,
    ``finite_difference``, ``simple_integral``), and under the pretraining
    contract naming the technique in the trace is correct. Duplicates collapse
    (84.3 composes three times) and order is preserved.
    """
    if not checks:
        raise ValueError("cannot state a route for a record with no checks")
    ops: list[str] = []
    for check in checks:
        op = str(check.get("op", ""))
        if not op:
            raise ValueError("check record without an op")
        if op not in ops:
            ops.append(op)
    return ROUTE_JOIN.join(ops)


def unrendered_ops(checks: Sequence[dict] | None) -> tuple[str, ...]:
    """Ops present in ``checks`` with no registered renderer."""
    if not checks:
        return ()
    return tuple(
        sorted({str(c.get("op", "")) for c in checks if str(c.get("op", "")) not in _RENDERERS})
    )


def goal_for(op: str) -> str | None:
    """Registered objective for an op, or ``None``. For tests and reports."""
    return _GOALS.get(op)


def coverage_report(all_ops: Iterable[str]) -> str:
    """Human-readable coverage summary over an observed op vocabulary."""
    observed = sorted(set(all_ops))
    missing = [op for op in observed if op not in _RENDERERS]
    covered = len(observed) - len(missing)
    lines = [f"verified-goal step coverage: {covered}/{len(observed)} ops rendered"]
    if missing:
        lines.append("missing renderers:")
        lines.extend(f"  - {op}" for op in missing)
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Renderers
# ---------------------------------------------------------------------------


@renders("limit_witness_linear_frac", goal="L, N(ε)")
def _limit_witness_linear_frac(c: dict) -> tuple[str, ...]:
    """a_n=(pn+q)/(rn+s) → L=L_num/L_den; least N with |a_n−L|<eps.

    Shown as: combine over a common denominator, read off the constant
    numerator, turn |a_n−L|<eps into a linear inequality, then solve for N.
    """
    p, q, r, s = c["p"], c["q"], c["r"], c["s"]
    ln, ld = c["L_num"], c["L_den"]
    en, ed = c["eps_num"], c["eps_den"]
    N = c["N"]

    # |a_n - L| = |(ld*(p n+q) - ln*(r n+s))| / (ld*(r n+s));  the n-terms cancel.
    const = ld * q - ln * s
    denom_coef = ld * r
    denom_const = ld * s
    mag = abs(const)

    bound = Fraction(mag * ed, en)
    threshold = Fraction(bound - denom_const, denom_coef)
    return (
        f"rw: a_n{MINUS}L=({num(p)}n{signed(q)})/({num(r)}n{signed(s)}){MINUS}{num(ln)}/{num(ld)}",
        f"rw: a_n{MINUS}L=({num(ld)}({num(p)}n{signed(q)}){MINUS}{num(ln)}({num(r)}n{signed(s)}))"
        f"/({num(ld)}({num(r)}n{signed(s)}))",
        # Both expansions on one line: they are independent parallel products,
        # not a chain, so this is the established "products line, then combine
        # line" idiom rather than a fused magic jump. Keeps the cancellation
        # visible at roughly half the token cost.
        f"eval: {num(ld * p)}n{signed(ld * q)}; {num(ln * r)}n{signed(ln * s)}",
        f"eval: numerator=({num(ld * p)}n{signed(ld * q)}){MINUS}({num(ln * r)}n{signed(ln * s)})"
        f"={num(const)}",
        f"eval: |a_n{MINUS}L|={num(mag)}/({num(denom_coef)}n{signed(denom_const)})",
        f"gate: {num(mag)}/({num(denom_coef)}n{signed(denom_const)})<{num(en)}/{num(ed)}",
        f"rw: {num(denom_coef)}n{signed(denom_const)}>{num(mag)}·{num(ed)}/{num(en)}={num(bound)}",
        f"rw: n>({num(bound)}{MINUS}{num(denom_const)})/{num(denom_coef)}={num(threshold)}",
        # Strict inequality on an integer index: least admissible N is the next
        # integer strictly above the threshold. `⌊⌋` costs 3 tokens per bracket,
        # so the floor is shown as an explicit quotient-remainder split instead.
        f"eval: {num(threshold.numerator)}={num(threshold.denominator)}·{num(N - 1)}"
        f"{signed(threshold.numerator - threshold.denominator * (N - 1))}",
        f"eval: N={num(N - 1)}+1={num(N)}",
    )


@renders("telescope_partial_sum", goal="S_N, lim S_N")
def _telescope_partial_sum(c: dict) -> tuple[str, ...]:
    """Σ_{n=1..N} 1/(n(n+1)) via the telescoping partial-fraction split."""
    N = c["N"]
    total = Fraction(int(c["sum_num"]), int(c["sum_den"]))
    tail = Fraction(int(c["tail_bound_num"]), int(c["tail_bound_den"]))
    return (
        f"rw: 1/(n(n+1))=1/n{MINUS}1/(n+1)",
        f"rw: Σ_{{n=1}}^{{{num(N)}}}(1/n{MINUS}1/(n+1))=1/1{MINUS}1/{num(N + 1)}",
        f"eval: S_{num(N)}=({num(N + 1)}{MINUS}1)/{num(N + 1)}={num(total)}",
        f"eval: 1{MINUS}S_{num(N)}={num(tail)}",
    )


@renders("alt_series_bound", goal="N(ε)")
def _alt_series_bound(c: dict) -> tuple[str, ...]:
    """Alternating-series truncation error: |error| ≤ the first omitted term.

    Builder contract (``verified_goal_breadth.py``, stage 71.8): the omitted
    term is ``c_{N+1} = 1/(a(N+1)+b)``. Read from ``bound`` rather than
    recomputed, so this renderer cannot drift from the answer.
    """
    a, b, N = c["a"], c["b"], c["N"]
    bound_num, bound_den = (int(v) for v in c["bound"])
    return (
        f"gate: c_n ↓ 0",
        f"rw: |error|≤c_{num(N + 1)}",
        f"eval: c_{num(N + 1)}=1/({num(a)}·{num(N + 1)}{signed(b)})",
        f"eval: {num(a)}·{num(N + 1)}{signed(b)}={num(bound_den)}",
        f"eval: c_{num(N + 1)}={num(bound_num)}/{num(bound_den)}",
    )


# ---------------------------------------------------------------------------
# Cluster renderer modules. Imported last so that `renders`, `num` and `signed`
# are defined before the cluster modules register against them. Cluster modules
# must not import anything else from this module, to keep this one-directional.
# ---------------------------------------------------------------------------

from olympiad_data.generators import (  # noqa: E402,F401  (import-for-side-effect)
    verified_goal_steps_c1,
    verified_goal_steps_c2,
    verified_goal_steps_c3,
    verified_goal_steps_c4,
)
