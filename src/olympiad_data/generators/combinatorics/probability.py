"""
Basic probability generators for Stage 8 combinatorics.

This module provides generators for:
- Simple probability with equally likely outcomes
- Probability with combinations
- Probability with counting
"""

import random
from math import gcd, comb
from typing import Dict, Any, List, Optional, Tuple

from olympiad_data.generators.base import (
    ProblemGenerator,
    Problem,
    ReasoningStep,
    Domain,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.symbol_spin import SCRATCH_TIMES, SCRATCH_DIV


def simplify_fraction(numerator: int, denominator: int) -> Tuple[int, int]:
    """Simplify a fraction to lowest terms."""
    if numerator == 0:
        return (0, 1)
    common = gcd(numerator, denominator)
    return (numerator // common, denominator // common)


def fraction_to_latex(numerator: int, denominator: int) -> str:
    """Convert fraction to LaTeX string."""
    if denominator == 1:
        return str(numerator)
    return f"\\frac{{{numerator}}}{{{denominator}}}"


@GeneratorRegistry.register("basic_probability")
class BasicProbabilityGenerator(ProblemGenerator):
    """
    Generator for basic probability problems.

    Produces problems computing P(event) = favorable / total outcomes.
    Answers are always expressed as simplified fractions.

    Problem types:
    - dice_probability: Rolling dice
    - card_probability: Drawing from a deck
    - combination_probability: Choosing items with specific properties

    Difficulty scaling:
    - 0.0-0.3: Simple scenarios (dice, coins)
    - 0.3-0.6: Card drawing, larger sample spaces
    - 0.6-1.0: Combination-based probability
    """

    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: combinatorics awaits a staged rebuild

    @property
    def domain(self) -> Domain:
        return Domain.COMBINATORICS

    @property
    def problem_types(self) -> List[str]:
        return ["dice_probability", "selection_probability", "combination_probability"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a basic probability problem."""
        params = self.get_difficulty_params(difficulty)

        # Select problem type based on difficulty if not specified
        if problem_type is None:
            if difficulty < 0.3:
                problem_type = "dice_probability"
            elif difficulty < 0.6:
                problem_type = "selection_probability"
            else:
                problem_type = "combination_probability"

        if problem_type == "dice_probability":
            return self._generate_dice_problem(difficulty, params)
        elif problem_type == "selection_probability":
            return self._generate_selection_problem(difficulty, params)
        else:
            return self._generate_combination_problem(difficulty, params)

    def _generate_dice_problem(
        self,
        difficulty: float,
        params: Dict[str, Any],
    ) -> Problem:
        """Generate a dice probability problem."""
        # Single die: probability of rolling a specific value or range
        target_type = random.choice(["exact", "at_least", "at_most", "even", "odd"])

        if target_type == "exact":
            target = random.randint(1, 6)
            favorable = 1
            question = f"{{{{COMPUTE_QUERY}}}} the probability of rolling a ${target}$ on a fair six-sided die?"
            description = f"rolling exactly ${target}$"
        elif target_type == "at_least":
            target = random.randint(2, 5)
            favorable = 6 - target + 1
            question = f"{{{{COMPUTE_QUERY}}}} the probability of rolling at least ${target}$ on a fair six-sided die?"
            description = f"rolling ${target}, {target+1}, ..., 6$"
        elif target_type == "at_most":
            target = random.randint(2, 5)
            favorable = target
            question = f"{{{{COMPUTE_QUERY}}}} the probability of rolling at most ${target}$ on a fair six-sided die?"
            description = f"rolling $1, 2, ..., {target}$"
        elif target_type == "even":
            favorable = 3
            question = "{{COMPUTE_QUERY}} the probability of rolling an even number on a fair six-sided die?"
            description = "rolling $2, 4, 6$"
        else:  # odd
            favorable = 3
            question = "{{COMPUTE_QUERY}} the probability of rolling an odd number on a fair six-sided die?"
            description = "rolling $1, 3, 5$"

        total = 6
        num, den = simplify_fraction(favorable, total)

        problem_data = {
            "favorable": favorable,
            "total": total,
            "num": num,
            "den": den,
            "description": description,
        }
        steps = self._generate_dice_reasoning(problem_data)

        answer_str = fraction_to_latex(num, den)

        return Problem(
            question_template=question,
            steps=steps,
            answer=answer_str,
            stage=self.stage,
            domain=self.domain,
            problem_type="dice_probability",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(num) / float(den),
            symbolic_answer=f"{num}/{den}",
        )

    def _generate_selection_problem(
        self,
        difficulty: float,
        params: Dict[str, Any],
    ) -> Problem:
        """Generate a selection probability problem."""
        # Selecting items from a group
        total_items = random.randint(params["min_total"], params["max_total"])
        special_items = random.randint(1, total_items // 2)

        # Probability of selecting one special item
        num, den = simplify_fraction(special_items, total_items)

        question = f"{{{{COMPUTE_QUERY}}}} the probability of selecting a marked item from a bag with ${special_items}$ marked and ${total_items - special_items}$ unmarked items?"

        problem_data = {
            "favorable": special_items,
            "total": total_items,
            "num": num,
            "den": den,
            "unmarked": total_items - special_items,
        }
        steps = self._generate_selection_reasoning(problem_data)

        answer_str = fraction_to_latex(num, den)

        return Problem(
            question_template=question,
            steps=steps,
            answer=answer_str,
            stage=self.stage,
            domain=self.domain,
            problem_type="selection_probability",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(num) / float(den),
            symbolic_answer=f"{num}/{den}",
        )

    def _generate_combination_problem(
        self,
        difficulty: float,
        params: Dict[str, Any],
    ) -> Problem:
        """Generate a combination-based probability problem."""
        # Choose k items from n, some are special
        n = random.randint(params["min_n"], params["max_n"])
        special = random.randint(2, n // 2)
        regular = n - special
        k = random.randint(1, min(3, special))  # Choose at most k special items

        # Probability of choosing exactly k special items from total when selecting k items
        # P = C(special, k) / C(n, k)
        favorable = comb(special, k)
        total_ways = comb(n, k)

        num, den = simplify_fraction(favorable, total_ways)

        question = f"{{{{COMPUTE_QUERY}}}} the probability of selecting ${k}$ special items when choosing ${k}$ items from ${special}$ special and ${regular}$ regular items?"

        problem_data = {
            "n": n,
            "special": special,
            "regular": regular,
            "k": k,
            "favorable": favorable,
            "total_ways": total_ways,
            "num": num,
            "den": den,
        }
        steps = self._generate_combination_reasoning(problem_data)

        answer_str = fraction_to_latex(num, den)

        return Problem(
            question_template=question,
            steps=steps,
            answer=answer_str,
            stage=self.stage,
            domain=self.domain,
            problem_type="combination_probability",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(num) / float(den),
            symbolic_answer=f"{num}/{den}",
        )

    def _generate_dice_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning for dice probability."""
        favorable = problem_data["favorable"]
        total = problem_data["total"]
        num = problem_data["num"]
        den = problem_data["den"]
        description = problem_data["description"]

        steps = [
            ReasoningStep(
                content=f"$|S| = {total}$",
                operation="identify_sample_space",
                justification="sample space",
            ),
            ReasoningStep(
                content=f"$|E| = {favorable}$ ({description})",
                operation="count_favorable",
                justification="favorable outcomes",
            ),
            ReasoningStep(
                content=f"$P = \\frac{{favorable}}{{total}} = \\frac{{{favorable}}}{{{total}}}$",
                operation="apply_formula",
            ),
        ]

        # Add simplification step if needed
        if favorable != num or total != den:
            steps.append(ReasoningStep(
                content=f"$= {fraction_to_latex(num, den)}$",
                operation="simplify",
            ))

        steps.append(ReasoningStep(
            content=f"{{{{THEREFORE}}}} $P = {fraction_to_latex(num, den)}$",
            operation="conclude",
        ))

        return tuple(steps)

    def _generate_selection_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning for selection probability."""
        favorable = problem_data["favorable"]
        total = problem_data["total"]
        num = problem_data["num"]
        den = problem_data["den"]

        steps = [
            ReasoningStep(
                content=f"$|S| = {total}$",
                operation="identify_total",
                justification="sample space",
            ),
            ReasoningStep(
                content=f"$|E| = {favorable}$",
                operation="count_favorable",
                justification="favorable outcomes",
            ),
            ReasoningStep(
                content=f"$P = \\frac{{{favorable}}}{{{total}}}$",
                operation="apply_formula",
            ),
        ]

        # Add simplification step if needed
        if favorable != num or total != den:
            steps.append(ReasoningStep(
                content=f"$= {fraction_to_latex(num, den)}$",
                operation="simplify",
            ))

        steps.append(ReasoningStep(
            content=f"{{{{THEREFORE}}}} $P = {fraction_to_latex(num, den)}$",
            operation="conclude",
        ))

        return tuple(steps)

    def _generate_combination_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning for combination probability."""
        n = problem_data["n"]
        special = problem_data["special"]
        k = problem_data["k"]
        favorable = problem_data["favorable"]
        total_ways = problem_data["total_ways"]
        num = problem_data["num"]
        den = problem_data["den"]

        steps = [
            ReasoningStep(
                content=f"$\\binom{{{n}}}{{{k}}} = {total_ways}$",
                operation="count_total",
                justification="total combinations",
            ),
            ReasoningStep(
                content=f"$\\binom{{{special}}}{{{k}}} = {favorable}$",
                operation="count_favorable",
                justification="favorable combinations",
            ),
            ReasoningStep(
                content=f"$P = \\frac{{\\binom{{{special}}}{{{k}}}}}{{\\binom{{{n}}}{{{k}}}}} = \\frac{{{favorable}}}{{{total_ways}}}$",
                operation="apply_formula",
            ),
        ]

        # Add simplification step if needed
        if favorable != num or total_ways != den:
            steps.append(ReasoningStep(
                content=f"$= {fraction_to_latex(num, den)}$",
                operation="simplify",
            ))

        steps.append(ReasoningStep(
            content=f"{{{{THEREFORE}}}} $P = {fraction_to_latex(num, den)}$",
            operation="conclude",
        ))

        return tuple(steps)

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps (dispatcher)."""
        # This is called by the ABC but our specific methods handle reasoning
        # Return empty tuple as fallback
        return tuple()

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to probability parameters."""
        if difficulty < 0.3:
            return {"min_total": 6, "max_total": 10, "min_n": 5, "max_n": 8}
        elif difficulty < 0.6:
            return {"min_total": 8, "max_total": 15, "min_n": 6, "max_n": 10}
        else:
            return {"min_total": 10, "max_total": 20, "min_n": 8, "max_n": 12}

    def validate(self, problem: Problem) -> bool:
        """Validate the probability problem."""
        if problem.numeric_answer is None:
            return False
        # Probability must be between 0 and 1 inclusive
        return 0.0 <= problem.numeric_answer <= 1.0


__all__ = [
    "BasicProbabilityGenerator",
]
