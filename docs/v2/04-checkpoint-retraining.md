# V2 checkpoint retraining

Status: specified, implementation not started

## T01: initialization decision

The main V2 run initializes from the existing learned Olympiad-AI checkpoint.
It does not start from random weights. Preserve architecture, learned parameters,
persistent model buffers, quantization state and tokenizer identity. The source
checkpoint is immutable. All new checkpoints use a distinct directory and W&B
run identity, initially named with the unambiguous prefix `atomic_math_v2`.
Existing configs already use `v2` for older work; do not overwrite them.

The exact source binds when the current intended V1 work is complete or the maintainer
selects its source artifact. A timestamp or the word `final` is not sufficient.
The local historical candidate and its limitations are listed in
[the evidence document](09-evidence-and-decisions.md). Do not select it silently.

## T02: two distinct entry modes

| State | `initialize_from_checkpoint` | `exact_resume` |
|---|---|---|
| Model parameters and required buffers | Import exactly, subject only to an explicit checked migration | Restore exactly |
| Architecture and quantization configuration | Match source manifest | Match same-run manifest |
| Optimizer moments | Start fresh | Restore |
| Scheduler and new-run step | Start at zero with V2 schedule | Restore |
| Curriculum completion and stage timers | Reset every lesson | Restore |
| Sampler cursors and shard epochs | Start new V2 stream | Restore matching data stream |
| Loss/token budgets and moving metrics | Reset | Restore |
| RNG state | New recorded V2 seed | Restore |
| W&B identity | New run with source lineage | Same run with resume lineage |
| Source historical step | Provenance only | Preserve provenance and same-run counters |
| Dormant discriminator/scaler state | Do not import | Restore only components enabled in that V2 run |

These are proposed runtime modes. The current loader does not implement this
complete distinction. `resume_optimizer_policy=fresh` only resets part of the
old training state. `torch.load(weights_only=True)` controls deserialization;
it is not a weights-only training initialization mode. A curriculum rollback
script is useful prior art but is not a substitute for T02.

## T03: import and identity gate

Before optimizing:

1. Freeze a source manifest with checkpoint hash, source run/step, resolved
   source config, model topology, quantization settings and tokenizer digests.
2. Construct the same model from the manifest. Reject unrecognized fields,
   missing required constructor settings or unexpected tensor shapes.
3. Load every expected learned tensor and persistent model buffer. Produce a
   tensor-name/shape manifest. Silent overlap-copy resizing and `strict=False`
   loading cannot satisfy this gate.
4. Compare retained tensor values exactly before and after import. Check tied
   parameter relationships and persistent buffers. For a declared vocabulary
   migration, compare retained rows according to its explicit ID mapping.
5. Run the actual source and imported models in evaluation mode on the pinned
   baseline inputs. Record maximum logit difference and any dtype-dependent
   tolerance defined before the check. Compare free-running outputs too.
6. Save a V2 step-zero artifact. Confirm new optimizer, scheduler, curriculum,
   sampler and metric state matches the initialization policy.

No computation-changing model growth occurs in this import. A later growth
experiment has its own manifest and retention gates. Source weights include
quantization-related learned state; do not reinitialize it as if it were an
optimizer moment. Per-sequence transient inference state resets normally.

## T04: vocabulary and context

The historical full-vocabulary run uses StarCoder2 with 49,169 tokens and a
512-token seed sequence budget. The selected checkpoint manifest is authoritative;
other repo configs have different topology and compact vocabulary maps.

First tokenize all planned V2 syntax with the existing tokenizer. Lean words
usually decompose into existing subword tokens; a new special token is not the
default response to a new operation name. For a compact checkpoint, use a strict
append-only ID extension when required and preserve all old token meanings.
Record every added row and its initialization. No token aliasing or silent OOV
substitution is allowed. Keep loss weights away from unused padded vocab rows.

The same 512-token full-example limit includes the question and complete target.
Long formal statements can be explicit local-state lessons if their entire local
context fits. Longer global compositions remain larger-context requirements.
Do not claim complete long-proof coverage from isolated fragments.

## T05: optimization profile

The [specification profile](spec-profile.yaml) owns proposed numerical defaults.
The initial optimizer is AdamW, teacher forcing, bf16 computation with fp32
sensitive reductions/gradient handling, zero gradient accumulation and no
activation checkpointing. Preserve model-specific dtypes from the source where
changing them changes numerical behavior.

Select a learning rate through the bounded pilot in the planned experiment.
Each candidate starts from the same pinned checkpoint with fresh optimizer and
identical ordered training records. The candidates and budget are preregistered.
Do not continue candidate B from candidate A's weights. Use development results
to select the lowest rate that passes the declared acquisition and retention
gates. There is
no second ranking by retention once the retention gates pass. A failed pilot does not trigger a full launch.

For the full run, restart from the pinned source checkpoint with the selected
profile. This avoids silently adding unequal pilot exposure. Exact resume later
restores that full run, not the original V1 schedule.

