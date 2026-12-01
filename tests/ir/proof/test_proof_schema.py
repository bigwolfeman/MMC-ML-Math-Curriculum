"""Tests for the proof IR node schema.

Same discipline as ``tests/ir/test_typed_ir.py``: every constructor gets a
crafted BAD input it must reject and a good one it must pass. A schema that
cannot fail is theater.

The schema's job is SYNTAX only — semantic certification (does the rule exist,
does the obligation discharge, is a premise load-bearing) belongs to
``validators.py``. These tests hold that line: they check that malformed shapes
die at construction, not that proofs are correct.
"""

from __future__ import annotations

from fractions import Fraction

import pytest

from olympiad_data.ir.proof.prop import (
    FiniteSet,
    IntRange,
    Residues,
    parse_prop,
    render_prop,
)
from olympiad_data.ir.proof.schema import (
    Case,
    CaseSplit,
    Hypothesis,
    Induction,
    InductionKind,
    ProofRecord,
    ProofSchemaError,
    Step,
    node_name,
    node_prop,
)
from olympiad_data.ir.schema import Provenance, ProvenanceKind, Relation

QUESTION = "Prove that n^3 mod 9 lies in {0,1,8} for every integer n."


def _span(text: str = QUESTION) -> Provenance:
    return Provenance(ProvenanceKind.QUESTION_SPAN, 0, len(text), text)


def _residue_cases() -> tuple[Case, ...]:
    return tuple(
        Case(guard=f"r = {i}", conclusion=f"{i} ^ 3 % 9 = {pow(i, 3) % 9}")
        for i in range(9)
    )


def _cover_split(name: str = "cover") -> CaseSplit:
    return CaseSplit(
        name=name,
        prop="∀r∈ℤ/9: r ^ 3 % 9 ∈ {0, 1, 8}",
        var="r",
        domain=Residues(9),
        cases=_residue_cases(),
    )


def _record(**overrides) -> ProofRecord:
    base = dict(
        problem_id="stage_24_6_demo",
        natural_question=QUESTION,
        hypotheses=(Hypothesis("n", "n ∈ ℤ/9", _span()),),
        body=(_cover_split(),),
        goal="cover",
        answer="n^3 mod 9 in {0,1,8}",
    )
    base.update(overrides)
    return ProofRecord(**base)


# --------------------------------------------------------------------------
# Propositions are parsed at CONSTRUCTION
# --------------------------------------------------------------------------


def test_text_propositions_are_parsed_not_stored_as_strings() -> None:
    hypothesis = Hypothesis("n", "n >= 0")
    assert render_prop(hypothesis.prop) == "n ≥ 0"


@pytest.mark.parametrize(
    "bad", ["", "n", "n = ", "∀k∈ℤ: k > 0", "(a = 1"]
)
def test_malformed_proposition_fails_at_construction(bad: str) -> None:
    """A bad proposition must not survive to discharge time."""

    with pytest.raises(ProofSchemaError):
        Hypothesis("h", bad)
    with pytest.raises(ProofSchemaError):
        Step("s", bad, rule="assume")


def test_none_proposition_is_rejected() -> None:
    with pytest.raises(ProofSchemaError):
        Hypothesis("h", None)


# --------------------------------------------------------------------------
# Hypothesis / Step
# --------------------------------------------------------------------------


@pytest.mark.parametrize("bad", ["N", "9n", "", "n-1", "n n"])
def test_invalid_names_are_rejected(bad: str) -> None:
    with pytest.raises(ProofSchemaError):
        Hypothesis(bad, "n ≥ 0")
    with pytest.raises(ProofSchemaError):
        Step(bad, "n ≥ 0", rule="assume")


def test_step_requires_a_rule_id() -> None:
    for bad in ("", "   ", None, 7):
        with pytest.raises(ProofSchemaError):
            Step("s", "n ≥ 0", rule=bad)


def test_step_rejects_a_duplicated_premise() -> None:
    with pytest.raises(ProofSchemaError):
        Step("s", "n ≥ 0", rule="modus_ponens", premises=("a", "a"))


def test_step_rejects_self_citation() -> None:
    """A step that cites itself is a cycle dressed as a justification."""

    with pytest.raises(ProofSchemaError):
        Step("s", "n ≥ 0", rule="modus_ponens", premises=("s",))


def test_step_premise_names_are_validated() -> None:
    with pytest.raises(ProofSchemaError):
        Step("s", "n ≥ 0", rule="modus_ponens", premises=("Bad",))


