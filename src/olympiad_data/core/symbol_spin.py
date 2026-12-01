"""Symbol spinning for LaTeX/UTF-8/ASCII variation.

IMPORTANT: Scratchpad reasoning steps use FIXED symbols (no variation).
Only question templates should use spin_* functions for variation.
"""
import random
from typing import Optional, Union

from olympiad_data.core.text_norm import RENDER_MINUS

# Fixed UTF-8 symbols for scratchpad (NO VARIATION)
# These ensure consistent notation in reasoning steps
SCRATCH_TIMES = "×"  # Multiplication
SCRATCH_DIV = "÷"    # Division
# Canonical definition lives in core/text_norm.py::RENDER_MINUS -- this is a
# re-export so existing importers of SCRATCH_MINUS keep working unchanged.
SCRATCH_MINUS = RENDER_MINUS  # Minus (proper UTF-8, not hyphen)
SCRATCH_PLUS = "+"   # Plus
SCRATCH_EQUALS = "=" # Equals
SCRATCH_ARROW = "→"  # Arrow for transformations
SCRATCH_LFLOOR = "⌊"  # Floor brackets: the quotient digit of long division
SCRATCH_RFLOOR = "⌋"


def long_division_digit_line(current: str, divisor: str, digit: int, product: str, remainder: str) -> str:
    """One long-division digit step, every clause true as written.

    ``$⌊22 ÷ 7⌋ = 3$, $7 × 3 = 21$, $22 − 21 = 1$``. The quotient digit is the
    FLOOR of the partial dividend over the divisor; ``$22 ÷ 7 = 3$`` stated a
    false equation in every non-exact step of bands 2 and 4 (Q-DSL W1,
    2026-11-06). The arguments are the already formatted numbers.
    """
    return (
        f"${SCRATCH_LFLOOR}{current} {SCRATCH_DIV} {divisor}{SCRATCH_RFLOOR} = {digit}$, "
        f"${divisor} {SCRATCH_TIMES} {digit} = {product}$, "
        f"${current} {SCRATCH_MINUS} {product} = {remainder}$"
    )

# Number theory / algebra scratchpad symbols (LaTeX — no bare English)
SCRATCH_GCD = "\\gcd"                  # Greatest common divisor
SCRATCH_LCM = "\\operatorname{lcm}"   # Least common multiple
SCRATCH_MOD = "\\bmod"                 # Modular arithmetic
SCRATCH_EQUIV = "≡"  # Congruence / equivalence (UTF-8)
SCRATCH_NMID = "∤"   # Does not divide (UTF-8)
SCRATCH_MID = "∣"    # Divides (UTF-8)

# Geometry scratchpad symbols
SCRATCH_DEGREE = "°"  # Degree symbol
SCRATCH_ANGLE = "∠"   # Angle symbol
SCRATCH_PI = "π"      # Pi
SCRATCH_TRIANGLE = "△" # Triangle

# Comparison scratchpad symbols (UTF-8)
SCRATCH_LT = "<"      # Less than
SCRATCH_GT = ">"      # Greater than
SCRATCH_LE = "≤"      # Less than or equal
SCRATCH_GE = "≥"      # Greater than or equal
SCRATCH_EQ = "="      # Equal
SCRATCH_NE = "≠"      # Not equal

