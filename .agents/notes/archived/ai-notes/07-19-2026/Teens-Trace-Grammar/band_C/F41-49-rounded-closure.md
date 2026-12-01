# Family 41–49 — rounded_closure.py six-packs (41.1–49.6, band-C slice of a 41–57 file)

## 1. Family map

One generator base `_RoundedClosureBase` (rounded_closure.py:2279-2347) for
ALL of stages 41–57 (band C owns 41–49; 50–62 are band D — findings shared
via this thread). Dispatch `_build_data` (286) → per-root builders:
- 41–43 `_build_combinatorics_data` (689): bijection count, involution,
  encodings, Catalan, lattice reflection / incidence, degree feasibility,
  pigeonhole, cycle coloring, expectation witness, extremal / coefficient
  product, recurrence, Catalan again, Burnside, partitions. `.6` = assembly.
- 44–45 `_build_inequality_data` (457): normalization, AM-GM, Cauchy-Engel,
  Jensen, sign gate, SOS / equality ledger, symmetric invariants, smoothing,
  boundary attainment, rearrangement. 
- 46–47 `_build_fe_data` (562): substitution graph, involution table,
  injective, surjective, iteration orbit / additive-mod, multiplicative-mod,
  periods, contradiction, parameter branches, table rejection.
- 48–49 `_build_geometry_closure_data` (1045): cyclic points, tangent-secant
  power, parallel, directed angles, midpoint/centroid / complex rotation,
  inversion, barycentric, roots of unity, homothety chain.
- Substages come from `SUBSTAGE_CONFIGS` (registration 2350-2371).
- Oracle: `certification/oracles/rounded_closure.py` + `_ops_*.py` — decodes
  the b64 payload's `checks` list and re-executes each named op.

## 2. Diagnosis

**Root cause of the 44–48 "nearly all constant" triage: the case sampler is
dead code.** `generate` line 2307: `selected = problem_type or
self._spec.problem_type` — unlike families 31/34/35 there is NO
`rng.choice(problem_types)`. Default callers always get
`case_name="standard"`. Every non-standard branch
(zero/one/boundary/wide/reject) is unreachable in production data.

Within "standard": 41–43 builders call `_case_pick(..., rng, (4 tuples))`
→ 2–9 distinct answers; 44–48 standard branches are `dict.get(case, FIXED)`
fallbacks with **no rng at all** → literally one dataset per substage
(triage: 44.x=1..4 with 44.4-44.6 constant-by-data, 45.2-45.4=1,
46.x≈1, 47.x≈1, 48.x=1). 49.x uses `_case_pick` → 1–3.

**Verdict-constant answers even where data varies**: 44.3 "valid" always,
44.4 "valid" always, 44.6 "nonnegative" always, 45.2 "valid", 45.3
"smoothed", 46.1 "legal", 46.3 "injective", 47.2 "identity", 47.4
"contradiction", 48.1 "cyclic", 48.2 "power_equal", 48.3 "parallel",
48.5 "coordinates_valid", 51-style "smaller"… The answer is the lane name
in verdict clothing.

**Trace = the band-31 liturgy plus b64** (quoting 44.2):
```text
<|0|> given: family=rounded_44_am_gm_legality_and_equality; terms=[3, 7], lhs=100, rhs=84
<|6|> prove_leaf: L_rc rounded_closure family=rounded_44_am_gm_legality_and_equality
<|7|> check: rounded_closure data=b64:eyJhbnN3ZXIiOiJ2YWxpZCIsImNhc2Ui...   ← ~300 tokens
<|9|> answer: valid
```
The b64 here is the largest in band C (it embeds the full checks list AND
the answer). Note `lhs=100, rhs=84` are given pre-computed in the question —
even the squaring is done for the model.

**`.6` assemblies**: answer literally `"assembled"`/`"tight"` constants,
13-line wrap.

## 3. Exemplar traces (new grammar)

Aligned with the proposal's 13.10 worked rewrites (gap/eq_iff discipline) —
44/45 are the same inequality skills as 13.9–13.16 at lower difficulty.
All arithmetic verified.

### 41.4 Catalan (formula executed)

Q: `Count balanced bracket sequences of length 10 (n=5 pairs).`
```text
<|0|> given: n=5
<|1|> goal: C_5
<|2|> rw: C_n=\binom{2n}{n}/(n+1)
<|3|> eval: \binom{10}{5}=252
<|4|> eval: C_5=252/6=42
<|5|> check: 6∣252 ✓
<|6|> answer: 42
```

### 41.5 lattice reflection

