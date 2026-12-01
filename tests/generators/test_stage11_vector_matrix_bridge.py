import random
import re

from olympiad_data.core.types import Domain
from olympiad_data.generators.geometry.vector_matrix_bridge import VectorMatrixGeometryBridgeGenerator
from olympiad_data.generators.registry import GeneratorRegistry


FORBIDDEN_TRACE_TOKENS = (
    "because",
    "therefore",
    " use ",
    " using ",
    "remove",
    "removing",
    "substitute",
    "through",
    "strategy",
    "route",
    "selected",
    "lane",
    "recognition",
)
WORDY_MATH_STEP_RE = re.compile(r"\$[^$]*\b[a-zA-Z]{2,}\s+[a-zA-Z]{2,}\b[^$]*\$")


def _trace(problem) -> str:
    return "\n".join(step.content for step in problem.steps)


def _surface(problem) -> str:
    return "\n".join([problem.question_template, problem.answer, *(step.content for step in problem.steps)])


def _question_frame(question: str) -> str:
    frame = re.sub(r"\$[^$]*\$", "$M$", question)
    frame = re.sub(r"-?\d+(?:,\d{3})*", "#", frame)
    return frame


def test_stage11_vector_matrix_bridge_registers_on_import():
    assert GeneratorRegistry.for_stage("11.19", instantiate=False) == ["vector_matrix_geometry_bridge_11_19"]
    assert GeneratorRegistry.get("vector_matrix_geometry_bridge_11_19").stage == "11.19"


def test_stage11_vector_matrix_bridge_problem_types_are_reachable_and_clean():
    gen = VectorMatrixGeometryBridgeGenerator()
    assert len(gen.problem_types) >= 12

    for seed, problem_type in enumerate(gen.problem_types, start=11900):
        problem = gen.generate(problem_type=problem_type, _rng=random.Random(seed))
        trace = _trace(problem)
        surface = _surface(problem)

        assert problem.stage == "11.19"
        assert problem.domain == Domain.GEOMETRY
        assert problem.difficulty == 1.0
        assert problem.problem_type == problem_type
        # 2026-09-04: `use:` carries a rule key, not the registry name.
        assert 7 <= len(problem.steps) <= 10
        assert "geometry_bridge" not in "\n".join(step.content for step in problem.steps)
        assert problem.question_template
        assert problem.answer
        assert problem.symbolic_answer == problem.answer
        assert "{{" not in surface
        assert "}}" not in surface
        assert "TODO" not in surface
        assert "placeholder" not in surface.lower()
        assert [step.content.split(":", 1)[0] for step in problem.steps[:3]] == [
            "given", "goal", "use"
        ]
        assert all(step.content.startswith("$") and step.content.endswith("$")
                   for step in problem.steps[3:])
        math_trace = "\n".join(step.content for step in problem.steps[3:])
        assert not WORDY_MATH_STEP_RE.search(math_trace)
        for forbidden in FORBIDDEN_TRACE_TOKENS:
            assert forbidden not in math_trace.lower()


def test_stage11_vector_matrix_bridge_question_diversity_is_in_questions_not_traces():
    gen = VectorMatrixGeometryBridgeGenerator()
    questions = []
    trace_templates_by_type: dict[str, set[str]] = {}

    for seed in range(240):
        problem = gen.generate(_rng=random.Random(19000 + seed))
        questions.append(problem.question_template)
        normalized_trace = re.sub(r"\$[^$]*\$", "$M$", _trace(problem))
        trace_templates_by_type.setdefault(problem.problem_type, set()).add(normalized_trace)

    frames = {_question_frame(question) for question in questions}
    assert len(frames) >= 18

    for problem_type, templates in trace_templates_by_type.items():
        assert len(templates) <= 2, problem_type


def test_stage11_vector_matrix_bridge_edges_surface_across_seed_sweep():
    gen = VectorMatrixGeometryBridgeGenerator()
    joined = "\n".join(_surface(gen.generate(_rng=random.Random(19500 + seed))) for seed in range(360))

    assert "(0,0)" in joined
    assert "undefined" in joined
    assert "π/2" in joined
    assert "99" in joined
    assert "100" in joined
    assert "det(M)=0" in joined
    assert "gate:" in joined
