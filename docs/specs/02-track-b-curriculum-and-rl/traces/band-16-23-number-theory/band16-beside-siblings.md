# Trace family: number_theory.band16_beside_siblings

Status: new sibling family, migrated to [STYLE.md](../STYLE.md) v2.2 (2026-09-27, W-SIB); the lint result is in §11.

Op lanes: migrated (Spec 03 T-603, W-NT, 2026-10-01). Every Python lane block states `op:` lines (STYLE §8.5) or `why-raw:`; a program quoted in the prose below describes the template the op lane replaced.

Lean op lanes (Spec 03 T-608, W-L2, 2026-10-05): every Lean lane block below states `op:` lines (`tool_records/ops/lean_numtheory.py`), the `beside` lanes too (their records are design exemplars; the lint checks each one against its op lane). Each op reads its numbers from the question (`nN`, the template's `#k = sN` slots, one op line per bind line) and writes the template's statement and proof; for every admitted draw of seeds 1-400 the body, the theorems checked beside `t` and the answer marks are the template lane's, except the Pell first solution of 16.21 (lean-recipes.md F-2: the search names `k`, not the solution's `y`, and is left out when y0 = 1). A verdict op decides the outcome from the question's numbers and refuses a guess that names another; a value op refuses a guess the numbers do not give. A proof quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: SIB-BESIDE-N16. Date: 2026-09-26.

This file holds six new substages, 16.19 to 16.24. Each one is the sibling
that a band-16 family file asks for in its §8 table (maintainer ruling R1: the old
stages are not edited). The old family files are not changed here; S22 is
migrating them to STYLE v2.2.

| sibling | beside | requirements met | old lanes it replaces in the tool channel |
|---|---|---|---|
| 16.19 | 16.17 | [arithmetic-functions.md](arithmetic-functions.md) §8 B-A2, B-A3, B-A4, B-A6 | `lte_invalid`, `p2_odd_exponent_invalid`, `zero_reject` |
| 16.20 | 16.13 | [theorem-families.md](theorem-families.md) §8 B-12, B-13, B-14 | `small_table`, `legendre_reject`, `zero_residue` |
| 16.21 | 16.14 | [diophantine.md](diophantine.md) §8 B-E4 (square `D` only) | `square_d_reject` |
| 16.22 | 16.11 | [theorem-families.md](theorem-families.md) §8 B-9 | `wilson_prime` |
| 16.23 | 16.9 | [theorem-families.md](theorem-families.md) §8 B-3, B-4 | `same_modulus_conflict` |
| 16.24 | 16.15 | [diophantine.md](diophantine.md) §8 B-E1, B-E7 (16.15 lanes only) | `construct`, `obstruct`, `prime_3_mod4_obstruct` |

Not built here (§11): the negative-`D` half of B-E4 and B-E3 (16.14
`negative_d_reject`), and the 16.16 exponential forms of B-E7 (`mod4_reject`,
`parity_reject`, `mod3_reject`).

The repair-queue items D-25 (a) and (b) of
`.agents/notes/proposed/bug-fix/2026-09-26-deferred-stage-repair-queue.md` are
not inherited. D-25 (a) is the false bound of the 16.14 negative-`D` trace; 16.21
draws no negative `D`. D-25 (b) is the non-unique 16.15 `construct` answer;
16.24 answers the whole set of pairs.

## 1. Substages covered

| id | name | generator (`generators/beside_siblings/number_theory_16.py`) | beside_of | lanes |
|---|---|---|---|---|
| 16.19 | p-adic Valuations Asked | `padic_valuation_siblings_16_19` | 16.17 | `v2_power_difference`, `lte_branch`, `valuation_or_undefined` |
| 16.20 | Square Target Solvability | `square_target_16_20` | 16.13 | `square_target` |
| 16.21 | Fundamental Pell Solution | `pell_first_solution_16_21` | 16.14 | `pell_first_solution` |
| 16.22 | Factorial Mod n | `factorial_mod_n_16_22` | 16.11 | `factorial_mod_n` |
| 16.23 | Congruence Pair Merge | `congruence_pair_16_23` | 16.9 | `congruence_pair` |
| 16.24 | All Two-Square Pairs | `two_square_pairs_16_24` | 16.15 | `two_square_pairs` |

Draw mix, per stage:

- 16.19: one lane of three, uniform. `v2_power_difference`: odd `b` in [3, 99], `e` even in [2, 64] or odd in [1, 63] with equal chance. `lte_branch`: `p ∈ {3, 5, 7, 11, 13}`, the outcome drawn first with equal chance, then `b` in [2, 99] with that outcome, `e` in [1, 40]. `valuation_or_undefined`: `p ∈ {2, 3, 5, 7, 11}`, `v = 0` with chance 1/3, else `v = p^k·m` with `p ∤ m`, `k ≤ 6`, `v ≤ 20,000`.
- 16.20: `m` in [5, 30]; the target `c` is 0 (10%), a nonzero square residue (40%) or a non-residue (50%).
- 16.21: `D` a square `a²`, `a ≤ 31` (35%), else a non-square `D < 700` whose continued fraction reaches the fundamental solution in at most 3 steps with `y ≤ 300` (230 values).
- 16.22: `n` a prime in [5, 250] (50%), `n = 4` (3%), else a composite in [6, 250].
- 16.23: moduli in [2, 40]: same modulus (15%, residues differ, always `no solution`), coprime (10%), gcd > 1 and compatible (37%), gcd > 1 and incompatible (38%). A solvable pair is kept only when the merged residue is neither given residue and the second modulus does not divide the first (§8 B-4 of theorem-families.md).
- 16.24: `n` in [1, 300], with and without a representation with equal chance.

