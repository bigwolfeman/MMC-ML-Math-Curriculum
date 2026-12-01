"""Lean ops of band 15 (Spec 03 T-608, W-VD): the counting, double-counting, pigeonhole, invariant and graph lanes.

Every op reads its numbers from the question (`nN` references) and writes the statement the template lane wrote,
byte for byte on every admitted draw of seeds 1-400, except the named fixes:

- lean-recipes.md §4 F-8: four statements were the solver's closed form, which `decide` checks as arithmetic and
  not as the count the question asks. They now state the count over the objects and prove it through Mathlib:
  15.13 Dyck words (`DyckWord.card_dyckWord_semilength_eq_catalan`), 15.14 the coefficient of the series `f`
  with `f * (1 - X) ^ m = 1` (`PowerSeries.mk_add_choose_mul_one_sub_pow_eq_one`), 15.8 pairings as the
  permutations of cycle type 2^(n/2) (`Equiv.Perm.card_of_cycleType`), 15.18 sets of pairwise disjoint pairs
  (`Finset.card_biUnion`; this
  also removes F-10's `fun (v2 : ℕ) h1` line). A pair is an ordered (a, b) with a < b: the witness is then decided
  in under a second, where `decide` over `Finset (Finset (Fin 20))` did not finish in 120 s on the 3070.
  15.9 `rook_forbidden_diagonal` (W-15, maintainer 2026-10-05) counts the placements: the permutations of `Fin n` that
  avoid the first k diagonal cells, by `decide +kernel` over `Equiv.Perm (Fin n)`. Its kernel time is 6.7-19.6 s
  at n = 7 on the 3070 (3.7 s or less for n ≤ 6), over the 10 s of L52: the lane declares its own budget
  (`kernel-budget:`), and the kernel-verdict cache (`lean_batch.VerdictCache`) checks each of the 28 distinct
  statements once. One F-8 lane keeps the closed form, 15.8 `tree_colorings`: its question is about any tree, a
  statement over every tree needs a leaf-removal induction that Mathlib does not state, and a statement over one
  tree (a path) states less than the question.
- F-11: 15.5 `checker_jump_color` writes `≠`, not `¬ a = b`.

The verdict ops (15.5, 15.16, 15.19) DECIDE the outcome from the question's numbers and refuse a guess that names
another one (`lean_proof.check_decided`); they register only when `ops/lean.py` routes verdict ops (W-LA's
patch), as `lean_proof.py`'s do. Value ops leave the value to the guess and the kernel (`t` and `u`).
"""
from __future__ import annotations

from functools import lru_cache

from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops.lean import (
    BINDER,
    NO_BINDERS,
    REL,
    Binders,
    LeanBuilt,
    LeanOpError,
    Lit,
    Statement,
    Term,
    _h,
    _Hole,
    _lean_op,
    _statement,
    recipe,
    verdict,
)
from olympiad_data.tool_records.ops.lean_proof import (
    build_verdict,
    check_decided,
    refuse_holes,
    signed_ints,
    signed_terms,
    verdict_op,
)


def _eq(lhs: str, value, binders: Binders = NO_BINDERS, hole_type: str = "ℕ") -> Statement:
    """`theorem t <binders> : <lhs> = ?1` (pinning form 1)."""
    return _statement("value", "eq", binders, (lhs, " = ", _h(1)), [value], hole_type)


def _extremum(head: str, s: str, value) -> Statement:
    """`theorem t : IsLeast <s> ?1` / `IsGreatest` (pinning form 2)."""
    return _statement("value", head, NO_BINDERS, (f"{head} {s} ", _Hole(1, True)), [value], "ℕ")


def _graph(n: str) -> Binders:
    """`(G : SimpleGraph (Fin n)) [DecidableRel G.Adj]`."""
    return NO_BINDERS.data("G", f"SimpleGraph (Fin {n})").inst("DecidableRel G.Adj")


def _regular(n: str, d: str) -> str:
    """The circulant graph on Fin n in which every vertex has degree d (d < n, n·d even), the template's witness."""
    return (f"SimpleGraph.fromRel (fun i j : Fin {n} => 2 * ((j.val + {n} - i.val) % {n}) ≤ {d} ∨ "
            f"({d} % 2 = 1 ∧ i.val < {n} / 2 ∧ j.val = i.val + {n} / 2))")


def _nonneg(op: str, values: list) -> None:
    if any(v < 0 for v in values):
        raise LeanOpError("op_arg_type", f"{op}: a count over {values} needs numbers ≥ 0")


def _pin(op: str, got: list, want: list, what: str) -> None:
    """Refuse a draw whose question writes another constant than the statement assumes."""
    if got != want:
        raise LeanOpError("op_arg_type", f"{op}: the statement assumes {what} {want}; the question writes {got}")


# ---------------------------------------------------------------- 15.1 complements

@_lean_op("count_not_divisible", ("n", "n", "n"), "int", "ℕ",
          "the integers of an interval that a modulus does not divide, by `decide` (question words: integers from a "
          "to b, not divisible by, avoid divisibility); refs: low end, high end, modulus")
def _count_not_divisible(args, value):
    lo, hi, d = signed_terms(args)
    return LeanBuilt(_eq(f"((Finset.Icc {lo} {hi}).filter (fun n : ℕ => ¬ {d} ∣ n)).card", value), ("decide +kernel",))


@_lean_op("count_perms_with_fixed_point", ("n",), "int", "ℕ",
          "the permutations with a fixed point are the complement of the derangements "
          "(`card_derangements_eq_numDerangements`) (question words: at least one hat to its owner, fix at least one, "
          "have a fixed point)")
