# Trace family: discrete_structures (band 35)

Status: PILOT (2026-09-29, B35). The first version of this file (W2-B4, same
day) set all thirteen substages to `none`, because no slot could bind the
question's data. STYLE.md v2.6 adds the structure slot `&k` (§8.4.2,
§8.4.3), and this file pilots it on 35.1, 35.3 and 35.11. The other ten
substages stay `none` until a later pass builds them (§0). Lint result in §10.

Op lanes: migrated (Spec 03 T-501, W-DS, 2026-10-01). The three Python lanes
are op lanes (STYLE §8.5): `set_ops(d1, d2)`, `is_total_map(d1, d2, d3)` and
`graph_degrees_connected(d1, d2)` in `tool_records/ops/discrete.py`. The op
compiler wrote, byte for byte, the program the template lanes wrote, and
§5 states each op's program in prose.

Maintainer rulings 2026-10-05 (W-SM): 35.11 decides connectivity by breadth-first
search, "a short, readable loop a strong Python user writes" (it overturns
DESIGN-GUIDE N-12 for this lane; STYLE §4.3 search-loop exception), and
35.3 and 35.11 print real booleans (`True`/`False`), not the labels
`'total_map'` and `'true'`. The `read:` lines map the DSL's labels to the
booleans (DESIGN-GUIDE N-29: the comparison is already a bool).

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract:
[STYLE.md](../STYLE.md) v2.6. Authors: W2-B4 (§1, 2026-09-29), B35 (the
rest, 2026-09-29). Measured at the working tree, SmolLM2-135M tokenizer.

A **trace family** is a set of substages whose tool record has the same
shape up to parameters. One family, one file.

## 1. Substages covered

Generator module: `src/olympiad_data/generators/discrete_structures.py`. Each
substage registers exactly one generator and draws exactly one lane
(confirmed by `dump_lanes.py --list-module discrete_structures.py`).

| id | name | generator | lane | answer shape |
|---|---|---|---|---|
| 35.1 | set operations | `discrete_structures_35_1` | `set_operations` | `union=[...];intersection=[...];difference=[...]` |
| 35.2 | Cartesian products and relations | `discrete_structures_35_2` | `cartesian_relations` | `product_size=N;relation_subset=true\|false` |
| 35.3 | finite maps | `discrete_structures_35_3` | `finite_maps` | `total_map` / `not_total_map` |
| 35.4 | map classification | `discrete_structures_35_4` | `map_classification` | `injective=..;surjective=..;bijective=..` |
| 35.5 | composition and inverse | `discrete_structures_35_5` | `composition_inverse` | `composition=(...);inverse=(...)`, inverse sometimes `undefined` |
| 35.6 | equivalence relations | `discrete_structures_35_6` | `equivalence_relations` | an equivalence-relation label |
| 35.7 | partitions | `discrete_structures_35_7` | `partitions` | a partition/not-partition label |
| 35.8 | partial orders | `discrete_structures_35_8` | `partial_orders` | a partial-order label, sometimes with a `fails=`/`width=` field |
| 35.9 | Hasse diagrams | `discrete_structures_35_9` | `hasse_diagram_lite` | `covers=[(x,y),...]` |
| 35.10 | closure operations | `discrete_structures_35_10` | `closure_operations` | `reflexive=[...];transitive=[...]` |
| 35.11 | graph basics | `discrete_structures_35_11` | `graph_basics` | `degrees=(...);connected=true\|false` |
| 35.12 | finite automata | `discrete_structures_35_12` | `finite_automata_lite` | `state=..;accepted=true\|false` |
| 35.13 | discrete-structures proof assembly | `discrete_structures_35_13` | `discrete_structures_proof_assembly` | same shape as 35.4 |

No substage of this module goes to another family.

## 0. Status: three pilot lanes, ten `none`

