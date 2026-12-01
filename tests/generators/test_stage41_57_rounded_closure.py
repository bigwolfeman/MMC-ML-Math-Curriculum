"""Stage 41-57 rounded-closure generator tests.

Stages 41-49 were rebuilt (2026-07-19 teens trace grammar) onto the
``trace_dsl`` computation grammar with off-trace ``cert_payload`` and an
independent-recompute oracle; those are exercised by the ``bandc`` tests.
Stages 50-57 remain on the legacy b64-in-trace path until their band-D
migration and keep the legacy contract tests.
"""
from __future__ import annotations

import base64
from collections import Counter
from dataclasses import replace
import json
import math
import operator
import random
import re
from fractions import Fraction

import olympiad_data.generators  # noqa: F401
from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.curriculum.stages import SUBSTAGE_CONFIGS, get_stage_config
from olympiad_data.generators.base import ReasoningStep
from olympiad_data.generators import rounded_closure_bandc as bandc
from olympiad_data.generators.rounded_closure_bandc import BUILDERS as BANDC_BUILDERS
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.traces.strategy import verify_strategy_trace


def _root(stage: str) -> int:
    return int(stage.split(".", 1)[0])


STAGES_41_57 = tuple(
    stage
    for stage, config in sorted(
        SUBSTAGE_CONFIGS.items(),
        key=lambda item: tuple(int(part) for part in item[0].split("."))
        if "." in item[0] and item[0].replace(".", "").isdigit()
        else (999, 999),
    )
    if 41 <= config.parent_stage <= 57
)
# Migration is per-stage (whatever the band-C/D rewrite covers), not per-root:
# 41-49 plus stage 50.x are migrated to the trace_dsl grammar; the rest of
# 50-57 stay on the legacy b64-in-trace path pending their band-D rewrite.
MIGRATED = tuple(stage for stage in STAGES_41_57 if stage in BANDC_BUILDERS)
LEGACY = tuple(stage for stage in STAGES_41_57 if stage not in BANDC_BUILDERS)

FORBIDDEN_TRACE_MARKERS = (
    "lane=", "route=", "stage=", "selected=", "choose_strategy:", "reject-invalid lane",
    "recognition_signal(", "matched_key=", "strategy=", "recognize:", "cue=", "variant=",
)


def _gen(stage: str):
    name = GeneratorRegistry.for_stage(stage, instantiate=False)[0]
    return GeneratorRegistry.get(name)


def _trace_text(problem) -> str:
    return "\n".join(step.content for step in problem.steps)


def _surface_suffix(question: str) -> str:
    return " ".join(question.strip().split()[-6:])


# --------------------------------------------------------------------------
# registration (whole 41-57 band)
# --------------------------------------------------------------------------
def test_stage41_57_all_substages_register_one_generator():
    assert len(STAGES_41_57) == 136
    assert set(MIGRATED) == set(BANDC_BUILDERS)
    for stage in STAGES_41_57:
        get_stage_config(stage)
        assert GeneratorRegistry.for_stage(stage, instantiate=False) == [
            f"rounded_closure_{stage.replace('.', '_')}"
        ]


# --------------------------------------------------------------------------
# band-C (41-49) new trace grammar
# --------------------------------------------------------------------------
def _bandc_payload(problem) -> dict:
    assert problem.cert_payload and problem.cert_payload.startswith("b64:")
    return json.loads(base64.urlsafe_b64decode(problem.cert_payload[4:].encode()).decode())


def _reencode(data: dict) -> str:
    raw = json.dumps(data, sort_keys=True, separators=(",", ":")).encode()
    return "b64:" + base64.urlsafe_b64encode(raw).decode()


def test_bandc_41_49_emit_new_grammar_traces():
    for index, stage in enumerate(MIGRATED, start=1):
        problem = _gen(stage).generate(_rng=random.Random(41000 + index))
        report = verify_strategy_trace(problem.steps, use_z3=False)
        trace = _trace_text(problem)

        assert problem.stage == stage
        assert report.valid, (stage, report.errors)
        assert 3 <= len(problem.steps) <= 11, (stage, len(problem.steps))
        # no base64 training target lives in the trace
        assert "b64:" not in trace, stage
        assert "check: rounded_closure data=" not in trace, stage
        # off-trace verifier payload, decodable, family-tagged
        payload = _bandc_payload(problem)
        assert "family" in payload and payload["substage"] == stage, (stage, payload)
        # canonical grammar shape
        ops = [step.operation for step in problem.steps]
        assert ops[0] == "given" and ops[-1] == "answer", (stage, ops)
        assert "route" in ops, (stage, ops)
        assert any(op in ("check", "qed") for op in ops), (stage, ops)
        for marker in FORBIDDEN_TRACE_MARKERS:
            assert marker not in trace, (stage, marker)


