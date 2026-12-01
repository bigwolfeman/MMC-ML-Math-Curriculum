"""Gates for the Euclidea-inspired geometry sibling stages (GEOMETRY-VARIANTS-1).

Each stage is checked on seeds 1-400 at difficulty 1.0 (the only difficulty
training uses) through the training path (spin, then format):

* the registry maps the stage to exactly one generator;
* the answer is recomputed here from the QUESTION's numbers alone, by a
  formula written in this file, not by the generator or the trace checker;
* the trace is valid under the stage 9-11 grammar and its numeric checker,
  and the checker rejects a corrupted derivation line and a wrong result;
* the question never contains the answer, one question never has two answers,
  and the trace with its numbers masked is one shape per question template
  (the pretraining contract);
* the instance space and the answer spread meet the floors below;
* the formatted DSL record fits the 512-token ceiling.
"""

from __future__ import annotations

import math
import random
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from fractions import Fraction
from functools import lru_cache
import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.generators.base import ReasoningStep
from olympiad_data.generators.geometry.euclidea_common import fmt_point, fmt_radical
from olympiad_data.generators.geometry.strategy_common import fmt_frac
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.language import create_spinner
from olympiad_data.traces.geometry import verify_geometry_trace

SEEDS = range(1, 401)
NUM = re.compile(r"−?\d[\d,]*(?:/\d[\d,]*)?")


def _shape(text: str) -> str:
    """A line with its numbers masked. Signs, the parentheses around a signed
    number and the radical form of a value are part of the number, and a
    verdict relation `=`/`≠` is the computed answer, so none of them is shape."""

    t = re.sub(r"\d+(?:,\d{3})*(?!\d)", "#", text)
    t = re.sub(r"[+−]#", "#", t)
    t = t.replace("√#", "#")
    previous = None
    while previous != t:
        previous = t
        t = re.sub(r"[+−]?\(#\)", "#", t)
        t = re.sub(r"#/#", "#", t)
        t = re.sub(r"#+", "#", t)
    return t.replace("≠", "=")


def _numbers(text: str) -> list[Fraction]:
    return [Fraction(m.group(0).replace(",", "").replace("−", "-")) for m in NUM.finditer(text)]


def _labelled(question: str, label: str) -> Fraction:
    m = re.search(rf"\${label}=({NUM.pattern})\$", question)
    assert m is not None, f"question does not state ${label}=…$: {question!r}"
    return Fraction(m.group(1).replace(",", "").replace("−", "-"))


def _radius(question: str) -> Fraction:
    m = re.search(rf"radius \$({NUM.pattern})\$", question)
    assert m is not None, question
    return Fraction(m.group(1).replace(",", ""))


def _distance_from_centre(question: str) -> Fraction:
    m = re.search(rf"\$OP=({NUM.pattern})\$|distance \$({NUM.pattern})\$ from the centre", question)
    assert m is not None, question
    return Fraction((m.group(1) or m.group(2)).replace(",", ""))


def _om(question: str) -> Fraction:
    m = re.search(rf"\$OM=({NUM.pattern})\$|distance \$({NUM.pattern})\$ from the centre", question)
    assert m is not None, question
    return Fraction((m.group(1) or m.group(2)).replace(",", ""))


def _int_answer(value: float) -> str:
    rounded = round(value)
    assert abs(value - rounded) < 1e-9, value
    return f"{rounded:,}"


def _g1(q: str) -> str:
    return _int_answer(math.sqrt(_distance_from_centre(q) ** 2 - _radius(q) ** 2))


def _g2(q: str) -> str:
    return _int_answer(2 * math.sqrt(_radius(q) ** 2 - _om(q) ** 2))


def _g3(q: str) -> str:
    return _int_answer(math.sqrt(_labelled(q, "AB") ** 2 - _labelled(q, "CA") ** 2))


def _g10(q: str) -> str:
    a, b, c = _labelled(q, "BC"), _labelled(q, "CA"), _labelled(q, "AB")
    return _int_answer(float((b + c - a) / 2))


def _point(question: str, name: str) -> tuple[Fraction, Fraction]:
    m = re.search(rf"\${name}=\(({NUM.pattern}), ({NUM.pattern})\)\$", question)
    assert m is not None, f"question does not state ${name}=(…)$: {question!r}"
    return tuple(Fraction(g.replace(",", "").replace("−", "-")) for g in m.groups())


