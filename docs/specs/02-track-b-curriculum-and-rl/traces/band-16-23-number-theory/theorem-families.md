# Trace family: number_theory.theorem_families, congruences and residues

Status: migrated to [STYLE.md](../STYLE.md) v2.1 (2026-09-26, W2C). The lint result is in §11.

Op lanes: migrated (Spec 03 T-603, W-NT, 2026-10-01). Every Python lane block states `op:` lines (STYLE §8.5) or `why-raw:`; a program quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Pilot author: Design-09-nt-theorems (2026-09-25). Standardized by: Std-16a (v1), G4 (v2), W2C (v2.1), 2026-09-26. DSL records measured at `451bb92`; tool records at `3aecfb7`; SmolLM2-135M tokenizer.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file.

The module `src/olympiad_data/generators/number_theory/theorem_families.py`
serves 22 substages (bands 16 and 23) and has four Lean shapes, so it is split
over four files. This file owns the congruence and residue family and the
module's substage map. Its §9 is the convention hub the other three files link
to. The other files:

| file | family | substages |
|---|---|---|
| this file | congruences and residues | 16.9, 16.10, 16.11, 16.13, 23.1, 23.2, 23.3, 23.5 |
| [arithmetic-functions.md](arithmetic-functions.md) | φ, τ, σ and 2-adic valuations | 16.12, 16.17, 23.4, 23.6 |
| [diophantine.md](diophantine.md) | Pell, two squares, exponential equations, Vieta | 16.14, 16.15, 16.16, 23.8, 23.9, 23.10, 23.11 |
| [recognition-descent-assembly.md](recognition-descent-assembly.md) | recognition, descent, assembly | 16.18, 23.7, 23.12 |

**Duplicate stages.** Six band-23 stages are 5-line subclasses that override
only `stage`: 23.1 (of 16.11), 23.4 (16.12), 23.5 (16.13), 23.6 (16.17),
23.9 (16.14), 23.11 (16.16). For the two in this file the sampler gives the
same lane, question and answer as the parent at every seed 1-400 (checked
over all 400 draws of 23.1 against 16.11 and of 23.5 against 16.13). 23.2
subclasses 16.10 and adds the lane `linear_congruence_none`; its other three
lanes run 16.10's code with different lane weights, so its draws differ from
16.10's at most seeds (26 of 400 match). Coverage is per stage, so each of
23.1, 23.2 and 23.5 carries its own records.

## 1. Substages covered

| id | name | generator | lanes (sampling weight) |
|---|---|---|---|
| 16.9 | non-coprime CRT | `non_coprime_crt_16_9` | `compatible_pair` (6), `incompatible_pair` (2), `same_modulus_conflict` (2) |
| 16.10 | modular inverse, gcd gate | `modular_inverse_gcd_16_10` | `inverse_exists`, `inverse_blocked`, `linear_congruence_many` (uniform); one question bank for all three |
| 16.11 | Euler, Fermat, Wilson | `euler_fermat_wilson_16_11` | `euler_valid`, `euler_invalid`, `fermat_prime`, `wilson_prime` (uniform); one question bank for all four |
| 16.13 | quadratic residues | `quadratic_residues_16_13` | `full_residue_table` (3), `small_table`, `legendre_reject`, `zero_residue` (1 each); one question bank per lane |
| 23.1 | same as 16.11 | `euler_fermat_wilson_23_1` | as 16.11 |
| 23.2 | non-coprime linear congruences | `non_coprime_linear_congruences_23_2` | 16.10's lanes plus `linear_congruence_none`; weights many 3, none 1, blocked 1, exists 3; the none lane has its own bank |
| 23.3 | CRT compatibility graph | `crt_compatibility_graph_23_3` | `compatible_graph`, `incompatible_graph`, `duplicate_node`, `shared_gcd_chain` (uniform); three congruences |
| 23.5 | same as 16.13 | `quadratic_residue_contradictions_23_5` | as 16.13 |

Substages of this module in other files: 16.12, 16.17, 23.4, 23.6 (the answer
is an arithmetic-function value); 16.14, 16.15, 16.16, 23.8, 23.9, 23.10,
23.11 (the answer solves an equation over ℕ or ℤ); 16.18, 23.7, 23.12.

Coverage (every lane of these substages over seeds 1-400; the lane counts are
out of 400 draws). An `excluded:` note names question templates that admission
rejects through the lane's `exclude:` predicate (STYLE.md §6.4); no record of
that lane comes from an excluded template.

Template groups (STYLE.md §5.3, §6.1; REVIEW-1 M-9). One template group of
this file mixes a Lean lane with a `beside` lane (W2C, 2026-09-28): 16.9
"Analyze" holds `compatible_pair` (`record`) and `incompatible_pair`
(`beside`, §8 B-2). Over seeds 1-400 the old stage draws the "Analyze"
template 118 times, 92 with a solution and 26 with `no solution`; admission
keeps only the 92, so in the Lean channel every "Analyze" question has a
solution (the M-9 gap of STYLE.md §6.1, named here as §6.1 asks; §10 Q-3).
The other groups that share question templates are all `record`, and each
group has one lane block (L53): 16.10 and 23.2 (the three T-LIN lanes),
16.11 and 23.1 (`euler_valid`, `euler_invalid`). The 16.9 "Decide the
congruence pair" template is shared by `incompatible_pair` and
`same_modulus_conflict`, both `beside`, both `no solution` on every draw.
Every other beside lane has private templates in the old stage (measured over seeds
1-400 with numbers masked by `lanes.template_key`: `same_modulus_conflict`,
`wilson_prime`, the three 16.13 target lanes, 23.2 `linear_congruence_none`,
all of 23.3). A beside lane whose sibling asks it in a group's shared wording
sits in that group's block (`same_modulus_conflict`,
`linear_congruence_none`, the four 23.3 lanes, the three 16.13 and 23.5
target lanes), so its exemplars carry the group's exclusivity checks.

```coverage
module: number_theory/theorem_families.py
stages: 16.9 16.10 16.11 16.13 23.1 23.2 23.3 23.5
stage | lane | tool | status | note
16.9 | compatible_pair | lean | record |
16.9 | incompatible_pair | lean | beside | the lane-only templates carry the verdict on 43/69 draws, over the half floor of STYLE.md §6.4, so the lane is beside; its 26 "Analyze" draws share the template group of `compatible_pair` (M-9, §1) (§8 B-2)
16.9 | same_modulus_conflict | lean | beside | every template is lane-only and the answer is constant (§8 B-3)
16.9 | compatible_pair | python | record | dual lane (v2.4 K2, W2-B3), op `crt_merge`. sympy's own `crt` assumes coprime moduli and does not reduce the modulus when the inputs share a factor (measured on seed 321: `crt([10, 15], [5, 0])` returns `(75, 150)`, not `(15, 30)`). W-LIBFIRST (2026-11-07): library calls only, `sympy.ntheory.modular.crt` where the moduli are pairwise coprime (its contract) and `sympy.ntheory.modular.solve_congruence` for any moduli (least residue and lcm, or None); the old `c[0] % M` repair of crt and the search over 0..lcm − 1 are gone: `solve_congruence((5, 10), (0, 15))` returns `(15, 30)`
16.9 | incompatible_pair | python | beside | same wording-tell as the lean row (§8 B-2): the defect is in the question's own wording, not the tool
16.9 | same_modulus_conflict | python | beside | same wording-tell as the lean row (§8 B-3): the defect is in the question's own wording, not the tool
16.10 | inverse_exists | lean | record | excluded: "has zero, one, or many classes", 17 of 149 draws (§8 B-5)
16.10 | inverse_blocked | lean | record | excluded: "has zero, one, or many classes", 17 of 131 draws (§8 B-5)
16.10 | linear_congruence_many | lean | record | excluded: "has zero, one, or many classes", 17 of 120 draws (§8 B-5)
16.10 | inverse_exists | python | record | dual lane (W2-B3 pass 2): shares one block with `inverse_blocked` (mixed value/label, as the lean row); excluded template as the lean row (§8 B-5); W-B3 (API map): `congruence_solutions` adds the `sympy.gcdex` shape, 4 program variants here
16.10 | inverse_blocked | python | record | dual lane (W2-B3 pass 2): `gcd(a,m)!=1` makes this branch real (not constant) since the shared block also draws `inverse_exists`; excluded template as the lean row (§8 B-5); W-B3: 3 variants (search, gcd lift, gcdex)
16.10 | linear_congruence_many | python | record | dual lane (W2-B3 pass 2): residue set via bounded modulus search; excluded template as the lean row (§8 B-5); W-B3: 3 variants (search, gcd lift, gcdex)
16.11 | euler_valid | lean | record | excluded: "before computing the residue", 33 of 109 draws, so that the template is not valid-only in the Lean channel (§8 B-10)
16.11 | euler_invalid | lean | record | excluded: "before computing the residue", 28 of 100 draws (§8 B-10)
16.11 | fermat_prime | lean | record |
16.11 | wilson_prime | lean | beside | no template names the quantity to compute (§8 B-9); W-B3 pass 3 re-check (2026-10-08): still 94 of 94 draws, 3 templates, none names (p − 1)!, 6 answers (p − 1); a Python `math.factorial(p - 1) % p` is correct but computes a quantity the question never states, so no tool gets a record
16.13 | full_residue_table | lean | record |
16.13 | small_table | lean | beside | lane-only bank, constant answer, 5 instances (§8 B-12); W-B3 pass 3 re-check: 78 of 78 `no solution`, 4 lane-only templates, so no tool gets a record (a constant answer, §6.2)
16.13 | legendre_reject | lean | beside | lane-only bank, constant answer, verdict in 2 of 4 templates (§8 B-13); W-B3 pass 3 re-check: 59 of 59 `no solution`, so no tool gets a record
16.13 | zero_residue | lean | beside | lane-only bank, constant answer (§8 B-14); W-B3 pass 3 re-check: 73 of 73 `solution exists`, so no tool gets a record
16.11 | euler_valid | python | record | dual lane (W-B3 pass 3): `euler_residue`, the residue under the gate `math.gcd(b, m) == 1`, else the label; one block with `euler_invalid` (one template group); excluded template as the lean row (§8 B-10)
16.11 | euler_invalid | python | record | dual lane (W-B3 pass 3): the same block; the gate fails, so the program prints `Euler invalid`; excluded template as the lean row (§8 B-10)
16.11 | fermat_prime | python | record | dual lane (W-B3 pass 3): `powmod(b, e, p)`; the lane never rejects in seeds 1-400 (97 draws, 13 answers, modal 1 at 41%)
16.13 | full_residue_table | python | record | dual lane (W-B3 pass 3; the API map's 16.13 host for `sympy.quadratic_residues` and `legendre_symbol`): `square_residue_table(m)`, the set of squares mod m (190 draws, 6 moduli, 5 answers)
23.1 | euler_valid | lean | record | excluded: "before computing the residue", 33 of 109 draws (§8 B-10)
23.1 | euler_invalid | lean | record | excluded: "before computing the residue", 28 of 100 draws (§8 B-10)
23.1 | fermat_prime | lean | record |
23.1 | wilson_prime | lean | beside | no template names the quantity to compute (§8 B-9)
23.2 | linear_congruence_many | lean | record | excluded: "has zero, one, or many classes", 22 of 156 draws (§8 B-5)
23.2 | inverse_exists | lean | record | excluded: "has zero, one, or many classes", 18 of 135 draws (§8 B-5)
23.2 | inverse_blocked | lean | record | excluded: "has zero, one, or many classes", 9 of 55 draws (§8 B-5)
23.2 | linear_congruence_none | lean | beside | lane-only bank, constant answer; templates state the verdict or omit operands (§8 B-15)
23.3 | compatible_graph | lean | beside | every template prints case:compatible_graph (§8 B-16, B-17)
23.3 | incompatible_graph | lean | beside | every template prints case:incompatible_graph; one fixed system (§8 B-16, B-17)
23.3 | duplicate_node | lean | beside | every template prints case:duplicate_node; 3 systems (§8 B-16, B-17)
23.3 | shared_gcd_chain | lean | beside | every template prints case:shared_gcd_chain (§8 B-16, B-17)
23.5 | full_residue_table | lean | record |
23.5 | small_table | lean | beside | lane-only bank, constant answer, 5 instances (§8 B-12)
23.5 | legendre_reject | lean | beside | lane-only bank, constant answer, verdict in 2 of 4 templates (§8 B-13)
23.5 | zero_residue | lean | beside | lane-only bank, constant answer (§8 B-14)
```

Counts: 34 rows; 19 `record`, 15 `beside`, 0 `none` (W-B3 pass 3, 2026-10-08: four
Python rows, 16.11 `euler_valid`, `euler_invalid`, `fermat_prime` and 16.13
`full_residue_table`, make those lanes dual). Status changes from v1
and from v2: 16.9 `incompatible_pair` `record` → `beside` (W2C, 2026-09-28,
§8 B-2: its exclusion dropped 43 of 69 draws, over the per-lane half floor
of STYLE.md §6.4). `compatible_pair` no longer excludes its two "merge" templates (v1 §8
B-1, 165 of 257 draws): those templates fix the verdict, which is the trace
shape, and leave the value to compute, which is what the contract asks
(§8 B-1). `euler_valid` now excludes the template that `euler_invalid`
excludes (§8 B-10).

## 2. Tool

