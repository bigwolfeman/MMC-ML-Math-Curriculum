# Agent Note: Version 2 mathematical actions and proof execution

Status: proposed

## Problem

The maintainer requested a full V2 specification after reviewing the current traces.
The earlier review proposed several paths for the same supervised setup.
The maintainer rejected that recommendation on 2026-09-05: each setup must have one
trace shape to form sharp logits. He favors retraining the existing checkpoint
using its learned priors.

## Proposal

The authoritative specification is [docs/v2/README.md](../../../../docs/v2/README.md).
It preserves one canonical target per visible setup, keeps method selection in
RL, and retains the existing checkpoint as the main initialization. Formal
proofs use Lean-owned states and completion. Compact computation retains exact
checking. Replay cannot introduce conflicting old targets under identical
visible inputs.

The specification defines data identities, scoped actions, all major curriculum
bands, strict checkpoint import, loss/optimizer and exposure policies, a real RL
state/action interface, acceptance criteria, sixteen concrete pilot lessons,
and an implementation dependency plan. The planned retraining experiment is
[here](../../../../docs/experiments/planned/2026-09-05-v2-checkpoint-retraining.md).
It makes no claim that the checkpoint will converge faster without a matched
speed comparison. The main run still starts from that checkpoint.

The earlier review is preserved as an explicitly superseded
[archived snapshot](../../archived/architecture/2026-09-05-v2-mathematical-actions-and-proof-execution.md).
Its qualitative observations remain evidence. Its recommendation to relax the
single-target rule is not a current instruction. The new spec owns the current
requirements; this note records why the decision changed.

## Alternatives considered

- Multiple supervised paths for an identical setup. Rejected by the maintainer's explicit
  requirement. Distinct mathematical setups provide method and scope diversity.
- Main training from random weights. Not selected. Preserve the existing learned
  model and start fresh optimization/curriculum state for V2.
- Continue building an independent general proof checker. Not selected. Use
  Lean for proof semantics and preserve useful exact computational utilities.
- Convert every early arithmetic trace to raw Lean. Not selected initially.
  Canonical Lean output is an explicit proof task, while compact mathematical
  execution remains available.

## Acceptance criteria

Deliver the complete linked specification and planned experiment under docs.
Validate relative links, the specification YAML, required document sections,
pilot ID coverage and numerical budget consistency. Keep V1 generators and
training processes unchanged. Archive the superseded review, preserve samples,
and record the corrected decision in vlt.

Implementation, checkpoint import, Lean execution, pilot training and release
acceptance are future work packages, not completed work in this change.

## Risks

Canonical targets alone do not establish free-running mathematical correctness.
The pilot may be too short for a new formal representation. Missing full-lane
migration coverage or an unsupported long context must remain explicit.
Actual checkpoint hashes, backend dependency locks and measured hardware profiles
bind before launch and are not invented in the specification.

The repository lacks `.agents/notes/README.md`, `docs/constitution.md`,
`docs/AGENTS.md`, `docs/experiments/AGENTS.md` and `scripts/verify_template.py`.
The user-supplied note standard and root CLAUDE.md govern this document. The
standard template check cannot run until that infrastructure exists; the V2
documents receive direct structural/link/config validation instead.
