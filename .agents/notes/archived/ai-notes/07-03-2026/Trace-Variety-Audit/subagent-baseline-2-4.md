# Baseline Variety Audit: Stages 2-4

Date: 2026-07-03

Scope: representative baseline audit for stages 2, 3, and 4. This pass sampled
leaf substages through `SUBSTAGE_CONFIGS` and `GeneratorRegistry.for_stage(substage)`.
It did not audit every leaf substage manually, and it did not run the full test
suite.

## Summary

Stages 2-4 are strong because they get variety from the right places:

- Question surfaces vary through compact query banks and symbol spinners.
- Numeric shapes are deliberately staged instead of random interior-only draws.
- Edge values appear frequently enough to be learned: `0`, `1`, `9/10`,
  `99/100`, carry/borrow rollover values, sign flips, and digit-boundary cases.
- Trace language stays canonical. Atomic traces often have one normalized trace
  skeleton, but the numbers, carry/borrow masks, operation branches, and notation
  carry the variety.
- Later substages increase trace length where the model needs more visible
  computation: long multiplication, scaled fraction LCD/GCD, decimal scaling,
  PEMDAS, and negative decimal PEMDAS.

One obvious regression was found and patched: fraction comparison questions in
`3.12` and `3.15.4` used `{{COMPARE_QUERY}} $A$ and $B$?`, which produced
underspecified prompts like `Is $9/38$ and $(-49/6)$?`. The generators now use
explicit relation frames such as `Compare $A$ and $B$.`, `Order $A$ and $B$.`,
`Which relation holds between $A$ and $B$?`, and `Fill in the relation: $A ? B$.`

## Sample Coverage

Representative leaf substages sampled: 36.
Samples per selected leaf substage: 8 deterministic seeds, `0..7`.
Total representative samples generated after the patch: 288.
Generation failures after the patch: 0.

Major phases sampled:

- Stage 2: single operations, scale jumps, mixed arithmetic, PEMDAS,
  comparison, negatives, large negative mixed operations.
- Stage 3: simplification, basic operations, scaled denominators, comparison,
  multistep/parenthesized fractions, conversion, negative mixed fractions.
- Stage 4: place value, conversions, decimal arithmetic, scaled decimal
  arithmetic, mixed shapes, comparison, PEMDAS, negative PEMDAS.

Known unverified areas in this lightweight pass:

- Not every stage 2-4 leaf was manually inspected.
- Aggregate/deprecated configs with no direct generator were not sampled as
  training surfaces, for example `2.30`, `3.1`, `3.15`, and `overfit-2`.
- No full suite was run in this baseline audit. Only focused generation and
  compile checks were run.

## Metrics Snapshot

Columns:

- `uq`: unique spun question count in 8 samples.
- `unq`: unique number-normalized question count in 8 samples.
- `uts`: unique number-normalized trace signature count in 8 samples.
- `boundary`: samples containing a simple boundary marker such as `0`, `1`,
  `9`, `10`, `99`, `100`, `999`, or `1000`.

