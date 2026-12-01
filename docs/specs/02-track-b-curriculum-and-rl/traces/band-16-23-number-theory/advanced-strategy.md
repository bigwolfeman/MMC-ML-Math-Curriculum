# Trace family: number_theory.advanced_strategy

Status: draft (binding in progress, W2-B3 pass 2).

Op lanes: migrated (Spec 03 T-603, W-NT, 2026-10-01). Every Python lane block states `op:` lines (STYLE §8.5) or `why-raw:`; a program quoted in the prose below describes the template the op lane replaced.

```coverage
module: number_theory/advanced_strategy.py
stages: 16.1 16.2 16.3 16.4 16.5 16.6 16.7 16.8
stage | lane | tool | status | note
16.1 | square_obstruction | python | record | W-B3 (2026-10-08, the API map's 16.1 host): `square_roots_mod` adds `sympy.quadratic_congruence(1, 0, -a, m)`, 4 program variants
16.1 | legendre_lite_nonresidue | python | record | W-B3: as square_obstruction, 4 variants
16.1 | sum_two_squares_obstruction | python | none | ungrounded x<=y tie-break at n with 2 representations (25, 50, 65, 85, 100 in the drawn pool); same defect class as 16.15 construct diophantine.md §8 B-E1; no tool record until a sibling states the tie-break rule (§8 B-1)
16.2 | lte_p2_minus_one | python | record |
16.2 | lte_minus_one | python | record |
16.2 | zero_valuation_invalid | python | none | constant answer undefined in 42/42 draws over private templates; no tool record until a sibling mixes zero and nonzero moduli (§8 B-2)
16.2 | lte_precondition_invalid | python | none | constant answer LTE invalid in 50/50 draws over private templates; no tool record until a sibling draws both branches, as 16.17 lte_invalid (arithmetic-functions.md §8 B-A2) (§8 B-3)
16.3 | multiplicative_order | python | record |
16.3 | euler_phi_reduction | python | record | op lane `powmod` (W-NT, T-603): the variants are the op's three emitters, so the hand-algorithm alt=2 the B3 draft held for a STYLE §4.3 ruling is not in the lane
16.3 | fermat_little_theorem | python | record |
16.3 | phi_divisor_count | python | record | small fixed pool (9 values, `advanced_strategy.py:789`); kept per the 23.12 crt_then_euler precedent (does not block, recognition-descent-assembly.md §8 B-R7), documented not hidden (§8 B-4)
16.3 | wilson_factorial | python | record | fixed pool of 7 primes AND 1 of 3 templates never states `(p-1)!` (`Evaluate the Wilson factorial for prime N.`); that template is excluded, the other two are grounded and kept (§8 B-5)
16.4 | squarefree_descent | python | none | constant answer no positive solutions in 41/41 draws over private templates; no tool record until a sibling mixes squarefree and non-squarefree multipliers (§8 B-6)
16.4 | zero_measure_reject | python | none | constant answer positive precondition missing in 53/53 draws over private templates, a status field not a computed value; no tool record until a sibling states the y!=0 case too (§8 B-6)
16.4 | coprime_squarefree_descent | python | none | constant answer no primitive solutions in 38/38 draws over private templates; no tool record until a sibling mixes squarefree and non-squarefree multipliers (§8 B-6)
16.4 | square_multiplier_reject | python | none | constant answer descent invalid in 68/68 draws over private templates; no tool record until a sibling mixes squarefree and non-squarefree multipliers (§8 B-6)
16.5 | integral_root_gate | python | record |
16.5 | second_root_jump | python | record |
16.5 | smaller_positive_root | python | record |
16.5 | nonmonic_gate_reject | python | none | constant answer integer jump invalid in 50/50 draws over private templates; no tool record until a sibling draws a divisible other-root too (§8 B-7)
16.6 | linear_diophantine_normalize | python | record |
16.6 | linear_diophantine_obstruction | python | none | constant answer no integer solutions in 54/54 draws over private templates; no tool record until a sibling mixes the solvable branch, which linear_diophantine_normalize already computes for real (§8 B-8)
16.6 | coprime_linear_gate | python | none | constant answer integer solutions exist in 42/42 draws over private templates; no tool record until a sibling mixes the unsolvable branch (§8 B-8)
16.6 | zero_rhs_normalize | python | record |
16.7 | compatible_non_coprime_crt | python | record |
16.7 | two_modulus_crt | python | record |
16.7 | modular_inverse_blocked | python | none | constant answer no inverse in 43/43 draws over private templates; no tool record until a sibling mixes the invertible branch, which modular_inverse_exists already computes for real (§8 B-9)
16.7 | incompatible_non_coprime_crt | python | none | constant answer no solution in 33/33 draws over private templates; no tool record until a sibling mixes the compatible branch, which compatible_non_coprime_crt already computes for real (§8 B-9)
16.7 | modular_inverse_exists | python | record |
16.8 | pell_first_solution | python | record | small fixed pool (8 values of D, `advanced_strategy.py:1451`); kept per the 23.12 crt_then_euler precedent, documented not hidden (§8 B-4)
16.8 | factor_pair_bound | python | record |
16.8 | sum_two_squares_representation | python | none | ungrounded x<=y tie-break AND a fixed pool of 10 values, 2 of which (25, 65) have 2 representations; same defect class as §8 B-1; no tool record until a sibling states the tie-break rule (§8 B-10)
16.8 | exponential_diophantine_bound | python | record | small fixed pool of 8 (x,y) candidate pairs (`advanced_strategy.py:1505`); kept per the 23.12 crt_then_euler precedent, documented not hidden (§8 B-4)
```

