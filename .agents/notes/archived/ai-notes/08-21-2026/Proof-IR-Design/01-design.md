# The Proof IR — design

**2026-08-21.** the maintainer's ruling, when asked how to reach AIME/MATH: *"Design the
proof IR first."* The post-training **run** is deferred — the current pretraining
run is a long way from completion — so this is design and build, not launch.

This document is the design. Everything numeric in it was measured today on this
tree; the measurement scripts are named at each claim.

---

## 1. Why this exists

`src/olympiad_data/ir/` turns a GSM8K word problem into a typed record that
**computes** its own answer, and certifies it by re-executing the DAG and
perturbing every input. It works: 25,162 records in the band-85 pool, 151 tests
green, zero trace-shape conflicts over 1,500 draws per lane.

It cannot be pointed at MATH or AIME. Three separate walls:

1. **`convert_gsm8k.py` is a program lifter, not a solver.** GSM8K ships a
   verified arithmetic program in its answer field (`<<48/2=24>>`). AIME ships a
   3-digit integer. There is no program to lift.
2. **The executor has one sort.** `expr.py:357` — `Fraction`, ops
   `+ − × ÷ % ^` and `gcd lcm min max abs floor ceil`. No booleans, no sets, no
   symbols, no quantifiers, no branching. `ir/CLAUDE.md` already says it:
   *"no proof IR exists; the executor is arithmetic-only — do not fake it."*
3. **Most of AIME is not a computation.** Measured below: roughly 80% of AIME
   derivations contain at least one step that is a *justified claim*, not
   something a re-execution oracle can run.

But the reason to build this is not AIME. It is that **59 stages of our own
curriculum prove things, and nothing checks the proofs.**

---

## 2. What we measured today

### 2.1 The verb explosion

`scratchpad/verb_census.py` — every registered stage, one generator each,
`generate(difficulty=1.0)`, collect `ReasoningStep.operation`. 1,116 stages, 0
errors.

> **406 distinct operation tags. 267 of them (66%) appear in two stages or fewer.**

Top of the distribution: `given` 819, `goal` 786, `check` 755, `answer` 745,
`route` 625, `eval` 508, `claim` 297, `rw` 293, `verified_by` 272,
`prove_leaf` 245, `case` 206, `gate` 206. The tail includes `ceva` 1,
`menelaus_magnitude` 1, `inversion` 1, `cross_ratio` 1, `s13` 1.

This is not a language. It is 406 strings with no closed grammar. And it is open
by construction — `trace_dsl.py` exports `register_op`, so any generator can add
tag 407 at import time. Compare the arithmetic IR: **one** node type (`Relation`)
and six operators cover all 25,162 records.

### 2.2 The migration surface

`scratchpad/payload_census.py` — same sweep, decoding `Problem.cert_payload`.

| | stages | share |
|---|---:|---:|
| no `cert_payload` at all | 627 | 57% |
| payload present but **flat** (ad-hoc keys) | 289 | 26% |
| **structured** (carries `leaves` or `checks`) | 200 | 18% |

The 200 structured stages are exactly bands 57–62 and 71–84, at 100% of each
band. Band 27 is 10/13. Everything else is essentially zero.

> **Bands 24, 25, 26, 28 — the proof-machinery bands — are 0/15, 0/15, 0/14,
> 0/15. Fifty-nine stages of genuine proof reasoning with no structured record
> at all.**

Their oracles recompute by regex over the rendered prose. The atom manifest
documents one case against itself: `proof.descent.infinite_descent` is
`status: partial` because `oracles/number_theory.py:1458` certifies the descent
step by substring-matching the phrase `"x=2z forces y even"`. A string compare
standing in for a proof obligation.

Payload key-shapes fragment the same way the verbs do: 112 stages share one
shape, then a tail of one-offs (`A,answer,family,stage`; `H,answer,family,n,stage`;
`a,answer,b,family,substage`).

### 2.3 What already exists to build on

This is the good news, and it is substantial.

