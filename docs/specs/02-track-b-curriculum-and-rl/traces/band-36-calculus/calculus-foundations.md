# Trace family: calculus_foundations (band 36: difference quotients, limits, derivatives, extrema, integrals, sequences, series, ε–δ)

Status: written to [STYLE.md](../STYLE.md) v3.0 (2026-10-16, W-C36; the Python lanes of 36.3, 36.4, 36.8 and 36.13 2026-10-17, W-READ); the `lint_records.py` result is in §11.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: W-C36 (Spec 03 stage building, T-703). Date: 2026-10-16. Measured at `4a2e379` (working tree), SmolLM2-135M tokenizer, seeds 1-400, difficulty 1.0.

Op lanes: migrated

Every lane block of this file is an op lane (STYLE v3.0 §8.5). The Lean ops
are in `ops/lean_calculus.py` (W-C36). A Lean op reads the question's
numbers, computes the value itself and refuses a guess that is not that value
(`value_disagrees`), and it refuses numbers that are not an instance of the
object its proof assumes (`op_arg_type`) before it writes a statement. The
Python ops are in `ops/calculus.py` (W-READ): they read the prose
expression reference `eN` (`transcribe.read_prose`, STYLE §8.5), which reads
`p(x)=-8x^2 - 6x - 1` with every sign the question writes.

