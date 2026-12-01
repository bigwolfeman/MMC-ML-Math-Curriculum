"""The formula slot (STYLE v2.7 §8.4.2, §8.4.3, L82, L97): a `~k` template
slot bound to `fN`, the N-th propositional formula the question states,
filled as the Python expression of that formula.

Each test states the contract it guards, on real draws of the training path
where the contract is about questions: the reader finds the formulas of the
band-34 questions and nothing in the Greek-letter givens of other bands, the
translation has the truth table of the question's own evaluator
(`core.boolean_expr`), a bind line maps formula slots to formula refs only,
Lean has no formula slot, L97 fails a program that drops a formula or holds
one the question does not state, and the 34.3 lane block prints every draw's
DSL answer in its form.
"""
from __future__ import annotations

import itertools
import sys
from pathlib import Path

import pytest

from olympiad_data.core.boolean_expr import eval_expr
from olympiad_data.tool_records import api_surface as A
from olympiad_data.tool_records import comparator as C
from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.pyexec import PyExecutor

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/trace_design"))

import lint_records as lint  # noqa: E402

# The template lane block of docs/.../band-34-logic/boolean-logic.md before Spec 03 T-503 made it the op lane
# `formula_equiv(f1, f2)` (W-R2, 2026-10-05). It stays here as the fixture of the `~k` slot, which raw lanes keep.
IMPLICATION = """stage: 34.3
lane: implication_variants
tool: python
type: record
read: equivalent,trues=$0 => ('equivalent', $0)
read: not_equivalent,mismatches=$0,wit=P=$1,Q=$2 => ('not_equivalent', $0, ($1, $2))
exclude: search('^Decide this', q)
bind: ~1=f1 ~2=f2
---
import itertools
rows = [((P, Q), ~1, ~2) for P, Q in itertools.product((0, 1), repeat=2)]
mismatches = [w for w, a, b in rows if a != b]
print(('equivalent', sum(a for w, a, b in rows)) if mismatches == [] else ('not_equivalent', len(mismatches), mismatches[0]))"""

SEEDS = range(1, 81)
# Stages whose questions give a Greek letter a value (`Ω=[...]`, `σ=(0,1,2)`, `θ=2π/3`, `ρ=|Δy|/...`,
# `τ=β∘λ`, `Σ=Cov(x,y)`), measured over seeds 1-20 of every generator: none states a formula.
NEAR_MISS = ("31.1", "38.12", "64.7", "77.9", "82.11", "83.9")
# The band-34 stages whose questions state formulas after `φ=`/`ψ=` (same scan).
FORMULA_STAGES = ("34.1", "34.2", "34.3", "34.4", "34.5", "34.6", "34.7", "34.10", "34.11", "34.12")


def lane_block(text: str):
    lane = LS.parse_lane("test", 1, text)
    assert not lane.errors, lane.errors
    return lane


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


@pytest.fixture(scope="module")
def draws(drawer):
    return [drawer.draw("34.3", s) for s in SEEDS]


@pytest.fixture(scope="module")
def ex():
    with PyExecutor(workers=2, timeout=5.0) as e:
        yield e


def asked(d) -> bool:
    return not d.question.startswith("Decide this")


# ---------------------------------------------------------------- the reader, on real draws

def test_reader_finds_phi_and_psi_of_every_34_3_question(draws):
    for d in draws:
        texts = [f.text for f in LS.question_formulas(d.question)]
        starts = [d.question.index(f"{g}=") + 2 for g in "φψ"]
        assert texts == [d.question[i:i + len(t)] for i, t in zip(starts, texts)], d.question
        # ψ ends the question since ruling R-2 (the `(variant)` label left the surface): `.` follows it.
        assert len(texts) == 2 and all(d.question[i + len(t)] in ", ." for i, t in zip(starts, texts)), d.question


def test_reader_finds_formulas_in_the_band_34_stages_only(drawer):
    for st in FORMULA_STAGES:
        assert all(LS.question_formulas(drawer.draw(st, s).question) for s in range(1, 6)), st
    for st in NEAR_MISS:
        for s in range(1, 11):
            q = drawer.draw(st, s).question
            assert LS.question_formulas(q) == [], (st, s, q)


