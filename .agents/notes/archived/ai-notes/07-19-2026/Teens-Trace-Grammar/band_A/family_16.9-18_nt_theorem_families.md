# Family: stage-16 NT theorem families — stages 16.9–16.18 (number_theory/theorem_families.py)

## Family map

- File: `src/olympiad_data/generators/number_theory/theorem_families.py` (:183–:1157 for 16.x;
  the 23.x classes below :1160 are band B).
- 16.9 non-coprime CRT (4 lanes), 16.10 inverse/gcd (3), 16.11 Euler/Fermat/Wilson audit (4),
  16.12 multiplicative functions (4), 16.13 quadratic residues (4), 16.14 Pell (4),
  16.15 sum of two squares (4), 16.16 exponential Diophantine (4), 16.17 p-adic edge cases (4),
  16.18 recognition/distractors (4).

## Diagnosis

1. **Massive duplication against 16.1–16.8** — this band is largely a re-run:
   | 16.9–18 stage | duplicates |
   |---|---|
   | 16.9 compatible/incompatible pair | 16.7 `compatible/incompatible_non_coprime_crt` (near-verbatim) |
   | 16.10 inverse_exists/blocked | 16.7 `modular_inverse_exists/blocked` (verbatim) |
   | 16.11 fermat/wilson/euler | 16.3 `fermat_little_theorem`/`wilson_factorial`/`euler_phi_reduction` |
   | 16.13 legendre_reject | 16.1 `legendre_lite_nonresidue` |
   | 16.14 first_solution | 16.8 `pell_first_solution` |
   | 16.15 construct/obstruct | 16.8 `sum_two_squares_representation` + 16.1 `sum_two_squares_obstruction` |
   | 16.16 bounded_unique | 16.8 `exponential_diophantine_bound` |
   | 16.17 p2_lte/lte_invalid/zero_reject | 16.2 (all four lanes) |
2. **16.18 is four hardcoded problems** (theorem_families.py:1114-1133): the data is a fixed
   string per lane (`congruences=((2, 6), (8, 9))` forever); answers are fixed English phrases
   ("non-coprime CRT compatibility"). ans=4, zero sampling. The recognition stage — the one
   whose skill is supposed to be transfer — is a lookup table of size 4.
3. **Answer-format debris**: 16.16 `answer = str(solutions)` emits Python list repr
   (`[(2, 1)]`); 16.12 composite strings `phi=8, tau=6, sigma=28`.
