# V2 RL environment

Status: specified, implementation not started

## E01: objective and language boundary

The RL environment teaches selection and search over already specified
mathematical actions. It may accept several permitted solutions of one task.
This does not change R01 for supervised pretraining. Canonical reference traces
are private evaluation artifacts, not constraints on valid RL proof order.

The policy may plan in natural language outside an action block. Only the
submitted action block is parsed and executed. The entire block must parse as
one permitted action, with no trailing commands. The episode config fixes
whether planning tokens receive policy-gradient credit; the initial profile
credits executable action tokens only. Observations, diagnostics and verifier
results never receive policy-token credit.

## E02: task and session schema

`TaskSpec` contains a task ID, immutable typed/formal statement, allowed initial
assumptions, answer or witness contract, environment digest, action policy and
resource profile. A hidden expected answer/reference proof lives only in the
verifier store. Do not leak it through state initialization, generated theorem
names, success hints, diagnostics, prompts or public artifacts.

`StateHandle` contains session ID, session generation, backend state ID, task ID
and environment digest. Handles are validated together. A raw integer from one
Lean process cannot identify a state in another process.

`Observation` contains stable goal IDs, goal statements, ordered local contexts,
exposed dependency information, visible values, available action policy and
remaining budget. Stable canonical names are used for model observations.
Backend-internal names remain implementation metadata. The full authoritative
state includes dependencies not recoverable from the printed observation.

## E03: project-owned adapter API

The names below are the required V2 adapter contract. They are not claims about
Pantograph's exact method names or about existing repository implementations.

| Method | Result and invariant |
|---|---|
| `start(task, environment)` | Initial handle and observation after environment/type preflight |
| `observe(handle)` | Observation for that exact complete state; no mutation |
| `step(handle, action, request_id)` | Typed transition result; idempotent per session request ID |
| `snapshot(handle)` | Snapshot reference bound to task, environment, root and action prefix |
| `restore(snapshot, environment)` | New valid handle after identity checks and state reconstruction |
| `finalize(handle)` | Terminal certificate or explicit validation failure |
| `release(handles)` | Reference-counted release of unneeded cached states |
| `close(session)` | Terminate workers and persist terminal accounting |

A request ID binds the full parent and action digest. Reusing it with different
contents is an error. A duplicate request returns the original result without
extra execution or reward. Every transition event records its parent, optional
child, action, normalized outcome, backend diagnostic, duration and resource use.

## E04: outcomes

| Outcome | Meaning |
|---|---|
| `applied` | Action creates a valid successor. It does not by itself mean the task is complete. |
| `action_parse_error` | Policy text violates the closed action grammar; parent remains valid. |
| `action_rejected` | Action is well formed but inapplicable or has an incorrect proposed result; parent remains valid. |
| `trust_rejected` | Action or proof violates the fixed theorem/environment/axiom policy. No usable successor is published. |
| `budget_exhausted` | A declared action or episode budget ends the attempt. |
| `context_unsupported` | A faithful focused prompt cannot fit this model profile; report lost profile coverage. |
| `stale_handle` | Handle identity is invalid. This is not a mathematical verdict. |
| `backend_unavailable` | Required executable or environment cannot start. |
| `backend_error` | Worker crash, malformed response or inconsistent internal state. |
| `complete` | Only finalization emits this after all task-specific terminal checks pass. |

Missing goals in a backend response and an empty goal list are different cases.
The adapter must distinguish them using the pinned protocol. An inapplicable
tactic does not establish that the theorem is false. Infrastructure errors
are tracked separately from policy failures and never receive positive reward.

## E05: state branching and search

The policy/search driver chooses a complete parent state, a focus and an action.
It can retain several children and return to a parent after rejection. Use the
complete saved state for branching, including coupled metavariables. Do not
merge sibling proofs by concatenating their displayed contexts or deduplicate
nodes solely by pretty-printed goals.

The initial search-evaluation algorithm is a bounded best-first tree with a versioned score
rule using policy action log probability and depth cost. Without a trained
value model, do not report a learned value estimate. The first baseline is
single-trajectory sampling with the same episode budgets. A later learned
value model requires its own training labels and experiment.

Actions can increase the number of goals. A sound case split or useful lemma
may do so. Goal count is not a universal progress score. Keep intermediate
validity as a diagnostic; success depends on task completion.

Persist the task, environment digest, action log, snapshots and counters. On
worker restart, restore a compatible snapshot or replay the action prefix.
Verify root identity and obligations. Recovery never grants repeated credit for
already accepted actions. A corrupted or incompatible snapshot fails explicitly.

## E06: rewards and answer semantics

Initial terminal reward is 1 for accepted completion, 0 for a completed policy
attempt without success. Infrastructure failures have `trainable=false`; exclude
them from policy updates and report their rate and lost budget. A policy-caused
resource exhaustion is a failed attempt, not an infrastructure failure.
Do not reward each valid action, check label, copied theorem or syntactic prefix.
This prevents unlimited credit for irrelevant lemmas and reversible rewrites.

For numeric tasks, use a typed answer comparator: exact integers/rationals,
ordered tuples, canonical sets, or declared approximate tolerances. Preserve
units and variable binding. Do not conflate a numeric distance score with
correctness. The first profile has no partial numeric-distance reward.

For formal proofs, use A06 finalization. For witness tasks, check the proposed
witness and its property against the fixed statement. Never insert the hidden
expected witness into a policy-visible goal as the answer.

