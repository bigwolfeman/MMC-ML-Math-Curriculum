"""Python ops of band 37 (ML math; Spec 03, W-LA33): the lanes whose answer is a vector of the question's size.

A Lean lane has one hole type, and these answers change length with the question (37.1 two to four weights, 37.6
three or four values, 37.10 two or three weights, 37.12 three to five weights), so they are Python lanes (STYLE
§6.1: Lean fails the probe). 37.11 states its four metrics as ratios of the counts, which in Lean is an arithmetic
shadow of the counts (Mathlib has no confusion-matrix notion), so it is Python too.

| op | asks for | emitters |
|---|---|---|
| `normalize_weights(w)` | w / Σw (37.1) | `sympy.Rational(x, sum(w))`; `sympy.Integer(x) / sum(w)`; `sympy.Matrix(w) / sum(w)` |
| `center_values(values)` | values − mean (37.6) | x − `sympy.Rational(sum, len)`; (n x − Σ) / n |
| `l2_penalty_gradient(w, a, b)` | λ‖w‖² and 2λw for λ = a/b (37.10) | sums over the list; `sympy.Matrix.dot` |
| `confusion_metrics(tp, fp, tn, fn)` | accuracy, precision, recall, F1 (37.11) | the four ratios; F1 as the harmonic mean of precision and recall |
| `normalize_cross_entropy(w, k)` | p = w / Σw and −log₂ p_k (37.12) | `-sympy.log(p[k], 2)`; `sympy.log(1 / p[k], 2)` |

Every op has a `parity` generator inside the band's ranges (`ml_math_bridge.py`), in the band's own frames, and a
`reference` computed by a route no emitter takes (N-54): integer gcd reductions for the ratios, the deviation sum
for the centered values, the precision and recall cross-multiplied for F1, the bit length of Σw / w_k for the
cross-entropy.
"""
from __future__ import annotations

import math
import random

from olympiad_data.tool_records.ops.printer import Type
from olympiad_data.tool_records.ops.registry import Case, Emitter, NotApplicable, Op, Prog, T, register

RATIONALS = T("List[Rational]")

# The frames of `ml_math_bridge._spin` that state the question core; the `Compute this {subject}. Values:` frame
# names the topic alone, and the lanes exclude it.
_FRAMES = ("{core} Data: {data}.", "{title}. {core} Given {data}.", "{core} Here {data}.",
           "Work the exact case. {core} Data: {data}.", "Task ({subject}): {core} Setup: {data}.",
           "{core} Use the stated data: {data}.", "Compute exactly. {core} Inputs: {data}.",
           "Edge case — {core} Check: {data}.", "Boundary {subject}: {core} Data: {data}.")


def _frame(rng: random.Random, core: str, title: str, data: str) -> str:
    return rng.choice(_FRAMES).format(core=core, title=title, subject=title[:1].lower() + title[1:], data=data)


def _op(name: str, params: tuple, result_type, emitters: tuple, comparator: str, why: str, words: tuple, parity,
        reference) -> Op:
    return Op(name=name, params=params, result_type=result_type, python_emitters=emitters, comparator=comparator,
              why=why, words=words, parity=parity, reference=reference, module="linalg")


# ---------------------------------------------------------------- argument helpers

def _int(a) -> int:
    v = a.atom.value
    if not v.is_Integer:
        raise NotApplicable(f"{a.atom.text!r} is not an integer")
    return int(v)


def _ints(a, low: int | None = None) -> list:
    """The integers of a flat structure (`(3,6,8,2)`, `[−4,−4,5]`), in question order."""
    node = a.atom.node
    if node[0] != "group" or node[2] or not node[3] or any(x[:2] != ("atom", "number") for x in node[3]):
        raise NotApplicable(f"{a.atom.text!r} is not a flat list of numbers")
    texts = [x[2].replace("−", "-") for x in node[3]]
    if any("/" in t or "." in t for t in texts):
        raise NotApplicable(f"{a.atom.text!r} holds a number that is not an integer")
    vals = [int(t) for t in texts]
    if low is not None and any(v < low for v in vals):
        raise NotApplicable(f"{a.atom.text!r} holds a number below {low}")
    return vals