def _count_perms_with_fixed_point(args, value):
    (n,) = signed_terms(args)
    fin, perm = f"Fin {n}", f"Equiv.Perm (Fin {n})"
    st = _eq(f"(Finset.univ.filter (fun σ : {perm} => ∃ i : {fin}, σ i = i)).card", value)
    proof = (f"have h1 : Finset.univ.filter (fun σ : {perm} => ∃ i : {fin}, σ i = i) = Finset.univ \\ "
             f"(derangements ({fin})).toFinset := by",
             "  ext σ",
             "  simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_sdiff, Set.mem_toFinset, "
             "derangements, Set.mem_setOf_eq, not_forall, not_not]",
             "rw [h1, Finset.card_sdiff_of_subset (Finset.subset_univ _), Set.toFinset_card, "
             "card_derangements_eq_numDerangements, Finset.card_univ, Fintype.card_perm, Fintype.card_fin]",
             "decide +kernel")
    return LeanBuilt(st, proof)


@_lean_op("count_perms_apart", ("n",), "int", "ℕ",
          "the line-ups of n people where people 0 and 1 stand in positions that are not adjacent, by `decide` "
          "(question words: Alice and Bob not adjacent, separated, keep two named people non-adjacent)")
def _count_perms_apart(args, value):
    (n,) = signed_terms(args)
    return LeanBuilt(_eq(f"(Finset.univ.filter (fun σ : Equiv.Perm (Fin {n}) => ¬ ((σ 0).val + 1 = (σ 1).val ∨ "
                         f"(σ 1).val + 1 = (σ 0).val))).card", value), ("decide +kernel",))


# ---------------------------------------------------------------- 15.2, 15.17, 15.20: double counting in graphs

@_lean_op("regular_graph_edges", ("n", "n"), "int", "ℕ",
          "a d-regular graph on n vertices has n·d/2 edges: the degree sum is twice the edge count (handshake); `u` "
          "takes the circulant d-regular graph (question words: every vertex has degree d, d-regular, how many "
          "edges); refs: vertices, degree")
def _regular_graph_edges(args, value):
    n, d = signed_terms(args)
    binders = _graph(n).hyp(Term(f"∀ i : Fin {n}, G.degree i = {d}", BINDER))
    u = (f"  intro v1 h\n  have h1 : ∀ i : Fin {n}, ({_regular(n, d)}).degree i = {d} := by decide +kernel\n"
         f"  exact (h _ h1).symm.trans (t _ h1)")
    return LeanBuilt(_eq("G.edgeFinset.card", value, binders), tuple(recipe("handshake", hyps=1)), uniqueness_proof=u)


@_lean_op("regular_graph_vertices", ("n", "n"), "int", "ℕ",
          "a d-regular graph with e edges has 2e/d vertices (handshake); `u` takes the circulant graph on the "
          "answer's vertex count (question words: every vertex has degree d, e edges, how many vertices); refs: "
          "degree, edges")
def _regular_graph_vertices(args, value):
    d, e = signed_terms(args)
    binders = (NO_BINDERS.data("n", "ℕ").data("G", "SimpleGraph (Fin n)").inst("DecidableRel G.Adj")
               .hyp(Term(f"∀ i : Fin n, G.degree i = {d}", BINDER)).hyp(Term(f"G.edgeFinset.card = {e}", REL)))
    g = f"({_regular('?1', d)})"
    u = (f"  intro v1 h\n  have h1 : ∀ i : Fin ?1, {g}.degree i = {d} := by decide +kernel\n"
         f"  have h2 := {g}.sum_degrees_eq_twice_card_edges\n"
         f"  simp only [h1, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h2\n"
         f"  exact (h _ _ h1 (by omega)).symm")
    return LeanBuilt(_eq("n", value, binders), tuple(recipe("handshake", hyps=2)), uniqueness_proof=u)


@_lean_op("regular_graph_degree", ("n", "n"), "int", "ℕ",
          "a regular graph with n vertices and e edges has degree 2e/n (handshake); `u` takes the circulant graph "
          "of the answer's degree (question words: same degree, regular, find the degree); refs: vertices, edges")
def _regular_graph_degree(args, value):
    n, e = signed_terms(args)
    binders = (_graph(n).data("n", "ℕ").hyp(Term(f"∀ i : Fin {n}, G.degree i = n", BINDER))
               .hyp(Term(f"G.edgeFinset.card = {e}", REL)))
    g = f"({_regular(n, '?1')})"
    u = (f"  intro v1 h\n  have h1 : ∀ i : Fin {n}, {g}.degree i = ?1 := by decide +kernel\n"
         f"  have h2 := {g}.sum_degrees_eq_twice_card_edges\n"
         f"  simp only [h1, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h2\n"
         f"  exact (h _ _ h1 (by omega)).symm")
    return LeanBuilt(_eq("n", value, binders), tuple(recipe("handshake", hyps=2)), uniqueness_proof=u)


_TREE_U = ("  intro v1 h\n  classical\n"
           "  exact SimpleGraph.connected_top.exists_isTree_le.elim fun T h1 => (h T h1.2).symm.trans (t T h1.2)")


@_lean_op("tree_degree_sum", ("n",), "int", "ℕ",
          "a tree on n vertices has n − 1 edges, so its degree sum is 2(n − 1) (`IsTree.card_edgeFinset`, "
          "handshake); `u` takes a spanning tree of the complete graph (question words: tree, connected acyclic, "
          "degree sum, total degree)")
def _tree_degree_sum(args, value):
    (n,) = signed_terms(args)
    binders = _graph(n).hyp(Term("G.IsTree", REL))
    st = _eq(f"∑ i : Fin {n}, G.degree i", value, binders)
    return LeanBuilt(st, tuple(recipe("tree_degree_sum", tree=1)), uniqueness_proof=_TREE_U)


@_lean_op("tree_edge_count", ("n",), "int", "ℕ",
          "a tree on n vertices has n − 1 edges (`IsTree.card_edgeFinset`); `u` takes a spanning tree of the complete "
          "graph (question words: tree, connected acyclic, how many edges)")
def _tree_edge_count(args, value):
    (n,) = signed_terms(args)
    binders = _graph(n).hyp(Term("G.IsTree", REL))
    return LeanBuilt(_eq("G.edgeFinset.card", value, binders), tuple(recipe("tree_edges", tree=1)),
                     uniqueness_proof=_TREE_U)


