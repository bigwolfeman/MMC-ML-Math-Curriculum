# Band D — Stages 50.x–51.x (Number-Theory Closure) Redesign

Builder: `_build_nt_closure_data`, rounded_closure.py:1195-1562.
All shared defects from `00-family-map-and-shared-diagnosis.md` apply
(b64 check line, dead case lanes, 4-tuple standard pools).

## 1. Diagnosis per lane

| Stage | Title | Ans (triage/20 seeds) | Defect beyond shared |
|---|---|---|---|
| 50.1 | Valuations and LTE Gates | 3 | answer `valuation=` printed in question (D2); no LTE anywhere (D6) |
| 50.2 | Orders Modulo n | 3 | `order=` in question (D2) |
| 50.2.1 | Order Coprimality | 2 | `valid=True/False` printed in question — verdict is a copy |
| 50.2.2 | Order Minimality | 2 | `true_order=` printed next to `claimed_order=` — comparison pre-done |
| 50.2.3 | Order Divisibility | 1 | constant `divides` (D3); `phi=` and `order=` both printed |
| 50.2.4 | Order Cycle Ledger | 1 | `powers=[...]` printed; answer=order, in the surface |
| 50.3/.1 | Fermat | 1 | answer is `pow(a,p−1,p)` = **always 1** for the valid pools |
| 50.3.2 | Euler | 1 | same: `pow(a,φ,n)` = 1 whenever gcd=1 — constant by theorem |
| 50.3.3 | Wilson | 4 | answer = p−1; `factorial_mod=` printed (D2) |
| 50.3.4 | Power Theorem Selection | 3 | `valid=`, `residue=` printed; routing skill reduced to copying |
| 50.4 | Modulus Selection | 4 | answer = `value % moduli[-1]` — copy of last row of printed `residues=` table; "selection" never happens |
| 50.5 | Quadratic Residue Tables | 1 | constant `residue`: query is picked FROM the residue set, so membership always true |
| 50.6 | Divisor Function Ledgers | 4 | τ not printed, but trace shows zero computation (magic jump) |
| 51.1 | Non-Coprime CRT | 4 | `solution=` printed (D2) |
| 51.2/.1/.2/.3/.4 | Descent Atoms | 1 each | constant `smaller`; both measures printed; nothing descends more than one step |
| 51.3/.1 | Vieta second root | 2 | `roots=(l,s)` printed INCLUDING the answer root (D2) |
| 51.3.2 | Vieta Integrality | 1–2 | `integral=` printed |
| 51.3.3 | Vieta Positivity | 2 | `descends=` printed |
| 51.3.4 | Vieta Descent Step | 2 | `before_root/after_root` printed; answer = after_root = copy |
| 51.4 | Multiplicative Merge | 4 | factors printed; τ computed nowhere visible |
| 51.5 | Pell | 1 | constant `pell` (D3) |
| 51.5.1 | Pell Nonsquare Gate | 2 | `valid=` printed |
| 51.5.2 | Pell Fundamental Seed | 4 | answer `x,y` = the seed printed in the question |
| 51.5.3 | Pell Recurrence Step | 3 | `next=` printed (D2) |
| 51.5.4 | Pell Solution Ledger | 3 | answer = len(solutions) of a printed list |
| 51.6 | NT Proof Assembly II | 1 | constant `assembled`; leaves never hand anything to each other |

Sample quote (band_50/stage_50.1.md, sample 1):

```text
Q: Resolve the valuations and LTE gates instance with p=2, value=48, valuation=4.
<|0|> given: family=rounded_50_valuations_and_lte_gates; p=2, value=48, valuation=4
...
<|7|> check: rounded_closure data=b64:eyJhbnN3ZXIiOiI0Iiwi...   ← answer "4" inside the blob
<|9|> answer: 4
```

The answer appears three times before the answer line (question, given, blob).

## 2. Lane redesign

Merges (curriculum/stages.py co-change required):

