"""Accept + refute tests for the stage 83/84 synthesis + proof-capstone ops.

The 83.8 covariance/eigen payloads are the PLAN §2/83.8 worked example
([MECH]: E[xy]=1/2, Sigma=[[1,1/2],[1/2,1]], eigs {3/2,1/2}, max var 3/2);
84.5/84.6 payloads are the PLAN worked residue-exhaustion and ext-Euclid
examples. A C3 assembly round-trip is exercised at the end.
"""

from __future__ import annotations

from _breadth_payload_fixture import assert_certifies, assert_refutes

_S83 = {"stage": "83.8", "check_id": "verified_synthesis2_exact"}
_S84 = {"stage": "84.5", "check_id": "verified_broad_proof_exact"}


# --- cov_matrix_psd (PLAN §2/83.8) --------------------------------------------

_COV_OK = {
    "op": "cov_matrix_psd",
    "support": [[1, 1], [-1, -1], [1, -1], [-1, 1]],
    "probs": [[3, 8], [3, 8], [1, 8], [1, 8]],
    "mean": [[0, 1], [0, 1]],
    "sigma": [[[1, 1], [1, 2]], [[1, 2], [1, 1]]],
    "psd": True,
}


def test_cov_matrix_psd_certifies_plan_example():
    assert_certifies([_COV_OK], **_S83)


def test_cov_matrix_psd_refutes_wrong_covariance_entry():
    assert_refutes(
        [{**_COV_OK, "sigma": [[[1, 1], [1, 4]], [[1, 4], [1, 1]]]}],
        **_S83,
    )


def test_cov_matrix_psd_refutes_false_psd_claim():
    assert_refutes([{**_COV_OK, "psd": False}], **_S83)


def test_cov_matrix_psd_refutes_unnormalized_probs():
    assert_refutes(
        [{**_COV_OK, "probs": [[3, 8], [3, 8], [1, 8], [2, 8]]}],
        **_S83,
    )


# --- eig_2x2_rational (PLAN §2/83.8) --------------------------------------------

_EIG_OK = {
    "op": "eig_2x2_rational",
    "m": [[[1, 1], [1, 2]], [[1, 2], [1, 1]]],
    "eigs": [[3, 2], [1, 2]],
    "vecs": [[1, 1], [1, -1]],
}


def test_eig_2x2_certifies_plan_example():
    assert_certifies([_EIG_OK], **_S83)


def test_eig_2x2_refutes_wrong_eigenvalue():
    assert_refutes([{**_EIG_OK, "eigs": [[2, 1], [1, 2]]}], **_S83)


def test_eig_2x2_refutes_wrong_eigenvector():
    assert_refutes([{**_EIG_OK, "vecs": [[1, 1], [1, 1]]}], **_S83)


def test_eig_2x2_refutes_zero_eigenvector():
    assert_refutes([{**_EIG_OK, "vecs": [[1, 1], [0, 0]]}], **_S83)


# --- normal_equations_2x2 ---------------------------------------------------------
# A = [[1,1],[1,2],[1,3]], y = [1,2,2]: AtA=[[3,6],[6,14]], Aty=[5,11],
# solution (2/3, 1/2), resid2 = 1/6.

_NORMAL_OK = {
    "op": "normal_equations_2x2",
    "A": [[1, 1], [1, 2], [1, 3]],
    "y": [1, 2, 2],
    "AtA": [[3, 6], [6, 14]],
    "Aty": [5, 11],
    "solution": [[2, 3], [1, 2]],
    "resid2": [1, 6],
    "unique": True,
}


def test_normal_equations_certifies_unique_and_singular():
    assert_certifies(
        [
            _NORMAL_OK,
            {
                "op": "normal_equations_2x2",
                "A": [[1, 2], [2, 4]],
                "y": [1, 2],
                "AtA": [[5, 10], [10, 20]],
                "Aty": [5, 10],
                "unique": False,
            },
        ],
        **_S83,
    )


def test_normal_equations_refutes_wrong_solution():
    assert_refutes([{**_NORMAL_OK, "solution": [[1, 3], [1, 2]]}], **_S83)


def test_normal_equations_refutes_wrong_residual():
    assert_refutes([{**_NORMAL_OK, "resid2": [1, 3]}], **_S83)


