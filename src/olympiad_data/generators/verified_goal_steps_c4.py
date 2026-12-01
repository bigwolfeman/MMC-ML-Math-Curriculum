"""Derivation renderers for verified-goal breadth cluster c4: stages 81-84 (point-set topology, category theory, cross-domain synthesis, broad proof capstone).

See ``verified_goal_steps.py`` for the renderer contract. In short: pure
mathematical notation (UTF-8 or LaTeX, no English), exactly one transformation
per line, exact arithmetic via ``fractions.Fraction``, and derive rather than
restate. The corresponding data builders live in
``verified_goal_breadth_c4.py`` -- read the builder for an op before writing
its renderer, so the emitted lines reproduce the mathematics it actually did.

Notes specific to this cluster
------------------------------
* Element labels (``m0``, ``x_bad``, ``stray``, hex digests, artifact ids) are
  *names of objects in a finite set*, taken verbatim from the payload. Renaming
  them would decouple the trace from the certified data, so they are printed
  as-is; they are identifiers, not prose.
* Bands 81/82 are verdict bands: the certified quantity is a boolean
  (``metric``/``not_metric``, ``commutes``/``broken``, ...). The renderers show
  the axiom-by-axiom / arrow-by-arrow check that *produces* the verdict, and do
  not restate the verdict afterwards.
* Band 83 carries the genuinely hard hidden mathematics (exact OLS, exact 2x2
  spectra, CRT reductions, Burnside) and gets the deepest derivations.
* Payload-carried values (``solution``, ``eigs``, ``members``, ``missing_point``)
  are read from the payload wherever they pin the answer, so a renderer cannot
  drift away from ``problem.answer``.

Token budget
------------
Training truncates at ``seq_len=512`` from the RIGHT, so an overlong trace
loses its ``<|A|>`` region entirely. Every line here is written for a <=400
token worst case (question + envelope + derivation); a composition-per-element
check is merged onto ONE line per element rather than split across two, and a
table is only introduced when no derivation line already exposes it.
``scratchpad``-side measurement lives with the cluster report -- stages whose
*honest* derivation cannot fit are reported, never silently compressed into a
magic jump.
"""
from __future__ import annotations

from fractions import Fraction

from olympiad_data.generators.trace_notation import (
    eq_chain,
    lcd_sum,
    over,
    signed_sum,
    sum_chain,
    sum_links,
    weighted_sum_links,
)
from olympiad_data.generators.verified_goal_steps import MINUS, num, renders

__all__: list[str] = []

_SUBSCRIPTS = "₀₁₂₃₄₅₆₇₈₉"
_SUPERSCRIPTS = "⁰¹²³⁴⁵⁶⁷⁸⁹"


# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------


def _rat(value) -> Fraction:
    """Payload rational: ``[num, den]`` pair or bare int."""
    if isinstance(value, (list, tuple)):
        numerator, denominator = int(value[0]), int(value[1])
        return Fraction(numerator, denominator)
    return Fraction(int(value))


def _sub(index) -> str:
    return "".join(_SUBSCRIPTS[int(digit)] for digit in str(index))


def _sup(index) -> str:
    return "".join(_SUPERSCRIPTS[int(digit)] for digit in str(index))


def _par(value) -> str:
    """A term inside a product/sum: negatives get parentheses, so ``a·(−2)``."""
    rendered = num(value)
    return f"({rendered})" if rendered.startswith(MINUS) else rendered


def _lbl(value) -> str:
    """A finite-set element label: int, string name, or tagged tuple."""
    if isinstance(value, bool):
        return "1" if value else "0"
    if isinstance(value, (int, Fraction)):
        return num(value)
    if isinstance(value, (list, tuple)):
        return "(" + ",".join(_lbl(item) for item in value) + ")"
    return str(value).replace("-", MINUS)


def _key(value):
    """Hashable form of a payload label (lists are used as tagged elements)."""
    return tuple(value) if isinstance(value, list) else value


def _rows(table) -> list[tuple]:
    """``[[x, y], ...]`` payload table -> ordered (key, value) pairs."""
    if not isinstance(table, list):
        return []
    return [(_key(row[0]), row[1]) for row in table if isinstance(row, list) and len(row) == 2]


def _map(table) -> dict:
    return dict(_rows(table))


def _tab(name: str, table) -> str:
    """One-line finite function: ``f=[0↦m1,1↦m0]``."""
    body = ",".join(f"{_lbl(k)}↦{_lbl(v)}" for k, v in _rows(table))
    return f"{name}=[{body}]"


def _set(items) -> str:
    rendered = [_lbl(item) for item in items]
    return "{" + ",".join(rendered) + "}" if rendered else "∅"


def _rset(items) -> str:
    rendered = [num(item) for item in items]
    return "{" + ",".join(rendered) + "}" if rendered else "∅"


def _family(name: str, sets) -> str:
    """A family of sets. Angle brackets outside, braces inside: never ``{{``."""
    return f"fact: {name}=⟨" + ",".join(_set(sub) for sub in sets) + "⟩"


def _cmp(left: Fraction, right: Fraction, strict: bool) -> str:
    """The comparison glyph that makes ``left ? right`` a TRUE statement."""
    if strict:
        return "<" if left < right else "≥"
    return "≤" if left <= right else ">"


# ---------------------------------------------------------------------------
# Stage 81 -- point-set topology
# ---------------------------------------------------------------------------


@renders("metric_axioms_table", goal="d metric?")
def _metric_axioms_table(c: dict) -> tuple[str, ...]:
    """Positivity, then the triangle inequality on every unordered triple.

    Builder ``verified_goal_breadth_c4._topology81_data`` 81.1/81.8. ``d`` is an
    unordered-pair table; the oracle quantifies the triangle inequality over all
    ordered triples. With positive distances the binding instance of a triple is
    its LARGEST side, so one gate per unordered triple is complete: for
    a <= b <= c, ``c <= a+b`` implies ``b <= a+c`` and ``a <= b+c``. The gate
    glyph is computed from the numbers, so a violated triple prints ``>`` and is
    itself the witness -- no verdict line is appended.
    """
    points = list(c.get("points") or [])
    dist = {frozenset((row[0], row[1])): _rat(row[2]) for row in c.get("d") or []}
    if not dist:
        return ()
    smallest = min(dist.values())
    lines = [f"gate: \\min d={num(smallest)}>0"]
    for a in range(len(points)):
        for b in range(a + 1, len(points)):
            for k in range(b + 1, len(points)):
                triple = (points[a], points[b], points[k])
                sides = sorted(
                    (
                        (dist[frozenset((triple[i], triple[j]))], triple[i], triple[j],
                         triple[3 - i - j])
                        for i, j in ((0, 1), (0, 2), (1, 2))
                    ),
                    key=lambda item: item[0],
                )
                longest, p, q, mid = sides[-1]
                left = dist[frozenset((p, mid))]
                right = dist[frozenset((mid, q))]
                lines.append(
                    f"gate: d({_lbl(p)},{_lbl(q)})={num(longest)}"
                    f"{_cmp(longest, left + right, strict=False)}"
                    f"{num(left)}+{num(right)}={num(left + right)}"
                )
    return tuple(lines)