`lean` for every lane. Bands 16 and 23 are in bands 9-30, where Spec 02 C-10
fixes Lean (STYLE.md §6.1). Every lane has a template that states the
question's property and pins its value (the uniqueness theorem `u` of STYLE.md
§5.4 checks it per record). Kernel cost is small: the v2 T-CRT probe (313
bodies, every distinct admitted system of 16.9, each with its `u`) took 26.6 s
wall for 626 theorems, and no single record is near the 10 s budget (§5).

Five templates cover the 30 lanes. `?` marks a hole; every other literal is a
copy of the question or a lane constant of the template. Where a template
group draws values and labels, the block is `value verdict` (STYLE.md §5.3):
the value outcome has a hole, each label its own statement.

| template | lanes | kind | statement | proof |
|---|---|---|---|---|
| T-CRT | 16.9 all, 23.3 all | value verdict | value: `(∀ x : ℕ, x % m₁ = a₁ ∧ … ↔ x % ?M = ?R) ∧ ?R < ?M`; label `no solution`: `∀ x : ℕ, x % m₁ = a₁ ∧ … ↔ False` | `constructor <;> omega`; or `intro x`, `exact iff_false_intro (by omega)` |
| T-LIN | 16.10 all, 23.2 all | value | `(Finset.range m).filter (fun x : ℕ => a * x % m = b % m) = ?S` | `decide +kernel` |
| T-POW | 16.11 and 23.1 all | value verdict (Euler), value (Fermat, Wilson) | value: `Nat.Coprime b m ∧ b ^ e % m = ?r`; label `Euler invalid`: `¬ ∃ r : ℕ, Nat.Coprime b m ∧ b ^ e % m = r`; Fermat: `Nat.Prime p ∧ b ^ e % p = ?r`; Wilson (beside): `Nat.Prime p ∧ Nat.factorial (p - 1) % p = ?r` | `decide +kernel`; the rejection `rintro ⟨r, h1, h2⟩`, `exact absurd h1 (by decide +kernel)` |
| T-SQT | `full_residue_table` | value | `(Finset.range m).image (fun n : ℕ => n ^ 2 % m) = ?S` | `decide +kernel` |
| T-SQE | `small_table`, `legendre_reject`, `zero_residue` (beside) | verdict | `∃ x : ZMod m, x ^ 2 = c` or `¬ ∃ x : ZMod m, x ^ 2 = c` | `decide +kernel` |

v1 had two more templates: T-GATE (`¬ Nat.Coprime b m`, the Euler rejection)
and T-WIL (`Nat.factorial (p - 1) % p = r`). v2 folded both into a
`Finset.filter` over the residues; v2.1 replaces that with STYLE.md §5.6's
gated-residue form (§5.3).

`?S` is an ascending `Finset` literal or `∅` (§9 V-1). The `read:` pattern of
each value record maps the DSL answer to the hole's value (STYLE.md §7); a
label record's guess is its verdict label:

| DSL answer | read | hole reads as |
|---|---|---|
| `2 mod 24` | `$0 mod $1 => ($0, $1)` | `2 ; 24`, the tuple (residue, modulus) |
| `no solution` (T-CRT), `Euler invalid` | none (label record) | the block's verdict table |
| `24` (an inverse) | `$0 => {$0}` | `{24}` |
| `7` (a residue, T-POW) | none (type `int`) | `7` |
| `no inverse`, `no solution` (T-LIN) | `no inverse => set()`, `no solution => set()` | `∅` |
| `{0, 25, 50, 75}` | none (type `set`) | the `Finset` literal |
| `no solution`, `solution exists` (T-SQE) | none (verdict kind, type `label`) | the lane's verdict table |

## 3. Current DSL record

Verbatim from `sample_stage.py`, re-run at `451bb92` and identical to the
pilot's capture. For 23.1 and 23.5 the sampler output equals 16.11 and 16.13
(§1), so they are not repeated. `cert_payload` is `None` for every draw.

`./.venv/bin/python scripts/trace_design/sample_stage.py 16.9 --seeds 1 2 3 --payload`

```text
stage 16.9  generator non_coprime_crt_16_9  class olympiad_data.generators.number_theory.theorem_families.NonCoprimeCrtGenerator
===== seed 1  tokens 201  answer '2 mod 24'
Use the shared-gcd CRT gate to merge $x\equiv 2$ mod 6 and $x\equiv 2$ mod 8.
<|S|>
<|0|> given: congruences=((2, 6), (2, 8))
<|1|> goal: merged class ∨ none
<|2|> route: crt_merge
<|3|> gate: gcd(6,8)=2
<|4|> gate: 2−2=0, 2 ∣ 0 ✓
<|5|> rw: x = 2+6t ≡ 2 (mod 8) → x ≡ 2 (mod 24)
<|6|> construct: x==2 mod 24
<|7|> check: 2 ≡ 2 (mod 6) ∧ 2 ≡ 2 (mod 8) ✓
<|8|> answer: 2 mod 24
<|/S|>
<|A|>
2 mod 24
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: '2 mod 24'
===== seed 2  tokens 126  answer 'no solution'
Use the shared-modulus gate for x=0 mod 6 and x=1 mod 6.
<|S|>
<|0|> given: congruences=((0, 6), (1, 6))
<|1|> goal: merge ∨ none
<|2|> route: crt_merge
<|3|> gate: gcd=6, gap=1−0=1
<|4|> gate: 1 ∤ 6 ✗
<|5|> qed: x ≡ 0 ∧ x ≡ 1 (mod 6) impossible
<|6|> answer: no solution
<|/S|>
<|A|>
no solution
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: 'no solution'
===== seed 3  tokens 218  answer '247 mod 297'
Merge the congruence pair (4 mod 27, 49 mod 99).
<|S|>
<|0|> given: congruences=((4, 27), (49, 99))
<|1|> goal: merged class ∨ none
<|2|> route: crt_merge
<|3|> gate: gcd(27,99)=9
<|4|> gate: 49−4=45, 9 ∣ 45 ✓
<|5|> rw: x = 4+27t ≡ 49 (mod 99) → x ≡ 247 (mod 297)
<|6|> construct: x==247 mod 297
<|7|> check: 247 ≡ 4 (mod 27) ∧ 247 ≡ 49 (mod 99) ✓
<|8|> answer: 247 mod 297
<|/S|>
<|A|>
247 mod 297
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: '247 mod 297'
```

`./.venv/bin/python scripts/trace_design/sample_stage.py 16.10 --seeds 1 2 3 --payload`

```text
stage 16.10  generator modular_inverse_gcd_16_10  class olympiad_data.generators.number_theory.theorem_families.ModularInverseGcdGenerator
===== seed 1  tokens 144  answer '24'
Solve or reject the modular equation $99x=1$ mod 25.
<|S|>
<|0|> given: solve 99u==1 mod 25
<|1|> goal: modular inverse
<|2|> route: gcd_normalize
<|3|> gate: gcd(99,25)=1 ✓
<|4|> eval: 99·24 = 2,376 = 95·25+1 → u ≡ 24
<|5|> construct: u=24
<|6|> check: 99·24 mod 25 = 1 ✓
<|7|> answer: 24
<|/S|>
<|A|>
24
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: '24'
===== seed 2  tokens 128  answer '4'
Audit the inverse legality before solving $2x\equiv 1\pmod{7}$.
<|S|>
<|0|> given: solve 2u==1 mod 7
<|1|> goal: modular inverse
<|2|> route: gcd_normalize
<|3|> gate: gcd(2,7)=1 ✓
<|4|> eval: 2·4 = 8 = 1·7+1 → u ≡ 4
<|5|> construct: u=4
<|6|> check: 2·4 mod 7 = 1 ✓
<|7|> answer: 4
<|/S|>
<|A|>
4
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: '4'
===== seed 3  tokens 148  answer '16'
Use the coefficient-modulus gcd to resolve $11x\equiv 1$ modulo 25.
<|S|>
<|0|> given: solve 11u==1 mod 25
<|1|> goal: modular inverse
<|2|> route: gcd_normalize
<|3|> gate: gcd(11,25)=1 ✓
<|4|> eval: 11·16 = 176 = 7·25+1 → u ≡ 16
<|5|> construct: u=16
<|6|> check: 11·16 mod 25 = 1 ✓
<|7|> answer: 16
<|/S|>
<|A|>
16
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: '16'
```

`./.venv/bin/python scripts/trace_design/sample_stage.py 16.11 --seeds 1 2 3 --payload`

```text
stage 16.11  generator euler_fermat_wilson_16_11  class olympiad_data.generators.number_theory.theorem_families.EulerFermatWilsonGenerator
===== seed 1  tokens 125  answer 'Euler invalid'
Select the legal Euler/Fermat/Wilson move for base=2, exponent=99, modulus=24 and compute or reject it.
<|S|>
<|0|> given: base=2, exponent=99, modulus=24
<|1|> goal: Euler legality
<|2|> route: euler_reduce
<|3|> gate: gcd(2,24)=2
<|4|> reject: gcd=2≠1 → φ-reduction illegal
<|5|> check: 2 ∤ 1 → φ-reduction blocked
<|6|> answer: Euler invalid
<|/S|>
<|A|>
Euler invalid
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: 'Euler invalid'
===== seed 2  tokens 193  answer '7'
Select the legal Euler/Fermat/Wilson move for base=2, exponent=100, modulus=9 and compute or reject it.
<|S|>
<|0|> given: base=2, exponent=100, modulus=9
<|1|> goal: 2^100 mod 9
<|2|> route: euler_reduce
<|3|> gate: gcd(2,9) = 1 ✓ → phi=6
<|4|> rw: exponent mod phi=4: 100 = 6·16+4 → 2^4
<|5|> eval: 2¹≡2, 2²≡4, 2³≡8, 2⁴≡7 (mod 9)
<|6|> check: 2^100 mod 9 = 7, residue=7 ✓
<|7|> answer: 7
<|/S|>
<|A|>
7
<|/A|>
--- cert_payload: None
--- numeric_answer: 7.0  symbolic_answer: '7'
===== seed 3  tokens 126  answer 'Euler invalid'
Resolve the modular theorem gate for base=24, exponent=24, modulus=24 before computing the residue.
<|S|>
<|0|> given: base=24, exponent=24, modulus=24
<|1|> goal: Euler legality
<|2|> route: euler_reduce
<|3|> gate: gcd(24,24)=24
<|4|> reject: gcd=24≠1 → φ-reduction illegal
<|5|> check: 24 ∤ 1 → φ-reduction blocked
<|6|> answer: Euler invalid
<|/S|>
<|A|>
Euler invalid
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: 'Euler invalid'
```

`./.venv/bin/python scripts/trace_design/sample_stage.py 16.13 --seeds 1 2 3 --payload`

```text
stage 16.13  generator quadratic_residues_16_13  class olympiad_data.generators.number_theory.theorem_families.QuadraticResiduesGenerator
===== seed 1  tokens 113  answer 'no solution'
Decide whether x^2 can hit 3 modulo 7.
<|S|>
<|0|> given: x^2==3 mod 7
<|1|> goal: solve ∨ reject
<|2|> route: residue_table
<|3|> choose_modulus: 7 with square_residues={0, 1, 2, 4}
<|4|> case: target=3 ∉ table
<|5|> check: no x: x² ≡ 3 (mod 7)
<|6|> answer: no solution
<|/S|>
<|A|>
no solution
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: 'no solution'
===== seed 2  tokens 163  answer '{0, 1, 4}'
List all square residues modulo 5.
<|S|>
<|0|> given: modulus=5
<|1|> goal: squares mod 5
<|2|> route: residue_table
<|3|> branch_exhaustive: modulus=5, residues={0, 1, 2, 3, 4}
<|4|> eval: 0²≡0; 1²≡1; 2²≡4; 3²≡4; 4²≡1
<|5|> construct: squares mod 5 \in square_residues={0, 1, 4}
<|6|> check: all 5 classes squared ✓
<|7|> answer: {0, 1, 4}
<|/S|>
<|A|>
{0, 1, 4}
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: '{0, 1, 4}'
===== seed 3  tokens 171  answer 'no solution'
Use the prime-modulus residue test on x^2 == 8 mod 19.
<|S|>
<|0|> given: x^2==8 mod 19
<|1|> goal: solve ∨ reject
<|2|> use: euler_criterion: (8∣19) ≡ 8^9 (mod 19)
<|3|> eval: 8^9 ≡ 18 = 19−1 ≡ −1 (mod 19)
<|4|> case: Legendre_symbol=-1
<|5|> check: 8 ∉ square_residues={0, 1, 4, 5, 6, 7, 9, 11, 16, 17}
<|6|> answer: no solution
<|/S|>
<|A|>
no solution
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: 'no solution'
```

`./.venv/bin/python scripts/trace_design/sample_stage.py 23.2 --seeds 1 2 3 --payload`

