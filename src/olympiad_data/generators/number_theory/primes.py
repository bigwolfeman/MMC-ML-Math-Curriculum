"""
Prime number generators for Stage 7 Number Theory.

This module provides generators for:
- Prime factorization (find the prime factors of N)
- Primality testing (is N prime?)
"""

import random
from math import isqrt
from typing import Dict, Any, List, Optional, Tuple

from olympiad_data.generators.base import (
    ProblemGenerator,
    Problem,
    ReasoningStep,
    Domain,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.symbol_spin import SCRATCH_TIMES, SCRATCH_DIV


# Small primes for generation and testing
SMALL_PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]


def is_prime(n: int) -> bool:
    """Check if a number is prime."""
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    for i in range(3, isqrt(n) + 1, 2):
        if n % i == 0:
            return False
    return True


def prime_factorization(n: int) -> List[Tuple[int, int]]:
    """
    Return prime factorization as list of (prime, exponent) tuples.
    E.g., 60 -> [(2, 2), (3, 1), (5, 1)]
    """
    if n < 2:
        return []

    factors = []
    d = 2
    while d * d <= n:
        exp = 0
        while n % d == 0:
            exp += 1
            n //= d
        if exp > 0:
            factors.append((d, exp))
        d += 1
    if n > 1:
        factors.append((n, 1))
    return factors


def format_factorization(factors: List[Tuple[int, int]]) -> str:
    """Format factorization as LaTeX string."""
    parts = []
    for prime, exp in factors:
        if exp == 1:
            parts.append(str(prime))
        else:
            parts.append(f"{prime}^{{{exp}}}")
    return f" {SCRATCH_TIMES} ".join(parts)


