"""Tests for the typed semantic IR (schema/executor/validators/split keys).

Every validator is exercised with BOTH a good record it must pass and a
crafted bad record it must reject — a validator that cannot fail is theater.
"""

from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

import pytest

from olympiad_data.ir import (
    Fact,
    IRRecord,
    IRSchemaError,
    OraclePrefixLevel,
    Provenance,
    ProvenanceKind,
    Relation,
    RelationLiteral,
    assign_split,
    base_problem_key,
    canonicalize_expression,
    certify_ir,
    dag_shape_key,
    derive_proof_steps,
    execute_record,
    format_number,
    paraphrase_family_key,
    parse_number,
    parse_trace,
    render_prefix,
    render_trace,
    validate_defined_before_use,
    validate_execution,
    validate_grounding,
    validate_literal_grounding,
    validate_no_dead_steps,
    validate_no_derived_as_given,
    validate_perturbation,
    validate_round_trip,
)

# --------------------------------------------------------------------------
# Fixture records (increasing DAG depth), all grounded with real spans
# --------------------------------------------------------------------------


def span(question: str, text: str) -> Provenance:
    start = question.index(text)
    return Provenance(
        kind=ProvenanceKind.QUESTION_SPAN,
        start=start,
        end=start + len(text),
        text=text,
    )


def literal(question: str, value: Fraction | int) -> RelationLiteral:
    from olympiad_data.ir.provenance import infer_literal_provenance

    exact = Fraction(value)
    provenance = infer_literal_provenance(exact, question)
    assert provenance is not None, (question, exact)
    return RelationLiteral(exact, provenance)


def record_depth1() -> IRRecord:
    question = "Ben has 12 apples and 7 oranges. How many fruits does Ben have?"
    record = IRRecord(
        problem_id="test_fruits",
        natural_question=question,
        facts=(
            Fact("apples", 12, unit="apples", entity="ben",
                 attribute="apples", provenance=span(question, "12 apples")),
            Fact("oranges", 7, unit="oranges", entity="ben",
                 attribute="oranges", provenance=span(question, "7 oranges")),
        ),
        relations=(Relation("total_fruits", "apples + oranges"),),
        query="total_fruits",
        answer="19",
    )
    return replace(record, proof_steps=derive_proof_steps(record))


def record_depth2() -> IRRecord:
    question = (
        "Natalia sold clips to 48 of her friends in April, and then she "
        "sold half as many clips in May. How many clips did Natalia sell "
        "altogether in April and May?"
    )
    record = IRRecord(
        problem_id="test_clips",
        natural_question=question,
        facts=(
            Fact("april_clips", 48, unit="clips", entity="natalia",
                 attribute="april sales", provenance=span(question, "48")),
        ),
        relations=(
            Relation(
                "may_clips",
                "april_clips ÷ 2",
                (literal(question, 2),),
            ),
            Relation("total_clips", "april_clips + may_clips"),
        ),
        query="total_clips",
        answer="72",
    )
    return replace(record, proof_steps=derive_proof_steps(record))


def record_depth3() -> IRRecord:
    question = (
        "A worker earns 15 dollars per hour and works 8 hours a day for "
        "5 days. After spending 250 dollars, how much money remains?"
    )
    record = IRRecord(
        problem_id="test_wages",
        natural_question=question,
        facts=(
            Fact("rate", 15, unit="dollars", provenance=span(question, "15")),
            Fact("hours", 8, unit="hours", provenance=span(question, "8")),
            Fact("days", 5, unit="days", provenance=span(question, "5")),
            Fact("spending", 250, unit="dollars",
                 provenance=span(question, "250")),
        ),
        relations=(
            Relation("daily_pay", "rate × hours"),
            Relation("total_pay", "daily_pay × days"),
            Relation("remaining", "total_pay − spending"),
        ),
        query="remaining",
        answer="350",
    )
    return replace(record, proof_steps=derive_proof_steps(record))


def record_world_constant() -> IRRecord:
    question = "How many minutes are there in 3 hours?"
    record = IRRecord(
        problem_id="test_minutes",
        natural_question=question,
        facts=(
            Fact("hours", 3, unit="hours", provenance=span(question, "3")),
            Fact(
                "minutes_per_hour",
                60,
                unit="minutes",
                provenance=Provenance(
                    kind=ProvenanceKind.WORLD_CONSTANT,
                    note="minutes per hour",
                ),
            ),
        ),
        relations=(Relation("total_minutes", "hours × minutes_per_hour"),),
        query="total_minutes",
        answer="180",
    )
    return replace(record, proof_steps=derive_proof_steps(record))


