"""W-OPT67: the Python ops of `ops/optimization_b.py` (68.2 shortest path, 70.1/70.6 Bellman backup, 70.2 policy
evaluation, 70.5 minimax).

- Parity: every emitter of every op prints the same text as the op's reference (another route: a sort, a
  relaxation with predecessors, term-by-term Fractions), on `OPS_PARITY_N` seeded questions (default 60; the gate runs 1,000); every
  emitter applies to some input; the generator varies its inputs.
- Shapes: each op writes at least two distinct program shapes (`api_surface.program_shape`).
- Real draws: each Python lane block of `band-67-70-optimization/` compiles the draws of seeds 1-400 it keeps into
  programs that admission's own judge accepts, every variant.
- Each reference agrees with a value worked by hand (N-54).
- Each refusal is named: a tie of two S→T paths, a non-positive weight, a P that is not a distribution, a γ outside
  [0, 1], a move that is not L or R.
- 68.2's path answer `5 via S->A->T` (maintainer ruling 2026-11-06: the generator writes a path with `->`, the comparator's
  ambiguous-hyphen gate stays strict) passes that gate, reads, and compares equal to itself and to the program's
  output, and unequal to another path.
- Falsification: an emitter with a real mistake (the Bellman max where the lane asks min; the minimax with max and
  min swapped) fails parity, and a wrong reference (the minimax value over each move's best leaf; the cost of the
  longest S→T path) fails parity.
"""
from __future__ import annotations

import os
import random
from pathlib import Path

import pytest

from olympiad_data.tool_records import admission as A
from olympiad_data.tool_records import api_surface as API
from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import optimization_b as OB
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops import transcribe as TR
from olympiad_data.tool_records.pyexec import PyExecutor

from op_draws import judge_every_variant, op_lane
from test_parity import diversity_bar, parity_failures, parity_run

N_INPUTS = int(os.environ.get("OPS_PARITY_N", "60"))
TRACES = Path(__file__).resolve().parents[3] / "docs/specs/02-track-b-curriculum-and-rl/traces"
FILES = [TRACES / "band-67-70-optimization/constrained-discrete.md",
         TRACES / "band-67-70-optimization/numerical-sequential.md"]
MINE = sorted(op.name for op in R.all_ops() if op.module == "optimization_b")


@pytest.fixture(scope="module")
def ex():
    with PyExecutor(2) as x:
        yield x


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


@pytest.fixture(scope="module")
def fam():
    return F.load_family(FILES)


def reference(op_name: str, question: str, op_line: str) -> str:
    """The op's reference oracle on a question, through the transcriber (the path parity takes)."""
    decl = op_lane("x.1", "t", f"op: {op_line}").declarations()
    atoms = TR.transcribe(question, **decl)
    args = [R.Arg(OC.atom_type(atoms.ref(r)), None, atoms.ref(r), None) for r in LS.parse_op_line(op_line).refs()]
    return R.lookup(op_name).reference(*args)


def test_the_module_registers_its_ops():
    assert MINE == ["bellman_backup_ab_max", "bellman_backup_ab_min", "bellman_backup_train_wait", "minimax_two_moves",
                    "policy_value_f", "policy_value_i", "shortest_path_sabt"]
    want = {"policy_value_f": 3, "policy_value_i": 3}
    for name in MINE:
        assert len(R.lookup(name).python_emitters) == want.get(name, 2), name


@pytest.mark.parametrize("name", MINE)
def test_every_emitter_prints_the_same_and_the_reference(ex, name):
    op = R.lookup(name)
    failures, seen, _, n_questions = parity_run(op, ex, N_INPUTS)
    assert failures == [], failures[:3]
    assert max(seen) == len(op.python_emitters), seen  # every emitter applied to some input
    assert n_questions >= diversity_bar(op, N_INPUTS), n_questions


@pytest.mark.parametrize("name", MINE)
def test_each_emitter_writes_its_own_program_shape(name):
    op = R.lookup(name)
    rng = random.Random(f"{name}|shapes")
    shapes = set()
    for _ in range(20):
        c = R.case(op.parity(rng))
        lane = op_lane("x.1", "parity", f"op: {c.op_line}")
        for comp in OC.fill_variants(lane, c.question):
            shapes.add(API.program_shape(comp.filled.body))
    assert len(shapes) >= len(op.python_emitters), shapes