- **50.2 family** absorbs 50.2.1–50.2.4. One question surface: "order of a
  mod n". Lanes inside the generator: (main, ~70%) compute ord via the
  divisors-of-φ ladder; (~15%) minimality audit — question supplies a
  *claimed* exponent, answer = true order (not a verdict); (~15%) reject —
  gcd(a,n)=g>1 shown, answer `undefined`. 50.2.3's theorem (ord ∣ φ) and
  50.2.4's power ledger become *lines of the main trace* (the `use:` and
  `eval:` ladder), not stages.
- **50.3 family** absorbs 50.3.1–50.3.4. The skill worth teaching is not
  "a^(p−1) mod p" (constant 1 by theorem) but **exponent reduction**:
  compute a^E mod n for large E by reducing E mod (p−1) or mod φ(n).
  Routing (50.3.4) survives as a `route:` atom chosen from data:
  n prime → `fermat`; n composite, gcd=1 → `euler`; task "(n−1)! mod n" →
  `wilson`; gcd>1 → reject branch. Answers = residues, fully varied.
- **50.4** becomes real modulus selection: "can N be a perfect square if
  N≡r (mod m)?" — enumerate squares mod m, gate membership, answer =
  smallest witness x with x²≡r or `none`. (This is the tactic stages 25–28
  call `mod_reduce`; align the atom name.)
- **50.5** merges with 50.4's enumeration core but keeps its own stage:
  "is q a QR mod m" with q sampled from BOTH residues and non-residues
  (current code picks q from the residue set — membership constant true).
  Answer = witness or `none`.
- **51.2 family** (all four descent maps) collapses to ONE stage with the
  map as data: run the descent to termination, answer = terminal value or
  step count. Scalar/parity(Euclid)/valuation/lex are branch lanes of one
  question surface. Note: valuation descent duplicates 50.1 — keep it as
  the ≤15% lane, not a substage.
- **51.3 family** absorbs .1–.4: given S,P and one root, compute the other
  root with the integrality (discriminant) and positivity gates INLINE;
  the "jump" lane iterates once: (r₁,P) → (r₂,P/r₂-shape). Answer = root
  value(s).
- **51.5 family** absorbs .1–.4: verify seed, apply recurrence once,
  answer = next solution pair. Nonsquare gate = reject lane.
- **Dies:** nothing outright — every title maps to a real skill; it's the
  realizations that die. 50.2.3, 50.2.4, 51.2.1–51.2.4, 51.3.1, 51.5.1,
  51.5.4 stop being substages (they were single trace-lines dressed as
  curricula).

Post-merge substage count: 50.x: 6 → 6 (50.1, 50.2, 50.3, 50.4, 50.5,
50.6); 51.x: 16 → 6 (51.1–51.6). Same topic coverage, ~16 fewer
flashcard lanes.

## 3. Exemplar traces (arithmetic machine-verified, scratchpad/bandD_verify*.py)

### 50.1 valuation (main lane)

Q: "Find the exact power of 3 dividing 162."
```text
<|0|> given: p=3, n=162
<|1|> goal: v_3(162)
<|2|> rw: 162=3·54
<|3|> rw: 54=3·18
<|4|> rw: 18=3·6
<|5|> rw: 6=3·2
<|6|> gate: 3∤2
<|7|> check: 3^4·2=81·2=162 ✓
<|8|> answer: 4
```

Q: "What is the largest k with 5^k ∣ 175?"
```text
<|0|> given: p=5, n=175
<|1|> goal: v_5(175)
<|2|> rw: 175=5·35
<|3|> rw: 35=5·7
<|4|> gate: 5∤7
<|5|> check: 5^2·7=25·7=175 ✓
<|6|> answer: 2
```
Variation shown: ladder depth tracks v_p (2 vs 4 rw lines); answer =
ladder depth. Third sample p=2, n=48 → 4 rw lines, answer 4.

**LTE lane (new, fixes D6):** LTE: v_p(aⁿ−bⁿ)=v_p(a−b)+v_p(n) for odd p, p∤a,b.