def test_normal_equations_refutes_singular_claimed_unique():
    assert_refutes(
        [
            {
                "op": "normal_equations_2x2",
                "A": [[1, 2], [2, 4]],
                "y": [1, 2],
                "AtA": [[5, 10], [10, 20]],
                "Aty": [5, 10],
                "unique": True,
                "solution": [[1, 5], [0, 1]],
            }
        ],
        **_S83,
    )


# --- rayleigh_max -----------------------------------------------------------------


def test_rayleigh_max_certifies():
    assert_certifies([{"op": "rayleigh_max", "eigs": [[3, 2], [1, 2]], "max": [3, 2]}], **_S83)


def test_rayleigh_max_refutes_wrong_max():
    assert_refutes([{"op": "rayleigh_max", "eigs": [[3, 2], [1, 2]], "max": [1, 2]}], **_S83)


# --- hypothesis_ledger_bind ---------------------------------------------------------

_ROLLE = ["continuous_on_ab", "differentiable_on_ab", "equal_endpoints"]

_LEDGER_OK = {
    "op": "hypothesis_ledger_bind",
    "preconditions": _ROLLE,
    "bindings": [
        ["continuous_on_ab", "polynomial"],
        ["differentiable_on_ab", "polynomial"],
        ["equal_endpoints", "f(0)=f(2)=0"],
    ],
    "all_bound": True,
    "conclusion_enabled": True,
}


def test_hypothesis_ledger_certifies_bound_and_unbound():
    assert_certifies(
        [
            _LEDGER_OK,
            {
                "op": "hypothesis_ledger_bind",
                "preconditions": _ROLLE,
                "bindings": [["continuous_on_ab", "|x| continuous"], ["equal_endpoints", "f(-1)=f(1)"]],
                "all_bound": False,
                "conclusion_enabled": False,
                "unbound": ["differentiable_on_ab"],
            },
        ],
        **_S84,
    )


def test_hypothesis_ledger_refutes_conclusion_without_binding():
    bad = {
        "op": "hypothesis_ledger_bind",
        "preconditions": _ROLLE,
        "bindings": [["continuous_on_ab", "|x| continuous"], ["equal_endpoints", "f(-1)=f(1)"]],
        "all_bound": False,
        "conclusion_enabled": True,
        "unbound": ["differentiable_on_ab"],
    }
    assert_refutes([bad], **_S84)


def test_hypothesis_ledger_refutes_false_all_bound_claim():
    bad = {**_LEDGER_OK, "bindings": _LEDGER_OK["bindings"][:2]}
    assert_refutes([bad], **_S84)


# --- induction_certificate ------------------------------------------------------------

_INDUCTION_OK = {
    "op": "induction_certificate",
    "statement_family": "sum_odd_square",
    "base_n": 1,
    "replay_to": 8,
    "instances": [[1, 1], [8, 64]],
}


def test_induction_certificate_certifies_sum_and_geometric_families():
    assert_certifies(
        [
            _INDUCTION_OK,
            {
                "op": "induction_certificate",
                "statement_family": "geometric_sum",
                "r": [2, 1],
                "base_n": 0,
                "replay_to": 5,
                "instances": [[5, 63]],
            },
        ],
        **_S84,
    )


def test_induction_certificate_refutes_wrong_instance_value():
    assert_refutes([{**_INDUCTION_OK, "instances": [[8, 63]]}], **_S84)


def test_induction_certificate_refutes_geometric_ratio_one():
    assert_refutes(
        [
            {
                "op": "induction_certificate",
                "statement_family": "geometric_sum",
                "r": [1, 1],
                "base_n": 0,
                "replay_to": 3,
                "instances": [[3, 4]],
            }
        ],
        **_S84,
    )


# --- exhaustive_residue_cases (PLAN §2/84.5) --------------------------------------------

_RESIDUE_OK = {
    "op": "exhaustive_residue_cases",
    "modulus": 4,
    "expr": "square",
    "residues": [0, 1, 2, 3],
    "values": [0, 1, 0, 1],
    "target": 2,
    "target_hit": False,
}


def test_exhaustive_residue_certifies_plan_example():
    assert_certifies([_RESIDUE_OK], **_S84)


def test_exhaustive_residue_refutes_wrong_value_row():
    assert_refutes([{**_RESIDUE_OK, "values": [0, 1, 0, 3]}], **_S84)


def test_exhaustive_residue_refutes_incomplete_case_list():
    assert_refutes([{**_RESIDUE_OK, "residues": [0, 1, 3], "values": [0, 1, 1]}], **_S84)


