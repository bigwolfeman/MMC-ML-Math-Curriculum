# Trace family: algebra.quadratic

Status: migrated to [STYLE.md](../STYLE.md) v2.1 (2026-09-26, wave-2 agent W2A; v2 by G1). The lint result is in the W2A note at the end of §11.

Op lanes: migrated (Spec 03 T-602, W-56, 2026-10-01). Every Python lane block states `op:` lines (STYLE §8.5) or `why-raw:`; a program quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Pilot author: Design-04-quadratic (2026-09-25). Standardized by: Std-06 (2026-09-26). Migrated to v2 by: G1 (2026-09-26). Measured at `3aecfb7`, SmolLM2-135M tokenizer, sympy 1.14.0.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file.

This family answers with **several values**: two roots or one repeated root.
The tool program is one line of `sympy.solve` for every lane. The guess is the
DSL answer (STYLE.md §3), and the linter reads it as a set.

The finding that shapes this file: the five substages share one question
bank, and none of the templates names a method. So one visible tool question
maps to two different guesses (`x = −1, 1` from a factoring stage,
`x = (0 ± √4)/2` from a formula stage). That is a non-unique target. **13 of the
21 lanes are `beside`**: their tool records use a corrected sibling question
that names the method (§8 B-1). The other 8 lanes can never produce a colliding
polynomial and keep status `record`.

## 1. Substages covered

All five generators live in `src/olympiad_data/generators/algebra/quadratic.py`.
Every question comes from one template bank (`_qquestion`, :688): `Solve $P = 0$.`,
`Determine the solution set for $P = 0$.`, `Resolve the quadratic equation $P = 0$.`,
`Find all roots of $P = 0$.`

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 6.5.1 | Quadratic Factor Simple | `alg_quad_factor_simple` (`ResidualQuadFactorSimpleGenerator`, :706) | monic, integer roots; lanes zero root, distinct, boundary (roots up to ±100), repeated, both negative |
| 6.5.2 | Quadratic Factor Leading | `alg_quad_factor_lead` (:753) | leading coefficient 2-12, or up to 99 in the boundary lane (which also draws `a = 1`, §8 B-4); integer roots in ±30 |
| 6.5.3 | Quadratic Formula Rational | `alg_quad_formula_rational` (:857) | monic, perfect-square discriminant, so the roots are integers |
| 6.5.4 | Quadratic Formula Irrational | `alg_quad_formula_irrational` (:873) | monic, non-square discriminant, irrational conjugate pair |
| 6.5.5 | Quadratic Large Coefficients | `alg_quad_lg` (:889) | monic, `|b|` up to about 400, discriminant up to 10,000; rational or irrational by lane |

The DSL channel has two answer notations: factoring stages write the root set
(`x = −6, 11`), formula stages write `x = (−b ± √D)/2` unevaluated. The tool
program is the same for both.

Not covered: `quadratic_factoring`, `quadratic_formula`, `quadratic_equation`
(:27, :245, :549) report stage `"6"`, not a leaf substage, and
`GeneratorRegistry.for_stage` for 6.5.1-6.5.5 returns only the five above.
`algebra/algebra_core.py:1909-2297` registers the same five names; the
`override=True` registrations in `quadratic.py` shadow them (§8 B-8). No lane has
a negative discriminant, so "no real roots" never occurs here.

Coverage (every lane of the module over seeds 1-400; lane counts from
`dump_lanes.py --seeds 400`):

```coverage
module: algebra/quadratic.py
stage | lane | tool | status | note
6.5.1 | factor_simple_zero_root | python | beside | §8 B-1: same question as a 6.5.3/6.5.5 formula draw with a different answer
6.5.1 | factor_simple_distinct | python | beside | §8 B-1
6.5.1 | factor_simple_boundary | python | beside | §8 B-1
6.5.1 | factor_simple_repeated | python | beside | §8 B-1
6.5.1 | factor_simple_negative_roots | python | beside | §8 B-1
6.5.2 | factor_lead_negative | python | record | leading coefficient ≥ 2; no formula stage emits it
6.5.2 | factor_lead_ac | python | record | leading coefficient ≥ 2
6.5.2 | factor_lead_repeated | python | record | leading coefficient ≥ 2
6.5.2 | factor_lead_boundary | python | beside | §8 B-1, B-4: draws a = 1, then collides with the formula stages
6.5.3 | formula_rational_unit_discriminant | python | beside | §8 B-1: same question as a 6.5.1 factoring draw with a different answer
6.5.3 | formula_rational_zero_discriminant | python | beside | §8 B-1
6.5.3 | formula_rational_boundary_discriminant | python | beside | §8 B-1
6.5.3 | formula_rational_negative_b | python | beside | §8 B-1
6.5.4 | formula_irrational_negative_b | python | record | irrational roots; no factoring stage emits it
6.5.4 | formula_irrational_prime_d | python | record |
6.5.4 | formula_irrational_large_d | python | record |
6.5.4 | formula_irrational_unit_a | python | record |
6.5.5 | quad_large_negative_b | python | beside | §8 B-1
6.5.5 | quad_large_boundary | python | beside | §8 B-1
6.5.5 | quad_large_zero_b | python | beside | §8 B-1
6.5.5 | quad_large_irrational | python | record | irrational roots
```

## 2. Tool

`python` for every lane. Band 6 is in bands 0-8, where STYLE.md §6.1 fixes Python.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds 1 2 3 --payload`
(difficulty 1.0), kept from the pilot. Seeds 8 (6.5.4) and 11 (6.5.5) are added
because seeds 1-3 contain no radical that simplifies. `cert_payload` and
`symbolic_answer` are `None` for every draw. `numeric_answer` is the smaller
root for 6.5.1/6.5.2 and `None` for 6.5.3-6.5.5. The token counts cover the
formatted text, which has no EOS.

### 6.5.1 (factoring shape)

```text
===== seed 1  tokens 91  answer 'x = 0, 37'
Solve $x^2 − 37x = 0$.
<|S|>
<|0|> $x^2 − 37x = 0$
<|1|> $p + q = 37, pq = 0$
<|2|> $(x)(x − 37) = 0$
<|3|> $x = 0, 37$
<|/S|>
<|A|>
x = 0, 37
<|/A|>

===== seed 2  tokens 103  answer 'x = −6, 11'
Determine the solution set for $x^2 − 5x − 66 = 0$.
<|S|>
<|0|> $x^2 − 5x − 66 = 0$
<|1|> $p + q = 5, pq = −66$
<|2|> $(x + 6)(x − 11) = 0$
<|3|> $x = −6, 11$
<|/S|>
<|A|>
x = −6, 11
<|/A|>

===== seed 3  tokens 94  answer 'x = 0, 38'
Determine the solution set for $x^2 − 38x = 0$.
<|S|>
<|0|> $x^2 − 38x = 0$
<|1|> $p + q = 38, pq = 0$
<|2|> $(x)(x − 38) = 0$
<|3|> $x = 0, 38$
<|/S|>
<|A|>
x = 0, 38
<|/A|>
```

### 6.5.2

```text
===== seed 1  tokens 119  answer 'x = −28, −3'
Resolve the quadratic equation $11x^2 + 341x + 924 = 0$.
<|S|>
<|0|> $11x^2 + 341x + 924 = 0$
<|1|> $ac = 10,164, b = 341$
<|2|> $11(x + 28)(x + 3) = 0$
<|3|> $x = −28, −3$
<|/S|>
<|A|>
x = −28, −3
<|/A|>

===== seed 2  tokens 102  answer 'x = −3, 6'
Determine the solution set for $3x^2 − 9x − 54 = 0$.
<|S|>
<|0|> $3x^2 − 9x − 54 = 0$
<|1|> $ac = −162, b = −9$
<|2|> $3(x + 3)(x − 6) = 0$
<|3|> $x = −3, 6$
<|/S|>
<|A|>
x = −3, 6
<|/A|>