4. **Magic jumps**: 16.10/16.7 `construct: u={inverse}` (no derivation); 16.14 next-solution
   `construct: next=({x'},{y'})` (recurrence never shown); 16.17 `valuation: result=…`
   (doesn't even show the three LTE components 16.2 shows); 16.12 phi/tau/sigma appear
   without local prime-power factors in the base lane.
5. Verdict-heavy: 16.16 three of four lanes constant "no solution"; 16.14 two reject verdicts.

## Redesign principle

Keep 16.9–16.18 as the **execution-hardened second pass**: where 16.1–16.8 introduces a
theorem, the 16.9+ twin must add the machinery the intro stage omits (EEA-style inverse
derivation, solution-set structure, recurrence algebra, audits with both verdicts sampled).
Duplicated intro-level lanes DIE here; unique content stays.

## Exemplar traces (new grammar; arithmetic machine-verified)

### 16.9 non-coprime CRT — keep ONLY the shared-gcd audit content (residue-gap gate with data)

Q: `Merge or reject: $x \equiv 4 \pmod 6$ and $x \equiv 10 \pmod{15}$.`

```text
<|0|> given: x≡4 (mod 6), x≡10 (mod 15)
<|1|> goal: merged class ∨ none
<|2|> eval: gcd(6,15) = 3
<|3|> gate: 10−4 = 6, 3∣6 ✓
<|4|> rw: x = 4+6t → 4+6t ≡ 10 (mod 15) → 6t ≡ 6 (mod 15) → 2t ≡ 2 (mod 5) → t ≡ 1
<|5|> eval: x = 4+6·1 = 10; lcm = 6·15/3 = 30
<|6|> check: 10 = 6+4 ✓; 10 ≡ 10 (mod 15) ✓
<|7|> answer: 10 mod 30
```

Incompatible sample: `x≡4 (mod 6), x≡9 (mod 15)` → `gate: 9−4 = 5, 3∣5? ✗` →
`qed: x mod 3 would be 1 and 0` → `answer: no solution`.
(`same_residue_pair` — merging two identical congruences — DIES: answer echoes the question.)

### 16.10 inverse/gcd — owns ALL inverse content; solution-set lane is the star

Q: `Find all $x$ with $6x \equiv 4 \pmod{10}$.`

```text
<|0|> given: 6x ≡ 4 (mod 10)
<|1|> goal: all x mod 10
<|2|> eval: gcd(6,10) = 2; gate: 2∣4 ✓
<|3|> rw: ÷2 → 3x ≡ 2 (mod 5)
<|4|> eval: 3·2 = 6 = 5+1 → 3⁻¹ ≡ 2 (mod 5)
<|5|> rw: x ≡ 2·2 = 4 (mod 5) → x ∈ {4, 9} mod 10
<|6|> check: 6·4 = 24 = 2·10+4 ✓; 6·9 = 54 = 5·10+4 ✓
<|7|> answer: {4, 9}
```

(gcd solutions = gcd-many classes — the structural lesson 16.7 can't teach. Inverse-exists
lane shows the product certificate `eval: a·u = k·m+1`; blocked lane keeps the gcd gate.
Moduli ≤ 40 so inverses are findable by the shown small multiples.)

### 16.11 Euler/Fermat/Wilson AUDIT — owns the reject direction; compute lanes return to 16.3

Q: `Decide whether Euler's theorem may reduce $10^{99} \bmod 12$, and resolve the residue anyway.`

```text
<|0|> given: 10⁹⁹ mod 12
<|1|> goal: legality + residue
<|2|> eval: gcd(10,12) = 2 ≠ 1
<|3|> gate: euler needs gcd=1 ✗ → no φ-reduction
<|4|> eval: 10¹=10, 10²=100=8·12+4, 10³≡4·10=40=3·12+4
<|5|> rw: 10ᵏ ≡ 4 (mod 12) ∀k≥2 → 10⁹⁹ ≡ 4
<|6|> check: 4·10 = 40 ≡ 4 (mod 12) ✓ (stable)
<|7|> answer: 4
```

(The audit stage now computes the honest answer by direct stabilization AFTER rejecting the
shortcut — "Euler invalid" stops being a terminal verdict and becomes a gate on the path.
Verified: 100=8·12+4, 40=3·12+4, and 10^99 mod 12 = 4.)

### 16.12 multiplicative functions — local factors SHOWN; one goal per question

Q: `Compute $\varphi(72)$.`

```text
<|0|> given: n = 72
<|1|> goal: φ(72)
<|2|> rw: 72 = 8·9 = 2³·3²
<|3|> eval: φ(2³) = 8−4 = 4; φ(3²) = 9−3 = 6
<|4|> eval: φ(72) = 4·6 = 24
<|5|> check: gcd(8,9)=1 ✓ (multiplicativity legal)
<|6|> answer: 24
```

(τ and σ become separate question goals: τ(72) = 4·3 = 12, σ(72) = 15·13 = 195 — all
verified. The `noncoprime_product_gate` audit keeps its reject-the-shortcut line but then
computes the merged factorization, answer = the requested single value.)

### 16.13 quadratic residues — table lane stays; witness/none mix per the 16.1 recipe

Q: `List all quadratic residues modulo 8.`

```text
<|0|> given: modulus 8
<|1|> goal: squares mod 8
<|2|> eval: 0²=0, 1²=1, 2²=4, 3²=9=8+1
<|3|> eval: 4²=16≡0, 5²=25≡1, 6²=36≡4, 7²=49≡1
<|4|> rw: table = {0, 1, 4}
<|5|> check: 8 classes squared, 3 values ✓
<|6|> answer: {0, 1, 4}
```

(Solve-or-reject lane inherits 16.1's exemplar shape with mod-p Euler-criterion stratum:
`eval: 3^((7−1)/2) = 3³ = 27 = 3·7+6 ≡ −1 → nonresidue`. Verified: 27 mod 7 = 6 ≡ −1.)

### 16.14 Pell — next-solution recurrence SHOWN

Q: `The fundamental solution of $x^2-3y^2=1$ is $(2,1)$. Find the next positive solution.`

```text
<|0|> given: x²−3y²=1, fundamental (2,1)
<|1|> goal: next positive solution
<|2|> use: unit²: (2+√3)² = 2²+3·1² + (2·2·1)√3
<|3|> eval: x′ = 4+3 = 7; y′ = 4
<|4|> check: 7²−3·4² = 49−48 = 1 ✓
<|5|> answer: (7, 4)
```

(First-solution lane keeps 16.8's minimality ledger but moves HERE; square-D/negative-D
rejects keep their gates at ≤15% with the factored form shown:
`rw: x²−4y² = (x−2y)(x+2y) = 1 → x−2y = x+2y = ±1 → y=0`.)

### 16.15 sum of two squares — search shown, mixed verdicts

Q: `Represent 29 as a sum of two squares, or show it is impossible.`

```text
<|0|> given: x²+y² = 29
<|1|> goal: witness ∨ none
<|2|> rw: x ≤ √29 → x ≤ 5
<|3|> eval: 29−25 = 4 = 2² ✓
<|4|> wit: x=2, y=5
<|5|> check: 4+25 = 29 ✓
<|6|> answer: (2, 5)
```

Written properly (line 4): `wit: x=5, y=2`. Obstruction sample keeps the 16.1 mod-4 shape.
(Canonicalize pair order (x≤y) — the old lanes emitted both orders across stages.)

### 16.16 exponential Diophantine — enumeration shown; answer format fixed

Q: `Find all nonnegative integers with $2^x+3^y=31$.`

```text
<|0|> given: 2ˣ+3ʸ = 31, x,y ≥ 0
<|1|> goal: all solutions
<|2|> rw: 2ˣ ≤ 30 → x ≤ 4; 3ʸ ≤ 30 → y ≤ 3
<|3|> eval: y=3: 31−27 = 4 = 2² → x=2 ✓
<|4|> eval: y=2: 31−9 = 22 ∉ 2^N; y=1: 28 ∉; y=0: 30 ∉
<|5|> check: 4+27 = 31 ✓
<|6|> answer: (2, 3)
```

(Kills the Python-repr `[(2, 1)]` answers. Parity/mod rejects keep one merged lane at ≤15%
with residues computed: `eval: 2ˣ+2ʸ ≡ 0 (mod 2); 99 ≡ 1 ✗`.)

### 16.17 p-adic edge cases — folds INTO 16.2's family

The four lanes are 16.2's lanes. Keep 16.17 only if the band needs a review slot; then it
must at minimum show the LTE components (the current `valuation: result=…` shows nothing).
Recommendation: FOLD 16.17 into 16.2 and free the slot (candidate: primitive roots, or
v_p of factorials via Legendre's formula — genuinely missing, highly checkable:
`v_5(100!) = 20+4 = 24`, verified).

### 16.18 recognition — SAMPLED route+value (kills the 4-problem lookup table)

Q: `Solve $5u \equiv 1 \pmod{12}$ after naming the first legal move in {crt_merge, lte, residue_table, inverse_gcd}.`

```text
<|0|> given: 5u ≡ 1 (mod 12)
<|1|> goal: first move ∈ {crt_merge, lte, residue_table, inverse_gcd} + solve
<|2|> route: inverse_gcd
<|3|> eval: gcd(5,12) = 1 ✓
<|4|> eval: 5·5 = 25 = 2·12+1 → u = 5
<|5|> check: 5·5 mod 12 = 1 ✓
<|6|> answer: inverse_gcd: 5
```

(Each route family samples its data: CRT pairs, v_p targets, QR targets, inverse targets —
the route is forced by the goal SHAPE, then executed, mirroring 13.16/14.16. Answer =
`route: value` composite.)

## Lane redesign summary

- DIES: 16.9 `same_residue_pair`; 16.10 `inverse_exists/blocked` duplicates in 16.7;
  16.11 compute lanes (return to 16.3 — 16.11 becomes audit+resolve); 16.13 `legendre_reject`
  duplicate of 16.1 (kept only as the Euler-criterion stratum); 16.14 `first_solution`
  duplicate in 16.8 (moves here instead); 16.15/16.16 duplicates in 16.8 (move here);
  16.17 entirely (fold to 16.2); 16.18's four hardcoded instances.
- Answer-format normalization: no Python reprs, no composite `phi=…, tau=…` strings, pair
  answers canonicalized (x≤y).
- Verdict lanes: ≤15% each, always with the failed gate computed on data.

## Coverage report

- After consolidation the 16.x band has ~6 freed substage slots. Priority fills (all
  oracle-checkable): Legendre formula v_p(n!) ; primitive roots / order-lifting;
  divisor-pairing arguments (d ↔ n/d, e.g. τ odd ⟺ square); linear Diophantine general
  solution (x = x₀+bt/g, y = y₀−at/g — currently normalization stops before solving!);
  mod-p inverse via extended Euclid as an explicit algorithm stage.
- The 16.6→16.10 pipeline (normalize → solution classes) is good curriculum after the
  redesign; make the 16.10 questions reference normalized forms the 16.6 stage produces.

## Cert-oracle notes

- `oracles/number_theory.py` problem_type-keyed checkers cover most lanes (see :858-865 for
  the 16.8-family, :1015-1017 for 16.18's choose_* lanes, :2083 for LTE-invalid). Because
  keys are problem_type strings, the lane moves/renames above require re-keying —
  **ORACLE-UPDATE** throughout, but recomputation logic is reusable.
- 16.18: the current checker verifies choice strings against the four hardcoded instances;
  the sampled route+value redesign needs a NEW checker (route: shape-classification is
  deterministic; value: per-route recompute).
- 16.16's answer-format fix breaks any parser expecting the Python repr — grep confirmed the
  oracle recomputes solutions and compares (:865 area), so update the comparison format.
- 16.12 single-goal split: expected values become one number per question — simpler oracle.
- No NEW-OP needs beyond the possible `descent_step`/`normalize` registrations noted in the
  16.1–8 doc.