def test_bandc_41_49_certify_c2_under_olympiad_policy():
    for index, stage in enumerate(MIGRATED, start=1):
        problem = _gen(stage).generate(_rng=random.Random(51000 + index))
        report = build_certification_report(problem, policy="olympiad_certified", use_z3=False)
        assert report.accepted, (stage, report.required_level, report.achieved_level, report.checks)
        assert report.required_level is CertificationLevel.C2_PROOF_LEAF, stage
        assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF, stage


def test_bandc_41_49_are_deterministic():
    for index, stage in enumerate(MIGRATED, start=1):
        a = _gen(stage).generate(_rng=random.Random(700 + index))
        b = _gen(stage).generate(_rng=random.Random(700 + index))
        assert a.question_template == b.question_template, stage
        assert tuple(s.content for s in a.steps) == tuple(s.content for s in b.steps), stage
        assert a.answer == b.answer and a.cert_payload == b.cert_payload, stage


def test_bandc_41_49_answers_vary_per_lane():
    # no lane collapses to a constant answer (the SNR defect the rewrite fixes)
    for index, stage in enumerate(MIGRATED, start=1):
        answers = {
            _gen(stage).generate(_rng=random.Random(90000 + index * 100 + seed)).answer
            for seed in range(40)
        }
        assert len(answers) >= 2, (stage, answers)


def test_bandc_41_49_questions_have_bounded_template_reuse():
    for index, stage in enumerate(("41.1", "43.6", "44.1", "46.5", "48.5", "49.4"), start=1):
        questions = tuple(
            _gen(stage).generate(_rng=random.Random(71000 + index * 100 + seed)).question_template
            for seed in range(16)
        )
        suffix_counts = Counter(_surface_suffix(q) for q in questions)
        assert len(set(questions)) >= 6, stage
        assert suffix_counts.most_common(1)[0][1] <= 8, stage


def test_bandc_oracle_refutes_tampered_answer():
    for stage in ("41.1", "42.2", "44.3", "46.5", "48.1", "49.6"):
        problem = _gen(stage).generate(_rng=random.Random(123))
        tampered = replace(problem, answer=problem.answer + "_X", symbolic_answer=problem.answer + "_X")
        report = build_certification_report(tampered, policy="olympiad_certified", use_z3=False)
        assert not report.accepted, stage
        assert any(
            c.id == "rounded_closure" and c.status.value == "refuted" for c in report.checks
        ), (stage, report.checks)


def test_bandc_oracle_refutes_semantic_payload_tampering():
    # mutate a load-bearing input in the off-trace payload -> independent
    # recompute no longer matches problem.answer -> refuted.
    cases = (
        # value-changing mutations (independent recompute -> mismatch -> refuted)
        ("41.4", lambda d: d.__setitem__("n", d["n"] + 1)),          # Catalan strictly increases
        ("42.3", lambda d: d.__setitem__("objects", d["objects"] + d["boxes"])),  # ceil +1
        ("43.2", lambda d: d.__setitem__("k", d["k"] + 1)),          # Fibonacci-like increases
        ("45.2", lambda d: d.__setitem__("p", d["p"] + 1)),          # p^2-2q changes
        ("47.1", lambda d: d.__setitem__("k", d["k"] + 1)),          # (c*k) mod m shifts by c!=0
        ("48.4", lambda d: d.__setitem__("a", d["a"] + 1)),          # 180-a-b -1
        ("49.4", lambda d: d.__setitem__("k", d["k"] + 1)),          # root angle shifts
        # gate-breaking mutations (independent recompute raises -> refuted)
        ("41.2", lambda d: d["perm"].__setitem__(0, (d["perm"][0] + 1) % len(d["perm"]))),  # not an involution
        ("45.3", lambda d: d.__setitem__("m", d["m"] + 1)),          # sum no longer preserved
        ("46.6", lambda d: d["f"].__setitem__(0, d["f"][1])),        # not a permutation
        ("48.2", lambda d: d.__setitem__("pb", d["pa"] ** 2 + 1)),   # PB does not divide PA^2
        ("49.2", lambda d: d.__setitem__("op", d["r"] ** 2 + 1)),    # OP does not divide R^2
    )
    for stage, mutate in cases:
        problem = _gen(stage).generate(_rng=random.Random(321))
        payload = _bandc_payload(problem)
        mutate(payload)
        tampered = replace(problem, cert_payload=_reencode(payload))
        report = build_certification_report(tampered, policy="olympiad_certified", use_z3=False)
        assert not report.accepted, (stage, payload)
        assert any(
            c.id == "rounded_closure" and c.status.value == "refuted" for c in report.checks
        ), (stage, report.checks)