```lane
stage: 16.1
lane: square_obstruction
tool: python
wording: 2
type: set
type: no solution => label
read: {$0} => {$0}
read: $0 => {$0}
op: search('^Find every', q) => square_roots_mod(m2, n3)
op: square_roots_mod(m1, n3)
```

```lane
stage: 16.1
lane: legendre_lite_nonresidue
tool: python
wording: 2
type: set
type: no solution => label
read: {$0} => {$0}
read: $0 => {$0}
op: search('quadratic residue modulo', q) => square_roots_mod(m1, n5)
op: square_roots_mod(m1, n3)
```

```lane
stage: 16.2
lane: lte_p2_minus_one
tool: python
why-raw: transcriber residue `subscript`: 72 of 100 admitted draws (seeds 1-400) write the valuation as `$v_2(7^{6}-1)$`, so `valuation(p, e)` has no span to read (`valuation(n1, m1)` admits the other 28); an op lane needs a transcriber read of `v_p(e)` (W-NT needs/03)
type: int
bind: search('LTE branch', q) => #1=s3 #2=s4
bind: #1=s2 #2=s3
---
import sympy
print(sympy.multiplicity(2, #1 ** #2 - 1))
```

```lane
stage: 16.2
lane: lte_minus_one
tool: python
why-raw: transcriber residue `subscript`: 72 of 109 admitted draws (seeds 1-400) write the valuation as `$v_{3}(4^{10}-1)$`, so `valuation(p, e)` has no span to read (`valuation(n1, m1)` admits the other 37); an op lane needs a transcriber read of `v_p(e)` (W-NT needs/03)
type: int
bind: search('LTE branch', q) => #1=s2 #2=s3 #3=s4
bind: #1=s1 #2=s2 #3=s3
---
import sympy
print(sympy.multiplicity(#1, #2 ** #3 - 1))
```

```lane
stage: 16.3
lane: multiplicative_order
tool: python
type: int
wording: 1
op: search('least positive', q) => order(n1, n3)
op: order(n1, n2)
```

```lane
stage: 16.3
lane: euler_phi_reduction
tool: python
type: int
op: search('varphi', q) => powmod(n2, n3, n4)
op: powmod(n1, n2, n3)
```

```lane
stage: 16.3
lane: fermat_little_theorem
tool: python
type: int
op: powmod(n1, n2, n3)
```

```lane
stage: 16.5
lane: integral_root_gate
tool: python
type: tuple
type: not both integral => label
wording: 2 0
op: integral_roots(m1)
```

```lane
stage: 16.5
lane: second_root_jump
tool: python
type: int
wording: 2 0
op: search('has one root', q) => other_root(m1, n1)
op: other_root(m1, n5)
```

```lane
stage: 16.5
lane: smaller_positive_root
tool: python
type: int
wording: 2 0
op: other_root(m1, n1)
```

```lane
stage: 16.6
lane: linear_diophantine_normalize
tool: python
type: tuple
read: $1x+$2y=$3 => ($1, $2, $3)
op: normalize_by_gcd(n1, n2, n3)
```

```lane
stage: 16.6
lane: zero_rhs_normalize
tool: python
type: tuple
read: $1x+$2y=0 => ($1, $2)
wording: 0
op: normalize_homogeneous(n1, n2)
```

```lane
stage: 16.7
lane: compatible_non_coprime_crt
tool: python
type: tuple
read: $1 mod $2 => ($1, $2)
op: crt_merge(n1, n2, n3, n4)
```

```lane
stage: 16.7
lane: two_modulus_crt
tool: python
type: tuple
read: $1 mod $2 => ($1, $2)
op: crt_merge(n1, n2, n3, n4)
```

```lane
stage: 16.7
lane: modular_inverse_exists
tool: python
type: int
wording: 1
op: search('^Solve', q) => mod_inverse(n1, n3)
op: mod_inverse(n1, n2)
```

```lane
stage: 16.8
lane: factor_pair_bound
tool: python
type: set
op: factor_pairs(n1)
```

