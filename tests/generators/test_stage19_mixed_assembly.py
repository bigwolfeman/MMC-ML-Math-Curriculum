"""Stage 19 mixed-assembly generators — canonical trace-DSL contract.

2026-07-19 trace-grammar rewrite. The pre-rewrite tests asserted the gamed
surface (fake ``branch_exhaustive: modulus=2`` parity leaf, ``legal_transform:``
prose, constant ``proof assembled`` answers, 16/18-step assemblies). This suite
asserts the honest contract:

- traces are built through ``trace_dsl.Trace`` (route:/use: tactic, grounded
  literals, no legacy strategy markers);
- single-leaf lanes (19.1/2/3/4/6/9) answer the certified numeric value and
  certify at C2 under the strict olympiad_certified policy;
- multi-leaf assemblies (19.5/7/8) certify at C3, and 19.5's answer consumes
  BOTH the distance leaf and the CRT leaf (AB^2 + (x mod m1·m2));
- oracle tampers are refuted (No-Theater: the checks fail when the math is
  broken).
"""

import dataclasses
import random
import re

import olympiad_data.generators  # noqa: F401  (register generators)
from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.core.types import Domain
from olympiad_data.generators.registry import GeneratorRegistry


# stage -> (generator name, domain, certification level under olympiad_certified)
STAGE19 = {
    "19.1": ("aime_algebra_19_1", Domain.ALGEBRA, CertificationLevel.C2_PROOF_LEAF),
    "19.2": ("aime_number_theory_19_2", Domain.NUMBER_THEORY, CertificationLevel.C2_PROOF_LEAF),
    "19.3": ("aime_geometry_19_3", Domain.GEOMETRY, CertificationLevel.C2_PROOF_LEAF),
    "19.4": ("aime_combinatorics_19_4", Domain.COMBINATORICS, CertificationLevel.C2_PROOF_LEAF),
    "19.5": ("mixed_two_domain_19_5", Domain.COMPETITION, CertificationLevel.C3_PROOF_ASSEMBLY),
    "19.6": ("proof_olympiad_algebra_19_6", Domain.ALGEBRA, CertificationLevel.C2_PROOF_LEAF),
    "19.7": ("proof_olympiad_number_theory_19_7", Domain.NUMBER_THEORY, CertificationLevel.C3_PROOF_ASSEMBLY),
    # GateFix (2026-07-20): 19.8 was two parity branch coverages, both decorative
    # (nothing consumes either split) with no independent recompute leaf -> under
    # the honest-C3 gate it earns no genuine leaf and no C2 solver leaf, so its
    # honest tier is C1 (symbolic verdict answer). REDESIGN CANDIDATE for a real
    # proof tier (route the case split into a consuming leaf).
    "19.8": ("proof_olympiad_combinatorics_19_8", Domain.COMBINATORICS, CertificationLevel.C1_ANSWER_ORACLE),
    "19.9": ("proof_olympiad_geometry_19_9", Domain.GEOMETRY, CertificationLevel.C2_PROOF_LEAF),
}

# Legacy strategy-DSL markers the rewrite removed; must never reappear.
FORBIDDEN = (
    "legal_transform:",
    "recognize:",
    "signals:",
    "branch_exhaustive: modulus=2 residues={0,1}",  # the decorative parity leaf
    "branch_exhaustive: modulus=1",  # the singleton gaming branch
    "proof leaf assembled",
    "answer: proof assembled",
)

# Proof-verdict lanes: the answer is an impossibility/parity conclusion, so a
# low answer-entropy is inherent (signal lives in the assembled trace).
VERDICT_STAGES = {"19.7", "19.8"}


def _ints(text: str) -> list[int]:
    return [int(v.replace(",", "")) for v in re.findall(r"-?\d[\d,]*", text)]


def _pi(text: str) -> int:
    return int(text.replace(",", ""))


def _coordB(given: str) -> tuple[int, int]:
    m = re.search(r"B=\(([−-]?\d[\d,]*),([−-]?\d[\d,]*)\)", given)
    return _pi(m.group(1)), _pi(m.group(2))


def _crt(given: str) -> tuple[int, int, int, int]:
    pairs = re.findall(r"x==([−-]?\d[\d,]*) mod ([−-]?\d[\d,]*)", given)
    (a, m1), (b, m2) = [(_pi(x), _pi(y)) for x, y in pairs]
    return a, m1, b, m2


