# Family 35 — discrete_structures.py (stages 35.1–35.13)

## 1. Family map

One builder `_build` (discrete_structures.py:186-453), shared skeleton
(126-183), b64 payload (46-48). Backed by `core/exact_finite` predicates.
- 35.1 set ops, 35.2 Cartesian/relations, 35.3 total map, 35.4 inj/surj/bij,
  35.5 composition+inverse, 35.6 equivalence relation, 35.7 partition,
  35.8 partial order, 35.9 Hasse covers, 35.10 closures, 35.11 graph basics,
  35.12 DFA, 35.13 assembly.
- Oracle: `certification/oracles/discrete_structures.py` — b64 extraction,
  real recomputation via `core/exact_finite`.

## 2. Diagnosis

Identical template to families 31/34: hardcoded data per case branch (≤6
fixed instances/substage), 7-line liturgy, b64-with-answer in target,
zero enumeration shown despite every question saying "by direct enumeration".
Triage: 35.3/35.6/35.7/35.8/35.12 = 2 distinct answers, 35.13 = 1
(`discrete_structures assembled`), rest 3-4.

Verdict lanes are near-constant because the hardcoded instances are almost
all positive: 35.6's standard/full/edge branches are all genuine equivalence
relations; only `boundary` ({9,10} missing (10,9)... actually missing
symmetry) is negative. The verdict is f(branch), not f(data).

Structural bug class (same as band-wide): `check: oracle=discrete_structures
data=b64:...` — the "enumeration" is a base64 blob.

## 3. Exemplar traces (new grammar)

### 35.1 set operations

Q: `L=[a,b,d], R=[b,c]. Compute L∪R, L∩R, L∖R.`
```text
<|0|> given: L=[a,b,d], R=[b,c]
<|1|> goal: L∪R, L∩R, L∖R
<|2|> eval: L∪R=[a,b,c,d]
<|3|> eval: L∩R=[b]
<|4|> eval: L∖R=[a,d]
<|5|> check: |L∪R|=4=3+2−1 ✓
<|6|> answer: union=[a,b,c,d];inter=[b];diff=[a,d]
```
The inclusion-exclusion check line is the anti-fabrication anchor.

### 35.4 injective/surjective/bijective (witness-driven verdicts)

Q: `f: {a,b,c}→{0,1,2}, f=(a:0, b:1, c:1). Classify f.`
```text
<|0|> given: f=(a↦0, b↦1, c↦1), codomain=[0,1,2]
<|1|> goal: inj? surj? bij?
<|2|> wit: f(b)=1=f(c), b≠c → ¬inj
<|3|> eval: ran(f)=[0,1]
<|4|> wit: 2∉[0,1] → ¬surj
<|5|> check: |ran|=2<3 ✓
<|6|> answer: injective=false;surjective=false;bijective=false
```
Bijective draw: `eval: ran(f)=[0,1,2]` + `eval: |ran|=3=|dom|` +
`eq_iff: bij ← inj ∧ surj ✓` → all-true answer. Sampled maps make all 8
verdict combinations (minus impossible ones) reachable.

### 35.5 composition and inverse

Q: `f=(a↦0, b↦1), g=(0↦x, 1↦y). Compute g∘f and f⁻¹.`
```text
<|0|> given: f=(a↦0, b↦1), g=(0↦x, 1↦y)
<|1|> goal: g∘f, f⁻¹
<|2|> eval: g(f(a))=g(0)=x
<|3|> eval: g(f(b))=g(1)=y
<|4|> gate: f injective ✓ → f⁻¹ exists
<|5|> eval: f⁻¹=(0↦a, 1↦b)
<|6|> check: f⁻¹(f(a))=a ✓
<|7|> answer: comp=(a:x,b:y);inverse=(0:a,1:b)
```
Non-invertible draw: `wit: f(a)=0=f(c) → f⁻¹ undefined` →
`answer: comp=...;inverse=undefined`.

### 35.6 equivalence relation (failing predicate exhibits its witness)

Q: `D=[a,b,c]; R=[(a,a),(b,b),(c,c),(a,b),(b,a),(b,c)]. Equivalence relation?`
```text
<|0|> given: D=[a,b,c], R=[(a,a),(b,b),(c,c),(a,b),(b,a),(b,c)]
<|1|> goal: refl ∧ sym ∧ trans?
<|2|> eval: (a,a),(b,b),(c,c)∈R → refl ✓
<|3|> wit: (b,c)∈R, (c,b)∉R → ¬sym
<|4|> check: sym fails at (b,c) ✓
<|5|> answer: not_equivalence_relation
```
Positive draw enumerates each predicate on one line
(`eval: sym: (a,b)↔(b,a) ✓ ... `) and ends `qed: refl,sym,trans hold`.
Same witness pattern serves 35.8 partial order (antisymmetry witness
`wit: (a,b),(b,a)∈R, a≠b → ¬antisym`) and 35.7 partition
(`wit: a∈B1∩B2 → overlap` / `wit: c∉∪blocks → not cover`).