Q: "p=3 divides a−b for a=5, b=2. Compute v_3(5^3−2^3)."
```text
<|0|> given: p=3, a=5, b=2, n=3
<|1|> goal: v_3(5^3−2^3)
<|2|> gate: 3∣5−2=3; 3∤5; 3∤2
<|3|> use: lte(3;5,2,3): v_3(5^3−2^3)=v_3(5−2)+v_3(3)
<|4|> eval: v_3(3)=1, v_3(3)=1
<|5|> rw: v_3(5^3−2^3)=1+1=2
<|6|> check: 5^3−2^3=125−8=117=9·13 ✓
<|7|> answer: 2
```
(117=9·13, v_3=2 ✓ — verified.)

### 50.2 multiplicative order (main lane)

Q: "Compute the multiplicative order of 2 modulo 11."
```text
<|0|> given: a=2, n=11
<|1|> goal: ord_11(2)
<|2|> fact F1: φ(11)=11−1=10  [prime]
<|3|> use: ord∣φ: ord_11(2)∈{1,2,5,10}  [F1]
<|4|> eval: 2^1=2≢1
<|5|> eval: 2^2=4≢1
<|6|> eval: 2^5=32=2·11+10≡10≢1
<|7|> rw: ord_11(2)=10
<|8|> check: 2^10=(2^5)^2≡10^2=100=9·11+1≡1 ✓
<|9|> answer: 10
```

Q: "Find the order of 2 in the multiplicative group mod 7."
```text
<|0|> given: a=2, n=7
<|1|> goal: ord_7(2)
<|2|> fact F1: φ(7)=7−1=6  [prime]
<|3|> use: ord∣φ: ord_7(2)∈{1,2,3,6}  [F1]
<|4|> eval: 2^1=2≢1
<|5|> eval: 2^2=4≢1
<|6|> eval: 2^3=8=7+1≡1
<|7|> check: 3∣6 ✓
<|8|> answer: 3
```

Minimality lane: Q: "Is 8 the order of 2 mod 5? Give the true order."
2^4=16=3·5+1≡1 and 4<8 → answer 4 (with `gate: 4∣8` divisor audit).
Reject lane: Q: "Order of 6 mod 15?" →
`gate: gcd(6,15)=3≠1 ✗` → `answer: undefined`.

### 50.3 exponent reduction with theorem routing

Q: "Compute 3^100 mod 7."
```text
<|0|> given: a=3, E=100, n=7
<|1|> goal: 3^100 mod 7
<|2|> route: fermat
<|3|> gate: gcd(3,7)=1
<|4|> use: fermat(3,7): 3^6≡1 (mod 7)
<|5|> rw: 100=16·6+4
<|6|> rw: 3^100≡(3^6)^16·3^4≡3^4
<|7|> eval: 3^4=81=11·7+4≡4
<|8|> check: 81−4=77=11·7 ✓
<|9|> answer: 4
```

Q: "Find the remainder of 7^43 on division by 20."
```text
<|0|> given: a=7, E=43, n=20
<|1|> goal: 7^43 mod 20
<|2|> route: euler
<|3|> gate: gcd(7,20)=1
<|4|> fact F1: φ(20)=20·(1/2)·(4/5)=8  [20=2^2·5]
<|5|> use: euler(7,20): 7^8≡1 (mod 20)  [F1]
<|6|> rw: 43=5·8+3
<|7|> eval: 7^43≡7^3=343=17·20+3≡3
<|8|> check: 343−3=340=17·20 ✓
<|9|> answer: 3
```

Wilson lane: Q: "Compute 10! mod 11."
`use: wilson(11): 10!≡−1 (mod 11)` → `rw: −1≡11−1=10` → answer 10.
(10! mod 11 = 10 ✓.) Answer varies with p.

### 50.4 modulus selection (impossibility by residue)

