# P1: Python geometry construction vs Lean existence proof (band 9 verdict siblings)

Investigator: P1X, 2026-09-26. Question from the maintainer: for the band-9 sibling
lanes that ask "can a triangle with these angles (or these isosceles angles)
exist?", should the tool record be

- **(A)** the Lean existence proof (current design, NONE-LANES-1 §2 variant b:
  a fixed construction lemma in the body, instantiated per instance; `P` and
  `¬ P` as the two verdict statements), or
- **(B)** a Python program that does real Euclidean geometry (base `AB`, rays
  from `A` and `B` at the given angles, intersect them to get `C`, measure the
  angle at `C`) and lets the construction decide the verdict?

Status: measurement, not a ruling. Nothing in STYLE or the family files was
changed. Scratch evidence (not in the repo): `/tmp/claude-1000/p1x/`
(`predictions.md` written before any run, `instances.json`, `harness.py`,
`progs.py`, `runprog.py`, `res_91.json`, `res_93.json`, `res_prog.json`).

## 0. Summary

1. **The natural (B) program is wrong on most valid instances.** sympy builds
   the figure correctly (existence decided right on 184/184 distinct 9.1
   instances), but it cannot prove that the measured angle at `C` equals the
   claimed one for generic whole-degree angles. `simplify(measured − claimed)`
   leaves a nonzero residue such as `−π/4 + acos(cos(π/180)/√(cos(π/90)+1))`,
   which is zero but is not reduced. The program then prints the reject label.
   Valid-polarity correct rate: **20/95 (21%)** for 9.1 and **19/49 (39%)**
   for 9.3. `trigsimp` ran 279 s and `minimal_polynomial` ran over 390 s on one
   instance (46°, 89°, 45°) with no answer.
2. **The one exact (B) that works is the shadow in disguise.** A second
   construction (ray from `B` at the exterior angle `a + c`) and a structural
   `Point ==` compare is correct on 200/200 9.1 instances and 152/153 9.3
   instances. It is exact only because sympy reduces `π − b·π/180` and
   `(a + c)·π/180` to the same rational multiple of π when `a + b + c = 180`.
   The decision is the angle-sum arithmetic. The program text writes
   `46 * sympy.pi / 180 + 45 * sympy.pi / 180`, which is the angle sum.
3. **Every (B) program has numerics in the verdict path, hidden in sympy.**
   `Ray.intersection` decides "is the point on the ray" with `dot >= 0` on
   trig expressions, which sympy settles by `evalf`. Median 4,000 to 5,100
   `evalf` calls per construction (minimum 32). No float appears in the
   program text, so the STYLE §4.3 lint passes, but the decision is not
   float-free.
4. **Tokens: (B) is 4-5 times shorter on the valid polarity and about the same
   on the reject polarity.** 9.1: B 194-215 vs Lean 907-908 (valid) and
   224-225 (reject). 9.3: B 247-301 vs Lean 1,015-1,017 and 273-276.
5. **Recommendation: keep (A).** Details in §6.

## 1. Method

- Instances. Seeds 1-400 of the four old lanes from A3's draw dump
  (`/tmp/claude-1000/a3/draws.json`, training path, difficulty 1.0), mapped to
  the sibling statement (9.3 reject draws give only the base angles; the apex
  `180 − q − r` is added as the family file's exemplar does; 3 radian draws of
  9.3 converted to degrees, B-16). Plus the other polarity for each draw
  (`c + 1` for a valid 9.1 draw, `180 − a − b` for a reject draw with
  `a + b < 180`; unequal base angles for a valid 9.3 draw) and adversarial
  cases (89/89/2, 1/1/178, 1/178/1, 178/1/1, 89/90/1, 100/80/0, 100/80/1,
  120/70/10, 30/30/240, 176/2/2, 0/90/90, ...).
  Totals: 9.1 200 instances (184 distinct), 9.3 153 (85 distinct).
- Ground truth: 9.1 valid iff all angles > 0 and the sum is 180. 9.3 valid iff
  that and `∠B = ∠C`.
- Runs: `./.venv/bin/python`, sympy 1.14.0, `OMP_NUM_THREADS=1`, one process,
  under `flock /tmp/olympiad-phaseB-local.lock`. The decision harness runs
  each step in process with a 10 s alarm (the STYLE §4.4 limit) and counts
  sympy `evalf` calls. Full programs run as a `python -c` subprocess (sympy
  import included) with a 60 s limit.
- Tokens: SmolLM2-135M tokenizer built as `sample_stage.py` does, on the full
  record (question, production-bank Python phrase for the same seed, body,
  guess, EOS). Questions are the family file's beside-exemplar questions, so
  the Lean and Python counts differ only in phrase, tool line and body.