### 35.11 graph basics

Q: `V=[a,b,c,d]; E=[(a,b),(b,c)]. Degrees and connectivity?`
```text
<|0|> given: V=[a,b,c,d], E=[(a,b),(b,c)]
<|1|> goal: deg, connected?
<|2|> eval: deg=(a:1,b:2,c:1,d:0)
<|3|> check: Σdeg=4=2·|E| ✓
<|4|> eval: reach(a)=[a,b,c]
<|5|> wit: d∉reach(a) → ¬connected
<|6|> answer: degrees=(a:1,b:2,c:1,d:0);connected=false
```
Handshake check + explicit reachable set replace the verdict jump.

### 35.12 DFA run (one transition per step — the whole point of the lane)

Q: `DFA: start S, accept [A], δ(S,0)=S, δ(S,1)=A, δ(A,0)=A, δ(A,1)=S. Run word 101.`
```text
<|0|> given: δ(S,0)=S, δ(S,1)=A, δ(A,0)=A, δ(A,1)=S; start=S, accept={A}, w=101
<|1|> goal: final state, accepted?
<|2|> eval: S −1→ A
<|3|> eval: A −0→ A
<|4|> eval: A −1→ S
<|5|> gate: S∈accept? {A}∌S ✗
<|6|> check: steps=3=|w| ✓
<|7|> answer: state=S;accepted=false
```
Sampled words/transition tables give varied final states and verdicts.

### 35.10 closures

Q: `D=[a,b,c]; R=[(a,b),(b,c)]. Reflexive and transitive closures?`
```text
<|0|> given: D=[a,b,c], R=[(a,b),(b,c)]
<|1|> goal: refl(R), trans(R)
<|2|> eval: refl(R)=R+[(a,a),(b,b),(c,c)]
<|3|> eval: (a,b)+(b,c) → (a,c)
<|4|> eval: trans(R)=[(a,b),(a,c),(b,c)]
<|5|> check: (a,c)∈trans ✓
<|6|> answer: reflexive=+3 pairs;transitive=[(a,b),(a,c),(b,c)]
```

## 4. Lane redesign

- **Sample carriers and relations.** |D|∈[2,5], relations/maps drawn with
  controlled properties: for verdict lanes, construct positive instances by
  closure and negative ones by deleting/adding one pair — the deleted pair
  IS the witness the trace exhibits. Verdict distribution ~50/50.
- **35.2 (Cartesian) answer `product_size=N;relation_subset=bool`**: the
  subset check is trivially true in 5/6 branches. Redesign: ask for the
  size AND the first violating pair when not a subset (sampled), or fold
  into 35.3.
- **35.3 total-map check** folds into 35.4 (totality is one more predicate
  with the same witness form: `wit: b∈dom, f(b) undefined`).
- **35.9 Hasse covers**: keep, but the trace must show the reduction — for
  each non-cover pair name the intermediate (`wit: (a,c) via b → not cover`).
- **35.13 assembly**: constant answer dies. Replace with two-leaf citation:
  classify a sampled map (F1), then compose it with another and classify the
  composite using F1 (`use: comp_inj: inj(g∘f) ← inj(f)∧inj(g) [F1,F2]`).
  Answer = composite classification (varied).
- All b64 lines die.

## 5. Coverage report

- POOR: no counting layer at all — |P(S)|, number of functions/relations
  between finite sets, equivalence classes COUNT (35.7 never asks "how many
  classes"). These are the highest-yield discrete-math answers (numeric,
  varied) and are absent.
- No pigeonhole here (it lives in 42.3) — fine, but cross-reference.
- 35.12 DFA is the only sequential-execution lane in bands 31–40 and its
  current form wastes it (no steps shown). After redesign it is one of the
  best lanes in the band — consider a second DFA substage with word
  acceptance over a sampled 3-state machine (product construction is out of
  budget, plain runs are not).
- Equivalence classes (via `equivalence_classes` import — imported but
  UNUSED in the generator!) — the module imports it at line 18 yet no stage
  computes classes. Free coverage sitting unused.

## 6. Cert-oracle notes

- `oracles/discrete_structures.py`: b64 extraction + genuine recomputation
  (`is_reflexive`, `dfa_run`, ...). ORACLE-UPDATE same as 31/34: move data
  to question surface/metadata; the `_fmt_val` brace-free rendering is
  already round-trippable for the parser.
- The new witness lines are checkable claims — recommend the oracle verify
  the named witness (e.g. `(b,c)∈R ∧ (c,b)∉R`) in addition to recomputing
  the verdict, so a right-verdict/wrong-witness trace refutes.
- DFA trace rows (`S −1→ A`) map 1:1 to `dfa_run` steps — cheap per-line
  verification available.
