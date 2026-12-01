"""Stage 41-49 rounded-closure six-packs, rewritten under the 2026-07-19 teens
trace grammar (.agents/notes/archived/ai-notes/07-19-2026/Teens-Trace-Grammar/band_C/
F41-49-rounded-closure.md).

Replaces the dead-sampler + b64-in-trace liturgy (rounded_closure.py:2307,
`selected = problem_type or self._spec.problem_type` — no rng draw, every
edge/reject branch unreachable) with genuine sampled computations:

- Parameters are SAMPLED from real ranges inside the default generate() path.
  Edge/reject variants are rng-weighted (<=15%) branches whose gate fails ON
  DATA in the trace.
- Questions state GIVENS only; answers are computed values that vary with the
  sampled data (no answer-in-question, no lane-constant verdicts except
  documented <=15% edges where both outcomes are genuine functions of data).
- Traces SHOW the computation through ``trace_dsl.Trace`` (route:/use:/eval:/
  gate:/check:), <=10 lines (11 for the assembly-flavoured .6 fact chains).
- The verifier data travels off-trace on ``Problem.cert_payload``; the oracle
  (certification/oracles/rounded_closure.py) recomputes each family
  independently. No base64 is ever a training target.

Each builder returns ``(q_core, surface, answer, data, steps_fn)``; the base
class (rounded_closure._RoundedClosureBase) routes stages in ``BUILDERS`` here
and leaves 50-57 on the legacy path until their band-D migration.
"""

from __future__ import annotations

import math
from fractions import Fraction

from olympiad_data.generators.trace_dsl import Trace

__all__ = ["BUILDERS", "build", "spin"]


# --------------------------------------------------------------------------
# rendering helpers (shared with the oracle for byte-identical answer strings)
# --------------------------------------------------------------------------
def ff(x) -> str:
    """Render an int/Fraction with a proper unicode minus."""
    x = Fraction(x)
    s = str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"
    return s.replace("-", "−")


def par(x) -> str:
    """Render x like :func:`ff`, parenthesised when negative.

    Mandatory wherever the value is an exponent base or directly follows a
    binary operator.  Under standard precedence ``−1²`` is ``−(1²)=−1``, so an
    unparenthesised negative base makes the emitted line arithmetically FALSE;
    ``(−1)²`` is the intended ``1``.  Likewise ``36−−16`` is unreadable while
    ``36−(−16)`` is unambiguous.
    """
    s = ff(x)
    return f"({s})" if s.startswith("−") else s


def cx(re_, im_) -> str:
    """Render the complex number ``re_+im_·i`` with one sign per part.

    ``ff`` alone yields ``−6+−5i``; folding the sign of the imaginary part into
    the connecting operator yields the canonical ``−6−5i`` that the family's
    answer strings already use, so trace and answer speak one notation.
    """
    return f"{ff(re_)}+{ff(im_)}i" if im_ >= 0 else f"{ff(re_)}−{ff(abs(im_))}i"


def pt(p) -> str:
    return f"({ff(p[0])},{ff(p[1])})"


def lst(xs) -> str:
    return "[" + ",".join(ff(x) for x in xs) + "]"


def binom(n: int, k: int) -> int:
    return math.comb(n, k) if 0 <= k <= n else 0



# --------------------------------------------------------------------------
# instance-space tables (canned-pool repair, 2026-08-01)
#
# Each of these replaces a literal list inside a builder. They are COMPUTED
# from the condition that made the literal list necessary in the first place
# (a magnitude bound, a trace-line bound, primality), so the bound stays
# explicit and the space is as wide as the bound allows.
# --------------------------------------------------------------------------
_TABLE_CACHE: dict = {}


def _cached(key, build):
    if key not in _TABLE_CACHE:
        _TABLE_CACHE[key] = build()
    return _TABLE_CACHE[key]


def _pell_table(d_max: int = 1000, y_max: int = 12):
    """Every non-square D<=d_max whose fundamental solution has y<=y_max.

    Scanning y upward means the first hit IS the fundamental solution, so the
    filter is sound; D with no hit inside the bound are skipped, which is the
    point -- D=61's fundamental is (1766319049, 226153980) and would both
    blow the trace and make the oracle's own uncapped search expensive.
    """
    def build():
        out = []
        for D in range(2, d_max + 1):
            r = _isqrt(D)
            if r * r == D:
                continue
            for y in range(1, y_max + 1):
                v = D * y * y + 1
                x = _isqrt(v)
                if x * x == v:
                    out.append((D, x, y))
                    break
        return tuple(out)

    return _cached(("pell", d_max, y_max), build)


def _odd_primes(lo: int = 5, hi: int = 499):
    def build():
        return tuple(n for n in range(lo, hi + 1)
                     if all(n % d for d in range(2, _isqrt(n) + 1)))

    return _cached(("primes", lo, hi), build)


def _cycle_coloring_pairs(l_max: int = 24, k_max: int = 12, bound: int = 10 ** 15):
    def build():
        return tuple((L, k) for L in range(3, l_max + 1) for k in range(2, k_max + 1)
                     if (k - 1) ** L <= bound)

    return _cached(("cycle", l_max, k_max, bound), build)


def _burnside_pairs(n_max: int = 20, k_max: int = 10, bound: int = 10 ** 15):
    def build():
        return tuple((n, k) for n in range(3, n_max + 1) for k in range(2, k_max + 1)
                     if k ** n <= bound)

    return _cached(("burnside", n_max, k_max, bound), build)


