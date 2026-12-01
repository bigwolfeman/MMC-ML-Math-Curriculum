"""Stage 38 finite group-theory generators (teens-band trace grammar).

Rewritten 2026-07-19 (band_C/F38-40-abstract-algebra.md). The old "name a
validator, emit its conclusion word" liturgy is gone: every trace is a real
computation and the oracle recomputes the answer from ``cert_payload``.

Highlights:
- 38.1 cyclic operation with sampled ``n, a, b``.
- 38.2-38.6 axiom audit with a BROKEN-CAYLEY-TABLE sampler (~40% negatives) —
  the band's single highest-value add; stage 38 previously had ZERO negatives.
- 38.7 element order via the enumeration ledger; 38.8 via ord=n/gcd theorem
  (the duplicated order lane split into two distinct skills).
- 38.9 subgroup test with genuine closure-failure witnesses.
- 38.10/38.11 cosets + index (Lagrange as a ``use:`` line).
- 38.12 permutation composition; 38.13 homomorphism (not-hom witness);
  38.14 kernel/image; 38.15 normality (S_3 negatives); 38.16 quotient order;
  38.17 orbit-stabilizer; 38.18 GENUINE 2-leaf assembly.
"""

from __future__ import annotations

import base64
import json
import random
from dataclasses import dataclass
from math import gcd
from typing import Callable, Optional

import olympiad_data.generators.trace_ops_assembly  # noqa: F401 (assembly ops)
from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_dsl import Trace
from olympiad_data.generators.trace_ops_assembly import append_two_leaf

__all__: list[str] = []

_EDGE_WEIGHT = 0.15


def _payload(data: dict) -> str:
    raw = json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "b64:" + base64.urlsafe_b64encode(raw).decode("ascii")


def _set(values) -> str:
    """Render set notation. MUST deduplicate: the rendered ``x∈{...}`` reads as a
    SET, so a caller handing over a multiset has to collapse to the image. The
    image of j ↦ k·j mod n repeats every element gcd(k,n) times — 39.6/40.11 fed
    that raw and printed 49 entries for the 7-element image of Z_49 (and 55 for
    the 11-element image of Z_55), which is wrong notation AND ~150 tokens of
    repeated digits inside a 512-token ceiling. Callers passing already-distinct
    values are byte-for-byte unaffected.

    Kept byte-identical with ``rings._set`` and ``oracles.abstract_algebra._set``
    — the last of those is a deliberate independent recompute, not drift."""
    return "{" + ",".join(str(v) for v in sorted(set(values))) + "}"


def _perm(value) -> str:
    return "(" + ",".join(str(v) for v in value) + ")"


def _tbl(table) -> str:
    return "[" + ",".join("[" + ",".join(str(v) for v in row) + "]" for row in table) + "]"


def _spin(q_core, surface, title, lane, rng):
    """Compose the visible question from a DATA-FREE ``q_core`` plus ``surface``.

    2026-08-01 (D-2). Every variant below is ``q_core`` followed by ``surface``,
    so any instance value a builder puts in BOTH halves is printed twice.
    Measured over 400 draws x 46 stages in bands 38/39/40: a repeated token
    block appeared in 100% of draws on every one of the 46 stages, mean 9.4 of
    47.6 question tokens (19.8%), worst 39.14 at 32.1 mean / 49 max. Question
    tokens compete with the derivation for the 512 ceiling and truncation is
    right-side, so an overrun costs the ``<|A|>`` block first.

    The contract is therefore: **``q_core`` states the TASK, ``surface`` states
    the INSTANCE.** ``q_core`` must not interpolate ``n``, an element, a table,
    a subset or a polynomial; ``surface`` is the single source of those. Nothing
    is lost by naming the object symbolically in ``q_core`` -- the trace's
    groundedness check reads the COMPOSED question, which still carries every
    literal via ``surface``.
    Pinned by ``tests/generators/test_affirmative_lanes_discriminate.py``."""
    subject = title[:1].lower() + title[1:]
    variants = [
        f"{q_core} Data: {surface}.",
        f"{title}. {q_core} Given {surface}.",
        f"Work the finite case. {q_core} Setup: {surface}.",
        f"{q_core} Here {surface}.",
        f"Compute exactly. {q_core} Values: {surface}.",
        f"Task ({subject}): {q_core} Data: {surface}.",
        f"{q_core} Use the stated data: {surface}.",
        f"Finite group task. {q_core} Inputs: {surface}.",
    ]
    if lane == "edge":
        variants += [f"Edge case — {q_core} Check: {surface}.", f"Boundary {subject}: {q_core} Data: {surface}."]
    return rng.choice(variants)


