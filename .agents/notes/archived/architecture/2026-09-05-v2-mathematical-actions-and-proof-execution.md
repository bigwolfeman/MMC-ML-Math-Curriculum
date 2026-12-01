# Agent Note: Version 2 mathematical actions and proof execution

Status: archived

This snapshot is superseded by [the corrected V2 decision](../../proposed/architecture/2026-09-05-v2-mathematical-actions-and-proof-execution.md) and [the specification](../../../../docs/v2/README.md). The maintainer explicitly retained one trace shape per visible supervised setup on 2026-09-05. The contrary recommendations below are historical, not active guidance.

## Problem

The maintainer requested a design review of the generated mathematics traces. The goals
are atomic mathematical capability from initial or continued pretraining, and
an RL environment for mathematical action search. The concerns are excessive
proof emphasis and a rigid custom DSL after two months of training.

This review recommends changing the V2 architecture. It does not establish that
the current checkpoint lacks useful mathematical skill. Preserve the checkpoint.
No training process, generator, reward implementation, or standing rule changes
as part of this review. The proposals below explicitly reopen rules for V2.

### Evidence and limits

Source checkout: `33383475bba6e434095a44a04eeef6d33acf22a5`. Initial git status
was clean. The saved `generated_samples/dsl_rewrite/` dump differs from current
code, including the recent least-squares repairs.

Regeneration command:

```
PYTHONPATH=src .venv/bin/python /tmp/olympiad-v2-sample.py
```

The command exited 0 and printed `Regenerated 88 examples across 22 selected
stages`. This was qualitative sample extraction, not an experiment, training
run, accuracy evaluation, or certification audit. The temporary script used
Hydra 1.3.3. Its frozen config is in `/tmp/olympiad-v2-sample-run/.hydra/`.
The durable script uses its adjacent `config.yaml`. Run it from the repo root
with `PYTHONPATH=src .venv/bin/python generated_samples/v2_design_review_2026_09_05/regenerate.py`.
The durable sample and full reproduction script/config are in
[the review sample directory](../../../../generated_samples/v2_design_review_2026_09_05/).

Stages: 2.1, 3.1.1, 5.1.1, 6.1.1, 12.1, 18.1, 24.1, 24.6, 25.3, 25.11,
26.1, 28.1, 29.1, 34.16, 39.11, 58.1, 68.6, 74.6, 80.7, 83.1, 83.2, 84.1.
Seeds: 5000 through 5003. Difficulty: 1.0. Each generator received its current
stage's min_digits and max_digits. Both the global Python RNG and supplied
local RNG used the sample seed. The review called the production
`WordSpinner.spin_problem_deterministic` and `ProblemFormatter.format`.

I read one complete regenerated trace from every selected stage, plus the
remaining three examples from 24.6, 25.11, and 83.2. This is a deliberate sample,
not a representative estimate of the full curriculum. The extraction did not
apply certification filtering, tokenization, shard truncation, or training
sampling weights. These are current rendered generator outputs, not proof of
what the historical run consumed. In particular, generator existence does not
establish that its samples pass current certification or enter training.

The source review included the trace builder, proof IR, RL rollout gates,
certification boundaries, and existing project notes. Historical audit counts
were not rerun and are not used as current prevalence estimates. No checkpoint
inference, Lean installation, adversarial checker test, or transfer experiment
ran. No test-pass claim is made.

### What the current examples support

- **3.1.1, fraction reduction:** 35/91 uses Euclidean remainders, finds gcd 7,
  divides both terms, and produces 5/13. This is useful operational content.
- **83.2, least squares:** the current trace exposes products in sums and
  Cramer's rule. The all-equal-t example stops at determinant zero and returns
  `no_unique_solution`. Preserve these computational and validity lessons.
- **24.6, residue proofs:** case enumeration contains real arithmetic. The
  conclusion restating the theorem is normal for a proof. Proof success must
  depend on the proof, not merely on matching that conclusion.
