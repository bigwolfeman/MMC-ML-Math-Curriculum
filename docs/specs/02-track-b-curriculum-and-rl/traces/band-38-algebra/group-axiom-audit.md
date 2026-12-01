# Trace family: group axiom audit (band 38)

Status: PILOT (2026-09-29, H4). One substage of this module is built: 38.3
(associativity audit), two lanes that share every question template. The
other seventeen substages are `none` until a later pass builds them; §0 says
which of them take this lane block unchanged. Lint result in §10.

Op lanes: migrated (Spec 03 T-503, W-R2, 2026-10-05). Both Python lanes of
38.3 are one op lane (STYLE §8.5): `group_table_audit(n1, d1)` in
`tool_records/ops/discrete.py`, which writes the program the template lane
wrote. maintainer ruling R-2 (2026-10-05, "one answer, not 2") lifted R1 for the
builder of 38.2-38.6 (`abstract_algebra/groups.py` `_b_axiom_audit`): the
question now states the check order, the witness rule and what a group
answer holds, and the groups are shuffled cyclic tables and the Klein
four-group (§8, D-41). The lanes are admitted to the pool.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract:
[STYLE.md](../STYLE.md) v2.7. Author: H4 (2026-09-29). Measured at the
working tree, SmolLM2-135M tokenizer, difficulty 1.0.

A **trace family** is a set of substages whose tool record has the same
shape up to parameters. One family, one file.

## 1. Substages covered

Generator module: `src/olympiad_data/generators/abstract_algebra/groups.py`
(`dump_lanes.py --list-module abstract_algebra/groups.py`: 38.1 to 38.18).
Every substage registers one generator with two lanes, the standard lane (325
of 400 draws) and its `_edge` lane (75 of 400). The edge lane is the same
builder with two more question prefixes ("Edge case —", "Boundary …:"), so
the two lanes share 20 of the 28 question templates of 38.3 and form one
template group (STYLE.md §5.3).

| id | builder | question |
|---|---|---|
| 38.1 | `_b_cyclic_op` | a + b in Z_n |
| 38.2-38.6 | `_b_axiom_audit` (flavours closure, assoc, inverse, mix4, mix5) | "Does the table T define a group on the stated carrier?", then the check order, the witness rule and what a group answer holds (R-2) |
| 38.7-38.18 | order, subgroup, cosets, permutations, homomorphisms, kernels, normality, quotients, orbits, assembly | other questions |

## 0. Status and the tool decision

Band 38 is in bands 31-84: Lean when the lane passes the probe, else Python
(STYLE.md §6.1). The 38.3 answer is `group;n=N`, `fails:closure@(a,b)`,
`fails:identity`, `fails:inverse@x` or `fails:assoc@(a,b,c)`: the first axiom
that fails, in the order closure, identity, inverse, associativity, at its
lexicographically least witness (`groups.py` `_audit`). Since R-2 the
question states all of it: "Check closure, an identity, inverses and
associativity in that order. If all four hold, report that T is a group and
give its order; otherwise report the first axiom that fails and its least
failing pair (closure), element (inverses) or triple (associativity), in
lexicographic order."

A Lean statement of that answer has to state "least in this order" for each
witness and "every earlier axiom holds" for each outcome, then refute every
other outcome at each instance (L56). That is the audit procedure restated
in Lean, not the group property: an arithmetic shadow (§6.1), so the lane
does not pass the probe. Python states the definition directly: the program
checks closure, the identity, inverses and associativity over every element,
in the order the question states, and prints the first failure.

The table is a nested number structure whose size varies (3×3 to 5×5 in
38.3): class B of the B35 scope measurement. The op reads it whole as `d1`
(a list of rows, STYLE v2.6), so one program serves every size, and `n1`, the
`n` of `Z_n`.

