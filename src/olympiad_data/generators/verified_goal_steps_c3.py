"""Derivation renderers for verified-goal breadth cluster c3: stages 78-80 (information theory & statistical learning, dimensional analysis, measure theory & probability).

See ``verified_goal_steps.py`` for the renderer contract. In short: pure
mathematical notation (UTF-8 or LaTeX, no English), exactly one transformation
per line, exact arithmetic via ``fractions.Fraction``, and derive rather than
restate. The corresponding data builders live in
``verified_goal_breadth_c3.py`` -- read the builder for an op before writing
its renderer, so the emitted lines reproduce the mathematics it actually did.

Design notes specific to this cluster
-------------------------------------
* **Every rational is read from the payload, never re-derived from the
  question surface.** The builder and the certification oracle
  (``certification/oracles/_ops_information.py``) agree by construction; a
  renderer that recomputed independently could drift from the certified
  answer. Where a value is *not* in the payload (marginal products, per-term
  products of a weighted sum, common denominators for a comparison) it is
  computed here with ``Fraction`` only -- exactly, never float.
* **log2 only ever appears on dyadic rationals**, where it is an integer. The
  builder guarantees this (stage 78 draws probabilities from a dyadic pool and
  splits non-dyadic MI cells into a symbolic bucket), and
  :func:`_log2_exact` returns ``None`` rather than guessing for anything else.
* **Weighted sums show the products on one line and the sum on the next**, per
  the curriculum rule; a fused ``Σp·x=...`` line is a magic jump. Multiple
  independent products share one line -- that is one *kind* of transformation
  applied elementwise, not several chained ones.
* **Token budget is load-bearing.** Training runs at ``seq_len=512`` and
  ``datasets/synthetic.py`` right-truncates, so a trace that overruns loses its
  ``<|A|>`` region entirely; ``core/formatter.py`` also hard-fails above 40
  steps. The fixed ceremony plus the spun question already costs 222-338
  tokens on these stages, so a renderer here has roughly 150 tokens (60 on the
  four-check assembly substages) to work with. That is why related quantities
  are grouped onto one line rather than given a line each -- never by dropping
  a transformation.
* ``_fr`` is deliberately strict about a zero denominator: every rational in a
  c3 payload is emitted through the builder's ``_p()`` (denominator > 0) and is
  re-validated by the oracle's ``rat()``, so a zero there is a real upstream
  bug that must surface rather than be papered over. What *is* guarded is every
  division this module performs itself (normalising by a total mass, forming a
  likelihood ratio, inverting a balance coefficient) -- those are the
  degenerate lanes that actually occur.
"""
from __future__ import annotations

from fractions import Fraction
from math import gcd

from olympiad_data.generators.trace_notation import eq_chain, product_chain, sum_chain
from olympiad_data.generators.verified_goal_steps import MINUS, num, renders, signed

__all__: list[str] = []

# Superscript digits for polynomial powers (degree <= 3 in this cluster: a
# degree-2 density family has a degree-3 antiderivative).
_SUP = {0: "", 1: "", 2: "²", 3: "³", 4: "⁴"}

_EMPTY: tuple[str, ...] = ()


# ---------------------------------------------------------------------------
# Payload readers and formatting primitives
# ---------------------------------------------------------------------------


def _fr(value) -> Fraction:
    """Read a payload rational: ``[num, den]``, a bare int, or a Fraction."""
    if isinstance(value, Fraction):
        return value
    if isinstance(value, (list, tuple)):
        return Fraction(int(value[0]), int(value[1]))
    return Fraction(int(value))


def _frs(values) -> list[Fraction]:
    return [_fr(v) for v in (values or ())]


def _ints(values) -> list[int]:
    return [int(v) for v in (values or ())]


def _paren(value) -> str:
    """Parenthesise anything that is not a bare nonnegative integer."""
    rendered = num(value)
    if rendered.startswith(MINUS) or "/" in rendered:
        return f"({rendered})"
    return rendered


def _sum_expr(values) -> str:
    """``a+b−c`` from exact values (one canonical minus glyph)."""
    values = list(values)
    if not values:
        return "0"
    out = num(values[0])
    for value in values[1:]:
        out += signed(value)
    return out


def _sum_of(label: str, values) -> str:
    values = list(values)
    total = sum(values, Fraction(0))
    return f"{label}=" + eq_chain(_sum_expr(values), num(total))


def _prod_expr(pairs, unreduced: bool = False) -> str:
    """``x·y=z; ...`` -- the products line of a weighted sum.

    With ``unreduced`` each product shows its raw numerator and denominator
    products before the reduced value (``(5/16)·10=50/16=25/8``), so the
    reduction is its own ``=``. Only 80.7 opts in (2026-09-04); the other
    callers are behind the training frontier and stay as consumed.
    """
    return "; ".join(
        f"{_paren(a)}·{_paren(b)}=" + (product_chain(a, b) if unreduced else num(a * b))
        for a, b in pairs
    )


def _vec(values) -> str:
    return "(" + ",".join(num(v) for v in values) + ")"


def _axis_expr(vectors: list[list[int]]) -> str:
    """``(1+0,0+2,0+0,0+0)`` -- the componentwise sum, unevaluated."""
    return "(" + ",".join(
        "+".join(_paren(v[axis]) for v in vectors) for axis in range(len(vectors[0]))
    ) + ")"


def _diff_expr(left: list[int], right: list[int]) -> str:
    """``(1−0,−3−1,0−(−1),0−0)`` -- the componentwise difference."""
    return "(" + ",".join(
        f"{num(a)}{MINUS}{_paren(b)}" for a, b in zip(left, right)
    ) + ")"


def _set_expr(items) -> str:
    items = list(items)
    return "{" + ",".join(items) + "}" if items else "∅"


def _common_scale(values: list[Fraction]) -> int:
    """Least common denominator of a list of exact rationals."""
    scale = 1
    for value in values:
        scale = scale * value.denominator // gcd(scale, value.denominator)
    return scale


def _extreme_lines(values: list[Fraction], labels: list[str], *, largest: bool,
                   result: str) -> tuple[str, ...]:
    """Pick the extremum of exact rationals by rescaling to one denominator.

    Comparing ``4/6561`` against ``1/256`` is not a single readable step; over
    a common denominator it is an integer max, which is.
    """
    scale = _common_scale(values)
    numerators = [int(value * scale) for value in values]
    lines: list[str] = []
    if len({value.denominator for value in values}) > 1:
        # Already-equal denominators are directly comparable by numerator; only
        # a genuine rescale earns a line, and it is cheapest as a shared
        # denominator rather than one repeat of it per entry.
        lines.append(
            f"eval: {labels[0].split('(')[0].split('_')[0]}="
            + "[" + ",".join(num(numerator) for numerator in numerators) + "]"
            + f"/{num(scale)}"
        )
    best = max(numerators) if largest else min(numerators)
    operator = "max" if largest else "min"
    lines.append(
        f"gate: {operator}{_set_expr(num(n) for n in numerators)}={num(best)} ⇒ {result}"
    )
    return tuple(lines)