| Substage | Phase | uq | unq | uts | Steps | Boundary | Notes |
| --- | --- | ---: | ---: | ---: | --- | ---: | --- |
| 2.1 | Addition 1-2 digit | 8 | 6 | 1 | 3-3 | 6 | Canonical carry-mask trace; variety is query, operand shape, carry pattern. |
| 2.2 | Subtraction 1-2 digit | 8 | 8 | 1 | 3-3 | 4 | Canonical borrow-mask trace; good noncommutative shape exposure. |
| 2.3 | Multiplication 1-2 digit | 8 | 8 | 3 | 2-6 | 5 | Trace branches include identity and decomposition cases. |
| 2.4 | Division 1-2 digit | 8 | 7 | 1 | 3-3 | 3 | Canonical inverse-multiplication trace. |
| 2.10.3 | Multiplication 3x3 | 8 | 8 | 5 | 8-9 | 7 | Longer decomposition traces, including identity/boundary cases. |
| 2.12.4 | Multiplication 4x4 | 8 | 7 | 6 | 8-10 | 8 | Large products and comma formatting; strong long-trace signal. |
| 2.14 | Mixed 3-digit | 8 | 8 | 4 | 3-9 | 4 | Multiple generators and operation families. |
| 2.17.5 | PEMDAS 3-4 digit | 8 | 7 | 8 | 7-14 | 7 | High structural variety: parentheses, left-to-right, multiply-first, divide-add. |
| 2.23 | Comparison 7-8 digit | 8 | 8 | 5 | 2-2 | 8 | Question bank fits true/false relation prompts. |
| 2.24 | Negative add/sub | 8 | 8 | 6 | 3-3 | 1 | Sign-branch variety; boundary density lower in this small sample. |
| 2.30.4 | Negative large mixed | 8 | 8 | 7 | 3-14 | 5 | Mixes short sign rewrites and long division/addition traces. |
| 2.32 | Negative PEMDAS | 8 | 8 | 8 | 10-15 | 8 | Strong long trace and branch variety. |
| 3.1.1 | Simplify small fractions | 8 | 8 | 1 | 4-4 | 8 | Canonical GCD trace; variety is numerator/denominator/GCD. |
| 3.1.3 | Simplify large fractions | 8 | 7 | 3 | 4-4 | 8 | Large GCD simplification and comma formatting. |
| 3.3 | Different denom add/sub | 8 | 8 | 4 | 6-8 | 7 | LCM branch varies with denominator relation. |
| 3.4 | Fraction multiplication | 8 | 8 | 3 | 4-6 | 8 | Cross-cancellation creates trace variants. |
| 3.5 | Fraction division | 8 | 8 | 4 | 5-7 | 8 | Reciprocal plus cancellation branches. |
| 3.8 | 2-digit denom add/sub | 8 | 8 | 7 | 9-10 | 8 | Euclidean GCD and LCD traces; strong scaled-denom bridge. |
| 3.10.3 | 3-digit denom add/sub | 8 | 8 | 8 | 9-10 | 8 | Excellent high-SNR denominator scaling and large numerator traces. |
| 3.11.4 | 3-digit denom mul/div | 8 | 8 | 7 | 9-12 | 6 | Mixes cancellation-heavy and product-heavy traces. |
| 3.12 | Fraction comparison | 8 | 7 | 3 | 5-5 | 4 | Patched explicit relation question frames. |
| 3.13.4 | Fraction multistep parens | 8 | 8 | 8 | 7-19 | 8 | Strong operation-chain and parenthesis variety. |
| 3.14 | Fraction to decimal | 8 | 6 | 3 | 2-2 | 8 | Compact trace; less SNR than stage 4.2 long-division conversions. |
| 3.15.3.3 | Negative fraction mixed | 8 | 8 | 8 | 11-16 | 7 | Strong sign and operation-chain variety. |
| 3.15.4 | Negative fraction compare | 8 | 7 | 3 | 3-5 | 2 | Patched explicit relation frames; low boundary density in sample. |
| 4.1 | Decimal place value | 8 | 7 | 1 | 2-2 | 8 | Canonical digit-place trace; question surface is compact but sparse. |
| 4.2 | Fraction to decimal | 8 | 7 | 4 | 2-5 | 8 | Long-division steps appear when needed. |
| 4.3 | Decimal to fraction | 8 | 6 | 1 | 3-3 | 8 | Canonical denominator/GCD trace. |
| 4.4.1 | Decimal add | 8 | 8 | 2 | 4-4 | 8 | Integer scaling plus carry masks. |
| 4.5.4 | Decimal multiply | 8 | 7 | 6 | 10-11 | 6 | Long multiplication plus decimal-place restore. |
| 4.7.4 | Decimal divide scaled | 8 | 8 | 4 | 3-6 | 8 | Decimal scaling and exact division branches. |
| 4.8.1 | Mixed shape add/sub | 8 | 8 | 8 | 5-5 | 7 | Excellent shape and borrow/carry variability. |
| 4.8.2 | Mixed shape multiply | 8 | 8 | 8 | 7-11 | 8 | Excellent decimal-place and product decomposition variety. |
| 4.9.2 | Decimal compare | 8 | 3 | 5 | 3-7 | 7 | Relation prompt is stable; digit-by-digit trace varies. |
| 4.10.5 | Decimal PEMDAS | 8 | 8 | 8 | 11-19 | 8 | Strong structural variety across 7 operation patterns. |
| 4.11.3 | Negative decimal PEMDAS | 8 | 8 | 7 | 15-23 | 8 | Strongest baseline example for long signed decimal traces. |

