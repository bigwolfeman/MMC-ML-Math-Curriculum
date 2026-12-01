"""
Formula substitution generators for Stage 5.9.

Numeric evaluation of real-world formulas — plug in values and compute.
Builds on 5.1 (variable substitution) but with multi-variable formulas
from geometry, physics, finance, etc.

Stages:
    5.9.1: Geometry formulas (A=lw, P=2l+2w, V=lwh, etc.)
    5.9.2: Physics formulas (F=ma, d=vt, W=Fd, etc.)
    5.9.3: Formulas with constants. π and φ stay symbols, so the answer is
           exact (A=πr² at r=10 is 100π; a/b=φ at b=99 is a=99φ; maintainer
           2026-10-05); g and √3 are given values (g = 9.8, √3 = 1.73)
    5.9.4: Multi-step formulas (3+ operations, e.g., KE=½mv²)

All scratchpads are pure symbols. No NLP.
"""

from __future__ import annotations

import math
import random
from fractions import Fraction
from typing import Callable, Dict, List, Tuple

from olympiad_data.core.types import Domain, ReasoningStep
from olympiad_data.generators.base import Problem, ProblemGenerator
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.symbol_spin import (
    SCRATCH_TIMES,
    SCRATCH_PLUS,
    SCRATCH_MINUS,
    SCRATCH_EQUALS,
    SCRATCH_ARROW,
)

__all__ = [
    "FormulaSubGeometryGenerator",
    "FormulaSubPhysicsGenerator",
    "FormulaSubPiGenerator",
    "FormulaSubMultiStepGenerator",
]


def _fmt(n) -> str:
    if isinstance(n, float):
        if n == int(n):
            n = int(n)
        else:
            s = f"{abs(n):,.2f}".rstrip('0').rstrip('.')
            return f"{SCRATCH_MINUS}{s}" if n < 0 else s
    if n < 0:
        return f"{SCRATCH_MINUS}{abs(n):,}"
    return f"{n:,}"


def _coef_symbol(coef, symbol: str) -> str:
    """An exact multiple of a constant symbol: `100π`, `10,000π`, `π` for 1, `32π/3` for a fraction."""
    coef = Fraction(coef)
    head = "" if coef.numerator == 1 else _fmt(coef.numerator)
    return f"{head}{symbol}" if coef.denominator == 1 else f"{head}{symbol}/{_fmt(coef.denominator)}"


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=f"${content}$", operation=operation)


class _FormulaSubBase(ProblemGenerator):
    def generate_reasoning(self, problem_data):
        return ()


# =========================================================================
# Formula templates: each is (display, compute_fn, var_names, val_ranges)
# display uses {var_name} placeholders
# compute_fn takes a dict of var->value, returns result
# =========================================================================

_GEOMETRY_FORMULAS = [
    {
        "display": "{A} = {l}{w}",
        "formula_display": "{A} = {l} {TIMES} {w}",
        "vars": ("A", "l", "w"),
        "target": "A",
        "compute": lambda v: v["l"] * v["w"],
        "ranges": {"l": (2, 50), "w": (2, 50)},
    },
    {
        "display": "{P} = 2{l} + 2{w}",
        "formula_display": "{P} = 2 {TIMES} {l} + 2 {TIMES} {w}",
        "vars": ("P", "l", "w"),
        "target": "P",
        "compute": lambda v: 2 * v["l"] + 2 * v["w"],
        "ranges": {"l": (1, 99), "w": (1, 99)},
    },
    {
        "display": "{V} = {l}{w}{h}",
        "formula_display": "{V} = {l} {TIMES} {w} {TIMES} {h}",
        "vars": ("V", "l", "w", "h"),
        "target": "V",
        "compute": lambda v: v["l"] * v["w"] * v["h"],
        "ranges": {"l": (2, 20), "w": (2, 20), "h": (2, 20)},
    },
    {
        "display": "{A} = (1/2){b}{h}",
        "formula_display": "{A} = (1/2) {TIMES} {b} {TIMES} {h}",
        "vars": ("A", "b", "h"),
        "target": "A",
        "compute": lambda v: v["b"] * v["h"] / 2,
        "ranges": {"b": (2, 40), "h": (2, 40)},
    },
    {
        "display": "{P} = 4{s}",
        "formula_display": "{P} = 4 {TIMES} {s}",
        "vars": ("P", "s"),
        "target": "P",
        "compute": lambda v: 4 * v["s"],
        "ranges": {"s": (1, 99)},
    },
    {
        "display": "{A} = {s}²",
        "formula_display": "{A} = {s}²",
        "vars": ("A", "s"),
        "target": "A",
        "compute": lambda v: v["s"] ** 2,
        "ranges": {"s": (2, 30)},
    },
    {
        "display": "{P} = {a} + {b} + {c}",
        "formula_display": "{P} = {a} + {b} + {c}",
        "vars": ("P", "a", "b", "c"),
        "target": "P",
        "compute": lambda v: v["a"] + v["b"] + v["c"],
        "ranges": {"a": (3, 50), "b": (3, 50), "c": (3, 50)},
    },
    {
        "display": "{A} = (1/2)({a} + {b}){h}",
        "formula_display": "{A} = (1/2) {TIMES} ({a} + {b}) {TIMES} {h}",
        "vars": ("A", "a", "b", "h"),
        "target": "A",
        "compute": lambda v: (v["a"] + v["b"]) * v["h"] / 2,
        "ranges": {"a": (3, 30), "b": (3, 30), "h": (2, 20)},
    },
]