def _shared_denominator_list(label: str, values: list[Fraction]) -> str:
    """``L=[49,6075,28125,16807]/2097152`` when one denominator serves all.

    Long lists of fractions that share a denominator cost several tokens per
    repeat of that denominator, and the shared form is also the form the
    comparison uses.
    """
    denominators = {value.denominator for value in values}
    if len(denominators) == 1 and denominators != {1}:
        shared = denominators.pop()
        body = ",".join(num(value.numerator) for value in values)
        return f"eval: {label}=[{body}]/{num(shared)}"
    return f"eval: {label}=[" + ",".join(num(value) for value in values) + "]"


def _log2_exact(value: Fraction) -> int | None:
    """log2 of a positive power-of-two rational; ``None`` when not exact."""
    if value <= 0:
        return None
    numerator, denominator = value.numerator, value.denominator
    if numerator & (numerator - 1) or denominator & (denominator - 1):
        return None
    return numerator.bit_length() - denominator.bit_length()


# ---------------------------------------------------------------------------
# Polynomial rendering (stages 80.5 / 80.6)
# ---------------------------------------------------------------------------


def _term(coefficient: Fraction, power: int, var: str) -> str:
    if power == 0:
        return num(coefficient)
    magnitude = abs(coefficient)
    body = var if power == 1 else f"{var}{_SUP.get(power, '')}"
    if magnitude == 1:
        core = body
    elif magnitude.denominator == 1:
        core = f"{magnitude.numerator}{body}"
    else:
        core = f"({num(magnitude)}){body}"
    return f"{MINUS}{core}" if coefficient < 0 else core


def _poly_str(coeffs: list[Fraction], var: str = "x") -> str:
    """Ascending-order polynomial, mirroring the question surface's order."""
    parts: list[str] = []
    for power, coefficient in enumerate(coeffs):
        if coefficient == 0:
            continue
        rendered = _term(coefficient, power, var)
        if parts and not rendered.startswith(MINUS):
            rendered = "+" + rendered
        parts.append(rendered)
    return "".join(parts) if parts else "0"


def _poly_eval(coeffs: list[Fraction], x: Fraction) -> Fraction:
    total = Fraction(0)
    for coefficient in reversed(coeffs):
        total = total * x + coefficient
    return total


def _poly_point_expr(coeffs: list[Fraction], x: Fraction) -> str:
    """``4+8`` -- the monomial values of a polynomial at x, as addends."""
    values = [c * x**power for power, c in enumerate(coeffs) if c != 0]
    return _sum_expr(values) if values else "0"


def _definite_integral(coeffs: list[Fraction], lo: Fraction, hi: Fraction,
                       *, show_rule: bool) -> tuple[list[str], Fraction]:
    """Exact ∫ of a polynomial as an antiderivative difference."""
    anti = [Fraction(0)] + [c / (power + 1) for power, c in enumerate(coeffs)]
    at_hi, at_lo = _poly_eval(anti, hi), _poly_eval(anti, lo)
    span = f"∫_{_paren(lo)}^{_paren(hi)}"
    lines: list[str] = []
    if show_rule:
        lines.append(
            f"rw: {span}({_poly_str(coeffs)})=[{_poly_str(anti)}]"
        )
    def _group(expr: str) -> str:
        """Parenthesise only a genuine multi-term expression."""
        return f"({expr})" if ("+" in expr or MINUS in expr[1:]) else expr

    if at_lo == 0:
        # G(lo)=0 contributes nothing; the subtraction of an explicit zero is
        # a token cost with no transformation in it.
        body = eq_chain(_poly_point_expr(anti, hi), num(at_hi))
    else:
        body = eq_chain(
            f"{_group(_poly_point_expr(anti, hi))}{MINUS}"
            f"{_group(_poly_point_expr(anti, lo))}",
            f"{num(at_hi)}{MINUS}{_paren(at_lo)}",
            num(at_hi - at_lo),
        )
    lines.append(f"eval: {span}=" + body)
    return lines, at_hi - at_lo


# ---------------------------------------------------------------------------
# Stage 78 -- information theory and statistical learning
# ---------------------------------------------------------------------------


def _neg_log2_fact(values: list[Fraction]) -> str | None:
    """``fact: −log₂(1/8)=3; −log₂(1/2)=1`` over the distinct values seen."""
    seen: list[Fraction] = []
    for value in values:
        if value not in seen and _log2_exact(value) is not None:
            seen.append(value)
    if not seen:
        return None
    return "fact: " + "; ".join(
        f"{MINUS}log₂({num(value)})={num(-(_log2_exact(value) or 0))}" for value in seen
    )


@renders("entropy_dyadic", goal="H(p)")
def _entropy_dyadic(c: dict) -> tuple[str, ...]:
    """H(p)=Σ p·(−log₂p), exact because every nonzero p is a power of two.

    Builder: ``verified_goal_breadth_c3._entropy`` (stages 78.1, 78.9).
    """
    probs = _frs(c.get("probs"))
    support = [p for p in probs if p != 0]
    if not support:
        return _EMPTY
    pairs = [(p, Fraction(-(_log2_exact(p) or 0))) for p in support]
    lines = [f"rw: H=Σp_i·({MINUS}log₂p_i)"]
    fact = _neg_log2_fact(support)
    if fact:
        lines.append(fact)
    lines.append(f"eval: {_prod_expr(pairs)}")
    lines.append(
        "eval: H=" + eq_chain(
            _sum_expr([p * w for p, w in pairs]), num(_fr(c.get("H")))
        )
    )
    return tuple(lines)


@renders("cross_entropy_dyadic", goal="H(p,q)")
def _cross_entropy_dyadic(c: dict) -> tuple[str, ...]:
    """H(p,q)=Σ p·(−log₂q) with dyadic q; terms with p=0 drop out, and every
    surviving q must be nonzero or the sum diverges."""
    p_list = _frs(c.get("p"))
    q_list = _frs(c.get("q"))
    if len(p_list) != len(q_list) or not p_list:
        return _EMPTY
    live = [(pi, qi) for pi, qi in zip(p_list, q_list) if pi != 0]
    if not live or any(qi == 0 for _, qi in live):
        return _EMPTY
    pairs = [(pi, Fraction(-(_log2_exact(qi) or 0))) for pi, qi in live]
    lines = [f"rw: H(p,q)=Σp_i·({MINUS}log₂q_i)"]
    fact = _neg_log2_fact([qi for _, qi in live])
    if fact:
        lines.append(fact)
    lines.append(f"eval: {_prod_expr(pairs)}")
    lines.append(
        "eval: H(p,q)=" + eq_chain(
            _sum_expr([pi * w for pi, w in pairs]), num(_fr(c.get("H_pq")))
        )
    )
    return tuple(lines)


