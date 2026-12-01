# Linter negative controls

Each block below is linted by `lint_records.py --self-test`. `expect-fail`
names the rule the block must break; `none` marks a block that must pass (the
positive controls, which prove the linter does not reject good records).

## Positive control: a good Python record

```record
stage: 2.3
lane: multiplication_1_2_digit
seed: 1
source: sampler
tool: python
kind: value
type: int
tokens: 40
expect-fail: none
---
Work out $18 × 82$? Solve this in Python.
<|tool|>python
print(18 * 82)
<|/tool|>
<|A|>1,476<|/A|><|endoftext|>
```

## A run-time error: the program exits non-zero

The v1 fixture had a missing import here. Since v2.2 (REVIEW-2 M-5) a body
that fails a static rule (the import check L22) is never run, so a run-time
failure needs a body that passes every static rule.

```record
stage: 3.4
lane: fraction_multiplication
seed: 1
source: sampler
tool: python
kind: value
type: rational
tokens: 56
expect-fail: L34
---
Work out $2/4 × 1/3$? Solve this in Python.
<|tool|>python
from fractions import Fraction
print(Fraction(2, 4) * Fraction(1, 0))
<|/tool|>
<|A|>1/6<|/A|><|endoftext|>
```

## A second print

```record
stage: 3.3
lane: fraction_diff_denom_add_sub
seed: 2
source: sampler
tool: python
kind: value
type: rational
tokens: 73
expect-fail: L24
---
Evaluate $1/3 + 6/7$? Write a Python program that computes the answer.
<|tool|>python
from fractions import Fraction
print(Fraction(1, 3))
print(Fraction(1, 3) + Fraction(6, 7))
<|/tool|>
<|A|>25/21<|/A|><|endoftext|>
```

## A wrong program (it prints 441, the guess is the DSL answer 420)

The v1 fixture edited the guess to 421, which since v2.2 fails the static
guess rule L13 first, so the body is not run (REVIEW-2 M-5, fail closed).

```record
stage: 2.3
lane: multiplication_1_2_digit
seed: 2
source: sampler
tool: python
kind: value
type: int
tokens: 42
expect-fail: L36
---
Evaluate $21 × 20$? Write a Python program that computes the answer.
<|tool|>python
print(21 * 21)
<|/tool|>
<|A|>420<|/A|><|endoftext|>
```

## A Lean body with sorry (lean_check.sh exits 0 on it)

```record
stage: 16.11
lane: fermat_prime
seed: 5
source: sampler
tool: lean
kind: value
type: int
hole: 1
tokens: 81
expect-fail: L50
---
Resolve the modular theorem gate for prime=11, base=24, exponent=10 before computing the residue. Answer with a Lean theorem and its proof.
<|tool|>lean
import Mathlib
theorem t : Nat.Prime 11 ∧ 24 ^ 10 % 11 = 1 := by
  sorry
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

## Positive control: a good Lean record and its two passing controls

```record
stage: 16.11
lane: euler_valid
seed: 2
source: sampler
tool: lean
kind: value
type: int
hole: 7
tokens: 90
expect-fail: none
---
Select the legal Euler/Fermat/Wilson move for base=2, exponent=100, modulus=9 and compute or reject it. Give a Lean proof of the answer.
<|tool|>lean
import Mathlib
theorem t : Nat.gcd 2 9 = 1 ∧ 2 ^ 100 % 9 = 7 := by
  decide +kernel
<|/tool|>
<|A|>7<|/A|><|endoftext|>
```

```control
of: 16.11/2/sampler
wrong: 8
expect-fail: none
---
import Mathlib
theorem t : Nat.gcd 2 9 = 1 ∧ 2 ^ 100 % 9 = 8 := by
  decide +kernel
```

```control
of: 16.11/2/sampler
wrong: 6
expect-fail: none
---
import Mathlib
theorem t : Nat.gcd 2 9 = 1 ∧ 2 ^ 100 % 9 = 6 := by
  decide +kernel
```

## A template that does not pin its value (R8): `≡` accepts 37 for 10

```record
stage: 16.11
lane: euler_valid
seed: 6
source: sampler
tool: lean
kind: value
type: int
hole: 10
tokens: 95
expect-fail: none
---
Prove the result in Lean. Select the legal Euler/Fermat/Wilson move for base=7, exponent=24, modulus=27 and compute or reject it.
<|tool|>lean
import Mathlib
theorem t : Nat.gcd 7 27 = 1 ∧ 7 ^ 24 ≡ 10 [MOD 27] := by
  decide +kernel
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

```control
of: 16.11/6/sampler
wrong: 37
expect-fail: L63
---
import Mathlib
theorem t : Nat.gcd 7 27 = 1 ∧ 7 ^ 24 ≡ 37 [MOD 27] := by
  decide +kernel
```

## The program states the answer instead of computing it

```record
stage: 2.3
lane: multiplication_1_2_digit
seed: 3
source: sampler
tool: python
kind: value
type: int
tokens: 41
expect-fail: L29
---
What is $79 \times 85$? Use Python to find the answer.
<|tool|>python
print(6715)
<|/tool|>
<|A|>6,715<|/A|><|endoftext|>
```

## An untyped data binder in a Lean body (L46)

```record
stage: 16.11
lane: fermat_prime
seed: 7
source: sampler
tool: lean
kind: value
type: int
hole: 1
tokens: 83
expect-fail: L46
---
State and prove the answer as a Lean theorem. Select the legal Euler/Fermat/Wilson move for prime=7, base=24, exponent=6 and compute or reject it.
<|tool|>lean
import Mathlib
theorem t : (fun n => n ^ 6 % 7) 24 = 1 := by
  decide +kernel
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```
