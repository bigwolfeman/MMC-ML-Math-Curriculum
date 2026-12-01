# Band D — Stages 58.x–62.x (verified_goal "Verified Capstone" band)

Builders: `_geometry_data`/`_inequality_data`/`_fe_data`/
`_combinatorics_data`/`_mixed_data`, verified_goal.py:187-478.
Shared defects apply — this file is where they are at their worst.

## 1. Band-level diagnosis: 58–61 are structurally empty

Triage: **58, 59, 60 are 11/11 answer-constant; 61 is 8/11.** This is not
sampling bad luck; it is arithmetic in the source:

- 58.1 constructs A=(0,0), B=(s,s), C=2B — det is 0 **by construction**
  for every non-reject sample → answer `collinear` always
  (verified_goal.py:193-202). The reject branch that would vary it is
  unreachable in training (defect D4).
- 58.2/.2.2/.2.3/.2.4 — four titled substages ("Tangent Radius", "Chord
  Angle", "Diameter Right-Angle") run the SAME code path building a
  tangent configuration that always passes → `circle_gate` always.
- 59.2.x "equality witness": x=y=value for every non-reject case → gap 0 →
  `attained` always. The AM-GM/Cauchy titles never touch AM-GM or Cauchy.
- 60.x: substitution tables built legal by construction → `legal`,
  `single_valued`, `affine`, `f0=0` constants. 60.4's reject branch
  changes a=2 but the answer stays `affine` — the reject lane doesn't
  even reject (D6).
- 61.2.3 answers the string `tree_edge_count` — the *name* of the
  quantity — for every sample.
- 62.x has varied answers (ans=4) but they are copy-tasks: `residue=3`
  printed in the question, answer `3` (dump band_62/stage_62.2.md), and
  every 62 trace is 14 lines, wrapping step tokens to `<|3|> answer:`
  (defect D5, all lanes).

The `_question` templates compound it: hash-picked flavor words produce
"Resolve the predicate exact substitution legality record for …" — no
mathematical question is ever asked.

## 2. The design call the maintainer must make (surfaced per brief §5)

As charted, 58–61 duplicate 48–49 (geometry), 44–45 (inequalities), 46–47
(FE), 41–43 (combinatorics) in a second dialect with LESS variety — the
"verified" delta is only the b64 payload, which is D1 noise. Two honest
options:

- **Option A (recommended): rebuild 58–62 as the assembly tier.** Charter:
  every problem is a 2–3 leaf chain with an explicit handoff (`fact Fk:` →
  cited consumption), per-domain in 58–61, cross-domain in 62. This is the
  only thing the 4x–5x band does NOT teach, it matches the "capstone"
  intent, and it is what C3 assembly certification wants to see. Substage
  count shrinks: 58–61 keep ~4 substages each (leaf+leaf compositions,
  edge-reject lane inside each), 62 keeps 5 (pairwise domain crosses +
  one 3-leaf).
- **Option B: fold 58–61 into their 4x–5x families** and keep only 62.
  Cheaper, loses the per-domain assembly rung between "single leaf" and
  "cross-domain".

Exemplars below assume Option A. All are ≤10 lines — the assembly liturgy
(`lemma/depends_on/assemble`) is replaced by `fact`/citation, so D5
disappears without touching the formatter.

## 3. Exemplar traces (arithmetic verified)

### 58.x geometry — leaf: collinearity with a REAL verdict

Q: "A=(1,1), B=(3,4), C=(5,8). Compute the collinearity determinant of
(A,B,C) and state the verdict."
```text
<|0|> given: A=(1,1), B=(3,4), C=(5,8)
<|1|> goal: det(B−A, C−A); collinear?
<|2|> eval: B−A=(2,3), C−A=(4,7)
<|3|> eval: det=2·7−3·4=14−12=2
<|4|> gate: 2≠0 → not collinear
<|5|> check: 2·7=14, 3·4=12 ✓
<|6|> answer: 2
```
Collinear sample: A=(0,0), B=(2,3), C=(4,6): det=2·6−3·4=0 → answer 0.
Answer = the determinant (varies over Z, 0 ⟺ collinear) — verdict is
derivable, entropy is real.

### 58.2.4 Thales / diameter right-angle (now actually about angles)

Q: "AB is a diameter of the circle centered O=(0,0) with r=5, A=(−5,0), B=(5,0). C=(3,4) lies on the circle. Compute CA·CB."
```text
<|0|> given: O=(0,0), r=5, A=(−5,0), B=(5,0), C=(3,4)
<|1|> goal: CA·CB
<|2|> gate: |OC|²=3²+4²=9+16=25=r² ✓
<|3|> eval: CA=A−C=(−8,−4)
<|4|> eval: CB=B−C=(2,−4)
<|5|> eval: CA·CB=(−8)·2+(−4)(−4)=−16+16=0
<|6|> use: thales(A,B,C): C on circle → ∠ACB=90°
<|7|> check: 0=0 ✓
<|8|> answer: 0
```
Off-circle sample C=(3,5): gate |OC|²=34≠25 ✗ → reject lane, answer
`off_circle:34` (the failed gate VALUE is the answer — varied).

### 58.3 power of a point (title finally honored)

Q: "Circle centered O=(0,0), r=5. Compute the power of P=(7,1)."
```text
<|0|> given: O=(0,0), r=5, P=(7,1)
<|1|> goal: pow(P)=|OP|²−r²
<|2|> eval: |OP|²=7²+1²=49+1=50
<|3|> eval: r²=25
<|4|> rw: pow=50−25=25
<|5|> gate: 25>0 → P outside
<|6|> check: 50−25=25 ✓
<|7|> answer: 25
```

### 58.5 geometry assembly (two leaves, handoff)

Q: "A=(2,3), B=(8,7). Let M be the midpoint of AB. Compute |OM|² for
O=(0,0)."
```text
<|0|> given: A=(2,3), B=(8,7), O=(0,0)
<|1|> goal: |OM|², M=midpoint(A,B)
<|2|> fact F1: M=((2+8)/2,(3+7)/2)=(5,5)  [midpoint]
<|3|> eval: |OM|²=5²+5²=25+25=50  [F1]
<|4|> check: 2M=(10,10)=A+B=(2+8,3+7) ✓
<|5|> answer: 50
```

### 59.2 AM-GM equality gap (actually varied)

Q: "For x=3, y=7 compute the AM-GM gap (x+y)²−4xy and decide whether
equality holds."
```text
<|0|> given: x=3, y=7
<|1|> goal: gap=(x+y)²−4xy; equality?
<|2|> eval: (3+7)²=10²=100
<|3|> eval: 4·3·7=84
<|4|> gap: 100−84=16
<|5|> eq_iff: x=y ← 3≠7 ✗
<|6|> check: (3−7)²=(−4)²=16 ✓
<|7|> answer: 16
```
Equality sample x=y=5: gap=100−100=0, eq_iff 5=5 ✓ → answer 0. Internal
consistency (gap=0 ⟺ eq_iff pass) is oracle-checkable and varies with the
sample — same construction as the proposal's 13.10 rewrite.

### 59.4 bounded extremal search (min shifts with the interval)

Q: "Minimize (x−3)²+2 over integers x in [−1,2]."
```text
<|0|> given: f(x)=(x−3)²+2, x∈[−1,2]∩Z
<|1|> goal: min f
<|2|> gate: vertex x=3∉[−1,2] → check boundary
<|3|> eval: f(2)=(2−3)²+2=1+2=3
<|4|> eval: f(−1)=(−1−3)²+2=16+2=18
<|5|> rw: min=3 at x=2
<|6|> check: f(1)=4+2=6>3 ✓
<|7|> answer: 3
```
Interior sample [−1,5]: vertex 3∈ → f(3)=2 → answer 2. The
vertex-in/out-of-interval branch makes the answer a real function of both
parameters (current code: constant 0).

### 60.3/60.5 finite FE table with composition query

Q: "f on {0,1,2} is given by f(0)=2, f(1)=0, f(2)=1. Compute f(f(0))."
```text
<|0|> given: f:{0,1,2}→{0,1,2}, f={0↦2,1↦0,2↦1}
<|1|> goal: f(f(0))
<|2|> gate: inputs {0,1,2} each ×1 ✓
<|3|> inv: f(0)=2
<|4|> inv: f(2)=1
<|5|> rw: f(f(0))=1
<|6|> check: 2∈{0,1,2}, 1∈{0,1,2} ✓
<|7|> answer: 1
```
Orbit sample: iterate 3 times from 1: 1→0→2→1 → answer 1 (with three
`inv:` lines). Reject lane: table {0↦2,0↦1,…} →
`gate: 0 mapped twice ✗` → answer `not_a_function`.

### 60.2.2 oddness transport (was: constant "f0=0")

Q: "f is odd on Z and f(5)=8. Compute f(−5)+f(0)."
```text
<|0|> given: f odd, f(5)=8
<|1|> goal: f(−5)+f(0)
<|2|> use: odd: f(−x)=−f(x)
<|3|> sub: x=5 → f(−5)=−8
<|4|> sub: x=0 → f(0)=−f(0) → 2f(0)=0 → f(0)=0
<|5|> eval: −8+0=−8
<|6|> check: f(−(−5))=−f(−5)=8=f(5) ✓
<|7|> answer: −8
```
The f(0)=0 derivation (the old lane's entire content) is now ONE LINE of a
varied-answer problem — the degenerate lane folded into the family exactly
as the grammar proposal prescribes for 14.5.

### 60.4 affine fit (answer = the parameters)

Q: "f on {0,1,2} has table f(0)=3, f(1)=5, f(2)=7. Find a,b with
f(x)=ax+b."
```text
<|0|> given: f={0↦3,1↦5,2↦7}
<|1|> goal: a,b with f(x)=ax+b
<|2|> sub: x=0 → b=3
<|3|> sub: x=1 → a+3=5 → a=2
<|4|> check: 2·2+3=7=f(2) ✓
<|5|> answer: 2,3
```
Non-affine sample {0↦3,1↦5,2↦8}: check 2·2+3=7≠8 ✗ → answer `not_affine`
(reject lane, ≤15%).

### 61.1 derangements via inclusion–exclusion ledger

Q: "How many permutations of 4 items leave no item fixed?"
```text
<|0|> given: n=4
<|1|> goal: D_4
<|2|> use: incl_excl: D_4=Σ_{k≤4}(−1)^k·C(4,k)·(4−k)!
<|3|> eval: 24−4·6=24−24=0
<|4|> eval: +6·2=12, −4·1=−4, +1
<|5|> rw: D_4=0+12−4+1=9
<|6|> check: D_4=4·D_3+? no — use D_4=3·(D_3+D_2)=3·(2+1)=9 ✓
<|7|> answer: 9
```
(Recurrence check D_n=(n−1)(D_{n−1}+D_{n−2}): 3·(2+1)=9 ✓ — an
independent identity, not a restatement.) D_5=44 for the second sample.

### 61.2 handshake feasibility (verdict + computed edge count)

Q: "Does a 3-regular graph on 5 vertices exist? If yes, how many edges?"
```text
<|0|> given: n=5, k=3
<|1|> goal: exists? edge count
<|2|> gate: k=3≤n−1=4 ✓
<|3|> eval: nk=5·3=15
<|4|> gate: 2∤15 ✗ → handshake fails
<|5|> qed: Σdeg=2|E| forces even nk
<|6|> answer: none
```
Feasible sample n=6, k=3: nk=18, |E|=18/2=9 → answer 9. Answer ∈
{counts} ∪ {none}: varied and computed.

### 61.4 Burnside

Q: "A group of order 2 acts with fix(e)=16 and fix(g)=4. Count the
orbits."
```text
<|0|> given: |G|=2, fix(e)=16, fix(g)=4
<|1|> goal: #orbits
<|2|> use: burnside: #orbits=(16+4)/|G|
<|3|> eval: 16+4=20
<|4|> rw: 20/2=10
<|5|> check: 2∣20 ✓
<|6|> answer: 10
```

### 62.2 NT→algebra handoff (assembly, ≤10 lines, no token wrap)

Q: "Let x be the smallest nonnegative solution of x≡2 (mod 5), x≡3 (mod 7). Compute x mod 4."
```text
<|0|> given: x≡2 (mod 5), x≡3 (mod 7), target mod 4
<|1|> goal: x mod 4
<|2|> rw: x=7k+3; 7k+3≡2 (mod 5) → 2k≡4 → k≡2 (mod 5)
<|3|> fact F1: x=7·2+3=17  [crt]
<|4|> eval: 17=4·4+1  [F1]
<|5|> rw: 17≡1 (mod 4)
<|6|> check: 17=3·5+2 ✓; 17=2·7+3 ✓
<|7|> answer: 1
```
(Verified: min solution 17; 17 mod 4 = 1.)

### 62.3 geometry→algebra handoff

Q: "A=(1,2), B=(4,6). Let d²=|AB|². Find the positive root of x²=d²."
```text
<|0|> given: A=(1,2), B=(4,6)
<|1|> goal: x>0 with x²=|AB|²
<|2|> eval: |AB|²=(4−1)²+(6−2)²=9+16=25
<|3|> fact F1: d²=25  [dist]
<|4|> rw: x²=25 → x=±5  [F1]
<|5|> gate: x>0 → x=5
<|6|> check: 5²=25 ✓
<|7|> answer: 5
```

### 62.7 three-leaf assembly

Q: "Let c=C₃ (Catalan). Let x solve x≡c (mod 4) with 0≤x<4. Compute x²."
```text
<|0|> given: c=C_3, modulus 4, target x²
<|1|> goal: x², x=c mod 4
<|2|> eval: C_3=C(6,3)/4=20/4=5
<|3|> fact F1: c=5  [catalan]
<|4|> eval: 5=1·4+1 → x=1  [F1]
<|5|> fact F2: x=1  [mod]
<|6|> eval: x²=1·1=1  [F2]
<|7|> check: 20/4=5 ✓; 5−1=4 ✓
<|8|> answer: 1
```
(C₃=5 ✓.) Three leaves (catalan → mod → square), each `fact` cited by its
consumer, 9 lines — C3-assembly-shaped without the liturgy.

## 4. Lane redesign summary

| Old | Disposition |
|---|---|
| 58.1 | keep — answer = determinant value, points actually sampled |
| 58.2, 58.2.1–.4 | 4 substages → 2: circle-membership+tangency (dot product answer) and Thales/chord-angle (dot answer); reject = off-circle gate with the failed value as answer |
| 58.3 | rebuilt as power-of-a-point (title honored) |
| 58.4 | midpoint/auxiliary — answer = the constructed point |
| 58.5 | assembly (midpoint→distance², power→secant) |
| 58.6/58.7 | die as substages; rejection and handoff are lanes of every family |
| 59.1 | keep — answer = evaluated flipped/preserved inequality with numbers |
| 59.2.1–.4 | fold into 59.2 gap family (AM-GM & Cauchy gap lanes; eq_iff on data) |
| 59.3 | normalization — answer = normalized fraction tuple |
| 59.4 | vertex-vs-boundary minimization (answer varies) |
| 59.5–.7 | die as substages; assembly lane inside 59 |
| 60.1/60.2.x | fold into one substitution-legality family; answers = produced equation values; 60.2.2 → oddness transport (varied) |
| 60.3/60.5 | table + composition/orbit queries (answers = values) |
| 60.4 | affine fit — answer = (a,b) or not_affine |
| 60.6/60.7 | die as substages (reject/handoff lanes) |
| 61.1 | keep — incl-excl ledger, recurrence check |
| 61.2.x | fold into one feasibility family: answer = edge count or none (regular/bipartite/tree/degree-sequence as lanes) |
| 61.3 | partition classes — answer = class sizes `3,3,2` |
| 61.4/61.5 | keep — Burnside / Catalan computed |
| 61.6/61.7 | die as substages |
| 62.1–62.7 | keep 5: four pairwise domain crosses + one 3-leaf; all answers computed, chains cited via `fact`, ≤10 lines |

## 5. Cert-oracle notes (58–62) — includes a cross-band coupling warning

- `oracles/verified_goal.py` recomputes payload ops exactly (det_zero,
  distance2, mod, catalan, burnside, partition, …) and binds
  payload.answer == problem.answer, payload.surface ⊂ question∪trace.
  It grants **C2_PROOF_LEAF** on success. Under the rewrite:
  **ORACLE-UPDATE** — recompute from the question surface (now complete)
  and check the trace's `eval:`/`gap:`/`check:` lines. Legacy op bodies
  are donors.
- **Cross-band coupling (do not break):** the same module serves stage 27
  (`verified_geometry_predicates`: concyclic_det, directed_angle_eq,
  tangent_line_circle, ratio_product_one, cross_ratio_eq,
  similar_orientation) and stages 71–84 (breadth `_ops_*` tables) on the
  SAME b64 surface. Removing 58–62 entries from `_CHECK_IDS` is isolated;
  removing the b64 decode path is a cross-band decision. Coordinate.
- **Self-certification trap (worse than the brief's FE-oracle trap):** the
  oracle recomputes checks, but checks AND answer come from the same
  generator dict — a wrong generator certifies itself (the 12.9 "oracle
  theater" pattern from the 12-22 cert audit). Question-recompute closes
  this: the oracle must derive the expected answer from the question
  alone and only then look at the trace.
- `certifier._requires_proof_assembly_level` gates C3 by structural
  assembly detection on some roots; if 62.x keeps `*_proof_assembly`
  problem_types, the new `fact/cite` surface must be registered as an
  assembly signature (NEW-OP `assembly_citation_graph`: every `fact Fk`
  cited, ≥2 leaves, answer consumes the last fact) — this replaces the
  `depends_on/assemble` liturgy the detector presumably matches today.
- verified_goal traces also emit `verified_by: L_x <- <check_id>` — grep
  shows no other consumer parsing that line
  (KEEP-PARSEABLE not required; safe to delete).