@_lean_op("committee_people", ("n", "n", "n"), "int", "ℕ",
          "count the memberships two ways: c committees of s members, each person on r of them, give c·s = r·n "
          "(fiberwise card sums); `u` takes the membership relation of a cyclic assignment (question words: "
          "committees, each person serves on, counting memberships two ways); refs: committees, size, per person")
def _committee_people(args, value):
    c, s, r = signed_terms(args)
    pair = f"Fin {c} × Fin n"
    binders = (NO_BINDERS.data("n", "ℕ").data("M", f"Finset ({pair})")
               .hyp(Term(f"∀ i : Fin {c}, (M.filter (fun e : {pair} => e.1 = i)).card = {s}", BINDER))
               .hyp(Term(f"∀ j : Fin n, (M.filter (fun e : {pair} => e.2 = j)).card = {r}", BINDER)))
    proof = ("have h3 := Finset.card_eq_sum_card_fiberwise (f := Prod.fst) (s := M) (t := Finset.univ) (by simp)",
             "have h4 := Finset.card_eq_sum_card_fiberwise (f := Prod.snd) (s := M) (t := Finset.univ) (by simp)",
             "simp only [h1, h2, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h3 h4",
             "omega")
    u = (f"  intro v1 h\n  exact (h ?1 (Finset.univ.filter (fun e : Fin {c} × Fin ?1 => (e.2.val + ?1 - e.1.val * {s} "
         f"% ?1) % ?1 < {s})) (by decide +kernel) (by decide +kernel)).symm")
    return LeanBuilt(_eq("n", value, binders), proof, uniqueness_proof=u)


# ---------------------------------------------------------------- 15.3 bijections

@_lean_op("subsets_containing_one", ("n",), "int", "ℕ",
          "the subsets of {1, …, n} that contain 1, by `decide` (question words: subsets that contain a marked "
          "element, element 1)")
def _subsets_containing_one(args, value):
    (n,) = signed_terms(args)
    return LeanBuilt(_eq(f"((Finset.Icc 1 {n}).powerset.filter (fun s : Finset ℕ => 1 ∈ s)).card", value),
                     ("decide +kernel",))


def _lattice(r: str, u: str, value) -> LeanBuilt:
    st = _eq(f"(Finset.univ.filter (fun f : Fin ({r} + {u}) → Bool => (Finset.univ.filter (fun i : Fin ({r} + {u}) "
             f"=> f i = true)).card = {r})).card", value)
    return LeanBuilt(st, ("decide +kernel",))


@_lean_op("lattice_paths", ("n", "n"), "int", "ℕ",
          "a monotone path with r right and u up steps is the set of positions of its right steps among r + u, by "
          "`decide` (question words: R/U paths, right and up steps); refs: right steps, up steps")
def _lattice_paths(args, value):
    r, u = signed_ints("lattice_paths", args)
    _nonneg("lattice_paths", [r, u])
    return _lattice(str(r), str(u), value)


@_lean_op("lattice_paths_between", ("n", "n", "n", "n"), "int", "ℕ",
          "the same count between two lattice points: x₁ − x₀ right steps and y₁ − y₀ up steps (question words: paths "
          "from (a,b) to (c,d) that move only right or up); refs: x₀, y₀, x₁, y₁")
def _lattice_paths_between(args, value):
    x0, y0, x1, y1 = signed_ints("lattice_paths_between", args)
    _nonneg("lattice_paths_between", [x1 - x0, y1 - y0])
    return _lattice(str(x1 - x0), str(y1 - y0), value)


@_lean_op("partitions_at_most_parts", ("n", "n"), "int", "ℕ",
          "a partition of n into at most k parts is a nonincreasing map Fin k → {0, …, n} that sums to n, by "
          "`decide` (question words: partitions of n with at most k parts, Ferrers conjugation); refs: n, k")
def _partitions_at_most_parts(args, value):
    n, k = signed_terms(args)
    return LeanBuilt(_eq(f"(Finset.univ.filter (fun f : Fin {k} → Fin ({n} + 1) => Antitone f ∧ ∑ i : Fin {k}, "
                         f"(f i).val = {n})).card", value), ("decide +kernel",))


# ---------------------------------------------------------------- 15.4 recurrences

def _cut_sets(n: str, steps: int, value) -> LeanBuilt:
    """A tiling or a composition of n is the set of its cut points: 0 and n are in it, and from each cut point
    below n the next one is 1..steps further on."""
    nxt = " ∨ ".join(f"n + {k} ∈ s" for k in range(1, steps + 1))
    st = _eq(f"((Finset.Icc 0 {n}).powerset.filter (fun s : Finset ℕ => 0 ∈ s ∧ {n} ∈ s ∧ ∀ n ∈ s, n < {n} → "
             f"{nxt})).card", value)
    return LeanBuilt(st, ("decide +kernel",))


@_lean_op("monomer_domino_tilings", ("n",), "int", "ℕ",
          "a tiling of a 1×n strip by squares and dominoes is its set of cut points, steps 1 or 2, by `decide` "
          "(question words: monomer-domino tilings, 1×n board, squares and dominoes)")
def _monomer_domino_tilings(args, value):
    (n,) = signed_terms(args)
    return _cut_sets(n, 2, value)


@_lean_op("compositions_parts_123", ("n", "n", "n", "n"), "int", "ℕ",
          "a composition of n into parts 1, 2, 3 is its set of partial sums, steps 1 to 3, by `decide` (question "
          "words: compositions, ordered parts equal to 1, 2, or 3); refs: n and the three parts, which must be 1, 2, 3")
def _compositions_parts_123(args, value):
    n, a, b, c = signed_ints("compositions_parts_123", args)
    _pin("compositions_parts_123", [a, b, c], [1, 2, 3], "the parts")
    return _cut_sets(str(n), 3, value)


@_lean_op("two_coin_solutions", ("n", "n"), "int", "ℕ",
          "the solutions of a + c·b = n in ℕ are the image of b ∈ range ⌊n/c⌋ + 1 (`Set.ncard_coe_finset`, "
          "`card_image_of_injective`) (question words: nonnegative solutions of a + 2b = n, coefficient of x^n in "
          "1/((1−x)(1−x²))); refs: c, n")
