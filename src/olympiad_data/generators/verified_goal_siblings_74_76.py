"""Band 74-76 sibling stages (discrete algorithms; automata/logic; ODEs/dynamics).

Per M71 (``traces/QUESTIONS-71-84.md``), none of these 26 stages are TERM: every
one is GENERIC or LABEL-ONLY, so every parent needs a question-only sibling
(``build=None``) that reuses the parent's certified instance and asks for
exactly the quantity its answer gives. None of the 26 needs a NEW instance.

Answers are extracted from ``old`` (the parent's own answer string, or -- at
binder time -- the parent's independently recomputed value), never
recomputed from ``checks`` here: this is the same contract band 71 uses, and it
is why a wrong parent answer refutes the sibling instead of being trusted.

Shape per stage (measured, not guessed): 14 stages are pure VAL (a single
answer class over seeds 1-200 once numbers are masked) -- 74.11, 74.12,
74.15, 74.16, 74.18, 75.10, 75.13, 75.15, 75.16, 76.9, 76.10, 76.11, 76.14,
76.15. The other 12 carry a real verdict and are split VERD (every branch is
a bare categorical label, never a number) vs VV (at least one branch reports
a number, list or witness beside the label): VERD -- 75.11, 75.14, 76.12,
76.13; VV -- 74.13, 74.14, 74.17, 74.19, 74.20, 75.9, 75.12, 76.16. An
earlier revision of this module declared all 26 as VAL; that was corrected
after peer review (SIB-71) pointed out ``test_wording_does_not_predict_the_
verdict`` no longer reads the declared shape at all (it classifies straight
off the masked answer string), so a wrong label no longer skips the gate --
it only misdescribes the stage. Every stage's disclosure is unaffected by
this relabelling; the shape field is documentation, not a gate bypass.

One of the 26 still fails ``test_wording_does_not_predict_the_verdict``.
SIB-71 (peer review) fixed the test's masking to also drop any question word
the trace's ``given:`` line restates (data, not phrasing), which resolved
75.12 outright: the grammar's alphabet is letters (a, b), so the disclosed
word IS the instance and now gets masked out of the wording key the same way
a number would. 75.12 passes with no further change here.

**74.17** dispatches over four unrelated sub-problems (coin_min, knapsack01,
grid_paths, lcs), each with its own question wording, and still fails after
the same fix. Per SIB-71's request, every ``given:`` line below now leads
with its kind (``coin_min``, ``knapsack01``, ``grid_paths``), matching the
``lcs``/``edit`` precedent already used elsewhere in this module (a real
disclosure improvement: the given line now always names which DP is
running). Confirmed by instrumenting the actual per-bucket answers this does
NOT merge the four wording buckets: masking strips "knapsack01" from the
knapsack01 lane's own wording, but the remaining sentence ("Items weight
value may each be taken at most once into of Find the maximum total value")
is still a different English sentence from the other three lanes' remaining
sentences, not the same residual token sequence -- these are four different
problems in prose, not one problem parameterized four ways, so no token-level
masking merges them. Three of the four (knapsack01: 54/54 draws "#";
grid_paths: 42/42 draws "#" across two wording variants) can never produce a
second class -- a knapsack optimum, a path count and an LCS length are
always well-defined non-negative integers, with no "no solution" analogue.
Only coin_min can be infeasible (54 draws, both "#" and "no solution" seen).
Inventing a fake "no solution" branch for grid_paths/knapsack01/lcs would be
a fabricated branch (STYLE.md/CLAUDE.md ban this), so nothing in this module
can force a merge without lying about the math; the remaining options are
unifying the four lanes' prose into one shared template shape (a much larger
rewrite of otherwise-acceptable prose) or a per-lane grouping change in the
shared test. Left for SIB-71 to decide; reported with this evidence rather
than resolved unilaterally.
"""
from __future__ import annotations

from fractions import Fraction
from typing import Optional, Sequence

from olympiad_data.generators.trace_notation import MINUS
from olympiad_data.generators.verified_goal_siblings_base import (
    LABEL_SEP, Ask, find_check, grp, rat, sibling,
)

__all__: list[str] = []


# ---------------------------------------------------------------------------
# Local helpers (parsing the parent's answer string; building given: text).
# ---------------------------------------------------------------------------


def _opt_check(checks: Sequence[dict], op: str) -> Optional[dict]:
    for check in checks:
        if check.get("op") == op:
            return check
    return None


def _after_eq(old: str) -> str:
    """The text after the first ``=`` (``mst=17`` -> ``17``)."""
    head, sep, tail = old.partition("=")
    if not sep:
        raise ValueError(f"old answer {old!r} has no '='")
    return tail


def _lst(*values) -> str:
    """List notation (STYLE.md 3.1): ``[a, b]``."""
    return "[" + ", ".join(rat(v) for v in values) + "]"


def _flat_rat(check: dict, key: str) -> Fraction:
    return Fraction(int(check[f"{key}_num"]), int(check[f"{key}_den"]))