```lane
stage: 16.3
lane: phi_divisor_count
tool: python
why-raw: transcriber residue `comma-run`: 11 of 79 admitted draws (seeds 1-400) write `$\varphi(1,000)$`, read as one number or a list, so `totient(n1)` admits only the other 68; an op lane needs the one-argument call read like `gcd(49,100)` (T-225 C2) (W-NT needs/03)
type: int
bind: #1=s1
---
import sympy
print(sympy.totient(#1))
```

```lane
stage: 16.3
lane: wilson_factorial
tool: python
type: int
exclude: search('Evaluate the Wilson factorial', q)
op: factorial_mod(n1, n3)
```

```lane
stage: 16.8
lane: pell_first_solution
tool: python
type: tuple
wording: 2 1
op: search('D=', q) => pell_first(n1)
op: pell_first(n2)
```

```lane
stage: 16.8
lane: exponential_diophantine_bound
tool: python
wording: 2 3
type: set
read: ($0, $1) => {($0, $1)}
op: exp_diophantine(n1, n2, n3)
```

```record
stage: 16.1
lane: square_obstruction
seed: 1
source: sampler
tool: python
kind: value
tokens: 96
---
Solve $x^2 \equiv 1 \pmod{4}$ over the residues mod 4, or prove there is no solution.
<|tool|>python
import sympy
S = sympy.FiniteSet(*sympy.quadratic_congruence(1, 0, -1, 4))
print(S if S else 'no solution')
<|/tool|>
<|A|>{1, 3} mod 4<|/A|><|endoftext|>
```

```record
stage: 16.1
lane: square_obstruction
seed: 2
source: sampler
tool: python
kind: value
tokens: 96
---
Find every $x$ with $x^2 \equiv 0 \pmod{4}$, or show the congruence is unsolvable.
<|tool|>python
import sympy
S = sympy.FiniteSet(*(x for x in range(4) if x ** 2 % 4 == 0))
print(S if S else 'no solution')
<|/tool|>
<|A|>{0, 2} mod 4<|/A|><|endoftext|>
```

```record
stage: 16.1
lane: square_obstruction
seed: 3
source: sampler
tool: python
kind: value
tokens: 96
---
Solve $x^2 \equiv 4 \pmod{8}$ over the residues mod 8, or prove there is no solution.
<|tool|>python
import sympy
S = sympy.FiniteSet(*sympy.quadratic_congruence(1, 0, -4, 8))
print(S if S else 'no solution')
<|/tool|>
<|A|>{2, 6} mod 8<|/A|><|endoftext|>
```

```record
stage: 16.1
lane: legendre_lite_nonresidue
seed: 5
source: sampler
tool: python
kind: value
tokens: 90
---
Solve $x^2 \equiv 10 \pmod{11}$, or show it has no solution.
<|tool|>python
import sympy
S = sympy.FiniteSet(*(x for x in range(11) if pow(x, 2, 11) == 10))
print(S if S else 'no solution')
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 16.1
lane: legendre_lite_nonresidue
seed: 6
source: sampler
tool: python
kind: value
tokens: 92
---
Solve $x^2 \equiv 4 \pmod{5}$, or show it has no solution.
<|tool|>python
import sympy
S = sympy.FiniteSet(*(x for x in range(5) if pow(x, 2, 5) == 4))
print(S if S else 'no solution')
<|/tool|>
<|A|>{2, 3} mod 5<|/A|><|endoftext|>
```

```record
stage: 16.1
lane: legendre_lite_nonresidue
seed: 10
source: sampler
tool: python
kind: value
tokens: 94
---
Solve $x^2 \equiv 1 \pmod{5}$, or show it has no solution.
<|tool|>python
import sympy
S = sympy.FiniteSet(*(x for x in range(5) if (x ** 2 - 1) % 5 == 0))
print(S if S else 'no solution')
<|/tool|>
<|A|>{1, 4} mod 5<|/A|><|endoftext|>
```

```record
stage: 16.2
lane: lte_p2_minus_one
seed: 1
source: sampler
tool: python
kind: value
tokens: 58
---
Use the $p=2$ LTE branch to compute $v_2(5^{6}-1)$.
<|tool|>python
import sympy
print(sympy.multiplicity(2, 5 ** 6 - 1))
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

```record
stage: 16.2
lane: lte_p2_minus_one
seed: 3
source: sampler
tool: python
kind: value
tokens: 53
---
Compute $v_2(7^{6}-1)$ for odd base and even exponent.
<|tool|>python
import sympy
print(sympy.multiplicity(2, 7 ** 6 - 1))
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 16.2
lane: lte_p2_minus_one
seed: 4
source: sampler
tool: python
kind: value
tokens: 55
---
Compute $v_2(11^{2}-1)$ for odd base and even exponent.
<|tool|>python
import sympy
print(sympy.multiplicity(2, 11 ** 2 - 1))
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

