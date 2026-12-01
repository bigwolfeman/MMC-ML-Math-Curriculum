# Stages 71-84 Breadth Tail — Implementation-Readiness Plan (Colon-DSL, Unified)

Date: 2026-07-10 (rev 2 — reflects the maintainer's dialect-unification mandate: the post-IMO ledger
dialect is RETIRED; the whole curriculum unifies on the colon-form production DSL. This reverses
the 2026-07-07 "keep the ledger" decision and supersedes rev 1 of this plan.)

Scope: the 14 spec'd-but-unbuilt breadth stages (71 Real Analysis I … 84 Broad Proof &
Verification Capstone), designed to build-readiness in the **production colon DSL**, plus the
**63-70 migration sub-project** (§5) that the unification implies. Stages 22-30/57 and 25-28
belong to a separate agent — not touched here.

Sources read and reconciled:
- `Ai-notes/07-07-2026/Post-IMO-Fighter-Build/IMMENSE-BREADTH-STAGE-SPEC.md` (spec, L235-521 for 71-84)
- `Ai-notes/07-07-2026/Post-IMO-Fighter-Build/TRACE-EXAMPLES.md` (audited math; 71-84 = L2840-6499 — now a **translation source**, not a surface standard)
- `Ai-notes/07-07-2026/Post-IMO-Fighter-Build/AUDIT-REPORT.md` (§9b/9c applied fixes; §10 dialect ground truth)
- `src/olympiad_data/certification/certifier.py`, `levels.py`, `policy.py`, `oracles/{__init__,verified_goal,proof_graph}.py`, `formal_artifacts.py`
- `src/olympiad_data/traces/{strategy,computational}.py`
- `src/olympiad_data/generators/verified_goal.py` (58-62 — the direct implementation template)
- live 63-70 generators (all 7 modules, §5) and `curriculum/stages.py` (MAX_STAGE=70, tuples L7117-7199)

---

## 0. Ground truth (verified, read this first)

**(a) The live 63-70 are NOT the spec's 63-70.** Module reality: 63 radian geometry, 64
projective/curved geometry, 65-66 optimization foundations/convexity, 67 constrained optimization
(Lagrange/KKT/LP), 68 combinatorial optimization, 69 ML optimization, 70 sequential optimization
(Bellman/minimax). The spec's 63-70 (probability models, stats mechanics, LA III/IV, groups/rings
depth) were never built under those numbers. 71-84 are free (MAX_STAGE=70); the unbuilt spec
content is a prerequisite hole addressed in §6/D5.

**(b) Live 63-70 do not certify — confirmed per-module.** All seven modules emit
`$bare-equation$` compute traces (e.g. `_step("90°=π/2")`, `_step("E=sum−π")` in
`curved_geometry_bridge.py:124-128`) with **zero** `check:`/`verified_by:`/`given:` lines
(grep-verified: 0 hits in all 7 files). They route through
`is_computational_certification_stage` (`traces/computational.py:72`), and `certifier.py:109`
**skips all domain oracles + formal artifacts in computational mode**. Their policy level is C1
(`policy.py:106-113`), achieved via `_symbolic_answer_check` comparing `problem.answer` to
`problem.symbolic_answer` — which the generators set to the same string
(`foundations_convex.py:68`). **Live 63-70 "C1" is self-attestation.** Migration scope in §5.

**(c) Stages 58-62 are the working template.** They emit the colon envelope + a
`check: verified_goal data=b64:<payload>` leaf certificate; the oracle
(`oracles/verified_goal.py`) recomputes the payload exactly and fail-closed → true C2, and the 62
assembly pattern (`prove_leaf:/lemma:/depends_on:/assemble:` + `_proof_assembly` problem_type) →
C3 through `oracles/proof_graph.py`. **71-84 reuse this machinery verbatim; no new trace mode and
no new certificate mechanism are needed** — the rev-1 "ledger certificate mechanism" dissolves.

**(d) No-Theater status of the source traces.** The TRACE-EXAMPLES.md 71-84 traces are
math-audited but written in the retired ledger dialect, carry no certificate, and would fail
`verify_strategy_trace` (every line must use a closed colon prefix; `given:`/`goal:` mandatory —
`traces/strategy.py:216-222`). They **do not certify as written**. This plan ports their math
into colon-DSL traces (source line cited, math recomputed — all recomputes run in
python/fractions 2026-07-10, marked [MECH]). Every target trace here is designed against the real
validator+oracle contract cited in §1; none has been executed end-to-end because the 71-84
generators do not exist yet — such traces are marked **UNVERIFIED against oracle** where the
contract relies on §3's new ops.

---

## 1. The trace contract: colon envelope + bare-symbolic compute body

### 1.1 Boundary rule (per the maintainer's mandate)

- **Colon DSL governs proof/certification structure**: the envelope and the leaf certificates.
- **Pure computation stays bare-symbolic** inside the envelope, carried on the single existing
  fixed slot `compute:` (already in `STRATEGY_DSL_PREFIXES`, `traces/strategy.py:56`). One
  prefix, no per-line proof scaffolding — `compute: E=sum−π`, not
  `derive_property: excess_formula …`.
- Elementary compute stages (2-17) are out of scope entirely.

### 1.2 The standard envelope (exactly what the validator requires)

`verify_strategy_trace` (`traces/strategy.py:176-268`) demands: every line starts with a closed
DSL prefix; `given:` and `goal:` present; at least one of
`recognize:/strategy:/legal_transform:`; at least one `check:`; ordered prefixes
given→goal→signals→recognize→strategy respected; `case:` requires a `check:`; the
recognize/strategy/legal_transform line must carry a semantic payload (any nonempty
`legal_transform:` payload passes — `strategy.py:316-320`). The 58-62 envelope satisfies all of
this. Target shape for every 63-84 leaf trace:

```
given: family=<family>; <surface>
goal: certify <substage title>
signals: exact finite data are exposed for independent recomputation
case: <family>/<case_name>
legal_transform: verified_goal finite_leaf declared
compute: <bare symbolic line 1>
…
compute: <bare symbolic line k>
claim: P0 structured finite data are declared
prove_leaf: L_x verified_goal family=<family>
check: verified_goal data=b64:<urlsafe-b64 of canonical JSON payload>
verified_by: L_x <- <per-stage check_id>
answer: <symbolic verdict atom>
```

Assemblies (C3) append the 62 block before `answer:`:

```
lemma: L_x exact verified leaf is recomputable          (per leaf)
depends_on: L_x <- {P0}                                  (or real leaf→leaf edges)
assemble: target <- {L_1,…,L_n}
check: deps={L_1,…,L_n}; branches_exhaustive=single
```

and their problem_type ends in `_proof_assembly` (this is what escalates *required* level to C3
via `certifier.py:314-329`, whose structural gate needs the `lemma:`+`depends_on:`+`assemble:`
lines — all present).

### 1.3 Why this certifies through the existing pipeline (contract chain, all code paths read)

- 71-84 are in no special-mode stage set → `verify_strategy_trace` runs by default
  (`certifier.py:76-86`) → **C0**. *No new trace verifier is needed.*