@renders("ball_membership", goal="|B(c,r)|")
def _ball_membership(c: dict) -> tuple[str, ...]:
    """B(c,r) membership point by point, then the cardinality the answer wants.

    Builder 81.2 (``real_line`` sample points / ``finite`` metric space) and
    81.8 (``finite``, radius drawn against the metric certified just above).
    Each point costs one line: distance, comparison and verdict chain together.
    """
    open_ball = bool(c.get("open"))
    radius = _rat(c.get("radius"))
    kind = str(c.get("kind"))
    lines: list[str] = []
    if kind == "real_line":
        center = _rat(c.get("center"))
        samples = c.get("points") or []
        inside = 0
        for index, row in enumerate(samples, start=1):
            x = _rat(row[0])
            gap = abs(x - center)
            member = gap < radius if open_ball else gap <= radius
            inside += 1 if member else 0
            lines.append(
                f"gate: |{num(x)}{MINUS}{num(center)}|={num(gap)}"
                f"{_cmp(gap, radius, strict=open_ball)}{num(radius)}"
                f"⇒p{_sub(index)}{'∈' if member else '∉'}B"
            )
        lines.append(f"eval: |B∩P|/|P|={num(inside)}/{num(len(samples))}")
        return tuple(lines)
    if kind == "finite":
        points = list(c.get("points") or [])
        dist = {frozenset((row[0], row[1])): _rat(row[2]) for row in c.get("d") or []}
        center = c.get("center")
        members = list(c.get("members") or [])
        for point in points:
            gap = Fraction(0) if point == center else dist.get(frozenset((center, point)))
            if gap is None:
                continue
            member = point in members
            lines.append(
                f"gate: d({_lbl(center)},{_lbl(point)})={num(gap)}"
                f"{_cmp(gap, radius, strict=open_ball)}{num(radius)}"
                f"⇒{_lbl(point)}{'∈' if member else '∉'}B"
            )
        lines.append(f"eval: |B|={num(len(members))}")
        return tuple(lines)
    return ()


@renders("subspace_separation", goal="S connected?")
def _subspace_separation(c: dict) -> tuple[str, ...]:
    """Connectedness: interval convexity, or an explicit two-open separation.

    Builder 81.3. The ``witness`` branch carries the work: every point of X is
    placed in exactly one of two disjoint open intervals, then the parts are
    shown to cover X and to be nonempty.
    """
    kind = str(c.get("kind"))
    if kind == "interval":
        lo, hi = _rat(c.get("lo")), _rat(c.get("hi"))
        return (
            f"fact: ∀x: {num(lo)}≤x≤{num(hi)}⇒x∈X",
            "gate: ∄(U,V): X=U∪V, U∩V=∅, U≠∅, V≠∅",
        )
    if kind == "witness":
        u_lo, u_hi = (_rat(part) for part in c.get("U_interval"))
        v_lo, v_hi = (_rat(part) for part in c.get("V_interval"))
        points = [_rat(x) for x in c.get("X") or []]
        lines = [f"gate: {num(u_hi)}≤{num(v_lo)}⇒U∩V=∅"]
        for x in points:
            if u_lo < x < u_hi:
                lines.append(f"gate: {num(u_lo)}<{num(x)}<{num(u_hi)}⇒{num(x)}∈U")
            elif v_lo < x < v_hi:
                lines.append(f"gate: {num(v_lo)}<{num(x)}<{num(v_hi)}⇒{num(x)}∈V")
        lines.append("gate: (X∩U)∪(X∩V)=X, X∩U≠∅, X∩V≠∅")
        return tuple(lines)
    return ()


@renders("finite_subcover_gate", goal="S compact?")
def _finite_subcover_gate(c: dict) -> tuple[str, ...]:
    """Compactness: pick one open per point, or watch (0,1) leak a point.

    Builder 81.4. For ``unit_open_interval`` the cover is {(1/n,1)}; a finite
    subcover with largest index N unions to (1/N,1), which misses
    ``missing_point``=1/(N+1). That point is read from the payload.
    """
    kind = str(c.get("kind"))
    if kind == "finite_space":
        size = len(list(c.get("points") or []))
        return (
            f"eval: |X|={num(size)}",
            f"gate: ∀𝒰: X⊆⋃𝒰⇒∃𝒱⊆𝒰: |𝒱|≤{num(size)}, X⊆⋃𝒱",
        )
    if kind == "unit_open_interval":
        n = int(c.get("N"))
        missing = _rat(c.get("missing_point"))
        edge = Fraction(1, n)
        return (
            f"eval: ⋃_{{n≤{num(n)}}}(1/n,1)=(1/{num(n)},1)",
            f"gate: 0<{num(missing)}<1⇒{num(missing)}∈(0,1)",
            f"gate: {num(missing)}≤{num(edge)}⇒{num(missing)}∉(1/{num(n)},1)",
        )
    return ()


@renders("preimage_open_gate", goal="f⁻¹(U) ∈ T ∀U?")
def _preimage_open_gate(c: dict) -> tuple[str, ...]:
    """Continuity of a finite map: every preimage of an open set tested.

    Builder 81.5. Neither topology appears in the question, so both families are
    introduced once (angle brackets outside, braces inside -- ``{{`` is a trace
    slot marker and fails validation), then f⁻¹ is computed set by set and its
    openness read off in the same line.
    """
    x_points = list(c.get("X") or [])
    opens_x = [frozenset(sub) for sub in c.get("opens_X") or []]
    opens_y = c.get("opens_Y") or []
    f_map = _map(c.get("f_table"))
    lines = [
        _family("T_X", c.get("opens_X") or []),
        _family("T_Y", opens_y),
        "fact: " + _tab("f", c.get("f_table")),
    ]
    for open_set in opens_y:
        target = set(open_set)
        preimage = [x for x in x_points if f_map.get(_key(x)) in target]
        is_open = frozenset(preimage) in opens_x
        lines.append(
            f"eval: f⁻¹({_set(open_set)})={_set(preimage)}"
            f"{'∈' if is_open else '∉'}T_X"
        )
    return tuple(lines)


@renders("open_set_count_invariant", goal="|T_X|=|T_Y|?")
def _open_set_count_invariant(c: dict) -> tuple[str, ...]:
    """|T_X| = |T_Y| is necessary for a homeomorphism (builder 81.7)."""
    opens_x = c.get("opens_x") or []
    opens_y = c.get("opens_y") or []
    count_x, count_y = len(opens_x), len(opens_y)
    return (
        _family("T_X", opens_x),
        _family("T_Y", opens_y),
        f"eval: |T_X|={num(count_x)}, |T_Y|={num(count_y)}",
        "fact: X≅Y⇒|T_X|=|T_Y|",
        f"gate: {num(count_x)}{'=' if count_x == count_y else '≠'}{num(count_y)}",
    )


# ---------------------------------------------------------------------------
# Stage 82 -- category theory lite
# ---------------------------------------------------------------------------


@renders("finite_compose_eq", goal="g∘f")
def _finite_compose_eq(c: dict) -> tuple[str, ...]:
    """g∘f replayed element by element against the declared composite.

    Builders 82.1, 82.2, 82.8 (identity/composition laws) and 84.3, 84.9
    (permutation inverse reversal, orbit-stabilizer). ``composable=false`` is
    the middle-object reject: some f-value escapes dom(g). The per-element line
    exposes both f(x) and g(f(x)), so no separate f/g table is needed; the
    candidate table IS printed (in both the equal and unequal branch, so the
    presence of a table never leaks the verdict).
    """
    f_rows = _rows(c.get("f"))
    g_map = _map(c.get("g"))
    if not bool(c.get("composable", True)):
        for x, y in f_rows:
            if _key(y) not in g_map:
                return (
                    f"wit: f({_lbl(x)})={_lbl(y)}∉\\operatorname{{dom}}(g)"
                    f"={_set(list(g_map))}",
                    "gate: ∄g∘f",
                )
        return ()
    composite = _map(c.get("composite"))
    if not composite:
        return ()
    lines: list[str] = []
    computed: dict = {}
    for x, y in f_rows:
        if _key(y) not in g_map:
            return ()
        computed[x] = g_map[_key(y)]
        lines.append(f"eval: (g∘f)({_lbl(x)})=g({_lbl(y)})={_lbl(computed[x])}")
    lines.append("fact: " + _tab("c", c.get("composite")))
    mismatch = next(
        (x for x in computed if _key(computed[x]) != _key(composite.get(x))), None
    )
    if mismatch is None:
        lines.append("gate: c=g∘f")
    else:
        lines.append(
            f"wit: c({_lbl(mismatch)})={_lbl(composite.get(mismatch))}"
            f"≠{_lbl(computed[mismatch])}=(g∘f)({_lbl(mismatch)})"
        )
    return tuple(lines)