Q: `Paths with 3 up / 5 right steps never going above the diagonal... total minus bad.`
(Question states up=3, right=5.)
```text
<|0|> given: up=3, right=5
<|1|> goal: good paths
<|2|> eval: total=\binom{8}{3}=56
<|3|> use: reflection(up−1): bad=\binom{8}{2}=28
<|4|> eval: good=56−28=28
<|5|> check: 28+28=56 ✓
<|6|> answer: 28
```

### 42.2 regular-graph feasibility (parity computed, both verdicts sampled)

Q: `Does a 3-regular graph on 5 vertices exist?`
```text
<|0|> given: n=5, d=3
<|1|> goal: ∃ d-regular graph?
<|2|> eval: n·d=5·3=15
<|3|> use: handshake: 2∣Σdeg → 2∣15?
<|4|> wit: 15=2·7+1 → odd ✗
<|5|> check: 2∤15 ✓
<|6|> answer: rejected:odd_degree_sum
```
Feasible draw (n=6,d=3): `eval: 18=2·9 ✓` + `gate: 3<6 ✓` →
`answer: feasible`.

### 42.3 pigeonhole

Q: `21 objects in 4 boxes: some box holds at least how many?`
```text
<|0|> given: objects=21, boxes=4
<|1|> goal: forced maximum
<|2|> eval: 21=4·5+1
<|3|> use: pigeonhole(21,4): ⌈21/4⌉=6
<|4|> check: 4·5=20<21 ✓
<|5|> answer: 6
```

### 43.2 recurrence (unrolled — the additions ARE the trace)

Q: `a_0=0, a_1=1, a_n=a_{n−1}+a_{n−2}. Compute a_7.`
```text
<|0|> given: a_0=0, a_1=1, a_n=a_{n−1}+a_{n−2}
<|1|> goal: a_7
<|2|> eval: a_2=1, a_3=2, a_4=3
<|3|> eval: a_5=3+2=5
<|4|> eval: a_6=5+3=8
<|5|> eval: a_7=8+5=13
<|6|> check: 8+5=13 ✓
<|7|> answer: 13
```

### 44.2 AM-GM (gap consumed, eq_iff checked — proposal discipline)

Q: `a=3, b=7. Compare (a+b)² with 4ab and give the gap.`
```text
<|0|> given: a=3, b=7
<|1|> goal: (a+b)²−4ab
<|2|> eval: (3+7)²=100
<|3|> eval: 4·3·7=84
<|4|> gap: 100−84=16
<|5|> check: gap=(3−7)²=16 ✓
<|6|> eq_iff: gap=0 ← a=b: 3=7 ✗
<|7|> answer: 16
```
Answer = the gap (varied); equality draw a=b gives gap 0 + eq_iff ✓.
The internal consistency (gap=0 ⟺ eq_iff ✓) is oracle-checkable.

### 44.3 Cauchy–Engel

Q: `a=2, b=5, x=1, y=4 (x,y>0). Gap of a²/x+b²/y ≥ (a+b)²/(x+y).`
```text
<|0|> given: a=2, b=5, x=1, y=4
<|1|> goal: lhs−rhs
<|2|> gate: x+y=5>0
<|3|> eval: lhs=4/1+25/4=41/4
<|4|> eval: rhs=(2+5)²/5=49/5
<|5|> gap: 41/4−49/5=(205−196)/20=9/20
<|6|> check: 205−196=9 ✓
<|7|> eq_iff: a/x=b/y ← 2/1=5/4 ✗
<|8|> answer: 9/20
```

### 45.3 smoothing

Q: `Pair (2,8), sum fixed. Replace by (5,5); change in sum of squares?`
```text
<|0|> given: before=(2,8), after=(5,5)
<|1|> goal: Σsq drop
<|2|> gate: 2+8=10=5+5 ✓
<|3|> eval: 2²+8²=68
<|4|> eval: 5²+5²=50
<|5|> gap: 68−50=18
<|6|> check: 18=2·(5−2)·(8−5)=2·3·3 ✓
<|7|> answer: 18
```

### 45.5 rearrangement (both dots computed)

Q: `a=(1,3,4), b=(2,5,7). Compute the sorted-order and reversed-order dot
products; which is larger?`
```text
<|0|> given: a=(1,3,4), b=(2,5,7)
<|1|> goal: dot(sorted), dot(reversed)
<|2|> eval: same=1·2+3·5+4·7=45
<|3|> eval: rev=1·7+3·5+4·2=30
<|4|> use: rearrangement(a,b): sorted ≥ reversed
<|5|> gap: 45−30=15
<|6|> check: 45≥30 ✓
<|7|> answer: same=45;rev=30
```

