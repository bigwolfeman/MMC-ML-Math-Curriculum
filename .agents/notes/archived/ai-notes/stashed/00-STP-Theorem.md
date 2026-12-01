> **Canonical archive copy** (2026-07-23, the maintainer's request). Source of truth for the STP
> multi-manifold theory. Working copies + companions live in
> `Ai-notes/07-22-2026/DSL-Graded-RL/` — round 1 `STP-FORMAL.md` (C1–C17: gated STP for
> DSL-graded RL), round 2 `STP-MANIFOLDS.md` (M1–M19, reproduced below), plus `SPEC.md`
> (pivoted RL design: answer-only reward + STP at step boundaries) and `LIT-REVIEW.md`.
> Status: theory, untested — the curvature census (E-B + E-C) is the designated first probe.
> The maintainer's private empirical inputs: stale-state lookahead ~80% (protocol variant pending —
> M15), STP null in pretraining / effective in SFT+RL, punctuation-boundary 10× replication.

# STP on Multiple Manifolds: Charts, Plans, and Where the Loss Belongs

**Date:** 2026-07-23
**Status:** THEORY, round 2 — formal working-through of the maintainer's multi-manifold hypothesis set
(A/B/C), his private empirical findings (stale-state lookahead, pretraining null, punctuation
10×), and the orchestrator's plan/content decomposition (D), under the pivoted design
(SPEC.md PIVOT banner: reward = R_out only; STP at `<|k|>` boundaries is the process channel;
DSL cascade demoted to diagnostics).
**Prior art in this folder:** `STP-FORMAL.md` (round 1). Carried over without re-derivation:
C1 (ray characterization), C2 (verdict/content-blindness — now the *selected-for* property),
C8 (pathwise no-gaming), C16 (ungated global minimizer = collinear collapse), §4 run
segmentation at `case:/check:/qed:/answer:`, §6.4 fp32-upcast numerics.
**Honesty bar:** the maintainer's findings are treated as data with stated protocol uncertainty
(finding 1's exact protocol is pending — §1.3 formalizes the metric *family* so any variant of
his measurement becomes reproducible). All Lean proofs are `sorry`d and say so. No fake proofs.

---

## 0. Claim ledger

| # | Claim | Status | Where |
|---|-------|--------|-------|
| M1 | The STP gradient w.r.t. each displacement is **exactly orthogonal** to that displacement ⇒ pure STP flow is norm-neutral in state space at first order: it rotates displacements, never shrinks them | **THEOREM** | §7 (T5), Lean L5 |
| M2 | Per-triple gradient magnitude = sin θ/‖w‖ — **maximal at orthogonal triples**, which is exactly where cross-chart transitions concentrate (cos ~ ±1/√d). Ungated STP spends its largest gradients applying merge pressure at chart transitions | **THEOREM** | §4.1, Lean L2 |
| M3 | The maintainer's A + B + C + "chart hops occur at boundary positions in the full state" is **inconsistent**; exactly two reconciliations exist: spectral (D: hop confined to a content subspace) or temporal (hop at the mid-atom commitment token). E-B/E-C discriminate | **THEOREM** (incompatibility) | §2.3, Lean L1 |
| M4 | T1: SSP boundary-to-boundary triples are first-order sound iff consecutive atoms are same-chart OR **displacement** P-dominance holds; content-pressure fraction ≤ (ε_u + ε_w)/sin φ_P. The load-bearing quantity is *displacement* dominance, not state-norm dominance — static content cancels in differences | **THEOREM** (linear decomposition) | §3, Lean L3 |
| M5 | Residual-grind corollary of M4: when the plan is already straight (sin φ_P → 0), the surviving gradient is small but ~100% content pressure — a slow cross-chart merge channel that **trimming does not remove** (these are high-cos triples). Mitigated only by small λ + monitoring | **THEOREM** (limit of M4) | §3.3 |
| M6 | T2: naive trimmed STP `(1−cos)·1[cos>c₀]` is discontinuous at c₀ → SGD ratchet leak (triples shoved below threshold never return). The sound form is the **clipped loss** `L = 1 − max(cos, c₀)` (continuous, zero pressure below threshold) | **THEOREM** (trivial but ship-critical) | §4.2, Lean L4 |
| M7 | T2: clipped-trimmed STP applies zero cross-chart pressure iff the triple-cos distribution is separably bimodal with transition-mode ess-sup < c₀; under overlap, leakage = P_trans(cos > c₀) vs signal loss = P_within(cos ≤ c₀) — an ROC tradeoff set by E-C, not by theory | **THEOREM** (given mode labels); separation itself is **EMPIRICAL** | §4.3 |
| M8 | T3: through-token boundary-local triples (h_{b−1}, h_b, h_{b+1}) are sound under axiom C alone — the only variant whose soundness follows from the original paper's own local-linearity window (|t−s| ≤ τ) with no chart or plan assumptions. Conservative fallback; plausibly forfeits the long-range plan effect | **THEOREM** (conditional on C) | §5, Lean L6 |
| M9 | T4: full STP satisfaction requires displacement **rank collapse toward 1** — merging chart *subspaces* is not enough (random within-subspace directions still give cos ≈ 0). The two reachable low-loss configurations are (i) rank-1 collapse and (ii) the **drift solution**: a shared monotone counter direction g with amplitude β satisfies cross-chart cos → 1 while preserving chart geometry orthogonal to g | **THEOREM** (toy model: minimizer characterization + drift existence) | §6.1–6.2, Lean L7 |
| M10 | T4: the drift solution needs a spare dimension (d ≥ Σrᵢ + 1) and a norm budget: cross-chart cos ≥ 1−δ costs content fraction ≈ δ of displacement power under a fixed (RMSNorm) norm cap. Small saturated d ⇒ drift is expensive ⇒ optimizer buys STP loss via rank collapse instead = **capability collapse**; large d ⇒ drift is cheap ⇒ "less noticeable for larger models" | **THEOREM** (budget accounting in toy model) + **PLAUSIBLE** (which side wins in a real net) | §6.3, Lean L7 |
| M11 | T4 falsifiable consequence: STP-SFT at d=512 on mixed stages should *accelerate* catastrophic forgetting of off-tube domains vs plain SFT (testable against existing MORPH NLP-forgetting baselines); and STP-trained models should develop a dominant shared displacement-PC (the drift/counter direction) whose removal restores chart separation probes — the signature that distinguishes drift from collapse | **CONJECTURE** (sharp, cheap to test) | §6.4 |
| M12 | T5: cosine blindness to ‖Δp‖ → 0 ("plan stops updating") is a *distinct* collapse mode, but M1 shows STP does not directly incentivize it in state space; parametrized updates and NTP interplay can still cause it → correct guard is a **monitor** (plan-displacement norm track), not a regularizer; norm floor retained for numerics only | **THEOREM** (M1) + design verdict | §7 |
| M13 | T6: outcome-gating is "plan distillation" under D but does **not** remove chart-transition merge pressure under A+B (successful rollouts still hop charts). The 2×2 {±outcome-gate, ±trim} is a clean discriminator: D predicts gate≻ungated with trim adding little; chart-only predicts trim≻gate with gate ≈ ungated | **PLAUSIBLE** (derivation clean; it is the experiment) | §8 |
| M14 | P@k ("plan persistence") is well-defined as a metric family; under exact collinearity the future token sequence is the **upper envelope of affine logit lines** in (h_t, d̂) — "the future is in the state" is literally a theorem about the conveyor of logit rankings; P@k is an inverse-curvature meter usable with zero training | **THEOREM** (conveyor lemma, conditional on tube) | §1.3, Lean L8 |
| M15 | The maintainer's protocol as stated has an internal puzzle: argmax(W_U h₁) *is* the period it just decoded, so stale reuse cannot yield the next token under plain greedy — the 80% must involve an exclusion/runner-up/sampling protocol. Formalized as three variants (P@k^excl, P@k^rk2, P@k^env); his number becomes reusable once pinned | **FINDING** (protocol ambiguity, resolved by definition) | §1.3 |
| M16 | Pretraining null: two live explanations — (a) cross-chart gradient cancellation in diverse mixtures, (b) no coherent plan dynamics in non-goal-directed text (no substrate). The maintainer's own SFT domain-dependence weakly favors (b). E-A's 2×2 separates them | **CONJECTURE** ×2, discriminated by E-A | §9.1 |
| M17 | D explains, in one stroke: SSP's 168×-vs-4× placement sensitivity, the 80% stale-state, punctuation 10×, and the B∧C reconciliation. But D is **not uniquely implied** — the temporal-hop variant explains all but the stale-state magnitude until E-B/E-C rule it in or out | **PLAUSIBLE** (best current model, honestly non-unique) | §2.4, §9 |
| M18 | The maintainer's C ("boundary transitions almost always locally linear") — plausible and *load-bearing*: his own B forces hops away from boundaries, so C is not free; it is the axiom E-B tests first. If E-B shows a curvature spike AT boundary tokens, C falls and the boundary-local fallback (M8) falls with it | **PLAUSIBLE**, falsifiable by E-B | §2.2 |
| M19 | Recommended attachment (verdict): outcome-gated + run-segmented + **clipped-trimmed SSP triples** with c₀ from E-C's valley; through-token micro-triples as the always-on conservative arm; fallback ladder specified for every E-C outcome | Design (assumption-gated) | §11 |