def _m(text: str) -> str:
    """Trace notation: every ASCII minus in a ``given:`` payload becomes U+2212.

    Only safe where '-' never means anything else in the string (no edge or
    interval separator sharing the glyph); the graph/automata stages below
    never call this, since their '-' is an edge separator (``0-1``), not a
    sign, and none of them draw negative numbers.
    """
    return text.replace("-", MINUS)


def _rat_any(value) -> Fraction:
    """A payload rational: a plain int/Fraction, or an ``_fr``-style ``[num, den]`` pair."""
    if isinstance(value, list):
        return Fraction(value[0], value[1])
    return Fraction(value)


def _fs(value) -> str:
    """The old builders' plain-ASCII rational format (matches ``given:``)."""
    v = _rat_any(value)
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


def _coeff_list(coeffs) -> str:
    return ",".join(_fs(c) for c in coeffs)


# =============================================================================
# Stage 74 -- discrete math and algorithms
# =============================================================================


# 74.11 beside 74.1: induction_affine_recurrence -- x_n not named.
@sibling("74.11", "74.1", "VAL", inputs={"induction_affine_recurrence": ("a", "b", "x0", "replay")})
def _ask_74_11(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "induction_affine_recurrence")
    a, b, x0, n = c["a"], c["b"], c["x0"], c["replay"]
    value = Fraction(_after_eq(old)) if old is not None else None
    return Ask(
        question=(f"A sequence satisfies x_(k+1)={_fs(a)}x_k+({_fs(b)}) for k≥0, with x_0={_fs(x0)}. "
                  f"Find x_{n}."),
        given=_m(f"x_(n+1)={_fs(a)}x_n+({_fs(b)}), x0={_fs(x0)}, n={n}"),
        goal="x_n",
        answer=rat(value) if value is not None else "0",
    )


# 74.12 beside 74.2: bfs_frontiers -- reachable count never asked.
@sibling("74.12", "74.2", "VAL", inputs={"bfs_frontiers": ("edges", "start", "directed")})
def _ask_74_12(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "bfs_frontiers")
    edges, start, directed = c["edges"], c["start"], bool(c["directed"])
    edge_txt = ";".join(f"{u}-{v}" for u, v in edges)
    count = int(_after_eq(old)) if old is not None else 0
    return Ask(
        question=(f"A graph has edges={edge_txt} (directed={directed}). Find the number of vertices "
                  f"reachable from vertex {start}, counting {start} itself."),
        given=f"edges={edge_txt}, start={start}, directed={directed}",
        goal="|reach(s)|",
        answer=grp(count),
    )


# 74.13 beside 74.3: topo_order -- lexicographically-smallest tie-break and
# the cycle branch are both hidden by the old question.
@sibling("74.13", "74.3", "VV", inputs={"topo_order": ("edges",)})
def _ask_74_13(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "topo_order")
    edges = c["edges"]
    edge_txt = ";".join(f"{u}>{v}" for u, v in edges)
    if old is None:
        answer = "cycle"
    elif old.strip() == "cycle":
        answer = "cycle"
    else:
        answer = _lst(*(int(v) for v in old[len("order="):].split("-")))
    return Ask(
        question=(f"A directed graph has edges={edge_txt}. Decide whether it has a topological order "
                  f"(no directed cycle). If it does, give the lexicographically smallest one -- at each "
                  f"step take the smallest available vertex with no remaining incoming edge -- as a "
                  f"list; if it has a cycle, answer cycle."),
        given=f"dag_edges={edge_txt}",
        goal="τ (min-first) ∨ cycle",
        answer=answer,
    )


# 74.14 beside 74.4: dijkstra_table -- target vertex (the greatest index) hidden.
@sibling("74.14", "74.4", "VV", inputs={"dijkstra_table": ("edges_w", "source", "directed")})
def _ask_74_14(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "dijkstra_table")
    edges_w, source, directed = c["edges_w"], c["source"], bool(c["directed"])
    edge_txt = ";".join(f"{u}-{v}:{w}" for u, v, w in edges_w)
    vertices = sorted({v for edge in edges_w for v in edge[:2]})
    target = max(vertices)
    value = _after_eq(old) if old is not None else "0"
    return Ask(
        question=(f"A weighted graph has edges={edge_txt} (edge is u-v:weight), source={source}, "
                  f"directed={directed}. Find the shortest-path distance from the source to the "
                  f"vertex with the greatest index (here {target}), or inf if it is unreachable."),
        given=f"edges={edge_txt}, source={source}, directed={directed}",
        goal="δ(s,v_max)",
        answer=grp(int(value)) if value != "inf" else "inf",
    )


