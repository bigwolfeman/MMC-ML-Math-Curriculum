# Family: `_ineq_builder` — stages 13.9–13.16 (olympiad_expansion.py)

## Family map

- Builder: `src/olympiad_data/generators/algebra/olympiad_expansion.py:366` (`_ineq_builder`);
  registered :1101 with lanes `core/edge/denominator/equality/boundary/zero_scale/distractor`.
- One FIXED 11-line skeleton serves all eight stages; the stage only swaps a `legal:` sentence
  and the answer constant. This is the family the trace-grammar proposal (trace-grammar-proposal.md,
  defect 3 "liturgy, not execution") was written about — this doc aligns with and extends its
  13.10 worked rewrites.

## Diagnosis (per stage, 30-seed triage)

| Stage | Skill named | ans | Reality |
|---|---|---|---|
| 13.9 | weighted AM-GM | 13 | answer `2(x+y)` has nothing to do with weighted AM-GM; no weights, no GM |
| 13.10 | Hölder | 13 | answer `(x+y)²`; Hölder never applied; `execute: (x+y)^2` from nowhere |
| 13.11 | Jensen/tangent | **1** | constant "valid tangent" |
| 13.12 | Schur/uvw | **1** | constant "two equal reduction" |
| 13.13 | SOS | **1** | constant "sum of squares" |
| 13.14 | homogenization | **1** | constant "homogeneous" |
| 13.15 | equality audit | 2 | attained/not equal — the only data-dependent verdict |
| 13.16 | family recognition | **1** | constant "valid inequality family" |

Shared-skeleton defects: `signals: <lane>; <cue>` prose; `claim: P_gap nonnegative square gap`
(never consumed); `prove_leaf: inequality_gap value=(a-b)^2=…` computed then orphaned;
`equality_attainable: witness x=y when equality is claimed` (lane-constant sentence);
questions leak internal lane names (`; lane=zero scale`) and bind `a=x, b=y` duplicates.
Five of eight stages are pure answer collapse: `answer = f(lane)`, not `f(data)`.

## Exemplar traces (new grammar; all arithmetic machine-verified)

Design principle for the whole family: **every stage's answer becomes a computed number**
(gap, slack, degree, or extremum) and the named theorem is EXECUTED on the sampled data.
Verdict-string lanes survive only inside `eq_iff`/`check` internal-consistency structure
(gap=0 ⟺ equality witness passes), per the proposal.

### 13.9 weighted AM-GM — weights actually used

Q: `For $x>0$, find the minimum of $3x + 27/x$.`

```text
<|0|> given: x>0, f(x)=3x+27/x
<|1|> goal: min f
<|2|> use: am_gm(3x, 27/x): 3x+27/x ≥ 2√(3x·27/x) = 2√81
<|3|> eval: 2√81 = 2·9 = 18
<|4|> eq_iff: 3x=27/x ← x² = 27/3 = 9 → x=3
<|5|> check: f(3) = 9+9 = 18 ✓
<|6|> answer: 18
```

Lane: constraint form.
Q: `For $x,y>0$ with $xy=36$, find the minimum of $4x+y$.`

```text
<|0|> given: x,y>0, xy=36, f=4x+y
<|1|> goal: min f
<|2|> use: am_gm(4x, y): 4x+y ≥ 2√(4x·y) = 2√(4·36)
<|3|> eval: 2√144 = 2·12 = 24
<|4|> eq_iff: 4x=y ← 4x² = 4·36/4 → x=3, y=12
<|5|> check: 3·12 = 36 ✓; f = 12+12 = 24 ✓
<|6|> answer: 24
```

(Distinct from 13.1: coefficients on BOTH terms / product constraints. Sample a·m² pairs so
√ extracts exactly; a ≤ 6, m ≤ 9.)

### 13.10 Cauchy (Engel/Hölder-lite) — adopt the proposal's two shapes; answer = gap