@renders("diagram_commute_table", goal="ρ∘τ=β∘λ?")
def _diagram_commute_table(c: dict) -> tuple[str, ...]:
    """Square: ρ∘τ against β∘λ, one domain element per line.

    Builder 82.3. Arrow names are symbolic (τ top, ρ right, λ left, β bottom) so
    they do not collide with the element labels ``a0``/``b0``/``p0``, and each
    line carries both legs of the square so the tables need no separate lines.
    """
    right = _map(c.get("right"))
    left = _map(c.get("left"))
    bottom = _map(c.get("bottom"))
    lines: list[str] = []
    for x, mid in _rows(c.get("top")):
        if _key(mid) not in right or x not in left:
            continue
        low = left[x]
        if _key(low) not in bottom:
            continue
        via_top = right[_key(mid)]
        via_left = bottom[_key(low)]
        head = f"ρτ({_lbl(x)})=ρ({_lbl(mid)})={_lbl(via_top)}"
        tail = f"{_lbl(via_left)}=β({_lbl(low)})=βλ({_lbl(x)})"
        if _key(via_top) == _key(via_left):
            lines.append(f"eval: {head}={tail}")
        else:
            lines.append(f"wit: {head}≠{tail}")
    return tuple(lines)


@renders("product_pairing", goal="⟨f,g⟩, [f,g]")
def _product_pairing(c: dict) -> tuple[str, ...]:
    """⟨f,g⟩ against the projections, or [f,g] against the injections.

    Builder 82.4. Coproduct tags ``["inl",x]``/``["inr",y]`` are rendered as the
    injections ι₁/ι₂. Each line exposes the component values it pairs, so f and
    g need no table lines.
    """
    kind = str(c.get("kind", "product"))
    if kind == "product":
        f_map, g_map = _map(c.get("f")), _map(c.get("g"))
        lines = [
            f"eval: ⟨f,g⟩({_lbl(x)})=(f({_lbl(x)}),g({_lbl(x)}))"
            f"=({_lbl(f_map[x])},{_lbl(g_map[x])})"
            for x in f_map
            if x in g_map
        ]
        lines.append("gate: π₁⟨f,g⟩=f, π₂⟨f,g⟩=g")
        return tuple(lines)
    if kind == "coproduct":
        lines = []
        for tag, value in _rows(c.get("copair")):
            if not isinstance(tag, tuple) or len(tag) != 2:
                continue
            side, x = tag
            arrow, source = ("ι₁", "f") if side == "inl" else ("ι₂", "g")
            lines.append(
                f"eval: [f,g]{arrow}({_lbl(x)})={source}({_lbl(x)})={_lbl(value)}"
            )
        lines.append("gate: [f,g]ι₁=f, [f,g]ι₂=g")
        return tuple(lines)
    return ()


@renders("functor_preserves_composite", goal="F(g∘f)=F(g)∘F(f)?")
def _functor_preserves_composite(c: dict) -> tuple[str, ...]:
    """F(g∘f) against F(g)∘F(f) (builder 82.5/82.8).

    The oracle compares the declared ``Fgf`` table with ``Fg∘Ff``; that is what
    is replayed here, one image object per line, then the declared table and the
    verdict it forces.
    """
    fg_map = _map(c.get("Fg"))
    fgf_map = _map(c.get("Fgf"))
    lines: list[str] = []
    mismatch = None
    for fx, fy in _rows(c.get("Ff")):
        if _key(fy) not in fg_map or fx not in fgf_map:
            continue
        composed = fg_map[_key(fy)]
        lines.append(f"eval: (Fg∘Ff)({_lbl(fx)})=Fg({_lbl(fy)})={_lbl(composed)}")
        if _key(composed) != _key(fgf_map[fx]) and mismatch is None:
            mismatch = (fx, composed, fgf_map[fx])
    if not lines:
        return ()
    lines.append("fact: " + _tab("F(g∘f)", c.get("Fgf")))
    if mismatch is None:
        lines.append("gate: F(g∘f)=Fg∘Ff")
    else:
        fx, composed, declared = mismatch
        lines.append(
            f"wit: F(g∘f)({_lbl(fx)})={_lbl(declared)}≠{_lbl(composed)}"
        )
    return tuple(lines)


@renders("naturality_table", goal="Gf∘η=η′∘Ff?")
def _naturality_table(c: dict) -> tuple[str, ...]:
    """Naturality square: Gf∘η against η'∘Ff on each object (builder 82.6)."""
    ff_map = _map(c.get("Ff"))
    gf_map = _map(c.get("Gf"))
    eta_dst = _map(c.get("eta_dst"))
    lines: list[str] = []
    for x, y in _rows(c.get("eta_src")):
        if _key(y) not in gf_map or x not in ff_map:
            continue
        upper = ff_map[x]
        if _key(upper) not in eta_dst:
            continue
        via_src = gf_map[_key(y)]
        via_dst = eta_dst[_key(upper)]
        head = f"Gfη({_lbl(x)})=Gf({_lbl(y)})={_lbl(via_src)}"
        tail = f"{_lbl(via_dst)}=η'({_lbl(upper)})=η'Ff({_lbl(x)})"
        lines.append(
            f"eval: {head}={tail}" if _key(via_src) == _key(via_dst)
            else f"wit: {head}≠{tail}"
        )
    return tuple(lines)


@renders("quotient_factor_gate", goal="k̄: k=k̄∘q ∃?")
def _quotient_factor_gate(c: dict) -> tuple[str, ...]:
    """k factors through q iff k is constant on every q-fiber (builder 82.7)."""
    k_map = _map(c.get("k"))
    fibers: dict = {}
    for x, label in _rows(c.get("q")):
        fibers.setdefault(_key(label), []).append(x)
    lines: list[str] = []
    split = False
    for label, members in fibers.items():
        values = [k_map.get(x) for x in members]
        if any(value is None for value in values):
            continue
        body = ",".join(f"k({_lbl(x)})={_lbl(v)}" for x, v in zip(members, values))
        if all(_key(value) == _key(values[0]) for value in values):
            lines.append(f"eval: q⁻¹({_lbl(label)})={_set(members)}, {body}")
        else:
            lines.append(f"wit: q⁻¹({_lbl(label)})={_set(members)}, {body}")
            split = True
    if not lines:
        return ()
    if not split and c.get("induced") is not None:
        lines.append("fact: " + _tab("k̄", c.get("induced")))
        lines.append("gate: k̄q=k")
    elif split:
        lines.append("gate: ∄k̄: k̄q=k")
    return tuple(lines)


# ---------------------------------------------------------------------------
# Stage 83 -- cross-domain synthesis II
# ---------------------------------------------------------------------------


def _group_atoms(support, probs, powers) -> list[tuple[Fraction, list[Fraction], list[str]]]:
    """Atoms grouped by the value of x^a·y^b, in first-seen order.

    Each entry is (value, probabilities of the atoms landing on it, the
    factor text of the first such atom). E[f(X,Y)] depends only on the law of
    f(X,Y) (law of the unconscious statistician), so the moment is a sum over
    distinct values with the grouped probability -- and the grouping itself is
    shown on a ``fact:`` line by ``_group_facts`` whenever a value collects
    more than one atom.
    """
    grouped: dict[Fraction, list[Fraction]] = {}
    factors: dict[Fraction, str] = {}
    order: list[Fraction] = []
    for point, prob in zip(support, probs):
        coords = [_rat(part) for part in point]
        value = Fraction(1)
        parts: list[str] = []
        for axis, power in enumerate(powers):
            value *= coords[axis] ** power
            if power == 1:
                parts.append(_par(coords[axis]))
            elif power > 1:
                parts.append(f"{_par(coords[axis])}{_sup(power)}")
        if value not in grouped:
            grouped[value] = []
            factors[value] = "·".join(parts)
            order.append(value)
        grouped[value].append(prob if isinstance(prob, Fraction) else _rat(prob))
    return [(value, grouped[value], factors[value]) for value in order]


def _moment_name(powers) -> str:
    return "".join(
        f"{name}{_sup(power) if power > 1 else ''}"
        for name, power in zip("xy", powers)
        if power
    )


