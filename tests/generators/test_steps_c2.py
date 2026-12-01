"""Cluster-c2 (stages 75-77) derivation-renderer gates.

Three independent obligations, none of which the shared coverage test covers:

1. Every op stages 75-77 emit is rendered *by the c2 module*, and the rendered
   lines obey the trace contract (pure notation, single minus glyph, valid DSL)
   over a wide seed sweep rather than eight seeds.
2. The stage answer is recomputed here by a SECOND, independent implementation
   of the mathematics -- written from the op's definition, not from the
   builder -- and must agree with ``problem.answer``. This is the gate that
   catches a renderer that "looks right" while the generator's arithmetic (or
   my reading of it) is wrong.
3. Rendering must not perturb generation: answers with the renderers installed
   are identical to answers with them removed (HEAD behaviour, where these ops
   had no renderer at all), and renderers must not mutate the ``checks`` record.
"""
from __future__ import annotations

import copy
import math
import random
from decimal import Decimal
from fractions import Fraction
from itertools import product as iter_product

import pytest

import olympiad_data.generators  # noqa: F401  registers every cluster
import olympiad_data.generators.verified_goal_breadth as breadth
from olympiad_data.generators import verified_goal_steps_c2 as c2
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.verified_goal_steps import _RENDERERS, render_checks
from olympiad_data.traces.strategy import verify_strategy_trace

_ROOTS = (75, 76, 77)
_DRAWS = 220

_C2_OPS = frozenset(
    """abs_diff_lt affine_recurrence_solution bisection_bracket circuit_eval
    cnf_model cnf_unsat_enum condition_number_rel dfa_run eigen_stability_gate
    error_propagation_first_order finite_difference grammar_anbn
    logistic_closed_form matrix_power_2x2 newton_root_step nfa_subset_step
    ode_exp_poly_check ode_linear_ic quadrature_trap_mid regex_lite_accept
    resolution_step round_half_up stability_1d""".split()
)


def _specs():
    for root in _ROOTS:
        for spec in breadth._specs_for_root(root):
            yield root, spec


def _draw(root, spec, seed, case="standard"):
    return breadth._DATA_BUILDERS[root](spec.stage, spec.title, case, random.Random(seed))


# ---------------------------------------------------------------------------
# 1. coverage + contract
# ---------------------------------------------------------------------------


def test_c2_owns_exactly_its_assigned_ops():
    registered = {op for op, fn in _RENDERERS.items() if fn.__module__ == c2.__name__}
    assert registered == _C2_OPS


def test_every_op_emitted_by_75_77_is_rendered():
    observed = set()
    for root, spec in _specs():
        for seed in range(_DRAWS):
            _, _, data = _draw(root, spec, seed)
            observed |= {str(check["op"]) for check in data["checks"]}
    assert observed, "census produced no ops"
    assert not observed - set(_RENDERERS), f"unrendered: {sorted(observed - set(_RENDERERS))}"
    assert observed <= _C2_OPS, f"c2 stages emit ops owned elsewhere: {sorted(observed - _C2_OPS)}"


_BANNED = (
    " the ", " and ", " with ", " from ", " then ", " where ", " for all ",
    "because", "therefore", "we ", "note that", "since ",
)


def test_rendered_lines_are_pure_notation_and_single_glyph():
    """No prose, no ASCII hyphen in a line body, and a valid DSL prefix."""
    from olympiad_data.traces.strategy import STRATEGY_DSL_PREFIXES

    for root, spec in _specs():
        for seed in range(_DRAWS):
            _, _, data = _draw(root, spec, seed)
            for line in render_checks(data["checks"]):
                low = f" {line.lower()} "
                for word in _BANNED:
                    assert word not in low, f"{spec.stage}: prose in {line!r}"
                body = line.partition(":")[2]
                assert "-" not in body, f"{spec.stage}: ASCII hyphen in {line!r}"
                assert "{{" not in line and "}}" not in line, f"{spec.stage}: {line!r}"
                prefix = line.partition(":")[0] + ":"
                assert prefix in STRATEGY_DSL_PREFIXES, f"{spec.stage}: bad prefix {line!r}"


def test_rendered_bodies_vary_per_stage():
    for root, spec in _specs():
        bodies = {render_checks(_draw(root, spec, seed)[2]["checks"]) for seed in range(32)}
        assert len(bodies) > 1, f"{spec.stage}: constant derivation body"
        assert all(body for body in bodies), f"{spec.stage}: empty derivation body"