## Key Examples

### Stage 2 Arithmetic

Single-operation atomic traces are intentionally stable:

```text
What is $1 + 63$? => 64
$1 + 63$ | C:00 | $= 64$
```

Long multiplication increases trace detail instead of only increasing operand
range:

```text
Work out $2033 \times 5179$? => 10,528,907
$2,033 × 5,179$
$= 2,033 × (5,000 + 100 + 70 + 9)$
$= (2,033 × 5,000) + (2,033 × 100) + (2,033 × 70) + (2,033 × 9)$
```

PEMDAS is the clearest stage 2 baseline for structural variety:

```text
What is $18 * (763 + 6,990)$? => 139,554
Determine $38 × 50 + 1,133$? => 3,033
Evaluate $(1,600 + 1,490) \times 25$? => 77,250
```

### Stage 3 Fractions

Basic simplification keeps a canonical trace:

```text
Simplify completely $50/78$? => 25/39
50/78 | $\gcd(50, 78) = 2$ | = (50 ÷ 2)/(78 ÷ 2) = 25/39
```

Scaled denominators show why these stages are better baselines than a generic
fraction op generator:

```text
Compute $131/132 \- 104/154$? => 293/924
$\gcd(132, 154)$: 154 = 1 × 132 + 22, 132 = 6 × 22 → 22
154 ÷ 22 = 7, 132 ÷ 22 = 6
$\operatorname{lcm} = 132 × 7 = 924$
```

Negative mixed fractions have real branch variety:

```text
Evaluate $5/20 ÷ (-\frac{3}{10}) / \frac{15}{17} + (-7/5)$? => -211/90
```

### Stage 4 Decimals

Decimal arithmetic is not just a prompt-level reskin of integer arithmetic. It
uses integer scaling, carry/borrow/product traces, and then restores decimal
place value:

```text
Find the value of $43.9 \+ 63.1$? => 107
$439 + 631$ | C:1010 | $= 1,070$ | $dp:1 → 107$
```

Mixed-shape decimal multiplication is a strong reference for later stages that
need numeric variety:

```text
Find the value of $5.63 × 9,376.7$? => 52,790.821
$563 × 93,767$
$563 × 90,000 = 50,670,000$
$563 × 3,000 = 1,689,000$
```

Negative decimal PEMDAS is a strong long-trace baseline:

```text
Determine $-48.8 × 55.4 + -74.3 × (-46.3)$? => 736.57
steps=23, with sign branches, product decomposition, and decimal restore.
```

## Rubric for Later Stages

Use this as the copyable standard for stage 6 onward.

### 1. Separate Surface Variety from Trace Variety

Questions should spin. Traces should not become prose. Mature stages vary:

- query verbs and compact frames;
- symbols and notation forms;
- operand shapes;
- branch choices;
- trace length and dependency structure.

They do not vary scratchpad syntax just to look different.

### 2. Atomic Drills May Have One Trace Signature

A single normalized trace signature is acceptable when the substage teaches one
atomic operation and the trace is the intended canonical algorithm, for example
addition carry masks, subtraction borrow masks, fraction simplification, or
decimal-to-fraction GCD.

For non-atomic stages, one normalized trace signature is a warning.

### 3. Every Scale Jump Needs Shape and Boundary Exposure

The mature stages do not move from "small" to "large" by only widening random
ranges. They split shape families:

- `3x1`, `3x2`, `3x3`, then `4x1` through `4x4`;
- denominator size and numerator size separately;
- decimal integer digits and decimal-place count separately;
- mixed decimal shapes after uniform decimal shapes.

Later stages should copy this idea with concept-specific shape matrices:
polynomial degree/coefficient size, number-theory modulus class, geometry
configuration predicate, combinatorics object size, proof lemma count, and
parameter degeneracy class.

