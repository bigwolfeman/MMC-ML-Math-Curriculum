import random
import re
from decimal import Decimal, localcontext

import pytest

from olympiad_data.certification import certify_problem
from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem
from olympiad_data.generators.algebra import modeling_scale  # noqa: F401
from olympiad_data.generators.registry import GeneratorRegistry


def _max_decimal_places(problem) -> int:
    return max(
        (len(tok.split(".")[1]) for step in problem.steps for tok in re.findall(r"\d+\.\d+", step.content)),
        default=0,
    )


GENERATOR_CASES = [
    ("algebra_modeling_6_21_1", "6.21.1"),
    ("exponential_modeling_6_21_2", "6.21.2"),
    ("scientific_notation_arithmetic_6_22_1", "6.22.1"),
    ("significant_figures_6_22_2", "6.22.2"),
    ("large_formula_evaluation_6_22_3", "6.22.3"),
    ("large_quadratic_evaluation_6_22_4", "6.22.4"),
    ("large_linear_equations_6_22_5", "6.22.5"),
]


def _problem_text(problem) -> str:
    return "\n".join([problem.question_template, problem.answer, *(step.content for step in problem.steps)])


def _parse_signed_int(text: str) -> int:
    return int(text.replace(",", "").replace("−", "-"))


def test_modeling_scale_generators_register_and_generate():
    for seed, (name, stage) in enumerate(GENERATOR_CASES, start=1):
        gen = GeneratorRegistry.get(name)
        problem = gen.generate(difficulty=1.0, _rng=random.Random(seed))
        assert problem.question_template
        assert problem.answer
        assert problem.steps
        assert problem.stage == stage
        assert problem.domain == Domain.ALGEBRA
        assert problem.problem_type in gen.problem_types


def test_modeling_scale_problem_types_generate_real_traces():
    for name, stage in GENERATOR_CASES:
        gen = GeneratorRegistry.get(name)
        for seed, problem_type in enumerate(gen.problem_types, start=3):
            problem = gen.generate(problem_type=problem_type, difficulty=1.0, _rng=random.Random(seed))
            assert problem.problem_type == problem_type
            assert problem.stage == stage
            assert len(problem.steps) >= 3
            assert "{{" not in problem.question_template
            assert all(step.content.startswith("$") and step.content.endswith("$") for step in problem.steps)


def test_seeded_sampling_hits_requested_edge_families():
    samples = {}
    for name, _stage in GENERATOR_CASES:
        gen = GeneratorRegistry.get(name)
        samples[name] = "\n".join(
            _problem_text(gen.generate(difficulty=1.0, _rng=random.Random(seed)))
            for seed in range(120)
        )

    assert "0%" in samples["algebra_modeling_6_21_1"]
    assert "99%" in samples["algebra_modeling_6_21_1"]
    assert "10,000" in samples["algebra_modeling_6_21_1"]

    assert "0%" in samples["exponential_modeling_6_21_2"]
    assert "99%" in samples["exponential_modeling_6_21_2"]
    assert "1,000,000" in samples["exponential_modeling_6_21_2"]
    assert "10^" in samples["exponential_modeling_6_21_2"]

    assert "9.99" in samples["scientific_notation_arithmetic_6_22_1"]
    assert "10^" in samples["scientific_notation_arithmetic_6_22_1"]

    assert "9.99" in samples["significant_figures_6_22_2"]
    assert "10,000" in samples["significant_figures_6_22_2"]
    assert "10^" in samples["significant_figures_6_22_2"]

    assert "10,000" in samples["large_formula_evaluation_6_22_3"]
    assert "99,999" in samples["large_formula_evaluation_6_22_3"]
    assert "999" in samples["large_quadratic_evaluation_6_22_4"]
    assert "99,999" in samples["large_linear_equations_6_22_5"]