```coverage
module: beside_siblings/number_theory_16.py
stage | lane | tool | status | note
16.19 | v2_power_difference | lean | record | odd and even exponents in one wording
16.19 | lte_branch | lean | record | verdict table P / ¬ P, labels LTE applies / LTE invalid (ruling P3)
16.19 | valuation_or_undefined | lean | record | ℕ∞ value; `undefined` reads as ⊤
16.19 | valuation_or_undefined | python | record | dual lane (v2.4 K2, W2-B3): `sympy.multiplicity`, guarded by the same "value is 0" check the lean block's bind lines use
16.20 | square_target | lean | record | verdict table P / ¬ P over ZMod m
16.20 | square_target | python | record | dual lane (v2.4 K2, W2-B3): `sqrt_mod` decides x^2=c (mod m) on every m in seeds 1-400, prime or composite (see §9); W-B3 (API map): `square_mod_verdict` adds `is_nthpow_residue` and, for odd prime m, `legendre_symbol`
16.21 | pell_first_solution | lean | record | value verdict: IsLeast or `= ∅` (square D)
16.22 | factorial_mod_n | lean | record | one value statement for prime and composite n
16.23 | congruence_pair | lean | record | value verdict: T-CRT or `↔ False`
16.24 | two_square_pairs | lean | record | set value; `no solution` reads as the empty set
16.21 | pell_first_solution | python | record | dual lane (W-B3, the API map's 16.21 host for `continued_fraction_periodic` and `_convergents`): `pell_first_or_none`, the first convergent of √D that solves it, else `no solution` (a square D has a finite expansion); or a square-D gate and a search over y or x; 400 draws, 152 answers, modal `no solution` 36%
16.23 | congruence_pair | python | record | dual lane (W-B3 pass 3): `crt_merge`, the 16.9 op. W-LIBFIRST (2026-11-07): library calls only, `sympy.ntheory.modular.crt` where the moduli are pairwise coprime (its contract) and `sympy.ntheory.modular.solve_congruence` for any moduli (least residue and lcm, or None); the old `c[0] % M` repair of crt and the search over 0..lcm − 1 are gone; 400 draws, 205 answers, modal `no solution` 47.8%
16.24 | two_square_pairs | python | record | dual lane (W-B3 pass 3 and the API map's 16.24 host for `itertools.combinations_with_replacement`): `two_square_pairs`, the set of pairs 0 ≤ x ≤ y, `EmptySet` for `no solution`; 400 draws, 218 instances, modal `no solution` 46.5%
```

## 2. Tool

`lean` for every lane except 16.20 `square_target`, which is a dual lane
(v2.4 K2): band 16 is in the 15/16/20/23/31/35 row of STYLE.md §6.1, so a
lane there may carry a `tool: python` block beside its `tool: lean` block.
`square_target` does (W2-B3, 2026-09-29; see §9 for why `sqrt_mod`, not a
Legendre/Jacobi symbol, is the Python decision). Every other lane of this
file stays Lean-only. Each lane uses the §5.6 form of its concept, the
same form as its parent's lane block:

- `v2_power_difference`: a residue-style value, `padicValNat 2 (b ^ e - 1) = v`. The parent's `p2_lte` block writes the parity gates `Odd b ∧ Even e ∧` first. The sibling asks for the value at both parities with one wording, so the gate is no part of the question, and the statement is the value alone (one signature for both parities).
- `lte_branch`: the parent's `lte_invalid` verdict table (arithmetic-functions.md §5.3), unchanged.
- `valuation_or_undefined`: the parent's `zero_reject` form, `emultiplicity p (v : ℕ) = k` with `k : ℕ∞` (arithmetic-functions.md §5.4).
- `square_target`: `∃ x : ZMod m, x ^ 2 = c` and its negation, the 16.13 form.
- `pell_first_solution`: the 16.14 `first_solution square_d_reject` block (diophantine.md §5.1): `IsLeast` in the product order on ℕ × ℕ, and `= ∅` for the label `no solution`.
- `factorial_mod_n`: a residue, `Nat.factorial (n - 1) % n = r`. Wilson's gated form (`Nat.Prime p ∧ …`) does not apply: the sibling asks for the residue at composite `n` too, where it is a value (0, or 2 at `n = 4`), not a rejection.
- `congruence_pair`: T-CRT with the guard `R < M`, and `↔ False` for `no solution` (§5.6), as the 16.9 block.
- `two_square_pairs`: the find-all form `{(x, y) : ℕ × ℕ | x ≤ y ∧ x ^ 2 + y ^ 2 = n} = S`, as the 16.15 block.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <stage> --seeds ...`
(the v2.1 sampler of HEAD), SmolLM2 token counts as printed. One record per
trace branch that the §5 records do not already show in full.

```text
stage 16.19  generator padic_valuation_siblings_16_19  class olympiad_data.generators.beside_siblings.number_theory_16.PadicValuationSiblingGenerator

===== seed 1  tokens 189  answer '1'
Find the 2-adic valuation v_2(75^9-1) for base 75 and exponent 9.
<|S|>
<|0|> given: b=75, e=9
<|1|> goal: v_2(75^9−1)
<|2|> route: valuation
<|3|> gate: b=75 odd, e=9 odd → v_2(b^e−1)=v_2(b−1)
<|4|> inv: b^e−1=(b−1)(b^{e−1}+…+b+1); e odd terms, each odd → sum odd
<|5|> eval: 75−1=74=2^1·37 → v_2=1
<|6|> check: v_2(75^9−1)=1 ✓
<|7|> answer: 1
<|/S|>
<|A|>
1
<|/A|>

===== seed 7  tokens 232  answer 'LTE applies'
For p=5, b=11, e=35, does the odd-prime LTE branch v_p(b^e-1)=v_p(b-1)+v_p(e) apply? Answer LTE applies or LTE invalid.
<|S|>
<|0|> given: p=5, b=11, e=35
<|1|> goal: p odd prime ∧ p∣b−1 ∧ p∤b ∧ e≠0?
<|2|> route: valuation
<|3|> gate: 5∈ℙ, 5 \bmod 2=1
<|4|> eval: (11−1) \bmod 5=0 → 5∣10
<|5|> eval: 11 \bmod 5=1 → 5∤11
<|6|> eval: e=35≠0
<|7|> check: 5∣11−1 ✓, 5∤11 ✓ → LTE applies
<|8|> answer: LTE applies
<|/S|>
<|A|>
LTE applies
<|/A|>

===== seed 20  tokens 100  answer 'undefined'
What is the largest k with 3^k dividing 0? Answer undefined if every power of 3 divides it.
<|S|>
<|0|> given: p=3, v=0
<|1|> goal: v_3(v) ∨ undefined
<|2|> route: valuation
<|3|> gate: v=0 → 3^k∣0 ∀k
<|4|> check: no maximal k → undefined ✓
<|5|> answer: undefined
<|/S|>
<|A|>
undefined
<|/A|>
stage 16.20  generator square_target_16_20  class olympiad_data.generators.beside_siblings.number_theory_16.SquareTargetGenerator

===== seed 2  tokens 159  answer 'solution exists'
Is there an integer x with x^2 ≡ 0 (mod 7)? Answer solution exists or no solution.
<|S|>
<|0|> given: x^2≡0 (\bmod 7)
<|1|> goal: ∃x?
<|2|> route: residue_table
<|3|> inv: (7−x)^2≡x^2 (\bmod 7) → x=0..3
<|4|> eval: x^2 = 0,1,4,9
<|5|> eval: \bmod 7 → 0,1,4,2
<|6|> check: x=0: 0 \bmod 7=0 → solution exists ✓
<|7|> answer: solution exists
<|/S|>
<|A|>
solution exists
<|/A|>
stage 16.21  generator pell_first_solution_16_21  class olympiad_data.generators.beside_siblings.number_theory_16.PellFirstSolutionGenerator

