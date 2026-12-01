# Trace family: abstract_ring (band 39: arithmetic in Z_n, units, zero divisors and nilpotents, ideals and quotient rings, polynomials over F_p, quotient fields, ring maps)

Status: new family (Spec 03 stage building, W-AA39, 2026-10-17), STYLE.md v3.0 op lanes. Lint result in §7.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md), [Spec 03](../../../03-tool-program-compiler.md). Contract: [STYLE.md](../STYLE.md). Author: W-AA39. Measured at `3f1db34` plus this change, seeds 1-400, difficulty 1.0, SmolLM2-135M tokenizer for trained tokens. Lean `v4.31.0` with Mathlib on the 3070 through `scripts/trace_design/lean_check.sh` and the admission runner.

Op lanes: migrated

Every lane block of this file is an op lane (STYLE v3.0 §8.5). The Lean ops
are in `tool_records/ops/lean_rings.py` and the Python ops in
`tool_records/ops/rings.py` (both W-AA39). Each op computes its value from
the question's numbers and refuses a guess that is not that value
(`value_disagrees`, Python: the comparator), and refuses references that
are not an instance of the object it computes on (`op_arg_type`: an
element that is not a residue of Z_n, a listed set that is not an ideal, a
reducible quotient modulus). No lane is raw.

**Result.** `abstract_algebra/rings.py` registers 16 substages, one
generator each, two lanes per generator (the standard lane and its `_edge`
lane): 32 lanes. 30 lanes are `record` lanes (16 Lean, 14 Python), 0 `beside`, 2 `none`. The `none` lanes copy the question (39.2). Since the generator fix of 2026-11-06 (maintainer ruling 4, W-GFIX39) the yes/no stages 39.6, 39.7, 39.8, 39.12 and 39.14 answer the verdict alone, and their ten lanes are records (§4.11-§4.15); before it they added a witness by an unstated rule (39.6, 39.7) or appended fields the question does not ask for (39.8, 39.12, 39.14).

## 1. Substages covered

The edge lane of each substage is the same builder with two more question
frames (`rings._spin`: "Edge case —", "Boundary …:"), so the two lanes of a
substage share their other templates and form one template group (STYLE
§5.3, L53; census.md). Each substage has one lane block for both lanes.

| id | builder | question | tool | what the record states or prints |
|---|---|---|---|---|
| 39.1 | `_b_ring_op` | a·b in Z_n | Lean | `((a : ZMod n) * b).val = ?` |
| 39.2 | `_b_characteristic` | the characteristic of Z_n | none | the answer copies n |
| 39.3 | `_b_zn_arith` | a + b and a·b in Z_n | Lean | `((a : ZMod n) + b).val = ? ∧ ((a : ZMod n) * b).val = ?` |
| 39.4 | `_b_units` | the units of Z_n | Lean | `(Finset.range n).filter (fun k : ℕ => IsUnit (k : ZMod n)) = ?` |
| 39.5 | `_b_zero_div_nilp` | the zero divisors and the nilpotents of Z_n | Python | two `sympy.FiniteSet`s |
| 39.6 | `_b_field` | is Z_n a field | Lean | `IsField (ZMod n)` or its negation (verdict) |
| 39.7 | `_b_domain` | is Z_n an integral domain | Lean | `IsDomain (ZMod n)` or its negation (verdict) |
| 39.8 | `_b_ideal` | is S an ideal of Z_n | Python | the bool of the ideal test, `read:` maps the labels |
| 39.9 | `_b_quotient_ring` | the order of Z_n ⧸ I | Lean | `Nat.card (ZMod n ⧸ I) = ?` for the ideal I with the listed carrier |
| 39.10 | `_b_poly_add_mul` | f + g and f·g over F_p | Python | `sympy.expand(..., modulus=p)` |
| 39.11 | `_b_poly_div` | f divided by g over F_p | Python | `sympy.div` or `sympy.quo` and `sympy.rem` |
| 39.12 | `_b_poly_irreducible` | is f irreducible over F_p | Python | the bool of the root test (degree 2-3), `read:` maps the labels |
| 39.13 | `_b_quotient_field` | a·b in F_p[x]/(m) | Python | `sympy.rem(a * b, m, x, modulus=p, symmetric=False)` |
| 39.14 | `_b_ring_hom` | is f a ring homomorphism | Python | the bool of the ring-map test, `read:` maps the labels |
| 39.15 | `_b_ring_kernel_image` | ker f and im f of x ↦ x mod d | Lean | the kernel filter and the image of `x % d` on `Finset.range n` |
| 39.16 | `_b_assembly` | the order of Z_n ⧸ I (assembly frame) | Lean | as 39.9 |