**R-2 (the maintainer, 2026-10-05).** A group draw is the table of Z_n or, at n = 4
on half of the draws, of the Klein four-group, with its element labels
shuffled, so the identity is any element and "T is the addition table" no
longer decides the verdict (28 of 205 group draws of seeds 1-400 are still
the addition table, where the shuffle is an automorphism). A negative draw
edits one cell of such a table. A table is broken on half of the draws.

**Carries over.** 38.2, 38.4, 38.5 and 38.6 draw from the same builder
(`_b_axiom_audit`) with other failure weights and carriers (38.6 reaches
Z_6), and ask the same question with the same answer format. This lane block
applies to them unchanged, with the stage renamed. They are not built here
(the pilot is 38.3); the build is a copy of the block plus records and a lint
run. The rest of the band asks other questions and needs its own design.

**Ruled (R-2, 2026-10-05).** H4 asked the orchestrator to rule on the
unstated order (§8 B-1, B-2). The maintainer ruled "one answer, not 2": the question
states the order and the witness rule, so the answer is the one the
question asks for.

## 2. Tool

`python` for 38.3. No Lean block (§0).

```coverage
module: abstract_algebra/groups.py
stage | lane | tool | status | note
38.1 | abstract_group_38_1 | python | none | not built in the H4 pilot (§0)
38.1 | abstract_group_38_1_edge | python | none | not built in the H4 pilot (§0)
38.2 | abstract_group_38_2 | python | none | not built in the H4 pilot (§0)
38.2 | abstract_group_38_2_edge | python | none | not built in the H4 pilot (§0)
38.3 | abstract_group_38_3 | python | record | op lane `group_table_audit(n1, d1)` (Spec 03 T-503); one template group with its sibling lane; the question states the check order and the witness rule (R-2, §0)
38.3 | abstract_group_38_3_edge | python | record | op lane `group_table_audit(n1, d1)` (Spec 03 T-503); one template group with its sibling lane; the question states the check order and the witness rule (R-2, §0)
38.4 | abstract_group_38_4 | python | none | not built in the H4 pilot (§0)
38.4 | abstract_group_38_4_edge | python | none | not built in the H4 pilot (§0)
38.5 | abstract_group_38_5 | python | none | not built in the H4 pilot (§0)
38.5 | abstract_group_38_5_edge | python | none | not built in the H4 pilot (§0)
38.6 | abstract_group_38_6 | python | none | not built in the H4 pilot (§0)
38.6 | abstract_group_38_6_edge | python | none | not built in the H4 pilot (§0)
38.7 | abstract_group_38_7 | python | none | not built in the H4 pilot (§0)
38.7 | abstract_group_38_7_edge | python | none | not built in the H4 pilot (§0)
38.8 | abstract_group_38_8 | python | none | not built in the H4 pilot (§0)
38.8 | abstract_group_38_8_edge | python | none | not built in the H4 pilot (§0)
38.9 | abstract_group_38_9 | python | none | not built in the H4 pilot (§0)
38.9 | abstract_group_38_9_edge | python | none | not built in the H4 pilot (§0)
38.10 | abstract_group_38_10 | python | none | not built in the H4 pilot (§0)
38.10 | abstract_group_38_10_edge | python | none | not built in the H4 pilot (§0)
38.11 | abstract_group_38_11 | python | none | not built in the H4 pilot (§0)
38.11 | abstract_group_38_11_edge | python | none | not built in the H4 pilot (§0)
38.12 | abstract_group_38_12 | python | none | not built in the H4 pilot (§0)
38.12 | abstract_group_38_12_edge | python | none | not built in the H4 pilot (§0)
38.13 | abstract_group_38_13 | python | none | not built in the H4 pilot (§0)
38.13 | abstract_group_38_13_edge | python | none | not built in the H4 pilot (§0)
38.14 | abstract_group_38_14 | python | none | not built in the H4 pilot (§0)
38.14 | abstract_group_38_14_edge | python | none | not built in the H4 pilot (§0)
38.15 | abstract_group_38_15 | python | none | not built in the H4 pilot (§0)
38.15 | abstract_group_38_15_edge | python | none | not built in the H4 pilot (§0)
38.16 | abstract_group_38_16 | python | none | not built in the H4 pilot (§0)
38.16 | abstract_group_38_16_edge | python | none | not built in the H4 pilot (§0)
38.17 | abstract_group_38_17 | python | none | not built in the H4 pilot (§0)
38.17 | abstract_group_38_17_edge | python | none | not built in the H4 pilot (§0)
38.18 | abstract_group_38_18 | python | none | not built in the H4 pilot (§0)
38.18 | abstract_group_38_18_edge | python | none | not built in the H4 pilot (§0)
```

