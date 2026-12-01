"""Stage 35 finite sets, relations, maps, graph, and DFA generators.

Rewritten under the 2026-07-19 teens-band trace grammar
(.agents/notes/archived/ai-notes/07-19-2026/Teens-Trace-Grammar/band_C/F35-discrete-structures.md):

- Carriers/relations/maps are SAMPLED (|D|<=5); verdict lanes build POSITIVE
  instances by closure and NEGATIVE ones by deleting/adding one pair — the
  deleted/added pair IS the witness the trace exhibits, so verdicts are ~50/50
  and informative (old lanes were near-constant).
- Traces SHOW the enumeration (set ops, per-element map images, predicate
  witnesses, DFA transitions one per step, handshake / inclusion-exclusion
  checks); the verifier b64 blob is gone (→ ``Problem.cert_payload``).
- Answers use clean brace-free renderers shared with the oracle (no JSON quotes).

Every trace carries a ``route:`` tactic atom; the question states all data.
"""

from __future__ import annotations

import base64
import json
import random
from dataclasses import dataclass
from typing import Callable, Optional

from olympiad_data.generators.trace_ops_assembly import append_two_leaf as _two_leaf
from olympiad_data.core.exact_finite import (
    cartesian_product,
    compose_maps,
    cover_relations,
    dfa_run,
    graph_connected,
    graph_degrees,
    image_set,
    inverse_map,
    is_antisymmetric,
    is_partition,
    is_reflexive,
    is_surjective,
    is_symmetric,
    is_total_map,
    is_transitive,
    reflexive_closure,
    render_list,
    render_map,
    render_rel,
    sorted_unique,
    transitive_closure,
)
from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_dsl import Trace

__all__: list[str] = []

_CASE_TYPES = ("edge", "zero", "full", "boundary", "wide")
_EDGE_WEIGHT = 0.15
_ALPHA = "abcde"


def _payload(data: dict) -> str:
    raw = json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "b64:" + base64.urlsafe_b64encode(raw).decode("ascii")


def _subset(rng, n, pool=_ALPHA):
    return sorted(rng.sample(pool, n))


def _spin(q_core, surface, title, lane, rng):
    subject = title[:1].lower() + title[1:]
    variants = [
        f"{q_core} Data: {surface}.",
        f"{title}. {q_core} Given {surface}.",
        f"Decide this {subject}. Values: {surface}.",
        f"{q_core} Here {surface}.",
        f"Enumerate the finite structure. {q_core} Data: {surface}.",
        f"Task ({subject}): {q_core} Setup: {surface}.",
        f"{q_core} Use the stated carrier: {surface}.",
        f"Certify by enumeration. {q_core} Inputs: {surface}.",
    ]
    if lane == "edge":
        variants += [f"Edge case — {q_core} Check: {surface}.", f"Degenerate {subject}: {q_core} Data: {surface}."]
    return rng.choice(variants)


def _mapstr(m):
    return "(" + ",".join(f"{k}↦{m[k]}" for k in sorted(m, key=str)) + ")"


# --------------------------------------------------------------------------
def _b_set_ops(lane, rng):  # 35.1
    L = _subset(rng, rng.randint(2, 4))
    R = _subset(rng, rng.randint(2, 4))
    union = list(sorted_unique(L + R))
    inter = sorted(set(L) & set(R))
    diff = sorted(set(L) - set(R))
    surface = f"L={render_list(L)}, R={render_list(R)}"
    ans = f"union={render_list(union)};intersection={render_list(inter)};difference={render_list(diff)}"
    data = {"family": "set_operations", "left": L, "right": R}

    def steps(qs):
        return (Trace(qs).given(surface).goal("L∪R, L∩R, L∖R").route("set_ops")
                .eval(f"L∪R={render_list(union)}")
                .eval(f"L∩R={render_list(inter)}")
                .eval(f"L∖R={render_list(diff)}")
                .check(f"|L∪R|={len(union)}={len(L)}+{len(R)}−{len(inter)} ✓")
                .answer(ans).build())
    return "Compute the union, intersection, and difference of the finite sets.", surface, ans, data, steps