@pytest.mark.parametrize("q", ["Σ=Cov(x,y).", "κ=|x·f′(x)/f(x)|", "π=(P&Q)", "xφ=(P&Q)", "φ=(P&Q", "φ=(PQ&R)",
                               "φ=P_1", "φ=(P&Q)x", "φ=p&q", "φ=(P|T)", "φ=(F->Q)", "φ=(P&1)"])
def test_reader_refuses_near_misses(q):
    assert LS.question_formulas(q) == []


def test_reader_precedence_and_right_associative_conditional():
    (f,) = LS.question_formulas("φ=!P&Q|R^S->W->U<->V.")
    assert f.node == ("iff", ("impl", ("or", ("and", ("not", ("var", "P")), ("var", "Q")), ("xor", ("var", "R"), ("var", "S"))),
                              ("impl", ("var", "W"), ("var", "U"))), ("var", "V"))


# ---------------------------------------------------------------- the translation

def test_translation_has_the_truth_table_of_the_question_evaluator(drawer):
    n = 0
    for st in FORMULA_STAGES:
        for s in range(1, 21):
            for f in LS.question_formulas(drawer.draw(st, s).question):
                names = sorted({c for c in f.text if c.isupper()})
                code = compile(LS.formula_python(f.node), "<formula>", "eval")
                for bits in itertools.product((0, 1), repeat=len(names)):
                    env = dict(zip(names, bits))
                    assert bool(eval(code, env)) == eval_expr(f.text, {k: bool(v) for k, v in env.items()}), (st, s, f.text)
                n += 1
    assert n >= 300


@pytest.mark.parametrize("text,printed", [
    ("(!Q->(P<->Q))", "(not Q) <= (P == Q)"),
    ("((P^Q)<->!P)", "(P != Q) == (not P)"),
    ("(P->(Q->P))", "P <= (Q <= P)"),
    ("(!(P&Q)|(P->Q))", "not (P and Q) or P <= Q"),
])
def test_translation_prints(text, printed):
    (f,) = LS.question_formulas(f"φ={text}.")
    assert LS.formula_python(f.node) == printed


def test_a_material_question_prints_two_different_formulas(draws):
    # `a->b` is `a <= b`, not `not a or b`: the material variant states `!a|b` beside `a->b`, and one
    # print for both would make the program compare a formula with itself. Since ruling R-2 the variant name
    # is a claim, so the material draws are found by ψ's form, (!h|c) beside φ = (h->c).
    material = []
    for d in draws:
        phi, psi = LS.question_formulas(d.question)
        if phi.node[0] == "impl" and psi.node == ("or", ("not", phi.node[1]), phi.node[2]):
            material.append((d, phi, psi))
    assert material
    for d, phi, psi in material:
        assert LS.formula_python(phi.node) != LS.formula_python(psi.node), d.question


# ---------------------------------------------------------------- bind lines and the fill

@pytest.mark.parametrize("text", ["~1=d1", "~1=q1", "~1=v1", "&1=f1", "#1=f1", "%1=f1", "@1=f1", "~1=f0"])
def test_formula_slots_take_formula_refs_only(text):
    with pytest.raises(LS.TemplateError):
        LS.parse_bind(text)


def test_formula_bind_parses_and_template_names_its_slots():
    assert LS.parse_bind("~1=f1 ~2=f2 #1=q1").slots == {"~1": "f1", "~2": "f2", "#1": "q1"}
    assert LS.template_slot_names(IMPLICATION.split("---\n", 1)[1]) == {"~1", "~2"}


def test_a_missing_formula_is_a_fill_error_never_a_default():
    with pytest.raises(LS.FillError) as exc:
        LS.fill_python(lane_block(IMPLICATION), "Is ψ the converse of φ? Setup: φ=(P->Q) (converse).")
    assert exc.value.code == "fill_error" and "formula" in exc.value.detail


def test_lean_has_no_formula_slot():
    b = LS.parse_bind("~1=f1")
    with pytest.raises(LS.FillError):
        LS.Filler(b, LS.QuestionAtoms.of("φ=(P->Q)."), [], tool="lean").fill("theorem t : ~1 := by")


def test_l82_fails_a_formula_slot_in_a_lean_block():
    text = ("stage: 34.3\nlane: implication_variants\ntool: lean\nkind: value\ntype: label\nbind: ~1=f1\n"
            "signature: theorem t : ~1 := by\nproof: (value) => decide\n---\n  intro v1 h\n  exact h")
    lane = LS.parse_lane("test", 1, text)
    rep = lint.Report()
    lint.lint_lane_binds(lane, "test", rep)
    assert [r for _, r, m in rep.items if "formula slot" in m] == ["L82"], rep.items