Compute-shaped (a≠b variant of the proposal's exemplar):

Q: `For $a=2$, $b=1$, $x=1$, $y=1$ with $x,y>0$, compute the Cauchy gap $(a^2/x+b^2/y)(x+y)-(a+b)^2$.`

```text
<|0|> given: a=2, b=1, x=1, y=1; x,y>0
<|1|> goal: (a²/x+b²/y)(x+y) − (a+b)²
<|2|> gate: x+y = 1+1 = 2 > 0
<|3|> use: cauchy[(a/√x,b/√y)·(√x,√y)]: (a²/x+b²/y)(x+y) ≥ (a+b)²
<|4|> eval: a²/x+b²/y = 4/1+1/1 = 5
<|5|> eval: (a²/x+b²/y)(x+y) = 5·2 = 10
<|6|> eval: (a+b)² = 3² = 9
<|7|> gap: 10−9 = 1 > 0
<|8|> check: a/x=b/y? 2/1 ≠ 1/1 ✗ ↔ gap 1 > 0 ✓
<|9|> answer: 1
```

Equality-shaped: the proposal's a=b=x=y=2 exemplar (gap 0, eq_iff ✓) and its prove-shaped SOS
variant `rw: a²/x+b²/y−(a+b)²/(x+y) = (ay−bx)²/(xy(x+y))` are ADOPTED as-is — the gap=0 ⟺
eq_iff-✓ internal consistency is the oracle hook. Answer = gap value (varies; 0 on the ~15%
equality stratum).

### 13.11 Jensen — midpoint convexity gap, executed (no calculus needed)

Q: `For the convex $f(x)=x^2$ with $p=2$, $q=8$, compute the Jensen gap $\frac{f(p)+f(q)}{2}-f(\frac{p+q}{2})$.`

```text
<|0|> given: f(x)=x², p=2, q=8
<|1|> goal: (f(p)+f(q))/2 − f((p+q)/2)
<|2|> eval: (p+q)/2 = 10/2 = 5; f(5) = 25
<|3|> eval: (f(2)+f(8))/2 = (4+64)/2 = 68/2 = 34
<|4|> gap: 34−25 = 9 ≥ 0
<|5|> check: (q−p)²/4 = 6²/4 = 36/4 = 9 ✓
<|6|> answer: 9
```

Q: same with p=−1, q=5 → mid 2, f=4; (1+25)/2=13; gap 9; check (5−(−1))²/4 = 9 ✓, answer 9.
(Different p,q with the same gap is fine — answer varies over samples via (q−p)²/4.)
The closed-form `check:` makes the trace self-verifying: gap must equal (q−p)²/4 exactly.

### 13.12 Schur/uvw-lite — Schur expression EVALUATED

Q: `Let $S = x(x-y)(x-z)+y(y-x)(y-z)+z(z-x)(z-y)$. Compute $S$ at $(x,y,z)=(4,2,1)$.`

```text
<|0|> given: S = x(x−y)(x−z)+y(y−x)(y−z)+z(z−x)(z−y), (x,y,z)=(4,2,1)
<|1|> goal: S(4,2,1)
<|2|> eval: 4(4−2)(4−1) = 4·2·3 = 24
<|3|> eval: 2(2−4)(2−1) = 2·(−2)·1 = −4
<|4|> eval: 1(1−4)(1−2) = (−3)·(−1) = 3
<|5|> eval: S = 24−4+3 = 23
<|6|> check: S = 23 ≥ 0 ✓ (schur t=1, x,y,z≥0)
<|7|> answer: 23
```

Second sample (3,1,1): terms 3·2·2=12, 0, 0 → S=12 (two-equal boundary appears as DATA — a
zero term — not as a verdict string). Keep a ~15% stratum at two-equal/all-equal points so the
model sees S=0 and boundary-zero terms.

### 13.13 SOS decomposition — identity executed BOTH ways

Q: `Let $q = a^2+b^2+c^2-ab-bc-ca$. Using its sum-of-squares form, compute $q$ at $(a,b,c)=(5,3,2)$.`

```text
<|0|> given: q = a²+b²+c²−ab−bc−ca, (a,b,c)=(5,3,2)
<|1|> goal: q(5,3,2)
<|2|> rw: q = ((a−b)²+(b−c)²+(c−a)²)/2
<|3|> eval: (5−3)² = 4, (3−2)² = 1, (2−5)² = 9
<|4|> eval: q = (4+1+9)/2 = 14/2 = 7
<|5|> check: 25+9+4−15−6−10 = 38−31 = 7 ✓
<|6|> answer: 7
```

Second sample (6,1,4): SOS path (25+9+4)/2 = 19; direct path 36+1+16−6−4−24 = 19 ✓.
The check line recomputes q from the ORIGINAL form — the SOS identity is verified numerically
on every sample, which is what `prove_leaf: sum of squares` pretended to assert.

### 13.14 homogenization — degree measured by a scale test; answer = degree

Q: `Is $f(x,y)=x^2+3xy$ homogeneous? Find its degree using the test point $(1,2)$ and scale $t=2$.`

```text
<|0|> given: f(x,y)=x²+3xy, test (1,2), scale t=2
<|1|> goal: homogeneity degree d
<|2|> eval: f(1,2) = 1+3·1·2 = 1+6 = 7
<|3|> eval: f(2,4) = 4+3·2·4 = 4+24 = 28
<|4|> rw: 28/7 = 4 = 2² → d=2
<|5|> check: t^d·f(1,2) = 4·7 = 28 = f(2,4) ✓
<|6|> answer: 2
```

Second sample f=x³−2xy²: f(1,2)=1−8=−7, f(2,4)=8−64=−56, ratio 8=2³ → d=3 ✓.
Non-homogeneous stratum (~15%): f=x²+3x → f(1,·)=4, f(2,·)=10, 10/4 not a power of 2 →
`answer: not homogeneous`. Degree answers ∈ {1,2,3} + reject: 4-way, data-keyed.

### 13.15 boundary/equality audit — answer = computed slack (verdict folds into eq_iff)

Q: `Audit the bound $xy \le (x+y)^2/4$ at $(x,y)=(3,7)$: compute the slack.`

```text
<|0|> given: bound xy ≤ (x+y)²/4, (x,y)=(3,7)
<|1|> goal: slack at (3,7)
<|2|> eval: xy = 3·7 = 21
<|3|> eval: (x+y)²/4 = 10²/4 = 100/4 = 25
<|4|> gap: 25−21 = 4
<|5|> eq_iff: x=y ← 3≠7 ✗ (consistent: gap>0)
<|6|> check: (x−y)²/4 = (−4)²/4 = 16/4 = 4 ✓
<|7|> answer: 4
```

Equality stratum (5,5): 25 vs 25, `gap: 25−25 = 0`, `eq_iff: x=y ← 5=5 ✓`, answer 0.
The old two-verdict answer becomes the gap=0-vs-positive dichotomy with the witness line
enforcing consistency — oracle-checkable in both directions.

### 13.16 family recognition — answer = route + executed value

Q: `For $x>0$, select the tactic in {am_gm, engel, sq_nonneg} that solves $\min\,(x + 16/x)$, and give the minimum.`

```text
<|0|> given: x>0, target min x+16/x
<|1|> goal: tactic ∈ {am_gm, engel, sq_nonneg} + min
<|2|> route: am_gm
<|3|> use: am_gm(x, 16/x): x+16/x ≥ 2√16 = 2·4 = 8
<|4|> check: x=4: 4+4 = 8 ✓
<|5|> answer: am_gm: 8
```

Q: `For $x,y>0$ with $x+y=4$, select the tactic that solves $\min\,(x^2/3 + y^2/5)$, and give the minimum.`

```text
<|0|> given: x,y>0, x+y=4, target min x²/3+y²/5
<|1|> goal: tactic ∈ {am_gm, engel, sq_nonneg} + min
<|2|> route: engel
<|3|> use: engel(x²/3, y²/5): x²/3+y²/5 ≥ (x+y)²/(3+5) = 16/8 = 2
<|4|> check: x=3/2, y=5/2: (9/4)/3+(25/4)/5 = 3/4+5/4 = 2 ✓
<|5|> answer: engel: 2
```

Q: `Select the tactic that solves $\min\,(x^2-10x+30)$ over all real $x$, and give the minimum.`

```text
<|0|> given: x∈R, target min x²−10x+30
<|1|> goal: tactic ∈ {am_gm, engel, sq_nonneg} + min
<|2|> route: sq_nonneg
<|3|> rw: x²−10x+30 = (x−5)²−25+30 = (x−5)²+5
<|4|> check: f(5) = 25−50+30 = 5 ✓
<|5|> answer: sq_nonneg: 5
```

Selection is forced by goal SHAPE (reciprocal pair / fixed-sum quotient / free quadratic) —
this is the `route:` op doing the transfer work `signals:` claimed to do, with the tactic then
actually executed. Composite answer `route: value` keeps both selection and execution graded.

## Lane redesign

- The 7 lanes (`core/edge/denominator/equality/boundary/zero_scale/distractor`) collapse into
  sampling strata: ~70% generic values, ~15% equality/boundary points (gap=0, two-equal Schur,
  degenerate), ~15% reject/mismatch (13.14 non-homogeneous; 13.16 could add a "no listed
  tactic applies" distractor if desired — flag for the maintainer, not designed here).
- Lane-constant verdict answers DIE in all of 13.11–13.14, 13.16. 13.15's verdict folds into
  the gap/eq_iff pair.
- `claim:`/`prove_leaf:`/`equality_attainable:`/`signals:` skeleton lines all die; the
  gap-consumption rule (grammar rule 4) is satisfied because the gap IS the answer or is
  checked against a closed form.
- Magnitude: all operands ≤ 12, answers ≤ 4 digits by construction.

## Coverage report

- 13.9–13.16 was one skeleton pretending to be eight stages. After redesign each stage has
  real distinct content, but 13.9 (weighted AM-GM) and 13.1 overlap heavily — keep 13.9's
  distinct axes (weights on both terms, product constraint) or fold 13.9 into 13.1 and free
  a slot for a MISSING skill: **chained two-theorem inequalities** (e.g. AM-GM inside a
  Cauchy bound), which nothing in 13.x teaches.
- 13.10's prove-shaped SOS variant (proposal) and 13.13 are near-duplicates once both are
  executed — acceptable (different identities), but implementation could share the builder.
- The band still never teaches triangle inequality or absolute-value bounds beyond 13.7 —
  noted in the 13.1–8 doc.

## Cert-oracle notes

- Stage-keyed checkers in `_check_stage13_strategy` (oracles/algebra.py:467-481):
  - 13.9 expects `2(x+y)` from `given: … x=(x), y=(y)` → expected function changes entirely
    → **ORACLE-UPDATE** (parse f's coefficients from given; expected 2√(a·k) with the
    equality witness recheck, mirroring the 13.1 refutation pattern).
  - 13.10 expects `(x+y)²` → **ORACLE-UPDATE** (recompute the gap from a,b,x,y — full
    recomputation is trivial and closes the "oracle mirrors generator" trap).
  - 13.15 expects attained/not equal → **ORACLE-UPDATE** (expected slack (x−y)²/4; also
    assert gap==0 ⟺ eq_iff ✓ from the trace lines — refute on inconsistency).
- 13.11/13.12/13.13/13.14/13.16 have **no stage-keyed oracle today** (constant answers made
  one pointless). All five new designs are recomputable from the question alone → NEW
  checkers are cheap and should be added with the rewrite (this family goes from
  5/8 unverifiable to 8/8 verifiable).
- `_check_inequality_gap_leaf` / `_check_theorem_precondition_rejection_leaf`
  (oracles/algebra.py:690ff) key on `prove_leaf:`/`reject:` lines that no longer exist →
  **ORACLE-UPDATE or retire**; the gap they certified is now the graded answer itself.
- `route:` is already in the trace_dsl closed vocabulary — no NEW-OP required anywhere in
  this family.