def _two_coin_solutions(args, value):
    c, n = signed_terms(args)
    st = _eq(f"{{(a, b) : ℕ × ℕ | a + {c} * b = {n}}}.ncard", value)
    v = st.holes[0]
    proof = (f"have h1 : {{(a, b) : ℕ × ℕ | a + {c} * b = {n}}} = (Finset.range {v}).image "
             f"(fun b : ℕ => ({n} - {c} * b, b)) := by",
             "  ext ⟨a, b⟩",
             "  simp only [Set.mem_setOf_eq, Finset.coe_image, Finset.coe_range, Set.mem_image, Set.mem_Iio, "
             "Prod.mk.injEq]",
             "  constructor",
             "  · intro h2",
             "    exact ⟨b, by omega, by omega, rfl⟩",
             "  · rintro ⟨m, h3, rfl, rfl⟩",
             "    omega",
             "rw [h1, Set.ncard_coe_finset, Finset.card_image_of_injective _ (fun (m k : ℕ) h4 => by simpa using "
             "congrArg Prod.snd h4)]",
             "exact Finset.card_range _")
    return LeanBuilt(st, proof)


# ---------------------------------------------------------------- 15.5 invariants (verdicts)

_REACH, _UNREACH = "reachable", "not reachable"
_SAME, _OPPOSITE = "same color", "opposite color"


def _reach(a: str, b: str) -> str:
    return f"Relation.ReflTransGen (fun n m : ℤ => m = n + 2 ∨ m = n - 2) {a} {b}"


@verdict_op("parity_reachability", ("n", "n", "n"), (_REACH, _UNREACH),
            "moves of ±2 keep the residue mod 2: the target is reachable exactly when target − start is even "
            "(`Int.induction_on` builds the path; an induction on `ReflTransGen` keeps the residue) (question words: "
            "moves of ±2, reach, land on); refs: start, step (2), target")
def _parity_reachability(args, outcome, value):
    op = "parity_reachability"
    refuse_holes(op, value)
    start, step, target = signed_ints(op, args)
    _pin(op, [abs(step)], [2], "the step ±")
    check_decided(op, outcome, _REACH if (target - start) % 2 == 0 else _UNREACH, (_REACH, _UNREACH),
                  f"target − start = {target - start}")
    a, b = (Term(str(x), REL).arg() if x < 0 else str(x) for x in (start, target))
    prop = Term(_reach(a, b), REL)
    statements = {_REACH: verdict(prop, True), _UNREACH: verdict(prop, False)}
    proofs = {_REACH: (f"have h1 : ∀ k : ℤ, {_reach(a, f'({a} + 2 * k)')} := by",
                       "  intro k",
                       "  refine Int.induction_on k ?_ ?_ ?_",
                       "  · rw [mul_zero, add_zero]",
                       "  · intro i ih",
                       "    exact ih.tail (Or.inl (by ring))",
                       "  · intro i ih",
                       "    exact ih.tail (Or.inr (by ring))",
                       f"simpa using h1 {LS.paren(str((target - start) // 2))}"),
              _UNREACH: ("intro h1",
                         f"have h2 : ∀ k : ℤ, {_reach(a, 'k')} → k % 2 = {start % 2} := by",
                         "  intro k h3",
                         "  induction h3 with",
                         "  | refl => decide +kernel",
                         "  | tail _ h4 ih => rcases h4 with rfl | rfl <;> omega",
                         f"have h5 := h2 {b} h1",
                         "omega")}
    return build_verdict(op, outcome, statements, proofs, None)


@verdict_op("checker_color", ("n", "n", "n", "n"), (_SAME, _OPPOSITE),
            "two squares of a checkerboard have the same color exactly when their coordinate sums have the same "
            "parity, by `decide`; the negative statement writes `≠` (lean-recipes.md F-11) (question words: "
            "checkerboard, same or opposite color, coordinate-sum parity); refs: x₁, y₁, x₂, y₂")
def _checker_color(args, outcome, value):
    op = "checker_color"
    refuse_holes(op, value)
    x1, y1, x2, y2 = signed_ints(op, args)
    _nonneg(op, [x1, y1, x2, y2])
    check_decided(op, outcome, _SAME if (x1 + y1) % 2 == (x2 + y2) % 2 else _OPPOSITE, (_SAME, _OPPOSITE),
                  f"(x₁ + y₁) mod 2 = {(x1 + y1) % 2}, (x₂ + y₂) mod 2 = {(x2 + y2) % 2}")
    lhs, rhs = f"({x1} + {y1}) % 2", f"({x2} + {y2}) % 2"
    prop = Term(f"{lhs} = {rhs}", REL, top=(lhs, "=", rhs))
    statements = {_SAME: verdict(prop, True, negation="rel"), _OPPOSITE: verdict(prop, False, negation="rel")}
    return build_verdict(op, outcome, statements, {_SAME: ("decide +kernel",), _OPPOSITE: ("decide +kernel",)}, None)


# ---------------------------------------------------------------- 15.6, 15.7 extremal and pigeonhole

@_lean_op("min_max_box_load", ("n", "n"), "int", "ℕ",
          "the least possible largest load of m objects in k boxes is ⌈m/k⌉: the round-robin fill attains it and the "
          "sum bound forces it (question words: minimize the largest load, smallest possible maximum occupancy); "
          "refs: objects, boxes")
def _min_max_box_load(args, value):
    m, k = signed_terms(args)
    s = f"{{v : ℕ | ∃ f : Fin {k} → ℕ, ∑ i : Fin {k}, f i = {m} ∧ ∀ i : Fin {k}, f i ≤ v}}"
    st = _extremum("IsLeast", s, value)
    proof = (f"refine ⟨⟨fun i : Fin {k} => ({m} + i.val) / {k}, by decide +kernel, by decide +kernel⟩, ?_⟩",
             "rintro v ⟨f, h1, h2⟩",
             f"have h3 := Finset.sum_le_sum (fun (i : Fin {k}) (_ : i ∈ Finset.univ) => h2 i)",
             "simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h3",
             "omega")
    return LeanBuilt(st, proof)