def _circumcentre(q: str):
    (xa, ya), (xb, yb), (xc, yc) = (_point(q, n) for n in "ABC")
    # solve |O-A|^2=|O-B|^2=|O-C|^2 with exact Fractions (Gaussian elimination, not Cramer)
    rows = [[2 * (xb - xa), 2 * (yb - ya), xb**2 + yb**2 - xa**2 - ya**2],
            [2 * (xc - xa), 2 * (yc - ya), xc**2 + yc**2 - xa**2 - ya**2]]
    if rows[0][0] == 0:
        rows.reverse()
    f = rows[1][0] / rows[0][0]
    r1 = [b - f * a for a, b in zip(rows[0], rows[1])]
    y = r1[2] / r1[1]
    x = (rows[0][2] - rows[0][1] * y) / rows[0][0]
    return (x, y), (xa - x) ** 2 + (ya - y) ** 2


def _g7(q: str) -> str:
    return fmt_point(*_circumcentre(q)[0])


def _g7r(q: str) -> str:
    r_sq = _circumcentre(q)[1]
    assert r_sq.denominator == 1
    return fmt_radical(int(r_sq))


def _g6(q: str) -> str:
    (a1, a2), (b1, b2) = _point(q, "A"), _point(q, "B")
    # PA^2 = PB^2 at P=(x,0): linear in x
    return fmt_frac((b1**2 + b2**2 - a1**2 - a2**2) / (2 * (b1 - a1)))


def _g6v(q: str) -> str:
    a, b, pt = _point(q, "A"), _point(q, "B"), _point(q, "P")
    d = lambda u, v: (u[0] - v[0]) ** 2 + (u[1] - v[1]) ** 2  # noqa: E731
    return "on perpendicular bisector" if d(pt, a) == d(pt, b) else "not on perpendicular bisector"


def _g9(q: str) -> str:
    (p1, p2), (a1, a2), (b1, b2) = _point(q, "P"), _point(q, "A"), _point(q, "B")
    # the image Q satisfies QA = PA, QB = PB, Q ≠ P: rotate by the line's angle
    ux, uy = b1 - a1, b2 - a2
    n = ux * ux + uy * uy
    # reflection matrix for direction u: ((ux²−uy²), 2uxuy; 2uxuy, (uy²−ux²)) / n
    vx, vy = p1 - a1, p2 - a2
    return fmt_point(a1 + ((ux * ux - uy * uy) * vx + 2 * ux * uy * vy) / n,
                     a2 + (2 * ux * uy * vx + (uy * uy - ux * ux) * vy) / n)


def _g4(q: str) -> str:
    a, b, e = _labelled(q, "AB"), _labelled(q, "BC"), _diag(q)
    return fmt_radical(int(2 * a * a + 2 * b * b - e * e))


def _diag(q: str) -> Fraction:
    m = re.search(rf"\$AC=({NUM.pattern})\$|\$AC\$ is \$({NUM.pattern})\$", q)
    assert m is not None, q
    return Fraction(m.group(1) or m.group(2))


def _g4r(q: str) -> str:
    ac, bd = _labelled(q, "AC"), _labelled(q, "BD")
    return fmt_radical(int((ac * ac + bd * bd) / 4))


def _g8(q: str) -> str:
    (x1, y1), (x2, y2) = _point(q, "P"), _point(q, "Q")
    return _int_answer(math.sqrt((x2 - x1) ** 2 + (y1 + y2) ** 2))


def _g5(q: str) -> str:
    assert "60°" in q, q
    ab, ac = _labelled(q, "AB"), _labelled(q, "AC")
    return _int_answer(math.sqrt(ab * ab + ac * ac - 2 * ab * ac * Fraction(1, 2)))  # cos 60° = 1/2


def _g11(q: str) -> str:
    pa, pb, pc = _labelled(q, "PA"), _labelled(q, "PB"), _labelled(q, "PC")
    return _int_answer(float(pa * pb / pc))


def _g12(q: str) -> str:
    a, b, c = _point(q, "A"), _point(q, "B"), _point(q, "C")
    dot = (a[0] - c[0]) * (b[0] - c[0]) + (a[1] - c[1]) * (b[1] - c[1])
    return "right angle" if dot == 0 else "not a right angle"


@dataclass(frozen=True)
class Stage:
    generator: str
    lanes: dict  # lane -> (solver from the question, answer kind: number | tuple | radical | label)
    theorem_key: str
    min_instances: int
    min_answers: int
    max_modal: float


