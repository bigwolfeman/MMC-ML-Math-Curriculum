# Trace family: number_theory.theorem_families, Diophantine equations

Status: migrated to [STYLE.md](../STYLE.md) v2.1 (2026-09-26, W2C); every record below passes `lint_records.py` (the four band 16-23 files linted together, §11).

Lean op lanes (Spec 03 T-608, W-L2, 2026-10-05): every Lean lane block below states `op:` lines (`tool_records/ops/lean_numtheory.py`), the `beside` lanes too (their records are design exemplars; the lint checks each one against its op lane). Each op reads its numbers from the question (`nN`, the template's `#k = sN` slots, one op line per bind line) and writes the template's statement and proof; for every admitted draw of seeds 1-400 the body, the theorems checked beside `t` and the answer marks are the template lane's, except the Pell first solution of 16.14 and 23.9 (lean-recipes.md F-2: the search names `k`, not the solution's `y`, and is left out when y0 = 1) and the `beside` 16.15 `zero_construct` (F-9, as 16.25: the `intro` names the membership's meaning, `intro (h1 : x ^ 2 + 0 ^ 2 = N)`, and no `have` restates `h1`). A verdict op decides the outcome from the question's numbers and refuses a guess that names another; a value op refuses a guess the numbers do not give. A proof quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Pilot author: Design-09-nt-theorems (2026-09-25). Standardized by: Std-16b (v1, 2026-09-26); migrated to v2 by G5, to v2.1 by W2C (2026-09-26). Draws measured at `3aecfb7`, SmolLM2-135M tokenizer.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file. Every record,
program and proof in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py --jobs 2 <the four band
16-23 files>` (L77 checks the module split only when the run holds all four);
a file is done only when that run prints `SUMMARY PASS`.

This file is one of four that split the module
`number_theory/theorem_families.py`; the substage map is in
[theorem-families.md](theorem-families.md). These stages answer "which integers
solve this equation". Most statements quantify over all of ℕ or ℤ, so the
canonical proof is a real proof (a bound, a factorization, a descent, a residue
obstruction), not one decision procedure.

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 16.14 | Pell type | `pell_type_16_14` | lanes `first_solution`, `next_solution`, `square_d_reject`, `negative_d_reject`; one question bank per lane |
| 23.9 | same as 16.14 | `pell_recurrence_solutions_23_9` | a 5-line subclass of 16.14; byte-identical draws |
| 16.15 | sum of two squares | `sum_two_squares_16_15` | lanes `construct`, `zero_construct`, `obstruct`, `prime_3_mod4_obstruct` |
| 23.10 | two-square obstructions | `sum_two_squares_obstructions_23_10` | subclasses 16.15 and replaces every lane: the answer is a blocking prime or a forbidden residue |
| 16.16 | exponential Diophantine | `exponential_diophantine_16_16` | lanes `bounded_unique`, `parity_reject`, `mod3_reject`, `mod4_reject`; one shared question bank of 8 templates |
| 23.11 | same as 16.16 | `exponential_diophantine_assembly_23_11` | a 5-line subclass of 16.16; byte-identical draws |
| 23.8 | Vieta jumping II | `vieta_jumping_ii_23_8` | four lanes that share one question bank and differ only in the trace body; the answer is always the smaller root |

23.12's `pell_then_modular` lane reuses T-PF from this file; its record is in
[recognition-descent-assembly.md](recognition-descent-assembly.md).

Coverage (every lane of these substages over seeds 1-400):

```coverage
module: number_theory/theorem_families.py
stages: 16.14 16.15 16.16 23.8 23.9 23.10 23.11
stage | lane | tool | status | note
16.14 | first_solution | lean | record |
16.14 | next_solution | lean | record | the least solution beyond the given one, proved by one descent step (§5.2)
16.14 | square_d_reject | lean | beside | constant verdict Pell recurrence invalid in 97/97 draws; the sibling asks for the fundamental solution, and the empty set pins the no-solution outcome (§8 B-E4)
16.14 | negative_d_reject | lean | beside | constant verdict positive-D branch invalid in 94/94 draws; sibling as square_d_reject (§8 B-E4)
16.15 | construct | lean | beside | 25 and 65 have two representations and no template fixes order or sign, so one question has several targets (§8 B-E1)
16.15 | zero_construct | lean | beside | half drop, maintainer ruling 2026-09-27 (REVIEW-2 M-14): 85/126 draws came from the three templates that do not say which term is zero, and n was one of five squares; the corrected sibling is 16.25 in zero-term-square.md (§8 B-E2)
16.15 | obstruct | lean | beside | constant verdict no representation in 73/73 draws; the all-pairs sibling of B-E1 pins both outcomes as sets (§8 B-E7)
16.15 | prime_3_mod4_obstruct | lean | beside | constant verdict no representation in 64/64 draws; sibling as obstruct (§8 B-E7)
16.16 | bounded_unique | lean | record | template group of 8 question templates shared with parity_reject and mod3_reject; one lane block (§5.4)
16.16 | parity_reject | lean | record | the old find-all question states the equation, and the empty set is its answer (§5.4); the bases name the verdict, a sibling defect that does not block (§8 B-E7)
16.16 | mod3_reject | lean | record | as parity_reject (§8 B-E7)
16.16 | mod4_reject | lean | beside | its lower bounds x>=1,y>=2 make its templates its own group, which answers no solution on 50/50 draws; the sibling draws N with and without solutions (§8 B-E7)
23.8 | positive_gate | lean | record | each 23.8 lane has its own 2 question templates since 2026-11-06 (one question, one trace); one statement template set and one lane block (§5.5)
23.8 | second_root_descent | lean | record |
23.8 | integrality_gate | lean | record |
23.8 | minimality_contradiction | lean | record |
23.9 | first_solution | lean | record |
23.9 | next_solution | lean | record | as 16.14
23.9 | square_d_reject | lean | beside | as 16.14 (§8 B-E4)
23.9 | negative_d_reject | lean | beside | as 16.14 (§8 B-E4)
23.10 | obstruct | lean | record |
23.10 | factor_3mod4_obstruct | lean | record |
23.10 | prime_3_mod4_obstruct | lean | none | fold into factor_3mod4_obstruct (§8 B-E5): the answer is the prime the question states (prime p=43 gives 43) in 100/100 draws
23.10 | residue_sum_obstruct | lean | none | fold into obstruct (§8 B-E5): the answer is the residue the question states (x^2+y^2==6 mod 8 gives 6) in 94/94 draws, and ¬ ∃ x y : ZMod 8, x ^ 2 + y ^ 2 = r proves for r = 6 and for r = 7, so no in-lane statement pins it
23.11 | bounded_unique | lean | record | as 16.16
23.11 | parity_reject | lean | record | as 16.16 (§8 B-E7)
23.11 | mod3_reject | lean | record | as 16.16 (§8 B-E7)
23.11 | mod4_reject | lean | beside | as 16.16 mod4_reject (§8 B-E7)
23.10 | obstruct | python | none | W-B3 pass 3 (2026-10-08): the answer is n mod m, and on the 56 of 109 draws with m = 4 it is 3 on every draw (the lane draws only obstructed n, and 3 is the one residue mod 4 that no sum of two squares hits), so the modulus fixes the answer; dropping the mod 4 draws drops more than half the lane (the half floor of STYLE §6.4). A Python `n % m` states no obstruction, so it adds a guessable copy and no math; filed for the repair queue (both tools)
23.10 | factor_3mod4_obstruct | python | record | dual lane (W-B3 pass 3): `blocking_prime`, the one prime ≡ 3 (mod 4) at an odd exponent, from `sympy.factorint` or from `sympy.primefactors` and `sympy.multiplicity`; 97 draws, 48 instances, 5 answers, modal 19 at 24.7%
23.10 | prime_3_mod4_obstruct | python | none | W-B3 pass 3 re-check: still a copy, the answer is the prime the question states in 100 of 100 draws (6 answers); no tool gets a record (§8 B-E5)
23.10 | residue_sum_obstruct | python | none | W-B3 pass 3 re-check: still a copy, the answer is the residue the question states in 94 of 94 draws (3 answers, modal 3 at 66%); no tool gets a record (§8 B-E5)
```

Template groups (STYLE §5.3, §6.1). Question templates with numbers and
single letters masked (`lanes.template_key`) are shared across lanes only in
16.16/23.11 (8 templates: `bounded_unique`, `parity_reject`, `mod3_reject`)
and in 23.8 (5 templates, all four lanes). Each group has one lane block
(L53), and every lane of both groups is a Lean record, so no group mixes a
tool lane with a `none` or `beside` lane (measured on seeds 1-400,
2026-09-26). `mod4_reject` writes `x>=1,y>=2` where the others write
`x,y>=1`, so its templates are its own group; v2 counted it in the shared
one. A beside lane whose sibling asks it in a record lane's wording sits in
that lane's block (`square_d_reject` with `first_solution`, §5.1; the three
all-pairs lanes of 16.15, §5.3).

Status changes from v2: `mod4_reject` (16.16, 23.11) goes from `record` to
`beside`: its template group answers one value on every admitted draw, a copy
(L53, STYLE.md §6.2).

## 2. Tool

`lean` for every lane (bands 9-30, STYLE.md §6.1). Two lanes have no
variant: they copy the answer from the question and fold into a record lane of
the same substage (§8 B-E5). Eleven lanes are beside: `construct` (several
targets), and ten constant-answer lanes whose verdict-mixing sibling pins
every outcome (STYLE §6.3), `mod4_reject` of 16.16 and 23.11 among them. None
of them gets Python.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds 1 2 3 --payload` at `451bb92`. 23.9 and 23.11 print the same bytes as 16.14 and 16.16 after the header line, so they are not repeated.

16.14:

```text
stage 16.14  generator pell_type_16_14  class olympiad_data.generators.number_theory.theorem_families.PellTypeGenerator
===== seed 1  tokens 177  answer '(7, 4)'
From the minimal Pell solution (2, 1) for D=3, construct the next positive solution of x^2-3y^2=1.
<|S|>
<|0|> given: minimal Pell solution (2, 1) for D=3
<|1|> goal: next positive solution
<|2|> use: pell_unit: (2+1√3)² = (2²+3·1²) + 2·2·1√3
<|3|> eval: x'=2²+3·1²=7; y'=2·2·1=4
<|4|> construct: next=(7, 4)
<|5|> check: 7²-3·4²=1 ✓
<|6|> answer: (7, 4)
<|/S|>
<|A|>
(7, 4)
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: '(7, 4)'
===== seed 2  tokens 149  answer '(2, 1)'
Find the fundamental (smallest positive) solution of x^2-3y^2=1.
<|S|>
<|0|> given: x^2-3y^2=1, x,y>0
<|1|> goal: first Pell solution
<|2|> route: pell
<|3|> gate: D=3 nonsquare
<|4|> bound: minimality_ledger: ∀y'<1: 1+3y'²∉squares
<|5|> construct: candidate=(2, 1)
<|6|> check: 2²-3·1²=1, y minimal ✓
<|7|> answer: (2, 1)
<|/S|>
<|A|>
(2, 1)
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: '(2, 1)'
===== seed 3  tokens 192  answer '(161, 72)'
From the minimal Pell solution (9, 4) for D=5, construct the next positive solution of x^2-5y^2=1.
<|S|>
<|0|> given: minimal Pell solution (9, 4) for D=5
<|1|> goal: next positive solution
<|2|> use: pell_unit: (9+4√5)² = (9²+5·4²) + 2·9·4√5
<|3|> eval: x'=9²+5·4²=161; y'=2·9·4=72
<|4|> construct: next=(161, 72)
<|5|> check: 161²-5·72²=1 ✓
<|6|> answer: (161, 72)
<|/S|>
<|A|>
(161, 72)
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: '(161, 72)'
```

16.15:

```text
stage 16.15  generator sum_two_squares_16_15  class olympiad_data.generators.number_theory.theorem_families.SumTwoSquaresGenerator
===== seed 1  tokens 130  answer '(2, 3)'
Construct x,y with x^2+y^2=13.
<|S|>
<|0|> given: n=13
<|1|> goal: x²+y²=13
<|2|> route: two_squares
<|3|> rw: x ≤ √13 → x ≤ 3
<|4|> eval: 13−2²=9=3² ✓
<|5|> construct: x=2, y=3
<|6|> check: 2²+3²=13 ✓
<|7|> answer: (2, 3)
<|/S|>
<|A|>
(2, 3)
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: '(2, 3)'
===== seed 2  tokens 141  answer 'no representation'
Reject x^2+y^2=3 for prime p=3.
<|S|>
<|0|> given: prime p=3 and x^2+y^2=p
<|1|> goal: witness ∨ none
<|2|> route: two_squares
<|3|> choose_modulus: 4 with square_residues={0, 1}
<|4|> case: p mod 4=3
<|5|> reject: x²+y² ∈ {0,1,2} mod 4, ≠3
<|6|> check: 3 ≡ 3 (mod 4) → no representation
<|7|> answer: no representation
<|/S|>
<|A|>
no representation
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: 'no representation'
===== seed 3  tokens 140  answer '(1, 10)'
Find an integer square-sum witness for 101.
<|S|>
<|0|> given: n=101
<|1|> goal: x²+y²=101
<|2|> route: two_squares
<|3|> rw: x ≤ √101 → x ≤ 10
<|4|> eval: 101−1²=100=10² ✓
<|5|> construct: x=1, y=10
<|6|> check: 1²+10²=101 ✓
<|7|> answer: (1, 10)
<|/S|>
<|A|>
(1, 10)
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: '(1, 10)'
```

16.16:

```text
stage 16.16  generator exponential_diophantine_16_16  class olympiad_data.generators.number_theory.theorem_families.ExponentialDiophantineGenerator
===== seed 1  tokens 149  answer '(2, 1)'
Resolve 2^x+3^y=7 with x,y>=0 by the first legal finite obstruction.
<|S|>
<|0|> given: 2^x+3^y=7 with x,y>=0
<|1|> goal: all (x,y)
<|2|> route: exponent_bound
<|3|> bound: 0<=x<=2, 0<=y<=1
<|4|> case: solution_candidates=[(2, 1)]
<|5|> check: candidates [(2, 1)] verified against 2^x+3^y=7 ✓
<|6|> answer: (2, 1)
<|/S|>
<|A|>
(2, 1)
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: '(2, 1)'
===== seed 2  tokens 131  answer 'no solution'
Use parity or finite exponent bounds to resolve 4^x+2^y=3 with x>=1,y>=2.
<|S|>
<|0|> given: 4^x+2^y=3 with x>=1,y>=2
<|1|> goal: solutions ∨ none
<|2|> route: modular_obstruct
<|3|> choose_modulus: 4
<|4|> case: left_side==0 mod 4
<|5|> reject: right_side mod 4=3≠0
<|6|> check: 4 ∤ 3 ✗
<|7|> answer: no solution
<|/S|>
<|A|>
no solution
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: 'no solution'
===== seed 3  tokens 155  answer '(6, 1)'
Determine the integer solutions, or reject them, after auditing 2^x+3^y=67 with x,y>=0.
<|S|>
<|0|> given: 2^x+3^y=67 with x,y>=0
<|1|> goal: all (x,y)
<|2|> route: exponent_bound
<|3|> bound: 0<=x<=6, 0<=y<=3
<|4|> case: solution_candidates=[(6, 1)]
<|5|> check: candidates [(6, 1)] verified against 2^x+3^y=67 ✓
<|6|> answer: (6, 1)
<|/S|>
<|A|>
(6, 1)
<|/A|>
--- cert_payload: None
--- numeric_answer: None  symbolic_answer: '(6, 1)'
```

23.8:

```text
stage 23.8  generator vieta_jumping_ii_23_8  class olympiad_data.generators.number_theory.theorem_families.VietaJumpingIiGenerator
===== seed 1  tokens 126  answer '10'
Use Vieta relations (sum=21, product=110, root=11) to certify the positive gate descent leaf.
<|S|>
<|0|> given: positive roots: sum=21, product=110
<|1|> goal: smaller Vieta root
<|2|> route: vieta
<|3|> jump: t'=21-11=10
<|4|> gate: t'=10>0 ✓
<|5|> check: 10·11=110 ✓
<|6|> answer: 10
<|/S|>
<|A|>
10
<|/A|>
--- cert_payload: None
--- numeric_answer: 10.0  symbolic_answer: '10'
===== seed 2  tokens 99  answer '1'
Reject minimality once the smaller root is legal, for sum=3, root=2.
<|S|>
<|0|> given: t^2-3t+2=0 has root 2
<|1|> goal: smaller Vieta root
<|2|> route: vieta
<|3|> jump: t'=3-2=1
<|4|> check: 1·2=2, 1<2 ✓
<|5|> answer: 1
<|/S|>
<|A|>
1
<|/A|>
--- cert_payload: None
--- numeric_answer: 1.0  symbolic_answer: '1'
===== seed 3  tokens 127  answer '10'
Find the descent root paired with 109 given root sum 119 in the monic quadratic.
<|S|>
<|0|> given: positive roots: sum=119, product=1,090
<|1|> goal: smaller Vieta root
<|2|> route: vieta
<|3|> jump: t'=119-109=10
<|4|> gate: t'=10>0 ✓
<|5|> check: 10·109=1,090 ✓
<|6|> answer: 10
<|/S|>
<|A|>
10
<|/A|>
--- cert_payload: None
--- numeric_answer: 10.0  symbolic_answer: '10'
```

23.10:

```text
stage 23.10  generator sum_two_squares_obstructions_23_10  class olympiad_data.generators.number_theory.theorem_families.SumTwoSquaresObstructionsGenerator
===== seed 1  tokens 147  answer '43'
Report the blocking 3-mod-4 prime factor that obstructs the two-square representation (prime p=43).
<|S|>
<|0|> given: prime p=43 and x^2+y^2=p
<|1|> goal: obstruction witness
<|2|> route: two_squares_obstruct
<|3|> gate: p=43 ≡ 3 (mod 4), exponent=1 odd
<|4|> reject: fermat_prime=43 exponent=1 in n=43
<|5|> check: 43 ≡ 3 (mod 4), odd power → x²+y²≠n
<|6|> answer: 43
<|/S|>
<|A|>
43
<|/A|>
--- cert_payload: None
--- numeric_answer: 43.0  symbolic_answer: '43'
===== seed 2  tokens 159  answer '3'
Audit the sum-of-two-squares obstruction and give the forbidden residue mod 4 for n=15.
<|S|>
<|0|> given: x^2+y^2=n with n=15
<|1|> goal: obstruction witness
<|2|> route: two_squares_obstruct
<|3|> choose_modulus: 4 with square_sum_residues={0, 1, 2}
<|4|> case: n mod 4=3
<|5|> reject: forbidden_residue=3 mod 4 absent from square_sum_residues={0, 1, 2}
<|6|> check: 3 ∉ square_sum_residues mod 4
<|7|> answer: 3
<|/S|>
<|A|>
3
<|/A|>
--- cert_payload: None
--- numeric_answer: 3.0  symbolic_answer: '3'
===== seed 3  tokens 158  answer '43'
Audit the sum-of-two-squares obstruction and name the blocking Fermat prime (≡3 mod 4, odd power) for prime p=43.
<|S|>
<|0|> given: prime p=43 and x^2+y^2=p
<|1|> goal: obstruction witness
<|2|> route: two_squares_obstruct
<|3|> gate: p=43 ≡ 3 (mod 4), exponent=1 odd
<|4|> reject: fermat_prime=43 exponent=1 in n=43
<|5|> check: 43 ≡ 3 (mod 4), odd power → x²+y²≠n
<|6|> answer: 43
<|/S|>
<|A|>
43
<|/A|>
--- cert_payload: None
--- numeric_answer: 43.0  symbolic_answer: '43'
```

## 4. Instance and IR

| lane | facts | relations | answer_type | comparator type |
|---|---|---|---|---|
| Pell `first_solution` | `D` | `(x₁, y₁) :=` least positive solution | tuple | `tuple` |
| Pell `next_solution` | `D`, `x₁`, `y₁` | `(x₂, y₂) :=` least solution with `x > x₁`, `y > y₁`; it equals `(x₁² + D·y₁², 2·x₁·y₁)` | tuple | `tuple`, `read: ($0, $1) => ($0, $1)` (the answer carries thousands commas: `(842,401, 233,640)`) |
| two squares `construct` (beside) | `n` | `S := {(x, y) : 0 ≤ x ≤ y, x² + y² = n}` | set | `set` |
| two squares `zero_construct` | `n = x²` | `x := √n` | tuple | `set`, `read: ($0, 0) => {$0}` |
| 23.10 `obstruct` | `n`, `m ∈ {4, 8}` | `r := n mod m` | int | `int` |
| 23.10 `factor_3mod4_obstruct` | `n = p^e·c` | `p` | int | `set`, `read: $0 => {$0}` |
| `2^x + 3^y = N` | `N` | `S := {(x, y)}`; bounds `X := ⌊log₂ N⌋ + 1`, `Y := ⌊log₃ N⌋ + 1` | set | `set` (`read: $0 => {$0}` when the answer is one pair) |
| `b₁^x + b₂^y = N`, lower bounds `l₁`, `l₂` | `b₁`, `b₂`, `N`, `l₁`, `l₂` | `S = ∅` (every draw) | label | `set`, `read: no solution => set()` |
| Vieta | `s`, and `ℓ`, `P` or the equation when stated | `r := s − ℓ`, the smaller root | int | `int` |

Migration note. Pell (`theorem_families.py:850-941`): expose `d`, `x`, `y`,
`next_x`, `next_y`. Two squares (`:974-1069`): expose `n`, `x`, `y`. 23.10
(`:1732-1813`): expose `p`, `exponent`, `cofactor`, `n`, `modulus`, `r`. 16.16
(`:1102-1168`): expose `target`, `bases`, `lower_bounds`, `solutions`,
`max_x`, `max_y`. 23.8 (`:1647-1701`): expose `total`, `product`, `small`,
`large` and which of them the question states.

## 5. Tool records

Every record below is rendered by `scripts/trace_design/make_record.py` from the
live draw and checked by `scripts/trace_design/lint_records.py`: the question is
the sampler's (or, for `source: beside`, the corrected question of §8 on the
same draw), the phrase and its position come from the seed (STYLE.md §2.1), the
body is kernel-checked on the 3070, the lane's uniqueness theorem `u` (STYLE
§5.4) is built from the record and kernel-checked with it, and the hole is read
and compared with the guess. The record of each lane with the most tokens over
its admitted draws in seeds 1-400 is included (STYLE §9, m-2). The few controls
are regression tests (STYLE §5.4): each one changes only the hole, and its
refutation goes through `u`.

