# V2 mathematical actions

Status: specified, implementation not started

## A01: state model

An authoritative state contains an immutable task statement, typed bindings,
scoped premises, open goals, prior checked action history, resource counters
and an environment digest. It distinguishes information given by the task from
results established by the policy. A state also declares whether it represents
exact computation or a Lean proof. The backend controls that declaration.

For Lean, preserve the complete elaboration state and all dependent goals.
Metavariables shared by goals are part of the state. A pretty-printed goal is
an observation, not a sufficient snapshot or a safe state-equality key.
For computation, preserve exact typed values and dependency provenance.

A successful transition adds justified facts or changes goals while preserving
the fixed task. A rejected action leaves the parent mathematical state intact.
The rejection still consumes resources. A backend exception is an explicit
infrastructure error, not a mathematical refutation.

## A02: action record

Each proposed action carries `kind`, focused goal or binding, arguments,
referenced premises, and an optional proposed result when computation is the
skill. Scope and symbol references resolve against the current state. The
policy cannot provide the backend verdict, state digest or trusted certificate.

For supervised local-action lessons, the setup specifies the action kind,
traversal order and any method choice. The model computes the required operands
or result. For RL, the policy selects among permitted actions. Both consumers
use the same transition implementation and mathematical preconditions.

| Action family | Preconditions and effect |
|---|---|
| Exact evaluation | Resolve typed operands; compute the specified arithmetic operation; compare a policy-proposed result when required. Division requires a nonzero divisor. |
| Substitution | Match a scoped equality or assigned value; substitute at the specified occurrence without variable capture. |
| Rewrite | Apply a named checked equality/equivalence in the declared direction and occurrence; retain or create required side conditions. |
| Equation transformation | Apply the stated operation to both sides; track equivalence versus one-way implication and nonzero/sign conditions. |
| Order transformation | Preserve or reverse an inequality according to the known sign; unknown sign creates the declared obligation or case split. |
| Introduce variable | Open a typed binder with a fresh scoped symbol; extend the relevant goal context. |
| Assume and discharge | Open a local hypothesis under the required logical rule; discharge it into a checked implication or contradiction proof. |
| Apply theorem | Instantiate a permitted theorem with explicit arguments and premises; generate the remaining obligations. |
| Construct witness | Supply an existential term with its type and required property proof. |
| Split cases | Create exhaustive cases with scoped assumptions; require all branches to close. Case order is canonical in supervised targets. |
| Induction | Specify variable, base and step rule; create correctly scoped base/step obligations, including the induction hypothesis. |
| Introduce lemma | State a subgoal; the lemma is unavailable as an established premise until proved. |
| Focus and finish | Select an open goal or submit a final result/proof; focusing alone earns no mathematical progress credit. |

The implementation can group several families under existing Lean tactics.
This table is a teaching taxonomy, not a demand to implement a new theorem
kernel or invent a second tactic language. The versioned action registry maps
teaching operations to concrete backend commands and admissible arguments.

## A03: scopes and conditions

Scope IDs form a tree. Facts established inside a case or assumption remain
local until the backend checks the rule that discharges them. Names may repeat
in different scopes only when resolution is unambiguous. Alpha-renaming must
preserve results and proof acceptance. No action can cite a sibling branch's
local assumption or a future fact.

The global language supports nesting. A lesson config limits scope depth,
number of cases, expression depth and action vocabulary. These limits control
curriculum complexity. They do not remove nested proof semantics from V2.
Canonical order and binder names fix the supervised trace for each setup.

Do not confuse a valid implication with an equivalence. Squaring both sides of
an equation can introduce extraneous solutions. Cancelling a factor requires
its nonzero condition. A square-root identity depends on its domain and sign.
These conditions must exist in the state and in the visible lesson where they
matter. An action may create an obligation instead of claiming it is satisfied.

## A04: exact computation and model attribution

Reuse exact integer/rational utilities and arithmetic IR where they implement
the required operation. Do not copy evaluators into individual generators.
Extend the common utility only with an explicit domain, deterministic result
format, failure condition, and independent expected-value examples.

Two execution modes are explicit:

- `predict_result`: the policy supplies the value or next expression. The
  backend checks it. This measures the model's computational execution.