def test_traces_stay_valid_across_supported_cases():
    """Structural trace validity, every case the stage accepts, 220 draws each."""
    failures = []
    for _, spec in _specs():
        generator = GeneratorRegistry.get(spec.registry)
        cases = [spec.problem_type, "standard", "edge", "proof_assembly",
                 "zero", "one", "boundary", "wide", "reject"]
        for case in cases:
            try:
                generator.generate(problem_type=case, _rng=random.Random(0))
            except ValueError:
                continue  # case unsupported by this stage
            for seed in range(_DRAWS):
                problem = generator.generate(problem_type=case, _rng=random.Random(seed))
                report = verify_strategy_trace(problem.steps)
                if not report.valid:
                    failures.append((spec.stage, case, seed, report.errors))
    assert not failures, failures[:5]


# ---------------------------------------------------------------------------
# 2. independent recompute of the stage answer
#
# Everything below is written from the op's mathematical definition. It must
# not call the builder's helpers, the oracle, or the renderer.
# ---------------------------------------------------------------------------


def _rat(value) -> Fraction:
    if isinstance(value, Fraction):
        return value
    if isinstance(value, int):
        return Fraction(value)
    return Fraction(int(value[0]), int(value[1]))


def _fs(value: Fraction) -> str:
    value = Fraction(value)
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def _horner(coeffs, x: Fraction) -> Fraction:
    total = Fraction(0)
    for coefficient in reversed([_rat(c) for c in coeffs]):
        total = total * x + coefficient
    return total


def _derivative(coeffs):
    cs = [_rat(c) for c in coeffs]
    return [c * k for k, c in enumerate(cs)][1:] or [Fraction(0)]


