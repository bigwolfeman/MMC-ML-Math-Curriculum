"""The structure slot (STYLE v2.6 §8.4.2, §8.4.3, §7, L97): a `&k` template
slot bound to `dN`, the N-th structure the question states, filled as a
Python literal by the fill table.

Each test states the contract it guards, on real band-35 draws of the
training path where the contract is about questions: the reader finds the
structures a question states and no notation, a bind line maps structure
slots to structure refs only, the fill writes the fill table's literal, L97
fails a program that drops a structure or holds one the question does not
state, a `read:` list slot reads names as strings and `k:v` entries as a dict
(and an empty capture as the empty set), and the pilot lane blocks print
every draw's DSL answer in its form.
"""
from __future__ import annotations

import pytest

from olympiad_data.tool_records import comparator as C
from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.pyexec import PyExecutor

# The pilot lane blocks of docs/.../band-35-discrete/discrete-structures.md, byte for byte.
SET_OPS = """stage: 35.1
lane: set_operations
tool: python
type: record
read: union=[$0];intersection=[$1];difference=[$2] => ({$0}, {$1}, {$2})
bind: &1=d1 &2=d2
---
L = &1
R = &2
print((L | R, L & R, L - R))"""

TOTAL_MAP = """stage: 35.3
lane: finite_maps
tool: python
type: label
bind: &1=d1 &2=d2 &3=d3 alt=1|2
---
f = &3
print('total_map' if set(f) == &1 and all(f[x] in &2 for x in f) else 'not_total_map')
====
f = &3
print('total_map' if set(f) == &1 and {f[x] for x in f} <= &2 else 'not_total_map')"""

GRAPH = """stage: 35.11
lane: graph_basics
tool: python
type: record
read: degrees=($0);connected=$1 => ({$0}, '$1')
bind: &1=d1 &2=d2
---
import itertools
V = &1
E = &2
print(({v: sum(v in e for e in E) for v in V}, 'true' if all(any((u in S) != (w in S) for u, w in E) for r in range(1, len(V)) for S in itertools.combinations(V, r)) else 'false'))"""

PILOTS = {"35.1": SET_OPS, "35.3": TOTAL_MAP, "35.11": GRAPH}
SEEDS = range(1, 81)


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
    return {st: [drawer.draw(st, s) for s in SEEDS] for st in ("35.1", "35.3", "35.7", "35.11")}


@pytest.fixture(scope="module")
def ex():
    with PyExecutor(workers=2, timeout=5.0) as e:
        yield e


# ---------------------------------------------------------------- the reader, on real draws

def test_reader_finds_every_structure_of_real_band35_questions(draws):
    # 35.1 states L and R, 35.3 dom, cod and f, 35.7 D and B, 35.11 V and E: on every draw, in question order.
    want = {"35.1": ["L", "R"], "35.3": ["dom", "cod", "f"], "35.7": ["D", "B"], "35.11": ["V", "E"]}
    for st, ds in draws.items():
        for d in ds:
            texts = [s.text for s in LS.question_structures(d.question)]
            assert len(texts) == len(want[st]), (d.question, texts)
            starts = [d.question.index(f"{n}=") + len(n) + 1 for n in want[st]]
            assert texts == [d.question[i:i + len(t)] for i, t in zip(starts, texts)], d.question
            assert all(d.question[i + len(t):i + len(t) + 1] in {",", ".", ""} for i, t in zip(starts, texts)), d.question


def test_reader_skips_notation_and_argument_lists():
    q = "Find $(x,y)$ with $[ABD]=4$, E[X], f(a,b), δ(S,0)=S and the aside (set operations). Data: L=[a,c]."
    assert [s.text for s in LS.question_structures(q)] == ["[a,c]"]


def test_reader_reads_latex_braces_maps_and_membership():
    q = r"f=\{0↦y1,1↦y0\}; steps∈\{1,2\}; accept=\{q0\}; objects: {p0↦q0,p1↦q1}"
    assert [s.text for s in LS.question_structures(q)] == [r"\{0↦y1,1↦y0\}", r"\{1,2\}", r"\{q0\}", "{p0↦q0,p1↦q1}"]


@pytest.mark.parametrize("q", ["rows=[00,01,10,11]", "π=[π,2]", "c=(t1,t2;t3,t4)", "m=(a↦1,b)", "x=(lite)"])
def test_reader_refuses_digit_strings_pi_mixed_separators_and_mixed_entries(q):
    assert LS.question_structures(q) == []


def test_a_failed_group_is_scanned_inside():
    assert [s.text for s in LS.question_structures("(with L=[a,e] given)")] == ["[a,e]"]


# ---------------------------------------------------------------- the fill table

