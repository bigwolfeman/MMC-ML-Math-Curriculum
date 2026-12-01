# Stages 25-28 Proof-Machinery Trace Design (+ 22-30/57 Arc Resequencing)

**Status: DESIGN FOR REVIEW — no generators, oracles, or .py files were modified.**
Every trace below was checked two ways on 2026-07-10: (1) all arithmetic
recomputed mechanically (QR tables, Vieta jump, Stewart, Ptolemy, invariant
counts, monovariant run — all pass); (2) **13 of the traces were EXECUTED through
the real `build_certification_report()`** (read-only script against the live
codebase) and every one achieved exactly its claimed level — see the Execution
Results table at the end of Section 4. Certification claims are tagged one of:

- **CERTIFIES-TODAY** — trace surface matches an existing oracle parser; no code change.
- **GATE-EXT** — logic exists, but a stage/id gate must be widened (1-5 lines).
- **NEW-OP** — requires new verifier code; exact recompute spec is in the Appendix.
- **UNVERIFIED** — I could not fully confirm the surface against the parser; says so explicitly.

---

## 1. Executive Summary

Four stages of atomic proof machinery sit between Stage 23 (NT theorem families) /
Stage 24 (IMO multi-lemma assembly) and Stage 29 (Lean/Z3 bridge):

| Stage (name) | What it teaches | Primary cert path | Top C-level |
|---|---|---|---|
| **ATOMS** (formal proof-state atoms) | the grammar every later proof reuses: normalize, claim, depends_on, quantifiers, discharge, lemma+precondition, subgoal stack, qed audit | `formal_state` (normalize C2 today; claim/dep schema gate-ext), `theorem_preconditions` (today), `proof_graph` + `branch_exhaustive` (C3 today) | C3 |
| **REFUTE** (contradiction / refutation) | assume→derive→⊥→discharge, typed proof-of-negation vs classical RAA, counterexamples, residue impossibility, pigeonhole/extremal, minimal counterexample | `nt_quadratic_residue_contradiction` (today, any modulus), `nt_crt_pair` (today), `branch_exhaustive` (today), descent-measure (today at C2) | C3 |
| **DESCENT** (descent / infinite processes) | well-ordering, induction (weak/strong/structural), monovariant, invariant, extremal, infinite descent, Vieta jumping | `nt_descent_measure_decrease` (today, C2), `nt_symbolic_descent` (today), `nt_vieta_*` (today, surface-match), NEW `descent_wf` for mu-recompute + C3 binding | C2 today / C3 with one small oracle change |
| **GEO** (geometry predicates) | synthetic predicate vocabulary with nondegeneracy preconditions; coordinate/complex backends as leaf certificates | `geometry_*` checks (directed-angle arithmetic, cyclic power, inversion: today), `verified_goal` payload ops (GATE-EXT + 6 NEW ops), `theorem_preconditions` (today) | C2 today / C3 with gate-ext |

**Three shared primitives** (Section 3) are designed once and reused:

1. **Well-foundedness** — one surface (`descent_step: ... measure_before=N; measure_after=M`
   + `check: wf ...`) shared by REFUTE (minimal counterexample, extremal) and DESCENT
   (descent, monovariant, Vieta extremal). The strict-decrease check **already exists**
   (`nt_descent_measure_decrease`); what's new is mu-expression recompute and the
   `certifies_leaf` binding needed for C3.
2. **Directed angles mod π** — mandated tag for all GEO angle predicates; arithmetic
   leaf certifies **today** (`geometry_directed_angle`); the configuration-independent
   predicate equality is one NEW exact-integer op (`directed_angle_eq`, plus
   `concyclic_det` as the recommended certificate op).
3. **Contradiction typing** — `check: contradiction_type=proof_of_negation|classical_raa; ...`
   introduced in ATOMS, enforced in REFUTE. NEW lightweight schema check; inert
   (harmless) to all existing parsers today.

**Stage-57 reconciliation (recommendation): fold and retire.** Stage 57 is a
payload-certified single-atom flashcard set (`rounded_closure` b64 ops, root-gated
41-57). Its seven families map 1:1 into the new band (Section 2.3). The deep,
multi-step, trace-surface-certified layer belongs here; 57's *recompute logic* is
directly portable as implementation for several NEW-OP items (57.2 → rewrite-chain
check, 57.3 → induction skeleton, 57.6 → refutation witness). Fallback if the maintainer
wants zero churn in the 41-57 band: keep 57 as post-hoc review only.

---

## 2. Recommended Arc & Renumbering (first-class deliverable)

### 2.1 The problem with the current topology

- Atoms were slated for 25 — *after* Stage 24 already assembles multi-lemma proofs.
  That is teaching composition before the units being composed.
- Stage 57 duplicates the atom layer in a different (payload) dialect, 30 stages later.
- REFUTE's minimal-counterexample and DESCENT's descent share one primitive; the
  original 26/27/28 order (contradiction → geometry → descent) splits them apart.

### 2.2 Recommended before/after mapping

| Before | After | Content | Why |
|---|---|---|---|
| 22 | 22 | algebra proof leaves (exists) | unchanged |
| 23 | 23 | NT theorem families (exists) | unchanged |
| *(new)* 25 | **24** | **ATOMS** — formal proof-state atoms | atoms must precede assembly; inherits 24's existing C3 escalation root in `_requires_proof_assembly_level` and `policy` C2 entry with minimal diff |
| *(new)* 26 | **25** | **REFUTE** — contradiction / refutation | first *use* of atoms; establishes contradiction typing + the wf primitive (minimal counterexample) |
| *(new)* 28 | **26** | **DESCENT** — descent / infinite processes | adjacent to REFUTE so the shared wf surface is learned as one continuous skill, not re-met 2 stages later |
| *(new)* 27 | **27** | **GEO** — geometry predicates | orthogonal to the wf chain; placed last before assembly because its backend-as-certificate discipline is the direct on-ramp to 29's Lean/Z3 leaves |
| 24.1-24.15 | **28.1-28.15** | IMO multi-lemma assembly (exists, content unchanged) | assembly moves to the end of the machinery band; 28 → 29 (formalize) → 30 (IMO-lite) reads as build → assemble → certify |
| 29, 30 | 29, 30 | Lean/Z3 bridge, IMO-lite | unchanged |
| 57.1-57.7 | *folded* | atom flashcards | see 2.3 |

Resulting arc: **22 → 23 → 24 ATOMS → 25 REFUTE → 26 DESCENT → 27 GEO → 28 ASSEMBLY → 29 BRIDGE → 30 IMO-LITE.**

All traces in this document use the **new numbering** (24=ATOMS, 25=REFUTE,
26=DESCENT, 27=GEO).

### 2.3 Stage-57 fold map

| 57.x | Folds into | Note |
|---|---|---|
| 57.1 Statement Decomposition | 24.1 | same skill; 24.1 uses the `normalize:` trace surface (`formal_state`, C2 today) instead of a payload |
| 57.2 Rewrite Chain Atoms | 24.4 | port `formal_rewrite_chain_polynomial` recompute logic to a trace-surface check |
| 57.3 Induction Skeleton Atoms | 26.2/26.3 | port `formal_induction_skeleton` logic |
| 57.4 Case Split Skeleton | 24.6 | trace-surface version certifies **today** via `branch_exhaustive` |
| 57.5 Theorem Precondition Matching II | 24.11/24.12 | `theorem_preconditions` oracle already certifies the trace surface today |
| 57.6 Counterexample Rejection Atoms | 25.5 | port `formal_typed_counterexample` logic |
| 57.7 Lean-Friendly Normal Forms | 24.15 | feeds 29.4 (Lean statement parse) |

