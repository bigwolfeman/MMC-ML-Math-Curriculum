# Trace family: rounded_closure (bands 50-52: valuations, orders, power residues, divisor functions, congruences, descents, Vieta roots, Pell solutions, limits, continuity, bounds, geometric series)

Status: written to [STYLE.md](../STYLE.md) v3.0 (2026-10-17, W-RC50); the `lint_records.py` result is in the W-RC50 gate file. W-GFIX39 (2026-11-07) added the 51.6 lane; lint over this file then: `lean 51/51 pass`, admission of bands 50-52: 13410 of 13600 admitted, 0 collisions, exemplars 51 match, 0 Lean rows with a non-empty response, every other row unchanged outside `compiler_version`.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: W-RC50 (Spec 03 stage building, T-703). Date: 2026-10-17. Measured at `9629fe2` (working tree), SmolLM2-135M tokenizer, seeds 1-400, difficulty 1.0.

Op lanes: migrated

Every lane block of this file is a Lean op lane (STYLE v3.0 §8.5). The new
ops are in `ops/lean_closure_c.py` (W-RC50). Five lanes reuse an op of
`lean_numtheory.py`, because the concept and its statement form are the same
(STYLE §5.6): 50.1 `multiplicity` (the valuation of n), 50.3.1
`fermat_residue`, 51.3, 51.3.3 and 51.3.4 `vieta_second_root`, 51.5.2
`pell_fundamental_solution` and 51.5.4 `pell_next`. Two new ops wrap an
existing op under the label the question's lane uses: `least_crt_or_none`
(51.1) builds `lean_meta.crt_least`'s statement and proof for a solvable
system, and `pell_first_or_undefined` (51.5.1) is `lean_numtheory.pell_first`
with the label `undefined` in place of `no solution`. Each op computes the
value from the question's numbers and refuses a guess that is not that value
(`value_disagrees`) or that names another outcome (`verdict_disagrees`). An op
also refuses numbers that are not an instance of the object it states
(`op_arg_type`): a base that is not a unit, a claimed order that is not a
period, a root that is not a root, a pair that is not a Pell solution, an
LTE question whose premise fails.

The questions of these bands write their data in prose (`Multiplicative order
of 5 modulo 18. Given a=5, n=18.`, `x≡0 \pmod{6}`, `a_n=2+3/(n+3), ε=1/4`)
and hold no `$...$` span, so every op reads question numbers (`nN`) and pairs
(`dN`). Most templates write the instance twice, in the sentence and in the
data line; an op that takes both copies refuses a question whose copies
differ. A pair is read as a structure (`start=(74,12)`, `current=(1921,248)`):
read as numbers, a pair whose second entry has three digits is a comma run
(`(721,114)`, 7/400 draws of 51.5.3) that the transcriber does not read.

Bands 41-45 and 46-49 of the same generator family are W-RC41's and W-RC46's
files; this file does not change them.

**Result.** 42 lanes. 34 `record` (34 Lean, 0 Python), 0 `beside`, 8 `none`
(1 of them a reader gap). 51.6 became a record on 2026-11-06 (W-GFIX39), when
the generator fix made its question name the least positive solution (§8 B-5).

## 1. Substages covered

Every stage is one builder of `src/olympiad_data/generators/rounded_closure_bandc.py`,
one generator `rounded_closure_<band>_<k>` with one lane, and every lane is its
own template group. The spin frames (`rounded_closure_bandc.spin`) all state
the question core, so no lane has an `exclude:` line.

| id | name | tool | question | answer (seed 1) | what the record states |
|---|---|---|---|---|---|
| 50.1 | Valuations and LTE Gates | Lean | the exponent of p in n, or v_p(aⁿ−bⁿ) by LTE | `3` | `emultiplicity p (n : ℕ) = ?1`, `emultiplicity p (aᵉ - bᵉ : ℕ) = ?1` |
| 50.2 | Orders Modulo n | Lean | the multiplicative order of a mod n | `2` | `IsLeast {v : ℕ \| 0 < v ∧ a ^ v % n = 1} ?1` |
| 50.2.1 | Order Coprimality | Lean | the order, or `undefined` when gcd(a, n) > 1 | `3` | the order's `IsLeast`, or `{v : ℕ \| 0 < v ∧ a ^ v % n = 1} = ∅` |
| 50.2.2 | Order Minimality | Lean | the true order against a claimed period | `2` | the order's `IsLeast` `∧ a ^ c % n = 1` |
| 50.2.3 | Order Divisibility | Lean | the index of the subgroup a generates | `3` | `(Subgroup.zpowers a).index = ?1` for the unit a of `ZMod n` |
| 50.2.4 | Order Cycle Ledger | Lean | the length of a's power cycle | `2` | `((Finset.range n).image fun v : ℕ => a ^ v % n).card = ?1` |
| 50.3 | Euler Fermat Wilson Selection | Lean | aᴱ mod n by a power theorem | `8` (seed 2) | `Nat.Coprime a n ∧ a ^ E % n = ?1` |
| 50.3.1 | Fermat Prime Gate | Lean | aᴱ mod p by Fermat | `9` | `Nat.Prime p ∧ a ^ E % p = ?1` |
| 50.3.2 | Euler Phi Gate | Lean | aᴱ mod n by Euler | `1` | `Nat.Coprime a n ∧ a ^ E % n = ?1` |
| 50.3.3 | Wilson Prime Gate | none | (p−1)! mod p | `70` | §4 |
| 50.3.4 | Power Theorem Selection | none | reduce the exponent E for aᴱ mod n | `4` | §4 |
| 50.4 | Modulus Selection | none | x with x² ≡ r (mod m), or none | `2` | §4 |
| 50.5 | Quadratic Residue Tables | none | a root of x² ≡ q (mod p), or none | `1` | §4 |
| 50.6 | Divisor Function Ledgers | Lean | φ, τ or σ of n | `8` | `Nat.totient n`, `(Nat.divisors n).card`, `∑ d ∈ Nat.divisors n, d` |
| 51.1 | Non-Coprime CRT Assembly | Lean | the least x ≥ 0 of a two-congruence system, or none | `24` | `IsLeast {x : ℕ \| x % m₁ = r₁ ∧ x % m₂ = r₂} ?1`, or `∀ x : ℕ, … ↔ False` |
| 51.2 | Infinite Descent Atoms | Lean | the terminal first entry of the Euclidean descent | `2` | `∃ k : ℕ, IsLeast {v : ℕ \| (f^[v] (a, b)).2 = 0} k ∧ (f^[k] (a, b)).1 = ?1` |
| 51.2.1 | Scalar Descent Map | Lean | the ⌊x/2⌋ steps from n to 1 | `5` | `IsLeast {v : ℕ \| (fun x : ℕ => x / 2)^[v] n = 1} ?1` |
| 51.2.2 | Parity Descent Map | Lean | the division steps of the Euclidean descent | `5` | `IsLeast {v : ℕ \| (f^[v] (a, b)).2 = 0} ?1` |
| 51.2.3 | Valuation Descent Map | Lean | how often x → x/p applies before p ∤ x | `5` | `IsLeast {v : ℕ \| ¬ p ∣ (fun x : ℕ => x / p)^[v] n} ?1` |
| 51.2.4 | Lexicographic Descent | Lean | the terminal pair of the Euclidean descent | `2,0` | `∃ k : ℕ, IsLeast {…} k ∧ f^[k] (a, b) = (?1, ?2)` |
| 51.3 | Vieta Jumping Atoms | Lean | the other root by Vieta's sum | `3` | `IsLeast {v : ℤ \| v ^ 2 - S * v + P = 0 ∧ v ≠ r} ?1` |
| 51.3.1 | Second Root Algebra | Lean | the other root by Vieta's product | `2` | `∀ x : ℤ, x ^ 2 - S * x + P = 0 ↔ (x - r) * (x - ?1) = 0` |
| 51.3.2 | Vieta Integrality Gate | Lean | the integer roots, or none | `none` | `{x : ℤ \| x ^ 2 - S * x + P = 0} = ?1` (`∅` for none) |
| 51.3.3 | Vieta Positivity Gate | Lean | the smaller root | `1` | as 51.3 |
| 51.3.4 | Vieta Descent Step | Lean | one Vieta descent step | `5` | as 51.3 |
| 51.4 | Multiplicative Function Proofs | Lean | τ or σ of a coprime product m·n | `12` | `Nat.Coprime m n ∧ (Nat.divisors (m * n)).card = ?1` (or the divisor sum) |
| 51.5 | Pell and Recurrence Number Theory | Lean | one Pell composition step from the fundamental solution | `1921;248` | `(⟨x, y⟩ : Zsqrtd D) ^ 2 = ⟨?1, ?2⟩` |
| 51.5.1 | Pell Nonsquare Gate | Lean | the fundamental solution, or undefined | `undefined` | `pell_first`'s `IsLeast` over ℕ × ℕ, or the empty solution set |
| 51.5.2 | Pell Fundamental Seed | Lean | the fundamental solution | `55;6` | `IsLeast {(x, y) : ℕ × ℕ \| …} (?1, ?2)` |
| 51.5.3 | Pell Recurrence Step | Lean | the next solution from the seed and the current one | `119071;15372` | `(⟨x₀, y₀⟩ * ⟨x, y⟩ : Zsqrtd D) = ⟨?1, ?2⟩` |
| 51.5.4 | Pell Solution Ledger | Lean | the second Pell solution | `1921;248` | `IsLeast` over the solutions above the fundamental one |
| 51.6 | Number Theory Proof Assembly II | Lean | solve a system for the least positive x, then count the divisors of x | `3` | `∃ y : ℕ, IsLeast {x : ℕ \| 0 < x ∧ …} y ∧ (Nat.divisors y).card = ?1` |
| 52.1 | Sequence Limit Witnesses | Lean | the least N with \|a_n − L\| < ε from N on | `10` | `IsLeast {N : ℕ \| ∀ n : ℕ, N ≤ n → \|(L + c / (n + s) : ℝ) - L\| < 1 / e} ?1` |
| 52.2 | Monotone Bounded Convergence | none | the limit of (pn+q)/(rn+t) | `3/2` | §4 (copy; the reader gap is closed by W-READ2) |
| 52.3 | Epsilon Delta Linear Witnesses | Lean | the largest δ for f(x) = mx, or any | `3/5` | `IsGreatest {δ : ℝ \| 0 < δ ∧ ∀ x a : ℝ, …} ?1`, or every δ works |
| 52.4 | Continuity Classification | Lean | continuous, removable or jump | `continuous` | `f c = v → ContinuousAt f c`, the removable and jump forms |
| 52.5 | Supremum and Infimum Ledgers | Lean | the supremum or infimum of an interval, attained or not | `-4,approached` | `IsGreatest`/`IsLeast`, or `IsLUB`/`IsGLB` `∧ ?1 ∉ S` |
| 52.6 | Series Test Atoms | none | the ratio-test limit of c·pⁿ/rⁿ | `2/5` | §4 |
| 52.6.1 | Geometric Series Gate | Lean | Σ a·rⁿ, or diverges | `24` | `HasSum (fun n : ℕ => a * (p / q : ℝ) ^ n) ?1`, or `¬ Summable …` |
| 52.6.2 | Finite Geometric Sum | Lean | the first k terms of a·(1/d)ⁱ | `21/8` | `∑ i ∈ Finset.range k, a * (1 / d : ℚ) ^ i = ?1` |
| 52.6.3 | p-Series Threshold | none | decide convergence of Σ 1/n^p | `converges,p−1=3` | §4 |
| 52.6.4 | Comparison Series Gate | none | the comparison-test verdict | `converges` | §4 |