===== seed 3  tokens 123  answer 'x = −30, −18'
Solve $11x^2 + 528x + 5,940 = 0$.
<|S|>
<|0|> $11x^2 + 528x + 5,940 = 0$
<|1|> $ac = 65,340, b = 528$
<|2|> $11(x + 30)(x + 18) = 0$
<|3|> $x = −30, −18$
<|/S|>
<|A|>
x = −30, −18
<|/A|>
```

### 6.5.3 (formula shape)

```text
===== seed 1  tokens 118  answer 'x = (−37 ± √1)/2'
Solve $x^2 + 37x + 342 = 0$.
<|S|>
<|0|> $x^2 + 37x + 342 = 0$
<|1|> $D = b^2 − 4ac$
<|2|> $D = (37)^2 − 4(1)(342)$
<|3|> $D = 1$
<|4|> $x = (−37 ± √1)/2$
<|/S|>
<|A|>
x = (−37 ± √1)/2
<|/A|>

===== seed 2  tokens 108  answer 'x = (4 ± √0)/2'
Find all roots of $x^2 − 4x + 4 = 0$.
<|S|>
<|0|> $x^2 − 4x + 4 = 0$
<|1|> $D = b^2 − 4ac$
<|2|> $D = (−4)^2 − 4(1)(4)$
<|3|> $D = 0$
<|4|> $x = (4 ± √0)/2$
<|/S|>
<|A|>
x = (4 ± √0)/2
<|/A|>

===== seed 3  tokens 121  answer 'x = (−37 ± √1)/2'
Determine the solution set for $x^2 + 37x + 342 = 0$.
<|S|>
<|0|> $x^2 + 37x + 342 = 0$
<|1|> $D = b^2 − 4ac$
<|2|> $D = (37)^2 − 4(1)(342)$
<|3|> $D = 1$
<|4|> $x = (−37 ± √1)/2$
<|/S|>
<|A|>
x = (−37 ± √1)/2
<|/A|>
```

### 6.5.4

```text
===== seed 1  tokens 123  answer 'x = (55 ± √293)/2'
Solve $x^2 − 55x + 683 = 0$.
<|S|>
<|0|> $x^2 − 55x + 683 = 0$
<|1|> $D = b^2 − 4ac$
<|2|> $D = (−55)^2 − 4(1)(683)$
<|3|> $D = 293$
<|4|> $x = (55 ± √293)/2$
<|/S|>
<|A|>
x = (55 ± √293)/2
<|/A|>

===== seed 2  tokens 112  answer 'x = (5 ± √41)/2'
Find all roots of $x^2 − 5x − 4 = 0$.
<|S|>
<|0|> $x^2 − 5x − 4 = 0$
<|1|> $D = b^2 − 4ac$
<|2|> $D = (−5)^2 − 4(1)(−4)$
<|3|> $D = 41$
<|4|> $x = (5 ± √41)/2$
<|/S|>
<|A|>
x = (5 ± √41)/2
<|/A|>

===== seed 3  tokens 125  answer 'x = (35 ± √305)/2'
Find all roots of $x^2 − 35x + 230 = 0$.
<|S|>
<|0|> $x^2 − 35x + 230 = 0$
<|1|> $D = b^2 − 4ac$
<|2|> $D = (−35)^2 − 4(1)(230)$
<|3|> $D = 305$
<|4|> $x = (35 ± √305)/2$
<|/S|>
<|A|>
x = (35 ± √305)/2
<|/A|>

===== seed 8  tokens 111  answer 'x = (6 ± √24)/2'
Find all roots of $x^2 − 6x + 3 = 0$.
<|S|>
<|0|> $x^2 − 6x + 3 = 0$
<|1|> $D = b^2 − 4ac$
<|2|> $D = (−6)^2 − 4(1)(3)$
<|3|> $D = 24$
<|4|> $x = (6 ± √24)/2$
<|/S|>
<|A|>
x = (6 ± √24)/2
<|/A|>
```

### 6.5.5

```text
===== seed 1  tokens 143  answer 'x = (392 ± √5,184)/2'
Solve $x^2 − 392x + 37,120 = 0$.
<|S|>
<|0|> $x^2 − 392x + 37,120 = 0$
<|1|> $D = b^2 − 4ac$
<|2|> $D = (−392)^2 − 4(1)(37,120)$
<|3|> $D = 5,184$
<|4|> $x = (392 ± √5,184)/2$
<|/S|>
<|A|>
x = (392 ± √5,184)/2
<|/A|>

===== seed 2  tokens 119  answer 'x = (42 ± √4)/2'
Find all roots of $x^2 − 42x + 440 = 0$.
<|S|>
<|0|> $x^2 − 42x + 440 = 0$
<|1|> $D = b^2 − 4ac$
<|2|> $D = (−42)^2 − 4(1)(440)$
<|3|> $D = 4$
<|4|> $x = (42 ± √4)/2$
<|/S|>
<|A|>
x = (42 ± √4)/2
<|/A|>

===== seed 3  tokens 145  answer 'x = (279 ± √5,625)/2'
Find all roots of $x^2 − 279x + 18,054 = 0$.
<|S|>
<|0|> $x^2 − 279x + 18,054 = 0$
<|1|> $D = b^2 − 4ac$
<|2|> $D = (−279)^2 − 4(1)(18,054)$
<|3|> $D = 5,625$
<|4|> $x = (279 ± √5,625)/2$
<|/S|>
<|A|>
x = (279 ± √5,625)/2
<|/A|>

===== seed 11  tokens 141  answer 'x = (−286 ± √888)/2'
Resolve the quadratic equation $x^2 + 286x + 20,227 = 0$.
<|S|>
<|0|> $x^2 + 286x + 20,227 = 0$
<|1|> $D = b^2 − 4ac$
<|2|> $D = (286)^2 − 4(1)(20,227)$
<|3|> $D = 888$
<|4|> $x = (−286 ± √888)/2$
<|/S|>
<|A|>
x = (−286 ± √888)/2
<|/A|>
```

## 4. Instance and IR

Facts and relations in `olympiad.ir.2` terms:

```text
x     : symbol                         NEW fact kind, see gap 1
p     := a·x^2 + b·x + c               Fact.value: SymExpr, the question's polynomial, literals inlined
roots := sym solve(p, x)               Relation.kind = sym
query := roots
answer_type = set                      elements: integers or quadratic surds
```

Example, 6.5.2 seed 2: `p := 3x^2 − 9x − 54`, `roots = {−3, 6}`. The program is
`sympy.solve(p, x)` printed as returned (STYLE.md §4.4, "unordered
collection"). The comparator reads the printed list without order, so sympy's
own order (descending on 41% of irrational pairs, pilot measurement) never
reaches a training target.

IR gaps this family exposes:

1. **No symbol fact.** ir.2 has `Fraction | SymExpr` values but no "unknown"
   fact. The compiler needs one to emit `x = sympy.symbols('x')`. Proposal:
   `Fact.kind = symbol`, the name taken from the question, an assumption only
   when the question states a domain (STYLE.md §4.3).
2. **The SymExpr printer must give the question's term order.** The program
   transcribes the question polynomial (STYLE.md §4.3). Every question here is
   in descending degree (`_qpoly`, :621), so a descending-degree printer is
   enough, and `ast.unparse` fixes the spacing.

Where the values are today:

| substage | values | file:line |
|---|---|---|
| 6.5.1 | roots `r1, r2` drawn and sorted, then `b, c = -(r1 + r2), r1 * r2` | `quadratic.py:729-741` |
| 6.5.2 | `a`, sorted `r1, r2`, then `b, c = -a * (r1 + r2), a * r1 * r2` | `quadratic.py:768-776` |
| 6.5.3-6.5.5 | `d` drawn first, then `b` by parity, `c = (b * b - d) // 4` (a = 1) | `quadratic.py:834-843` |

To emit IR, each generator exposes `(a, b, c)` and the variable name (always `x`
today). The answer string is built by an f-string at `:743`, `:779`, `:846`.
The beside siblings of §8 build it from `symbolic/solve.py::quadratic_solve_ledger`
instead, which returns the roots exact and ascending, a double root once.

## 5. Tool records

Every record below is rendered by `scripts/trace_design/make_record.py` from the
live draw and checked by `scripts/trace_design/lint_records.py`. The question is
the sampler's (or, for `source: beside`, the labelled correction of that draw);
the phrase and its position come from the seed (STYLE.md §2.1); the program runs
in a fresh `./.venv/bin/python -I` with no prelude; the printed list equals the
guess under the `set` comparator.

