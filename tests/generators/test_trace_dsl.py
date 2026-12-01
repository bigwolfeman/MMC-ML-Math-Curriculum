"""Contract tests for the canonical trace DSL builder.

Good traces are the approved exemplars from
.agents/notes/archived/ai-notes/07-19-2026/Teens-Trace-Grammar/trace-grammar-proposal.md; bad traces
reproduce the exact failure modes found in the 2026-07-19 teens-band audit.
"""

import sys

sys.path.insert(0, "src")

import pytest

from olympiad_data.generators.trace_dsl import Trace, TraceError, register_op


Q_F0 = "On integers, $f(a+b)=f(a)f(b)$ and $f(1)=-100$. If $f(1)\\ne0$, find $f(0)$."
Q_CAUCHY = "Given a=2, b=2, x=2, y=2 with x,y>0, find the Cauchy lower bound of (a²/x+b²/y)(x+y)."


def _f0_trace() -> Trace:
    return (
        Trace(Q_F0)
        .given("f:Z→Z, f(a+b)=f(a)f(b), f(1)=−100")
        .goal("f(0)")
        .sub("a=0, b=1 → f(0+1)=f(0)f(1)")
        .rw("f(1)=f(0)·f(1)")
        .rw("−100=f(0)·(−100)")
        .gate("f(1)=−100≠0 → ÷(−100)")
        .rw("f(0)=−100÷(−100)=1")
        .check("f(0+1)=1·(−100)=−100=f(1) ✓")
        .answer(1)
    )


class TestGoodTraces:
    def test_functional_equation_exemplar_builds(self):
        steps = _f0_trace().build()
        assert len(steps) == 9
        assert steps[0].content == "given: f:Z→Z, f(a+b)=f(a)f(b), f(1)=−100"
        assert steps[0].operation == "given"
        assert steps[-1].content == "answer: 1"

    def test_cauchy_exemplar_with_fact_citation(self):
        steps = (
            Trace(Q_CAUCHY)
            .given("a=2, b=2, x=2, y=2; x>0, y>0")
            .goal("min (a²/x+b²/y)(x+y)")
            .gate("x+y=2+2=4>0")
            .use("cauchy[(a/√x,b/√y)·(√x,√y)]", "(a²/x+b²/y)(x+y) ≥ (a+b)²")
            .eval("a²/x+b²/y = 4/2+4/2 = 2+2 = 4")
            .eval("(a+b)² = (2+2)² = 16")
            .gap("4×4−16 = 0")
            .eq_iff("a/x=b/y ← 2/2=2/2 ✓")
            .check("16−16=0 ✓")
            .answer(16)
            .build()
        )
        assert len(steps) == 10

    def test_fact_cited_via_gate(self):
        steps = (
            Trace("For the table f(0)=2, f(1)=0, f(2)=1, solve f(t)=1.")
            .given("f:{0,1,2}→{0,1,2}, f={0↦2, 1↦0, 2↦1}")
            .goal("t: f(t)=1")
            .fact("F1", "ran(f)={2,0,1}={0,1,2}", just="enum")
            .gate("1∈ran(f)", cites=("F1",))
            .inv("f(2)=1 → t=2")
            .check("f(2)=1 ✓")
            .answer(2)
            .build()
        )
        assert any("[F1]" in s.content for s in steps)