def _b_cartesian(lane, rng):  # 35.2
    L = _subset(rng, rng.randint(1, 3))
    R = _subset(rng, rng.randint(1, 3), "xyz")
    prod = list(cartesian_product(L, R))
    if rng.random() < 0.5:  # subset
        k = rng.randint(1, len(prod))
        rel = [list(p) for p in rng.sample(prod, k)]
        outside = None
    else:  # add an outside pair
        k = rng.randint(0, len(prod))
        rel = [list(p) for p in rng.sample(prod, k)]
        outside = [rng.choice(L), "w"]  # 'w' not in R
        rel.append(outside)
    is_sub = set(map(tuple, rel)).issubset(set(prod))
    surface = f"L={render_list(L)}, R={render_list(R)}, S={render_rel(rel)}"
    ans = f"product_size={len(prod)};relation_subset={'true' if is_sub else 'false'}"
    data = {"family": "cartesian_relation", "left": L, "right": R, "relation": rel}

    def steps(qs):
        t = Trace(qs).given(surface).goal("|L×R|, S⊆L×R?").route("cartesian")
        t.eval(f"|L×R|={len(L)}·{len(R)}={len(prod)}")
        if is_sub:
            t.qed(f"every pair of S ∈ L×R → subset")
        else:
            t.wit(f"{tuple(outside)}∈S, ∉L×R")
            t.check(f"S⊄L×R ✓")
        return t.answer(ans).build()
    return "Give |L×R| and whether S⊆L×R.", surface, ans, data, steps


def _b_total_map(lane, rng):  # 35.3
    dom = _subset(rng, rng.randint(2, 3))
    cod = ["0", "1", "2"][: rng.randint(2, 3)]
    total = rng.random() < 0.5
    mapping = {x: rng.choice(cod) for x in dom}
    missing = None
    if not total:
        missing = rng.choice(dom)
        del mapping[missing]
    ok = is_total_map(dom, cod, mapping)
    ans = "total_map" if ok else "not_total_map"
    surface = f"dom={render_list(dom)}, cod={render_list(cod)}, f={_mapstr(mapping)}"
    data = {"family": "total_map", "domain": dom, "codomain": cod, "mapping": mapping}

    def steps(qs):
        t = Trace(qs).given(surface).goal("f total?").route("total_map")
        if ok:
            t.eval(f"dom(f)={render_list(sorted(mapping))}={render_list(dom)}")
            t.qed("f total ✓")
        else:
            t.wit(f"{missing}∈dom, f({missing}) undefined")
            t.check("f not total ✓")
        return t.answer(ans).build()
    return "Is f a total map dom→cod?", surface, ans, data, steps


def _b_map_classification(lane, rng):  # 35.4
    dom = _subset(rng, rng.randint(2, 3))
    cod = ["0", "1", "2"][: rng.randint(2, 3)]
    mapping = {x: rng.choice(cod) for x in dom}
    image = list(image_set(mapping))
    inj = len(image) == len(mapping)
    surj = is_surjective(cod, mapping)
    bij = inj and surj
    ans = f"injective={'true' if inj else 'false'};surjective={'true' if surj else 'false'};bijective={'true' if bij else 'false'}"
    surface = f"f={_mapstr(mapping)}, cod={render_list(cod)}"
    data = {"family": "map_classification", "domain": dom, "codomain": cod, "mapping": mapping}

    def steps(qs):
        t = Trace(qs).given(surface).goal("inj? surj? bij?").route("classify_map")
        if not inj:
            a, b = next((a, b) for i, a in enumerate(dom) for b in dom[i + 1:] if mapping[a] == mapping[b])
            t.wit(f"f({a})={mapping[a]}=f({b}), {a}≠{b} → ¬inj")
        t.eval(f"ran(f)={render_list(image)}")
        if not surj:
            miss = next(c for c in cod if c not in image)
            t.wit(f"{miss}∉ran(f) → ¬surj")
        t.check(f"|ran|={len(image)} ✓")
        return t.answer(ans).build()
    return "Classify f as injective / surjective / bijective.", surface, ans, data, steps