# 74.15 beside 74.5: mst_weight -- MST weight never asked.
@sibling("74.15", "74.5", "VAL", inputs={"mst_weight": ("edges_w",)})
def _ask_74_15(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "mst_weight")
    edges_w = c["edges_w"]
    edge_txt = ";".join(f"{u}-{v}:{w}" for u, v, w in edges_w)
    total = int(_after_eq(old)) if old is not None else 0
    return Ask(
        question=f"A weighted graph has edges={edge_txt} (edge is u-v:weight). Find the total weight of a minimum spanning tree.",
        given=f"edges={edge_txt}",
        goal="w(MST)",
        answer=grp(total),
    )


# 74.16 beside 74.6: dp_table_2d kind=edit -- edit distance never asked.
@sibling("74.16", "74.6", "VAL", inputs={"dp_table_2d": ("kind", "s", "t")})
def _ask_74_16(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "dp_table_2d")
    if c.get("kind") != "edit":
        raise ValueError("74.16 expects dp_table_2d kind=edit")
    s, t = c["s"], c["t"]
    opt = int(_after_eq(old)) if old is not None else 0
    return Ask(
        question=(f"Two strings are s={s} and t={t}. Using single-character insert, delete and "
                  f"substitute (each cost 1), find the minimum number of operations to turn s into t."),
        given=f"edit s={s}, t={t}",
        goal="OPT[m,n]",
        answer=grp(opt),
    )


# 74.17 beside 74.7: coin/knapsack/grid/lcs -- which quantity is asked (and the
# coin_min unreachable branch) is hidden; dispatches on the present op/kind.
@sibling("74.17", "74.7", "VV",
         inputs={"dp_table_1d": ("kind", "coins", "target", "items", "capacity"),
                 "dp_table_2d": ("kind", "s", "t", "rows", "cols", "blocked")})
def _ask_74_17(checks, old: Optional[str]) -> Ask:
    c1d = _opt_check(checks, "dp_table_1d")
    c2d = _opt_check(checks, "dp_table_2d")
    if c1d is not None and c1d.get("kind") == "coin_min":
        coins, target = c1d["coins"], c1d["target"]
        value = _after_eq(old) if old is not None else "0"
        answer = "no solution" if value == "inf" else grp(int(value))
        return Ask(
            question=(f"Coins of denominations {','.join(map(str, coins))} are available in unlimited "
                      f"supply. Find the minimum number of coins that sum to {target}; if no combination "
                      f"reaches it, answer no solution."),
            given=f"coin_min coins={','.join(map(str, coins))}, target={target}",
            goal="OPT[n]",
            answer=answer,
        )
    if c1d is not None and c1d.get("kind") == "knapsack01":
        items, capacity = c1d["items"], c1d["capacity"]
        item_txt = ";".join(f"w{w}v{v}" for w, v in items)
        value = int(_after_eq(old)) if old is not None else 0
        return Ask(
            question=(f"Items (weight,value)={item_txt} may each be taken at most once into a knapsack "
                      f"of capacity {capacity}. Find the maximum total value."),
            given=f"knapsack01 items={item_txt}, capacity={capacity}",
            goal="OPT[n]",
            answer=grp(value),
        )
    if c2d is not None and c2d.get("kind") == "grid_paths":
        rows, cols, blocked = c2d["rows"], c2d["cols"], c2d.get("blocked") or []
        blk_txt = ";".join(f"{r},{cc}" for r, cc in blocked) or "none"
        value = int(_after_eq(old)) if old is not None else 0
        return Ask(
            question=(f"On a {rows}x{cols} grid, moving only right or down from the top-left cell to the "
                      f"bottom-right cell, cells blocked={blk_txt} may not be entered. Find the number of "
                      f"distinct paths."),
            given=f"grid_paths {rows}x{cols}, blocked={blk_txt}",
            goal="OPT[m,n]",
            answer=grp(value),
        )
    if c2d is not None and c2d.get("kind") == "lcs":
        s, t = c2d["s"], c2d["t"]
        value = int(_after_eq(old)) if old is not None else 0
        return Ask(
            question=f"Two strings are s={s} and t={t}. Find the length of their longest common subsequence.",
            given=f"lcs s={s}, t={t}",
            goal="OPT[m,n]",
            answer=grp(value),
        )
    raise ValueError("74.17: no matching dp_table_1d/2d kind")


# 74.18 beside 74.8: char_root_recurrence -- x2 not named (roots dropped from
# the question: they are exactly the derivation's first step).
#
# The distinct-root branch of the SHARED renderer labels its "A r1^n + B r2^n"
# line from the payload's own (unsorted) `roots` order, which the builder
# draws independently of (c1, c2, x0, x1) -- so two draws with the same
# question could render either "A(-2)^n+B(1)^n" or "A(1)^n+B(-2)^n" (found by
# hand: seeds 44/46/68 on x_(k+2)=-x_(k+1)+2x_k, x0=-1, x1=-7 -- an
# unlearnable trace-shape non-determinism, empirically 13/400 seeds). Never
# read `roots` into the question either (that would hand over the derivation's
# own first step): admit only draws whose stored root order is already the
# canonical ascending one, so the same question always renders the same line.
def _74_18_accept(checks: Sequence[dict]) -> bool:
    c = find_check(checks, "char_root_recurrence")
    r0, r1 = c["roots"]
    return Fraction(*r0) <= Fraction(*r1)


