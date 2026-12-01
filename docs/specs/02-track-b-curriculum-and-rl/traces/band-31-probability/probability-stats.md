# Trace family: probability_stats (band 31)

Status: NEW (2026-09-29, W2-B4). First family file for this module; before
this file `probability_stats.py` had zero coverage anywhere in the traces
tree. Lint result in §10.

Op lanes: migrated (Spec 03 T-605, W-CP, 2026-10-01). Ten of the eleven
Python lanes are op lanes (STYLE §8.5) over the band-31 ops of
`tool_records/ops/counting.py`; 31.12 stays a raw lane with `why-raw:`. The
parked W2-B4 pass was reviewed before the migration; its defects and what
each lane now drops by the question's shape are in §5.0.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract:
[STYLE.md](../STYLE.md) v2.4. Author: W2-B4 (2026-09-29). Measured at the
working tree, SmolLM2-135M tokenizer.

A **trace family** is a set of substages whose tool record has the same
shape up to parameters. One family, one file.

## 1. Substages covered

Generator module: `src/olympiad_data/generators/probability_stats.py`. Each
substage registers exactly one generator and draws exactly one lane
(`problem_type`); confirmed by `dump_lanes.py --list-module probability_stats.py`
and `--module probability_stats.py --seeds 60`.

| id | name | generator | lane | closed form |
|---|---|---|---|---|
| 31.1 | finite sample-space probability | `probability_stats_31_1` | `finite_sample_space_probability` | `\|A\|/\|Ω\|` — see §0 |
| 31.2 | union probability | `probability_stats_31_2` | `union_probability` | `(\|A\|+\|B\|−\|A∩B\|)/\|Ω\|` |
| 31.3 | conditional probability | `probability_stats_31_3` | `conditional_probability` | `\|A∩B\|/\|B\|`, `undefined` if `\|B\|=0` |
| 31.4 | Bayes update | `probability_stats_31_4` | `bayes_update` | `p1·l1/(p1·l1+p2·l2)`, `undefined` if the denominator is 0 |
| 31.5 | event independence | `probability_stats_31_5` | `event_independence` | `independent` iff `\|A∩B\|·\|Ω\| = \|A\|·\|B\|`, else `dependent` |
| 31.6 | expectation | `probability_stats_31_6` | `expectation_indicator_sum` | `Σvᵢwᵢ/Σwᵢ` — see §0 |
| 31.7 | variance | `probability_stats_31_7` | `variance_exact` | population variance of exactly 3 values |
| 31.8 | binomial distribution | `probability_stats_31_8` | `binomial_distribution` | `C(n,k)·pᵏ·(1−p)ⁿ⁻ᵏ` |
| 31.9 | geometric distribution | `probability_stats_31_9` | `geometric_distribution_lite` | `(1−p)ᵏ⁻¹·p` |
| 31.10 | descriptive statistics | `probability_stats_31_10` | `descriptive_statistics` | mean, median, mode, range of a variable-length list — see §0 |
| 31.11 | z-score | `probability_stats_31_11` | `z_score_normalization` | `(x−μ)/σ`, `undefined` if `σ=0` |
| 31.12 | confidence interval | `probability_stats_31_12` | `confidence_interval_arithmetic` | `[center−margin, center+margin]` |
| 31.13 | hypothesis test | `probability_stats_31_13` | `hypothesis_test_arithmetic` | `reject` iff `p ≤ α`, else `fail_to_reject` |
| 31.14 | covariance | `probability_stats_31_14` | `correlation_covariance` | population covariance of exactly 3 paired values |
| 31.15 | probability/statistics assembly | `probability_stats_31_15` | `probability_stats_proof_assembly` | `P(A)`, `P(Aᶜ)` — see §0 (same data shape as 31.1) |

No substage of this module goes to another family.

## 0. Four stages are `none`: variable-length lists STYLE cannot bind

STYLE.md §8.4.2/§8.4.3 fill a Python template's numeric slots by QUESTION
POSITION: `#qN` (the Nth number), `##k=qN..qM` or `qN..` (a run, fixed start,
either a fixed end or "to the last"). Every mechanism assumes each lane draws
a question of ONE fixed shape (a fixed count of numbers in fixed roles). Four
of this module's fifteen substages break that assumption, verified by
drawing each generator directly (`GeneratorRegistry.get(...).generate(...)`,
no lock needed, seeds 1-400, difficulty 1.0 — the same trick B4's design
phase used, `design/B4.md` §"Method note"):

