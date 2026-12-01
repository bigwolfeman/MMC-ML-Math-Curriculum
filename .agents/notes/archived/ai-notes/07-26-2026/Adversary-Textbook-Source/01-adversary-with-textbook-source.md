# Adversary LoRA with textbook chunks as source material

**Status:** idea, not built. maintainer 2026-07-26.
**Related:** `src/olympiad_data/rl/` (rollout DSL, 7 reward routes),
`src/olympiad_data/certification/` (oracles), the audit harnesses in `scripts/`.

## The idea

Train a LoRA as an **adversary** that writes harder problems for the base model
to solve. Feed it **chunks of math textbooks as source material**, so it has
something to push its own boundaries against rather than only recombining what
the curriculum already contains.

## The verification problem, and why it is not fatal

The obvious objection (the maintainer raised and answered it in the same breath): an
adversary that authors a problem *and* its answer will simply cheat — nothing
forces its answer to be correct, and "produce a problem the base model gets
wrong" is trivially satisfied by producing a problem with a wrong key.

**This repo is unusually well positioned to solve that**, because it already
separates the two roles:

- generators produce a problem plus a `cert_payload`
- **certification oracles independently recompute the answer** from that
  payload and never consult the generator's answer string

That separation is the whole defence. Three escalating designs:

### Tier 1 — adversary emits PARAMETERS (safe, cheap, limited)

The adversary chooses instance parameters within an existing verified family.
Correctness is true by construction; the oracle still checks. Reward = base
model fails while certification passes.

*Limit:* it can find hard **instances**, never new **mathematics**. Sharpens
the distribution, does not extend it.

### Tier 2 — adversary emits a GENERATOR + an ORACLE (this is where textbooks come in)

The adversary reads a textbook chunk and proposes a new family: a generator in
the existing trace DSL **and** a certification oracle that recomputes the
answer by an independent route. They are then checked against each other over
many seeds exactly as existing families are.

Agreement between two independently-written computations is real evidence.
Disagreement is a hard fail. This is the same contract the corpus already runs
on, so nothing new has to be invented to enforce it.

**The repo's audit harnesses become the adversary's fitness filter, for free:**

| harness | rejects |
|---|---|
| `scripts/audit_answer_shape.py` | constant / single-answer families |
| answer-distribution + collision scan | guessable or non-deterministic targets |
| `scripts/audit_token_budget.py` | traces that truncate their own answer |
| groundedness scan | questions that do not state their own data |
| leak heuristic (see below) | answers copyable from the question |
| `trace_dsl` `strict_grounding` | magic jumps / ungrounded values |

Anything the adversary proposes must survive all of them. That is a much
stronger bar than "a human skimmed it".

### Tier 3 — independent formal checker

For open-ended problems, verification needs Lean or SymPy rather than a
second hand-written oracle. `CLAUDE.md` already describes the trace DSL as
"Lean-shaped without being Lean yet" — this is the payoff for that choice.

## The failure mode that will actually bite: degenerate difficulty

An adversary rewarded for "base model fails" converges on **difficulty without
insight** — enormous intermediates, pathological edge cases, adversarial
formatting — because reward cannot distinguish *hard* from *annoying*.

We have live evidence of both halves of this from the 2026-07-26 audit:

- **62.7** drew `C_20`, rendering `\binom{40}{20}=137846528820` and carrying a
  10-digit value through four more lines. Long and hard-looking; taught
  nothing extra, and blew the 512-token ceiling.
- **62.7 again**: its actual defect was the opposite end — `n=2` makes `C_2=2`
  smaller than every modulus, so `mod` is a no-op and the answer is the
  constant `4`. Degenerate in the easy direction.

So the reward needs at minimum a **length/size penalty** and a
**guessability floor**, or the adversary optimises straight into the
62.7 failure mode. Difficulty and insight are different axes.

## Where textbook chunks help most

Not as text to imitate — as a **source of families we do not have**. The
measured gaps as of 2026-07-26:

- synthetic geometry as proof objects (already flagged in `CLAUDE.md` as a
  major hole: angle chasing, cyclic quadrilaterals, power of a point,
  Ceva/Menelaus)
- abstract algebra (groups/rings/fields) — essentially absent; band 84's
  permutations is the nearest thing
- structural results over arbitrary *n* rather than concrete 2x2 / 3x3
- proof tactics that exist but are one-off: `invariant` appears in **2**
  stages, `bijection` in **3**, `descent_step` in **9**

A textbook chapter on invariants is exactly the raw material for turning
`invariant` from 2 stages into a band.

## Open questions before building

- **Licensing / provenance of the textbook corpus.** Not a technical
  question but it gates the whole thing.
- Does the adversary train against the *current* base checkpoint (moving
  target, risk of oscillation) or a frozen one?
- Tier 2 requires the adversary to write code. What is the sandbox story?
  See `src/olympiad_data/rl/security.py` — there is already a security
  module in the RL stack that should be read before designing this.
- Contamination: textbook problems may appear in evaluation benchmarks.
