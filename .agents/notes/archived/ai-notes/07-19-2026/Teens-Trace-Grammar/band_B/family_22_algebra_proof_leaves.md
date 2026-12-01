# Family 22 — Algebra/FE Proof Leaves (22.1–22.12)

## 1. Family map

ONE builder emits all twelve substages:
`src/olympiad_data/generators/algebra/olympiad_expansion.py::_stage22_builder`
(:963–1031), leaf table `_stage22_leaf_lines` (:775–960), spec table :1083–1094.
(File is working-tree-modified; the routing of prose lanes through certified
core atoms and the assembled-ids fix at :988–995 are the current baseline.)

TRACES.md's resequencing keeps 22 "unchanged" *positionally* — it does not
redesign 22's content. Content redesign is therefore this document's job; the
conventions (colon DSL, typed leaves, `verified_by:` binding) follow TRACES §2.5.

## 2. Diagnosis

**12/12 answer collapse, hardcoded.** `answer = "proof leaf assembled"` (:975)
for every lane of every substage.

**Seven substages are one flashcard.** 22.1, 22.2, 22.3, 22.4, 22.5, 22.10,
22.11 all route to the same `(a-b)²` gap leaf (:776–824). The titles promise
homogenization, uvw normalization, Jensen/tangent-line, SOS, equality audit,
mixed bounds, distractor rejection — none of that mathematics exists in any
trace. Likewise 22.6/22.7/22.9 are one affine-value leaf (:826–873).

**Phantom certificates.** Grepped `certification/`:
`verified_by: L1 <- algebra_homogenized_gap` (:786), `fe_domain_substitution`
(:838), `fe_existence_uniqueness` (:846), `branch_repair_mod3` (:936) cite
oracles that DO NOT EXIST. The trace asserts external verification that no code
performs — cert theater of exactly the class the 12-22 audit hunted.

**Magic jumps.** 22.8 computes the orbit off-trace (:876–881) and emits only
`prove_leaf: L1 finite_table target=f^4(1) value=2`; the iteration is never
shown.

**Lane leakage without content.** `claim: requested_lane=edge;
certified_leaf_lane=core` (:1002) — internal routing bookkeeping in the target
channel.

## 3. Exemplar traces (every title made real, every answer computed)

### 22.1 homogenize then inequality

Q: *"$a=5$, $b=1$, $s=a+b$. Homogenize $a^2+b^2 \ge s^2/2$ and report the gap."*

```text
<|0|> given: a=5, b=1; s=a+b
<|1|> goal: a²+b²−s²/2
<|2|> rw: a²+b²−(a+b)²/2 = (a−b)²/2
<|3|> eval: (5−1)²/2=16/2=8
<|4|> gate: 8≥0
<|5|> check: 25+1−36/2=26−18=8 ✓
<|6|> answer: 8
```

(Verified: identity 2(a²+b²)−(a+b)²=(a−b)²; instance 26−18=8.)

### 22.2 normalize then uvw (symmetric reduction, executed)

Q: *"$a=3$, $b=2$. Normalize to $p=a+b$, $q=ab$ and reduce $a^2+b^2$."*

```text
<|0|> given: a=3, b=2
<|1|> goal: a²+b² via (p,q)
<|2|> rw: p=a+b, q=ab; a²+b²=p²−2q
<|3|> eval: p=3+2=5; q=3·2=6
<|4|> eval: 25−2·6=25−12=13
<|5|> check: 9+4=13 ✓
<|6|> answer: 13
```

(Verified.) Extends to three variables (p,q,r → a²+b²+c²=p²−2q) at higher
difficulty tiers — the honest "uvw-lite".

### 22.3 Jensen / tangent-line trick

Q: *"$f(x)=x^2$, tangent at $x=1$: prove $x^2\ge 2x-1$ and report the gap at $x=4$."*

```text
<|0|> given: f(x)=x²; tangent at x=1; x=4
<|1|> goal: gap f(4)−(2·4−1)
<|2|> gate: f''=2>0 convex
<|3|> rw: x²−2x+1=(x−1)²
<|4|> eval: (4−1)²=9
<|5|> check: 16−7=9 ✓
<|6|> answer: 9
```

(Verified.) The convexity `gate:` is the Jensen precondition made checkable —
the current trace's entire Jensen content was the word in the title.

### 22.4 SOS assembly

Q: *"$a=5$, $b=3$, $c=1$: write $a^2+b^2+c^2-ab-bc-ca$ as a sum of squares and evaluate."*

