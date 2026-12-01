"""W-DS (Spec 03 T-305): the discrete ops on real draws and on hand-worked values.

- Every op lane of bands 34-35 and 38.3 (admitted since ruling R-2, T-503) compiles the real draws of seeds 1-30
  into programs that admission's own judge accepts against the generator's DSL answer, on every variant.
- The programs are the raw lanes' programs byte for byte (the §3.8 migration contract: no stdout change), except
  35.3 and 35.11 since the maintainer rulings of 2026-10-05: real booleans and a BFS (W-SM; the pinned programs below).
- Each reference oracle agrees with a value worked by hand (DESIGN-GUIDE N-54: an oracle can share a blind spot).
- Each refusal is named: a formula pair over one letter, a table that is not n x n, edges that are not triples.

The parity of every emitter against its reference at OPS_PARITY_N=1000 is `test_parity.py` (module `discrete`).
"""
from __future__ import annotations

import contextlib
import io

import pytest

from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops import transcribe as TR
from olympiad_data.tool_records.pyexec import PyExecutor

from op_draws import judge_every_variant, op_lane
from test_parity import parity_failures

SETS = ("type: record", "read: union=[$0];intersection=[$1];difference=[$2] => ([$0], [$1], [$2])", "op: set_ops(d1, d2)")
TOTAL = ("type: record", "read: total_map => True", "read: not_total_map => False", "op: is_total_map(d1, d2, d3)")
GRAPH = ("type: record", "read: degrees=($0);connected=true => ({$0}, True)",
         "read: degrees=($0);connected=false => ({$0}, False)", "op: graph_degrees_connected(d1, d2)")
FORMULA = ("type: record", "read: equivalent,trues=$0 => ('equivalent', $0)",
           "read: not_equivalent,mismatches=$0,wit=P=$1,Q=$2 => ('not_equivalent', $0, ($1, $2))", "op: formula_equiv(f1, f2)")
GROUP = ("type: record", "type: fails:identity => label", "read: group;n=$0 => ('group', $0)",
         "read: fails:closure@($0,$1) => ('fails:closure', ($0, $1))", "read: fails:inverse@$0 => ('fails:inverse', $0)",
         "read: fails:assoc@($0,$1,$2) => ('fails:assoc', ($0, $1, $2))", "op: group_table_audit(n1, d1)")


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


@pytest.fixture(scope="module")
def ex():
    with PyExecutor(2) as x:
        yield x


def run(body: str) -> str:
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        exec(compile(body, "<record>", "exec"), {})  # noqa: S102  a compiled op program, no input
    return out.getvalue()


def reference(op_name: str, question: str, op_line: str) -> str:
    """The op's reference oracle on a question, through the transcriber (the path parity takes)."""
    atoms = TR.transcribe(question)
    args = [R.Arg(OC.atom_type(atoms.ref(r)), None, atoms.ref(r), None) for r in LS.parse_op_line(op_line).refs()]
    return R.lookup(op_name).reference(*args)


# ---------------------------------------------------------------- real draws, every variant admitted

REAL = [("35.1", "set_operations", SETS), ("35.3", "finite_maps", TOTAL), ("35.11", "graph_basics", GRAPH),
        ("38.3", "abstract_group_38_3", GROUP), ("38.3", "abstract_group_38_3_edge", GROUP)]


@pytest.mark.parametrize("stage,lane_name,lines", REAL, ids=[f"{s}/{n}" for s, n, _ in REAL])
def test_every_variant_of_every_real_draw_is_admitted(drawer, ex, stage, lane_name, lines):
    lane = op_lane(stage, lane_name, *lines)
    seeds = [s for s in range(1, 401) if drawer.draw_lane(stage, lane_name, s) is not None][:30]
    judged = judge_every_variant(drawer, ex, lane, stage, lane_name, seeds)
    assert len(judged) == 30
    bad = [(j.seed, j.variants) for j in judged if not j.admitted]
    assert bad == [], bad[:2]