```coverage
module: abstract_algebra/rings.py
stage | lane | tool | status | note
39.1 | abstract_ring_39_1 | lean | record | degenerate: a or b is 0 or 1, so the product is 0 or copies the other factor, 117/325; 208/325 admitted by the predicates, 14 distinct answers, 176 distinct instances (the question's number tuples), modal `4` 31/208 = 15%
39.1 | abstract_ring_39_1_edge | lean | record | degenerate: a or b is 0 or 1, so the product is 0 or copies the other factor, 31/75; 44/75 admitted by the predicates, 13 distinct answers, 43 distinct instances (the question's number tuples), modal `2` 7/44 = 16%
39.2 | abstract_ring_39_2 | lean | none | the answer is `char=n` for the n of the stated Z_n on 325/325 draws: a copy of the question
39.2 | abstract_ring_39_2_edge | lean | none | the answer is `char=n` for the n of the stated Z_n on 75/75 draws: a copy of the question
39.3 | abstract_ring_39_3 | lean | record | degenerate: a or b is 1, so the product copies the other element, 67/325; 258/325 admitted by the predicates, 110 distinct answers, 209 distinct instances (the question's number tuples), modal `sum=4;product=4` 11/258 = 4%
39.3 | abstract_ring_39_3_edge | lean | record | degenerate: a or b is 1, so the product copies the other element, 13/75; 62/75 admitted by the predicates, 50 distinct answers, 60 distinct instances (the question's number tuples), modal `sum=4;product=4` 3/62 = 5%
39.4 | abstract_ring_39_4 | lean | record | 325/325 admitted by the predicates, 10 distinct answers, 10 distinct instances (the question's number tuples), modal `{1,3,5,9,11,13}` 43/325 = 13%; the instance is n alone (10 values of 6-15)
39.4 | abstract_ring_39_4_edge | lean | record | 75/75 admitted by the predicates, 10 distinct answers, 10 distinct instances (the question's number tuples), modal `{1,2,4,7,8,11,13,14}` 11/75 = 15%; the instance is n alone (10 values of 6-15)
39.5 | abstract_ring_39_5 | python | record | 325/325 admitted by the predicates, 8 distinct answers, 8 distinct instances (the question's number tuples), modal `zero_divisors={3,5,6,9,10,12};nilpotents={0}` 52/325 = 16%; the instance is n alone (8 values)
39.5 | abstract_ring_39_5_edge | python | record | 75/75 admitted by the predicates, 8 distinct answers, 8 distinct instances (the question's number tuples), modal `zero_divisors={2,4,5,6,8};nilpotents={0}` 13/75 = 17%; the instance is n alone (8 values)
39.6 | abstract_ring_39_6 | lean | record | verdict only since 2026-11-06 (W-GFIX39): 325/325 admitted by the predicates, 2 answers, 23 distinct instances (the question's n), modal `field` 163/325 = 50%
39.6 | abstract_ring_39_6_edge | lean | record | verdict only since 2026-11-06 (W-GFIX39): 75/75 admitted by the predicates, 2 answers, 21 distinct instances, modal `not_field` 45/75 = 60%
39.7 | abstract_ring_39_7 | lean | record | verdict only since 2026-11-06 (W-GFIX39): 325/325 admitted by the predicates, 2 answers, 13 distinct instances (the question's n), modal `domain` 163/325 = 50%
39.7 | abstract_ring_39_7_edge | lean | record | verdict only since 2026-11-06 (W-GFIX39): 75/75 admitted by the predicates, 2 answers, 13 distinct instances, modal `not_domain` 45/75 = 60%
39.8 | abstract_ring_39_8 | python | record | verdict only since 2026-11-06 (W-GFIX39): 325/325 admitted by the predicates, 2 answers, 55 distinct instances, modal `ideal` 173/325 = 53%
39.8 | abstract_ring_39_8_edge | python | record | verdict only since 2026-11-06 (W-GFIX39): 75/75 admitted by the predicates, 2 answers, 35 distinct instances, modal `ideal` 40/75 = 53%
39.9 | abstract_ring_39_9 | lean | record | degenerate: I is all of Z_n (n prime, so the generator's divisor is 1) and the order is 1, 102/325; 223/325 admitted by the predicates, 5 distinct answers, 11 distinct instances (the question's number tuples), modal `order=3` 82/223 = 37%; the answer is the least nonzero element of I, since Z_n/(d) has order d for d ∣ n (a theorem, not a copy; §5)
39.9 | abstract_ring_39_9_edge | lean | record | degenerate: I is all of Z_n (n prime, so the generator's divisor is 1) and the order is 1, 24/75; 51/75 admitted by the predicates, 5 distinct answers, 11 distinct instances (the question's number tuples), modal `order=3` 15/51 = 29%; the answer is the least nonzero element of I, since Z_n/(d) has order d for d ∣ n (a theorem, not a copy; §5)
39.10 | abstract_ring_39_10 | python | record | 325/325 admitted by the predicates, 242 distinct answers, 254 distinct instances (the question's number tuples), modal `sum=1;product=x^2+x` 12/325 = 4%
39.10 | abstract_ring_39_10_edge | python | record | 75/75 admitted by the predicates, 67 distinct answers, 69 distinct instances (the question's number tuples), modal `sum=x+1;product=x^4+x^3+x^2+x` 2/75 = 3%
39.11 | abstract_ring_39_11 | python | record | 325/325 admitted by the predicates, 181 distinct answers, 248 distinct instances (the question's number tuples), modal `q=x;r=0` 16/325 = 5%
39.11 | abstract_ring_39_11_edge | python | record | 75/75 admitted by the predicates, 61 distinct answers, 68 distinct instances (the question's number tuples), modal `q=x;r=0` 4/75 = 5%
39.12 | abstract_ring_39_12 | python | record | verdict only since 2026-11-06 (W-GFIX39): 325/325 admitted by the predicates, 2 answers, 151 distinct instances, modal `irreducible` 166/325 = 51%
39.12 | abstract_ring_39_12_edge | python | record | verdict only since 2026-11-06 (W-GFIX39): 75/75 admitted by the predicates, 2 answers, 58 distinct instances, modal `irreducible` 45/75 = 60%
39.13 | abstract_ring_39_13 | python | record | degenerate: a or b is 0 or 1 (`(0,0)`, `(1,0)`), so the product is 0 or copies the other element, 104/325; 221/325 admitted by the predicates, 24 distinct answers, 175 distinct instances (the question's number tuples), modal `1` 21/221 = 10%; two op lines: `x^2+x+1` over F_2, `x^2+c` over F_3 and F_5
39.13 | abstract_ring_39_13_edge | python | record | degenerate: a or b is 0 or 1 (`(0,0)`, `(1,0)`), so the product is 0 or copies the other element, 20/75; 55/75 admitted by the predicates, 23 distinct answers, 53 distinct instances (the question's number tuples), modal `3x+3` 5/55 = 9%; two op lines: `x^2+x+1` over F_2, `x^2+c` over F_3 and F_5
39.14 | abstract_ring_39_14 | python | record | verdict only since 2026-11-06 (W-GFIX39): 325/325 admitted by the predicates, 2 answers, 161 distinct instances, modal `homomorphism` 168/325 = 52%
39.14 | abstract_ring_39_14_edge | python | record | verdict only since 2026-11-06 (W-GFIX39): 75/75 admitted by the predicates, 2 answers, 50 distinct instances, modal `homomorphism` 38/75 = 51%
39.15 | abstract_ring_39_15 | lean | record | 325/325 admitted by the predicates, 5 distinct answers, 5 distinct instances (the question's number tuples), modal `kernel={0,4};image={0,1,2,3}` 74/325 = 23%; 5 instances: the generator draws 5 (n, d) pairs (§5)
39.15 | abstract_ring_39_15_edge | lean | record | 75/75 admitted by the predicates, 5 distinct answers, 5 distinct instances (the question's number tuples), modal `kernel={0,4,8};image={0,1,2,3}` 18/75 = 24%; 5 instances: the generator draws 5 (n, d) pairs (§5)
39.16 | abstract_ring_39_16 | lean | record | degenerate: I is all of Z_n (n prime) and the order is 1, 102/325; 223/325 admitted by the predicates, 5 distinct answers, 11 distinct instances (the question's number tuples), modal `order=3` 82/223 = 37%; the same builder output as 39.9 (§3)
39.16 | abstract_ring_39_16_edge | lean | record | degenerate: I is all of Z_n (n prime) and the order is 1, 24/75; 51/75 admitted by the predicates, 5 distinct answers, 11 distinct instances (the question's number tuples), modal `order=3` 15/51 = 29%; the same builder output as 39.9 (§3)
```

Counts: 32 rows; 30 `record`, 0 `beside`, 2 `none`.

## 2. Tool

Band 39 is in bands 31-84: Lean when the lane passes the probe of STYLE
§6.1, else Python. A template group shares one tool set (L53).

**Lean lanes.** The values are elements of `ZMod n`, finite sets of them,
the order of a quotient and the kernel of a map, and Mathlib states each of
them:

- 39.1, 39.3: an element of `ZMod n` is pinned by its representative
  `.val` in 0 … n − 1. An equality in `ZMod n` with the value on the right
  does not pin it: `(2 : ZMod 13) * 5 = 23` holds, so a wrong guess would
  pass (STYLE §5.4).