def _b_composition_inverse(lane, rng):  # 35.5
    dom = _subset(rng, 2)
    mid = ["0", "1"]
    injective = rng.random() < 0.6
    if injective:
        f = {dom[0]: mid[0], dom[1]: mid[1]}
    else:
        f = {dom[0]: mid[0], dom[1]: mid[0]}
    g = {mid[0]: "x", mid[1]: "y"}
    comp = compose_maps(f, g)
    inv = inverse_map(f)
    inv_str = render_map(inv) if inv is not None else "undefined"
    ans = f"composition={render_map(comp)};inverse={inv_str}"
    surface = f"f={_mapstr(f)}, g={_mapstr(g)}"
    data = {"family": "composition_inverse", "first": f, "second": g}

    def steps(qs):
        t = Trace(qs).given(surface).goal("g∘f, f⁻¹").route("compose")
        for x in dom:
            t.eval(f"g(f({x}))=g({f[x]})={g[f[x]]}")
        if inv is not None:
            t.gate("f injective ✓ → f⁻¹ exists")
            t.check(f"f⁻¹(f({dom[0]}))={dom[0]} ✓")
        else:
            t.wit(f"f({dom[0]})={f[dom[0]]}=f({dom[1]}) → f⁻¹ undefined")
            t.check("f not injective ✓")
        return t.answer(ans).build()
    return "Compute g∘f and f⁻¹ (or state f⁻¹ undefined).", surface, ans, data, steps


def _pos_equiv(rng, dom):
    # random partition -> full equivalence relation
    blocks = []
    remaining = list(dom)
    rng.shuffle(remaining)
    while remaining:
        k = rng.randint(1, len(remaining))
        blocks.append(sorted(remaining[:k]))
        remaining = remaining[k:]
    rel = [[x, y] for blk in blocks for x in blk for y in blk]
    return sorted(map(tuple, rel))


def _b_equivalence(lane, rng):  # 35.6
    dom = _subset(rng, rng.randint(2, 3))
    rel = [list(p) for p in _pos_equiv(rng, dom)]
    positive = rng.random() < 0.5
    witness = None
    if not positive:
        offdiag = [p for p in rel if p[0] != p[1]]
        if offdiag:
            drop = rng.choice(offdiag)
            rel = [p for p in rel if p != drop]
            witness = (drop[1], drop[0])  # (y,x)∈R but (x,y)∉R now
        else:
            # All-singleton diagonal (no off-diagonal pair to drop, ~1/3 of draws):
            # add one asymmetric cross pair to break symmetry, so this stays a
            # genuine negative instead of reverting to positive (was the source of
            # the 67% equivalence_relation skew).
            x, y = rng.sample(dom, 2)
            rel.append([x, y])
            witness = (x, y)  # (x,y)∈R but (y,x)∉R
    refl = is_reflexive(dom, rel)
    sym = is_symmetric(rel)
    trans = is_transitive(rel)
    ok = refl and sym and trans
    ans = "equivalence_relation" if ok else "not_equivalence_relation"
    surface = f"D={render_list(dom)}, R={render_rel(rel)}"
    data = {"family": "equivalence_relation", "domain": dom, "relation": rel}

    def steps(qs):
        t = Trace(qs).given(surface).goal("refl ∧ sym ∧ trans?").route("equivalence")
        if ok:
            t.eval(f"diag⊆R → refl ✓")
            t.qed("refl, sym, trans hold")
        elif not sym and witness:
            t.wit(f"{witness}∈R, {(witness[1], witness[0])}∉R → ¬sym")
            t.check(f"sym fails ✓")
        else:
            t.wit("closure pair missing → ¬trans")
            t.check("trans fails ✓")
        return t.answer(ans).build()
    return "Is R an equivalence relation on D?", surface, ans, data, steps


def _b_partition(lane, rng):  # 35.7
    dom = _subset(rng, rng.randint(3, 4))
    # positive: random partition
    rem = list(dom)
    rng.shuffle(rem)
    blocks = []
    while rem:
        k = rng.randint(1, len(rem))
        blocks.append(sorted(rem[:k]))
        rem = rem[k:]
    kind = rng.random()
    problem = None
    if kind < 0.5 and len(dom) >= 2:  # break it
        if rng.random() < 0.5 and len(blocks) >= 1:  # overlap
            e = rng.choice(dom)
            b2 = [b for b in blocks if e not in b]
            if b2:
                rng.choice(b2).append(e)
                problem = ("overlap", e)
        if problem is None:  # missing element
            e = rng.choice(dom)
            for b in blocks:
                if e in b:
                    b.remove(e)
            blocks = [b for b in blocks if b]
            problem = ("missing", e)
    blocks = [sorted(b) for b in blocks]
    ok = is_partition(dom, blocks)
    ans = "partition" if ok else "not_partition"
    surface = f"D={render_list(dom)}, B={render_rel([]) if not blocks else '[' + ','.join(render_list(b) for b in blocks) + ']'}"
    data = {"family": "partition", "domain": dom, "blocks": blocks}

    def steps(qs):
        t = Trace(qs).given(surface).goal("disjoint cover of D?").route("partition")
        if ok:
            t.eval(f"∪blocks={render_list(sorted(x for b in blocks for x in b))}={render_list(dom)}")
            t.qed("disjoint ∧ cover")
        elif problem and problem[0] == "overlap":
            t.wit(f"{problem[1]} in two blocks → overlap")
            t.check("not disjoint ✓")
        else:
            t.wit(f"{problem[1]}∉∪blocks → not cover")
            t.check("cover fails ✓")
        return t.answer(ans).build()
    return "Do the blocks B partition D (disjoint cover)?", surface, ans, data, steps


