"""
Modular arithmetic generators for Stage 7 Number Theory.

This module provides generators for:
- Basic modular arithmetic (compute a mod n, (a + b) mod n, etc.)
- Linear congruence equations (solve ax ≡ b (mod n))
"""

import random
from math import gcd
from typing import Dict, Any, List, Optional, Tuple

from olympiad_data.generators.base import (
    ProblemGenerator,
    Problem,
    ReasoningStep,
    Domain,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.geometry.strategy_common import spin_question
from olympiad_data.language.query_templates import (
    compute_phrasings,
    slots_in,
    solve_phrasings,
)
from olympiad_data.core.symbol_spin import SCRATCH_GCD, SCRATCH_TIMES, SCRATCH_EQUIV
from olympiad_data.core.digit_format import format_answer


def extended_gcd(a: int, b: int) -> Tuple[int, int, int]:
    """
    Extended Euclidean algorithm.
    Returns (gcd, x, y) such that a*x + b*y = gcd(a, b).
    """
    if b == 0:
        return a, 1, 0
    else:
        g, x, y = extended_gcd(b, a % b)
        return g, y, x - (a // b) * y


def mod_inverse(a: int, m: int) -> Optional[int]:
    """
    Compute modular inverse of a mod m.
    Returns None if inverse doesn't exist (gcd(a, m) != 1).
    """
    g, x, _ = extended_gcd(a, m)
    if g != 1:
        return None
    return x % m


@GeneratorRegistry.register("modular_arithmetic")
class ModularArithmeticGenerator(ProblemGenerator):
    """
    Generator for basic modular arithmetic problems (Stage 7).

    Produces problems like:
    - "Calculate 47 mod 7"
    - "Calculate (23 + 45) mod 8"
    - "Calculate (12 * 7) mod 5"

    Shows step-by-step computation:
    - For simple mod: show division and remainder
    - For operations: compute operation first, then mod

    Generation strategy: Pick numbers with interesting remainders.
    """

    OPERATIONS = ["mod", "add_mod", "sub_mod", "mult_mod"]

    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: use Stage 8 strategy substages instead

    @property
    def domain(self) -> Domain:
        return Domain.NUMBER_THEORY

    @property
    def problem_types(self) -> List[str]:
        return [
            "simple_mod",
            "addition_mod",
            "subtraction_mod",
            "multiplication_mod",
        ]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a modular arithmetic problem."""
        params = self.get_difficulty_params(difficulty)

        # Choose operation type
        if problem_type:
            op_map = {
                "simple_mod": "mod",
                "addition_mod": "add_mod",
                "subtraction_mod": "sub_mod",
                "multiplication_mod": "mult_mod",
            }
            operation = op_map.get(problem_type, random.choice(self.OPERATIONS))
        else:
            operation = random.choice(params["operations"])

        # Generate the problem based on operation
        if operation == "mod":
            return self._generate_simple_mod(params, difficulty)
        elif operation == "add_mod":
            return self._generate_add_mod(params, difficulty)
        elif operation == "sub_mod":
            return self._generate_sub_mod(params, difficulty)
        else:  # mult_mod
            return self._generate_mult_mod(params, difficulty)

    def _generate_simple_mod(self, params: Dict[str, Any], difficulty: float) -> Problem:
        """Generate a simple modular reduction problem."""
        n = random.randint(params["min_dividend"], params["max_dividend"])
        m = random.randint(params["min_mod"], params["max_mod"])
        result = n % m

        problem_data = {
            "operation": "mod",
            "n": n,
            "m": m,
            "result": result,
        }
        steps = self.generate_reasoning(problem_data)

        # D-19: `{{COMPUTE_QUERY}}` carried "What does", which needs a
        # trailing verb, and this site terminated with "." although the
        # bank is full of interrogatives ("What is $38 mod 25$.").
        # `compute_phrasings` fixes both. The draw uses the same module-
        # global `random` as every instance draw in this file (see D-18);
        # it happens after them, so the numerals are already fixed.
        question_template = spin_question(random, *compute_phrasings(f"${n} \\mod {m}$"))

        return Problem(
            question_template=question_template,
            steps=steps,
            answer=format_answer(result),
            stage=self.stage,
            domain=self.domain,
            problem_type="simple_mod",
            difficulty=difficulty,
            spin_slots=slots_in(question_template),
            numeric_answer=float(result),
        )

    def _generate_add_mod(self, params: Dict[str, Any], difficulty: float) -> Problem:
        """Generate a modular addition problem."""
        a = random.randint(params["min_operand"], params["max_operand"])
        b = random.randint(params["min_operand"], params["max_operand"])
        m = random.randint(params["min_mod"], params["max_mod"])
        sum_val = a + b
        result = sum_val % m

        problem_data = {
            "operation": "add_mod",
            "a": a,
            "b": b,
            "m": m,
            "sum": sum_val,
            "result": result,
        }
        steps = self.generate_reasoning(problem_data)

        # D-19: `{{COMPUTE_QUERY}}` carried "What does", which needs a
        # trailing verb, and this site terminated with "." although the
        # bank is full of interrogatives ("What is $38 mod 25$.").
        # `compute_phrasings` fixes both. The draw uses the same module-
        # global `random` as every instance draw in this file (see D-18);
        # it happens after them, so the numerals are already fixed.
        question_template = spin_question(random, *compute_phrasings(f"$({a} + {b}) \\mod {m}$"))

        return Problem(
            question_template=question_template,
            steps=steps,
            answer=format_answer(result),
            stage=self.stage,
            domain=self.domain,
            problem_type="addition_mod",
            difficulty=difficulty,
            spin_slots=slots_in(question_template),
            numeric_answer=float(result),
        )

    def _generate_sub_mod(self, params: Dict[str, Any], difficulty: float) -> Problem:
        """Generate a modular subtraction problem."""
        a = random.randint(params["min_operand"], params["max_operand"])
        b = random.randint(params["min_operand"], params["max_operand"])
        # Ensure a >= b for simpler reasoning (can adjust for negative handling)
        if b > a:
            a, b = b, a
        m = random.randint(params["min_mod"], params["max_mod"])
        diff = a - b
        result = diff % m

        problem_data = {
            "operation": "sub_mod",
            "a": a,
            "b": b,
            "m": m,
            "diff": diff,
            "result": result,
        }
        steps = self.generate_reasoning(problem_data)

        # D-19: `{{COMPUTE_QUERY}}` carried "What does", which needs a
        # trailing verb, and this site terminated with "." although the
        # bank is full of interrogatives ("What is $38 mod 25$.").
        # `compute_phrasings` fixes both. The draw uses the same module-
        # global `random` as every instance draw in this file (see D-18);
        # it happens after them, so the numerals are already fixed.
        question_template = spin_question(random, *compute_phrasings(f"$({a} - {b}) \\mod {m}$"))

        return Problem(
            question_template=question_template,
            steps=steps,
            answer=format_answer(result),
            stage=self.stage,
            domain=self.domain,
            problem_type="subtraction_mod",
            difficulty=difficulty,
            spin_slots=slots_in(question_template),
            numeric_answer=float(result),
        )

    def _generate_mult_mod(self, params: Dict[str, Any], difficulty: float) -> Problem:
        """Generate a modular multiplication problem."""
        a = random.randint(params["min_operand"], params["max_operand"])
        b = random.randint(params["min_operand"], params["max_operand"])
        m = random.randint(params["min_mod"], params["max_mod"])
        product = a * b
        result = product % m

        problem_data = {
            "operation": "mult_mod",
            "a": a,
            "b": b,
            "m": m,
            "product": product,
            "result": result,
        }
        steps = self.generate_reasoning(problem_data)

        # D-19: `{{COMPUTE_QUERY}}` carried "What does", which needs a
        # trailing verb, and this site terminated with "." although the
        # bank is full of interrogatives ("What is $38 mod 25$.").
        # `compute_phrasings` fixes both. The draw uses the same module-
        # global `random` as every instance draw in this file (see D-18);
        # it happens after them, so the numerals are already fixed.
        question_template = spin_question(random, *compute_phrasings(f"$({a} \\times {b}) \\mod {m}$"))

        return Problem(
            question_template=question_template,
            steps=steps,
            answer=format_answer(result),
            stage=self.stage,
            domain=self.domain,
            problem_type="multiplication_mod",
            difficulty=difficulty,
            spin_slots=slots_in(question_template),
            numeric_answer=float(result),
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for modular arithmetic."""
        operation = problem_data["operation"]
        steps = []

        if operation == "mod":
            n = problem_data["n"]
            m = problem_data["m"]
            result = problem_data["result"]
            quotient = n // m

            steps.append(ReasoningStep(
                content=f"${n} \\mod {m}$",
                operation="setup",
            ))
            steps.append(ReasoningStep(
                content=f"{{{{OBSERVE}}}} ${n} = {quotient} {SCRATCH_TIMES} {m} + {result}$",
                operation="divide",
            ))
            steps.append(ReasoningStep(
                content=f"{{{{THEREFORE}}}} ${n} \\mod {m} = {result}$",
                operation="conclude",
            ))

        elif operation == "add_mod":
            a = problem_data["a"]
            b = problem_data["b"]
            m = problem_data["m"]
            sum_val = problem_data["sum"]
            result = problem_data["result"]
            quotient = sum_val // m

            steps.append(ReasoningStep(
                content=f"$({a} + {b}) \\mod {m}$",
                operation="setup",
            ))
            steps.append(ReasoningStep(
                content=f"${a} + {b} = {sum_val}$",
                operation="add",
            ))
            steps.append(ReasoningStep(
                content=f"{{{{OBSERVE}}}} ${sum_val} = {quotient} {SCRATCH_TIMES} {m} + {result}$",
                operation="divide",
            ))
            steps.append(ReasoningStep(
                content=f"{{{{THEREFORE}}}} $({a} + {b}) \\mod {m} = {result}$",
                operation="conclude",
            ))

        elif operation == "sub_mod":
            a = problem_data["a"]
            b = problem_data["b"]
            m = problem_data["m"]
            diff = problem_data["diff"]
            result = problem_data["result"]
            quotient = diff // m

            steps.append(ReasoningStep(
                content=f"$({a} - {b}) \\mod {m}$",
                operation="setup",
            ))
            steps.append(ReasoningStep(
                content=f"${a} - {b} = {diff}$",
                operation="subtract",
            ))
            steps.append(ReasoningStep(
                content=f"{{{{OBSERVE}}}} ${diff} = {quotient} {SCRATCH_TIMES} {m} + {result}$",
                operation="divide",
            ))
            steps.append(ReasoningStep(
                content=f"{{{{THEREFORE}}}} $({a} - {b}) \\mod {m} = {result}$",
                operation="conclude",
            ))

        elif operation == "mult_mod":
            a = problem_data["a"]
            b = problem_data["b"]
            m = problem_data["m"]
            product = problem_data["product"]
            result = problem_data["result"]
            quotient = product // m

            steps.append(ReasoningStep(
                content=f"$({a} {SCRATCH_TIMES} {b}) \\mod {m}$",
                operation="setup",
            ))
            steps.append(ReasoningStep(
                content=f"${a} {SCRATCH_TIMES} {b} = {product}$",
                operation="multiply",
            ))
            steps.append(ReasoningStep(
                content=f"{{{{OBSERVE}}}} ${product} = {quotient} {SCRATCH_TIMES} {m} + {result}$",
                operation="divide",
            ))
            steps.append(ReasoningStep(
                content=f"{{{{THEREFORE}}}} $({a} {SCRATCH_TIMES} {b}) \\mod {m} = {result}$",
                operation="conclude",
            ))

        return tuple(steps)

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to number ranges and operation types."""
        if difficulty < 0.25:
            return {
                "min_dividend": 10,
                "max_dividend": 50,
                "min_operand": 5,
                "max_operand": 20,
                "min_mod": 3,
                "max_mod": 10,
                "operations": ["mod", "add_mod"],
            }
        elif difficulty < 0.5:
            return {
                "min_dividend": 20,
                "max_dividend": 100,
                "min_operand": 10,
                "max_operand": 30,
                "min_mod": 5,
                "max_mod": 15,
                "operations": ["mod", "add_mod", "sub_mod"],
            }
        elif difficulty < 0.75:
            return {
                "min_dividend": 50,
                "max_dividend": 200,
                "min_operand": 15,
                "max_operand": 50,
                "min_mod": 7,
                "max_mod": 20,
                "operations": ["mod", "add_mod", "sub_mod", "mult_mod"],
            }
        else:
            return {
                "min_dividend": 100,
                "max_dividend": 500,
                "min_operand": 20,
                "max_operand": 100,
                "min_mod": 11,
                "max_mod": 30,
                "operations": ["add_mod", "sub_mod", "mult_mod"],
            }

    def validate(self, problem: Problem) -> bool:
        """Validate the modular computation."""
        if problem.numeric_answer is None:
            return False
        return problem.numeric_answer >= 0


@GeneratorRegistry.register("modular_equation")
class ModularEquationGenerator(ProblemGenerator):
    """
    Generator for linear congruence equations (Stage 7).

    Produces problems like: "Solve 3x ≡ 5 (mod 7)"

    Shows solution method:
    - Find gcd(a, m)
    - Check if b is divisible by gcd (solvability condition)
    - Find modular inverse if gcd = 1
    - Compute x = a^(-1) * b mod m

    Generation strategy: Pick a, m with gcd(a, m) = 1 (for unique solution).
    """

    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: use Stage 8 strategy substages instead

    @property
    def domain(self) -> Domain:
        return Domain.NUMBER_THEORY

    @property
    def problem_types(self) -> List[str]:
        return ["linear_congruence", "modular_equation"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a linear congruence problem."""
        params = self.get_difficulty_params(difficulty)

        # Generate equation with guaranteed solution
        a, b, m, x_solution = self._generate_equation(params)

        problem_data = {
            "a": a,
            "b": b,
            "m": m,
            "x": x_solution,
        }
        steps = self.generate_reasoning(problem_data)

        # D-19: same defect on the solve side -- "What makes $10x ≡ 23 (mod
        # 27)$." was 1 draw in 10 and needed a complement the site never gave.
        question_template = spin_question(
            random, *solve_phrasings(f"${a}x \\equiv {b} \\pmod{{{m}}}$")
        )

        return Problem(
            question_template=question_template,
            steps=steps,
            answer=format_answer(x_solution),
            stage=self.stage,
            domain=self.domain,
            problem_type="linear_congruence",
            difficulty=difficulty,
            spin_slots=slots_in(question_template),
            numeric_answer=float(x_solution),
        )

    def _generate_equation(self, params: Dict[str, Any]) -> Tuple[int, int, int, int]:
        """Generate a linear congruence with known solution."""
        min_mod = params["min_mod"]
        max_mod = params["max_mod"]
        min_coeff = params["min_coeff"]
        max_coeff = params["max_coeff"]

        # Pick modulus
        m = random.randint(min_mod, max_mod)

        # Pick coefficient a coprime to m (so inverse exists)
        candidates = [a for a in range(min_coeff, max_coeff + 1) if gcd(a, m) == 1]
        if not candidates:
            candidates = [a for a in range(2, m) if gcd(a, m) == 1]
        a = random.choice(candidates)

        # Pick solution x
        x = random.randint(1, m - 1)

        # Compute b = ax mod m
        b = (a * x) % m

        return a, b, m, x

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for solving linear congruence."""
        a = problem_data["a"]
        b = problem_data["b"]
        m = problem_data["m"]
        x = problem_data["x"]

        steps = []

        # Setup
        steps.append(ReasoningStep(
            content=f"${a}x {SCRATCH_EQUIV} {b} (mod {m})$",
            operation="setup",
        ))

        # Check gcd
        g = gcd(a, m)
        steps.append(ReasoningStep(
            content=f"{{{{OBSERVE}}}} ${SCRATCH_GCD}({a}, {m}) = {g}$",
            operation="check_gcd",
        ))

        if g == 1:
            steps.append(ReasoningStep(
                content=f"{{{{BY_THEOREM}}}} Since ${SCRATCH_GCD}({a}, {m}) = 1$, unique solution exists",
                operation="theorem",
                justification="linear congruence theorem",
            ))

            # Find inverse
            a_inv = mod_inverse(a, m)
            steps.append(ReasoningStep(
                content=f"{{{{OBSERVE}}}} Find ${a}^{{-1}}$ (mod ${m}$)",
                operation="setup_inverse",
            ))

            # Show inverse verification
            steps.append(ReasoningStep(
                content=f"${a} {SCRATCH_TIMES} {a_inv} = {a * a_inv} {SCRATCH_EQUIV} 1 (mod {m})$",
                operation="verify_inverse",
            ))

            steps.append(ReasoningStep(
                content=f"{{{{THEREFORE}}}} ${a}^{{-1}} {SCRATCH_EQUIV} {a_inv} (mod {m})$",
                operation="inverse_result",
            ))

            # Compute solution
            steps.append(ReasoningStep(
                content=f"$x {SCRATCH_EQUIV} {a_inv} {SCRATCH_TIMES} {b} (mod {m})$",
                operation="multiply",
            ))

            product = a_inv * b
            steps.append(ReasoningStep(
                content=f"$x {SCRATCH_EQUIV} {product} {SCRATCH_EQUIV} {x} (mod {m})$",
                operation="reduce",
            ))

        else:
            # gcd > 1 case (we avoid generating these, but handle it)
            if b % g != 0:
                steps.append(ReasoningStep(
                    content=f"{{{{THEREFORE}}}} No solution (${g} \\nmid {b}$)",
                    operation="no_solution",
                ))
                return tuple(steps)
            else:
                steps.append(ReasoningStep(
                    content=f"${g}$ solutions exist",
                    operation="multiple_solutions",
                ))

        steps.append(ReasoningStep(
            content=f"{{{{THEREFORE}}}} $x {SCRATCH_EQUIV} {x} (mod {m})$",
            operation="conclude",
        ))

        return tuple(steps)

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to equation complexity."""
        if difficulty < 0.25:
            # Easy: small modulus, small coefficients
            return {
                "min_mod": 5,
                "max_mod": 11,
                "min_coeff": 2,
                "max_coeff": 5,
            }
        elif difficulty < 0.5:
            # Medium: slightly larger
            return {
                "min_mod": 7,
                "max_mod": 17,
                "min_coeff": 2,
                "max_coeff": 10,
            }
        elif difficulty < 0.75:
            # Hard: larger modulus
            return {
                "min_mod": 11,
                "max_mod": 23,
                "min_coeff": 3,
                "max_coeff": 15,
            }
        else:
            # Very hard: large primes
            return {
                "min_mod": 17,
                "max_mod": 37,
                "min_coeff": 5,
                "max_coeff": 20,
            }

    def validate(self, problem: Problem) -> bool:
        """Validate the solution."""
        if problem.numeric_answer is None:
            return False
        return problem.numeric_answer >= 0


__all__ = ["ModularArithmeticGenerator", "ModularEquationGenerator"]