===== seed 1  tokens 273  answer '(385, 16)'
Find the fundamental (smallest positive) solution of x^2-579y^2=1, or answer no solution.
<|S|>
<|0|> given: x^2−579y^2=1, x,y>0
<|1|> goal: least (x,y)
<|2|> route: pell_continued_fraction
<|3|> gate: 24^2=576<579<625=25^2 → a0=24
<|4|> eval: k=0: p/q=24/1; 24^2−579·1^2=−3
<|5|> eval: k=1: m=1·24−0=24, d=(579−24^2)÷1=3, a=⌊(24+24)/3⌋=16; p=16·24+1=385, q=16·1+0=16
<|6|> check: 385^2−579·16^2=1 ✓
<|7|> answer: (385, 16)
<|/S|>
<|A|>
(385, 16)
<|/A|>

===== seed 2  tokens 188  answer 'no solution'
Find the fundamental (smallest positive) solution of x^2-144y^2=1, or answer no solution.
<|S|>
<|0|> given: x^2−144y^2=1, x,y>0
<|1|> goal: least (x,y)
<|2|> route: pell_square_d
<|3|> gate: 12^2=144 → D square
<|4|> rw: (x−12y)(x+12y)=1
<|5|> eval: x+12y≥1 ∧ (x−12y)(x+12y)=1 → x−12y=x+12y=1 → y=0
<|6|> check: y=0, y>0 ✗ → no solution ✓
<|7|> answer: no solution
<|/S|>
<|A|>
no solution
<|/A|>
stage 16.22  generator factorial_mod_n_16_22  class olympiad_data.generators.beside_siblings.number_theory_16.FactorialModNGenerator

===== seed 2  tokens 225  answer '100'
Compute (n-1)! modulo n for n=101.
<|S|>
<|0|> given: n=101
<|1|> goal: (101−1)! \bmod 101
<|2|> route: wilson_or_factor
<|3|> eval: ⌊√101⌋=10; 101 \bmod 2=1, 101 \bmod 3=2, 101 \bmod 5=1, 101 \bmod 7=3
<|4|> gate: no prime ≤10 divides 101 → 101 prime
<|5|> use: wilson: (101−1)! ≡ −1 (\bmod 101)
<|6|> eval: −1+101=100
<|7|> check: (101−1)! \bmod 101=100 ✓
<|8|> answer: 100
<|/S|>
<|A|>
100
<|/A|>
stage 16.23  generator congruence_pair_16_23  class olympiad_data.generators.beside_siblings.number_theory_16.CongruencePairGenerator

===== seed 1  tokens 294  answer '440 mod 480'
Solve the system x ≡ 20 (mod 30), x ≡ 24 (mod 32): give x mod lcm, or answer no solution.
<|S|>
<|0|> given: x≡20 (\bmod 30), x≡24 (\bmod 32)
<|1|> goal: x \bmod M or ∅
<|2|> route: crt_merge
<|3|> eval: \gcd(30,32)=2
<|4|> eval: 24−20=4; 4 \bmod 2=0
<|5|> eval: M=30·32÷2=480
<|6|> rw: x=20+30t, 15t≡2 (\bmod 16)
<|7|> eval: 15^{−1} \bmod 16=15
<|8|> eval: t=2·15 \bmod 16=14
<|9|> eval: R=20+30·14=440
<|0|> check: 440 \bmod 30=20, 440 \bmod 32=24 ✓
<|1|> answer: 440 mod 480
<|/S|>
<|A|>
440 mod 480
<|/A|>

===== seed 5  tokens 161  answer 'no solution'
Solve the system x ≡ 2 (mod 13), x ≡ 24 (mod 26): give x mod lcm, or answer no solution.
<|S|>
<|0|> given: x≡2 (\bmod 13), x≡24 (\bmod 26)
<|1|> goal: x \bmod M or ∅
<|2|> route: crt_merge
<|3|> eval: \gcd(13,26)=13
<|4|> eval: 24−2=22; 22 \bmod 13=9
<|5|> check: 13∤22 → no solution ✓
<|6|> answer: no solution
<|/S|>
<|A|>
no solution
<|/A|>
stage 16.24  generator two_square_pairs_16_24  class olympiad_data.generators.beside_siblings.number_theory_16.TwoSquarePairsGenerator

