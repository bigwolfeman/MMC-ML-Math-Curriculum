# V2 data contract

Status: specified, implementation not started

## Terms

A **task** is a mathematical question with typed givens and a required result.
A **setup** includes that task plus every model-visible instruction that fixes
its solution procedure and output representation. A **program** is the ordered
sequence of mathematical operations for that setup. A **trace** is the canonical
text rendered from the program and its intermediate results. A **shape** keeps
operation kinds, argument structure, dependencies, scope and order, while
abstracting incidental names and values.

A deterministic procedure may have data-dependent branches or loop counts.
Euclid's algorithm takes different numbers of steps for different inputs. For
one complete setup, those branches are fixed by the inputs and procedure.
R01 does not require every numeric instance in a family to have equal length.

## D01: functional target generation

The contract is:

```
canonical_target = render(execute(plan(visible_setup)))
```

After the setup is frozen, none of these stages may read RNG state, wall time,
worker identity, generator order, mutable spinner counters, hidden stage IDs,
or an independently sampled method flag. Record backend and renderer versions
in provenance. They select the dataset version, not an undisclosed per-example
choice within that version.

A source generator may randomly choose inputs, an explicit method, presentation
of the question, and a numeric domain before it freezes the visible setup.
Those choices must either appear in the visible setup or leave the target
unchanged. The post-spin, model-visible prompt is the final collision boundary.
Two records with identical model-visible input tokens must have identical target
tokens in a dataset version. Two paraphrases of one semantic setup must retain
its canonical mathematical target.

A method instruction must describe mathematics. "Eliminate x before y" is
acceptable. `stage=28.1`, an opaque family ID, a seed, or a hash cannot serve as
a method cue. Different output representations require an explicit visible
instruction. Do not append a random identifier to evade a collision detector.

## D02: separate identities

| Key | Contents and use |
|---|---|
| `visible_input_key` | Hash exact final input token IDs plus tokenizer digest. Gate identical prompts against target-token collisions. |
| `setup_key` | Hash normalized typed givens, assumptions, procedure, order, scope policy and output contract. Ignore question paraphrases and storage metadata. |
| `target_digest` | Hash canonical target bytes and target token IDs. Detect renderer or tokenizer drift. |
| `trace_shape_key` | Hash operation ASTs, operand roles, dependency edges, branch guards, binding structure and selected order with incidental values/names abstracted. |
| `task_group_key` | Group the same mathematical problem across methods, representations and paraphrases. Keep the group within one data split. |
| `composition_key` | Abstract dependency structure used for structural holdouts. It is distinct from a setup key and is not a complete mathematical equivalence test. |
| `source_group_key` | Group all descendants of a reference archetype or imported source, including counterfactuals. Protect the locked evaluation boundary. |

Use stable cryptographic digests over versioned canonical serialization. Never
use Python's randomized hash. The existing `ir/split.py` keys are reusable for
arithmetic records where their semantics apply. They do not replace the full
proof-scope or cross-method grouping contract.

The input and setup keys exclude the program, derived answer, target and
certificate. A supplied theorem statement remains part of the task goal.
Shape signatures preserve control literals that determine branch cardinality,
exponent expansion, type dimension or macro expansion. They preserve repeated
reference identity and ordered operand roles: multiplying x by x differs from
multiplying x by y even when sampled x=y. Abstract ordinary values only after
the typed graph records the resulting control structure. Unconditional masking
of every numeral cannot implement this shape contract.

The current `audit_trace_shape.py` records verb sequences. V2 must also detect
two `rw` lines that act on different operands, scopes or dependency edges.
A lack of random collisions is not evidence that a planner is deterministic.
Use fixed-setup repeated execution with nuisance RNG and worker changes.

## D03: required record fields

The implementation must define a strict, versioned schema with these fields.
The table specifies the schema contract; no current dataclass implements it.
Unknown fields are rejected at ingestion unless a schema migration declares them.

| Field | Type and rule |
|---|---|
| `schema_version` | Fixed version string, initially `olympiad.v2.1` |
| `record_id` | Content digest, metadata only |
| `setup` | Typed task, domains, givens, assumptions, requested procedure, traversal order, output contract and question text |
| `setup.bindings` | Stable symbol IDs, printable names, types and exact values or formal expressions |
| `setup.assumptions` | Stable premise IDs, propositions, scope IDs and source references |
| `setup.output_contract` | One of computation trace, formal proof, local transition, or deterministic repair; one answer type and rendering policy |
| `program` | Ordered typed actions, declared inputs, produced bindings and scope transitions |
| `observations` | Backend-owned accepted states or terminal results obtained by executing the reference program |
| `rendered` | Final input text, target text, token counts and labelled loss spans |
| `verification` | Backend identity, dependency digests, per-action verdicts, statement binding and terminal certificate |
| `coverage` | Atom IDs, setup family, scope depth, expression shape, composition key and branch category |
| `provenance` | Source commit, config digest, generator/renderer versions, construction seed and source lineage |
| `split` | Train, development or locked evaluation, with group keys and assignment policy digest |