Two uniqueness proofs cover every lane. A set statement `S = ?1` is pinned by
form 1 (`exact h.symm.trans t`), a conjunction by its pinning conjunct
(`h.1.symm.trans t.1`), and an `IsLeast` statement by form 2
(`exact h.unique t`).

### 5.1 T-PF: the fundamental Pell solution (16.14, 23.9 `first_solution`)

`IsLeast` is taken in the product order of `ℕ × ℕ`: `(a, b) ≤ (c, d)` means
`a ≤ c ∧ b ≤ d`. Pell solutions grow in both coordinates together, so the
fundamental solution is least in this order, and `IsLeast` pins it (STYLE §5.4,
form 2). The proof checks by kernel that no `0 < y < y₁` makes `D·y² + 1` a
square (`¬ IsSquare`, the DSL trace's `minimality_ledger`), and then `x ≥ x₁`
follows from the equation. The largest record is `D = 13`, `(649, 180)` (seed
141, 254 tokens); the kernel check runs over `y < 180`. The pair is two
holes, `(?1, ?2)` with `hole-type: ℕ ; ℕ` (v2.2), so the proof's bound
`y < y₁` is the hole `?2` and one proof text serves every `D`; `u` is
`exact Prod.mk.inj (h.unique t)`. The control of seed 2
is the next real solution `(7, 4)`, which is in the set but not least.
Since T-608 (W-L2, 2026-10-05) the op lane writes this proof with the search
variable `k`, apart from the solution's `y`, and leaves the search out when
`y₁ = 1`, where `0 < y` already gives `1 ≤ y` (lean-recipes.md F-2); the
records and the control below show that form. The next-solution proof (§5.2)
names its search `k` too; it keeps the search at `y₁ = 1`, because the descent
step applies it to the smaller solution `x₁·y − y₁·x`.

**v2.1: `¬ IsSquare` in place of `Nat.sqrt`.** v2 checked
`Nat.sqrt (D * y ^ 2 + 1) ^ 2 ≠ D * y ^ 2 + 1` and closed the contradiction by
`rw [← h2, Nat.sqrt_eq']`. Mathlib's decidable `IsSquare` on ℕ states the
same fact in fewer tokens, and the solution itself is the witness:
`⟨x, h2.symm.trans (sq x)⟩`. The body is 11 tokens shorter (215 → 204 at
`D = 13`; record 265 → 254), and it is the form T-PN reuses, where the saving
is larger (§5.2). The kernel cost is unchanged (the decidable instance goes
through `Nat.sqrt`).

**The square-`D` sibling is in this block (v2.1).** §8 B-E4 asks square `D`
in `first_solution`'s wording, so in the sibling the two lanes are one
template group. Its answer `no solution` is a label, not a value of the
answer's type (a pair), so it is a verdict outcome of the block (STYLE.md
§5.3, §5.6), stated as the empty solution set. v2 wrote it as a value lane
with the hole `∅`. At a value record the linter proves the set is not empty
(`h.subset t.1`); at a label record it proves that no pair is least
(`t.subset h1.1`). Negative `D` is stated over ℤ (§5.7), where the value
template does not elaborate, so it keeps its own block. The empty-set proof
bounds `x` below by `√D · y` (`{= isqrt(#1)} * y < x`, a computed slot over the
square `D`); v2.2's first draft wrote `10`, the root of the one exemplar's
`D = 100`, which fails at every other square `D`. Two exemplars per stage
(`D = 100`, `D = 4`) check the one proof text at two roots.

