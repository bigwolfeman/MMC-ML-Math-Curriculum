"""Stage 19 mixed / AIME assembly generators (canonical trace-DSL rewrite).

2026-07-19 trace-grammar rewrite (band_B family_19). The pre-rewrite generators
glued a decorative parity lemma (``branch_exhaustive: modulus=2``) onto every
assembly, discarded the computed value into a constant ``proof assembled``
answer, and hard-coded the "sampled" CRT pair. This rewrite:

- builds every trace through :class:`olympiad_data.generators.trace_dsl.Trace`
  (closed vocabulary, grounded literals, prose guard);
- kills the fake parity leaf and the multi-lemma assemble scaffolding on the
  single-leaf lanes (19.1/2/3/4/6/9); each keeps exactly one oracle-recomputed
  leaf and answers the certified numeric value;
- keeps the three genuine multi-leaf assemblies (19.5/7/8) as honest C3, with
  19.5's CRT pair now sampled and its answer consuming BOTH leaves
  (``AB^2 + (x mod m1·m2)``).

Certification (olympiad_certified policy):
  C2 single-leaf: 19.1 algebra_affine_value, 19.2 nt_crt_pair,
    19.3 geometry_coordinate_distance, 19.4 combinatorics_exact_count,
    19.6 algebra_inequality_gap, 19.9 geometry_cyclic_angle_relation.
  C3 two-leaf assembly: 19.5 (distance + CRT), 19.7 (mod-p case + QR refutation),
    19.8 (two parity coverages).

Proof-verdict lanes 19.7/19.8 answer a proof conclusion ("contradiction
assembled" / "unreachable: r0≠r1") rather than a free numeric value — that is
inherent to an impossibility proof; diversity is carried by the sampled
modulus/target/state and the trace, not the answer channel.
"""

from __future__ import annotations

import math
import random
from typing import Optional

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_dsl import (
    Trace,
    _OPS,
    _needs_relation,
    register_op,
)

# trace_ops_assembly registers the proof-assembly ops (claim/lemma/depends_on/
# verified_by/assemble) with real validators as an import side effect.
import olympiad_data.generators.trace_ops_assembly  # noqa: F401

__all__ = [
    "AimeAlgebraAssemblyGenerator",
    "AimeNumberTheoryAssemblyGenerator",
    "AimeGeometryAssemblyGenerator",
    "AimeCombinatoricsAssemblyGenerator",
    "MixedTwoDomainAssemblyGenerator",
    "ProofAlgebraAssemblyGenerator",
    "ProofNumberTheoryAssemblyGenerator",
    "ProofCombinatoricsAssemblyGenerator",
    "ProofGeometryAssemblyGenerator",
]


# ``construct:`` (a resolved congruence class) and ``derive_property:`` (a
# theorem-application ledger line) are proof-state surfaces the number-theory /
# geometry oracles already parse. Register them on the trace_dsl vocabulary so
# the builder accepts them. Registration is idempotent.
for _op in ("construct", "derive_property"):
    if _op not in _OPS:
        register_op(_op, _needs_relation)


_BORDERS = (0, 1, 2, 3, 4, 5, 9, 10, 11, 24, 25, 99, 100, 101, 999, 1_000)
_POS_BORDERS = (1, 2, 3, 4, 5, 9, 10, 11, 24, 25, 99, 100, 101, 999, 1_000)
# Small coprime moduli for the CRT lanes (pairwise gcd resolved at sample time).
_CRT_MODULI = (3, 4, 5, 7, 9, 11, 13, 16, 25, 99, 100, 101)


def _fmt(value: int) -> str:
    return f"{value:,}"


def _question(rng: random.Random, templates: tuple[str, ...], **kwargs: object) -> str:
    return rng.choice(templates).format(**kwargs)


def _selected_problem_type(rng: random.Random, requested: str | None, allowed: list[str]) -> str:
    if requested in allowed:
        return requested
    return rng.choice(tuple(allowed))


def _coprime_pair(rng: random.Random, pool: tuple[int, ...]) -> tuple[int, int]:
    m1 = rng.choice(pool)
    m2 = rng.choice([m for m in pool if math.gcd(m1, m) == 1 and m != m1])
    return m1, m2


