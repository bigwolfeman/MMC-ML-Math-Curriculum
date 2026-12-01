# Family 18 — Formalization Bridge (18.1–18.16)

## 1. Family map

| Stages | Builder |
|---|---|
| 18.1–18.8 | `src/olympiad_data/generators/formalization_bridge.py` (one class per substage, :96–494) |
| 18.9–18.16 | `src/olympiad_data/generators/olympiad_capstone.py` (ledger branches :383–571; canonical line table :529–536) |

Answer collapse: 14/16 substages emit ONE answer across all seeds (triage). Only
18.5 (squared distance, 15 answers) and 18.13/18.14 (distance², CRT residue) vary.

## 2. Diagnosis

**The value is computed and then thrown away.** 18.3 computes
`value = slope * target + intercept` (formalization_bridge.py:215), writes it into
the trace (`normalize: target_value=f(10)=99`, :239), then answers the constant
string `"proof leaf assembled"` (:245). Identically 18.4 computes `gap=(a-b)²`
(:267) → answer `"proof leaf assembled"` (:296); 18.8 computes `gap=border²`
(:479) → `"assembled proof"`. The answer channel — the 10×-weighted tokens — gets
zero bits from the data in 14 of 16 substages.

**Decorative givens.** 18.1's `n` (`a+b=100`), 18.2's `border`, 18.7's `n`,
capstone's `marker` appear in the question and given line and are never consumed
by any computation.

**Same question → different trace.** 18.1 keys `claim_line` off `selected_type`
(:126–131) but the question never states which flavor was drawn; four different
C1 lines are emitted under identical questions (unlearnable target noise —
same-question-collision class from the determinism audit). 18.2's four
`problem_types` admit it outright: all emit the identical trace (:175–179
comment).

**Prose atoms.** `signals: statement contains givens, target, and hidden square
claim; direct_signal=true`, `legal_transform: typed givens, hidden square atom,
and target atom separated`, `check: claims cover givens and target without
proving them yet` — full English sentences in the target channel, all
lane-constant.

Current sample (18.3):

```text
Q: Put the affine value statement f(x)=3x+99 at x=1,000 into validator-ready bridge form.
...
<|5|> normalize: target_value=f(1,000)=3,099
...
<|9|> answer: proof leaf assembled
A: proof leaf assembled
```

## 3. Redesign principle

Stage 18's premise is legitimate — it is the on-ramp to the 24-ATOMS band
(formal_state oracle gates cite 18.1/18.2 explicitly: `oracles/formal_state.py:39,41`).
Keep the formal surfaces the oracles parse; make **the answer the numeric content
of the leaf**, never a status string. Delete `signals:`/`legal_transform:` prose;
the schema lines themselves are the signal.

## 4. Exemplar traces

### 18.1 claim extraction (KEEP-PARSEABLE: formal_state claim schema)

Statement families now vary (square-gap / difference-of-squares / divisibility /
affine), and the extracted target is instantiated so the answer is computed.

Q: *"Extract the claim atoms for: if $a+b=10$ and $a-b=4$, prove $a^2-b^2=40$; instantiate the target."*

```text
<|0|> given: a+b=10, a−b=4
<|1|> goal: claim atoms + instantiated T
<|2|> claim: C1 = a+b=10
<|3|> claim: C2 = a−b=4
<|4|> claim: C3 = a^2−b^2=(a+b)(a−b)
<|5|> eval: T = 10·4 = 40
<|6|> check: claims cover {C1,C2,C3}; 2a=14 → a=7, b=3; 49−9=40 ✓
<|7|> answer: 40
```

(Verified: a=7, b=3, 49−9=40.)

Q: *"...if $a+b=12$ and $a-b=2$, prove $a^2-b^2=24$..."* → `eval: T = 12·2 = 24`,
`check: a=7, b=5; 49−25=24 ✓`, `answer: 24`. (Verified.)

The claim schema (≥2 claims, unique IDs, `=` bodies, a "claims cover" check line)
is exactly what `_claim_schema_check` parses → still certifies C2.

### 18.2 lemma dependency graph (KEEP-PARSEABLE: formal_state dep schema)

The four graph shapes become real: the question states the shape's edges, the
answer is a valid build order — which varies with the sampled shape and labels.

Q: *"Lemmas: L_exp: $(a-b)^2=a^2-2ab+b^2$; L_pos: $(a-b)^2\ge 0$; L_tgt: $a^2+b^2\ge 2ab$ requires both. Emit the dependency edge and a valid build order."*

```text
<|0|> given: L_exp: (a−b)^2=a^2−2ab+b^2; L_pos: (a−b)^2≥0; L_tgt: a^2+b^2≥2ab ← both
<|1|> goal: build order
<|2|> claim: D1 = L_tgt ← {L_exp,L_pos}
<|3|> gate: L_exp ∈ leaves, L_pos ∈ leaves
<|4|> check: L_exp→L_pos→L_tgt ⊨ D1 ✓
<|5|> answer: L_exp,L_pos,L_tgt
```