Retire 57 from the curriculum sequence after fold. Keep the `rounded_closure`
oracle ops (they're the implementation donors) until migration completes.

### 2.4 Renumbering cost audit (honest)

Mechanical but real:
- `olympiad_capstone.py` spec table: `"24.x"` → `"28.x"` strings.
- `certifier._requires_proof_assembly_level`: roots `{22,24,30,40}` →
  `{22,24,25,26,27,28,30,40}` (all new stages emit structural assemblies in their
  capstone substages).
- `policy.stage_min_levels`: add `"25"–"28": C2` ( `"24"` already C2; C3 escalation
  is handled by assembly detection, matching current 22/24 behavior).
- `formal_state` claim/dep schema gates (`"18.1"/"18.2"`): add `"24.2"/"24.3"`.
- Stage-id references in run configs / stages.py `24.x` domain-map entries.
- **Migration risk**: existing checkpoints/review shards carry `24.x` meaning
  "assembly". If replay compatibility matters more than clean numbering, use the
  zero-churn fallback: keep IDs 25-28 as originally proposed and simply *order*
  execution 23 → 25 → 26 → 28 → 27 → 24 → 29 → 30 in the run config. Everything in
  this doc works under either numbering; only the two stage-gated cert paths
  (formal_state claim/dep gate, verified_goal `_CHECK_IDS`) need whichever final
  IDs are chosen.

### 2.5 Curriculum-wide grammar conventions (per the maintainer: colon DSL is now the unified standard)

The colon-form production DSL is the single dialect for the entire curriculum
(the post-IMO ledger dialect is being migrated to it). The conventions this
design settles, for adoption by all other stage work including the 63-84 breadth
tail:

1. **No new DSL prefixes.** Every new primitive rides existing
   `STRATEGY_DSL_PREFIXES` (`descent_step:`, `prove_leaf:`, `check:`,
   `legal_transform:`, `invariant:`, `jump:`, `conclude:`). New *semantics* are
   introduced as canonical payload grammars on `check:`/`prove_leaf:` lines, so
   the formatter, validator, and tokenizer never change.
2. **Well-foundedness surface** (Section 3.1): `descent_step: parent=<state>;
   child=<state>; mu=<name>; measure_before=<int>; measure_after=<int>` +
   `check: wf mu=<name>; codomain=Nat; strict_decrease=true`. (The originally
   floated `descend:`/`wf:` prefixes are rejected — same content, zero
   validator churn this way.)
3. **Directed-angle surface** (Section 3.2): all synthetic angle predicates in
   directed form `dang(XY,ZW)` mod 180°; arithmetic leaves use the existing
   `geometry_directed_angle` three-line surface verbatim.
4. **Contradiction-type tag** (Section 3.3):
   `check: contradiction_type=proof_of_negation; discharges=<ID>` |
   `check: contradiction_type=classical_raa; assumes=<ID>; contradicts=<ID>; discharge=double_negation`,
   with RAA additionally requiring a `conclude: ... by raa_discharge` line.
5. **Certificate leaves are typed, never prose**: coordinate/Z3/payload
   computation lives only in `check: verified_goal data=b64:...` /
   `branch_exhaustive:` / `formal_artifact:` lines bound by
   `verified_by: <LEAF> <- <check_id>`; the synthetic chain never repeats the
   certificate's algebra.
6. **IDs**: leaves/claims `[A-Z][A-Za-z0-9_]*`, hypothesis atoms `H*/G/P0`,
   leaves `L_*`, repair leaves `R_*`, wf leaves `L_WF`/`L_desc`; sets `{a,b,c}`;
   edges `<-`.

---

## 3. Shared Primitives

### 3.1 Well-foundedness surface (REFUTE + DESCENT — designed ONCE)

Every descent, monovariant, minimal-counterexample, and extremal argument rests on
one obligation: **a strictly decreasing measure into a well-ordered set.** One
grammar, reused everywhere (all prefixes below already exist in
`STRATEGY_DSL_PREFIXES` — no validator change):

```text
prove_leaf: L_WF descent_wf mu=<expr>; codomain=Nat
descent_step: parent=<state>; child=<state>; mu=<name>; measure_before=<int>; measure_after=<int>
check: wf mu=<name>; codomain=Nat; strict_decrease=true
```

**What verifies TODAY** (`number_theory.py:1219` `_check_descent_measure_decrease`,
fires on any `descent_step:` line carrying `measure_before=`/`measure_after=`):
both are ints, both `>= 0` (this *is* the Nat-codomain obligation on the instance),
and `after < before` (strict decrease). Refuted otherwise. → C2.

**What is NEW** (op `descent_wf`, spec in Appendix A.1):
(a) recompute `mu(parent) == measure_before` and `mu(child) == measure_after` from
the concrete states, so the numbers can't be self-reported theater;
(b) emit `certifies_leaf=<L_WF>` in the check details so `proof_graph` can bind the
leaf for **C3** (today `nt_descent_measure_decrease` emits no leaf binding, so
citing it in `verified_by:` inside an assembly would *fail* the external-binding
check — verified against `proof_graph._external_leaf_binding_error`).

### 3.2 Directed angles mod π (GEO)

Mandate: every angle predicate in stage 27 uses the directed form
`dang(XY,ZW)` = directed angle from line XY to line ZW, mod π (surface unit:
degrees mod 180, matching the existing oracle).

- **Arithmetic leaf — CERTIFIES-TODAY** via `geometry_directed_angle`
  (geometry.py:281): requires the exact three-line surface
  `given: angle(l,m)=A°, angle(n,p)=B°` /
  `derive_property: equation=x=(A°±B°) mod 180` /
  `check: final directed_angle(x)=C°`, and `answer == C`. Recomputes `(A±B) mod 180`.
- **Predicate equality — NEW-OP `directed_angle_eq`** (Appendix A.2): exact
  integer identity `cross(u1,v1)·dot(u2,v2) == cross(u2,v2)·dot(u1,v1)` on
  direction vectors — tan-equality mod π, no floats, configuration-independent.
- **Concyclicity certificate — NEW-OP `concyclic_det`** (Appendix A.2): 4×4
  determinant `|x²+y², x, y, 1|` = 0 over ℤ. Recommended as the *certificate* op;
  `directed_angle_eq` is the *chase-step* op.

### 3.3 Contradiction typing (introduced in ATOMS 24.9, enforced in REFUTE)

```text
check: contradiction_type=proof_of_negation; discharges=<H_id>
check: contradiction_type=classical_raa; assumes=<H_id>; contradicts=<G_id>; discharge=double_negation
conclude: <target> follows from not(not(<target>)) by raa_discharge     # RAA only
```

`proof_of_negation`: the goal *is* the negation; the assumed hypothesis is
discharged into ¬H constructively (Lean lowering: `intro h ... exact absurd`).
`classical_raa`: the goal is positive; ¬goal is assumed and ¬¬goal is discharged
classically (Lean lowering: `by_contra`). NEW lightweight schema check
(Appendix A.3). The tag lines are inert to every existing parser (verified: no
`deps={`, no `branches_exhaustive={`, no oracle prefix collision), so they can
ship in traces immediately and become load-bearing when the check lands.

### 3.4 Backend-as-certificate, synthetic-as-trace (GEO; Z3/Lean leaves of REFUTE/DESCENT)

The typed split the model must learn:

- **Trace = synthetic chain**: `given:/claim:/derive_property:/apply_theorem:` lines in
  predicate vocabulary (`cyclic(A,B,C,D)`, `dang(...)`, `pow(P,ω)`).
- **Certificate = one leaf line pair**: `check: verified_goal data=b64:<coordinate payload>`
  + `verified_by: <LEAF> <- verified_geometry_predicates`. The coordinates appear
  ONLY inside the payload and the `given:` surface binding — never as trace
  reasoning steps. The model learns the synthetic chain; algebra exists only at
  the leaf, exactly like Z3 leaves in 29.x.

---

## 4. Build-Cost / Cert-Path Table

| Stage | Certifies TODAY (0 code) | GATE-EXT (1-5 lines each) | NEW-OP (real verifier code) | Est. new verifier LOC |
|---|---|---|---|---|
| 24 ATOMS | `normalize:` schema → C2 (any stage); `theorem_preconditions` ledgers → C2; `branch_exhaustive` case assembly → **C3**; dependency-graph checks | claim schema + dep schema stage gates (formal_state.py:39,41) | `formal_nd_schema` (quantifier/eigenvariable/goal-stack), `formal_rewrite_chain` (port 57.2), `formal_unfold_check` | ~250 |
| 25 REFUTE | QR contradiction (any modulus) → **C3**; CRT incompatibility (`nt_crt_pair` + z3 `crt_compatibility` solver leaf); parity/branch certs → C3; even/coprime symbolic descent (problem_type-gated); descent measure → C2 | pigeonhole checks in combinatorics oracle are stage/problem-type-gated → widen | `formal_contradiction_type` (schema), `formal_refutation_witness` (port 57.6), `nt_euclid_witness` | ~150 |
| 26 DESCENT | descent measure strict-decrease → C2; `nt_symbolic_descent`; `nt_vieta_integral_roots`/`nt_vieta_smaller_root` on `jump:` lines (surface-match) | — | `descent_wf` (mu recompute + `certifies_leaf` binding → unlocks C3), `formal_induction_skeleton` (port 57.3), `invariant_preserved`, `least_element` | ~200 |
| 27 GEO | `geometry_directed_angle` arithmetic; `geometry_cyclic_predicate` (power + equal-angle); `geometry_cyclic_angle_relation`; `geometry_inversion_formula`; `geometry_spiral_similarity`/`geometry_homothety_scale` (surface-match); nondegeneracy via `theorem_preconditions` | `verified_goal` oracle: widen stage gate (58-62 → +27) and add `_CHECK_IDS[27]="verified_geometry_predicates"` — then `det_zero, dot_zero, circle_membership, distance2, midpoint_num, ratio_equal, eq, sum, square` all work as-is | `concyclic_det`, `directed_angle_eq`, `tangent_line_circle`, `ratio_product_one` (Ceva/Menelaus), `cross_ratio_eq` (harmonic), `similar_orientation` (spiral, ℤ[i]) | ~250 |

Honest bottom line: roughly **60% of the band certifies with zero-to-five lines of
oracle change**; the remaining 40% needs ~850 LOC of new verifier code, and every
piece of it has an exact recompute spec in Appendix A. Nothing below pretends
otherwise; every trace is tagged.

### 4.1 Execution results (real `build_certification_report`, 2026-07-10, use_z3=False)

| Trace | Achieved | Key verified checks |
|---|---|---|
| 24.1 normalize | **C2** | `formal_atom_schema` |
| 24.2 claim extraction @ own stage | C0 | (gate closed — empirically confirms GATE-EXT finding) |
| 24.2 same trace @ stage 18.1 | **C2** | `formal_claim_schema` (gate open) |
| 24.6 parity cases | **C3** accepted @ required C3 | branch cert + `proof_leaf_certificates` |
| 24.11 AM-GM preconditions | **C2** | `theorem_preconditions` |
| 24.14 micro assembly | **C3** accepted @ required C3 | two branch certs bound |
| 25.3 classical RAA | **C3** | branch cert + graph closed |
| 25.8 QR mod 4 | **C3** | `nt_quadratic_residue_contradiction` recomputed table, bound `certifies_leaf=L_qr` |
| 25.11 min counterexample | **C2** | `nt_descent_measure_decrease` 91→7 + dep graph |
| 25.13 coprime descent | **C2** | `nt_symbolic_descent` |
| 26.5 monovariant | **C2** | 4× `nt_descent_measure_decrease` |
| 26.9 even descent | **C2** | `nt_symbolic_descent` |
| 27.4 directed angle | **C2** | `geometry_directed_angle` + numeric answer |
| 27.8 power of point | **C2** | `geometry_cyclic_predicate` + `theorem_preconditions` (dual oracle) |

Empirical side-findings: (a) 24.x traces already get required=C3 escalation (root
24 is in `_requires_proof_assembly_level`) — the atoms→24 renumber inherits it
free; (b) stages 25-27 currently get required=C0 (no policy entries — A.10 item
5 confirmed); (c) an `algebra_branch_coverage` UNKNOWN check fires on assembly
traces without an algebra `prove_leaf` — harmless (unknown ≠ refuted), noted for
generator hygiene.

---

## 5. Stage 24 — ATOMS (formal proof-state atoms)

Trace-shape constraints obeyed by every trace in this doc (from
`verify_strategy_trace`): line prefixes ∈ `STRATEGY_DSL_PREFIXES`; `given:` and
`goal:` present; ordered `given < goal < signals < recognize/strategy`; a
`recognize:/strategy:/legal_transform:` with a strategy key or semantic payload
(`cue=/route=/...`); at least one `check:`; `case:` ⇒ `check:` present;
claim/lemma ids unique; every id in `depends_on:/assemble:` braces is declared;
`branch_exhaustive` residues cover the modulus; theorem use preceded by
`precondition_check:`; `recognize: proof_leaf=declared` ⇒ proof_assembly rules
(assemble cites every lemma id).

### 5.1 Substage table

| ID | Name | One-line | C-level | Cert oracle | New? |
|---|---|---|---|---|---|
| 24.1 | Given/Goal Normalize & Closure | typed vars, named hypotheses, single target atom | C2 | formal_state `normalize:` | **today** |
| 24.2 | Claim Extraction | name every claim atom, audit coverage, prove nothing | C2 | formal_state claim schema | GATE-EXT |
| 24.3 | Dependency Edges | declare `depends_on:` DAG over claim/lemma atoms | C2 | formal_state dep schema + proof_graph | GATE-EXT |
| 24.4 | Forward Fact Chain (equality rewrite) | one rewrite per line, each edge recomputable | C2 | `formal_rewrite_chain` | NEW-OP (port 57.2) |
| 24.5 | Conjunction Split / Goal Stack | spawn subgoals, close each exactly once | C2 | `formal_nd_schema` goal-stack | NEW-OP |
| 24.6 | Disjunction Cases | exhaustive case split with branch certificate | **C3** | proof_graph + branch_exhaustive | **today** |
| 24.7 | ∀-intro / ∀-elim | eigenvariable freshness, instantiation legality | C2 | formal_state (normalize) + `formal_nd_schema` | today (C2) + NEW (nd content) |
| 24.8 | ∃-intro Witness | witness produced before the existential is claimed | C2 | `formal_refutation_witness` sibling (`formal_witness_check`) | NEW-OP |
| 24.9 | Assumption / Discharge + contradiction-type intro | →I/→E bookkeeping; first sight of typing tag | C2 | `formal_contradiction_type` | NEW-OP (schema only) |
| 24.10 | Definition Unfold/Fold | one definition substitution per line | C2 | `formal_unfold_check` | NEW-OP |
| 24.11 | Lemma + Precondition Discharge | named lemma, required ⊆ known before use | C2 | theorem_preconditions | **today** |
| 24.12 | Multi-Precondition Repair | reject bad use, derive repair leaf, reuse | C2 | theorem_preconditions repair path | **today** (19.17/30.11 pattern) |
| 24.13 | Suffices / Backward Reduction | goal replaced by a sufficient subgoal, edge recorded | C2 | dep schema + goal-stack | GATE-EXT + NEW |
| 24.14 | Micro-Proof Assembly & QED Audit | full assemble; no open goals, no escaped vars | **C3** | proof_graph + branch certs | **today** |
| 24.15 | Lean-Normal Statement Forms (folds 57.7) | canonical coefficient/binder normal form | C2 | formal_state + coefficient recompute | today (C2) + NEW (recompute) |

### 5.2 Example traces

#### 24.1 — Given/Goal Normalize (CERTIFIES-TODAY, C2, formal_state)

Q: *"Normalize this statement into typed proof-state atoms: an integer n at least 2 that is even has n² divisible by 4."*

```text
given: statement="n>=2 and even(n) imply n^2==0 mod 4"; domain=Int
goal: emit typed proof-state atoms for the statement
signals: typed variables, named hypotheses, single target atom
recognize: strategy=givens_goal_normalization
normalize: vars={n:Int}; hypotheses={H1,H2}; target=T1
claim: H1 = n>=2
claim: H2 = n mod 2 == 0
claim: T1 = n^2 mod 4 == 0
check: claims cover vars={n} hypotheses={H1,H2} target=T1
answer: normalized
```

Traced against `formal_state._formal_atom_schema_checks`: `vars={n:Int}` parses as
typed declaration; `hypotheses={H1,H2}` are atom IDs; `target=T1` single atom →
VERIFIED → **C2 achieved today on any stage number** (the normalize check is not
stage-gated). Validator: strategy key `givens_goal_normalization` is in
`SUPPORTED_STRATEGY_KEYS`.

#### 24.2 — Claim Extraction (GATE-EXT, C2)

Q: *"Extract the named claim atoms needed to prove a²+b² ≥ 2ab for real a, b. Do not prove them."*

```text
given: statement="a,b real imply a^2+b^2>=2ab"; domain=Real
goal: extract named claim atoms without proving them
signals: claim atoms, coverage audit, no proof steps
recognize: strategy=claim_extraction
claim: C1 = a,b in Real
claim: C2 = (a-b)^2 >= 0
claim: C3 = (a-b)^2 = a^2-2ab+b^2
claim: C4 = a^2+b^2 >= 2ab
check: claims cover givens and target without proving them yet
answer: claims extracted
```

Traced against `_claim_schema_check`: ≥2 claims, unique IDs, `=` bodies nonempty,
"claims cover" check line present → VERIFIED. **Gate**: the check only *runs* when
`str(problem.stage) == "18.1"` (formal_state.py:39) — add `"24.2"` to that gate
(1 line). Without it the trace is C0/C1 only.

#### 24.6 — Disjunction Cases (CERTIFIES-TODAY, **C3**, proof_graph + branch cert)

Q: *"Prove by exhaustive parity cases that n(n+1) is even for every integer n."*

```text
given: preconditions={P0}; P0: n integer; target=n(n+1) mod 2 == 0
goal: assemble the parity case split into the target
signals: exhaustive residue cases, one checked leaf per case
recognize: proof_leaf=declared; family=disjunction_case_split
claim: P0 integer parameter is declared
branch: n mod 2 in {0,1}
case: n==0 mod 2 -> n(n+1)==0*1==0 mod 2
case: n==1 mod 2 -> n(n+1)==1*2==0 mod 2
lemma: L_cases parity residues cover every integer and each case closes the target
depends_on: L_cases <- {P0}
branch_exhaustive: modulus=2; residues={0,1}
verified_by: L_cases <- branch_exhaustive:modulus=2,residues={0,1}
assemble: target <- {L_cases}
check: deps={L_cases}; branches_exhaustive=single
answer: proof leaf assembled
```

Traced: `recognize: proof_leaf=declared` sets strategy_key=proof_assembly →
assembly rules: `assemble` cites all lemma ids ✓; branch + branch_exhaustive ✓;
residues {0,1} cover mod 2 ✓ (both validator and `proof_graph._branch_certificate_errors`
recompute this); `check: deps={L_cases}` == assembled ✓; graph acyclic, P0
declared via `claim:` ✓; every assembled leaf carries a self-contained certificate
→ **C3_PROOF_ASSEMBLY today, zero new code.** Case arithmetic recomputed:
0·1≡0, 1·2≡0 mod 2. (Honesty note: the branch certificate independently verifies
*coverage*, not the per-case product arithmetic — that is trace-shape content.
Same status as production 18.16/30.9.)

#### 24.7 — ∀-intro (C2 today via normalize; ND content NEW)

Q: *"Introduce the universal binder of ∀n:Int, n² ≥ 0 and exhibit the resulting open goal."*

```text
given: statement="forall n:Int, n^2>=0"; domain=Int
goal: introduce the universal variable and leave one open goal on a fresh symbol
signals: eigenvariable freshness, scope audit, no witness leakage
recognize: strategy=givens_goal_normalization
normalize: vars={n0:Int}; hypotheses={}; target=T1
claim: T1 = n0^2 >= 0
legal_transform: forall_intro binder=n; eigenvariable=n0; fresh={n0}
check: nd_scope eigenvariable=n0; fresh_in=statement; open_goals={T1}
check: nd_close T1 by=square_nonneg; open_goals={}
answer: forall introduced
```

`normalize:` line VERIFIES today (empty hypotheses set parses to `()`, which is
accepted) → C2. The `nd_scope`/`nd_close` lines are NEW-OP `formal_nd_schema`
(Appendix A.4): freshness = eigenvariable does not occur in the statement string;
goal-stack = every id spawned in `open_goals={...}` is later closed exactly once
and the final `open_goals={}` is present. Until that lands, ND content is
UNVERIFIED (schema-checked only by trace shape).

#### 24.11 — Lemma + Precondition Discharge (CERTIFIES-TODAY, C2, theorem_preconditions)

Q: *"Invoke two-variable AM-GM on a=4, b=9 with its preconditions discharged."*

```text
given: preconditions={P0}; a=4, b=9; a>=0, b>=0; target=a+b>=2*sqrt(ab)
goal: invoke the two-variable AM-GM lemma with preconditions discharged
signals: named lemma, precondition ledger, exact witness arithmetic
recognize: strategy=theorem_recognition_mixed
claim: P0 nonnegative operands are declared
precondition_check: id=PC1 theorem=am_gm_two_vars required={nonneg_a,nonneg_b} known={nonneg_a,nonneg_b}
apply_theorem: theorem=am_gm_two_vars check=PC1
derive_property: equation=4+9=13; 2*sqrt(36)=12; 13>=12
check: final am_gm_holds=true
answer: lemma applied
```

Traced against `theorem_preconditions._precondition_checks`: required−known=∅ →
VERIFIED → **C2 today** (oracle is not stage-gated). Validator: `apply_theorem`
preceded by `precondition_check` ✓. Arithmetic: 4+9=13, 2√36=12, 13≥12 ✓.

#### 24.14 — Micro-Proof Assembly (CERTIFIES-TODAY, **C3**, two certified leaves)

Q: *"Prove 6 divides n(n+1)(n+2) for every integer n by assembling a parity leaf and a mod-3 leaf."*

```text
given: preconditions={P0}; P0: n integer; target=6 | n(n+1)(n+2)
goal: assemble parity and mod-3 case leaves into the divisibility target
signals: two exhaustive residue leaves, coprime moduli glued at assembly
recognize: proof_leaf=declared; family=micro_proof_assembly
claim: P0 integer parameter is declared
branch: n mod 2 in {0,1}
case: n==0 mod 2 -> 2 | n
case: n==1 mod 2 -> 2 | n+1
lemma: L_two parity residues force an even factor
depends_on: L_two <- {P0}
branch_exhaustive: modulus=2; residues={0,1}
verified_by: L_two <- branch_exhaustive:modulus=2,residues={0,1}
branch: n mod 3 in {0,1,2}
case: n==0 mod 3 -> 3 | n
case: n==1 mod 3 -> 3 | n+2
case: n==2 mod 3 -> 3 | n+1
lemma: L_three mod-3 residues force a factor divisible by 3
depends_on: L_three <- {P0}
branch_exhaustive: modulus=3; residues={0,1,2}
verified_by: L_three <- branch_exhaustive:modulus=3,residues={0,1,2}
assemble: target <- {L_two,L_three}
check: deps={L_two,L_three}; branches_exhaustive=single
answer: proof leaves assembled
```

Both leaves carry self-contained branch certificates that `proof_graph` recomputes
(coverage of mod 2 and mod 3) → **C3 today.** The gcd(2,3)=1 gluing inference is
the assembly step itself (assemblies do not need their own certificate — only
assembled leaves do; matches production 30.5 three-leaf pattern). Case arithmetic
recomputed for all five residues.

---

## 6. Stage 25 — REFUTE (contradiction / refutation)

### 6.1 Substage table

| ID | Name | One-line | C-level | Cert oracle | New? |
|---|---|---|---|---|---|
| 25.1 | Proof of Negation, Decidable ⊥ | assume H, one derivation, decidable clash, discharge to ¬H | C3 | branch cert + `formal_contradiction_type` | today (C3) + NEW (tag) |
| 25.2 | Ex Falso / LNC | from H and ¬H, any target follows; explicit LNC line | C2 | `formal_contradiction_type` + dep schema | NEW (tag) |
| 25.3 | Classical by_contra + ¬¬-discharge | positive goal via negated assumption, typed classical_raa | C3 | branch cert + tag | today (C3) + NEW (tag) |
| 25.4 | Quantifier Negation Normal Form | ¬∀→∃¬ / ¬∃→∀¬ rewriting as normalize atoms | C2 | formal_state normalize | **today** |
| 25.5 | Refute Universal by Witness (foldes 57.6) | one witness, exact evaluation, explicit factor | C2 | `formal_refutation_witness` | NEW-OP (port 57.6) |
| 25.6 | Incompatible Congruences | CRT-refutation: two congruences with no common solution | C2/C3 | `nt_crt_pair` + z3 `crt_compatibility` solver leaf | **today** |
| 25.7 | Parity Contradiction | odd=even clash from exhaustive parity table | C3 | branch cert | **today** |
| 25.8 | Residue Impossibility mod 3/4 | x²≡3 mod 4 etc.; full square-residue table recomputed | **C3** | `nt_quadratic_residue_contradiction` | **today** |
| 25.9 | Residue Impossibility mod 8/9 | x²≡7 mod 8, x²≡5 mod 9; same oracle, bigger tables | **C3** | `nt_quadratic_residue_contradiction` | **today** |
| 25.10 | Pigeonhole as Contradiction | n+1 objects, n boxes, assumed injective → ⊥ | C2 | combinatorics pigeonhole checks | GATE-EXT |
| 25.11 | Minimal Counterexample | least element of nonempty counterexample set + smaller witness → ⊥ | C2→C3 | shared wf surface (`nt_descent_measure_decrease` today; `descent_wf` for C3) | today (C2) |
| 25.12 | Extremal Contradiction | extremal choice contradicted by a strictly better witness | C2→C3 | shared wf surface | today (C2) |
| 25.13 | Coprime Descent Contradiction | x²=3y², gcd(x,y)=1 → 3|x ∧ 3|y → ⊥ | C2 | `nt_symbolic_descent` (problem_type=coprime_descent) | **today** |
| 25.14 | Euclid Infinitude of Primes | N=p₁⋯p_k+1 leaves remainder 1 by each p_i | C2 | `nt_euclid_witness` | NEW-OP |
| 25.15 | Mixed Multi-Hypothesis Refutation | two contradiction leaves assembled | **C3** | proof_graph + QR/branch certs | **today** |

### 6.2 Example traces

#### 25.8 — Residue impossibility mod 4 (CERTIFIES-TODAY, **C3** — flagship, 30.9 pattern)

Q: *"Show no integer x satisfies x² ≡ 3 (mod 4), by assembling the contradiction from checked residue leaves."*

```text
given: preconditions={P0,H}; P0: x integer; H: x^2==3 mod 4
goal: assemble the contradiction from checked residue leaves
signals: assumption, exhaustive cases, residue refutation
recognize: proof_leaf=declared; family=quadratic_residue_contradiction
claim: P0 integer square branch assumption is typed
claim: H assumed false branch is declared
branch: x mod 4 in {0,1,2,3}
lemma: L_cases residue classes modulo 4 cover every integer
depends_on: L_cases <- {P0}
branch_exhaustive: modulus=4; residues={0,1,2,3}
verified_by: L_cases <- branch_exhaustive:modulus=4,residues={0,1,2,3}
lemma: L_qr assumption H is refuted by the square-residue table
depends_on: L_qr <- {H,L_cases}
check: expected_refutation=quadratic_residue; mode=assumption_to_contradiction; modulus=4; target=3; residues={0,1}
check: contradiction_type=proof_of_negation; discharges=H
verified_by: L_qr <- nt_quadratic_residue_contradiction
assemble: contradiction <- {L_cases,L_qr}
check: deps={L_cases,L_qr}; branches_exhaustive=single
answer: contradiction assembled
```

Traced end-to-end: `_check_quadratic_residue_contradiction` recomputes
`sorted({v² mod 4}) = [0,1]` == claimed residues ✓, target residue 3 ∉ table ✓ →
VERIFIED, and binds the leaf via `_matching_lemma_leaf(("square-residue","refuted"))`
matching the L_qr lemma text → `certifies_leaf=L_qr` detail → `proof_graph`
external binding succeeds; L_cases carries a self-contained branch cert → **C3
today.** The `contradiction_type` line is inert until Appendix A.3 lands
(verified: it contains no `deps={` / `branches_exhaustive={` and parses as a plain
`check:` line). Mod-8 variant: `modulus=8; target=7; residues={0,1,4}`; mod-9:
`modulus=9; target=5; residues={0,1,4,7}` (both tables recomputed).

#### 25.3 — Classical RAA, typed (CERTIFIES-TODAY at C3; tag NEW)

Q: *"Prove that if n² is even then n is even, by contradiction on the parity of n."*

```text
given: preconditions={P0,G}; P0: n integer; G: n^2==0 mod 2; target=n==0 mod 2
goal: prove the target by classical contradiction on its negation
signals: negated-target assumption, parity square table, double-negation discharge
recognize: proof_leaf=declared; family=classical_raa
claim: P0 integer parameter is typed
claim: G even-square hypothesis is declared
claim: H_neg assume n==1 mod 2, the negation of the target
branch: n mod 2 in {0,1}
case: n==0 mod 2 -> n^2==0 mod 2, consistent with G
case: n==1 mod 2 -> n^2==1 mod 2, contradicting G
lemma: L_sq the assumed odd branch forces n^2==1 mod 2 against G
depends_on: L_sq <- {H_neg,G}
branch_exhaustive: modulus=2; residues={0,1}
verified_by: L_sq <- branch_exhaustive:modulus=2,residues={0,1}
check: contradiction_type=classical_raa; assumes=H_neg; contradicts=G; discharge=double_negation
conclude: target follows from not(not(target)) by raa_discharge
assemble: target <- {L_sq}
check: deps={L_sq}; branches_exhaustive=single
answer: n==0 mod 2 by contradiction
```

All ids (P0, G, H_neg) declared via `claim:` before being referenced in
`depends_on:` (required by both validator and proof_graph — an earlier draft
without `claim: G ...` would REFUTE with "unknown ids [G]"). Branch cert →
**C3 today**; case arithmetic recomputed (0²≡0, 1²≡1 mod 2). Pedagogical note
embedded in the family: over decidable atoms RAA is constructively eliminable —
that is exactly why 25.3 lives on decidable domains, so the *tag* is the learning
target, and the Lean backend (29.x) can lower each tag differently.

#### 25.5 — Refute Universal by Witness (NEW-OP; C1 today, C2 with `formal_refutation_witness`)

Q: *"Refute: n² + n + 41 is prime for every natural n."* (Euler polynomial; n=40 fails.)

```text
given: statement="forall n:Nat, n^2+n+41 prime"; domain=Nat
goal: refute the universal claim by exhibiting one composite value
signals: witness instantiation, exact arithmetic, factor certificate
recognize: strategy=contradiction_skeleton
claim: S1 = forall n in Nat, prime(n^2+n+41)
construct: witness n=40
compute: 40^2+40+41=1681
compute: 1681=41*41
prove_leaf: L_wit refutation_witness poly=n^2+n+41; witness=40; value=1681; factor=41
check: witness_refutes value=1681; factor=41; cofactor=41; factor_gt_1=true; factor_lt_value=true
answer: refuted by n=40
```

Arithmetic recomputed: 1600+40+41=1681=41². **UNVERIFIED against any existing
oracle** — today this reaches C0 (valid trace) / C1 only. Appendix A.5 specifies
`formal_refutation_witness` (direct port of 57.6's `formal_typed_counterexample`
payload logic onto this trace surface): recompute value=poly(witness), verify
factor·cofactor=value with 1<factor<value → composite → the universal is refuted.

#### 25.11 — Minimal Counterexample (shared wf surface; C2 today, C3 after `descent_wf`)

Q: *"Prove every integer n ≥ 2 has a prime factor, using a least counterexample."*
(Concrete descent instance audited: 91 = 7·13, so a counterexample at 91 yields a
strictly smaller one at 7.)

```text
given: preconditions={P0}; P0: S = {n : n>=2, n has no prime factor}; assume S nonempty; target=S empty
goal: derive a contradiction from a least element of S
signals: well-ordering, least element, strictly smaller witness
recognize: strategy=infinite_descent
claim: P0 counterexample set and its order are typed
claim: H_min m is the least element of S by well-ordering of Nat
lemma: L_split m>=2 with no prime factor forces m=a*b with 1<a<m
depends_on: L_split <- {H_min}
descent_step: parent=m; child=a; mu=value; measure_before=91; measure_after=7; instance=91=7*13
check: wf mu=value; codomain=Nat; strict_decrease=true
lemma: L_desc a<m lies outside S, so a has a prime factor p, and p | m
depends_on: L_desc <- {L_split,P0}
check: contradiction_type=proof_of_negation; discharges=H_min
conclude: S is empty, every n>=2 has a prime factor
answer: every n>=2 has a prime factor
```

Traced: the `descent_step:` line fires `_check_descent_measure_decrease`
(number_theory.py:1183 requires only the prefix + both measure fields) → recomputes
0 ≤ 7 < 91 → VERIFIED → **C2 today.** Honest gaps, both closed by NEW-OP
`descent_wf` (Appendix A.1): (a) nothing today recomputes that 91=7·13 or that
mu(parent)=91 — the measures are self-reported; (b) the check emits no
`certifies_leaf`, so this cannot close a C3 assembly leaf yet.

#### 25.13 — Coprime Descent Contradiction (CERTIFIES-TODAY, C2, `nt_symbolic_descent`)

Q: *"Show x² = 3y² has no positive integer solutions with gcd(x,y)=1."*
(Generator must set `problem_type="coprime_descent"` — the oracle path is
problem-type-gated.)

```text
given: x,y positive integers; gcd(x,y)=1; x^2=3y^2
goal: derive a contradiction from the primitive solution
signals: prime divisibility forcing, coprimality clash
recognize: strategy=infinite_descent
claim: H_sol assume a primitive positive solution (x,y)
descent_step: 3|x^2 forces 3|x; x=3z gives 3z^2=y^2 forces 3|y
check: 3|x and 3|y contradict gcd(x,y)=1
check: contradiction_type=proof_of_negation; discharges=H_sol
answer: no positive integer solutions
```

Traced against `_descent_checks` symbolic branch: given matches `x^2=([2-9]\d*)y^2`
with coefficient 3 (prime ✓), descent text contains `3|x` and `3|y` ✓,
`gcd(x,y)=1` in given ✓, answer exactly `no positive integer solutions` ✓ →
`nt_symbolic_descent` VERIFIED → C2. (The even-descent variant x²=2y² with
"x=2z forces y even" is the 26.10 worked Fermat descent — kept there to avoid
duplicating the family.)

---

## 7. Stage 26 — DESCENT (descent / infinite processes)

### 7.1 Substage table

| ID | Name | One-line | C-level | Cert oracle | New? |
|---|---|---|---|---|---|
| 26.1 | Well-Ordering & Least Element | least element of an explicit finite set, recomputed | C2 | `least_element` | NEW-OP (tiny) |
| 26.2 | Weak Induction Skeleton (folds 57.3) | base recomputed + one concrete step instance audited | C2 | `formal_induction_skeleton` | NEW-OP (port 57.3) |
| 26.3 | Strong Induction Skeleton | IH = all k<n; otherwise as 26.2 | C2 | same | NEW-OP |
| 26.4 | Structural Induction | binary strings / trees; base + constructor step | C2 | same (structural variant) | NEW-OP |
| 26.5 | Monovariant Termination | strictly decreasing Nat measure along a concrete run | C2 | `nt_descent_measure_decrease` (per step) | **today** |
| 26.6 | Invariant Impossibility | conserved quantity differs between start and target | C2 | `invariant_preserved` | NEW-OP |
| 26.7 | Extremal Principle | extremal choice + strictly better witness = wf clash | C2 | shared wf surface | **today** (C2) |
| 26.8 | Minimal Counterexample Construction | build the smaller counterexample explicitly | C2→C3 | shared wf + `descent_wf` | today (C2) |
| 26.9 | Infinite Descent, wf-Explicit | full obligation: mu, codomain, strict decrease | C2→C3 | shared wf + `descent_wf` | today (C2) |
| 26.10 | Fermat Descent Worked (x²=2y²) | parity forcing + halving descent | C2 | `nt_symbolic_descent` (even_descent) | **today** |
| 26.11 | Vieta Formulas Atom | sum/product of integer roots recomputed | C2 | `nt_vieta_integral_roots` (`jump:` surface) | **today** (surface-match) |
| 26.12 | Vieta Jumping: Root Flip | fix one variable, flip the root, land on smaller pair | C2 | `nt_vieta_smaller_root` + wf measure | **today** (surface-match) |
| 26.13 | Vieta Jumping: Extremal Minimality | minimal pair assumption + flip = wf contradiction | C2→C3 | wf surface + vieta gates | today (C2) |
| 26.14 | Composite Descent + Invariant Capstone | assembly: branch leaf + wf leaf + invariant leaf | C3 (after A.1/A.6) | proof_graph + descent_wf + invariant_preserved | NEW-OP deps |

### 7.2 Example traces

#### 26.2 — Weak Induction Skeleton (NEW-OP; base + instance recomputed)

Q: *"Certify the induction skeleton for 1+2+⋯+n = n(n+1)/2, n ≥ 1."*

```text
given: statement="forall n>=1, S(n)=n(n+1)/2"; S(1)=1; domain=Nat
goal: certify base case and induction step skeleton for the summation formula
signals: base recomputed, hypothesis named, step target aligned, one instance audited
recognize: family=weak_induction; route=base_then_step
claim: B1 base case S(1)=1 equals 1*2/2
claim: IH induction hypothesis S(k)=k(k+1)/2 for fixed k>=1
claim: ST step target S(k+1)=(k+1)(k+2)/2
rewrite: S(k+1)=S(k)+(k+1)
substitute: S(k+1)=k(k+1)/2+(k+1)
factor: S(k+1)=(k+1)(k/2+1)=(k+1)(k+2)/2
prove_leaf: L_ind induction_skeleton base=1; base_lhs=1; base_rhs=1; instance_k=4; step_lhs=15; step_rhs=15
check: induction base=1; base_lhs=1; base_rhs=1; instance_k=4; S4=10; S5=15; step_lhs=15; step_rhs=15
answer: induction skeleton certified
```

Arithmetic recomputed: base 1·2/2=1 ✓; instance S(4)=10, S(4)+5=15=5·6/2 ✓; the
factor line algebra checks: k(k+1)/2+(k+1)=(k+1)(k+2)/2 ✓. **UNVERIFIED against
any existing trace-surface oracle** — the payload op `formal_induction_skeleton`
exists only in `rounded_closure` (stage-gated 41-57). Appendix A.7 ports it:
recompute base equality and the concrete step instance; check `covers_from=base`.
Validator notes: `factor:` requires a recognize line (present); `route=` supplies
the semantic payload (no strategy key needed).

#### 26.5 — Monovariant Termination (CERTIFIES-TODAY, C2 — every step checked)

Q: *"Repeatedly subtract the largest proper divisor: 12 → 6 → 3 → 2 → 1. Certify termination."*
(Run recomputed: lpd(12)=6, lpd(6)=3, lpd(3)=1, lpd(2)=1.)

```text
given: move n -> n - lpd(n), lpd = largest proper divisor; start=12; halt when n=1
goal: certify termination of the run by a strictly decreasing Nat measure
signals: monovariant, strict decrease at every move, well-ordered codomain
recognize: strategy=invariant_strategy
claim: M0 measure mu(n)=n maps states into Nat
descent_step: parent=12; child=6; mu=value; measure_before=12; measure_after=6
descent_step: parent=6; child=3; mu=value; measure_before=6; measure_after=3
descent_step: parent=3; child=2; mu=value; measure_before=3; measure_after=2
descent_step: parent=2; child=1; mu=value; measure_before=2; measure_after=1
check: wf mu=value; codomain=Nat; strict_decrease=true
check: halt state n=1 reached in 4 moves
answer: terminates in 4 moves
```

Each `descent_step:` line independently fires `_check_descent_measure_decrease`
→ four VERIFIED strict-decrease checks **today** → C2. What is NOT verified today
(honest): that 6 really is the largest proper divisor of 12 (the *move legality*)
— `descent_wf`'s move-audit extension (A.1) or a per-domain op would close it.

#### 26.9 — Infinite Descent, wf-Explicit (the shared-primitive showcase)

Q: *"√2 is irrational: from a positive solution of x² = 2y², produce a strictly smaller one."*
(Instance: the *hypothetical* (6,4)→(4,3) pair-shape is NOT usable — x²=2y² has no
integer instances, so instance-style measures would be fabricated. The wf surface
here stays symbolic and the cert path is `nt_symbolic_descent`; the *numeric* wf
leaf is exercised where instances exist, e.g. 25.11/26.5/26.12.)

```text
given: x,y positive integers; x^2=2y^2
goal: show no positive solution exists by infinite descent
signals: parity forcing, halving descent, no least positive solution
recognize: strategy=infinite_descent
claim: H_sol assume a positive solution with least x by well-ordering
descent_step: x^2 even forces x even; x=2z forces y even; y^2=2z^2
descent_step: (y,z) is a positive solution with y<x
check: wf mu=x; codomain=Nat; strict_decrease=true
check: contradiction_type=proof_of_negation; discharges=H_sol
answer: no positive integer solutions
```

Traced against `_descent_checks` even_descent branch (generator sets
`problem_type="even_descent"`): coefficient 2 ✓, "x=2z forces y even" ✓, answer
exact ✓ → `nt_symbolic_descent` VERIFIED → **C2 today.** Design point this trace
teaches: when no concrete instance can exist (that's the whole theorem), the wf
obligation is discharged symbolically by a domain oracle, not by instance audit —
the `check: wf` line still names mu and codomain so the surface is uniform.

#### 26.12 — Vieta Jumping: Root Flip (math fully recomputed; C2)

Q: *"For (a²+b²)/(ab+1)=k with (a,b)=(8,2), k=4: flip the root in a and land on a smaller pair."*
Recomputed: (64+4)/(16+1)=68/17=4 ✓; quadratic in a: a²−(kb)a+(b²−k)=a²−8a+0;
roots 8 and 0; flip a'=kb−a=0; new pair (2,0): (4+0)/(0+1)=4 ✓; measure a+b: 10→2 ✓.

```text
given: (a^2+b^2)/(a*b+1)=k; a=8, b=2, k=4
goal: flip the quadratic root in a and land on a strictly smaller valid pair
signals: fixed k, quadratic in one variable, root flip, measure drop
recognize: strategy=vieta_jumping
claim: P0 pair (8,2) satisfies the equation with k=4
derive_property: equation=a^2-8a+0=0 in a, from k*b=8 and b^2-k=0
jump: roots 8 and 0; flip to a'=k*b-a=0; new pair (2,0)
verify_solution: (2^2+0^2)/(2*0+1)=4=k
descent_step: parent=(8,2); child=(2,0); mu=sum; measure_before=10; measure_after=2
check: wf mu=sum; codomain=Nat; strict_decrease=true
answer: (2,0) with measure 10->2
```

The `descent_step:` measure check VERIFIES **today** → C2. The `jump:` line
targets `nt_vieta_smaller_root` (number_theory.py:316) — reuse is *likely* but the
parser's given-regex must be matched during generator implementation; until then
that specific binding is **UNVERIFIED** (the measure path alone already carries
C2). 26.13 wraps this same trace in an `H_min` minimality claim + contradiction
typing to complete the classical Vieta-jumping argument.

#### 26.6 — Invariant Impossibility (NEW-OP; counts recomputed)

Q: *"An 8×8 board with two opposite corners removed cannot be tiled by dominoes."*
(Counts recomputed: 62 cells = 31 dominoes; colors 30 black / 32 white; each
domino covers exactly one of each.)

```text
given: board=8x8 minus opposite corners; cells=62; black=30; white=32; move=place one domino
goal: show no perfect domino tiling exists
signals: conserved color balance per move, unequal endpoint counts
recognize: strategy=invariant_strategy
claim: I0 invariant phi = black_covered - white_covered changes by 0 per domino
invariant: phi(empty)=0; phi(full tiling)=30-32=-2
check: invariant phi start=0; per_move_delta=0; required_end=-2; reachable=false
check: contradiction_type=proof_of_negation; discharges=assumed_tiling
answer: no tiling exists
```

**UNVERIFIED today** (C0/C1). Appendix A.6 specifies `invariant_preserved`:
verifier recomputes per-move delta over the declared move set, start value, and
target value; refutes if `start + k·delta == target` is solvable when the trace
claims unreachable (and vice versa). For the domino family the recompute is:
delta=0, start=0, target=−2 ⇒ unreachable ✓. (Note `assumed_tiling` here is prose-y;
in generator form it must be a declared `claim:` atom id — kept as `H_til` in the
final grammar.)

---

## 8. Stage 27 — GEO (geometry predicates)

Design law for the whole stage (Section 3.4): the synthetic predicate chain is the
trace; coordinates appear only in the `given:` binding and inside the b64 payload
certificate. Every predicate use carries its nondegeneracy precondition through
the `theorem_preconditions` ledger — which certifies **today** on any stage.

### 8.1 Substage table

| ID | Name | One-line | C-level | Cert path | New? |
|---|---|---|---|---|---|
| 27.1 | Object Declaration + Nondegeneracy Ledger | distinct points, noncollinear triples, valid circle radii as preconditions | C2 | theorem_preconditions | **today** |
| 27.2 | Incidence: on_line / between / midpoint / foot | membership + midpoint predicates with coordinate certificate | C2 | verified_goal `det_zero`,`midpoint_num`,`dot_zero` | GATE-EXT |
| 27.3 | Parallel / Perpendicular | direction-vector predicates; parallel via det_zero on {O, d1, d2} | C2 | verified_goal `det_zero`,`dot_zero` | GATE-EXT |
| 27.4 | Directed Angle Arithmetic mod π | (A±B) mod 180 leaves | C2 | `geometry_directed_angle` | **today** |
| 27.5 | Directed-Angle Concyclicity Criterion | dang(CA,CB)=dang(DA,DB) ⇔ concyclic | C2 | `directed_angle_eq` + `concyclic_det` | NEW-OP |
| 27.6 | Inscribed / Central / Tangent-Chord | angle relations on one circle; opposite-angle sum certifies today | C2 | `geometry_cyclic_angle_relation` + angle arithmetic | today (partial) |
| 27.7 | Cyclic Quad + Ptolemy | equal-power and Ptolemy identities on integer configs | C2 | verified_goal payload (distance2/square/sum) | GATE-EXT |
| 27.8 | Power of a Point | PA·PB=PC·PD secant products | C2 | `geometry_cyclic_predicate` | **today** |
| 27.9 | Stewart / Median Identities | b²m+c²n = a(d²+mn) on integer cevian configs | C2 | verified_goal `eq`/`sum`/`distance2` | GATE-EXT |
| 27.10 | Ceva / Menelaus (signed) | product of signed ratios = ±1 | C2 | `ratio_product_one` | NEW-OP |
| 27.11 | Spiral Similarity / Homothety | center + integer ratio images | C2 | `geometry_spiral_similarity`,`geometry_homothety_scale` | today (surface-match) |
| 27.12 | Inversion / Radical Axis | image radius R²/(2d), pole-polar | C2/C3 | `geometry_inversion_formula` | **today** (30.10 pattern) |
| 27.13 | Harmonic / Cross-Ratio | (A,B;C,D)=−1 on parameterized collinear quadruples | C2 | `cross_ratio_eq` | NEW-OP |
| 27.14 | Tangency | line-circle and circle-circle tangency, exact integer criterion | C2 | `tangent_line_circle` | NEW-OP |
| 27.15 | Full Configuration + Nondegeneracy Audit | synthetic chain, precondition ledger, payload certificate, assembly | **C3** | proof_graph + payload + preconditions | GATE-EXT |

### 8.2 Example traces

#### 27.4 — Directed Angle Arithmetic (CERTIFIES-TODAY, C2 — exact oracle surface)

Q: *"Directed angles mod 180°: angle(l,m)=34°, angle(n,p)=73°. Compute dang x = angle(l,m)+angle(n,p)."*

```text
given: angle(l,m)=34°, angle(n,p)=73°
goal: compute the directed angle x=(angle(l,m)+angle(n,p)) mod 180
signals: directed angles compose additively modulo 180
recognize: strategy=theorem_recognition_mixed
derive_property: equation=x=(34°+73°) mod 180
check: final directed_angle(x)=107°
answer: 107
```

Traced against `_directed_angle_check` (geometry.py:281): given/derive/final
regexes all match this exact surface; recomputes (34+73) mod 180 = 107; answer
parses to Fraction(107) == expected → VERIFIED → **C2 today.** (This is the
directed-angle *arithmetic* primitive; the *predicate* form is 27.5.)

#### 27.2 — Incidence + Midpoint with payload certificate (GATE-EXT; payload precomputed)

Q: *"A=(0,0), B=(4,6), C=(2,3). Certify collinear(A,B,C) and midpoint(A,B)=C."*
(Recomputed: det=(4)(3)−(6)(2)=0 ✓; A+B=(4,6)=2C ✓.)

```text
given: A=(0,0), B=(4,6), C=(2,3)
goal: certify collinear(A,B,C) and midpoint(A,B)=C
signals: incidence predicates closed by one coordinate certificate leaf
recognize: strategy=geometry_leaf_verification
claim: P0 integer coordinates are declared
prove_leaf: L_inc verified_goal family=incidence_midpoint
check: verified_goal data=b64:eyJjaGVja19pZCI6InZlcmlmaWVkX2dlb21ldHJ5X3ByZWRpY2F0ZXMiLCJmYW1pbHkiOiJpbmNpZGVuY2VfbWlkcG9pbnQiLCJzdWJzdGFnZSI6IjI3LjIiLCJhbnN3ZXIiOiJtaWRwb2ludChBLEIpPUMgYW5kIGNvbGxpbmVhcihBLEIsQykiLCJjZXJ0aWZpZXNfbGVhZiI6IkxfaW5jIiwic3VyZmFjZSI6IkE9KDAsMCksIEI9KDQsNiksIEM9KDIsMykiLCJjaGVja3MiOlt7Im9wIjoiZGV0X3plcm8iLCJhIjpbMCwwXSwiYiI6WzQsNl0sImMiOlsyLDNdLCJleHBlY3RlZCI6dHJ1ZX0seyJvcCI6Im1pZHBvaW50X251bSIsImEiOlswLDBdLCJiIjpbNCw2XSwibWlkcG9pbnRfbnVtIjpbNCw2XSwiZXhwZWN0ZWQiOnRydWV9XX0=
verified_by: L_inc <- verified_geometry_predicates
answer: midpoint(A,B)=C and collinear(A,B,C)
```

The payload decodes to (generated + verified with the oracle's own `_verify_check`
logic in this session):

```json
{"check_id":"verified_geometry_predicates","family":"incidence_midpoint","substage":"27.2",
 "answer":"midpoint(A,B)=C and collinear(A,B,C)","certifies_leaf":"L_inc",
 "surface":"A=(0,0), B=(4,6), C=(2,3)",
 "checks":[{"op":"det_zero","a":[0,0],"b":[4,6],"c":[2,3],"expected":true},
           {"op":"midpoint_num","a":[0,0],"b":[4,6],"midpoint_num":[4,6],"expected":true}]}
```

Both ops (`det_zero`, `midpoint_num`) exist in `verified_goal._verify_check`
**today**; answer/surface/leaf bindings satisfy `_payload_errors`. What blocks it:
the oracle's stage gate `58 <= root <= 62` and `_CHECK_IDS` — **GATE-EXT**: add
`27: "verified_geometry_predicates"` and widen the gate. No other code.

#### 27.8 — Power of a Point converse (CERTIFIES-TODAY, C2 — exact oracle surface)

Q: *"Secants from P meet a circle so that PA=4, PB=9, PC=6, PD=6. Conclude cyclic(A,B,C,D)."*

```text
given: P outside the circle; PA=4, PB=9, PC=6, PD=6
goal: cyclic(A,B,C,D)
signals: equal secant products, converse power of a point
recognize: strategy=theorem_recognition_mixed
precondition_check: id=PC1 theorem=power_point_converse required={distinct_points,rays_through_P} known={distinct_points,rays_through_P}
apply_theorem: theorem=power_point_converse check=PC1
derive_property: equation=4*9=6*6
check: final cyclic(A,B,C,D)
answer: cyclic(A,B,C,D)
```

Traced against `_cyclic_power_check` (geometry.py): trigger `goal: cyclic(A,B,C,D)`
✓; given regex `PA=..., PB=..., PC=..., PD=...` ✓; derive regex products 36=36
recomputed ✓; `check: final cyclic(A,B,C,D)` ✓; answer exact ✓ → VERIFIED → **C2
today.** The precondition ledger additionally VERIFIES via theorem_preconditions
(required ⊆ known) — two independent oracle checks on one trace.

#### 27.7 — Ptolemy on an integer cyclic quad (GATE-EXT; payload precomputed)

Q: *"Rectangle A=(0,0), B=(6,0), C=(6,8), D=(0,8) is cyclic. Certify Ptolemy: AC·BD = AB·CD + BC·DA."*
(All recomputed: AB²=36, BC²=64, CD²=36, DA²=64, AC²=BD²=100; lengths 6,8,6,8,10,10;
10·10 = 6·6 + 8·8 = 100.)

```text
given: A=(0,0), B=(6,0), C=(6,8), D=(0,8); rectangle, hence cyclic
goal: certify ptolemy(ABCD): AC*BD=AB*CD+BC*DA
signals: integer side and diagonal lengths, one certificate leaf
recognize: strategy=geometry_leaf_verification
claim: P0 integer coordinates and cyclic witness are declared
precondition_check: id=PC1 theorem=ptolemy required={cyclic,nondegenerate} known={cyclic,nondegenerate}
apply_theorem: theorem=ptolemy check=PC1
derive_property: equation=10*10=6*6+8*8
prove_leaf: L_ptol verified_goal family=cyclic_ptolemy
check: verified_goal data=b64:eyJjaGVja19pZCI6InZlcmlmaWVkX2dlb21ldHJ5X3ByZWRpY2F0ZXMiLCJmYW1pbHkiOiJjeWNsaWNfcHRvbGVteSIsInN1YnN0YWdlIjoiMjcuNyIsImFuc3dlciI6IkFDKkJEPUFCKkNEK0JDKkRBPTEwMCIsImNlcnRpZmllc19sZWFmIjoiTF9wdG9sIiwic3VyZmFjZSI6IkE9KDAsMCksIEI9KDYsMCksIEM9KDYsOCksIEQ9KDAsOCkiLCJjaGVja3MiOlt7Im9wIjoiZGlzdGFuY2UyIiwiYSI6WzAsMF0sImIiOls2LDBdLCJlcXVhbHMiOjM2fSx7Im9wIjoiZGlzdGFuY2UyIiwiYSI6WzYsMF0sImIiOls2LDhdLCJlcXVhbHMiOjY0fSx7Im9wIjoiZGlzdGFuY2UyIiwiYSI6WzYsOF0sImIiOlswLDhdLCJlcXVhbHMiOjM2fSx7Im9wIjoiZGlzdGFuY2UyIiwiYSI6WzAsOF0sImIiOlswLDBdLCJlcXVhbHMiOjY0fSx7Im9wIjoiZGlzdGFuY2UyIiwiYSI6WzAsMF0sImIiOls2LDhdLCJlcXVhbHMiOjEwMH0seyJvcCI6ImRpc3RhbmNlMiIsImEiOls2LDBdLCJiIjpbMCw4XSwiZXF1YWxzIjoxMDB9LHsib3AiOiJzcXVhcmUiLCJ2YWx1ZSI6MTAsImVxdWFscyI6MTAwfSx7Im9wIjoic3F1YXJlIiwidmFsdWUiOjYsImVxdWFscyI6MzZ9LHsib3AiOiJzcXVhcmUiLCJ2YWx1ZSI6OCwiZXF1YWxzIjo2NH0seyJvcCI6InN1bSIsInZhbHVlcyI6WzM2LDY0XSwiZXF1YWxzIjoxMDB9XX0=
verified_by: L_ptol <- verified_geometry_predicates
answer: AC*BD=AB*CD+BC*DA=100
```

Ten payload checks, all existing ops (`distance2` ×6, `square` ×3, `sum`),
mechanically verified this session. Honest annotation: this certifies Ptolemy *on
integer-length configurations* (the `square` ops pin lengths 6/8/10 to the
squared distances, the `sum` op closes 100=36+64). Irrational-length quads need
either squared-form Ptolemy variants or the `concyclic_det` route — do not
generate non-Pythagorean configs into this family.

#### 27.12 — Inversion image (CERTIFIES-TODAY pattern, C3 — 30.10 template, new numbers)

Q: *"Under inversion(O, R=8), a line l with dist(O,l)=2 (O ∉ l) maps to a circle. Assemble the construction witness and give its radius."*
(Recomputed: R²/(2d)=64/4=16.)

```text
given: inversion(O,R=8), line l with dist(O,l)=2
goal: assemble the construction witness before the existence claim
signals: excluded-center precondition and numeric witness are explicit
recognize: proof_leaf=declared; family=inversion_construction
claim: P0 inversion line satisfies the non-incidence precondition
precondition_check: O notin line(l)
lemma: L_construct inversion image radius is R^2/(2d)
depends_on: L_construct <- {P0}
derive_property: equation=R^2/(2d)=16
verified_by: L_construct <- geometry_inversion_formula
assemble: target <- {L_construct}
check: final image_radius=16
check: deps={L_construct}; branches_exhaustive=single
answer: 16
```

This is the production 30.10 shape verbatim with recomputed numbers (radius 8,
distance 2 → 16). The generator/oracle pair already round-trips this surface in
production, so I rate it CERTIFIES-TODAY; residual risk: I read the oracle's
circle-branch parser in full but the line-branch parser only partially
(geometry.py:1300-1337) — flagged for implementation-time surface match.

#### 27.15 — Full configuration + nondegeneracy audit (capstone; GATE-EXT, C3)

Q: *"A=(0,0), B=(6,0), C=(6,8), D=(0,8), P=(3,4). Chain: rectangle ⇒ cyclic; diagonals meet at P; certify the equal-power leaf and assemble, auditing every nondegeneracy."*
(Recomputed: P=(3,4) is the diagonal intersection; PA²=PB²=PC²=PD²=25, so
PA·PB=PC·PD=25.)

```text
given: A=(0,0), B=(6,0), C=(6,8), D=(0,8); P=(3,4) on both diagonals
goal: assemble cyclic(A,B,C,D) with equal diagonal powers at P
signals: synthetic chain with one coordinate certificate leaf and a full precondition ledger
recognize: proof_leaf=declared; family=geometry_configuration_audit
claim: P0 integer configuration and distinctness ledger are declared
precondition_check: id=PC1 theorem=power_point_converse required={distinct_points,nondegenerate,P_on_both_chords} known={distinct_points,nondegenerate,P_on_both_chords}
apply_theorem: theorem=power_point_converse check=PC1
derive_property: equation=5*5=5*5
lemma: L_pow equal chord products at P certify the cyclic predicate
depends_on: L_pow <- {P0}
check: verified_goal data=b64:<payload: distance2(P,A)=25, distance2(P,B)=25, distance2(P,C)=25, distance2(P,D)=25, square(5)=25, eq(25,25); check_id=verified_geometry_predicates; certifies_leaf=L_pow; substage=27.15>
verified_by: L_pow <- verified_geometry_predicates
assemble: target <- {L_pow}
check: deps={L_pow}; branches_exhaustive=single
answer: cyclic(A,B,C,D)
```

C3 path traced: structural assembly (claim/lemma + assemble) + the payload check
id `verified_geometry_predicates` verifying with `certifies_leaf=L_pow` detail →
`proof_graph` external binding → **C3 once the verified_goal gate-ext lands.**
The payload here is shown schematically (`<payload: ...>`); the generator emits
real b64 exactly as in 27.2/27.7 (mechanism demonstrated there). Nondegeneracy is
carried in the ledger, which certifies today.

---

## Appendix A — New surfaces / ops: exact grammar + verifier recompute specs

Everything here is honestly NEW verifier code. No existing oracle performs these
recomputes. Grammar uses only existing DSL prefixes (no `STRATEGY_DSL_PREFIXES`
changes needed anywhere in this design).

### A.1 `descent_wf` (shared wf primitive — REFUTE 25.11/25.12, DESCENT 26.5-26.14)

Surface (all existing prefixes):
```text
prove_leaf: L_WF descent_wf mu=<sum|value|max|first>; codomain=Nat
descent_step: parent=(a1,...,ak); child=(b1,...,bk); mu=<name>; measure_before=N; measure_after=M
check: wf mu=<name>; codomain=Nat; strict_decrease=true
```
Verifier recompute (extend `number_theory.py` `_descent_checks` or a new
`descent.py` oracle):
1. For each `descent_step:` with parenthesized integer states: parse parent/child
   tuples; evaluate mu (`value`=single component, `sum`=Σ components, `max`,
   `first`); REFUTE unless `mu(parent)==measure_before` and `mu(child)==measure_after`.
2. Existing logic retained: `0 <= M < N` (Nat codomain + strict decrease).
3. If a `check: wf` line is present, REFUTE unless every `descent_step:` in the
   trace passed (1)+(2) — the wf line is a claim over the whole chain.
4. Emit `certifies_leaf=<L_WF>` in check details when a
   `prove_leaf: <ID> descent_wf` line exists — this is the one-line change that
   unlocks C3 leaf binding in `proof_graph`.
Symbolic escape hatch: when states are non-numeric (26.9/26.10), skip (1) and the
existing `nt_symbolic_descent` problem-type paths own the certificate.

### A.2 Geometry ops (added to `verified_goal._verify_check`; GATE-EXT prerequisite: widen stage gate + `_CHECK_IDS[27]="verified_geometry_predicates"`)

- **`concyclic_det`** — fields `a,b,c,d`: 2D int points. Recompute the 4×4 integer
  determinant with rows `[x²+y², x, y, 1]`. `expected:true` ⇔ det==0 (concyclic or
  collinear); pair with a `det_zero` check `expected:false` on any three of the
  points to exclude the collinear degeneracy.
- **`directed_angle_eq`** — fields `u1,v1,u2,v2`: int direction vectors (or point
  pairs `p,q` per line; verifier takes differences). Let `cross(u,v)=u_x v_y−u_y v_x`,
  `dot(u,v)=u_x v_x+u_y v_y`. REFUTE any zero direction vector. Equality mod π ⇔
  `cross(u1,v1)*dot(u2,v2) == cross(u2,v2)*dot(u1,v1)` (tan equality; covers the
  90° case: both dots zero ⇒ both sides 0 ⇒ equal). Exact integers, no floats.
- **`tangent_line_circle`** — fields `p,q` (line through two int points), `center`,
  `radius2`. Tangency ⇔ `cross(q−p, center−p)² == radius2 * |q−p|²` (squared
  distance from center to line equals r², cleared of denominators). REFUTE p==q.
- **`ratio_product_one`** — fields `ratios=[[n1,d1],...]`, `sign` ∈ {1,-1}.
  REFUTE any d_i==0. Verify `Π n_i == sign * Π d_i` (Ceva: sign=+1; Menelaus:
  sign=−1 with signed ratios).
- **`cross_ratio_eq`** — fields `t=[t1,t2,t3,t4]` (int parameters of four distinct
  collinear points along an int direction), `equals=[p,q]` target rational.
  Recompute `(t1−t3)(t2−t4)*q == (t1−t4)(t2−t3)*p`; REFUTE repeated parameters or
  zero q-denominator cases. Harmonic: `equals=[-1,1]`.
- **`similar_orientation`** — fields `a,b,c,a2,b2,c2` int points. Direct
  similarity over ℤ[i]: with z(P)=x+iy, verify
  `(b−a)·(c2−a2) == (c−a)·(b2−a2)` as Gaussian-integer products (both real and
  imaginary parts equal). Orientation-reversing variant conjugates the primed
  differences (`op` flag `reflect:true`).

### A.3 `formal_contradiction_type` (formal_state extension — ATOMS 24.9, REFUTE all)

Surface: exactly one
`check: contradiction_type=proof_of_negation; discharges=<ID>` **or**
`check: contradiction_type=classical_raa; assumes=<ID>; contradicts=<ID>; discharge=double_negation`.
Recompute/verify: (a) every referenced ID is a declared `claim:` atom;
(b) `classical_raa` ⇒ a `conclude:` line containing `by raa_discharge` exists and
the assumed claim's text contains `assume` + a negation marker (`not(`, `==1 mod 2`
style complement is allowed only when the goal states the complementary residue);
(c) `proof_of_negation` ⇒ no `raa_discharge` line anywhere;
(d) REFUTE two typing lines or an unknown type value. Levels: schema-only → contributes
to C2 alongside other verified checks; never sufficient alone.

### A.4 `formal_nd_schema` (formal_state extension — ATOMS 24.5/24.7/24.9/24.13)

Surfaces: `legal_transform: forall_intro binder=<v>; eigenvariable=<v0>; fresh={v0}` /
`legal_transform: exists_elim witness_var=<v0>; from=<H>` /
`check: nd_scope eigenvariable=<v0>; fresh_in=statement; open_goals={...}` /
`check: nd_close <G> by=<reason>; open_goals={...}`.
Verify: (a) eigenvariable token does not occur in the `given: statement="..."`
string; (b) goal-stack discipline — the multiset of goals opened (target of
`normalize:` + every id added in an `open_goals={...}` grow) equals the multiset
closed via `nd_close`, and the lexically last `open_goals={}` is empty; (c) each
`nd_close` id was previously open; (d) no `answer:` before the empty stack. Pure
bookkeeping over atom ids — ~80 LOC.

### A.5 `formal_refutation_witness` (REFUTE 25.5; ATOMS 24.8 sibling `formal_witness_check`)

Surface: `prove_leaf: <ID> refutation_witness poly=<template>; witness=<int>; value=<int>; factor=<int>`
+ `check: witness_refutes value=<int>; factor=<int>; cofactor=<int>; factor_gt_1=true; factor_lt_value=true`.
Verify: evaluate the poly template (supported grammar: integer-coefficient
polynomials in one variable, parsed from `n^k` terms) at witness; REFUTE unless it
equals `value`, `factor*cofactor==value`, `1<factor<value`. For predicate kinds
other than `prime` (port of 57.6): `less_than=k` (witness `>= k` refutes),
`divisible_by=d` (`value % d != 0` refutes), `even`/`positive` analogous. Existential
sibling (`formal_witness_check`, 24.8): same evaluation, but VERIFY the predicate
*holds* at the witness. Emit `certifies_leaf=<ID>`.

### A.6 `invariant_preserved` (DESCENT 26.6)

Surface: `claim: I0 invariant phi = <expr> changes by <delta> per move` +
`check: invariant phi start=<int>; per_move_delta=<int>; required_end=<int>; reachable=<bool>`.
Verify: `reachable` recomputed as ∃k≥0: `start + k*delta == required_end`
(delta==0 ⇒ reachable ⇔ start==required_end; else divisibility + sign check).
REFUTE on mismatch with the claimed flag. Domain families (domino coloring, coin
flips, chip games) precompute start/delta/end in the generator; the oracle checks
the arithmetic reachability claim exactly. Emit `certifies_leaf` when a
`prove_leaf: <ID> invariant_leaf ...` line exists.

### A.7 `formal_induction_skeleton` (DESCENT 26.2-26.4; port of rounded_closure 57.3)

Surface: `prove_leaf: L_ind induction_skeleton base=<b>; base_lhs=<int>; base_rhs=<int>; instance_k=<k>; step_lhs=<int>; step_rhs=<int>` +
matching `check: induction ...` line.
Verify (for the closed-form families the generator emits — summation, product,
divisibility): recompute base_lhs/base_rhs from the family formula at n=b (must be
equal), recompute the concrete step instance at k (S(k)+increment == closed form
at k+1), REFUTE if `instance_k < base`. Strong variant: `ih=all_below` flag;
structural variant: `constructors={...}` must partition the declared structure
(reuses `partition` op logic). Honest scope note: this certifies the *skeleton
plus one audited instance*, not the general step — the general step is what Lean
certifies at 29.5 (`lean_theorem_skeleton`); that division of labor is the design.

### A.8 `nt_euclid_witness` (REFUTE 25.14)

Surface: `construct: N=p1*...*pk+1=<int>` + `check: euclid_witness primes={p1,...,pk}; N=<int>; remainders={1,...,1}`.
Verify: recompute Π primes + 1 == N; every listed p is prime (trial division —
lists are ≤6 small primes by construction); `N % p == 1` for each. The conclusion
line ("some prime outside the list divides N") is trace content; the certified
part is the witness arithmetic. Emit `certifies_leaf`.

### A.9 `least_element` (DESCENT 26.1)

Surface: `check: least_element set={a1,...,ak}; least=<m>`.
Verify: m ∈ set and m ≤ every element. Trivial (~15 LOC) but converts 26.1 from
C1 to C2 and gives well-ordering an executable anchor before it is used
symbolically in 25.11/26.9.

### A.10 Gate extensions (exact edits, for costing — DESIGN ONLY, not applied)

1. `formal_state.py:39` — `if str(problem.stage) in {"18.1","24.2"} and ...`
2. `formal_state.py:41` — `if str(problem.stage) in {"18.2","24.3","24.13"} and ...`
3. `verified_goal.py:22-28` — add `27: "verified_geometry_predicates"`; line 38
   gate → `58 <= root <= 62 or root == 27`.
4. `certifier.py:314` `_requires_proof_assembly_level` — root set
   `{"22","24","30","40"}` → add the final chosen ids for the band's capstones
   (recommended: all of 24-28).
5. `policy.py` — `"25"–"28": C2_PROOF_LEAF` entries (24 exists).
6. Combinatorics pigeonhole checks (25.10): widen the substage dispatch map that
   currently binds `_deep_extremal_*` to `"15.18"/"20.12"` to accept the new ids.

---

## Open Decisions for the maintainer

1. **Renumbering vs zero-churn ordering** (Section 2.4). I recommend the renumber
   (atoms=24 … assembly=28) — the band reads correctly forever after — but if
   checkpoint/review-shard replay against `24.x` semantics matters, the run-config
   reorder gives the same pedagogy with zero stage-id churn. Everything in this
   doc survives either choice; only A.10 items 1-3 need the final ids.
2. **Stage 57: fold-and-retire vs keep-as-review** (Section 2.3). I recommend
   fold-and-retire; the payload recompute logic is the implementation donor for
   A.5/A.7 either way.
3. **`_requires_proof_assembly_level` scope**: add all of 24-28, or only the
   capstone substages (24.6/24.14, 25.8/25.15, 26.14, 27.15)? I recommend
   root-level adds — structural detection already prevents escalating non-assembly
   traces, matching how 22/24 behave today.
4. **Ptolemy family constraint** (27.7): accept the integer-length restriction, or
   invest in a squared-form Ptolemy op for irrational configs?
5. **Contradiction-tag placement**: keep as `check:` lines (my choice — zero
   validator changes, inert until the checker lands), or promote to a dedicated
   DSL prefix (`contradiction_type:`) that the formatter tokenizes distinctly?
6. **Whether 27 should also emit `formal_artifact:` hash-pinned certificates**
   (29-style) for complex/barycentric backends, or keep those entirely inside 29.

---

## Honest Self-Assessment

**EXECUTED-VERIFIED (ran through the real certifier this session; achieved
exactly the claimed level — see 4.1):** 24.1 (C2), 24.6 (C3), 24.11 (C2), 24.14
(C3), 25.3 (C3 — including the inert contradiction-type line), 25.8 (C3), 25.11
(C2), 25.13 (C2), 26.5 (C2), 26.9 (C2), 27.4 (C2), 27.8 (C2), plus the 24.2
gate-closed/gate-open pair (C0 / C2), which empirically proves the GATE-EXT
finding.

**Verified by construction but not executed:** 27.2 and 27.7 payloads — every op
in them exists and the payload checks were run through the same logic the oracle
uses, but the end-to-end certify() call is blocked by the 58-62 stage gate the
design asks to widen, so the full-pipeline result is *predicted*, not observed.
27.12 is the production 30.10 template with recomputed numbers; I read the
oracle's line-image parser only partially, so it is template-verified rather than
executed.

**Speculative until NEW-OP code lands (explicitly designed as such):** 24.7's ND
content, 24.8, 25.5, 25.14, 26.2, 26.6, 27.5, 27.10, 27.13, 27.14, and all C3
claims that route through `descent_wf` leaf binding (25.11/26.8/26.9/26.13/26.14).

**Surface-match risks flagged:** `nt_vieta_smaller_root` given-regex (26.12),
spiral-similarity/homothety surfaces (27.11) — cert paths exist but I did not
fully read those parsers; implementation must copy their production surfaces.

**Not covered:** structural-induction trace example (26.4 — table + A.7 spec
only), 25.10 pigeonhole trace (combinatorics parser internals unread), Stewart
trace (27.9 — instance verified: 13·2+13·2 = 4·(9+4) = 52, but no full trace
written), law of sines (dropped: not exactly certifiable over ℤ; Stewart/Ptolemy
cover the metric-identity slot), barycentric/complex backend examples beyond the
ℤ[i] spec in A.2, and any Lean-side lowering beyond the notes in A.3/A.7 (that is
29's job). I also did not run any generator or training code — this is a paper
design, verified against parser source, not against executed oracles.