# Symbol variant mappings (for question variation only)
SYMBOL_VARIANTS = {
    # Arithmetic symbols
    'plus': ['+', r'\+'],
    'minus': ['-', r'\-', '−'],  # hyphen, escaped hyphen, proper minus
    'times': [r'\times', '×', '*'],
    'div': [r'\div', '÷', '/'],
    'cdot': [r'\cdot', '·', '*'],
    'pm': [r'\pm', '±', '+/-'],
    'to': [r'\to', '→', '->'],
    'approx': [r'\approx', '≈', '~'],
    'frac': [r'\frac', None],  # None means use inline a/b format
    # Algebra symbols
    'sqrt': [r'\sqrt', '√', 'sqrt'],
    # Number theory symbols
    'gcd': [r'\gcd', 'gcd', 'GCD'],
    'mod': [r'\mod', 'mod'],
    'pmod': [r'\pmod', 'mod'],
    'equiv': [r'\equiv', '≡', '==='],
    'nmid': [r'\nmid', '∤', 'nmid'],
    # Geometry symbols
    'circ': [r'^\circ', '°', ' degrees'],
    'angle': [r'\angle', '∠', 'angle '],
    'pi': [r'\pi', 'π', 'pi'],
    'triangle': [r'\triangle', '△', 'triangle '],
    # Combinatorics (binom has special handling - see spin_binom)
    'binom': [r'\binom', 'C', 'nCr'],
    # Comparison operators
    'lt': ['<', r'\lt'],
    'gt': ['>', r'\gt'],
    'le': ['≤', r'\leq', '<='],
    'ge': ['≥', r'\geq', '>='],
    'eq': ['=', '=='],
    'ne': ['≠', r'\neq', '!='],
}


def spin_symbol(symbol_type: str, rng: Optional[random.Random] = None) -> str:
    """Return a random variant of the given symbol type."""
    if rng is None:
        rng = random.Random()
    variants = SYMBOL_VARIANTS.get(symbol_type, [symbol_type])
    return rng.choice(variants)


def spin_plus(rng: Optional[random.Random] = None) -> str:
    """Return a random addition symbol variant."""
    return spin_symbol('plus', rng)


def spin_minus(rng: Optional[random.Random] = None) -> str:
    """Return a random subtraction symbol variant."""
    return spin_symbol('minus', rng)


def spin_times(rng: Optional[random.Random] = None) -> str:
    """Return a random multiplication symbol variant."""
    return spin_symbol('times', rng)


def spin_div(rng: Optional[random.Random] = None) -> str:
    """Return a random division symbol variant."""
    return spin_symbol('div', rng)


def spin_div_between(
    lhs: str, rhs: str, rng: Optional[random.Random] = None
) -> str:
    """A division operator that cannot be confused with a fraction bar.

    `SYMBOL_VARIANTS['div']` offers `/`, and `spin_frac`'s inline form is `n/d`.
    Drawing both at once renders `2/8 / 2/7`, where the only thing separating
    the fraction bars from the operator is whitespace. Measured 2026-08-01:
    **1.59% of band-3 fraction questions**, concentrated in 3.5.

    That is not merely ugly, it CONTRADICTS a neighbouring band. Bands 2 and 4
    teach `/` as a left-to-right binary operator, so `2/8/2/7` evaluates as
    `((2÷8)÷2)÷7`. Band 3.5 needs the same glyph read as `(2/8) ÷ (2/7)`. Same
    surface, two incompatible conventions, both in the corpus -- so the operand
    VALUES stop being a function of the question surface, and the stage is
    learnable only because it is homogeneous enough to memorise the convention.

    Use this instead of `spin_div` whenever an operand may render as a bare
    `n/d`. `\\div` and `÷` stay in rotation, so question diversity is unchanged
    except on the draws that would have been ambiguous.
    """
    if rng is None:
        rng = random.Random()
    slash_in_operand = "/" in str(lhs) or "/" in str(rhs)
    variants = SYMBOL_VARIANTS["div"]
    if slash_in_operand:
        variants = [v for v in variants if v != "/"]
    return rng.choice(variants)


def spin_frac(num: Union[int, str], den: Union[int, str], rng: Optional[random.Random] = None) -> str:
    """Return fraction in random format: \\frac{n}{d} or n/d"""
    if rng is None:
        rng = random.Random()
    if rng.choice([True, False]):
        return rf'\frac{{{num}}}{{{den}}}'
    else:
        return f'{num}/{den}'