def test_formula_equiv_admits_every_two_letter_draw_of_34_3_and_names_the_rest(drawer, ex):
    lane = op_lane("34.3", "implication_variants", *FORMULA)
    judged = judge_every_variant(drawer, ex, lane, "34.3", "implication_variants", range(1, 61))
    one_letter = [j for j in judged if j.variants[0][1] == "no_emitter"]
    assert all("one letter" in j.variants[0][2] for j in one_letter)
    assert len(one_letter) < 15 and all(j.admitted for j in judged if j not in one_letter)


# ---------------------------------------------------------------- the raw lanes' programs, byte for byte

RAW = {
    ("35.1", 6): ["L = {'c', 'd'}\nR = {'a', 'b'}\nprint((sorted(L | R), sorted(L & R), sorted(L - R)))"],
    ("35.3", 1): ["f = {'a': 1}\nprint(set(f) == {'a', 'c'} and all(f[x] in {0, 1, 2} for x in f))",
                  "f = {'a': 1}\nprint(set(f) == {'a', 'c'} and {f[x] for x in f} <= {0, 1, 2})"],
    ("35.11", 2): ["V = {'a', 'b', 'e'}\nE = {('b', 'e')}\nseen = set()\nlevel = {min(V)}\nwhile level:\n    seen |= level\n"
                   "    level = ({w for u, w in E if u in level} | {u for u, w in E if w in level}) - seen\n"
                   "print(({v: sum(v in uv for uv in E) for v in sorted(V)}, seen == V))",
                   "V = {'a', 'b', 'e'}\nE = {('b', 'e')}\nqueue = [min(V)]\nfor u in queue:\n"
                   "    queue += [w for w in V if w not in queue and ((u, w) in E or (w, u) in E)]\n"
                   "print(({v: sum(v in uv for uv in E) for v in sorted(V)}, set(queue) == V))"],
    # 34.3 seed 4 after ruling R-2 (W-R2, 2026-10-05): φ=(!Q->!P), ψ=(!!Q->!!P), its inverse, proposed as the
    # contrapositive.
    ("34.3", 4): ["import itertools\nrows = [((P, Q), (not Q) <= (not P), (not not Q) <= (not not P)) for P, Q in "
                  "itertools.product((0, 1), repeat=2)]\nmismatches = [w for w, a, b in rows if a != b]\nprint(('equivalent', "
                  "sum(a for w, a, b in rows)) if mismatches == [] else ('not_equivalent', len(mismatches), mismatches[0]))"],
}
LANES = {"35.1": ("set_operations", SETS), "35.3": ("finite_maps", TOTAL), "35.11": ("graph_basics", GRAPH),
         "34.3": ("implication_variants", FORMULA)}


@pytest.mark.parametrize("stage,seed", sorted(RAW), ids=[f"{s}@{n}" for s, n in sorted(RAW)])
def test_the_op_program_is_the_pinned_program(drawer, stage, seed):
    name, lines = LANES[stage]
    d = drawer.draw_lane(stage, name, seed)
    bodies = [c.filled.body for c in OC.fill_variants(op_lane(stage, name, *lines), d.question, E.guess_of(d.answer))]
    op = R.lookup(LS.parse_op_line(lines[-1][len("op: "):]).call[1])
    assert bodies[:len(RAW[(stage, seed)])] == RAW[(stage, seed)] and len(bodies) == len(op.python_emitters)


def test_the_draw_key_picks_the_raw_lanes_35_3_variant(drawer):
    """The raw 35.3 lane picked its variant with `alt=1|2`; the op lane's two emitters are in that order, so the key
    picks the same program (seed 1: variant 1, seed 3: variant 2, the family file's records)."""
    lane = op_lane("35.3", "finite_maps", *TOTAL)
    for seed, needle in ((1, "all(f[x] in"), (3, "{f[x] for x in f} <=")):
        d = drawer.draw_lane("35.3", "finite_maps", seed)
        c = OC.compile_lane(lane, d.question, E.guess_of(d.answer), LS.DrawKey("35.3", "finite_maps", seed))
        assert needle in c.filled.body


