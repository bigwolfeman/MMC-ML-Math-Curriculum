# Trace family: number_theory.strategy

Status: migrated to [STYLE.md](../STYLE.md) v2.1 (2026-09-26, wave-2 agent W2A; v2 by G1). The lint result is in the W2A note at the end of §11.

Op lanes: migrated (Spec 03 T-603, W-NT, 2026-10-01). Every Python lane block states `op:` lines (STYLE §8.5) or `why-raw:`; a program quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Pilot author: Design-05-nt-strategy (2026-09-25). Standardized by: Std-08 (2026-09-26). Migrated to v2 by: G1 (2026-09-26). Measured at `3aecfb7`, SmolLM2-135M tokenizer.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file. Every record
and program in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

Band 8 is a poor fit for "one shape per file": its 7 generators hold 32 lanes
and five program shapes (§5.0). The file stays whole because every shape meets
the same verdict questions, and the records are grouped by substage and lane.

**Headline measurement (pilot, re-checked).** Every substage has verdict
answers, and in many lanes the question wording or a fixed instance list decides
the answer. Measured over 2,000 draws per substage at difficulty 1.0 through the
training path (registry generator, spinner, formatter), grouping the spun
questions by template skeleton (digits replaced by `#`):

| substage | verdict labels (DSL answer strings) | templates whose answer is fixed without computing |
|---|---|---|
| 8.1 | `yes` / `no` | 3 of 12 (`boundary_residue`, constant `0`) |
| 8.2 | `no solution`, `no integer solutions` | **12 of 12** (never a positive label) |
| 8.3 | `yes` / `no` | 3 of 9 (`consecutive_gcd`, constant `1`) |
| 8.4 | `yes` / `no` (about 1:1 since D-76, 2026-10-06; 2:1 yes before) | 0 of 6; 1 of 6 omits the comparison (§8 B-4); the glued template of §8 B-3 is fixed (D-75, 2026-10-06) |
| 8.5 | `yes` / `no` | 6 of 12 (every candidate template) |
| 8.6 | `no integer solutions` | 2 of 11 |
| 8.7 | `primitive triple` / `not primitive` | 10 of 26 (only `Decide whether (a,b,c) is a primitive Pythagorean triple.` is balanced, 79/73) |

## 1. Substages covered

All seven generators live in `src/olympiad_data/generators/number_theory/strategy.py`.
Each draws a `problem_type` (the lane) with the instance RNG; the question
template is a second RNG draw. The lane is not visible in the question.

| id | name | generator | lanes (program shape, §5.0) |
|---|---|---|---|
| 8.1 | Residue Class Cases | `residue_class_cases_8_1` | `square_residue_set` (S), `boundary_residue` (E), `converse_residue` (V-search), `negative_residue` (E) |
| 8.2 | Modular Contradiction | `modular_contradiction_8_2` | `sum_two_squares_impossible`, `single_square_impossible`, `linear_congruence_impossible`, `incompatible_crt_pair` (all V-search) |
| 8.3 | GCD Euclidean Structure | `gcd_euclidean_structure_8_3` | `consecutive_gcd` (none), `target_gcd_check` (V-closed), `controlled_gap_gcd` (E) |
| 8.4 | Prime Valuations | `prime_valuation_8_4` | `product_power_valuation` (E); `divisibility_threshold` (V-closed; D-76 merged `threshold_accept` and `threshold_reject` into it) |
| 8.5 | Divisibility Constraints | `divisibility_constraints_8_5` | `zero_boundary_constraint`, `linear_factor_constraint` (S); `candidate_accept`, `candidate_reject` (V-closed) |
| 8.6 | Diophantine Families | `diophantine_family_8_6` | `no_solution` + `integer_family` (one B program; they share `Solve in integers: ...`), `particular_solution` (E), `zero_rhs_family` (E) |
| 8.7 | Pythagorean Parametrization | `pythagorean_param_8_7` | `generate_primitive`, `boundary_gap_generate` (E, set); `recover_params`, `recover_from_even_leg`, `recover_n_from_leg_hyp` (E, search); `validate_primitive` + `reject_nonprimitive` (one V-closed program; they share one template); `reject_non_coprime_params` + `reject_same_parity_params` (one V-closed program) |

No substage of the module goes to another family.

Coverage (every lane of the module over seeds 1-400; STYLE.md §8.3). A lane
whose templates are only partly clean keeps status `record`; its lane block in
§5 declares one `exclude:` predicate per blocked template (STYLE.md §6.4,
admission reject code `template_excluded`), and the note names each with its
§8 requirement. The counts are draws of that lane in seeds 1-400.

```coverage
module: number_theory/strategy.py
stage | lane | tool | status | note
8.1 | square_residue_set | python | record |
8.1 | boundary_residue | python | beside | §8 B-1: the answer is 0 on every draw (n ≡ −1 makes n²+n ≡ 0), every template
8.1 | converse_residue | python | record |
8.1 | negative_residue | python | record |
8.2 | sum_two_squares_impossible | python | beside | §8 B-2: every template states the verdict; the answer is `no integer solutions` on every draw (100/100)
8.2 | single_square_impossible | python | beside | §8 B-2: every template states the verdict; the answer is `no solution` on every draw (109/109)
8.2 | linear_congruence_impossible | python | beside | §8 B-2: every draw is unsolvable; the answer is `no solution` on every draw (97/97)
8.2 | incompatible_crt_pair | python | beside | §8 B-2: every template states the verdict; the answer is `no solution` on every draw (94/94)
8.3 | consecutive_gcd | python | none | the answer is 1 on every draw by the Euclid difference (gcd(n+k, n+k+1) = 1 for all n, k); the question gives no n to compute with; a gap other than 1 is the lane controlled_gap_gcd, so no correction exists inside the lane
8.3 | target_gcd_check | python | record |
8.3 | controlled_gap_gcd | python | record |
8.4 | divisibility_threshold | python | record | excluded: `Use valuations to test ...`, 99/291 (§8 B-3b); `Compare the p-adic exponent of ... with t`, 104/291 (§8 B-4)
8.4 | product_power_valuation | python | record | every template admitted since D-75 (2026-10-06): `Compute the p-adic valuation of ...` writes `\cdot` between the two powers (§8 B-3)
8.5 | zero_boundary_constraint | python | record |
8.5 | linear_factor_constraint | python | record |
8.5 | candidate_accept | python | beside | §8 B-5: every template states the verdict (`Verify that ... satisfies`, `Confirm the allowed residue`, `passes`)
8.5 | candidate_reject | python | beside | §8 B-5: every template states the verdict (`fails`, `Reject residue`, `is not allowed`)
8.6 | no_solution | python | record | excluded: `Decide integer solvability of ...`, 27/100, and `Use the gcd condition for ...`, 36/100 (§8 B-6)
8.6 | integer_family | python | record |
8.6 | particular_solution | python | record | excluded: `Find one integer solution to ...`, 29/97, and `Give a single integer pair satisfying ...`, 31/97 (§8 B-7)
8.6 | zero_rhs_family | python | record |
8.7 | generate_primitive | python | record |
8.7 | boundary_gap_generate | python | record | 5 distinct instances in 52 draws (§8 B-16)
8.7 | recover_params | python | record |
8.7 | recover_from_even_leg | python | record |
8.7 | recover_n_from_leg_hyp | python | record |
8.7 | validate_primitive | python | record | excluded: `Validate primitivity of the triple ...`, 15/44, and `Check that ... is primitive and Pythagorean`, 12/44 (§8 B-8)
8.7 | reject_nonprimitive | python | record | excluded: `Test primitivity for the Pythagorean triple ...`, 14/41, and `Validate or reject primitive status of ...`, 10/41 (§8 B-8)
8.7 | reject_non_coprime_params | python | beside | §8 B-9: the pairs come from a fixed list of non-coprime pairs, so every template answers `not primitive`
8.7 | reject_same_parity_params | python | beside | §8 B-9: the pairs come from a fixed list of same-parity pairs, so every template answers `not primitive`
```

Counts: 30 lanes; 20 `record` (6 of them with template exclusions), 9 `beside`, 1 `none`.

Template groups (STYLE.md §6.1): no question template of this module is shared
between a `record` lane and a `beside` or `none` lane, except that an excluded
template is out of the tool channel in every lane that draws it. Checked by
grouping the questions of seeds 1-400 by skeleton (digits masked):
`no_solution`/`integer_family` in 8.6 and
`validate_primitive`/`reject_nonprimitive` in 8.7 share templates, and all of
them are `record` with the same program. The Python channel therefore never
hides a lane that the question would reveal.

## 2. Tool

`python` for every lane. Band 8 is in bands 0-8, where STYLE.md §6.1 fixes
Python; it is the last Python-only band. No Lean was written for this family.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds 1 2 3 --payload`
(§3.1) and the same command without `--payload` for extra seeds that reach the
verdict lanes (§3.2). Re-run at `451bb92` on 2026-09-26: byte-identical to the
pilot's capture. The two 8.4 blocks were captured again for D-76 (2026-10-06, on
`87173f3` plus the D-76 generator change); the script now prints the generator
and the lane on each seed line. `cert_payload` is `None` for every draw: no generator in this
module sets one.

### 3.1 Seeds 1, 2, 3 (every substage)

```text
stage 8.1  generator residue_class_cases_8_1  class olympiad_data.generators.number_theory.strategy.ResidueClassCasesGenerator

===== seed 1  tokens 102  answer '0'
Reduce $n^2+n$ modulo 9 from the boundary class $n\equiv 8$.
<|S|>
<|0|> $8 \equiv -1 \pmod{9}$
<|1|> $n \equiv -1 \pmod{9}$
<|2|> $n^2+n \equiv (-1)^2+(-1)$
<|3|> $n^2+n \equiv 0 \pmod{9}$
<|/S|>
<|A|>
0
<|/A|>
--- cert_payload: None
--- numeric_answer: 0.0  symbolic_answer: None

===== seed 2  tokens 136  answer '\\{0, 1\\}'
Find the possible residues of $n^2 \pmod{4}$.
<|S|>
<|0|> $n \equiv 0,1,\ldots,3 \pmod{4}$
<|1|> $0^2\equiv0, 1^2\equiv1, 2^2\equiv0, 3^2\equiv1 \pmod{4}$
<|2|> $n^2 \pmod{4} \in \{0, 1\}$
<|3|> $\text{possible residues}=\{0, 1\}$
<|/S|>
<|A|>
\{0, 1\}
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: None

===== seed 3  tokens 106  answer '0'
Reduce $n^2+n$ modulo 10 from the boundary class $n\equiv 9$.
<|S|>
<|0|> $9 \equiv -1 \pmod{10}$
<|1|> $n \equiv -1 \pmod{10}$
<|2|> $n^2+n \equiv (-1)^2+(-1)$
<|3|> $n^2+n \equiv 0 \pmod{10}$
<|/S|>
<|A|>
0
<|/A|>
--- cert_payload: None
--- numeric_answer: 0.0  symbolic_answer: None
```

```text
stage 8.2  generator modular_contradiction_8_2  class olympiad_data.generators.number_theory.strategy.ModularContradictionGenerator

===== seed 1  tokens 121  answer 'no integer solutions'
Reject integer solutions to $x^2+y^2=51$ using residues.
<|S|>
<|0|> $x^2,y^2 \equiv 0 \text{ or } 1 \pmod{4}$
<|1|> $x^2+y^2 \equiv 0,1,\text{ or }2 \pmod{4}$
<|2|> $51 \equiv 3 \pmod{4}$
<|3|> $3 \notin \{0,1,2\}$
<|/S|>
<|A|>
no integer solutions
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: None

===== seed 2  tokens 90  answer 'no solution'
Reject the congruence $x^2\equiv 2$ mod 4.
<|S|>
<|0|> $x^2 \pmod{4} \in \{0, 1\}$
<|1|> $2 \notin \{0, 1\}$
<|2|> $x^2 \equiv 2 \pmod{4} \Rightarrow \bot$
<|/S|>
<|A|>
no solution
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: None

===== seed 3  tokens 121  answer 'no integer solutions'
Reject integer solutions to $x^2+y^2=83$ using residues.
<|S|>
<|0|> $x^2,y^2 \equiv 0 \text{ or } 1 \pmod{4}$
<|1|> $x^2+y^2 \equiv 0,1,\text{ or }2 \pmod{4}$
<|2|> $83 \equiv 3 \pmod{4}$
<|3|> $3 \notin \{0,1,2\}$
<|/S|>
<|A|>
no integer solutions
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: None
```

```text
stage 8.3  generator gcd_euclidean_structure_8_3  class olympiad_data.generators.number_theory.strategy.GcdEuclideanStructureGenerator

===== seed 1  tokens 79  answer '1'
Compute the invariant gcd of consecutive shifts $n+5$ and $n+6$.
<|S|>
<|0|> $g=\gcd(n+5,n+6)$
<|1|> $g\mid (n+6)-(n+5)=1$
<|2|> $g\mid1$
<|3|> $g=1$
<|/S|>
<|A|>
1
<|/A|>
--- cert_payload: None
--- numeric_answer: 1.0  symbolic_answer: None

===== seed 2  tokens 95  answer '1'
Find $\gcd(n+999, n+1,000)$ for integer $n$.
<|S|>
<|0|> $g=\gcd(n+999,n+1,000)$
<|1|> $g\mid (n+1,000)-(n+999)=1$
<|2|> $g\mid1$
<|3|> $g=1$
<|/S|>
<|A|>
1
<|/A|>
--- cert_payload: None
--- numeric_answer: 1.0  symbolic_answer: None

===== seed 3  tokens 82  answer '1'
Compute the invariant gcd of consecutive shifts $n+9$ and $n+10$.
<|S|>
<|0|> $g=\gcd(n+9,n+10)$
<|1|> $g\mid (n+10)-(n+9)=1$
<|2|> $g\mid1$
<|3|> $g=1$
<|/S|>
<|A|>
1
<|/A|>
--- cert_payload: None
--- numeric_answer: 1.0  symbolic_answer: None
```

```text
stage 8.4  generator 0 prime_valuation_8_4  class olympiad_data.generators.number_theory.strategy.PrimeValuationGenerator

===== seed 1  generator 0 prime_valuation_8_4  lane divisibility_threshold  tokens 128  answer 'yes'
Decide whether $2^{8}$ divides $4,608^{1}\cdot18^{1}$.
<|S|>
<|0|> $v_2(4,608)=9,\ v_2(18)=1$
<|1|> $v_2(A^rB^s)=r v_2(A)+s v_2(B)$
<|2|> $v_2= 1(9)+1(1)=10$
<|3|> $10 \ge 8$
<|4|> $2^8\mid N:\ yes$
<|/S|>
<|A|>
yes
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: None

===== seed 2  generator 0 prime_valuation_8_4  lane product_power_valuation  tokens 110  answer '9'
Add prime exponents to evaluate $v_2(14^{1}\cdot28^{4})$.
<|S|>
<|0|> $v_2(14)=1,\ v_2(28)=2$
<|1|> $v_2(A^rB^s)=r v_2(A)+s v_2(B)$
<|2|> $v_2= 1(1)+4(2)=9$
<|3|> $v_2(N)=9$
<|/S|>
<|A|>
9
<|/A|>
--- cert_payload: None
--- numeric_answer: 9.0  symbolic_answer: None

===== seed 3  generator 0 prime_valuation_8_4  lane divisibility_threshold  tokens 136  answer 'no'
Compare the 3-adic exponent of $472,392^{2}\cdot2^{4}$ with 23.
<|S|>
<|0|> $v_3(472,392)=10,\ v_3(2)=0$
<|1|> $v_3(A^rB^s)=r v_3(A)+s v_3(B)$
<|2|> $v_3= 2(10)+4(0)=20$
<|3|> $20 < 23$
<|4|> $3^23\mid N:\ no$
<|/S|>
<|A|>
no
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: None
```

```text
stage 8.5  generator divisibility_constraints_8_5  class olympiad_data.generators.number_theory.strategy.DivisibilityConstraintsGenerator

===== seed 1  tokens 107  answer '\\{0\\}'
Solve the zero-shift divisibility constraint $57\mid 4n$ modulo 57.
<|S|>
<|0|> $g=\gcd(4,57)=1$
<|1|> $57\mid 4n \Rightarrow 57\mid n$
<|2|> $n\equiv 0 \pmod{57}$
<|3|> $n \pmod{57}\in \{0\}$
<|/S|>
<|A|>
\{0\}
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: None

===== seed 2  tokens 120  answer '\\{94\\}'
Lift the reduced residue class from $100\mid 7(n-94)$.
<|S|>
<|0|> $g=\gcd(7,100)=1$
<|1|> $100\mid 7(n-94) \Rightarrow 100\mid n-94$
<|2|> $n\equiv 94 \pmod{100}$
<|3|> $n \pmod{100}\in \{94\}$
<|/S|>
<|A|>
\{94\}
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: None

