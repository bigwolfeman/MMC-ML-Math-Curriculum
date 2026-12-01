"""Python ops of the shortest-path stage 68.2 and the sequential-decision stages of band 70 (Spec 03 stage
building, W-OPT67).

| op | question (stage, lanes) | emitters (one program shape each) |
|---|---|---|
| `bellman_backup_ab_max`, `bellman_backup_ab_min`, `bellman_backup_train_wait` | the Bellman backup V = max (or min) of the action values Q and the set of actions that attain it (70.1 `Q(a)=..; Q(b)=..`, with `mode=min;` for a cost; 70.6 `Q(train)=..; Q(wait)=..`) | Q as a dict, `max(Q[k] for k in Q)` and the keys that attain it; the values in place, `max(q1, q2)`, and the (action, value) pairs that attain it |
| `minimax_two_moves` | the minimax value of a depth-2 tree whose root maximizes over two moves L and R and whose replies minimize over each move's leaves, and the moves that attain it (70.5 `L=(..); R=(..)`) | the two leaf tuples bound, `max(min(L), min(R))`, the moves that attain it; the value as the max over the moves' minima |
| `shortest_path_sabt` | the shortest S→T path of the graph S->A, S->B, A->B, A->T, B->T with positive weights, as the least (cost, path) pair over its three S→T paths (68.2 `S->A w,S->B w,A->B w,A->T w,B->T w`; the path written with `->`, as the question writes an edge) | the costs written in place as sums of the weights, `min` over the (cost, path) pairs; the weights in a dict keyed by the edge as the question writes it, `w['S->A']` |
| `policy_value_i`, `policy_value_f` | the one-step policy evaluation V = r + γ Σ P(s') V(s'), P given as counts over a common denominator (70.2 `r=..; gamma=..; P=(..)/d; V_next=(..)`; γ an integer (`i`) or a fraction p/q (`f`)) | the integer expectation over d, `Fraction(Σ n v, d)`; each probability `Fraction(n, d)` times its value; the same in `sympy.Rational` |

Why Python. The answers name actions (`a*={b}`, `move={L,R}`) or a path (`S->A->T`), or are the arithmetic of a
definition (V_pi): no Lean hole holds a set of action names or a path name, and a Lean statement of V_pi would be
the arithmetic itself, an arithmetic shadow of the question (STYLE §6.1 probe, real-analysis C-7).

Why fixed names. Every 68.2 and band-70 question writes its data in prose with no `$…$` span; the transcriber
reads the numbers (signed) and the bracket structures (`L=(0,1)`, named by the question). The action names `a`,
`b` and `train`, `wait`, and 68.2's vertices S, A, B, T, are not atoms: they are constants of the data shape, the
same on every draw of the stage. The lane's op line selects only a question that writes that shape (a
`search(...)` predicate on the whole data), as the band 36-37 ops pin their shapes, so the names the program
writes are the question's on every draw it compiles. The moves L and R are the question's own structure names
(`Arg.name`).

A set of names prints through `sorted` (`printer`, DESIGN-GUIDE N-1); the DSL answer writes a set sorted, so its
`read:` builds a list (`=> ($0, [$1])`), as 35.1 does.
"""
from __future__ import annotations

import random
from fractions import Fraction

from olympiad_data.core.text_norm import RENDER_MINUS
from olympiad_data.tool_records.ops.registry import (
    ArgumentTypeError,
    Case,
    Emitter,
    Op,
    Prog,
    T,
    register,
)

INT = T("Int")
NUM = T("Rational")
ANY = T("Any")  # a structure `(3,2,1)` or, for one state, the number of `(1)` the reader leaves unbracketed


def _sq(n: int) -> str:
    """A signed integer as the band-70 questions write it: `−6`, `0`, `7`."""
    return f"{RENDER_MINUS}{abs(n)}" if n < 0 else str(n)