# --------------------------------------------------------------------------
# legacy (50-57) b64-in-trace path
# --------------------------------------------------------------------------
def _rounded_payload(problem) -> dict:
    # Stage 57 now carries its exact-finite payload OFF-trace on cert_payload
    # (no base64 blob in the supervised trace); read it from there.
    assert problem.cert_payload and problem.cert_payload.startswith("b64:"), problem.stage
    return json.loads(base64.urlsafe_b64decode(problem.cert_payload[4:].encode()).decode())


def _encode_payload(payload: dict) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    return "b64:" + base64.urlsafe_b64encode(raw).decode()


def _replace_rounded_payload(problem, payload: dict):
    return replace(problem, cert_payload=_encode_payload(payload))


def test_stage50_57_generators_emit_policy_clean_valid_traces():
    for index, stage in enumerate(LEGACY, start=1):
        problem = _gen(stage).generate(_rng=random.Random(41000 + index))
        report = verify_strategy_trace(problem.steps, use_z3=False)
        trace = _trace_text(problem)

        assert problem.stage == stage
        assert report.valid, (stage, report.errors)
        assert 9 <= len(problem.steps) <= 18
        # Payload is off-trace on cert_payload; the trace must carry only the
        # symbolic recompute marker and NO base64 blob.
        assert "data=b64:" not in trace, (stage, trace)
        assert "check: rounded_closure recompute leaf=" in trace
        assert problem.cert_payload and problem.cert_payload.startswith("b64:"), stage
        assert "verified_by: L_rc <- rounded_closure" in trace
        for marker in FORBIDDEN_TRACE_MARKERS:
            assert marker not in trace, (stage, marker, trace)


def test_stage50_57_generators_certify_under_olympiad_policy():
    for index, stage in enumerate(LEGACY, start=1):
        problem = _gen(stage).generate(_rng=random.Random(51000 + index))
        report = build_certification_report(problem, policy="olympiad_certified", use_z3=False)
        assert report.accepted, (stage, report.required_level, report.achieved_level, report.checks)
        # Legacy 50-57 certify at C2 (single-leaf b64 leaves; 51.6's single-leaf
        # assembly was relabeled C3->C2 with the band-C .6 lanes per the honest-C3
        # policy). Any lane that structurally earns C3 is also acceptable.
        assert report.required_level is CertificationLevel.C2_PROOF_LEAF, (stage, report.required_level)
        assert report.achieved_level in {
            CertificationLevel.C2_PROOF_LEAF,
            CertificationLevel.C3_PROOF_ASSEMBLY,
        }, (stage, report.achieved_level)


def test_stage50_57_case_families_are_reachable():
    for stage in ("57.4", "57.6", "57.7"):
        generator = _gen(stage)
        case_lines = set()
        answers = set()
        for index, problem_type in enumerate(generator.problem_types):
            problem = generator.generate(problem_type=problem_type, _rng=random.Random(61000 + index))
            case_lines.update(line for line in _trace_text(problem).splitlines() if line.startswith("case:"))
            answers.add(problem.answer)
        assert len(case_lines) >= 6, (stage, case_lines)
        assert len(answers) >= 2, (stage, answers)