_PHYSICS_FORMULAS = [
    {
        "display": "{F} = {m}{a}",
        "formula_display": "{F} = {m} {TIMES} {a}",
        "vars": ("F", "m", "a"),
        "target": "F",
        "compute": lambda v: v["m"] * v["a"],
        "ranges": {"m": (1, 50), "a": (1, 20)},
    },
    {
        "display": "{d} = {v}{t}",
        "formula_display": "{d} = {v} {TIMES} {t}",
        "vars": ("d", "v", "t"),
        "target": "d",
        "compute": lambda v: v["v"] * v["t"],
        "ranges": {"v": (5, 100), "t": (1, 30)},
    },
    {
        "display": "{W} = {F}{d}",
        "formula_display": "{W} = {F} {TIMES} {d}",
        "vars": ("W", "F", "d"),
        "target": "W",
        "compute": lambda v: v["F"] * v["d"],
        "ranges": {"F": (5, 100), "d": (1, 50)},
    },
    {
        "display": "{p} = {m}{v}",
        "formula_display": "{p} = {m} {TIMES} {v}",
        "vars": ("p", "m", "v"),
        "target": "p",
        "compute": lambda v: v["m"] * v["v"],
        "ranges": {"m": (1, 50), "v": (1, 50)},
    },
    {
        "display": "{P} = {W}/{t}",
        "formula_display": "{P} = {W} ÷ {t}",
        "vars": ("P", "W", "t"),
        "target": "P",
        "compute": lambda v: v["W"] // v["t"],
        "ranges": {"t": (2, 20)},
        "derived": {"W": lambda rng, v: v["t"] * rng.randint(5, 50)},
    },
    {
        "display": "{v} = {v₀} + {a}{t}",
        "formula_display": "{v} = {v₀} + {a} {TIMES} {t}",
        "vars": ("v", "v₀", "a", "t"),
        "target": "v",
        "compute": lambda v: v["v₀"] + v["a"] * v["t"],
        "ranges": {"v₀": (0, 30), "a": (1, 10), "t": (1, 10)},
    },
]