Counts: 36 rows; 2 `record`, 0 `beside`, 34 `none`.

## 3. Current DSL record

38.3, seed 3 (`sample_stage.py`, the training path, after R-2):

```text
Associativity Audit. Does the table T define a group on the stated carrier? Check closure, an identity, inverses and associativity in that order. If all four hold, report that T is a group and give its order; otherwise report the first axiom that fails and its least failing pair (closure), element (inverses) or triple (associativity), in lexicographic order. Given Z_5, T=[[0,1,2,3,4],[1,2,3,4,0],[2,3,4,0,1],[3,4,0,1,2],[4,0,1,2,3]].
<|S|>
<|0|> given: Z_5, op=T
<|1|> goal: group on Z_5?
<|2|> route: axiom_audit
<|3|> gate: C={(a;b): T[a][b]∉Z_5}=∅
<|4|> gate: E={e: T[e][x]=x=T[x][e] ∀x}={0}
<|5|> gate: N={x: ∄y T[x][y]=0=T[y][x]}=∅
<|6|> eval: x⁻¹: 0→0,1→4,2→3,3→2,4→1
<|7|> eval: g=1: (g^k)=(0,1,2,3,4)
<|8|> gate: T[g^i][g^j]=g^((i+j) mod 5) ∀i,j ✓
<|9|> use: cyclic_group: T≅Z_5 → assoc holds
<|0|> check: C=∅, E={0}, N=∅, assoc ✓
<|1|> answer: group;n=5
<|/S|>
<|A|>
group;n=5
<|/A|>
```

Since R-2 the DSL trace audits the axioms in the question's order. Every
branch opens with the closure set `C` (line 3), then states the identity set
`E` and the set `N` of elements with no inverse, so the reported axiom and
its least witness are read off a shown set. A group draw ends with a
certificate that carries associativity: the powers of the least generator
and `T[g^i][g^j]=g^((i+j) mod n)` (a cyclic table), or the products of the
three elements that are not the identity (the Klein four-group). The
associativity witness is the least failing triple, with both sides
evaluated. Before R-2 the trace compared T with the addition table of Z_n
(`gate: D=…`), which worked only because every group draw was that table.

## 5. Lane blocks and records

### 38.3 group axiom audit

The op `group_table_audit(n1, d1)` writes the program. `Z` is the carrier
`range(n)`, from the `Z_n` the question states. The program checks the
axioms in the order the question states: `outside` holds the pairs whose
product leaves Z (closure), `ids` the identities, `noinv` the elements with
no two-sided inverse, and the last branch searches associativity triples.
`next(..., ('group', len(Z)))` is the first failing triple, or the verdict
with the group's order when there is none. Each search is in
`itertools.product` order, the lexicographic order the question states.
38.3 draws no identity failure (its failure mix is associativity 0.6,
closure 0.2, inverse 0.2), but the inverse check needs the identity, and a
table without one must not report an inverse failure, so the op keeps the
branch (STYLE.md §4.4: a program carries every branch its question can
reach; 38.2, 38.5 and 38.6 draw identity failures).

The associativity search reads `T[T[a][b]][c]`, which is out of range when
closure fails. It stands last in the conditional expression, so it runs
only after closure, identity and inverses hold.