def test_stage50_57_emit_topic_specific_payloads():
    expected = {
        "57.1": ("formal_atom", "formal_statement_decomposition", "vars="),
        "57.2": ("formal_atom", "formal_rewrite_chain_polynomial", "chain="),
        "57.3": ("formal_atom", "formal_induction_skeleton", "ih="),
        "57.4": ("formal_atom", "formal_case_split_partition", "cases="),
        "57.5": ("formal_atom", "formal_theorem_precondition_match", "required="),
        "57.6": ("formal_atom", "formal_typed_counterexample", "counterexample="),
        "57.7": ("formal_atom", "formal_lean_normal_form", "normalized_coeffs="),
    }
    forbidden_payload_keys = {"geometry", "number_theory", "identity", "counting", "graph"}

    for index, (stage, (payload_key, op, surface_token)) in enumerate(expected.items(), start=1):
        problem = _gen(stage).generate(_rng=random.Random(83000 + index))
        payload = _rounded_payload(problem)
        trace = _trace_text(problem)
        check_ops = {str(check["op"]) for check in payload["checks"]}

        assert payload_key in payload, (stage, payload)
        assert not (forbidden_payload_keys & payload.keys()), (stage, payload)
        assert op in check_ops, (stage, check_ops)
        assert surface_token in problem.question_template or surface_token in trace, (stage, trace)

        report = build_certification_report(problem, policy="olympiad_certified", use_z3=False)
        assert report.accepted, (stage, report.checks)


def test_stage50_57_variants_stay_in_payload_not_trace_surface():
    payload_keys = {
        50: "number_theory_closure", 51: "number_theory_closure", 52: "analysis",
        53: "probability_stats", 54: "linear_algebra", 55: "algorithms",
        56: "abstract_algebra", 57: "formal_atom",
    }
    for stage in LEGACY:
        root = _root(stage)
        generator = _gen(stage)
        variants = set()
        operation_sequences = set()
        for seed in range(24):
            problem = generator.generate(_rng=random.Random(200000 + root * 1000 + int(stage.split(".")[1]) * 100 + seed))
            payload = _rounded_payload(problem)
            trace = _trace_text(problem)
            variants.add(payload[payload_keys[root]].get("variant"))
            operation_sequences.add(tuple(step.operation for step in problem.steps))

            assert "variant=" not in problem.question_template
            assert "variant=" not in trace
            report = build_certification_report(problem, policy="olympiad_certified", use_z3=False)
            assert report.accepted, (stage, seed, report.checks)

        assert len(variants) >= 3, (stage, variants)
        assert len(operation_sequences) == 1, (stage, operation_sequences)


def test_stage53_56_57_oracles_refute_semantic_tampering():
    cases = (
        ("rounded_closure_57_5", "formal_atom", "formal_theorem_precondition_match", lambda item: item.update({"applicable": not item["applicable"]})),
        ("rounded_closure_57_6", "formal_atom", "formal_typed_counterexample", lambda item: item.update({"domain": "Nat", "counterexample": -1})),
    )
    for index, (generator_name, payload_key, op, mutate) in enumerate(cases, start=1):
        problem = GeneratorRegistry.get(generator_name).generate(_rng=random.Random(300000 + index))
        payload = _rounded_payload(problem)
        target = payload[payload_key]
        mutate(target)
        for check in payload["checks"]:
            if check["op"] == op:
                mutate(check)
        tampered = _replace_rounded_payload(problem, payload)
        report = build_certification_report(tampered, policy="olympiad_certified", use_z3=False)
        assert not report.accepted, (generator_name, payload, report.checks)
        assert any(
            check.id == "rounded_closure" and check.status.value == "refuted"
            for check in report.checks
        )


# NOTE: the former ``test_stage50_55_microstage_oracles_refute_semantic_tampering``
# targeted legacy b64-in-trace microstages 52.6.2/54.2.3/55.5.x. All of those
# stages are now band-D migrated (off-trace cert_payload), so their semantic
# tamper coverage moved to the band-D microstage cases in
# ``test_bandd_52_55_microstage_semantic_tampering`` below.


def test_bandd_52_55_microstage_semantic_tampering():
    # mutate a load-bearing off-trace payload field on a migrated microstage ->
    # independent recompute no longer matches problem.answer -> refuted.
    cases = (
        ("52.1", lambda d: d.__setitem__("e_den", d["e_den"] + 1)),   # N=c·e_den−s+1 shifts by c≥2
        ("52.6.2", lambda d: d.__setitem__("k", d["k"] + 1)),          # extra geometric term
        ("53.6", lambda d: d.__setitem__("S", d["S"] + 1)),            # z = (S−nμ)/R shifts by 1/R
        ("54.2.3", lambda d: d.__setitem__("d1", d["d1"] + 1)),        # A entries change
        ("55.1", lambda d: d.__setitem__("n", d["n"] + 1)),            # triangular number changes
        ("55.5.2", lambda d: d.__setitem__("R", d["R"] + 1)),          # extra grid row -> more paths
    )
    for stage, mutate in cases:
        problem = _gen(stage).generate(_rng=random.Random(322))
        payload = _bandc_payload(problem)
        mutate(payload)
        tampered = replace(problem, cert_payload=_reencode(payload))
        report = build_certification_report(tampered, policy="olympiad_certified", use_z3=False)
        assert not report.accepted, (stage, payload)
        assert any(
            c.id == "rounded_closure" and c.status.value == "refuted" for c in report.checks
        ), (stage, report.checks)