@renders("kl_support_gate", goal="D(p‖q)<∞?")
def _kl_support_gate(c: dict) -> tuple[str, ...]:
    """D(p‖q) is finite iff supp(p)⊆supp(q).

    Rejection lane: the trace names the index that breaks the containment and
    the term it sends to infinity, rather than asserting the verdict.
    """
    p_list = _frs(c.get("p"))
    q_list = _frs(c.get("q"))
    if len(p_list) != len(q_list) or not p_list:
        return _EMPTY
    supp_p = [i for i, pi in enumerate(p_list) if pi != 0]
    zero_q = [i for i, qi in enumerate(q_list) if qi == 0]
    bad = [i for i in supp_p if i in zero_q]
    lines = [
        "rw: D(p‖q)=Σp_i·log₂(p_i/q_i)",
        f"eval: supp(p)={_set_expr(str(i) for i in supp_p)}; "
        f"{{i:q_i=0}}={_set_expr(str(i) for i in zero_q)}",
    ]
    if bad:
        index = bad[0]
        lines.append(
            f"eval: {index}∈supp(p)∩{{i:q_i=0}}: p_{index}={num(p_list[index])}, q_{index}=0"
        )
        lines.append(f"gate: p_{index}·log₂(p_{index}/0)=∞ ⇒ D(p‖q)=∞")
    else:
        lines.append("gate: supp(p)∩{i:q_i=0}=∅ ⇒ supp(p)⊆supp(q) ⇒ D(p‖q)<∞")
    return tuple(lines)


@renders("mi_table_dyadic", goal="I(X;Y)")
def _mi_table_dyadic(c: dict) -> tuple[str, ...]:
    """I(X;Y)=Σ P(i,j)·log₂ρ(i,j) with ρ=P/(P_r·P_c).

    The certified answer is only the *dyadic* part of that sum: cells whose
    likelihood ratio is not a power of two are carried symbolically by the
    builder so no float ever enters. The trace therefore shows the split
    instead of pretending the whole sum was evaluated.
    """
    joint_raw = c.get("joint")
    if not isinstance(joint_raw, list) or not joint_raw:
        return _EMPTY
    joint = [_frs(row) for row in joint_raw]
    row_marg = _frs(c.get("row_marg"))
    col_marg = _frs(c.get("col_marg"))
    if len(row_marg) != len(joint) or len(col_marg) != len(joint[0]):
        return _EMPTY

    lines = [
        "eval: " + "; ".join(
            _sum_of(f"P_r({i})", row) for i, row in enumerate(joint)
        ),
        "eval: " + "; ".join(
            _sum_of(f"P_c({j})", [row[j] for row in joint])
            for j in range(len(col_marg))
        ),
        "rw: ρ_ij=P_ij/(P_r(i)·P_c(j)), I=ΣP_ij·log₂ρ_ij",
    ]

    scales: list[str] = []
    ratios: list[str] = []
    dyadic: list[tuple[str, Fraction, int]] = []
    symbolic: list[str] = []
    zeros: list[str] = []
    for i, row in enumerate(joint):
        for j, cell in enumerate(row):
            tag = f"{i}{j}"
            if cell == 0:
                zeros.append(f"P_{tag}=0")
                continue
            scale = row_marg[i] * col_marg[j]
            if scale == 0:
                # The oracle rejects such a table; do not divide by zero.
                symbolic.append(f"ρ_{tag}=P_{tag}/0")
                continue
            scales.append(num(scale))
            ratio = cell / scale
            ratios.append(f"ρ_{tag}={_paren(cell)}/{_paren(scale)}={num(ratio)}")
            exponent = _log2_exact(ratio)
            if exponent is None:
                symbolic.append(f"ρ_{tag}")
            else:
                dyadic.append((tag, cell, exponent))
    if zeros:
        lines.append("gate: " + "; ".join(zeros) + " ⇒ P_ij·log₂ρ_ij≡0")
    if scales:
        lines.append("eval: P_r(i)·P_c(j)=[" + ",".join(scales) + "]")
        lines.append("eval: " + "; ".join(ratios))
    if symbolic:
        lines.append("gate: " + ",".join(symbolic) + "∉2^ℤ")
    if dyadic:
        lines.append(
            "fact: " + "; ".join(
                f"log₂ρ_{tag}={num(exponent)}" for tag, _, exponent in dyadic
            )
        )
        lines.append(
            "eval: " + "; ".join(
                f"{_paren(cell)}·{_paren(exponent)}={num(cell * exponent)}"
                for _, cell, exponent in dyadic
            )
        )
    lines.append(
        "eval: Σ_{ρ∈2^ℤ}P·log₂ρ=" + eq_chain(
            _sum_expr([cell * exponent for _, cell, exponent in dyadic]),
            num(_fr(c.get("dyadic_part"))),
        )
    )
    return tuple(lines)


@renders("likelihood_compare", goal="argmax L(θ)")
def _likelihood_compare(c: dict) -> tuple[str, ...]:
    """L(θ)=θ^k(1−θ)^(n−k) over a finite candidate set.

    The maximiser is found by putting every likelihood over one denominator
    and taking an integer max -- never by an unexplained argmax.
    """
    candidates = _frs(c.get("candidates"))
    likelihoods = _frs(c.get("likelihoods"))
    if not candidates or len(candidates) != len(likelihoods):
        return _EMPTY
    k, n = int(c.get("k", 0)), int(c.get("n", 0))
    tail = n - k
    argmax = int(c.get("argmax", 0))
    if not 0 <= argmax < len(candidates):
        return _EMPTY
    heads = [theta**k for theta in candidates]
    rests = [(1 - theta) ** tail for theta in candidates]
    return (
        f"rw: L(θ)=θ^{num(k)}·(1{MINUS}θ)^{num(tail)}, "
        f"θ∈{_set_expr(num(theta) for theta in candidates)}",
        "eval: θ^" + num(k) + "=[" + ",".join(num(head) for head in heads) + "]",
        f"eval: (1{MINUS}θ)^{num(tail)}=["
        + ",".join(num(rest) for rest in rests) + "]",
        _shared_denominator_list("L", likelihoods),
    ) + _extreme_lines(
        likelihoods,
        [f"L({num(theta)})" for theta in candidates],
        largest=True,
        result=f"argmax_θ L=θ={num(candidates[argmax])}",
    )


@renders("bias_variance_mse", goal="MSE")
def _bias_variance_mse(c: dict) -> tuple[str, ...]:
    """MSE=Var+bias², with E[T], E[T²], bias and Var each derived separately."""
    support = _frs(c.get("support"))
    probs = _frs(c.get("probs"))
    if not support or len(support) != len(probs):
        return _EMPTY
    theta = Fraction(int(c.get("theta_num", 0)), int(c.get("theta_den", 1)) or 1)
    mean = _fr(c.get("mean"))
    bias = _fr(c.get("bias"))
    variance = _fr(c.get("var"))
    first = [p * x for p, x in zip(probs, support)]
    second_terms = [p * x * x for p, x in zip(probs, support)]
    second = sum(second_terms, Fraction(0))
    return (
        f"rw: bias=E[T]{MINUS}θ, Var=E[T²]{MINUS}E[T]², MSE=Var+bias²",
        f"eval: {_prod_expr(list(zip(probs, support)))}; "
        + _sum_of("E[T]", first),
        "eval: " + "; ".join(
            f"{_paren(p)}·{_paren(x)}²={num(p * x * x)}" for p, x in zip(probs, support)
        ) + "; " + _sum_of("E[T²]", second_terms),
        f"eval: bias={num(mean)}{MINUS}{_paren(theta)}={num(bias)}; "
        f"E[T]²={_paren(mean)}²={num(mean * mean)}; "
        f"bias²={_paren(bias)}²={num(bias * bias)}",
        f"eval: Var={num(second)}{MINUS}{_paren(mean * mean)}={num(variance)}; "
        f"MSE={num(variance)}{signed(bias * bias)}={num(_fr(c.get('mse')))}",
    )