**Result.** 26 lanes. 18 `record` (10 Lean, 8 Python), 0 `beside`, 8 `none`.
W-C36 left twenty lanes `none` for a reader gap (§8 B-1); W-READ closed it.
Eight of them (36.3, 36.4, 36.8, 36.13) answer with a polynomial, which no
Lean hole type states, so they are Python records of `sympy.diff`,
`sympy.Derivative`, `sympy.integrate`, `sympy.Integral`, `sympy.Max` and
`max`. The other ten (36.1, 36.5, 36.6, 36.7, 36.9) answer with a number or
a direction and a number, so they go to the Lean probe first (§6.1). With
`e` in `lean.LEAN_PARAM_KINDS` (W-READ's Lean patch), 36.1, 36.7 and 36.9
pass it and are Lean records; 36.5 and 36.6 are still `none` (§8 B-8).

## 1. Substages covered

Every stage is one class of `src/olympiad_data/generators/calculus_foundations.py`
(`_SPECS`, one builder per stage). Each stage has two lanes, `stage36_<x>`
(about 325 of 400 draws) and `stage36_<x>_edge` (about 75): the same
builder, and two more frames ("Edge case — …", "Boundary …:") on the edge
lane. The two lanes of a stage share their templates, so each stage is one
template group, and both lanes of a group have one tool and one status.

| id | name | question data (seed 1) | answer (seed 1) |
|---|---|---|---|
| 36.1 | slope and difference quotient | `p(x)=2x^2 - x - 7, x0=3, h=2` | `15` |
| 36.2 | limits by simplification | `lim_{x→6} (x^2−12x+36)/(x−6)` | `0` |
| 36.3 | derivative, power rule | `p(x)=-8x^2 - 6x - 1` | `-16x - 6` |
| 36.4 | product rule | `f(x)=5x - 7, g(x)=4x^2 + 3x + 6` | `60x^2 - 26x + 9` |
| 36.5 | tangent line | `p(x)=2x^2 - x - 7, x0=0` | `y=-1x-7` |
| 36.6 | monotonicity | `p(x)=-3x^2 - 5` | `inc_then_dec(split=0)` |
| 36.7 | optimization over candidates | `p(x)=2x^2 - x - 7, candidates=[-3,-1,2,3]` | `14` |
| 36.8 | antiderivative | `p(x)=2x - 1` | `x^2 - x+C` |
| 36.9 | definite integral | `∫_{0}^{4} (2x - 1) dx` | `12` |
| 36.10 | sequences: least index | `a_n=n/(n+1), c=3/6` | `2` |
| 36.11 | geometric series | `r=1/3, n=4` | `40/27` |
| 36.12 | ε–δ for a linear function | `f(x)=-8x, ε=1/5` | `1/40` |
| 36.13 | assembly: derivative and maximum | `p(x)=2x^2 - x - 7, candidates=[-3,-2,0,3]` | `derivative=4x - 1,max=14` |

```coverage
module: calculus_foundations.py
stage | lane | tool | status | note
36.1 | stage36_difference_quotient | lean | record | W-READ: `difference_quotient(e1, e2, e3)` reads p, x0 and h by their heads (`eN`); `subst`, `norm_num`; 117 answers, 324 instances, modal 3% (§5.7)
36.1 | stage36_difference_quotient_edge | lean | record | the block of stage36_difference_quotient; 51 answers, 75 instances, modal 5% (§5.7)
36.2 | stage36_limit_simplification | lean | record | 25 answers, 143 instances, modal 10%; one data shape on 400/400 draws (§5.1)
36.2 | stage36_limit_simplification_edge | lean | record | 23 answers, 62 instances, modal 15%; the edge lane draws from the same builder as the standard lane (§8 B-6)
36.3 | stage36_derivative_power | python | record | W-READ: `derivative(e1)` reads the prose polynomial (`eN`); 279 answers, 325 instances, modal 1%; Lean has no polynomial hole (§2) (§5.3)
36.3 | stage36_derivative_power_edge | python | record | the block of stage36_derivative_power; 74 answers, 75 instances, modal 3% (§5.3)
36.4 | stage36_product_chain | python | record | W-READ: `product_derivative(e1, e2)`; `exclude:` drops "Compute this product and Chain Rule. Values: …" (34/325, §8 B-2); 289 answers, 291 instances, modal 1% (§5.4)
36.4 | stage36_product_chain_edge | python | record | the block of stage36_product_chain; `exclude:` drops the same frame (4/75); 71 answers, 71 instances, modal 1% (§5.4)
36.5 | stage36_tangent_line | lean | none | the reader now reads p and x0 (W-READ). `HasDerivAt p m x0 ∧ p x0 = m * x0 + b` has two scalar holes, so the lane goes to the §6.1 Lean probe first; one hand draw (seed 2) failed on the `convert` step, not on the statement. The probe needs `e` in `lean.LEAN_PARAM_KINDS` (§8 B-8) and one reading of `y=1x+5`, `y=-7x+0` (§8 B-7)
36.5 | stage36_tangent_line_edge | lean | none | the same template group as stage36_tangent_line (§8 B-8)
36.6 | stage36_monotonicity | lean | none | the reader now reads p (W-READ). `StrictMonoOn p (Set.Iic s) ∧ StrictAntiOn p (Set.Ici s)` kernel-checked on 2 hand draws (seeds 2, 4), so the lane goes to the §6.1 Lean probe first: a verdict-and-value op, which needs `e` in `lean.LEAN_PARAM_KINDS` (§8 B-8)
36.6 | stage36_monotonicity_edge | lean | none | the same template group as stage36_monotonicity (§8 B-8)
36.7 | stage36_interval_optimization | lean | record | W-READ: `max_over_candidates(e1, d1)`, `IsGreatest` of the §5.6 set-builder of p's values at the candidates; `exclude:` drops "Compute this optimization on Interval. Values: …", which does not say maximize (45/325, §8 B-2); 135 answers, 280 instances, modal 3% (§5.8)
36.7 | stage36_interval_optimization_edge | lean | record | the block of stage36_interval_optimization; `exclude:` drops the same frame (11/75); 55 answers, 64 instances, modal 5% (§5.8)
36.8 | stage36_antiderivative | python | record | W-READ: `antiderivative(e1)`, the `read:` line takes the DSL answer's `+C` off; 278 answers, 278 instances, modal 2% (§5.5)
36.8 | stage36_antiderivative_edge | python | record | the block of stage36_antiderivative; 73 answers, 73 instances, modal 3% (§5.5)
36.9 | stage36_definite_integral | lean | record | W-READ: `definite_integral_ftc(e1)`, the FTC with the antiderivative's `HasDerivAt` chain; 204 answers, 322 instances, modal 2% (§5.9)
36.9 | stage36_definite_integral_edge | lean | record | the block of stage36_definite_integral; 66 answers, 75 instances, modal 4% (§5.9)
36.10 | stage36_sequence_bounds | lean | record | `exclude:` drops the frame "Compute this sequences and Convergence Intuition. Values: …", which asks for nothing (35/325, §8 B-2); 10 answers, 40 instances, modal 37%
36.10 | stage36_sequence_bounds_edge | lean | record | `exclude:` drops the same frame (9/75, §8 B-2); 10 answers, 35 instances, modal 38%
36.11 | stage36_geometric_series | lean | none | the question does not define the series: it gives r and n, not the first term or the range of k; the answer is Σ_{k<n} r^k on 400/400 draws by the stage's convention (§8 B-3)
36.11 | stage36_geometric_series_edge | lean | none | the same template group as stage36_geometric_series: the question does not define the series (§8 B-3)
36.12 | stage36_epsilon_atom | lean | none | the answer is not fixed by the question: every δ with 0 < δ ≤ ε/abs(m) works for f(x) = mx, and the question neither asks for the largest δ nor states the point or the inequality; the answer is ε/abs(m) on 400/400 draws (§8 B-4)
36.12 | stage36_epsilon_atom_edge | lean | none | the same template group as stage36_epsilon_atom: the answer is not fixed by the question (§8 B-4)
36.13 | stage36_calculus_assembly | python | record | W-READ: `derivative_and_max(e1, d1)`; `exclude:` drops "Compute this calculus Assembly. Values: …" (48/325, §8 B-2); 272 answers, 277 instances, modal 1% (§5.6)
36.13 | stage36_calculus_assembly_edge | python | record | the block of stage36_calculus_assembly; `exclude:` drops the same frame (10/75); 65 answers, 65 instances, modal 2% (§5.6)
```

Counts: 26 rows; 18 `record`, 0 `beside`, 8 `none`. The answer, instance
and modal numbers are over the draws of seeds 1-400 that the lane admits.

## 2. Tool

Band 36 is in bands 31-84 (STYLE.md §6.1): a lane is `lean` when it passes
the probe, else `python`. 36.3, 36.4, 36.8 and 36.13 fail it at the
statement: their answer is a polynomial (p′, (f·g)′, ∫p dx, and p′ beside a
number), and a Lean hole is a scalar, set, tuple, vector or matrix value
(`lane_spec` hole types); no hole pins a polynomial's printed form (W-AA39
found the same in band 39). They are Python (W-READ). 36.1 (the difference
quotient of `p` bound by its defining equation, which the quotient uses
twice), 36.7 (`IsGreatest` of the values at the candidates, the function
written in place in the §5.6 set-builder, since it is used once: L68, L49)
and 36.9 (the FTC) pass it: each
statement is the question's own object, `u` pins the value, and the kernel
checked every distinct body of seeds 1-400 (W-READ gate file R4). 36.2 and 36.10 pass it: the statement is the limit
(`Filter.Tendsto` on `nhdsWithin a {a}ᶜ`) and the least index (`IsLeast`)
the question asks for, `u` pins the value (`tendsto_nhds_unique`,
`IsLeast.unique`), and the kernel checked every admitted draw (W-C36 gate
file, N4). The `none` lanes are `none` for the reader or for the question,
not for the tool: their coverage rows carry `lean`, the tool a sibling with
`$…$` data would try first (the derivative, integral and extremum have Lean
statements, `HasDerivAt`, `intervalIntegral`, `IsGreatest`), with Python
(`sympy.diff`, `sympy.integrate`) if a probe fails.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 36.3 --seeds 1` (working tree on `4a2e379`).

```text
===== seed 1  generator 0 stage36_derivative_power_36_3  lane stage36_derivative_power_edge  tokens 157  answer '-16x - 6'
Compute symbolically. Compute p′(x) by the power rule. Inputs: p(x)=-8x^2 - 6x - 1.
<|S|>
<|0|> given: p(x)=-8x^2 - 6x - 1
<|1|> goal: p′(x)
<|2|> route: power_rule
<|3|> eval: d/dx -6x=-6
<|4|> eval: d/dx -8x^2=-16x
<|5|> rw: p′(x)=-16x - 6
<|6|> check: p′(1)=-22 ✓
<|7|> answer: -16x - 6
<|/S|>
<|A|>
-16x - 6
<|/A|>
```

## 4. Instance and IR

- The transcriber reads a math span only between `$…$` (`ops/transcribe.py`),
  and band 36 writes none. A question number (`nN`) keeps a unary minus
  only: `p(x)=-8x^2 - 6x - 1` reads as −8, 2, 6, 1. The polynomial's shape
  (which powers, which signs) is in the prose, which no op reads (STYLE
  §8.5: an op holds references only).
- 36.2 and 36.10 write one data shape on every draw:
  `lim_{x→a} (x^2−bx+c)/(x−a)` (the generator writes `−` and then the signed
  b, so `x^2−-11x`, and `+` then the signed c, so `+-25`) and
  `a_n=n/(n+1), c=p/q`. Each lane's op line selects only a question whose
  data has that shape (a `search(...)` predicate on the whole data), and
  the op checks the numbers are an instance of it.
- Answer typing: 36.2 `int` into `ℝ` (the limit 2a − b is an integer);
  36.10 `int` into `ℕ`.

## 5. Tool records

Records: seeds are the first admitted seed of each lane and the seed of the
lane's largest admitted record.

### 5.1 36.2

The limit as `Filter.Tendsto` on the punctured neighbourhood
`nhdsWithin a {a}ᶜ`. The numerator x² − b x + c has the root a, so it is
(x − a)(x − r) with r = b − a; the proof takes the limit of the continuous
x − r at a and moves it to the quotient on x ≠ a (`Filter.Tendsto.congr'`,
`field_simp`, `ring`). The statement writes the question's signs as it writes
them (`x ^ 2 - -11 * x + 30`, `x - -6`).

