"""Band-9 Euclidea-inspired sibling (GEOMETRY-VARIANTS-1 G5).

9.17: the law of cosines at 60 degrees, BC² = AB² + AC² − AB·AC, over the
integer triangles with a 60-degree angle (Eisenstein triples). New material,
not a repair (beside_of None; placed after 9.7). The question asks for the side
opposite the angle only: asking for AC from AB, BC and the angle has two roots
(AB = 8, BC = 7 gives AC = 3 or 5), a hidden choice (GEOMETRY-VARIANTS-1 §4.2).
The angle is 60 degrees only, because 120 degrees needs another rewrite in the
Lean proof and would put two proof texts under one question template.
"""

from __future__ import annotations

import random
from typing import List, Optional

from olympiad_data.generators.base import Problem
from olympiad_data.generators.geometry.euclidea_circles import _EuclideaBase
from olympiad_data.generators.geometry.euclidea_common import (
    choose,
    eisenstein_triples,
    line,
    math_line,
    sibling_problem,
)
from olympiad_data.generators.geometry.strategy_common import fmt_int, spin_question
from olympiad_data.generators.registry import GeneratorRegistry

__all__ = ["LawOfCosinesSixtyGenerator", "EISENSTEIN_MAX_SIDE", "sixty_degree_instances"]

# Side bound of the Eisenstein pool: 352 ordered (AB, AC) pairs, 77 answers.
EISENSTEIN_MAX_SIDE = 200


def sixty_degree_instances() -> tuple[tuple[int, int, int], ...]:
    """(AB, AC, BC) with ∠BAC = 60°; BC = 60 is dropped (the question states 60)."""

    return tuple(t for t in eisenstein_triples(EISENSTEIN_MAX_SIDE) if t[2] != 60)


@GeneratorRegistry.register("law_of_cosines_sixty_9_17")
class LawOfCosinesSixtyGenerator(_EuclideaBase):
    """G5: the side opposite a 60-degree angle."""

    family = "G5"

    @property
    def stage(self) -> str:
        return "9.17"

    @property
    def problem_types(self) -> List[str]:
        return ["sixty_degree_opposite_side"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        lane = self._lane(problem_type)
        ab, ac, bc = choose(rng, sixty_degree_instances())
        b, c = fmt_int(ab), fmt_int(ac)
        question = spin_question(
            rng,
            f"In $△ABC$, $∠BAC=60°$, $AB={b}$ and $AC={c}$. Find $BC$.",
            f"Triangle $ABC$ has $AB={b}$, $AC={c}$ and $∠BAC=60°$. Compute the side $BC$.",
            f"The sides $AB={b}$ and $AC={c}$ of $△ABC$ enclose the angle $∠BAC=60°$. How long is $BC$?",
        )
        steps = [
            line(f"given: △ABC, ∠BAC=60°, AB={b}, AC={c}", "given"),
            line("goal: BC", "goal"),
            line("use: law_of_cosines_sixty", "use_theorem"),
            line("fact: BC^2=AB^2+AC^2−2·AB·AC·cos∠BAC, cos60°=1/2", "fact"),
            math_line(f"BC^2={b}^2+{c}^2−2·{b}·{c}·(1/2)", "substitute"),
            math_line(f"BC^2={fmt_int(ab * ab)}+{fmt_int(ac * ac)}−{fmt_int(ab * ac)}", "evaluate"),
            math_line(f"BC^2={fmt_int(bc * bc)}", "combine"),
            math_line(f"BC=√{fmt_int(bc * bc)}", "root"),
            math_line(f"BC={fmt_int(bc)}", "result"),
        ]
        return sibling_problem(question=question, steps=steps, answer=fmt_int(bc), stage=self.stage,
                               problem_type=lane, numeric_answer=float(bc))