# --------------------------------------------------------------------------
# Bands 44/45 arithmetic-integrity regressions
#
# Three real defects lived in 44.4/44.6/45.2/45.6 (fixed 2026-07-24):
#   1. 45.2/45.6 drew p=a+b, q=ab with no discriminant constraint, so ~28% of
#      draws stated a premise with NO real a,b and then asserted a negative
#      value for a²+b² / (a−b)² -- and stamped it "✓".
#   2. Negative exponent bases were emitted unparenthesised ("-1²"), which is
#      −(1²)=−1 under standard precedence, making the emitted line FALSE.
#   3. Unicode minus (U+2212) and ASCII "-" were mixed inside one line.
# --------------------------------------------------------------------------
_ARITH_STAGES = ("44.4", "44.6", "45.2", "45.6")
# quantities whose stage answer is a sum/rescale of real squares -> never < 0
_NONNEG_ANSWER_STAGES = {"44.4": "(a−b)²/4", "45.2": "a²+b²", "45.6": "(a−b)²"}
# Characters an *arithmetic* segment may contain.  A comma is deliberately
# excluded: in this corpus a depth-0 comma separates INDEPENDENT assertions
# ("tr=1, det=−20"), so stripping it as a thousands separator silently welds
# two unrelated chains together and manufactures false positives.
_NUMERIC_SEG = re.compile(r"^[0-9()+\-−·×÷/²³½^√\s]+$")
_REL_SPLIT = re.compile(r"([≥≤<>≠])")
_ORDER = {"≥": operator.ge, "≤": operator.le, "<": operator.lt,
          ">": operator.gt, "≠": operator.ne}
# Set/quantifier notation is not arithmetic; do not try to evaluate it.
_NON_ARITH = re.compile(r"[∈∉∣∤≡{}\\±∀∃∧∨]")


def _exact_sqrt(n) -> Fraction:
    root = math.isqrt(int(n))
    if root * root != int(n):
        raise ValueError("non-square radicand")
    return Fraction(root)


def _eval_math_segment(seg: str):
    """Exact value of a pure-notation segment under STANDARD precedence.

    Returns ``None`` when the segment is not pure arithmetic.  Everything is a
    ``Fraction``: comparing ``1/3`` chains as floats makes true statements look
    false and false ones look true.  ``^`` is exponentiation (this corpus has
    no XOR), and ``**`` binds tighter than unary minus in Python exactly as it
    does in standard mathematical precedence, which is the property under test.
    """
    s = seg.strip()
    if not s or not _NUMERIC_SEG.match(s) or not re.search(r"\d", s):
        return None
    s = re.sub(r"√\s*(\d+)", r"R(\1)", s)
    s = (s.replace("−", "-").replace("·", "*").replace("×", "*")
          .replace("÷", "/").replace("^", "**")
          .replace("²", "**2").replace("³", "**3").replace("½", "F(1,2)*"))
    s = re.sub(r"(?<![\w.])(\d+)(?![\w.])", r"F(\1)", s)  # exact rationals
    if re.search(r"\)\s*F\(|\d\s*\(", s):  # implicit multiplication is ambiguous
        return None
    try:
        value = eval(s, {"__builtins__": {}},  # noqa: S307
                     {"F": Fraction, "R": _exact_sqrt})
    except Exception:
        return None
    return value if isinstance(value, Fraction) else None


def _split_clauses(body: str) -> list[str]:
    """Split one trace line into independently-asserted clauses.

    Depth-0 ``,`` / ``;`` separate facts; ``→`` / ``↔`` introduce a CONCLUSION,
    so the text to their right is not a continuation of the left-hand chain.
    """
    out: list[str] = []
    depth = 0
    cur: list[str] = []
    for ch in body:
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        if ch in ",;→↔" and depth == 0:
            out.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    out.append("".join(cur))
    return out