def _poset_width(dom, rel):
    """Max antichain size (Dilworth width): the largest set of elements that
    are ALL pairwise incomparable. width=1 means the poset is a total order
    (a chain, every pair comparable); width>=2 means it genuinely branches.
    Brute-force over subsets is fine at |D|<=4 (<=16 subsets, <=4 elements
    each). Returns (width, one witnessing antichain of that size)."""
    relset = {tuple(p) for p in rel}

    def comparable(x, y):
        return (x, y) in relset or (y, x) in relset

    n = len(dom)
    best_w, best_ex = (1, [dom[0]]) if dom else (0, [])
    for mask in range(1, 1 << n):
        elems = [dom[i] for i in range(n) if mask & (1 << i)]
        if len(elems) <= best_w:
            continue
        if all(not comparable(elems[i], elems[j]) for i in range(len(elems)) for j in range(i + 1, len(elems))):
            best_w, best_ex = len(elems), elems
    return best_w, best_ex


def _b_partial_order(lane, rng):  # 35.8
    # WAS: R was ALWAYS the full total-order chain over a sorted dom -- the
    # "positive" branch never produced a genuinely PARTIAL (non-total, some
    # pair incomparable) structure, and the negative branch always broke the
    # same two smallest elements. Instance space was domain-choice x pos/neg
    # <= 40 total configurations, measured 40/400 distinct data segments over
    # 400 draws -- an extreme collapse, and a coverage gap (a model shown only
    # chains never learns what "not comparable" looks like). Replaced below
    # with a target-width-first construction (see the next comment block);
    # the negative branch varies WHICH invariant breaks (antisymmetry, by
    # reversing a random comparable pair; or transitivity, for |D|>=3, by
    # deleting a forced a<=c edge) -- the trace reports whichever is
    # ACTUALLY false, recomputed, not assumed.
    n = rng.randint(2, 4)
    dom = _subset(rng, n)
    # Decide the poset's WIDTH (max antichain size) FIRST, uniformly over the
    # feasible [1,n], THEN construct an instance realizing it -- an
    # unconstrained random 2D product order let width fall out however it
    # fell, and it was badly skewed conditioned on |D| (directly countable in
    # the question): |D|=3 positive gave width=2 at 56%, |D|=4 gave 71%, both
    # real >=50% single-slot shortcuts. A disjoint union of `width` totally
    # ordered chains has EXACTLY that max antichain by construction: split
    # dom into `width` nonempty groups, total-order each group internally, no
    # relation across groups (elements of different groups are pairwise
    # incomparable by construction, so one element per group is a maximum
    # antichain, and no larger one exists since each group contributes <=1).
    width_target = rng.randint(1, n)
    shuffled = list(dom)
    rng.shuffle(shuffled)
    cuts = sorted(rng.sample(range(1, n), width_target - 1)) if width_target > 1 else []
    groups, start = [], 0
    for cut in (*cuts, n):
        groups.append(sorted(shuffled[start:cut]))
        start = cut
    rel = [[x, x] for x in dom]
    for group in groups:
        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                rel.append([group[i], group[j]])
    positive = rng.random() < 0.5
    if not positive:
        triples = [(a, b, c) for a in dom for b in dom for c in dom
                   if a != b and b != c and a != c and [a, b] in rel and [b, c] in rel and [a, c] in rel]
        offdiag = [p for p in rel if p[0] != p[1]]
        if triples and (not offdiag or rng.random() < 0.5):
            a, b, c = rng.choice(triples)
            rel = [p for p in rel if p != [a, c]]
        elif offdiag:
            x, y = rng.choice(offdiag)
            rel.append([y, x])
        else:
            # Genuine antichain (no comparable off-diagonal pair at all --
            # only reachable now that incomparability is real, e.g. |D|=2
            # with a diagonal point pair): force both directions between two
            # elements, a direct antisymmetry violation.
            x, y = rng.sample(dom, 2)
            rel.append([x, y])
            rel.append([y, x])
    refl = is_reflexive(dom, rel)
    anti = is_antisymmetric(rel)
    trans = is_transitive(rel)
    ok = refl and anti and trans
    rel = sorted(map(list, {tuple(p) for p in rel}))
    # verdict+witness: "partial_order"/"not_partial_order" alone is one bit
    # (a coin flip scores ~50%; gen_em/final_answer_exactness can't tell
    # reasoning from luck on a 1-bit target). Both branches now carry the
    # quantity that ACTUALLY decided the verdict, recomputed here (not
    # assumed from which mutation branch fired above): the poset's width
    # (max antichain -- the very feature this fix stopped collapsing to 1)
    # when it holds, or which invariant is false and its witness when not.
    if ok:
        width, antichain = _poset_width(dom, rel)
        ans = f"partial_order,width={width}"
    elif not anti:
        wx, wy = next((a, b) for a in dom for b in dom if a != b and [a, b] in rel and [b, a] in rel)
        ans = f"not_partial_order,fails=antisymmetry@({wx},{wy})"
    else:
        wa, wb, wc = next((a, b, c) for a in dom for b in dom for c in dom
                           if a != b and b != c and [a, b] in rel and [b, c] in rel and [a, c] not in rel)
        ans = f"not_partial_order,fails=transitivity@({wa},{wc})"
    surface = f"D={render_list(dom)}, R={render_rel(rel)}"
    data = {"family": "partial_order", "domain": dom, "relation": rel}

    def steps(qs):
        t = Trace(qs).given(surface).goal("refl ∧ antisym ∧ trans?").route("partial_order")
        if ok:
            t.eval("diag⊆R → refl ✓")
            t.eval(f"antichain={render_list(antichain)} pairwise incomparable")
            t.check(f"refl, antisym, trans hold, width={width} ✓")
        elif not anti:
            t.wit(f"({wx},{wy})∈R ∧ ({wy},{wx})∈R, {wx}≠{wy} → ¬antisym")
            t.check(f"antisym fails, wit=({wx},{wy}) ✓")
        else:
            t.wit(f"({wa},{wb})∈R ∧ ({wb},{wc})∈R, ({wa},{wc})∉R → ¬trans")
            t.check(f"trans fails, wit=({wa},{wc}) ✓")
        return t.answer(ans).build()
    return "Is R a partial order on D?", surface, ans, data, steps


