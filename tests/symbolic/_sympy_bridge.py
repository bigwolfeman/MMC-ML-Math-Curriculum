"""Expr → sympy converter, used ONLY in tests as an independent offline
oracle (sympy is disqualified from the generation path by the performance
contract)."""

from __future__ import annotations

import sympy as sp

from olympiad_data.symbolic.expr import ADD, CONST, FUN, MUL, NUM, POW, VAR, Expr

_FUN_MAP = {
    "sin": sp.sin, "cos": sp.cos, "tan": sp.tan,
    "sec": sp.sec, "csc": sp.csc, "cot": sp.cot,
    "arcsin": sp.asin, "arccos": sp.acos, "arctan": sp.atan,
    "sinh": sp.sinh, "cosh": sp.cosh, "tanh": sp.tanh,
    "ln": sp.log, "abs": sp.Abs, "fact": sp.factorial,
    "floor": sp.floor, "ceil": sp.ceiling,
}


def to_sympy(e: Expr):
    op = e[0]
    if op == NUM:
        return sp.Rational(e[1], e[2])
    if op == VAR:
        return sp.Symbol(e[1])
    if op == CONST:
        return sp.pi if e[1] == "π" else sp.E
    if op == ADD:
        return sp.Add(*[to_sympy(t) for t in e[1:]])
    if op == MUL:
        return sp.Mul(*[to_sympy(f) for f in e[1:]])
    if op == POW:
        return sp.Pow(to_sympy(e[1]), to_sympy(e[2]))
    name = e[1]
    if name == "log":
        return sp.log(to_sympy(e[3]), to_sympy(e[2]))
    return _FUN_MAP[name](*[to_sympy(a) for a in e[2:]])


def sym_equal(a: Expr, b_sympy) -> bool:
    """Exact symbolic equality via sympy simplification."""
    return sp.simplify(to_sympy(a) - b_sympy) == 0


def sym_equal_mod_abs(a: Expr, b_sympy) -> bool:
    """Equality with ln|u| read as ln u — antiderivatives involving log
    moduli match sympy's branch-free log up to the modulus, and sympy's
    complex-domain Abs derivative otherwise drowns the comparison."""
    stripped = to_sympy(a).replace(sp.Abs, lambda arg: arg)
    return sp.simplify(stripped - b_sympy) == 0
