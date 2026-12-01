# Trace family: number_theory band-23 siblings (23.13, 23.14, 23.15)

Status: new family (SIB-BESIDE-N23, 2026-09-26), migrated to [STYLE.md](../STYLE.md) v2.2 (2026-09-27, W-SIB); the lint result is in §11.

Op lanes: migrated (Spec 03 T-603, W-NT, 2026-10-01). Every Python lane block states `op:` lines (STYLE §8.5) or `why-raw:`; a program quoted in the prose below describes the template the op lane replaced.

Lean op lanes (Spec 03 T-608, W-L2, 2026-10-05): every Lean lane block below states `op:` lines (`tool_records/ops/lean_numtheory.py`), the `beside` lanes too (their records are design exemplars; the lint checks each one against its op lane). Each op reads its numbers from the question (`nN`, the template's `#k = sN` slots, one op line per bind line) and writes the template's statement and proof; for every admitted draw of seeds 1-400 the body, the theorems checked beside `t` and the answer marks are the template lane's. A verdict op decides the outcome from the question's numbers and refuses a guess that names another; a value op refuses a guess the numbers do not give. A proof quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: SIB-BESIDE-N23. Date: 2026-09-26.

This file covers the three corrected sibling stages that SIB-BESIDE-N23 built
beside band-23 lanes that the old family files mark `beside` (maintainer ruling R1:
the old stages are never edited). The generators are in
`src/olympiad_data/generators/beside_siblings/number_theory_23.py`; the oracle
recomputes are in `src/olympiad_data/certification/oracles/beside_families_n23.py`.
Every record in §5 is a `source: sampler` record of a real draw of the new
stage, rendered by `make_record.py`.

## 1. Substages covered

| id | name | generator | beside of | requirement | lanes |
|---|---|---|---|---|---|
| 23.13 | CRT Systems with Drawn Congruences | `crt_graph_drawn_23_13` | 23.3 | [theorem-families.md](theorem-families.md) §8 B-16, B-17, B-18 | `compatible_graph`, `incompatible_graph`, `duplicate_node`, `shared_gcd_chain` |
| 23.14 | Two-Step Number Theory Compositions | `two_step_compositions_23_14` | 23.12 | [recognition-descent-assembly.md](recognition-descent-assembly.md) §8 B-R4, B-R5, B-R6, B-R7; [DIVERSITY-1](../DIVERSITY-1.md) H3 | `crt_then_euler`, `lte_then_order`, `pell_then_residue`, `square_multiplier` |
| 23.15 | Non-Coprime Linear Congruence Solution Sets | `noncoprime_linear_congruence_23_15` | 23.2 | [theorem-families.md](theorem-families.md) §8 B-15 | `noncoprime_linear_congruence` |

How the lanes differ. 23.13's four lanes differ only in the shape of the drawn
system (two moduli pairs share a factor; every pair shares one; a repeated
congruence; one edge made incompatible); they share one question bank, so they
are one template group, and the verdict is computed from the numbers. 23.14's
four lanes each compose two steps (H3: band 23 adds a composition, not the
band-16 step again) and each has its own question bank. 23.15 is one lane with
both outcomes.

```coverage
module: beside_siblings/number_theory_23.py
stage | lane | tool | status | note
23.13 | compatible_graph | lean | record |
23.13 | incompatible_graph | lean | record | answers `no solution` on every draw; its template group (all four lanes) answers otherwise, so the label is computed (STYLE.md §5.3)
23.13 | duplicate_node | lean | record |
23.13 | shared_gcd_chain | lean | record |
23.13 | compatible_graph | python | record | dual lane (v2.4 K2, W2-B3), op `crt_merge3`. W-LIBFIRST (2026-11-07): library calls only, `sympy.ntheory.modular.crt` where the moduli are pairwise coprime (its contract) and `sympy.ntheory.modular.solve_congruence` for any moduli (least residue and lcm, or None); the old `c[0] % M` repair of crt and the search over 0..lcm − 1 are gone (16.9's crt row measures the quirk)
23.13 | incompatible_graph | python | record | same block; the label is computed, not copied (STYLE.md §5.3)
23.13 | duplicate_node | python | record | same block
23.13 | shared_gcd_chain | python | record | same block
23.14 | crt_then_euler | lean | record |
23.14 | lte_then_order | lean | record |
23.14 | crt_then_euler | python | record | dual lane (v2.4 K2, W2-B3): `crt` then `pow(r[0] % l, e, mod)`; the `% l` reduction is the same non-coprime-modulus fix as 16.9/23.13 (§8 above)
23.14 | pell_then_residue | lean | record |
23.14 | square_multiplier | lean | record |
23.14 | lte_then_order | python | record | dual lane (W-B3 pass 3, 2026-10-08; the API map's 23.14 host for `sympy.n_order`): `power_order_mod_two_power`, the order of b mod 2^t by `sympy.n_order(b, 2 ** t)` or the least e by search; 100 draws, 8 answers, modal 2 at 34%
23.14 | pell_then_residue | python | record | dual lane (W-B3 pass 3): `pell_residues`, the fundamental solution from the convergents of √D (`continued_fraction_periodic`, `_convergents`) or by a search over y or x, then `(x % m, y % m)`; 97 draws, 90 instances, 49 answers
23.14 | square_multiplier | python | none | W-B3 pass 3 (2026-10-08): the faithful Python answer is `sympy.solve(sympy.Eq(x**2, n*y**2), x)` over positive integer x, y (the question's domain): it prints `[12*y]` or `[]` and agrees with the DSL on 94 of 94 draws (56 values of n). The op compiler declares the question's letters with no assumptions (`ops/compile.py` assemble), and then `solve` prints `[-sqrt(61)*y, sqrt(61)*y]` and `[-12*y, 12*y]`; `sympy.integer_nthroot(n, 2)` alone prints the multiplier, not the pairs the question asks for. No Python record until the compiler can declare a question's domain (proposed to the orchestrator)
23.15 | noncoprime_linear_congruence | lean | record |
```

## 2. Tool

Lean for every lane (STYLE.md §6.1: bands 9-30 are Lean). Each lane states the
question's property: a congruence system's solution class (T-CRT, STYLE.md
§5.6), a least element (`IsLeast`), a solution set (`= S`), or a finite
filter (T-LIN). No lane uses an arithmetic shadow.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds …`
(SmolLM2 token counts as printed).

**23.13**, `sample_stage.py 23.13 --seeds 1 2 --payload` (cert_payload lines omitted):

```text
===== seed 1  tokens 254  answer 'no solution'
Find all x with $x\equiv 7\pmod{20}$, $x\equiv 1\pmod{6}$, $x\equiv 5\pmod{10}$, as one residue class, or show there is none.
<|S|>
<|0|> given: x≡7 (mod 20), x≡1 (mod 6), x≡5 (mod 10)
<|1|> goal: x \bmod M ∨ no solution
<|2|> route: crt_graph
<|3|> eval: e12: \gcd(20,6)=2, |1−7|=6, 2∣6 ✓
<|4|> eval: e13: \gcd(20,10)=10, |5−7|=2, 10∤2 ✗
<|5|> eval: e23: \gcd(6,10)=2, |5−1|=4, 2∣4 ✓
<|6|> check: e13 ✗ → no solution ✓
<|7|> answer: no solution
<|/S|>
<|A|>
no solution
<|/A|>
```

```text
===== seed 2  tokens 407  answer '59 mod 60'
Find all x with $x\equiv 3\pmod{4}$, $x\equiv 11\pmod{12}$, $x\equiv 14\pmod{15}$, as one residue class, or show there is none.
<|S|>
<|0|> given: x≡3 (mod 4), x≡11 (mod 12), x≡14 (mod 15)
<|1|> goal: x \bmod M ∨ no solution
<|2|> route: crt_graph
<|3|> eval: e12: \gcd(4,12)=4, |11−3|=8, 4∣8 ✓
<|4|> eval: e13: \gcd(4,15)=1, |14−3|=11, 1∣11 ✓
<|5|> eval: e23: \gcd(12,15)=3, |14−11|=3, 3∣3 ✓
<|6|> eval: 3+4k \bmod 12: 3→3, 7→7, 11→11 ⇒ x≡11 (mod 12)
<|7|> eval: 11+12k \bmod 15: 11→11, 23→8, 35→5, 47→2, 59→14 ⇒ x≡59 (mod 60)
<|8|> check: 59 \bmod 4=3, 59 \bmod 12=11, 59 \bmod 15=14 ✓
<|9|> answer: 59 mod 60
<|/S|>
<|A|>
59 mod 60
<|/A|>
```

**23.14**, `sample_stage.py 23.14 --seeds 1 2 5 9 11 24 --payload` (cert_payload lines omitted):

```text
===== seed 1  tokens 273  answer '2'
Determine the least positive exponent e for which 2^3 divides 75^e − 1.
<|S|>
<|0|> given: b=75, 2^3 ∣ b^e−1, e≥1 least
<|1|> goal: least e
<|2|> route: lte_then_order
<|3|> eval: 75−1=74=2^1·37 → v₂(75−1)=1
<|4|> eval: 75+1=76=2^2·19 → v₂(75+1)=2
<|5|> case: e odd: v₂(75^e−1)=v₂(75−1)=1<3 ✗
<|6|> eval: e even → v₂(75^e−1)=1+2+v₂(e)−1 ≥ 3 ⇔ v₂(e) ≥ 3−1−2+1=1
<|7|> eval: v₂(e) ≥ max(1,1)=1 → e=2^1=2
<|8|> check: v₂(75^2−1)=1+2+1−1=3≥3 ✓
<|9|> answer: 2
<|/S|>
<|A|>
2
<|/A|>
```

```text
===== seed 2  tokens 324  answer '20'
Let x be the least natural number with $x\equiv 6\pmod{7}$ and $x\equiv 2\pmod{3}$. Compute x^171 mod 21.
<|S|>
<|0|> given: x≡6 (mod 7), x≡2 (mod 3), x least; x^171 \bmod 21
<|1|> goal: x^171 \bmod 21
<|2|> route: crt_then_euler
<|3|> eval: 6+7k \bmod 3: 6→0, 13→1, 20→2 ⇒ x=20
<|4|> eval: \gcd(20,21)=1
<|5|> eval: φ(21)=(7−1)·(3−1)=12
<|6|> eval: 171=14·12+3 → x^171≡20^3 (mod 21)
<|7|> eval: 20^2≡20²=400≡1
<|8|> eval: 20^3≡20·1=20≡20
<|9|> check: 20 \bmod 7=6, 20 \bmod 3=2; 20^3≡20 (mod 21) ✓
<|0|> answer: 20
<|/S|>
<|A|>
20
<|/A|>
```

```text
===== seed 5  tokens 242  answer '(9, 6)'
The smallest positive solution of x^2 − 34y^2 = 1 is (x, y). Compute (x mod 13, y mod 13).
<|S|>
<|0|> given: x²−34y²=1, x,y>0 least; (x \bmod 13, y \bmod 13)
<|1|> goal: (x \bmod 13, y \bmod 13)
<|2|> route: pell_then_residue
<|3|> eval: y<6: 34y²+1 ∉ □
<|4|> eval: y=6: 34·6²+1=1225=35² → (x,y)=(35,6)
<|5|> eval: 35=2·13+9, 6=0·13+6
<|6|> check: 35²−34·6²=1225−1224=1 ✓
<|7|> answer: (9, 6)
<|/S|>
<|A|>
(9, 6)
<|/A|>
```

```text
===== seed 9  tokens 191  answer 'no solution'
Determine every pair of positive integers (x, y) such that x^2 = 61y^2.
<|S|>
<|0|> given: x²=61y², x,y∈ℤ⁺
<|1|> goal: all (x,y)
<|2|> route: residue_then_descent
<|3|> eval: 61 prime, 61∣x² → 61∣x → x=61z
<|4|> eval: 61²z²=61y² → y²=61z² → 61∣y
<|5|> eval: (x,y) → (z,y/61): y/61<y, same equation
<|6|> check: least y>0 descends to smaller y>0 ✗ → no solution ✓
<|7|> answer: no solution
<|/S|>
<|A|>
no solution
<|/A|>
```

```text
===== seed 11  tokens 165  answer 'no solution'
Determine every pair of positive integers (x, y) such that x^2 = 136y^2.
<|S|>
<|0|> given: x²=136y², x,y∈ℤ⁺
<|1|> goal: all (x,y)
<|2|> route: residue_then_descent
<|3|> eval: 136=2^3·17
<|4|> eval: v₂(136)=3 odd
<|5|> eval: v₂(x²)=2v₂(x) even; v₂(136y²)=3+2v₂(y) odd
<|6|> check: even≠odd ✗ → no solution ✓
<|7|> answer: no solution
<|/S|>
<|A|>
no solution
<|/A|>
```

```text
===== seed 24  tokens 144  answer 'x = 5y'
Determine every pair of positive integers (x, y) such that x^2 = 25y^2.
<|S|>
<|0|> given: x²=25y², x,y∈ℤ⁺
<|1|> goal: all (x,y)
<|2|> route: residue_then_descent
<|3|> eval: 25=5² → x²=(5y)²
<|4|> eval: x,5y>0 → x=5y
<|5|> check: (5y)²=25y² ✓ ∀ y≥1
<|6|> answer: x = 5y
<|/S|>
<|A|>
x = 5y
<|/A|>
```

**23.15**, `sample_stage.py 23.15 --seeds 1 2 --payload` (cert_payload lines omitted):

```text
===== seed 1  tokens 122  answer 'no solution'
Determine every solution x (mod 12) of the congruence 6x ≡ 2 (mod 12).
<|S|>
<|0|> given: 6x≡2 (mod 12)
<|1|> goal: all x \bmod 12
<|2|> route: gcd_normalize
<|3|> eval: \gcd(6,12)=6
<|4|> check: 2 \bmod 6=2≠0 → 6∤2 → no solution ✓
<|5|> answer: no solution
<|/S|>
<|A|>
no solution
<|/A|>
```

```text
===== seed 2  tokens 237  answer '{6, 14, 22}'
List all x mod 24 such that 24 divides 21x − 6, or say no solution.
<|S|>
<|0|> given: 21x≡6 (mod 24)
<|1|> goal: all x \bmod 24
<|2|> route: gcd_normalize
<|3|> eval: \gcd(21,24)=3
<|4|> eval: 3∣6 → 7x≡2 (mod 8)
<|5|> eval: 7·7=49=6·8+1 → 7⁻¹≡7 (mod 8)
<|6|> eval: x≡2·7=14≡6 (mod 8)
<|7|> eval: x∈{6+8k, k<3}={6, 14, 22}
<|8|> check: 21·6=126=5·24+6 ✓
<|9|> answer: {6, 14, 22}
<|/S|>
<|A|>
{6, 14, 22}
<|/A|>
```

## 4. Instance and IR

| stage, lane | drawn data (cert_payload) | IR | answer_type / comparator |
|---|---|---|---|
| 23.13 | `system` = three `(a, m)`, `a < m`, moduli from {4, 6, 8, 9, 10, 12, 14, 15, 18, 20, 21} | `M := lcm(m₁, m₂, m₃)`; `R := the x < M with x % mᵢ = aᵢ` or none | `record` `R mod M` (`read: $0 mod $1 => ($0, $1)`), or label `no solution` |
| 23.14 `crt_then_euler` | `a1, m1, a2, m2` with `{m1, m2}` one of {3, 5}, {3, 7}, {3, 11}, {5, 7}, {5, 11}, `e` in φ+2 to 300, `M = m1·m2` | `x := least x with x % m1 = a1 ∧ x % m2 = a2`; `ans := x^e % M` | `int` |
| 23.14 `lte_then_order` | odd `b` in 3-99, `t` in 2-9 | `ans := least e ≥ 1 with 2^t ∣ b^e − 1` | `int` |
| 23.14 `pell_then_residue` | non-square `D ≤ 60` with fundamental `y ≤ 12`, `m` in 3-13 | `(x₁, y₁) := least positive solution of x² − Dy² = 1`; `ans := (x₁ % m, y₁ % m)` | `tuple` |
| 23.14 `square_multiplier` | `n`: a square k² (k 2-14), a prime below 200, or a non-square composite 6-199 | `S := {(x, y) ∈ ℕ⁺² : x² = ny²}`; `S = {(ky, y)}` or `∅` | `record` `x = ky` (`read: x = $0y => $0`), or label `no solution` |
| 23.15 | `a, b, m` with `2 ≤ gcd(a, m) ≤ 6`, `m/gcd ≥ 2`, `1 ≤ b < m` | `S := {x < m : a·x ≡ b (mod m)}` | `set`, `no solution` for `∅` (`read: no solution => set()`) |

The generators emit this IR on `Problem.cert_payload` (keys above plus
`instance` and `branch`); the oracle family recomputes the answer by brute
force over residues or exponents, not by the generator's constructive method.

## 5. Tool records

### 5.1 23.13: three-congruence systems (T-CRT)

The one statement form of STYLE.md §5.6 (T-CRT with the guard `R < M`),
extended to three congruences as in the 23.3 beside exemplars of
[theorem-families.md](theorem-families.md) §5.1. The four lanes share every
question template, so they share one `value verdict` block (STYLE.md §5.3).
The uniqueness proof is the 23.3 exemplar's.

```lane
stage: 23.13
lane: compatible_graph incompatible_graph duplicate_node shared_gcd_chain
tool: lean
kind: value verdict
type: record
read: $0 mod $1 => ($0, $1)
hole-type: ℕ ; ℕ
type: no solution => label
op: crt_system(n1, n2, n3, n4, n5, n6)
```

```lane
stage: 23.13
lane: compatible_graph incompatible_graph duplicate_node shared_gcd_chain
tool: python
type: record
type: no solution => label
read: $0 mod $1 => ($0, $1)
op: crt_merge3(n1, n2, n3, n4, n5, n6)
```

```record
stage: 23.13
lane: incompatible_graph
seed: 1
source: sampler
tool: python
kind: value
tokens: 130
---
Find all x with $x\equiv 7\pmod{20}$, $x\equiv 1\pmod{6}$, $x\equiv 5\pmod{10}$, as one residue class, or show there is none.
Use Python.
<|tool|>python
import sympy
c = sympy.ntheory.modular.solve_congruence((7, 20), (1, 6), (5, 10))
print(c if c is not None else 'no solution')
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 23.13
lane: compatible_graph
seed: 2
source: sampler
tool: python
kind: value
tokens: 138
---
Find all x with $x\equiv 3\pmod{4}$, $x\equiv 11\pmod{12}$, $x\equiv 14\pmod{15}$, as one residue class, or show there is none.
Use Python.
<|tool|>python
import sympy
c = sympy.ntheory.modular.solve_congruence((3, 4), (11, 12), (14, 15))
print(c if c is not None else 'no solution')
<|/tool|>
<|A|>59 mod 60<|/A|><|endoftext|>
```

```record
stage: 23.13
lane: incompatible_graph
seed: 3
source: sampler
tool: lean
kind: verdict
tokens: 129
---
Solve the system x ≡ 9 (mod 20), x ≡ 9 (mod 18), x ≡ 4 (mod 8). Give the combined class x mod M, or no solution.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ∀ x : ℕ, x % 20 = 9 ∧ x % 18 = 9 ∧ x % 8 = 4 ↔ False := by
  intro x
  exact iff_false_intro (by omega)
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 23.13
lane: duplicate_node
seed: 5
source: sampler
tool: lean
kind: value
tokens: 146
---
Do the congruences x ≡ 1 (mod 18), x ≡ 1 (mod 12), x ≡ 1 (mod 12) have a common solution? Give it as one residue class, or answer no solution.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 18 = 1 ∧ x % 12 = 1 ∧ x % 12 = 1 ↔ x % 36 = 1) ∧ 1 < 36 := by
  constructor <;> omega