```record
stage: 16.2
lane: lte_minus_one
seed: 2
source: sampler
tool: python
kind: value
tokens: 56
---
Find $v_{3}(4^{10}-1)$ using lifting-the-exponent.
<|tool|>python
import sympy
print(sympy.multiplicity(3, 4 ** 10 - 1))
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 16.2
lane: lte_minus_one
seed: 6
source: sampler
tool: python
kind: value
tokens: 60
---
Find $v_{11}(100^{1}-1)$ using lifting-the-exponent.
<|tool|>python
import sympy
print(sympy.multiplicity(11, 100 ** 1 - 1))
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 16.2
lane: lte_minus_one
seed: 10
source: sampler
tool: python
kind: value
tokens: 64
---
Find $v_{11}(111^{999}-1)$ using lifting-the-exponent.
<|tool|>python
import sympy
print(sympy.multiplicity(11, 111 ** 999 - 1))
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 16.3
lane: multiplicative_order
seed: 2
source: sampler
tool: python
kind: value
tokens: 67
---
What is the least positive $k$ with $2^k \equiv 1 \pmod{7}$?
<|tool|>python
import itertools
print(next(k for k in itertools.count(1) if pow(2, k, 7) == 1))
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

```record
stage: 16.3
lane: multiplicative_order
seed: 14
source: sampler
tool: python
kind: value
tokens: 71
---
What is the least positive $k$ with $7^k \equiv 1 \pmod{100}$?
<|tool|>python
print(min(k for k in range(1, 100) if pow(7, k, 100) == 1))
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 16.3
lane: multiplicative_order
seed: 19
source: sampler
tool: python
kind: value
tokens: 45
---
Track powers to determine the order of 2 mod 25.
<|tool|>python
import sympy
print(sympy.n_order(2, 25))
<|/tool|>
<|A|>20<|/A|><|endoftext|>
```

```record
stage: 16.3
lane: euler_phi_reduction
seed: 1
source: sampler
tool: python
kind: value
tokens: 43
---
Use Euler reduction to compute $2^{99} \pmod{27}$.
<|tool|>python
print(2 ** 99 % 27)
<|/tool|>
<|A|>26<|/A|><|endoftext|>
```

```record
stage: 16.3
lane: euler_phi_reduction
seed: 3
source: sampler
tool: python
kind: value
tokens: 51
---
Find $7^{99} \bmod 27$ using Euler's theorem.
<|tool|>python
import sympy
print(sympy.Mod(7 ** 99, 27))
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 16.3
lane: euler_phi_reduction
seed: 4
source: sampler
tool: python
kind: value
tokens: 50
---
Reduce the exponent modulo $\varphi(12)$ and compute $7^{100}$ mod 12.
<|tool|>python
print(7 ** 100 % 12)
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 16.3
lane: fermat_little_theorem
seed: 7
source: sampler
tool: python
kind: value
tokens: 45
---
Use Fermat's little theorem to compute $10^{10} \pmod{7}$.
<|tool|>python
print(10 ** 10 % 7)
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 16.3
lane: fermat_little_theorem
seed: 13
source: sampler
tool: python
kind: value
tokens: 42
---
Find the Fermat reduction of $3^{22}$ mod 11.
<|tool|>python
print(pow(3, 22, 11))
<|/tool|>
<|A|>9<|/A|><|endoftext|>
```

```record
stage: 16.3
lane: fermat_little_theorem
seed: 16
source: sampler
tool: python
kind: value
tokens: 39
---
Reduce $7^{99}$ modulo prime 13.
<|tool|>python
print(pow(7, 99, 13))
<|/tool|>
<|A|>5<|/A|><|endoftext|>
```

```record
stage: 16.3
lane: phi_divisor_count
seed: 5
source: sampler
tool: python
kind: value
tokens: 43
---
Use the multiplicative formula to compute $\varphi(72)$.
<|tool|>python
import sympy
print(sympy.totient(72))
<|/tool|>
<|A|>24<|/A|><|endoftext|>
```

```record
stage: 16.3
lane: phi_divisor_count
seed: 6
source: sampler
tool: python
kind: value
tokens: 39
---
Find Euler's totient $\varphi(24)$.
<|tool|>python
import sympy
print(sympy.totient(24))
<|/tool|>
<|A|>8<|/A|><|endoftext|>
```

```record
stage: 16.3
lane: phi_divisor_count
seed: 10
source: sampler
tool: python
kind: value
tokens: 39
---
Find Euler's totient $\varphi(12)$.
<|tool|>python
import sympy
print(sympy.totient(12))
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 16.3
lane: wilson_factorial
seed: 9
source: sampler
tool: python
kind: value
tokens: 52
---
Find the residue of $(17-1)!$ modulo prime 17.
<|tool|>python
import math
print(math.prod(range(1, 17)) % 17)
<|/tool|>
<|A|>16<|/A|><|endoftext|>
```

```record
stage: 16.3
lane: wilson_factorial
seed: 25
source: sampler
tool: python
kind: value
tokens: 59
---
Use Wilson's theorem to compute $(101-1)! \pmod{101}$.
<|tool|>python
import math
print(math.prod(range(1, 101)) % 101)
<|/tool|>
<|A|>100<|/A|><|endoftext|>
```

```record
stage: 16.3
lane: wilson_factorial
seed: 27
source: sampler
tool: python
kind: value
tokens: 52
---
Find the residue of $(19-1)!$ modulo prime 19.
<|tool|>python
import math
print(math.prod(range(1, 19)) % 19)
<|/tool|>
<|A|>18<|/A|><|endoftext|>
```

```record
stage: 16.5
lane: integral_root_gate
seed: 1
source: sampler
tool: python
kind: value
tokens: 113
---
Use Vieta data to decide whether both roots of $t^2-200t+9,999=0$ are integral.
<|tool|>python
import sympy
t = sympy.symbols('t')
r1, r2 = sympy.solve(sympy.Eq(t ** 2 - 200 * t + 9999, 0), t)
print((r1, r2))
<|/tool|>
<|A|>(99, 101)<|/A|><|endoftext|>
```

```record
stage: 16.5
lane: integral_root_gate
seed: 3
source: sampler
tool: python
kind: value
tokens: 106
---
Use Vieta data to decide whether both roots of $t^2-207t+10,692=0$ are integral.
<|tool|>python
import sympy
t = sympy.symbols('t')
r1, r2 = sympy.solve(t ** 2 - 207 * t + 10692, t)
print((r1, r2))
<|/tool|>
<|A|>(99, 108)<|/A|><|endoftext|>
```

```record
stage: 16.5
lane: integral_root_gate
seed: 4
source: sampler
tool: python
kind: value
tokens: 98
---
Audit the root sum and product for $t^2-12t+35=0$.
<|tool|>python
import sympy
t = sympy.symbols('t')
r1, r2 = sympy.solve(sympy.Eq(t ** 2 - 12 * t + 35, 0), t)
print((r1, r2))
<|/tool|>
<|A|>(5, 7)<|/A|><|endoftext|>
```

```record
stage: 16.5
lane: second_root_jump
seed: 2
source: sampler
tool: python
kind: value
tokens: 76
---
Use the second-root jump on $t^2-3t+2=0$ from root 2.
<|tool|>python
import sympy
t = sympy.symbols('t')
print(-(t ** 2 - 3 * t + 2).coeff(t, 1) - 2)
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 16.5
lane: second_root_jump
seed: 6
source: sampler
tool: python
kind: value
tokens: 89
---
In the Vieta jump for $t^2-27t+162=0$, one root is 18. Find the other root.
<|tool|>python
import sympy
t = sympy.symbols('t')
print(-(t ** 2 - 27 * t + 162).coeff(t, 1) - 18)
<|/tool|>
<|A|>9<|/A|><|endoftext|>
```

```record
stage: 16.5
lane: second_root_jump
seed: 10
source: sampler
tool: python
kind: value
tokens: 99
---
A monic integer quadratic has one root 19: $t^2-28t+171=0$. What root does Vieta jumping produce?
<|tool|>python
import sympy
t = sympy.symbols('t')
print(sympy.solve(sympy.quo(t ** 2 - 28 * t + 171, t - 19), t)[0])
<|/tool|>
<|A|>9<|/A|><|endoftext|>
```

```record
stage: 16.5
lane: smaller_positive_root
seed: 5
source: sampler
tool: python
kind: value
tokens: 90
---
Compute the positive partner of root 108 for $t^2-207t+10,692=0$.
<|tool|>python
import sympy
t = sympy.symbols('t')
print((t ** 2 - 207 * t + 10692).coeff(t, 0) / 108)
<|/tool|>
<|A|>99<|/A|><|endoftext|>
```

```record
stage: 16.5
lane: smaller_positive_root
seed: 7
source: sampler
tool: python
kind: value
tokens: 87
---
Compute the positive partner of root 12 for $t^2-14t+24=0$.
<|tool|>python
import sympy
t = sympy.symbols('t')
print(sympy.solve(sympy.quo(t ** 2 - 14 * t + 24, t - 12), t)[0])
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 16.5
lane: smaller_positive_root
seed: 13
source: sampler
tool: python
kind: value
tokens: 87
---
Compute the positive partner of root 903 for $t^2-906t+2,709=0$.
<|tool|>python
import sympy
t = sympy.symbols('t')
print((t ** 2 - 906 * t + 2709).coeff(t, 0) / 903)
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

