# Family 21 — Deep Geometry Synthesis (21.1–21.15)

## 1. Family map

One builder file, one class per substage:
`src/olympiad_data/generators/geometry/synthesis_deep.py` — 21.2 :170, 21.3 :227,
21.4 :287, 21.5 :344, 21.7 :466, 21.8 :551, 21.9 :619, 21.14/21.13 tail, 21.15
:~1090. Shared question helper `_geo_question` :84, shared `_req` liturgy
skeleton :56.

Answer entropy split (triage): **numeric lanes healthy** — 21.1 (16), 21.6 (13),
21.9 (15), 21.10 (11), 21.11 (9), 21.12 (14), 21.13 (8), 21.14 (12);
**prove/construct lanes collapsed** — 21.2 (1), 21.3 (2), 21.4 (2), 21.5 (2),
21.7 (2), 21.8 (2), 21.15 (1).

## 2. Diagnosis

**The question hands over the datum the proof should produce.** 21.2
equal-products: the generator computes `pd = PA·PB/PC` (:185) and then PRINTS PD
in the question (:201) — so the trace re-states four given lengths, declares the
converse theorem, and answers the constant string `cyclic(A,B,C,D)`. The only
mathematical act (deriving PD) happens off-trace, in the generator.

**Decorative sampled data.** 21.7 samples `angle(DME)=θ` (:476) and never uses
it — no line consumes θ; both lanes end in constant membership verdicts.
21.15 samples θ, computes `opposite=180−θ`, prints both in the question,
answers `"assembled"`.

**Hardcoded configurations.** 21.8 Simson: all four problem_types use frozen
coordinate configs (`A=(0,0), B=(2,0), C=(0,2), P=(2,2)` :575–597); the feet
`X=(1,1),Y=(0,2),Z=(2,0)` are baked strings. (Math verified correct — but it is
one flashcard per lane.)

**Orphan lemmas in 21.15.** `claim: L_gate …` + `depends_on: L_gate <- {P0,L_angle}`
is declared and never assembled (`assemble: target <- {L_angle}`) — an orphan
node in the shipped proof DAG; the "tangent" lane contains no tangent, just the
word in a label.

**Liturgy skeleton.** `_req` emits `signals:`/`legal_transform:`-class prose per
trace; `precondition_check:` payloads like
`theorem_application_single_nondegenerate_cyclic_angle_case=true` are
sentence-atoms.

## 3. Exemplar traces

The healthy numeric lanes (21.1/21.6/21.9–21.14) need only payload discipline
(strip `_req` prose, keep the `derive_property:` equation lines that the
geometry oracles parse). The collapsed lanes get the family-17 inversion:
**the trace derives the datum the generator currently gives away.**

### 21.2 prove-cyclic → compute the forcing length

Q: *"Chords $AB$ and $CD$ meet at $P$ with $PA=8$, $PB=15$, $PC=10$. Find $PD$ so that $A,B,C,D$ are concyclic."*

```text
<|0|> given: AB∩CD=P; PA=8, PB=15, PC=10
<|1|> goal: PD forcing cyclic(A,B,C,D)
<|2|> gate: P∉{A,B,C,D}, AB≠CD
<|3|> use: intersecting_chords_converse(P): PA·PB=PC·PD
<|4|> eval: 8·15=120
<|5|> rw: 10·PD=120 → PD=12
<|6|> check: 10·12=120 ✓
<|7|> answer: 12
```

(Verified: 8·15=120=10·12.) The prove-shaped verdict lane (all four lengths
given, answer `cyclic(A,B,C,D)`) survives at ≤15% edge weight, plus a REJECT
twin (`eval: 8·15=120≠10·13=130 ✗` → answer `not cyclic, 120≠130`) so the
verdict is a function of data.

### 21.3 tangent/parallel → compute the certificate value

Q: *"$P$ outside a circle; a secant meets it at $B$ then $C$ with $PB=4$, $PC=25$. Find the length $PA$ for which $PA$ is tangent."*

```text
<|0|> given: secant P-B-C; PB=4, PC=25
<|1|> goal: tangent length PA
<|2|> gate: 0<4<25
<|3|> use: tangent_secant_converse: PA²=PB·PC
<|4|> eval: 4·25=100
<|5|> rw: PA=√100=10
<|6|> check: 10²=100=4·25 ✓
<|7|> answer: 10
```