STAGES = {
    "10.14": Stage("tangent_length_power_10_14", {"tangent_length_from_point": (_g1, "number")}, "tangent_radius_power", 200, 80, 0.05),
    "10.15": Stage("chord_midpoint_distance_10_15", {"chord_from_center_distance": (_g2, "number")}, "chord_midpoint_perpendicular", 200, 80, 0.05),
    "10.16": Stage("thales_diameter_10_16", {"thales_third_side": (_g3, "number")}, "thales_right_angle", 200, 80, 0.05),
    "10.17": Stage("incircle_tangent_length_10_17", {"incircle_vertex_tangent": (_g10, "number")}, "incircle_equal_tangents", 200, 25, 0.10),
    "9.17": Stage("law_of_cosines_sixty_9_17", {"sixty_degree_opposite_side": (_g5, "number")}, "law_of_cosines_sixty", 200, 60, 0.05),
    "10.18": Stage("right_angle_dot_product_10_18", {"right_angle_at_c": (_g12, "label")}, "right_angle_dot_product", 350, 2, 0.60),
    "10.19": Stage("intersecting_chords_faithful_10_19", {"chord_segment_product": (_g11, "number")}, "intersecting_chords_product", 300, 60, 0.05),
    "11.20": Stage("circumcentre_lattice_11_20", {"circumcentre_point": (_g7, "tuple"), "circumradius": (_g7r, "radical")},
                   "circumcenter_perpendicular_bisectors", 300, 100, 0.05),
    "11.21": Stage("perpendicular_bisector_11_21", {"bisector_axis_point": (_g6, "number"), "bisector_membership": (_g6v, "label")},
                   "perpendicular_bisector_locus", 300, 80, 0.30),
    "11.22": Stage("reflection_in_line_11_22", {"reflect_point_in_line": (_g9, "tuple")}, "reflection_perpendicular_bisector", 300, 250, 0.02),
    "11.23": Stage("parallelogram_law_11_23", {"parallelogram_other_diagonal": (_g4, "radical"), "rhombus_side": (_g4r, "radical")},
                   "parallelogram_law", 250, 100, 0.03),
    "11.24": Stage("heron_shortest_path_11_24", {"shortest_path_via_axis": (_g8, "number")}, "reflection_shortest_path", 250, 25, 0.10),
}


@lru_cache(maxsize=None)
def _draws(stage: str):
    gen = GeneratorRegistry.get(STAGES[stage].generator)
    out = []
    for seed in SEEDS:
        problem = gen.generate(difficulty=1.0, _rng=random.Random(seed))
        spun = create_spinner(seed=seed).spin_problem(problem)
        out.append((seed, problem, spun.question))
    return tuple(out)


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_registry_maps_the_stage_to_its_one_generator(stage):
    assert GeneratorRegistry.for_stage(stage, instantiate=False) == [STAGES[stage].generator]
    problem = GeneratorRegistry.get(STAGES[stage].generator).generate(_rng=random.Random(7))
    assert problem.stage == stage
    assert problem.problem_type in STAGES[stage].lanes
    drawn = {p.problem_type for _s, p, _q in _draws(stage)}
    assert drawn == set(STAGES[stage].lanes), drawn


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_answer_is_the_question_recomputed_independently(stage):
    for seed, problem, question in _draws(stage):
        solve, _kind = STAGES[stage].lanes[problem.problem_type]
        assert problem.answer == solve(question), (seed, question, problem.answer)


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_trace_is_valid_and_checked_by_its_numeric_checker(stage):
    for seed, problem, _q in _draws(stage)[:80]:
        report = verify_geometry_trace(problem.steps)
        assert report.valid, (seed, report.errors)
        assert report.theorem_key == STAGES[stage].theorem_key
        assert not report.warnings, (seed, report.warnings)


def _corrupt(steps, index: int, text: str):
    out = list(steps)
    out[index] = ReasoningStep(content=text, operation=out[index].operation)
    return tuple(out)


