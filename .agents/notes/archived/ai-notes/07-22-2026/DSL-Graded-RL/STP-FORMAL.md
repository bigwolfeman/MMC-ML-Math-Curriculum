# STP-Conformance for DSL-Graded RL: A Formal Working-Through

**Date:** 2026-07-22
**Status:** THEORY — formal analysis of the maintainer's proposal to add an STP-style boundary-cosine
conformance loss to the DSL-graded GRPO design (SPEC.md), gated by deterministic verification,
with the goal that "exploration compounds along valid paths and literally expands the manifold."
**Sources read directly:** SPEC.md, LIT-REVIEW.md, `trace_dsl.py` (full),
`rl/reference_policy.py` (KL machinery incl. `token_mask`), arXiv 2602.22617 (Semantic Tube
Prediction, full HTML) and arXiv 2604.18464 (Semantic Step Prediction, full HTML).
**Honesty note on the papers:** both fetched and extracted this session at formula level. The
single most load-bearing extraction — SSP §A.2, tube-deviation AUC ≈ 0.5 for step correctness —
was quoted by the paper itself as "captures organized thinking, not correct thinking." Everything
below is built to survive that fact rather than around it.

---

## 0. Executive summary — claim ledger

| # | Claim | Status | Where |
|---|-------|--------|-------|
| C1 | `L_STP = 0` on a trace ⟺ the boundary-state polyline is a monotone ray (collinear, forward-only); the loss constrains **directions only**, never positions or scales ("polymorphism") | **THEOREM** | §1.3, Lean T1 |
| C2 | The ungated STP loss is *verdict-blind*: the loss functional is literally invariant to the grader's output, so it carries no correctness signal by construction; empirically confirmed by SSP §A.2 (AUC ≈ 0.5) and Table 4 (GSM8K 73.0% = vanilla, no gain) | **THEOREM** (blindness) + empirical | §1.4, Lean T2 |
| C3 | "A pure simple conformance loss can partially **replace** reward" | **FALSE** — correctness enters *only* through the gate; ungated STP is a fluency/predictability regularizer, orthogonal to validity | §2.1, §7.4 |
| C4 | Soundness invariant ("aux loss never increases mass on refuted atoms") under (a) ungated or (b) outcome-gated STP | **FALSE** — counterexample constructions; outcome-gating leaks via right-answer-wrong-step rollouts (Qwen PRM Lessons) | §2.2–2.3 |
| C5 | Under **prefix-clean verified gating** (triples only inside the maximal verified prefix, matching SPEC first-error semantics), the gated loss is a function of the verified prefix alone ⇒ zero *direct* gradient credit flows through refuted or unverifiable content | **THEOREM** | §2.4, Lean T3 |
| C6 | No gating can guarantee the *full* soundness invariant in a shared-parameter model; the exact first-order condition is `⟨∇_θ L_gated, ∇_θ log π(refuted)⟩ ≥ 0` — not provable a priori, but cheaply *monitorable* | **THEOREM** (first-order characterization); condition itself is an empirical gate | §2.5, Lean T4 |
| C7 | Anti-conformance on refuted triples (drive cos → −1) | **CONJECTURE, likely harmful** — redundant with the PG refutation penalty (which acts in the right geometry), breaks the polymorphism property, no unique "away" direction | §2.6 |
| C8 | With pathwise-only gradients (no score-function term on L_STP), the policy has **no first-order incentive** to game step-token placement to satisfy the tube | **THEOREM** | §2.7, Lean T5 |
| C9 | Semantic smoothness axiom A1 (semantically near traces ⇒ geometrically near boundary states) | **PLAUSIBLE**, empirically checkable *before any training* (probe protocol §3.2) | §3.2 |
| C10 | Verdict-margin axiom A2 (refuted variants sit ≥ δ off the verified tube) | **CONJECTURE** — SSP §A.2 says δ ≈ 0 *at baseline*; gated training is the proposed mechanism that *creates* δ > 0 (bootstrap) | §3.3 |
| C11 | Differential compounding: a found-valid trace lifts valid semantic neighbors more than invalid ones **iff L·ρ < δ** (smoothness constant × semantic radius < verdict margin). Compounding radius ρ\* = δ/L | **THEOREM** given A1–A3 (i.e., a conditional theorem; the assumptions are the empirical content) | §3.4, Lean C11 |
| C12 | Verified-reachable-set growth ("manifold expansion") formalized as ball-growth on the semantic graph: R_{t+1} ⊇ N_ρ\*(R_t) ∩ 𝒱 w.h.p. under A1–A3 + coverage | **CONJECTURE** (clean statement, strong assumptions) | §3.5, Lean C12 |
| C13 | "The manifold" can only be an ε-effective object: softmax policies have full support, so support-based expansion claims are vacuous. All expansion statements are threshold-relative | **THEOREM** (trivial but load-bearing) | §1.2, Lean T6 |
| C14 | Tube constraint must be **suspended across** `case:` and `check:` boundaries (the semantic trajectory is genuinely non-collinear there); per-branch conformance ("branching tubes") is the right generalization | **PLAUSIBLE** (design consequence of C1's semantics) | §4 |
| C15 | KL-to-ref and verified-gated STP conflict *specifically on newly discovered valid paths* (KL taxes exactly what STP consolidates); resolution = trichotomy-partitioned guards (KL waived on verified atoms via existing `token_mask`) + ProRL reference resets as ratification | KL-pull-back: **THEOREM**; conflict-resolution design: **PLAUSIBLE** | §5 |
| C16 | "All atoms into one tube" is a global minimizer of L_STP alone ⇒ collapse pressure is real; opposed only by NTP/PG; at our scale (templated curriculum, d=512) risk is *higher* than in the papers | **THEOREM** (minimizer exists) + risk assessment | §7.1 |
| C17 | STP per se does not *expand* anything — it **consolidates**; expansion comes from sampling entropy + PG. Correct slogan: sampler explores, gate filters, PG sorts, STP amplifies | Direct correction to the framing | §3.6, §7.4 |

**Contradictions with the maintainer's stated intuition, up front (detail in §7.4):** (i) the "pure
simple loss" cannot replace any part of the reward — the papers' own measurements kill that
reading; (ii) "literally expands the manifold" is backwards as stated — STP densifies/consolidates
territory the sampler+PG discover, and "manifold" must be redefined as an effective-support object
before the sentence even typechecks; (iii) the 16×/10× efficiency evidence is from *SFT-with-aux-loss*,
not RL — the transplant into RL is our conjecture, and it is a good one, but it is ours.

---

## 1. The objects, precisely

### 1.1 Setup

Fix a vocabulary Σ (49,169 tokens incl. `<|S|>`, `<|/S|>`, `<|A|>`, `<|/A|>`, step tokens
`<|0|>`–`<|9|>` wrapping mod 10, ceiling 40 lines). A **problem** x is a token sequence; a
**completion** y ∈ Σ* is a rollout. The policy π_θ(y | x) is autoregressive softmax over Σ.

**Atoms and boundaries.** The token-level splitter (SPEC §4.1) decomposes the scratch region of
y into atoms a_1, …, a_K (DSL lines `op: payload`, op ∈ the 17-op registry of `trace_dsl.py`:
given/goal/route/sub/rw/eval/use/gate/fact/case/inv/wit/gap/eq_iff/qed/check/answer). Boundary
positions b_0 < b_1 < … < b_K are the step-token positions: b_0 = position of the step token
opening a_1 (state after reading the question), b_k = position of the step token opening a_{k+1}
for k < K, b_K = position of `<|/S|>` (or `<|A|>` fallback). Positions are located by token
*identity*, not step number (mod-10 wrap is irrelevant to extraction).

**Hidden map.** H_θ : Σ* → ℝ^d (d = 512) maps a prefix to the final-layer hidden state at its
last token. Causality is baked in: H_θ(p) depends only on p. (For MORPH/TitanMAC, H includes the
neural-memory state — H is the composite map; nothing below cares about internals.) The
**boundary trajectory** of (x, y) is

    z_k(x, y; θ) = H_θ(x ⧺ y_{≤ b_k}),   k = 0, …, K.

Both papers take final-layer states; we keep that (and §3.4 *requires* it — the LM head reads
the final layer, which is the only mechanism by which representation shaping moves probability).

**Grader.** The deterministic cascade (SPEC §4.2) is a function
v : (x, y, k) → {VERIFIED, UNVERIFIABLE, REFUTED} on atoms, with the trichotomy semantics of
SPEC §4.2. Define the **maximal verified prefix length**
m(x, y) = max { k : v(x, y, j) = VERIFIED for all j ≤ k } (0 if a_1 is not verified).
𝒱(x) ⊆ Σ* is the set of **valid traces**: every atom VERIFIED and the answer exact.

### 1.2 "The semantic manifold" — the honest definition (C13)

The phrase must be an object before "expansion" can be a statement. Two candidate definitions:

- **Support-based (vacuous).** M = supp of the pushforward of π_θ(·|x) under Z. But softmax
  policies assign strictly positive probability to *every* finite sequence (Lean T6). Support
  never changes; nothing can "expand." This definition is dead on arrival — worth stating because
  informal manifold talk silently assumes it.
- **Effective (the one we use).** Fix ε > 0. The **verified-reachable set** at threshold ε:

      R_ε(θ)(x) = { y ∈ 𝒱(x) : π_θ(y | x) ≥ ε },     R_ε(θ) = ⋃_x {x} × R_ε(θ)(x)

  and the **semantic manifold** is its image in hidden space:

      M_ε(θ) = { z_k(x, y; θ) : (x, y) ∈ R_ε(θ), 0 ≤ k ≤ K(y) } ⊆ ℝ^512.

  Note M_ε is doubly θ-dependent: through which traces are reachable AND through where H_θ puts
  them. "Manifold" remains a metaphor — M_ε is a finite point cloud per problem batch; the
  papers' tube theorems give it locally-1D structure along each trace, which is the only sense
  in which it is manifold-like.

**Manifold expansion during RL, as a formal statement:** the RL update operator
U : θ_t ↦ θ_{t+1} exhibits expansion at threshold ε over window [t, t+n] iff

    R_ε(θ_{t+n}) ⊋ R_ε(θ_t)      (acquisition WITH retention: ⊇ and ≠).

Retention is half the claim — pure PG typically *concentrates* (entropy collapse: R_ε deepens on
few members and sheds the rest). The maintainer's goal is anti-concentration growth. Everything in §3
is about when the STP term helps U achieve ⊋ rather than the default ⊊.

### 1.3 What the STP loss actually constrains (C1)

Paper losses, exactly as published:

- STP (2602.22617): `L_STP = 1 − cos(h_t − h_r, h_r − h_s)`, s < r < t random token indices,
  last layer, aux weight λ ∈ [0.005, 0.16] (concave in λ with a cliff above optimum), finetuning
  only, no stop-grad, no projection head (the learnable-projector variant *degraded*; so did
  mean-pooling and the curvature-sum variant).
- SSP (2604.18464): `L_STP^step = (1/(K−1)) Σ_{k=1}^{K−1} [1 − cos(z_k − z_{k−1}, z_{k+1} − z_k)]`
  at `<|step|>` delimiter hidden states, β = 1 with LoRA-16. Result: 168× multi-step latent
  prediction improvement vs 4× for random placement — *placement is the whole game* — with task
  accuracy unchanged.

Exact statement of the constraint. For u = z_k − z_{k−1}, w = z_{k+1} − z_k, the per-triple loss
1 − cos(u, w) satisfies:

1. **Zero iff monotone-collinear:** ℓ = 0 ⟺ w = c·u for some c > 0. Aggregated over a trace:
   L = 0 ⟺ the polyline z_0 → z_K is a ray traversed forward (Lean T1). It is a *turning*
   penalty — an angular second-difference — on the boundary polyline.
2. **Scale invariance (polymorphism):** cos(au, bw) = cos(u, w) for a, b > 0. The loss never
   constrains ‖z_{k+1} − z_k‖ or the position of any z_k. The paper's "polymorphism" observation
   (structure on directions, freedom on magnitudes) is exactly this invariance; it is also why
   collapse pressure is weaker than for L2-style JEPA losses — and why the loss can be satisfied
   without moving any probability at all (a rotation-in-place of the trajectory suffices).
3. **It is a data-dependent functional regularizer on H_θ** along *sampled* traces — not a prior
   over parameters, not a term the policy "receives" as reward. What it does to π_θ is entirely
   mediated by how straightening final-layer states changes the LM head's logits — the crux
   mechanism for §3, and the reason the constrained layer must be the one the head reads.

### 1.4 Verdict-blindness of the ungated loss (C2)

The functional (θ, x, y) ↦ L_STP(H_θ, boundaries(y)) does not mention v. Formally: for any two
graders v, v′, the ungated loss is identical (Lean T2 — trivially true, deliberately stated:
this is the precise sense in which "a pure simple loss function" cannot carry correctness).
SSP measured the empirical corollary: tube deviation does not discriminate correct from incorrect
steps (AUC ≈ 0.5), and accuracy did not move. **Any correctness content in our design enters
through the gate and only through the gate.** This upgrades gating from "option (c) among four"
to "the load-bearing component."

### Lean 4 — objects and T1/T2/T6

```lean
import Mathlib

open scoped RealInnerProductSpace

/-- Hidden space, d = 512 in the current seed. -/
abbrev Hidden (d : ℕ) := EuclideanSpace ℝ (Fin d)

/-- Per-triple STP loss on consecutive displacements u = z_k − z_{k−1}, w = z_{k+1} − z_k.
    Degenerate (zero-displacement) triples are assigned loss 1 here; the implementation
    skips them (§6.4) — the choice does not affect any statement below. -/
noncomputable def stpTriple {d : ℕ} (u w : Hidden d) : ℝ :=
  if u = 0 ∨ w = 0 then 1 else 1 - ⟪u, w⟫_ℝ / (‖u‖ * ‖w‖)

/-- Boundary polyline of length K+1 (states z 0 … z K). -/
noncomputable def stpLoss {d : ℕ} (K : ℕ) (z : ℕ → Hidden d) : ℝ :=
  (K - 1 : ℝ)⁻¹ * ∑ k ∈ Finset.Ico 1 K, stpTriple (z k - z (k-1)) (z (k+1) - z k)

/-- T1 (C1): the loss vanishes iff the polyline is a monotone ray.
    Direction-only: no position or norm appears in the right-hand side. -/
theorem stpLoss_eq_zero_iff_ray {d K : ℕ} (hK : 2 ≤ K) (z : ℕ → Hidden d)
    (hnd : ∀ k < K, z (k+1) ≠ z k) :  -- nondegenerate displacements
    stpLoss K z = 0 ↔
      ∃ dir : Hidden d, dir ≠ 0 ∧ ∀ k < K, ∃ c : ℝ, 0 < c ∧ z (k+1) - z k = c • dir := by
  sorry -- provable: cos = 1 ⟺ positive-scalar collinearity (Cauchy–Schwarz equality case),
        -- then chain the common direction along k. Not completed here.

/-- Scale invariance (polymorphism), the algebraic core of C1.2. -/
theorem stpTriple_scale_invariant {d : ℕ} (u w : Hidden d) {a b : ℝ}
    (ha : 0 < a) (hb : 0 < b) :
    stpTriple (a • u) (b • w) = stpTriple u w := by
  sorry -- provable from ‖a•u‖ = a‖u‖ and inner-product bilinearity.

section Blindness
/-- Abstract trace/grader layer. -/
variable (Token Problem : Type)
abbrev Trace (Token : Type) := List Token
inductive Verdict | verified | unverifiable | refuted
deriving DecidableEq

/-- A grader assigns a verdict to atom k of trace y on problem x. Deterministic by type. -/
abbrev Grader (Token Problem : Type) := Problem → Trace Token → ℕ → Verdict

/-- Ungated STP loss of a trace, given a (causal-by-construction) hidden map and a
    boundary extractor. Note: NO Grader argument. -/
noncomputable def ungatedLoss {d : ℕ} (H : List Token → Hidden d)
    (boundaries : Trace Token → List (List Token)) (y : Trace Token) : ℝ :=
  stpLoss ((boundaries y).length - 1) (fun k => H ((boundaries y).getD k []))

/-- T2 (C2), verdict-blindness: the ungated loss is invariant under change of grader.
    Trivial by construction — stated because the informal proposal repeatedly forgets it. -/
theorem ungatedLoss_grader_invariant {d : ℕ} (H : List Token → Hidden d)
    (boundaries : Trace Token → List (List Token)) (y : Trace Token)
    (g g' : Grader Token Problem) :
    ungatedLoss Token H boundaries y = ungatedLoss Token H boundaries y := rfl
end Blindness

/-- T6 (C13): a softmax autoregressive policy has full support on finite sequences,
    so support-based "manifold expansion" is vacuous; expansion must be ε-relative. -/
theorem softmax_full_support {Θ Token : Type} [Fintype Token]
    (logits : Θ → List Token → Token → ℝ) (θ : Θ) (y : List Token) :
    0 < (y.foldl (fun (acc : ℝ × List Token) tok =>
          (acc.1 * (Real.exp (logits θ acc.2 tok) /
            ∑ t : Token, Real.exp (logits θ acc.2 t)), acc.2 ++ [tok]))
          (1, [])).1 := by
  sorry -- provable: exp > 0, finite positive sums, product of positives.
```

---

## 2. Gating analysis

Throughout, the **soundness invariant** is: *one optimizer step on the auxiliary loss does not
increase the policy's probability mass on refuted atoms* — formally, for every (x, y, k) with
v(x, y, k) = REFUTED, the update θ⁺ = θ − η∇L_aux satisfies
log π_{θ⁺}(a_k | x, y_{<k}) ≤ log π_θ(a_k | x, y_{<k}) + O(η²).

### 2.1 (a) Ungated STP on all rollouts — invariant FALSE, and worse than neutral

By C2 the loss is verdict-blind, so it straightens refuted-containing trajectories exactly as
enthusiastically as valid ones. Counterexample construction (schematic but honest): suppose at
boundary k the verified continuation requires the polyline to turn (new sub-derivation direction)
while some refuted continuation lies along the incoming direction (e.g., "keep multiplying"
instead of "reduce mod p"). Ungated STP's gradient pushes z_{k+1} toward the incoming ray —
toward the region of representation space from which the LM head decodes the refuted
continuation (using §3's decodability in reverse). Whether *net* mass on refuted atoms rises
depends on the instance, which is precisely the point: **no guarantee is available, and the
pressure can point the wrong way.** In RL specifically, ungated STP consolidates whatever the
current (imperfect) policy samples — it amplifies the current error distribution. Status: FALSE
as an invariant; as a design, strictly dominated by (c).

### 2.2 (b) Outcome-gated (R_out = 1 rollouts only) — invariant FALSE

R_out = 1 ⇏ all atoms verified: right-answer-with-wrong-step is a documented, non-negligible
event (Qwen PRM Lessons 2501.07301 — MC label noise exists *because* of such rollouts; our own
cert audits found deterministic-WRONG traces with right answers). Outcome-gated STP consolidates
tubes *through* refuted middles of lucky rollouts, i.e., it teaches the geometry of "confidently
wrong but landing right," the worst possible training signal for a process-reward regime. The
failure probability is bounded by P(R_out = 1 ∧ ∃k refuted), which our own grader can measure
per stage — but it cannot be made zero by the gate itself. FALSE.

### 2.3 Naive per-atom verified gating — subtly unsound, and the fix is already in SPEC

Tempting: form the triple at k only if atoms touching it (a_k, a_{k+1}) are VERIFIED. Unsound:
z_k = H_θ(x ⧺ y_{≤ b_k}) depends on the **entire prefix**, including any refuted atom a_j, j < k.
Straightening a verified island downstream of a refuted atom consolidates the *continuation of a
refuted prefix* — the model gets better at flowing smoothly onward from wrong states. The direct
gradient flows backward through the transformer into the representation of the refuted content
itself (∂z_k/∂θ has terms through positions inside a_j).

### 2.4 (c) Prefix-clean verified gating — the sound form (C5, THEOREM)

Gate triples to the **maximal verified prefix**: triple index k is admitted iff k + 1 ≤ m(x, y)
(all atoms up to and including a_{k+1} VERIFIED — hence every token entering any of the three
hidden states lies in x ⧺ verified content). Then:

**Theorem (C5).** The gated loss factors through the verified prefix: if two rollouts agree on
x and on y_{≤ b_{m}} (their maximal verified prefixes agree as token sequences), their gated
losses are equal — regardless of what refuted or unverifiable garbage follows. Consequently the
sample gradient ∇_θ L_gated involves H_θ evaluated only at verified-prefix inputs: **no direct
gradient credit ever touches refuted or unverifiable content.** (Lean T3; provable essentially
by construction — the value of the theorem is that it forces the *prefix-clean* form and rules
out the natural-looking per-atom form of §2.3.)

This is the same first-error semantics SPEC §5 already adopted for R_proc — a satisfying
convergence: **the reward channel and the representation channel want the same gate.**
UNVERIFIABLE atoms terminate the STP-eligible prefix (they are neutral in reward but *excluded*
from consolidation — we do not conform what we cannot check; they still carry no penalty, so
exploration through them stays cheap, and discovery is ratified only when L3 coverage or
R_out-backed group advantage confirms it).

### 2.5 The irreducible residue: parameter-sharing spillover (C6)

Even prefix-clean gating cannot guarantee the full invariant. Updating θ to straighten verified
tubes changes H_θ *everywhere* (shared parameters); generalization is precisely the point, and
generalization has no verdict filter. **First-order characterization (Lean T4):** for update
θ⁺ = θ − η∇L_gated,

    Δ log π(refuted atom) = −η · ⟨∇_θ L_gated, ∇_θ log π_θ(refuted atom | prefix)⟩ + O(η²),

so the invariant holds to first order **iff** the gradient inner product is ≥ 0. This condition
(an NTK/feature-kernel alignment fact between verified-tube features and refuted-atom logits)
cannot be established a priori for any nontrivial architecture — that is a finding, not a
failure: the weakest sufficient condition IS the inner-product condition, it is per-batch
computable in principle, and its cheap proxy is directly monitorable: **log the mean logprob of
a fixed probe set of refuted atoms before/after optimizer steps** (§6.6). If the probe drifts
up, λ_STP comes down. This turns an unprovable invariant into a control loop.

### 2.6 (d) Asymmetric anti-conformance on refuted triples — recommend against (C7)

Driving cos → −1 (or maximizing the loss) on refuted triples:
1. **Redundant in the wrong geometry.** Suppression of refuted atoms is the PG penalty's job,
   and PG acts on log-probabilities — the actual quantity we care about — with a calibrated
   magnitude (advantage). Anti-conformance acts on representation directions with no calibration
   to probability at all.
2. **No unique "away."** 1 − cos has a unique minimum direction but a (d−2)-sphere of maximizers
   at cos = 0 and a unique antipode at cos = −1 that is semantically arbitrary. Pushing toward
   the antipode fabricates structure ("refuted = reverse direction") that means nothing.
3. **Breaks polymorphism.** The collapse-resistance argument (§7.1) relies on the loss only ever
   *positively* aligning directions. A repulsive term converts it into a contrastive loss with
   entirely different (and at d=512/8M, riskier) dynamics.
If any refuted-side term is ever wanted, the defensible form is a **hinge cap**: penalize
max(0, cos(u, w) − μ) on refuted triples — "do not be *confidently smooth* through a refuted
atom" — which only removes alignment, never manufactures anti-alignment. Ship v1 without it.

### 2.7 The policy cannot game the tube — at first order (C8)

L_STP enters as a pathwise loss on sampled rollouts: gradient = E_{y∼π_stopgrad}[∇_θ L(H_θ, y)].
The score-function term E[L · ∇_θ log π_θ(y)] — the only channel through which the *discrete
choices* (which atoms to emit, where to place step tokens, how many empty lines) could be
optimized to reduce L — is absent by construction (Lean T5: the log-derivative decomposition,
with the estimator defined as the first term only). Hence no first-order incentive to emit
degenerate step structure to satisfy the tube. Second-order effects (distribution shift over
many updates) remain; the grader-side guards (empty atoms score 0 → not VERIFIED → excluded
from triples) close the loop at the data level. This distinguishes STP-as-loss sharply from
STP-as-reward — **never move tube conformance into the reward channel**, or C8 dies and the
policy will farm geometry (cf. PURE's step-farming, transplanted to representation space).

### Lean 4 — T3/T4/T5

```lean
section Gating
variable {Token Problem : Type} {d : ℕ}

/-- Maximal verified prefix length m(x,y): atoms 1..m all verified. -/
def verifiedPrefixLen (g : Grader Token Problem) (x : Problem) (y : Trace Token)
    (atoms : Trace Token → ℕ) : ℕ :=
  Nat.findGreatest (fun m => ∀ j, 1 ≤ j → j ≤ m → g x y j = Verdict.verified) (atoms y)

/-- Token-level cut of a trace at the end of atom m (splitter-defined). -/
variable (cutAt : Trace Token → ℕ → Trace Token)

/-- Prefix-clean gated STP loss: boundaries taken only inside the verified prefix.
    `H` is causal by type: it consumes exactly the prefix it may depend on. -/
noncomputable def gatedLoss (H : List Token → Hidden d)
    (boundariesWithin : Trace Token → List (List Token))
    (g : Grader Token Problem) (atoms : Trace Token → ℕ)
    (x : Problem) (y : Trace Token) : ℝ :=
  let m := verifiedPrefixLen g x y atoms
  ungatedLoss Token H boundariesWithin (cutAt y m)

/-- T3 (C5): the gated loss factors through the verified prefix — rollouts agreeing on
    their maximal verified prefix have equal gated loss; hence the sample gradient
    involves H only at verified-prefix inputs (no direct credit to refuted content). -/
theorem gatedLoss_factors_through_verified_prefix
    (H : List Token → Hidden d) (bw : Trace Token → List (List Token))
    (g : Grader Token Problem) (atoms : Trace Token → ℕ) (x : Problem)
    (y y' : Trace Token)
    (h : cutAt y (verifiedPrefixLen g x y atoms)
       = cutAt y' (verifiedPrefixLen g x y' atoms)) :
    gatedLoss cutAt H bw g atoms x y = gatedLoss cutAt H bw g atoms x y' := by
  sorry -- provable by unfolding: both sides are `ungatedLoss` of the same token list.
        -- The content is the DEFINITION (prefix-clean, not per-atom); the proof is `simp [h]`.

/-- T4 (C6): first-order effect of one gated-STP step on a refuted atom's logprob.
    Soundness to first order ⟺ the gradient inner product is nonnegative. -/
theorem first_order_soundness {Θ : Type} [NormedAddCommGroup Θ] [InnerProductSpace ℝ Θ]
    [CompleteSpace Θ]
    (Lgated logpRefuted : Θ → ℝ) (θ : Θ)
    (hL : DifferentiableAt ℝ Lgated θ) (hp : DifferentiableAt ℝ logpRefuted θ) :
    HasDerivAt (fun η : ℝ => logpRefuted (θ - η • gradient Lgated θ))
      (-(⟪gradient Lgated θ, gradient logpRefuted θ⟫_ℝ)) 0 := by
  sorry -- provable: chain rule; derivative of logpRefuted along direction −∇Lgated.

/-- T5 (C8): log-derivative decomposition over a finite rollout set. The pathwise
    estimator (first summand) omits the score-function term (second summand) — the only
    term through which discrete emission choices could be optimized against L. -/
theorem pathwise_omits_score_term {Θ : Type} [NormedAddCommGroup Θ]
    [InnerProductSpace ℝ Θ] [CompleteSpace Θ]
    (S : Finset (Trace Token)) (π : Θ → Trace Token → ℝ) (L : Θ → Trace Token → ℝ)
    (θ : Θ)
    (hπ : ∀ y ∈ S, DifferentiableAt ℝ (fun θ' => π θ' y) θ)
    (hL : ∀ y ∈ S, DifferentiableAt ℝ (fun θ' => L θ' y) θ) :
    gradient (fun θ' => ∑ y ∈ S, π θ' y * L θ' y) θ
      = (∑ y ∈ S, π θ y • gradient (fun θ' => L θ' y) θ)
      + (∑ y ∈ S, L θ y • gradient (fun θ' => π θ' y) θ) := by
  sorry -- provable: product rule + linearity of gradient over finite sums.
end Gating
```

---

## 3. The compounding claim

The maintainer's core sentence: a found-valid trajectory should raise the generation probability of
*nearby valid* trajectories more than nearby invalid ones, so exploration compounds. Here is
exactly what has to be true for that, and what is measurable.

### 3.1 The mechanism chain

(i) Prefix-clean gated STP straightens the boundary polyline of found-valid traces →
(ii) straightened final-layer boundary states are multi-step predictable
(SSP Eq. 4–5: ẑ_{k+m} = z_k + m(z_k − z_{k−1}), MSE_1 = 0.006; decodable at 93.4% for m = 1) →
(iii) the LM head reads exactly these states, so states on/near a consolidated tube decode to
tube-consistent next atoms →
(iv) a *different* trace y′ whose prefix maps near y's tube inherits the consolidation: its
boundary states fall in the straightened region, its atoms decode with raised probability.

Steps (i)–(iii) are paper-supported. Step (iv) is where all three assumptions live.

### 3.2 Assumption A1 — semantic smoothness (the crux; C9)

**A1 (Semantic Lipschitz).** There is a semantic metric d_sem on traces (DSL edit distance:
same op skeleton, operand values perturbed → small; different route/skeleton → large) and
L ≥ 0 with

    ‖z_k(x, y; θ) − z_k(x′, y′; θ)‖ ≤ L · d_sem((x, y_{≤k}), (x′, y′_{≤k}))

for prefixes in the SFT-competent region. This is a *smoothness axiom about the learned H_θ*,
not about the DSL — it can fail (hidden maps can shatter semantically-near inputs), and it is
**empirically checkable with zero training**: sample generator pairs differing only in operands
(same substage, same skeleton — the generators give us matched pairs for free, nobody else in
the literature has this), compute boundary states on the current d512 SFT checkpoint, regress
hidden distance on semantic distance; report the fitted L per stage band and the residual tail.
The heavy right tail, if any, marks stages where compounding cannot work yet.

### 3.3 Assumption A2 — verdict margin (the honest gap; C10)

**A2 (Margin).** Refuted variants of an atom map at distance ≥ δ from the verified tube (or:
tube-deviation separates verdicts with AUC meaningfully > 0.5).

SSP §A.2 measured precisely this at baseline and got AUC ≈ 0.5: **δ ≈ 0 out of the box.**
"Organized thinking, not correct thinking." So A2 must not be assumed — it must be *created*,
and the proposal's implicit bet is that it can be: prefix-clean gating consolidates only
verified geometry while the PG refutation penalty pushes refuted-atom probability down, and
representations follow log-probabilities (the head is linear: separating decoded behavior
separates the states that decode it). This bootstrap — **gated training manufactures the margin
that gated training then exploits** — is the single deepest conjecture in the design, and it is
falsifiable on a dime: track AUC(tube-deviation → verdict) across RL; prediction: rises from
~0.5 under gated STP+trichotomy-PG, stays ~0.5 under ungated STP.

**A3 (Decodability).** Near-tube states decode tube-consistent atoms: ∃ γ-margin linking hidden
perturbation to logit change (Lipschitz of W_U plus a logit margin on verified continuations).
Supported by SSP's 93.4% m=1 decoding; checkable on our checkpoints the same way.

### 3.4 The differential-compounding condition (C11): **L·ρ < δ**

**Conditional theorem (proved-shape given A1–A3; the assumptions carry all empirical risk).**
Let y ∈ 𝒱(x) be found and consolidated (post-update, its boundary polyline is within tube
radius r_tube and its atoms' decode margins improved by γ > 0). Let y′ be a neighbor with
d_sem ≤ ρ, sharing the op skeleton.

- If y′ ∈ 𝒱(x′) (valid neighbor): by A1 its boundary states lie within Lρ of y's tube; if
  Lρ ≤ r_tube, its states sit in the consolidated region, and by A3 each of its atoms gains
  decode probability ≥ some γ′(γ, Lρ) > 0. Hence log π(y′) rises by ≥ K·log-margin — the lift.
- If y″ is an *invalid* neighbor at the same d_sem: its prefix up to the refuting atom gains the
  same lift (geometry is verdict-blind — C2 again!), **but** at its refuted atom: under A2 the
  state/continuation is ≥ δ off-tube; if **Lρ < δ** the consolidation region (radius ~Lρ) does
  not reach it, so the refuted step gets no lift there — and the PG penalty actively lowers it.

So: **differential compounding holds on radius ρ iff L·ρ < δ**, i.e., the compounding radius is
ρ\* = δ/L. Both constants are measurable (§3.2, §3.3). At baseline δ ≈ 0 ⇒ ρ\* ≈ 0 ⇒ *no
differential compounding on day one* — early RL must rely on the PG trichotomy alone while the
margin builds. This predicts a **phase structure**: a margin-building phase (STP mostly neutral
w.r.t. discrimination, consolidating verified fluency) followed by a compounding phase (δ > Lρ
for useful ρ). If the phase transition never arrives, the idea failed honestly and measurably.

### 3.5 Compounding dynamics: ball growth of the verified-reachable set (C12)

**Conjecture (formal statement).** Let U be the RL update (PG + λ_KL·KL_masked + λ_STP·gated-STP,
K rollouts/question at temperature τ). Under A1–A3 with Lρ\* < δ maintained, plus coverage
(each iteration samples every y ∈ R_ε with the ε guaranteed by the previous iteration, w.h.p.),
there exist ρ > 0, n ≥ 1 with, w.p. ≥ 1 − ϵ per window:

    R_ε(θ_{t+n}) ⊇ N_ρ(R_ε(θ_t)) ∩ 𝒱     and     R_ε(θ_{t+n}) ⊇ R_ε(θ_t)   (retention),

N_ρ = ρ-neighborhood in d_sem. Iterated: the verified-reachable set grows to fill the
**semantic connected component** of the SFT-reachable seed set within 𝒱, in time governed by
semantic diameter / ρ. That — and nothing weaker or vaguer — is the formal content of
"exploration compounds along valid paths and literally expands the manifold." Everything rides
on the connectivity of 𝒱 under d_sem (our curriculum's operand-interpolation structure makes
per-stage components plausibly well-connected; *cross-skeleton* jumps are outside ρ\* and remain
the sampler's job).

### 3.6 What STP is NOT doing here (C17)

Novelty is generated by sampling entropy; direction is imposed by the gate + PG; STP is the
**amplifier** that converts one discovered point into a consolidated ρ\*-ball. The correct
slogan for the whiteboard: *sampler explores, gate filters, PG sorts, STP amplifies.* Note also
the sober near-equivalence: "train extra hard on your verified rollouts" is RFT/STaR, and PG
with positive advantage already does it; STP's differential contribution is that it spends its
capacity on *geometry* (which generalizes across operand values by A1) rather than on *content*
(which is trace-specific). The 16× (STP paper) / 10× (the maintainer's punctuation replication) data
efficiency in SFT is evidence that the geometric channel extracts strictly more per sample than
NTP alone. Whether that survives transplant into RL is exactly ablation E1/E4 (§6.7).

### Lean 4 — C11/C12 skeletons

```lean
section Compounding
variable {Token Problem : Type} {d : ℕ}

/-- Semantic metric on (problem, trace-prefix) pairs — DSL edit distance in practice. -/
structure SemMetric (α : Type) where
  dist : α → α → ℝ
  nonneg : ∀ a b, 0 ≤ dist a b
  symm : ∀ a b, dist a b = dist b a

/-- A1: the hidden map is L-Lipschitz from semantics to geometry (on a domain D). -/
def SemanticSmooth (M : SemMetric (Problem × Trace Token))
    (z : Problem × Trace Token → Hidden d) (L : ℝ)
    (D : Set (Problem × Trace Token)) : Prop :=
  ∀ p ∈ D, ∀ q ∈ D, ‖z p - z q‖ ≤ L * M.dist p q

/-- A2: verdict margin — refuted atoms' boundary states lie ≥ δ from the verified tube T. -/
def VerdictMargin (z : Problem × Trace Token → Hidden d)
    (refuted : Set (Problem × Trace Token)) (T : Set (Hidden d)) (δ : ℝ) : Prop :=
  ∀ p ∈ refuted, ∀ h ∈ T, δ ≤ ‖z p - h‖

/-- Policy over rollouts (abstract), valid set, ε-effective verified-reachable set. -/
abbrev Policy (Token Problem : Type) := Problem → Trace Token → ℝ
def reachable (π : Policy Token Problem) (Valid : Problem → Set (Trace Token)) (ε : ℝ) :
    Set (Problem × Trace Token) :=
  { p | p.2 ∈ Valid p.1 ∧ ε ≤ π p.1 p.2 }

/-- C11 (conditional theorem, differential compounding): if Lρ < δ then one update after a
    discovery lifts valid ρ-neighbors and does not lift refuted ρ-neighbors' refuted step.
    Stated as the required inequality on the update operator; assumptions A1–A3 are the
    hypotheses. The PROOF is not attempted — the statement is the deliverable; discharging
    it requires an analytic model of the LM head (A3) that we only have empirically. -/
theorem differential_compounding
    (M : SemMetric (Problem × Trace Token)) (L δ ρ : ℝ)
    (hLρ : L * ρ < δ)
    (U : Policy Token Problem → Policy Token Problem)  -- one RL update, gated STP inside
    (π : Policy Token Problem) (Valid : Problem → Set (Trace Token))
    (found : Problem × Trace Token) (hfound : found.2 ∈ Valid found.1)
    -- A1, A2, A3 enter here as hypotheses on z, U in the full statement (elided) :
    (liftValid : Prop) (noLiftRefuted : Prop) :
    liftValid ∧ noLiftRefuted := by
  sorry -- CONDITIONAL: this is the shape; the honest finding is that A3 (decodability of
        -- near-tube states with quantitative logit margin) resists clean formalization —
        -- it is a property of the trained W_U, empirical by nature (SSP: 93.4% at m=1).

/-- C12 (conjecture, ball growth): the verified-reachable set absorbs its ρ-neighborhood
    intersected with the valid set, with retention, per n-step window. -/
def BallGrowth (M : SemMetric (Problem × Trace Token))
    (U : Policy Token Problem → Policy Token Problem)
    (Valid : Problem → Set (Trace Token)) (ε ρ : ℝ) (n : ℕ) : Prop :=
  ∀ π, reachable (U^[n] π) Valid ε ⊇
        (reachable π Valid ε ∪
         { q | q.2 ∈ Valid q.1 ∧ ∃ p ∈ reachable π Valid ε, M.dist p q ≤ ρ })

theorem compounding_conjecture : True := by trivial
  -- placeholder anchor: the CONJECTURE is `BallGrowth M U Valid ε (δ/L) n` under A1–A3 +
  -- coverage; no proof is claimed anywhere in this document. Deliberately NOT stated as a
  -- sorry'd theorem, to keep the ledger honest: C12 is a target of the experiment program,
  -- not of a proof program.
end Compounding
```

**Formalization findings from this section:** (1) A3/decodability is the claim that resists
formalization — it is a quantitative property of the trained unembedding, not derivable from
the loss; every "compounding theorem" in this space will smuggle it in, ours does so
explicitly as a hypothesis. (2) The margin δ is *dynamic* (created by training), so C11 is
really a statement about a coupled system (θ_t, δ_t); the static version above is the honest
tractable fragment.

---

## 4. Where linearity is wrong: `case:`, `gate:`, `check:`

C1 says minimizing L_STP drives the boundary polyline toward a monotone ray. That is the
correct inductive bias exactly where the *semantic* trajectory is a monotone progression —
sub/rw/eval/use/fact chains that thread one derivation forward. It is the wrong bias at
control-flow atoms:

- **`case:` is a genuine branch point.** The serialized trace linearizes a tree: case-1 body,
  then case-2 body. The triple spanning (last atom of case 1, `case:` 2, first atom of case 2)
  asks the representation to continue straight through what is semantically a *pop back to the
  branch point and depart in a different direction*. Forcing cos → 1 there actively trains the
  model to forget the return-to-branch-state structure — plausibly damaging exactly the
  case-exhaustiveness competence the proof band needs.
- **`check:` closes a loop.** Semantically the state *returns* toward an earlier state (re-eval
  of the original relation with the found value). The natural displacement is back-pointing;
  demanding forward-collinearity fights the semantics head-on.
- **`gate:` is linear.** It verifies a hypothesis precondition inline (relational payload,
  needs `_needs_relation`) — a forward step in the same derivation, not a control transfer.
  Keep it inside runs. Same for `inv`, `wit`, `gap`, `eq_iff`, `fact`, `sub`, `rw`, `eval`,
  `use`. The preamble `given/goal/route` forms its own short run.
- **`qed:`/`answer:`** terminate; no triple should span into them from a case body they
  conclude jointly.

**Branching tubes, formalized.** Define run breakers B = {case, check, qed, answer}. The trace
partitions into maximal **runs**: contiguous atom index intervals containing no breaker
(each `case:` atom *starts* a new run consisting of its body). The tube loss admits triple k
only if atoms k−1, k, k+1 lie in one run (on top of the §2.4 prefix-clean gate):

    T(y) = { k : k+1 ≤ m(x,y)  ∧  run(a_{k−1}) = run(a_k) = run(a_{k+1}) },
    L = (1/|T|) Σ_{k∈T} [1 − cos(z_{k+1} − z_k, z_k − z_{k−1})].

Per-branch conformance = each case body gets its own tube. This is the whole modification for
v1: **suspension, not substitution** — no loss at breaker boundaries. Two principled extensions,
both explicitly future work, not v1: (i) sibling-branch separation (encourage initial
displacements of sibling case bodies to be non-collinear — matches the papers' "prevents
trajectory collisions" story, but it is a contrastive term with §2.6's risks); (ii) a
cycle-consistency loss at `check:` (‖z_check − z_anchor‖ pulls the closure state toward the
state being re-validated — a JEPA-predictive loss, not a straightness loss; the right tool for
loop atoms if any tool is used there at all).

Practical consequence for our short traces: many compute-band traces have K ≈ 5–8 atoms and one
check; after run-splitting, triples per trace can drop to 2–4. The loss must aggregate across
the batch (mean over all admitted triples in the batch, not per-trace mean of means) to keep
gradient noise acceptable — and stages with < 3 consecutive same-run verified atoms simply
contribute nothing, which is correct behavior, not a bug to engineer around.

```lean
section Runs
/-- Ops that break tube runs. -/
def isBreaker : String → Bool
  | "case" => true | "check" => true | "qed" => true | "answer" => true
  | _ => false

/-- Admitted triple set: prefix-clean-verified AND same-run. (run : atom index → run id) -/
def admitted (m : ℕ) (run : ℕ → ℕ) : Set ℕ :=
  { k | 1 ≤ k ∧ k + 1 ≤ m ∧ run (k-1) = run k ∧ run k = run (k+1) }

/-- C14 (design proposition, stated not proved): on traces whose semantic state graph is a
    tree with a branch at `case:` k₀, any H making the full-trace loss zero maps sibling
    branch directions collinear — i.e., zero full-trace loss forces representational merge
    of semantically distinct branches. Suspension avoids demanding that merge. -/
theorem full_trace_zero_forces_branch_merge : True := by trivial
  -- anchor: the precise statement instantiates T1's ray characterization across the
  -- junction triple; it is provable from T1 but adds no content beyond it — the design
  -- decision (suspend at breakers) follows from T1 + the semantics of `case:`.
end Runs
```

---

## 5. Interaction with the KL term

Two drift controls in two geometries: KL-to-SFT-reference constrains π_θ in **distribution
space** (token-level, anchored to the *frozen past*); gated STP constrains H_θ in
**representation space** (boundary-level, shaped by the *sampled present*). They are neither
redundant nor independent:

- **Redundant? No.** KL bounds every token's distributional drift including prose, format, and
  unverifiable content — regions STP never touches (and must not touch, per §2). STP shapes
  geometry KL cannot see: KL is invariant to any representational reorganization that preserves
  output distributions, while STP's whole action is representational. Orthogonal instruments.
- **Conflicting? Yes, precisely on new discoveries (C15).** Let y\* be newly found valid with
  π_ref(y\*) tiny. The PG term pushes π(y\*) up (positive advantage). The KL term's gradient on
  the tokens of y\* points back toward π_ref — i.e., **down** on exactly the trace we most want
  to keep (THEOREM-grade: sign of ∂KL/∂logits at tokens where π > π_ref after the PG push; this
  is just the KL gradient's definition). Gated STP meanwhile consolidates y\*'s tube. Net: a
  standing contradiction gradient on newly annexed territory — KL taxes what STP consolidates,
  wasting both budgets and (at small λ_KL victory margins) risking discovery-then-decay cycles.

**Principled resolution — one guard per token class (uses existing machinery).**
The trichotomy already partitions tokens; assign each class exactly one drift guard:

| Token class | PG | KL-to-ref | gated STP |
|---|---|---|---|
| VERIFIED atoms (≤ m) | bonus | **waived (or ×0.1)** via `compute_selected_token_kl(token_mask=…)` | active |
| UNVERIFIABLE atoms | neutral (floor) | **full** — the reference is the only guard where the checker is blind | excluded |
| REFUTED atoms + post-first-error | penalty | full | excluded |
| non-atom tokens (format, question echo, `<|A|>` region) | per SPEC | full | excluded |

Rationale, stated as the invariant it preserves: **KL's mandate (SPEC §4.4/6.4) is the density
guard against drift into gibberish; a VERIFIED atom is deterministically certified in-grammar
(L1) and sound (L3) — verification is a strictly stronger guarantee than distributional
typicality, so the guard is discharged, not weakened, where verification holds.** Where
verification is silent (UNVERIFIABLE), the reference stays fully in charge — which also keeps
the exploration channel honest: novelty is cheap (no penalty) but not consolidated (no STP) and
not unmoored (full KL). No token is guarded twice against the same failure, and no token is
unguarded.

**Reference resets synchronize the two clocks.** ProRL-style resets (SPEC §6.4) are, in this
frame, the *ratification step*: within an epoch, STP consolidates new verified territory while
masked-KL merely stops taxing it; at reset, π_ref := π_θ and the annexed territory becomes the
new anchor — the "frozen manifold" officially expands. Between resets the expansion is
provisional (recoverable if the soundness monitor of §2.5 objects). Schedule STP and resets
together: enable/raise λ_STP only after the first reset confirms stable RL (§6.5), and log the
per-epoch annexation (mass of verified traces with π_θ ≫ π_ref) as the expansion metric that
resets then zero out.

---

## 6. Concrete proposal

### 6.1 Objective

    L(θ) = L_PG(θ) + λ_KL · KL_masked(π_θ ‖ π_ref) + λ_STP · L_STP^gated(θ)

- **L_PG:** unchanged from SPEC — clipped PG over CreditEvents (outcome + per-line trichotomy +
  structural), Dr.GRPO/DAPO modifications as specced.
- **KL_masked:** existing `compute_selected_token_kl` (k3) with `token_mask` = §5 table
  (verified-atom tokens down-weighted ×0.1 rather than ×0 in v1 — a hard waiver is the ablation,
  not the default).
- **L_STP^gated:** batch-mean over all admitted triples (§4): prefix-clean verified (§2.4) ∧
  same-run (§4) — computed on the *training forward pass* of the PG step (hidden states are
  already materialized; marginal cost ≈ gathering ≤ 40 vectors × d=512 per rollout + a few
  dot products — effectively free, which is the "unusually cheap" property carried over from
  the reward design).
- **Gold-anchor option (recommended on):** mix in triples from gold generator traces (replayed
  through the current policy in teacher-forced mode, same batch). Gold traces are all-VERIFIED
  by calibration (SPEC §9 testing bar), so they are always admissible; they anchor the tube
  against on-policy drift and guarantee triple supply on stages where rollout verification is
  sparse early on. Ratio: ~1 gold per K=8 rollouts, config-controlled.

### 6.2 Where hidden states are read

- **Layer:** final layer (paper-consistent for both papers; *required* by the §3 mechanism —
  the LM head reads it). Ablate one alternative only (final−2) to check head-adjacent
  interference at d=512; expectation: final wins or ties.
- **Position:** the boundary step-token position b_k (single token, not mean-pooled atom — the
  STP paper's mean-pooling variant *underperformed*, and the boundary token is the position
  whose next-token distribution opens the following atom, i.e., exactly where §3's decode
  mechanism operates). z_0 at the step token opening atom 1; z_K at `<|/S|>` (fallback `<|A|>`).
- **Stop-grad:** none (paper-faithful). Optional future variant: stop-grad the past state
  (z_{k−1}) to make the term forward-predictive; not v1.

### 6.3 Triple construction (complete rule)

For each rollout: split (SPEC §4.1 splitter) → grade (cascade) → m = verified-prefix length →
run ids with breakers {case, check, qed, answer} → T(y) = {k : 1 ≤ k, k+1 ≤ m, same-run
(k−1,k,k+1)} → drop triples with either displacement norm < τ_disp (τ_disp = 1e−3·√d in fp32;
degenerate/repeated boundaries) → contribute [1 − cos(z_{k+1}−z_k, z_k−z_{k−1})] to the batch
mean. Empty T(y) (short traces, early garbage rollouts) contributes nothing — log the
coverage rate; if batch triple count < N_min (say 16), skip the STP term that step rather than
amplify noise.

### 6.4 bf16 numerics — yes, fp32 accumulation is needed

Forward stays bf16. The loss computation must upcast, for three separate reasons:
1. **Cancellation in displacements:** z_{k+1} − z_k subtracts two vectors of similar magnitude
   (RMSNorm'd states, ‖z‖ ≈ O(√d)); bf16's 8-bit mantissa leaves ~2–3 significant digits in the
   difference when consecutive boundary states are close — precisely the near-collapse regime
   where we need the *sign* of the signal most.
2. **Dot/norm accumulation over d=512:** bf16 accumulation error grows ~√d·2^−8 relative; fp32
   accumulation is the standard fix and free at this size.
3. **Gradient explosion at small norms:** ∂cos/∂u contains 1/‖u‖ factors; with the τ_disp
   floor plus fp32, the term is safe; without the floor, one repeated boundary state can emit a
   ~10³× gradient spike into bf16 grads.
Implementation: gather the ≤ 40×512 boundary states, `.float()`, compute displacements, cosines,
loss in fp32; the backward through the cast is exact. Also add ε = 1e−8 in the denominator.
Cost: negligible (≤ 82 KB fp32 per rollout).

### 6.5 Weight schedule

- λ_STP = 0 until RL is stable and the first reference reset has occurred (§5) — STP should
  consolidate a functioning discovery loop, not fight cold-start noise.
- Then λ_STP ∈ {0.005, 0.02, 0.08} sweep (paper's optimum band 0.01–0.08 for random-placement
  SFT at 1B+; boundary placement tolerated β = 1 in SSP but under LoRA-16 — full-finetune at
  8M–130M has far less slack, so expect our optimum at or below the low end; the paper's
  documented **cliff above optimum** plus §2.5's soundness monitor are the two reasons never to
  set-and-forget this knob). λ_KL and reset cadence per SPEC §6.4; on reset, briefly ramp λ_STP
  down-then-up (half-life ~100 steps) so consolidation re-locks onto the re-anchored policy.

### 6.6 Logging (all wandb, per SPEC §8 conventions)

1. Mean cos on **verified / unverifiable / refuted** triples *separately* (compute all three;
   train on verified only) — the spread IS the verdict-margin diagnostic, and
   **AUC(tube-deviation → verdict)** is the headline number (§3.3 prediction: 0.5 → up).
2. Latent-prediction MSE_m (SSP Eq. 4–5) for m ∈ {1, 2, 4} on gold traces and on rollouts.
3. **Soundness monitor:** mean logprob of a frozen probe set of refuted atoms (from the tamper
   harness), evaluated every N steps — §2.5's control loop. Alarm on upward drift.
4. Triple coverage: admitted triples/rollout, fraction of rollouts with T = ∅, skip-rate.
5. Collapse canaries: displacement-norm histogram (norms → 0 is the collapse mode the
   direction-only loss cannot see); participation ratio / effective rank of the displacement
   direction set per stage; inter-strategy tube angle on stages with ≥ 2 known solution routes.
6. Expansion metrics: per-epoch annexation mass (§5), pass@1 and pass@{8,64} (diversity gate —
   the first metric that falls under tube collision, §7.2), R_ε proxy = count of distinct
   verified traces per problem across K samples.
7. λ_STP effective gradient-norm share (what fraction of the update the aux term claims).

### 6.7 Ablation predictions (falsifiable, with directions)

| ID | Arms | Prediction |
|----|------|-----------|
| E1 | gated-STP vs no-STP (both with SPEC reward) | gated arm: faster growth of verified-trace diversity per problem and pass@1 on *near-transfer* probes (same skeleton, unseen operands); AUC(§6.6.1) rises above 0.5 only in this arm. If pass@1 equal AND AUC flat, STP is dead weight here — kill it. |
| E2 | gated vs **ungated** STP | ungated: latent MSE improves comparably, AUC stays ≈ 0.5 (SSP §A.2 transplants), task metrics flat-to-worse, soundness monitor (§6.6.3) drifts up in some stages. The pair (MSE↑, AUC flat) is the signature that geometry without the gate is correctness-free. |
| E3 | run-segmented vs full-trace triples | on case-rich proof-band stages: segmented > full on case-exhaustiveness metrics and gen_em; on linear compute stages: no difference (the run rule fires rarely). An interaction effect, cheap to read off. |
| E4 | KL-mask ×0.1 on verified atoms vs full KL (both + STP) | masked arm: faster consolidation of newly discovered paths (π(y\*) growth rate after first discovery) and less discovery-then-decay; full-KL arm shows the §5 contradiction as oscillation in annexation mass. |
| E5 | λ_STP sweep {0.005, 0.02, 0.08} | concave with a cliff (paper-replicating); optimum at low end for d=512 full-finetune; above optimum: precipitous task drop + variance blow-up, visible first in gradient-norm share (§6.6.7). |

---

## 7. Failure modes

### 7.1 Representation collapse — one tube to rule them all (C16)

The configuration "every trace's boundary polyline lies on one global ray" is a **global
minimizer of L_STP in isolation** (immediate from C1: a single shared direction satisfies every
triple). Two forces oppose it: NTP/PG need discriminative final-layer states (a single tube
with position-coding along it can in principle still decode — but at d=512 the information
bottleneck binds), and polymorphism means the loss never *pulls positions together*, only
directions. The papers report diversity preserved — at 1B+, LoRA-16, λ ≤ 0.16. Our risk is
strictly higher: (i) full finetune, (ii) d=512/8M — far less spare capacity to keep strategies
in separate subspaces, (iii) **our curriculum is aggressively templated** (the answer-collapse
audits found ~3 structural frames per stage) — the data *already* pushes toward few tubes, and
STP amplifies whatever tube statistics the data has. Canaries in §6.6.5; the binding gate is
pass@k (§7.2). Mitigation if triggered: lower λ_STP; raise sampling temperature; add
per-skeleton triple stratification (don't let one dominant frame supply 90% of triples).

### 7.2 Strategy-diversity loss vs "prevents trajectory collisions"

The papers' collision-prevention claim is about *distinct problems' trajectories* staying
separated (polymorphism tolerates complexity across instances). It is NOT a guarantee that
*distinct strategies for the same problem* stay separated — nothing in the loss knows strategies
exist. If two routes to one answer get merged into one tube, pass@k falls while pass@1 holds:
that dissociation (pass@1 flat/up, pass@64 down) is the specific early-warning signature to
watch, and it matters doubly for us because SPEC's expansion gate (§10c) *is* a pass@k probe.
Sibling-tube separation (§4, future work) is the targeted fix if this fires; do not ship it
preemptively (§2.6 risks).

### 7.3 Gaming-by-representation

Three versions, sharply different:
- **Policy games the loss via emissions:** ruled out at first order by C8 (pathwise-only
  gradient) — provided L_STP never enters the *reward*. Keep that line hard.
- **Optimizer trades task loss for tube loss:** real, this is just multi-objective interference;
  it is what the λ-cliff *is*. Managed by E5 + gradient-share logging, not by hope.
- **Degenerate satisfaction:** norms → 0 (invisible to a direction-only loss, caught by the
  τ_disp floor + norm histogram) or single-tube collapse (§7.1). Both monitored, neither
  self-announcing — the canaries are load-bearing, not decorative.

### 7.4 The honest deltas from the maintainer's framing (direct, per the mandate)

1. **"Conform … through a pure simple loss function" — the pure loss is correctness-free.**
   Verdict-blindness is a theorem (C2) and SSP measured its corollary (AUC 0.5, accuracy
   unchanged). STP cannot replace one milli-nat of reward. What survives — and it is a genuinely
   good idea — is STP as a *verified-gated consolidation amplifier* riding on the trichotomy.
   The gate is not a variant; it is the mechanism.
2. **"Literally expands the manifold" — STP consolidates; expansion is the sampler's and PG's.**
   And "the manifold" only exists as an ε-effective object (C13). The defensible formal claim
   is C12 ball-growth, which needs A1–A3, of which A2 (verdict margin) is *known false at
   baseline* and must be manufactured by the very training loop that exploits it — a bootstrap
   worth attempting because it is cheaply falsifiable (AUC track), not because it is assured.
3. **Evidence provenance:** 16× (paper) and 10× (the maintainer's replication) are SFT-with-auxiliary-
   loss data-efficiency results; SSP at boundaries improved *latent predictability* 168× with
   *zero* task-accuracy gain. No published evidence yet that any STP variant improves RL. If the
   mechanism of §3 is right, the gain should appear as near-transfer compounding (E1) — that is
   our contribution to generate, and it may come out negative.
4. **Small print on scale:** all cited results are 1B+ pretrained models, mostly LoRA. At
   8M–130M from-scratch, both the opportunity (representations still plastic, curriculum
   geometry clean) and the risks (capacity competition, collapse) are larger. Priors from the
   papers transfer directionally at best.

### 7.5 Small-model specifics (collected)

Few triples per trace after gating+runs (batch-aggregate, N_min skip); λ optimum likely below
paper band (capacity competition); bf16 fp32-upcast mandatory (§6.4); MORPH neural-memory state
is part of H — memory writes between boundaries are inside the tube map, which is fine formally
but means tube geometry entangles with memory dynamics (watch stages where retention gates
fire); UPS constraint unaffected (STP adds no measurable GPU load).

---

## Appendix: what to run first

**Experiment 0 (zero-training probe, ~1 day, blocks everything):** on the current d512 SFT
checkpoint, using existing gold generators + the tamper harness — (a) boundary-state
latent-prediction MSE_m on gold traces (do from-scratch small models even exhibit boundary-tube
structure? papers only show it for 1B+ pretrained + STP training); (b) AUC(tube-deviation →
verdict) on tampered vs gold atoms (baseline δ; expect ≈ 0.5); (c) A1 regression: hidden
distance vs DSL semantic distance on operand-perturbed generator pairs — fit L per stage band.
Decision rule: if (c) shows no semantic-Lipschitz structure, compounding has no substrate at
this scale — stop and report; if (a) shows structure and (c) fits, proceed to E1/E2 (§6.7)
piggybacked on the SPEC pilot (stages 2–6, arms extended by ±STP).