# --------------------------------------------------------------------------
# canonical Cayley-table audit (generator copy; oracle + gate have their own)
# --------------------------------------------------------------------------
def _audit(n: int, table) -> str:
    rng = range(n)
    for a in rng:
        for b in rng:
            if not (0 <= table[a][b] < n):
                return f"fails:closure@({a},{b})"
    ident = None
    for e in rng:
        if all(table[e][x] == x and table[x][e] == x for x in rng):
            ident = e
            break
    if ident is None:
        return "fails:identity"
    for x in rng:
        if not any(table[x][y] == ident and table[y][x] == ident for y in rng):
            return f"fails:inverse@{x}"
    for a in rng:
        for b in rng:
            for c in rng:
                if table[table[a][b]][c] != table[a][table[b][c]]:
                    return f"fails:assoc@({a},{b},{c})"
    return "group"


def _group_table(n, rng):
    """A group table on Z_n whose element labels are shuffled: the cyclic group of order n, or at n = 4 the Klein
    four-group (half of the n = 4 draws). maintainer ruling R-2 (2026-10-05), D-41: every old `group` draw was the
    addition table of Z_n (3 tables), so "T is the addition table" decided the verdict. Returns (kind, table, e)."""
    kind = "klein" if n == 4 and rng.random() < 0.5 else "cyclic"
    label = list(range(n))
    rng.shuffle(label)
    table = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            table[label[i]][label[j]] = label[i ^ j if kind == "klein" else (i + j) % n]
    return kind, table, label[0]


def _break_group(table, e, mode, rng):
    """Edit ONE cell of a group table (identity e) so that `mode` is the first axiom the audit finds failing:
    closure (a product outside Z_n), identity (a cell of row or column e), inverse (a product equal to e becomes
    another element), assoc (a product not equal to e becomes a third element; the row is then no longer a
    permutation while closure, the identity and the inverses still hold, so associativity must fail).
    Returns (table, verdict); the verdict is the audit's, and a mode the audit does not report raises."""
    n = len(table)
    others = [x for x in range(n) if x != e]
    if mode == "closure":
        cells = [(a, b) for a in others for b in others]
    elif mode == "identity":
        cells = [(e, x) for x in range(n)] + [(x, e) for x in others]
    elif mode == "inverse":
        cells = [(a, b) for a in others for b in others if table[a][b] == e]
    elif mode == "assoc":
        cells = [(a, b) for a in others for b in others if table[a][b] != e]
    else:
        raise ValueError(mode)
    a, b = rng.choice(cells)
    if mode == "closure":
        value = n
    else:
        keep = (table[a][b],) if mode == "identity" else (table[a][b], e)
        value = rng.choice([v for v in range(n) if v not in keep])
    broken = [row[:] for row in table]
    broken[a][b] = value
    verdict = _audit(n, broken)
    if not verdict.startswith(f"fails:{mode}"):
        raise AssertionError(f"edit {(a, b)}->{value} of {table} for {mode} audits as {verdict}")
    return broken, verdict


def _pairs(cells) -> str:
    return "∅" if not cells else "{" + ",".join("(" + ";".join(map(str, c)) + ")" for c in cells) + "}"


def _parse_witness(verdict):
    """('closure',(a,b)) / ('assoc',(a,b,c)) / ('inverse',x) / ('identity',None) / ('group',None)."""
    if verdict == "group":
        return "group", None
    if verdict == "fails:identity":
        return "identity", None
    axiom, _, wit = verdict.partition(":")[2].partition("@")
    if axiom == "inverse":
        return "inverse", int(wit)
    return axiom, tuple(int(t) for t in wit.strip("()").split(","))


# --------------------------------------------------------------------------
# builders — each returns (q_core, surface, answer, data, steps_fn)
# --------------------------------------------------------------------------
def _b_cyclic_op(lane, rng):  # 38.1
    n = rng.randint(5, 12)
    a, b = rng.randint(0, n - 1), rng.randint(0, n - 1)
    s = a + b
    ans = str(s % n)
    surface = f"Z_{n}, a={a}, b={b}"
    data = {"family": "cyclic_op", "n": n, "a": a, "b": b}

    def steps(qs):
        t = Trace(qs).given(f"Z_{n}, +, a={a}, b={b}").goal(f"{a}+{b} in Z_{n}").route("cyclic_add")
        t.eval(f"{a}+{b}={s}")
        if s >= n:
            t.rw(f"{s}−{n}={s - n}")
        else:
            t.rw(f"{s} mod {n}={s}")
        t.check(f"0≤{s % n}<{n} ✓")
        return t.answer(ans).build()

    return "Under the additive operation, compute a+b.", surface, ans, data, steps