One body shape for every lane:

```text
import sympy
x = sympy.symbols('x')
print(sympy.solve(?p, x))
```

`?p` is the question's left side with `= 0` dropped, transcribed per STYLE.md
§4.3: ASCII `-`, separators removed (`5,940` → `5940`), `*` and `**`, the
coefficient 1 omitted as the question omits it, layout by the printer of
STYLE.md §4.1 (`11 * x ** 2 + 341 * x + 924`). `x` is a sympy symbol, which the
names rule exempts (STYLE.md §4.3).

**Lane templates.** The question drops a term whose coefficient is 0 and
writes a coefficient 1 as `x`, so `?p` has eight shapes: monic with
`bx + c`, `x + c`, `c` only, `bx` only, `x` only, nothing (`x^2 = 0`), and
non-monic with `bx + c` or `c` only. Each lane block lists the shapes that
lane draws, in that order, separated by `====` (STYLE.md §8.4.2: the question's
own expression changes shape). The shapes per lane were counted over seeds
1-3,000 of each substage (the non-monic `bx` only and `x + c` shapes never
occur). A template writes the coefficients as `#k` slots, not `#qN`, because
their position among the question numbers moves with the shape; see the linter
note in §11. Every lane declares `wording: 0`: the `= 0` of the standard form,
which `sympy.solve` assumes (STYLE.md §8.4.1 names this case).

**Sweep.** A scratch script (`/tmp/claude-1000/phaseB/G1/sweep.py`, not
committed) built the program of every draw from the question text alone,
matched it against the lane templates with the linter's matcher, ran it, and
compared the value with the guess through the linter's comparator: seeds
1-3,000 of all five substages (15,000 draws; a beside lane checks its corrected
question and sibling answer), 0 mismatches, 0 template misses. Worst-case
record tokens over seeds 1-400 (v2 phrase; the body did not change from v1, so
the v1 form has the same count):

| lane | status | tokens | seed | lane | status | tokens | seed |
|---|---|---:|---:|---|---|---:|---:|
| 6.5.1 zero_root | beside | 79 | 107 | 6.5.3 unit_discriminant | beside | 94 | 161 |
| 6.5.1 distinct | beside | 93 | 160 | 6.5.3 zero_discriminant | beside | 89 | 160 |
| 6.5.1 boundary | beside | 96 | 141 | 6.5.3 boundary_discriminant | beside | 96 | 278 |
| 6.5.1 repeated | beside | 90 | 278 | 6.5.3 negative_b | beside | 94 | 251 |
| 6.5.1 negative_roots | beside | 93 | 251 | 6.5.4 negative_b | record | 92 | 107 |
| 6.5.2 lead_negative | record | 99 | 161 | 6.5.4 prime_d | record | 93 | 66 |
| 6.5.2 lead_ac | record | 100 | 160 | 6.5.4 large_d | record | 93 | 369 |
| 6.5.2 lead_repeated | record | 96 | 71 | 6.5.4 unit_a | record | 95 | 251 |
| 6.5.2 lead_boundary | beside | 107 | 251 | 6.5.5 large_negative_b | beside | 101 | 107 |
| | | | | 6.5.5 large_boundary | beside | 102 | 66 |
| | | | | 6.5.5 large_zero_b | beside | 86 | 341 |
| | | | | 6.5.5 large_irrational | record | 102 | 189 |

A beside count is the corrected question with the sibling answer.

Two `read:` patterns cover the two DSL answer notations:

| answer notation | lanes | `read:` |
|---|---|---|
| root set `x = −6, 11`, or `x = 26` for a double root | the three `record` factoring lanes of 6.5.2 | `x = $0 => {$0}` |
| `x = (−b ± √D)/2` | 6.5.4, `quad_large_irrational` | `x = ($0 ± √$1)/$2 => {($0 - sqrt($1))/$2, ($0 + sqrt($1))/$2}` |

The second pattern captures `D` without its `√`, so a `D` with a thousands
separator (`√5,184`) reads as one integer. No `record` lane emits such a `D`
in seeds 1-400 (the 6.5.5 lanes that do are `beside`), but the pattern is safe
for it.

A beside record's guess is the sibling answer in the canonical notation of
STYLE.md §3.1 (REVIEW-1 M-5): the root set `{−19, −18}`, ascending, a double
root once (`{−10}`). It reads as a set with no `read:` pattern.

Seeds: the pilot's seeds 1-3 (and 8, 11) wherever they fall in the lane, else
the lane's first seed in 1-400, v1's largest instance by polynomial length, and
the lane's largest record by token count over seeds 1-400 (table above). No
record exceeds 107 tokens.

### 6.5.1

All five lanes are `beside` (§8 B-1). The corrected question appends `by factoring`; the answer is the old DSL answer's root set in §3.1 notation (`x = −6, 11` becomes `{−6, 11}`).

```lane
stage: 6.5.1
lane: factor_simple_zero_root
tool: python
type: set
wording: 0
op: roots(m1, v1)
```

```record
stage: 6.5.1
lane: factor_simple_zero_root
seed: 1
source: beside
tool: python
kind: value
note: §8 B-1: the question names the method (by factoring); the answer in §3.1 set notation (B-2)
tokens: 69
---
Solve $x^2 − 37x = 0$ by factoring.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 - 37 * x, x))
<|/tool|>
<|A|>{0, 37}<|/A|><|endoftext|>
```

```record
stage: 6.5.1
lane: factor_simple_zero_root
seed: 3
source: beside
tool: python
kind: value
note: §8 B-1: the question names the method (by factoring); the answer in §3.1 set notation (B-2)
tokens: 72
---
Determine the solution set for $x^2 − 38x = 0$ by factoring.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 - 38 * x, x))
<|/tool|>
<|A|>{0, 38}<|/A|><|endoftext|>
```

```record
stage: 6.5.1
lane: factor_simple_zero_root
seed: 107
source: beside
tool: python
kind: value
note: §8 B-1: the question names the method (by factoring); the answer in §3.1 set notation (B-2)
tokens: 72
---
Resolve the quadratic equation $x^2 − 40x = 0$ by factoring.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 - 40 * x, x))
<|/tool|>
<|A|>{0, 40}<|/A|><|endoftext|>
```

```lane
stage: 6.5.1
lane: factor_simple_distinct
tool: python
type: set
wording: 0
op: roots(m1, v1)
```

```record
stage: 6.5.1
lane: factor_simple_distinct
seed: 2
source: beside
tool: python
kind: value
note: §8 B-1: the question names the method (by factoring); the answer in §3.1 set notation (B-2)
tokens: 88
---
Determine the solution set for $x^2 − 5x − 66 = 0$ by factoring.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x ** 2 - 5 * x - 66, 0), x))
<|/tool|>
<|A|>{−6, 11}<|/A|><|endoftext|>
```

```record
stage: 6.5.1
lane: factor_simple_distinct
seed: 14
source: beside
tool: python
kind: value
note: §8 B-1: the question names the method (by factoring); the answer in §3.1 set notation (B-2)
tokens: 86
---
Determine the solution set for $x^2 − 74x + 1,360 = 0$ by factoring.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 - 74 * x + 1360, x))
<|/tool|>
<|A|>{34, 40}<|/A|><|endoftext|>
```

```record
stage: 6.5.1
lane: factor_simple_distinct
seed: 160
source: beside
tool: python
kind: value
note: §8 B-1: the question names the method (by factoring); the answer in §3.1 set notation (B-2)
tokens: 84
---
Determine the solution set for $x^2 + 21x − 396 = 0$ by factoring.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 + 21 * x - 396, x))
<|/tool|>
<|A|>{−33, 12}<|/A|><|endoftext|>
```

```lane
stage: 6.5.1
lane: factor_simple_boundary
tool: python
type: set
wording: 0
op: roots(m1, v1)
```