@GeneratorRegistry.register("prime_factorization")
class PrimeFactorizationGenerator(ProblemGenerator):
    """
    Generator for prime factorization problems (Stage 7).

    Produces problems like: "Find the prime factorization of 60."

    Shows factor tree reasoning:
    - Start with the number
    - Divide by smallest prime factor
    - Continue until all factors are prime
    - Express result as product of prime powers

    Generation strategy: Pick small primes, generate product.
    This ensures factorizations are tractable.
    """

    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: use Stage 8 strategy substages instead

    @property
    def domain(self) -> Domain:
        return Domain.NUMBER_THEORY

    @property
    def problem_types(self) -> List[str]:
        return ["prime_factorization"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a prime factorization problem."""
        params = self.get_difficulty_params(difficulty)

        # Generate by picking primes and their exponents
        n, chosen_factors = self._generate_composite(params)

        problem_data = {
            "n": n,
            "factors": chosen_factors,
        }
        steps = self.generate_reasoning(problem_data)

        # Format answer as LaTeX
        answer = format_factorization(chosen_factors)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} the prime factorization of ${n}$.",
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type="prime_factorization",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(n),
            symbolic_answer=answer,
        )

    def _generate_composite(
        self,
        params: Dict[str, Any],
    ) -> Tuple[int, List[Tuple[int, int]]]:
        """Generate a composite number with known factorization."""
        num_primes = params["num_primes"]
        max_exp = params["max_exp"]
        available_primes = params["primes"]

        # Pick distinct primes
        chosen_primes = random.sample(available_primes, min(num_primes, len(available_primes)))
        chosen_primes.sort()

        # Assign exponents
        factors = []
        n = 1
        for p in chosen_primes:
            exp = random.randint(1, max_exp)
            factors.append((p, exp))
            n *= p ** exp

        return n, factors

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps showing factor tree."""
        n = problem_data["n"]
        factors = problem_data["factors"]

        steps = []

        # Initial setup
        steps.append(ReasoningStep(
            content=f"{{{{OBSERVE}}}} Factor ${n}$ into primes",
            operation="setup",
        ))

        # Show division steps
        current = n
        factor_steps = []
        for prime, exp in factors:
            for _ in range(exp):
                quotient = current // prime
                factor_steps.append((current, prime, quotient))
                current = quotient

        # Show the factor tree as division steps
        for i, (dividend, divisor, quotient) in enumerate(factor_steps[:6]):  # Limit steps for readability
            steps.append(ReasoningStep(
                content=f"${dividend} = {divisor} {SCRATCH_TIMES} {quotient}$",
                operation="divide",
            ))

        if len(factor_steps) > 6:
            steps.append(ReasoningStep(
                content=f"{{{{OBSERVE}}}} Continue factoring...",
                operation="continue",
            ))

        # Show collected prime factors
        all_primes = []
        for prime, exp in factors:
            all_primes.extend([str(prime)] * exp)
        primes_str = f" {SCRATCH_TIMES} ".join(all_primes)
        steps.append(ReasoningStep(
            content=f"$= {primes_str}$",
            operation="collect",
        ))

        # Final answer with exponents
        answer = format_factorization(factors)
        steps.append(ReasoningStep(
            content=f"{{{{THEREFORE}}}} ${n} = {answer}$",
            operation="conclude",
        ))

        return tuple(steps)

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to factorization complexity."""
        if difficulty < 0.25:
            # Easy: product of 2 small primes
            return {
                "num_primes": 2,
                "max_exp": 2,
                "primes": [2, 3, 5],
            }
        elif difficulty < 0.5:
            # Medium: 2-3 primes, small exponents
            return {
                "num_primes": random.randint(2, 3),
                "max_exp": 2,
                "primes": [2, 3, 5, 7],
            }
        elif difficulty < 0.75:
            # Hard: 2-3 primes, larger exponents
            return {
                "num_primes": random.randint(2, 3),
                "max_exp": 3,
                "primes": [2, 3, 5, 7, 11],
            }
        else:
            # Very hard: more primes
            return {
                "num_primes": random.randint(3, 4),
                "max_exp": 3,
                "primes": [2, 3, 5, 7, 11, 13],
            }

    def validate(self, problem: Problem) -> bool:
        """Validate the factorization is correct."""
        if problem.numeric_answer is None:
            return False
        n = int(problem.numeric_answer)
        # Verify n is composite (has at least 2 prime factors counting multiplicity)
        factors = prime_factorization(n)
        total_exp = sum(exp for _, exp in factors)
        return total_exp >= 2


@GeneratorRegistry.register("is_prime")
class IsPrimeGenerator(ProblemGenerator):
    """
    Generator for primality testing problems (Stage 7).

    Produces problems like: "Is 37 prime?"

    Shows trial division reasoning:
    - Check divisibility by primes up to sqrt(n)
    - If none divide, the number is prime
    - If one divides, show the factor

    Generation strategy: Randomly choose prime or composite.
    """

    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: use Stage 8 strategy substages instead

    @property
    def domain(self) -> Domain:
        return Domain.NUMBER_THEORY

    @property
    def problem_types(self) -> List[str]:
        return ["is_prime", "primality_test"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a primality testing problem."""
        params = self.get_difficulty_params(difficulty)

        # Decide if we generate a prime or composite
        generate_prime = random.choice([True, False])

        if generate_prime:
            n = self._generate_prime(params)
        else:
            n = self._generate_composite(params)

        is_prime_result = is_prime(n)

        problem_data = {
            "n": n,
            "is_prime": is_prime_result,
        }
        steps = self.generate_reasoning(problem_data)

        answer = "Yes" if is_prime_result else "No"

        return Problem(
            question_template=f"Is ${n}$ prime?",
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type="is_prime",
            difficulty=difficulty,
            spin_slots={},
            numeric_answer=1.0 if is_prime_result else 0.0,
        )

    def _generate_prime(self, params: Dict[str, Any]) -> int:
        """Generate a prime in the given range."""
        min_val = params["min_val"]
        max_val = params["max_val"]

        # Try to find a prime in range
        candidates = [n for n in range(min_val, max_val + 1) if is_prime(n)]
        if candidates:
            return random.choice(candidates)
        # Fallback to a known prime
        return random.choice([n for n in SMALL_PRIMES if min_val <= n <= max_val] or [17])

    def _generate_composite(self, params: Dict[str, Any]) -> int:
        """Generate a composite in the given range."""
        min_val = params["min_val"]
        max_val = params["max_val"]

        # Try to find a composite in range
        candidates = [n for n in range(max(4, min_val), max_val + 1) if not is_prime(n)]
        if candidates:
            return random.choice(candidates)
        # Fallback: create a small composite
        return random.choice([4, 6, 8, 9, 10, 12])

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps showing primality test."""
        n = problem_data["n"]
        is_prime_result = problem_data["is_prime"]

        steps = []

        # Setup
        sqrt_n = isqrt(n)
        steps.append(ReasoningStep(
            content=f"{{{{OBSERVE}}}} To test if ${n}$ is prime, check divisibility by primes up to $\\sqrt{{{n}}} \\approx {sqrt_n}$",
            operation="setup",
        ))

        # Check small primes
        primes_to_check = [p for p in SMALL_PRIMES if p <= sqrt_n]
        if not primes_to_check:
            primes_to_check = [2]

        # Show checks (limit for readability)
        divisor_found = None
        for p in primes_to_check[:5]:
            if n % p == 0 and n != p:
                divisor_found = p
                steps.append(ReasoningStep(
                    content=f"${n} {SCRATCH_DIV} {p} = {n // p}$ (divides evenly)",
                    operation="check",
                ))
                break
            else:
                steps.append(ReasoningStep(
                    content=f"${n} {SCRATCH_DIV} {p}$: not divisible",
                    operation="check",
                ))

        if is_prime_result:
            if len(primes_to_check) > 5:
                steps.append(ReasoningStep(
                    content=f"{{{{OBSERVE}}}} Continue checking... no prime divisors found",
                    operation="continue",
                ))
            steps.append(ReasoningStep(
                content=f"{{{{THEREFORE}}}} ${n}$ is prime",
                operation="conclude",
            ))
        else:
            if divisor_found:
                steps.append(ReasoningStep(
                    content=f"{{{{BY_THEOREM}}}} Since ${divisor_found}$ divides ${n}$, it is composite",
                    operation="factor",
                    justification="definition of composite",
                ))
            steps.append(ReasoningStep(
                content=f"{{{{THEREFORE}}}} ${n}$ is not prime",
                operation="conclude",
            ))

        return tuple(steps)

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to number ranges."""
        if difficulty < 0.3:
            # Easy: small numbers
            return {"min_val": 10, "max_val": 50}
        elif difficulty < 0.6:
            # Medium: two-digit numbers
            return {"min_val": 30, "max_val": 100}
        elif difficulty < 0.85:
            # Hard: larger two-digit
            return {"min_val": 50, "max_val": 200}
        else:
            # Very hard: three-digit
            return {"min_val": 100, "max_val": 500}

    def validate(self, problem: Problem) -> bool:
        """Validate the primality answer."""
        return problem.numeric_answer in [0.0, 1.0]


__all__ = ["PrimeFactorizationGenerator", "IsPrimeGenerator"]
