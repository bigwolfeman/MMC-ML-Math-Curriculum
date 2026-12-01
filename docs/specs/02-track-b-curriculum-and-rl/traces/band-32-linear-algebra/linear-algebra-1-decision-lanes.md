# Trace family: linear algebra I, substages with a decision lane (band 32)

Status: migrated to [STYLE.md](../STYLE.md) v2.2 (2026-09-26, S22 migration and hand fixes W-LA); `lint_records.py` on the three band-32 files prints `SUMMARY FAIL` with one violation, the 32.8 L66 count that needs a maintainer ruling (REVIEW-2 M-14; §11 gives the run).

Op lanes: migrated (W-LA, Spec 03 T-607, 2026-10-01). Every lane block below states `op:` lines (STYLE §8.5; Lean value ops in `ops/lean_analysis.py`, Lean verdict ops in `ops/lean_analysis_verdict.py`) or `why-raw:` naming the op it misses, except a `beside` lane (§6.3: not admissible data). A statement, proof or program quoted in the prose below describes the template lane the op lane replaced; the records are re-rendered from the op lanes.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Pilot author: Design-11-linear-algebra (2026-09-25). Standardized by: Std-32 (2026-09-26, v1). Migrated to v2 by: G7 (2026-09-26); to v2.1 by: W2E (2026-09-26). Measured at `3aecfb7`, SmolLM2-135M tokenizer.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file.

Band-wide material (the probe table for all 24 lanes, requirements B-1 to B-5,
B-12, B-13, conventions F-1 to F-4, the `wording:` reasons) lives in
[linear-algebra-1.md](linear-algebra-1.md). This file adds what is specific to
substages whose answer is sometimes a value and sometimes a verdict.

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 32.4 | Matrix Multiplication | `stage32_matrix_multiplication_32_4` (`_b_matrix_multiply`, `linear_algebra.py:221`) | standard lane: 2×2 product; edge lane: A is 2×3, B is 2×2, answer `rejected:incompatible_dimensions` |
| 32.5 | Linear Systems | `stage32_linear_system_32_5` (`_b_linear_system`, `:259`) | standard lane: unique integer solution `(x,y)`; edge lane: det=0, then `rejected:nonunique_system` or `rejected:inconsistent_system` |
| 32.8 | Matrix Inverses | `stage32_inverse_32_8` (`_b_inverse`, `:471`) | standard lane: rational 2×2 inverse; edge lane: `rejected:singular_matrix` |
| 32.11 | Span Membership | `stage32_span_membership_32_11` (`_b_span_membership`, `:638`) | verdict plus certificate, `yes,c=(s,u)` or `no,det_t=e`, three data branches in both lanes |

What they share: the answer is a verdict in some instances, and the program or
statement must carry every verdict the question can reach.

Admission predicates (STYLE.md §6.4), seeds 1-400:

| lane | draws | dropped | why | admitted |
|---|---|---|---|---|
| 32.4 standard | 325 | 41 | `Solve this` template (B-1) | 284 |
| 32.4 edge | 75 | all | `none` since T-607: the product is not defined and the answer is an unstated label (N-97) | 0 |
| 32.5 standard | 325 | 0 | | 325 |
| 32.5 edge | 75 | 7 + 5 | `Edge case` and `Degenerate` (B-2) | 63 (40 inconsistent, 23 nonunique) |
| 32.8 standard | 325 | 289 | every template with `q_core` (B-7) | 36 |
| 32.8 edge | 75 | 63 | every template with `q_core` (B-7) | 12 |
| 32.11 standard | 325 | all | `beside` (REVIEW-2 B-1, §5.4): no question-only predicate drops the non-unique draws without encoding the answer (B-11) | 0 |
| 32.11 edge | 75 | all | `beside`, as the standard lane | 0 |

```coverage
stages: 32.4 32.5 32.8 32.11
stage | lane | tool | status | note
32.4 | stage32_matrix_multiplication | python | record | group rule (§2): Python, as before T-607 (the edge lane, now `none`, had no Lean statement); excluded: `Solve this {subject}. Values:` template (linear-algebra-1.md §8 B-1)
32.4 | stage32_matrix_multiplication_edge | python | none | every draw (75 in seeds 1-400; 55 not excluded) asks for the product of a 2x3 and a 2x2 matrix, which is not defined, and its DSL answer `rejected:incompatible_dimensions` is a label the question never states (DESIGN-GUIDE N-35): the `matmul` op refuses the reject branch, so the lane has no admissible record (W-LA, Spec 03 T-607, 2026-10-01). A generator defect: the edge lane should draw a defined product of an edge shape
32.5 | stage32_linear_system | lean | record |
32.5 | stage32_linear_system_edge | lean | record | excluded: `Edge case —` and `Degenerate {subject}:` templates (linear-algebra-1.md §8 B-2)
32.8 | stage32_inverse | lean | beside | half drop, maintainer ruling 2026-09-27 (REVIEW-2 M-14): 352/400 draws of the group carry a q_core that differs by verdict; the corrected sibling is 32.14 in inverse-or-singular.md, one wording for both outcomes (§8 B-7)
32.8 | stage32_inverse_edge | lean | beside | half drop, maintainer ruling 2026-09-27 (REVIEW-2 M-14): 352/400 draws of the group carry a q_core that differs by verdict; the corrected sibling is 32.14 in inverse-or-singular.md, one wording for both outcomes (§8 B-7)
32.11 | stage32_span_membership | lean | beside | REVIEW-2 B-1: admission was answer-conditioned; the corrected sibling is 32.13 in span-membership-verdict.md (§8 B-11)
32.11 | stage32_span_membership_edge | lean | beside | REVIEW-2 B-1: admission was answer-conditioned; the corrected sibling is 32.13 in span-membership-verdict.md (§8 B-11)
```

Other band-32 substages are in [linear-algebra-1.md](linear-algebra-1.md)
(value operations) and [linear-algebra-1-rank.md](linear-algebra-1-rank.md)
(rank and rref).

## 2. Tool

The standard and edge lanes of each substage share their question templates
once the wording tells of B-1, B-2 and B-7 are excluded: the lane is a hidden
draw. So each substage is one template group and takes one tool (STYLE.md §6.1:
a template group is `lean` only if every lane in it passes the probe).

| id | standard lane | edge lane | group tool | why |
|---|---|---|---|---|
| 32.4 | `A * B = ?v` would pass | no statement: a 2×3 times 2×2 product does not typecheck, so there is no proposition "AB is undefined" and no value for a hole | **python** | Per-lane tools would make the phrase name the verdict: every Python question would answer `rejected:*`, every Lean one a matrix (Std-32, adopted into STYLE.md §6.1). |
| 32.5 | `S = {?1}`, `u` checks | verdict table, two statements, `refute:` for both labels | **lean** | Every verdict has a statement that is true only for that verdict (§5.2). |
| 32.8 | `A * ?1 = 1`, `u` checks | `¬ IsUnit A`, with `refute:` both ways | **lean** | See below. |
| 32.11 | see below | see below | **beside** (lean) | The old lanes have no admissible record (REVIEW-2 B-1, §5.4); the beside exemplars take the sibling 32.13's Lean verdict form. |

**32.8: back to Lean (v2.1).** v2 moved 32.8 to Python only because L56 failed
a verdict lane that draws one label (the edge lane answers
`rejected:singular_matrix` on 12/12 admitted draws). v2.1 judges a constant
answer per template group (STYLE.md §5.3, L53), and the two lanes share their
only admitted template, so the label is a computed property, not a copy. The
rule that decides the tool is STYLE.md §6.1: in bands 31-84 a template group
is `lean` when every lane passes the probe, and length does not fail the probe
(§9). Both lanes pass, so the group is Lean. Tokens did not decide it: the
Lean records are longer than the Python ones (§5 table).