Q: "Decide whether a perfect square can leave remainder 3 when divided by 4."
```text
<|0|> given: r=3, m=4
<|1|> goal: x with x^2≡3 (mod 4), or none
<|2|> eval: 0^2≡0, 1^2≡1, 2^2=4≡0, 3^2=9=2·4+1≡1
<|3|> fact F1: squares mod 4 = {0,1}  [enum]
<|4|> gate: 3∉{0,1}  [F1] ✗
<|5|> qed: 4 residues enumerated, none square to 3
<|6|> answer: none
```
Witness variant: r=2, m=7 → `eval:` ladder, `inv: 3^2=9=7+2≡2 → x=3`,
`check: 3^2−2=7 ✓`, answer 3. Answer entropy = witness values ∪ {none}.

### 50.6 divisor functions

Q: "How many positive divisors does 72 have?"
```text
<|0|> given: n=72
<|1|> goal: τ(72)
<|2|> rw: 72=8·9=2^3·3^2
<|3|> use: τ multiplicative: τ(2^3·3^2)=(3+1)(2+1)
<|4|> eval: (3+1)(2+1)=4·3=12
<|5|> check: τ(2^3)=4, τ(3^2)=3, gcd(8,9)=1 ✓
<|6|> answer: 12
```
σ-variant: Q "...sum of divisors of 72": σ=(1+2+4+8)(1+3+9)=15·13=195 ✓.
Asking τ vs σ vs φ from the same factorization triples answer entropy.

### 51.1 non-coprime CRT

Q: "Find the smallest x≥0 with x≡2 (mod 6) and x≡5 (mod 9)."
```text
<|0|> given: x≡2 (mod 6), x≡5 (mod 9)
<|1|> goal: min x≥0
<|2|> gate: gcd(6,9)=3; 2≡2, 5≡2 (mod 3) ✓
<|3|> rw: x=9k+5
<|4|> sub: 9k+5≡2 (mod 6) → 3k≡−3≡3 (mod 6)
<|5|> rw: k≡1 (mod 2) → k=1
<|6|> eval: x=9·1+5=14
<|7|> check: 14=2·6+2 ✓; 14=1·9+5 ✓
<|8|> answer: 14
```
Second: x≡3 (mod 4), x≡1 (mod 6): gate gcd(4,6)=2, 3≡1≡1 (mod 2) ✓ →
x=7 (7=4+3, 7=6+1 ✓). Reject lane: x≡1 (mod 4), x≡2 (mod 6):
`gate: 1≢2 (mod 2) ✗` → answer `none`.

### 51.2 descent (Euclidean lane — answer = terminal value + step count)

Q: "Run the Euclidean descent (a,b)→(b, a mod b) from (48,18) until the
second entry is 0. Report the terminal first entry."
```text
<|0|> given: start=(48,18), map=(a,b)→(b,a mod b)
<|1|> goal: terminal value
<|2|> rw: 48=2·18+12 → (18,12)
<|3|> rw: 18=1·12+6 → (12,6)
<|4|> rw: 12=2·6+0 → (6,0)
<|5|> gate: second entry 0 → halt
<|6|> check: 6∣48, 6∣18 ✓
<|7|> answer: 6
```
Every line is one descent step; the measure strictly drops ON SCREEN —
this is what "descent atom" should have meant. Valuation lane = 50.1
shape; lex lane = same skeleton with pair compare in `gate:`.

### 51.3 Vieta jumping (merged family)

Q: "x²−10x+21 has root 7. Find the other root; confirm it is a positive
descent."
```text
<|0|> given: x^2−10x+21=0, r1=7
<|1|> goal: r2
<|2|> use: vieta(S=10,P=21): r1+r2=10, r1·r2=21
<|3|> rw: r2=10−7=3
<|4|> gate: 3=21/7 ✓
<|5|> gate: 0<3<7 → descends
<|6|> check: 3^2−10·3+21=9−30+21=0 ✓
<|7|> answer: 3
```
Integrality lane: S=9, P=14 → disc=81−56=25=5², roots (9±5)/2 = 7,2 →
answer `7,2`. Non-square disc → answer `none` with the failed
`gate: isqrt(21)^2=16≠21 ✗` shown on data.

