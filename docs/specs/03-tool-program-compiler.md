# Spec 03: the tool program compiler

Status: PROPOSED 2026-09-29; Phases 1-7 landed by 2026-10-06 except T-005, T-210, T-505, T-606 (see tasks.md). Owner: the maintainer. Author: Claude (orchestrator).
Tasks: [03-tool-program-compiler/tasks.md](03-tool-program-compiler/tasks.md).
Amends: [Spec 02](02-track-b-curriculum-and-rl.md) §6.3 (the compiler) and
work packages P-04/P-05; [traces/STYLE.md](02-track-b-curriculum-and-rl/traces/STYLE.md)
(lane blocks, §8.4); [traces/DESIGN-GUIDE.md](02-track-b-curriculum-and-rl/traces/DESIGN-GUIDE.md).

## 1. Why

**Maintainer ruling, 2026-09-29: stop building stages. Build a metaprogramming
layer, and move every existing stage onto it.** The DSL channel has one: typed
constructors in `trace_dsl.py` make a wrong trace impossible to write. The tool
channel has none. An agent types each program by hand as a text template, and
the lint catches mistakes afterward. The measured cost of that path:

| measure (2026-09-29, HEAD `42dcba9`) | value |
|---|---|
| lane blocks (stage, lane, tool) | 1,342: 918 Python, 424 Lean |
| Python program templates (per question template and variant) | 4,827 |
| distinct program shapes (`api_surface.program_shape`) | 1,055, of which 488 occur once |
| distinct API call patterns over those templates | **111** (89 callables) |
| Lean blocks by kind | 281 value, 64 verdict, 53 value+verdict, 26 claim |
| negative examples in DESIGN-GUIDE §5 | 19, each a mistake a constructor could have prevented |
| admitted bodies whose stdout depends on the hash seed | 79 of 6,000 (35.1, 35.11); 14 more print sets in table order |
| agent time per hard stage | about 1 hour (H4: 4 stages in 73 min) |

The gap between 1,055 shapes and 111 call patterns is the key fact. Most of
the hand work is transcribing each question's expression into Python, template
by template. The operations applied to it are few.

This layer was proposed twice and deferred twice: Spec 02 §6.3 planned "one
compiler from the typed IR", but only 9 generator families emit IR; and STYLE
v2.2's review listed "C-13 op-registry lowering" as out of scope (STYLE §13).

## 2. Goals

1. A lane states **what to compute**, not the code: `op: expand(m1)`.
2. A **transcriber** turns the question's math spans, structures, formulas,
   numbers and letters into typed values and Python/Lean expressions. The
   question is the only source of data, so grounding holds by construction.
3. An **op table** (about 100 ops, derived from the 111 call patterns) owns,
   per op: its Python emitters (the program shapes), the canonical print, the
   Lean statement form and proof recipe where one exists, and a parity test.
4. The compiler emits the **record in the ruled shape** (§3.1), with the
   `<tool_response>` computed by running the emitted program.
5. Rules that are lint checks today become **true by construction** in op
   lanes: straight-line (L23), read-once inlining (L28), grounding (L30, L93,
   L97), one print, canonical print (§3.5), L95 form.
6. The "3 or more shapes per useful API call" rule becomes a property of the
   op table, measured once, not chased per lane.
7. **Every existing lane block moves** onto op lanes, with a proof of
   equivalence per band (§3.8). Raw templates remain only as a marked escape
   hatch.

## 3. Design

### 3.1 Record shape (maintainer rulings, 2026-09-29)

```
<question>
<tool_call>
<function=python>
<parameter=code>
<program>
</parameter>
</function>
</tool_call>
<tool_response>
<stdout, final newline removed>
</tool_response><|endoftext|>
```

The response is the model's guess of the real output and carries the answer
weight. No `\boxed{}`, `<think>`, step tokens, `<|S|>`, `<|A|>` or JSON in a
tool record. `<think>`, `</think>`, `<tool_call>`, `</tool_call>` are added
tokens; the rest is text in the Qwen3-Coder notation. `<question>` is the
draw's question with no tool phrase (R-10). A Lean response is the real kernel
output, empty on success, and the answer weight sits on the value in the
statement (R-1).

### 3.2 Pipeline