**Direct corrections to the humans' framings, up front (detail §10):** (1) the maintainer's A/B/C are
jointly inconsistent unless hops are kept away from boundaries — his C quietly *requires*
either D or mid-atom hops; (2) his merge worry is right for ungated STP at d=512 but the
theorem says the danger is displacement-rank collapse, which is worse than chart merging and
has a measurable signature; (3) his trimming instinct is right but the naive form has a ratchet
bug — use the clipped form; (4) the orchestrator's D should be restated in *displacement* terms
(state-norm P-dominance is neither necessary nor what the loss sees); (5) the SPEC pivot's
default of outcome-gating alone is insufficient under the chart model — gate AND trim AND
segment, then let T6's 2×2 tell us which component was doing the work.

---

## 1. Framework and instruments

### 1.1 Setup (carried from round 1)

Hidden map H_θ : prefixes → ℝ^d (d = 512, final layer), boundary positions b_0 < … < b_K at
step-token positions (`<|0|>`–`<|9|>`, located by token identity — mod-10 wrap irrelevant),
boundary states z_k = H_θ(x ⧺ y_{≤b_k}). Token-level states h_t at every position. LM head W_U.
Per-triple loss ℓ(u, w) = 1 − cos(u, w) on consecutive displacements. All cosine computation
fp32-upcast per round-1 §6.4.

### 1.2 Two families of triples (the round-2 distinction)

- **SSP triples (macro):** (z_{k−1}, z_k, z_{k+1}) — boundary-to-boundary, spanning whole atoms
  (~10–30 tokens each). *Note the original theory does not cover these*: STP's local-linearity
  Definition 3.1 is stated for windows |t−s| ≤ τ, and both papers' theorems are conditional on
  it. Long-span soundness needs new assumptions — that is what §3 supplies.
- **Through-token triples (micro):** (h_{b−1}, h_b, h_{b+1}) — one token either side of a
  boundary token. These sit *inside* any reasonable τ-window; the original paper's own axiom
  covers them, given C.

### 1.3 The plan-persistence instrument P@k (formalizing finding 1) — M14, M15

**The protocol puzzle (M15).** As stated: h₁ decodes a period; append it; reusing h₁ gets the
*next* token right ~80%. But under plain greedy, argmax(W_U h₁) is the period itself — reusing
h₁ re-emits the period. So the measured 80% must come from a variant. Define the family (all
zero-training, teacher-forced or free-run):

- **P@1^excl** — stale decode with just-emitted-token exclusion:
  ŷ = argmax_{y ≠ y_{t+1}} (W_U h_t)_y; score 1 if ŷ = y_{t+2}^{fresh}.
- **P@1^rk2** — runner-up match: score 1 if the *second*-ranked token of W_U h_t equals the
  first-ranked token of W_U h_{t+1}. (Equivalent to P@1^excl when the top-1 is the emitted
  token, which is the generic case under greedy.)
- **P@k^env** — envelope persistence: reuse h_t for k consecutive decodes with a growing
  exclusion set; score = fraction matching the fresh-decode continuation.

Whichever variant the maintainer ran, one of these is it; report all three so the number pins itself.

**Why STP training should raise it — the conveyor lemma (M14).** Under exact collinearity
h_{t+j} = h_t + α_j d̂ (α_j increasing), logits evolve as
(W_U h_{t+j})_y = ⟨w_y, h_t⟩ + α_j ⟨w_y, d̂⟩ — every token's logit is an **affine line in α**,
and the decode at future step j is the maximizer of the upper envelope of these lines at α_j.
Consequences: (i) the entire future decode sequence is determined by the pair (h_t, d̂) —
"the future is in the state," literally; (ii) the token ranking advances monotonically in the
order of ⟨w_y, d̂⟩ (the conveyor): the runner-up at t is generically the winner at t+1, which
is exactly P@1^rk2; (iii) deviations of P@k from its tube-ideal value are a *curvature meter* —
P@k is a cheap, training-free tube diagnostic, complementary to SSP's MSE_m (which needs
explicit extrapolation). SSP's 93.4% m=1 extrapolated-decode is the first-order version;
stale-state is the zeroth-order version and its being ~80% is *stronger* evidence of plan
persistence, not weaker.

### Lean L8 — conveyor lemma