_PI_FORMULAS = [
    {
        "display": "{A} = π{r}²",
        "formula_display": "{A} = π {TIMES} {r}²",
        "vars": ("A", "r"),
        "target": "A",
        "compute": lambda v: v["r"] ** 2,
        "ranges": {"r": (1, 15)},
        "symbol": "π",
    },
    {
        "display": "{C} = 2π{r}",
        "formula_display": "{C} = 2 {TIMES} π {TIMES} {r}",
        "vars": ("C", "r"),
        "target": "C",
        "compute": lambda v: 2 * v["r"],
        "ranges": {"r": (1, 30)},
        "symbol": "π",
    },
    {
        "display": "{V} = π{r}²{h}",
        "formula_display": "{V} = π {TIMES} {r}² {TIMES} {h}",
        "vars": ("V", "r", "h"),
        "target": "V",
        "compute": lambda v: v["r"] ** 2 * v["h"],
        "ranges": {"r": (1, 10), "h": (2, 15)},
        "symbol": "π",
    },
    {
        "display": "{A} = 4π{r}²",
        "formula_display": "{A} = 4 {TIMES} π {TIMES} {r}²",
        "vars": ("A", "r"),
        "target": "A",
        "compute": lambda v: 4 * v["r"] ** 2,
        "ranges": {"r": (1, 10)},
        "symbol": "π",
    },
    {
        "display": "{V} = (4/3)π{r}³",
        "formula_display": "{V} = (4/3) {TIMES} π {TIMES} {r}³",
        "vars": ("V", "r"),
        "target": "V",
        "compute": lambda v: Fraction(4, 3) * v["r"] ** 3,
        "ranges": {"r": (1, 8)},
        "symbol": "π",
    },
]

# Formulas using ℯ (Euler's number = 2.72) and φ (the golden ratio). A formula with a "symbol" keeps that
# constant as a symbol: "compute" returns its exact coefficient. One with "constants" states their values.
_CONSTANT_FORMULAS = [
    # ℯ-based
    {
        "display": "{A} = {P}ℯ^({r}{t})",
        "formula_display": "{A} = {P} {TIMES} ℯ^({r} {TIMES} {t})",
        "vars": ("A", "P", "r", "t"),
        "target": "A",
        "compute": lambda v: round(v["P"] * 2.72 ** (v["r"] * v["t"]), 2),
        "exact": lambda v: v["P"] * Fraction("2.72") ** (v["r"] * v["t"]),
        "ranges": {"P": (100, 500), "r": (1, 1), "t": (1, 2)},
        "constants": {"ℯ": "2.72"},
    },
    {
        "display": "{N} = {N₀}ℯ^({k}{t})",
        "formula_display": "{N} = {N₀} {TIMES} ℯ^({k} {TIMES} {t})",
        "vars": ("N", "N₀", "k", "t"),
        "target": "N",
        "compute": lambda v: round(v["N₀"] * 2.72 ** (v["k"] * v["t"]), 2),
        "exact": lambda v: v["N₀"] * Fraction("2.72") ** (v["k"] * v["t"]),
        "ranges": {"N₀": (50, 200), "k": (1, 1), "t": (1, 3)},
        "constants": {"ℯ": "2.72"},
    },
    # φ-based (golden ratio)
    {
        "display": "{L} = {a} + {a}/φ",
        "formula_display": "{L} = {a} + {a} ÷ φ",
        "vars": ("L", "a"),
        "target": "L",
        "compute": lambda v: round(v["a"] + v["a"] / 1.62, 2),
        "exact": lambda v: v["a"] + v["a"] / Fraction("1.62"),
        "ranges": {"a": (5, 50)},
        "constants": {"φ": "1.62"},
    },
    {
        "display": "{a}/{b} = φ",
        "formula_display": "{a} = φ {TIMES} {b}",
        "vars": ("a", "b"),
        "target": "a",
        "compute": lambda v: v["b"],
        "ranges": {"b": (3, 30)},
        "symbol": "φ",
    },
    # g-based (gravity)
    {
        "display": "{PE} = {m}g{h}",
        "formula_display": "{PE} = {m} {TIMES} g {TIMES} {h}",
        "vars": ("PE", "m", "h"),
        "target": "PE",
        "compute": lambda v: round(v["m"] * 9.8 * v["h"], 2),
        "exact": lambda v: v["m"] * Fraction("9.8") * v["h"],
        "ranges": {"m": (1, 20), "h": (1, 30)},
        "constants": {"g": "9.8"},
    },
    {
        "display": "{h} = (1/2)g{t}²",
        "formula_display": "{h} = (1/2) {TIMES} g {TIMES} {t}²",
        "vars": ("h", "t"),
        "target": "h",
        "compute": lambda v: round(0.5 * 9.8 * v["t"] ** 2, 2),
        "exact": lambda v: Fraction(1, 2) * Fraction("9.8") * v["t"] ** 2,
        "ranges": {"t": (1, 8)},
        "constants": {"g": "9.8"},
    },
    {
        "display": "{v} = g{t}",
        "formula_display": "{v} = g {TIMES} {t}",
        "vars": ("v", "t"),
        "target": "v",
        "compute": lambda v: round(9.8 * v["t"], 2),
        "exact": lambda v: Fraction("9.8") * v["t"],
        "ranges": {"t": (1, 15)},
        "constants": {"g": "9.8"},
    },
    # √2 and √3
    {
        "display": "{d} = {s}√2",
        "formula_display": "{d} = {s} {TIMES} √2",
        "vars": ("d", "s"),
        "target": "d",
        "compute": lambda v: round(v["s"] * 1.41, 2),
        "exact": lambda v: v["s"] * Fraction("1.41"),
        "ranges": {"s": (2, 20)},
        "constants": {"√2": "1.41"},
    },
    {
        "display": "{h} = ({s}/2)√3",
        "formula_display": "{h} = ({s} ÷ 2) {TIMES} √3",
        "vars": ("h", "s"),
        "target": "h",
        "compute": lambda v: round(v["s"] / 2 * 1.73, 2),
        "exact": lambda v: Fraction(v["s"], 2) * Fraction("1.73"),
        "ranges": {"s": (4, 20)},
        "derived": {"s": lambda rng, v: rng.choice([4, 6, 8, 10, 12, 14, 16, 18, 20])},
        "constants": {"√3": "1.73"},
    },
]