def test_exhaustive_residue_refutes_false_hit_claim():
    assert_refutes([{**_RESIDUE_OK, "target_hit": True}], **_S84)


# --- ext_euclid_witness (PLAN §2/84.6) ----------------------------------------------------

_EUCLID_OK = {
    "op": "ext_euclid_witness",
    "a": 7, "m": 26, "inverse": 15, "bezout_s": -11, "bezout_t": 3,
}


def test_ext_euclid_certifies_plan_example():
    assert_certifies([_EUCLID_OK], **_S84)


def test_ext_euclid_refutes_wrong_inverse():
    assert_refutes([{**_EUCLID_OK, "inverse": 14}], **_S84)


def test_ext_euclid_refutes_broken_bezout():
    assert_refutes([{**_EUCLID_OK, "bezout_s": -10}], **_S84)


# --- C3 assembly round-trip (PLAN §2/83.8 three-leaf pattern) ------------------------------


def test_stage83_multi_leaf_assembly_reaches_c3():
    import base64
    import json

    from olympiad_data.certification import CertificationLevel, build_certification_report
    from olympiad_data.core.types import Domain
    from olympiad_data.generators.base import Problem, ReasoningStep

    answer = "max_var=3/2"
    surface = "support={(1,1),(-1,-1),(1,-1),(-1,1)}, probs={3/8,3/8,1/8,1/8}"

    def payload(leaf: str, checks: list[dict]) -> str:
        data = {
            "check_id": "verified_synthesis2_exact",
            "family": "verified_synth_83_8",
            "substage": "83.8",
            "answer": answer,
            "certifies_leaf": leaf,
            "surface": surface,
            "checks": checks,
        }
        raw = json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")
        return "b64:" + base64.urlsafe_b64encode(raw).decode("ascii")

    sigma = [[[1, 1], [1, 2]], [[1, 2], [1, 1]]]
    leaf_checks = {
        "L_prob": [_COV_OK],
        "L_la": [_EIG_OK, {"op": "handoff_eq", "source": sigma, "target": sigma}],
        "L_opt": [
            {"op": "rayleigh_max", "eigs": [[3, 2], [1, 2]], "max": [3, 2]},
            {"op": "handoff_eq", "source": [[3, 2], [1, 2]], "target": [[3, 2], [1, 2]]},
        ],
    }
    steps = (
        f"given: family=verified_synth_83_8; {surface}",
        "goal: certify moments->eigen->Rayleigh synthesis",
        "signals: exact finite data are exposed for independent recomputation",
        "case: verified_synth_83_8/standard",
        "legal_transform: verified_goal finite_leaf declared",
        "claim: P0 structured finite data are declared",
        "prove_leaf: L_prob verified_goal family=verified_synth_83_8",
        "prove_leaf: L_la verified_goal family=verified_synth_83_8",
        "prove_leaf: L_opt verified_goal family=verified_synth_83_8",
        f"check: verified_goal data={payload('L_prob', leaf_checks['L_prob'])}",
        f"check: verified_goal data={payload('L_la', leaf_checks['L_la'])}",
        f"check: verified_goal data={payload('L_opt', leaf_checks['L_opt'])}",
        "verified_by: L_prob <- verified_synthesis2_exact",
        "verified_by: L_la <- verified_synthesis2_exact",
        "verified_by: L_opt <- verified_synthesis2_exact",
        "lemma: L_prob exact verified leaf is recomputable",
        "lemma: L_la exact verified leaf is recomputable",
        "lemma: L_opt exact verified leaf is recomputable",
        "depends_on: L_prob <- {P0}",
        "depends_on: L_la <- {L_prob}",
        "depends_on: L_opt <- {L_la}",
        "assemble: target <- {L_prob,L_la,L_opt}",
        "check: deps={L_prob,L_la,L_opt}; branches_exhaustive=single",
        f"answer: {answer}",
    )
    problem = Problem(
        question_template="fixture",
        steps=tuple(ReasoningStep(content=step) for step in steps),
        answer=answer,
        stage="83.8",
        domain=Domain.COMPETITION,
        problem_type="verified_synth_83_8_proof_assembly",
        difficulty=1.0,
    )
    report = build_certification_report(problem, required_level="C3", use_z3=False)
    assert report.accepted, [
        (check.id, check.status.value, check.message) for check in report.checks
    ]
    assert report.achieved_level is CertificationLevel.C3_PROOF_ASSEMBLY