- `execute_tool`: the policy requests an operation and the backend returns its
  result. This measures tool selection and use. It does not establish that the
  model can compute that value unaided.

The setup fixes the mode for supervised training. RL episode configuration fixes
which modes are available. Record it in evaluation and W&B. Do not aggregate the
two modes into a tool-free accuracy number.

Floating-point domains require explicit error semantics. Exact lessons prefer
integers and rationals. A bounded numerical error is not a theorem certificate.
Do not accept general symbolic equivalence through numerical spot checks.

## A05: Lean backend

Lean owns formal types, binders, theorem application, proof terms and completion.
Use an existing machine interface, with Pantograph as the initial integration
candidate. Pin Lean, mathlib, interface revision and imported environment by
content digest during P02. The adapter must pass the acceptance suite against
those exact revisions. A version number copied from a paper is not a runtime pin.

The initial proof target view uses a declared restricted Lean grammar. Its
canonical script is generated from the lesson procedure, not chosen by a
nondeterministic proof search. If search is used offline to discover a proof,
the proof must be admitted through D05 before it becomes a supervised target.
Keep incidental generated names and unstable pretty-printer output out of the
canonical target. Test canonicalization across worker restarts.

The tactic policy is a versioned allowlist of actual tactics, theorem references
and argument forms. Initial local lessons permit explicit introductions,
exact terms, theorem application, scoped subproofs and controlled rewrites.
Automation such as `norm_num`, `ring`, `simp` and `omega` is available only in
lessons or RL profiles that explicitly permit it. Record tactic expansion and
proof-term dependencies where available. Parser aliases, macros and imported
lemmas must not bypass the declared policy.

Unrestricted arbitrary Lean commands are not policy actions. The episode
prelude, theorem statement and permitted declarations are fixed by the task.
The model may submit proof terms, scoped lemmas or permitted tactics within
that context. It cannot add an axiom, replace an import, redefine a constant,
change compiler options or change the theorem being proved.

## A06: terminal proof verification

Terminal acceptance requires all of the following:

1. The proof has the exact fixed theorem type under the fixed task context.
2. The kernel accepts the resulting proof term.
3. No goals or unresolved metavariables remain.
4. Direct and transitive axiom dependencies satisfy the pinned axiom policy.
5. The admitted action history satisfies the episode's tactic policy.
6. The environment digest matches the task and certificate manifest.

For the first profile, allow only the declared standard foundational axioms
`propext`, `Classical.choice` and `Quot.sound` when present in the pinned Lean
environment. Reject `sorryAx`, task-added axioms and unlisted trust mechanisms.
If a dependency requires another axiom, fail admission and record it for review.
Do not silently enlarge the allowlist. Kernel acceptance alone does not imply
this project-specific trust policy passes.

A computed arithmetic fact used inside Lean must be proved in Lean or imported
through a separately specified checked certificate reconstruction. An external
Python, Z3 or floating-point verdict is not sufficient. Initially use Lean proof
reconstruction. Do not implement an external trusted oracle for convenience.

## A07: minimal support versus correctness

A proof may have unused assumptions in its context. This does not make it
invalid. For teaching, record which premises and target operations the actual
proof uses. Distinguish that from asking an automatic solver whether it can find
a different proof after a premise is deleted. The latter is a dataset relevance
probe, not the definition of proof validity.

A lesson about induction must produce and check an induction proof. It cannot
earn its induction capability score only by evaluating a supplied formula.
A proof task may legitimately repeat its theorem in a terminal rendering. That
text is not its success criterion.

## A08: persistence and execution cost

Persist the fixed environment, statement and ordered action log. Backend
snapshots are cache entries. Restore by replay when a session restarts; compare
the reconstructed semantic state and proof obligations with the saved record.
A stale handle produces an explicit error. Never substitute the newest state.

Bound action bytes, proof size, wall time, Lean heartbeats, state count and
subgoal count. Keep warm CPU workers and batch independent checks. Formal
execution must not require loading a second GPU model. Cache only accepted
results by the full semantic environment, task and action identity. A cache hit
must preserve the same trust and resource-accounting rules as an uncached result.