@_lean_op("triangle_free_max_edges", ("n",), "int", "ℕ",
          "the most edges of a triangle-free graph on n vertices is the Turán number "
          "(`extremalNumber_top`, `card_edgeFinset_turanGraph`) (question words: triangle-free, maximum number of "
          "edges, balanced bipartite)")
def _triangle_free_max_edges(args, value):
    (n,) = signed_terms(args)
    st = _eq(f"SimpleGraph.extremalNumber {n} (⊤ : SimpleGraph (Fin 3))", value)
    return LeanBuilt(st, ("rw [SimpleGraph.extremalNumber_top, SimpleGraph.card_edgeFinset_turanGraph]",
                          "decide +kernel"))


@_lean_op("max_edges_bounded_degree", ("n", "n"), "int", "ℕ",
          "the most edges of a graph on n vertices with every degree at most d: the circulant graph attains ⌊n·d/2⌋ "
          "and the degree sum bounds every graph (question words: maximize the edges, every degree at most d); "
          "refs: vertices, degree bound")
def _max_edges_bounded_degree(args, value):
    n, d = signed_terms(args)
    st = _extremum("IsGreatest", f"{{v : ℕ | ∃ (G : SimpleGraph (Fin {n})) (_ : DecidableRel G.Adj), (∀ i : Fin {n}, "
                                 f"G.degree i ≤ {d}) ∧ v = G.edgeFinset.card}}", value)
    proof = (f"refine ⟨⟨{_regular(n, d)}, inferInstance, by decide +kernel, by decide +kernel⟩, ?_⟩",
             "rintro v ⟨G, _, h1, rfl⟩",
             "have h2 := G.sum_degrees_eq_twice_card_edges",
             f"have h3 := Finset.sum_le_sum (fun (i : Fin {n}) (_ : i ∈ Finset.univ) => h1 i)",
             "simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h3",
             "omega")
    return LeanBuilt(st, proof)


@_lean_op("pigeonhole_guaranteed_load", ("n", "n"), "int", "ℕ",
          "the load some box must reach when m objects go into k boxes is ⌈m/k⌉: the sum bound forces it and the "
          "round-robin fill shows no more is forced (question words: pigeonhole, guaranteed load, what number must "
          "some box reach); refs: objects, boxes")
def _pigeonhole_guaranteed_load(args, value):
    m, k = signed_terms(args)
    st = _extremum("IsGreatest", f"{{v : ℕ | ∀ f : Fin {k} → ℕ, ∑ i : Fin {k}, f i = {m} → ∃ i : Fin {k}, v ≤ f i}}",
                   value)
    proof = ("refine ⟨fun (f : Fin {k} → ℕ) h1 => ?_, fun (v : ℕ) h2 => ?_⟩".replace("{k}", k),
             "· by_contra! h3",
             f"  have h4 := Finset.sum_le_sum (fun (i : Fin {k}) (_ : i ∈ Finset.univ) => Nat.succ_le_of_lt (h3 i))",
             "  simp only [Finset.sum_add_distrib, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul, "
             "Nat.succ_eq_add_one] at h4",
             "  omega",
             f"· obtain ⟨i, h5⟩ := h2 (fun i : Fin {k} => ({m} + i.val) / {k}) (by decide +kernel)",
             "  omega")
    return LeanBuilt(st, proof)


@_lean_op("duplicate_residue_count", ("n",), "int", "ℕ",
          "the fewest integers that force two equal residues mod m is m + 1: m + 1 integers have two in one class "
          "(`exists_ne_map_eq_of_card_lt_of_maps_to`) and 0, …, m − 1 have none (question words: pigeonhole on "
          "residue classes, guarantee two share a remainder)")
def _duplicate_residue_count(args, value):
    (m,) = signed_terms(args)
    st = _extremum("IsLeast", f"{{v : ℕ | ∀ f : Fin v → ℤ, ∃ i j : Fin v, i ≠ j ∧ f i % {m} = f j % {m}}}", value)
    v = st.holes[0]
    proof = (f"refine ⟨fun (f : Fin {v} → ℤ) => ?_, fun (v : ℕ) h1 => ?_⟩",
             f"· obtain ⟨i, -, j, -, h2, h3⟩ := Finset.exists_ne_map_eq_of_card_lt_of_maps_to (s := Finset.univ) "
             f"(t := Finset.Ico (0 : ℤ) {m}) (f := fun i : Fin {v} => f i % {m}) (by decide +kernel) (by intro i _; "
             f"simp only [Finset.mem_coe, Finset.mem_Ico]; omega)",
             "  exact ⟨i, j, h2, h3⟩",
             "· by_contra! h2",
             "  obtain ⟨i, j, h3, h4⟩ := h1 (fun i : Fin v => (i.val : ℤ))",
             "  exact h3 (Fin.ext (by omega))")
    return LeanBuilt(st, proof)


@_lean_op("objects_forcing_load", ("n", "n"), "int", "ℕ",
          "the fewest objects that force some box among k to hold t is k(t − 1) + 1: the sum bound forces it, and "
          "fewer fit with every box below t (question words: generalized pigeonhole, how many objects force a box to "
          "reach t); refs: boxes, target load")
def _objects_forcing_load(args, value):
    k, t = signed_ints("objects_forcing_load", args)
    _nonneg("objects_forcing_load", [k, t - 1])
    s = f"{{v : ℕ | ∀ f : Fin {k} → ℕ, ∑ i : Fin {k}, f i = v → ∃ i : Fin {k}, {t} ≤ f i}}"
    st = _extremum("IsLeast", s, value)
    proof = (f"refine ⟨fun (f : Fin {k} → ℕ) h1 => ?_, fun (v : ℕ) h2 => ?_⟩",
             "· by_contra! h3",
             f"  have h4 := Finset.sum_le_sum (fun (i : Fin {k}) (_ : i ∈ Finset.univ) => Nat.le_of_lt_succ (h3 i))",
             "  simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h4",
             "  omega",
             "· by_contra! h3",
             f"  obtain ⟨i, h4⟩ := h2 (fun i : Fin {k} => min {t - 1} (v - {t - 1} * i.val)) (by interval_cases v <;> "
             f"decide +kernel)",
             "  omega")
    return LeanBuilt(st, proof)