def test_split_large_arithmetic_lanes_obey_reduced_digit_caps_and_certify():
    formula = GeneratorRegistry.get("large_formula_evaluation_6_22_3")
    quadratic = GeneratorRegistry.get("large_quadratic_evaluation_6_22_4")
    linear = GeneratorRegistry.get("large_linear_equations_6_22_5")

    formula_operations = set()
    quadratic_operations = set()
    linear_operations = set()
    for seed in range(300):
        formula_problem = formula.generate(difficulty=1.0, _rng=random.Random(seed))
        quadratic_problem = quadratic.generate(difficulty=1.0, _rng=random.Random(seed))
        linear_problem = linear.generate(difficulty=1.0, _rng=random.Random(seed))

        formula_match = re.search(r"l=([\d,]+).*w=([\d,]+)", formula_problem.question_template)
        quadratic_match = re.search(r"at \$[xntk]=([\d,]+)\$", quadratic_problem.question_template)
        assert formula_match is not None
        assert quadratic_match is not None
        assert int(formula_match.group(1).replace(",", "")) <= 99_999
        assert int(formula_match.group(2).replace(",", "")) <= 999
        assert int(quadratic_match.group(1).replace(",", "")) <= 999
        assert int(linear_problem.answer.replace(",", "")) <= 99_999

        certify_problem(formula_problem)
        certify_problem(quadratic_problem)
        certify_problem(linear_problem)
        formula_operations.update(step.operation for step in formula_problem.steps)
        quadratic_operations.update(step.operation for step in quadratic_problem.steps)
        linear_operations.update(step.operation for step in linear_problem.steps)

    assert {"decompose", "partial", "carry", "compute"} <= formula_operations
    assert {"decompose", "partial", "carry", "compute"} <= quadratic_operations
    assert "divide_digit" in linear_operations


def test_exact_division_trace_keeps_internal_zero_quotient_digits():
    steps = modeling_scale._exact_division_digit_steps(417_850, 137)
    assert steps[-1].content.endswith("Q = 3,050$")
    assert any("Q = 30$" in step.content for step in steps)
    assert {step.operation for step in steps} == {
        "take_window",
        "bring_down",
        "trial_product",
        "divide_digit",
    }


def test_long_division_never_subtracts_an_operand_it_did_not_write():
    """The defect this stage was rewritten for, as an executable gate.

    The old rendering fused a whole division step into `1,794 = 3 × 465 + 399`.
    That line is three operations, and the middle one -- the product `3 × 465 =
    1,395` -- was never written down, so the subtraction had an operand that
    appears nowhere in the trace. Measured on the d512 certified holdout at step
    10.6M: the `isolate` line (a nine-digit subtraction with BOTH operands
    printed) was correct in 8 of 8 failing samples, while the first divergence
    was this hidden-operand subtraction in 7 of 8 -- quotient digit right,
    remainder wrong.

    So: every subtrahend on a `divide_digit` line must already appear as the
    result of an earlier `trial_product` line. Reverting to the fused form fails
    here, which is the whole point -- certification never noticed, because the
    answer was right.
    """

    divide = re.compile(r"^\$([\d,]+) − ([\d,]+) = ([\d,]+); Q = ([\d,]+)\$$")
    product = re.compile(r"^\$(\d) × ([\d,]+) = ([\d,]+)\$$")
    bring_down = re.compile(r"^\$([\d,]+) × 10 \+ (\d) = ([\d,]+)\$$")
    take_window = re.compile(r"^\$([\d,]+) → ([\d,]+)\$$")
    num = lambda s: int(s.replace(",", ""))

    linear = GeneratorRegistry.get("large_linear_equations_6_22_5")
    checked = 0
    for seed in range(400):
        problem = linear.generate(difficulty=1.0, _rng=random.Random(seed))
        written: set[int] = set()          # every value the trace has stated
        divisor = None
        for step in problem.steps:
            text = step.content
            if step.operation == "divide":
                divisor = num(text.split("÷")[1].strip().rstrip("$"))
                written.add(num(text.split("=")[1].split("÷")[0].strip()))
                continue
            if step.operation == "take_window":
                match = take_window.match(text)
                assert match, f"seed {seed}: unparsable take_window {text!r}"
                whole, window = num(match[1]), num(match[2])
                assert whole in written, f"seed {seed}: windows a value never written"
                assert str(whole).startswith(str(window)), (
                    f"seed {seed}: {window} is not a leading prefix of {whole}"
                )
                assert window >= divisor or whole == 0, (
                    f"seed {seed}: window {window} is below the divisor {divisor}"
                )
                assert whole == 0 or window // 10 < divisor, (
                    f"seed {seed}: window {window} is longer than the shortest one that works"
                )
                written.add(window)
                continue
            if step.operation == "bring_down":
                match = bring_down.match(text)
                assert match, f"seed {seed}: unparsable bring_down {text!r}"
                previous, digit, current = num(match[1]), int(match[2]), num(match[3])
                assert previous in written, (
                    f"seed {seed}: brings down from {previous}, never written"
                )
                assert previous * 10 + digit == current, f"seed {seed}: {text!r}"
                written.add(current)
                continue
            if step.operation == "trial_product":
                match = product.match(text)
                assert match, f"seed {seed}: unparsable trial_product {text!r}"
                digit, by, result = int(match[1]), num(match[2]), num(match[3])
                assert by == divisor, f"seed {seed}: trial product uses {by}, not {divisor}"
                assert digit * by == result, f"seed {seed}: {text!r} is false"
                written.add(result)
                continue
            if step.operation == "divide_digit":
                match = divide.match(text)
                assert match, f"seed {seed}: unparsable divide_digit {text!r}"
                minuend, subtrahend, rest = num(match[1]), num(match[2]), num(match[3])
                assert minuend in written, (
                    f"seed {seed}: subtracts from {minuend}, which the trace never wrote"
                )
                assert subtrahend in written, (
                    f"seed {seed}: subtracts {subtrahend}, which the trace never wrote "
                    "-- this is the hidden-operand magic jump"
                )
                assert minuend - subtrahend == rest, f"seed {seed}: {text!r} is false"
                assert 0 <= rest < divisor, (
                    f"seed {seed}: remainder {rest} is not reduced below {divisor}"
                )
                written.add(rest)
                checked += 1
    assert checked > 1_500, f"only {checked} division lines exercised"


