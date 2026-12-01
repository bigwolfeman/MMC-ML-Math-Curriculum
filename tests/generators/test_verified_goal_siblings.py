"""Gates for the 71-84 sibling stages (grounded questions over certified instances).

Each test fails when a sibling regresses to one of the defects the band had:
a question that does not state its data or asks nothing (M71), a question that
prints a certified output (D-15), wording that predicts the verdict (D-16), a
constant derivation (ceremony), an answer not bound to an independent
recompute, or an answer outside the sibling notation (STYLE.md §3.1).
"""
from __future__ import annotations

import base64
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pytest

import olympiad_data.generators  # noqa: F401  (registers every generator)
from olympiad_data.certification.certifier import build_certification_report
from olympiad_data.certification.oracles._answer_bind import expected_answer
from olympiad_data.certification.oracles.verified_goal import _CHECK_IDS
from olympiad_data.curriculum.breadth_siblings import HELD_SIBLINGS, SIBLING_STAGES
from olympiad_data.curriculum.stages import SUBSTAGE_CONFIGS
from olympiad_data.generators.base import Problem
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.verified_goal_siblings import SIBLING_CHECK_IDS, SIBLINGS, draw_sibling

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "trace_design"))
from notation import notation_errors  # noqa: E402

sys.path.insert(0, str(ROOT / "scripts"))
from audit_sibling_gates import answer_fields, in_question  # noqa: E402

SEEDS = range(1, 41)
STAGES = sorted(SIBLINGS, key=lambda s: tuple(int(x) for x in s.split(".")))


def _wording_key(question: str, given: str = "") -> tuple[str, ...]:
    """The question's wording: its words (letter runs of 2+), minus the data.

    D-16 was a WORD that carried the verdict (`certificate` meant `broken`).
    Numbers are the instance, and so is any word the trace's `given:` line
    restates (a string over {a, b}, a sub-problem name the given states), so
    neither is part of the key: `aaaaabbbbb` always being derivable is the
    decision problem, not a leak (W74, 75.12). A flavor word is never on the
    given line, so it stays in the key.
    """
    data = set(re.findall(r"[A-Za-z]{2,}", given))
    return tuple(w for w in re.findall(r"[A-Za-z]{2,}", question) if w not in data)


def _draws(stage: str):
    names = GeneratorRegistry.for_stage(stage, instantiate=False)
    gen = GeneratorRegistry.get(names[0])
    return [gen.generate(difficulty=1.0, _rng=random.Random(seed)) for seed in SEEDS]


def _checks(problem: Problem) -> list[dict]:
    return json.loads(base64.urlsafe_b64decode(problem.cert_payload[4:]))["checks"]


def test_every_descriptor_has_one_generator_and_a_spec():
    assert {row.stage for row in SIBLING_STAGES} == set(SIBLINGS)
    for row in SIBLING_STAGES:
        assert row.stage in SUBSTAGE_CONFIGS
        assert SIBLINGS[row.stage].beside_of == row.beside_of
        names = GeneratorRegistry.for_stage(row.stage, instantiate=False)
        assert names == ["verified_goal_sibling_" + row.stage.replace(".", "_")], names
        if row.beside_of is not None:
            # The old stage keeps its own generator, untouched.
            old = GeneratorRegistry.for_stage(row.beside_of, instantiate=False)
            assert old == ["verified_goal_" + row.beside_of.replace(".", "_")], old


def test_sibling_check_ids_match_the_oracle():
    for root, check_id in SIBLING_CHECK_IDS.items():
        assert _CHECK_IDS[root] == check_id


@pytest.mark.parametrize("stage", STAGES)
def test_sibling_draws_certify_and_bind(stage):
    for problem in _draws(stage):
        report = build_certification_report(problem, policy="olympiad_certified")
        assert report.accepted, (stage, problem.answer, report.checks)
        spec = SIBLINGS[stage]
        bound = expected_answer(stage, _checks(problem))
        if spec.build is not None or expected_answer(str(spec.beside_of), _checks(problem)) is not None:
            assert bound == problem.answer, (stage, bound, problem.answer)


