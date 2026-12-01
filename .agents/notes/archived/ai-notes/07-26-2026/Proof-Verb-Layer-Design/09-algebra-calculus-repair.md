# Abstract-algebra + calculus repair (38.2-38.6, 39.1, 39.14, 63.2)

Agent: AlgebraFix. Files owned: `abstract_algebra/{groups,rings,assembly}.py`,
`calculus_foundations.py`, `geometry/radian_bridge.py` (generators), plus
`certification/oracles/abstract_algebra.py` (oracle, explicitly in-scope per
the task's "update the matching oracle" clause) and
`tests/generators/test_shortcut_38_47.py` (test, updated to match a fix).

## Scope mismatch: 37.2 is not in my files

The task named calculus stage **37.2** and restricted my generator files to
`calculus_foundations.py` (which only defines band **36**, stages 36.1-36.13).
37.2 ("Cross Entropy") actually lives in `ml_math_bridge.py`
(`stage37_cross_entropy_37_2`), a file not in my ownership list. Per the
parent session's transcript, `ml_math_bridge.py` was already assigned to and
touched by a separate fan-out wave this session (37.3/37.4 fused-arithmetic +
`seed=` determinism fixes, commit `389f6c5`). I did **not** touch
`ml_math_bridge.py` and did not fix/verify 37.2. Reporting the mismatch rather
than silently expanding scope or silently skipping the assignment.

## Classification

| Stage | Verdict | Evidence |
|---|---|---|
| 38.2 | REAL LEAK | positive verdict `group` = 100% substring of "...define a GROUP on Z_n?" whenever affirmative |
| 38.3 | REAL LEAK | same |
| 38.4 | REAL LEAK | same |
| 38.5 | REAL LEAK + narrow-coverage | same, plus `n_choices=(4,)` (single value) made the positive lane one byte-identical (Q,trace) pair ~60% of draws |
| 38.6 | REAL LEAK | same pattern, `n_choices=(4,5)` |
| 39.14 | REAL LEAK + known pigeonhole | code already carried a comment marking the fix "out of this task's scope" because it needed the cert oracle updated in lockstep — I own the oracle, so did it |
| 39.1 | FALSE POSITIVE | naive substring leak 55% is 100% attributable to the (genuinely computed) answer coincidentally equaling operand `a` or `b` — same class as the brief's 26.1 `min(S)` example |
| 63.2 | FALSE POSITIVE / already clean | 0% leak, real wrap derivation (turns, residue, gcd all shown); left untouched |

Reproduction commands (60-1200 draws, `PYTHONPATH=src ./.venv/bin/python`):
`scratchpad/repro_leak.py <stage...> -n 60` (ad hoc script, not committed —
lived in the scratchpad dir for this session).

## The 39.5 lead — generalizes to 3 of 7, not all

The task flagged (unverified) that 39.5's zero-divisor trace *asserts* the
answer set (`eval: a·b≡0 ← a∈{...}`) rather than deriving it, with a `check:`
line that only re-verifies something true by definition.

Checked against all 7 named stages: **the pattern generalizes to the
POSITIVE lane of 38.2-38.6 and 39.14** — both had a single `use:` line
asserting all axioms/laws at once, with a trailing `check:` that only
re-reads one already-known cell. It does **not** generalize to 39.1, whose
trace is real computation (`eval: a·b=pr`, `rw: pr mod n=...`) with no
assert-then-trivial-check shape.

## Fixes

**`groups.py` `_b_axiom_audit`** (38.2-38.6):
- Widened `n_choices`: closure/assoc/inverse `(3,4)->(3,4,5)`, mix4
  `(4,)->(4,5)`, mix5 `(4,5)->(4,5,6)`.
- Widened the positive answer `"group"` -> `f"group;n={n}"`, mirroring the
  existing 38.9/38.13/38.15 CollapseFix convention already in this file.
- Decomposed the positive-lane magic jump (`use: additive_mod: T=+ mod n ->
  assoc,identity=0,inverses ✓`) into three real spot-checks against the
  actual table: identity via `T[0][1]`/`T[1][0]`, one inverse pair via
  `T[1][y]`, one associativity witness via the fixed triple `(1,1,1)`. Fixed
  representatives keep the trace SHAPE identical across every draw (the
  pretraining contract); only the VALUES read off `T` vary.

**`rings.py` `_b_ring_hom`** (39.14):
- Widened the `(n,d)` pool from 5 to 16 pairs (all `d|n`) so the widened
  answer has room for >=15 distinct strings — matching the bar the repo
  already applies to a "formerly binary" stage (`test_shortcut_38_47.py`,
  set by 42.2's earlier fix).
- Widened the answer to `;|dom|=n,|cod|=d`, mirroring the group-side
  `hom_test` (38.13).
- Decomposed the positive lane into two real `eval:` lines (additive law and
  multiplicative law at the fixed representative `(1,1)`) plus one `check:`,
  matching the negative branch's `wit:`/`check:` economy.

**`certification/oracles/abstract_algebra.py`**: updated `_expected()` for
`axiom_audit` and `ring_hom_test` in lockstep, independently recomputed from
`cert_payload` (not copying the generator's answer string).

**`tests/generators/test_shortcut_38_47.py`**: moved `"39.14"` from
`BINARY_ORACLE_LOCKED` to `FORMERLY_BINARY` (joining 42.2's precedent), since
it no longer hits the 2-answer pigeonhole. Updated the module docstring and
inline comments to match.

## Verification

- **Leak**: 38.2-38.6 all 0/60 (was 50-57%). 39.14: 0/60 (was 53.3%).
- **Modal share**: 38.2-38.6 now 17-37% (was 50-57%). 39.14 now 4.25%/1200
  draws (was 53.3%/60).
- **Distinct answers**: 38.2-38.6 now 11-24/60 (was similar counts but
  dominated by one string). 39.14 now 32/1200 (was 2/60).
- **`scripts/audit_trace_shape.py --stages 38.2 38.3 38.4 38.5 38.6 39.1
  39.14 63.2 --draws 60`** -> exit 0, 0 Tier-1 violations.
- **`scripts/audit_token_budget.py`** -> 0 over the 512 ceiling; worst case
  39.14 = 332 tokens (post-widen), 38.6 = 251, rest lower.
- **Certification**: 500/500 seeds `C2_PROOF_LEAF` accepted, 0 refutes, for
  all 7 abstract-algebra stages (`build_certification_report(...,
  use_z3=False)`).
- **Shallow-shortcut scan** (400 draws, obvious one-step guesses): 38.2-38.6
  worst modal-guess 32.0% (38.5); 39.14 worst 11.8%; 39.1 worst
  ("guess unreduced a*b") 47.2% (close to the 50% bar but under it — left
  alone since it's a false positive, not a repair target); 63.2 worst 17.8%.
- **`tests/generators/test_stage38_40_abstract_algebra.py`**: 11/11 pass,
  unmodified (tamper-refutation + determinism regression suite).
- **`tests/generators/test_shortcut_38_47.py`**: 8/8 pass after the
  classification move.
- **Full suite**: `pytest tests/ -q` -> **3465 passed, 3 failed** (all
  `tests/vocab/test_runtime_vocab_resolver.py`, documented pre-existing per
  the task brief), 6 skipped, 1 xfailed, 2 xpassed. Two other failures seen
  on the FIRST full-suite pass (`test_steps_c3.py::test_worst_case_token_
  budget`, `test_token_budget_repair.py[78.2]`) are outside my files (bands
  71-84/78.x; other agents were concurrently editing
  `verified_goal_breadth_c3/c4.py` in the same working tree) and passed both
  individually and on a clean rerun — not attributed to my changes.

## Not verified

- Did not re-run `scripts/audit_trace_quality.py` against a fresh
  `generated_samples/dsl_rewrite/` dump (no dump regenerated this session);
  used direct generator sampling via a scratch script instead, which
  measures the same quantities (leak/modal/distinct) but is a different tool
  path than the dump-based harness.
- Did not exercise the z3-backed certification path (`use_z3=True`); used
  `use_z3=False` per the existing test suite's convention for this family.
- Did not touch band 40 (`assembly.py`): confirmed via grep that `_b_hom`
  (38.13, reused at 40.4) is the only cross-file reuse, and neither
  `_b_axiom_audit` nor `_b_ring_hom` is reused there — untouched, unverified
  beyond that grep.

## Files changed (not committed, per instructions)

- `src/olympiad_data/generators/abstract_algebra/groups.py`
- `src/olympiad_data/generators/abstract_algebra/rings.py`
- `src/olympiad_data/certification/oracles/abstract_algebra.py`
- `tests/generators/test_shortcut_38_47.py`
