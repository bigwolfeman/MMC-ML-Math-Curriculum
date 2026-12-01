# Family: stage-16 NT strategy — stages 16.1–16.8 (number_theory/advanced_strategy.py)

## Family map

- File: `src/olympiad_data/generators/number_theory/advanced_strategy.py` (one class per stage;
  registrations :235, :326, :451, :603, :711, :842, :975, :1142).
- 16.1 modular obstruction (3 lanes), 16.2 valuation/LTE (4), 16.3 orders/Euler/Fermat/Wilson (5),
  16.4 infinite descent (4), 16.5 Vieta jumping (4), 16.6 gcd normalization (4),
  16.7 CRT construction (5), 16.8 bounding (4).

## Diagnosis

Mathematically the strongest file in band A (real theorems, real preconditions, LTE components
shown, CRT constructed, bounded Pell search with a minimality ledger). Remaining defects:

1. **Obstruction stages are verdict-collapsed**: 16.1's three lanes ALL answer a rejection
   string (ans=2 across 30 seeds). "Obstruction question → answer 'no solution'" is learnable
   without doing the math. Same pattern in 16.4 (4 verdict lanes) and the reject lanes of
   16.5/16.6/16.7.
2. **Fabricated measure theater** — advanced_strategy.py:696:
   `check: prove_leaf: squarefree_descent prime=…; measure_before={prime+1}; measure_after=1; …`
   `measure_before = prime+1` is an invented number tied to nothing in the trace. This is
   exactly the no-theater defect class; the honest descent measure is x+y of the actual pair,
   which the trace never instantiates.
3. **Magic jumps**:
   - 16.3 `check: 3^60 mod 101 = …` — the reduced power is never computed (needs repeated
     squaring or smaller pools);
   - 16.3 `construct: candidate_order=…` — the order materializes; the powers ledger only
     covers proper divisors;
   - 16.7 `construct: u={inverse}` — no extended-Euclid or verification-product path shown
     (the check line does show the product — keep that, add the derivation).
4. **Prose skeleton**: `signals:` + `_strategy_step` legality sentences (:33-44) on all lanes.
5. **Magnitudes**: 16.8 `factor_pair_bound` products up to ~10⁶ → answers listing dozens of
   pairs; exponent pools to 1,000 are fine where mod arithmetic is shown, not where it isn't.

## Exemplar traces (new grammar; arithmetic machine-verified)

### 16.1 modular obstruction — MIX solvable and unsolvable; answer = witness ∨ "no solution"

Q: `Determine all solutions of $x^2 \equiv 7 \pmod 9$, or show none exist.`

```text
<|0|> given: x² ≡ 7 (mod 9)
<|1|> goal: solve ∨ prove none
<|2|> eval: squares mod 9: 0,1,4,0,7,7,0,4,1 → {0,1,4,7}
<|3|> gate: 7 ∈ {0,1,4,7} ✓
<|4|> inv: 4² = 16 = 9+7 → x=4
<|5|> check: 16 mod 9 = 7 ✓
<|6|> answer: x ≡ ±4 (mod 9)
```

Q: `Determine all solutions of $x^2 \equiv 5 \pmod 9$, or show none exist.`

```text
<|0|> given: x² ≡ 5 (mod 9)
<|1|> goal: solve ∨ prove none
<|2|> eval: squares mod 9: 0,1,4,0,7,7,0,4,1 → {0,1,4,7}
<|3|> gate: 5 ∈ {0,1,4,7}? ✗
<|4|> qed: 5 ∉ squares mod 9
<|5|> answer: no solution
```

Lane: two-squares lane.
Q: `Can $x^2+y^2=43$ be solved in integers?`

```text
<|0|> given: x²+y² = 43, integers
<|1|> goal: solve ∨ prove none
<|2|> eval: 43 = 4·10+3 → 43 ≡ 3 (mod 4)
<|3|> eval: squares mod 4: {0,1} → sums ∈ {0,1,2}
<|4|> gate: 3 ∈ {0,1,2}? ✗
<|5|> qed: x²+y² ≢ 3 (mod 4)
<|6|> answer: no solution
```

The solvable/unsolvable mix (~50/50) is the core fix: the model must run the table, not
pattern-match the question frame. The same recipe applies to every reject lane in this file.

### 16.2 LTE — components computed AND the small case verified directly

Q: `Compute $v_3(4^6-1)$.`