@pytest.mark.parametrize("stage", STAGES)
def test_a_wrong_answer_is_refuted(stage):
    problem = _draws(stage)[0]
    spec = SIBLINGS[stage]
    if spec.build is None and expected_answer(str(spec.beside_of), _checks(problem)) is None:
        pytest.skip(f"{stage}: parent {spec.beside_of} has no answer binder")
    payload = json.loads(base64.urlsafe_b64decode(problem.cert_payload[4:]))
    wrong = problem.answer + "1"
    payload["answer"] = wrong
    tampered = Problem(
        question_template=problem.question_template,
        steps=tuple(s if s.operation != "answer" else type(s)(content=f"answer: {wrong}", operation="answer")
                    for s in problem.steps),
        answer=wrong, stage=problem.stage, domain=problem.domain, problem_type=problem.problem_type,
        difficulty=problem.difficulty, symbolic_answer=wrong,
        cert_payload="b64:" + base64.urlsafe_b64encode(
            json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).decode(),
    )
    assert not build_certification_report(tampered, policy="olympiad_certified").accepted


# Answer fields that may equal a question number because the theorem is an
# equality (claim-echo, CLAUDE.md 9.2), keyed by stage and answer label. Each
# entry names its evidence; nothing else may echo.
CLAIM_ECHO = {
    # A converging a_n has L = lim a_(2k) = lim a_(2k+1); a limit printed in
    # lowest terms is L itself (G9 verified-goal-71.md §8 B-7).
    "71.14": {"L"},
    # y'(x0)=C·p'(x0): the bare answer can equal a coefficient of p by pure
    # random overlap, or equal C exactly when p'(x0) happens to be 1 (the model
    # still has to compute p'(x0) every draw, since it is not always 1). Measured
    # 14/400 seeds (3.5%), both sub-cases present.
    "76.9": {""},
    # x_(n+1)=a x_n+b: x_N (N>2) can coincidentally equal the coefficient a or b
    # by pure random overlap (independent draws). Measured 2/400 seeds (0.5%).
    "74.11": {""},
}


def _labelled_fields(answer: str) -> list[tuple[str, str]]:
    body = answer.strip()
    if (body[:1], body[-1:]) in {("(", ")"), ("[", "]")}:
        body = body[1:-1]
    out = []
    for field in re.split(r",\s+|;\s*", body):
        label, _, value = field.rpartition("=")
        out.extend((label.strip(), v) for v in answer_fields(value))
    return out


@pytest.mark.parametrize("stage", STAGES)
def test_answer_notation_and_no_leak(stage):
    echo = CLAIM_ECHO.get(stage, set())
    for problem in _draws(stage):
        assert notation_errors(problem.answer) == [], (stage, problem.answer)
        assert "\\" not in problem.question_template
        leaked = [(label, f) for label, f in _labelled_fields(problem.answer)
                  if label not in echo and len(f.replace("-", "")) >= 2
                  and in_question(f, problem.question_template)]
        assert not leaked, (stage, problem.question_template, problem.answer, leaked)


@pytest.mark.parametrize("stage", STAGES)
def test_question_reads_only_input_fields(stage):
    """D-15: blank every certified output of the checks; the question must not move."""
    spec = SIBLINGS[stage]
    assert spec.inputs, f"{stage} declares no input fields"
    for seed in SEEDS:
        checks, old, _data = draw_sibling(spec, random.Random(seed))
        question = spec.ask(checks, old).question
        blanked = []
        for check in checks:
            keep = set(spec.inputs.get(check["op"], ())) | {"op"}
            blanked.append({k: (v if k in keep else _poison(v)) for k, v in check.items()})
        assert spec.ask(blanked, old).question == question, stage


def _poison(value):
    if isinstance(value, bool):
        return not value
    if isinstance(value, int):
        return value + 7919
    if isinstance(value, list):
        return [_poison(v) for v in value]
    return value