```
draw (question, DSL answer)
  -> transcriber: QuestionAtoms {m1.. math spans, d1.. structures, f1.. formulas,
                                n1.. numbers, v1.. letters}, typed
  -> lane `op:` line, e.g. expand(m1)  |  set_ops(d1, d2)  |  least_n(not_prime(poly(m1)))
  -> op table: pick emitter k by the draw key (the alt= rule, STYLE §8.4.3)
  -> program text (Python) or theorem + proof (Lean)
  -> execute (pyexec, Lean pool) -> stdout / verdict
  -> checks: stdout read as the DSL answer equals the DSL answer (L85);
             response canonical (§3.5)
  -> record in the §3.1 shape
```

### 3.3 The op table

A package `src/olympiad_data/tool_records/ops/`. One registry, one entry per
op, each entry a typed object:

- `name`, `params` (typed: `Expr`, `Eq`, `Symbol`, `Int`, `Rational`,
  `Structure`, `Formula`, `Label`), `result_type` (the comparator type).
- `python_emitters`: a list of functions `(args) -> program text`, one per
  honest program shape. Each emitter produces straight-line code with every
  argument inlined where read once; it cannot reference anything but its
  arguments.
- `printer`: the canonical print of the result type (§3.5), applied by the
  compiler, not by the emitter.
- `lean`: optional `(statement_builder, proof_recipes)`.
- `parity`: a test that runs every emitter on seeded inputs and requires the
  same printed output.
- `why`: one line on what the op teaches, and which question words ask for it
  (the check against API tours, DESIGN-GUIDE N-9).

### 3.4 Lane block v3

```
stage: 6.2.4
lane: cancelling_middle
tool: python
op: expand(m1)
```

`m1` names the first math span of the question after the transcriber reads
it. Other references: `d1` (structure, v2.6), `f1` (formula, v2.7), `n1`
(number), `v1` (letter). A lane may give several `op:` lines keyed on the
question template (as bind lines are today). `read:`, `type:` and `alt=`
become op-table properties; a lane may override `read:` only with a reason.

### 3.5 Canonical print

The compiler wraps the result: sets and dict keys sorted, sympy sets through
`FiniteSet`, tuples of those recursively, labels as bare words. A lint rule
(the next free number, L98 at `42dcba9`) runs every Python body under two hash
seeds and requires equal stdout, and requires every printed set display in
sorted order. Raw-template lanes are held to it too.

### 3.6 Lean

Statement kinds from the 424 existing blocks (value, verdict, value+verdict,
claim), each a builder: `value` -> `theorem t : <expr> = <v>`, `IsLeast`,
`IsGreatest`; `verdict` -> the decided proposition or its negation; `claim`
-> the stated fact. Proof recipes are named tactic scripts (`decide +kernel`,
`norm_num`, `interval_cases` + `norm_num`, injective collapse + `linarith`,
...) inventoried from the existing `proof:` lines (T-105). The kernel budget
(L52) and allowed axioms still apply.

### 3.7 Escape hatch

A raw template stays legal when no op fits, with a `why-raw:` line naming the
missing op. The lint counts raw lanes per band; the count may only go down.

### 3.8 Migration contract

Baseline: an admission of every band at `42dcba9`, seeds 1-400, both tools
(T-101). A band is migrated when its op-lane admission, keyed by
(stage, lane, seed, tool):

- admits every key the baseline admits, or names each lost key with a reason
  (a D-item, a form-reject, a ruling);
- gives the same DSL answer on every key;
- gives a program whose stdout differs from the baseline only where §3.5
  changed the print, each such key listed;
- passes lint with 0 violations and does not raise the band's raw-lane count.

## 4. Non-goals

- Changing any generator (R1; the run-first repair policy). Question defects
  are filed in the repair queue, as today.
- The DSL channel, NL thinking traces, training runs, RL.
- Finishing Spec 02's generator-IR compiler (alternative A below).

## 5. Open rulings (the maintainer)