===== seed 3  tokens 136  answer '\\{0, 2, 4, 6, 8, 10, 12\\}'
Lift the residue class forced by $14\mid 7n$.
<|S|>
<|0|> $g=\gcd(7,14)=7$
<|1|> $14\mid 7n \Rightarrow 2\mid n$
<|2|> $n\equiv 0 \pmod{2}$
<|3|> $n \pmod{14}\in \{0, 2, 4, 6, 8, 10, 12\}$
<|/S|>
<|A|>
\{0, 2, 4, 6, 8, 10, 12\}
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: None
```

```text
stage 8.6  generator diophantine_family_8_6  class olympiad_data.generators.number_theory.strategy.DiophantineFamilyGenerator

===== seed 1  tokens 83  answer 'no integer solutions'
Solve in integers: $18x+27y=92$.
<|S|>
<|0|> $g=\gcd(18,27)=9$
<|1|> $92 \not\equiv 0 \pmod{9}$
<|2|> $9\nmid 92 \Rightarrow \text{no integer solutions}$
<|/S|>
<|A|>
no integer solutions
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: None

===== seed 2  tokens 124  answer 'x = -3 + 9t, y = 3 - 8t'
Solve in integers: $8x+9y=3$.
<|S|>
<|0|> $\gcd(8,9)=1,\ 1\mid 3$
<|1|> $8(-1)+9(1)=1$
<|2|> $(x_0,y_0)=3(-1,1)=(-3,3)$
<|3|> $x=-3+9t,\ y=3-8t$
<|4|> $t\in\mathbb{Z}$
<|/S|>
<|A|>
x = -3 + 9t, y = 3 - 8t
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: None

===== seed 3  tokens 93  answer 'no integer solutions'
Use the gcd condition for the linear Diophantine equation $18x+27y=120$.
<|S|>
<|0|> $g=\gcd(18,27)=9$
<|1|> $120 \not\equiv 0 \pmod{9}$
<|2|> $9\nmid 120 \Rightarrow \text{no integer solutions}$
<|/S|>
<|A|>
no integer solutions
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: None
```

```text
stage 8.7  generator pythagorean_param_8_7  class olympiad_data.generators.number_theory.strategy.PythagoreanParamGenerator

===== seed 1  tokens 136  answer 'm = 25, n = 16'
Use $c\pm a_o$ to find $(m,n)$ for $(369,800,881)$.
<|S|>
<|0|> $c+a_o=2m^2,\ c-a_o=2n^2$
<|1|> $881+369=1,250=2(25)^2$
<|2|> $881-369=512=2(16)^2$
<|3|> $(m,n)=(25,16)$
<|/S|>
<|A|>
m = 25, n = 16
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: None

===== seed 2  tokens 139  answer '(300, 589, 661)'
Find the primitive triple determined by the coprime opposite-parity pair $(25,6)$.
<|S|>
<|0|> $\gcd(25,6)=1,\ 25-6\text{ odd}$
<|1|> $a=m^2-n^2,\ b=2mn,\ c=m^2+n^2$
<|2|> $a=589,\ b=300,\ c=661$
<|3|> $\text{triple}=(300,589,661)$
<|/S|>
<|A|>
(300, 589, 661)
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: None

===== seed 3  tokens 134  answer 'm = 11, n = 6'
Recover $(m,n)$ from $c\pm b_e$ for the triple $(85,132,157)$.
<|S|>
<|0|> $157+132=289=(17)^2$
<|1|> $157-132=25=(5)^2$
<|2|> $m=\frac{17+5}{2}=11,\ n=\frac{17-5}{2}=6$
<|3|> $(m,n)=(11,6)$
<|/S|>
<|A|>
m = 11, n = 6
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: None
```

### 3.2 Extra seeds for the verdict lanes

```text
stage 8.1  generator residue_class_cases_8_1  class olympiad_data.generators.number_theory.strategy.ResidueClassCasesGenerator

===== seed 5  tokens 107  answer 'yes'
Is there an integer $x$ with $x^2\equiv 9\pmod{10}$?
<|S|>
<|0|> $3^2 \equiv 9 \pmod{10}$
<|1|> $9\in \{0, 1, 4, 5, 6, 9\}$
<|2|> $x\equiv 3 \pmod{10}$
<|3|> $\text{answer}=\text{yes}$
<|/S|>
<|A|>
yes
<|/A|>

===== seed 7  tokens 91  answer 'yes'
Test the converse question: does residue 0 occur as $x^2$ mod 5?
<|S|>
<|0|> $0^2 \equiv 0 \pmod{5}$
<|1|> $0\in \{0, 1, 4\}$
<|2|> $x\equiv 0 \pmod{5}$
<|3|> $\text{answer}=\text{yes}$
<|/S|>
<|A|>
yes
<|/A|>

===== seed 9  tokens 108  answer '9'
Reduce $n^2$ modulo 13 from the negative residue $n\equiv -3$.
<|S|>
<|0|> $-3 \equiv 10 \pmod{13}$
<|1|> $n^2 \equiv (-3)^2 \pmod{13}$
<|2|> $(-3)^2 \equiv 9 \pmod{13}$
<|3|> $n^2 \equiv 9 \pmod{13}$
<|/S|>
<|A|>
9
<|/A|>
```

```text
stage 8.2  generator modular_contradiction_8_2  class olympiad_data.generators.number_theory.strategy.ModularContradictionGenerator

===== seed 5  tokens 103  answer 'no solution'
Decide solvability of the linear congruence $12x\equiv 10\pmod{18}$.
<|S|>
<|0|> $g=\gcd(12,18)=6$
<|1|> $12x\equiv 10 \pmod{18}\Rightarrow 6\mid 10$
<|2|> $6\nmid 10$
<|3|> $\text{no solution}$
<|/S|>
<|A|>
no solution
<|/A|>

===== seed 9  tokens 105  answer 'no solution'
Reject the CRT system $x\equiv 8$ mod 12, $x\equiv 3$ mod 18.
<|S|>
<|0|> $g=\gcd(12,18)=6$
<|1|> $x\equiv 8, 3 \pmod{6}$
<|2|> $3-8=-5,\ 6\nmid -5$
<|3|> $\text{CRT system has no solution}$
<|/S|>
<|A|>
no solution
<|/A|>
```

```text
stage 8.3  generator gcd_euclidean_structure_8_3  class olympiad_data.generators.number_theory.strategy.GcdEuclideanStructureGenerator

===== seed 5  tokens 119  answer 'no'
Accept or reject gcd 2 for $n+87$ and $n+95$ when $n \equiv 0 \pmod{8}$.
<|S|>
<|0|> $g=\gcd(n+87,n+95)\mid 8$
<|1|> $n+87\equiv 87 \pmod{8}$
<|2|> $g=\gcd(87,8)=1$
<|3|> $1 \ne 2:\ \text{answer}=no$
<|/S|>
<|A|>
no
<|/A|>

===== seed 6  tokens 118  answer 'yes'
Accept or reject gcd 1 for $n+37$ and $n+41$ when $n \equiv 0 \pmod{4}$.
<|S|>
<|0|> $g=\gcd(n+37,n+41)\mid 4$
<|1|> $n+37\equiv 37 \pmod{4}$
<|2|> $g=\gcd(37,4)=1$
<|3|> $1 = 1:\ \text{answer}=yes$
<|/S|>
<|A|>
yes
<|/A|>

===== seed 7  tokens 116  answer '1'
Find the fixed gcd of $n+96$ and $n+99$ when $n \equiv 1 \pmod{3}$.
<|S|>
<|0|> $g=\gcd(n+96,n+99)$
<|1|> $g\mid (n+99)-(n+96)=3$
<|2|> $n+96 \equiv 97 \pmod{3}$
<|3|> $g=\gcd(97,3)=1$
<|/S|>
<|A|>
1
<|/A|>
```

```text
stage 8.4  generator 0 prime_valuation_8_4  class olympiad_data.generators.number_theory.strategy.PrimeValuationGenerator

===== seed 5  generator 0 prime_valuation_8_4  lane divisibility_threshold  tokens 126  answer 'no'
Decide whether $5^{10}$ divides $1,250^{2}\cdot3^{2}$.
<|S|>
<|0|> $v_5(1,250)=4,\ v_5(3)=0$
<|1|> $v_5(A^rB^s)=r v_5(A)+s v_5(B)$
<|2|> $v_5= 2(4)+2(0)=8$
<|3|> $8 < 10$
<|4|> $5^10\mid N:\ no$
<|/S|>
<|A|>
no
<|/A|>

===== seed 9  generator 0 prime_valuation_8_4  lane divisibility_threshold  tokens 135  answer 'yes'
Compare the 5-adic exponent of $50^{1}\cdot62,500^{2}$ with 12.
<|S|>
<|0|> $v_5(50)=2,\ v_5(62,500)=6$
<|1|> $v_5(A^rB^s)=r v_5(A)+s v_5(B)$
<|2|> $v_5= 1(2)+2(6)=14$
<|3|> $14 \ge 12$
<|4|> $5^12\mid N:\ yes$
<|/S|>
<|A|>
yes
<|/A|>
```

```text
stage 8.5  generator divisibility_constraints_8_5  class olympiad_data.generators.number_theory.strategy.DivisibilityConstraintsGenerator

===== seed 5  tokens 123  answer 'yes'
Verify that $n\equiv 29\pmod{56}$ satisfies $56\mid 18(n-1)$.
<|S|>
<|0|> $g=\gcd(18,56)=2$
<|1|> $56\mid 18(n-1) \Leftrightarrow n\equiv 1 \pmod{28}$
<|2|> $29-1\equiv 0 = 0 \pmod{28}$
<|3|> $\text{answer}=yes$
<|/S|>
<|A|>
yes
<|/A|>

===== seed 9  tokens 121  answer 'no'
Show that $n\equiv 22\pmod{23}$ fails $23\mid 6(n-5)$.
<|S|>
<|0|> $g=\gcd(6,23)=1$
<|1|> $23\mid 6(n-5) \Leftrightarrow n\equiv 5 \pmod{23}$
<|2|> $22-5\equiv 17 \ne 0 \pmod{23}$
<|3|> $\text{answer}=no$
<|/S|>
<|A|>
no
<|/A|>
```

```text
stage 8.6  generator diophantine_family_8_6  class olympiad_data.generators.number_theory.strategy.DiophantineFamilyGenerator

===== seed 5  tokens 126  answer '(-110, 2)'
Use Bezout coefficients to produce a particular solution of $18x+999y=18$.
<|S|>
<|0|> $\gcd(18,999)=9,\ 9\mid 18$
<|1|> $18(-55)+999(1)=9$
<|2|> $(x_0,y_0)=2(-55,1)=(-110,2)$
<|3|> $18(-110)+999(2)=18$
<|/S|>
<|A|>
(-110, 2)
<|/A|>

===== seed 9  tokens 109  answer 'x = 27t, y = -100t'
Find all integer pairs with $100x+27y=0$.
<|S|>
<|0|> $100x+27y=0 \Rightarrow 100x=-27y$
<|1|> $\gcd(100,27)=1$
<|2|> $x=27t,\ y=-100t$
<|3|> $t\in\mathbb{Z}$
<|/S|>
<|A|>
x = 27t, y = -100t
<|/A|>
```

```text
stage 8.7  generator pythagorean_param_8_7  class olympiad_data.generators.number_theory.strategy.PythagoreanParamGenerator

===== seed 5  tokens 112  answer 'n = 13'
Find Euclid's smaller parameter from odd leg 155 and hypotenuse 493.
<|S|>
<|0|> $a_o=m^2-n^2,\ c=m^2+n^2$
<|1|> $\frac{493-155}{2}=169$
<|2|> $n^2=169\Rightarrow n=13$
<|3|> $\text{smaller parameter}=13$
<|/S|>
<|A|>
n = 13
<|/A|>

===== seed 6  tokens 135  answer '(49, 1,200, 1,201)'
Apply Euclid's formula when consecutive parameters are $m=25, n=24$.
<|S|>
<|0|> $25-24=1$
<|1|> $\gcd(25,24)=1,\ 25-24\text{ odd}$
<|2|> $a=m^2-n^2,\ b=2mn,\ c=m^2+n^2$
<|3|> $\text{triple}=(49,1,200,1,201)$
<|/S|>
<|A|>
(49, 1,200, 1,201)
<|/A|>

===== seed 7  tokens 116  answer 'primitive triple'
Validate primitivity of the triple $(2,600,9,831,10,169)$.
<|S|>
<|0|> $2,600^2+9,831^2=10,169^2$
<|1|> $\gcd(2,600,9,831,10,169)=1$
<|2|> $\text{exactly one leg is even}$
<|3|> $\text{primitive triple}$
<|/S|>
<|A|>
primitive triple
<|/A|>

===== seed 9  tokens 98  answer 'not primitive'
Test the coprimality condition before using $m=14, n=8$ for a primitive triple.
<|S|>
<|0|> $\gcd(14,8)=2>1$
<|1|> $a=132,\ b=224,\ c=260$
<|2|> $\gcd(132,224,260)=4$
<|3|> $\text{not primitive}$
<|/S|>
<|A|>
not primitive
<|/A|>

===== seed 17  tokens 85  answer 'not primitive'
Do same-parity parameters $m=9, n=1$ produce a primitive triple?
<|S|>
<|0|> $\gcd(9,1)=1$
<|1|> $9-1\equiv 0 \pmod{2}$
<|2|> $\gcd(18,80,82)=2$
<|3|> $\text{not primitive}$
<|/S|>
<|A|>
not primitive
<|/A|>