Q: *"L_a: $x\ge 1$; L_b: $x^2\ge x$ requires L_a; L_c: $x^3\ge x^2$ requires L_b. Emit edges and the build order."*
→ `claim: D1 = L_b ← {L_a}`, `claim: D2 = L_c ← {L_b}`, `answer: L_a,L_b,L_c`.
Entropy from shape × sampled labels; edge case (≤15%): a cyclic-edge REJECT lane
with answer = the offending edge (e.g. `L_a←L_c ✗ cycle`).

### 18.3 givens/goal normalization → value

Q: *"Normalize the givens and goal for evaluating $f(x)=7x-4$ at $x=12$, and give the target value."*

```text
<|0|> given: f(x)=7x−4; x=12
<|1|> goal: normalized target atom + value
<|2|> claim: N1 = vars{x:Int}; target=f(12)
<|3|> sub: x=12 → f(12)=7·12−4
<|4|> eval: 7·12=84; 84−4=80
<|5|> check: 80+4=84=7·12 ✓
<|6|> answer: 80
```

(Verified.) Same trace as today minus prose, with the already-computed value
promoted to the answer.

### 18.4 algebra leaf verification → gap value

Q: *"Verify the square-gap leaf for $a=9$, $b=4$: compute the gap in $a^2+b^2\ge 2ab$."*

```text
<|0|> given: a=9, b=4
<|1|> goal: gap a^2+b^2−2ab
<|2|> rw: a^2+b^2−2ab=(a−b)^2
<|3|> eval: (9−4)^2=5^2=25
<|4|> check: 81+16−72=25 ✓
<|5|> answer: 25
```

(Verified: 97−72=25.) Equality lane (a=b) folds in at ≤15% weight with answer 0 —
`eq_iff: a=b ← 7=7 ✓`.

### 18.5 geometry leaf — keep, broaden

Already answer-varied. One fix: drop the fixed `A=(0,0)` anchor (both endpoints
sampled) so the leaf teaches Δx/Δy, not "read B". Trace in new grammar:

Q: *"Verify the squared-distance leaf for $A=(2,5)$, $B=(6,8)$."*

```text
<|0|> given: A=(2,5), B=(6,8)
<|1|> goal: AB^2
<|2|> eval: Δx=6−2=4; Δy=8−5=3
<|3|> eval: AB^2=4^2+3^2=16+9=25
<|4|> check: 25=16+9 ✓
<|5|> answer: 25
```

### 18.6 contradiction skeleton → residue table as answer (KEEP-PARSEABLE: nt QR check line)

Modulus now varies over {3,4,5,8,9}; the answer is the computed square-residue
set, which varies with the modulus.

Q: *"Which residues mod 8 are integer squares? Certify that $x^2\equiv 7 \pmod 8$ is impossible."*

```text
<|0|> given: x^2≡7 (mod 8)
<|1|> goal: square residues mod 8; refute
<|2|> claim: H = ∃x: x^2≡7 (mod 8)
<|3|> eval: 0,1,4,9,16,25,36,49 mod 8 → {0,1,4}
<|4|> gate: 7∉{0,1,4}
<|5|> check: expected_refutation=quadratic_residue; mode=assumption_to_contradiction; modulus=8; target=7; residues={0,1,4}
<|6|> answer: {0,1,4}
```

(Verified: squares mod 8 of 0..7 = 0,1,4,1,0,1,4,1.) The `check:` line is
verbatim the `nt_quadratic_residue_contradiction` surface (recomputes the table,
any modulus — TRACES.md §6.2) → C3-capable today.

### 18.7 case skeleton → partition as answer (KEEP-PARSEABLE: branch_exhaustive)

Modulus varies {2,3,4,6}; answer = the residue partition.

Q: *"Declare the exhaustive residue cases mod 3 for an integer $n$, with coverage certified."*

(Long-form oracle surface — carries the `branch_exhaustive:` prefix the
proof_graph/branch oracle greps; excluded from the ≤10-line mechanical gate.
NEW op to register: `branch_exhaustive`.)

```text
given: n∈ℤ; cases mod 3
goal: exhaustive partition
claim: L_cases = residues mod 3 partition ℤ
branch_exhaustive: modulus=3; residues={0,1,2}
check: 3 classes, pairwise disjoint, 0+1+2 distinct mod 3 ✓
answer: {0,1,2}
```

### 18.8 assembly → assembled value

Q: *"Assemble the square-gap proof for $a=13$, $b=6$ from its checked leaf, and report the certified gap."*

```text
<|0|> given: a=13, b=6
<|1|> goal: assemble gap leaf
<|2|> claim: P0 = a=13, b=6 ∈ ℤ+
<|3|> fact L_gap: (13−6)^2=7^2=49  [eval]
<|4|> gate: 169+36−156=49  [L_gap]
<|5|> check: deps={L_gap}; 49≥0 ✓
<|6|> answer: 49
```

(Verified: a²+b²=205, 2ab=156, 205−156=49=(13−6)².)