===== seed 121  tokens 269  answer '{(1, 13), (7, 11)}'
List every pair (x, y) of integers with 0 <= x <= y and x^2+y^2=170; answer no solution if there is none.
<|S|>
<|0|> given: x^2+y^2=170, 0≤x≤y
<|1|> goal: all (x,y)
<|2|> route: two_squares
<|3|> bound: x≤y → 2x^2≤170 → x≤9
<|4|> eval: x=0..9: 170−x^2 = 170,169,166,161,154,145,134,121,106,89
<|5|> eval: x=1 → 169=13^2, x=7 → 121=11^2
<|6|> check: 1^2+13^2=170 7^2+11^2=170 ✓
<|7|> answer: {(1, 13), (7, 11)}
<|/S|>
<|A|>
{(1, 13), (7, 11)}
<|/A|>
```

## 4. Instance and IR

- 16.19 `v2_power_difference`: `b, e : ℕ`, `b` odd. `ans := v₂(b^e − 1)`. The trace reads it as `v₂(b − 1)` for odd `e` and `v₂(b − 1) + v₂(b + 1) + v₂(e) − 1` for even `e` (the parity of the stated `e` fixes the branch). Type `int`.
- 16.19 `lte_branch`: `p, b, e : ℕ`. `ans := LTE applies` iff `p` is an odd prime, `p ∣ b − 1`, `p ∤ b` and `e ≠ 0`; else `LTE invalid`. Type `label`.
- 16.19 `valuation_or_undefined`: `p, v : ℕ`. `ans := undefined` at `v = 0`, else `max {k : p^k ∣ v}`. Type `int`, or `label` read as ∞ (`read: undefined => oo`).
- 16.20: `m, c : ℕ`, `0 ≤ c < m`. `ans := solution exists` iff `c ∈ {x² mod m}`; the witness is the least `x ≤ ⌊m/2⌋`. Type `label`.
- 16.21: `D : ℕ`. `ans := no solution` when `D` is a square, else the least `(x, y)` with `y > 0` and `x² − D·y² = 1`, found by the continued fraction of `√D`. Type `record`, `read: ($0, $1) => ($0, $1)`: under `type: tuple` the comparator reads the thousands separator of `(2,449, 105)` as an element comma.
- 16.22: `n : ℕ`, `n ≥ 4`. `ans := (n − 1)! mod n`: `n − 1` for prime `n` (Wilson), 2 at `n = 4`, else 0. Type `int`.
- 16.23: `a, m1, b, m2 : ℕ`. `g := gcd(m1, m2)`; `ans := no solution` when `g ∤ b − a`, else `R mod M` with `M := lcm(m1, m2)` and `R` the merged residue. Type `record`, `read: $0 mod $1 => ($0, $1)`.
- 16.24: `n : ℕ`. `ans := {(x, y) : 0 ≤ x ≤ y, x² + y² = n}` in ascending `x`, or `no solution` for the empty set. Type `set`, `read: no solution => set()` on the empty set.

`cert_payload` carries `sibling_family`, `stage`, `lane`, `beside_of`,
`instance`, `branch`, `answer` and the data fields above. The oracle
(`certification/oracles/beside_families_n16.py`) recomputes each answer with
code that does not import the generator: repeated division for valuations, a
full residue scan, a direct `y` search for Pell, `math.factorial`, a scan of
one period for the congruence pair, and a scan of all pairs for two squares.
Its marks tie the recomputed fact to the trace's `check:` line, so each draw
certifies at C2 under `policy="olympiad_certified"`.

## 5. Tool records

Every record below is `source: sampler`, rendered by `make_record.py` (v2.1
of HEAD) from the draw of its own seed. Each lane has a record per outcome
and per trace branch the first 400 seeds draw, and the largest-token record
of seeds 1-400 of each stage.

### 5.1 16.19 `v2_power_difference`

```text
padicValNat 2 (b ^ e - 1) = ?v
proof: decide +kernel
```

`b ^ e - 1` is never 0 (`b ≥ 3`), so the statement is about a real value, not
the junk value at 0. Seed 1 has odd `e = 9`, seed 2 even `e = 22`.

```lane
stage: 16.19
lane: v2_power_difference
tool: lean
kind: value
type: int
hole-type: ℕ
op: power_difference_valuation(n1, n6, n7)
```

```record
stage: 16.19
lane: v2_power_difference
seed: 1
source: sampler
tool: lean
kind: value
tokens: 74
---
Find the 2-adic valuation v_2(75^9-1) for base 75 and exponent 9.
<|tool|>lean
import Mathlib
theorem t : padicValNat 2 (75 ^ 9 - 1) = 1 := by
  decide +kernel
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 16.19
lane: v2_power_difference
seed: 2
source: sampler
tool: lean
kind: value
tokens: 81
---
What is the largest k such that 2^k divides 13^22-1? Give v_2(13^22-1).
<|tool|>lean
import Mathlib
theorem t : padicValNat 2 (13 ^ 22 - 1) = 3 := by
  decide +kernel
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

### 5.2 16.19 `lte_branch`

The parent's verdict table (arithmetic-functions.md §5.3): the statement is
the hypotheses of `padicValNat.pow_sub_pow` for `x = b`, `y = 1`. The table is
`P` / `¬ P` with no hypotheses, so each record's proof refutes the other label.

```lane
stage: 16.19
lane: lte_branch
tool: lean
kind: verdict
type: LTE applies => label
type: LTE invalid => label
op: search('For p', q) => lte_odd_branch(n1, n2, n3)
op: lte_odd_branch(n3, n4, n5)
```

```record
stage: 16.19
lane: lte_branch
seed: 7
source: sampler
tool: lean
kind: verdict
tokens: 128
---
For p=5, b=11, e=35, does the odd-prime LTE branch v_p(b^e-1)=v_p(b-1)+v_p(e) apply? Answer LTE applies or LTE invalid.
<|tool|>lean
import Mathlib
theorem t : Nat.Prime 5 ∧ Odd 5 ∧ 5 ∣ 11 - 1 ∧ ¬ 5 ∣ 11 ∧ 35 ≠ 0 := by
  decide +kernel
<|/tool|>
<|A|>LTE applies<|/A|><|endoftext|>
```

```record
stage: 16.19
lane: lte_branch
seed: 11
source: sampler
tool: lean
kind: verdict
tokens: 137
---
Check the hypotheses of the odd-prime LTE lemma (p odd prime, p | b-1, p not dividing b, e > 0) for p=13, b=61, e=29. Answer LTE applies or LTE invalid.
<|tool|>lean
import Mathlib
theorem t : ¬ (Nat.Prime 13 ∧ Odd 13 ∧ 13 ∣ 61 - 1 ∧ ¬ 13 ∣ 61 ∧ 29 ≠ 0) := by
  decide +kernel
<|/tool|>
<|A|>LTE invalid<|/A|><|endoftext|>
```

```record
stage: 16.19
lane: lte_branch
seed: 288
source: sampler
tool: lean
kind: verdict
tokens: 138
---
For p=11, b=63, e=31, does the odd-prime LTE branch v_p(b^e-1)=v_p(b-1)+v_p(e) apply? Answer LTE applies or LTE invalid.
<|tool|>lean
import Mathlib
theorem t : ¬ (Nat.Prime 11 ∧ Odd 11 ∧ 11 ∣ 63 - 1 ∧ ¬ 11 ∣ 63 ∧ 31 ≠ 0) := by
  decide +kernel
<|/tool|>
<|A|>LTE invalid<|/A|><|endoftext|>
```

### 5.3 16.19 `valuation_or_undefined`

```text
emultiplicity p (v : ℕ) = ?k        (?k = ⊤ at v = 0, guess undefined)
proof: exact emultiplicity_zero p                                         (v = 0)
       exact emultiplicity_eq_coe.2 ⟨by decide +kernel, by decide +kernel⟩   (v ≠ 0)
```

The question states `v`, so it fixes which proof text applies. The goal of
the trace is written `v_p(v) ∨ undefined` with the letter `v`: the 16.19 trace
never writes `v_p(0)`, which `traces/strategy.py::_check_valuation_zero`
refutes.

In the v2.2 block (W-SIB) the choice is a bind line, not the answer: the
lines whose predicate `any(x == 0 for x in n)` sees the number 0 in the
question select surface 2, whose proof is `emultiplicity_zero`; every other
question selects surface 1. The two surfaces carry the same signature template.
The comparator type is `expr`, because an `int` comparison refuses `oo`, the
value of `undefined` (`read: undefined => oo`, hole `⊤`).

```lane
stage: 16.19
lane: valuation_or_undefined
tool: lean
kind: value
type: expr
read: undefined => oo
hole-type: ℕ∞
op: search('undefined if', q) => multiplicity(n1, n2)
op: multiplicity(n1, n3)
```