ALL_GOOD = (record_depth1, record_depth2, record_depth3, record_world_constant)


# --------------------------------------------------------------------------
# Values / expressions
# --------------------------------------------------------------------------


class TestValuesAndExpressions:
    def test_number_canon(self):
        assert format_number(Fraction(72)) == "72"
        assert format_number(Fraction(-5)) == "−5"
        assert format_number(Fraction(5, 2)) == "2.5"
        assert format_number(Fraction(1, 8)) == "0.125"
        assert format_number(Fraction(2, 3)) == "2/3"
        assert parse_number("1,234") == 1234
        assert parse_number("−5") == -5
        assert parse_number("2.5") == Fraction(5, 2)
        assert parse_number("3/4") == Fraction(3, 4)
        # parse(format(x)) == x for awkward values
        for value in (Fraction(-7, 12), Fraction(101, 40), Fraction(0)):
            assert parse_number(format_number(value)) == value

    def test_expression_canonicalization(self):
        assert canonicalize_expression("a*b + c/d") == "a × b + c ÷ d"
        assert canonicalize_expression("(a+b)*c") == "(a + b) × c"
        assert canonicalize_expression("a - (b - c)") == "a − (b − c)"
        assert canonicalize_expression("a - b - c") == "a − b − c"
        assert canonicalize_expression("gcd(12,8)") == "gcd(12, 8)"
        # canonical form is a fixed point
        for text in ("a*b+c/d", "(a+b)*c", "2^3^2", "-(a+b)"):
            once = canonicalize_expression(text)
            assert canonicalize_expression(once) == once

    def test_expression_rejects_garbage(self):
        from olympiad_data.ir import IRSyntaxError

        for bad in ("a +", "import os", "__x__", "foo(1)", "a @ b", ""):
            with pytest.raises(IRSyntaxError):
                canonicalize_expression(bad)

    def test_schema_rejects_floats_and_bad_names(self):
        with pytest.raises(IRSchemaError):
            Fact("x", 0.5)  # type: ignore[arg-type]
        with pytest.raises(IRSchemaError):
            Fact("BadName", 1)
        with pytest.raises(IRSchemaError):
            Relation("t", "a +")


# --------------------------------------------------------------------------
# Executor
# --------------------------------------------------------------------------


class TestExecutor:
    def test_depth1(self):
        result = execute_record(record_depth1())
        assert result.ok
        assert result.answer_value == 19
        assert [s.numeric_line for s in result.steps] == ["12 + 7 = 19"]

    def test_depth2(self):
        result = execute_record(record_depth2())
        assert result.ok
        assert result.answer_value == 72
        assert [s.numeric_line for s in result.steps] == [
            "48 ÷ 2 = 24",
            "48 + 24 = 72",
        ]
        assert result.env["may_clips"] == 24

    def test_depth3(self):
        result = execute_record(record_depth3())
        assert result.ok
        assert result.answer_value == 350
        assert [s.numeric_line for s in result.steps] == [
            "15 × 8 = 120",
            "120 × 5 = 600",
            "600 − 250 = 350",
        ]

    def test_exact_fractions_not_floats(self):
        question = "Split 1 pizza among 3 kids, then triple each share."
        record = IRRecord(
            problem_id="test_exact",
            natural_question=question,
            facts=(
                Fact("pizzas", 1, provenance=span(question, "1")),
                Fact("kids", 3, provenance=span(question, "3")),
            ),
            relations=(
                Relation("share", "pizzas ÷ kids"),
                Relation("tripled", "share × 3"),
            ),
            query="tripled",
            answer="1",
        )
        result = execute_record(record)
        assert result.ok
        assert result.env["share"] == Fraction(1, 3)  # not 0.333...
        assert result.answer_value == 1  # exactly, no float error

    def test_division_by_zero_fails_closed(self):
        question = "There are 0 boxes for 5 balls."
        record = IRRecord(
            problem_id="test_divzero",
            natural_question=question,
            facts=(
                Fact("balls", 5, provenance=span(question, "5")),
                Fact("boxes", 0, provenance=span(question, "0")),
            ),
            relations=(Relation("per_box", "balls ÷ boxes"),),
            query="per_box",
            answer="1",
        )
        result = execute_record(record)
        assert not result.ok
        assert "division by zero" in result.error