@pytest.mark.parametrize("q,default,ordered", [
    ("L=[a,e]", "{'a', 'e'}", "['a', 'e']"),
    ("R=[(a,a),(e,a)]", "{('a', 'a'), ('e', 'a')}", "[('a', 'a'), ('e', 'a')]"),
    ("f=(a↦1,e↦1)", "{'a': 1, 'e': 1}", "{'a': 1, 'e': 1}"),
    ("g=(0↦x,1↦y)", "{0: 'x', 1: 'y'}", "{0: 'x', 1: 'y'}"),
    ("B=[[b,e],[a]]", "[{'b', 'e'}, {'a'}]", "[['b', 'e'], ['a']]"),
    ("A=[[−7,−1],[6,5]]", "[{-7, -1}, {6, 5}]", "[[-7, -1], [6, 5]]"),
    ("p=(2/5,1)", "(Fraction(2, 5), 1)", "(Fraction(2, 5), 1)"),
    ("E=[(a,c)]", "{('a', 'c')}", "[('a', 'c')]"),
    ("t=(a,)", None, None),
    ("I=[]", "set()", "[]"),
    ("S=[x]", "{'x'}", "['x']"),
])
def test_fill_table(q, default, ordered):
    ss = LS.question_structures(q)
    if default is None:
        assert ss == []  # `(a,)` has an empty item: no structure
        return
    assert [LS.structure_literal(s.node) for s in ss] == [default]
    assert [LS.structure_literal(s.node, ordered=True) for s in ss] == [ordered]


# ---------------------------------------------------------------- bind lines

@pytest.mark.parametrize("text", ["&1=q1", "&1=v1", "#1=d1", "%1=d1", "@1=d1", "##1=d1", "&1=d0", "&1=d1:set"])
def test_structure_slots_take_structure_refs_only(text):
    with pytest.raises(LS.TemplateError):
        LS.parse_bind(text)


def test_structure_bind_parses_and_template_names_its_slots():
    assert LS.parse_bind("&1=d1 &2=d2:list #1=q1").slots == {"&1": "d1", "&2": "d2:list", "#1": "q1"}
    assert LS.template_slot_names("L = &1\nprint(L & R, &2)") == {"&1", "&2"}  # `L & R` is the operator, not a slot


def test_a_missing_structure_is_a_fill_error_never_a_default():
    lane = lane_block(SET_OPS)
    with pytest.raises(LS.FillError) as exc:
        LS.fill_python(lane, "Compute the union. Here L=[a,e].")
    assert exc.value.code == "fill_error" and "1 structure(s)" in exc.value.detail


def test_lean_has_no_structure_slot():
    b = LS.parse_bind("&1=d1")
    with pytest.raises(LS.FillError):
        LS.Filler(b, LS.QuestionAtoms.of("L=[a,e]"), [], tool="lean").fill("theorem t : &1 := by")


# ---------------------------------------------------------------- the fill on real draws

def test_fill_writes_each_structure_of_real_draws(draws):
    lane = lane_block(SET_OPS)
    for d in draws["35.1"]:
        body = LS.fill_python(lane, d.question).body
        left, right = LS.question_structures(d.question)
        assert body == f"L = {LS.structure_literal(left.node)}\nR = {LS.structure_literal(right.node)}\nprint((L | R, L & R, L - R))"


def test_record_template_matches_its_fill_and_holds_the_question_structures(draws):
    lane = lane_block(GRAPH)
    for d in draws["35.11"][:20]:
        f = LS.fill_python(lane, d.question)
        m = LS.match_template(LS.python_templates(lane.body)[0], f.body, [], LS.question_numbers(d.question))
        assert m is not None and set(m.slots) == {"&1", "&2"}
        assert LS.structure_problems(f.body, d.question, f.template, m.slots) == []


# ---------------------------------------------------------------- L97

DROPS_R = """stage: 35.1
lane: set_operations
tool: python
type: record
read: union=[$0];intersection=[$1];difference=[$2] => ({$0}, {$1}, {$2})
bind: &1=d1
---
L = &1
print((L, L, L))"""


def test_l97_fails_a_program_that_drops_a_question_structure(draws):
    d = draws["35.1"][0]
    f = LS.fill_python(lane_block(DROPS_R), d.question)
    problems = LS.structure_problems(f.body, d.question, f.template)
    assert problems and "does not reach the program" in problems[0]
    with pytest.raises(E.EmitError) as exc:
        E.emit(lane_block(DROPS_R), d.question, E.guess_of(d.answer))
    assert exc.value.code == "ungrounded_structure"


def test_l97_fails_a_structure_the_question_does_not_state(draws):
    d = draws["35.1"][0]
    f = LS.fill_python(lane_block(SET_OPS), d.question)
    forged = f.body.replace(f.body.split("\n")[1][4:], "{'z'}", 1)  # R = {'z'}: no structure of the question
    problems = LS.structure_problems(forged, d.question, f.template)
    assert any("no structure of the question" in p for p in problems), problems


def test_l97_passes_every_pilot_fill(draws):
    for st, text in PILOTS.items():
        lane = lane_block(text)
        for d in draws[st]:
            for f in LS.fill_variants(lane, d.question, E.guess_of(d.answer)):
                assert LS.structure_problems(f.body, d.question, f.template) == [], (st, d.seed)


# ---------------------------------------------------------------- the comparator