Largest admitted record of seeds 1-400: seed 218, 298 tokens.

```lane
stage: 36.2
lane: stage36_limit_simplification stage36_limit_simplification_edge
tool: lean
kind: value
type: int
hole-type: ℝ
op: search('lim_[{]x→-?[0-9]+[}] [(]x[\\^]2−-?[0-9]+x[+]-?[0-9]+[)]/[(]x−-?[0-9]+[)]', q) => limit_by_cancellation(n1, n2, n3, n4, n5)
```

```record
stage: 36.2
lane: stage36_limit_simplification
seed: 2
source: sampler
tool: lean
kind: value
tokens: 296
---
Limits by Simplification. Evaluate the limit by factoring and cancelling. Given lim_{x→-6} (x^2−-11x+30)/(x−-6).
<|tool|>lean
import Mathlib
theorem t : Filter.Tendsto (fun x : ℝ => (x ^ 2 - -11 * x + 30) / (x - -6)) (nhdsWithin (-6) {-6}ᶜ) (nhds (-1)) := by
  have h1 : Filter.Tendsto (fun x : ℝ => x - -5) (nhdsWithin (-6) {-6}ᶜ) (nhds (-6 - -5)) :=
    ((continuous_sub_right (-5 : ℝ)).tendsto (-6)).mono_left nhdsWithin_le_nhds
  rw [show (-6 : ℝ) - -5 = -1 by norm_num] at h1
  refine h1.congr' ?_
  filter_upwards [self_mem_nhdsWithin] with x h2
  have h3 : x - -6 ≠ 0 := sub_ne_zero.2 h2
  field_simp
  ring
<|/tool|>
<|A|>−1<|/A|><|endoftext|>
```

```record
stage: 36.2
lane: stage36_limit_simplification_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 288
---
Limits by Simplification. Evaluate the limit by factoring and cancelling. Given lim_{x→6} (x^2−12x+36)/(x−6).
<|tool|>lean
import Mathlib
theorem t : Filter.Tendsto (fun x : ℝ => (x ^ 2 - 12 * x + 36) / (x - 6)) (nhdsWithin 6 {6}ᶜ) (nhds 0) := by
  have h1 : Filter.Tendsto (fun x : ℝ => x - 6) (nhdsWithin 6 {6}ᶜ) (nhds (6 - 6)) :=
    ((continuous_sub_right (6 : ℝ)).tendsto 6).mono_left nhdsWithin_le_nhds
  rw [show (6 : ℝ) - 6 = 0 by norm_num] at h1
  refine h1.congr' ?_
  filter_upwards [self_mem_nhdsWithin] with x h2
  have h3 : x - 6 ≠ 0 := sub_ne_zero.2 h2
  field_simp
  ring
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

```record
stage: 36.2
lane: stage36_limit_simplification
seed: 218
source: sampler
tool: lean
kind: value
tokens: 298
---
Task (limits by Simplification): Evaluate the limit by factoring and cancelling. Setup: lim_{x→-5} (x^2−1x+-30)/(x−-5).
<|tool|>lean
import Mathlib
theorem t : Filter.Tendsto (fun x : ℝ => (x ^ 2 - 1 * x + -30) / (x - -5)) (nhdsWithin (-5) {-5}ᶜ) (nhds (-11)) := by
  have h1 : Filter.Tendsto (fun x : ℝ => x - 6) (nhdsWithin (-5) {-5}ᶜ) (nhds (-5 - 6)) :=
    ((continuous_sub_right (6 : ℝ)).tendsto (-5)).mono_left nhdsWithin_le_nhds
  rw [show (-5 : ℝ) - 6 = -11 by norm_num] at h1
  refine h1.congr' ?_
  filter_upwards [self_mem_nhdsWithin] with x h2
  have h3 : x - -5 ≠ 0 := sub_ne_zero.2 h2
  field_simp
  ring
