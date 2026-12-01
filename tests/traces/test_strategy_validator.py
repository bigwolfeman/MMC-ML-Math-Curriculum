import importlib

from olympiad_data.traces.strategy import verify_strategy_trace
from olympiad_data.traces.tools import VerificationStatus


VALID_STAGE12_TRACE = (
    "given: equation=x^2 - 5x + 6=0",
    "goal: solve_for=x",
    "signals: monic_quadratic; integer_constant; integer_linear_coefficient",
    "recognize: strategy=hidden_factorization, cue=sum_product_roots",
    "factor: x^2 - 5x + 6=(x - 2)(x - 3)",
    "case: zero_product -> x - 2=0 or x - 3=0",
    "check: substitute solutions {2, 3} into original equation",
    "answer: x in {2, 3}",
)


def test_strategy_validator_accepts_canonical_trace():
    report = verify_strategy_trace(VALID_STAGE12_TRACE)

    assert report.valid
    assert report.errors == ()
    assert report.strategy_key == "hidden_factorization"
    assert report.checked_steps == len(VALID_STAGE12_TRACE)


def test_strategy_validator_rejects_missing_recognition():
    trace = tuple(line for line in VALID_STAGE12_TRACE if not line.startswith("recognize:"))

    report = verify_strategy_trace(trace)

    assert not report.valid
    assert (
        "trace must include a recognize:, strategy:, legal_transform:, route:, or use: step"
        in report.errors
    )


def test_strategy_validator_accepts_strategy_key_step():
    trace = tuple(
        "strategy: key=hidden_factorization"
        if line.startswith("recognize:")
        else line
        for line in VALID_STAGE12_TRACE
    )

    report = verify_strategy_trace(trace)

    assert report.valid
    assert report.strategy_key == "hidden_factorization"


def test_strategy_validator_rejects_unknown_strategy_key():
    trace = tuple(
        "recognize: strategy=magic_factorization, cue=none"
        if line.startswith("recognize:")
        else line
        for line in VALID_STAGE12_TRACE
    )

    report = verify_strategy_trace(trace)

    assert not report.valid
    assert "unsupported strategy key 'magic_factorization'" in report.errors


def test_strategy_validator_rejects_unresolved_slots_and_non_dsl_lines():
    trace = VALID_STAGE12_TRACE[:4] + (
        "{{TRACE_SLOT}}",
        "$x=2$",
        "check: substitute solutions {2, 3}",
    )

    report = verify_strategy_trace(trace)

    assert not report.valid
    assert any("unresolved trace slot marker" in error for error in report.errors)
    assert any("trace line must use strategy DSL prefix" in error for error in report.errors)


def test_strategy_validator_requires_substitution_rewrite():
    trace = (
        "given: equation=(x + 1)^2 - 5(x + 1) + 6=0",
        "goal: solve_for=x",
        "signals: repeated_inner_expression",
        "recognize: strategy=substitution_choice, cue=repeated_inner_expression",
        "choose_substitution: u=x + 1",
        "check: back_substitute u",
    )

    report = verify_strategy_trace(trace)

    assert not report.valid
    assert "substitution choice must include rewrite" in report.errors


def test_strategy_validator_rejects_odd_function_nonzero_at_zero():
    trace = (
        "given: f is odd, f(0)=-999",
        "goal: find f(-0)",
        "signals: input changes sign",
        "recognize: strategy=parity_additivity, cue=odd_function_rule",
        "derive_property: f(-x)=-f(x)",
        "substitute: x=0",
        "check: f(-0)=999",
    )

    report = verify_strategy_trace(trace)

    assert not report.valid
    assert "odd function trace assigns nonzero f(0); oddness forces f(0)=0" in report.errors
    assert "odd function trace should canonicalize -0 to 0" in report.errors


def test_strategy_validator_accepts_odd_function_zero_branch():
    trace = (
        "given: f is odd, f(0)=0",
        "goal: find f(0)",
        "signals: zero is its own negative",
        "recognize: strategy=parity_additivity, cue=odd_function_rule",
        "derive_property: f(0)=-f(0)",
        "substitute: x=0",
        "check: f(0)=0",
    )

    report = verify_strategy_trace(trace)

    assert report.valid, report.errors


def test_strategy_validator_rejects_impossible_regular_simple_graph():
    trace = (
        "given: vertices=2, every degree=3",
        "goal: count edges",
        "signals: each edge contributes two endpoint incidences",
        "recognize: strategy=double_counting, cue=count_incidences_two_ways",
        "model_as: vertex_edge_incidences",
        "count_total: incidences=2*3=6",
        "check: edges=incidences/2=3",
    )

    report = verify_strategy_trace(trace)

    assert not report.valid
    assert "simple regular graph trace has degree greater than vertices-1" in report.errors


