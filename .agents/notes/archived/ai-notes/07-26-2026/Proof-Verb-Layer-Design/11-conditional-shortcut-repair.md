# Conditional-shortcut repair: 37.2, 46.2, 63.2 (2026-07-26)

## The methodological point

A GLOBAL best-constant-guess scan (best single answer across all draws
pooled) averages subgroups together and can hide a shortcut that only shows
up inside one. A CONDITIONAL scan — bucket by something a model can read off
the question (skeleton with numerals masked, a printed tuple/set length) and
measure the modal share inside each bucket — catches it. All three stages
below had already cleared a global scan and failed a conditional one.

Bar: worst conditional slice < 50%, measured over >= 2000 draws with slices
>= 30 draws, conditioned on skeleton AND any other model-readable feature.

## 37.2 — cross-entropy over an exact dyadic distribution (`ml_math_bridge.py`)

**Mechanism (fully diagnosed).** `_dyadic(rng, n)` builds a complete dyadic
partition of 1 via stick-breaking. For `n<=3` the achievable multiset of
probabilities is not merely *likely* to repeat — it is the UNIQUE exact
solution to the Kraft equality at that size:

- `n=2`: only `{1/2,1/2}` sums to 1 in powers of two. **Every** non-edge n=2
  draw has CE=1, unconditionally (a theorem, not sampling variance).
- `n=3`: only `{1/2,1/4,1/4}`. Label lands on the 1/4 entry 2/3 of the time
  → CE=2 at 66.7% (theoretical), 56.5% measured (blended with the edge lane).
- `n=4`: exactly two tree shapes exist (`{1/4}×4` or `{1/2,1/4,1/8,1/8}`).
  Modal share 49.8% (200k-trial sim) — inside conditional-scan noise, not a
  safe margin.

Printed tuple length is trivially countable, so it predicted the
cross-entropy answer with near-zero computation: worst measured slice 90.8%.

**Fix.** Moved the floor: `n = rng.randint(2, 4)` → `n = rng.randint(5, 9)`.
Simulated (200k trials/point) modal share at n=5..9: 40/39/36/32/30% — safely
under 50% even blended with the 15% edge lane. No oracle change: the
certification oracle (`certification/oracles/ml_math.py::_expected`, family
`ce_pow2`) already recomputes from `cert_payload`'s `p`/`label` generically,
independent of `n`.

**Verification.**
- Worst conditional slice (skeleton, 5000 draws): 90.8% → 41.7%.
- Global: distinct answers 4 → 8, modal 41.5% → 29.6% (still healthy either way).
- Token budget: 210/512. Trace-shape audit: exit 0.
- Certification: `tests/certification/test_stage32_33_36_37_oracles.py` 7/7 pass;
  manual mutation-refute over 5 seeds (tamper `answer`) → all refuted.
- Regression test: `tests/generators/test_conditional_shortcut_repair.py::
  test_37_2_answer_is_not_predictable_from_probability_count`. Mutated back to
  `randint(2,4)` → test fails (`share=1.0` at bucket n=2..4); reverted, test
  passes again.

## 46.2 — involution fixed-point bootstrap (`rounded_closure_bandc.py` + oracle)

**Mechanism (diagnosed, not in the brief).** `f(x)=top−x` is the UNIQUE
reflection involution on `{0..top}`. `#fixed = 1 iff top even` is a theorem
about that specific map — not something any redraw of `n` could vary. A
PRIOR fix (this same file, earlier commit) had already balanced `n`'s parity
draw to a fair 50/50 to make the GLOBAL answer rate an honest coin — but that
left every INDIVIDUAL draw still 100% determined by `top`, which is printed
verbatim in the question (`D=\{0..top\}`). A global scan cannot see
per-draw determinism hiding behind a balanced average; conditioning on `|D|`
(the printed domain size) exposed it immediately (worst measured slice under
this specific conditioner: effectively 100% per fixed `top`, versus 59.1% on
the coarser skeleton bucket that mixes several `top` values via numeral
masking).

