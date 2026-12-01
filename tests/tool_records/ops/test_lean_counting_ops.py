"""Spec 03 T-608 (W-VD): the Lean ops of band 15 (`ops/lean_counting.py`).

`fixtures/lean_counting_pins.json` holds one admitted draw of seeds 1-400 per (op line, outcome) of the band-15
Lean op lanes, from the admission of the op lanes (`--tools lean`, kernel on the 3070). Every pinned body is the
template lane's body for the same draw, except the rows of the lanes the module docstring names (F-8, F-11):
`template_body` holds the template's body there. The tests call each op's `build` directly, so they run in a tree
without W-LA's verdict routing too; the registration test checks both trees.

The decision tests compare each verdict op's outcome with an oracle that takes another route (a breadth-first
search over the integers, the colour table of the board, networkx's Erdős–Gallai test and bipartite matching).

W-15 (maintainer 2026-10-05): 15.9 `rook_placements_off_diagonal` counts the permutations (F-8), and 15.19
`domino_region_tiling` writes its proofs to fit the 512-token budget (the scan's domino list, the ±1 colour sum).
Their pins come from W-15's admission; `template_body` is the template lane's body for the same draw.
"""
from __future__ import annotations

import itertools
import json
import random
import re
from dataclasses import replace
from pathlib import Path

import networkx as nx
import pytest

from olympiad_data.core.record_format import lean_answer_marks
from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as LL
from olympiad_data.tool_records.ops import lean_counting as C
from olympiad_data.tool_records.ops import lean_proof as P
from olympiad_data.tool_records.ops import transcribe as T

PINS = json.loads((Path(__file__).parent / "fixtures" / "lean_counting_pins.json").read_text())
VERDICT_OPS = ("parity_reachability", "checker_color", "regular_graph_or_infeasible", "domino_region_tiling")
F8 = {"dyck_word_count", "inverse_power_coefficient", "pairing_count", "max_disjoint_pairs",
      "rook_placements_off_diagonal"}
F11 = {("checker_color", "opposite color")}
SMALLER = {"domino_region_tiling"}  # W-15: proofs that fit 512 trained tokens (maintainer 2026-10-05 "make it smaller")


def _args(question: str, refs: list) -> list:
    atoms = T.transcribe(question)
    return [atoms.ref(r) for r in refs]


def _build(op: str, question: str, refs: list, outcome=None, value=None):
    args = _args(question, refs)
    if op in P.VERDICTS:
        return P.VERDICTS[op].build(args, outcome, [LL.Lit(v) for v in (value or [])])
    return LL.LEAN_OPS[op].build(args, value)


def _pin_build(pin, outcome=None, value=None, question=None):
    if pin["op"] in P.VERDICTS:
        return _build(pin["op"], question or pin["question"], pin["refs"], outcome or pin["outcome"],
                      pin["holes"] if value is None else value)
    return _build(pin["op"], question or pin["question"], pin["refs"],
                  value=int(pin["value"]) if value is None else value)


def _marks(built):
    """The answer marks `ops.lean.answer_marks` gives an op lane's record (other outcomes with open holes)."""
    st = built.statement
    body = st.body(list(built.proof))
    alts = [replace(o, holes=tuple(f"v{k}" for k in range(1, len(o.holes) + 1))).signature for _, o in built.others]
    holes = [(int(h[0]), int(h[1]), int(h[2])) for h in st.match.holes]
    return lean_answer_marks(body, st.kind, st.signature, holes=holes, alternatives=alts)


@pytest.mark.parametrize("pin", PINS, ids=[f"{p['stage']}-{p['lane']}-{p['op']}-{p['outcome']}" for p in PINS])
def test_every_op_writes_its_pinned_record(pin):
    built = _pin_build(pin)
    st = built.statement
    assert st.kind == LS.outcome_kind(pin["outcome"])
    body = st.body(list(built.proof))
    assert body == pin["body"]
    op = E.LeanOp(st, dict(built.others), {k: tuple(v) for k, v in built.refutes}, built.witness,
                  built.uniqueness_proof)
    extra, names = E.lean_op_theorems(op)
    assert (extra, list(names)) == (pin["extra"], pin["names"])
    marks = _marks(built)
    assert marks.rule == pin["rule"]
    assert [body[a:b] for a, b in marks.spans] == pin["spans"]


