"""Shared notation primitives for rendering derivation lines.

Every trace renderer needs the same three things: one canonical minus glyph, a
number formatter that never leaks float artefacts, and a signed-term formatter
for building sums. These live here rather than in any one renderer module so a
second consumer cannot quietly drift from the first -- the corpus previously
mixed U+2212 and ASCII '-' *inside a single line* (``p²−2q=-1²−2·3``), which is
two tokens for one concept and pure noise under the project's
signal-to-noise theory.

Consumers: ``verified_goal_steps`` and its ``_c1.._c4`` renderer modules
(bands 71-84 ``checks`` ops) and ``verified_goal_leaf_steps`` (bands 58-62
leaf ops). The sum/product chain helpers (``sum_chain``, ``product_chain``)
are the one code path that writes a rational sum one operation per ``=``;
77.6 and 80.7 both render through them (2026-09-04).
"""
from __future__ import annotations

import math
from fractions import Fraction

from olympiad_data.core.text_norm import RENDER_MINUS

__all__ = [
    "MINUS", "num", "signed", "paren", "paren_divisor",
    "eq_chain", "signed_sum", "lcd_terms", "lcd_sum", "over", "sum_links", "sum_chain",
    "product_chain",
]

# Canonical definition lives in core/text_norm.py::RENDER_MINUS -- this is a
# re-export so the 11+ existing importers of `MINUS` keep working unchanged.
# U+2212 MINUS SIGN. One glyph, everywhere, in every rendered line.
MINUS = RENDER_MINUS


def num(value) -> str:
    """Render a number with the canonical minus glyph and no float artefacts."""
    if isinstance(value, Fraction):
        value = value if value.denominator != 1 else value.numerator
    if isinstance(value, Fraction):
        s = f"{value.numerator}/{value.denominator}"
    else:
        s = str(value)
    return s.replace("-", MINUS)


def signed(value) -> str:
    """Render as an explicitly signed term for use inside a sum: ``+3`` / ``−3``."""
    rendered = num(value)
    return rendered if rendered.startswith(MINUS) else f"+{rendered}"


def paren(value) -> str:
    """Parenthesise only when the sign would otherwise fuse with a neighbour.

    ``5−(−3)`` is readable; ``5−−3`` is not, and teaches a token sequence that
    appears nowhere in real mathematics.
    """
    rendered = num(value)
    return f"({rendered})" if rendered.startswith(MINUS) else rendered


def paren_divisor(value) -> str:
    """Bracket a value written after ``/`` when it is negative or a fraction.

    ``/`` is read left to right, so ``(1/25)/3/2`` is ``1/150``, not
    ``(1/25)/(3/2)``. A divisor that is itself a fraction must carry brackets or
    the line states a false value (Q-DSL W1, 2026-11-06).
    """
    rendered = num(value)
    return f"({rendered})" if rendered.startswith(MINUS) or "/" in rendered else rendered


def eq_chain(*parts: str) -> str:
    """``a=b=c`` with consecutive duplicates collapsed.

    A one-term sum renders identically to its own total (``μ(A)=4=4``), and a
    reduction that changes nothing repeats its neighbour. A repeated link is a
    line that teaches nothing, so it is dropped.
    """
    out = [parts[0]]
    for part in parts[1:]:
        if part != out[-1]:
            out.append(part)
    return "=".join(out)


def signed_sum(values) -> str:
    """``343/32+147/16−7+2``: a term list written as a signed sum."""
    values = list(values)
    if not values:
        return "0"
    return "".join(num(v) if i == 0 else signed(v) for i, v in enumerate(values))