def test_group_table_audit_is_the_38_3_lane_program(drawer):
    # Seed 1 of the edge lane after ruling R-2 (W-R2, 2026-10-05): a shuffled Z_3 (identity 2) with one cell
    # edited; (0*0)*1 = 1*1 = 1 and 0*(0*1) = 0*2 = 0.
    d = drawer.draw_lane("38.3", "abstract_group_38_3_edge", 1)
    assert d.answer == "fails:assoc@(0,0,1)"
    (c,) = OC.fill_variants(op_lane("38.3", "abstract_group_38_3_edge", *GROUP), d.question, E.guess_of(d.answer))
    assert c.filled.body.split("\n")[1:3] == ["T = [[1, 2, 0], [2, 1, 1], [0, 1, 2]]", "Z = range(3)"]
    assert run(c.filled.body) == "('fails:assoc', (0, 0, 1))\n"


# ---------------------------------------------------------------- references against hand values (N-54)


@pytest.mark.parametrize("data,value", [
    ("L=[a,b,d,e], R=[c,d]", "(['a', 'b', 'c', 'd', 'e'], ['d'], ['a', 'b', 'e'])"),
    ("L=[3,1,2], R=[2,5]", "({1, 2, 3, 5}, {2}, {1, 3})"),  # numbers print through sympy.FiniteSet, ascending
    ("L=[1,2], R=[3]", "({1, 2, 3}, EmptySet, {1, 2})"),
])
def test_set_ops_reference_and_program_are_the_hand_value(data, value):
    q = f"Compute the union, intersection, and difference of the finite sets. Data: {data}."
    assert reference("set_ops", q, "set_ops(d1, d2)") == value
    assert {run(c.filled.body) for c in OC.fill_variants(op_lane("x.1", "t", *SETS), q)} == {value + "\n"}


@pytest.mark.parametrize("data,label", [
    ("dom=[a,c], cod=[0,1,2], f=(a↦1,c↦2)", "True"),
    ("dom=[a,c], cod=[0,1,2], f=(a↦1)", "False"),  # c has no value (every real `not` draw)
    ("dom=[a,c], cod=[0,1], f=(a↦1,c↦2)", "False"),  # 2 is not in cod
    ("dom=[a,c], cod=[0,1], f=(a↦1,c↦0,d↦1)", "False"),  # d is not in dom
])
def test_is_total_map_reference_and_programs_are_the_hand_value(data, label):
    q = f"Is f a total map dom→cod? Data: {data}."
    assert reference("is_total_map", q, "is_total_map(d1, d2, d3)") == label
    bodies = [c.filled.body for c in OC.fill_variants(op_lane("x.1", "t", *TOTAL), q)]
    assert len(bodies) == 2 and {run(b) for b in bodies} == {label + "\n"}


@pytest.mark.parametrize("data,value", [
    ("V=[a,b,c], E=[(a,c),(b,c)]", "({'a': 1, 'b': 1, 'c': 2}, True)"),
    ("V=[a,b,e], E=[(b,e)]", "({'a': 0, 'b': 1, 'e': 1}, False)"),  # 35.11 seed 2
    ("V=[a,b,c,d], E=[(a,b),(c,d)]", "({'a': 1, 'b': 1, 'c': 1, 'd': 1}, False)"),  # every vertex has an edge
    ("V=[a,b,c,d], E=[(d,c),(c,b),(b,a)]", "({'a': 1, 'b': 2, 'c': 2, 'd': 1}, True)"),  # a path written backwards: 3 levels
    ("V=[a,b,c,d], E=[(b,c),(c,d),(d,b)]", "({'a': 0, 'b': 2, 'c': 2, 'd': 2}, False)"),  # the least vertex is isolated
])
def test_graph_reference_and_programs_are_the_hand_value(data, value):
    q = f"Compute vertex degrees and decide connectivity. Data: {data}."
    assert reference("graph_degrees_connected", q, "graph_degrees_connected(d1, d2)") == value
    bodies = [c.filled.body for c in OC.fill_variants(op_lane("x.1", "t", *GRAPH), q)]
    assert len(bodies) == 2 and {run(b) for b in bodies} == {value + "\n"}


