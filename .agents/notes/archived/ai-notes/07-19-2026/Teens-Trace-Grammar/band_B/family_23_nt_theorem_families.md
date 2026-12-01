# Family 23 — NT Theorem Families (23.1–23.12)

## 1. Family map

`src/olympiad_data/generators/number_theory/theorem_families.py` — one class per
substage (NonCoprimeCrt :184, ModularInverseGcd :300, EulerFermatWilson :379,
MultiplicativeFunctions :467, QuadraticResidues :571, Pell :688, SumTwoSquares
:811, ExponentialDiophantine :922, PadicEdge :1006, descent/vieta/multi-lemma
further down).

**Healthiest stage in band B**: real algorithms (pow-mod, CRT merge, LTE
valuation, Pell recurrence) with computed answers in most lanes. Collapse is
concentrated in the impossibility lanes: 23.5 (2 distinct), 23.7 (1),
23.10 (1); verdict strings ("no solution"/"no representation"/"…invalid")
appear at 20+ answer sites (grep `answer = "`).

## 2. Diagnosis

- **Verdict monoculture by sampling weight.** 23.10 HAS representation lanes
  (answers `(x, y)` at :834/:907) but 20/20 triage samples drew obstruction
  lanes — reject lanes dominate the mix, so the answer channel degenerates to
  `no representation`.
- **Named criterion, unexecuted.** 23.5 states the full residue table
  (`choose_modulus: 13 with square_residues={0,1,3,4,9,10,12}` — table verified
  correct) but the deciding line is `case: Legendre_symbol=-1` — Euler's
  criterion is named, never computed.
- **23.7 duplicates the DESCENT band.** Its even/coprime descent lanes are
  byte-level the same surface as TRACES.md 26.9/26.10 (`nt_symbolic_descent`,
  which REQUIRES answer exactly `no positive integer solutions` — the collapse
  is oracle-pinned).
- Question groundedness is mostly fine; borderline: 23.7's *"squarefree
  multiplier 7"* phrasing half-states the equation x²=7y².

## 3. Exemplar traces

### 23.5 quadratic residues — criterion executed, answer = solution count/set

Q: *"How many $x \pmod{13}$ satisfy $x^2\equiv 7 \pmod{13}$?"*

```text
<|0|> given: x²≡7 (mod 13)
<|1|> goal: #solutions
<|2|> use: euler_criterion: (7∣13) ≡ 7^((13−1)/2) (mod 13)
<|3|> eval: 7²=49≡10; 7³≡7·10=70≡5; 7⁶≡5²=25≡12≡−1
<|4|> gate: ≡−1 → nonresidue
<|5|> eval: squares mod 13 → {0,1,3,4,9,10,12}; 7∉
<|6|> check: table ∧ criterion agree ✓
<|7|> answer: 0
```

(Verified: 49−39=10; 70−65=5; 25−13=12; squares 1,4,9,16≡3,25≡12,36≡10.)

Q: *"...$x^2\equiv 3 \pmod{13}$?"* →
`eval: 4²=16≡3 ✓`, `rw: x=±4 → {4, 9}`, `check: 9²=81=78+3 ✓`,
`answer: 2: x∈{4,9}`. Answer = count + set, varies with (target, modulus).

### 23.10 sum of two squares — both polarities, exponent-parity rule executed

Q: *"Represent $n=45$ as $x^2+y^2$ or prove impossible."*

```text
<|0|> given: n=45
<|1|> goal: (x,y) with x²+y²=45 or ⊥
<|2|> rw: 45=3²·5
<|3|> gate: 3≡3 (mod 4), exponent 2 even → representable
<|4|> eval: 45−36=9=3² → (6,3)
<|5|> check: 36+9=45 ✓
<|6|> answer: (6, 3)
```

(Verified.) Q-B (obstructed): *"$n=21$"* → `rw: 21=3·7`,
`gate: 3≡3 (mod 4) exponent 1 odd ✗`,
`check: sums of two squares mod 4 ∈{0,1,2}; squares {0,1}`,
`answer: no representation, v₃(21)=1 odd`. The verdict carries the computed
obstruction datum; polarity ~50/50 so the answer is a function of n.

### 23.7 infinite descent II — FOLD into 26.9/26.10

Same `nt_symbolic_descent` surfaces TRACES.md designs at 26.9 (even descent)
and 26.10 (Fermat worked); the oracle pins the answer string, so within-stage
entropy is impossible. Recommend: retire 23.7, keep descent where the
resequenced band puts it. If the maintainer wants a stage-23 review echo, mix 26.9/26.10
problems into 23's review shard instead of duplicating the generator.

### Remaining substages — payload discipline + weight rebalance only

- 23.1/23.4/23.6/23.8/23.9/23.12: already varied and computed; strip
  `signals:`/`legal_transform:` prose atoms, keep the computation lines.
  23.6 LTE: make the valuation chain explicit
  (`eval: v₃(x−y)=…; v₃(n)=…; use: lte: v₃(xⁿ−yⁿ)=v₃(x−y)+v₃(n)`), which it
  computes off-trace today.
- 23.2/23.3: keep; ensure "no solution" lanes ≤40% and carry the computed
  incompatibility datum in the answer (`no solution: gcd(6,9)=3∤4`).
- 23.11: add solvable instances (e.g. $2^x+1=y^2$ → x=3, y=3 via
  (y−1)(y+1)=2^x factor split, verified: 8+1=9) so the answer set isn't
  verdict-dominated.

## 4. Lane redesign

- Rebalance every obstruct/reject lane to ≤40–50% weight with the witness lane
  sharing the SAME question surface (decide-then-do).
- Verdict answers always carry the computed obstruction (residue, valuation,
  gcd) — never a bare status string.
- Fold: 23.7 → 26.9/26.10.

## 5. Coverage report

- Order/primitive-root computation (ord_m(a)) is thin — 16.3 covers it at
  intro level; a 23-level lane (compute ord, then use it to reduce a power)
  would bridge to 23.1. Currently the band jumps from Euler's theorem straight
  to LTE.
- No Wilson-theorem *use* (23.1 answers p−1 as a fact); a lane computing
  (p−2)! mod p ≡ 1 via Wilson would execute it.
- Pell (23.9) never states what the fundamental solution is FOR — one lane
  connecting x²−Dy²=1 to a best rational approximation instance would tie the
  family to the descent/extremal machinery it neighbors.

## 6. Cert-oracle notes

- `nt_symbolic_descent` (number_theory.py): requires the exact answer string —
  the 23.7 fold keeps all certification in 26.x where TRACES.md verified it
  (executed C2 in §4.1).
- `nt_quadratic_residue_contradiction`: 23.5's reject lane can keep the
  `check: expected_refutation=quadratic_residue; …; residues={…}` line
  (recomputed table, any modulus) — KEEP-PARSEABLE; the count-answer does not
  break it (the oracle does not read `answer:`).
- CRT/inverse lanes: `nt_crt_pair` and inverse checks parse given/construct
  surfaces — keep a `construct:`-compatible line when redesigning (see
  family_19 §6 caveat).
- Sum-two-squares/Pell/LTE lanes: verify at implementation which
  `verified_by:` names exist (the stage-22 phantom-oracle lesson; grep before
  shipping).
