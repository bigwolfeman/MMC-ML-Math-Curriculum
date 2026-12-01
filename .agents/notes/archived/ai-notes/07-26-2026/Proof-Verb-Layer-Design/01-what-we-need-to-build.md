# What we need to build: proof-verb layer + coverage + tactic-stage repair

**Date:** 2026-07-26. Working list, agreed with the maintainer, to execute after compaction.
**Everything below is measured, not assumed** — commands are in section 5 so any
number can be re-derived.

## 0. Two corrections to earlier claims in this session

I twice told the maintainer things that the corpus contradicts. Recorded so the design
does not get built on them:

- **"There is no induction / contradiction / pigeonhole."** Wrong. `26.2/26.3/26.4`
  are weak/strong/structural induction, `18.6` is a contradiction skeleton,
  `15.7`+`25.10` pigeonhole, 7 extremal stages, 7 invariant stages, 20 descent /
  Vieta-jumping stages.
- **"Synthetic geometry is a major hole."** Stale — that line is in `CLAUDE.md`'s
  blind-spots section from when only stage 4 was verified. Reality: `11.1` Ceva,
  `11.2` Menelaus, `11.8` Ptolemy, `10.1` inscribed angle, `10.2` cyclic quad,
  `11.11` homothety, `11.12` inversion, `21.11` inversion circle→line,
  `27.10` Ceva/Menelaus again. **`CLAUDE.md`'s blind-spot list needs a pass.**

- **"169 stages name the technique in the question — those are defects."**
  Backwards. See the contract in §0.5: the question naming the method is
  *required*, because it is what makes the trace shape deterministic.

- **"Abstract algebra: 0 stages — the biggest structural absence in the
  corpus."** Flatly wrong, and it was ranked #1 in §3 on the strength of it.
  **Bands 38/39/40 are groups / rings / assembly — 46 stages** in
  `generators/abstract_algebra/{groups,rings,assembly}.py`, registering as
  `abstract_group_38_N` / `abstract_ring_39_N` / `abstract_algebra_assembly_40_N`.
  Route inventory (measured, 8 seeds/stage) is a full undergraduate syllabus:
  `cosets`, `hom_test`, `kernel_image`, `normal_test`, `quotient`,
  `orbit_stab`, `class_equation`, `subgroup_test`, `perm_compose`,
  `order_gcd`, `ideal_test`, `quotient_ring`, `irreducible`, `poly_div`,
  `field_test`, `domain_test`, `units`, `characteristic`, `crt`.
  My scan matched topic keywords against *generator names*; these register
  under `abstract_*` names inside a package, so a name-based scan cannot see
  them. **Lesson: name-scans are not coverage measurements.** Three of the four
  corrections on this page come from the same root cause — asserting corpus
  structure without reading or running the code.

- **"`fix:` / ∀-introduction is genuinely absent — the one verb with no existing
  home."** Wrong, and wrong the same way as the algebra claim. **24.7
  (`atoms_forall_intro_24_7`) already emits
  `use: forall_intro binder=t; eigenvariable=t0; fresh={t0}`** with an
  `nd_scope` freshness check and an oracle enforcing it. What 24.7 lacks is the
  *derivation*: `check: nd_close T1 by=square_nonneg` is a label, and
  `answer: t^2>=0` is verbatim in its own question. Separately, **13.8** already
  produces a genuinely uniform-in-x argument with a computed, non-leaked answer
  (`rw: −x²+4x−15 = −(x−2)²−11` / `use: sq_nonneg(x−2)` / `answer: −11`) — the
  derivation without the binder. **The true gap is narrower than "the verb":
  nothing asks a universal over an infinite domain AND discharges it with a
  visible uniform derivation.** The binder exists; the math under it does not.