```text
stage 23.2  generator non_coprime_linear_congruences_23_2  class olympiad_data.generators.number_theory.theorem_families.NonCoprimeLinearCongruencesGenerator
===== seed 1  tokens 214  answer '{0, 25, 50, 75}'
Check whether $24x\equiv 0$ has zero, one, or many classes modulo 100.
<|S|>
<|0|> given: solve 24x==0 mod 100
<|1|> goal: all x mod 100
<|2|> route: gcd_normalize
<|3|> gate: gcd(24,100)=4 ∣ 0 ✓
<|4|> normalize: ÷4 → 6x≡0 (mod 25)
<|5|> construct: solutions mod 100 = {0, 25, 50, 75}
<|6|> check: each x ∈ {0, 25, 50, 75}: 24x ≡ 0 (mod 100) ✓
<|7|> answer: {0, 25, 50, 75}
<|/S|>
<|A|>
{0, 25, 50, 75}
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: '{0, 25, 50, 75}'
===== seed 2  tokens 141  answer '51'
Solve or reject the modular equation $2x=1$ mod 101.
<|S|>
<|0|> given: solve 2u==1 mod 101
<|1|> goal: modular inverse
<|2|> route: gcd_normalize
<|3|> gate: gcd(2,101)=1 ✓
<|4|> eval: 2·51 = 102 = 1·101+1 → u ≡ 51
<|5|> construct: u=51
<|6|> check: 2·51 mod 101 = 1 ✓
<|7|> answer: 51
<|/S|>
<|A|>
51
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: '51'
===== seed 3  tokens 198  answer '{2, 8, 14, 20}'
Find the solution set for $4x=8$ after the gcd divisibility check mod 24.
<|S|>
<|0|> given: solve 4x==8 mod 24
<|1|> goal: all x mod 24
<|2|> route: gcd_normalize
<|3|> gate: gcd(4,24)=4 ∣ 8 ✓
<|4|> normalize: ÷4 → 1x≡2 (mod 6)
<|5|> construct: solutions mod 24 = {2, 8, 14, 20}
<|6|> check: each x ∈ {2, 8, 14, 20}: 4x ≡ 8 (mod 24) ✓
<|7|> answer: {2, 8, 14, 20}
<|/S|>
<|A|>
{2, 8, 14, 20}
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: '{2, 8, 14, 20}'
```

`./.venv/bin/python scripts/trace_design/sample_stage.py 23.3 --seeds 1 2 3 --payload`

```text
stage 23.3  generator crt_compatibility_graph_23_3  class olympiad_data.generators.number_theory.theorem_families.CrtCompatibilityGraphGenerator
===== seed 1  tokens 181  answer 'no solution'
Check pairwise shared-gcd compatibility for the CRT system congruences=((2, 6), (8, 9), (5, 12)); case:incompatible_graph.
<|S|>
<|0|> given: congruences=((2, 6), (8, 9), (5, 12)); case:incompatible_graph
<|1|> goal: merged class ∨ none
<|2|> route: crt_graph
<|3|> gate: every modulus > 1
<|4|> case: pairwise_compatibility=[(0, 1, True), (0, 2, False), (1, 2, True)]
<|5|> reject: incompatible edge → gap ∤ gcd ✗
<|6|> check: some shared-gcd edge disagrees → no global class
<|7|> answer: no solution
<|/S|>
<|A|>
no solution
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: 'no solution'
===== seed 2  tokens 184  answer '8 mod 90'
Check pairwise shared-gcd compatibility for the CRT system congruences=((2, 6), (8, 9), (8, 10)); case:compatible_graph.
<|S|>
<|0|> given: congruences=((2, 6), (8, 9), (8, 10)); case:compatible_graph
<|1|> goal: merged class ∨ none
<|2|> route: crt_graph
<|3|> gate: every modulus > 1
<|4|> case: pairwise_compatibility=[(0, 1, True), (0, 2, True), (1, 2, True)]
<|5|> construct: merged = 8 mod 90
<|6|> check: every shared-gcd edge agrees → global merge ✓
<|7|> answer: 8 mod 90
<|/S|>
<|A|>
8 mod 90
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: '8 mod 90'
===== seed 3  tokens 184  answer 'no solution'
Decide whether the three congruence nodes merge into one residue class: congruences=((2, 6), (8, 9), (5, 12)); case:incompatible_graph.
<|S|>
<|0|> given: congruences=((2, 6), (8, 9), (5, 12)); case:incompatible_graph
<|1|> goal: merged class ∨ none
<|2|> route: crt_graph
<|3|> gate: every modulus > 1
<|4|> case: pairwise_compatibility=[(0, 1, True), (0, 2, False), (1, 2, True)]
<|5|> reject: incompatible edge → gap ∤ gcd ✗
<|6|> check: some shared-gcd edge disagrees → no global class
<|7|> answer: no solution
<|/S|>
<|A|>
no solution
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: 'no solution'
```

## 4. Instance and IR

`answer_type` and relations per lane. All values are `int` unless stated.

| lane | facts | relations | answer_type | DSL answer |
|---|---|---|---|---|
| CRT, 2 or 3 congruences (16.9, 23.3) | `(a_i, m_i)` | `M := lcm(m_i)`; `r := crt(a_i, m_i)` or none | `tuple` `(r, M)`, or verdict | `"r mod M"`, `"no solution"` |
| linear congruence (16.10, 23.2) | `a, b, m` | `S := {x ∈ [0, m) : a·x ≡ b (mod m)}` | `set` | `"u"` if `b = 1` and `S = {u}`; `"no inverse"` if `b = 1` and `S = ∅`; `"no solution"` if `b ≠ 1` and `S = ∅`; else `"{…}"` |
| Euler, Fermat (16.11) | `b, e, m` (`m = p` for Fermat) | `g := gcd(b, m)`; `r := b^e mod m` if `g = 1` | `int`, or verdict | `"r"`, `"Euler invalid"` |
| Wilson (16.11) | `p` | `r := (p − 1)! mod p` | `int` | `"r"` |
| square table (16.13) | `m` | `S := {x² mod m : x ∈ [0, m)}` | `set` | `"{…}"` |
| square target (16.13) | `m, c` | `ok := ∃x. x² ≡ c (mod m)` | verdict | `"no solution"`, `"solution exists"` |

**Migration note.** The values are local variables inside `generate()`; nothing
is exported. What each lane must expose:

- 16.9: `a, m1, b, m2` and `residue, modulus` or `None` (`theorem_families.py:273-355`). 23.3: `congruences` and `merged` (`:1461-1489`).
- 16.10 and 23.2: `a, b, modulus` (`:371-430`, `:1414-1420`). The solution set is recomputed by the compiler, or `_linear_congruence_solutions` (`:143`) is exposed. `b` is not a local in the two inverse lanes; the question sets it to `1` (`rhs_text`, `:431`).
- 16.11: `base, exponent, modulus` or `prime` (`:473-582`).
- 16.13: `modulus`, `target` (`:735-834`).

The compiler also needs the lane-to-template table of §2 and the `read:`
table above. Both belong to the compiler, not the generator.

## 5. Tool records

Every record below is rendered by `scripts/trace_design/make_record.py` from
the live draw (a beside record: from the corrected question and the sibling's
answer) and checked by `scripts/trace_design/lint_records.py`. One ` ```lane `
block covers each template group (STYLE.md §5.3, §8.4): its signature
templates, hole type and uniqueness proof `u` (§5.4) for the value outcome,
its `verdict:` lines for the label outcomes, and the `refute:` tactics that
prove, at every record, that the group's other outcomes are false. The linter
builds `u` for every value record and the exclusivity theorems for every
record, and kernel-checks them on the 3070 with the record's body.

This file has no wrong-value controls. STYLE.md makes them optional (§5.4);
the uniqueness theorem is the evidence that each statement pins its value,
and it runs for every value record.

Seeds. Each record lane has a small seed and the seed of its largest record
(the largest SmolLM2 token count over the lane's admitted draws in seeds
1-400, STYLE.md §9). For 23.1, 23.2 and 23.5, whose draws repeat or follow
their band-16 parent, one or two records per lane are enough for coverage;
they are the largest instance. The largest record in this file is 274 tokens
(23.2 seed 121, a 24-element set). No record is near 512.

Largest admitted record per lane, v2 → v2.1 (SmolLM2 tokens, seeds 1-400,
W2C's scratch compiler over every admitted draw):

| lane | v2 | v2.1 | why |
|---|---:|---:|---|
| 16.9 `compatible_pair` | 129 | 143 | the T-CRT guard `∧ R < M` with its parentheses (+11 on 16.9/7, +13 here, where `R` and `M` have three digits), and the proof `constructor <;> omega`, 1 token more than `intro x` / `omega` |
| 16.9 `incompatible_pair` | 123 | 123 | unchanged (the lane is `beside` since 2026-09-28, §8 B-2) |
| 16.10, 23.2 T-LIN lanes | 105, 102, 270; 104, 101, 274 | same | unchanged |
| 16.11, 23.1 `euler_valid` | 123 | 99 | the gated residue without `Finset.filter` |
| 16.11, 23.1 `euler_invalid` | 120 | 131 | the rejection `¬ ∃ r : ℕ, …` and its two-line proof (STYLE.md §5.6 fixes it) |
| 16.11, 23.1 `fermat_prime` | 117 | 89 | `Nat.Prime p ∧ b ^ e % p = r` |
| 16.13, 23.5 `full_residue_table` | 113 | 113 | unchanged |

**Probe (2026-09-26, v2).** Beyond the records here, every distinct admitted
v2 body in seeds 1-400 of the record lanes, with its theorem `u`, was
kernel-checked on the 3070 in one file per template: T-CRT 313 bodies (16.9),
T-LIN 271 (16.10, 23.2), T-POW 179 (16.11, 23.1), T-SQT 6 (16.13, 23.5).
T-LIN and T-SQT are unchanged in v2.1.

**Probe (v2.1, W2C, 2026-09-26).** Every distinct admitted v2.1 body in seeds
1-400 of the lanes whose form changed in wave 2, each with the theorems the
linter builds for it (`u` for a value, the exclusivity theorems for a label),
was kernel-checked on the 3070 in 8 files: 16.9 `compatible_pair` 217 bodies,
`incompatible_pair` 24; 16.11 `euler_valid` 58, `euler_invalid` 57,
`fermat_prime` 64 (23.1's bodies are the same); 16.12 `phi_tau_sigma` 9;
16.14 `first_solution` 8 and `next_solution` 8 (23.9's are the same); 23.12
`crt_then_euler` 9. 1,183 theorems; every file exits 0 with no error and no
warning, and every theorem's axioms are a subset of `propext`,
`Classical.choice`, `Quot.sound`. The largest file took 20.6 s of Lean wall
time for 180 theorems. The script is scratch (`/tmp/claude-1000/wave2/W2C/probe.py`).

### 5.1 T-CRT: congruence systems (16.9, 23.3)

```text
(∀ x : ℕ, x % m₁ = a₁ ∧ x % m₂ = a₂ ↔ x % M = R) ∧ R < M     (a solution: holes R ; M)
∀ x : ℕ, x % m₁ = a₁ ∧ x % m₂ = a₂ ↔ False                   (no solution: label no solution)
proof: constructor <;> omega, or intro x / exact iff_false_intro (by omega)
```

This is the one form of STYLE.md §5.6. v1 wrote the givens as
`x ≡ a [MOD m]` and closed the proof with `simp [Nat.ModEq]` and `omega`.
The `%` form is 17 tokens shorter on the same system, and `omega` reads it
directly. Every question residue in seeds 1-400 is less than its modulus
(400 of 400 draws of 16.9 and of 23.3), so `x % m = a` states the congruence
and nothing more.

**The guard `∧ R < M` (v2.1).** Without it the value statement is true at a
no-solution system for every `R ≥ M`: a residue at least the modulus makes
both sides false for every `x`. So at the no-solution instance
`x % 4 = 1 ∧ x % 6 = 2`, Lean proves `… ↔ x % 30 = 45` and would accept the
wrong guess `45 mod 30` where the answer is `no solution` (A1b, STYLE.md
§5.3). The guard costs 11 to 13 tokens (more digits in `R` and `M`, more
tokens). The proof `constructor <;> omega` is 6
tokens: `omega` alone does not split the conjunction (Lean: "omega could not
prove the goal: No usable constraints found"), and `exact ⟨by omega, by
norm_num⟩` (15 tokens) and `refine ⟨fun x : ℕ => ?_, by norm_num⟩` / `omega`
(23) also check. `omega` alone does not close `… ↔ False` either, which is
why the no-solution outcome keeps `iff_false_intro`.

The bound variable is the question's `x`. The template "Merge the congruence
pair (a mod m, b mod n)" names no variable, so its records use `n`, the first
free natural-number name of STYLE.md §5.2. Each outcome has one template per
surface (`x`, then `n`).

**One block for the template group.** `compatible_pair` and
`incompatible_pair` share the "Analyze" question template, so the question
cannot tell them apart and the numbers decide (STYLE.md §5.3).
`incompatible_pair` is `beside` since 2026-09-28 (§8 B-2): its records are
beside records in the "Analyze" wording, and they keep the block's
exclusivity checks. The lanes sit in
one `value verdict` block: the value outcome is T-CRT with its two holes, the
label `no solution` is the `↔ False` statement. At a value record the linter
proves `¬ (∀ x, … ↔ False)` from the record (`refute: no solution`); at a
label record it proves that no guarded pair `(v1, v2)` makes the value
statement true (`refute: (value)`), which is exactly the case the guard
exists for. v2 wrote `incompatible_pair` as a value lane with the hole
`False` to pass a one-label rule that v2.1 judges per template group; that
disguise is gone. The beside lane `same_modulus_conflict` is in the block
too: its sibling asks same-modulus pairs in this group's shared wording
(§8 B-3), so its records carry the same exclusivity check.

The uniqueness proof (STYLE.md §5.4, the fixture lane `16.9 compatible_pair
incompatible_pair`) reads the residue `v1` at `x = R` and `x = R + M`, which
gives `v2 ∣ M`, then `M ∣ v2` from `x = v1` and `x = v1 + v2`, where the guard
`v1 < v2` makes `x % v2 = v1` true. No case split over `M`.

```lane
stage: 16.9
lane: compatible_pair incompatible_pair same_modulus_conflict
tool: lean
kind: value verdict
type: record
read: $0 mod $1 => ($0, $1)
hole-type: ℕ ; ℕ
type: no solution => label
op: search('Merge the', q) => crt_system_n(n1, n2, n3, n4)
op: crt_system(n1, n2, n3, n4)
```

```lane
stage: 16.9
lane: compatible_pair incompatible_pair same_modulus_conflict
tool: python
type: record
type: no solution => label
read: $0 mod $1 => ($0, $1)
op: search('modulo [0-9]+ are compatible', q) => crt_merge(n1, n3, n2, n3)
op: crt_merge(n1, n2, n3, n4)
```

```record
stage: 16.9
lane: compatible_pair
seed: 7
source: sampler
tool: lean
kind: value
tokens: 125
---
Analyze the non-coprime CRT system $x\equiv 6\pmod{10}$, $x\equiv 1\pmod{15}$.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 10 = 6 ∧ x % 15 = 1 ↔ x % 30 = 16) ∧ 16 < 30 := by
  constructor <;> omega