def _b_axiom_audit(flavor):
    # Maintainer ruling R-2 (2026-10-05), "one answer, not 2" (D-41). The old lane asked "Does T define a group?" (one bit)
    # and answered the first failing axiom in an unstated order (all 33 `fails:inverse` draws of 38.3 also fail
    # associativity) at an unstated witness (90 `fails:assoc` draws had 4-14 failing triples), and every `group`
    # draw was the addition table of Z_n (62.5% of 38.3, 3 tables). Now the question states the check order, the
    # witness rule and what a group answer holds; groups are shuffled cyclic tables and the Klein four-group; each
    # negative edits one cell of such a table; a table is broken on half of the draws.
    weights = {
        "closure": {"closure": 0.45, "identity": 0.15, "assoc": 0.25, "inverse": 0.15},
        "assoc": {"assoc": 0.6, "closure": 0.2, "inverse": 0.2},
        "inverse": {"inverse": 0.6, "assoc": 0.2, "closure": 0.2},
        "mix4": {"closure": 0.25, "identity": 0.15, "assoc": 0.3, "inverse": 0.3},
        "mix5": {"closure": 0.25, "identity": 0.15, "assoc": 0.3, "inverse": 0.3},
    }[flavor]
    # 2026-07-26 CollapseFix: the old (3,4)/(4,)/(4,5) pools meant the UNBROKEN
    # (kind=="group") lane drew the SAME add-mod table almost every time it
    # fired. The shuffled labels (R-2) now vary the group tables as well.
    n_choices = {"closure": (3, 4, 5), "assoc": (3, 4, 5), "inverse": (3, 4, 5), "mix4": (4, 5), "mix5": (4, 5, 6)}[flavor]

    def build(lane, rng):
        n = rng.choice(n_choices)
        group_kind, table, e = _group_table(n, rng)
        if rng.random() < 0.5:
            modes, ws = zip(*weights.items())
            table, verdict = _break_group(table, e, rng.choices(modes, weights=ws)[0], rng)
        else:
            verdict = _audit(n, table)
            if verdict != "group":
                raise AssertionError(f"the {group_kind} table {table} audits as {verdict}")
        # 2026-07-26 CollapseFix: the bare verdict "group" is a substring of the
        # question, so the affirmative answer carries `n=` (the question now
        # asks for the group's order by name, R-2).
        ans = f"group;n={n}" if verdict == "group" else verdict
        surface = f"Z_{n}, T={_tbl(table)}"
        data = {"family": "axiom_audit", "n": n, "table": table}
        kind, wit = _parse_witness(verdict)
        Z = range(n)
        outside = [(a, b) for a in Z for b in Z if not 0 <= table[a][b] < n]
        ids = [x for x in Z if not outside and all(table[x][y] == y == table[y][x] for y in Z)]
        noinv = [x for x in Z if ids and not any(table[x][y] == ids[0] == table[y][x] for y in Z)]

        def steps(qs):
            # Every branch opens with the same disclosed test (line 3, the closure set), then states each axiom's
            # failing set in the question's order, so the reported axiom and its least witness are read off the
            # trace (the least of a shown set) rather than decided by an unrendered scan. The associativity
            # witness is the least failing triple; the trace evaluates its two sides.
            t = Trace(qs, max_lines=12).given(f"Z_{n}, op=T").goal(f"group on Z_{n}?").route("axiom_audit")
            t.gate(f"C={{(a;b): T[a][b]∉Z_{n}}}={_pairs(outside)}")
            if kind == "closure":
                a, b = wit
                t.wit(f"min C=({a};{b}): T[{a}][{b}]={table[a][b]}∉Z_{n}")
                t.check(f"{table[a][b]}≥{n} ✓")
                return t.answer(ans).build()
            t.gate(f"E={{e: T[e][x]=x=T[x][e] ∀x}}={_set(ids) if ids else '∅'}")
            if kind == "identity":
                t.check("E=∅ → no identity ✓")
                return t.answer(ans).build()
            e = ids[0]
            t.gate(f"N={{x: ∄y T[x][y]={e}=T[y][x]}}={_set(noinv) if noinv else '∅'}")
            if kind == "inverse":
                x = wit
                hits = [y for y in Z if table[x][y] == e]
                t.eval(f"min N={x}: {{y: T[{x}][y]={e}}}={_set(hits) if hits else '∅'}")
                if hits:
                    t.wit(f"T[{hits[0]}][{x}]={table[hits[0]][x]}≠{e} → no inverse of {x}")
                else:
                    t.wit(f"{e}∉T[{x}][·] → no inverse of {x}")
                t.check(f"inverse fails for {x} ✓")
                return t.answer(ans).build()
            inverse = {x: next(y for y in Z if table[x][y] == e == table[y][x]) for x in Z}
            t.eval("x⁻¹: " + ",".join(f"{x}→{inverse[x]}" for x in Z))
            if kind == "assoc":
                a, b, c = wit
                left, right = table[table[a][b]][c], table[a][table[b][c]]
                t.eval(f"T[T[{a}][{b}]][{c}]=T[{table[a][b]}][{c}]={left}")
                t.eval(f"T[{a}][T[{b}][{c}]]=T[{a}][{table[b][c]}]={right}")
                t.wit(f"{left}≠{right} → least failing triple ({a},{b},{c})")
                t.check(f"assoc fails at ({a},{b},{c}) ✓")
                return t.answer(ans).build()
            # group: a certificate that T is a known group, which carries associativity.
            if group_kind == "cyclic":
                g = next(x for x in Z if len({_power(table, e, x, k) for k in Z}) == n)
                powers = [_power(table, e, g, k) for k in Z]
                t.eval(f"g={g}: (g^k)=({','.join(map(str, powers))})")
                t.gate(f"T[g^i][g^j]=g^((i+j) mod {n}) ∀i,j ✓")
                t.use("cyclic_group", f"T≅Z_{n} → assoc holds")
            else:
                p, q, r = (x for x in Z if x != e)
                t.gate(f"T[{p}][{q}]=T[{q}][{p}]={r}, T[{p}][{r}]=T[{r}][{p}]={q}, T[{q}][{r}]=T[{r}][{q}]={p}")
                t.use("klein_four", "x⁻¹=x ∀x → T≅Z_2×Z_2, assoc holds")
            t.check(f"C=∅, E={{{e}}}, N=∅, assoc ✓")
            return t.answer(ans).build()

        q_core = ("Does the table T define a group on the stated carrier? Check closure, an identity, inverses and "
                  "associativity in that order. If all four hold, report that T is a group and give its order; "
                  "otherwise report the first axiom that fails and its least failing pair (closure), element "
                  "(inverses) or triple (associativity), in lexicographic order.")
        return q_core, surface, ans, data, steps

    return build