def _bumped(content: str) -> list[str]:
    """The line with one value (never an exponent) increased by 1, for each value."""

    out = []
    for m in re.finditer(r"(?<![\^\d,])\d+", content):
        out.append(content[: m.start()] + str(int(m.group(0)) + 1) + content[m.end():])
    return out


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_checker_rejects_a_wrong_line_and_a_wrong_result(stage):
    for seed, problem, _q in _draws(stage)[:20]:
        steps = problem.steps
        math_idx = [i for i, s in enumerate(steps) if s.content.startswith("$")]
        # every numeric derivation line is checked: bump one number in each
        # line that holds only numbers on the right, the trace must fail.
        checked = 0
        for i in math_idx:
            rhs = steps[i].content[1:-1].split("=")[1:]
            if not any(re.fullmatch(r"[\d,−+×·^√()/ ]+", part) and re.search(r"\d", part) for part in rhs):
                continue
            # some single-number change of the line must fail (a number times 0 may not)
            variants = [_corrupt(steps, i, text) for text in _bumped(steps[i].content)]
            assert any(not verify_geometry_trace(bad).valid for bad in variants), (seed, steps[i].content)
            checked += 1
        assert checked >= 2, (seed, "the checker saw fewer than two numeric lines")


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_question_never_states_the_answer(stage):
    for seed, problem, question in _draws(stage):
        _solve, kind = STAGES[stage].lanes[problem.problem_type]
        if kind == "label":
            continue  # a verdict label is a computed property, never a question number
        if kind == "tuple":
            assert problem.answer not in question, (seed, question, problem.answer)
            continue
        if kind == "radical" and "√" in problem.answer:
            assert problem.answer not in question, (seed, question, problem.answer)
            continue
        answer = Fraction(problem.answer.replace(",", "").replace("−", "-"))
        assert answer not in _numbers(question), (seed, question, problem.answer)


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_one_question_has_one_answer_and_one_trace_shape_per_template(stage):
    answers = defaultdict(set)
    shapes = defaultdict(set)
    for _seed, problem, question in _draws(stage):
        answers[question].add(problem.answer)
        template = _shape(problem.question_template)
        shapes[template].add(tuple(_shape(s.content) for s in problem.steps))
    assert all(len(v) == 1 for v in answers.values())
    assert all(len(v) == 1 for v in shapes.values()), {k: len(v) for k, v in shapes.items()}


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_instance_space_and_answer_spread(stage):
    spec = STAGES[stage]
    draws = _draws(stage)
    instances = {tuple(_numbers(p.steps[0].content)) for _s, p, _q in draws}  # the canonical given line
    answers = Counter(p.answer for _s, p, _q in draws)
    assert len(instances) >= spec.min_instances, len(instances)
    assert len(answers) >= spec.min_answers, len(answers)
    assert answers.most_common(1)[0][1] / len(draws) <= spec.max_modal, answers.most_common(3)


@lru_cache(maxsize=1)
def _formatter_and_tokenizer():
    from olympiad_data.vocab import build_augmented_tokenizer

    tokenizer, formatter = build_augmented_tokenizer(tokenizer_name="HuggingFaceTB/SmolLM2-135M", verbose=False)
    return formatter, tokenizer


@pytest.mark.parametrize("stage", sorted(STAGES))
def test_dsl_record_fits_the_512_token_ceiling(stage):
    try:
        formatter, tokenizer = _formatter_and_tokenizer()
    except OSError as exc:  # no cached tokenizer on this machine
        pytest.skip(f"SmolLM2 tokenizer unavailable: {exc}")
    worst = 0
    for seed, problem, _q in _draws(stage):
        text = formatter.format(create_spinner(seed=seed).spin_problem(problem)).text
        worst = max(worst, len(tokenizer(text, add_special_tokens=False)["input_ids"]))
    assert worst <= 512, worst


def test_incircle_pool_drops_every_answer_that_equals_a_side():
    from olympiad_data.generators.geometry.euclidea_circles import incircle_instances

    pool = incircle_instances()
    assert all((bc + ca + ab) // 2 - bc not in (bc, ca, ab) for bc, ca, ab in pool)
    from itertools import permutations

    from olympiad_data.generators.geometry.euclidea_circles import HERONIAN_MAX_SIDE
    from olympiad_data.generators.geometry.euclidea_common import heronian_triangles

    every = {p for t in heronian_triangles(HERONIAN_MAX_SIDE) for p in permutations(t)}
    dropped = every - set(pool)
    # the filter is not idle, and it drops exactly the orderings whose answer
    # s − BC equals one of the three given sides
    assert dropped
    assert all((bc + ca + ab) // 2 - bc in (bc, ca, ab) for bc, ca, ab in dropped)