<|/tool|>
<|A|>1 mod 36<|/A|><|endoftext|>
```

```record
stage: 23.13
lane: duplicate_node
seed: 7
source: sampler
tool: python
kind: value
tokens: 123
---
Solve the system x ≡ 1 (mod 8), x ≡ 13 (mod 14), x ≡ 1 (mod 8). Give the combined class x mod M, or no solution.
Use Python.
<|tool|>python
import sympy
c = sympy.ntheory.modular.solve_congruence((1, 8), (13, 14), (1, 8))
print(c if c is not None else 'no solution')
<|/tool|>
<|A|>41 mod 56<|/A|><|endoftext|>
```

```record
stage: 23.13
lane: compatible_graph
seed: 6
source: sampler
tool: lean
kind: value
tokens: 147
---
Combine $x\equiv 0\pmod{15}$, $x\equiv 0\pmod{10}$, $x\equiv 0\pmod{4}$ into a single congruence, or answer no solution.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 15 = 0 ∧ x % 10 = 0 ∧ x % 4 = 0 ↔ x % 60 = 0) ∧ 0 < 60 := by
  constructor <;> omega
<|/tool|>
<|A|>0 mod 60<|/A|><|endoftext|>
```

```record
stage: 23.13
lane: incompatible_graph
seed: 8
source: sampler
tool: python
kind: value
tokens: 135
---
Do the congruences $x\equiv 1\pmod{12}$, $x\equiv 7\pmod{14}$, $x\equiv 2\pmod{8}$ have a common solution? Give it as one residue class, or answer no solution.
Use Python.
<|tool|>python
import sympy
c = sympy.ntheory.modular.solve_congruence((1, 12), (7, 14), (2, 8))
print(c if c is not None else 'no solution')
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 23.13
lane: shared_gcd_chain
seed: 9
source: sampler
tool: python
kind: value
tokens: 136
---
Solve the system $x\equiv 8\pmod{20}$, $x\equiv 8\pmod{12}$, $x\equiv 8\pmod{10}$. Give the combined class x mod M, or no solution.
Use Python.
<|tool|>python
import sympy
c = sympy.ntheory.modular.solve_congruence((8, 20), (8, 12), (8, 10))
print(c if c is not None else 'no solution')
<|/tool|>
<|A|>8 mod 60<|/A|><|endoftext|>
```

```record
stage: 23.13
lane: shared_gcd_chain
seed: 12
source: sampler
tool: lean
kind: value
tokens: 159
---
Check every pair of $x\equiv 6\pmod{10}$, $x\equiv 0\pmod{18}$, $x\equiv 0\pmod{12}$ for compatibility, then give the combined residue class or no solution.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 10 = 6 ∧ x % 18 = 0 ∧ x % 12 = 0 ↔ x % 180 = 36) ∧ 36 < 180 := by
  constructor <;> omega