<|/tool|>
<|A|>16 mod 30<|/A|><|endoftext|>
```

```record
stage: 16.9
lane: compatible_pair
seed: 3
source: sampler
tool: python
kind: value
tokens: 93
---
Merge the congruence pair (4 mod 27, 49 mod 99).
Use Python.
<|tool|>python
import sympy
c = sympy.ntheory.modular.solve_congruence((4, 27), (49, 99))
print(c if c is not None else 'no solution')
<|/tool|>
<|A|>247 mod 297<|/A|><|endoftext|>
```

```record
stage: 16.9
lane: compatible_pair
seed: 372
source: sampler
tool: python
kind: value
tokens: 117
---
Analyze the non-coprime CRT system $x\equiv 23\pmod{40}$, $x\equiv 43\pmod{100}$.
Use Python.
<|tool|>python
import sympy
c = sympy.ntheory.modular.solve_congruence((23, 40), (43, 100))
print(c if c is not None else 'no solution')
<|/tool|>
<|A|>143 mod 200<|/A|><|endoftext|>
```

```record
stage: 16.9
lane: incompatible_pair
seed: 5
source: beside
tool: lean
kind: verdict
note: §8 B-2: an incompatible pair asked in the stage's shared wording (same system as the old seed's lane-only question)
tokens: 118
---
Analyze the non-coprime CRT system $x\equiv 22\pmod{40}$, $x\equiv 15\pmod{100}$.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ∀ x : ℕ, x % 40 = 22 ∧ x % 100 = 15 ↔ False := by
  intro x
  exact iff_false_intro (by omega)
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 16.9
lane: incompatible_pair
seed: 38
source: beside
tool: lean
kind: verdict
note: §8 B-2: an incompatible pair asked in the stage's shared wording (same system as the old seed's lane-only question)
tokens: 112
---
Analyze the non-coprime CRT system $x\equiv 3\pmod{18}$, $x\equiv 6\pmod{24}$.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ∀ x : ℕ, x % 18 = 3 ∧ x % 24 = 6 ↔ False := by
  intro x
  exact iff_false_intro (by omega)
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 16.9
lane: incompatible_pair
seed: 40005
source: beside
tool: python
kind: value
note: §8 B-2: an incompatible pair asked in the stage's shared wording (same instance as the lean beside record at seed 5; a fresh seed number since the record key is stage/seed/source without tool, L16)
tokens: 111
---
Analyze the non-coprime CRT system $x\equiv 22\pmod{40}$, $x\equiv 15\pmod{100}$.
Use Python.
<|tool|>python
import sympy
c = sympy.ntheory.modular.solve_congruence((22, 40), (15, 100))
print(c if c is not None else 'no solution')
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

`incompatible_pair` is beside (§8 B-2): 43 of its 69 draws in seeds 1-400
use a template that only no-solution lanes use, more than the half that
STYLE.md §6.4 lets a predicate drop without a maintainer ruling. Its records are
beside records: the system of an old seed whose question used a lane-only
template, asked in the stage's shared "Analyze" wording.

`same_modulus_conflict` has only lane-only templates, and its answer is
always `no solution`, so its records are beside records in the stage's shared
"Analyze" wording (§8 B-3).

```record
stage: 16.9
lane: same_modulus_conflict
seed: 2
source: beside
tool: lean
kind: verdict
note: §8 B-3: same-modulus pairs are asked in the stage's shared wording
tokens: 108
---
Analyze the non-coprime CRT system $x\equiv 0\pmod{6}$, $x\equiv 1\pmod{6}$.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ∀ x : ℕ, x % 6 = 0 ∧ x % 6 = 1 ↔ False := by
  intro x
  exact iff_false_intro (by omega)
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 16.9
lane: same_modulus_conflict
seed: 40006
source: beside
tool: python
kind: value
note: §8 B-3: same-modulus pairs are asked in the stage's shared wording (same instance as the lean beside record at seed 2; a fresh seed number, L16)
tokens: 101
---
Analyze the non-coprime CRT system $x\equiv 0\pmod{6}$, $x\equiv 1\pmod{6}$.
Use Python.
<|tool|>python
import sympy
c = sympy.ntheory.modular.solve_congruence((0, 6), (1, 6))
print(c if c is not None else 'no solution')
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 16.9
lane: same_modulus_conflict
seed: 228
source: beside
tool: lean
kind: verdict
note: §8 B-3: same-modulus pairs are asked in the stage's shared wording
tokens: 120
---
Analyze the non-coprime CRT system $x\equiv 84\pmod{100}$, $x\equiv 86\pmod{100}$.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ∀ x : ℕ, x % 100 = 84 ∧ x % 100 = 86 ↔ False := by
  intro x
  exact iff_false_intro (by omega)
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

23.3 has three congruences. Every old question prints a `case:` tag that
names the lane and writes the system as a tuple (§8 B-16), so all four lanes
are beside. The beside questions write the draw's own system as congruences,
in the sibling's shared wording, so the four lanes form one template group
there and share one block. Two records of a lane use two different systems
(REVIEW-1 m-12).

```lane
stage: 23.3
lane: compatible_graph incompatible_graph duplicate_node shared_gcd_chain
tool: lean
kind: value verdict
type: record
read: $0 mod $1 => ($0, $1)
hole-type: ℕ ; ℕ
type: no solution => label
op: crt_system(n1, n2, n3, n4, n5, n6)
```

```record
stage: 23.3
lane: compatible_graph
seed: 2
source: beside
tool: lean
kind: value
note: §8 B-16: no case tag; the congruences are written as congruences (the draw's own system)
tokens: 140
---
Check pairwise shared-gcd compatibility for the CRT system $x\equiv 2\pmod{6}$, $x\equiv 8\pmod{9}$, $x\equiv 8\pmod{10}$.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 6 = 2 ∧ x % 9 = 8 ∧ x % 10 = 8 ↔ x % 90 = 8) ∧ 8 < 90 := by
  constructor <;> omega
<|/tool|>
<|A|>8 mod 90<|/A|><|endoftext|>
```

```record
stage: 23.3
lane: compatible_graph
seed: 28
source: beside
tool: lean
kind: value
note: §8 B-16: no case tag; the congruences are written as congruences (the draw's own system)
tokens: 146
---
Decide whether the three congruence nodes merge into one residue class: $x\equiv 2\pmod{6}$, $x\equiv 5\pmod{9}$, $x\equiv 4\pmod{10}$.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 6 = 2 ∧ x % 9 = 5 ∧ x % 10 = 4 ↔ x % 90 = 14) ∧ 14 < 90 := by
  constructor <;> omega
<|/tool|>
<|A|>14 mod 90<|/A|><|endoftext|>
```

```record
stage: 23.3
lane: incompatible_graph
seed: 1
source: beside
tool: lean
kind: verdict
note: §8 B-16: no case tag; the congruences are written as congruences (the draw's own system)
tokens: 130
---
Check pairwise shared-gcd compatibility for the CRT system $x\equiv 2\pmod{6}$, $x\equiv 8\pmod{9}$, $x\equiv 5\pmod{12}$.
<|tool|>lean
import Mathlib
theorem t : ∀ x : ℕ, x % 6 = 2 ∧ x % 9 = 8 ∧ x % 12 = 5 ↔ False := by
  intro x
  exact iff_false_intro (by omega)
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 23.3
lane: duplicate_node
seed: 5
source: beside
tool: lean
kind: value
note: §8 B-16: no case tag; the congruences are written as congruences (the draw's own system)
tokens: 140
---
Audit a three-node CRT compatibility graph for $x\equiv 2\pmod{6}$, $x\equiv 2\pmod{6}$, $x\equiv 5\pmod{9}$.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 6 = 2 ∧ x % 6 = 2 ∧ x % 9 = 5 ↔ x % 18 = 14) ∧ 14 < 18 := by
  constructor <;> omega
<|/tool|>
<|A|>14 mod 18<|/A|><|endoftext|>
```

```record
stage: 23.3
lane: duplicate_node
seed: 7
source: beside
tool: lean
kind: value
note: §8 B-16: no case tag; the congruences are written as congruences (the draw's own system)
tokens: 141
---
Decide whether the three congruence nodes merge into one residue class: $x\equiv 2\pmod{6}$, $x\equiv 2\pmod{6}$, $x\equiv 8\pmod{9}$.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 6 = 2 ∧ x % 6 = 2 ∧ x % 9 = 8 ↔ x % 18 = 8) ∧ 8 < 18 := by
  constructor <;> omega
<|/tool|>
<|A|>8 mod 18<|/A|><|endoftext|>
```

```record
stage: 23.3
lane: shared_gcd_chain
seed: 9
source: beside
tool: lean
kind: value
note: §8 B-16: no case tag; the congruences are written as congruences (the draw's own system)
tokens: 145
---
Reject or merge a CRT graph after checking every edge ($x\equiv 6\pmod{8}$, $x\equiv 2\pmod{12}$, $x\equiv 2\pmod{18}$).
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 8 = 6 ∧ x % 12 = 2 ∧ x % 18 = 2 ↔ x % 72 = 38) ∧ 38 < 72 := by
  constructor <;> omega
<|/tool|>
<|A|>38 mod 72<|/A|><|endoftext|>
```

```record
stage: 23.3
lane: shared_gcd_chain
seed: 44
source: beside
tool: lean
kind: value
note: §8 B-16: no case tag; the congruences are written as congruences (the draw's own system)
tokens: 150
---
Decide whether the three congruence nodes merge into one residue class: $x\equiv 6\pmod{8}$, $x\equiv 2\pmod{12}$, $x\equiv 14\pmod{18}$.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 8 = 6 ∧ x % 12 = 2 ∧ x % 18 = 14 ↔ x % 72 = 14) ∧ 14 < 72 := by
  constructor <;> omega
<|/tool|>
<|A|>14 mod 72<|/A|><|endoftext|>
```

### 5.2 T-LIN: linear congruences (16.10, 23.2)

```text
(Finset.range m).filter (fun x : ℕ => a * x % m = b % m) = S
proof: decide +kernel
```

`S` is the solution set in `[0, m)`: `{u}` for an inverse, `∅` for "no
inverse" and "no solution", the full list for the many lane. This is the
find-all form of STYLE.md §5.6 over a finite search range: the empty set is a
value of the same hole type, not a verdict outcome, so the three lanes share
one statement and differ only in the hole (§9 S-3). They share every
question template (§1), so they share one lane block. The congruence is
written `a * x % m = b % m`, which is the definition of `Nat.ModEq` unfolded
(STYLE.md §5.6, no `[MOD`). The right side keeps `% m` because the
question's `b` is not always below `m`: `b ≥ m` in 51 of 120 many-lane draws
of 16.10 and 45 of 156 of 23.2 (`12x ≡ 24 (mod 12)`, §8 B-8). One form for
the three lanes costs 3 tokens on an inverse record (`% 101`) and saves a
second template.

`read:` maps the guess to the set: `{$0} => {$0}` for a set answer, `$0 => {$0}` for an inverse,
`no inverse => set()` and `no solution => set()` for the empty set. The
question writes `x`, so the filter variable is `x`.

```lane
stage: 16.10
lane: inverse_exists inverse_blocked linear_congruence_many
tool: lean
kind: value
type: set
read: no inverse => set()
read: {$0} => {$0}
read: $0 => {$0}
hole-type: Finset ℕ
op: linear_congruence_set(n1, n2, n3)
exclude: search('zero, one, or many', q)
```

```record
stage: 16.10
lane: inverse_exists
seed: 1
source: sampler
tool: lean
kind: value
tokens: 91
---
Solve or reject the modular equation $99x=1$ mod 25.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 25).filter (fun x : ℕ => 99 * x % 25 = 1 % 25) = {24} := by
  decide +kernel
<|/tool|>
<|A|>24<|/A|><|endoftext|>
```

```record
stage: 16.10
lane: inverse_exists
seed: 2
source: sampler
tool: lean
kind: value
tokens: 88
---
Audit the inverse legality before solving $2x\equiv 1\pmod{7}$.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 7).filter (fun x : ℕ => 2 * x % 7 = 1 % 7) = {4} := by
  decide +kernel
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 16.10
lane: inverse_blocked
seed: 25
source: sampler
tool: lean
kind: value
tokens: 94
---
List the valid residue classes for $2x\equiv 1$ modulo 100.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 100).filter (fun x : ℕ => 2 * x % 100 = 1 % 100) = ∅ := by
  decide +kernel
