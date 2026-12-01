# Stage 5 High-SNR Trace Contract

Date: 2026-06-30
Status: design draft, not training-validated

## Purpose

Stage 5 is the first real abstraction jump after verified arithmetic, fractions,
and decimals. Treat the current Stage 5 implementation as implemented surface
area, not trusted curriculum. The trace contract is the curriculum; generators
are only useful if they emit traces that expose the hidden state the model needs
to learn.

The model is autoregressive next-token prediction, so there are tempting
shortcuts like reverse-ordering digits or optimizing traces purely for local
prediction. We should not do that. The trace format should be high-SNR while
remaining principled, human-legible, and reusable by later models that need
general mathematical structure rather than brittle token tricks.

## Core Principle

Every trace line must either:

1. preserve an invariant,
2. expose hidden arithmetic state,
3. choose the next executable subexpression,
4. apply one reversible or justified transformation, or
5. verify the candidate answer.

If a line does none of these, it is noise.

## Stage 5 Trace Invariants

### Evaluation Problems

For substitution/evaluation, the trace invariant is expression equality.

Required structure:

1. bind variables,
2. substitute into original expression,
3. reduce one arithmetic subexpression at a time,
4. preserve signs explicitly,
5. emit final value.

Example:

```text
$3x^2 - 5x + 7$, $x = -4$
$x = -4$ [bind]
$3(-4)^2 - 5(-4) + 7$ [substitute]
$(-4)^2 = 16$ [square]
$3 * 16 = 48$ [multiply]
$-5 * -4 = 20$ [sign_multiply]
$48 + 20 + 7 = 75$ [combine]
$= 75$ [result]
```

Current risk: some evaluation traces skip the substituted full expression and
go directly from binding to partial products. That works for answer generation
but weakens transfer to longer expressions.

### Equation Solving

For solving, the trace invariant is equation equivalence. Every transformation
should preserve the solution set unless a domain restriction or case split is
explicitly introduced.

Required structure:

1. restate equation,
2. optionally normalize signs/parentheses,
3. move terms with an explicit equivalence-preserving transformation,
4. combine like terms,
5. isolate the target,
6. compute the value,
7. check by substitution.

Example:

```text
$7x - 18 = 3x + 14$ [restate]
$7x - 3x = 14 + 18$ [move_terms]
$4x = 32$ [combine]
$x = 32 / 4$ [isolate]
$x = 8$ [result]
$7(8) - 18 = 38$, $3(8) + 14 = 38$ [check]
```

The check line matters. It turns algebra from answer production into
equation-preserving reasoning. It also gives the model an independent
consistency signal and catches bad traces.

### Distribution

For distribution, expose both the structural rule and the arithmetic result.

Example:

```text
$6(x - 13) = -420$ [restate]
$6*x + 6*(-13) = -420$ [distribute_rule]
$6x - 78 = -420$ [distribute_compute]
$6x = -420 + 78$ [move_terms]
$6x = -342$ [combine]
$x = -342 / 6$ [isolate]
$x = -57$ [result]
$6(-57 - 13) = -420$ [check]
```

Current risk: traces often collapse `a(x+b)` directly into `ax+ab`. That may be
acceptable after warmup, but early Stage 5 should distinguish the rule from the
arithmetic.

### Fraction Coefficients

For `(a/b)x + c = d`, expose coefficient inversion as a named move.

Example:

```text
$\frac{5}{6}x + 10 = 40$ [restate]
$\frac{5}{6}x = 40 - 10$ [move_terms]
$\frac{5}{6}x = 30$ [combine]
$x = 30 * \frac{6}{5}$ [multiply_reciprocal]
$x = \frac{180}{5}$ [multiply]
$x = 36$ [result]
$\frac{5}{6}*36 + 10 = 40$ [check]
```

Do not skip the reciprocal line. The reciprocal is the concept.

### Decimal Coefficients

Decimal coefficient traces should reuse Stage 4's decimal-to-integer signal.

Example:

```text
$6.8x + 65 = 167$ [restate]
$6.8x = 167 - 65$ [move_terms]
$6.8x = 102$ [combine]
$*10 -> 68x = 1020$ [scale_decimal]
$x = 1020 / 68$ [isolate]
$x = 15$ [result]
$6.8*15 + 65 = 167$ [check]
```

This is a good bridge from Stage 4. The decimal scaling line should be retained.

### Literal Equations

Literal equations need more steps than numeric equations, not fewer. The model
must learn target-variable isolation as a symbolic invariant.

Example:

```text
$ab + c = d$ for $a$ [restate]
$ab = d - c$ [move_terms]
$a = (d - c) / b$ [isolate]
$( (d - c) / b )b + c = d$ [check_symbolic]
```

Current risk: many literal traces are one or two lines. That is low-SNR because
it hides why the rearrangement is legal.

### Formula Substitution

Formula substitution should not be a jump from substituted expression to final
number. It should reuse arithmetic trace primitives from earlier stages.

Required structure:

1. bind variables,
2. substitute into formula,
3. select highest-precedence operation,
4. reduce one operation at a time,
5. emit final value.

Example:

```text
$K = 17, k = 4, l = 3$ [bind]
$rho = Kl + (1/2)kl^2$ [formula]
$rho = 17*3 + (1/2)*4*3^2$ [substitute]
$3^2 = 9$ [power]
$(1/2)*4 = 2$ [multiply]
$2*9 = 18$ [multiply]
$17*3 = 51$ [multiply]
$51 + 18 = 69$ [combine]
$rho = 69$ [result]
```