def _python_blocks(fam):
    return sorted((k, by["python"]) for k, by in fam.blocks.items() if "python" in by)


def test_the_python_blocks_are_the_ones_this_file_judges(fam):
    names = {k for k, _ in _python_blocks(fam)}
    assert {s for s, _ in names} == {"68.2", "70.1", "70.2", "70.5", "70.6"}, sorted(names)


@pytest.mark.parametrize("stage,lane", [
    ("68.2", "dijkstra_nonnegative"), ("70.1", "stage70_bellman"), ("70.1", "stage70_bellman_min_cost"),
    ("70.1", "stage70_bellman_negative_reward"), ("70.1", "stage70_bellman_tie"),
    ("70.2", "stage70_policy_evaluation"), ("70.2", "stage70_policy_evaluation_deterministic"),
    ("70.2", "stage70_policy_evaluation_negative_reward"), ("70.5", "stage70_minimax"),
    ("70.5", "stage70_minimax_negative"), ("70.5", "stage70_minimax_prune_bound"), ("70.5", "stage70_minimax_tie"),
    ("70.6", "stage70_sequential_assembly"), ("70.6", "stage70_sequential_assembly_negative"),
    ("70.6", "stage70_sequential_assembly_tie"),
])
def test_the_python_block_admits_its_real_draws(ex, drawer, fam, stage, lane):
    block = fam.blocks[(stage, lane)]["python"]
    seeds = []
    for seed in range(1, 401):
        d = drawer.draw_lane(stage, lane, seed)
        if d is None or A.predicate_hit(block, d) is not None:
            continue
        seeds.append(seed)
        if len(seeds) == 30:
            break
    assert len(seeds) >= 10, seeds
    judged = judge_every_variant(drawer, ex, block, stage, lane, seeds)
    bad = [(j.seed, j.question, [v[1:] for v in j.variants if v[1] is not None]) for j in judged if not j.admitted]
    assert bad == [], bad[:3]


@pytest.mark.parametrize("op_name,question,op_line,want", [
    # S->A->T 2+3 = 5, S->B->T 2+5 = 7, S->A->B->T 2+6+5 = 13
    ("shortest_path_sabt", "Resolve shortest path optimization with the finite/exact data S->A 2,S->B 2,A->B 6,A->T 3,"
     "B->T 5.", "shortest_path_sabt(n1, n2, n3, n4, n5)", "(5, 'S->A->T')"),
    # S->A->T 8+1 = 9, S->B->T 5+3 = 8, S->A->B->T 8+1+3 = 12
    ("shortest_path_sabt", "shortest path optimization: use exact arithmetic on S->A 8,S->B 5,A->B 1,A->T 1,B->T 3.",
     "shortest_path_sabt(n1, n2, n3, n4, n5)", "(8, 'S->B->T')"),
    ("bellman_backup_ab_max", "Bellman Recurrence: compute the exact optimization atom for Q(a)=−6; Q(b)=0.",
     "bellman_backup_ab_max(n1, n2)", "(0, ['b'])"),
    ("bellman_backup_ab_min", "Bellman Recurrence ledger with mode=min; Q(a)=8; Q(b)=−8: give the exact answer.",
     "bellman_backup_ab_min(n1, n2)", "(-8, ['b'])"),
    ("bellman_backup_ab_max", "Use exact rational arithmetic for Bellman Recurrence; data Q(a)=3; Q(b)=3.",
     "bellman_backup_ab_max(n1, n2)", "(3, ['a', 'b'])"),
    ("bellman_backup_train_wait", "Compute Sequential Optimization Assembly; keep the arithmetic exact for Q(train)=3; "
     "Q(wait)=7.", "bellman_backup_train_wait(n1, n2)", "(7, ['wait'])"),
    # min(0,1) = 0 > min(−6,−2) = −6
    ("minimax_two_moves", "Minimax Optimization ledger with L=(0,1); R=(−6,−2): give the exact answer.",
     "minimax_two_moves(d1, d2)", "(0, ['L'])"),
    ("minimax_two_moves", "Compute Minimax Optimization; keep the arithmetic exact for L=(−2,3); R=(−2,0).",
     "minimax_two_moves(d1, d2)", "(-2, ['L', 'R'])"),
    # 0 + 1/4 · (3·8 + 2·5 + 1·5)/6 = 39/24 = 13/8
    ("policy_value_f", "Use exact rational arithmetic for Policy Evaluation Tiny MDP; data r=0; gamma=1/4; "
     "P=(3,2,1)/6; V_next=(8,5,5).", "policy_value_f(n1, n2, n3, d1, n7, d2)", "13/8"),
    # −4 + 1/3 · (−7) = −19/3
    ("policy_value_f", "Compute Policy Evaluation Tiny MDP; keep the arithmetic exact for r=−4; gamma=1/3; P=(1)/1; "
     "V_next=(−7).", "policy_value_f(n1, n2, n3, n4, n5, n6)", "-19/3"),
    # −1 + 1 · (0·2 + 5·(−1) + 3·(−5))/8 = −1 − 20/8 = −7/2
    ("policy_value_i", "Resolve Policy Evaluation Tiny MDP over the stated finite symbolic data r=−1; gamma=1; "
     "P=(0,5,3)/8; V_next=(2,−1,−5).", "policy_value_i(n1, n2, d1, n6, d2)", "-7/2"),
])
def test_references_agree_with_hand_values(ex, op_name, question, op_line, want):
    assert reference(op_name, question, op_line) == want
    lane = op_lane("x.1", "t", f"op: {op_line}")
    bodies = [c.filled.body for c in OC.fill_variants(lane, question)]
    assert [r.out for r in ex.run_many(bodies)] == [want + "\n"] * len(bodies)