<|/tool|>
<|A|>no inverse<|/A|><|endoftext|>
```

```record
stage: 16.10
lane: inverse_blocked
seed: 295
source: sampler
tool: lean
kind: value
tokens: 98
---
Audit the inverse legality before solving $10x\equiv 1\pmod{100}$.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 100).filter (fun x : ℕ => 10 * x % 100 = 1 % 100) = ∅ := by
  decide +kernel
<|/tool|>
<|A|>no inverse<|/A|><|endoftext|>
```

```record
stage: 16.10
lane: linear_congruence_many
seed: 5
source: sampler
tool: lean
kind: value
tokens: 167
---
Apply the gcd gate to $12x\equiv 24\pmod{12}$.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 12).filter (fun x : ℕ => 12 * x % 12 = 24 % 12) = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11} := by
  decide +kernel
<|/tool|>
<|A|>{0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11}<|/A|><|endoftext|>
```

```record
stage: 16.10
lane: linear_congruence_many
seed: 10
source: sampler
tool: lean
kind: value
tokens: 133
---
Apply the gcd gate to $8x\equiv 40\pmod{8}$.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 8).filter (fun x : ℕ => 8 * x % 8 = 40 % 8) = {0, 1, 2, 3, 4, 5, 6, 7} := by
  decide +kernel
<|/tool|>
<|A|>{0, 1, 2, 3, 4, 5, 6, 7}<|/A|><|endoftext|>
```

23.2's none lane is beside: its own bank states the verdict or omits operands
(§8 B-15). The corrected question is 16.10's shared "Solve or reject"
template with the draw's own operands, so in the sibling the lane joins the
T-LIN group and its block.

```lane
stage: 23.2
lane: inverse_exists inverse_blocked linear_congruence_many linear_congruence_none
tool: lean
kind: value
type: set
read: no inverse => set()
read: no solution => set()
read: {$0} => {$0}
read: $0 => {$0}
hole-type: Finset ℕ
op: linear_congruence_set(n1, n2, n3)
exclude: search('zero, one, or many', q)
```

```record
stage: 23.2
lane: inverse_exists
seed: 2
source: sampler
tool: lean
kind: value
tokens: 89
---
Solve or reject the modular equation $2x=1$ mod 101.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 101).filter (fun x : ℕ => 2 * x % 101 = 1 % 101) = {51} := by
  decide +kernel
<|/tool|>
<|A|>51<|/A|><|endoftext|>
```

```record
stage: 23.2
lane: inverse_exists
seed: 24
source: sampler
tool: lean
kind: value
tokens: 98
---
Use the coefficient-modulus gcd to resolve $11x\equiv 1$ modulo 101.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 101).filter (fun x : ℕ => 11 * x % 101 = 1 % 101) = {46} := by
  decide +kernel
<|/tool|>
<|A|>46<|/A|><|endoftext|>
```

```record
stage: 23.2
lane: inverse_blocked
seed: 5
source: sampler
tool: lean
kind: value
tokens: 89
---
Apply the gcd gate to $24x\equiv 1\pmod{99}$.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 99).filter (fun x : ℕ => 24 * x % 99 = 1 % 99) = ∅ := by
  decide +kernel
<|/tool|>
<|A|>no inverse<|/A|><|endoftext|>
```

```record
stage: 23.2
lane: inverse_blocked
seed: 35
source: sampler
tool: lean
kind: value
tokens: 92
---
Audit the inverse legality before solving $4x\equiv 1\pmod{100}$.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 100).filter (fun x : ℕ => 4 * x % 100 = 1 % 100) = ∅ := by
  decide +kernel
<|/tool|>
<|A|>no inverse<|/A|><|endoftext|>
```

```record
stage: 23.2
lane: linear_congruence_many
seed: 3
source: sampler
tool: lean
kind: value
tokens: 113
---
Find the solution set for $4x=8$ after the gcd divisibility check mod 24.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 24).filter (fun x : ℕ => 4 * x % 24 = 8 % 24) = {2, 8, 14, 20} := by
  decide +kernel
<|/tool|>
<|A|>{2, 8, 14, 20}<|/A|><|endoftext|>
```

```record
stage: 23.2
lane: linear_congruence_many
seed: 121
source: sampler
tool: lean
kind: value
tokens: 264
---
Use the coefficient-modulus gcd to resolve $24x\equiv 120$ modulo 24.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 24).filter (fun x : ℕ => 24 * x % 24 = 120 % 24) = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23} := by
  decide +kernel
<|/tool|>
<|A|>{0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23}<|/A|><|endoftext|>
```

```record
stage: 23.2
lane: linear_congruence_none
seed: 9
source: beside
tool: lean
kind: value
note: §8 B-15: the none lane is asked in the shared 16.10 wording, with every operand
tokens: 83
---
Solve or reject the modular equation $6x=7$ mod 12.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 12).filter (fun x : ℕ => 6 * x % 12 = 7 % 12) = ∅ := by
  decide +kernel
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 23.2
lane: linear_congruence_none
seed: 11
source: beside
tool: lean
kind: value
note: §8 B-15: the none lane is asked in the shared 16.10 wording, with every operand (the modulus 24 is the draw's own, read from its DSL given: line; its question omits it)
tokens: 87
---
Solve or reject the modular equation $24x=17$ mod 24.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 24).filter (fun x : ℕ => 24 * x % 24 = 17 % 24) = ∅ := by
  decide +kernel
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 23.2
lane: linear_congruence_none
seed: 227
source: beside
tool: lean
kind: value
note: §8 B-15: the none lane is asked in the shared 16.10 wording, with every operand
tokens: 91
---
Solve or reject the modular equation $12x=11$ mod 100.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 100).filter (fun x : ℕ => 12 * x % 100 = 11 % 100) = ∅ := by
  decide +kernel
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

16.10's three lanes share the Python channel's shared "modular equation"
wording too (W2-B3 pass 2), and L53 (v2.2) requires one block since all
three share templates: `inverse_exists`, `inverse_blocked` and
`linear_congruence_many` are the same computation (solve `ax≡b mod m`),
differing only in the size of the residue set (1, 0, or many), so one
unified program prints the real residues on every draw, as a list in
ascending order (a Python `int` set prints in table order, `{33, 3, 9, 15, 21, 27}`:
L98, DESIGN-GUIDE N-3), and three `read:` lines
fold the three DSL answer shapes (a bare int, `no inverse`, a set literal)
into the one comparator type `set`. The excluded template matches the lean
row (§8 B-5).

```lane
stage: 16.10
lane: inverse_exists inverse_blocked linear_congruence_many
tool: python
exclude: search('has zero, one, or many classes', q)
type: set
read: no inverse => EmptySet
read: no solution => EmptySet
read: {$0} => {$0}
read: $0 => {$0}
op: congruence_solutions(m1, n3)
```

```record
stage: 16.10
lane: inverse_exists
seed: 3
source: sampler
tool: python
kind: value
tokens: 91
---
Use the coefficient-modulus gcd to resolve $11x\equiv 1$ modulo 25.
Use Python.
<|tool|>python
import math
import sympy
print(sympy.FiniteSet(*({pow(11, -1, 25)} if math.gcd(11, 25) == 1 else set())))
<|/tool|>
<|A|>16<|/A|><|endoftext|>
```

```record
stage: 16.10
lane: inverse_exists
seed: 14
source: sampler
tool: python
kind: value
tokens: 65
---
List the valid residue classes for $24x\equiv 1$ modulo 25.
Use Python.
<|tool|>python
import sympy
print(sympy.FiniteSet(sympy.mod_inverse(24, 25)))
<|/tool|>
<|A|>24<|/A|><|endoftext|>
```

```record
stage: 16.10
lane: inverse_exists
seed: 18
source: sampler
tool: python
kind: value
tokens: 78
---
Find the solution set for $99x=1$ after the gcd divisibility check mod 7.
Use Python.
<|tool|>python
import sympy
print(sympy.FiniteSet(*(x for x in range(7) if (99 * x - 1) % 7 == 0)))
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 16.10
lane: inverse_blocked
seed: 13
source: sampler
tool: python
kind: value
tokens: 83
---
Use the coefficient-modulus gcd to resolve $24x\equiv 1$ modulo 12.
Use Python.
<|tool|>python
import sympy
print(sympy.FiniteSet(*(x for x in range(12) if (24 * x - 1) % 12 == 0)))
<|/tool|>
<|A|>no inverse<|/A|><|endoftext|>
```

```record
stage: 16.10
lane: inverse_blocked
seed: 11
source: sampler
tool: python
kind: value
tokens: 85
---
Find the solution set for $24x=1$ after the gcd divisibility check mod 100.
Use Python.
<|tool|>python
import sympy
print(sympy.FiniteSet(*(x for x in range(100) if (24 * x - 1) % 100 == 0)))
<|/tool|>
<|A|>no inverse<|/A|><|endoftext|>
```

```record
stage: 16.10
lane: inverse_blocked
seed: 12
source: sampler
tool: python
kind: value
tokens: 89
---
Audit the inverse legality before solving $24x\equiv 1\pmod{12}$.
Use Python.
<|tool|>python
import math
import sympy
print(sympy.FiniteSet(*({pow(24, -1, 12)} if math.gcd(24, 12) == 1 else set())))
<|/tool|>
<|A|>no inverse<|/A|><|endoftext|>
```

```record
stage: 16.10
lane: linear_congruence_many
seed: 19
source: sampler
tool: python
kind: value
tokens: 130
---
Solve or reject the modular equation $24x=72$ mod 8.
Use Python.
<|tool|>python
import sympy
s, _, g = sympy.gcdex(24, 8)
print(sympy.FiniteSet(*({(s * (72 // g) + k * (8 // g)) % 8 for k in range(g)} if 72 % g == 0 else set())))
<|/tool|>
<|A|>{0, 1, 2, 3, 4, 5, 6, 7}<|/A|><|endoftext|>
```

```record
stage: 16.10
lane: linear_congruence_many
seed: 42
source: sampler
tool: python
kind: value
tokens: 78
---
List the valid residue classes for $2x\equiv 4$ modulo 8.
Use Python.
<|tool|>python
import sympy
print(sympy.FiniteSet(*(x for x in range(8) if (2 * x - 4) % 8 == 0)))
<|/tool|>
<|A|>{2, 6}<|/A|><|endoftext|>
```

```record
stage: 16.10
lane: linear_congruence_many
seed: 53
source: sampler
tool: python
kind: value
tokens: 146
---
Find the solution set for $4x=20$ after the gcd divisibility check mod 100.
Use Python.
<|tool|>python
import math
import sympy
g = math.gcd(4, 100)
print(sympy.FiniteSet(*({(pow(4 // g, -1, 100 // g) * (20 // g) + k * (100 // g)) % 100 for k in range(g)} if 20 % g == 0 else set())))
<|/tool|>
<|A|>{5, 30, 55, 80}<|/A|><|endoftext|>
```

### 5.3 The gated residue (16.11, 23.1)

```text
Nat.Coprime b m ∧ b ^ e % m = r                    (Euler, a residue: hole r)
¬ ∃ r : ℕ, Nat.Coprime b m ∧ b ^ e % m = r         (Euler, rejected: label Euler invalid)
Nat.Prime p ∧ b ^ e % p = r                        (Fermat: hole r)
Nat.Prime p ∧ Nat.factorial (p - 1) % p = r        (Wilson, beside: hole r)
proof: decide +kernel; the rejection: rintro ⟨r, h1, h2⟩ / exact absurd h1 (by decide +kernel)
```