def _bound(a, default: str, low: int | None = None) -> tuple:
    """(name, line): a structure the program reads twice or more, bound once under the question's name."""
    _ints(a, low)
    name = a.name or default
    return name, f"{name} = {a.ordered()}"


def _ratio(num: int, den: int) -> str:
    """A rational as sympy prints it (`3/8`, `-5`, `0`), by the integer gcd."""
    if den == 0:
        raise ZeroDivisionError("a ratio over 0")
    g = math.gcd(num, den) * (1 if den > 0 else -1)
    p, q = num // g, den // g
    return str(p) if q == 1 else f"{p}/{q}"


def _list_text(items: list) -> str:
    return "[" + ", ".join(items) + "]"


def _tuple_text(items: list) -> str:
    return "(" + ", ".join(items) + ")"


def _qtup(vals) -> str:
    """A question tuple as the generator writes it (`(3,6,8,2)`, U+2212 minus)."""
    return "(" + ",".join(str(v).replace("-", "−") for v in vals) + ")"


def _qlist(vals) -> str:
    return "[" + ",".join(str(v).replace("-", "−") for v in vals) + "]"


# ---------------------------------------------------------------- 37.1: normalize the weights

def _nw_rational(w) -> Prog:
    v, line = _bound(w, "w", 1)
    return Prog((line,), f"[sympy.Rational(x, sum({v})) for x in {v}]")


def _nw_integer(w) -> Prog:
    v, line = _bound(w, "w", 1)
    return Prog((line,), f"[sympy.Integer(x) / sum({v}) for x in {v}]")


def _nw_matrix(w) -> Prog:
    v, line = _bound(w, "w", 1)
    return Prog((line,), f"list(sympy.Matrix({v}) / sum({v}))")


def _nw_reference(w) -> str:
    ws = _ints(w, 1)
    s = sum(ws)
    return _list_text([_ratio(x, s) for x in ws])


def _nw_parity(rng: random.Random) -> Case:
    w = [rng.randint(1, 8) for _ in range(rng.randint(2, 4))]
    q = _frame(rng, "Normalize the weights to a probability vector p.", "Logits and Softmax", f"w={_qtup(w)}")
    return Case(q, "normalize_weights(d1)")


@register
def normalize_weights() -> Op:
    return _op("normalize_weights", (("w", T("Structure")),), RATIONALS,
               (Emitter("sympy.Rational(x, sum(w))", _nw_rational),
                Emitter("sympy.Integer(x) / sum(w)", _nw_integer),
                Emitter("sympy.Matrix(w) / sum(w)", _nw_matrix)),
               "tuple",
               "`normalize the weights` to a `probability vector`: each weight over their sum, as exact rationals in "
               "the question's order (37.1)",
               ("normalize the weights", "probability vector"),
               _nw_parity, _nw_reference)


# ---------------------------------------------------------------- 37.6: center the values

def _cv_mean(values) -> Prog:
    v, line = _bound(values, "values")
    return Prog((line,), f"[x - sympy.Rational(sum({v}), len({v})) for x in {v}]")


def _cv_scaled(values) -> Prog:
    v, line = _bound(values, "values")
    return Prog((line,), f"[sympy.Rational(len({v}) * x - sum({v}), len({v})) for x in {v}]")


def _cv_reference(values) -> str:
    """Each deviation as the sum of its differences to the others, over n: x − μ = Σⱼ (x − xⱼ) / n."""
    xs = _ints(values)
    n = len(xs)
    return _list_text([_ratio(sum(x - y for y in xs), n) for x in xs])


def _cv_parity(rng: random.Random) -> Case:
    vals = [rng.randint(-6, 9) for _ in range(rng.randint(3, 4))]
    while len(set(vals)) == 1:
        vals = [rng.randint(-6, 9) for _ in range(3)]
    q = _frame(rng, "Center the values (subtract the mean).", "Correlation and Standardization",
               f"values={_qlist(vals)}")
    return Case(q, "center_values(d1)")


@register
def center_values() -> Op:
    return _op("center_values", (("values", T("Structure")),), RATIONALS,
               (Emitter("x − sympy.Rational(sum, len)", _cv_mean),
                Emitter("(n·x − Σ) / n as sympy.Rational", _cv_scaled)),
               "list",
               "`center the values`: `subtract the mean` from each value, exact, in the question's order (37.6)",
               ("center the values", "subtract the mean"),
               _cv_parity, _cv_reference)


