"""Stage 34.13-34.21: the proof-verb layer (`fix:`/`assume:`/`contra:`/`induct_on:`).

Covers the same failure class the repo already learned it needs a gate for
(``test_verified_goal_steps_coverage.py``): an op with no working renderer
silently contributes no derivation line, and the stage reverts to a magic jump
while still looking correct. This module's ops are emitted directly through
``Trace.atom()`` rather than looked up from a separate renderer registry, so
the analogous failure mode is different (an unregistered op raises immediately
-- see ``TestRendererCoverage`` below for what actually fails silently here:
a disabled PAYLOAD VALIDATOR, or a disabled CROSS-LINE coupling check).

Also covers: generation across many seeds, trace-shape determinism (the
detector in ``scripts/audit_trace_shape.py``), the answer-depth D1/D2 scan
from .agents/notes/archived/ai-notes/07-26-2026/Proof-Verb-Layer-Design/02-contradiction-assume-verbs.md §6, degeneracy
exclusion, and the token ceiling.
"""
from __future__ import annotations

import base64
import json
import random
from math import gcd

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.generators import proof_verbs
from olympiad_data.generators import trace_dsl
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_dsl import Trace, TraceError

STAGES = {
    "34.13": "forall_residue_image_34_13",
    "34.14": "forall_forward_difference_34_14",
    "34.15": "forall_order_of_power_34_15",
    "34.16": "induction_weak_closed_form_34_16",
    "34.17": "induction_strong_split_recurrence_34_17",
    "34.18": "induction_structural_tree_34_18",
    "34.19": "contradiction_qr_table_34_19",
    "34.20": "contradiction_valuation_parity_34_20",
    "34.21": "contradiction_erdos_gallai_34_21",
}

_STAGE_VERBS = {
    "34.13": ("fix", "case", "qed"),
    "34.14": ("fix", "qed"),
    "34.15": ("fix", "qed"),
    "34.16": ("induct_on", "base_case", "ind_hyp", "ind_step"),
    "34.17": ("induct_on", "base_case", "ind_hyp", "ind_step"),
    "34.18": ("induct_on", "base_case", "ind_hyp", "ind_step"),
    "34.19": ("assume", "contra", "qed"),
    "34.20": ("assume", "contra", "qed"),
    "34.21": ("assume", "contra", "qed"),
}


def _decode(problem) -> dict:
    raw = problem.cert_payload
    assert raw and raw.startswith("b64:")
    return json.loads(base64.urlsafe_b64decode(raw[4:]).decode("utf-8"))


def _ops(problem) -> list[str]:
    return [s.operation for s in problem.steps]


# ---------------------------------------------------------------------------
# Registration
# ---------------------------------------------------------------------------

class TestRegistration:
    @pytest.mark.parametrize("stage,name", list(STAGES.items()))
    def test_stage_registered_exactly_once(self, stage, name):
        names = GeneratorRegistry.for_stage(stage, instantiate=False)
        assert names == [name]


# ---------------------------------------------------------------------------
# Generation across many seeds
# ---------------------------------------------------------------------------

class TestGeneration:
    @pytest.mark.parametrize("stage,name", list(STAGES.items()))
    def test_generates_without_error(self, stage, name):
        gen = GeneratorRegistry.get(name)
        for seed in range(300):
            problem = gen.generate(_rng=random.Random(seed))
            assert problem.stage == stage
            assert problem.answer

    @pytest.mark.parametrize("stage,name", list(STAGES.items()))
    def test_declared_verbs_appear_in_every_trace(self, stage, name):
        """Coverage: the verb(s) this stage exists to teach must actually be
        emitted -- not merely registered as an op somewhere in trace_dsl."""
        gen = GeneratorRegistry.get(name)
        for seed in range(50):
            problem = gen.generate(_rng=random.Random(seed))
            ops = _ops(problem)
            for verb in _STAGE_VERBS[stage]:
                assert verb in ops, f"{stage} seed={seed}: missing {verb}: in {ops}"


