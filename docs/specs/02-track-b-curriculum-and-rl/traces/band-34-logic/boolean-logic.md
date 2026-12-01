# Trace family: propositional logic (band 34)

Status: PILOT (2026-09-29, H4). One substage of this module is built: 34.3
(implication variants). The other eleven substages are `none` until a later
pass builds them; §0 says which of them the formula slot reaches. Lint
result in §10.

Op lanes: migrated (Spec 03 T-503, W-R2, 2026-10-05). The one Python lane,
34.3, is an op lane (STYLE §8.5): `formula_equiv(f1, f2)` in
`tool_records/ops/discrete.py`, which writes the program the template lane
wrote. maintainer ruling R-2 (2026-10-05, "one answer, not 2") lifted R1 for the
34.3 builder (`boolean_logic.py` `_b_equiv_implication`): the question now
states what the answer holds and the row order, and the variant name no
longer decides the verdict (§8, D-40). The lane is admitted to the pool.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract:
[STYLE.md](../STYLE.md) v2.7. Author: H4 (2026-09-29). Measured at the
working tree, SmolLM2-135M tokenizer, difficulty 1.0.

A **trace family** is a set of substages whose tool record has the same
shape up to parameters. One family, one file.

## 1. Substages covered

Generator module: `src/olympiad_data/generators/boolean_logic.py`
(`dump_lanes.py --list-module boolean_logic.py`: 34.1 to 34.12). Every
substage registers one generator with one lane.

| id | lane | question |
|---|---|---|
| 34.1 | `truth_table_evaluation` | evaluate a formula on its truth table |
| 34.2, 34.4, 34.5, 34.10 | `de_morgan_nnf`, `cnf_conversion`, `dnf_conversion`, `circuit_equivalence` | "is ψ equivalent to φ" over one shared lane (`_equivalence_lane`) |
| 34.3 | `implication_variants` | "Is ψ equivalent to φ (φ≡ψ)? ψ is proposed as the V of φ.", V one of converse, inverse, contrapositive, material, then what the answer holds and the row order (R-2) |
| 34.6, 34.7, 34.11, 34.12 | classification, simplification, SAT, proof assembly | other questions over formulas |
| 34.8, 34.9 | `finite_quantifiers`, `quantifier_negation` | quantifiers over a finite domain (no `φ=` formula) |

## 0. Status and the tool decision

Band 34 is in bands 31-84: Lean when the lane passes the probe, else Python
(STYLE.md §6.1). The 34.3 question states two formulas over P and Q in the
generator's notation (`!`, `&`, `|`, `^`, `->`, `<->`) and asks whether they
are equivalent. The answer is `equivalent,trues=N` (N = rows where φ holds)
or `not_equivalent,mismatches=M,wit=P=p,Q=q` (the first mismatching row in
the order PQ=00, 01, 10, 11). Since R-2 the question says so: "If they are
equivalent, give the number of rows where φ is true; if not, give the number
of rows where they differ and the first of them, with rows ordered by P,
then Q, false before true." The order is in words, so the question states
no number (§9).