<|/tool|>
<|A|>36 mod 180<|/A|><|endoftext|>
```

```record
stage: 23.13
lane: compatible_graph
seed: 14
source: sampler
tool: lean
kind: value
tokens: 148
---
Check every pair of x ≡ 9 (mod 20), x ≡ 15 (mod 18), x ≡ 6 (mod 9) for compatibility, then give the combined residue class or no solution.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 20 = 9 ∧ x % 18 = 15 ∧ x % 9 = 6 ↔ x % 180 = 69) ∧ 69 < 180 := by
  constructor <;> omega
<|/tool|>
<|A|>69 mod 180<|/A|><|endoftext|>
```

```record
stage: 23.13
lane: incompatible_graph
seed: 21
source: sampler
tool: python
kind: value
tokens: 122
---
Combine x ≡ 10 (mod 14), x ≡ 14 (mod 21), x ≡ 2 (mod 10) into a single congruence, or answer no solution.
Use Python.
<|tool|>python
import sympy
c = sympy.ntheory.modular.solve_congruence((10, 14), (14, 21), (2, 10))
print(c if c is not None else 'no solution')
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 23.13
lane: incompatible_graph
seed: 26
source: sampler
tool: python
kind: value
tokens: 120
---
Find all x with x ≡ 13 (mod 21), x ≡ 6 (mod 9), x ≡ 6 (mod 14), as one residue class, or show there is none.
Use Python.
<|tool|>python
import sympy
c = sympy.ntheory.modular.solve_congruence((13, 21), (6, 9), (6, 14))
print(c if c is not None else 'no solution')
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 23.13
lane: incompatible_graph
seed: 101
source: sampler
tool: lean
kind: verdict
tokens: 151
---
Do the congruences $x\equiv 12\pmod{18}$, $x\equiv 0\pmod{12}$, $x\equiv 10\pmod{15}$ have a common solution? Give it as one residue class, or answer no solution.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ∀ x : ℕ, x % 18 = 12 ∧ x % 12 = 0 ∧ x % 15 = 10 ↔ False := by
  intro x
  exact iff_false_intro (by omega)
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 23.13
lane: compatible_graph
seed: 224
source: sampler
tool: python
kind: value
tokens: 147
---
Do the congruences $x\equiv 13\pmod{14}$, $x\equiv 13\pmod{21}$, $x\equiv 1\pmod{10}$ have a common solution? Give it as one residue class, or answer no solution.
Use Python.
<|tool|>python
import sympy
c = sympy.ntheory.modular.solve_congruence((13, 14), (13, 21), (1, 10))
print(c if c is not None else 'no solution')
<|/tool|>
<|A|>181 mod 210<|/A|><|endoftext|>
```

```record
stage: 23.13
lane: shared_gcd_chain
seed: 271
source: sampler
tool: lean
kind: value
tokens: 167
---
Find all x with $x\equiv 13\pmod{18}$, $x\equiv 19\pmod{21}$, $x\equiv 13\pmod{15}$, as one residue class, or show there is none.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 18 = 13 ∧ x % 21 = 19 ∧ x % 15 = 13 ↔ x % 630 = 103) ∧ 103 < 630 := by
  constructor <;> omega