def test_step_args_are_copied_not_aliased() -> None:
    args = {"modulus": 9}
    step = Step("s", "n ≥ 0", rule="residue", args=args)
    args["modulus"] = 4
    assert step.args["modulus"] == 9


# --------------------------------------------------------------------------
# CaseSplit
# --------------------------------------------------------------------------


def test_case_split_builds() -> None:
    split = _cover_split()
    assert len(split.cases) == 9
    assert node_name(split) == "cover"
    assert render_prop(node_prop(split)) == "∀r∈ℤ/9: r ^ 3 % 9 ∈ {0, 1, 8}"


def test_case_split_needs_at_least_two_cases() -> None:
    """A one-branch 'split' is a step wearing a costume."""

    with pytest.raises(ProofSchemaError):
        CaseSplit(
            name="cover",
            prop="∀r∈ℤ/2: r ≥ 0",
            var="r",
            domain=Residues(2),
            cases=(Case(guard="r = 0", conclusion="0 ≥ 0"),),
        )


def test_case_guard_may_only_constrain_the_split_variable() -> None:
    """A guard reading an outside name is not a partition of the domain."""

    with pytest.raises(ProofSchemaError) as excinfo:
        CaseSplit(
            name="cover",
            prop="∀r∈ℤ/2: r ≥ 0",
            var="r",
            domain=Residues(2),
            cases=(
                Case(guard="r = 0", conclusion="0 ≥ 0"),
                Case(guard="q = 1", conclusion="1 ≥ 0"),
            ),
        )
    assert "may only constrain" in str(excinfo.value)


def test_case_split_variable_name_is_validated() -> None:
    with pytest.raises(ProofSchemaError):
        CaseSplit(
            name="cover",
            prop="∀r∈ℤ/2: r ≥ 0",
            var="R",
            domain=Residues(2),
            cases=_residue_cases()[:2],
        )


def test_case_support_names_are_validated() -> None:
    with pytest.raises(ProofSchemaError):
        Case(guard="r = 0", conclusion="0 ≥ 0", support=("Bad",))


@pytest.mark.parametrize(
    "domain", [Residues(9), IntRange(0, 8), FiniteSet((Fraction(0), Fraction(1)))]
)
def test_case_split_accepts_every_bounded_domain(domain) -> None:
    split = CaseSplit(
        name="cover",
        prop="∀r∈ℤ/2: r ≥ 0",
        var="r",
        domain=domain,
        cases=(
            Case(guard="r = 0", conclusion="0 ≥ 0"),
            Case(guard="r = 1", conclusion="1 ≥ 0"),
        ),
    )
    assert split.domain is domain


# --------------------------------------------------------------------------
# Induction
# --------------------------------------------------------------------------


def _induction(**overrides) -> Induction:
    base = dict(
        name="ind",
        prop="∀k∈[0..5]: k ≥ 0",
        var="k",
        base=0,
        kind=InductionKind.WEAK,
        base_step="b",
        induction_step="s",
    )
    base.update(overrides)
    return Induction(**base)


def test_induction_builds() -> None:
    assert _induction().kind == "weak"
    assert _induction(kind=InductionKind.STRONG).kind == "strong"


def test_induction_rejects_an_unknown_kind() -> None:
    with pytest.raises(ProofSchemaError):
        _induction(kind="transfinite")


def test_induction_rejects_a_non_integer_base() -> None:
    for bad in (0.5, "0", True, None):
        with pytest.raises(ProofSchemaError):
            _induction(base=bad)


def test_induction_base_and_step_must_be_distinct_obligations() -> None:
    """One node cannot discharge both halves — that is a hand-wave."""

    with pytest.raises(ProofSchemaError) as excinfo:
        _induction(base_step="same", induction_step="same")
    assert "one obligation, not two" in str(excinfo.value)


# --------------------------------------------------------------------------
# ProofRecord
# --------------------------------------------------------------------------


def test_record_builds_and_reports_structure() -> None:
    record = _record()
    assert record.hypothesis_names() == ("n",)
    assert record.body_names() == ("cover",)
    assert record.goal == "cover"


def test_record_rejects_an_empty_body() -> None:
    with pytest.raises(ProofSchemaError) as excinfo:
        _record(body=())
    assert "proves nothing" in str(excinfo.value)


def test_record_rejects_a_goal_that_is_not_a_node() -> None:
    with pytest.raises(ProofSchemaError):
        _record(goal="nowhere")