<|/tool|>
<|A|>−11<|/A|><|endoftext|>
```

### 5.2 36.10

The least n with n/(n + 1) > p/q as `IsLeast` over ℕ (a₀ = 0 is below every
c > 0, so the least n is the same over n ≥ 1). The member by `norm_num`,
every smaller n refuted by `interval_cases`.

Largest admitted record of seeds 1-400: seed 367, 147 tokens.

```lane
stage: 36.10
lane: stage36_sequence_bounds stage36_sequence_bounds_edge
tool: lean
kind: value
type: int
hole-type: ℕ
op: search('a_n=n/[(]n[+][0-9]+[)], c=[0-9]+/[0-9]+[.]$', q) => least_index_above(n1, n2, n3)
exclude: search('^Compute this', q)
```

```record
stage: 36.10
lane: stage36_sequence_bounds
seed: 2
source: sampler
tool: lean
kind: value
tokens: 141
---
Sequences and Convergence Intuition. Find the least n with a_n>c. Given a_n=n/(n+1), c=2/3.
<|tool|>lean
import Mathlib
theorem t : IsLeast {n : ℕ | (n : ℚ) / (n + 1) > 2 / 3} 3 := by
  refine ⟨by norm_num, fun (n : ℕ) h1 => not_lt.1 fun h2 => ?_⟩
  interval_cases n <;> norm_num at h1
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