```coverage
stages: 50.1 50.2 50.2.1 50.2.2 50.2.3 50.2.4 50.3 50.3.1 50.3.2 50.3.3 50.3.4 50.4 50.5 50.6 51.1 51.2 51.2.1 51.2.2 51.2.3 51.2.4 51.3 51.3.1 51.3.2 51.3.3 51.3.4 51.4 51.5 51.5.1 51.5.2 51.5.3 51.5.4 51.6 52.1 52.2 52.3 52.4 52.5 52.6 52.6.1 52.6.2 52.6.3 52.6.4
stage | lane | tool | status | note
50.1 | rounded_closure_50_1 | lean | record | 5 answers, 115 instances, modal `1` 35%; leak 55/400 are small exponents equal to a question number (49 of them equal p, §5)
50.2 | rounded_closure_50_2 | lean | record | 6 answers, 39 instances, modal `2` 24%; a deprecated parent (it has sub-substages, `curriculum.stages._get_deprecated_stages`): admitted, but no schedule trains it
50.2.1 | rounded_closure_50_2_1 | lean | record | 7 answers, 65 instances, modal `undefined` 37%; `undefined` when gcd(a, n) > 1 (149/400, 70 of them a = 0)
50.2.2 | rounded_closure_50_2_2 | lean | record | 6 answers, 78 instances, modal `2` 24%; the instances of 50.2 with a claimed period (§8 B-10)
50.2.3 | rounded_closure_50_2_3 | lean | record | 5 answers, 39 instances, modal `1` 42%
50.2.3 | rounded_closure_50_2_3 | python | record | dual lane (W-API2, maintainer ruling 6): `subgroup_index(n1, n2)`; 400 draws, 5 answers, 39 instances, modal 42%
50.2.4 | rounded_closure_50_2_4 | lean | record | 6 answers, 27 instances, modal `3` 23%
50.3 | rounded_closure_50_3 | lean | record | degenerate: gcd(a, n) > 1, where the generator answers `no_theorem:gcd>1` although aᴱ mod n exists (75/400, §8 B-1); 19 answers, 319 instances, modal `1` 15%; leak 102/325 are residues equal to a (§5); a deprecated parent (it has sub-substages, `curriculum.stages._get_deprecated_stages`): admitted, but no schedule trains it
50.3.1 | rounded_closure_50_3_1 | lean | record | 18 answers, 378 instances, modal `1` 13%; leak 93/400 are residues equal to a (§5)
50.3.2 | rounded_closure_50_3_2 | lean | record | 22 answers, 353 instances, modal `1` 35%
50.3.3 | rounded_closure_50_3_3 | lean | none | the answer is p − 1, the `(p−1)` the question writes, on 400/400 draws: a copy (§4, §8 B-2)
50.3.4 | rounded_closure_50_3_4 | lean | none | the question does not say which period reduces E: the answer uses φ(n) on 400/400 draws and the order of a gives another answer on 159/400 (§4, §8 B-3)
50.4 | rounded_closure_50_4 | lean | none | the answer is the least root, a rule the question does not state; 302/400 draws have two or more roots (§4, §8 B-4)
50.5 | rounded_closure_50_5 | lean | none | the answer is the least root, a rule the question does not state; 291/400 draws have two or more roots (§4, §8 B-4)
50.6 | rounded_closure_50_6 | lean | record | 18 answers, only 9 instances (n ∈ {12, 18, 24, 36, 48, 60, 72, 90, 100}, §8 B-11), modal `6` 14%
51.1 | rounded_closure_51_1 | lean | record | degenerate: equal residues, whose least solution is the residue, a copy (45/400, §5); 76 answers, 317 instances, modal `none` 25%
51.2 | rounded_closure_51_2 | lean | record | 23 answers, 356 instances, modal `1` 33%; leak 56/400 are the draws where b divides a (§5); a deprecated parent (it has sub-substages, `curriculum.stages._get_deprecated_stages`): admitted, but no schedule trains it
51.2.1 | rounded_closure_51_2_1 | lean | record | 5 answers, 197 instances, modal `7` 50% (n uniform on 8..250, §8 B-12)
51.2.2 | rounded_closure_51_2_2 | lean | record | 5 answers, 369 instances, modal `3` 28%
51.2.3 | rounded_closure_51_2_3 | lean | record | 5 answers, 94 instances, modal `5` 21%
51.2.4 | rounded_closure_51_2_4 | lean | record | 23 answers, 356 instances, modal `1,0` 33%; the instances and answers of 51.2 with `,0` (§8 B-10)
51.3 | rounded_closure_51_3 | lean | record | 11 answers, 66 instances, modal `1` 30%; a deprecated parent (it has sub-substages, `curriculum.stages._get_deprecated_stages`): admitted, but no schedule trains it
51.3.1 | rounded_closure_51_3_1 | lean | record | 9 answers, 97 instances, modal `9` 13%; leak 35/400 are the double roots (§5)
51.3.2 | rounded_closure_51_3_2 | lean | record | 62 answers, 169 instances, modal `none` 36%
51.3.3 | rounded_closure_51_3_3 | lean | record | 13 answers, 90 instances, modal `1` 22%
51.3.4 | rounded_closure_51_3_4 | lean | record | 14 answers, 101 instances, modal `1` 17%
51.4 | rounded_closure_51_4 | lean | record | 28 answers, 24 instances, modal `6` 22%
51.4 | rounded_closure_51_4 | python | record | dual lane (W-API2, maintainer ruling 6): `tau_of_product` or `sigma_of_product` by the question's τ or σ; 400 draws, 28 answers, 24 (m, n) pairs (48 instances with τ or σ), modal 22%
51.5 | rounded_closure_51_5 | lean | record | 173 answers, 173 instances, modal 2%; the instances and answers of 51.5.4 (§8 B-10); a deprecated parent (it has sub-substages, `curriculum.stages._get_deprecated_stages`): admitted, but no schedule trains it
51.5.1 | rounded_closure_51_5_1 | lean | record | 168 answers, 193 instances, modal `undefined` 19%
51.5.2 | rounded_closure_51_5_2 | lean | record | 136 answers, 136 instances, modal 2%
51.5.3 | rounded_closure_51_5_3 | lean | record | 173 answers, 173 instances, modal 2%
51.5.4 | rounded_closure_51_5_4 | lean | record | 173 answers, 173 instances, modal 2%
51.6 | rounded_closure_51_6 | lean | record | the question names the least positive x since 2026-11-06 (W-GFIX39, §8 B-5); 8 answers, 158 instances, modal `2` 40% (the least solution is prime); 135/400 answers are a number the question writes (a one-digit τ equal to a residue or a modulus, a coincidence of small numbers)
52.1 | rounded_closure_52_1 | lean | record | 89 answers, 362 instances, modal 3%
52.2 | rounded_closure_52_2 | lean | none | copy: the answer is the two leading coefficients the question writes, `p/r` (or `p` when r = 1), on 400/400 draws (the generator draws gcd(p, r) = 1, so nothing is reduced; 47/400 write no coefficient for p = 1, where the answer writes the 1 the question elides), §8 B-6. The reader gap is closed: under `declare: prose=sequence` `e1` reads the sequence on 400/400 draws, and the op `rational_sequence_limit` kernel-checks all 400 (W-READ2, ignored/spec03/w-read2/dev/d1); the lane becomes a record when the generator stops the copy
52.3 | rounded_closure_52_3 | lean | record | degenerate: slope ±1, where the largest δ is ε, a copy (70/400, §5); 28 answers, 63 instances, modal `any` 15%
52.4 | rounded_closure_52_4 | lean | record | 3 answers, 197 instances, modal `jump` 36%
52.5 | rounded_closure_52_5 | lean | record | 37 answers, 76 instances, modal 5%; the value is an end of the interval on 400/400 draws, the status is computed (§5, §7)
52.6 | rounded_closure_52_6 | lean | none | the answer is the two bases the question writes, as a fraction, on 400/400 draws: a copy (§4, §8 B-7); also a deprecated parent that no schedule trains
52.6.1 | rounded_closure_52_6_1 | lean | record | 83 answers, 221 instances, modal `diverges` 26%
52.6.2 | rounded_closure_52_6_2 | lean | record | 35 answers, 36 instances, modal `21/4` 6%
52.6.3 | rounded_closure_52_6_3 | lean | none | the answer adds p − 1, which the question does not ask for (400/400 draws, §4, §8 B-8)
52.6.4 | rounded_closure_52_6_4 | lean | none | `inconclusive` is a property of the test, not of the series (120/400), 148/400 terms have a zero denominator, 12 instances (§4, §8 B-9)
```

Counts: 42 rows; 34 `record` (34 Lean, 0 Python), 0 `beside`, 8 `none` (0 reader gaps). The census numbers are over the draws of seeds 1-400 that the lane's predicates keep: distinct answers, distinct instances (the tuple of the question's numbers) and the share of the most common answer.

## 2. Tool

Bands 50-52 are in bands 31-84 (STYLE.md §6.1): a lane is `lean` when it
passes the probe, else `python`. Each lane is its own template group, so the
tool is per lane. Every lane that gets a record passed the Lean probe: its
statement forms were kernel-checked on the 3070 through
`scripts/trace_design/lean_check.sh` before the ops were written (probe files
`ignored/spec03/w-rc50/lean/p1.lean`-`p6.lean`). Two batches of the ops'
records for early seeds (`d1.lean`, `d3.lean`) failed on two proof texts (a
`rw … at t` the elaborator rejects, and the 52.6.1 `rw` of §6); both texts
were rewritten, and the AFTER admission kernel-checks every admitted record
of seeds 1-400. No lane is Python: the 9 `none` lanes are `none` because of their
questions (§4), which a Python program does not change.

The statements state the object of the question, not an arithmetic shadow:

- **Orders (50.2-50.2.4).** The order is the least v > 0 with aᵛ % n = 1
  (`IsLeast`, the witness and every smaller v decided by `decide +kernel`).
  When gcd(a, n) > 1 no power is 1: g = gcd(a, n) divides every aᵛ
  (`Dvd.dvd.pow`), so `omega` refutes aᵛ % n = 1 and the set is `∅`. The
  index of the subgroup a generates is stated in Mathlib's group
  (`Subgroup.zpowers` of the unit a of `ZMod n`, a binder with its defining
  equation `(a : ZMod n) = a₀`): Lagrange (`Subgroup.card_mul_index`),
  `Nat.card_zpowers`, the order by `orderOf_eq_iff` and
  `ZMod.card_units_eq_totient`. The power cycle is the image of
  `Finset.range n` under v ↦ aᵛ % n.
- **Residues (50.3-50.3.2).** The gated form of STYLE §5.6:
  `Nat.Coprime a n ∧ a ^ E % n = r` (Euler) and `Nat.Prime p ∧ a ^ E % p = r`
  (Fermat), decided.