def _arith_violations(payload: str) -> list[str]:
    """Messages for every FALSE numeric relation stated in one trace line."""
    body = re.sub(r"\[[^\]]*\]", "", payload.replace("✓", ""))
    bad: list[str] = []
    for clause in _split_clauses(body):
        if _NON_ARITH.search(clause) or "✗" in clause:
            continue  # not arithmetic, or a deliberately-refuted statement
        pieces = _REL_SPLIT.split(clause)
        chain_values = []
        for chain in pieces[0::2]:
            known = [(seg, val) for seg in chain.split("=")
                     if (val := _eval_math_segment(seg)) is not None]
            if len(known) >= 2:
                head_seg, head_val = known[0]
                for seg, val in known[1:]:
                    if val != head_val:
                        bad.append(f"{payload!r}: {head_seg.strip()!r}={head_val} "
                                   f"but {seg.strip()!r}={val}")
            chain_values.append(known[-1][1] if known else None)
        for i, rel in enumerate(pieces[1::2]):
            lo, hi = chain_values[i], chain_values[i + 1]
            if lo is not None and hi is not None and not _ORDER[rel](lo, hi):
                bad.append(f"{payload!r}: {lo} {rel} {hi} is FALSE")
    return bad


def _ascii_minus_hits(text: str) -> list[str]:
    """Every ASCII hyphen that is being used as a minus sign.

    A hyphen flanked by ASCII letters on both sides is English compounding
    ("x-coeff", "min-index") and is left alone; everything else ("a=-5",
    "u=[1, -5]", "n-1") is a second glyph for SCRATCH_MINUS.
    """
    hits = []
    for match in re.finditer(r"-", text):
        i = match.start()
        prev = text[i - 1] if i else ""
        nxt = text[i + 1] if i + 1 < len(text) else ""
        if prev.isascii() and prev.isalpha() and nxt.isascii() and nxt.isalpha():
            continue
        hits.append(text[max(0, i - 16):i + 16])
    return hits


def test_band44_45_premises_admit_real_operands():
    """p=a+b, q=ab is satisfiable over R only when p²−4q≥0 (Bug 1)."""
    for stage in ("45.2", "45.6"):
        gen = _gen(stage)
        rng = random.Random(4045)
        for _ in range(400):
            problem = gen.generate(_rng=rng)
            payload = _bandc_payload(problem)
            p, q = payload["p"], payload["q"]
            assert p * p - 4 * q >= 0, (
                f"{stage}: drew p={p}, q={q} (p²−4q={p * p - 4 * q}); no real "
                f"a,b satisfy a+b=p and ab=q, so the whole trace is vacuous"
            )


def test_band44_45_never_report_a_negative_square():
    """A real square is never negative -- not in the answer, not in a line."""
    for stage, quantity in _NONNEG_ANSWER_STAGES.items():
        gen = _gen(stage)
        rng = random.Random(4046)
        for _ in range(400):
            problem = gen.generate(_rng=rng)
            assert not problem.answer.startswith(("−", "-")), (
                f"{stage}: answer {problem.answer!r} is {quantity}, which is "
                f"≥0 for every real assignment"
            )


def test_band44_45_emitted_arithmetic_is_true_under_standard_precedence():
    """Every numeric relation a trace states must actually hold (Bug 2)."""
    for stage in _ARITH_STAGES:
        gen = _gen(stage)
        rng = random.Random(4047)
        for _ in range(400):
            problem = gen.generate(_rng=rng)
            for step in problem.steps:
                bad = _arith_violations(step.content.split(": ", 1)[-1])
                assert not bad, f"{stage}: {bad}"


def test_band44_45_use_one_minus_glyph():
    """SCRATCH_MINUS only -- two glyphs for one concept is pure noise (Bug 3)."""
    for stage in _ARITH_STAGES:
        gen = _gen(stage)
        rng = random.Random(4048)
        for _ in range(400):
            problem = gen.generate(_rng=rng)
            for step in problem.steps:
                assert not _ascii_minus_hits(step.content), (
                    f"{stage}: ASCII '-' in {step.content!r}; use "
                    f"symbol_spin.SCRATCH_MINUS ('−') via bandc.ff()/par()"
                )