```lane
stage: 16.19
lane: valuation_or_undefined
tool: python
type: int
type: undefined => label
op: search('^Find', q) => valuation_or_undefined(n1, n3)
op: valuation_or_undefined(n1, n2)
```

```record
stage: 16.19
lane: valuation_or_undefined
seed: 5
source: sampler
tool: python
kind: value
tokens: 76
---
Find the 5-adic valuation v_5(1250); answer undefined when no finite valuation exists.
Use Python.
<|tool|>python
print(next((k for k in range(1250) if 1250 // 5 ** k % 5 != 0), 'undefined'))
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 16.19
lane: valuation_or_undefined
seed: 17
source: sampler
tool: lean
kind: value
tokens: 101
---
Compute v_7(931), the exponent of 7 in 931, or answer undefined if it has no finite value.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : emultiplicity 7 (931 : ℕ) = 2 := by
  exact emultiplicity_eq_coe.2 ⟨by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 16.19
lane: valuation_or_undefined
seed: 20
source: sampler
tool: python
kind: value
tokens: 72
---
What is the largest k with 3^k dividing 0? Answer undefined if every power of 3 divides it.
Use Python.
<|tool|>python
print(next((k for k in range(0) if 0 // 3 ** k % 3 != 0), 'undefined'))
<|/tool|>
<|A|>undefined<|/A|><|endoftext|>
```

### 5.4 16.20 `square_target`

The three question templates are shared by every target kind, and no template
names the verdict (theorem-families.md §8 B-12, B-13). The target 0 is one draw
of the shared lane (B-14): seed 2 asks `x^2 ≡ 0 (mod 7)`.

```lane
stage: 16.20
lane: square_target
tool: lean
kind: verdict
type: solution exists => label
type: no solution => label
op: square_mod_verdict(n2, n3)
```

W-B3 (2026-10-08, the API map's 16.20 host for `sympy.is_nthpow_residue`):
the Python op is `square_mod_verdict`, the Lean op's namesake. It reuses the
three emitters of band 8's `square_mod_solvable` (the definition over every
residue, `sqrt_mod`, `is_quad_residue`) and adds `sympy.is_nthpow_residue(a,
2, m)` and, for an odd prime m (130 of 400 draws), `sympy.legendre_symbol(a,
m) != -1`. A new emitter on `square_mod_solvable` itself would move the
variant every 8.2 and 8.9 draw key picks.

```lane
stage: 16.20
lane: square_target
tool: python
type: label
wording: 2
op: square_mod_verdict(n2, n3)
```

```record
stage: 16.20
lane: square_target
seed: 1
source: sampler
tool: python
kind: value
note: draw key picks python at this seed (v2.4 dual lane); the seed-1 exemplar was lean before W2-B3 added the python block and is re-rendered here, not kept, since L83 requires a sampler record's tool to be the one the draw key picks
tokens: 70
---
Decide whether x^2 can hit 7 modulo 23: solution exists or no solution?
Use Python.
<|tool|>python
import sympy
print('solution exists' if sympy.legendre_symbol(7, 23) != -1 else 'no solution')
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 16.20
lane: square_target
seed: 2
source: sampler
tool: python
kind: value
note: draw key picks python at this seed (v2.4 dual lane); re-rendered from the pre-W2-B3 lean exemplar for the same reason as seed 1
tokens: 71
---
Is there an integer x with x^2 ≡ 0 (mod 7)? Answer solution exists or no solution.
Use Python.
<|tool|>python
import sympy
print('solution exists' if sympy.sqrt_mod(0, 7) is not None else 'no solution')
<|/tool|>
<|A|>solution exists<|/A|><|endoftext|>
```

```record
stage: 16.20
lane: square_target
seed: 120
source: sampler
tool: lean
kind: verdict
tokens: 80
---
Does the congruence x^2 ≡ 10 (mod 11) have a solution? Answer solution exists or no solution.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ x : ZMod 11, x ^ 2 = 10 := by
  decide +kernel
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

### 5.5 16.21 `pell_first_solution`

The 16.14 block (diophantine.md §5.1) with its `refute:` lines. Square `D`
(seed 2) is asked in the same wording as a non-square `D`, and the question
names the label `no solution` in every template (diophantine.md §8 B-E4).

```lane
stage: 16.21
lane: pell_first_solution
tool: lean
kind: value verdict
type: record
read: ($0, $1) => ($0, $1)
hole-type: ℕ ; ℕ
type: no solution => label
op: pell_first(n2)
```

```record
stage: 16.21
lane: pell_first_solution
seed: 3
source: sampler
tool: lean
kind: value
tokens: 251
---
Find the smallest positive integers x, y with x^2-55y^2=1, or answer no solution if none exist.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : IsLeast {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = 55 * y ^ 2 + 1} (89, 12) := by
  refine ⟨by norm_num, ?_⟩
  rintro ⟨x, y⟩ ⟨h1, h2⟩
  have h3 : ∀ k < 12, 0 < k → ¬ IsSquare (55 * k ^ 2 + 1) := by decide +kernel
  have h4 : 12 ≤ y := not_lt.1 fun h5 => h3 y h5 h1 ⟨x, h2.symm.trans (sq x)⟩
  exact ⟨by nlinarith, h4⟩
<|/tool|>
<|A|>(89, 12)<|/A|><|endoftext|>
```

```record
stage: 16.21
lane: pell_first_solution
seed: 4
source: sampler
tool: lean
kind: verdict
tokens: 158
---
Find the smallest positive integers x, y with x^2-576y^2=1, or answer no solution if none exist.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = 576 * y ^ 2 + 1} = ∅ := by
  ext ⟨x, y⟩
  constructor
  · rintro ⟨h1, h2⟩
    have h3 : 24 * y < x := by nlinarith
    nlinarith
  · intro h4
    aesop
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

W-B3 (2026-10-08) makes the lane dual. The Python op `pell_first_or_none(D)`
(ops/numtheory.py) prints the fundamental solution or `no solution` in one
expression. Its first shape walks the convergents of the periodic continued
fraction of √D (`sympy.continued_fraction_periodic(0, 1, D)`) and takes the
first `(numer, denom)` with p² − D q² = 1, with `'no solution'` as the
default of `next`: a square D has a finite expansion and no such convergent.
The other two shapes test `math.isqrt(D) ** 2 == D` first and then search the
least y (D y² + 1 a square) or the least x. The 16.8 op `pell_first` serves
16.8's question, which never asks for `no solution`.

```lane
stage: 16.21
lane: pell_first_solution
tool: python
type: record
read: ($0, $1) => ($0, $1)
type: no solution => label
op: pell_first_or_none(n2)
```