class TestFailureModes:
    def test_ungrounded_goal_literal_rejected(self):
        """The 14.5 bug: goal names f(9) but no template states n=9."""
        t = (
            Trace("For $f(a+b)=f(a)f(b)$ with $f(1)=0$, find the forced value at positive integer $n$.")
            .given("f:N→Z, f(a+b)=f(a)f(b), f(1)=0")
            .goal("f(9)")
            .rw("f(9)=f(1)·f(8)")
            .check("0·f(8)=0 ✓")
            .answer(0)
        )
        with pytest.raises(TraceError, match="not stated in the question"):
            t.build()

    def test_prose_payload_rejected(self):
        t = Trace(Q_F0).given("f:Z→Z, f(1)=−100")
        with pytest.raises(TraceError, match="prose"):
            t.atom("gate", "denominator ledger positive before Holder step ≠ 0")

    def test_unknown_op_rejected(self):
        t = Trace(Q_F0)
        with pytest.raises(TraceError, match="unknown op"):
            t.atom("signals", "adding 0 preserves the input")

    def test_step_token_budget_enforced(self):
        t = Trace(Q_F0).given("f(1)=−100").goal("f(0)")
        for _ in range(7):
            t.rw("f(0)·(−100)=−100")
        t.check("f(0)=1 ✓")
        t.answer(1)
        with pytest.raises(TraceError, match="line budget"):
            t.build()

    def test_proof_band_opt_up_allows_long_trace(self):
        t = Trace(Q_F0, max_lines=24).given("f(1)=−100").goal("f(0)")
        for _ in range(15):
            t.rw("f(0)·(−100)=−100")
        t.check("f(0)=1 ✓")
        t.answer(1)
        assert len(t.build()) == 19

    def test_ceiling_is_formatter_max_steps(self):
        with pytest.raises(ValueError, match="MAX_STEPS ceiling"):
            Trace(Q_F0, max_lines=41)

    def test_orphan_fact_rejected(self):
        t = (
            Trace(Q_F0)
            .given("f(1)=−100")
            .goal("f(0)")
            .fact("F1", "ran(f)≠∅")
            .rw("f(0)·(−100)=−100")
            .check("f(0)=1 ✓")
            .answer(1)
        )
        with pytest.raises(TraceError, match="never cited"):
            t.build()

    def test_magic_literal_without_computation_rejected(self):
        t = (
            Trace(Q_F0)
            .given("f(1)=−100")
            .goal("f(0)")
            .wit("candidate 4,950")  # value from nowhere, no '=' shown
            .check("f(0)=1 ✓")
            .answer(1)
        )
        with pytest.raises(TraceError, match="without showing a"):
            t.build()

    def test_missing_check_rejected(self):
        t = Trace(Q_F0).given("f(1)=−100").goal("f(0)").rw("f(0)·(−100)=−100").answer(1)
        with pytest.raises(TraceError, match="check: or qed:"):
            t.build()

    def test_answer_not_last_rejected(self):
        t = Trace(Q_F0).given("f(1)=−100").goal("f(0)").answer(1).check("f(0)=1 ✓")
        with pytest.raises(TraceError, match="last line must be answer"):
            t.build()


class TestCitationSyntax:
    def test_bracketed_payload_token_is_not_a_citation(self):
        """Band C's DFA catch: accept=[A] must not read as citing fact A."""
        steps = (
            Trace("For the DFA with states {q0,q1}, accepting state A, does it accept 'aa'?")
            .given("states={q0,q1}, accept=[A]")
            .goal("accept('aa')")
            .rw("q0 →a q1 →a q0")
            .check("q0∉[A] ✗ → reject")
            .answer("reject")
            .build()
        )
        assert len(steps) == 5

    def test_ambiguous_fact_label_rejected(self):
        t = Trace(Q_F0).given("f(1)=−100").goal("f(0)")
        with pytest.raises(TraceError, match="unambiguous"):
            t.fact("A", "ran(f)≠∅")


class TestExtensibility:
    def test_registered_proof_band_op_usable(self, monkeypatch):
        # register_op writes the module registry; a copy keeps the validator from leaking into later tests
        # (it made a later 24.x draw whose `descent_step:` payload has no "measure" field fail, by test order).
        from olympiad_data.generators import trace_dsl

        monkeypatch.setattr(trace_dsl, "_OPS", dict(trace_dsl._OPS))
        register_op("descent_step", lambda p: None if "measure" in p else "needs measure fields")
        steps = (
            Trace("Show the descent h→h−3 terminates from height 8.")
            .given("h₀=8, step: h→h−3")
            .goal("termination")
            .atom("descent_step", "h=8→5, measure_before=8; measure_after=5")
            .check("5<8 ✓ wf")
            .answer("terminates")
            .build()
        )
        assert steps[2].operation == "descent_step"