# ---------------------------------------------------------------- 15.8 graph counts

@_lean_op("complete_graph_edges", ("n",), "int", "ℕ",
          "the complete graph on n vertices has n choose 2 edges (`card_edgeFinset_top_eq_card_choose_two`) (question "
          "words: unordered pairs, round-robin games, complete graph edges)")
def _complete_graph_edges(args, value):
    (n,) = signed_terms(args)
    st = _eq(f"(⊤ : SimpleGraph (Fin {n})).edgeFinset.card", value)
    return LeanBuilt(st, ("rw [SimpleGraph.card_edgeFinset_top_eq_card_choose_two, Fintype.card_fin]",
                          "decide +kernel"))


@_lean_op("pairing_count", ("n",), "int", "ℕ",
          "a split of n labelled points into unordered pairs is a permutation whose cycles are n/2 transpositions: "
          "`Equiv.Perm.card_of_cycleType` counts them (F-8: the count over the pairings, not n!/(2^(n/2)(n/2)!)) "
          "(question words: perfect matchings, split into unordered pairs)")
def _pairing_count(args, value):
    (n,) = signed_ints("pairing_count", args)
    _nonneg("pairing_count", [n])
    if n % 2:
        raise LeanOpError("op_arg_type", f"pairing_count: {n} points cannot be split into pairs")
    st = _eq(f"(Finset.univ.filter (fun σ : Equiv.Perm (Fin {n}) => σ.cycleType = Multiset.replicate {n // 2} 2)).card",
             value)
    return LeanBuilt(st, ("rw [Equiv.Perm.card_of_cycleType]", "decide +kernel"))


# ---------------------------------------------------------------- 15.9, 15.10, 15.11 inclusion-exclusion

@_lean_op("count_divisible_by_one_of_three", ("n",) * 5, "int", "ℕ",
          "the integers of an interval divisible by at least one of three moduli, by `decide` (question words: "
          "divisible by a, b, or c, union of multiples, inclusion-exclusion); refs: low end, high end, the moduli")
def _count_divisible_by_one_of_three(args, value):
    lo, hi, a, b, c = signed_terms(args)
    return LeanBuilt(_eq(f"((Finset.Icc {lo} {hi}).filter (fun n : ℕ => {a} ∣ n ∨ {b} ∣ n ∨ {c} ∣ n)).card", value),
                     ("decide +kernel",))


@_lean_op("derangement_count", ("n",), "int", "ℕ",
          "the permutations with no fixed point are `derangements`, counted by `numDerangements` "
          "(question words: derangements, nobody gets their own hat, no fixed point)")
def _derangement_count(args, value):
    (n,) = signed_terms(args)
    fin = f"Fin {n}"
    st = _eq(f"(Finset.univ.filter (fun σ : Equiv.Perm ({fin}) => ∀ i : {fin}, σ i ≠ i)).card", value)
    return LeanBuilt(st, tuple(recipe("derangement_count", n=Term(n))))


ROOK_MAX_N = 7  # the kernel enumerates n! permutations: n = 7 is measured within the lane's budget, n = 8 is 8 times it


@_lean_op("rook_placements_off_diagonal", ("n", "n"), "int", "ℕ",
          "n non-attacking rooks on an n×n board avoiding k diagonal cells are the permutations σ of Fin n with "
          "σ i ≠ i for the first k cells (any k diagonal cells give the same count), counted by `decide` over "
          "`Equiv.Perm (Fin n)` (F-8: the count over the placements, not the inclusion-exclusion sum) (question "
          "words: rook placements, bijections avoiding prescribed diagonal positions); refs: n, k")
def _rook_placements_off_diagonal(args, value):
    op = "rook_placements_off_diagonal"
    n, k = signed_ints(op, args)
    _nonneg(op, [n, n - k, k])
    if n > ROOK_MAX_N:
        raise LeanOpError("op_arg_type", f"{op}: `decide` over Equiv.Perm (Fin {n}) enumerates {n}! permutations; the "
                                         f"lane's kernel budget is measured for n ≤ {ROOK_MAX_N}")
    st = _eq(f"(Finset.univ.filter (fun σ : Equiv.Perm (Fin {n}) => ∀ i : Fin {n}, i.val < {k} → σ i ≠ i)).card",
             value)
    return LeanBuilt(st, ("decide +kernel",))


@_lean_op("perms_first_not_fixed", ("n",), "int", "ℕ",
          "the orderings of n people that do not put A first are the permutations with σ 0 ≠ 0, by `decide` "
          "(question words: A not first, keep runner A out of first place)")
def _perms_first_not_fixed(args, value):
    (n,) = signed_terms(args)
    return LeanBuilt(_eq(f"(Finset.univ.filter (fun σ : Equiv.Perm (Fin {n}) => σ 0 ≠ 0)).card", value),
                     ("decide +kernel",))


# ---------------------------------------------------------------- 15.13, 15.14 closed forms (F-8)

@_lean_op("dyck_word_count", ("n+",), "int", "ℕ",
          "the Dyck words of semilength n (balanced parentheses, paths of n up and n down steps that never go below "
          "the start) are counted by `DyckWord.card_dyckWord_semilength_eq_catalan`, then "
          "`catalan_eq_centralBinom_div` and `decide` (F-8: the count over the words, not C(2n, n)/(n + 1)) "
          "(question words: Dyck paths, matched parentheses, mountain ranges, balanced sequences); refs: every "
          "number that writes n")
def _dyck_word_count(args, value):
    ns = signed_ints("dyck_word_count", args)
    _pin("dyck_word_count", ns, [ns[0]] * len(ns), "one semilength in every place, here")
    st = _eq(f"Fintype.card {{p : DyckWord // p.semilength = {ns[0]}}}", value)
    return LeanBuilt(st, ("rw [DyckWord.card_dyckWord_semilength_eq_catalan, catalan_eq_centralBinom_div]",
                          "decide +kernel"))