def spin_sqrt(content: str, rng: Optional[random.Random] = None) -> str:
    """Return sqrt in random format."""
    if rng is None:
        rng = random.Random()
    variant = rng.choice([r'\sqrt', '√', 'sqrt'])
    if variant == r'\sqrt':
        return rf'\sqrt{{{content}}}'
    elif variant == '√':
        return f'√({content})'
    else:
        return f'sqrt({content})'


def spin_gcd(rng: Optional[random.Random] = None) -> str:
    """Return a random gcd symbol variant."""
    return spin_symbol('gcd', rng)


def spin_equiv(rng: Optional[random.Random] = None) -> str:
    """Return a random equivalence symbol variant."""
    return spin_symbol('equiv', rng)


def spin_mod(rng: Optional[random.Random] = None) -> str:
    """Return a random mod symbol variant."""
    return spin_symbol('mod', rng)


def spin_pmod(rng: Optional[random.Random] = None) -> str:
    """Return a random pmod symbol variant."""
    return spin_symbol('pmod', rng)


def spin_cdot(rng: Optional[random.Random] = None) -> str:
    """Return a random center dot (multiplication) symbol variant."""
    return spin_symbol('cdot', rng)


def spin_pm(rng: Optional[random.Random] = None) -> str:
    """Return a random plus-minus symbol variant."""
    return spin_symbol('pm', rng)


def spin_degree(rng: Optional[random.Random] = None) -> str:
    """Return degree symbol variant."""
    return spin_symbol('circ', rng)


def spin_angle(rng: Optional[random.Random] = None) -> str:
    """Return angle symbol variant."""
    return spin_symbol('angle', rng)


def spin_pi(rng: Optional[random.Random] = None) -> str:
    """Return pi symbol variant."""
    return spin_symbol('pi', rng)


def spin_triangle(rng: Optional[random.Random] = None) -> str:
    """Return triangle symbol variant."""
    return spin_symbol('triangle', rng)


def spin_binom(n: int, k: int, rng: Optional[random.Random] = None) -> str:
    """Return binomial in random format.

    Formats:
    - \\binom{n}{k} (LaTeX)
    - C(n,k) (functional)
    - nCk (infix)
    """
    if rng is None:
        rng = random.Random()
    variant = rng.choice(['binom', 'C', 'nCr'])
    if variant == 'binom':
        return rf'\binom{{{n}}}{{{k}}}'
    elif variant == 'C':
        return f'C({n},{k})'
    else:
        return f'{n}C{k}'


# =============================================================================
# Comparison operator spinners
# =============================================================================

def spin_lt(rng: Optional[random.Random] = None) -> str:
    """Return less-than symbol variant: < or \\lt"""
    return spin_symbol('lt', rng)


def spin_gt(rng: Optional[random.Random] = None) -> str:
    """Return greater-than symbol variant: > or \\gt"""
    return spin_symbol('gt', rng)


def spin_le(rng: Optional[random.Random] = None) -> str:
    """Return less-than-or-equal symbol variant: ≤, \\leq, or <="""
    return spin_symbol('le', rng)


def spin_ge(rng: Optional[random.Random] = None) -> str:
    """Return greater-than-or-equal symbol variant: ≥, \\geq, or >="""
    return spin_symbol('ge', rng)


def spin_eq(rng: Optional[random.Random] = None) -> str:
    """Return equality symbol variant: = or =="""
    return spin_symbol('eq', rng)


def spin_ne(rng: Optional[random.Random] = None) -> str:
    """Return not-equal symbol variant: ≠, \\neq, or !="""
    return spin_symbol('ne', rng)


def spin_comparison(rng: Optional[random.Random] = None) -> tuple:
    """Return a random comparison operator and its spin variant.

    Returns:
        Tuple of (op_key, display_symbol) where op_key is one of:
        'lt', 'gt', 'le', 'ge', 'eq', 'ne'
    """
    if rng is None:
        rng = random.Random()
    op_key = rng.choice(['lt', 'gt', 'le', 'ge', 'eq', 'ne'])
    display = spin_symbol(op_key, rng)
    return op_key, display