### 4. Boundary Values Need Active Weighting

In mature stages, boundary values show up often in tiny samples. Later stages
should similarly overweight:

- `0`, `1`, `-1`;
- equality cases;
- repeated roots and zero discriminants;
- zero determinant and rank drops;
- coprime/non-coprime branch boundaries;
- tangent/cyclic/parallel degeneracy checks;
- empty/full set boundaries;
- small graph impossibility boundaries.

### 5. Mixed Stages Must Mix Real Branches

Good mixed substages change the actual algorithm, not only the operation name:

- PEMDAS changes operation order and grouping.
- Fraction multistep changes operation chain, parentheses, cancellation, and
  denominator normalization.
- Decimal negative PEMDAS changes sign logic, scaling, operation order, and
  long arithmetic.

Later olympiad stages should follow this with real branch families:
case split vs substitution, equality vs strict inequality, construction vs
angle chase, direct CRT vs incompatible CRT, bijection vs inclusion-exclusion,
and one-lemma vs multi-lemma proof assembly.

### 6. Prompt Frames Must Be Grammatically Compatible with the Math Surface

The comparison regression found here is the failure mode to avoid. Do not use a
generic phrase bank when the rest of the sentence requires a special grammar.
If a slot has variants like `Is`, `Evaluate`, and `True or false:`, then the
math surface should be a proposition, not a pair of objects.

## Commands Run

Read/recon commands:

```bash
rg -n "Olympiad|Trace-Variety|stage 2|stage 3|stage 4|variety" ~/.codex/memories/MEMORY.md
cat ~/.agents/skills/rlm-context/SKILL.md
sed -n '1,220p' Ai-notes/07-03-2026/Trace-Variety-Audit/PLAN.md
sed -n '221,520p' Ai-notes/07-03-2026/Trace-Variety-Audit/PLAN.md
sed -n '1,220p' src/olympiad_data/generators/CLAUDE.md
sed -n '221,520p' src/olympiad_data/generators/CLAUDE.md
git status --short --branch
```

All read/recon commands exited `0`.

Registry listing:

```bash
PYTHONPATH=src python - <<'PY'
from olympiad_data.curriculum.stages import SUBSTAGE_CONFIGS
from olympiad_data.generators.registry import GeneratorRegistry
parents = [2,3,4]
for p in parents:
    print('PARENT', p)
    for sid,cfg in SUBSTAGE_CONFIGS.items():
        if cfg.parent_stage == p:
            gens = GeneratorRegistry.for_stage(sid, instantiate=False)
            print(sid, '|', cfg.name, '| gens=', gens[:3], 'count=', len(gens))
PY
```

Exit: `0`.

Representative pre-patch sampler:

```bash
PYTHONPATH=src python - <<'PY'
# inline sampler over representative substages, seeds 0..7,
# using GeneratorRegistry.for_stage(substage), WordSpinner, and trace signatures
PY
```

Exit: `0`, `FAILURES=[]`. This command found the comparison prompt regression.

Initial focused comparison check:

```bash
PYTHONPATH=src python - <<'PY'
# generated stages 3.12 and 3.15.4 after patch with a too-narrow assertion
PY
```

Exit: `1`. The failed assertion rejected the valid frame
`Which relation holds between ...?`; this was an audit-script error, not a
generator failure.

Corrected focused comparison generation check:

```bash
PYTHONPATH=src python - <<'PY'
# generated 12 samples each for 3.12 and 3.15.4; asserted explicit relation
# frames and no leftover template slots
PY
```

Exit: `0`.
Observed normalized frame counts: `3.12 -> 10`, `3.15.4 -> 9`.

Compile check for touched files:

```bash
PYTHONPATH=src python -m compileall -q \
  src/olympiad_data/generators/fractions/advanced_v2.py \
  src/olympiad_data/generators/fractions/negative_v2.py
```

Exit: `0`.

Representative post-patch sampler:

```bash
PYTHONPATH=src python - <<'PY'
# inline sampler over 36 representative leaf substages, seeds 0..7
PY
```

Exit: `0`, `FAIL []`.

No full `pytest` suite was run in this baseline pass.