- 39.4: the units as the representatives k with `IsUnit (k : ZMod n)`, a
  `Finset.filter` of `Finset.range n`. The property is Mathlib's `IsUnit`,
  not the gcd test the DSL trace uses. `decide +kernel` closes it for
  n ≤ 15 (the generator's range is 6-15).
- 39.9, 39.16: `Nat.card (ZMod n ⧸ I)` for an ideal `I` whose carrier is the
  set the question lists. The proof is Lagrange for modules,
  `Submodule.card_eq_card_quotient_mul_card`, with the card of the listed
  set decided by the kernel. `u` builds the ideal from the listed set (its
  three closure fields by `decide +kernel`), so the statement is not
  vacuous and the value is unique. Probes `ignored/spec03/w-aa39/lean/p3.lean`
  and `p4.lean` (`omega` cannot read `Nat.card ↑{0, 2, …}`; the
  `Nat.card_eq_card_toFinset` rewrite does it).
- 39.15: the question writes the map, `f(x)=x mod d`, so the statement is
  that function on the representatives: the kernel is the filter where
  `x % d = 0` and the image is `(Finset.range n).image (fun x : ℕ => x % d)`.

**Python lanes.**

- 39.5. Zero divisors and nilpotents are one template group, so one tool.
  `IsNilpotent (k : ZMod n)` has no `Decidable` instance in Mathlib, so a
  `Finset.filter` by it does not elaborate (probe `p1.lean` P5b: "failed to
  synthesize DecidablePred"), and a bounded `∃ k ≤ n, a ^ k = 0` is an
  arithmetic restatement, not the property (§6.1 shadow). The Python op
  writes the definitions (a ≠ 0 with a·b = 0 for some b ≠ 0; a^k = 0 for
  some k in 1 … n) or the two theorems (gcd(a, n) > 1; the multiples of the
  radical of n, `math.prod(sympy.primefactors(n))`).
- 39.10, 39.11, 39.13. A polynomial over F_p as a Lean value is a
  `(ZMod p)[X]` term. The kernel does not decide equality there (probe
  `p5.lean` a1: "Tactic `decide` failed … reduction got stuck"), and a hole
  of that type does not pin the printed form: X² + 2 and X² − 1 are the same
  element of (ZMod 3)[X], so a guess in a non-canonical form would pass.
  Python prints the expression with coefficients 0 … p − 1, the answer's
  form: `sympy.expand(e, modulus=p)` for sums and products, and
  `symmetric=False` on `sympy.div`, `sympy.quo` and `sympy.rem` (the default
  prints `x - 1` for `x + 2` over F_3). The variable is not a question
  letter (the question writes coefficient tuples), so each lane declares it
  (`declare: letters=x`).
- `sympy.Poly` is not used: its print is `Poly(2*x**3 + 2*x + 2, x,
  modulus=3)`, not the answer's form (L95), and `.as_expr` is not in the
  API manifest.

**None lanes.** §1 and the coverage rows give each reason with its
measurement; §6 lists the question defects behind them.

## 3. Instance and IR

No generator of band 39 carries a structured instance that the ops read;
every number of a record comes from the question. The questions write no
`$…$` span: `Z_13`, `F_5`, `a=2`, `S={0,3}`, `f=(0,1,1)` and `f(x)=x mod 3`
are question numbers (`nN`) and question structures (`dN`). A coefficient
tuple is low-endian, as the question says ("(low-endian coeffs)"), and the
program reads it with `enumerate`.

Measured on census.json (seeds 1-400, every generator):

- 39.4 and 39.5: the instance is n alone, 10 values (6-15) and 8 values
  (4, 6, 8, 9, 10, 12, 15, 16). Every answer is a function of n, so the lane
  has as many distinct answers as instances.
- 39.9 and 39.16 draw the same (n, I) at every seed: 325/325 standard-lane
  seeds hold equal instances, and so do 40.5 (H for I) and 40.9 of band 40
  (§6 B-4). There are 13 instances; the 2 with n prime (7, 11) list all of
  Z_n as I, which the lane drops (`degenerate:`), so 11 remain. The answer
  is always the least nonzero element d of I, because the builder lists
  I = (d) with d ∣ n and Z_n/(d) has order d. That is a theorem the model
  may learn, not a copy of the answer: the record computes |Z_n|/|I| by
  Lagrange, and the leak column of §5 counts these draws.
- 39.15 draws 5 (n, d) pairs: (6, 3), (12, 3), (12, 4), (8, 4), (10, 5). Its
  answer is a function of the pair, so 5 answers (§6 B-5).
- 39.13 draws one modulus per field: F_2[x]/(x^2+x+1), F_3[x]/(x^2+1),
  F_5[x]/(x^2+3) (`rings._QUOT_MODULI`). The lane has two op lines, one for
  the modulus with an x term.
- 39.1 and 39.13 spend a third of their draws on a factor 0 or 1 (117/325
  and 104/325, §6 B-6), which the lanes drop.

## 4. Tool records

Every sampler record is the first admitted seed of its lane, rendered by
`make_record.py` from the lane block (`ignored/spec03/w-aa39/tools/assemble.py`).

### 4.1 39.1

```lane
stage: 39.1
lane: abstract_ring_39_1 abstract_ring_39_1_edge
tool: lean
kind: value
type: int
hole-type: ℕ
op: zmod_product(n1, n2, n3)
degenerate: n[1] < 2 or n[2] < 2
```

```record
stage: 39.1
lane: abstract_ring_39_1
seed: 3
source: sampler
tool: lean
kind: value
tokens: 77
---
Finite ring task. Compute the product a·b in the stated ring. Inputs: Z_13, a=2, b=5.
<|tool|>lean
import Mathlib
theorem t : ((2 : ZMod 13) * 5).val = 10 := by
  decide +kernel
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

```record
stage: 39.1
lane: abstract_ring_39_1_edge
seed: 14
source: sampler
tool: lean
kind: value
tokens: 72
---
Compute exactly. Compute the product a·b in the stated ring. Values: Z_15, a=8, b=3.
<|tool|>lean
import Mathlib
theorem t : ((8 : ZMod 15) * 3).val = 9 := by
  decide +kernel
<|/tool|>
<|A|>9<|/A|><|endoftext|>
```

### 4.2 39.3

```lane
stage: 39.3
lane: abstract_ring_39_3 abstract_ring_39_3_edge
tool: lean
kind: value
type: record
read: sum=$0;product=$1 => ($0, $1)
hole-type: ℕ ; ℕ
op: zmod_sum_product(n1, n2, n3)
degenerate: n[1] == 1 or n[2] == 1
```

```record
stage: 39.3
lane: abstract_ring_39_3
seed: 3
source: sampler
tool: lean
kind: value
tokens: 100
---
Finite ring task. Compute the sum and the product of a and b. Inputs: Z_14, a=3, b=6.
<|tool|>lean
import Mathlib
theorem t : ((3 : ZMod 14) + 6).val = 9 ∧ ((3 : ZMod 14) * 6).val = 4 := by
  decide +kernel
<|/tool|>
<|A|>sum=9;product=4<|/A|><|endoftext|>
```

```record
stage: 39.3
lane: abstract_ring_39_3_edge
seed: 14
source: sampler
tool: lean
kind: value
tokens: 97
---
Compute exactly. Compute the sum and the product of a and b. Values: Z_14, a=4, b=5.
<|tool|>lean
import Mathlib
theorem t : ((4 : ZMod 14) + 5).val = 9 ∧ ((4 : ZMod 14) * 5).val = 6 := by
  decide +kernel
<|/tool|>
<|A|>sum=9;product=6<|/A|><|endoftext|>
```

### 4.3 39.4

```lane
stage: 39.4
lane: abstract_ring_39_4 abstract_ring_39_4_edge
tool: lean
kind: value
type: set
hole-type: Finset ℕ
op: zmod_units(n1)
```

```record
stage: 39.4
lane: abstract_ring_39_4
seed: 2
source: sampler
tool: lean
kind: value
tokens: 80
---
Units. List the units of the stated ring. Given Z_6.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 6).filter (fun k : ℕ => IsUnit (k : ZMod 6)) = {1, 5} := by
  decide +kernel
<|/tool|>
<|A|>{1,5}<|/A|><|endoftext|>
```

```record
stage: 39.4
lane: abstract_ring_39_4_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 102
---
Compute exactly. List the units of the stated ring. Values: Z_7.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 7).filter (fun k : ℕ => IsUnit (k : ZMod 7)) = {1, 2, 3, 4, 5, 6} := by
  decide +kernel