```text
<|0|> given: v₃(4⁶−1)
<|1|> goal: compute
<|2|> gate: 4−1 = 3, 3∣3 ✓ → odd-prime LTE
<|3|> use: lte(3): v₃(4⁶−1) = v₃(4−1)+v₃(6)
<|4|> eval: v₃(3) = 1; v₃(6) = v₃(2·3) = 1
<|5|> eval: 1+1 = 2
<|6|> check: 4⁶−1 = 4096−1 = 4095 = 9·455; 4+5+5=14 → 3∤455 ✓
<|7|> answer: 2
```

(The check DIRECTLY verifies the valuation on the actual number — pick base/exponent pools so
baseᵉ ≤ 10⁴ for the checkable stratum; larger exponents keep only the component-sum check.
The p=2 branch keeps its three-component sum with the same treatment. `zero_valuation` and
`lte_precondition_invalid` reject lanes survive at ≤15% with gates shown.)

### 16.3 orders / Euler / Fermat — powers ledger and repeated squaring SHOWN

Q: `Find the multiplicative order of 2 modulo 7.`

```text
<|0|> given: base 2, modulus 7
<|1|> goal: ord₇(2)
<|2|> gate: gcd(2,7)=1 ✓
<|3|> eval: 2¹=2, 2²=4, 2³=8=7+1 → 1
<|4|> rw: ord₇(2) = 3
<|5|> check: 3 ∣ φ(7)=6 ✓
<|6|> answer: 3
```

Q: `Compute $3^{100} \bmod 7$.`

```text
<|0|> given: 3¹⁰⁰ mod 7
<|1|> goal: residue
<|2|> gate: gcd(3,7)=1 ✓ → fermat: 3⁶ ≡ 1 (mod 7)
<|3|> eval: 100 = 6·16+4 → 3¹⁰⁰ ≡ 3⁴
<|4|> eval: 3² = 9 = 7+2 → 2; 3⁴ ≡ 2² = 4
<|5|> check: 81 = 7·11+4 ✓
<|6|> answer: 4
```

(Moduli ≤ 101 but reduced exponents ≤ 8 so the final power is 1–2 squaring lines. Wilson lane
keeps its p−1 answer with the −1≡p−1 rewrite; `phi_divisor_count`'s composite answer string
"phi=…, tau=…" splits into single-goal questions — composite string answers are exact-match
poison.)

### 16.4 infinite descent — honest measure, fabricated prove_leaf DIES

Q: `Show that $x^2=3y^2$ has no solution in positive integers.`

```text
<|0|> given: x,y>0, x² = 3y²
<|1|> goal: no positive solution
<|2|> rw: 3 ∣ x² → 3 ∣ x → x = 3z
<|3|> rw: 9z² = 3y² → y² = 3z²
<|4|> rw: (y,z) solves x² = 3y²; z = x/3 < x
<|5|> qed: y+z < x+y ∀ solutions → none
<|6|> answer: no positive solutions
```

(Aligns with the Stage-25-28 TRACES.md descent surface: `descent_step`-shaped content can be
emitted with `register_op("descent_step")` if the proof-band oracle needs that exact op —
the payloads above are already oracle-parseable divisibility steps. Reject lanes
(`square_multiplier_reject`, `zero_measure_reject`) survive ≤15% each, gates shown with data:
`wit: x=2y solves x²=4y² → descent illegal`.)

### 16.5 Vieta jumping

Q: `$t^2-14t+45=0$ has root $t=9$. What root does the Vieta jump produce?`

```text
<|0|> given: t²−14t+45 = 0, root t=9
<|1|> goal: other root
<|2|> use: vieta: t+t′ = 14
<|3|> rw: t′ = 14−9 = 5
<|4|> check: 9·5 = 45 ✓
<|5|> answer: 5
```

(nonmonic reject lane keeps its gate — `gate: 3∤7 → t′=7/3 ∉ Z` — answer stays a verdict but
≤15% weight.)

### 16.6 gcd normalization

Q: `Normalize the integer equation $12x+18y=30$, or show no solution exists.`

```text
<|0|> given: 12x+18y = 30, integers
<|1|> goal: normalize ∨ reject
<|2|> eval: gcd(12,18) = 6
<|3|> gate: 6 ∣ 30: 30 = 6·5 ✓
<|4|> rw: ÷6 → 2x+3y = 5
<|5|> check: gcd(2,3)=1 ✓; wit: (1,1): 2+3 = 5 ✓
<|6|> answer: 2x+3y=5
```

Obstruction sample: `12x+18y=32` → `gate: 6 ∣ 32? 32 = 6·5+2 ✗` → `qed: 6 ∣ lhs, 6∤32` →
`answer: no solution`. (The witness line is new — Bezout solvability CLAIMED is now
solvability EXHIBITED.)

### 16.7 CRT — inverse derivation visible

Q: `Find the CRT solution to $x \equiv 2 \pmod 5$ and $x \equiv 3 \pmod 7$.`