<|/tool|>
<|A|>103 mod 630<|/A|><|endoftext|>
```

```record
stage: 23.13
lane: duplicate_node
seed: 389
source: sampler
tool: lean
kind: value
tokens: 167
---
Find all x with $x\equiv 19\pmod{20}$, $x\equiv 13\pmod{14}$, $x\equiv 19\pmod{20}$, as one residue class, or show there is none.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 20 = 19 ∧ x % 14 = 13 ∧ x % 20 = 19 ↔ x % 140 = 139) ∧ 139 < 140 := by
  constructor <;> omega
<|/tool|>
<|A|>139 mod 140<|/A|><|endoftext|>
```

### 5.2 23.14 `crt_then_euler`

The statement is the question's claim: the least x of the pair exists and its
power has residue `?1`. The least x sits under `∃`, so the merged residue is a
computed value of the proof, not a number of the statement (recognition §8
B-R7: the old lane printed a fixed pair whose merge the answer never used).

```lane
stage: 23.14
lane: crt_then_euler
tool: lean
kind: value
type: int
hole-type: ℕ
op: least_crt_power(n1, n2, n3, n4, n5, n6)
```

```lane
stage: 23.14
lane: crt_then_euler
tool: python
type: int
op: crt_then_power(n1, n2, n3, n4, n5, n6)
```

```record
stage: 23.14
lane: crt_then_euler
seed: 2
source: sampler
tool: lean
kind: value
tokens: 183
---
Let x be the least natural number with $x\equiv 6\pmod{7}$ and $x\equiv 2\pmod{3}$. Compute x^171 mod 21.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ∃ x : ℕ, IsLeast {x : ℕ | x % 7 = 6 ∧ x % 3 = 2} x ∧ x ^ 171 % 21 = 20 := by
  exact ⟨20, ⟨by decide +kernel, fun (n : ℕ) h1 => by simp only [Set.mem_setOf_eq] at h1; omega⟩, by decide +kernel⟩