# ---------------------------------------------------------------- 37.10: the L2 penalty and its gradient

def _lam(a, b) -> str:
    num, den = _int(a), _int(b)
    if num <= 0 or den <= 1:
        raise NotApplicable(f"λ = {num}/{den} is not a positive fraction")
    return f"sympy.Rational({a.py}, {b.py})"


def _l2_sums(w, a, b) -> Prog:
    lam = _lam(a, b)
    v, line = _bound(w, "w")
    return Prog((line,), f"({lam} * sum(x ** 2 for x in {v}), [2 * {lam} * x for x in {v}])")


def _l2_matrix(w, a, b) -> Prog:
    lam = _lam(a, b)
    _ints(w)
    name = w.name or "w"
    return Prog((f"{name} = sympy.Matrix({w.ordered()})",),
                f"({lam} * {name}.dot({name}), list(2 * {lam} * {name}))")


def _l2_reference(w, a, b) -> str:
    xs, num, den = _ints(w), _int(a), _int(b)
    return _tuple_text([_ratio(num * sum(x * x for x in xs), den), _list_text([_ratio(2 * num * x, den) for x in xs])])


def _l2_parity(rng: random.Random) -> Case:
    w = [rng.randint(-6, 6) for _ in range(rng.randint(2, 3))]
    ld = rng.choice([2, 4, 10])
    q = _frame(rng, "Compute the L2 penalty λ|w|² and its gradient.", "Regularization", f"w={_qlist(w)}, λ=1/{ld}")
    k = len(w)
    return Case(q, f"l2_penalty_gradient(d1, n{k + 1}, n{k + 2})")


@register
def l2_penalty_gradient() -> Op:
    return _op("l2_penalty_gradient", (("w", T("Structure")), ("a", T("Int")), ("b", T("Int"))),
               T("Tuple[Rational, List[Rational]]"),
               (Emitter("λ·Σx² and [2λx] over the list", _l2_sums),
                Emitter("λ·w.dot(w) and 2λ·w on a sympy.Matrix", _l2_matrix)),
               "record",
               "the `L2 penalty` λ|w|² of a weight vector and `its gradient` 2λw, for λ = a/b, exact (37.10)",
               ("L2 penalty", "its gradient"),
               _l2_parity, _l2_reference)


# ---------------------------------------------------------------- 37.11: confusion-matrix metrics

def _counts(tp, fp, tn, fn) -> tuple:
    vals = [_int(x) for x in (tp, fp, tn, fn)]
    if any(v < 0 for v in vals):
        raise NotApplicable(f"a negative count in {vals}")
    if vals[0] == 0:
        raise NotApplicable("tp = 0: precision or recall may divide by 0, and F1 is 0/0 when fp = fn = 0")
    return tuple(x.py for x in (tp, fp, tn, fn))


def _cm_ratios(tp, fp, tn, fn) -> Prog:
    a, b, c, d = _counts(tp, fp, tn, fn)
    return Prog((), f"(sympy.Rational({a} + {c}, {a} + {b} + {c} + {d}), sympy.Rational({a}, {a} + {b}), "
                    f"sympy.Rational({a}, {a} + {d}), sympy.Rational(2 * {a}, 2 * {a} + {b} + {d}))")


def _cm_harmonic(tp, fp, tn, fn) -> Prog:
    a, b, c, d = _counts(tp, fp, tn, fn)
    return Prog((f"precision = sympy.Rational({a}, {a} + {b})", f"recall = sympy.Rational({a}, {a} + {d})"),
                f"(sympy.Rational({a} + {c}, {a} + {b} + {c} + {d}), precision, recall, "
                "2 * precision * recall / (precision + recall))")


def _cm_reference(tp, fp, tn, fn) -> str:
    """F1 from precision p = tp/(tp+fp) and recall r = tp/(tp+fn) cross-multiplied: 2pr/(p+r) with integer parts."""
    a, b, c, d = (_int(x) for x in (tp, fp, tn, fn))
    pn, pd, rn, rd = a, a + b, a, a + d
    return _tuple_text([_ratio(a + c, a + b + c + d), _ratio(pn, pd), _ratio(rn, rd),
                        _ratio(2 * pn * rn, pn * rd + rn * pd)])