def _int_of(op: str, a) -> int:
    v = Fraction(a.atom.value)
    if v.denominator != 1:
        raise ArgumentTypeError(f"{op}: {a.atom.text!r} is not an integer")
    return int(v)


def _structure_ints(op: str, a) -> list:
    """The integers of a flat structure atom `(3,2,1)`, read from its parse node (a reference gets no Python
    source), or the one number a `(7)` reads as."""
    node = getattr(a.atom, "node", None)
    if isinstance(node, tuple):
        if node[0] != "group" or node[2] or not node[3] or any(x[:2] != ("atom", "number") for x in node[3]):
            raise ArgumentTypeError(f"{op}: {a.atom.text!r} is not a flat tuple of numbers")
        vals = [Fraction(x[2].replace(RENDER_MINUS, "-")) for x in node[3]]
    else:
        vals = [Fraction(a.atom.value)]
    if any(v.denominator != 1 for v in vals):
        raise ArgumentTypeError(f"{op}: {a.atom.text!r} holds a value that is not an integer")
    return [int(v) for v in vals]


def _print_argset(value, names) -> str:
    """What `print((V, sorted(...)))` writes."""
    return str((value, sorted(names)))


# ---------------------------------------------------------------- 70.1, 70.6: the Bellman backup


def _register_bellman(name: str, actions: tuple, mode: str, stage_shape: str) -> None:
    pick = {"max": "max", "min": "min"}[mode]

    def _values(q1, q2) -> tuple:
        return _int_of(name, q1), _int_of(name, q2)

    def _dict(q1, q2) -> Prog:
        """Q as a dict from action to value; V its best value; the actions that attain V."""
        _values(q1, q2)
        pairs = ", ".join(f"{a!r}: {q.py}" for a, q in zip(actions, (q1, q2)))
        return Prog((f"Q = {{{pairs}}}", f"V = {pick}(Q[k] for k in Q)"), "(V, {k for k in Q if Q[k] == V})")

    def _pairs(q1, q2) -> Prog:
        """V the best of the two values written in place; the (action, value) pairs that attain it."""
        _values(q1, q2)
        pairs = ", ".join(f"({a!r}, {q.py})" for a, q in zip(actions, (q1, q2)))
        return Prog((f"V = {pick}({q1.py}, {q2.py})",), f"(V, {{k for k, q in ({pairs}) if q == V}})")

    def reference(q1, q2) -> str:
        """By another route: the values sorted with their actions, the best taken from the end."""
        vals = dict(zip(actions, _values(q1, q2)))
        order = sorted(vals.values())
        best = order[-1] if mode == "max" else order[0]
        return _print_argset(best, [a for a in actions if vals[a] == best])

    def parity(rng: random.Random) -> Case:
        if rng.random() < 1 / 6:
            q1 = q2 = rng.randint(-8, 8)  # a tie: both actions attain V (the tie lanes)
        else:
            q1, q2 = rng.sample(range(-8, 9), 2)
        head = "mode=min; " if mode == "min" else ""
        data = f"{head}Q({actions[0]})={_sq(q1)}; Q({actions[1]})={_sq(q2)}"
        frame = rng.choice([f"{stage_shape}: compute the exact optimization atom for {data}.",
                            f"Use exact rational arithmetic for {stage_shape}; data {data}.",
                            f"{stage_shape} ledger with {data}: give the exact answer.",
                            f"Compute {stage_shape}; keep the arithmetic exact for {data}."])
        return Case(frame, f"{name}(n1, n2)")

    word = "the least" if mode == "min" else "the greatest"
    data_words = ("mode=min; " if mode == "min" else "") + f"Q({actions[0]})=..; Q({actions[1]})=.."

    @register
    def build() -> Op:
        return Op(
            name=name,
            params=(("q1", INT), ("q2", INT)),
            result_type=T("Tuple[Int, Set[Str]]"),
            python_emitters=(Emitter(f"Q dict; V = {pick}(Q[k] for k in Q); argset by comprehension", _dict),
                             Emitter(f"V = {pick}(q1, q2); argset over (action, value) pairs", _pairs)),
            comparator="record",
            why=f"the Bellman backup of one state: V is {word} action value of the two (`{pick}`) and a* the set "
                f"of actions that attain it, every action of a tie; asked by `{stage_shape.lower()}` with "
                f"`{data_words}`",
            words=(stage_shape.lower(), data_words),
            parity=parity,
            reference=reference,
            module="optimization_b",
        )