<|/tool|>
<|A|>{1,2,3,4,5,6}<|/A|><|endoftext|>
```

### 4.4 39.5

```lane
stage: 39.5
lane: abstract_ring_39_5 abstract_ring_39_5_edge
tool: python
type: record
read: zero_divisors={$0};nilpotents={$1} => ({$0}, {$1})
op: zero_divisors_nilpotents(n1)
```

```record
stage: 39.5
lane: abstract_ring_39_5
seed: 2
source: sampler
tool: python
kind: value
tokens: 151
---
Zero Divisors and Nilpotents. List the zero divisors and the nilpotents of the stated ring. Given Z_4.
<|tool|>python
import sympy
Z = range(4)
print((sympy.FiniteSet(*(a for a in Z if a != 0 and any(a * b % 4 == 0 for b in Z if b != 0))), sympy.FiniteSet(*(a for a in Z if any(pow(a, k, 4) == 0 for k in range(1, 4 + 1))))))
<|/tool|>
<|A|>zero_divisors={2};nilpotents={0,2}<|/A|><|endoftext|>
```

```record
stage: 39.5
lane: abstract_ring_39_5_edge
seed: 1
source: sampler
tool: python
kind: value
tokens: 123
---
Compute exactly. List the zero divisors and the nilpotents of the stated ring. Values: Z_6.
<|tool|>python
import math
import sympy
print((sympy.FiniteSet(*(a for a in range(1, 6) if math.gcd(a, 6) > 1)), sympy.FiniteSet(*range(0, 6, math.prod(sympy.primefactors(6))))))
<|/tool|>
<|A|>zero_divisors={2,3,4};nilpotents={0}<|/A|><|endoftext|>
```

### 4.5 39.9

```lane
stage: 39.9
lane: abstract_ring_39_9 abstract_ring_39_9_edge
tool: lean
kind: value
type: int
read: order=$0 => $0
hole-type: ℕ
op: quotient_ring_order(n1, d1)
degenerate: len(n) == n[0] + 1
```

```record
stage: 39.9
lane: abstract_ring_39_9
seed: 2
source: sampler
tool: lean
kind: value
tokens: 242
---
Quotient Ring Order. Find the order of the quotient ring R/I. Given Z_12, I={0,2,4,6,8,10}.
<|tool|>lean
import Mathlib
theorem t (I : Ideal (ZMod 12)) (h1 : (I : Set (ZMod 12)) = {0, 2, 4, 6, 8, 10}) : Nat.card (ZMod 12 ⧸ I) = 2 := by
  have h2 := Submodule.card_eq_card_quotient_mul_card I
  rw [Nat.card_zmod, ← SetLike.coe_sort_coe, h1, Nat.card_eq_card_toFinset] at h2
  rw [show ({0, 2, 4, 6, 8, 10} : Set (ZMod 12)).toFinset.card = 6 by decide +kernel] at h2
  omega
<|/tool|>
<|A|>order=2<|/A|><|endoftext|>
```

```record
stage: 39.9
lane: abstract_ring_39_9_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 240
---
Compute exactly. Find the order of the quotient ring R/I. Values: Z_12, I={0,2,4,6,8,10}.
<|tool|>lean
import Mathlib
theorem t (I : Ideal (ZMod 12)) (h1 : (I : Set (ZMod 12)) = {0, 2, 4, 6, 8, 10}) : Nat.card (ZMod 12 ⧸ I) = 2 := by
  have h2 := Submodule.card_eq_card_quotient_mul_card I
  rw [Nat.card_zmod, ← SetLike.coe_sort_coe, h1, Nat.card_eq_card_toFinset] at h2
  rw [show ({0, 2, 4, 6, 8, 10} : Set (ZMod 12)).toFinset.card = 6 by decide +kernel] at h2
  omega
<|/tool|>
<|A|>order=2<|/A|><|endoftext|>
```

### 4.6 39.10

```lane
stage: 39.10
lane: abstract_ring_39_10 abstract_ring_39_10_edge
tool: python
type: record
read: sum=$0;product=$1 => ($0, $1)
declare: letters=x
op: gf_poly_sum_product(n1, d1, d2)
```

```record
stage: 39.10
lane: abstract_ring_39_10
seed: 2
source: sampler
tool: python
kind: value
tokens: 141
---
Add and multiply the polynomials f and g (low-endian coeffs). Here F_2, f=(0,1), g=(1,1).
<|tool|>python
import sympy
x = sympy.symbols('x')
f = sum(c * x ** i for i, c in enumerate((0, 1)))
g = sum(c * x ** i for i, c in enumerate((1, 1)))
print((sympy.expand(f + g, modulus=2), sympy.expand(f * g, modulus=2)))
<|/tool|>
<|A|>sum=1;product=x^2+x<|/A|><|endoftext|>
```

```record
stage: 39.10
lane: abstract_ring_39_10_edge
seed: 1
source: sampler
tool: python
kind: value
tokens: 168
---
Finite ring task. Add and multiply the polynomials f and g (low-endian coeffs). Inputs: F_2, f=(0,1,1), g=(1,0,1).
<|tool|>python
import sympy
x = sympy.symbols('x')
f = sum(c * x ** i for i, c in enumerate((0, 1, 1)))
g = sum(c * x ** i for i, c in enumerate((1, 0, 1)))
print((sympy.expand(f + g, modulus=2), sympy.expand(f * g, modulus=2)))
<|/tool|>
<|A|>sum=x+1;product=x^4+x^3+x^2+x<|/A|><|endoftext|>
```

### 4.7 39.11

```lane
stage: 39.11
lane: abstract_ring_39_11 abstract_ring_39_11_edge
tool: python
type: record
read: q=$0;r=$1 => ($0, $1)
declare: letters=x
op: gf_poly_divmod(n1, d1, d2)
```

```record
stage: 39.11
lane: abstract_ring_39_11
seed: 2
source: sampler
tool: python
kind: value
tokens: 134
---
Divide f by g (low-endian coeffs). Data: F_2, f=(0,0,1,1), g=(0,1).
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.div(sum(c * x ** i for i, c in enumerate((0, 0, 1, 1))), sum(c * x ** i for i, c in enumerate((0, 1))), x, modulus=2, symmetric=False))
<|/tool|>
<|A|>q=x^2+x;r=0<|/A|><|endoftext|>
```

```record
stage: 39.11
lane: abstract_ring_39_11_edge
seed: 1
source: sampler
tool: python
kind: value
tokens: 167
---
Polynomial Division. Divide f by g (low-endian coeffs). Given F_2, f=(1,0,0,1), g=(1,1).
<|tool|>python
import sympy
x = sympy.symbols('x')
f = sum(c * x ** i for i, c in enumerate((1, 0, 0, 1)))
g = sum(c * x ** i for i, c in enumerate((1, 1)))
print((sympy.quo(f, g, x, modulus=2, symmetric=False), sympy.rem(f, g, x, modulus=2, symmetric=False)))
<|/tool|>
<|A|>q=x^2+x+1;r=0<|/A|><|endoftext|>
```

### 4.8 39.13

```lane
stage: 39.13
lane: abstract_ring_39_13 abstract_ring_39_13_edge
tool: python
type: expr
declare: letters=x
op: search('x\\^2\\+x\\+1\\)', q) => gf_quotient_product_linear(n1, n2, n3, d1, d2)
op: gf_quotient_product(n1, n2, n3, d1, d2)
degenerate: (n[3] < 2 and n[4] == 0) or (n[5] < 2 and n[6] == 0)
```

```record
stage: 39.13
lane: abstract_ring_39_13
seed: 3
source: sampler
tool: python
kind: value
tokens: 145
---
Finite ring task. Multiply a and b in the stated quotient field (low-endian coeffs). Inputs: F_5[x]/(x^2+3), a=(1,2), b=(4,3).
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.rem(sum(c * x ** i for i, c in enumerate((1, 2))) * sum(c * x ** i for i, c in enumerate((4, 3))), x ** 2 + 3, x, modulus=5, symmetric=False))
<|/tool|>
<|A|>x+1<|/A|><|endoftext|>
```

```record
stage: 39.13
lane: abstract_ring_39_13_edge
seed: 1
source: sampler
tool: python
kind: value
tokens: 143
---
Compute exactly. Multiply a and b in the stated quotient field (low-endian coeffs). Values: F_5[x]/(x^2+3), a=(4,4), b=(2,0).
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.rem(sum(c * x ** i for i, c in enumerate((4, 4))) * sum(c * x ** i for i, c in enumerate((2, 0))), x ** 2 + 3, x, modulus=5, symmetric=False))
<|/tool|>
<|A|>3x+3<|/A|><|endoftext|>
```

### 4.9 39.15

```lane
stage: 39.15
lane: abstract_ring_39_15 abstract_ring_39_15_edge
tool: lean
kind: value
type: record
read: kernel={$0};image={$1} => ({$0}, {$1})
hole-type: Finset ℕ ; Finset ℕ
op: mod_map_kernel_image(n1, n2, n3)
```

```record
stage: 39.15
lane: abstract_ring_39_15
seed: 2
source: sampler
tool: lean
kind: value
tokens: 150
---
Ring Kernel and Image. Enumerate ker(f) and im(f) for the stated ring map. Given f:Z_6→Z_3, f(x)=x mod 3.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 6).filter (fun x : ℕ => x % 3 = 0) = {0, 3} ∧ (Finset.range 6).image (fun x : ℕ => x % 3) = {0, 1, 2} := by
  decide +kernel