- **Valuations (50.1).** `emultiplicity p (n : ℕ)`, the form of 16.19 and
  16.17 (`multiplicity`), and for the LTE question `emultiplicity p (aᵉ - bᵉ :
  ℕ)`, both conditions of `emultiplicity_eq_coe` decided. The op checks the
  premise of the lemma the question names (p an odd prime, p | a − b,
  p ∤ a, p ∤ b); it holds on 96/96 LTE draws.
- **Descents (51.2-51.2.4).** The map is written as a function and iterated
  (`(fun p : ℕ × ℕ => (p.2, p.1 % p.2))^[v] (a, b)`, `(fun x : ℕ => x /
  2)^[v] n`). A step count is the least v at which the descent halts
  (`IsLeast`, decided). The terminal entry and the terminal pair are the
  iterate at that least v, named inside `∃ k : ℕ, IsLeast {…} k ∧ …`; `u`
  needs only `IsLeast.unique`, not the gcd invariant.
- **Quadratics (51.3-51.3.4).** The other root is `vieta_second_root`'s
  `IsLeast` over the roots other than r where the other root is always below
  r (51.3, 51.3.3, 51.3.4: 400/400 draws each). 51.3.1 draws a second root
  above r (119/400) and a double root (35/400, `x²−4x+4=0, one root r1=2`),
  where the set of roots other than r is empty, so it states the factor theorem instead:
  `∀ x : ℤ, x ^ 2 - S * x + P = 0 ↔ (x - r) * (x - ?1) = 0` (`ring`). The
  integer roots of 51.3.2 are a set, `∅` when there is none (STYLE §5.6
  find-all; `read: none => set()`); a double root is the one-element set.
- **Pell (51.5-51.5.4).** A solution x + y√D is a unit of `Zsqrtd D`, so one
  composition step is a square and a recurrence step is a product, decided in
  the ring. The fundamental solution and the second solution are
  `lean_numtheory`'s `IsLeast` forms over ℕ × ℕ.
- **Analysis (52.1-52.6.2).** 52.1 is the least N over ℕ, the bound cleared
  by `div_lt_div_iff₀`. 52.3 binds f with its defining equation (it is used
  twice) and states the greatest δ (`IsGreatest`): |f x − f a| = |m|·|x − a|,
  and a larger δ fails at a = 0, x = ε/|m|. 52.4 states the one-sided limits
  as hypotheses over `nhdsWithin c (Set.Iio c)` and `Set.Ioi c`, and the
  value as the premise of the conclusion (`f c = v → …`), so every number of
  the question is in the statement and no signature hypothesis is unused (an
  unused one is a linter warning, a non-empty response, N-137). The other
  classes are refuted at the step function with the question's limits and
  value at 0. 52.5 states the interval as a set-builder and its end by
  `IsGreatest`/`IsLeast` (attained) or `IsLUB`/`IsGLB` and `∉` (approached,
  STYLE §5.6). 52.6.1 is `HasSum` (pinning form 4) or `¬ Summable`; 52.6.2 is
  the finite sum over ℚ.

There is no Python lane, so this file teaches no `sympy`, `math`,
`itertools` or `fractions` call. The ops' tests use `sympy` as the oracle
(`n_order`, `totient`, `multiplicity`, `solve_congruence`, `diop_DN`,
`continued_fraction`, `limit`, `Interval`, `summation`).

## 3. Tool records

**50.1.** Largest admitted record of seeds 1-400: seed 351, 150 trained tokens. Records: seeds 351, 1.

```lane
stage: 50.1
lane: rounded_closure_50_1
tool: lean
kind: value
type: int
hole-type: ℕ∞
op: search('by LTE', q) => power_difference_multiplicity(n1, n2, n3, n4, n5, n6, n7, n8, n9)
op: multiplicity(n1, n2)
```

```record
stage: 50.1
lane: rounded_closure_50_1
seed: 351
source: sampler
tool: lean
kind: value
tokens: 122
---
Task (valuations and LTE Gates): Compute v_7 of 11^3−4^3 by LTE. Inputs: p=7, a=11, b=4, n=3.
<|tool|>lean
import Mathlib
theorem t : emultiplicity 7 (11 ^ 3 - 4 ^ 3 : ℕ) = 1 := by
  exact emultiplicity_eq_coe.2 ⟨by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```
```record
stage: 50.1
lane: rounded_closure_50_1
seed: 1
source: sampler
tool: lean
kind: value
tokens: 92
---
Valuations and lte gates — Largest power of 2 dividing 8. With p=2, n=8.
<|tool|>lean
import Mathlib
theorem t : emultiplicity 2 (8 : ℕ) = 3 := by
  exact emultiplicity_eq_coe.2 ⟨by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

**50.2.** Largest admitted record of seeds 1-400: seed 17, 200 trained tokens. Records: seed 17.

```lane
stage: 50.2
lane: rounded_closure_50_2
tool: lean
kind: value
type: int
hole-type: ℕ
op: multiplicative_order(n1, n2, n3, n4)
```

```record
stage: 50.2
lane: rounded_closure_50_2
seed: 17
source: sampler
tool: lean
kind: value
tokens: 172
---
Task (orders Modulo n): Multiplicative order of 11 modulo 14. Inputs: a=11, n=14.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | 0 < v ∧ 11 ^ v % 14 = 1} 3 := by
  refine ⟨by decide +kernel, fun (v : ℕ) h1 => ?_⟩
  have h2 : ∀ v < 3, 0 < v → 11 ^ v % 14 ≠ 1 := by decide +kernel
  exact not_lt.1 fun h3 => h2 v h3 h1.1 h1.2
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

**50.2.1.** Largest admitted record of seeds 1-400: seed 56, 202 trained tokens. Records: seeds 56, 4.

```lane
stage: 50.2.1
lane: rounded_closure_50_2_1
tool: lean
kind: value verdict
type: int
hole-type: ℕ
type: undefined => label
op: multiplicative_order_or_undefined(n1, n2, n3, n4)
```

```record
stage: 50.2.1
lane: rounded_closure_50_2_1
seed: 56
source: sampler
tool: lean
kind: value
tokens: 174
---
Task (order Coprimality): Order of 13 modulo 18 (guard coprimality). Inputs: a=13, n=18.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | 0 < v ∧ 13 ^ v % 18 = 1} 3 := by
  refine ⟨by decide +kernel, fun (v : ℕ) h1 => ?_⟩
  have h2 : ∀ v < 3, 0 < v → 13 ^ v % 18 ≠ 1 := by decide +kernel
  exact not_lt.1 fun h3 => h2 v h3 h1.1 h1.2
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```
```record
stage: 50.2.1
lane: rounded_closure_50_2_1
seed: 4
source: sampler
tool: lean
kind: verdict
tokens: 158
---
Compute exactly. Order of 0 modulo 7 (guard coprimality). Values: a=0, n=7.
<|tool|>lean
import Mathlib
theorem t : {v : ℕ | 0 < v ∧ 0 ^ v % 7 = 1} = ∅ := by
  ext v
  simp only [Set.mem_setOf_eq, Set.mem_empty_iff_false, iff_false]
  rintro ⟨h1, h2⟩
  have h3 : 7 ∣ 0 ^ v := Dvd.dvd.pow (by norm_num) h1.ne'
  omega
<|/tool|>
<|A|>undefined<|/A|><|endoftext|>
```

**50.2.2.** Largest admitted record of seeds 1-400: seed 345, 235 trained tokens. Records: seed 345.

```lane
stage: 50.2.2
lane: rounded_closure_50_2_2
tool: lean
kind: value
type: int
hole-type: ℕ
op: order_against_claim(n1, n2, n3, n4, n5, n6)
```

```record
stage: 50.2.2
lane: rounded_closure_50_2_2
seed: 345
source: sampler
tool: lean
kind: value
tokens: 207
---
Work the exact case. Give the true order of 11 modulo 18 (claim 12). Setup: a=11, n=18, claimed order=12.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | 0 < v ∧ 11 ^ v % 18 = 1} 6 ∧ 11 ^ 12 % 18 = 1 := by
  refine ⟨⟨by decide +kernel, fun (v : ℕ) h1 => ?_⟩, by decide +kernel⟩
  have h2 : ∀ v < 6, 0 < v → 11 ^ v % 18 ≠ 1 := by decide +kernel
  exact not_lt.1 fun h3 => h2 v h3 h1.1 h1.2
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

**50.2.3.** Largest admitted record of seeds 1-400: seed 92, 254 trained tokens. Records: seed 92.

```lane
stage: 50.2.3
lane: rounded_closure_50_2_3
tool: lean
kind: value
type: int
hole-type: ℕ
op: zpowers_index(n1, n2, n3, n4)
```

```record
stage: 50.2.3
lane: rounded_closure_50_2_3
seed: 92
source: sampler
tool: lean
kind: value
tokens: 230
---
Task (order Divisibility): Index of the subgroup generated by 10 modulo 11. Inputs: a=10, n=11.
Use Lean.
<|tool|>lean
import Mathlib
theorem t (a : (ZMod 11)ˣ) (h1 : (a : ZMod 11) = 10) : (Subgroup.zpowers a).index = 5 := by
  have h2 : orderOf a = 2 := by
    rw [← orderOf_units, h1, orderOf_eq_iff (by norm_num)]
    decide +kernel
  have h3 := (Subgroup.zpowers a).card_mul_index
  rw [Nat.card_zpowers, h2, Nat.card_eq_fintype_card, ZMod.card_units_eq_totient] at h3
  have h4 : Nat.totient 11 = 10 := by decide +kernel
  omega
<|/tool|>
<|A|>5<|/A|><|endoftext|>
```

W-API2 (maintainer ruling 6, 2026-11-06) makes this lane dual. The Python op `subgroup_index` (`ops/numtheory_b.py`) prints φ(n) / ord_n(a): `sympy.totient(n) // sympy.n_order(a, n)`, the units counted by `math.gcd` over `sympy.n_order`, or φ(n) over the size of the set of powers of a mod n.

```lane
stage: 50.2.3
lane: rounded_closure_50_2_3
tool: python
type: int
op: subgroup_index(n1, n2)
```

```record
stage: 50.2.3
lane: rounded_closure_50_2_3
seed: 5
source: sampler
tool: python
kind: value
tokens: 80
---
Index of the subgroup generated by 9 modulo 14. Use the stated data: a=9, n=14.
Use Python.
<|tool|>python
import sympy
print(sympy.totient(14) // len({pow(9, k, 14) for k in range(14)}))
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

**50.2.4.** Largest admitted record of seeds 1-400: seed 17, 121 trained tokens. Records: seed 17.

```lane
stage: 50.2.4
lane: rounded_closure_50_2_4
tool: lean
kind: value
type: int
hole-type: ℕ
op: power_cycle_length(n1, n2, n3, n4)
```

```record
stage: 50.2.4
lane: rounded_closure_50_2_4
seed: 17
source: sampler
tool: lean
kind: value
tokens: 93
---
Task (order Cycle Ledger): Length of the power cycle of 11 modulo 14. Inputs: a=11, n=14.
<|tool|>lean
import Mathlib
theorem t : ((Finset.range 14).image fun v : ℕ => 11 ^ v % 14).card = 3 := by
  decide +kernel
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

**50.3.** Largest admitted record of seeds 1-400: seed 48, 129 trained tokens. Records: seed 48.