_MULTI_STEP_FORMULAS = [
    {
        "display": "{KE} = (1/2){m}{v}²",
        "formula_display": "{KE} = (1/2) {TIMES} {m} {TIMES} {v}²",
        "vars": ("KE", "m", "v"),
        "target": "KE",
        "compute": lambda v: v["m"] * v["v"] ** 2 // 2,
        "ranges": {"v": (2, 15)},
        "derived": {"m": lambda rng, v: rng.choice([2, 4, 6, 8, 10, 12, 14, 16, 18, 20])},
    },
    {
        "display": "{Q} = {m}{c}{ΔT}",
        "formula_display": "{Q} = {m} {TIMES} {c} {TIMES} {ΔT}",
        "vars": ("Q", "m", "c", "ΔT"),
        "target": "Q",
        "compute": lambda v: v["m"] * v["c"] * v["ΔT"],
        "ranges": {"m": (1, 20), "c": (1, 5), "ΔT": (5, 50)},
    },
    {
        "display": "{I} = {P}{r}{t}",
        "formula_display": "{I} = {P} {TIMES} {r} {TIMES} {t}",
        "vars": ("I", "P", "r", "t"),
        "target": "I",
        "compute": lambda v: v["P"] * v["r"] * v["t"],
        "ranges": {"P": (100, 1000), "r": (1, 5), "t": (1, 10)},
    },
    {
        "display": "{PE} = {m}{g}{h}",
        "formula_display": "{PE} = {m} {TIMES} {g} {TIMES} {h}",
        "vars": ("PE", "m", "g", "h"),
        "target": "PE",
        "compute": lambda v: v["m"] * v["g"] * v["h"],
        "ranges": {"m": (1, 20), "g": (10, 10), "h": (1, 30)},
    },
    {
        "display": "{d} = {v₀}{t} + (1/2){a}{t}²",
        "formula_display": "{d} = {v₀} {TIMES} {t} + (1/2) {TIMES} {a} {TIMES} {t}²",
        "vars": ("d", "v₀", "a", "t"),
        "target": "d",
        "compute": lambda v: v["v₀"] * v["t"] + v["a"] * v["t"] ** 2 // 2,
        "ranges": {"t": (1, 5), "a": (2, 10)},
        "derived": {"v₀": lambda rng, v: rng.randint(0, 20),
                    "a": lambda rng, v: rng.choice([2, 4, 6, 8, 10])},
    },
    {
        "display": "{z} = ({x} − {μ})/{σ}",
        "formula_display": "{z} = ({x} − {μ}) ÷ {σ}",
        "vars": ("z", "x", "μ", "σ"),
        "target": "z",
        "compute": lambda v: (v["x"] - v["μ"]) // v["σ"],
        "ranges": {"σ": (2, 10), "μ": (50, 80)},
        "derived": {
            "x": lambda rng, v: v["μ"] + v["σ"] * rng.randint(-3, 3),
        },
    },
]