```lane
stage: 16.14
lane: first_solution square_d_reject
tool: lean
kind: value verdict
type: tuple
read: ($0, $1) => ($0, $1)
hole-type: ℕ ; ℕ
type: no solution => label
op: pell_first(n2)
```

```record
stage: 16.14
lane: first_solution
seed: 141
source: sampler
tool: lean
kind: value
tokens: 246
---
Find the fundamental (smallest positive) solution of x^2-13y^2=1.
<|tool|>lean
import Mathlib
theorem t : IsLeast {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = 13 * y ^ 2 + 1} (649, 180) := by
  refine ⟨by norm_num, ?_⟩
  rintro ⟨x, y⟩ ⟨h1, h2⟩
  have h3 : ∀ k < 180, 0 < k → ¬ IsSquare (13 * k ^ 2 + 1) := by decide +kernel
  have h4 : 180 ≤ y := not_lt.1 fun h5 => h3 y h5 h1 ⟨x, h2.symm.trans (sq x)⟩
  exact ⟨by nlinarith, h4⟩
<|/tool|>
<|A|>(649, 180)<|/A|><|endoftext|>
```

```record
stage: 16.14
lane: first_solution
seed: 2
source: sampler
tool: lean
kind: value
tokens: 148
---
Find the fundamental (smallest positive) solution of x^2-3y^2=1.
<|tool|>lean
import Mathlib
theorem t : IsLeast {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = 3 * y ^ 2 + 1} (2, 1) := by
  refine ⟨by norm_num, ?_⟩
  rintro ⟨x, y⟩ ⟨h1, h2⟩
  exact ⟨by nlinarith, h1⟩
<|/tool|>
<|A|>(2, 1)<|/A|><|endoftext|>
```

```control
of: 16.14/2/sampler
wrong: 7 ; 4
---
import Mathlib
theorem t : IsLeast {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = 3 * y ^ 2 + 1} (7, 4) := by
  refine ⟨by norm_num, ?_⟩
  rintro ⟨x, y⟩ ⟨h1, h2⟩
  exact ⟨by nlinarith, h1⟩
```

```lane
stage: 23.9
lane: first_solution square_d_reject
tool: lean
kind: value verdict
type: tuple
read: ($0, $1) => ($0, $1)
hole-type: ℕ ; ℕ
type: no solution => label
op: pell_first(n2)
```

```record
stage: 23.9
lane: first_solution
seed: 141
source: sampler
tool: lean
kind: value
tokens: 246
---
Find the fundamental (smallest positive) solution of x^2-13y^2=1.
<|tool|>lean
import Mathlib
theorem t : IsLeast {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = 13 * y ^ 2 + 1} (649, 180) := by
  refine ⟨by norm_num, ?_⟩
  rintro ⟨x, y⟩ ⟨h1, h2⟩
  have h3 : ∀ k < 180, 0 < k → ¬ IsSquare (13 * k ^ 2 + 1) := by decide +kernel
  have h4 : 180 ≤ y := not_lt.1 fun h5 => h3 y h5 h1 ⟨x, h2.symm.trans (sq x)⟩
  exact ⟨by nlinarith, h4⟩
<|/tool|>
<|A|>(649, 180)<|/A|><|endoftext|>
```

### 5.2 T-PN: the next Pell solution (16.14, 23.9 `next_solution`)

"The next positive solution" after the given one `(x₁, y₁)` is the least
solution beyond it, again in the product order:

```text
IsLeast {(x, y) : ℕ × ℕ | x₁ < x ∧ y₁ < y ∧ x ^ 2 = D * y ^ 2 + 1} (x₂, y₂)
```