<|/tool|>
<|A|>20<|/A|><|endoftext|>
```

```record
stage: 23.14
lane: crt_then_euler
seed: 6
source: sampler
tool: python
kind: value
tokens: 94
---
For the least natural x with x ≡ 2 (mod 7) and x ≡ 2 (mod 5), find x^37 mod 35.
Use Python.
<|tool|>python
import itertools
print(pow(next(x for x in itertools.count() if x % 7 == 2 and x % 5 == 2), 37, 35))
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 23.14
lane: crt_then_euler
seed: 10
source: sampler
tool: python
kind: value
tokens: 109
---
Take the smallest natural x with x ≡ 4 (mod 7), x ≡ 3 (mod 5). What is x^33 modulo 35?
Use Python.
<|tool|>python
import math
import sympy
print(pow(sympy.ntheory.modular.crt([7, 5], [4, 3])[0] % math.lcm(7, 5), 33, 35))
<|/tool|>
<|A|>8<|/A|><|endoftext|>
```

```record
stage: 23.14
lane: crt_then_euler
seed: 19
source: sampler
tool: python
kind: value
tokens: 119
---
Take the smallest natural x with $x\equiv 2\pmod{7}$, $x\equiv 1\pmod{3}$. What is x^284 modulo 21?
Use Python.
<|tool|>python
import math
import sympy
print(pow(sympy.ntheory.modular.crt([7, 3], [2, 1])[0] % math.lcm(7, 3), 284, 21))
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 23.14
lane: crt_then_euler
seed: 31
source: sampler
tool: lean
kind: value
tokens: 174
---
Let x be the least natural number with x ≡ 6 (mod 7) and x ≡ 2 (mod 3). Compute x^85 mod 21.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ∃ x : ℕ, IsLeast {x : ℕ | x % 7 = 6 ∧ x % 3 = 2} x ∧ x ^ 85 % 21 = 20 := by
  exact ⟨20, ⟨by decide +kernel, fun (n : ℕ) h1 => by simp only [Set.mem_setOf_eq] at h1; omega⟩, by decide +kernel⟩
<|/tool|>
<|A|>20<|/A|><|endoftext|>
```

```record
stage: 23.14
lane: crt_then_euler
seed: 55
source: sampler
tool: lean
kind: value
tokens: 181
---
For the least natural x with $x\equiv 4\pmod{5}$ and $x\equiv 3\pmod{7}$, find x^224 mod 35.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ∃ x : ℕ, IsLeast {x : ℕ | x % 5 = 4 ∧ x % 7 = 3} x ∧ x ^ 224 % 35 = 16 := by
  exact ⟨24, ⟨by decide +kernel, fun (n : ℕ) h1 => by simp only [Set.mem_setOf_eq] at h1; omega⟩, by decide +kernel⟩
<|/tool|>
<|A|>16<|/A|><|endoftext|>
```

```record
stage: 23.14
lane: crt_then_euler
seed: 70
source: sampler
tool: lean
kind: value
tokens: 181
---
The least natural number x satisfies x ≡ 7 (mod 11) and x ≡ 2 (mod 3). Find the remainder of x^252 on division by 33.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ∃ x : ℕ, IsLeast {x : ℕ | x % 11 = 7 ∧ x % 3 = 2} x ∧ x ^ 252 % 33 = 16 := by
  exact ⟨29, ⟨by decide +kernel, fun (n : ℕ) h1 => by simp only [Set.mem_setOf_eq] at h1; omega⟩, by decide +kernel⟩
<|/tool|>
<|A|>16<|/A|><|endoftext|>
```

```record
stage: 23.14
lane: crt_then_euler
seed: 104
source: sampler
tool: python
kind: value
tokens: 108
---
The least natural number x satisfies $x\equiv 6\pmod{7}$ and $x\equiv 2\pmod{3}$. Find the remainder of x^130 on division by 21.
Use Python.
<|tool|>python
import itertools
print(pow(next(x for x in itertools.count() if x % 7 == 6 and x % 3 == 2), 130, 21))
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 23.14
lane: crt_then_euler
seed: 121
source: sampler
tool: lean
kind: value
tokens: 186
---
The least natural number x satisfies $x\equiv 2\pmod{3}$ and $x\equiv 6\pmod{7}$. Find the remainder of x^217 on division by 21.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ∃ x : ℕ, IsLeast {x : ℕ | x % 3 = 2 ∧ x % 7 = 6} x ∧ x ^ 217 % 21 = 20 := by
  exact ⟨20, ⟨by decide +kernel, fun (n : ℕ) h1 => by simp only [Set.mem_setOf_eq] at h1; omega⟩, by decide +kernel⟩
<|/tool|>
<|A|>20<|/A|><|endoftext|>
```

### 5.3 23.14 `lte_then_order`

The least positive e with `2^t ∣ b^e − 1`: STYLE.md §5.6 "the least n with a
property", `IsLeast {e : ℕ | …} n`, with the question's variable `e`. The
record proves membership and `¬ P k` for every `0 < k < n` by one bounded
`decide +kernel`.

```lane
stage: 23.14
lane: lte_then_order
tool: lean
kind: value
type: int
hole-type: ℕ
op: search('For b', q) => power_order_mod_two_power(n4, n5, n1)
op: search('is the', q) => power_order_mod_two_power(n4, n5, n2)
op: power_order_mod_two_power(n1, n2, n3)
```

```record
stage: 23.14
lane: lte_then_order
seed: 4
source: sampler
tool: lean
kind: value
tokens: 177
---
For b = 41, find the least e ≥ 1 with b^e − 1 divisible by 2^3.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : IsLeast {e : ℕ | 0 < e ∧ 2 ^ 3 ∣ 41 ^ e - 1} 1 := by
  refine ⟨by decide +kernel, fun (e : ℕ) h1 => ?_⟩
  have h2 : ∀ e < 1, 0 < e → ¬ 2 ^ 3 ∣ 41 ^ e - 1 := by decide +kernel
  exact not_lt.1 fun h3 => h2 e h3 h1.1 h1.2
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 23.14
lane: lte_then_order
seed: 8
source: sampler
tool: lean
kind: value
tokens: 178
---
What is the smallest e ≥ 1 such that 49^e ≡ 1 (mod 2^8)?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : IsLeast {e : ℕ | 0 < e ∧ 2 ^ 8 ∣ 49 ^ e - 1} 16 := by
  refine ⟨by decide +kernel, fun (e : ℕ) h1 => ?_⟩
  have h2 : ∀ e < 16, 0 < e → ¬ 2 ^ 8 ∣ 49 ^ e - 1 := by decide +kernel
  exact not_lt.1 fun h3 => h2 e h3 h1.1 h1.2