def _b_hasse(lane, rng):  # 35.9
    dom = _subset(rng, rng.randint(3, 3))
    order = sorted(dom)
    rel = [[x, x] for x in dom]
    for i in range(len(order)):
        for j in range(i + 1, len(order)):
            rel.append([order[i], order[j]])
    covers = list(cover_relations(dom, rel))
    ans = f"covers={render_rel(covers)}"
    surface = f"D={render_list(dom)}, R={render_rel(sorted(map(tuple, rel)))}"
    data = {"family": "hasse_covers", "domain": dom, "relation": rel}
    a, b, c = order

    def steps(qs):
        return (Trace(qs).given(surface).goal("cover relations").route("hasse")
                .wit(f"({a},{c}) via {b} → not cover")
                .eval(f"covers={render_rel(covers)}")
                .check(f"|covers|={len(covers)} ✓")
                .answer(ans).build())
    return "Recover the cover relations (Hasse diagram) of the poset.", surface, ans, data, steps


def _b_closures(lane, rng):  # 35.10
    dom = _subset(rng, rng.randint(3, 3))
    order = sorted(dom)
    rel = [[order[0], order[1]], [order[1], order[2]]]
    refl = list(reflexive_closure(dom, rel))
    trans = list(transitive_closure(rel))
    ans = f"reflexive={render_rel(refl)};transitive={render_rel(trans)}"
    surface = f"D={render_list(dom)}, R={render_rel(rel)}"
    data = {"family": "closures", "domain": dom, "relation": rel}
    a, b, c = order

    def steps(qs):
        return (Trace(qs).given(surface).goal("refl(R), trans(R)").route("closure")
                .eval(f"refl(R)=R+diag={render_rel(refl)}")
                .eval(f"({a},{b})+({b},{c}) → ({a},{c})")
                .eval(f"trans(R)={render_rel(trans)}")
                .check(f"({a},{c})∈trans ✓")
                .answer(ans).build())
    return "Compute the reflexive and transitive closures of R.", surface, ans, data, steps