FormulaVariant = Tuple[dict, Callable[[random.Random], Dict[str, int | float]]]


_GEOMETRY_VARIANTS: Dict[str, FormulaVariant] = {
    "formula_geometry_rectangle_area_one": (
        _GEOMETRY_FORMULAS[0],
        lambda rng: {"l": 1, "w": rng.choice([9, 10, 99, 100])},
    ),
    "formula_geometry_rectangle_area_large": (
        _GEOMETRY_FORMULAS[0],
        lambda rng: {"l": rng.choice([999, 1000]), "w": rng.choice([99, 100])},
    ),
    "formula_geometry_rectangle_perimeter_boundary": (
        _GEOMETRY_FORMULAS[1],
        lambda rng: {"l": rng.choice([9, 10]), "w": rng.choice([99, 100])},
    ),
    "formula_geometry_box_volume_large": (
        _GEOMETRY_FORMULAS[2],
        lambda rng: {
            "l": rng.choice([10, 99]),
            "w": rng.choice([10, 100]),
            "h": rng.choice([9, 10]),
        },
    ),
    "formula_geometry_triangle_area_half": (
        _GEOMETRY_FORMULAS[3],
        lambda rng: {"b": rng.choice([3, 5, 9, 99]), "h": rng.choice([3, 5, 9])},
    ),
    "formula_geometry_trapezoid_area_half_boundary": (
        _GEOMETRY_FORMULAS[7],
        lambda rng: {"a": rng.choice([9, 10]), "b": rng.choice([99, 100]), "h": 1},
    ),
}


_PHYSICS_VARIANTS: Dict[str, FormulaVariant] = {
    "formula_physics_force_zero_acceleration": (
        _PHYSICS_FORMULAS[0],
        lambda rng: {"m": rng.choice([9, 10, 99]), "a": 0},
    ),
    "formula_physics_force_one_mass": (
        _PHYSICS_FORMULAS[0],
        lambda rng: {"m": 1, "a": rng.choice([9, 10, 99, 100])},
    ),
    "formula_physics_distance_boundary": (
        _PHYSICS_FORMULAS[1],
        lambda rng: {"v": rng.choice([9, 10, 99, 100]), "t": rng.choice([9, 10])},
    ),
    "formula_physics_work_large_product": (
        _PHYSICS_FORMULAS[2],
        lambda rng: {"F": rng.choice([999, 1000]), "d": rng.choice([99, 100])},
    ),
    "formula_physics_power_exact_boundary": (
        _PHYSICS_FORMULAS[4],
        lambda rng: (
            lambda t, q: {"t": t, "W": t * q}
        )(rng.choice([9, 10, 100]), rng.choice([99, 100, 999])),
    ),
    "formula_physics_velocity_zero_initial": (
        _PHYSICS_FORMULAS[5],
        lambda rng: {"v₀": 0, "a": rng.choice([9, 10]), "t": rng.choice([9, 10, 99])},
    ),
}


_PI_VARIANTS: Dict[str, FormulaVariant] = {
    "formula_pi_circle_area_one": (
        _PI_FORMULAS[0],
        lambda rng: {"r": 1},
    ),
    "formula_pi_circle_area_boundary": (
        _PI_FORMULAS[0],
        lambda rng: {"r": rng.choice([9, 10])},
    ),
    "formula_pi_circumference_boundary": (
        _PI_FORMULAS[1],
        lambda rng: {"r": rng.choice([99, 100])},
    ),
    "formula_pi_cylinder_volume_large": (
        _PI_FORMULAS[2],
        lambda rng: {"r": rng.choice([9, 10]), "h": rng.choice([99, 100])},
    ),
    "formula_pi_sphere_volume_fraction": (
        _PI_FORMULAS[4],
        lambda rng: {"r": rng.choice([3, 6, 9])},
    ),
    "formula_constant_gravity_zero_time": (
        _CONSTANT_FORMULAS[6],
        lambda rng: {"t": 0},
    ),
    "formula_constant_phi_boundary": (
        _CONSTANT_FORMULAS[3],
        lambda rng: {"b": rng.choice([99, 100])},
    ),
    "formula_constant_sqrt3_half_decimal": (
        _CONSTANT_FORMULAS[8],
        lambda rng: {"s": rng.choice([9, 10, 99, 100])},
    ),
}