```record
stage: 16.6
lane: linear_diophantine_normalize
seed: 2
source: sampler
tool: python
kind: value
tokens: 66
---
Apply gcd normalization to $2x+8y=4$.
<|tool|>python
import math
g = math.gcd(2, 8, 4)
print((2 // g, 8 // g, 4 // g))
<|/tool|>
<|A|>1x+4y=2<|/A|><|endoftext|>
```

```record
stage: 16.6
lane: linear_diophantine_normalize
seed: 6
source: sampler
tool: python
kind: value
tokens: 75
---
Normalize the integer equation $45x+9y=9$, or show no solution exists.
<|tool|>python
import math
g = math.gcd(45, 9, 9)
print((45 // g, 9 // g, 9 // g))
<|/tool|>
<|A|>5x+1y=1<|/A|><|endoftext|>
```

```record
stage: 16.6
lane: linear_diophantine_normalize
seed: 10
source: sampler
tool: python
kind: value
tokens: 82
---
Normalize the integer equation $81x+117y=9$, or show no solution exists.
<|tool|>python
import math
g = math.gcd(81, 117, 9)
print((81 // g, 117 // g, 9 // g))
<|/tool|>
<|A|>9x+13y=1<|/A|><|endoftext|>
```

```record
stage: 16.6
lane: zero_rhs_normalize
seed: 9
source: sampler
tool: python
kind: value
tokens: 72
---
Normalize the homogeneous equation $495x+693y=0$.
<|tool|>python
import sympy
g = sympy.igcd(495, 693)
print((495 // g, 693 // g))
<|/tool|>
<|A|>5x+7y=0<|/A|><|endoftext|>
```