```record
stage: 36.10
lane: stage36_sequence_bounds_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 141
---
Sequences and Convergence Intuition. Find the least n with a_n>c. Given a_n=n/(n+1), c=3/6.
<|tool|>lean
import Mathlib
theorem t : IsLeast {n : ℕ | (n : ℚ) / (n + 1) > 3 / 6} 2 := by
  refine ⟨by norm_num, fun (n : ℕ) h1 => not_lt.1 fun h2 => ?_⟩
  interval_cases n <;> norm_num at h1
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 36.10
lane: stage36_sequence_bounds_edge
seed: 367
source: sampler
tool: lean
kind: value
tokens: 147
---
Task (sequences and Convergence Intuition): Find the least n with a_n>c. Setup: a_n=n/(n+1), c=9/10.
<|tool|>lean
import Mathlib
theorem t : IsLeast {n : ℕ | (n : ℚ) / (n + 1) > 9 / 10} 10 := by
  refine ⟨by norm_num, fun (n : ℕ) h1 => not_lt.1 fun h2 => ?_⟩
  interval_cases n <;> norm_num at h1
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

### 5.3 36.3 (W-READ)

`sympy.diff` of the polynomial the question defines in prose, or
`sympy.Derivative(...).doit()`: the op `derivative(e1)` (`ops/calculus.py`)
reads `e1`, the prose function head `p(x)=...` (`transcribe.read_prose`,
STYLE §8.5 `eN`), with every sign the question writes. The compiler declares
the prose letter `x` as a lane-fixed template line (`compile.prose_template`).
The frame "Compute this derivative Power Rule. Values: …" still asks for the
derivative of p, so the lane keeps it.

Largest admitted record of seeds 1-400: seed 383, 116 tokens.

```lane
stage: 36.3
lane: stage36_derivative_power stage36_derivative_power_edge
tool: python
op: derivative(e1)
```

<!-- W-READ records 36.3 -->

```record
stage: 36.3
lane: stage36_derivative_power
seed: 2
source: sampler
tool: python
kind: value
tokens: 90
---
Work the exact case. Compute p′(x) by the power rule. Data: p(x)=-6x^2 - 7x - 7.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.diff(-6 * x ** 2 - 7 * x - 7, x))
<|/tool|>
<|A|>−12x − 7<|/A|><|endoftext|>
```

```record
stage: 36.3
lane: stage36_derivative_power_edge
seed: 1
source: sampler
tool: python
kind: value
tokens: 89
---
Compute symbolically. Compute p′(x) by the power rule. Inputs: p(x)=-8x^2 - 6x - 1.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.diff(-8 * x ** 2 - 6 * x - 1, x))
<|/tool|>
<|A|>−16x − 6<|/A|><|endoftext|>
```

```record
stage: 36.3
lane: stage36_derivative_power
seed: 383
source: sampler
tool: python
kind: value
tokens: 116
---
Task (derivative Power Rule): Compute p′(x) by the power rule. Setup: p(x)=-2x^3 + 6x^2 - 2x - 5.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.Derivative(-2 * x ** 3 + 6 * x ** 2 - 2 * x - 5, x).doit())
<|/tool|>
<|A|>−6x^2 + 12x − 2<|/A|><|endoftext|>
```

<!-- /W-READ records 36.3 -->

### 5.4 36.4 (W-READ)

The product rule f′g + fg′ with f and g bound under the question's names, by
`sympy.diff` or `Derivative.doit`, or `sympy.diff` of the product; the result
expanded, as the DSL answer writes it. The frame "Compute this product and
Chain Rule. Values: f(x)=…, g(x)=…" does not say that (f·g)′ is asked (a
"product" may be f·g itself), so `exclude:` drops it (§8 B-2).

Largest admitted record of seeds 1-400: seed 84, 155 tokens.

```lane
stage: 36.4
lane: stage36_product_chain stage36_product_chain_edge
tool: python
exclude: search('^Compute this', q)
op: product_derivative(e1, e2)
```

<!-- W-READ records 36.4 -->

```record
stage: 36.4
lane: stage36_product_chain
seed: 2
source: sampler
tool: python
kind: value
tokens: 109
---
Compute (f·g)′ by the product rule. Data: f(x)=2x - 8, g(x)=5x.
<|tool|>python
import sympy
x = sympy.symbols('x')
f = 2 * x - 8
g = 5 * x
print(sympy.expand(sympy.diff(f, x) * g + f * sympy.diff(g, x)))
<|/tool|>
<|A|>20x − 40<|/A|><|endoftext|>
```

```record
stage: 36.4
lane: stage36_product_chain_edge
seed: 1
source: sampler
tool: python
kind: value
tokens: 135
---
Compute (f·g)′ by the product rule. Data: f(x)=5x - 7, g(x)=4x^2 + 3x + 6.
<|tool|>python
import sympy
x = sympy.symbols('x')
f = 5 * x - 7
g = 4 * x ** 2 + 3 * x + 6
print(sympy.expand(sympy.diff(f, x) * g + f * sympy.diff(g, x)))
<|/tool|>
<|A|>60x^2 − 26x + 9<|/A|><|endoftext|>
```

```record
stage: 36.4
lane: stage36_product_chain
seed: 84
source: sampler
tool: python
kind: value
tokens: 155
---
Task (product and Chain Rule): Compute (f·g)′ by the product rule. Setup: f(x)=8x - 8, g(x)=-8x^2 + 5x - 3.
<|tool|>python
import sympy
x = sympy.symbols('x')
f = 8 * x - 8
g = -8 * x ** 2 + 5 * x - 3
print(sympy.expand(sympy.Derivative(f, x).doit() * g + f * sympy.Derivative(g, x).doit()))
<|/tool|>
<|A|>−192x^2 + 208x − 64<|/A|><|endoftext|>
```

<!-- /W-READ records 36.4 -->

### 5.5 36.8 (W-READ)

`sympy.integrate(p, x)` or `sympy.Integral(p, x).doit()`, the antiderivative
with constant 0. The DSL answer adds `+C`; the `read:` line takes it off.
The frame "Compute this antiderivatives. Values: …" still asks for the
antiderivative of p, so the lane keeps it.

Largest admitted record of seeds 1-400: seed 139, 109 tokens.

```lane
stage: 36.8
lane: stage36_antiderivative stage36_antiderivative_edge
tool: python
type: expr
read: $0+C => $0
op: antiderivative(e1)
```

<!-- W-READ records 36.8 -->

```record
stage: 36.8
lane: stage36_antiderivative
seed: 2
source: sampler
tool: python
kind: value
tokens: 69
---
Compute this antiderivatives. Values: p(x)=2x - 7.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.integrate(2 * x - 7, x))
<|/tool|>
<|A|>x^2 − 7x+C<|/A|><|endoftext|>
```

```record
stage: 36.8
lane: stage36_antiderivative_edge
seed: 1
source: sampler
tool: python
kind: value
tokens: 76
---
Compute symbolically. Find the antiderivative ∫p dx (+C). Inputs: p(x)=2x - 1.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.integrate(2 * x - 1, x))
<|/tool|>
<|A|>x^2 − x+C<|/A|><|endoftext|>
```

```record
stage: 36.8
lane: stage36_antiderivative_edge
seed: 139
source: sampler
tool: python
kind: value
tokens: 109
---
Task (antiderivatives): Find the antiderivative ∫p dx (+C). Setup: p(x)=-9x^2 - 9x + 8.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.Integral(-9 * x ** 2 - 9 * x + 8, x).doit())
<|/tool|>
<|A|>−3x^3 − 9/2x^2 + 8x+C<|/A|><|endoftext|>
```

<!-- /W-READ records 36.8 -->

### 5.6 36.13 (W-READ)

p is bound under the question's name and read twice: `sympy.diff` (or
`Derivative.doit`) for p′, and `max` (or `sympy.Max`) of `p.subs(x, c)` over
the candidates as the question lists them. The tuple prints
`(4*x - 1, 14)`; the `read:` line reads the DSL answer's
`derivative=…,max=…`. The frame "Compute this calculus Assembly. Values: …"
asks for nothing, so `exclude:` drops it (§8 B-2).

Largest admitted record of seeds 1-400: seed 55, 146 tokens.

```lane
stage: 36.13
lane: stage36_calculus_assembly stage36_calculus_assembly_edge
tool: python
type: record
read: derivative=$0,max=$1 => ($0, $1)
exclude: search('^Compute this', q)
op: derivative_and_max(e1, d1)
```

<!-- W-READ records 36.13 -->

```record
stage: 36.13
lane: stage36_calculus_assembly
seed: 2
source: sampler
tool: python
kind: value
tokens: 133
---
Work the exact case. Assemble p′ and the max of p over the candidates. Data: p(x)=2x^2 - 7x - 8, candidates=[-2,2,3].
<|tool|>python
import sympy
x = sympy.symbols('x')
p = 2 * x ** 2 - 7 * x - 8
print((sympy.diff(p, x), max(p.subs(x, c) for c in [-2, 2, 3])))
<|/tool|>
<|A|>derivative=4x − 7,max=14<|/A|><|endoftext|>
```

```record
stage: 36.13
lane: stage36_calculus_assembly_edge
seed: 1
source: sampler
tool: python
kind: value
tokens: 133
---
Assemble p′ and the max of p over the candidates. Data: p(x)=2x^2 - x - 7, candidates=[-3,-2,0,3].
<|tool|>python
import sympy
x = sympy.symbols('x')
p = 2 * x ** 2 - x - 7
print((sympy.diff(p, x), sympy.Max(*[p.subs(x, c) for c in [-3, -2, 0, 3]])))
<|/tool|>
<|A|>derivative=4x − 1,max=14<|/A|><|endoftext|>
```

```record
stage: 36.13
lane: stage36_calculus_assembly_edge
seed: 55
source: sampler
tool: python
kind: value
tokens: 146
---
Task (calculus Assembly): Assemble p′ and the max of p over the candidates. Setup: p(x)=-5x^2 - 5x - 3, candidates=[-3,-2,-1,2].
<|tool|>python
import sympy
x = sympy.symbols('x')
p = -5 * x ** 2 - 5 * x - 3
print((sympy.Derivative(p, x).doit(), max(p.subs(x, c) for c in [-3, -2, -1, 2])))
<|/tool|>
<|A|>derivative=−10x − 5,max=−3<|/A|><|endoftext|>
```

<!-- /W-READ records 36.13 -->

### 5.7 36.1 (W-READ, Lean)

The difference quotient of the function the question defines, with `p` and
its defining equation `p = fun x : ℝ => …` as binders (the one hypothesis
that cannot be vacuous), `subst` and `norm_num`. The op reads the three
prose heads `p(x)=`, `x0=` and `h=` by name, never a number by position,
and writes the question's own expression `(p (x0 + h) - p x0) / h` with its
values (a `/ 1` stays: the question divides by h).

Largest admitted record of seeds 1-400: seed 39, 150 tokens.

```lane
stage: 36.1
lane: stage36_difference_quotient stage36_difference_quotient_edge
tool: lean
kind: value
type: int
hole-type: ℝ
op: difference_quotient(e1, e2, e3)
```

<!-- W-READ records 36.1 -->

```record
stage: 36.1
lane: stage36_difference_quotient
seed: 2
source: sampler
tool: lean
kind: value
tokens: 146
---
Work the exact case. Compute the difference quotient (p(x0+h)−p(x0))/h. Data: p(x)=2x^2 - 7x - 8, x0=-2, h=1.
<|tool|>lean
import Mathlib
theorem t (p : ℝ → ℝ) (h1 : p = fun x : ℝ => 2 * x ^ 2 - 7 * x - 8) : (p (-2 + 1) - p (-2)) / 1 = -13 := by
  subst h1
  norm_num