def test_five_digit_cap_holds_and_is_the_token_budget_talking():
    """Six-digit quotients do not fit 512 tokens once the derivation is honest.

    Truncation is right-side, so an overrun does not shorten the trace -- it
    eats `<|A|>` and the sample becomes unanswerable. Measured 2026-08-12 over
    3,000 draws on the real format path: five digits peaks at 473 tokens, six
    at 577.
    """

    linear = GeneratorRegistry.get("large_linear_equations_6_22_5")
    for seed in range(1_000):
        problem = linear.generate(difficulty=1.0, _rng=random.Random(seed))
        assert int(problem.answer.replace(",", "")) <= 99_999

    # And the cap is load-bearing, not decorative: a six-digit solution really
    # does cost three more lines through this renderer.
    six = modeling_scale._exact_division_digit_steps(999_983 * 997, 997)
    five = modeling_scale._exact_division_digit_steps(99_983 * 997, 997)
    assert len(six) == len(five) + 3 >= 16


def test_the_widest_6_22_5_sample_still_fits_512_tokens():
    """The cap above is a token claim, so measure tokens -- not line counts.

    Truncation is right-side: an overrun does not shorten the derivation, it
    removes `<|A|>` and the sample stops being answerable at all. Trace width is
    a deterministic function of `(x, a, b)`, so the worst case is reachable
    rather than merely unlikely -- this drives it directly instead of hoping a
    random sample lands on it. Measured 2026-08-12: 496 tokens at
    `x=99,999 a=991 b=999,999`, leaving 16.
    """

    transformers = pytest.importorskip("transformers")
    from olympiad_data.core.formatter import ProblemFormatter
    from olympiad_data.core.tokenizer import create_special_tokens_dict
    from olympiad_data.language.banks import PHRASE_BANKS
    from olympiad_data.language.spinner import WordSpinner

    tokenizer = transformers.AutoTokenizer.from_pretrained("bigcode/starcoder2-15b")
    tokenizer.add_special_tokens(create_special_tokens_dict())
    formatter, spinner = ProblemFormatter(), WordSpinner(PHRASE_BANKS)

    linear = GeneratorRegistry.get("large_linear_equations_6_22_5")
    texts = [
        formatter.format(spinner.spin_problem(linear.generate(difficulty=1.0, _rng=random.Random(seed)))).text
        for seed in range(400)
    ]
    # Plus the corner the draw space allows but a sample of 400 will miss:
    # widest divisor, widest constant, largest permitted solution.
    for a in (991, 997, 999):
        for b in (-999_999, 999_999):
            product = a * 99_999
            steps = [
                modeling_scale._step(f"{a}n + {b:,} = {product + b:,}", "start"),
                modeling_scale._step(f"{a}n = {product:,}", "subtract"),
                modeling_scale._step(f"n = {product:,} ÷ {a:,}", "divide"),
                *modeling_scale._exact_division_digit_steps(product, a),
                modeling_scale._step("n = 99,999", "result"),
            ]
            corner = Problem(
                question_template=f"Solve ${a}n + {b:,} = {product + b:,}$.",
                answer="99,999",
                stage="6.22.5",
                domain=Domain.ALGEBRA,
                difficulty=1.0,
                steps=tuple(steps),
                problem_type="large_linear",
            )
            texts.append(formatter.format(spinner.spin_problem(corner)).text)

    encoded = tokenizer(texts, add_special_tokens=False)["input_ids"]
    worst = max(len(ids) + 1 for ids in encoded)  # +1 for the EOS
    assert worst <= 512, f"widest 6.22.5 sample is {worst} tokens; the answer block gets truncated"