| id | question | blocks |
|---|---|---|
| R-1 | What a Lean `<tool_response>` holds (empty, fixed text, `#print axioms`, a `#eval` of the value), and where the answer weight goes **RULED 2026-09-30:** the real Lean output (empty on success); the answer weight goes on the value in the statement. | Phase 2 Lean tasks, Phase 6 |
| R-2 | 34.3 and 38.3 lanes (hidden check order, D-40/D-41): admit to the pool, or hold until a sibling states the order | their migration |
| R-3 | `->` printed as `<=` (v2.7) or `(not a) or b` **RULED 2026-09-30:** `<=`. | the formula op |
| R-4 | `&k` defaults (v2.6): names as `str`, no sympy variant; verdict labels **RULED 2026-09-30:** the v2.6 defaults. | the structure ops |
| R-5 | `<think>` in SmolLM2 DSL records: keep or drop | record_format config (not this spec's code) |
| R-6 | stages 2.95-2.98: tool lanes here or the NL run | their migration |
| R-7 | The weight of the `<tool_response>` content. Spec 02 C-08 gives tool records no upweight (`trainer.tool_answer_weight` 1.0), because the old `<|A|>` span repeated a value the statement already held. In the §3.1 shape the response is the only answer and no longer a copy. Keep 1.0, or weight it like the DSL answer **RULED 2026-09-30:** weight it like the DSL answer (`tool_answer_weight` follows `answer_weight`). | the first SmolLM2 tool run |
| R-8 | Ecosystem fit of the §3.1 record (orchestrator, 2026-09-30, from the maintainer's question "would Anthropic ship this?"). In the Qwen3-Coder and Hermes chat templates the call sits in an assistant turn, the runtime writes `<tool_response>` in a tool (or user) turn, and the assistant then answers in words; a tools schema is declared in the system turn. Our record has no roles, no tools schema, the model writes the response itself, and the record ends at `</tool_response>`. Options: (a) keep the bare record for pretraining (the response prediction is an execution world-model objective, which the ecosystem does not train but also does not contradict), and add the chat-role wrapper and a short final answer turn only in the SFT stage; (b) wrap now in ChatML (`<\|im_start\|>`/`<\|im_end\|>` are already SmolLM2 special tokens), response in a tool turn, then a one-line answer. Orchestrator recommendation: (a), and make `</tool_call>` a stop string at eval so the runtime can inject the real stdout | the SFT recipe; none of Phases 2-7 |
| R-9 | Decimal answers print a fraction (`decimal` not taught). **RULED 2026-09-30:** teach `decimal` (tasks T-009) | bands 3-4, 6.21 |
| R-10 | The tool phrase in the question. **RULED 2026-09-30:** removed; the question is the draw's question (tasks T-010) | every tool record |
| R-11 | Stages that only add digits or decimal places. **RULED 2026-09-30:** collapse them, a few orders of magnitude per stage (tasks T-011) | the SmolLM2 schedules |

## 6. Alternatives considered

- **A. Finish Spec 02 §6.3: compile each generator's typed IR.** Only 9
  families emit IR; the other ~1,000 generators would each need an IR emitter,
  which edits old generators (against R1 and run-first) and couples every
  record to generator code. Rejected.
- **B. Keep text templates, add lint.** The current path. Every lint rule
  catches a mistake after an agent made it; DESIGN-GUIDE §5 grew to 19
  negatives in one day, and the hash-order defect passed every lint.
  Rejected as the main path; kept as the escape hatch (§3.7).
- **C. An op table over a question transcriber (chosen).** The 111 call
  patterns bound the table; the transcriber reuses `comparator.dsl_to_python`,
  `lane_spec.question_structures` (v2.6) and the v2.7 formula reader.

## 7. Gates

| id | gate | evidence |
|---|---|---|
| S3-G1 | baseline admission of every band captured, digests recorded | T-101 |
| S3-G2 | transcriber round-trips every math span of seeds 1-400 of bands 2-6 (parse, print, reparse equal) with a listed residue | T-202 |
| S3-G3 | every op's emitters pass parity; the table covers >= 90% of the 4,827 templates | T-306, T-307 |
| S3-G4 | pilot bands (35, 14.3, 34.3, 38.3, 6.2) migrated under §3.8 | Phase 5 |
| S3-G5 | every band migrated under §3.8; raw-lane count reported | Phase 7 |
| S3-G6 | the trainer reads the §3.1 shape end to end: a pool row tokenizes, its answer mask covers exactly the response content, eval reads the response | T-202 to T-209 |