def test_record_rejects_duplicate_names_across_hypotheses_and_body() -> None:
    with pytest.raises(ProofSchemaError):
        _record(
            hypotheses=(Hypothesis("cover", "n ≥ 0", _span()),),
            body=(_cover_split(),),
        )


def test_record_rejects_a_non_node_in_the_body() -> None:
    with pytest.raises(ProofSchemaError):
        _record(body=("given: n ∈ ℤ",))


def test_record_rejects_an_empty_problem_id() -> None:
    with pytest.raises(ProofSchemaError):
        _record(problem_id="")


def test_relations_are_imported_unchanged_and_nameable() -> None:
    """Design decision D1 — arithmetic inside a proof is the EXISTING node."""

    relation = Relation(target="cube", expression="n ^ 3")
    record = _record(
        body=(relation, _cover_split()),
        goal="cover",
    )
    assert record.body_names() == ("cube", "cover")
    assert node_name(relation) == "cube"
    assert node_prop(relation) is None


def test_dependencies_of_a_relation_are_its_free_variables() -> None:
    record = _record(
        body=(Relation(target="cube", expression="n ^ 3"), _cover_split()),
        goal="cover",
    )
    assert record.dependencies("cube") == ("n",)


def test_dependencies_of_a_step_are_its_premises() -> None:
    step = Step("concl", "n ≥ 0", rule="modus_ponens", premises=("n", "cover"))
    record = _record(body=(_cover_split(), step), goal="concl")
    assert record.dependencies("concl") == ("n", "cover")


def test_dependencies_of_a_case_split_are_its_case_supports_deduped() -> None:
    split = CaseSplit(
        name="cover",
        prop="∀r∈ℤ/2: r ≥ 0",
        var="r",
        domain=Residues(2),
        cases=(
            Case(guard="r = 0", conclusion="0 ≥ 0", support=("a", "b")),
            Case(guard="r = 1", conclusion="1 ≥ 0", support=("b", "c")),
        ),
    )
    record = _record(body=(split,), goal="cover")
    assert record.dependencies("cover") == ("a", "b", "c")


def test_hypotheses_have_no_dependencies() -> None:
    assert _record().dependencies("n") == ()


def test_node_lookup_raises_for_an_unknown_name() -> None:
    with pytest.raises(ProofSchemaError):
        _record().node("nowhere")


# --------------------------------------------------------------------------
# semantic_signature — the round-trip equality domain
# --------------------------------------------------------------------------


def test_signature_ignores_provenance_and_args() -> None:
    """Source-side metadata the rendered trace omits must not affect equality."""

    plain = _record(hypotheses=(Hypothesis("n", "n ∈ ℤ/9"),))
    grounded = _record(hypotheses=(Hypothesis("n", "n ∈ ℤ/9", _span()),))
    assert plain.semantic_signature() == grounded.semantic_signature()


def test_signature_separates_records_that_differ_in_content() -> None:
    a = _record()
    b = _record(answer="something else")
    assert a.semantic_signature() != b.semantic_signature()


def test_signature_separates_records_that_differ_only_in_rule() -> None:
    """Two steps with the same claim and different justifications are not the
    same proof."""

    first = _record(
        body=(_cover_split(), Step("c", "n ≥ 0", rule="modus_ponens", premises=("n",))),
        goal="c",
    )
    second = _record(
        body=(_cover_split(), Step("c", "n ≥ 0", rule="residue_check", premises=("n",))),
        goal="c",
    )
    assert first.semantic_signature() != second.semantic_signature()


# --------------------------------------------------------------------------
# without_premise — the mechanism behind premise_relevance
# --------------------------------------------------------------------------


def test_without_premise_drops_exactly_one_edge() -> None:
    step = Step("concl", "n ≥ 0", rule="modus_ponens", premises=("n", "cover"))
    record = _record(body=(_cover_split(), step), goal="concl")
    stripped = record.without_premise("concl", "n")
    assert stripped.node("concl").premises == ("cover",)
    # The original is untouched — records are frozen.
    assert record.node("concl").premises == ("n", "cover")


def test_without_premise_rejects_a_premise_the_step_does_not_cite() -> None:
    step = Step("concl", "n ≥ 0", rule="modus_ponens", premises=("cover",))
    record = _record(body=(_cover_split(), step), goal="concl")
    with pytest.raises(ProofSchemaError):
        record.without_premise("concl", "n")


def test_without_premise_rejects_a_node_that_is_not_a_step() -> None:
    with pytest.raises(ProofSchemaError):
        _record().without_premise("cover", "n")
