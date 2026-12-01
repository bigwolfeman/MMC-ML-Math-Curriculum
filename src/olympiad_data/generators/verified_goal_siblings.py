"""Sibling stages of the 71-84 breadth band: grounded questions over certified instances.

See ``verified_goal_siblings_base`` for why these exist and what a spec supplies.
This module turns every registered spec into a generator:

1. Draw the instance. A question-only sibling calls the PARENT stage's builder
   (``verified_goal_breadth._DATA_BUILDERS``) with the parent id and the lane
   ``standard``, so the instance, its ``checks`` and the certification payload
   are exactly the parent's. A NEW-instance sibling calls its own ``build``.
2. Ask. ``spec.ask(checks, old_answer)`` returns the grounded question, the
   trace given/goal, the sibling answer and optional tail lines.
3. Trace. ``given:``, ``goal:``, ``route:`` (the check ops), the derivation
   rendered by the shared renderers (``render_checks``), the tail, ``check:
   recompute`` and ``answer:``. Nothing old is edited: the renderers are shared
   code, imported, not changed.
4. Payload. The parent payload with ``substage``, ``answer`` and ``surface``
   rebound to the sibling (``surface`` is the ``given:`` payload, which the
   oracle requires to be visible) and ``beside_of`` recorded.

The sibling stage ids and titles live in ``curriculum/breadth_siblings.py``
(``stages.py`` reads them); ``verified_goal_breadth._specs_for_root`` skips
those ids so the parent builder never registers a generator for them.
"""
from __future__ import annotations

import random
from typing import Optional

from olympiad_data.core.types import Domain
from olympiad_data.curriculum.breadth_siblings import SIBLING_STAGES
from olympiad_data.curriculum.stages import SUBSTAGE_CONFIGS
from olympiad_data.generators.base import Problem, ProblemGenerator
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.verified_goal import _payload, _step
from olympiad_data.generators.verified_goal_breadth import _DATA_BUILDERS
from olympiad_data.generators.verified_goal_siblings_base import Sibling, load_specs
from olympiad_data.generators.verified_goal_steps import render_checks, render_route

SIBLINGS = load_specs()

__all__: list[str] = ["SIBLING_CHECK_IDS", "draw_sibling", "sibling_lane"]

# Per-root oracle check ids for NEW-instance siblings (a question-only sibling
# inherits the parent payload's). Must equal
# ``certification.oracles.verified_goal._CHECK_IDS``; a test pins it.
SIBLING_CHECK_IDS = {
    71: "verified_analysis_sequences_exact",
    72: "verified_analysis_functions_exact",
    73: "verified_complex_exact",
    74: "verified_discrete_algorithms_exact",
    75: "verified_automata_logic_exact",
    76: "verified_dynamics_exact",
    78: "verified_information_learning_exact",
    80: "verified_measure_probability_exact",
    81: "verified_topology_exact",
    82: "verified_category_exact",
    83: "verified_synthesis2_exact",
    84: "verified_broad_proof_exact",
}

# Redraw cap for ``accept``. Every accept filter drops a small slice (71.12
# drops 12/400 parent draws), so hitting the cap means the filter is wrong.
_MAX_REDRAWS = 64


def _line_kind(line: str) -> str:
    head, _, _ = line.partition(":")
    return head.strip() or "eval"


def draw_sibling(spec: Sibling, rng: random.Random, lane: Optional[str] = None,
                 ) -> tuple[list[dict], Optional[str], dict]:
    """The instance of one draw: (checks, old_answer, parent payload dict).
    ``lane`` (a name in ``spec.lanes``) conditions the draw on that lane."""
    root = int(spec.stage.split(".", 1)[0])
    if lane is not None and lane not in spec.lanes:
        raise ValueError(f"sibling {spec.stage}: unknown lane {lane!r}; expected one of {spec.lanes!r}")
    for _ in range(_MAX_REDRAWS):
        if spec.build is not None:
            checks, old_answer = spec.build(rng)
            data = {
                "family": "verified_sibling_" + spec.stage.replace(".", "_"),
                "case": "standard",
                "certifies_leaf": "L_sib",
                "check_id": SIBLING_CHECK_IDS[root],
                "checks": checks,
            }
        else:
            parent = spec.beside_of
            builder = _DATA_BUILDERS[int(parent.split(".", 1)[0])]
            _family, old_answer, data = builder(parent, SUBSTAGE_CONFIGS[parent].name, "standard", rng)
            checks = data["checks"]
        if spec.accept is not None and not spec.accept(checks):
            continue
        if lane is not None and spec.lane_of(checks) != lane:
            continue
        return list(checks), old_answer, dict(data)
    raise RuntimeError(f"sibling {spec.stage}: accept/lane rejected {_MAX_REDRAWS} draws in a row")


