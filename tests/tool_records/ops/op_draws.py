"""Shared helpers for the op tests on real draws (Spec 03 T-302, T-303, T-306).

An op test builds the lane block a migration would write (`op_lane`), draws
real questions through the training path (`tool_records.draw.Drawer`), and
admits EVERY emitter variant of each draw the way admission does: the static
checks (`emit.python_checks`), the N-27/N-38 scan (`registry.program_problems`),
a pyexec run, `admission.judge_python` against the generator's DSL answer, and
`admission.judge_response` on the stdout (the L85 rule: every variant on every
draw).
"""
from __future__ import annotations

from dataclasses import dataclass

from olympiad_data.core.record_format import response_of_stdout
from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.admission import judge_python, judge_response
from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import registry as R


def op_lane(stage: str, lane: str, *lines: str):
    """A Python op lane block from its header lines."""
    ln = LS.parse_lane(None, 1, "\n".join([f"stage: {stage}", f"lane: {lane}", "tool: python", *lines, "---"]))
    assert ln.errors == [] and ln.op_errors == [], (ln.errors, ln.op_errors)
    return ln


@dataclass
class Judged:
    seed: int
    question: str
    answer: str
    variants: list  # [(body, code or None, detail)]

    @property
    def admitted(self) -> bool:
        return bool(self.variants) and all(code is None for _, code, _ in self.variants)


def judge_every_variant(drawer, ex, lane, stage: str, lane_name: str, seeds) -> list:
    """Judged for each seed's draw of (stage, lane_name). A draw that does not
    compile is one Judged with the compile error as its only variant."""
    out, runs = [], []
    for seed in seeds:
        d = drawer.draw_lane(stage, lane_name, seed)
        assert d is not None, (stage, lane_name, seed)
        guess = E.guess_of(d.answer)
        try:
            compiled = OC.fill_variants(lane, d.question, guess)
        except OC.CompileError as exc:
            out.append(Judged(seed, d.question, d.answer, [("", exc.code, exc.detail)]))
            continue
        variants = []
        for c in compiled:
            problem = None
            try:
                E.python_checks(c.filled, d.question, lane.wording() | set(c.consumed))
            except E.EmitError as exc:
                problem = (exc.code, exc.detail)
            scan = R.program_problems(c.filled.body)
            if problem is None and scan:
                problem = ("program_problem", "; ".join(scan))
            variants.append([c, problem])
        out.append(Judged(seed, d.question, d.answer, variants))
        runs.append((d, variants))
    bodies = sorted({c.filled.body for _, vs in runs for c, _ in vs})
    results = dict(zip(bodies, ex.run_many(bodies)))
    for d, vs in runs:
        for i, (c, problem) in enumerate(vs):
            if problem is not None:
                vs[i] = (c.filled.body, *problem)
                continue
            r = results[c.filled.body]
            res = {"rc": r.rc, "out": r.out, "err": r.err, "exc": r.exc}
            code, detail = judge_python(res, d, c.typing)
            if code is None:
                row = {"question": d.question, "tool": "python", "body": c.filled.body, "response": response_of_stdout(r.out)}
                code, detail = judge_response(row, res)
            vs[i] = (c.filled.body, code, detail)
    return out


def first_program(lane, drawer, stage: str, lane_name: str, seed: int) -> list:
    """Every variant's program for one draw, in variant order."""
    d = drawer.draw_lane(stage, lane_name, seed)
    return [c.filled.body for c in OC.fill_variants(lane, d.question, E.guess_of(d.answer))]


def most_variants(drawer, cases) -> dict:
    """op -> the most program variants one real draw of its cases compiles to (no run)."""
    out: dict = {}
    for op, stage, lane_name, lines, seeds in cases:
        lane = op_lane(stage, lane_name, *lines)
        for seed in seeds:
            d = drawer.draw_lane(stage, lane_name, seed)
            out[op] = max(out.get(op, 0), len(OC.fill_variants(lane, d.question, E.guess_of(d.answer))))
    return out