### 51.5 Pell (merged family)

Q: "For x²−2y²=1 with fundamental solution (3,2), apply the composition
step once to (3,2) and give the next solution."
```text
<|0|> given: D=2, seed=(3,2), current=(3,2)
<|1|> goal: next solution
<|2|> gate: 3^2−2·2^2=9−8=1 ✓
<|3|> use: pell_step(D=2): (x,y)→(3x+2·2y, 2x+3y)
<|4|> eval: x'=3·3+4·2=9+8=17
<|5|> eval: y'=2·3+3·2=6+6=12
<|6|> check: 17^2−2·12^2=289−288=1 ✓
<|7|> answer: 17,12
```
Second: D=3, seed (2,1) → next (2·2+3·1, 2+2)=(7,4); 49−48=1 ✓.
Reject lane: D=9 → `gate: 3^2=9 square ✗` → answer `undefined`.

### 51.6 assembly (CRT → divisor count, real handoff, ≤10 lines)

Q: "Let x be the smallest nonnegative solution of x≡2 (mod 6), x≡5 (mod 9). How many divisors does x have?"
```text
<|0|> given: x≡2 (mod 6), x≡5 (mod 9)
<|1|> goal: τ(x)
<|2|> gate: gcd(6,9)=3; 2≡5≡2 (mod 3) ✓
<|3|> rw: x=9k+5; 9k+5≡2 (mod 6) → k=1
<|4|> fact F1: x=9·1+5=14  [crt]
<|5|> rw: 14=2·7  [F1]
<|6|> use: τ multiplicative: τ(2·7)=(1+1)(1+1)=4
<|7|> check: 14=2·6+2 ✓; 14=9+5 ✓
<|8|> answer: 4
```
The leaf value is COMPUTED, CITED (`[F1]`), and CONSUMED — this replaces
the `lemma/depends_on/assemble` liturgy and stays inside the token budget.

## 4. Coverage report (50–51)

- **Missing despite titles:** LTE (added above); lifting to prime powers
  (v_p of a^n−b^n for p=2 case); primitive-root existence/count.
- **Weak:** 50.5 has no Euler-criterion lane (a^((p−1)/2) mod p) — natural
  second lane reusing 50.3's exponent machinery.
- **Genuinely absent from the band but implied by "closure":** sum of two
  squares gate, Legendre symbol multiplicativity. Suggest as 50.5 lanes,
  not new stages.
- **Teaches nothing (fold):** 50.2.3/50.2.4, 51.2.1–.4, 51.3.1, 51.5.1,
  51.5.4 — single-fact flashcards, absorbed as trace lines above.
- Answers now bounded ≤4 digits except Pell next-pairs (577,408 in the
  current pools — cap iteration at the second solution to respect the
  magnitude rule).

## 5. Cert-oracle notes (50–51)

Oracle: `certification/oracles/rounded_closure.py` ops `nt_valuation`,
`nt_multiplicative_order`, `nt_order_coprime_gate`, `nt_order_minimality_gate`,
`nt_order_divides_phi`, `nt_order_cycle_ledger`, `nt_fermat_power`,
`nt_euler_power`, `nt_wilson_prime_gate`, `nt_power_theorem_selection`,
`nt_residue_table_selection`, `nt_quadratic_residue_table`,
`nt_divisor_functions`, `nt_non_coprime_crt`, `nt_descent_*`, `nt_vieta_*`,
`nt_pell_*` — all parse the b64 payload only. Status: **ORACLE-UPDATE**.
Recompute logic is reusable as-is; new extraction = parse question params
(now complete) and recompute the expected answer; optionally C2-verify the
`check:` back-substitution line (`3^4·2=81·2=162`) by exact evaluation.
NEW-OP needed for the LTE lane (`nt_lte_step`: verify p∣a−b, p∤a, p∤b,
and v_p(aⁿ−bⁿ)=v_p(a−b)+v_p(n) by direct recompute on the ≤4-digit data).