v1 stated only the composition `x₁² + D·y₁² = x₂ ∧ 2·x₁·y₁ = y₂ ∧ x₂² = D·y₂² + 1`
(STYLE A.2 S-12), which pins the pair but does not say that no solution lies
between. The kernel cannot check every `y` in `(y₁, y₂)` for `D = 13` (233,640
values; the pilot measured a timeout after 164 s), so the proof is one descent
step, the same text for every `D`. From a solution `(x, y)` with
`y₁ < y < y₂`, the pair `(x₁·x − D·y₁·y, x₁·y − y₁·x)` is a solution with
`0 < x₁·y − y₁·x < y₁`. The upper bound comes from
`(x₁·y − y₁)² < (y₁·x)²`, which reduces to `y² < 2·x₁·y₁·y`, so `nlinarith`
closes `x₁·y < y₁·x + y₁` from `y < y₂`. A solution with `0 < y' < y₁`
contradicts T-PF's kernel check, `¬ IsSquare (D·y'² + 1)`, and the descended
`x'` is its witness (`zify`, then `linear_combination` of the equation).
Every constant in the proof is in the question or the DSL trace (`2·x₁·y₁` is
the trace's `y'` formula). All 8 values of `D` in seeds 1-400 kernel-check.
The largest record is `D = 13` (seed 177, 428 tokens). The control of seed 1
is the solution after the answer, `(26, 15)`.

**Length (W2C, 2026-09-26).** v1's composition statement was 168 tokens and
did not state "next". v2's faithful form was 482 tokens at `D = 13`. v2.1 is
428 (body 408 → 354), with the statement unchanged. The v2.1 body makes three
changes, and the whole body kernel-checks on the 3070 at `D = 13` (all 8
values of `D` through the records and the §11 probe):

1. The kernel check is `¬ IsSquare (D * y ^ 2 + 1)` (as T-PF), and the
   descended pair is its witness, `⟨x₁ * x - D * y₁ * y, by zify [h7.le,
   h8.le] at h3 ⊢; linear_combination -h3⟩`. v2 wrote `Nat.sqrt … ^ 2 ≠ …`
   and then restated the whole identity in `rw [show … by …, Nat.sqrt_eq']`.
2. The upper bound is `x₁ * y < y₁ * x + y₁` over ℕ by `nlinarith`; v2 cast
   it to ℤ, `(x₁ * y - y₁ : ℤ) < y₁ * x`.
3. One `exact h4 _ (by omega) (by omega) ⟨…⟩` replaces `apply h4 …` and the
   `rw` line.

What does not shorten it, each run on the 3070 at `D = 13` from the v2.1
body:

| change | Lean |
|---|---|
| drop `h8 : D * y₁ * y < x₁ * x` | `ring failed, ring expressions not equal`: without `h8.le`, `zify` leaves the truncated `x₁ * x - D * y₁ * y` |
| drop `h7 : y₁ * x < x₁ * y` | `omega could not prove the goal` for `0 < x₁ * y - y₁ * x` |
| drop `h9` (the upper bound) | `omega could not prove the goal` for `x₁ * y - y₁ * x < y₁` |

No shorter faithful statement was found. Dropping `x₁ < x` drops a given
(L31), and the composition `x₂ = x₁² + D·y₁²` is v1's form, which does not
state that no solution lies between. Mathlib's
`Pell.IsFundamental.eq_pow_of_nonneg` (every nonnegative solution is a power
of the fundamental one) was not tried to a check: it is stated over
`Pell.Solution₁ d` in ℤ, so a record would add the coercions from the ℕ
statement and a proof that `d` is not a square, and there is no evidence that
it is shorter.

```lane
stage: 16.14
lane: next_solution
tool: lean
kind: value
type: tuple
read: ($0, $1) => ($0, $1)
hole-type: ℕ ; ℕ
op: search('for D', q) => pell_next(n1, n2, n3)
op: search('Given the fundamental', q) => pell_next(n1, n2, n4)
op: pell_next(n5, n6, n2)
```

```record
stage: 16.14
lane: next_solution
seed: 177
source: sampler
tool: lean
kind: value
tokens: 422
---
From the minimal Pell solution (649, 180) for D=13, construct the next positive solution of x^2-13y^2=1.
<|tool|>lean
import Mathlib
theorem t : IsLeast {(x, y) : ℕ × ℕ | 649 < x ∧ 180 < y ∧ x ^ 2 = 13 * y ^ 2 + 1} (842401, 233640) := by
  refine ⟨by norm_num, ?_⟩
  rintro ⟨x, y⟩ ⟨h1, h2, h3⟩
  have h4 : ∀ k < 180, 0 < k → ¬ IsSquare (13 * k ^ 2 + 1) := by decide +kernel
  have h5 : 233640 ≤ y := by
    by_contra h6
    have h7 : 180 * x < 649 * y := by nlinarith
    have h8 : 13 * 180 * y < 649 * x := by nlinarith
    have h9 : 649 * y < 180 * x + 180 := by nlinarith
    exact h4 (649 * y - 180 * x) (by omega) (by omega) ⟨649 * x - 13 * 180 * y, by zify [h7.le, h8.le] at h3 ⊢; linear_combination -h3⟩
  exact ⟨by nlinarith, h5⟩
<|/tool|>
<|A|>(842,401, 233,640)<|/A|><|endoftext|>
```

```record
stage: 16.14
lane: next_solution
seed: 1
source: sampler
tool: lean
kind: value
tokens: 357
---
From the minimal Pell solution (2, 1) for D=3, construct the next positive solution of x^2-3y^2=1.
<|tool|>lean
import Mathlib
theorem t : IsLeast {(x, y) : ℕ × ℕ | 2 < x ∧ 1 < y ∧ x ^ 2 = 3 * y ^ 2 + 1} (7, 4) := by
  refine ⟨by norm_num, ?_⟩
  rintro ⟨x, y⟩ ⟨h1, h2, h3⟩
  have h4 : ∀ k < 1, 0 < k → ¬ IsSquare (3 * k ^ 2 + 1) := by decide +kernel
  have h5 : 4 ≤ y := by
    by_contra h6
    have h7 : 1 * x < 2 * y := by nlinarith
    have h8 : 3 * 1 * y < 2 * x := by nlinarith
    have h9 : 2 * y < 1 * x + 1 := by nlinarith
    exact h4 (2 * y - 1 * x) (by omega) (by omega) ⟨2 * x - 3 * 1 * y, by zify [h7.le, h8.le] at h3 ⊢; linear_combination -h3⟩
  exact ⟨by nlinarith, h5⟩
<|/tool|>
<|A|>(7, 4)<|/A|><|endoftext|>
```

```control
of: 16.14/1/sampler
wrong: 26 ; 15
---
import Mathlib
theorem t : IsLeast {(x, y) : ℕ × ℕ | 2 < x ∧ 1 < y ∧ x ^ 2 = 3 * y ^ 2 + 1} (26, 15) := by
  refine ⟨by norm_num, ?_⟩
  rintro ⟨x, y⟩ ⟨h1, h2, h3⟩
  have h4 : ∀ k < 1, 0 < k → ¬ IsSquare (3 * k ^ 2 + 1) := by decide +kernel
  have h5 : 4 ≤ y := by
    by_contra h6
    have h7 : 1 * x < 2 * y := by nlinarith
    have h8 : 3 * 1 * y < 2 * x := by nlinarith
    have h9 : 2 * y < 1 * x + 1 := by nlinarith
    exact h4 (2 * y - 1 * x) (by omega) (by omega) ⟨2 * x - 3 * 1 * y, by zify [h7.le, h8.le] at h3 ⊢; linear_combination -h3⟩
  exact ⟨by nlinarith, h5⟩
```

```lane
stage: 23.9
lane: next_solution
tool: lean
kind: value
type: tuple
read: ($0, $1) => ($0, $1)
hole-type: ℕ ; ℕ
op: search('for D', q) => pell_next(n1, n2, n3)
op: search('Given the fundamental', q) => pell_next(n1, n2, n4)
op: pell_next(n5, n6, n2)
```

```record
stage: 23.9
lane: next_solution
seed: 177
source: sampler
tool: lean
kind: value
tokens: 422
---
From the minimal Pell solution (649, 180) for D=13, construct the next positive solution of x^2-13y^2=1.
<|tool|>lean
import Mathlib
theorem t : IsLeast {(x, y) : ℕ × ℕ | 649 < x ∧ 180 < y ∧ x ^ 2 = 13 * y ^ 2 + 1} (842401, 233640) := by
  refine ⟨by norm_num, ?_⟩
  rintro ⟨x, y⟩ ⟨h1, h2, h3⟩
  have h4 : ∀ k < 180, 0 < k → ¬ IsSquare (13 * k ^ 2 + 1) := by decide +kernel
  have h5 : 233640 ≤ y := by
    by_contra h6
    have h7 : 180 * x < 649 * y := by nlinarith
    have h8 : 13 * 180 * y < 649 * x := by nlinarith
    have h9 : 649 * y < 180 * x + 180 := by nlinarith
    exact h4 (649 * y - 180 * x) (by omega) (by omega) ⟨649 * x - 13 * 180 * y, by zify [h7.le, h8.le] at h3 ⊢; linear_combination -h3⟩
  exact ⟨by nlinarith, h5⟩
<|/tool|>
<|A|>(842,401, 233,640)<|/A|><|endoftext|>
```

### 5.3 Two squares (16.15)

`zero_construct` is `beside` (a half drop, maintainer ruling 2026-09-27, REVIEW-2 M-14). Three of its four templates do not say which term is zero (85 of 126 draws, §8 B-E2), and the `exclude:` predicate that dropped them rejected more than half of the lane; n was also one of five squares (0, 1, 4, 9, 100). The corrected sibling is 16.25 ([zero-term-square.md](zero-term-square.md)): every template states the domain and names the zero term, n is a square or a non-square of the same size (r up to 300), and the answer is `(r, 0)`, `(0, r)` or `no solution`. The block below is the sibling's block keyed on this lane; the beside records are origin draws in the sibling's wording.

```lane
stage: 16.15
lane: zero_construct
tool: lean
kind: value
type: set
read: no solution => set()
read: ($0, 0) => {$0}
read: (0, $0) => {$0}
hole-type: Set ℕ
op: search('y=0', q) => zero_term_square_x(n3)
op: zero_term_square_y(n3)
```

```record
stage: 16.15
lane: zero_construct
seed: 116
source: beside
tool: lean
kind: value
note: §8 B-E2: the sibling 16.25 names the zero term and the domain in every template; the origin draw n=100 in the sibling's wording
tokens: 166
---
Find natural numbers x and y with x^2+y^2=100 and y=0. Answer (x, y), or no solution if there are none.
<|tool|>lean
import Mathlib
theorem t : {x : ℕ | x ^ 2 + 0 ^ 2 = 100} = {10} := by
  ext x
  constructor
  · intro (h1 : x ^ 2 + 0 ^ 2 = 100)
    have h2 : x ≤ 10 := by nlinarith
    have h3 : 10 ≤ x := by nlinarith
    simp
    omega
  · intro h4
    simp_all
<|/tool|>
<|A|>(10, 0)<|/A|><|endoftext|>
```

```record
stage: 16.15
lane: zero_construct
seed: 19
source: beside
tool: lean
kind: value
note: §8 B-E2: the old question 'Represent square n=100 as a sum of two squares with one zero term.' does not say which term is zero; the sibling names it (here x=0)
tokens: 163
---
Solve x^2+y^2=100 in natural numbers x, y with x=0; give (x, y) or no solution.
<|tool|>lean
import Mathlib
theorem t : {y : ℕ | 0 ^ 2 + y ^ 2 = 100} = {10} := by
  ext y
  constructor
  · intro (h1 : 0 ^ 2 + y ^ 2 = 100)
    have h2 : y ≤ 10 := by nlinarith
    have h3 : 10 ≤ y := by nlinarith
    simp
    omega
  · intro h4
    simp_all
<|/tool|>
<|A|>(0, 10)<|/A|><|endoftext|>
```

`construct` is a beside lane (§8 B-E1). The corrected question asks for every
pair `0 <= x <= y`, so its answer is a set, and the statement is that set
(form 1). The `0 <=` of the question is stated by the carrier ℕ (`wording: 0`).
The bound `y ≤ ⌊√n⌋` is the DSL trace's `rw:` line (STYLE §5.5, L-6); the
block computes it as `{= isqrt(#1)}`. Seed 121
is the largest record and the non-unique draw (`65 = 1² + 8² = 4² + 7²`; old
question "Find an integer square-sum witness for 65.", DSL answer `(1, 8)`);
seed 73 is `n = 101` (old answer `(1, 10)`).

```lane
stage: 16.15
lane: construct obstruct prime_3_mod4_obstruct
tool: lean
kind: value
type: set
read: no solution => set()
hole-type: Set (ℕ × ℕ)
wording: 0
op: two_square_pairs(n4)
```

```record
stage: 16.15
lane: construct
seed: 121
source: beside
tool: lean
kind: value
note: §8 B-E1: the sibling asks for every pair 0 <= x <= y, so the answer is unique
tokens: 176
---
Find all pairs of integers 0 <= x <= y with x^2+y^2=65.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | x ≤ y ∧ x ^ 2 + y ^ 2 = 65} = {(1, 8), (4, 7)} := by
  ext ⟨x, y⟩
  constructor
  · rintro ⟨h1, h2⟩
    have h3 : y ≤ 8 := by nlinarith
    interval_cases y <;> interval_cases x <;> simp_all
  · intro h4
    aesop
<|/tool|>
<|A|>{(1, 8), (4, 7)}<|/A|><|endoftext|>
```

```record
stage: 16.15
lane: construct
seed: 73
source: beside
tool: lean
kind: value
note: §8 B-E1: the sibling asks for every pair 0 <= x <= y, so the answer is unique
tokens: 169
---
Find all pairs of integers 0 <= x <= y with x^2+y^2=101.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | x ≤ y ∧ x ^ 2 + y ^ 2 = 101} = {(1, 10)} := by
  ext ⟨x, y⟩
  constructor
  · rintro ⟨h1, h2⟩
    have h3 : y ≤ 10 := by nlinarith
    interval_cases y <;> interval_cases x <;> simp_all
  · intro h4
    aesop
<|/tool|>
<|A|>{(1, 10)}<|/A|><|endoftext|>
```

### 5.4 T-ED: bᵢˣ + bⱼʸ = N (16.16, 23.11, all four lanes)

`bounded_unique`, `parity_reject` and `mod3_reject` share 8 question
templates (with numbers masked, `lanes.template_key`), so they are one
template group and one lane block (STYLE.md §5.3, L53); the equation's bases
decide the lane. `mod4_reject` writes its lower bounds apart
(`x>=1,y>=2`, against `x,y>=1` and `x,y>=0`), so its templates are its own
group, and that group answers `no solution` on every admitted draw (50 of 50):
a copy, so the lane is beside (STYLE.md §6.2, §6.3; §8 B-E7). v2 counted it
in the shared group; v2.1's template key separates it. Every question asks for the solutions of the stated
equation, so the answer is a set and the statement is that set (form 1), empty
or not. `bounded_unique` (`2^x+3^y=N`, `x,y>=0`) has solutions; its proof
bounds `x < X` and `y < Y` through `Nat.pow_lt_pow_iff_right` (`X`, `Y` are
the DSL `bound:` line plus one, STYLE §5.5 L-6), then `interval_cases`. The
block computes them from `N` (v2.2 computed slots): `X` is the least `k` with
`2^k > N`, `Y` the least `k` with `3^k > N`. The bind line
`search('2\\^x\\+3\\^y', q) and n[3] == 0` selects this surface from the
question's bases and bound; the equal-base questions take surface 2. The
lower bound `>=0` is stated by the carrier ℕ (`wording: 0`). The answer is one
pair or a Python-style list of pairs (§8 B-E6); the hole is always the set:
`read: [$0] => {$0}` reads a list of pairs and `read: $0 => {$0}` one pair. The largest record is seed 197
(`N = 17`, two solutions); seed 3 is one solution (`N = 67`), with the control
`{(2, 1)}`.

```lane
stage: 16.16
lane: bounded_unique parity_reject mod3_reject
tool: lean
kind: value
type: set
read: no solution => set()
read: [$0] => {$0}
read: $0 => {$0}
hole-type: Set (ℕ × ℕ)
wording: 0
op: search('2\\^x\\+3\\^y', q) and n[3] == 0 => exp_pairs(n1, n2, n3)
op: exp_pairs_none_from(n4, n4, n1, n2, n3)
```

```record
stage: 16.16
lane: bounded_unique
seed: 197
source: sampler
tool: lean
kind: value
tokens: 284
---
Determine the integer solutions, or reject them, after auditing 2^x+3^y=17 with x,y>=0.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | 2 ^ x + 3 ^ y = 17} = {(3, 2), (4, 0)} := by
  ext ⟨x, y⟩
  constructor
  · intro h1
    simp only [Set.mem_setOf_eq] at h1
    have h2 : x < 5 := (Nat.pow_lt_pow_iff_right (by norm_num)).1 (by linarith [Nat.zero_le (3 ^ y)] : 2 ^ x < 2 ^ 5)
    have h3 : y < 3 := (Nat.pow_lt_pow_iff_right (by norm_num)).1 (by linarith [Nat.zero_le (2 ^ x)] : 3 ^ y < 3 ^ 3)
    interval_cases x <;> interval_cases y <;> simp_all
  · intro h4
    aesop
<|/tool|>
<|A|>[(3, 2), (4, 0)]<|/A|><|endoftext|>
```

```record
stage: 16.16
lane: bounded_unique
seed: 3
source: sampler
tool: lean
kind: value
tokens: 272
---
Determine the integer solutions, or reject them, after auditing 2^x+3^y=67 with x,y>=0.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | 2 ^ x + 3 ^ y = 67} = {(6, 1)} := by
  ext ⟨x, y⟩
  constructor
  · intro h1
    simp only [Set.mem_setOf_eq] at h1
    have h2 : x < 7 := (Nat.pow_lt_pow_iff_right (by norm_num)).1 (by linarith [Nat.zero_le (3 ^ y)] : 2 ^ x < 2 ^ 7)
    have h3 : y < 4 := (Nat.pow_lt_pow_iff_right (by norm_num)).1 (by linarith [Nat.zero_le (2 ^ x)] : 3 ^ y < 3 ^ 4)
    interval_cases x <;> interval_cases y <;> simp_all
  · intro h4
    aesop
<|/tool|>
<|A|>(6, 1)<|/A|><|endoftext|>
```

```control
of: 16.16/3/sampler
wrong: {(2, 1)}
---
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | 2 ^ x + 3 ^ y = 67} = {(2, 1)} := by
  ext ⟨x, y⟩
  constructor
  · intro h1
    simp only [Set.mem_setOf_eq] at h1
    have h2 : x < 7 := (Nat.pow_lt_pow_iff_right (by norm_num)).1 (by linarith [Nat.zero_le (3 ^ y)] : 2 ^ x < 2 ^ 7)
    have h3 : y < 4 := (Nat.pow_lt_pow_iff_right (by norm_num)).1 (by linarith [Nat.zero_le (2 ^ x)] : 3 ^ y < 3 ^ 4)
    interval_cases x <;> interval_cases y <;> simp_all
  · intro h4
    aesop
```

```lane
stage: 23.11
lane: bounded_unique parity_reject mod3_reject
tool: lean
kind: value
type: set
read: no solution => set()
read: [$0] => {$0}
read: $0 => {$0}
hole-type: Set (ℕ × ℕ)
wording: 0
op: search('2\\^x\\+3\\^y', q) and n[3] == 0 => exp_pairs(n1, n2, n3)
op: exp_pairs_none_from(n4, n4, n1, n2, n3)
```

```record
stage: 23.11
lane: bounded_unique
seed: 197
source: sampler
tool: lean
kind: value
tokens: 284
---
Determine the integer solutions, or reject them, after auditing 2^x+3^y=17 with x,y>=0.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | 2 ^ x + 3 ^ y = 17} = {(3, 2), (4, 0)} := by
  ext ⟨x, y⟩
  constructor
  · intro h1
    simp only [Set.mem_setOf_eq] at h1
    have h2 : x < 5 := (Nat.pow_lt_pow_iff_right (by norm_num)).1 (by linarith [Nat.zero_le (3 ^ y)] : 2 ^ x < 2 ^ 5)
    have h3 : y < 3 := (Nat.pow_lt_pow_iff_right (by norm_num)).1 (by linarith [Nat.zero_le (2 ^ x)] : 3 ^ y < 3 ^ 3)
    interval_cases x <;> interval_cases y <;> simp_all
  · intro h4
    aesop
<|/tool|>
<|A|>[(3, 2), (4, 0)]<|/A|><|endoftext|>
```

The two record reject lanes (`2^x+2^y`, `3^x+3^y` with `x,y>=1`) have no
solution in any draw, and the old question already asks for the solutions, so
the empty set is the answer on the old question (NONE-LANES-1 §3.3; v1 had
them `beside`). Their group also draws `bounded_unique`, whose answers vary,
so the constant is not a copy (L53). The statement carries the question's
lower bounds, and the block has two signature alternatives, one per equation
shape the question writes: `2^x+3^y=N with x,y>=0` (the bound stated by ℕ,
`wording: 0`) and `b1^x+b2^y=N` with written lower bounds; the proof writes `x = l₁ + n`, `y = l₂ + m`, splits
the powers with `pow_add`, and `omega`, which treats `b ^ n` as an atom, closes
the parity and mod 3 obstructions with one text. `read: no solution =>
set()` maps the DSL label to `∅`. All 14 distinct reject instances of seeds
1-400 (mod 4 included) kernel-check with that text (A3 checked the same 14
bodies and rejected 3 solvable controls, `/tmp/claude-1000/a3/b1616/`). The
records are the largest of each lane. The proof text depends on the bases,
which the question writes, so it is not a hidden choice in the old stage,
where `2^x+3^y` is always solvable and the equal-base forms never are.

```record
stage: 16.16
lane: parity_reject
seed: 24
source: sampler
tool: lean
kind: value
tokens: 208
---
Determine the integer solutions, or reject them, after auditing 2^x+2^y=999 with x,y>=1.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | 1 ≤ x ∧ 1 ≤ y ∧ 2 ^ x + 2 ^ y = 999} = ∅ := by
  ext ⟨x, y⟩
  constructor
  · rintro ⟨h1, h2, h3⟩
    obtain ⟨n, rfl⟩ := Nat.exists_eq_add_of_le h1
    obtain ⟨m, rfl⟩ := Nat.exists_eq_add_of_le h2
    rw [pow_add, pow_add] at h3
    omega
  · intro h4
    aesop
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 16.16
lane: mod3_reject
seed: 202
source: sampler
tool: lean
kind: value
tokens: 206
---
Reject or solve 3^x+3^y=11 with x,y>=1 with the explicit modulus/bound gate.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | 1 ≤ x ∧ 1 ≤ y ∧ 3 ^ x + 3 ^ y = 11} = ∅ := by
  ext ⟨x, y⟩
  constructor
  · rintro ⟨h1, h2, h3⟩
    obtain ⟨n, rfl⟩ := Nat.exists_eq_add_of_le h1
    obtain ⟨m, rfl⟩ := Nat.exists_eq_add_of_le h2
    rw [pow_add, pow_add] at h3
    omega
  · intro h4
    aesop
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```lane
stage: 16.16
lane: mod4_reject
tool: lean
kind: value
type: set
read: no solution => set()
hole-type: Set (ℕ × ℕ)
op: exp_pairs_from(n4, n5, n1, n2, n3)
```

`mod4_reject` is beside (§8 B-E7). Its sibling asks "Find all integer
solutions of 4^x+2^y=N with x>=1,y>=2." and draws `N` with and without
solutions, so one proof text must serve both outcomes: the bounded one of
`bounded_unique`, whose `interval_cases` ranges come from the DSL `bound:`
line (computed slots over the bases and `N`: the least `k` with `b^k > N`). The exemplars are seed 288 with `N` changed from 11 to 20 (two
solutions, `(1, 4)` and `(2, 2)`) and seed 23 on its own `N = 11` (no
solution). The chained `interval_cases x <;> interval_cases y <;> simp_all` of
`bounded_unique` raises Lean's `unnecessarySeqFocus` warning when a range has
one value (`x < 2` with `1 ≤ x` at `N = 11`; kernel-checked 2026-09-26), and
any warning but an unused variable fails the check (STYLE.md §5.5). So the
sibling writes `interval_cases x`, `all_goals interval_cases y`,
`all_goals simp_all`, which checks at `N = 11` and `N = 20` alike.

```record
stage: 16.16
lane: mod4_reject
seed: 288
source: beside
tool: lean
kind: value
note: §8 B-E7: the sibling asks for all solutions and draws N with and without solutions; N changed from 11 to 20, which has two
tokens: 294
---
Find all integer solutions of 4^x+2^y=20 with x>=1,y>=2.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | 1 ≤ x ∧ 2 ≤ y ∧ 4 ^ x + 2 ^ y = 20} = {(1, 4), (2, 2)} := by
  ext ⟨x, y⟩
  constructor
  · rintro ⟨h1, h2, h3⟩
    have h4 : x < 3 := (Nat.pow_lt_pow_iff_right (by norm_num)).1 (by linarith [Nat.zero_le (2 ^ y)] : 4 ^ x < 4 ^ 3)
    have h5 : y < 5 := (Nat.pow_lt_pow_iff_right (by norm_num)).1 (by linarith [Nat.zero_le (4 ^ x)] : 2 ^ y < 2 ^ 5)
    interval_cases x
    all_goals interval_cases y
    all_goals simp_all
  · intro h6
    aesop
<|/tool|>
<|A|>{(1, 4), (2, 2)}<|/A|><|endoftext|>
```

```record
stage: 16.16
lane: mod4_reject
seed: 23
source: beside
tool: lean
kind: value
note: §8 B-E7: the sibling asks for all solutions (Find all) and draws N with and without solutions; this draw's own N = 11 has none
tokens: 272
---
Find all integer solutions of 4^x+2^y=11 with x>=1,y>=2.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | 1 ≤ x ∧ 2 ≤ y ∧ 4 ^ x + 2 ^ y = 11} = ∅ := by
  ext ⟨x, y⟩
  constructor
  · rintro ⟨h1, h2, h3⟩
    have h4 : x < 2 := (Nat.pow_lt_pow_iff_right (by norm_num)).1 (by linarith [Nat.zero_le (2 ^ y)] : 4 ^ x < 4 ^ 2)
    have h5 : y < 4 := (Nat.pow_lt_pow_iff_right (by norm_num)).1 (by linarith [Nat.zero_le (4 ^ x)] : 2 ^ y < 2 ^ 4)
    interval_cases x
    all_goals interval_cases y
    all_goals simp_all
  · intro h6
    aesop
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 23.11
lane: parity_reject
seed: 24
source: sampler
tool: lean
kind: value
tokens: 208
---
Determine the integer solutions, or reject them, after auditing 2^x+2^y=999 with x,y>=1.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | 1 ≤ x ∧ 1 ≤ y ∧ 2 ^ x + 2 ^ y = 999} = ∅ := by
  ext ⟨x, y⟩
  constructor
  · rintro ⟨h1, h2, h3⟩
    obtain ⟨n, rfl⟩ := Nat.exists_eq_add_of_le h1
    obtain ⟨m, rfl⟩ := Nat.exists_eq_add_of_le h2
    rw [pow_add, pow_add] at h3
    omega
  · intro h4
    aesop
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 23.11
lane: mod3_reject
seed: 202
source: sampler
tool: lean
kind: value
tokens: 206
---
Reject or solve 3^x+3^y=11 with x,y>=1 with the explicit modulus/bound gate.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | 1 ≤ x ∧ 1 ≤ y ∧ 3 ^ x + 3 ^ y = 11} = ∅ := by
  ext ⟨x, y⟩
  constructor
  · rintro ⟨h1, h2, h3⟩
    obtain ⟨n, rfl⟩ := Nat.exists_eq_add_of_le h1
    obtain ⟨m, rfl⟩ := Nat.exists_eq_add_of_le h2
    rw [pow_add, pow_add] at h3
    omega
  · intro h4
    aesop
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```lane
stage: 23.11
lane: mod4_reject
tool: lean
kind: value
type: set
read: no solution => set()
hole-type: Set (ℕ × ℕ)
op: exp_pairs_from(n4, n5, n1, n2, n3)
```