- **25.11, least counterexample:** the question supplies `m=70=5*14`, a nearly
  fixed general proof narrative follows, and the answer is `5 | 70`. Producing
  that answer does not require general minimal-counterexample reasoning. The
  other three inspected seeds retain this structure. This identifies an
  available shortcut, not measured shortcut use by the model.
- **34.16, induction:** a closed form is supplied, proved, then evaluated at
  a numeric argument. The numeric result can be obtained without the proof.
  Formula evaluation and proof completion need separate success criteria.
- **28.1, proof assembly:** a sampled trace computes an affine function value
  under `prove_leaf` and `verified_by` labels. The mathematical task does not
  become multi-lemma reasoning because the text uses those labels.

### Architectural issues

1. **Unique continuation is a curriculum choice, not a learnability law.**
   Root `CLAUDE.md:49-80` says two valid trace shapes make a stage unlearnable.
   An autoregressive model can learn a distribution over valid paths. At a
   branching prefix, positive conditional entropy is not inconsistent math.
   Arbitrary variation can still waste capacity in a small model. Begin with
   canonical demonstrations when useful, then introduce controlled variation.
   Undisclosed changes to the problem are a different issue and remain invalid.
   The answer to a well-posed problem is determined by its question; the useful
   prohibition is on shortcuts that bypass the intended operation.

2. **Language limits currently encode lesson difficulty.**
   `generators/trace_dsl.py:525-564` requires exactly one assume/contra pair
   when that mechanism is used, and permits at most one fix line. Nested scope
   needs identifiers and binding rules. It should not be permanently excluded
   because an early lesson needs one scope. Limit nesting in curriculum config.

3. **Text validation is not an action interpreter.**
   Much of `trace_dsl.py` checks tags, order, relational glyphs and grounding.
   Those checks are useful hygiene. They do not define a general mathematical
   transition relation. Some generators bypass the builder. Independent
   certifiers offer stronger guarantees for particular families, but the
   system does not have one uniform executable meaning for every emitted verb.

4. **The stock RL DSL schedules text generations.**
   `rl/rollout.py:545-578` registers normalized final-answer equality as the
   default gate. `math_answer_or_actions_v1` aliases the answer parser. It does
   not execute mathematical actions. `rl/source.py` certifies reference
   generator problems, which is different from checking a policy's proof.
   Proof partial credit in `reward_routes.py` consumes supplied certified
   booleans. The review found no connected producer of those proof signals in
   the execution paths searched. Do not describe it as a live proof verifier.

5. **The new proof IR stops before semantic execution.**
   `ir/proof/CLAUDE.md:140-146` lists the rule registry, discharge engine,
   validators, renderer and migrations as unbuilt. Its schemas are useful,
   but completing them as a general proof system would mean owning theorem
   application, scopes, substitutions and soundness in addition to training.

6. **Deciding a proposition differs from checking its proof.**
   `ir/proof/CLAUDE.md:50-61` ties proposition syntax to what the discharge
   backends can decide. It has bounded quantifiers with special unbounded
   case-split and induction paths. A general proof checker can accept finite
   proofs of expressive unbounded statements without deciding arbitrary
   theorem truth. V2 should use that distinction to avoid artificial limits.

7. **Natural language is not intrinsically noise.**
   The blanket rule in root and generator CLAUDE files is a hypothesis, not
   an information-theoretic result. A domain restriction or the reason a
   denominator must be nonzero can carry necessary mathematical information.
   Remove decorative narration, but retain meaningful semantics. Compare
   symbolic and language views using downstream transfer, not typography.

## Proposal

### Put mathematical meaning before serialization

Use an explicit contract:

```
checked state + proposed action -> next state or explicit rejection
```

A state carries typed quantities, assumptions, scoped premises and goals.
Actions identify their target and premises. The environment supplies acceptance
and the resulting state. Model-written `check: ...` text is a claim, not a
verification result.