===== seed 24  tokens 89  answer 'not primitive'
Decide whether $(595,600,845)$ is a primitive Pythagorean triple.
<|S|>
<|0|> $595^2+600^2=845^2$
<|1|> $\gcd(595,600,845)=5$
<|2|> $5>1$
<|3|> $\text{not primitive}$
<|/S|>
<|A|>
not primitive
<|/A|>
```

## 4. Instance and IR

### 4.1 Where the values live today

Every generator passes one dict to `generate_reasoning(problem_data)`, keyed by
`kind` (= the lane). It holds every value a program needs: `m, r, raw, target,
rhs, a, b, n, base, gap, residue, p, e1, e2, n1, n2, candidate, c, g, xg, yg,
odd_leg, even_leg, hyp, factor`. The migration is to emit the IR from that dict.
The pilot showed the dict is enough: a prototype compiler reading only
`problem_data` matched the DSL answer on 6,651 of 6,651 draws (1,000 seeds per
substage). That run used the withdrawn prelude and the pilot's print forms; the
programs in §5 are the standardized ones and the linter runs each of them.

What the generator must add to emit the IR:

- the surface literal of a class representative (8.1 writes the boundary class
  as `n\equiv 8` in two templates and as `n\equiv -1` in the third; the IR must
  carry the one the question shows, not only `r`);
- the template id, so admission can reject the excluded templates of §1
  (STYLE.md §6.3, reject code `template_excluded`);
- 8.4: `n1, a, n2, b` separately (template 2 fused them in the question text until D-75, §8 B-3).

### 4.2 IR per shape (`olympiad.ir.2`)

| shape | example lane | facts | relations | query | comparator type |
|---|---|---|---|---|---|
| E | `negative_residue` | `n := -3`, `m := 13` | none | `n^2 % m` | `int` |
| E | `recover_params` | `a, b, c` (the triple) | none | `next((m, n) in bounded range : {m²−n², 2mn, m²+n²} = {a, b, c})` | `record`, `read: m = $0, n = $1 => ($0, $1)` |
| S | `linear_factor_constraint` | `a, r, m` | none | `{n : n in range(m), a·(n − r) % m = 0}` | `set` |
| V-search | `converse_residue` | `target, m` | none | `exists x in range(m): (x² − target) % m = 0` | `label` (`yes`, `no`) |
| V-closed | `target_gcd_check` | `n := residue`, `base, gap, target` | none | `gcd(n + base, n + base + gap) = target` | `label` (`yes`, `no`) |
| B | `no_solution` / `integer_family` | `a, b, c` | `x, y, g := gcdex(a, b)` | `(x·c÷g + (b÷g)t, y·c÷g − (a÷g)t)` if `c % g = 0` else the label | `record` (family) or `label` (no solution) |

`olympiad.ir.2` needs three things the spec grammar lacks: a bounded quantifier
and a set builder in `pred` relations (`exists x in range(E)`,
`{f(x) : x in range(E), P(x)}`, with `E` an arith expression of facts), a
`verdict` answer type carrying the DSL's label pair `(pos, neg)`, and a
conditional query for the B shape (one question template reaches both outcomes,
so the program branches inside one expression). The pilot's "answer surface
template" (`"m = {m}, n = {n}"`) is no longer needed: the program prints a tuple
and the `read:` pattern maps the DSL answer to it (STYLE.md §4.4, §7).

`sym` table entries this band uses, each with a parity result:
`sympy.gcdex(a, b)` equals the generator's `_extended_gcd` on all 107 `(a, b)`
pairs the generator can draw (100 for `integer_family`, `particular_solution`,
`zero_rhs_family`; 7 for `no_solution`; measured 2026-09-26);
`sympy.multiplicity(p, N)` is v_p by definition; `math.isqrt`, `math.gcd`,
`math.lcm` are exact.

## 5. Tool records

Every record below is rendered by `scripts/trace_design/make_record.py` from the
live draw and checked by `lint_records.py`: the question is the sampler's (or a
labelled beside correction of a real draw), the phrase and its position come
from the seed (STYLE.md §2.1), the program runs in a fresh
`./.venv/bin/python -I` with no prelude, and its printed value equals the guess
under the typed comparator. Each lane has its pilot seeds where they exist, one
record per distinct question form where the forms give different programs, v1's
largest instance (largest modulus, operand or triple), and its largest record
by token count over the admitted draws of seeds 1-400 (STYLE.md §9). Nothing in
this family comes near 512.

**Sweep, seeds 1-400.** A scratch script (`/tmp/claude-1000/phaseB/G1/sweep.py`,
not committed) built the program of every draw from the question text alone
(the beside lanes: the corrected question), matched it against the lane
template with the linter's matcher, checked that every question number reaches
the program, ran it, and compared the value with the guess through the
linter's comparator: every admitted draw of every lane, 0 mismatches, 0
template misses. The token table is the worst case over the admitted draws.
"v1 form" is the v1 program of the same draw with the v2 phrase, so the
difference is the program change alone.

| lane | status | v1 form | v2 form | v2.1 form | seed | what changed |
|---|---|---:|---:|---:|---:|---|
| 8.1 square_residue_set | record | 72 | 72 | 72 | 28 | nothing |
| 8.1 converse_residue | record | 77 | 77 | 77 | 307 | nothing |
| 8.1 negative_residue | record | 67 | 63 | 63 | 251 | `n` read once, inlined (M-7) |
| 8.2 four lanes | beside |  | 78-135 | 78-135 |  | sibling wording and labels (§5.2) |
| 8.3 target_gcd_check | record | 99 | 122 | 122 | 147 | class quantified over one period (§5.3, L30) |
| 8.3 controlled_gap_gcd | record | 88 | 110 | 110 | 251 | the same |
| 8.4 divisibility_threshold | record | 98 | 98 | 98 | 138 | nothing |
| 8.4 threshold_accept | merged | 88 | 88 | 88 | 155 | merged into `divisibility_threshold` (D-76); that lane's worst admitted draw is now seed 256, 96 tokens |
| 8.4 threshold_reject | merged | 92 | 92 | 92 | 251 | the same |
| 8.4 product_power_valuation | record | 90 | 90 | 90 | 385 | `p` read once, inlined (M-7); the worst draw writes no `p=` |
| 8.5 zero_boundary_constraint | record | 132 | 132 | 132 | 216 | nothing |
| 8.5 linear_factor_constraint | record | 144 | 144 | 144 | 14 | nothing |
| 8.5 two candidate lanes | beside |  | 89 | 89 | 47, 136 | `n` read once, inlined (M-7) |
| 8.6 no_solution | record | 138 | 147 | 138 | 51 | `x, y` read once: the gcdex triple is `e`, the gcd `g = e[2]` (M-7); v2.1: `x, y, g = sympy.gcdex(...)` (−9) |
| 8.6 integer_family | record | 153 | 162 | 153 | 127 | the same; v2.1: the same (−9) |
| 8.6 particular_solution | record | 97 | 106 | 97 | 71 | the same; v2.1: the same (−9) |
| 8.6 zero_rhs_family | record | 117 | 115 | 115 | 251 | `sympy.gcd` replaces `math.gcd` (one import fewer) |
| 8.7 generate_primitive | record | 99 | 101 | 101 | 399 | tuple in DSL order, `sorted` (m-11); v2.1: numerals never bound (no change at the worst draw) |
| 8.7 boundary_gap_generate | record | 103 | 105 | 106 | 160 | the same; v2.1: numerals never bound (+1 at seed 160) |
| 8.7 recover_params | record | 157 | 157 | 157 | 230 | nothing |
| 8.7 recover_from_even_leg | record | 160 | 160 | 160 | 39 | nothing |
| 8.7 recover_n_from_leg_hyp | record | 135 | 127 | 127 | 321 | `a_o` read once, inlined (M-7); v2.1: `c` no longer bound (no change at the worst draw; −2 at seed 52) |
| 8.7 validate_primitive | record | 119 | 119 | 119 | 96 | nothing |
| 8.7 reject_nonprimitive | record | 112 | 112 | 112 | 159 | nothing |
| 8.7 two params lanes | beside |  | 101 | 100 | 156, 196 | nothing; v2.1: `m`, `n` no longer bound (−1) |

Largest record in the file: 160 tokens (8.7 `recover_from_even_leg` seed 39; v2 had 162, 8.6 `integer_family` seed 127, now 153).

### 5.0 The five program shapes

| shape | what the program does | last line |
|---|---|---|
| E, evaluate | computes one value or tuple | `print(<expr>)` |
| S, solution set | builds a finite set by a set comprehension | `print({<expr> for n in range(<E>) if <pred>})` |
| V-search, verdict by search | tests existence over a finite domain | `print('<pos>' if any(<pred> for x in range(<E>)) else '<neg>')` |
| V-closed, verdict by closed form | tests one relation | `print('<pos>' if <pred> else '<neg>')` |
| B, branch | decides solvability and builds the family in one expression | `print(<family tuple> if <pred> else '<neg>')` |

The v2 printer (STYLE.md §4.1) writes a generator expression that is the only
argument of a call with one pair of parentheses, `any(... for x in range(10))`.

**Names (STYLE.md §4.3, REVIEW-1 M-7).** A name the program reads once is
inlined; that removed v1's `n = -3` (8.1 `negative_residue`), `p = 2` (8.4),
`n = <c>` (8.5 candidates), `a_o = 91` (8.7) and the unpacked `x, y` of
`sympy.gcdex` (8.6). A numeral is a literal at every use and is never
bound, whatever the question calls it (STYLE.md v2.1 §4.3, item h): v2.1
removed v2's `n = 8` (8.1 `boundary_residue`), `m = 100`, `n = 47` (8.7
triples), `c = 109` (8.7 `recover_n_from_leg_hyp`) and the `m`, `n` of the 8.7
parameter exemplars. An expression used twice or more is bound under the
question's name or the lane's fixed name (`m = 2 + 1` in 8.7, `g`). One call
whose result is a tuple is unpacked in one assignment (`x, y, g =
sympy.gcdex(a, b)`, 8.6). §9 F-1, F-4 and F-8 give the reasons.

### 5.1 Substage 8.1

**`square_residue_set`** (S, `type: set`). Program: `print({n ** 2 % <m> for n in range(<m>)})`.
The comprehension variable is `n` in every template: two templates write `n^2`,
and the third (`List the square residues modulo 8.`) writes no letter, so the
lane's letter is used (§9 F-2). The printed set is compared with the DSL's
`\{0, 1, 4\}` as an unordered collection; no `sorted()`.

```lane
stage: 8.1
lane: square_residue_set
tool: python
type: set
op: search('square residues modulo', q) => square_residues(n1)
op: residue_set(m1, n2)
```

```record
stage: 8.1
lane: square_residue_set
seed: 2
source: sampler
tool: python
kind: value
tokens: 62
---
Find the possible residues of $n^2 \pmod{4}$.
<|tool|>python
import sympy
print(sympy.FiniteSet(*(n ** 2 % 4 for n in range(4))))
<|/tool|>
<|A|>\{0, 1\}<|/A|><|endoftext|>
```

```record
stage: 8.1
lane: square_residue_set
seed: 6
source: sampler
tool: python
kind: value
tokens: 58
---
List the square residues modulo 8.
<|tool|>python
import sympy
print(sympy.FiniteSet(*(x ** 2 % 8 for x in range(8))))
<|/tool|>
<|A|>\{0, 1, 4\}<|/A|><|endoftext|>
```

```record
stage: 8.1
lane: square_residue_set
seed: 19
source: sampler
tool: python
kind: value
tokens: 80
---
Compute the residue set attained by $n^2$ mod 12.
<|tool|>python
import sympy
print(sympy.FiniteSet(*(r for r in range(12) if sympy.is_quad_residue(r, 12))))
<|/tool|>
<|A|>\{0, 1, 4, 9\}<|/A|><|endoftext|>
```

```record
stage: 8.1
lane: square_residue_set
seed: 28
source: sampler
tool: python
kind: value
tokens: 77
---
Find the possible residues of $n^2 \pmod{10}$.
<|tool|>python
import sympy
print(sympy.FiniteSet(*(n ** 2 % 10 for n in range(10))))
<|/tool|>
<|A|>\{0, 1, 4, 5, 6, 9\}<|/A|><|endoftext|>
```

**`converse_residue`** (V-search, `type: label`). Program:
`print('yes' if any(((x ** 2 - <t>) % <m> == 0 for x in range(<m>))) else 'no')`.
The yes and no instances differ only in literals (verdict-blind, STYLE.md §4.4).
The literal `- 0` of seed 7 stays: the program transcribes `x^2 ≡ 0`.

```lane
stage: 8.1
lane: converse_residue
tool: python
type: label
op: search('does residue', q) => is_square_residue(n1, n3)
op: search('square residue modulo', q) => is_square_residue(n1, n2)
op: is_square_residue(n2, n3)
```

```record
stage: 8.1
lane: converse_residue
seed: 5
source: sampler
tool: python
kind: value
tokens: 65
---
Is there an integer $x$ with $x^2\equiv 9\pmod{10}$?
<|tool|>python
import sympy
print('yes' if sympy.sqrt_mod(9, 10) is not None else 'no')
<|/tool|>
<|A|>yes<|/A|><|endoftext|>
```

```record
stage: 8.1
lane: converse_residue
seed: 7
source: sampler
tool: python
kind: value
tokens: 59
---
Test the converse question: does residue 0 occur as $x^2$ mod 5?
<|tool|>python
print('yes' if any(x ** 2 % 5 == 0 for x in range(5)) else 'no')
<|/tool|>
<|A|>yes<|/A|><|endoftext|>
```

```record
stage: 8.1
lane: converse_residue
seed: 13
source: sampler
tool: python
kind: value
tokens: 57
---
Decide whether 6 is a square residue modulo 7.
<|tool|>python
print('yes' if any((x ** 2 - 6) % 7 == 0 for x in range(7)) else 'no')
<|/tool|>
<|A|>no<|/A|><|endoftext|>
```

```record
stage: 8.1
lane: converse_residue
seed: 187
source: sampler
tool: python
kind: value
tokens: 61
---
Test the converse question: does residue 1 occur as $x^2$ mod 12?
<|tool|>python
import sympy
print('yes' if sympy.sqrt_mod(1, 12) is not None else 'no')
<|/tool|>
<|A|>yes<|/A|><|endoftext|>
```

```record
stage: 8.1
lane: converse_residue
seed: 307
source: sampler
tool: python
kind: value
tokens: 72
---
Is there an integer $x$ with $x^2\equiv 11\pmod{12}$?
<|tool|>python
print('yes' if any((x ** 2 - 11) % 12 == 0 for x in range(12)) else 'no')
<|/tool|>
<|A|>no<|/A|><|endoftext|>
```

**`negative_residue`** (E, `type: int`). The stated representative is
substituted into the question's expression `n^2`, as a literal in every
template: `(-3) ** 2 % 13` (unparenthesized `-3 ** 2 % 13` is `-9 % 13 = 4`, a
different value). v1 bound `n = -3` when the question wrote the letter; `n` is
read once, so v2 inlines it (§9 F-1).

```lane
stage: 8.1
lane: negative_residue
tool: python
type: int
op: search('^Reduce', q) => residue_at_class(m1, n3, n2)
op: search('^If', q) => residue_at_class(m2, n1, n2)
op: search('^Normalize', q) => square_of_class(n1, n2)
```

```record
stage: 8.1
lane: negative_residue
seed: 9
source: sampler
tool: python
kind: value
tokens: 71
---
Reduce $n^2$ modulo 13 from the negative residue $n\equiv -3$.
<|tool|>python
import sympy
n = sympy.symbols('n')
print(sympy.Mod(n ** 2, 13).subs(n, -3))
<|/tool|>
<|A|>9<|/A|><|endoftext|>
```

```record
stage: 8.1
lane: negative_residue
seed: 11
source: sampler
tool: python
kind: value
tokens: 48
---
Reduce $n^2$ modulo 13 from the negative residue $n\equiv -12$.
<|tool|>python
print((-12) ** 2 % 13)
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 8.1
lane: negative_residue
seed: 12
source: sampler
tool: python
kind: value
tokens: 49
---
If $n \equiv -3 \pmod{8}$, find $n^2 \pmod{8}$.
<|tool|>python
print((-3) ** 2 % 8)
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 8.1
lane: negative_residue
seed: 50
source: sampler
tool: python
kind: value
tokens: 38
---
Normalize the negative class -3 mod 8, then square it.
<|tool|>python
print(pow(-3, 2, 8))
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 8.1
lane: negative_residue
seed: 251
source: sampler
tool: python
kind: value
tokens: 75
---
If $n \equiv -10 \pmod{11}$, find $n^2 \pmod{11}$.
<|tool|>python
import sympy
n = sympy.symbols('n')
print((n ** 2).subs(n, -10) % 11)
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

**`boundary_residue`** (E, `beside`). The DSL answer is `0` on every draw
(485 of 2,000), because `n ≡ −1` makes `n² + n ≡ 0` for every modulus. The
sibling stage of §8 B-1 draws the linear coefficient, so the value is computed.
Both beside records keep the origin draw's modulus, class and template wording.

```lane
stage: 8.1
lane: boundary_residue
tool: python
type: int
op: search('2[+][0-9]+n[$]', q) => residue_at_class(m1, n4, n3)
op: search('^Reduce', q) => residue_at_class(m1, n3, n2)
op: residue_at_class(m2, n1, n2)
```