```record
stage: 23.11
lane: mod4_reject
seed: 288
source: beside
tool: lean
kind: value
note: §8 B-E7: the sibling asks for all solutions and draws N with and without solutions; N changed from 11 to 20, which has two
tokens: 294
---
Find all integer solutions of 4^x+2^y=20 with x>=1,y>=2.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | 1 ≤ x ∧ 2 ≤ y ∧ 4 ^ x + 2 ^ y = 20} = {(1, 4), (2, 2)} := by
  ext ⟨x, y⟩
  constructor
  · rintro ⟨h1, h2, h3⟩
    have h4 : x < 3 := (Nat.pow_lt_pow_iff_right (by norm_num)).1 (by linarith [Nat.zero_le (2 ^ y)] : 4 ^ x < 4 ^ 3)
    have h5 : y < 5 := (Nat.pow_lt_pow_iff_right (by norm_num)).1 (by linarith [Nat.zero_le (4 ^ x)] : 2 ^ y < 2 ^ 5)
    interval_cases x
    all_goals interval_cases y
    all_goals simp_all
  · intro h6
    aesop
<|/tool|>
<|A|>{(1, 4), (2, 2)}<|/A|><|endoftext|>
```

### 5.5 T-VI: the smaller Vieta root (23.8, four lanes)