def _answer_class(answer: str) -> str:
    """The answer with every number masked: its verdict and labels, not its values.

    `converges, L=−1` -> `converges, L=#`; `53` -> `#`. Read from the answer
    itself, never from the spec's declared shape, so no shape label exempts a
    stage from the check below.
    """
    return re.sub(r"[-−]?\d[\d,]*(?:/\d[\d,]*)?(?:\.\d+)?", "#", answer)


@pytest.mark.parametrize("stage", STAGES)
def test_wording_does_not_predict_the_verdict(stage):
    """D-16: no question wording (its words, numbers masked) maps to one answer class.

    Applies to every stage whose answers fall in two or more classes, whatever
    shape the spec declares. Over seeds 1-200, no word sequence seen at least 8
    times may draw one labelled answer class only.
    """
    classes_by_wording = defaultdict(list)
    all_classes = set()
    names = GeneratorRegistry.for_stage(stage, instantiate=False)
    gen = GeneratorRegistry.get(names[0])
    for seed in range(1, 201):
        problem = gen.generate(difficulty=1.0, _rng=random.Random(seed))
        cls = _answer_class(problem.answer)
        given = problem.steps[0].content if problem.steps[0].operation == "given" else ""
        classes_by_wording[_wording_key(problem.question_template, given)].append(cls)
        all_classes.add(cls)
    if len(all_classes) < 2:
        pytest.skip(f"{stage}: one answer class ({all_classes})")
    for key, seen in classes_by_wording.items():
        # A bucket that always answers a bare value (`#`, `(#, #)`) carries no
        # verdict: its wording names a sub-problem whose answer is always a
        # number (74.17's knapsack next to coin_min's `no solution`). A bucket
        # stuck on one LABELLED class is the D-16 defect.
        if len(seen) >= 8 and len(set(seen)) == 1 and re.search(r"[A-Za-z]", seen[0]):
            raise AssertionError((stage, " ".join(key), set(seen)))


# Stages whose trace writes `given: P0` instead of the `given:` echo to stay under the 512-token DSL
# ceiling (measured with the StarCoder2 tokenizer, seeds 1-400: 83.9 max 544 and
# 79.16 max 529 with the echo). The question still states every given.
NO_GIVEN_ECHO = {"83.9", "79.16"}


@pytest.mark.parametrize("stage", STAGES)
def test_trace_is_derived_not_ceremony(stage):
    draws = _draws(stage)
    bodies = set()
    for problem in draws:
        lines = [s.content for s in problem.steps]
        assert lines[0].startswith("given: "), f"{stage}: trace has no given: line"
        # `given: P0` (no echo) only where the echo would pass the 512 ceiling.
        assert (lines[0] == "given: P0") == (stage in NO_GIVEN_ECHO), (stage, lines[0])
        lines = lines[1:]
        assert lines[0].startswith("goal: ") and lines[1].startswith("route: ")
        assert lines[-1] == f"answer: {problem.answer}"
        # A goal names the unknown; `N+1`, `|r|−1`, `p−1` are part of a name.
        assert not re.search(r"\d", re.sub(r"[+−]1(?!\d)", "", lines[0])), f"{stage}: goal literal: {lines[0]}"
        body = tuple(lines[2:-2])
        assert body, f"{stage}: no derivation lines"
        bodies.add(body)
    assert len(bodies) > 1, f"{stage}: derivation is constant across seeds"


@pytest.mark.parametrize("stage", STAGES)
def test_same_question_same_answer_and_trace(stage):
    seen: dict[str, tuple] = {}
    for problem in _draws(stage):
        key = problem.question_template
        value = (problem.answer, problem.problem_type, tuple(s.content for s in problem.steps))
        assert seen.setdefault(key, value) == value, (stage, key)


LANED = [stage for stage in STAGES if SIBLINGS[stage].lanes]