def lcd_terms(values) -> tuple[int, list[int]]:
    """The least common denominator and every term's numerator over it."""
    values = list(values)
    lcd = 1
    for v in values:
        lcd = lcd * v.denominator // math.gcd(lcd, v.denominator)
    return lcd, [v.numerator * (lcd // v.denominator) for v in values]


def lcd_sum(values) -> str | None:
    """``343/32+294/32−224/32+64/32``: the terms over their common denominator.

    None when every term already sits over that denominator, where the step
    would restate the term list. The sum of a term list over mixed
    denominators was the one fused step the live d512 run kept getting wrong
    on 77.6 (2026-09-03: 481/32 for 343/32+147/16−7+2, i.e. −7→−220/32
    instead of −224/32) and again on 80.7 (2026-09-04: 107/16 for
    9/32−5/32+25/8+15/4, which is 7). Scaling each term is its own step; the
    numerator sum is then a signed integer sum, which stages 0-2 taught.
    """
    values = list(values)
    lcd, scaled = lcd_terms(values)
    if all(v.denominator == lcd for v in values):
        return None
    return "".join((num(n) if i == 0 else signed(n)) + f"/{lcd}" for i, n in enumerate(scaled))


def over(numerator: int, denominator: int) -> str:
    """``−20/4`` unreduced, the sign on the numerator; ``−20`` when d=1."""
    text = num(Fraction(numerator))
    return text if denominator == 1 else f"{text}/{denominator}"


def signed_over(numerator: int, denominator: int) -> str:
    """``over`` as a signed term inside a sum: ``+8/3`` / ``−4/3`` / ``+0``."""
    text = over(numerator, denominator)
    return text if text.startswith(MINUS) else f"+{text}"


def weighted_sum_links(pairs, terms: str | None = None) -> list[str]:
    """The links of Σaᵢ·bᵢ, one operation apart: the term list, every product
    written unreduced (``8/3−4/3``), then the sum of those products.

    When the raw products already share a denominator the numerators are
    summed straight over it (``4/2+4/2=8/2=4``); otherwise every product is
    scaled to the common denominator of the raw products first
    (``64/2+49/2−225/4=128/4+98/4−225/4=1/4``). The
    moment lines of 83.1/83.8 (``E[xy]=4·2/3+(−4)·1/3``) fused all of this
    into one ``=`` until 2026-09-05. ``terms`` overrides the rendered term
    list when the caller writes it (a mean correction ``−μₓ·μᵧ`` is a
    product too, but reads better with its sign in front).
    """
    pairs = [(Fraction(a), Fraction(b)) for a, b in pairs]
    if terms is None:
        terms = "+".join(f"{paren(a)}·{paren(b)}" for a, b in pairs)
    raws = [(a.numerator * b.numerator, a.denominator * b.denominator) for a, b in pairs]
    raw_link = "".join(over(n, d) if i == 0 else signed_over(n, d) for i, (n, d) in enumerate(raws))
    total = sum((a * b for a, b in pairs), Fraction(0))
    lcd = 1
    for _, d in raws:
        lcd = lcd * d // math.gcd(lcd, d)
    scaled = [n * (lcd // d) for n, d in raws]
    links = [terms, raw_link]
    if any(d != lcd for _, d in raws):
        # Scale straight from the raw products (one operation per term); the
        # products are NOT reduced first, which would only undo itself here.
        links.append("".join(over(n, lcd) if i == 0 else signed_over(n, lcd) for i, n in enumerate(scaled)))
    links.append(over(sum(scaled), lcd))
    links.append(num(total))
    return links


def sum_links(values) -> list[str]:
    """The links of a sum, one operation apart, duplicates not yet collapsed:
    term list, terms over their common denominator, unreduced numerator sum,
    reduced total."""
    values = list(values)
    lcd, scaled = lcd_terms(values)
    terms = signed_sum(values)
    return [terms, lcd_sum(values) or terms, over(sum(scaled), lcd), num(sum(values, Fraction(0)))]


def sum_chain(values, *lead: str) -> str:
    """``9/32−5/32+25/8+15/4=9/32−5/32+100/32+120/32=224/32=7``.

    One ``=`` per operation: the term list, the terms over their common
    denominator (skipped when they already share it), the unreduced
    numerator sum, the reduced total. Integer term lists collapse to
    ``4+2=6``. ``lead`` links go in front (a substituted form such as
    ``2·4²−4−5``) and collapse too when they equal the term list.
    """
    return eq_chain(*lead, *sum_links(values))


def product_chain(a: Fraction, b: Fraction) -> str:
    """``50/16=25/8``: the raw numerator and denominator products, then the
    reduced value. ``9/32`` alone when nothing reduces; ``8/2=4`` for a
    product that lands on an integer."""
    raw_n, raw_d = a.numerator * b.numerator, a.denominator * b.denominator
    return eq_chain(over(raw_n, raw_d), num(a * b))