```lean
import Mathlib
open scoped RealInnerProductSpace

abbrev Hidden (d : ℕ) := EuclideanSpace ℝ (Fin d)

/-- Logit line of token y along a ray h₀ + α·dir, under LM head W (row map). -/
noncomputable def logitLine {d V : ℕ} (W : Fin V → Hidden d) (h₀ dir : Hidden d)
    (y : Fin V) (α : ℝ) : ℝ := ⟪W y, h₀⟫_ℝ + α * ⟪W y, dir⟫_ℝ

/-- M14 (conveyor lemma): on an exactly collinear trajectory, the decode at every future
    offset is the argmax of the affine upper envelope — the future sequence is a function
    of (h₀, dir) alone. Stated as: the future decode is invariant to which on-ray state
    you compute it from, given the ray. -/
theorem conveyor {d V : ℕ} (W : Fin V → Hidden d) (h₀ dir : Hidden d)
    (α₁ α₂ target : ℝ) :
    -- decoding "at parameter target" from the ray does not depend on the base point used:
    (fun y => logitLine W h₀ dir y target)
      = (fun y => logitLine W (h₀ + α₁ • dir) dir y (target - α₁)) := by
  sorry -- provable by ring_nf on the affine parametrization; trivial algebra, honest sorry.

/-- Ranking-advance (rk2 form): if token a beats b at α and b's slope exceeds a's, there is
    a unique crossing α*; past it b beats a — the conveyor ordering by slope ⟨W y, dir⟩. -/
theorem ranking_advance {d V : ℕ} (W : Fin V → Hidden d) (h₀ dir : Hidden d)
    (a b : Fin V) (α : ℝ)
    (hnow : logitLine W h₀ dir b α < logitLine W h₀ dir a α)
    (hslope : ⟪W a, dir⟫_ℝ < ⟪W b, dir⟫_ℝ) :
    ∃ αstar, α < αstar ∧ ∀ β, αstar < β →
      logitLine W h₀ dir a β < logitLine W h₀ dir b β := by
  sorry -- provable: two affine functions with slope order cross exactly once.
```

---

## 2. The axiom set, formalized — and its internal tension

### 2.1 Statements

- **AxA (atlas).** There is a finite chart index set I, |I| ≥ 2, a chart assignment
  c(atom) ∈ I (operationally: op-type × stage band × domain), and subsets M_i ⊆ ℝ^d such that
  content-position states of atoms with c = i concentrate within r_intra of M_i, with
  inter-chart separation dist(M_i, M_j) ≥ Δ_sep > r_intra. ("Manifold" remains, as in round 1,
  a metaphor for a concentrated low-dimensional set.)
- **AxB (no linear transit).** Cross-chart displacement directions are dispersed: for i ≠ j,
  the unit vectors {(h′ − h)/‖h′ − h‖ : h ∈ M_i, h′ ∈ M_j realized in data} are not contained
  in any small cone; consecutive cross-chart displacements are near-uncorrelated
  (E[cos] = O(1/√d) by concentration — Lean L2 companion; this is where "jumping between
  manifolds is generally not locally linear" becomes quantitative).
- **AxC (boundary micro-linearity).** For boundary token position b:
  cos(h_{b+1} − h_b, h_b − h_{b−1}) ≥ 1 − η with high probability, η small. The maintainer's rationale:
  the boundary token is format-deterministic, so NTP leaves the state free to plan —
  "lots of room to be thinking about the next thing."
- **AxD (plan/content decomposition — orchestrator).** Orthogonal projectors Π_P + Π_C = I
  (idealized; really a learned approximate linear split) with:
  (D1) boundary **displacement** P-dominance: ε_Δ := ‖Π_C(z_k − z_{k−1})‖ / ‖Π_P(z_k − z_{k−1})‖
  small at boundaries; (D2) plan monotone goal-approach: ⟨Π_P(z_k − z_{k−1}), ĝ_x⟩ ≥
  κ‖Π_P(z_k − z_{k−1})‖ for a goal direction ĝ_x (κ > 0); (D3) content chart-hopping: Π_C h
  within atom k lies near chart M_{c(k)}.

**Correction to D as briefed (M4 prelude):** the orchestrator posed dominance as "what fraction
of boundary-state *norm/variance* must be P." That is the wrong quantity: STP sees only
*differences* of boundary states. A large but *slowly-varying* content component (the problem
context, which is static across the trace) cancels in z_k − z_{k−1}. So boundary states may be
mostly content by norm and the loss still acts purely on P. The load-bearing measurable is
**displacement dominance ε_Δ** (D1 above). This materially weakens what D needs to be true —
good news for D, and it changes what E-B/E-D should measure (displacements, not states).

**D2 vs collinearity (honesty note):** monotone goal-approach (κ > 0) is *weaker* than
collinearity (κ = 1 with fixed ĝ). SSP's own curvature finding (a 3-layer MLP beats linear
extrapolation 33–12×; trajectories are smooth curves, not lines) says real plan dynamics have
κ < 1 curvature. STP is a first-order surrogate for D2; small λ is what tolerates the gap
(the original paper says exactly this about geodesic curvature). Do not upgrade D2 to
collinearity in any proof.

### 2.2 Status of C (M18)

C is plausible but not free, and it is *the* axiom the first probe must test: by B, chart hops
are not locally linear; if a hop occurred exactly at a boundary token, the micro-triple there
would be curved, contradicting C. So C implicitly asserts **hops do not occur at boundaries**.
That assertion is exactly what E-B measures (curvature spike location). If E-B finds the spike
at boundary tokens, C falls, M8's fallback falls, and only trimmed macro-triples survive.

### 2.3 The incompatibility theorem (M3)