For example, cancelling a from `a*x=a*y` over the reals requires `a != 0`.
A useful action lesson includes valid applications, missing preconditions and
appropriate case splits. Merely replaying a familiar cancellation line does
not establish this capability.

Use Lean for formal proof validity and state transitions. Prefer existing
Lean tactics for the proof track. Add a compact action frontend only when it
buys a measured teaching or token-efficiency benefit. Every such action must
compile into checked Lean operations. Avoid an independent competing truth
checker or a lossless whole-DSL-to-Lean translator project before it is needed.

Keep exact arithmetic execution for computational tasks. When arithmetic facts
feed a Lean proof, produce Lean-checked evidence for those facts or declare the
trust boundary. Python saying a result is true is not a Lean proof.

Keep free-form planning available outside the formal proof channel. Only
submitted mathematical actions need execution syntax. This respects the July
23 concern in `Ai-notes/07-22-2026/DSL-Graded-RL/SPEC.md`: mandatory DSL reward
on every prose line would constrain the intended later language behavior.

### Teach both execution and flexible use

The transferable capability has distinct components:

```
mathematical capability
|-- execute an operation
|-- check applicability and preserve assumptions
|-- compose operations in new structures
|-- select a useful operation
|-- recover from a failed attempt
`-- express and retain the skill across language and training changes
```

Preserve canonical local drills. Also train partial-state continuation,
application of an operation inside an unfamiliar expression, different valid
orders of independent steps, and correction after a labelled failed action.
Fade method hints through a deliberate later phase. Supervised demonstrations
can teach method selection too; RL is not the only mechanism that can learn it.

Treat an atom as a reusable transition with preconditions and an effect, not a
line prefix or a named stage. Generate fresh compositions and shared-variable
dependencies, not only fresh numbers in a fixed program. Existing
`ir/split.py::dag_shape_key` offers a starting point for holding out operation
structures. It is not a complete semantic equivalence or proof-shape checker.

Do not split all reasoning down to single arithmetic micro-operations forever.
Use explicit decomposition while teaching a skill, then allow checked grouped
operations. Search with an unnecessarily long action horizon wastes compute.
Conversely, letting `norm_num`, `ring` or `omega` solve the target skill can
turn a lesson about LM arithmetic into a lesson about tool selection. Record
allowed automation in the run config and report a solver-only baseline.

### Give each task the correct success criterion

- Calculation: correct value, with domain and representation handled by the
  verifier. Grade the proposed local result when local computation is the skill.
- Proof: accepted proof of the fixed requested statement. Reject sorry and
  prohibited new axioms, including indirect dependencies. Do not let the model
  change the statement, weaken assumptions, or claim its own verification.
- Search: goal completion under fixed time, token and tool-call budgets.
  Validity alone is not progress. A valid case split may increase open goals.
  Do not pay an unlimited reward for each valid rewrite or irrelevant lemma.

The model may learn to compute a result without tools, or to choose a tool that
computes it. Both are useful, but they are separate claims and need separate
measurements. Formal acceptance also does not prove that a natural-language
question was translated into the correct theorem.

### Preserve the current investment through a bridge study

Do not infer success or failure from two months or two epochs. Keep the
checkpoint as a reusable initialization and control. Before another long run,
propose and preregister a bounded study with these separate questions:

1. Can the current model execute known operations in new compositions using
   its current format? This isolates a skill gap from a format gap.
2. Can equal-budget continuation make those skills accessible in a compact
   action format or Lean, without losing existing computational accuracy?
3. Does the skill survive a fixed amount of later language training or growth?

First compare curriculum changes while keeping the current syntax fixed.
Then compare syntax with mathematical content, action granularity, allowed
automation and curriculum held fixed. Match compute and report actual tokens
and distinct problems, since Lean and compact text have different lengths.
Use a control that receives the same extra training budget. Evaluate initial
pretraining and continued training separately; an existing language model and
a seed have different representation costs and retention requirements.

Required evaluation columns are local execution, side-condition handling,
unseen composition, unguided method selection, natural-language transfer,
post-language-training retention, and formal proof success under a fixed search
budget. Random-number holdout alone cannot establish structural transfer.
Public evaluation sets remain held out. Under the existing project policy,
use permitted training references to identify archetypes, then implement
independent generators. Do not mine the locked evaluation split for templates.

These are proposed experiments. None ran during this review. There is no
measured mixture percentage, adaptation cost, or Lean speed recommendation.

## Alternatives considered

- **Keep the full custom DSL and finish its proof engine.** This preserves
  immediate format continuity. It also commits the project to proof-system
  semantics and checker maintenance. I would only select this for a deliberately
  finite domain where a measured execution advantage justifies the restriction.
- **Move every lesson to raw Lean.** This unifies proof semantics and avoids
  maintaining a second proof language. It may also spend seed capacity on
  library and elaboration details, or delegate target arithmetic to automation.
  It deserves a matched comparison, but is not justified for all pretraining
  by successful formal-proof RL alone.
- **Use Lean for proof, exact execution for arithmetic, and explicit views.**
  Recommended for V2. It preserves useful computational teaching and gives
  proof search a mature state model. The costs are a clearly managed interface,
  tool latency, formalization coverage and cross-representation evaluation.
- **Use only final-answer RL with unrestricted prose.** Suitable for many
  computational problem-solving tasks and consistent with the July 23 pivot.
  It cannot distinguish an actual theorem proof from an echoed conclusion.
  Retain it as one task mode, not the universal proof-success criterion.

## Acceptance criteria

A future implementation must execute model-proposed actions against the same
state used by the verifier. Proof completion must check the requested theorem.
Curriculum limits must not permanently prohibit valid nested proof structures.
A claimed improvement must survive unseen-composition and transfer evaluations
at matched budgets. An automation-only baseline must separate model skill from
solver skill. Train, adaptation, and locked evaluation sets must remain disjoint
under the selected structural and provenance keys.

Before implementation, write and commit the actual experiment predictions,
configs, budget, primary metrics and decision thresholds under
`docs/experiments/planned/`, as required by the project instructions.

## Risks

The review cannot identify how much rigid format behavior versus mathematical
skill the current weights encode. A new syntax alone will not repair missing
composition skills. Lean solves proof checking, but not theorem relevance,
NL formalization, data coverage or sample efficiency. Cross-format adaptation
may be harder for the small seed than for a language-pretrained model.

The `.agents/notes/README.md`, root `AGENTS.md`, `docs/constitution.md`,
`docs/experiments/AGENTS.md`, and `scripts/verify_template.py` are absent in this
checkout. Root `CLAUDE.md` and the user-supplied note standard informed this
note. No constitution or template migration was attempted. The active note tree
contains recent local repairs, not an earlier owning V2 architecture note.
This proposal supersedes none of those repairs and changes no V1 ruling.

### External evidence

- [Lean tactic documentation](https://lean-lang.org/theorem_proving_in_lean4/Tactics/)
  explains proof terms, incremental goals and alternative tactic sequences.
  This supports using semantic proof acceptance instead of one reference script.
- [Pantograph](https://arxiv.org/abs/2410.16429) provides machine interaction
  with Lean, including proof-search states, incremental reasoning and coupled
  goals. It supports the proposed execution architecture. Its performance on
  this workstation was not measured.
- [DeepSeek-Prover-V2](https://arxiv.org/abs/2504.21801) combines informal proof
  sketches, Lean subgoals and RL. This is evidence that informal planning and
  formal checking can coexist, not evidence for Lean-only seed pretraining.
- [Show Your Work](https://arxiv.org/abs/2112.00114) reports benefits from
  intermediate computation scratchpads. It supports retaining computational
  traces. It does not establish transfer for this checkpoint.

Confidence: 9/10 for the observed examples and source boundaries. The effects
on model capability and the best training mixture remain unmeasured.