Current risk: Stage 5.9 samples often emit `compute` then final result. That is
answer generation, not high-SNR reasoning.

### Slope and Lines

Slope/line traces should expose formula slots and sign handling.

Example:

```text
$(x1,y1)=(5,9)$, $(x2,y2)=(-4,31)$ [bind]
$m = (y2 - y1)/(x2 - x1)$ [formula]
$m = (31 - 9)/(-4 - 5)$ [substitute]
$31 - 9 = 22$ [subtract]
$-4 - 5 = -9$ [subtract]
$m = 22/-9$ [assemble]
$m = -22/9$ [normalize_sign]
```

Avoid names like `lambda-int` in generated traces unless the symbol is actually
part of the problem. Use stable mathematical slots such as `b` for intercept,
or generated variables with clear binding.

### Function Notation and Domain

Function traces should distinguish notation parsing from arithmetic.

Example:

```text
$h(n)=5n+6$, find $h(-5)$ [restate]
$n=-5$ [bind]
$h(-5)=5(-5)+6$ [substitute]
$5*(-5)=-25$ [multiply]
$-25+6=-19$ [combine]
$h(-5)=-19$ [result]
```

For domains, state the domain constraint and solve it with equation-style
invariant lines.

Example:

```text
$F(x)=sqrt(x+1)$ [restate]
$x+1 >= 0$ [sqrt_constraint]
$x >= -1$ [solve_constraint]
$domain: x >= -1$ [result]
```

## Operation Label Set

Keep labels short and stable. Prefer one canonical label per operation family.

Recommended Stage 5 labels:

- `restate`
- `bind`
- `formula`
- `substitute`
- `normalize_sign`
- `distribute_rule`
- `distribute_compute`
- `move_terms`
- `combine`
- `isolate`
- `multiply_reciprocal`
- `scale_decimal`
- `square`
- `power`
- `multiply`
- `divide`
- `add`
- `subtract`
- `compare`
- `constraint`
- `solve_constraint`
- `result`
- `check`
- `check_symbolic`

Avoid mixed labels for the same idea, such as `collect`, `subtract`, `add`,
and `isolate` all meaning "move terms." If the math action is moving terms,
label it `move_terms`; if the math action is arithmetic after the move, label it
`combine`.

## NLP Onboarding

I agree with onboarding more NLP, but it should enter through controlled
surface variation, not through vague word-problem noise.

Recommended order:

1. symbolic only,
2. symbolic with one short command phrase,
3. symbolic plus bound-variable prose,
4. short single-sentence word problem with exact equation recoverable,
5. longer word problem only after equation traces are stable.

Example progression:

```text
Symbolic: $3x + 7 = 22$
Command: Solve $3x + 7 = 22$ for $x$.
Bound prose: A value $x$ satisfies $3x + 7 = 22$. Find $x$.
Word problem: Three times a number plus 7 is 22. Find the number.
```

The trace should remain mathematical after parsing. The model should learn that
NLP is a front-end to a formal equation, not a replacement for the trace.

## Tooling Recommendation

Use tools to verify and synthesize, not to decide the trace language.

- SymPy is the immediate tool for Stage 5-6 expression construction,
  simplification, equivalence checks, and symbolic substitution checks.
- Z3 is useful for parameter constraints, side-condition checks, finite
  counterexamples, inequalities, and ensuring generated cases are valid.
- Lean is useful later for theorem-backed proof templates, induction, number
  theory lemmas, and proof verification.

Do not train on solver-native traces. Solver traces are usually low-SNR for this
project. Compile solver-verified derivations into our own high-SNR trace DSL.

## Current Stage 5 Audit Findings

Audit command used:

```bash
PYTHONPATH=src python - <<'PY'
from olympiad_data.generators import GeneratorRegistry
for name, cls in sorted(GeneratorRegistry._generators.items()):
    gen = cls()
    if str(gen.stage).startswith('5'):
        p = gen.generate(difficulty=0.75)
        print(name, gen.stage, p.question_template, [s.operation for s in p.steps])
PY
```

Observed strengths:

- numeric equation traces usually expose restate, move/isolate, simplify, divide,
  and result;
- decimal coefficients already reuse `scale_decimal`;
- fraction coefficients already expose reciprocal multiplication;
- slope and function stages have recognizable formula/substitution structure.

Observed deficits:

- no check lines on equation-solving traces;
- literal-equation traces are too short for the abstraction jump;
- formula substitution often collapses multi-step arithmetic into one `compute`;
- operation labels are inconsistent across similar transformations;
- some legacy Stage 5 generators emit natural-language placeholders in traces;
- Stage 5 exact-stage arithmetic generators appear in `for_stage(5)` and should
  not be confused with Stage 5 algebra-substage readiness;
- line-equation traces can introduce odd symbols like `lambda-int`, which may
  be high noise.

## Acceptance Gates Before Training Stage 5

Before using Stage 5 for real training:

1. Every Stage 5 substage must have a trace contract example.
2. Every equation-solving trace must include a check or check-symbolic line.
3. Every generated trace must pass a verifier:
   - numeric answer correct,
   - each equation transformation preserves the solution,
   - each substitution line evaluates to the next line,
   - no empty or placeholder operations,
   - no unsupported operation labels.
4. Golden traces should be regenerated only after the contract is accepted.
5. A small adversarial eval set should include:
   - sign flips,
   - zero coefficients where valid,
   - target variable on either side,
   - variables with Greek/Latin symbols,
   - equivalent but reordered equations,
   - same tactic under short prose.

The first training experiment should be treated as a trace-contract test, not a
model-capability test.