<|/tool|>
<|A|>16<|/A|><|endoftext|>
```

W-B3 pass 3 (2026-10-08) makes the lane dual. The Python op
`power_order_mod_two_power(p, k, b)` (ops/numtheory.py, the name of the Lean
op) prints the least e ≥ 1 with p^k | b^e − 1: `sympy.n_order(b, p ** k)`
(the order, so the `1` of `≥ 1` is consumed), or the least e of
`itertools.count(1)` with `(b ** e - 1) % p ** k == 0` or with `pow(b, e,
p ** k) == 1`. It never applies the lifting-the-exponent lemma the stage is
named for: the question asks for the least e, and the program checks that
definition (STYLE §4.3). The reference oracle takes the least divisor of the
Carmichael exponent λ(p^k) that works.

```lane
stage: 23.14
lane: lte_then_order
tool: python
type: int
op: search('For b', q) => power_order_mod_two_power(n4, n5, n1)
op: search('is the', q) => power_order_mod_two_power(n4, n5, n2)
op: power_order_mod_two_power(n1, n2, n3)
```

```record
stage: 23.14
lane: lte_then_order
seed: 1
source: sampler
tool: python
kind: value
tokens: 59
---
Determine the least positive exponent e for which 2^3 divides 75^e − 1.
Use Python.
<|tool|>python
import sympy
print(sympy.n_order(75, 2 ** 3))
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 23.14
lane: lte_then_order
seed: 20
source: sampler
tool: python
kind: value
tokens: 74
---
Determine the least positive exponent e for which 2^3 divides 35^e − 1.
Use Python.
<|tool|>python
import itertools
print(next(e for e in itertools.count(1) if (35 ** e - 1) % 2 ** 3 == 0))
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 23.14
lane: lte_then_order
seed: 39
source: sampler
tool: python
kind: value
tokens: 73
---
Find the least positive integer e with 2^8 ∣ 35^e − 1.
Use Python.
<|tool|>python
import itertools
print(next(e for e in itertools.count(1) if pow(35, e, 2 ** 8) == 1))
<|/tool|>
<|A|>64<|/A|><|endoftext|>
```

```record
stage: 23.14
lane: lte_then_order
seed: 147
source: sampler
tool: python
kind: value
tokens: 82
---
For b = 53, find the least e ≥ 1 with b^e − 1 divisible by 2^9.
Use Python.
<|tool|>python
import itertools
print(next(e for e in itertools.count(1) if (53 ** e - 1) % 2 ** 9 == 0))
<|/tool|>
<|A|>128<|/A|><|endoftext|>
```

### 5.4 23.14 `pell_then_residue`

The fundamental solution is T-PF of [diophantine.md](diophantine.md) §5.1
(`IsLeast` over `ℕ × ℕ`), under `∃` because the question asks only for its
residues; the residue pair is the hole.

```lane
stage: 23.14
lane: pell_then_residue
tool: lean
kind: value
type: tuple
hole-type: ℕ × ℕ
op: pell_residues(n2, n6)
```

```record
stage: 23.14
lane: pell_then_residue
seed: 7
source: sampler
tool: lean
kind: value
tokens: 297
---
The smallest positive solution of x^2 − 14y^2 = 1 is (x, y). Compute (x mod 9, y mod 9).
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ∃ x y : ℕ, IsLeast {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = 14 * y ^ 2 + 1} (x, y) ∧ (x % 9, y % 9) = (6, 4) := by
  refine ⟨15, 4, ⟨by norm_num, ?_⟩, by decide +kernel⟩
  rintro ⟨x, y⟩ ⟨h1, h2⟩
  have h3 : ∀ k < 4, 0 < k → ¬ IsSquare (14 * k ^ 2 + 1) := by decide +kernel
  have h4 : 4 ≤ y := not_lt.1 fun h5 => h3 y h5 h1 ⟨x, h2.symm.trans (sq x)⟩
  exact ⟨by nlinarith, h4⟩
<|/tool|>
<|A|>(6, 4)<|/A|><|endoftext|>
```

```record
stage: 23.14
lane: pell_then_residue
seed: 73
source: sampler
tool: lean
kind: value
tokens: 312
---
Find the fundamental solution (x, y) of x^2 − 11y^2 = 1 with x, y > 0 least, and report (x mod 11, y mod 11).
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ∃ x y : ℕ, IsLeast {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = 11 * y ^ 2 + 1} (x, y) ∧ (x % 11, y % 11) = (10, 3) := by
  refine ⟨10, 3, ⟨by norm_num, ?_⟩, by decide +kernel⟩
  rintro ⟨x, y⟩ ⟨h1, h2⟩
  have h3 : ∀ k < 3, 0 < k → ¬ IsSquare (11 * k ^ 2 + 1) := by decide +kernel
  have h4 : 3 ≤ y := not_lt.1 fun h5 => h3 y h5 h1 ⟨x, h2.symm.trans (sq x)⟩
  exact ⟨by nlinarith, h4⟩