def _choose_formula_type(
    rng: random.Random,
    requested: str | None,
    options: List[str],
    legacy_name: str,
) -> str:
    if requested in options:
        return requested
    if requested in (None, legacy_name):
        return rng.choice(options)
    return rng.choice(options)


def _generate_values(
    rng: random.Random,
    formula: dict,
) -> Dict[str, int]:
    """Generate variable values for a formula, respecting ranges and derived vars."""
    vals = {}
    ranges = formula.get("ranges", {})
    derived = formula.get("derived", {})

    # First pass: generate independent variables
    for var in formula["vars"]:
        if var == formula["target"]:
            continue
        if var in derived:
            continue
        if var in ranges:
            lo, hi = ranges[var]
            vals[var] = rng.randint(lo, hi)

    # Second pass: derived variables (depend on already-generated values)
    for var in formula["vars"]:
        if var == formula["target"]:
            continue
        if var in derived:
            vals[var] = derived[var](rng, vals)

    return vals


def _build_sub_steps(
    formula: dict,
    var_map: Dict[str, str],
    vals: Dict[str, int],
    result,
) -> Tuple[List[ReasoningStep], str]:
    """Build scratchpad steps for numeric substitution."""
    steps = []
    input_vars = [v for v in formula["vars"] if v != formula["target"]]

    # Constants with a stated value; a "symbol" constant (π, φ) stays in the formula and in the answer
    constants = dict(formula.get("constants", {}))
    symbol = formula.get("symbol")
    answer = _coef_symbol(result, symbol) if symbol else _fmt(result)

    # Step 1: Restate the selected formula with randomized symbols.
    mapped_formula = formula["formula_display"].replace("{TIMES}", SCRATCH_TIMES)
    for var in formula["vars"]:
        mapped_formula = mapped_formula.replace(f"{{{var}}}", var_map.get(var, var))
    steps.append(_step(mapped_formula, "formula"))

    # Step 2: Show substitution of each variable
    subs = []
    for var in input_vars:
        mapped = var_map.get(var, var)
        subs.append(f"{mapped} = {_fmt(vals[var])}")
    for const_sym, const_val in constants.items():
        subs.append(f"{const_sym} = {const_val}")
    steps.append(_step(", ".join(subs), "substitute"))

    # Step 3: Show the computation with numbers plugged in
    disp = formula["formula_display"]
    numeric_disp = disp.replace("{TIMES}", SCRATCH_TIMES)
    for var in formula["vars"]:
        mapped = var_map.get(var, var)
        if var == formula["target"]:
            numeric_disp = numeric_disp.replace(f"{{{var}}}", mapped)
        elif var in vals:
            numeric_disp = numeric_disp.replace(f"{{{var}}}", _fmt(vals[var]))
    for const_sym, const_val in constants.items():
        numeric_disp = numeric_disp.replace(const_sym, const_val)
    steps.append(_step(numeric_disp, "compute"))

    # Step 4: Reduce the numeric right-hand side, then bind the target. A result rounded
    # to 2 places is not equal to the expression: `(99 ÷ 2) × 1.73 = 85.64` stated a false
    # equation (exact 85.635), so a rounded result is written with `≈` (Q-DSL W1, 2026-11-06).
    target_mapped = var_map.get(formula["target"], formula["target"])
    relation = "="
    if "exact" in formula and Fraction(str(result)) != formula["exact"](vals):
        relation = "≈"
    if "=" in numeric_disp:
        rhs_numeric = numeric_disp.split("=", 1)[1].strip()
        steps.append(_step(f"{rhs_numeric} {relation} {answer}", "evaluate"))
    steps.append(_step(f"{target_mapped} {relation} {answer}", "result"))

    return steps, answer