This is STYLE.md §5.6's one form for a gated modular value (v2.1, item l).
The question asks for the residue of `b^e` by the legal theorem move, or for
a rejection ("compute or reject it", "finish the modular calculation or
rejection"). The gate is the first conjunct, the residue the second. Both
outcomes state every given, the exponent included (L31).

`euler_valid` and `euler_invalid` share all three question templates, and
`gcd(b, m)` decides the outcome, so they are one template group and one
`value verdict` block (STYLE.md §5.3). A value record refutes the rejection
by exhibiting its own residue (`refute: Euler invalid => exact fun h => h ⟨?1,
t⟩`); a rejection record refutes every residue value (`refute: (value)`),
because the gate conjunct is false whatever `r` is. v2 wrote both lanes as
`(Finset.range m).filter (fun n : ℕ => Nat.Coprime b m ∧ b ^ e % m = n) = S`
with `S = {r}` or `∅`, only to dodge v2's one-label rule; it cost 22-37 more
tokens and hid the label inside a value slot. Largest records: `euler_valid`
123 → 99 tokens, `euler_invalid` 120 → 131 (the rejection is 11 tokens
longer than the filter with `∅`), `fermat_prime` 117 → 89.

`fermat_prime` has private templates and never rejects in seeds 1-400. It
takes STYLE.md §5.6's Fermat form, whose gate is `Nat.Prime p`. The
`wilson_prime` sibling (beside) takes the Wilson form.

Template "Resolve the modular theorem gate for base=…, exponent=…, modulus=…
before computing the residue" is excluded from both euler lanes (§8 B-10). In
the invalid lane it asks for a residue and gets a rejection. Excluding it
from the invalid lane only would leave it in the Lean channel with valid
answers only (33 draws), so a Lean-phrased question on that template would
never need the gate. The exclusion is therefore on both lanes, and in v2.1
it is one predicate of their shared block.

```lane
stage: 16.11
lane: euler_valid euler_invalid
tool: lean
kind: value verdict
type: int
hole-type: ℕ
type: Euler invalid => label
op: euler_residue(n1, n2, n3)
exclude: search('before computing the residue', q)
```

```record
stage: 16.11
lane: euler_valid
seed: 10
source: sampler
tool: lean
kind: value
tokens: 87
---
Select the legal Euler/Fermat/Wilson move for base=7, exponent=999, modulus=27 and compute or reject it.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : Nat.Coprime 7 27 ∧ 7 ^ 999 % 27 = 1 := by
  decide +kernel
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 16.11
lane: euler_valid
seed: 201
source: sampler
tool: lean
kind: value
tokens: 95
---
Select the legal Euler/Fermat/Wilson move for base=11, exponent=101, modulus=100 and compute or reject it.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : Nat.Coprime 11 100 ∧ 11 ^ 101 % 100 = 11 := by
  decide +kernel
<|/tool|>
<|A|>11<|/A|><|endoftext|>
```

```record
stage: 16.11
lane: euler_invalid
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 120
---
Select the legal Euler/Fermat/Wilson move for base=2, exponent=99, modulus=24 and compute or reject it.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ r : ℕ, Nat.Coprime 2 24 ∧ 2 ^ 99 % 24 = r := by
  rintro ⟨r, h1, h2⟩
  exact absurd h1 (by decide +kernel)
<|/tool|>
<|A|>Euler invalid<|/A|><|endoftext|>
```

```record
stage: 16.11
lane: euler_invalid
seed: 120
source: sampler
tool: lean
kind: verdict
tokens: 125
---
Select the legal Euler/Fermat/Wilson move for base=24, exponent=100, modulus=10 and compute or reject it.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ r : ℕ, Nat.Coprime 24 10 ∧ 24 ^ 100 % 10 = r := by
  rintro ⟨r, h1, h2⟩
  exact absurd h1 (by decide +kernel)
<|/tool|>
<|A|>Euler invalid<|/A|><|endoftext|>
```

W-B3 pass 3 (2026-10-08) makes the template group dual (STYLE.md §6.1 v2.4,
R-C; T-012: the question ends with `Use Python.` or `Use Lean.`). The Python
op `euler_residue` (`ops/numtheory.py`) writes the gate and the residue in one
conditional expression, `pow(b, e, m) if math.gcd(b, m) == 1 else 'Euler
invalid'`, with `b ** e % m` (exponent at most 10^5) and `sympy.Mod(b ** e,
m)` as the other two shapes. It never reduces the exponent by φ(m): that is
the method the question names, and the program checks the definition (STYLE
§4.3). The reference oracle reduces by φ(m), another route.

```lane
stage: 16.11
lane: euler_valid euler_invalid
tool: python
type: int
type: Euler invalid => label
op: euler_residue(n1, n2, n3)
exclude: search('before computing the residue', q)
```

```record
stage: 16.11
lane: euler_invalid
seed: 8
source: sampler
tool: python
kind: value
tokens: 95
---
Select the legal Euler/Fermat/Wilson move for base=10, exponent=24, modulus=12 and compute or reject it.
Use Python.
<|tool|>python
import math
import sympy
print(sympy.Mod(10 ** 24, 12) if math.gcd(10, 12) == 1 else 'Euler invalid')
<|/tool|>
<|A|>Euler invalid<|/A|><|endoftext|>
```

```record
stage: 16.11
lane: euler_invalid
seed: 20
source: sampler
tool: python
kind: value
tokens: 81
---
Audit the theorem preconditions in base=2, exponent=99, modulus=12, then finish the modular calculation or rejection.
Use Python.
<|tool|>python
import math
print(2 ** 99 % 12 if math.gcd(2, 12) == 1 else 'Euler invalid')
<|/tool|>
<|A|>Euler invalid<|/A|><|endoftext|>
```

```record
stage: 16.11
lane: euler_valid
seed: 2
source: sampler
tool: python
kind: value
tokens: 89
---
Select the legal Euler/Fermat/Wilson move for base=2, exponent=100, modulus=9 and compute or reject it.
Use Python.
<|tool|>python
import math
import sympy
print(sympy.Mod(2 ** 100, 9) if math.gcd(2, 9) == 1 else 'Euler invalid')
<|/tool|>
<|A|>7<|/A|><|endoftext|>
```

```record
stage: 16.11
lane: euler_valid
seed: 6
source: sampler
tool: python
kind: value
tokens: 81
---
Select the legal Euler/Fermat/Wilson move for base=7, exponent=24, modulus=27 and compute or reject it.
Use Python.
<|tool|>python
import math
print(7 ** 24 % 27 if math.gcd(7, 27) == 1 else 'Euler invalid')
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

```lane
stage: 16.11
lane: fermat_prime
tool: lean
kind: value
type: int
hole-type: ℕ
op: fermat_residue(n1, n2, n3)
```

```record
stage: 16.11
lane: fermat_prime
seed: 7
source: sampler
tool: lean
kind: value
tokens: 78
---
Select the legal Euler/Fermat/Wilson move for prime=7, base=24, exponent=6 and compute or reject it.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : Nat.Prime 7 ∧ 24 ^ 6 % 7 = 1 := by
  decide +kernel
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 16.11
lane: fermat_prime
seed: 285
source: sampler
tool: lean
kind: value
tokens: 85
---
Select the legal Euler/Fermat/Wilson move for prime=13, base=24, exponent=100 and compute or reject it.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : Nat.Prime 13 ∧ 24 ^ 100 % 13 = 3 := by
  decide +kernel
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

W-B3 pass 3: the Python half is `powmod(b, e, p)`, the op of 16.3. The
questions write `prime=p, base=b, exponent=e`, so the op reads n2, n3, n1. No
draw of seeds 1-400 rejects (the prime is the modulus), so the program prints
the residue only; a `sympy.isprime` gate would print a label (`Fermat
invalid`) that no DSL answer of the lane ever writes.

```lane
stage: 16.11
lane: fermat_prime
tool: python
type: int
op: powmod(n2, n3, n1)
```

```record
stage: 16.11
lane: fermat_prime
seed: 5
source: sampler
tool: python
kind: value
tokens: 63
---
Resolve the modular theorem gate for prime=11, base=24, exponent=10 before computing the residue.
Use Python.
<|tool|>python
import sympy
print(sympy.Mod(24 ** 10, 11))
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 16.11
lane: fermat_prime
seed: 13
source: sampler
tool: python
kind: value
tokens: 56
---
Audit the theorem preconditions in prime=11, base=3, exponent=21, then finish the modular calculation or rejection.
Use Python.
<|tool|>python
print(3 ** 21 % 11)
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

`wilson_prime` is beside: no template names the quantity to compute (§8
B-9). The sibling writes `(p-1)!`, and the gate is the hypothesis of Wilson's
theorem, `Nat.Prime p`.

```lane
stage: 16.11
lane: wilson_prime
tool: lean
kind: value
type: int
hole-type: ℕ
op: wilson_residue(n1, n3)
```

```record
stage: 16.11
lane: wilson_prime
seed: 9
source: beside
tool: lean
kind: value
note: §8 B-9: the question names the quantity (p − 1)!
tokens: 83
---
Resolve the modular theorem gate for prime=17 before computing the residue of $(17-1)!$ modulo 17.
<|tool|>lean
import Mathlib
theorem t : Nat.Prime 17 ∧ Nat.factorial (17 - 1) % 17 = 16 := by
  decide +kernel
<|/tool|>
<|A|>16<|/A|><|endoftext|>
```

```record
stage: 16.11
lane: wilson_prime
seed: 68
source: beside
tool: lean
kind: value
note: §8 B-9: the question names the quantity (p − 1)!
tokens: 89
---
Audit the theorem preconditions in prime=101, then compute $(101-1)!$ modulo 101.
<|tool|>lean
import Mathlib
theorem t : Nat.Prime 101 ∧ Nat.factorial (101 - 1) % 101 = 100 := by
  decide +kernel
<|/tool|>
<|A|>100<|/A|><|endoftext|>
```

```lane
stage: 23.1
lane: euler_valid euler_invalid
tool: lean
kind: value verdict
type: int
hole-type: ℕ
type: Euler invalid => label
op: euler_residue(n1, n2, n3)
exclude: search('before computing the residue', q)
```

```record
stage: 23.1
lane: euler_valid
seed: 201
source: sampler
tool: lean
kind: value
tokens: 91
---
Select the legal Euler/Fermat/Wilson move for base=11, exponent=101, modulus=100 and compute or reject it.
<|tool|>lean
import Mathlib
theorem t : Nat.Coprime 11 100 ∧ 11 ^ 101 % 100 = 11 := by
  decide +kernel
<|/tool|>
<|A|>11<|/A|><|endoftext|>
```

```record
stage: 23.1
lane: euler_invalid
seed: 120
source: sampler
tool: lean
kind: verdict
tokens: 121
---
Select the legal Euler/Fermat/Wilson move for base=24, exponent=100, modulus=10 and compute or reject it.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ r : ℕ, Nat.Coprime 24 10 ∧ 24 ^ 100 % 10 = r := by
  rintro ⟨r, h1, h2⟩
  exact absurd h1 (by decide +kernel)
<|/tool|>
<|A|>Euler invalid<|/A|><|endoftext|>
```

```lane
stage: 23.1
lane: fermat_prime
tool: lean
kind: value
type: int
hole-type: ℕ
op: fermat_residue(n1, n2, n3)
```

```record
stage: 23.1
lane: fermat_prime
seed: 285
source: sampler
tool: lean
kind: value
tokens: 81
---
Select the legal Euler/Fermat/Wilson move for prime=13, base=24, exponent=100 and compute or reject it.
<|tool|>lean
import Mathlib
theorem t : Nat.Prime 13 ∧ 24 ^ 100 % 13 = 3 := by
  decide +kernel
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

```lane
stage: 23.1
lane: wilson_prime
tool: lean
kind: value
type: int
hole-type: ℕ
op: wilson_residue(n1, n3)
```

```record
stage: 23.1
lane: wilson_prime
seed: 68
source: beside
tool: lean
kind: value
note: §8 B-9: the question names the quantity (p − 1)!
tokens: 89
---
Audit the theorem preconditions in prime=101, then compute $(101-1)!$ modulo 101.
<|tool|>lean
import Mathlib
theorem t : Nat.Prime 101 ∧ Nat.factorial (101 - 1) % 101 = 100 := by
  decide +kernel
<|/tool|>
<|A|>100<|/A|><|endoftext|>
```

### 5.4 T-SQT and T-SQE: square residues (16.13, 23.5)

```text
(Finset.range m).image (fun n : ℕ => n ^ 2 % m) = S        (full_residue_table)
∃ x : ZMod m, x ^ 2 = c   or   ¬ ∃ x : ZMod m, x ^ 2 = c    (target lanes, beside)
proof: decide +kernel
```

The table questions name no variable ("List all square residues modulo 5"),
so the image variable is `n` (STYLE.md §5.2; v1 wrote `x`). The target
questions write `x^2`, so the existence statement keeps `x`. The target lanes
are beside (§8 B-12 to B-14): each old lane has a private bank and one
constant answer. In the sibling they share one neutral bank, so they share
one block, and the verdict table is `P` / `¬ P` (STYLE.md §5.3), so each
record's own proof refutes the other label. The statements carry no
hypothesis, so no `witness:` is needed.

```lane
stage: 16.13
lane: full_residue_table
tool: lean
kind: value
type: set
hole-type: Finset ℕ
op: square_residue_table(n1)
```

```record
stage: 16.13
lane: full_residue_table
seed: 6
source: sampler
tool: lean
kind: value
tokens: 84
---
Build the complete square table for modulus 5.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 5).image (fun n : ℕ => n ^ 2 % 5) = {0, 1, 4} := by
  decide +kernel
<|/tool|>
<|A|>{0, 1, 4}<|/A|><|endoftext|>
```

```record
stage: 16.13
lane: full_residue_table
seed: 10
source: sampler
tool: lean
kind: value
tokens: 90
---
Build the complete square table for modulus 9.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 9).image (fun n : ℕ => n ^ 2 % 9) = {0, 1, 4, 7} := by
  decide +kernel
<|/tool|>
<|A|>{0, 1, 4, 7}<|/A|><|endoftext|>
```

W-B3 pass 3: the Python half is `square_residue_table(m)`, the Lean op's
namesake (ops/numtheory.py): the squares mod m by `x ** 2 % m` or `pow(x, 2,
m)`, the residues `is_quad_residue` or `sqrt_mod` accepts, the library's
`sympy.quadratic_residues(m)` (the API map's 16.13 host), or for an odd prime
m the residues whose Legendre symbol is not −1, printed through
`sympy.FiniteSet`. It reuses the four emitters of band 8's `square_residues`
and adds the last two; a new emitter on `square_residues` itself would move
the variant every 8.1 draw key picks.

```lane
stage: 16.13
lane: full_residue_table
tool: python
type: set
op: square_residue_table(n1)
```

```record
stage: 16.13
lane: full_residue_table
seed: 2
source: sampler
tool: python
kind: value
tokens: 63
---
List all square residues modulo 5.
Use Python.
<|tool|>python
import sympy
print(sympy.FiniteSet(*(pow(x, 2, 5) for x in range(5))))
<|/tool|>
<|A|>{0, 1, 4}<|/A|><|endoftext|>
```

```record
stage: 16.13
lane: full_residue_table
seed: 5
source: sampler
tool: python
kind: value
tokens: 67
---
Square every residue class modulo 16 and collect the outputs.
Use Python.
<|tool|>python
import sympy
print(sympy.FiniteSet(*sympy.quadratic_residues(16)))
<|/tool|>
<|A|>{0, 1, 4, 9}<|/A|><|endoftext|>
```

```record
stage: 16.13
lane: full_residue_table
seed: 116
source: sampler
tool: python
kind: value
tokens: 88
---
Square every residue class modulo 11 and collect the outputs.
Use Python.
<|tool|>python
import sympy
print(sympy.FiniteSet(*(r for r in range(11) if sympy.sqrt_mod(r, 11) is not None)))
<|/tool|>
<|A|>{0, 1, 3, 4, 5, 9}<|/A|><|endoftext|>
```

```lane
stage: 16.13
lane: small_table legendre_reject zero_residue
tool: lean
kind: verdict
type: solution exists => label
type: no solution => label
op: square_mod_verdict(n2, n3)
```

```record
stage: 16.13
lane: small_table
seed: 49
source: beside
tool: lean
kind: verdict
note: §8 B-12: shared neutral target wording; targets drawn from squares and non-squares
tokens: 62
---
Decide whether x^2 can hit 2 modulo 11.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ x : ZMod 11, x ^ 2 = 2 := by
  decide +kernel
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 16.13
lane: small_table
seed: 1
source: beside
tool: lean
kind: verdict
note: §8 B-12: shared neutral target wording; target changed from 3 to 2, a square modulo 7, because the old lane draws non-squares only
tokens: 58
---
Decide whether x^2 can hit 2 modulo 7.
<|tool|>lean
import Mathlib
theorem t : ∃ x : ZMod 7, x ^ 2 = 2 := by
  decide +kernel
<|/tool|>
<|A|>solution exists<|/A|><|endoftext|>
```

```record
stage: 16.13
lane: legendre_reject
seed: 7
source: beside
tool: lean
kind: verdict
note: §8 B-13: neutral wording; targets drawn from residues and nonresidues
tokens: 62
---
Decide whether x^2 can hit 8 modulo 11.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ x : ZMod 11, x ^ 2 = 8 := by
  decide +kernel
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 16.13
lane: legendre_reject
seed: 3
source: beside
tool: lean
kind: verdict
note: §8 B-13: neutral wording; target changed from 8 to 7, a residue modulo 19, because the old lane draws nonresidues only
tokens: 64
---
Use the prime-modulus residue test on x^2 == 7 mod 19.
<|tool|>lean
import Mathlib
theorem t : ∃ x : ZMod 19, x ^ 2 = 7 := by
  decide +kernel
<|/tool|>
<|A|>solution exists<|/A|><|endoftext|>
```

```record
stage: 16.13
lane: zero_residue
seed: 9
source: beside
tool: lean
kind: verdict
note: §8 B-14: target 0 is asked in the shared target wording
tokens: 58
---
Decide whether x^2 can hit 0 modulo 9.
<|tool|>lean
import Mathlib
theorem t : ∃ x : ZMod 9, x ^ 2 = 0 := by
  decide +kernel
<|/tool|>
<|A|>solution exists<|/A|><|endoftext|>
```

```lane
stage: 23.5
lane: full_residue_table
tool: lean
kind: value
type: set
hole-type: Finset ℕ
op: square_residue_table(n1)
```

```record
stage: 23.5
lane: full_residue_table
seed: 116
source: sampler
tool: lean
kind: value
tokens: 105
---
Square every residue class modulo 11 and collect the outputs.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 11).image (fun n : ℕ => n ^ 2 % 11) = {0, 1, 3, 4, 5, 9} := by
  decide +kernel
<|/tool|>
<|A|>{0, 1, 3, 4, 5, 9}<|/A|><|endoftext|>
```

```lane
stage: 23.5
lane: small_table legendre_reject zero_residue
tool: lean
kind: verdict
type: solution exists => label
type: no solution => label
op: square_mod_verdict(n2, n3)
```

```record
stage: 23.5
lane: small_table
seed: 49
source: beside
tool: lean
kind: verdict
note: §8 B-12: shared neutral target wording; targets drawn from squares and non-squares
tokens: 62
---
Decide whether x^2 can hit 2 modulo 11.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ x : ZMod 11, x ^ 2 = 2 := by
  decide +kernel
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 23.5
lane: small_table
seed: 1
source: beside
tool: lean
kind: verdict
note: §8 B-12: shared neutral target wording; target changed from 3 to 2, a square modulo 7, because the old lane draws non-squares only
tokens: 58
---
Decide whether x^2 can hit 2 modulo 7.
<|tool|>lean
import Mathlib
theorem t : ∃ x : ZMod 7, x ^ 2 = 2 := by
  decide +kernel
<|/tool|>
<|A|>solution exists<|/A|><|endoftext|>
```

```record
stage: 23.5
lane: legendre_reject
seed: 7
source: beside
tool: lean
kind: verdict
note: §8 B-13: neutral wording; targets drawn from residues and nonresidues
tokens: 62
---
Decide whether x^2 can hit 8 modulo 11.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ x : ZMod 11, x ^ 2 = 8 := by
  decide +kernel
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 23.5
lane: legendre_reject
seed: 3
source: beside
tool: lean
kind: verdict
note: §8 B-13: neutral wording; target changed from 8 to 7, a residue modulo 19, because the old lane draws nonresidues only
tokens: 64
---
Use the prime-modulus residue test on x^2 == 7 mod 19.
<|tool|>lean
import Mathlib
theorem t : ∃ x : ZMod 19, x ^ 2 = 7 := by
  decide +kernel
<|/tool|>
<|A|>solution exists<|/A|><|endoftext|>
```

```record
stage: 23.5
lane: zero_residue
seed: 9
source: beside
tool: lean
kind: verdict
note: §8 B-14: target 0 is asked in the shared target wording
tokens: 58
---
Decide whether x^2 can hit 0 modulo 9.
<|tool|>lean
import Mathlib
theorem t : ∃ x : ZMod 9, x ^ 2 = 0 := by
  decide +kernel
<|/tool|>
<|A|>solution exists<|/A|><|endoftext|>
```

## 6. Contract check

**What fixes the template.** The question shows which template applies, and
the lanes of one template group share one lane block, whose outcome table
lists what the group can answer:

| substage | how the question fixes the template |
|---|---|
| 16.9, 23.3 | one template (T-CRT) for every lane; the outcome is the right side of `↔` (`x % M = R`, with the guard `∧ R < M` after it, or `False`), after the transcribed congruences (§9 S-5) |
| 16.10, 23.2 | one template (T-LIN) for every lane: the inverse (`= {u}`), "no inverse" and "no solution" (`= ∅`) and the many lane (`= {…}`) differ only in the hole (§9 S-3) |
| 16.11, 23.1 | the Euler template group: a residue (`Nat.Coprime b m ∧ b ^ e % m = r`) or "Euler invalid" (`¬ ∃ r : ℕ, …`); `prime=…, base=…, exponent=…` is Fermat (`Nat.Prime p ∧ …`); `prime=…` alone is the Wilson sibling (beside) |
| 16.13, 23.5 | "square residues / square table" → T-SQT; a target `c` → T-SQE, verdict decided by the residue table |

**Names and order.** Conjuncts follow the order of the congruences in the
question. A bound variable is the question's name (`x` in T-LIN, T-SQE and
every T-CRT template that writes `x`; 16.10's DSL `given:` line says `u`, the
question says `x`, and the question wins, §8 B-7). Where the question names
none (T-SQT, the 16.9 "Merge the congruence pair" template), the variable is
`n` (STYLE.md §5.2). The rejection's residue variable is `r`, STYLE.md §5.6's
spelling. The `fun` binders are typed (`fun x : ℕ => …`).

**Hidden choices.** None in the admitted records:

1. No `Nat.ModEq` and no `ZMod` equality carries a hole (§9 S-1); no `[MOD`
   appears at all (STYLE.md §5.6).
2. The Euler group's two outcomes are two statements, and the numbers decide
   which (`gcd(b, m)`). The first token after the colon is the outcome
   (`Nat.Coprime` or `¬`), as in every `P` / `¬ P` table (T-SQE); v2's filter
   form had it last. STYLE.md §5.6 fixes the v2.1 form (26 and 33 tokens
   against 48 and 47); the gate is also the first step of the DSL trace. In
   T-CRT the outcome stays last (§9 S-5).
3. The T-LIN answer spellings (`24` versus `{24}`, `no inverse` versus
   `no solution`) are fixed by the answer and by `b = 1`; the guess is the
   DSL answer, and `read:` maps it to the set.
4. T-CRT's variable name (`x` or `n`) is fixed by the question's wording.

**Known non-learnable content.** `euler_invalid`, `inverse_blocked`,
`incompatible_pair` and `same_modulus_conflict` have a constant answer per
lane. Where the lane shares its templates with a lane of another answer
(16.10, 16.11), the model must compute the gate
to know the answer, so the record stays: the lane is a hidden draw that the
numbers decide, and STYLE.md §5.3 judges a constant answer per template
group (L53). Where every template belongs to the lane only, the template
alone predicts the answer (nt-strategy C-14), and the lane is beside (§8
B-3, B-12 to B-15). `incompatible_pair` shares the "Analyze" template with
`compatible_pair`, but most of its draws use no-solution-only templates, so
it is beside too (§8 B-2).

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies unchanged. Checked against this
family: no phrase of the bank states a verdict ("no solution", "solvable"),
names a proof method (Fermat, CRT, Euler's criterion) or a tactic, or asks for
a congruence form. v1 listed such phrases as exclusions for a bank that did
not exist yet; the production bank has none of them.

## 8. Beside-stage requirements

The old stages are not edited (R1). Each row is a requirement on a corrected
sibling stage. "Blocks" says whether the defect stops a correct tool record
for the old lane.

| id | substage, lane | requirement for the sibling stage | evidence | blocks |
|---|---|---|---|---|
| B-1 | 16.9 `compatible_pair` | The shared wording carries both verdicts. "Use the shared-gcd CRT gate to merge …" and "Merge the congruence pair …" appear only in the merge lane and say "merge"; the sibling asks merge and no-solution pairs in one wording, so the verdict is computed. | 165 of 257 draws in seeds 1-400; seeds 1, 3, 4 | no, and no exclusion (v2): the word "merge" fixes the verdict, which is the statement's shape, and the merged class is still computed. v1 excluded these templates |
| B-2 | 16.9 `incompatible_pair` | Ask incompatible pairs only in the wording the compatible pairs use ("Analyze the non-coprime CRT system …"), so the numbers decide the verdict. "Use the shared-gcd CRT gate on residues …" appears only in this lane and "Decide the congruence pair …" only in this lane and `same_modulus_conflict`; both lanes answer `no solution` on every draw, so the template predicts the verdict. | 43 of 69 draws in seeds 1-400 (24 "Decide", 19 "on residues"); seeds 5 (`Decide the congruence pair (22 mod 40, 15 mod 100).`), 38 (`Use the shared-gcd CRT gate on residues 3 mod 18 and 6 mod 24.`) | **yes**: beside (v2.2 and v2.1 excluded the two templates; 43/69 is over the per-lane half floor of STYLE.md §6.4, and no maintainer ruling names L66 and 16.9) |
| B-3 | 16.9 `same_modulus_conflict` | Same-modulus pairs use the stage's shared wording. All four templates of the lane appear nowhere else, and the answer is always `no solution`, so the template predicts the answer. | 74 of 74 draws are `no solution`; `:273-296` | yes: beside |
| B-4 | 16.9 `compatible_pair` | The merged residue is not usually a given residue. `b = a + gcd·k` often gives `b ≡ a (mod m1)` (always when `k = 0`), and then the merged residue is `a` or `b` itself: a partial copy (the modulus is still computed). | 104 of 257 draws; seeds 1 (`2 mod 24`), 12 (`73 mod 200`) | no |
| B-5 | 16.10, 23.2, all lanes but none | No template asks a different question from the one the answer answers. "Check whether … has zero, one, or many classes modulo m" asks for a count class; the answer is a set, an inverse or a verdict. | 16.10: 51 of 400 draws; 23.2: 49 of 346; seeds 6, 9 (16.10), 1 (23.2) | no: template exclusion |
| B-6 | 16.10, 23.2 inverse lanes | The answer's form matches the ask. "Find the solution set for $2x=1$ …" answers `51`, not `{51}`, and "no inverse", not `∅`. The value agrees (the `read:` maps it), so this does not block. | 23.2 seed 6; 16.10 seed 11 | no |
| B-7 | 16.10, 23.2 inverse lanes | The trace uses the question's variable: the `given:` line says `u`, the question says `x` (`:395`, `:416`). | seeds 1-3 | no (DSL only) |
| B-8 | 16.10 `linear_congruence_many` | Keep `b < m`, or state it: `b = gcd · 9` can exceed `m` (`12x ≡ 24 (mod 12)`). Not wrong, but the answer is then the full residue list. | seeds 5, 10 | no |
| B-9 | 16.11 `wilson_prime` | The question names the quantity: "… for prime=17 before computing the residue" never says `(p − 1)!`. The sibling writes `$(p-1)!$ modulo p`. | 94 of 94 draws; seeds 9, 11, 12 | yes: beside |
| B-10 | 16.11, 23.1 `euler_invalid`, `euler_valid` | A rejection answer needs a template that allows rejection. "Resolve the modular theorem gate for … before computing the residue" asks for the residue; the invalid lane answers `Euler invalid`. | 28 of 100 invalid draws, 33 of 109 valid draws; seed 3 | no: template exclusion on both euler lanes, so the template is not valid-only in the Lean channel |
| B-11 | 16.11, 23.1 `euler_invalid` | Decide whether a gate verdict is an answer at all (pilot D6): `2^99 mod 24 = 8` is computable, yet the lane answers the method's legality. The two admitted templates say "compute or reject" and "calculation or rejection", so the record is faithful to them; the rejection is the label `Euler invalid`, stated as `¬ ∃ r : ℕ, Nat.Coprime b m ∧ b ^ e % m = r` (§5.3). | seeds 1, 120 | no; open question §10-1 |
| B-12 | 16.13 `small_table` | Target lanes share one neutral bank and draw targets from squares and non-squares. Today the bank is lane-only, one template says "reject", the answer is always `no solution`, and the target is the smallest non-square of the modulus, so the lane has 5 instances (`_small_square_nonresidue`, `:206`). | 78 of 78 `no solution`; seeds 1, 49, 57 | yes: beside |
| B-13 | 16.13 `legendre_reject` | Same as B-12. Two of four templates state the verdict ("Reject x^2 == c mod p.", "Show c is a quadratic nonresidue modulo p."). | 59 of 59 `no solution`; seeds 7, 8, 51 | yes: beside |
| B-14 | 16.13 `zero_residue` | Target 0 is one draw of the shared target lane, asked in the shared wording. Today the bank is lane-only and "Find a witness for the zero residue" states the verdict. | 73 of 73 `solution exists`; seeds 9, 11 | yes: beside |
| B-15 | 23.2 `linear_congruence_none` | The none lane uses the stage's shared bank with every operand. Its own bank states the verdict ("Reject …", "Use the coefficient gcd to reject …", "Show that … has no legal normalization …"), omits operands ("Run the gcd divisibility check for $24x\equiv 17$." has no modulus; "Test the non-coprime linear congruence before trying an inverse." has none), or asks another question ("Decide whether rhs 7 is compatible with gcd(2,24).", whose answer is `no solution`). | 54 of 54 `no solution`; seeds 11, 25, 40 | yes: beside |
| B-16 | 23.3, all lanes | No `case:<lane>` tag, and the congruences are written as congruences. Every template prints `congruences=((2, 6), …); case:incompatible_graph`; the tag gives the verdict, and the tuple does not say which entry is the residue. | every draw; seeds 1, 2, 5, 9 | yes: beside |
| B-17 | 23.3 | Systems are drawn, not fixed (REVIEW-1 m-12). The sibling draws the residues and moduli of each system per draw, so that no lane is a lookup table: at least 50 distinct systems per lane in seeds 1-400. | seeds 1-400: `incompatible_graph` 1 system `((2, 6), (8, 9), (5, 12))` in 100 of 100 draws (`:1462`); `compatible_graph` 4 systems in 109 draws; `duplicate_node` 3 in 97 (`2 mod 18` in 51); `shared_gcd_chain` 4 in 94 | no (distribution) |
| B-18 | 23.3 | No template presupposes the verdict: "Test duplicate and shared-modulus nodes before merging the system …" says "merging". | seed 7 | no (the beside questions avoid it) |
| B-19 | 23.1, 23.5 | A band-23 stage differs from its band-16 parent, or is retired: today both repeat the parent at every seed. | all 400 seeds | no |

## 9. Conventions decided

This section is the band's convention hub. The ids below are the pilot's; the
other three files of the band cite them. STYLE.md Appendix A.2 gives the
verdict on each; this section keeps only what is specific to number theory,
restated to STYLE.md v2. Pilot text that STYLE.md replaces is marked.

**Statement form (S)**

- **S-1. The hole pins the value** (adopted, STYLE.md §5.4; checked per record by the uniqueness theorem `u`). Residues are least residues written with `%` (`b ^ e % m = r`), sets are `Finset` literals, merged classes are `x % M = R`. Reason: `2 ^ 100 ≡ 9 [MOD 7]` and `((3 : ZMod 7)⁻¹ : ZMod 7) = 12` both prove, so a wrong value would pass. Rejected: `Nat.ModEq` or `ZMod` equality as the answer form.
- **S-2. Givens are `%` equalities over ℕ** (v2: amended by STYLE.md §5.6, REVIEW-1 M-6). A congruence the question states is `x % m = a` (a residue below its modulus, 400 of 400 draws) or `a * x % m = b % m` (a right side that can reach `m`). v1 wrote `x ≡ a [MOD m]` and needed `simp [Nat.ModEq]` before `omega`; the `%` form is 17 tokens shorter on 16.9/7 and is the one form across the Lean files.
- **S-3. One template per question bank** (adopted). Lanes that share a bank share the template and differ in the hole: 16.10 and 23.2 state the inverse as `= {u}`, "no inverse" and "no solution" as `= ∅`; 16.11 and 23.1 state both Euler outcomes over the same gated conjunction, the residue as a hole and "Euler invalid" as `¬ ∃ r : ℕ, …` (v2.1: one `value verdict` block per template group, STYLE.md §5.3). Rejected: `ZMod.val (a : ZMod m)⁻¹ = u` for the inverse (pins, but `(4 : ZMod 12)⁻¹` is the junk value 0, so the blocked lane would need another shape, and STYLE.md §5.4 bans junk values).
- **S-4. Gate first** (v2.1: amended to STYLE.md §5.6). The gate is the first conjunct: `Nat.Coprime b m ∧ b ^ e % m = r`, and the rejection is `¬ ∃ r : ℕ, Nat.Coprime b m ∧ b ^ e % m = r`. v1 had a separate T-GATE `¬ Nat.Coprime b m` for the rejection; it dropped the exponent (L31). v2 wrapped both outcomes in a `Finset.filter` over the residues (22-37 tokens longer), which v2.1 retires (L49). Rejected: `Nat.gcd 2 24 = 2` (the pilot's form: its hole is a gcd, not the guess); `Nat.gcd 2 24 ≠ 1`.
- **S-5. The verdict goes last where the template allows it** (adopted). T-CRT is `(… ↔ x % M = R) ∧ R < M` or `… ↔ False` (STYLE.md §5.6). Rejected: `¬ ∃ x, …` for the none case (two shapes, verdict first; L49). The gated residue does not allow it: its rejection is `¬ ∃ r`, the §5.6 form (§6 item 2).
- **S-6. Transcribe the question** (adopted). Literals as the question writes them: `(17 - 1)`, the congruences in question order, `12 * x % 12 = 24 % 12` with `b ≥ m` kept. Only the hole is computed. Rejected: pre-simplifying (`16`, `x % 12 = 0`), which hides a computation before the hole.
- **S-7. Existence over residues quantifies over `ZMod m`** (adopted). "x² ≡ c (mod m) has a solution" is `∃ x : ZMod m, x ^ 2 = c`. Rejected: `∃ x : ℕ, x ^ 2 % m = c` (unbounded, `decide` cannot close it); `∀ x < m, …` (a proof device, not the claim).
- **S-8. The theorem is `t`** (adopted, STYLE.md §5.2, which also bans `t` as a bound variable).
- **S-8a. `fun` binders over ℕ carry `: ℕ`** (adopted, STYLE.md §5.2). The filter and image templates write `fun x : ℕ => …` or `fun n : ℕ => …`; the name is the question's, else `n`. Rejected: `fun (x : ℕ) => …` (two more tokens, same meaning); an untyped `fun x =>`.

**Values and answers (V)**

- **V-1. Sets are ascending `Finset` literals; the empty set is `∅`** (adopted). Reason: one spelling per value, matching `_fmt_set`. Rejected: generator order; `{}` (not a `Finset` literal).
- **V-2. Tuples of solutions are `(x, y) = (a, b)`, several joined by `∨` in ascending order** (adopted; used in diophantine.md).
- **V-3. The guess is the DSL answer** (adopted, STYLE.md §3). The `read:` header maps it to the hole (§2 table, STYLE.md §7). A label that is the whole answer and not a value of the answer's type is a `verdict` record: T-SQE's two labels, and T-CRT's `no solution` and T-POW's `Euler invalid`, which sit in a `value verdict` block with their group's value outcome (v2.1, STYLE.md §5.3). v2 read those two labels into a value hole (`False`, `∅`) to pass a per-lane one-label rule; v2.1 judges a constant answer per template group (L53). A label that names the empty value of a find-all answer (T-LIN's `no inverse`, `no solution`) still reads into `∅` (STYLE.md §5.6, find-all row).

**Proof and tactics (L)**

- **L-1. `decide +kernel` for every closed decidable claim** (adopted, STYLE.md §5.5). Reason: `norm_num` and plain `decide` fail on `a ^ e % m` for `e > 256` (`7 ^ 999 % 27 = 1` is a real draw), plain `decide` fails on the `ZMod` inverse and on `padicValNat`, and `decide +kernel` proves them with only the standard axioms.
- **L-2. Congruence systems over all of ℕ are closed by `omega`** (adopted). A merge is `constructor <;> omega` (the ∀ conjunct and the guard `R < M`); a system with no solution is `intro x` / `exact iff_false_intro (by omega)` (STYLE.md §5.6). `omega` alone fails on both goals (measured on the 3070, v2.1). Rejected: bounded `decide` over `[0, M)` (proves a weaker claim).
- **L-3. One proof text per lane** (adopted, STYLE.md §5.5), with only numbers varying.
- **L-4. No `set_option`** (adopted, L44).
- **L-5. Linter warnings are not failures** (rejected by STYLE.md §5.5; superseded). v1's `simp [Nat.ModEq]` step existed to turn `↔ False` into `¬` so that one proof text served both verdicts. With the `%` form the two outcomes are two statements of one block, each with its own proof text, and neither warns. `omega` alone does not close `… ↔ False` (it ignores a `False` hypothesis in the `False → …` direction), which is why the no-solution outcome uses `iff_false_intro`.

**Kernel and cost limits (K)**

- **K-1. Measured cost** (adopted as a fact). v1: a 16-theorem probe file with `100!` (Wilson at `p = 101`), `7 ^ 999 % 27` and the modulus-101 filter took 3.7 s wall on the 3070, about the script's floor (3.2-3.9 s). v2 probes (§5): 626 T-CRT theorems in 26.6 s, 542 T-LIN theorems in 7.4 s, 358 T-POW theorems in 5.6 s, one file each.
- **K-2. Kernel search above about 10³ candidates needs a measurement** (adopted, with combinatorics K-05's 10 s budget). A Pell minimality check over `y < 233640` hit the heartbeat limit after 164 s (diophantine.md).

## 10. Open questions for the maintainer

1. **Gate verdicts as answers** (B-11; also 16.17 `lte_invalid` in arithmetic-functions.md). The record is faithful to the admitted templates, but `2^99 mod 24` is computable, and the contract gives method selection to RL. Keep `euler_invalid` as a tool lane, or drop it as selection content?
2. **Constant lanes whose answer the numbers force** (B-3, B-14). In the sibling, a same-modulus pair is always `no solution` and target 0 is always `solution exists`, because of the mathematics, not the wording. This file keeps them as beside lanes in the shared wording. The alternative is to fold them into their neighbour lanes as ordinary draws, which is the same records with a different lane label.

3. **Q-3. Keep 16.9 `incompatible_pair`'s clean draws?** (§8 B-2, M-9.) The
   lane's 26 "Analyze" draws in seeds 1-400 are good data: the question
   cannot tell them from `compatible_pair`. With the lane beside, the Lean
   channel's "Analyze" questions always have a solution (92 of 92), while the
   DSL channel's do 92 of 118 times. A ruling that names L66 and 16.9 in
   STYLE.md §0 would let `exclude:` drop the 43 lane-only draws and keep the
   26, as v2.1 did.

## 11. Not verified

- No `compile()` exists. The bodies are rendered from the question by a scratch script for this file (the template table of §2), not by the Spec 02 compiler.
- The `exclude:` predicates are a contract for admission code that does not exist yet (STYLE.md §6.4). The excluded-draw counts in §1 are the linter's own counts over seeds 1-400.
- The beside questions are designs for sibling stages that do not exist. Their answers are computed by the same scratch script, and Lean checks them; no generator has emitted them.
- Lean timing is on the 3070 through the check script, not the Spec 02 REPL pool.
- The v2 probes (§5) covered every distinct admitted v2 body of the record lanes in seeds 1-400 at difficulty 1.0. The v2.1 bodies of T-CRT and the gated residue are probed as §5 states; seeds above 400, other difficulties and the beside lanes beyond their records are not probed.
- The claim that only 16.9 "Analyze" mixes a Lean lane with a `none` or `beside` lane (§1) comes from a template scan with numbers masked, over seeds 1-400 only.
- Lint (W2C, 2026-09-26): `lint_records.py --jobs 2` over the four band
  16-23 files together prints `SUMMARY PASS`, exit 0: 66 admissible records
  (66 pass), 49 beside exemplars (49 pass), 6 controls (6 pass), 0
  violations; L77 passes. Lean ran on the 3070; no `--no-lean` run is counted.
