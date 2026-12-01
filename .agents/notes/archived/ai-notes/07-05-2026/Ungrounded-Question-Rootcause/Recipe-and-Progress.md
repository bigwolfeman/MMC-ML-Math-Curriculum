# Ungrounded-Question Root Cause — Fix Recipe, Harness, Progress — 2026-07-05

## The bug (root cause)
The "meta" stages (strategy/formalization/assembly/verifier band, ~stages 12.9–40)
build the `question_template` from **generic prose** that never states the problem's
data. The data lives only in the trace `given:` line / base64 payload. The model
cannot recompute the answer from the question → un-learnable (guessable / frozen).
Clean reference: `rounded_closure.py` (`_object_surface` always threads `{surface}`
into the question).

## Objective gate (harness)
`scratchpad/groundedness.py` (session scratchpad). For a stage: generate N=40 samples,
reduce each spun question to a DATA SIGNATURE (`$...$` spans, `{}/[]/()` groups,
`token=value`, numbers). A stage is **BROKEN** if:
- `max_collision >= 3` (same question-data → different answers = guessable), OR
- `empty_sig_frac > 0.5` (question carries no data = generic prose).
Validated against known clean (algebra 5.8.x, geometry 9/10/11/21, rounded_closure)
and known broken (31/34/35/38/39, 30.4/6, 18/19/20/23). Run:
`PYTHONPATH=src ./.venv/bin/python scratchpad/groundedness.py`  (writes broken_stages.json).
Definitive count at start: **293 BROKEN / 848**.

## The fix recipe (proven on 31/34/35 — probability_stats.py is the reference diff)
For each affected file/family:
1. **Render a surface** of the builder's input `data` dict, BRACE-FREE (`{` collides
   with the trace-DSL slot marker → the trace validator rejects it). Dicts render with
   parens: `_fmt_val` → `(k:v,...)`; lists `[...]`; else `str`.
   `_render_surface(data)` = `"; ".join(f"{k}={_fmt_val(v)}" for k,v in data.items() if k!="family")`.
2. **Thread the surface into EVERY question variant** (only phrasing varies; the data is
   always present). Do NOT put the ANSWER in the question — only the givens.
3. **Ground the trace `given:` step** with the same surface (SNR + consistency).
4. **Restore diversity**: where a stage has dead per-case branches (only "standard"
   ever fires because callers pass `problem_type=None`), change
   `selected = problem_type or self._spec.problem_type`
   → `selected = problem_type or rng.choice(list(self.problem_types))`.
   Tests that relied on `None`→base must pin the base case explicitly
   (`generator.problem_types[0]`), e.g. test_stage31_34_35_domain_oracles `_problem`.

## Gates every fix MUST pass (No-Theater)
- Harness: 0 broken for the file's stages.
- Answer NOT verbatim in question (no trivial-disclosure cheating).
- `pytest tests/generators tests/certification tests/data -q` stays green
  (these stages have oracle + trace-shape + high-SNR-DSL tests that break on
  brace-in-trace, lost diversity, or None→base contract changes).

## Progress
- ✅ DONE + verified: **31.x, 34.x, 35.x** (probability_stats.py, boolean_logic.py,
  discrete_structures.py) — 40 generators. Harness 0 broken; 522 tests pass.
- ✅ DONE + verified: **29.x, 32.x, 33.x, 36.x, 37.x** (formal_bridge.py,
  linear_algebra.py, calculus_foundations.py, ml_math_bridge.py) — 59 generators.
  linear_algebra/calculus_foundations/ml_math_bridge all shared the same `_question`
  shape as probability_stats.py: threaded a `surface` (the builder's `given` line
  minus the `"given: "` prefix) into every template variant, and activated the dead
  per-case branches (`selected = problem_type or rng.choice(list(self.problem_types))`).
  Had to keep only ONE template ending in bare `{surface}.` (the rest end in a fixed
  non-data tail) — putting data at the very end in most variants collapsed the
  suffix-diversity test when case data repeated (edge/singular often share matrices).
  formal_bridge.py (29.x) has no dead branches (`problem_types` is a singleton) and a
  constant hash-pinned answer per stage ("kernel checked") — just threaded
  `formal_id`/`theorem`/`statement` into `_artifact_question` so the question isn't
  pure prose. Fixed one exposed test coupling:
  `test_ml_math_oracle_refutes_tampered_confusion_metric` used an unpinned seed that,
  post-diversity-fix, sometimes landed on the "deterministic" confusion-matrix case
  whose real answer coincidentally equals the test's "tampered" answer — pinned
  `problem_type=generator.problem_types[0]` (same pattern as
  `test_stage31_34_35_domain_oracles._problem`).
  Harness: 53→0 broken (59/59 clean). Full suite: 1698 passed, 6 skipped, 2 xpassed,
  0 failed.
- Also earlier this session (separate guessable-trace bug): 5.10.3, 5.10.1, 6.19.2,
  6.14.2/3, 6.6.3 fixed + verified. See [[trace-guessability-stage5-6]].

## Remaining BROKEN families (from broken_stages.json)
- abstract_algebra groups.py(38)/rings.py(39)/assembly.py(40): `_spin_question` /
  `_question_from_case` REPLACES the (grounded) built question with generic variants
  5–7/8 of the time. Fix: make every variant embed the original `question`/`prompt`.
- formalization_bridge.py(18) + mixed_assembly.py(19): `_question` template pools omit
  params (many templates lack `{a}`/`{dx}`/etc.) + `_proof_shape_step` rng coin-flip.
  Fix: every template interpolates the data; make `_proof_shape_step` deterministic.
- olympiad_capstone.py(17.8–24): `_leaf_question` param-free + `_proof_shape_step` +
  hidden dx/dy/vertices (18.13/24.6 answer-flips). 
- imo_lite_stage30.py(30): `_stage30_question` fixed sentence — thread numeric kwargs.
- olympiad_expansion.py(12.9–22): `_ineq_builder` lane leak + 12.10/12.13 hidden r/n +
  stage22 group-2 `slope=a or 1`.
- combinatorics strategy.py(15.1-9) + deep_strategy.py(15.10-20.15): generic templates +
  shadow-var caps (min(n,..) while raw n shown) + lane coin-flip.
- number_theory advanced_strategy.py(16) + theorem_families.py(16.9-23): 16.18/23.3/23.7/
  23.10/23.12 generic `_question` no-kwargs.
- scattered: 12.8 (target not stated), 14.x FE, 6.19.1.

NOTE the diversity sub-issue (dead case branches → distinct_ans low) is separate from
guessability; the recipe step 4 addresses it where the case machinery exists.