Largest admitted record of seeds 1-400: seed 89, 460 tokens

```lane
stage: 38.3
lane: abstract_group_38_3 abstract_group_38_3_edge
tool: python
type: record
type: fails:identity => label
read: group;n=$0 => ('group', $0)
read: fails:closure@($0,$1) => ('fails:closure', ($0, $1))
read: fails:inverse@$0 => ('fails:inverse', $0)
read: fails:assoc@($0,$1,$2) => ('fails:assoc', ($0, $1, $2))
op: group_table_audit(n1, d1)
```

Records: seeds 2, 3, 8, 10, 16 (standard lane) and 1, 49, 89 (edge lane). Seed
3 is a group whose shuffle is an automorphism (the addition table); seed 10
is the Klein four-group with identity 2; edge seed 49 is a cyclic group with
identity 1; seed 8 fails inverses at 0, seed 16 closure at (1,1), seeds 2
and edge 1 associativity; edge seed 89 is the largest record.

```record
stage: 38.3
lane: abstract_group_38_3
seed: 2
source: sampler
tool: python
kind: value
tokens: 372
---
Does the table T define a group on the stated carrier? Check closure, an identity, inverses and associativity in that order. If all four hold, report that T is a group and give its order; otherwise report the first axiom that fails and its least failing pair (closure), element (inverses) or triple (associativity), in lexicographic order. Here Z_3, T=[[2,0,1],[0,1,2],[1,2,2]].
<|tool|>python
import itertools
T = [[2, 0, 1], [0, 1, 2], [1, 2, 2]]
Z = range(3)
outside = [(a, b) for a, b in itertools.product(Z, repeat=2) if T[a][b] not in Z]
ids = [e for e in Z if all(T[e][x] == x == T[x][e] for x in Z)]
noinv = [x for x in Z if not any(T[x][y] == T[y][x] in ids for y in Z)]
print(('fails:closure', outside[0]) if outside else 'fails:identity' if ids == [] else ('fails:inverse', noinv[0]) if noinv else next((('fails:assoc', (a, b, c)) for a, b, c in itertools.product(Z, repeat=3) if T[T[a][b]][c] != T[a][T[b][c]]), ('group', len(Z))))
<|/tool|>
<|A|>fails:assoc@(0,0,2)<|/A|><|endoftext|>
```

```record
stage: 38.3
lane: abstract_group_38_3
seed: 3
source: sampler
tool: python
kind: value
tokens: 449
---
Associativity Audit. Does the table T define a group on the stated carrier? Check closure, an identity, inverses and associativity in that order. If all four hold, report that T is a group and give its order; otherwise report the first axiom that fails and its least failing pair (closure), element (inverses) or triple (associativity), in lexicographic order. Given Z_5, T=[[0,1,2,3,4],[1,2,3,4,0],[2,3,4,0,1],[3,4,0,1,2],[4,0,1,2,3]].
<|tool|>python
import itertools
T = [[0, 1, 2, 3, 4], [1, 2, 3, 4, 0], [2, 3, 4, 0, 1], [3, 4, 0, 1, 2], [4, 0, 1, 2, 3]]
Z = range(5)
outside = [(a, b) for a, b in itertools.product(Z, repeat=2) if T[a][b] not in Z]
ids = [e for e in Z if all(T[e][x] == x == T[x][e] for x in Z)]
noinv = [x for x in Z if not any(T[x][y] == T[y][x] in ids for y in Z)]
print(('fails:closure', outside[0]) if outside else 'fails:identity' if ids == [] else ('fails:inverse', noinv[0]) if noinv else next((('fails:assoc', (a, b, c)) for a, b, c in itertools.product(Z, repeat=3) if T[T[a][b]][c] != T[a][T[b][c]]), ('group', len(Z))))
<|/tool|>
<|A|>group;n=5<|/A|><|endoftext|>
```