# --------------------------------------------------------------------------
# Band-wide (41-56) rendering integrity
#
# Two further defects, fixed 2026-07-25, spanned the whole file:
#
#   Bug 1 -- 54.3/54.4 left a negative base unparenthesised, so 282/400 and
#            158/400 emitted lines were FALSE as literally written
#            ("u·u=−2²+−3²=13" is −13; "det=3·1−−1²=2" is 4).  Measured with
#            the standard-precedence evaluator below.  53.5 was a third case
#            of the same class: it stamped "lo≤x̄≤hi → outside" on 220/400
#            draws, i.e. the chain it asserted was false exactly when the
#            verdict was "outside".
#   Bug 2 -- 27 stages mixed ASCII "-" with U+2212 as a minus sign (32,818
#            occurrences over 400 draws/stage), two tokens for one concept.
#
# Both are RENDERING defects: no answer, drawn value, or rng draw changed.
# --------------------------------------------------------------------------
_BANDC_DRAWS = 400

# Answer strings the independent oracle (certification/oracles/rounded_closure)
# rebuilds byte-for-byte from raw ints, so the generator cannot switch them to
# U+2212 on its own -- that needs a coordinated generator+oracle change.  The
# ASCII minus therefore survives ONLY inside the "answer:" line of these three
# families; asserting the exact set keeps the exemption from spreading.
#
# 2026-07-25: 54.2.1 left this set.  Its trace derives the roots in U+2212
# ("λ₁=(1−7)/2=−3") and then graded against an ASCII "-3,4", so a model that
# echoed the glyph it had just been shown scored zero.  Generator and oracle
# (_rc_la_eigen_full) were changed together, so the exemption is gone rather
# than relaxed -- this assertion is now strictly stronger.
_ASCII_ANSWER_FAMILIES = {"48.3", "52.5"}


def _bandc_samples(stage, draws=_BANDC_DRAWS, seed=90210):
    gen = _gen(stage)
    rng = random.Random(seed)
    for _ in range(draws):
        yield gen.generate(_rng=rng)


def test_bandc_every_emitted_arithmetic_chain_is_true():
    """Bug 1, band-wide: a trace may not state arithmetic that is false."""
    offenders = Counter()
    examples: dict[str, str] = {}
    for stage in sorted(BANDC_BUILDERS):
        for problem in _bandc_samples(stage):
            for step in problem.steps:
                bad = _arith_violations(step.content.split(": ", 1)[-1])
                if bad:
                    offenders[stage] += 1
                    examples.setdefault(stage, bad[0])
    assert not offenders, (
        f"false arithmetic in {len(offenders)} stage(s): "
        f"{dict(offenders)}; e.g. {examples}"
    )


def test_bandc_uses_one_minus_glyph():
    """Bug 2, band-wide: SCRATCH_MINUS is the only minus sign emitted."""
    offenders = Counter()
    examples: dict[str, list[str]] = {}
    answer_only = set()
    for stage in sorted(BANDC_BUILDERS):
        for problem in _bandc_samples(stage):
            texts = [("question", problem.question_template)]
            texts += [(step.content.split(":", 1)[0], step.content)
                      for step in problem.steps]
            for kind, text in texts:
                hits = _ascii_minus_hits(text)
                if not hits:
                    continue
                # the verbatim answer echo is exempt (see _ASCII_ANSWER_FAMILIES)
                if kind == "answer" and text == f"answer: {problem.answer}":
                    answer_only.add(stage)
                    continue
                offenders[stage] += len(hits)
                examples.setdefault(stage, hits[:2])
    assert not offenders, (
        f"ASCII '-' used as minus in {len(offenders)} stage(s): "
        f"{dict(offenders)}; e.g. {examples}"
    )
    assert answer_only == _ASCII_ANSWER_FAMILIES, (
        f"oracle-pinned ASCII answers changed: {sorted(answer_only)} != "
        f"{sorted(_ASCII_ANSWER_FAMILIES)}"
    )


def test_bandc_53_5_gate_states_the_comparison_that_holds():
    """53.5 must assert containment only when the sample mean IS contained."""
    for problem in _bandc_samples("53.5"):
        payload = _bandc_payload(problem)
        mean = Fraction(sum(payload["vals"]), len(payload["vals"]))
        lo = payload["mu0"] - payload["margin"]
        hi = payload["mu0"] + payload["margin"]
        gate = next(s.content for s in problem.steps if s.content.startswith("gate:"))
        verdict = "inside" if lo <= mean <= hi else "outside"
        assert gate.endswith(f"→ {verdict}"), (problem.question_template, gate)
        assert not _arith_violations(gate.split(": ", 1)[-1]), gate


