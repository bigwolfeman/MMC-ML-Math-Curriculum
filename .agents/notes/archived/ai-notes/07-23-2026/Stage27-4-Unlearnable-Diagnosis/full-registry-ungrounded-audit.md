# Full-registry ungrounded-choice audit (post-27.4)

**Date:** 2026-07-23. Trigger: after fixing 27.4's ungrounded operator, the maintainer:
"audit the other stages with a subagent."

## Method (two complementary nets)
1. **Collision scanner** (`$JOB/tmp/ungrounded_scan.py`): same question skeleton +
   same ordered numbers → different answer = a hidden answer-determining bit the
   question omits. Positive control (synthetic hidden-operator) + negative control
   (fixed 27.4) both pass.
2. **6 parallel code-audit subagents** (one per band): read every generator, confirm
   scanner flags, catch high-entropy misses the scanner can't sample.

## Scanner false positives found + fixed (IMPORTANT — reusable)
The FIRST scan flagged 23; **13 were scanner artifacts**, caught by the code agents:
- **`.lower()` on the skeleton** merged case-distinct variables (`I` vs `i`, `M` vs
  `m`) → the entire 9-generator `literal_*` "case-drift" cluster was BENIGN (the
  variable pool legitimately contains both cases; answers matched their questions).
- **`[\d,]*` comma-absorption** merged coordinate tuples: `(101,0)` and `(10,10)`
  both → `1010`; `B=(3,28)` and `B=(32,8)` both → `328`. Hit every coordinate-pair
  generator (aime_geometry_19_3, vector_matrix_11_19, imo_lite_30_8, ...).
- **ASCII `-?` didn't match U+2212 `−`** → stripped negative-coordinate signs.
Fix (in the scanner): don't lowercase the skeleton; number regex
`[-−]?\d{1,3}(?:,\d{3})+(?:\.\d+)?|[-−]?\d+(?:\.\d+)?` (thousands-only comma, unicode
minus). Re-scan: **23 → 10 flags, no new/masked flags.** Scanner now agrees with the
code audit exactly. Lesson: a same-question→different-answer scanner MUST preserve
case and must not treat a tuple comma as a thousands separator.

## CONFIRMED BUGS (9) — ungrounded hidden choice OR non-unique answer

| # | Generator | Stage | File:line | Root cause | Fix | Grader-policy? |
|---|-----------|-------|-----------|------------|-----|----------------|
| 1 | rounded_closure_52_5 | 52.5 | rounded_closure_bandc.py:2543 | `which=rng.choice(["sup","hi","inf","lo"])` — Q says "sup (or inf)", never which | name the bound in q_core (`supremum`/`infimum`) | no |
| 2 | verified_goal_84_1 | 84.1 | verified_goal_breadth_c4.py:734 | surface gives edge COUNT not edge SET → BFS layers unguessable | inline edge list in surface (sibling 74.2 does) | no |
| 3 | sum_two_squares_obstructions_23_10 | 23.10 | number_theory/theorem_families.py:1678 | hidden lane: answer is 3mod4-prime `p` OR forbidden residue `r` | per-lane template banks naming the witness+modulus | no |
| 4 | infinite_descent_ii_23_7 | 23.7 | number_theory/theorem_families.py:1518 | hidden `prime` multiplier; 2/8 templates omit `{prime}` (+ "descent descent" typo) | add `(multiplier {prime})` to those 2 templates | no |
| 5 | affine_invariants_64_4 | 64.4 | geometry/projective_affine_bridge.py:445 | template #3 omits `{scale}` (map's x-coeff) | disclose `T(x,y)=({scale}x+y,y)` in template #3 | no |
| 6 | abstract_algebra_assembly_40_11 | 40.11 | abstract_algebra/assembly.py:132 | `k=rng.choice(non-units)` arbitrary witness ("makes answer varied" comment) | canonicalize to smallest non-unit (`_field_witness`, sibling 39.6 does) | mild |
| 7 | polynomial_factoring | 6 | algebra/polynomials.py:519 | cross-problem_type: `(x+2)(x-2)`vs`(x-2)(x+2)` AND `(x+10)²`vs`(x+10)(x+10)` | one canonical factored string per polynomial | YES (order) |
| 8 | systems_of_equations | 6 | algebra/systems.py:137,185 | draws degenerate/dependent systems (2.55% subst, 3.52% elim) → ∞ solutions | reject `det==0` draws (require unique soln) | no |
| 9 | verified_goal_74_3 | 74.3 | verified_goal_breadth_c2.py:219 | non-unique topological order (hidden `perm` shuffle) | canonicalize to lex-smallest topo order (Kahn+min-heap); cert-safe | YES (order) |