def test_split_large_arithmetic_answers_recompute_from_public_questions():
    generators = {
        "formula": GeneratorRegistry.get("large_formula_evaluation_6_22_3"),
        "quadratic": GeneratorRegistry.get("large_quadratic_evaluation_6_22_4"),
        "linear": GeneratorRegistry.get("large_linear_equations_6_22_5"),
    }
    questions = {key: set() for key in generators}

    for seed in range(2_000):
        formula = generators["formula"].generate(difficulty=1.0, _rng=random.Random(seed))
        match = re.fullmatch(
            r"Evaluate \$V = lw \+ h\$ for \$l=([\d,]+)\$, \$w=([\d,]+)\$, \$h=([\d,]+)\$\.",
            formula.question_template,
        )
        assert match is not None
        length, width, height = (_parse_signed_int(value) for value in match.groups())
        assert _parse_signed_int(formula.answer) == length * width + height
        questions["formula"].add(formula.question_template)

        quadratic = generators["quadratic"].generate(difficulty=1.0, _rng=random.Random(seed))
        match = re.fullmatch(
            r"Evaluate \$f\(([xntk])\) = (.+)\$ at \$\1=([\d,]+)\$\.",
            quadratic.question_template,
        )
        assert match is not None
        var, expression, n_text = match.groups()
        n = _parse_signed_int(n_text)
        expression_match = re.fullmatch(
            rf"(?:(\d[\d,]*)?)?{var}²"
            rf"(?: ([+−]) (?:(\d[\d,]*)?)?{var})?"
            r"(?: ([+−]) ([\d,]+))?",
            expression,
        )
        assert expression_match is not None, expression
        a_text, b_sign, b_text, c_sign, c_text = expression_match.groups()
        a = _parse_signed_int(a_text) if a_text else 1
        b = _parse_signed_int(b_text) if b_text else (1 if b_sign else 0)
        if b_sign == "−":
            b = -b
        c = _parse_signed_int(c_text) if c_text else 0
        if c_sign == "−":
            c = -c
        assert _parse_signed_int(quadratic.answer) == a * n * n + b * n + c
        questions["quadratic"].add(quadratic.question_template)

        linear = generators["linear"].generate(difficulty=1.0, _rng=random.Random(seed))
        match = re.fullmatch(
            r"Solve \$(?:(\d[\d,]*)?)?([xyznt])(?: ([+−]) ([\d,]+))? = ([−\d,]+)\$\.",
            linear.question_template,
        )
        assert match is not None, linear.question_template
        coefficient_text, _var, sign, constant_text, rhs_text = match.groups()
        coefficient = _parse_signed_int(coefficient_text) if coefficient_text else 1
        constant = _parse_signed_int(constant_text) if constant_text else 0
        if sign == "−":
            constant = -constant
        rhs = _parse_signed_int(rhs_text)
        quotient, remainder = divmod(rhs - constant, coefficient)
        assert remainder == 0
        assert _parse_signed_int(linear.answer) == quotient
        questions["linear"].add(linear.question_template)

    assert all(len(values) >= 1_990 for values in questions.values())


def test_integer_trailing_zero_sig_fig_rule_is_not_overcounted():
    gen = GeneratorRegistry.get("significant_figures_6_22_2")
    problem = gen.generate(problem_type="measurement_mul_div", difficulty=1.0, _rng=random.Random(3))
    assert problem.question_template == "Compute $0.0250 ÷ 400$ to the correct significant figures."
    assert problem.answer == "0.00006"
    assert "$least significant figures = 1$" in [step.content for step in problem.steps]


def test_large_fraction_intermediate_uses_grouped_digits():
    gen = GeneratorRegistry.get("algebra_modeling_6_21_1")
    problem = gen.generate(problem_type="model_percent", difficulty=1.0, _rng=random.Random(0))
    assert "$F = 132,581/50$" in [step.content for step in problem.steps]
    assert problem.answer == "2,651.62"