- **`traces/tools/obligations.py`** defines `VerificationObligation(kind, payload)`
  and `VerificationResult(VERIFIED | REFUTED | UNKNOWN | UNAVAILABLE | ERROR)`.
- **`traces/tools/z3_backend.py:688`** implements nine kinds:
  `crt_compatibility`, `simple_graph_degree`, `modular_branch_exhaustive`,
  `finite_function_table_consistency`, `linear_diophantine_gate`,
  `finite_branch_partition`, `inequality_equality_case`,
  `bounded_counterexample_search`, `substitution_legality`.
- **`traces/tools/z3_isolated.py`** runs every obligation in a *spawned* worker
  subprocess, because z3 `abort()`s natively on ill-typed formulas and killed a
  run at 3.78M steps. Workers are `threading.local`.
- **`oracles/verified_goal.py`** holds a per-`op` recompute dispatch table — 110
  breadth ops merged from seven `_ops_*.py` modules.
- **`oracles/proof_graph.py`** already builds and checks a dependency DAG from
  `claim` / `depends_on` / `assemble` / `verified_by`.
- **`generators/base.py`** already ships `ReasoningStep(content, operation,
  justification)`.

Three of those obligation kinds are *exactly* the proof primitives needed:
`finite_branch_partition` is case-split disjointness+exhaustiveness,
`modular_branch_exhaustive` is residue casework, `bounded_counterexample_search`
is a bounded universal claim.

And band 24.6 renders the obligation payload **as text, without discharging it**:

```
branch: n mod 9 in {0,1,2,3,4,5,6,7,8}
case: n==0 mod 9 -> n^3==0^3==0==0 mod 9        (x9)
branch_exhaustive: modulus=9; residues={0,1,2,3,4,5,6,7,8}
```

That last line is verbatim the payload of
`obligations.modular_branch_exhaustive(modulus, residues)`. Nothing calls it.

**`justification` is `None` on every step of every band sampled.** The field
exists and nothing fills it. That is the whole defect in one line: the operation
tag is structured, the content is not, and the justification is empty.

### 2.4 AIME and MATH, measured

Downloaded and verified on disk: `data/raw/aime_aimo_validation.jsonl` (90
problems, AIME 2022–2024 I/II, from `AI-MO/aimo-validation-aime`) and
`data/raw/math500.jsonl` (500 problems with `subject`/`level`, from
`HuggingFaceH4/MATH-500`).

AIME category frequencies (n=90, **hand-classified, single rater, directional
not audited**): combinatorics 33%, geometry 29%, number theory 23%, algebra 17%,
**explicit casework 29%**, **search/construction 12%**, logs/trig 8%,
polynomial/Vieta 7%, probability 7%, complex 6%, inequalities 6%,
sequences/induction 4%, functional equations 0%.

The two numbers that decide the scope of this design:

> **~39% of AIME needs explicit case branching or a constructed object.**
>
> **~80% of AIME derivations contain at least one step that is a justified
> deductive claim, not a re-executable computation.**

Token budget, measured with the project's real tokenizer (`bigcode/starcoder2-15b`):
AIME problem text alone is median 95 / p90 175 / max 421 tokens. MATH is median
50 / p90 121 / **max 785 — over the whole 512 ceiling on the statement alone**.
Five hand-written illustrative traces ran 151–371 trace tokens.

> **AIME does not fit the 512 ceiling.** Median total lands 350–550 before the
> hard cases. This is a property of the d512 seed, not of the design; the proof
> IR targets the relaxed-budget derivation post-stage.

---

## 3. The design

### 3.1 One sentence

**The proof IR is the typed source record behind the trace we already emit** —
`operation` becomes a node kind, `content` becomes a typed payload, and
`justification`, currently `None` everywhere, becomes the discharged obligation.

Existing bands keep their rendered text and gain a certified typed source,
exactly as GSM8K's `<<calc>>` chain became `Relation`s without changing GSM8K.
That is what makes this testable against 600+ existing stages before AIME ever
enters — which is the only honest way to know it works.

### 3.2 Committed decisions