```text
<|0|> given: a=5, b=3, c=1
<|1|> goal: a²+b²+c²−ab−bc−ca
<|2|> rw: = ((a−b)²+(b−c)²+(c−a)²)/2
<|3|> eval: (4+4+16)/2=24/2=12
<|4|> gate: 12≥0
<|5|> check: 35−(15+3+5)=35−23=12 ✓
<|6|> answer: 12
```

(Verified: 25+9+1=35; ab+bc+ca=15+3+5=23; squares 4,4,16.)

### 22.5 equality case prove-or-reject

Same surface as 22.4/22.1 with the equality branch consequential: sampled
a=b ⇒ `eq_iff: a=b ← 4=4 ✓`, answer `0, attained at a=b=4`; a≠b ⇒ answer
`gap 8, equality rejected`. Verdict-halves both grounded in the computed gap.

### 22.6 FE existence + uniqueness (Cauchy over ℚ, executed)

Q: *"$f:\mathbb{Q}\to\mathbb{Q}$, $f(x+y)=f(x)+f(y)$, $f(1)=3$. Prove $f(n)=3n$ on integers and give $f(5)$."*

```text
<|0|> given: f(x+y)=f(x)+f(y); f(1)=3
<|1|> goal: f(5)
<|2|> sub: y=1 → f(n+1)=f(n)+3
<|3|> rw: f(n)=f(1)+3(n−1)=3n
<|4|> eval: f(5)=3·5=15
<|5|> qed: induction on n via f(n+1)=f(n)+3
<|6|> check: f(2)=f(1)+f(1)=6=3·2 ✓
<|7|> answer: 15
```

(Verified.) Uniqueness content = the chain forces f on ℤ from f(1); c and the
target sample freely.

### 22.7 FE domain-specific

Q: *"$f:\mathbb{Z}\to\mathbb{Z}$, $f(n+2)=f(n)+10$, $f(0)=7$, $f(1)=9$. Find $f(8)$."*

```text
<|0|> given: f(n+2)=f(n)+10; f(0)=7, f(1)=9
<|1|> goal: f(8)
<|2|> case: 8 even → chain from f(0)
<|3|> rw: f(8)=f(0)+4·10
<|4|> eval: 7+40=47
<|5|> check: f(2)=17, f(4)=27, f(6)=37, f(8)=47 ✓
<|6|> answer: 47
```

(Verified.) Parity-of-argument case selection is the domain-specific skill; odd
targets route through f(1).

### 22.8 composition orbit (iteration SHOWN)

Q: *"$f$ on $\{0,1,2\}$: $f(0)=1$, $f(1)=2$, $f(2)=0$. Compute $f^{7}(1)$."*

```text
<|0|> given: f={0↦1, 1↦2, 2↦0}; start=1; steps=7
<|1|> goal: f⁷(1)
<|2|> eval: 1→2→0→1: period 3
<|3|> rw: 7 mod 3 = 1 → f⁷(1)=f¹(1)
<|4|> inv: f(1)=2
<|5|> check: f³(1)=1 ✓
<|6|> answer: 2
```

(Verified: orbit of 1 is (1 2 0), 7≡1 mod 3, f(1)=2.) Table sampled as a
permutation of {0,1,2} (or {0..4}), start/steps sampled — answers vary; the
cycle-then-reduce structure is the actual orbit skill.

### 22.9 FE parameter classification (a real case split, feeds 22.12)

Q: *"For which $a,b$ does $f(x)=ax+b$ satisfy $f(f(x))=4x+9$?"*

```text
<|0|> given: f(x)=ax+b; f(f(x))=4x+9
<|1|> goal: (a,b)
<|2|> sub: f(f(x))=a(ax+b)+b=a²x+ab+b
<|3|> rw: a²=4, b(a+1)=9
<|4|> case: a=2 → 3b=9 → b=3
<|5|> case: a=−2 → −b=9 → b=−9
<|6|> check: 2(2x+3)+3=4x+9 ✓; −2(−2x−9)−9=4x+9 ✓
<|7|> answer: (2,3), (−2,−9)
```

(Verified both branches.) Target coefficients (4,9) sample over squares and
compatible constants; answer = the classified pair set.

### 22.10 inequality + FE mixed bound

Q: *"$f(x)=4x$ (from the additive family), $x>0$: minimize $f(x)+9/x$."*

```text
<|0|> given: f(x)=4x; x>0; g=f(x)+9/x
<|1|> goal: min g
<|2|> gate: 4x>0, 9/x>0
<|3|> use: am_gm(4x,9/x): g ≥ 2√(4·9)
<|4|> eval: 2√36=2·6=12
<|5|> eq_iff: 4x=9/x ← x²=9/4 → x=3/2
<|6|> check: g(3/2)=6+6=12 ✓
<|7|> answer: 12
```

(Verified.) Consumes an FE-derived f inside an inequality — the "mixed" the
title promised.

