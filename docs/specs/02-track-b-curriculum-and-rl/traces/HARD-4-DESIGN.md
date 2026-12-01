# H4 design: tool records for 14.3, 34.3, 38.3, 74.5 (G2)

Author: H4, 2026-09-29. Survey: [HARD-4-SURVEY.md](HARD-4-SURVEY.md); repair queue D-39..D-42 (H4-1..H4-17). Family files:

- `docs/specs/02-track-b-curriculum-and-rl/traces/band-14-functional-equations/functional-equation-strategy.md`
- `docs/specs/02-track-b-curriculum-and-rl/traces/band-34-logic/boolean-logic.md`
- `docs/specs/02-track-b-curriculum-and-rl/traces/band-38-algebra/group-axiom-audit.md`
- `docs/specs/02-track-b-curriculum-and-rl/traces/band-74-verified-goal/verified-goal-74.md`

Contract change: STYLE.md v2.7, the formula slot `~k` / `fN` (one slot, one
extension of L97). Nothing bigger was needed, so nothing is stopped at design
except the 74.15 edge list (below), which is a sibling requirement and not a
contract change.

## Summary

| stage | lanes | tool | status | slots | contract change |
|---|---|---|---|---|---|
| 14.3 | injective_collapse, surjective_missing_preimage, bijective_inverse_lookup | Lean | 3 `record` | `#k`, `@k`, `#(k)`, `?1`, `{= e}` in `u` | none |
| 34.3 | implication_variants | Python | `record` | `~1=f1 ~2=f2` | v2.7 formula slot |
| 38.3 | abstract_group_38_3, abstract_group_38_3_edge (one template group) | Python | 2 `record` | `#1=q1 &1=d1:list` | none (v2.6 structure slot) |
| 74.5 | verified_goal_74_5 | none | `none` | none | none; sibling 74.15 exists, needs a bracket edge list |

## 14.3 (band 14, Lean)

**Tool.** Band 14 is in bands 9-30, Lean only (§6.1, L04; not a dual band).
Python is also the wrong tool on the merits: the only program for
"$f(9x-7)=f(-x+9)$, solve for $x$" is `sympy.solve(sympy.Eq(9*x - 7, -x + 9), x)`,
which drops `f` and the injectivity hypothesis and does the stage's step (the
collapse) by hand. The Lean theorem keeps `h1 : Function.Injective f` and the
equation, and the proof `have h3 := h1 h2; linarith` is the step the stage
teaches.

**Shapes.**

| lane | statement | proof | `u` (uniqueness) |
|---|---|---|---|
| injective_collapse | `theorem t (f : ℝ → ℝ) (h1 : Function.Injective f) (x : ℝ) (h2 : f (L) = f (R)) : x = ?1`, 23 surfaces (one per (L-class, R-class) pair; 7 side classes: `a*x ± b`, `a*x`, `x ± b`, `-x ± b`, `x`, `-x`, a constant) | `have h3 := h1 h2` / `linarith` | `f := id` at `x := ?1` |
| surjective_missing_preimage | `(f : ℕ → ℕ) (h1 : Set.MapsTo f D C) (h2 : Set.SurjOn f D C) (h3 : f i = a) (h4 : f j = b) : f k = ?1` | `obtain ⟨n, h5, h6⟩ := h2 (show ?1 ∈ C by simp)` / `rcases h5 with rfl \| rfl \| rfl <;> simp_all` | `f` := the completed table (`[…].getD n 0`) |
| bijective_inverse_lookup | `(f : ℕ → ℕ) (h1 : Set.BijOn f D C)` + the table, `: {v ∈ D \| f v = t} = {?1}`, 3 surfaces | `ext n; constructor; rintro …; simp_all` | `f` := the table |

**read:** all three lanes are `kind: value`: injective `type: rational`,
`hole-type: ℝ`; surjective and bijective `type: int`, `hole-type: ℕ`. The
bijective block declares `wording: 1` (the `1` of `f^{-1}`).