def _group_facts(name: str, groups) -> str | None:
    """``P(x=±2)=1/3+1/6=1/2`` -- how each grouped probability was formed.

    None when no value collects two atoms (nothing was grouped). ``v`` and
    ``−v`` with the same probability list merge into one ``±v`` term, which is
    exactly the symmetric support of 83.1/83.8.
    """
    parts: list[str] = []
    done: set[Fraction] = set()
    for value, plist, _ in groups:
        if len(plist) < 2 or value in done:
            continue
        mirror = next(
            (v for v, pl, _ in groups if v == -value and v != value and pl == plist and v not in done),
            None,
        )
        label = f"±{num(abs(value))}" if mirror is not None else num(value)
        done.add(value)
        if mirror is not None:
            done.add(mirror)
        parts.append(f"P({name}={label})={sum_chain(plist)}")
    return ", ".join(parts) or None


def _moment_links(groups, tail: str = "") -> list[str]:
    """Term list with the factors written out (``6²·1/2+(−6)²·1/2``), then
    the unreduced products (``36/2+36/2``) and their sum one operation apart.

    Evaluating a factor and writing it over the probability's denominator is
    one link: ``6²·1/2 → 36/2`` squares; ``36·1/12 → 36/12`` is notation.
    ``tail`` is appended to the first two links (the mean correction).
    """
    pairs = [(value, sum(plist, Fraction(0))) for value, plist, _ in groups]
    factor_terms = "+".join(f"{factors}·{_par(p)}" for (_, _, factors), (_, p) in zip(groups, pairs))
    links = weighted_sum_links(pairs)
    return [factor_terms + tail, *links[1:]]


@renders("cov_matrix_psd", goal="Σ, Σ⪰0?")
def _cov_matrix_psd(c: dict) -> tuple[str, ...]:
    """Exact moments -> Σ -> the 2x2 PSD gate (builder 83.1/83.8).

    Every entry of Σ is recomputed from the distribution the way the oracle
    does, σⱼₖ = E[xⱼxₖ] − E[xⱼ]E[xₖ], exactly over Fraction, and since
    2026-09-05 every ``=`` is one operation. The fused form
    (``σ₁₂=4·2/3+(−4)·1/3−0=4/3``, ``\\detΣ=4·4−4/3²=128/9``) was the shape
    the live d512 run plateaued on at 83.1 (holdout 0.48-0.80 after the
    82.x stages graduated in ~2k steps).

    Two symmetries of the law, both read off the atoms and stated on a
    ``fact:`` line, keep the honest trace inside the 512-token ceiling:

    * ``P(x,y)=P(−x,−y)`` gives E[x]=E[y]=0 outright (the term-by-term
      E[x]=6·1/2+(−6)·1/2=… it replaces was 35 tokens per axis).
    * ``P(x,y)=P(y,x)`` gives σ₂₂=σ₁₁, so the y-side lines cite the x-side
      instead of repeating its arithmetic digit for digit.

    Where x² is constant on the support (every ±s law), E[x²] is that
    constant; otherwise the moment is written out through
    ``weighted_sum_links``. A value of xy that collects several atoms is
    grouped on a ``fact:`` line (``P(xy=36)=5/24+5/24=10/24=5/12``); when
    the check carries ``agreement_given`` (83.8, whose question states
    P(x=y) and P(x≠y)) the grouped probabilities are cited from the question
    instead of being re-derived from atoms the question never printed.
    """
    support = c.get("support") or []
    probs = [_rat(p) for p in c.get("probs") or []]
    if not support or len(support) != len(probs):
        return ()
    lines: list[str] = []
    law = sorted((tuple(_rat(v) for v in point), prob) for point, prob in zip(support, probs))
    neg_symmetric = law == sorted(((-x, -y), prob) for (x, y), prob in law)
    swap_symmetric = law == sorted(((y, x), prob) for (x, y), prob in law)
    symmetries = ["P(x,y)"]
    if neg_symmetric:
        symmetries.append(f"P({MINUS}x,{MINUS}y)")
    if swap_symmetric:
        symmetries.append("P(y,x)")
    if len(symmetries) > 1:
        lines.append("fact: " + "=".join(symmetries))

    axis_groups = [_group_atoms(support, probs, [1, 0]), _group_atoms(support, probs, [0, 1])]
    means = [sum((v * sum(pl, Fraction(0)) for v, pl, _ in groups), Fraction(0)) for groups in axis_groups]
    if neg_symmetric:
        lines.append("eval: E[x]=E[y]=0")
    else:
        for axis, name in enumerate("xy"):
            fact = _group_facts(name, axis_groups[axis])
            if fact and not (axis == 1 and swap_symmetric):
                lines.append(f"fact: {fact}")
            if axis == 1 and swap_symmetric:
                lines.append(f"eval: E[y]=E[x]={num(means[1])}")
            else:
                lines.append(f"eval: E[{name}]={eq_chain(*_moment_links(axis_groups[axis]))}")

    cross_groups = _group_atoms(support, probs, [1, 1])
    comonotone = all(_rat(point[0]) == _rat(point[1]) for point in support)
    if comonotone:
        # x=y on every atom, so xy=x² and σ₁₂ is σ₁₁ (cited after σ₁₁ below).
        lines.append("fact: P(x≠y)=0")
    if comonotone:
        pass  # σ₁₂ cites σ₁₁; no grouped product probability is used.
    elif c.get("agreement_given") and len(cross_groups) == 2:
        # The question states P(x=y) and P(x≠y); xy=s² exactly when x=y.
        agree, disagree = cross_groups[0], cross_groups[1]
        if agree[0] < 0:
            agree, disagree = disagree, agree
        lines.append(
            f"fact: P(xy={num(agree[0])})=P(x=y)={num(sum(agree[1], Fraction(0)))}, "
            f"P(xy={num(disagree[0])})=P(x≠y)={num(sum(disagree[1], Fraction(0)))}"
        )
    else:
        cross_fact = _group_facts("xy", cross_groups)
        if cross_fact:
            lines.append(f"fact: {cross_fact}")

    sigma = [[Fraction(0)] * 2 for _ in range(2)]
    for axis in range(2):
        for other in range(axis, 2):
            if axis == other == 1 and swap_symmetric:
                sigma[1][1] = sigma[0][0]
                lines.append(f"eval: σ₂₂=σ₁₁={num(sigma[0][0])}")
                continue
            if axis != other and comonotone:
                sigma[0][1] = sigma[1][0] = sigma[0][0]
                lines.append(f"eval: σ₁₂=E[xy]{MINUS}E[x]E[y]=E[x²]{MINUS}E[x]²=σ₁₁={num(sigma[0][0])}")
                continue
            label = f"σ{_sub(axis + 1)}{_sub(other + 1)}"
            correction = means[axis] * means[other]
            if axis == other:
                squares = {v * v for v, _, _ in axis_groups[axis]}
                if len(squares) == 1:
                    # x² is one value on the whole support, so E[x²] is it.
                    value = next(iter(squares))
                    root = next(abs(v) for v, _, _ in axis_groups[axis])
                    sigma[axis][axis] = value - correction
                    lines.append(
                        f"eval: {label}=E[x²]{MINUS}E[x]²={_sq(root)}{MINUS}{_sq(means[axis])}="
                        + eq_chain(f"{num(value)}{MINUS}{num(correction)}", num(value - correction))
                    )
                    continue
                groups = [(v * v, pl, f"{_par(v)}{_sup(2)}") for v, pl, _ in axis_groups[axis]]
                corr_text = f"{MINUS}{_sq(means[axis])}"
            else:
                groups = cross_groups
                corr_text = f"{MINUS}{_pf(means[axis])}·{_pf(means[other])}"
            pairs = [(v, sum(pl, Fraction(0))) for v, pl, _ in groups]
            factor_terms = "+".join(f"{f}·{_par(p)}" for (_, _, f), (_, p) in zip(groups, pairs))
            if axis != other and len(groups) < len(support):
                # The fact line named the grouped products, so the term list
                # starts from those values rather than the per-atom factors.
                factor_terms = "+".join(f"{_par(v)}·{_par(p)}" for v, p in pairs)
            if correction == 0:
                # The mean correction is the `0` the E line established; it is
                # written once on the term list and dropped in the next link.
                corr_text = f"{MINUS}0"
                links = weighted_sum_links(pairs)
            else:
                links = weighted_sum_links(pairs + [(-means[axis], means[other])])
            moment = sum((v * p for v, p in pairs), Fraction(0))
            sigma[axis][other] = sigma[other][axis] = moment - correction
            lines.append(f"eval: {label}=" + eq_chain(factor_terms + corr_text, *links[1:]))
    prod = sigma[0][0] * sigma[1][1]
    square = sigma[0][1] * sigma[0][1]
    det = prod - square
    lines.append("eval: \\detΣ=" + _difference_chain(
        f"{_pf(sigma[0][0])}·{_pf(sigma[1][1])}{MINUS}{_sq(sigma[0][1])}", prod, square))
    lines.append(
        f"gate: {num(sigma[0][0])}≥0, {num(sigma[1][1])}≥0, {num(det)}≥0"
        if sigma[0][0] >= 0 and sigma[1][1] >= 0 and det >= 0
        else f"wit: \\detΣ={num(det)}<0"
    )
    return tuple(lines)