Use a warmup followed by a token-indexed cosine schedule. Each pilot candidate
uses its own 2-million-token budget as the schedule denominator, with 40,000
warmup tokens. The full run uses its separately frozen 12-billion-token budget,
with a warmup capped at 1,000,000 tokens. Never use the full-run denominator
for a pilot candidate. A curriculum pass means one traversal of the declared
lesson schedule; it is not an epoch over a fixed dataset when examples are
regenerated. Report actual nonpadding input tokens, loss-bearing target tokens,
examples, updates and per-lesson exposure. Do not use "two epochs" as a precise
compute measure without an accompanying dataset/pass definition.

## T06: loss contract

Mask question, padding and environment-supplied observations. Optimize canonical
model-authored target tokens. Every mask span must be validated after actual
formatting and tokenization, including the closing answer token.

Use task-aware weights normalized by the sum of active token weights:

| Task | Initial target weights |
|---|---|
| Numerical computation | Mathematical trace 1; final numeric answer 5; structural delimiters 1 |
| Formal proof | Proof action/term tokens 1; optional repeated theorem/completion marker 1; delimiters 1 |
| Local transition | Proposed operation arguments/result 1; if the result is the answer span, weight 5 for numeric tasks only |
| Deterministic repair | Canonical diagnosis and repaired mathematical transition 1; numeric result weight 5 where applicable |

These are V2 proposal values, not existing behavior. In particular, do not
apply a large answer weight to an echoed theorem or status word. Operation-token
metrics are measured separately; there is no additional logit-sharpening loss
in the first profile. One canonical target and ordinary CE define the initial
sharp-logit training objective. Any new margin or entropy loss requires a
separate preregistered experiment.

## T07: phases

1. **Baseline and import.** Freeze the source and evaluation suites, then pass
   G01 through G04 without updating weights.
2. **Bounded adaptation pilot.** Use the stratified subset in the experiment.
   Select the optimization profile with the declared rule. No full-run claims.
3. **Full V2 curriculum.** Reset progress and train all admitted in-scope lessons,
   with all-domain retention replay. Run rolling development and regression checks.
4. **Release evaluation.** Freeze a checkpoint selected on development evidence.
   Run locked evaluation once for that release candidate and record all results.
5. **RL handoff.** Use the released execution checkpoint in the actual typed
   environment. Start a separate RL run with a separate config and metrics.
6. **Language/growth handoff.** Run the separate declared NL or growth protocol
   and re-evaluate mathematical retention. Formal RL alone does not earn this gate.

## T08: resources, recovery and tracking

Use one training model per GPU. Precompute/certify data on CPU before the main
GPU run where possible. Start with one data worker and bounded prefetch. A
physical batch of 48 is the initial historical reference, subject to the real
memory and power preflight. Do not emulate it through accumulation.

The workstation profile proposes a 450 W GPU ceiling to leave CPU headroom.
This document changes no power limit. At launch, record the actual authorized
limit and measured peak GPU power, VRAM, CPU load, batch throughput and verifier
latency. If the machine cannot apply the intended limit, fail preflight rather
than assume the UPS constraint is satisfied. DGX Spark/other machines require
their own measured profiles; an SSH alias does not establish available capacity.

Write checkpoints atomically. Keep step zero, milestone, best-development,
interrupted and final artifacts. Retain at least the latest five periodic
checkpoints. Never prune the source checkpoint. An interrupted V2 run resumes
only when checkpoint, data, tokenizer, verifier and config identities match.

W&B must initialize online before optimization. Store the full resolved Hydra
tree, all constructor defaults, source checkpoint and config hashes, data and
split manifests, token IDs, backend versions, action/axiom policies, loss masks,
resource settings and seed. Redact credentials; record credential presence or
service identity instead. Attach immutable artifact references. A logging outage
must remain visible and pause at the configured durable checkpoint boundary;
never label an offline run as fully tracked.

Record target-token probability, margin and entropy at operation, branch,
argument/value and structural positions separately. Record free-running first
error, trace shape, intermediate correctness, proof completion and retention
alongside these metrics. The acceptance document defines the denominators.

## T09: exact token and termination accounting

A target token counts once when its label is active. Numeric answer weight 5
changes the loss, not its exposure count. The 70/30 mixture is by unweighted
loss-bearing target tokens. Keep separate focus and retention counters for each
lesson. Only current-focus tokens count toward a changed lesson's minimum
exposure; replay still counts toward its reported total exposure and retention.

Choose the next stream by the largest deficit from its token allocation. Record
actual counts after each batch because trace lengths vary. The last full batch
may exceed a budget by at most one physical batch of admitted active target
tokens; record that overrun. Comparisons use actual token counts and bound the
candidate difference by that same rule. Do not truncate targets to hit a budget.

For full-run feasibility, let F be the sum of required focus tokens across all
changed/new lessons. Require `F <= 0.70 * full_target_token_budget` before launch,
then reserve additional exposure for non-graduated lessons. This is a necessary
budget check, not a guarantee of convergence. An unchanged lesson can pass its
new disjoint baseline evaluations without optimization if it already meets the
V2 contract. Changed/new lessons cannot waive their minimum exposure.

Stop curriculum optimization early when all required exposures and graduation
gates pass. Release evaluation still runs. If the cap is exhausted first, save
a final incomplete-run artifact with every unfinished lesson and failing metric.
Do not extend the cap or reduce a gate silently. A new exposure plan may retain
that checkpoint, but it is a new explicitly recorded experiment decision.
