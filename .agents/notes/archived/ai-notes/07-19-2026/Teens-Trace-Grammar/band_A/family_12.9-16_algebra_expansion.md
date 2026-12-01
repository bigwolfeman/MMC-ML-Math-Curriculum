# Family: `_algebra_builder` — stages 12.9–12.16 (olympiad_expansion.py)

## Family map

- Builder: `src/olympiad_data/generators/algebra/olympiad_expansion.py:213` (`_algebra_builder`)
- Registered via `_register` at olympiad_expansion.py:1098; specs at :1050–1057.
- Lanes (`problem_types`): `core / edge / precondition / alternate` (`_STAGE12_EXPANSION_TYPES`, :130).
  Lanes only change SAMPLING (edge pools, a=0 for 12.11 precondition, sign flip for 12.13/12.15
  alternate) plus one prose `case:` note — they are NOT distinct trace shapes.
- Stages: 12.9 coefficient comparison, 12.10 remainder theorem, 12.11 root taxonomy,
  12.12 conjugate-root product, 12.13 arithmetic recurrence, 12.14 parameter forced by root,
  12.15 parity invariant, 12.16 Vieta symmetric target.

## Diagnosis

| Stage | ans (30 seeds) | Verdict |
|---|---|---|
| 12.9 | 28 | math fine; prose skeleton; edge lane emits ugly `(x+1)(0x + 9,999)` |
| 12.10 | 28 | math fine; prose skeleton |
| 12.11 | 3 (10×linear, 8×no_real, 2×two_real, 0×repeated) | skewed enum: `precondition` lane hardwires a=0 (¼ of samples = "linear"); Δ=0 never sampled |
| 12.12 | 10 | thin one-step trace; magnitudes explode (|z|=9,999 → answer 99,980,001, 8 digits) |
| 12.13 | 25 | math fine; prose skeleton |
| 12.14 | 30 | math fine; odd surface `a·t²+m+c=0` (two separate constants) |
| 12.15 | **1** ("same parity") | ANSWER COLLAPSE: finish is constructed as start+2b, so the verdict is constant by construction |
| 12.16 | 25 | question states the ROOTS (`r=0 and s=9,999`) while the trace opens from Vieta data — the symmetric-function skill is bypassed (you could just square) and the given-line values (r+s, rs) are derived off-question without shown computation |

Every stage shares the fixed prose skeleton: `signals:` (stage-constant sentence),
`legal_transform:` (stage-constant sentence, _stage12_legal_payload :154), `case:` (lane-constant
note), `precondition_check:` prose, `prove_leaf:` label soup. All of it fails `trace_dsl` prose
guard and none of it varies with data. Current sample (12.15, lane=edge):

```text
Q: Derive the requested leaf from a residue-preserving move where start $0$ and finish $19,998$ under moves $x\to x+2k$.
<|2|> signals: moves preserve residue mod 2
<|3|> legal_transform: adding an even increment preserves parity
<|6|> execute: 0 and 19,998 have same parity
<|9|> answer: same parity        ← all 20/20 samples end exactly here
```

## Exemplar traces (new grammar, all arithmetic machine-verified)

### 12.9 coefficient comparison — KEEP, one lane

Q: `In the identity $(x+1)(5x+10)-7 = Ax^2+Bx+C$, compute $A+B+C$.`

```text
<|0|> given: (x+1)(5x+10)−7 = Ax²+Bx+C
<|1|> goal: A+B+C
<|2|> rw: (x+1)(5x+10) = 5x²+10x+5x+10 = 5x²+15x+10
<|3|> rw: 5x²+15x+10−7 = 5x²+15x+3
<|4|> eval: A+B+C = 5+15+3 = 23
<|5|> check: P(1) = (1+1)(5·1+10)−7 = 2·15−7 = 23 ✓
<|6|> answer: 23
```

Q: `In the identity $(x+1)(-3x+4)+6 = Ax^2+Bx+C$, compute $A+B+C$.`

