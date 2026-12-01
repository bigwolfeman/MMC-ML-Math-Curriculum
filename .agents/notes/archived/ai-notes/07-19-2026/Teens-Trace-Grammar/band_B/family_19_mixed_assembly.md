# Family 19 — Mixed / AIME Assembly (19.1–19.18)

## 1. Family map

| Stages | Builder |
|---|---|
| 19.1–19.9 | `src/olympiad_data/generators/mixed_assembly.py` (per-substage classes :220–774; production validator `validate_proof_assembly_steps` :75–140) |
| 19.10–19.18 | `src/olympiad_data/generators/olympiad_capstone.py` (branches: 19.10 :663, 19.11 :696, 19.12 :729, 19.13 :764, 19.14 :801, 19.15 :830, 19.16 :859, 19.17 :279/:575, 19.18 :623) |

Answer entropy (triage): varied — 19.2 (20), 19.3 (15), 19.4 (7), 19.5 (10);
collapsed — 19.1, 19.6–19.18 all emit ONE answer.

## 2. Diagnosis

**The parity-liturgy lemma.** Nearly every assembly glues on a fake case-split
leaf to satisfy the validator/oracle:
`lemma: L_cases parity branches cover integer targets` +
`branch_exhaustive: modulus=2 residues={0,1}` appears in the AFFINE VALUE
assembly (mixed_assembly.py:264–271), the CRT assembly (:332–339), the distance
assembly (:396–402), the square-gap proof (:569–576), the FE assembly (19.12
sample: "L_cases no undeclared substitution branch is used" verified by...
a parity branch certificate). Parity has nothing to do with any of these
targets. This is oracle-gaming shipped as curriculum: it teaches that
`branch_exhaustive: modulus=2` is a magic incantation to append everywhere.

**Computed values discarded (again).** 19.1 computes `value = slope*target +
intercept` (:240), prints it inside `prove_leaf:` (:265), answers
`"proof leaf assembled"` (:276). 19.6 computes the gap (:561) → `"proof
assembled"`. 19.18 states `f(x)=8,459x+523; target=213` and never computes
anything.

**Hardcoded "sampled" data.** 19.5's CRT half is constant (`m1,m2=6,9; a,b=2,8;
x=8`, :495–498) — only the distance half varies. 19.12's FE candidate is
constant (`f(x)=2x+1`, `witness_set={0,1}`). 19.14's congruences are constant
(`x≡2 mod 6, x≡8 mod 9` in every sample → 1 distinct answer despite a
"computed" CRT answer).

**"AIME" in name only.** 19.1 "aime_algebra" is *evaluate an affine function*;
19.4 is *count subsets containing one marked element* (2^(n−1)). These are
stage-5-level computations wearing an 18-line proof costume. The proof costume
is the only content — and it is constant.

**Step-token overflow.** Mean steps 12–18 across the band (INDEX); every trace
wraps `<|0|>` mid-proof. 19.6 sample shows `<|9|> verified_by:` followed by
`<|0|> lemma:`.

Current sample (19.6):
```text
Q: Assemble a proof that $a^2+b^2 \ge 2ab$ for a=102, b=1.
<|5|> branch_exhaustive: modulus=2; residues={0,1}
<|6|> prove_leaf: L_gap inequality_gap value=(a-b)^2=10,201 equality=a!=b
...
<|0|> lemma: L_cases parity branches cover integer witnesses   ← wrapped token + fake lemma
...
A: proof assembled
```

## 3. Redesign

Three moves, applied bandwide:

1. **Case-split leaves only where a real case split exists.** Delete every
   `L_cases`/`branch_exhaustive` line whose branch does not partition anything
   the proof uses. Assemblies with one lemma are one-lemma assemblies.
2. **Answers = the certified numeric content.** The leaf value already computed
   by the generator becomes `answer:`.
3. **Compressed leaf-citation form** to fit the 10-line budget: the triple
   `lemma: Lk …` + `depends_on: Lk <- {P0}` + `verified_by: Lk <- <oracle>` becomes
   one line — `fact Lk: <computed statement>  [<oracle>; ←P0]`. This needs a
   proof_graph parser extension (ORACLE-UPDATE, see §6); stage 28 keeps the long
   form verbatim (TRACES.md-aligned), so both surfaces stay in curriculum.

### 19.1 algebra value assembly (answers un-collapsed)

Q: *"Assemble the certified value of $f(x)=7x+13$ at $x=24$."*

```text
<|0|> given: f(x)=7x+13; x=24
<|1|> goal: certified f(24)
<|2|> claim: P0 = f affine; x=24∈ℤ
<|3|> fact L_aff: f(24)=7·24+13=168+13=181  [algebra_affine_value; ←P0]
<|4|> gate: 181−13=168=7·24  [L_aff]
<|5|> check: deps={L_aff} ✓
<|6|> answer: 181
```

(Verified: 7·24=168, +13=181.) Second sample: f(x)=39x+56 at x=1 → 95
(existing sample data; 39+56=95 ✓) — answer now varies with (slope, intercept, x).

### 19.2 CRT assembly (keep computed answer, execute the merge, drop parity leaf)

Q: *"Solve the pair $x\equiv 7 \pmod 9$, $x\equiv 1 \pmod{11}$; give $x \bmod 99$."*

```text
<|0|> given: x≡7 (mod 9), x≡1 (mod 11)
<|1|> goal: x mod 99
<|2|> gate: \gcd(9,11)=1
<|3|> sub: x=7+9t → 7+9t≡1 (mod 11)
<|4|> rw: 9t≡−6≡5 (mod 11)
<|5|> inv: 9·5=45≡1 (mod 11) → t≡5·5=25≡3 (mod 11)
<|6|> eval: x=7+9·3=7+27=34
<|7|> check: 34=3·9+7 ✓; 34=3·11+1 ✓
<|8|> answer: 34 mod 99
```

(Verified: 45=44+1; 25−22=3; 34 mod 9=7, 34 mod 11=1.) Today the generator
computes `x` off-trace (pow/inverse, :305–307) and the trace shows only
`construct: x==34 mod 99` — a magic jump. The executed merge above is the same
skill 18.14 teaches, at two-step depth.

### 19.3/19.4/19.5 — keep numeric answers, fix structure

- 19.3 (distance): drop `L_cases`; both endpoints sampled (see family 18 §18.5).
- 19.4 (subsets): drop `L_cases`; add the actual halving argument:
  `rw: #subsets∋1 = 2^(10−1)`, `eval: 2^9=512`, answer 512 (verified) for n=10.
