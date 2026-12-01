"""
Minimal symbolic expression engine for algebraic rearrangement.

NOT a full CAS. This engine does exactly one thing: given an equation
expressed as a tree, isolate any target variable by walking the tree
and emitting inverse operations as scratchpad steps.

Design principles:
    - Precompute: trees and solve paths are built once at import time
    - Fast runtime: step emission is string formatting from cached paths
    - Extensible: new node types (integral, det, set ops) are just new classes
    - No sympy dependency

Node types:
    Var(name)       — a variable
    Const(symbol)   — a named constant (π, ℯ, g, etc.)
    Num(value)      — a numeric literal (2, 1/2, 4/3, etc.)
    Add(a, b)       — a + b
    Sub(a, b)       — a − b
    Mul(*args)      — product of N terms
    Div(num, den)   — num / den
    Pow(base, exp)  — base^exp (exp is usually Num)
    Eq(lhs, rhs)    — equation: lhs = rhs

Usage:
    >>> eq = Eq(Var("A"), Mul(Const("π"), Pow(Var("r"), Num(2))))
    >>> path = solve_for(eq, "r")
    >>> steps = emit_steps(path, {"A": "κ", "r": "α"})
    >>> # [("κ/π = α²", "divide"), ("α = √(κ/π)", "sqrt")]
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple, Union

from olympiad_data.core.symbol_spin import (
    SCRATCH_TIMES,
    SCRATCH_DIV,
    SCRATCH_MINUS,
    SCRATCH_PLUS,
)

__all__ = [
    "Var", "Const", "Num", "Add", "Sub", "Mul", "Div", "Pow", "Eq",
    "solve_for", "emit_steps", "SolveStep",
]


# =========================================================================
# Expression nodes
# =========================================================================

class Expr:
    """Base class for all expression nodes."""

    def contains(self, var_name: str) -> bool:
        """Check if this expression tree contains the named variable."""
        raise NotImplementedError

    def fmt(self, var_map: Dict[str, str]) -> str:
        """Format this expression with remapped variable names."""
        raise NotImplementedError


@dataclass(frozen=True)
class Var(Expr):
    name: str

    def contains(self, var_name: str) -> bool:
        return self.name == var_name

    def fmt(self, var_map: Dict[str, str]) -> str:
        return var_map.get(self.name, self.name)


@dataclass(frozen=True)
class Const(Expr):
    symbol: str

    def contains(self, var_name: str) -> bool:
        return False

    def fmt(self, var_map: Dict[str, str]) -> str:
        return self.symbol


@dataclass(frozen=True)
class Num(Expr):
    value: Union[int, float, str]

    def contains(self, var_name: str) -> bool:
        return False

    def fmt(self, var_map: Dict[str, str]) -> str:
        if isinstance(self.value, int):
            return f"{self.value:,}" if abs(self.value) >= 1000 else str(self.value)
        return str(self.value)


@dataclass(frozen=True)
class Add(Expr):
    left: Expr
    right: Expr

    def contains(self, var_name: str) -> bool:
        return self.left.contains(var_name) or self.right.contains(var_name)

    def fmt(self, var_map: Dict[str, str]) -> str:
        return f"{self.left.fmt(var_map)} {SCRATCH_PLUS} {self.right.fmt(var_map)}"


@dataclass(frozen=True)
class Sub(Expr):
    left: Expr
    right: Expr

    def contains(self, var_name: str) -> bool:
        return self.left.contains(var_name) or self.right.contains(var_name)

    def fmt(self, var_map: Dict[str, str]) -> str:
        return f"{self.left.fmt(var_map)} {SCRATCH_MINUS} {self.right.fmt(var_map)}"


@dataclass(frozen=True)
class Mul(Expr):
    factors: Tuple[Expr, ...]

    def __init__(self, *args: Expr):
        object.__setattr__(self, 'factors', tuple(args))

    def contains(self, var_name: str) -> bool:
        return any(f.contains(var_name) for f in self.factors)

    def fmt(self, var_map: Dict[str, str]) -> str:
        parts = []
        for f in self.factors:
            s = f.fmt(var_map)
            if isinstance(f, (Add, Sub)):
                s = f"({s})"
            parts.append(s)
        return SCRATCH_TIMES.join(parts) if len(parts) > 1 else parts[0]


@dataclass(frozen=True)
class Div(Expr):
    num: Expr
    den: Expr

    def contains(self, var_name: str) -> bool:
        return self.num.contains(var_name) or self.den.contains(var_name)

    def fmt(self, var_map: Dict[str, str]) -> str:
        n = self.num.fmt(var_map)
        d = self.den.fmt(var_map)
        if isinstance(self.num, (Add, Sub)):
            n = f"({n})"
        if isinstance(self.den, (Add, Sub, Mul)):
            d = f"({d})"
        return f"{n}/{d}"


@dataclass(frozen=True)
class Pow(Expr):
    base: Expr
    exp: Expr

    def contains(self, var_name: str) -> bool:
        return self.base.contains(var_name) or self.exp.contains(var_name)

    def fmt(self, var_map: Dict[str, str]) -> str:
        b = self.base.fmt(var_map)
        e = self.exp.fmt(var_map)
        if isinstance(self.base, (Add, Sub, Mul, Div)):
            b = f"({b})"
        return f"{b}^{{{e}}}" if len(e) > 1 else f"{b}²" if e == "2" else f"{b}³" if e == "3" else f"{b}^{e}"


@dataclass(frozen=True)
class Eq:
    lhs: Expr
    rhs: Expr


# =========================================================================
# Solve path: sequence of inverse operations to isolate target
# =========================================================================

@dataclass
class SolveStep:
    """One step in the rearrangement path.

    Attributes:
        op: The inverse operation name (e.g., "divide", "sqrt", "subtract")
        isolated: The expression for the target side after this step
        other_side: The expression for the other side after this step
    """
    op: str
    isolated: Expr
    other_side: Expr


def solve_for(eq: Eq, target: str) -> List[SolveStep]:
    """Derive the sequence of inverse operations to isolate `target`.

    Walks the expression tree from the side containing `target`,
    peeling off one operation at a time and applying the inverse
    to the other side.

    Returns a list of SolveSteps. The last step has `isolated = Var(target)`.
    """
    # Determine which side has the target
    # _peel(expr_with_target, accumulator, target)
    if eq.rhs.contains(target) and not eq.lhs.contains(target):
        return _peel(eq.rhs, eq.lhs, target)
    elif eq.lhs.contains(target) and not eq.rhs.contains(target):
        return _peel(eq.lhs, eq.rhs, target)
    elif isinstance(eq.lhs, Var) and eq.lhs.name == target:
        # Target IS the lhs — already isolated
        return [SolveStep("restate", Var(target), eq.rhs)]
    else:
        # Target on both sides — collect terms (handled separately)
        return _peel_both_sides(eq, target)


def _peel(expr: Expr, other: Expr, target: str) -> List[SolveStep]:
    """Peel operations off `expr` to isolate `target`, accumulating inverses on `other`.

    Each SolveStep records:
        isolated: what remains on the target side AFTER this operation
        other_side: what the other side looks like AFTER this operation
    """
    steps = []

    current_expr = expr
    current_other = other

    max_depth = 10
    for _ in range(max_depth):
        if isinstance(current_expr, Var) and current_expr.name == target:
            if steps:
                return steps
            return [SolveStep("restate", Var(target), current_other)]

        if isinstance(current_expr, Mul):
            target_factors = [f for f in current_expr.factors if f.contains(target)]
            other_factors = [f for f in current_expr.factors if not f.contains(target)]

            if not target_factors:
                break

            if other_factors:
                divisor = other_factors[0] if len(other_factors) == 1 else Mul(*other_factors)
                current_other = Div(current_other, divisor)

            current_expr = target_factors[0] if len(target_factors) == 1 else Mul(*target_factors)
            steps.append(SolveStep("divide", current_expr, current_other))

        elif isinstance(current_expr, Div):
            if current_expr.num.contains(target):
                current_other = Mul(current_other, current_expr.den)
                current_expr = current_expr.num
                steps.append(SolveStep("multiply", current_expr, current_other))
            else:
                current_other = Div(current_expr.num, current_other)
                current_expr = current_expr.den
                steps.append(SolveStep("cross_multiply", current_expr, current_other))

        elif isinstance(current_expr, Add):
            if current_expr.left.contains(target):
                current_other = Sub(current_other, current_expr.right)
                current_expr = current_expr.left
            else:
                current_other = Sub(current_other, current_expr.left)
                current_expr = current_expr.right
            steps.append(SolveStep("subtract", current_expr, current_other))

        elif isinstance(current_expr, Sub):
            if current_expr.left.contains(target):
                current_other = Add(current_other, current_expr.right)
                current_expr = current_expr.left
                steps.append(SolveStep("add", current_expr, current_other))
            else:
                current_other = Sub(current_expr.left, current_other)
                current_expr = current_expr.right
                steps.append(SolveStep("negate", current_expr, current_other))

        elif isinstance(current_expr, Pow):
            if current_expr.base.contains(target):
                exp = current_expr.exp
                if isinstance(exp, Num) and exp.value == 2:
                    current_other = _Sqrt(current_other)
                elif isinstance(exp, Num) and exp.value == 3:
                    current_other = _Cbrt(current_other)
                else:
                    current_other = _NthRoot(current_other, exp)
                current_expr = current_expr.base
                steps.append(SolveStep("sqrt" if isinstance(exp, Num) and exp.value == 2 else "root", current_expr, current_other))
            else:
                break

        else:
            break

    # Final: target should be isolated
    if isinstance(current_expr, Var) and current_expr.name == target:
        return steps

    # Couldn't fully isolate — return what we have
    steps.append(SolveStep("result", current_expr, current_other))
    return steps


def _peel_both_sides(eq: Eq, target: str) -> List[SolveStep]:
    """Handle target on both sides: collect, factor, divide."""
    # This is pattern 6.13.1 — defer to the caller
    return [SolveStep("both_sides", eq.lhs, eq.rhs)]


# =========================================================================
# Helper expression nodes for roots (formatting only)
# =========================================================================

@dataclass(frozen=True)
class _Sqrt(Expr):
    inner: Expr

    def contains(self, var_name: str) -> bool:
        return self.inner.contains(var_name)

    def fmt(self, var_map: Dict[str, str]) -> str:
        return f"√({self.inner.fmt(var_map)})"


@dataclass(frozen=True)
class _Cbrt(Expr):
    inner: Expr

    def contains(self, var_name: str) -> bool:
        return self.inner.contains(var_name)

    def fmt(self, var_map: Dict[str, str]) -> str:
        return f"∛({self.inner.fmt(var_map)})"


@dataclass(frozen=True)
class _NthRoot(Expr):
    inner: Expr
    n: Expr

    def contains(self, var_name: str) -> bool:
        return self.inner.contains(var_name)

    def fmt(self, var_map: Dict[str, str]) -> str:
        return f"({self.inner.fmt(var_map)})^(1/{self.n.fmt(var_map)})"


# =========================================================================
# Step emission: convert SolveSteps to scratchpad ReasoningSteps
# =========================================================================

def emit_steps(
    solve_path: List[SolveStep],
    var_map: Dict[str, str],
    target: str,
) -> Tuple[List[Tuple[str, str]], str]:
    """Convert solve path to (content, operation) pairs and final answer.

    Args:
        solve_path: From solve_for()
        var_map: Original var name → display symbol mapping
        target: Original target variable name

    Returns:
        (steps, answer) where steps are (content_string, op_name) pairs
        and answer is the final symbolic expression string.
    """
    target_sym = var_map.get(target, target)

    # Build step sequence showing progressive isolation
    # Each step shows: what's left on the target side = what's on the other side
    clean_steps = []
    for i, step in enumerate(solve_path):
        rhs_str = step.other_side.fmt(var_map)
        lhs_str = step.isolated.fmt(var_map)

        if isinstance(step.isolated, Var) and step.isolated.name == target:
            clean_steps.append((f"{target_sym} = {rhs_str}", step.op))
        else:
            clean_steps.append((f"{lhs_str} = {rhs_str}", step.op))

    answer = solve_path[-1].other_side.fmt(var_map) if solve_path else target_sym
    return clean_steps, answer


# =========================================================================
# Formula tree definitions
# =========================================================================

def build_formula_tree(formula_id: str, expression: str, var_names: Tuple[str, ...]) -> Optional[Eq]:
    """Build an expression tree from a formula bank entry.

    This maps the string-based formula expressions to proper tree nodes.
    Called once at precompute time.
    """
    # Look up in the registry of known formula structures
    tree = _FORMULA_TREES.get(formula_id)
    if tree is not None:
        return tree
    return None


# Registry of formula trees — built once, used forever
# Each maps formula_id to an Eq node
_FORMULA_TREES: Dict[str, Eq] = {}


def _register_trees():
    """Build all formula trees at module load time."""
    global _FORMULA_TREES

    # --- Geometry: Area ---
    _FORMULA_TREES["G1"] = Eq(Var("A"), Mul(Var("l"), Var("w")))
    _FORMULA_TREES["G2"] = Eq(Var("A"), Pow(Var("s"), Num(2)))
    _FORMULA_TREES["G3"] = Eq(Var("A"), Mul(Const("π"), Pow(Var("r"), Num(2))))
    _FORMULA_TREES["G4"] = Eq(Var("A"), Mul(Num("1/2"), Var("b"), Var("h")))
    _FORMULA_TREES["G5"] = Eq(Var("A"), Mul(Num("1/2"), Add(Var("a"), Var("b")), Var("h")))
    _FORMULA_TREES["G6"] = Eq(Var("A"), Mul(Num("1/2"), Var("d₁"), Var("d₂")))
    _FORMULA_TREES["G7"] = Eq(Var("A"), Mul(Const("π"), Var("a"), Var("b")))
    _FORMULA_TREES["G8"] = Eq(Var("A"), Mul(Num("1/2"), Var("a"), Var("p")))
    _FORMULA_TREES["G9"] = Eq(Var("A"), Div(Mul(Var("θ_val"), Pow(Var("r"), Num(2))), Num(2)))
    _FORMULA_TREES["G11"] = Eq(Var("A"), Mul(Num(4), Const("π"), Pow(Var("r"), Num(2))))
    _FORMULA_TREES["G12"] = Eq(Var("A"), Mul(Num(2), Const("π"), Var("r"), Add(Var("r"), Var("h"))))

    # --- Geometry: Perimeter ---
    _FORMULA_TREES["P1"] = Eq(Var("P"), Add(Mul(Num(2), Var("l")), Mul(Num(2), Var("w"))))
    _FORMULA_TREES["P2"] = Eq(Var("P"), Mul(Num(4), Var("s")))
    _FORMULA_TREES["P3"] = Eq(Var("C"), Mul(Num(2), Const("π"), Var("r")))
    _FORMULA_TREES["P4"] = Eq(Var("C"), Mul(Const("π"), Var("d")))
    _FORMULA_TREES["P5"] = Eq(Var("P"), Add(Add(Var("a"), Var("b")), Var("c")))

    # --- Geometry: Volume ---
    _FORMULA_TREES["V1"] = Eq(Var("V"), Mul(Var("l"), Var("w"), Var("h")))
    _FORMULA_TREES["V2"] = Eq(Var("V"), Pow(Var("s"), Num(3)))
    _FORMULA_TREES["V3"] = Eq(Var("V"), Mul(Const("π"), Pow(Var("r"), Num(2)), Var("h")))
    _FORMULA_TREES["V4"] = Eq(Var("V"), Mul(Num("1/3"), Const("π"), Pow(Var("r"), Num(2)), Var("h")))
    _FORMULA_TREES["V5"] = Eq(Var("V"), Mul(Num("4/3"), Const("π"), Pow(Var("r"), Num(3))))
    _FORMULA_TREES["V6"] = Eq(Var("V"), Mul(Num("1/3"), Var("B"), Var("h")))
    _FORMULA_TREES["V7"] = Eq(Var("V"), Mul(Var("B"), Var("h")))
    _FORMULA_TREES["V9"] = Eq(Var("V"), Mul(Num("1/3"), Pow(Var("s"), Num(2)), Var("h")))
    _FORMULA_TREES["V10"] = Eq(Var("V"), Mul(Num("2/3"), Const("π"), Pow(Var("r"), Num(3))))

    # --- Physics: Kinematics ---
    _FORMULA_TREES["K1"] = Eq(Var("d"), Mul(Var("v"), Var("t")))
    _FORMULA_TREES["K2"] = Eq(Var("v"), Add(Var("v₀"), Mul(Var("a"), Var("t"))))
    _FORMULA_TREES["K3"] = Eq(Var("d"), Add(Mul(Var("v₀"), Var("t")), Mul(Num("1/2"), Var("a"), Pow(Var("t"), Num(2)))))
    _FORMULA_TREES["K5"] = Eq(Var("d"), Mul(Num("1/2"), Add(Var("v₀"), Var("v")), Var("t")))
    _FORMULA_TREES["K6"] = Eq(Var("v"), Div(Var("d"), Var("t")))
    _FORMULA_TREES["K7"] = Eq(Var("a"), Div(Sub(Var("v"), Var("v₀")), Var("t")))

    # --- Physics: Forces ---
    _FORMULA_TREES["F1"] = Eq(Var("F"), Mul(Var("m"), Var("a")))
    _FORMULA_TREES["F2"] = Eq(Var("W"), Mul(Var("F"), Var("d")))
    _FORMULA_TREES["F3"] = Eq(Var("KE"), Mul(Num("1/2"), Var("m"), Pow(Var("v"), Num(2))))
    _FORMULA_TREES["F4"] = Eq(Var("PE"), Mul(Var("m"), Var("g"), Var("h")))
    _FORMULA_TREES["F5"] = Eq(Var("P"), Div(Var("W"), Var("t")))
    _FORMULA_TREES["F6"] = Eq(Var("p"), Mul(Var("m"), Var("v")))
    _FORMULA_TREES["F7"] = Eq(Var("F"), Mul(Var("k"), Var("x")))
    _FORMULA_TREES["F9"] = Eq(Var("τ"), Mul(Var("F"), Var("d")))
    _FORMULA_TREES["F10"] = Eq(Var("F"), Mul(Var("μ"), Var("N")))

    # --- Physics: Electricity ---
    _FORMULA_TREES["E1"] = Eq(Var("V"), Mul(Var("I"), Var("R")))
    _FORMULA_TREES["E2"] = Eq(Var("P"), Mul(Var("I"), Var("V")))
    _FORMULA_TREES["E3"] = Eq(Var("P"), Mul(Pow(Var("I"), Num(2)), Var("R")))
    _FORMULA_TREES["E4"] = Eq(Var("E"), Mul(Var("q"), Var("V")))
    _FORMULA_TREES["E6"] = Eq(Var("v"), Mul(Var("f"), Var("λ")))
    _FORMULA_TREES["E7"] = Eq(Var("T"), Div(Num(1), Var("f")))

    # --- Physics: Thermo ---
    _FORMULA_TREES["T2"] = Eq(Var("Q"), Mul(Var("m"), Var("c"), Var("ΔT")))
    _FORMULA_TREES["T5"] = Eq(Var("ΔS"), Div(Var("Q"), Var("T")))

    # --- Finance ---
    _FORMULA_TREES["$1"] = Eq(Var("I"), Mul(Var("P"), Var("r"), Var("t")))
    _FORMULA_TREES["$4"] = Eq(Var("d"), Mul(Var("r"), Var("t")))

    # --- Statistics ---
    _FORMULA_TREES["S1"] = Eq(Var("z"), Div(Sub(Var("x"), Var("μ_val")), Var("σ_val")))
    _FORMULA_TREES["S3"] = Eq(Var("CV"), Div(Var("σ_val"), Var("μ_val")))

    # --- Trigonometry ---
    _FORMULA_TREES["TR4"] = Eq(Add(Pow(Var("a"), Num(2)), Pow(Var("b"), Num(2))), Pow(Var("c"), Num(2)))

    # --- Misc ---
    _FORMULA_TREES["M2"] = Eq(Var("y"), Add(Mul(Var("m"), Var("x")), Var("b")))
    _FORMULA_TREES["M6"] = Eq(Var("aₙ"), Add(Var("a₁"), Mul(Sub(Var("n"), Num(1)), Var("d"))))


# Build trees at import time
_register_trees()


# =========================================================================
# Precomputed solve paths for all (formula, target) pairs
# =========================================================================

_SOLVE_CACHE: Dict[Tuple[str, str], List[SolveStep]] = {}


def precompute_all():
    """Precompute solve paths for every (formula_id, target_variable) pair."""
    from olympiad_data.generators.algebra.formula_bank import FORMULA_BANK

    for formula in FORMULA_BANK:
        tree = _FORMULA_TREES.get(formula.formula_id)
        if tree is None:
            continue
        for target_idx in formula.solve_difficulty:
            target_name = formula.var_names[target_idx]
            key = (formula.formula_id, target_name)
            if key not in _SOLVE_CACHE:
                try:
                    path = solve_for(tree, target_name)
                    _SOLVE_CACHE[key] = path
                except Exception:
                    pass


def get_cached_path(formula_id: str, target_name: str) -> Optional[List[SolveStep]]:
    """Get precomputed solve path, computing on first access if needed."""
    key = (formula_id, target_name)
    if key not in _SOLVE_CACHE:
        precompute_all()
    return _SOLVE_CACHE.get(key)


# Precompute on import
precompute_all()