```text
<|0|> given: (x+1)(−3x+4)+6 = Ax²+Bx+C
<|1|> goal: A+B+C
<|2|> rw: (x+1)(−3x+4) = −3x²+4x−3x+4 = −3x²+x+4
<|3|> rw: −3x²+x+4+6 = −3x²+x+10
<|4|> eval: A+B+C = −3+1+10 = 8
<|5|> check: P(1) = (1+1)(−3+4)+6 = 2·1+6 = 8 ✓
<|6|> answer: 8
```

The `check:` line is real signal: A+B+C = P(1) is the standard competition trick, verified
numerically against the unexpanded form. Exclude a=0 from the operand pool (kills the `0x` surface).

### 12.10 remainder theorem — KEEP, one lane

Q: `Let $P(x)=2x^2-7x+3$. Find the remainder when $P(x)$ is divided by $x-5$.`

```text
<|0|> given: P(x)=2x²−7x+3, divisor x−5
<|1|> goal: remainder
<|2|> gate: deg(x−5)=1
<|3|> use: rem_thm(P, x−5): rem = P(5)
<|4|> eval: P(5) = 2·5²−7·5+3 = 50−35+3 = 18
<|5|> check: (2·5−7)·5+3 = 3·5+3 = 18 ✓
<|6|> answer: 18
```

Q: `Let $P(x)=-4x^2+x+9$. Find the remainder when $P(x)$ is divided by $x+3$.`

```text
<|0|> given: P(x)=−4x²+x+9, divisor x+3
<|1|> goal: remainder
<|2|> gate: deg(x+3)=1
<|3|> use: rem_thm(P, x+3): rem = P(−3)
<|4|> eval: P(−3) = −4·9−3+9 = −36−3+9 = −30
<|5|> check: (−4·(−3)+1)·(−3)+9 = 13·(−3)+9 = −39+9 = −30 ✓
<|6|> answer: −30
```

`check:` recomputes by Horner — an independent path, not answer restatement. Include `x+r`
divisors (negative root) as first-class, not just `x−r`.

### 12.11 root taxonomy — KEEP as enum, fix sampling

Answer stays the 4-way enum (classification is the skill; it IS f(data)), but sampling must be
stratified: ~30% two_real / ~25% no_real / ~25% repeated (CONSTRUCTED: pick m,a then b=2am,
c=am² so Δ=0 exactly) / ~20% linear. `qed:` closes the classification.

Q: `Classify the roots of $3x^2-10x+3=0$ (two_real / repeated / no_real / linear).`

```text
<|0|> given: 3x²−10x+3=0
<|1|> goal: root type
<|2|> gate: a=3≠0 → quadratic
<|3|> eval: Δ = (−10)²−4·3·3 = 100−36 = 64
<|4|> case: Δ=64>0 → two_real
<|5|> qed: a≠0 ∧ Δ>0 → two_real
<|6|> answer: two_real
```

Q: `Classify the roots of $x^2-6x+9=0$ (two_real / repeated / no_real / linear).`

```text
<|0|> given: x²−6x+9=0
<|1|> goal: root type
<|2|> gate: a=1≠0 → quadratic
<|3|> eval: Δ = (−6)²−4·1·9 = 36−36 = 0
<|4|> case: Δ=0 → repeated
<|5|> qed: a≠0 ∧ Δ=0 → repeated
<|6|> answer: repeated
```

Q: `Classify the roots of $0\cdot x^2+4x-7=0$ … ` — do NOT keep this surface for the linear
lane. State it honestly: `Classify the roots of $4x-7=0$ viewed as $ax^2+bx+c=0$ with $a=0$.`

```text
<|0|> given: 4x−7=0, a=0
<|1|> goal: root type
<|2|> case: a=0 → not quadratic
<|3|> eval: 4x=7 → x=7/4, one root
<|4|> qed: a=0 → linear
<|5|> answer: linear
```

### 12.12 conjugate roots — EXPAND (currently a one-multiplication stage)