_register_bellman("bellman_backup_ab_max", ("a", "b"), "max", "Bellman Recurrence")
_register_bellman("bellman_backup_ab_min", ("a", "b"), "min", "Bellman Recurrence")
_register_bellman("bellman_backup_train_wait", ("train", "wait"), "max", "Sequential Optimization Assembly")


# ---------------------------------------------------------------- 70.5: minimax over two moves


_MOVES = ("L", "R")


def _moves(op: str, left, right) -> tuple:
    """((name, leaves), (name, leaves)) of the two moves. The names are the shape's (`L=(..); R=(..)` on every
    draw of 70.5); where the compiler passes the question's structure names (`Arg.name`), they must be those."""
    out = []
    for want, a in zip(_MOVES, (left, right)):
        if a.name is not None and a.name != want:
            raise ArgumentTypeError(f"{op}: the move {a.name!r} is not {want!r}: the op serves `L=(..); R=(..)`")
        out.append((want, _structure_ints(op, a)))
    return tuple(out)


def _minimax_bound(left, right) -> Prog:
    """Each move bound under its name; the root's value is the max of the replies' mins; the moves attaining it."""
    _moves("minimax_two_moves", left, right)
    (n1, s1), (n2, s2) = zip(_MOVES, (left.py, right.py))
    return Prog((f"{n1} = {s1}", f"{n2} = {s2}", f"value = max(min({n1}), min({n2}))"),
                f"(value, {{m for m, leaves in (({n1!r}, {n1}), ({n2!r}, {n2})) if min(leaves) == value}})")


def _minimax_dict(left, right) -> Prog:
    """The reply value of each move (min of its leaves) in a dict; the root takes the max of the dict's values."""
    _moves("minimax_two_moves", left, right)
    (n1, s1), (n2, s2) = zip(_MOVES, (left.py, right.py))
    return Prog((f"reply = {{{n1!r}: min({s1}), {n2!r}: min({s2})}}", "value = max(reply[m] for m in reply)"),
                "(value, {m for m in reply if reply[m] == value})")


def _minimax_reference(left, right) -> str:
    """By another route: every (move, leaf) pair, the worst leaf per move, then the best move, by sorting."""
    moves = _moves("minimax_two_moves", left, right)
    worst = {name: sorted(vals)[0] for name, vals in moves}
    best = sorted(worst.values())[-1]
    return _print_argset(best, [name for name in worst if worst[name] == best])


def _minimax_parity(rng: random.Random) -> Case:
    def leaves():
        lo = rng.randint(-8, 8)
        return (lo, rng.randint(lo, 8))  # the generator's leaves are sorted pairs in [-8, 8]
    left, right = leaves(), leaves()
    if rng.random() < 0.2:
        right = (left[0], max(left[0], right[1]))  # a tie of the two moves' minima
    text = lambda t: "(" + ",".join(_sq(v) for v in t) + ")"  # noqa: E731
    data = f"L={text(left)}; R={text(right)}"
    frame = rng.choice([f"Minimax Optimization: compute the exact optimization atom for {data}.",
                        f"Minimax Optimization ledger with {data}: give the exact answer.",
                        f"Resolve Minimax Optimization over the stated finite symbolic data {data}.",
                        f"Return the canonical Minimax Optimization value from {data}."])
    return Case(frame, "minimax_two_moves(d1, d2)")