**D1 — The proof IR embeds the arithmetic IR; it does not replace it.**
`eval:` / `rw:` / `compute:` lines stay `Relation`s over `Fraction`. 508 stages
use `eval`. A proof interleaves computation and claims, and the computation half
is already solved and already certified.

**D2 — The proposition language is exactly what the backends can decide.**
`Prop` is a typed AST, never a string. It admits comparison (`= ≠ < ≤ > ≥`),
divisibility (`∣`), congruence (`≡ mod m`), membership (`∈` over finite sets),
the connectives (`∧ ∨ ¬ →`), and **bounded** quantifiers (`∀x∈S`, `∃x∈S`) only.
Unbounded `∀` over ℤ is not expressible as a leaf — it is reachable only through
`CaseSplit` (residues) or `Induction`, which are their own node kinds with their
own obligations. **No node exists that nothing can check.** This is the rule that
stops the Prop language from drifting into wishful notation.

**D3 — A rule is admissible only if it is registered with a discharge function.**
This is the closure that ends the 406-verb explosion. Same gate shape as
`tests/generators/test_verified_goal_steps_coverage.py`: an op with no renderer
emits no lines and silently unlearns a stage; a **verb with no rule is a claim
nothing checks**. Two tests, not one: every rule has a discharge function, and
every rule has a *refutation fixture* — a crafted bad input it must reject.

**D4 — `UNKNOWN` is not `VERIFIED`.** Inherited from `z3_backend`'s existing
policy (absent z3 → `UNAVAILABLE`, never `VERIFIED`). Fail-closed everywhere.

**D5 — The discharge backend stays independent of the builder.**
`oracles/probability_stats.py` and `oracles/discrete_structures.py` deliberately
use independent reimplementations (`_independent_finite.py`) rather than the
generator's `exact_finite.py`, so a shared bug cannot double-confirm an answer.
A proof IR that let the generator and the checker share one evaluator would
destroy that property. Do not let the convenience of a single `Prop` evaluator
erase it.

**D6 — The perturbation contract splits into three obligations, not one.**
This is the most important part of the design, and the AIME survey and the
existing curriculum audit arrived at it independently.

The arithmetic IR's `ir_perturbation` says: move a fact, the answer must respond.
For proofs that single check is both too weak and unsound. It becomes:

| obligation | what it catches | status |
|---|---|---|
| **`premise_relevance`** — drop a premise from a step, the step must **stop** discharging | ceremony. A premise that changes nothing was decoration. This is the automated detector for the failure mode this project keeps hitting. | new |
| **`instance_validity`** — a perturbed instance must satisfy a per-fact validity predicate *before* its answer is compared | perturbing "three mutually externally tangent spheres" or a cyclic quadrilateral can produce a geometrically impossible configuration. Comparing answers across an invalid instance is a false signal. | new |
| **`case_invariance`** — a perturbed instance must stay in the same case branch | a perturbation can silently cross a discriminant sign or a case boundary, so the rendered derivation is no longer the correct one for the perturbed instance. | new |

`case_invariance` pays twice. It is *also* the detector for the defect class
`CLAUDE.md` flags as known and undetected: *"The exact-question collision test
catches same-question→different-answer. It does NOT catch
same-question→different-trace-shape. That gate needs building."* One mechanism,
two payoffs.

**D7 — The renderer maps nodes onto the existing verb surface.** No trace text
changes for any existing stage. Adoption is incremental, band by band, and a
band that has not migrated is visibly unmigrated rather than silently different.

**D8 — Scope, stated plainly: this does not make AIME representable.** ~80% of
AIME needs a claim step no backend can decide, and AIME does not fit 512. What
the proof IR makes representable is the **bounded, finite and modular slice** —
which is most of our own bands 24–28, a real slice of MATH L1–3, and the AIME
number-theory and disguised-search problems. Anything beyond that needs
autoformalization, which is a research problem and not this design.

### 3.3 Node types

