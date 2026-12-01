from __future__ import annotations

import random

from olympiad_data.certification.certifier import build_certification_report
from olympiad_data.curriculum.stages import SIBLING_STAGE_IDS, SUBSTAGE_CONFIGS
from olympiad_data.generators.base import Problem, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.traces.computational import verify_computational_trace


def test_computational_stage_problem_types_meet_their_declared_policy():
    checked = 0
    covered: set[tuple[str, str]] = set()
    computational_parents = {"6", "7", "8", *(str(value) for value in range(63, 71))}
    for stage in SUBSTAGE_CONFIGS:
        parent = str(stage).split(".", 1)[0]
        if parent not in computational_parents:
            continue
        for name in GeneratorRegistry.for_stage(stage, instantiate=False):
            generator = GeneratorRegistry.get(name)
            for seed, problem_type in enumerate(generator.problem_types):
                problem = generator.generate(problem_type=problem_type, _rng=random.Random(seed))
                report = build_certification_report(problem, policy="olympiad_certified")
                assert report.accepted, (stage, name, problem_type, report.checks)
                if parent in {str(value) for value in range(63, 71)}:
                    assert report.achieved_level.value == "C1_answer_oracle"
                else:
                    assert report.achieved_level.value in {
                        "C0_shape_valid", "C1_answer_oracle"
                    }
                checked += 1
                covered.add((str(stage), problem_type))
    # 982 -> 984: stage 64.1 (homogeneous_incidence_64_1) gained 2 new
    # problem_types (scale_factor, incidence_value) as part of the shortcut-
    # fix pass on 62-70 answer-collapse stages; both certify at
    # C1_answer_oracle (the assertions above this line already cover them --
    # this is a count bump, not a policy change).
    #
    # 984 -> 994 on 2026-07-25, from the trace-quality pass on 37+. +4 of that
    # is stage 66.1 (halfspace_membership_out, segment_outside,
    # segment_off_line) and 66.2 (cubic_convex_region); the remaining +6 came
    # from sibling generator files rebuilt in the same pass. All certify at
    # C1_answer_oracle via the per-problem_type assertions above -- this line
    # is only a coverage count, so that a stage silently dropping out of the
    # registry still fails.
    # 2026-08-01: this assertion was `checked == 994` and it counted
    # (generator, problem_type) PAIRS. That is not invariant to how a stage's
    # problem types are split across registrations, and the band-6 repair split
    # every `*_diversity_a`/`_b` pair -- which had been BYTE-IDENTICAL clones,
    # each declaring the full type list -- into disjoint rosters. Pairs fell
    # 994 -> 748 with no change in what is covered, purely because the
    # double-counting stopped.
    #
    # Measured against bd65a73 rather than assumed: 994 pairs but only 762
    # DISTINCT (stage, problem_type). So ~23% of the old headline was one
    # generator counted twice. Asserting on distinct coverage makes the number
    # mean what the comment always claimed it meant.
    #
    # The residual 762 -> 748 is 53 combinations removed and 39 added, and the
    # 53 are not a regression -- they were the canned lookup entries this
    # quarter's work exists to delete. Verified by drawing them pre-repair:
    #
    #   6.11.2 boundary_99   -> 1 distinct question, always \sqrt{891}
    #   6.11.2 boundary_1000 -> 1 distinct question, always \sqrt{1000}
    #   6.12.1 add_zero      -> 1 distinct question, always x+0 < 10
    #
    # and each leaked its own case name into the VISIBLE question ("Simplify
    # radical-boundary-99 $\sqrt{891}$") -- a D-16 vocabulary tell on top of a
    # one-instance pool. This count was measuring the defect as coverage.
    #
    # The boundary VALUES those cases nominally protected (CLAUDE.md's
    # "inclusive boundaries" rule) survive the repair and are far better served
    # by the parameterised draws: 6.11.2 now reaches 1,936 distinct numerals
    # >= 99 up to 998,001, against one hardcoded \sqrt{1000} before.
    #
    # Checked for downstream breakage before accepting the rename: none of the
    # 27 removed problem_type names appears anywhere in src/olympiad_data/rl/
    # or configs/atoms/, so no reward route or atom manifest enumerates them.
    #
    # 2026-09-27: the old lanes and the sibling lanes are pinned apart. Commit
    # 1fef56f registered 4 beside siblings in band 8 and added 7 combinations
    # (8.8 boundary_residue_linear; 8.9 crt_pair, linear_congruence,
    # square_congruence, sum_two_squares; 8.10 candidate_class; 8.11
    # euclid_param_check). One total of 755 would let a lost old lane hide
    # behind a new sibling. maintainer ruling R1 says the old stages are never
    # edited, so the old count stays 748 and a sibling change moves only the
    # second number.
    #
    # 2026-10-06 (8016326, W-D76, the maintainer: "Yeah that has go be changed"): the
    # deferred-repair queue edits old stages by ruling, and D-76 merged 8.4's
    # three threshold lanes (one surface answering yes, yes, no) into one
    # `divisibility_threshold` lane: 748 - 3 + 1 = 746. This pin went unnoticed
    # until 2026-11-07 because the wave REG suites did not run tests/certification.
    old_lanes = {pair for pair in covered if pair[0] not in SIBLING_STAGE_IDS}
    sibling_lanes = covered - old_lanes
    assert len(old_lanes) == 746, sorted(old_lanes)
    assert len(sibling_lanes) == 7, sorted(sibling_lanes)
    assert checked == len(covered), (
        f"{checked - len(covered)} (stage, problem_type) combinations are "
        f"declared by more than one generator on the same stage. That is the "
        f"identical-clone registration defect: two registrations that declare "
        f"the same types are one generator wearing two names, and they double "
        f"the stage's sampling weight without adding an instance."
    )


def test_computational_trace_rejects_unwrapped_or_unlabelled_steps():
    problem = Problem(
        question_template="Compute.",
        steps=(ReasoningStep(content="x=1", operation=""),),
        answer="1",
        stage="65.1",
        domain="algebra",
        problem_type="broken",
        difficulty=1.0,
        symbolic_answer="1",
    )
    report = verify_computational_trace(problem)
    assert not report.valid
    assert any("wrapped in $...$" in error for error in report.errors)
    assert any("requires an operation label" in error for error in report.errors)