```lane
stage: 50.3
lane: rounded_closure_50_3
tool: lean
kind: value
type: int
hole-type: ℕ
op: coprime_power_residue(n1, n2, n3, n4, n5, n6)
degenerate: gcd(n[0], n[2]) > 1
```

```record
stage: 50.3
lane: rounded_closure_50_3
seed: 48
source: sampler
tool: lean
kind: value
tokens: 102
---
Task (euler Fermat Wilson Selection): Compute 10^149 mod 11 (route a power theorem). Inputs: a=10, E=149, n=11.
<|tool|>lean
import Mathlib
theorem t : Nat.Coprime 10 11 ∧ 10 ^ 149 % 11 = 10 := by
  decide +kernel
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

**50.3.1.** Largest admitted record of seeds 1-400: seed 71, 120 trained tokens. Records: seed 71.

```lane
stage: 50.3.1
lane: rounded_closure_50_3_1
tool: lean
kind: value
type: int
hole-type: ℕ
op: fermat_residue(n3, n1, n2)
```

```record
stage: 50.3.1
lane: rounded_closure_50_3_1
seed: 71
source: sampler
tool: lean
kind: value
tokens: 93
---
Task (fermat Prime Gate): Reduce 10^145 mod 13 by Fermat. Inputs: a=10, E=145, p=13.
<|tool|>lean
import Mathlib
theorem t : Nat.Prime 13 ∧ 10 ^ 145 % 13 = 10 := by
  decide +kernel
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

**50.3.2.** Largest admitted record of seeds 1-400: seed 365, 125 trained tokens. Records: seed 365.

```lane
stage: 50.3.2
lane: rounded_closure_50_3_2
tool: lean
kind: value
type: int
hole-type: ℕ
op: coprime_power_residue(n1, n2, n3, n4, n5, n6)
```

```record
stage: 50.3.2
lane: rounded_closure_50_3_2
seed: 365
source: sampler
tool: lean
kind: value
tokens: 98
---
Task (euler Phi Gate): Reduce 10^171 mod 21 by Euler. Inputs: a=10, E=171, n=21.
<|tool|>lean
import Mathlib
theorem t : Nat.Coprime 10 21 ∧ 10 ^ 171 % 21 = 13 := by
  decide +kernel
<|/tool|>
<|A|>13<|/A|><|endoftext|>
```

**50.6.** Largest admitted record of seeds 1-400: seed 17, 103 trained tokens. Records: seeds 17, 2, 1.

```lane
stage: 50.6
lane: rounded_closure_50_6
tool: lean
kind: value
type: int
hole-type: ℕ
op: search('φ', q) => totient_value(n1, n2)
op: search('τ', q) => divisor_count(n1, n2)
op: search('σ', q) => divisor_sum(n1, n2)
```

```record
stage: 50.6
lane: rounded_closure_50_6
seed: 17
source: sampler
tool: lean
kind: value
tokens: 77
---
Task (divisor Function Ledgers): Compute σ of 100 from its factorization. Inputs: n=100.
<|tool|>lean
import Mathlib
theorem t : ∑ d ∈ Nat.divisors 100, d = 217 := by
  decide +kernel
<|/tool|>
<|A|>217<|/A|><|endoftext|>
```
```record
stage: 50.6
lane: rounded_closure_50_6
seed: 2
source: sampler
tool: lean
kind: value
tokens: 63
---
Divisor Function Ledgers. Compute τ of 12 from its factorization. Given n=12.
<|tool|>lean
import Mathlib
theorem t : (Nat.divisors 12).card = 6 := by
  decide +kernel
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```
```record
stage: 50.6
lane: rounded_closure_50_6
seed: 1
source: sampler
tool: lean
kind: value
tokens: 60
---
Divisor Function Ledgers. Compute φ of 24 from its factorization. Given n=24.
<|tool|>lean
import Mathlib
theorem t : Nat.totient 24 = 8 := by
  decide +kernel
<|/tool|>
<|A|>8<|/A|><|endoftext|>
```

**51.1.** Largest admitted record of seeds 1-400: seed 92, 166 trained tokens. Records: seeds 92, 4.

```lane
stage: 51.1
lane: rounded_closure_51_1
tool: lean
kind: value verdict
type: int
hole-type: ℕ
type: none => label
op: least_crt_or_none(n1, n2, n3, n4)
degenerate: n[0] == n[2]
```

```record
stage: 51.1
lane: rounded_closure_51_1
seed: 92
source: sampler
tool: lean
kind: value
tokens: 139
---
Task (non-Coprime CRT Assembly): Smallest nonnegative simultaneous solution, or none. Inputs: x≡8 \pmod{9}, x≡14 \pmod{15}.
<|tool|>lean
import Mathlib
theorem t : IsLeast {x : ℕ | x % 9 = 8 ∧ x % 15 = 14} 44 := by
  refine ⟨by norm_num, ?_⟩
  intro x h1
  simp only [Set.mem_setOf_eq] at h1
  omega
<|/tool|>
<|A|>44<|/A|><|endoftext|>
```
```record
stage: 51.1
lane: rounded_closure_51_1
seed: 4
source: sampler
tool: lean
kind: verdict
tokens: 104
---
Work the exact case. Smallest nonnegative simultaneous solution, or none. Setup: x≡0 \pmod{6}, x≡7 \pmod{10}.
<|tool|>lean
import Mathlib
theorem t : ∀ x : ℕ, x % 6 = 0 ∧ x % 10 = 7 ↔ False := by
  intro x
  exact iff_false_intro (by omega)
<|/tool|>
<|A|>none<|/A|><|endoftext|>
```

**51.2.** Largest admitted record of seeds 1-400: seed 56, 323 trained tokens. Records: seed 56.

```lane
stage: 51.2
lane: rounded_closure_51_2
tool: lean
kind: value
type: int
hole-type: ℕ
op: euclid_terminal_entry(d1)
```

```record
stage: 51.2
lane: rounded_closure_51_2
seed: 56
source: sampler
tool: lean
kind: value
tokens: 296
---
Task (infinite Descent Atoms): Run the Euclidean descent to termination; report the terminal first entry. Inputs: start=(24,12), map=(a,b)→(b, a \bmod b).
<|tool|>lean
import Mathlib
theorem t : ∃ k : ℕ, IsLeast {v : ℕ | ((fun p : ℕ × ℕ => (p.2, p.1 % p.2))^[v] (24, 12)).2 = 0} k ∧ ((fun p : ℕ × ℕ => (p.2, p.1 % p.2))^[k] (24, 12)).1 = 12 := by
  refine ⟨1, ?_, by decide +kernel⟩
  refine ⟨by decide +kernel, fun (v : ℕ) h1 => ?_⟩
  have h2 : ∀ v < 1, ((fun p : ℕ × ℕ => (p.2, p.1 % p.2))^[v] (24, 12)).2 ≠ 0 := by decide +kernel
  exact not_lt.1 fun h3 => h2 v h3 h1
<|/tool|>
<|A|>12<|/A|><|endoftext|>
```

**51.2.1.** Largest admitted record of seeds 1-400: seed 5, 220 trained tokens. Records: seed 5.

```lane
stage: 51.2.1
lane: rounded_closure_51_2_1
tool: lean
kind: value
type: int
hole-type: ℕ
op: halving_steps(n1, n2, n3, n4)
```

```record
stage: 51.2.1
lane: rounded_closure_51_2_1
seed: 5
source: sampler
tool: lean
kind: value
tokens: 192
---
Task (scalar Descent Map): How many ⌊x/2⌋ steps reduce the start to 1? Inputs: start=167, map=x→⌊x/2⌋.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | (fun x : ℕ => x / 2)^[v] 167 = 1} 7 := by
  refine ⟨by decide +kernel, fun (v : ℕ) h1 => ?_⟩
  have h2 : ∀ v < 7, (fun x : ℕ => x / 2)^[v] 167 ≠ 1 := by decide +kernel
  exact not_lt.1 fun h3 => h2 v h3 h1
<|/tool|>
<|A|>7<|/A|><|endoftext|>
```

**51.2.2.** Largest admitted record of seeds 1-400: seed 6, 251 trained tokens. Records: seed 6.

```lane
stage: 51.2.2
lane: rounded_closure_51_2_2
tool: lean
kind: value
type: int
hole-type: ℕ
op: euclid_step_count(d1)
```

```record
stage: 51.2.2
lane: rounded_closure_51_2_2
seed: 6
source: sampler
tool: lean
kind: value
tokens: 223
---
Task (parity Descent Map): Count the division steps of the Euclidean descent. Inputs: start=(30,19), map=(a,b)→(b, a \bmod b).
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | ((fun p : ℕ × ℕ => (p.2, p.1 % p.2))^[v] (30, 19)).2 = 0} 6 := by
  refine ⟨by decide +kernel, fun (v : ℕ) h1 => ?_⟩
  have h2 : ∀ v < 6, ((fun p : ℕ × ℕ => (p.2, p.1 % p.2))^[v] (30, 19)).2 ≠ 0 := by decide +kernel
  exact not_lt.1 fun h3 => h2 v h3 h1
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

**51.2.3.** Largest admitted record of seeds 1-400: seed 307, 234 trained tokens. Records: seed 307.

```lane
stage: 51.2.3
lane: rounded_closure_51_2_3
tool: lean
kind: value
type: int
hole-type: ℕ
op: division_descent_depth(n1, n2, n3, n4, n5, n6)
```

```record
stage: 51.2.3
lane: rounded_closure_51_2_3
seed: 307
source: sampler
tool: lean
kind: value
tokens: 206
---
Task (valuation Descent Map): How many times does x→x/5 apply before 5∤x? Inputs: p=5, n=18750, map=x→x/5 while 5∣x.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | ¬ 5 ∣ (fun x : ℕ => x / 5)^[v] 18750} 5 := by
  refine ⟨by decide +kernel, fun (v : ℕ) h1 => ?_⟩
  have h2 : ∀ v < 5, 5 ∣ (fun x : ℕ => x / 5)^[v] 18750 := by decide +kernel
  exact not_lt.1 fun h3 => h1 (h2 v h3)
<|/tool|>
<|A|>5<|/A|><|endoftext|>
```

**51.2.4.** Largest admitted record of seeds 1-400: seed 56, 324 trained tokens. Records: seed 56.

```lane
stage: 51.2.4
lane: rounded_closure_51_2_4
tool: lean
kind: value
type: tuple
read: $0,$1 => ($0, $1)
hole-type: ℕ ; ℕ
op: euclid_terminal_pair(d1)
```

```record
stage: 51.2.4
lane: rounded_closure_51_2_4
seed: 56
source: sampler
tool: lean
kind: value
tokens: 299
---
Task (lexicographic Descent): Report the lex-minimal terminal pair of the descent. Inputs: start=(24,12), map=(a,b)→(b, a \bmod b).
<|tool|>lean
import Mathlib
theorem t : ∃ k : ℕ, IsLeast {v : ℕ | ((fun p : ℕ × ℕ => (p.2, p.1 % p.2))^[v] (24, 12)).2 = 0} k ∧ (fun p : ℕ × ℕ => (p.2, p.1 % p.2))^[k] (24, 12) = (12, 0) := by
  refine ⟨1, ?_, by decide +kernel⟩
  refine ⟨by decide +kernel, fun (v : ℕ) h1 => ?_⟩
  have h2 : ∀ v < 1, ((fun p : ℕ × ℕ => (p.2, p.1 % p.2))^[v] (24, 12)).2 ≠ 0 := by decide +kernel
  exact not_lt.1 fun h3 => h2 v h3 h1
