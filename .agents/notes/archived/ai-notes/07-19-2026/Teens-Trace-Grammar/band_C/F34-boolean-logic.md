# Family 34 — boolean_logic.py (stages 34.1–34.12)

## 1. Family map

One builder `_build` (boolean_logic.py:162-383), shared skeleton
`_Stage34Base.generate` (102-159), b64 payload helper (25-27).
- 34.1 truth eval, 34.2 De Morgan, 34.3 implication variants, 34.4 CNF,
  34.5 DNF, 34.6 classify, 34.7 simplification, 34.8 finite ∀, 34.9
  quantifier negation, 34.10 XOR equivalence, 34.11 SAT, 34.12 assembly.
- Oracle: `certification/oracles/boolean_logic.py` — b64 blob from a
  `check: oracle=boolean_logic data=` line; recomputes with
  `core/boolean_expr` (eval_expr/equivalent/classify/complexity).

## 2. Diagnosis

Same disease as family 31 (identical template): hardcoded exprs per case
branch, 7-line liturgy, b64-with-embedded-answer in the target channel, zero
computation shown.

**Answer collapse is the worst in band 31–37**: triage 34.2=1, 34.4=1,
34.5=1, 34.9=1, 34.10=1, 34.12=1 distinct answers; 34.1/34.3/34.7/34.8/34.11
have 2. Cause: the equivalence stages compare pairs that are *known
equivalent by construction* — 34.2's five branches are all true De Morgan
identities, so `answer: equivalent` always. Only 34.3 has a false pair
(`Q->P` converse) and only in its standard branch.

Sample (34.4, every sample answers `equivalent`):
```text
<|0|> given: expr=P->(Q&R); target=!P|(Q&R); normal_form=cnf
<|5|> legal_transform: boolean_logic_exact finite_table declared
<|6|> check: oracle=boolean_logic data=b64:...
<|7|> answer: equivalent
```
A truth-table claim with no truth table. The model learns "the word
`equivalent` follows this shape" — anti-transfer for actual logic.

34.12: constant `boolean_logic assembled`, 13 lines, step-token wraparound.

## 3. Exemplar traces (new grammar)

Convention: assignments as bit-rows `PQ=10`; formula values 0/1. Two
variables → 4 eval rows fits the 10-line budget; three variables → use the
mismatch-witness form (below) or restrict to rows that matter.

### 34.2 De Morgan / equivalence — full-table form (2 vars)

Q: `φ=¬(P∧Q), ψ=¬P∨¬Q. Are φ and ψ equivalent?`
```text
<|0|> given: φ=¬(P∧Q), ψ=¬P∨¬Q
<|1|> goal: φ≡ψ?
<|2|> eval: PQ=00 → φ=1, ψ=1
<|3|> eval: PQ=01 → φ=1, ψ=1
<|4|> eval: PQ=10 → φ=1, ψ=1
<|5|> eval: PQ=11 → φ=0, ψ=0
<|6|> qed: agree=4/4 rows
<|7|> answer: equivalent
```

Non-equivalent draw (sampled mutation of the target — witness form):

Q: `φ=P→Q, ψ=Q→P. Are φ and ψ equivalent?`
```text
<|0|> given: φ=P→Q, ψ=Q→P
<|1|> goal: φ≡ψ?
<|2|> eval: PQ=10 → φ=0, ψ=1
<|3|> wit: PQ=10, φ≠ψ
<|4|> check: 0≠1 ✓
<|5|> answer: not_equivalent
```
(Model must *find* the witness row — that is the skill. For 3-var
non-equivalence the witness form is mandatory; for 3-var equivalence, allow
8 rows only if ≤10 lines, else split the table across two eval lines per
payload: `eval: PQR=000,001 → φ=1,1 ψ=1,1`.)

### 34.1 truth evaluation (subexpression state exposed)

Q: `φ=(P∧¬Q)∨R at P=1, Q=0, R=0. Evaluate φ.`
```text
<|0|> given: φ=(P∧¬Q)∨R, P=1, Q=0, R=0
<|1|> goal: φ value
<|2|> eval: ¬Q=¬0=1
<|3|> eval: P∧¬Q=1∧1=1
<|4|> eval: φ=1∨0=1
<|5|> check: 1∨R=1 ✓
<|6|> answer: true
```

### 34.6 classification (all three verdicts reachable via sampling)

Q: `φ=(P→Q)∧P∧¬Q. Classify φ.`
```text
<|0|> given: φ=(P→Q)∧P∧¬Q
<|1|> goal: taut/contra/sat?
<|2|> eval: PQ=00 → φ=0
<|3|> eval: PQ=01 → φ=0
<|4|> eval: PQ=10 → φ=0
<|5|> eval: PQ=11 → φ=0
<|6|> qed: true_rows=0/4
<|7|> answer: contradiction
```
Satisfiable draw ends `wit: PQ=10 → φ=1` + `eval: PQ=00 → φ=0` →
`answer: satisfiable` (one true row + one false row is a complete
certificate; no full table needed).

### 34.7 simplification (equivalence + size gate)