# --------------------------------------------------------------------------
# Render / parse / oracle-prefix ladder
# --------------------------------------------------------------------------


class TestRender:
    def test_plan_md_contract_shape(self):
        # The exact renderer contract from PLAN.md (UTF-8 op glyphs).
        assert render_trace(record_depth2()) == (
            "given: april_clips = 48 clips\n"
            "derive: may_clips := april_clips ÷ 2\n"
            "derive: total_clips := april_clips + may_clips\n"
            "goal: total_clips\n"
            "48 ÷ 2 = 24\n"
            "48 + 24 = 72\n"
            "answer: 72"
        )

    def test_oracle_prefix_ladder_is_nested(self):
        record = record_depth3()
        prefixes = [
            render_prefix(record, level)
            for level in (
                OraclePrefixLevel.QUESTION_ONLY,
                OraclePrefixLevel.FACTS,
                OraclePrefixLevel.FACTS_RELATIONS,
                OraclePrefixLevel.FIRST_STEP,
                OraclePrefixLevel.FULL,
            )
        ]
        assert prefixes[0] == ""
        for shorter, longer in zip(prefixes, prefixes[1:]):
            assert longer.startswith(shorter)
            assert len(longer) > len(shorter)
        assert prefixes[1].count("given:") == 4
        assert prefixes[2].endswith("goal: remaining")
        assert prefixes[3].endswith("15 × 8 = 120")
        assert prefixes[4] == render_trace(record)

    def test_parse_accepts_ascii_aliases(self):
        parsed = parse_trace(
            "given: a = 10\n"
            "derive: b := a / 2\n"
            "goal: b\n"
            "10 / 2 = 5\n"
            "answer: 5"
        )
        assert parsed.relations[0].expression == "a ÷ 2"
        assert parsed.proof_steps == ("10 ÷ 2 = 5",)

    def test_parse_rejects_junk_and_disorder(self):
        from olympiad_data.ir import IRParseError

        with pytest.raises(IRParseError):
            parse_trace("given: a = 5\nblah blah prose\nanswer: 5")
        with pytest.raises(IRParseError):  # given after derive: out of order
            parse_trace(
                "derive: b := a ÷ 2\ngiven: a = 10\ngoal: b\nanswer: 5"
            )
        with pytest.raises(IRParseError):  # no answer
            parse_trace("given: a = 5\ngoal: a")


# --------------------------------------------------------------------------
# Validators: each must PASS a good record and REJECT a crafted bad one
# --------------------------------------------------------------------------


class TestValidateExecution:
    def test_good(self):
        for build in ALL_GOOD:
            assert validate_execution(build()).passed

    def test_rejects_wrong_answer(self):
        bad = replace(record_depth2(), answer="73")
        check = validate_execution(bad)
        assert not check.passed
        assert "73" in check.reason and "72" in check.reason

    def test_rejects_execution_failure(self):
        bad = replace(
            record_depth2(),
            relations=(
                Relation("may_clips", "april_clips ÷ 2"),
                Relation("total_clips", "april_clips ÷ (may_clips − 24)"),
            ),
        )
        check = validate_execution(bad)
        assert not check.passed
        assert "division by zero" in check.reason


class TestValidateDefinedBeforeUse:
    def test_good(self):
        for build in ALL_GOOD:
            assert validate_defined_before_use(build()).passed

    def test_rejects_use_before_definition(self):
        bad = replace(
            record_depth2(),
            relations=(
                Relation("total_clips", "april_clips + may_clips"),
                Relation("may_clips", "april_clips ÷ 2"),
            ),
        )
        check = validate_defined_before_use(bad)
        assert not check.passed
        assert "may_clips" in check.reason and "before" in check.reason

    def test_rejects_query_that_is_not_a_target(self):
        bad = replace(record_depth2(), query="april_clips")
        check = validate_defined_before_use(bad)
        assert not check.passed
        assert "not a relation target" in check.reason

    def test_rejects_target_shadowing_fact(self):
        bad = replace(
            record_depth2(),
            relations=(
                Relation("april_clips", "april_clips ÷ 2"),
                Relation("total_clips", "april_clips + april_clips"),
            ),
        )
        assert not validate_defined_before_use(bad).passed