@pytest.mark.parametrize("question,op_line,match", [
    ("shortest path optimization: use exact arithmetic on S->A 4,S->B 3,A->B 5,A->T 2,B->T 3.",
     "shortest_path_sabt(n1, n2, n3, n4, n5)", "tie"),  # S->A->T and S->B->T both cost 6
    ("shortest path optimization: use exact arithmetic on S->A 0,S->B 3,A->B 5,A->T 2,B->T 3.",
     "shortest_path_sabt(n1, n2, n3, n4, n5)", "positive"),
    ("Policy Evaluation Tiny MDP: data r=6; gamma=1/2; P=(4,2)/5; V_next=(−8,−2).",
     "policy_value_f(n1, n2, n3, d1, n6, d2)", "not a distribution"),
    ("Policy Evaluation Tiny MDP: data r=6; gamma=3/2; P=(3,2)/5; V_next=(−8,−2).",
     "policy_value_f(n1, n2, n3, d1, n6, d2)", "discount"),
    ("Policy Evaluation Tiny MDP: data r=6; gamma=2; P=(3,2)/5; V_next=(−8,−2).",
     "policy_value_i(n1, n2, d1, n5, d2)", "discount"),
    ("Minimax Optimization ledger with A=(0,1); R=(−6,−2): give the exact answer.", "minimax_two_moves(d1, d2)",
     "is not 'L'"),
])
def test_refusals_are_named(question, op_line, match):
    lane = op_lane("x.1", "t", f"op: {op_line}")
    with pytest.raises(OC.CompileError, match=match) as exc:
        OC.fill_variants(lane, question)
    assert exc.value.code in {"op_arg_type", "no_emitter"}, exc.value


def _variant(base: str, name: str, emitters: tuple, reference=None) -> R.Op:
    good = R.lookup(base)

    def parity(rng):
        c = R.case(good.parity(rng))
        return R.Case(c.question, name + c.op_line[len(base):], c.declare, c.wording)
    return R.Op(name, good.params, good.result_type, emitters, good.comparator, good.why, good.words, parity,
                reference or good.reference, module="optimization_b_test")