<|/tool|>
<|A|>−13<|/A|><|endoftext|>
```

```record
stage: 36.1
lane: stage36_difference_quotient_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 138
---
Compute the difference quotient (p(x0+h)−p(x0))/h. Use the stated data: p(x)=2x^2 - x - 7, x0=3, h=2.
<|tool|>lean
import Mathlib
theorem t (p : ℝ → ℝ) (h1 : p = fun x : ℝ => 2 * x ^ 2 - x - 7) : (p (3 + 2) - p 3) / 2 = 15 := by
  subst h1
  norm_num
<|/tool|>
<|A|>15<|/A|><|endoftext|>
```

```record
stage: 36.1
lane: stage36_difference_quotient
seed: 39
source: sampler
tool: lean
kind: value
tokens: 150
---
Task (slope and Difference Quotient): Compute the difference quotient (p(x0+h)−p(x0))/h. Setup: p(x)=4x^2 - 9x + 3, x0=-4, h=1.
<|tool|>lean
import Mathlib
theorem t (p : ℝ → ℝ) (h1 : p = fun x : ℝ => 4 * x ^ 2 - 9 * x + 3) : (p (-4 + 1) - p (-4)) / 1 = -37 := by
  subst h1
  norm_num
<|/tool|>
<|A|>−37<|/A|><|endoftext|>
```

<!-- /W-READ records 36.1 -->

### 5.8 36.7 (W-READ, Lean)

`IsGreatest {v : ℝ | ∃ x : ℝ, x ∈ ({c₁, …} : Set ℝ) ∧ v = e}`: the
statement uses p once, so the function is written in place with no binder
(STYLE §5.2, L68), and an extremum of an expression in place is the §5.6
set-builder (L49), never the image `(f '' D)` of an unbound function. The
member is the first candidate that attains the maximum, then every
candidate's value is below it. The frame "Compute this
optimization on Interval. Values: …" does not say maximize or minimize, so
`exclude:` drops it (§8 B-2).

Largest admitted record of seeds 1-400: seed 328, 229 tokens.

```lane
stage: 36.7
lane: stage36_interval_optimization stage36_interval_optimization_edge
tool: lean
kind: value
type: int
hole-type: ℝ
exclude: search('^Compute this', q)
op: max_over_candidates(e1, d1)
```

<!-- W-READ records 36.7 -->

```record
stage: 36.7
lane: stage36_interval_optimization
seed: 2
source: sampler
tool: lean
kind: value
tokens: 218
---
Task (optimization on Interval): Maximize p over the candidate points. Setup: p(x)=2x^2 - 7x - 8, candidates=[-4,-2,2].
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, x ∈ ({-4, -2, 2} : Set ℝ) ∧ v = 2 * x ^ 2 - 7 * x - 8} 52 := by
  refine ⟨⟨-4, by norm_num, by norm_num⟩, ?_⟩
  rintro y ⟨x, h2, rfl⟩
  simp only [Set.mem_insert_iff, Set.mem_singleton_iff] at h2
  rcases h2 with rfl | rfl | rfl <;> norm_num
