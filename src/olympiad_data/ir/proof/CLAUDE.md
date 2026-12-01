# olympiad_data.ir.proof — the Proof IR

Design doc: `.agents/notes/archived/ai-notes/08-21-2026/Proof-IR-Design/01-design.md`.
vlt thread `post-training-phase`.

> **Why this exists — corrected 2026-08-21.** The justification is bands 24-28:
> 59 proof stages with no structured record, certified by regex over prose. It
> is NOT "so we can import AIME." MATH-500 is 500 problems and AIME is 90 —
> those are **eval sets**, not seeds. Public datasets are a shape/archetype
> REFERENCE we write generators around (see the root `CLAUDE.md`, "THE NL
> CURRICULUM IS A SEPARATE RUN"). The proof IR's role in that is real but
> narrower than first framed: MATH/AIME archetypes need casework, modular and
> bounded-search nodes, which arithmetic chains cannot express. Generators
> supply the volume; this package makes their claims checkable.

The arithmetic IR one level up represents what a record **computes**. This
package represents what a record **claims**, and how each claim is discharged.

## Why it exists

Measured 2026-08-21 over all 1,116 registered stages
(`scratchpad/verb_census.py`, `payload_census.py`):

- **406 distinct `ReasoningStep.operation` tags, 267 of them (66%) in ≤2
  stages.** The trace vocabulary is not a language; it is 406 ad-hoc strings,
  and `trace_dsl.register_op` keeps it open at import time.
- **627 stages carry no `cert_payload` at all; 289 carry a flat ad-hoc dict;
  only 200 carry a structured record** (`leaves`/`checks`, and those are exactly
  bands 57–62 and 71–84).
- **Bands 24, 25, 26, 28 — the proof-machinery bands — are 0/15, 0/15, 0/14,
  0/15.** 59 stages of genuine proof reasoning with no structured record. Their
  oracles regex the rendered prose; `oracles/number_theory.py:1458` certifies a
  descent step by substring-matching `"x=2z forces y even"`.
- `ReasoningStep.justification` is `None` on every step of every band sampled.

**This is not a new trace format.** It is the typed source record behind the
trace we already emit: `operation` → node kind, `content` → typed payload,
`justification` → the discharged obligation. Existing bands keep their rendered
text, exactly as GSM8K's `<<calc>>` chain became `Relation`s without changing
GSM8K.

## The two rules that shape everything

**D1 — this package EMBEDS the arithmetic IR, it does not replace it.**
`eval:` / `rw:` / `compute:` stay `ir.schema.Relation` over `Fraction`. 508
stages use `eval`. Computation inside a proof is already solved and already
certified. `ProofRecord.body` holds `Relation` nodes directly, imported
unchanged; `node_name()` bridges `Relation.target` and everyone else's `.name`.

**D2 — the proposition language is exactly what the discharge backends can
decide.** Quantifiers are **bounded only** (`FiniteSet` / `IntRange` /
`Residues`, each capped at `MAX_DOMAIN_SIZE = 10_000` to match
`z3_backend._MAX_BOUNDED_DOMAIN_SIZE`). An unbounded domain is rejected at the
parser *and* at the constructor, so a builder cannot sidestep it. Unbounded
universals are reachable only through `CaseSplit` (residues) or `Induction`
(base + step), which carry their own obligations.

> **No node exists that nothing can check.** This is the rule that stops the
> Prop language from drifting into wishful notation. If you are about to add a
> node kind, first name the backend that decides it. If you cannot, do not add
> it — `ir/CLAUDE.md`'s standing instruction applies here too: *do not fake it.*

## `prop.py`

`Prop = Compare | Divides | Congruent | Member | Not | And | Or | Implies |
Forall | Exists`. Same discipline as `ir/expr.py`: recursive-descent parser (no
`eval`, no `ast`), immutable nodes, exact evaluation over `Fraction`, ONE
canonical rendering that is a fixed point.

Arithmetic operands are **not** re-tokenized here. The parser scans the maximal
arithmetic span and hands the raw slice to `ir.expr.parse_expression`, so there
is exactly one arithmetic grammar in the codebase.

Two gotchas fixed at build time, both found by testing rather than reading:

- **`(mod m)` opens a parenthesis but is not part of the operand to its left.**
  Without `_MOD_GROUP_RE`, `n^2 ≡ 0 (mod 4)` parsed its right operand as
  `0 (mod 4)` and died. The scanner breaks on `(mod` at depth 0.
- **`¬` is always rendered parenthesized.** `¬x < 0` re-parses correctly, but a
  human auditor reads it as `(¬x) < 0`, and these traces get read by hand.

`evaluate_prop` **raises** on an ill-typed proposition (divisibility by zero,
congruence mod 0, non-integer operands) rather than returning `False`. A
silently-false undecidable claim is the exact failure this package exists to
prevent.

## `schema.py`

`Hypothesis` / `Step` / `Case` / `CaseSplit` / `Induction` / `ProofRecord`.

Construction fails fast on **syntax**; every semantic check (does the rule
exist, does the obligation discharge, is a premise load-bearing, do the cases
cover) belongs in `validators.py` and is fail-closed but non-throwing — the same
split the arithmetic IR makes.

- **The body is FLAT.** A case branch names the flat nodes that support it
  (`Case.support`) rather than nesting a sub-record. One traversal for
  defined-before-use, dead steps and the DAG, and it matches how the trace
  renders — as lines, in order.
- **`CaseSplit` coverage needs no bespoke obligation.** `∀var∈domain: ⋁guards`
  is a bounded universal claim, which `evaluate_prop` already decides. It is
  *also* routed to `finite_branch_partition` / `modular_branch_exhaustive` —
  two backends that deliberately do not share an evaluator.
- **Case order is canonical.** A case split is exactly where a generator would
  otherwise leak a free choice into the target, which the pretraining contract
  forbids: the question must fix the trace SHAPE.
- **`Step.premises` is the edge that does not exist today.** `Relation` gets its
  dependency edge free by naming variables in its expression; proof steps in the
  current curriculum have `depends_on` in only 81 of 1,116 stages.
- **`Induction` requires two distinct nodes** for base and step. One node
  discharging both halves is a hand-wave, and the constructor says so.

### `ProofRecord.without_premise(step, premise)`

The mechanism behind the `premise_relevance` obligation — the proof analogue of
`IRRecord.with_fact_value`. **Drop a premise and the step must STOP
discharging.** If it still discharges, the premise was decoration and the step
is ceremony. This is the automated detector for the failure mode this project
keeps hitting (constant traces, `generate_reasoning()` returning `()`).

## D5 — do not let one evaluator serve both sides

`oracles/probability_stats.py` and `oracles/discrete_structures.py` deliberately
use independent reimplementations (`_independent_finite.py`) rather than the
generator's `exact_finite.py`, so a shared bug cannot double-confirm an answer.
A proof IR that let the builder and the checker share one `Prop` evaluator would
destroy that property. **The discharge backend must stay independent of the
builder.** Convenience is not a reason to collapse them.

## Solver discipline (inherited, non-negotiable)

Anything reaching z3 goes through `traces/tools/z3_isolated.py`, which runs each
obligation in a *spawned* worker subprocess. Z3 `abort()`s natively on ill-typed
formulas — a Python `try/except` cannot catch a C `abort()`, and one killed a
run at 3.78M steps. Workers are `threading.local` because the async curriculum
loader is multi-threaded. `UNKNOWN` and `UNAVAILABLE` are **never** `VERIFIED`.

## Status

Built and gated: `prop.py`, `schema.py`, `tests/ir/proof/` (172 passed).
Mutation-tested — disabling the self-citation guard, the case-guard scope check,
or `Forall`'s false branch each makes tests fail.

Not built: `rules.py` (the closed rule registry), `discharge.py`,
`validators.py`, `render.py`, and the band migrations. See the design doc's
10-phase build order; each phase has a gate.

## Tests

```bash
./.venv/bin/python -m pytest tests/ir/proof/ -v -p no:randomly
```