def test_parity_catches_a_bellman_backup_of_the_wrong_mode(ex):
    """Falsification: an emitter that takes the max where the op (mode=min) asks the min."""
    def wrong_mode(q1, q2):
        return R.Prog((f"V = max({q1.py}, {q2.py})",), f"(V, {{k for k, q in (('a', {q1.py}), ('b', {q2.py})) if q == V}})")
    try:
        R.register(lambda: _variant("bellman_backup_ab_min", "bellman_backup_ab_min_broken",
                                    R.lookup("bellman_backup_ab_min").python_emitters + (R.Emitter("max", wrong_mode),)))
        failures, _, _ = parity_failures(R.lookup("bellman_backup_ab_min_broken"), ex, n=30)
        assert any("emitters disagree" in f[2] for f in failures), failures[:2]
        assert not any("static check" in f[2] for f in failures), failures[:2]  # wrong by its value, not its text
    finally:
        R.unregister("bellman_backup_ab_min_broken")


def test_parity_catches_a_minimax_with_max_and_min_swapped(ex):
    """Falsification: `min(max(L), max(R))` reads both moves and is wrong whenever the moves' orders differ."""
    def swapped(left, right):
        return R.Prog((f"L = {left.py}", f"R = {right.py}", "value = min(max(L), max(R))"),
                      "(value, {m for m, leaves in (('L', L), ('R', R)) if max(leaves) == value})")
    try:
        R.register(lambda: _variant("minimax_two_moves", "minimax_two_moves_broken",
                                    R.lookup("minimax_two_moves").python_emitters + (R.Emitter("swapped", swapped),)))
        failures, _, _ = parity_failures(R.lookup("minimax_two_moves_broken"), ex, n=30)
        assert any("emitters disagree" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("minimax_two_moves_broken")


def test_parity_catches_a_wrong_reference(ex):
    """Falsification of the oracle: the reference scores each move by its best leaf, not its worst."""
    def best_leaf(left, right):
        best = {name: max(vals) for name, vals in OB._moves("minimax_two_moves", left, right)}
        top = max(best.values())
        return OB._print_argset(top, [name for name in best if best[name] == top])
    try:
        R.register(lambda: _variant("minimax_two_moves", "minimax_two_moves_broken",
                                    R.lookup("minimax_two_moves").python_emitters, best_leaf))
        failures, _, _ = parity_failures(R.lookup("minimax_two_moves_broken"), ex, n=30)
        assert any("reference" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("minimax_two_moves_broken")


def test_parity_catches_a_wrong_shortest_path_reference(ex):
    """Falsification of the oracle: the reference takes the longest S→T path."""
    def longest(*args):
        w = OB._sabt_weights(args)
        costs = sorted((sum(w[e] for e in edges), label) for label, edges in OB._SABT_PATHS)
        return str(costs[-1])
    try:
        R.register(lambda: _variant("shortest_path_sabt", "shortest_path_sabt_broken",
                                    R.lookup("shortest_path_sabt").python_emitters, longest))
        failures, _, _ = parity_failures(R.lookup("shortest_path_sabt_broken"), ex, n=20)
        assert any("reference" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("shortest_path_sabt_broken")


def test_the_arrow_path_answer_passes_the_hyphen_gate_and_compares(fam):
    """68.2's DSL answer writes its path with `->` (maintainer ruling 2026-11-06), as the question writes an edge. The
    ambiguous-hyphen gate (STYLE §3 m-5) stays strict: it still refuses the old `S-A-T`, and lets `S->A->T` pass.
    Through the lane's own `read:` line the answer equals itself and the program's printed pair, and differs from
    another path and another cost."""
    from olympiad_data.tool_records import comparator as C

    assert C.ambiguous_hyphens("5 via S-A-T")  # the old form is still refused
    for text in ("5 via S->A->T", "10 via S->A->B->T"):
        assert C.ambiguous_hyphens(text) == [], text
        assert C.to_render_minus(text) == text, text
    typ, read = LS.outcome_typing(fam.blocks[("68.2", "dijkstra_nonnegative")]["python"], LS.VALUE_OUTCOME)

    def guess(text):
        return C.read_guess(E.guess_of(text), typ, read)  # the path admission's judge takes

    g = guess("5 via S->A->T")
    assert C.same(g, guess("5 via S->A->T"), typ)
    assert C.same(g, C.read_stdout("(5, 'S->A->T')\n", typ), typ)
    assert not C.same(g, guess("5 via S->B->T"), typ)
    assert not C.same(g, guess("6 via S->A->T"), typ)
