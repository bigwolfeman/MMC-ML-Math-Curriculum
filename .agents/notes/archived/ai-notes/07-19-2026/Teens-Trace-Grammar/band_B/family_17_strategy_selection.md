# Family 17 — Strategy Selection (17.1–17.15)

## 1. Family map

Two builders, one skill ("pick the legal opening move"), two dialects:

| Stages | Builder | Mechanism |
|---|---|---|
| 17.1–17.7 | `src/olympiad_data/generators/strategy_recognition.py` (`_recognition_steps`, :138–166; per-stage classes :209–597) | binary/ternary lane choice; trace skeleton is 9 fixed lines from `_CANONICAL_TRACE_PAYLOADS` (:59–135) |
| 17.8–17.15 | `src/olympiad_data/generators/olympiad_capstone.py` (spec table :199–278, question templates :371) | "first-move" flashcards keyed by `lane=edge/repair/handoff` + decorative `n` |

Cert oracle: `certification/oracles/mixed.py` (`stage17_mixed_strategy_*`, gated
`stage.startswith("17.")`, :119–120). It parses `given: candidates=...; true=...; false=...`,
`choice:`, `first_move:`, `precondition_check: choice_valid; requires={...}`,
`reject: blocked; requires={...}` and checks *set consistency between trace lines* —
it never touches the question. So it certifies the liturgy, not the reasoning.

## 2. Diagnosis

**17.1–17.7 (2–3 distinct answers each).** The trace's own `given:` line ships the
classification labels: `true={target_universal_bound,...}` IS the answer
(strategy_recognition.py:150–152). Nothing is derived; the model reads the verdict
off line 0. The sampled number `n` is printed but never used (`n=999` in
`x^2+999-2x\sqrt{999}` only re-appears inside the constant `first_move` string).
All 9 lines except `first_move:` are lane-constant. Sample (17.1):

```text
Q: Identify the first strategy for the expression $x^2+999-2x\sqrt{999}$.
<|0|> given: candidates={exact_solve,...}; true={target_universal_bound,nonnegative_square}; false={target_solution_set,...}
...
<|5|> choice: inequality_bound
A: inequality_bound
```

Answer = f(lane), lane leaked in given → the model learns `true=X ⇒ answer=g(X)`,
a lookup, not recognition.

**17.8–17.15 (ALL answer-collapsed, 1 distinct answer each).** Worse: the question
does not state a mathematical problem at all —
`Q: Select the legal opening leaf for lane=edge at n=99.` The `n` is decorative,
`lane` is generator-internal vocabulary surfaced to the user, and the answer is a
constant English sentence (`"check positivity then choose AM-GM/Cauchy family"`,
17.8). Sample (17.12): every seed answers `set u=x+1`. These eight substages are
**pure liturgy recall with prose answers in the answer channel** — the worst class
in the band (with 18/22).

Ungrounded literals: none (nothing is computed), but the dual defect: **grounded
noise** — every stated number is unused.

## 3. Redesign: route-then-execute

The salvage principle (per trace-grammar-proposal.md "Tactic selection"): selection
is taught by *which atoms the model emits*, and made honest by *executing the chosen
opening 1–3 steps to a computed answer*. `route:` carries the explicit selection
(closed enum); the answer is the numeric outcome, so answer entropy comes back and
a wrong route can't produce the right answer by liturgy.

Question contract: states the actual math object with all data, and (for the
17.8–15 descendants) names the tempting distractor so its rejection is grounded.

### 17.1 exact-solve vs bound

Q: *"Decide the opening — exact solve or completing-square bound — for $(x-7)^2=0$, and carry it out: give $x$."*

```text
<|0|> given: (x−7)^2=0
<|1|> goal: x
<|2|> route: exact_solve
<|3|> gate: (x−7)^2=0 ⇔ x−7=0
<|4|> rw: x−7=0 → x=7
<|5|> check: (7−7)^2=0 ✓
<|6|> answer: 7
```

Q: *"Decide the opening — exact solve or completing-square bound — for $q(x)=x^2-6x+13$ over all reals, and carry it out: give $\min q$."*

```text
<|0|> given: q(x)=x^2−6x+13
<|1|> goal: min q
<|2|> route: bound
<|3|> rw: x^2−6x+13 = (x−3)^2+4
<|4|> gate: (x−3)^2 ≥ 0
<|5|> eval: min q = 0+4 = 4
<|6|> eq_iff: x=3 ← −(−6)/2=3
<|7|> check: q(3)=9−18+13=4 ✓
<|8|> answer: 4
```