- 19.5 (two-domain): SAMPLE the CRT pair (currently hardcoded), and make the
  answer consume both leaves — e.g. answer = `AB^2 mod m` so neither leaf is
  decorative: A=(0,0), B=(3,4) → AB²=25; x≡2 (mod 6), x≡8 (mod 9) → x≡8
  (mod 18); answer = 25+8=33 (any fixed combiner stated in the question).
  Verified: 8 mod 6=2 ✓, 8 mod 9=8 ✓, 25=9+16 ✓.

### 19.6 square-gap proof → gap answer

Q: *"Prove $a^2+b^2\ge 2ab$ for $a=102$, $b=1$, and report the certified gap."*

```text
<|0|> given: a=102, b=1
<|1|> goal: a^2+b^2≥2ab; gap
<|2|> rw: a^2+b^2−2ab=(a−b)^2
<|3|> eval: (102−1)^2=101^2=10,201
<|4|> gate: 10,201≥0
<|5|> eq_iff: a=b ← 102≠1 ✗ strict
<|6|> check: 10,404+1−204=10,201 ✓
<|7|> answer: 10,201
```

(Verified: 102²=10,404; 2·102·1=204; 10,404+1−204=10,201=101².)

### 19.7 residue contradiction — FOLD into 25.8

19.7 is byte-for-byte the 25.8 REFUTE flagship (same `nt_quadratic_residue_
contradiction` surface, same mod-4 table, constant answer). TRACES.md already
designs 25.8/25.9 with varied moduli {3,4,8,9} and executed tables. Keep 19.7
only as a *review pointer* to 25.8's family, or retire the ID. If kept, adopt
the 18.6 exemplar (family_18 doc) with answer = the residue table.

### 19.8 parity invariant → computed verdict pair

Q: *"Moves change the counter by even amounts. Start 100, target 103: decide reachability from the parity invariant."*

```text
<|0|> given: Δ∈2ℤ; start=100, target=103
<|1|> goal: reachable?
<|2|> fact F1: 100 mod 2 = 0  [eval]
<|3|> fact F2: 103 mod 2 = 1  [eval]
<|4|> gate: Δ≡0 (mod 2) → parity invariant
<|5|> check: 0≠1  [F1] [F2]
<|6|> answer: unreachable, 0≠1
```

Reachable samples (same parity) at ~50% weight make the verdict a genuine
function of the data; the answer carries both computed residues.

### 19.9 cyclic angle proof → angle answer

Q: *"$ABCD$ cyclic, $\angle A=60°$. Prove the opposite-angle relation and give $\angle C$."*
→ `use: cyclic_opposite(ABCD): ∠A+∠C=180°`, `eval: ∠C=180−60=120°`,
`check: 60+120=180 ✓`, `answer: 120`. Kill the `branch_exhaustive: modulus=1;
residues={0}` singleton-branch (mixed_assembly.py:750) — a validator-gaming
construct with zero semantic content.

### 19.10–19.16 capstone assemblies

Identical treatment; per-substage answers: 19.10 affine value; 19.11 gap value;
19.12 the FE table values at the stated witnesses (SAMPLE the candidate:
f(x)=ax+b with a∈{2,3}, domain {0,1,2} → answer `f={b,a+b,2a+b}` e.g. `{1,3,5}`);
19.13 the concluded angle; 19.14 `x mod lcm` with sampled congruences
(currently constant); 19.15 the count; 19.16 the residue table.

### 19.17 distractor repair → computed repair witness

Q: *"Theorem cyclic_opposite_angles requires {cyclic, nondegenerate}; known={cyclic}. $A=(0,0)$, $B=(4,0)$, $C=(0,6)$. Derive the repair leaf and report its witness value."*