```record
stage: 16.6
lane: zero_rhs_normalize
seed: 11
source: sampler
tool: python
kind: value
tokens: 81
---
Find the primitive homogeneous form of $1,089x+1,287y=0$.
<|tool|>python
import math
g = math.gcd(1089, 1287)
print((1089 // g, 1287 // g))
<|/tool|>
<|A|>11x+13y=0<|/A|><|endoftext|>
```

```record
stage: 16.6
lane: zero_rhs_normalize
seed: 12
source: sampler
tool: python
kind: value
tokens: 69
---
Check the zero-rhs gcd gate for $45x+36y=0$.
<|tool|>python
from fractions import Fraction
f = Fraction(45, 36)
print((f.numerator, f.denominator))
<|/tool|>
<|A|>5x+4y=0<|/A|><|endoftext|>
```

```record
stage: 16.7
lane: compatible_non_coprime_crt
seed: 1
source: sampler
tool: python
kind: value
tokens: 102
---
Merge $x \equiv 97 \pmod{99}$ and $x \equiv 16 \pmod{27}$.
<|tool|>python
import sympy
c = sympy.ntheory.modular.solve_congruence((97, 99), (16, 27))
print(c if c is not None else 'no solution')
<|/tool|>
<|A|>97 mod 297<|/A|><|endoftext|>
```

```record
stage: 16.7
lane: compatible_non_coprime_crt
seed: 3
source: sampler
tool: python
kind: value
tokens: 102
---
Merge $x \equiv 69 \pmod{99}$ and $x \equiv 15 \pmod{27}$.
<|tool|>python
import sympy
c = sympy.ntheory.modular.solve_congruence((69, 99), (15, 27))
print(c if c is not None else 'no solution')
<|/tool|>
<|A|>69 mod 297<|/A|><|endoftext|>
```

```record
stage: 16.7
lane: compatible_non_coprime_crt
seed: 4
source: sampler
tool: python
kind: value
tokens: 99
---
Merge $x \equiv 1 \pmod{12}$ and $x \equiv 13 \pmod{18}$.
<|tool|>python
import sympy
c = sympy.ntheory.modular.solve_congruence((1, 12), (13, 18))
print(c if c is not None else 'no solution')
<|/tool|>
<|A|>13 mod 36<|/A|><|endoftext|>
```

```record
stage: 16.7
lane: two_modulus_crt
seed: 2
source: sampler
tool: python
kind: value
tokens: 80
---
Use CRT to solve $x \equiv 2 \pmod{7}$ and $x \equiv 2 \pmod{9}$.
<|tool|>python
import sympy
print(sympy.ntheory.modular.solve_congruence((2, 7), (2, 9)))
<|/tool|>
<|A|>2 mod 63<|/A|><|endoftext|>
```

```record
stage: 16.7
lane: two_modulus_crt
seed: 14
source: sampler
tool: python
kind: value
tokens: 83
---
Construct the residue class satisfying $x=34$ mod 101 and $x=4$ mod 10.
<|tool|>python
import sympy
print(sympy.ntheory.modular.solve_congruence((34, 101), (4, 10)))
<|/tool|>
<|A|>34 mod 1,010<|/A|><|endoftext|>
```

```record
stage: 16.7
lane: two_modulus_crt
seed: 19
source: sampler
tool: python
kind: value
tokens: 77
---
Construct the residue class satisfying $x=65$ mod 101 and $x=1$ mod 7.
<|tool|>python
import sympy
print(sympy.ntheory.modular.crt([101, 7], [65, 1]))
<|/tool|>
<|A|>267 mod 707<|/A|><|endoftext|>
```

