# Agent Note: one question, one target in 47 old stages (Q-DSL W2-W4)

Status: implemented

## Problem

The Q-DSL audit (`ignored/spec03/audit/q-dsl/report.md`, W2-W4) found three defect kinds in
old generators.

- 26.2, 26.3 and 26.4 failed certification on every draw. The strategy validator did not
  know the keys `weak_induction`, `strong_induction` and `structural_induction`, so
  `ShardManager._generate_shard` raised `Certified shard generation failed` and a run
  stopped at band 26. The old 26.2 also printed its closed form in the question, and the
  old 26.3 called a one-predecessor step "strong".
- A question had two targets. The generator drew a choice that the question did not
  state: a factor or root order (12.2, 12.3, 12.4, 12.7, 12.16), a distractor name (17.4,
  17.7), a theorem name (21.15), a hypothesis label and a descent depth (26.9, 26.10),
  a notation (3.2, two generators), a witness (8.1), a route (14.6), a split point (14.9),
  a test point (66.4), a lane (22.x, 23.7, 23.8), or one printed product of two inputs
  (77.2, 78.8). Over seeds 1-400 the exact-question collision count was 603 across 29
  stages.
- Answer forms the question did not fix: 2.20-2.23 and 2.26 answer 1 or 0 to "True or
  false", 72.2, 72.8 and 9.5 answer a verdict word the question never listed, 66.3's
  last line disagreed with its answer.
- 28.7, 28.8, 30.7, 30.8 and 30.12 printed one constant CRT pair with an asserted merge
  and never named AB^2. 18.12 answered 0 on 51% of draws. 24.7 answered a copy of its
  claim.

## Decision

- `traces/strategy.py` knows the three induction keys. Each key needs exactly one
  `prove_leaf: <ID> induction_skeleton` leaf of the matching `kind=` and one
  `check: induction` line. The descent oracle certifies a new `kind=two_step` leaf (both
  bases, and F(k+1) == rule(F(k), F(k-1)) as a polynomial identity) and ties the leaf to
  the `given:` statement and to the `answer:` line (`induction_statement`).
- 26.2 is the hockey-stick sum c·i(i+1)…(i+m−1), m in {2,3}. 26.3 is a(k+1)=2a(k)−a(k−1)+2e
  with two bases. Neither question prints the closed form.
- A hidden choice is fixed by a rule (ascending order, smallest witness, every competing
  route, the first lane name), or the question names it (per-lane templates for 22.x,
  23.7, 23.8; the inputs |Δx| and f′(x) for 77.2). Where a random pick became a rule, the
  generator still calls the RNG and drops the result, so every other draw stays the same.
- The answer key is in the question: "Answer one if true, zero if false." (in words: a
  numeral there would be a question number the 2.x tool program never reads), "Answer a,
  b or c." for 72.x, the two verdict phrases for 9.5.
- `olympiad_capstone.crt_merge_lines` computes the CRT merge in four lines (shared by
  28.7, 28.8, 30.7, 30.8, 30.12); each question states the pair and asks for AB^2.
- 18.12 draws its a=b edge on 1 draw in 8. 24.7 answers the square form v^e=(v^(e/2))^2>=0.
  Its Lean lane uses `even_power_square_<v>` (`ops/lean.py`): the body states
  `v ^ e = (v ^ (e/2)) ^ 2` by `ring` and closes by `sq_nonneg`, so every number of the
  answer is in the body (L58). 24.21 keeps `Even.pow_nonneg`.
- The 22.x gap-stage equality lane (22.1-22.5, 22.10) draws b ≠ a on half its draws
  (2026-11-07). Naming the lane in the question made b = a, and so the answer 0, a
  function of the question (L53). The audit's outcome is now computed: `attained` with
  gap 0, or `rejected` with the gap. The gap-leaf oracle accepts `rejected` only when
  a ≠ b.
- The family files follow the generators: records re-rendered from real draws (2.x,
  23.8, 22.x, 24.7), the 3.2 generator-0 lane is `record` (its beside records equalled
  the old stage's records once B-1 was met), and the 24.7 `exclude:` on the domain is
  gone (every template states ℤ).
- Two tests guard this: `tests/generators/test_one_target_per_question.py` (31 stages,
  seeds 1-400) and `tests/curriculum/test_every_scheduled_stage_certifies.py` (one
  certified sample per scheduled DSL stage of both SmolLM2 schedules through the real
  shard path).

## Alternatives considered

- A pass-through for the induction keys (accept the key, check nothing). Rejected: the
  trace would certify on shape alone.
- Dropping the CRT pair from the 28.x/30.x assembly stages (DESIGN-GUIDE N-160 permits
  it). Rejected: the task asked for a computed merge, and a stated, computed CRT leaf is
  what "three-domain" means.
- Keeping the full CRT derivation (7 lines with a check) and the constant
  `depends_on`/deps lines. Rejected by measurement: 30.8 reached 672 SmolLM2 tokens. The
  merge is 4 lines, the constant `check: deps=…; branches_exhaustive=single` line and the
  gap lemma that restated the gap eval are gone, and 30.8 keeps its asserted gap value
  (no eval line) because the eval does not fit at three-digit edge coordinates. The
  `depends_on` lines stay: `_is_proof_assembly_trace` needs them.
- 22.x equality lane: make the lane `none`, or drop the lane name from the question.
  Rejected: `none` loses a lane the question can pin, and without the name the
  question no longer fixes the trace (the round-1 collision). A computed verdict
  under one template keeps both.
- 24.7: change `even_power_nonneg` for every stage. Rejected: 24.21 answers the claim
  itself (`k^6 ≥ 0`), and its pinned body would change for no defect.
- Writing the 2.x answer key with numerals. Rejected: the tool lane rejects all 1,765
  2.x python records as `ungrounded`.

## Consequences

- Collisions over seeds 1-400: 603 in 29 stages before, 0 in 344 stages after.
- Answers changed in 3.2 (LaTeX to plain p/q, one notation for both generators), 18.12,
  24.7, 26.2, 26.3 and 28.8 (edge y_B capped at 1,000 to fit 512 tokens).
- The longest record of every changed stage is at most 506 SmolLM2 tokens. 26.2, 26.3,
  28.8, 30.8 and 30.12 sit within 11 tokens of the ceiling, so any added line there must
  remove one.
- The tool pool `data/tool_pool/spec03_b2-84` holds the old questions of 2.20-2.23, 2.26,
  9.5, 23.2, 23.8 and 24.7. Rebuild it after this lands; emission was checked, Lean
  execution was not.