<|/tool|>
<|A|>kernel={0,3};image={0,1,2}<|/A|><|endoftext|>
```

```record
stage: 39.15
lane: abstract_ring_39_15_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 148
---
Compute exactly. Enumerate ker(f) and im(f) for the stated ring map. Values: f:Z_6→Z_3, f(x)=x mod 3.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 6).filter (fun x : ℕ => x % 3 = 0) = {0, 3} ∧ (Finset.range 6).image (fun x : ℕ => x % 3) = {0, 1, 2} := by
  decide +kernel
<|/tool|>
<|A|>kernel={0,3};image={0,1,2}<|/A|><|endoftext|>
```

### 4.10 39.16

```lane
stage: 39.16
lane: abstract_ring_39_16 abstract_ring_39_16_edge
tool: lean
kind: value
type: int
read: order=$0 => $0
hole-type: ℕ
op: quotient_ring_order(n1, d1)
degenerate: len(n) == n[0] + 1
```

```record
stage: 39.16
lane: abstract_ring_39_16
seed: 2
source: sampler
tool: lean
kind: value
tokens: 245
---
Ring Assembly. Assemble the ideal and quotient-order leaves to give |R/I|. Given Z_12, I={0,2,4,6,8,10}.
<|tool|>lean
import Mathlib
theorem t (I : Ideal (ZMod 12)) (h1 : (I : Set (ZMod 12)) = {0, 2, 4, 6, 8, 10}) : Nat.card (ZMod 12 ⧸ I) = 2 := by
  have h2 := Submodule.card_eq_card_quotient_mul_card I
  rw [Nat.card_zmod, ← SetLike.coe_sort_coe, h1, Nat.card_eq_card_toFinset] at h2
  rw [show ({0, 2, 4, 6, 8, 10} : Set (ZMod 12)).toFinset.card = 6 by decide +kernel] at h2
  omega
<|/tool|>
<|A|>order=2<|/A|><|endoftext|>
```

```record
stage: 39.16
lane: abstract_ring_39_16_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 246
---
Compute exactly. Assemble the ideal and quotient-order leaves to give |R/I|. Values: Z_12, I={0,2,4,6,8,10}.
<|tool|>lean
import Mathlib
theorem t (I : Ideal (ZMod 12)) (h1 : (I : Set (ZMod 12)) = {0, 2, 4, 6, 8, 10}) : Nat.card (ZMod 12 ⧸ I) = 2 := by
  have h2 := Submodule.card_eq_card_quotient_mul_card I
  rw [Nat.card_zmod, ← SetLike.coe_sort_coe, h1, Nat.card_eq_card_toFinset] at h2
  rw [show ({0, 2, 4, 6, 8, 10} : Set (ZMod 12)).toFinset.card = 6 by decide +kernel] at h2
  omega
<|/tool|>
<|A|>order=2<|/A|><|endoftext|>
```


### 4.11 39.6 (verdict, W-GFIX39)

Since the generator fix of 2026-11-06 (maintainer ruling 4) the answer is the
verdict alone, `field` or `not_field`. The statement is Mathlib's
`IsField (ZMod n)` or its negation, a `P` / `¬ P` pair (STYLE §5.3), so no
refutation lines are needed. The positive proof is the field instance of
`ZMod p` under `Fact (Nat.Prime p)`; the negative proof takes the least
non-unit k ≥ 2 (the witness the DSL trace's `wit:` line names) and lets
`decide +kernel` refute every candidate inverse. The witness is a proof line, never a
statement value, so the weight lies on the `¬` (the parting point).

```lane
stage: 39.6
lane: abstract_ring_39_6 abstract_ring_39_6_edge
tool: lean
kind: verdict
type: field => label
type: not_field => label
op: zmod_field_verdict(n1)
```

```record
stage: 39.6
lane: abstract_ring_39_6
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 103
---
Task (field Test): Is the stated ring a field? Data: Z_4.
<|tool|>lean
import Mathlib
theorem t : ¬ IsField (ZMod 4) := by
  intro h1
  obtain ⟨b, h2⟩ := h1.mul_inv_cancel (show (2 : ZMod 4) ≠ 0 by decide +kernel)
  revert b
  decide +kernel
<|/tool|>
<|A|>not_field<|/A|><|endoftext|>
```
```record
stage: 39.6
lane: abstract_ring_39_6
seed: 4
source: sampler
tool: lean
kind: verdict
tokens: 91
---
Finite ring task. Is the stated ring a field? Inputs: Z_17.
<|tool|>lean
import Mathlib
theorem t : IsField (ZMod 17) := by
  have h1 : Fact (Nat.Prime 17) := ⟨by norm_num⟩
  exact Field.toIsField (ZMod 17)
<|/tool|>
<|A|>field<|/A|><|endoftext|>
```
```record
stage: 39.6
lane: abstract_ring_39_6_edge
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 103
---
Field Test. Is the stated ring a field? Given Z_35.
<|tool|>lean
import Mathlib
theorem t : ¬ IsField (ZMod 35) := by
  intro h1
  obtain ⟨b, h2⟩ := h1.mul_inv_cancel (show (5 : ZMod 35) ≠ 0 by decide +kernel)
  revert b
  decide +kernel