@_lean_op("inverse_power_coefficient", ("n", "n", "n"), "int", "ℤ",
          "the coefficient of x^k in (1 − x)^(−m) is the k-th coefficient of the series f with f·(1 − x)^m = 1: "
          "`mk_add_choose_mul_one_sub_pow_eq_one` gives such a series, `linear_combination` shows f is it, "
          "`coeff_mk` reads C(m − 1 + k, m − 1) (F-8: the coefficient of the series, not the binomial) (question "
          "words: coefficient of x^k, [x^k], (1 − x)^(−m)); refs: k, the 1 of 1 − x, −m")
def _inverse_power_coefficient(args, value):
    op = "inverse_power_coefficient"
    k, one, neg_m = signed_ints(op, args)
    _pin(op, [one], [1], "the constant of 1 − x")
    m = -neg_m
    _nonneg(op, [k, m - 1])
    st = _statement("value", "series", NO_BINDERS,
                    (f"∀ f : PowerSeries ℤ, f * (1 - PowerSeries.X) ^ {m} = 1 → PowerSeries.coeff {k} f = ", _h(1)),
                    [value], "ℤ")
    series = f"PowerSeries.mk fun (n : ℕ) => (Nat.choose ({m - 1} + n) {m - 1} : ℤ)"
    proof = ("intro f h1",
             f"have h2 := PowerSeries.mk_add_choose_mul_one_sub_pow_eq_one ℤ {m - 1}",
             f"have h3 : f = {series} := by",
             f"  linear_combination ({series}) * h1 - f * h2",
             "rw [h3, PowerSeries.coeff_mk]",
             "decide +kernel")
    u = (f"  intro v1 h\n  have h1 := PowerSeries.mk_add_choose_mul_one_sub_pow_eq_one ℤ {m - 1}\n"
         f"  exact (h _ h1).symm.trans (t _ h1)")
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- 15.16 a regular graph exists or not

_INFEASIBLE = "infeasible"


@verdict_op("regular_graph_or_infeasible", ("n", "n"), (LS.VALUE_OUTCOME, _INFEASIBLE),
            "a d-regular simple graph on n vertices (d < n) exists exactly when n·d is even: the circulant graph is "
            "one, with n·d/2 edges (handshake); odd n·d contradicts the handshake identity (question words: is a "
            "d-regular graph possible, if so how many edges); refs: vertices, degree", hole_type="ℕ")
def _regular_graph_or_infeasible(args, outcome, value):
    op = "regular_graph_or_infeasible"
    n, d = signed_ints(op, args)
    _nonneg(op, [n, d])
    if d >= n:
        decided = None
    else:
        decided = LS.VALUE_OUTCOME if n * d % 2 == 0 else _INFEASIBLE
    check_decided(op, outcome, decided, (LS.VALUE_OUTCOME, _INFEASIBLE),
                  f"n·d = {n * d}, d {'<' if d < n else '≥'} n (the infeasible proof is the parity of n·d alone)")
    g = _regular(str(n), str(d))
    exists = (f"∃ (G : SimpleGraph (Fin {n})) (_ : DecidableRel G.Adj), ∀ i : Fin {n}, G.degree i = {d}")
    handshake = ("have h2 := G.sum_degrees_eq_twice_card_edges",
                 "simp only [h1, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h2",
                 "omega")
    infeasible = verdict(Term(exists, BINDER), False)
    if outcome == _INFEASIBLE:
        refuse_holes(op, value)
        holes = [Lit("v1")]  # the valued outcome, its hole open: `exclusivity` states `rv : ¬ ∃ v1, …`
    else:
        holes = value
    valued = _statement("value", "exists", NO_BINDERS,
                        (f"∃ (G : SimpleGraph (Fin {n})) (_ : DecidableRel G.Adj), (∀ i : Fin {n}, G.degree i = {d}) ∧ "
                         f"G.edgeFinset.card = ", _h(1)), holes, "ℕ")
    if outcome == _INFEASIBLE:
        return LeanBuilt(infeasible, ("rintro ⟨G, _, h1⟩",) + handshake, others=((LS.VALUE_OUTCOME, valued),),
                         refutes=((LS.VALUE_OUTCOME, ("rintro ⟨v1, G, _, h1, -⟩",) + handshake),))
    u = ("  intro v1 h\n  obtain ⟨G, _, hdeg, hcard⟩ := h\n  have h1 := G.sum_degrees_eq_twice_card_edges\n"
         "  simp only [hdeg, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h1\n  omega")
    return LeanBuilt(valued, (f"refine ⟨{g}, inferInstance, by decide +kernel, by decide +kernel⟩",),
                     uniqueness_proof=u, others=((_INFEASIBLE, infeasible),),
                     refutes=((_INFEASIBLE, (f"exact fun h => h ⟨{g}, inferInstance, by decide +kernel⟩",)),))


# ---------------------------------------------------------------- 15.18 disjoint pairs (F-8)

@_lean_op("max_disjoint_pairs", ("n",), "int", "ℕ",
          "the most pairwise disjoint pairs among n points: a pair is (a, b) with a < b, two pairs share no point; "
          "(0, 1), (2, 3), … attain ⌊n/2⌋ (`decide`), and the union of any such family has 2·(its size) points "
          "(`Finset.card_biUnion`, `Finset.card_pair`) (F-8: a set of pairs, not {v | 2v ≤ n}) (question words: "
          "maximum number of disjoint pairs, matching)")