def test_strategy_validator_rejects_incompatible_non_coprime_crt():
    trace = (
        "given: x==1 mod 6, x==2 mod 10",
        "goal: construct residue class if it exists",
        "signals: moduli share gcd 2",
        "recognize: strategy=crt_construction, cue=compatibility_gate",
        "construct: x=1+6t",
        "rewrite: 1+6t==2 mod 10",
        "check: residues differ modulo gcd",
    )

    report = verify_strategy_trace(trace)

    assert not report.valid
    assert "CRT trace has incompatible residues for non-coprime moduli" in report.errors


def test_strategy_validator_rejects_incompatible_residue_named_crt():
    trace = (
        "given: residue_a=1 mod 6, residue_b=2 mod 10",
        "goal: construct the merged residue class",
        "signals: shared gcd requires residues agree modulo gcd",
        "recognize: strategy=crt_construction, cue=noncoprime_compatibility_gate",
        "normalize: gcd(6, 10)=2",
        "case: 2-1 divisible by 2",
        "construct: x==1 mod 30",
        "check: residues agree modulo gcd",
    )

    report = verify_strategy_trace(trace)

    assert not report.valid
    assert "CRT trace has incompatible residues for non-coprime moduli" in report.errors


def test_strategy_validator_accepts_crt_incompatibility_proof():
    trace = (
        "given: residue_a=1 mod 6, residue_b=2 mod 10",
        "goal: decide whether the CRT system is compatible",
        "signals: shared gcd requires residues agree modulo gcd",
        "recognize: strategy=crt_construction, cue=noncoprime_compatibility_gate",
        "normalize: gcd(6, 10)=2",
        "case: 2-1 not divisible by 2",
        "reject: incompatible residue classes",
        "check: no integer can have two different residues modulo the shared gcd",
    )

    report = verify_strategy_trace(trace, use_z3=True)

    assert report.valid, report.errors
    assert report.solver_results[0].status is VerificationStatus.REFUTED


def test_strategy_validator_rejects_valuation_zero_and_orphaned_dependencies():
    trace = (
        "given: prime=2, value=0",
        "goal: compute v_2(0)",
        "signals: value may be zero",
        "recognize: strategy=valuation_lifting, cue=valuation_gate",
        "valuation: v_2(0)=0",
        "assemble: result from {L_missing}",
        "check: invalid leaf should be rejected",
    )

    report = verify_strategy_trace(trace)

    assert not report.valid
    assert "valuation trace asks for v_p(0), which is not finite" in report.errors
    assert "proof assembly references unknown dependency ids ['L_missing']" in report.errors


def test_strategy_validator_opt_in_z3_records_verified_obligations():
    trace = (
        "given: x==1 mod 6, x==7 mod 10",
        "goal: construct residue class if it exists",
        "signals: moduli share gcd 2",
        "recognize: strategy=crt_construction, cue=compatibility_gate",
        "construct: x=7+10t",
        "rewrite: 7+10t==1 mod 6",
        "check: residues agree modulo gcd",
    )

    report = verify_strategy_trace(trace, use_z3=True)

    assert report.valid, report.errors
    assert [result.status for result in report.solver_results] == [VerificationStatus.VERIFIED]
    assert report.solver_results[0].obligation.kind == "crt_compatibility"


def test_strategy_validator_z3_refutation_is_error():
    trace = (
        "given: vertices=3, degree=3, graph=simple_regular",
        "goal: count edges",
        "signals: each edge contributes two endpoint incidences",
        "recognize: strategy=double_counting, cue=count_incidences_two_ways",
        "model_as: vertex_edge_incidences",
        "count_total: incidences=vertices*degree=9",
        "check: edges=incidences/2=4.5",
    )

    report = verify_strategy_trace(trace, use_z3=True)

    assert not report.valid
    assert any("z3 refuted simple_graph_degree" in error for error in report.errors)


def test_strategy_validator_require_z3_rejects_unavailable_backend(monkeypatch):
    # This test blocks z3 via an in-process importlib patch, which only takes
    # effect when obligations run in-process. The isolated worker runs in a
    # separate interpreter that would import the real z3, so disable isolation
    # here to exercise the require_z3 + unavailable rejection logic directly.
    # (test_z3_isolation.py covers the isolated worker's own UNAVAILABLE path.)
    monkeypatch.setenv("OLYMPIAD_Z3_ISOLATION", "0")
    real_import_module = importlib.import_module

    def import_without_z3(name, package=None):
        if name == "z3":
            raise ImportError("blocked z3 import for test")
        return real_import_module(name, package)

    monkeypatch.setattr(importlib, "import_module", import_without_z3)

    trace = (
        "given: x==1 mod 6, x==7 mod 10",
        "goal: construct residue class if it exists",
        "signals: moduli share gcd 2",
        "recognize: strategy=crt_construction, cue=compatibility_gate",
        "construct: x=7+10t",
        "rewrite: 7+10t==1 mod 6",
        "check: residues agree modulo gcd",
    )
    report = verify_strategy_trace(trace, require_z3=True)

    assert not report.valid
    assert any("z3 did not verify" in error and "unavailable" in error for error in report.errors)