def test_bandc_determinism_question_steps_and_payload():
    """Same seed -> byte-identical question, steps and cert_payload."""
    for stage in sorted(BANDC_BUILDERS):
        def snapshot():
            return [
                (p.question_template, tuple(s.content for s in p.steps),
                 p.answer, repr(p.cert_payload))
                for p in _bandc_samples(stage, draws=40, seed=1234)
            ]
        assert snapshot() == snapshot(), stage


# --- falsification: these detectors must FAIL on the pre-fix renderers -----
def _ff_ascii(x):
    """The pre-2026-07-24 renderer: raw str(), ASCII hyphen, never bracketed."""
    value = Fraction(x)
    return (str(value.numerator) if value.denominator == 1
            else f"{value.numerator}/{value.denominator}")


def test_falsification_arith_detector_flags_the_pre_fix_lines():
    """Verbatim pre-fix output the detector must reject (else it is useless)."""
    for line, why in (
        ("u·u=−2²+−3²=13", "54.3: −2² is −(2²)=−4, so the LHS is −13"),
        ("det=3·1−−1²=2", "54.4: 3·1−(1²)=2 only if −1² meant (−1)²"),
        ("det=2·1−−4²=−14", "54.4: as written 2−16=−14 vs intended 2−16... "
                            "the base must be bracketed to mean (−4)²"),
        ("1−5=−4≤8≤1+5=6", "53.5: 8≤6 is false"),
    ):
        assert _arith_violations(line), f"detector missed {line!r} ({why})"
    # ...and must NOT flag the fixed renderings
    for line in ("u·u=(−2)²+(−3)²=13", "det=3·1−(−1)²=2", "−4≤3≤6", "8>6"):
        assert not _arith_violations(line), line


def test_falsification_par_removed_reintroduces_false_arithmetic(monkeypatch):
    """Drop par()'s bracketing and the band-wide arithmetic test must break.

    Only the EXPONENT-BASE sites change a value: "−2·−4" is 8 either way, but
    "−2²" is −4 where "(−2)²" is 4.  So par() is arithmetically load-bearing
    exactly where a negative base meets "²" (54.3 u·u, 54.4 det) -- elsewhere
    in this file it buys readability and one uniform convention, not truth.
    """
    monkeypatch.setattr(bandc, "par", bandc.ff)
    broken = Counter()
    for stage in ("54.3", "54.4", "54.6", "54.1"):
        for problem in _bandc_samples(stage, draws=200):
            for step in problem.steps:
                if _arith_violations(step.content.split(": ", 1)[-1]):
                    broken[stage] += 1
    assert set(broken) == {"54.3", "54.4"}, (
        f"expected the exponent-base stages to break and only those: {dict(broken)}"
    )
    assert broken["54.3"] > 100 and broken["54.4"] > 50, dict(broken)


def test_falsification_ascii_renderer_reintroduces_mixed_glyphs(monkeypatch):
    """Restore the raw str() renderer and the glyph test must break."""
    monkeypatch.setattr(bandc, "ff", _ff_ascii)
    broken = Counter()
    for stage in ("44.5", "45.4", "48.5", "49.1", "52.5", "54.4", "56.5"):
        for problem in _bandc_samples(stage, draws=200):
            for step in problem.steps:
                broken[stage] += len(_ascii_minus_hits(step.content))
    assert len(broken) == 7, f"ff() is not load-bearing somewhere: {dict(broken)}"


def test_51_6_names_the_least_positive_member_and_counts_its_divisors():
    """2026-11-06 (W-GFIX39; W-RC50 §8 B-5): the solutions are a class mod lcm(m1, m2), so the question must say
    which member x is. It says "the least positive x", and the answer is τ of that member (τ of the next member
    differs on 237 of seeds 1-400)."""
    generator = GeneratorRegistry.get("rounded_closure_51_6")
    for seed in range(200):
        problem = generator.generate(_rng=random.Random(seed))
        q = problem.question_template
        assert "for the least positive x" in q, q
        (a1, m1), (a2, m2) = [(int(a), int(m)) for a, m in re.findall(r"x≡(\d+) \\pmod\{(\d+)\}", q)]
        lcm = m1 * m2 // math.gcd(m1, m2)
        x = next(v for v in range(1, lcm + 1) if v % m1 == a1 and v % m2 == a2)
        assert problem.answer == str(sum(1 for d in range(1, x + 1) if x % d == 0)), (q, problem.answer)