(Verified: (x−3)²+4 = x²−6x+13 ✓; q(3)=4 ✓.) Answers now range over the sampled
root/vertex data. Route stays learnable: goal `x` (solution set) vs `min q`
(universal bound) is the visible discriminator — exactly the recognition skill,
now derived from the goal shape instead of leaked.

Q: *"...for $q(x)=x^2+10x+31$: give $\min q$."*
→ `rw: x^2+10x+31 = (x+5)^2+6`, `eval: min q = 6`, `check: q(−5)=25−50+31=6 ✓`,
`answer: 6`. (Verified.)

### 17.2 synthetic vs coordinate

Q: *"Circle $x^2+y^2=25$, line $y=3$. Choose the synthetic or coordinate opening and carry it out: how many intersection points?"*

```text
<|0|> given: x^2+y^2=25, y=3
<|1|> goal: #(line ∩ circle)
<|2|> route: coordinate
<|3|> sub: y=3 → x^2+9=25
<|4|> rw: x^2=25−9=16
<|5|> inv: x^2=16 → x=±4
<|6|> check: 16+9=25 ✓
<|7|> answer: 2
```

Q: *"Cyclic quadrilateral $ABCD$ with $\angle A=78°$. Choose the synthetic or coordinate opening and carry it out: find $\angle C$."*

```text
<|0|> given: cyclic(ABCD), ∠A=78°
<|1|> goal: ∠C
<|2|> route: synthetic
<|3|> use: cyclic_opposite(ABCD): ∠A+∠C=180°
<|4|> eval: ∠C=180−78=102°
<|5|> check: 78+102=180 ✓
<|6|> answer: 102
```

Variant B2 (tangent-line lane, same surface): d(center,line)=r ⇒ answer 1;
d>r ⇒ answer 0 — the 0/1/2 split makes the coordinate lane's answer a real
function of the sampled (r, d).

### 17.3 direct count vs recurrence

Q: *"How many subsets does a 10-element set have? Choose direct counting or a recurrence and carry it out."*

```text
<|0|> given: |S|=10
<|1|> goal: #subsets
<|2|> route: direct_count
<|3|> use: product_rule: #= 2^10
<|4|> eval: 2^10=1,024
<|5|> check: 2^10=2·2^9=2·512=1,024 ✓
<|6|> answer: 1,024
```

Q: *"Tilings of a length-5 board by monomers and dominoes: choose direct counting or a recurrence and carry it out."*

```text
<|0|> given: board 1×5, tiles {1,2}
<|1|> goal: T(5)
<|2|> route: recurrence
<|3|> rw: T(n)=T(n−1)+T(n−2); T(1)=1, T(2)=2
<|4|> eval: T(3)=2+1=3
<|5|> eval: T(4)=3+2=5
<|6|> eval: T(5)=5+3=8
<|7|> check: 5+3=8 ✓
<|8|> answer: 8
```

(Verified: 1,2,3,5,8.) Board length capped ≤8 so the chain fits the 10-line budget.

### 17.4 modular obstruction vs CRT vs finite bound

Q: *"Find the least $x\ge 0$ with $x≡2 \pmod 5$ and $x≡3 \pmod 7$. Pick the number-theoretic opening and carry it out."*

```text
<|0|> given: x≡2 (mod 5), x≡3 (mod 7)
<|1|> goal: min x≥0
<|2|> route: crt
<|3|> sub: x=2+5t → 2+5t≡3 (mod 7)
<|4|> rw: 5t≡1 (mod 7)
<|5|> inv: 5·3=15≡1 (mod 7) → t≡3
<|6|> eval: x=2+5·3=17
<|7|> check: 17=3·5+2, 17=2·7+3 ✓
<|8|> answer: 17
```

(Verified: 17 mod 5 = 2, 17 mod 7 = 3.)

Q: *"How many pairs of positive integers $x\le y$ have $xy=12$? Pick the opening and carry it out."*

```text
<|0|> given: xy=12, 0<x≤y
<|1|> goal: #pairs
<|2|> route: finite_bound
<|3|> gate: x≤√12<4 → x∈{1,2,3}
<|4|> case: x=1 → y=12; x=2 → y=6; x=3 → y=4
<|5|> check: 1·12=12, 2·6=12, 3·4=12 ✓
<|6|> answer: 3
```

Q: *"How many $x$ in $\{0,…,7\}$ satisfy $x^2≡5 \pmod 8$? Pick the opening and carry it out."*