@pytest.mark.parametrize("stage", LANED)
def test_tool_lanes_are_disjoint_and_conditionable(stage):
    """A laned sibling (71.17) splits its draws into tool-record lanes by the
    instance's family. Every lane must occur, each draw's problem_type must be
    one of the generator's declared problem_types, and asking for a lane must
    return only draws of that lane (the lane is chosen by rejection sampling,
    never by relabelling)."""
    generator = GeneratorRegistry.for_stage(stage)[0]
    declared = set(generator.problem_types)
    seen = {p.problem_type for p in _draws(stage)}
    assert seen == declared, (stage, seen, declared)
    for lane in sorted(declared):
        for seed in range(1, 11):
            problem = generator.generate(problem_type=lane, _rng=random.Random(seed))
            assert problem.problem_type == lane, (stage, lane, seed, problem.problem_type)


def test_schedule_fragment_lists_every_sibling_once():
    """The fragment is the one place the siblings are scheduled (SIB_BRIEF item 6)."""
    import yaml

    fragment = yaml.safe_load((ROOT / "configs" / "runs" / "stage71_84_siblings_bundled.yaml").read_text())
    sampled = [s for bundle in fragment["stages"] for s in bundle["sample_stages"]]
    evaluated = [s for bundle in fragment["stages"] for s in bundle["eval_stages"]]
    expected = [row.stage for row in SIBLING_STAGES if row.stage not in HELD_SIBLINGS]
    assert set(HELD_SIBLINGS) <= {row.stage for row in SIBLING_STAGES}
    assert all(reason.strip() for reason in HELD_SIBLINGS.values())
    assert sorted(sampled, key=_key) == sorted(expected, key=_key)
    assert len(sampled) == len(set(sampled))
    assert sorted(evaluated, key=_key) == sorted(expected, key=_key)
    for bundle in fragment["stages"]:
        band = bundle["stage_id"].split(".")[1]
        assert all(s.split(".")[0] == band for s in bundle["sample_stages"]), bundle["stage_id"]


def _key(stage: str) -> tuple[int, ...]:
    return tuple(int(x) for x in stage.split("."))


# ---------------------------------------------------------------------------
# W-SIBFIX (2026-09-27): defects the COVERAGE-2 classifier (COV-C) found in the
# sibling stages. Each test below failed on the siblings of commit 1fef56f.
# ---------------------------------------------------------------------------


def _sib_gen(stage: str):
    return GeneratorRegistry.get("verified_goal_sibling_" + stage.replace(".", "_"))


def _sib_draws(stage: str, n: int = 200) -> list[Problem]:
    gen = _sib_gen(stage)
    return [gen.generate(difficulty=1.0, _rng=random.Random(seed)) for seed in range(1, n + 1)]


def _with_payload(problem: Problem, mutate) -> Problem:
    """The same problem with its cert payload rewritten by ``mutate(payload)``."""
    payload = json.loads(base64.urlsafe_b64decode(problem.cert_payload[4:]))
    mutate(payload)
    return Problem(
        question_template=problem.question_template, steps=problem.steps, answer=problem.answer,
        stage=problem.stage, domain=problem.domain, problem_type=problem.problem_type,
        difficulty=problem.difficulty, symbolic_answer=problem.symbolic_answer,
        cert_payload="b64:" + base64.urlsafe_b64encode(
            json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).decode(),
    )


def _brute_homeomorphic(opens_x, opens_y) -> bool:
    """Is there a bijection of the underlying sets carrying T_X onto T_Y? (brute force)"""
    import itertools

    fx = {frozenset(s) for s in opens_x}
    fy = {frozenset(s) for s in opens_y}
    px = sorted(frozenset().union(*fx))
    py = sorted(frozenset().union(*fy))
    if len(px) != len(py):
        return False
    for perm in itertools.permutations(py):
        sigma = dict(zip(px, perm))
        if {frozenset(sigma[x] for x in s) for s in fx} == fy:
            return True
    return False


