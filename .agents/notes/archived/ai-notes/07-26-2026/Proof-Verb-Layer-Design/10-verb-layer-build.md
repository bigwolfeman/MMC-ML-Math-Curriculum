# 10 — Verb-layer build: what shipped

**Date:** 2026-07-26. Author: VerbLayerBuild. Implements docs 02 (Revision 2),
03, and 04 as NEW stages 34.13-34.21. Nothing behind the 32.5 rollback
frontier was touched (band 26, 18.6, 23.7, 25.x remain frozen and untouched).

## Stage map (all NEW, all verified free before claiming)

| stage | family | design source |
|---|---|---|
| 34.13 | `fix:` residue image over Z (case-split discharge) | doc 04 §5.1 |
| 34.14 | `fix:` forward difference over Z (no case split) | doc 04 §5.2 |
| 34.15 | `fix:` order of a power in an arbitrary group | doc 04 §5.3, moved off "38.14" (taken by `abstract_group_38_14`) |
| 34.16 | weak induction, closed-form certification | doc 03 §3.1 |
| 34.17 | strong induction, split recurrence | doc 03 §3.2 |
| 34.18 | structural induction, recursive tree function | doc 03 §3.3 |
| 34.19 | contradiction: QR-table refutation (Stage A) | doc 02 §4 |
| 34.20 | contradiction: p-adic valuation parity (Stage B') | doc 02 §4 |
| 34.21 | contradiction: Erdos-Gallai deficit (Stage C') | doc 02 §4 |

## Files

- `src/olympiad_data/generators/proof_verbs.py` — all 9 generators (new file).
- `src/olympiad_data/generators/trace_dsl.py` — additive: registers
  `assume`/`contra`/`fix`/`induct_on`/`base_case`/`ind_hyp`/`ind_step` via
  `register_op`, plus `Trace._validate_verb_layer` (called once from
  `build()`), which enforces the cross-line coupling the docs specify:
  assume/contra pairing + `H⊢` span + `route: contradiction(...)`;
  fix/qed discharge match + purity (no numeral pinning of the fixed var) +
  residue-completeness for `case:` inside a `fix:` scope; induct_on ordering.
  Fires ONLY when a trace emits these ops — the other 1088 pre-existing
  stages are unaffected (confirmed: `test_trace_dsl.py` 16/16 still pass).
- `src/olympiad_data/traces/strategy.py` — **not originally in scope, required**.
  A SECOND, independent op whitelist (`STRATEGY_DSL_PREFIXES`) gates
  certification via `verify_strategy_trace`; without adding the 7 new
  prefixes there, every stage certified at C0 regardless of correctness
  (`trace_report.valid` was always False). Added additively, same comment
  style as the existing "Canonical trace_dsl.py core ops" block.
- `src/olympiad_data/certification/oracles/proof_verbs.py` — new oracle
  module, one handler per family, all recomputing from `cert_payload`
  (never from `problem.answer`, never from the rendered trace text).
  Registered in `certification/oracles/__init__.py`'s `run_domain_oracles`
  import list.
- `src/olympiad_data/curriculum/stages.py` — 9 new `_add_olympiad_substage`
  calls (explicit `min_steps`/`max_steps`, not the 8/12 default used by the
  surrounding loop, since these traces run 10-19 lines).
- `configs/runs/stage29_40_post_imo_bundled.yaml` — new
  `bundle.34.proof_verbs` schedule entry (34.13-34.21); `bundle.34.boolean_logic`
  (the other agent's stages) untouched.
- `tests/generators/test_proof_verbs.py` (67 tests), `tests/certification/test_proof_verbs_oracles.py`
  (7 tests), plus 9 entries added to `tests/generators/test_token_budget_repair.py`'s
  `REPAIRED` list (permanent ceiling regression gate).

## Verification, with the commands that produced the numbers

1. **Generation, 500 seeds/stage, 0 errors** across all 9 —
   `PYTHONPATH=src ./.venv/bin/python -c "..."` (ad hoc loop over
   `GeneratorRegistry.get(name).generate(_rng=random.Random(seed))`).

2. **Trace-shape determinism** —
   `PYTHONPATH=src ./.venv/bin/python scripts/audit_trace_shape.py --stages 34.13 ... 34.21 --draws 400 --tier2`
   → **0 Tier-1 violations across all 9, 400 draws each.** Tier-2 (legal,
   data-forced) flags on 34.13 (case count = stated modulus `m`) and 34.20
   (division-step count = `v_p(N)`, itself a function of the stated `N`,`p`)
   — both are the documented "branch forced by stated data" pattern, not
   defects.

3. **Token budget** — `scripts/audit_token_budget.py --stages 34.13,...,34.21 --samples 300`
   → **0 over the 512 ceiling.** Worst-of-300: 34.17=500, 34.18=500,
   34.16=488, 34.20=475, 34.13=459, 34.14=430, 34.19=401, 34.15=362,
   34.21=317. 34.17/34.18 needed instance narrowing during the build (a=2-9→2-6
   and N=6-14→6-9 for 34.17; leaves=4-7→4-5 for 34.18) — the fixed
   per-stage trace skeleton (repeated `(k+1-j)` subexpressions, or the
   printed tree term) sits within ~12 tokens of the ceiling regardless of
   instance size, so headroom there is real but thin. Re-verified stable
   at 800 draws.

4. **Leak + answer distribution** (400 draws, scratchpad `d1d2_scan.py`):

   | stage | leak (naive substring) | distinct | modal |
   |---|---|---|---|
   | 34.13 | 0.0% | 28 | 10.2% |
   | 34.14 | 0.0% | 338 | 1.0% |
   | 34.15 | 0.0% | 50 | 5.5% |
   | 34.16 | 0.0% | 219 | 2.0% |
   | 34.17 | 0.0% | 20 | 6.5% |
   | 34.18 | 0.0% | 59 | 4.2% |
   | 34.19 | 0.0% | 7 | 22.2% |
   | 34.20 | 61.5% naive / **22.8% boundary-aware** | 4 | 28.7% |
   | 34.21 | 82.0% naive / boundary-aware (unchanged) | 5 | 35.2% |

   34.20/34.21's naive substring "leak" is the documented 26.1 false-positive
   pattern: a small answer (v∈{3,5,7,9}, deficit g∈{1..5}) coincidentally
   equals a digit that is genuinely printed elsewhere (p, or one of the 5
   printed degrees) — not a copy mechanism. A boundary-aware check
   (`(?<!\d)answer(?!\d)`, so the answer can't be a substring of a longer
   printed number) drops 34.20 to 22.8%, explained almost exactly by
   `P(p==v)` under independent draws (~19% expected). 34.21 stays at 82%
   because the printed 5-degree list and the deficit range genuinely overlap
   in value range — but the D1 scan (below) confirms no FIXED expression
   exploits this, which is the test that actually matters.

5. **D1 shortcut scan** (400 draws, skill-op depth ≤2 over question data):

   | stage | best shortcut | rate |
   |---|---|---|
   | 34.13, 34.14, 34.19 | scalar bank inapplicable (set/polynomial-valued) | — |
   | 34.15 | `k // d` | 41.0% |
   | 34.20 | constant `5` | 28.7% |
   | 34.21 | `max(seq)-2` | 38.8% (was 62.5% before a redesign, see below) |
   | 34.16 | evaluate the GIVEN closed form at N | **100%** |
   | 34.17 | evaluate the GIVEN closed form at N | **100%** |
   | 34.18 | evaluate the GIVEN closed form at N (needs parsing L(t0)) | **100%** |

   **34.19/34.20/34.21 D2 (answer on the `contra:` line): 100%/100%/100%**,
   every draw — the collision is the causal bottleneck, matching doc 02's bar.

## Two real bugs found and fixed during the build (not in the design docs)

1. **34.21's original draw space failed D1 at 62.5%** (`max(seq)-2`
   predicted the deficit over the 50% bar). Root cause: drawing tail
   entries `<= d2` structurally pinned `d1 ≈ max(seq)`, correlating the
   deficit with the printed maximum. Fix: draw all 5 degrees independently
   in `[0,4]`, sort after the fact, reject non-violating draws. This is a
   genuine redesign, not a cosmetic tweak — re-verified at 38.8%.
2. **34.14 had a real formatting bug, not just a display quirk**: `_pt(0)`
   returns `""`, which is safe for a bare constant term but leaves a
   dangling unit (e.g. a stray `n²` with an implied coefficient of 1 it does
   not have) when the coefficient of a *variable* term is zero. This
   REFUTED 12/150 draws at certification (the oracle's independent sympy
   recomputation disagreed with the malformed string). Fixed with a proper
   `_terms()` helper that skips a zero-coefficient term wholesale
   (coefficient AND unit together); the same convention is mirrored in the
   oracle's `_render_terms()` so both sides agree by construction.

## Certification

`build_certification_report(problem, policy="olympiad_certified")` over 80
seeds/stage → **C2_PROOF_LEAF, 720/720 accepted, 0 failures.**
Corrupted-answer refutation, one seed/stage → **9/9 REFUTED**
(`tests/certification/test_proof_verbs_oracles.py::TestOracleRefutesCorruption`).
Additional targeted refutation tests: a non-violating Erdos-Gallai sequence,
an even p-adic valuation, a genuine QR residue claimed as the non-residue
target — all correctly refuted (the oracle checks the MATHEMATICAL CLAIM, not
just that the arithmetic parses).

34.17's oracle independently verifies the split-recurrence identity
`T(j)+T(m-j)+2a*j*(m-j) == a*m^2` as an exact **symbolic** 2-variable
polynomial identity (sympy) for ALL `(j,m)` — this is the genuine
strong-induction obligation doc 03 §2.6 flagged that `descent.py`'s existing
oracle does NOT check (it only verifies the weak-form step identity
`F(k)+inc(k)==F(k+1)`). 34.16/34.17 additionally get a bonus independent
VERIFIED check from `descent.py`'s own `prove_leaf: ... induction_skeleton`
dispatch (their `closed_form`/`step_increment` fields are real and pass its
polynomial-identity check) — confirmed the merged report still REFUTES a
corrupted answer even with that extra VERIFIED check present
(`build_certification_report` correctly treats any REFUTED check as
decisive).

34.18 deliberately does NOT rely on `descent.py`'s `kind=structural` leaf
dispatch: its constructor-coverage step-line search hardcodes the OLD
raw-DSL prefixes (`case:`/`rewrite:`/`substitute:`/`claim:`), which do not
match this project's `rw:`/`ind_step:` naming, and would have spuriously
REFUTED (constructor coverage step not found) despite a perfectly good
trace. Uses a distinct label (`structural_coverage`, not `induction_skeleton`)
so `descent.py` never dispatches on it at all; my own oracle recomputes
`h(t0)` by direct structural recursion (not the closed form) and
cross-checks the two independently.

## Renderer-coverage gate (adapted to this architecture)

Ops here are emitted directly via `Trace.atom()`, not looked up from a
separate renderer registry like `verified_goal_steps.py` — so an
*unregistered* op fails LOUDLY (`TraceError: unknown op`) rather than
silently. `tests/generators/test_proof_verbs.py::TestRendererCoverage` proves
the actual silent-failure surfaces that exist instead:

- Disabling the `contra:` payload validator lets a magic-jump restatement
  (no `⊥`/`✗`) through; reverting rejects it again. **Ran manually as a
  literal source mutation too** (commented out 34.19's `contra:` `.atom()`
  call, confirmed `TraceError: exactly one contra: line is required, found 0`
  on generation AND in the test suite, then reverted and re-confirmed
  67/67 tests pass again) — not just the self-reverting `monkeypatch`
  version in the committed suite.
- Disabling the `fix:` validator lets a finite-domain claim (`ℤ_5`) through
  wearing the `∀`-intro verb — the anti-ceremony gate doc 04 calls "the most
  important line in the validator."
- Disabling `_validate_verb_layer` entirely lets an `assume:` with no
  matching `contra:` build — the scope never closes, which is the verb-layer
  analog of "computed then discarded."
- For every stage, deleting one of its actually-used ops from `trace_dsl._OPS`
  makes generation raise `unknown op` rather than emit nothing.

## What was NOT built / left as a named limitation

- **34.16/34.17/34.18 fail doc 02's certificate-depth (D1) bar at 100%.**
  This is doc 03's own deliberate design (state the closed form as
  technique-disclosure, ask for the computed value — matches the standing
  CLAUDE.md contract "naming the technique is correct, stating the result is
  a leak"), NOT an oversight, but it does not survive the stricter bar doc 02
  built specifically for contradiction certificates. The two mechanisms are
  different: a contradiction stage's entire mathematical content lives in the
  bypassable `H⊢` scope, so a shallow answer makes that content pedagogically
  inert; an induction stage's `induct_on:`/`base_case:`/`ind_hyp:`/`ind_step:`
  lines carry their own 1x trace-loss signal (they teach the tactic
  vocabulary) independent of whether the FINAL scalar answer is shortcut-
  reachable. I believe this distinction is real, but it is an inference, not
  a measured training result — flagging it for the maintainer's call rather than
  either hiding the 100% or unilaterally redesigning doc 03's stages to
  remove the closed form from the question (which would break trace-shape
  determinism far worse, per the contract's other half).
- **descent.py's own strong-induction gap is not "fixed"** in the sense of
  making it check the split-recurrence identity — it still only checks the
  weak-form identity, which happens to hold for 34.17's closed form too (it's
  a true fact) but is not what argues FOR the answer via strong induction.
  My own oracle carries the real obligation instead; I did not modify
  `descent.py` (out of my file-ownership scope and unnecessary).
- **The `bij:` promotion, `inv:`/`wit:`/`qed:` promotion-don't-invent items
  from doc 01 §2 were not touched** — out of scope for this task (docs 02/03/04
  only).
- **Not verified:** WordSpinner interaction beyond the `_pick()`-level
  template variety I built (3-4 phrasings per stage); no `{{SLOT}}` spin
  markers are used since the shape-determining disclosures (method, modulus,
  which recurrence) must stay fixed and the surface variety comes from
  template choice, matching doc 04's own template style. Token-budget
  measurements DO route through the real `WordSpinner` (not bypassed), so
  this is measured, not assumed, for the ceiling; it is NOT independently
  verified for naturalness/grammaticality across all spun surfaces.
- **Not verified:** any training-dynamics claim (does the verb layer actually
  improve `gen_em` on a real run). Everything above is a data-property
  measurement, per the project's standing caveat that these are inferences
  from the training objective, not measured ablations.
- **Not run:** `scripts/certify_stage_samples.py` (used `build_certification_report`
  directly instead, which exercises the identical certification path).

## Full-suite result

`PYTHONPATH=src ./.venv/bin/python -m pytest tests/ -q` →
**3560 passed, 6 skipped, 1 xfailed, 2 xpassed, 4 failed.** Of the 4
failures: 3 are the pre-existing `tests/vocab/test_runtime_vocab_resolver.py`
failures named in the task brief (unrelated to this work); the 4th
(`tests/models/test_morph_seed.py::TestGPUSmoke::test_seed_dims_forward_backward_cuda`)
is a CUDA out-of-memory error, reproduced in isolation, entirely unrelated to
this module (GPU resource contention on the shared machine, not a code
defect) — confirmed by re-running that single test in isolation and reading
the traceback (`torch.AcceleratorError: CUDA error: out of memory`).

## Not committed

Per instructions, nothing was committed. `git status` will show the new/
modified files listed above.