def _pf(value: Fraction) -> str:
    """A factor: fractions and negatives parenthesised, ``(15/2)·(15/2)``."""
    text = num(value)
    return f"({text})" if ("/" in text or text.startswith(MINUS)) else text


def _difference_chain(lead: str, a: Fraction, b: Fraction) -> str:
    """``lead=a−b=…``: the two evaluated terms, then the difference one
    operation at a time (``16−16/9=144/9−16/9=128/9``); ``1−0=1`` when the
    subtrahend is zero."""
    if b == 0:
        return eq_chain(lead, f"{num(a)}{MINUS}0", num(a))
    return sum_chain([a, -b], lead)


def _sq(value: Fraction) -> str:
    """``(4/3)²`` / ``4²`` / ``(−2)²``: parenthesised when a bare superscript
    would bind to the numerator only."""
    text = num(value)
    return f"({text}){_sup(2)}" if ("/" in text or text.startswith(MINUS)) else f"{text}{_sup(2)}"


def _halved(inner: str) -> str:
    return f"({inner})/2" if any(ch in inner for ch in f"+{MINUS}/") else f"{inner}/2"


def _root_links(trace: Fraction, root: Fraction, sign: int) -> list[str]:
    """``(8+8/3)/2=(24/3+8/3)/2=(32/3)/2=16/3``: one root of the
    characteristic polynomial, one operation per link."""
    links = sum_links([trace, sign * root])
    if sign > 0:
        links[0] = f"{num(trace)}+{num(root)}"
    else:
        links[0] = f"{num(trace)}{MINUS}{num(root)}"
    if lcd_sum([trace, sign * root]) is None:
        links = [links[0], *links[2:]]
    return [_halved(link) for link in links[:-1]] + [num((trace + sign * root) / 2)]


@renders("eig_2x2_rational", goal="λ(M)")
def _eig_2x2_rational(c: dict) -> tuple[str, ...]:
    """Rational 2x2 spectrum from trace and determinant (builder 83.1/83.8).

    λ² − (tr)λ + det = 0 with D = tr² − 4det a perfect square; √D is taken as
    |λ₁−λ₂| from the payload eigenvalues, so the two roots printed are exactly
    the certified pair and cannot drift from the answer.

    Both callers of this op (83.1, 83.8) always pass the SAME matrix `m` that
    the immediately-preceding ``cov_matrix_psd`` check just derived and named
    Σ (its diagonal σ₁₁/σ₂₂, its determinant \\detΣ). trM and detM are
    therefore not a second independent computation -- they are that σ-matrix
    read under a new name for the characteristic polynomial -- so this
    references those already-derived values instead of re-expanding
    m₀₀·m₁₁−m₀₁·m₁₀ a second time.

    2026-09-05: the discriminant and the roots are chains. ``D=8²−4·128/9``
    goes to ``64−512/9``, then over the common denominator, then the
    difference; ``λ`` runs both roots side by side, one operation per link,
    so the last link IS the answer pair in the payload's order:
    ``λ=(8+8/3)/2,(8−8/3)/2=(24/3+8/3)/2,(24/3−8/3)/2=(32/3)/2,(16/3)/2=16/3,8/3``.
    The fused ``λ=(8±8/3)/2=16/3,8/3`` was the exact link the live run failed
    (it emitted ``8/3,32/3``: the conversion and the sum, minus the halving).
    """
    m = [[_rat(entry) for entry in row] for row in c.get("m") or []]
    eigs = [_rat(e) for e in c.get("eigs") or []]
    if len(m) != 2 or len(eigs) != 2:
        return ()
    trace = m[0][0] + m[1][1]
    det = m[0][0] * m[1][1] - m[0][1] * m[1][0]
    disc = trace * trace - 4 * det
    root = abs(eigs[0] - eigs[1])
    first_sign = 1 if eigs[0] * 2 == trace + root else -1
    chains = [_root_links(trace, root, first_sign), _root_links(trace, root, -first_sign)]
    width = max(len(chain) for chain in chains)
    for chain in chains:
        chain.extend([chain[-1]] * (width - len(chain)))
    paired = [",".join(pair) for pair in zip(*chains)]
    return (
        f"eval: \\operatorname{{tr}}M={sum_chain([m[0][0], m[1][1]], 'σ₁₁+σ₂₂')}, "
        f"\\det M={num(det)}",
        f"rw: λ²{MINUS}{_pf(trace)}λ+{_pf(det)}=0",
        "eval: D="
        + _difference_chain(f"{_sq(trace)}{MINUS}4·{_pf(det)}", trace * trace, 4 * det)
        + f", √D={num(root)}",
        "eval: λ=" + eq_chain(*paired),
    )


def _cramer_chain(lead: str, p: Fraction, q: Fraction, det: Fraction, beta: Fraction) -> str:
    """``(13·(−3)−(−5)·16)/14=(−39+80)/14=41/14``: one Cramer coordinate.

    The two products, the signed difference, the unreduced quotient, then the
    reduced value; ``eq_chain`` drops the last link when nothing reduces, so
    ``41/14=41/14`` (the restated link the live run was shown on 83.2) cannot
    be emitted.
    """
    diff = f"{num(p)}{MINUS}0" if q == 0 else signed_sum([p, -q])
    numerator = p - q
    quotient = (
        over(numerator.numerator, det.numerator)
        if numerator.denominator == 1 and det.denominator == 1
        else f"({num(numerator)})/{_pf(det)}"
    )
    return eq_chain(f"({lead})/{_par(det)}", f"({diff})/{_par(det)}", quotient, num(beta))


def _column_sums(design: list[list[Fraction]], y: list[Fraction]) -> dict[str, tuple[str, Fraction]]:
    """Every sufficient statistic of an n x 2 design as a one-op-per-link
    chain: the substituted terms, the evaluated terms, the total.

    Keys are the generic names; ``_normal_equations_2x2`` renames them when
    the first column is the intercept."""
    col = [[row[j] for row in design] for j in range(2)]

    def products(a, b, lead_parts):
        terms = [u * v for u, v in zip(a, b)]
        return sum_chain(terms, "+".join(lead_parts)), sum(terms, Fraction(0))

    return {
        "a1a1": products(col[0], col[0], [_sq(v) for v in col[0]]),
        "a1a2": products(col[0], col[1], [f"{_par(u)}·{_par(v)}" for u, v in zip(col[0], col[1])]),
        "a2a2": products(col[1], col[1], [_sq(v) for v in col[1]]),
        "a1y": products(col[0], y, [f"{_par(u)}·{_par(v)}" for u, v in zip(col[0], y)]),
        "a2y": products(col[1], y, [f"{_par(u)}·{_par(v)}" for u, v in zip(col[1], y)]),
    }