### 46.2 involution table (f∘f enumerated)

Q: `f on D={0,1,2,3,4} with f(x)=4−x. Verify f is an involution and count its fixed points.`
```text
<|0|> given: D={0,1,2,3,4}, f(x)=4−x
<|1|> goal: f∘f=id?, #fixed
<|2|> eval: f(f(0))=f(4)=0, f(f(1))=f(3)=1
<|3|> eval: pairs=(0,4),(1,3)
<|4|> inv: f(x)=x → 4−x=x → x=2
<|5|> check: f(2)=2 ✓
<|6|> answer: involution;fixed=1
```

### 46.5 iteration orbit

Q: `f=(0↦1, 1↦2, 2↦3, 3↦3). Orbit of 0.`
```text
<|0|> given: f=(0↦1, 1↦2, 2↦3, 3↦3), start=0
<|1|> goal: orbit(0)
<|2|> eval: 0→1→2→3
<|3|> eval: f(3)=3 → fixed
<|4|> check: |orbit|=4 ✓
<|5|> answer: orbit=[0,1,2,3];length=4
```

### 47.3 competing periods

Q: `f has periods 4 and 6. Smallest positive period forced?`
```text
<|0|> given: periods p=4, q=6
<|1|> goal: forced period
<|2|> use: period_sub(4,6): gcd(4,6)∈periods
<|3|> eval: gcd(4,6)=2
<|4|> check: 2∣4 ✓, 2∣6 ✓
<|5|> answer: 2
```

### 48.2 tangent–secant power of a point

Q: `Tangent PA=6, near secant intersection PB=3. Compute PC.`
```text
<|0|> given: PA=6 (tangent), PB=3 (secant near)
<|1|> goal: PC
<|2|> use: power(P): PA²=PB·PC
<|3|> eval: PA²=36
<|4|> rw: PC=36/3=12
<|5|> check: 3·12=36 ✓
<|6|> answer: 12
```

### 48.5 midpoint/centroid (computed coordinates as the answer)

Q: `A=(−2,1), B=(4,−5), C=(0,3). Midpoint of AB and centroid.`
```text
<|0|> given: A=(−2,1), B=(4,−5), C=(0,3)
<|1|> goal: mid(AB), centroid
<|2|> eval: mid=((−2+4)/2, (1−5)/2)=(1,−2)
<|3|> eval: cen=((−2+4+0)/3, (1−5+3)/3)=(2/3,−1/3)
<|4|> gate: area₂=24≠0 → noncollinear
<|5|> check: 6·2−(−6)·2=24 ✓
<|6|> answer: mid=(1,−2);centroid=(2/3,−1/3)
```

### 49.1 complex rotation

Q: `z=2+3i. Compute i·z.`
```text
<|0|> given: z=2+3i, w=i
<|1|> goal: w·z
<|2|> rw: i(2+3i)=2i+3i²
<|3|> rw: =−3+2i
<|4|> check: |z|²=13=|−3+2i|² ✓
<|5|> answer: −3+2i
```

### 49.2 inversion — Q: `R=6, OP=3`: `rw: OP′=R²/OP=36/3=12` → `answer: 12`.

### 49.4 roots of unity — Q: `n=6, k=8`:
`rw: k mod 6=8−6=2` + `eval: angle=2·360/6=120` → `answer: 120`.

### 49.5 homothety chain

Q: `Scales 2/3 then 3/5 applied to coordinate 15 (center 0). Image?`
```text
<|0|> given: scales=2/3, 3/5; x=15, center=0
<|1|> goal: image of x
<|2|> eval: k=2/3·3/5=6/15=2/5
<|3|> eval: x′=15·2/5=6
<|4|> check: (15·2/3)·3/5=10·3/5=6 ✓
<|5|> answer: 6
```

### `.6` assemblies (citation form, computed answer)

43.6, Q: `a_0=0,a_1=1 Fibonacci; count balanced brackets with n=a_5 pairs.`
```text
<|0|> given: a_0=0, a_1=1, a_n=a_{n−1}+a_{n−2}; brackets n=a_5
<|1|> goal: C_{a_5}
<|2|> eval: a_2=1, a_3=2, a_4=3, a_5=3+2=5
<|3|> fact F1: a_5=5  [eval]
<|4|> eval: \binom{10}{5}=252  [F1]
<|5|> eval: C_5=252/6=42
<|6|> check: 6∣252 ✓
<|7|> answer: 42
```
One leaf feeds the next; answer is the composite computation. Same recipe
for 41.6/42.6/44.6/45.6/46.6/47.6/48.6/49.6 with their roots' leaf pairs.