```text
<|0|> given: x≡2 (mod 5), x≡3 (mod 7)
<|1|> goal: x mod 5·7
<|2|> rw: x = 2+5t → 2+5t ≡ 3 (mod 7) → 5t ≡ 1 (mod 7)
<|3|> eval: 5·3 = 15 = 2·7+1 → 5⁻¹ ≡ 3 (mod 7)
<|4|> rw: t ≡ 3 (mod 7) → x = 2+5·3 = 17
<|5|> eval: modulus = 5·7 = 35
<|6|> check: 17 = 3·5+2 ✓; 17 = 2·7+3 ✓
<|7|> answer: 17 mod 35
```

(Non-coprime compatible/incompatible lanes keep the residue-gap gate with numbers; the
inverse-existence lanes MOVE to 16.10 (see the 16.9–18 doc) — they are duplicated verbatim
today.)

### 16.8 bounding

Q: `List all positive integer pairs $(x,y)$ with $x \le y$ and $xy=36$.` (products ≤ 100)

```text
<|0|> given: x≤y positive, xy = 36
<|1|> goal: all pairs
<|2|> rw: x ≤ √36 = 6
<|3|> eval: x ∈ {1,2,3,4,6}; 5∤36: 36 = 5·7+1
<|4|> eval: pairs = (1,36),(2,18),(3,12),(4,9),(6,6)
<|5|> check: 4·9 = 36 ✓; count = 5 ✓
<|6|> answer: (1,36),(2,18),(3,12),(4,9),(6,6)
```

(Pell/two-squares/exponential lanes MOVE to their dedicated stages 16.14/16.15/16.16 — they
are duplicated there today; 16.8 keeps factor-pair bounding + one divisor-bound lane.)

## Lane redesign

- 16.1 solvable/unsolvable mix (the family-defining fix); all other reject lanes ≤15% strata
  with data-carrying gates.
- 16.4's fabricated `measure_before=prime+1` prove_leaf DIES (no-theater violation).
- Duplicated lanes EXIT this file: 16.7's `modular_inverse_*` → 16.10; 16.8's
  `pell_first_solution`/`sum_two_squares_representation`/`exponential_diophantine_bound` →
  16.14/16.15/16.16 (see next doc). 16.3's `euler_phi_reduction`/`fermat_little_theorem`/
  `wilson_factorial` vs 16.11 duplication is resolved the other way: 16.3 KEEPS them (order
  is its topic), 16.11 becomes the reject-audit stage (see next doc).
- Magnitudes: products ≤ 100 (16.8), reduced exponents ≤ 8 (16.3), baseᵉ ≤ 10⁴ for the
  direct-check stratum (16.2).

## Coverage report

- The 16.1–16.8 / 16.9–16.18 split currently duplicates FIVE topics (CRT, inverse, LTE,
  Euler-Fermat-Wilson, Pell/two-squares/exp-Diophantine). See the 16.9–18 doc for the
  consolidation table. After consolidation, freed slots could take genuinely missing NT
  skills: divisor-sum/count reasoning beyond formula recall, primitive roots (nothing in the
  band), and mod-p polynomial factor counting.
- 16.5 Vieta jumping never reaches the actual olympiad shape ((a²+b²)/(ab+1) descent) —
  23.8 (`vieta_jumping_ii`) is presumably the follow-up; fine for a teens-band seed.

## Cert-oracle notes

Oracle: `oracles/number_theory.py` (2,764 lines) — the most complete oracle family in band A;
problem_type-keyed with genuine recomputation (orders, LTE, CRT, Pell, factor pairs).

- 16.1's mixed solvable/unsolvable redesign changes expected from constant verdicts to
  witness-or-verdict → **ORACLE-UPDATE** (recompute the residue table; verify the ± witness
  or confirm absence; refute a claimed witness that doesn't square to the target).
- 16.2/16.3: given-line format changes only (`v₃(4⁶−1)` vs `prime=3, base=4, exponent=6`)
  → **ORACLE-UPDATE** (regex); keep recomputation logic as-is.
- 16.4: the oracle branches keyed to `square_multiplier_reject`/`zero_measure_reject`
  (:1330, :1352) survive; the descent-lane checker must drop any dependence on the fake
  measure prove_leaf → **ORACLE-UPDATE**.
- 16.6/16.7/16.8: normalized-equation and pair-list answers keep their formats →
  **KEEP-PARSEABLE** (minus the lanes that move files).
- `register_op("descent_step")`/`register_op("normalize")` may be wanted for 16.4/16.6 if
  the proof-band (TRACES.md) surface is unified here — NEW-OP registrations, validators
  `_needs_relation`.