def test_fill_writes_each_formula_of_real_draws(draws):
    lane = lane_block(IMPLICATION)
    for d in draws:
        body = LS.fill_python(lane, d.question).body
        phi, psi = (LS.formula_python(f.node) for f in LS.question_formulas(d.question))
        assert body.split("\n")[1] == (f"rows = [((P, Q), {phi}, {psi}) for P, Q in itertools.product((0, 1), repeat=2)]"), d.seed


# ---------------------------------------------------------------- L97

DROPS_PSI = IMPLICATION.replace("bind: ~1=f1 ~2=f2", "bind: ~1=f1").replace("~1, ~2)", "~1, ~1)")


def test_l97_fails_a_program_that_drops_a_question_formula(draws):
    d = next(d for d in draws if asked(d))
    lane = lane_block(DROPS_PSI)
    f = LS.fill_python(lane, d.question)
    problems = LS.formula_problems(f.body, d.question, f.template)
    assert problems and "does not reach the program" in problems[0], problems
    with pytest.raises(E.EmitError) as exc:
        E.emit(lane, d.question, E.guess_of(d.answer))
    assert exc.value.code == "ungrounded_formula"


def test_l97_fails_a_formula_the_question_does_not_state(draws):
    d = draws[0]
    f = LS.fill_python(lane_block(IMPLICATION), d.question)
    phi = LS.formula_python(LS.question_formulas(d.question)[0].node)
    forged = f.body.replace(phi, "P and Q", 1)
    problems = LS.formula_problems(forged, d.question, f.template)
    assert any("no formula of the question" in p for p in problems), problems
    assert any("does not reach the program" in p for p in problems), problems


def test_l97_passes_every_fill(draws):
    lane = lane_block(IMPLICATION)
    for d in draws:
        f = LS.fill_python(lane, d.question)
        assert LS.formula_problems(f.body, d.question, f.template) == [], d.seed


def test_l97_ignores_a_template_without_a_formula_slot():
    assert LS.formula_problems("P = 1\nprint(P)", "φ=(P->Q).", "P = #1\nprint(P)") == []


# ---------------------------------------------------------------- the lane end to end

def test_the_block_prints_the_dsl_answer_of_every_asked_draw(draws, ex):
    lane = lane_block(IMPLICATION)
    ds = [d for d in draws if asked(d)]
    results = ex.run_many([LS.fill_python(lane, d.question).body for d in ds])
    for d, res in zip(ds, results):
        assert res.ok, (d.seed, res.exc or res.err)
        guess = E.guess_of(d.answer)
        typ, read = LS.outcome_typing(lane, LS.outcome_of(lane, guess), guess)
        g, o = C.read_guess(guess, typ, read), C.read_stdout(res.out, typ)
        assert C.same(g, o, typ) and C.same_form(g, o, typ), (d.seed, res.out, guess)


def test_the_answers_are_not_constant_and_the_exclusion_is_the_unasked_template(draws):
    assert {d.answer.split(",")[0] for d in draws} == {"equivalent", "not_equivalent"}
    assert len({d.answer for d in draws}) >= 8
    (src,) = lane_block(IMPLICATION).list("exclude")
    hit = LS.compile_predicate(src)
    assert {d.seed for d in draws if hit(d.question)} == {d.seed for d in draws if not asked(d)} != set()


# ---------------------------------------------------------------- the shape key (v2.7 §4.2)

def test_one_template_is_one_shape_and_a_formula_is_one_token(draws):
    lane = lane_block(IMPLICATION)
    shapes = {A.program_shape(LS.fill_python(lane, d.question).body) for d in draws}
    assert len(shapes) == 1
    (shape,) = shapes
    assert "~, ~)" in shape and " and " not in shape.split("\n")[1]
    # a comparison of two program names is not a formula and keeps its operator
    assert A.program_shape("a = 1\nb = 2\nprint(a != b)") == "n1 = #\nn2 = #\nprint(n1 != n2)"
    assert A.program_shape("P = 1\nprint(P < 2)") == "n1 = #\nprint(n1 < #)"