A mathematical quantity uses a typed exact representation. Integers use decimal
strings. Rationals use normalized numerator/positive-denominator pairs. Floating
approximations require a declared precision, rounding policy and comparison rule.
Sets and maps use deterministic ordering. Equality of unordered mathematical
answers is decided by the answer type, not punctuation stripping.

The record stores opaque backend handles only as transient execution metadata.
Do not serialize a Lean process-local state ID as a durable mathematical identity.
Store the environment digest, fixed statement and replayable action history.

## D04: canonical rendering

Retain the current `<|S|>`, numbered step markers and `<|A|>` envelope for the
initial checkpoint-compatible phase. Preserve the modulo-10 step-marker rule.
Do not silently change token IDs or add another envelope during migration.
Use stable intermediate names in first-definition order and canonical premise
IDs per scope. Preserve the question's meaningful names where the procedure
refers to them. Choose exactly one spelling, sign convention, fraction form,
case order, reduction policy and termination representation per setup contract.

Rendering is a pure projection of the checked program. Never compute a result
independently in an f-string. Each visible equality link identifies a supported
transformation; a numeric equality chain may expose several ordered links on
one line. Its grouping policy is fixed by the visible setup's output contract.
A lesson may supply a default only when all records with that visible contract
use the same default. Changed grouping or expansion requires an explicit changed
output instruction, not merely a different hidden lesson ID.

Pretraining scratchpads remain canonical symbolic mathematics. The formal lane
uses restricted Lean proof text under an explicit Lean-output instruction.
Natural language may vary in the question when meaning and procedure remain
fixed. Do not paraphrase targets or mix Lean and compact outputs under the same
visible question. Backend observations supplied during an action lesson are
inputs, with masked labels; they are not model-written verification claims.

## D05: deterministic failures and repair

A valid setup may force a failed operation, such as dividing by a zero pivot.
It may teach either a canonical rejection result or a canonical recovery if the
question specifies that recovery procedure. A repair lesson supplies the faulty
proposal visibly, asks for the first failing precondition under a fixed order,
and specifies how to repair it. All supervised repair outputs remain unique.

Do not train unmarked false reasoning. Do not include stochastic RL exploration
histories in pretraining. To admit an RL discovery later, either regenerate the
existing canonical target or create a mathematically explicit new setup with
its own fixed procedure. Then check grouping, provenance, determinism and
validity again. Retain the original RL history only in the RL artifact store.

## D06: full admission pipeline

1. Generate and freeze the typed setup from a versioned Hydra configuration.
2. Produce the canonical program without hidden randomness.
3. Execute every action and check the terminal result with the correct backend.
4. Render the final question, canonical target and loss masks.
5. Check semantic agreement between the final question, typed setup and target.
6. Tokenize using the frozen runtime tokenizer, then apply collision and length gates.
7. Assign the grouped split and record the immutable admission manifest.
8. Build shards using only admitted records and the new V2 cache identity.

A rejection records its code, stage/family, seed, setup and backend diagnostic.
It does not produce a training row. Unknown, unavailable and timeout verdicts
never become success. Infrastructure failures pause admission; they must not
silently eliminate a hard family. Report acceptance and rejection counts per
family and branch so filtering cannot hide coverage loss.

A seed-compatible row must include the complete closing answer marker within
512 tokens, using the actual tokenizer. A longer lesson moves to a declared
larger-context profile or becomes a separately specified local-state lesson.
The local-state prompt must include all premises it needs. Splitting is an
explicit curriculum transformation, not silent clipping or omission of proof
obligations.

## D07: source and split integrity

Freeze train/development/evaluation groups before generating volume. Hold out
composition structures and relevant premise families, not just random seeds.
Keep alternate procedures for the same task together unless a declared
cross-representation diagnostic explicitly reuses a base problem. Such a
diagnostic is not independent task generalization and is labelled accordingly.

An individual reference problem and all its descendants share a source-instance
group. An archetype has a separate family ID. Within-family development splits
hold out source/task instances; structural evaluation holds out entire declared
composition/archetype families. Record which grouping policy each evaluation
lane uses. Do not put an entire archetype in one split and then claim independent
within-family development coverage from its other draws.

Use public training references only under the existing archetype policy. Never
use locked benchmark statements, solutions or failed evaluation attempts to
write training generators. A changed question wrapper does not remove source
contamination. Store the reference permission and split role in provenance.

Fresh data versions require fresh collision indices and certification manifests.
V1 and V2 records may coexist only in an explicit replay manifest. A retired,
incorrect or shortcut-dominated V1 lesson is not eligible merely because the
checkpoint once saw it.