```record
stage: 16.7
lane: modular_inverse_exists
seed: 9
source: sampler
tool: python
kind: value
tokens: 50
---
Find the inverse of 7 modulo 25.
<|tool|>python
print(next(x for x in range(25) if 7 * x % 25 == 1))
<|/tool|>
<|A|>18<|/A|><|endoftext|>
```

```record
stage: 16.7
lane: modular_inverse_exists
seed: 11
source: sampler
tool: python
kind: value
tokens: 42
---
Use the gcd gate to invert 9 modulo 101.
<|tool|>python
print(pow(9, -1, 101))
<|/tool|>
<|A|>45<|/A|><|endoftext|>
```

```record
stage: 16.7
lane: modular_inverse_exists
seed: 12
source: sampler
tool: python
kind: value
tokens: 41
---
Use the gcd gate to invert 24 modulo 13.
<|tool|>python
print(pow(24, -1, 13))
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

```record
stage: 16.8
lane: pell_first_solution
seed: 1
source: sampler
tool: python
kind: value
tokens: 78
---
Use bounded search to solve the first Pell solution for $D=3$.
<|tool|>python
import itertools
print(next((x, y) for x in itertools.count(2) for y in range(1, x) if x ** 2 - 3 * y ** 2 == 1))
<|/tool|>
<|A|>(2, 1)<|/A|><|endoftext|>
```

```record
stage: 16.8
lane: pell_first_solution
seed: 3
source: sampler
tool: python
kind: value
tokens: 105
---
Use bounded search to solve the first Pell solution for $D=5$.
<|tool|>python
import itertools
import math
y = next(k for k in itertools.count(1) if math.isqrt(5 * k ** 2 + 1) ** 2 == 5 * k ** 2 + 1)
print((math.isqrt(5 * y ** 2 + 1), y))
<|/tool|>
<|A|>(9, 4)<|/A|><|endoftext|>
```

```record
stage: 16.8
lane: pell_first_solution
seed: 4
source: sampler
tool: python
kind: value
tokens: 107
---
Find the smallest positive solution to $x^2-7y^2=1$.
<|tool|>python
import itertools
import math
y = next(k for k in itertools.count(1) if math.isqrt(7 * k ** 2 + 1) ** 2 == 7 * k ** 2 + 1)
print((math.isqrt(7 * y ** 2 + 1), y))
<|/tool|>
<|A|>(8, 3)<|/A|><|endoftext|>
```

```record
stage: 16.8
lane: factor_pair_bound
seed: 2
source: sampler
tool: python
kind: value
tokens: 97
---
List all positive integer pairs $(x,y)$ with $x \le y$ and $xy=18$.
<|tool|>python
import sympy
print(sympy.FiniteSet(*((d, 18 // d) for d in sympy.divisors(18) if d * d <= 18)))
<|/tool|>
<|A|>{(1, 18), (2, 9), (3, 6)}<|/A|><|endoftext|>
```

```record
stage: 16.8
lane: factor_pair_bound
seed: 6
source: sampler
tool: python
kind: value
tokens: 133
---
Use a bound on the smaller factor to solve $xy=60$ in positive integers with $x \le y$.
<|tool|>python
import math
import sympy
print(sympy.FiniteSet(*((d, 60 // d) for d in range(1, math.isqrt(60) + 1) if 60 % d == 0)))
<|/tool|>
<|A|>{(1, 60), (2, 30), (3, 20), (4, 15), (5, 12), (6, 10)}<|/A|><|endoftext|>
```

```record
stage: 16.8
lane: factor_pair_bound
seed: 10
source: sampler
tool: python
kind: value
tokens: 113
---
Use a bound on the smaller factor to solve $xy=48$ in positive integers with $x \le y$.
<|tool|>python
import sympy
print(sympy.FiniteSet(*((d, 48 // d) for d in sympy.divisors(48) if d * d <= 48)))
<|/tool|>
<|A|>{(1, 48), (2, 24), (3, 16), (4, 12), (6, 8)}<|/A|><|endoftext|>
```

```record
stage: 16.8
lane: exponential_diophantine_bound
seed: 9
source: sampler
tool: python
kind: value
tokens: 120
---
Use exponent bounds to solve $2^x+3^y=41$.
<|tool|>python
import itertools
import sympy
print(sympy.FiniteSet(*((x, y) for x, y in itertools.product(range(sympy.integer_log(41, 2)[0] + 1), range(sympy.integer_log(41, 3)[0] + 1)) if 2 ** x + 3 ** y == 41)))
<|/tool|>
<|A|>(5, 2)<|/A|><|endoftext|>
```

```record
stage: 16.8
lane: exponential_diophantine_bound
seed: 11
source: sampler
tool: python
kind: value
tokens: 118
---
Use exponent bounds to solve $2^x+3^y=137$.
<|tool|>python
import sympy
print(sympy.FiniteSet(*((x, y) for x in range(sympy.integer_log(137, 2)[0] + 1) for y in range(sympy.integer_log(137, 3)[0] + 1) if 2 ** x + 3 ** y == 137)))
<|/tool|>
<|A|>(7, 2)<|/A|><|endoftext|>
```

```record
stage: 16.8
lane: exponential_diophantine_bound
seed: 12
source: sampler
tool: python
kind: value
tokens: 124
---
Find the bounded exponential Diophantine solution to $2^x+3^y=25$.
<|tool|>python
import itertools
import sympy
print(sympy.FiniteSet(*((x, y) for x, y in itertools.product(range(sympy.integer_log(25, 2)[0] + 1), range(sympy.integer_log(25, 3)[0] + 1)) if 2 ** x + 3 ** y == 25)))
<|/tool|>
<|A|>(4, 2)<|/A|><|endoftext|>
```

## 8. Beside-stage requirements

| id | stage/lane | evidence | blocks |
|---|---|---|---|
| B-1 | 16.1 `sum_two_squares_obstruction`, 16.8 `sum_two_squares_representation` | the bounded ascending-x search returns the FIRST representation it finds; the drawn pools include n with 2 representations (16.1: 25, 50, 65, 85, 100; 16.8: 25, 65, both in the fixed 10-value pool), and no template states x<=y or which representation is meant (same defect class as `diophantine.md` §8 B-E1) | none: no sibling states the tie-break yet |
| B-2 | 16.2 `zero_valuation_invalid` | constant answer `undefined` in 42/42 draws (`advanced_strategy.py:589`, prime drawn from (2,3,5,7), value always 0); private templates | none: no sibling mixes zero/nonzero moduli yet |
| B-3 | 16.2 `lte_precondition_invalid` | constant answer `LTE invalid` in 50/50 draws; the base pool is filtered to `(value-1) % prime != 0` (`advanced_strategy.py:610`), so the branch legality gate is always false by construction | none: no sibling draws both branches yet |
| B-4 | 16.3 `phi_divisor_count`, 16.8 `pell_first_solution`, `exponential_diophantine_bound` | small fixed candidate pools (9, 8, 8 values respectively, `advanced_strategy.py:789,1451,1505`); kept as `record` per the 23.12 `crt_then_euler` precedent (B-R7 in `recognition-descent-assembly.md`: "a lane with 9 instances is learned by memory... does not block, the record states the constant pair"), documented here rather than hidden | does not block (kept record, small-pool caveat) |
| B-5 | 16.3 `wilson_factorial` | fixed pool of 7 primes (`advanced_strategy.py:768`) AND 1 of 3 templates ("Evaluate the Wilson factorial for prime N.") never states `(p-1)!` explicitly, only the theorem's coined name; the other two templates ("Use Wilson's theorem to compute...", "Find the residue of $(p-1)!$...") state the factorial literally | the ungrounded template is excluded (`exclude: search('Evaluate the Wilson factorial', q)`); the lane stays record on the other two, with the same small-pool caveat as B-4 |
| B-6 | 16.4 all four lanes (`squarefree_descent`, `zero_measure_reject`, `coprime_squarefree_descent`, `square_multiplier_reject`) | each lane is one constant label on 0 shared templates (41/41, 53/53, 38/38, 68/68 draws; `advanced_strategy.py:859-946`); `zero_measure_reject`'s answer is a status field ("positive precondition missing"), not a computed value (COV-B classifier: NOT-A-VALUE) | none: no sibling mixes squarefree/non-squarefree yet |
| B-7 | 16.5 `nonmonic_gate_reject` | constant answer `integer jump invalid` in 50/50 draws; private templates, non-monic coefficient `a` from (2,3,5) chosen so the product-of-roots relation never divides evenly | none: no sibling draws a divisible other-root yet |
| B-8 | 16.6 `linear_diophantine_obstruction`, `coprime_linear_gate` | constant labels (`no integer solutions` 54/54, `integer solutions exist` 42/42); both lanes draw only one branch of the same gcd-divisibility gate that `linear_diophantine_normalize` (record) computes for real on both branches | none: `linear_diophantine_normalize` already covers the solvable branch for real; no sibling for the unsolvable branch yet |
| B-9 | 16.7 `modular_inverse_blocked`, `incompatible_non_coprime_crt` | constant labels (`no inverse` 43/43: value pool filtered to `gcd(c,m)>1`, `advanced_strategy.py:1383`; `no solution` 33/33: residues drawn to violate the CRT compatibility condition, `advanced_strategy.py:1329`); both lanes draw only the negative branch of gates that `modular_inverse_exists`/`compatible_non_coprime_crt` (record) compute for real on both branches | none: the record lanes already cover the positive branch for real; no sibling for the negative branch yet |
| B-10 | 16.8 `sum_two_squares_representation` | fixed pool of 10 values (`advanced_strategy.py:1478`), 2 of which (25, 65) are also B-1's ambiguous-representation defect; the two causes compound | none: no sibling states the tie-break yet |