```record
stage: 6.5.1
lane: factor_simple_boundary
seed: 5
source: beside
tool: python
kind: value
note: §8 B-1: the question names the method (by factoring); the answer in §3.1 set notation (B-2)
tokens: 92
---
Resolve the quadratic equation $x^2 + 25x − 306 = 0$ by factoring.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x ** 2 + 25 * x - 306, 0), x))
<|/tool|>
<|A|>{−34, 9}<|/A|><|endoftext|>
```

```record
stage: 6.5.1
lane: factor_simple_boundary
seed: 53
source: beside
tool: python
kind: value
note: §8 B-1: the question names the method (by factoring); the answer in §3.1 set notation (B-2)
tokens: 98
---
Resolve the quadratic equation $x^2 − 130x + 3,000 = 0$ by factoring.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x ** 2 - 130 * x + 3000, 0), x))
<|/tool|>
<|A|>{30, 100}<|/A|><|endoftext|>
```

```record
stage: 6.5.1
lane: factor_simple_boundary
seed: 141
source: beside
tool: python
kind: value
note: §8 B-1: the question names the method (by factoring); the answer in §3.1 set notation (B-2)
tokens: 90
---
Resolve the quadratic equation $x^2 + 131x + 3,100 = 0$ by factoring.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 + 131 * x + 3100, x))
<|/tool|>
<|A|>{−100, −31}<|/A|><|endoftext|>
```

```lane
stage: 6.5.1
lane: factor_simple_repeated
tool: python
type: set
wording: 0
op: roots(m1, v1)
```

```record
stage: 6.5.1
lane: factor_simple_repeated
seed: 7
source: beside
tool: python
kind: value
note: §8 B-1: the question names the method (by factoring); the answer in §3.1 set notation (B-2)
tokens: 77
---
Solve $x^2 + 20x + 100 = 0$ by factoring.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 + 20 * x + 100, x))
<|/tool|>
<|A|>{−10}<|/A|><|endoftext|>
```

```record
stage: 6.5.1
lane: factor_simple_repeated
seed: 98
source: beside
tool: python
kind: value
note: §8 B-1: the question names the method (by factoring); the answer in §3.1 set notation (B-2)
tokens: 91
---
Determine the solution set for $x^2 − 74x + 1,369 = 0$ by factoring.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x ** 2 - 74 * x + 1369, 0), x))
<|/tool|>
<|A|>{37}<|/A|><|endoftext|>
```

```record
stage: 6.5.1
lane: factor_simple_repeated
seed: 278
source: beside
tool: python
kind: value
note: §8 B-1: the question names the method (by factoring); the answer in §3.1 set notation (B-2)
tokens: 83
---
Resolve the quadratic equation $x^2 + 64x + 1,024 = 0$ by factoring.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 + 64 * x + 1024, x))
<|/tool|>
<|A|>{−32}<|/A|><|endoftext|>
```

```lane
stage: 6.5.1
lane: factor_simple_negative_roots
tool: python
type: set
wording: 0
op: roots(m1, v1)
```

```record
stage: 6.5.1
lane: factor_simple_negative_roots
seed: 9
source: beside
tool: python
kind: value
note: §8 B-1: the question names the method (by factoring); the answer in §3.1 set notation (B-2)
tokens: 84
---
Determine the solution set for $x^2 + 64x + 960 = 0$ by factoring.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 + 64 * x + 960, x))
<|/tool|>
<|A|>{−40, −24}<|/A|><|endoftext|>
```

```record
stage: 6.5.1
lane: factor_simple_negative_roots
seed: 11
source: beside
tool: python
kind: value
note: §8 B-1: the question names the method (by factoring); the answer in §3.1 set notation (B-2)
tokens: 96
---
Resolve the quadratic equation $x^2 + 66x + 1,080 = 0$ by factoring.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x ** 2 + 66 * x + 1080, 0), x))
<|/tool|>
<|A|>{−36, −30}<|/A|><|endoftext|>
```

```record
stage: 6.5.1
lane: factor_simple_negative_roots
seed: 251
source: beside
tool: python
kind: value
note: §8 B-1: the question names the method (by factoring); the answer in §3.1 set notation (B-2)
tokens: 84
---
Resolve the quadratic equation $x^2 + 62x + 925 = 0$ by factoring.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 + 62 * x + 925, x))
<|/tool|>
<|A|>{−37, −25}<|/A|><|endoftext|>
```

### 6.5.2

`factor_lead_negative`, `factor_lead_ac` and `factor_lead_repeated` are `record`. `factor_lead_boundary` is `beside` (§8 B-1, B-4); its beside records use non-monic draws, since the sibling never draws `a = 1`.

```lane
stage: 6.5.2
lane: factor_lead_negative factor_lead_ac factor_lead_repeated
tool: python
type: set
read: x = $0 => {$0}
wording: 0
op: roots(m1, v1)
```

```record
stage: 6.5.2
lane: factor_lead_negative
seed: 1
source: sampler
tool: python
kind: value
tokens: 87
---
Resolve the quadratic equation $11x^2 + 341x + 924 = 0$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(11 * x ** 2 + 341 * x + 924, x))
<|/tool|>
<|A|>x = −28, −3<|/A|><|endoftext|>
```

```record
stage: 6.5.2
lane: factor_lead_negative
seed: 3
source: sampler
tool: python
kind: value
tokens: 97
---
Solve $11x^2 + 528x + 5,940 = 0$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(11 * x ** 2 + 528 * x + 5940, 0), x))
<|/tool|>
<|A|>x = −30, −18<|/A|><|endoftext|>
```

```record
stage: 6.5.2
lane: factor_lead_negative
seed: 26
source: sampler
tool: python
kind: value
tokens: 99
---
Resolve the quadratic equation $12x^2 + 300x + 1,512 = 0$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(12 * x ** 2 + 300 * x + 1512, 0), x))
<|/tool|>
<|A|>x = −18, −7<|/A|><|endoftext|>
```

```record
stage: 6.5.2
lane: factor_lead_negative
seed: 161
source: sampler
tool: python
kind: value
tokens: 99
---
Resolve the quadratic equation $10x^2 + 350x + 1,740 = 0$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(10 * x ** 2 + 350 * x + 1740, 0), x))
<|/tool|>
<|A|>x = −29, −6<|/A|><|endoftext|>
```

```record
stage: 6.5.2
lane: factor_lead_ac
seed: 2
source: sampler
tool: python
kind: value
tokens: 87
---
Determine the solution set for $3x^2 − 9x − 54 = 0$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(3 * x ** 2 - 9 * x - 54, 0), x))
<|/tool|>
<|A|>x = −3, 6<|/A|><|endoftext|>
```

```record
stage: 6.5.2
lane: factor_lead_ac
seed: 215
source: sampler
tool: python
kind: value
tokens: 90
---
Solve $12x^2 + 696x + 10,080 = 0$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(12 * x ** 2 + 696 * x + 10080, x))
<|/tool|>
<|A|>x = −30, −28<|/A|><|endoftext|>
```

```record
stage: 6.5.2
lane: factor_lead_ac
seed: 160
source: sampler
tool: python
kind: value
tokens: 100
---
Resolve the quadratic equation $10x^2 − 190x − 3,300 = 0$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(10 * x ** 2 - 190 * x - 3300, 0), x))
<|/tool|>
<|A|>x = −11, 30<|/A|><|endoftext|>
```

```record
stage: 6.5.2
lane: factor_lead_repeated
seed: 5
source: sampler
tool: python
kind: value
tokens: 82
---
Solve $7x^2 − 364x + 4,732 = 0$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(7 * x ** 2 - 364 * x + 4732, x))
<|/tool|>
<|A|>x = 26<|/A|><|endoftext|>
```

```record
stage: 6.5.2
lane: factor_lead_repeated
seed: 71
source: sampler
tool: python
kind: value
tokens: 87
---
Determine the solution set for $10x^2 − 400x + 4,000 = 0$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(10 * x ** 2 - 400 * x + 4000, x))
<|/tool|>
<|A|>x = 20<|/A|><|endoftext|>
```

```lane
stage: 6.5.2
lane: factor_lead_boundary
tool: python
type: set
wording: 0
op: roots(m1, v1)
```

