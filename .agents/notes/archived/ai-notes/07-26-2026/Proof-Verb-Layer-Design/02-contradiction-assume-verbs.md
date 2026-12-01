# `assume:` / `contra:` — proof by contradiction under the pretraining contract

**Status: DESIGN ONLY. Nothing in `src/`, `scripts/`, or `tests/` was modified.**
Author: FableContradiction, 2026-07-26. vlt thread: `proof-verb-design`
(entries 3–4, plus the revision entries after the coordinator's depth critique).

**Revision 2.** After coordinator review, stages B and C were found
answer-shallow (certificate computable in one skill-op from question data —
the derivation never becomes causally necessary, same end state as a leak) and
were **redesigned, not patched**: B′ = p-adic valuation parity, C′ =
Erdős–Gallai deficit. The coordinator's depth criterion was made mechanical
(§6) and all five designs (including the two rejected ones, kept as calibration
exemplars) were run through it and through the now-existing trace-shape gate
(`scripts/audit_trace_shape.py`, 65a75df). §5 documents the empirical results.

Empirical basis (all commands actually run; §9 lists what was NOT verified):

- Ran `contradiction_skeleton_18_6` at seed 7 — reproduced the magic jump.
- Read `trace_dsl.py` (527 lines), `formalization_bridge.py`,
  `proof_machinery.py` 25.3/25.8, `proof_machinery_atoms_refute.py`
  24.9/25.5/25.12/25.14, `proof_machinery_descent_geo.py` 26.7/26.8/26.x-decide,
  `theorem_families.py` 23.7, `formal_nd.py` oracle, `verified_goal.py`
  handshake lane, `scripts/audit_trace_shape.py` (65a75df).
- Built all designed traces through the **real** `Trace` builder with the
  proposed ops registered in-memory; ran the **real** Tier-1 gate functions
  over 2000-draw samplers; measured tokens through the **real**
  `ProblemFormatter` + StarCoder2 tokenizer. Probes: session scratchpad
  `verb_probe.py` (v1) and `verb_probe3.py` (definitive).

---

## 1. The verdict on the maintainer's question

> "It may be a brittle initial mistake followed by the correct methodology,
> like actually think about that, it doesn't make sense. Every logit in this
> is sharp, there are only correct answers here."

**Proof by contradiction is pretraining-compatible — for three sub-forms —
and the reason is exactly that it is NOT a mistake-then-recover trace.**
The "brittle initial mistake" framing conflates two different objects:

- A **search trace** contains a position where the corpus-generating process
  could have emitted two different continuations ("try mod 3" vs "try mod 4").
  At that position the target is non-unique, the logit is soft, and the stage
  is unlearnable. Banned, correctly.
- A **contradiction proof** contains no such position. Given
  `route: contradiction(<tool>)` and `goal: P`, the next line is
  `assume: negate(P)` where `negate` is a **total syntactic function** —
  per-family, template-pinned (§3, Risk A). The model is not learning
  "¬P is true"; it is learning the operator "under this route, the negation
  of the stated goal opens a scope." Every subsequent line is likewise a
  function of (question data, prior lines). Every logit stays sharp.

The semantic "wrongness" of the assumption is real but it is **quarantined in
the semantics, not in the token distribution**. In natural-deduction terms
every interior line is a sequent `H ⊢ X` ("X follows from H"), and the sequent
is *true* even when X is false. A trace that marks the scope (§3, Risk C)
contains **zero false assertions**: the assumption line is marked as an
assumption, the interior lines are marked as H-conditional, the collision line
asserts the *true* side of the clash (`2 ∉ {0,1,4}` — a fact), and `⊥` is the
correct value of the sequent `H ⊢ ⊥`. "There are only correct answers here"
is satisfied — the correct answers are sequents, not bare propositions.

One more structural point: this is not even new to the corpus. **The
minimal-counterexample / descent tactic — a contradiction proof — already
ships in ~20 stages** (23.7, 25.11, 25.12, 26.7, 26.8, the Fermat-descent
26.x lanes, band-27 descent_geo), certifies, and trains. Those stages already
write `goal: ⊥ via …`, `claim: H_min = …`,
`check: contradiction_type=proof_of_negation; discharges=H_min`. The question
"can contradiction be pretraining data" was answered *de facto* years of
commits ago; what those stages lack is (a) the ⊥-derivation written as a step
instead of a label, (b) marked scope, and — per the coordinator's critique,
now §6 — (c) answer channels deep enough that the 10–15× weight lands on the
taught computation rather than on a one-op echo.

### The strongest case against (stated honestly, then answered)

**(i) Corpus pollution by false lines.** Pretraining fits P(next | context).
If `sub: x²\bmod 8=2`-shaped lines occur inside hypotheticals while
surface-identical lines occur elsewhere as true assertions, the same local
context receives contradictory continuations *across stages*, which is
corpus-level target noise even though each stage is internally deterministic.
This is a real mechanism and it is the reason positional-only scope loses:
**answered by the `H⊢` marker** (§3, Risk C) — marked lines are a disjoint
surface distribution from assertion lines, so the statistics never mix.

**(ii) `assume:` always terminates in `⊥` in this corpus, teaching
"assumptions always die."** True, and acceptable: the piece being taught IS
"run a hypothesis to its collision." Whether to *open* a hypothetical, and
which of several tools to close it with, is method selection — the RL stack's
job per the contract. (If `assume:` is later reused for conditional-proof
intro where the hypothesis survives, the route line disambiguates:
`route: contradiction(...)` vs `route: cond_intro`. Shape stays
question-determined.)

**(iii) The refutation sub-form is "fake" contradiction.** Refuting
`∃x: x²≡2 (mod 8)` by computing the residue table is, intuitionistically, a
*direct* proof of a negation — the contradiction framing adds a scope open
and close around what is otherwise exhaustion. Conceded. But ¬-introduction
("assume H, derive ⊥, conclude ¬H") is precisely the proof *form* being
seeded, the ceremony is 3 lines (assume/contra/qed), and the interior is real
computation. The form is the curriculum content; this is the cheapest sound
vehicle for it.

### What is NOT compatible (negative results — these are load-bearing)

1. **Purely schematic contradictions.** Textbook √2-irrationality with no
   per-instance numbers fails Risk D structurally: the instance parameter
   (the prime p) is in the question, every interior line is a p-template, and
   there is **no computed value to be the answer**. Answer entropy ≈ 0 →
   answer collapse (the exact defect class of the 2026-07-23 scan). Verdict:
   irrationality only ships in a form with per-instance computation — and
   after the §6 depth gate, that form is the **valuation-parity** stage B′,
   not the one-step concrete descent (see negative result 5).
2. **Multi-collision instances.** If ¬P clashes with several known facts and
   the trace picks one, the target is non-unique. Route-pinning the tool
   (`contradiction(qr_table)`) is necessary but not sufficient — the
   *instance family* must make the pinned collision the only one the trace
   grammar can express. If guaranteeing that requires generator-side search
   over instances, the family is wrongly parameterized; **parameterize so
   uniqueness holds by construction** (sample the target from the
   non-residues; precompute the violating-instance pool at import, the
   `_VIETA_JUMPS` pattern) **or drop the stage.** Choosing among collisions
   is RL.
3. **Actual mistake-then-recover traces** ("try the wrong method, fail,
   switch") remain banned. Nothing in this design opens that door: `assume:`
   has no failure semantics, it has scope semantics. The existing ~4.2%
   deterministic dead-end stages (instance-forced failure, canonical
   recovery) are a different, already-legal object.
4. **Nested hypotheticals.** Depth-1 only. A second live hypothesis label
   reintroduces a which-scope-does-this-line-cite ambiguity and a naming
   choice. Ban until a stage genuinely needs it, then revisit with explicit
   labels `H1⊢`/`H2⊢` and a disclosure rule.
5. **One-step witness-adjacent contradiction forms — answer-shallow by
   construction (NEW, from the coordinator's critique; measured in §5–6).**
   The minimal-counterexample form's certificate is a single constructed
   witness sitting one or two ops from stated data: 23.7-style `y′=y÷p`
   (1 op — a fixed expression predicts it on **100%** of draws, measured),
   Vieta's `a′=k·b−a` (2 ops — 25.12 is borderline under the §6 gate;
   frozen, recorded, not fixed), 26.8's `m→a` (a is *stated* in the
   question). In these stages a model that ignores every `H⊢` line still
   scores 100% `gen_em` — the derivation never becomes causally necessary,
   which is the answer-leak end state arriving by a different route (high
   `tf_accuracy`, low real capability — the known signature). **The form
   itself remains legal trace pedagogy (taught at 1× weight), but NEW stages
   must not be built with one-step certificates as their answer channel.**
   This retired my own original stages B and C (§4 autopsies).

### Sub-form matrix (revised)

| Sub-form | Compatible? | Assumption | Answer (⊥-certificate) | §6 depth gate |
|---|---|---|---|---|
| Refute ground ∃ over a finite check (QR table, EG bound, invariant) | **YES** | positive ∃ (strip the goal's ¬ — zero rendering freedom) | the computed collision operand (table, deficit) | pass (measured) |
| Valuation-parity non-square refutation (B′) | **YES** | `H⊢ x²=N` | v_p(N), the odd valuation that clashes | pass (32% best shortcut) |
| Constructive collision (Euclid N=Πp+1) | **YES** (25.14 exists; verb retrofit only) | "list complete" | N (multi-op product+1) | pass by inspection; scan at implementation |
| Minimal counterexample / descent, one-step concrete witness | trace-form YES, **answer-channel NO** | pinned minimal-measure schema | y′=y÷p etc. — **1–2 ops** | **FAIL (100% measured)** — do not build new |
| Irrationality, purely schematic | **NO** (no certificate exists) | — | — | — |
| Multi-fact collision, tool not forced | **NO** (RL) | — | — | — |
| Classical RAA for a *positive* goal | marginal; keep 25.3's approach, low priority | pinned atomic negation | per underlying family | per family |

---

## 2. What 18.6 does today (ground truth, reproduced)

Ran `contradiction_skeleton_18_6` with `random.Random(7)`:

```
Q: Which residues mod 4 are integer squares? Certify $x^2\equiv 3\pmod 4$ is impossible.
given: x^2==3 (mod 4)
goal: square residues mod 4; refute target 3
use: quadratic_residue_table
claim: H_assume exists integer x with x^2==3 mod 4
lemma: L_qr square-residue table mod 4 = {0,1}
eval: {x^2 mod 4 : x in 0..3} = {0,1}
depends_on: contradiction <- {H_assume, L_qr}
check: expected_refutation=quadratic_residue; mode=assumption_to_contradiction; modulus=4; target=3; residues={0,1}
answer: {0,1}
```

The parent's reading verifies:

- GOOD: question pins tool + target; answer `{0,1}` is computed by `eval:`,
  not question-copyable.
- BROKEN: `depends_on: contradiction <- {H_assume, L_qr}` **labels** the
  contradiction; the collision `3 ∉ {0,1}` is never a step. The ⊥-production
  is a magic jump. Also: `lemma:` (line 5) *states* the table that `eval:`
  (line 6) then *computes* — result-before-derivation, backwards.
- Additional finding, same defect class as 27.4's `op=±`:
  **`proof_machinery_descent_geo.py:562`** samples
  `hyp_name = rng.choice(("H_sol","H_assume","H_least","H_min"))` and no
  question template states it — an ungrounded 2-bit choice sitting in the
  training target of the 26.x decide lanes. (Independently confirmed by the
  coordinator. Frozen band; recorded, not fixed.) The verb layer removes the
  whole defect class by **pinning the hypothesis label to the constant glyph
  `H`.**

---

## 3. Verb specification

Both ops ride the existing `register_op` mechanism in
`trace_dsl.py` — no grammar rewrite. `⊢` already appears in shipped `goal:`
payloads (`goal: ⊢ target ⟵ {C1,C2,C3}`), so the glyph has tokenizer and
notation precedent.

### `assume:` — opens the hypothetical scope

```
assume: H⊢ <hypothesis-atom>
```

- `H` is a **constant** — never sampled (see descent_geo:562 defect).
- `<hypothesis-atom>` is produced by the stage family's **pinned negation
  template**, a function `negate_<family>(goal_payload) -> str` owned by the
  generator. There is deliberately **no general negation engine**; Risk A is
  closed per-family, not globally:
  - refutation families: goal is `¬∃x: φ` → assumption is `∃x: φ`
    (strip the leading `¬` — zero rendering freedom);
  - valuation families: goal `¬∃x∈ℤ: x²=N` → assumption `x²=N`;
  - RAA-for-positive families: pinned atomic-negation table
    (`=`→`≠`, `≤`→`>`, …), one entry per goal schema the family emits.
- Payload validator (trace_dsl terms):
  `payload.startswith("H⊢ ")` else error; plus `_needs_relation` on the
  remainder. The template-equality check `assume == negate(goal)` is
  *semantic* and lives in the stage gate test + oracle (§7), not in
  `trace_dsl` (payload validators are line-local by design).

### Interior lines — marked scope (Risk C decision: explicit marker)

Every line whose content is H-conditional carries the payload prefix `H⊢ `
on its **existing** op (`sub:`, `rw:`, `use:` — no new interior verbs).
Lines that are true unconditionally (the table `eval:`, the division chain,
the sort) carry **no** marker. This is the decision and the argument:

- **Scope is hidden state, and this project's core rule is to surface hidden
  state.** Positional scope ("between assume and contra") is recoverable
  only by long-range attention over op tokens; the marker makes it local.
- **The cross-stage statistics argument is decisive**, not aesthetic: an
  unmarked H-conditional line is surface-identical to a true assertion line
  in another stage. Same context → different continuation across the corpus
  = target noise no per-stage determinism can fix. With the marker, marked
  and unmarked lines are disjoint surface distributions.
- Cost, measured: 1–2 tokens/line × 2–4 interior lines; all probe traces
  fit with ≥59 tokens of ceiling margin.
- Discipline the marker enforces at design time: **inside the scope, every
  line is either (a) marked H-conditional, or (b) unmarked TRUE
  computation.** A false *ground* identity (`2 ∈ {0,1,4}` as a bare line)
  is expressible in neither class — the grammar makes the dangerous
  sentence unwritable.

### `contra:` — derives ⊥ and closes the scope

```
contra: H⊢ <H-consequence> ✗ <true-fact> ⇒ ⊥
```

- `<H-consequence>` = the payload of the **latest** marked line (mechanical:
  no choice of which consequence to clash — depth-1, latest-line rule).
- `<true-fact>` = its negation by the family's atomic table
  (`∈`→`∉`, `≡0`→`≡1`, `>0` vs `≤0`), instantiated with values already on
  the trace. Both sides forced; the line introduces no new values.
- **Answer-channel requirement (§6): the stage's answer must appear as an
  operand of this line.** This is what makes the collision the causal
  bottleneck for the weighted tokens.
- Validator: `payload.startswith("H⊢ ")` and `"⊥" in payload` and `"✗" in
  payload`. (`⊥` and `✗` are already in `_RELATIONAL`.)

### Discharge

```
qed: ¬H ✓
```

Existing `qed:` op, no new registration. Oracle-side (§7): `¬H` must
α-match the `goal:` line. Constant surface — by design; the discharge of a
depth-1 ¬-intro *is* constant, and 3 constant lines in a 10–17-line trace
whose other lines vary is far from the ≥80% ceremony threshold.

### Trace-level structure (extends `Trace.build()`)

When any `assume` line is present, `build()` additionally requires:
1. exactly one `assume:` and exactly one `contra:`; `assume` precedes
   `contra` precedes `qed`;
2. every `H⊢`-prefixed payload lies in the span `[assume, contra]`
   inclusive; no `H⊢` outside it;
3. the trace contains a `route:` line whose payload starts `contradiction(`.

~15 lines of build-time checks in the same style as the existing
goal-position/orphan-fact validators.

---

## 4. The three stages (A unchanged; B, C redesigned after the depth critique)

All traces below are copied from probe output (built through the real `Trace`
builder, ops registered in-process), not composed by hand. Placement: new
stages in the open ≥36.10 region / next-run proof band — 18.6, 23.7, 25.x are
behind the frontier and frozen; nothing here edits them.

### Stage A — QR refutation with derived collision (unchanged; survives all gates)

> "Route: contradiction via the square-residue table mod {m}. Show no
> integer x has x²≡{t} (mod {m}); report the residue table."

`m ∈ {3,4,5,7,8,9,11,12,13,16}`, `t` from the non-residues of m. The
"report the residue table" clause pins the answer identity so answer-shape
is not a hidden choice.

Seed (m=8, t=2):

```
given: x∈ℤ; x²≡2 (mod 8) claimed
goal: ¬∃x: x²≡2 (mod 8)
route: contradiction(qr_table)
assume: H⊢ ∃x: x²≡2 (mod 8)
sub: H⊢ x²\bmod 8=2
eval: {x²\bmod 8: x=0..7}={0,1,4,1,0,1,4,1}→{0,1,4}
use: H⊢ x²\bmod 8∈{0,1,4} → 2∈{0,1,4}
contra: H⊢ 2∈{0,1,4} ✗ 2∉{0,1,4} ⇒ ⊥
qed: ¬H ✓
answer: {0,1,4}
```

Second seed (m=12, t=7): identical 10-op sequence, payloads at (12,7),
answer `{0,1,4,9}`. Worst token cost over 120 draws: **376** (m=16 chains).
7 distinct answers, modal 22%. The full 0..m−1 map before dedup is the
anti-magic-jump; `extra_literals=(m-1,)` is required (the enumeration bound
is not a question literal). The answer (the table) is an operand of the
`contra:` line, and no fixed shortcut expression over (m,t) exists —
building the table is the only route.

**Shape-determinism.** Fix the question (m,t known): constant 10-op program;
assume = strip-¬(goal); enumeration order 0..m−1 and `sorted(set(...))`
canonical; contra components forced (latest marked line + its ∈→∉ negation);
qed constant. Confirmed empirically by the Tier-1 gate (§5): 0 violations,
49/49 questions collided at 2000 draws. ∎

### AUTOPSY — original Stage B (concrete one-step descent): RETIRED

The v1 design (23.7's successor: `assume minimal y`, Euclid-lemma chain,
`eval: y′=y÷p`, gcd clash, answer y′) is Tier-1 clean and trace-sound, but
its answer fails BOTH halves of the §6 criterion, **measured**:

- fixed expression `y÷p` predicts the answer on **400/400 draws (100%)** —
  one division on stated data (`y` and `p` both in the question);
- the answer appears on the `contra:` line in only 14/400 draws
  (coincidences) — y′ is a **post-collision byproduct**; the collision is
  `p∣x ∧ p∣y ✗ gcd=1`, which never touches y′.

A model that ignores every `H⊢` line scores 100% `gen_em` here. The 10–15×
answer weight would train a copy-plus-divide head, not the descent. Retired
as a new-stage design; the family's honest replacement is B′.

### Stage B′ — p-adic valuation parity (NEW)

> "Route: contradiction via {p}-adic valuation parity. Show N={N} is not a
> perfect square; report v_{p}(N)."

Family: `N = p^v·m`, `p ∈ {2,3,5,7}`, `v ∈ {3,5,7,9}` odd, `p∤m`,
`N ≤ 2·10⁶` (import-time pool, `_VIETA_JUMPS` pattern). This is the honest
mathematical core of the x²=py² family — the proof that √p-type quantities
are irrational IS the valuation-parity argument — with the computation the
collision needs (extracting v_p(N) by repeated division with a stop test)
carried on-trace.

Seed 0 (p=3, N=243):

```
given: N=243
goal: ¬∃x∈ℤ: x²=243
route: contradiction(v3_parity)
assume: H⊢ x²=243
eval: 243÷3=81 → v≥1
eval: 81÷3=27 → v≥2
eval: 27÷3=9 → v≥3
eval: 9÷3=3 → v≥4
eval: 3÷3=1 → v≥5
eval: 3∤1 → v_3(243)=5
use: H⊢ v_3(x²)=2·v_3(x) → v_3(243)≡0 (mod 2)
eval: 5\bmod 2=1
contra: H⊢ 5≡0 (mod 2) ✗ 5≡1 (mod 2) ⇒ ⊥
qed: ¬H ✓
answer: 5
```

Seed 3 (p=2, N=5760): same program with 7 division lines, answer 7.

- **Depth (measured):** best fixed shortcut expression over (N,p) is the
  constant `3`, hitting 32% — pass. Extracting v requires the v-step
  division loop with a data-dependent stop; no depth-≤2 expression computes
  a valuation.
- **Collision-operand (measured):** answer v on the `contra:` line in
  400/400 draws — v IS the clashing quantity.
- Tokens: worst **453**/512 over 120 draws (v=9, 7-digit chains) — the
  tightest of the three; the implementation must run the 60-seed budget
  sweep and, if margin is wanted, cap v=9 instances at N ≤ 5·10⁵.
- 4 distinct answers {3,5,7,9}, modal 32%.
- Trace length 12–17 lines (`max_lines=22` opt-up); shape varies with v —
  **legal** Tier-2 variation forced by stated data (the gate docstring's
  own category), Tier-1 clean: 0 violations, 102/102 repeated questions
  consistent.

**Shape-determinism.** Fixed question ⇒ N, p known ⇒ v and every quotient
determined; division chain runs to the forced stop `p∤m`; parity lines and
contra components forced. ∎

(Mathematical footnote: `v_p(x²)=2v_p(x)` needs x≠0, which holds since
x²=N≥8 under H.)

### AUTOPSY — original Stage C (handshake Σdeg): RETIRED

V1 design: odd-sum degree sequence, `eval: Σdeg=…`, parity clash, answer
Σdeg. Tier-1 clean, and the answer even sits on the `contra:` line — but
fixed expression `sum(D)` predicts it on **400/400 draws (100%)**: the list
is printed in the question and multi-operand addition is a stage-2 skill.
Depth-half failure; the derivation is ignorable. Retired. (Its parity
*collision engine* survives inside B′, where the clashing quantity is deep.)

### Stage C′ — Erdős–Gallai deficit at pinned k (NEW)

> "Route: contradiction via the Erdős–Gallai bound at k=2. Show no simple
> graph has degree sequence {D}; report the deficit L−R at k=2."

Family: n=5 sequences violating EG at the pinned k=2 with even degree sum
(so the cheap handshake refutation does not apply and EG is the only
expressible collision), deficit g ∈ {1..5}, precomputed import-time pool:
tail entries in {0..4} with entries >k allowed (they decouple deficit parity
from sum parity — without them, even-sum forces even deficits and the answer
set halves), `L = R+g` split `d1 ≥ d2 ≥ max(tail)`. EG necessity is
elementary (edges within the top-k plus edges leaving it), so a violation at
any single pinned k soundly refutes graphicality regardless of sum parity.
Sequence printed unsorted (order is question data; the trace sorts
canonically).

Seed 0 (D=[2,3,5,6,2]):

```
given: deg=[2,3,5,6,2]
goal: ¬∃G: deg(G)=[2,3,5,6,2]
route: contradiction(erdos_gallai k=2)
assume: H⊢ ∃G: deg(G)=[2,3,5,6,2]
rw: sort↓ [2,3,5,6,2] → [6,5,3,2,2]
use: H⊢ EG(2) → d₁+d₂ ≤ 2·1+Σmin(dᵢ,2)
rw: H⊢ L−R≤0
eval: L=6+5=11
eval: R=2·1+min(3,2)+min(2,2)+min(2,2)=2+2+2+2=8
eval: L−R=11−8=3
contra: H⊢ 3≤0 ✗ 3>0 ⇒ ⊥
qed: ¬H ✓
answer: 3
```

Seed 1 (D=[3,1,5,6,1]): identical 13-op program, L=11, R=6, answer 5.

The revision that matters: the collision is phrased **on the deficit**
(`use` gives the bound, `rw: H⊢ L−R≤0` states its deficit form,
`contra: H⊢ g≤0 ✗ g>0 ⇒ ⊥`) rather than on `L≤R` — my own collision-operand
check caught the earlier phrasing putting only L and R on the contra line
(12/200 hits), leaving the answer a post-collision byproduct, old-B's
disease.

- **Depth (measured):** best fixed shortcut = `max(D)−2` at 37% — pass.
  Computing g requires sort + top-2 sum + min-map + fold + subtract.
- **Collision-operand (measured):** 400/400.
- Tokens: worst **333**/512. 5 distinct answers, modal 26%.
- Tier-1: 0 violations, 408 repeated questions consistent. Constant 13-op
  program → no Tier-2 buckets.
- Distinct from 61.2.4 (handshake verdict lane): different tool, different
  answer object, contradiction-form pedagogy.

**Shape-determinism.** Fixed question ⇒ multiset and order known ⇒ sorted
sequence, L, R, g all determined; descending sort is canonical; contra
components forced. ∎

---

## 5. Gate results (the coordinator's detector, run against these designs)

`scripts/audit_trace_shape.py` (65a75df) landed while this doc was being
written. My stages are not registered generators, so I imported the gate's
own `_verb_sequence` / `_skeleton` and replicated `audit_stage`'s exact
bucketing over full samplers — 2000 draws each (`verb_probe3.py`):

| stage | distinct Qs | Qs drawn 2+ times (Tier-1 recall) | Tier-1 HARD | Tier-2 buckets |
|---|---|---|---|---|
| A (qr) | 49 | 49 | **0** | 0 |
| B_old (descent) | 32 | 32 | **0** | 0 |
| B′ (valuation) | 102 | 102 | **0** | 1 (v-length; data-forced, legal) |
| C_old (handshake) | 1432 | 253 | **0** | 0 |
| C′ (erdős–gallai) | 1454 | 408 | **0** | 0 |

Recall is real, not vacuous — every stage had dozens-to-hundreds of
byte-identical question collisions to compare. Note the B_old/C_old rows:
**the shape gate cannot see the depth defect** — they pass it perfectly.
Shape-determinism and certificate-depth are orthogonal axes; a stage needs
both gates.

## 6. The certificate-depth criterion (coordinator deliverable 2)

**The defect class:** an answer computable from question data by a skill the
model already has makes every `H⊢` line ignorable at 100% `gen_em` — the
answer-leak end state via a different route.

**The impossibility bound first, honestly:** *no* certificate can causally
require the scope machinery itself. `assume:`/`contra:`/`qed:` manipulate
scope, not values; a numeric answer is produced by computation lines in any
possible design — including Stage A, whose table needs only stage-8 modular
arithmetic. "Requires traversing the contradiction" is therefore achievable
only in this exact sense: **the answer is the collision operand — the
quantity whose clash produces ⊥ — and that quantity is not shortcut-
computable.** The proof *form* is taught by the 1× trace loss under shape
determinism; the answer weight enforces the deepest computation the
collision organizes. That is the ceiling of the answer channel for proof
stages, and designs should be judged against it, not against the impossible
stronger reading.

**The criterion, two mechanical halves** (both implemented in
`verb_probe3.py` and run over all five designs):

- **D1 — fixed-expression shortcut scan.** Enumerate every expression of
  skill-op depth ≤ 2 over the question's data — constants 0–9, stated
  scalars, one aggregate per printed list (`sum`, `max`, `min`, `len`,
  `count>0`), and one composition level of {+, −, ×, ÷, mod} with those and
  small constants. Evaluate each expression across ≥400 draws. **Flag if
  any single expression predicts the answer on ≥50% of draws** (aligned
  with the guessability scan's modal threshold; constant expressions make
  modal-answer collapse a special case of this scan).
- **D2 — collision-operand membership.** The answer's literal appears in
  the `contra:` payload at every draw. String-level, zero-ambiguity check.

Measured calibration:

| stage | D1 best shortcut | D1 | D2 (answer on contra) | verdict |
|---|---|---|---|---|
| A | — (set-valued; scalar bank inapplicable; modal set 22%) | pass | 400/400 | **keep** |
| B_old | `y÷p` → 100% | **FAIL** | 14/400 **FAIL** | retired |
| B′ | `const 3` → 32% | pass | 400/400 | **keep** |
| C_old | `sum(D)` → 100% | **FAIL** | 400/400 | retired |
| C′ | `max(D)−2` → 37% | pass | 400/400 | **keep** |

The two rejected stages fail on *different* halves — B_old on causality,
C_old on depth — which is why both halves are required.

**Why this improves the coordinator's candidate** ("not computable from the
question by a single operation available at a much earlier curriculum
stage"):

1. **Skill-granular ops fix the Σdeg loophole.** A 5-term sum is 4 binary
   adds but one learnable skill; the aggregate bank counts it as depth 1,
   matching the coordinator's own C diagnosis.
2. **The quantifier must be ∃-one-expression-over-all-draws, not
   ∃-expression-per-draw.** Measured pitfall: my first scanner asked
   per-draw reachability and falsely flagged *everything* with small
   answers — including B′ at 72% and C′ at 100% — because small values are
   reachable by *coincidental* combos that differ per instance. A shortcut
   the model can learn is ONE function of the question applied across the
   stage distribution; the fixed-expression form measures exactly that and
   cleanly separates the shallow designs (100%) from the deep ones
   (32–37%).
3. **"Available at a much earlier stage" cannot carry the weight.** Every
   certificate in existence is built from early-curriculum primitives —
   A's table is stage-8 modular arithmetic. What is measurable is
   *composition depth relative to the question*, so the cutoff is depth ≤2
   over skill-ops, not primitive novelty.
4. It is mechanical today — a sibling of the answer-distribution scan, same
   drive-the-generator harness shape — and D2 is a one-line string check.

Residual weaknesses, named: the expression bank is finite (a shortcut
outside it goes unseen — e.g. second-max is deliberately excluded as a
skill; if it were admitted, C′'s `d₁+d₂` side would be 2-op reachable,
though the deficit g still would not be); the 50% threshold is inherited,
not derived; D2 is necessary-not-sufficient (old-C passes it). The scan is
a filter that provably catches the two real defects found so far, not a
soundness proof.

## 7. Consumers: oracles, RL, and required tests

- **Additive safety:** oracles iterate lines by `startswith` prefix and
  ignore unfamiliar ops (spot-checked `formal_nd.py`; its
  `_CONTRADICTION_RE` fires only on `check: contradiction_type=` lines).
  *Not exhaustively verified across all 37 parse sites — §9.*
- **Compat emission:** new stages should ALSO emit
  `check: contradiction_type=proof_of_negation; discharges=H` before `qed:`
  so `formal_contradiction_type` certifies unchanged (+~15 tokens; B′ worst
  case then ~468 — still under, but re-sweep).
- **New oracle obligations** (to catch a forged collision):
  1. `assume == negate(goal)` under the family's registered template;
  2. `contra`'s H-side == latest marked line; true-side == its pinned
     negation; the answer literal present (D2, §6);
  3. recompute the certificate: QR table (reuse
     `nt_quadratic_residue_contradiction`), v_p(N) by independent
     factorization, EG L and R from the question's sequence.
- **RL:** `final_answer_exactness` gets a non-hackable target (post-§6, not
  even a shallow-shortcut-hackable one); the `H⊢` span gives the credit
  masks a natural creditable unit. Answers stay plain ints/sets — no new
  glyphs for `normalize_answer`.

Required tests before implementation lands:

1. **Trace-shape gate — EXISTS NOW** (65a75df,
   `tests/generators/test_trace_shape_determinism.py`). Once registered,
   the three stages join its coverage automatically; pre-registration
   results in §5 (0 Tier-1 across 10,000 total draws).
2. **§6 depth scan as a permanent test:** D1 (≥400 draws, flag ≥50%) and D2
   (every draw) per contradiction stage — this is the gate that would have
   rejected my own B and C, so it is demonstrably not theater.
3. **Scope validator tests:** assume-without-contra, `H⊢` outside the span,
   double assume, contra without `⊥`/`✗`, nesting — each must fail the
   build.
4. **Semantic gates per stage:** `assume == negate_family(goal)` at every
   seed; contra sides reconstruct per §7.2; certificate recomputed
   independently.
5. **Anti-ceremony:** trace body non-constant across seeds.
6. **Answer distribution:** measured — A 7 answers/modal 22%, B′ 4/32%,
   C′ 5/26%; keep the ≥8-distinct target for A only (B′'s 4-value range is
   intrinsic to |v∈{3,5,7,9}|; the modal threshold is the binding one).
7. **Token ceiling:** 60-seed worst-case sweep per stage through the real
   path (B′ measured worst 453; tightest — cap the v=9 pool if the compat
   check line pushes past ~470).
8. **Renderer coverage** if the ops are ever emitted through the
   `verified_goal` renderer registries (silent-magic-jump reversion path);
   direct-`Trace` generators do not have this failure mode.

## 8. Failure modes named

1. **Negation-template drift** (two goal phrasings ⇒ two assume renderings)
   — caught by the now-existing Tier-1 gate + test 4.
2. **Shallow-certificate regression** (an instance-pool edit makes a fixed
   shortcut predictive again) — caught by test 2/D1, which is exactly how
   B_old/C_old were caught.
3. **Collision-operand drift** (a rephrased contra line drops the answer) —
   caught by test 2/D2, which is exactly how C′'s first phrasing was
   caught.
4. **Scope leak / hyp-name entropy** — caught by test 3 + the constant-`H`
   rule.

## 9. What I did NOT verify (no-theater ledger)

- **Not verified:** behavior of all ~37 oracle parse sites on traces with
  the new ops — `formal_nd.py` spot-check only.
- **Not verified:** WordSpinner interaction with the "Route: …" question
  templates; probe questions bypassed the spinner. Spun variants must keep
  route/target/report-clause disclosure intact.
- **Not verified:** any training-dynamics claim. Both the `H⊢`-marker
  argument (§3) and the shallow-certificate ignorability claim (§6) are
  mechanistic arguments from the training objective, not measured
  ablations. §6's is the stronger inference (it is the documented
  answer-leak signature), but neither has been A/B'd on the d512 seed.
- **Not verified:** D1's expression-bank completeness (§6 names known
  gaps); the 50% threshold is inherited from the guessability scan, not
  derived.
- **Not verified:** B′ token worst case WITH the compat `contradiction_type`
  line added (453 measured without it).
- The `descent_geo.py:562` hyp_name finding is code-read (confirmed
  independently by the coordinator); the divergence pair was not exhibited
  by running those lanes.