class TestValidateGrounding:
    def test_good_including_world_constant(self):
        for build in ALL_GOOD:
            assert validate_grounding(build()).passed

    def test_rejects_missing_provenance(self):
        record = record_depth2()
        bad = replace(
            record,
            facts=(replace(record.facts[0], provenance=None),),
        )
        check = validate_grounding(bad)
        assert not check.passed
        assert "no provenance" in check.reason

    def test_rejects_span_not_matching_question(self):
        record = record_depth2()
        lying_span = Provenance(
            kind=ProvenanceKind.QUESTION_SPAN, start=0, end=2, text="48"
        )  # question[0:2] == "Na", not "48"
        bad = replace(
            record, facts=(replace(record.facts[0], provenance=lying_span),)
        )
        check = validate_grounding(bad)
        assert not check.passed
        assert "does not match" in check.reason

    def test_rejects_span_without_the_value(self):
        question = "Natalia sold clips to 48 of her friends in April."
        wrong_number = span(question, "Natalia sold")
        bad = IRRecord(
            problem_id="test_bad_span",
            natural_question=question,
            facts=(Fact("april_clips", 48, provenance=wrong_number),),
            relations=(Relation("doubled", "april_clips × 2"),),
            query="doubled",
            answer="96",
        )
        check = validate_grounding(bad)
        assert not check.passed
        assert "no number equal" in check.reason


class TestValidateLiteralGrounding:
    def test_good_lexical_literal(self):
        assert validate_literal_grounding(record_depth2()).passed

    def test_rejects_unbound_hidden_intermediate(self):
        question = "A player scored 175 points over several games."
        record = IRRecord(
            problem_id="hidden-intermediate",
            natural_question=question,
            facts=(Fact("points", 175, provenance=span(question, "175")),),
            relations=(Relation("answer", "60 + 50"),),
            query="answer",
            answer="110",
        )
        record = replace(record, proof_steps=derive_proof_steps(record))
        check = validate_literal_grounding(record)
        assert not check.passed
        assert "2 numeric literal(s) but 0 provenance" in check.reason

    def test_rejects_forged_lexical_value(self):
        question = "Ava has half as many cards as Ben."
        half = question.index("half")
        forged = RelationLiteral(
            3,
            Provenance(
                ProvenanceKind.LEXICAL_CONSTANT,
                half,
                half + 4,
                "half",
                "lexical:half",
            ),
        )
        record = IRRecord(
            problem_id="forged-literal",
            natural_question=question,
            facts=(),
            relations=(Relation("answer", "3", (forged,)),),
            query="answer",
            answer="3",
        )
        record = replace(record, proof_steps=derive_proof_steps(record))
        check = validate_literal_grounding(record)
        assert not check.passed
        assert "cannot ground 3" in check.reason


class TestValidateNoDerivedAsGiven:
    def test_good(self):
        for build in ALL_GOOD:
            assert validate_no_derived_as_given(build()).passed

    def test_rejects_ungrounded_fact_equal_to_intermediate(self):
        # The react_bridge failure mode with the derivation still present:
        # 24 is computed by the DAG AND injected as an ungrounded given.
        question = (
            "Natalia sold clips to 48 of her friends in April, and then "
            "she sold half as many clips in May. How many clips in total?"
        )
        bad = IRRecord(
            problem_id="test_mislabel",
            natural_question=question,
            facts=(
                Fact("april_clips", 48, provenance=span(question, "48")),
                Fact("may_clips_given", 24, provenance=None),  # derived!
            ),
            relations=(
                Relation("may_clips", "april_clips ÷ 2"),
                Relation("total_clips", "april_clips + may_clips_given"),
            ),
            query="total_clips",
            answer="72",
        )
        check = validate_no_derived_as_given(bad)
        assert not check.passed
        assert "mislabeled" in check.reason

    def test_rejects_fact_shadowing_target(self):
        question = "Some question with 48 in it."
        bad = IRRecord(
            problem_id="test_shadow",
            natural_question=question,
            facts=(
                Fact("april_clips", 48, provenance=span(question, "48")),
                Fact("may_clips", 24, provenance=None),
            ),
            relations=(
                Relation("total", "april_clips + may_clips"),
            ),
            query="total",
            answer="72",
        )
        # Rebuild with a colliding relation target name is impossible via
        # execution (executor fail-closes), but the structural mislabel
        # check must flag name collisions directly:
        collided = replace(
            bad,
            relations=(
                Relation("may_clips", "april_clips ÷ 2"),
                Relation("total", "april_clips + may_clips"),
            ),
        )
        check = validate_no_derived_as_given(collided)
        assert not check.passed
        assert "shares its name" in check.reason