Q: `φ=(P∧Q)∨(P∧R), ψ=P∧(Q∨R). Valid simplification?`
```text
<|0|> given: φ=(P∧Q)∨(P∧R), ψ=P∧(Q∨R)
<|1|> goal: φ≡ψ ∧ |ψ|≤|φ|?
<|2|> eval: P=0 → φ=0, ψ=0
<|3|> eval: P=1 → φ=Q∨R, ψ=Q∨R
<|4|> eval: |φ|=7 ops, |ψ|=5 ops
<|5|> gate: 5≤7 ✓
<|6|> qed: cases P=0,P=1 exhaust
<|7|> answer: valid_simplification
```
Invalid draws: either non-equivalent target (witness row) or equivalent but
larger (`gate: 9≤7 ✗`) → answer varies with cause: `invalid:not_equivalent`
/ `invalid:not_smaller` (richer than the current binary).

### 34.8 finite ∀ (with the vacuous case as a sampled draw)

Q: `Domain=[1,3,6]; claim ∀x P(x) with P values [1,1,0]. Decide.`
```text
<|0|> given: D=[1,3,6], P=[1,1,0]
<|1|> goal: ∀x∈D P(x)?
<|2|> wit: P(6)=0
<|3|> check: 0≠1 ✓
<|4|> answer: false
```
Vacuous draw: `D=[]` → `qed: D=∅ → ∀ vacuously true` → `answer: true`.

### 34.9 quantifier negation

Q: `D=[2,5,9], P=[1,0,1]. Check ¬∀xP(x) = ∃x¬P(x).`
```text
<|0|> given: D=[2,5,9], P=[1,0,1]
<|1|> goal: ¬∀xP ≡ ∃x¬P?
<|2|> eval: ∀xP=1∧0∧1=0 → ¬∀=1
<|3|> wit: ¬P(5)=1 → ∃x¬P=1
<|4|> eq_iff: 1=1 ✓
<|5|> check: ¬∀xP=∃x¬P ✓
<|6|> answer: equivalent
```
NOTE: this lane is a theorem — it can never be `not_equivalent`. See §4.

### 34.11 SAT (witness or exhaustion)

Sat draw: `wit: PQR=101 → φ=1` → `answer: sat`.
Unsat draw: full-row enumeration + `qed: 0/4 rows true` → `answer: unsat`.

## 4. Lane redesign

- **Sample formulas from a small grammar** (depth ≤3, vars ≤3, ops
  ¬∧∨→⊕) instead of the fixed identity bank. For equivalence lanes: with
  p≈0.5 the target is a *mutated* transform (swap a literal, drop a negation)
  — this is what makes `equivalent`/`not_equivalent` informative.
- **34.2/34.4/34.5/34.10 merge.** They are one skill (truth-table
  equivalence) keyed by which named identity generated the pair. Keep one
  equivalence lane whose question names the claimed transform (De Morgan /
  CNF / DNF / XOR expansion) with sampled true/mutated pairs; the four
  substage slots then differ by transform family, not by trace shape.
- **34.9 is a theorem, not a decision** — always `equivalent`. Either make
  the answer the computed value pair (`answer: ¬∀=1,∃¬=1`) or ask *which*
  witness makes ∃x¬P true (`answer: x=5`, varied). Recommend the witness
  question.
- **34.3**: sample from {converse, contrapositive, inverse, material} with
  the transform NAMED in the question and verdict computed — currently
  converse only appears in one branch.
- **34.12 assembly**: fold to a two-leaf citation trace: prove one
  equivalence (fact F1) then use it inside a classification
  (`fact F1: φ≡ψ [table]`, `use: replace(φ→ψ): classify ψ`), answer = the
  classification verdict. Constant string dies.
- b64 line dies; oracle input moves to metadata/question surface (§6).

## 5. Coverage report

- POOR: no implication-chain lane (modus ponens/tollens as *inference*, not
  table); no substitution-instance lane (φ[P:=ψ]); nothing touches proof
  rules — this family is 100% semantic (tables), 0% syntactic (derivation).
  A resolution or natural-deduction micro-lane would be the natural bridge
  to the proof-machinery stages.
- 34.8's `truth_values` list divorces P from any actual predicate — fine as
  an abstraction, but a draw where P is a checkable predicate over D (e.g.
  `P(x)=2∣x`) would connect ∀ to arithmetic already learned.
- Redundant substage slots after the 34.2/4/5/10 merge free 3 slots for the
  missing syntactic skills above.

## 6. Cert-oracle notes

- `oracles/boolean_logic.py` — same b64 extraction pattern as family 31
  (`"boolean_logic" in line` + `data=`), recomputes with
  `equivalent()/classify()/eval_expr()` and compares to payload + problem
  answer. Real recomputation.
- **ORACLE-UPDATE**: b64 dies → parse expr/target/assignment from the
  question surface (they are short ASCII strings `!(P&Q)`) or Problem
  metadata. The oracle's expression syntax (`!`, `&`, `|`, `->`, `^`) differs
  from the trace's display syntax (¬∧∨→⊕) — pick ONE for both question and
  trace (recommend the ASCII form everywhere; UTF-8 is fine per
  generators/CLAUDE.md but two syntaxes for one object is noise).
- New witness/row lines (`eval: PQ=10 → φ=0, ψ=1`) are independently
  checkable — a cheap oracle extension can verify each row claim, catching
  fabricated tables (currently impossible since no rows exist).
