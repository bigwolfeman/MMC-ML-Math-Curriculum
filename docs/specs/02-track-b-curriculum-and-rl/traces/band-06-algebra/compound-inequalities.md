# Trace family: algebra.compound_inequalities (band 6)

Status: written to [STYLE.md](../STYLE.md) v2.2 (2026-09-27, lane leaf L6A). `lint_records.py --jobs 2` over the seven L6A band-6 files and quadratic.md: SUMMARY PASS (v2 rules), 126 admissible records pass, 49 beside exemplars pass, 0 violations (2026-09-27).

Op lanes: migrated (Spec 03 T-602, W-56, 2026-10-01). Every Python lane block states `op:` lines (STYLE §8.5) or `why-raw:`; a program quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: L6A (bands 2-6 wave, band 6 part A). Date: 2026-09-27. Measured at `592f5fc`, SmolLM2-135M tokenizer, difficulty 1.0, seeds 1-400 (held-out 401-1200).

A **trace family** is a set of substages whose tool record has the same shape up
to parameters. One family, one file. Every record, program and admission
predicate in this file is checked by `lint_records.py`.

This family answers with **a solution set**: an interval (6.12.4, `and`) or a union of two half-lines (6.12.5, `or`). The program binds the middle expression to `u` and prints the sympy set of the compound relation; see §9 for the printed form.

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 6.12.4 | Compound inequality, and | `compound_ineq_and` (algebra/compound_inequalities.py:63) | `a < mx + b < c` |
| 6.12.5 | Compound inequality, or | `compound_ineq_or` (algebra/compound_inequalities.py:188) | `mx + b < c or mx + b > d` |

6.12.4 and 6.12.5 register one generator each. Other band-6 substages register diversity generators after their main one; training draws every generator a substage registers, and so do the tool path, the linter and admission (STYLE.md §6.5, since 2026-09-28). Until 2026-09-27 the tool path drew only the first registered name, and this paragraph said so; that was a tool bug. The diversity lanes of 6.9.1-6.12.3 are covered in those substages' own files.

Coverage (every lane of every generator the substage registers, over seeds 1-400, STYLE.md §6.5; here one generator each):

```coverage
module: algebra/compound_inequalities.py
stage | lane | tool | status | note
6.12.4 | compound_ineq_and | python | record | ASCII `-` in questions (§8 B-2)
6.12.5 | compound_ineq_or | python | record | degenerate: bare variable, the answer is the question, 4/400 draws of seeds 1-400 (4/800 of 401-1200) (§8 B-1); ASCII `-` in questions (§8 B-2)
```

## 2. Tool