@renders("regularized_risk_argmin", goal="argmin J_i")
def _regularized_risk_argmin(c: dict) -> tuple[str, ...]:
    """J_i=ℓ_i+λ‖w_i‖²; the minimiser is read off an integer comparison over a
    common denominator, not asserted."""
    models = c.get("models")
    objectives = _frs(c.get("objectives"))
    if not isinstance(models, list) or len(models) != len(objectives) or not models:
        return _EMPTY
    argmin = int(c.get("argmin", 0))
    if not 0 <= argmin < len(objectives):
        return _EMPTY
    lam = _fr(c.get("lam"))
    losses = [_fr(model.get("loss")) for model in models]
    norms = [_fr(model.get("norm2")) for model in models]
    return (
        "rw: J_i=ℓ_i+λ·‖w_i‖²",
        "eval: " + "; ".join(
            f"J_{index}={num(loss)}+{_paren(lam)}·{_paren(norm)}"
            f"={num(loss)}{signed(lam * norm)}={num(objectives[index])}"
            for index, (loss, norm) in enumerate(zip(losses, norms))
        ),
    ) + _extreme_lines(
        objectives,
        [f"J_{index}" for index in range(len(objectives))],
        largest=False,
        result=f"argmin_i J_i={num(argmin)}",
    )


@renders("sensitivity_percent", goal="σ")
def _sensitivity_percent(c: dict) -> tuple[str, ...]:
    """First-order log-sensitivity σ=Σ e_i·d_i.

    Reused verbatim by 78.6, where the same weighted sum is the logit
    z=Σ w_i·x_i+b (the builder appends the bias as a unit-exponent term), so
    the rendering stays index-generic.
    """
    exponents = _frs(c.get("exponents"))
    deltas = _frs(c.get("deltas_pct"))
    if not exponents or len(exponents) != len(deltas):
        return _EMPTY
    pairs = list(zip(exponents, deltas))
    return (
        "rw: σ=Σe_i·d_i",
        f"eval: {_prod_expr(pairs)}",
        "eval: σ=" + eq_chain(
            _sum_expr([e * d for e, d in pairs]), num(_fr(c.get("result_pct")))
        ),
    )


@renders("ratio_equal", goal="a:b")
def _ratio_equal(c: dict) -> tuple[str, ...]:
    """a:b in lowest terms.

    Stage 78.6: ∂L/∂w_1 : ∂L/∂w_2 = x_1 : x_2 because the shared residual
    factor (σ(z)−y) cancels; the builder then reduces by gcd(x_1, x_2).
    """
    a, b, c_val, d = (int(c.get(key, 0)) for key in ("a", "b", "c", "d"))
    if b == 0 or d == 0:
        return _EMPTY
    divisor = gcd(a, b)
    lines = [f"rw: g_i=∂L/∂w_i=(σ(z){MINUS}y)x_i ⇒ g_1:g_2=x_1:x_2"]
    if divisor > 1 and c_val * divisor == a and d * divisor == b:
        lines.append(
            f"eval: \\gcd({num(a)},{num(b)})={num(divisor)}; "
            f"{_paren(a)}÷{num(divisor)}={num(c_val)}; "
            f"{_paren(b)}÷{num(divisor)}={num(d)}"
        )
    else:
        lines.append(
            f"eval: \\gcd({num(a)},{num(b)})={num(divisor)} ⇒ "
            f"x_1:x_2={num(c_val)}:{num(d)}"
        )
    return tuple(lines)


@renders("brier_calibration", goal="B")
def _brier_calibration(c: dict) -> tuple[str, ...]:
    """Sample Brier score B=Σ(p−y)²/N, the per-bin reliability counts, and the
    propriety comparison e(p)=q(1−p)²+(1−q)p², which is minimised at p=q."""
    lines: list[str] = []
    forecasts_raw = c.get("forecasts")
    forecasts: list[tuple[Fraction, int]] = []
    if isinstance(forecasts_raw, list):
        for row in forecasts_raw:
            if isinstance(row, list) and len(row) == 2:
                forecasts.append((_fr(row[0]), int(row[1])))
    if forecasts and "sample_brier" in c:
        # Identical (p, y) forecasts have identical squared error; show each
        # distinct residual once and carry its multiplicity into the sum.
        distinct: list[tuple[Fraction, int]] = []
        for entry in forecasts:
            if entry not in distinct:
                distinct.append(entry)
        squares = {entry: (entry[0] - Fraction(entry[1])) ** 2 for entry in distinct}
        counts = {entry: forecasts.count(entry) for entry in distinct}
        total = sum((squares[e] * counts[e] for e in distinct), Fraction(0))
        lines.append(f"rw: B=Σ(p_j{MINUS}y_j)²/N")
        lines.append(
            "eval: " + "; ".join(
                f"({num(p)}{MINUS}{num(y)})²={num(squares[(p, y)])}" for p, y in distinct
            )
        )
        lines.append(
            "eval: Σ=" + "+".join(
                f"{num(counts[e])}·{_paren(squares[e])}" for e in distinct
            ) + f"={num(total)}"
        )
        lines.append(
            f"eval: B={_paren(total)}÷{num(len(forecasts))}"
            f"={num(_fr(c.get('sample_brier')))}"
        )
    bins = c.get("bins")
    if isinstance(bins, list) and bins:
        cells = []
        for entry in bins:
            if not isinstance(entry, dict):
                continue
            p = _fr(entry.get("p"))
            count = int(entry.get("count", 0))
            positives = int(entry.get("positives", 0))
            if count == 0:
                cells.append(f"#(p={num(p)})=0")
                continue
            cells.append(
                f"#(p={num(p)})={num(count)}, #_1={num(positives)}, "
                f"f̂={num(Fraction(positives, count))}"
            )
        if cells:
            lines.append("eval: " + "; ".join(cells))
    compare = c.get("expected_compare")
    if isinstance(compare, dict) and "p1" in compare and "p2" in compare:
        q = _fr(compare.get("q"))
        lines.append(f"rw: e(p)=q·(1{MINUS}p)²+(1{MINUS}q)·p²")
        values: list[tuple[str, Fraction]] = []
        for tag in ("1", "2"):
            p = _fr(compare.get(f"p{tag}"))
            e_val = _fr(compare.get(f"e{tag}"))
            left = q * (1 - p) ** 2
            right = (1 - q) * p * p
            lines.append(
                f"eval: e({num(p)})={_paren(q)}·{_paren(1 - p)}²+{_paren(1 - q)}·{_paren(p)}²"
                "=" + eq_chain(_sum_expr([left, right]), num(e_val))
            )
            values.append((f"e({num(p)})", e_val))
        lines.extend(
            _extreme_lines(
                [value for _, value in values],
                [label for label, _ in values],
                largest=False,
                result=f"argmin_p e(p)=p={num(_fr(compare.get('p1')))}",
            )
        )
    return tuple(lines)