Redesign: state z = p+qi (not |z|), ask for a coefficient of the monic real quadratic. Answer
varies over both operands and goal ∈ {constant coeff, linear coeff, P(1)}. Magnitudes: |p|,|q| ≤ 12
keeps answers ≤ 4 digits (fixes the 99,980,001 blowup).

Q: `A monic quadratic with real coefficients has root $z=3+2i$. Find its constant coefficient.`

```text
<|0|> given: monic real quadratic, root z=3+2i
<|1|> goal: constant coefficient c
<|2|> use: conj_root(z): z̄=3−2i is also a root
<|3|> eval: c = z·z̄ = 3²+2² = 9+4 = 13
<|4|> check: b = −(z+z̄) = −6; Δ = (−6)²−4·13 = 36−52 = −16 < 0 ✓
<|5|> answer: 13
```

Q: `A monic quadratic with real coefficients has root $z=-5+i$. Find its linear coefficient.`

```text
<|0|> given: monic real quadratic, root z=−5+i
<|1|> goal: linear coefficient b
<|2|> use: conj_root(z): z̄=−5−i is also a root
<|3|> eval: b = −(z+z̄) = −(−5−5) = 10
<|4|> check: c = (−5)²+1² = 26; Δ = 10²−4·26 = 100−104 = −4 < 0 ✓
<|5|> answer: 10
```

`check:` verifies Δ<0, i.e. the roots really are nonreal — the conjugate-pair theorem's
precondition, checked with data.

### 12.13 recurrence — KEEP, one lane

Q: `$u_0=9$ and $u_{k+1}=u_k-4$. Compute $u_6$.`

```text
<|0|> given: u₀=9, u_{k+1}=u_k−4
<|1|> goal: u₆
<|2|> rw: u_n = u₀+n·d, d=−4
<|3|> eval: u₆ = 9+6·(−4) = 9−24 = −15
<|4|> check: u₁ = 9−4 = 5; 5+5·(−4) = 5−20 = −15 ✓
<|5|> answer: −15
```

Q: `$u_0=-7$ and $u_{k+1}=u_k+12$. Compute $u_9$.`

```text
<|0|> given: u₀=−7, u_{k+1}=u_k+12
<|1|> goal: u₉
<|2|> rw: u_n = u₀+n·d, d=12
<|3|> eval: u₉ = −7+9·12 = −7+108 = 101
<|4|> check: u₁ = −7+12 = 5; 5+8·12 = 5+96 = 101 ✓
<|5|> answer: 101
```

`check:` = shift-by-one recomputation (u₁ + (n−1)d), a genuinely independent path.

### 12.14 forced parameter — KEEP, cleaner surface

Use `at^2+m+c=0` only if both constants are wanted; the cleaner competition surface is one
constant.

Q: `For which $m$ does $2t^2+m-5=0$ have root $t=3$?`

```text
<|0|> given: 2t²+m−5=0, root t=3
<|1|> goal: m
<|2|> sub: t=3 → 2·3²+m−5=0
<|3|> rw: 18+m−5=0 → m+13=0
<|4|> rw: m = −13
<|5|> check: 2·9−13−5 = 18−18 = 0 ✓
<|6|> answer: −13
```

Q: `For which $m$ does $-3t^2+m+11=0$ have root $t=-4$?`

```text
<|0|> given: −3t²+m+11=0, root t=−4
<|1|> goal: m
<|2|> sub: t=−4 → −3·(−4)²+m+11=0
<|3|> rw: −48+m+11=0 → m−37=0
<|4|> rw: m = 37
<|5|> check: −3·16+37+11 = −48+48 = 0 ✓
<|6|> answer: 37
```

### 12.15 parity invariant — REBUILD (the answer-collapse stage)

Premise is salvageable but the current construction guarantees the verdict. Redesign: moves are
`x→x±2`; sample start s and target f INDEPENDENTLY; main lane answers the computed move count
`|f−s|/2`; blocked lane (parity mismatch, ≤15% weight) answers `blocked` and actually runs the
invariant argument.

