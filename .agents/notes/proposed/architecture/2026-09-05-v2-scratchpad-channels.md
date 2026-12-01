# Agent Note: V2 scratchpad channels (Lean as a language the model writes)

Status: proposed

Superseded in part (2026-09-25): the base model, trace format and stage design are replaced by
[the tool-channel trace shape note](2026-09-25-tool-channel-trace-shape.md) and the rewritten
[Spec 02](../../../../docs/specs/02-track-b-curriculum-and-rl.md). What survives is listed in Spec 02 §1.3.

Date: 2026-09-05. Owner: the maintainer. Author: Claude. Companion to
[the V2 specification](../../../../docs/v2/README.md) and
[the V2 decision note](2026-09-05-v2-mathematical-actions-and-proof-execution.md).

Track B supersession (2026-09-05, after the grill session). For Track B the
design in [Spec 02](../../../../docs/specs/02-track-b-curriculum-and-rl.md)
replaces the block and observation tokens below with `<|py|>`, `<|/py|>`,
`<|obs|>`, `<|/obs|>` on the Qwen tokenizer, a prose scratchpad, Python cells
with Lean through glue, and `\boxed{}` answers with no step tokens. This note
stays as the seed-track (Track A) record and as the reasoning that led there.

Revision history. The first draft of this note (same day) proposed one Lean
tactic per scratchpad line with a goal-state observation after each. The maintainer
rejected it: the model has to learn Lean the way a code model learns Python,
so it can write a proof and be useful, not drive a REPL one tactic at a time.
This revision is the corrected design. The rejected form is kept under
alternatives so it is not re-proposed.

## Problem

The V2 specification says Lean owns proof semantics (R06), that RL policies
submit an "action block" the environment parses (E01), and that backend
observations are masked inputs (D03, D04). It never fixes how Lean appears in
the token stream, and its A05 restricts the model to a tactic allowlist with
automation disabled by default. That restriction teaches a tactic-driving
protocol. It does not teach Lean.

The goal, ruled by the maintainer on 2026-09-05: the seed writes Lean 4 with Mathlib as
a language, whole proofs and whole programs, the way a code model writes
Python. The scratchpad holds both the symbolic computation DSL and Lean. Lean
blocks are evaluated by the environment, which gives the model a ReAct-style
loop: write, run, read the result, continue. That loop is the tool-calling
interface of the grown 1-4B model.

Nothing in the current code does any of this. Measured on `feature/new` at
`b90a3e0`:

| Fact | Where |
|---|---|
| The only stop condition in any generator is EOS/PAD. No stop-string or stop-token path exists. | `rl/policy_runtime.py:151-158,187-199`; repo grep for `StoppingCriteria`/`stop_strings` has zero hits |
| Every RL rollout is one generation per phase; there is no generate, execute, observe, resume loop. | `rl/rollout.py:108-224,236-243` |
| `math_answer_or_actions_v1` is a literal alias of the answer parser. No action grammar is parsed anywhere. | `rl/rollout.py:571,490-502` |
| RL credit is whole-phase only. No sub-span mask exists. | `rl/dsl/graph.py:96-103`, `rl/rollout.py:429-440`, `rl/trainer.py:431-438` |
| `TYPED_ENV`, `TYPED_ACTIONS`, `TYPED_ACTION_TOKENS` are declared enum members with no dataclass, compiler branch or runtime dispatch. | `rl/schema.py:29-36,40,101-102`, `rl/compiler.py:63-73` |
| `reward_routes.py` is not called from the executor or trainer. `proof_partial_credit` has no producer. | `rl/reward_routes.py:127-142,249-260` |
| No training sample contains environment-authored masked text. The ReAct ritual in 2.96-2.98 is pre-rendered from dataset rows and every line is a model-authored target. | `generators/react_bridge.py:363-434`, exempt from the DSL per its docstring `:26-33` |
| The trace DSL is a text validator with 17 core ops plus proof and assembly verbs. About 100 of 616 registered generators route through it. It executes nothing. | `generators/trace_dsl.py:59-76,412-437,511-672`; `trace_ops_assembly.py:75-82` |
| The only Lean surface is offline artifact validation for C4 promotion plus five fixture files. No persistent Lean process, no REPL. | `certification/formal_artifacts.py:1-7,145-198`, `certification/fixtures/lean/` |
| Special tokens: 4 structure, 3 control, 10 step. Vocab 49,169. Base tokenizer is StarCoder2, a code tokenizer trained on The Stack, which includes Lean. | `core/tokens.py:110-118,239-268`; `core/formatter.py:388-400`; `configs/olympiad_120m.yaml:182` |
| Answer weighting locates `<|A|>...<|/A|>` by token ID with a cumsum span finder. The question mask is a character offset mapped to a token index. | `training/answer_weighter.py:85-89,126-145`; `datasets/shard_manager.py:359-385,1498-1499` |
| An append-only vocabulary extension exists: new ids `arange(old, old+n)`, row init `zeros`, `mean` or `normal`, optimizer moments expanded, runtime resolver enforces the append-only prefix. | `vocab/compact_extend.py:113-181,183,221,277,397-416`; `vocab/runtime_resolver.py:174-276` |
| The 512 ceiling is right-side truncation, resample-first, clip only after four attempts and logged at ERROR. | `datasets/synthetic.py:128-141,91-95`; `shard_manager.py:996-1048` |
| Lean 4.31.0 is installed through elan. Mathlib is built at v4.31.0 in `<lean-workspace>/lean/.lake` (7.3 GB). No Pantograph or REPL is installed. The DGX Spark has no Lean, 20 cores, 121 GB RAM. | Measured 2026-09-05 |