```record
stage: 16.21
lane: pell_first_solution
seed: 1
source: sampler
tool: python
kind: value
tokens: 125
---
Find the fundamental (smallest positive) solution of x^2-579y^2=1, or answer no solution.
Use Python.
<|tool|>python
import itertools
import math
print('no solution' if math.isqrt(579) ** 2 == 579 else next((x, y) for x in itertools.count(2) for y in range(1, x) if x ** 2 - 579 * y ** 2 == 1))
<|/tool|>
<|A|>(385, 16)<|/A|><|endoftext|>
```

```record
stage: 16.21
lane: pell_first_solution
seed: 2
source: sampler
tool: python
kind: value
tokens: 118
---
Find the fundamental (smallest positive) solution of x^2-144y^2=1, or answer no solution.
Use Python.
<|tool|>python
import itertools
import math
print('no solution' if math.isqrt(144) ** 2 == 144 else next((x, y) for x in itertools.count(2) for y in range(1, x) if x ** 2 - 144 * y ** 2 == 1))
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 16.21
lane: pell_first_solution
seed: 5
source: sampler
tool: python
kind: value
tokens: 153
---
Compute the minimal positive solution (x, y) of x^2-577y^2=1; answer no solution if there is none.
Use Python.
<|tool|>python
import sympy
print(next(((sympy.numer(c), sympy.denom(c)) for c in sympy.continued_fraction_convergents(sympy.continued_fraction_periodic(0, 1, 577)) if sympy.numer(c) ** 2 - 577 * sympy.denom(c) ** 2 == 1), 'no solution'))
<|/tool|>
<|A|>(1,153, 48)<|/A|><|endoftext|>
```

```record
stage: 16.21
lane: pell_first_solution
seed: 14
source: sampler
tool: python
kind: value
tokens: 156
---
Compute the minimal positive solution (x, y) of x^2-544y^2=1; answer no solution if there is none.
Use Python.
<|tool|>python
import itertools
import math
print('no solution' if math.isqrt(544) ** 2 == 544 else next((math.isqrt(544 * y ** 2 + 1), y) for y in itertools.count(1) if math.isqrt(544 * y ** 2 + 1) ** 2 == 544 * y ** 2 + 1))
<|/tool|>
<|A|>(2,449, 105)<|/A|><|endoftext|>
```

### 5.6 16.22 `factorial_mod_n`

Every template writes `(n-1)!` (theorem-families.md §8 B-9). Seed 2 is prime,
seed 1 composite with two distinct factors, seed 44 is `n = 4`.

```lane
stage: 16.22
lane: factorial_mod_n
tool: lean
kind: value
type: int
hole-type: ℕ
op: search('for n', q) => factorial_mod(n2)
op: factorial_mod(n1)
```

```record
stage: 16.22
lane: factorial_mod_n
seed: 1
source: sampler
tool: lean
kind: value
tokens: 61
---
Find the remainder of (28-1)! when divided by 28.
<|tool|>lean
import Mathlib
theorem t : Nat.factorial (28 - 1) % 28 = 0 := by
  decide +kernel
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

```record
stage: 16.22
lane: factorial_mod_n
seed: 2
source: sampler
tool: lean
kind: value
tokens: 66
---
Compute (n-1)! modulo n for n=101.
<|tool|>lean
import Mathlib
theorem t : Nat.factorial (101 - 1) % 101 = 100 := by
  decide +kernel
<|/tool|>
<|A|>100<|/A|><|endoftext|>
```

```record
stage: 16.22
lane: factorial_mod_n
seed: 29
source: sampler
tool: lean
kind: value
tokens: 69
---
Find the remainder of (179-1)! when divided by 179.
<|tool|>lean
import Mathlib
theorem t : Nat.factorial (179 - 1) % 179 = 178 := by
  decide +kernel
<|/tool|>
<|A|>178<|/A|><|endoftext|>
```

```record
stage: 16.22
lane: factorial_mod_n
seed: 44
source: sampler
tool: lean
kind: value
tokens: 53
---
What is (4-1)! mod 4?
<|tool|>lean
import Mathlib
theorem t : Nat.factorial (4 - 1) % 4 = 2 := by
  decide +kernel
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

### 5.7 16.23 `congruence_pair`

The 16.9 block on its `x` surface. Same-modulus pairs (seed 2), other
incompatible pairs (seed 5) and solvable pairs share the three templates
(theorem-families.md §8 B-3).

```lane
stage: 16.23
lane: congruence_pair
tool: lean
kind: value verdict
type: record
read: $0 mod $1 => ($0, $1)
hole-type: ℕ ; ℕ
type: no solution => label
op: crt_system(n1, n2, n3, n4)
```

```record
stage: 16.23
lane: congruence_pair
seed: 1
source: sampler
tool: lean
kind: value
tokens: 132
---
Solve the system x ≡ 20 (mod 30), x ≡ 24 (mod 32): give x mod lcm, or answer no solution.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 30 = 20 ∧ x % 32 = 24 ↔ x % 480 = 440) ∧ 440 < 480 := by
  constructor <;> omega
<|/tool|>
<|A|>440 mod 480<|/A|><|endoftext|>
```

```record
stage: 16.23
lane: congruence_pair
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 114
---
Find all x with x ≡ 5 (mod 26) and x ≡ 23 (mod 26), as R mod M, or answer no solution if none exist.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ∀ x : ℕ, x % 26 = 5 ∧ x % 26 = 23 ↔ False := by
  intro x
  exact iff_false_intro (by omega)
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 16.23
lane: congruence_pair
seed: 5
source: sampler
tool: lean
kind: verdict
tokens: 111
---
Solve the system x ≡ 2 (mod 13), x ≡ 24 (mod 26): give x mod lcm, or answer no solution.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ∀ x : ℕ, x % 13 = 2 ∧ x % 26 = 24 ↔ False := by
  intro x
  exact iff_false_intro (by omega)
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 16.23
lane: congruence_pair
seed: 303
source: sampler
tool: lean
kind: value
tokens: 144
---
Merge the congruences x ≡ 25 (mod 38) and x ≡ 10 (mod 35) into one residue class R mod M, or answer no solution.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 38 = 25 ∧ x % 35 = 10 ↔ x % 1330 = 1165) ∧ 1165 < 1330 := by
  constructor <;> omega
<|/tool|>
<|A|>1,165 mod 1,330<|/A|><|endoftext|>
```

W-B3 pass 3 (2026-10-08): the Python half is the 16.9 op `crt_merge` with
16.9's typing, the merged class `(r, M)` with `M = lcm(m1, m2)` or the label.

```lane
stage: 16.23
lane: congruence_pair
tool: python
type: record
type: no solution => label
read: $0 mod $1 => ($0, $1)
op: crt_merge(n1, n2, n3, n4)
```