The generator's own comment had explicitly flagged this as unfixable "without
an oracle change (out of this task's scope)" — this task owns the oracle too.

**Fix.** Generalized `_b_46_2` from the fixed reflection map to a genuine
random involution: shuffle `n` elements, walk pairs, transpose with
probability 0.62 per step (stops early otherwise), same construction as the
sibling generator `_b_41_2` in the same file. `n` moved from
`choice((3,5,7)) / choice((4,6))` (parity-balanced) to `randint(4,7)` — `n=3`
was dropped because it forces exactly 2 outcomes (1 pairing or none) with no
way to add a third, so it can never clear <50% no matter the probability
tuning. Continue-probability swept 0.5–0.65 (300k-trial sim/point); 0.62
minimizes the worst per-`n` modal share at 38.3%.

The oracle `_rc_fe_involution` was rewritten to recompute `#fixed` from the
LISTED permutation (`perm[perm[x]]==x` check, then count `perm[x]==x`) —
the same pattern `_rc_involution_pairs` already used for 41.2 — instead of
deriving it from `n`'s parity via the old closed form.

**Verification.**
- Worst conditional slice (skeleton, 10000 draws): 59.1% → 47.4% (with `|D|`
  as an explicit extra conditioner, the harder test). Pure per-`|D|`
  conditioning (20000 draws): worst modal 38.5%, matching the 200k-trial sim.
- Global: distinct answers 2 → 8, modal 52.0% → ~16%.
- Token budget: 162/512. Trace-shape audit: exit 0.
- Certification: recompute + mutation-refute for both a tampered `fixed`
  count (8/8 refuted) and a structurally-invalid `perm` (refuted via the new
  `perm[perm[x]]==x` check).
- `tests/generators/test_shortcut_38_47.py`: moved 46.2 out of
  `BINARY_ORACLE_LOCKED` into a new `CONDITIONAL_FIXED` set with its own test
  (`test_46_2_fixed_count_is_not_predictable_from_domain_size`) — #fixed now
  has up to 8 distinct values (capped by `n<=7`), short of the
  `FORMERLY_BINARY` set's `>=15`-distinct bar, so it doesn't belong there.
  Mutated the generator back to the old closed form → new test fails
  (`share=1.0`); reverted, 9/9 tests in the file pass again.

## 63.2 — coterminal-angle reduction (`geometry/radian_bridge.py`)

**Mechanism (diagnosed, not in the brief). Mixed outcome — a real fix plus a
documented non-fixable residual.**

Real, fixable defect: `_draw_reduced_angle`'s reject/retry loop draws a
denominator uniformly, then retries the WHOLE draw (denominator + residue)
on a `gcd` rejection. Acceptance probability falls sharply as the denominator
grows (1.0 at b=1, 0.5 at b=2, ~0.33–0.67 at b in 3..12), so denominators
that almost never reject get *implicitly* over-represented in the accepted
output. Measured: b=1 consumed 26.1% of draws and b=2 13.2% (39.1% combined)
from a 7-denominator pool a reader would assume is roughly equal-weight
(~14.3% each).

Non-fixable residual: within b=1, `gcd(r,1)=1` for BOTH residues `{0,1}` —
every integer is coprime to 1 — so exactly 2 answers (`0` or `π`) are
achievable, full stop; within b=2, `gcd(r,2)=1` only for the 2 odd residues
in `{0..3}`, again exactly 2 answers. This is a fact about reduced fractions
at that denominator (a genuine math constraint — reducing an integer or
half-integer multiple of π mod 2π truly has only 2 possible outputs), not a
sampling artifact. No redesign of the draw can add a third achievable value
without changing what the stage tests.

**Fix (partial, by design).** Added an opt-in `weights` parameter to
`_draw_reduced_angle` (default `None` — the ~13 other call sites across this
file are byte-for-byte unaffected). 63.2 now passes
`weights=(1,1,3,3,3,3,3)` over `(1,2,3,4,6,8,12)`, which (a) removes the
accidental acceptance-rate bias (residue is now drawn directly from the
valid/coprime set — no reject/retry — so denominator selection matches the
given weights exactly) and (b) deliberately caps the two irreducibly-binary
denominators at a combined ~12%, matching this file's existing ~10-15%
edge-case convention (e.g. `arc_length_zero` at 10%).

**Declared, evidence-backed non-defect (per the task's explicit allowance):**
denominators 1 and 2 remain at a genuine ~50/50 split — verified FAIR, not
skewed (b=1: 50.1%/49.9%; b=2: 50.9%/49.1% over 20-30k draws) — which is the
same doctrine this codebase already applies to 42.2/46.2/39.14
pre-generalization: pigeonhole guarantees >=50% modal share in ANY finite
sample of a true 2-outcome predicate, so a fair coin is the correct, honest,
final state, not a further-fixable defect. (46.2 above WAS generalizable
past its binary state because an alternative random-involution family
existed; 63.2's b=1/b=2 case has no such alternative — the achievable value
set is fixed by number theory, not by generator design.) A further, smaller
tautological sub-case (t printed as bare `0` or bare `π`, i.e. the angle is
already inside `[0,2π)` with zero whole turns) is 100% determined by
definition — the "reduction" is the identity — and is not a leak either.

**Verification.**
- Per-denominator modal (20-30k draws): b=1 26.1%→5.7% weight (50.1% modal,
  unavoidable), b=2 13.2%→5.6% weight (50.9% modal, unavoidable), b in
  {3,4,6,8,12} now ~17.4-18.0% each (was 8.7-17.4%, uneven), worst modal
  among them 25.4% (was up to ~40%+).
- Skeleton conditional scan (30000 draws): every slice above 50% traces back
  to denominator 1 (confirmed via per-denominator breakdown; denominator 2's
  contribution is too diluted across skeleton buckets to surface in the top
  20, consistent with its own confirmed-fair 50.9%).
- Token budget: 184/512. Trace-shape audit: exit 0.
- Certification: 63.2 has no independent domain oracle (C1 shape +
  self-consistency only) — a PRE-EXISTING systemic gap this task did not
  introduce (documented elsewhere in project memory for bands 6/7/8/63-70;
  the answer FORMULA `_pi_units(residue, denominator)` itself is unchanged by
  this fix, only the denominator-selection weighting).
- 3 new regression tests in `test_conditional_shortcut_repair.py`:
  `test_63_2_denominator_weight_is_no_longer_accidentally_inflated`,
  `test_63_2_conditional_shortcut_cleared_except_the_documented_binary_denominators`,
  `test_63_2_denominator_one_residual_is_a_documented_tautology_not_a_leak`.
  Mutated the weights fix away (call site reverted to the old unweighted
  call) → the weight-inflation test fails (`share_1=0.258` vs required
  `<0.10`); reverted, all 4 tests in the file pass again.

## Full-suite gate

`PYTHONPATH=src ./.venv/bin/python -m pytest tests/ -q` →
**3566 passed, 6 skipped, 1 xfailed, 2 xpassed, 3 failed**. The 3 failures
are all in `tests/vocab/test_runtime_vocab_resolver.py` (grepped for
references to `ml_math_bridge`/`rounded_closure`/`radian_bridge` — none),
matching the pre-existing, unrelated failures the task brief called out.

## What was NOT touched

`verified_goal*.py`, `verified_goal_breadth*.py`, `proof_verbs.py`,
`trace_dsl.py`, `boolean_logic.py`, `discrete_structures.py`,
`abstract_algebra/*` — confirmed untouched by this session; other concurrent
agents' in-progress diffs on `rounded_closure_bandc.py` (stages 56.1/56.4)
and `test_shortcut_38_47.py` (39.14 escaping `BINARY_ORACLE_LOCKED`) were
read but left as-is, and this session's edits land alongside them without
conflict. No commit was made.

## What was NOT verified (naming the gap, per the no-theater rule)

- 63.2's certification path was confirmed to be shape+self-consistency only
  (C1) — I did not build an independent oracle for it; that is a larger,
  separately-flagged systemic gap (bands 6/7/8/63-70) outside this task's
  three-stage scope.
- I did not re-run the full curriculum-wide `audit_trace_quality.py` sweep
  (only the three targeted stages + the shared-file blast-radius checks for
  63.x/64.x siblings) — a full re-sweep was out of scope for a 3-stage fix
  and would duplicate the concurrent audit agents' work.
- The `weights` parameter I added to `_draw_reduced_angle` is exercised by
  63.2 only; I verified (via existing test suites) that the ~13 other call
  sites are unaffected by the code path change, but did not independently
  re-run every one of those sibling stages' own conditional-shortcut scans
  (out of this task's 3-stage scope).