@pytest.mark.parametrize("pin", [p for p in PINS if p["op"] not in P.VERDICTS], ids=lambda p: p["op"])
def test_every_value_statement_types_its_hole_as_its_op_declares(pin):
    """The admission's uniqueness theorem `u` binds `v1` with the op's hole type; a statement typed otherwise fails
    there (15.9 rook before W-15: an ℕ hole in a ℤ sum)."""
    assert list(_pin_build(pin).statement.hole_types) == LL._hole_types(LL.LEAN_OPS[pin["op"]].hole_type)


def test_the_pins_cover_every_op_and_outcome_the_lanes_use():
    got = {(p["op"], p["outcome"]) for p in PINS}
    ops = {n for n, o in LL.LEAN_OPS.items() if o.build.__module__ == C.__name__} | set(VERDICTS_HERE)
    assert {op for op, _ in got} == ops
    for op in VERDICTS_HERE:
        assert {o for o2, o in got if o2 == op} == set(P.VERDICTS[op].outcomes), op


VERDICTS_HERE = [n for n in VERDICT_OPS if n in P.VERDICTS]


def test_every_pin_body_is_the_template_body_except_the_named_fixes():
    for p in PINS:
        fixed = p["op"] in F8 | SMALLER or (p["op"], p["outcome"]) in F11
        assert (p["body"] == p["template_body"]) == (not fixed), (p["op"], p["outcome"], p["seed"])
    assert {p["op"] for p in PINS if p["body"] != p["template_body"]} == F8 | SMALLER | {op for op, _ in F11}


def test_f11_the_opposite_colour_statement_writes_ne():
    pin = next(p for p in PINS if (p["op"], p["outcome"]) in F11)
    sig = pin["body"].split("\n")[1]
    assert "≠" in sig and "¬" not in sig and "¬" in pin["template_body"].split("\n")[1]


def test_verdict_ops_are_registered_exactly_when_ops_lean_routes_them():
    routed = "verdict" in LL.LEAN_OP_KINDS
    for name in VERDICT_OPS:
        assert name in P.VERDICTS
        assert (name in LL.LEAN_OPS) == routed, name
    for name, op in LL.LEAN_OPS.items():
        if op.build.__module__ == C.__name__ and name not in VERDICT_OPS:
            assert op.kind == "value", name


# ---------------------------------------------------------------- refusals

def _refused(code, op, question, refs, outcome=None, value=None):
    with pytest.raises(LL.LeanOpError) as exc:
        _build(op, question, refs, outcome, value)
    assert exc.value.code == code, exc.value


@pytest.mark.parametrize("pin", [p for p in PINS if p["op"] in P.VERDICTS], ids=lambda p: f"{p['op']}-{p['outcome']}")
def test_a_verdict_op_refuses_every_other_outcome(pin):
    for other in P.VERDICTS[pin["op"]].outcomes:
        if other == pin["outcome"]:
            continue
        value = ["7"] if other == LS.VALUE_OUTCOME else []
        _refused("verdict_disagrees", pin["op"], pin["question"], pin["refs"], other, value)
    _refused("verdict_outcome", pin["op"], pin["question"], pin["refs"], "neither", [])


def test_a_label_outcome_with_a_hole_is_refused():
    _refused("op_typing", "checker_color", "Compare the colors of (1,2) and (3,4).", ["n1", "n2", "n3", "n4"],
             "same color", ["1"])


@pytest.mark.parametrize("op,question,refs,outcome,value", [
    ("compositions_parts_123", "How many compositions of 5 use only the parts 1, 2, and 4?", ["n1", "n2", "n3", "n4"],
     None, 13),
    ("parity_reachability", "A token starts at 99 and changes by ±3 each move. Can it land on 0?", ["n1", "n2", "n3"],
     "reachable", None),
    ("dyck_word_count", "How many Dyck paths have 6 up-steps and 5 down-steps?", ["n1", "n2"], None, 132),
    ("inverse_power_coefficient", "What is the coefficient of $x^{6}$ in $(2-x)^{-4}$?", ["n1", "n2", "n3"], None, 84),
    ("inverse_power_coefficient", "What is the coefficient of $x^{6}$ in $(1-x)^{4}$?", ["n1", "n2", "n3"], None, 84),
    ("pairing_count", "Count the ways to split 7 labelled points into unordered pairs.", ["n1"], None, 0),
    ("lattice_paths_between", "Count the paths from (3,0) to (1,2) that move only right or up.",
     ["n1", "n2", "n3", "n4"], None, 1),
    ("rook_placements_off_diagonal", "count the bijections on 3 elements avoiding 4 prescribed diagonal positions.",
     ["n1", "n2"], None, 0),
    ("objects_forcing_load", "With 3 boxes, how many objects force some box to hold at least 0?", ["n1", "n2"],
     None, 1),
    ("checker_color", "Compare the colors of (-1,2) and (3,4).", ["n1", "n2", "n3", "n4"], "opposite color", None),
    ("domino_region_tiling", "Take the squares (x, y) with 0 ≤ x ≤ 1 and 0 ≤ y ≤ 3, and delete (2, 1) and (0, 3).",
     ["n1", "n2", "n3", "n4", "n5", "n6", "n7", "n8"], "not possible", None),
    ("domino_region_tiling", "Take the squares (x, y) with 0 ≤ x ≤ 1 and 0 ≤ y ≤ 3, and delete (0, 3) and (0, 3).",
     ["n1", "n2", "n3", "n4", "n5", "n6", "n7", "n8"], "not possible", None),
])
def test_an_instance_the_statement_does_not_describe_is_refused(op, question, refs, outcome, value):
    _refused("op_arg_type", op, question, refs, outcome, value)