def _max_disjoint_pairs(args, value):
    (n,) = signed_ints("max_disjoint_pairs", args)
    _nonneg("max_disjoint_pairs", [n])
    fin, pair = f"Fin {n}", f"Fin {n} × Fin {n}"
    st = _extremum("IsGreatest", f"{{v : ℕ | ∃ M : Finset ({pair}), (∀ p ∈ M, p.1 < p.2) ∧ (∀ p ∈ M, ∀ q ∈ M, p ≠ q → "
                                 f"Disjoint ({{p.1, p.2}} : Finset ({fin})) {{q.1, q.2}}) ∧ M.card = v}}", value)
    witness = "{" + ", ".join(f"({2 * i}, {2 * i + 1})" for i in range(n // 2)) + "}" if n >= 2 else "∅"
    ends = f"fun p : {pair} => ({{p.1, p.2}} : Finset ({fin}))"
    proof = ("constructor",
             f"· exact ⟨{witness}, by decide +kernel, by decide +kernel, by decide +kernel⟩",
             "· rintro v ⟨M, h1, h2, rfl⟩",
             f"  have h3 := Finset.card_biUnion (s := M) (t := {ends}) h2",
             f"  have h4 := (M.biUnion ({ends})).card_le_univ",
             f"  rw [Finset.sum_congr rfl fun (p : {pair}) h5 => Finset.card_pair (h1 p h5).ne, Finset.sum_const, "
             "smul_eq_mul] at h3",
             "  rw [Fintype.card_fin] at h4",
             "  omega")
    return LeanBuilt(st, proof)


# ---------------------------------------------------------------- 15.19 domino tilings of a region

_POSSIBLE, _IMPOSSIBLE = "possible", "not possible"


def tileable(cells: frozenset) -> bool:
    """Whether dominoes tile `cells` (a set of (x, y)), by exact search: the least cell pairs with its right or
    upper neighbour."""
    @lru_cache(maxsize=None)
    def go(rest: frozenset) -> bool:
        if not rest:
            return True
        c = min(rest)
        return any(d in rest and go(rest - {c, d}) for d in ((c[0] + 1, c[1]), (c[0], c[1] + 1)))
    return go(frozenset(cells))


def canonical_scan(cells: frozenset) -> list | None:
    """The family file's §9 F-10 scan, the tiling the DSL trace writes: the squares in lexicographic order (x, then
    y), the first uncovered one covered upward when the square above is in the region and uncovered, else
    rightward. [((x, y), right?)] in scan order, or None when the scan gets stuck."""
    covered: set = set()
    out = []
    for c in sorted(cells):
        if c in covered:
            continue
        up, right = (c[0], c[1] + 1), (c[0] + 1, c[1])
        if up in cells and up not in covered:
            out.append((c, False))
            covered |= {c, up}
        elif right in cells and right not in covered:
            out.append((c, True))
            covered |= {c, right}
        else:
            return None
    return out


@verdict_op("domino_region_tiling", ("n",) * 8, (_POSSIBLE, _IMPOSSIBLE),
            "dominoes tile a box of lattice squares less two squares or not: the canonical scan's tiling, listed and "
            "checked by `decide`; no tiling exists when the two colors of the chessboard coloring differ in count: "
            "the ±1 color sum of the region is the sum over the dominoes (`sum_biUnion`), each domino sums to 0, "
            "and `decide` evaluates the region's sum (question words: tile the rest with dominoes, possible or not "
            "possible); refs: x from, x to, y from, y to, the two removed squares")
def _domino_region_tiling(args, outcome, value):
    op = "domino_region_tiling"
    refuse_holes(op, value)
    x0, x1, y0, y1, a1, b1, a2, b2 = v = signed_ints(op, args)
    _nonneg(op, v)
    box = {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
    if (a1, b1) not in box or (a2, b2) not in box or (a1, b1) == (a2, b2):
        raise LeanOpError("op_arg_type", f"{op}: the removed squares {(a1, b1)}, {(a2, b2)} are not two squares of "
                                         f"the box")
    rest = frozenset(box - {(a1, b1), (a2, b2)})
    even = sum(1 for x, y in rest if (x + y) % 2 == 0)
    scan = canonical_scan(rest)
    if tileable(rest):
        # a region the scan cannot tile has no witness to list (the generator never draws one)
        decided = _POSSIBLE if scan is not None else None
    else:
        decided = _IMPOSSIBLE if 2 * even != len(rest) else None  # the color count is the only refutation written
    check_decided(op, outcome, decided, (_POSSIBLE, _IMPOSSIBLE),
                  f"{len(rest)} squares, {even} of even coordinate sum, tileable {tileable(rest)}, "
                  f"canonical scan {'tiles' if scan is not None else 'stuck'}")
    t = [str(x) for x in v]
    region = f"(Finset.Icc {t[0]} {t[1]} ×ˢ Finset.Icc {t[2]} {t[3]}) \\ {{({t[4]}, {t[5]}), ({t[6]}, {t[7]})}}"
    dom = "{d.1, d.1 + if d.2 then (1, 0) else (0, 1)}"
    other = "{e.1, e.1 + if e.2 then (1, 0) else (0, 1)}"
    prop = Term(f"∃ D : Finset ((ℤ × ℤ) × Bool), (∀ d ∈ D, ∀ e ∈ D, d ≠ e → Disjoint ({dom} : Finset (ℤ × ℤ)) "
                f"{other}) ∧ D.biUnion (fun d : (ℤ × ℤ) × Bool => {dom}) = {region}", BINDER)
    statements = {_POSSIBLE: verdict(prop, True), _IMPOSSIBLE: verdict(prop, False)}
    impossible = ("rintro ⟨D, h1, h2⟩",
                  "have h3 := congrArg (fun s : Finset (ℤ × ℤ) => ∑ c ∈ s, if (c.1 + c.2) % 2 = 0 then (1 : ℤ) else -1) h2",
                  "rw [Finset.sum_biUnion h1, Finset.sum_eq_zero fun (d : (ℤ × ℤ) × Bool) _ => ?_] at h3",
                  "· exact absurd h3 (by decide +kernel)",
                  "rcases d with ⟨⟨x, y⟩, _ | _⟩ <;> simp <;> split_ifs <;> omega")
    proofs = {_IMPOSSIBLE: impossible}
    if scan is not None:  # `possible` is decided only with the scan's tiling (check_decided above)
        witness = "{" + ", ".join(f"(({x}, {y}), {'true' if right else 'false'})" for (x, y), right in scan) + "}"
        proofs[_POSSIBLE] = (f"exact ⟨{witness}, by decide +kernel, by decide +kernel⟩",)
    return build_verdict(op, outcome, statements, proofs, None)
