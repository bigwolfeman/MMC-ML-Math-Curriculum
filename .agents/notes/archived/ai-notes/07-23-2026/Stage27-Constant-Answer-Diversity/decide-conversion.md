# Stage-27 constant-answer diversity fix (27.5 / 27.6 → DECIDE tasks)

**Date:** 2026-07-23. Trigger: the maintainer — "27.6 is failing badly on diversity
(maybe 27.5 too). Everything is cyclic(a,b,c,d) or concyclic(a,b,c,d)."

## Root cause (answer-collapse, not the 27.4 ungrounded bug)
27.5/27.6 were *certify-predicate-holds* lanes on **true-by-construction**
configurations, so the 10×-weighted `<|A|>` answer token was a **literal
constant** (1 distinct answer / 200 samples). The docstrings even declared it
intentional ("IRREDUCIBLE oracle-pinned … the predicate IS the deliverable,
signal lives in the trace, uniqGiven=200/200"). A constant answer graduates
*trivially* (emit the constant → 100%) while teaching the answer head nothing —
degenerate curriculum, not a stall. This is the [[answer-distribution-scan]] /
[[answer-collapse-systemic-sweep]] failure mode, distinct from the 27.4
[[ungrounded-operator-detector]] hidden-bit bug.

## Fix: certify-holds → DECIDE (balanced yes/no)
Convert each to a real recomputed verdict. With prob ½ keep the concyclic
config; otherwise nudge ONE vertex off the circle so the four points are
genuinely non-concyclic (det4≠0), staying in general position (no collinear
triple, all distinct, nonzero directed-angle vectors).

- **27.6** `_build_27_6` (proof_machinery_b3b.py): per-vertex `circle_membership`
  + `concyclic_det` carry the true `expected`; answer `cyclic(ABCD)` /
  `not_cyclic(ABCD)`.
- **27.5** `_build_27_5` (proof_machinery_descent_geo.py): rectangle base;
  criterion dang(CA,CB)=dang(DA,DB) holds iff concyclic, so `concyclic_det` and
  `directed_angle_eq` agree on the same bit; answer `concyclic(A,B,C,D)` /
  `not_concyclic(A,B,C,D)`. In-gen asserts `dang_eq is concyclic`.
- **binders** `_b_27_5`/`_b_27_6` (_answer_bind.py): recompute the verdict from
  the `concyclic_det` `expected` (was: Skip unless True). Keeps the tamper-proof
  contract — binder recompute refutes a corrupted answer.

Cert-safe because the check oracle (`verified_goal.py`) recomputes every check's
`expected` against real geometry (`_require_expected`), and `expected_answer`
recomputes the answer from checks and refutes on mismatch. Generator-answer,
check-`expected`, and binder all move in lockstep.

## Verification (all commands run, 2026-07-23)
- Answer balance (n=400): 27.5 = 211/189 YES/NO; 27.6 = 215/185. Was 1 class.
- Cert (n=120 each): **both verdicts C2 100%**, tamper answer→opposite **drops
  <C2 100%** (binder recompute catches it). Proves answer bound to geometry.
- Collision scan (n=3000): **0 collision_keys** (verdict is a function of the
  disclosed coords → fully grounded, opposite of 27.4), distinct keys 2096/3000.
- Trace length unchanged: max_steps=8.
- Tests: `tests/certification/` + `tests/generators/` = **1013 passed, 1 xfailed**;
  stage27/answer-binding/descent = **52 passed**.
- Hand-checked a YES and NO of each; 27.6 NO geometry verified by hand
  (A off ⊙O dist²=74≠73, B/C/D on → non-concyclic).

Files: proof_machinery_b3b.py, proof_machinery_descent_geo.py,
certification/oracles/_answer_bind.py. NOT committed (awaiting the maintainer).

## SIBLINGS — ALL 4 FIXED (2026-07-23, the maintainer: "fix the siblings too, add the error too")
Same decide-conversion + on-trace error/discriminant line for each:
- **27.1** geo_declaration → DECIDE nondeg / degenerate(A∈line BC) / degenerate(D∉⊙O)
  (3 classes; det & pow eval lines). Binder recomputes from det_zero + circle_membership bits.
- **27.13** geo_cross_ratio → VALUE task: reduced cross-ratio (t1,t2;t3,t4); harmonic ⟺ −1
  (distinct=181; num/den product eval lines). Binder recomputes reduced value from t.
- **27.14** geo_tangent → DECIDE 3-way tangent/secant/disjoint via Δ=cross²−r²|dir|²
  (3 balanced classes; lhs/rhs/Δ eval lines). Binder recomputes full category from p,q,center,r².
- **27.15** geo_full_configuration → DECIDE 4-combo (cyclic × tangent, INDEPENDENT bits;
  perturb D off ⊙O for ¬cyclic, non-⟂ dir for ¬tangent). Stays **C3** for all 4 combos.
  concyclic_det + Δ_tan eval lines. Binder recomputes both bits.

27.9 (Ptolemy/Stewart) and 27.10 (Ceva/Menelaus sign) already carry a genuine
2-way structural bit — left as-is.

### Error/eval-line mechanism
Added an optional `eval_steps: tuple[str,...]` param to BOTH `_geo_problem` copies
(proof_machinery_b3b.py + proof_machinery_descent_geo.py); inserts `eval:` lines
(whitelisted DSL prefix, unordered) before the `answer:` step. 27.15 (inline C3
step list) got its eval lines inserted directly. This surfaces the discriminating
recompute ON the trace (was fully off-trace marker) — an SNR upgrade, not just
length. Error measures per stage: 27.6 power-of-point `dist²−r²` (int); 27.5
angular defect `Δ∠_num` (int, the "in terms of π" quantity mod π); 27.13 cross-
ratio value (rational); 27.14 line-circle discriminant Δ (int); 27.15 concyclic_det
+ tangency Δ (int). No π-theater: only 27.5 is labelled "mod π"; the rest are exact
integer/rational discriminants.

### Verification of the full 6-generator wave (all commands run)
- Diversity (n=400): 27.1=3, 27.5=2, 27.6=2, 27.13=181, 27.14=3, 27.15=4 classes.
- Cert (n=60 each): 27.1/5/6/13/14 **C2 60/60**, 27.15 **C3 60/60** (holds for ¬cyclic/
  ¬tangent combos); coordinated-wrong-answer tamper (swap another valid instance's
  answer) drops level **60/60** on every generator — binder binds answer to geometry.
- Collision/groundedness scan (n=4000): **0 collision_keys** on all 6.
- Steps: 10–11 (leaf stages), 19 (27.15 assembly) — all ≪ 512.
- Tests: `tests/certification/` + `tests/generators/` = **1013 passed, 1 xfailed**.
- Hand-verified a sample of each (27.13 72/77, 27.14 disjoint dist²36>r²28, 27.15
  det=−4992 + Δ_tan=0).

Files (5): proof_machinery_b3b.py, proof_machinery_descent_geo.py,
certification/oracles/_answer_bind.py (binders 27.1/5/6/13/14/15). NOT committed.

## Operational note (no-theater)
The LIVE training process holds the OLD generators in memory; data is generated
fresh per run, so this fix takes effect **only on restart**. Constant-answer
27.5/27.6 graduate instantly, so the current run will coast through them
learning nothing — decision for the maintainer: restart to bank the fix now, or let it
ride and pick up on the next full run.