- Lean numbers are from NONE-LANES-1 §2 and the family file §5.8. No Lean was
  run for this report.

## 2. The (B) programs

All are in STYLE §4 form (canonical print from `canon_printer.py`, sympy only,
straight-line, one final print, verdict as a conditional expression, positive
label first). Lane constants: `0`, `1`, `180`.

**B1, 9.1, the natural construction** (measure the angle at `C`):

```python
import sympy
A = sympy.Point(0, 0)
B = sympy.Point(1, 0)
C = sympy.Ray(A, angle=46 * sympy.pi / 180).intersection(sympy.Ray(B, angle=sympy.pi - 89 * sympy.pi / 180))
print('valid triangle angles' if C and sympy.simplify(sympy.Triangle(A, B, C[0]).angles[C[0]] - 45 * sympy.pi / 180) == 0 else 'reject triangle claim')
```

**B1, 9.3** (measure `AC` and the angle at `C`):

```python
import sympy
A = sympy.Point(0, 0)
B = sympy.Point(1, 0)
C = sympy.Ray(A, angle=28 * sympy.pi / 180).intersection(sympy.Ray(B, angle=sympy.pi - 76 * sympy.pi / 180))
print('consistent isosceles angles' if C and sympy.simplify(A.distance(C[0]) - A.distance(B)) == 0 and (sympy.simplify(sympy.Triangle(A, B, C[0]).angles[C[0]] - 76 * sympy.pi / 180) == 0) else 'reject isosceles claim')
```

**B7, 9.1, the exact variant** (build `C` again from the exterior angle
`a + c` at `B`, compare the points):

```python
import sympy
A = sympy.Point(0, 0)
B = sympy.Point(1, 0)
C = sympy.Ray(A, angle=46 * sympy.pi / 180).intersection(sympy.Ray(B, angle=sympy.pi - 89 * sympy.pi / 180))
print('valid triangle angles' if C and C == sympy.Ray(A, angle=46 * sympy.pi / 180).intersection(sympy.Ray(B, angle=46 * sympy.pi / 180 + 45 * sympy.pi / 180)) else 'reject triangle claim')
```