@sibling("74.18", "74.8", "VAL", inputs={"char_root_recurrence": ("c1", "c2", "x0", "x1")},
         accept=_74_18_accept)
def _ask_74_18(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "char_root_recurrence")
    c1, c2, x0, x1 = c["c1"], c["c2"], c["x0"], c["x1"]
    value = Fraction(_after_eq(old)) if old is not None else Fraction(0)
    return Ask(
        question=(f"A sequence satisfies x_(k+2)={_fs(c1)}x_(k+1)+({_fs(c2)})x_k for k≥0, with "
                  f"x_0={_fs(x0)}, x_1={_fs(x1)}. Find x_2."),
        given=_m(f"x_(n+2)=({_fs(c1)})x_(n+1)+({_fs(c2)})x_n, x0={_fs(x0)}, x1={_fs(x1)}"),
        goal="x₂",
        answer=rat(value),
    )


# 74.19 beside 74.9: bigO_witness -- the (c, n0) witness convention and the
# not_O branch are both hidden.
@sibling("74.19", "74.9", "VV", inputs={"bigO_witness": ("poly", "bound_deg")})
def _ask_74_19(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "bigO_witness")
    coeffs, bound_deg = c["poly"], c["bound_deg"]
    poly_txt = _coeff_list(coeffs)
    if old is not None:
        is_o = old.strip() != "not_O"
    else:
        is_o = True
    if not is_o:
        answer = "not_O"
    else:
        c_val = _after_eq(old.split(",", 1)[0]) if old is not None else "0"
        answer = f"O{LABEL_SEP}c={grp(int(c_val))}{LABEL_SEP}n0=1"
    return Ask(
        question=(f"A polynomial p(n) has coefficients (ascending powers of n) {poly_txt}. Decide "
                  f"whether p(n) is O(n^{bound_deg}). If it is, give the canonical witness constant "
                  f"c = the sum of the absolute values of p's coefficients (with n0=1); if it is not, "
                  f"answer not_O."),
        given=_m(f"p coeffs={poly_txt}, bound n^{bound_deg}"),
        goal="C,n₀",
        answer=answer,
    )


# 74.20 beside 74.10: topo_order + dijkstra_table assembly -- same target-vertex
# convention as 74.14; the topo-order existence is used internally (source's
# DAG) and is not itself asked.
@sibling("74.20", "74.10", "VV", inputs={"dijkstra_table": ("edges_w", "source", "directed")})
def _ask_74_20(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "dijkstra_table")
    edges_w, source = c["edges_w"], c["source"]
    edge_txt = ";".join(f"{u}>{v}:{w}" for u, v, w in edges_w)
    vertices = sorted({v for edge in edges_w for v in edge[:2]})
    target = max(vertices)
    value = _after_eq(old) if old is not None else "0"
    return Ask(
        question=(f"A directed weighted acyclic graph has edges={edge_txt} (edge is u>v:weight), "
                  f"source={source}. Find the shortest-path distance from the source to the vertex "
                  f"with the greatest index (here {target}), or inf if it is unreachable."),
        given=f"dag={edge_txt}, source={source}",
        goal="δ(s,v_max)",
        answer=grp(int(value)) if value != "inf" else "inf",
    )


# =============================================================================
# Stage 75 -- automata, languages, boolean structure
# =============================================================================


# 75.9 beside 75.1: dfa_run -- accept/reject/stuck never asked (stuck index
# reformatted behind a label so the branch reads as one fixed word "stuck").
@sibling("75.9", "75.1", "VV", inputs={"dfa_run": ("states", "start", "accept", "delta", "word")})
def _ask_75_9(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "dfa_run")
    delta_txt = ";".join(f"{s}.{sym}>{t}" for s, sym, t in c["delta"])
    accept_txt = "|".join(c["accept"]) if c["accept"] else "none"
    word, start = c["word"], c["start"]
    if old is not None and old.startswith("stuck@"):
        answer = f"stuck{LABEL_SEP}i={grp(int(old.split('@', 1)[1]))}"
    elif old is not None:
        answer = old
    else:
        answer = "reject"
    return Ask(
        question=(f"A DFA has transitions delta={delta_txt} (state.symbol>state), start={start}, "
                  f"accept={accept_txt}. Run it on word={word}. Decide whether it accepts, rejects, or "
                  f"gets stuck (a symbol with no listed transition). If it gets stuck, give the 0-based "
                  f"index i of that symbol."),
        given=f"delta={delta_txt}, accept={accept_txt}, word={word}",
        goal="δ*(q₀,w)∈F?",
        answer=answer,
    )