```record
stage: 6.5.2
lane: factor_lead_boundary
seed: 9
source: beside
tool: python
kind: value
note: §8 B-1, B-4: the question names the method (by factoring); the sibling never draws a = 1; the answer in §3.1 set notation (B-2)
tokens: 93
---
Resolve the quadratic equation $11x^2 + 297x + 1,210 = 0$ by factoring.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(11 * x ** 2 + 297 * x + 1210, x))
<|/tool|>
<|A|>{−22, −5}<|/A|><|endoftext|>
```

```record
stage: 6.5.2
lane: factor_lead_boundary
seed: 68
source: beside
tool: python
kind: value
note: §8 B-1, B-4: the question names the method (by factoring); the sibling never draws a = 1; the answer in §3.1 set notation (B-2)
tokens: 98
---
Resolve the quadratic equation $99x^2 − 4,950x + 59,400 = 0$ by factoring.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(99 * x ** 2 - 4950 * x + 59400, x))
<|/tool|>
<|A|>{20, 30}<|/A|><|endoftext|>
```

```record
stage: 6.5.2
lane: factor_lead_boundary
seed: 251
source: beside
tool: python
kind: value
note: §8 B-1, B-4: the question names the method (by factoring); the sibling never draws a = 1; the answer in §3.1 set notation (B-2)
tokens: 98
---
Resolve the quadratic equation $99x^2 − 1,089x − 15,048 = 0$ by factoring.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(99 * x ** 2 - 1089 * x - 15048, x))
<|/tool|>
<|A|>{−8, 19}<|/A|><|endoftext|>
```

### 6.5.3

All four lanes are `beside`. The corrected question appends `with the quadratic formula`; the answer is the evaluated root set in §3.1 notation (§8 B-2).

```lane
stage: 6.5.3
lane: formula_rational_unit_discriminant
tool: python
type: set
wording: 0
op: roots(m1, v1)
```

```record
stage: 6.5.3
lane: formula_rational_unit_discriminant
seed: 1
source: beside
tool: python
kind: value
note: §8 B-1, B-2: the question names the method; the answer is the evaluated root set in §3.1 set notation
tokens: 83
---
Solve $x^2 + 37x + 342 = 0$ with the quadratic formula.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 + 37 * x + 342, x))
<|/tool|>
<|A|>{−19, −18}<|/A|><|endoftext|>
```

```record
stage: 6.5.3
lane: formula_rational_unit_discriminant
seed: 3
source: beside
tool: python
kind: value
note: §8 B-1, B-2: the question names the method; the answer is the evaluated root set in §3.1 set notation
tokens: 95
---
Determine the solution set for $x^2 + 37x + 342 = 0$ with the quadratic formula.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x ** 2 + 37 * x + 342, 0), x))
<|/tool|>
<|A|>{−19, −18}<|/A|><|endoftext|>
```

```record
stage: 6.5.3
lane: formula_rational_unit_discriminant
seed: 161
source: beside
tool: python
kind: value
note: §8 B-1, B-2: the question names the method; the answer is the evaluated root set in §3.1 set notation
tokens: 85
---
Resolve the quadratic equation $x^2 − 35x + 306 = 0$ with the quadratic formula.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 - 35 * x + 306, x))
<|/tool|>
<|A|>{17, 18}<|/A|><|endoftext|>
```

```lane
stage: 6.5.3
lane: formula_rational_zero_discriminant
tool: python
type: set
wording: 0
op: roots(m1, v1)
```

```record
stage: 6.5.3
lane: formula_rational_zero_discriminant
seed: 2
source: beside
tool: python
kind: value
note: §8 B-1, B-2: the question names the method; the answer is the evaluated root set in §3.1 set notation
tokens: 73
---
Find all roots of $x^2 − 4x + 4 = 0$ with the quadratic formula.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 - 4 * x + 4, x))
<|/tool|>
<|A|>{2}<|/A|><|endoftext|>
```

```record
stage: 6.5.3
lane: formula_rational_zero_discriminant
seed: 29
source: beside
tool: python
kind: value
note: §8 B-1, B-2: the question names the method; the answer is the evaluated root set in §3.1 set notation
tokens: 82
---
Determine the solution set for $x^2 + 22x + 121 = 0$ with the quadratic formula.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 + 22 * x + 121, x))
<|/tool|>
<|A|>{−11}<|/A|><|endoftext|>
```

```record
stage: 6.5.3
lane: formula_rational_zero_discriminant
seed: 160
source: beside
tool: python
kind: value
note: §8 B-1, B-2: the question names the method; the answer is the evaluated root set in §3.1 set notation
tokens: 80
---
Find all roots of $x^2 − 32x + 256 = 0$ with the quadratic formula.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 - 32 * x + 256, x))
<|/tool|>
<|A|>{16}<|/A|><|endoftext|>
```

```lane
stage: 6.5.3
lane: formula_rational_boundary_discriminant
tool: python
type: set
wording: 0
op: roots(m1, v1)
```

```record
stage: 6.5.3
lane: formula_rational_boundary_discriminant
seed: 5
source: beside
tool: python
kind: value
note: §8 B-1, B-2: the question names the method; the answer is the evaluated root set in §3.1 set notation
tokens: 92
---
Solve $x^2 + 51x + 620 = 0$ with the quadratic formula.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x ** 2 + 51 * x + 620, 0), x))
<|/tool|>
<|A|>{−31, −20}<|/A|><|endoftext|>
```

```record
stage: 6.5.3
lane: formula_rational_boundary_discriminant
seed: 45
source: beside
tool: python
kind: value
note: §8 B-1, B-2: the question names the method; the answer is the evaluated root set in §3.1 set notation
tokens: 89
---
Determine the solution set for $x^2 − 31x − 2,210 = 0$ with the quadratic formula.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 - 31 * x - 2210, x))
<|/tool|>
<|A|>{−34, 65}<|/A|><|endoftext|>
```

```record
stage: 6.5.3
lane: formula_rational_boundary_discriminant
seed: 278
source: beside
tool: python
kind: value
note: §8 B-1, B-2: the question names the method; the answer is the evaluated root set in §3.1 set notation
tokens: 98
---
Resolve the quadratic equation $x^2 − 16x − 2,436 = 0$ with the quadratic formula.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x ** 2 - 16 * x - 2436, 0), x))
<|/tool|>
<|A|>{−42, 58}<|/A|><|endoftext|>
```

```lane
stage: 6.5.3
lane: formula_rational_negative_b
tool: python
type: set
wording: 0
op: roots(m1, v1)
```

```record
stage: 6.5.3
lane: formula_rational_negative_b
seed: 9
source: beside
tool: python
kind: value
note: §8 B-1, B-2: the question names the method; the answer is the evaluated root set in §3.1 set notation
tokens: 85
---
Determine the solution set for $x^2 − 23x − 248 = 0$ with the quadratic formula.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 - 23 * x - 248, x))
<|/tool|>
<|A|>{−8, 31}<|/A|><|endoftext|>
```

```record
stage: 6.5.3
lane: formula_rational_negative_b
seed: 251
source: beside
tool: python
kind: value
note: §8 B-1, B-2: the question names the method; the answer is the evaluated root set in §3.1 set notation
tokens: 85
---
Resolve the quadratic equation $x^2 − 48x + 432 = 0$ with the quadratic formula.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 - 48 * x + 432, x))
<|/tool|>
<|A|>{12, 36}<|/A|><|endoftext|>
```

### 6.5.4

All four lanes are `record`. The guess is the unsimplified DSL answer, value-correct (seed 8: `(6 ± √24)/2` = `3 ± √6`, §8 B-3).

```lane
stage: 6.5.4
lane: formula_irrational_negative_b formula_irrational_prime_d formula_irrational_large_d formula_irrational_unit_a
tool: python
type: set
read: x = ($0 ± √$1)/$2 => {($0 - sqrt($1))/$2, ($0 + sqrt($1))/$2}
wording: 0
op: roots(m1, v1)
```

```record
stage: 6.5.4
lane: formula_irrational_negative_b
seed: 1
source: sampler
tool: python
kind: value
tokens: 91
---
Solve $x^2 − 55x + 683 = 0$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x ** 2 - 55 * x + 683, 0), x))
<|/tool|>
<|A|>x = (55 ± √293)/2<|/A|><|endoftext|>
```