def _independent_answer(stage: str, p) -> str:
    """Recompute the certified answer from the trace givens, independently."""
    g = p.steps[0].content
    if stage == "19.1":
        s, i, x = _ints(g.replace("f(x)=", "").replace("x+", " "))[:3]
        return f"{s * x + i:,}"
    if stage == "19.2":
        a, m1, b, m2 = _crt(g)
        x = (a + m1 * (((b - a) * pow(m1, -1, m2)) % m2)) % (m1 * m2)
        return f"{x:,} mod {m1 * m2:,}"
    if stage == "19.3":
        dx, dy = _coordB(g)
        return f"{dx * dx + dy * dy:,}"
    if stage == "19.4":
        n = _ints(g)[0]
        return f"{2 ** (n - 1):,}"
    if stage == "19.5":
        dx, dy = _coordB(g)
        a, m1, b, m2 = _crt(g)
        x = (a + m1 * (((b - a) * pow(m1, -1, m2)) % m2)) % (m1 * m2)
        return f"{dx * dx + dy * dy + x:,}"
    if stage == "19.6":
        a, b = _ints(g)[:2]
        return f"{(a - b) ** 2:,}"
    if stage == "19.7":
        # DecideFix (2026-07-23): 19.7 now draws a solvable vs impossible target.
        # Recompute the verdict independently from the disclosed modulus+target.
        m = int(re.search(r"mod (\d+)", g).group(1))
        target = int(re.search(r"target_residue=(-?\d+)", g).group(1))
        residues = {(r * r) % m for r in range(m)}
        return "solvable assembled" if target % m in residues else "contradiction assembled"
    if stage == "19.8":
        s, t = _ints(g)[:2]
        return f"unreachable: {s % 2}≠{t % 2}"
    if stage == "19.9":
        angle = _ints(g)[0]
        return f"{180 - angle:,}"
    raise AssertionError(stage)


def _replace_step(problem, old: str, new: str):
    from olympiad_data.generators.base import ReasoningStep

    steps = tuple(
        ReasoningStep(content=new, operation=step.operation) if step.content == old else step
        for step in problem.steps
    )
    return dataclasses.replace(problem, steps=steps)


def test_stage19_generators_register_exact_substages():
    for stage_id, (name, _domain, _level) in STAGE19.items():
        assert GeneratorRegistry.for_stage(stage_id, instantiate=False) == [name]


def test_stage19_traces_use_canonical_grammar_and_drop_legacy_markers():
    for stage_id, (name, domain, _level) in STAGE19.items():
        gen = GeneratorRegistry.get(name)
        for seed in range(60):
            p = gen.generate(_rng=random.Random(seed))
            trace = "\n".join(s.content for s in p.steps)
            surface = p.question_template + "\n" + p.answer + "\n" + trace

            assert p.stage == stage_id
            assert p.domain == domain
            assert p.difficulty == 1.0
            assert p.problem_type in gen.problem_types
            # canonical tactic line (route: or use:)
            assert any(s.content.startswith(("route:", "use:")) for s in p.steps), name
            for marker in FORBIDDEN:
                assert marker not in surface, (name, marker)
            assert "{{" not in surface and "}}" not in surface
            assert "TODO" not in surface and "placeholder" not in surface.lower()
            # trace_dsl budget (formatter ceiling is 40)
            assert len(p.steps) <= 40


def test_stage19_problem_types_are_reachable_and_certified():
    for stage_id, (name, _domain, level) in STAGE19.items():
        gen = GeneratorRegistry.get(name)
        for seed, ptype in enumerate(gen.problem_types, start=1300):
            p = gen.generate(problem_type=ptype, _rng=random.Random(seed))
            assert p.problem_type == ptype
            report = build_certification_report(p, policy="olympiad_certified")
            assert report.accepted, (name, ptype, report.checks)
            assert report.achieved_level is level, (name, ptype, report.achieved_level)


def test_stage19_answers_are_the_independently_recomputed_value():
    for stage_id, (name, _domain, _level) in STAGE19.items():
        gen = GeneratorRegistry.get(name)
        for seed in range(120):
            p = gen.generate(_rng=random.Random(seed))
            assert p.answer == _independent_answer(stage_id, p), (name, p.steps[0].content, p.answer)


def test_stage19_generation_is_deterministic():
    for _stage_id, (name, _domain, _level) in STAGE19.items():
        gen = GeneratorRegistry.get(name)
        for seed in range(30):
            a = gen.generate(_rng=random.Random(seed))
            b = gen.generate(_rng=random.Random(seed))
            assert a.question_template == b.question_template
            assert a.answer == b.answer
            assert tuple(s.content for s in a.steps) == tuple(s.content for s in b.steps)


def test_stage19_no_constant_answer_lanes_except_documented_verdicts():
    for stage_id, (name, _domain, _level) in STAGE19.items():
        gen = GeneratorRegistry.get(name)
        for ptype in gen.problem_types:
            answers = {gen.generate(problem_type=ptype, _rng=random.Random(k)).answer for k in range(200)}
            if stage_id in VERDICT_STAGES:
                # proof-verdict lanes: answer entropy is inherent; still not > a
                # tiny witness set.
                assert 1 <= len(answers) <= 2, (name, ptype, len(answers))
            else:
                assert len(answers) >= 2, (name, ptype)


def test_stage19_certifies_at_expected_level_broadly():
    for stage_id, (name, _domain, level) in STAGE19.items():
        gen = GeneratorRegistry.get(name)
        for seed in range(100):
            p = gen.generate(_rng=random.Random(seed))
            report = build_certification_report(p, policy="olympiad_certified")
            assert report.accepted, (name, report.checks)
            assert report.achieved_level is level, (name, report.achieved_level)