_VC_DIM = {"threshold": 1, "interval": 1, "halfplane": 2}
_SUPER = {1: "¹", 2: "²", 3: "³", 4: "⁴"}


def _vc_points(values, dimension: int) -> list[tuple[Fraction, ...]]:
    if dimension == 1:
        return [(value,) for value in _frs(values)]
    return [tuple(_frs(value)) for value in (values or ())]


def _lin_form(pairs) -> str:
    """``u·x + v·y`` with unit coefficients elided and one minus glyph."""
    out = ""
    for coefficient, var in pairs:
        if coefficient == 0:
            continue
        if not out:
            head = "" if coefficient == 1 else (MINUS if coefficient == -1 else num(coefficient))
            out = f"{head}{var}"
        elif coefficient == 1:
            out += f"+{var}"
        elif coefficient == -1:
            out += f"{MINUS}{var}"
        else:
            out += f"{signed(coefficient)}{var}"
    return out or "0"


def _vc_member(kind: str, witness: list[Fraction], point: tuple[Fraction, ...]) -> bool:
    if kind == "threshold":
        return point[0] >= witness[0]
    if kind == "interval":
        return witness[0] <= point[0] <= witness[1]
    return witness[0] * point[0] + witness[1] * point[1] >= witness[2]


def _vc_cell(kind: str, witness: list[Fraction], points, labels) -> str:
    """One 1-D hypothesis witness and the labeling it realises.

    ``<hypothesis>:<memberships>→<bits>``. The labeling is a bit string rather
    than a tuple: a VC=3 trace ships eight of these and the punctuation alone
    costs it the answer region.
    """
    bits = "".join(num(bit) for bit in labels)
    body = (f"x≥{num(witness[0])}" if kind == "threshold"
            else f"[{num(witness[0])},{num(witness[1])}]")
    marks = ",".join("∈" if _vc_member(kind, witness, point) else "∉" for point in points)
    return f"{body}:{marks}→{bits}"


def _vc_halfplane_cells(entries, points) -> list[str]:
    """Half-plane witnesses grouped by direction: ``u·p`` values, then cuts.

    The eight witnesses that shatter a triangle only ever use four directions
    (the three edge normals plus one axis), and ``{−n·p ≥ −w}`` is the same
    half-plane as ``{n·p ≤ w}``. Emitting the direction's value vector ONCE and
    then each cut against it shows that structure and is what makes the VC=3
    lane fit the 512-token training window: eight separate ``u·p`` vectors did
    not (median 593 tokens, every draw over).
    """
    order: list[tuple[Fraction, Fraction]] = []
    grouped: dict[tuple[Fraction, Fraction], list[tuple[list[Fraction], list[int]]]] = {}
    for witness, labels in entries:
        u, v, _ = witness
        key = (-u, -v) if (u < 0 or (u == 0 and v < 0)) else (u, v)
        if key not in grouped:
            grouped[key] = []
            order.append(key)
        grouped[key].append((witness, labels))
    cells = []
    for key in order:
        # Either orientation names the same family of half-planes (``−n·p ≥ −w``
        # is ``n·p ≤ w``), so display the one with fewer negative values: the
        # canonical minus glyph costs TWO tokens here and eight witnesses'
        # worth of them is the difference between fitting the window and not.
        negatives = sum(1 for x, y in points if key[0] * x + key[1] * y < 0)
        direction = (-key[0], -key[1]) if negatives * 2 > len(points) else key
        values = ",".join(num(direction[0] * x + direction[1] * y) for x, y in points)
        cuts = []
        for witness, labels in grouped[key]:
            u, v, w = witness
            flipped = (u, v) != direction
            bits = "".join(num(bit) for bit in labels)
            cuts.append(f"{'≤' if flipped else '≥'}{num(-w if flipped else w)}→{bits}")
        cells.append(
            f"{_lin_form([(direction[0], 'x'), (direction[1], 'y')])}:{values}⇒"
            + ",".join(cuts)
        )
    return cells


def _vc_upper_line(kind: str, points, pattern, radon, tail: str) -> str:
    """The structural reason the class cannot realise ``pattern``."""
    bits = "".join(num(bit) for bit in pattern)
    if kind == "threshold":
        (x1,), (x2,) = points
        return (f"rw: ℓ={bits}:{num(x1)}<{num(x2)}, ℓ_1=1 ⇒ t≤{num(x1)}<{num(x2)}"
                f" ⇒ ℓ_2=1≠0 ⇒ VC<2{tail}")
    if kind == "interval":
        (x1,), (x2,), (x3,) = points
        return (f"rw: ℓ={bits}:{num(x1)}<{num(x2)}<{num(x3)} ⇒ a≤{num(x1)}, {num(x3)}≤b"
                f" ⇒ {num(x2)}∈[a,b], ℓ_2=1≠0 ⇒ VC<3{tail}")
    pos, pos_weights, neg, neg_weights = radon
    combo = lambda idx, ws: "+".join(  # noqa: E731
        f"{num(weight)}p_{index + 1}" for index, weight in zip(idx, ws)
    )
    meet = "(" + ",".join(
        num(sum((weight * points[index][axis] for index, weight in zip(pos, pos_weights)),
                Fraction(0)))
        for axis in range(len(points[0]))
    ) + ")"
    return (f"rw: ℓ={bits}:z={combo(pos, pos_weights)}={meet}={combo(neg, neg_weights)}"
            f" ⇒ z∈h ∧ z∉h ⇒ ⊥ ⇒ VC<{num(len(points))}{tail}")