# 75.10 beside 75.2: nfa_subset_step -- reachable-subset count never asked;
# the empty-subset-counts convention is stated.
@sibling("75.10", "75.2", "VAL", inputs={"nfa_subset_step": ("delta",)})
def _ask_75_10(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "nfa_subset_step")
    delta_txt = ";".join(f"{s}.{sym}>{t}" for s, sym, t in c["delta"])
    count = int(_after_eq(old)) if old is not None else 0
    return Ask(
        question=(f"An NFA has transitions nfa={delta_txt} (state.symbol>state); several targets for "
                  f"the same state and symbol are all reachable. Starting from the subset {{0}} and "
                  f"repeatedly applying every symbol to every reached subset (the standard subset "
                  f"construction; a symbol with no listed target from any state in the subset reaches "
                  f"the empty subset ∅, which counts if it occurs), find the number of distinct "
                  f"reachable subsets."),
        given=f"nfa={delta_txt}, start_subset=0",
        goal="|Q|",
        answer=grp(count),
    )


# 75.11 beside 75.3: regex_lite_accept -- acceptance never asked; each pattern
# family is named explicitly (the hidden family is disclosed, not the word).
@sibling("75.11", "75.3", "VERD", inputs={"regex_lite_accept": ("kind", "symbol", "suffix", "pair", "word")})
def _ask_75_11(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "regex_lite_accept")
    kind, word = c["kind"], c["word"]
    if kind == "first_symbol":
        symbol = c["symbol"]
        pattern_desc = f"words starting with {symbol}"
        given = f"pattern={symbol}(a|b)*, word={word}"
    elif kind == "suffix":
        suffix = c["suffix"]
        pattern_desc = f"words ending in {suffix}"
        given = f"pattern=(a|b)*{suffix}, word={word}"
    else:
        pair = c["pair"]
        pattern_desc = f"words that repeat the block {pair} one or more times, with nothing else"
        given = f"pattern=({pair})*, word={word}"
    answer = old if old is not None else "reject"
    return Ask(
        question=f"The language L is {pattern_desc}. Decide whether w={word} is in L; answer accept or reject.",
        given=given,
        goal="w∈L(r)?",
        answer=answer,
    )


# 75.12 beside 75.4: grammar_anbn -- derivability never asked; the rejection
# reason taxonomy is stated in full.
@sibling("75.12", "75.4", "VV", inputs={"grammar_anbn": ("word",)})
def _ask_75_12(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "grammar_anbn")
    word = c["word"]
    if old is not None:
        answer = "derivable" if old == "derivable" else f"reject{LABEL_SEP}reason={old.split(':', 1)[1]}"
    else:
        answer = "derivable"
    return Ask(
        question=(f"A grammar has the single rule S→aSb∣ab, so a word it derives has the form a^k b^k "
                  f"for some k≥1. For w={word}, decide whether w is derivable. If it is, answer "
                  f"derivable. If not, give the reason: reason=count if w has only a's then b's, in "
                  f"that order, but their counts differ; reason=order if some b occurs before a later a; "
                  f"reason=bad_char if w contains a character other than a or b."),
        given=f"grammar S->aSb|ab, word={word}",
        goal="w∈L(S)?",
        answer=answer,
    )


# 75.13 beside 75.5: circuit_eval -- output bit never asked.
@sibling("75.13", "75.5", "VAL", inputs={"circuit_eval": ("inputs", "gates")})
def _ask_75_13(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "circuit_eval")
    inputs, gates = c["inputs"], c["gates"]

    def ref(r):
        return r if isinstance(r, str) else f"#{r}"

    def gate_txt(gate) -> str:
        if gate[0] == "NOT":
            return f"NOT({ref(gate[1])})"
        return f"{gate[0]}({ref(gate[1])},{ref(gate[2])})"

    in_txt = ",".join(f"{k}={v}" for k, v in inputs.items())
    gate_txt_all = ";".join(gate_txt(g) for g in gates)
    bit = int(_after_eq(old)) if old is not None else 0
    return Ask(
        question=(f"A boolean circuit has inputs {in_txt} and gates {gate_txt_all} (#k refers to the "
                  f"k-th gate's output, 0-indexed; NAND/NOR/XOR/AND/OR/NOT are the usual gates). Find the "
                  f"output bit of the last gate."),
        given=f"inputs {in_txt}; gates {gate_txt_all}",
        goal="out(C,x)",
        answer=grp(bit),
    )


# 75.14 beside 75.6: cnf_model / cnf_unsat_enum -- verdict never asked;
# dispatches on the present op.
@sibling("75.14", "75.6", "VERD", inputs={"cnf_model": ("clauses", "assignment"),
                                           "cnf_unsat_enum": ("vars", "clauses")})