```record
stage: 6.5.4
lane: formula_irrational_negative_b
seed: 3
source: sampler
tool: python
kind: value
tokens: 84
---
Find all roots of $x^2 − 35x + 230 = 0$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 - 35 * x + 230, x))
<|/tool|>
<|A|>x = (35 ± √305)/2<|/A|><|endoftext|>
```

```record
stage: 6.5.4
lane: formula_irrational_negative_b
seed: 8
source: sampler
tool: python
kind: value
tokens: 76
---
Find all roots of $x^2 − 6x + 3 = 0$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 - 6 * x + 3, x))
<|/tool|>
<|A|>x = (6 ± √24)/2<|/A|><|endoftext|>
```

```record
stage: 6.5.4
lane: formula_irrational_negative_b
seed: 18
source: sampler
tool: python
kind: value
tokens: 94
---
Determine the solution set for $x^2 − 30x + 140 = 0$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x ** 2 - 30 * x + 140, 0), x))
<|/tool|>
<|A|>x = (30 ± √340)/2<|/A|><|endoftext|>
```

```record
stage: 6.5.4
lane: formula_irrational_negative_b
seed: 107
source: sampler
tool: python
kind: value
tokens: 94
---
Determine the solution set for $x^2 − 49x + 538 = 0$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x ** 2 - 49 * x + 538, 0), x))
<|/tool|>
<|A|>x = (49 ± √249)/2<|/A|><|endoftext|>
```

```record
stage: 6.5.4
lane: formula_irrational_prime_d
seed: 2
source: sampler
tool: python
kind: value
tokens: 85
---
Find all roots of $x^2 − 5x − 4 = 0$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x ** 2 - 5 * x - 4, 0), x))
<|/tool|>
<|A|>x = (5 ± √41)/2<|/A|><|endoftext|>
```

```record
stage: 6.5.4
lane: formula_irrational_prime_d
seed: 14
source: sampler
tool: python
kind: value
tokens: 94
---
Determine the solution set for $x^2 − 61x + 842 = 0$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x ** 2 - 61 * x + 842, 0), x))
<|/tool|>
<|A|>x = (61 ± √353)/2<|/A|><|endoftext|>
```

```record
stage: 6.5.4
lane: formula_irrational_prime_d
seed: 66
source: sampler
tool: python
kind: value
tokens: 95
---
Resolve the quadratic equation $x^2 + 27x + 134 = 0$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x ** 2 + 27 * x + 134, 0), x))
<|/tool|>
<|A|>x = (−27 ± √193)/2<|/A|><|endoftext|>
```

```record
stage: 6.5.4
lane: formula_irrational_large_d
seed: 5
source: sampler
tool: python
kind: value
tokens: 81
---
Solve $x^2 + 23x + 35 = 0$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 + 23 * x + 35, x))
<|/tool|>
<|A|>x = (−23 ± √389)/2<|/A|><|endoftext|>
```

```record
stage: 6.5.4
lane: formula_irrational_large_d
seed: 36
source: sampler
tool: python
kind: value
tokens: 86
---
Determine the solution set for $x^2 + 61x + 879 = 0$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 + 61 * x + 879, x))
<|/tool|>
<|A|>x = (−61 ± √205)/2<|/A|><|endoftext|>
```

```record
stage: 6.5.4
lane: formula_irrational_large_d
seed: 369
source: sampler
tool: python
kind: value
tokens: 85
---
Resolve the quadratic equation $x^2 − 39x + 315 = 0$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 - 39 * x + 315, x))
<|/tool|>
<|A|>x = (39 ± √261)/2<|/A|><|endoftext|>
```

```record
stage: 6.5.4
lane: formula_irrational_unit_a
seed: 9
source: sampler
tool: python
kind: value
tokens: 80
---
Solve $x^2 − 17x + 24 = 0$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 - 17 * x + 24, x))
<|/tool|>
<|A|>x = (17 ± √193)/2<|/A|><|endoftext|>
```

```record
stage: 6.5.4
lane: formula_irrational_unit_a
seed: 11
source: sampler
tool: python
kind: value
tokens: 95
---
Resolve the quadratic equation $x^2 + 54x + 657 = 0$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x ** 2 + 54 * x + 657, 0), x))
<|/tool|>
<|A|>x = (−54 ± √288)/2<|/A|><|endoftext|>
```

```record
stage: 6.5.4
lane: formula_irrational_unit_a
seed: 251
source: sampler
tool: python
kind: value
tokens: 86
---
Resolve the quadratic equation $x^2 + 47x + 503 = 0$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 + 47 * x + 503, x))
<|/tool|>
<|A|>x = (−47 ± √197)/2<|/A|><|endoftext|>
```

### 6.5.5

`quad_large_irrational` is `record`; the three rational lanes are `beside`, corrected as in 6.5.3.

```lane
stage: 6.5.5
lane: quad_large_negative_b
tool: python
type: set
wording: 0
op: roots(m1, v1)
```

```record
stage: 6.5.5
lane: quad_large_negative_b
seed: 1
source: beside
tool: python
kind: value
note: §8 B-1, B-2: the question names the method; the answer is the evaluated root set in §3.1 set notation
tokens: 91
---
Solve $x^2 − 392x + 37,120 = 0$ with the quadratic formula.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 - 392 * x + 37120, x))
<|/tool|>
<|A|>{160, 232}<|/A|><|endoftext|>
```

```record
stage: 6.5.5
lane: quad_large_negative_b
seed: 3
source: beside
tool: python
kind: value
note: §8 B-1, B-2: the question names the method; the answer is the evaluated root set in §3.1 set notation
tokens: 93
---
Find all roots of $x^2 − 279x + 18,054 = 0$ with the quadratic formula.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 - 279 * x + 18054, x))
<|/tool|>
<|A|>{102, 177}<|/A|><|endoftext|>
```

```record
stage: 6.5.5
lane: quad_large_negative_b
seed: 18
source: beside
tool: python
kind: value
note: §8 B-1, B-2: the question names the method; the answer is the evaluated root set in §3.1 set notation
tokens: 94
---
Resolve the quadratic equation $x^2 − 339x + 28,674 = 0$ with the quadratic formula.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 - 339 * x + 28674, x))
<|/tool|>
<|A|>{162, 177}<|/A|><|endoftext|>
```

```record
stage: 6.5.5
lane: quad_large_negative_b
seed: 107
source: beside
tool: python
kind: value
note: §8 B-1, B-2: the question names the method; the answer is the evaluated root set in §3.1 set notation
tokens: 94
---
Resolve the quadratic equation $x^2 − 297x + 20,492 = 0$ with the quadratic formula.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 - 297 * x + 20492, x))
<|/tool|>
<|A|>{109, 188}<|/A|><|endoftext|>
```

```lane
stage: 6.5.5
lane: quad_large_boundary
tool: python
type: set
wording: 0
op: roots(m1, v1)
```

```record
stage: 6.5.5
lane: quad_large_boundary
seed: 2
source: beside
tool: python
kind: value
note: §8 B-1, B-2: the question names the method; the answer is the evaluated root set in §3.1 set notation
tokens: 84
---
Find all roots of $x^2 − 42x + 440 = 0$ with the quadratic formula.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 - 42 * x + 440, x))
<|/tool|>
<|A|>{20, 22}<|/A|><|endoftext|>
```

```record
stage: 6.5.5
lane: quad_large_boundary
seed: 19
source: beside
tool: python
kind: value
note: §8 B-1, B-2: the question names the method; the answer is the evaluated root set in §3.1 set notation
tokens: 103
---
Determine the solution set for $x^2 − 260x + 16,899 = 0$ with the quadratic formula.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x ** 2 - 260 * x + 16899, 0), x))
<|/tool|>
<|A|>{129, 131}<|/A|><|endoftext|>
```