def test_81_15_answer_is_a_real_homeomorphism_verdict():
    """81.15 asks whether X and Y are homeomorphic. The key used to be |T_X|=|T_Y| only,
    a necessary condition, so it said "possible" for 57/200 non-homeomorphic pairs."""
    truths = []
    equal_count_negatives = 0
    for seed, problem in enumerate(_sib_draws("81.15"), start=1):
        check = next(c for c in _checks(problem) if "opens_x" in c)
        truth = _brute_homeomorphic(check["opens_x"], check["opens_y"])
        claimed = problem.answer.split(",")[0] in {"homeomorphic", "possible"}
        assert claimed == truth, (seed, problem.question_template, problem.answer)
        truths.append(truth)
        if not truth and len(check["opens_x"]) == len(check["opens_y"]):
            equal_count_negatives += 1
    assert 0.4 <= sum(truths) / len(truths) <= 0.6, sum(truths)
    # The count invariant must not decide the stage: enough negatives pass it.
    assert equal_count_negatives >= 40, equal_count_negatives


def test_81_15_oracle_refutes_a_count_only_key():
    """COV-C seed 8: |T_X|=|T_Y|=3 but {0} is open in X and no single point is open in Y."""
    from olympiad_data.certification.oracles._ops_siblings import OPS

    op = OPS["finite_homeomorphism"]
    check = {"op": "finite_homeomorphism", "points": [0, 1, 2],
             "opens_x": [[], [0], [0, 1, 2]], "opens_y": [[], [0, 1], [0, 1, 2]],
             "count_x": 3, "count_y": 3, "homeomorphic": True, "sigma": [0, 1, 2]}
    with pytest.raises(ValueError):
        op(check)
    op(check | {"homeomorphic": False, "sigma": None})
    # And the certifier path: a flipped verdict in a real draw is rejected.
    problem = next(p for p in _sib_draws("81.15", 40) if p.answer == "homeomorphic")

    def flip(payload):
        c = next(c for c in payload["checks"] if c["op"] == "finite_homeomorphism")
        c["homeomorphic"], c["sigma"] = False, None
        payload["answer"] = "not_homeomorphic"

    tampered = _with_payload(problem, flip)
    assert not build_certification_report(tampered, policy="olympiad_certified").accepted


def test_80_13_window_does_not_predict_the_verdict():
    """80.13 printed the support as the "check window" in the two rejection lanes and a
    proper sub-window in the density lane, so window≠support meant density 115/115."""
    by_feature: dict[bool, Counter] = defaultdict(Counter)
    for problem in _sib_draws("80.13"):
        m = re.search(r"on \[([^\]]+)\].*?window \[([^\]]+)\]", problem.question_template)
        assert m, problem.question_template
        verdict = problem.answer.split(",")[0]
        by_feature[m.group(1) != m.group(2)][verdict] += 1
    verdicts = set().union(*by_feature.values())
    assert verdicts == {"no_c", "no_density", "density"}, verdicts
    for feature, seen in by_feature.items():
        assert set(seen) == verdicts, (feature, seen)


def test_81_10_answer_is_the_count_the_question_asks_for():
    """81.10 asked "how many lie in B" and answered `inside=k/n`, a fraction."""
    for problem in _sib_draws("81.10", 60):
        assert re.fullmatch(r"\d+", problem.answer), (problem.question_template, problem.answer)
        members = sum(1 for s in problem.steps if s.content.endswith("∈B"))
        assert int(problem.answer) == members, (problem.answer, [s.content for s in problem.steps])
        assert "|B∩P|" in problem.question_template, problem.question_template


def test_72_18_asks_differentiability_not_continuity():
    """72.18 was 72.12 again (same template, 112/200 identical questions). Its parent 72.8 is
    `Differentiable Implies Continuous`: continuity gate first, then one-sided derivatives."""
    classes = Counter()
    for problem in _sib_draws("72.18"):
        verdict = problem.answer.split(",")[0]
        classes[verdict] += 1
        body = [s.content for s in problem.steps]
        derivative_lines = [line for line in body if "′" in line and line.startswith("eval:")]
        if verdict == "discontinuous":
            assert not derivative_lines, body
        else:
            assert derivative_lines, body
    assert set(classes) == {"discontinuous", "continuous_not_differentiable", "differentiable"}, classes
    assert max(classes.values()) <= 0.45 * sum(classes.values()), classes