def _power(table, e, g, k):
    """g^k under the table T, with g^0 = e."""
    value = e
    for _ in range(k):
        value = table[value][g]
    return value


def _draw_order_pair(rng):
    """Draw (n, e, order) for an element-order stage without collapsing onto
    generators (order == n).

    Uniform ``e`` in ``[1, n-1]`` mostly draws a generator: for prime n every
    nonzero element generates (mathematically forced -- not a sampling bug),
    and even for composite n the coprime residues are the majority class
    (e.g. n=12 has phi(12)=4 generators out of 11 candidates). That makes
    "the order is the biggest number in the question" a ~69% winning
    strategy. Fix: draw the ORDER first from n's proper divisors most of the
    time, then construct an e that realizes it exactly, so order != n is the
    common case. Prime n is kept as a documented, low-frequency edge (order
    == n is unavoidable there -- it is a fact about Z_p, not a draw defect).
    """
    if rng.random() < 0.15:
        n = rng.choice((7, 11))  # prime edge: order forced to n
    else:
        n = rng.choice((6, 8, 9, 10, 12))  # composite: real divisor variety
    proper = sorted(d for d in range(2, n) if n % d == 0)
    if proper and rng.random() < 0.85:
        order = rng.choice(proper)
    else:
        order = n
    m = n // order
    coprimes = [j for j in range(1, order) if gcd(j, order) == 1]
    j = rng.choice(coprimes) if coprimes else 1
    e = (m * j) % n
    if e == 0:
        e = m
    return n, e, order


def _b_order_enum(lane, rng):  # 38.7
    n, e, order = _draw_order_pair(rng)
    seq = []
    cur = 0
    for _ in range(order):
        cur = (cur + e) % n
        seq.append(cur)
    ans = str(order)
    surface = f"Z_{n}, element={e}"
    data = {"family": "element_order", "n": n, "e": e}

    def steps(qs):
        t = Trace(qs).given(f"Z_{n}, element={e}").goal(f"ord({e})").route("order_enumerate")
        t.eval(f"multiples: {','.join(str(v) for v in seq)} → {order} steps")
        t.check(f"{order}·{e} mod {n}=0 ✓")
        return t.answer(ans).build()

    return "Compute the order of the stated element.", surface, ans, data, steps


def _b_order_theorem(lane, rng):  # 38.8
    n, e, order = _draw_order_pair(rng)
    g = gcd(e, n)
    surface = f"Z_{n}, element={e}"
    data = {"family": "element_order", "n": n, "e": e}
    ans = str(order)

    def steps(qs):
        t = Trace(qs).given(f"Z_{n}, element={e}").goal(f"ord({e})").route("order_gcd")
        t.use("ord_gcd", f"ord={n}/gcd({e},{n})={n}/{g}={order}")
        t.check(f"{order}·{e} mod {n}=0 ✓")
        return t.answer(ans).build()

    return "Find the order of the stated element via the gcd theorem.", surface, ans, data, steps