class _Stage19Base(ProblemGenerator):
    _stage: str
    _domain: Domain
    _problem_types: list[str]

    @property
    def stage(self) -> str:
        return self._stage

    @property
    def domain(self) -> Domain:
        return self._domain

    @property
    def problem_types(self) -> list[str]:
        return self._problem_types

    def generate_reasoning(self, problem_data):
        return ()

    def _problem(
        self,
        *,
        question: str,
        steps: tuple[ReasoningStep, ...],
        answer: str,
        problem_type: str,
        numeric_answer: float | None = None,
    ) -> Problem:
        return Problem(
            question_template=question,
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=1.0,
            numeric_answer=numeric_answer,
            symbolic_answer=answer,
        )


# ---------------------------------------------------------------------------
# 19.1 — affine value (single leaf, C2 via algebra_affine_value)
# ---------------------------------------------------------------------------
@GeneratorRegistry.register("aime_algebra_19_1")
class AimeAlgebraAssemblyGenerator(_Stage19Base):
    _stage = "19.1"
    _domain = Domain.ALGEBRA
    _problem_types = [
        "affine_value_assembly",
        "boundary_affine_assembly",
        "positive_slope_assembly",
        "large_target_affine_assembly",
    ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected_type = _selected_problem_type(rng, problem_type, self.problem_types)
        slope = rng.choice((1, 2, 3, 5, 7, 9, 10, 99))
        intercept = rng.choice(_BORDERS)
        target_pool = _POS_BORDERS
        if selected_type == "large_target_affine_assembly":
            target_pool = (99, 100, 101, 999, 1_000)
        target = rng.choice(target_pool)
        product = slope * target
        value = product + intercept
        question = _question(
            rng,
            (
                "Compute $f({target})$ for $f(x)={slope}x+{intercept}$.",
                "Evaluate the affine map $f(x)={slope}x+{intercept}$ at $x={target}$.",
                "Certify the value of $f(x)={slope}x+{intercept}$ at $x={target}$.",
                "For $f(x)={slope}x+{intercept}$, find $f({target})$.",
                "What is $f({target})$ when $f(x)={slope}x+{intercept}$?",
                "Recompute $f({target})$ for the affine function $f(x)={slope}x+{intercept}$.",
            ),
            slope=_fmt(slope),
            intercept=_fmt(intercept),
            target=_fmt(target),
        )
        trace = (
            Trace(question, max_lines=8)
            .given(f"f(x)={_fmt(slope)}x+{_fmt(intercept)}; x={_fmt(target)}")
            .goal(f"f({_fmt(target)})")
            .route("affine_value")
            .eval(f"{_fmt(slope)}·{_fmt(target)}={_fmt(product)}")
            .eval(f"{_fmt(product)}+{_fmt(intercept)}={_fmt(value)}")
            .atom(
                "prove_leaf",
                f"L_aff affine_value f(x)={_fmt(slope)}x+{_fmt(intercept)} target={_fmt(target)} value={_fmt(value)}",
            )
            .check(f"{_fmt(value)}−{_fmt(intercept)}={_fmt(product)}={_fmt(slope)}·{_fmt(target)}")
            .answer(_fmt(value))
        )
        return self._problem(
            question=question,
            steps=trace.build(),
            answer=_fmt(value),
            problem_type=selected_type,
            numeric_answer=float(value),
        )


# ---------------------------------------------------------------------------
# 19.2 — CRT merge (single leaf, C2 via nt_crt_pair; merge is executed)
# ---------------------------------------------------------------------------
@GeneratorRegistry.register("aime_number_theory_19_2")
class AimeNumberTheoryAssemblyGenerator(_Stage19Base):
    _stage = "19.2"
    _domain = Domain.NUMBER_THEORY
    _problem_types = [
        "crt_answer_assembly",
        "small_modulus_crt_assembly",
        "large_modulus_crt_assembly",
        "residue_boundary_crt_assembly",
    ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected_type = _selected_problem_type(rng, problem_type, self.problem_types)
        pool = _CRT_MODULI
        if selected_type == "small_modulus_crt_assembly":
            pool = (3, 4, 5, 7, 9, 11, 13)
        elif selected_type == "large_modulus_crt_assembly":
            pool = (11, 13, 16, 25, 99, 100, 101)
        m1, m2 = _coprime_pair(rng, pool)
        a = rng.randrange(m1)
        b = rng.randrange(m2)
        if selected_type == "residue_boundary_crt_assembly":
            a = rng.choice((0, m1 - 1))
            b = rng.choice((0, m2 - 1))
        modulus = m1 * m2
        inv = pow(m1, -1, m2)
        t = ((b - a) * inv) % m2
        x = (a + m1 * t) % modulus
        question = _question(
            rng,
            (
                "Solve $x\\equiv {a}\\ (\\mathrm{{mod}}\\ {m1})$, $x\\equiv {b}\\ (\\mathrm{{mod}}\\ {m2})$; give $x \\bmod {modulus}$.",
                "Merge $x\\equiv {a}\\ (\\mathrm{{mod}}\\ {m1})$ and $x\\equiv {b}\\ (\\mathrm{{mod}}\\ {m2})$ into one class mod {modulus}.",
                "Find the residue $x \\bmod {modulus}$ with $x\\equiv {a}\\ (\\mathrm{{mod}}\\ {m1})$ and $x\\equiv {b}\\ (\\mathrm{{mod}}\\ {m2})$.",
                "Apply CRT to $x\\equiv {a}\\ (\\mathrm{{mod}}\\ {m1})$, $x\\equiv {b}\\ (\\mathrm{{mod}}\\ {m2})$ and report $x \\bmod {modulus}$.",
                "What is $x \\bmod {modulus}$ if $x\\equiv {a}\\ (\\mathrm{{mod}}\\ {m1})$ and $x\\equiv {b}\\ (\\mathrm{{mod}}\\ {m2})$?",
            ),
            a=_fmt(a),
            b=_fmt(b),
            m1=_fmt(m1),
            m2=_fmt(m2),
            modulus=_fmt(modulus),
        )
        answer = f"{_fmt(x)} mod {_fmt(modulus)}"
        trace = (
            Trace(question, max_lines=11)
            .given(f"x=={_fmt(a)} mod {_fmt(m1)}, x=={_fmt(b)} mod {_fmt(m2)}")
            .goal(f"x mod {_fmt(modulus)}")
            .route("crt_merge")
            .gate(f"\\gcd({_fmt(m1)},{_fmt(m2)})=1")
            .eval(f"{_fmt(m1)}·{_fmt(inv)}≡1 mod {_fmt(m2)}")
            .eval(f"t=({_fmt(b)}−{_fmt(a)})·{_fmt(inv)} mod {_fmt(m2)}={_fmt(t)}")
            .eval(f"x={_fmt(a)}+{_fmt(m1)}·{_fmt(t)}={_fmt(x)}")
            .atom("construct", f"x=={_fmt(x)} mod {_fmt(modulus)}")
            .check(f"{_fmt(x)} mod {_fmt(m1)}={_fmt(a)}; {_fmt(x)} mod {_fmt(m2)}={_fmt(b)}")
            .answer(answer)
        )
        return self._problem(
            question=question,
            steps=trace.build(),
            answer=answer,
            problem_type=selected_type,
        )


# ---------------------------------------------------------------------------
# 19.3 — coordinate squared distance (single leaf, C2 via geometry oracle)
# ---------------------------------------------------------------------------
@GeneratorRegistry.register("aime_geometry_19_3")
class AimeGeometryAssemblyGenerator(_Stage19Base):
    _stage = "19.3"
    _domain = Domain.GEOMETRY
    _problem_types = [
        "distance_answer_assembly",
        "axis_distance_assembly",
        "large_offset_distance_assembly",
        "diagonal_distance_assembly",
    ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected_type = _selected_problem_type(rng, problem_type, self.problem_types)
        dx_pool = _POS_BORDERS
        dy_pool = (0, 1, 2, 9, 10, 99, 100, 999)
        if selected_type == "axis_distance_assembly":
            dy_pool = (0,)
        elif selected_type == "large_offset_distance_assembly":
            dx_pool = (99, 100, 101, 999, 1_000)
            dy_pool = (99, 100, 999)
        elif selected_type == "diagonal_distance_assembly":
            dx_pool = (1, 2, 9, 10, 99, 100)
            dy_pool = dx_pool
        dx = rng.choice(dx_pool)
        dy = rng.choice(dy_pool)
        d2 = dx * dx + dy * dy
        question = _question(
            rng,
            (
                "Point $B=({dx},{dy})$ and $A=(0,0)$. Find $AB^2$.",
                "What is the squared distance from $(0,0)$ to $({dx},{dy})$?",
                "Compute $AB^2$ for $A=(0,0)$, $B=({dx},{dy})$.",
                "Given $A=(0,0)$ and $B=({dx},{dy})$, report $AB^2$.",
                "Find $|AB|^2$ where $A$ is the origin and $B=({dx},{dy})$.",
            ),
            dx=_fmt(dx),
            dy=_fmt(dy),
        )
        trace = (
            Trace(question, max_lines=8)
            .given(f"A=(0,0), B=({_fmt(dx)},{_fmt(dy)})")
            .goal("AB^2")
            .route("coordinate_distance")
            .atom("claim", f"L1 AB^2={_fmt(dx)}^2+{_fmt(dy)}^2")
            .eval(f"{_fmt(dx)}^2+{_fmt(dy)}^2={_fmt(dx * dx)}+{_fmt(dy * dy)}={_fmt(d2)}")
            .check(f"AB^2={_fmt(d2)}")
            .answer(_fmt(d2))
        )
        return self._problem(
            question=question,
            steps=trace.build(),
            answer=_fmt(d2),
            problem_type=selected_type,
            numeric_answer=float(d2),
        )


# ---------------------------------------------------------------------------
# 19.4 — subsets containing a marked element (single leaf, C2 via combinatorics)
# ---------------------------------------------------------------------------
@GeneratorRegistry.register("aime_combinatorics_19_4")
class AimeCombinatoricsAssemblyGenerator(_Stage19Base):
    _stage = "19.4"
    _domain = Domain.COMBINATORICS
    _problem_types = [
        "subsets_containing_marked_element",
        "small_set_subset_assembly",
        "large_set_subset_assembly",
        "boundary_set_subset_assembly",
    ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected_type = _selected_problem_type(rng, problem_type, self.problem_types)
        n_pool = tuple(range(2, 21)) + (24, 25, 30, 40, 50, 64, 99, 100)
        if selected_type == "small_set_subset_assembly":
            n_pool = tuple(range(2, 16))
        elif selected_type == "large_set_subset_assembly":
            n_pool = (16, 18, 20, 24, 25, 30, 32, 40, 48, 50, 64, 96, 99, 100)
        elif selected_type == "boundary_set_subset_assembly":
            n_pool = (2, 3, 4, 5, 97, 98, 99, 100, 101)
        n = rng.choice(n_pool)
        free = n - 1
        count = 2 ** free
        question = _question(
            rng,
            (
                "How many subsets of an {n}-element set contain element 1?",
                "Count the subsets of a size-{n} set that include a fixed marked element.",
                "A subset of an {n}-element set must contain element 1. How many are there?",
                "From a set of size {n}, how many subsets contain a given element?",
                "Determine the number of subsets of an {n}-element set that include element 1.",
            ),
            n=_fmt(n),
        )
        trace = (
            Trace(question, max_lines=8)
            .given(f"set_size={_fmt(n)}, forced_elements=1")
            .goal("subset count")
            .route("complement_free_choice")
            .rw(f"count=2^({_fmt(n)}−1)")
            .eval(f"2^{_fmt(free)}={_fmt(count)}")
            .atom("lemma", f"L_count subset|forced: 2^({_fmt(n)}−1)={_fmt(count)}")
            .check(f"{_fmt(count)}·2={_fmt(count * 2)}=2^{_fmt(n)}")
            .answer(_fmt(count))
        )
        return self._problem(
            question=question,
            steps=trace.build(),
            answer=_fmt(count),
            problem_type=selected_type,
            numeric_answer=float(count),
        )


# ---------------------------------------------------------------------------
# 19.5 — genuine two-domain C3: distance leaf + CRT leaf, answer consumes BOTH
# ---------------------------------------------------------------------------
@GeneratorRegistry.register("mixed_two_domain_19_5")
class MixedTwoDomainAssemblyGenerator(_Stage19Base):
    _stage = "19.5"
    _domain = Domain.COMPETITION
    _problem_types = [
        "modular_count_handoff",
        "geometry_crt_handoff",
        "large_metric_crt_handoff",
        "boundary_metric_crt_handoff",
    ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected_type = _selected_problem_type(rng, problem_type, self.problem_types)
        dx_pool = (3, 4, 5, 9, 10, 99, 100)
        dy_pool = (4, 5, 10, 99, 100)
        if selected_type == "large_metric_crt_handoff":
            dx_pool = (99, 100)
            dy_pool = (99, 100)
        elif selected_type == "boundary_metric_crt_handoff":
            dx_pool = (9, 10, 99, 100)
            dy_pool = (10, 100)
        dx = rng.choice(dx_pool)
        dy = rng.choice(dy_pool)
        d2 = dx * dx + dy * dy

        m1, m2 = _coprime_pair(rng, (3, 4, 5, 7, 9, 11))
        a = rng.randrange(m1)
        b = rng.randrange(m2)
        modulus = m1 * m2
        inv = pow(m1, -1, m2)
        t = ((b - a) * inv) % m2
        x = (a + m1 * t) % modulus
        combined = d2 + x

        question = _question(
            rng,
            (
                "$A=(0,0)$, $B=({dx},{dy})$; and $x\\equiv {a}$ (mod {m1}), $x\\equiv {b}$ (mod {m2}). "
                "Report $AB^2+(x\\bmod {modulus})$.",
                "Combine the metric leaf $AB^2$ for $B=({dx},{dy})$ with the CRT class of "
                "$x\\equiv {a}$ (mod {m1}), $x\\equiv {b}$ (mod {m2}); give $AB^2+(x\\bmod {modulus})$.",
                "With $A=(0,0)$, $B=({dx},{dy})$ and $x\\equiv {a}$ (mod {m1}), $x\\equiv {b}$ (mod {m2}), "
                "compute $AB^2+(x\\bmod {modulus})$.",
                "Assemble $AB^2$ from $B=({dx},{dy})$ and the merged residue of "
                "$x\\equiv {a}$ (mod {m1}), $x\\equiv {b}$ (mod {m2}); report their sum modulo nothing (exact).",
            ),
            dx=_fmt(dx),
            dy=_fmt(dy),
            a=_fmt(a),
            b=_fmt(b),
            m1=_fmt(m1),
            m2=_fmt(m2),
            modulus=_fmt(modulus),
        )
        trace = (
            Trace(question, max_lines=18)
            .given(
                f"A=(0,0), B=({_fmt(dx)},{_fmt(dy)}); "
                f"x=={_fmt(a)} mod {_fmt(m1)}, x=={_fmt(b)} mod {_fmt(m2)}"
            )
            .goal("AB^2+xmerge")
            .route("two_leaf_handoff")
            .atom("claim", f"L1 AB^2={_fmt(dx)}^2+{_fmt(dy)}^2")
            .eval(f"{_fmt(dx)}^2+{_fmt(dy)}^2={_fmt(d2)}")
            .check(f"AB^2={_fmt(d2)}")
            .eval(f"x={_fmt(a)}+{_fmt(m1)}·{_fmt(t)}={_fmt(x)}")
            .atom("construct", f"x=={_fmt(x)} mod {_fmt(modulus)}")
            .atom("lemma", "L_dist: squared-distance AB^2 ✓")
            .atom("lemma", "L_crt: crt merge ✓")
            .atom("depends_on", "L_crt <- {L_dist}")
            .atom("verified_by", "L_dist <- geometry_coordinate_distance")
            .atom("verified_by", "L_crt <- nt_crt_pair")
            .atom("assemble", "target <- {L_dist,L_crt}")
            .eval(f"{_fmt(d2)}+{_fmt(x)}={_fmt(combined)}")
            .check("deps={L_dist,L_crt}")
            .answer(_fmt(combined))
        )
        return self._problem(
            question=question,
            steps=trace.build(),
            answer=_fmt(combined),
            problem_type=selected_type,
            numeric_answer=float(combined),
        )


# ---------------------------------------------------------------------------
# 19.6 — nonnegative-square gap (single leaf, C2 via algebra_inequality_gap)
# ---------------------------------------------------------------------------
@GeneratorRegistry.register("proof_olympiad_algebra_19_6")
class ProofAlgebraAssemblyGenerator(_Stage19Base):
    _stage = "19.6"
    _domain = Domain.ALGEBRA
    _problem_types = [
        "square_nonnegative_proof",
        "large_gap_square_proof",
        "domain_ledger_square_proof",
    ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected_type = _selected_problem_type(rng, problem_type, self.problem_types)
        a = abs(rng.choice(_BORDERS)) + 1
        if selected_type == "large_gap_square_proof":
            b = rng.choice((1, 2, 10, 100))
            a = rng.choice((999, 1_000, 1_001))
        else:
            b = rng.choice((1, 2, 3, 5, 10, 100))
        # Equality edge (a=b ⟹ gap=0, the attained-equality case). Kept to ~12%
        # so the constant-answer equality case never dominates a lane.
        if rng.random() < 0.12:
            b = a
        gap = (a - b) * (a - b)
        equality = "a=b" if a == b else "a!=b"
        question = _question(
            rng,
            (
                "For $a={a}$, $b={b}$ (both positive), report the certified gap $(a-b)^2$ in $a^2+b^2\\ge 2ab$.",
                "Prove $a^2+b^2\\ge 2ab$ for $a={a}$, $b={b}$ and give the gap $(a-b)^2$.",
                "What is $(a-b)^2$, the slack in $a^2+b^2\\ge 2ab$, for $a={a}$, $b={b}$?",
                "Certify the nonnegative square gap $(a-b)^2$ for positive $a={a}$, $b={b}$.",
                "Give the gap $(a-b)^2$ that proves $a^2+b^2\\ge 2ab$ at $a={a}$, $b={b}$.",
            ),
            a=_fmt(a),
            b=_fmt(b),
        )
        trace = (
            Trace(question, max_lines=8)
            .given(f"a={_fmt(a)}, b={_fmt(b)}, domain=positive")
            .goal("(a-b)^2")
            .route("nonneg_square")
            .rw("a^2+b^2−2ab=(a-b)^2")
            .eval(f"({_fmt(a)}−{_fmt(b)})^2={_fmt(gap)}")
            .atom("prove_leaf", f"L_gap inequality_gap value=(a-b)^2={_fmt(gap)} equality={equality}")
            .check(f"{_fmt(gap)}≥0")
            .answer(_fmt(gap))
        )
        return self._problem(
            question=question,
            steps=trace.build(),
            answer=_fmt(gap),
            problem_type=selected_type,
            numeric_answer=float(gap),
        )


# ---------------------------------------------------------------------------
# 19.7 — quadratic-residue DECIDE task (genuine C3: case leaf + witness/
# refutation leaf). A genuinely solvable instance is drawn ~half the time so
# the verdict is a real recomputed bit, not a foregone "always impossible"
# conclusion (answer-collapse fix, 2026-07-23). The witness value itself lives
# in the trace (so the checker can independently recompute it); the final
# answer stays a constant-but-distinct verdict string per branch, matching the
# established proof-verdict-lane convention (19.8 "unreachable: …") where
# entropy lives in the assembled trace, not the answer token.
# ---------------------------------------------------------------------------
# QR (square) residue sets and their non-residue targets, per modulus.
_QR_TABLE: dict[int, tuple[tuple[int, ...], tuple[int, ...]]] = {
    3: ((0, 1), (2,)),
    4: ((0, 1), (2, 3)),
    8: ((0, 1, 4), (2, 3, 5, 6, 7)),
}


@GeneratorRegistry.register("proof_olympiad_number_theory_19_7")
class ProofNumberTheoryAssemblyGenerator(_Stage19Base):
    _stage = "19.7"
    _domain = Domain.NUMBER_THEORY
    _problem_types = [
        "square_residue_contradiction_proof",
        "mod3_residue_contradiction",
        "mod4_residue_contradiction",
        "mod8_residue_contradiction",
    ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected_type = _selected_problem_type(rng, problem_type, self.problem_types)
        modulus_by_type = {
            "mod3_residue_contradiction": 3,
            "mod4_residue_contradiction": 4,
            "mod8_residue_contradiction": 8,
        }
        modulus = modulus_by_type.get(selected_type) or rng.choice((3, 4, 8))
        squares, nonresidues = _QR_TABLE[modulus]
        residues_set = "{" + ",".join(str(r) for r in squares) + "}"
        all_residues = "{" + ",".join(str(r) for r in range(modulus)) + "}"
        # DECIDE: draw a genuinely solvable target about half the time so the
        # impossibility claim isn't foregone — a coordinated wrong verdict (or
        # a bogus witness) must independently REFUTE (see checker below).
        is_solvable = rng.random() < 0.5
        target = rng.choice(squares) if is_solvable else rng.choice(nonresidues)
        question = _question(
            rng,
            (
                "Decide whether $x^2\\equiv {target}\\ (\\mathrm{{mod}}\\ {modulus})$ has an integer solution; exhibit $x$ if so, else prove none exists.",
                "Is $n^2\\equiv {target}\\ (\\mathrm{{mod}}\\ {modulus})$ solvable? Give a witness $n$, or prove impossibility.",
                "Using residues mod {modulus}, determine whether $x^2\\equiv {target}$ is solvable.",
                "Decide the solvability of $x^2\\equiv {target}\\ (\\mathrm{{mod}}\\ {modulus})$: witness or contradiction.",
            ),
            target=_fmt(target),
            modulus=_fmt(modulus),
        )
        if is_solvable:
            root = min(r for r in range(modulus) if (r * r) % modulus == target)
            trace = (
                Trace(question, max_lines=18)
                .given(f"P0 x integer; H x^2=={_fmt(target)} mod {_fmt(modulus)}; target_residue={_fmt(target)}")
                .goal(f"∃ n: n^2≡{_fmt(target)} mod {_fmt(modulus)}")
                .route("assumption_to_witness")
                .atom("claim", "P0 x integer")
                .atom("claim", f"H x^2=={_fmt(target)} mod {_fmt(modulus)}")
                .case(f"x mod {_fmt(modulus)} ∈ {all_residues}")
                .atom("lemma", f"L_cases: x mod {_fmt(modulus)} ∈{all_residues}")
                .atom("lemma", f"L_qr witness verified: root={_fmt(root)}; {_fmt(root)}^2≡{_fmt(target)} mod {_fmt(modulus)}")
                .atom("depends_on", "L_cases <- {P0}")
                .atom("depends_on", "L_qr <- {H,L_cases}")
                .check(
                    f"expected_solution=quadratic_residue; mode=residue_witness; "
                    f"modulus={_fmt(modulus)}; target={_fmt(target)}; residues={residues_set}; root={_fmt(root)}"
                )
                .atom("verified_by", f"L_cases <- branch_exhaustive:modulus={_fmt(modulus)},residues={all_residues}")
                .atom("verified_by", "L_qr <- nt_quadratic_residue_solvable")
                .atom("assemble", "solvable <- {L_cases,L_qr}")
                .check("deps={L_cases,L_qr}")
                .answer("solvable assembled")
            )
            answer = "solvable assembled"
        else:
            trace = (
                Trace(question, max_lines=18)
                .given(f"P0 x integer; H x^2=={_fmt(target)} mod {_fmt(modulus)}; target_residue={_fmt(target)}")
                .goal(f"∄ n: n^2≡{_fmt(target)} mod {_fmt(modulus)}")
                .route("assumption_to_contradiction")
                .atom("claim", "P0 x integer")
                .atom("claim", f"H x^2=={_fmt(target)} mod {_fmt(modulus)}")
                .case(f"x mod {_fmt(modulus)} ∈ {all_residues}")
                .atom("lemma", f"L_cases: x mod {_fmt(modulus)} ∈{all_residues}")
                .atom("lemma", f"L_qr square-residue refuted: {residues_set}∌{_fmt(target)}")
                .atom("depends_on", "L_cases <- {P0}")
                .atom("depends_on", "L_qr <- {H,L_cases}")
                .check(
                    f"expected_refutation=quadratic_residue; mode=assumption_to_contradiction; "
                    f"modulus={_fmt(modulus)}; target={_fmt(target)}; residues={residues_set}"
                )
                .atom("verified_by", f"L_cases <- branch_exhaustive:modulus={_fmt(modulus)},residues={all_residues}")
                .atom("verified_by", "L_qr <- nt_quadratic_residue_contradiction")
                .atom("assemble", "contradiction <- {L_cases,L_qr}")
                .check("deps={L_cases,L_qr}")
                .answer("contradiction assembled")
            )
            answer = "contradiction assembled"
        return self._problem(
            question=question,
            steps=trace.build(),
            answer=answer,
            problem_type=selected_type,
        )


# ---------------------------------------------------------------------------
# 19.8 — parity invariant (genuine C3: two mod-2 coverages)
# ---------------------------------------------------------------------------
@GeneratorRegistry.register("proof_olympiad_combinatorics_19_8")
class ProofCombinatoricsAssemblyGenerator(_Stage19Base):
    _stage = "19.8"
    _domain = Domain.COMBINATORICS
    _problem_types = [
        "parity_invariant_proof",
        "small_state_parity_invariant",
        "large_state_parity_invariant",
        "boundary_state_parity_invariant",
    ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected_type = _selected_problem_type(rng, problem_type, self.problem_types)
        start_pool = _BORDERS
        if selected_type == "small_state_parity_invariant":
            start_pool = (0, 1, 2, 3, 4, 5, 9, 10)
        elif selected_type == "large_state_parity_invariant":
            start_pool = (99, 100, 101, 999, 1_000)
        elif selected_type == "boundary_state_parity_invariant":
            start_pool = (0, 1, 999, 1_000)
        start = rng.choice(start_pool)
        # An even move preserves parity; an odd offset makes the target
        # unreachable — the parity contradiction the proof assembles.
        target = start + rng.choice((1, 3, 5, 9, 25, 99))
        sr, tr = start % 2, target % 2
        answer = f"unreachable: {sr}≠{tr}"
        question = _question(
            rng,
            (
                "Moves change a counter by even amounts. From {start}, is {target} reachable? Decide from parity.",
                "A token starts at {start}; each move adds an even number. Can it reach {target}?",
                "Every step changes the value by an even amount. Starting at {start}, is {target} attainable?",
                "From state {start}, moves add even amounts. Prove whether {target} is reachable.",
                "Decide reachability of {target} from {start} when all moves are even.",
            ),
            start=_fmt(start),
            target=_fmt(target),
        )
        trace = (
            Trace(question, max_lines=18)
            .given(f"moves even; start={_fmt(start)}, target={_fmt(target)}")
            .goal("reachable?")
            .route("parity_invariant")
            .atom("claim", "P0 moves preserve parity")
            .case("state parity mod 2")
            .atom("lemma", "L_cases: state mod 2 ∈{0,1}")
            .atom("lemma", "L_gap: start≢target (mod 2)")
            .atom("depends_on", "L_cases <- {P0}")
            .atom("depends_on", "L_gap <- {L_cases}")
            .eval(f"{_fmt(start)} mod 2={sr}; {_fmt(target)} mod 2={tr}")
            .atom("verified_by", "L_cases <- branch_exhaustive:modulus=2,residues={0,1}")
            .atom("verified_by", "L_gap <- branch_exhaustive:modulus=2,residues={0,1}")
            .atom("assemble", "invariant_target <- {L_cases,L_gap}")
            .check("deps={L_cases,L_gap}")
            .answer(answer)
        )
        return self._problem(
            question=question,
            steps=trace.build(),
            answer=answer,
            problem_type=selected_type,
        )


# ---------------------------------------------------------------------------
# 19.9 — cyclic opposite angle (single leaf, C2 via geometry oracle)
# ---------------------------------------------------------------------------
@GeneratorRegistry.register("proof_olympiad_geometry_19_9")
class ProofGeometryAssemblyGenerator(_Stage19Base):
    _stage = "19.9"
    _domain = Domain.GEOMETRY
    _problem_types = [
        "cyclic_angle_proof",
        "acute_angle_cyclic_proof",
        "obtuse_angle_cyclic_proof",
        "boundary_angle_cyclic_proof",
    ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected_type = _selected_problem_type(rng, problem_type, self.problem_types)
        angle_pool = (
            10, 15, 20, 25, 30, 36, 40, 45, 50, 54, 60, 65, 70, 72, 75, 80, 85,
            90, 95, 100, 105, 108, 110, 120, 125, 130, 135, 140, 144, 150, 160,
        )
        if selected_type == "acute_angle_cyclic_proof":
            angle_pool = (10, 15, 20, 25, 30, 36, 40, 45, 50, 54, 60, 65, 70, 72, 75, 80, 85)
        elif selected_type == "obtuse_angle_cyclic_proof":
            angle_pool = (95, 100, 105, 108, 110, 120, 125, 130, 135, 140, 144, 150, 160)
        elif selected_type == "boundary_angle_cyclic_proof":
            angle_pool = (10, 15, 20, 25, 150, 155, 160, 170)
        angle = rng.choice(angle_pool)
        opposite = 180 - angle
        question = _question(
            rng,
            (
                "$ABCD$ is cyclic with $\\angle A={angle}°$. Find $\\angle C$.",
                "A cyclic quadrilateral $ABCD$ has $\\angle A={angle}°$. What is $\\angle C$?",
                "In cyclic $ABCD$, $\\angle A={angle}°$; determine the opposite angle $\\angle C$.",
                "Given cyclic $ABCD$ with $\\angle A={angle}°$, compute $\\angle C$.",
                "$ABCD$ lies on a circle and $\\angle A={angle}°$. Find $\\angle C$.",
            ),
            angle=_fmt(angle),
        )
        trace = (
            Trace(question, max_lines=8)
            .given(f"ABCD cyclic; angle_A={_fmt(angle)}")
            .goal("angle_C")
            .route("cyclic_opposite")
            .atom(
                "derive_property",
                f"cyclic_opposite_angles angle_A+angle_C={_fmt(angle)}+{_fmt(opposite)}=180",
            )
            .check("final cyclic_opposite_angles=180")
            .answer(_fmt(opposite))
        )
        return self._problem(
            question=question,
            steps=trace.build(),
            answer=_fmt(opposite),
            problem_type=selected_type,
            numeric_answer=float(opposite),
        )