Every question of this module states its data as structures of plain tokens
outside any `$...$` span: `L=[a,e], R=[a,b,d]`, `f=(a↦1,c↦1)`,
`E=[(a,c),(b,c)]`, `B=[[b,c]]`. Before v2.6 no slot could bind them: `%k`
binds one letter of a `$` span, and `##k` binds a run of numbers. The
structure slot `&k=dN` binds the N-th structure the question states and
fills it as a Python literal (STYLE §8.4.2 fill table): `[a,e]` becomes
`{'a', 'e'}`, `(a↦1)` becomes `{'a': 1}`, `[(a,c)]` becomes `{('a', 'c')}`.
The size of a structure no longer matters: B4's second blocker (9 to 45
distinct list-size shapes per lane) is gone, because the slot binds a whole
structure at any size.

The answers are records of names (`union=[a,b,d,e]`, `degrees=(a:1,b:0)`).
STYLE §7 v2.6 reads a bare name in a list or map slot of a `read:` template
as a string, so the guess compares with a program that holds the names as
strings.

Pilot scope (the orchestrator's gate file B35, G5): 35.1, 35.3, 35.11. The
other ten are `none` with the reason "not built in the B35 pilot", except
35.12, whose transition table `δ(S,0)=S, ...` and word `w=0110` are prose
that no bracket slot reads (class C of the B35 scope measurement), and whose
program would have to iterate over a word of varying length, which §4.3
bans.

**Op lanes (Spec 03).** Since T-501 a lane block names the op and the
structures it reads (`op: set_ops(d1, d2)`); the op table owns the program
shapes, and the compiler binds each structure the program reads twice under
the question's name for it (`L`, `R`, `f`, `V`, `E`). `type:` and `read:`
stay lane keys: the DSL answer's format is the generator's.

Rejected for 35.1: the sympy set API as a program variant (`FiniteSet`,
`Union`, `Intersection`, `Complement`, the orchestrator's default). Measured
with sympy 1.14.0: `sympy.FiniteSet('a', 'e')` makes the symbols `a`, `e`,
and sympy does not know two symbols are different, so
`sympy.Intersection(FiniteSet(a, e), FiniteSet(a, b, d))` prints
`Intersection({a, e}, {a, b, d})` unevaluated, and `Complement` prints
`Complement({e}, {b, d})`. `FiniteSet('N')` and `FiniteSet('Q')` raise
(sympify reads them as sympy's `N` and `Q`). A set of names is a Python set
of strings; the sympy set API belongs to number sets (band 31's `Ω`).

## 2. Tool

`python` (STYLE §6.1 v2.4, R-C). No Lean block: a lane with only a Python
block is not a dual lane, so every draw of a `record` lane is a Python draw.

```coverage
module: discrete_structures.py
stage | lane | tool | status | note
35.1 | set_operations | python | record | op lane `set_ops(d1, d2)` (Spec 03): the op reads L and R; the answer read is sets of names
35.2 | cartesian_relations | none | none | not built in the B35 pilot; `&k` binds L, R and S (§0)
35.3 | finite_maps | python | record | op lane `is_total_map(d1, d2, d3)` (Spec 03): the op reads dom, cod and f; two program variants; prints a bool (maintainer 2026-10-05)
35.4 | map_classification | none | none | not built in the B35 pilot; `&k` binds f and cod (§0)
35.5 | composition_inverse | none | none | not built in the B35 pilot; `&k` binds f and g (§0)
35.6 | equivalence_relations | none | none | not built in the B35 pilot; `&k` binds D and R (§0)
35.7 | partitions | none | none | not built in the B35 pilot; `&k` binds D and B (§0)
35.8 | partial_orders | none | none | not built in the B35 pilot; `&k` binds D and R (§0)
35.9 | hasse_diagram_lite | none | none | not built in the B35 pilot; `&k` binds D and R (§0)
35.10 | closure_operations | none | none | not built in the B35 pilot; `&k` binds D and R (§0)
35.11 | graph_basics | python | record | op lane `graph_degrees_connected(d1, d2)` (Spec 03); connectivity by breadth-first search, printed as a bool (maintainer 2026-10-05)
35.12 | finite_automata_lite | none | none | §0: the transition table and the word are prose no slot reads, and a run over a word of varying length needs iteration (§4.3); W-READ2: the text decides both, but no reader reads them: no span kind reads the table `δ(S,0)=S, …` (a new kind needs `compile._SPAN_TYPES` and `printer.INPUTS`), and the word is read as a number: `eN` reads `w=011` as residue `leading-zero` (206/400 draws) and `w=11` as the integer 11 (194/400), `nN` reads `011` as 11; a word declaration and a table reader are the fix (ignored/spec03/w-read2/census.md)
35.13 | discrete_structures_proof_assembly | none | none | not built in the B35 pilot; `&k` binds f and cod (§0)
```

## 3. Current DSL record

35.1, seed 1 (`sample_stage.py`, the training path):

```text
Compute the union, intersection, and difference of the finite sets. Use the stated carrier: L=[a,c], R=[c,d,e].
answer: union=[a,c,d,e];intersection=[c];difference=[a]
```

## 5. Lane blocks and records

### 35.1 set operations

The program holds each set the question states, under the question's own
name, and prints the three results as sorted lists: a `str` set prints in
hash-seed order, which no reader can predict (L98, DESIGN-GUIDE N-1). The
answer's lists are the DSL's sorted rendering of a set, so the read builds
lists (`[$0]`) and `sorted` prints the same order; an empty intersection or
difference (`intersection=[]`) reads as the empty list.

Largest admitted record of seeds 1-400: seed 5, 132 tokens

```lane
stage: 35.1
lane: set_operations
tool: python
type: record
read: union=[$0];intersection=[$1];difference=[$2] => ([$0], [$1], [$2])
exclude: search('^Decide this', q)
op: set_ops(d1, d2)
```

```record
stage: 35.1
lane: set_operations
seed: 5
source: sampler
tool: python
kind: value
tokens: 132
---
Certify by enumeration. Compute the union, intersection, and difference of the finite sets. Inputs: L=[a,b,c,d], R=[a,b,d,e].
<|tool|>python
L = {'a', 'b', 'c', 'd'}
R = {'a', 'b', 'd', 'e'}
print((sorted(L.union(R)), sorted(L.intersection(R)), sorted(L.difference(R))))
<|/tool|>
<|A|>union=[a,b,c,d,e];intersection=[a,b,d];difference=[c]<|/A|><|endoftext|>
```

The op writes the program the template lane wrote (`L = &1`, `R = &2`,
`print((sorted(L | R), sorted(L & R), sorted(L - R)))`): `set_ops` has one
emitter, because the method spellings `.union` and `.difference` are not
kept in the API manifest (only `.intersection` is).

Records: seeds 1, 6, 9, 336.

```record
stage: 35.1
lane: set_operations
seed: 1
source: sampler
tool: python
kind: value
tokens: 107
---
Compute the union, intersection, and difference of the finite sets. Use the stated carrier: L=[a,c], R=[c,d,e].
<|tool|>python
L = {'a', 'c'}
R = {'c', 'd', 'e'}
print((sorted(L.union(R)), sorted(L.intersection(R)), sorted(L.difference(R))))
<|/tool|>
<|A|>union=[a,c,d,e];intersection=[c];difference=[a]<|/A|><|endoftext|>
```

```record
stage: 35.1
lane: set_operations
seed: 6
source: sampler
tool: python
kind: value
tokens: 101
---
Certify by enumeration. Compute the union, intersection, and difference of the finite sets. Inputs: L=[c,d], R=[a,b].
<|tool|>python
L = {'c', 'd'}
R = {'a', 'b'}
print((sorted(L | R), sorted(L & R), sorted(L - R)))
<|/tool|>
<|A|>union=[a,b,c,d];intersection=[];difference=[c,d]<|/A|><|endoftext|>
```

```record
stage: 35.1
lane: set_operations
seed: 9
source: sampler
tool: python
kind: value
tokens: 112
---
set operations. Compute the union, intersection, and difference of the finite sets. Given L=[a,b,c], R=[a,b,c,d].
<|tool|>python
L = {'a', 'b', 'c'}
R = {'a', 'b', 'c', 'd'}
print((sorted(L | R), sorted(L & R), sorted(L - R)))
<|/tool|>
<|A|>union=[a,b,c,d];intersection=[a,b,c];difference=[]<|/A|><|endoftext|>
```

```record
stage: 35.1
lane: set_operations
seed: 336
source: sampler
tool: python
kind: value
tokens: 126
---
Certify by enumeration. Compute the union, intersection, and difference of the finite sets. Inputs: L=[a,b,d,e], R=[a,b,c,d].
<|tool|>python
L = {'a', 'b', 'd', 'e'}
R = {'a', 'b', 'c', 'd'}
print((sorted(L | R), sorted(L & R), sorted(L - R)))
<|/tool|>
<|A|>union=[a,b,c,d,e];intersection=[a,b,d];difference=[e]<|/A|><|endoftext|>
```

### 35.3 finite maps

`f` is a total map `dom→cod` when it is defined on exactly `dom` and every
value is in `cod` (the generator's `is_total_map`). Both variants state that
definition: the first checks each value, the second checks the image as a
set. `set(f)` is the set of `f`'s keys. The program prints the condition
itself, `True` or `False` (maintainer 2026-10-05), and the two `read:` lines map
the DSL's `total_map` and `not_total_map` to them.

Largest admitted record of seeds 1-400: seed 121, 124 tokens

```lane
stage: 35.3
lane: finite_maps
tool: python
type: record
read: total_map => True
read: not_total_map => False
exclude: search('^Decide this', q)
op: is_total_map(d1, d2, d3)
```

`is_total_map` has the two emitters of the template lane, in its order, so
the draw key picks the same variant at every seed: `set(f) == dom and
all(f[x] in cod for x in f)`, and `set(f) == dom and {f[x] for x in f} <=
cod`, with dom and cod written in place and `f` bound (it is read three
times). Each is printed as it is: a bool.

```record
stage: 35.3
lane: finite_maps
seed: 121
source: sampler
tool: python
kind: value
tokens: 124
---
Degenerate functions as finite maps: Is f a total map dom→cod? Data: dom=[b,d,e], cod=[0,1,2], f=(b↦2,d↦1,e↦0).
<|tool|>python
f = {'b': 2, 'd': 1, 'e': 0}
print(set(f) == {'b', 'd', 'e'} and all(f[x] in {0, 1, 2} for x in f))
<|/tool|>
<|A|>total_map<|/A|><|endoftext|>
```

Records: seeds 1, 3, 4, 8, 369.

```record
stage: 35.3
lane: finite_maps
seed: 1
source: sampler
tool: python
kind: value
tokens: 90
---
Is f a total map dom→cod? Here dom=[a,c], cod=[0,1,2], f=(a↦1).
<|tool|>python
f = {'a': 1}
print(set(f) == {'a', 'c'} and all(f[x] in {0, 1, 2} for x in f))
<|/tool|>
<|A|>not_total_map<|/A|><|endoftext|>
```

```record
stage: 35.3
lane: finite_maps
seed: 3
source: sampler
tool: python
kind: value
tokens: 84
---
Is f a total map dom→cod? Here dom=[c,d], cod=[0,1], f=(d↦1).
<|tool|>python
f = {'d': 1}
print(set(f) == {'c', 'd'} and {f[x] for x in f} <= {0, 1})
<|/tool|>
<|A|>not_total_map<|/A|><|endoftext|>
```

```record
stage: 35.3
lane: finite_maps
seed: 4
source: sampler
tool: python
kind: value
tokens: 100
---
Enumerate the finite structure. Is f a total map dom→cod? Data: dom=[d,e], cod=[0,1], f=(d↦0,e↦1).
<|tool|>python
f = {'d': 0, 'e': 1}
print(set(f) == {'d', 'e'} and {f[x] for x in f} <= {0, 1})
<|/tool|>
<|A|>total_map<|/A|><|endoftext|>
```

```record
stage: 35.3
lane: finite_maps
seed: 8
source: sampler
tool: python
kind: value
tokens: 111
---
Is f a total map dom→cod? Data: dom=[b,c,e], cod=[0,1], f=(b↦0,c↦0,e↦1).
<|tool|>python
f = {'b': 0, 'c': 0, 'e': 1}
print(set(f) == {'b', 'c', 'e'} and all(f[x] in {0, 1} for x in f))
<|/tool|>
<|A|>total_map<|/A|><|endoftext|>
```

```record
stage: 35.3
lane: finite_maps
seed: 369
source: sampler
tool: python
kind: value
tokens: 122
---
Certify by enumeration. Is f a total map dom→cod? Inputs: dom=[a,b,d], cod=[0,1,2], f=(a↦0,b↦2,d↦0).
<|tool|>python
f = {'a': 0, 'b': 2, 'd': 0}
print(set(f) == {'a', 'b', 'd'} and {f[x] for x in f} <= {0, 1, 2})
<|/tool|>
<|A|>total_map<|/A|><|endoftext|>
```

### 35.11 graph basics

The degree of `v` is the number of edges that contain it (the generator's
graphs have no loops). Connectivity is a breadth-first search from the least
vertex (maintainer 2026-10-05): the graph is connected when the search reaches
every vertex. The two program variants are the two ways a strong Python user
writes that search: level by level (`seen |= level`, then the next level is
the far end of every edge with one end in the level, less what is seen), or
over a list used as the queue (`for u in queue: queue += [...]`). The
`connected` field prints the bool (`seen == V`, `set(queue) == V`), and the
two `read:` lines map the DSL's `true`/`false` to it. The degree map is built
over `sorted(V)`: a dict keeps insertion order, and the order of a `str` set
comes from the hash seed (L98, DESIGN-GUIDE N-2). The search iterates sets
in hash order, but what it prints does not depend on that order (L98 runs a
second hash seed on every draw).

Largest admitted record of seeds 1-400: seed 353, 221 tokens

```lane
stage: 35.11
lane: graph_basics
tool: python
type: record
read: degrees=($0);connected=true => ({$0}, True)
read: degrees=($0);connected=false => ({$0}, False)
exclude: search('^Decide this', q)
op: graph_degrees_connected(d1, d2)
```

`graph_degrees_connected` has two emitters, both declared search loops
(`Emitter.loop`, STYLE §4.3): BFS by levels and BFS over a list queue, with
`V` and `E` bound and the degree map a dict comprehension (the op printer
iterates it over `sorted(V)`). Its reference oracle is the cut definition
the op wrote before 2026-10-05 (every nonempty proper vertex subset is
crossed by an edge), a route neither emitter takes.

Records: seeds 1, 2, 274.

```record
stage: 35.11
lane: graph_basics
seed: 1
source: sampler
tool: python
kind: value
tokens: 158
---
Compute vertex degrees and decide connectivity. Here V=[a,b,c], E=[(a,c),(b,c)].
<|tool|>python
V = {'a', 'b', 'c'}
E = {('a', 'c'), ('b', 'c')}
queue = [min(V)]
for u in queue:
    queue += [w for w in V if w not in queue and ((u, w) in E or (w, u) in E)]
print(({v: sum(v in uv for uv in E) for v in sorted(V)}, set(queue) == V))
<|/tool|>
<|A|>degrees=(a:1,b:1,c:2);connected=true<|/A|><|endoftext|>
```

```record
stage: 35.11
lane: graph_basics
seed: 2
source: sampler
tool: python
kind: value
tokens: 155
---
Enumerate the finite structure. Compute vertex degrees and decide connectivity. Data: V=[a,b,e], E=[(b,e)].
<|tool|>python
V = {'a', 'b', 'e'}
E = {('b', 'e')}
queue = [min(V)]
for u in queue:
    queue += [w for w in V if w not in queue and ((u, w) in E or (w, u) in E)]
print(({v: sum(v in uv for uv in E) for v in sorted(V)}, set(queue) == V))
<|/tool|>
<|A|>degrees=(a:0,b:1,e:1);connected=false<|/A|><|endoftext|>
```

```record
stage: 35.11
lane: graph_basics
seed: 274
source: sampler
tool: python
kind: value
tokens: 215
---
Certify by enumeration. Compute vertex degrees and decide connectivity. Inputs: V=[a,c,d,e], E=[(a,e),(a,d),(c,e),(a,c),(c,d),(d,e)].
<|tool|>python
V = {'a', 'c', 'd', 'e'}
E = {('a', 'e'), ('a', 'd'), ('c', 'e'), ('a', 'c'), ('c', 'd'), ('d', 'e')}
queue = [min(V)]
for u in queue:
    queue += [w for w in V if w not in queue and ((u, w) in E or (w, u) in E)]
print(({v: sum(v in uv for uv in E) for v in sorted(V)}, set(queue) == V))
<|/tool|>
<|A|>degrees=(a:3,c:3,d:3,e:3);connected=true<|/A|><|endoftext|>
```

```record
stage: 35.11
lane: graph_basics
seed: 353
source: sampler
tool: python
kind: value
tokens: 221
---
Certify by enumeration. Compute vertex degrees and decide connectivity. Inputs: V=[a,b,d,e], E=[(b,e),(b,d),(d,e),(a,e),(a,d),(a,b)].
<|tool|>python
V = {'a', 'b', 'd', 'e'}
E = {('b', 'e'), ('b', 'd'), ('d', 'e'), ('a', 'e'), ('a', 'd'), ('a', 'b')}
seen = set()
level = {min(V)}
while level:
    seen |= level
    level = ({w for u, w in E if u in level} | {u for u, w in E if w in level}) - seen
print(({v: sum(v in uv for uv in E) for v in sorted(V)}, seen == V))
<|/tool|>
<|A|>degrees=(a:3,b:3,d:3,e:3);connected=true<|/A|><|endoftext|>
```

## 9. Wording numbers

None. Every number a band-35 pilot question states is inside a structure
(`cod=[0,1,2]`, `f=(a↦1)`), and the structure reaches the program whole.

## 10. Lint

```text
$ OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= PYTHONPATH=src flock /tmp/olympiad-phaseB-local.lock \
    ./.venv/bin/python scripts/trace_design/lint_records.py --jobs 2 \
    docs/specs/02-track-b-curriculum-and-rl/traces/band-35-discrete/discrete-structures.md
== coverage: {'rows': 13, 'record': 3, 'beside': 0, 'none': 10, 'lean_lanes': 0, 'python_draws': 1600, 'python_programs': 1166, 'lean_probes': 0}
SUMMARY PASS (v2 rules): admissible records 12 (12 pass, 0 fail; python 12/12, lean 0/0), beside design exemplars (NOT admissible) 0/0, controls 0/0, violations 0
```
(2026-09-29, B35, working tree.) `python_draws: 1600` is 400 draws of 35.1,
400 of 35.11 and 400 of 35.3 run in both variants: L84 filled, canon-checked
and ground-checked (L30, L97, L94) every one, and L85 ran every one and found
it prints the DSL answer in its form (L95). The `Largest admitted record`
lines are `--rewrite-largest` output.

## 11. Not verified

- The ten `none` lanes are not built. Their reasons in §2 say the slot binds
  their data; that is read from the draws (`question_structures` finds every
  structure of their questions in the B35 scope run, seeds 1-50), not proved
  by a lane that passes the lint.
- 35.3 and 35.11 print Python booleans (maintainer 2026-10-05); the `read:`
  lines are label reads (no capture), and `seval` reads `True`/`False`. Not
  ruled, and not done: whether the other yes/no label lanes of the corpus
  (band 34, 38.3, Python lanes of bands 15-16) also move to the bool.
- The empty map: the fill table has no rule for `()` as an empty map (it is
  the empty tuple). 35.3 never draws an empty `f` (its domain has 2 or 3
  elements and at most one is left undefined), so the pilot cannot reach it.