def _ask_75_14(checks, old: Optional[str]) -> Ask:
    def lit_txt(var: int, pol: int) -> str:
        return ("" if pol else "~") + f"x{var}"

    def clauses_txt(clauses) -> str:
        return ";".join("|".join(lit_txt(v, p) for v, p in clause) for clause in clauses)

    model = _opt_check(checks, "cnf_model")
    if model is not None:
        clauses, assignment = model["clauses"], model["assignment"]
        assign_txt = ",".join(f"x{v}={a}" for v, a in assignment)
        answer = old if old is not None else "falsified"
        return Ask(
            question=(f"A CNF formula has clauses {clauses_txt(clauses)} (a|b means literal a OR literal "
                      f"b; ~x means x is false). Under the assignment {assign_txt}, decide whether every "
                      f"clause is satisfied; answer satisfied or falsified."),
            given=f"cnf {clauses_txt(clauses)}; {assign_txt}",
            goal="φ(m)",
            answer=answer,
        )
    enum = find_check(checks, "cnf_unsat_enum")
    clauses, names = enum["clauses"], enum["vars"]
    answer = old if old is not None else "unsat"
    return Ask(
        question=(f"A CNF formula over variables {','.join(names)} has clauses {clauses_txt(clauses)} "
                  f"(a|b means literal a OR literal b; ~x means x is false). Decide whether some "
                  f"assignment satisfies every clause; answer sat or unsat."),
        given=f"cnf {clauses_txt(clauses)}; vars={','.join(names)}",
        goal="φ satisfiable?",
        answer=answer,
    )


# 75.15 beside 75.7: resolution_step -- the question already names the
# resolvent's variable ("resolve pivot=x1: ..."), but asks for it, not its
# width, which is the certified answer (MISLEADING, M71 §6).
@sibling("75.15", "75.7", "VAL", inputs={"resolution_step": ("c1", "c2", "pivot")})
def _ask_75_15(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "resolution_step")
    pivot = c["pivot"]

    def lit_txt(var: int, pol: int) -> str:
        return ("" if pol else "~") + f"x{var}"

    c1_txt = "|".join(lit_txt(v, p) for v, p in c["c1"])
    c2_txt = "|".join(lit_txt(v, p) for v, p in c["c2"])
    width = int(_after_eq(old)) if old is not None else 0
    return Ask(
        question=(f"Clauses C1={c1_txt} and C2={c2_txt} share the pivot variable x{pivot} with opposite "
                  f"polarity in each. Their resolvent is R=(C1∖{{x{pivot} or ~x{pivot}}})∪(C2∖{{x{pivot} "
                  f"or ~x{pivot}}}), with duplicates removed. Find the number of literals in R."),
        given=f"resolve pivot=x{pivot}: {c1_txt} with {c2_txt}",
        goal="res(C₁,C₂)",
        answer=grp(width),
    )


# 75.16 beside 75.8: dfa_run + circuit_eval assembly -- final bit never asked.
@sibling("75.16", "75.8", "VAL", inputs={"dfa_run": ("states", "start", "accept", "delta", "word"),
                                          "circuit_eval": ("inputs", "gates")})
def _ask_75_16(checks, old: Optional[str]) -> Ask:
    dfa = find_check(checks, "dfa_run")
    circuit = find_check(checks, "circuit_eval")
    delta_txt = ";".join(f"{s}.{sym}>{t}" for s, sym, t in dfa["delta"])
    accept_txt = "|".join(dfa["accept"]) if dfa["accept"] else "none"
    word, start = dfa["word"], dfa["start"]

    def ref(r):
        return r if isinstance(r, str) else f"#{r}"

    def gate_txt(gate) -> str:
        if gate[0] == "NOT":
            return f"NOT({ref(gate[1])})"
        return f"{gate[0]}({ref(gate[1])},{ref(gate[2])})"

    gate_txt_all = ";".join(gate_txt(g) for g in circuit["gates"])
    m = int(circuit["inputs"].get("m", 0))
    bit = int(_after_eq(old)) if old is not None else 0
    return Ask(
        question=(f"A DFA has delta={delta_txt}, start={start}, accept={accept_txt}. Run it on "
                  f"word={word} to get a bit acc (1 if accepted, else 0). Feed acc and m={m} into gates "
                  f"{gate_txt_all} (#k refers to the k-th gate's output, 0-indexed). Find the last gate's "
                  f"output bit."),
        given=f"delta={delta_txt}, accept={accept_txt}, word={word}; post acc,m={m}: {gate_txt_all}",
        goal="out(C,x)",
        answer=grp(bit),
    )


# =============================================================================
# Stage 76 -- ODE / dynamics lite
# =============================================================================