```record
stage: 8.1
lane: boundary_residue
seed: 1
source: beside
tool: python
kind: value
note: §8 B-1: the sibling draws the linear coefficient k (here 4), so the answer (1 - k) mod m is computed, not constant 0
tokens: 73
---
Reduce $n^2+4n$ modulo 9 from the boundary class $n\equiv 8$.
<|tool|>python
import sympy
n = sympy.symbols('n')
print((n ** 2 + 4 * n).subs(n, 8) % 9)
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

```record
stage: 8.1
lane: boundary_residue
seed: 4
source: beside
tool: python
kind: value
note: §8 B-1: the sibling draws the linear coefficient k (here 7); largest modulus of seeds 1-400
tokens: 90
---
Reduce $n^2+7n$ modulo 1,000 from the boundary class $n\equiv 999$.
<|tool|>python
import sympy
n = sympy.symbols('n')
print(sympy.Mod(n ** 2 + 7 * n, 1000).subs(n, 999))
<|/tool|>
<|A|>994<|/A|><|endoftext|>
```

### 5.2 Substage 8.2 (all beside)

Every template of every lane states the verdict, and every draw is unsolvable
(2,000 of 2,000). The sibling stage of §8 B-2 asks one neutral question for all
four lanes, `Decide whether <equation or system> has an integer solution.`, and
draws solvable instances too. Its labels are `solution exists` / `no solution`
(§9 F-7): `no solution` is the one empty-solution label of STYLE.md §3.1
(REVIEW-1 M-5), and `solution exists` is the positive label the band-16
sibling of the same concept already uses (`theorem-families.md`, 16.13). v1's
`yes`/`no` pair is gone: M-5 counted `no` as a fifth spelling of "no
solution". Per lane, two beside records keep an origin draw's numbers (the
pilot seed and the lane's largest record), and one changes the right side to a
solvable value to show `solution exists`; its note says which value changed
(STYLE.md §6.3).

`sum_two_squares_impossible` searches `x, y` over `0..isqrt(N)` (§9 F-3); the
bound is code over the question's literal (STYLE.md §4.3).

```lane
stage: 8.2
lane: sum_two_squares_impossible
tool: python
type: label
op: sum_two_squares(m1)
```

```record
stage: 8.2
lane: sum_two_squares_impossible
seed: 1
source: beside
tool: python
kind: value
note: §8 B-2: one neutral wording for the four lanes, labels `solution exists` / `no solution` (§3.1); the origin draw's numbers
tokens: 81
---
Decide whether $x^2+y^2=51$ has an integer solution.
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
print('solution exists' if sympy.diophantine(x ** 2 + y ** 2 - 51) else 'no solution')
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 8.2
lane: sum_two_squares_impossible
seed: 4
source: beside
tool: python
kind: value
note: §8 B-2: one neutral wording for the four lanes, labels `solution exists` / `no solution` (§3.1); the origin draw's numbers
tokens: 86
---
Decide whether $x^2+y^2=1,003$ has an integer solution.
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
print('solution exists' if sympy.diophantine(x ** 2 + y ** 2 - 1003) else 'no solution')
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 8.2
lane: sum_two_squares_impossible
seed: 8
source: beside
tool: python
kind: value
note: §8 B-2: one neutral wording for the four lanes, labels `solution exists` / `no solution` (§3.1); the origin draw's numbers
tokens: 95
---
Decide whether $x^2+y^2=1,003$ has an integer solution.
<|tool|>python
import sympy
print('solution exists' if all(sympy.multiplicity(p, 1003) % 2 == 0 for p in sympy.primefactors(1003) if p % 4 == 3) else 'no solution')
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 8.2
lane: sum_two_squares_impossible
seed: 3
source: beside
tool: python
kind: value
note: §8 B-2: the sibling draws solvable instances too; the origin right side 83 is changed to 85 (= 2² + 9²) to show the `solution exists` label
tokens: 92
---
Decide whether $x^2+y^2=85$ has an integer solution.
<|tool|>python
import math
print('solution exists' if any(math.isqrt(85 - x ** 2) ** 2 == 85 - x ** 2 for x in range(math.isqrt(85) + 1)) else 'no solution')
<|/tool|>
<|A|>solution exists<|/A|><|endoftext|>
```

```lane
stage: 8.2
lane: single_square_impossible
tool: python
type: label
op: search('square-residue table', q) => square_mod_solvable(n2, n1)
op: square_mod_solvable(n2, n3)
```

```record
stage: 8.2
lane: single_square_impossible
seed: 2
source: beside
tool: python
kind: value
note: §8 B-2: one neutral wording for the four lanes, labels `solution exists` / `no solution` (§3.1); the origin draw's numbers
tokens: 65
---
Decide whether $x^2\equiv 2\pmod{4}$ has an integer solution.
<|tool|>python
import sympy
print('solution exists' if sympy.sqrt_mod(2, 4) is not None else 'no solution')
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 8.2
lane: single_square_impossible
seed: 14
source: beside
tool: python
kind: value
note: §8 B-2: one neutral wording for the four lanes, labels `solution exists` / `no solution` (§3.1); the origin draw's numbers
tokens: 65
---
Decide whether $x^2\equiv 8\pmod{9}$ has an integer solution.
<|tool|>python
import sympy
print('solution exists' if sympy.sqrt_mod(8, 9) is not None else 'no solution')
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 8.2
lane: single_square_impossible
seed: 70
source: beside
tool: python
kind: value
note: §8 B-2: one neutral wording for the four lanes, labels `solution exists` / `no solution` (§3.1); the origin draw's numbers
tokens: 65
---
Decide whether $x^2\equiv 6\pmod{8}$ has an integer solution.
<|tool|>python
import sympy
print('solution exists' if sympy.is_quad_residue(6, 8) else 'no solution')
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 8.2
lane: single_square_impossible
seed: 6
source: beside
tool: python
kind: value
note: §8 B-2: the sibling draws square residues too; the origin target 5 is changed to 1 to show the `solution exists` label
tokens: 65
---
Decide whether $x^2\equiv 1\pmod{8}$ has an integer solution.
<|tool|>python
import sympy
print('solution exists' if sympy.sqrt_mod(1, 8) is not None else 'no solution')
<|/tool|>
<|A|>solution exists<|/A|><|endoftext|>
```

```lane
stage: 8.2
lane: linear_congruence_impossible
tool: python
type: label
op: linear_mod_solvable(n1, n2, n3)
```

```record
stage: 8.2
lane: linear_congruence_impossible
seed: 5
source: beside
tool: python
kind: value
note: §8 B-2: one neutral wording for the four lanes, labels `solution exists` / `no solution` (§3.1); the origin draw's numbers
tokens: 74
---
Decide whether $12x\equiv 10\pmod{18}$ has an integer solution.
<|tool|>python
print('solution exists' if any((12 * x - 10) % 18 == 0 for x in range(18)) else 'no solution')
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 8.2
lane: linear_congruence_impossible
seed: 71
source: beside
tool: python
kind: value
note: §8 B-2: one neutral wording for the four lanes, labels `solution exists` / `no solution` (§3.1); the origin draw's numbers
tokens: 79
---
Decide whether $100x\equiv 11\pmod{1,000}$ has an integer solution.
<|tool|>python
import sympy
print('solution exists' if 11 % sympy.gcd(100, 1000) == 0 else 'no solution')
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 8.2
lane: linear_congruence_impossible
seed: 7
source: beside
tool: python
kind: value
note: §8 B-2: the sibling draws solvable congruences too; the origin right side 6 is changed to 5 (gcd 5 divides it) to show the `solution exists` label
tokens: 72
---
Decide whether $10x\equiv 5\pmod{15}$ has an integer solution.
<|tool|>python
print('solution exists' if any((10 * x - 5) % 15 == 0 for x in range(15)) else 'no solution')
<|/tool|>
<|A|>solution exists<|/A|><|endoftext|>
```

The CRT search covers one period, `range(math.lcm(m, n))`.

```lane
stage: 8.2
lane: incompatible_crt_pair
tool: python
type: label
op: search('shared gcd of', q) => crt_solvable(n3, n1, n4, n2)
op: crt_solvable(n1, n2, n3, n4)
```

```record
stage: 8.2
lane: incompatible_crt_pair
seed: 9
source: beside
tool: python
kind: value
note: §8 B-2: one neutral wording for the four lanes, labels `solution exists` / `no solution` (§3.1); the origin draw's numbers
tokens: 101
---
Decide whether the system $x\equiv 8\pmod{12}$, $x\equiv 3\pmod{18}$ has an integer solution.
<|tool|>python
import math
print('solution exists' if any(x % 12 == 8 and x % 18 == 3 for x in range(math.lcm(12, 18))) else 'no solution')
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 8.2
lane: incompatible_crt_pair
seed: 83
source: beside
tool: python
kind: value
note: §8 B-2: one neutral wording for the four lanes, labels `solution exists` / `no solution` (§3.1); the origin draw's numbers
tokens: 117
---
Decide whether the system $x\equiv 99\pmod{100}$, $x\equiv 100\pmod{1,000}$ has an integer solution.
<|tool|>python
import math
print('solution exists' if any(x % 100 == 99 and x % 1000 == 100 for x in range(math.lcm(100, 1000))) else 'no solution')
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 8.2
lane: incompatible_crt_pair
seed: 250
source: beside
tool: python
kind: value
note: §8 B-2: one neutral wording for the four lanes, labels `solution exists` / `no solution` (§3.1); the origin draw's numbers
tokens: 108
---
Decide whether the system $x\equiv 99\pmod{100}$, $x\equiv 100\pmod{1,000}$ has an integer solution.
<|tool|>python
import sympy
print('solution exists' if sympy.ntheory.modular.crt([100, 1000], [99, 100]) is not None else 'no solution')
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 8.2
lane: incompatible_crt_pair
seed: 11
source: beside
tool: python
kind: value
note: §8 B-2: the sibling draws compatible systems too; the origin residue 100 is changed to 199 (199 ≡ 99 mod 100) to show the `solution exists` label
tokens: 108
---
Decide whether the system $x\equiv 99\pmod{100}$, $x\equiv 199\pmod{1,000}$ has an integer solution.
<|tool|>python
import sympy
print('solution exists' if sympy.ntheory.modular.crt([100, 1000], [99, 199]) is not None else 'no solution')
<|/tool|>
<|A|>solution exists<|/A|><|endoftext|>
```

### 5.3 Substage 8.3

**`consecutive_gcd`**: no record (coverage `none`). The answer is `1` on every
draw (696 of 2,000) by the Euclid difference, and the question gives no `n` to
compute with.

**`target_gcd_check`** (V-closed, `type: label`). The question states a
property of every `n` in the class `n ≡ r (mod m)`. The gcd of `n + a` and
`n + b` depends only on `n` modulo `b − a`, so one period of the class,
`n = r, r + m, ..., ` below `m·(b − a)`, covers every case, and the program
checks the set of gcd values over it (§9 F-1):
`print('yes' if {math.gcd(n + <a>, n + <b>) for n in range(<r>, <m> * (<b> - <a>), <m>)} == {<target>} else 'no')`.
v1 substituted the representative (`n = <r>`), which drops the modulus `m`, a
given (L30, REVIEW-1 grounding); the period form uses every given and also
checks that the gcd is the same for the whole class. Cost: +23 tokens worst
case (§5 table). In seeds 1-400 the stated modulus equals `b − a` in every
draw; the program does not rely on it.

```lane
stage: 8.3
lane: target_gcd_check
tool: python
type: label
op: search('^Can', q) => gcd_on_class_is(n3, n1, n2, n4, n5)
op: gcd_on_class_is(n1, n2, n3, n4, n5)
```

```record
stage: 8.3
lane: target_gcd_check
seed: 5
source: sampler
tool: python
kind: value
tokens: 104
---
Accept or reject gcd 2 for $n+87$ and $n+95$ when $n \equiv 0 \pmod{8}$.
<|tool|>python
import sympy
print('yes' if {sympy.gcd(n + 87, n + 95) for n in range(0, 8 * (95 - 87), 8)} == {2} else 'no')
<|/tool|>
<|A|>no<|/A|><|endoftext|>
```

```record
stage: 8.3
lane: target_gcd_check
seed: 6
source: sampler
tool: python
kind: value
tokens: 104
---
Accept or reject gcd 1 for $n+37$ and $n+41$ when $n \equiv 0 \pmod{4}$.
<|tool|>python
import sympy
print('yes' if {sympy.gcd(n + 37, n + 41) for n in range(0, 4 * (41 - 37), 4)} == {1} else 'no')
<|/tool|>
<|A|>yes<|/A|><|endoftext|>
```

```record
stage: 8.3
lane: target_gcd_check
seed: 10
source: sampler
tool: python
kind: value
tokens: 105
---
Check the target gcd 1 for $n+96$ and $n+100$ under $n\equiv 1$ mod 4.
<|tool|>python
import sympy
print('yes' if {sympy.igcd(n + 96, n + 100) for n in range(1, 4 * (100 - 96), 4)} == {1} else 'no')
<|/tool|>
<|A|>yes<|/A|><|endoftext|>
```

```record
stage: 8.3
lane: target_gcd_check
seed: 147
source: sampler
tool: python
kind: value
tokens: 117
---
Accept or reject gcd 3 for $n+999$ and $n+1,017$ when $n \equiv 14 \pmod{18}$.
<|tool|>python
import math
print('yes' if {math.gcd(n + 999, n + 1017) for n in range(14, 18 * (1017 - 999), 18)} == {3} else 'no')
<|/tool|>
<|A|>no<|/A|><|endoftext|>
```

**`controlled_gap_gcd`** (E, `type: int`). The same period form, unpacked into
its one value:
`g, = {math.gcd(n + <a>, n + <b>) for n in range(<r>, <m> * (<b> - <a>), <m>)}`,
then `print(g)`. The question says the gcd is fixed; the unpacking raises unless
the set over the period holds exactly one value, so the program checks that
claim and prints the value the DSL answers (`3`, not the set `{3}`) (§9 F-1).

W-OPFIX (2026-11-07): the op compiler had brought back the v1 representative
form (`math.gcd(1 + 96, 1 + 99)`, the modulus consumed, 251 rows); both ops now
write the period form above, and the compiler no longer lets an emitter
consume an argument (STYLE §8.5, L30).

```lane
stage: 8.3
lane: controlled_gap_gcd
tool: python
type: int
op: search('^If', q) => gcd_on_class(n3, n4, n1, n2)
op: gcd_on_class(n1, n2, n3, n4)
```

```record
stage: 8.3
lane: controlled_gap_gcd
seed: 7
source: sampler
tool: python
kind: value
tokens: 95
---
Find the fixed gcd of $n+96$ and $n+99$ when $n \equiv 1 \pmod{3}$.
<|tool|>python
import math
g, = {math.gcd(n + 96, n + 99) for n in range(1, 3 * (99 - 96), 3)}
print(g)
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 8.3
lane: controlled_gap_gcd
seed: 12
source: sampler
tool: python
kind: value
tokens: 96
---
Use a Euclidean difference to compute $\gcd(n+48,n+52)$ from $n\equiv 1$ mod 4.
<|tool|>python
import sympy
g, = {sympy.gcd(n + 48, n + 52) for n in range(1, 4 * (52 - 48), 4)}
print(g)
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 8.3
lane: controlled_gap_gcd
seed: 13
source: sampler
tool: python
kind: value
tokens: 92
---
If $n \equiv 1 \pmod{4}$, find $\gcd(n+27, n+31)$.
<|tool|>python
import math
g, = {math.gcd(n + 27, n + 31) for n in range(1, 4 * (31 - 27), 4)}
print(g)
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 8.3
lane: controlled_gap_gcd
seed: 192
source: sampler
tool: python
kind: value
tokens: 107
---
Use a Euclidean difference to compute $\gcd(n+999,n+1,011)$ from $n\equiv 0$ mod 12.
<|tool|>python
import math
g, = {math.gcd(n + 999, n + 1011) for n in range(0, 12 * (1011 - 999), 12)}
print(g)
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