<|/tool|>
<|A|>(10, 3)<|/A|><|endoftext|>
```

W-B3 pass 3 (2026-10-08) makes the lane dual. The Python op `pell_residues(D,
m)` binds the fundamental solution once, `x, y = next(...)`, and prints `(x %
m, y % m)`. Its three shapes find `(x, y)`: the first convergent `c` of the
periodic continued fraction of √D with `sympy.numer(c) ** 2 - D *
sympy.denom(c) ** 2 == 1`; the least y with `D y² + 1` a square; or the
least x with a y below it. The `0` of `x, y > 0` is consumed (the searches
start at 1 and 2).

```lane
stage: 23.14
lane: pell_then_residue
tool: python
type: tuple
op: pell_residues(n2, n6)
```

```record
stage: 23.14
lane: pell_then_residue
seed: 5
source: sampler
tool: python
kind: value
tokens: 147
---
The smallest positive solution of x^2 − 34y^2 = 1 is (x, y). Compute (x mod 13, y mod 13).
Use Python.
<|tool|>python
import itertools
import math
x, y = next((math.isqrt(34 * y ** 2 + 1), y) for y in itertools.count(1) if math.isqrt(34 * y ** 2 + 1) ** 2 == 34 * y ** 2 + 1)
print((x % 13, y % 13))
<|/tool|>
<|A|>(9, 6)<|/A|><|endoftext|>
```

```record
stage: 23.14
lane: pell_then_residue
seed: 16
source: sampler
tool: python
kind: value
tokens: 131
---
Find the fundamental solution (x, y) of x^2 − 48y^2 = 1 with x, y > 0 least, and report (x mod 10, y mod 10).
Use Python.
<|tool|>python
import itertools
x, y = next((x, y) for x in itertools.count(2) for y in range(1, x) if x ** 2 - 48 * y ** 2 == 1)
print((x % 10, y % 10))
<|/tool|>
<|A|>(7, 1)<|/A|><|endoftext|>
```

```record
stage: 23.14
lane: pell_then_residue
seed: 23
source: sampler
tool: python
kind: value
tokens: 116
---
The smallest positive solution of x^2 − 8y^2 = 1 is (x, y). Compute (x mod 3, y mod 3).
Use Python.
<|tool|>python
import itertools
x, y = next((x, y) for x in itertools.count(2) for y in range(1, x) if x ** 2 - 8 * y ** 2 == 1)
print((x % 3, y % 3))
<|/tool|>
<|A|>(0, 1)<|/A|><|endoftext|>
```

```record
stage: 23.14
lane: pell_then_residue
seed: 34
source: sampler
tool: python
kind: value
tokens: 163
---
Let (x, y) be the fundamental (least positive) solution of x^2 − 3y^2 = 1. Give (x mod 6, y mod 6).
Use Python.
<|tool|>python
import sympy
x, y = next((sympy.numer(c), sympy.denom(c)) for c in sympy.continued_fraction_convergents(sympy.continued_fraction_periodic(0, 1, 3)) if sympy.numer(c) ** 2 - 3 * sympy.denom(c) ** 2 == 1)
print((x % 6, y % 6))
<|/tool|>
<|A|>(2, 1)<|/A|><|endoftext|>
```

### 5.5 23.14 `square_multiplier`

Find-all (STYLE.md §5.6): the solution set equals `{(x, y) | 0 < y ∧ x = k·y}`
for a square `n = k²`, and `∅` otherwise. The DSL answers the empty set with
the label `no solution` and the line family with `x = ky`, so the block is
`value verdict`: the value outcome is the line family with hole `k`, the label
is `= ∅`. The label proof is irrationality of `√n` (`irrational_sqrt_natCast_iff`
with `¬ IsSquare n` by `decide +kernel`), one text for primes and for other
non-squares. Exclusivity: at a value record the pair `(k, 1)` is in the set,
so it is not empty; at a label record `(v, 1)` would be in the empty set.

```lane
stage: 23.14
lane: square_multiplier
tool: lean
kind: value verdict
type: record
read: x = $0y => $0
hole-type: ℕ
type: no solution => label
op: square_multiplier_set(n2)
```

```record
stage: 23.14
lane: square_multiplier
seed: 9
source: sampler
tool: lean
kind: verdict
tokens: 250
---
Determine every pair of positive integers (x, y) such that x^2 = 61y^2.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = 61 * y ^ 2} = ∅ := by
  ext ⟨x, y⟩
  constructor
  · rintro ⟨h1, h2⟩
    apply irrational_sqrt_natCast_iff.2 (by decide +kernel : ¬ IsSquare 61) ⟨(x : ℚ) / y, ?_⟩
    have h3 : (x : ℝ) ^ 2 = 61 * (y : ℝ) ^ 2 := by exact_mod_cast h2
    push_cast
    rw [← Real.sqrt_sq (by positivity : (0 : ℝ) ≤ x / y), div_pow, h3]
    field_simp
  · intro h4
    aesop
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 23.14
lane: square_multiplier
seed: 11
source: sampler
tool: lean
kind: verdict
tokens: 254
---
Determine every pair of positive integers (x, y) such that x^2 = 136y^2.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = 136 * y ^ 2} = ∅ := by
  ext ⟨x, y⟩
  constructor
  · rintro ⟨h1, h2⟩
    apply irrational_sqrt_natCast_iff.2 (by decide +kernel : ¬ IsSquare 136) ⟨(x : ℚ) / y, ?_⟩
    have h3 : (x : ℝ) ^ 2 = 136 * (y : ℝ) ^ 2 := by exact_mod_cast h2
    push_cast
    rw [← Real.sqrt_sq (by positivity : (0 : ℝ) ≤ x / y), div_pow, h3]
    field_simp
  · intro h4
    aesop
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 23.14
lane: square_multiplier
seed: 12
source: sampler
tool: lean
kind: verdict
tokens: 258
---
Which positive integers x, y satisfy x^2 = 191y^2? Describe all of them, or answer no solution.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = 191 * y ^ 2} = ∅ := by
  ext ⟨x, y⟩
  constructor
  · rintro ⟨h1, h2⟩
    apply irrational_sqrt_natCast_iff.2 (by decide +kernel : ¬ IsSquare 191) ⟨(x : ℚ) / y, ?_⟩
    have h3 : (x : ℝ) ^ 2 = 191 * (y : ℝ) ^ 2 := by exact_mod_cast h2
    push_cast
    rw [← Real.sqrt_sq (by positivity : (0 : ℝ) ≤ x / y), div_pow, h3]
    field_simp
  · intro h4
    aesop
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 23.14
lane: square_multiplier
seed: 24
source: sampler
tool: lean
kind: value
tokens: 228
---
Determine every pair of positive integers (x, y) such that x^2 = 25y^2.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = 25 * y ^ 2} = {(x, y) : ℕ × ℕ | 0 < y ∧ x = 5 * y} := by
  ext ⟨x, y⟩
  simp only [Set.mem_setOf_eq]
  constructor
  · rintro ⟨h1, h2⟩
    exact ⟨h1, Nat.pow_left_injective (by norm_num : 2 ≠ 0) (h2.trans (by ring))⟩
  · rintro ⟨h1, rfl⟩
    exact ⟨h1, by ring⟩
<|/tool|>
<|A|>x = 5y<|/A|><|endoftext|>
```

```record
stage: 23.14
lane: square_multiplier
seed: 38
source: sampler
tool: lean
kind: verdict
tokens: 245
---
Find all positive integers x, y with x^2 = 32y^2.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = 32 * y ^ 2} = ∅ := by
  ext ⟨x, y⟩
  constructor
  · rintro ⟨h1, h2⟩
    apply irrational_sqrt_natCast_iff.2 (by decide +kernel : ¬ IsSquare 32) ⟨(x : ℚ) / y, ?_⟩
    have h3 : (x : ℝ) ^ 2 = 32 * (y : ℝ) ^ 2 := by exact_mod_cast h2
    push_cast
    rw [← Real.sqrt_sq (by positivity : (0 : ℝ) ≤ x / y), div_pow, h3]
    field_simp
  · intro h4
    aesop
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 23.14
lane: square_multiplier
seed: 44
source: sampler
tool: lean
kind: value
tokens: 223
---
Solve x^2 = 16y^2 in positive integers x, y.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = 16 * y ^ 2} = {(x, y) : ℕ × ℕ | 0 < y ∧ x = 4 * y} := by
  ext ⟨x, y⟩
  simp only [Set.mem_setOf_eq]
  constructor
  · rintro ⟨h1, h2⟩
    exact ⟨h1, Nat.pow_left_injective (by norm_num : 2 ≠ 0) (h2.trans (by ring))⟩
  · rintro ⟨h1, rfl⟩
    exact ⟨h1, by ring⟩
<|/tool|>
<|A|>x = 4y<|/A|><|endoftext|>
```

```record
stage: 23.14
lane: square_multiplier
seed: 256
source: sampler
tool: lean
kind: verdict
tokens: 258
---
Which positive integers x, y satisfy x^2 = 107y^2? Describe all of them, or answer no solution.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = 107 * y ^ 2} = ∅ := by
  ext ⟨x, y⟩
  constructor
  · rintro ⟨h1, h2⟩
    apply irrational_sqrt_natCast_iff.2 (by decide +kernel : ¬ IsSquare 107) ⟨(x : ℚ) / y, ?_⟩
    have h3 : (x : ℝ) ^ 2 = 107 * (y : ℝ) ^ 2 := by exact_mod_cast h2
    push_cast
    rw [← Real.sqrt_sq (by positivity : (0 : ℝ) ≤ x / y), div_pow, h3]
    field_simp
  · intro h4
    aesop
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

### 5.6 23.15: non-coprime linear congruences (T-LIN)

T-LIN of [theorem-families.md](theorem-families.md) §5.2, the find-all form
over the range `[0, m)`: the solution set, or `∅` for `no solution`. One
statement shape for both outcomes.

```lane
stage: 23.15
lane: noncoprime_linear_congruence
tool: lean
kind: value
type: set
read: no solution => set()
hole-type: Finset ℕ
op: search('divides', q) => linear_congruence_set(n3, n4, n1)
op: search('^Solve', q) => linear_congruence_set(n1, n2, n3)
op: linear_congruence_set(n2, n3, n1)
```