Whole proofs fit the seed budget. Measured with the project's StarCoder2
tokenizer on 2026-09-05 (`scratchpad/lean_tok.py`, session-local):

| Sample | Characters | Tokens |
|---|---|---|
| X04 transitivity proof, tactic mode | 98 | 41 |
| Induction closed form, `induction ... with`, `rw`, `ring_nf`, `omega` | 333 | 145 |
| Residue cases, `rcases`, `obtain`, `omega` | 278 | 144 |
| `#eval (22 - 7) / 3` | 18 | 12 |
| Goal-state observation, two hypotheses | 31 | 19 |
| Lean type-mismatch error message | 94 | 28 |

`intro`, `exact`, `simp`, `omega`, `→` are single tokens. `theorem`,
`induction`, `rcases`, `∀` are two. `⊢` is three and `ring_nf` is three.
Unicode glyphs are the cost, the same lesson as the U+2212 minus sign.

## Proposal

### First principles

A scratchpad is a turn-taking token stream:

```
scratchpad token stream
├── authorship        who writes the next token: model or environment
├── loss              follows authorship: model-authored on, environment-authored masked
├── control           follows authorship: the token that flips authorship is the sampler's stop token
└── meaning           belongs to the producer of an environment span (Lean kernel, evaluator),
                      never to the syntax of the model span
```

A code model learns Python from whole programs, and from transcripts where a
program runs and the interpreter answers. Fluency comes from writing complete
artifacts; tool use comes from the run-and-read loop. Lean gets the same
treatment. The model-authored span is a complete Lean block. The
environment-authored span is what Lean says about it.

### The channels

```
<|S|>
├── thought      model   <|k|> given: / goal: / rw: / eval: / check: ...      loss 1   the existing DSL
├── lean block   model   <|k|> <|L|> ...complete Lean 4 source... <|/L|>      loss 1   RL credit lives here
├── observation  env     <|O|> ✓ | value | goal state | Lean message <|/O|>  masked  never model-authored
│   ... (repeat)
<|/S|>
<|A|> answer <|/A|>                                                            weight 5 numeric, 1 proof
```

Four appended special tokens: `<|L|>`, `<|/L|>`, `<|O|>`, `<|/O|>`.
`<|/L|>` is the stop token. The environment runs the block, writes the
observation, closes it with `<|/O|>`, and generation resumes.

Worked examples. A proof lesson is one complete block, its evaluation, and
the answer:

```
<|0|> given: ∀ a b c : Nat, a = b → b = c → a = c
<|1|> <|L|>theorem t (a b c : Nat) (hab : a = b) (hbc : b = c) : a = c := by
  exact Eq.trans hab hbc<|/L|>
<|O|>✓<|/O|>
<|/S|>
<|A|>
qed
<|/A|>
```

An `execute_tool` arithmetic lesson uses Lean as the calculator. There is no
separate `calc:` tool; Lean is the one evaluated language:

```
<|0|> given: a=−3, b=7, x=4
<|1|> sub: −3·4+7
<|2|> <|L|>#eval -3 * 4 + 7<|/L|>
<|O|>-5<|/O|>
<|/S|>
<|A|>
−5
<|/A|>
```

A `predict_result` arithmetic lesson has no Lean block at all. The weights do
the arithmetic (`eval:` lines), unchanged from today.

A repair lesson supplies a broken proof in the question and the observation is
Lean's real message:

```
<|1|> <|L|>theorem t (a b c : Nat) (hab : a = b) (hbc : b = c) : a = c := by
  exact hab<|/L|>
<|O|>error: type mismatch
  hab
has type
  a = b : Prop
but is expected to have type
  a = c : Prop<|/O|>
<|2|> <|L|>theorem t (a b c : Nat) (hab : a = b) (hbc : b = c) : a = c := by
  exact Eq.trans hab hbc<|/L|>
<|O|>✓<|/O|>
```