@renders("vc_class_shatter", goal="VC(H)")
def _vc_class_shatter(c: dict) -> tuple[str, ...]:
    """VC dimension of a drawn hypothesis class -- both halves of the proof.

    Lower bound: an explicit witness from the class realises each of the 2^d
    labelings of d points, so VC≥d. Upper bound: on d+1 points a specific
    pattern is unrealizable -- monotonicity for ``x≥t``, "an interval covering
    the ends covers the middle" for ``[a,b]``, and a Radon partition (the two
    hulls meet at z, which every half-plane containing one side must contain)
    for ``ux+vy≥w``. Only the two together pin VC=d, which is why the answer
    is derived here rather than restated.
    """
    kind = c.get("class")
    if kind not in _VC_DIM:
        return _EMPTY
    dimension = _VC_DIM[kind]
    lines: list[str] = []
    lower = _vc_points(c.get("shatter_points"), dimension)
    labelings = c.get("labelings")
    have_lower = False
    if lower and isinstance(labelings, list) and labelings:
        witnessed: list[tuple[list[Fraction], list[int]]] = []
        patterns: set[tuple[int, ...]] = set()
        for entry in labelings:
            if not isinstance(entry, dict):
                continue
            labels = _ints(entry.get("labels"))
            witness = _frs(entry.get("witness"))
            if len(labels) != len(lower) or not witness:
                continue
            patterns.add(tuple(labels))
            witnessed.append((witness, labels))
        cells = (_vc_halfplane_cells(witnessed, lower) if kind == "halfplane"
                 else [_vc_cell(kind, witness, lower, labels)
                       for witness, labels in witnessed])
        if cells:
            width = len(lower)
            per_line = 2 if len(cells) <= 4 else 3
            rows = [cells[i:i + per_line] for i in range(0, len(cells), per_line)]
            for row in rows[:-1]:
                lines.append("eval: " + "; ".join(row))
            lines.append(
                "eval: " + "; ".join(rows[-1])
                + f"; |ℓ|={num(len(patterns))}=2{_SUPER.get(width, '^' + str(width))}"
                + f" ⇒ VC≥{num(width)}"
            )
            have_lower = True
    upper = _vc_points(c.get("upper_points"), dimension)
    pattern = _ints(c.get("impossible_pattern"))
    if upper and len(pattern) == len(upper) and c.get("shatterable") is False:
        radon = None
        if kind == "halfplane":
            payload = c.get("radon")
            if not isinstance(payload, dict):
                return tuple(lines)
            radon = (_ints(payload.get("pos")), _frs(payload.get("pos_weights")),
                     _ints(payload.get("neg")), _frs(payload.get("neg_weights")))
            if not radon[0] or not radon[2]:
                return tuple(lines)
        tail = f" ⇒ VC={num(len(upper) - 1)}" if have_lower else ""
        lines.append(_vc_upper_line(kind, upper, pattern, radon, tail))
    return tuple(lines)


# ---------------------------------------------------------------------------
# Stage 79 -- modeling and dimensional reasoning
# ---------------------------------------------------------------------------


def _dim_product(vectors: list[list[int]], label: str) -> tuple[str, ...]:
    combined = [sum(v[axis] for v in vectors) for axis in range(len(vectors[0]))]
    names = "+".join(f"{label}_{index + 1}" for index in range(len(vectors)))
    return (
        "eval: " + "; ".join(
            f"{label}_{index + 1}={_vec(vector)}"
            for index, vector in enumerate(vectors)
        ),
        f"eval: {names}={_axis_expr(vectors)}={_vec(combined)}",
    )


@renders("dim_vector_check", goal="[Q]")
def _dim_vector_check(c: dict) -> tuple[str, ...]:
    """Dimensions as integer exponent 4-vectors over (M,L,T,Θ).

    ``mode=add``: a sum is well formed iff every term carries the same vector,
    so the trace subtracts componentwise and reads the verdict off the
    difference. ``mode=mul``: the product's exponent vector is the
    componentwise sum. The selector is ``mode``, not ``op`` -- see the note in
    the oracle's ``_dim_vector_check``.
    """
    terms_raw = c.get("terms")
    if not isinstance(terms_raw, list) or not terms_raw:
        return _EMPTY
    terms = [_ints(term) for term in terms_raw]
    mode = c.get("mode", "add" if "valid" in c else "mul")
    if mode == "mul":
        if len(_ints(c.get("result"))) != len(terms[0]):
            return _EMPTY
        return _dim_product(terms, "d")
    if mode != "add":
        return _EMPTY
    lines = [
        "eval: " + "; ".join(
            f"d_{index + 1}={_vec(term)}" for index, term in enumerate(terms)
        )
    ]
    equal = True
    diffs: list[str] = []
    for index in range(1, len(terms)):
        difference = [a - b for a, b in zip(terms[0], terms[index])]
        # The componentwise expansion is the transformation; showing it once is
        # enough, the remaining pairs only need their difference vector.
        body = (
            _diff_expr(terms[0], terms[index]) + "=" + _vec(difference)
            if index == 1
            else _vec(difference)
        )
        diffs.append(f"d_1{MINUS}d_{index + 1}={body}")
        if any(difference):
            equal = False
    names = "+".join(f"d_{index + 1}" for index in range(len(terms)))
    verdict = (
        f"⇒ {names}∈𝔻" if equal else f"⇒ d_1≠d_2 ⇒ {names}∉𝔻"
    )
    lines.append("eval: " + "; ".join(diffs) + " " + verdict)
    return tuple(lines)


@renders("unit_product", goal="[u₁·u₂]")
def _unit_product(c: dict) -> tuple[str, ...]:
    """[u_1·u_2] is the componentwise sum of the exponent vectors."""
    factors_raw = c.get("factors")
    if not isinstance(factors_raw, list) or not factors_raw:
        return _EMPTY
    factors = [_ints(item) for item in factors_raw]
    if len(_ints(c.get("result"))) != len(factors[0]):
        return _EMPTY
    return _dim_product(factors, "u")


@renders("scale_power_law", goal="Q(kx)/Q(x)")
def _scale_power_law(c: dict) -> tuple[str, ...]:
    """Q∝x^e ⇒ Q(kx)/Q(x)=k^e, exact for integer e (negative e via reciprocal)."""
    exponent = int(c.get("exponent", 0))
    factor = _fr(c.get("factor"))
    result = _fr(c.get("result"))
    magnitude = abs(exponent)
    lines = [
        f"rw: Q∝x^{num(exponent)} ⇒ Q({num(factor)}x)/Q(x)={_paren(factor)}^{num(exponent)}"
    ]
    if exponent < 0 and factor == 0:
        return tuple(lines)
    power = factor**magnitude
    if factor.denominator == 1:
        body = f"{_paren(factor)}^{num(magnitude)}={num(power)}"
    else:
        body = (
            f"{_paren(factor)}^{num(magnitude)}="
            f"{num(factor.numerator)}^{num(magnitude)}/"
            f"{num(factor.denominator)}^{num(magnitude)}={num(power)}"
        )
    lines.append(f"eval: {body}")
    if exponent < 0:
        lines.append(
            f"eval: {_paren(factor)}^{num(exponent)}="
            + eq_chain(f"1/{_paren(power)}", num(result))
        )
    return tuple(lines)