```text
<|0|> given: x^2≡5 (mod 8), x∈{0,…,7}
<|1|> goal: #solutions
<|2|> route: modular_table
<|3|> eval: squares mod 8: 0,1,4,1,0,1,4,1 → {0,1,4}
<|4|> gate: 5∉{0,1,4}
<|5|> check: 25 mod 8 = 1 ≠ 5 ✓
<|6|> answer: 0
```

(Verified: squares mod 8 of 0..7 = 0,1,4,1,0,1,4,1.) The "no solution" verdict
becomes the computed count 0, and solvable samples (target∈{0,1,4}) give counts
2/4 — answer varies.

### 17.5 invariant recognition

Q: *"A counter starts at 100; each move adds 3 or subtracts 6. Which residue is invariant, and what is its value?"*

```text
<|0|> given: start=100; moves {+3,−6}
<|1|> goal: invariant residue
<|2|> route: residue_invariant
<|3|> fact F1: 3≡0, −6≡0 (mod 3)  [eval]
<|4|> gate: Δ≡0 (mod 3)  [F1]
<|5|> eval: 100 mod 3 = 1
<|6|> check: 100=33·3+1 ✓
<|7|> answer: 1 (mod 3)
```

(Verified: 100=99+1.) Answer ranges over residue × modulus. Reachability verdict
lanes ("can you reach 45?") stay as ≤15% edge cases with answer = yes/no + both
computed residues shown in the trace.

### 17.6 substitution recognition

Q: *"$x+1/x=3$. Choose the substitution opening and carry it out: find $x^2+1/x^2$."*

```text
<|0|> given: x+1/x=3
<|1|> goal: x^2+1/x^2
<|2|> route: symmetric_substitution
<|3|> sub: s=x+1/x → s=3
<|4|> rw: x^2+1/x^2 = s^2−2
<|5|> eval: 3^2−2=9−2=7
<|6|> check: (x+1/x)^2=x^2+2+1/x^2 ✓
<|7|> answer: 7
```

Q: *"$ (x+4)^2−6(x+4)+8=0$. Choose the substitution opening and carry it out: give all $x$."*

```text
<|0|> given: (x+4)^2−6(x+4)+8=0
<|1|> goal: x
<|2|> route: inner_substitution
<|3|> sub: u=x+4 → u^2−6u+8=0
<|4|> rw: (u−2)(u−4)=0 → u∈{2,4}
<|5|> inv: x=u−4 → x∈{−2,0}
<|6|> check: (−2+4)^2−6·2+8=4−12+8=0 ✓
<|7|> answer: −2, 0
```

(Verified: u²−6u+8=(u−2)(u−4) ✓; x=2−4=−2, x=4−4=0 ✓.)

### 17.7 theorem recognition

Q: *"Cyclic quadrilateral ABCD: AB=600, CD=600, BC=800, DA=800, AC=1,000. Recognize the theorem and compute BD."*

```text
<|0|> given: cyclic(ABCD); AB=600, CD=600, BC=800, DA=800, AC=1,000
<|1|> goal: BD
<|2|> route: ptolemy
<|3|> use: ptolemy(ABCD): AC·BD=AB·CD+BC·DA
<|4|> eval: 600·600+800·800=360,000+640,000=1,000,000
<|5|> rw: 1,000·BD=1,000,000 → BD=1,000
<|6|> check: 1,000·1,000=1,000,000 ✓
<|7|> answer: 1,000
```

Q: *"$x>0$. Recognize the theorem and compute $\min\,(9/x+x)$."*

```text
<|0|> given: x>0
<|1|> goal: min 9/x+x
<|2|> route: am_gm
<|3|> gate: 9/x>0, x>0
<|4|> use: am_gm(9/x,x): 9/x+x ≥ 2√9
<|5|> eval: 2√9=2·3=6
<|6|> eq_iff: 9/x=x ← x=3
<|7|> check: 9/3+3=6 ✓
<|8|> answer: 6
```

(Verified.) CRT lane shares the 17.4 surface with different phrasing.

### 17.8–17.15: kill the flashcard surface, keep the distractor skill

All eight lanes DIE in current form (no problem stated, constant prose answers).
Their one real idea — *reject a tempting illegal move before opening* — survives as
a `gate: … ✗` line with data inside the 17.1–17.7 executed families. Redesign per
substage (each becomes a distractor-armed variant of an executed family, answers
numeric):

