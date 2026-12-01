# Spec 03 T-506 review: the 6.2 op-lane pilot

Status: prepared by the orchestrator 2026-09-30 for the maintainer. T-506 is done when the maintainer approves (or amends) the migration waves T-601..T-609.

## Gates, rerun on the committed tree (0563071), CPU only

| gate | result |
|---|---|
| pytest tests/tool_records, datasets, core, training | 1,658 passed, 6 skipped |
| lint --self-test | PASS (79 fixture blocks) |
| lint bands 2-6, 34, 35 | SUMMARY PASS 1,314/1,314 admissible records, 0 violations |
| admission 6.2.1-6.2.5, seeds 1-400, Python | 6,000/6,000 admitted; 55/55 family records match; 0 bodies and 0 responses changed by the no-op fold |
| T-504 vs the T-101 baseline | 0 keys lost, 0 DSL answers changed, 0 stdout changed; program shapes 67 -> 71 |
| parity, every registered op (T-306) | N=1,000, 0 disagreements |
| coverage (T-307) | 97.3% of 4,827 templates map to a registered op; 75.1% compile real draws (S3-CG is closing the comparator gaps) |

## Ten pilot records in the trained form (Spec 03 §3.1)

Drawn with a fixed seed (20260930), one per (stage, lane) over the five main lanes and five diversity lanes. Rendered by `admission.RESPONSE_FORMAT.render_tool` from the re-admitted pool; this is the exact text the SmolLM2 run trains on (tokens are the trainer's tokenizer).

### 6.2.1 `foil_basic` seed 237 (105 tokens; DSL answer `x^2 + 11x + 24`)

```text
Calculate it in Python. Multiply out $(x + 8)(x + 3)$.
<tool_call>
<function=python>
<parameter=code>
import sympy
x = sympy.symbols('x')
print(sympy.expand((x + 8) * (x + 3)))
</parameter>
</function>
</tool_call>
<tool_response>
x**2 + 11*x + 24
</tool_response><|endoftext|>
```

Verdict: Ship. The frame names the operation (`Multiply out`); the program and the response are what a Python user writes and sees.

### 6.2.2 `foil_neg` seed 208 (104 tokens; DSL answer `x^2 + 4x − 45`)

```text
Work out $(x − 5)(x + 9)$? Answer with a Python program.
<tool_call>
<function=python>
<parameter=code>
import sympy
x = sympy.symbols('x')
print(sympy.expand((x - 5) * (x + 9)))
</parameter>
</function>
</tool_call>
<tool_response>
x**2 + 4*x - 45
</tool_response><|endoftext|>
```

Verdict: Program ships; question does not. `Work out $…$?` never says expand (D-58), and an imperative ends in `?` (D-61).

### 6.2.3 `foil_general` seed 323 (110 tokens; DSL answer `6x^2 − 13x − 8`)

```text
Find it using Python. Determine $(2x + 1)(3x − 8)$?
<tool_call>
<function=python>
<parameter=code>
import sympy
x = sympy.symbols('x')
print(sympy.expand((2 * x + 1) * (3 * x - 8)))
</parameter>
</function>
</tool_call>
<tool_response>
6*x**2 - 13*x - 8
</tool_response><|endoftext|>
```

Verdict: Program ships; question does not (D-58, D-61: `Determine $…$?`).

### 6.2.4 `foil_special` seed 374 (112 tokens; DSL answer `9x^2 − 529`)

```text
Evaluate $(3x + 23)(3x − 23)$? Use Python to solve it.
<tool_call>
<function=python>
<parameter=code>
import sympy
x = sympy.symbols('x')
print(sympy.expand((3 * x + 23) * (3 * x - 23)))
</parameter>
</function>
</tool_call>
<tool_response>
9*x**2 - 529
</tool_response><|endoftext|>
```

Verdict: Program ships; question does not (D-58, D-61: `Evaluate $…$?`).

### 6.2.5 `foil_lg` seed 114 (125 tokens; DSL answer `−10x^2 + 185x + 2,120`)

```text
What is the value of $(5x + 40)(−2x + 53)$? Answer it with Python.
<tool_call>
<function=python>
<parameter=code>
import sympy
x = sympy.symbols('x')
print(sympy.expand((5 * x + 40) * (-2 * x + 53)))
</parameter>
</function>
</tool_call>
<tool_response>
-10*x**2 + 185*x + 2120
</tool_response><|endoftext|>
```

Verdict: Program ships; question does not: `What is the value of` an expression in a free letter (D-58).

### 6.2.1 `fraction_constants` seed 362 (131 tokens; DSL answer `x^2 − 2x − 55/9`)

```text
Expand the fraction-constants product $(x - 11/3)(x + 5/3)$ Solve it in Python.
<tool_call>
<function=python>
<parameter=code>
import sympy
x = sympy.symbols('x')
print(sympy.expand((x - sympy.Rational(11, 3)) * (x + sympy.Rational(5, 3))))
</parameter>
</function>
</tool_call>
<tool_response>
x**2 - 2*x - 55/9
</tool_response><|endoftext|>
```

Verdict: Program ships (`sympy.Rational`, never a float). Question: the lane slug is in the text and there is no stop before the tool phrase (D-45, N-21).

### 6.2.3 `decimal_constants` seed 153 (160 tokens; DSL answer `x^2 − 129/20x + 109/20`)

```text
Evaluate it with Python. Expand the decimal-constants product $(1/2x - 1/2)(2x - 109/10)$
<tool_call>
<function=python>
<parameter=code>
import sympy
x = sympy.symbols('x')
print(sympy.expand((sympy.Rational(1, 2) * x - sympy.Rational(1, 2)) * (2 * x - sympy.Rational(109, 10))))
</parameter>
</function>
</tool_call>
<tool_response>
x**2 - 129*x/20 + 109/20
</tool_response><|endoftext|>
```

Verdict: Weakest of the ten. The lane is `decimal_constants` but the question writes fractions, and `1/2x` reads as 1/(2x) to a Python user while the program reads (1/2)·x (algebra-core.md §8 B-4). Slug in the text (D-45).

### 6.2.4 `repeated_factor` seed 325 (117 tokens; DSL answer `25x^2 + 40x + 16`)

```text
Get the answer with Python. Expand the repeated-factor product $(5x + 4)(5x + 4)$
<tool_call>
<function=python>
<parameter=code>
import sympy
x = sympy.symbols('x')
print(sympy.expand((5 * x + 4) * (5 * x + 4)))
</parameter>
</function>
</tool_call>
<tool_response>
25*x**2 + 40*x + 16
</tool_response><|endoftext|>
```

Verdict: Program ships. Question: the slug `repeated-factor` states the answer's shape (a square) (D-45).

### 6.2.2 `zero_constant` seed 241 (104 tokens; DSL answer `6x^2 − 6x`)

```text
Evaluate it in Python. Expand the zero-constant product $(2x)(3x - 3)$
<tool_call>
<function=python>
<parameter=code>
import sympy
x = sympy.symbols('x')
print(sympy.expand(2 * x * (3 * x - 3)))
</parameter>
</function>
</tool_call>
<tool_response>
6*x**2 - 6*x
</tool_response><|endoftext|>
```

Verdict: Program ships (the printer drops the parentheses of the monomial). Question: slug states the shape (no constant) (D-45).

### 6.2.5 `boundary_coefficients` seed 391 (129 tokens; DSL answer `−96x^2 − 4100x − 4491`)

```text
Answer by writing Python. Expand the boundary-coefficients product $(8x + 9)(-12x - 499)$
<tool_call>
<function=python>
<parameter=code>
import sympy
x = sympy.symbols('x')
print(sympy.expand((8 * x + 9) * (-12 * x - 499)))
</parameter>
</function>
</tool_call>
<tool_response>
-96*x**2 - 4100*x - 4491
</tool_response><|endoftext|>
```

Verdict: Program and question both fine apart from the slug (D-45).

## Reading: would Anthropic ship this?

The program side, yes: 10/10 programs are what a strong Python user writes (the canonical form, sympy's own print, exact rationals, no no-op steps), and every response is the real stdout. The question side, not yet: 8 of the 10 questions carry a generator defect the tool channel inherits and cannot repair: D-58 (4/10: the frame never says expand), D-45 (5/10: the lane slug in the text), D-61 (3/10: an imperative ending in `?`), B-4 (1/10: fractions in a `decimal_constants` lane, `1/2x`). All are filed; under the run-first policy they are not fixed here.

Ecosystem fit (R-8, open): the record is a bare `question <tool_call> … <tool_response> … <|endoftext|>`. Recommendation (a): keep this bare form for pretraining, add ChatML roles and a final answer turn at SFT, and make `</tool_call>` a stop string at eval.

## Decisions for the maintainer

1. Approve the migration waves T-601..T-609 as written, or amend them.
2. Whether the D-58/D-45/D-61 question defects must be repaired BEFORE a band migrates (they reach both channels), or migration proceeds and the repair queue runs after (the run-first policy as written).
3. Rulings R-1..R-9 (tasks.md T-001..T-009); R-1 (the Lean response) blocks T-206, T-403, T-502 and T-608. **R-9 is new and urgent**: 10,305 admitted bands 2-6 rows (70 lanes, all of band 4) answer a decimal question with a fraction (`Work out $2.8 × 2.42$?` -> `847/125`), because `decimal` is not a taught library (D-IMPORT) and the response became the answer target. These rows trained in the T-213 pilot. Proposal: teach `decimal` (T-009 has the measured prints).
4. Two S3-PC rulings: `linear_eq_to_matrix` on stated equations (keep only when the question states the matrix?), and transformed_point at y0 = 0 (14 real draws).
5. Whether in-expression notation mixing in questions (`6/14 − \frac{3}{9} - \frac{10}{14}`: two minus glyphs, `a/b` beside `\frac`) is intended question spin (838 questions in bands 2-6 carry both minus glyphs).