### 18.9–18.16 capstone ledgers

Same principle per substage; the canonical line table (olympiad_capstone.py:529–536)
survives where an oracle parses it, the constant answers do not:

| Stage | Kept oracle surface | New answer (computed) | Exemplar core |
|---|---|---|---|
| 18.9 precondition ledger | `precondition_check: id=… theorem=cyclic_opposite_angles required={…} known={…}` (theorem_preconditions, any stage) | ∠C from stated ∠A | *∠A=63°* → `use: cyclic_opposite: ∠A+∠C=180°`, `eval: 180−63=117`, answer **117** ✓ |
| 18.10 branch coverage | `branch_exhaustive: modulus=m; residues={…}` | the partition (m varies 2/3/4/6) | as 18.7 |
| 18.11 domain ledger | division-legality gate | solution of (x−a)/(x−b)=0 with x≠b tracked | *a=3,b=5*: `gate: x≠5`, `rw: x−3=0 → x=3`, answer **3** |
| 18.12 equality attainability | `eq_iff:` | the attained minimum + witness | *min (a−b)²+c, c=7*: answer **7**, `eq_iff: a=b` |
| 18.13 coordinate leaf | (already computed) | keep AB², sample both endpoints | as 18.5 |
| 18.14 CRT compatibility | CRT pair surface (`nt_crt_pair`) | keep `x mod lcm`, widen moduli pool | *x≡2 (6), x≡8 (9)* → answer **8 mod 18** (8≡2 mod 6 ✓, 8 mod 9=8 ✓) |
| 18.15 lean-normal forms | `normalize: vars={…}; hypotheses={…}; target=T` (formal_state, any stage) | the normalized atom, e.g. `3x+12≥0 → x≥−4` | answer **x≥−4** (varies with coeffs; −12/3=−4 ✓) |
| 18.16 checked assembly | `verified_by:`/`assemble:`/`check: deps={…}` (proof_graph) | the assembled numeric target | as 18.8 |

## 5. Lane redesign

- **Merge**: 18.1's four claim-flavors become one lane whose *statement family*
  varies and is visible in the question (kills the same-question/different-trace
  defect). 18.2's four fake shapes become three real shapes (chain / diamond /
  branch-merge) stated in the question. 18.11/18.12 share one
  inequality-with-side-condition surface (they currently emit identical Q/A —
  see triage: both `a=26,b=25 → "proof leaf assembled"`); keep both IDs only if
  18.12 pivots to equality-witness answers, else fold 18.12 into 18.11.
- **Die**: `signals:`, `legal_transform:` prose lines everywhere; all
  status-string answers; capstone `marker=` givens.
- **Answers**: numeric leaf content in ≥85% of samples per substage.

## 6. Coverage report

- The band never extracts claims from a statement the model hasn't seen the
  skeleton of — every 18.1 statement is the same square-gap inequality. The
  redesign's 4 statement families are the minimum; a fifth (modular statement →
  claims) would bridge to 18.6.
- No negative examples in the schema stages: a malformed ledger (missing
  dependency, uncovered case) that must be REJECTED with the specific defect as
  the answer. Recommend one reject lane in 18.2 (cycle) and 18.7 (missing
  residue) at ≤15% weight — this is what "audit" means and it currently doesn't
  exist anywhere in 18.
- 18.15 is the only feed into 29.4 (Lean statement parse); it needs coefficient
  variety (negative/zero slopes) more than new lanes.

## 7. Cert-oracle notes

- `formal_state.py:39` claim schema fires only on stage 18.1 (+24.2): KEEP the
  `claim: Ck = <body>` + `check: claims cover …` surface → still C2. Payloads
  are already math-notation under the redesign.
- `formal_state.py:41` dep schema (18.2/24.3/24.13): KEEP `depends_on:`-style
  edge line — under the unified grammar this is `claim: D1 = L_tgt ← {…}`;
  **ORACLE-UPDATE**: the dep-schema parser must accept the `claim: Dk = X ← {Y}`
  form or the generator keeps emitting a literal `depends_on:` line (either is
  fine; decide at implementation).
- `nt_quadratic_residue_contradiction`: KEEP-PARSEABLE verbatim in 18.6 (the
  check line recomputes the table — real backstop, any modulus).
- `branch_exhaustive` / `proof_graph`: KEEP in 18.7/18.10/18.16.
- `theorem_preconditions`: KEEP in 18.9 (not stage-gated).
- `algebra_affine_value` / `algebra_inequality_gap` / `geometry_coordinate_distance`
  leaves (18.3/18.4/18.5): these `verified_by:` names exist in the algebra/geometry
  oracles — KEEP the `prove_leaf:` + `verified_by:` pair but confirm the payload
  regex at implementation (surface-match risk; do not assume they recompute more
  than the leaf value).
- Trap (from brief): none of these oracles grade the `answer:` line against the
  recomputed value except via `gen_em` — promoting computed values into `answer:`
  is exactly what makes eval honest again.