(Verified.) Q-B (parallel): *"$\angle(l,t)=63°$, $\angle(m,t)=71°$: compute the directed-angle difference and decide $l\parallel m$."*
→ `eval: 71−63=8° (mod 180)`, `check: 8≠0 ✗`, `answer: 8° — not parallel`;
equal-angle samples give `0° → parallel(l,m)`. Answer = computed difference.

### 21.4/21.5 constructions → numeric witness answers

21.4 midpoint: *"AB=98: construct the midpoint X; report AX."* →
`rw: AX=98/2=49`, `check: 49+49=98 ✓`, `answer: 49`.
21.5 foot: *"P=(7,5), line y=0: construct the foot H; report H."* →
`eval: H=(7,0)`, `check: PH ⊥ y=0, PH=5 ✓`, `answer: (7,0)`. Both vary with
sampled data; the construct-verdict strings die.

### 21.7 Miquel → executed on a rational instance (fully verified this session)

Q: *"$A=(0,0)$, $B=(4,0)$, $C=(0,4)$; $F=(1,0)$ on $AB$, $E=(0,2)$ on $CA$, $D=(3,1)$ on $BC$. Find the Miquel point $M$ (second intersection of circles $AEF$ and $BFD$) and certify $M\in$ circle$(CDE)$."*

```text
<|0|> given: A=(0,0), B=(4,0), C=(0,4); F=(1,0), E=(0,2), D=(3,1)
<|1|> goal: M = circle(AEF)∩circle(BFD)∖{F}; M∈circle(CDE)
<|2|> fact F1: circle(AEF): center=(1/2,1), r²=5/4  [eval]
<|3|> fact F2: circle(BFD): center=(5/2,−1/2), r²=5/2  [eval]
<|4|> rw: radical axis: 4x−3y=4  [F1] [F2]
<|5|> eval: sub into F1 → 5x²−13x+8=0 → x=1 (F), x=8/5
<|6|> eval: M=(8/5, 4/5)
<|7|> fact F3: circle(CDE): center=(2,3), r²=5  [eval]
<|8|> check: (8/5−2)²+(4/5−3)²=4/25+121/25=5 ✓  [F3]
<|9|> answer: M=(8/5, 4/5)
```

Every number recomputed by hand: centers equidistant from their three points
(5/4, 5/2, 5); radical axis contains F (4−0=4) and M (32/5−12/5=4); quadratic
5x²−13x+8=(x−1)(5x−8); membership 125/25=5. The generator samples D,E,F with
small rational parameters on the sides of a right triangle → M varies, answer
varies, and Miquel's theorem is *demonstrated*, not narrated. Keep the
`precondition_check: theorem=… required={…} known={…}` ledger line
(theorem_preconditions certifies it today).

### 21.8 Simson → parameterize the frozen config

Family: $A=(0,0)$, $B=(b,0)$, $C=(0,c)$, $P=(b,c)$ — P is ALWAYS on the
circumcircle (BC is a diameter; center $(b/2,c/2)$). Feet: $Z=(b,0)$, $Y=(0,c)$,
$X=(b³/(b²+c²),\,c³/(b²+c²))$, all on line $x/b+y/c=1$ (verified symbolically
and at b=c=2 → X=(1,1), matching the current hardcode).

Q: *"$A=(0,0)$, $B=(4,0)$, $C=(0,2)$, $P=(4,2)$. Compute the pedal feet of $P$ and the foot $X$ on $BC$; verify Simson collinearity."*

```text
<|0|> given: A=(0,0), B=(4,0), C=(0,2), P=(4,2)
<|1|> goal: feet Y,Z,X; collinear?
<|2|> gate: P on circumcircle: center=(2,1), 4+1=5=r² ✓
<|3|> eval: Z=foot(P,AB)=(4,0); Y=foot(P,CA)=(0,2)
<|4|> eval: X=foot(P,BC)=(4³/20, 2³/20)=(16/5, 2/5)
<|5|> rw: BC: x/4+y/2=1
<|6|> check: 16/20+2/10=4/5+1/5=1 ✓ X∈BC, Z,Y∈BC
<|7|> answer: X=(16/5, 2/5)
```