```record
stage: 23.15
lane: noncoprime_linear_congruence
seed: 1
source: sampler
tool: lean
kind: value
tokens: 92
---
Determine every solution x (mod 12) of the congruence 6x ≡ 2 (mod 12).
<|tool|>lean
import Mathlib
theorem t : (Finset.range 12).filter (fun x : ℕ => 6 * x % 12 = 2 % 12) = ∅ := by
  decide +kernel
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 23.15
lane: noncoprime_linear_congruence
seed: 2
source: sampler
tool: lean
kind: value
tokens: 110
---
List all x mod 24 such that 24 divides 21x − 6, or say no solution.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 24).filter (fun x : ℕ => 21 * x % 24 = 6 % 24) = {6, 14, 22} := by
  decide +kernel
<|/tool|>
<|A|>{6, 14, 22}<|/A|><|endoftext|>
```

```record
stage: 23.15
lane: noncoprime_linear_congruence
seed: 4
source: sampler
tool: lean
kind: value
tokens: 128
---
Solve $8x\equiv 20\pmod{60}$: list every residue x modulo 60, or answer no solution.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 60).filter (fun x : ℕ => 8 * x % 60 = 20 % 60) = {10, 25, 40, 55} := by
  decide +kernel
<|/tool|>
<|A|>{10, 25, 40, 55}<|/A|><|endoftext|>
```

```record
stage: 23.15
lane: noncoprime_linear_congruence
seed: 8
source: sampler
tool: lean
kind: value
tokens: 104
---
Find all x modulo 32 with 6x ≡ 8 (mod 32), or answer no solution.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 32).filter (fun x : ℕ => 6 * x % 32 = 8 % 32) = {12, 28} := by
  decide +kernel
<|/tool|>
<|A|>{12, 28}<|/A|><|endoftext|>
```

```record
stage: 23.15
lane: noncoprime_linear_congruence
seed: 12
source: sampler
tool: lean
kind: value
tokens: 103
---
Which residues x modulo 8 satisfy 4·x ≡ 4 (mod 8)?
<|tool|>lean
import Mathlib
theorem t : (Finset.range 8).filter (fun x : ℕ => 4 * x % 8 = 4 % 8) = {1, 3, 5, 7} := by
  decide +kernel
<|/tool|>
<|A|>{1, 3, 5, 7}<|/A|><|endoftext|>
```

```record
stage: 23.15
lane: noncoprime_linear_congruence
seed: 314
source: sampler
tool: lean
kind: value
tokens: 144
---
Solve $42x\equiv 18\pmod{48}$: list every residue x modulo 48, or answer no solution.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 48).filter (fun x : ℕ => 42 * x % 48 = 18 % 48) = {5, 13, 21, 29, 37, 45} := by
  decide +kernel
<|/tool|>
<|A|>{5, 13, 21, 29, 37, 45}<|/A|><|endoftext|>
```

## 6. Contract check

- **23.13.** The question lists the three congruences in its own order; the
  trace checks the edges e12, e13, e23 in that order, then merges congruence 1
  with 2 and the result with 3 by listing `a + m·k` until the residue matches.
  The trace shape is fixed by the data: three edge lines, then either one
  `check:` (a failing edge, named by its first index pair) or two merge lines
  and a `check:`. No hidden choice: the merge order and the progression
  (the first congruence's) are fixed.
- **23.14.** Each lane's question names the value it asks for (B-R4, B-R5) and
  states all data. `crt_then_euler`: the progression of the first-stated
  congruence gives the least x (every candidate is below m₁·m₂); φ of the
  product of two primes; the exponent reduced mod φ; square-and-multiply over
  the binary digits of the reduced exponent, squares first, then products from
  the lowest digit. `lte_then_order`: v₂(b − 1) first; if it already reaches t
  the answer is 1, else v₂(b + 1), the odd-exponent case, and the LTE formula
  solved for v₂(e). `pell_then_residue`: the search line for `y` below the
  fundamental `y`, the fundamental solution, then both residues.
  `square_multiplier`: a square `n` is written as k²; a prime takes the
  descent; another non-square takes the least prime with an odd exponent. Each
  branch is a function of `n`.
- **23.15.** gcd first; unsolvable when gcd ∤ b; else divide by gcd, invert
  modulo m/gcd (the inverse shown by its product), lift to all gcd classes.

Choices the question does not disclose: none that changes a line.
Answer copying: 23.14 `lte_then_order` answers 1, 2, 4, … and the question
writes `2^t` and `− 1`, so the answer string occurs in the question on
448 of 986 (45%, seeds 1-4000) of its draws (a coincidence of small numbers, not a copy: the
answer is the order of b, computed). No other numeric answer occurs in its
question except `crt_then_euler`, where the residue can equal a question
number by chance (222 of 1,015 draws, 22%).

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed.

## 8. Beside-stage requirements

None: every lane of this family is `record`. The requirements these stages
meet are the rows cited in §1.

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|

## 9. Conventions

- `R mod M` for a merged class (23.13), as the 23.3 beside exemplars write it; STYLE.md §3.1 has no row for a residue class, so this follows the band's existing answer.
- `x = ky` for the line family of solutions (23.14 `square_multiplier`): §3.1 relation notation; the set `{(ky, y) : y ≥ 1}` has no finite §3.1 spelling.

## 10. Open questions for the maintainer

- 23.13 `incompatible_graph` always answers `no solution` because the lane is the incompatible-system draw. Its template group mixes it with three value lanes, so STYLE.md §5.3 admits it; a reviewer who prefers every lane to draw both outcomes can fold it into the other three lanes.

## 11. Not verified

**v2.2 migration (W-SIB, 2026-09-27).** `lint_records.py --jobs 2` with the other files of W-SIB's set (seven sibling files and band-09-geometry/beside-claims.md), STYLE v2.2 linter, Lean on the 3070: this file lean 46/46 pass, and every L86 probe passes. Hand fixes: 23.14 `crt_then_euler` takes the least `x` as a computed slot (the CRT search over `range(m1 * m2)`); 23.14 `pell_then_residue` takes the fundamental solution as computed slots (the least `y ≤ D` with `D·y² + 1` a square; the generator's `PELL_Y_MAX = 12` keeps `y ≤ D` on its `D` set, and a draw outside it is a fill error, not a silent value); 23.15 bind predicates `divides` and `^Solve` replace `x mod` and `residue x`, which also matched the "x modulo" and "residues x" templates and bound the wrong numbers (L84, 46 findings). Not verified: Lean on every admitted draw.

- Lean: the linter kernel-checks the records in §5; the other records in the scratch batch (1,200 specs, seeds 1-400 per stage) were rendered by `make_record.py` but not all kernel-checked.
- Training: no stage of 23.13-23.15 has been trained; the gates measure the data, not learnability.
- 23.14 `lte_then_order` has 8 distinct answers over 4,000 seeds (the orders 1, 2, 4, …, 128); its instance count is 359 at 4,000 seeds, set by the drawn (b, t) space.
- 23.14 `square_multiplier` has 14 distinct answers (13 `x = ky` rows and `no solution`); the lane's modal share is 0.497 inside the lane.
- DIVERSITY-1 H3 two-step compositions for 23.1, 23.4, 23.5, 23.6, 23.9 and 23.11 are not built; 23.14 covers the 23.12 recognition rows only.