```record
stage: 38.3
lane: abstract_group_38_3
seed: 8
source: sampler
tool: python
kind: value
tokens: 401
---
Does the table T define a group on the stated carrier? Check closure, an identity, inverses and associativity in that order. If all four hold, report that T is a group and give its order; otherwise report the first axiom that fails and its least failing pair (closure), element (inverses) or triple (associativity), in lexicographic order. Data: Z_4, T=[[2,0,3,2],[0,1,2,3],[3,2,1,0],[2,3,0,1]].
<|tool|>python
import itertools
T = [[2, 0, 3, 2], [0, 1, 2, 3], [3, 2, 1, 0], [2, 3, 0, 1]]
Z = range(4)
outside = [(a, b) for a, b in itertools.product(Z, repeat=2) if T[a][b] not in Z]
ids = [e for e in Z if all(T[e][x] == x == T[x][e] for x in Z)]
noinv = [x for x in Z if not any(T[x][y] == T[y][x] in ids for y in Z)]
print(('fails:closure', outside[0]) if outside else 'fails:identity' if ids == [] else ('fails:inverse', noinv[0]) if noinv else next((('fails:assoc', (a, b, c)) for a, b, c in itertools.product(Z, repeat=3) if T[T[a][b]][c] != T[a][T[b][c]]), ('group', len(Z))))
<|/tool|>
<|A|>fails:inverse@0<|/A|><|endoftext|>
```

```record
stage: 38.3
lane: abstract_group_38_3
seed: 10
source: sampler
tool: python
kind: value
tokens: 403
---
Compute exactly. Does the table T define a group on the stated carrier? Check closure, an identity, inverses and associativity in that order. If all four hold, report that T is a group and give its order; otherwise report the first axiom that fails and its least failing pair (closure), element (inverses) or triple (associativity), in lexicographic order. Values: Z_4, T=[[2,3,0,1],[3,2,1,0],[0,1,2,3],[1,0,3,2]].
<|tool|>python
import itertools
T = [[2, 3, 0, 1], [3, 2, 1, 0], [0, 1, 2, 3], [1, 0, 3, 2]]
Z = range(4)
outside = [(a, b) for a, b in itertools.product(Z, repeat=2) if T[a][b] not in Z]
ids = [e for e in Z if all(T[e][x] == x == T[x][e] for x in Z)]
noinv = [x for x in Z if not any(T[x][y] == T[y][x] in ids for y in Z)]
print(('fails:closure', outside[0]) if outside else 'fails:identity' if ids == [] else ('fails:inverse', noinv[0]) if noinv else next((('fails:assoc', (a, b, c)) for a, b, c in itertools.product(Z, repeat=3) if T[T[a][b]][c] != T[a][T[b][c]]), ('group', len(Z))))
<|/tool|>
<|A|>group;n=4<|/A|><|endoftext|>
```

```record
stage: 38.3
lane: abstract_group_38_3
seed: 16
source: sampler
tool: python
kind: value
tokens: 404
---
Does the table T define a group on the stated carrier? Check closure, an identity, inverses and associativity in that order. If all four hold, report that T is a group and give its order; otherwise report the first axiom that fails and its least failing pair (closure), element (inverses) or triple (associativity), in lexicographic order. Here Z_4, T=[[2,3,0,1],[3,4,1,0],[0,1,2,3],[1,0,3,2]].
<|tool|>python
import itertools
T = [[2, 3, 0, 1], [3, 4, 1, 0], [0, 1, 2, 3], [1, 0, 3, 2]]
Z = range(4)
outside = [(a, b) for a, b in itertools.product(Z, repeat=2) if T[a][b] not in Z]
ids = [e for e in Z if all(T[e][x] == x == T[x][e] for x in Z)]
noinv = [x for x in Z if not any(T[x][y] == T[y][x] in ids for y in Z)]
print(('fails:closure', outside[0]) if outside else 'fails:identity' if ids == [] else ('fails:inverse', noinv[0]) if noinv else next((('fails:assoc', (a, b, c)) for a, b, c in itertools.product(Z, repeat=3) if T[T[a][b]][c] != T[a][T[b][c]]), ('group', len(Z))))
<|/tool|>
<|A|>fails:closure@(1,1)<|/A|><|endoftext|>
```