@renders("balance_eval", goal="dS/dt")
def _balance_eval(c: dict) -> tuple[str, ...]:
    """dS/dt=r_in−c·S.

    At net=0 the certified quantity is the equilibrium *state*, so the trace
    isolates S=r_in/c instead of substituting an S it has not yet derived --
    substituting first would make the answer a jump (stage 79.5 never states
    x in the question surface).
    """
    in_rate = _fr(c.get("in_rate"))
    out_coef = _fr(c.get("out_coef"))
    state = _fr(c.get("state"))
    net = _fr(c.get("net"))
    if net == 0 and out_coef != 0:
        # Both stages that reach net=0 are served: 79.5 needs S derived (it is
        # never stated in the question), and a 79.4/79.8 draw that happens to
        # balance needs dS/dt=0 as a *consequence* of that S, not as a premise.
        return (
            f"rw: dS/dt=r_in{MINUS}c·S=0 ⇒ c·S=r_in ⇒ S=r_in/c",
            f"eval: S={_paren(in_rate)}÷{_paren(out_coef)}={num(state)}",
            f"eval: c·S={_paren(out_coef)}·{_paren(state)}={num(out_coef * state)}; "
            f"dS/dt={num(in_rate)}{MINUS}{_paren(out_coef * state)}=0",
        )
    return (
        f"rw: dS/dt=r_in{MINUS}c·S",
        f"eval: c·S={_paren(out_coef)}·{_paren(state)}={num(out_coef * state)}; "
        f"dS/dt={num(in_rate)}{MINUS}{_paren(out_coef * state)}={num(net)}",
    )


@renders("model_fit_inverse_square", goal="C, I(r*)")
def _model_fit_inverse_square(c: dict) -> tuple[str, ...]:
    """I·r²=C fitted on every observation, then extrapolated to a new radius."""
    data_raw = c.get("data")
    if not isinstance(data_raw, list) or not data_raw:
        return _EMPTY
    constant = _fr(c.get("C"))
    rows = [
        (_fr(row[0]), _fr(row[1]))
        for row in data_raw
        if isinstance(row, list) and len(row) == 2
    ]
    if not rows:
        return _EMPTY
    lines = [
        "rw: I∝1/r² ⇒ I·r²=C",
        "eval: " + "; ".join(
            f"{_paren(intensity)}·{_paren(radius)}²={num(intensity * radius * radius)}"
            for radius, intensity in rows
        ),
        f"gate: I·r²≡{num(constant)} ⇒ C={num(constant)}",
    ]
    predict_r = _fr(c.get("predict_r"))
    if predict_r != 0:
        predict = Fraction(int(c.get("predict_num", 0)), int(c.get("predict_den", 1)) or 1)
        lines.append(
            f"eval: I({num(predict_r)})={num(constant)}÷{_paren(predict_r)}²"
            f"={num(constant)}÷{num(predict_r * predict_r)}={num(predict)}"
        )
    return tuple(lines)


# ---------------------------------------------------------------------------
# Stage 80 -- measure, integration and the probability bridge
# ---------------------------------------------------------------------------


def _atom_map(rows) -> dict[str, Fraction]:
    out: dict[str, Fraction] = {}
    if not isinstance(rows, list):
        return out
    for row in rows:
        if isinstance(row, list) and len(row) == 2:
            out[str(row[0])] = _fr(row[1])
    return out


@renders("finite_additivity", goal="μ(A∪B)")
def _finite_additivity(c: dict) -> tuple[str, ...]:
    """μ(A∪B) against μ(A)+μ(B): equal exactly when A∩B=∅, and otherwise short
    by μ(A∩B) -- inclusion-exclusion made visible."""
    atoms = _atom_map(c.get("atoms"))
    set_a = [str(x) for x in (c.get("A") or []) if str(x) in atoms]
    set_b = [str(x) for x in (c.get("B") or []) if str(x) in atoms]
    if not atoms or not set_a or not set_b:
        return _EMPTY
    overlap = [x for x in set_a if x in set_b]
    union = list(dict.fromkeys(set_a + set_b))
    mu_a = sum((atoms[x] for x in set_a), Fraction(0))
    mu_b = sum((atoms[x] for x in set_b), Fraction(0))
    mu_union = sum((atoms[x] for x in union), Fraction(0))
    lines = [
        "eval: " + _sum_of("μ(A)", [atoms[x] for x in set_a])
        + "; " + _sum_of("μ(B)", [atoms[x] for x in set_b])
        + f"; μ(A)+μ(B)={num(mu_a)}{signed(mu_b)}={num(mu_a + mu_b)}",
        f"eval: A∩B={_set_expr(overlap)}; A∪B={_set_expr(union)}; "
        + _sum_of("μ(A∪B)", [atoms[x] for x in union]),
    ]
    if overlap:
        mu_overlap = sum((atoms[x] for x in overlap), Fraction(0))
        lines.append(
            f"gate: μ(A)+μ(B){MINUS}μ(A∪B)={num(mu_a + mu_b)}{MINUS}{_paren(mu_union)}"
            f"={num(mu_overlap)}=μ(A∩B)≠0 ⇒ μ(A∪B)<μ(A)+μ(B)"
        )
    else:
        lines.append("gate: A∩B=∅ ⇒ μ(A∪B)=μ(A)+μ(B)")
    return tuple(lines)


@renders("simple_integral", goal="∫f dμ")
def _simple_integral(c: dict) -> tuple[str, ...]:
    """∫f dμ=Σ f(a)μ(a) on a finite atomic space, plus the optional
    normalisation bridge E[X]=∫X dμ/μ(Ω)."""
    atoms = _atom_map(c.get("atoms_mu"))
    values = _atom_map(c.get("f_table"))
    ids = [key for key in atoms if key in values]
    if not ids:
        return _EMPTY
    pairs = [(values[key], atoms[key]) for key in ids]
    integral = _fr(c.get("integral"))
    lines = [
        "rw: ∫f dμ=Σf(a)·μ(a)",
        f"eval: {_prod_expr(pairs)}",
        "eval: ∫f dμ=" + eq_chain(
            _sum_expr([f * m for f, m in pairs]), num(integral)
        ),
    ]
    if "total_mass" in c and "P_norm" in c:
        total = _fr(c.get("total_mass"))
        line = "eval: " + _sum_of("μ(Ω)", [atoms[key] for key in ids])
        if total == 0:
            lines.append(line)
            lines.append("gate: μ(Ω)=0 ⇒ E[X] undefined")
        else:
            lines.append(
                line + f"; E[X]={_paren(integral)}÷{_paren(total)}"
                f"={num(_fr(c.get('P_norm')))}"
            )
    return tuple(lines)


@renders("cdf_survival", goal="F(t), P(X>t)")
def _cdf_survival(c: dict) -> tuple[str, ...]:
    """F(t)=P(X≤t), P(X>t) and P(X≥t): the atom sitting exactly at t is what
    separates the last two, so it is isolated rather than absorbed."""
    rows = c.get("support_probs")
    if not isinstance(rows, list) or not rows:
        return _EMPTY
    entries = [
        (_fr(row[0]), _fr(row[1]))
        for row in rows
        if isinstance(row, list) and len(row) == 2
    ]
    if not entries:
        return _EMPTY
    t = _fr(c.get("t"))
    label = num(t)
    below = [(x, p) for x, p in entries if x <= t]
    above = [(x, p) for x, p in entries if x > t]
    boundary = sum((p for x, p in entries if x == t), Fraction(0))
    p_gt = _fr(c.get("P_gt"))
    return (
        f"eval: {{x:x≤{label}}}={_set_expr(num(x) for x, _ in below)}; "
        + _sum_of(f"F({label})", [p for _, p in below]),
        f"eval: {{x:x>{label}}}={_set_expr(num(x) for x, _ in above)}; "
        + _sum_of(f"P(X>{label})", [p for _, p in above]),
        f"eval: P(X={label})={num(boundary)}; P(X≥{label})={num(p_gt)}{signed(boundary)}"
        f"={num(_fr(c.get('P_ge')))}",
        f"gate: F({label})+P(X>{label})={num(_fr(c.get('F_t')))}{signed(p_gt)}=1",
    )