Each lane has its own two question templates (2026-11-06, W-DSLB: a shared bank
let one question carry four trace bodies), and the four lanes share one statement
template per question shape. Every answer is the smaller root of a monic
quadratic, `IsLeast` of its roots (form 2):

```text
product and root stated:  IsLeast {v : ℤ | v ^ 2 - s * v + P = 0 ∧ v ≠ ℓ} r
sum and root only:        IsLeast {v : ℤ | v ^ 2 - s * v + (s * ℓ - ℓ ^ 2) = 0 ∧ v ≠ ℓ} r
equation stated:          IsLeast {t : ℤ | t ^ 2 - s * t + P = 0} r
```

When the question states a root `ℓ`, the set
excludes it, so the statement says "the other root" and grounds `ℓ`. When it
states no product, the constant term is written from `s` and `ℓ` as the value
that makes `ℓ` a root; the model never writes a number that is not in the
question before the hole. The equation template names its variable `t`, so the
binder is `t` (STYLE §5.2; REVIEW-1 m-1: v1 bound `n` here); the other
templates name none, so the binder is `v`, STYLE §5.6's candidate variable of
an extremum set (L49). The proof factors the
quadratic by `linear_combination`, then `omega` finishes each branch (v1 used
`mul_eq_zero.mp` and four `left`/`right` lines). The other root in the factored form is `ℓ` when the
question states it, else the computed slot `{= #1 - ?1}` (sum minus the answer);
v2.2's first draft wrote seed 5's `108` as a lane constant, which fits no other
equation-template draw. Op lines follow question order: "Given one root of
$t^2-st+P=0$" is the equation template (`root of`); "root sum s to move from root
ℓ" states the sum, then the root; every other template states sum, product, root. In seeds 1-400 the given root
is always the larger (answer < ℓ in 400/400 draws). The records keep their
seeds (51, 372, 295, 5, 112), re-rendered from the 2026-11-06 questions; seed 372
is now the equation template of REVIEW-1 m-1. The control of seed 112 is the given
root, which the set excludes.

```lane
stage: 23.8
lane: positive_gate second_root_descent integrality_gate minimality_contradiction
tool: lean
kind: value
type: int
hole-type: ℤ
op: search('root of', q) => monic_quadratic_least_root(v1, n1, n2, n3, n4)
op: search('move from root', q) => vieta_partner_root(n1, n2)
op: vieta_second_root(n1, n2, n3)
```

```record
stage: 23.8
lane: positive_gate
seed: 51
source: sampler
tool: lean
kind: value
tokens: 193
---
Two positive roots have sum 119 and product 1,090, and one of them is 109. Jump to the other root by the sum and pass the positivity gate.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℤ | v ^ 2 - 119 * v + 1090 = 0 ∧ v ≠ 109} 10 := by
  refine ⟨by norm_num, ?_⟩
  rintro v ⟨h1, h2⟩
  have h3 : (v - 10) * (v - 109) = 0 := by linear_combination h1
  rcases mul_eq_zero.1 h3 with h4 | h4 <;> omega
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

```record
stage: 23.8
lane: second_root_descent
seed: 372
source: sampler
tool: lean
kind: value
tokens: 171
---
Given one root of $t^2-207t+10,692=0$, jump by the Vieta sum to the smaller second root.
<|tool|>lean
import Mathlib
theorem t : IsLeast {t : ℤ | t ^ 2 - 207 * t + 10692 = 0} 99 := by
  refine ⟨by norm_num, ?_⟩
  rintro t h1
  have h2 : (t - 99) * (t - 108) = 0 := by linear_combination h1.out
  rcases mul_eq_zero.1 h2 with h3 | h3 <;> omega
<|/tool|>
<|A|>99<|/A|><|endoftext|>
```

```record
stage: 23.8
lane: integrality_gate
seed: 295
source: sampler
tool: lean
kind: value
tokens: 189
---
With sum 208, product 10,791 and root 109, divide the product by the root to reach the partner and confirm the sum.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℤ | v ^ 2 - 208 * v + 10791 = 0 ∧ v ≠ 109} 99 := by
  refine ⟨by norm_num, ?_⟩
  rintro v ⟨h1, h2⟩
  have h3 : (v - 99) * (v - 109) = 0 := by linear_combination h1
  rcases mul_eq_zero.1 h3 with h4 | h4 <;> omega
<|/tool|>
<|A|>99<|/A|><|endoftext|>
```

```record
stage: 23.8
lane: integrality_gate
seed: 5
source: sampler
tool: lean
kind: value
tokens: 189
---
Roots with sum 207 and product 10,692 include 108. Get the other root from the product and pass the integrality gate.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℤ | v ^ 2 - 207 * v + 10692 = 0 ∧ v ≠ 108} 99 := by
  refine ⟨by norm_num, ?_⟩
  rintro v ⟨h1, h2⟩
  have h3 : (v - 99) * (v - 108) = 0 := by linear_combination h1
  rcases mul_eq_zero.1 h3 with h4 | h4 <;> omega
<|/tool|>
<|A|>99<|/A|><|endoftext|>
```

```record
stage: 23.8
lane: minimality_contradiction
seed: 112
source: sampler
tool: lean
kind: value
tokens: 193
---
Sum 297, product 19,602: suppose the root 198 is minimal. Use the Vieta sum jump to find a smaller root and reject the assumption.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℤ | v ^ 2 - 297 * v + 19602 = 0 ∧ v ≠ 198} 99 := by
  refine ⟨by norm_num, ?_⟩
  rintro v ⟨h1, h2⟩
  have h3 : (v - 99) * (v - 198) = 0 := by linear_combination h1
  rcases mul_eq_zero.1 h3 with h4 | h4 <;> omega
<|/tool|>
<|A|>99<|/A|><|endoftext|>
```

```control
of: 23.8/112/sampler
wrong: 198
---
import Mathlib
theorem t : IsLeast {v : ℤ | v ^ 2 - 297 * v + 19602 = 0 ∧ v ≠ 198} 198 := by
  refine ⟨by norm_num, ?_⟩
  rintro v ⟨h1, h2⟩
  have h3 : (v - 99) * (v - 198) = 0 := by linear_combination h1
  rcases mul_eq_zero.1 h3 with h4 | h4 <;> omega
```

### 5.6 23.10: forbidden residue and blocking prime

```text
n % m = r ∧ ¬ ∃ x y : ZMod m, x ^ 2 + y ^ 2 = n                                                (obstruct)
{p ∈ Nat.primeFactors n | p % 4 = 3 ∧ Odd (padicValNat p n)} = {p} ∧ ¬ ∃ x y : ℕ, n = x ^ 2 + y ^ 2   (factor_3mod4_obstruct)
```

The residue's first conjunct pins it (form 1); the second states why it is
forbidden (STYLE A.2 S-7): `n` is no sum of two squares in `ZMod m`, and `n` is
`r` there. The hole stands in the first conjunct only. v2.1 wrote `= r` in the
second conjunct too, where the hole elaborates at `ZMod m` while `hole-type:`
is ℕ, and the B-2 check `ht` fails (REVIEW-2, lint L57); an ascription
`(r : ZMod m)` makes the unannotated `ht` binder a `ZMod m`, and `n % m` then
has no instance. One template, "Show n=… hits a forbidden residue mod m", states `n`
before the modulus; its bind line reads the two numbers in that order. The residue check is an existence claim, not a
congruence system, so `¬ ∃` is STYLE §5.6's form for it. The blocking prime is
pinned as the set of primes of `n` that are 3 mod 4 with an odd exponent
(form 1), so a second such prime would make the statement false rather than
admit either. The non-representation conjunct is closed by the same
`decide +kernel`: Mathlib's `Decidable` instance for
`∃ x y, n = x ^ 2 + y ^ 2` is Fermat's criterion `Nat.eq_sq_add_sq_iff`
(`Mathlib/NumberTheory/SumTwoSquares.lean:233`), so the kernel evaluates the
theorem that names the concept (STYLE A.2 S-14). The largest records are
`n = 51` mod 4 (seed 373) and `n = 12,380,495` (seed 173); seed 241 is a mod 8
residue.

```lane
stage: 23.10
lane: obstruct
tool: lean
kind: value
type: int
hole-type: ℕ
op: search('^Show', q) => two_square_residue_obstruction(n1, n2)
op: two_square_residue_obstruction(n2, n1)
```

```record
stage: 23.10
lane: obstruct
seed: 373
source: sampler
tool: lean
kind: value
tokens: 88
---
Audit the sum-of-two-squares obstruction and give the forbidden residue mod 4 for n=51.
<|tool|>lean
import Mathlib
theorem t : 51 % 4 = 3 ∧ ¬ ∃ x y : ZMod 4, x ^ 2 + y ^ 2 = 51 := by
  decide +kernel
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

```record
stage: 23.10
lane: obstruct
seed: 241
source: sampler
tool: lean
kind: value
tokens: 87
---
Report the forbidden residue modulo 8 that obstructs the two-square representation (n=167).
<|tool|>lean
import Mathlib
theorem t : 167 % 8 = 7 ∧ ¬ ∃ x y : ZMod 8, x ^ 2 + y ^ 2 = 167 := by
  decide +kernel
<|/tool|>
<|A|>7<|/A|><|endoftext|>
```

```lane
stage: 23.10
lane: factor_3mod4_obstruct
tool: lean
kind: value
type: set
read: $0 => {$0}
hole-type: Finset ℕ
op: search('^Show', q) => two_square_prime_obstruction(n1, n2, n3)
op: two_square_prime_obstruction(n3, n1, n2)
```

```record
stage: 23.10
lane: factor_3mod4_obstruct
seed: 5
source: sampler
tool: lean
kind: value
tokens: 136
---
Show n=161,051 fails the two-square test and report the blocking 3-mod-4 prime factor.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : {p ∈ Nat.primeFactors 161051 | p % 4 = 3 ∧ Odd (padicValNat p 161051)} = {11} ∧ ¬ ∃ x y : ℕ, 161051 = x ^ 2 + y ^ 2 := by
  decide +kernel
<|/tool|>
<|A|>11<|/A|><|endoftext|>
```

```record
stage: 23.10
lane: factor_3mod4_obstruct
seed: 7
source: sampler
tool: lean
kind: value
tokens: 122
---
Report the blocking 3-mod-4 prime factor that obstructs the two-square representation (n=343).
Use Lean.
<|tool|>lean
import Mathlib
theorem t : {p ∈ Nat.primeFactors 343 | p % 4 = 3 ∧ Odd (padicValNat p 343)} = {7} ∧ ¬ ∃ x y : ℕ, 343 = x ^ 2 + y ^ 2 := by
  decide +kernel
<|/tool|>
<|A|>7<|/A|><|endoftext|>
```