def test_a_regular_graph_with_degree_at_least_n_is_undecided():
    # d ≥ n: no such graph, but the infeasible proof is the parity of n·d alone, so no outcome is written
    for q in ("Can a simple graph have 4 vertices each of degree 4? If so, how many edges?",
              "Can a simple graph have 5 vertices each of degree 6? If so, how many edges?"):
        _refused("verdict_undecided", "regular_graph_or_infeasible", q, ["n1", "n2"], "infeasible", None)


def test_a_region_with_equal_colours_and_no_tiling_is_undecided():
    # 1×4 strip less two squares of opposite colour that cut it into odd pieces: no tiling, equal colour counts
    q = "Take the squares (x, y) with 0 ≤ x ≤ 0 and 0 ≤ y ≤ 5, and delete (0, 1) and (0, 4)."
    assert not C.tileable(frozenset({(0, 0), (0, 2), (0, 3), (0, 5)}))
    _refused("verdict_undecided", "domino_region_tiling", q, [f"n{k}" for k in range(1, 9)], "not possible", None)


# ---------------------------------------------------------------- decisions against oracles

def _decided(op, question, refs):
    """The one outcome the op accepts for this question."""
    ok = []
    for outcome in P.VERDICTS[op].outcomes:
        value = ["0"] if outcome == LS.VALUE_OUTCOME else []
        try:
            _build(op, question, refs, outcome, value)
        except LL.LeanOpError as exc:
            assert exc.code == "verdict_disagrees", exc
            continue
        ok.append(outcome)
    assert len(ok) == 1, (question, ok)
    return ok[0]


def test_parity_reachability_agrees_with_a_breadth_first_search():
    rng = random.Random(15)
    seen = set()
    for _ in range(300):
        a, b = rng.randint(-40, 400), rng.randint(-40, 400)
        reach, frontier = {a}, [a]
        while frontier:  # ±2 moves inside a window that holds every shortest path
            x = frontier.pop()
            for y in (x - 2, x + 2):
                if -60 <= y <= 420 and y not in reach:
                    reach.add(y)
                    frontier.append(y)
        want = "reachable" if b in reach else "not reachable"
        seen.add(want)
        q = f"A token starts at {a} and changes by ±2 each move. Can it land on {b}?"
        assert _decided("parity_reachability", q, ["n1", "n2", "n3"]) == want, (a, b)
    assert seen == {"reachable", "not reachable"}


def test_checker_color_agrees_with_the_board_colouring():
    rng = random.Random(16)
    colour = {(0, 0): "dark", (1, 1): "dark", (0, 1): "light", (1, 0): "light"}
    for _ in range(300):
        x1, y1, x2, y2 = (rng.randint(0, 30) for _ in range(4))
        same = colour[(x1 % 2, y1 % 2)] == colour[(x2 % 2, y2 % 2)]
        q = f"A checker at ({x1},{y1}) moves to ({x2},{y2}). Is the destination the same color or the opposite color?"
        got = _decided("checker_color", q, ["n1", "n2", "n3", "n4"])
        assert got == ("same color" if same else "opposite color"), (x1, y1, x2, y2)