A partial-proof lesson, the REPL-transcript analogue, ends a block with
`sorry` or an open goal and reads the goal state back. It is a distinct
visible setup, secondary to whole-proof lessons, and it is where the
observation carries a goal state:

```
<|1|> <|L|>theorem t (a b c : Nat) (hab : a = b) (hbc : b = c) : a = c := by
  intro
  sorry<|/L|>
<|O|>hab : a = b
hbc : b = c
⊢ a = c<|/O|>
```

### Rules

1. **Lean blocks contain real Lean 4 with Mathlib.** Not a restricted verb
   language, not a compact frontend that compiles to Lean. The block is what
   a person would type into a file. Term mode and tactic mode both appear.
   `def`, `theorem`, `example`, `#eval`, `#check` and `decide` all appear.
2. **Automation is idiomatic, not banned.** `simp`, `omega`, `ring`,
   `norm_num`, `decide` are part of the language and the model must learn
   when they close a goal. The specification's A05 automation ban is
   rescoped: it applies to lessons whose atom is arithmetic execution, which
   contain no Lean block. In a Lean-writing lesson the skill is writing Lean.
   A Lean lesson's atom is a Lean skill, not the arithmetic inside it.
3. **Lean syntax coverage is a curriculum axis of its own.** Alongside the
   mathematical atom register in `configs/atoms/`, V2 needs a Lean language
   register: binders, `intro`/`rintro`, `exact`/`apply`/`refine`, `rw`/`simp`
   with lemma lists, `have`/`calc`, `cases`/`rcases`/`obtain`, `induction`
   with case names, `constructor`/`use`, `by_contra`, `omega`/`decide`/
   `norm_num`/`ring`/`linarith`, anonymous constructors, `fun`, structures
   and `def`, `#eval` on `Nat`/`Int`/`Rat`/`List`. Every lesson declares which
   register entries its canonical block exercises. Coverage is reported per
   entry, the way atom coverage is reported per atom. A curriculum that only
   ever emits `intro` and `exact` has not taught Lean.
4. **One canonical Lean block per visible setup (R01).** The generator emits
   the proof; the kernel checks it at generation time; the block and its
   observation are the target. RL may find a different proof of the same
   theorem and that proof is admitted only through D05.
5. **Observations are Lean's real output, normalized.** Goal states, values
   and error messages are what Lean prints, with file positions and line
   numbers stripped and the version pinned. The model must learn to read the
   real thing, as a Python model reads a real traceback. `✓` replaces the
   empty-message success case. Determinism comes from the pinned toolchain
   digest, not from a project renderer.
6. **Loss follows authorship.** Every token after `<|O|>` through `<|/O|>`
   inclusive gets label `-100`. `<|L|>`, the block body and `<|/L|>` are
   model-authored targets at weight 1. Implementation generalizes the answer
   weighter's cumsum span finder to a tag pair with weight 0. The block is one
   step: it carries one `<|k|>`; observation lines carry none and do not
   advance the counter.
7. **Pretraining includes real observations.** The generator runs Lean during
   data generation (the `observations` field in D03). The model learns the
   write-run-read loop under teacher forcing. In canonical proof lessons the
   observation is `✓`, which is short and teaches the loop shape; repair and
   partial lessons carry the informative observations.
8. **Four appended tokens, checked migration.** Same append-only path as the
   compact vocab extension: embedding rows `mean`, output rows `zeros`,
   optimizer moments expanded, resolver prefix check, T03 gate recording
   retained-token logit identity. Growth mapping is recorded at growth time:
   `<|L|>` to a `lean` code fence open, `<|/L|>` to the fence close, the
   observation envelope to the tool-result role of the chat template.
9. **RL credit is the block.** `<|L|>` through `<|/L|>` receives policy
   credit; thought lines receive none initially; terminal reward only (E06).
   The July 23 ruling holds: the thought channel is not content-policed.
10. **Budget.** The block, its observation and the answer must close within
    512 tokens with the actual tokenizer. Lessons whose canonical proof plus
    observation exceeds that go to the larger-context profile, per D06. The
    pilot proof lessons measure 41 to 145 tokens per block, so the seed
    profile holds them.

### Consequences for the specification documents

The contract goes into a new `docs/v2/11-scratchpad-channels.md`. These
sections change:

| Document | Change |
|---|---|
| 01 D04 | Rendering gains the Lean block and observation envelopes and the authorship mask rule; "restricted Lean grammar" becomes "Lean 4 with Mathlib, one canonical block" |
| 02 A02, A05, A06 | The action is a Lean block, not a tactic; the tactic allowlist becomes the Lean language register; automation ban rescoped to arithmetic-execution lessons; A06 terminal checks run on the block as a unit |
| 03 C01, C05 | Lean language register added beside the atom inventory; migration rows declare register coverage |
| 04 T04, T06 | Four appended tokens with the migration gate; observation spans masked; block tokens weight 1 |
| 05 E01, E03, E09 | Action block is the Lean block; `step` runs the block; per-call budget counts the observation; per-call completion cap raised from 128 to hold a whole proof |
| 06 V02, V05 | Add mask-integrity and stop-resume scenarios; model-emitted `<|/O|>` is a parse error; add a Lean-register coverage metric |
| 07 P02, P03 | P02 builds the Lean worker before RL because data generation needs it; P03 renders blocks and observations |
| 08 | Rewrite X04 as a whole block; add a repair example and a partial-proof example |
| 10 | Proof lessons are whole-proof lessons and declare their register entries; add partial-proof and repair variants as distinct setups |
| spec-profile.yaml | `tokens.appended`, `tools: [lean]`, per-call completion cap, register coverage fields |

## Alternatives considered

- **One tactic per line with a goal-state observation after each** (the
  first draft of this note). Rejected by the maintainer. It teaches REPL driving, not
  Lean. The model never writes a proof it could put in a file, and the grown
  model could not answer "prove this in Lean" without a live server. Kept
  only as the partial-proof lesson variant, which is one setup among many.
- **Pure Lean scratchpad.** Every line is Lean, including arithmetic.
  Rejected. Arithmetic execution must live in the weights; `#eval` would
  replace the skill. The checkpoint's priors are in the symbolic DSL. Both
  languages are needed and the setup fixes which one a lesson uses.
- **Markdown code fences as the delimiter instead of special tokens.** They
  match the web distribution the grown model will see and tokenize cleanly
  under StarCoder2. Rejected for the seed: a text fence is not a hard stop
  token and not a token-anchored mask boundary. The growth mapping renames
  `<|L|>` to a fence; the seed keeps hard tokens.
- **A compact action frontend that compiles to Lean.** Rejected. It is the
  translator the archived review warned against, and it would teach the
  frontend instead of Lean.
- **A separate `calc:` arithmetic tool.** Rejected. `#eval` in a Lean block
  is the same thing with one fewer language.
- **Project-rendered observations instead of Lean's real messages.** Rejected
  for the same reason as the tactic-per-line design: the useful model reads
  real Lean output. Determinism comes from the pinned version.

## Acceptance criteria

- Four tokens appended through the migration path. The T03 gate reports the
  maximum absolute logit difference on retained tokens (expected 0) and the
  measured probability shift.
- The formatter renders all three channels. A mask test asserts every
  observation token has label `-100` and every block token is active, and
  fails when an observation is injected as model-authored text.
- Policy runtime and evaluation harness stop at `<|/L|>`, run Lean, resume.
  A test with a fake evaluator proves the final sequence contains the tool
  output byte for byte, and that a model-emitted `<|/O|>` is
  `action_parse_error`.
- Every pilot proof lesson's canonical block is kernel-checked at generation
  time under the pinned toolchain, with `sorryAx` and unlisted axioms
  rejected by the `#print axioms` wrapper.
- A Lean language register exists with at least the entries in rule 3, and
  the pilot reports coverage per entry.
- A token-budget audit over the pilot lessons with real observations reports
  the worst case against 512 per lesson.

## Risks

- Fluent Lean needs breadth. Generator-produced proofs cover the register
  entries the generators know. Whether the seed also sees real Lean source
  (Mathlib) as a language corpus, and in which run, is an open ruling. My
  recommendation: the math curriculum uses generated, kernel-checked Lean;
  real Lean source enters in the growth phase's code and language
  continue-pretraining, where the other real corpora already live.
- Lean's messages change across versions. The toolchain digest is part of the
  dataset version; a Lean upgrade is a dataset version bump.
- The seed model may not support KV-cache prefix continuation. Re-encoding
  the prefix per call is correct but slower.
- The Lean machine interface is unbound. The community REPL has a `v4.31.0`
  tag matching the installed toolchain; Pantograph does not. Whole-block
  evaluation needs less from the interface than tactic stepping did, which
  favours the REPL further. Axiom checking needs a `#print axioms` wrapper in
  either case.
- Unicode glyphs cost two to three tokens each. Canonical blocks should prefer
  ASCII where Lean accepts it (`->` for `→`, `forall` for `∀`) only if a
  measured budget forces it; the default is idiomatic Mathlib style.