<|/tool|>
<|A|>12,0<|/A|><|endoftext|>
```

**51.3.** Largest admitted record of seeds 1-400: seed 307, 217 trained tokens. Records: seed 307.

```lane
stage: 51.3
lane: rounded_closure_51_3
tool: lean
kind: value
type: int
hole-type: ℤ
op: vieta_second_root(n1, n2, n4)
```

```record
stage: 51.3
lane: rounded_closure_51_3
seed: 307
source: sampler
tool: lean
kind: value
tokens: 189
---
Task (vieta Jumping Atoms): Find the other root by Vieta's sum relation. Inputs: x²−21x+108=0, one root r1=12.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℤ | v ^ 2 - 21 * v + 108 = 0 ∧ v ≠ 12} 9 := by
  refine ⟨by norm_num, ?_⟩
  rintro v ⟨h1, h2⟩
  have h3 : (v - 9) * (v - 12) = 0 := by linear_combination h1
  rcases mul_eq_zero.1 h3 with h4 | h4 <;> omega
<|/tool|>
<|A|>9<|/A|><|endoftext|>
```

**51.3.1.** Largest admitted record of seeds 1-400: seed 307, 177 trained tokens. Records: seed 307.

```lane
stage: 51.3.1
lane: rounded_closure_51_3_1
tool: lean
kind: value
type: int
hole-type: ℤ
op: vieta_cofactor_root(n1, n2, n3, n4)
```

```record
stage: 51.3.1
lane: rounded_closure_51_3_1
seed: 307
source: sampler
tool: lean
kind: value
tokens: 149
---
Task (second Root Algebra): Find the other root by Vieta's product relation. Inputs: x²−21x+108=0, one root r1=12.
<|tool|>lean
import Mathlib
theorem t : ∀ x : ℤ, x ^ 2 - 21 * x + 108 = 0 ↔ (x - 12) * (x - 9) = 0 := by
  intro x
  rw [show x ^ 2 - 21 * x + 108 = (x - 12) * (x - 9) by ring]
<|/tool|>
<|A|>9<|/A|><|endoftext|>
```

**51.3.2.** Largest admitted record of seeds 1-400: seed 29, 235 trained tokens. Records: seeds 29, 5, 1.

```lane
stage: 51.3.2
lane: rounded_closure_51_3_2
tool: lean
kind: value
type: set
read: none => set()
read: $0,$1 => {$0, $1}
hole-type: Set ℤ
op: monic_integer_roots(n1, n2, n3)
```

```record
stage: 51.3.2
lane: rounded_closure_51_3_2
seed: 29
source: sampler
tool: lean
kind: value
tokens: 210
---
Task (vieta Integrality Gate): Give the integer roots, or none. Inputs: x²−11x+10=0.
<|tool|>lean
import Mathlib
theorem t : {x : ℤ | x ^ 2 - 11 * x + 10 = 0} = {1, 10} := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h1
    have h2 : (x - 1) * (x - 10) = 0 := by linear_combination h1
    rcases mul_eq_zero.1 h2 with h3 | h3
    · left; linarith
    · right; linarith
  · rintro (rfl | rfl) <;> norm_num
<|/tool|>
<|A|>1,10<|/A|><|endoftext|>
```
```record
stage: 51.3.2
lane: rounded_closure_51_3_2
seed: 5
source: sampler
tool: lean
kind: value
tokens: 171
---
Give the integer roots, or none. Data: x²−12x+36=0.
<|tool|>lean
import Mathlib
theorem t : {x : ℤ | x ^ 2 - 12 * x + 36 = 0} = {6} := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor
  · intro h1
    have h2 : (x - 6) * (x - 6) = 0 := by linear_combination h1
    rcases mul_eq_zero.1 h2 with h3 | h3 <;> linarith
  · rintro rfl
    norm_num
<|/tool|>
<|A|>6,6<|/A|><|endoftext|>
```
```record
stage: 51.3.2
lane: rounded_closure_51_3_2
seed: 1
source: sampler
tool: lean
kind: value
tokens: 152
---
Task (vieta Integrality Gate): Give the integer roots, or none. Inputs: x²−5x+2=0.
<|tool|>lean
import Mathlib
theorem t : {x : ℤ | x ^ 2 - 5 * x + 2 = 0} = ∅ := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_empty_iff_false, iff_false]
  intro h1
  have h2 : 0 < x := by nlinarith
  have h3 : x < 5 := by nlinarith
  interval_cases x <;> omega
<|/tool|>
<|A|>none<|/A|><|endoftext|>
```

**51.3.3.** Largest admitted record of seeds 1-400: seed 116, 218 trained tokens. Records: seed 116.

```lane
stage: 51.3.3
lane: rounded_closure_51_3_3
tool: lean
kind: value
type: int
hole-type: ℤ
op: vieta_second_root(n1, n2, n4)
```

```record
stage: 51.3.3
lane: rounded_closure_51_3_3
seed: 116
source: sampler
tool: lean
kind: value
tokens: 191
---
Task (vieta Positivity Gate): Give the smaller (descent) root and confirm positivity. Inputs: x²−24x+140=0, root r1=14.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℤ | v ^ 2 - 24 * v + 140 = 0 ∧ v ≠ 14} 10 := by
  refine ⟨by norm_num, ?_⟩
  rintro v ⟨h1, h2⟩
  have h3 : (v - 10) * (v - 14) = 0 := by linear_combination h1
  rcases mul_eq_zero.1 h3 with h4 | h4 <;> omega
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

**51.3.4.** Largest admitted record of seeds 1-400: seed 112, 216 trained tokens. Records: seed 112.

```lane
stage: 51.3.4
lane: rounded_closure_51_3_4
tool: lean
kind: value
type: int
hole-type: ℤ
op: vieta_second_root(n1, n2, n4)
```

```record
stage: 51.3.4
lane: rounded_closure_51_3_4
seed: 112
source: sampler
tool: lean
kind: value
tokens: 189
---
Task (vieta Descent Step): Apply one Vieta descent step from the current root. Inputs: x²−21x+110=0, current root 11.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℤ | v ^ 2 - 21 * v + 110 = 0 ∧ v ≠ 11} 10 := by
  refine ⟨by norm_num, ?_⟩
  rintro v ⟨h1, h2⟩
  have h3 : (v - 10) * (v - 11) = 0 := by linear_combination h1
  rcases mul_eq_zero.1 h3 with h4 | h4 <;> omega
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

**51.4.** Largest admitted record of seeds 1-400: seed 9, 129 trained tokens. Records: seeds 9, 1.

```lane
stage: 51.4
lane: rounded_closure_51_4
tool: lean
kind: value
type: int
hole-type: ℕ
op: search('τ', q) => coprime_divisor_count(n1, n2)
op: search('σ', q) => coprime_divisor_sum(n1, n2)
```

```record
stage: 51.4
lane: rounded_closure_51_4
seed: 9
source: sampler
tool: lean
kind: value
tokens: 108
---
Task (multiplicative Function Proofs): Compute σ of the coprime product m·n. Inputs: m=25, n=49 (coprime).
Use Lean.
<|tool|>lean
import Mathlib
theorem t : Nat.Coprime 25 49 ∧ ∑ d ∈ Nat.divisors (25 * 49), d = 1767 := by
  decide +kernel
<|/tool|>
<|A|>1767<|/A|><|endoftext|>
```
```record
stage: 51.4
lane: rounded_closure_51_4
seed: 3
source: sampler
tool: lean
kind: value
tokens: 91
---
Compute τ of the coprime product m·n. Use the stated data: m=8, n=49 (coprime).
Use Lean.
<|tool|>lean
import Mathlib
theorem t : Nat.Coprime 8 49 ∧ (Nat.divisors (8 * 49)).card = 12 := by
  decide +kernel
<|/tool|>
<|A|>12<|/A|><|endoftext|>
```

W-API2 (ruling 6): the Python half prints `sympy.divisor_count(m * n)` or `len(sympy.divisors(m * n))` for τ, `sympy.divisor_sigma(m * n)` or `sum(sympy.divisors(m * n))` for σ. It never splits m n into m and n: the multiplicativity the question names is the method, and the program checks the definition (STYLE §4.3).

```lane
stage: 51.4
lane: rounded_closure_51_4
tool: python
type: int
op: search('τ', q) => tau_of_product(n1, n2)
op: search('σ', q) => sigma_of_product(n1, n2)
```

```record
stage: 51.4
lane: rounded_closure_51_4
seed: 1
source: sampler
tool: python
kind: value
tokens: 73
---
Task (multiplicative Function Proofs): Compute τ of the coprime product m·n. Inputs: m=8, n=49 (coprime).
Use Python.
<|tool|>python
import sympy
print(len(sympy.divisors(8 * 49)))
<|/tool|>
<|A|>12<|/A|><|endoftext|>
```

```record
stage: 51.4
lane: rounded_closure_51_4
seed: 6
source: sampler
tool: python
kind: value
tokens: 74
---
Task (multiplicative Function Proofs): Compute σ of the coprime product m·n. Inputs: m=27, n=5 (coprime).
Use Python.
<|tool|>python
import sympy
print(sum(sympy.divisors(27 * 5)))
<|/tool|>
<|A|>240<|/A|><|endoftext|>
```

**51.5.** Largest admitted record of seeds 1-400: seed 116, 139 trained tokens. Records: seed 116.

```lane
stage: 51.5
lane: rounded_closure_51_5
tool: lean
kind: value
type: tuple
read: $0;$1 => ($0, $1)
hole-type: ℤ ; ℤ
op: pell_square_step(n1, d1)
```

```record
stage: 51.5
lane: rounded_closure_51_5
seed: 116
source: sampler
tool: lean
kind: value
tokens: 121
---
Task (pell and Recurrence Number Theory): Apply one Pell composition step to the fundamental solution. Inputs: D=895, fundamental=(359,12).
<|tool|>lean
import Mathlib
theorem t : (⟨359, 12⟩ : Zsqrtd 895) ^ 2 = ⟨257761, 8616⟩ := by
  decide +kernel
<|/tool|>
<|A|>257761;8616<|/A|><|endoftext|>
```

**51.5.1.** Largest admitted record of seeds 1-400: seed 125, 278 trained tokens. Records: seeds 125, 1.

```lane
stage: 51.5.1
lane: rounded_closure_51_5_1
tool: lean
kind: value verdict
type: tuple
read: $0;$1 => ($0, $1)
hole-type: ℕ ; ℕ
type: undefined => label
op: pell_first_or_undefined(n1, n2, n3)
```

```record
stage: 51.5.1
lane: rounded_closure_51_5_1
seed: 125
source: sampler
tool: lean
kind: value
tokens: 255
---
Task (pell Nonsquare Gate): Fundamental solution of x²−112y²=1, or undefined. Inputs: D=112.
<|tool|>lean
import Mathlib
theorem t : IsLeast {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = 112 * y ^ 2 + 1} (127, 12) := by
  refine ⟨by norm_num, ?_⟩
  rintro ⟨x, y⟩ ⟨h1, h2⟩
  have h3 : ∀ k < 12, 0 < k → ¬ IsSquare (112 * k ^ 2 + 1) := by decide +kernel
  have h4 : 12 ≤ y := not_lt.1 fun h5 => h3 y h5 h1 ⟨x, h2.symm.trans (sq x)⟩
  exact ⟨by nlinarith, h4⟩