```record
stage: 16.23
lane: congruence_pair
seed: 10
source: sampler
tool: python
kind: value
tokens: 108
---
Merge the congruences x ≡ 7 (mod 22) and x ≡ 5 (mod 6) into one residue class R mod M, or answer no solution.
Use Python.
<|tool|>python
import sympy
c = sympy.ntheory.modular.solve_congruence((7, 22), (5, 6))
print(c if c is not None else 'no solution')
<|/tool|>
<|A|>29 mod 66<|/A|><|endoftext|>
```

```record
stage: 16.23
lane: congruence_pair
seed: 11
source: sampler
tool: python
kind: value
tokens: 108
---
Merge the congruences x ≡ 11 (mod 34) and x ≡ 6 (mod 32) into one residue class R mod M, or answer no solution.
Use Python.
<|tool|>python
import sympy
c = sympy.ntheory.modular.solve_congruence((11, 34), (6, 32))
print(c if c is not None else 'no solution')
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

### 5.8 16.24 `two_square_pairs`

The 16.15 block. The question states the bound `0 <= x`, which the carrier ℕ
states in the signature, so `0` is a `wording:` number (§9). Seed 1 has no
representation (`read: no solution => set()`), seed 2 has two pairs.

```lane
stage: 16.24
lane: two_square_pairs
tool: lean
kind: value
type: set
read: no solution => set()
hole-type: Set (ℕ × ℕ)
wording: 0
op: two_square_pairs(n4)
```

```record
stage: 16.24
lane: two_square_pairs
seed: 3
source: sampler
tool: lean
kind: value
tokens: 172
---
List every pair (x, y) of integers with 0 <= x <= y and x^2+y^2=67; answer no solution if there is none.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | x ≤ y ∧ x ^ 2 + y ^ 2 = 67} = ∅ := by
  ext ⟨x, y⟩
  constructor
  · rintro ⟨h1, h2⟩
    have h3 : y ≤ 8 := by nlinarith
    interval_cases y <;> interval_cases x <;> simp_all
  · intro h4
    aesop
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 16.24
lane: two_square_pairs
seed: 4
source: sampler
tool: lean
kind: value
tokens: 173
---
Find all pairs of integers 0 <= x <= y with x^2+y^2=80, or answer no solution.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | x ≤ y ∧ x ^ 2 + y ^ 2 = 80} = {(4, 8)} := by
  ext ⟨x, y⟩
  constructor
  · rintro ⟨h1, h2⟩
    have h3 : y ≤ 8 := by nlinarith
    interval_cases y <;> interval_cases x <;> simp_all
  · intro h4
    aesop
<|/tool|>
<|A|>{(4, 8)}<|/A|><|endoftext|>
```

```record
stage: 16.24
lane: two_square_pairs
seed: 121
source: sampler
tool: lean
kind: value
tokens: 201
---
List every pair (x, y) of integers with 0 <= x <= y and x^2+y^2=170; answer no solution if there is none.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | x ≤ y ∧ x ^ 2 + y ^ 2 = 170} = {(1, 13), (7, 11)} := by
  ext ⟨x, y⟩
  constructor
  · rintro ⟨h1, h2⟩
    have h3 : y ≤ 13 := by nlinarith
    interval_cases y <;> interval_cases x <;> simp_all
  · intro h4
    aesop