### 22.11 invalid theorem distractor rejection

Q: *"Claim: by AM-GM, $x+1/x\ge 2$ for all $x<0$. Reject, repair, and give the true bound on $x<0$."*

```text
<|0|> given: x<0; claim x+1/x≥2 via am_gm
<|1|> goal: audit + true bound
<|2|> gate: am_gm needs x>0; x<0 ✗
<|3|> sub: t=−x → t>0
<|4|> use: am_gm(t,1/t): t+1/t ≥ 2
<|5|> rw: x+1/x = −(t+1/t) ≤ −2
<|6|> check: x=−1: −1−1=−2 ✓
<|7|> answer: ≤ −2, equality at x=−1
```

(Verified.) The rejection is a failing `gate:` with the precondition named and
the repaired route executed — answer is the repaired bound.

### 22.12 multi-branch proof assembly

Q: *"For which residues of $k$ mod 3 is $k^2+2$ divisible by 3? Exhaust the cases."*

(Contains the `branch_exhaustive:` oracle prefix — excluded from the
mechanical gate; NEW op to register: `branch_exhaustive`.)

```text
given: k∈ℤ; 3∣k²+2?
goal: residue classes
case: k≡0 → k²+2≡2 (mod 3)
case: k≡1 → 1+2≡0 (mod 3)
case: k≡2 → 4+2≡0 (mod 3)
branch_exhaustive: modulus=3; residues={0,1,2}
check: 3 cases cover ℤ ✓
answer: k≡1,2 (mod 3)
```

(Verified: 0+2=2; 1+2=3; 4+2=6.) Polynomial and modulus sample (m ∈ {2,3,4},
small quadratics) → the answer set varies; `branch_exhaustive:` keeps the
oracle surface with a real split behind it.

## 4. Lane redesign

- **Die**: hardcoded `answer="proof leaf assembled"`; `requested_lane/
  certified_leaf_lane` bookkeeping claims; `signals:` lines; the four phantom
  `verified_by:` targets (either implement the oracles or cite ones that exist).
- **Differentiate**: 22.1–22.5/22.10/22.11 each get the distinct mathematics
  their titles name (exemplars above); 22.6/22.7/22.9 likewise. No two
  substages share a leaf function afterwards.
- **Lane structure per substage**: core (computed), equality/reject variants
  where meaningful (22.5/22.11), edge magnitudes ≤15%.
- Assembly framing (claim/lemma/depends_on/verified_by) is retained ONLY where
  a real oracle binds the leaf (algebra_inequality_gap, algebra_affine_value,
  algebra_finite_table, branch_exhaustive) — else the compressed
  `fact … [oracle]` form from family_19 §6.

## 5. Coverage report

- Stage 22 is the band's only pre-24 "algebra proof leaf" layer, and it
  currently teaches ONE inequality ((a−b)²≥0) and ONE FE (affine). After
  redesign it covers: homogenization, symmetric reduction, tangent line, SOS,
  equality audit, Cauchy-FE, recurrence-FE, orbits, parameter classification,
  mixed bound, precondition repair, case exhaustion — the intended on-ramp to
  13.x-style inequalities and 14.x FEs at proof-leaf granularity.
- Missing after redesign: nothing critical for the slot, but a 3-variable SOS
  (Schur-lite) tier in 22.4 and a non-permutation table (non-invertible orbit
  with tail) in 22.8 would extend coverage cheaply.
- 22.11's repair pattern duplicates 19.17/24.12; keep the algebra-specific
  instance here, cross-cite in the curriculum notes.

## 6. Cert-oracle notes

- EXIST and bind today (grep-verified): `algebra_inequality_gap`,
  `equality_attainment_audit`, `theorem_precondition_rejection`,
  `algebra_affine_value`, `fe_candidate_rejection`, `algebra_finite_table`,
  `fe_semantics`. KEEP-PARSEABLE: retain `prove_leaf:` payload shapes these
  parse (gap value, affine value/target, table/steps) — exact regex check at
  implementation.
- DO NOT EXIST (phantom `verified_by:` targets, grep 0 hits):
  `algebra_homogenized_gap`, `fe_domain_substitution`,
  `fe_existence_uniqueness`, `branch_repair_mod3`. Each redesigned lane either
  (a) NEW-OP: implement the recompute (homogenized gap: verify the identity
  instance; FE value: recompute the chain; classification: substitute both
  pairs), or (b) rebind to an existing oracle (22.7's chain value is an
  affine-value recompute at heart). Never ship a `verified_by:` naming
  nothing again — this is the exact under-certification class from the 12-22
  cert audit.
- `branch_exhaustive` (22.12): KEEP — real oracle, real split now behind it.