The value statement changed from v1. v1 wrote `A⁻¹ = !![…]`. In one `value
verdict` block that form is not exclusive: at a singular A, Mathlib's `A⁻¹` is
the junk value 0, so `∃ v, A⁻¹ = v` is true and Lean would accept a wrong
guess of the zero matrix (the same defect as T-CRT without its guard, STYLE.md
§5.3). The value statement is `A * ?1 = 1`: for a square matrix over a field a
right inverse is the inverse, and no matrix satisfies it when det A = 0, so the
`refute: (value)` line proves `¬ ∃ v, A * v = 1` from `det (A * v) = det A *
det v = 0`. The label statement is `¬ IsUnit A` (72 tokens for the seed-28
body), not `¬ ∃ B, A * B = 1` (105 tokens): both state "A is singular", and the
shorter one is the standard (§9). `u` is `Matrix.inv_eq_right_inv` applied to
both sides.

**32.11: beside (v2.2, REVIEW-2 B-1).** v1 failed Lean on pinning: in a
dependent "yes" instance, other coefficient pairs also close (the pilot's
`alt_7` and `alt_15` closed with clean axioms). v2 and v2.1 kept the lanes as
Python records and dropped those draws with a `degenerate:` predicate that
read the answer. v2.2 bans that predicate, and the orchestrator's ruling bans
any replacement that encodes the answer (§5.4). v2.2's pattern outcomes
(STYLE.md §5.3) would now hold both answer shapes in one Lean block
(`yes,c=($0,$1)` and `no,det_t=$0`), which removes v2's other reason for
Python, but not the defect: on a dependent "yes" draw the certificate is not
unique, whatever the tool. So both lanes are `beside`, and the corrected
sibling 32.13 asks yes or no only (B-11 option a).

## 3. Current DSL record

Verbatim from `sample_stage.py <id> --seeds … --payload` (cert_payload lines
omitted), with the printed token counts. Re-drawn at `451bb92`: every record is
byte-identical to the pilot's.

32.4, seed 1 (edge lane), 140 tokens:

```text
Compute the matrix product AB. Data: A=[[−7,−1,−6],[6,5,6]], B=[[3,−3],[−6,6]].
<|S|>
<|0|> given: A=[[−7,−1,−6],[6,5,6]], B=[[3,−3],[−6,6]]
<|1|> goal: AB
<|2|> route: matmul
<|3|> gate: cols(A)=3≠rows(B)=2 ✗
<|4|> check: dimensions incompatible ✗
<|5|> answer: rejected:incompatible_dimensions
<|/S|>
<|A|>
rejected:incompatible_dimensions
<|/A|>
```

32.4, seed 2 (standard lane), 250 tokens:

```text
Compute the matrix product AB. Data: A=[[−8,−7],[−7,2]], B=[[−4,0],[−1,−3]].
<|S|>
<|0|> given: A=[[−8,−7],[−7,2]], B=[[−4,0],[−1,−3]]
<|1|> goal: AB
<|2|> route: matmul
<|3|> gate: cols(A)=2=rows(B) ✓
<|4|> eval: AB[0][0]=−8·−4+−7·−1=39
<|5|> eval: AB[0][1]=−8·0+−7·−3=21
<|6|> eval: AB[1][0]=−7·−4+2·−1=26
<|7|> eval: AB[1][1]=−7·0+2·−3=−6
<|8|> check: AB=[[39,21],[26,−6]] ✓
<|9|> answer: [[39,21],[26,−6]]
<|/S|>
<|A|>
[[39,21],[26,−6]]
<|/A|>
```

32.5, seed 1 (edge lane, nonunique), 196 tokens:

```text
Linear Systems. Solve the 2×2 linear system for (x,y). Given −2x+0y=6, −1x+0y=3.
<|S|>
<|0|> given: −2x+0y=6, −1x+0y=3
<|1|> goal: (x,y)
<|2|> route: cramer
<|3|> eval: det=−2·0−0·(−1)=0
<|4|> gate: det=0 → not unique
<|5|> eval: k=−1÷(−2)=1/2
<|6|> eval: k·row1=[(1/2)·(−2),(1/2)·0]=[−1,0]=row2
<|7|> check: (1/2)·6=3 → equations identical ✓
<|8|> answer: rejected:nonunique_system
<|/S|>
<|A|>
rejected:nonunique_system
<|/A|>
```

32.5, seed 2 (standard lane), 270 tokens:

```text
Work the exact case. Solve the 2×2 linear system for (x,y). Data: −6x−5y=−1, −5x−1y=15.
<|S|>
<|0|> given: −6x−5y=−1, −5x−1y=15
<|1|> goal: (x,y)
<|2|> route: cramer
<|3|> eval: det=−6·(−1)−(−5)·(−5)=−19
<|4|> gate: det=−19≠0 → unique
<|5|> eval: Dx=−1·(−1)−(−5)·15=76
<|6|> eval: x=76÷(−19)=−4
<|7|> eval: Dy=−6·15−(−1)·(−5)=−95
<|8|> eval: y=−95÷(−19)=5
<|9|> check: −6·(−4)+(−5)·5=−1 ✓, −5·(−4)+(−1)·5=15 ✓
<|0|> answer: (−4,5)
<|/S|>
<|A|>
(−4,5)
<|/A|>
```

32.5, seed 28 (edge lane, inconsistent; carries the B-2 tell, so it is not a
tool-record seed), 223 tokens:

```text
Degenerate linear Systems: Solve the 2×2 linear system for (x,y). Data: −4x−4y=5, 2x+2y=0.
<|S|>
<|0|> given: −4x−4y=5, 2x+2y=0
<|1|> goal: (x,y)
<|2|> route: cramer
<|3|> eval: det=−4·2−(−4)·2=0
<|4|> gate: det=0 → not unique
<|5|> eval: k=2÷(−4)=−1/2
<|6|> eval: k·row1=[(−1/2)·(−4),(−1/2)·(−4)]=[2,2]=row2
<|7|> eval: r=0−(−1/2)·5=5/2
<|8|> check: r=5/2≠0 ✗ inconsistent
<|9|> answer: rejected:inconsistent_system
<|/S|>
<|A|>
rejected:inconsistent_system
<|/A|>
```

32.8, seed 1 (edge lane; carries the B-7 short q_core, so it is not a
tool-record seed), 155 tokens:

```text
Work the exact case. Compute the inverse A⁻¹. Data: A=[[6,6],[12,12]].
<|S|>
<|0|> given: A=[[6,6],[12,12]]
<|1|> goal: A⁻¹
<|2|> route: inverse
<|3|> eval: det=6·12−6·12=0
<|4|> gate: det=0 ✗ → singular
<|5|> eval: k=12÷6=2
<|6|> check: R2=[2·6,2·6]=[12,12] → rows dependent ✗
<|7|> answer: rejected:singular_matrix
<|/S|>
<|A|>
rejected:singular_matrix
<|/A|>
```

32.8, seed 2 (standard lane), 389 tokens:

```text
Solve this matrix Inverses. Values: A=[[−8,−7],[−7,2]].
<|S|>
<|0|> given: A=[[−8,−7],[−7,2]]
<|1|> goal: A⁻¹
<|2|> route: inverse
<|3|> eval: det=−8·2−(−7)·(−7)=−65
<|4|> gate: det=−65≠0 → invertible
<|5|> rw: adj(A)=[[2,−(−7)],[−(−7),−8]]=[[2,7],[7,−8]]
<|6|> eval: A⁻¹[0][0]=2÷(−65)=−2/65
<|7|> eval: A⁻¹[0][1]=7÷(−65)=−7/65
<|8|> eval: A⁻¹[1][0]=7÷(−65)=−7/65
<|9|> eval: A⁻¹[1][1]=−8÷(−65)=8/65
<|0|> rw: A⁻¹=[[−2/65,−7/65],[−7/65,8/65]]
<|1|> check: AA⁻¹ diag=[−8·(−2/65)+(−7)·(−7/65),−7·(−7/65)+2·8/65]=[1,1] ✓
<|2|> answer: [[−2/65,−7/65],[−7/65,8/65]]
<|/S|>
<|A|>
[[−2/65,−7/65],[−7/65,8/65]]
<|/A|>
```

32.11, seed 1 (edge lane, "no"), 217 tokens:

```text
Compute exactly. Decide whether target is in span(c1,c2). Inputs: c1=[−4,−1], c2=[12,3], target=[2,2].
<|S|>
<|0|> given: c1=[−4,−1], c2=[12,3], target=[2,2]
<|1|> goal: target∈span?
<|2|> route: span
<|3|> eval: det[c1|c2]=−4·3−(−1)·12=0
<|4|> gate: det=0 → span=line(c1)
<|5|> eval: det[c1|t]=−4·2−(−1)·2=−6
<|6|> eq_iff: t∈span ↔ det[c1|t]=0
<|7|> check: det[c1|t]=−6≠0 ✗
<|8|> answer: no,det_t=−6
<|/S|>
<|A|>
no,det_t=−6
<|/A|>
```

32.11, seed 7 (standard lane, "yes" with dependent columns), 260 tokens:

```text
Decide whether target is in span(c1,c2). Data: c1=[−4,3], c2=[12,−9], target=[4,−3].
<|S|>
<|0|> given: c1=[−4,3], c2=[12,−9], target=[4,−3]
<|1|> goal: target∈span?
<|2|> route: span
<|3|> eval: det[c1|c2]=−4·(−9)−3·12=0
<|4|> gate: det=0 → span=line(c1)
<|5|> eval: det[c1|t]=−4·(−3)−3·4=0
<|6|> eq_iff: t∈span ↔ det[c1|t]=0
<|7|> eval: m=t₀÷c1₀=4÷(−4)=−1
<|8|> gate: c2 redundant → u=0
<|9|> check: (−1)·c1=[4,−3]=[4,−3] ✓
<|0|> answer: yes,c=(−1,0)
<|/S|>
<|A|>
yes,c=(−1,0)
<|/A|>
```

## 4. Instance and IR

| id | facts | relations | query | `answer_type` |
|---|---|---|---|---|
| 32.4 | `A: mat(r×c)`, `B: mat2x2` | `P := sym.mat_mul(A, B)`, guarded by `pred.dims_compatible(A, B)` | `P` or `rejected:incompatible_dimensions` | `matrix` or `label` |
| 32.5 | coefficient matrix `[[a,b],[c,d]]`, right side `[e,f]` | `S := sym.solution_set2(a, b, e, c, d, f)`, with outcome unique / nonunique / inconsistent | the point `(x,y)` or a verdict | `tuple` or `label` |
| 32.8 | `A: mat2x2` | `pred.det_zero(A)`, else `Ainv := sym.inv(A)` | `Ainv` or `rejected:singular_matrix` | `matrix` or `label` |
| 32.11 | `c1, c2, target: vec2` | `M := hstack(c1, c2)`; `det_t := det(hstack(c1, target))`; if `det(M) ≠ 0` then `(s, u) := M⁻¹·target`, else if `det_t = 0` then `(target₀ ÷ c1₀, 0)`, else `det_t` | a labelled verdict | `record` |

Migration note. `data` already holds the inputs: `"A"`, `"B"` for 32.4
(`:227`, `:240`), `"A"` and `"b"` for 32.5 (`:277`, `:331`, `:349`), `"A"` for 32.8
(`:484`, `:507`), `"columns"` and `"target"` for 32.11 (`:689`). The lane is not
in `data`; the compiler recomputes it from the inputs (never reads it), so the
record stays a function of the question. For 32.5 the compiler also needs the
verdict's statement: `S = {(x₀, y₀)}`, `S = ∅`, or `S = {(x, y) | E1}` (§5.2);
the edge lane's `refute:` lines need no instance data (§5.2);
the verdict is the sign of `det` and of the residual `f − k·e`, the same
numbers the DSL trace computes. 32.11's first-component division is safe:
`c1₀` is drawn nonzero (`_ri(rng, -5, 5, nz=True)`, `:648` and `:656`).

## 5. Tool records

Every record is rendered by `scripts/trace_design/make_record.py` from the live
draw and checked by `scripts/trace_design/lint_records.py`. Records per lane:
the v1 seeds that are still admitted, the first draw of every verdict or branch
the lane reaches, and the admitted draw with the largest record token count in
seeds 1-400 (STYLE.md §9). 32.11 has beside exemplars only (v2.2, §5.4);
v2 had dropped its seeds 7, 105 (standard) and 28 (edge), dependent "yes"
draws, and seeds 7 and 28 come back as beside exemplars; v2 then replaced the 32.8 Lean records by Python
records, and v2.1 renders Lean records again on the same seeds (§2);
every control (value controls changed with the bodies and are optional in v2;
polarity controls are retired, STYLE.md §5.4). 32.5 edge also carries three more
inconsistent draws (seeds 32, 137, 180) so that each `refute:` line runs against
several instances: a zero x coefficient with `-` between the terms (32), `-`
with both coefficients nonzero (137), and a zero second row, `0x+0y=2` (180).

Tokens per lane, worst case over the admitted draws of seeds 1-400 ("before" is
the v1 body on the same draw with the same v2 phrase, except in the 32.8 row,
where it is the v2 Python record). v2.1 changes the records of 32.8 only; W2E
re-measured every other row with v2.1's admission and found it unchanged:

| lane | before | after | largest seed | what changed |
|---|---|---|---|---|
| 32.4 standard / edge | 141 / 145 | 141 / 145 | 15 / 399 | nothing: A and B are used twice each (v2.1; since T-607 the standard lane is the `matmul` op's one print and the edge lane is `none`) |
| 32.5 standard | 225 | 202 | 226 | the two directions share one line: `constructor <;> intro h1 <;> constructor <;> linarith [h1.1, h1.2]` |
| 32.5 edge | 214 | 177 | 113 | nonunique: `exact and_iff_left_of_imp fun h1 => by linarith`; inconsistent: `exact iff_false_intro fun ⟨h1, h2⟩ => by linarith` |
| 32.8 standard / edge | 113 / 98 (Python, v2) | 168 / 124 (Lean) | 364 / 28 | back to Lean (§2); v1's Lean records were 193 / 140 on the same draws |
| 32.11 standard / edge | 206 / 206 | 184 / 187 (beside exemplars, v2.2) | 2 / 342 | v2.2: `beside`; the exemplars are the sibling's Lean verdict form (§5.4), measured over the 10 exemplars only |

No record of this file comes near 512.

### 5.1 32.4 (python)

One op line (T-607, W-LA): `matmul(d1, d2)` reads A and B from the question
and prints their product; the draw key picks `*` or `@`. The type is `matrix`.

The edge lane is `none`. Every one of its draws asks for the product of a 2x3
and a 2x2 matrix, which is not defined, and its answer
`rejected:incompatible_dimensions` is a label the question never states
(DESIGN-GUIDE N-35, N-97). The template program printed that label from a
conditional on `A.cols == B.rows`; an op that computes cannot print a label no
question names, so `matmul` refuses the draw (`no_emitter`). A generator
defect, reported: the edge lane should draw a defined product of an edge
shape. Until then the lane trains nothing.

```lane
stage: 32.4
lane: stage32_matrix_multiplication
tool: python
type: matrix
kind: value
op: matmul(d1, d2)
exclude: search('^Solve this', q)
```

```record
stage: 32.4
lane: stage32_matrix_multiplication
seed: 2
source: sampler
tool: python
kind: value
tokens: 102
---
Compute the matrix product AB. Data: A=[[−8,−7],[−7,2]], B=[[−4,0],[−1,−3]].
<|tool|>python
import sympy
print(sympy.Matrix([[-8, -7], [-7, 2]]) @ sympy.Matrix([[-4, 0], [-1, -3]]))
<|/tool|>
<|A|>[[39,21],[26,−6]]<|/A|><|endoftext|>
```

```record
stage: 32.4
lane: stage32_matrix_multiplication
seed: 3
source: sampler
tool: python
kind: value
tokens: 105
---
Work the exact case. Compute the matrix product AB. Data: A=[[8,−5],[2,6]], B=[[9,−7],[−9,6]].
<|tool|>python
import sympy
print(sympy.Matrix([[8, -5], [2, 6]]) @ sympy.Matrix([[9, -7], [-9, 6]]))
<|/tool|>
<|A|>[[117,−86],[−36,22]]<|/A|><|endoftext|>
```

```record
stage: 32.4
lane: stage32_matrix_multiplication
seed: 15
source: sampler
tool: python
kind: value
tokens: 110
---
Task (matrix Multiplication): Compute the matrix product AB. Setup: A=[[−9,7],[−8,−4]], B=[[−2,−9],[−8,−5]].
<|tool|>python
import sympy
print(sympy.Matrix([[-9, 7], [-8, -4]]) @ sympy.Matrix([[-2, -9], [-8, -5]]))
<|/tool|>
<|A|>[[−38,46],[48,92]]<|/A|><|endoftext|>
```

### 5.2 32.5 (lean)

The statement is the question's system as its solution set (pilot C-16,
adopted), over ℚ. Each term is `<signed coefficient> * <variable>`, joined
by `+` (`−5x−1y=15` is `-5 * x + -1 * y = 15`, `0y` is `0 * y`). v2.1 wrote
the sign between the terms as an `@k` operator slot; v2.2 binds `@k` only to
operators inside `$…$` spans (STYLE.md §8.4.3, `oN`), and the 32.5 questions
have none, so the y coefficient is bound as a signed coefficient `cN` (the
minus before it, unary or binary, is its sign). The statement means the same
equation, and the question fixes every byte of it. Write `S` for `{(x, y) : ℚ × ℚ | E1 ∧ E2}`.
One statement per verdict (STYLE.md §5.3), each true for that verdict only:

| verdict | statement | kind | why no other verdict proves it |
|---|---|---|---|
| unique `(x₀,y₀)` | `S = {(?x, ?y)}`, one hole of type `ℚ × ℚ` | value | `e = v` (§5.4 position 1); `u` is `Set.singleton_eq_singleton_iff` |
| `rejected:inconsistent_system` | `S = ∅` | verdict | a consistent system has a point in S |
| `rejected:nonunique_system` | `S = {(x, y) : ℚ × ℚ \| E1}` | verdict | E1's line is not empty (the generator keeps row 1 nonzero, `:310`), so S equals it only when S is not empty |

The two lanes share their question templates, so one `value verdict` block
holds all three rows (STYLE.md §5.3, L53): the standard lane draws the value
row, the edge lane the two labels. No two rows are `P` / `¬ P`, so the block
declares a `refute:` tactic for each label and for the value outcome, and the
linter kernel-checks beside every record that every other row is false at that
instance (L56). v2.1 fills the record's slots into these tactics, so they name
points of the instance's own lines; each text serves every record where it
runs. Write E1 as `a x + b y = e` with `a = #1`, `b = #2` (signed):

- `rejected:nonunique_system` (run at value and inconsistent records): the
  points `P1 = (a e / D, b e / D)` and `P2 = P1 + (b, −a)`, `D = a² + b²`, lie
  on the E1 line (`norm_num`), and the line has at least those two distinct
  points (row 1 is nonzero, `:310`). The assumed `S = E1-line` with `t` makes
  both points members of `{?1}` (value record) or of `∅` (inconsistent
  record), and `norm_num` refutes the pair.
- `rejected:inconsistent_system` (run at value and nonunique records):
  `try exact Set.singleton_ne_empty _ (t.symm.trans h2)` closes it at a value
  record; at a nonunique record the second `try exact` sends `P1` into `∅`.
  STYLE.md §5.4 allows `try` in lint artifacts; Lean's unreachable-tactic
  linter stays silent here because each `try` holds one `exact` of a term.
- `(value)` (run at both label records): from `S = {v}` with `v = (x, y)`,
  `(x, y) + (b, −a)` also satisfies both equations (both rows have det 0 at a
  label instance; at an inconsistent one `linarith` closes it from the
  contradictory pair), so it equals `(x, y)`, which `norm_num` refutes.

v2 had a different helper for the two labels (a local lemma over an affine
map, because v2 did not fill slots in `refute:`); it could not serve the value
row, and the slot-filled points are shorter to read. Lint artifacts cost no
training tokens (§5.4).