```
Hypothesis(name, prop: Prop, provenance)
    the proof analogue of Fact. Grounded to a question span — but the grounding
    predicate generalizes from "the span contains this number" to "the span
    states this proposition", which is the one genuinely new grounding problem.

Relation(target, expression)                      # UNCHANGED, imported as-is
    the arithmetic IR's node. Computation inside a proof.

Step(name, prop: Prop, rule: RuleId, premises: tuple[str, ...], args)
    the proof analogue of Relation. `premises` are names of prior Hypotheses,
    Relations or Steps — the dependency edge that `Relation` gets for free by
    name reference and that proof steps currently do not have at all
    (`depends_on` appears in only 81 of 1,116 stages).

CaseSplit(name, prop, scrutinee, cases: tuple[Case, ...], coverage: Coverage)
    coverage discharges via finite_branch_partition or
    modular_branch_exhaustive. Case order is canonical (ascending residue /
    sorted branch key) so trace SHAPE stays determined by the question — the
    pretraining contract's hard requirement.

Induction(name, prop, var, base: int, hyp: weak|strong, base_step, ind_step)
    two sub-obligations, both required.

Goal(name)
```

The mapping from today's top verbs is near one-to-one, which is the evidence that
this is a small closed core rather than an invention:

| today | proof IR |
|---|---|
| `given` (819) | `Hypothesis` |
| `goal` (786) | `Goal` |
| `claim` (297), `lemma` (87) | `Step` |
| `eval` (508), `rw` (293), `compute` (94) | `Relation` — existing IR, unchanged |
| `case` (206), `branch_exhaustive` (21) | `CaseSplit` |
| `check` (755), `verified_by` (272), `prove_leaf` (245) | the discharge record |
| `depends_on` (81) | `Step.premises` |
| `route` (625), `recognize` (70) | **RL selection metadata, not proof content** |

`route` and `recognize` deserve the emphasis. They name the tactic, which the
pretraining contract requires (*"the question fixes the procedure"*), and they
are the RL action label. They are not proof steps and must not acquire an
obligation.

### 3.4 Discharge

```
discharge_record(record) -> DischargeReport
```

Every `Step` builds its rule's obligation and routes it to a backend:
`z3_isolated` (the nine kinds), a recompute oracle (the 110 `verified_goal` ops),
or exact arithmetic. Every `CaseSplit` additionally discharges coverage. Every
`Induction` discharges base and step. `UNKNOWN` fails the record.

### 3.5 The validator battery

Mirrors the arithmetic seven, plus the three new perturbation obligations:

| check | catches |
|---|---|
| `proof_defined_before_use` | forward refs, duplicate names, goal not a node |
| `proof_all_steps_discharged` | any step whose obligation is not VERIFIED |
| `proof_hypotheses_grounded` | a hypothesis the question does not state |
| `proof_no_dead_steps` | nodes off the goal path |
| `proof_premise_relevance` | **ceremony** — a premise that changes nothing |
| `proof_instance_validity` | perturbation into an impossible instance |
| `proof_case_invariance` | perturbation across a case boundary; **and same-question→different-trace-shape** |
| `proof_case_coverage` | a case split that misses a case |
| `proof_goal_reached` | the goal is not the conclusion of any step |
| `proof_round_trip` | render → parse → render textually stable |

---

## 4. What this can and cannot verify

Stated up front so no one has to discover it later.

**Can:** finite and bounded claims — residue casework, bounded universal claims,
finite branch partitions, CRT compatibility, linear Diophantine solvability,
finite function tables, bounded enumeration, and every arithmetic chain the
existing executor already handles. That covers most of bands 24–28 and a real
slice of MATH L1–3.

**Cannot, and will report as `UNKNOWN` rather than pretend:** unbounded universal
claims outside induction/casework; general symbolic algebra (no general symbolic
engine exists on the generation path — sympy appears in exactly two oracle files,
and `utils/exact_polynomial.py` is 126 lines, univariate, power-rule and affine
substitution only); synthetic geometry lemmas; bijective combinatorics;
generating functions; anything requiring a constructed object.