# ---------------------------------------------------------------------------
# Renderer coverage -- the mutation this project's biggest recurring bug needs
# ---------------------------------------------------------------------------

class TestRendererCoverage:
    """Every op these stages rely on is emitted through `Trace.atom()` directly
    (no separate renderer-registry indirection like `verified_goal_steps.py`),
    so an UNREGISTERED op fails LOUDLY (`TraceError: unknown op`) rather than
    silently. The silent-failure surface here is different: (a) a payload
    validator that stops enforcing shape, and (b) the cross-line coupling
    checks in `Trace._validate_verb_layer`. Both are mutated below to PROVE
    they are load-bearing, matching the mutate/confirm-failure/revert
    discipline the design docs specify.
    """

    def test_disabling_contra_validator_lets_a_magic_jump_through(self, monkeypatch):
        # A `contra:` line MUST derive bottom (⊥) and mark the clash (✗). If
        # the validator is disabled, a bare restatement with no derivation
        # (the magic-jump shape) is silently accepted.
        monkeypatch.setitem(trace_dsl._OPS, "contra", trace_dsl._no_constraint)
        t = (
            Trace("q", max_lines=16)
            .given("x=1")
            .goal("¬(x=2)")
        )
        t.route("contradiction(x)")
        t.atom("assume", "H⊢ x=2")
        t.atom("contra", "H⊢ x=2 → x=2")  # restatement, no ⊥/✗ derived -- a magic jump
        t.qed("¬H ✓")
        t.answer("1")
        steps = t.build()  # must NOT raise while the validator is disabled
        assert any(s.operation == "contra" for s in steps)

        # Revert and confirm the SAME malformed payload is now rejected.
        monkeypatch.undo()
        with pytest.raises(TraceError, match="⊥"):
            (
                Trace("q", max_lines=16)
                .given("x=1")
                .goal("¬(x=2)")
                .route("contradiction(x)")
                .atom("assume", "H⊢ x=2")
                .atom("contra", "H⊢ x=2 → x=2")
                .qed("¬H ✓")
                .answer("1")
                .build()
            )

    def test_disabling_fix_validator_lets_a_finite_domain_through(self, monkeypatch):
        # `fix:` over a finite domain is the anti-ceremony gate (doc 04 §2.2):
        # without it a 34.8-shaped enumeration could wear the `fix:` verb.
        monkeypatch.setitem(trace_dsl._OPS, "fix", trace_dsl._no_constraint)
        steps = (
            Trace("q", max_lines=10)
            .given("x=1")
            .goal("g")
            .atom("fix", "x∈ℤ_5")  # finite domain -- must be rejected normally
            .qed("fix(x) → ∀x∈ℤ_5: g")
            .answer("1")
            .build()
        )
        assert any(s.operation == "fix" for s in steps)

        monkeypatch.undo()
        with pytest.raises(TraceError, match="finite"):
            (
                Trace("q", max_lines=10)
                .given("x=1")
                .goal("g")
                .atom("fix", "x∈ℤ_5")
                .qed("fix(x) → ∀x∈ℤ_5: g")
                .answer("1")
                .build()
            )

    def test_disabling_cross_line_scope_check_lets_orphan_assume_through(self, monkeypatch):
        # `assume:` with no matching `contra:` is exactly "the derivation was
        # computed and then discarded" in miniature -- the scope never closes.
        # `_validate_verb_layer` is the ONLY thing catching it; remove it and
        # the malformed trace silently builds.
        monkeypatch.setattr(Trace, "_validate_verb_layer", lambda self, lines: None)
        steps = (
            Trace("q", max_lines=10)
            .given("x=1")
            .goal("¬(x=2)")
            .route("contradiction(x)")
            .atom("assume", "H⊢ x=2")
            .qed("¬H ✓")  # no contra: at all
            .answer("1")
            .build()
        )
        assert any(s.operation == "assume" for s in steps)

        monkeypatch.undo()
        with pytest.raises(TraceError, match="contra"):
            (
                Trace("q", max_lines=10)
                .given("x=1")
                .goal("¬(x=2)")
                .route("contradiction(x)")
                .atom("assume", "H⊢ x=2")
                .qed("¬H ✓")
                .answer("1")
                .build()
            )

    @pytest.mark.parametrize("stage,name", list(STAGES.items()))
    def test_op_unregistration_fails_loudly_not_silently(self, stage, name, monkeypatch):
        """If any op this stage emits were ever unregistered, `Trace.atom`
        raises immediately (`unknown op`) instead of emitting an empty line --
        the structural reason a `verified_goal_steps`-shaped silent-magic-jump
        regression cannot happen THROUGH THIS PATH. Proven by literally
        deleting one op's registration and generating."""
        gen = GeneratorRegistry.get(name)
        problem = gen.generate(_rng=random.Random(0))
        ops_used = {s.operation for s in problem.steps}
        target = next(v for v in _STAGE_VERBS[stage] if v in ops_used)
        monkeypatch.delitem(trace_dsl._OPS, target)
        with pytest.raises(TraceError, match="unknown op"):
            gen.generate(_rng=random.Random(0))