<|/tool|>
<|A|>{(1, 13), (7, 11)}<|/A|><|endoftext|>
```

W-B3 pass 3 (2026-10-08): the Python op `two_square_pairs(N)` prints the set
of pairs through `sympy.FiniteSet`, or the label `no solution` when there is
none (W-OPFIX 2026-11-07: the question says "answer no solution", and 16.21,
16.23 and 16.25 print that label; the set is bound as `S` and printed as
`S if S else 'no solution'`, so the label has one print form in band 16; v1
printed `EmptySet`). Its shapes: the unordered pairs of
`range(math.isqrt(N) + 1)` by `itertools.combinations_with_replacement`; a
search with y up to √N and x up to y; or each x up to √(N/2) with its one
candidate y = isqrt(N − x²). The bound `0 <= x` is the start of `range`, so
the op declares `0` consumed.

```lane
stage: 16.24
lane: two_square_pairs
tool: python
type: set
type: no solution => label
op: two_square_pairs(n4)
```

```record
stage: 16.24
lane: two_square_pairs
seed: 1
source: sampler
tool: python
kind: value
tokens: 146
---
List every pair (x, y) of integers with 0 <= x <= y and x^2+y^2=33; answer no solution if there is none.
Use Python.
<|tool|>python
import math
import sympy
S = sympy.FiniteSet(*((x, math.isqrt(33 - x ** 2)) for x in range(math.isqrt(33 // 2) + 1) if math.isqrt(33 - x ** 2) ** 2 == 33 - x ** 2))
print(S if S else 'no solution')
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 16.24
lane: two_square_pairs
seed: 2
source: sampler
tool: python
kind: value
tokens: 143
---
Find all pairs of integers 0 <= x <= y with x^2+y^2=185, or answer no solution.
Use Python.
<|tool|>python
import itertools
import math
import sympy
S = sympy.FiniteSet(*((x, y) for x, y in itertools.combinations_with_replacement(range(math.isqrt(185) + 1), 2) if x ** 2 + y ** 2 == 185))
print(S if S else 'no solution')
<|/tool|>
<|A|>{(4, 13), (8, 11)}<|/A|><|endoftext|>
```

```record
stage: 16.24
lane: two_square_pairs
seed: 6
source: sampler
tool: python
kind: value
tokens: 129
---
Find all pairs of integers 0 <= x <= y with x^2+y^2=1, or answer no solution.
Use Python.
<|tool|>python
import itertools
import math
import sympy
S = sympy.FiniteSet(*((x, y) for x, y in itertools.combinations_with_replacement(range(math.isqrt(1) + 1), 2) if x ** 2 + y ** 2 == 1))
print(S if S else 'no solution')
<|/tool|>
<|A|>{(0, 1)}<|/A|><|endoftext|>
```

## 6. Contract check

Each question fixes the procedure; the computation gives the value.

- 16.19: the question states `b` and `e`; the parity of `e` selects the trace branch. The LTE question states `p`, `b`, `e` and asks for one of two labels it names; the three hypothesis checks are always written. The valuation question states `p` and `v`; `v = 0` selects the zero branch.
- 16.20: the question states `m` and `c`. The trace always lists the squares of `x = 0..⌊m/2⌋` modulo `m`; the table decides the last line.
- 16.21: the question states `D`. Whether `D` is a square selects the branch; the continued fraction is deterministic, and its number of steps follows from `D`.
- 16.22: the question states `n`. Trial division up to `⌊√n⌋` decides prime or composite, and the smallest prime factor fixes the factor pair.
- 16.23: the question states both congruences. `gcd` and the difference modulo `gcd` decide solvability; the merge steps are fixed.
- 16.24: the question states `n`. The bound `x ≤ ⌊√(n/2)⌋` fixes the scan.

No question states its answer: `sibling_gates.py` finds 0 answer collisions,
0 trace-shape collisions and 0 shape failures on seeds 1-400 (§11). The
16.19 numeric answers that also occur as a number of the question (§11) are
small valuations that equal a given by chance, not copies: no given determines
the value alone.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed.

## 8. Beside-stage requirements

This file is itself the sibling family of the requirements cited in the table
at the top. It has no defect that needs a further sibling.

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|

## 9. Conventions

- 16.24 `wording: 0`: the `0` of `0 <= x <= y` is the carrier ℕ, which the signature states as `ℕ × ℕ`.
- 16.19 `v2_power_difference` writes the prime `2` as a lane constant: the stage asks only for the 2-adic valuation.
- 16.20 `square_target`'s Python block `wording: 2`: the exponent `2` of `x^2` is what `sqrt_mod` (a modular square-root call) inherently tests, the same reasoning the design doc gives for `sqrt_mod`/`legendre_symbol`/`jacobi_symbol` elsewhere; not a separate given.
- 16.20 `square_target`'s Python block (W2-B3, 2026-09-29): the modulus `m` ranges over composite and prime values alike (measured over seeds 1-400: 5-24, mixed). `sympy.legendre_symbol(a, m) == 1` and `sympy.jacobi_symbol(a, m) == 1` were both tried as the decision for "does x^2=c (mod m) have a solution" and rejected: `legendre_symbol` raises `ValueError: p should be an odd prime integer` whenever the draw's `m` is composite (measured 270/400), and `jacobi_symbol(a, m) == 1` is a necessary but not sufficient condition for a composite `m` with more than one distinct prime factor, so it disagrees with the DSL answer on 127/400 draws. `sympy.sqrt_mod(c, m) is not None` is the real decision procedure (a Chinese-remainder/Hensel search sympy does internally) and matches the DSL answer on 400/400 draws; it is what the Python block uses. This is the known defect the orchestrator's wave-2 review named; the design doc's `## Calls` entry for `sympy.legendre_symbol`/`sympy.jacobi_symbol` on this lane is withdrawn, not fixed by a guard, since no guard on `m` alone (short of "m is prime", which the lane does not guarantee) makes either symbol correct here.

## 10. Open questions for the maintainer

None.

## 11. Not verified

**v2.2 migration (W-SIB, 2026-09-27).** `lint_records.py --jobs 2` with the other files of W-SIB's set (seven sibling files and band-09-geometry/beside-claims.md), STYLE v2.2 linter, Lean on the 3070: this file lean 25/25 pass, and every L86 probe passes. Hand fixes: 16.19 `valuation_or_undefined` (§5.3: `type: expr`, two surfaces selected by the question number 0); 16.21 `pell_first_solution` (`hole-type: ℕ ; ℕ`, so the search bound is the hole `?2`; the no-solution bound `√D` is a computed slot); 16.24 `two_square_pairs` (the bound `⌊√N⌋` is a computed slot). The several-`read:` lines of v2.2 (STYLE §7) resolve the note below on 16.19 and 16.24. Not verified: Lean on every admitted draw. The older lint notes below refer to the v2.1 file and are kept as history.

Gates: `./.venv/bin/python scripts/trace_design/sibling_gates.py 16.19 16.20 16.21 16.22 16.23 16.24 --seeds 400`
printed `HARD GATES: PASS` for each stage.

| stage | instances | modal share | numeric answer in question | collisions (answer, trace) | shape failures | max DSL tokens SmolLM2 / StarCoder2 |
|---|---|---|---|---|---|---|
| 16.19 | 359 | 0.183 | 28/235 (small values equal to a given by chance, §6) | 0, 0 | 0 | 244 / 246 |
| 16.20 | 247 | 0.523 | 0 | 0, 0 | 0 | 268 / 269 |
| 16.21 | 182 | 0.363 | 0/255 | 0, 0 | 0 | 493 / 505 |
| 16.22 | 164 | 0.423 (`0`) | 0/400 | 0, 0 | 0 | 255 / 262 |
| 16.23 | 399 | 0.478 | 0/209 | 0, 0 | 0 | 318 / 320 |
| 16.24 | 218 | 0.465 | 0/214 | 0, 0 | 0 | 288 / 285 |

16.22 has 164 instances because `n ≤ 250` has 164 values of the kind it
draws; the answer of a prime `n` is `n − 1`, so the stage teaches the rule,
not a table. 16.21 keeps `D < 700` with at most 3 continued-fraction steps so
the DSL trace fits 512 tokens: the worst of 990 question/`D` pairs measured
497 tokens.

Certification: every stage, seeds 1-200, `build_certification_report(p,
policy="olympiad_certified")`: 200/200 accepted at `C2_PROOF_LEAF`. 16.21 has
one extra `UNKNOWN` check on every draw, `nt_pell_first_solution` of
`certification/oracles/number_theory.py`, whose parser expects the old 16.14
trace; it refutes nothing.

Lint: `lint_records.py band-16-23-number-theory/band16-beside-siblings.md --jobs 1`,
run with the v2.1 linter of HEAD `d231276` (the working tree's linter is
mid-migration to v2.2 by S22), printed `SUMMARY PASS (v2 rules): admissible
records 25 (25 pass, 0 fail; python 0/0, lean 25/25), beside design exemplars
(NOT admissible) 0/0, controls 0/0, violations 0`.

Not verified:
- Only the records in §5 were kernel-checked. The Lean statement of every other draw is checked in Python by the oracle and the tests, not in Lean.
- This file is v2.1. S22's v2.2 migration must add `type:`, `read:` and `proof:` lines to the lane blocks. Two lanes cannot be written in v2.2 yet: 16.19 `valuation_or_undefined` (`read: undefined => oo`) and 16.24 `two_square_pairs` (`read: no solution => set()`) read one guess as a label and the others as values, and a v2.2 lane-level `read:` has no fallback to the plain type (reported to S22 on vlt `trace-design`).
- Mutation: 3 in-process mutants (`_clean_merge` always true, `_v` off by one, `two_square_pairs` keeps the first pair). Each lane test kills its mutant. Certification alone does not kill the `_clean_merge` mutant, because a merged residue equal to a given one is correct, only copyable (B-4). No mutant of the other generators was run.
- The review-only rules of STYLE.md §10 (shortest faithful form).