**Cheapest extensions after the core**, ranked by unlocked/difficulty:
(1) modular ops — `%` already exists, extending to order/CRT is incremental;
(2) a bounded-enumeration node — a *computation*, fully re-execution-verifiable,
and it converts disguised-search casework into IR-shaped search;
(3) symbolic variables plus linear/quadratic solving — medium cost, but it is the
substrate everything else bottoms out in.

---

## 5. Build order, with gates

Each phase has a gate that must be green before the next starts. No phase is
"done" on inspection.

| # | phase | gate |
|---|---|---|
| 1 | `proof/prop.py` — the Prop AST, parser, canonical renderer | round-trip fixed point on a seeded fuzz; every constructor rejects a crafted malformed input |
| 2 | `proof/schema.py` — the node types | every field validated at construction; floats rejected as the arithmetic IR does |
| 3 | `proof/rules.py` — the closed rule registry | **two** tests: every rule has a discharge fn; every rule has a refutation fixture it must reject |
| 4 | `proof/discharge.py` — backend routing over the existing obligations | the nine z3 kinds reachable and fault-isolated; `UNKNOWN` fails closed |
| 5 | `proof/validators.py` — the ten checks | each check has a crafted BAD record it must reject and a good one it must pass, matching `tests/ir/test_typed_ir.py`'s discipline |
| 6 | `proof/render.py` — onto the existing verb surface | byte-identical output to the current renderer for a migrated band |
| 7 | migrate band 24.6 (`modular_branch_exhaustive` is already in its trace) | its `branch_exhaustive` line actually discharges; tamper cases refuted |
| 8 | migrate bands 24–28 (59 stages, currently 0 structured) | every stage carries a typed record; the prose substring-match at `oracles/number_theory.py:1458` is deleted, not wrapped |
| 9 | lift the 200 structured stages (`leaf = {id, op, args, value}` → `Step`) | mechanical; existing recompute dispatch reused |
| 10 | MATH L1–3 conversion | same certification bar as GSM8K: every given consumed, perturbation sound, gold answer matches |

Phases 1–6 are the proof IR. Phases 7–9 are what proves it works, on our own
data, before any external dataset. Phase 10 is the first new seed.

---

## 6. Open questions

1. **Hypothesis grounding.** "The span states this proposition" is a genuinely
   harder predicate than "the span contains this number", and it is the one part
   of the design with no existing analogue to copy.
2. **Where does the validity predicate come from?** `instance_validity` needs a
   per-fact well-posedness check. For our own generators the builder knows it.
   For an imported MATH problem, nobody does.
3. **Does `case_invariance` actually fire on the known trace-shape defect?**
   It should detect the 31 stages the 2026-07-26 re-measure flagged. Until it
   is run against them, that is a prediction, not a result.
4. **The 512 ceiling.** Proof traces will exceed it. The derivation post-stage
   has a relaxed budget, but the seed does not, and which bands go where is
   unsettled.
5. **Migration cost of tier 3.** 627 stages have no record at all. Phases 7–9
   cover 259 of them. The rest is unscoped.

---

## 7. Provenance of every number here

| claim | source |
|---|---|
| 406 verbs / 267 singletons / 1,116 stages | `scratchpad/verb_census.py`, run 2026-08-21 |
| 627 / 289 / 200 payload split; bands 24-28 at 0 | `scratchpad/payload_census.py`, run 2026-08-21 |
| 25,162 pool; lanes 7,667 / 7,086 / 4,630 / 5,779 | `load_ir_pool()`, run 2026-08-21 |
| 151 IR tests green | `pytest tests/ir tests/generators/test_ir_bridge.py tests/certification/test_ir_trace_oracle.py -q -p no:randomly` → 151 passed, 16.64s |
| 1,252 atoms over 15 files | `grep -c '^  - id:' configs/atoms/*.yaml` |
| nine z3 obligation kinds | `traces/tools/z3_backend.py:688` |
| AIME/MATH categories, 39%, 80% | hand-classification of 90 AIME problems, **single rater, directional** |
| token budgets | `bigcode/starcoder2-15b` over `data/raw/*.jsonl` |
| 5 illustrative trace lengths | hand-written, **illustrative, not a population estimate** |