def _recompute(stage: str, checks: list[dict]) -> str | None:
    """Independent answer for the stages this harness covers; None = not covered."""
    head = checks[0]
    op = head["op"]

    if op == "dfa_run":  # 75.1 / 75.8 (first leaf)
        delta = {(row[0], row[1]): row[2] for row in head["delta"]}
        state = head["start"]
        for index, symbol in enumerate(head["word"]):
            if (state, symbol) not in delta:
                return f"stuck@{index}"
            state = delta[(state, symbol)]
        verdict = "accept" if state in set(head["accept"]) else "reject"
        if stage == "75.8":  # answer is the post-circuit bit, handled below
            return f"bit={_circuit_bit(checks[1], accepted=(verdict == 'accept'))}"
        return verdict

    if op == "nfa_subset_step":  # 75.2
        moves: dict[tuple, set] = {}
        for state, symbol, target in head["delta"]:
            moves.setdefault((state, symbol), set()).add(target)
        table = [frozenset({0})]
        cursor = 0
        while cursor < len(table):
            source = table[cursor]
            cursor += 1
            for symbol in "ab":
                target = frozenset().union(*(moves.get((s, symbol), set()) for s in source)) \
                    if source else frozenset()
                if target not in table:
                    table.append(target)
        return f"subsets={len(table)}"

    if op == "regex_lite_accept":  # 75.3
        word, kind = head["word"], head["kind"]
        if kind == "first_symbol":
            ok = bool(word) and word[0] == head["symbol"]
        elif kind == "suffix":
            ok = word.endswith(head["suffix"])
        else:
            pair = head["pair"]
            ok = len(word) % len(pair) == 0 and word == pair * (len(word) // len(pair))
        return "accept" if ok else "reject"

    if op == "grammar_anbn":  # 75.4
        word = head["word"]
        if set(word) - {"a", "b"}:
            return "reject:bad_char"
        stripped = word.lstrip("a")
        if stripped.rstrip("b"):  # an 'a' after a 'b'
            return "reject:order"
        count_a = word.count("a")
        if count_a >= 1 and 2 * count_a == len(word):
            return "derivable"
        return "reject:count"

    if op == "circuit_eval":  # 75.5
        return f"out={_circuit_bit(head)}"

    if op == "cnf_model":  # 75.6 model lane
        assignment = {var: value for var, value in head["assignment"]}
        satisfied = all(
            any(assignment[var] == polarity for var, polarity in clause)
            for clause in head["clauses"]
        )
        return "satisfied" if satisfied else "falsified"

    if op == "cnf_unsat_enum":  # 75.6 enumeration lane
        n = len(head["vars"])
        for bits in iter_product((0, 1), repeat=n):
            if all(any(bits[var - 1] == pol for var, pol in clause) for clause in head["clauses"]):
                return "sat"
        return "unsat"

    if op == "resolution_step":  # 75.7
        pivot = head["pivot"]
        merged = {(var, pol) for var, pol in head["c1"] + head["c2"] if var != pivot}
        return f"width={len(merged)}"

    if op == "ode_exp_poly_check":  # 76.1: p(x0)=0 forces y(x0)=C, so y'(x0)=C*p'(x0)
        c = _rat(head["C"])
        assert _horner(head["p_coeffs"], _rat(head["x0"])) == 0
        # Differentiate p here rather than reading p_prime_coeffs: this is the
        # independent recompute, so it must not borrow the payload's witness.
        return f"dy={_fs(c * _horner(_derivative(head['p_coeffs']), _rat(head['x0'])))}"

    if op == "ode_linear_ic":  # 76.2: y(x0)=q(x0)+C
        y0 = _horner(head["q_coeffs"], _rat(head["x0"])) + _rat(head["C"])
        return f"y0={_fs(y0)}"

    if op == "affine_recurrence_solution":  # 76.3
        alpha = Fraction(head["alpha_num"], head["alpha_den"])
        beta = Fraction(head["beta_num"], head["beta_den"])
        return f"L={_fs(beta / (1 - alpha))}"

    if op == "stability_1d":  # 76.4 / 76.5 / 76.8
        classes = []
        for point in head["equilibria"]:
            slope = _horner(_derivative(head["g_coeffs"]), _rat(point))
            classes.append("inconclusive" if slope == 0 else ("unstable" if slope > 0 else "stable"))
        if stage == "76.5":
            return "classes=" + ",".join(classes)
        eig = next((c for c in checks if c["op"] == "eigen_stability_gate"), None)
        if eig is not None:  # 76.4
            stable = all(_eig_real(value) < 0 for value in eig["eigs"])
            return f"classes={classes[0]},{classes[1]};sys={'stable' if stable else 'unstable'}"
        rec = next((c for c in checks if c["op"] == "affine_recurrence_solution"), None)
        if rec is not None:  # 76.8
            alpha = Fraction(rec["alpha_num"], rec["alpha_den"])
            beta = Fraction(rec["beta_num"], rec["beta_den"])
            return f"L={_fs(beta / (1 - alpha))};classes={classes[0]},{classes[1]}"
        return None

    if op == "matrix_power_2x2":  # 76.6
        m = [[_rat(v) for v in row] for row in head["m"]]
        vector = [_rat(v) for v in head["x0"]]
        for _ in range(int(head["t"])):
            vector = [m[0][0] * vector[0] + m[0][1] * vector[1],
                      m[1][0] * vector[0] + m[1][1] * vector[1]]
        return f"xt={_fs(vector[0])},{_fs(vector[1])}"

    if op == "logistic_closed_form":  # 76.7
        capacity, initial = _rat(head["K"]), _rat(head["P0"])
        return f"C={_fs((capacity - initial) / initial)}"

    if op == "round_half_up":  # 77.1 -- exact rational half-up, no Decimal
        return _round_half_up_rational(head)

    if op == "error_propagation_first_order":  # 77.2
        bound = abs(_rat(head["deriv_at_x"])) * _rat(head["dx_bound"])
        if head.get("rel_undefined"):
            return "rel_undefined"
        return f"rel={_fs(bound / abs(_rat(head['f_at_x'])))}"

    if op == "bisection_bracket" and stage == "77.3":
        if head.get("gate") is False:
            return "no_sign_change"
        lo, hi = (_rat(v) for v in head["brackets"][0])
        for _ in range(len(head["brackets"]) - 1):
            mid = (lo + hi) / 2
            if _horner(head["poly"], lo) * _horner(head["poly"], mid) < 0:
                hi = mid
            else:
                lo = mid
        return f"bracket={_fs(lo)}..{_fs(hi)}"

    if op == "newton_root_step":  # 77.4
        x0 = Fraction(head["x0_num"], head["x0_den"])
        slope = _horner(_derivative(head["poly"]), x0)
        if slope == 0:
            return "zero_derivative"
        return f"x1={_fs(x0 - _horner(head['poly'], x0) / slope)}"

    if op == "quadrature_trap_mid":  # 77.5
        lo, hi = _rat(head["lo"]), _rat(head["hi"])
        n = int(head["n"])
        h = (hi - lo) / n
        if head["rule"] == "trapezoid":
            total = (_horner(head["poly"], lo) + _horner(head["poly"], hi)) / 2
            total += sum(_horner(head["poly"], lo + index * h) for index in range(1, n))
        else:
            total = sum(_horner(head["poly"], lo + h / 2 + index * h) for index in range(n))
        return f"I={_fs(total * h)}"

    if op == "finite_difference":  # 77.6
        if head.get("undefined"):
            return "undefined"
        x, h = _rat(head["x"]), _rat(head["h"])
        poly, rule = head["poly"], head["rule"]
        if rule == "forward":
            value = (_horner(poly, x + h) - _horner(poly, x)) / h
        elif rule == "backward":
            value = (_horner(poly, x) - _horner(poly, x - h)) / h
        else:
            value = (_horner(poly, x + h) - _horner(poly, x - h)) / (2 * h)
        return f"D={_fs(value)}"

    if op == "condition_number_rel":  # 77.7
        x = _rat(head["x"])
        value = _horner(head["poly"], x)
        if value == 0:
            return "undefined"
        return f"kappa={_fs(abs(x * _horner(_derivative(head['poly']), x) / value))}"

    if op == "bisection_bracket" and stage == "77.8":  # assembly: answer is Newton's x1
        newton = next(c for c in checks if c["op"] == "newton_root_step")
        x0 = Fraction(newton["x0_num"], newton["x0_den"])
        slope = _horner(_derivative(newton["poly"]), x0)
        x1 = x0 - _horner(newton["poly"], x0) / slope
        tol = next(c for c in checks if c["op"] == "abs_diff_lt")
        assert abs(_rat(tol["a"]) - _rat(tol["b"])) < _rat(tol["tol"])
        return f"x1={_fs(x1)}"

    return None


def _eig_real(value) -> Fraction:
    if isinstance(value, list) and len(value) == 4:
        return Fraction(int(value[0]), int(value[1]))
    return _rat(value)


def _circuit_bit(check: dict, accepted: bool | None = None) -> int:
    inputs = dict(check["inputs"])
    if accepted is not None:
        assert inputs["acc"] == int(accepted), "dfa verdict disagrees with the circuit input"
    values: list[int] = []

    def resolve(ref):
        return inputs[ref] if isinstance(ref, str) else values[ref]

    for gate in check["gates"]:
        if gate[0] == "NOT":
            values.append(1 - resolve(gate[1]))
            continue
        left, right = resolve(gate[1]), resolve(gate[2])
        values.append({
            "AND": left & right, "OR": left | right, "XOR": left ^ right,
            "NAND": 1 - (left & right), "NOR": 1 - (left | right),
        }[gate[0]])
    return values[-1]


def _round_half_up_rational(check: dict) -> str:
    """ROUND_HALF_UP recomputed in exact rationals (Decimal-free by design)."""
    text = str(check["value"])
    integer_text, _, fraction_text = text.partition(".")
    scale = 10 ** len(fraction_text)
    value = Fraction(int(integer_text + (fraction_text or "0")) if fraction_text
                     else int(integer_text), scale if fraction_text else 1)
    places = int(check["places"])
    if check["mode"] == "dp":
        exponent = -places
    else:
        adjusted = math.floor(math.log10(value)) if value > 0 else 0
        # log10 on a float is a rounding hazard at exact powers of ten; correct it.
        while Fraction(10) ** (adjusted + 1) <= value:
            adjusted += 1
        while Fraction(10) ** adjusted > value:
            adjusted -= 1
        exponent = adjusted - places + 1
    quantum = Fraction(10) ** exponent
    units = value / quantum
    lower = units.numerator // units.denominator
    remainder = units - lower
    rounded = (lower + 1 if remainder >= Fraction(1, 2) else lower) * quantum
    digits = max(0, -exponent)
    scaled = rounded * 10**digits
    assert scaled.denominator == 1
    integral = int(scaled)
    if digits == 0:
        return str(integral)
    text = str(abs(integral)).rjust(digits + 1, "0")
    sign = "-" if integral < 0 else ""
    return f"{sign}{text[:-digits]}.{text[-digits:]}"


_COVERED = {
    "75.1", "75.2", "75.3", "75.4", "75.5", "75.6", "75.7", "75.8",
    "76.1", "76.2", "76.3", "76.4", "76.5", "76.6", "76.7", "76.8",
    "77.1", "77.2", "77.3", "77.4", "77.5", "77.6", "77.7", "77.8",
}


@pytest.mark.parametrize("root", _ROOTS)
def test_independent_recompute_matches_the_stage_answer(root):
    """A second implementation of each op reproduces ``problem.answer`` exactly."""
    mismatches = []
    covered_stages = set()
    for spec in breadth._specs_for_root(root):
        for seed in range(_DRAWS):
            _, answer, data = _draw(root, spec, seed)
            expected = _recompute(spec.stage, data["checks"])
            if expected is None:
                continue
            covered_stages.add(spec.stage)
            if expected != answer:
                mismatches.append((spec.stage, seed, answer, expected))
    assert not mismatches, mismatches[:5]
    assert covered_stages == {s for s in _COVERED if s.startswith(str(root))}


# ---------------------------------------------------------------------------
# 3. rendering must not perturb generation
# ---------------------------------------------------------------------------


def test_answers_are_unchanged_by_the_renderers():
    """Answers with renderers installed == answers with none (HEAD behaviour)."""
    with_renderers = {}
    for root, spec in _specs():
        for case in (spec.problem_type, "standard", "boundary", "reject", "zero", "wide", "one"):
            generator = GeneratorRegistry.get(spec.registry)
            for seed in range(64):
                problem = generator.generate(problem_type=case, _rng=random.Random(seed))
                with_renderers[(spec.stage, case, seed)] = problem.answer

    saved = {op: _RENDERERS.pop(op) for op in list(_C2_OPS) if op in _RENDERERS}
    try:
        for (stage, case, seed), answer in with_renderers.items():
            spec = next(s for _, s in _specs() if s.stage == stage)
            generator = GeneratorRegistry.get(spec.registry)
            problem = generator.generate(problem_type=case, _rng=random.Random(seed))
            assert problem.answer == answer, (stage, case, seed)
            assert render_checks(None) == ()
    finally:
        _RENDERERS.update(saved)
    assert set(_C2_OPS) <= set(_RENDERERS)


def test_renderers_do_not_mutate_the_checks_record():
    for root, spec in _specs():
        for seed in range(64):
            _, _, data = _draw(root, spec, seed)
            before = copy.deepcopy(data["checks"])
            render_checks(data["checks"])
            assert data["checks"] == before, spec.stage


# ---------------------------------------------------------------------------
# 4. training-sequence token budget
#
# `SyntheticMathDataset` RIGHT-truncates at seq_len=512 (datasets/synthetic.py
# :235). A trace over the ceiling loses its <|A|> region entirely, so the model
# never sees the answer and the stage emits MALFORMED_ANSWER_TAGS. The target
# is <= 400 tokens worst-case, measured on the real path: WordSpinner ->
# ProblemFormatter._format_structured -> StarCoder2 + the 17 olympiad special
# tokens, plus the EOS the dataset appends.
#
# Seven substages cannot meet 400 and the cause is NOT the derivation style --
# it is generator-side sizing, quantified in _OVER_BUDGET below. 75.8's
# *ceremony alone* (given: carries the whole DFA delta table plus the circuit
# netlist) is 400 tokens, so no derivation of any length fits. These are pinned
# at their measured worst case so they cannot silently get worse.
# ---------------------------------------------------------------------------

_BUDGET = 400

# stage -> (pinned worst case, what drives it; all are generator-side knobs)
_OVER_BUDGET = {
    "75.2": (490, "up to 8 subset transitions with 3-way unions"),
    "75.8": (515, "ceremony alone is 400 tok: given: holds delta table + netlist"),
    # 76.6/76.8 tightened 2026-07-25 (were 550/585): both were losing the
    # <|A|> answer block outright at seq_len=512 (measured 542/525 worst-case
    # over 60 draws, up to 12/40 draws on 76.8-shaped stages losing the
    # answer). Fixed by shrinking the INSTANCE, not the derivation -- see
    # verified_goal_breadth_c2.py comments at the 76.6/76.8 branches and
    # `_affine_recurrence_check`. Re-measured worst case (1000 draws):
    # 76.6=467, 76.8=482. Pinned with a small margin above that so a single
    # unlucky seed doesn't flake the suite; do not raise these back toward
    # the old values without re-checking scripts/audit_token_budget.py.
    "76.6": (480, "t up to 5, entries to |2|^5=32 (was t<=6, |3|^6)"),
    "76.8": (495, "stability(3 lines)+fixed-point(6 lines) ceremony, no derivation cut"),
    "77.3": (520, "halvings up to 5; denominators to 32, squares to 1024"),
    "77.5": (1110, "n up to 8 nodes x degree-3 integrand at fractional nodes"),
    # 77.6 re-pinned 2026-09-03: the evaluations carry a common-denominator
    # step and the quotient shows the reciprocal flip and the reduce (the live
    # run's misses were all in the fused sum). Instance keyed by shape to fit:
    # |x|<=2, cubics at integer/half steps one-sided and integer steps
    # centered. Worst 502 over 5000 draws; longest-trace + longest-question
    # bound 503. See verified_goal_breadth_c3.FD_H_DENOMS.
    "77.6": (510, "cubic one-sided at h=1/2 from |x|=2: two rational-point evals + flip"),
    "77.8": (625, "ceremony 304 tok; bisection + Newton + tolerance needs ~313"),
}
# over by <=25 on <=3 of 60 draws, except 74.4/74.10 (added 2026-07-25 after
# the 76.6/76.8 edge-count/instance-size cuts above -- these two were ALSO
# losing the answer block at 512 pre-fix, measured worst 456/403 post-fix
# over 1000 draws; see scripts/audit_token_budget.py --stages 74.4,74.10).
# 76.1 raised 400 -> 465 on 2026-07-31, deliberately, and this is the one entry
# here that bought MORE derivation rather than tolerating a bigger instance.
# The stage used to answer `y0=C` with `C=` printed in its own question -- a
# verbatim copy on every draw that no rewording could remove, because the op
# contract requires p(x0)=0 and hence y(x0)=C, making C the only rational value
# y takes anywhere in the family (D-15). The asked quantity moved one derivative
# along to y′(x0)=C·p′(x0), which costs two more `eval:` lines and a p built
# from roots so x0 can be nonzero. Worst case measured over 20,000 draws is 454
# against the REAL ceiling of 512 -- `scripts/audit_token_budget.py --stages
# 76.1 --samples 20000` reports 0 draws losing or clipping the answer block --
# and answer spread went 19 -> 92 distinct with a 5.6% mode. The quadratic-only
# variant was measured too (403 tokens, 58 answers) and still would not fit
# under 400, so this is not a case where shrinking the instance was available.
_TOLERATED = {"76.1": 465, "76.2": 410, "76.4": 410, "77.7": 425,
              "74.4": 410, "74.10": 465}


@pytest.mark.parametrize("seeds", [24])
def test_training_sequence_token_budget(seeds):
    transformers = pytest.importorskip("transformers")
    from olympiad_data.core.formatter import ProblemFormatter
    from olympiad_data.core.tokenizer import create_special_tokens_dict
    from olympiad_data.language import PHRASE_BANKS
    from olympiad_data.language.spinner import WordSpinner

    try:
        tokenizer = transformers.AutoTokenizer.from_pretrained("bigcode/starcoder2-15b")
    except Exception as exc:  # no cached tokenizer on this machine
        pytest.skip(f"StarCoder2 tokenizer unavailable: {exc}")
    tokenizer.add_special_tokens(create_special_tokens_dict())
    formatter = ProblemFormatter()
    spinner = WordSpinner(PHRASE_BANKS, seed=0)

    regressions = []
    for _, spec in _specs():
        generator = GeneratorRegistry.get(spec.registry)
        worst = 0
        for seed in range(seeds):
            problem = generator.generate(_rng=random.Random(seed))
            text = formatter.format(spinner.spin_problem(problem)).text
            # +1 for the EOS SyntheticMathDataset appends before truncating.
            worst = max(worst, len(tokenizer(text, add_special_tokens=False)["input_ids"]) + 1)
        ceiling = _OVER_BUDGET.get(spec.stage, (None,))[0] or _TOLERATED.get(spec.stage, _BUDGET)
        if worst > ceiling:
            regressions.append((spec.stage, worst, ceiling))
    assert not regressions, f"token budget regressions (stage, measured, ceiling): {regressions}"