def test_connectivity_is_a_bfs_loop_and_not_the_cut_test():
    """maintainer 2026-10-05: 35.11 decides connectivity by breadth-first search; both emitters declare their loop, and
    neither writes the cut definition (the reference oracle's route)."""
    op = R.lookup("graph_degrees_connected")
    assert [em.loop for em in op.python_emitters] == [True, True]
    q = "Compute vertex degrees and decide connectivity. Data: V=[a,b,c], E=[(a,c),(b,c)]."
    bodies = [c.filled.body for c in OC.fill_variants(op_lane("x.1", "t", *GRAPH), q)]
    assert ["while level:" in bodies[0], "for u in queue:" in bodies[1]] == [True, True]
    assert not any("itertools" in b for b in bodies)


@pytest.mark.parametrize("formulas,value", [
    ("φ=(Q->P), ψ=(!Q->!P) (inverse)", "('not_equivalent', 2, (0, 1))"),  # 34.3 seed 4: rows PQ=01 and 10 differ
    ("φ=((!P&P)->(P->(Q|Q))), ψ=(!(!P&P)|(P->(Q|Q))) (material)", "('equivalent', 4)"),  # 34.3 seed 2: φ always true
    ("φ=(P&Q), ψ=(Q&P) (converse)", "('equivalent', 1)"),  # trues counts φ's true rows, not the 4 rows
])
def test_formula_reference_and_program_are_the_hand_value(formulas, value):
    q = f"Is ψ the converse of φ, and is it equivalent (φ≡ψ)? Data: {formulas}."
    assert reference("formula_equiv", q, "formula_equiv(f1, f2)") == value
    (c,) = OC.fill_variants(op_lane("x.1", "t", *FORMULA), q)
    assert run(c.filled.body) == value + "\n"


@pytest.mark.parametrize("table,value", [
    ("Z_3, T=[[0,1,2],[1,2,0],[2,0,1]]", "('group', 3)"),
    ("Z_3, T=[[0,1,2],[1,1,0],[2,0,1]]", "('fails:assoc', (1, 1, 2))"),  # (1*1)*2 = 0, 1*(1*2) = 1
    ("Z_3, T=[[0,1,2],[1,2,3],[2,0,1]]", "('fails:closure', (1, 2))"),  # 3 is outside Z_3
    ("Z_3, T=[[0,1,2],[1,0,2],[2,2,2]]", "('fails:inverse', 2)"),  # identity 0; row 2 is all 2, so 2*y is never 0
    ("Z_3, T=[[1,1,1],[1,1,1],[1,1,1]]", "fails:identity"),  # every product is 1, so e*x = x fails for x = 0
])
def test_group_reference_and_program_are_the_hand_value(table, value):
    q = f"Does the table T define a group on the stated carrier? Data: {table}."
    assert reference("group_table_audit", q, "group_table_audit(n1, d1)") == value
    (c,) = OC.fill_variants(op_lane("x.1", "t", *GROUP), q)
    assert run(c.filled.body) == value + "\n"


def test_mst_weight_on_the_74_15_seed_1_graph_in_bracket_form(drawer):
    """74.15 seed 1 writes `edges=2-3:9;3-4:17;0-1:19;1-2:3;0-3:20`, which no reader reads; the same graph in the
    bracket form HARD-4-DESIGN proposes for the sibling has MST weight 48 (3 + 9 + 17 + 19, the DSL answer)."""
    d = drawer.draw_lane("74.15", "verified_goal_sibling_74_15", 1)
    assert "edges=2-3:9;3-4:17;0-1:19;1-2:3;0-3:20" in d.question and d.answer == "48"
    assert TR.transcribe(d.question).structures == ()
    q = ("A weighted graph has edges E=[(2,3,9),(3,4,17),(0,1,19),(1,2,3),(0,3,20)] (an edge is (u,v,weight)). "
         "Find the total weight of a minimum spanning tree.")
    assert reference("mst_weight", q, "mst_weight(d1)") == "48"
    bodies = [c.filled.body for c in OC.fill_variants(op_lane("x.1", "t", "type: int", "op: mst_weight(d1)"), q)]
    assert len(bodies) == 2 and {run(b) for b in bodies} == {"48\n"}


# ---------------------------------------------------------------- named refusals