- `_numeric_answer_check`/`_symbolic_answer_check` → **C1** (kept as surface parity; the
  *independent* answer check is the payload's `answer` binding).
- Non-computational mode → `run_domain_oracles` + `validate_formal_artifacts` run
  (`certifier.py:109-118`). The verified_goal oracle recomputes the payload →
  `achieved_level=C2`; `min_level` at `certifier.py:113` returns the *stricter/higher* level
  (`levels.py:63-70`) → **C2**. Required oracle change: extend `_CHECK_IDS` and replace the
  `58 <= root <= 62` gate with dict membership (§4.3); payload binding rules (answer, substage,
  check_id, uppercase `certifies_leaf`, `surface` substring of question+trace, nonempty checks,
  fail-closed refutation) reused untouched (`oracles/verified_goal.py:128-161`).
- Assemblies: proof_graph promotes *achieved* to C3 when every assembled leaf's
  `verified_by: L <- <check_id>` resolves to a VERIFIED external check binding
  `certifies_leaf=L` — exactly what the verified_goal oracle emits
  (`verified_goal.py:96-101` ↔ `proof_graph.py:447-459`); ordering already correct
  (`oracles/__init__.py:141-158`). `branch_exhaustive:modulus=…,residues={…}` leaf certificates
  are also supported (`proof_graph.py:221-233`) — used by 84.5.
- 84.8: `formal_artifact:` reference lines → `validate_formal_artifacts` → **C4** when a pinned
  kernel-checked artifact verifies; unverified artifacts record but never certify (fail-closed).
- Generator guidance (semantic foot-gun checkers, `strategy.py:344-357`): traces that surface
  `f is odd`, `given: … vertices=…degree=…`, CRT systems, valuations, `branch_exhaustive:`,
  `equality_attainable:`, or theorem-precondition lines get those invariants checked — 71-84
  generators must respect them (they are allies, not obstacles: 84.5's residue exhaustion is
  *checked* by `_check_branch_exhaustive`).

### 1.4 Payload exemplar (worked, real encoding)

71.2 (explicit-N limit witness) payload JSON:

```json
{"family":"verified_analysis_71_2","case":"standard","substage":"71.2",
 "answer":"N=474","certifies_leaf":"L_ana",
 "check_id":"verified_analysis_sequences_exact",
 "surface":"a_n=(5n-2)/(2n+3), L=5/2, eps=1/100, N=474",
 "checks":[{"op":"limit_witness_linear_frac","p":5,"q":-2,"r":2,"s":3,
            "L_num":5,"L_den":2,"eps_num":1,"eps_den":100,"N":474}]}
```

serialized via the existing `_payload` helper (`generators/verified_goal.py:37-39`,
`json.dumps(sort_keys=True,separators=(",",":"))` + urlsafe-b64). Real encoding (computed):

```
check: verified_goal data=b64:eyJhbnN3ZXIiOiJOPTQ3NCIsImNhc2UiOiJzdGFuZGFyZCIsImNlcnRpZmllc19sZWFmIjoiTF9hbmEiLCJjaGVja19pZCI6InZlcmlmaWVkX2FuYWx5c2lzX3NlcXVlbmNlc19leGFjdCIsImNoZWNrcyI6W3siTF9kZW4iOjIsIkxfbnVtIjo1LCJOIjo0NzQsImVwc19kZW4iOjEwMCwiZXBzX251bSI6MSwib3AiOiJsaW1pdF93aXRuZXNzX2xpbmVhcl9mcmFjIiwicCI6NSwicSI6LTIsInIiOjIsInMiOjN9XSwiZmFtaWx5IjoidmVyaWZpZWRfYW5hbHlzaXNfNzFfMiIsInN1YnN0YWdlIjoiNzEuMiIsInN1cmZhY2UiOiJhX249KDVuLTIpLygybiszKSwgTD01LzIsIGVwcz0xLzEwMCwgTj00NzQifQ==
```

In §2/§5 examples I write `data=b64:{JSON…}` with the JSON spelled out; generators always emit
the real encoding. The `surface` lives in the `given:` line (58-62 put it there too), so
question templates spin freely.

### 1.5 Training-surface SNR (b64 blob)

Production 58-62 train on the full blob (no formatter stripping exists — grep-verified in
`core/formatter.py`). Certification runs on `Problem.steps` before formatting, so a
format-time rewrite `data=b64:<blob>` → `data=certified` cannot break certification and would
buy real SNR across 58-84. → Open Decision D2 (recommended: strip).

---

## 1a. Per-stage summary table

Build cost: S = thin ops over existing patterns (≤1 day/stage incl. generator); M = new op
family with real recompute logic (1-2 days); L = recompute-design work (2-4 days).

| Stage | Domain | Cert backend | New verified_goal ops (§3) | Target C | Cost |
|---|---|---|---|---|---|
| 71 Real Analysis I | sequences/series | verified_goal | limit_witness_linear_frac, monotone_diff_frac, bound_pair, squeeze_witness, cauchy_tail_witness, subseq_limits_distinct, series_gate, telescope_partial_sum, alt_series_bound, radius_geometric | C2 (71.10 C3) | M |
| 72 Real Analysis II | functions/topology-lite | verified_goal | eps_delta_linear, eps_delta_local_quadratic, limit_vs_value, sup_inf_attain, interval_compact_gate, ivt_bracket, evt_gate, riemann_sum | C2 (72.10 C3) | M |
| 73 Complex I | complex methods | verified_goal | gaussian_rat_arith, cmod2, demoivre_pow, roots_of_unity, complex_circle_line, conj_pair_gate, mobius_eval | C2 (73.8 C3) | M |
| 74 Discrete/Algorithms I | graphs/DP/recurrences | verified_goal | induction_affine_recurrence, bfs_frontiers, topo_order, dijkstra_table, mst_weight, dp_table_1d, dp_table_2d, char_root_recurrence, bigO_witness | C2 (74.10 C3) | M |
| 75 Automata/Logic | DFA/NFA/CNF | verified_goal | dfa_run, nfa_subset_step, regex_lite_accept, grammar_anbn, circuit_eval, cnf_model, cnf_unsat_enum, resolution_step | C2 (75.8 C3) | M |
| 76 ODE/Dynamics lite | ODEs/recurrences | verified_goal | ode_exp_poly_check, ode_linear_ic, affine_recurrence_solution, stability_1d, eigen_stability_gate, matrix_power_2x2, logistic_closed_form | C2 (76.8 C3) | L |
| 77 Numerical | rounding/iteration | verified_goal | round_half_up, error_propagation_first_order, bisection_bracket, newton_root_step, quadrature_trap_mid, finite_difference, condition_number_rel, abs_diff_lt | C2 (77.8 C3) | S/M |
| 78 Info/Learning lite | entropy/ML | verified_goal | entropy_dyadic, cross_entropy_dyadic, kl_support_gate, mi_table_dyadic, likelihood_compare, bias_variance_mse, regularized_risk_argmin, brier_calibration, vc_interval_shatter | C2 (78.9 C3) | M |
| 79 Modeling/Dimensional | units/scale | verified_goal | dim_vector_check, unit_product, scale_power_law, balance_eval, sensitivity_percent, model_fit_inverse_square | C2 (79.8 C3) | S |
| 80 Measure/Prob bridge | measure lite | verified_goal | finite_additivity, simple_integral, cdf_survival, poly_density_normalize, affine_change_of_var, total_expectation | C2 (80.8 C3) | S/M |
| 81 Topology lite | spaces/maps | verified_goal | metric_axioms_table, ball_membership, subspace_separation, finite_subcover_gate, preimage_open_gate, open_set_count_invariant | C2 (81.8 C3) | S |
| 82 Category lite | finite maps | verified_goal | finite_compose_eq, diagram_commute_table, functor_preserves_composite, naturality_table, quotient_factor_gate, product_pairing | C2 (82.8 C3) | S |
| 83 Synthesis II | cross-domain | verified_goal + proof_graph | cov_matrix_psd, eig_2x2_rational, rayleigh_max, normal_equations_2x2 (+ mod/handoff_eq/burnside/partition reuse) | C3 (all substages assemble ≥2 leaves) | M |
| 84 Proof capstone | proof graphs | proof_graph + verified_goal + formal_artifact | hypothesis_ledger_bind, induction_certificate, exhaustive_residue_cases, ext_euclid_witness (+ mod/eq reuse) | C3 (84.8: C2 + C4 when artifact pinned) | M/L |

One backend spine for all 14 (verified_goal → proof_graph → formal_artifact); no new oracle
*module*, no new trace mode — only op additions (§3) and generators.

---

## 2. Per-stage plans

Per substage: `id | name | one-line | C | cert | new primitive`. Cert legend: VG = verified_goal
leaf (C2); PG = + assembly block (C3); FA = formal_artifact. Example traces show `Problem.steps`
contents (the `<|k|>` tokens are formatter output). All ported math recomputed [MECH]
2026-07-10; ledger source line cited. All examples **UNVERIFIED against oracle** until §3 ops +
generators exist; envelope structure is verified against `verify_strategy_trace`'s rules by
inspection of every rule listed in §1.2.

### Stage 71 — Real Analysis I: Sequences and Limits

Source math: TRACE-EXAMPLES L2840-3153 (audited clean).

| id | name | one-line | C | cert | new primitive |
|---|---|---|---|---|---|
| 71.1 | Monotonicity and Boundedness | difference-quotient monotone witness + bound pair | C2 | VG | monotone_diff_frac, bound_pair |
| 71.2 | Explicit N Witnesses | exact N for rational-limit epsilon; false-limit reject | C2 | VG | limit_witness_linear_frac |
| 71.3 | Squeeze Witness Atoms | N from the larger error bound; non-squeezing reject | C2 | VG | squeeze_witness |
| 71.4 | Subsequences and Divergence | even/odd subsequential limits; amplitude→0 reject | C2 | VG | subseq_limits_distinct |
| 71.5 | Cauchy Witness Atoms | tail-pair bound N; non-Cauchy concrete pair | C2 | VG | cauchy_tail_witness |
| 71.6 | Limsup/Liminf Windows | finite tail-window sup/inf | C2 | VG | (subseq_limits_distinct reuse) |
| 71.7 | Series Gates | geometric/p-series/comparison accept+reject | C2 | VG | series_gate |
| 71.8 | Alternating Error Bound | c_{N+1} bound; non-vanishing-magnitude reject | C2 | VG | alt_series_bound |
| 71.9 | Power Series Radius | geometric-ratio radius + endpoint split | C2 | VG | radius_geometric |
| 71.10 | Sequence/Series Assembly | monotone+witness+telescope multi-leaf | C3 | VG+PG | telescope_partial_sum |

On-ramp (audit §2 #19): 71.2's `standard` family includes a definition-unpack compute line
(`compute: def: forall n>=N, |a_n-L|<eps`) so the witness grammar is not cold.

**Full worked example — 71.2** (ported from ledger L2877-2892; [MECH]:
|(5n−2)/(2n+3)−5/2| = 19/(4n+6); 19/1902 < 1/100 at N=474, fails at 473):

```
given: family=verified_analysis_71_2; a_n=(5n-2)/(2n+3), L=5/2, eps=1/100, N=474
goal: certify explicit N limit witness
signals: exact finite data are exposed for independent recomputation
case: verified_analysis_71_2/standard
legal_transform: verified_goal finite_leaf declared
compute: |(5n-2)/(2n+3)-5/2|
compute: |10n-4-10n-15|/(4n+6)=19/(4n+6)
compute: 19/(4n+6)<1/100
compute: 1900<4n+6
compute: n>473.5
compute: N=474
claim: P0 structured finite data are declared
prove_leaf: L_ana verified_goal family=verified_analysis_71_2
check: verified_goal data=b64:{…payload of §1.4…}
verified_by: L_ana <- verified_analysis_sequences_exact
answer: N=474
```

**Assembly example — 71.10** (C3; ported from L3132-3152; [MECH]: a₁=3/2, telescope
S_N=1−1/(N+1), tail ≤ 1/(N+1) < 1/20 at N=20): compute body carries the audited math
(`compute: a_n=2-1/(n+1)`, `compute: a_{n+1}-a_n=1/((n+1)(n+2))>0`, `compute: S_N=1-1/(N+1)`,
…), then:

```
claim: P0 structured finite data are declared
prove_leaf: L_mono verified_goal family=verified_analysis_71_1
prove_leaf: L_tel verified_goal family=verified_analysis_71_7
check: verified_goal data=b64:{…,"certifies_leaf":"L_mono",
  "checks":[{"op":"monotone_diff_frac","num_poly":[1],"den_roots_shift":[1,2],"direction":"increasing"},
            {"op":"limit_witness_linear_frac","p":2,"q":1,"r":1,"s":1,"L_num":2,"L_den":1,"eps_num":1,"eps_den":50,"N":50}]}
check: verified_goal data=b64:{…,"certifies_leaf":"L_tel",
  "checks":[{"op":"telescope_partial_sum","N":20,"sum_num":20,"sum_den":21,"limit_num":1,"limit_den":1,
             "tail_bound_num":1,"tail_bound_den":21,"eps_num":1,"eps_den":20}]}
verified_by: L_mono <- verified_analysis_sequences_exact
verified_by: L_tel <- verified_analysis_sequences_exact
lemma: L_mono exact verified leaf is recomputable
lemma: L_tel exact verified leaf is recomputable
depends_on: L_mono <- {P0}
depends_on: L_tel <- {P0}
assemble: target <- {L_mono,L_tel}
check: deps={L_mono,L_tel}; branches_exhaustive=single
answer: a_n->2 N=50; sum=1 tail_N=20
```

problem_type: `analysis_seq_71_10_proof_assembly`. Confidence: high — Fraction arithmetic only.

### Stage 72 — Real Analysis II: Functions and Topology-lite

Source math: L3154-3492 (audit "safe first" tier).

| id | name | one-line | C | cert | new primitive |
|---|---|---|---|---|---|
| 72.1 | Epsilon-Delta Witnesses | linear exact delta; quadratic local-gate delta | C2 | VG | eps_delta_linear, eps_delta_local_quadratic |
| 72.2 | Continuity Classification | removable vs jump via limit-vs-value | C2 | VG | limit_vs_value |
| 72.3 | Sup/Inf and Attainment | endpoint membership decides attainment | C2 | VG | sup_inf_attain |
| 72.4 | Intervals and Compactness | closed+bounded gate; open-endpoint reject | C2 | VG | interval_compact_gate |
| 72.5 | IVT Gates | continuity + sign bracket; precondition reject | C2 | VG | ivt_bracket |
| 72.6 | EVT Gates | compact+continuous → attained extrema; reject | C2 | VG | evt_gate |
| 72.7 | Uniform Continuity | base-point-free delta; 1/x reject pair | C2 | VG | (eps_delta_linear reuse) |
| 72.8 | Differentiable ⇒ Continuous | product-of-limits; \|x\| converse reject | C2 | VG | (limit_vs_value reuse) |
| 72.9 | Riemann Sums | exact partition arithmetic + refinement | C2 | VG | riemann_sum |
| 72.10 | Analysis Assembly | compact+EVT+candidates+IVT multi-leaf | C3 | VG+PG | — |

**Example — 72.3** (ported from L3226-3242, [MECH] trivial). Compute body:
`compute: S=[1/3,2)` / `compute: 1/3 in S; 2 notin S` / `compute: s in S => 1/3<=s<2` /
`compute: inf S=1/3; sup S=2` / `compute: inf_attained=true; sup_attained=false`; payload check:

```
{"op":"sup_inf_attain","lo_num":1,"lo_den":3,"hi_num":2,"hi_den":1,
 "lo_closed":true,"hi_closed":false,"inf_attained":true,"sup_attained":false}
```

answer: `inf=1/3 attained; sup=2 not attained`. (Flag-style content like
`inf_attained=true` survives inside `compute:` payloads — the *prefix grammar* is unified;
symbolic flag atoms inside compute lines are just math surface.)

Reject branches (72.5/72.6 precondition failures, ported L3312-3325/L3347-3360) certify the
rejection: `answer: IVT_na` with `{"op":"ivt_bracket",…,"gate":false}` + pole-membership check —
mirroring 58-62's `"rejected"` answers. Confidence: high.

### Stage 73 — Complex Methods I

Source math: L3493-3726. Audit flagged breadth-thin — fixed by ≥4 case families per substage
(live 65-70 convention).

| id | name | one-line | C | cert | new primitive |
|---|---|---|---|---|---|
| 73.1 | Complex Arithmetic | Gaussian-rational ops, conjugate, mod², arg quadrant; arg(0) reject | C2 | VG | gaussian_rat_arith, cmod2 |
| 73.2 | Polar and De Moivre | special-angle polar, integer powers; 0 non-unique-arg reject | C2 | VG | demoivre_pow |
| 73.3 | Roots of Unity | n-th roots, polygon side lengths; modulus≠1 reject | C2 | VG | roots_of_unity |
| 73.4 | Plane Transformations | az+b rotation/scale/translate composition | C2 | VG | (gaussian_rat_arith reuse) |
| 73.5 | Circles and Lines | \|z−c\|=r and Re(αz)=k membership gates | C2 | VG | complex_circle_line |
| 73.6 | Conjugate Root Pairs | real-coefficient gate; non-real-coeff reject | C2 | VG | conj_pair_gate |
| 73.7 | Mobius Lite | fractional linear evaluation; pole reject | C2 | VG | mobius_eval |
| 73.8 | Complex Geometry Assembly | roots-of-unity + transform + circle-image | C3 | VG+PG | — |

**Example — 73.1** (ported from L3496-3511; [MECH]: (3+4i)(1/2−3i/2)=15/2−5i/2;
w=19/2−3i/2; |w|²=185/2). Compute body = the audited lines under `compute:`; payload checks:

```
{"op":"gaussian_rat_arith",
 "expr":[["mul",[3,1,4,1],[1,2,-3,2]],["add","prev",[2,1,1,1]]],"result":[19,2,-3,2]}
{"op":"cmod2","z":[19,2,-3,2],"equals_num":185,"equals_den":2}
```

(Gaussian rationals as `[re_n,re_d,im_n,im_d]`; expression trees capped at 4 nodes,
add/sub/mul/div/conj only.) Confidence: high on ops; the AST cap keeps payloads canonical.

### Stage 74 — Discrete Math and Algorithms I

Source math: L3727-4053 incl. audit-added grid/knapsack/LCS (L3914-3967).

| id | name | one-line | C | cert | new primitive |
|---|---|---|---|---|---|
| 74.1 | Induction on Recurrences | base+step certificate, affine recurrences | C2 | VG | induction_affine_recurrence |
| 74.2 | Reachability/BFS/DFS | frontier sets; disconnected reject | C2 | VG | bfs_frontiers |
| 74.3 | Topological Order | Kahn ledger; cycle reject | C2 | VG | topo_order |
| 74.4 | Shortest-Path Relaxation | settle ledger; unreachable=infinity | C2 | VG | dijkstra_table |
| 74.5 | MST Cut/Cycle Lite | Kruskal + cut-accept + cycle-reject | C2 | VG | mst_weight |
| 74.6 | DP States and Boundaries | edit-distance table w/ boundary rows | C2 | VG | dp_table_2d |
| 74.7 | Coin/Grid/Knapsack/LCS | all four families (audit fix) | C2 | VG | dp_table_1d |
| 74.8 | Characteristic Roots Lite | distinct + repeated root; verify n=2 | C2 | VG | char_root_recurrence |
| 74.9 | Big-O Witness Constants | explicit (c,n0); counter-witness reject | C2 | VG | bigO_witness |
| 74.10 | Algorithmic Invariant Assembly | topo+relaxation multi-leaf | C3 | VG+PG | — |

**Example — 74.7 knapsack** (ported from L3932-3949; [MECH]: dp=[0,0,3,4,5,7], opt=7).
Compute body = audited DP lines; payload:

```
{"op":"dp_table_1d","kind":"knapsack01","items":[[2,3],[3,4],[4,5]],"capacity":5,
 "table":[0,0,3,4,5,7],"opt":7}
```

Oracle replays the descending-capacity recurrence and compares the **whole table** — a wrong
intermediate cell refutes even when the optimum is right. Guardrail (audit #3): the generator
registers all four problem_types (`coin_min`, `grid_paths`, `knapsack01`, `lcs`); the
registration test asserts all four generate. Confidence: high.

### Stage 75 — Automata, Languages, and Boolean Structure

Source math: L4054-4357.

| id | name | one-line | C | cert | new primitive |
|---|---|---|---|---|---|
| 75.1 | DFA Simulation | transition ledger; missing-symbol reject | C2 | VG | dfa_run |
| 75.2 | NFA Subset Construction | reachable subsets; empty-subset sink | C2 | VG | nfa_subset_step |
| 75.3 | Regex→DFA Lite | first-symbol/suffix classifiers; epsilon edge | C2 | VG | regex_lite_accept |
| 75.4 | Grammar Derivations | aⁿbⁿ derive/reject with order witness | C2 | VG | grammar_anbn |
| 75.5 | Boolean Circuits | NAND/NOR/XOR netlist evaluation | C2 | VG | circuit_eval |
| 75.6 | CNF/SAT Tseitin-lite | model check; exhaustive UNSAT enumeration | C2 | VG | cnf_model, cnf_unsat_enum |
| 75.7 | Resolution Atoms | single resolvent; invalid-resolvent reject | C2 | VG | resolution_step |
| 75.8 | Automata/Logic Assembly | DFA run + Boolean accept-bit multi-leaf | C3 | VG+PG | — |

**Example — 75.6 UNSAT** (ported from L4266-4281; [MECH]: all 4 assignments fail). Payload:

```
{"op":"cnf_unsat_enum","vars":["x","y"],
 "clauses":[[[1,1],[2,1]],[[1,0],[2,1]],[[1,1],[2,0]],[[1,0],[2,0]]],"expected_sat":false}
```

(literals `[var_index,polarity]`; n≤4 enforced → exhaustive enumeration, no solver call). A
genuine machine-checked UNSAT certificate at data scale. Confidence: high.

### Stage 76 — Differential Equations and Dynamical Systems Lite

Source math: L4358-4655. The oracle stays pure-python/fail-closed (no sympy — D4), so ODE
verification uses **closed-form family checks**, exact in Fraction arithmetic:

1. `y = C·e^{p(x)}` solves `y' = p'(x)·y` — verify p' by coefficient shift; IC via p(x₀)=0
   families (so C is rational).
2. `y = q(x) + C·e^{ax}` solves `y' + by = r(x)` with a=−b, r=q'+bq — coefficient identities.
3. Affine recurrences x_{n+1}=αx_n+β — fixed point L=β/(1−α), replay n=0..4.
Logistic closed form: internal-consistency check C=(K−P₀)/P₀ exact.

| id | name | one-line | C | cert | new primitive |
|---|---|---|---|---|---|
| 76.1 | Separable ODEs | family-1 solve; equilibrium-preserved edge | C2 | VG | ode_exp_poly_check |
| 76.2 | Integrating Factor Lite | family-2 solve; singular-initial-point reject | C2 | VG | ode_linear_ic |
| 76.3 | Recurrence Fixed Points | affine fixed point; no-fixed-point reject | C2 | VG | affine_recurrence_solution |
| 76.4 | Stability Signs/Eigenvalues | g'(x*) sign classes; zero-eigenvalue reject | C2 | VG | stability_1d, eigen_stability_gate |
| 76.5 | Phase Lines | interval sign table; semistable edge | C2 | VG | (stability_1d reuse) |
| 76.6 | Matrix Recurrences | diagonal/permutation A^t; period-2 non-decay edge | C2 | VG | matrix_power_2x2 |
| 76.7 | Logistic Toy Cases | closed form; \|f'\|=1 inconclusive edge | C2 | VG | logistic_closed_form |
| 76.8 | Dynamical Assembly | flow + recurrence multi-leaf; mismatch reject | C3 | VG+PG | — |

**Example — 76.3** (ported from L4440-4457; [MECH]: L=6, xₙ=6−4(1/2)ⁿ, x₀=2, recurrence
replays). Compute body = audited lines; payload:

```
{"op":"affine_recurrence_solution","alpha_num":1,"alpha_den":2,"beta_num":3,"beta_den":1,
 "x0_num":2,"x0_den":1,"fixed_num":6,"fixed_den":1,"coef_num":-4,"coef_den":1,"replay_terms":5}
```

Confidence: medium-high — family restriction constrains generators (D4) but eliminates symbolic
differentiation from the certified path.

### Stage 77 — Numerical and Approximation Methods

Source math: L4656-4895. Overlap resolution (§0a-adjacent): 77.4 is *root-finding* Newton and
77.7 is *function-value* conditioning κ=|x·f'/f|; live 69.2/69.3 are optimization-Newton and
Hessian conditioning. Families kept disjoint by contract + a problem_type-collision test.

| id | name | one-line | C | cert | new primitive |
|---|---|---|---|---|---|
| 77.1 | Rounding and Sig Figs | half-up, carry-across-magnitude (9.995→10.0) | C2 | VG | round_half_up |
| 77.2 | Error Propagation | first-order abs/rel; true=0 rel-undefined reject | C2 | VG | error_propagation_first_order |
| 77.3 | Bisection Invariants | bracket sign containment; no-sign-change reject | C2 | VG | bisection_bracket |
| 77.4 | Newton Root Step | rational one-step; zero-derivative reject | C2 | VG | newton_root_step |
| 77.5 | Trapezoid/Midpoint | exact rational quadrature on polynomials | C2 | VG | quadrature_trap_mid |
| 77.6 | Finite Differences | forward/backward/centered; h=0 reject | C2 | VG | finite_difference |
| 77.7 | Condition Number Lite | κ=\|x f'/f\|; f=0 undefined reject | C2 | VG | condition_number_rel |
| 77.8 | Approximation Assembly | bisection + Newton + tolerance multi-leaf | C3 | VG+PG | abs_diff_lt |

**Example — 77.8** (ported from L4874-4894; [MECH]: x₀=51/16, x₁ = 51/16 − (41/256)/(51/8) =
5161/1632 ≈ 3.16237745; |x₁−√10| ≈ 9.98e−5 < 0.01). All decimals in the body are exact dyadic
rationals; the generator emits the exact fraction in the payload
(`{"op":"newton_root_step","poly":[-10,0,1],"x0_num":51,"x0_den":16,"x1_num":5161,"x1_den":1632}`)
plus `{"op":"bisection_bracket",…}` and the tolerance leaf via `abs_diff_lt` (exact
cross-multiplication). Confidence: high, given the band's exact-rational design rule.

### Stage 78 — Information Theory and Statistical Learning Theory Lite

Source math: L4896-5108 (post-audit: VC substage added, answers compacted). Exactness rule:
numeric entropy/KL values only for **dyadic** distributions (log2 exact); non-dyadic cases keep
symbolic-atom answers and certify structure (support gates, normalization, 0·log0 omission) —
matching the audited traces (L4909-4915).

| id | name | one-line | C | cert | new primitive |
|---|---|---|---|---|---|
| 78.1 | Entropy/CE/KL/JS | dyadic exact values; KL support gate reject | C2 | VG | entropy_dyadic, cross_entropy_dyadic, kl_support_gate |
| 78.2 | Mutual Information Tables | joint-table MI; normalization reject (Σ=11/10) | C2 | VG | mi_table_dyadic |
| 78.3 | Maximum Likelihood | finite candidate likelihood comparison | C2 | VG | likelihood_compare |
| 78.4 | Bias-Variance | E[T], bias, var, MSE exact | C2 | VG | bias_variance_mse |
| 78.5 | Regularized Risk | R+λ‖w‖² argmin over finite set | C2 | VG | regularized_risk_argmin |
| 78.6 | Logistic Gradient Atoms | exact logit; gradient stays symbolic | C2 | VG | (eq on exact logit) |
| 78.7 | Calibration/Scoring | bin frequencies + Brier; proper-rule comparison | C2 | VG | brier_calibration |
| 78.8 | VC Dimension Lite | interval-class shatter/no-shatter enumeration | C2 | VG | vc_interval_shatter |
| 78.9 | Info/Learning Assembly | MLE + cross-entropy identity multi-leaf | C3 | VG+PG | — |

**Example — 78.4** (ported from L4993-5008; [MECH]: E[T]=7/2, bias=1/2, Var=3/4, MSE=1):

```
{"op":"bias_variance_mse","theta_num":3,"theta_den":1,
 "support":[[2,1],[4,1]],"probs":[[1,4],[3,4]],
 "mean":[7,2],"bias":[1,2],"var":[3,4],"mse":[1,1]}
```

**78.1 KL support reject** (ported L4920-4937; [MECH]: M=(1/6,5/6)):
`{"op":"kl_support_gate","p":[[1,3],[2,3]],"q":[[0,1],[1,1]],"finite":false}` +
`{"op":"kl_support_gate","p":[[1,3],[2,3]],"q":[[1,6],[5,6]],"finite":true}`;
answer `KL=infinite; JS=finite`. Confidence: high for dyadic/structural; 78.6's gradient
certifies only the exact logit and sign structure — stated plainly.

### Stage 79 — Mathematical Modeling and Dimensional Reasoning

Source math: L5109-5310. Dimensions as integer exponent 4-vectors (M,L,T,Θ).

| id | name | one-line | C | cert | new primitive |
|---|---|---|---|---|---|
| 79.1 | Units and Consistency | normalize + product dims; L≠LT⁻¹ addition reject | C2 | VG | dim_vector_check, unit_product |
| 79.2 | Rate/Flow/Scale Laws | Q=Av, r→3r ⇒ Q→9Q; 10³ volume border | C2 | VG | scale_power_law |
| 79.3 | Nondimensionalization | θ,τ dimensionless gates; m/s reject | C2 | VG | (dim_vector_check reuse) |
| 79.4 | Conservation Equations | tank balance dS/dt=in−out | C2 | VG | balance_eval |
| 79.5 | Equilibrium/Balance | kx=mg solve with unit ledger | C2 | VG | (balance_eval reuse) |
| 79.6 | Parameter Sensitivity | exponent linearization; pole reject | C2 | VG | sensitivity_percent |
| 79.7 | Model Selection | substitution-check I·r²=const; predict | C2 | VG | model_fit_inverse_square |
| 79.8 | Modeling Assembly | balance + equilibrium + nondim + sensitivity | C3 | VG+PG | — |

**Example — 79.7** (ported from L5273-5288; [MECH]: 80·1=20·4=5·16=80; 80/64=5/4):
`{"op":"model_fit_inverse_square","data":[[1,80],[2,20],[4,5]],"C":80,"predict_r":8,"predict_num":5,"predict_den":4}`.
Confidence: high.

### Stage 80 — Measure/Integration and Probability Bridge Lite

Source math: L5311-5532. 80.3 scoping: live stage 31 owns bare Σx·p expectation; 80.3 is the
*integral-notation bridge* (always routes through μ and μ(Ω)-normalization). Adjacency via
bundling (§4.6), not renumbering.

| id | name | one-line | C | cert | new primitive |
|---|---|---|---|---|---|
| 80.1 | Finite Measures/Additivity | disjoint additivity; overlap reject (7≠11) | C2 | VG | finite_additivity |
| 80.2 | Simple Functions | ∫f dμ = Σ f·μ exact | C2 | VG | simple_integral |
| 80.3 | Expectation as Integral | E[X] via μ/μ(Ω) bridge | C2 | VG | (simple_integral + mass) |
| 80.4 | CDF/Survival | F(t), P(X>t); boundary-mass ≥ vs > reject | C2 | VG | cdf_survival |
| 80.5 | Density Normalization | polynomial density c-solve; sign+mass reject | C2 | VG | poly_density_normalize |
| 80.6 | Affine Change of Variable | Jacobian 1/\|a\|; negative-scale edge | C2 | VG | affine_change_of_var |
| 80.7 | Total Expectation | partition-weighted expectation | C2 | VG | total_expectation |
| 80.8 | Measure/Probability Assembly | measure→P→E multi-leaf; negative-weight reject | C3 | VG+PG | — |

**Example — 80.5** (ported from L5414-5428; [MECH]: ∫₀²cx dx=2c ⇒ c=1/2; P(1≤X≤2)=3/4):

```
{"op":"poly_density_normalize","poly_c_coeffs":[0,1],"lo":0,"hi":2,
 "c_num":1,"c_den":2,"prob_lo":1,"prob_hi":2,"prob_num":3,"prob_den":4,"nonneg_on_support":true}
```

Invalid-density branch ([MECH]: ∫₀²c(1−x)dx=0 ∀c) certifies `"c_exists":false`. Oracle: exact
antiderivative by coefficient shift; nonnegativity at rational roots + endpoints (deg ≤ 2).
Confidence: high.

### Stage 81 — Topology and Geometry of Spaces Lite

Source math: L5533-5724. On-ramp: 81.1-81.2 first families phrase balls as Stage-72 interval
objects. Fixes the two residual prose scratchpad lines flagged in audit §9c.

| id | name | one-line | C | cert | new primitive |
|---|---|---|---|---|---|
| 81.1 | Finite Metric Spaces | axiom table incl. all triangle triples | C2 | VG | metric_axioms_table |
| 81.2 | Open/Closed Balls | real-line and finite-metric balls | C2 | VG | ball_membership |
| 81.3 | Connectedness Toys | interval accept; {0,1} separation reject | C2 | VG | subspace_separation |
| 81.4 | Compactness Examples | finite accept; (0,1) subcover-failure ledger | C2 | VG | finite_subcover_gate |
| 81.5 | Preimage Gates | continuous accept; indiscrete→discrete reject | C2 | VG | preimage_open_gate |
| 81.6 | Graph Path-Connectedness | reachability analogy | C2 | VG | (74.2 bfs_frontiers reuse) |
| 81.7 | Homeomorphism-lite Invariants | cardinality; open-set-count edge | C2 | VG | open_set_count_invariant |
| 81.8 | Topology Assembly | axioms + preimage reject multi-leaf | C3 | VG+PG | — |

**Example — 81.7 edge** (ported from L5688-5704; [MECH]: |T_X|=4 vs |T_Y|=2):
`{"op":"open_set_count_invariant","opens_x":[[],[0],[1],[0,1]],"opens_y":[[],[0,1]],"count_x":4,"count_y":2,"homeomorphic_possible":false}`.
Confidence: high.

### Stage 82 — Category and Structure-Preserving Maps Lite

Source math: L5725-5950. Every accept family gets a same-shape reject twin (doc has 5/8;
generators complete it). On-ramp: 82.1-82.2 phrase morphisms as finite functions first.

| id | name | one-line | C | cert | new primitive |
|---|---|---|---|---|---|
| 82.1 | Objects and Morphisms | typed source/target lookup | C2 | VG | (finite_compose_eq degenerate) |
| 82.2 | Identity/Composition Laws | id laws; middle-object mismatch reject | C2 | VG | finite_compose_eq |
| 82.3 | Commutative Diagrams | pointwise square equality; broken-square witness | C2 | VG | diagram_commute_table |
| 82.4 | Products/Coproducts | pairing coordinates; injection tags | C2 | VG | product_pairing |
| 82.5 | Functor-lite Preservation | F(g∘f)=F(g)∘F(f); mismatch reject | C2 | VG | functor_preserves_composite |
| 82.6 | Naturality Squares | pointwise naturality; broken component | C2 | VG | naturality_table |
| 82.7 | Universal Properties | quotient factoring via constant fibers; reject | C2 | VG | quotient_factor_gate |
| 82.8 | Structure-Preserving Assembly | objects+identities+compositions multi-leaf | C3 | VG+PG | — |

**Example — 82.7** (ported from L5897-5913; [MECH]: fibers {0,1}→z0, {2}→z1):
`{"op":"quotient_factor_gate","q":[[0,"a"],[1,"a"],[2,"b"]],"k":[[0,"z0"],[1,"z0"],[2,"z1"]],"factors":true,"induced":[["a","z0"],["b","z1"]]}`.
Confidence: high.

### Stage 83 — Cross-Domain Synthesis II

Source math: L5951-6246. **Every substage is a C3 assembly by construction** — leaf-output→
downstream-input binding is the point, i.e. the stage-62 `handoff_eq` + multi-leaf proof_graph
pattern, with real dependency edges.

| id | name | one-line | C | cert | new primitive |
|---|---|---|---|---|---|
| 83.1 | Probability + LinAlg | moments→Σ→eigen→projection var; zero-var reject | C3 | VG+PG | cov_matrix_psd, eig_2x2_rational |
| 83.2 | Optimization + LinAlg | normal equations → residual; singular reject | C3 | VG+PG | normal_equations_2x2 |
| 83.3 | Algebra + NT | F₅ coefficients → CRT; incompatible reject | C3 | VG+PG | (mod/handoff_eq reuse) |
| 83.4 | Analysis + Optimization | convexity + candidates; sup-not-attained edge | C3 | VG+PG | (72-op reuse) |
| 83.5 | Discrete + Algebra | parity language → Burnside; non-closed action reject | C3 | VG+PG | (burnside reuse) |
| 83.6 | Complex + Geometry | ω-rotation → circle predicate; \|2i\|≠1 reject | C3 | VG+PG | (73-op + circle reuse) |
| 83.7 | Statistics + Optimization | sufficient stat → regularized argmin; no-finite-MLE edge | C3 | VG+PG | (78.5 reuse) |
| 83.8 | Three-Domain Assembly | moments→eigen→Rayleigh; non-PSD falsified reject | C3 | VG+PG | rayleigh_max |

**Example — 83.8** (ported from L6209-6227 incl. the §9c-decomposed char-poly line; [MECH]:
E[xy]=1/2, Σ=[[1,1/2],[1/2,1]], eig {3/2,1/2}, max var 3/2). Compute body = audited math;
three-leaf block:

```
claim: P0 structured finite data are declared
prove_leaf: L_prob verified_goal family=verified_synth_83_8
prove_leaf: L_la verified_goal family=verified_synth_83_8
prove_leaf: L_opt verified_goal family=verified_synth_83_8
check: verified_goal data=b64:{…,"certifies_leaf":"L_prob",
  "checks":[{"op":"cov_matrix_psd","support":[[1,1],[-1,-1],[1,-1],[-1,1]],
             "probs":[[3,8],[3,8],[1,8],[1,8]],
             "mean":[[0,1],[0,1]],"sigma":[[[1,1],[1,2]],[[1,2],[1,1]]],"psd":true}]}
check: verified_goal data=b64:{…,"certifies_leaf":"L_la",
  "checks":[{"op":"eig_2x2_rational","m":[[[1,1],[1,2]],[[1,2],[1,1]]],
             "eigs":[[3,2],[1,2]],"vecs":[[1,1],[1,-1]]},
            {"op":"handoff_eq","source":[[[1,1],[1,2]],[[1,2],[1,1]]],
                               "target":[[[1,1],[1,2]],[[1,2],[1,1]]]}]}
check: verified_goal data=b64:{…,"certifies_leaf":"L_opt",
  "checks":[{"op":"rayleigh_max","eigs":[[3,2],[1,2]],"max":[3,2]},
            {"op":"handoff_eq","source":[[3,2],[1,2]],"target":[[3,2],[1,2]]}]}
verified_by: L_prob <- verified_synthesis2_exact
verified_by: L_la <- verified_synthesis2_exact
verified_by: L_opt <- verified_synthesis2_exact
lemma: L_prob exact verified leaf is recomputable
lemma: L_la exact verified leaf is recomputable
lemma: L_opt exact verified leaf is recomputable
depends_on: L_la <- {L_prob}
depends_on: L_opt <- {L_la}
assemble: target <- {L_prob,L_la,L_opt}
check: deps={L_prob,L_la,L_opt}; branches_exhaustive=single
answer: argmax=(1,1)/sqrt(2) up to sign; max_var=3/2
```

(`handoff_eq` compares arbitrary JSON — `verified_goal.py:342-348` — so structured value
handoffs bind concrete matrices/eigs across leaves.) Confidence: high machinery (62-pattern
reuse), medium generator complexity — 83 is the most expensive generator of the band.

### Stage 84 — Broad Proof and Verification Capstone

Source math: L6247-6499. Audit #8 (proof grammar cold-start) is now largely dissolved by the
unification itself: the envelope + assembly grammar appears from 71.10 onward (and from stage 58
in the live curriculum), so 84 adds proof-*content* atoms only.

| id | name | one-line | C | cert | new primitive |
|---|---|---|---|---|---|
| 84.1 | Typed Decomposition | (A²)_{uv} = walk count; typed object ledger | C2 | VG | (finite walk enumeration op) |
| 84.2 | Hypothesis Ledger | Rolle precondition bind; \|x\| reject | C2 | VG | hypothesis_ledger_bind |
| 84.3 | Equality Chain Certification | (ab)⁻¹=b⁻¹a⁻¹ finite-instance replay | C2 | VG | (finite group table replay) |
| 84.4 | Induction Skeletons | base+step certificate; Σ(2k−1)=n² replay | C2 | VG | induction_certificate |
| 84.5 | Contradiction/Counterexample | n²≡2 mod 4 exhaustive residues; 1/x counterexample | C2 | VG | exhaustive_residue_cases |
| 84.6 | Construction/Witness | extended-Euclid inverse with certificate | C2 | VG | ext_euclid_witness |
| 84.7 | Proof Repair | missing-lemma insertion (even-square lemma) | C2 | VG | (residue + gcd reuse) |
| 84.8 | Artifact Consumption | manifest digest/hash/status gates; mismatch reject | C2 (+C4) | VG+FA | (formal_artifacts reuse) |
| 84.9 | Mixed Proof Graph Assembly | orbit-stabilizer instance: subgroup+bijection+divisibility leaves | C3 | VG+PG | (finite action enumeration) |
| 84.10 | Broad Capstone | tree-leaves proof skeleton, finite instance | C3 | VG+PG | — |

**Honest scope:** 84.2/84.9/84.10 state universally quantified theorems; the oracle certifies
**finite instances and skeleton structure** (e.g. 84.9 on a concrete S₃-action with
|Gx|·|Stab|=|G| enumerated), not the general theorem — same epistemic contract as the 41-57
proof atoms. Generator docstrings and answer wording must keep this distinction or it becomes
oracle theater.

**Example — 84.5** (ported from L6344-6359; [MECH]: k² mod 4 over residues {0,1,2,3} =
{0,1,0,1}; 2 never appears — residue exhaustion IS a complete proof here). This substage uses
the native branch-certificate path in addition to the payload:

```
given: family=verified_broad_84_5; claim: no n in Z has n^2=2 mod 4
goal: certify contradiction by exhaustive residues
signals: exact finite data are exposed for independent recomputation
case: verified_broad_84_5/standard
legal_transform: verified_goal finite_leaf declared
compute: residues mod 4: {0,1,2,3}
compute: 0^2=0; 1^2=1; 2^2=4=0; 3^2=9=1 (mod 4)
compute: squares mod 4 = {0,1}; 2 notin {0,1}
claim: P0 structured finite data are declared
prove_leaf: L_res verified_goal family=verified_broad_84_5
branch_exhaustive: modulus=4,residues={0,1,2,3}
check: verified_goal data=b64:{…,"certifies_leaf":"L_res",
  "checks":[{"op":"exhaustive_residue_cases","modulus":4,"expr":"square",
             "residues":[0,1,2,3],"values":[0,1,0,1],"target":2,"target_hit":false}]}
verified_by: L_res <- verified_broad_proof_exact
answer: no_solution{n^2=2 mod 4}
```

(the `branch_exhaustive:` line is additionally validated by the strategy validator's own
modular-branch checker — belt and suspenders.)

**Example — 84.6** (ported from L6380-6397; [MECH]: 7·15=105=4·26+1; Bezout 3·26−11·7=1):
payload `{"op":"ext_euclid_witness","a":7,"m":26,"inverse":15,"bezout_s":-11,"bezout_t":3}`.

**84.8:** keeps the audited manifest-gate compute body (L6420-6455) + payload string-equality
checks (digest/hash/status) → C2; a `formal_artifact: path=… sha256=…` reference line targets
C4 once a `stage84_formal_bridge` fixture set exists (pattern:
`certification/fixtures/formal_bridge/stage29_*.json`). Until then the artifact check records
UNKNOWN and does not certify — fail-closed, correct. Confidence: high for 84.4-84.6/84.8;
medium for 84.9/84.10 (instance-level certificates on universal claims).

---

## 3. New verified_goal ops appendix (exact recompute specs)

Unchanged in value by the dialect switch — **more** load-bearing now, since the colon DSL leans
entirely on verified_goal leaves for these domains. All ops live in
`certification/oracles/verified_goal.py::_verify_check`, fail-closed (unknown op/malformed
field → refuted). Rationals are `[num,den]` int pairs (den>0), Fraction arithmetic throughout.

### 3.1 Sequences/series (71)
- **limit_witness_linear_frac** {p,q,r,s,L_num,L_den,eps_num,eps_den,N}: verify L=p/r; closed
  form |aₙ−L| = |qr−ps|/(r(rn+s)); witness inequality at n=N (and failure at N−1 iff
  `tight:true`). Reject rN+s ≤ 0.
- **monotone_diff_frac** {num_poly,den_roots_shift,direction}: family aₙ = c − 1/((n+α)(n+β));
  verify sign of a_{n+1}−aₙ by exact evaluation n=1..5 plus closed-form numerator positivity.
- **bound_pair** {lo,hi,first_term,strict_hi}: lo ≤ a₁ < hi; consistency at n=1..5.
- **squeeze_witness** {lo_coef,hi_coef,eps,N}: max(|lo|,|hi|)/N < ε.
- **cauchy_tail_witness** {tail_coef,eps,N}: tail_coef/(N+1) < ε (≤ variant per flag).
- **subseq_limits_distinct** {even_limit,odd_limit,distinct}: rational (in)equality matches.
- **series_gate** {kind∈{geometric,p_series,comparison},params,converges}: |r|<1 / p>1 /
  termwise 0 ≤ aₙ ≤ c·bₙ for n=1..5 AND the comparison target's own gate.
- **telescope_partial_sum** {N,sum,limit,tail_bound,eps}: Σ_{n≤N} 1/(n(n+1)) = 1−1/(N+1) by
  exact summation; tail 1/(N+1) < ε.
- **alt_series_bound** {c_next,N,bound}: magnitudes decreasing over replay window; limit-0
  family gate; bound = c_{N+1}.
- **radius_geometric** {center,ratio_den,R,endpoints:[{x,converges}]}: R from |x−c|<d; endpoint
  behavior via term-limit≠0 / harmonic / alternating closed enum.

### 3.2 Functions/topology-lite (72)
- **eps_delta_linear** {slope,eps,delta}: δ ≤ ε/|slope| exactly.
- **eps_delta_local_quadratic** {a,local_width,local_bound,eps,delta}: |x+a| bound over the
  window by interval arithmetic; δ = min(width, ε/bound).
- **limit_vs_value** {limit,value,kind∈{removable,jump,continuous}} (or one-sided pair).
- **sup_inf_attain** {lo,hi,lo_closed,hi_closed,inf_attained,sup_attained}: attainment ⟺
  endpoint closed; reject lo>hi.
- **interval_compact_gate** {lo,hi,lo_closed,hi_closed,compact} (+optional pole:{p,in_interval}).
- **ivt_bracket** {f_poly,lo,hi,target,gate}: exact endpoint evaluation;
  gate ⟺ (f(lo)−t)(f(hi)−t) ≤ 0 ∧ continuity family flag.
- **evt_gate** {f_poly,lo,hi,candidates,min,max,argmin,argmax}: derivative by coefficient
  shift; rational critical points ⊆ candidates ∪ endpoints; exact min/max comparison.
- **riemann_sum** {partition,rule∈{left,right,mid},f_poly,value}: exact Σ f(node)·width.

### 3.3 Complex (73) — Gaussian rationals `[re_n,re_d,im_n,im_d]`
- **gaussian_rat_arith** {expr(≤4 nodes: add/sub/mul/div/conj),result}: exact tree replay;
  div-by-zero refutes unless `expect_undefined:true`.
- **cmod2** {z,equals_num,equals_den}: re²+im².
- **demoivre_pow** {z,n,result}: repeated exact multiplication, n ≤ 12.
- **roots_of_unity** {n,roots,side2}: n ∈ {1,2,4} exact; n ∈ {3,6,8,12} via quadratic-surd
  quadruples (a+b√d)/c, d ∈ {2,3} — generator restricted to these n. side2 = |z₁−z₂|².
- **complex_circle_line** {z,center,r2,on_circle,alpha,k,on_line}.
- **conj_pair_gate** {coeffs,root,conj_forced}: conj_forced ⟺ all coefficient im-parts zero.
- **mobius_eval** {a,b,c,d,z,result}/{…,expect_undefined}: (az+b)/(cz+d) with cz+d=0 gate.

### 3.4 Discrete/algorithms (74)
- **induction_affine_recurrence** {a,b,x0,closed_A,closed_B,base_n,replay}: xₙ₊₁=a·xₙ+b vs
  A·aⁿ+B (A+Bn for a=1); base + replay n≤6; B=b/(1−a) when a≠1.
- **bfs_frontiers** {edges,start,frontiers,reachable,directed}: full frontier-list replay.
- **topo_order** {edges,order} / {edges,cycle}: order respects all edges and is a permutation;
  or cited cycle exists + Kahn terminates early.
- **dijkstra_table** {edges_w,source,dists}: replay (nonneg weights enforced); `"inf"` for
  unreachable.
- **mst_weight** {edges_w,tree,total,rejected_edge,cycle}: spanning acyclic + weight; rejected
  edge is max of its cited cycle.
- **dp_table_1d** {kind∈{coin_min,knapsack01},…,table,opt}: recurrence replay, full table.
- **dp_table_2d** {kind∈{edit,lcs,grid_paths},…,table,opt}: replay, full table.
- **char_root_recurrence** {c1,c2,roots,A,B,x0,x1,replay}(+repeated:true): roots solve
  r²=c1·r+c2; constants from ICs; replay n≤6.
- **bigO_witness** {poly,c,n0,replay_to}: p(n) ≤ c·n^deg on window AND c ≥ Σ|coeffs| (proves
  ∀n≥1). Reject: {lhs_deg,rhs_deg,is_bigO:false}, lhs_deg>rhs_deg.

### 3.5 Automata/logic (75)
- **dfa_run** {states,start,accept,delta,word,path,accepted} / {…,invalid_symbol}.
- **nfa_subset_step** {delta,subsets,transitions}: union replay per subset transition.
- **regex_lite_accept** {kind∈{first_symbol,suffix,star_pair},word,accepted}: closed family
  predicates (the family, not a regex parser, is the contract).
- **grammar_anbn** {word,derivable,witness_index}: derivable ⟺ word=aⁿbⁿ; reject cites first
  order violation.
- **circuit_eval** {gates(NAND/NOR/XOR netlist ≤8),inputs,output}: netlist replay.
- **cnf_model** {clauses,assignment,satisfied}: evaluate every clause.
- **cnf_unsat_enum** {vars(≤4),clauses,expected_sat:false}: exhaustive enumeration.
- **resolution_step** {c1,c2,pivot,resolvent}: exactly one complementary pair removed,
  leftovers deduplicated; empty-clause claims literal.

### 3.6 Dynamics (76) — family-parametric per §2/76
- **ode_exp_poly_check** {p_coeffs,p_prime_coeffs,C,x0,y0}: p' by coefficient shift; IC via
  p(x0)=0 family; ODE identity structural once p' verified.
- **ode_linear_ic** {b,q_coeffs,r_coeffs,C,x0,y0}: r = q' + b·q coefficientwise; IC.
- **affine_recurrence_solution** {alpha,beta,x0,fixed,coef,replay_terms}: L=β/(1−α),
  coef=x₀−L, replay n<5.
- **stability_1d** {g_coeffs,equilibria,g_prime_signs,classes}: rational roots by evaluation;
  g' signs exact; class map {neg:stable,pos:unstable,zero:inconclusive}.
- **eigen_stability_gate** {eigs,asymptotically_stable}: stable ⟺ all Re(λ)<0 (rational λ).
- **matrix_power_2x2** {m,t,result,x0,xt}: exact power (t≤6) + apply.
- **logistic_closed_form** {r,K,P0,C}: C=(K−P0)/P0 exact; lim=K structural.

### 3.7 Numerical (77)
- **round_half_up** {value,mode∈{sigfig,dp},places,result}: Decimal ROUND_HALF_UP replay.
- **error_propagation_first_order** {x,dx_bound,deriv_at_x,abs_bound,rel_bound}(true=0 →
  rel undefined): |dA| = |f'(x)|·|dx|; rel = abs/|f(x)| with zero gate.
- **bisection_bracket** {poly,brackets}: sign product < 0 at every accepted bracket; midpoints
  exact averages; {gate:false} reject form.
- **newton_root_step** {poly,x0,x1}/{zero_derivative:true}: x1 = x0 − p(x0)/p'(x0) exact.
- **quadrature_trap_mid** {poly,lo,hi,n,rule,value}: exact rational replay.
- **finite_difference** {poly,x,h,rule,value}/{h=0 reject}.
- **condition_number_rel** {family,x,kappa}/{f(x)=0 → undefined}: κ=|x·f'/f| exact.
- **abs_diff_lt** {a,b,tol}: |a−b| < tol by cross-multiplication.

### 3.8 Information/learning (78) — dyadic exactness rule
- **entropy_dyadic** {probs,H}: −Σ p·log2(p), log2 of dyadic = exact integer.
- **cross_entropy_dyadic** {p,q,H_pq}; KL via two checks + `eq`.
- **kl_support_gate** {p,q,finite}: finite ⟺ support(p) ⊆ support(q).
- **mi_table_dyadic** {joint,marginals,mi_dyadic_part,omitted_cells}: marginals verified; zero
  cells omitted; dyadic part exact; non-dyadic terms as {k,coef} integer pairs summed
  symbolically.
- **likelihood_compare** {k,n,candidates,likelihoods,argmax}: θᵏ(1−θ)ⁿ⁻ᵏ exact.
- **bias_variance_mse** — §2/78.4.
- **regularized_risk_argmin** {lam,models:[{loss,norm2}],objectives,argmin}.
- **brier_calibration** {forecasts,bins,sample_brier,expected_compare:{q,p1,p2,e1,e2}}.
- **vc_interval_shatter** {points2,realized_labelings,three_point_witness}: 4-labeling interval
  witnesses enumerated; 101-pattern impossibility as structural gate on the sorted triple.

### 3.9 Modeling (79) — dims as int exponent 4-vectors (M,L,T,Θ)
- **dim_vector_check** {terms,op∈{add,mul},valid}: add ⟺ all equal; mul sums vectors.
- **unit_product** {factors,result}: vector sum.
- **scale_power_law** {exponent,factor,result}: factor^exponent exact.
- **balance_eval** {in_rate,out_coef,state,net}: net = in − out_coef·state.
- **sensitivity_percent** {exponents,deltas_pct,result_pct}: Σ eᵢΔᵢ.
- **model_fit_inverse_square** {data,C,predict_r,predict}: I·r²=C ∀ points; predict=C/r².

### 3.10 Measure/probability (80)
- **finite_additivity** {atoms,A,B,disjoint,mu_union,mu_sum}: exact set ops + sums.
- **simple_integral** {atoms_mu,f_table,integral}(+{total_mass,P_norm}): Σ f·μ.
- **cdf_survival** {support_probs,t,F_t,P_gt,P_ge}: exact tail sums, boundary mass separated.
- **poly_density_normalize** — §2/80.5 (deg ≤ 2; exact antiderivative; nonneg at roots+endpoints).
- **affine_change_of_var** {fX_coeffs,support,a,b,fY_coeffs,image}: coefficientwise replay of
  f_X((y−b)/a)/|a|.
- **total_expectation** {parts:[{p,e}],total}: Σ p·e; Σp=1 gate.

### 3.11 Topology/category (81-82) — all finite enumeration
- **metric_axioms_table** {points,d,is_metric,tight_triple}: all axioms incl. all ordered
  triangle triples.
- **ball_membership** {kind∈{real_line,finite},center,radius,members,open}.
- **subspace_separation** {X,U,V,connected}: nonempty disjoint cover ⟺ disconnected.
- **finite_subcover_gate** {kind∈{finite_space,unit_open_interval},compact}: finite ⇒ true;
  (0,1) family ⇒ false with {N,missing_point} witness verified.
- **preimage_open_gate** {opens_X,opens_Y,f_table,continuous,witness}.
- **open_set_count_invariant** — §2/81.7.
- **finite_compose_eq / diagram_commute_table / functor_preserves_composite /
  naturality_table / quotient_factor_gate / product_pairing**: pointwise finite-function table
  replays with single-witness fields on reject branches.

### 3.12 Synthesis/proof (83-84)
- **cov_matrix_psd** {support,probs,mean,sigma,psd}: exact moments; 2×2 PSD via σ₁₁≥0 ∧ det≥0.
- **eig_2x2_rational** {m,eigs,vecs}: char-poly roots exact; M·v=λ·v exact. (Generators emit
  rational-spectrum matrices only.)
- **normal_equations_2x2** {A,y,AtA,Aty,solution,resid2,unique}/{rank-1 → constraint form}.
- **rayleigh_max** {eigs,max}.
- **hypothesis_ledger_bind** {preconditions,bindings,all_bound,conclusion_enabled}: set
  equality; reject cites the unbound precondition.
- **induction_certificate** {statement_family,base_n,replay_to}: family-parametric replay +
  base check (instance-level; §2/84 scope note).
- **exhaustive_residue_cases** {modulus,expr,residues,values,target,target_hit}: replay every
  residue class (complete proof for modular statements).
- **ext_euclid_witness** {a,m,inverse,bezout_s,bezout_t}: a·inv ≡ 1 mod m and s·m+t·a=1 exact.

Existing ops reused unchanged: `eq, positive, nonzero, sum, square, compare_ge, mod, partition,
burnside, catalan, derangement, handoff_eq, distance2, circle_membership, dot_zero, det_zero,
function_table, affine_table, tree_edges, regular_graph_gate, bipartite_edge_gate,
bounded_square_min, ratio_equal, midpoint_num, substitution_legal, odd_zero`.

~70 new ops, 5-25 lines each. Recommended: split `_verify_check` into per-family `_ops_*.py`
modules behind a dispatch dict (70 ops in one if-chain is a maintenance hazard — util rule).
Each op ships with accept + refute unit tests (a test that passes when the op is broken is
banned).

---

## 4. Wiring plan (71-84)

### 4.1 Trace verification — NO new code
71-84 fall through to `verify_strategy_trace` by default. Do **not** add them to
`is_computational_certification_stage`. The rev-1 `traces/ledger.py` is dead — nothing to build.

### 4.2 Certifier — NO structural change for 71-84
Default strategy routing + non-computational mode already runs oracles and formal artifacts.
`_requires_proof_assembly_level` needs no stage-set change: assemblies use the `_proof_assembly`
problem_type marker (62 pattern) and carry the lemma/depends_on/assemble structural lines.

### 4.3 verified_goal oracle — `certification/oracles/verified_goal.py`
- `_CHECK_IDS` += {71: verified_analysis_sequences_exact, 72: verified_analysis_functions_exact,
  73: verified_complex_exact, 74: verified_discrete_algorithms_exact,
  75: verified_automata_logic_exact, 76: verified_dynamics_exact, 77: verified_numerical_exact,
  78: verified_information_learning_exact, 79: verified_modeling_exact,
  80: verified_measure_probability_exact, 81: verified_topology_exact,
  82: verified_category_exact, 83: verified_synthesis2_exact, 84: verified_broad_proof_exact}
  (+ 63-70 entries from §5).
- Stage gate `58 <= root <= 62` → `root in _CHECK_IDS`.
- Add §3 ops (per-family modules + dispatch dict); `_rat([num,den])` helper with den>0.
- Mirror the `_CHECK_IDS` additions in `generators/verified_goal.py` only if 63-70/71-84
  generators import from there — cleaner: hoist `_CHECK_IDS` to one shared module
  (`certification/check_ids.py`) imported by both (drift-prevention/util rule).

### 4.4 Policy — `certification/policy.py`
`"71".."84": C2_PROOF_LEAF` (C3 via assembly marker; C4 opportunistic on 84.8, never required).
§5 also flips `"63".."70"` from C1 to C2 at migration time.

### 4.5 stages.py
- `MAX_STAGE = 70` → `84` (validators at L234/L340 follow).
- New tuple block mirroring the 65-70 block (L7163-7199), `_add_olympiad_substage(...,
  min_steps, max_steps, min_problems=150)` per §2 tables (assemblies 10-16 steps — envelope
  adds ~9 lines/leaf and ~4 more per extra leaf; step budgets already include them).
- Domain mapping: 71/72/76/77 CALCULUS; 73/79/81/82 ALGEBRA; 74/75 COMBINATORICS; 78 ML_MATH;
  80 PROBABILITY; 83/84 COMPETITION. (Verify enum members at build time; live 63-70 use only
  ALGEBRA/COMBINATORICS, 58-62 use COMPETITION.)

### 4.6 Generators — `src/olympiad_data/generators/breadth_tail/`
Live-63-70 architecture (`_Spec` + case tables + `GeneratorRegistry.register`) × 58-62 payload
plumbing:
- One module per stage: `analysis_sequences.py` (71) … `broad_proof_capstone.py` (84).
- Shared `breadth_tail/_certify.py`: `_payload`, envelope emitters
  (`leaf_envelope(family, surface, title, case, body_lines, leaf, check_id, data, answer)`,
  `assembly_block(leaves, deps)`) — one place builds envelope+cert lines so drift is impossible.
- Registry names `<topic>_<stage_underscored>`; assembly problem_types end `_proof_assembly`.
- `symbolic_answer=answer` kept (C1 surface parity); the payload is the real check.
- `given:` carries the payload surface; question templates spin freely.
- Bundles: `bundle.71_72.analysis_depth`, `bundle.73_75.symbolic_discrete_complex`,
  `bundle.76_77_79.dynamics_numerical_modeling`, `bundle.78_80.information_measure` (80's
  review mix pulls live-31 shards for adjacency), `bundle.81_82.structural_math`,
  `bundle.83_84.synthesis_capstone`. Run configs mirror `stage9_11_geometry_bundled.yaml`.

### 4.7 Formatter (Open Decision D2 only)
`re.sub(r"data=b64:[A-Za-z0-9_\-=]+", "data=certified", …)` at format time; certifier unaffected.

### 4.8 Tests / acceptance gates
- Registration: every substage 71.1-84.10 resolves ≥1 generator; 74.7 asserts 4 families.
- Oracle unit tests per §3 op: accept + refute (corrupted payload must refute).
- Round-trip: `build_certification_report` on ≥5 samples/substage reaches target level with
  `accepted=True`; corrupting payload answer/table flips to refuted.
- `verify_strategy_trace` passes on emitted traces (this is the dialect-conformance gate).
- `scripts/audit_trace_diversity.py --stages 71-84 --samples-per-substage 80`.
- Grep gate: no `import z3|sympy` in breadth_tail or the new ops.

### 4.9 Build order
Lane A: shared `check_ids.py` + oracle stage-gate + `_certify.py` helpers (small, unblocks all).
Lane B: 71-72 (safest) → 77/79-82 (cheap ops) → 73-75 → 76/78 (design-heavy) → 83 → 84.
The 63-70 migration (§5) can run as an independent lane C after Lane A.

---

## 5. Sub-project: 63-70 migration to the colon envelope

### 5.1 Confirmed inventory (per-module, grep-verified 2026-07-10)

| Stages | Module | Substage generators | Dialect today | Cert leaf today |
|---|---|---|---|---|
| 63.1-63.7 | `generators/geometry/radian_bridge.py` | 7 | `$bare-equation$` | none |
| 64.1-64.6ish | `generators/geometry/projective_affine_bridge.py` | 6 | `$bare-equation$` | none |
| 64.x curved | `generators/geometry/curved_geometry_bridge.py` | 6 | `$bare-equation$` (e.g. `90°=π/2`, `E=sum−π` L124-128) | none |
| 64.12 | `generators/geometry/transform_selection_bridge.py` | 1 | `$bare-equation$` | none |
| 65.1-66.6 | `generators/optimization/foundations_convex.py` | 12 | `$bare-equation$` + `gate:` atoms | none |
| 67.1-68.6 | `generators/optimization/constrained_discrete.py` | 12 | `$bare-equation$` | none |
| 69.1-70.6 | `generators/optimization/numerical_sequential.py` | 13 | `$bare-equation$` | none |

**Total: 57 substage generators across 7 modules. Zero carry any certification leaf.** None is
colon-DSL. (64 has 13 substages in stages.py L7137-7149; the four geometry modules cover them
as split above.)

### 5.2 What "migrate" means (boundary rule applied)

Wrap each generator's existing bare-symbolic computation in the colon **envelope** and attach a
**verified_goal leaf**; do not proof-scaffold arithmetic lines. Mechanically, per generator:

1. `_step(f"${content}$")` → `_step(f"compute: {content}")` for body lines (drop the `$` wrap —
   the strategy validator doesn't require it and 58-62/22-30 don't use it; the token-surface
   change is subsumed by shard regeneration anyway).
2. Prepend `given:/goal:/signals:/case:/legal_transform:` and append
   `claim:/prove_leaf:/check: verified_goal data=b64:/verified_by:/answer:` via the shared
   `_certify.py` emitters. `given:` gets a machine-readable surface (the case's defining data —
   most cases already have it as the first step).
3. Build the payload from data the case builder already computes (answers, tables, candidate
   values). New ops needed: mostly **reuse of §3** (evt_gate/ivt-style candidate comparison for
   65, convexity/projection gates for 66, feasibility/duality gates for 67, graph ops for 68
   (dijkstra_table/mst_weight already in §3.4!), GD/Newton exact-update ops for 69 (77's
   newton_root_step ≠ 69's — add `gd_update`/`newton_opt_update`/`normal_equations_2x2` reuse),
   Bellman/minimax table replays for 70 (dp_table variants), radian/angle exact ops for 63
   (`radian_convert`, `arc_sector_eval` — thin rational checks), projective/hyperbolic
   membership ops for 64 (`homogeneous_incidence`, `cross_ratio`, `inversion_product`,
   `mobius_eval` reuse, `lorentz_form_eval`). Estimated **~20 additional ops** beyond §3 for
   full 63-70 coverage — same S/M cost class.
4. `_CHECK_IDS` += {63: verified_radian_exact, 64: verified_curved_geometry_exact,
   65: verified_optimization_foundations_exact, 66: verified_convexity_exact,
   67: verified_constrained_opt_exact, 68: verified_combinatorial_opt_exact,
   69: verified_ml_opt_exact, 70: verified_sequential_opt_exact}.
5. **Remove `"63".."70"` from `is_computational_certification_stage`**
   (`traces/computational.py:72-75`) so they route to `verify_strategy_trace` and oracles run.
   (Roots 6/7/8 stay.) Flip `policy.py` 63-70 from C1 → C2.
6. Tests: same round-trip gates as §4.8, per migrated stage.

### 5.3 Quantified cost

- 7 generator modules edited; 57 substage surfaces change; ~230 case builders (4-5 cases each)
  gain payload emission (mostly mechanical — the case builders already hold the data).
- 2 pipeline files (`computational.py`, `policy.py`) + `_CHECK_IDS`.
- ~20 new oracle ops + unit tests.
- **Shards regenerate: yes, unavoidable** — every trace surface changes (prefixes, envelope,
  payload). This invalidates any cached/exported 63-70 shards, including MORPH exports
  (`scripts/export_morph_shards.py`) and the **compact vocab map**: the envelope tokens are
  already in-distribution from 58-62, but the b64 payload characters and any new surface tokens
  must be re-swept against the v3 vocab map before any MORPH run consumes migrated shards
  (the 617k OOV crash is the cautionary tale). If D2 (blob stripping) is adopted, the vocab
  exposure is envelope-only — another argument for D2.
- Estimated effort: ~1 day for the mechanical wrap across all 7 modules (given `_certify.py`),
  ~2-3 days for the 20 ops + payload wiring + tests. Independent lane; can land after 71-84
  Lane A without blocking either.
- Model-impact note (honest): 63-70 checkpoints trained on the old surface will see a changed
  trace format on resume; curriculum review-mixing of old stages means migrated surfaces enter
  replay. If a run is mid-flight across 63-70, land the migration at a stage boundary or accept
  a re-learn bump on the envelope tokens (they are heavily reinforced by 58-62 already).

### 5.4 Before/after example 1 — 64.x spherical excess (curved_geometry_bridge.py L124-128)

**Before (shipped today; C1 self-attested, oracles skipped):**

```
$90°=π/2$
$A=B=C=π/2$
$sum=A+B+C=3π/2$
$E=sum−π$
$E=π/2$
```

**After (colon envelope, bare-symbolic body preserved; [MECH]: 3π/2 − π = π/2):**

```
given: family=verified_curved_geometry_64_7; triangle angles A=B=C=90°, R=1
goal: certify spherical excess computation
signals: exact finite data are exposed for independent recomputation
case: verified_curved_geometry_64_7/standard
legal_transform: verified_goal finite_leaf declared
compute: 90°=π/2
compute: A=B=C=π/2
compute: sum=A+B+C=3π/2
compute: E=sum−π
compute: E=π/2
claim: P0 structured finite data are declared
prove_leaf: L_geo verified_goal family=verified_curved_geometry_64_7
check: verified_goal data=b64:{"family":"verified_curved_geometry_64_7","case":"standard",
  "substage":"64.7","answer":"E=π/2","certifies_leaf":"L_geo",
  "check_id":"verified_curved_geometry_exact",
  "surface":"triangle angles A=B=C=90°, R=1",
  "checks":[{"op":"angle_sum_excess","angles_pi":[[1,2],[1,2],[1,2]],
             "excess_pi":[1,2]}]}
verified_by: L_geo <- verified_curved_geometry_exact
answer: E=π/2
```

New op `angle_sum_excess`: Σ angles(as rational multiples of π) − 1 == excess, exact Fractions.
The five compute lines are byte-identical to today's math minus the `$` wrap.

### 5.5 Before/after example 2 — 65.1 reciprocal_min_gate (foundations_convex.py L100-121)

**Before (shipped):**

```
$obj=f(x)=1/(x-2)$
$D={0,1,3}$
$gate:x!=2$
$f(0)=-1/2$
$f(1)=-1$
$f(3)=1$
$min=-1 at x=1$
```

**After ([MECH]: f(0)=−1/2, f(1)=−1, f(3)=1; min −1 at x=1):**

```
given: family=verified_opt_foundations_65_1; f(x)=1/(x-2), D={0,1,3}
goal: certify objective and domain gates
signals: exact finite data are exposed for independent recomputation
case: verified_opt_foundations_65_1/reciprocal_min_gate
legal_transform: verified_goal finite_leaf declared
compute: obj=f(x)=1/(x-2)
compute: D={0,1,3}
compute: gate:x!=2
compute: f(0)=-1/2
compute: f(1)=-1
compute: f(3)=1
compute: min=-1 at x=1
claim: P0 structured finite data are declared
prove_leaf: L_opt verified_goal family=verified_opt_foundations_65_1
check: verified_goal data=b64:{"family":"verified_opt_foundations_65_1",
  "case":"reciprocal_min_gate","substage":"65.1","answer":"-1 at x=1",
  "certifies_leaf":"L_opt","check_id":"verified_optimization_foundations_exact",
  "surface":"f(x)=1/(x-2), D={0,1,3}",
  "checks":[{"op":"finite_argmin_table","domain":[0,1,3],
             "excluded":[2],
             "values":[[-1,2],[-1,1],[1,1]],"min":[-1,1],"argmin":1}]}
verified_by: L_opt <- verified_optimization_foundations_exact
answer: -1 at x=1
```

New op `finite_argmin_table`: verify each value by evaluating the declared rational function
family at the domain points (family-parametric like §3.6), verify exclusion gate, min, argmin.
Note `gate:x!=2` survives verbatim inside a `compute:` line — flag-style *content* is fine; only
line *prefixes* unify.

---

## 6. Beyond 84?

**Recommendation: 84 remains the terminus of the breadth arc.** (1) 84 is the assembly cap of
the certification ladder (C3/C4); (2) marginal content breadth is worth less than closing the
verified holes: the unbuilt spec-63-70 material (probability models, stats mechanics, LA III/IV
spectral, groups/actions, rings/fields depth) that several 71-84 substages lean on
(76.4/83.1/83.8 eigen work rests on live 32-33 + 69.3 only). If wanted, that becomes **stages
85-90, a "foundations completion" band** in the unified colon DSL with this same
verified_goal-leaf pattern — cheaper than wedging it under 71-84 and it fixes the prerequisite
hole honestly. Anything past that (breadth word problems, RL-facing self-verification) belongs
to the NLP-transition spine, not this curriculum arc. → D5.

---

## 7. Open decisions for the maintainer

- **D1 — RESOLVED by your mandate.** One dialect (colon DSL); ledger retired. This plan and the
  §5 migration implement it for 63-84. (The 22-30/57 band is the other agent's implementation.)
- **D2 — b64 blob on the training surface.** A: 58-62 parity, blob trained on (zero code).
  B (recommended): format-time rewrite `data=b64:…`→`data=certified`; certifier unaffected;
  also de-risks MORPH compact-vocab exposure (§5.3).
- **D3 — 76 ODE family restriction.** Exact recompute constrains ODE generators to three
  closed-form families (§2/76). Accept (recommended — keeps sympy out of the fail-closed
  oracle path), or admit sympy?
- **D4 — Migration sequencing.** 63-70 migration as lane C after 71-84 Lane A (recommended), or
  before 71-84 so the whole 58-84 corpus is uniform prior to any new training on the band?
  Interacts with any mid-flight run's review-mix (§5.3 model-impact note).
- **D5 — Foundations-completion band 85-90** (unbuilt spec-63-70 content). Recommended yes,
  after 71-84 Lane B.
- **D6 — 84.8 fixture set.** C4 needs a pinned `stage84_formal_bridge` fixture set (Lean
  statements + hashes). Approve as a build item, or hold 84.8 at C2 initially?
- **D7 — `min_problems`/mastery.** Tables assume 150/0.96 (live 63-70 parity; 62 uses 180).
  Bump assemblies to 180?

---

## Honest status of this plan

- Pipeline contract claims: verified by reading the cited code paths (file:line throughout).
  Envelope conformance to `verify_strategy_trace` was checked rule-by-rule against
  `strategy.py:216-268` by inspection; no emitted trace has been run end-to-end because the
  71-84 generators and §3 ops do not exist yet — every example is UNVERIFIED against oracle
  until the build, by definition.
- All ported math: mechanically recomputed (python/fractions, 2026-07-10); agrees with the
  07-07 audit's [MECH] results. Ledger source lines cited for every port.
- 63-70 inventory (§5.1): grep-verified per module (dialect + zero cert lines + registration
  counts).
- Known soft spots: 76 (family-restricted ODE checks), 78.6 (partially symbolic gradients),
  84.9/84.10 (instance-level certificates on universal statements — epistemics must stay
  explicit in generator docs and answer wording).