def _b_graph(lane, rng):  # 35.11
    V = _subset(rng, rng.randint(3, 4))
    possible = [(V[i], V[j]) for i in range(len(V)) for j in range(i + 1, len(V))]
    k = rng.randint(1, len(possible))
    E = [list(e) for e in rng.sample(possible, k)]
    deg = graph_degrees(V, E)
    conn = graph_connected(V, E)
    ans = f"degrees={render_map(deg)};connected={'true' if conn else 'false'}"
    surface = f"V={render_list(V)}, E={render_rel(E)}"
    data = {"family": "graph_basics", "vertices": V, "edges": E}

    def steps(qs):
        t = Trace(qs).given(surface).goal("degrees, connected?").route("graph")
        t.eval(f"deg={render_map(deg)}")
        t.check(f"Σdeg={sum(deg.values())}=2·{len(E)} ✓")
        if not conn:
            # reachable set from V[0]
            seen = {V[0]}
            changed = True
            while changed:
                changed = False
                for a, b in E:
                    if a in seen and b not in seen:
                        seen.add(b); changed = True
                    if b in seen and a not in seen:
                        seen.add(a); changed = True
            miss = next(v for v in V if v not in seen)
            t.wit(f"{miss}∉reach({V[0]}) → ¬connected")
        else:
            t.eval(f"reach({V[0]})={render_list(V)} → connected")
        return t.answer(ans).build()
    return "Compute vertex degrees and decide connectivity.", surface, ans, data, steps


def _b_dfa(lane, rng):  # 35.12
    states = ["S", "A"] if rng.random() < 0.5 else ["S", "A", "B"]
    trans = {s: {sym: rng.choice(states) for sym in "01"} for s in states}
    start = "S"
    accept = sorted(rng.sample(states, rng.randint(1, len(states))))
    wlen = rng.randint(2, 4)
    word = "".join(rng.choice("01") for _ in range(wlen))
    final, accepted = dfa_run(start=start, accept=accept, transitions=trans, word=word)
    ans = f"state={final};accepted={'true' if accepted else 'false'}"
    tdisp = ", ".join(f"δ({s},{sym})={trans[s][sym]}" for s in states for sym in "01")
    surface = f"{tdisp}; start={start}, accept={render_list(accept)}, w={word}"
    data = {"family": "dfa", "start": start, "accept": accept, "transitions": trans, "word": word}

    def steps(qs):
        t = Trace(qs).given(surface).goal("final state, accepted?").route("dfa")
        cur = start
        for sym in word:
            nxt = trans[cur][sym]
            t.eval(f"{cur} −{sym}→ {nxt}")
            cur = nxt
        mark = "✓" if accepted else "✗"
        t.check(f"{final}{'∈' if accepted else '∉'}accept={render_list(accept)} {mark}")
        return t.answer(ans).build()
    return "Run the DFA on w and report the final state and acceptance.", surface, ans, data, steps


def _b_assembly(lane, rng):  # 35.13 GENUINE 2-leaf: injectivity + surjectivity
    dom = _subset(rng, rng.randint(2, 3))
    cod = ["0", "1", "2"][: rng.randint(2, 3)]
    mapping = {x: rng.choice(cod) for x in dom}
    image = list(image_set(mapping))
    inj = len(image) == len(mapping)
    surj = is_surjective(cod, mapping)
    ans = f"injective={'true' if inj else 'false'};surjective={'true' if surj else 'false'};bijective={'true' if inj and surj else 'false'}"
    surface = f"f={_mapstr(mapping)}, cod={render_list(cod)}"
    data = {"family": "disc_assembly", "domain": dom, "codomain": cod, "mapping": mapping,
            "leaves": ["L_i", "L_s"], "answer": ans}

    def steps(qs):
        t = Trace(qs, max_lines=11).given(surface).goal("inj, surj, bij of f").route("assembly")
        return _two_leaf(
            t, "L_i", f"|ran(f)|={len(image)} vs |dom|={len(mapping)} → inj={'true' if inj else 'false'}",
            "L_s", f"ran(f)={render_list(image)} vs cod → surj={'true' if surj else 'false'}",
            "disc_injective", "disc_surjective", ans)
    return "Assemble the injectivity and surjectivity of the finite map f.", surface, ans, data, steps