**Bindings.** 23 bind lines for injective (a predicate per side-shape pair
over the question's `$f(L)=f(R)$`, `#k` to `sN`/`qN`, `@k` to `oN`); the
surjective and bijective lanes bind the carrier and table numbers to `qN`
(`#4=q1 …` reuses the domain as codomain where the template says "on
$\{…\}$").

**API calls.** None (Lean). Mathlib names: `Function.Injective`,
`Set.MapsTo`, `Set.SurjOn`, `Set.BijOn`, `Set.InjOn`, `List.getD`; tactics
`linarith`, `simp`, `simp_all`, `rcases`, `obtain`, `omega`, `norm_num`.

**Gaps and rules.** None needed. Two decisions:
- `f : ℕ → ℕ` with `Set.*On` on the stated finite sets, not `f : Fin 3 → Fin 3`:
  no hole type reads a `Fin 3` value (`lane_spec._parse_type`), and `Fin 3`
  states the set by its size, not as the question writes it.
- On the bijective surfaces whose question states no carrier, the statement
  uses the table's inputs onto the table's values (`Set.BijOn f {#7, #9, #11}
  {#8, #10, #12}`), so one `u` text serves all surfaces. The first version
  used `Set.InjOn` there and the `u` proof failed with "This simp argument is
  unused: Set.BijOn" (L57/L86).

**Exclusion.** `surjective_missing_preimage`: `exclude: search('Complete the
finite onto table', q)` (32/131 draws, 24%): the template states no domain
or codomain, so "onto" does not determine the value (H4-1).

**Carries over.** The injective surfaces cover every (L, R) class pair that
the builder can emit. Seeds 1-400 select only 12 of the 23 bind lines, so
the linter's probes cover 12; the other 11 were kernel-checked on the 3070
outside the linter (10 on real draws at seeds 457-4477, surface 19 on a
constructed question since it has no draw by seed 20000), all ok. The rest of band 14 (14.1-14.8,
other builders) asks other questions: nothing carries over without a new
design. The Lean idiom (hypothesis `Function.Injective f`, `u` by `f := id`)
carries to any "use injectivity to collapse" stage.

## 34.3 (band 34, Python, v2.7)

**Tool.** Bands 31-84: Lean if the probe passes. No Lean slot binds a formula,
and one signature per formula shape is impossible (357 distinct pairs of
formula shapes in 400 draws). Python with a formula slot computes the truth
table directly, which is the question's operation.

**Shape (one template, one program shape).**

```text
import itertools
rows = [((P, Q), ~1, ~2) for P, Q in itertools.product((0, 1), repeat=2)]
mismatches = [w for w, a, b in rows if a != b]
print(('equivalent', sum(a for w, a, b in rows)) if mismatches == [] else ('not_equivalent', len(mismatches), mismatches[0]))
```

**read:** `equivalent,trues=$0 => ('equivalent', $0)` and
`not_equivalent,mismatches=$0,wit=P=$1,Q=$2 => ('not_equivalent', $0, ($1, $2))`,
`type: record`. **Bind:** `~1=f1 ~2=f2`. **Exclude:**
`search('^Decide this', q)`, 54/400 (13.5%): the template asks nothing (H4-8).

**Contract gap and rule (STYLE v2.7).** A slot `~k` bound to `fN`, the N-th
formula the question states after a Greek letter and `=`, parsed with the
precedence of `core.boolean_expr.parse_expr` and filled as a Python
expression over 0/1: `!`→`not`, `&`→`and`, `|`→`or`, `^`→`!=`, `->`→`<=`,
`<->`→`==`. L97 extends to formulas (`lane_spec.formula_problems`, admission
reject `ungrounded_formula`); L82 refuses `~k` in Lean and binds `~k` to
`fN` only; `program_shape` folds a formula expression to one token `~`.
Implemented in `lane_spec.py`, `api_surface.py`, `emit.py`,
`lint_records.py`; tested in `tests/tool_records/test_formula_slot.py`
(41 tests on real draws; 16 mutations of the new checks, each killed).

**Alternatives and the evidence that rejected them.**

| alternative | rejected because |
|---|---|
| `sympy.logic` (`Implies`, `Equivalent`, `satisfiable`) | DROPPED in the API manifest (D-TOPIC); a parser from the question notation into sympy would still be a slot |
| `->` printed as `not a or b` | a material question states `!a\|b` beside `a->b`; both printed as one text on 93/400 draws, so the program compared a formula with itself (found by L97's first run: 93 grounding failures) |
| bitwise `~ & \|` on ints | `~1` is −2, not a truth value; `&` binds tighter than `==` |
| per-shape templates | 357 shape pairs in 400 draws |
| `##k` / `&k` | a formula has no numbers and no bracket structure |
| reading `T`/`F` as variables | `core.boolean_expr` reads `T`, `F`, `0`, `1` as constants; the reader refuses them (a fill error, never a misread) |
| Lean formula slot | no Lean lane needs it; out of the one-slot scope |

**API calls.** `itertools.product` (kept). One shape over 346 admitted draws.

**Carries over.** The reader finds formulas in 34.1-34.7 and 34.10-34.12
(10 stages, every draw of seeds 1-20) and nowhere else in 27,140 draws of
1305 substages. Each of those stages needs its own template (other
answers), but the slot is ready. 34.8/34.9 (quantifiers) state no `φ=`
formula. This is most of the "class C logic formulas" the gate names.

## 38.3 (band 38, Python)

**Tool.** Bands 31-84, probe. The answer is the first failing axiom in the
generator's order (closure, identity, inverse, associativity) at its
lexicographically least witness. A Lean statement has to state "least" per
witness and "every earlier axiom holds" per outcome, then refute the other
outcomes: the audit procedure restated, an arithmetic shadow (§6.1). The
probe fails; Python states the definitions.

**Shape (one template, both lanes).**

```text
import itertools
T = &1
Z = range(#1)
outside = [(a, b) for a, b in itertools.product(Z, repeat=2) if T[a][b] not in Z]
ids = [e for e in Z if all(T[e][x] == x == T[x][e] for x in Z)]
noinv = [x for x in Z if not any(T[x][y] == T[y][x] in ids for y in Z)]
print(('fails:closure', outside[0]) if outside else 'fails:identity' if ids == [] else ('fails:inverse', noinv[0]) if noinv else next((('fails:assoc', (a, b, c)) for a, b, c in itertools.product(Z, repeat=3) if T[T[a][b]][c] != T[a][T[b][c]]), ('group', len(Z))))
```

**read:** `group;n=$0`, `fails:closure@($0,$1)`, `fails:inverse@$0`,
`fails:assoc@($0,$1,$2)`, plus `type: fails:identity => label`. **Bind:**
`#1=q1 &1=d1:list` (the table ordered, rows as lists).

**Gaps.** None in the contract (the v2.6 structure slot binds the table).
The open issue is a judgment for the orchestrator: the check order and the
witness order are the generator's conventions, not stated in the question
(H4-11, H4-12). The answer is still a function of the question, and the
program states the convention in code, so the lanes are `record`. A model
that audits associativity before inverses gives a true answer that grades
wrong on 33/400 draws.

**Alternatives.** Lean (rejected above). A program per table size (rejected:
the structure slot covers 3×3 to 5×5 in one template). `sorted`/`min` over
the failing sets instead of `[0]`/`next` (same value; `itertools.product` order
already is lexicographic, so a sort would be decoration).

**API calls.** `itertools.product` (2 uses in one template). One shape over
400 draws.

**Carries over.** 38.2, 38.4, 38.5, 38.6 use the same builder
(`_b_axiom_audit`), the same question and answer format: the block applies
with the stage renamed (not built here). 38.1 and 38.7-38.18 ask other
questions. The pattern (`&k=dN:list` for a nested number table and a
definition check in comprehension form) carries to the 17 stages of class B.

## 74.5 (band 74)

**Status `none`.** No question of seeds 1-400 asks for the MST weight or
defines `u-v:w` (GENERIC, H4-15). The corrected sibling 74.15 exists and asks
it. A tool record belongs on 74.15.

**Designed program (for 74.15, not built).**

```text
import itertools
E = {(2, 3): 9, (3, 4): 17, (0, 1): 19, (1, 2): 3, (0, 3): 20}
V = {v for e in E for v in e}
print(min(sum(E[e] for e in T) for T in itertools.combinations(E, len(V) - 1) if all(any((u in S) != (w in S) for u, w in T) for r in range(1, len(V)) for S in itertools.combinations(V, r))))
```

Prints 48 for seed 1 (run locally). It checks the definition (a spanning
tree has |V|−1 edges and crosses every cut) and takes the minimum weight,
not Kruskal's steps.

**Gap.** The glued edge list `2-3:9;…` has no slot: `&k` reads bracket
structures only, and the number slots read the list flat (2, 3, 9, 3, 4, 17,
…). The format occurs in 4 stages (74.4, 74.5, 74.14, 74.15). **Proposal
(sibling requirement, not a contract rule):** the 74.15 sibling states
`E=[(2,3,9),(3,4,17),…]`, which `&1=d1:list` binds today (checked:
`question_structures("E=[(2,3,9),(3,4,17)].")` fills
`[(2, 3, 9), (3, 4, 17)]`), and the program starts
`E = {(u, v): w for u, v, w in &1}`.

**Rejected.** An edge-list reader for four stages (too narrow for a rule);
`##1` over all numbers regrouped by slicing (a contrived program, B2 class
"convoluted tour"); Lean (MST minimality over all spanning trees is beyond
the L52 kernel budget, and the list still has no slot).

**Carries over.** Bands 72-84 hold 222 stages; the gate named 74.5 as their
representative. The honest outcome: 74.5 does not carry a record, and the
QUESTIONS-71-84 census shows most old stages there are GENERIC or
LABEL-ONLY, so the tool records of this zone go on the siblings (74.11+).
This design fits the sibling family, not the old stages.

## API shape counts (api_coverage over the H4 admission)

`scripts/trace_design/api_coverage.py <scratch>/h4/adm` (the H4 admission
snapshot, 746 admitted Python rows):

```text
CALL itertools.product shapes 2 records 746 stages 2 bucket B4
BELOW itertools.product shapes 2 < min_shapes 3 bucket B4
```

`itertools.product` is the only manifest name the two Python lanes use: one
shape in 34.3 (a truth table over `(0, 1)`), one in 38.3 (pairs and triples
of the carrier). The BELOW line is a property of this four-stage snapshot; the
gate is meant for the whole admission, where other lanes also use
`itertools.product`. The 14.3 lanes are Lean and use no manifest name.

## Admission (G6)

`admission admit --bands 14-74 --seeds 1-400 --stages 14.3,34.3,38.3,74.5
--tools python,lean --family <the 4 files>`: 1600 draws, 1114 admitted,
86 `template_excluded` (14.3 surjective "Complete the finite onto table" 32,
34.3 "Decide this" 54), 400 `status_none` (74.5). Lean: 211 distinct bodies
on the 3070, 0 failed. Exemplars: 30 match, 0 mismatch. No other reject code.

The first run reported 1200 draws: a selected stage with no lane block (74.5)
was never drawn, because `cmd_admit` took its stage list from the lane
blocks. Fixed in `admission.py` (the `--stages` list is drawn whole) with a
test in `tests/tool_records/test_multi_generator_draws.py`, falsified (the
old loop fails the test).

## Hand read (G7)

Script `<scratch>/h4/g7_read.py`, output `<scratch>/h4/g7_read.txt`. It
renders 5 admitted rows per lane (every fifth of the lane's rows by seed) in
the SmolLM2 form, `RecordFormat(RecordFormatConfig(mode="think_boxed"),
"<|endoftext|>").render_tool`, and recomputes the answer of EVERY admitted
row with code that shares nothing with the lane blocks: a `Fraction` solve of
`f(L)=f(R)` for injective, the missing value of `{0,1,2}` for surjective, the
inverse lookup for bijective, `core.boolean_expr.eval_expr` for 34.3, and a
loop audit in the generator's order for 38.3. Result: 1114 of 1114 recomputed
answers equal the boxed guess (injective 149, surjective 99, bijective 120,
34.3 346, 38.3 325 + 75).

The 30 printed records were read by hand, with the answer worked by hand for
each (for example 38.3 seed 339: `T[T[1][3]][4] = 1`, `T[1][T[3][4]] = 3`,
and no earlier triple fails).

| lane | the program or proof is the question's operation | parked literal | no-op call | contrived tour | note |
|---|---|---|---|---|---|
| injective_collapse | yes: injectivity collapses the equation, `linarith` solves it | no | no | no | |
| surjective_missing_preimage | yes: `SurjOn` gives a preimage of the missing value, cases on it | no | no | no | |
| bijective_inverse_lookup | the statement transcribes the question; the proof is a lookup and does not need `h1` (BijOn) | no | no | no | the lookup is the generator's defect (H4-3), not the record's |
| implication_variants | yes: both truth tables over the four rows | no | no | no | the canonical printer writes `not Q and (not P)` (second operand in parentheses); legal and deterministic, left as it is |
| abstract_group_38_3 (+ edge) | yes: the four definitions checked in the audit order | no | no | no | |

Fixes from the hand read: none to the programs or proofs. One new
generator defect filed (H4-17: 147 of 400 34.3 draws have a constant φ).
Fixes made earlier in the work, before the hand read: `->` printed as `<=`
(L97 found the material collapse), `T`/`F` refused as variables, the
bijective statement on carrier-less surfaces (`Set.BijOn` on the table).