def test_read_names_as_strings_and_an_empty_capture_as_the_empty_set():
    read = "union=[$0];intersection=[$1];difference=[$2] => ({$0}, {$1}, {$2})"
    g = C.read_guess("union=[a,b,c,d];intersection=[];difference=[c,d]", "record", read)  # 35.1 seed 6
    assert g == ({"a", "b", "c", "d"}, set(), {"c", "d"})
    out = C.read_stdout("({'b', 'a', 'd', 'c'}, set(), {'d', 'c'})\n", "record")
    assert C.same(g, out, "record") and C.same_form(g, out, "record")


def test_a_wrong_set_and_a_sorted_list_both_fail():
    read = "union=[$0];intersection=[$1];difference=[$2] => ({$0}, {$1}, {$2})"
    g = C.read_guess("union=[a,c,d,e];intersection=[c];difference=[a]", "record", read)
    assert not C.same(g, C.read_stdout("({'a', 'c', 'd', 'e'}, {'c'}, {'e'})", "record"), "record")
    assert not C.same(g, C.read_stdout("(['a', 'c', 'd', 'e'], ['c'], ['a'])", "record"), "record")


def test_read_a_map_as_a_dict_and_a_verdict_field_as_a_label():
    read = "degrees=($0);connected=$1 => ({$0}, '$1')"
    g = C.read_guess("degrees=(a:0,b:1,e:1);connected=false", "record", read)  # 35.11 seed 2
    assert g == ({"a": 0, "b": 1, "e": 1}, "false")
    assert C.same_form(g, C.read_stdout("({'e': 1, 'a': 0, 'b': 1}, 'false')", "record"), "record")
    assert not C.same(g, C.read_stdout("({'e': 1, 'a': 1, 'b': 1}, 'false')", "record"), "record")
    assert not C.same(g, C.read_stdout("({'e': 1, 'a': 0, 'b': 1}, 'true')", "record"), "record")
    assert not C.same(g, C.read_stdout("({'e': 1, 'a': 0}, 'false')", "record"), "record")


@pytest.mark.parametrize("text,want", [
    ("a,b,(a,c)", "'a','b',('a','c')"),
    ("a:1,b:0", "'a':1,'b':0"),
    ("E,I", "'E','I'"),
    ("pi,oo", "pi,oo"),
    ("2*a,x + 1,sqrt(a),Max(a, b),-a", "2*a,x + 1,sqrt(a),Max(a, b),-a"),
])
def test_quote_names_quotes_bare_names_only(text, want):
    assert C.quote_names(text) == want


def test_an_expression_in_a_list_slot_keeps_its_reading():
    v = C.read_guess("x = 2a", "record", "x = $0 => {$0}")
    import sympy

    assert v == {2 * sympy.Symbol("a")}


# ---------------------------------------------------------------- the pilot lanes end to end

def test_every_pilot_variant_prints_the_dsl_answer_in_its_form(draws, ex):
    jobs = []
    for st, text in PILOTS.items():
        lane = lane_block(text)
        for d in draws[st]:
            guess = E.guess_of(d.answer)
            for f in LS.fill_variants(lane, d.question, guess):
                jobs.append((st, d.seed, f.alt, lane, guess, f.body))
    results = ex.run_many([j[5] for j in jobs])
    alts = set()
    for (st, seed, alt, lane, guess, _), res in zip(jobs, results):
        assert res.ok, (st, seed, res.exc or res.err)
        typ, read = LS.outcome_typing(lane, LS.outcome_of(lane, guess), guess)
        g, o = C.read_guess(guess, typ, read), C.read_stdout(res.out, typ)
        assert C.same(g, o, typ) and C.same_form(g, o, typ), (st, seed, alt, res.out, guess)
        alts.add((st, alt))
    assert (("35.3", 0) in alts) and (("35.3", 1) in alts)


def test_the_pilot_answers_are_not_constant(draws):
    # 35.3 and 35.11 draw both verdicts, and 35.1 draws an empty intersection, within seeds 1-80.
    assert {d.answer for d in draws["35.3"]} == {"total_map", "not_total_map"}
    assert {d.answer.split("connected=")[1] for d in draws["35.11"]} == {"true", "false"}
    assert any("intersection=[]" in d.answer for d in draws["35.1"])


# ---------------------------------------------------------------- the shape key (v2.6 §4.2)

def test_one_template_is_one_shape_over_every_draw(draws):
    from olympiad_data.tool_records import api_surface as A

    for st, text in PILOTS.items():
        lane = lane_block(text)
        by_alt: dict = {}
        for d in draws[st]:
            for f in LS.fill_variants(lane, d.question, E.guess_of(d.answer)):
                by_alt.setdefault(f.alt, set()).add(A.program_shape(f.body))
        assert all(len(v) == 1 for v in by_alt.values()), (st, {k: len(v) for k, v in by_alt.items()})
    # a different structure is still another shape; a verdict label is still part of it
    assert A.program_shape("L = {'a'}\nprint(L)") != A.program_shape("L = {'a'}\nprint(len(L))")
    assert "'total_map'" in A.program_shape("f = {'a': 1}\nprint('total_map' if set(f) == {'a'} else 'not_total_map')")