@register
def minimax_two_moves() -> Op:
    return Op(
        name="minimax_two_moves",
        params=(("left", T("Structure")), ("right", T("Structure"))),
        result_type=T("Tuple[Int, Set[Str]]"),
        python_emitters=(Emitter("L, R bound; value = max(min(L), min(R)); moves attaining it", _minimax_bound),
                         Emitter("reply dict of min per move; value = max over the dict; moves attaining it",
                                 _minimax_dict)),
        comparator="record",
        why="the minimax value of a depth-2 game tree: the root (max) picks the move whose reply (min over its "
            "leaves) is greatest; the answer is that value and every move that attains it; asked by `minimax "
            "optimization` with the moves' leaves `L=(..); R=(..)`",
        words=("minimax optimization", "L=(..); R=(..)"),
        parity=_minimax_parity,
        reference=_minimax_reference,
        module="optimization_b",
    )


# ---------------------------------------------------------------- 70.2: one-step policy evaluation


def _register_policy(frac: bool) -> None:
    name = f"policy_value_{'f' if frac else 'i'}"
    gamma_params = (("gamma_p", INT), ("gamma_q", INT)) if frac else (("gamma", INT),)
    params = (("r", INT), *gamma_params, ("counts", ANY), ("denom", INT), ("values", ANY))

    def _parts(*args) -> tuple:
        """(r, γ source, γ value, the counts' source and values, d, the next values' source and values)."""
        r, rest = args[0], list(args[1:])
        if frac:
            gp, gq = rest.pop(0), rest.pop(0)
            p, q = _int_of(name, gp), _int_of(name, gq)
            if q <= 0 or not 0 <= p <= q:
                raise ArgumentTypeError(f"{name}: γ = {p}/{q} is not a discount in [0, 1]")
            gamma_src, gamma = (f"Fraction({gp.py}, {gq.py})" if gp.source else None), Fraction(p, q)
        else:
            g = rest.pop(0)
            gamma_src, gamma = (g.py if g.source else None), Fraction(_int_of(name, g))
            if gamma not in (0, 1):
                raise ArgumentTypeError(f"{name}: γ = {gamma} is not a discount in [0, 1]")
        counts, denom, values = rest
        cs, vs = _seq(counts), _seq(values)
        d = _int_of(name, denom)
        if len(cs[1]) != len(vs[1]) or d <= 0 or any(c < 0 for c in cs[1]) or sum(cs[1]) != d:
            raise ArgumentTypeError(f"{name}: P = {counts.atom.text}/{d} is not a distribution over the "
                                    f"{len(vs[1])} next states")
        return r, gamma_src, gamma, cs, denom, vs

    def _seq(a) -> tuple:
        """(Python tuple source, integer values) of a structure, or of the one number `(7)` reads as. A reference
        gets no source (None)."""
        vals = _structure_ints(name, a)
        if a.source is None:
            return None, vals
        return (a.py if a.type.name == "Structure" else f"({a.py},)"), vals

    def _counts(*args) -> Prog:
        """The expectation as one integer sum over the common denominator: `Fraction(Σ n·v, d)`."""
        r, g, _, (cs, _), d, (vs, _) = _parts(*args)
        return Prog((), f"{r.py} + {g} * Fraction(sum(n * v for n, v in zip({cs}, {vs})), {d.py})")

    def _probs(*args) -> Prog:
        """Each transition probability `Fraction(n, d)` times its next value, summed."""
        r, g, _, (cs, _), d, (vs, _) = _parts(*args)
        return Prog((), f"{r.py} + {g} * sum(Fraction(n, {d.py}) * v for n, v in zip({cs}, {vs}))")

    def _sympy(*args) -> Prog:
        """The same expectation in sympy numbers: `sympy.Rational(Σ n·v, d)`."""
        r, g, _, (cs, _), d, (vs, _) = _parts(*args)
        gs = g.replace("Fraction(", "sympy.Rational(")
        return Prog((), f"{r.py} + {gs} * sympy.Rational(sum(n * v for n, v in zip({cs}, {vs})), {d.py})")

    def reference(*args) -> str:
        """By another route: P(s') = n/d as Fractions, the expectation term by term, then r + γ E."""
        r, _, gamma, (_, cs), d, (_, vs) = _parts(*args)
        e = Fraction(0)
        for n, v in zip(cs, vs):
            e += Fraction(n, _int_of(name, d)) * v
        return str(Fraction(_int_of(name, r)) + gamma * e)

    def parity(rng: random.Random) -> Case:
        k = rng.choice((1, 2, 2, 3, 3))
        values = [rng.randint(-9, 9) for _ in range(k)]
        r = rng.randint(-6, 9)
        # the real lanes' γ (`_PE_GAMMA`): 1/4, 1/3, 1/2, 2/3, 3/4, and 1; γ = 0 copies r and its lane is dropped
        gamma = rng.choice(("1/4", "1/3", "1/2", "2/3", "3/4")) if frac else "1"
        if k == 1:
            denom, counts = 1, [1]
        else:
            denom = rng.choice((2, 3, 4, 5, 6, 8))
            cuts = sorted(rng.randint(0, denom) for _ in range(k - 1))
            counts = [b - a for a, b in zip([0, *cuts], [*cuts, denom])]
        vec = lambda t: "(" + ",".join(_sq(v) for v in t) + ")"  # noqa: E731
        data = f"r={_sq(r)}; gamma={gamma}; P={vec(counts)}/{denom}; V_next={vec(values)}"
        frame = rng.choice([f"Policy Evaluation Tiny MDP: compute the exact optimization atom for {data}.",
                            f"Use exact rational arithmetic for Policy Evaluation Tiny MDP; data {data}.",
                            f"Policy Evaluation Tiny MDP ledger with {data}: give the exact answer.",
                            f"Compute Policy Evaluation Tiny MDP; keep the arithmetic exact for {data}."])
        g = 2 if frac else 1
        if k == 1:  # `(1)` and `(v)` read as numbers: r, γ, the count, d, v
            refs = ", ".join(f"n{i}" for i in range(1, 2 + g + 3))
        else:
            refs = ", ".join([f"n{i}" for i in range(1, 2 + g)] + ["d1", f"n{2 + g + k}", "d2"])
        return Case(frame, f"{name}({refs})")

    @register
    def build() -> Op:
        return Op(
            name=name,
            params=params,
            result_type=NUM,
            python_emitters=(Emitter("r + γ * Fraction(Σ n·v, d)", _counts),
                             Emitter("r + γ * Σ Fraction(n, d)·v", _probs),
                             Emitter("r + γ * sympy.Rational(Σ n·v, d)", _sympy)),
            comparator="rational",
            why="one-step policy evaluation (the Bellman expectation equation of one state): V = r + γ·E[V_next], "
                "the expectation over the transition counts P = (n₁, …)/d; asked by `policy evaluation`, "
                "`r=..; gamma=..; P=(..)/d; V_next=(..)`",
            words=("policy evaluation", "r=..; gamma=..; P=(..)/d; V_next=(..)"),
            parity=parity,
            reference=reference,
            module="optimization_b",
        )