<|/tool|>
<|A|>127;12<|/A|><|endoftext|>
```
```record
stage: 51.5.1
lane: rounded_closure_51_5_1
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 156
---
Pell Nonsquare Gate. Fundamental solution of x²−841y²=1, or undefined. Given D=841.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = 841 * y ^ 2 + 1} = ∅ := by
  ext ⟨x, y⟩
  constructor
  · rintro ⟨h1, h2⟩
    have h3 : 29 * y < x := by nlinarith
    nlinarith
  · intro h4
    aesop
<|/tool|>
<|A|>undefined<|/A|><|endoftext|>
```

**51.5.2.** Largest admitted record of seeds 1-400: seed 112, 285 trained tokens. Records: seed 112.

```lane
stage: 51.5.2
lane: rounded_closure_51_5_2
tool: lean
kind: value
type: tuple
read: $0;$1 => ($0, $1)
hole-type: ℕ ; ℕ
op: pell_fundamental_solution(n1)
```

```record
stage: 51.5.2
lane: rounded_closure_51_5_2
seed: 112
source: sampler
tool: lean
kind: value
tokens: 261
---
Task (pell Fundamental Seed): Find the fundamental solution of x²−770y²=1 by search. Inputs: D=770, equation x²−770y²=1.
<|tool|>lean
import Mathlib
theorem t : IsLeast {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = 770 * y ^ 2 + 1} (111, 4) := by
  refine ⟨by norm_num, ?_⟩
  rintro ⟨x, y⟩ ⟨h1, h2⟩
  have h3 : ∀ k < 4, 0 < k → ¬ IsSquare (770 * k ^ 2 + 1) := by decide +kernel
  have h4 : 4 ≤ y := not_lt.1 fun h5 => h3 y h5 h1 ⟨x, h2.symm.trans (sq x)⟩
  exact ⟨by nlinarith, h4⟩
<|/tool|>
<|A|>111;4<|/A|><|endoftext|>
```

**51.5.3.** Largest admitted record of seeds 1-400: seed 116, 172 trained tokens. Records: seed 116.

```lane
stage: 51.5.3
lane: rounded_closure_51_5_3
tool: lean
kind: value
type: tuple
read: $0;$1 => ($0, $1)
hole-type: ℤ ; ℤ
op: pell_compose(n1, d1, d2)
```

```record
stage: 51.5.3
lane: rounded_closure_51_5_3
seed: 116
source: sampler
tool: lean
kind: value
tokens: 160
---
Task (pell Recurrence Step): Advance the current Pell solution one recurrence step. Inputs: D=895, seed=(359,12), current=(257761,8616).
<|tool|>lean
import Mathlib
theorem t : (⟨359, 12⟩ * ⟨257761, 8616⟩ : Zsqrtd 895) = ⟨185072039, 6186276⟩ := by
  decide +kernel
<|/tool|>
<|A|>185072039;6186276<|/A|><|endoftext|>
```

**51.5.4.** Largest admitted record of seeds 1-400: seed 116, 418 trained tokens. Records: seed 116.

```lane
stage: 51.5.4
lane: rounded_closure_51_5_4
tool: lean
kind: value
type: tuple
read: $0;$1 => ($0, $1)
hole-type: ℕ ; ℕ
op: pell_next(n2, n3, n1)
```

```record
stage: 51.5.4
lane: rounded_closure_51_5_4
seed: 116
source: sampler
tool: lean
kind: value
tokens: 400
---
Task (pell Solution Ledger): List the second Pell solution. Inputs: D=895, fundamental=(359,12).
<|tool|>lean
import Mathlib
theorem t : IsLeast {(x, y) : ℕ × ℕ | 359 < x ∧ 12 < y ∧ x ^ 2 = 895 * y ^ 2 + 1} (257761, 8616) := by
  refine ⟨by norm_num, ?_⟩
  rintro ⟨x, y⟩ ⟨h1, h2, h3⟩
  have h4 : ∀ k < 12, 0 < k → ¬ IsSquare (895 * k ^ 2 + 1) := by decide +kernel
  have h5 : 8616 ≤ y := by
    by_contra h6
    have h7 : 12 * x < 359 * y := by nlinarith
    have h8 : 895 * 12 * y < 359 * x := by nlinarith
    have h9 : 359 * y < 12 * x + 12 := by nlinarith
    exact h4 (359 * y - 12 * x) (by omega) (by omega) ⟨359 * x - 895 * 12 * y, by zify [h7.le, h8.le] at h3 ⊢; linear_combination -h3⟩
  exact ⟨by nlinarith, h5⟩
<|/tool|>
<|A|>257761;8616<|/A|><|endoftext|>
```

**51.6.** Largest admitted record of seeds 1-400: seed 33, 181 trained tokens. Records: seeds 1, 33. (W-GFIX39, 2026-11-06.) The question now names the member of the
solution class, "Solve the system for the least positive x, then count the
divisors of x" (§8 B-5, fixed in the generator). The statement binds that
member with `IsLeast` inside an existential and puts τ of it in the hole:
`∃ y : ℕ, IsLeast {x : ℕ | 0 < x ∧ x % m₁ = r₁ ∧ x % m₂ = r₂} y ∧
(Nat.divisors y).card = ?1`. The proof names the member (`norm_num` for its
membership, `omega` for leastness) and `decide +kernel` counts the divisors; `u`
uses `IsLeast.unique`, so a second value would need a second least member.
The op `crt_least_positive_divisor_count` (`ops/lean_closure_c.py`) refuses a
system with no solution and moduli whose lcm passes 10⁴.

```lane
stage: 51.6
lane: rounded_closure_51_6
tool: lean
kind: value
type: int
hole-type: ℕ
op: crt_least_positive_divisor_count(n1, n2, n3, n4)
```

```record
stage: 51.6
lane: rounded_closure_51_6
seed: 1
source: sampler
tool: lean
kind: value
tokens: 176
---
Number Theory Proof Assembly II. Solve the system for the least positive x, then count the divisors of x. Given x≡0 \pmod{4}, x≡4 \pmod{15}.
<|tool|>lean
import Mathlib
theorem t : ∃ y : ℕ, IsLeast {x : ℕ | 0 < x ∧ x % 4 = 0 ∧ x % 15 = 4} y ∧ (Nat.divisors y).card = 3 := by
  refine ⟨4, ⟨by norm_num, ?_⟩, by decide +kernel⟩
  intro y h1
  simp only [Set.mem_setOf_eq] at h1
  omega
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```
```record
stage: 51.6
lane: rounded_closure_51_6
seed: 33
source: sampler
tool: lean
kind: value
tokens: 183
---
Task (number Theory Proof Assembly II): Solve the system for the least positive x, then count the divisors of x. Inputs: x≡1 \pmod{4}, x≡13 \pmod{15}.
<|tool|>lean
import Mathlib
theorem t : ∃ y : ℕ, IsLeast {x : ℕ | 0 < x ∧ x % 4 = 1 ∧ x % 15 = 13} y ∧ (Nat.divisors y).card = 2 := by
  refine ⟨13, ⟨by norm_num, ?_⟩, by decide +kernel⟩
  intro y h1
  simp only [Set.mem_setOf_eq] at h1
  omega
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

**52.1.** Largest admitted record of seeds 1-400: seed 79, 341 trained tokens. Records: seed 79.

```lane
stage: 52.1
lane: rounded_closure_52_1
tool: lean
kind: value
type: int
hole-type: ℕ
op: least_epsilon_index(n1, n2, n3, n4, n5)
```

```record
stage: 52.1
lane: rounded_closure_52_1
seed: 79
source: sampler
tool: lean
kind: value
tokens: 315
---
Work the exact case. Give the least N with |a_n−L| below ε for all n≥N. Setup: a_n=2+9/(n+3), ε=1/12.
<|tool|>lean
import Mathlib
theorem t : IsLeast {N : ℕ | ∀ n : ℕ, N ≤ n → |(2 + 9 / (n + 3) : ℝ) - 2| < 1 / 12} 106 := by
  constructor
  · intro n h1
    have h2 : (106 : ℝ) ≤ n := by exact_mod_cast h1
    rw [add_sub_cancel_left, abs_of_pos (by positivity), div_lt_div_iff₀ (by positivity) (by norm_num)]
    linarith
  · intro N h1
    refine not_lt.1 fun h2 => ?_
    have h3 := h1 N le_rfl
    have h4 : (N : ℝ) ≤ 105 := by exact_mod_cast (by omega : N ≤ 105)
    rw [add_sub_cancel_left, abs_of_pos (by positivity), div_lt_div_iff₀ (by positivity) (by norm_num)] at h3
    linarith
<|/tool|>
<|A|>106<|/A|><|endoftext|>
```

**52.3.** Largest admitted record of seeds 1-400: seed 1, 324 trained tokens. Records: seeds 1, 2.

```lane
stage: 52.3
lane: rounded_closure_52_3
tool: lean
kind: value verdict
type: rational
hole-type: ℝ
type: any => label
op: linear_delta_or_any(n1, n2)
degenerate: abs(n[0]) == 1
```

```record
stage: 52.3
lane: rounded_closure_52_3
seed: 1
source: sampler
tool: lean
kind: value
tokens: 298
---
Task (epsilon Delta Linear Witnesses): Give the largest δ forcing |f(x)−f(a)|<ε, or any. Inputs: f(x)=−5x, ε=3.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => -5 * x) : IsGreatest {δ : ℝ | 0 < δ ∧ ∀ x a : ℝ, |x - a| < δ → |f x - f a| < 3} (3 / 5) := by
  subst h1
  refine ⟨⟨by norm_num, fun (x a : ℝ) h2 => ?_⟩, fun (δ : ℝ) h2 => ?_⟩
  · rw [show -5 * x - -5 * a = -5 * (x - a) by ring, abs_mul]
    norm_num
    linarith
  · refine not_lt.1 fun h3 => ?_
    have h4 := h2.2 (3 / 5) 0 (by rw [sub_zero, abs_of_pos (by norm_num)]; exact h3)
    norm_num at h4
<|/tool|>
<|A|>3/5<|/A|><|endoftext|>
```
```record
stage: 52.3
lane: rounded_closure_52_3
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 145
---
Give the largest δ forcing |f(x)−f(a)|<ε, or any. Use the stated data: f(x)=0x, ε=1.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 0 * x) : ∀ δ : ℝ, 0 < δ → ∀ x a : ℝ, |x - a| < δ → |f x - f a| < 1 := by
  subst h1
  intro δ h2 x a h3
  norm_num
<|/tool|>
<|A|>any<|/A|><|endoftext|>
```

**52.4.** Largest admitted record of seeds 1-400: seed 209, 317 trained tokens. Records: seeds 209, 1, 2.