**R-2 (the maintainer, 2026-10-05).** The variant name is a claim about ψ ("ψ is
proposed as the converse of φ"). ψ is one of the four forms of φ = (h->c):
the claimed form when it gives the drawn verdict, else a form of the other
class (contrapositive and material are equivalent to φ, converse and inverse
are not). The verdict is drawn at one half, and the count the answer holds
is drawn first (true rows 1-3, mismatching rows 2-4), so no answer takes
more than a fifth of the draws. A draw whose φ or ψ has a constant
subformula, or whose φ does not use both P and Q, is redrawn.

**Python.** No slot of STYLE v2.6 binds a formula: a formula has no numbers
for `#k`, no `$…$` letters for `%k`, and no bracket structure for `&k`. The
formula slot `~k` of STYLE v2.7 (§8.4.2) binds the N-th formula the question
states (`fN`) and fills its Python expression (`!` → `not`, `&` → `and`,
`|` → `or`, `^` → `!=`, `->` → `<=`, `<->` → `==`). One template then serves
every formula, and the program computes the truth table of both formulas
over the four rows, which is the question's operation. `->` prints as `<=`
(the conditional on truth values 0 and 1) and not as `not a or b`: a
material question states `!a|b` beside `a->b`, and one print for both would
make the program compare a formula with itself (93 of 400 draws).

**Not Lean.** No Lean slot binds a formula either, and `~k` is refused in a
Lean block (L82). One Lean signature per formula shape is not possible:
the 400 draws hold 357 distinct pairs of formula shapes (variables
abstracted; H4, before R-2). A Lean statement of the answer also has to
state the row order, which the question now gives in words.

**Op lane (Spec 03).** Since T-503 the lane block names the op,
`formula_equiv(f1, f2)`; the op table owns the program (one emitter, the
truth table over `itertools.product`; `sympy.logic` is dropped in the API
manifest). The op runs over the letters the formulas write, which since R-2
are always P and Q (DESIGN-GUIDE N-74).

**Not the sympy logic API.** `sympy.logic` (`Implies`, `Equivalent`,
`satisfiable`, `simplify_logic`, `to_cnf`) is DROPPED in the API manifest
(`configs/api_surface/manifest.yaml`, D-TOPIC). `itertools.product` is kept.

**Carries over.** The formula reader finds the formulas of 34.1-34.7 and
34.10-34.12 (all 20 draws of each, seeds 1-20) and of no other stage of the
curriculum (1305 substages, 27,140 draws). Those stages need their own
program templates (their answers differ); the slot is ready for them. 34.8
and 34.9 state no `φ=` formula.

## 2. Tool

`python` for 34.3. No Lean block (§0).

```coverage
module: boolean_logic.py
stage | lane | tool | status | note
34.1 | truth_table_evaluation | python | none | not built in the H4 pilot; the formula slot reads its formulas (§0)
34.2 | de_morgan_nnf | python | none | not built in the H4 pilot; the formula slot reads its formulas (§0)
34.3 | implication_variants | python | record | op lane `formula_equiv(f1, f2)` (Spec 03 T-503); the question states the row order and what the answer holds (R-2, §0); the unasked "Decide this" template is excluded (§8 B-3)
34.4 | cnf_conversion | python | none | not built in the H4 pilot; the formula slot reads its formulas (§0)
34.5 | dnf_conversion | python | none | not built in the H4 pilot; the formula slot reads its formulas (§0)
34.6 | logic_classification | python | none | not built in the H4 pilot; the formula slot reads its formulas (§0)
34.7 | boolean_simplification | python | none | not built in the H4 pilot; the formula slot reads its formulas (§0)
34.8 | finite_quantifiers | python | none | not built in the H4 pilot; no `φ=` formula (§0)
34.9 | quantifier_negation | python | none | not built in the H4 pilot; no `φ=` formula (§0)
34.10 | circuit_equivalence | python | none | not built in the H4 pilot; the formula slot reads its formulas (§0)
34.11 | sat_unsat | python | none | not built in the H4 pilot; the formula slot reads its formulas (§0)
34.12 | logic_proof_assembly | python | none | not built in the H4 pilot; the formula slot reads its formulas (§0)
```

Counts: 12 rows; 1 `record`, 0 `beside`, 11 `none`.

## 3. Current DSL record

34.3, seed 1 (`sample_stage.py`, the training path, after R-2):

```text
Is ψ equivalent to φ (φ≡ψ)? ψ is proposed as the contrapositive of φ. If they are equivalent, give the number of rows where φ is true; if not, give the number of rows where they differ and the first of them, with rows ordered by P, then Q, false before true. Data: φ=((Q^P)->((!Q&P)^!Q)), ψ=(!((!Q&P)^!Q)->!(Q^P)).
<|S|>
<|0|> given: φ=((Q^P)->((!Q&P)^!Q)), ψ=(!((!Q&P)^!Q)->!(Q^P))
<|1|> goal: φ≡ψ?
<|2|> route: implication_variant
<|3|> eval: PQ=00 → φ=1, ψ=1
<|4|> eval: PQ=01 → φ=0, ψ=0
<|5|> eval: PQ=10 → φ=0, ψ=0
<|6|> eval: PQ=11 → φ=1, ψ=1
<|7|> check: agree=4/4,trues=2 ✓
<|8|> answer: equivalent,trues=2
<|/S|>
<|A|>
equivalent,trues=2
<|/A|>
```

The tool program computes the same four rows.

## 5. Lane blocks and records

### 34.3 implication variants

The op `formula_equiv(f1, f2)` writes the program: `rows` holds, for each
assignment of P and Q in the row order the question states, the assignment
and the values of φ and ψ. `mismatches` is the assignments where they
differ. The print is the verdict with the count of true rows when there is
no mismatch, else the verdict, the count of mismatches and the first one.
The variables P and Q take 0 and 1, the values the DSL answer prints.

Largest admitted record of seeds 1-400: seed 255, 300 tokens

```lane
stage: 34.3
lane: implication_variants
tool: python
type: record
read: equivalent,trues=$0 => ('equivalent', $0)
read: not_equivalent,mismatches=$0,wit=P=$1,Q=$2 => ('not_equivalent', $0, ($1, $2))
exclude: search('^Decide this', q)
op: formula_equiv(f1, f2)
```

Records: seeds 1, 3, 4, 5, 17, 35, 255. Seed 1 claims the contrapositive and is
one (equivalent); seed 3 claims the converse of an equivalent ψ (the claim
is false); seed 4 claims the contrapositive of a ψ that is not equivalent;
seeds 5, 17 and 35 are not equivalent with 4, 3 and 2 mismatching rows; seed 255 is the largest record.

```record
stage: 34.3
lane: implication_variants
seed: 1
source: sampler
tool: python
kind: value
tokens: 255
---
Is ψ equivalent to φ (φ≡ψ)? ψ is proposed as the contrapositive of φ. If they are equivalent, give the number of rows where φ is true; if not, give the number of rows where they differ and the first of them, with rows ordered by P, then Q, false before true. Data: φ=((Q^P)->((!Q&P)^!Q)), ψ=(!((!Q&P)^!Q)->!(Q^P)).
<|tool|>python
import itertools
rows = [((P, Q), (Q != P) <= ((not Q and P) != (not Q)), (not ((not Q and P) != (not Q))) <= (not (Q != P))) for P, Q in itertools.product((0, 1), repeat=2)]
mismatches = [w for w, a, b in rows if a != b]
print(('equivalent', sum(a for w, a, b in rows)) if mismatches == [] else ('not_equivalent', len(mismatches), mismatches[0]))
<|/tool|>
<|A|>equivalent,trues=2<|/A|><|endoftext|>
```

```record
stage: 34.3
lane: implication_variants
seed: 3
source: sampler
tool: python
kind: value
tokens: 232
---
Is ψ equivalent to φ (φ≡ψ)? ψ is proposed as the converse of φ. If they are equivalent, give the number of rows where φ is true; if not, give the number of rows where they differ and the first of them, with rows ordered by P, then Q, false before true. Use the stated data: φ=((!P^!Q)->P), ψ=(!(!P^!Q)|P).
<|tool|>python
import itertools
rows = [((P, Q), ((not P) != (not Q)) <= P, not ((not P) != (not Q)) or P) for P, Q in itertools.product((0, 1), repeat=2)]
mismatches = [w for w, a, b in rows if a != b]
print(('equivalent', sum(a for w, a, b in rows)) if mismatches == [] else ('not_equivalent', len(mismatches), mismatches[0]))
<|/tool|>
<|A|>equivalent,trues=3<|/A|><|endoftext|>
```

```record
stage: 34.3
lane: implication_variants
seed: 4
source: sampler
tool: python
kind: value
tokens: 236
---
Task (implication variants): Is ψ equivalent to φ (φ≡ψ)? ψ is proposed as the contrapositive of φ. If they are equivalent, give the number of rows where φ is true; if not, give the number of rows where they differ and the first of them, with rows ordered by P, then Q, false before true. Setup: φ=(!Q->!P), ψ=(!!Q->!!P).
<|tool|>python
import itertools
rows = [((P, Q), (not Q) <= (not P), (not not Q) <= (not not P)) for P, Q in itertools.product((0, 1), repeat=2)]
mismatches = [w for w, a, b in rows if a != b]
print(('equivalent', sum(a for w, a, b in rows)) if mismatches == [] else ('not_equivalent', len(mismatches), mismatches[0]))
<|/tool|>
<|A|>not_equivalent,mismatches=2,wit=P=0,Q=1<|/A|><|endoftext|>
```

```record
stage: 34.3
lane: implication_variants
seed: 5
source: sampler
tool: python
kind: value
tokens: 266
---
Certify exactly. Is ψ equivalent to φ (φ≡ψ)? ψ is proposed as the inverse of φ. If they are equivalent, give the number of rows where φ is true; if not, give the number of rows where they differ and the first of them, with rows ordered by P, then Q, false before true. Inputs: φ=(!Q->(!Q->(Q&!P))), ψ=(!!Q->!(!Q->(Q&!P))).
<|tool|>python
import itertools
rows = [((P, Q), (not Q) <= ((not Q) <= (Q and not P)), (not not Q) <= (not ((not Q) <= (Q and not P)))) for P, Q in itertools.product((0, 1), repeat=2)]
mismatches = [w for w, a, b in rows if a != b]
print(('equivalent', sum(a for w, a, b in rows)) if mismatches == [] else ('not_equivalent', len(mismatches), mismatches[0]))
<|/tool|>
<|A|>not_equivalent,mismatches=4,wit=P=0,Q=0<|/A|><|endoftext|>
```

```record
stage: 34.3
lane: implication_variants
seed: 17
source: sampler
tool: python
kind: value
tokens: 288
---
Is ψ equivalent to φ (φ≡ψ)? ψ is proposed as the inverse of φ. If they are equivalent, give the number of rows where φ is true; if not, give the number of rows where they differ and the first of them, with rows ordered by P, then Q, false before true. Here φ=((!P&!Q)->((!Q&P)^(!Q->P))), ψ=(!(!P&!Q)->!((!Q&P)^(!Q->P))).
<|tool|>python
import itertools
rows = [((P, Q), (not P and not Q) <= ((not Q and P) != ((not Q) <= P)), (not (not P and not Q)) <= (not ((not Q and P) != ((not Q) <= P)))) for P, Q in itertools.product((0, 1), repeat=2)]
mismatches = [w for w, a, b in rows if a != b]
print(('equivalent', sum(a for w, a, b in rows)) if mismatches == [] else ('not_equivalent', len(mismatches), mismatches[0]))
<|/tool|>
<|A|>not_equivalent,mismatches=3,wit=P=0,Q=0<|/A|><|endoftext|>
```

```record
stage: 34.3
lane: implication_variants
seed: 35
source: sampler
tool: python
kind: value
tokens: 227
---
Is ψ equivalent to φ (φ≡ψ)? ψ is proposed as the converse of φ. If they are equivalent, give the number of rows where φ is true; if not, give the number of rows where they differ and the first of them, with rows ordered by P, then Q, false before true. Data: φ=((Q^P)->P), ψ=(P->(Q^P)).
<|tool|>python
import itertools
rows = [((P, Q), (Q != P) <= P, P <= (Q != P)) for P, Q in itertools.product((0, 1), repeat=2)]
mismatches = [w for w, a, b in rows if a != b]
print(('equivalent', sum(a for w, a, b in rows)) if mismatches == [] else ('not_equivalent', len(mismatches), mismatches[0]))
<|/tool|>
<|A|>not_equivalent,mismatches=2,wit=P=0,Q=1<|/A|><|endoftext|>
```

```record
stage: 34.3
lane: implication_variants
seed: 255
source: sampler
tool: python
kind: value
tokens: 300
---
Degenerate implication variants: Is ψ equivalent to φ (φ≡ψ)? ψ is proposed as the contrapositive of φ. If they are equivalent, give the number of rows where φ is true; if not, give the number of rows where they differ and the first of them, with rows ordered by P, then Q, false before true. Data: φ=((!P^Q)->((P->Q)->(!Q^!P))), ψ=(!(!P^Q)->!((P->Q)->(!Q^!P))).
<|tool|>python
import itertools
rows = [((P, Q), ((not P) != Q) <= ((P <= Q) <= ((not Q) != (not P))), (not ((not P) != Q)) <= (not ((P <= Q) <= ((not Q) != (not P))))) for P, Q in itertools.product((0, 1), repeat=2)]
mismatches = [w for w, a, b in rows if a != b]
print(('equivalent', sum(a for w, a, b in rows)) if mismatches == [] else ('not_equivalent', len(mismatches), mismatches[0]))
<|/tool|>
<|A|>not_equivalent,mismatches=4,wit=P=0,Q=0<|/A|><|endoftext|>
```

## 8. Beside-stage requirements

Requirements found by H4 (2026-09-29) for a corrected sibling stage. maintainer
ruling R-2 (2026-10-05) lifted R1 for the 34.3 builder, so the generator
itself is corrected (D-40) and no sibling is needed. Status per row after
R-2, measured over seeds 1-400 on the training path
(`ignored/spec03/w-r2/measure.py`):

| id | lane | requirement | status after R-2 | evidence (before -> after) |
|---|---|---|---|---|
| B-1 | 34.3 | The question asks for what the answer holds. | FIXED: the question asks for the true-row count or the mismatch count and the first mismatching row | every template |
| B-2 | 34.3 | The question states which witness to report. | FIXED: "the first of them, with rows ordered by P, then Q, false before true" | draws with 2 or more mismatching rows and no stated order: 138 -> 0 on the templates that ask (the 20 left are the "Decide this" frame, B-3) |
| B-3 | 34.3 | Every template asks the question. | OPEN: "Decide this implication variants. Values: φ=…, ψ=…." is a template of the shared `_spin` (not the builder), so R-2 does not reach it; the lane excludes it (38 of 400 draws) | `boolean_logic.py` `_spin`; proposed patch `ignored/spec03/w-r2/needs/01-decide-frame.md` |
| B-4 | 34.3 | The verdict is not a function of the variant name. | FIXED: the name is a claim; the verdict is near one half for every claimed name | verdict guessed from the name: 388/400 -> 198/362 named draws (class prior 188/362) |
| B-5 | 34.3 | The question does not answer its own first clause. | FIXED: the question asks only the equivalence; the name is a claim the answer does not hold | every template |
| B-6 | 34.3 | The formulas are not constant. | FIXED: a draw whose φ or ψ has a constant subformula, a connective with one operand written twice (`(Q&Q)`), or a one-letter φ is redrawn | φ constant 147 -> 0; any constant subformula of φ or ψ, or a one-letter φ, 256 -> 0; idempotent connective 71 of 359 admitted rows (first R-2 build) -> 0 of 1000 draws |
| B-7 | 34.3 | The edge frame does not mislabel the draw. | OPEN: the shared `_spin` frame "Degenerate {subject}: …" (9 of 362 admitted rows, seed 255) calls a draw degenerate that the builder now proves is not | `ignored/spec03/w-r2/needs/01-decide-frame.md` |

## 9. Wording numbers

None. The question states no number: the row order is in words.

## 10. Lint

`OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= PYTHONPATH=src flock /tmp/olympiad-phaseB-local.lock ./.venv/bin/python scripts/trace_design/lint_records.py --jobs 2 docs/specs/02-track-b-curriculum-and-rl/traces/band-34-logic/boolean-logic.md` (2026-10-06, W-R2; one run over the band-34 and band-38 family files together, so SUMMARY counts both and the per-file line is this file):

```text
SUMMARY PASS (v2 rules): admissible records 15 (15 pass, 0 fail; python 15/15, lean 0/0), beside design exemplars (NOT admissible) 0/0, controls 0/0, violations 0
  band-34-logic/boolean-logic.md: python 7/7 pass, lean 0/0 pass, beside exemplars 0/0 pass, controls 0/0 pass
  34.3 implication_variants template_excluded `search('^Decide this', q)`: 38/400 draws rejected
```

Admission over seeds 1-400: 362 admitted, 38 `template_excluded` (the "Decide this" frame, B-3), 0 collisions, exemplars 7 match, 0 mismatch (194f8b3 plus this change, run with `--seeds 1-400 --tools python --workers 2`).

## 11. Not verified

- STYLE v2.7 (the formula slot) is H4's design and is not ruled by the maintainer.
- The formula slot is not used by any other band-34 lane yet; 34.1-34.7 and
  34.10-34.12 are `none` rows. The reader finds their formulas, but no
  program for them was written or run.
- `->` prints as `<=`. A reader who does not know the idiom sees a
  comparison; whether a 135M model learns the idiom from this lane is not
  measured.
- The claimed name is false on about half of the draws by design (R-2). No
  training run has measured whether the model learns to check ψ's form
  rather than trust the name.
- No training run has used these records.