class TestValidateNoDeadSteps:
    def test_good(self):
        for build in ALL_GOOD:
            assert validate_no_dead_steps(build()).passed

    def test_rejects_dead_relation(self):
        record = record_depth2()
        bad = replace(
            record,
            relations=record.relations
            + (Relation("unused_double", "april_clips × 2"),),
        )
        bad = replace(bad, proof_steps=derive_proof_steps(bad))
        check = validate_no_dead_steps(bad)
        assert not check.passed
        assert "unused_double" in check.reason

    def test_rejects_dead_fact(self):
        record = record_depth1()
        question = record.natural_question
        bad = replace(
            record,
            facts=record.facts
            + (Fact("ben_count", 1, provenance=None),),
        )
        check = validate_no_dead_steps(bad)
        assert not check.passed
        assert "ben_count" in check.reason

    def test_rejects_proof_steps_not_matching_dag(self):
        record = record_depth2()
        bad = replace(record, proof_steps=record.proof_steps[:-1])
        check = validate_no_dead_steps(bad)
        assert not check.passed
        assert "proof_steps" in check.reason


class TestValidatePerturbation:
    def test_good(self):
        for build in ALL_GOOD:
            assert validate_perturbation(build()).passed

    def test_rejects_constant_structure(self):
        # Executes fine, answer correct, but the query never depends on the
        # input: multiply-by-zero swallows the fact.
        question = "A machine takes 48 items and always outputs 0."
        bad = IRRecord(
            problem_id="test_constant",
            natural_question=question,
            facts=(Fact("items", 48, provenance=span(question, "48")),),
            relations=(Relation("output", "items × 0"),),
            query="output",
            answer="0",
        )
        bad = replace(bad, proof_steps=derive_proof_steps(bad))
        # sanity: every other check is fooled — perturbation is the catcher
        assert validate_execution(bad).passed
        assert validate_no_dead_steps(bad).passed
        check = validate_perturbation(bad)
        assert not check.passed
        assert "never changes the answer" in check.reason


class TestValidateRoundTrip:
    def test_good(self):
        for build in ALL_GOOD:
            assert validate_round_trip(build()).passed

    def test_rejects_non_canonical_proof_steps(self):
        record = record_depth2()
        bad = replace(
            record, proof_steps=("48 / 2 = 24", "48 + 24 = 72")
        )  # ASCII op: parse canonicalizes, so the round trip cannot match
        check = validate_round_trip(bad)
        assert not check.passed

    def test_render_parse_render_stable(self):
        for build in ALL_GOOD:
            record = build()
            once = render_trace(record)
            twice = render_trace(parse_trace(once))
            assert once == twice
            thrice = render_trace(parse_trace(twice))
            assert twice == thrice

    def test_parse_recovers_semantic_signature(self):
        for build in ALL_GOOD:
            record = build()
            recovered = parse_trace(render_trace(record))
            assert (
                recovered.semantic_signature() == record.semantic_signature()
            )


class TestFractionLiteralsInComputeLines:
    """Regression: a Fraction-valued fact substituted into a compute line
    must render as explicit division (2 ÷ 3). A literal '2/3' re-parses as
    division and re-canonicalizes differently, breaking the round trip
    (found by adversarial spot-check, 2026-07-10)."""

    def _record(self) -> IRRecord:
        question = "A tank holds 2/3 of its 90 liter capacity. How much is in it?"
        record = IRRecord(
            problem_id="test_fraction_literal",
            natural_question=question,
            facts=(
                Fact("fill_ratio", Fraction(2, 3),
                     provenance=span(question, "2/3")),
                Fact("capacity", 90, unit="liters",
                     provenance=span(question, "90")),
            ),
            relations=(Relation("held", "fill_ratio × capacity"),),
            query="held",
            answer="60",
        )
        return replace(record, proof_steps=derive_proof_steps(record))

    def test_compute_line_uses_explicit_division(self):
        record = self._record()
        assert record.proof_steps == ("2 ÷ 3 × 90 = 60",)

    def test_full_battery_accepts(self):
        report = certify_ir(self._record())
        assert report.accepted, report.failed_checks()


