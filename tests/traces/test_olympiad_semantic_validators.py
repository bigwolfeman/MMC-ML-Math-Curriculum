from olympiad_data.traces.strategy import verify_strategy_trace


def test_semantic_validator_rejects_incomplete_branch_exhaustive_marker():
    trace = (
        "given: n is an integer",
        "goal: prove residue case statement",
        "signals: proof splits by residue modulo 4",
        "recognize: strategy=case_proof_skeleton, cue=residue_cases",
        "branch_exhaustive: modulus=4 residues={0,1,3}",
        "case: n==0 mod 4",
        "case: n==1 mod 4",
        "case: n==3 mod 4",
        "check: branches are listed",
    )

    report = verify_strategy_trace(trace)

    assert not report.valid
    assert "branch_exhaustive residues do not cover modulo 4; missing=[2]" in report.errors


def test_semantic_validator_rejects_unattainable_equality_marker():
    trace = (
        "given: x>0, expression=x+1/x",
        "goal: find_minimum",
        "signals: AM-GM equality candidate must be checked",
        "recognize: strategy=am_gm_direct, cue=two_positive_terms",
        "bound: x+1/x>=2",
        "equality_case: x=0 makes equality",
        "equality_attainable: false, x=0 violates x>0",
        "check: lower bound only",
    )

    report = verify_strategy_trace(trace)

    assert not report.valid
    assert "equality_attainable marker rejects the equality case" in report.errors


def test_semantic_validator_requires_precondition_check_before_theorem_use():
    trace = (
        "given: ABCD is a quadrilateral",
        "goal: prove opposite angles supplementary",
        "signals: cyclic quadrilateral theorem would apply only if cyclic",
        "recognize: strategy=geometry_leaf_verification, cue=theorem_leaf",
        "use_theorem: cyclic_opposite_angles",
        "claim: L1 angle_A+angle_C=180",
        "check: theorem conclusion recorded",
    )

    report = verify_strategy_trace(trace)

    assert not report.valid
    assert "step 4: theorem use must be preceded by precondition_check" in report.errors


def test_semantic_validator_rejects_failed_precondition_check():
    trace = (
        "given: ABCD is a quadrilateral",
        "goal: prove opposite angles supplementary",
        "signals: cyclic quadrilateral theorem requires cyclic predicate",
        "recognize: strategy=geometry_leaf_verification, cue=theorem_leaf",
        "precondition_check: cyclic(ABCD)=false",
        "use_theorem: cyclic_opposite_angles",
        "claim: L1 angle_A+angle_C=180",
        "check: theorem conclusion recorded",
    )

    report = verify_strategy_trace(trace)

    assert not report.valid
    assert "precondition_check marker reports failed theorem preconditions" in report.errors


def test_semantic_validator_accepts_checked_theorem_use():
    trace = (
        "given: ABCD is cyclic",
        "goal: prove opposite angles supplementary",
        "signals: cyclic quadrilateral theorem has its precondition",
        "recognize: strategy=geometry_leaf_verification, cue=theorem_leaf",
        "precondition_check: cyclic(ABCD)=true",
        "use_theorem: cyclic_opposite_angles",
        "claim: L1 angle_A+angle_C=180",
        "check: theorem conclusion recorded",
    )

    report = verify_strategy_trace(trace)

    assert report.valid, report.errors


def test_semantic_validator_rejects_impossible_simple_graph_degree_sequence():
    trace = (
        "given: vertices=4, degree_sequence={3,3,3,2}, graph=simple",
        "goal: decide if graph data is feasible",
        "signals: simple graph degree sum must be even",
        "recognize: strategy=graph_interpretation, cue=degree_sequence_feasibility",
        "model_as: simple_graph_degree_sequence",
        "check: degree data accepted",
    )

    report = verify_strategy_trace(trace)

    assert not report.valid
    assert "simple graph degree sequence has odd degree sum" in report.errors


def test_semantic_validator_checks_all_crt_pairs():
    trace = (
        "given: x==1 mod 6, x==7 mod 10, x==2 mod 15",
        "goal: construct residue class if it exists",
        "signals: pairwise shared gcd compatibility is required",
        "recognize: strategy=crt_construction, cue=pairwise_compatibility_gate",
        "construct: merge congruences in order",
        "check: all pairs are compatible",
    )

    report = verify_strategy_trace(trace)

    assert not report.valid
    assert "CRT trace has incompatible residues for non-coprime moduli" in report.errors


def test_semantic_validator_rejects_proof_assembly_omitted_lemma():
    trace = (
        "given: preconditions={P0}; P0:a,b real",
        "goal: prove target inequality",
        "signals: verified leaves must all reach assembly",
        "recognize: strategy=proof_assembly, cue=verified_leaves_plus_dependency_graph",
        "claim: P0 a,b real",
        "lemma: L1 expansion leaf",
        "depends_on: L1 <- {P0}",
        "lemma: L2 nonnegative leaf",
        "depends_on: L2 <- {P0}",
        "assemble: target <- {L1}",
        "check: deps={L1,L2}; branches_exhaustive=single",
        "answer: proof assembled",
    )

    report = verify_strategy_trace(trace)

    assert not report.valid
    assert "proof assembly omits lemma ids ['L2']" in report.errors