@renders("normal_equations_2x2", goal="β")
def _normal_equations_2x2(c: dict) -> tuple[str, ...]:
    """Exact least squares: sufficient sums, the normal equations, Cramer.

    Builder 83.2 (3-row design plus a rank-deficient reject lane) and 83.7
    (4-row grid). β is taken from the payload's ``solution``, so the trace pins
    the same value as ``answer``; the Cramer numerators are recomputed and must
    agree with it.

    2026-09-05: every ``=`` is one operation. The live d512 run sat on 83.2 at
    a 0.2-0.6 holdout for 7k steps; three of four logged misses were
    ``Σa₂y`` (three products and their sum, written as a bare total) and the
    fourth was ``(3·12−(−1)·3)`` fused with its double negative into ``45``.
    Same defect as 77.6, 80.7 and 83.1. Each sufficient statistic now gets its
    own chain (``Σty=(−2)·(−2)+0·3+(−3)·(−4)=4+0+12=16``), the determinant and
    both Cramer coordinates show their products before the difference, and the
    statistics are named after the question's ``t``/``y`` when the first
    column is the intercept (``n``, ``Σt``, ``Σt²``, ``Σy``, ``Σty``) so the
    trace's names are the question's names. ``y_sum_given`` (83.7 states
    ``T=Σy`` in its question) cites ``T`` instead of re-adding y; the
    stage's ``sum`` op then verifies it.
    """
    design = [[_rat(entry) for entry in row] for row in c.get("A") or []]
    y = [_rat(value) for value in c.get("y") or []]
    if not design or len(design) != len(y):
        return ()
    sums = _column_sums(design, y)
    ata = [[sums["a1a1"][1], sums["a1a2"][1]], [sums["a1a2"][1], sums["a2a2"][1]]]
    aty = [sums["a1y"][1], sums["a2y"][1]]
    intercept = all(row[0] == 1 for row in design)
    if intercept:
        y_sum = f"T={num(aty[0])}" if c.get("y_sum_given") else sum_chain(y)
        lines = [
            f"eval: n={num(ata[0][0])}, Σt={sum_chain([row[1] for row in design])}",
            f"eval: Σt²={sums['a2a2'][0]}",
            f"eval: Σy={y_sum}",
            f"eval: Σty={sums['a2y'][0]}",
        ]
    else:
        lines = [
            f"eval: Σa₁²={sums['a1a1'][0]}",
            f"eval: Σa₁a₂={sums['a1a2'][0]}",
            f"eval: Σa₂²={sums['a2a2'][0]}",
            f"eval: Σa₁y={sums['a1y'][0]}",
            f"eval: Σa₂y={sums['a2y'][0]}",
        ]
    lines += [
        f"rw: {_par(ata[0][0])}β₀+{_par(ata[0][1])}β₁={num(aty[0])}",
        f"rw: {_par(ata[1][0])}β₀+{_par(ata[1][1])}β₁={num(aty[1])}",
    ]
    det = ata[0][0] * ata[1][1] - ata[0][1] * ata[1][0]
    lines.append(
        "eval: \\det="
        + _difference_chain(
            f"{_par(ata[0][0])}·{_par(ata[1][1])}{MINUS}{_par(ata[0][1])}·{_par(ata[1][0])}",
            ata[0][0] * ata[1][1], ata[0][1] * ata[1][0],
        )
    )
    solution_raw = c.get("solution")
    if det == 0 or not isinstance(solution_raw, list) or len(solution_raw) != 2:
        lines.append("gate: \\det=0⇒∄!β")
        return tuple(lines)
    beta = [_rat(part) for part in solution_raw]
    lines.append("eval: β₀=" + _cramer_chain(
        f"{_par(ata[1][1])}·{_par(aty[0])}{MINUS}{_par(ata[0][1])}·{_par(aty[1])}",
        ata[1][1] * aty[0], ata[0][1] * aty[1], det, beta[0],
    ))
    lines.append("eval: β₁=" + _cramer_chain(
        f"{_par(ata[0][0])}·{_par(aty[1])}{MINUS}{_par(ata[1][0])}·{_par(aty[0])}",
        ata[0][0] * aty[1], ata[1][0] * aty[0], det, beta[1],
    ))
    return tuple(lines)


@renders("rayleigh_max", goal="max xᵀΣx")
def _rayleigh_max(c: dict) -> tuple[str, ...]:
    """max over ‖x‖=1 of xᵀΣx is the largest eigenvalue (builder 83.8).

    ``\\operatorname{spec}`` (spectrum, the eigenvalue set) is the same
    ``\\gcd``/``\\operatorname{lcm}``-style LaTeX-not-bare-English wrapping
    the symbol-usage contract requires for named operators; it also renders
    several tokens shorter than spelling out ``\\max_{‖x‖=1}xᵀΣx``.
    """
    eigs = [_rat(e) for e in c.get("eigs") or []]
    if not eigs:
        return ()
    return (
        f"fact: \\max\\operatorname{{spec}}(Σ)=\\max{_rset(eigs)}={num(max(eigs))}",
    )


@renders("mod", goal=r"a \bmod m")
def _mod(c: dict) -> tuple[str, ...]:
    """Division with remainder, then the congruence it certifies.

    Builder 83.3 (CRT residue system: v mod m₁, v mod m₂, v mod m₁m₂) and 84.7
    (parity-square lemma). Two lines so the quotient is visible: the residue is
    read off a shown division, never asserted.
    """
    modulus = int(c.get("modulus"))
    if modulus <= 0:
        return ()
    value = int(c.get("value"))
    residue = int(c.get("equals"))
    quotient = (value - residue) // modulus
    return (
        f"eval: {num(value)}={_par(quotient)}·{num(modulus)}+{num(residue)}",
        f"eval: {num(value)}≡{num(residue)} (\\bmod {num(modulus)})",
    )


@renders("bounded_square_min", goal="min_(x∈[lo,hi]) x²")
def _bounded_square_min(c: dict) -> tuple[str, ...]:
    """min x² over the integers of [lo,hi]: the minimiser is the |x| nearest 0."""
    lo, hi = int(c.get("lo")), int(c.get("hi"))
    if lo > hi:
        return ()
    minimum = int(c.get("minimum"))
    span = f"[{num(lo)},{num(hi)}]∩ℤ"
    if lo <= 0 <= hi:
        return (f"eval: 0∈{span}⇒\\min x²=0²={num(minimum)}",)
    if lo > 0:
        return (
            f"fact: 0<{num(lo)}≤x⇒{num(lo)}²≤x²",
            f"eval: \\min_{{{span}}}x²={num(lo)}²={num(minimum)}",
        )
    return (
        f"fact: x≤{num(hi)}<0⇒{_par(hi)}²≤x²",
        f"eval: \\min_{{{span}}}x²={_par(hi)}²={num(minimum)}",
    )


@renders("compare_ge", goal="sgn(L−R)")
def _compare_ge(c: dict) -> tuple[str, ...]:
    """left ≥ right as the sign of their difference (builder 83.4 endpoints)."""
    left, right = _rat(c.get("left")), _rat(c.get("right"))
    return (f"gate: {_par(left)}{MINUS}{_par(right)}={num(left - right)}≥0",)


@renders("burnside", goal="|X/G|")
def _burnside(c: dict) -> tuple[str, ...]:
    """|X/G| = (1/|G|)·Σ_g |Fix(g)|, per-element counts then the average (83.5)."""
    fixed = [int(v) for v in c.get("fixed_counts") or []]
    order = int(c.get("group_order") or 0)
    if not fixed or order <= 0 or sum(fixed) % order:
        return ()
    total = sum(fixed)
    return (
        "eval: |X/G|=(" + "+".join(num(v) for v in fixed) + f")÷{num(order)}"
        f"={num(total)}÷{num(order)}={num(total // order)}",
    )


@renders("sum", goal="Σv_i")
def _sum(c: dict) -> tuple[str, ...]:
    """Σ of a payload vector, written out (builders 83.5, 83.7, 84.1, 84.9, 84.10)."""
    values = [int(v) for v in c.get("values") or []]
    if not values:
        return ()
    return ("eval: Σ=" + "+".join(_par(v) for v in values) + f"={num(sum(values))}",)


@renders("square", goal="n²")
def _square(c: dict) -> tuple[str, ...]:
    """n² as an explicit product (builder 84.7 parity-square lemma)."""
    value = int(c.get("value"))
    return (f"eval: {_par(value)}²={_par(value)}·{_par(value)}={num(value * value)}",)