```record
stage: 6.5.5
lane: quad_large_boundary
seed: 66
source: beside
tool: python
kind: value
note: §8 B-1, B-2: the question names the method; the answer is the evaluated root set in §3.1 set notation
tokens: 104
---
Resolve the quadratic equation $x^2 + 222x + 12,296 = 0$ with the quadratic formula.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x ** 2 + 222 * x + 12296, 0), x))
<|/tool|>
<|A|>{−116, −106}<|/A|><|endoftext|>
```

```lane
stage: 6.5.5
lane: quad_large_zero_b
tool: python
type: set
wording: 0
op: roots(m1, v1)
```

```record
stage: 6.5.5
lane: quad_large_zero_b
seed: 5
source: beside
tool: python
kind: value
note: §8 B-1, B-2: the question names the method; the answer is the evaluated root set in §3.1 set notation
tokens: 78
---
Determine the solution set for $x^2 − 2,304 = 0$ with the quadratic formula.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 - 2304, x))
<|/tool|>
<|A|>{−48, 48}<|/A|><|endoftext|>
```

```record
stage: 6.5.5
lane: quad_large_zero_b
seed: 341
source: beside
tool: python
kind: value
note: §8 B-1, B-2: the question names the method; the answer is the evaluated root set in §3.1 set notation
tokens: 86
---
Find all roots of $x^2 − 1,369 = 0$ with the quadratic formula.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x ** 2 - 1369, 0), x))
<|/tool|>
<|A|>{−37, 37}<|/A|><|endoftext|>
```

```lane
stage: 6.5.5
lane: quad_large_irrational
tool: python
type: set
read: x = ($0 ± √$1)/$2 => {($0 - sqrt($1))/$2, ($0 + sqrt($1))/$2}
wording: 0
op: roots(m1, v1)
```

```record
stage: 6.5.5
lane: quad_large_irrational
seed: 9
source: sampler
tool: python
kind: value
tokens: 99
---
Find all roots of $x^2 − 191x + 8,963 = 0$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x ** 2 - 191 * x + 8963, 0), x))
<|/tool|>
<|A|>x = (191 ± √629)/2<|/A|><|endoftext|>
```

```record
stage: 6.5.5
lane: quad_large_irrational
seed: 11
source: sampler
tool: python
kind: value
tokens: 103
---
Resolve the quadratic equation $x^2 + 286x + 20,227 = 0$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x ** 2 + 286 * x + 20227, 0), x))
<|/tool|>
<|A|>x = (−286 ± √888)/2<|/A|><|endoftext|>
```

```record
stage: 6.5.5
lane: quad_large_irrational
seed: 189
source: sampler
tool: python
kind: value
tokens: 103
---
Resolve the quadratic equation $x^2 + 294x + 21,572 = 0$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x ** 2 + 294 * x + 21572, 0), x))
<|/tool|>
<|A|>x = (−294 ± √148)/2<|/A|><|endoftext|>
```

## 6. Contract check

The question fixes the program exactly, given STYLE.md.

| choice | fixed by | status |
|---|---|---|
| method | STYLE.md §4.3: the program checks the definition; `sympy.solve` whatever method the question names (the beside questions name one) | fixed by rule |
| symbol line | `x = sympy.symbols('x')`, the question's variable, no assumption (no question states a domain; every discriminant here is ≥ 0) | fixed by the question and rule |
| polynomial | the question's left side, transcribed (§5) | fixed by the question |
| equation form | `sympy.solve(p, x)`; `sympy.Eq(lhs, rhs)` only if a question's right side is not 0, which never occurs here | fixed by the question |
| second argument | `x`, always passed | fixed by rule (§9 Q-1) |
| output | STYLE.md §4.4: print the list `solve` returns | fixed by rule |
| guess | STYLE.md §3: the DSL answer, U+2212 minus; a beside guess is the sibling root set in §3.1 notation | fixed by rule |

**The guess is where the contract breaks for 13 lanes.** The program and the
guess are each a function of the question *within one stage*. Across stages
they are not: the four templates are shared, so the same polynomial in a
factoring stage and in a formula stage produces the same visible question and
two guesses.

Measured (scratch `collide.py`, 20,000 seeds per substage, polynomials keyed by
the `$...$` text): 1,387 polynomials carry two answers. Per lane, the number of
distinct polynomials that also occur with the other notation:

| lane | distinct polynomials | with a second answer |
|---|---:|---:|
| 6.5.1 zero_root / distinct / boundary / repeated / negative_roots | 80 / 2,304 / 1,053 / 80 / 807 | 46 / 1,069 / 408 / 64 / 223 |
| 6.5.2 boundary | 4,025 | 357 (the `a = 1` draws) |
| 6.5.2 negative / ac / repeated | 3,185 / 4,523 / 660 | 0 / 0 / 0 |
| 6.5.3 unit / zero / boundary / negative_b | 62 / 61 / 493 / 1,226 | 60 / 60 / 345 / 980 |
| 6.5.4 all four lanes | 2,106 to 4,057 | 0 |
| 6.5.5 negative_b / boundary / zero_b | 4,409 / 2,580 / 50 | 304 / 336 / 31 |
| 6.5.5 irrational | 4,980 | 0 |

With the tool phrase included (scratch `visible.py`, seeds 1-6,000 of 6.5.1,
6.5.2, 6.5.3, 6.5.5 through the spinner and STYLE.md §2.1): **615 identical
visible tool questions with two different guesses.** Examples:

```text
Answer it by writing Python code. Resolve the quadratic equation $x^2 − 1 = 0$.
  6.5.1 seed 3455 (factor_simple_boundary)             -> x = −1, 1
  6.5.3 seed 23   (formula_rational_boundary_discriminant) -> x = (0 ± √4)/2
Determine the solution set for $x^2 + 22x + 121 = 0$. Answer it by writing Python code.
  6.5.1 seed 1829 (factor_simple_repeated)             -> x = −11
  6.5.3 seed 29   (formula_rational_zero_discriminant)  -> x = (−22 ± √0)/2
```

The 8 `record` lanes are safe for a structural reason, not only by count: the
formula stages are all monic, so a non-monic 6.5.2 polynomial never appears
there; and a factoring stage never has irrational roots, so 6.5.4 and
`quad_large_irrational` never appear there. Where 6.5.4 and 6.5.5 share a
polynomial, both write the same `(−b ± √D)/2` string.

Rejected program forms, each a second valid program for the same question:
`sympy.solve(sympy.Eq(p, 0), x)`, `sympy.solve(p)` (no second argument),
`sympy.solveset(p, x)`, `sympy.roots(p, x)` (a dict with multiplicities),
`sympy.real_roots(p)` (lists a double root twice), `sympy.factor(p)` (a
factorization, not roots), the quadratic formula written by hand,
`x = sympy.symbols('x', real=True)` (no stated domain).

## 7. Phrase classes

The interim bank of STYLE.md §2.1 applies; the program has one shape, so no
phrase can select another. Family-specific exclusions for the production bank:
"Factor it with code." and "Use the quadratic formula in Python." (they name a
method in the phrase, which belongs in the question, §8 B-1); "Find the roots
numerically." and "Give decimal approximations." (they ask for floats).

## 8. Beside-stage requirements

Each defect is a requirement on the corrected sibling stages (R1). The old
stages are not edited.