<|/tool|>
<|A|>not_field<|/A|><|endoftext|>
```

### 4.12 39.7 (verdict, W-GFIX39)

`IsDomain (ZMod n)` or its negation. The positive proof is the instance
Mathlib infers for a prime modulus; the negative proof takes the least
zero-divisor pair a·b ≡ 0 (the DSL trace's `wit:` pair), applies
`mul_eq_zero` under the assumed instance, and `decide +kernel` refutes both
disjuncts.

```lane
stage: 39.7
lane: abstract_ring_39_7 abstract_ring_39_7_edge
tool: lean
kind: verdict
type: domain => label
type: not_domain => label
op: zmod_domain_verdict(n1)
```

```record
stage: 39.7
lane: abstract_ring_39_7
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 104
---
Integral Domain Test. Is the stated ring an integral domain? Given Z_4.
<|tool|>lean
import Mathlib
theorem t : ¬ IsDomain (ZMod 4) := by
  intro h1
  have h2 := (mul_eq_zero (M₀ := ZMod 4) (a := 2) (b := 2)).1 (by decide +kernel)
  revert h2
  decide +kernel
<|/tool|>
<|A|>not_domain<|/A|><|endoftext|>
```
```record
stage: 39.7
lane: abstract_ring_39_7
seed: 4
source: sampler
tool: lean
kind: verdict
tokens: 79
---
Finite ring task. Is the stated ring an integral domain? Inputs: Z_7.
<|tool|>lean
import Mathlib
theorem t : IsDomain (ZMod 7) := by
  have h1 : Fact (Nat.Prime 7) := ⟨by norm_num⟩
  infer_instance
<|/tool|>
<|A|>domain<|/A|><|endoftext|>
```
```record
stage: 39.7
lane: abstract_ring_39_7_edge
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 107
---
Integral Domain Test. Is the stated ring an integral domain? Given Z_15.
<|tool|>lean
import Mathlib
theorem t : ¬ IsDomain (ZMod 15) := by
  intro h1
  have h2 := (mul_eq_zero (M₀ := ZMod 15) (a := 3) (b := 5)).1 (by decide +kernel)
  revert h2
  decide +kernel