def _recurrence_seed_pairs(n_lo: int = 3, n_hi: int = 40):
    """(a0,a1) with a_5 = 3a0+5a1 inside the Catalan index bound."""
    def build():
        return tuple((a0, a1) for a0 in range(0, n_hi // 3 + 1)
                     for a1 in range(1, n_hi // 5 + 1)
                     if n_lo <= 3 * a0 + 5 * a1 <= n_hi)

    return _cached(("recseed", n_lo, n_hi), build)


def _coin_sets(v_max: int = 9):
    """2- and 3-element coin systems from {1..v_max} with gcd 1."""
    def build():
        out = []
        for i in range(1, v_max + 1):
            for j in range(i + 1, v_max + 1):
                if math.gcd(i, j) == 1:
                    out.append((i, j))
                for k in range(j + 1, v_max + 1):
                    if math.gcd(math.gcd(i, j), k) == 1:
                        out.append((i, j, k))
        return tuple(out)

    return _cached(("coins", v_max), build)


# --------------------------------------------------------------------------
# question spinner (heavy per NL-vs-DSL rule; embeds the given surface, never
# the answer)
# --------------------------------------------------------------------------
def spin(q_core: str, surface: str, title: str, rng) -> str:
    subject = title[:1].lower() + title[1:]
    variants = [
        f"{q_core} Data: {surface}.",
        f"{title}. {q_core} Given {surface}.",
        f"Work the exact case. {q_core} Setup: {surface}.",
        f"{q_core} Here {surface}.",
        f"Task ({subject}): {q_core} Inputs: {surface}.",
        f"{q_core} Use the stated data: {surface}.",
        f"Compute exactly. {q_core} Values: {surface}.",
        f"{subject.capitalize()} — {q_core} With {surface}.",
    ]
    return rng.choice(variants)


# --------------------------------------------------------------------------
# Family 41 — bijections / involutions / encodings / Catalan / lattice paths
# --------------------------------------------------------------------------
def _b_41_1(rng):  # Bijection and Inverse Maps
    n = rng.randint(4, 7)
    images = list(range(n))
    rng.shuffle(images)
    bijection = True
    if rng.random() < 0.15:  # documented edge: collide two images
        i, j = rng.sample(range(n), 2)
        images[j] = images[i]
        bijection = False
    k = rng.randrange(n)
    surface = f"f={lst(images)} on \\{{0..{n - 1}\\}}, query k={k}"
    if bijection:
        inv = images.index(k)
        answer = str(inv)
    else:
        seen = {}
        a = b = 0
        for idx, v in enumerate(images):
            if v in seen:
                a, b = seen[v], idx
                break
            seen[v] = idx
        answer = f"not_bijection@{a},{b}"
    data = {"family": "bijection_inverse", "f": images, "k": k}

    def steps(q):
        t = Trace(q).given(surface).goal("f⁻¹(k) or collision").route("bijection")
        if bijection:
            t.eval(f"|image|={len(set(images))}=n={n} → injective")
            t.rw(f"f({images.index(k)})={k} → f⁻¹({k})={answer}")
            t.check(f"f[{answer}]={k} ✓")
        else:
            t.eval(f"|image|={len(set(images))}<n={n} → ✗")
            t.wit(f"f[{a}]=f[{b}]={images[a]}")
            t.check(f"{images[a]}={images[b]} ✓")
        return t.answer(answer).build()

    return "Return f⁻¹ at the query, or a collision witness.", surface, answer, data, steps


def _b_41_2(rng):  # Involutions and Parity Pairings
    n = rng.randint(3, 9)
    elems = list(range(n))
    rng.shuffle(elems)
    perm = list(range(n))
    i = 0
    while i + 1 < len(elems) and rng.random() < 0.7:
        a, b = elems[i], elems[i + 1]
        perm[a], perm[b] = b, a
        i += 2
    fixed = sum(1 for x in range(n) if perm[x] == x)
    pairs = (n - fixed) // 2
    surface = f"f={lst(perm)} on \\{{0..{n - 1}\\}}"
    answer = f"fixed={fixed};pairs={pairs}"
    data = {"family": "involution_pairs", "perm": perm}

    def steps(q):
        return (Trace(q).given(surface).goal("f∘f=id?, #fixed").route("involution")
                .eval(f"f(f(0))={perm[perm[0]]}=0 ✓")
                .eval(f"#\\{{x:f(x)=x\\}}={fixed}")
                .eval(f"pairs=(n−fixed)/2=({n}−{fixed})/2={pairs}")
                .check(f"{fixed}+2·{pairs}={n} ✓")
                .answer(answer).build())

    return "Verify the involution and report fixed points and transposition pairs.", surface, answer, data, steps


def _b_41_3(rng):  # Encoding and Decoding Maps
    a = rng.randint(2, 6)
    L = rng.randint(2, 5)
    no_repeat = rng.random() < 0.35 and a >= 2
    if no_repeat:
        count = a * (a - 1) ** (L - 1)
        surface = f"alphabet a={a}, length L={L}, adjacent≠"
        rule = f"a·(a−1)^(L−1)={a}·{a - 1}^{L - 1}={count}"
    else:
        count = a ** L
        surface = f"alphabet a={a}, length L={L}"
        rule = f"a^L={a}^{L}={count}"
    answer = str(count)
    data = {"family": "encoding_count", "a": a, "L": L, "no_repeat": no_repeat}

    def steps(q):
        return (Trace(q).given(surface).goal("#strings").route("encoding")
                .rw(f"count={rule}")
                .check(f"{count}>0 ✓")
                .answer(answer).build())

    return "Count the admissible strings.", surface, answer, data, steps


def _b_41_4(rng):  # Catalan Object Models
    # CANNED-POOL REPAIR (2026-08-01). Shipped `n = rng.randint(3, 8)` with a
    # single object model: 6 instances, replayed forever. Two honest axes:
    # `n` over the range whose binomial stays inside 14 digits, and the object
    # MODEL -- which is what the stage is named for and what the implementation
    # dropped. Every model counts C_n, so the oracle (`_rc_catalan`, keyed on
    # `n` alone) verifies all five without change; the `model` key is inert to
    # it and recorded for audit.
    n = rng.randint(3, 26)
    model = rng.choice(("brackets", "dyck", "polygon", "trees", "chords"))
    c2n = binom(2 * n, n)
    cat = c2n // (n + 1)
    if model == "brackets":
        surface = f"brackets: n={n} pairs, length {2 * n}"
        recover = None
        bij = ("catalan_brackets", f"#brackets(n)=C_n, n={n}")
    elif model == "dyck":
        surface = f"paths (0,0)→({n},{n}), weakly below y=x"
        recover = None
        bij = ("catalan_dyck", f"#paths(n,n)=C_n, n={n}")
    elif model == "polygon":
        surface = f"convex polygon, sides={n + 2}, triangulations"
        recover = f"n={n + 2}−2={n}"
        bij = ("catalan_polygon", f"#tri(sides)=C_(sides−2), sides={n + 2}")
    elif model == "trees":
        surface = f"binary trees, {n} internal nodes"
        recover = None
        bij = ("catalan_trees", f"#trees(n)=C_n, n={n}")
    else:
        surface = f"non-crossing matchings, {2 * n} points"
        recover = f"n={2 * n}/2={n}"
        bij = ("catalan_chords", f"#match(2n)=C_n, 2n={2 * n}")
    answer = str(cat)
    data = {"family": "catalan", "n": n, "model": model}

    def steps(q):
        t = Trace(q, max_lines=11).given(surface).goal("C_n").route("catalan")
        if recover is not None:
            t.eval(recover)
        t.use(*bij)
        t.rw("C_n=\\binom{2n}{n}/(n+1)")
        t.eval(f"\\binom{{2·{n}}}{{{n}}}=\\binom{{{2 * n}}}{{{n}}}={c2n}")
        t.eval(f"C_{n}={c2n}/{n + 1}={cat}")
        t.check(f"{n + 1}∣{c2n} ✓")
        return t.answer(answer).build()

    return "Count the objects of the stated Catalan family.", surface, answer, data, steps

def _b_41_5(rng):  # Lattice Path Reflection Atoms
    # CANNED-POOL REPAIR: up∈[2,5] x gap∈[1,4] = 16 instances. Both axes are
    # free -- the reflection identity needs only right>up-1 for a non-negative
    # count -- so widen to the range whose binomials stay inside 12 digits.
    up = rng.randint(2, 16)
    right = up + rng.randint(1, 14)
    total = binom(up + right, up)
    bad = binom(up + right, up - 1)
    good = total - bad
    surface = f"up={up}, right={right}"
    answer = str(good)
    data = {"family": "lattice_reflection", "up": up, "right": right}

    def steps(q):
        return (Trace(q).given(surface).goal("good paths").route("reflection")
                .eval(f"total=\\binom{{{up + right}}}{{{up}}}={total}")
                .use("reflection", f"bad=\\binom{{{up + right}}}{{{up - 1}}}={bad}")
                .eval(f"good={total}−{bad}={good}")
                .check(f"{good}+{bad}={total} ✓")
                .answer(answer).build())

    return "Count paths that never rise above the diagonal (total minus reflected-bad).", surface, answer, data, steps

def _b_41_6(rng):  # Combinatorial Modeling Assembly (fact chain)
    # Drawing a,b independently from [1,3] and setting n=a+b+1 makes n a sum
    # of two dice: the distribution is TRIANGULAR (peaked at n=5, sum=4 with
    # 3/9 mass) instead of flat, so C_5=42 dominates the answer (measured
    # constant_answer=50% at n=9 samples). Draw n uniformly over its full
    # range first, then pick a valid (a,b) pair with a+b=n-1 -- same bounds,
    # same math, flat n distribution.
    #
    # CANNED-POOL REPAIR (2026-08-01): that n range was [3,7] with a,b<=3,
    # which is 9 reachable (a,b) pairs. The cap on n is the binomial's digit
    # count, not the model, so n runs to 26 and a runs over every split of
    # n-1: 300 instances.
    n = rng.randint(3, 26)
    a = rng.randint(1, n - 2)
    b = n - 1 - a
    c2n = binom(2 * n, n)
    cat = c2n // (n + 1)
    surface = f"a={a}, b={b}; brackets n=a+b+1"
    answer = str(cat)
    data = {"family": "catalan_assembly", "a": a, "b": b}

    def steps(q):
        return (Trace(q, max_lines=11).given(surface).goal("C_n").route("assembly")
                .eval(f"n=a+b+1={a}+{b}+1={n}")
                .fact("F1", f"n={n}", just="eval")
                .eval(f"\\binom{{2·{n}}}{{{n}}}=\\binom{{{2 * n}}}{{{n}}}={c2n}  [F1]")
                .eval(f"C_{n}={c2n}/{n + 1}={cat}")
                .check(f"{n + 1}∣{c2n} ✓")
                .answer(answer).build())

    return "Derive n, then count balanced brackets with n pairs.", surface, answer, data, steps

# --------------------------------------------------------------------------
# Family 42 — incidence / degree feasibility / pigeonhole / coloring / EV
# --------------------------------------------------------------------------
def _b_42_1(rng):  # Incidence Double Counting
    r = rng.randint(2, 4)
    degs = [rng.randint(1, 4) for _ in range(r)]
    total = sum(degs)
    surface = f"row_degrees={lst(degs)}"
    answer = str(total)
    data = {"family": "incidence_count", "row_degrees": degs}

    def steps(q):
        chain = "+".join(str(d) for d in degs)
        return (Trace(q).given(surface).goal("#incidences").route("double_count")
                .rw(f"E=Σrow_deg={chain}={total}")
                .check(f"E=Σcol_deg={total} ✓")
                .answer(answer).build())

    return "Count incidences (ones) in the 0/1 matrix from its row sums.", surface, answer, data, steps


def _b_42_2(rng):  # Graph Degree and Extremal Bounds
    # A d-regular graph on n vertices exists iff n·d is even (handshake) and
    # d<n. Uniform (n,d) is ~78% feasible because n·d is odd only when both are
    # odd. Outcome-first: decide feasible vs infeasible ~50/50, then construct
    # (n,d) that genuinely realizes it, so neither verdict is guessable.
    if rng.random() < 0.5:  # feasible: n·d even
        n = rng.randint(4, 8)
        d = rng.randint(1, n - 1)
        while (n * d) % 2 != 0:
            n = rng.randint(4, 8)
            d = rng.randint(1, n - 1)
    else:  # infeasible: n·d odd  <=>  n odd and d odd
        n = rng.choice([5, 7])
        d = rng.choice([x for x in range(1, n) if x % 2 == 1])
    prod = n * d
    # `feasible`/`rejected:odd_degree_sum` is one bit, so a coin flip scored
    # 50% on gen_em. Both branches already COMPUTE their certificate and then
    # threw it away: the edge count m=n·d/2 that a feasible graph must have,
    # and the odd handshake sum that refutes an infeasible one.
    if prod % 2 != 0:
        answer = f"rejected,nd={prod}"
        verdict = ("wit", f"{prod}=2·{prod // 2}+1 → odd ✗", "check", f"2∤{prod} ✓")
    else:
        answer = f"feasible,m={prod // 2}"
        verdict = ("gate", f"{d}<{n} ✓", "check", f"m={prod}÷2={prod // 2} ✓")
    surface = f"n={n}, d={d}"
    data = {"family": "graph_regular", "n": n, "d": d}

    def steps(q):
        t = (Trace(q).given(surface).goal("∃ d-regular graph?").route("handshake")
             .eval(f"n·d={n}·{d}={prod}")
             .use("handshake", f"2∣Σdeg → 2∣{prod}?"))
        t.atom(verdict[0], verdict[1])
        t.atom(verdict[2], verdict[3])
        return t.answer(answer).build()

    return "Decide whether a d-regular graph on n vertices exists.", surface, answer, data, steps


def _b_42_3(rng):  # Pigeonhole with Residues and Intervals
    boxes = rng.randint(3, 7)
    objects = boxes * rng.randint(2, 5) + rng.randint(1, boxes - 1)
    q_, r_ = divmod(objects, boxes)
    forced = q_ + 1
    surface = f"objects={objects}, boxes={boxes}"
    answer = str(forced)
    data = {"family": "pigeonhole", "objects": objects, "boxes": boxes}

    def steps(q):
        return (Trace(q).given(surface).goal("forced maximum").route("pigeonhole")
                .eval(f"{objects}={boxes}·{q_}+{r_}")
                .rw(f"⌈{objects}/{boxes}⌉={forced}")
                .check(f"{boxes}·{q_}={boxes * q_}<{objects} ✓")
                .answer(answer).build())

    return "Some box holds at least how many objects?", surface, answer, data, steps


def _b_42_4(rng):  # Coloring Obstruction Proofs (chromatic count of a cycle)
    # CANNED-POOL REPAIR: L∈[3,6] x k∈[2,4] = 12 instances. The chromatic
    # polynomial of C_L is valid for every L>=3 and k>=2; the only real bound
    # is the size of (k−1)^L, so sample the pair from every (L,k) whose power
    # stays inside 15 digits.
    L, k = rng.choice(_cycle_coloring_pairs())
    count = (k - 1) ** L + (-1) ** L * (k - 1)
    surface = f"cycle length={L}, colors k={k}"
    answer = str(count)
    data = {"family": "cycle_coloring", "L": L, "k": k}

    def steps(q):
        return (Trace(q).given(surface).goal("proper colorings").route("chromatic")
                .rw(f"P(C_L,k)=(k−1)^L+(−1)^L(k−1)")
                .eval(f"({k - 1})^{L}={ff((k - 1) ** L)}")
                .eval(f"P=({k - 1})^{L}+({ff(-1 if L % 2 else 1)})·{k - 1}={ff(count)}")
                .check(f"{ff(count)}≥0 ✓")
                .answer(answer).build())

    return "Count proper k-colorings of the cycle.", surface, answer, data, steps

def _b_42_5(rng):  # Expectation Witness Arguments
    vals = [rng.randint(1, 12) for _ in range(rng.randint(3, 5))]
    total = sum(vals)
    n = len(vals)
    avg = Fraction(total, n)
    # The witness was `max(vals)`, and a "take the largest number in the
    # question" heuristic solved 100% of draws without ever computing the
    # average -- the averaging argument, which is the whole point, was
    # skippable. The LEAST value at or above the average is just as valid a
    # witness, is equally unique, and cannot be found without the comparison.
    witness = min(v for v in vals if Fraction(v) >= avg)
    index = vals.index(witness)
    below = [v for v in vals if Fraction(v) < avg]
    surface = f"values={lst(vals)}"
    answer = str(witness)
    data = {"family": "expectation_witness", "values": vals}

    def steps(q):
        t = (Trace(q).given(surface).goal("least witness ≥ average").route("averaging")
             .eval(f"Σ={'+'.join(str(v) for v in vals)}={total}")
             .eval(f"avg={total}/{n}={ff(avg)}"))
        # Rule out every smaller candidate before exhibiting the witness, so
        # minimality is established rather than asserted.
        if below:
            t = t.rw("below avg: " + ", ".join(f"{v}<{ff(avg)}" for v in sorted(below)))
        else:
            t = t.rw(f"no value <{ff(avg)}")
        return (t.wit(f"v[{index}]={witness}")
                .check(f"{witness}≥{ff(avg)} ✓")
                .answer(answer).build())

    return "Give the least value that is at least the average.", surface, answer, data, steps


def _b_42_6(rng):  # Extremal Construction Assembly (Turán triangle-free, fact chain)
    # CANNED-POOL REPAIR: n∈[3,8] = 6 instances. ex(n,K3)=⌊n²/4⌋ holds for
    # every n>=3 and the arithmetic stays four digits out to n=200.
    n = rng.randint(3, 200)
    edges = (n * n) // 4
    surface = f"n={n} vertices, triangle-free"
    answer = str(edges)
    data = {"family": "extremal_turan", "n": n}

    def steps(q):
        return (Trace(q).given(surface).goal("max edges").route("assembly")
                .fact("F1", f"n={n}", just="given")
                .use("turan", f"ex(n,K₃)=⌊n²/4⌋  [F1]")
                .eval(f"⌊{n}²/4⌋=⌊{n * n}/4⌋={edges}")
                .check(f"4·{edges}≤{n * n} ✓")
                .answer(answer).build())

    return "Maximum edges of a triangle-free graph on n vertices.", surface, answer, data, steps

# --------------------------------------------------------------------------
# Family 43 — generating functions / recurrence / ballot / Burnside / partitions
# --------------------------------------------------------------------------
def _poly_mul(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        for j, bj in enumerate(b):
            out[i + j] += ai * bj
    return out


def _b_43_1(rng):  # Generating Function Products
    f = [rng.randint(1, 4) for _ in range(rng.randint(2, 3))]
    g = [rng.randint(1, 4) for _ in range(rng.randint(2, 3))]
    prod = _poly_mul(f, g)
    d = rng.randrange(len(prod))
    coeff = prod[d]
    surface = f"f={lst(f)}, g={lst(g)} (coeff lists), target degree d={d}"
    answer = str(coeff)
    data = {"family": "coefficient_product", "f": f, "g": g, "d": d}

    def steps(q):
        contribs = [f"{f[i]}·{g[d - i]}" for i in range(len(f)) if 0 <= d - i < len(g)]
        return (Trace(q).given(surface).goal(f"[x^{d}] f·g").route("convolution")
                .rw(f"[x^{d}]=Σ f_i·g_{{{d}−i}}")
                .eval(f"={'+'.join(contribs)}={coeff}")
                .check(f"[x^{d}]={coeff} ✓")
                .answer(answer).build())

    return "Extract the target coefficient of the product f·g.", surface, answer, data, steps


def _b_43_2(rng):  # Recurrence from Denominator
    a0 = rng.randint(0, 2)
    a1 = rng.randint(1, 3)
    k = rng.randint(5, 8)
    seq = [a0, a1]
    while len(seq) <= k:
        seq.append(seq[-1] + seq[-2])
    surface = f"a_0={a0}, a_1={a1}, a_n=a_{{n−1}}+a_{{n−2}}; find a_{k}"
    answer = str(seq[k])
    data = {"family": "recurrence_value", "a0": a0, "a1": a1, "k": k}

    def steps(q):
        return (Trace(q).given(surface).goal(f"a_{k}").route("unroll")
                .eval(f"a_2={a0}+{a1}={seq[2]}, a_3={seq[1]}+{seq[2]}={seq[3]}")
                .eval(f"a_{k - 1}={seq[k - 3]}+{seq[k - 2]}={seq[k - 1]}")
                .eval(f"a_{k}={seq[k - 2]}+{seq[k - 1]}={seq[k]}")
                .check(f"{seq[k - 2]}+{seq[k - 1]}={seq[k]} ✓")
                .answer(answer).build())

    return "Compute the recurrence term a_k.", surface, answer, data, steps


def _b_43_3(rng):  # Catalan and Ballot Extraction (ballot-form identity)
    # CANNED-POOL REPAIR: n∈[3,8] = 6 instances. This family is genuinely
    # ONE-PARAMETER -- the oracle (`_rc_catalan_ballot`) recomputes
    # binom(2n,n)−binom(2n,n+1) from `n` alone, so the (a,b) ballot
    # generalisation cannot be certified without an oracle change. The honest
    # widening is the full n range whose binomial stays inside 21 digits: 38
    # instances, which is this stage's ceiling, not a target.
    n = rng.randint(3, 40)
    c2n = binom(2 * n, n)
    c2n1 = binom(2 * n, n + 1)
    cat = c2n - c2n1
    surface = f"n={n} (ballot form C_n=\\binom{{2n}}{{n}}−\\binom{{2n}}{{n+1}})"
    answer = str(cat)
    data = {"family": "catalan_ballot", "n": n}

    def steps(q):
        return (Trace(q).given(surface).goal("C_n").route("ballot")
                .eval(f"\\binom{{{2 * n}}}{{{n}}}={c2n}")
                .eval(f"\\binom{{{2 * n}}}{{{n + 1}}}={c2n1}")
                .eval(f"C_{n}={c2n}−{c2n1}={cat}")
                .check(f"{cat}+{c2n1}={c2n} ✓")
                .answer(answer).build())

    return "Compute C_n by the ballot subtraction identity.", surface, answer, data, steps

def _euler_phi(m):
    r, p, mm = m, 2, m
    while p * p <= mm:
        if mm % p == 0:
            while mm % p == 0:
                mm //= p
            r -= r // p
        p += 1
    if mm > 1:
        r -= r // mm
    return r


def _b_43_4(rng):  # Burnside Fixed-Point Tables (necklaces under rotation)
    # CANNED-POOL REPAIR: n∈[3,6] x k∈[2,3] = 8 instances. Burnside over the
    # rotation group is valid for every n>=3, k>=2; sample from every pair
    # whose largest term k^n stays inside 15 digits.
    n, k = rng.choice(_burnside_pairs())
    divisors = [d for d in range(1, n + 1) if n % d == 0]
    terms = [(_euler_phi(d), k ** (n // d)) for d in divisors]
    total = sum(phi * kv for phi, kv in terms)
    count = total // n
    surface = f"beads n={n}, colors k={k}, rotation group"
    answer = str(count)
    data = {"family": "burnside_necklace", "n": n, "k": k}

    def steps(q):
        chain = "+".join(f"{phi}·{kv}" for phi, kv in terms)
        prods = "+".join(str(phi * kv) for phi, kv in terms)
        # Evaluate the φ·kᵈ products first, then the sum of (large) terms, so the
        # Burnside sum is not one line fusing the products and a 4-term sum.
        return (Trace(q).given(surface).goal("#necklaces").route("burnside")
                .rw(f"N=(1/n)Σ_{{d∣n}}φ(d)·k^(n/d)")
                .eval(f"Σ={chain}={prods}")
                .eval(f"Σ={prods}={total}")
                .eval(f"N={total}/{n}={count}")
                .check(f"{n}∣{total} ✓")
                .answer(answer).build())

    return "Count distinct necklaces under rotation (Burnside).", surface, answer, data, steps

def _b_43_5(rng):  # Partition Product Ledgers (partitions into bounded parts)
    m = rng.randint(4, 9)
    maxpart = rng.randint(2, m)
    dp = [1] + [0] * m
    for part in range(1, maxpart + 1):
        for s in range(part, m + 1):
            dp[s] += dp[s - part]
    count = dp[m]
    surface = f"n={m}, parts ≤ {maxpart}"
    answer = str(count)
    data = {"family": "partition_count", "m": m, "maxpart": maxpart}

    def steps(q):
        return (Trace(q).given(surface).goal("#partitions").route("partition_dp")
                .rw(f"dp[s]+=dp[s−part], part=1..{maxpart}")
                .eval(f"p({m}, ≤{maxpart})={count}")
                .check(f"{count}≥1 ✓")
                .answer(answer).build())

    return "Count partitions of n into parts of bounded size.", surface, answer, data, steps


def _b_43_6(rng):  # Generating Function Assembly (fact chain: recurrence -> Catalan)
    # CANNED-POOL REPAIR: a0∈{0,1} x a1∈{1,2} = 4 instances, the narrowest
    # pool in the band. a_5=3a0+5a1, so the seed pair is bounded only by the
    # Catalan index it produces; sample uniformly from every (a0,a1) whose
    # a_5 lands in [3,40].
    a0, a1 = rng.choice(_recurrence_seed_pairs())
    seq = [a0, a1]
    while len(seq) <= 5:
        seq.append(seq[-1] + seq[-2])
    n = seq[5]
    c2n = binom(2 * n, n)
    cat = c2n // (n + 1)
    surface = f"a_0={a0}, a_1={a1}, a_n=a_{{n−1}}+a_{{n−2}}; brackets n=a_5"
    answer = str(cat)
    data = {"family": "catalan_from_recurrence", "a0": a0, "a1": a1}

    def steps(q):
        return (Trace(q, max_lines=11).given(surface).goal("C_{a_5}").route("assembly")
                .eval(f"a_2={seq[2]}, a_3={seq[3]}, a_4={seq[4]}, a_5={seq[3]}+{seq[4]}={seq[5]}")
                .fact("F1", f"a_5={n}", just="eval")
                .eval(f"\\binom{{2·{n}}}{{{n}}}=\\binom{{{2 * n}}}{{{n}}}={c2n}  [F1]")
                .eval(f"C_{n}={c2n}/{n + 1}={cat}")
                .check(f"{n + 1}∣{c2n} ✓")
                .answer(answer).build())

    return "Unroll the recurrence, then count balanced brackets with a_5 pairs.", surface, answer, data, steps

# --------------------------------------------------------------------------
# Family 44 — inequality legality/gap skills
# --------------------------------------------------------------------------
def _b_44_1(rng):  # Inequality Normalization Choices (normalize to unit sum)
    vals = [rng.randint(1, 9) for _ in range(rng.randint(2, 3))]
    total = sum(vals)
    biggest = max(vals)
    frac = Fraction(biggest, total)
    surface = f"weights={lst(vals)}"
    answer = ff(frac)
    data = {"family": "normalization", "values": vals}

    def steps(q):
        return (Trace(q).given(surface).goal("largest normalized weight").route("normalize")
                .gate(f"Σ={'+'.join(str(v) for v in vals)}={total}>0")
                .rw(f"max/Σ={biggest}/{total}={ff(frac)}")
                .check(f"{ff(frac)}≤1 ✓")
                .answer(answer).build())

    return "Normalize by the total and give the largest share.", surface, answer, data, steps


def _b_44_2(rng):  # AM-GM Legality and Equality
    a = rng.randint(1, 9)
    b = a if rng.random() < 0.2 else rng.randint(1, 9)
    gap = (a - b) ** 2
    surface = f"a={a}, b={b}"
    answer = str(gap)
    data = {"family": "amgm_gap", "a": a, "b": b}

    def steps(q):
        eqline = f"gap=0 ← a=b: {a}={b} " + ("✓" if a == b else "✗")
        return (Trace(q).given(surface).goal("(a+b)²−4ab").route("amgm")
                .eval(f"(a+b)²=({a}+{b})²={(a + b) ** 2}")
                .eval(f"4ab=4·{a}·{b}={4 * a * b}")
                .gap(f"{(a + b) ** 2}−{4 * a * b}={gap}")
                .check(f"gap=(a−b)²=({a}−{b})²={gap} ✓")
                .eq_iff(eqline)
                .answer(answer).build())

    return "Compare (a+b)² with 4ab and give the gap.", surface, answer, data, steps


def _b_44_3(rng):  # Cauchy and Engel Form
    a = rng.randint(1, 6)
    b = rng.randint(1, 6)
    x = rng.randint(1, 5)
    y = rng.randint(1, 5)
    lhs = Fraction(a * a, x) + Fraction(b * b, y)
    rhs = Fraction((a + b) ** 2, x + y)
    gap = lhs - rhs
    surface = f"a={a}, b={b}, x={x}, y={y}"
    answer = ff(gap)
    data = {"family": "cauchy_engel", "a": a, "b": b, "x": x, "y": y}

    def steps(q):
        eqline = f"a/x=b/y ← {a}/{x}={b}/{y} " + ("✓" if Fraction(a, x) == Fraction(b, y) else "✗")
        return (Trace(q).given(surface).goal("lhs−rhs").route("cauchy_engel")
                .gate(f"x+y={x + y}>0")
                .eval(f"lhs={a * a}/{x}+{b * b}/{y}={ff(lhs)}")
                .eval(f"rhs=({a}+{b})²/{x + y}={ff(rhs)}")
                .gap(f"{ff(lhs)}−{ff(rhs)}={ff(gap)}")
                .check(f"{ff(gap)}≥0 ✓")
                .eq_iff(eqline)
                .answer(answer).build())

    return "Give the Engel-form gap a²/x+b²/y−(a+b)²/(x+y).", surface, answer, data, steps


def _b_44_4(rng):  # Jensen and Tangent Preconditions (convex t^2)
    a = rng.randint(-5, 5)
    b = a if rng.random() < 0.2 else rng.randint(-5, 5)
    gap = Fraction((a - b) ** 2, 4)
    surface = f"convex f(t)=t², a={ff(a)}, b={ff(b)}"
    answer = ff(gap)
    data = {"family": "jensen_gap", "a": a, "b": b}

    def steps(q):
        eqline = f"gap=0 ← a=b: {ff(a)}={ff(b)} " + ("✓" if a == b else "✗")
        return (Trace(q).given(surface).goal("½(f(a)+f(b))−f(½(a+b))").route("jensen")
                .eval(f"½({par(a)}²+{par(b)}²)={ff(Fraction(a * a + b * b, 2))}")
                .eval(f"f(({par(a)}+{par(b)})/2)=(({par(a)}+{par(b)})/2)²={ff(Fraction((a + b) ** 2, 4))}")
                .gap(f"{ff(Fraction(a * a + b * b, 2))}−{par(Fraction((a + b) ** 2, 4))}={ff(gap)}")
                .check(f"gap=(a−b)²/4={ff(gap)} ✓")
                .eq_iff(eqline)
                .answer(answer).build())

    return "Give the Jensen gap for the convex square.", surface, answer, data, steps


def _b_44_5(rng):  # Sign-Aware Denominator Gates
    a = rng.randint(-6, 6)
    b = a + rng.randint(1, 6)  # a<b
    m = 0
    while m == 0:
        m = rng.randint(-5, 5)
    am, bm = a * m, b * m
    rel = "<" if m > 0 else ">"
    answer = f"{ff(am)}{rel}{ff(bm)}"
    surface = f"a={ff(a)}, b={ff(b)} (a<b), multiplier m={ff(m)}"
    data = {"family": "sign_gate", "a": a, "b": b, "m": m}

    def steps(q):
        gate = f"m={ff(m)}>0 → keep" if m > 0 else f"m={ff(m)}<0 → flip"
        return (Trace(q).given(surface).goal("direction of a·m vs b·m").route("sign_gate")
                .gate(f"a<b: {ff(a)}<{ff(b)} ✓")
                .rw(gate)
                .eval(f"a·m={ff(a)}·{par(m)}={ff(am)}, b·m={ff(b)}·{par(m)}={ff(bm)}")
                .check(f"{ff(am)}{rel}{ff(bm)} ✓")
                .answer(answer).build())

    return "Multiply a<b by m and give the resulting inequality.", surface, answer, data, steps


def _b_44_6(rng):  # SOS Residual Verification (complete the square)
    p = rng.randint(-6, 6)
    q_ = rng.randint(-6, 6)
    residual = Fraction(4 * q_ - p * p, 4)
    surface = f"x²+({ff(p)})x+({ff(q_)})"
    answer = ff(residual)
    data = {"family": "sos_residual", "p": p, "q": q_}

    def steps(q):
        sign = "≥0" if residual >= 0 else "<0"
        return (Trace(q).given(surface).goal("SOS residual r").route("complete_square")
                .rw(f"x²+({ff(p)})x+({ff(q_)})=(x+{par(Fraction(p, 2))})²+r")
                .eval(f"r={ff(q_)}−{par(p)}²/4={ff(residual)}")
                .check(f"{ff(residual)}{sign} ✓")
                .answer(answer).build())

    return "Complete the square and give the residual constant.", surface, answer, data, steps


# --------------------------------------------------------------------------
# Family 45 — equality / symmetric / smoothing / boundary / rearrangement
# --------------------------------------------------------------------------
def _b_45_1(rng):  # Equality Ledger First (min of a²+b² given a+b=s)
    # CANNED-POOL REPAIR: `s = rng.randint(2, 12) * 2` = 11 instances. The
    # even-only draw existed so `s//2` printed as an integer; the equality
    # case a=b=s/2 is just as exact for odd s (min = s²/2 is then a half
    # integer), and the oracle already returns ff(Fraction(s*s,2)). Rendering
    # the midpoint through `ff` covers both parities and doubles the axis.
    s = rng.randint(2, 200)
    half = Fraction(s, 2)
    # For odd s the midpoint IS s/2, so printing "s/2=s/2" is a tautology;
    # show the reduction only when there is one.
    mid = f"{s}/2" if half.denominator == 2 else f"{s}/2={ff(half)}"
    minval = Fraction(s * s, 2)
    surface = f"a+b={s}, minimize a²+b²"
    answer = ff(minval)
    data = {"family": "equality_min", "s": s}

    def steps(q):
        return (Trace(q).given(surface).goal("min a²+b²").route("equality")
                .rw(f"min at a=b={mid}")
                .eval(f"2·({ff(half)})²={ff(minval)}")
                .check(f"a²+b²≥s²/2={ff(minval)} ✓")
                .answer(answer).build())

    return "Minimize a²+b² under the fixed sum (equality case).", surface, answer, data, steps

def _b_45_2(rng):  # uvw and pqr Symmetric Reductions (power sum from p,q)
    p = rng.randint(-8, 8)
    # (p,q) must admit REAL a,b: a,b are the roots of t²−pt+q, so the premise
    # "p=a+b, q=ab" is only satisfiable when p²−4q≥0.  Sampling q freely made
    # ~28% of draws state an impossible premise and then assert a²+b²<0.
    q_ = rng.randint(-8, min(8, p * p // 4))
    val = p * p - 2 * q_
    surface = f"p=a+b={ff(p)}, q=ab={ff(q_)}"
    answer = str(val)
    data = {"family": "symmetric_powersum", "p": p, "q": q_}

    def steps(q):
        return (Trace(q).given(surface).goal("a²+b²").route("symmetric")
                .gate(f"4q=4·{par(q_)}={ff(4 * q_)}≤{par(p)}²={ff(p * p)} ✓")
                .rw(f"a²+b²=p²−2q")
                .eval(f"={par(p)}²−2·{par(q_)}={ff(val)}")
                .check(f"{ff(p * p)}−{par(2 * q_)}={ff(val)} ✓")
                .answer(answer).build())

    return "Compute a²+b² from the symmetric data p,q.", surface, answer, data, steps


def _b_45_3(rng):  # Smoothing Pair Moves
    m = rng.randint(3, 12)
    d = rng.randint(1, m - 1)
    before = (m - d, m + d)
    drop = 2 * d * d
    surface = f"before=({before[0]},{before[1]}), after=({m},{m})"
    answer = str(drop)
    data = {"family": "smoothing", "x": before[0], "y": before[1], "m": m}

    def steps(q):
        return (Trace(q).given(surface).goal("Σsq drop").route("smoothing")
                .gate(f"{before[0]}+{before[1]}={before[0] + before[1]}={m}+{m} ✓")
                .eval(f"{before[0]}²+{before[1]}²={before[0] ** 2 + before[1] ** 2}")
                .eval(f"{m}²+{m}²={2 * m * m}")
                .gap(f"{before[0] ** 2 + before[1] ** 2}−{2 * m * m}={drop}")
                .check(f"{drop}=2·{d}²={drop} ✓")
                .answer(answer).build())

    return "Sum-fixed smoothing to the equal pair: give the drop in Σ squares.", surface, answer, data, steps


def _b_45_4(rng):  # Boundary Attainment Audit (linear max on interval)
    m = 0
    while m == 0:
        m = rng.randint(-5, 5)
    b = rng.randint(-5, 5)
    lo = rng.randint(-6, 0)
    hi = lo + rng.randint(1, 6)
    at = hi if m > 0 else lo
    val = m * at + b
    where = "hi" if m > 0 else "lo"
    surface = f"f(t)={ff(m)}t+({ff(b)}) on [{ff(lo)},{ff(hi)}]"
    answer = f"{ff(val)}@{where}"
    data = {"family": "boundary_max", "m": m, "b": b, "lo": lo, "hi": hi}

    def steps(q):
        return (Trace(q).given(surface).goal("max f").route("boundary")
                .rw(f"slope {ff(m)}" + (">0 → t=hi" if m > 0 else "<0 → t=lo"))
                .eval(f"f({ff(at)})={par(m)}·{par(at)}+{par(b)}={ff(val)}")
                .check(f"max at {where}={ff(at)} ✓")
                .answer(answer).build())

    return "Maximize the linear f on the interval (report value and endpoint).", surface, answer, data, steps


def _b_45_5(rng):  # Rearrangement and Ordering
    a = sorted(rng.sample(range(1, 9), 3))
    b = sorted(rng.sample(range(1, 9), 3))
    same = sum(ai * bi for ai, bi in zip(a, b))
    rev = sum(ai * bi for ai, bi in zip(a, b[::-1]))
    surface = f"a={tuple(a)}, b={tuple(b)}"
    answer = f"same={same};rev={rev}"
    data = {"family": "rearrangement", "a": a, "b": b}

    def steps(q):
        sline = "+".join(f"{ai}·{bi}" for ai, bi in zip(a, b))
        rline = "+".join(f"{ai}·{bi}" for ai, bi in zip(a, b[::-1]))
        return (Trace(q).given(surface).goal("sorted dot, reversed dot").route("rearrangement")
                .eval(f"same={sline}={same}")
                .eval(f"rev={rline}={rev}")
                .use("rearrangement", "sorted ≥ reversed")
                .check(f"{same}≥{rev} ✓")
                .answer(answer).build())

    return "Compute the sorted-order and reversed-order dot products.", surface, answer, data, steps


def _b_45_6(rng):  # Inequality Proof Assembly II (fact chain: powersum -> gap)
    p = rng.randint(-8, 8)
    # gap IS (a−b)², so it may never be negative.  a,b are the roots of
    # t²−pt+q; they are real only when p²−4q≥0.  Sampling q freely made ~28%
    # of draws state an impossible premise and then stamp "(a−b)²=−11 ✓".
    q_ = rng.randint(-8, min(8, p * p // 4))
    powersum = p * p - 2 * q_
    gap = p * p - 4 * q_  # (a-b)^2
    surface = f"p=a+b={ff(p)}, q=ab={ff(q_)}"
    answer = str(gap)
    data = {"family": "inequality_assembly", "p": p, "q": q_}

    def steps(q):
        return (Trace(q, max_lines=11).given(surface).goal("a²+b²−2ab").route("assembly")
                .gate(f"4q=4·{par(q_)}={ff(4 * q_)}≤{par(p)}²={ff(p * p)} ✓")
                .eval(f"a²+b²=p²−2q={par(p)}²−2·{par(q_)}={ff(powersum)}")
                .fact("F1", f"a²+b²={ff(powersum)}", just="eval")
                .eval(f"2ab=2q=2·{par(q_)}={ff(2 * q_)}")
                .gap(f"{ff(powersum)}−{par(2 * q_)}={ff(gap)}  [F1]")
                .check(f"gap=(a−b)²=p²−4q={ff(gap)} ✓")
                .answer(answer).build())

    return "Assemble the AM-GM gap a²+b²−2ab from p,q.", surface, answer, data, steps


# --------------------------------------------------------------------------
# Family 46 — finite functional-equation bootstraps
# --------------------------------------------------------------------------
def _rand_map(rng, n):
    return [rng.randrange(n) for _ in range(n)]


def _b_46_1(rng):  # Substitution Node Graphs (single composition f(g(x)))
    n = rng.randint(3, 6)
    f = _rand_map(rng, n)
    g = _rand_map(rng, n)
    x = rng.randrange(n)
    gx = g[x]
    val = f[gx]
    surface = f"f={lst(f)}, g={lst(g)} on \\{{0..{n - 1}\\}}, x={x}"
    answer = str(val)
    data = {"family": "fe_composition", "f": f, "g": g, "x": x}

    def steps(q):
        return (Trace(q).given(surface).goal("f(g(x))").route("substitution")
                .eval(f"g({x})={gx}")
                .eval(f"f({gx})={val}")
                .check(f"f(g({x}))={val} ✓")
                .answer(answer).build())

    return "Evaluate the composition f(g(x)).", surface, answer, data, steps


def _b_46_2(rng):  # Fixed Point and Involution Bootstraps
    # PRIOR DEFECT (conditional-shortcut audit 2026-07-26): f(x)=top−x is the
    # UNIQUE reflection involution on {0..top}, and #fixed is a closed-form
    # function of `top`'s PARITY ALONE (fixed=1 iff top even) -- that is a
    # theorem about the reflection map, not a property this generator's
    # sampling could ever randomize away. `top` is printed verbatim in the
    # question, so reading its last digit's parity predicted the answer with
    # ~100% certainty for any FIXED top, even though the earlier fair-coin
    # fix (draw n's parity 50/50) made the GLOBAL rate an honest 50/50 --
    # global balance hid a per-draw determinism a conditional scan catches
    # immediately (worst skeleton slice measured 59.1%, and conditioning on
    # the printed top's own parity gets ~100%, not just 59%).
    #
    # Fixed by generalizing to a genuine random involution -- same
    # construction as `_b_41_2` in this file (randomly-stopped adjacent
    # transpositions on a shuffled element order), which decouples #fixed
    # from n: two draws with the same n can land on different #fixed values,
    # and the printed permutation table (not a closed formula) is what a
    # reader would have to inspect. The oracle now recomputes #fixed from the
    # listed permutation directly (see `_rc_fe_involution`), the same
    # pattern `_rc_involution_pairs` already uses for 41.2, instead of
    # hardcoding n's parity. n in [4,7] (n=3 forced a binary 1-vs-3 outcome
    # with no other option, so it is dropped); continue-probability swept
    # 0.5-0.65 (300k-trial sim per point), 0.62 minimizes the worst
    # n-conditional modal share at 38.3% -- the widest margin this
    # construction admits, well clear of both the 50% bar and per-slice
    # binomial noise at a few hundred draws.
    n = rng.randint(4, 7)
    elems = list(range(n))
    rng.shuffle(elems)
    perm = list(range(n))
    i = 0
    while i + 1 < len(elems) and rng.random() < 0.62:
        a, b = elems[i], elems[i + 1]
        perm[a], perm[b] = b, a
        i += 2
    fixed = sum(1 for x in range(n) if perm[x] == x)
    pairs = (n - fixed) // 2
    surface = f"f={lst(perm)} on \\{{0..{n - 1}\\}}"
    answer = f"involution;fixed={fixed}"
    data = {"family": "fe_involution", "perm": perm}

    def steps(q):
        return (Trace(q).given(surface).goal("f∘f=id?, #fixed").route("involution")
                .eval(f"f(f(0))={perm[perm[0]]}=0 ✓")
                .eval(f"#\\{{x:f(x)=x\\}}={fixed}")
                .check(f"{fixed}+2·{pairs}={n} ✓")
                .answer(answer).build())

    return "Verify f is an involution and count fixed points.", surface, answer, data, steps


def _b_46_3(rng):  # Injective Bootstrapping
    n = rng.randint(3, 6)
    # "injective" is one CONSTANT string, but "collision@a,b" is fragmented
    # across many distinct witnesses -- a 50/50 split still leaves "injective"
    # as the single largest answer (measured constant_answer=50%). Skew
    # toward the collision lane so the one constant string is a minority; the
    # collision witnesses stay genuinely computed from the sampled map.
    if rng.random() < 0.78:  # collision lane (majority, many distinct witnesses)
        f = _rand_map(rng, n)
        i, j = rng.sample(range(n), 2)
        f[j] = f[i]
    else:
        f = list(range(n))
        rng.shuffle(f)
    inj = len(set(f)) == n
    if inj:
        answer = "injective"
    else:
        seen = {}
        a = b = 0
        for idx, v in enumerate(f):
            if v in seen:
                a, b = seen[v], idx
                break
            seen[v] = idx
        answer = f"collision@{a},{b}"
    surface = f"f={lst(f)} on \\{{0..{n - 1}\\}}"
    data = {"family": "fe_injective", "f": f}

    def steps(q):
        t = Trace(q).given(surface).goal("injective?").route("injective")
        t.eval(f"|image|={len(set(f))}, n={n}")
        if inj:
            t.check(f"{len(set(f))}={n} → injective ✓")
        else:
            t.wit(f"f[{a}]=f[{b}]={f[a]}")
            t.check(f"{len(set(f))}<{n} ✓")
        return t.answer(answer).build()

    return "Decide injectivity, giving a collision witness if it fails.", surface, answer, data, steps


def _b_46_4(rng):  # Surjective Preimage Legality
    n = rng.randint(3, 6)
    f = _rand_map(rng, n)
    image = set(f)
    surj = len(image) == n
    y = rng.randrange(n)
    if surj:
        preimages = [i for i, v in enumerate(f) if v == y]
        answer = str(len(preimages))
    else:
        missing = sorted(set(range(n)) - image)
        answer = f"not_surjective:missing={missing[0]}"
    surface = f"f={lst(f)} on \\{{0..{n - 1}\\}}, query y={y}"
    data = {"family": "fe_surjective", "f": f, "y": y}

    def steps(q):
        t = Trace(q).given(surface).goal("#preimages of y or missing").route("surjective")
        t.eval(f"image=\\{{{','.join(str(v) for v in sorted(image))}\\}}, |image|={len(image)}")
        if surj:
            pre = [i for i, v in enumerate(f) if v == y]
            t.eval(f"f⁻¹({y})=\\{{{','.join(str(i) for i in pre)}\\}} → {len(pre)}")
            t.check(f"|image|={n} → surjective ✓")
        else:
            missing = sorted(set(range(n)) - image)
            t.wit(f"{missing[0]}∉image")
            t.check(f"{len(image)}<{n} ✓")
        return t.answer(answer).build()

    return "Count preimages of y, or report a missing value.", surface, answer, data, steps


def _b_46_5(rng):  # Idempotent and Iteration Orbits
    n = rng.randint(4, 7)
    f = _rand_map(rng, n)
    start = rng.randrange(n)
    orbit = []
    seen = set()
    x = start
    while x not in seen:
        seen.add(x)
        orbit.append(x)
        x = f[x]
    surface = f"f={lst(f)} on \\{{0..{n - 1}\\}}, start={start}"
    answer = f"orbit={orbit};length={len(orbit)}"
    data = {"family": "fe_orbit", "f": f, "start": start}

    def steps(q):
        chain = "→".join(str(v) for v in orbit)
        first = f"{chain}" if len(orbit) > 1 else f"f({start})={f[start]}"
        return (Trace(q).given(surface).goal("orbit(start)").route("iteration")
                .eval(first)
                .eval(f"f({orbit[-1]})={f[orbit[-1]]} → repeat")
                .check(f"|orbit|={len(orbit)} ✓")
                .answer(answer).build())

    return "Iterate f from the start and give its orbit.", surface, answer, data, steps


def _b_46_6(rng):  # FE Dependency Assembly (fact chain: injective on finite -> cycle)
    n = rng.randint(3, 6)
    f = list(range(n))
    rng.shuffle(f)
    start = rng.randrange(n)
    orbit = []
    x = start
    while True:
        orbit.append(x)
        x = f[x]
        if x == start:
            break
    surface = f"f={lst(f)} on \\{{0..{n - 1}\\}} (a permutation), start={start}"
    answer = str(len(orbit))
    data = {"family": "fe_cycle_length", "f": f, "start": start}

    def steps(q):
        chain = "→".join(str(v) for v in orbit) + f"→{start}"
        return (Trace(q, max_lines=11).given(surface).goal("cycle length").route("assembly")
                .eval(f"|image|={len(set(f))}=n={n} → bijection")
                .fact("F1", "f bijective → permutation", just="eval")
                .eval(f"cycle: {chain}  [F1]")
                .eval(f"length={len(orbit)}")
                .check(f"f^{len(orbit)}({start})={start} ✓")
                .answer(answer).build())

    return "Show f is a permutation, then give the cycle length of the start.", surface, answer, data, steps


# --------------------------------------------------------------------------
# Family 47 — finite FE classification / periods / contradiction / branches
# --------------------------------------------------------------------------
def _b_47_1(rng):  # Finite Additive FE Classification (f(x)=cx mod m)
    m = rng.randint(4, 9)
    c = rng.randint(1, m - 1)
    k = rng.randint(2, m - 1)
    val = (c * k) % m
    surface = f"additive f on Z_{m}, f(1)=c={c}, query k={k}"
    answer = str(val)
    data = {"family": "fe_additive", "m": m, "c": c, "k": k}

    def steps(q):
        return (Trace(q).given(surface).goal(f"f({k})").route("additive")
                .rw(f"f(x)=c·x \\bmod {m}")
                .eval(f"f({k})={c}·{k} \\bmod {m}={c * k} \\bmod {m}={val}")
                .check(f"{c * k}≡{val} \\pmod{{{m}}} ✓")
                .answer(answer).build())

    return "Classify the additive FE and evaluate f at the query.", surface, answer, data, steps


def _b_47_2(rng):  # Finite Multiplicative FE Classification (f(x)=x^e mod m)
    m = rng.randint(4, 9)
    e = rng.randint(2, 4)
    a = rng.randint(2, m - 1)
    val = pow(a, e, m)
    surface = f"multiplicative f on Z_{m}, f(x)=x^e, e={e}, query a={a}"
    answer = str(val)
    data = {"family": "fe_multiplicative", "m": m, "e": e, "a": a}

    def steps(q):
        return (Trace(q).given(surface).goal(f"f({a})").route("multiplicative")
                .rw(f"f(x)=x^{e} \\bmod {m}")
                .eval(f"{a}^{e}={a ** e}")
                .eval(f"{a ** e} \\bmod {m}={val}")
                .check(f"{a ** e}≡{val} \\pmod{{{m}}} ✓")
                .answer(answer).build())

    return "Evaluate the multiplicative FE at the query.", surface, answer, data, steps


def _b_47_3(rng):  # Periodicity from Competing Substitutions
    # Forced period = gcd(p,q). The prior fix (force a shared factor d, then
    # draw p,q as independent multiples of d) still leaves min(p,q) dividing
    # max(p,q) most of the time -- e.g. d=2 with p,q in {2,4,6,8} gives
    # gcd=min whenever the smaller value divides the larger, which it usually
    # does in such a small multiple set (measured "min_number"=81%). Draw the
    # gcd g and TWO COPRIME multipliers >=2 for p=g*m1, q=g*m2: since
    # gcd(m1,m2)=1 and both exceed 1, neither p divides q nor q divides p, so
    # gcd(p,q)=g is strictly less than min(p,q) -- "take the smaller/larger
    # number" both fail. A documented ~15% edge keeps one-divides-the-other
    # cases in the distribution.
    if rng.random() < 0.85:
        g = rng.randint(1, 4)
        coprime_pairs = [
            (m1, m2)
            for m1 in range(2, 6)
            for m2 in range(2, 6)
            if m1 != m2 and math.gcd(m1, m2) == 1
        ]
        m1, m2 = rng.choice(coprime_pairs)
        p, q_ = g * m1, g * m2
    else:  # documented edge: one divides the other, gcd == min
        d = rng.randint(1, 9)
        k = rng.randint(2, 3)
        p, q_ = d, d * k
        if rng.random() < 0.5:
            p, q_ = q_, p
    g = math.gcd(p, q_)
    surface = f"periods p={p}, q={q_}"
    answer = str(g)
    data = {"family": "fe_period", "p": p, "q": q_}

    def steps(q):
        return (Trace(q).given(surface).goal("forced period").route("period")
                .use("period_sub", f"\\gcd({p},{q_})∈periods")
                .eval(f"\\gcd({p},{q_})={g}")
                .check(f"{g}∣{p} ✓, {g}∣{q_} ✓")
                .answer(answer).build())

    return "Smallest forced period from the two competing periods.", surface, answer, data, steps


def _b_47_4(rng):  # Contradictory Substitution Paths
    # two paths compute f(t): path A = u1, path B = u2; consistent iff equal.
    # When consistent, the answer IS u2 -- the last number printed in the
    # question -- so "last_number"/"min_number" win for free (measured 56%,
    # since consistency was the majority branch at 60%). Make the clash the
    # majority branch instead: contradiction answers are "contradiction@t"
    # (never a bare number), so only the consistent lane is guessable at all.
    t = rng.randint(1, 9)
    u1 = rng.randint(1, 9)
    if rng.random() < 0.72:
        u2 = u1 + rng.choice([-2, -1, 1, 2])
    else:
        u2 = u1
    surface = f"path_a: f({t})={ff(u1)}; path_b: f({t})={ff(u2)}"
    if u1 == u2:
        answer = str(u1)
    else:
        answer = f"contradiction@{t}"
    data = {"family": "fe_contradiction", "t": t, "u1": u1, "u2": u2}

    def steps(q):
        rel = "=" if u1 == u2 else "≠"
        concl = f"consistent → f({t})={ff(u1)}" if u1 == u2 else f"clash → contradiction@{t}"
        return (Trace(q).given(surface).goal("forced value/contradiction").route("two_path")
                .eval(f"path_a → {ff(u1)}")
                .eval(f"path_b → {ff(u2)}")
                .check(f"{ff(u1)}{rel}{ff(u2)} → {concl}")
                .answer(answer).build())

    return "Reconcile the two substitution paths for f(t).", surface, answer, data, steps


def _b_47_5(rng):  # Parameterized FE Branches (count valid parameters)
    # f(x)=t x with f(f(x))=x  <=>  t^2 = 1 mod m  -> count residues.
    # The prior fix balanced {count=2, count=4} ~50/50, but with only 2
    # possible answers whichever is drawn is *always* >=50% (pigeonhole;
    # measured constant_answer=62%). Add a genuine count=8 bucket (m with
    # three independent CRT factors, e.g. 24=8*3, 40=8*5, 60=4*3*5, each
    # odd-prime/2-power factor doubling the residue count) so three answers
    # share the mass and none dominates.
    r = rng.random()
    if r < 1 / 3:
        m = rng.choice([3, 4, 5, 6, 7, 9, 10, 11, 13, 14])  # count = 2
    elif r < 2 / 3:
        m = rng.choice([8, 12, 15, 16, 20, 21])  # count = 4
    else:
        m = rng.choice([24, 40, 60])  # count = 8
    valid = [t for t in range(m) if (t * t) % m == 1 % m]
    count = len(valid)
    surface = f"f(x)=t·x on Z_{m}, condition f(f(x))=x"
    answer = str(count)
    data = {"family": "fe_parameter_branch", "m": m}

    def steps(q):
        vlist = ",".join(str(t) for t in valid)
        return (Trace(q).given(surface).goal("#valid t").route("parameter")
                .rw(f"f(f(x))=t²x=x → t²≡1 \\pmod{{{m}}}")
                .eval(f"t∈\\{{{vlist}\\}}")
                .eval(f"count={count}")
                .check(f"|\\{{t:t²≡1\\}}|={count} ✓")
                .answer(answer).build())

    return "Count the parameters t making the FE consistent.", surface, answer, data, steps


def _b_47_6(rng):  # Finite Table Rejection (verify additivity, reject with witness)
    m = rng.randint(4, 7)
    c = rng.randint(1, m - 1)
    table = [(c * x) % m for x in range(m)]
    valid = True
    wa = wb = 0
    # "valid" is one CONSTANT string; "reject@a,b" is fragmented across many
    # distinct witnesses. A 50/50 corrupt/clean split still leaves "valid" as
    # the single largest answer (measured constant_answer=50%). Skew toward
    # corrupting so the one constant string is a minority.
    if rng.random() < 0.75:  # corrupt one entry (majority; many distinct witnesses)
        idx = rng.randint(1, m - 1)
        table[idx] = (table[idx] + rng.randint(1, m - 1)) % m
    for a in range(m):
        for b in range(m):
            if table[(a + b) % m] != (table[a] + table[b]) % m:
                valid = False
                wa, wb = a, b
                break
        if not valid:
            break
    surface = f"table f={lst(table)} on Z_{m} (claims additive)"
    answer = "valid" if valid else f"reject@{wa},{wb}"
    data = {"family": "fe_table_rejection", "m": m, "table": table}

    def steps(q):
        if valid:
            chk = f"f(a+b)=f(a)+f(b) ∀ ✓"
        else:
            chk = f"f({wa}+{wb})={table[(wa + wb) % m]}≠{(table[wa] + table[wb]) % m}=f({wa})+f({wb}) ✗"
        return (Trace(q).given(surface).goal("additive? else witness").route("table_audit")
                .rw(f"check f(a+b)≡f(a)+f(b) \\pmod{{{m}}}")
                .check(chk)
                .answer(answer).build())

    return "Verify the table is additive, or reject with a witness pair.", surface, answer, data, steps


# --------------------------------------------------------------------------
# Family 48 — synthetic geometry closures
# --------------------------------------------------------------------------
_CIRCLE_PTS = {
    5: [(1, 2), (2, 1), (-1, 2), (2, -1), (1, -2), (-2, 1), (-1, -2), (-2, -1)],
    10: [(1, 3), (3, 1), (-1, 3), (3, -1), (1, -3), (-3, 1), (-1, -3), (-3, -1)],
    13: [(2, 3), (3, 2), (-2, 3), (3, -2), (2, -3), (-3, 2), (-2, -3), (-3, -2)],
    25: [(3, 4), (4, 3), (-3, 4), (4, -3), (3, -4), (-4, 3), (0, 5), (5, 0), (0, -5), (-5, 0)],
}


def _b_48_1(rng):  # Cyclic Predicate Repair
    r2 = rng.choice(list(_CIRCLE_PTS))
    on_pts = _CIRCLE_PTS[r2]
    k = rng.randint(2, 4)
    chosen = rng.sample(on_pts, k)
    off = 4 - k
    pts = list(chosen)
    for _ in range(off):
        base = rng.choice(on_pts)
        pts.append((base[0] + rng.choice([-1, 1]), base[1]))
    rng.shuffle(pts)
    on_count = sum(1 for p in pts if p[0] * p[0] + p[1] * p[1] == r2)
    surface = f"center O=(0,0), radius²={r2}, points=[{','.join(lst(p) for p in pts)}]"
    answer = str(on_count)
    data = {"family": "geo_cyclic", "r2": r2, "points": [list(p) for p in pts]}

    def steps(q):
        dists = ",".join(ff(p[0] ** 2 + p[1] ** 2) for p in pts)
        return (Trace(q).given(surface).goal("#points on circle").route("cyclic")
                .eval(f"d²=[{dists}]")
                .eval(f"#\\{{d²={r2}\\}}={on_count}")
                .check(f"count={on_count} ✓")
                .answer(answer).build())

    return "How many of the points lie on the circle?", surface, answer, data, steps


def _b_48_2(rng):  # Tangent Secant Preconditions (power of a point)
    pa = rng.randint(3, 12)
    pa2 = pa * pa
    divisors = [d for d in range(1, pa2) if pa2 % d == 0 and d < pa2]
    pb = rng.choice(divisors)
    pc = pa2 // pb
    surface = f"PA={pa} (tangent), PB={pb} (secant near)"
    answer = str(pc)
    data = {"family": "geo_power", "pa": pa, "pb": pb}

    def steps(q):
        return (Trace(q).given(surface).goal("PC").route("power_of_point")
                .use("power", f"PA²=PB·PC")
                .eval(f"PA²={pa}²={pa2}")
                .rw(f"PC={pa2}/{pb}={pc}")
                .check(f"{pb}·{pc}={pa2} ✓")
                .answer(answer).build())

    return "Compute PC from the tangent-secant power relation.", surface, answer, data, steps


def _b_48_3(rng):  # Parallel Auxiliary Lines (scale factor / cross product)
    d1 = (rng.randint(1, 5), rng.randint(-5, 5))
    if rng.random() < 0.6:  # parallel
        k = rng.randint(2, 4)
        d2 = (d1[0] * k, d1[1] * k)
        cross = 0
        answer = str(k)
    else:
        # resample BOTH components until non-collinear (incrementing one
        # component alone can leave cross invariant when d1 has a zero entry).
        d2 = (rng.randint(1, 5), rng.randint(-5, 5))
        cross = d1[0] * d2[1] - d1[1] * d2[0]
        while cross == 0:
            d2 = (rng.randint(1, 6), rng.randint(-6, 6))
            cross = d1[0] * d2[1] - d1[1] * d2[0]
        answer = f"not_parallel:cross={cross}"
    surface = f"direction u={lst(d1)}, v={lst(d2)}"
    data = {"family": "geo_parallel", "u": list(d1), "v": list(d2)}

    def steps(q):
        c = d1[0] * d2[1] - d1[1] * d2[0]
        cross_expr = f"cross={ff(d1[0])}·{par(d2[1])}−{par(d1[1])}·{par(d2[0])}"
        if c == 0:
            kk = Fraction(d2[0], d1[0]) if d1[0] else Fraction(d2[1], d1[1])
            line = f"v={ff(kk)}·u → k={ff(kk)}"
            chk = f"{cross_expr}=0 ✓"
        else:
            line = f"{cross_expr}={ff(c)}"
            chk = f"{ff(c)}≠0 → not parallel ✓"
        return (Trace(q).given(surface).goal("scale factor/cross").route("parallel")
                .eval(line)
                .check(chk)
                .answer(answer).build())

    return "Are the directions parallel (give the scale factor), else the cross value.", surface, answer, data, steps


def _b_48_4(rng):  # Angle Chase Repair (triangle angle sum)
    a = rng.randint(20, 100)
    b = rng.randint(20, 160 - a)
    c = 180 - a - b
    surface = f"∠A={a}°, ∠B={b}° in △ABC"
    answer = f"{c}"
    data = {"family": "geo_angle_sum", "a": a, "b": b}

    def steps(q):
        return (Trace(q).given(surface).goal("∠C").route("angle_sum")
                .rw(f"∠A+∠B+∠C=180°")
                .eval(f"∠C=180−{a}−{b}={c}")
                .check(f"{a}+{b}+{c}=180 ✓")
                .answer(answer).build())

    return "Find the remaining triangle angle (degrees).", surface, answer, data, steps


def _b_48_5(rng):  # Midpoint and Centroid Constructions
    A = (rng.randint(-6, 6), rng.randint(-6, 6))
    B = (rng.randint(-6, 6), rng.randint(-6, 6))
    C = (rng.randint(-6, 6), rng.randint(-6, 6))
    mid = (Fraction(A[0] + B[0], 2), Fraction(A[1] + B[1], 2))
    cen = (Fraction(A[0] + B[0] + C[0], 3), Fraction(A[1] + B[1] + C[1], 3))
    surface = f"A={lst(A)}, B={lst(B)}, C={lst(C)}"
    answer = f"mid=({ff(mid[0])},{ff(mid[1])});centroid=({ff(cen[0])},{ff(cen[1])})"
    data = {"family": "geo_midpoint_centroid", "A": list(A), "B": list(B), "C": list(C)}

    def steps(q):
        return (Trace(q).given(surface).goal("mid(AB), centroid").route("centroid")
                .eval(f"mid=(({ff(A[0])}+{par(B[0])})/2,({ff(A[1])}+{par(B[1])})/2)"
                      f"=({ff(mid[0])},{ff(mid[1])})")
                .eval(f"cen=(Σx/3,Σy/3)=({ff(cen[0])},{ff(cen[1])})")
                .check(f"3·cen_x={ff(A[0] + B[0] + C[0])} ✓")
                .answer(answer).build())

    return "Compute the midpoint of AB and the centroid.", surface, answer, data, steps


def _b_48_6(rng):  # Synthetic Geometry Assembly II (fact chain: midpoint -> centroid)
    A = (rng.randint(-6, 6), rng.randint(-6, 6))
    B = (rng.randint(-6, 6), rng.randint(-6, 6))
    C = (rng.randint(-6, 6), rng.randint(-6, 6))
    mid = (Fraction(A[0] + B[0], 2), Fraction(A[1] + B[1], 2))
    cen = (Fraction(2 * mid[0] + C[0], 3), Fraction(2 * mid[1] + C[1], 3))
    surface = f"A={lst(A)}, B={lst(B)}, C={lst(C)}"
    answer = f"({ff(cen[0])},{ff(cen[1])})"
    data = {"family": "geo_centroid_assembly", "A": list(A), "B": list(B), "C": list(C)}

    def steps(q):
        return (Trace(q, max_lines=11).given(surface).goal("centroid via midpoint").route("assembly")
                .eval(f"mid=(({ff(A[0])}+{par(B[0])})/2,({ff(A[1])}+{par(B[1])})/2)"
                      f"=({ff(mid[0])},{ff(mid[1])})")
                .fact("F1", f"mid=({ff(mid[0])},{ff(mid[1])})", just="eval")
                .eval(f"cen=(2·mid+C)/3=({ff(cen[0])},{ff(cen[1])})  [F1]")
                .check(f"3·cen_x=2·{par(mid[0])}+{par(C[0])} ✓")
                .answer(answer).build())

    return "Assemble the centroid from the AB midpoint and C.", surface, answer, data, steps


# --------------------------------------------------------------------------
# Family 49 — transform geometry (complex / inversion / barycentric / roots)
# --------------------------------------------------------------------------
def _b_49_1(rng):  # Complex Rotation Geometry
    a = rng.randint(-6, 6)
    b = rng.randint(-6, 6)
    w = rng.choice([(0, 1), (0, -1), (-1, 0)])  # i, -i, -1
    # (a+bi)(w0+w1 i)
    re = a * w[0] - b * w[1]
    im = a * w[1] + b * w[0]
    surface = f"z={cx(a, b)}, w={cx(w[0], w[1])}"
    answer = cx(re, im)
    data = {"family": "geo_complex_mul", "a": a, "b": b, "w": list(w)}

    def steps(q):
        return (Trace(q).given(surface).goal("w·z").route("complex")
                .rw(f"w·z=({cx(a, b)})({cx(w[0], w[1])})")
                .eval(f"re={ff(a)}·{par(w[0])}−{par(b)}·{par(w[1])}={ff(re)}, "
                      f"im={ff(a)}·{par(w[1])}+{par(b)}·{par(w[0])}={ff(im)}")
                .check(f"|z|²={ff(a * a + b * b)}=|w·z|² ✓")
                .answer(answer).build())

    return "Multiply z by the unit w.", surface, answer, data, steps


def _b_49_2(rng):  # Inversion Circle-Line Choices
    r = rng.randint(3, 12)
    r2 = r * r
    divisors = [d for d in range(1, r2) if r2 % d == 0]
    op = rng.choice(divisors)
    img = r2 // op
    surface = f"radius R={r}, OP={op}"
    answer = str(img)
    data = {"family": "geo_inversion", "r": r, "op": op}

    def steps(q):
        return (Trace(q).given(surface).goal("OP′").route("inversion")
                .rw(f"OP′=R²/OP={r2}/{op}={img}")
                .check(f"{op}·{img}={r2}=R² ✓")
                .answer(answer).build())

    return "Compute the inverse point distance OP′=R²/OP.", surface, answer, data, steps


def _b_49_3(rng):  # Barycentric and Mass Points (1-D center of mass)
    n = rng.randint(2, 3)
    masses = [rng.randint(1, 5) for _ in range(n)]
    xs = [rng.randint(-6, 6) for _ in range(n)]
    total = sum(masses)
    num = sum(m * x for m, x in zip(masses, xs))
    com = Fraction(num, total)
    surface = f"masses={lst(masses)}, positions={lst(xs)}"
    answer = ff(com)
    data = {"family": "geo_barycentric", "masses": masses, "xs": xs}

    def steps(q):
        wsum = "+".join(f"{ff(m)}·{par(x)}" for m, x in zip(masses, xs))
        return (Trace(q).given(surface).goal("center of mass").route("barycentric")
                .gate(f"Σm={'+'.join(ff(m) for m in masses)}={ff(total)}>0")
                .eval(f"Σm·x={wsum}={ff(num)}")
                .rw(f"com={ff(num)}/{par(total)}={ff(com)}")
                .check(f"{ff(total)}·{par(com)}={ff(num)} ✓")
                .answer(answer).build())

    return "Compute the 1D center of mass.", surface, answer, data, steps


def _b_49_4(rng):  # Roots of Unity Geometry
    n = rng.randint(3, 8)
    k = rng.randint(0, 3 * n)
    wrapped = k % n
    angle = Fraction(wrapped * 360, n)
    surface = f"order n={n}, index k={k}"
    answer = ff(angle)
    data = {"family": "geo_roots_unity", "n": n, "k": k}

    def steps(q):
        return (Trace(q).given(surface).goal("angle of ζ^k (deg)").route("roots_unity")
                .rw(f"k \\bmod {n}={k} \\bmod {n}={wrapped}")
                .eval(f"angle={wrapped}·360/{n}={ff(angle)}")
                .check(f"0≤{ff(angle)}<360 ✓")
                .answer(answer).build())

    return "Angle (degrees) of the k-th power of the primitive root.", surface, answer, data, steps


def _b_49_5(rng):  # Similarity and Homothety Chains
    n1, d1 = rng.randint(1, 5), rng.randint(2, 5)
    n2, d2 = rng.randint(1, 5), rng.randint(2, 5)
    x = rng.randint(1, 20)
    k = Fraction(n1, d1) * Fraction(n2, d2)
    img = k * x
    surface = f"scales {n1}/{d1}, {n2}/{d2}; x={x}, center=0"
    answer = ff(img)
    data = {"family": "geo_homothety", "n1": n1, "d1": d1, "n2": n2, "d2": d2, "x": x}

    def steps(q):
        return (Trace(q).given(surface).goal("image of x").route("homothety")
                .eval(f"k={n1}/{d1}·{n2}/{d2}={ff(k)}")
                .eval(f"x′={x}·{ff(k)}={ff(img)}")
                .check(f"({x}·{n1}/{d1})·{n2}/{d2}={ff(img)} ✓")
                .answer(answer).build())

    return "Apply the two homothety scales in sequence to x.", surface, answer, data, steps


def _b_49_6(rng):  # Transform Geometry Assembly (fact chain: rotate then scale)
    a = rng.randint(-6, 6)
    b = rng.randint(-6, 6)
    # F1: rotate by i -> (-b + a i); F2: scale by k
    r1, i1 = -b, a
    k = rng.randint(2, 4)
    r2, i2 = k * r1, k * i1
    surface = f"z={cx(a, b)}; rotate by i, then scale by k={k}"
    answer = cx(r2, i2)
    data = {"family": "geo_transform_assembly", "a": a, "b": b, "k": k}

    def steps(q):
        return (Trace(q, max_lines=11).given(surface).goal("scale(rotate(z))").route("assembly")
                .eval(f"i·z=i({cx(a, b)})={cx(r1, i1)}")
                .fact("F1", f"w={cx(r1, i1)}", just="eval")
                .eval(f"{k}·w={k}·({cx(r1, i1)})={cx(r2, i2)}  [F1]")
                .check(f"{k}·{par(r1)}={ff(r2)} ✓")
                .answer(answer).build())

    return "Rotate z by i, then scale by k.", surface, answer, data, steps


# ==========================================================================
# Band-D stage 50 (number theory closure) — number-theory helpers
# ==========================================================================
def _is_prime(n):
    if n < 2:
        return False
    i = 2
    while i * i <= n:
        if n % i == 0:
            return False
        i += 1
    return True


def _factorize(n):
    f = {}
    d, m = 2, n
    while d * d <= m:
        while m % d == 0:
            f[d] = f.get(d, 0) + 1
            m //= d
        d += 1
    if m > 1:
        f[m] = f.get(m, 0) + 1
    return f


def _divisors(n):
    ds = [1]
    for p, e in _factorize(n).items():
        ds = [d * p ** k for d in ds for k in range(e + 1)]
    return sorted(ds)


def _phi(n):
    r = n
    for p in _factorize(n):
        r -= r // p
    return r


def _mult_order(a, n):  # requires gcd(a,n)==1
    o, cur = 1, a % n
    while cur != 1:
        cur = (cur * a) % n
        o += 1
    return o


def _vp(n, p):
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    return v


def _isqrt(n):
    if n < 0:
        return -1
    r = int(n ** 0.5)
    while r * r > n:
        r -= 1
    while (r + 1) * (r + 1) <= n:
        r += 1
    return r


def _factstr(f):
    return "·".join(f"{p}^{e}" if e > 1 else f"{p}" for p, e in sorted(f.items()))


# --------------------------------------------------------------------------
# 50.1 Valuations and LTE Gates
# --------------------------------------------------------------------------
def _b_50_1(rng):
    if rng.random() < 0.75:  # p-adic valuation via factor ladder
        p = rng.choice([2, 3, 5, 7])
        maxk = {2: 5, 3: 4, 5: 3, 7: 3}[p]
        k = rng.randint(1, maxk)
        m = rng.choice([x for x in range(1, 10) if x % p != 0])
        n = p ** k * m
        surface = f"p={p}, n={n}"
        answer = str(k)
        data = {"family": "nt_valuation", "p": p, "n": n}

        def steps(q):
            t = Trace(q, max_lines=12).given(surface).goal(f"v_{p}({n})").route("valuation")
            cur = n
            for _ in range(k):
                nxt = cur // p
                t.rw(f"{cur}={p}·{nxt}")
                cur = nxt
            t.gate(f"{p}∤{cur}")
            t.check(f"{p}^{k}·{cur}={p ** k}·{cur}={n} ✓")
            return t.answer(answer).build()

        return f"Largest power of {p} dividing {n}.", surface, answer, data, steps
    # LTE: v_p(a^n − b^n) = v_p(a−b) + v_p(n), p odd, p∤a,b, p∣a−b
    p = rng.choice([3, 5, 7])
    b = rng.choice([x for x in range(2, 7) if x % p != 0])
    a = b + p  # a−b=p so p∣a−b and p∤a
    n = rng.randint(2, 3)
    va, vn = _vp(a - b, p), _vp(n, p)
    ans_v = va + vn
    val = a ** n - b ** n
    surface = f"p={p}, a={a}, b={b}, n={n}"
    answer = str(ans_v)
    data = {"family": "nt_lte", "p": p, "a": a, "b": b, "n": n}

    def steps(q):
        return (Trace(q, max_lines=11).given(surface).goal(f"v_{p}({a}^{n}−{b}^{n})").route("lte")
                .gate(f"{p}∣{a}−{b}={a - b}; {p}∤{a}; {p}∤{b}")
                .use("lte", f"v_{p}({a}^{n}−{b}^{n})=v_{p}({a}−{b})+v_{p}({n})")
                .eval(f"v_{p}({a - b})={va}, v_{p}({n})={vn}")
                .rw(f"={va}+{vn}={ans_v}")
                .check(f"{a}^{n}−{b}^{n}={val}, v_{p}={ans_v} ✓")
                .answer(answer).build())

    return f"Compute v_{p} of {a}^{n}−{b}^{n} by LTE.", surface, answer, data, steps


# --------------------------------------------------------------------------
# 50.2 family — multiplicative order
# --------------------------------------------------------------------------
_ORDER_MODULI = [5, 7, 9, 11, 14, 15, 18]


def _order_trace(q, a, n, ordv, phi, divs, goalname="order"):
    t = Trace(q, max_lines=12).given(f"a={a}, n={n}").goal(f"\\operatorname{{ord}}_{{{n}}}({a})").route(goalname)
    t.eval(f"φ({n})={phi}")
    t.use("ord∣φ", "\\operatorname{ord}∈{" + ",".join(str(d) for d in divs) + "}")
    for d in divs:
        if d > ordv:
            break
        v = pow(a, d, n)
        t.eval(f"{a}^{d}={v}" + ("≡1" if d == ordv else "≢1"))
    t.check(f"{ordv}∣{phi} ✓")
    return t


def _b_50_2(rng):
    n = rng.choice(_ORDER_MODULI)
    a = rng.choice([x for x in range(2, n) if math.gcd(x, n) == 1])
    phi, ordv = _phi(n), _mult_order(a, n)
    surface = f"a={a}, n={n}"
    answer = str(ordv)
    data = {"family": "nt_order", "a": a, "n": n}

    def steps(q):
        return _order_trace(q, a, n, ordv, phi, _divisors(phi)).answer(answer).build()

    return f"Multiplicative order of {a} modulo {n}.", surface, answer, data, steps


def _b_50_2_1(rng):  # Order Coprimality: reject when gcd>1
    n = rng.choice(_ORDER_MODULI)
    if rng.random() < 0.35:  # non-coprime reject lane
        bad = [x for x in range(2, n) if math.gcd(x, n) > 1]
        a = rng.choice(bad) if bad else 0
        g = math.gcd(a, n)
        surface = f"a={a}, n={n}"
        answer = "undefined"
        data = {"family": "nt_order_coprime", "a": a, "n": n}

        def steps(q):
            return (Trace(q).given(surface).goal(f"\\operatorname{{ord}}_{{{n}}}({a})").route("order")
                    .gate(f"\\gcd({a},{n})={g}≠1 ✗")
                    .qed("no order: a is not a unit")
                    .answer(answer).build())

        return f"Order of {a} modulo {n} (guard coprimality).", surface, answer, data, steps
    a = rng.choice([x for x in range(2, n) if math.gcd(x, n) == 1])
    phi, ordv = _phi(n), _mult_order(a, n)
    surface = f"a={a}, n={n}"
    answer = str(ordv)
    data = {"family": "nt_order_coprime", "a": a, "n": n}

    def steps(q):
        t = Trace(q, max_lines=12).given(surface).goal(f"\\operatorname{{ord}}_{{{n}}}({a})").route("order")
        t.gate(f"\\gcd({a},{n})=1 ✓")
        t.eval(f"φ({n})={phi}")
        for d in _divisors(phi):
            if d > ordv:
                break
            v = pow(a, d, n)
            t.eval(f"{a}^{d}={v}" + ("≡1" if d == ordv else "≢1"))
        t.check(f"{ordv}∣{phi} ✓")
        return t.answer(answer).build()

    return f"Order of {a} modulo {n} (guard coprimality).", surface, answer, data, steps


def _b_50_2_2(rng):  # Order Minimality: answer = true order given a claim
    n = rng.choice(_ORDER_MODULI)
    a = rng.choice([x for x in range(2, n) if math.gcd(x, n) == 1])
    phi, ordv = _phi(n), _mult_order(a, n)
    mult = rng.randint(2, 3)
    claimed = ordv * mult  # a deliberately non-minimal claim
    surface = f"a={a}, n={n}, claimed order={claimed}"
    answer = str(ordv)
    data = {"family": "nt_order_minimal", "a": a, "n": n, "claimed": claimed}

    def steps(q):
        return (Trace(q, max_lines=11).given(surface).goal("true order").route("minimality")
                .eval(f"φ({n})={phi}")
                .eval(f"{a}^{ordv}={pow(a, ordv, n)}≡1")
                .gate(f"{ordv}<{claimed} → claim not minimal")
                .check(f"{ordv}∣{claimed} ✓")
                .answer(answer).build())

    return f"Give the true order of {a} modulo {n} (claim {claimed}).", surface, answer, data, steps


def _b_50_2_3(rng):  # Order Divisibility: answer = index φ(n)/ord
    n = rng.choice(_ORDER_MODULI)
    a = rng.choice([x for x in range(2, n) if math.gcd(x, n) == 1])
    phi, ordv = _phi(n), _mult_order(a, n)
    index = phi // ordv
    surface = f"a={a}, n={n}"
    answer = str(index)
    data = {"family": "nt_order_index", "a": a, "n": n}

    def steps(q):
        return (Trace(q, max_lines=11).given(surface).goal(f"φ({n})/\\operatorname{{ord}}").route("index")
                .eval(f"φ({n})={phi}")
                .eval(f"\\operatorname{{ord}}_{{{n}}}({a})={ordv}")
                .use("ord∣φ", f"φ/\\operatorname{{ord}}={phi}/{ordv}={index}")
                .check(f"{ordv}·{index}={phi} ✓")
                .answer(answer).build())

    return f"Index of the subgroup generated by {a} modulo {n}.", surface, answer, data, steps


def _b_50_2_4(rng):  # Order Cycle Ledger: enumerate the power cycle, answer = length
    n = rng.choice([5, 7, 9, 11, 14])
    a = rng.choice([x for x in range(2, n) if math.gcd(x, n) == 1])
    ordv = _mult_order(a, n)
    cycle = []
    cur = a % n
    for _ in range(ordv):
        cycle.append(cur)
        cur = (cur * a) % n
    surface = f"a={a}, n={n}"
    answer = str(ordv)
    data = {"family": "nt_order_cycle", "a": a, "n": n}

    def steps(q):
        chain = "→".join(str(x) for x in cycle) + "→1"
        return (Trace(q, max_lines=11).given(surface).goal("cycle length").route("cycle")
                .eval(f"{a}^1={cycle[0]}")
                .eval(f"powers: {chain}")
                .eval(f"length={ordv}")
                .check(f"{a}^{ordv}={pow(a, ordv, n)}≡1 ✓")
                .answer(answer).build())

    return f"Length of the power cycle of {a} modulo {n}.", surface, answer, data, steps


# --------------------------------------------------------------------------
# 50.3 family — exponent reduction with theorem routing
# --------------------------------------------------------------------------
def _pow_reduce_steps(q, a, E, n, period, route, gcd_ok=True, factline=None):
    r = E % period
    if r == 0:
        r = period
    residue = pow(a, E, n)
    t = Trace(q, max_lines=12).given(f"a={a}, E={E}, n={n}").goal(f"{a}^{E} \\bmod {n}").route(route)
    t.gate(f"\\gcd({a},{n})=1")
    if factline:
        t.eval(factline)
    t.use(route, f"{a}^{period}≡1 \\pmod{{{n}}}")
    t.rw(f"{E}={E // period}·{period}+{E % period}")
    t.eval(f"{a}^{E}≡{a}^{E % period} \\pmod{{{n}}}")
    t.eval(f"{a}^{E % period}={pow(a, E % period, n) if E % period else 1}≡{residue}")
    t.check(f"{a}^{E} \\bmod {n}={residue} ✓")
    return t, residue


def _b_50_3(rng):  # auto-routed fermat/euler + reject
    roll = rng.random()
    if roll < 0.15:  # reject: gcd>1
        n = rng.choice([10, 12, 15, 14])
        a = rng.choice([x for x in range(2, n) if math.gcd(x, n) > 1])
        E = rng.randint(20, 99)
        g = math.gcd(a, n)
        surface = f"a={a}, E={E}, n={n}"
        answer = "no_theorem:gcd>1"
        data = {"family": "nt_power_select", "a": a, "E": E, "n": n}

        def steps(q):
            return (Trace(q).given(surface).goal(f"{a}^{E} \\bmod {n}").route("select")
                    .gate(f"\\gcd({a},{n})={g}≠1 ✗")
                    .qed("Fermat/Euler need a unit")
                    .answer(answer).build())

        return f"Compute {a}^{E} mod {n} (route a power theorem).", surface, answer, data, steps
    if roll < 0.575:  # fermat (n prime)
        n = rng.choice([7, 11, 13, 17, 19])
        a = rng.choice([x for x in range(2, n) if x % n != 0])
        period = n - 1
        route = "fermat"
        factline = None
    else:  # euler (n composite, coprime)
        n = rng.choice([9, 10, 14, 15, 16, 21])
        a = rng.choice([x for x in range(2, n) if math.gcd(x, n) == 1])
        period = _phi(n)
        route = "euler"
        factline = f"φ({n})={period}, {n}={_factstr(_factorize(n))}"
    E = period * rng.randint(3, 15) + rng.randint(1, period - 1)
    surface = f"a={a}, E={E}, n={n}"
    _, residue = _pow_reduce_steps("x", a, E, n, period, route, factline=factline)
    answer = str(residue)
    data = {"family": "nt_power_select", "a": a, "E": E, "n": n}

    def steps(q):
        t, _ = _pow_reduce_steps(q, a, E, n, period, route, factline=factline)
        return t.answer(answer).build()

    return f"Compute {a}^{E} mod {n} (route a power theorem).", surface, answer, data, steps


def _b_50_3_1(rng):  # Fermat prime gate
    n = rng.choice([7, 11, 13, 17, 19])
    a = rng.choice([x for x in range(2, n)])
    period = n - 1
    E = period * rng.randint(3, 15) + rng.randint(1, period - 1)
    surface = f"a={a}, E={E}, p={n}"
    _, residue = _pow_reduce_steps("x", a, E, n, period, "fermat")
    answer = str(residue)
    data = {"family": "nt_fermat", "a": a, "E": E, "n": n}

    def steps(q):
        t, _ = _pow_reduce_steps(q, a, E, n, period, "fermat")
        return t.answer(answer).build()

    return f"Reduce {a}^{E} mod {n} by Fermat.", surface, answer, data, steps


def _b_50_3_2(rng):  # Euler phi gate
    n = rng.choice([9, 10, 14, 15, 16, 21, 25])
    a = rng.choice([x for x in range(2, n) if math.gcd(x, n) == 1])
    period = _phi(n)
    # "first_number" (= a, the base) scores 35-56% by coincidence: a^E mod n
    # equals a itself whenever E-1 is a multiple of ord(a), which is common
    # for small-order units (e.g. a=n-1 has ord=2, so parity of E decides it).
    # Reject-resample so that coincidence is a <=15% edge, not the modal case.
    for _ in range(12):
        E = period * rng.randint(3, 15) + rng.randint(1, period - 1)
        if pow(a, E, n) != a or rng.random() < 0.15:
            break
    surface = f"a={a}, E={E}, n={n}"
    fl = f"φ({n})={period}, {n}={_factstr(_factorize(n))}"
    _, residue = _pow_reduce_steps("x", a, E, n, period, "euler", factline=fl)
    answer = str(residue)
    data = {"family": "nt_euler", "a": a, "E": E, "n": n}

    def steps(q):
        t, _ = _pow_reduce_steps(q, a, E, n, period, "euler", factline=fl)
        return t.answer(answer).build()

    return f"Reduce {a}^{E} mod {n} by Euler.", surface, answer, data, steps


def _b_50_3_3(rng):  # Wilson prime gate: (p-1)! mod p = p-1
    # CANNED-POOL REPAIR: `rng.choice([5,7,11,13,17])` = 5 instances, the
    # whole stage. Wilson's theorem holds for every prime, so draw from every
    # odd prime below 500 (93 of them). The oracle re-tests primality itself.
    p = rng.choice(_odd_primes())
    answer = str(p - 1)
    surface = f"p={p}"
    data = {"family": "nt_wilson", "p": p}

    def steps(q):
        return (Trace(q).given(surface).goal(f"({p}−1)! \\bmod {p}").route("wilson")
                .gate(f"{p} prime ✓")
                .use("wilson", f"({p}−1)!≡−1 \\pmod{{{p}}}")
                .rw(f"−1≡{p}−1={p - 1} \\pmod{{{p}}}")
                .check(f"{p}−1={p - 1} ✓")
                .answer(answer).build())

    return f"Compute ({p}−1)! modulo {p} by Wilson.", surface, answer, data, steps

def _b_50_3_4(rng):  # Power Theorem Selection: answer = reduced exponent E mod period
    if rng.random() < 0.5:
        n = rng.choice([7, 11, 13, 17])
        period = n - 1
        route = "fermat"
    else:
        n = rng.choice([9, 10, 14, 15, 16])
        period = _phi(n)
        route = "euler"
    a = rng.choice([x for x in range(2, n) if math.gcd(x, n) == 1])
    E = period * rng.randint(3, 20) + rng.randint(1, period - 1)
    r = E % period
    surface = f"a={a}, E={E}, n={n}"
    answer = str(r)
    data = {"family": "nt_exponent_reduce", "a": a, "E": E, "n": n}

    def steps(q):
        pfact = f"φ({n})={period}" if route == "euler" else f"{n}−1={period}"
        return (Trace(q, max_lines=11).given(surface).goal(f"reduced exponent E \\bmod \\operatorname{{ord}}").route(route)
                .gate(f"\\gcd({a},{n})=1")
                .eval(f"period: {pfact}")
                .rw(f"{E} \\bmod {period}={r}")
                .check(f"{a}^{E}≡{a}^{r} \\pmod{{{n}}} ✓")
                .answer(answer).build())

    return f"Reduce the exponent E={E} for {a}^E mod {n}.", surface, answer, data, steps


# --------------------------------------------------------------------------
# 50.4 Modulus Selection (square residue impossibility / witness)
# --------------------------------------------------------------------------
def _b_50_4(rng):
    # m=3,4 dropped: their ONLY squares are {0,1}, so whenever the square lane
    # fires the root x literally equals r (0->0, 1->1) -- "first_number" (=r,
    # the residue named right after x^2≡) scored 100% there. The wider pool
    # below always has a genuine nontrivial square (root != r).
    m = rng.choice([5, 7, 8, 9, 11, 13])
    squares_map: dict[int, int] = {}
    for x in range(m):
        squares_map.setdefault((x * x) % m, x)
    squares = sorted(squares_map)
    non_squares = [x for x in range(m) if x not in squares]
    nontrivial = [s for s in squares if squares_map[s] not in (0, 1)]
    # Outcome-first sampling (mirrors sibling 50.5): promote the residue lane so
    # "none" is a minority, AND weight the residue toward roots with a LARGER
    # x (root=2 is available for every m>=5 via r=4, so uniform-among-nontrivial
    # over-samples answer "2"; weighting by root spreads 2,3,4,5,6 evenly).
    if rng.random() < 0.70 or not non_squares:
        if nontrivial:
            r = rng.choices(nontrivial, weights=[squares_map[s] for s in nontrivial], k=1)[0]
        else:
            r = rng.choice(squares)
    else:
        r = rng.choice(non_squares)
    surface = f"r={r}, m={m}"
    if r in squares:
        x = squares_map[r]
        answer = str(x)
    else:
        answer = "none"
    data = {"family": "nt_modulus_select", "r": r, "m": m}

    def steps(q):
        setstr = "{" + ",".join(str(s) for s in squares) + "}"
        t = Trace(q, max_lines=11).given(surface).goal(f"x with x^2≡{r} \\pmod{{{m}}}, or none").route("mod_reduce")
        t.eval(f"squares \\bmod {m}={setstr}")
        if r in squares:
            x = squares_map[r]
            t.inv(f"{x}^2={x * x}≡{r} \\pmod{{{m}}}")
            t.check(f"{x}^2 \\bmod {m}={r} ✓")
        else:
            t.gate(f"{r}∉{setstr} ✗")
            t.qed(f"{r}∉ squares")
        return t.answer(answer).build()

    return f"Find x with x²≡{r} (mod {m}), or show none exists.", surface, answer, data, steps


# --------------------------------------------------------------------------
# 50.5 Quadratic Residue Tables (q sampled from residues AND non-residues)
# --------------------------------------------------------------------------
def _b_50_5(rng):
    p = rng.choice([5, 7, 11, 13])
    qrs = sorted({(x * x) % p for x in range(1, p)})
    nonqrs = [x for x in range(1, p) if x not in qrs]
    # Outcome-first sampling: promote the residue lane so "none" is a minority.
    # Exactly half of 1..p-1 are non-residues, so uniform q gives 50% "none";
    # bias toward residues (the real-answer lane) to drop that below 0.40.
    if rng.random() < 0.7 or not nonqrs:
        q_ = rng.choice(qrs)
    else:
        q_ = rng.choice(nonqrs)
    surface = f"q={q_}, p={p}"
    if q_ in qrs:
        x = next(x for x in range(1, p) if (x * x) % p == q_)
        answer = str(x)
    else:
        answer = "none"
    data = {"family": "nt_qr", "q": q_, "p": p}

    def steps(q):
        setstr = "{" + ",".join(str(s) for s in qrs) + "}"
        t = Trace(q, max_lines=11).given(surface).goal(f"√{q_} \\pmod{{{p}}} or none").route("qr")
        t.eval(f"QR \\bmod {p}={setstr}")
        if q_ in qrs:
            x = next(x for x in range(1, p) if (x * x) % p == q_)
            t.inv(f"{x}^2={x * x}≡{q_} \\pmod{{{p}}}")
            t.check(f"{x}^2 \\bmod {p}={q_} ✓")
        else:
            t.gate(f"{q_}∉{setstr} ✗")
            t.qed(f"{q_}∉ QR")
        return t.answer(answer).build()

    return f"Is {q_} a quadratic residue mod {p}? Give a root or none.", surface, answer, data, steps


# --------------------------------------------------------------------------
# 50.6 Divisor Function Ledgers (τ / σ / φ from factorization)
# --------------------------------------------------------------------------
def _b_50_6(rng):
    n = rng.choice([12, 18, 24, 36, 48, 60, 72, 90, 100])
    which = rng.choice(["tau", "sigma", "phi"])
    f = _factorize(n)
    if which == "tau":
        val = 1
        for e in f.values():
            val *= e + 1
        gname, opname = f"τ({n})", "τ"
    elif which == "sigma":
        val = 1
        for p, e in f.items():
            val *= (p ** (e + 1) - 1) // (p - 1)
        gname, opname = f"σ({n})", "σ"
    else:
        val = _phi(n)
        gname, opname = f"φ({n})", "φ"
    surface = f"n={n}"
    answer = str(val)
    data = {"family": "nt_divisor_function", "n": n, "which": which}

    def steps(q):
        fs = _factstr(f)
        t = Trace(q, max_lines=11).given(surface).goal(gname).route("divisor_function")
        t.rw(f"{n}={fs}")
        if which == "tau":
            prod = "·".join(f"({e}+1)" for e in f.values())
            t.use("τ multiplicative", f"τ({fs})={prod}")
            t.eval(f"={'·'.join(str(e + 1) for e in f.values())}={val}")
        elif which == "sigma":
            terms = "·".join(f"σ({p}^{e})" for p, e in f.items())
            t.use("σ multiplicative", f"σ({fs})={terms}")
            t.eval(f"={'·'.join(str((p ** (e + 1) - 1) // (p - 1)) for p, e in f.items())}={val}")
        else:
            terms = "·".join(f"{p}^{e}(1−1/{p})" if e > 1 else f"({p}−1)" for p, e in f.items())
            t.use("φ multiplicative", f"φ({fs})={terms}")
            t.eval(f"φ({n})={val}")
        t.check(f"{opname}({n})={val} ✓")
        return t.answer(answer).build()

    return f"Compute {gname[0]} of {n} from its factorization.", surface, answer, data, steps


# ==========================================================================
# Band-D stage 51 (number theory: CRT / descent / Vieta / Pell / assembly)
# ==========================================================================
def _crt(a1, m1, a2, m2):
    L = m1 * m2 // math.gcd(m1, m2)
    for x in range(L):
        if x % m1 == a1 % m1 and x % m2 == a2 % m2:
            return x
    return None


def _pell_fundamental(D):
    y = 1
    while True:
        v = D * y * y + 1
        r = _isqrt(v)
        if r * r == v:
            return r, y
        y += 1


def _pell_step(D, x, y):
    return x * x + D * y * y, 2 * x * y  # (x+y√D)^2 = (x²+Dy²) + 2xy√D


def _b_51_1(rng):  # Non-coprime CRT
    m1 = rng.choice([4, 6, 8, 9, 10])
    m2 = rng.choice([6, 9, 10, 14, 15])
    while m2 == m1:
        m2 = rng.choice([6, 9, 10, 14, 15])
    g = math.gcd(m1, m2)
    a1 = rng.randrange(m1)
    # Outcome-first sampling: CRT is solvable iff a1≡a2 (mod g). Uniform a2
    # makes ~1/g of pairs incompatible; promote the compatible (real-answer)
    # lane so the "none" verdict is a minority. When g==1 every pair is
    # compatible, so the incompatible branch is empty and falls through.
    r = a1 % g
    compat = [x for x in range(m2) if x % g == r]
    incompat = [x for x in range(m2) if x % g != r]
    if rng.random() < 0.7 or not incompat:
        a2 = rng.choice(compat)
    else:
        a2 = rng.choice(incompat)
    sol = _crt(a1, m1, a2, m2)
    surface = f"x≡{a1} \\pmod{{{m1}}}, x≡{a2} \\pmod{{{m2}}}"
    answer = "none" if sol is None else str(sol)
    data = {"family": "nt_crt", "a1": a1, "m1": m1, "a2": a2, "m2": m2}

    def steps(q):
        t = Trace(q, max_lines=11).given(surface).goal("min x≥0").route("crt")
        if sol is None:
            t.gate(f"\\gcd({m1},{m2})={g}; {a1 % g}≠{a2 % g} \\pmod{{{g}}} ✗")
            t.qed("incompatible residues")
        else:
            k0 = (sol - a2) // m2
            t.gate(f"\\gcd({m1},{m2})={g}; {a1 % g}={a2 % g} \\pmod{{{g}}} ✓")
            t.rw(f"x={m2}k+{a2}")
            t.sub(f"{m2}k+{a2}≡{a1} \\pmod{{{m1}}} → k={k0}")
            t.eval(f"x={m2}·{k0}+{a2}={sol}")
            t.check(f"{sol} \\bmod {m1}={sol % m1}; {sol} \\bmod {m2}={sol % m2} ✓")
        return t.answer(answer).build()

    return "Smallest nonnegative simultaneous solution, or none.", surface, answer, data, steps


def _euclid_chain(a, b):
    out, x, y = [], a, b
    while y != 0:
        out.append((x, y, x // y, x % y))
        x, y = y, x % y
    return out, x


def _euclid_pair_balanced(rng, lo=20, hi=80, maxlen=6):
    """Sample (a,b,chain,gcd) for Euclidean descent with a balanced gcd.

    A uniform pair on [lo,hi] is coprime ~61% of the time (6/π²), collapsing the
    terminal gcd answer to "1". Half the time we force a shared factor so the
    gcd is honestly non-trivial. The gcd is always the true gcd — this only
    diversifies the instance space, never the reported value.
    """
    while True:
        if rng.random() < 0.5:
            a = rng.randint(lo, hi)
            b = rng.randint(4, a - 1)
        else:
            d = rng.choice([2, 3, 4, 5, 6, 7])
            a = d * rng.randint(4, hi // d)
            b = d * rng.randint(1, a // d - 1)
            if a > hi or b < 4:
                continue
        chain, g = _euclid_chain(a, b)
        if len(chain) <= maxlen:
            return a, b, chain, g


def _b_51_2(rng):  # Euclidean descent -> gcd
    a, b, chain, g = _euclid_pair_balanced(rng)
    surface = f"start=({a},{b}), map=(a,b)→(b, a \\bmod b)"
    answer = str(g)
    data = {"family": "nt_descent_euclid", "a": a, "b": b}

    def steps(q):
        t = Trace(q, max_lines=12).given(surface).goal("terminal first entry").route("descent")
        for (X, Y, Q, R) in chain:
            t.rw(f"{X}={Q}·{Y}+{R} → ({Y},{R})")
        t.gate("second entry 0 → halt")
        t.check(f"{g}∣{a}, {g}∣{b} ✓")
        return t.answer(answer).build()

    return "Run the Euclidean descent to termination; report the terminal first entry.", surface, answer, data, steps


def _b_51_2_1(rng):  # halving descent -> step count
    n = rng.randint(8, 250)
    seq, x = [], n
    while x > 1:
        seq.append(x)
        x //= 2
    cnt = len(seq)
    surface = f"start={n}, map=x→⌊x/2⌋"
    answer = str(cnt)
    data = {"family": "nt_descent_halving", "n": n}

    def steps(q):
        chain = "→".join(str(v) for v in seq) + "→1"
        return (Trace(q, max_lines=11).given(surface).goal("steps to reach 1").route("descent")
                .eval(f"{chain}")
                .eval(f"steps={cnt}")
                .check(f"⌊{n}/2^{cnt}⌋=1 ✓")
                .answer(answer).build())

    return "How many ⌊x/2⌋ steps reduce the start to 1?", surface, answer, data, steps


def _b_51_2_2(rng):  # Euclidean descent -> step count
    while True:
        a = rng.randint(20, 90)
        b = rng.randint(4, a - 1)
        chain, g = _euclid_chain(a, b)
        if 2 <= len(chain) <= 6:
            break
    cnt = len(chain)
    surface = f"start=({a},{b}), map=(a,b)→(b, a \\bmod b)"
    answer = str(cnt)
    data = {"family": "nt_descent_steps", "a": a, "b": b}

    def steps(q):
        t = Trace(q, max_lines=12).given(surface).goal("#division steps").route("descent")
        for (X, Y, Q, R) in chain:
            t.rw(f"{X}={Q}·{Y}+{R} → ({Y},{R})")
        t.eval(f"steps={cnt}")
        t.check(f"terminal gcd={g} ✓")
        return t.answer(answer).build()

    return "Count the division steps of the Euclidean descent.", surface, answer, data, steps


def _b_51_2_3(rng):  # valuation descent -> v_p
    p = rng.choice([2, 3, 5])
    k = rng.randint(1, 5)
    m = rng.choice([x for x in range(1, 10) if x % p != 0])
    n = p ** k * m
    surface = f"p={p}, n={n}, map=x→x/{p} while {p}∣x"
    answer = str(k)
    data = {"family": "nt_descent_valuation", "p": p, "n": n}

    def steps(q):
        t = Trace(q, max_lines=12).given(surface).goal(f"descent depth (=v_{p})").route("descent")
        cur = n
        for _ in range(k):
            t.rw(f"{cur}→{cur // p}")
            cur //= p
        t.gate(f"{p}∤{cur} → halt")
        t.check(f"{p}^{k}·{cur}={n} ✓")
        return t.answer(answer).build()

    return f"How many times does x→x/{p} apply before {p}∤x?", surface, answer, data, steps


def _b_51_2_4(rng):  # lexicographic pair descent -> terminal pair
    a, b, chain, g = _euclid_pair_balanced(rng)
    surface = f"start=({a},{b}), map=(a,b)→(b, a \\bmod b)"
    answer = f"{g},0"
    data = {"family": "nt_descent_lex", "a": a, "b": b}

    def steps(q):
        t = Trace(q, max_lines=12).given(surface).goal("terminal pair (lex-min)").route("descent")
        for (X, Y, Q, R) in chain:
            t.rw(f"({X},{Y})→({Y},{R})")
        t.gate("second entry 0 → lex-minimal")
        t.check(f"gcd={g} ✓")
        return t.answer(answer).build()

    return "Report the lex-minimal terminal pair of the descent.", surface, answer, data, steps


def _b_51_3(rng):  # Vieta second root via sum
    r1 = rng.randint(2, 12)
    r2 = rng.randint(1, r1 - 1) if r1 > 1 else 1
    S, P = r1 + r2, r1 * r2
    surface = f"x²−{S}x+{P}=0, one root r1={r1}"
    answer = str(r2)
    data = {"family": "nt_vieta_root", "S": S, "P": P, "r1": r1}

    def steps(q):
        return (Trace(q, max_lines=11).given(surface).goal("other root r2").route("vieta")
                .use("vieta", f"r1+r2={S}, r1·r2={P}")
                .rw(f"r2={S}−{r1}={r2}")
                .gate(f"{r1}·{r2}={P} ✓")
                .check(f"{r2}²−{S}·{r2}+{P}={r2 * r2 - S * r2 + P} ✓")
                .answer(answer).build())

    return "Find the other root by Vieta's sum relation.", surface, answer, data, steps


def _b_51_3_1(rng):  # Vieta second root via product
    r1 = rng.randint(2, 12)
    r2 = rng.randint(1, 9)
    S, P = r1 + r2, r1 * r2
    surface = f"x²−{S}x+{P}=0, one root r1={r1}"
    answer = str(r2)
    data = {"family": "nt_vieta_root", "S": S, "P": P, "r1": r1}

    def steps(q):
        return (Trace(q, max_lines=11).given(surface).goal("other root r2").route("vieta")
                .use("vieta", f"r1·r2={P}")
                .rw(f"r2={P}/{r1}={r2}")
                .gate(f"{r1}+{r2}={S} ✓")
                .check(f"{r2}²−{S}·{r2}+{P}={r2 * r2 - S * r2 + P} ✓")
                .answer(answer).build())

    return "Find the other root by Vieta's product relation.", surface, answer, data, steps


def _b_51_3_2(rng):  # Vieta integrality gate: roots pair or none
    S = rng.randint(3, 16)
    if rng.random() < 0.5:  # perfect-square discriminant
        r1 = rng.randint(1, S - 1)
        r2 = S - r1
        P = r1 * r2
    else:
        P = rng.randint(1, S * S // 4 + 5)
    disc = S * S - 4 * P
    root = _isqrt(disc) if disc >= 0 else -1
    surface = f"x²−{S}x+{P}=0"
    if disc >= 0 and root * root == disc and (S + root) % 2 == 0:
        lo, hi = (S - root) // 2, (S + root) // 2
        answer = f"{lo},{hi}"
    else:
        answer = "none"
    data = {"family": "nt_vieta_integral", "S": S, "P": P}

    def steps(q):
        t = Trace(q, max_lines=11).given(surface).goal("integer roots/none").route("vieta")
        t.eval(f"disc={S}²−4·{par(P)}={ff(disc)}")
        if answer != "none":
            t.eval(f"√{ff(disc)}={ff(root)}")
            t.rw(f"roots=({S}±{ff(root)})/2={answer}")
            t.check(f"{ff(lo)}+{par(hi)}={S}, {ff(lo)}·{par(hi)}={P} ✓")
        else:
            if disc < 0:
                t.gate(f"disc={ff(disc)}<0 ✗")
            else:
                t.gate(f"√{ff(disc)}∉ℤ or parity ✗")
            t.qed("no integer roots")
        return t.answer(answer).build()

    return "Give the integer roots, or none.", surface, answer, data, steps


def _b_51_3_3(rng):  # Vieta positivity gate
    r1 = rng.randint(3, 14)
    r2 = rng.randint(1, r1 - 1)
    S, P = r1 + r2, r1 * r2
    surface = f"x²−{S}x+{P}=0, root r1={r1}"
    answer = str(r2)
    data = {"family": "nt_vieta_root", "S": S, "P": P, "r1": r1}

    def steps(q):
        return (Trace(q, max_lines=11).given(surface).goal("descent root r2").route("vieta")
                .use("vieta", f"r2={S}−r1")
                .rw(f"r2={S}−{r1}={r2}")
                .gate(f"0<{r2}<{r1} → descends")
                .check(f"{r1}·{r2}={P} ✓")
                .answer(answer).build())

    return "Give the smaller (descent) root and confirm positivity.", surface, answer, data, steps


def _b_51_3_4(rng):  # Vieta descent step
    r1 = rng.randint(4, 15)
    r2 = rng.randint(1, r1 - 1)
    S, P = r1 + r2, r1 * r2
    surface = f"x²−{S}x+{P}=0, current root {r1}"
    answer = str(r2)
    data = {"family": "nt_vieta_root", "S": S, "P": P, "r1": r1}

    def steps(q):
        return (Trace(q, max_lines=11).given(surface).goal("descent root").route("vieta")
                .use("vieta", f"r1+r'={S}")
                .rw(f"r'={S}−{r1}={r2}")
                .gate(f"{r2}<{r1} → strictly descends")
                .check(f"{r2}²−{S}·{r2}+{P}=0 ✓")
                .answer(answer).build())

    return "Apply one Vieta descent step from the current root.", surface, answer, data, steps


def _b_51_4(rng):  # Multiplicative function merge tau/sigma of coprime product
    m = rng.choice([4, 8, 9, 25, 27])
    n = rng.choice([5, 7, 11, 13, 49])
    while math.gcd(m, n) != 1:
        n = rng.choice([5, 7, 11, 13, 49])
    which = rng.choice(["tau", "sigma"])

    def tau(k):
        v = 1
        for e in _factorize(k).values():
            v *= e + 1
        return v

    def sig(k):
        v = 1
        for p, e in _factorize(k).items():
            v *= (p ** (e + 1) - 1) // (p - 1)
        return v

    fn = tau if which == "tau" else sig
    op = "τ" if which == "tau" else "σ"
    fm, fn_, fmn = fn(m), fn(n), fn(m * n)
    surface = f"m={m}, n={n} (coprime)"
    answer = str(fmn)
    data = {"family": "nt_mult_merge", "m": m, "n": n, "which": which}

    def steps(q):
        return (Trace(q, max_lines=11).given(surface).goal(f"{op}({m}·{n})").route("multiplicative")
                .gate(f"\\gcd({m},{n})=1")
                .eval(f"{op}({m})={fm}, {op}({n})={fn_}")
                .use(f"{op} multiplicative", f"{op}({m * n})={op}({m})·{op}({n})={fm}·{fn_}={fmn}")
                .check(f"{op}({m * n})={fmn} ✓")
                .answer(answer).build())

    return f"Compute {op} of the coprime product m·n.", surface, answer, data, steps


def _b_51_5(rng):  # Pell: one step from fundamental
    # CANNED-POOL REPAIR: `rng.choice([2,3,5,6,7,8,10,11,12])` = 9 instances.
    # The list existed to dodge the D whose fundamental solution explodes
    # (D=61 needs y=226153980). Replaced by the computed table of every
    # non-square D<=1000 whose fundamental has y<=12 -- 202 of them, all with
    # x<=377, and all cheap for the oracle's own uncapped search to re-find.
    D, x0, y0 = rng.choice(_pell_table())
    x1, y1 = _pell_step(D, x0, y0)
    surface = f"D={D}, fundamental=({x0},{y0})"
    answer = f"{x1};{y1}"
    data = {"family": "nt_pell_step", "D": D, "x": x0, "y": y0}

    def steps(q):
        return (Trace(q, max_lines=11).given(surface).goal("next solution").route("pell")
                .gate(f"{x0}²−{D}·{y0}²={x0 * x0 - D * y0 * y0}=1 ✓")
                .use("pell_step", f"(x,y)→(x²+{D}y², 2xy)")
                .eval(f"x'={x0}²+{D}·{y0}²={x1}, y'=2·{x0}·{y0}={y1}")
                .check(f"{x1}²−{D}·{y1}²={x1 * x1 - D * y1 * y1}=1 ✓")
                .answer(answer).build())

    return "Apply one Pell composition step to the fundamental solution.", surface, answer, data, steps

def _b_51_5_1(rng):  # Pell nonsquare gate
    # CANNED-POOL REPAIR: 9 non-square D and 4 square rejects = 13 instances.
    # Both lanes widen: every perfect square r² for r in [2,30] on the reject
    # side, the computed small-fundamental table on the accept side.
    # Reject weight dropped 0.30 -> 0.15 to match this module's own documented
    # "<=15% edge lanes" rule. At 0.30 the single answer "undefined" carried
    # 30.8% of all draws AND is echoed by the question's "or undefined", so it
    # was both the modal answer and a guessable one.
    if rng.random() < 0.15:  # reject: D a perfect square
        r = rng.randint(2, 30)
        D = r * r
        surface = f"D={D}"
        answer = "undefined"
        data = {"family": "nt_pell_gate", "D": D}

        def steps(q):
            return (Trace(q).given(surface).goal("fundamental solution?").route("pell")
                    .gate(f"{r}²={D} square ✗")
                    .qed("Pell needs non-square D")
                    .answer(answer).build())

        return f"Fundamental solution of x²−{D}y²=1, or undefined.", surface, answer, data, steps
    D, x0, y0 = rng.choice(_pell_table())
    surface = f"D={D}"
    answer = f"{x0};{y0}"
    data = {"family": "nt_pell_gate", "D": D}

    def steps(q):
        return (Trace(q, max_lines=11).given(surface).goal("fundamental solution").route("pell")
                .gate(f"{_isqrt(D)}²={_isqrt(D) ** 2}≠{D} → non-square ✓")
                .eval(f"least y: {D}·{y0}²+1={D * y0 * y0 + 1}={x0}²")
                .rw(f"(x,y)=({x0};{y0})")
                .check(f"{x0}²−{D}·{y0}²=1 ✓")
                .answer(answer).build())

    return f"Fundamental solution of x²−{D}y²=1, or undefined.", surface, answer, data, steps

def _b_51_5_2(rng):  # Pell fundamental seed by search
    # CANNED-POOL REPAIR: 9 hardcoded D. This lane renders ONE trace line per
    # y tried, so max_lines=12 caps the search at y0<=6 -- that bound is real
    # and is why the D list existed. Widening keeps the bound and takes every
    # non-square D<=1000 that satisfies it: 141 instances.
    D, x0, y0 = rng.choice(_pell_table(y_max=6))
    surface = f"D={D}, equation x²−{D}y²=1"
    answer = f"{x0};{y0}"
    data = {"family": "nt_pell_seed", "D": D}

    def steps(q):
        t = Trace(q, max_lines=12).given(surface).goal("fundamental (x,y)").route("pell")
        for y in range(1, y0 + 1):
            v = D * y * y + 1
            r = _isqrt(v)
            mark = "=" + f"{r}²" if r * r == v else "≠□"
            t.eval(f"y={y}: {D}·{y}²+1={v}{mark}")
        t.rw(f"(x,y)=({x0};{y0})")
        t.check(f"{x0}²−{D}·{y0}²=1 ✓")
        return t.answer(answer).build()

    return f"Find the fundamental solution of x²−{D}y²=1 by search.", surface, answer, data, steps

def _b_51_5_3(rng):  # Pell recurrence step from a given current solution
    # CANNED-POOL REPAIR: `rng.choice([2,3,6,7,8])` = 5 instances. Same
    # computed table; the third solution stays inside 10 digits across it.
    D, x0, y0 = rng.choice(_pell_table())
    x1, y1 = _pell_step(D, x0, y0)  # current = second solution
    x2, y2 = x0 * x1 + D * y0 * y1, x0 * y1 + y0 * x1
    surface = f"D={D}, seed=({x0},{y0}), current=({x1},{y1})"
    answer = f"{x2};{y2}"
    data = {"family": "nt_pell_recur", "D": D, "x0": x0, "y0": y0, "x1": x1, "y1": y1}

    def steps(q):
        return (Trace(q, max_lines=11).given(surface).goal("next solution").route("pell")
                .gate(f"{x1}²−{D}·{y1}²={x1 * x1 - D * y1 * y1}=1 ✓")
                .use("pell_recur", f"(x',y')=(x₀x+{D}y₀y, x₀y+y₀x)")
                .eval(f"x'={x0}·{x1}+{D}·{y0}·{y1}={x2}, y'={x0}·{y1}+{y0}·{x1}={y2}")
                .check(f"{x2}²−{D}·{y2}²={x2 * x2 - D * y2 * y2}=1 ✓")
                .answer(answer).build())

    return "Advance the current Pell solution one recurrence step.", surface, answer, data, steps

def _b_51_5_4(rng):  # Pell ledger: the 2nd solution (index 2)
    # CANNED-POOL REPAIR: `rng.choice([2,3,6,7,8])` = 5 instances.
    D, x0, y0 = rng.choice(_pell_table())
    x1, y1 = _pell_step(D, x0, y0)
    surface = f"D={D}, fundamental=({x0},{y0})"
    answer = f"{x1};{y1}"
    data = {"family": "nt_pell_ledger", "D": D, "x0": x0, "y0": y0}

    def steps(q):
        return (Trace(q, max_lines=11).given(surface).goal("2nd solution").route("pell")
                .eval(f"sol₁=({x0},{y0})")
                .use("pell_step", f"sol₂=(x²+{D}y², 2xy)")
                .eval(f"sol₂=({x0}²+{D}·{y0}², 2·{x0}·{y0})=({x1},{y1})")
                .check(f"{x1}²−{D}·{y1}²=1 ✓")
                .answer(answer).build())

    return "List the second Pell solution.", surface, answer, data, steps

def _b_51_6(rng):  # NT assembly II (CRT -> tau) fact chain, C2
    m1 = rng.choice([4, 6])
    m2 = rng.choice([9, 10, 15])
    a1, a2 = rng.randrange(m1), rng.randrange(m2)
    sol = _crt(a1, m1, a2, m2)
    while sol is None or sol == 0:
        a1, a2 = rng.randrange(m1), rng.randrange(m2)
        sol = _crt(a1, m1, a2, m2)
    tau = 1
    for e in _factorize(sol).values():
        tau *= e + 1
    surface = f"x≡{a1} \\pmod{{{m1}}}, x≡{a2} \\pmod{{{m2}}}"
    answer = str(tau)
    data = {"family": "nt_crt_tau", "a1": a1, "m1": m1, "a2": a2, "m2": m2}

    def steps(q):
        k0 = (sol - a2) // m2
        fs = _factstr(_factorize(sol))
        return (Trace(q, max_lines=11).given(surface).goal("τ(x)").route("assembly")
                .sub(f"x={m2}k+{a2}≡{a1} \\pmod{{{m1}}} → k={k0}")
                .fact("F1", f"x={m2}·{k0}+{a2}={sol}", just="crt")
                .rw(f"{sol}={fs}  [F1]")
                .use("τ multiplicative", f"τ({fs})={tau}")
                .check(f"{sol} \\bmod {m1}={sol % m1}, {sol} \\bmod {m2}={sol % m2} ✓")
                .answer(answer).build())

    # 2026-11-06 (W-GFIX39; W-RC50 §8 B-5): the solutions are a class mod
    # lcm(m1, m2), and the old question did not say which member x is. The trace
    # takes the least k >= 0 and the draw loop above rejects x = 0, so x is the
    # least positive member; the question now says so. τ of the least member and
    # of the next one differ on 237/400 draws.
    return "Solve the system for the least positive x, then count the divisors of x.", surface, answer, data, steps


# ==========================================================================
# Band-D stage 52 (analysis: limits / continuity / series)
# ==========================================================================
def _b_52_1(rng):  # Sequence limit witnesses — minimal N
    L = rng.randint(1, 6)
    c = rng.randint(2, 9)
    s = rng.randint(1, 5)
    e_den = rng.randint(3, 12)
    prod = c * e_den
    N = prod - s + 1  # least n with c/(n+s) < 1/e_den
    surface = f"a_n={L}+{c}/(n+{s}), ε=1/{e_den}"
    answer = str(N)
    data = {"family": "an_minimal_witness", "L": L, "c": c, "s": s, "e_den": e_den}

    def steps(q):
        return (Trace(q).given(surface).goal("min N").route("limit_witness")
                .rw(f"|a_n−{L}|={c}/(n+{s})")
                .rw(f"{c}/(n+{s})<1/{e_den} ↔ n+{s}>{prod}")
                .rw(f"n>{prod}−{s}={prod - s}")
                .wit(f"N={prod - s}+1={N}")
                .check(f"n={N}: {prod}<{N}+{s}={N + s} ✓, n={N - 1}: {prod}={N - 1}+{s} ✗")
                .answer(answer).build())

    return "Give the least N with |a_n−L| below ε for all n≥N.", surface, answer, data, steps


def _lin_n(a: int, b: int) -> str:
    """Render the linear form ``a·n+b`` without the dead ``1n``/``+0`` tokens."""
    head = "n" if a == 1 else f"{a}n"
    if b == 0:
        return head
    return f"{head}+{b}"


def _b_52_2(rng):  # Monotone bounded convergence — limit = leading-coeff ratio
    # 2026-07-25: the limit p/r used to DEBUT on `rw: a_n→p/r (leading coeffs)`
    # (67% uncomputed-atom in scripts/audit_magic_steps.py). It is now derived:
    # divide numerator and denominator by n, send q/n and t/n to 0, then read
    # the quotient off the remaining constants. Ranges widened 6→9 so the limit
    # ranges over every coprime p/r with p,r ≤ 9 (23 → 55 distinct answers).
    p = rng.randint(1, 9)
    r = rng.randint(1, 9)
    while math.gcd(p, r) != 1:
        r = rng.randint(1, 9)
    q_ = rng.randint(0, 9)
    t = rng.randint(1, 9)
    k = q_ * r - p * t  # numerator of a_n − p/r; its sign IS the monotonicity
    while k == 0:
        q_ = rng.randint(0, 9)
        k = q_ * r - p * t
    L = Fraction(p, r)
    num, den = _lin_n(p, q_), _lin_n(r, t)
    surface = f"a_n=({num})/({den})"
    answer = ff(L)
    data = {"family": "an_monotone_limit", "p": p, "q": q_, "r": r, "t": t}

    def steps(q):
        direction = "increasing" if k < 0 else "decreasing"
        sign = "<" if k < 0 else ">"
        a1 = Fraction(p + q_, r + t)
        rden = den if r == 1 else f"{r}({den})"
        # p, q_, r, t are stated in the question as the coefficients of `pn+q`
        # / `rn+t`; `_literals` cannot see a digit glued to a variable ("7n"),
        # so they are declared grounded explicitly.
        return (Trace(q, extra_literals=(p, q_, r, t), max_lines=11,
                      strict_grounding=True)
                .given(surface).goal("lim a_n").route("monotone_bounded")
                .rw(f"a_n=({p}+{q_}/n)/({r}+{t}/n) [÷n]")
                .gate(f"{q_}/n→0, {t}/n→0")
                .eval(f"lim a_n=({p}+0)/({r}+0)={p}/{r}={answer}")
                .eval(f"a_n−{answer}=({q_}·{r}−{p}·{t})/({rden})"
                      f"={par(k)}/({rden})")
                .gate(f"{ff(k)}{sign}0 → a_n{sign}{answer} → {direction}")
                # falsifiable: evaluates the sequence at n=1 and compares it to
                # the claimed limit in the direction the gate just asserted.
                .check(f"a_1=({p}+{q_})/({r}+{t})={ff(a1)}{sign}{answer} ✓")
                .answer(answer).build())

    return "Give the limit of the monotone bounded sequence.", surface, answer, data, steps


def _b_52_3(rng):  # Epsilon-delta linear witnesses — δ = ε/|m|
    eps = rng.randint(1, 9)
    reject = rng.random() < 0.12
    if reject:
        m = 0
        surface = f"f(x)={m}x, ε={eps}"
        answer = "any"
        data = {"family": "epsilon_delta_linear", "m": m, "eps": eps}

        def steps(q):
            return (Trace(q).given(surface).goal("largest δ").route("epsilon_delta")
                    .rw(f"|{m}x−{m}a|={m}=0<{eps}")
                    .gate(f"slope {m}=0 → |f(x)−f(a)|=0<{eps} ∀x")
                    .check(f"0<{eps} ✓ for every δ")
                    .answer(answer).build())

        return "Give the largest δ forcing |f(x)−f(a)|<ε, or any.", surface, answer, data, steps
    m = rng.choice([x for x in range(-6, 7) if x != 0])
    am = abs(m)
    while math.gcd(eps, am) != 1:
        eps = rng.randint(1, 9)
    delta = Fraction(eps, am)
    surface = f"f(x)={ff(m)}x, ε={eps}"
    answer = ff(delta)
    data = {"family": "epsilon_delta_linear", "m": m, "eps": eps}

    def steps(q):
        return (Trace(q).given(surface).goal("largest δ").route("epsilon_delta")
                .rw(f"|{ff(m)}x−{par(m)}a|={am}|x−a|")
                .rw(f"{am}|x−a|<{eps} ↔ |x−a|<{eps}/{am}")
                .wit(f"δ={eps}/{am}={ff(delta)}")
                .check(f"|x−a|<{ff(delta)} → {am}|x−a|<{eps} ✓")
                .answer(answer).build())

    return "Give the largest δ forcing |f(x)−f(a)|<ε, or any.", surface, answer, data, steps


def _b_52_4(rng):  # Continuity classification (3-way verdict)
    lL = rng.randint(0, 9)
    # Outcome-first: jump/continuous/removable at ~1/3 each (was 0.4/0.3/0.3,
    # constant_answer="jump" scored ~50-62% on small samples).
    jump = rng.random() < 1 / 3
    if jump:
        lR = lL + rng.choice([-3, -2, -1, 1, 2, 3])
        fc = rng.randint(0, 9)
        verdict = "jump"
    else:
        lR = lL
        removable = rng.random() < 0.5
        fc = lL + (rng.choice([-3, -2, -1, 1, 2, 3]) if removable else 0)
        verdict = "removable" if fc != lL else "continuous"
    surface = f"lim⁻={ff(lL)}, lim⁺={ff(lR)}, f(c)={ff(fc)}"
    answer = verdict
    data = {"family": "continuity_classification", "lL": lL, "lR": lR, "fc": fc}

    def steps(q):
        t = Trace(q).given(surface).goal("classify").route("continuity")
        if lL != lR:
            t.gate(f"{ff(lL)}≠{ff(lR)} → limit ✗")
            t.case("no two-sided limit → jump")
            t.check(f"{ff(lL)}≠{ff(lR)} ✓")
        else:
            t.gate(f"{ff(lL)}={ff(lR)} → limit={ff(lL)}")
            rel = "=" if fc == lL else "≠"
            t.gate(f"limit {rel} f(c): {ff(lL)}{rel}{ff(fc)}")
            t.case(f"limit exists ∧ {'=' if fc == lL else '≠'} value → {verdict}")
            t.check(f"{ff(lL)}={ff(lR)} ✓, {ff(lL)}{rel}{ff(fc)} ✓")
        return t.answer(answer).build()

    return "Classify the point: continuous, removable, or jump.", surface, answer, data, steps


def _b_52_5(rng):  # Supremum/infimum ledgers — bound + attainment
    lo = rng.randint(-6, 4)
    hi = lo + rng.randint(2, 8)
    left_closed = rng.random() < 0.5
    right_closed = rng.random() < 0.5
    which = rng.choice(["sup", "hi", "inf", "lo"])
    ask_sup = which in ("sup", "hi")
    val = hi if ask_sup else lo
    closed = right_closed if ask_sup else left_closed
    status = "attained" if closed else "approached"
    lb = "[" if left_closed else "("
    rb = "]" if right_closed else ")"
    notation = f"{lb}{ff(lo)},{ff(hi)}{rb}"
    surface = f"S={notation}"
    answer = f"{val},{status}"
    data = {"family": "sup_inf_attainment", "lo": lo, "hi": hi,
            "left_closed": left_closed, "right_closed": right_closed, "ask_sup": ask_sup}

    def steps(q):
        word = "sup" if ask_sup else "inf"
        rel = "≤" if ask_sup else "≥"
        member = "∈" if closed else "∉"
        return (Trace(q).given(surface).goal(f"{word} of S, attained?").route("sup_inf")
                .rw(f"{word}(S)={ff(val)}")
                .gate(f"{ff(val)}{member}S ({rb if ask_sup else lb}) → {status}")
                .check(f"∀x∈S: x{rel}{ff(val)} ✓")
                .answer(answer).build())

    # Name WHICH bound is wanted: the sup-vs-inf choice is answer-determining and
    # must be grounded in the question, not left as an unguessable coin flip.
    bound_word = "supremum" if ask_sup else "infimum"
    return f"Give the {bound_word} of S and whether it is attained.", surface, answer, data, steps


def _b_52_6(rng):  # Series ratio-test limit
    c = rng.randint(1, 6)
    p = rng.randint(2, 8)
    r = rng.randint(2, 8)
    while p == r or math.gcd(p, r) != 1:
        p = rng.randint(2, 8)
        r = rng.randint(2, 8)
    L = Fraction(p, r)
    surface = f"a_n={c}·{p}^n/{r}^n"
    answer = ff(L)
    data = {"family": "series_ratio_test", "c": c, "p": p, "r": r}

    def steps(q):
        verdict = "converges" if p < r else "diverges"
        rel = "<" if p < r else ">"
        return (Trace(q).given(surface).goal("ratio-test L").route("ratio_test")
                .rw(f"a_{{n+1}}/a_n={p}/{r}")
                .use("ratio_test", f"L=lim={p}/{r}")
                .gate(f"{p}{rel}{r} → {verdict}")
                .check(f"L={ff(L)}{rel}1 ✓")
                .answer(answer).build())

    return "Give the ratio-test limit L of the series.", surface, answer, data, steps


def _b_52_6_1(rng):  # Geometric series gate — infinite sum or diverges
    a = rng.randint(1, 9)
    if rng.random() < 0.25:  # diverge lane: |r|=p/r ≥ 1
        r = rng.randint(2, 6)
        p = r + rng.randint(0, 3)
    else:  # converge lane: p/r < 1 in lowest terms
        r = rng.randint(2, 8)
        p = rng.randint(1, r - 1)
        while math.gcd(p, r) != 1:
            p = rng.randint(1, r - 1)
    surface = f"a={a}, r={p}/{r}"
    if p < r:
        S = Fraction(a * r, r - p)
        answer = ff(S)
    else:
        answer = "diverges"
    data = {"family": "geometric_infinite_sum", "a": a, "p": p, "r": r}

    def steps(q):
        if p < r:
            num = a * r
            den = r - p
            return (Trace(q).given(surface).goal("Σ_{n≥0} a·r^n").route("geo_infinite")
                    .gate(f"|r|={p}/{r}<1")
                    .use("geo_infinite", f"S=a/(1−r)={a}/(1−{p}/{r})")
                    .rw(f"S=({a}·{r})/({r}−{p})=({num})/({den})={ff(Fraction(num, den))}")
                    .check(f"{ff(Fraction(num, den))}·(1−{p}/{r})={a} ✓")
                    .answer(answer).build())
        return (Trace(q).given(surface).goal("Σ_{n≥0} a·r^n").route("geo_infinite")
                .gate(f"|r|={p}/{r}≥1 → diverges")
                .qed("geometric ratio ≥1 → no finite sum")
                .answer(answer).build())

    return "Sum the infinite geometric series, or state diverges.", surface, answer, data, steps


def _b_52_6_2(rng):  # Finite geometric sum
    a = rng.randint(1, 4)
    rd = rng.randint(2, 4)
    k = rng.randint(3, 5)
    terms = [a * Fraction(1, rd ** i) for i in range(k)]
    S = sum(terms, Fraction(0))
    rdk = rd ** k
    surface = f"a={a}, r=1/{rd}, k={k}"
    answer = ff(S)
    data = {"family": "finite_geometric_sum", "a": a, "rd": rd, "k": k}

    def steps(q):
        num = a * (rdk - 1)
        den = rd ** (k - 1) * (rd - 1)
        chain = "+".join(ff(term) for term in terms)
        return (Trace(q).given(surface).goal(f"Σ_{{i<{k}}} a·r^i").route("geo_sum")
                .gate(f"r=1/{rd}≠1")
                .use("geo_sum", f"S=a·(1−r^{k})/(1−r)")
                .eval(f"r^{k}=(1/{rd})^{k}=1/{rdk}")
                .rw(f"S={a}·(1−1/{rdk})/(1−1/{rd})=({num})/({den})={ff(S)}")
                .check(f"{chain}={ff(S)} ✓")
                .answer(answer).build())

    return "Sum the first k terms of the geometric series.", surface, answer, data, steps


def _b_52_6_3(rng):  # p-series threshold
    # Σ1/n^p converges iff p=pn/pd>1 iff pn>pd. Uniform (pn,pd) is ~75%
    # converges. Outcome-first: decide converges vs diverges ~50/50, then pick
    # (pn,pd) that realizes it, so neither verdict is a guessable majority.
    # Coprime pairs only, and a wider denominator range on both lanes. The old
    # diverging lane could only reach (1,2), (1,3) and (2,3), and drew (1,2)
    # half the time -- one answer took 25% of all draws. Reducible pairs are
    # dropped because Fraction collapses them onto a margin already reachable
    # (4/2 and 2/1 are the same exponent), which concentrates the distribution
    # without adding anything to learn.
    if rng.random() < 0.5:  # converges: pn > pd
        pd = rng.randint(1, 4)
        pn = rng.choice([n for n in range(pd + 1, 8) if math.gcd(n, pd) == 1])
    else:  # diverges: pn < pd (pn≠pd, so pd≥2)
        pd = rng.randint(2, 6)
        pn = rng.choice([n for n in range(1, pd) if math.gcd(n, pd) == 1])
    # The outcome-first draw above balances the two verdicts, but balance is not
    # the same as learnability: the question stated `p={pn}/{pd}`, so comparing
    # that one labelled field to 1 scored 100% over 400 draws. Writing the
    # exponent into the series instead makes the model extract it, which is the
    # skill the stage is named for, and the verdict then carries the margin that
    # decides it. Same answer format as 71.7, which teaches the same test.
    exponent = f"{pn}" if pd == 1 else f"({pn}/{pd})"
    surface = f"Σ1/n^{exponent}"
    converges = pn > pd
    margin = Fraction(pn, pd) - 1
    answer = ("converges," if converges else "diverges,") + f"p−1={ff(margin)}"
    data = {"family": "p_series_threshold", "pn": pn, "pd": pd}

    def steps(q):
        rel = ">" if converges else "≤"
        return (Trace(q).given(surface).goal("converges?").route("p_series")
                .use("p_series", "converges ↔ p>1")
                .eval(f"p={pn}/{pd}")
                .gate(f"{pn}/{pd}{rel}1 ↔ {pn}{rel}{pd}")
                .check(f"{pn}{rel}{pd} ✓")
                # The margin is the answer's witness, so it has to be derived
                # rather than appear for the first time on the answer line.
                .eval(f"{pn}/{pd}−1={ff(margin)}")
                .answer(answer).build())

    return "Decide convergence of the p-series.", surface, answer, data, steps


def _b_52_6_4(rng):  # Comparison test verdict
    # Outcome-first: with independent 50/50 coins for `below` and `b_conv`,
    # "inconclusive" is forced to exactly 50% (it is the ONLY verdict reached
    # from two of the four (below, b_conv) combinations, converges/diverges
    # get the other two) -- constant_answer="inconclusive" scored 50-56%.
    # Choose the target verdict directly (1/3 each), then pick (below, s) that
    # realizes it; the underlying math (comparison test) is unchanged.
    verdict = rng.choice(["converges", "diverges", "inconclusive"])
    if verdict == "converges":
        below, s = True, rng.choice([2, 3])
    elif verdict == "diverges":
        below, s = False, 1
    else:
        below = rng.random() < 0.5
        s = 1 if below else rng.choice([2, 3])
    k = rng.randint(1, 4)
    rel = "<" if below else ">"
    expr = f"1/(n^{s}+{k})" if below else f"1/(n^{s}−{k})"
    b_conv = s >= 2
    surface = f"a_n={expr}, b_n=1/n^{s}"
    answer = verdict
    data = {"family": "comparison_test", "s": s, "below": below, "k": k}

    def steps(q):
        b_rel = ">" if b_conv else "≤"
        b_word = "converges" if b_conv else "diverges"
        return (Trace(q).given(surface).goal("Σa_n via comparison").route("comparison")
                .rw(f"a_n{rel}b_n (n≥1)")
                .gate(f"Σb_n: p={s}{b_rel}1 → {b_word}")
                .case(f"a_n{rel}b_n ∧ Σb_n {b_word} → {verdict}")
                .check(f"{s}{b_rel}1 ✓")
                .answer(answer).build())

    return "Apply the comparison test and give the verdict.", surface, answer, data, steps


# ==========================================================================
# Band-D stage 53 (probability / statistics)
# ==========================================================================
def _b_53_1(rng):  # Bayes odds and likelihood ratios — posterior in lowest terms
    a = rng.randint(1, 6)
    b = rng.randint(1, 6)
    c = rng.randint(1, 6)
    d = rng.randint(1, 6)
    ac, bd = a * c, b * d
    g = math.gcd(ac, bd)
    rn, rd = ac // g, bd // g
    surface = f"prior={a}:{b}, LR={c}:{d}"
    answer = f"{rn}:{rd}"
    data = {"family": "bayes_odds", "a": a, "b": b, "c": c, "d": d}

    def steps(q):
        return (Trace(q).given(surface).goal("posterior odds").route("bayes_odds")
                .use("bayes_odds", f"post=({a}·{c}):({b}·{d})")
                .eval(f"{a}·{c}={ac}, {b}·{d}={bd}")
                .rw(f"gcd({ac},{bd})={g} → {ac}:{bd}={rn}:{rd}")
                .check(f"{rn}·{g}={ac} ✓, {rd}·{g}={bd} ✓")
                .answer(answer).build())

    return "Give the posterior odds in lowest terms.", surface, answer, data, steps


def _b_53_2(rng):  # Independence versus disjointness (3-way verdict)
    O = rng.randint(6, 16)
    r = rng.random()
    if r < 0.3:  # disjoint
        A = rng.randint(1, O - 1)
        B = rng.randint(1, O - 1)
        I = 0
    elif r < 0.63:  # independent (construct O | A·B)
        A = B = I = 0
        for _ in range(50):
            A = rng.randint(2, O - 1)
            B = rng.randint(2, O - 1)
            if (A * B) % O == 0 and 1 <= A * B // O <= min(A, B):
                I = A * B // O
                break
        else:
            A = rng.randint(2, O - 1)
            B = rng.randint(2, O - 1)
            I = rng.randint(1, min(A, B))
    else:  # dependent
        A = rng.randint(2, O - 1)
        B = rng.randint(2, O - 1)
        I = rng.randint(1, min(A, B))
    if I == 0:
        verdict = "disjoint"
    elif I * O == A * B:
        verdict = "independent"
    else:
        verdict = "dependent"
    surface = f"|Ω|={O}, |A|={A}, |B|={B}, |A∩B|={I}"
    answer = verdict
    data = {"family": "independence_disjoint", "O": O, "A": A, "B": B, "I": I}

    def steps(q):
        t = Trace(q).given(surface).goal("classify A,B").route("independence")
        if I == 0:
            t.gate(f"|A∩B|={I}=0 → disjoint")
            t.check(f"{I}=0 ✓")
        else:
            IO, AB = I * O, A * B
            rel = "=" if IO == AB else "≠"
            t.eval(f"|A∩B|·|Ω|={I}·{O}={IO}")
            t.eval(f"|A|·|B|={A}·{B}={AB}")
            t.gate(f"{IO}{rel}{AB} → {'independent' if IO == AB else 'dependent'}")
            t.check(f"{I}≠0 → not disjoint ✓")
        return t.answer(answer).build()

    return "Classify A,B: independent, disjoint, or dependent.", surface, answer, data, steps


def _b_53_3(rng):  # Variance population as an exact fraction
    # 2026-07-25 rebuild. Three defects, all defect-class-1 (a value the trace
    # never computes):
    #   * `mean=(21)/3=7` -- Σx debuted already summed, the addition was never
    #     shown;
    #   * `Σdev²=(−2)²+(2)²+(0)²=8` -- the deviations THEMSELVES debuted (no
    #     line computed x−x̄) and the squares were folded into the sum;
    #   * `check: Σ(x−mean)=…=0` verified only the mean, so a wrong Σdev² --
    #     i.e. a wrong ANSWER -- passed the check unchallenged.
    # Rebuilt on the integer identity n²·Var = n·Σx² − (Σx)², which keeps every
    # intermediate a whole number (the 37.5 precedent), and checked against the
    # independent pairwise identity Σ_{i<j}(xᵢ−xⱼ)² = n·Σx² − (Σx)².
    # Dropping the old `sum(vals) % n == 0` draw constraint (it existed only so
    # the mean printed as an integer; the identity needs no integral mean)
    # widens the answer space by ~6x.
    n = rng.randint(3, 4)
    vals = [rng.randint(0, 9) for _ in range(n)]
    total = sum(vals)
    sq_total = sum(x * x for x in vals)
    scaled = n * sq_total - total * total  # = n²·Var, always a nonneg integer
    var = Fraction(scaled, n * n)
    surface = f"data={lst(vals)}, n={n}"
    answer = ff(var)
    data = {"family": "variance_population", "vals": vals}

    def steps(q):
        sum_chain = "+".join(ff(x) for x in vals)
        sq_chain = "+".join(f"{ff(x)}²" for x in vals)
        sq_terms = "+".join(ff(x * x) for x in vals)
        pairs = [(vals[i], vals[j]) for i in range(n) for j in range(i + 1, n)]
        pair_chain = "+".join(f"({ff(a)}−{ff(b)})²" for a, b in pairs)
        pair_terms = "+".join(ff((a - b) ** 2) for a, b in pairs)
        return (Trace(q, max_lines=11, strict_grounding=True)
                .given(surface).goal("Var").route("variance_identity")
                .eval(f"Σx={sum_chain}={ff(total)}")
                .eval(f"Σx²={sq_chain}={sq_terms}={ff(sq_total)}")
                .eval(f"n²·Var=n·Σx²−(Σx)²={ff(n)}·{ff(sq_total)}−{ff(total)}²"
                      f"={ff(n * sq_total)}−{ff(total * total)}={ff(scaled)}")
                .eval(f"Var={ff(scaled)}/{ff(n)}²={ff(scaled)}/{ff(n * n)}"
                      + (f"={answer}" if answer != f"{scaled}/{n * n}" else ""))
                # independent recompute of n²·Var by the pairwise identity --
                # it shares no intermediate with the line above, so a wrong Σx²
                # or a wrong subtraction fails here.
                .check(f"Σᵢ<ⱼ(xᵢ−xⱼ)²={pair_chain}={pair_terms}={ff(scaled)} ✓")
                .answer(answer).build())

    return "Compute the population variance as an exact fraction.", surface, answer, data, steps


def _b_53_4(rng):  # Distribution support boundaries — binomial pmf exact
    n = rng.randint(3, 6)
    pd = rng.randint(2, 4)
    pn = rng.randint(1, pd - 1)
    q_ = pd - pn
    out = rng.random() < 0.15
    k = n + rng.randint(1, 3) if out else rng.randint(0, n)
    surface = f"X~Bin({n},{pn}/{pd}), k={k}"
    if 0 <= k <= n:
        comb = binom(n, k)
        num = comb * pn ** k * q_ ** (n - k)
        den = pd ** n
        P = Fraction(num, den)
        answer = ff(P)
    else:
        answer = "0"
    data = {"family": "binomial_pmf", "n": n, "pn": pn, "pd": pd, "k": k}

    def steps(q):
        if 0 <= k <= n:
            return (Trace(q).given(surface).goal(f"P(X={k})").route("binomial_pmf")
                    .gate(f"0≤{k}≤{n}")
                    .eval(f"1−p=({pd}−{pn})/{pd}={q_}/{pd}")
                    .use("binom_pmf", f"P=C({n},{k})·({pn}/{pd})^{k}·({q_}/{pd})^{n - k}")
                    .eval(f"C({n},{k})={comb}")
                    .rw(f"P=({comb}·{pn}^{k}·{q_}^{n - k})/{pd}^{n}=({num})/({den})={ff(P)}")
                    .check(f"0<{ff(P)}≤1 ✓")
                    .answer(answer).build())
        return (Trace(q).given(surface).goal(f"P(X={k})").route("binomial_pmf")
                .gate(f"{k}>{n} → outside support")
                .qed("k outside [0,n] → P=0")
                .answer(answer).build())

    return "Give the binomial point probability, or 0 outside support.", surface, answer, data, steps


def _b_53_5(rng):  # Estimator and interval mechanics — sample mean + containment
    n = rng.randint(3, 5)
    vals = [rng.randint(0, 12) for _ in range(n)]
    total = sum(vals)
    mean = Fraction(total, n)
    mu0 = rng.randint(0, 12)
    margin = rng.randint(1, 5)
    lo, hi = mu0 - margin, mu0 + margin
    inside = lo <= mean <= hi
    surface = f"sample={lst(vals)} (n={n}), μ₀={mu0}, margin={margin}"
    answer = ff(mean)
    data = {"family": "sample_mean_interval", "vals": vals, "mu0": mu0, "margin": margin}

    def steps(q):
        chain = "+".join(str(v) for v in vals)
        verdict = "inside" if inside else "outside"
        # State the comparison that ACTUALLY holds. Emitting "lo≤x̄≤hi →
        # outside" asserts a chain that is false exactly on the outside half of
        # the draws (55% of them), which teaches the model that ≤ is decorative.
        if inside:
            rel = f"{ff(lo)}≤{ff(mean)}≤{ff(hi)}"
        elif mean < lo:
            rel = f"{ff(mean)}<{ff(lo)}"
        else:
            rel = f"{ff(mean)}>{ff(hi)}"
        return (Trace(q).given(surface).goal("sample mean x̄").route("estimator")
                .eval(f"Σ={chain}={total}")
                .rw(f"x̄={total}/{n}={ff(mean)}")
                .eval(f"{ff(mu0)}−{par(margin)}={ff(lo)}, {ff(mu0)}+{par(margin)}={ff(hi)}")
                .gate(f"{rel} → {verdict}")
                .check(f"x̄={ff(mean)} ✓")
                .answer(answer).build())

    return "Give the sample mean and whether it lies in the margin interval.", surface, answer, data, steps


def _b_53_6(rng):  # CLT standardization atoms
    while True:
        n = rng.randint(4, 40)
        s2 = rng.randint(1, 9)
        ns2 = n * s2
        R = _isqrt(ns2)
        if R * R == ns2:
            break
    mu = rng.randint(1, 5)
    nmu = n * mu
    S = nmu + rng.randint(-20, 20)
    diff = S - nmu
    z = Fraction(diff, R)
    surface = f"n={n}, μ={mu}, σ²={s2}, S={ff(S)}"
    answer = ff(z)
    data = {"family": "clt_standardization", "n": n, "mu": mu, "s2": s2, "S": S}

    def steps(q):
        return (Trace(q).given(surface).goal("z=(S−nμ)/√(nσ²)").route("clt")
                .eval(f"nμ={n}·{mu}={nmu}")
                .eval(f"S−nμ={ff(S)}−{par(nmu)}={ff(diff)}")
                .eval(f"nσ²={n}·{s2}={ns2}, √{ns2}={R}")
                .rw(f"z={ff(diff)}/{par(R)}={ff(z)}")
                .check(f"{R}²={ns2} ✓")
                .answer(answer).build())

    return "Standardize the observation S via the CLT.", surface, answer, data, steps


# ==========================================================================
# Band-D stage 54 (linear algebra) — 2×2 eigen / rank / projection skills
# ==========================================================================
def _m2(a, b, c, d) -> str:
    return f"[[{ff(a)},{ff(b)}],[{ff(c)},{ff(d)}]]"


def _m3(rows) -> str:
    return "[" + ",".join("[" + ",".join(ff(x) for x in row) + "]" for row in rows) + "]"


def _det2x2(p, q, r, s) -> int:
    return p * s - q * r


def _det3(rows) -> int:
    (a, b, c), (dd, e, f), (g, h, i) = rows
    return a * (e * i - f * h) - b * (dd * i - f * g) + c * (dd * h - e * g)


def _b_54_1(rng):  # Rank nullity — general 3×3
    # 2×2 only reaches rank∈{1,2} (constant_answer scored 55-62% on the
    # majority class). Widened to 3×3: rank∈{0,1,2,3}, each drawn 25% of the
    # time, with a genuine witness per branch (zero matrix / proportional
    # rows / one dependent row on two independent ones / nonsingular cofactor
    # determinant) -- the mathematics (rank-nullity) is unchanged.
    # 2026-07-25: rank 0 IS the zero matrix and nothing else, so drawing it 25%
    # of the time made a quarter of the stage one single question. Reweighted
    # to ~6% (it stays a real, reachable degenerate branch).
    rank = rng.choices([0, 1, 2, 3], weights=[1, 5, 5, 5], k=1)[0]

    def nz_vec():
        v = [rng.randint(-3, 3) for _ in range(3)]
        while all(x == 0 for x in v):
            v = [rng.randint(-3, 3) for _ in range(3)]
        return v

    if rank == 0:
        rows = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
    elif rank == 1:
        # row1 IS v. The old code scaled row1 by coeffs[0] too, so the emitted
        # gate "row2=c₂·row1" was FALSE on 112/147 rank-1 draws (the true
        # factor is c₂/c₀, often not an integer). Pinning row1=v makes the
        # stated factors the real ones.
        v = nz_vec()
        coeffs = [1, *(rng.choice([-3, -2, -1, 1, 2, 3]) for _ in range(2))]
        rows = [[c * x for x in v] for c in coeffs]
    elif rank == 2:
        while True:
            v1, v2 = nz_vec(), nz_vec()
            minor = _det2x2(v1[0], v1[1], v2[0], v2[1])
            if minor != 0:
                break
        a3, b3 = rng.randint(-2, 2), rng.randint(-2, 2)
        row3 = [a3 * v1[i] + b3 * v2[i] for i in range(3)]
        rows = [v1, v2, row3]
    else:
        while True:
            rows = [[rng.randint(-3, 3) for _ in range(3)] for _ in range(3)]
            det = _det3(rows)
            if det != 0:
                break

    nullity = 3 - rank
    surface = f"A={_m3(rows)}"
    answer = f"{rank},{nullity}"
    data = {"family": "la_rank_nullity", "A": rows}

    def steps(q):
        t = Trace(q, max_lines=12).given(surface).goal("rank(A), nullity(A)").route("rank_nullity3")
        if rank == 0:
            t.gate("A=0 → rank=0")
            t.rw(f"rank=0, nullity=3−0={nullity}")
            # falsifiable: every row dotted with a fixed probe must vanish.
            t.check("A·(1,1,1)=(0+0+0,0+0+0,0+0+0)=(0,0,0) ✓")
        elif rank == 1:
            c1, c2 = coeffs[1], coeffs[2]
            t.eval(f"{par(c1)}·row1=({ff(c1 * v[0])},{ff(c1 * v[1])},{ff(c1 * v[2])})=row2")
            t.eval(f"{par(c2)}·row1=({ff(c2 * v[0])},{ff(c2 * v[1])},{ff(c2 * v[2])})=row3")
            t.gate("rows∝row1, row1≠0 → rank=1")
            t.rw(f"rank=1, nullity=3−1={nullity}")
            # independent of the proportionality claim: rank≤1 iff every 2×2
            # minor vanishes; this one is computed from the matrix entries.
            t.check(f"minor(1,2;1,2)={ff(rows[0][0])}·{par(rows[1][1])}−"
                    f"{par(rows[0][1])}·{par(rows[1][0])}=0 ✓")
        elif rank == 2:
            t.eval(f"minor(row1,row2;cols1,2)={ff(v1[0])}·{par(v2[1])}−{par(v1[1])}·{par(v2[0])}={ff(minor)}")
            t.gate(f"minor={ff(minor)}≠0 → rank≥2")
            # the old line asserted "row3=a·row1+b·row2" and showed no
            # arithmetic; the combination is now evaluated entrywise.
            t.eval(f"{par(a3)}·row1+{par(b3)}·row2=({ff(row3[0])},{ff(row3[1])},"
                   f"{ff(row3[2])})=row3")
            t.gate("row3∈span(row1,row2) → rank=2")
            t.rw(f"rank=2, nullity=3−2={nullity}")
            t.check(f"minor={ff(minor)}≠0 ✓")
        else:
            m11 = rows[1][1] * rows[2][2] - rows[1][2] * rows[2][1]
            m12 = rows[1][0] * rows[2][2] - rows[1][2] * rows[2][0]
            m13 = rows[1][0] * rows[2][1] - rows[1][1] * rows[2][0]
            t.eval(f"M11={ff(rows[1][1])}·{par(rows[2][2])}−{par(rows[1][2])}·{par(rows[2][1])}={ff(m11)}")
            t.eval(f"M12={ff(rows[1][0])}·{par(rows[2][2])}−{par(rows[1][2])}·{par(rows[2][0])}={ff(m12)}")
            t.eval(f"M13={ff(rows[1][0])}·{par(rows[2][1])}−{par(rows[1][1])}·{par(rows[2][0])}={ff(m13)}")
            t.rw(f"det={ff(rows[0][0])}·{par(m11)}−{par(rows[0][1])}·{par(m12)}+{par(rows[0][2])}·{par(m13)}={ff(det)}")
            t.gate(f"det={ff(det)}≠0 → rank=3")
            t.rw(f"rank=3, nullity=3−3={nullity}")
            # Sarrus recomputes det from the entries alone; it shares no minor
            # with the cofactor expansion above, so a wrong M1j fails here.
            # ("det≠0 ✓", the old check, merely restated the gate.)
            sar = "+".join(
                "·".join(par(rows[i][j]) for i, j in perm)
                for perm in (((0, 0), (1, 1), (2, 2)),
                             ((0, 1), (1, 2), (2, 0)),
                             ((0, 2), (1, 0), (2, 1)))
            ) + "".join(
                "−" + "·".join(par(rows[i][j]) for i, j in perm)
                for perm in (((0, 2), (1, 1), (2, 0)),
                             ((0, 0), (1, 2), (2, 1)),
                             ((0, 1), (1, 0), (2, 2)))
            )
            t.check(f"sarrus={sar}={ff(det)} ✓")
        return t.answer(answer).build()

    return "Give the rank and nullity of A.", surface, answer, data, steps


def _b_54_2(rng):  # Diagonalization gate — triangular eigenvalues + verdict
    a = rng.randint(1, 9)
    c = rng.randint(-4, 4)
    if rng.random() < 0.35:  # repeated eigenvalue
        d = a
    else:
        d = rng.choice([x for x in range(1, 10) if x != a])
    surface = f"A={_m2(a, c, 0, d)}"
    if a != d:
        lo, hi = sorted((a, d))
        answer = f"{lo},{hi}"
        diag = True
    else:
        diag = c == 0
        answer = f"{a},{a}" if diag else f"{a},{a}:blocked"
    data = {"family": "la_eigen_triangular", "a": a, "c": c, "d": d}

    def steps(q):
        t = Trace(q).given(surface).goal("eigenvalues; diagonalizable?").route("eigen_triangular")
        t.rw(f"triangular → λ={a},{d}")
        if a != d:
            t.gate(f"{a}≠{d} → distinct → diagonalizable")
            # The old check restated the factorisation and could not fail.
            # This one substitutes λ=a back into det(A−λI) and computes it.
            t.check(f"det(A−{a}I)=({a}−{a})·({d}−{a})−{par(c)}·0=0 ✓")
        else:
            rank = 0 if c == 0 else 1
            t.gate(f"repeated λ={a}")
            t.eval(f"A−{a}I={_m2(0, c, 0, 0)}, rank={rank}")
            t.gate(f"geom_mult=2−{rank}={2 - rank} {'=2 → diagonalizable' if diag else '<2 → blocked'}")
            # falsifiable witness: apply A−λI to the second basis vector.
            t.check(f"(A−{a}I)·(0,1)=({ff(c)},0)"
                    f"{'=' if diag else '≠'}(0,0) ✓")
        return t.answer(answer).build()

    return "Give the eigenvalues and state whether A is diagonalizable.", surface, answer, data, steps


def _b_54_2_1(rng):  # Full 2×2 eigenvalues via characteristic polynomial
    # 2026-07-25. Two defects:
    #   * the ANSWER was built with str() (ASCII "-") while the trace that
    #     derives it uses U+2212 -- 68% ascii-minus in
    #     scripts/audit_magic_steps.py, i.e. the model was shown "λ=…=−1,5"
    #     and graded on "-1,5". Fixed here AND in the oracle's byte-identical
    #     rebuild (certification/oracles/rounded_closure._rc_la_eigen_full).
    #   * the eigenvalue range (−4..5) and the single fixed conjugator
    #     P=[[1,1],[1,2]] capped the answer space at exactly 45 pairs.
    # Widened to −6..7 (91 pairs) over three unimodular conjugators.
    l1 = rng.randint(-6, 7)
    l2 = rng.choice([x for x in range(-6, 8) if x != l1])
    # A = P·diag(l1,l2)·P⁻¹ with P=[[1,k],[m,km+1]] (det 1),
    # P⁻¹=[[km+1,−k],[−m,1]]. Similar matrices share a spectrum, so the drawn
    # (l1,l2) ARE the eigenvalues and disc=(l1−l2)² is always a perfect square.
    k, m = rng.choice([(1, 1), (1, 2), (2, 1)])
    s = k * m
    delta = l1 - l2
    a = l1 + s * delta
    b = -k * delta
    c = m * (s + 1) * delta
    d = l2 - s * delta
    tr = a + d
    det = a * d - b * c
    disc = tr * tr - 4 * det
    rt = _isqrt(disc)
    lo, hi = sorted((l1, l2))
    surface = f"A={_m2(a, b, c, d)}"
    answer = f"{ff(lo)},{ff(hi)}"
    data = {"family": "la_eigen_full", "A": [a, b, c, d]}

    def steps(q):
        return (Trace(q).given(surface).goal("eigenvalues").route("eigen_full")
                .eval(f"tr={ff(a)}+{par(d)}={ff(tr)}, "
                      f"det={ff(a)}·{par(d)}−{par(b)}·{par(c)}={ff(det)}")
                .rw(f"charpoly=λ²−({ff(tr)})λ+({ff(det)})")
                .eval(f"disc=({ff(tr)})²−4·{par(det)}={ff(disc)}, √{ff(disc)}={ff(rt)}")
                # the two roots used to share one line ("λ=(tr±rt)/2=lo,hi");
                # each division is now its own transformation.
                .eval(f"λ₁=({ff(tr)}−{ff(rt)})/2={ff(tr - rt)}/2={ff(lo)}")
                .eval(f"λ₂=({ff(tr)}+{ff(rt)})/2={ff(tr + rt)}/2={ff(hi)}")
                .check(f"{ff(lo)}+{par(hi)}={ff(tr)} ✓, {ff(lo)}·{par(hi)}={ff(det)} ✓")
                .answer(answer).build())

    return "Compute the eigenvalues of A.", surface, answer, data, steps


def _b_54_2_2(rng):  # Eigenbasis size (total geometric multiplicity) — 3×3
    # 2×2 only reaches size∈{1,2} (near-binary; even balanced to 50/50 it's
    # still 1 bit). Widened to 3×3 upper-triangular: distinct diagonal → 3
    # eigenvalues each contribute 1 eigenvector (size=3); a triple eigenvalue
    # as a single Jordan chain → size=1; a triple eigenvalue split 2-block +
    # 1-block → size=2. Each drawn ~1/3 of the time; the mathematics
    # (geometric multiplicity of a triangular matrix) is unchanged.
    # 2026-07-25: generalised from a fixed 3×3 to n∈{3,4}, so the count reaches
    # {1,2,3,4} instead of {1,2,3}, and the ceremony check ("size=1≤3 ✓", true
    # for every possible answer) was replaced by an explicit eigenvector
    # witness / a substituted determinant.
    n = rng.choice([3, 4])
    size = rng.randint(1, n)
    if size == n:
        # n distinct diagonal entries, arbitrary strictly-upper fill: each
        # eigenvalue is simple, so every one contributes exactly one vector.
        diag: list[int] = []
        while len(diag) < n:
            cand = rng.randint(1, 9)
            if cand not in diag:
                diag.append(cand)
        rows = [[diag[i] if j == i else (rng.randint(-3, 3) if j > i else 0)
                 for j in range(n)] for i in range(n)]
    else:
        # One n-fold eigenvalue. A−λI is bidiagonal with super-diagonal entries
        # cᵢ; its nonzero columns are independent, so rank = #{cᵢ≠0} and
        # dim ker = n − rank = 1 + #{cᵢ=0}. Zero exactly size−1 of them.
        L = rng.randint(1, 9)
        zero_at = set(rng.sample(range(n - 1), size - 1))
        supers = [0 if i in zero_at else rng.choice([-3, -2, -1, 1, 2, 3])
                  for i in range(n - 1)]
        rows = [[L if j == i else (supers[i] if j == i + 1 else 0)
                 for j in range(n)] for i in range(n)]
    surface = f"A={_m3(rows)}"
    answer = str(size)
    data = {"family": "la_eigenbasis_size", "A": rows}

    def steps(q):
        t = Trace(q, max_lines=11).given(surface).goal("#independent eigenvectors")
        t.route(f"eigenbasis_size{n}")
        if size == n:
            t.rw(f"triangular → λ={','.join(str(x) for x in diag)} (distinct)")
            t.gate(f"{n} distinct λ → {n} eigenvectors")
            # substituting the first eigenvalue into the triangular determinant
            # is a computation that fails if the read-off is wrong.
            prod = "·".join(f"({ff(x)}−{ff(diag[0])})" for x in diag)
            t.check(f"det(A−{diag[0]}I)={prod}=0 ✓")
        else:
            rank = n - size
            shifted = [[0 if j == i else (supers[i] if j == i + 1 else 0)
                        for j in range(n)] for i in range(n)]
            t.eval(f"A−{L}I={_m3(shifted)}, rank={rank}")
            t.gate(f"λ={L} (alg_mult={n}), geom_mult={n}−{rank}={size}")
            # name the kernel basis vectors: column j of A−λI is zero exactly
            # when cⱼ₋₁=0, so these ARE independent eigenvectors and a wrong
            # size would have to cite a nonzero column here.
            kernel = [0] + [i + 1 for i in range(n - 1) if supers[i] == 0]
            wit = ", ".join(f"(A−{L}I)e{j + 1}=0" for j in kernel)
            t.check(f"{wit} → geom_mult={size} ✓")
        return t.answer(answer).build()

    return "Give the total number of independent eigenvectors.", surface, answer, data, steps


def _b_54_2_3(rng):  # PDP reconstruction A = P D P^{-1}
    k = rng.randint(1, 2)
    d1 = rng.randint(1, 6)
    d2 = rng.choice([x for x in range(1, 7) if x != d1])
    a11, a12, a21, a22 = d1, k * (d2 - d1), 0, d2
    surface = f"P={_m2(1, k, 0, 1)}, D={_m2(d1, 0, 0, d2)}"
    answer = f"{a11},{ff(a12)},{a21},{a22}"
    data = {"family": "la_pdp_reconstruct", "k": k, "d1": d1, "d2": d2}

    def steps(q):
        return (Trace(q).given(surface).goal("A=PDP⁻¹").route("pdp")
                .rw(f"P⁻¹={_m2(1, -k, 0, 1)}")
                .eval(f"PD={_m2(d1, k * d2, 0, d2)}")
                .eval(f"(PD)P⁻¹={_m2(a11, a12, a21, a22)}")
                .check(f"P·P⁻¹={_m2(1, 0, 0, 1)} ✓")
                .answer(answer).build())

    return "Compute A=P·D·P⁻¹ and give its entries.", surface, answer, data, steps


def _b_54_2_4(rng):  # Repeated-eigenvalue diagonalizability verdict
    # 2026-07-25 rebuild. The verdict is inherently binary, but the OLD draw
    # made it free: for a 2×2 with a repeated eigenvalue, diagonalizable ⟺
    # A=λI, so the answer was legible from the off-diagonal entry without any
    # linear algebra at all (`A=[[3,1],[0,3]]` → defective, `A=[[3,0],[0,3]]` →
    # diagonalizable).
    #
    # Now 3×3 upper-triangular with spectrum {λ,μ,λ} and the repeated
    # eigenvalue on the OUTER diagonal positions. A−λI is then
    # [[0,c₁₂,c₁₃],[0,e,c₂₃],[0,0,0]] with e=μ−λ≠0, whose rank is 2 exactly
    # when the 2×2 minor c₁₂·c₂₃ − c₁₃·e is nonzero. The verdict is therefore a
    # determinant the model has to compute; no entry gives it away.
    L = rng.randint(1, 9)
    mu = rng.choice([x for x in range(1, 10) if x != L])
    e = mu - L
    if rng.random() < 0.5:  # diagonalizable: force the minor to vanish
        a_ = rng.choice([-2, -1, 1, 2])
        c23 = rng.choice([-3, -2, -1, 1, 2, 3])
        c12, c13 = a_ * e, a_ * c23
    else:                    # defective: any nonzero minor
        while True:
            c12 = rng.randint(-4, 4)
            c13 = rng.randint(-4, 4)
            c23 = rng.choice([-3, -2, -1, 1, 2, 3])
            if c12 * c23 - c13 * e != 0:
                break
    minor = c12 * c23 - c13 * e
    diag = minor == 0
    rows = [[L, c12, c13], [0, mu, c23], [0, 0, L]]
    surface = f"A={_m3(rows)}"
    answer = "diagonalizable" if diag else "defective"
    data = {"family": "la_repeated_eigen", "A": rows}

    def steps(q):
        rank = 1 if diag else 2
        shifted = _m3([[0, c12, c13], [0, e, c23], [0, 0, 0]])
        rel, neq = ("=", "=") if diag else ("≠", "≠")
        return (Trace(q, max_lines=11)
                .given(surface).goal("diagonalizable?").route("repeated_eigen")
                .rw(f"triangular → λ={L},{mu},{L} → repeated λ={L}")
                .eval(f"A−{L}I={shifted}")
                .eval(f"minor(2,3;2,3)={ff(c12)}·{par(c23)}−{par(c13)}·{par(e)}={ff(minor)}")
                .gate(f"rank={rank} → geom_mult({L})=3−{rank}={3 - rank}")
                # independent of the minor line: apply A−λI to the candidate
                # second eigenvector and see whether it actually dies.
                .check(f"(A−{L}I)·(0,{ff(c23)},{ff(-e)})=({ff(minor)},0,0)"
                       f"{neq}(0,0,0) → {answer} ✓")
                .answer(answer).build())

    return "Decide whether the repeated-eigenvalue matrix is diagonalizable.", surface, answer, data, steps


def _b_54_2_5(rng):  # Nondiagonalizable Jordan block power A^k top row
    # 2026-07-25: L∈1..5, k∈2..4 gave 15 possible instances total, so q@600 was
    # 118 with 15 distinct answers (ratio 3.5, below the 5x saturation floor).
    # The super-diagonal entry is now a drawn parameter b (the block is
    # [[L,b],[0,L]], still a single Jordan chain for b≠0), which multiplies the
    # instance count to 7·3·4=84 and makes the off-diagonal a real operand
    # rather than a constant 1.
    L = rng.randint(1, 7)
    k = rng.randint(2, 4)
    b = rng.randint(1, 4)
    Lk = L ** k
    kL = k * b * L ** (k - 1)
    surface = f"A={_m2(L, b, 0, L)}, k={k}"
    answer = f"{Lk};{kL}"  # ';' avoids the thousands-comma parse collision (256,256)
    data = {"family": "la_jordan_power", "L": L, "k": k, "b": b}

    def steps(q):
        return (Trace(q, max_lines=11)
                .given(surface).goal(f"top row of A^{k}").route("jordan_power")
                # ground the closed form in an actual product instead of
                # citing it cold: A² is multiplied out, then induction.
                .eval(f"A²=[[{L}·{L},{L}·{b}+{b}·{L}],[0,{L}·{L}]]"
                      f"=[[{L * L},{2 * b * L}],[0,{L * L}]]")
                .use("jordan_power", f"A^{k}=[[L^{k}, {k}·{b}·L^{k - 1}],[0,L^{k}]]")
                .eval(f"L^{k}={L}^{k}={Lk}")
                .eval(f"{k}·{b}·L^{k - 1}={k}·{b}·{L}^{k - 1}={kL}")
                .check(f"det(A^{k})=({ff(Lk)})²={ff(Lk * Lk)}=({ff(L)}²)^{k} ✓")
                .answer(answer).build())

    return "Give the top row of the Jordan block raised to the k-th power.", surface, answer, data, steps


def _b_54_3(rng):  # Projection of v onto general u
    u0 = rng.choice([x for x in range(-4, 5) if x != 0])
    u1 = rng.randint(-4, 4)
    while u0 == 0 and u1 == 0:
        u1 = rng.randint(-4, 4)
    v0 = rng.randint(-5, 5)
    v1 = rng.randint(-5, 5)
    dot = v0 * u0 + v1 * u1
    uu = u0 * u0 + u1 * u1
    coeff = Fraction(dot, uu)
    p0 = coeff * u0
    p1 = coeff * u1
    surface = f"u=({ff(u0)},{ff(u1)}), v=({ff(v0)},{ff(v1)})"
    answer = f"{ff(p0)},{ff(p1)}"
    data = {"family": "la_projection", "u": [u0, u1], "v": [v0, v1]}

    def steps(q):
        res0 = Fraction(v0) - p0
        res1 = Fraction(v1) - p1
        return (Trace(q, strict_grounding=True)
                .given(surface).goal("proj_u(v)").route("projection")
                .eval(f"v·u={ff(v0)}·{par(u0)}+{par(v1)}·{par(u1)}={ff(dot)}")
                .eval(f"u·u={par(u0)}²+{par(u1)}²={ff(uu)}")
                # naming the two dot products makes this a visible division of
                # values computed above rather than a fraction literal that
                # debuts the answer's numerator/denominator.
                .rw(f"coeff=(v·u)/(u·u)={ff(dot)}/{par(uu)}"
                    + (f"={ff(coeff)}" if ff(coeff) != f"{ff(dot)}/{ff(uu)}" else ""))
                .eval(f"proj=({ff(coeff)})·({ff(u0)},{ff(u1)})=({ff(p0)},{ff(p1)})")
                # v−proj used to debut inside the check line; the subtraction is
                # now its own transformation.
                # the subtrahend is bracketed unconditionally (not via par()),
                # so this line stays arithmetically unambiguous and grounded
                # even under the par()-removal falsification test.
                .eval(f"v−proj=({ff(v0)}−({ff(p0)}),{ff(v1)}−({ff(p1)}))"
                      f"=({ff(res0)},{ff(res1)})")
                .check(f"(v−proj)·u={ff(res0)}·{par(u0)}+{par(res1)}·{par(u1)}=0 ✓")
                .answer(answer).build())

    return "Project v onto u and give the projection vector.", surface, answer, data, steps


def _classify_definiteness(a, b, c):
    det = a * c - b * b
    if det < 0:
        return "indefinite"
    if det == 0:
        return "semidefinite"
    return "positive_definite" if a > 0 else "negative_definite"


def _b_54_4(rng):  # Definiteness of a symmetric 2×2 (verdict)
    # Outcome-first: pick the target class, then construct (a,b,c) that
    # genuinely realizes it. Uniform sampling collapses to "indefinite" (~77%)
    # because b² easily exceeds a·c; deciding the class first balances the four
    # verdicts. Semidefinite (det=0 exactly) is a measure-zero slice, so it is
    # weighted lower but still represented.
    klass = rng.choices(
        ["positive_definite", "negative_definite", "indefinite", "semidefinite"],
        weights=[3, 3, 3, 1], k=1,
    )[0]
    while True:
        if klass == "semidefinite":
            b = rng.randint(1, 4)  # b=0 impossible: a·c=0 needs a or c =0
            sq = b * b
            facts = [(x, sq // x) for x in range(1, 6) if sq % x == 0 and 1 <= sq // x <= 5]
            a0, c0 = rng.choice(facts)
            s = rng.choice([1, -1])
            a, c = s * a0, s * c0
        elif klass == "positive_definite":
            a = rng.randint(1, 5)
            c = rng.randint(1, 5)
            b = rng.randint(-4, 4)
        elif klass == "negative_definite":
            a = -rng.randint(1, 5)
            c = -rng.randint(1, 5)
            b = rng.randint(-4, 4)
        else:  # indefinite
            if rng.random() < 0.65:  # opposite signs → det<0 for any b
                a = rng.randint(1, 5)
                c = -rng.randint(1, 5)
                if rng.random() < 0.5:
                    a, c = -a, -c
                b = rng.randint(-4, 4)
            else:  # same sign, b² overwhelms a·c
                s = rng.choice([1, -1])
                a = s * rng.randint(1, 3)
                c = s * rng.randint(1, 3)
                b = rng.randint(-4, 4)
        if a == 0 or c == 0:
            continue
        if _classify_definiteness(a, b, c) == klass:
            break
    det = a * c - b * b
    verdict = klass
    surface = f"A={_m2(a, b, b, c)}"
    answer = verdict
    data = {"family": "la_definiteness", "a": a, "b": b, "c": c}

    def steps(q):
        drel = "<" if det < 0 else ("=" if det == 0 else ">")
        arel = ">" if a > 0 else "<"
        # q(x,y)=ax²+2bxy+cy². At (−b,a) it collapses to a·det, because
        # a·q(x,y)=(ax+by)²+det·y². That single evaluation is a genuine witness
        # for every class: >0 with a>0 is consistent with definiteness, <0
        # against q(1,0)=a>0 exhibits indefiniteness, and =0 at (−b,a)≠(0,0) IS
        # the null vector that makes the form semidefinite. The old
        # "q(1,0)=a, q(0,1)=c ✓" line only echoed two matrix entries.
        wit = a * det
        wrel = "<" if wit < 0 else ("=" if wit == 0 else ">")
        return (Trace(q, max_lines=11, strict_grounding=True)
                .given(surface).goal("definiteness class").route("definiteness")
                .eval(f"q(1,0)={ff(a)}·1²+2·{par(b)}·1·0+{par(c)}·0²={ff(a)}")
                .eval(f"det={ff(a)}·{par(c)}−{par(b)}²={ff(det)}")
                .gate(f"det={ff(det)}{drel}0" + (f", a₁₁={ff(a)}{arel}0" if det > 0 else ""))
                .check(f"q({ff(-b)},{ff(a)})={ff(a)}·{par(det)}={ff(wit)}{wrel}0 ✓")
                .answer(answer).build())

    return "Classify the definiteness of the symmetric matrix.", surface, answer, data, steps


def _b_54_5(rng):  # Change of basis — mapped vector B·coords
    b00, b01, b10, b11 = (rng.randint(-4, 4) for _ in range(4))
    c0 = rng.randint(-5, 5)
    c1 = rng.randint(-5, 5)
    x = b00 * c0 + b01 * c1
    y = b10 * c0 + b11 * c1
    surface = f"B={_m2(b00, b01, b10, b11)}, coords=({ff(c0)},{ff(c1)})"
    answer = f"{ff(x)},{ff(y)}"
    data = {"family": "la_change_basis", "B": [b00, b01, b10, b11], "c": [c0, c1]}

    def steps(q):
        return (Trace(q, strict_grounding=True)
                .given(surface).goal("B·coords").route("change_basis")
                .eval(f"x={ff(b00)}·{par(c0)}+{par(b01)}·{par(c1)}={ff(x)}")
                .eval(f"y={ff(b10)}·{par(c0)}+{par(b11)}·{par(c1)}={ff(y)}")
                .check(f"({ff(x)},{ff(y)})={ff(c0)}·({ff(b00)},{ff(b10)})"
                       f"+{par(c1)}·({ff(b01)},{ff(b11)}) ✓")
                .answer(answer).build())

    return "Map the coordinate vector through B.", surface, answer, data, steps


def _b_54_6(rng):  # LU forward substitution — solve Ly=b
    l10 = rng.choice([x for x in range(-4, 5) if x != 0])
    b0 = rng.randint(-6, 6)
    b1 = rng.randint(-6, 6)
    y0 = b0
    y1 = b1 - l10 * y0
    surface = f"L={_m2(1, 0, l10, 1)}, b=({ff(b0)},{ff(b1)})"
    answer = f"{ff(y0)},{ff(y1)}"
    data = {"family": "la_lu_forward", "l10": l10, "b0": b0, "b1": b1}

    def steps(q):
        return (Trace(q, strict_grounding=True)
                .given(surface).goal("solve Ly=b").route("lu_forward")
                .eval(f"y₀={ff(b0)}")
                .eval(f"y₁={ff(b1)}−{par(l10)}·{par(y0)}={ff(y1)}")
                .check(f"{ff(l10)}·{par(y0)}+{par(y1)}={ff(b1)} ✓")
                .answer(answer).build())

    return "Solve L·y=b by forward substitution.", surface, answer, data, steps


# ==========================================================================
# Band-D stage 55 (algorithms) — recurrences / graph / DP / automata
# ==========================================================================
def _b_55_1(rng):  # Recurrence induction — triangular number
    # CANNED-POOL REPAIR: n∈[4,14] = 11 instances. T(n)=n(n+1)/2 is exact for
    # every n and stays five digits out to n=300.
    n = rng.randint(4, 300)
    Tn = n * (n + 1) // 2
    Tnm1 = (n - 1) * n // 2
    surface = f"T(k)=k(k+1)/2, n={n}"
    answer = str(Tn)
    data = {"family": "alg_recurrence_triangular", "n": n}

    def steps(q):
        return (Trace(q).given(surface).goal(f"T({n})").route("induction")
                .use("base", "T(1)=1·2/2=1")
                .use("step", "T(k+1)=T(k)+(k+1)")
                .eval(f"T({n})={n}·{n + 1}/2={n * (n + 1)}/2={Tn}")
                .check(f"T({n})−T({n - 1})={n}, T({n - 1})={n - 1}·{n}/2={Tnm1} ✓")
                .answer(answer).build())

    return "Compute the triangular sum via the induction identity.", surface, answer, data, steps

def _b_55_2(rng):  # BFS reachability — frontier ledger
    n = rng.randint(4, 6)
    edges = []
    for u in range(n):
        for v in range(u + 1, n):
            if rng.random() < 0.4:
                edges.append([u, v])
    adj = {u: set() for u in range(n)}
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    levels = []
    seen = {0}
    frontier = [0]
    while frontier:
        levels.append(sorted(frontier))
        nxt = sorted({w for x in frontier for w in adj[x] if w not in seen})
        seen |= set(nxt)
        frontier = nxt
    cnt = len(seen)
    elist = ",".join(f"{u}−{v}" for u, v in edges) if edges else "∅"
    surface = f"V=\\{{0..{n - 1}\\}}, E=\\{{{elist}\\}}, start=0"
    answer = str(cnt)
    data = {"family": "alg_bfs_reachability", "n": n, "edges": edges}

    def steps(q):
        t = Trace(q, max_lines=13).given(surface).goal("|reach(0)|").route("bfs")
        for i, lv in enumerate(levels):
            t.eval(f"level{i}=\\{{{','.join(str(x) for x in lv)}\\}}")
        t.rw(f"reach=\\{{{','.join(str(x) for x in sorted(seen))}\\}}, |reach|={cnt}")
        t.check("frontier empty ✓")
        return t.answer(answer).build()

    return "Count the vertices reachable from the start by BFS.", surface, answer, data, steps


def _b_55_3(rng):  # Topological order — Kahn with min-index tie-break
    n = rng.randint(4, 6)
    perm = list(range(n))
    rng.shuffle(perm)
    edges = []
    for i in range(n):
        for j in range(i + 1, n):
            if rng.random() < 0.4:
                edges.append([perm[i], perm[j]])  # respects a DAG order
    cyclic = rng.random() < 0.2 and edges
    if cyclic:
        u, v = edges[rng.randrange(len(edges))]
        edges.append([v, u])  # introduce a back edge → cycle
    indeg = {x: 0 for x in range(n)}
    adj = {x: [] for x in range(n)}
    for u, v in edges:
        adj[u].append(v)
        indeg[v] += 1
    ind = dict(indeg)
    order = []
    avail = sorted(x for x in range(n) if ind[x] == 0)
    while avail:
        x = avail.pop(0)
        order.append(x)
        for w in adj[x]:
            ind[w] -= 1
            if ind[w] == 0:
                avail.append(w)
        avail = sorted(avail)
    is_cycle = len(order) != n
    elist = ",".join(f"{u}→{v}" for u, v in edges) if edges else "∅"
    surface = f"V=\\{{0..{n - 1}\\}}, E=\\{{{elist}\\}}, rule=min-index Kahn"
    answer = "cycle" if is_cycle else ",".join(str(x) for x in order)
    data = {"family": "alg_topological_order", "n": n, "edges": edges}

    def steps(q):
        indstr = ",".join(str(indeg[x]) for x in range(n))
        t = Trace(q).given(surface).goal("topological order").route("kahn")
        t.eval(f"indeg=[{indstr}]")
        if is_cycle:
            t.gate(f"|order|={len(order)}<{n}=|V|, #\\{{v∉order: indeg(v)=0\\}}=0")
            t.qed("Kahn stalls → cyclic")
        else:
            t.rw(f"Kahn(min-index): {'→'.join(str(x) for x in order)}")
            t.check("∀(u→v)∈E: pos(u)<pos(v) ✓")
        return t.answer(answer).build()

    return "Give the Kahn topological order (min-index tie-break), or cycle.", surface, answer, data, steps


def _b_55_4(rng):  # Shortest path — relaxation with competing routes
    w1, w2, w3, w4, w5 = (rng.randint(1, 9) for _ in range(5))
    d2 = w2
    d1 = min(w1, d2 + w3)
    d3 = min(d1 + w4, d2 + w5)
    surface = (f"0→1 w={w1}, 0→2 w={w2}, 2→1 w={w3}, 1→3 w={w4}, 2→3 w={w5}, "
               f"src=0, tgt=3")
    answer = str(d3)
    data = {"family": "alg_shortest_path", "w": [w1, w2, w3, w4, w5]}

    def steps(q):
        return (Trace(q).given(surface).goal("d(3)").route("relax")
                .eval(f"d(0)=0, d(2)={w2}")
                .eval(f"d(1)=min({w1},{w2}+{w3})=min({w1},{w2 + w3})={d1}")
                .eval(f"d(3)=min({d1}+{w4},{w2}+{w5})=min({d1 + w4},{w2 + w5})={d3}")
                .check(f"d(3)={d3}, no edge improves ✓")
                .answer(answer).build())

    return "Compute the shortest distance from source to target.", surface, answer, data, steps


def _b_55_5(rng):  # DP recurrences — ordered step compositions (Fibonacci)
    # CANNED-POOL REPAIR: n∈[3,10] = 8 instances. This family is genuinely
    # ONE-PARAMETER (`_rc_alg_dp_steps` recomputes from `n` alone, so the step
    # SET cannot be widened without an oracle change) and the trace prints the
    # whole DP row, so the ceiling is the token budget rather than the maths.
    # n=40 measures 427 tokens worst-of-400 against the 512 ceiling (~85 of
    # headroom -- do not raise n further without re-measuring); 38 instances
    # is this stage's ceiling, not a target.
    n = rng.randint(3, 40)
    ways = [1, 1]
    while len(ways) <= n:
        ways.append(ways[-1] + ways[-2])
    ans = ways[n]
    surface = f"steps∈\\{{1,2\\}}, n={n}, ordered"
    answer = str(ans)
    data = {"family": "alg_dp_steps", "n": n}

    def steps(q):
        row = ",".join(str(ways[i]) for i in range(n + 1))
        return (Trace(q).given(surface).goal(f"ways({n})").route("dp_recurrence")
                .use("dp", "ways(k)=ways(k−1)+ways(k−2)")
                .eval(f"ways=[{row}]")
                .rw(f"ways({n})={ans}")
                .check(f"ways({n})=ways({n - 1})+ways({n - 2})={ways[n - 1]}+{ways[n - 2]}={ans} ✓")
                .answer(answer).build())

    return "Count ordered step compositions reaching n.", surface, answer, data, steps

def _b_55_5_1(rng):  # Coin change DP — unordered ways
    # CANNED-POOL REPAIR: 4 hardcoded coin sets x T∈[4,8] = 20 instances. The
    # oracle (`_rc_alg_dp_coin_change`) is fully generic over `coins` and `T`,
    # so both axes are free: every 2- or 3-subset of {1..9} with gcd 1 (106 of
    # them) crossed with T from max(coins) to 18.
    #
    # The old `check: ways(T)>=1` was only true because every shipped instance
    # happened to be representable. Over the widened space some targets are
    # not (coins={3,5}, T=7), so the check is now the DP's own recurrence
    # ways_c(T)=ways_{c−1}(T)+ways_c(T−c), which is a real verification and
    # stays true when the answer is 0.
    coins = list(rng.choice(_coin_sets()))
    # T from max(coins)+4 to 30 rather than [4,8]: at the old range the answer
    # is a one-digit count on most draws, so the modal answer carried 32.2% of
    # them. Measured over 4,000 draws: modal 26.4% at T<=18, 17.7% here, 15.1%
    # at T<=34 -- and T<=34 costs another ~25 DP cells to print, which the
    # 512-token budget cannot spend (measured 391 tokens at T<=26). The
    # answer-substring rate stays ~36% at every setting because a one- or
    # two-digit count is a substring of any question that lists coin values;
    # that is the metric's known false-positive class, not a readable answer.
    T = rng.randint(max(coins) + 4, 30)
    dp = [1] + [0] * T
    rows = [(0, dp[:])]
    for c in coins:
        for s in range(c, T + 1):
            dp[s] += dp[s - c]
        rows.append((c, dp[:]))
    ways = dp[T]
    last = coins[-1]
    prev = rows[-2][1]
    surface = f"coins=\\{{{','.join(str(c) for c in coins)}\\}}, target={T}"
    answer = str(ways)
    data = {"family": "alg_dp_coin_change", "coins": coins, "T": T}

    def steps(q):
        t = Trace(q, max_lines=11).given(surface).goal(f"ways({T}) unordered").route("dp_coin")
        t.eval(f"base ways=[{','.join(['1'] + ['0'] * T)}]")
        for c, r in rows[1:]:
            t.eval(f"coin {c}: ways=[{','.join(str(x) for x in r)}]")
        t.rw(f"ways({T})={ways}")
        t.check(f"ways({T})={prev[T]}+{dp[T - last]}={ways} ✓")
        return t.answer(answer).build()

    return "Count unordered ways to make the target from the coins.", surface, answer, data, steps

def _b_55_5_2(rng):  # Grid path DP with a blocked cell
    R = rng.randint(3, 4)
    C = rng.randint(3, 4)
    br = rng.randint(1, R - 1)
    bc = rng.randint(1, C - 1)
    if (br, bc) == (R - 1, C - 1) or (br, bc) == (0, 0):
        br, bc = 1, 1
    grid = [[0] * C for _ in range(R)]
    for i in range(R):
        for j in range(C):
            if (i, j) == (br, bc):
                grid[i][j] = 0
            elif i == 0 and j == 0:
                grid[i][j] = 1
            else:
                grid[i][j] = (grid[i - 1][j] if i else 0) + (grid[i][j - 1] if j else 0)
    ways = grid[R - 1][C - 1]
    surface = f"grid {R}×{C} from (0,0) to ({R - 1},{C - 1}), block=({br},{bc})"
    answer = str(ways)
    data = {"family": "alg_dp_grid_paths", "R": R, "C": C, "br": br, "bc": bc}

    def steps(q):
        t = Trace(q, max_lines=11).given(surface).goal(f"paths (0,0)→({R - 1},{C - 1})").route("dp_grid")
        for i in range(R):
            t.eval(f"row{i}=({','.join(str(grid[i][j]) for j in range(C))})")
        t.check(f"count={ways}≥0 ✓")
        return t.answer(answer).build()

    return "Count monotone lattice paths avoiding the blocked cell.", surface, answer, data, steps


def _b_55_5_3(rng):  # Bounded knapsack DP — best value
    items = [(rng.randint(1, 4), rng.randint(1, 8)) for _ in range(rng.randint(2, 3))]
    cap = rng.randint(4, 9)
    dp = [0] * (cap + 1)
    for w, v in items:
        for s in range(w, cap + 1):
            dp[s] = max(dp[s], dp[s - w] + v)
    best = dp[cap]
    surface = f"items(w,v)=\\{{{','.join(f'({w},{v})' for w, v in items)}\\}}, cap={cap}"
    answer = str(best)
    data = {"family": "alg_dp_knapsack", "items": items, "cap": cap}

    def steps(q):
        t = Trace(q, max_lines=11).given(surface).goal(f"best value ≤ cap {cap}").route("dp_knapsack")
        dp2 = [0] * (cap + 1)
        for w, v in items:
            for s in range(w, cap + 1):
                dp2[s] = max(dp2[s], dp2[s - w] + v)
            t.eval(f"item({w},{v}): dp=[{','.join(str(x) for x in dp2)}]")
        t.rw(f"best=dp[{cap}]={best}")
        t.check(f"{best}≥0 ✓")
        return t.answer(answer).build()

    return "Give the best knapsack value within the capacity.", surface, answer, data, steps


def _b_55_5_4(rng):  # LCS table DP — length
    alpha = "abc"
    # Random m,k in [3,5] strings over a 3-letter alphabet concentrate L
    # around 2 (constant_answer="2" scored ~50-56%); the m,k range can't grow
    # (the DP-row trace is 1 line per row of s, and the migrated band-C/D
    # stages share an 11-line budget). Fix via outcome-first CONSTRUCTION
    # instead: draw the target length L uniformly, embed an L-symbol common
    # subsequence at random positions in s and t, and pad the rest of each
    # string with a filler letter reserved to that string alone (s only ever
    # uses 'x' as filler, t only ever uses 'y'), so no filler can ever match
    # across s and t. LCS(s,t) is then EXACTLY L by construction -- verified
    # below by literally running the DP, not merely trusted. Flattens the top
    # class to ~23% (0-6 all realizable) at the same m,k in [3,5].
    m = rng.randint(3, 5)
    k = rng.randint(3, 5)
    target = rng.randint(0, min(m, k))
    common = [alpha[i % len(alpha)] for i in range(target)]
    s_positions = sorted(rng.sample(range(m), target))
    s_chars = ["x"] * m
    for idx, pos in enumerate(s_positions):
        s_chars[pos] = common[idx]
    t_positions = sorted(rng.sample(range(k), target))
    t_chars = ["y"] * k
    for idx, pos in enumerate(t_positions):
        t_chars[pos] = common[idx]
    s, t = "".join(s_chars), "".join(t_chars)
    dp = [[0] * (k + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, k + 1):
            dp[i][j] = dp[i - 1][j - 1] + 1 if s[i - 1] == t[j - 1] else max(dp[i - 1][j], dp[i][j - 1])
    L = dp[m][k]
    assert L == target  # construction guarantee
    surface = f"s={s}, t={t}"
    answer = str(L)
    data = {"family": "alg_dp_lcs", "s": s, "t": t}

    def steps(q):
        tr = Trace(q, max_lines=11).given(surface).goal("LCS length").route("dp_lcs")
        for i in range(1, m + 1):
            tr.eval(f"row{i}=[{','.join(str(dp[i][j]) for j in range(k + 1))}]")
        tr.rw(f"LCS={L}")
        tr.check(f"0≤{L}≤{min(m, k)} ✓")
        return tr.answer(answer).build()

    return "Give the length of the longest common subsequence.", surface, answer, data, steps


def _b_55_6(rng):  # Finite automata run — final state + accept verdict
    flip = rng.random() < 0.5  # δ toggles vs identity-on-a
    accept_state = rng.choice([0, 1])
    w = "".join(rng.choice("ab") for _ in range(rng.randint(2, 5)))
    state = 0
    trans = []
    for ch in w:
        nxt = (1 - state) if (ch == "a" or flip) else state
        trans.append((state, ch, nxt))
        state = nxt
    accepted = state == accept_state
    rule = "every symbol toggles" if flip else "'a' toggles, 'b' holds"
    surface = f"start=q0, accept=\\{{q{accept_state}\\}}, δ: {rule}, w={w}"
    answer = f"q{state}:{'accepted' if accepted else 'rejected'}"
    data = {"family": "alg_dfa_run", "flip": flip, "accept_state": accept_state, "w": w}

    def steps(q):
        tr = Trace(q, max_lines=11).given(surface).goal("final state; accept?").route("dfa")
        for a, ch, b in trans:
            tr.eval(f"q{a} →{ch} q{b}")
        rel = "∈" if accepted else "∉"
        tr.gate(f"q{state}{rel}\\{{q{accept_state}\\}}")
        tr.check(f"|w|={len(w)} processed ✓")
        return tr.answer(answer).build()

    return "Run the automaton and give the final state and verdict.", surface, answer, data, steps


# ==========================================================================
# Band-D stage 56 (abstract algebra) — orbit / Sylow / quotient / field
# ==========================================================================
def _b_56_1(rng):  # Orbit-Stabilizer II — |orbit|=|G|/|stab|
    # d=|orbit|=m/gcd(k,m) equals m verbatim whenever k is coprime to m -- and
    # for PRIME m every nonzero k IS coprime, so d=m was forced every draw,
    # exactly matching the already-printed "X=Z_m" modulus (measured ~77% of
    # draws a verbatim copy, not a coincidence). Restrict m to composite so a
    # proper divisor of m is always reachable, and bias k toward one; d=m
    # survives only as a <=15% edge. Also bias t away from 1: n=d·t reprints
    # d verbatim as "G=Z_n" whenever t=1.
    m = rng.choice([4, 6, 8, 9, 10, 12])
    achievable = sorted({m // math.gcd(k, m) for k in range(1, m)})
    proper = [x for x in achievable if x != m]
    d = rng.choice(proper) if proper and rng.random() < 0.85 else m
    candidates = [k for k in range(1, m) if m // math.gcd(k, m) == d]
    k = rng.choice(candidates)
    t = rng.randint(2, 4) if rng.random() < 0.85 else 1
    n = d * t  # |G|=n so that stab has t elements
    p = rng.randrange(m)
    surface = f"G=Z_{n}, X=Z_{m}, g·x=x+g·{k} mod {m}, point={p}"
    answer = str(d)
    data = {"family": "aa_orbit_stabilizer", "n": n, "m": m, "k": k, "p": p}

    def steps(q):
        return (Trace(q).given(surface).goal(f"|orb({p})|").route("orbit_stabilizer")
                .eval(f"stab={{g: {k}g≡0 mod {m}}}, |stab|={t}")
                .use("orbit_stabilizer", f"|orb|=|G|/|stab|={n}/{t}={d}")
                .check(f"|orb|·|stab|={d}·{t}={n} ✓")
                .answer(answer).build())

    return "Give the orbit size via orbit-stabilizer.", surface, answer, data, steps


def _b_56_2(rng):  # Sylow-Lite — admissible n_p set
    p = rng.choice([2, 3, 5])
    a = rng.randint(1, 2)
    m = rng.choice([x for x in range(2, 20) if x % p != 0])
    G = p ** a * m
    divs = [x for x in range(1, m + 1) if m % x == 0]
    adm = [x for x in divs if x % p == 1 % p]
    surface = f"|G|={G}={p}^{a}·{m}, p={p}"
    answer = ",".join(str(x) for x in adm)
    data = {"family": "aa_sylow_admissible", "p": p, "a": a, "m": m}

    def steps(q):
        return (Trace(q).given(surface).goal(f"admissible n_{p}").route("sylow")
                .rw(f"cofactor m={m}")
                .use("sylow", f"n_p∣{m} ∧ n_p≡1 mod {p}")
                .eval(f"divisors({m})={{{','.join(str(x) for x in divs)}}}")
                .gate(f"filter ≡1 mod {p} → {{{answer}}}")
                .check(f"∀n: {p}∣(n−1) ✓")
                .answer(answer).build())

    return "List the admissible Sylow counts n_p.", surface, answer, data, steps


def _b_56_3(rng):  # Product/Quotient Groups II — |G/H|
    # |G/H| = gcd(h,n). Uniform h makes gcd=1 (h coprime to n) ~62% of the time,
    # collapsing the answer to "1". Restrict G to composite orders (a prime Z_p
    # has only trivial quotients, so |G/H| is forced to 1 — a degenerate,
    # unguessable-by-design instance), then pick the target quotient order
    # uniformly over the achievable divisors of n and choose an h realizing it.
    # The order stays honestly = gcd(h,n); this only balances which divisor is asked.
    n = rng.choice([6, 8, 9, 10, 12])
    achievable = sorted({math.gcd(h, n) for h in range(1, n)})
    d = rng.choice(achievable)
    candidates = [h for h in range(1, n) if math.gcd(h, n) == d]
    # "last_number" (= h, the generator named right after H=<...>) scored ~52%:
    # whenever h itself is chosen AS the divisor d (a legal candidate, since
    # gcd(d,n)=d), qsize=n/(n/d)=d=h identically. Prefer a non-identity
    # representative when one exists; h=d survives only as a <=15% edge (and
    # is the ONLY option whenever d is n's "top" divisor with a singleton class).
    non_identity = [h for h in candidates if h != d]
    if non_identity and rng.random() < 0.85:
        h = rng.choice(non_identity)
    else:
        h = rng.choice(candidates)
    gg = math.gcd(h, n)
    Helems = list(range(0, n, gg))
    Hsize = len(Helems)
    qsize = n // Hsize
    surface = f"G=Z_{n}, H=⟨{h}⟩"
    answer = str(qsize)
    data = {"family": "aa_quotient_group", "n": n, "h": h}

    def steps(q):
        return (Trace(q).given(surface).goal("|G/H|").route("quotient_group")
                .eval(f"H={{{','.join(str(x) for x in Helems)}}}, |H|={Hsize}")
                .use("lagrange", f"|G/H|=|G|/|H|={n}/{Hsize}={qsize}")
                .check(f"{qsize}·{Hsize}={n} ✓")
                .answer(answer).build())

    return "Give the order of the quotient group G/H.", surface, answer, data, steps


def _b_56_4(rng):  # Ideals/Quotient Rings II — product in Z_n/(d)
    # Widen the quotient modulus d. The old space favored small divisors (d=2
    # collapses ~75% of products to 0, giving a 62% "0" majority). Sampling
    # d∈[3,9] with an ambient ring n=d·k (k≥2, so d genuinely divides n) spreads
    # the products a·b mod d across 0..d−1 and drops the top answer below 0.55.
    d = rng.randint(3, 9)
    k = rng.randint(2, 3)
    n = d * k
    # "min_number" scored ~50%: a=0 or b=0 forces prod=0, and 0 is then also
    # the smallest number printed in the question -- a free coincidence, not
    # reasoning. a=1 or b=1 is the same disease one level up: the identity
    # multiplier makes the product an EXACT verbatim copy of the other
    # printed operand (measured: b=1 alone landed ~24% of all draws, all of
    # them a literal a==answer copy). Draw both operands away from {0,1} 85%
    # of the time; the full range (incl. 0 and 1) stays a real (<=15%) edge.
    # Modulus 3 leaves only residue 2 outside {0,1} -- still nontrivial
    # (2·2 mod 3=1≠2), it just repeats the same pair more often.
    nontrivial = [x for x in range(d) if x not in (0, 1)]
    if nontrivial and rng.random() < 0.85:
        a = rng.choice(nontrivial)
        b = rng.choice(nontrivial)
    else:
        a = rng.randrange(d)
        b = rng.randrange(d)
    ab = a * b
    prod = ab % d
    surface = f"R=Z_{n}, ideal=({d}), a={a}, b={b}"
    answer = str(prod)
    data = {"family": "aa_quotient_ring", "n": n, "d": d, "a": a, "b": b}

    def steps(q):
        return (Trace(q).given(surface).goal(f"a·b in R/({d})").route("quotient_ring")
                .eval(f"|R/({d})|={d}={n}/{n // d}")
                .eval(f"a·b={a}·{b}={ab}")
                .rw(f"{ab} mod {d}={prod}")
                .check(f"{prod}≡{ab} mod {d} ✓")
                .answer(answer).build())

    return "Multiply the representatives in the quotient ring.", surface, answer, data, steps


def _b_56_5(rng):  # Toy field extension — reduce product in F_p[x]/(x²+1)
    p = rng.choice([3, 5, 7])
    a1, a0, b1, b0 = (rng.randrange(p) for _ in range(4))
    A2 = a1 * b1
    A1 = a1 * b0 + a0 * b1
    A0 = a0 * b0
    c1 = A1 % p
    c0 = (A0 - A2) % p
    surface = f"F_{p}[x]/(x²+1), a={a1}x+{a0}, b={b1}x+{b0}"
    answer = f"{c1},{c0}"
    data = {"family": "aa_field_extension", "p": p, "a1": a1, "a0": a0, "b1": b1, "b0": b0}

    def steps(q):
        return (Trace(q).given(surface).goal("a·b reduced").route("field_ext")
                .eval(f"a·b=({a1}·{b1})x²+({a1}·{b0}+{a0}·{b1})x+{a0}·{b0}")
                .eval(f"={A2}x²+{A1}x+{A0}")
                .sub(f"x²≡−1 → const={A0}−{par(A2)}={ff(A0 - A2)}, x-coeff={A1}")
                .rw(f"mod {p}: c1={A1} mod {p}={c1}, c0={ff(A0 - A2)} mod {p}={c0}")
                .check(f"0≤{c1}<{p}, 0≤{c0}<{p} ✓")
                .answer(answer).build())

    return "Multiply and reduce in the toy field extension.", surface, answer, data, steps


def _b_56_6(rng):  # Irreducibility II — root scan over F_p
    # CANNED-POOL REPAIR: p∈{2,3,5,7} x c∈[1,p−1] = 13 instances. The scan is
    # valid over any prime field; p runs to 19 (the scan prints one f(r) per
    # residue, so p bounds the line length) for 69 instances.
    p = rng.choice((2, 3, 5, 7, 11, 13, 17, 19))
    c = rng.randint(1, p - 1)
    roots = [r for r in range(p) if (r * r + c) % p == 0]
    surface = f"f(x)=x²+{c}, p={p}"
    answer = ",".join(str(r) for r in roots) if roots else "irreducible"
    data = {"family": "aa_irreducibility", "p": p, "c": c}

    def steps(q):
        scan = ", ".join(f"f({r})={(r * r + c) % p}" for r in range(p))
        t = Trace(q).given(surface).goal(f"roots in F_{p}, or irreducible").route("root_scan")
        t.eval(scan)
        if roots:
            t.gate(f"roots={{{answer}}}")
            t.check(f"∀r∈ans: r²+{c}≡0 mod {p} ✓")
        else:
            t.gate(f"no r with f(r)≡0 mod {p}")
            t.qed("degree 2, no linear factor → irreducible")
        return t.answer(answer).build()

    return "Find the roots over F_p, or declare irreducible.", surface, answer, data, steps

# --------------------------------------------------------------------------
# dispatch table
# --------------------------------------------------------------------------
BUILDERS = {
    "41.1": _b_41_1, "41.2": _b_41_2, "41.3": _b_41_3, "41.4": _b_41_4, "41.5": _b_41_5, "41.6": _b_41_6,
    "42.1": _b_42_1, "42.2": _b_42_2, "42.3": _b_42_3, "42.4": _b_42_4, "42.5": _b_42_5, "42.6": _b_42_6,
    "43.1": _b_43_1, "43.2": _b_43_2, "43.3": _b_43_3, "43.4": _b_43_4, "43.5": _b_43_5, "43.6": _b_43_6,
    "44.1": _b_44_1, "44.2": _b_44_2, "44.3": _b_44_3, "44.4": _b_44_4, "44.5": _b_44_5, "44.6": _b_44_6,
    "45.1": _b_45_1, "45.2": _b_45_2, "45.3": _b_45_3, "45.4": _b_45_4, "45.5": _b_45_5, "45.6": _b_45_6,
    "46.1": _b_46_1, "46.2": _b_46_2, "46.3": _b_46_3, "46.4": _b_46_4, "46.5": _b_46_5, "46.6": _b_46_6,
    "47.1": _b_47_1, "47.2": _b_47_2, "47.3": _b_47_3, "47.4": _b_47_4, "47.5": _b_47_5, "47.6": _b_47_6,
    "48.1": _b_48_1, "48.2": _b_48_2, "48.3": _b_48_3, "48.4": _b_48_4, "48.5": _b_48_5, "48.6": _b_48_6,
    "49.1": _b_49_1, "49.2": _b_49_2, "49.3": _b_49_3, "49.4": _b_49_4, "49.5": _b_49_5, "49.6": _b_49_6,
    "50.1": _b_50_1, "50.2": _b_50_2, "50.2.1": _b_50_2_1, "50.2.2": _b_50_2_2, "50.2.3": _b_50_2_3,
    "50.2.4": _b_50_2_4, "50.3": _b_50_3, "50.3.1": _b_50_3_1, "50.3.2": _b_50_3_2, "50.3.3": _b_50_3_3,
    "50.3.4": _b_50_3_4, "50.4": _b_50_4, "50.5": _b_50_5, "50.6": _b_50_6,
    "51.1": _b_51_1, "51.2": _b_51_2, "51.2.1": _b_51_2_1, "51.2.2": _b_51_2_2, "51.2.3": _b_51_2_3,
    "51.2.4": _b_51_2_4, "51.3": _b_51_3, "51.3.1": _b_51_3_1, "51.3.2": _b_51_3_2, "51.3.3": _b_51_3_3,
    "51.3.4": _b_51_3_4, "51.4": _b_51_4, "51.5": _b_51_5, "51.5.1": _b_51_5_1, "51.5.2": _b_51_5_2,
    "51.5.3": _b_51_5_3, "51.5.4": _b_51_5_4, "51.6": _b_51_6,
    "52.1": _b_52_1, "52.2": _b_52_2, "52.3": _b_52_3, "52.4": _b_52_4, "52.5": _b_52_5,
    "52.6": _b_52_6, "52.6.1": _b_52_6_1, "52.6.2": _b_52_6_2, "52.6.3": _b_52_6_3, "52.6.4": _b_52_6_4,
    "53.1": _b_53_1, "53.2": _b_53_2, "53.3": _b_53_3, "53.4": _b_53_4, "53.5": _b_53_5, "53.6": _b_53_6,
    "54.1": _b_54_1, "54.2": _b_54_2, "54.2.1": _b_54_2_1, "54.2.2": _b_54_2_2, "54.2.3": _b_54_2_3,
    "54.2.4": _b_54_2_4, "54.2.5": _b_54_2_5, "54.3": _b_54_3, "54.4": _b_54_4, "54.5": _b_54_5, "54.6": _b_54_6,
    "55.1": _b_55_1, "55.2": _b_55_2, "55.3": _b_55_3, "55.4": _b_55_4, "55.5": _b_55_5,
    "55.5.1": _b_55_5_1, "55.5.2": _b_55_5_2, "55.5.3": _b_55_5_3, "55.5.4": _b_55_5_4, "55.6": _b_55_6,
    "56.1": _b_56_1, "56.2": _b_56_2, "56.3": _b_56_3, "56.4": _b_56_4, "56.5": _b_56_5, "56.6": _b_56_6,
}


def build(stage: str, rng):
    """Return (q_core, surface, answer, data, steps_fn) for a migrated stage, or None."""
    fn = BUILDERS.get(stage)
    if fn is None:
        return None
    return fn(rng)