class TestAwkwardValuesFullBattery:
    """Negative facts, fraction facts, gcd calls, powers — full battery."""

    def test_certifies(self):
        question = (
            "A tank holds 2/3 of 90 liters; it drains until -5 remain "
            "from gcd(12, 8) groups, then square the held amount."
        )
        record = IRRecord(
            problem_id="test_awkward",
            natural_question=question,
            facts=(
                Fact("frac", Fraction(2, 3), provenance=span(question, "2/3")),
                Fact("cap", 90, unit="liters", provenance=span(question, "90")),
                Fact("neg", Fraction(-5), provenance=span(question, "-5")),
            ),
            relations=(
                Relation("held", "frac × cap"),
                Relation(
                    "g",
                    "gcd(12, 8) + neg",
                    (literal(question, 12), literal(question, 8)),
                ),
                Relation(
                    "out",
                    "held ^ 2 ÷ g − neg",
                    (literal(question, 2),),
                ),
            ),
            query="out",
            answer="−3595",
        )
        record = replace(record, proof_steps=derive_proof_steps(record))
        report = certify_ir(record)
        assert report.accepted, report.failed_checks()
        result = execute_record(record)
        assert result.answer_value == -3595


class TestCertifyBattery:
    def test_all_good_records_fully_accepted(self):
        for build in ALL_GOOD:
            report = certify_ir(build())
            assert report.accepted, report.failed_checks()
            assert len(report.checks) == 8
            report.raise_for_rejection()  # must not raise

    def test_report_rejects_and_raises(self):
        report = certify_ir(replace(record_depth2(), answer="73"))
        assert not report.accepted
        with pytest.raises(ValueError, match="failed certification"):
            report.raise_for_rejection()


# --------------------------------------------------------------------------
# Seeded fuzz: random DAGs must certify; mutations must be rejected
# --------------------------------------------------------------------------


def _random_record(rng, index: int) -> IRRecord:
    """A random certified-shape record: grounded facts, chained relations."""
    fact_count = rng.randint(1, 4)
    values = []
    for _ in range(fact_count):
        kind = rng.random()
        if kind < 0.7:
            values.append(Fraction(rng.randint(1, 500)))
        elif kind < 0.85:
            values.append(Fraction(rng.randint(1, 999), 10))  # decimal
        else:
            values.append(Fraction(-rng.randint(1, 50)))
    names = [f"fact_{chr(ord('a') + i)}" for i in range(fact_count)]
    question = "The given values are " + ", ".join(
        format_number(v) for v in values
    ) + ". Combine them."
    facts = []
    cursor = 0
    for name, value in zip(names, values):
        text = format_number(value)
        start = question.index(text, cursor)
        cursor = start + len(text)
        facts.append(
            Fact(name, value, provenance=Provenance(
                kind=ProvenanceKind.QUESTION_SPAN,
                start=start, end=start + len(text), text=text,
            ))
        )
    depth = rng.randint(1, 6)
    relations: list[Relation] = []
    # Each fact is consumed EXACTLY once: reusing a leaf can algebraically
    # cancel it out of the answer (e.g. (x + 3) − x), which the perturbation
    # validator rightly rejects as spurious structure. Single-use leaves
    # keep the answer injective in every input.
    available = list(names)
    rng.shuffle(available)
    for step in range(depth):
        target = f"step_{step}"
        left = relations[-1].target if relations else available.pop()
        provenance = ()
        if available and rng.random() < 0.7:
            right = available.pop()
        else:
            right_value = Fraction(rng.randint(2, 9))
            right = format_number(right_value)
            prefix = " Use the explicit constant "
            start = len(question) + len(prefix)
            question += prefix + right + "."
            provenance = (
                RelationLiteral(
                    right_value,
                    Provenance(
                        ProvenanceKind.QUESTION_SPAN,
                        start,
                        start + len(right),
                        right,
                    ),
                ),
            )
        op = rng.choice(("+", "−", "×", "÷"))
        relations.append(Relation(target, f"{left} {op} {right}", provenance))
    # Any fact the chain never consumed gets folded in to stay live.
    for extra, name in enumerate(available):
        target = f"fold_{extra}"
        relations.append(Relation(target, f"{relations[-1].target} + {name}"))
    record = IRRecord(
        problem_id=f"fuzz_{index}",
        natural_question=question,
        facts=tuple(facts),
        relations=tuple(relations),
        query=relations[-1].target,
        answer="0",  # placeholder; replaced after execution below
    )
    result = execute_record(record)
    if not result.ok:  # e.g. random division by zero: resample
        return _random_record(rng, index)
    record = replace(record, answer=result.answer_text)
    return replace(record, proof_steps=derive_proof_steps(record))