```text
<|0|> given: required={cyclic,nondegenerate}; known={cyclic}; A=(0,0), B=(4,0), C=(0,6)
<|1|> goal: repair leaf + witness
<|2|> gate: nondegenerate ∉ known ✗ apply_theorem
<|3|> fact R_non: area2(A,B,C)=|4·6−0·0|=24  [eval]
<|4|> gate: 24≠0 → nondegenerate  [R_non]
<|5|> check: required∖(known∪{nondegenerate})=∅ ✓
<|6|> answer: 24
```

(Verified: 2·area of right triangle legs 4,6 = 24.) The repair *skill* (reject →
derive → reuse) is intact; the answer is the witness computation, which varies
with the sampled coordinates. Keep the `precondition_check: id=… required={…}
known={…}` line if theorem_preconditions certification is wanted (it certifies
today) — it fits in place of the final `check:`.

### 19.18 long numeric trace → actually long, actually numeric

Q: *"Certify f(x) = 8,459·x + 523 at x=213 with the multiplication decomposed."*

```text
<|0|> given: f(x)=8,459·x+523; x=213
<|1|> goal: f(213)
<|2|> rw: 8,459·213=8,459·200+8,459·13
<|3|> eval: 8,459·200=1,691,800
<|4|> eval: 8,459·13=8,459·10+8,459·3=84,590+25,377=109,967
<|5|> eval: 1,691,800+109,967=1,801,767
<|6|> eval: 1,801,767+523=1,802,290
<|7|> check: 1,802,290−523=1,801,767 ✓
<|8|> answer: 1,802,290
```

(Verified digit-by-digit: 84,590+25,377=109,967; 1,691,800+109,967=1,801,767;
+523=1,802,290.) This is what "long high-SNR numeric trace" should have meant;
today the stage never computes f at all.

## 4. Lane redesign

- **Die**: every decorative `L_cases` parity leaf; `signals:`/`legal_transform:`
  prose; singleton `branch_exhaustive: modulus=1`; constant status answers.
- **Merge/fold**: 19.7 → 25.8 (REFUTE flagship, TRACES.md); 19.3 ≈ 18.5/18.13
  (keep one, cross-reference); 19.14 ≈ 18.14/19.2 (keep 19.2 as the executed
  version, make 19.14 the two-lemma assembly variant with sampled data).
- **Difficulty honesty**: if 19 is to carry "AIME", 19.1/19.4 need two-step
  problems (e.g. f(g(2)) composition; subsets with two constraints
  2^(n−2)·3 shapes). Single-step lanes should keep ≤15% weight as warmup.
- The production validator `validate_proof_assembly_steps` KEEPS working for
  28.x-style long forms; for 19's compressed `fact Lk: … [oracle; ←P0]` form it
  needs the §6 update.

## 5. Coverage report

- 19.5 is the only two-domain handoff in the band and its handoff is fake
  (leaves never interact). A real handoff — NT result feeding a geometry bound,
  count feeding a residue — does not exist anywhere in 17–19. The 19.5 redesign
  (combined answer) is the minimum viable version; a true handoff family
  belongs in 30.7/30.8 (which already vary).
- Nothing in 19 exercises *choosing* which leaves an assembly needs (the lemma
  list is always given by the lane). A "select 2 of 3 offered leaves, one is
  irrelevant" lane would train dependency relevance — currently zero coverage.
- Redundancy to prune: affine-value assembly exists at 18.3, 19.1, 19.10, 28.1,
  30.1 — five copies of the same leaf at the same difficulty. Two survive
  (18.3 executed, 28.1 assembly-form per TRACES.md); the rest need distinct
  content or folding.

## 6. Cert-oracle notes

- `validate_proof_assembly_steps` (generator-side, mixed_assembly.py:75): KEEP
  for long-form assemblies; extend `_parse_dependency`/lemma detection to accept
  `fact Lk: payload [oracle; ←refs]` one-liners (ORACLE-UPDATE, small).
- `proof_graph` + `branch_exhaustive` (certifier): long forms KEEP-PARSEABLE.
  Compressed forms need the same extension. Decision for implementation wave:
  either extend both parsers once, or keep long form everywhere and raise the
  step-token budget for assembly stages — do NOT ship wrapped step tokens again.
- `nt_crt_pair`: the 19.2 executed merge keeps the `given:` congruence surface
  the oracle regexes; the `construct:` line it looks for is replaced by
  `eval: x=…` — **ORACLE-UPDATE or keep a `construct: x≡34 (mod 99)` line**
  (one extra line still fits: 10 lines total). Verify the parser regex at
  implementation.
- `algebra_inequality_gap` / `algebra_affine_value` / `geometry_coordinate_distance` /
  `geometry_cyclic_angle_relation` / `fe_semantics`: cited via `[oracle]` tags in
  the compressed form — each parser must be checked for whether it keys on the
  `verified_by:` prefix (if so, GATE-EXT to accept the bracket-tag form).
- Remember the brief's trap: none of these oracles recompute the `answer:` line;
  answer honesty comes from the generator, not the oracle.