```record
stage: 38.3
lane: abstract_group_38_3_edge
seed: 1
source: sampler
tool: python
kind: value
tokens: 377
---
Associativity Audit. Does the table T define a group on the stated carrier? Check closure, an identity, inverses and associativity in that order. If all four hold, report that T is a group and give its order; otherwise report the first axiom that fails and its least failing pair (closure), element (inverses) or triple (associativity), in lexicographic order. Given Z_3, T=[[1,2,0],[2,1,1],[0,1,2]].
<|tool|>python
import itertools
T = [[1, 2, 0], [2, 1, 1], [0, 1, 2]]
Z = range(3)
outside = [(a, b) for a, b in itertools.product(Z, repeat=2) if T[a][b] not in Z]
ids = [e for e in Z if all(T[e][x] == x == T[x][e] for x in Z)]
noinv = [x for x in Z if not any(T[x][y] == T[y][x] in ids for y in Z)]
print(('fails:closure', outside[0]) if outside else 'fails:identity' if ids == [] else ('fails:inverse', noinv[0]) if noinv else next((('fails:assoc', (a, b, c)) for a, b, c in itertools.product(Z, repeat=3) if T[T[a][b]][c] != T[a][T[b][c]]), ('group', len(Z))))
<|/tool|>
<|A|>fails:assoc@(0,0,1)<|/A|><|endoftext|>
```

```record
stage: 38.3
lane: abstract_group_38_3_edge
seed: 49
source: sampler
tool: python
kind: value
tokens: 403
---
Compute exactly. Does the table T define a group on the stated carrier? Check closure, an identity, inverses and associativity in that order. If all four hold, report that T is a group and give its order; otherwise report the first axiom that fails and its least failing pair (closure), element (inverses) or triple (associativity), in lexicographic order. Values: Z_4, T=[[3,0,1,2],[0,1,2,3],[1,2,3,0],[2,3,0,1]].
<|tool|>python
import itertools
T = [[3, 0, 1, 2], [0, 1, 2, 3], [1, 2, 3, 0], [2, 3, 0, 1]]
Z = range(4)
outside = [(a, b) for a, b in itertools.product(Z, repeat=2) if T[a][b] not in Z]
ids = [e for e in Z if all(T[e][x] == x == T[x][e] for x in Z)]
noinv = [x for x in Z if not any(T[x][y] == T[y][x] in ids for y in Z)]
print(('fails:closure', outside[0]) if outside else 'fails:identity' if ids == [] else ('fails:inverse', noinv[0]) if noinv else next((('fails:assoc', (a, b, c)) for a, b, c in itertools.product(Z, repeat=3) if T[T[a][b]][c] != T[a][T[b][c]]), ('group', len(Z))))
<|/tool|>
<|A|>group;n=4<|/A|><|endoftext|>
```