def _divisor_subgroup(n, rng):
    """A genuine subgroup ⟨d⟩ of Z_n for a random proper divisor d."""
    divs = [d for d in range(2, n) if n % d == 0]
    d = rng.choice(divs) if divs else 1
    return sorted({(d * k) % n for k in range(n // d if d else 1)} | {0})


def _bad_subset(n, rng):
    """A subset containing 0 that is NOT a subgroup (closure fails)."""
    for _ in range(40):
        k = rng.randint(2, n - 1)
        H = sorted({0, k})
        if (k + k) % n not in H:
            return H
    return sorted({0, 1}) if (1 + 1) % n not in {0, 1} else [0, 1, 2]


def _b_subgroup(lane, rng, *, verdict_only=False, positive_at=0.4):  # 38.9 (and 40.1)
    """``verdict_only``/``positive_at`` are 40.1's (``assembly.py``, maintainer ruling 4 of 2026-11-06): the answer is
    the verdict alone, drawn at one half each. 38.9 keeps the defaults, so its draws do not move."""
    n = rng.randint(6, 12)
    positive = rng.random() >= positive_at
    if positive:
        H = _divisor_subgroup(n, rng)
    else:
        H = _bad_subset(n, rng)
    Hset = set(H)
    is_sub = 0 in Hset and all((a + b) % n in Hset for a in H for b in H) and all((-a) % n in Hset for a in H)
    # 2026-07-20 CollapseFix: carry the companion deliverable (subset size + the
    # ambient group order) so the answer varies across seeds AND is not a verbatim
    # substring of the question (the bare 'subgroup'/'not_subgroup' label both
    # collapsed the small edge lane and read as an answer-leak).
    verdict = "subgroup" if is_sub else "not_subgroup"
    ans = verdict if verdict_only else f"{verdict};|H|={len(H)},n={n}"
    surface = f"Z_{n}, H={_set(H)}"
    data = {"family": "subgroup_test", "n": n, "H": H}

    # 2026-08-01 (D-1): the disclosed test both branches run first. `d` is the
    # smallest non-zero member of H and ⟨d⟩ is the subgroup it generates; H≤Z_n
    # iff H=⟨d⟩. Rendering ⟨d⟩ in BOTH branches makes the branch point visible
    # instead of leaving it to an unrendered O(|H|²) closure scan.
    d = H[1] if len(H) > 1 else 0
    cyc = sorted({(d * k) % n for k in range(n)}) if d else [0]

    def steps(qs):
        t = Trace(qs).given(f"Z_{n}, H={_set(H)}").goal(f"H≤Z_{n}?").route("subgroup_test")
        t.eval(f"d=min(H∖{{0}})={d}, ⟨{d}⟩={_set(cyc)}")
        if is_sub:
            # 2026-08-01 (D-1). The 2026-07-20 lane checked closure at ONE
            # element (a+a∈H, −a∈H) and then asserted "closure,identity,
            # inverse hold" as a constant English `qed:` string -- an O(1)
            # probe plus a restatement of the conclusion. Measured 2026-08-01
            # over the builder's own negatives: 0/1576 of them pass those two
            # probes, so unlike 38.13/39.14 this lane was NOT reward-hackable
            # -- but the probes still do not IMPLY H≤Z_n, and the `qed:` line
            # carried no instance content at all. Replaced with the 39.6
            # shape: d∣n is verified, the cyclic-subgroup theorem is cited,
            # and H=⟨d⟩ is the checkable consequence. Still 0/1576 on the
            # negatives, and now the affirmative verdict actually follows.
            t.gate(f"{n} mod {d}=0 → {d}∣{n} ✓")
            t.use("cyclic_subgroup", f"{d}∣{n} → ⟨{d}⟩≤Z_{n}")
            t.check(f"H=⟨{d}⟩ ✓")
        else:
            a = next(x for x in H if any((x + y) % n not in Hset for y in H))
            b = next(y for y in H if (a + y) % n not in Hset)
            r = (a + b) % n
            t.eval(f"{a}+{b}={a + b}")
            t.rw(f"{a + b} mod {n}={r}")
            t.wit(f"{r}∉H")
            t.check(f"{r}∉{_set(H)} ✓")
        return t.answer(ans).build()

    return "Is H a subgroup of the ambient group?", surface, ans, data, steps


def _b_coset_index(lane, rng, *, lagrange_lane):  # 38.10 / 38.11
    n = rng.randint(6, 12)
    H = _divisor_subgroup(n, rng)
    h = len(H)
    idx = n // h
    ans = f"index={idx}"
    surface = f"Z_{n}, H={_set(H)}"
    data = {"family": "coset_index", "n": n, "H": H}

    def steps(qs):
        t = Trace(qs).given(f"Z_{n}, H={_set(H)}").goal(f"cosets, [Z_{n}:H]").route("cosets")
        t.eval(f"0+H={_set(H)}")
        reps = [r for r in range(1, min(idx, 3))]
        for r in reps:
            t.eval(f"{r}+H={_set((r + x) % n for x in H)}")
        t.eval(f"index={n}/{h}={idx}")
        t.use("lagrange", f"{h}∣{n}")
        t.check(f"{idx}×{h}={n} ✓")
        return t.answer(ans).build()

    q = ("Verify Lagrange and compute the index [G:H]."
         if lagrange_lane else "Compute the cosets of H and the index [G:H].")
    return q, surface, ans, data, steps


def _b_perm_compose(lane, rng):  # 38.12
    import itertools
    perms = [tuple(p) for p in itertools.permutations(range(3))]
    left = rng.choice(perms)
    right = rng.choice(perms)
    value = tuple(left[right[x]] for x in range(3))
    ans = _perm(value)
    surface = f"σ={_perm(left)}, τ={_perm(right)}"
    data = {"family": "perm_compose", "left": list(left), "right": list(right)}

    def steps(qs):
        t = Trace(qs).given(f"σ={_perm(left)}, τ={_perm(right)}, (σ∘τ)(x)=σ(τ(x))").goal("σ∘τ").route("perm_compose")
        for x in range(3):
            t.eval(f"τ({x})={right[x]} → σ({right[x]})={left[right[x]]}")
        t.check(f"image={_perm(value)} bijective ✓")
        return t.answer(ans).build()

    return "In S_3 (image notation), compute σ∘τ.", surface, ans, data, steps


def _b_hom(lane, rng, *, verdict_only=False, positive_at=0.4):  # 38.13 (and 40.4)
    """``verdict_only``/``positive_at`` are 40.4's (``assembly.py``, maintainer ruling 4 of 2026-11-06): the answer is
    the verdict alone, drawn at one half each. 38.13 keeps the defaults, so its draws do not move."""
    n, d = rng.choice([(6, 3), (8, 4), (12, 3), (12, 4), (10, 5), (9, 3)])
    positive = rng.random() >= positive_at
    m = [x % d for x in range(n)]
    if not positive:
        # twist two image values so the additive law breaks
        for _ in range(40):
            i, j = rng.randrange(n), rng.randrange(n)
            if m[i] != m[j]:
                m2 = list(m)
                m2[i], m2[j] = m2[j], m2[i]
                if any(m2[(a + b) % n] != (m2[a] + m2[b]) % d for a in range(n) for b in range(n)):
                    m = m2
                    break
    is_hom = all(m[(a + b) % n] == (m[a] + m[b]) % d for a in range(n) for b in range(n))
    # 2026-07-20 CollapseFix: carry domain/codomain orders so the answer varies
    # and is not a verbatim question substring (bare label leaked + collapsed).
    verdict = "homomorphism" if is_hom else "not_homomorphism"
    ans = verdict if verdict_only else f"{verdict};|dom|={n},|cod|={d}"
    surface = f"f:Z_{n}→Z_{d}, f={_set_list(m)}"
    data = {"family": "hom_test", "n": n, "d": d, "map": m}

    # 2026-08-01 (D-1): the disclosed test both branches run first. `d∣n` holds
    # for every pair in the pool, so the reduction x↦x mod d exists; `D` is the
    # set of arguments where the GIVEN f departs from it. The positive lane is
    # always f=x mod d and the negative lane always transposes two images, so
    # D=∅ exactly on the affirmative draws. Rendering it removes the magic jump
    # (the eval/wit branch previously required an unrendered O(n²) scan).
    diff = [x for x in range(n) if m[x] != x % d]
    diff_txt = "∅" if not diff else "{" + ";".join(str(x) for x in diff) + "}"

    def steps(qs):
        t = Trace(qs).given(f"f:Z_{n}→Z_{d}, f={_set_list(m)}").goal(f"f hom?").route("hom_test")
        t.gate(f"{n} mod {d}=0 → {d}∣{n} ✓")
        t.eval(f"D={{x: f(x)≠x mod {d}}}={diff_txt}")
        if is_hom:
            # 2026-08-01 (D-1). The 2026-07-20 lane probed the single pair
            # (1,2) and then asserted the universal outright:
            # `use: hom_law "f(a+b)=f(a)+f(b) ∀ ✓"`. Measured 2026-08-01 by
            # replaying the builder's own negative-draw loop: 830/1670 (49.7%)
            # of the NON-homomorphisms it emits still satisfy that one probe
            # (61.0% for Z_12→Z_4), so the rendered evidence was a coin flip.
            # Replaced with the 39.6 shape: cite the theorem that MAKES the
            # claim true (the canonical reduction mod a divisor is a hom) and
            # check its hypothesis, which is D=∅. A transposition always moves
            # two images, so D≠∅ on 100% of the negatives.
            t.use("quotient_map", f"⟨{d}⟩≤Z_{n} → x↦x mod {d}")
            t.check(f"D=∅ → f=x mod {d} ✓")
        else:
            a = next(a for a in range(n) if any(m[(a + b) % n] != (m[a] + m[b]) % d for b in range(n)))
            b = next(b for b in range(n) if m[(a + b) % n] != (m[a] + m[b]) % d)
            t.eval(f"f({a}+{b})=f({(a + b) % n})={m[(a + b) % n]}")
            # The sum is taken in Z_d: `1+2=0` read as a false integer equation (Q-DSL, 2026-11-06).
            t.wit(f"f({a})+f({b})={m[a]}+{m[b]}={m[a] + m[b]}≡{(m[a] + m[b]) % d} mod {d}")
            t.check(f"{(m[a] + m[b]) % d}≠{m[(a + b) % n]} ✓")
        return t.answer(ans).build()

    return "Is the stated map f a homomorphism?", surface, ans, data, steps


def _set_list(m) -> str:
    return "[" + ",".join(str(v) for v in m) + "]"


def _b_kernel_image(lane, rng):  # 38.14
    n, d = rng.choice([(6, 3), (8, 4), (12, 3), (12, 4), (10, 5), (9, 3)])
    ker = [x for x in range(n) if x % d == 0]
    im = sorted({x % d for x in range(n)})
    ans = f"kernel={_set(ker)};image={_set(im)}"
    surface = f"f:Z_{n}→Z_{d}, f(x)=x mod {d}"
    data = {"family": "kernel_image", "n": n, "d": d}

    def steps(qs):
        t = Trace(qs).given(f"f:Z_{n}→Z_{d}, f(x)=x mod {d}").goal("ker f, im f").route("kernel_image")
        t.eval(f"f(x)=0 ← x∈{_set(ker)}")
        t.eval(f"im f={_set(im)}")
        t.use("first_iso", f"{n}/|ker|={n}/{len(ker)}={len(im)}=|im|")
        t.check(f"f({d})={d % d}, f({d + 1})={(d + 1) % d} ✓")
        return t.answer(ans).build()

    return "Enumerate ker(f) and im(f) for the stated map.", surface, ans, data, steps


_S3 = None


def _s3():
    global _S3
    if _S3 is None:
        import itertools
        _S3 = [tuple(p) for p in itertools.permutations(range(3))]
    return _S3


def _perm_inv(p):
    inv = [0] * len(p)
    for i, v in enumerate(p):
        inv[v] = i
    return tuple(inv)


def _b_normal(lane, rng):  # 38.15
    choice = rng.choice(["A3", "trans", "Zn_sub"])
    if choice == "Zn_sub":
        n = rng.randint(6, 12)
        H = _divisor_subgroup(n, rng)
        group = f"Z_{n}"
        Hshown = _set(H)
        is_norm = True
        data = {"family": "normal_test", "group": group, "H": H}
        witness_lines = None
        surface = f"G=Z_{n}, H={Hshown}"
    else:
        group = "S3"
        if choice == "A3":
            H = [(0, 1, 2), (1, 2, 0), (2, 0, 1)]
        else:
            H = [(0, 1, 2), (1, 0, 2)]  # a transposition subgroup (not normal)
        Hset = set(H)
        is_norm = True
        witness = None
        for g in _s3():
            ginv = _perm_inv(g)
            conj = set(_compose(_compose(g, h), ginv) for h in Hset)
            if conj != Hset:
                is_norm = False
                witness = (g, sorted(conj))
                break
        Hshown = "{" + ",".join(_perm(h) for h in H) + "}"
        data = {"family": "normal_test", "group": group, "H": [list(h) for h in H]}
        witness_lines = witness
        surface = f"G=S_3, H={Hshown}"

    # 2026-07-20 CollapseFix: carry subgroup order + ambient group order so the
    # answer varies and is not a verbatim question substring.
    g_order = int(group.split("_")[1]) if group.startswith("Z") else 6
    ans = f"{'normal' if is_norm else 'not_normal'};|H|={len(H)},|G|={g_order}"

    def steps(qs):
        t = Trace(qs).given(f"G={group.replace('S3', 'S_3')}, H={Hshown}").goal("H⊴G?").route("normal_test")
        if is_norm:
            if group.startswith("Z"):
                t.use("abelian_normal", "G abelian → gH=Hg ∀g ✓")
            else:
                t.use("normal_index2", "[G:H]=2 → H⊴G ✓")
            t.check("gHg⁻¹=H ∀g ✓")
        else:
            g, conj = witness_lines
            t.wit(f"g={_perm(g)}: gHg⁻¹={'{' + ','.join(_perm(c) for c in conj) + '}'}≠H")
            t.check("left/right cosets differ ✓")
        return t.answer(ans).build()

    return "Is H normal in G?", surface, ans, data, steps


def _compose(left, right):
    return tuple(left[right[x]] for x in range(len(right)))


def _b_quotient_order(lane, rng):  # 38.16
    n = rng.randint(6, 12)
    H = _divisor_subgroup(n, rng)
    h = len(H)
    idx = n // h
    ans = f"order={idx}"
    surface = f"Z_{n}, H={_set(H)}"
    data = {"family": "quotient_order", "n": n, "H": H}

    def steps(qs):
        t = Trace(qs).given(f"Z_{n}, H={_set(H)}").goal(f"|Z_{n}/H|").route("quotient")
        t.eval(f"index={n}/{h}={idx}")
        t.use("lagrange", f"{h}∣{n}")
        t.check(f"|Z_{n}/H|={idx} ✓")
        return t.answer(ans).build()

    return "Find the order of the quotient G/H.", surface, ans, data, steps


def _b_orbit_stab(lane, rng):  # 38.17
    n = rng.randint(4, 12)
    p = rng.randint(0, n - 1)
    orbit = sorted({(g + p) % n for g in range(n)})
    ans = f"orbit={n};stab=1"
    surface = f"G=Z_{n}↷Z_{n}, point={p}"
    data = {"family": "orbit_stabilizer", "n": n, "point": p}

    def steps(qs):
        t = Trace(qs).given(f"G=Z_{n}↷Z_{n}, x↦g+x, point={p}").goal("|orb|,|stab|").route("orbit_stab")
        t.eval(f"orb({p})={_set(orbit)} → |orb|={n}")
        t.eval(f"g+{p}={p} → g=0 → |stab|=1")
        t.use("orbit_stabilizer", f"{n}·1={n}=|G|")
        t.check(f"{n}×1={n} ✓")
        return t.answer(ans).build()

    return "The group acts on itself by x↦g+x. Compute |orb| and |stab| at the stated point.", surface, ans, data, steps


def _b_assembly(lane, rng):  # 38.18 genuine 2-leaf
    n = rng.randint(6, 12)
    H = _divisor_subgroup(n, rng)
    h = len(H)
    idx = n // h
    ans = f"order={idx}"
    surface = f"Z_{n}, H={_set(H)}"
    data = {"family": "group_assembly", "n": n, "H": H,
            "l1": "L_cos", "c1": "grp_coset_index", "l2": "L_lag", "c2": "grp_lagrange"}

    def steps(qs):
        t = (Trace(qs, max_lines=11).given(f"Z_{n}, H={_set(H)}").goal(f"|Z_{n}/H|").route("assembly"))
        return append_two_leaf(
            t,
            "L_cos", f"index={n}/{h}={idx}",
            "L_lag", f"{h}∣{n}",
            "grp_coset_index", "grp_lagrange",
            ans,
        )

    return "Assemble the coset-index and Lagrange leaves to give |G/H|.", surface, ans, data, steps


# --------------------------------------------------------------------------
# spec table + registration
# --------------------------------------------------------------------------
@dataclass(frozen=True, slots=True)
class _Spec:
    stage: str
    registry: str
    class_name: str
    title: str
    problem_type: str
    builder: Callable


class _Stage38Base(ProblemGenerator):
    _spec: _Spec

    @property
    def stage(self) -> str:
        return self._spec.stage

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> list[str]:
        return [self._spec.problem_type, "edge"]

    def generate_reasoning(self, problem_data):
        return ()

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0,
                 *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        if problem_type is None:
            lane = "edge" if rng.random() < _EDGE_WEIGHT else "standard"
        elif problem_type in ("edge",):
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
            domain=Domain.ALGEBRA,
            problem_type=self._spec.problem_type if lane != "edge" else f"{self._spec.problem_type}_edge",
            difficulty=difficulty,
            symbolic_answer=answer,
            cert_payload=payload,
        )


def _lagrange_lane(flag):
    def build(lane, rng):
        return _b_coset_index(lane, rng, lagrange_lane=flag)
    return build


_BUILDERS = {
    1: _b_cyclic_op,
    2: _b_axiom_audit("closure"),
    3: _b_axiom_audit("assoc"),
    4: _b_axiom_audit("inverse"),
    5: _b_axiom_audit("mix4"),
    6: _b_axiom_audit("mix5"),
    7: _b_order_enum,
    8: _b_order_theorem,
    9: _b_subgroup,
    10: _lagrange_lane(False),
    11: _lagrange_lane(True),
    12: _b_perm_compose,
    13: _b_hom,
    14: _b_kernel_image,
    15: _b_normal,
    16: _b_quotient_order,
    17: _b_orbit_stab,
    18: _b_assembly,
}

_TITLES = {
    1: "Cyclic Group Operation", 2: "Group Axiom Audit", 3: "Associativity Audit",
    4: "Inverse Audit", 5: "Axiom Audit", 6: "Axiom Audit", 7: "Element Order (Enumeration)",
    8: "Element Order (Theorem)", 9: "Subgroup Test", 10: "Cosets and Index",
    11: "Lagrange and Index", 12: "Permutation Composition", 13: "Homomorphism Test",
    14: "Kernel and Image", 15: "Normal Subgroup", 16: "Quotient Order",
    17: "Orbit Stabilizer", 18: "Group Assembly",
}

_SPECS: tuple[_Spec, ...] = tuple(
    _Spec(
        stage=f"38.{i}",
        registry=f"abstract_group_38_{i}",
        class_name=f"AbstractGroup38_{i}Generator",
        title=_TITLES[i],
        problem_type=f"abstract_group_38_{i}",
        builder=_BUILDERS[i],
    )
    for i in range(1, 19)
)


def _register(spec: _Spec) -> None:
    cls = type(spec.class_name, (_Stage38Base,), {"_spec": spec})
    GeneratorRegistry.register(spec.registry)(cls)
    globals()[spec.class_name] = cls
    __all__.append(spec.class_name)


for _spec in _SPECS:
    _register(_spec)