(Verified: 64/20=16/5, 8/20=2/5; 16/5/4=4/5, (2/5)/2=1/5.) Answer varies with
(b,c). Degenerate note: in this family the Simson line is BC itself — fine for
the certificate; the anti-Simson lane should be retired (its "parallel
relation" line is pure declaration) unless someone designs a computed surface.

### 21.15 multi-lemma assembly → concluded angle, no orphans

Q: *"$ABCD$ cyclic with $\angle A=100°$. Assemble the opposite-angle leaf and the exterior-angle leaf; report $\angle C$ and the exterior angle at $C$."*

```text
<|0|> given: cyclic(ABCD); ∠A=100°
<|1|> goal: ∠C, ext∠C
<|2|> use: cyclic_opposite(ABCD): ∠A+∠C=180°
<|3|> fact L_opp: ∠C=180−100=80°  [cyclic_opposite]
<|4|> fact L_ext: ext∠C=180−80=100°=∠A  [supplement]
<|5|> check: 100+80=180 ✓  [L_opp] [L_ext]
<|6|> answer: ∠C=80°, ext∠C=100°
```

(Verified.) Both lemmas are consumed; the answer is a function of θ. If the
long assembly form is retained for proof_graph C3, the same content expands to
claim/lemma/depends_on/verified_by lines — but then the step budget must be
raised (current 21.15 wraps at 19 steps); see family_19 §6 compressed form.

## 4. Lane redesign

- **Invert** (question stops giving away the derived datum): 21.2, 21.3.
- **Numeric witnesses**: 21.4, 21.5 (construction verdict strings die).
- **Execute**: 21.7 (rational Miquel), 21.8 (parameterized Simson family).
- **De-orphan + computed answer**: 21.15.
- **Keep, payload-discipline only**: 21.1, 21.6, 21.9–21.14 (already varied;
  strip `_req` prose atoms; keep `derive_property: equation=…` — oracle-parsed).
- **Reject lanes** (≤15%): non-cyclic 21.2, non-parallel/non-tangent 21.3 — the
  verdict must be reachable from the arithmetic shown, both polarities sampled.

## 5. Coverage report

- **No angle chasing anywhere in 21.** Every angle lane is a single theorem
  application. A 2–3 step chase (inscribed → central → tangent-chord chained on
  one circle with sampled arcs) is the biggest missing skill for a "synthesis"
  stage; stage 27.4/27.6 cover single steps only.
- **Power of a point exists in three costumes** (21.2 products, 21.3 tangent,
  27.8) but the radical-axis idea appears only inside my 21.7 exemplar —
  consider promoting radical axis to its own lane (it certifies via the same
  `verified_goal` ops).
- 21.8's four problem_types are one theorem; after parameterization two lanes
  suffice (feet computation; collinearity certificate).
- Spiral similarity (21.6) and homothety (21.12) are healthy but never
  *composed*; a two-map lane (homothety then rotation → one spiral) would make
  21.15 a real synthesis target.

## 6. Cert-oracle notes

- `geometry_cyclic_angle_relation`, `geometry_directed_angle`,
  `geometry_inversion_formula`, `geometry_spiral_similarity`,
  `geometry_homothety_scale` (oracles/geometry.py): all parse
  `given:`/`derive_property: equation=…`/`check: final …` surfaces — the
  exemplars keep equation-bearing `derive_property`/`eval` lines; **verify the
  exact regexes at implementation** (TRACES.md flags spiral/homothety as
  surface-match risks; same caution here).
- `_cyclic_power_check` requires `goal: cyclic(A,B,C,D)` + `PA=…, PB=…, PC=…,
  PD=…` in given + product equation. The 21.2 *compute-PD* lane no longer has
  PD in `given:` → **ORACLE-UPDATE**: extend the check to recompute PD from the
  answer line, or keep the verdict lane as the oracle-certified sibling.
- 21.7/21.8 coordinate certificates are natural `verified_goal` payloads
  (`concyclic_det`, `det_zero`, `distance2`) — NEW-OP/GATE-EXT per TRACES.md
  §8/A.2; until that lands they are C1 trace-shape only. Do not claim otherwise.
- `theorem_preconditions` ledger lines (21.7, 21.15): KEEP-PARSEABLE (works on
  any stage today).
