"""GSM8K calculator-annotation -> certified IR (PLAN.md build order #3).

Hermetic: uses crafted GSM8K-format (question, answer) strings, no dataset dependency.
Locks in BOTH directions: real chains certify; the four PLAN.md rejection classes
(algebraic / incomplete-chain / value-collision / rounding) do NOT certify — and are
NOT papered over with the gold answer.
"""
import pytest

from olympiad_data.ir import certify_ir
from olympiad_data.ir.convert_gsm8k import (
    GSM8KConversionError,
    gsm8k_to_ir,
    parse_calc_steps,
)


def _certify(q, a, pid="t"):
    return certify_ir(gsm8k_to_ir(q, a, pid))


# ---------------------------------------------------------------- certifies
def test_binary_chain_certifies():
    q = ("Natalia sold clips to 48 of her friends in April, and then she sold half "
         "as many clips in May. How many clips did Natalia sell altogether?")
    a = ("Natalia sold 48/2 = <<48/2=24>>24 clips in May.\n"
         "Natalia sold 48+24 = <<48+24=72>>72 clips altogether.\n#### 72")
    rep = _certify(q, a)
    assert rep.accepted, [c.reason for c in rep.checks if not c.passed]


def test_world_constant_stays_literal_not_ungrounded_fact():
    # the 60 (minutes/hour) and 2 (half) are relation constants, NOT facts, so they
    # must NOT trip the grounding validator.
    q = "Weng earns $12 an hour. Yesterday she did 50 minutes. How much did she earn?"
    a = ("Weng earns 12/60 = $<<12/60=0.2>>0.2 per minute.\n"
         "Working 50 minutes, she earned 0.2*50 = $<<0.2*50=10>>10.\n#### 10")
    assert _certify(q, a).accepted


def test_hidden_prose_intermediate_rejects():
    q = (
        "A tennis player won 2/5 of 175 matches in one season and 1/3 of "
        "75 matches in another season. How many matches did she win?"
    )
    # The prose-derived 60 and 50 are not calculator-annotated prior results
    # and neither appears in the question. Treating them as input literals
    # would create an executable but impossible question -> IR target.
    a = "She won 60+50 = <<60+50=110>>110 matches.\n#### 110"
    with pytest.raises(GSM8KConversionError, match="ungrounded relation literal"):
        gsm8k_to_ir(q, a, "hidden")


def test_same_value_lexical_cues_bind_by_operator_role():
    q = (
        "Julie has 120 pages. She read 12 pages, then read twice as many. "
        "She will read half of the remaining pages. How many tomorrow?"
    )
    a = (
        "She next read 12*2 = <<12*2=24>>24 pages.\n"
        "She read 12+24 = <<12+24=36>>36 total.\n"
        "There are 120-36 = <<120-36=84>>84 left.\n"
        "Half is 84/2 = <<84/2=42>>42.\n#### 42"
    )
    rec = gsm8k_to_ir(q, a, "roles")
    assert rec.relations[0].literal_provenance[0].provenance.text == "twice"
    assert rec.relations[3].literal_provenance[0].provenance.text == "half"
    assert certify_ir(rec).accepted


def test_nary_step_is_captured_not_dropped():
    # <<100-50-30-15=5>> is a 4-operand step; binary-only parsing would drop it and
    # break the chain. It must survive as one relation.
    q = ("Betty needs $100 for a wallet and has half. Her parents give $15 and her "
         "grandparents twice as much. How much more does Betty need?")
    a = ("Betty has 100/2 = $<<100/2=50>>50.\n"
         "Her grandparents gave 15*2 = $<<15*2=30>>30.\n"
         "Betty needs 100-50-30-15 = $<<100-50-30-15=5>>5 more.\n#### 5")
    steps = parse_calc_steps(a)
    assert ("100-50-30-15", pytest.approx(5)) == (steps[-1][0], float(steps[-1][1]))
    assert _certify(q, a).accepted