- **31.1 / 31.15** (`Ω=[...]; A=[...]`, same two-list data shape). `Ω`'s size
  and `A`'s size are each drawn independently (`n = randint(4,10)`,
  `k = randint(1, n-1)`), giving **47 distinct `(|Ω|,|A|)` shapes over 400
  seeds**. `##1` (for `Ω`) would need a FIXED end position; `##2` (for `A`)
  can anchor "to the last" only because it is the last run, but `Ω`'s own
  length still varies underneath it with no fixed boundary to bind. A
  47-variant `alt=` list is not what STYLE's variant mechanism is for (R-A
  variants are alternative PROGRAMS for one shape, not one program per
  distinct list length), and 31.1 additionally answers a THIRD, unrelated
  outcome (`rejected:not_event`, drawn 57/400 = 14.25%, when `A` is
  constructed to contain an element outside `Ω`).
- **31.6** (`values=[...]; weights=[...]`, always equal length). Only 2
  distinct shapes exist over 400 seeds (`(2,2)`: 204/400; `(3,3)`: 196/400),
  which IS within reach of two `====` alternatives — I judged the two-template
  + differently-shaped-`bind:` construction too likely to be a silent
  grounding mismatch to ship without a kernel-level check this wave (Python
  has none; correctness here rests entirely on the linter's own fill+run,
  L84/L85), so I filed it `none` rather than guess. Sibling below is the same
  formula fixed at `m=3`.
- **31.10** (`values=[...]`, one list, 3 shapes: length 4/5/6, so the run
  mechanism (`##1=q1..`, anchored "to the last") DOES bind it). The blocker
  here is not shape count, it is the DSL answer's `mode` field: mode is
  "every value tied for the highest count", and there is no manifest-kept way
  to count occurrences and detect ties without a `for` loop or
  `collections.Counter` (not one of the four modules STYLE §4.2 allows).
  Mean/median/range alone ARE expressible (`sympy`/`math` only); mode is not.

**The maintainer policy check (root CLAUDE.md, "Python tool records"): does this
undercut R-B ("every useful call gets ≥3 shapes")?** No — R-B is about
covering the manifest's kept CALLS with enough program variety; it says
nothing about every CURRICULUM STAGE getting a record. A stage whose
question shape STYLE cannot bind is a stage without a tool record this wave,
not a call left under-covered (none of these four stages' formulas are the
only host of their calls; `sympy.Rational`, `sympy.binomial`, etc. are
already covered by the eleven `record` lanes below and by band 15/20).

```coverage
module: probability_stats.py
stage | lane | tool | status | note
31.1 | finite_sample_space_probability | none | none | §0: 47 distinct (size-of-Ω, size-of-A) shapes over seeds 1-400, no fixed-position bind; also a 3rd verdict outcome (rejected:not_event, 57/400); sibreq/B4.csv row 31.1
31.2 | union_probability | python | record | op lane `union_probability(n1, n2, n3, n4)` (§5)
31.3 | conditional_probability | python | record | op lane `conditional_probability(n1, n2)`; a B of size 0 (answer `undefined`) is excluded (§5.0 R-1)
31.4 | bayes_update | python | record | op lane `bayes_posterior(d1, d2)`; likelihood=[0,0] (answer `undefined`) and the two frames that name no hypothesis are excluded (§5.0 R-1, R-3)
31.5 | event_independence | python | record | op lane `independent_events(n1, n2, n3, n4)`; prints the labels (§5)
31.6 | expectation_indicator_sum | none | none | §0: two shapes (m=2 or m=3), judged not safe to ship without a Lean-side cross-check this wave; sibreq/B4.csv row 31.6
31.7 | variance_exact | python | record | op lane `population_variance(d1)`; the two frames that do not say population are excluded (§5.0 R-3)
31.8 | binomial_distribution | python | record | op lane `binomial_pmf(n1, n2, n3, n4)`; the two frames that name no quantity are excluded (§5.0 R-3)
31.9 | geometric_distribution_lite | python | record | op lane `geometric_pmf(n1, n2, n3)`; the two frames that do not say first success are excluded (§5.0 R-3)
31.10 | descriptive_statistics | none | none | §0: mode requires a frequency count with ties, no manifest-kept way to do it without a loop or collections.Counter; sibreq/B4.csv row 31.10
31.11 | z_score_normalization | python | record | op lane `z_score(n1, n2, n3)`; σ=0 (answer `undefined`) and μ=0 (the program would print a bare value, N-45) are excluded (§5.0 R-1, R-4)
31.12 | confidence_interval_arithmetic | python | record | raw lane with `why-raw:` (§5); center may be negative (signed ref); margin always >= 1
31.13 | hypothesis_test_arithmetic | python | record | op lane `hypothesis_decision(n1, n2, n3, n4)`; a p-value equal to α is excluded (§5.0 R-2)
31.14 | correlation_covariance | python | record | op lane `covariance(d1, d2)`; the two frames that do not say population are excluded (§5.0 R-3)
31.15 | probability_stats_proof_assembly | none | none | §0: same Ω/A data shape as 31.1 (same generator family), same 47-shape defect; sibreq/B4.csv row 31.15
```