@renders("circle_membership", goal="|p−c|²=r²?")
def _circle_membership(c: dict) -> tuple[str, ...]:
    """|p−c|² against r², exactly (builder 83.6: z and iz on the same circle)."""
    center = [int(part) for part in c.get("center") or (0, 0)]
    point = [int(part) for part in c.get("point") or (0, 0)]
    radius2 = int(c.get("radius2"))
    dx, dy = point[0] - center[0], point[1] - center[1]
    total = dx * dx + dy * dy
    return (
        f"eval: {_par(dx)}²+{_par(dy)}²={num(dx * dx)}+{num(dy * dy)}={num(total)}"
        f"{'=' if total == radius2 else '≠'}r²={num(radius2)}",
    )


@renders("dot_zero", goal="u·v=0?")
def _dot_zero(c: dict) -> tuple[str, ...]:
    """u·v, then the orthogonality verdict it forces (builder 83.6)."""
    u = [int(part) for part in c.get("u") or (0, 0)]
    v = [int(part) for part in c.get("v") or (0, 0)]
    total = sum(a * b for a, b in zip(u, v))
    body = "+".join(f"{_par(a)}·{_par(b)}" for a, b in zip(u, v))
    return (f"eval: u·v={body}={num(total)}⇒u{'⊥' if total == 0 else '∦'}v",)


# ---------------------------------------------------------------------------
# Stage 84 -- broad proof capstone
# ---------------------------------------------------------------------------


# An unmapped precondition is SKIPPED by `_hypothesis_ledger_bind` below, so a
# ledger row whose hypothesis is missing here renders a trace that is one line
# short of the set it certifies -- the silent-unlearnability failure mode the
# renderer-coverage gates exist for. `tests/certification/
# test_hypothesis_ledger_tables.py` fails if any name in the builder's
# `_LEDGERS`/`_LEDGER_EVIDENCE` is absent from these three tables.
_HYPOTHESIS = {
    "continuous_on_ab": "f∈C⁰[a,b]",
    "differentiable_on_ab": "∀x∈(a,b): ∃f′(x)",
    "equal_endpoints": "f(a)=f(b)",
    "sign_change": "f(a)<0<f(b)",
    "zero_derivative": "∀x∈(a,b): f′(x)=0",
    "positive_derivative": "∀x∈(a,b): f′(x)>0",
    "strictly_monotone": "∀x<y∈[a,b]: f(x)<f(y)",
    "self_map": "f([a,b])⊆[a,b]",
    "finite_group": "|G|<∞",
    "action_total": "∀g,x: g·x∈X",
}

_EVIDENCE = {
    "polynomial on [a,b]": "f∈ℝ[x]",
    "polynomial on (a,b)": "f∈ℝ[x]",
    "f(a)=f(b)": "f(a)=f(b)",
    "f(a)<0<f(b)": "f(a)<0<f(b)",
    "f'=0 on (a,b)": "f′≡0",
    "f'>0 on (a,b)": "f′>0",
    "f([a,b]) subset [a,b]": "f([a,b])⊆[a,b]",
}

_CONCLUSION = {
    frozenset({"continuous_on_ab", "differentiable_on_ab", "equal_endpoints"}):
        "∃c∈(a,b): f′(c)=0",
    frozenset({"continuous_on_ab", "differentiable_on_ab"}):
        f"∃c: f′(c)=(f(b){MINUS}f(a))/(b{MINUS}a)",
    frozenset({"continuous_on_ab", "sign_change"}):
        "∃c∈(a,b): f(c)=0",
    frozenset({"continuous_on_ab", "differentiable_on_ab", "zero_derivative"}):
        "∀x∈[a,b]: f(x)=f(a)",
    frozenset({"continuous_on_ab", "differentiable_on_ab", "positive_derivative"}):
        "∀x<y∈[a,b]: f(x)<f(y)",
    frozenset({"continuous_on_ab", "self_map"}):
        "∃c∈[a,b]: f(c)=c",
    frozenset({"continuous_on_ab", "strictly_monotone"}):
        "∃f⁻¹∈C⁰(f([a,b]))",
    frozenset({"continuous_on_ab"}):
        "∃c,d∈[a,b]: ∀x: f(c)≤f(x)≤f(d)",
    # Darboux: f′ has the intermediate value property on (a,b) WITHOUT f′ being
    # continuous. Stated as the image containing every closed interval between
    # two of its values, which is that property with no quantifier prose.
    frozenset({"differentiable_on_ab"}):
        "∀u,v∈(a,b): [f′(u),f′(v)]⊆f′((a,b))",
    frozenset({"finite_group", "action_total"}):
        "|G|=|G·x|·|G_x|",
}


def _evidence(raw: str) -> str:
    """Symbolic form of a ledger evidence string; ⊤ when it has no notation."""
    if raw in _EVIDENCE:
        return _EVIDENCE[raw]
    if raw.startswith("Z_") and raw[2:].isdigit():
        return f"ℤ/{raw[2:]}ℤ"
    prefix = "translation mod "
    if raw.startswith(prefix) and raw[len(prefix):].isdigit():
        return f"x↦x+1 (\\bmod {raw[len(prefix):]})"
    return "⊤"


@renders("hypothesis_ledger_bind", goal="H ⊨ C?")
def _hypothesis_ledger_bind(c: dict) -> tuple[str, ...]:
    """Theorem preconditions bound to evidence, then the conclusion they unlock.

    Builder 84.2 (Rolle / MVT / IVT ledgers) and 84.9 (orbit-stabilizer). The
    theorem NAME is not in the payload -- it is recovered from the precondition
    set, which is exactly the skill the stage teaches: hypothesis set ↦
    conclusion. Preconditions and evidence render symbolically; an unrecognised
    binding degrades to ⊤ rather than leaking prose.
    """
    preconditions = [str(item) for item in c.get("preconditions") or []]
    if not preconditions:
        return ()
    bindings = {
        str(pair[0]): str(pair[1])
        for pair in c.get("bindings") or []
        if isinstance(pair, list) and len(pair) == 2
    }
    lines: list[str] = []
    unbound = False
    for index, name in enumerate(preconditions, start=1):
        symbol = _HYPOTHESIS.get(name)
        if symbol is None:
            continue  # unmapped precondition: stay symbolic rather than leak prose
        if name in bindings:
            evidence = _evidence(bindings[name])
            # Self-evidencing hypotheses (sign_change binds to its own statement)
            # would otherwise print "X←X".
            lines.append(
                f"wit: H{_sub(index)}: {symbol}"
                + ("" if evidence == symbol else f"←{evidence}")
            )
        else:
            lines.append(f"gap: H{_sub(index)}: {symbol}")
            unbound = True
    if not lines:
        return ()
    conclusion = _CONCLUSION.get(frozenset(preconditions))
    if conclusion is None:
        lines.append("gate: ⋀ᵢHᵢ=" + ("0" if unbound else "1"))
    else:
        lines.append(f"gate: {'⊬' if unbound else '⊢'}{conclusion}")
    return tuple(lines)


_INDUCTION = {
    # family -> (Σ notation, closed form, next term t_{n+1}, inductive step).
    # Verified line by line against
    # certification.oracles._ops_synthesis._induction_families.
    "sum_odd_square": (
        "Σ_{k=1}^{n}(2k" + MINUS + "1)",
        "n²",
        f"(2(n+1){MINUS}1)",
        "n²+2n+1=(n+1)²",
    ),
    "sum_first_n": (
        "Σ_{k=1}^{n}k",
        "n(n+1)/2",
        "(n+1)",
        "(n(n+1)+2(n+1))/2=(n+1)(n+2)/2",
    ),
    "sum_squares": (
        "Σ_{k=1}^{n}k²",
        "n(n+1)(2n+1)/6",
        "(n+1)²",
        "(n(n+1)(2n+1)+6(n+1)²)/6=(n+1)(n+2)(2n+3)/6",
    ),
    "geometric_sum": (
        "Σ_{k=0}^{n}r^k",
        f"(r^{{n+1}}{MINUS}1)/(r{MINUS}1)",
        "r^{n+1}",
        f"(r^{{n+1}}{MINUS}1+r^{{n+2}}{MINUS}r^{{n+1}})/(r{MINUS}1)"
        f"=(r^{{n+2}}{MINUS}1)/(r{MINUS}1)",
    ),
}