Bugs 1 & 2 are the most severe (huge collision rates: 1225/2260 and 96/96 — the whole
stage is a guess). Canonicalization for 6/7/9 is CERT-SAFE (oracles accept any valid
answer) AND SNR-correct (a deterministic target beats "grader accepts any", which fixes
certification but leaves the autoregressive target a coin flip → still unlearnable).

## LOW-PRIORITY / DEFERRED
- `pythagorean_triples_7i` (stage −2, **DEPRECATED**, out of live curriculum) —
  "find AN example" → 8 valid triples per question. Fix only if revived (pin m,n).
- `verified_goal_81_6` — learnable but via a spurious edge-count shortcut
  (disconnected always = n−2 edges) instead of real reachability. Quality nit; same
  "N edges" summarization anti-pattern as 84.1 → inline edge list to force real reasoning.

## OUT-OF-CLASS (answer-LEAKS — opposite failure, found while auditing)
- rounded_closure **57.x** legacy surface prints the verdict token
  (`well_formed={…}`/`reduces={…}`/…) — over-grounded. (I rewrote 57.1-57.7 last
  session; re-check whether this leak is mine or pre-existing.)
- `residue_sum_obstruct` (23.10 family) data string `x^2+y^2=={r} mod {m}` contains
  its own answer `r`.
- `pythagorean verify_triple` emits constant `"yes"` (answer-collapse; never a false
  triple).

## Status — ALL 9 FIXED + VERIFIED (2026-07-23)
The maintainer: "fix all 9 now"; policy = "canonicalize + keep variety elsewhere" (deterministic
answer, variety stays in the object). Implemented all 9:
- 52.5 name the bound (supremum/infimum) in q_core
- 84.1 inline edge list in surface (edge_txt)
- 23.10 split into per-lane banks (prime-factor bank vs residue bank naming the modulus)
- 23.7 add `(multiplier {prime})` to the 2 offending templates + drop "descent descent" typo
- 64.4 template #3 now discloses `T(x,y)=({scale}x+y,y)`
- 40.11 witness = smallest non-unit (`next(j...)`) instead of `rng.choice`
- polynomial_factoring `_canonical_factored(c1,c2)` (constants ascending, repeats→^2) in all 3 sub-gens
- systems_of_equations reject `det==0` draws (substitution: `m*b2+a2==0`; elimination: `b2==-b1`)
- 74.3 canonical lex-smallest topo order (Kahn + min-heap), deterministic from edges

**Verification (all real, commands run):**
- Collision scan (n=6000): **0 collision_keys on all 9** (was 1225/96/80/75/34/29/3/1/... );
  distinct-key counts stayed high (variety preserved, e.g. 52.5 2260→3487 distinct).
- Cert: 6 stages (52.5/84.1/23.10/23.7/40.11/74.3) **C2, accepted 60/60, tamper→drop 60/60**.
  64.4 stays C1 and polynomial_factoring/systems stay stage-6 C0 — PRE-EXISTING cert levels
  (unmodified sibling polynomial_expansion is also C0; 64.x was C1 pre-session). My edits
  changed only answer-string/question, not the cert path → no cert regression.
- Full suite: **2430 passed**, 2 failed = the SAME pre-existing failures (stage6_bundled
  YAML load; hydra 940==890 composition gap); untouched by these fixes.
- Hand-checked sample Q/A from all 9: correct + grounded.

Files edited (8): rounded_closure_bandc.py, verified_goal_breadth_c4.py,
verified_goal_breadth_c2.py, number_theory/theorem_families.py,
geometry/projective_affine_bridge.py, abstract_algebra/assembly.py,
algebra/polynomials.py, algebra/systems.py. NOT committed (awaiting the maintainer).

## Remaining (separate, NOT done — surfaced for later)
- Answer-LEAKS (over-grounded, opposite class): rounded_closure 57.x surface prints verdict;
  23.10 `residue_sum_obstruct` data contains its own r; pythagorean verify_triple constant "yes".
- `verified_goal_81_6` edge-count shortcut (quality nit; inline edge list to force real reasoning).
- `pythagorean_triples_7i` find-an-example (DEPRECATED stage −2, skip unless revived).