def test_exponential_modeling_large_power_bounded_precision_and_no_op_free():
    # exp_growth_sci_large uses P = 1e6 (mantissa 1), so the mantissa multiply would be
    # × 1 -- a no-op -- and is correctly skipped; the power chain scales directly. The
    # whole point of the fix: bounded-precision intermediates, self-consistent answer.
    gen = GeneratorRegistry.get("exponential_modeling_6_21_2")
    problem = gen.generate(problem_type="exp_growth_sci_large", difficulty=1.0, _rng=random.Random(3))
    step_texts = [step.content for step in problem.steps]

    assert 6 <= len(step_texts) <= 10
    assert sum(step.operation == "power" for step in problem.steps) >= 2
    assert problem.steps[-1].operation == "scale"
    # A is the exact model value; the chain shows a rounded power, so it says ≈ (Q-DSL W1).
    assert step_texts[-1].startswith("$A ≈")
    assert step_texts[-1].endswith(f"= {problem.answer}$")
    # no × 1 mantissa no-op, and every intermediate is precision-capped
    assert not any("× 1 =" in text for text in step_texts)
    assert _max_decimal_places(problem) <= modeling_scale._POWER_MAX_DP


def test_exponential_modeling_mantissa_bridge_still_decomposes_for_non_round_principal():
    # A principal that is NOT a clean power of ten (mantissa != 1) must still show the
    # mantissa split/multiply decomposition -- bounded and consistent with the answer.
    gen = GeneratorRegistry.get("exponential_modeling_6_21_2")
    problem = gen.generate(_rng=random.Random(2))
    step_texts = [step.content for step in problem.steps]

    assert any(step.operation == "mantissa_split" for step in problem.steps)
    assert any(step.operation == "mantissa_multiply" for step in problem.steps)
    assert problem.steps[-1].operation == "scale"
    assert step_texts[-1].endswith(f"= {problem.answer}$")
    assert _max_decimal_places(problem) <= modeling_scale._POWER_MAX_DP


def test_exponential_modeling_sample_sixth_power_bridge_is_precision_capped():
    # Intermediates are capped at _POWER_SIG_FIGS significant figures (was full precision:
    # (1.45)^6 = 9.294114390625 -> a 12-decimal magic multiply the model must memorize).
    power_steps, value = modeling_scale._power_bridge_steps(Decimal("1.45"), 6)
    assert [step.content for step in power_steps] == [
        # 1.45³ = 3.048625 and 3.049² = 9.296401: rounded links say ≈ (Q-DSL W1, 2026-11-06)
        "$(1.45)^3 ≈ 3.049$",
        "$(1.45)^6 ≈ 3.049^2 ≈ 9.296$",
    ]
    assert value == Decimal("9.296")


def test_exponential_modeling_deep_decay_underflows_cleanly_without_noop_cascade():
    # rate 99% (factor 0.01) to a high power underflows below display resolution. It must
    # collapse in ONE power line + a 0.00 answer -- never a 0 × x = 0 / 0 + 0 = 0 cascade.
    gen = GeneratorRegistry.get("exponential_modeling_6_21_2")
    problem = gen.generate(problem_type="exp_decay_boundary_rate", difficulty=1.0, _rng=random.Random(0))
    step_texts = [step.content for step in problem.steps]

    assert problem.answer == "0.00"
    # ONE collapsed power line, and the mantissa cascade (0 × m, 0 + 0 = 0) is skipped
    assert sum(step.operation == "power" for step in problem.steps) == 1
    assert not any(step.operation in {"mantissa_split", "mantissa_multiply"} for step in problem.steps)
    assert step_texts[-1] == "$A ≈ 0.00$"  # 0.01^t is not 0, it rounds to it


def test_scientific_notation_division_uses_bounded_working_mantissa():
    with localcontext() as ctx:
        ctx.prec = 50
        mantissa = modeling_scale._sci_work_mantissa(Decimal("8.04") / Decimal("9.90"))

    assert mantissa == Decimal("0.812")

    raw_m, raw_e = modeling_scale._sci_normalize(mantissa, 8)
    assert modeling_scale._fmt_sci(raw_m, raw_e) == "8.12 × 10^7"


def test_scientific_notation_arithmetic_never_emits_long_decimal_tails():
    gen = GeneratorRegistry.get("scientific_notation_arithmetic_6_22_1")
    long_decimal = re.compile(r"\d+\.\d{7,}")

    for problem_type in gen.problem_types:
        for seed in range(500):
            problem = gen.generate(problem_type=problem_type, difficulty=1.0, _rng=random.Random(seed))
            trace_text = "\n".join(step.content for step in problem.steps)
            assert not long_decimal.search(trace_text), (problem_type, seed, trace_text)