def _induction_value(family: str, n: int, ratio: Fraction | None) -> Fraction:
    if family == "sum_odd_square":
        return Fraction(n * n)
    if family == "sum_first_n":
        return Fraction(n * (n + 1), 2)
    if family == "sum_squares":
        return Fraction(n * (n + 1) * (2 * n + 1), 6)
    if family == "geometric_sum" and ratio is not None and ratio != 1:
        return (ratio ** (n + 1) - 1) / (ratio - 1)
    raise ValueError(family)


def _induction_instance(family: str, n: int, ratio: Fraction | None) -> str:
    """The closed form evaluated at n, with its arithmetic shown."""
    value = _induction_value(family, n, ratio)
    if family == "sum_odd_square":
        return f"eval: C({num(n)})={num(n)}²={num(value)}"
    if family == "sum_first_n":
        return f"eval: C({num(n)})={num(n)}·{num(n + 1)}/2={num(value)}"
    if family == "sum_squares":
        return f"eval: C({num(n)})={num(n)}·{num(n + 1)}·{num(2 * n + 1)}/6={num(value)}"
    assert ratio is not None
    power = ratio ** (n + 1)
    return (
        f"eval: C({num(n)})=({num(power)}{MINUS}1)/{_par(ratio - 1)}={num(value)}"
    )


@renders("induction_certificate", goal="∀n≥n₀: P(n)")
def _induction_certificate(c: dict) -> tuple[str, ...]:
    """Base case, inductive step, and the payload's replayed instances (84.4).

    The closed forms mirror ``_ops_synthesis._induction_families`` exactly, so a
    drift here would surface as an oracle refutation rather than a silent lie.
    """
    family = str(c.get("statement_family"))
    if family not in _INDUCTION:
        return ()
    sigma, closed, term, step = _INDUCTION[family]
    ratio = _rat(c.get("r")) if "r" in c else None
    if family == "geometric_sum" and (ratio is None or ratio == 1):
        return ()
    base_n = int(c.get("base_n"))
    base_value = _induction_value(family, base_n, ratio)
    lines = [f"fact: S(n)≔{sigma}, C(n)≔{closed}"]
    if ratio is not None:
        lines.append(f"fact: r={num(ratio)}")
    lines.append(f"eval: S({num(base_n)})={num(base_value)}=C({num(base_n)})")
    lines.append(f"rw: S(n+1)=C(n)+{term}={step}=C(n+1)")
    for instance in c.get("instances") or []:
        if isinstance(instance, list) and len(instance) == 2:
            lines.append(_induction_instance(family, int(instance[0]), ratio))
    return tuple(lines)


_RESIDUE_POWER = {"square": 2, "cube": 3, "fourth_power": 4}


@renders("exhaustive_residue_cases", goal=r"∀n: P(n \bmod m)")
def _exhaustive_residue_cases(c: dict) -> tuple[str, ...]:
    """Every residue class replayed: a complete proof of the modular statement.

    Builder 84.5. Each line carries its own division certificate
    (``r^p=v=q·m+s``) so no reduction is a magic jump, then the image set gates
    the target.
    """
    modulus = int(c.get("modulus"))
    power = _RESIDUE_POWER.get(str(c.get("expr")))
    if modulus <= 0 or power is None:
        return ()
    target = int(c.get("target"))
    lines: list[str] = []
    image: list[int] = []
    for r in range(modulus):
        raised = r ** power
        residue = raised % modulus
        # Below the modulus the reduction is vacuous, so the division identity
        # would be pure padding: r^p IS the residue.
        lines.append(
            f"eval: {num(r)}{_sup(power)}={num(raised)}"
            if raised < modulus
            else f"eval: {num(r)}{_sup(power)}={num(raised)}={num(raised // modulus)}·"
            f"{num(modulus)}+{num(residue)}"
        )
        if residue not in image:
            image.append(residue)
    ordered = sorted(image)
    if target in ordered:
        hit = next(r for r in range(modulus) if (r ** power) % modulus == target)
        lines.append(
            f"wit: {num(hit)}{_sup(power)}≡{num(target)} (\\bmod {num(modulus)})"
        )
    else:
        lines.append(f"gate: {num(target)}∉{_rset(ordered)}")
    return tuple(lines)


@renders("ext_euclid_witness", goal=r"\gcd, (u,v)")
def _ext_euclid_witness(c: dict) -> tuple[str, ...]:
    """Euclid's algorithm to gcd=1, then the payload's Bezout pair verified (84.6).

    The division chain is recomputed here; the Bezout coefficients are the
    payload's (many pairs certify the same inverse), so the identity shown is
    the one the oracle recomputes.
    """
    a = int(c.get("a"))
    m = int(c.get("m"))
    if a <= 0 or m <= 1:
        return ()
    inverse = int(c.get("inverse"))
    s = int(c.get("bezout_s"))
    t = int(c.get("bezout_t"))
    lines = []
    big, small = m, a
    while small:
        quotient, remainder = divmod(big, small)
        lines.append(f"eval: {num(big)}={num(quotient)}·{num(small)}+{num(remainder)}")
        big, small = small, remainder
    # The last nonzero remainder IS the gcd; the Bezout identity below evaluates
    # to it, so a separate \gcd line would only restate the chain.
    lines.append(
        f"eval: {_par(s)}·{num(a)}+{_par(t)}·{num(m)}={num(s * a)}+{_par(t * m)}"
        f"={num(s * a + t * m)}"
    )
    lines.append(f"gate: {num(a)}·{num(inverse)}≡1 (\\bmod {num(m)})")
    return tuple(lines)


def _sequence(value):
    """Comparable component sequence for a handoff/equality payload."""
    if isinstance(value, str):
        return list(value)
    if isinstance(value, list):
        return value
    return [value]


def _delta(left, right, lhs: str, rhs: str) -> tuple[str, ...]:
    """Componentwise difference of two artifacts: the mismatch, or its absence."""
    a, b = _sequence(left), _sequence(right)
    if len(a) != len(b):
        return (f"gate: |{lhs}|={num(len(a))}≠{num(len(b))}=|{rhs}|",)
    differing = [index for index, (x, y) in enumerate(zip(a, b)) if x != y]
    if not differing:
        return (f"gate: |{lhs}|=|{rhs}|={num(len(a))}, Δ({lhs},{rhs})=∅",)
    first = differing[0]
    return (
        f"wit: {lhs}[{num(first)}]={_lbl(a[first])}≠{_lbl(b[first])}={rhs}[{num(first)}]",
        f"gate: |Δ({lhs},{rhs})|={num(len(differing))}≠0",
    )


@renders("handoff_eq", goal="L_k ↦ L_(k+1)?")
def _handoff_eq(c: dict) -> tuple[str, ...]:
    """Leaf handoff: locate the first differing component, or show there is none.

    Builders 82.8 / 83.8 (identity handoff of a table or matrix -- a structural
    no-op by construction) and 84.8 (manifest digest vs consumer digest, whose
    stale lane really does differ).
    """
    return _delta(c.get("source"), c.get("target"), "σ", "τ")


# Deliberately the SAME goal string as ``handoff_eq`` above, so render_goal's
# dedup collapses them. 84.8 emits [handoff_eq] on a stale artifact and
# [handoff_eq, eq] on an accepted one, so distinct goals made the goal LINE
# announce the verdict before any work: `…? ∧ A=B?` meant accepted, `…?` alone
# meant stale. Both ops ask one question -- did the artifact survive the
# handoff unchanged -- and asking it once is the honest statement of it.
@renders("eq", goal="L_k ↦ L_(k+1)?")
def _eq(c: dict) -> tuple[str, ...]:
    """Componentwise equality of two recorded artifacts (builder 84.8)."""
    return _delta(c.get("left"), c.get("right"), "L", "R")


@renders("tree_edges", goal="|E|, Σdeg")
def _tree_edges(c: dict) -> tuple[str, ...]:
    """|E| = |V|−1, and the handshake total the degree sum must match (84.10)."""
    vertices = int(c.get("vertices"))
    edges = int(c.get("edges"))
    return (
        f"gate: |E|={num(edges)}={num(vertices)}{MINUS}1=n{MINUS}1",
        f"eval: 2|E|=2·{num(edges)}={num(2 * edges)}",
    )