**B7, 9.3** (angle at `C` as above; `AB = AC` as "the triangle with base angle
`∠C` at `B` is the same triangle"):

```python
import sympy
A = sympy.Point(0, 0)
B = sympy.Point(1, 0)
C = sympy.Ray(A, angle=28 * sympy.pi / 180).intersection(sympy.Ray(B, angle=sympy.pi - 76 * sympy.pi / 180))
print('consistent isosceles angles' if C and C == sympy.Ray(A, angle=28 * sympy.pi / 180).intersection(sympy.Ray(B, angle=28 * sympy.pi / 180 + 76 * sympy.pi / 180)) and (C == sympy.Ray(A, angle=28 * sympy.pi / 180).intersection(sympy.Ray(B, angle=sympy.pi - 76 * sympy.pi / 180))) else 'reject isosceles claim')
```

For reference, the **shadow** (9.1): `print('valid triangle angles' if 46 > 0 and 89 > 0 and 45 > 0 and 46 + 89 + 45 == 180 else 'reject triangle claim')`.

## 3. Results, 9.1 and 9.3

### 3.1 Correct verdict and exactness

B1, per instance (decision harness, 10 s limit per step):

| lane | instances | correct | wrong verdict (residue not reduced) | timeout or crash |
|---|---:|---:|---:|---:|
| 9.1 validate draws (valid) | 42 | 4 | 35 | 3 |
| 9.1 reject draws | 55 | 53 | 0 | 2 |
| 9.1 flipped to the other polarity | 80 | 50 | 25 | 5 |
| 9.1 adversarial | 23 | 13 | 10 | 0 |
| **9.1 all** | **200** | **120 (60%)** | 70 | 10 |
| **9.1 valid polarity only** | 95 | **20 (21%)** | 70 | 5 |
| 9.3 validate draws (valid) | 42 | 16 | 18 | 8 |
| 9.3 reject draws + apex | 55 | 45 | 0 | 10 |
| 9.3 flipped (unequal base) | 42 | 35 | 0 | 7 (4 are a crash, below) |
| 9.3 adversarial | 14 | 9 | 4 | 1 |
| **9.3 all** | **153** | **105 (69%)** | 22 | 26 |
| **9.3 valid polarity only** | 49 | **19 (39%)** | 22 | 8 |

- Every wrong verdict is the same failure: a valid instance where
  `simplify` returns a nonzero expression that is zero. The program prints
  the reject label. There is no case of a reject instance printed as valid.
- The reject verdicts are correct but not proved: `simplify(d) == 0` being
  `False` means "not reduced to 0", not "shown nonzero".
- Comparing cosines in place of angles (`cos(measured) − cos(claimed)`) does
  no better: 21 of 95 valid 9.1 instances reduce to 0, 60 do not, 13 time out.
  It is also unsound for a claimed angle over 180° (cos(240°) = cos(120°)).
- A zero angle crashes B1: `Triangle(A, B, C)` returns a `Segment2D` and
  `.angles` raises (178/0/2 and 0/90/90; 5 instances). No old draw has a zero
  angle.
- Existence (`Ray.intersection` non-empty iff `a + b < 180`) is right on
  184/184 distinct 9.1 instances, but by numeric sign tests (§3.3).

B7 (full programs, subprocess):

| lane | instances | correct |
|---|---:|---:|
| 9.1 (draws, flips, adversarial) | 200 (184 distinct) | **200** |
| 9.3 (draws, flips, adversarial) | 153 (85 distinct) | **152** |

The one B7 error is 0°/90°/90° for 9.3: the ray from `A` at 0° runs along
`AB` and meets the ray from `B` at `B` itself, so `C = B` and all three
constructions agree. The construction has no non-degeneracy check. (The Lean
∃ statement may have the same hole, because Mathlib sets the angle with a zero
vector to π/2. I did not check it in Lean.)

Harder exact deciders tried on single instances (46/89/45 and a few others):
`trigsimp` 279 s, no result; `minimal_polynomial(cos(measured) − cos(claimed))`
over 390 s, no result (killed); `Expr.equals` calls `simplify` first, so it
is at least as slow. A harness-side reduction in `Q(ζ₃₆₀)` (rewrite to
`exp`, replace `e^{iπk/180}` by `z^k`, remainder modulo the 360th cyclotomic
polynomial) decided 4/4 instances without radicals in under 0.3 s, and failed
when sympy had already turned `cos(π/5)`-type values into nested radicals.
That code needs `.replace` with a function, which STYLE §4.3 bans (no
`lambda`, no `def`), and it is field arithmetic, not geometry. I did not
pursue it further.

### 3.2 Wall time (single thread)

| program | median | p90 | max | over 10 s |
|---|---:|---:|---:|---:|
| B1 9.1, decision only (import excluded) | 1.51 s | 7.2 s | 15.1 s (with 10 s caps) | 10 of 200 instances hit a 10 s cap |
| B1 9.1, full program, 15 sampled | 0.92 s | | 9.98 s | 0 |
| B1 9.3, decision only | 2.32 s | 14.9 s | 28.3 s | 21 of 153 instances hit a 10 s cap |
| B1 9.3, full program, 15 sampled | 0.98 s | | 16.7 s | 1 |
| B7 9.1, full program | 0.91 s | 2.75 s | 9.91 s | 0 of 184 |
| B7 9.3, full program | 2.52 s | 8.27 s | 28.4 s | 2 of 85 |
| shadow, full program | 0.01 s | | 0.01 s | 0 |
| Lean (A), from NONE-LANES-1 §2 (3070) | 4.1 s | | | floor 3.39 s for `import Mathlib` |

Time depends on the angle: 30°, 45°, 60°, 90° are fast (sympy knows exact
values); angles such as 109°, 91° or 57° make the intersection and the
simplification slow.

### 3.3 Hidden numerics

`LinearEntity.intersection` (sympy 1.14) keeps the intersection only if both
parameters are `is_nonnegative`, and `Ray.contains` tests `dot >= 0`. For trig
expressions sympy decides these signs with `evalf`. Counted calls per
construction: minimum 32, median 4,035 (9.1) and 5,130 (9.3), maximum
146,209. So the verdict of every (B) program, B7 included, depends on
numerical evaluation inside sympy. The evaluation checks its own precision and
was never wrong here, but it is not an exact decision. STYLE §4.3 bans float
names in the program text only, so the linter would not see this.

### 3.4 Tokens (full record)

| stage | instance (seed) | Lean (A) | B1 | B7 | shadow |
|---|---|---:|---:|---:|---:|
| 9.1 | 46/89/45 valid (5) | 908 | 195 | 213 | 103 |
| 9.1 | 109/2/70 reject (13) | 224 | 194 | 214 | 102 |
| 9.1 | 45/45/91 reject (7) | 225 | 195 | 213 | 103 |
| 9.1 | 30/30/120 valid (16) | 907 | 197 | 215 | 106 |
| 9.3 | 28/76/76 valid (23) | 1,017 | 247 | 294 | 137 |
| 9.3 | 12/83/85 reject (13) | 273 | 248 | 295 | 138 |
| 9.3 | 119/30/31 reject (7) | 276 | 251 | 301 | 142 |
| 9.3 | 176/2/2 valid (16) | 1,015 | 248 | 297 | 135 |

The (B) length is the same for both verdicts, because one program template
serves both (STYLE §4.4). The Lean length depends on the verdict. Estimate by
subtraction, not by a token diff: about 680 of the ~908 tokens of a valid Lean
record are the construction lemma, which is the same text in every valid
record.

## 4. 9.2 and 9.5 quick check

**9.2 converse** (corresponding: lines at `α` through `(0, 0)` and at `β`
through `(1, 0)`; same-side: the second line at `π − β`):

```python
import sympy
print('parallel' if sympy.Ray(sympy.Point(0, 0), angle=60 * sympy.pi / 180).is_parallel(sympy.Ray(sympy.Point(1, 0), angle=60 * sympy.pi / 180)) else 'not parallel')
```

- 140 distinct instances (the four lanes' draws plus the other polarity):
  **140/140 correct**, wall median 0.19 s, max 0.57 s.
- `is_parallel` calls `(x1*y2 − x2*y1).equals(0)`. On the parallel side the
  two directions are the same sympy expression, because sympy has already
  reduced `π − β·π/180` to the same rational multiple of π as `α·π/180`. That
  is the angle arithmetic (`α = β`, or `α + β = 180`), so it is the shadow. On
  the non-parallel side `equals` decides by numerical evaluation. It raises
  `Undecidable` when it cannot decide, so it does not fail silently.
- Tokens: 149-164, vs Lean 621-956 (family file §5.8).

**9.5 correspondence**:

```python
from fractions import Fraction
print('valid correspondence' if Fraction(27, 18) == Fraction(3, 2) else 'reject correspondence')
```

- 88 distinct instances (44 valid): **88/88 correct**, exact (`Fraction`),
  wall 0.012 s.
- This is the ratio definition. It builds no figure. The Lean record proves
  that two similar triangles with these measurements exist (a witness plus a
  `¬ Collinear` proof); the Python record only checks the ratio.
- Tokens: 109-127, vs Lean 385-792.

## 5. (A) vs (B)

| | (A) Lean ∃ proof | (B1) natural construction | (B7) exact construction |
|---|---|---|---|
| correct verdict, 9.1 / 9.3 | all drawn instances (NONE-LANES-1: 41/41 + 50/50; 26/26 + 29/29) | 60% / 69% (valid polarity 21% / 39%) | 100% / 99.3% (one degenerate adversarial) |
| certainty | kernel proof of `P` or `¬ P` | none on the valid side; reject is "not reduced" | structural equality after sympy's rational-π reduction; ray containment by `evalf` |
| tokens, valid / reject (9.1) | 907 / 224 | ~195 / ~195 | ~214 / ~214 |
| tokens, valid / reject (9.3) | 1,016 / 275 | ~248 / ~249 | ~296 / ~298 |
| execution cost | ~4.1 s incl. 3.4 s `import Mathlib`, needs the Lean box | 1-3 s typical, up to 28 s | 1-2.5 s typical, 2/269 over 10 s |
| shadow in disguise? | no for the statement; the reject proof is `linarith` on the angle-sum theorem, the valid proof is a real construction | the program text is a construction, but it cannot decide | **yes**: exact only because the check is `b = 180 − a − c` done by sympy's arithmetic on π coefficients |
| what the model learns | a fixed 680-token lemma copied per valid record, plus a 2-line reject proof | sympy.geometry calls; the verdicts it sees are wrong on most valid instances | sympy calls whose meaning is the exterior-angle sum |
| STYLE fit today | legal (§6.1) | illegal in bands 9-30 (§6.1) | illegal in bands 9-30 (§6.1) |

**Is (B) a shadow in disguise?** Yes, at the decision level, for any version
that is exact. The reason is mathematical, not a sympy defect: with the angles
given as numbers, "the rays meet" is `sin(a + b) > 0`, that is `a + b < 180`,
and "the angle at `C` is `c`" is `c = 180 − a − b`. An exact decision must
either prove a trig identity in a cyclotomic field (slow in sympy, and not
geometry in the program text) or reduce the angles as rational multiples of π
(fast, exact, and the shadow). B1 has the construction in its text and cannot
decide. B7 decides, and its extra construction line is the exterior-angle
theorem.

**What STYLE change (B) needs.**

1. §6.1: bands 9-30 are `lean` with no Python fallback. (B) needs a row such
   as "9-30: `lean`, except a lane named in a §6.1 exception list (the 9.1,
   9.2, 9.3 and 9.5 verdict siblings), which is `python`". The template-group
   rule is not affected: these siblings have private question templates
   (NONE-LANES-1 §4), so a tool difference inside a template group does not
   arise.
2. §4.3 exactness: the rule bans float names in the text. It says nothing
   about library calls that decide signs numerically. Either accept that
   (state that `Ray.intersection`, `contains` and `equals` use `evalf` and
   are allowed), or ban sympy.geometry intersections in verdict programs,
   which rules (B) out.
3. §4.4: "exits 0 within 10 s" fails for B1 on 9.3 (21 of 153 instances hit a 10 s cap)
   and for B7 on 2 of 85 9.3 instances. (B) needs a larger limit or an
   admission rule that drops slow instances.
4. A non-degeneracy rule for construction programs (a zero angle crashes B1
   and passes B7).
5. §6.2's "a lane Lean cannot state gets no tool" rationale does not apply
   here (Lean states these lanes, NONE-LANES-1), so the change is a choice of
   tool, and the family file must record it as one.

## 6. Recommendation

Keep (A) for 9.1 and 9.3. B1 is theater: it looks like geometry and prints the
wrong verdict on 79% (9.1) and 61% (9.3) of valid instances. B7 is correct but
is the angle-sum check written with sympy calls, and its "certainty" includes
sympy's numeric sign tests. The only honest short Python record is the
shadow itself (~103 tokens), which NONE-LANES-1 already classed H for a
question that asks whether the triangle exists.

(A)'s real weakness is its length and that ~680 tokens of each valid record
are the same lemma. If that cost matters, the better fix is on the Lean side
(for example a shorter shared lemma, measured the same way), not a switch to
Python. For 9.2 and 9.5 the same conclusion holds: the Python records are
short and correct, but 9.2 is the shadow (exact only through the rational-π
reduction) and 9.5 checks the ratio definition only.

## 7. Predictions vs results

| # | prediction | result |
|---|---|---|
| P1 | 100% correct where sympy decides; failures are "no decision" | **Wrong in kind.** The failure is a wrong verdict (a nonzero residue prints reject), 70 of 200 in 9.1, not an abstention. |
| P2 | `simplify` decides ≥ 90% of valid draws, not all; P(pure symbolic 100%) ~ 40% | **Much worse.** 21% (9.1) and 39% (9.3). No construction-measuring method reached 100%. The only 100% method is B7 (the shadow). |
| P3 | ray containment uses `evalf` | **Held.** Median ~4,000 calls per construction. |
| P4 | median 0.5-5 s; P(some > 10 s) ~ 30% | **Held.** Medians 0.9-2.5 s; draws over 10 s exist (B1 9.3, B7 9.3). |
| P5 | 150-230 tokens; 4-6x shorter on valid, equal on reject | **Mostly held.** 9.1: 194-215 (4.2-4.7x shorter valid). 9.3: 247-301, above the range; 3.4-4.1x shorter valid, about equal on reject. |
| P6 | shadow at decision level, not text level | **Held,** and for B7 the text shows the sum as well. |
| P7 | 9.2 needs trig simplification, 150-200 tokens | **Partly wrong.** No simplification needed: 140/140 in 0.19 s, because the parallel side is structural (the shadow). Tokens 149-164. |
| P8 | 9.5 is the Fraction shadow, ~120 tokens, exact | **Held.** 109-127 tokens, 88/88. |

## 8. Not verified

- No Lean run. (A)'s numbers are A3's (NONE-LANES-1 §2, family file §5.8),
  on its instance set, not on my flipped and adversarial instances. The Lean
  behaviour at a zero angle (Mathlib's π/2 convention) is unchecked.
- The (B) records are not linted (`lint_records.py` would reject them in band
  9 by §6.1). I checked the canonical print, the import rule and the verdict
  form by hand and by `canon_printer.py`, not the grounding and name rules
  (L28, L30).
- B1 full-program wall time is from a 15-instance sample per stage; the other
  B1 timings are in-process decision times without the sympy import.
- The 9.2 and 9.5 checks use my own sibling-question reading of the draws
  (corresponding angles at `B` and `C`; `BC/EF` against `AB/DE`); the Lean
  exemplars' instance sets differ.
- The cyclotomic exact reduction was tried on 7 instances only and failed on
  instances where sympy produced radicals; I did not build a complete version.
- The "about 680 constant tokens" figure is a subtraction (valid minus reject
  record), not a token diff of the lemma lines.
- Machine: the local box, other agents active; wall times can vary.