| id | requirement for the sibling stage | blocks the tool record? | evidence |
|---|---|---|---|
| B-1 | **The question names the method.** Factoring siblings of 6.5.1/6.5.2 end the question `... $P = 0$ by factoring.`; formula siblings of 6.5.3-6.5.5 end it `... $P = 0$ with the quadratic formula.` Otherwise one question has two DSL trace shapes (the pretraining contract) and, for the tool channel, two guesses. | **yes**: the 13 lanes of §6 are `beside` | §6 tables: 1,387 polynomials with two answers; 615 identical visible tool questions with two guesses. Pilot D-Q3. |
| B-2 | **The formula siblings evaluate rational roots.** The answer is the root set in the canonical notation of STYLE.md §3.1 (REVIEW-1 M-5), ascending, a double root once: `{−19, −18}`, not `x = (−37 ± √1)/2`; `{−30}`, not `x = (−60 ± √0)/2`. The factoring siblings of B-1 write the same notation (`{−6, 11}`, not `x = −6, 11`). The trace adds the evaluation line. | no by itself (the unevaluated form is value-correct and, once B-1 holds, unique); the beside records apply it because the sibling is new anyway | 6.5.3 is named "rational roots" and never prints one: DSL answer ≠ evaluated form in 1000/1000 draws of 6.5.3 and 885/1000 of 6.5.5 (pilot). One value then has one spelling in both siblings (STYLE.md §3's reason). |
| B-3 | **Irrational roots are simplified.** `x = 3 ± √6`, not `x = (6 ± √24)/2`: `D` squarefree part under `√`, the fraction in lowest terms. | no: the guess is value-correct and unique; the 6.5.4 and `quad_large_irrational` lanes keep status `record` with the unsimplified DSL answer | 6.5.4 seed 8 `(6 ± √24)/2`; 401/1000 6.5.4 draws are unsimplified (pilot D-Q2). |
| B-4 | **The leading-coefficient stage never draws `a = 1`.** The boundary lane draws `a` from `_qrollover(rng, 99)`, which includes ±1, and `abs` makes it 1. | yes, jointly with B-1: the `a = 1` draws are what collide | 206 of 5,000 6.5.2 draws start with `x^2` (pilot D-Q4); 357 colliding polynomials in `factor_lead_boundary` (§6). The beside records of this lane use non-monic draws. |
| B-5 | The double-root line agrees with the answer: trace `x = −40` once, not `x = −40, −40` before the answer `x = −40`. | no (DSL trace only) | 6.5.1 `factor_simple_repeated`, seed 5 (pilot D-Q5); 6.5.2's repeated lane has the same pattern. |
| B-6 | The factoring trace shows the split of `b`: 6.5.2 jumps from `ac = 10,164, b = 341` to `11(x + 28)(x + 3) = 0` without `341 = 308 + 33`; 6.5.1's `p + q = 37, pq = 0` never binds `p, q`. | no (DSL trace only) | §3 records (pilot D-Q6). |
| B-7 | Enough distinct instances per lane. | no | Distinct polynomials in about 5,000 draws: 62 (`formula_rational_unit_discriminant`), 61 (`..._zero_discriminant`), 50 (`quad_large_zero_b`), 80 (6.5.1 `zero_root`, `repeated`). 6.5.3 seeds 1 and 3 are the same instance. |
| B-8 | One implementation per stage: the dead duplicates in `algebra_core.py:1909-2297` go. | no | `grep register("alg_quad` (pilot D-Q8). |
| B-9 | `numeric_answer` carries the whole answer, not the smaller root (`float(r1)`, :750, :786), and is set for the formula stages. | no | §3 payloads (pilot D-Q9). |
| B-10 | A lane's name matches what it draws: `formula_rational_negative_b` also emits `D = 0` instances. | no | 6.5.3 seed 25 `x^2 − 14x + 49` → `x = (14 ± √0)/2` in that lane (`visible.py`). |

## 9. Conventions decided

The pilot's conventions are resolved in [STYLE.md Appendix A.1](../STYLE.md#a1-python-bands)
(quadratic C-Q1 to C-Q7). Superseded pilot text: the render-normal-form guess
(`5/2 − √41/2`, C-Q2, C-Q3) is replaced by the DSL answer; "no separators in
guesses" (C-Q7) is replaced by STYLE.md §3. Family-specific, beyond STYLE.md:

- **Q-1. `sympy.solve(p, x)`, the symbol always passed.** Reason: one call
  covers a double root (`[2]`) and a conjugate pair, and passing `x` fixes the
  one spelling. Rejected: `sympy.solve(p)` (a second spelling with the same
  output), `sympy.Eq(p, 0)` when the right side is 0 (a second spelling),
  `solveset` (its `FiniteSet` is a different return type for the same answer),
  `roots` and `real_roots` (multiplicities).
- **Q-2. Two `read:` patterns, keyed by the DSL notation**, as in §5. The
  formula pattern captures `D` without `√` so a separator-carrying `D` reads as
  one integer. Rejected: `x = ($0 ± $1)/$2` with `$1 = √D`, which the linter
  reads as `sqrt(5),184` when `D ≥ 1,000`.
- **Q-3. A beside question appends the method as one clause before the final
  period** (`by factoring`, `with the quadratic formula`), so the question stays
  one sentence and the instruction phrase follows it. Rejected: a separate
  sentence (`Use factoring.`), which reads like an instruction phrase and
  could be confused with the tool-phrase bank.
- **Q-4. The beside answer is the evaluated root set** in the canonical set
  notation of STYLE.md §3.1 for both siblings (B-2): `{−19, −18}`, `{−10}`.
  v1 wrote the factoring stages' `x = −19, −18`; M-5 asks one notation for a
  set across sibling stages, and `{...}` is it. Rejected: keeping
  `(−b ± √D)/2` in the formula sibling, which is unique once B-1 holds but
  gives one root set two spellings across the siblings and never states the
  rational root the stage is named for; keeping the `x = ` label, which is a
  second spelling of a set.
- **Q-5. Names and grounding.** `x` is the only name, a sympy symbol. Every
  coefficient reaches the program; the `0` of `= 0` is the lane's one
  `wording:` number (STYLE.md §8.4.1), so L30 does not ask for it.
- **Q-6. Template groups.** All lanes of a substage share the four question
  templates. In 6.5.2 (three `record` lanes, one `beside`) and 6.5.5 (one
  `record`, three `beside`) the Python channel therefore draws only some lanes
  of a shared template: every 6.5.5 tool record has irrational roots. This is
  not a leak of an undetermined bit: in every record lane the answer is a
  function of the polynomial, so the phrase adds no information the question
  lacks. It does give the model a prior on the answer form, which the eval
  should measure (STYLE.md §6.1, M-9 pending for bands 9-30; bands 0-8 are
  Python-only).

## 10. Open questions for the maintainer

1. **B-2 scope.** B-2 changes the formula siblings' DSL answer notation for
   rational roots. The irrational lanes keep `(P ± √m)/Q` (B-3). Is one
   notation per root kind acceptable, or should the formula siblings answer
   every instance as a list of two surds?
2. **The `∅` convention** for an empty real solution set (pilot C-Q5) is
   still unexercised: no lane here has a negative discriminant. The equation
   and inequality families that emit one should confirm it.

## 11. Not verified

- The beside questions and answers are my design of the sibling stages; no
  sibling generator exists. Their bytes are a labelled correction of real draws,
  and the linter checks that the program's printed set equals the corrected
  answer.
- The collision counts come from scratch scripts
  (`/tmp/claude-1000/standardizer/Std-06/collide.py`, `visible.py`) that call
  the registry generators directly, not from a checked-in harness. The
  exact-question collision detector does not exist in the repo.
- Whether the 30% review slice mixes a factoring and a formula stage into one
  batch was not measured; the tool channel's non-uniqueness does not depend on it.
- The phrase comes from the production bank by the seed rule; no spinner that places tool phrases in the shard builder exists yet.
- The v2 sweep runs every body in one Python process, not in the linter's fresh `-I` subprocess; the linter runs the documented records that way.
- Linter behaviour found here in v2: a `#qN` with `N` above the question's number count raised a `TemplateError` (an L32 failure) instead of "no match". STYLE.md v2.1 (item 3) fixed it; the lane blocks here still use `#k` slots, which v2.1 did not require changing.
- No `compile()` exists. The bodies were rendered by a scratch script, not the
  Spec 02 compiler.
- **W2A (STYLE.md v2.1, 2026-09-26).** Two template groups merged into one
  lane block each (§12.1 step 1, L53): 6.5.2 `factor_lead_negative
  factor_lead_ac factor_lead_repeated` and 6.5.4 `formula_irrational_negative_b
  formula_irrational_prime_d formula_irrational_large_d
  formula_irrational_unit_a`. The lanes of each group already used one program
  set, so the merged block is the union of their templates and no record
  changed (worst-case tokens per lane unchanged). The `factor_lead_boundary`
  lane of 6.5.2 shares the group's templates but is `beside`, which L53 does
  not cover. Lint (with the other W2A files): `lint_records.py --jobs 2
  band-06-algebra/quadratic.md` prints SUMMARY PASS, violations 0, exit 0.