<|/tool|>
<|A|>52<|/A|><|endoftext|>
```

```record
stage: 36.7
lane: stage36_interval_optimization_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 217
---
Compute symbolically. Maximize p over the candidate points. Inputs: p(x)=2x^2 - x - 7, candidates=[-3,-1,2,3].
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, x ∈ ({-3, -1, 2, 3} : Set ℝ) ∧ v = 2 * x ^ 2 - x - 7} 14 := by
  refine ⟨⟨-3, by norm_num, by norm_num⟩, ?_⟩
  rintro y ⟨x, h2, rfl⟩
  simp only [Set.mem_insert_iff, Set.mem_singleton_iff] at h2
  rcases h2 with rfl | rfl | rfl | rfl <;> norm_num
<|/tool|>
<|A|>14<|/A|><|endoftext|>
```

```record
stage: 36.7
lane: stage36_interval_optimization
seed: 328
source: sampler
tool: lean
kind: value
tokens: 229
---
Task (optimization on Interval): Maximize p over the candidate points. Setup: p(x)=-8x^2 + 5x + 1, candidates=[-1,2,3,4].
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, x ∈ ({-1, 2, 3, 4} : Set ℝ) ∧ v = -8 * x ^ 2 + 5 * x + 1} (-12) := by
  refine ⟨⟨-1, by norm_num, by norm_num⟩, ?_⟩
  rintro y ⟨x, h2, rfl⟩
  simp only [Set.mem_insert_iff, Set.mem_singleton_iff] at h2
  rcases h2 with rfl | rfl | rfl | rfl <;> norm_num