The lane's `wording: 2` is the `2×2` of the question (reason in the
[main file §9](linear-algebra-1.md#9-conventions)).

```lane
stage: 32.5
lane: stage32_linear_system stage32_linear_system_edge
tool: lean
kind: value verdict
type: tuple
hole-type: ℚ × ℚ
type: rejected:nonunique_system => label
type: rejected:inconsistent_system => label
op: len(n) == 8 and search('x\\+\\d+y=−?\\d+, −?\\d+x\\+', q) => linear_system_pp(n3, n4, n5, n6, n7, n8)
op: len(n) == 8 and search('x\\+\\d+y=−?\\d+, −?\\d+x−', q) => linear_system_pm(n3, n4, n5, n6, n7, n8)
op: len(n) == 8 and search('x−\\d+y=−?\\d+, −?\\d+x\\+', q) => linear_system_mp(n3, n4, n5, n6, n7, n8)
op: len(n) == 8 and search('x−\\d+y=−?\\d+, −?\\d+x−', q) => linear_system_mm(n3, n4, n5, n6, n7, n8)
op: search('x\\+\\d+y=−?\\d+, −?\\d+x\\+', q) => linear_system_pp(n1, n2, n3, n4, n5, n6)
op: search('x\\+\\d+y=−?\\d+, −?\\d+x−', q) => linear_system_pm(n1, n2, n3, n4, n5, n6)
op: search('x−\\d+y=−?\\d+, −?\\d+x\\+', q) => linear_system_mp(n1, n2, n3, n4, n5, n6)
op: search('x−\\d+y=−?\\d+, −?\\d+x−', q) => linear_system_mm(n1, n2, n3, n4, n5, n6)
wording: 2
exclude: search('^Edge case', q)
exclude: search('^Degenerate', q)
```

```record
stage: 32.5
lane: stage32_linear_system
seed: 2
source: sampler
tool: lean
kind: value
tokens: 190
---
Work the exact case. Solve the 2×2 linear system for (x,y). Data: −6x−5y=−1, −5x−1y=15.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℚ × ℚ | -6 * x - 5 * y = -1 ∧ -5 * x - 1 * y = 15} = {(-4, 5)} := by
  ext ⟨x, y⟩
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq]
  constructor <;> intro h1 <;> constructor <;> linarith [h1.1, h1.2]
<|/tool|>
<|A|>(−4,5)<|/A|><|endoftext|>
```

```record
stage: 32.5
lane: stage32_linear_system
seed: 3
source: sampler
tool: lean
kind: value
tokens: 188
---
Linear Systems. Solve the 2×2 linear system for (x,y). Given 2x−4y=−14, −1x+3y=11.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℚ × ℚ | 2 * x - 4 * y = -14 ∧ -1 * x + 3 * y = 11} = {(1, 4)} := by
  ext ⟨x, y⟩
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq]
  constructor <;> intro h1 <;> constructor <;> linarith [h1.1, h1.2]
<|/tool|>
<|A|>(1,4)<|/A|><|endoftext|>
```

```record
stage: 32.5
lane: stage32_linear_system
seed: 158
source: sampler
tool: lean
kind: value
tokens: 192
---
Task (linear Systems): Solve the 2×2 linear system for (x,y). Setup: −3x−5y=−39, −6x+0y=−18.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℚ × ℚ | -3 * x - 5 * y = -39 ∧ -6 * x + 0 * y = -18} = {(3, 6)} := by
  ext ⟨x, y⟩
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq]
  constructor <;> intro h1 <;> constructor <;> linarith [h1.1, h1.2]
<|/tool|>
<|A|>(3,6)<|/A|><|endoftext|>
```

```record
stage: 32.5
lane: stage32_linear_system
seed: 226
source: sampler
tool: lean
kind: value
tokens: 194
---
Task (linear Systems): Solve the 2×2 linear system for (x,y). Setup: 4x+2y=−32, 3x+3y=−30.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℚ × ℚ | 4 * x + 2 * y = -32 ∧ 3 * x + 3 * y = -30} = {(-6, -4)} := by
  ext ⟨x, y⟩
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq]
  constructor <;> intro h1 <;> constructor <;> linarith [h1.1, h1.2]
<|/tool|>
<|A|>(−6,−4)<|/A|><|endoftext|>
```

```record
stage: 32.5
lane: stage32_linear_system_edge
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 164
---
Linear Systems. Solve the 2×2 linear system for (x,y). Given −2x+0y=6, −1x+0y=3.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℚ × ℚ | -2 * x + 0 * y = 6 ∧ -1 * x + 0 * y = 3} = {(x, y) : ℚ × ℚ | -2 * x + 0 * y = 6} := by
  ext ⟨x, y⟩
  exact and_iff_left_of_imp fun h1 => by linarith
<|/tool|>
<|A|>rejected:nonunique_system<|/A|><|endoftext|>
```

```record
stage: 32.5
lane: stage32_linear_system_edge
seed: 31
source: sampler
tool: lean
kind: verdict
tokens: 146
---
Solve the 2×2 linear system for (x,y). Data: 3x+0y=−3, −3x+0y=5.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℚ × ℚ | 3 * x + 0 * y = -3 ∧ -3 * x + 0 * y = 5} = ∅ := by
  ext ⟨x, y⟩
  exact iff_false_intro fun ⟨h1, h2⟩ => by linarith
<|/tool|>
<|A|>rejected:inconsistent_system<|/A|><|endoftext|>
```

```record
stage: 32.5
lane: stage32_linear_system_edge
seed: 32
source: sampler
tool: lean
kind: verdict
tokens: 139
---
Solve this linear Systems. Values: 0x−2y=−5, 0x+5y=13.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℚ × ℚ | 0 * x - 2 * y = -5 ∧ 0 * x + 5 * y = 13} = ∅ := by
  ext ⟨x, y⟩
  exact iff_false_intro fun ⟨h1, h2⟩ => by linarith
<|/tool|>
<|A|>rejected:inconsistent_system<|/A|><|endoftext|>
```

```record
stage: 32.5
lane: stage32_linear_system_edge
seed: 49
source: sampler
tool: lean
kind: verdict
tokens: 170
---
Task (linear Systems): Solve the 2×2 linear system for (x,y). Setup: −1x+2y=4, 3x−6y=−12.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℚ × ℚ | -1 * x + 2 * y = 4 ∧ 3 * x - 6 * y = -12} = {(x, y) : ℚ × ℚ | -1 * x + 2 * y = 4} := by
  ext ⟨x, y⟩
  exact and_iff_left_of_imp fun h1 => by linarith
<|/tool|>
<|A|>rejected:nonunique_system<|/A|><|endoftext|>
```

```record
stage: 32.5
lane: stage32_linear_system_edge
seed: 113
source: sampler
tool: lean
kind: verdict
tokens: 168
---
Compute exactly. Solve the 2×2 linear system for (x,y). Inputs: −3x+1y=−4, −3x+1y=−4.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℚ × ℚ | -3 * x + 1 * y = -4 ∧ -3 * x + 1 * y = -4} = {(x, y) : ℚ × ℚ | -3 * x + 1 * y = -4} := by
  ext ⟨x, y⟩
  exact and_iff_left_of_imp fun h1 => by linarith
<|/tool|>
<|A|>rejected:nonunique_system<|/A|><|endoftext|>
```

```record
stage: 32.5
lane: stage32_linear_system_edge
seed: 137
source: sampler
tool: lean
kind: verdict
tokens: 151
---
Compute exactly. Solve the 2×2 linear system for (x,y). Inputs: 2x−1y=−6, −6x+3y=19.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℚ × ℚ | 2 * x - 1 * y = -6 ∧ -6 * x + 3 * y = 19} = ∅ := by
  ext ⟨x, y⟩
  exact iff_false_intro fun ⟨h1, h2⟩ => by linarith
<|/tool|>
<|A|>rejected:inconsistent_system<|/A|><|endoftext|>
```

```record
stage: 32.5
lane: stage32_linear_system_edge
seed: 180
source: sampler
tool: lean
kind: verdict
tokens: 149
---
Work the exact case. Solve the 2×2 linear system for (x,y). Data: 5x+4y=0, 0x+0y=2.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℚ × ℚ | 5 * x + 4 * y = 0 ∧ 0 * x + 0 * y = 2} = ∅ := by
  ext ⟨x, y⟩
  exact iff_false_intro fun ⟨h1, h2⟩ => by linarith
<|/tool|>
<|A|>rejected:inconsistent_system<|/A|><|endoftext|>
```

### 5.3 32.8 (beside, lean)

Both lanes are `beside` (a half drop, maintainer ruling 2026-09-27, REVIEW-2 M-14). Every template that carries `q_core` tells the verdict (§8 B-7), and the `exclude:` predicate that dropped those 352 of 400 draws rejected more than half of the group. The corrected sibling is 32.14 ([inverse-or-singular.md](inverse-or-singular.md)): one bank of five templates for both outcomes, drawn half and half, the label `singular`. The block below is the sibling's block keyed on these lanes, with the 32.8 statements (`A * v = 1`, `¬ IsUnit A`); the beside records are origin draws in the sibling's wording.

```lane
stage: 32.8
lane: stage32_inverse stage32_inverse_edge
tool: lean
kind: value verdict
type: matrix
hole-type: Matrix (Fin 2) (Fin 2) ℚ
bind: ##1=s1..s2 ##2=s3..s4
signature: theorem t : (!![##1; ##2] : Matrix (Fin 2) (Fin 2) ℚ) * ?1 = 1 := by
verdict: singular => theorem t : ¬ IsUnit (!![##1; ##2] : Matrix (Fin 2) (Fin 2) ℚ) := by
proof: (value) => norm_num [Matrix.mul_fin_two, ← Matrix.one_fin_two]
proof: singular => norm_num [Matrix.isUnit_iff_isUnit_det, Matrix.det_fin_two_of]
refute: singular => exact fun h2 => h2 ((Matrix.isUnit_iff_isUnit_det _).2 (by norm_num [Matrix.det_fin_two_of]))
refute: (value) => rintro ⟨v1, h2⟩
refute: (value) => have h3 := congrArg Matrix.det h2
refute: (value) => rw [Matrix.det_mul, Matrix.det_fin_two_of] at h3
refute: (value) => norm_num at h3
---
  intro v1 h
  exact (Matrix.inv_eq_right_inv h).symm.trans (Matrix.inv_eq_right_inv t)
```

```record
stage: 32.8
lane: stage32_inverse
seed: 2
source: beside
tool: lean
kind: value
note: §8 B-7: the sibling 32.14 asks both outcomes in one wording; the origin draw's A in the sibling's wording and notation
tokens: 168
---
Find the inverse of A = [[−8, −7], [−7, 2]] over the rationals, or answer singular if A has no inverse.
<|tool|>lean
import Mathlib
theorem t : (!![-8, -7; -7, 2] : Matrix (Fin 2) (Fin 2) ℚ) * !![-2 / 65, -7 / 65; -7 / 65, 8 / 65] = 1 := by
  norm_num [Matrix.mul_fin_two, ← Matrix.one_fin_two]
<|/tool|>
<|A|>[[−2/65, −7/65], [−7/65, 8/65]]<|/A|><|endoftext|>
```

```record
stage: 32.8
lane: stage32_inverse_edge
seed: 28
source: beside
tool: lean
kind: verdict
note: §8 B-7: the sibling 32.14 asks both outcomes in one wording; the origin draw's A in the sibling's wording, label singular
tokens: 120
---
Find the inverse of A = [[−4, 2], [−16, 8]] over the rationals, or answer singular if A has no inverse.
<|tool|>lean
import Mathlib
theorem t : ¬ IsUnit (!![-4, 2; -16, 8] : Matrix (Fin 2) (Fin 2) ℚ) := by
  norm_num [Matrix.isUnit_iff_isUnit_det, Matrix.det_fin_two_of]
<|/tool|>
<|A|>singular<|/A|><|endoftext|>
```

### 5.4 32.11 (beside, lean)

**Status `beside` (REVIEW-2 B-1, orchestrator ruling 2026-09-26).** v2.1 kept
both lanes as Python records and dropped the dependent "yes" draws, whose
certificate is not unique (B-11), with `degenerate: search('^yes', a) and …`.
That predicate reads the answer: admission chose the draws by their verdict.
REVIEW-2 B-1 bans a predicate that reads `a` (L66, L82), and the ruling bans
any replacement that encodes the answer. The one question-only predicate that
drops the same draws (§10 of the v2.1 file) tests `det[c1|c2] = 0` and
`det[c1|target] = 0`, which is the verdict computed from the data, so it
encodes the answer too. Without such a predicate, a dependent "yes" draw has
two or more correct certificates and no tool record can pin one. So the old
lanes have no admissible tool record, and their coverage status is `beside`.

The corrected stage is the sibling 32.13 `span_membership_verdict`
([span-membership-verdict.md](span-membership-verdict.md)), which meets B-11
option (a): the question asks yes or no only, so the answer is unique on every
draw and no draw is dropped. The beside records below are design exemplars
(STYLE.md §6.3): each keeps the origin seed, its data and its phrase, asks the
sibling's question, and answers with the sibling's verdict. They never enter
a shard. The lane block is the sibling's form: a `P` / `¬ P` verdict table
with no hypotheses, so exclusivity needs no `refute:` and no `witness:`
(STYLE.md §5.3). The `yes` proof supplies the witness the DSL trace computes,
as computed slots over the question numbers: Cramer's rule when
`det[c1|c2] ≠ 0`, else `(m, 0)` with `m` the ratio of the first nonzero
component of c1 (the sibling's rule). The `no` proof reads the two coordinate
equations and closes by `linarith`.

Seeds: the v2.1 record seeds (2, 3, 4, 315 standard; 1, 31, 303, 342 edge),
and the two dependent "yes" seeds v2 dropped (7 standard, 28 edge), which the
sibling keeps.

```lane
stage: 32.11
lane: stage32_span_membership stage32_span_membership_edge
tool: lean
kind: verdict
bind: ##1=s1..s2 ##2=s3..s4 ##3=s5..s6
verdict: yes => theorem t : ∃ s u : ℚ, s • (![##1] : Fin 2 → ℚ) + u • ![##2] = ![##3] := by
verdict: no => theorem t : ¬ ∃ s u : ℚ, s • (![##1] : Fin 2 → ℚ) + u • ![##2] = ![##3] := by
proof: yes => exact ⟨{= (#q5 * #q4 - #q3 * #q6) / (#q1 * #q4 - #q3 * #q2) if #q1 * #q4 != #q3 * #q2 else (#q5 / #q1 if #q1 != 0 else #q6 / #q2)}, {= (#q1 * #q6 - #q5 * #q2) / (#q1 * #q4 - #q3 * #q2) if #q1 * #q4 != #q3 * #q2 else 0}, by norm_num⟩
proof: no => rintro ⟨s, u, h1⟩
proof: no => have h2 := congrFun h1 0
proof: no => have h3 := congrFun h1 1
proof: no => norm_num at h2 h3
proof: no => linarith
```

```record
stage: 32.11
lane: stage32_span_membership_edge
seed: 1
source: beside
tool: lean
kind: verdict
note: §8 B-11: the sibling 32.13 asks yes or no only; dependent columns, target off the line; the old answer no,det_t=−6 is not the sibling's answer
tokens: 176
---
Given c1 = [−4, −1], c2 = [12, 3], target = [2, 2], is target = s·c1 + u·c2 for some rational s and u? Answer yes or no.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ s u : ℚ, s • (![-4, -1] : Fin 2 → ℚ) + u • ![12, 3] = ![2, 2] := by
  rintro ⟨s, u, h1⟩
  have h2 := congrFun h1 0
  have h3 := congrFun h1 1
  norm_num at h2 h3
  linarith
<|/tool|>
<|A|>no<|/A|><|endoftext|>
```

```record
stage: 32.11
lane: stage32_span_membership
seed: 2
source: beside
tool: lean
kind: verdict
note: §8 B-11: the sibling 32.13 asks yes or no only; dependent columns, target off the line; the old answer no,det_t=15 is not the sibling's answer
tokens: 178
---
Given c1 = [−5, −4], c2 = [15, 12], target = [0, −3], is target = s·c1 + u·c2 for some rational s and u? Answer yes or no.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ s u : ℚ, s • (![-5, -4] : Fin 2 → ℚ) + u • ![15, 12] = ![0, -3] := by
  rintro ⟨s, u, h1⟩
  have h2 := congrFun h1 0
  have h3 := congrFun h1 1
  norm_num at h2 h3
  linarith
<|/tool|>
<|A|>no<|/A|><|endoftext|>
```

```record
stage: 32.11
lane: stage32_span_membership
seed: 3
source: beside
tool: lean
kind: verdict
note: §8 B-11: the sibling 32.13 asks yes or no only; dependent columns, target off the line; the old answer no,det_t=−24 is not the sibling's answer
tokens: 172
---
Given c1 = [4, 2], c2 = [8, 4], target = [4, −4], is target = s·c1 + u·c2 for some rational s and u? Answer yes or no.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ s u : ℚ, s • (![4, 2] : Fin 2 → ℚ) + u • ![8, 4] = ![4, -4] := by
  rintro ⟨s, u, h1⟩
  have h2 := congrFun h1 0
  have h3 := congrFun h1 1
  norm_num at h2 h3
  linarith
<|/tool|>
<|A|>no<|/A|><|endoftext|>
```

```record
stage: 32.11
lane: stage32_span_membership
seed: 4
source: beside
tool: lean
kind: verdict
note: §8 B-11: the sibling 32.13 asks yes or no only; independent columns; the old answer yes,c=(0,1) is not the sibling's answer
tokens: 139
---
Given c1 = [−3, −4], c2 = [−4, −5], target = [−4, −5], is target = s·c1 + u·c2 for some rational s and u? Answer yes or no.
<|tool|>lean
import Mathlib
theorem t : ∃ s u : ℚ, s • (![-3, -4] : Fin 2 → ℚ) + u • ![-4, -5] = ![-4, -5] := by
  exact ⟨0, 1, by norm_num⟩
<|/tool|>
<|A|>yes<|/A|><|endoftext|>
```

```record
stage: 32.11
lane: stage32_span_membership
seed: 7
source: beside
tool: lean
kind: verdict
note: §8 B-11: the sibling 32.13 asks yes or no only; dependent columns, target on the line: the old certificate c=(−1,0) is one of many, which the v2.1 lane dropped at admission by reading the answer (REVIEW-2 B-1)
tokens: 140
---
Given c1 = [−4, 3], c2 = [12, −9], target = [4, −3], is target = s·c1 + u·c2 for some rational s and u? Answer yes or no.
<|tool|>lean
import Mathlib
theorem t : ∃ s u : ℚ, s • (![-4, 3] : Fin 2 → ℚ) + u • ![12, -9] = ![4, -3] := by
  exact ⟨-1, 0, by norm_num⟩
<|/tool|>
<|A|>yes<|/A|><|endoftext|>
```

```record
stage: 32.11
lane: stage32_span_membership_edge
seed: 28
source: beside
tool: lean
kind: verdict
note: §8 B-11: the sibling 32.13 asks yes or no only; dependent columns, target on the line: the old certificate c=(2,0) is one of many, which the v2.1 lane dropped at admission by reading the answer (REVIEW-2 B-1)
tokens: 138
---
Given c1 = [−3, −2], c2 = [6, 4], target = [−6, −4], is target = s·c1 + u·c2 for some rational s and u? Answer yes or no.
<|tool|>lean
import Mathlib
theorem t : ∃ s u : ℚ, s • (![-3, -2] : Fin 2 → ℚ) + u • ![6, 4] = ![-6, -4] := by
  exact ⟨2, 0, by norm_num⟩
<|/tool|>
<|A|>yes<|/A|><|endoftext|>
```

```record
stage: 32.11
lane: stage32_span_membership_edge
seed: 31
source: beside
tool: lean
kind: verdict
note: §8 B-11: the sibling 32.13 asks yes or no only; independent columns; the old answer yes,c=(1,−2) is not the sibling's answer
tokens: 138
---
Given c1 = [5, −5], c2 = [−3, −4], target = [11, 3], is target = s·c1 + u·c2 for some rational s and u? Answer yes or no.
<|tool|>lean
import Mathlib
theorem t : ∃ s u : ℚ, s • (![5, -5] : Fin 2 → ℚ) + u • ![-3, -4] = ![11, 3] := by
  exact ⟨1, -2, by norm_num⟩
<|/tool|>
<|A|>yes<|/A|><|endoftext|>
```

```record
stage: 32.11
lane: stage32_span_membership_edge
seed: 303
source: beside
tool: lean
kind: verdict
note: §8 B-11: the sibling 32.13 asks yes or no only; dependent columns, target off the line; the old answer no,det_t=18 is not the sibling's answer
tokens: 175
---
Given c1 = [−2, −4], c2 = [−2, −4], target = [4, −1], is target = s·c1 + u·c2 for some rational s and u? Answer yes or no.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ s u : ℚ, s • (![-2, -4] : Fin 2 → ℚ) + u • ![-2, -4] = ![4, -1] := by
  rintro ⟨s, u, h1⟩
  have h2 := congrFun h1 0
  have h3 := congrFun h1 1
  norm_num at h2 h3
  linarith
<|/tool|>
<|A|>no<|/A|><|endoftext|>
```

```record
stage: 32.11
lane: stage32_span_membership
seed: 315
source: beside
tool: lean
kind: verdict
note: §8 B-11: the sibling 32.13 asks yes or no only; independent columns; the old answer yes,c=(−2,2) is not the sibling's answer
tokens: 142
---
Given c1 = [4, 5], c2 = [−5, −4], target = [−18, −18], is target = s·c1 + u·c2 for some rational s and u? Answer yes or no.
<|tool|>lean
import Mathlib
theorem t : ∃ s u : ℚ, s • (![4, 5] : Fin 2 → ℚ) + u • ![-5, -4] = ![-18, -18] := by
  exact ⟨-2, 2, by norm_num⟩
<|/tool|>
<|A|>yes<|/A|><|endoftext|>
```

```record
stage: 32.11
lane: stage32_span_membership_edge
seed: 342
source: beside
tool: lean
kind: verdict
note: §8 B-11: the sibling 32.13 asks yes or no only; dependent columns, target off the line; the old answer no,det_t=−36 is not the sibling's answer
tokens: 180
---
Given c1 = [−4, −4], c2 = [−12, −12], target = [−4, 5], is target = s·c1 + u·c2 for some rational s and u? Answer yes or no.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ s u : ℚ, s • (![-4, -4] : Fin 2 → ℚ) + u • ![-12, -12] = ![-4, 5] := by
  rintro ⟨s, u, h1⟩
  have h2 := congrFun h1 0
  have h3 := congrFun h1 1
  norm_num at h2 h3
  linarith
<|/tool|>
<|A|>no<|/A|><|endoftext|>
```

## 6. Contract check

**Python (32.4).** One program for the substage, whatever the lane (pilot
C-7, adopted). The guard tests the quantity the DSL gate line tests
(`cols(A)≠rows(B)`). The question fixes the program. The bind line picks the
program template by the shape of A, which the question writes (10 numbers
for a 2×3 A, 8 for a 2×2 A).

**Beside (32.11).** The old lanes have no admissible record (§5.4). The
beside exemplars follow the sibling's verdict table: the statement is fixed
by the verdict, the verdict is a function of the data, and the `yes` witness
is a computed slot over the question numbers with one rule per branch.

**Lean (32.8).** The statement is fixed by the verdict (det A ≠ 0 or = 0),
which is a function of the question's data; each verdict has one proof text.

**Lean (32.5).** The statement is fixed by the verdict, and the verdict is a
function of the question's data, the same decision the DSL trace's `gate:`
line makes and the guess encodes. The proof text is fixed per verdict. Nothing
else is chosen.

Hidden choices found:

1. 32.11 dependent "yes": the coefficients are not unique (REVIEW-1 B-2). The
   generator fixes them by the convention `u=0`, which the question never
   states. v2.1 dropped those draws with a predicate that read the answer;
   REVIEW-2 B-1 bans it, so both lanes are `beside` (B-11, §5.4).
2. B-2: in 32.4 and 32.5 the words `Edge case —` and `Degenerate … :` appear
   only in reject instances. `exclude:`.
3. B-1: `Solve this matrix Multiplication. Values: A=…, B=…` does not say AB
   or BA; in the edge lane BA is defined (2×2 times 2×3). `exclude:`.
4. B-7: 32.8's `q_core` differs by lane, so the wording decides the verdict.
   `exclude:` on every template that carries it.

Template groups (STYLE.md §6.1): each substage of this file is one group of two
lanes with one tool. No group mixes a tool lane with a `none` or `beside` lane.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies. If the bank grows, exclude: "in
one line" or "with a single expression", "raise an error if it fails" and "use
try/except" (the program tests the condition and prints the verdict), and for
Lean "prove that A is invertible" or "prove the system has a unique solution"
(they presuppose the verdict).

## 8. Beside-stage requirements

Band-wide B-1 to B-5, B-12 and B-13 are in [the main file](linear-algebra-1.md#8-beside-stage-requirements).
Specific to this family:

| id | requirement for the sibling stage | blocks the tool record? | evidence |
|---|---|---|---|
| B-6 | 32.5's reject verdicts are not the whole edge lane: the edge lane draws det=0 always (`:264`, `:310`) and the standard lane never does, so together with B-2 the lane (the verdict class) is visible in the wording. | No beyond B-2 (the data decide the verdict; the model must compute det). | code |
| B-7 | 32.8 uses one `q_core` for both lanes. Today the singular lane returns `Compute the inverse A⁻¹.` (`:498`) and the invertible lane `Compute the inverse A⁻¹ of the 2×2 matrix.` (`:535`). | Yes, in every template that carries `q_core`, in both lanes: `exclude: search('Compute the inverse', q)`. The only admitted template is `Solve this matrix Inverses. Values:` (B-1), which drops `q_core` and names the target by its subject. Admitted volume: 36 invertible and 12 singular draws in seeds 1-400 (12% of the substage). | Seeds 1-400: every non-B-1 singular question carries the short form (63/63); every non-B-1 invertible question carries the long form (289/289). |
| B-11 | 32.11's question fixes a unique answer. Either (a) it asks yes/no only (the certificate leaves the answer), or (b) it states the certificate and its convention: the coefficients `(s, u)` with `u = 0` when c2 is a multiple of c1, or `det_t = det[c1\|target]`. Today the question says only "Decide whether target is in span(c1,c2)", and in a dependent "yes" instance every `(s, u)` with `s·c1 + u·c2 = target` is a correct certificate (REVIEW-1 B-2). The sibling's answer uses §3.1 notation (B-13), for example `yes, c = (−3, 0)`. | Yes, for the whole lane since v2.2: v2.1 dropped the dependent "yes" draws (95/325 standard, 13/75 edge) with a `degenerate:` predicate that read the answer, which REVIEW-2 B-1 bans, and any question-only predicate that drops the same draws computes the verdict. Both lanes are `beside`; the sibling is 32.13 ([span-membership-verdict.md](span-membership-verdict.md)). | Seed 15: `c1=[−3,−2], c2=[9,6], target=[9,6]` answers `yes,c=(−3,0)`; `(0,1)` is equally valid. Seed 29: `c1=[−1,−4], c2=[−1,−4]` answers `yes,c=(−1,0)`; `(0,−1)` is equally valid. |

## 9. Conventions

The pilot's C-14 to C-18 are resolved in [STYLE.md Appendix A.3](../STYLE.md#a3-bands-31)
(C-14, C-15, C-16, C-18 adopted; C-17 rejected). C-15 (`solve(..., dict=True)`)
has no record: 32.5 is Lean. Family-specific conventions beyond STYLE.md:

- **F-5. Value-or-reject print.** `print(<value> if <definition holds> else '<reject label>')`:
  the value branch first, the predicate the definition the DSL gate tests
  (`A.cols == B.rows`, `A.det() != 0`). Reason: STYLE.md §4.4 puts the positive
  branch first and never negates the predicate. `!= 0` is the definition of
  "invertible" (det nonzero), not a negated predicate. Rejected:
  `'rejected:…' if A.cols != B.rows else A * B` (negated predicate, reject
  first).
- **F-6. One statement per verdict of a 2×2 system** (§5.2 table). Reason:
  a set-builder hole cannot be read as a value, so the two reject verdicts are
  verdict records whose statement is the pinned set equation. Rejected:
  `S.Nonempty` or `∃ x y, E1 ∧ E2` for nonunique (true for a unique system too,
  so it does not state the verdict); `S.Infinite` (states it, but needs a
  parametrization the DSL never computes).
- **F-7. Inverse and singular matrix (v2.1).** Value `A * B = 1`, label
  `¬ IsUnit A`, in one `value verdict` block (§2, §5.3). Rejected: `A⁻¹ = B`
  (at a singular A, `A⁻¹ = 0` is true, so the value outcome is not exclusive
  of the label); `¬ ∃ B, A * B = 1` for the label (33 tokens longer, same
  meaning); `A⁻¹ = 0` (junk value, STYLE.md §5.4); `A.det = 0` with a `read:`
  to the label (a statement about det, one step from the question's
  property).
- **F-8. 32.11 names and output.** `M` for `[c1|c2]`, `det_t` from the DSL
  label; c2 inline (read once); the print is a flat tuple, `*M.solve(target)`
  for the unique coefficients. Rejected: `('yes', M.solve(target))` (the
  `Matrix` repr spans several lines: the linter reads it as three printed
  lines), `tuple(M.solve(target))` (a conversion call where a tuple display is
  enough), `sympy.Matrix([[c1₀, c2₀], [c1₁, c2₁]])` for M (breaks question
  order).
- **F-13. 32.5 proofs.** Unique: `ext ⟨x, y⟩`, `simp only [Set.mem_setOf_eq,
  Set.mem_singleton_iff, Prod.mk.injEq]`, then one line for both directions,
  `constructor <;> intro h1 <;> constructor <;> linarith [h1.1, h1.2]` (the
  lane's one `hints:` template). Nonunique: `ext ⟨x, y⟩`,
  `exact and_iff_left_of_imp fun h1 => by linarith`. Inconsistent:
  `ext ⟨x, y⟩`, `exact iff_false_intro fun ⟨h1, h2⟩ => by linarith`. Rejected:
  the v1 proofs (two bullets, `subst`, 23-37 tokens longer, §5 table);
  `Set.eq_empty_of_forall_notMem fun (p : ℚ × ℚ) ⟨h1, h2⟩ => by linarith`
  (checks, but a second form for the inconsistent verdict next to the `ext`
  form of the other two).

## 10. Open questions for the maintainer

1. **32.8 admitted volume.** Only the `Solve this` template is admissible
   (B-7), so 88% of 32.8 draws have no tool variant until the sibling stage
   exists. Accept, or build the B-7 sibling first? Since REVIEW-2 M-14 the
   question is also a lint gate: the `exclude:` rejects 352/400 draws, more
   than half, so L66 fails until a maintainer ruling in STYLE §0 names L66 and
   32.8 and the coverage note cites it. The note states the count; no ruling
   is cited, because none exists.
2. **32.11 and P2. Closed by REVIEW-2 B-1 (2026-09-26):** no predicate
   reads `a`, and the orchestrator's ruling makes both 32.11 lanes `beside`
   rather than admit a predicate that encodes the answer (§5.4). The v2.1
   text follows for the record. The v2.1 `degenerate:` predicate read the
   answer (`search('^yes', a)`). Measured
   over seeds 1-400, two predicates that read only the question:
   - drop every draw with dependent columns (yes or no): it matches
     `det[c1|c2] = 0` on 400/400 draws, and drops 257/325 standard (162 "no",
     95 "yes") and 58/75 edge (45 "no", 13 "yes") draws. The 85 kept draws
     (68 + 17) are all independent, so all answer "yes": the verdict becomes
     a constant and the lane keeps only its coefficient pairs. Not
     recommended.
   - drop dependent columns with `det[c1|target] = 0`, both tests on `n` and
     the signs by `search` (the target is in the question, so this is the
     same condition as "dependent yes"): it equals the current predicate on
     400/400 draws (95 + 13 dropped, no answer lost):
     `n[-6] * n[-3] == n[-5] * n[-4] and (n[-6] * n[-3] == 0 or (search('c1=[[]−', q) != search('c2=[[]−?[0-9]+,−', q)) == (search('c1=[[]−?[0-9]+,−', q) != search('c2=[[]−', q))) and n[-6] * n[-1] == n[-5] * n[-2] and (n[-6] * n[-1] == 0 or (search('c1=[[]−', q) != search('target=[[]−?[0-9]+,−', q)) == (search('c1=[[]−?[0-9]+,−', q) != search('target=[[]−', q)))`.
   The ruling rejects this second predicate too: it computes the verdict
   from the data, so it encodes the answer.

## 11. Not verified

- Lint run, v2.2, 2026-09-26 (W-LA), with Lean on the 3070:
  `OMP_NUM_THREADS=1 flock /tmp/olympiad-phaseB-local.lock ./.venv/bin/python scripts/trace_design/lint_records.py band-32-linear-algebra/linear-algebra-1.md band-32-linear-algebra/linear-algebra-1-rank.md band-32-linear-algebra/linear-algebra-1-decision-lanes.md --jobs 1`
  printed `SUMMARY FAIL (v2 rules): admissible records 87 (87 pass, 0 fail;
  python 12/12, lean 75/75), beside design exemplars (NOT admissible) 10/10,
  controls 0/0, violations 1`, exit 1. It kernel-checked 186 Lean bodies with
  their `u`, exclusivity and hole-type theorems, and 719 L86 probes (one
  emitted record per outcome, bind line and question template). The one
  violation is L66 on 32.8: `exclude: search('Compute the inverse', q)`
  rejects 352/400 draws, and REVIEW-2 M-14 needs a maintainer ruling in STYLE §0
  for that. None exists; S22 escalates it (decision-lanes §10 item 1). The
  v2.1 runs below are history.
- Lint run, the gate for the three band-32 files, v2.1, 2026-09-26 (W2E):
  `OMP_NUM_THREADS=1 flock /tmp/olympiad-phaseB-local.lock ./.venv/bin/python scripts/trace_design/lint_records.py --jobs 2 --no-cache`
  on the three files together printed `SUMMARY PASS (v2 rules): admissible
  records 95 (95 pass, 0 fail; python 20/20, lean 75/75), beside design
  exemplars (NOT admissible) 0/0, controls 0/0, violations 0`, exit 0. The run
  kernel-checks every Lean body, every `u` theorem and every `refute:` theorem
  on the 3070, and runs every program twice. What it proves is the records; it
  does not prove the claims marked unverified below.
- 32.8 (v2.1, Lean): both body forms were kernel-checked on all 48 admitted
  draws of seeds 1-400 (36 invertible, 12 singular) in two probe files on the
  3070, no error, no warning, clean axioms. The `u` and `refute:` theorems ran
  on the 6 records only.
- 32.5 (v2.1): the new `refute:` texts (both labels at value records, the
  value outcome at label records) ran on the 11 records only (4 value, 3
  nonunique, 4 inconsistent), not on every admitted draw.
- 32.5 v2 proofs and the v2 `refute:` lines were checked on this file's records
  (7 edge records: 4 inconsistent, 3 nonunique) and on three hand-made systems,
  not on every admitted draw. No nonunique record has `-` between the terms of
  E1; that case of the `refute:` helper was checked on a hand-made system only
  (`-1 * x - 2 * y = 4`, the pair of it and its triple).
- A mutation run (a copy of this file in scratch) confirmed that the linter
  runs both checks: a wrong `u` proof in 32.5 failed L57 on all four standard
  records, and a `refute:` tactic that cannot work failed L56 on the
  inconsistent record it ran against.
- 32.11 (v2.2): the beside exemplars were kernel-checked (10 records, both
  verdicts, both witness branches). They are not admissible data, and no
  L84/L86 check runs on a `beside` lane. The sibling 32.13 file is still in
  v2.1 form (another owner) and was not linted here.
- 32.5 (v2.2): the statement now writes each y term as `+ <signed
  coefficient> * y` (bound by `cN`), because `@k` binds only inside `$…$`
  spans. The worst-case token counts are unchanged (202 standard, 177 edge,
  re-measured over the admitted draws of seeds 1-400).
- 32.4 (v2.2): `admission admit --stages 32.4 --tools python` over seeds
  1-400 gave 339 admitted and 61 `template_excluded`, with no
  `guess_unreadable` or `ungrounded` reject (the EMT report came from the
  single `bind: alt=1` line, which filled a 2×3 A into the 2×2 program).
- Everything in the main file's §11 applies here too.