**The real gap is not the topics. It is that tactics are not first-class in the
trace DSL** — and where a tactic verb DOES exist (24.7's `forall_intro`), the
derivation beneath it is a label. Every "missing" claim on this page that I
made from a name-scan turned out to be a *hollow existing implementation*
rather than an absence. That is the actual pattern, and it changes the work
from "build new bands" to "put derivations under verbs that already ship".

## 0.6 Two `trace_dsl` groundedness bugs — found independently by two agents

Both are live in `trace_dsl.py` and both undermine `strict_grounding`, which is
the gate the whole trace-grammar rewrite leans on.

1. **Coefficients glued to variables are invisible to groundedness.**
   `_NUMBER`'s `(?!\w)` lookahead, plus `²` counting as a Python `\w`
   character, means:

   ```
   _literals("P(n)=3n²+2n+5")     -> {'5'}          # 3 and 2 both vanish
   _literals("P(n)=3*n^2+2*n+5")  -> {'3','2','5'}
   ```

   **128 of 838 stages (15%)** already write implicit multiplication in their
   *questions* (5.6, 7.1, 7.4-7.7, 8.5, 8.6, 10.7, 11.4, 11.16, 11.18,
   12.1-12.10, …). Each is a latent trap for the rewrite: route it through
   `strict_grounding=True` and its coefficient is rejected as ungrounded.
   Candidate fix is to let `_NUMBER` match a digit run preceding a letter, but
   **that changes what passes groundedness corpus-wide, including behind the
   frozen frontier — The maintainer's call, not a unilateral edit.**

2. **`_produces` absorbs RESULT literals into `known`**, so a value appearing as
   an intermediate result retroactively grounds a *later* line. Reported symptom:
   a residue sweep passed at m=5/6 and failed at m=7 purely by that coincidence.
   This is a soundness hole in the gate, not a cosmetic one.

**Also dead:** `oracles/_ops_synthesis.py::_induction_divisibility` is a real
residue-sweep certifier dispatched at `descent.py:368` on
`prove_leaf: … induction_skeleton kind=divisibility`. **No generator emits that
kind** — measured, the only literal kind emitted anywhere is `structural`. A
working certifier exists for a family nobody generates.

## 0.5 THE CONTRACT every item below must satisfy

**The maintainer, 2026-07-26:** *"Because this is pretraining data there must be zero
ambiguity as to how a trace should be sampled. Everything must follow logically
100% of the time... the question has to make it clear exactly what the trace
shape will be. RL is where we make its ability to handle broader questions,
where it learns to choose what pieces to pick."*

| | determined by the question? |
|---|---|
| trace shape (which steps, what order) | **YES** — else non-unique target, unlearnable |
| answer value | **NO** — else nothing to learn |

**The question fixes the procedure; the computation produces the values.**
Stating the method is correct. Stating the result is a leak. Do not conflate.

Consequences for this design list:
- Every new verb must make the trace *more* determined, never less. Naming a
  step's logical role does exactly that, so the verb layer is contract-positive.
- Every new stage needs its branch structure disclosed in the question. If a
  stage has cases, the question must say which case it is in — or the case must
  be forced by the stated data.
- **New gate needed (does not exist yet):** the exact-question collision test
  catches same-question → different *answer*. Nothing catches same-question →
  different *trace shape*. That detector is a prerequisite for trusting any of
  the new stages below. Nearest prior art: the ungrounded-operator detector
  (27.4 drew `op=±` while a question template omitted the operator).
- Selection/back-tracking stay out. They are RL's job.

## 1. The actual problem: tactics have no step-level verb

`route:` (613 stages) names the method for the *problem*. What is missing is the
*logical role of each step*. Today that role is smuggled into mnemonic IDs:

```
26.2  claim: B1 = S(1)=7            <- base case, but the verb is "claim"
      claim: IH = S(k)              <- induction hypothesis, verb is "claim"
      claim: ST = S(k+1)            <- induction step, verb is "claim"
      prove_leaf: L_ind induction_skeleton closed_form=...

18.6  claim: H_assume exists integer x with x^2==2 mod 8   <- the negation
      depends_on: contradiction <- {H_assume, L_qr}        <- the ⊥
```

The model must infer "IH means induction hypothesis" from a two-letter ID. That
is exactly the kind of unnamed structure we spent this week removing elsewhere.

**Why this matters beyond tidiness — it is an RL requirement.** `proof_partial_credit`
is one of the seven reward routes in `src/olympiad_data/rl/reward_routes.py`.
Partial credit needs to know *which step did what*. Step-level verbs are what
make credit assignable at the `<|k|>` boundaries the RL spec already uses.

## 2. New verbs to add

Each is a step-level logical role, not a replacement for `route:`. Adopters are
existing stages that currently fake it with `claim:`.

| verb | marks | adopters today |
|---|---|---|
| `induct_on:` | induction variable + domain + base index | 26.2, 26.3, 26.4 |
| `base_case:` | the base instance, verified | 26.2, 26.3, 26.4 |
| `ind_hyp:` | the hypothesis assumed at k | 26.2, 26.3, 26.4 |
| `ind_step:` | k → k+1 (or strong-form k'≤k) | 26.2, 26.3, 26.4 |
| `assume:` | the negation opened for contradiction | 18.6, 23.5, 25.x |
| `contra:` | the ⊥ and the two facts that collide | 18.6, 23.5, 25.x |
| `fix:` | ∀-introduction — "let x ∈ D be arbitrary" | **none — genuinely absent** |

`fix:` is the one with no existing home. Every universal claim in the corpus is
discharged by *exhaustive check over a finite domain* (`34.8` emits
`true,checked=n`). That does not generalise to infinite domains, and it is the
single biggest logical hole in the DSL.

**Promote, don't invent** (already exist, underused): `inv:` (7 uses),
`wit:` (43), `qed:` (35 of 1088 stages), `bij:` — currently a *payload* of
`use:` in 15.3, should be its own verb.

**Gate required (non-negotiable, this is how the last renderer bug happened):**
every new verb needs a renderer + a test asserting an unrendered op emits no
derivation line. See the `verified_goal_steps` coverage tests — an op with no
renderer silently reverts a stage to a magic jump.

## 3. Coverage gaps — verified, ranked

| gap | measured | note |
|---|---|---|
| **General-*n* / proof-shaped structure** | **~0** | **This is the real gap, and it subsumes what I mis-filed as "abstract algebra".** Bands 38-40 cover the algebra *topics* thoroughly but every stage is *compute-in-a-concrete-structure*: `ord(5)` in `Z_9`, zero divisors of `Z_8`, does table `T` define a group on `Z_3`. Nothing proves a statement about an *arbitrary* group, ring or integer. Same shape in linear algebra: all concrete 2x2/3x3, so Putnam-style claims (`A³=A ⇒ tr(A) ∈ ℤ`) have no home. **The missing thing is not a topic, it is the ∀-introduction move** — which is exactly the `fix:` verb in §2. The two items merge. |
| Bijective proofs | 2 stages | 15.3, 20.14 |
| Pigeonhole | 2 stages | 15.7, 25.10 |
| Generating functions | 2 stages | 15.14, 20.8 |
| Complex numbers | 5 stages | mostly bridges (11.16, 11.18) not content |

Decent already, do not rebuild: AM-GM/Cauchy-Schwarz (9), Vieta/polynomial (9),
descent/Vieta-jumping (20), functional equations (14), extremal (7),
invariant (7), synthetic geometry (9 + 5), **abstract algebra (46, bands
38-40)**.

**Incidental finding while sampling bands 38-40** — not chased, recorded so it
is not lost. 39.5 emits `eval: a·b≡0 ← a∈{2,4,6}`, which *asserts* the
zero-divisor set rather than deriving it (a magic jump), and its `check:` line
verifies `0∉zero_divisors ✓` — a triviality that is true by definition rather
than an independent check of the answer. If that pattern is band-wide, bands
38-40 have a trace-quality problem despite having correct answers. **Unmeasured
beyond three hand-sampled stages; needs the audit harness before anyone acts on
it.**

## 4. Defects in the existing tactic stages — fix before extending

The stages teaching the most transferable tactics are among the leakiest in the
corpus. Measured over 300 draws, "answer appears verbatim in the question":

| stage | tactic | leak | distinct | modal |
|---|---|---|---|---|
| **26.2** | weak induction | **268/300 (89%)** | 63 | 3.0% |
| 15.3 | bijection | 100/300 (33%) | 27 | 27.3% |
| 15.7 | pigeonhole | 81/300 (27%) | 34 | 11.3% |
| 15.5 | invariant | 50/300 (17%) | 6 | 31.0% |

- **26.2** puts the closed form in `given: statement="forall n>=1, S(n)=7*n+..."`
  and answers with that same closed form. It also draws degenerate coefficients
  (`0*n*(n-1)/2` — the quadratic term vanishes). The fix is the one from
  71.4/52.6.3: the question states the *recurrence* or the first few terms, and
  the closed form is what must be derived.
- **15.3** draws degenerate instances: paths (0,0)→(6,0) with steps R,U has
  exactly one path, so `C(6,6)=1`. Needs a non-degenerate endpoint.
- **15.5** has 6 distinct answers at 31% modal — verdict+witness applies
  (`not possible,balance=30`).
- **15.7**'s answer is always modulus+1; needs instances where the box count is
  not read straight off the question.

## 5. Reproduce any number here

```bash
# verb inventory across all 1088 stages
PYTHONPATH=src ./.venv/bin/python -c "...route/verb prefix histogram..."
# topic coverage by generator name
PYTHONPATH=src ./.venv/bin/python -c "...regex over GeneratorRegistry names..."
# leak + distribution per stage
PYTHONPATH=src ./.venv/bin/python -c "...answer in question_template over 300 seeds..."
```
Harnesses that already exist and should gate all new work:
`scripts/audit_token_budget.py`, `scripts/audit_answer_shape.py`,
`scripts/audit_trace_quality.py`, `tests/generators/test_token_budget_repair.py`,
`tests/generators/test_verdict_stages_carry_a_witness.py`.

## 5.5 The gate that must be built FIRST

Nothing in §6 can be trusted without it. **Trace-shape determinism detector:**
for a fixed question, is the sequence of trace verbs unique?

Existing tools do not cover this:

| detector | catches | misses |
|---|---|---|
| exact-question collision | same question → different **answer** | different **trace** |
| groundedness scan | question does not state its data | question states data but not which *branch* |
| ungrounded-operator | an undisclosed operator choice | any other undisclosed shape choice |
| `strict_grounding` | ungrounded *values* | ungrounded *structure* |

Shape: for each stage, bucket draws by `question_template`; within a bucket
assert the verb sequence (and `route:` payload) is identical. Any bucket with
two skeletons is a non-unique target. Stages with case-branching are the
obvious suspects — 217 stages emit `case:`.

## 6. Suggested order

0. **Build the trace-shape determinism detector (§5.5).** It gates everything
   else, and it may well find existing violations — 217 stages emit `case:`.
1. **Fix the four tactic-stage leaks (26.2, 15.3, 15.5, 15.7).** Cheapest, and
   they are the stages whose signal transfers furthest. 26.2 first — 89%.
2. **Add the verb layer** to the induction and contradiction stages that already
   exist (26.2-4, 18.6, 23.5). No new math, pure re-rendering, immediately
   testable, and it is the prerequisite for `proof_partial_credit` in RL.
3. **`fix:` / ∀-introduction** — new verb *and* new stages, since nothing today
   proves a universal over an infinite domain. **Promoted: this is now the
   largest item**, because the "abstract algebra band" I had ranked #4 does not
   need building. The gap there was never the topics — it is that all 46
   stages compute inside a concrete `Z_n` and none reasons about an arbitrary
   structure. Generic-element proofs over bands 38-40's existing material are
   the natural second wave of `fix:` stages.
4. Deepen bijection / pigeonhole / generating functions from 2 stages each.
5. Audit bands 38-40 for the asserted-set / trivial-`check:` pattern noted in
   §3. Cheap (the harnesses exist), and it is ahead of the 32.5 frontier so it
   is still fixable.

**Constraint on all of it (the maintainer, 2026-07-26):** no stochastic search traces in
pretraining — a branch that could have gone either way makes the target
non-unique at a position, which is the unlearnable-target defect. Deterministic
dead-ends (instance forces the failure, recovery is canonical) are fine and
already exist at 4.2%. Search belongs in RL.