```record
stage: 8.3
lane: controlled_gap_gcd
seed: 251
source: sampler
tool: python
kind: value
tokens: 107
---
Use a Euclidean difference to compute $\gcd(n+999,n+1,009)$ from $n\equiv 2$ mod 10.
<|tool|>python
import math
g, = {math.gcd(n + 999, n + 1009) for n in range(2, 10 * (1009 - 999), 10)}
print(g)
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

### 5.4 Substage 8.4

`divisibility_threshold` is the one threshold lane since D-76 (the maintainer,
2026-10-06). Before it, three lanes (`divisibility_threshold`,
`threshold_accept`, `threshold_reject`) shared all three templates and each
lane's verdict was constant (yes 100/100, yes 97/97, no 94/94 in seeds
1-400), so `yes` was right 2 times in 3 without computing. Now the generator
draws the target, then a fair yes/no side, then the exponents with
`v_p(N)` in `[t, t + 3]` (yes) or `[t - 4, t - 1]` (no): the verdict is 149 yes
/ 142 no in seeds 1-400, and the best guess from the target alone is right on
51.1% of the even seeds of 1-20,000 when fit on the odd ones (a constant
guess: 49.8%; before D-76: 65.7% and 65.3%). Records use template 1 only
(`Decide whether $p^{t}$ divides $A^{r}\cdot B^{s}$.`); templates 2 and 3 are
excluded (§8 B-3b, B-4). Program:
`print('yes' if <A> ** <r> * <B> ** <s> % <p> ** <t> == 0 else 'no')`,
the definition of `p^t | N` (STYLE.md A.1 C-04: definition, not the valuation
method the question may name), or the valuation through `sympy.factorint` or
`sympy.multiplicity`. The records hold each of the three programs with both
verdicts, and the largest `yes` (seed 256) and `no` (seed 171) records.

```lane
stage: 8.4
lane: divisibility_threshold
tool: python
type: label
exclude: search('Use valuations to test', q)
exclude: search('Compare the', q)
op: divides(m1, m2)
```

```record
stage: 8.4
lane: divisibility_threshold
seed: 1
source: sampler
tool: python
kind: value
tokens: 80
---
Decide whether $2^{8}$ divides $4,608^{1}\cdot18^{1}$.
<|tool|>python
import sympy
print('yes' if sympy.factorint(4608 ** 1 * 18 ** 1).get(2, 0) >= 8 else 'no')
<|/tool|>
<|A|>yes<|/A|><|endoftext|>
```

```record
stage: 8.4
lane: divisibility_threshold
seed: 5
source: sampler
tool: python
kind: value
tokens: 80
---
Decide whether $5^{10}$ divides $1,250^{2}\cdot3^{2}$.
<|tool|>python
import sympy
print('yes' if sympy.factorint(1250 ** 2 * 3 ** 2).get(5, 0) >= 10 else 'no')
<|/tool|>
<|A|>no<|/A|><|endoftext|>
```

```record
stage: 8.4
lane: divisibility_threshold
seed: 20
source: sampler
tool: python
kind: value
tokens: 71
---
Decide whether $5^{8}$ divides $50^{3}\cdot35^{2}$.
<|tool|>python
import sympy
print('yes' if sympy.multiplicity(5, 50 ** 3 * 35 ** 2) >= 8 else 'no')
<|/tool|>
<|A|>yes<|/A|><|endoftext|>
```

```record
stage: 8.4
lane: divisibility_threshold
seed: 7
source: sampler
tool: python
kind: value
tokens: 73
---
Decide whether $3^{13}$ divides $891^{3}\cdot8^{2}$.
<|tool|>python
import sympy
print('yes' if sympy.multiplicity(3, 891 ** 3 * 8 ** 2) >= 13 else 'no')
<|/tool|>
<|A|>no<|/A|><|endoftext|>
```

```record
stage: 8.4
lane: divisibility_threshold
seed: 8
source: sampler
tool: python
kind: value
tokens: 69
---
Decide whether $5^{12}$ divides $6,250^{3}\cdot2^{1}$.
<|tool|>python
print('yes' if 6250 ** 3 * 2 ** 1 % 5 ** 12 == 0 else 'no')
<|/tool|>
<|A|>yes<|/A|><|endoftext|>
```

```record
stage: 8.4
lane: divisibility_threshold
seed: 12
source: sampler
tool: python
kind: value
tokens: 78
---
Decide whether $5^{12}$ divides $7,812,500^{1}\cdot35^{2}$.
<|tool|>python
print('yes' if 7812500 ** 1 * 35 ** 2 % 5 ** 12 == 0 else 'no')
<|/tool|>
<|A|>no<|/A|><|endoftext|>
```

```record
stage: 8.4
lane: divisibility_threshold
seed: 256
source: sampler
tool: python
kind: value
tokens: 96
---
Decide whether $5^{23}$ divides $13,671,875^{1}\cdot6,875^{4}$.
<|tool|>python
import sympy
print('yes' if sympy.factorint(13671875 ** 1 * 6875 ** 4).get(5, 0) >= 23 else 'no')
<|/tool|>
<|A|>yes<|/A|><|endoftext|>
```

```record
stage: 8.4
lane: divisibility_threshold
seed: 171
source: sampler
tool: python
kind: value
tokens: 94
---
Decide whether $7^{19}$ divides $161,414,428^{1}\cdot1,176,490^{1}$.
<|tool|>python
print('yes' if 161414428 ** 1 * 1176490 ** 1 % 7 ** 19 == 0 else 'no')
<|/tool|>
<|A|>no<|/A|><|endoftext|>
```

**`product_power_valuation`** (E, `type: int`). Program:
`print(sympy.multiplicity(<p>, <A> ** <r> * <B> ** <s>))`, the same in both
kept templates: `p` is read once, so the `for $p=2$` of one template does not
bind it (STYLE.md §4.3). Template `Compute the p-adic valuation of ...` was
excluded until D-75 (2026-10-06) wrote `\cdot` between its two powers (§8 B-3);
it reads `p` first, as the other two do.

```lane
stage: 8.4
lane: product_power_valuation
tool: python
why-raw: transcriber residue `subscript`: two of the lane's three templates write the valuation as `$v_2(14^{1}\cdot28^{4})$`, so `valuation(p, e)` has no span to read; an op lane needs a transcriber read of `v_p(e)` (W-NT needs/03)
type: int
bind: alt=1|2
---
import sympy
print(sympy.multiplicity(#q1, #q2 ** #q3 * #q4 ** #q5))
====
import sympy
print(sympy.factorint(#q2 ** #q3 * #q4 ** #q5).get(#q1, 0))
```

```record
stage: 8.4
lane: product_power_valuation
seed: 2
source: sampler
tool: python
kind: value
tokens: 61
---
Add prime exponents to evaluate $v_2(14^{1}\cdot28^{4})$.
<|tool|>python
import sympy
print(sympy.multiplicity(2, 14 ** 1 * 28 ** 4))
<|/tool|>
<|A|>9<|/A|><|endoftext|>
```

```record
stage: 8.4
lane: product_power_valuation
seed: 19
source: sampler
tool: python
kind: value
tokens: 68
---
Find $v_2(56^{2}\cdot88^{4})$ for $p=2$.
<|tool|>python
import sympy
print(sympy.factorint(56 ** 2 * 88 ** 4).get(2, 0))
<|/tool|>
<|A|>18<|/A|><|endoftext|>
```

```record
stage: 8.4
lane: product_power_valuation
seed: 359
source: sampler
tool: python
kind: value
tokens: 87
---
Add prime exponents to evaluate $v_7(564,950,498^{2}\cdot7,203^{2})$.
<|tool|>python
import sympy
print(sympy.factorint(564950498 ** 2 * 7203 ** 2).get(7, 0))
<|/tool|>
<|A|>28<|/A|><|endoftext|>
```

```record
stage: 8.4
lane: product_power_valuation
seed: 385
source: sampler
tool: python
kind: value
tokens: 89
---
Add prime exponents to evaluate $v_7(403,536,070^{2}\cdot12,005^{1})$.
<|tool|>python
import sympy
print(sympy.factorint(403536070 ** 2 * 12005 ** 1).get(7, 0))
<|/tool|>
<|A|>22<|/A|><|endoftext|>
```

### 5.5 Substage 8.5

**`zero_boundary_constraint`**, **`linear_factor_constraint`** (S, `type: set`).
Program: `print(sympy.FiniteSet(*(n for n in range(<m>) if <a> * (n - <r>) % <m> == 0)))`,
the question's `m | a(n − r)` as `X % m == 0`. The question's `(n-0)` stays
`n - 0` (seed 6). The set prints through `sympy.FiniteSet`, which prints
sorted: a Python `int` set prints in CPython's table order (`{0, 9, 3, 6}`,
L98, DESIGN-GUIDE N-3). The set is never empty (`n ≡ r` is a solution), so
the print is never `EmptySet`.

```lane
stage: 8.5
lane: zero_boundary_constraint
tool: python
type: set
op: search('^Find', q) => congruence_solutions(m2, n2)
op: congruence_solutions(m1, n1)
```

```record
stage: 8.5
lane: zero_boundary_constraint
seed: 1
source: sampler
tool: python
kind: value
tokens: 86
---
Solve the zero-shift divisibility constraint $57\mid 4n$ modulo 57.
<|tool|>python
import math
import sympy
g = math.gcd(4, 57)
print(sympy.FiniteSet(*(k * (57 // g) for k in range(g))))
<|/tool|>
<|A|>\{0\}<|/A|><|endoftext|>
```

```record
stage: 8.5
lane: zero_boundary_constraint
seed: 3
source: sampler
tool: python
kind: value
tokens: 87
---
Lift the residue class forced by $14\mid 7n$.
<|tool|>python
import sympy
print(sympy.FiniteSet(*(n for n in range(14) if 7 * n % 14 == 0)))
<|/tool|>
<|A|>\{0, 2, 4, 6, 8, 10, 12\}<|/A|><|endoftext|>
```

```record
stage: 8.5
lane: zero_boundary_constraint
seed: 4
source: sampler
tool: python
kind: value
tokens: 83
---
Find $n \pmod{1,000}$ if $1,000\mid 17n$.
<|tool|>python
import sympy
print(sympy.FiniteSet(*(n for n in range(1000) if 17 * n % 1000 == 0)))
<|/tool|>
<|A|>\{0\}<|/A|><|endoftext|>
```

```record
stage: 8.5
lane: zero_boundary_constraint
seed: 216
source: sampler
tool: python
kind: value
tokens: 149
---
Solve the zero-shift divisibility constraint $51\mid 17n$ modulo 51.
<|tool|>python
import math
import sympy
g = math.gcd(17, 51)
print(sympy.FiniteSet(*(k * (51 // g) for k in range(g))))
<|/tool|>
<|A|>\{0, 3, 6, 9, 12, 15, 18, 21, 24, 27, 30, 33, 36, 39, 42, 45, 48\}<|/A|><|endoftext|>
```

```lane
stage: 8.5
lane: linear_factor_constraint
tool: python
type: set
op: search('^Find', q) => congruence_solutions(m2, n2)
op: congruence_solutions(m1, n1)
```

```record
stage: 8.5
lane: linear_factor_constraint
seed: 2
source: sampler
tool: python
kind: value
tokens: 82
---
Lift the reduced residue class from $100\mid 7(n-94)$.
<|tool|>python
import sympy
print(sympy.FiniteSet(*(n for n in range(100) if 7 * (n - 94) % 100 == 0)))
<|/tool|>
<|A|>\{94\}<|/A|><|endoftext|>
```

```record
stage: 8.5
lane: linear_factor_constraint
seed: 6
source: sampler
tool: python
kind: value
tokens: 94
---
Find $n \pmod{100}$ if $100\mid 3(n-0)$.
<|tool|>python
import math
import sympy
g = math.gcd(3, 100)
print(sympy.FiniteSet(*(k * (100 // g) % 100 for k in range(g))))
<|/tool|>
<|A|>\{0\}<|/A|><|endoftext|>
```

```record
stage: 8.5
lane: linear_factor_constraint
seed: 10
source: sampler
tool: python
kind: value
tokens: 92
---
Solve the divisibility constraint $12\mid 5(n-7)$ modulo 12.
<|tool|>python
import math
import sympy
g = math.gcd(5, 12)
print(sympy.FiniteSet(*((7 + k * (12 // g)) % 12 for k in range(g))))
<|/tool|>
<|A|>\{7\}<|/A|><|endoftext|>
```

```record
stage: 8.5
lane: linear_factor_constraint
seed: 31
source: sampler
tool: python
kind: value
tokens: 114
---
Find $n \pmod{1,000}$ if $1,000\mid 6(n-700)$.
<|tool|>python
import math
import sympy
g = math.gcd(6, 1000)
print(sympy.FiniteSet(*((700 + k * (1000 // g)) % 1000 for k in range(g))))
<|/tool|>
<|A|>\{200, 700\}<|/A|><|endoftext|>
```

```record
stage: 8.5
lane: linear_factor_constraint
seed: 14
source: sampler
tool: python
kind: value
tokens: 161
---
Solve the divisibility constraint $54\mid 18(n-15)$ modulo 54.
<|tool|>python
import math
import sympy
g = math.gcd(18, 54)
print(sympy.FiniteSet(*((15 + k * (54 // g)) % 54 for k in range(g))))
<|/tool|>
<|A|>\{0, 3, 6, 9, 12, 15, 18, 21, 24, 27, 30, 33, 36, 39, 42, 45, 48, 51\}<|/A|><|endoftext|>
```

**`candidate_accept`**, **`candidate_reject`** (V-closed, `beside`). Every
template states the verdict (996 of 996 draws). The sibling (§8 B-5) asks both
lanes one neutral question, `Does $n\equiv c\pmod{m}$ satisfy $m\mid a(n-r)$?`,
with the origin draw's numbers. Program:
`print('yes' if <a> * (<c> - <r>) % <m> == 0 else 'no')`: the representative is
substituted (it is read once), and `a·(n − r) mod m` depends only on `n` mod `m`,
so the stated representative decides the whole class.

```lane
stage: 8.5
lane: candidate_accept
tool: python
type: label
op: search('modulo [0-9]+[.]$', q) => divides_at_class(m1, n1, n5)
op: search('equiv', q) => divides_at_class(m2, n1, n2)
op: divides_at_class(m1, n1, n2)
```

```record
stage: 8.5
lane: candidate_accept
seed: 5
source: beside
tool: python
kind: value
note: §8 B-5: one neutral yes/no wording for accepted and rejected candidates; the origin draw's numbers
tokens: 94
---
Does $n\equiv 29\pmod{56}$ satisfy $56\mid 18(n-1)$?
<|tool|>python
import sympy
n = sympy.symbols('n')
print('yes' if sympy.Mod(18 * (n - 1), 56).subs(n, 29) == 0 else 'no')
<|/tool|>
<|A|>yes<|/A|><|endoftext|>
```

```record
stage: 8.5
lane: candidate_accept
seed: 47
source: beside
tool: python
kind: value
note: §8 B-5: one neutral yes/no wording for accepted and rejected candidates; the origin draw's numbers
tokens: 83
---
Does $n\equiv 763\pmod{1,000}$ satisfy $1,000\mid 12(n-263)$?
<|tool|>python
print('yes' if 12 * (763 - 263) % 1000 == 0 else 'no')
<|/tool|>
<|A|>yes<|/A|><|endoftext|>
```

```lane
stage: 8.5
lane: candidate_reject
tool: python
type: label
op: search('modulo [0-9]+[.]$', q) => divides_at_class(m1, n1, n5)
op: search('equiv', q) => divides_at_class(m2, n1, n2)
op: divides_at_class(m1, n1, n2)
```

```record
stage: 8.5
lane: candidate_reject
seed: 9
source: beside
tool: python
kind: value
note: §8 B-5: one neutral yes/no wording for accepted and rejected candidates; the origin draw's numbers
tokens: 88
---
Does $n\equiv 22\pmod{23}$ satisfy $23\mid 6(n-5)$?
<|tool|>python
import sympy
n = sympy.symbols('n')
print('yes' if (6 * (n - 5)).subs(n, 22) % 23 == 0 else 'no')
<|/tool|>
<|A|>no<|/A|><|endoftext|>
```

```record
stage: 8.5
lane: candidate_reject
seed: 64
source: beside
tool: python
kind: value
note: §8 B-5: one neutral yes/no wording for accepted and rejected candidates; the origin draw's numbers
tokens: 81
---
Does $n\equiv 276\pmod{1,000}$ satisfy $1,000\mid 2(n-208)$?
<|tool|>python
print('yes' if 2 * (276 - 208) % 1000 == 0 else 'no')
<|/tool|>
<|A|>no<|/A|><|endoftext|>
```

```record
stage: 8.5
lane: candidate_reject
seed: 136
source: beside
tool: python
kind: value
note: §8 B-5: one neutral yes/no wording for accepted and rejected candidates; the origin draw's numbers
tokens: 108
---
Does $n\equiv 206\pmod{1,000}$ satisfy $1,000\mid 17(n-782)$?
<|tool|>python
import sympy
n = sympy.symbols('n')
print('yes' if sympy.Mod(17 * (n - 782), 1000).subs(n, 206) == 0 else 'no')
<|/tool|>
<|A|>no<|/A|><|endoftext|>
```

### 5.6 Substage 8.6

**`no_solution`**, **`integer_family`** (B). The template `Solve in integers:
$ax+by=c$.` is shared by both lanes (368 of 2,000 draws: 174 unsolvable, 194
solvable), so one program carries both outcomes (STYLE.md §4.4, one template
per lane covering every reachable branch):

```text
import sympy
t = sympy.symbols('t')
x, y, g = sympy.gcdex(<a>, <b>)
print((x * <c> // g + <b> // g * t, y * <c> // g - <a> // g * t) if <c> % g == 0 else 'no integer solutions')
```

`sympy.gcdex(a, b)` returns `(s, u, g)` with `s·a + u·b = g`. STYLE.md v2.1
§4.3 unpacks one call's tuple in one assignment and exempts the unpacked names
from the read-once rule, so v2.1 is back to v1's `x, y, g` (§9 F-4); v2's
`e = sympy.gcdex(...)`, `g = e[2]` cost 9 tokens more on every record. The two
lanes share one lane block (STYLE.md §5.3, L53): the question cannot tell them
apart, so they are one template group.

`integer_family` uses the same program on its own two templates, which reach
only the family branch. A family record has `type: record` with
`read: x = $0 + $1t, y = $2 - $3t => ($0 + $1 * t, $2 - $3 * t)`: one slot per
number, so a thousands separator (`-1,110`) is read inside one slot. A
no-solution record has `type: label`. `no_solution` records come only from the
shared template; its other two templates are excluded (§8 B-6).

```lane
stage: 8.6
lane: no_solution integer_family
tool: python
exclude: search('Use the gcd condition', q)
exclude: search('Decide integer solvability', q)
read: no integer solutions => set()
op: bezout_family(m1)
```

```record
stage: 8.6
lane: no_solution
seed: 1
source: sampler
tool: python
kind: value
tokens: 78
---
Solve in integers: $18x+27y=92$.
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
print(sympy.FiniteSet(*sympy.diophantine(18 * x + 27 * y - 92)))
<|/tool|>
<|A|>no integer solutions<|/A|><|endoftext|>
```

```record
stage: 8.6
lane: no_solution
seed: 51
source: sampler
tool: python
kind: value
tokens: 90
---
Solve in integers: $100x+1,000y=1,965$.
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
print(sympy.FiniteSet(*sympy.diophantine(100 * x + 1000 * y - 1965)))
<|/tool|>
<|A|>no integer solutions<|/A|><|endoftext|>
```

```record
stage: 8.6
lane: integer_family
seed: 2
source: sampler
tool: python
kind: value
tokens: 86
---
Solve in integers: $8x+9y=3$.
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
print(sympy.FiniteSet(*sympy.diophantine(8 * x + 9 * y - 3)))
<|/tool|>
<|A|>x = −3 + 9t, y = 3 − 8t<|/A|><|endoftext|>
```

```record
stage: 8.6
lane: integer_family
seed: 14
source: sampler
tool: python
kind: value
tokens: 99
---
Find the integer family for $100x+999y=2$.
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
print(sympy.FiniteSet(*sympy.diophantine(100 * x + 999 * y - 2)))
<|/tool|>
<|A|>x = 20 + 999t, y = −2 − 100t<|/A|><|endoftext|>
```

```record
stage: 8.6
lane: integer_family
seed: 19
source: sampler
tool: python
kind: value
tokens: 92
---
Solve in integers: $99x+9y=90$.
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
print(sympy.FiniteSet(*sympy.diophantine(99 * x + 9 * y - 90)))
<|/tool|>
<|A|>x = 0 + 1t, y = 10 − 11t<|/A|><|endoftext|>
```

```record
stage: 8.6
lane: integer_family
seed: 29
source: sampler
tool: python
kind: value
tokens: 104
---
Find the integer family for $18x+1,000y=20$.
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
print(sympy.FiniteSet(*sympy.diophantine(18 * x + 1000 * y - 20)))
<|/tool|>
<|A|>x = −1,110 + 500t, y = 20 − 9t<|/A|><|endoftext|>
```

```record
stage: 8.6
lane: integer_family
seed: 127
source: sampler
tool: python
kind: value
tokens: 106
---
Solve in integers: $100x+1,000y=1,000$.
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
print(sympy.FiniteSet(*sympy.diophantine(100 * x + 1000 * y - 1000)))
<|/tool|>
<|A|>x = 10 + 10t, y = 0 − 1t<|/A|><|endoftext|>
```

**`particular_solution`** (E, `type: record`). Only `Use Bezout coefficients to
produce a particular solution of ...` is kept; the other two templates ask for
any solution and are excluded (§8 B-7). Program:
`x, y, g = sympy.gcdex(<a>, <b>)`, then `print((x * <c> // g, y * <c> // g))`,
the library call that implements the generator's algorithm (parity 107/107,
§4.2; STYLE.md A.1 C-15).

```lane
stage: 8.6
lane: particular_solution
tool: python
type: record
read: ($0, $1) => ($0, $1)
exclude: search('Find one integer solution', q)
exclude: search('Give a single integer pair', q)
op: bezout_particular(n1, n2, n3)
```

```record
stage: 8.6
lane: particular_solution
seed: 5
source: sampler
tool: python
kind: value
tokens: 87
---
Use Bezout coefficients to produce a particular solution of $18x+999y=18$.
<|tool|>python
import sympy
s, t, g = sympy.gcdex(18, 999)
print((s * 18 // g, t * 18 // g))
<|/tool|>
<|A|>(−110, 2)<|/A|><|endoftext|>
```

```record
stage: 8.6
lane: particular_solution
seed: 16
source: sampler
tool: python
kind: value
tokens: 83
---
Use Bezout coefficients to produce a particular solution of $25x+45y=25$.
<|tool|>python
import sympy
s, t, g = sympy.gcdex(25, 45)
print((s * 25 // g, t * 25 // g))
<|/tool|>
<|A|>(10, −5)<|/A|><|endoftext|>
```

```record
stage: 8.6
lane: particular_solution
seed: 60
source: sampler
tool: python
kind: value
tokens: 89
---
Use Bezout coefficients to produce a particular solution of $15x+1,000y=15$.
<|tool|>python
import sympy
s, t, g = sympy.gcdex(15, 1000)
print((s * 15 // g, t * 15 // g))
<|/tool|>
<|A|>(201, −3)<|/A|><|endoftext|>
```

```record
stage: 8.6
lane: particular_solution
seed: 71
source: sampler
tool: python
kind: value
tokens: 88
---
Use Bezout coefficients to produce a particular solution of $99x+1,000y=2$.
<|tool|>python
import sympy
s, t, g = sympy.gcdex(99, 1000)
print((s * 2 // g, t * 2 // g))
<|/tool|>
<|A|>(−202, 20)<|/A|><|endoftext|>
```

**`zero_rhs_family`** (E, `type: record`,
`read: x = $0t, y = -$1t => ($0 * t, -$1 * t)`). Program:
`g = sympy.gcd(<a>, <b>)` then `print((<b> // g * t, -(<a> // g) * t))`. The
program already imports sympy for `t`, so the gcd is sympy's too (STYLE.md §4.3:
a program with sympy uses sympy numbers); v1's extra `import math` is gone.
The right side `0` is the lane block's `wording:` number: it selects the
homogeneous family form, the way `= 0` does for `sympy.solve` (§9 F-4).
`-(a // g)` is written with the parentheses so the value never depends on
floor division of a negative number.

```lane
stage: 8.6
lane: zero_rhs_family
tool: python
wording: 0
read: no integer solutions => set()
op: bezout_family(m1)
```

```record
stage: 8.6
lane: zero_rhs_family
seed: 9
source: sampler
tool: python
kind: value
tokens: 86
---
Find all integer pairs with $100x+27y=0$.
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
print(sympy.FiniteSet(*sympy.diophantine(100 * x + 27 * y)))
<|/tool|>
<|A|>x = 27t, y = −100t<|/A|><|endoftext|>
```

```record
stage: 8.6
lane: zero_rhs_family
seed: 12
source: sampler
tool: python
kind: value
tokens: 93
---
Parametrize the zero-right-side Diophantine equation $15x+999y=0$.
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
print(sympy.FiniteSet(*sympy.diophantine(15 * x + 999 * y)))
<|/tool|>
<|A|>x = 333t, y = −5t<|/A|><|endoftext|>
```

```record
stage: 8.6
lane: zero_rhs_family
seed: 64
source: sampler
tool: python
kind: value
tokens: 86
---
Find all integer pairs with $8x+1,000y=0$.
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
print(sympy.FiniteSet(*sympy.diophantine(8 * x + 1000 * y)))
<|/tool|>
<|A|>x = 125t, y = −1t<|/A|><|endoftext|>
```

```record
stage: 8.6
lane: zero_rhs_family
seed: 251
source: sampler
tool: python
kind: value
tokens: 99
---
Parametrize the zero-right-side Diophantine equation $21x+1,000y=0$.
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
print(sympy.FiniteSet(*sympy.diophantine(21 * x + 1000 * y)))
<|/tool|>
<|A|>x = 1,000t, y = −21t<|/A|><|endoftext|>
```

### 5.7 Substage 8.7

**`generate_primitive`**, **`boundary_gap_generate`** (E, `type: tuple`,
`read: ($0, $1, $2) => ($0, $1, $2)`). Program: Euclid's formula, in the
DSL's order, `print(sorted([m ** 2 - n ** 2, 2 * m * n, m ** 2 + n ** 2]))`
(§9 F-5, REVIEW-1 m-11). The DSL writes a triple as `(a, b, c)` with
`a < b < c` (smaller leg, larger leg, hypotenuse; checked on every draw of
seeds 1-400), so the ordered comparison now checks the element order that v1's
set comparison ignored. The numbers are literals at each use, whether the
question writes them as a pair (`$(25,6)$`) or by letter (`$m=100, n=47$`):
STYLE.md v2.1 §4.3 never binds a numeral, so the two shapes share one template
(v2 bound `m`, `n` in the named shape). The boundary template writes `m-n=1`
and `n=2`; `m` is then the expression `2 + 1`, used three times, so it is bound
(`m = 2 + 1`) and `n` is the literal. That gives `boundary_gap_generate` a
second template. Cost of the numeral rule: +1 token on the worst draw (seed
160, `m=100, n=99`: a 3-digit literal written four times against a binding).

```lane
stage: 8.7
lane: generate_primitive
tool: python
type: tuple
read: ($0, $1, $2) => ($0, $1, $2)
op: euclid_triple(n1, n2)
```

```record
stage: 8.7
lane: generate_primitive
seed: 2
source: sampler
tool: python
kind: value
tokens: 86
---
Find the primitive triple determined by the coprime opposite-parity pair $(25,6)$.
<|tool|>python
print(sorted([25 ** 2 - 6 ** 2, 2 * 25 * 6, 25 ** 2 + 6 ** 2]))
<|/tool|>
<|A|>(300, 589, 661)<|/A|><|endoftext|>
```

```record
stage: 8.7
lane: generate_primitive
seed: 10
source: sampler
tool: python
kind: value
tokens: 95
---
Generate a primitive Pythagorean triple from $m=100, n=47$.
<|tool|>python
print(sorted([100 ** 2 - 47 ** 2, 2 * 100 * 47, 100 ** 2 + 47 ** 2]))
<|/tool|>
<|A|>(7,791, 9,400, 12,209)<|/A|><|endoftext|>
```

```record
stage: 8.7
lane: generate_primitive
seed: 69
source: sampler
tool: python
kind: value
tokens: 84
---
Apply Euclid's formula to $m=23, n=18$.
<|tool|>python
print(sorted([23 ** 2 - 18 ** 2, 2 * 23 * 18, 23 ** 2 + 18 ** 2]))
<|/tool|>
<|A|>(205, 828, 853)<|/A|><|endoftext|>
```

```record
stage: 8.7
lane: generate_primitive
seed: 399
source: sampler
tool: python
kind: value
tokens: 95
---
Find the primitive triple determined by the coprime opposite-parity pair $(100,3)$.
<|tool|>python
print(sorted([100 ** 2 - 3 ** 2, 2 * 100 * 3, 100 ** 2 + 3 ** 2]))
<|/tool|>
<|A|>(600, 9,991, 10,009)<|/A|><|endoftext|>
```

```lane
stage: 8.7
lane: boundary_gap_generate
tool: python
type: tuple
read: ($0, $1, $2) => ($0, $1, $2)
op: search('boundary case', q) => euclid_triple_gap(n1, n2)
op: euclid_triple(n1, n2)
```

```record
stage: 8.7
lane: boundary_gap_generate
seed: 6
source: sampler
tool: python
kind: value
tokens: 90
---
Apply Euclid's formula when consecutive parameters are $m=25, n=24$.
<|tool|>python
print(sorted([25 ** 2 - 24 ** 2, 2 * 25 * 24, 25 ** 2 + 24 ** 2]))
<|/tool|>
<|A|>(49, 1,200, 1,201)<|/A|><|endoftext|>
```

```record
stage: 8.7
lane: boundary_gap_generate
seed: 14
source: sampler
tool: python
kind: value
tokens: 93
---
Find the primitive triple from the adjacent pair $(100,99)$.
<|tool|>python
print(sorted([100 ** 2 - 99 ** 2, 2 * 100 * 99, 100 ** 2 + 99 ** 2]))
<|/tool|>
<|A|>(199, 19,800, 19,801)<|/A|><|endoftext|>
```

```record
stage: 8.7
lane: boundary_gap_generate
seed: 32
source: sampler
tool: python
kind: value
tokens: 84
---
Generate the primitive triple for the boundary case $m-n=1$ with $n=2$.
<|tool|>python
m = 2 + 1
print(sorted([m ** 2 - 2 ** 2, 2 * m * 2, m ** 2 + 2 ** 2]))
<|/tool|>
<|A|>(5, 12, 13)<|/A|><|endoftext|>
```

```record
stage: 8.7
lane: boundary_gap_generate
seed: 160
source: sampler
tool: python
kind: value
tokens: 97
---
Apply Euclid's formula when consecutive parameters are $m=100, n=99$.
<|tool|>python
print(sorted([100 ** 2 - 99 ** 2, 2 * 100 * 99, 100 ** 2 + 99 ** 2]))
<|/tool|>
<|A|>(199, 19,800, 19,801)<|/A|><|endoftext|>
```

**`recover_params`**, **`recover_from_even_leg`**, **`recover_n_from_leg_hyp`**
(E, search, `type: record`). The program finds `(m, n)` by the definition of
Euclid's parameters (§9 F-6):
`next(((m, n) for m in range(math.isqrt(<c>) + 1) for n in range(m) if <condition>))`.
When the question gives a triple, the condition is
`{m ** 2 - n ** 2, 2 * m * n, m ** 2 + n ** 2} == {<a>, <b>, <c>}`; when it gives
named parts, one equation per part. `recover_n_from_leg_hyp` prints `n` alone
(`read: n = $0 => $0`); both numbers are literals at each use in every
template (v2 bound `c` where the question wrote `c=109`).

```lane
stage: 8.7
lane: recover_params
tool: python
why-raw: D-48: the triple `(369,800,881)` uses the comma as thousands mark and as separator; the transcriber leaves it as `comma-run` residue on 38 of 42 admitted draws (seeds 1-400), and `euclid_recover(n1, n2, n3)` admits the other 4; the raw bind lines pick a reading by digit-group regexes, which an op may not do (ops/CLAUDE.md)
type: record
read: m = $0, n = $1 => ($0, $1)
bind: search(r'\(\d{1,3},\d{3},\d{3}\)', q) => #1=q1.1 #2=q1.2 #3=q1.3
bind: search(r'\(\d{1,3},\d{3},\d{1,2},\d{3}\)', q) => #1=q1.1 #2=q1.2 #3=q2
bind: search(r'\(\d{1,2},\d{1,2},\d{3}\)', q) => #1=q1 #2=q2.1 #3=q2.2
bind: #1=q1 #2=q2 #3=q3
---
import math
print(next((m, n) for m in range(math.isqrt(#3) + 1) for n in range(m) if {m ** 2 - n ** 2, 2 * m * n, m ** 2 + n ** 2} == {#1, #2, #3}))
```

```record
stage: 8.7
lane: recover_params
seed: 1
source: sampler
tool: python
kind: value
tokens: 135
---
Use $c\pm a_o$ to find $(m,n)$ for $(369,800,881)$.
<|tool|>python
import math
print(next((m, n) for m in range(math.isqrt(881) + 1) for n in range(m) if {m ** 2 - n ** 2, 2 * m * n, m ** 2 + n ** 2} == {369, 800, 881}))
<|/tool|>
<|A|>m = 25, n = 16<|/A|><|endoftext|>
```

```record
stage: 8.7
lane: recover_params
seed: 20
source: sampler
tool: python
kind: value
tokens: 141
---
Recover Euclid parameters from the primitive triple $(2,600,9,831,10,169)$.
<|tool|>python
import math
print(next((m, n) for m in range(math.isqrt(10169) + 1) for n in range(m) if {m ** 2 - n ** 2, 2 * m * n, m ** 2 + n ** 2} == {2600, 9831, 10169}))
<|/tool|>
<|A|>m = 100, n = 13<|/A|><|endoftext|>
```

```record
stage: 8.7
lane: recover_params
seed: 304
source: sampler
tool: python
kind: value
tokens: 143
---
Recover Euclid parameters from the primitive triple $(1,351,18,600,18,649)$.
<|tool|>python
import math
print(next((m, n) for m in range(math.isqrt(18649) + 1) for n in range(m) if {m ** 2 - n ** 2, 2 * m * n, m ** 2 + n ** 2} == {1351, 18600, 18649}))
<|/tool|>
<|A|>m = 100, n = 93<|/A|><|endoftext|>
```

```record
stage: 8.7
lane: recover_params
seed: 230
source: sampler
tool: python
kind: value
tokens: 151
---
Use $c\pm a_o$ to find $(m,n)$ for $(2,431,17,400,17,569)$.
<|tool|>python
import math
print(next((m, n) for m in range(math.isqrt(17569) + 1) for n in range(m) if {m ** 2 - n ** 2, 2 * m * n, m ** 2 + n ** 2} == {2431, 17400, 17569}))
<|/tool|>
<|A|>m = 100, n = 87<|/A|><|endoftext|>
```

```lane
stage: 8.7
lane: recover_from_even_leg
tool: python
why-raw: D-48: the triple `(85,132,157)` uses the comma as thousands mark and as separator; the transcriber leaves it as `comma-run` residue on 34 of 48 admitted draws (seeds 1-400), and `euclid_from_even_leg / euclid_recover` admits the other 14; the raw bind lines pick a reading by digit-group regexes, which an op may not do (ops/CLAUDE.md)
type: record
read: m = $0, n = $1 => ($0, $1)
bind: not search('triple', q) => #1=q1 #2=q2 alt=2
bind: search(r'\(\d{1,3},\d{3},\d{3}\)', q) => #1=q1.1 #2=q1.2 #3=q1.3 alt=1
bind: search(r'\(\d{1,3},\d{3},\d{1,2},\d{3}\)', q) => #1=q1.1 #2=q1.2 #3=q2 alt=1
bind: search(r'\(\d{1,2},\d{1,2},\d{3}\)', q) => #1=q1 #2=q2.1 #3=q2.2 alt=1
bind: #1=q1 #2=q2 #3=q3 alt=1
---
import math
print(next((m, n) for m in range(math.isqrt(#3) + 1) for n in range(m) if {m ** 2 - n ** 2, 2 * m * n, m ** 2 + n ** 2} == {#1, #2, #3}))
====
import math
print(next((m, n) for m in range(math.isqrt(#2) + 1) for n in range(m) if 2 * m * n == #1 and m ** 2 + n ** 2 == #2))
```

```record
stage: 8.7
lane: recover_from_even_leg
seed: 3
source: sampler
tool: python
kind: value
tokens: 134
---
Recover $(m,n)$ from $c\pm b_e$ for the triple $(85,132,157)$.
<|tool|>python
import math
print(next((m, n) for m in range(math.isqrt(157) + 1) for n in range(m) if {m ** 2 - n ** 2, 2 * m * n, m ** 2 + n ** 2} == {85, 132, 157}))
<|/tool|>
<|A|>m = 11, n = 6<|/A|><|endoftext|>
```

```record
stage: 8.7
lane: recover_from_even_leg
seed: 15
source: sampler
tool: python
kind: value
tokens: 129
---
For primitive triple $(20,99,101)$ with even leg 20, recover $(m,n)$.
<|tool|>python
import math
print(next((m, n) for m in range(math.isqrt(101) + 1) for n in range(m) if {m ** 2 - n ** 2, 2 * m * n, m ** 2 + n ** 2} == {20, 99, 101}))
<|/tool|>
<|A|>m = 10, n = 1<|/A|><|endoftext|>
```

```record
stage: 8.7
lane: recover_from_even_leg
seed: 167
source: sampler
tool: python
kind: value
tokens: 154
---
For primitive triple $(1,351,18,600,18,649)$ with even leg 18,600, recover $(m,n)$.
<|tool|>python
import math
print(next((m, n) for m in range(math.isqrt(18649) + 1) for n in range(m) if {m ** 2 - n ** 2, 2 * m * n, m ** 2 + n ** 2} == {1351, 18600, 18649}))
<|/tool|>
<|A|>m = 100, n = 93<|/A|><|endoftext|>
```

```record
stage: 8.7
lane: recover_from_even_leg
seed: 4
source: sampler
tool: python
kind: value
tokens: 121
---
Use the even leg 10,200 and hypotenuse 12,601 to recover Euclid parameters.
<|tool|>python
import math
print(next((m, n) for m in range(math.isqrt(12601) + 1) for n in range(m) if 2 * m * n == 10200 and m ** 2 + n ** 2 == 12601))
<|/tool|>
<|A|>m = 100, n = 51<|/A|><|endoftext|>
```

```record
stage: 8.7
lane: recover_from_even_leg
seed: 39
source: sampler
tool: python
kind: value
tokens: 154
---
For primitive triple $(4,671,14,600,15,329)$ with even leg 14,600, recover $(m,n)$.
<|tool|>python
import math
print(next((m, n) for m in range(math.isqrt(15329) + 1) for n in range(m) if {m ** 2 - n ** 2, 2 * m * n, m ** 2 + n ** 2} == {4671, 14600, 15329}))
<|/tool|>
<|A|>m = 100, n = 73<|/A|><|endoftext|>
```

```lane
stage: 8.7
lane: recover_n_from_leg_hyp
tool: python
type: record
read: n = $0 => $0
op: search('^Use', q) => euclid_n_from(n2, n3)
op: euclid_n_from(n1, n2)
```

```record
stage: 8.7
lane: recover_n_from_leg_hyp
seed: 5
source: sampler
tool: python
kind: value
tokens: 61
---
Find Euclid's smaller parameter from odd leg 155 and hypotenuse 493.
<|tool|>python
import math
print(math.isqrt((493 - 155) // 2))
<|/tool|>
<|A|>n = 13<|/A|><|endoftext|>
```

```record
stage: 8.7
lane: recover_n_from_leg_hyp
seed: 13
source: sampler
tool: python
kind: value
tokens: 74
---
For a primitive triple with odd leg 187 and hypotenuse 205, recover $n$.
<|tool|>python
import itertools
print(next(n for n in itertools.count(1) if 2 * n ** 2 == 205 - 187))
<|/tool|>
<|A|>n = 3<|/A|><|endoftext|>
```

```record
stage: 8.7
lane: recover_n_from_leg_hyp
seed: 52
source: sampler
tool: python
kind: value
tokens: 79
---
Use $(c-a_o)/2$ to recover $n$ from $a_o=91, c=109$.
<|tool|>python
import itertools
print(next(n for n in itertools.count(1) if 2 * n ** 2 == 109 - 91))
<|/tool|>
<|A|>n = 3<|/A|><|endoftext|>
```

```record
stage: 8.7
lane: recover_n_from_leg_hyp
seed: 321
source: sampler
tool: python
kind: value
tokens: 78
---
Use $(c-a_o)/2$ to recover $n$ from $a_o=8,911, c=11,089$.
<|tool|>python
import math
print(math.isqrt((11089 - 8911) // 2))
<|/tool|>
<|A|>n = 33<|/A|><|endoftext|>
```

**`validate_primitive`**, **`reject_nonprimitive`** (V-closed, `type: label`).
The shared template `Decide whether $(a,b,c)$ is a primitive Pythagorean
triple.` is balanced (79 `primitive triple`, 73 `not primitive` in 2,000 draws);
the other four templates name the verdict and are excluded (§8 B-8). Program:
`print('primitive triple' if <a> ** 2 + <b> ** 2 == <c> ** 2 and math.gcd(<a>, <b>, <c>) == 1 else 'not primitive')`.

```lane
stage: 8.7
lane: validate_primitive reject_nonprimitive
tool: python
why-raw: D-48: the triple `(595,600,845)` uses the comma as thousands mark and as separator; the transcriber leaves it as `comma-run` residue on 25 of 34 admitted draws (seeds 1-400), and `is_primitive_triple(n1, n2, n3)` admits the other 9; the raw bind lines pick a reading by digit-group regexes, which an op may not do (ops/CLAUDE.md)
type: label
bind: search(r'\(\d{1,3},\d{3},\d{3}\)', q) => #1=q1.1 #2=q1.2 #3=q1.3
bind: search(r'\(\d{1,3},\d{3},\d{1,2},\d{3}\)', q) => #1=q1.1 #2=q1.2 #3=q2
bind: search(r'\(\d{1,2},\d{1,2},\d{3}\)', q) => #1=q1 #2=q2.1 #3=q2.2
bind: #1=q1 #2=q2 #3=q3
exclude: search('Validate primitivity of', q)
exclude: search('is primitive and Pythagorean', q)
exclude: search('Test primitivity for', q)
exclude: search('Validate or reject primitive status', q)
---
import math
print('primitive triple' if #1 ** 2 + #2 ** 2 == #3 ** 2 and math.gcd(#1, #2, #3) == 1 else 'not primitive')
```

```record
stage: 8.7
lane: validate_primitive
seed: 71
source: sampler
tool: python
kind: value
tokens: 84
---
Decide whether $(5,12,13)$ is a primitive Pythagorean triple.
<|tool|>python
import math
print('primitive triple' if 5 ** 2 + 12 ** 2 == 13 ** 2 and math.gcd(5, 12, 13) == 1 else 'not primitive')
<|/tool|>
<|A|>primitive triple<|/A|><|endoftext|>
```

```record
stage: 8.7
lane: validate_primitive
seed: 96
source: sampler
tool: python
kind: value
tokens: 114
---
Decide whether $(7,399,10,200,12,601)$ is a primitive Pythagorean triple.
<|tool|>python
import math
print('primitive triple' if 7399 ** 2 + 10200 ** 2 == 12601 ** 2 and math.gcd(7399, 10200, 12601) == 1 else 'not primitive')
<|/tool|>
<|A|>primitive triple<|/A|><|endoftext|>
```

```record
stage: 8.7
lane: reject_nonprimitive
seed: 24
source: sampler
tool: python
kind: value
tokens: 95
---
Decide whether $(595,600,845)$ is a primitive Pythagorean triple.
<|tool|>python
import math
print('primitive triple' if 595 ** 2 + 600 ** 2 == 845 ** 2 and math.gcd(595, 600, 845) == 1 else 'not primitive')
<|/tool|>
<|A|>not primitive<|/A|><|endoftext|>
```

```record
stage: 8.7
lane: reject_nonprimitive
seed: 195
source: sampler
tool: python
kind: value
tokens: 103
---
Decide whether $(615,4,180,4,225)$ is a primitive Pythagorean triple.
<|tool|>python
import math
print('primitive triple' if 615 ** 2 + 4180 ** 2 == 4225 ** 2 and math.gcd(615, 4180, 4225) == 1 else 'not primitive')
<|/tool|>
<|A|>not primitive<|/A|><|endoftext|>
```

```record
stage: 8.7
lane: reject_nonprimitive
seed: 159
source: sampler
tool: python
kind: value
tokens: 107
---
Decide whether $(2,000,2,805,3,445)$ is a primitive Pythagorean triple.
<|tool|>python
import math
print('primitive triple' if 2000 ** 2 + 2805 ** 2 == 3445 ** 2 and math.gcd(2000, 2805, 3445) == 1 else 'not primitive')
<|/tool|>
<|A|>not primitive<|/A|><|endoftext|>
```

**`reject_non_coprime_params`**, **`reject_same_parity_params`** (V-closed,
`beside`). Both lanes draw `(m, n)` from fixed lists of bad pairs, so every
template answers `not primitive` (469 of 469 draws). The sibling (§8 B-9) asks
`Do Euclid parameters $m=<m>, n=<n>$ produce a primitive triple?` and draws
valid pairs too. Program:
`print('primitive triple' if math.gcd(<m> ** 2 - <n> ** 2, 2 * <m> * <n>, <m> ** 2 + <n> ** 2) == 1 else 'not primitive')`,
the numerals at each use (STYLE.md v2.1 §4.3).

```lane
stage: 8.7
lane: reject_non_coprime_params
tool: python
type: label
op: euclid_params_primitive(n1, n2)
```

```record
stage: 8.7
lane: reject_non_coprime_params
seed: 9
source: beside
tool: python
kind: value
note: §8 B-9: one neutral wording, and the sibling draws valid and invalid pairs; the origin draw's pair
tokens: 76
---
Do Euclid parameters $m=14, n=8$ produce a primitive triple?
<|tool|>python
import sympy
print('primitive triple' if sympy.igcd(14, 8) == 1 and (14 - 8) % 2 == 1 else 'not primitive')
<|/tool|>
<|A|>not primitive<|/A|><|endoftext|>
```

```record
stage: 8.7
lane: reject_non_coprime_params
seed: 156
source: beside
tool: python
kind: value
note: §8 B-9: one neutral wording, and the sibling draws valid and invalid pairs; the origin draw's pair
tokens: 93
---
Do Euclid parameters $m=25, n=10$ produce a primitive triple?
<|tool|>python
import math
print('primitive triple' if math.gcd(25 ** 2 - 10 ** 2, 2 * 25 * 10, 25 ** 2 + 10 ** 2) == 1 else 'not primitive')
<|/tool|>
<|A|>not primitive<|/A|><|endoftext|>
```

```lane
stage: 8.7
lane: reject_same_parity_params
tool: python
type: label
op: euclid_params_primitive(n1, n2)
```

```record
stage: 8.7
lane: reject_same_parity_params
seed: 35
source: beside
tool: python
kind: value
note: §8 B-9: one neutral wording, and the sibling draws valid and invalid pairs; the origin draw's pair
tokens: 71
---
Do Euclid parameters $m=9, n=1$ produce a primitive triple?
<|tool|>python
import math
print('primitive triple' if math.gcd(9, 1) == 1 and (9 - 1) % 2 == 1 else 'not primitive')
<|/tool|>
<|A|>not primitive<|/A|><|endoftext|>
```

```record
stage: 8.7
lane: reject_same_parity_params
seed: 94
source: beside
tool: python
kind: value
note: §8 B-9: one neutral wording, and the sibling draws valid and invalid pairs; the origin draw's pair
tokens: 93
---
Do Euclid parameters $m=25, n=23$ produce a primitive triple?
<|tool|>python
import math
print('primitive triple' if math.gcd(25 ** 2 - 23 ** 2, 2 * 25 * 23, 25 ** 2 + 23 ** 2) == 1 else 'not primitive')
<|/tool|>
<|A|>not primitive<|/A|><|endoftext|>
```

```record
stage: 8.7
lane: reject_same_parity_params
seed: 196
source: beside
tool: python
kind: value
note: §8 B-9: one neutral wording, and the sibling draws valid and invalid pairs; the origin draw's pair
tokens: 79
---
Do Euclid parameters $m=25, n=23$ produce a primitive triple?
<|tool|>python
import sympy
print('primitive triple' if sympy.igcd(25, 23) == 1 and (25 - 23) % 2 == 1 else 'not primitive')
<|/tool|>
<|A|>not primitive<|/A|><|endoftext|>
```

```record
stage: 8.7
lane: reject_same_parity_params
seed: 29
source: beside
tool: python
kind: value
note: §8 B-9: the sibling draws valid pairs too; the origin pair (5, 3) is changed to (5, 2) to show the `primitive triple` label
tokens: 72
---
Do Euclid parameters $m=5, n=2$ produce a primitive triple?
<|tool|>python
import math
print('primitive triple' if math.gcd(5, 2) == 1 and (5 - 2) % 2 == 1 else 'not primitive')
<|/tool|>
<|A|>primitive triple<|/A|><|endoftext|>
```

## 6. Contract check

The program is a function of the question: its template skeleton and its
literals. Each choice a writer could make, and the rule that closes it:

| choice | where | rule |
|---|---|---|
| verdict print, label order, negation | all V | STYLE.md §4.4: DSL labels, positive first, predicate never negated |
| program depends on the verdict | all V | STYLE.md §4.4: verdict-blind; yes and no records differ only in literals (8.1 seeds 5/13, 8.3 seeds 5/6, 8.4 seeds 1/5, 8.7 seeds 71/24) |
| one program or two when lanes share a template | 8.6, 8.7 | STYLE.md §4.4: one template carries every reachable branch |
| follow the method the question names, or the definition | 8.2, 8.4, 8.7 | STYLE.md §4.3: the definition |
| loop or closed form; the loop bound | 8.1, 8.2, 8.5, 8.7 | STYLE.md §4.3: expression search, bound as code from question literals |
| how a congruence or divisibility is written | all | STYLE.md A.1 C-07: `(a - b) % m == 0`, `X % d == 0`, parentheses as `ast.unparse` gives them |
| which representative of `n ≡ r` | 8.1, 8.5 | §9 F-1: the stated one, a literal where it is read once |
| a claim about a whole class | 8.3 | §9 F-1: one period of the class, `range(r, m * (b - a), m)` |
| search variable name | S, V-search, 8.7 search | §9 F-2 |
| sign range of a sum-of-squares search | 8.2 | §9 F-3 |
| family form and names | 8.6 | §9 F-4 |
| triple order | 8.7 | §9 F-5: the DSL's ascending order, `sorted`, compared as an ordered tuple |
| bind a number or write it again | all | §9 F-8 |
| which particular solution | 8.6 | the Bezout pair of `sympy.gcdex`, parity 107/107; the questions that do not name it are excluded (§8 B-7) |
| output format of sets, tuples, labelled values | S, E | STYLE.md §4.4, §7: natural value plus `read:` |

**Hidden choices in the current generator** (each is filed in §8):

1. 8.6 `particular_solution`, two templates ask for "one integer solution" or
   "a single integer pair": infinitely many answers are correct and exact
   grading accepts one (B-7, excluded).
2. 8.6 `integer_family` and `zero_rhs_family`: the question does not say which
   parametrization; the DSL writes the Bezout particular solution and the
   direction `(+b/g, −a/g)`. An equal solution set in another form is scored
   wrong (B-12, does not block; §10 Q-2).
3. 8.4 template 3 does not say what `yes` means (B-4, excluded).
4. DSL trace shape: none found. Each lane's DSL trace is fixed by its template
   or by values the question states (8.6 branches on `g ∤ c`, computable from
   the question). The pilot's check still stands; no new detector was run.

## 7. Phrase classes

The interim bank of STYLE.md §2.1 applies. No phrase needs excluding: the bank
names no program shape. The pilot's extra phrases ("Check it with a Python
program.", "Decide it with code.") are dropped; the bank is fixed by STYLE.md.
"Use Python to find the answer." on a yes/no question (8.1 seed 13) reads
acceptably.

## 8. Beside-stage requirements

Old stages are never edited (R1). Each defect is a requirement for the corrected
sibling stage. **Blocks** means the lane's status is `beside` or `none`, or the
template is excluded; **does not block** means the lane keeps `record`.
Counts are over 2,000 draws per substage at difficulty 1.0 unless stated.

| id | lanes | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|---|
| B-1 | 8.1 `boundary_residue` | The answer varies across draws. Keep the boundary class `n ≡ m−1` and draw the linear coefficient `k` of `n^2+kn` (value `(1−k) mod m`), `k ≠ 1` in at least half the draws. | answer `0` on 485/485 draws, all three templates | blocks (lane `beside`) |
| B-2 | 8.2 all four lanes | Ask one neutral question for the four lanes, `Decide whether <equation or system> has an integer solution.`, and draw solvable instances in about half the draws; labels `solution exists` / `no solution` (STYLE.md §3.1 and the band-16 sibling, §9 F-7). | 2,000/2,000 unsolvable; all 12 templates say `Show that ... has no solution`, `Reject ...`, `Use the ... obstruction` | blocks (lanes `beside`) |
| B-3 | 8.4 all four lanes, template 2 | Write `\cdot` between the two powers. `${n1}^{a}{n2}^{b}$` renders `2^1375^4` (seed 5: `2^1·375^4`), `26,411^19^1` (seed 6: `26411^1·9^1`); the split is lost. | 641 of 2,000 questions (32%) | fixed in the generator (D-75, maintainer go-ahead 2026-10-06): every template writes `\cdot`; seed 6 now reads `26,411^{1}\cdot9^{1}` |
| B-3b | 8.4 threshold lane, template 2 | One math span holds the whole relation (`$5^{11}\mid 2^{1}\cdot375^{4}$`), and the op `divides(m1, m2)` reads the divisor and the dividend as two spans. The sibling writes the relation as two spans, or the op lane gains a reading of one relation span. | 99 of 291 threshold draws, seeds 1-400 (103 before D-76) | blocks template 2 in the threshold lane (excluded) |
| B-4 | 8.4 threshold lane, template 3 | State the comparison: `Compare the 3-adic exponent of N with 26.` has a yes/no answer whose meaning (`≥`) is not in the question. | 491 of 2,000 questions (536 before D-76) | blocks template 3 (excluded) |
| B-4a | 8.4 all lanes | Brace multi-character exponents: `$5^11$`, `$3^26$` read as `5^1·1` in LaTeX. The plain text still reads as one exponent, and the trace repeats it (`3^26\mid N`). | 943 of 2,000 questions (47%) carry an unbraced exponent of 2+ characters | fixed in the questions (D-75, 2026-10-06): every exponent is braced (`$5^{11}$`); the DSL trace still writes `5^11\mid N` (unchanged by D-75) |
| B-4b | 8.4 threshold lanes | Balance the verdict: three lanes shared every template and each lane's verdict was constant (`divisibility_threshold` target = v_p, yes; `threshold_accept` target below, yes; `threshold_reject` target above, no), so `yes` was right 2 times in 3 without computing. | yes 100/100, 97/97, no 94/94 in seeds 1-400 (D-76) | fixed in the generator (D-76, maintainer 2026-10-06): one lane; target, then a fair side, then exponents with v_p in the side's window; 149 yes / 142 no in seeds 1-400 |
| B-5 | 8.5 `candidate_accept`, `candidate_reject` | One neutral wording for both lanes: `Does $n\equiv c\pmod{m}$ satisfy $m\mid a(n-r)$?` | 6 of 6 templates name the verdict (`satisfies`, `passes`, `Confirm the allowed` → `yes`; `fails`, `Reject`, `is not allowed` → `no`); 996/996 draws | blocks (lanes `beside`) |
| B-5a | 8.5 | Drop the `(n-0)` surface when `r = 0` in `linear_factor_constraint` (it restates `zero_boundary_constraint` in another form); `Lift the residue class forced by $14\mid 7n$.` states the modulus of the answer set; the candidate trace line `29-1\equiv 0 = 0 \pmod{28}` chains `≡` and `=`. | seeds 3, 5, 6 | does not block |
| B-6 | 8.6 `no_solution` | Use only wordings shared with the solvable lane. `Decide integer solvability of ...` and `Use the gcd condition for ...` appear only for unsolvable draws. | 311/311 draws of those two templates answer `no integer solutions` | blocks those templates (excluded) |
| B-7 | 8.6 `particular_solution` | Name the solution the answer is: `Use Bezout coefficients to produce a particular solution` (kept). `Find one integer solution to ...` and `Give a single integer pair satisfying ...` accept infinitely many answers and exact grading scores all but one wrong. | 328 of 491 draws use the two open wordings | blocks those templates (excluded) |
| B-8 | 8.7 `validate_primitive`, `reject_nonprimitive` | Use only the shared, balanced wording. `Validate primitivity of`, `Check that ... is primitive and Pythagorean` always answer `primitive triple`; `Test primitivity for`, `Validate or reject primitive status of` always answer `not primitive` (the balanced template is 79/73). | 141 + 133 draws | blocks those templates (excluded) |
| B-9 | 8.7 `reject_non_coprime_params`, `reject_same_parity_params` | Draw valid and invalid pairs, and ask one neutral question (`Do Euclid parameters $m=.., n=..$ produce a primitive triple?`). Today the pairs come from fixed bad lists (`(6,3), (10,4), (14,8), (25,10)`; `(5,3), (7,5), (9,1), (25,23)`) and five of six templates point at the defect (`non-coprime pair`, `same-parity parameters`, `same-parity pair`, `Test the coprimality condition`, `Test the parity condition`). | 469/469 draws answer `not primitive` | blocks (lanes `beside`) |
| B-10 | 8.7 every lane with a triple | Separate tuple elements with `, ` in questions (as the answers already do). `(2,600,9,831,10,169)` (seed 20) is decodable only by the thousands-grouping rule plus the count of three, and `(576,943,1,105)` (seed 220) also groups as `(576943, 1, 105)`; only the ascending order of a triple rules that out. | 8 of 793 triple questions in seeds 1-2,000 have a second 3-number grouping, none of them ascending; the answers `(49, 1,200, 1,201)` are readable only because of the spaces | does not block |
| B-11 | 8.6 `integer_family`, `particular_solution` | Show the extended Euclidean algorithm in the trace; `18(-55)+999(1)=9` is a magic jump. | seed 5 | does not block (DSL trace only) |
| B-12 | 8.6 `integer_family`, `zero_rhs_family` | State the parametrization convention in the question, or grade families as solution sets. | §6 item 2 | does not block |
| B-13 | 8.6 `zero_rhs_family` | Write `x = t` rather than `x = 1t` when `b/g = 1`. | 16 of 2,000 draws (pilot) | does not block |
| B-14 | 8.1 `negative_residue` | Say that the square is reduced modulo `m` in `Normalize the negative class -3 mod 8, then square it.`; draw `raw` so that one residue does not dominate (`-1` and `-(m-1)` both give `1`). | answer `1` on 57/94 draws in seeds 1-400 | does not block |
| B-15 | 8.3 `consecutive_gcd` | None inside the lane: `gcd(n+k, n+k+1) = 1` for every `n`, `k`. A sibling that draws the gap is the lane `controlled_gap_gcd`. | 696/696 draws answer `1` | blocks (lane `none`) |
| B-16 | 8.7 `boundary_gap_generate` | Draw the boundary pair from a range, not a fixed list: today `n` comes from 5 values, so the lane has 5 instances and 5 answers, which a 135M model can memorize (REVIEW-1 m-12 class). | 52 draws in seeds 1-400: `(5, 12, 13)` 14, `(199, 19,800, 19,801)` 13, `(3, 4, 5)` 10, `(19, 180, 181)` 9, `(49, 1,200, 1,201)` 6 | does not block |

## 9. Conventions

The pilot's conventions C-01 to C-16 are resolved in
[STYLE.md Appendix A.1](../STYLE.md#a1-python-bands) (nt-strategy rows). Beyond
STYLE.md, this family fixes:

- **F-1. A class representative is substituted where the value depends only on
  the class; a claim about the whole class is checked over one period.** 8.1
  and 8.5 ask for a value or a verdict that depends only on `n` modulo the
  stated modulus, which the program's own `% m` carries: the stated
  representative is a literal, parenthesized when negative (`(-3) ** 2 % 13`).
  8.3 states that a gcd is fixed on the class `n ≡ r (mod m)`; the gcd of `n + a`
  and `n + b` depends on `n` modulo `b − a`, so the program ranges `n` over one
  period, `range(r, m * (b - a), m)`, and compares the set of values. Reason:
  L30 (every given reaches the program; REVIEW-1 grounding) and the question's
  own claim ("fixed", "when n ≡ r"). Rejected: v1's `n = r` substitution in 8.3
  (drops the modulus, a given, and checks one member of the class); binding
  `n = r` where it is read once (L28); `n = r % m` (a no-op that only mentions
  the modulus); `sympy.gcd` over a symbolic class member (a polynomial gcd,
  another concept that agrees here only by the content argument).
- **F-2. Search and comprehension variables.** The question's letter when it
  writes one (`x` in `x^2 ≡ t`, `n` in `n^2`, `(m,n)`); otherwise the lane's
  fixed letter, which is the DSL trace's: `n` for residue sets, `x` for
  one-variable existence, `x, y` for two squares. Reason: pilot C-09.
- **F-3. Sum-of-two-squares search over `0..isqrt(N)`.** `x` and `−x` give the
  same square, so the nonnegative range decides integer solvability. Rejected:
  `range(-math.isqrt(N), math.isqrt(N) + 1)` (the same verdict at double the
  tokens and search size).
- **F-4. Families print sympy expressions in `t`.** `t = sympy.symbols('t')`,
  `x, y, g = sympy.gcdex(a, b)` (one tuple assignment, STYLE.md v2.1 §4.3), and
  the family tuple `(x(t), y(t))`. Reason: the DSL answer `x = -3 + 9t, y = 3 -
  8t` reads as that tuple, value for value. v2 wrote `e = sympy.gcdex(a, b)`,
  `g = e[2]` because its read-once rule forbade the unpacked `x`, `y`; v2.1
  exempts unpacked names, and the tuple form is 9 tokens shorter. The
  homogeneous lane uses `g = sympy.gcd(a, b)` and declares the right side `0`
  as its `wording:` number. Rejected: f-strings copying the DSL surface (pilot
  C-12; STYLE.md §4.4); `sympy.diophantine` (its parameter is `t_0` and its
  empty result is `set()`, not the DSL label, so the program would need
  renaming and formatting code); v2's `e`, `g = e[2]` (+9 tokens).
- **F-5. Pythagorean triples print in the DSL's order (REVIEW-1 m-11).** The
  DSL writes `(a, b, c)` with `a < b < c` (smaller leg, larger leg, hypotenuse);
  the program prints `sorted([m ** 2 - n ** 2, 2 * m * n, m ** 2 + n ** 2])`,
  and `type: tuple` with `read: ($0, $1, $2) => ($0, $1, $2)` compares in order.
  `sorted` states the triple's definition (ascending), not a print format: the
  output is the value list, compared by value. The `read:` pattern keeps the
  thousands commas inside one slot (`(49, 1,200, 1,201)`), which a plain
  `tuple` read would split. Rejected: v1's set print and set `read:` (the order
  of the guess was never checked, m-11); the pilot's `(*sorted((a, b)), c)`
  (the same order, 5 more tokens).
- **F-6. Parameter recovery by the definition.** `next(...)` over
  `m in range(math.isqrt(c) + 1)`, `n in range(m)`, testing that Euclid's
  formula gives the stated data (set equality with a stated triple; one
  equation per named leg). Reason: STYLE.md §4.3 (definition, not method); the
  pilot's `math.isqrt((c + a_o) // 2)` follows the `c ± a_o` method the question
  names and needs the writer to pick the odd leg. The search is at most
  `isqrt(c)² / 2 ≈ 9,300` steps (largest `c` = 18,649).
- **F-7. 8.2 sibling labels are `solution exists` / `no solution`.** Reason:
  STYLE.md §3.1 makes `no solution` the one label of an empty solution set
  (REVIEW-1 M-5 counted v1's `no` as a fifth spelling), and `solution exists`
  is the positive label of the band-16 sibling for the same concept
  (`theorem-families.md`, 16.13 `∃ x : ZMod m, x ^ 2 = c`). The sibling
  question is `Decide whether ... has an integer solution.`, so the labels read
  as its answer. Rejected: `yes`/`no` (v1; a verdict pair whose `no` is a
  second spelling of "no solution"); `has a solution` (the pilot's; a third
  positive spelling next to `solution exists`).
- **F-8. A numeral is a literal at every use and is never bound (STYLE.md
  v2.1 §4.3, item h; this supersedes v2's F-8).** v2's F-8 bound a number the
  question names by a letter when the program read it twice (`m = 100`,
  `n = 47`, `c = 109`). v2.1 removes that binding in both tools: in Python it
  changed this file's records by −2 to +1 tokens (8.1 `boundary_residue` −2
  and −1, 8.7 `boundary_gap_generate` +1 at a 3-digit pair), and in Lean the
  binding costs 15 tokens. An expression of numerals used twice or more is
  still bound (`m = 2 + 1` in 8.7). A computed object read twice or more is
  bound under the lane's fixed name (`g`); one read once is inlined (L28); the
  components of one tuple-valued call are unpacked in one assignment (F-4).
  Rejected: binding every repeated number under an invented name (`a = 18` in
  8.6: a longer record and a name the question does not use).

## 10. Open questions for the maintainer

- **Q-1 (answered in v2).** 8.2 sibling labels: `solution exists` /
  `no solution` (§9 F-7), by STYLE.md §3.1 (REVIEW-1 M-5) and the band-16
  sibling's pair. The maintainer may still prefer another positive label; the band-16
  file and this one should then change together.
- **Q-2.** 8.6 families (B-12): state the parametrization in the question, or
  add a comparator type that reads a family as a solution set (an equal set in
  another form would then score right)? Today an equivalent family scores
  wrong in both channels.
- **Q-3.** 8.3 `consecutive_gcd` is `none`: its answer is `1` by a theorem, not
  by the instance. Is a proof channel (Lean, bands 9+) the right home for this
  lane's content, rather than a sibling here?
- **Q-4.** B-4a: unbraced exponents (`$3^26$`) are treated as not blocking
  because the plain text reads as one exponent. Confirm, or exclude the
  template-1 draws whose exponent has two digits. Resolved for the question
  by D-75 (2026-10-06): every exponent is braced.
- **Q-5.** 8.3: v2 checks the class claim over one period (§9 F-1), +23 tokens
  worst case, because L30 requires the modulus in the program. If the maintainer prefers
  the shorter representative program, L30 needs an exemption for a modulus that
  only states the class (a STYLE change; see the G1 report).

## 11. Not verified

- The beside questions and answers are my design; no sibling generator exists.
  Each beside record keeps its origin draw's numbers except 8.1 B-1, where the
  coefficient `k` (4 and 7) is chosen for the example. The linter checks that
  each beside program prints the beside answer; it cannot check that a future
  sibling generator will emit these bytes.
- Template exclusion is now a lane predicate (`exclude:`), and L66 checks that
  each predicate fires on some draws of seeds 1-400 and that no record matches
  it. The admission code that applies the predicates is not written
  (STYLE.md §6.4), so today nothing drops those draws.
- The per-template answer counts come from grouping spun questions by skeleton
  (digits replaced by `#`) over seeds 1-2,000; two templates that differ only
  in digits would merge. None do in this module (read from the source).
- The programs run in the linter's `./.venv/bin/python -I` with no prelude and a
  10 s timeout, not in the Spec 02 interpreter pool (no memory limit, network
  namespace or read-only filesystem).
- The phrase comes from the production bank by the seed rule; no spinner that
  places tool phrases in the shard builder exists yet.
- The v2 sweep of §5 runs every body in one Python process, not in the
  linter's fresh `-I` subprocess; the linter runs the documented records that
  way.
- The positive 8.2 and 8.7 beside exemplars change one number of the origin
  draw (named in each note); the sibling's instance distribution (how often it
  draws a solvable instance) is a requirement, not measured.
- `sympy.gcdex` parity was measured on the 107 `(a, b)` pairs the generator can
  draw, against `_extended_gcd` directly, not through the training path.
- No model was trained; nothing here says how learnable these programs or
  guesses are at 135M.
- **W2A (STYLE.md v2.1, 2026-09-26).** Numerals unbound in 25 places
  (§12.1 step 11), the `sympy.gcdex` tuple unpacked in one assignment in 8.6
  (step 12), and three template groups merged into one lane block each (step 1):
  8.4 `divisibility_threshold threshold_accept threshold_reject`, 8.6
  `no_solution integer_family`, 8.7 `validate_primitive reject_nonprimitive`.
  Each merged block carries the union of its lanes' `exclude:` predicates; a
  predicate that names one lane's template fires only on that template. The §5
  worst-case table was re-measured with G1's sweep (copied to
  `/tmp/claude-1000/wave2/W2A/`, not committed): every admitted draw of seeds
  1-400 matched its lane template, ran, and equalled the guess (0 failures).
  The two 8.1 `boundary_residue` exemplars are not in the sweep (their `k` is
  chosen per exemplar): 63 → 59 and 75 → 73 tokens. Lint: `lint_records.py
  --jobs 2 band-08-number-theory/strategy.md` prints SUMMARY PASS, violations 0,
  exit 0.