# --- 19.2 CRT: answer solves both congruences -----------------------------
def test_stage19_crt_answer_satisfies_both_congruences():
    gen = GeneratorRegistry.get("aime_number_theory_19_2")
    for seed in range(80):
        p = gen.generate(_rng=random.Random(seed))
        a, m1, b, m2 = _crt(p.steps[0].content)
        x, modulus = _ints(p.answer)
        assert x % m1 == a and x % m2 == b and modulus == m1 * m2


# --- 19.5 genuine two-leaf handoff ----------------------------------------
def test_stage19_mixed_handoff_answer_consumes_both_leaves_and_is_c3():
    gen = GeneratorRegistry.get("mixed_two_domain_19_5")
    for seed in range(80):
        p = gen.generate(_rng=random.Random(seed))
        report = build_certification_report(p, policy="olympiad_certified")
        assert report.accepted, report.checks
        assert report.achieved_level is CertificationLevel.C3_PROOF_ASSEMBLY
        # answer = AB^2 + (x mod m1 m2): a genuine function of BOTH leaves.
        dx, dy = _coordB(p.steps[0].content)
        a, m1, b, m2 = _crt(p.steps[0].content)
        x = (a + m1 * (((b - a) * pow(m1, -1, m2)) % m2)) % (m1 * m2)
        assert _ints(p.answer)[0] == dx * dx + dy * dy + x
        # both leaf certificates are independently verified
        detail = next(c for c in report.checks if c.id == "proof_leaf_certificates").details
        blob = " ".join(detail)
        assert "L_dist->geometry_coordinate_distance" in blob
        assert "L_crt->nt_crt_pair" in blob


# --- Tamper refutation (No-Theater: broken math must not certify) ----------
def test_stage19_1_wrong_affine_value_is_refuted():
    p = GeneratorRegistry.get("aime_algebra_19_1").generate(_rng=random.Random(0))
    leaf = next(s.content for s in p.steps if s.content.startswith("prove_leaf:"))
    bad = _replace_step(p, leaf, leaf.rsplit("value=", 1)[0] + "value=999,999")
    report = build_certification_report(bad, policy="olympiad_certified")
    assert not report.accepted
    assert any(c.id == "algebra_affine_value" and c.status.value == "refuted" for c in report.checks)


def test_stage19_5_broken_distance_leaf_is_refuted():
    p = GeneratorRegistry.get("mixed_two_domain_19_5").generate(_rng=random.Random(0))
    check = next(s.content for s in p.steps if s.content.startswith("check: AB^2="))
    bad = _replace_step(p, check, "check: AB^2=1")
    report = build_certification_report(bad, policy="olympiad_certified")
    assert not report.accepted
    assert any(c.id == "geometry_coordinate_distance" and c.status.value == "refuted" for c in report.checks)


def test_stage19_7_quadratic_residue_that_is_a_square_is_refuted():
    p = GeneratorRegistry.get("proof_olympiad_number_theory_19_7").generate(
        problem_type="mod4_residue_contradiction", _rng=random.Random(0)
    )
    check = next(s.content for s in p.steps if "expected_refutation=quadratic_residue" in s.content)
    # target 1 IS a quadratic residue mod 4 -> the refutation claim is false.
    bad = _replace_step(p, check, re.sub(r"target=\d+", "target=1", check))
    report = build_certification_report(bad, policy="olympiad_certified")
    assert not report.accepted
    assert any(
        c.id == "nt_quadratic_residue_contradiction" and c.status.value == "refuted"
        for c in report.checks
    )


def test_stage19_4_wrong_subset_count_is_refuted():
    # covers the combinatorics forced_element_subsets dispatch (small/large lanes
    # added in this rewrite): a tampered answer must not certify.
    p = GeneratorRegistry.get("aime_combinatorics_19_4").generate(
        problem_type="small_set_subset_assembly", _rng=random.Random(3)
    )
    bad = dataclasses.replace(p, answer=str(int(p.answer.replace(",", "")) + 1), numeric_answer=None)
    report = build_certification_report(bad, policy="olympiad_certified")
    assert not report.accepted
    assert any(
        c.id == "combinatorics_exact_count" and c.status.value == "refuted" for c in report.checks
    )


def test_stage19_9_wrong_cyclic_angle_sum_is_refuted():
    p = GeneratorRegistry.get("proof_olympiad_geometry_19_9").generate(_rng=random.Random(0))
    derive = next(s.content for s in p.steps if s.content.startswith("derive_property:"))
    bad = _replace_step(p, derive, derive.rsplit("=", 1)[0] + "=179")
    report = build_certification_report(bad, policy="olympiad_certified")
    assert not report.accepted
    angle = next(c for c in report.checks if c.id == "geometry_cyclic_angle_relation")
    assert angle.status.value == "refuted"
    assert any("expected 180" in d for d in angle.details)