class TestSeededFuzz:
    def test_random_dags_certify_and_mutations_reject(self):
        import random

        rng = random.Random(20260710)
        accepted = 0
        for index in range(200):
            record = _random_record(rng, index)
            report = certify_ir(record)
            # Single-use leaves make the answer injective in every input,
            # so the full battery (incl. perturbation) must accept.
            assert report.accepted, (record, report.failed_checks())
            accepted += 1
            # Mutations must be rejected:
            wrong = replace(
                record,
                answer=format_number(parse_number(record.answer) + 1),
            )
            assert not validate_execution(wrong).passed
            if len(record.proof_steps) > 1:
                truncated = replace(
                    record, proof_steps=record.proof_steps[:-1]
                )
                assert not validate_no_dead_steps(truncated).passed
            ungrounded = replace(
                record,
                facts=(replace(record.facts[0], provenance=None),)
                + record.facts[1:],
            )
            assert not validate_grounding(ungrounded).passed
        assert accepted == 200


# --------------------------------------------------------------------------
# Split keys
# --------------------------------------------------------------------------


class TestSplitKeys:
    def test_same_base_problem_same_key(self):
        assert base_problem_key(record_depth2()) == base_problem_key(
            record_depth2()
        )

    def test_paraphrase_same_base_key_different_family_key(self):
        original = record_depth2()
        question = (
            "In April, Natalia sold clips to 48 friends; in May she sold "
            "half as many. What is her total?"
        )
        paraphrase = replace(
            original,
            natural_question=question,
            facts=(
                replace(original.facts[0], provenance=span(question, "48")),
            ),
        )
        assert base_problem_key(paraphrase) == base_problem_key(original)
        assert paraphrase_family_key(paraphrase) != paraphrase_family_key(
            original
        )
        # identical surface -> identical family key
        assert paraphrase_family_key(original) == paraphrase_family_key(
            record_depth2()
        )

    def test_dag_key_invariant_to_values_and_names(self):
        original = record_depth2()
        question = "Marco read 60 pages in June and half as many in July."
        renamed = IRRecord(
            problem_id="test_pages",
            natural_question=question,
            facts=(
                Fact("june_pages", 60, unit="pages",
                     provenance=span(question, "60")),
            ),
            relations=(
                Relation("july_pages", "june_pages ÷ 2"),
                Relation("total_pages", "june_pages + july_pages"),
            ),
            query="total_pages",
            answer="90",
        )
        renamed = replace(renamed, proof_steps=derive_proof_steps(renamed))
        assert dag_shape_key(renamed) == dag_shape_key(original)
        assert base_problem_key(renamed) != base_problem_key(original)

    def test_dag_key_distinguishes_structure(self):
        original = record_depth2()
        different = replace(
            original,
            relations=(
                Relation("may_clips", "april_clips × 2"),  # ÷ became ×
                Relation("total_clips", "april_clips + may_clips"),
            ),
            answer="144",
        )
        different = replace(
            different, proof_steps=derive_proof_steps(different)
        )
        assert dag_shape_key(different) != dag_shape_key(original)

    def test_key_families_are_disjoint_namespaces(self):
        record = record_depth2()
        keys = {
            base_problem_key(record),
            dag_shape_key(record),
            paraphrase_family_key(record),
        }
        assert len(keys) == 3
        prefixes = {key.split("-")[0] for key in keys}
        assert prefixes == {"base", "dag", "para"}

    def test_assign_split_deterministic_and_total(self):
        key = base_problem_key(record_depth2())
        first = assign_split(key)
        assert first == assign_split(key)
        assert first in {"train", "dev", "test"}
        # roughly sane distribution over many synthetic keys
        counts = {"train": 0, "dev": 0, "test": 0}
        for index in range(2000):
            counts[assign_split(f"base-{index:016d}")] += 1
        assert counts["train"] > 1600
        assert counts["dev"] > 40
        assert counts["test"] > 40