_register_policy(False)
_register_policy(True)


# ---------------------------------------------------------------- 68.2: the shortest S→T path of a four-vertex graph


_SABT_EDGES = ("SA", "SB", "AB", "AT", "BT")  # the op's argument order; 68.2 writes them in this order
_SABT_PATHS = (("S->A->T", ("SA", "AT")), ("S->B->T", ("SB", "BT")), ("S->A->B->T", ("SA", "AB", "BT")))


def _sabt_weights(args) -> dict:
    w = {}
    for e, a in zip(_SABT_EDGES, args):
        v = Fraction(a.atom.value)
        if v.denominator != 1 or v <= 0:
            raise ArgumentTypeError(f"shortest_path_sabt: the weight {a.atom.text!r} of {e[0]}->{e[1]} is not a "
                                    "positive integer")
        w[e] = int(v)
    costs = sorted(sum(w[e] for e in edges) for _, edges in _SABT_PATHS)
    if costs[0] == costs[1]:
        raise ArgumentTypeError(f"shortest_path_sabt: two S→T paths tie at {costs[0]}: the answer names one of them "
                                "by a rule the question does not state")
    return w


def _sabt_in_place(*args) -> Prog:
    """Each S→T path's cost written as the sum of its edge weights, in place; the least (cost, path) pair."""
    _sabt_weights(args)
    by = dict(zip(_SABT_EDGES, args))
    pairs = ", ".join(f"({' + '.join(by[e].py for e in edges)}, {label!r})" for label, edges in _SABT_PATHS)
    return Prog((), f"min({pairs})")