Q: `Moves change $x$ by $+2$ or $-2$. Starting at $7$, what is the minimum number of moves to reach $41$?`

```text
<|0|> given: moves x→x±2, start 7, target 41
<|1|> goal: min moves
<|2|> fact F1: 41−7 = 34
<|3|> gate: 2∣34 ✓  [F1]
<|4|> eval: 34÷2 = 17
<|5|> check: 7+17·2 = 7+34 = 41 ✓
<|6|> answer: 17
```

Q: `Moves change $x$ by $+2$ or $-2$. Starting at $-6$, what is the minimum number of moves to reach $20$?`

```text
<|0|> given: moves x→x±2, start −6, target 20
<|1|> goal: min moves
<|2|> fact F1: 20−(−6) = 26
<|3|> gate: 2∣26 ✓  [F1]
<|4|> eval: 26÷2 = 13
<|5|> check: −6+13·2 = −6+26 = 20 ✓
<|6|> answer: 13
```

Blocked lane.

Q: `Moves change $x$ by $+2$ or $-2$. Starting at $4$, can you reach $9$? Answer the minimum number of moves, or "blocked".`

```text
<|0|> given: moves x→x±2, start 4, target 9
<|1|> goal: min moves ∨ blocked
<|2|> fact F1: 9−4 = 5
<|3|> gate: 2∣5? 5 = 2·2+1 ✗  [F1]
<|4|> rw: x mod 2 invariant: 4→0, 9→1
<|5|> qed: 0≠1 → unreachable
<|6|> answer: blocked
```

### 12.16 multi-lemma chain — KEEP the premise, make the chain REAL

Question must state the SYMMETRIC data (r+s, rs), never the roots — the current question leaks
the roots (`r=0 and s=9,999`) while the trace pretends to start from Vieta data. And "multi-lemma"
must mean an actual two-step lemma chain, not one identity: single-identity targets (r²+s²,
(r−s)²) belong to 12.4/12.3. New target: r⁴+s⁴ via cited intermediate fact — the only stage-12
slot that exercises `fact`/citation dependency. Generator samples integer roots internally so
`check:` can exhibit them.

Q: `Real numbers $r,s$ satisfy $r+s=3$ and $rs=2$. Compute $r^4+s^4$.`

```text
<|0|> given: r+s=3, rs=2
<|1|> goal: r⁴+s⁴
<|2|> use: sym_id(r,s): r²+s² = (r+s)²−2rs
<|3|> fact F1: r²+s² = 3²−2·2 = 9−4 = 5
<|4|> use: sym_id(r²,s²): r⁴+s⁴ = (r²+s²)²−2(rs)²
<|5|> eval: r⁴+s⁴ = 5²−2·2² = 25−8 = 17  [F1]
<|6|> check: r=1, s=2: 1+16 = 17 ✓
<|7|> answer: 17
```

Q: `Real numbers $r,s$ satisfy $r+s=-2$ and $rs=-15$. Compute $r^4+s^4$.`

```text
<|0|> given: r+s=−2, rs=−15
<|1|> goal: r⁴+s⁴
<|2|> use: sym_id(r,s): r²+s² = (r+s)²−2rs
<|3|> fact F1: r²+s² = (−2)²−2·(−15) = 4+30 = 34
<|4|> use: sym_id(r²,s²): r⁴+s⁴ = (r²+s²)²−2(rs)²
<|5|> eval: r⁴+s⁴ = 34²−2·(−15)² = 1156−450 = 706  [F1]
<|6|> check: r=3, s=−5: 81+625 = 706 ✓
<|7|> answer: 706
```

(Both verified: (3,−5) → sum −2, product −15, 3⁴+5⁴=81+625=706. Secondary goal lane r³+s³ via
F1´: rs·(r+s) also chains two lemmas; keep |r|,|s| ≤ 9 so r⁴+s⁴ ≤ 4 digits.)

## Lane redesign

- **Kill the `core/edge/precondition/alternate` lane axis as trace content.** It survives only as
  sampling strata (edge pools, boundary magnitudes). No `case: legality checked before transform`
  lines — the lane names were pure liturgy.
