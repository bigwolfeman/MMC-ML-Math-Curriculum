from dataclasses import replace

from olympiad_data.core.tokens import TokenConfig
from olympiad_data.ir import (
    Fact,
    IRRecord,
    Provenance,
    ProvenanceKind,
    Relation,
    RelationLiteral,
    derive_proof_steps,
    render_trace,
)
from olympiad_data.ir.eval_ladder import (
    LADDER_LANES,
    build_ladder_item,
    score_ladder_outputs,
)


def _record() -> IRRecord:
    question = "Natalia sold 48 clips, then sold half as many. How many total?"
    half = question.index("half")
    record = IRRecord(
        problem_id="ladder",
        natural_question=question,
        facts=(
            Fact(
                "april",
                48,
                provenance=Provenance(
                    ProvenanceKind.QUESTION_SPAN,
                    question.index("48"),
                    question.index("48") + 2,
                    "48",
                ),
            ),
        ),
        relations=(
            Relation(
                "may",
                "april ÷ 2",
                (
                    RelationLiteral(
                        2,
                        Provenance(
                            ProvenanceKind.LEXICAL_CONSTANT,
                            half,
                            half + 4,
                            "half",
                            "lexical:half",
                        ),
                    ),
                ),
            ),
            Relation("total", "april + may"),
        ),
        query="total",
        answer="72",
    )
    return replace(record, proof_steps=derive_proof_steps(record))


def _numbered(lines: list[str], start: int = 0) -> str:
    tokens = TokenConfig()
    return "".join(
        f"{tokens.get_step_token(index)} {line}\n"
        for index, line in enumerate(lines, start=start)
    )


def test_prompt_ladder_contains_exact_nested_oracle_prefixes():
    record = _record()
    items = {
        lane: build_ladder_item(record, lane, seen_dag=True)
        for lane in LADDER_LANES
    }
    assert items["natural_question"].prompt.endswith("<|S|>\n")
    assert "given: april = 48" in items["natural_facts"].prompt
    assert "derive: total := april + may" in items[
        "natural_facts_relations"
    ].prompt
    assert items["natural_first_step"].prompt.endswith(
        "<|4|> 48 ÷ 2 = 24\n"
    )
    assert items["formal_program"].prompt.startswith("given: april = 48")
    assert items["formal_program"].prompt.endswith("<|S|>\n")


def test_scoring_requires_answer_tags_and_recovers_full_dag():
    record = _record()
    item = build_ladder_item(record, "natural_question", seen_dag=True)
    trace = _numbered(render_trace(record).splitlines())
    generated = f"{trace}<|/S|>\n<|A|>\n72\n<|/A|>"
    metrics, rows = score_ladder_outputs([item], [generated])
    row = rows[0]
    assert row["answer_correct"]
    assert row["trace_parseable"]
    assert row["dag_match"]
    assert row["dag_executable"]
    assert row["trace_program_valid"]
    assert metrics["natural_question"]["seen_dag"]["answer_em"] == 1.0

    _, missing_tag_rows = score_ladder_outputs([item], ["answer: 72"])
    assert not missing_tag_rows[0]["answer_correct"]


def test_scoring_combines_oracle_prefix_with_generated_suffix():
    record = _record()
    item = build_ladder_item(record, "natural_facts", seen_dag=False)
    full_lines = render_trace(record).splitlines()
    known_count = len(item.known_trace_prefix.splitlines())
    suffix = _numbered(full_lines[known_count:], start=known_count)
    generated = f"{suffix}<|/S|>\n<|A|>\n72\n<|/A|>"
    metrics, rows = score_ladder_outputs([item], [generated])
    assert rows[0]["dag_match"]
    assert metrics["natural_facts"]["unseen_dag"]["answer_em"] == 1.0


def test_formal_lane_marks_structural_metrics_not_applicable():
    item = build_ladder_item(_record(), "formal_program", seen_dag=True)
    metrics, _ = score_ladder_outputs(
        [item], ["<|/S|>\n<|A|>\n72\n<|/A|>"]
    )
    assert metrics["formal_program"]["all"]["answer_em"] == 1.0
    assert metrics["formal_program"]["all"]["trace_parse_rate"] is None


def test_parseable_but_self_inconsistent_trace_is_not_program_valid():
    record = _record()
    item = build_ladder_item(record, "natural_question", seen_dag=True)
    lines = render_trace(record).splitlines()
    lines[-2] = "48 + 24 = 99"
    lines[-1] = "answer: 99"
    generated = (
        f"{_numbered(lines)}<|/S|>\n<|A|>\n99\n<|/A|>"
    )
    _, rows = score_ladder_outputs([item], [generated])
    assert rows[0]["trace_parseable"]
    assert rows[0]["dag_executable"]
    assert not rows[0]["trace_program_valid"]