def test_82_16_checks_the_identity_and_the_composition_leaf():
    """82.16 was 82.13 again (same f, g, c 200/200, labels 1:1). Its parent 82.8 is an
    assembly of identities and compositions: both functor laws, each able to fail alone."""
    outcomes = Counter(problem.answer for problem in _sib_draws("82.16"))
    expected = {f"id_law={a}, comp_law={b}" for a in ("true", "false") for b in ("true", "false")}
    assert set(outcomes) == expected, outcomes
    assert max(outcomes.values()) <= 0.35 * sum(outcomes.values()), outcomes


# Certified output fields of the NEW-instance ops above, and a wrong value for each.
# Corrupting any one of them (with the answer left alone) must be refuted by the oracle.
_OUTPUT_TAMPERS = {
    "81.15": ("finite_homeomorphism", {
        "count_x": lambda v: v + 1, "count_y": lambda v: v + 1,
        "homeomorphic": lambda v: not v, "sigma": lambda v: None if v else [0, 1, 2]}),
    "80.13": ("poly_density_window", {
        "mass": lambda v: [v[0] + 1, v[1]], "verdict": lambda v: "density" if v != "density" else "no_density",
        "c": lambda v: [1, 1] if v is None else [v[0] + 1, v[1]],
        "prob": lambda v: [1, 1] if v is None else [v[0] + 1, v[1]]}),
    "72.18": ("piecewise_diff_class", {
        "p_a": lambda v: v + 1, "q_a": lambda v: v + 1, "dp_a": lambda v: v + 1, "dq_a": lambda v: v + 1,
        "cls": lambda v: "differentiable" if v != "differentiable" else "discontinuous"}),
    "82.16": ("functor_laws", {
        "id_law": lambda v: not v, "comp_law": lambda v: not v}),
}


@pytest.mark.parametrize("stage", sorted(_OUTPUT_TAMPERS))
def test_new_instance_oracle_recomputes_every_output(stage):
    op, tampers = _OUTPUT_TAMPERS[stage]
    for problem in _sib_draws(stage, 30):
        assert build_certification_report(problem, policy="olympiad_certified").accepted
        for field, corrupt in tampers.items():
            def mutate(payload, field=field, corrupt=corrupt):
                check = next(c for c in payload["checks"] if c["op"] == op)
                check[field] = corrupt(check.get(field))
            tampered = _with_payload(problem, mutate)
            report = build_certification_report(tampered, policy="olympiad_certified")
            assert not report.accepted, (stage, field, problem.question_template)


def _duplicate_of(a: list[Problem], b: list[Problem]) -> bool:
    """Two stages are one stage when the instance the question states (its numbers, in
    order) is the same seed for seed and the answers carry the same information: equal,
    or relabelled 1:1 over a small label set (82.13 `functorial` = 82.16
    `structure_preserved`). Two different questions over one instance (80.10 asks ∫f dμ,
    80.11 asks E[X] from it) are not duplicates."""
    matched = [(x.answer, y.answer) for x, y in zip(a, b)
               if re.findall(r"\d+", x.question_template)
               and re.findall(r"\d+", x.question_template) == re.findall(r"\d+", y.question_template)]
    if len(matched) < len(a) // 4:
        return False
    if sum(x == y for x, y in matched) >= len(matched) // 2:
        return True
    forward, backward = {}, {}
    for x, y in matched:
        if forward.setdefault(x, y) != y or backward.setdefault(y, x) != x:
            return False
    return len(forward) <= len(matched) // 2


def test_no_sibling_is_a_duplicate_of_another_sibling():
    """Root CLAUDE.md: before adding a stage, check it does not already exist under
    another name. 72.18 = 72.12 and 82.16 = 82.13 did."""
    import itertools

    draws = {stage: _sib_draws(stage, 60) for stage in STAGES}
    dups = [(a, b) for a, b in itertools.combinations(STAGES, 2) if _duplicate_of(draws[a], draws[b])]
    assert not dups, dups