def sibling_lane(spec: Sibling, checks) -> str:
    """The problem_type (tool-record lane) of one drawn instance."""
    base = _registry_name(spec.stage)
    if spec.lane_of is None:
        return base
    lane = spec.lane_of(checks)
    if lane not in spec.lanes:
        raise ValueError(f"sibling {spec.stage}: lane_of gave {lane!r}, not in {spec.lanes!r}")
    return f"{base}_{lane}"


class _SiblingBase(ProblemGenerator):
    _sib: Sibling
    _domain: Domain

    @property
    def stage(self) -> str:
        return self._sib.stage

    @property
    def domain(self) -> Domain:
        return self._domain

    @property
    def problem_types(self) -> list[str]:
        base = _registry_name(self._sib.stage)
        if not self._sib.lanes:
            return [base]
        return [f"{base}_{lane}" for lane in self._sib.lanes]

    def generate_reasoning(self, problem_data):
        if not isinstance(problem_data, dict):
            return ()
        return render_checks(problem_data.get("checks"))

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0,
                 *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        if problem_type is not None and problem_type not in self.problem_types:
            raise ValueError(f"unsupported problem_type {problem_type!r}; expected one of {self.problem_types!r}")
        spec = self._sib
        lane = None
        if problem_type is not None and spec.lanes:
            lane = problem_type.removeprefix(_registry_name(spec.stage) + "_")
        checks, old_answer, data = draw_sibling(spec, rng, lane)
        selected = sibling_lane(spec, checks)
        ask = spec.ask(checks, old_answer)
        derivation = render_checks(checks)
        if not derivation:
            raise AssertionError(f"sibling {spec.stage}: no rendered derivation (ceremony)")
        data.update({
            "substage": spec.stage,
            "beside_of": spec.beside_of,
            "answer": ask.answer,
            # The surface the oracle binds to the visible text: the given
            # line, or the question itself when the stage omits the echo.
            "surface": ask.given if ask.given is not None else ask.question,
            "checks": checks,
        })
        # Without the echo the line names the data record, `P0`, exactly as the
        # parents do (verified_goal_breadth `restate_surface: False`); the trace
        # grammar requires a `given:` line (traces/strategy.py).
        given_line = "given: P0" if ask.given is None else f"given: {ask.given}"
        steps = (
            _step(given_line, "given"),
            _step(f"goal: {ask.goal}", "goal"),
            _step(f"route: {render_route(checks)}", "route"),
            *(_step(line, _line_kind(line)) for line in derivation),
            *(_step(line, _line_kind(line)) for line in ask.tail),
            _step("check: recompute", "check"),
            _step(f"answer: {ask.answer}", "answer"),
        )
        return Problem(
            question_template=ask.question,
            steps=steps,
            answer=ask.answer,
            stage=spec.stage,
            domain=self._domain,
            problem_type=selected,
            difficulty=difficulty,
            symbolic_answer=ask.answer,
            cert_payload=_payload(data),
        )


def _registry_name(stage: str) -> str:
    return "verified_goal_sibling_" + stage.replace(".", "_")


def _class_name(stage: str) -> str:
    return "VerifiedGoalSibling" + "".join(part.zfill(2) for part in stage.split(".")) + "Generator"


def _register_all() -> None:
    declared = {row.stage: row for row in SIBLING_STAGES}
    missing = sorted(set(SIBLINGS) - set(declared))
    if missing:
        raise ValueError(f"sibling specs with no curriculum descriptor: {missing}")
    orphans = sorted(set(declared) - set(SIBLINGS))
    if orphans:
        # A descriptor without a spec is a scheduled stage with no generator.
        raise ValueError(f"curriculum descriptors with no sibling spec: {orphans}")
    for stage, spec in SIBLINGS.items():
        if declared[stage].beside_of != spec.beside_of:
            raise ValueError(f"sibling {stage}: descriptor beside_of {declared[stage].beside_of!r} "
                             f"!= spec beside_of {spec.beside_of!r}")
        config = SUBSTAGE_CONFIGS[stage]
        domain = sorted(config.allowed_domains, key=lambda item: item.value)[0]
        name = _class_name(stage)
        cls = type(name, (_SiblingBase,), {
            "__module__": __name__, "_sib": spec, "_domain": domain,
            "__doc__": f"Sibling of {spec.beside_of} ({spec.shape}): {config.name}.",
        })
        globals()[name] = GeneratorRegistry.register(_registry_name(stage))(cls)
        __all__.append(name)


_register_all()