## 2. Tool

`python` (STYLE.md §6.1 v2.4 R-C: bands 31 and 35 take Python without a
failed Lean probe). No Lean lane is attempted this wave.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 31.2 --seeds 1` (2026-09-29):

```text
Compute exactly for this union probability. Inputs: |Ω|=20; |A|=3; |B|=9; |A∩B|=0.
<|A|>
3/5
<|/A|>
```

## 5. Lane blocks and records

### 5.0 Review of the parked pass, and what the op lanes drop

The W2-B4 pass (2026-09-29) was parked unreviewed. Its lint passed, and its
22 records were right in value; the review found these defects:

- Every record carried the retired tool phrase (`Solve this in Python.`,
  Spec 03 R-10). The records are rendered again below.
- 31.3, 31.4 and 31.11 printed `undefined` through a branch on two
  literals: `print(sympy.Rational(2, 3) if 3 != 0 else 'undefined')` has a
  dead branch in every filled program (op-table §5 N-i, DESIGN-GUIDE N-35).
- 31.7 and 31.14 counted the values with `n = len((1, 4, 1))`, a tuple
  built only to give 3, and wrote every value of the list two or three times
  (`1 * 7 + 4 * 7 + 1 * 7`); the question's list `values=[1,4,1]` never
  reached the program as a list (N-32; the template had no `&k` slot, so L97
  checked nothing).
- Five lanes admitted questions whose frame names a topic in place of the
  quantity (R-3 below), and 31.13 admitted p-values equal to α (R-2).

Rejected-by-shape draws (seeds 1-400; admission names them
`template_excluded`; the counts are the AFTER admission's):

| id | lanes | what the question leaves open | predicate |
|---|---|---|---|
| R-1 | 31.3, 31.4, 31.11 | nothing; the answer is `undefined` (a B of size 0, likelihood=[0,0], σ=0), which no program prints without a branch on two literals (N-35) | `n[1] == 0`; `search(r'likelihood=\[0,0\]', q)`; `n[2] == 0` |
| R-2 | 31.13 | the tie rule: the answer is `reject` at p = α, and the question does not say whether p ≤ α or p < α rejects | `n[0] * n[3] == n[2] * n[1]` |
| R-3 | 31.4, 31.7, 31.8, 31.9, 31.14 | the quantity: `Solve this variance.` and `Compute exactly for this covariance.` drop the generator's question core, so population or sample (31.7, 31.14), P(X=k) or another quantity of the distribution (31.8), first success or failures before it (31.9), and which hypothesis (31.4) are not stated | `search(r'^(Solve this\|Compute exactly for this) ', q)` |
| R-4 | 31.11 | nothing; μ = 0 makes `x − μ` a no-op step that the compiler folds, and the program then prints a bare value (N-45) | `n[1] == 0` |

R-2 and R-3 are question defects (filed for the repair queue by the W-CP
report, not fixed here: R1). The frames of R-3 are kept where the topic
names one quantity: `union probability`, `conditional probability`, `event
independence`, `z-score`, `confidence interval arithmetic`,
`hypothesis-test arithmetic`.

### 5.1 Lane blocks

Each op's emitters are the program shapes (STYLE §8.5); the draw key picks
one per draw. `type:` and `read:` stay the lane's (the DSL answer's format
is the generator's).

```lane
stage: 31.2
lane: union_probability
tool: python
type: rational
op: union_probability(n1, n2, n3, n4)
```

`union_probability`: `sympy.Rational(|A| + |B| − |A∩B|, |Ω|)`, the same
with `Fraction`, or P(A) + P(B) − P(A∩B) as three Fractions.

```lane
stage: 31.3
lane: conditional_probability
tool: python
type: rational
exclude: n[1] == 0
op: conditional_probability(n1, n2)
```

`conditional_probability`: |A∩B| / |B| as a `sympy.Rational` or a
`Fraction`.

```lane
stage: 31.4
lane: bayes_update
tool: python
type: rational
exclude: search(r'likelihood=\[0,0\]', q)
exclude: search(r'^(Solve this|Compute exactly for this) ', q)
op: bayes_posterior(d1, d2)
```

`bayes_posterior`: the joint weights `[p * l for p, l in zip(prior,
likelihood)]`, the first over their sum (`Fraction` or `sympy.Rational`), or
the two products written out with the first bound.

```lane
stage: 31.5
lane: event_independence
tool: python
type: label
op: independent_events(n1, n2, n3, n4)
```

`independent_events`: P(A∩B) = P(A)P(B) by `Fraction` or `sympy.Rational`,
or the counts cross-multiplied, |A∩B|·|Ω| = |A|·|B|; prints `independent`
or `dependent`.

```lane
stage: 31.7
lane: variance_exact
tool: python
type: rational
exclude: search(r'^(Solve this|Compute exactly for this) ', q)
op: population_variance(d1)
```

`population_variance`: the list bound under the question's name `values`;
the mean squared deviation from a `sympy.Rational` mean, (nΣx² − (Σx)²)/n²
as a `Fraction`, or E[X²] − E[X]².

```lane
stage: 31.8
lane: binomial_distribution
tool: python
type: rational
exclude: search(r'^(Solve this|Compute exactly for this) ', q)
op: binomial_pmf(n1, n2, n3, n4)
```

`binomial_pmf`: p bound, then `sympy.binomial(n, k) * p ** k * (1 - p) **
(n - k)`, the same with `math.comb` and a `Fraction` p, or the probabilities
of the 0/1 outcome sequences with k successes summed over
`itertools.product`.

```lane
stage: 31.9
lane: geometric_distribution_lite
tool: python
type: rational
exclude: search(r'^(Solve this|Compute exactly for this) ', q)
op: geometric_pmf(n1, n2, n3)
```

`geometric_pmf`: p bound, then `(1 - p) ** (k - 1) * p` over `sympy.Rational`
or `Fraction`.

```lane
stage: 31.11
lane: z_score_normalization
tool: python
type: rational
exclude: n[2] == 0
exclude: n[1] == 0
op: z_score(n1, n2, n3)
```

`z_score`: `sympy.Rational(x - μ, σ)` or `Fraction(x - μ, σ)`; x keeps its
sign.

```lane
stage: 31.12
lane: confidence_interval_arithmetic
tool: python
type: list
bind: #1=s1 #2=s2
why-raw: not an op: the endpoints center − margin and center + margin are integer arithmetic with no library call to teach (the op-table §4 rule for closed forms over question numbers); the one other shape, `sympy.Interval`, prints an object the `list` reading of the DSL answer `[21,47]` does not read
---
print([#1 - #2, #1 + #2])
```

```lane
stage: 31.13
lane: hypothesis_test_arithmetic
tool: python
type: label
exclude: n[0] * n[3] == n[2] * n[1]
op: hypothesis_decision(n1, n2, n3, n4)
```

`hypothesis_decision`: `Fraction(p) <= Fraction(α)`, the same with
`sympy.Rational`, or the cross-multiplied numerators; prints `reject` or
`fail_to_reject`.

```lane
stage: 31.14
lane: correlation_covariance
tool: python
type: rational
read: covariance=$0 => $0
exclude: search(r'^(Solve this|Compute exactly for this) ', q)
op: covariance(d1, d2)
```

`covariance`: the lists bound under the question's names `xs`, `ys`;
(nΣxy − ΣxΣy)/n² as a `Fraction`, the mean of the centered products with
`sympy.Rational` means, or E[XY] − E[X]E[Y].

### 5.2 Records

Rendered by `make_record.py --batch` (2026-10-01): per op lane, admitted
seeds of seeds 1-400 that pick each program variant (the first such seed
where the variant applies).

```record
stage: 31.2
lane: union_probability
seed: 1
source: sampler
tool: python
kind: value
tokens: 72
---
Compute exactly for this union probability. Inputs: |Ω|=20; |A|=3; |B|=9; |A∩B|=0.
<|tool|>python
from fractions import Fraction
print(Fraction(3 + 9, 20))
<|/tool|>
<|A|>3/5<|/A|><|endoftext|>
```

```record
stage: 31.2
lane: union_probability
seed: 3
source: sampler
tool: python
kind: value
tokens: 78
---
Compute exactly for this union probability. Inputs: |Ω|=16; |A|=5; |B|=12; |A∩B|=5.
<|tool|>python
import sympy
print(sympy.Rational(5 + 12 - 5, 16))
<|/tool|>
<|A|>3/4<|/A|><|endoftext|>
```

```record
stage: 31.2
lane: union_probability
seed: 5
source: sampler
tool: python
kind: value
tokens: 93
---
Compute exactly for this union probability. Inputs: |Ω|=19; |A|=12; |B|=17; |A∩B|=10.
<|tool|>python
from fractions import Fraction
print(Fraction(12, 19) + Fraction(17, 19) - Fraction(10, 19))
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 31.3
lane: conditional_probability
seed: 1
source: sampler
tool: python
kind: value
tokens: 60
---
conditional probability. Compute the conditional probability P(A|B). Setup: |A∩B|=2; |B|=3.
<|tool|>python
from fractions import Fraction
print(Fraction(2, 3))
<|/tool|>
<|A|>2/3<|/A|><|endoftext|>
```

```record
stage: 31.3
lane: conditional_probability
seed: 6
source: sampler
tool: python
kind: value
tokens: 62
---
Task (conditional probability): Compute the conditional probability P(A|B). Given |A∩B|=2; |B|=3.
<|tool|>python
import sympy
print(sympy.Rational(2, 3))
<|/tool|>
<|A|>2/3<|/A|><|endoftext|>
```

```record
stage: 31.4
lane: bayes_update
seed: 4
source: sampler
tool: python
kind: value
tokens: 93
---
Bayes update. Compute the finite Bayes posterior P(A∣D) for hypothesis A. Setup: prior=[1,4]; likelihood=[4,2].
<|tool|>python
import sympy
joint = [p * l for p, l in zip([1, 4], [4, 2])]
print(sympy.Rational(joint[0], sum(joint)))
<|/tool|>
<|A|>1/3<|/A|><|endoftext|>
```


```record
stage: 31.4
lane: bayes_update
seed: 6
source: sampler
tool: python
kind: value
tokens: 88
---
Compute the finite Bayes posterior P(A∣D) for hypothesis A. Data: prior=[1,4]; likelihood=[3,1].
<|tool|>python
from fractions import Fraction
joint = [p * l for p, l in zip([1, 4], [3, 1])]
print(Fraction(joint[0], sum(joint)))
<|/tool|>
<|A|>3/7<|/A|><|endoftext|>
```

```record
stage: 31.4
lane: bayes_update
seed: 12
source: sampler
tool: python
kind: value
tokens: 75
---
Compute the finite Bayes posterior P(A∣D) for hypothesis A. Data: prior=[5,3]; likelihood=[2,4].
<|tool|>python
import sympy
joint = 5 * 2
print(sympy.Rational(joint, joint + 3 * 4))
<|/tool|>
<|A|>5/11<|/A|><|endoftext|>
```

```record
stage: 31.5
lane: event_independence
seed: 1
source: sampler
tool: python
kind: value
tokens: 77
---
Decide whether the two finite events A and B are independent. Use the stated ledger: |Ω|=6; |A|=2; |B|=3; |A∩B|=2.
<|tool|>python
print('independent' if 2 * 6 == 2 * 3 else 'dependent')
<|/tool|>
<|A|>dependent<|/A|><|endoftext|>
```

```record
stage: 31.5
lane: event_independence
seed: 2
source: sampler
tool: python
kind: value
tokens: 105
---
Task (event independence): Decide whether the two finite events A and B are independent. Given |Ω|=4; |A|=2; |B|=2; |A∩B|=2.
<|tool|>python
import sympy
print('independent' if sympy.Rational(2, 4) == sympy.Rational(2, 4) * sympy.Rational(2, 4) else 'dependent')
<|/tool|>
<|A|>dependent<|/A|><|endoftext|>
```

```record
stage: 31.5
lane: event_independence
seed: 3
source: sampler
tool: python
kind: value
tokens: 97
---
event independence. Decide whether the two finite events A and B are independent. Setup: |Ω|=8; |A|=4; |B|=6; |A∩B|=3.
<|tool|>python
from fractions import Fraction
print('independent' if Fraction(3, 8) == Fraction(4, 8) * Fraction(6, 8) else 'dependent')
<|/tool|>
<|A|>independent<|/A|><|endoftext|>
```

```record
stage: 31.7
lane: variance_exact
seed: 2
source: sampler
tool: python
kind: value
tokens: 88
---
Work the exact finite case. Compute the exact population variance of the finite list. Data: values=[0,1,1].
<|tool|>python
import sympy
values = [0, 1, 1]
print(sum((x - sympy.Rational(sum(values), len(values))) ** 2 for x in values) / len(values))
<|/tool|>
<|A|>2/9<|/A|><|endoftext|>
```

```record
stage: 31.7
lane: variance_exact
seed: 6
source: sampler
tool: python
kind: value
tokens: 87
---
Compute the exact population variance of the finite list. Data: values=[1,7,4].
<|tool|>python
from fractions import Fraction
values = [1, 7, 4]
print(Fraction(len(values) * sum(x ** 2 for x in values) - sum(values) ** 2, len(values) ** 2))
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

```record
stage: 31.7
lane: variance_exact
seed: 11
source: sampler
tool: python
kind: value
tokens: 90
---
Compute the exact population variance of the finite list. Here the finite data is values=[8,7,7].
<|tool|>python
from fractions import Fraction
values = [8, 7, 7]
print(Fraction(sum(x ** 2 for x in values), len(values)) - Fraction(sum(values), len(values)) ** 2)
<|/tool|>
<|A|>2/9<|/A|><|endoftext|>
```

```record
stage: 31.8
lane: binomial_distribution
seed: 4
source: sampler
tool: python
kind: value
tokens: 97
---
binomial distribution. Compute the exact binomial probability P(X=k). Setup: n=3; k=2; p=2/5.
<|tool|>python
from fractions import Fraction
import math
p = Fraction(2, 5)
print(math.comb(3, 2) * p ** 2 * (1 - p) ** (3 - 2))
<|/tool|>
<|A|>36/125<|/A|><|endoftext|>
```

```record
stage: 31.8
lane: binomial_distribution
seed: 5
source: sampler
tool: python
kind: value
tokens: 94
---
Compute the exact binomial probability P(X=k). Here the finite data is n=8; k=3; p=1/2.
<|tool|>python
import sympy
p = sympy.Rational(1, 2)
print(sympy.binomial(8, 3) * p ** 3 * (1 - p) ** (8 - 3))
<|/tool|>
<|A|>7/32<|/A|><|endoftext|>
```

```record
stage: 31.8
lane: binomial_distribution
seed: 7
source: sampler
tool: python
kind: value
tokens: 114
---
binomial distribution. Compute the exact binomial probability P(X=k). Setup: n=4; k=2; p=1/2.
<|tool|>python
from fractions import Fraction
import itertools
p = Fraction(1, 2)
print(sum(p ** sum(s) * (1 - p) ** (4 - sum(s)) for s in itertools.product((0, 1), repeat=4) if sum(s) == 2))
<|/tool|>
<|A|>3/8<|/A|><|endoftext|>
```

```record
stage: 31.9
lane: geometric_distribution_lite
seed: 2
source: sampler
tool: python
kind: value
tokens: 78
---
Work the exact finite case. Compute the first-success geometric probability P(X=k). Data: k=2; p=1/2.
<|tool|>python
import sympy
p = sympy.Rational(1, 2)
print((1 - p) ** (2 - 1) * p)
<|/tool|>
<|A|>1/4<|/A|><|endoftext|>
```

```record
stage: 31.9
lane: geometric_distribution_lite
seed: 7
source: sampler
tool: python
kind: value
tokens: 78
---
geometric distribution. Compute the first-success geometric probability P(X=k). Setup: k=3; p=1/5.
<|tool|>python
from fractions import Fraction
p = Fraction(1, 5)
print((1 - p) ** (3 - 1) * p)
<|/tool|>
<|A|>16/125<|/A|><|endoftext|>
```

```record
stage: 31.11
lane: z_score_normalization
seed: 1
source: sampler
tool: python
kind: value
tokens: 54
---
Compute exactly for this z-score. Inputs: x=-1; μ=4; σ=1.
<|tool|>python
from fractions import Fraction
print(Fraction(-1 - 4, 1))
<|/tool|>
<|A|>−5<|/A|><|endoftext|>
```

```record
stage: 31.11
lane: z_score_normalization
seed: 2
source: sampler
tool: python
kind: value
tokens: 65
---
Work the exact finite case. Compute the z-score z=(x−μ)/σ. Data: x=-5; μ=1; σ=1.
<|tool|>python
import sympy
print(sympy.Rational(-5 - 1, 1))
<|/tool|>
<|A|>−6<|/A|><|endoftext|>
```

```record
stage: 31.12
lane: confidence_interval_arithmetic
seed: 1
source: sampler
tool: python
kind: value
tokens: 61
---
confidence interval arithmetic. Compute the confidence-interval endpoints from center and margin. Setup: center=34; margin=13.
<|tool|>python
print([34 - 13, 34 + 13])
<|/tool|>
<|A|>[21,47]<|/A|><|endoftext|>
```

```record
stage: 31.12
lane: confidence_interval_arithmetic
seed: 3
source: sampler
tool: python
kind: value
tokens: 60
---
Work the exact finite case. Compute the confidence-interval endpoints from center and margin. Data: center=14; margin=3.
<|tool|>python
print([14 - 3, 14 + 3])
<|/tool|>
<|A|>[11,17]<|/A|><|endoftext|>
```

```record
stage: 31.13
lane: hypothesis_test_arithmetic
seed: 1
source: sampler
tool: python
kind: value
tokens: 78
---
Compute exactly for this hypothesis-test arithmetic. Inputs: p=5/10; α=8/10.
<|tool|>python
from fractions import Fraction
print('reject' if Fraction(5, 10) <= Fraction(8, 10) else 'fail_to_reject')
<|/tool|>
<|A|>reject<|/A|><|endoftext|>
```

```record
stage: 31.13
lane: hypothesis_test_arithmetic
seed: 2
source: sampler
tool: python
kind: value
tokens: 80
---
Solve this hypothesis-test arithmetic. Values: p=2/10; α=6/10.
<|tool|>python
import sympy
print('reject' if sympy.Rational(2, 10) <= sympy.Rational(6, 10) else 'fail_to_reject')
<|/tool|>
<|A|>reject<|/A|><|endoftext|>
```

```record
stage: 31.13
lane: hypothesis_test_arithmetic
seed: 4
source: sampler
tool: python
kind: value
tokens: 77
---
hypothesis-test arithmetic. Compare the p-value to the significance threshold α. Setup: p=7/10; α=5/20.
<|tool|>python
print('reject' if 7 * 20 <= 5 * 10 else 'fail_to_reject')
<|/tool|>
<|A|>fail_to_reject<|/A|><|endoftext|>
```

```record
stage: 31.14
lane: correlation_covariance
seed: 1
source: sampler
tool: python
kind: value
tokens: 126
---
Compute the exact covariance Cov(x,y) of the paired sample. Use the stated ledger: xs=[1,4,1]; ys=[7,7,7].
<|tool|>python
from fractions import Fraction
xs = [1, 4, 1]
ys = [7, 7, 7]
print(Fraction(len(xs) * sum(x * y for x, y in zip(xs, ys)) - sum(xs) * sum(ys), len(xs) ** 2))
<|/tool|>
<|A|>covariance=0<|/A|><|endoftext|>
```

```record
stage: 31.14
lane: correlation_covariance
seed: 2
source: sampler
tool: python
kind: value
tokens: 138
---
Task (covariance): Compute the exact covariance Cov(x,y) of the paired sample. Given xs=[0,1,1]; ys=[5,2,4].
<|tool|>python
import sympy
xs = [0, 1, 1]
ys = [5, 2, 4]
print(sum((x - sympy.Rational(sum(xs), len(xs))) * (y - sympy.Rational(sum(ys), len(ys))) for x, y in zip(xs, ys)) / len(xs))
<|/tool|>
<|A|>covariance=−4/9<|/A|><|endoftext|>
```

```record
stage: 31.14
lane: correlation_covariance
seed: 4
source: sampler
tool: python
kind: value
tokens: 132
---
Compute the exact covariance Cov(x,y) of the paired sample. Data: xs=[1,6,7]; ys=[2,1,1].
<|tool|>python
from fractions import Fraction
xs = [1, 6, 7]
ys = [2, 1, 1]
print(Fraction(sum(x * y for x, y in zip(xs, ys)), len(xs)) - Fraction(sum(xs), len(xs)) * Fraction(sum(ys), len(ys)))
<|/tool|>
<|A|>covariance=−11/9<|/A|><|endoftext|>
```

## 10. Lint

T-605 (W-CP, 2026-10-01), in a worktree at HEAD `29984ba` with only the
T-605 files changed, the four band-15 files, band 20 and this file in one run:

```text
$ OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= flock /tmp/olympiad-phaseB-local.lock \
    ./.venv/bin/python scripts/trace_design/lint_records.py --jobs 2 \
    band-15-combinatorics/*.md band-20-combinatorics/deep-strategy.md band-31-probability/probability-stats.md
  band-31-probability/probability-stats.md: python 29/29 pass, lean 0/0 pass, beside exemplars 0/0 pass, controls 0/0 pass
== raw-template Python lanes per band (L100): band 15 13/13, band 20 5/5, band 31 1/1
SUMMARY PASS (v2 rules): admissible records 203 (203 pass, 0 fail; python 86/86, lean 117/117), beside design exemplars (NOT admissible) 18/18, controls 24/24, violations 0
```

The parked file as W2-B4 left it failed the same lint: 22 L12 violations,
one per record (the retired tool phrase, R-10).

The first T-605 lint failed one record with L28 (`joint = 3`: the factor 1 of
`3 * 1` folds away and leaves a bound numeral). `bayes_posterior`'s
two-product emitter now steps aside when a factor is 1, and
`test_no_program_binds_a_numeral` checks every variant of every parity case.

## 11. Not verified

- No Lean lane for any of the eleven `record` stages (STYLE.md §6.1 v2.4
  lets bands 31 and 35 carry Python without a failed Lean probe).
- 31.6, 31.10 and 31.15 stay `none` (§0); 31.1 too. The T-605 migration did
  not revisit those calls.
- The R-3 exclusion keeps the topic-only frames of six lanes whose topic
  names one quantity. For 31.5 and 31.13 the question does not state the
  labels (`independent`/`dependent`, `reject`/`fail_to_reject`); the core
  sentence does not state them either, so the frame was not the cause and
  the labels stay learned from the stage.
- The generator writes a lower-case title at the start of one frame
  (`binomial distribution. Compute ...`, 432 of the 4,400 draws of seeds
  1-400). Reported as a question defect, not fixed (R1).
- The ops' references are second routes, but they are mine: a mistake I
  made the same way in an emitter and its reference passes parity. The hand
  values in `tests/tool_records/ops/test_counting_ops.py` are the check on
  that, for two instances per op.