def _sabt_dict(*args) -> Prog:
    """The edge weights in a dict keyed by the edge as the question writes it; each path's cost reads its edges
    from it; the least pair."""
    _sabt_weights(args)
    key = {e: f"{e[0]}->{e[1]}" for e in _SABT_EDGES}  # each edge as the question writes it, `S->A`
    weights = ", ".join(f"{key[e]!r}: {a.py}" for e, a in zip(_SABT_EDGES, args))
    pairs = ", ".join(f"({' + '.join(f'w[{key[e]!r}]' for e in edges)}, {label!r})" for label, edges in _SABT_PATHS)
    return Prog((f"w = {{{weights}}}",), f"min({pairs})")


def _sabt_reference(*args) -> str:
    """By another route: relax the edges in the order S, A, B (the graph is acyclic) and keep each vertex's
    predecessor, then read the path back from T."""
    w = _sabt_weights(args)
    dist, pred = {"S": 0}, {}
    for u in "SAB":
        for e in _SABT_EDGES:
            if e[0] == u and u in dist and (e[1] not in dist or dist[u] + w[e] < dist[e[1]]):
                dist[e[1]], pred[e[1]] = dist[u] + w[e], u
    path, v = ["T"], "T"
    while v != "S":
        v = pred[v]
        path.append(v)
    return str((dist["T"], "->".join(reversed(path))))


def _sabt_parity(rng: random.Random) -> Case:
    while True:
        w = [rng.randint(1, 9) for _ in _SABT_EDGES]
        costs = sorted((w[0] + w[3], w[1] + w[4], w[0] + w[2] + w[4]))
        if costs[0] != costs[1]:  # the lane drops a tie (its `degenerate:` line)
            break
    data = ",".join(f"{e[0]}->{e[1]} {x}" for e, x in zip(_SABT_EDGES, w))
    frame = rng.choice([f"shortest path optimization. Data: {data}. Return the exact optimum.",
                        f"Compute the exact shortest path optimization result for {data}.",
                        f"Resolve shortest path optimization with the finite/exact data {data}.",
                        f"shortest path optimization: use exact arithmetic on {data}."])
    return Case(frame, "shortest_path_sabt(n1, n2, n3, n4, n5)")


@register
def shortest_path_sabt() -> Op:
    return Op(
        name="shortest_path_sabt",
        params=tuple((e, INT) for e in _SABT_EDGES),
        result_type=T("Tuple[Int, Str]"),
        python_emitters=(Emitter("min over the (cost, path) pairs, costs in place", _sabt_in_place),
                         Emitter("w = {edge: weight}; min over the (cost, path) pairs", _sabt_dict)),
        comparator="record",
        why="the shortest S→T path of the graph S->A, S->B, A->B, A->T, B->T with positive weights: its three "
            "S→T paths are S->A->T, S->B->T and S->A->B->T, and the answer is the least (cost, path) pair (a tie is "
            "refused); asked by `shortest path optimization` with `S->A w,S->B w,A->B w,A->T w,B->T w`",
        words=("shortest path optimization", "S->A w,S->B w,A->B w,A->T w,B->T w"),
        parity=_sabt_parity,
        reference=_sabt_reference,
        module="optimization_b",
    )