The first policy update uses the existing clipped policy-loss implementation
only after adapter integration confirms log-probability alignment, reference
policy behavior and credit masks. If its algorithm cannot express the declared
rollout accounting, P06 changes it explicitly. A reward-route name in a registry
is not evidence that a corresponding verifier is connected.

## E07: compiler and runtime integration

The current RL schema names `TYPED_ENV` but its phase union/compiler do not
implement a complete typed mathematical environment. V2 adds a real environment
phase to the schema, validation, runtime dispatch, artifact types and telemetry.
Initialize state before the first policy action. Use bounded unrolled steps in
the existing acyclic rollout graph for the first integration. The search driver
can branch over state handles without pretending the phase graph supports cycles.

Map terminal certificates into existing gate report types. Keep `answer_exact`
for compatible legacy outcome tasks only; do not alias it as a proof verifier.
Keep policy completions separate from reference-problem certification. Connect
actual proof certificate production before exposing any proof-reward metric.

## E08: resource and service profile

The profile owns initial limits for action bytes, timeout, heartbeats, episode
steps, total wall time, snapshots and open goals. All are enforced by the
service, not merely included in a prompt. A timeout consumes the assigned
budget. Cache accounting must not let a cached proof evade an episode's declared
search cost comparison; report cached and uncached latency separately.

Use a persistent CPU worker pool with pinned environments and isolated sessions.
The first workstation profile has two Lean workers and one training GPU model.
Queue formal generation and validation to avoid high CPU load during high-power
GPU work. Changing pool size or tactic budgets changes the execution profile
and requires a new recorded benchmark before comparing search results.

Every metric identifies task family, backend, environment digest, action mode,
automation policy and search budget. Report pass@1, success within K independent
attempts, completed proofs per wall-clock budget, verifier latency, failure
categories and actual policy tokens. Best-of-search success is not greedy
single-attempt accuracy.

## E09: first RL optimization protocol

Training uses independent sampled trajectories, grouped by the exact immutable
task ID and behavior-policy fingerprint. Use eight trainable trajectories per
task group. All trajectories in a group have the same task and action budget.
Do not use the current fallback grouping by broad stage or reward route.
Refill an infrastructure-failed slot without changing the task, within a bounded
retry policy, or discard the group and report it. Do not silently train an
undersized group or discard mathematical failures.

For each trajectory, assign its terminal return to every model-authored action
token, including actions in failed trajectories. Compute group-relative
advantages from the eight trajectory returns, with the configured epsilon for
normalization. If all returns are equal, the group has zero advantage; record
it and do not call the resulting zero gradient evidence of learning. Average
the clipped token loss within each trajectory, then across trajectories, so a
long proof does not earn eight times the weight of a short proof by having
eight credit events.

Store behavior-policy token log probabilities at generation, with exact prompt
and action token IDs. Use the PPO-style clipped ratio against those stored
probabilities for one optimizer pass. The initial policy profile uses AdamW,
learning rate 1e-5, clipping 0.2, gradient norm 1, no entropy bonus and no extra
KL loss. It starts a new optimizer from the execution checkpoint. These are
proposed defaults requiring the RL pilot and retention gate, not measured
optimal settings. Record zero coefficients explicitly in Hydra/W&B.

Best-first search is initially an evaluation and discovery tool. Do not train
on its selected winning paths as if they were independent on-policy samples.
A future search-assisted update needs an explicit sampling/weighting objective
and a separate experiment. Discovered proofs may also enter the canonical data
admission process, subject to D05 and split integrity.

For the seed, each model call must fit the 512-token input-plus-output budget.
The 32,768-token episode allowance is the sum across calls, not an expanded
model context. Focused observations may omit unrelated goal bodies, but must
include the chosen goal's required local context and stable goal identifiers.
If a faithful focused observation plus action reservation cannot fit, return
`context_unsupported`, report the task as outside this execution profile, and
exclude it from claimed seed coverage. Do not truncate a required hypothesis.

Sampling temperature is 0.8 and top-p is 1.0 for the initial trajectory-training
profile. Store log probabilities of the actual temperature-adjusted categorical
behavior distribution. Recompute the same transform for the policy ratio. No
nucleus support truncation occurs in this first profile. A changed sampling
transform requires a new behavior-policy fingerprint and compatible likelihood
accounting. Use deterministic decoding separately for the greedy diagnostic.

Build each policy call from the fixed task, the current focused observation and
the action instruction. Do not append the complete prior transcript. Reserve
128 tokens for completion and at most 384 for input. At most 32 completion tokens
may be planning, leaving the rest for the action. Both generated planning and
action tokens consume episode budget, but only action tokens receive the initial
policy credit. A missing/truncated action is a policy failure, never an empty
successful action. All target tokens in the canonical pretraining view still
follow D04; this RL prompt policy does not alter supervised targets.

Use at most two infrastructure retries per trajectory slot. All budget limits
apply simultaneously and the first exhausted limit binds. Record which limit
ended the attempt. Cap the serialized final proof artifact at 1 MiB and each
worker at 4 GiB resident memory. An action-caused measured resource-limit breach
is `budget_exhausted`; a crash without that evidence is `backend_error`. These
values are initial profile limits, not measurements of backend memory needs.

The first RL optimization study has a proposed cap of 5 million model-authored
action tokens and retention checks every 500,000 action tokens. It requires its
own committed prediction document before optimization. Keep the execution
checkpoint immutable and apply the same retention tolerances as V04. A breach
ends optimization at a durable checkpoint. Reaching the budget without measured
improvement is a reported result, not automatic RL capability promotion.