def test_formula_equiv_steps_aside_on_one_letter():
    q = "Is ψ the converse of φ, and is it equivalent (φ≡ψ)? Data: φ=(P->!P), ψ=(!P->P) (converse)."
    with pytest.raises(OC.CompileError) as exc:
        OC.fill_variants(op_lane("x.1", "t", *FORMULA), q)
    assert exc.value.code == "no_emitter" and "one letter" in exc.value.detail


def test_group_table_audit_steps_aside_on_a_table_that_is_not_n_by_n():
    q = "Does the table T define a group on the stated carrier? Data: Z_4, T=[[0,1,2],[1,2,0],[2,0,1]]."
    with pytest.raises(OC.CompileError) as exc:
        OC.fill_variants(op_lane("x.1", "t", *GROUP), q)
    assert exc.value.code == "no_emitter" and "is not 4 x 4" in exc.value.detail


def test_mst_weight_steps_aside_on_a_graph_with_no_spanning_tree():
    q = "Find the total weight of a minimum spanning tree. Data: E=[(0,1,4),(2,3,5)]."
    with pytest.raises(OC.CompileError) as exc:
        OC.fill_variants(op_lane("x.1", "t", "op: mst_weight(d1)"), q)
    assert exc.value.code == "no_emitter" and "not connected" in exc.value.detail


@pytest.mark.parametrize("q,op_line", [
    ("Find the total weight of a minimum spanning tree. Data: E=[(0,1),(1,2)].", "mst_weight(d1)"),
    ("Compute vertex degrees and decide connectivity. Data: V=[a,b], E=[a,b].", "graph_degrees_connected(d1, d2)"),
])
def test_an_argument_of_the_wrong_shape_is_a_type_error(q, op_line):
    with pytest.raises(OC.CompileError) as exc:
        OC.fill_variants(op_lane("x.1", "t", f"op: {op_line}"), q)
    assert exc.value.code == "op_arg_type"


def test_a_program_name_never_equals_a_question_structure_name():
    """A structure the question calls `x` (the total map's key variable) renames the program's variable."""
    q = "Is x a total map dom→cod? Data: dom=[a,c], cod=[0,1], x=(a↦1,c↦0)."
    for c in OC.fill_variants(op_lane("x.1", "t", *TOTAL), q):
        assert "x = {'a': 1, 'c': 0}" in c.filled.body and "for x0 in x" in c.filled.body
        assert run(c.filled.body) == "True\n"


# ---------------------------------------------------------------- falsification of the parity gate on these ops


def _broken(base: str, name: str, emitter: R.Emitter) -> R.Op:
    good = R.lookup(base)

    def parity(rng):
        c = R.case(good.parity(rng))
        return R.Case(c.question, name + c.op_line[len(base):], c.declare, c.wording)
    return R.Op(name, good.params, good.result_type, good.python_emitters + (emitter,), good.comparator, good.why,
                good.words, parity, good.reference, module="test")


@pytest.mark.parametrize("base,emitter", [
    ("is_total_map", R.Emitter("forgets the domain", lambda dom, cod, f: R.Prog(
        ("f = " + f.py,), f"all(f[x] in {cod.py} for x in f)"))),
    ("graph_degrees_connected", R.Emitter("follows edges one way only", lambda V, E_: R.Prog(
        (f"V = {V.py}", f"E = {E_.py}", "seen = set()", "level = {min(V)}",
         "while level:\n    seen |= level\n    level = {w for u, w in E if u in level} - seen"),
        "({v: sum(v in uv for uv in E) for v in V}, seen == V)"), loop=True)),
    ("mst_weight", R.Emitter("any |V| - 1 edges", lambda E_: R.Prog(
        (f"E = {E_.py}",), "min(sum(w for u, v, w in T) for T in itertools.combinations(E, len({x for u, v, w in E "
                           "for x in (u, v)}) - 1))"))),
], ids=["total_map_without_dom", "mst_without_cuts", "bfs_one_way"])
def test_parity_catches_a_broken_discrete_emitter(ex, base, emitter):
    name = base + "_broken"
    try:
        R.register(lambda: _broken(base, name, emitter))
        failures, _, _ = parity_failures(R.lookup(name), ex, n=60)
        assert any("emitters disagree" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister(name)