```lane
stage: 52.4
lane: rounded_closure_52_4
tool: lean
kind: verdict
type: continuous => label
type: removable => label
type: jump => label
op: continuity_class(n1, n2, n3)
```

```record
stage: 52.4
lane: rounded_closure_52_4
seed: 209
source: sampler
tool: lean
kind: verdict
tokens: 290
---
Task (continuity Classification): Classify the point: continuous, removable, or jump. Inputs: lim⁻=8, lim⁺=8, f(c)=10.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (c : ℝ) (h1 : Filter.Tendsto f (nhdsWithin c (Set.Iio c)) (nhds 8)) (h2 : Filter.Tendsto f (nhdsWithin c (Set.Ioi c)) (nhds 8)) : f c = 10 → Filter.Tendsto f (nhdsWithin c {c}ᶜ) (nhds 8) ∧ ¬ ContinuousAt f c := by
  intro h3
  refine ⟨?_, fun h4 => ?_⟩
  · rw [← nhdsLT_sup_nhdsGT]
    exact h1.sup h2
  · have h5 := tendsto_nhds_unique (h4.tendsto.mono_left nhdsWithin_le_nhds) h1
    rw [h3] at h5
    norm_num at h5
<|/tool|>
<|A|>removable<|/A|><|endoftext|>
```
```record
stage: 52.4
lane: rounded_closure_52_4
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 191
---
Continuity Classification. Classify the point: continuous, removable, or jump. Given lim⁻=2, lim⁺=2, f(c)=2.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (c : ℝ) (h1 : Filter.Tendsto f (nhdsWithin c (Set.Iio c)) (nhds 2)) (h2 : Filter.Tendsto f (nhdsWithin c (Set.Ioi c)) (nhds 2)) : f c = 2 → ContinuousAt f c := by
  intro h3
  rw [continuousAt_iff_continuous_left'_right', ContinuousWithinAt, ContinuousWithinAt, h3]
  exact ⟨h1, h2⟩
<|/tool|>
<|A|>continuous<|/A|><|endoftext|>
```
```record
stage: 52.4
lane: rounded_closure_52_4
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 272
---
Task (continuity Classification): Classify the point: continuous, removable, or jump. Inputs: lim⁻=0, lim⁺=−1, f(c)=2.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (c : ℝ) (h1 : Filter.Tendsto f (nhdsWithin c (Set.Iio c)) (nhds 0)) (h2 : Filter.Tendsto f (nhdsWithin c (Set.Ioi c)) (nhds (-1))) : f c = 2 → ¬ ∃ L : ℝ, Filter.Tendsto f (nhdsWithin c {c}ᶜ) (nhds L) := by
  rintro _ ⟨L, h3⟩
  rw [← nhdsLT_sup_nhdsGT, Filter.tendsto_sup] at h3
  have h4 := tendsto_nhds_unique h3.1 h1
  have h5 := tendsto_nhds_unique h3.2 h2
  linarith
<|/tool|>
<|A|>jump<|/A|><|endoftext|>
```

**52.5.** Largest admitted record of seeds 1-400: seed 67, 156 trained tokens. Records: seeds 67, 2, 5, 4.

```lane
stage: 52.5
lane: rounded_closure_52_5
tool: lean
kind: value verdict
type: int
hole-type: ℝ
type: $0,attained => pattern
type: $0,approached => pattern
op: search('the supremum of S', q) and not search(r'S=\[', q) and not search(r'\]', q) => interval_sup_oo(n1, n2)
op: search('the supremum of S', q) and not search(r'S=\[', q) and search(r'\]', q) => interval_sup_oc(n1, n2)
op: search('the supremum of S', q) and search(r'S=\[', q) and not search(r'\]', q) => interval_sup_co(n1, n2)
op: search('the supremum of S', q) and search(r'S=\[', q) and search(r'\]', q) => interval_sup_cc(n1, n2)
op: search('the infimum of S', q) and not search(r'S=\[', q) and not search(r'\]', q) => interval_inf_oo(n1, n2)
op: search('the infimum of S', q) and not search(r'S=\[', q) and search(r'\]', q) => interval_inf_oc(n1, n2)
op: search('the infimum of S', q) and search(r'S=\[', q) and not search(r'\]', q) => interval_inf_co(n1, n2)
op: search('the infimum of S', q) and search(r'S=\[', q) and search(r'\]', q) => interval_inf_cc(n1, n2)
```

```record
stage: 52.5
lane: rounded_closure_52_5
seed: 67
source: sampler
tool: lean
kind: value
tokens: 132
---
Task (supremum and Infimum Ledgers): Give the infimum of S and whether it is attained. Inputs: S=(−5,−3).
<|tool|>lean
import Mathlib
theorem t : IsGLB {v : ℝ | -5 < v ∧ v < -3} (-5) ∧ -5 ∉ {v : ℝ | -5 < v ∧ v < -3} := by
  exact ⟨isGLB_Ioo (by norm_num), by norm_num⟩
<|/tool|>
<|A|>−5,approached<|/A|><|endoftext|>
```
```record
stage: 52.5
lane: rounded_closure_52_5
seed: 2
source: sampler
tool: lean
kind: value
tokens: 123
---
Task (supremum and Infimum Ledgers): Give the infimum of S and whether it is attained. Inputs: S=[−6,−4).
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | -6 ≤ v ∧ v < -4} (-6) := by
  exact ⟨⟨le_rfl, by norm_num⟩, fun (v : ℝ) h1 => h1.1⟩
<|/tool|>
<|A|>−6,attained<|/A|><|endoftext|>
```
```record
stage: 52.5
lane: rounded_closure_52_5
seed: 5
source: sampler
tool: lean
kind: value
tokens: 125
---
Supremum and infimum ledgers — Give the supremum of S and whether it is attained. With S=(3,7).
<|tool|>lean
import Mathlib
theorem t : IsLUB {v : ℝ | 3 < v ∧ v < 7} 7 ∧ 7 ∉ {v : ℝ | 3 < v ∧ v < 7} := by
  exact ⟨isLUB_Ioo (by norm_num), by norm_num⟩
<|/tool|>
<|A|>7,approached<|/A|><|endoftext|>
```
```record
stage: 52.5
lane: rounded_closure_52_5
seed: 4
source: sampler
tool: lean
kind: value
tokens: 117
---
Supremum and Infimum Ledgers. Give the supremum of S and whether it is attained. Given S=[−3,1].
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℝ | -3 ≤ v ∧ v ≤ 1} 1 := by
  exact ⟨⟨by norm_num, le_rfl⟩, fun (v : ℝ) h1 => h1.2⟩
<|/tool|>
<|A|>1,attained<|/A|><|endoftext|>
```

**52.6.1.** Largest admitted record of seeds 1-400: seed 45, 202 trained tokens. Records: seeds 45, 2.

```lane
stage: 52.6.1
lane: rounded_closure_52_6_1
tool: lean
kind: value verdict
type: rational
hole-type: ℝ
type: diverges => label
op: geometric_sum_or_diverges(n1, n2, n3)
```

```record
stage: 52.6.1
lane: rounded_closure_52_6_1
seed: 45
source: sampler
tool: lean
kind: value
tokens: 177
---
Task (geometric Series Gate): Sum the infinite geometric series, or state diverges. Inputs: a=5, r=1/4.
<|tool|>lean
import Mathlib
theorem t : HasSum (fun n : ℕ => 5 * (1 / 4 : ℝ) ^ n) (20 / 3) := by
  have h1 := (hasSum_geometric_of_lt_one (by norm_num : (0 : ℝ) ≤ 1 / 4) (by norm_num)).mul_left 5
  rwa [show (5 : ℝ) * (1 - 1 / 4)⁻¹ = 20 / 3 by norm_num] at h1
<|/tool|>
<|A|>20/3<|/A|><|endoftext|>
```
```record
stage: 52.6.1
lane: rounded_closure_52_6_1
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 132
---
Task (geometric Series Gate): Sum the infinite geometric series, or state diverges. Inputs: a=1, r=5/4.
<|tool|>lean
import Mathlib
theorem t : ¬ Summable (fun n : ℕ => 1 * (5 / 4 : ℝ) ^ n) := by
  rw [summable_mul_left_iff (by norm_num), summable_geometric_iff_norm_lt_one, Real.norm_eq_abs]
  norm_num [abs_div]
<|/tool|>
<|A|>diverges<|/A|><|endoftext|>
```

**52.6.2.** Largest admitted record of seeds 1-400: seed 135, 140 trained tokens. Records: seed 135.

```lane
stage: 52.6.2
lane: rounded_closure_52_6_2
tool: lean
kind: value
type: rational
hole-type: ℚ
op: finite_geometric_sum(n1, n2, n3, n4)
```

```record
stage: 52.6.2
lane: rounded_closure_52_6_2
seed: 135
source: sampler
tool: lean
kind: value
tokens: 119
---
Task (finite Geometric Sum): Sum the first k terms of the geometric series. Inputs: a=3, r=1/4, k=5.
<|tool|>lean
import Mathlib
theorem t : ∑ i ∈ Finset.range 5, 3 * (1 / 4 : ℚ) ^ i = 1023 / 256 := by
  norm_num [Finset.sum_range_succ]
<|/tool|>
<|A|>1023/256<|/A|><|endoftext|>
```

## 4. None lanes

Eight lanes get no tool record (51.6 left this list on 2026-11-06, W-GFIX39). Each reason holds on the draws of seeds 1-400
that the numbers cite (`ignored/spec03/w-rc50/census.json`).

- **50.3.3** (§8 B-2). "Compute (71−1)! modulo 71 by Wilson. Given p=71."
  The answer is p − 1, the value of the `(71−1)` the question writes, on
  400/400 draws (every p is prime). A record states
  `Nat.Prime 71 ∧ Nat.factorial (71 - 1) % 71 = 70` and its answer weight
  lands on a copy of the subtraction the statement holds.
- **50.3.4** (§8 B-3). "Reduce the exponent E=40 for 4^E mod 7." The question
  does not say which period reduces E. The DSL answer reduces E modulo φ(n) on
  400/400 draws; reduced modulo the order of a (also a period, and the least
  one) the answer differs on 159/400 draws (seed 1: 40 mod φ(7) = 4, 40 mod
  ord₇(4) = 40 mod 3 = 1). The answer is not a function of the question.
- **50.4, 50.5** (§8 B-4). "Find x with x²≡4 (mod 7), or show none exists",
  "Is 1 a quadratic residue mod 7? Give a root or none." The DSL answer is the
  least root, a rule the question does not state, and 302/400 (50.4) and
  291/400 (50.5) draws have two or more roots (x² ≡ 4 (mod 7) has the roots 2
  and 5).
- **52.2** (copy, §8 B-6). "Give the limit of the monotone bounded sequence.
  With a_n=(3n+4)/(2n+2)." The answer `3/2` is the two leading coefficients
  the question writes, on 400/400 draws: the generator draws gcd(p, r) = 1, so
  nothing is reduced. W-READ2 closed the reader gap (`declare: prose=sequence`
  reads the sequence, and the op `rational_sequence_limit` kernel-checks all
  400 draws); the lane stays `none` for the copy.
- **52.6** (§8 B-7). "Give the ratio-test limit L of the series. With
  a_n=2·2^n/5^n." The answer `2/5` is the two bases the question writes, as a
  fraction, on 400/400 draws: a copy.