def _cm_parity(rng: random.Random) -> Case:
    tp, fp, fn, tn = rng.randint(1, 12), rng.randint(0, 8), rng.randint(0, 8), rng.randint(0, 12)
    q = _frame(rng, "Compute accuracy, precision, recall, and F1.", "Confusion Matrix Metrics",
               f"tp={tp}, fp={fp}, tn={tn}, fn={fn}")
    return Case(q, "confusion_metrics(n1, n2, n3, n4)")


@register
def confusion_metrics() -> Op:
    return _op("confusion_metrics", (("tp", T("Int")), ("fp", T("Int")), ("tn", T("Int")), ("fn", T("Int"))),
               T("Tuple[Rational, Rational, Rational, Rational]"),
               (Emitter("the four ratios of the counts", _cm_ratios),
                Emitter("F1 as the harmonic mean of precision and recall", _cm_harmonic)),
               "record",
               "`accuracy, precision, recall, and F1` of a confusion matrix from tp, fp, tn, fn, exact, in that order "
               "(37.11)",
               ("accuracy, precision, recall, and F1",),
               _cm_parity, _cm_reference)


# ---------------------------------------------------------------- 37.12: normalize, then the label cross-entropy

def _label(w, k) -> int:
    ws, j = _ints(w, 1), _int(k)
    if not 0 <= j < len(ws):
        raise NotApplicable(f"the label {j} is not an index of w (0..{len(ws) - 1})")
    s = sum(ws)
    if s % ws[j] or (s // ws[j]) & (s // ws[j] - 1):
        raise NotApplicable(f"Σw / w_label = {s}/{ws[j]} is not a power of 2: −log₂ p_label is not an integer")
    return j


def _nce_log(w, k) -> Prog:
    _label(w, k)
    v, line = _bound(w, "w", 1)
    return Prog((line, f"p = [sympy.Rational(x, sum({v})) for x in {v}]"), f"(p, -sympy.log(p[{k.py}], 2))")


def _nce_matrix(w, k) -> Prog:
    _label(w, k)
    v, line = _bound(w, "w", 1)
    return Prog((line, f"p = list(sympy.Matrix({v}) / sum({v}))"), f"(p, sympy.log(1 / p[{k.py}], 2))")


def _nce_reference(w, k) -> str:
    """The cross-entropy as the bit length of the power of 2 Σw / w_k, less one."""
    ws, j = _ints(w, 1), _label(w, k)
    s = sum(ws)
    return _tuple_text([_list_text([_ratio(x, s) for x in ws]), str((s // ws[j]).bit_length() - 1)])


def _nce_parity(rng: random.Random) -> Case:
    """37.12: a dyadic distribution of 3 to 5 parts written as integer weights summing to a power of 2."""
    n = rng.randint(3, 5)
    p = [1]
    while len(p) < n:
        i = rng.randrange(len(p))
        p[i:i + 1] = [p[i] * 2, p[i] * 2]  # split a part in two halves (as exponents of the denominator)
    m = max(p)
    w = [m // x for x in p]
    label = rng.randrange(len(w))
    q = _frame(rng, "Assemble the normalized distribution p and the label cross-entropy.", "ML Math Assembly",
               f"w={_qtup(w)}, label={label}")
    return Case(q, f"normalize_cross_entropy(d1, n{len(w) + 1})")


@register
def normalize_cross_entropy() -> Op:
    return _op("normalize_cross_entropy", (("w", T("Structure")), ("k", T("Int"))),
               T("Tuple[List[Rational], Rational]"),
               (Emitter("-sympy.log(p[k], 2)", _nce_log),
                Emitter("sympy.log(1 / p[k], 2) on sympy.Matrix(w) / sum(w)", _nce_matrix)),
               "record",
               "the `normalized distribution` p = w/Σw and `the label cross-entropy` −log₂ p_label in bits, for a "
               "label probability that is a power of 2 (37.12)",
               ("normalized distribution", "the label cross-entropy"),
               _nce_parity, _nce_reference)