```record
stage: 38.3
lane: abstract_group_38_3_edge
seed: 89
source: sampler
tool: python
kind: value
tokens: 460
---
Task (associativity Audit): Does the table T define a group on the stated carrier? Check closure, an identity, inverses and associativity in that order. If all four hold, report that T is a group and give its order; otherwise report the first axiom that fails and its least failing pair (closure), element (inverses) or triple (associativity), in lexicographic order. Data: Z_5, T=[[3,2,4,1,0],[1,0,3,4,1],[4,3,1,0,2],[1,4,0,2,3],[0,1,2,3,4]].
<|tool|>python
import itertools
T = [[3, 2, 4, 1, 0], [1, 0, 3, 4, 1], [4, 3, 1, 0, 2], [1, 4, 0, 2, 3], [0, 1, 2, 3, 4]]
Z = range(5)
outside = [(a, b) for a, b in itertools.product(Z, repeat=2) if T[a][b] not in Z]
ids = [e for e in Z if all(T[e][x] == x == T[x][e] for x in Z)]
noinv = [x for x in Z if not any(T[x][y] == T[y][x] in ids for y in Z)]
print(('fails:closure', outside[0]) if outside else 'fails:identity' if ids == [] else ('fails:inverse', noinv[0]) if noinv else next((('fails:assoc', (a, b, c)) for a, b, c in itertools.product(Z, repeat=3) if T[T[a][b]][c] != T[a][T[b][c]]), ('group', len(Z))))
<|/tool|>
<|A|>fails:assoc@(0,1,0)<|/A|><|endoftext|>
```

## 8. Beside-stage requirements

Requirements found by H4 (2026-09-29) for a corrected sibling stage. maintainer
ruling R-2 (2026-10-05) lifted R1 for `_b_axiom_audit` (38.2-38.6), so the
generator itself is corrected (D-41) and no sibling is needed. Status per
row after R-2, measured over seeds 1-400 of 38.3 on the training path
(`ignored/spec03/w-r2/measure.py`):

| id | lane | requirement | status after R-2 | evidence (before -> after) |
|---|---|---|---|---|
| B-1 | 38.3 both lanes | The question states which failure to report. | FIXED: "Check closure, an identity, inverses and associativity in that order" | draws whose answer depends on an unstated order or witness rule: 123 -> 0 |
| B-2 | 38.3 both lanes | The question states which witness to report. | FIXED: "its least failing pair (closure), element (inverses) or triple (associativity), in lexicographic order" | as B-1 |
| B-3 | 38.3 both lanes | The positive instances vary. | FIXED: shuffled cyclic tables and the Klein four-group; a table is broken on half of the draws | group share 250/400 (62.5%) -> 205/400 (51.3%); distinct group tables 3 -> 45; group draws equal to the addition table 250 -> 28 |
| B-4 | 38.3 both lanes | The question asks for what the answer holds. | FIXED: the question asks for the failing axiom and its witness, or for the group's order | every template |

## 9. Wording numbers

None. `n` of `Z_n` reaches the program in `range(n)`, and every number of
the table reaches it inside the structure. The question's own words state no
number.

## 10. Lint

`OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= PYTHONPATH=src flock /tmp/olympiad-phaseB-local.lock ./.venv/bin/python scripts/trace_design/lint_records.py --jobs 2 docs/specs/02-track-b-curriculum-and-rl/traces/band-38-algebra/group-axiom-audit.md` (2026-10-06, W-R2; one run over the band-34 and band-38 family files together, so SUMMARY counts both and the per-file line is this file):

```text
SUMMARY PASS (v2 rules): admissible records 15 (15 pass, 0 fail; python 15/15, lean 0/0), beside design exemplars (NOT admissible) 0/0, controls 0/0, violations 0
  band-38-algebra/group-axiom-audit.md: python 8/8 pass, lean 0/0 pass, beside exemplars 0/0 pass, controls 0/0 pass
```

Admission over seeds 1-400: 400 admitted (both 38.3 lanes), 0 rejected, 0 collisions, exemplars 7 match, 0 mismatch (194f8b3 plus this change, run with `--seeds 1-400 --tools python --workers 2`).

## 11. Not verified

- The Lean rejection (§0) is an argument, not a probe run: no Lean statement
  of the audit order was written and kernel-checked.
- 38.2 and 38.4-38.6 draw from the same builder and ask the same question
  with the same answer format; no lane block, record or lint run exists for
  them (T-503 names 38.3 only).
- The `fails:identity` branch is never drawn in 38.3, so L85 never runs it
  on a real 38.3 draw; 38.2, 38.5 and 38.6 draw it.
- No training run has used these records.