# 76.9 beside 76.1: ode_exp_poly_check -- y'(x0) never asked (y0=C is
# certified redundantly by the op and dropped from the question, D-15).
@sibling("76.9", "76.1", "VAL", inputs={"ode_exp_poly_check": ("p_coeffs", "C", "x0")})
def _ask_76_9(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "ode_exp_poly_check")
    coeffs = c["p_coeffs"]
    const = _fs(c["C"])
    x0 = c["x0"]
    x0v = x0[0] if isinstance(x0, list) else x0
    poly_txt = _coeff_list(coeffs)
    value = Fraction(_after_eq(old)) if old is not None else Fraction(0)
    return Ask(
        question=(f"y=C·e^p(x) solves y'=p'(x)y. p has coefficients (ascending powers) {poly_txt}, with "
                  f"p({x0v})=0. Given C={const}, x0={x0v}. Find y'(x0)."),
        given=_m(f"p coeffs={poly_txt}, C={const}, x0={x0v}"),
        goal="y′(x₀)",
        answer=rat(value),
    )


# 76.10 beside 76.2: ode_linear_ic -- y(x0) never asked (x0 is always 0).
@sibling("76.10", "76.2", "VAL", inputs={"ode_linear_ic": ("b", "q_coeffs", "C")})
def _ask_76_10(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "ode_linear_ic")
    b, const = _fs(c["b"]), _fs(c["C"])
    q_txt = _coeff_list(c["q_coeffs"])
    value = Fraction(_after_eq(old)) if old is not None else Fraction(0)
    return Ask(
        question=(f"y satisfies y'+({b})y=r(x), where r=q′+({b})q for q with coefficients (ascending "
                  f"powers) {q_txt}, plus a homogeneous term C·e^(-({b})x) with C={const}. Given b={b}, "
                  f"q coeffs={q_txt}, C={const}. Find y(0)."),
        given=_m(f"y'+({b})y=r(x), q coeffs={q_txt}, C={const}, x0=0"),
        goal="y(x₀)",
        answer=rat(value),
    )


# 76.11 beside 76.3: affine_recurrence_solution -- fixed point never asked.
# x0 is disclosed even though x* does not depend on it: the shared renderer's
# derivation replays one recurrence step from x0 (c=x0-L, x1=...), so a
# question that omitted x0 would leave that step ungrounded -- the same
# question would then admit more than one trace depending on x0 alone.
@sibling("76.11", "76.3", "VAL", inputs={"affine_recurrence_solution": (
    "alpha_num", "alpha_den", "beta_num", "beta_den", "x0_num", "x0_den")})
def _ask_76_11(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "affine_recurrence_solution")
    alpha, beta, x0 = _flat_rat(c, "alpha"), _flat_rat(c, "beta"), _flat_rat(c, "x0")
    value = Fraction(_after_eq(old)) if old is not None else Fraction(0)
    return Ask(
        question=(f"A recurrence is x_(n+1)=({_fs(alpha)})x_n+({_fs(beta)}), with x_0={_fs(x0)}. It has "
                  f"a fixed point x* satisfying x*=({_fs(alpha)})x*+({_fs(beta)}) (independent of x0). "
                  f"Find x*."),
        given=_m(f"x_(n+1)=({_fs(alpha)})x_n+({_fs(beta)}), x0={_fs(x0)}"),
        goal="x*",
        answer=rat(value),
    )


def _class_txt(c1: str, c2: str, stable: bool) -> str:
    return f"{c1}{LABEL_SEP}{c2}{LABEL_SEP}{'stable' if stable else 'unstable'}"


# 76.12 beside 76.4: stability_1d + eigen_stability_gate -- neither the
# per-equilibrium class nor the system verdict is asked.
@sibling("76.12", "76.4", "VERD", inputs={"stability_1d": ("g_coeffs", "equilibria"),
                                           "eigen_stability_gate": ("eigs",)})
def _ask_76_12(checks, old: Optional[str]) -> Ask:
    stab = find_check(checks, "stability_1d")
    eig = find_check(checks, "eigen_stability_gate")
    g_txt = _coeff_list(stab["g_coeffs"])
    eq_txt = ",".join(_fs(p) for p in stab["equilibria"])
    eig_txt = ";".join(",".join(map(str, e)) for e in eig["eigs"])
    if old is not None:
        classes_part, sys_part = old.split(";")
        c1, c2 = classes_part[len("classes="):].split(",")
        stable = sys_part[len("sys="):] == "stable"
    else:
        c1 = c2 = "stable"
        stable = True
    return Ask(
        question=(f"A 1-D flow x'=g(x) has g with coefficients (ascending powers) {g_txt} and "
                  f"equilibria {eq_txt} (g(equilibrium)=0). Classify each equilibrium, in the order "
                  f"given, as stable, unstable or inconclusive by the sign of g' there. Separately, a "
                  f"linear system has eigenvalues {eig_txt} (each real, or [re_num,re_den,im_num,im_den] "
                  f"complex). Decide whether the system is asymptotically stable (every eigenvalue has "
                  f"negative real part); answer stable or unstable."),
        given=_m(f"g coeffs={g_txt}, equilibria={eq_txt}, eigs={eig_txt}"),
        goal="classes ∧ stable?",
        answer=_class_txt(c1, c2, stable),
    )