| Stage | Replacement lane (question states real data + the tempting move) | Trace core | Answer |
|---|---|---|---|
| 17.8 | *"min of $4/x+x$ for x>0 — Jensen or AM-GM? Jensen needs convexity you haven't checked; carry out the legal one."* | `gate: convexity unchecked ✗ jensen` → `route: am_gm` → execute | min value (4 for a=4: 2√4; verified 4/2+2=4) |
| 17.9 | degenerate-parameter algebra: *"solve $(a−2)x=6$ for a=5; state the degenerate a."* | `gate: a−2=3≠0` → divide | x=2; edge lane a=2 → answer "none" (≤15%) |
| 17.10 | *"solve $5x≡3 \pmod 7$ — inverse or CRT? gcd gate first."* | `gate: \gcd(5,7)=1` → `inv: 5·3≡1` → x=2·3? execute: x≡3·3=9≡2 | 2 (verified 5·2=10≡3) |
| 17.11 | counting-method choice on real instance (subsets/tilings/binomial) | as 17.3 + distractor gate (`✗ direct product: choices dependent`) | count |
| 17.12 | *"f(x+1)=f(x)+3, f(0)=5; find f(4) — first substitution?"* | `route: chain_substitution`; eval f(1..4) | 17 (5+3·4, verified) |
| 17.13 | power-of-point precondition: *"P with PA=4, PB=9 on one secant; PC=6 on another; P outside. Find PD."* | `gate: P outside ✓` → PA·PB=PC·PD → PD=36/6 | 6 (verified 4·9=36=6·6) |
| 17.14 | metric target ⇒ coordinates: *"A=(0,0), B=(3,4): synthetic or coordinate? compute AB."* | `route: coordinate`; eval √(9+16)=5 | 5 |
| 17.15 | genuine two-move plan: complete-square THEN bound: *"min of $(x^2−6x+13)+(y^2+10y+31)$"* | rw both squares; gate both ≥0; eval 4+6=10 | 10 (verified from 17.1 pieces) |

Every replacement keeps the substage's *named skill* (the spec-table `title`) but
grounds it in an instance. The `reject:`/`check_fit:` prose atoms are deleted; the
distractor rejection is exactly one `gate: <condition> ✗ <move>` with data.

## 4. Lane redesign summary

- **Merge**: none needed within 17.1–17.7 (each keeps 2–4 lanes, now
  answer-varied). 17.8–15 fold onto the 17.1–7 families as distractor-armed
  variants but keep their stage IDs and skill names.
- **Die**: the `lane=edge/repair/handoff` question surface; `signals:`/`choice:`/
  `check_fit:`/`reject: blocked` prose atoms; `_CANONICAL_TRACE_PAYLOADS` entirely.
- **Answers**: numeric outcome of the executed opening in ≥85% of samples; verdict
  strings only in explicitly-weighted edge lanes (≤15%).
- **Missing lanes worth adding**: a *wrong-route* contrast lane (question asks to
  reject the illegal route by exhibiting its failing gate with numbers, answer =
  the failing gate value) — cheap and directly trains the rejection skill 17.8–15
  wanted.

## 5. Coverage report

- POOR: strategy selection is currently *never consequential* — no substage makes
  the answer depend on choosing correctly. The redesign fixes this globally.
- The band has NO lane where two routes are both legal and the trace must pick the
  cheaper one (real olympiad skill). Candidate new substage 17.16: both routes
  shown as `route:` options, trace executes the shorter (e.g., symmetric sub vs
  brute expansion, both correct, one fits the line budget).
- 17.5 covers only mod 2/3 invariants; weight-invariant (coin problems) and
  parity-of-inversions are absent — fine to defer to stage 26 (invariants).

## 6. Cert-oracle notes

- `oracles/mixed.py` (stage17_mixed_strategy_*): parses `given: candidates/true/false`,
  `choice:`, `first_move:`, `precondition_check:`, `reject:`. **ORACLE-UPDATE
  (rewrite)**: all five parsed surfaces are deleted by this redesign. Replacement
  checks: (a) `route:` value ∈ closed enum for the stage; (b) recompute the
  executed arithmetic per lane (completing-square identity, CRT witness residues,
  recurrence chain, Ptolemy product) — these are simple exact recomputes in the
  style the NT/geometry oracles already use; (c) `gate: … ✗` distractor line names
  a move ∉ the chosen route. The current oracle checks internal set-consistency of
  self-reported labels and would pass a wrong answer with consistent liturgy — no
  loss in deleting it.
- The FE-oracle trap (answer==problem.answer only) does not apply here, but the
  same theater exists: mixed.py never recomputes anything from the question.