# ---------------------------------------------------------------------------
# Trace-shape determinism (the pretraining contract's hard half)
# ---------------------------------------------------------------------------

class TestTraceShapeDeterminism:
    """Same question -> same verb sequence, every time. Mirrors
    `scripts/audit_trace_shape.py`'s Tier-1 test, run in-process."""

    @pytest.mark.parametrize("stage,name", list(STAGES.items()))
    def test_no_tier1_violation(self, stage, name):
        gen = GeneratorRegistry.get(name)
        by_question: dict[str, set[tuple[str, ...]]] = {}
        for seed in range(500):
            problem = gen.generate(_rng=random.Random(seed))
            shape = tuple(_ops(problem))
            by_question.setdefault(problem.question_template, set()).add(shape)
        violations = {q: s for q, s in by_question.items() if len(s) > 1}
        assert not violations, (
            f"{stage}: identical question produced different trace shapes: "
            f"{list(violations.items())[:2]}"
        )


# ---------------------------------------------------------------------------
# Degeneracy exclusion (per-stage instance constraints)
# ---------------------------------------------------------------------------

class TestDegeneracyExclusion:
    def test_34_16_excludes_a_equals_d_and_d_zero(self):
        gen = GeneratorRegistry.get(STAGES["34.16"])
        for seed in range(1000):
            problem = gen.generate(_rng=random.Random(seed))
            data = _decode(problem)
            assert data["a"] != data["d"]
            assert data["d"] != 0

    def test_34_15_excludes_coprime_k_d(self):
        gen = GeneratorRegistry.get(STAGES["34.15"])
        for seed in range(500):
            problem = gen.generate(_rng=random.Random(seed))
            data = _decode(problem)
            assert gcd(data["k"], data["d"]) > 1

    def test_34_21_excludes_non_violating_sequences(self):
        gen = GeneratorRegistry.get(STAGES["34.21"])
        for seed in range(500):
            problem = gen.generate(_rng=random.Random(seed))
            data = _decode(problem)
            seq = sorted(data["seq"], reverse=True)
            d1, d2, *tail = seq
            r_val = 2 + sum(min(x, 2) for x in tail)
            assert d1 + d2 - r_val >= 1

    def test_34_19_target_is_a_genuine_non_residue(self):
        gen = GeneratorRegistry.get(STAGES["34.19"])
        for seed in range(500):
            problem = gen.generate(_rng=random.Random(seed))
            data = _decode(problem)
            m, t = data["m"], data["t"]
            residues = {(x * x) % m for x in range(m)}
            assert t not in residues


# ---------------------------------------------------------------------------
# Answer depth: D1 shortcut scan + D2 collision-operand (doc 02 §6)
# ---------------------------------------------------------------------------