## 4. Lane redesign

- **Fix the dead sampler first**: whatever survives, `generate` must sample
  case draws (weighted, reject ≤15%) — this is a one-line-class bug that
  silently killed all diversity machinery in 41–57 (band D inherits it;
  flagged in the shared thread).
- **All data sampled from ranges** (Catalan n∈[3,8], recurrence n∈[5,10]
  with sampled coeffs/initials, pigeonhole objects/boxes coprime-ish so the
  ceiling is informative, inequality pairs with equality hit ~20%).
- **Verdict-constant lanes convert to computed-value answers**: gaps
  (44.2-44.6, 45.x), computed images/coordinates (48/49), orbit lengths and
  fixed-point counts (46/47). Verdicts remain only where both outcomes are
  reachable and sampled (42.2 feasibility, 51-style gates in band D).
- **44.1 normalization** ("normalized"/"rejected" on total>0) is a stage-3
  skill in costume — fold into 44.2's gate line.
- **46.1 substitution-graph and 47.5 parameter-branches** answers
  ("legal", branch name) are lane-liturgy; 46.1 folds into 46.5 (orbit is
  the substitution chain executed), 47.5's branch selection becomes a
  `case:` line inside 47.4's contradiction lane rather than its own stage.
- **47.4 contradiction**: currently constant "contradiction"; redesign to
  sample consistent vs contradictory two-path tables and answer the forced
  value or `contradiction@target` (both reachable).
- **48.1 cyclic** (4 axis points of a circle, always cyclic): sample 4
  points where one is nudged off the circle ~40%; trace computes the four
  center-distances² and compares.
- **48.3 parallel**: answer the scale factor between direction vectors
  (varied) with the cross-product-zero check, not the word "parallel".
- **48.4 directed angle sum**: keep (already numeric); sample angles.
- b64 dies; the `checks` ledger moves to metadata (§6).

## 5. Coverage report

- The 41–49 six-packs were meant as breadth closure; after the redesign
  they overlap heavily with earlier stages: 41.4/43.3 double-book Catalan
  (fold one), 43.1 coefficient product duplicates stage-12/22 polynomial
  skills, 44/45 duplicate the 13.9–13.16 inequality band at lower depth —
  ALIGN their surfaces with band A's 13.x rewrite so review mixing shares
  one grammar (same gap/eq_iff ops; this file already uses them).
- Genuinely new/valuable and worth keeping as-is (post-redesign): lattice
  reflection (41.5), Burnside (43.4), degree feasibility (42.2), power of a
  point (48.2), inversion/homothety/roots-of-unity (49.x), competing
  periods (47.3).
- MISSING within the closure mandate: derangements, stars-and-bars,
  inclusion–exclusion with 3 sets (41–43 slots freed by folding cover
  these); tangent-length from external point with coordinates (48); complex
  conjugate/modulus lane (49).
- 42.5 expectation-witness ("witness>=average") answer is a
  string-with-fraction, never a number — make the answer the witness value
  itself with the average computed in-trace.
- 42.6 extremal ("tight" constant) teaches nothing as built — either sample
  bound-vs-construction pairs where tightness varies, or fold.

## 6. Cert-oracle notes

- `oracles/rounded_closure.py` + `_ops_*.py` re-execute every op in the
  payload's `checks` list (real re-execution, wide op vocabulary:
  `ineq_amgm_gate`, `fe_involution_bootstrap`, `geo_tangent_secant_power`,
  `nt_*`, …).
- **ORACLE-UPDATE**: checks list moves from b64-in-trace to Problem
  metadata; op re-execution code is unchanged. The oracle should
  additionally verify the trace's `gap:`/`eq_iff:` internal consistency
  (gap=0 ⟺ equality condition ✓) — same consistency contract the proposal
  defines for 13.10.
- **KEEP-PARSEABLE**: none of the current trace lines are parsed by the
  oracle except the b64 line — the trace surface is entirely free to change.
  This family is the LOWEST-risk oracle migration in band C.
- Note for the implementation wave: the checks-ledger `op` names are a
  ready-made `use:` vocabulary (`use: reflection(...)`,
  `use: power(P): PA²=PB·PC` ↔ `geo_tangent_secant_power`) — register them
  via `trace_dsl.register_op` only if they appear as ops; as `use:` payload
  theorem names they need no registration.