def test_regular_graph_feasibility_agrees_with_erdos_gallai():
    seen = set()
    for n in range(1, 13):
        for d in range(0, n):
            want = LS.VALUE_OUTCOME if nx.is_valid_degree_sequence_erdos_gallai([d] * n) else "infeasible"
            seen.add(want)
            q = f"Can a simple graph have {n} vertices each of degree {d}? If so, how many edges?"
            assert _decided("regular_graph_or_infeasible", q, ["n1", "n2"]) == want, (n, d)
    assert seen == {LS.VALUE_OUTCOME, "infeasible"}


def test_the_circulant_witness_is_d_regular():
    """The graph every regular-graph proof names (`fromRel` of the relation `_regular` prints) has degree d."""
    for n in range(2, 25):
        for d in range(0, n):
            if n * d % 2:
                continue
            rel = {(i, j) for i in range(n) for j in range(n)
                   if 2 * ((j + n - i) % n) <= d or (d % 2 == 1 and i < n // 2 and j == i + n // 2)}
            adj = {(i, j) for i, j in rel | {(j, i) for i, j in rel} if i != j}  # fromRel: symmetric, irreflexive
            assert all(sum(1 for j in range(n) if (i, j) in adj) == d for i in range(n)), (n, d)


def _grid_tileable(cells: set) -> bool:
    g = nx.Graph()
    g.add_nodes_from(cells)
    g.add_edges_from((c, (c[0] + dx, c[1] + dy)) for c in cells for dx, dy in ((1, 0), (0, 1))
                     if (c[0] + dx, c[1] + dy) in cells)
    if not cells:
        return True
    top = {c for c in cells if (c[0] + c[1]) % 2 == 0}
    if 2 * len(top) != len(cells):
        return False
    m = nx.bipartite.maximum_matching(g, top_nodes=top)
    return len(m) == len(cells)


def test_tileable_agrees_with_a_bipartite_perfect_matching():
    rng = random.Random(19)
    seen = set()
    for _ in range(400):
        w, h = rng.randint(1, 5), rng.randint(1, 6)
        box = [(x, y) for x in range(w) for y in range(h)]
        cut = set(rng.sample(box, min(len(box), rng.choice((2, 2, 3, 4)))))
        cells = set(box) - cut
        want = _grid_tileable(cells)
        seen.add(want)
        assert C.tileable(frozenset(cells)) == want, (w, h, sorted(cut))
    assert seen == {True, False}


def test_domino_region_tiling_decides_by_the_tiling_search():
    seen = set()
    for x1 in range(1, 5):
        for y1 in range(1, 6):
            box = [(x, y) for x in range(x1 + 1) for y in range(y1 + 1)]
            for (a1, b1), (a2, b2) in ((box[0], box[-1]), (box[1], box[-2]), (box[0], box[1])):
                cells = set(box) - {(a1, b1), (a2, b2)}
                tile = _grid_tileable(cells)
                top = sum(1 for x, y in cells if (x + y) % 2 == 0)
                if not tile and 2 * top == len(cells):
                    continue  # undecided: tested apart
                want = "possible" if tile else "not possible"
                seen.add(want)
                q = (f"Take the squares (x, y) with 0 ≤ x ≤ {x1} and 0 ≤ y ≤ {y1}, and delete ({a1}, {b1}) and "
                     f"({a2}, {b2}).")
                assert _decided("domino_region_tiling", q, [f"n{k}" for k in range(1, 9)]) == want, q
    assert seen == {"possible", "not possible"}


def test_lattice_paths_between_counts_the_steps_between_the_corners():
    # every admitted draw starts at (0,0); a start elsewhere must still give x₁ − x₀ right and y₁ − y₀ up steps
    built = _build("lattice_paths_between", "Count the paths from (1,1) to (4,2) that move only right or up.",
                   ["n1", "n2", "n3", "n4"], value=4)
    sig = built.statement.signature
    assert "Fin (3 + 1)" in sig and sig.endswith(").card = 3)).card = 4 := by"), sig


# ---------------------------------------------------------------- W-15: 15.9 counts the placements, 15.19 fits 512

def _generator_draws(stage, seeds=range(1, 401)):
    import olympiad_data.generators  # noqa: F401  registers every generator
    from olympiad_data.generators.registry import GeneratorRegistry

    out = []
    for name in GeneratorRegistry.for_stage(stage, instantiate=False):
        gen = GeneratorRegistry.get(name)
        out += [gen.generate(difficulty=1.0, _rng=random.Random(seed)) for seed in seeds]
    return out


def test_the_rook_statement_counts_the_permutations_the_question_asks_for():
    """Every admissible rook draw: the statement's n and f, read back from its text, give by brute force over the
    permutations the generator's answer (the inclusion-exclusion sum), so the statement counts the placements."""
    draws = [p for p in _generator_draws("15.9") if p.problem_type == "rook_forbidden_diagonal"]
    pat = re.compile(r"Equiv\.Perm \(Fin (\d+)\) => ∀ i : Fin (\d+), i\.val < (\d+) → σ i ≠ i\)\)\.card = (\d+) :=")
    seen = set()
    for p in draws:
        q = p.question_template
        refs = ["n1", "n4"] if "on an" in q else ["n1", "n2"]
        answer = int(p.answer.replace(",", ""))
        sig = _build("rook_placements_off_diagonal", q, refs, value=answer).statement.signature
        m = pat.search(sig)
        assert m and m.group(1) == m.group(2) and int(m.group(4)) == answer, sig
        n, f = int(m.group(1)), int(m.group(3))
        count = sum(all(s[i] != i for i in range(f)) for s in itertools.permutations(range(n)))
        assert count == answer, (q, n, f, count)
        seen.add((n, f))
    assert {n for n, _ in seen} == set(range(1, C.ROOK_MAX_N + 1)), seen


def test_the_rook_op_refuses_a_board_past_its_measured_kernel_budget():
    _refused("op_arg_type", "rook_placements_off_diagonal", "count the bijections on 8 elements avoiding 3 prescribed "
             "diagonal positions.", ["n1", "n2"], None, 14832)


def test_the_witness_scan_is_the_generators_scan():
    from olympiad_data.generators.beside_siblings.combinatorics_15 import canonical_tiling

    rng = random.Random(1519)
    for _ in range(500):
        a, b = rng.randint(0, 5), rng.randint(0, 5)
        cells = {(x, y) for x in range(a + 1) for y in range(b + 1)}
        cells -= set(rng.sample(sorted(cells), min(len(cells), rng.choice((0, 1, 2, 3)))))
        want = canonical_tiling(cells)
        got = C.canonical_scan(frozenset(cells))
        assert got == (None if want is None else [(c, d == "right") for c, d in want]), sorted(cells)


def _region_of(signature):
    m = re.search(r"\(Finset\.Icc (\d+) (\d+) ×ˢ Finset\.Icc (\d+) (\d+)\) \\ \{\((\d+), (\d+)\), \((\d+), (\d+)\)\}",
                  signature)
    x0, x1, y0, y1, a1, b1, a2, b2 = (int(g) for g in m.groups())
    return {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)} - {(a1, b1), (a2, b2)}


def test_every_possible_witness_is_a_disjoint_cover_of_its_region():
    """The `possible` proof lists the dominoes; read back, they cover the stated region once (the kernel's
    `decide` checks the same, this checks the op's text without the 3070)."""
    n = 0
    for p in _generator_draws("15.19"):
        if p.answer != "possible":
            continue
        q = p.question_template
        refs = ["n5", "n6", "n7", "n8", "n1", "n2", "n3", "n4"] if "from the board" in q else [f"n{k}" for k in range(1, 9)]
        built = _build("domino_region_tiling", q, refs, "possible", [])
        proof = "\n".join(built.proof)
        cover = []
        for x, y, right in re.findall(r"\(\((\d+), (\d+)\), (true|false)\)", proof):
            x, y = int(x), int(y)
            cover += [(x, y), (x + 1, y) if right == "true" else (x, y + 1)]
        assert len(cover) == len(set(cover)) and set(cover) == _region_of(built.statement.signature), q
        n += 1
    assert n > 150


def test_every_domino_record_fits_the_512_token_budget():
    """Both outcomes' records of seeds 1-400, in the trained form with the SmolLM2 tokenizer, are at most 512 tokens
    (before W-15: 531-534 and 1,022-1,027 at every board size)."""
    from olympiad_data.tool_records import trained_form as TF

    tok, fmt = TF.trained_tokenizer()
    longest = {}
    for p in _generator_draws("15.19"):
        q = p.question_template
        refs = ["n5", "n6", "n7", "n8", "n1", "n2", "n3", "n4"] if "from the board" in q else [f"n{k}" for k in range(1, 9)]
        built = _build("domino_region_tiling", q, refs, p.answer, [])
        text = fmt.render_tool(q, "lean", built.statement.body(list(built.proof)), "", answer_spans=[]).text
        longest[p.answer] = max(longest.get(p.answer, 0), len(tok(text, add_special_tokens=True)["input_ids"]))
    assert set(longest) == {"possible", "not possible"} and max(longest.values()) <= 512, longest