- **52.6.3** (§8 B-8). "Decide convergence of the p-series. Given Σ1/n^4."
  The DSL answer adds a number the question does not ask for:
  `converges,p−1=3` (210/400) and `diverges,p−1=−1/2` (190/400). A record must
  predict p − 1, which no word of the question names (the W-AA39 rule for
  unasked fields). The band-71 lane that asks for it uses `p_series`.
- **52.6.4** (§8 B-9). "Apply the comparison test and give the verdict." The
  answer `inconclusive` (120/400) is a property of the test, not of the
  series: a_n = 1/(n²−k) > 1/n² converges, a_n = 1/(n+k) < 1/n diverges, and
  no Lean statement about the series is `inconclusive`. 148/400 draws also
  write a term with a zero denominator (`a_n=1/(n^2−4)` at n = 2), and the
  lane draws 12 distinct instances.

## 5. Contract check

- Every record lane draws more than 6 distinct instances. The fewest: 50.6
  with 9 (nine values of n, each asked for φ, τ or σ, §8 B-11), 51.4 with 24
  and 50.2.4 with 27.
- One record lane has a modal share of 50%: 51.2.1, where the answer `7`
  comes from every start n in 128..250 of the uniform draw on 8..250
  (199/400, §8 B-12). The next largest are 50.2.3 (`1`, 42%) and 50.2.1
  (`undefined`, 37%).
- Copies dropped by a `degenerate:` line, after a leak-by-position scan (the
  17.4 and 44.5 rule): 51.1 draws with equal residues, whose least solution
  is the residue the question writes (45/400), and 52.3 draws with slope ±1,
  whose largest δ is the ε the question writes (70/400). 50.3 drops the
  draws whose DSL answer is a status label (§8 B-1). Each line drops fewer
  than half the draws (STYLE §6.4).
- Leaks kept (the lane statistics count a draw when every number of the
  answer is a number of the question, signs dropped). Each needs the stage's
  computation to find:
  - 52.5, 400/400: the supremum or infimum of an interval is one of its ends,
    which the question writes; which end is asked is read from the word
    (supremum or infimum), and whether it is attained from the bracket. This
    is the 26.1 case of the root CLAUDE.md (the minimum of a set the question
    lists is in the question and still needs the work), and the status half
    of the answer is computed, as 19.14's partial copy (§7).
  - 50.3 102/325 and 50.3.1 93/400: aᴱ ≡ a (mod n) when E ≡ 1 modulo the
    order of a; finding that needs the reduction the stage teaches.
  - 51.2 56/400 and 51.2.4 24/400: when b divides a the descent stops after
    one division with first entry b.
  - 51.3.1 35/400: the double roots (x² − 2rx + r² with the root r given),
    where the other root is r again; the record states the factor (x − r)².
  - 51.1 41/355: the least solution is the second residue when it already
    meets the first congruence.
  - 51.2.3 78/400, 50.1 55/400, 51.4 34/400, 52.6.1 31/400, 50.3.2 31/400,
    50.2.3 26/400, and at most 6 elsewhere: small values equal to a question
    number by value (an exponent equal to p = 2, τ equal to a factor, a sum
    equal to q when a = q − p).
- Trace shape: each op line is one statement form with one proof text for
  every draw it selects. 50.1 selects its line by `by LTE`, 50.6 and 51.4 by
  the function letter (φ, τ, σ), 52.5 by `the supremum of S`/`the infimum of
  S` and the two brackets. The verdict lanes (50.2.1, 51.1, 51.5.1, 52.3,
  52.4, 52.5, 52.6.1) decide the outcome from the question's numbers and
  refuse a guess that names another (`verdict_disagrees`).

## 6. Conventions

- The sentence and the data line of a template restate the instance (`Order
  of 5 modulo 18 … a=5, n=18`); the ops of 50.1-50.3.2, 50.6 and 51.5.1 take
  both copies and refuse a question whose copies differ.
- Names: the unit of 50.2.3 is the binder `a`, the question's name for the
  base; 52.1's least index is `N`, 52.3's bound is `δ` and its function `f`,
  52.4's point is `c`, all names the question writes. 52.4's jump outcome
  names the punctured limit `L` inside `¬ ∃ L : ℝ, …`.
- 52.4 states the value as the premise of the conclusion, `f c = v → …`, not
  as a hypothesis of the signature: the jump outcome does not use the value,
  and an unused signature hypothesis is a linter warning, which makes the
  response non-empty (N-137, N-138).
- 51.3.2's double root is the one-element set (`x²−4x+4=0` → `{2}`), read
  from the DSL's `2,2` by `read: $0,$1 => {$0, $1}`.
- 52.6.1 is stated over ℝ (`HasSum`, as `geometric_series`) and 52.6.2 over
  ℚ (a finite sum, decided by `norm_num`).
- 52.6.1's sum is named in a hypothesis (`have h1 := …mul_left a`, then
  `rwa […] at h1`): a `rw` of the goal by `S = a * (1 - p / q)⁻¹` would also
  rewrite the q inside p / q when S = q (5·Σ(2/7)ⁿ = 7, probe `d3.lean`).

## 7. Open questions for the maintainer

- 52.5 keeps a record whose value is an end of the interval on 400/400
  draws: the end is chosen by the word supremum or infimum (the 26.1 case),
  and the attained/approached status is computed. 52.6 and 52.2 are `none`
  because their answer is the question's numbers rearranged by a fixed
  pattern (pⁿ/rⁿ → p/r), with no choice to make. Is that the line the maintainer
  wants, or should 52.5 be `none` too?
- 50.3.3, 52.6 and 52.2 are copies (p − 1, the two bases, the two leading
  coefficients). Rewrite the questions so the value is computed (repair
  queue), or keep the lanes `none`?
- 50.3.4, 50.4 and 50.5 are each one phrase away from a record: "reduce
  E modulo φ(n)", "give the least root". Rewrite the questions, or keep the
  lanes `none`? (51.6 was the fourth; the maintainer ruled "fix those generators" on
  2026-11-06 and W-GFIX39 added "the least positive x".)
- 50.3 drops the draws where gcd(a, n) > 1 (75/400), whose DSL answer is
  the status label `no_theorem:gcd>1` to "Compute 5^35 mod 10 (route a power
  theorem)". 16.11 admits the same situation as the outcome `Euler invalid`
  with the rejection form `¬ ∃ r : ℕ, Nat.Coprime b m ∧ b ^ e % m = r` (STYLE
  §5.6 item l). This file does not, because the question asks to compute a
  residue that exists (5³⁵ mod 10 = 5) and the label holds its reason
  (`:gcd>1`). Should 50.3 follow 16.11 instead?
- 50.2, 50.3, 51.2, 51.3 and 51.5 have records (1,925 admitted rows), but
  they are deprecated parents: each has sub-substages, so
  `curriculum.stages._get_deprecated_stages` drops them from the schedule
  and the dry phase-B composition does not train them (52.6, a `none`, is
  the sixth). 51.2 and 51.5 draw the instances of 51.2.4 and 51.5.4 (§8
  B-10). Keep the rows for RL and the pool, or drop the parents' lanes?
- 52.2's reader gap is closed (W-READ2): its Lean op
  (`Filter.Tendsto … Filter.atTop (nhds (p / r))`) kernel-checks every draw
  and waits for B-6's copy fix.

## 8. Requirements and defects

These are the question defects of the lanes above, for the repair queue. The
old stages are not edited (R1).

| id | requirement | blocks the tool record? | evidence |
|---|---|---|---|
| B-1 | 50.3 asks to "Compute aᴱ mod n (route a power theorem)" and answers `no_theorem:gcd>1` when gcd(a, n) > 1, although the residue exists. The answer must be the residue, or the question must ask whether a theorem applies. | Only those draws (`degenerate:`, 75/400) | seed 1: `Compute 5^35 mod 10` → `no_theorem:gcd>1`; 5³⁵ mod 10 = 5. |
| B-2 | 50.3.3's answer is p − 1, the value of the `(p−1)` the question writes. | Yes (50.3.3 `none`) | 400/400 draws; seed 1 `Compute (71−1)! modulo 71 by Wilson` → `70`. |
| B-3 | 50.3.4 must name the period that reduces E (φ(n) or the order of a). | Yes (50.3.4 `none`) | the answer is E mod φ(n) on 400/400 draws; E mod ord differs on 159/400; seed 1 `E=40, 4^E mod 7` → `4`, by the order `1`. |
| B-4 | 50.4 and 50.5 must ask for the least root (or for every root). | Yes (`none`) | 302/400 and 291/400 draws have two or more roots; seed 1 `x²≡4 (mod 7)` → `2`, and 5 is a root. |
| B-5 | FIXED 2026-11-06 (W-GFIX39): the question reads "Solve the system for the least positive x, then count the divisors of x"; the lane is a record. Was: 51.6 must say which member of the solution class x is (the least positive one). | No (fixed) | τ of the least member and of the next differ on 237/400 draws; seed 1 `x≡0 (mod 4), x≡4 (mod 15)` → `3` (x = 4), x = 64 gives 7. |
| B-6 | 52.2's answer is the two leading coefficients the question writes, `p/r` (the generator draws gcd(p, r) = 1, so nothing is reduced). The sibling draws p and r with a common factor, so the limit is computed and reduced. (W-READ2 closed the reader gap: `declare: prose=sequence` reads the sequence; the op `rational_sequence_limit` kernel-checks every draw.) | Yes (52.2 `none`, copy) | the answer is the written coefficients on 400/400 draws (47 write no coefficient for p = 1). |
| B-7 | 52.6's answer is the two bases the question writes. | Yes (52.6 `none`) | 400/400; seed 1 `a_n=2·2^n/5^n` → `2/5`. |
| B-8 | 52.6.3's answer adds p − 1, which the question does not ask for. | Yes (52.6.3 `none`) | 400/400; seed 1 `Σ1/n^4` → `converges,p−1=3`. |
| B-9 | 52.6.4's answer `inconclusive` is a status of the test, its terms have a zero denominator, and it draws 12 instances. | Yes (52.6.4 `none`) | 120/400 `inconclusive`; 148/400 draws write 1/(n^s − k) with n^s = k for some n ≥ 1. |
| B-10 | Duplicate siblings: 51.2.4 draws the instances of 51.2 (answer + `,0`), 51.5 and 51.5.4 draw the same instances and answers, 50.2.2 draws 50.2's (a, n). | No (each records its own statement) | 51.2/51.2.4 and 51.5/51.5.4: same answers at every seed 1-400. |
| B-11 | 50.6 draws 9 values of n. | No (flagged, D-83) | n ∈ {12, 18, 24, 36, 48, 60, 72, 90, 100} at seeds 1-400. |
| B-12 | 51.2.1's answer is `7` on half the draws (n uniform on 8..250). | No (flagged) | 199/400. |
| B-13 | 50.1 asks for the "Largest power of p dividing n" and answers its exponent. | No (the record states the exponent, `emultiplicity`) | 304/400 draws (the valuation templates); seed 1 `Largest power of 2 dividing 8` → `3`. |
| B-14 | 51.2.4 asks for the "lex-minimal terminal pair": the descent has one terminal pair, so `lex-minimal` names no choice. | No | 400/400 draws, one template core. |