- 12.11: lane axis replaced by stratified taxonomy sampling (constructed Δ=0 branch was MISSING).
- 12.15: rebuilt (above). Blocked lane ≤15%.
- 12.12: goal-variation lanes (c / b / P(1)) replace the single-product lane.
- 12.16: goal-variation lanes (r²+s² / (r−s)² / 1/r+1/s).
- Magnitude caps: 12.12 |p|,|q|≤12; 12.9/12.10 coefficient pools as today minus {0 leading};
  12.13 |u₀|,|d|≤99, n≤12 (drop n∈{99,100} — u_n up to 6 digits is magnitude noise, not signal).

## Coverage report

- POOR: nothing in 12.x exercises polynomial arithmetic beyond quadratics except 12.10's
  degree-2 P; a cubic remainder / Vieta-for-cubics substage would be the natural bridge to the
  14.x/16.x bands. Candidate: fold 12.12's freed budget into "monic cubic with roots r,s,t —
  compute e2" style.
- 12.15 as rebuilt is thin (one division); acceptable as an invariant SEED, but the real
  invariant curriculum lives at 15.5 — keep 12.15 small-weight.
- FOLD candidate: old 12.12 (one multiplication) — redesign above makes it earn its slot;
  if implementation wants to cut, fold 12.12's conjugate content into 12.11 (taxonomy no_real
  branch continuing to the conjugate product).

## Cert-oracle notes

Oracle: `_check_stage12_expansion`, `src/olympiad_data/certification/oracles/algebra.py:288-358`.
It re-derives the expected answer from the **`given:` line only**, per stage regexes:

- 12.9 `\(x\+1\)\((a)x\+(b)\)\+(c)=` — new given `(x+1)(5x+10)−7` uses a true minus sign and
  drops the `+-7` normalization → **ORACLE-UPDATE** (regex must accept `−`/`-` signed constant,
  and the `Ax²` unicode superscript if adopted).
- 12.10 `given: P\(x\)=(...), divisor=x-\((r)\)` — new surface `divisor x−5` / `divisor x+3`
  → **ORACLE-UPDATE** (both signs, no parens).
- 12.11 `equation (a)x\^2\+(b)x\+(c)=0` — new given drops the `a=0·x²` fake term for the linear
  lane → **ORACLE-UPDATE** (parse `4x−7=0, a=0` form; keep C1 level).
- 12.12 `\|z\|=(r)` — new given states `z=p+qi` not |z| → **ORACLE-UPDATE** (parse p,q; expected
  depends on goal line: c=p²+q², b=−2p).
- 12.13 `u_0=(f), u_\(k\+1\)=u_k\+(d), target=u_(n)` — target index moves to the goal line
  (`goal: u₆`) → **ORACLE-UPDATE**.
- 12.14 `(a)t\^2\+m\+(c)=0 has root t=(r)` — new single-constant surface → **ORACLE-UPDATE**.
- 12.15 expected `"same parity"/"opposite parity"` — replaced by move count / `blocked`
  → **ORACLE-UPDATE** (new expected: (f−s)/2 when even, else "blocked"). This UPGRADES the
  oracle: today the generator can never emit the answer the oracle's else-branch checks.
- 12.16 `r\+s=(s), rs=(p)` — given format unchanged, but expected must follow the goal variant
  ((r−s)², 1/r+1/s) → **ORACLE-UPDATE** (goal-keyed expected).
- `_check_stage12_strategy_leaf` (algebra.py:716) parses `prove_leaf:` id-soup lines
  (coefficient_ledger / remainder_value / root_taxonomy / invariant_transition …). The new
  grammar deletes those lines entirely → these C2 leaf checkers must be REWRITTEN to parse the
  `eval:`/`qed:` lines instead, or the band drops to C1 answer-oracle. Flag for the
  implementation wave: DO NOT keep emitting prove_leaf liturgy just to feed the old leaf parser.