<|/tool|>
<|A|>−12<|/A|><|endoftext|>
```

<!-- /W-READ records 36.7 -->

### 5.9 36.9 (W-READ, Lean)

The question asks for the integral "via FTC", so the proof is the
fundamental theorem of calculus: the antiderivative F with its `HasDerivAt`
chain, matched to the integrand by `congr_deriv` and `ring`, then
`intervalIntegral.integral_eq_sub_of_hasDerivAt` and `norm_num` on
F(b) − F(a).

Largest admitted record of seeds 1-400: seed 244, 309 tokens.

```lane
stage: 36.9
lane: stage36_definite_integral stage36_definite_integral_edge
tool: lean
kind: value
type: rational
hole-type: ℝ
op: definite_integral_ftc(e1)
```

<!-- W-READ records 36.9 -->

```record
stage: 36.9
lane: stage36_definite_integral
seed: 2
source: sampler
tool: lean
kind: value
tokens: 228
---
Work the exact case. Compute the definite integral via FTC. Data: ∫_{-2}^{1} (2x - 7) dx.
<|tool|>lean
import Mathlib
theorem t : (∫ x in (-2 : ℝ)..1, (2 * x - 7)) = -24 := by
  have h1 : ∀ x ∈ Set.uIcc (-2 : ℝ) 1,
      HasDerivAt (fun x : ℝ => x ^ 2 - 7 * x) (2 * x - 7) x := by
    intro x _
    refine ((hasDerivAt_pow 2 x).sub ((hasDerivAt_id' x).const_mul 7)).congr_deriv ?_
    ring
  rw [intervalIntegral.integral_eq_sub_of_hasDerivAt h1 (Continuous.intervalIntegrable (by fun_prop) _ _)]
  norm_num
<|/tool|>
<|A|>−24<|/A|><|endoftext|>
```

```record
stage: 36.9
lane: stage36_definite_integral_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 215
---
Compute the definite integral via FTC. Use the stated data: ∫_{0}^{4} (2x - 1) dx.
<|tool|>lean
import Mathlib
theorem t : (∫ x in (0 : ℝ)..4, (2 * x - 1)) = 12 := by
  have h1 : ∀ x ∈ Set.uIcc (0 : ℝ) 4,
      HasDerivAt (fun x : ℝ => x ^ 2 - x) (2 * x - 1) x := by
    intro x _
    refine ((hasDerivAt_pow 2 x).sub (hasDerivAt_id' x)).congr_deriv ?_
    ring
  rw [intervalIntegral.integral_eq_sub_of_hasDerivAt h1 (Continuous.intervalIntegrable (by fun_prop) _ _)]
  norm_num
<|/tool|>
<|A|>12<|/A|><|endoftext|>
```

```record
stage: 36.9
lane: stage36_definite_integral
seed: 244
source: sampler
tool: lean
kind: value
tokens: 309
---
Task (definite Integrals): Compute the definite integral via FTC. Setup: ∫_{-3}^{-1} (8x^2 + 9x + 3) dx.
<|tool|>lean
import Mathlib
theorem t : (∫ x in (-3 : ℝ)..(-1), (8 * x ^ 2 + 9 * x + 3)) = 118 / 3 := by
  have h1 : ∀ x ∈ Set.uIcc (-3 : ℝ) (-1),
      HasDerivAt (fun x : ℝ => 8 / 3 * x ^ 3 + 9 / 2 * x ^ 2 + 3 * x) (8 * x ^ 2 + 9 * x + 3) x := by
    intro x _
    refine ((((hasDerivAt_pow 3 x).const_mul (8 / 3)).add ((hasDerivAt_pow 2 x).const_mul (9 / 2))).add ((hasDerivAt_id' x).const_mul 3)).congr_deriv ?_
    ring
  rw [intervalIntegral.integral_eq_sub_of_hasDerivAt h1 (Continuous.intervalIntegrable (by fun_prop) _ _)]
  norm_num
<|/tool|>
<|A|>118/3<|/A|><|endoftext|>
```

<!-- /W-READ records 36.9 -->

## 6. Contract check

Each record lane has one op line; its predicate reads the data shape from the
question, and the op writes one proof text for every instance.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | 36.1, 36.3-36.9 and 36.13 write the polynomial (or f and g, or the integrand) in prose: 0/400 draws of each stage have a `$…$` span, so the transcriber reads no math span, and a number keeps only a unary minus (`- 7x` reads as 7; 30-307 draws a stage) and a coefficient 1 is not written (5-155 draws a stage). The sibling writes the data in `$…$` (`$p(x)=-8x^2 - 6x - 1$` reads as one equation span with every sign, measured); then the lanes can have Lean or Python records. 36.9 also needs a reading of `\int`: `$\int_{0}^{4} (2x - 1)\,dx$` is residue `unknown-command` today, so its sibling writes the integrand as `$p(x)=…$` and the bounds as numbers, or the transcriber gains the construct. | `ignored/spec03/w-c36/tools/reader_gap.py` (`evidence_reader_gap.txt`), `evidence_dollar_probe.txt`, census seeds 1-400 W-READ (2026-10-17): the prose reference `eN` reads these questions as they are, so no sibling is needed for reading; the Lean lanes wait on B-8 | does not block |
| B-2 | Every band-36 stage draws the frame "Compute this {subject}. Values: …" (35-58 of 400 a stage), which drops the question core: "Compute this sequences and Convergence Intuition. Values: a_n=n/(n+1), c=7/10." asks for nothing. 36.10 excludes it; 36.2 keeps it, because its data `lim_{x→a} …` is itself the request. The sibling frames keep the core. | `ignored/spec03/w-c36/evidence_frames36.txt` | does not block |
| B-3 | 36.11 "Sum the finite geometric series. Data: r=1/3, n=3." gives r and n only. The answer is Σ_{k=0}^{n−1} r^k (first term 1, n terms) on 400/400 draws, a convention the question does not state. The sibling states the series (`1 + r + … + r^{n−1}`, or the first term and the number of terms). | `_b_geometric_series`; census seeds 1-400 | blocks |
| B-4 | 36.12 "Find δ for the linear ε–δ atom. Data: f(x)=2x, ε=1/4." has no single answer: every 0 < δ ≤ ε/\|m\| makes \|f(x) − f(a)\| < ε when \|x − a\| < δ, and the question does not state a, the inequality, or that δ is the largest. The answer is ε/\|m\| on 400/400 draws. The sibling asks for the largest δ (an `IsGreatest` statement). | `_b_epsilon`; census seeds 1-400 | blocks |
| B-5 | 36.2 writes `x^2−-11x`, `+-25`, `x−-6` (a minus and then a signed number) on most draws. The statement keeps the question's text (N-58); the sibling writes `x^2+11x+30`. | census seeds 1-400 | does not block |
| B-6 | The "Edge case — …" and "Boundary …:" frames appear only on the edge lanes, which draw from the same builder as the standard lanes; the label tells the reader nothing the data does not. | `evidence_frames36.txt` | does not block |
| B-7 | Answer notation: 36.5 writes `y=1x+5` and `y=-7x+0`; 36.8 writes `1/2x^2 - 4x+C`, which reads as 1/(2x²) by precedence. A sibling with Python or Lean records needs one notation. | census seeds 1-400 | does not block |

| B-8 | (W-READ) 36.5 and 36.6 answer with a number pair or a direction and a number, so §6.1 sends them to the Lean probe first, and it is not done: 36.5 `HasDerivAt p m x0 ∧ p x0 = m * x0 + b` needs a reading of the answer `y=1x+5`, `y=-7x+0` into two holes (§8 B-7), and one hand draw failed at a `convert` step; 36.6 `StrictMonoOn p (Set.Iic s) ∧ StrictAntiOn p (Set.Ici s)` kernel-checked on 2 hand draws (`ignored/spec03/w-read/lean/probe5.lean.out`) and needs a verdict-and-value op (the direction is a label). 36.1, 36.7 and 36.9 are Lean records since `e` is in `lean.LEAN_PARAM_KINDS` (W-READ's Lean patch). | W-READ gate file R4 | blocks |

## 9. Conventions

- `wording:` is not used: every question number reaches the statement.
- 36.2's limit is on `nhdsWithin a {a}ᶜ`, the punctured neighbourhood; the
  quotient is not defined at a.

## 10. Open questions for the maintainer

- §8 B-1: answered by W-READ (2026-10-17). The transcriber gained the prose
  reference `eN`: one reader, inside `transcribe.py`, under the same
  precision rule as `mN` (a span the text does not decide is residue), and
  no `mN`/`nN`/`vN`/`dN`/`fN` reference moved on any draw (W-READ R3).
- §8 B-8: the Lean ops of 36.5 (two holes read from `y=mx+b`) and 36.6 (a
  direction label beside a value).

## 11. Not verified

- `lint_records.py` on this file: see the W-C36 gate file EVIDENCE N5.
- Lean: admission kernel-checked every admitted draw's record and its `u`/`ht` on the 3070 (gate N4).
- The `none` lanes' sibling tool (Lean or Python) is not probed: no sibling exists.
- The W-READ lanes (§5.3-5.6): `lint_records.py` and the admission of band 36 are in the W-READ gate file (N4,
  N5). Before admission, every variant of every draw of seeds 1-400 of the eight Python lanes was judged by
  admission's own judge; that is the AFTER admission's job too, so it is one check run twice, not two checks.
- The prose reader `eN` reads only the heads band 36 writes (`p(x)=`, `x0=`, `∫_{a}^{b} (e) dx`); no lane
  outside band 36 references it, so its reading of other bands' prose is measured (W-READ R1) and not trained.
- 36.3 and 36.8 have two program shapes each (`sympy.diff` / `Derivative.doit`, `sympy.integrate` /
  `Integral.doit`); `sympy.diff` reaches three shapes and more only across the band (36.3, 36.4, 36.13).