<|/tool|>
<|A|>not_domain<|/A|><|endoftext|>
```

### 4.13 39.8 (verdict, W-GFIX39)

The question asks whether the listed S is an ideal of Z_n. The program prints
the bool (maintainer 2026-10-05, DESIGN-GUIDE N-29) and the two `read:` lines map
the DSL labels to it. `zmod_ideal_test` has two shapes: the ideal axioms over
the residues (0 ∈ S, S + S ⊆ S, r·S ⊆ S), and the theorem that the ideals of
Z_n are the multiples of a divisor of n, `S == set(range(0, n, math.gcd(n,
*S)))`. Lean would state `∃ I : Ideal (ZMod n), (I : Set (ZMod n)) = S` and
its negation; the negative proof needs a closure counterexample threaded
through `SetLike` coercions, so this lane keeps the tool W-AA39 chose.

```lane
stage: 39.8
lane: abstract_ring_39_8 abstract_ring_39_8_edge
tool: python
type: record
read: ideal => True
read: not_ideal => False
op: zmod_ideal_test(n1, d1)
```

```record
stage: 39.8
lane: abstract_ring_39_8
seed: 2
source: sampler
tool: python
kind: value
tokens: 77
---
Task (ideal Test): Is S an ideal of the stated ring? Data: Z_12, S={0,3}.
<|tool|>python
import math
S = {0, 3}
print(S == set(range(0, 12, math.gcd(12, *S))))
<|/tool|>
<|A|>not_ideal<|/A|><|endoftext|>
```
```record
stage: 39.8
lane: abstract_ring_39_8
seed: 4
source: sampler
tool: python
kind: value
tokens: 95
---
Work the finite case. Is S an ideal of the stated ring? Setup: Z_6, S={0,3}.
<|tool|>python
S = {0, 3}
print(0 in S and all((a + b) % 6 in S for a in S for b in S) and all(r * a % 6 in S for r in range(6) for a in S))
<|/tool|>
<|A|>ideal<|/A|><|endoftext|>
```
```record
stage: 39.8
lane: abstract_ring_39_8_edge
seed: 1
source: sampler
tool: python
kind: value
tokens: 119
---
Compute exactly. Is S an ideal of the stated ring? Values: Z_12, S={0,2,4,6,8,10}.
<|tool|>python
S = {0, 2, 4, 6, 8, 10}
print(0 in S and all((a + b) % 12 in S for a in S for b in S) and all(r * a % 12 in S for r in range(12) for a in S))
<|/tool|>
<|A|>ideal<|/A|><|endoftext|>
```

### 4.14 39.12 (verdict, W-GFIX39)

Irreducibility of a polynomial of degree 2 or 3 over F_p is the absence of a
root. `gf_poly_irreducible` writes it as `sympy.gcd(f, x**p - x,
modulus=p) == 1` (the roots of f in F_p are the roots of that gcd) or as f(r)
for every residue r from the low-endian tuple. `sympy.factor_list(...,
modulus=p)` was tried first: it prints a SymPy 1.13 deprecation warning on 425
of the 3,036 polynomials of degree 2-3 over F_2 … F_7, and a program's stderr
fails it; `Poly.is_irreducible` is not in the API manifest. The op refuses a
degree outside 2-3, where a root test does not decide.

```lane
stage: 39.12
lane: abstract_ring_39_12 abstract_ring_39_12_edge
tool: python
type: record
read: irreducible => True
read: reducible => False
declare: letters=x
op: gf_poly_irreducible(n1, d1)
```

```record
stage: 39.12
lane: abstract_ring_39_12
seed: 2
source: sampler
tool: python
kind: value
tokens: 115
---
Finite ring task. Is the polynomial f irreducible over the stated field (low-endian coeffs)? Inputs: F_2, f=(1,1,1).
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.gcd(sum(c * x ** i for i, c in enumerate((1, 1, 1))), x ** 2 - x, modulus=2) == 1)
<|/tool|>
<|A|>irreducible<|/A|><|endoftext|>
```
```record
stage: 39.12
lane: abstract_ring_39_12
seed: 5
source: sampler
tool: python
kind: value
tokens: 92
---
Is the polynomial f irreducible over the stated field (low-endian coeffs)? Data: F_5, f=(4,0,3,2).
<|tool|>python
print(all(sum(c * r ** i for i, c in enumerate((4, 0, 3, 2))) % 5 != 0 for r in range(5)))
<|/tool|>
<|A|>reducible<|/A|><|endoftext|>
```
```record
stage: 39.12
lane: abstract_ring_39_12_edge
seed: 1
source: sampler
tool: python
kind: value
tokens: 113
---
Is the polynomial f irreducible over the stated field (low-endian coeffs)? Here F_2, f=(1,0,1,1).
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.gcd(sum(c * x ** i for i, c in enumerate((1, 0, 1, 1))), x ** 2 - x, modulus=2) == 1)
<|/tool|>
<|A|>irreducible<|/A|><|endoftext|>
```

### 4.15 39.14 (verdict, W-GFIX39)

`zmod_ring_hom_test` checks both ring laws over every pair (a, b) of Z_n, by
nested generators or by `itertools.product`, or uses the theorem that an
additive map from Z_n is x ↦ x·f(1) with n·f(1) ≡ 0 (mod d), multiplicative
iff f(1)² ≡ f(1). The map is read as an ordered list (`f.ordered()`): the
question writes `f=[…]`, the images of 0 … n − 1.

```lane
stage: 39.14
lane: abstract_ring_39_14 abstract_ring_39_14_edge
tool: python
type: record
read: homomorphism => True
read: not_homomorphism => False
op: zmod_ring_hom_test(n1, n2, d1)
```

```record
stage: 39.14
lane: abstract_ring_39_14
seed: 2
source: sampler
tool: python
kind: value
tokens: 147
---
Task (ring Homomorphism): Is the stated map f a ring homomorphism? Data: f:Z_9→Z_3, f=[0,1,2,0,1,2,0,1,2].
<|tool|>python
f = [0, 1, 2, 0, 1, 2, 0, 1, 2]
print(all(f[x] == x * f[1] % 3 for x in range(9)) and 9 * f[1] % 3 == 0 and f[1] * f[1] % 3 == f[1])
<|/tool|>
<|A|>homomorphism<|/A|><|endoftext|>
```
```record
stage: 39.14
lane: abstract_ring_39_14
seed: 4
source: sampler
tool: python
kind: value
tokens: 174
---
Ring Homomorphism. Is the stated map f a ring homomorphism? Given f:Z_12→Z_4, f=[0,1,3,3,0,1,2,2,0,1,2,3].
<|tool|>python
f = [0, 1, 3, 3, 0, 1, 2, 2, 0, 1, 2, 3]
print(all(f[(a + b) % 12] == (f[a] + f[b]) % 4 and f[a * b % 12] == f[a] * f[b] % 4 for a in range(12) for b in range(12)))
<|/tool|>
<|A|>not_homomorphism<|/A|><|endoftext|>
```
```record
stage: 39.14
lane: abstract_ring_39_14_edge
seed: 1
source: sampler
tool: python
kind: value
tokens: 165
---
Finite ring task. Is the stated map f a ring homomorphism? Inputs: f:Z_12→Z_3, f=[0,1,2,0,1,2,0,1,2,0,1,2].
<|tool|>python
f = [0, 1, 2, 0, 1, 2, 0, 1, 2, 0, 1, 2]
print(all(f[x] == x * f[1] % 3 for x in range(12)) and 12 * f[1] % 3 == 0 and f[1] * f[1] % 3 == f[1])
<|/tool|>
<|A|>homomorphism<|/A|><|endoftext|>
```


## 5. Learnability

Per admitted lane over the census draws (seeds 1-400) that no lane predicate
drops (`ignored/spec03/w-aa39/tools/lanestats.py`): kept/all, distinct
answers, distinct instances (the question's number tuples), modal answer
share, and the share of draws whose answer values are all numbers of the
question (a value leak).

| stage | lane | kept | answers | instances | modal share | value leak (harness) | every answer number in the question |
|---|---|---|---|---|---|---|---|
| 39.1 | abstract_ring_39_1 | 208/325 | 14 | 176 | 15% | 15/208 | 28/208 |
| 39.1 | abstract_ring_39_1_edge | 44/75 | 13 | 43 | 16% | 2/44 | 7/44 |
| 39.3 | abstract_ring_39_3 | 258/325 | 110 | 209 | 4% | 0/258 | 0/258 |
| 39.3 | abstract_ring_39_3_edge | 62/75 | 50 | 60 | 5% | 0/62 | 0/62 |
| 39.4 | abstract_ring_39_4 | 325/325 | 10 | 10 | 13% | 0/325 | 0/325 |
| 39.4 | abstract_ring_39_4_edge | 75/75 | 10 | 10 | 15% | 0/75 | 0/75 |
| 39.5 | abstract_ring_39_5 | 325/325 | 8 | 8 | 16% | 0/325 | 0/325 |
| 39.5 | abstract_ring_39_5_edge | 75/75 | 8 | 8 | 17% | 0/75 | 0/75 |
| 39.9 | abstract_ring_39_9 | 223/325 | 5 | 11 | 37% | 0/223 | 223/223 |
| 39.9 | abstract_ring_39_9_edge | 51/75 | 5 | 11 | 29% | 0/51 | 51/51 |
| 39.10 | abstract_ring_39_10 | 325/325 | 242 | 254 | 4% | 0/325 | 91/325 |
| 39.10 | abstract_ring_39_10_edge | 75/75 | 67 | 69 | 3% | 0/75 | 21/75 |
| 39.11 | abstract_ring_39_11 | 325/325 | 181 | 248 | 5% | 0/325 | 201/325 |
| 39.11 | abstract_ring_39_11_edge | 75/75 | 61 | 68 | 5% | 0/75 | 45/75 |
| 39.13 | abstract_ring_39_13 | 221/325 | 24 | 175 | 10% | 25/221 | 164/221 |
| 39.13 | abstract_ring_39_13_edge | 55/75 | 23 | 53 | 9% | 10/55 | 39/55 |
| 39.15 | abstract_ring_39_15 | 325/325 | 5 | 5 | 23% | 0/325 | 0/325 |
| 39.15 | abstract_ring_39_15_edge | 75/75 | 5 | 5 | 24% | 0/75 | 0/75 |
| 39.16 | abstract_ring_39_16 | 223/325 | 5 | 11 | 37% | 0/223 | 223/223 |
| 39.16 | abstract_ring_39_16_edge | 51/75 | 5 | 11 | 29% | 0/51 | 51/51 |

The verdict lanes of the generator fix of 2026-11-06 (W-GFIX39; census of
seeds 1-400 at `ignored/spec03/w-gfix39/census.json`, `logs/lanestats-after.txt`).
Every draw is admitted. The leak column here counts draws whose answer label is
a word of the question: the positive label of a yes/no question is the word
the question asks about (`Is the stated ring a field?` → `field`), the
claim-echo case of the 9.2 ruling, not a copy; it is right on the draws where
the verdict is positive and nowhere else, which is the modal share.

| stage | lane | kept | answers | instances | modal share | label is a word of the question | every answer number in the question |
|---|---|---|---|---|---|---|---|
| 39.6 | abstract_ring_39_6 | 325/325 | 2 | 23 | 50% | 163/325 | 0/325 |
| 39.6 | abstract_ring_39_6_edge | 75/75 | 2 | 21 | 60% | 30/75 | 0/75 |
| 39.7 | abstract_ring_39_7 | 325/325 | 2 | 13 | 50% | 163/325 | 0/325 |
| 39.7 | abstract_ring_39_7_edge | 75/75 | 2 | 13 | 60% | 30/75 | 0/75 |
| 39.8 | abstract_ring_39_8 | 325/325 | 2 | 55 | 53% | 173/325 | 0/325 |
| 39.8 | abstract_ring_39_8_edge | 75/75 | 2 | 35 | 53% | 40/75 | 0/75 |
| 39.12 | abstract_ring_39_12 | 325/325 | 2 | 151 | 51% | 166/325 | 0/325 |
| 39.12 | abstract_ring_39_12_edge | 75/75 | 2 | 58 | 60% | 45/75 | 0/75 |
| 39.14 | abstract_ring_39_14 | 325/325 | 2 | 161 | 52% | 168/325 | 0/325 |
| 39.14 | abstract_ring_39_14_edge | 75/75 | 2 | 50 | 51% | 38/75 | 0/75 |

39.7 draws 13 values of n (the composite pool and the primes of the
builder); 39.6 draws 23. The instance is the one number n, and the verdict
is a function of it (prime or not), so a model can memorize 13 or 23 entries;
the record's proof still names the least non-unit (the least zero-divisor
pair) for each composite n.

Reading of the leak columns. The harness column (`compare_admission.py`) counts
admitted rows whose whole guess is a token of the question. The last column
counts rows where every number of the answer is also a number of the
question, which is much looser:

- 39.1: 17/252 harness hits are products that equal a stated factor
  (a·b ≡ a in Z_n with b ≢ 1, for example 3·5 = 3 in Z_6); a real
  computation, kept.
- 39.13: 35/276 harness hits are short results such as `x+1` that also occur
  inside the stated modulus `x^2+x+1`; coincidences of the text, kept.
- 39.9, 39.16: every answer d is the least nonzero element of the listed
  ideal (Z_n/(d) has order d for d ∣ n). This is a theorem the model can
  learn, so it is kept and named here; the harness counts no hit because
  `order=d` is not a token of the question.

## 6. Question defects (for the repair queue; generators are not edited, R1)

Counts over seeds 1-400 (census.json, `ignored/spec03/w-aa39/tools/measure.py`).

| id | stages | defect | count | example | blocks a record |
|---|---|---|---|---|---|
| B-1 | 39.8, 39.12, 39.14 | FIXED 2026-11-06 (maintainer ruling 4, W-GFIX39: the answer is the verdict alone; the lanes are records, §4.13-§4.15). Was: the answer appends fields the question does not ask for (`\|S\|=…,n=…`, `deg=…,p=…`, `\|dom\|=…,\|cod\|=…`); the builder comments call it the 2026-07-20/07-26 CollapseFix against a two-label answer; n, p, \|dom\| and \|cod\| are copies of the question | 400/400 per stage; 0 draws ask for a field | 39.8 s2 `Task (ideal Test): Is S an ideal of the stated ring? Data: Z_12, S={0,3}.` → `not_ideal;\|S\|=2,n=12` | yes |
| B-2 | 39.6, 39.7 | FIXED 2026-11-06 (maintainer ruling 4, W-GFIX39: the answer is the verdict alone, the witness stays in the trace's `wit:` line; the lanes are records, §4.11-§4.12). Was: the witness of a negative answer follows a rule the question does not state (the least k ≥ 2 with gcd(k, n) ≠ 1; the lexicographically least pair) while other witnesses exist | 39.6: 273 of 287 not_field draws have a second witness; 39.7: 177 of 207 not_domain draws | 39.6 s2 `Task (field Test): Is the stated ring a field? Data: Z_4.` → `not_field:witness=2` | yes |
| B-3 | 39.2 | the answer `char=n` copies the stated Z_n | 400/400 | s2 `Find the characteristic of the stated ring. Data: Z_15.` → `char=15` | yes |
| B-4 | 39.9, 39.16 (and 40.5, 40.9) | four stages draw the same (n, I) at every seed; 39.16 asks the same question in an assembly frame | 325/325 seeds equal | 39.16 s2 `Ring Assembly. Assemble the ideal and quotient-order leaves to give \|R/I\|. Given Z_12, I={0,2,4,6,8,10}.` → `order=2` | no (records admitted; the data repeats) |
| B-5 | 39.15 | 5 instances in 400 draws | 5 | `f:Z_6→Z_3, f(x)=x mod 3` | no (admitted, listed) |
| B-6 | 39.1, 39.13, 39.9, 39.16 | a large share of degenerate draws: a factor 0 or 1 (39.1: 148/400, 39.13: 124/400), I = Z_n (39.9, 39.16: 126/400 each) | as stated | 39.1 s2 `Z_5, a=0, b=0` → `0` | no (dropped by `degenerate:`) |
| B-7 | 39.16 | the question names the DSL's proof machinery ("Assemble the ideal and quotient-order leaves") | 400/400 | as B-4 | no |
| B-8 | all of band 39 | the frame `Task (<title>):` lowercases only the first letter of the title (`Task (ring Operation):`, `Task (zero Divisors and Nilpotents):`); the edge frame `Boundary ring Operation:` does the same | 1184 draws over bands 39-40 | 39.1 s2 `Task (ring Operation): Compute the product a·b in the stated ring. Data: Z_5, a=0, b=0.` | no |

## 7. Lint

`./.venv/bin/python scripts/trace_design/lint_records.py --rules v2` on this file (Lean kernel checks on the 3070):

Run on 2026-10-17 over both W-AA39 files together (`--jobs 2`, Lean on the 3070), exit 0:

```text
SUMMARY PASS (v2 rules): admissible records 32 (32 pass, 0 fail; python 8/8, lean 24/24), beside design exemplars (NOT admissible) 0/0, controls 0/0, violations 0
```

Per file: `band-39-rings/rings.md: python 8/8 pass, lean 12/12 pass, beside exemplars 0/0 pass, controls 0/0 pass`.

`lint_records.py --self-test`: `SELF-TEST PASS (v2 rules): 79 fixture blocks + host-down`.

Admission (`admission admit --bands 39-40 --seeds 1-400 --tools python,lean`): 5358 of 6400 draws admitted, 1042 `degenerate_instance` rejects, 0 collisions, exemplars 32 match and 0 mismatch, 0 Lean rows with a non-empty response.

W-GFIX39 run on 2026-11-07 over the four files the generator fix touched (bands 39, 40, 50-52, 67-70; `--jobs 2`, Lean on the 3070), after the verdict lanes were added:

```text
SUMMARY PASS (v2 rules): admissible records 130 (130 pass, 0 fail; python 28/28, lean 102/102), beside design exemplars (NOT admissible) 0/0, controls 0/0, violations 0
```

Per file: `band-39-rings/rings.md: python 17/17 pass, lean 18/18 pass`; `band-40-algebra-assembly/algebra-assembly.md: python 9/9 pass, lean 15/15 pass`. `--self-test`: `SELF-TEST PASS (v2 rules): 79 fixture blocks + host-down`.

Admission after the fix (`admission admit --bands 38-40 --seeds 1-400 --tools python,lean`): 9358 of 10400 draws admitted, 1042 `degenerate_instance` rejects, 0 collisions, exemplars 67 match and 0 mismatch, 0 Lean rows with a non-empty response; against the run before the fix, every row of the stages that had a record is the same outside `compiler_version`, and the nine verdict stages add 400 rows each.

## 8. Not verified

- The Lean statements were kernel-checked on the 3070 for the draws of seeds 1-400 that admission emits; instances outside the generator's ranges (n > 15 for the units filter, n up to the op limit 64) are not checked for kernel time.
- The maintainer ruled on B-1 and B-2 on 2026-11-06 (ruling 4: "fix those generators"); the generator fix and the verdict lanes are W-GFIX39's. The Python verdict lanes print a bool that `read:` maps to the label; DESIGN-GUIDE N-29 records the maintainer's ruling for 35.3 and 35.11 and says the other yes/no label lanes are not ruled, so these follow the ruled pattern without their own ruling.
- `zmod_ring_hom_test` checks f(a + b) and f(ab), not f(1) = 1, as the generator's trace does. On seeds 1-400 every `homomorphism` draw has f(1) = 1 (206/206), so the unital and the non-unital notion agree on the data; a draw of x ↦ 0 would split them. Mathlib's `RingHom` is unital, which is one reason this lane stays Python.
- The Python polynomial ops were checked against a coefficient-list oracle on the parity generator's ranges (p in {2, 3, 5, 7}, degrees 1-3); other primes and degrees are not tested.
- No training run used these records.