W-B3 pass 3 (2026-10-08) makes the lane dual. The Python op
`blocking_prime(n, r, m)` (ops/numtheory.py) prints the prime p of n with
`p % m == r` at an odd exponent, the prime the question names: `f =
sympy.factorint(n)` and `next(p for p in f if p % 4 == 3 and f[p] % 2 ==
1)`, or `sympy.primefactors(n)` with `sympy.multiplicity(p, n)`. The question
says the prime is one prime ("the blocking … prime"), and every draw of
seeds 1-400 has exactly one; the op refuses an n with two. The reference
oracle factors by trial division.

```lane
stage: 23.10
lane: factor_3mod4_obstruct
tool: python
type: int
op: search('^Show', q) => blocking_prime(n1, n2, n3)
op: blocking_prime(n3, n1, n2)
```

```record
stage: 23.10
lane: factor_3mod4_obstruct
seed: 23
source: sampler
tool: python
kind: value
tokens: 88
---
Show n=15 fails the two-square test and report the blocking 3-mod-4 prime factor.
Use Python.
<|tool|>python
import sympy
print(next(p for p in sympy.primefactors(15) if p % 4 == 3 and sympy.multiplicity(p, 15) % 2 == 1))
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

```record
stage: 23.10
lane: factor_3mod4_obstruct
seed: 173
source: sampler
tool: python
kind: value
tokens: 121
---
Audit the sum-of-two-squares obstruction and name the blocking Fermat prime (≡3 mod 4, odd power) for n=12,380,495.
Use Python.
<|tool|>python
import sympy
print(next(p for p in sympy.primefactors(12380495) if p % 4 == 3 and sympy.multiplicity(p, 12380495) % 2 == 1))
<|/tool|>
<|A|>19<|/A|><|endoftext|>
```

### 5.7 Constant-verdict lanes on their verdict-mixing sibling (beside)

STYLE §6.3: a lane whose answer is constant is `beside` when a sibling that
mixes verdicts under one question has a pinning statement for every outcome.
Each sibling below asks a find-the-least or find-all question, and the
empty-solution label is `no solution` (STYLE §3.1). How that label is stated
depends on the question (v2.1, STYLE.md §5.6):

- Find-all (the 16.15 all-pairs sibling of §5.3): the answer is a set, and
  the empty set is a value of it. The statement is the set with `∅`, read by
  `read: no solution => set()`, in the value block of §5.3.
- Find the fundamental solution (16.14, 23.9): the answer is a pair, and
  `no solution` is not a pair, so it is a verdict outcome, stated as the
  empty solution set. Square `D` sits in `first_solution`'s `value verdict`
  block (§5.1), where the linter proves the exclusivity both ways. Negative
  `D` is stated over ℤ, where `first_solution`'s ℕ template does not
  elaborate (`-10 : ℕ`), so it is a one-label verdict block of its own; it is
  beside, so L53's constant check does not apply, and its sibling
  requirement (§8 B-E4) is that it is asked in `first_solution`'s wording.
  v2 wrote both as value lanes with the hole `∅`.

The beside records keep each draw's numbers; only the question changes (§8
B-E4, B-E7).

```text
{(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = D * y ^ 2 + 1} = ∅                   (square D = a²; proof: a * y < x by nlinarith, then nlinarith)
{(x, y) : ℤ × ℤ | 0 < x ∧ 0 < y ∧ x ^ 2 - (D) * y ^ 2 = 1} = ∅        (negative D; proof: nlinarith)
{(x, y) : ℕ × ℕ | x ≤ y ∧ x ^ 2 + y ^ 2 = n} = ∅                       (the all-pairs template of §5.3, unchanged)
```

The negative-D statement is over ℤ with `0 < x`: over ℕ with only `0 < y`,
`D = −1` would admit `(0, 1)` (§8 B-E3), which is not a positive solution.
`nlinarith` closes the goal `(x, y) ∈ ∅` directly (v1 wrote `exfalso` first).
v1 kernel-checked every distinct instance of these lanes in seeds 1-400 (4
square `D`, 5 negative `D`, 12 values of `n`), with the root `a` written per
record. v2.2 writes `a` as `{= isqrt(#1)}`; the linter checks the exemplars
only, which are the largest record of each lane plus square `D = 4` (seed 23),
so the proof text is checked at two roots, 10 and 2.

```record
stage: 16.14
lane: square_d_reject
seed: 288
source: beside
tool: lean
kind: verdict
note: §8 B-E4: the instance is asked in first_solution's wording, which also draws solvable D
tokens: 147
---
Find the fundamental (smallest positive) solution of x^2-100y^2=1.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = 100 * y ^ 2 + 1} = ∅ := by
  ext ⟨x, y⟩
  constructor
  · rintro ⟨h1, h2⟩
    have h3 : 10 * y < x := by nlinarith
    nlinarith
  · intro h4
    aesop
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 16.14
lane: square_d_reject
seed: 23
source: beside
tool: lean
kind: verdict
note: §8 B-E4: the instance is asked in first_solution's wording, which also draws solvable D; D=4 is the draw's own square D
tokens: 142
---
Find the fundamental (smallest positive) solution of x^2-4y^2=1.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = 4 * y ^ 2 + 1} = ∅ := by
  ext ⟨x, y⟩
  constructor
  · rintro ⟨h1, h2⟩
    have h3 : 2 * y < x := by nlinarith
    nlinarith
  · intro h4
    aesop
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 23.9
lane: square_d_reject
seed: 288
source: beside
tool: lean
kind: verdict
note: §8 B-E4: the instance is asked in first_solution's wording, which also draws solvable D
tokens: 147
---
Find the fundamental (smallest positive) solution of x^2-100y^2=1.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = 100 * y ^ 2 + 1} = ∅ := by
  ext ⟨x, y⟩
  constructor
  · rintro ⟨h1, h2⟩
    have h3 : 10 * y < x := by nlinarith
    nlinarith
  · intro h4
    aesop
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 23.9
lane: square_d_reject
seed: 23
source: beside
tool: lean
kind: verdict
note: §8 B-E4: the instance is asked in first_solution's wording, which also draws solvable D; D=4 is the draw's own square D
tokens: 142
---
Find the fundamental (smallest positive) solution of x^2-4y^2=1.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = 4 * y ^ 2 + 1} = ∅ := by
  ext ⟨x, y⟩
  constructor
  · rintro ⟨h1, h2⟩
    have h3 : 2 * y < x := by nlinarith
    nlinarith
  · intro h4
    aesop
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```lane
stage: 16.14
lane: negative_d_reject
tool: lean
kind: verdict
type: no solution => label
op: pell_negative_d(n2)
```

```record
stage: 16.14
lane: negative_d_reject
seed: 112
source: beside
tool: lean
kind: verdict
note: §8 B-E4: the instance is asked in first_solution's wording, which also draws solvable D
tokens: 140
---
Find the fundamental (smallest positive) solution of x^2-(-10)y^2=1.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℤ × ℤ | 0 < x ∧ 0 < y ∧ x ^ 2 - (-10) * y ^ 2 = 1} = ∅ := by
  ext ⟨x, y⟩
  constructor
  · rintro ⟨h1, h2, h3⟩
    nlinarith
  · intro h4
    aesop
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```lane
stage: 23.9
lane: negative_d_reject
tool: lean
kind: verdict
type: no solution => label
op: pell_negative_d(n2)
```

```record
stage: 23.9
lane: negative_d_reject
seed: 112
source: beside
tool: lean
kind: verdict
note: §8 B-E4: the instance is asked in first_solution's wording, which also draws solvable D
tokens: 140
---
Find the fundamental (smallest positive) solution of x^2-(-10)y^2=1.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℤ × ℤ | 0 < x ∧ 0 < y ∧ x ^ 2 - (-10) * y ^ 2 = 1} = ∅ := by
  ext ⟨x, y⟩
  constructor
  · rintro ⟨h1, h2, h3⟩
    nlinarith
  · intro h4
    aesop
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 16.15
lane: obstruct
seed: 205
source: beside
tool: lean
kind: value
note: §8 B-E7: the instance is asked in the all-pairs wording of B-E1, which mixes solvable and unsolvable n
tokens: 157
---
Find all pairs of integers 0 <= x <= y with x^2+y^2=399.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | x ≤ y ∧ x ^ 2 + y ^ 2 = 399} = ∅ := by
  ext ⟨x, y⟩
  constructor
  · rintro ⟨h1, h2⟩
    have h3 : y ≤ 19 := by nlinarith
    interval_cases y <;> interval_cases x <;> simp_all
  · intro h4
    aesop
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 16.15
lane: prime_3_mod4_obstruct
seed: 289
source: beside
tool: lean
kind: value
note: §8 B-E7: the instance is asked in the all-pairs wording of B-E1, which mixes solvable and unsolvable n
tokens: 154
---
Find all pairs of integers 0 <= x <= y with x^2+y^2=11.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℕ × ℕ | x ≤ y ∧ x ^ 2 + y ^ 2 = 11} = ∅ := by
  ext ⟨x, y⟩
  constructor
  · rintro ⟨h1, h2⟩
    have h3 : y ≤ 3 := by nlinarith
    interval_cases y <;> interval_cases x <;> simp_all
  · intro h4
    aesop
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

## 6. Contract check

**What fixes the shape.** 16.14 has one bank per lane, and the question says
whether it gives the fundamental solution (next) or asks for it (first). 16.15
`zero_construct` records use only the template that names `y=0`. 16.16 has one
bank; the equation's bases and lower bounds name the lane, and every lane of
the bank has the same statement (the solution set), in one of two signature
alternatives that the question's lower-bound wording picks (`x,y>=0`, stated
by ℕ, or written bounds). 23.8 has one bank
in three shapes (product given, equation given, sum and root only), and the
shape picks the signature template. 23.10's four templates per lane differ only
in wording, so the lane picks the statement.

**Proof constants.** T-PF needs the fundamental solution itself (the kernel
check bound and the `nlinarith` bound), T-PN the given and the next solution,
T-ED `X` and `Y`, T-VI both roots, the two-squares proofs `⌊√n⌋`. Each is a
function of the question and is printed by the DSL trace, so no constant is a
free choice (STYLE §5.5, L-6). The uniqueness theorems use no instance
constant at all.

**Hidden choices found.** `construct` (the pair, its order and its sign; §8
B-E1) and three `zero_construct` templates (which term is zero; B-E2). Both
are handled by coverage status and the `exclude:` predicate.

**Faithfulness notes.** `zero_construct`'s clean template does not state the
domain; the statement reads `x` over ℕ, the DSL's own reading (`(2, 0)`, never
`(−2, 0)`), and B-E2 asks the sibling to state it. 23.8's questions often do
not say "the other root" in words ("Check the positive gate condition before
applying the Vieta jump (sum=16, root=13)" answers `3`); the answer is the
partner root in 400/400 draws, so the target is fixed by the stage, and B-E10
asks the sibling to say it.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies unchanged. It names no method and
no verdict, so the v1 exclusions ("Prove there are no solutions in Lean.",
"Prove it by infinite descent in Lean.", "Use a mod 4 argument in Lean.") are
not in it.

## 8. Beside-stage requirements

Old stages are never edited (R1). Each row is a requirement on the corrected
sibling stage.

| id | lanes | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|---|
| B-E1 | 16.15 `construct` | The question asks for every pair of integers `0 <= x <= y` with `x^2+y^2=n`, and the answer is that set. | `25 = 0²+5² = 3²+4²` and `65 = 1²+8² = 4²+7²` are in the pool (seeds 7, 8, 121), and the generator returns the first pair its search finds. No template states `x ≤ y` (`(3, 2)` is as valid for 13 as `(2, 3)`) or the sign ("integer square-sum witness" admits `(−2, 3)`) | **blocks**: status `beside` (records in §5.3) |
| B-E2 | 16.15 `zero_construct` | Every template names the zero term (`using y=0`) and the domain (`x >= 0`). | "Check the boundary square-sum representation for n=100." (seed 126) → `(10, 0)`, while `100 = 6² + 8²` too; "Represent square n=4 as a sum of two squares with one zero term." (seed 19) and "Find a zero-term square-sum witness for 100." (seed 24) do not say which term is zero. 3 of 4 templates, 85 of 126 draws | blocks those 3 templates only: the lane stays `record` with `exclude: not search('using y=0', q)` (STYLE §6.4) |
| B-E3 | 16.14 `negative_d_reject` | The trace's bound holds for every drawn `D`. | The trace says `y>0 → x²+ky²≥k+1>1`, false at `x = 0`, `k = 1`: `D = −1` is in the pool (seeds 1-400 draw `D ∈ {−1, −2, −3, −5, −10}`), and `(0, 1)` solves `x² + y² = 1` | does not block (DSL-only; the lane is `beside` for B-E4) |
| B-E4 | 16.14, 23.9 `square_d_reject`, `negative_d_reject` | Square and negative `D` are asked in `first_solution`'s wording ("Find the fundamental (smallest positive) solution of x^2-Dy^2=1."), mixed with non-square positive `D`; the no-solution outcome answers `no solution`. No template asks to "Factor" and answers a verdict. | 97/97 `Pell recurrence invalid`, 94/94 `positive-D branch invalid`; "Factor the square-D equation $x^2-9y^2=1$." → `Pell recurrence invalid` | **blocks**: status `beside` (§5.7) |
| B-E5 | 23.10 `prime_3_mod4_obstruct`, `residue_sum_obstruct` | The copy lanes fold into the record lanes of the same substage (STYLE §6.3): a prime `n = p ≡ 3 (mod 4)` is drawn as a minority instance of `factor_3mod4_obstruct` (the question states `n=43`, not "prime p=43"), and the residue instances become `obstruct` instances with an `n` whose residue is `r` (the question states `n`, not `x^2+y^2==r mod 8`). | "Report the blocking 3-mod-4 prime factor that obstructs the two-square representation (prime p=43)." → `43`; "… give the forbidden residue mod 8 for x^2+y^2==6 mod 8." → `6`. Every template of both lanes (100/100, 94/94). In-lane Lean cannot pin the residue: `¬ ∃ x y : ZMod 8, x ^ 2 + y ^ 2 = 6` and `= 7` both prove (NONE-LANES-1 §3.2). The folded statements are the §5.6 templates; `n = 43` checks (`/tmp/claude-1000/a3/nt/f43.lean`) | **blocks**: status `none`, fold |
| B-E6 | 16.16, 23.11 `bounded_unique` | One answer notation for any number of solutions (a set, §3.1). | `(2, 1)` for one solution, `[(3, 2), (4, 0)]` for two (seed 7) | does not block (the hole is the set; `read:` covers the one-pair form) |
| B-E7 | 16.15 `obstruct`, `prime_3_mod4_obstruct`; 16.16, 23.11 `parity_reject`, `mod3_reject`, `mod4_reject` | The question asks for every solution ("Find all …"), and the sibling draws targets of both verdicts for each equation form (`n` of both kinds; for each base pair and lower bounds, `N` with and without solutions), with one proof text for both outcomes (the bounded one, written with `all_goals` so that a one-value range raises no warning, §5.4). | 73/73 and 64/64 `no representation`; 39/39, 46/46, 50/50 `no solution`; in 16.16 the bases name the lane (`2^x+3^y` always solvable, `2^x+2^y`, `3^x+3^y`, `4^x+2^y` never) | **blocks** 16.15 (status `beside`, §5.7) and 16.16/23.11 `mod4_reject`, whose private template group is constant (status `beside`, §5.4); does not block `parity_reject`, `mod3_reject`, whose group also draws `bounded_unique` answers (status `record`, §5.4) |
| B-E8 | 23.8, all lanes | The question does not print the lane name, and a word is not doubled. | "… to certify the positive gate descent leaf", "Complete the second-root proof for lane minimality contradiction …", "… the second root descent descent leaf" (seed 139) | does not block |
| B-E9 | 23.9, 23.11 | A band-23 stage has content its band-16 parent does not. | 5-line subclasses (`theorem_families.py:1327+`) | does not block |
| B-E10 | 23.8, all lanes | Every template asks for the partner root in words ("the other root", "the smaller root"), and the equation template does not say "Given one root" when it gives none. | "Check the positive gate condition before applying the Vieta jump (sum=16, root=13)." → `3`; "Audit integrality and positivity for the Vieta descent root (sum=7, product=12, root=4)." → `3`; "Given one root of $t^2-207t+10,692=0$, produce the smaller second root." states no root | does not block (the answer is the partner root in 400/400 draws, §6) |

## 9. Conventions

The pilot's S-11 to S-15 and L-6 are adopted by
[STYLE.md Appendix A.2](../STYLE.md#a2-lean-bands-9-30). Family-specific,
beyond STYLE.md:

- **Pell over ℕ as `x ^ 2 = D * y ^ 2 + 1`.** Reason: the questions ask for
  positive solutions, and over ℕ the equation needs no truncated subtraction.
  Rejected: ℤ with `0 < x ∧ 0 < y` (a longer statement and an `Int.sqrt`
  proof), ℕ with `x ^ 2 - D * y ^ 2 = 1` (truncated subtraction: wrong for
  `x² < D·y²`).
- **The fundamental and the next solution are `IsLeast` in the product
  order.** Reason: one pinning position (form 2) for the pair, and "next" is
  "least beyond the given one". Rejected: the pilot's
  `X ^ 2 = … ∧ ∀ x y, … → Y ≤ y` (pins `x` only through the equation), and
  v1's composition statement for the next solution (it does not state
  "next"). The descent proof costs 428 tokens at `D = 13` (v2: 482), against
  168 for the composition; it is the shortest proof found that states "next"
  and fits the kernel budget at `D = 13` (§5.2 lists what was tried).
- **The Pell minimality check is `¬ IsSquare (D * y ^ 2 + 1)` for
  `0 < y < y₁`, by `decide +kernel`** (v2.1). Reason: Mathlib's decidable
  `IsSquare` on ℕ states "no solution with this `y`" directly, and a
  solution is its own witness, so neither T-PF nor T-PN restates the
  identity it refutes. Rejected: v2's `Nat.sqrt (…) ^ 2 ≠ …` with
  `rw [← h2, Nat.sqrt_eq']` (11 tokens longer in T-PF; in T-PN it forced the
  whole descent identity into a `show`).
- **Solution sets are `{(x, y) : ℕ × ℕ | …} = S`** (16.16 and the 16.15
  sibling), empty or not. Reason: form 1 for any number of solutions, one
  statement template for every lane of a template group, and the question's
  names bound by the pattern. Rejected: the pilot's
  `∀ x y, … ↔ (x, y) = (a, b) ∨ …` (a disjunction is not a listed pinning
  form, and its proof text changed with the number of solutions), and
  `¬ ∃ x y, …` for the empty outcome (a second statement shape inside one
  template group; STYLE §5.6 keeps `∃`/`¬ ∃` for existence questions, and
  these questions ask for the solutions).
- **Lower bounds `>=0` are not written.** The ℕ carrier states them
  (`wording: 0`, STYLE §8.4.1); bounds `>=1`, `>=2` are written as
  hypotheses in the set.
- **A check conjunct may repeat the hole after the pinning conjunct.** 23.10's
  `¬ ∃ x y : ZMod m, … = ?r`. Reason: the pinning conjunct fixes the value;
  the check states the property the question asks about (the residue is not a
  sum of two squares).
- **One sibling question, two carriers by the sign of `D`.** Positive `D`
  (solvable or square) is stated over ℕ as `x ^ 2 = D * y ^ 2 + 1`; negative
  `D` over ℤ as the question writes it, `x ^ 2 - (-10) * y ^ 2 = 1`, with
  `0 < x ∧ 0 < y`. Reason: the sign is in the question, and `D * y ^ 2 + 1`
  cannot carry a negative `D` over ℕ. Rejected: ℤ for every `D` (T-PF's
  kernel check is over ℕ).
- **The Vieta variable is the question's.** The equation template names `t`,
  so the binder is `t` (STYLE §5.2: a variable the question names `t` keeps
  that name); the other templates name none, so the binder is `v` (STYLE §5.6,
  the candidate variable of an extremum set). v1 used `n` for all 8 templates
  (REVIEW-1 m-1).
- **Vieta answers are `IsLeast`, and a stated root is excluded (`v ≠ ℓ`).**
  Reason: one pinning form and one uniqueness proof for all three question
  shapes; the equation template asks for "the smaller" root, which is
  `IsLeast`. Rejected: v1's root set `{r, ℓ}` (the equation template has no
  `ℓ` in the question, so its larger root was an ungrounded constant), and
  mixing the two forms in one lane (two uniqueness proofs; STYLE §5.4 has one
  per lane).
- **Two-square variables are `x y`, and the blocking prime is `p`**, also in
  templates that name none. Reason: the stage's own templates write `x^2+y^2`,
  `every x,y with n=…` and `prime p=…`; STYLE's fallback `n m` collides with
  the question's `n`. Rejected: `m k`.
- **No `exfalso` before a closer that proves `False` from the hypotheses.**
  `nlinarith` and `omega` close `(x, y) ∈ ∅` directly (measured, all
  instances); v1 wrote `exfalso` in 11 records.

## 10. Open questions for the maintainer

1. B-E1's sibling asks for all pairs. The alternative, "the pair with
   `0 <= x <= y` and `x` smallest", keeps a single-pair answer but needs a
   nested `∀` in the statement, which no listed pinning form covers.

## 11. Not verified

- No `compile()` exists; the bodies are built by a scratch script from the
  question's numbers (`/tmp/claude-1000/phaseB/G5/compile.py`), not by the
  Spec 02 compiler.
- Review-only rules this file relies on (STYLE §10): the carrier types, the
  bound-variable names (§9), one proof text per lane.
- A v2.1 probe (2026-09-26, W2C, `/tmp/claude-1000/wave2/W2C/probe/`, not
  part of this file) kernel-checked the v2.1 T-PF and T-PN bodies on all 8
  values of `D` of seeds 1-400 (the same 8 in 23.9), each with its theorem
  `u`: exit 0, no error, no warning, standard axioms only (the probe
  paragraph of theorem-families.md §5 has the totals). The mod 4 sibling's
  two exemplars are its only checked instances.
- The v2 probe (2026-09-26, `/tmp/claude-1000/phaseB/G5/probe/`, not part of
  this file) kernel-checked the v2 record template on every distinct admitted
  instance of seeds 1-400: T-PF 8 values of `D`, T-PN 8, the zero-term template 5, the
  all-pairs sibling 21 values of `n` (9 `construct`, 12 `obstruct` and
  `prime_3_mod4_obstruct`), T-ED 5 values of `N`, the reject template 14
  equations, T-VI 228 distinct statements over the four 23.8 lanes, the
  residue template 27, the blocking-prime template 48 values of `n`, the
  square and negative `D` templates 9. All exit 0 with no warning. The probe
  checked `t` only; `u` is checked on the records here.
- The admission code that applies `exclude:` does not exist yet (STYLE §6.4).
- Records here count 93-428 SmolLM2 tokens; none is over 512.
- Lint (W2C, 2026-09-26): `lint_records.py --jobs 2` over the four band
  16-23 files together prints `SUMMARY PASS`, exit 0: 66 admissible records
  (66 pass), 49 beside exemplars (49 pass), 6 controls (6 pass), 0
  violations; L77 passes. Lean ran on the 3070; no `--no-lean` run is counted.