def test_leading_plus_is_stripped():
    # GSM8K factors a variable out: "<<+30+46=76>>". The leading + is a no-op.
    q = "A shirt is $30 and a tie is $46. Subtotal before shoes?"
    a = "Clothes cost S + 30 + 46 = S + <<+30+46=76>>76.\n#### 76"
    # single relation r0 := 30 + 46 = 76, query r0, answer 76
    assert _certify(q, a).accepted


# ---------------------------------------------------------------- rejects (correctly)
def test_algebraic_problem_build_fails_not_certified():
    # pure algebra, no <<calc>> chain -> cannot become a candidate at all.
    q = "Her income p was raised by $600 so rent is now 25% instead of 40%. Find p."
    a = ("Let p be income. 2p/5 = (p+600)/4, so 8p = 5p+3000, 3p=3000, p=1000.\n"
         "#### 1000")
    with pytest.raises(GSM8KConversionError):
        gsm8k_to_ir(q, a, "alg")


def test_incomplete_chain_rejects_at_build_on_the_unconsumed_given():
    # last computation 20/4=5 is NOT annotated; last <<>> yields 20 != gold 5.
    # PLAN.md: reject incomplete chains rather than append the gold answer.
    #
    # This used to reach certification and fail `ir_execute_recovers_answer`.
    # Since the D-20 fix (2026-08-11) it is rejected EARLIER and more
    # specifically: the unannotated tail is exactly the step that would have
    # consumed the question's "4 tops", so the every-given-consumed check names
    # the dropped step instead of only observing that the answer disagrees.
    q = "She spent $75 total on 5 shorts at $7, 2 shoes at $10, and 4 tops. Top price?"
    a = ("5*7=$<<5*7=35>>35\n2*10=$<<2*10=20>>20\n35+20=$<<35+20=55>>55\n"
         "75-55=$<<75-55=20>>20\nShe bought 4 tops for $20 so 20/4 = $5\n#### 5")
    with pytest.raises(GSM8KConversionError, match="no fact or literal uses it"):
        gsm8k_to_ir(q, a, "inc")


def test_a_chain_that_misses_the_gold_keeps_the_gold_and_fails_certification():
    # Every question number is consumed, so the row builds. The chain lands on
    # 20 while the gold says 99. The guarantee under test is that we record the
    # GOLD as the answer and let certification refute it, rather than inventing
    # a step that reaches 99.
    q = "She spent $75 total on 5 shorts at $7 and 2 shoes at $10. How much is left?"
    a = ("5*7=$<<5*7=35>>35\n2*10=$<<2*10=20>>20\n35+20=$<<35+20=55>>55\n"
         "75-55=$<<75-55=20>>20\n#### 99")
    rec = gsm8k_to_ir(q, a, "inc2")
    assert rec.answer == "99"
    rep = _certify(q, a)
    assert not rep.accepted
    assert "ir_execute_recovers_answer" in {
        c.id for c in rep.checks if not c.passed
    }


def test_rounding_chain_rejects():
    # 10/3 = 3.33 (truncated); exact execution yields 10/3, not 3.33 -> reject.
    q = "3 people split 10 dollars evenly. How much each?"
    a = "Each gets 10/3 = $<<10/3=3.33>>3.33.\n#### 3.33"
    assert not _certify(q, a).accepted


def test_serialization_round_trips_and_stays_certified():
    import json

    from olympiad_data.ir.render import render_trace
    from olympiad_data.ir.serialize import record_from_dict, record_to_dict

    q = ("Natalia sold clips to 48 of her friends in April, and then she sold half "
         "as many clips in May. How many clips did Natalia sell altogether?")
    a = ("Natalia sold 48/2 = <<48/2=24>>24 clips in May.\n"
         "Natalia sold 48+24 = <<48+24=72>>72 clips altogether.\n#### 72")
    rec = gsm8k_to_ir(q, a, "rt")
    back = record_from_dict(json.loads(json.dumps(record_to_dict(rec))))
    assert render_trace(back) == render_trace(rec)         # exact structure preserved
    assert back.facts[0].value == rec.facts[0].value       # exact Fraction round-trip
    assert back.relations[0].literal_provenance == rec.relations[0].literal_provenance
    assert certify_ir(back).accepted                        # still a certified program


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