@dataclass(frozen=True, slots=True)
class _Spec:
    stage: str
    registry: str
    class_name: str
    title: str
    problem_type: str
    builder: Callable


class _Stage35Base(ProblemGenerator):
    _spec: _Spec

    @property
    def stage(self) -> str:
        return self._spec.stage

    @property
    def domain(self) -> Domain:
        return Domain.COMBINATORICS

    @property
    def problem_types(self) -> list[str]:
        return [self._spec.problem_type, *_CASE_TYPES]

    def generate_reasoning(self, problem_data):
        return ()

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0,
                 *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        if problem_type is None:
            lane = "edge" if rng.random() < _EDGE_WEIGHT else "standard"
        elif problem_type in _CASE_TYPES:
            lane = "edge"
        elif problem_type == self._spec.problem_type:
            lane = "standard"
        else:
            raise ValueError(f"unsupported problem_type {problem_type!r}; expected {self.problem_types!r}")
        q_core, surface, answer, data, steps_fn = self._spec.builder(lane, rng)
        question = _spin(q_core, surface, self._spec.title, lane, rng)
        steps = steps_fn(question)
        payload = _payload({**data, "answer": answer, "stage": self._spec.stage})
        return Problem(
            question_template=question,
            steps=steps,
            answer=answer,
            stage=self._spec.stage,
            domain=Domain.COMBINATORICS,
            problem_type=self._spec.problem_type,
            difficulty=difficulty,
            symbolic_answer=answer,
            cert_payload=payload,
        )


_SPECS = (
    _Spec("35.1", "discrete_structures_35_1", "SetOperationsGenerator", "set operations", "set_operations", _b_set_ops),
    _Spec("35.2", "discrete_structures_35_2", "CartesianRelationGenerator", "Cartesian products and relations", "cartesian_relations", _b_cartesian),
    _Spec("35.3", "discrete_structures_35_3", "FiniteMapGenerator", "functions as finite maps", "finite_maps", _b_total_map),
    _Spec("35.4", "discrete_structures_35_4", "MapClassificationGenerator", "injective surjective bijective", "map_classification", _b_map_classification),
    _Spec("35.5", "discrete_structures_35_5", "CompositionInverseGenerator", "composition and inverse", "composition_inverse", _b_composition_inverse),
    _Spec("35.6", "discrete_structures_35_6", "EquivalenceRelationGenerator", "equivalence relations", "equivalence_relations", _b_equivalence),
    _Spec("35.7", "discrete_structures_35_7", "PartitionGenerator", "equivalence classes and partitions", "partitions", _b_partition),
    _Spec("35.8", "discrete_structures_35_8", "PartialOrderGenerator", "partial orders", "partial_orders", _b_partial_order),
    _Spec("35.9", "discrete_structures_35_9", "HasseDiagramGenerator", "Hasse diagram lite", "hasse_diagram_lite", _b_hasse),
    _Spec("35.10", "discrete_structures_35_10", "ClosureOperationsGenerator", "closure operations", "closure_operations", _b_closures),
    _Spec("35.11", "discrete_structures_35_11", "GraphBasicsGenerator", "graph basics", "graph_basics", _b_graph),
    _Spec("35.12", "discrete_structures_35_12", "DfaLiteGenerator", "finite automata lite", "finite_automata_lite", _b_dfa),
    _Spec("35.13", "discrete_structures_35_13", "DiscreteStructuresAssemblyGenerator", "discrete structures assembly", "discrete_structures_proof_assembly", _b_assembly),
)


def _register(spec: _Spec) -> None:
    cls = type(
        spec.class_name,
        (_Stage35Base,),
        {"__module__": __name__, "_spec": spec, "__doc__": f"Generator for {spec.stage}: {spec.title}."},
    )
    globals()[spec.class_name] = GeneratorRegistry.register(spec.registry)(cls)
    __all__.append(spec.class_name)


for _spec in _SPECS:
    _register(_spec)