**Theorem.** AxA + AxB + AxC + (H: "chart transitions are realized at boundary positions in
the full state space, i.e., h_{b−1} near M_i, h_{b+1} near M_j, i ≠ j, with displacement
directions dispersed per AxB") are jointly inconsistent for η, r_intra small relative to Δ_sep.
*Proof sketch:* H + AxB make the through-boundary micro-displacements (h_b − h_{b−1}),
(h_{b+1} − h_b) near-uncorrelated across the hop (their directions drawn from a dispersed set
spanning the inter-chart gap), so cos is bounded away from 1 on a non-negligible fraction of
boundaries; AxC demands cos ≥ 1 − η a.s. Contradiction. ∎ (Lean L1; the Lean content is the
precise quantifier arrangement, which is where informal versions of this argument cheat.)

**The two reconciliations — and only these two (up to mixture):**
1. **Spectral (= D):** the hop is confined to Π_C; through-boundary displacements are
   P-dominant (D1), so micro-triples are straight in the dominant subspace even when the
   C-component teleports. B and C hold *in different subspaces*.
2. **Temporal:** hops occur mid-atom, at the **op-commitment token** (first content token of
   the new atom, where `eval:` vs `case:` is decided); boundaries sit inside smooth regions on
   either side. B and C hold *at different positions*.
These make different predictions for macro-triples (§2.4) — E-C separates them.

### 2.4 What each surviving model predicts (M17)

| Observable | D (spectral) | Temporal-hop | Chart-only (no P) |
|---|---|---|---|
| E-B curvature profile | valley at boundary; spike at commitment token | valley at boundary; spike at commitment token | spike at boundary |
| E-C macro-triple cos | unimodal high (displacements are plan, chart-blind) | bimodal, modes correlate with atom-pair chart change | bimodal, chart-correlated |
| Stale-state P@1 | high (plan conveyor) | moderate (smooth within atom only) | low |
| SSP 168× at boundaries | predicted (P-pure sampling points) | predicted (smooth-region sampling) | unexplained |

Note D and Temporal tie on E-B; they separate on E-C and P@1. Chart-only is already disfavored
by finding 1 but E-B falsifies it cleanly. This table is the discrimination plan.

### Lean L1 — axioms and incompatibility

```lean
section Axioms
variable {d : ℕ}

/-- A chart atlas: finite index set, chart sets, separation and concentration radii. -/
structure Atlas (d : ℕ) where
  I : Type
  [fin : Fintype I]
  charts : I → Set (Hidden d)
  r_intra : ℝ
  Δ_sep : ℝ
  sep_pos : r_intra < Δ_sep
  separated : ∀ i j : I, i ≠ j → ∀ h ∈ charts i, ∀ h' ∈ charts j, Δ_sep ≤ ‖h - h'‖

/-- AxC at a boundary: through-token micro-triple is η-collinear. -/
def BoundaryMicroLinear (hm h0 hp : Hidden d) (η : ℝ) : Prop :=
  hm ≠ h0 → h0 ≠ hp →
    1 - η ≤ ⟪hp - h0, h0 - hm⟫_ℝ / (‖hp - h0‖ * ‖h0 - hm‖)

/-- AxB fragment used by the incompatibility: some boundary realizes a dispersed hop —
    the two micro-displacements meet at angle bounded away from 0. -/
def DispersedHopAt (hm h0 hp : Hidden d) (γ : ℝ) : Prop :=
  ⟪hp - h0, h0 - hm⟫_ℝ / (‖hp - h0‖ * ‖h0 - hm‖) ≤ 1 - γ

/-- M3: a boundary cannot be both η-micro-linear and a γ-dispersed hop when η < γ.
    (The full-strength version quantifies over the data distribution: AxB forces a
    non-negligible mass of γ-dispersed boundary hops under hypothesis H; this pointwise
    core is where the contradiction lives.) -/
theorem microlinear_excludes_dispersed_hop (hm h0 hp : Hidden d) (η γ : ℝ)
    (hηγ : η < γ) (h1 : hm ≠ h0) (h2 : h0 ≠ hp)
    (hC : BoundaryMicroLinear hm h0 hp η) (hH : DispersedHopAt hm h0 hp γ) : False := by
  sorry -- provable: 1 − η ≤ cos ≤ 1 − γ < 1 − η. One-line arithmetic after unfolding.

/-- The spectral reconciliation (AxD skeleton): an orthogonal split in which C-hops and
    P-smoothness coexist. Stated as a structure; its *consistency* (a model exists) is
    witnessed by any direct-sum construction — see L3 usage. -/
structure PlanContent (d : ℕ) where
  P : Submodule ℝ (Hidden d)
  -- content subspace = orthogonal complement Pᗮ; projections Π_P, Π_C derived.
end Axioms
```

---

## 3. T1 — soundness of SSP macro-triples (M4, M5)

### 3.1 Decomposition of the gradient

Write boundary displacements u = z_k − z_{k−1} = Δp_u + Δc_u, w = z_{k+1} − z_k = Δp_w + Δc_w
(P- and C-components). Let ε_u = ‖Δc_u‖/‖Δp_u‖, ε_w likewise; φ_P = ∠(Δp_u, Δp_w); θ = ∠(u, w).
The exact gradient of ℓ = 1 − cos(u, w) w.r.t. w is

    ∇_w ℓ = −(1/‖w‖)(û − cos θ · ŵ),      ‖∇_w ℓ‖ = sin θ / ‖w‖              (†)

(and symmetrically for u). Its content component:
Π_C ∇_w ℓ = −(1/‖w‖)(Π_C û − cos θ Π_C ŵ), with ‖Π_C û‖ = ε_u/√(1+ε_u²) ≤ ε_u. Hence

    ‖Π_C ∇_w ℓ‖ / ‖∇_w ℓ‖ ≤ (ε_u + ε_w) / sin θ,   and  sin θ = sin φ_P + O(ε_u + ε_w).

**Theorem (T1, first-order soundness).** The fraction of STP pressure landing on content is at
most (ε_u + ε_w)/sin φ_P + h.o.t. Therefore SSP macro-triples act on the plan (intended) and
negligibly on content charts iff **either** (i) the consecutive atoms are same-chart (then
content pressure is within-chart alignment — benign, it *is* the tube), **or** (ii)
displacement P-dominance with margin: ε_u + ε_w ≤ ½ sin φ_P (the "½" is the convention for
"content pressure is a minority of the update"; any fixed fraction gives the same shape).
Quantified answer to the orchestrator's question: if a fraction f of boundary-**displacement**
variance lies in C (f = ε²/(1+ε²)), soundness at majority level needs roughly
**f ≤ sin²φ_P / 4** on the triples the loss actually fires on. State-norm dominance is neither
necessary (static content cancels — §2.1 correction) nor sufficient (a small-norm but
fast-teleporting content component violates soundness while passing a state-norm test).

### 3.2 Where this lands on the pivot

The pivot's SSP-triples-by-default is sound in exactly two data regimes: within-run linear
stretches (same chart) and P-dominant boundaries. Cross-chart triples with weak P-dominance
are the unsound set — and §4 shows they conveniently self-identify by their cos value.

### 3.3 The residual grind (M5) — the one leak trimming cannot fix

Take the limit sin φ_P → 0 (plan already straight — the *success* regime). Then total
misalignment is content-dominated: sin θ ≈ O(ε), gradient magnitude ≈ ε/‖w‖ (small), but its
*direction* is ~100% content pressure: it aligns the content residues of consecutive
boundary displacements — across charts, if the atoms differ. This is a slow, persistent
cross-chart merge channel operating precisely on the best-behaved triples, invisible to
trimming (they have high cos, they are kept). Magnitude ∝ λ·ε per step — the mitigation is
(a) λ small (already policy), (b) drive ε down (P-dominance improves as boundary tokens
specialize — plausibly self-limiting), (c) monitor chart separation over training (E-D probe
re-run periodically). No loss-level fix exists within the cosine family; noted as the design's
known slow leak.

### Lean L3 — T1

```lean
section T1
variable {d : ℕ} (PC : PlanContent d)

noncomputable def piP (PC : PlanContent d) : Hidden d →L[ℝ] Hidden d :=
  (PC.P.subtype.comp (orthogonalProjection PC.P)).toContinuousLinearMap
-- (Π_C = id − Π_P.)

/-- Content fraction of a displacement. -/
noncomputable def epsOf (PC : PlanContent d) (v : Hidden d) : ℝ :=
  ‖v - piP PC v‖ / ‖piP PC v‖

/-- M4 core: content share of the STP gradient is bounded by (ε_u + ε_w)/sin θ.
    ∇_w ℓ = −(1/‖w‖)(û − cosθ ŵ) is used in closed form; sinθ via ‖û − cosθ ŵ‖ = sinθ. -/
theorem content_pressure_bound (u w : Hidden d) (hu : u ≠ 0) (hw : w ≠ 0)
    (hp_u : piP PC u ≠ 0) (hp_w : piP PC w ≠ 0) :
    let cosθ := ⟪u, w⟫_ℝ / (‖u‖ * ‖w‖)
    let g := (‖u‖)⁻¹ • ((‖w‖)⁻¹ • w - cosθ • (‖u‖)⁻¹ • u)  -- ∇_u direction, sign elided
    ‖g - piP PC g‖ ≤ (epsOf PC u + epsOf PC w) * ‖g‖ / Real.sqrt (1 - cosθ^2) := by
  sorry -- provable by triangle inequality on Π_C of the two unit vectors + ‖g‖ = sinθ/‖u‖.
        -- The h.o.t. bookkeeping (ε/√(1+ε²) ≤ ε) is elementary; not completed here.
end T1
```

---

## 4. T2 — trimmed / self-gated STP (M2, M6, M7)

### 4.1 Why trimming is principled and not just a cheat code (M2)

From (†): per-triple gradient magnitude is **sin θ/‖w‖ — maximized at θ = 90°** and vanishing
at both θ = 0 and θ = 180°. Meanwhile AxB + concentration of measure put cross-chart triples
at cos ≈ 0 ± O(1/√d) — i.e., **ungated STP automatically applies its *largest* gradients to
chart transitions**, whose "alignment" is pure merge pressure (there is no true tube to
recover there). This is the round-1 C16 collapse pressure localized: the harm is not spread
evenly, it is concentrated exactly at the triples trimming would remove. The maintainer's "straighten
what is already nearly straight" is thus not a heuristic — under the chart model, **cos is a
sufficient statistic for same-chart membership** (when §4.3's separation holds), and trimming
is self-gating on that statistic. His instinct is upgraded to a mechanism.

### 4.2 The ratchet bug and the clipped form (M6)

Naive trimming L = (1 − cos)·𝟙[cos > c₀] is **discontinuous at c₀** (jump of 1 − c₀ > 0).
Gradient descent inside the kept region points the right way, but SGD noise that shoves a
triple below c₀ silences it permanently (zero gradient below) — a one-way ratchet leaking
triples out of the loss. The correct form is the **clipped loss**

    L_trim(u, w) = 1 − max(cos(u, w), c₀)

— continuous, identical gradient above c₀, exactly zero pressure below, no jump to exploit,
no ratchet. (Equivalently: min(ℓ, 1 − c₀), a Huber-style clip.) One line of code; ship this
form only.

### 4.3 Soundness condition: separable bimodality (M7)

Let F_within, F_trans be the conditional cos distributions of within-chart (or P-dominant) and
transition triples. **Theorem (given the labels):** clipped-trimmed STP applies zero
cross-chart pressure iff ess-sup(F_trans) ≤ c₀; when the modes overlap, the merge leakage is
exactly P_trans(cos > c₀) (weighted by (†)'s magnitude, which shrinks as cos → 1 — overlap
leakage is at least magnitude-attenuated), and the price of raising c₀ is discarded plan
signal P_within(cos ≤ c₀). So c₀ selection is an ROC problem whose curve E-C measures
directly. If E-C finds *unimodality*: either everything is one chart / P-dominant (high mode —
trim becomes harmless and nearly inert) or there is no separation (broad mode — trimming
cannot be made sound by any threshold; fall back to M8 micro-triples). Both outcomes are
informative; neither is a failure of the probe.

### Lean L2, L4

```lean
/-- M2: gradient magnitude of the cosine loss is sinθ/‖w‖ — maximal at orthogonality. -/
theorem grad_mag_eq_sin_over_norm {d : ℕ} (u w : Hidden d) (hu : u ≠ 0) (hw : w ≠ 0) :
    let cosθ := ⟪u, w⟫_ℝ / (‖u‖ * ‖w‖)
    ‖(‖w‖)⁻¹ • ((‖u‖)⁻¹ • u - cosθ • (‖w‖)⁻¹ • w)‖
      = Real.sqrt (1 - cosθ^2) / ‖w‖ := by
  sorry -- provable: expand ‖û − cosθ ŵ‖² = 1 − cos²θ (Pythagoras in the u,w plane).

/-- Cross-chart concentration companion: for unit u fixed and w uniform on the sphere,
    E[⟪u,w⟫²] = 1/d — the quantitative form of "cross-chart cos ~ 1/√d". -/
theorem sphere_cos_second_moment {d : ℕ} (hd : 0 < d) : True := by trivial
  -- anchor: standard (e.g. via symmetry of coordinates); stating it in Mathlib's
  -- sphere-measure vocabulary is routine but long; deliberately left as a cited fact.

/-- M6: naive trim is discontinuous at the threshold; clipped trim is continuous. -/
noncomputable def naiveTrim (c₀ x : ℝ) : ℝ := if c₀ < x then 1 - x else 0
noncomputable def clippedTrim (c₀ x : ℝ) : ℝ := 1 - max x c₀

theorem naiveTrim_discont (c₀ : ℝ) (h : c₀ < 1) :
    ¬ ContinuousAt (naiveTrim c₀) c₀ := by
  sorry -- provable: left limit 0, right limit 1 − c₀ > 0.

theorem clippedTrim_cont (c₀ : ℝ) : Continuous (clippedTrim c₀) := by
  sorry -- provable: max of continuous functions, affine outer map.
```

---

## 5. T3 — through-token boundary-local triples (M8)

**Theorem (conditional).** Under AxC alone — no atlas, no plan — the micro-triple loss at
boundaries is sound: (i) at the data optimum it is already ≤ η (AxC says the data geometry
satisfies it), so the loss acts as a consistency regularizer pulling samples toward their own
population geometry, never against it; (ii) all three states lie within a 2-token window,
inside the original paper's local-linearity domain |t−s| ≤ τ, so the round-1 tube machinery
(Straightening Lemma, Tube Theorem) applies off the shelf. This is the **only** attachment
whose soundness needs no new axioms beyond what the source paper already assumed plus C.

Cost, stated honestly: micro-triples never couple state across atoms, so the long-range plan
consolidation — the mechanism behind the conveyor (§1.3), the compounding story (round 1 §3),
and plausibly the maintainer's 10×/80% observations — is out of scope for them. Expected value:
insurance arm and C-test, not the headline. (Whether the maintainer's punctuation replication was
micro or macro at punctuation marks is unknown — both readings exist; worth one line in his
notes when the protocol is written up, since a 10× from *micro*-triples would upgrade M8 from
"conservative fallback" to "sufficient mechanism.")

### Lean L6

```lean
/-- M8: under AxC (η-micro-linearity a.s. at boundaries), the boundary-local loss has
    population value ≤ η — the loss is consistent with the data geometry it trains on. -/
theorem microTriple_population_bound {d : ℕ}
    (hm h0 hp : Hidden d) (η : ℝ) (h1 : hm ≠ h0) (h2 : h0 ≠ hp)
    (hC : BoundaryMicroLinear hm h0 hp η) :
    stpTriple (h0 - hm) (hp - h0) ≤ η := by
  sorry -- provable by unfolding both definitions (1 − cos ≤ η ⟺ cos ≥ 1 − η).
        -- `stpTriple` as defined in STP-FORMAL.md round-1 Lean block.
```

---

## 6. T4 — merge vs orthogonalize: the toy model (M9, M10, M11)

### 6.1 Setup

Linear world: within-chart displacements for chart i are v = B_i a (B_i ∈ ℝ^{d×rᵢ},
orthonormal columns; a a random latent, ‖a‖ = 1), charts pairwise orthogonal at init
(⟨B_i a, B_j a′⟩ ≈ 0). Total content rank R = Σrᵢ. State norms capped (RMSNorm): displacement
power budget N². The model may reshape {B_i} and may allocate a shared direction g ⊥ charts
with amplitude β: w = B_i a + β g. STP loss = E[1 − cos] over consecutive displacement pairs;
a fraction q of pairs is within-chart, 1 − q cross-chart.

### 6.2 Characterizing the minimizers (M9)

- **Subspace merging is not a minimizer.** Rotating B_j onto B_i (shared subspace) leaves
  cross pair cos = ⟨a, a′⟩ ≈ 0 for independent latents — sharing the *subspace* does nothing;
  the loss cares about *directions*. Full satisfaction requires **displacement rank collapse
  toward 1** with positive alignment (this recovers round-1 C16 and sharpens it: the ungated
  optimum destroys within-chart variation too, which is strictly worse than "merging charts").
- **The drift solution exists (the escape).** With g ⊥ span(all B_i) and unit latents:
  cos(B_i a + βg, B_j a′ + βg) = (⟨B_i a, B_j a′⟩ + β²)/(1 + β²) → 1 as β → ∞, for every
  pair, **while the chart geometry {B_i} is untouched** (it lives orthogonal to g). A single
  monotone counter/position-like feature buys STP satisfaction for the whole mixture.
  Requirements: one spare dimension (d ≥ R + 1) and norm budget for β.

### 6.3 The budget accounting (M10)

Under the norm cap, displacement power splits as content : drift = 1 : β², so the content
fraction of displacement power is 1/(1+β²). Reaching cross-chart cos ≥ 1 − δ needs
β² ≳ (1−δ)/δ, i.e. **content fraction ≲ δ**. Consequences:
- Driving STP loss → 0 by drift alone *also* crushes content — in the limit, drift and rank
  collapse converge to the same place. The realistic regime is finite λ equilibrium: the
  optimizer only needs enough β to beat λ's marginal pressure, not δ → 0.
- **Small d (contested, à la our 8M/d=512 saturated seed):** no spare dimension (d ≈ R) and
  no norm slack ⇒ drift is expensive ⇒ the cheaper descent direction for the STP term is
  reducing content displacement variance = rank collapse = **capability collapse**. The maintainer's
  worry is *correct in this regime, for the ungated loss*.
- **Large d:** spare dimensions and norm slack abound ⇒ β at the required level costs ~nothing
  measurable ⇒ charts preserved ⇒ "**less noticeable for larger models**," now as a mechanism
  with a budget inequality rather than a vibe. The concentration fact (cross cos ~ 1/√d)
  additionally means cross-pair gradients pull in near-orthogonal random directions across
  pairs, so their *net* rotation of any chart is ~averaged down by 1/√(#pairs) — large-model
  merge is slow even before the drift escape is considered.

Which side a real (nonlinear, NTP-coupled) net picks is **PLAUSIBLE-grade**: the toy model
proves the two basins and their price tags; it cannot price NTP's resistance in a transformer.

### 6.4 Falsifiable signatures (M11)

1. **Drift-PC probe:** STP-trained models should show a dominant shared displacement principal
   component; projecting it out should *restore* chart-separation probes (drift) or *not*
   (collapse). One SVD on cached displacements; distinguishes the basins.
2. **Forgetting acceleration:** STP-SFT at d=512 on mixed stages should accelerate NLP
   forgetting vs plain SFT (MORPH NLP-forgetting baselines exist — run the same protocol + STP
   arm). The chart-interference model predicts a *measurable worsening*; if forgetting is
   unchanged while STP metrics improve, the drift escape is operating even at d=512 and the
   collapse worry shrinks.
3. Positional-drift confound, named: transformers already develop position-correlated hidden
   drift without STP. The drift-PC probe must be run against the no-STP baseline checkpoint,
   and E-B/E-D should subtract per-position mean displacements before chart statistics.

### Lean L7

```lean
section Toy
variable {d : ℕ}

/-- Drift construction: content v plus β·g with g unit and orthogonal to both contents. -/
theorem drift_cos_limit (v v' g : Hidden d) (hg : ‖g‖ = 1)
    (hv : ‖v‖ = 1) (hv' : ‖v'‖ = 1)
    (hvg : ⟪v, g⟫_ℝ = 0) (hv'g : ⟪v', g⟫_ℝ = 0) (β : ℝ) :
    ⟪v + β • g, v' + β • g⟫_ℝ / (‖v + β • g‖ * ‖v' + β • g‖)
      = (⟪v, v'⟫_ℝ + β^2) / (1 + β^2) := by
  sorry -- provable: expand inner products; norms are √(1+β²) by Pythagoras.

/-- M9/M10 corollary shape: the drift cosine tends to 1, uniformly over content pairs,
    as β → ∞ — the escape minimizer exists whenever an orthogonal g exists (d ≥ R+1). -/
theorem drift_cos_tendsto_one (v v' g : Hidden d) (hg : ‖g‖ = 1) (hv : ‖v‖ = 1)
    (hv' : ‖v'‖ = 1) (hvg : ⟪v, g⟫_ℝ = 0) (hv'g : ⟪v', g⟫_ℝ = 0) :
    Filter.Tendsto (fun β : ℝ => (⟪v, v'⟫_ℝ + β^2) / (1 + β^2))
      Filter.atTop (nhds 1) := by
  sorry -- provable: (c + β²)/(1 + β²) = 1 − (1−c)/(1+β²) → 1.

/-- Budget accounting: content fraction of displacement power is 1/(1+β²);
    cos ≥ 1−δ for orthogonal contents forces content fraction ≤ ~δ. -/
theorem drift_budget (c δ β : ℝ) (hc : c = 0) (hδ : 0 < δ) (hβ : 0 ≤ β)
    (hcos : 1 - δ ≤ (c + β^2) / (1 + β^2)) :
    1 / (1 + β^2) ≤ δ := by
  sorry -- provable: rearrange hcos with hc: 1 − δ ≤ β²/(1+β²) = 1 − 1/(1+β²).
end Toy
```

*(The rank-collapse characterization of the exact global minimum — displacements pairwise
positively collinear ⇒ rank ≤ 1 — is round-1 T1/C16 and is not restated in Lean here.)*

---

## 7. T5 — norm degeneracy under D (M1, M12)

**Theorem (M1, the pleasant surprise).** ∇_w cos(u, w) = (1/‖w‖)(û − cos θ ŵ) satisfies
⟨∇_w cos, w⟩ = (1/‖w‖)(⟨û, ŵ⟩‖w‖ − cos θ ‖w‖) = cos θ − cos θ = 0: the STP gradient w.r.t.
each displacement is **exactly orthogonal to that displacement**. Pure STP flow in state space
rotates displacements and never changes their norms at first order. So "the plan stops
updating" (‖Δp‖ → 0) is **not directly incentivized by the loss** — cosine is blind to norms
but also *harmless* to them, in the state geometry.

Honest scope limit: the theorem lives in state space; actual updates are parametrized
(gradients flow through θ into all positions jointly), and NTP co-training reshapes norms for
its own reasons. Second-order/parametrization effects can still shrink ‖Δp‖. **Verdict
(M12):** no norm-ratio regularizer in v1 (it would fight a phantom at first order and add a
knob with its own failure modes); instead (a) keep the numerical norm floor τ_disp from
round-1 §6.4 (skip degenerate triples — numerics, not incentives), (b) add the **plan-norm
monitor**: track the distribution of boundary displacement norms (raw, and projected on the
top displacement PC as the P-proxy) per stage across training; alarm on downward drift. If
the monitor ever fires, that is *evidence about parametrized dynamics* the theory doesn't
cover — instrument first, regularize only on evidence.

### Lean L5

```lean
/-- M1: the cosine gradient w.r.t. w is orthogonal to w — STP is norm-neutral in state
    space at first order. -/
theorem cos_grad_orthogonal {d : ℕ} (u w : Hidden d) (hu : u ≠ 0) (hw : w ≠ 0) :
    let cosθ := ⟪u, w⟫_ℝ / (‖u‖ * ‖w‖)
    ⟪(‖w‖)⁻¹ • ((‖u‖)⁻¹ • u - cosθ • (‖w‖)⁻¹ • w), w⟫_ℝ = 0 := by
  sorry -- provable: ⟨û, w⟩ = cosθ‖w‖ and ⟨ŵ, w⟩ = ‖w‖; the two terms cancel exactly.
```

---

## 8. T6 — outcome-gating under D vs under charts (M13)

Under D, gating STP triples to R_out = 1 rollouts is **plan distillation**: the plans being
straightened are those that *reached the goal* — the geometric analogue of rejection-sampling
SFT (STaR/RFT), acting on form rather than content, which is exactly the pivot's intent.
Under the chart-only model, outcome-gating buys little *safety*: successful rollouts still
hop charts (a correct solution still moves eval→case→check), so the merge pressure of §4.1
persists inside the gated set; only trimming/segmentation addresses it.

**The discriminator (run as a 2×2, all arms cheap):**

| Arm | D predicts | Chart-only predicts |
|---|---|---|
| ungated | mild gain or flat (form consolidated indiscriminately; wrong plans too) | harm at d=512 (merge/collapse) |
| outcome-gated | **large gain** (successful-plan distillation) | ≈ ungated (transitions untouched) |
| trimmed only | small gain (safe but undirected) | **most of the achievable gain** |
| gated + trimmed | ≈ gated (trim adds little; P-dominance already protects) | ≈ trimmed |

Two independent contrasts, two models, opposite orderings — a clean experiment. Additional
D-specific prediction linking back to finding 1: P@1 (§1.3) should rise most in the
outcome-gated arm (plans that persist *and* succeed get consolidated), and refuted-atom
soundness telemetry (the demoted grader, per the pivot) should stay flat in gated arms if D's
protection story is right — the grader earns its instrumentation keep here.

---

## 9. The maintainer's empirical findings, integrated

### 9.1 Pretraining null (finding 2) — M16

Both papers only ran finetuning; the null is **new evidence, not a contradiction**. Two live
explanations with different fingerprints:
- **(a) Chart interference/cancellation:** diverse mixtures make most consecutive-sample pairs
  cross-chart; per-M2 the biggest gradients are merge pressure pulling in near-random
  directions that largely cancel in expectation (1/√d net), leaving ~no signal — null, with
  slow collapse pressure underneath.
- **(b) No plan substrate:** non-goal-directed text has no monotone goal-approach dynamics
  (no D2) — there is simply nothing for the tube to consolidate; null regardless of mixing.
The maintainer's own SFT observation ("only for certain types of data") weakly favors (b) — domain
dependence *within* SFT is hard to explain by mixing alone. E-A separates them (§10.1).

### 9.2 Punctuation 10× (finding 3)

Consistent with D: punctuation marks are NL's format-determined rest stops — low-content,
NTP-cheap positions, P-dominant by the same mechanism as step tokens (the pause/register-token
literature is the precedent: semantically empty positions become computation slots). Also
consistent with SSP's placement result (their `<|step|>` ≈ our `<|k|>` ≈ his punctuation).
Not evidence *for* D over temporal-hop (both predict it); logged as compatible, not
confirmatory. Protocol note for the eventual writeup: micro vs macro triples at punctuation —
see §5's closing remark; the theory value of that one bit is high.

### 9.3 Stale-state 80% (finding 1)

Formalized as P@k in §1.3 (M14/M15). Under the conveyor lemma it is the zeroth-order tube
read-out; its magnitude (0.8 at offset 1) is quantitatively consistent with SSP's 93.4%
first-order extrapolated decode. Action items: pin the protocol variant (M15), then adopt
P@1^rk2 as a standing training-time diagnostic (it needs only cached hidden states + head).

---

## 10. Corrections to the humans' framings (direct)

1. **To the maintainer (A/B/C):** jointly inconsistent as stated once hops are allowed at boundaries —
   M3. Your C is doing more work than you framed: it *asserts* hops avoid boundaries, which is
   either D (subspace) or mid-atom commitment (temporal). Your instinct that "boundary points
   have almost no meaning… lots of room" is precisely the P-dominance postulate — but the
   version that matters is **displacement** dominance (M4), which is weaker and measurable.
2. **To the maintainer (merge worry):** justified for *ungated* STP at d=512 — and the theorem makes it
   worse than you said: the pull is toward displacement rank-1, which flattens within-chart
   structure too (M9). But it is conditional: trimming + gating remove the loss's incentive at
   transitions (M2/M7), and the drift escape (M10) means the worry has a measurable boundary —
   test M11's signatures rather than assume either way.
3. **To the maintainer (trimming):** right idea, one bug and one requirement — clipped form
   `1 − max(cos, c₀)` (M6) and c₀ from measured bimodality (M7); and one honest limit — the
   residual grind (M5) is the leak trimming cannot close, so keep λ small and re-run the chart
   probe periodically.
4. **To the orchestrator (D):** adopted as the leading model, with the displacement-dominance
   restatement (M4) and the honesty note that temporal-hop explains almost the same evidence
   until E-B×E-C splits them (M17). Also D2 (monotone approach) must stay weaker than
   collinearity — SSP's own MLP-curvature result forbids the strong form (§2.1).
5. **To the SPEC pivot:** outcome-gating alone is not the safe default under half the live
   hypothesis space (M13). Ship gate ∧ trim ∧ run-segmentation as the default attachment and
   let the 2×2 ablation attribute the credit. Cheap to do; the arms share all infrastructure.

---

## 11. Recommended loss attachment (the verdict)

**Default (evidence-gated):** outcome-gated (R_out = 1 rollouts) + run-segmented
(`case:/check:/qed:/answer:` breakers, round-1 §4) + **clipped-trimmed SSP macro-triples**:

    L = mean over admitted triples of [1 − max(cos(z_{k+1} − z_k, z_k − z_{k−1}), c₀)]

with c₀ set at E-C's inter-mode valley; fp32 upcast; τ_disp numeric floor; λ_STP low-end sweep
with cliff watch (all round-1 §6 carry-overs).

**Fallback ladder, keyed to E-C's outcome:**
- Bimodal, clean valley → default above; c₀ = valley.
- Unimodal *high* (cos concentrated near 1) → charts are invisible in boundary displacements
  (P-dominance already strong): trim is inert — run untrimmed gated macro-triples, keep the
  clipped form with a loose c₀ (~0.2) as cheap insurance.
- Unimodal *broad / no structure* → no sound threshold exists (M7): drop macro-triples; ship
  **through-token micro-triples** only (M8, sound under C — first confirming C via E-B).
- E-B spike at boundary tokens (C falsified) → no attachment ships; the geometry premise
  failed at this scale and that is the finding.

**Stage-dependence:** compute band (2–8, linear traces, few ops) → expect unimodal-high, macro
triples safe. Proof band (case-rich) → expect the strongest bimodality; run segmentation does
part of trimming's work *ex ante* (breakers remove the known transitions; trim catches the
unknown ones — they compose, not compete).

**Standing telemetry additions from this round:** P@1^rk2 (conveyor meter), plan-norm monitor
(M12), drift-PC share + chart-separation-after-PC1-removal (M11), per-position curvature
profile snapshot at every eval checkpoint (E-B as a canary, not just a one-off).

**MORPH/TitanMAC note (scoped, not deep-dived):** the neural-memory side-state is an
architecturally privileged home for P — a slowly-updated, long-horizon register is what the
memory pathway *is*. If P partially lives there, final-layer boundary states see only its
readout, and displacement P-dominance at the final layer may understate the true plan
coherence (or the tube may already be partially enforced by the memory's own smooth dynamics).
Implication: for MORPH checkpoints, run E-B/E-C twice — once on final-layer states, once on
the memory-state trajectory sampled at boundaries — and if the memory trajectory is the
straighter one, an STP variant attached to the memory pathway becomes the natural follow-up
(new experiment, not v1).

---

## 12. E-A … E-D: precise protocols

### E-A — pretraining-null discrimination (M16). *Cheap training, smallest possible.*

2×2 on a small seed (8M is fine): {single-domain vs mixed-domain} × {goal-directed vs
non-goal-directed}, +STP vs −STP each ⇒ 8 short runs, fixed token budget, sample-efficiency
delta as the metric. Cell materials: goal-directed = code functions (docstring→body) or our
stage-2 traces; non-goal = encyclopedic/OWT prose; mixed = the blend. Predictions:
(a) cancellation ⇒ single-domain recovers the STP gain *even for prose*;
(b) no-substrate ⇒ prose stays null even single-domain; only goal-directed cells gain.
Mixed-goal-directed cell reads the interaction (does mixing kill a real gain?). Confounds
noted: tokenizer/domain length statistics differ across cells — match sequence lengths and
boundary densities (insert comparable delimiter tokens in all cells) or the placement variable
is confounded with the domain variable.

### E-B — position-resolved curvature profile. *Zero training.*

Teacher-force gold traces through the d512 SFT checkpoint; for every position t compute
κ_t = 1 − cos(h_{t+1} − h_t, h_t − h_{t−1}) (fp32); average by position class: boundary token,
op-name token(s) (= commitment tokens), payload interior, payload-final, `<|A|>` region;
stratify by stage band; subtract per-position-index means first (positional-drift confound,
M11.3). Predictions: D and temporal-hop → valley at boundaries + spike at commitment tokens;
chart-only → spike at boundaries; C falsified ⟺ boundary class shows a spike. A flat profile
everywhere falsifies token-scale chart hopping (B at this granularity) — also informative:
curvature would then be diffuse, and trimming's premise weakens.

### E-C — macro-triple cos distribution & bimodality. *Zero training. Sets c₀.*

Same forward passes as E-B. For every interior boundary k: cos of the SSP triple. Pool per
stage + overall; test bimodality (Hartigan dip + 2-component GMM vs 1 by BIC); label each
triple by its atom-pair op transition (eval→eval vs eval→case etc.) and test mode–label
correlation. Outcomes: bimodal + label-correlated ⇒ chart structure lives in boundary
displacements ⇒ temporal-hop favored over pure D, trim required, c₀ = valley; unimodal high ⇒
P-dominance strong, D favored; unimodal broad ⇒ no threshold, fall back (§11). This single
histogram carries the most design weight per FLOP of anything in this document.

### E-D — cross-stage displacement geometry. *Zero training.*

Cache boundary displacements per stage band (arithmetic 2–6, algebra, geometry, proof band);
top-r principal subspaces per band; pairwise principal angles / subspace affinity vs the
1/√d random baseline. Near-orthogonal ⇒ stages have private displacement subspaces ⇒ mixed-
stage RL batches should NOT reproduce the pretraining null (per M16a) and per-stage drift
directions are available; high affinity ⇒ contested subspace at d=512 ⇒ expect cancellation
in mixed batches ⇒ argue for per-stage batch grouping of the STP term (group triples by stage
within the batch mean). Also read off: is there already a shared top displacement PC across
all bands (a native drift/counter direction) before any STP training? — baseline for M11.1.

**Ordering: E-B + E-C first** — same forward passes, one afternoon, zero training, and
between them they (i) test C, (ii) pick D vs temporal vs chart-only, (iii) set c₀, and
(iv) select the attachment from §11's ladder. E-D shares the cache (same afternoon). E-A is
the only one needing training; run it after the geometry census says the loss is worth wiring.
## Addendum (2026-07-23): M15 RESOLVED — the actual measured protocol (found in `00-MORPH-loopstp-sft`)

- **Variant (d) — none of the guessed ones.** The reused state is not raw h₁: it is the constant-velocity extrapolation `ẑ_{k+1} = z_k + (z_k − z_{k−1})` of the head-input latent at reasoning-step boundaries (teacher-forced), decoded through the tied LM head. Metric = **top-1 AGREEMENT** between decode(ẑ_{k+1}) and decode(true z_{k+1}), plus KL(actual‖pred) — *self-agreement with the model's own next state, NOT gold-token accuracy*. Impl: `00-MORPH-loopstp-sft/ignore/step_mse_eval.py:111-132`; boundary sources `step` and `punctuation`.
- **This IS the conveyor-lemma instrument (M14)**: decoding the extrapolated point on the ray = P@1^env. The ~80% measures plan persistence / representational predictability, not correctness — consistent with C2 verdict-blindness.
- **Numbers** (`ignore/step_mse_results/*.json`): step-boundary STP arms 0.780–0.805 (olympiad/math/gsm8k); punct-boundary arms 0.858–0.884 (KL 0.02–0.10, m1-MSE 0.010–0.032); no-STP 0.495–0.537; random-token STP 0.537–0.547; frozen base 0.389–0.439. Placement sensitivity is the paper's 168×-vs-4× effect, replicated in-house.
- **NEW FACT vs the round-2 assumption set: pretraining is not null — it HURTS.** STP@pretrain 50k: ppl 21.96→23.12 (+5.3%), 16/16 degeneracy metrics worse (`Ai-notes/06-23-2026/STP-AB-Results/PREDICTION1.md`). Active harm shifts weight toward explanation (a) cross-chart interference (M2: largest gradients at transitions) — a pure no-substrate story (b) predicts inertness, not damage. Both remain live; E-A protocol unchanged but priors re-weighted.
- **λ correction to round-1 §6.5:** boundary-placement STP ran at **λ=1.0 (paper β=1) and won; λ=0.005 was inert** (2×2 in `punct-stp-smollm-de` RESULTS). The 0.005–0.08 band applies to random-placement token-axis STP only. The spec's weight schedule must be re-centered for the boundary arm: sweep ~{0.25, 1.0}, not {0.005…0.08}.
- **RL precedent already exists in-house:** `hrm-grounding/aux_objectives.py` + `aux_grpo.py` — STP/puncX as GRPO aux on HRM-Text-1B (PHASE1/1P5_RESULTS.md). Read those results before building our RL leg.
- Location memory corrected: not 00-titanmac — the STP work lives in the MORPH lineage (`00-MORPH-loopstp-sft`, `punct-stp-smollm-de`, `00-MORPH-Orchestrates-Recursive-Pruned-Hierarchies`, `hrm-grounding`).