`python` for every lane. Band 6 is in bands 0-8, where STYLE.md §6.1 fixes Python.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 6.12.5 --seeds 1`:

```text
===== seed 1  tokens 117  answer 'y < −1 or y > 9'
Find the root of $3y − 5 < −8 or 3y − 5 > 22$?
<|S|>
<|0|> $3y − 5 < −8$
<|1|> $3y < −3$
<|2|> $y < −1$
<|3|> $3y − 5 > 22$
<|4|> $3y > 27$
<|5|> $y > 9$
<|6|> $y < −1 or y > 9$
<|/S|>
<|A|>
y < −1 or y > 9
<|/A|>
```

## 4. Instance and IR

```text
facts:     m, b of the middle expression and the two bounds (int)
relations: lo < mx + b < hi, or mx + b < lo or mx + b > hi
query:     the solution set
answer_type: interval (6.12.4), union (6.12.5)
```

Comparator types `tuple` and `list` with the interval convention of §9. Values at compound_inequalities.py:63-300.

**Sweep.** A scratch harness (`/tmp/claude-1000/-mnt-sda1-Projects-00NN-Olympiad-AI/7fe67a2a-6ddd-4ca6-ae5d-5b1f701ca499/scratchpad/l6a/gen.py`, not committed) parsed every lane block below with `lane_spec.parse_lane`, applied its predicates to every draw of seeds 1-1200, filled every kept draw with `lane_spec.fill_python`, emitted it with `tool_records.emit.emit`, ran the body, and compared the output with the guess through `tool_records.comparator`. Result: 2 lane blocks over 2 record lanes, 2400 draws, 8 dropped by a predicate, 2392 filled, emitted, run and compared, 0 mismatches, 0 fill errors. No beside lanes.

## 5. Tool records

The middle expression is bound to `u` (a bare variable is used as it is), and the program prints the args of the `&` (6.12.4) or `|` (6.12.5) set.

### Substage 6.12.4

Largest admitted record of seeds 1-400: seed 84, 118 tokens.

Records: seeds 1, 84 and 161 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 84: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 400; dropped by a predicate: 0.

```lane
stage: 6.12.4
lane: compound_ineq_and
tool: python
op: solve_compound(m1, v1)
```

```record
stage: 6.12.4
lane: compound_ineq_and
seed: 1
source: sampler
tool: python
kind: value
tokens: 114
---
Find the root of $−12 < 5y − 7 < 28$?
<|tool|>python
import sympy
y = sympy.symbols('y')
print(sympy.Intersection(sympy.solveset(-12 < 5 * y - 7, y, sympy.S.Reals), sympy.solveset(5 * y - 7 < 28, y, sympy.S.Reals)))
<|/tool|>
<|A|>−1 < y < 7<|/A|><|endoftext|>
```

```record
stage: 6.12.4
lane: compound_ineq_and
seed: 161
source: sampler
tool: python
kind: value
tokens: 114
---
Find the solution to $−17 < -4w − 5 < 15$?
<|tool|>python
import sympy
w = sympy.symbols('w')
print(sympy.Intersection(sympy.solveset(-17 < -4 * w - 5, w, sympy.S.Reals), sympy.solveset(-4 * w - 5 < 15, w, sympy.S.Reals)))
<|/tool|>
<|A|>−5 < w < 3<|/A|><|endoftext|>
```

```record
stage: 6.12.4
lane: compound_ineq_and
seed: 84
source: sampler
tool: python
kind: value
tokens: 118
---
Solve for the unknown in $−28 < -3z − 10 < −10$?
<|tool|>python
import sympy
z = sympy.symbols('z')
print(sympy.Intersection(sympy.solveset(-28 < -3 * z - 10, z, sympy.S.Reals), sympy.solveset(-3 * z - 10 < -10, z, sympy.S.Reals)))
<|/tool|>
<|A|>0 < z < 6<|/A|><|endoftext|>
```

### Substage 6.12.5

Largest admitted record of seeds 1-400: seed 59, 124 tokens.

Records: seeds 1, 59 and 98 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 59: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 396; dropped by a predicate: 4.

```lane
stage: 6.12.5
lane: compound_ineq_or
tool: python
degenerate: search(r'\$([a-z]) [<≤] [−-]?[\d,]+ or \1 [>≥]', q)
op: solve_compound(m1, v1)
```

```record
stage: 6.12.5
lane: compound_ineq_or
seed: 1
source: sampler
tool: python
kind: value
tokens: 119
---
Find the root of $3y − 5 < −8 or 3y − 5 > 22$?
<|tool|>python
import sympy
y = sympy.symbols('y')
print(sympy.Union(sympy.solveset(3 * y - 5 < -8, y, sympy.S.Reals), sympy.solveset(3 * y - 5 > 22, y, sympy.S.Reals)))
<|/tool|>
<|A|>y < −1 or y > 9<|/A|><|endoftext|>
```

```record
stage: 6.12.5
lane: compound_ineq_or
seed: 98
source: sampler
tool: python
kind: value
tokens: 96
---
Solve for the unknown in $3z + 5 < −19 or 3z + 5 > 11$?
<|tool|>python
import sympy
z = sympy.symbols('z')
print(sympy.Or(3 * z + 5 < -19, 3 * z + 5 > 11).as_set())
<|/tool|>
<|A|>z < −8 or z > 2<|/A|><|endoftext|>
```

```record
stage: 6.12.5
lane: compound_ineq_or
seed: 59
source: sampler
tool: python
kind: value
tokens: 124
---
Solve for the unknown in $-3y + 6 < 15 or -3y + 6 > 30$?
<|tool|>python
import sympy
y = sympy.symbols('y')
print(sympy.Union(sympy.solveset(-3 * y + 6 < 15, y, sympy.S.Reals), sympy.solveset(-3 * y + 6 > 30, y, sympy.S.Reals)))
<|/tool|>
<|A|>y < −8 or y > −3<|/A|><|endoftext|>
```

## 6. Contract check

`and` and `or` are separate substages; the relation symbols are in the question. No hidden choice.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | Never draw the bare variable (`m = 1, b = 0`) in 6.12.5: the answer is the question. | 4/400 draws of seeds 1-400 (seeds 94, 153, 208, 257), 4/800 of 401-1200 | does not block |
| B-2 | Use U+2212 minus for a negative coefficient. | 6.12.4: 184/400 questions, 6.12.5: 140/400, seed 6 `19 < -3w − 2 < 22` | does not block |

## 9. Conventions

- The interval convention of [algebra-advanced-inequalities.md](algebra-advanced-inequalities.md) §9 applies.
- The middle expression is bound to `u` once, so the two relations share it. Rejected: writing it twice, which doubles its operator slots.

## 10. Open questions for the maintainer

- Same question as algebra-advanced-inequalities.md §10: an interval comparator type.

## 11. Not verified

- 6.12.4 and 6.12.5 have no diversity generator (§1). The diversity lanes of other band-6 substages are covered in their own files (W2A, W2B, 2026-09-28).
- Beside records are design exemplars. No sibling generator exists, so no generator emits their bytes.
- The review-only rules of STYLE.md §10 (shortest faithful form, §9) were read by hand, not checked by a tool.
- Admission (`admission admit --bands 6-6 --tools python`, this file's stages, run with all seven L6A files and quadratic.md): seeds 1-400: admitted 796, degenerate_instance 4; held-out seeds 401-1200: admitted 1596, degenerate_instance 4. No family-side reject in either run; `check_leaf.py` prints LEAF OK on both.