@renders("poly_density_normalize", goal="c, P(W)")
def _poly_density_normalize(c: dict) -> tuple[str, ...]:
    """f=c·g on [lo,hi]: c is forced by ∫f=1, the window probability is an
    exact antiderivative difference, and nonnegativity on the support is
    decided at the endpoints plus an interior vertex (degree ≤ 2)."""
    coeffs = _frs(c.get("poly_c_coeffs"))
    if not coeffs:
        return _EMPTY
    lo, hi = _fr(c.get("lo")), _fr(c.get("hi"))
    if lo >= hi:
        return _EMPTY
    lines, mass = _definite_integral(coeffs, lo, hi, show_rule=True)
    if c.get("c_exists") is False or mass == 0:
        lines.append("gate: ∫g=0 ⇒ ∄c: c·0=1")
        return tuple(lines)
    constant = Fraction(int(c.get("c_num", 0)), int(c.get("c_den", 1)) or 1)
    lines[-1] += f"; c=1÷{_paren(mass)}={num(constant)}"

    scaled = [constant * coefficient for coefficient in coeffs]
    at_lo, at_hi = _poly_eval(scaled, lo), _poly_eval(scaled, hi)
    degree = max(
        (power for power, coefficient in enumerate(scaled) if coefficient != 0),
        default=0,
    )
    head = (
        f"eval: f={_poly_str(scaled)}; f({num(lo)})={num(at_lo)}; f({num(hi)})={num(at_hi)}"
    )
    if at_lo < 0 or at_hi < 0:
        lines.append(head + f"; {num(min(at_lo, at_hi))}<0 ⇒ ¬(f≥0)")
    elif degree == 2 and scaled[2] > 0:
        lines.append(head)
        vertex = -scaled[1] / (2 * scaled[2])
        at_vertex = _poly_eval(scaled, vertex)
        inside = lo < vertex < hi
        lines.append(
            f"eval: x*={MINUS}{_paren(scaled[1])}÷(2·{_paren(scaled[2])})={num(vertex)}"
            + (f"; f({num(vertex)})={num(at_vertex)}" if inside else "")
        )
        if inside and at_vertex < 0:
            lines.append(f"gate: f(x*)<0 ⇒ ¬(f≥0 on [{num(lo)},{num(hi)}])")
        else:
            lines.append(f"gate: f≥0 on [{num(lo)},{num(hi)}]")
    else:
        lines.append(head + f"; f≥0 on [{num(lo)},{num(hi)}]")

    prob_lo, prob_hi = _fr(c.get("prob_lo", 0)), _fr(c.get("prob_hi", 0))
    if "prob_lo" in c and "prob_hi" in c and prob_lo < prob_hi:
        window, window_mass = _definite_integral(coeffs, prob_lo, prob_hi, show_rule=False)
        probability = Fraction(int(c.get("prob_num", 0)), int(c.get("prob_den", 1)) or 1)
        lines.append(
            window[-1] + f"; P={_paren(constant)}·{_paren(window_mass)}={num(probability)}"
        )
    return tuple(lines)


@renders("affine_change_of_var", goal="(aX+b)(Ω)")
def _affine_change_of_var(c: dict) -> tuple[str, ...]:
    """Y=aX+b: the image is the sorted pair of endpoint images (a<0 flips the
    orientation) and f_Y(y)=f_X((y−b)/a)/|a|."""
    fx = _frs(c.get("fX_coeffs"))
    support = _frs(c.get("support"))
    fy = _frs(c.get("fY_coeffs"))
    if not fx or len(support) != 2:
        return _EMPTY
    lo, hi = support
    a, b = _fr(c.get("a")), _fr(c.get("b"))
    if a == 0:
        return _EMPTY
    image_lo, image_hi = sorted([a * lo + b, a * hi + b])
    core = f"(y{signed(-b)})/{_paren(a)}" if b else f"y/{_paren(a)}"
    scale = num(abs(a)) if a > 0 else f"|{num(a)}|"
    lines = [
        f"eval: Y({num(lo)})={_paren(a)}·{_paren(lo)}{signed(b)}={num(a * lo + b)}; "
        f"Y({num(hi)})={_paren(a)}·{_paren(hi)}{signed(b)}={num(a * hi + b)}",
        f"gate: a{'>' if a > 0 else '<'}0 ⇒ Y([{num(lo)},{num(hi)}])"
        f"=[{num(image_lo)},{num(image_hi)}]"
        + (f"; u={core}; f_Y(y)=f_X(u)÷{scale}" if fy else ""),
    ]
    if fy:
        # Parenthesised so a degree >= 2 f_X composes as ((y−b)/a)², not (y−b)/a².
        composed = [coefficient * abs(a) for coefficient in fy]
        pullback = eq_chain(
            _poly_str(fx, var="u"),
            _poly_str(fx, var=f"({core})"),
            _poly_str(composed, "y"),
        )
        divide = "" if abs(a) == 1 else f"÷{_paren(abs(a))} "
        lines.append(
            f"eval: f_X(u)={pullback}; {divide}⇒ f_Y(y)={_poly_str(fy, 'y')}"
        )
    return tuple(lines)


@renders("total_expectation", goal="E[X]")
def _total_expectation(c: dict) -> tuple[str, ...]:
    """E[X]=Σ P(B_i)·E[X∣B_i] over a declared partition (weights sum to 1)."""
    parts_raw = c.get("parts")
    if not isinstance(parts_raw, list) or not parts_raw:
        return _EMPTY
    parts = [
        (_fr(part.get("p")), _fr(part.get("e")))
        for part in parts_raw
        if isinstance(part, dict)
    ]
    if not parts:
        return _EMPTY
    weights = [p for p, _ in parts]
    # 2026-09-04. The live d512 run sat on this stage for 318k steps at a
    # 0.5-0.8 holdout plateau while its siblings graduated in 800, and every
    # miss was in the final sum: 9/32−5/32+25/8+15/4 -> 107/16 (it is 7),
    # 3/4+5/16−5/16+3/4 -> 7/4 (it is 3/2). That link fused a common-
    # denominator conversion, the numerator sum and a reduction into one
    # ``=``; the products line fused multiply-and-reduce the same way (35% of
    # terms). Same defect and same repair as 77.6: every ``=`` is now one
    # operation. The weight gate gets the unreduced ``16/16`` too.
    return (
        "rw: E[X]=Σp_i·e_i, p_i=P(B_i), e_i=E[X∣B_i]",
        "gate: Σp_i=" + sum_chain(weights),
        f"eval: {_prod_expr(parts, unreduced=True)}",
        "eval: E[X]=" + sum_chain([p * e for p, e in parts]),
    )