class TestAnswerDepth:
    """Every stage with a scalar/composite answer must fail (< 50%) the
    single-fixed-expression shortcut scan; every contradiction stage's answer
    must sit on the `contra:` line (D2)."""

    def test_34_15_shortcut_under_50pct(self):
        gen = GeneratorRegistry.get(STAGES["34.15"])
        hits = {"k": 0, "d": 0, "k_mod_d": 0, "k_div_d": 0}
        total = 400
        for seed in range(total):
            problem = gen.generate(_rng=random.Random(seed))
            data = _decode(problem)
            k, d = data["k"], data["d"]
            g = gcd(k, d)
            answer = problem.answer
            hits["k"] += (f"ord={k};gcd={g}" == answer)
            hits["d"] += (f"ord={d};gcd={g}" == answer)
            hits["k_mod_d"] += (f"ord={k % d};gcd={g}" == answer)
            hits["k_div_d"] += (f"ord={k // d};gcd={g}" == answer)
        assert max(hits.values()) / total < 0.5, hits

    def test_34_20_shortcut_under_50pct(self):
        gen = GeneratorRegistry.get(STAGES["34.20"])
        hits = {str(c): 0 for c in (3, 5, 7, 9)}
        total = 400
        for seed in range(total):
            problem = gen.generate(_rng=random.Random(seed))
            for c in (3, 5, 7, 9):
                hits[str(c)] += (str(c) == problem.answer)
        assert max(hits.values()) / total < 0.5, hits

    def test_34_21_shortcut_under_50pct(self):
        gen = GeneratorRegistry.get(STAGES["34.21"])
        hits = {"max-2": 0, "max-1": 0}
        total = 400
        for seed in range(total):
            problem = gen.generate(_rng=random.Random(seed))
            data = _decode(problem)
            m = max(data["seq"])
            hits["max-2"] += (str(m - 2) == problem.answer)
            hits["max-1"] += (str(m - 1) == problem.answer)
        assert max(hits.values()) / total < 0.5, hits

    @pytest.mark.parametrize("stage", ("34.19", "34.20", "34.21"))
    def test_d2_answer_on_contra_line(self, stage):
        gen = GeneratorRegistry.get(STAGES[stage])
        for seed in range(300):
            problem = gen.generate(_rng=random.Random(seed))
            contra_line = next(s.content for s in problem.steps if s.operation == "contra")
            assert str(problem.answer) in contra_line, (
                f"{stage} seed={seed}: answer not on contra: line -- the "
                f"collision is not the causal bottleneck"
            )


# ---------------------------------------------------------------------------
# Token ceiling
# ---------------------------------------------------------------------------

class TestTokenCeiling:
    """Real ProblemFormatter + WordSpinner + StarCoder2 tokenizer, matching
    `scripts/audit_token_budget.py`'s methodology. Marked slow (loads a real
    tokenizer) -- skipped if transformers/the tokenizer cache is unavailable.
    """

    @pytest.mark.parametrize("stage,name", list(STAGES.items()))
    def test_under_ceiling(self, stage, name):
        transformers = pytest.importorskip("transformers")
        from olympiad_data.core.formatter import ProblemFormatter
        from olympiad_data.core.tokenizer import create_special_tokens_dict
        from olympiad_data.language import PHRASE_BANKS
        from olympiad_data.language.spinner import WordSpinner

        try:
            tok = transformers.AutoTokenizer.from_pretrained("bigcode/starcoder2-15b")
        except Exception:
            pytest.skip("tokenizer not cached locally")
        tok.add_special_tokens(create_special_tokens_dict())
        formatter = ProblemFormatter()
        spinner = WordSpinner(PHRASE_BANKS, seed=0)
        gen = GeneratorRegistry.get(name)
        worst = 0
        for seed in range(120):
            problem = gen.generate(_rng=random.Random(seed))
            text = formatter.format(spinner.spin_problem(problem)).text
            ids = tok(text, add_special_tokens=False)["input_ids"]
            worst = max(worst, len(ids) + 1)
        assert worst <= 512, f"{stage}: worst-case {worst} tokens over the 512 ceiling"
