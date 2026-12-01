"""
Formula bank and variable pool for literal equation generators.

Provides:
    - VARIABLE_POOL: 67 single-token symbols (52 Latin + 15 Greek)
    - FORMULA_BANK: ~79 real-world formulas organized by category and difficulty
    - pick_variables(): Select N distinct variable symbols from the pool
    - Formula dataclass for structured formula representation

Variable exclusions:
    - π: constant (3.14159...)
    - θ, σ: strong conventional meaning (angle, std dev) — would create interference
    - Σ ∑ ∏ √ ∂ ∇ ∞ ∈ ∪ ∩ ≤ ≥ ≠ ±: operators/notation
    - ζ ξ ψ: 2-token, not worth the cost
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

__all__ = [
    "VARIABLE_POOL",
    "LATIN_VARS",
    "GREEK_VARS",
    "FORMULA_BANK",
    "Formula",
    "pick_variables",
    "randomize_formula_vars",
]

LATIN_LOWER = list("abcdefghijklmnopqrstuvwxyz")
LATIN_UPPER = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
LATIN_VARS = LATIN_LOWER + LATIN_UPPER

GREEK_VARS = list("αβγδεηικλμνρτυχω")  # φ excluded: golden ratio constant

VARIABLE_POOL = LATIN_VARS + GREEK_VARS  # 67 symbols


def pick_variables(
    rng: random.Random,
    n: int,
    exclude: Optional[set] = None,
) -> List[str]:
    """Pick n distinct variable symbols from the pool.

    Args:
        rng: Random instance for reproducibility.
        n: Number of variables needed.
        exclude: Symbols to exclude (e.g., constants like π).

    Returns:
        List of n distinct variable symbols.
    """
    pool = [v for v in VARIABLE_POOL if v not in (exclude or set())]
    return rng.sample(pool, min(n, len(pool)))


# =========================================================================
# Formula representation
# =========================================================================

@dataclass(frozen=True)
class Formula:
    """A mathematical formula for literal equation generation.

    Attributes:
        formula_id: Short identifier (e.g., "G3").
        expression: The formula as a string template with variable placeholders.
                    Uses {0}, {1}, ... for variable positions.
                    e.g., "{0} = π{1}²" for A = πr².
        var_names: Conventional variable names in order.
                   e.g., ("A", "r") for area = πr².
        n_vars: Number of variables (auto-derived from var_names).
        category: Formula category for organization.
        solve_difficulty: Dict mapping solve-target index to difficulty (1-3).
                         1 = single inverse, 2 = two steps, 3 = root/multi-step.
        constants: Any constants used (e.g., {"π": "π"}).
        notes: Brief description.
    """
    formula_id: str
    expression: str
    var_names: Tuple[str, ...]
    category: str
    solve_difficulty: Dict[int, int] = field(default_factory=dict)
    constants: Dict[str, str] = field(default_factory=dict)
    notes: str = ""

    @property
    def n_vars(self) -> int:
        return len(self.var_names)


def randomize_formula_vars(
    formula: Formula,
    rng: random.Random,
    target_idx: int,
) -> Tuple[Dict[str, str], str]:
    """Replace conventional variable names with random symbols.

    Args:
        formula: The formula to randomize.
        rng: Random instance.
        target_idx: Which variable index is the solve target.

    Returns:
        (var_map, target_symbol): Mapping from conventional to random names,
                                  and the symbol for the solve target.
    """
    exclude = set(formula.constants.values())
    symbols = pick_variables(rng, formula.n_vars, exclude=exclude)
    var_map = {}
    for i, conv_name in enumerate(formula.var_names):
        var_map[conv_name] = symbols[i]
    target_symbol = symbols[target_idx]
    return var_map, target_symbol


# =========================================================================
# Formula bank
# =========================================================================

# --- Geometry: Area ---
_GEOMETRY_AREA = [
    Formula("G1", "{0} = {1}{2}", ("A", "l", "w"),
            "geometry_area", {0: 2, 1: 2, 2: 2}, notes="Rectangle"),
    Formula("G2", "{0} = {1}²", ("A", "s"),
            "geometry_area", {0: 1, 1: 3}, notes="Square"),
    Formula("G3", "{0} = π{1}²", ("A", "r"),
            "geometry_area", {0: 1, 1: 3}, {"π": "π"}, "Circle"),
    Formula("G4", "{0} = (1/2){1}{2}", ("A", "b", "h"),
            "geometry_area", {0: 2, 1: 2, 2: 2}, notes="Triangle"),
    Formula("G5", "{0} = (1/2)({1} + {2}){3}", ("A", "a", "b", "h"),
            "geometry_area", {0: 2, 1: 3, 2: 3, 3: 2}, notes="Trapezoid"),
    Formula("G6", "{0} = (1/2){1}{2}", ("A", "d₁", "d₂"),
            "geometry_area", {0: 2, 1: 2, 2: 2}, notes="Rhombus"),
    Formula("G7", "{0} = π{1}{2}", ("A", "a", "b"),
            "geometry_area", {0: 2, 1: 2, 2: 2}, {"π": "π"}, "Ellipse"),
    Formula("G8", "{0} = (1/2){1}{2}", ("A", "a", "p"),
            "geometry_area", {0: 2, 1: 2, 2: 2}, notes="Regular polygon"),
    Formula("G9", "{0} = {1}{2}²/2", ("A", "θ_val", "r"),
            "geometry_area", {0: 2, 1: 2, 2: 3}, notes="Circular sector"),
    Formula("G11", "{0} = 4π{1}²", ("A", "r"),
            "geometry_area", {0: 1, 1: 3}, {"π": "π"}, "Sphere SA"),
    Formula("G12", "{0} = 2π{1}({1} + {2})", ("A", "r", "h"),
            "geometry_area", {0: 2, 1: 3, 2: 2}, {"π": "π"}, "Cylinder SA"),
]

# --- Geometry: Perimeter ---
_GEOMETRY_PERIMETER = [
    Formula("P1", "{0} = 2{1} + 2{2}", ("P", "l", "w"),
            "geometry_perimeter", {0: 2, 1: 2, 2: 2}, notes="Rectangle"),
    Formula("P2", "{0} = 4{1}", ("P", "s"),
            "geometry_perimeter", {0: 1, 1: 1}, notes="Square"),
    Formula("P3", "{0} = 2π{1}", ("C", "r"),
            "geometry_perimeter", {0: 1, 1: 1}, {"π": "π"}, "Circle"),
    Formula("P4", "{0} = π{1}", ("C", "d"),
            "geometry_perimeter", {0: 1, 1: 1}, {"π": "π"}, "Circle alt"),
    Formula("P5", "{0} = {1} + {2} + {3}", ("P", "a", "b", "c"),
            "geometry_perimeter", {0: 2, 1: 2, 2: 2, 3: 2}, notes="Triangle"),
]

# --- Geometry: Volume ---
_GEOMETRY_VOLUME = [
    Formula("V1", "{0} = {1}{2}{3}", ("V", "l", "w", "h"),
            "geometry_volume", {0: 2, 1: 2, 2: 2, 3: 2}, notes="Rectangular prism"),
    Formula("V2", "{0} = {1}³", ("V", "s"),
            "geometry_volume", {0: 1, 1: 3}, notes="Cube"),
    Formula("V3", "{0} = π{1}²{2}", ("V", "r", "h"),
            "geometry_volume", {0: 2, 1: 3, 2: 2}, {"π": "π"}, "Cylinder"),
    Formula("V4", "{0} = (1/3)π{1}²{2}", ("V", "r", "h"),
            "geometry_volume", {0: 2, 1: 3, 2: 2}, {"π": "π"}, "Cone"),
    Formula("V5", "{0} = (4/3)π{1}³", ("V", "r"),
            "geometry_volume", {0: 1, 1: 3}, {"π": "π"}, "Sphere"),
    Formula("V6", "{0} = (1/3){1}{2}", ("V", "B", "h"),
            "geometry_volume", {0: 2, 1: 2, 2: 2}, notes="General pyramid"),
    Formula("V7", "{0} = {1}{2}", ("V", "B", "h"),
            "geometry_volume", {0: 2, 1: 2, 2: 2}, notes="General prism"),
    Formula("V9", "{0} = (1/3){1}²{2}", ("V", "s", "h"),
            "geometry_volume", {0: 2, 1: 3, 2: 2}, notes="Square pyramid"),
    Formula("V10", "{0} = (2/3)π{1}³", ("V", "r"),
            "geometry_volume", {0: 1, 1: 3}, {"π": "π"}, "Hemisphere"),
]

# --- Physics: Kinematics ---
_PHYSICS_KINEMATICS = [
    Formula("K1", "{0} = {1}{2}", ("d", "v", "t"),
            "physics_kinematics", {0: 1, 1: 2, 2: 2}, notes="Uniform motion"),
    Formula("K2", "{0} = {1} + {2}{3}", ("v", "v₀", "a", "t"),
            "physics_kinematics", {0: 2, 1: 2, 2: 2, 3: 2}, notes="Linear accel"),
    Formula("K3", "{0} = {1}{2} + (1/2){3}{2}²", ("d", "v₀", "t", "a"),
            "physics_kinematics", {0: 3, 1: 2, 2: 3, 3: 2}, notes="Position"),
    Formula("K5", "{0} = (1/2)({1} + {2}){3}", ("d", "v₀", "v", "t"),
            "physics_kinematics", {0: 2, 1: 2, 2: 2, 3: 2}, notes="Average vel"),
    Formula("K6", "{0} = {1}/{2}", ("v", "d", "t"),
            "physics_kinematics", {0: 1, 1: 2, 2: 2}, notes="Avg velocity"),
    Formula("K7", "{0} = ({1} − {2})/{3}", ("a", "v", "v₀", "t"),
            "physics_kinematics", {0: 2, 1: 2, 2: 2, 3: 2}, notes="Accel def"),
]

# --- Physics: Forces & Energy ---
_PHYSICS_FORCES = [
    Formula("F1", "{0} = {1}{2}", ("F", "m", "a"),
            "physics_forces", {0: 1, 1: 2, 2: 2}, notes="Newton's 2nd"),
    Formula("F2", "{0} = {1}{2}", ("W", "F", "d"),
            "physics_forces", {0: 1, 1: 2, 2: 2}, notes="Work"),
    Formula("F3", "{0} = (1/2){1}{2}²", ("KE", "m", "v"),
            "physics_forces", {0: 2, 1: 2, 2: 3}, notes="Kinetic energy"),
    Formula("F4", "{0} = {1}{2}{3}", ("PE", "m", "g", "h"),
            "physics_forces", {0: 2, 1: 2, 2: 2, 3: 2}, notes="Gravitational PE"),
    Formula("F5", "{0} = {1}/{2}", ("P", "W", "t"),
            "physics_forces", {0: 1, 1: 2, 2: 2}, notes="Power"),
    Formula("F6", "{0} = {1}{2}", ("p", "m", "v"),
            "physics_forces", {0: 1, 1: 2, 2: 2}, notes="Momentum"),
    Formula("F7", "{0} = {1}{2}", ("F", "k", "x"),
            "physics_forces", {0: 1, 1: 2, 2: 2}, notes="Hooke's law"),
    Formula("F9", "{0} = {1}{2}", ("τ", "F", "d"),
            "physics_forces", {0: 1, 1: 2, 2: 2}, notes="Torque"),
    Formula("F10", "{0} = {1}{2}", ("F", "μ", "N"),
            "physics_forces", {0: 1, 1: 2, 2: 2}, notes="Friction"),
]

# --- Physics: Electricity & Waves ---
_PHYSICS_ELECTRICITY = [
    Formula("E1", "{0} = {1}{2}", ("V", "I", "R"),
            "physics_electricity", {0: 1, 1: 2, 2: 2}, notes="Ohm's law"),
    Formula("E2", "{0} = {1}{2}", ("P", "I", "V"),
            "physics_electricity", {0: 1, 1: 2, 2: 2}, notes="Elec power"),
    Formula("E3", "{0} = {1}²{2}", ("P", "I", "R"),
            "physics_electricity", {0: 2, 1: 3, 2: 2}, notes="Power alt"),
    Formula("E4", "{0} = {1}{2}", ("E", "q", "V"),
            "physics_electricity", {0: 1, 1: 2, 2: 2}, notes="Electric PE"),
    Formula("E6", "{0} = {1}{2}", ("v", "f", "λ"),
            "physics_electricity", {0: 1, 1: 2, 2: 2}, notes="Wave equation"),
    Formula("E7", "{0} = 1/{1}", ("T", "f"),
            "physics_electricity", {0: 1, 1: 2}, notes="Period-frequency"),
]

# --- Physics: Thermo ---
_PHYSICS_THERMO = [
    Formula("T2", "{0} = {1}{2}{3}", ("Q", "m", "c", "ΔT"),
            "physics_thermo", {0: 2, 1: 2, 2: 2, 3: 2}, notes="Calorimetry"),
    Formula("T5", "{0} = {1}/{2}", ("ΔS", "Q", "T"),
            "physics_thermo", {0: 1, 1: 2, 2: 2}, notes="Entropy"),
]

# --- Finance ---
_FINANCE = [
    Formula("$1", "{0} = {1}{2}{3}", ("I", "P", "r", "t"),
            "finance", {0: 2, 1: 2, 2: 2, 3: 2}, notes="Simple interest"),
    Formula("$4", "{0} = {1}{2}", ("d", "r", "t"),
            "finance", {0: 1, 1: 2, 2: 2}, notes="Rate problems"),
]

# --- Statistics ---
_STATISTICS = [
    Formula("S1", "{0} = ({1} − {2})/{3}", ("z", "x", "μ_val", "σ_val"),
            "statistics", {0: 2, 1: 2, 2: 2, 3: 2}, notes="Z-score"),
    Formula("S3", "{0} = {1}/{2}", ("CV", "σ_val", "μ_val"),
            "statistics", {0: 1, 1: 2, 2: 2}, notes="Coeff variation"),
]

# --- Trigonometry ---
_TRIGONOMETRY = [
    Formula("TR4", "{0}² + {1}² = {2}²", ("a", "b", "c"),
            "trigonometry", {0: 3, 1: 3, 2: 3}, notes="Pythagorean theorem"),
]

# --- Miscellaneous Math ---
_MISC_MATH = [
    Formula("M2", "{0} = {1}{2} + {3}", ("y", "m", "x", "b"),
            "misc_math", {0: 2, 1: 2, 2: 2, 3: 2}, notes="Slope-intercept"),
    Formula("M6", "{0} = {1} + ({2} − 1){3}", ("aₙ", "a₁", "n", "d"),
            "misc_math", {0: 2, 1: 2, 2: 2, 3: 2}, notes="Arithmetic seq"),
]

# =========================================================================
# Combined bank with difficulty filtering
# =========================================================================

FORMULA_BANK: List[Formula] = (
    _GEOMETRY_AREA
    + _GEOMETRY_PERIMETER
    + _GEOMETRY_VOLUME
    + _PHYSICS_KINEMATICS
    + _PHYSICS_FORCES
    + _PHYSICS_ELECTRICITY
    + _PHYSICS_THERMO
    + _FINANCE
    + _STATISTICS
    + _TRIGONOMETRY
    + _MISC_MATH
)


def get_formulas_by_max_difficulty(max_diff: int) -> List[Tuple[Formula, int]]:
    """Get (formula, target_idx) pairs where solving is ≤ max_diff.

    Args:
        max_diff: Maximum solve difficulty (1=single op, 2=two-step, 3=root/multi).

    Returns:
        List of (Formula, target_variable_index) tuples.
    """
    results = []
    for f in FORMULA_BANK:
        for idx, diff in f.solve_difficulty.items():
            if diff <= max_diff:
                results.append((f, idx))
    return results


def get_formulas_by_category(category: str) -> List[Formula]:
    """Get all formulas in a category."""
    return [f for f in FORMULA_BANK if f.category == category]