# 76.13 beside 76.5: stability_1d (phase line) -- the class list is never asked.
@sibling("76.13", "76.5", "VERD", inputs={"stability_1d": ("g_coeffs", "equilibria")})
def _ask_76_13(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "stability_1d")
    g_txt = _coeff_list(c["g_coeffs"])
    eq_txt = ",".join(_fs(p) for p in c["equilibria"])
    classes = _after_eq(old).split(",") if old is not None else ["stable"]
    return Ask(
        question=(f"A 1-D flow x'=g(x) has g with coefficients (ascending powers) {g_txt} and "
                  f"equilibria {eq_txt} (g(equilibrium)=0; a repeated equilibrium is listed once). "
                  f"Classify each, in the order given, as stable, unstable or inconclusive by the sign "
                  f"of g' there (inconclusive when g'=0, which also means the equilibrium is repeated)."),
        given=_m(f"phase line g coeffs={g_txt}, equilibria={eq_txt}"),
        goal="classes",
        answer=LABEL_SEP.join(classes),
    )


# 76.14 beside 76.6: matrix_power_2x2 -- x_t never asked.
@sibling("76.14", "76.6", "VAL", inputs={"matrix_power_2x2": ("m", "t", "x0")})
def _ask_76_14(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "matrix_power_2x2")
    m, t, x0 = c["m"], c["t"], c["x0"]
    m_txt = ";".join(",".join(_fs(v) for v in row) for row in m)
    x0_txt = ",".join(_fs(v) for v in x0)
    if old is not None:
        v0, v1 = (Fraction(part) for part in _after_eq(old).split(","))
    else:
        v0 = v1 = Fraction(0)
    return Ask(
        question=(f"A 2-vector evolves by x_(k+1)=M·x_k with M={m_txt} (rows), x_0=({x0_txt}). Find "
                  f"x_{t} as a list [first, second]."),
        given=_m(f"M={m_txt}, t={t}, x0={x0_txt}"),
        goal="M^t x₀",
        answer=_lst(v0, v1),
    )


# 76.15 beside 76.7: logistic_closed_form -- the closed form and the target C
# are both hidden.
@sibling("76.15", "76.7", "VAL", inputs={"logistic_closed_form": ("r", "K", "P0")})
def _ask_76_15(checks, old: Optional[str]) -> Ask:
    c = find_check(checks, "logistic_closed_form")
    rate, capacity, initial = _fs(Fraction(*c["r"])), _fs(Fraction(*c["K"])), _fs(Fraction(*c["P0"]))
    value = Fraction(_after_eq(old)) if old is not None else Fraction(0)
    return Ask(
        question=(f"A population follows P(t)=K/(1+C·e^(-rt)) with r={rate}, K={capacity}, P(0)={initial}. "
                  f"Find C."),
        given=_m(f"logistic r={rate}, K={capacity}, P0={initial}"),
        goal="C",
        answer=rat(value),
    )


# 76.16 beside 76.8: stability_1d + affine_recurrence_solution assembly -- both
# the fixed point and the class list are hidden.
@sibling("76.16", "76.8", "VV", inputs={"stability_1d": ("g_coeffs", "equilibria"),
                                         "affine_recurrence_solution": (
                                             "alpha_num", "alpha_den", "beta_num", "beta_den",
                                             "x0_num", "x0_den")})
def _ask_76_16(checks, old: Optional[str]) -> Ask:
    stab = find_check(checks, "stability_1d")
    rec = find_check(checks, "affine_recurrence_solution")
    g_txt = _coeff_list(stab["g_coeffs"])
    eq_txt = ",".join(_fs(p) for p in stab["equilibria"])
    alpha, beta, x0 = _flat_rat(rec, "alpha"), _flat_rat(rec, "beta"), _flat_rat(rec, "x0")
    if old is not None:
        l_part, classes_part = old.split(";")
        fixed = Fraction(_after_eq(l_part))
        c1, c2 = classes_part[len("classes="):].split(",")
    else:
        fixed = Fraction(0)
        c1 = c2 = "stable"
    return Ask(
        question=(f"A flow x'=g(x) has g with coefficients (ascending powers) {g_txt} and equilibria "
                  f"{eq_txt} (g(equilibrium)=0). A separate map is x_(n+1)=({_fs(alpha)})x_n+({_fs(beta)}), "
                  f"with x_0={_fs(x0)} and fixed point x* satisfying x*=({_fs(alpha)})x*+({_fs(beta)}) "
                  f"(independent of x0). Find the map's fixed point x*, and classify each of the flow's "
                  f"equilibria, in the order given, as stable, unstable or inconclusive by the sign of g' "
                  f"there."),
        given=_m(f"flow g coeffs={g_txt}, equilibria={eq_txt}; "
                 f"map x_(n+1)=({_fs(alpha)})x_n+({_fs(beta)}), x0={_fs(x0)}"),
        goal="x* ∧ classes",
        answer=f"{rat(fixed)}{LABEL_SEP}{c1}{LABEL_SEP}{c2}",
    )