def _make_formula_problem(
    rng: random.Random,
    formulas: list,
    stage: str,
    ptype: str,
    difficulty: float,
    variants: Dict[str, FormulaVariant] | None = None,
) -> Problem:
    """Generate a formula substitution problem."""
    from olympiad_data.generators.algebra.formula_bank import pick_variables

    variants = variants or {}
    if ptype in variants:
        formula, value_fn = variants[ptype]
        vals = value_fn(rng)
    else:
        formula = rng.choice(formulas)
        vals = _generate_values(rng, formula)
    result = formula["compute"](vals)

    # Randomize variable names
    n_vars = len(formula["vars"])
    exclude = set()
    if formula.get("symbol"):
        exclude.add(formula["symbol"])
    for const_sym in formula.get("constants", {}):
        exclude.add(const_sym)
    symbols = pick_variables(rng, n_vars, exclude=exclude)
    var_map = {}
    for i, var in enumerate(formula["vars"]):
        var_map[var] = symbols[i]

    steps, answer_str = _build_sub_steps(formula, var_map, vals, result)

    # Build question: show formula with mapped vars, then give values
    disp = formula["display"].replace("{TIMES}", SCRATCH_TIMES)
    for var in formula["vars"]:
        disp = disp.replace(f"{{{var}}}", var_map[var])

    input_vars = [v for v in formula["vars"] if v != formula["target"]]
    given_parts = [f"{var_map[v]} = {_fmt(vals[v])}" for v in input_vars]
    for const_sym, const_val in formula.get("constants", {}).items():
        given_parts.append(f"{const_sym} = {const_val}")
    given = ", ".join(given_parts)

    question = f"{{{{COMPUTE_QUERY}}}} ${disp}$, ${given}$?"

    return Problem(
        question_template=question,
        answer=answer_str,
        numeric_answer=None if formula.get("symbol") else (float(result) if result is not None else None),
        stage=stage,
        domain=Domain.ALGEBRA,
        difficulty=difficulty,
        steps=tuple(steps),
        problem_type=ptype,
        spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
    )


# =========================================================================
# Generators
# =========================================================================

@GeneratorRegistry.register("formula_sub_geometry")
class FormulaSubGeometryGenerator(_FormulaSubBase):
    """5.9.1 — Formula substitution: geometry."""

    @property
    def stage(self) -> str:
        return "5.9.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return list(_GEOMETRY_VARIANTS)

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        selected_type = _choose_formula_type(rng, problem_type, self.problem_types, "formula_sub_geometry")
        return _make_formula_problem(
            rng,
            _GEOMETRY_FORMULAS,
            self.stage,
            selected_type,
            difficulty,
            _GEOMETRY_VARIANTS,
        )


@GeneratorRegistry.register("formula_sub_physics")
class FormulaSubPhysicsGenerator(_FormulaSubBase):
    """5.9.2 — Formula substitution: physics."""

    @property
    def stage(self) -> str:
        return "5.9.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return list(_PHYSICS_VARIANTS)

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        selected_type = _choose_formula_type(rng, problem_type, self.problem_types, "formula_sub_physics")
        return _make_formula_problem(
            rng,
            _PHYSICS_FORMULAS,
            self.stage,
            selected_type,
            difficulty,
            _PHYSICS_VARIANTS,
        )


@GeneratorRegistry.register("formula_sub_pi")
class FormulaSubPiGenerator(_FormulaSubBase):
    """5.9.3 — Formula substitution: formulas with mathematical constants (π, ℯ, φ, g, √2, √3)."""

    @property
    def stage(self) -> str:
        return "5.9.3"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return list(_PI_VARIANTS)

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        all_const_formulas = _PI_FORMULAS + _CONSTANT_FORMULAS
        selected_type = _choose_formula_type(rng, problem_type, self.problem_types, "formula_sub_pi")
        return _make_formula_problem(
            rng,
            all_const_formulas,
            self.stage,
            selected_type,
            difficulty,
            _PI_VARIANTS,
        )


@GeneratorRegistry.register("formula_sub_multi")
class FormulaSubMultiStepGenerator(_FormulaSubBase):
    """5.9.4 — Formula substitution: multi-step (3+ operations)."""

    @property
    def stage(self) -> str:
        return "5.9.4"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["formula_sub_multi"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        return _make_formula_problem(rng, _MULTI_STEP_FORMULAS, self.stage, self.problem_types[0], difficulty)
