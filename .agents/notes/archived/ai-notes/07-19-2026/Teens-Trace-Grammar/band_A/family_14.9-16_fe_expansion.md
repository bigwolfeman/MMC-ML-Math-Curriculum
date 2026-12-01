# Family: `_fe_builder` — stages 14.9–14.16 (olympiad_expansion.py)

## Family map

- Builder: `src/olympiad_data/generators/algebra/olympiad_expansion.py:488` (`_fe_builder`);
  registered :1104 with 8 lanes (`core/edge/domain/degenerate/finite/surj/unique/reject` =
  `_STAGE14_FE_TYPES` :131).
- Working-tree baseline: the computed-value conversion (`_FE_COMPUTED_STAGES` :474 — answers
  are f(q)/preimage/triple-composition of the certified candidate f(x)=x+marker, query
  grounded in the question) and the 14.11 marker pin and 14.14 finite-witness reframe are in
  place. This design keeps those semantics and rebuilds the trace surface.

## Diagnosis

1. **Prose bulk dominates**: every trace = given/goal/signals/legal_transform/domain/codomain/
   claim/prove_leaf(fe_candidate)/substitute-witness lines/4 lane-specific `stage_extra` prose
   lines/check-tail. 12–16 lines of which 1–3 compute. The 8×7 `stage_extra` blocks
   (:516-618) are lane-constant English sentences — the model memorizes 56 liturgy blocks.
   Step tokens overflow the <|9|> budget on most samples (the proposal's wraparound defect).
2. **The mathematical content is one candidate** — f(x)=x+marker with f(x+1)=f(x)+1 —
   stretched across seven stages. Post-conversion the ANSWERS vary, but every stage's
   computation is the same +marker arithmetic; the stage names (domain legality, existence/
   uniqueness, branch coverage) are asserted in prose, never exercised.
3. **14.11 answer equals the query literal**: marker pinned to 0 → f(q)=q; the 10x-weighted
   answer token is a copy of a question token.
4. **14.9's answer is a schema string** `depends P(0,v)->P(v,0)` — varies only with marker;
   the dependency it names is never executed on an actual two-variable FE.

## Exemplar traces (new grammar; arithmetic machine-verified)

The redesign gives each stage its OWN executable content (this is the substantive change —
the shared-candidate liturgy dies):

### 14.9 substitution dependency — a real two-variable FE, two paths agree

Q: `$f(x+y)=f(x)+3y$ for all reals, and $f(0)=5$. Find $f(7)$.`

```text
<|0|> given: f(x+y)=f(x)+3y, f(0)=5
<|1|> goal: f(7)
<|2|> sub: x=0, y=7 → f(0+7) = f(0)+3·7
<|3|> rw: f(7) = 5+21 = 26
<|4|> check: x=3,y=4: f(3) = 5+9 = 14; f(7) = 14+3·4 = 14+12 = 26 ✓
<|5|> answer: 26
```

The dependency-graph lesson IS the check line: two different substitution paths through the
graph reach the same node value. Second exemplar: coefficient −2, f(0)=−1, query f(5):
f(5) = −1−10 = −11; check via x=2,y=3: f(2)=−5, −5−6=−11 ✓.

### 14.10 surjectivity-before-preimage — ADOPT proposal exemplar verbatim

Q: `$f:\{0,1,2\}\to\{0,1,2\}$ is given by $f(0)=2$, $f(1)=0$, $f(2)=1$. Find $t$ with $f(t)=1$.`

```text
<|0|> given: f:{0,1,2}→{0,1,2}, f={0↦2, 1↦0, 2↦1}
<|1|> goal: t with f(t)=1
<|2|> fact F1: ran(f)={2,0,1}={0,1,2}  [enum]
<|3|> gate: 1∈ran(f)  [F1] ✓
<|4|> inv: f(2)=1 → t=2
<|5|> check: f(2)=1 ✓
<|6|> answer: 2
```

Reject stratum (≤15%): `gate: 3∈ran(f)? {0,1,2}∌3 ✗ → no preimage`, answer `no preimage`.
Tables sampled over all bijections + non-surjective maps (the reject data is then honest).

### 14.11 degeneracy classification — candidates TESTED, survivor evaluated

Q: `Which of $f(x)=3x$, $f(x)=5$ satisfies $f(x+y)=f(x)+f(y)$? Evaluate the survivor at $8$.`

```text
<|0|> given: f(x+y)=f(x)+f(y); candidates f(x)=3x, f(x)=5
<|1|> goal: surviving candidate at 8
<|2|> case: f=5: f(x+y)=5; f(x)+f(y) = 5+5 = 10; 5≠10 ✗
<|3|> case: f=3x: 3(x+y) = 3x+3y ✓
<|4|> rw: survivor f(x)=3x → f(8) = 3·8 = 24
<|5|> check: f(3+5) = 24 = f(3)+f(5) = 9+15 ✓
<|6|> answer: 24
```

(Kills the f(q)=q literal-copy: slope sampled from ±{2..9}, constant candidate from ±{3..9}.
The degeneracy taxonomy — constant fails, zero passes, linear passes — is now computed per
sample, with the multiplicative variant `f(x+y)=f(x)f(y)` as a second surface.)

### 14.12 composition/iteration — iterates stepped, closed form checked

Q: `$f(x+1)=f(x)+1$ and $f(0)=4$. Evaluate $f(f(f(2)))$.`

```text
<|0|> given: f(x+1)=f(x)+1, f(0)=4
<|1|> goal: f(f(f(2)))
<|2|> rw: f(x) = x+4 (base 4, unit step)
<|3|> eval: f(2) = 2+4 = 6
<|4|> eval: f(6) = 6+4 = 10
<|5|> eval: f(10) = 10+4 = 14
<|6|> check: 2+3·4 = 2+12 = 14 ✓
<|7|> answer: 14
```

### 14.13 domain legality — a NEW surface (log-shaped FE) where gates carry weight

Q: `$f:(0,\infty)\to R$ satisfies $f(xy)=f(x)+f(y)$ and $f(2)=5$. Find $f(8)$.`

```text
<|0|> given: f:R⁺→R, f(xy)=f(x)+f(y), f(2)=5
<|1|> goal: f(8)
<|2|> gate: 2>0, 4>0, 8>0 → inputs legal
<|3|> rw: f(4) = f(2·2) = f(2)+f(2) = 5+5 = 10
<|4|> rw: f(8) = f(2·4) = f(2)+f(4) = 5+10 = 15
<|5|> check: f(8) = 3·f(2) = 3·5 = 15 ✓
<|6|> answer: 15
```

Reject stratum: query f(0) or f(−4) → `gate: 0>0 ✗` → `answer: undefined` (the domain gate
finally REJECTS something — today's `domain:` lines never do).

### 14.14 existence+uniqueness on a finite ledger — forcing shown step by step

Q: `$f(x+1)=f(x)+1$ and $f(0)=-3$. Show each value is forced and find $f(4)$.`

```text
<|0|> given: f(x+1)=f(x)+1, f(0)=−3
<|1|> goal: f(4)
<|2|> rw: f(1) = −3+1 = −2; f(2) = −2+1 = −1
<|3|> rw: f(3) = −1+1 = 0; f(4) = 0+1 = 1
<|4|> qed: each value forced ← base + recurrence
<|5|> check: f(4) = −3+4 = 1 ✓
<|6|> answer: 1
```

(This is the honest finite-witness uniqueness claim from the working-tree comment — the
false global claim stays dead. The forcing chain is now VISIBLE rather than asserted.)

### 14.15 branch coverage — ADOPT proposal exemplar; second sample

Q: `$f:Z\to Z$ has $f(n)=n/2$ for even $n$ and $f(n)=3n+1$ for odd $n$. Evaluate $f(f(10))$.`

```text
<|0|> given: f:Z→Z, f(n)=n/2 (2∣n), f(n)=3n+1 (2∤n)
<|1|> goal: f(f(10))
<|2|> case: 2∣10 → f(10) = 10/2 = 5
<|3|> case: 2∤5 → f(5) = 3·5+1 = 16
<|4|> check: 2∣10 ✓, 2∤5 ✓
<|5|> answer: 16
```

(First exemplar = proposal's f(f(7))=11 verbatim. `qed: 2∣n,2∤n exhaust Z` reserved for the
prove-shaped stratum per the proposal.)

### 14.16 recognition/distractors — route + executed value (mirrors 13.16)

Q: `$f(a+b)=f(a)+f(b)$ on $Z$ with $f(1)=4$. Pick the first legal move in {sub_zero, iterate_base, inverse} and find $f(3)$.`

```text
<|0|> given: f(a+b)=f(a)+f(b), f(1)=4
<|1|> goal: first move ∈ {sub_zero, iterate_base, inverse} + f(3)
<|2|> route: iterate_base
<|3|> rw: f(3) = 3·f(1) = 3·4 = 12
<|4|> check: f(2) = 4+4 = 8; f(3) = f(2)+f(1) = 8+4 = 12 ✓
<|5|> answer: iterate_base: 12
```

Route forced by problem shape: finite table given → `table_lookup`; `f(t)=c` query →
`inverse` (with the 14.10 gate); identity-revealing FE → `sub_zero`. 3-4 routes × varied
values; the distractor lesson (named theorem without preconditions) becomes a reject
stratum where the gate fails with data.

## Lane redesign

- **The 8-lane axis (`core/edge/domain/degenerate/finite/surj/unique/reject`) dies as trace
  content.** Each stage above has ONE trace shape + sampling strata (reject ≤15% where
  defined). The 56 `stage_extra` prose blocks are deleted, nothing replaces them — the
  stage's discipline lives in its executed structure (gate/fact/case/inv), per the proposal's
  tactic-selection argument.
- 14.11's marker pin becomes candidate-slope sampling (answer decouples from the query
  literal).
- 14.9's schema-string answer becomes a computed value; the dependency discipline is the
  two-path check.
- All stages fit ≤8 lines — the step-token wraparound self-resolves.
- Magnitudes: coefficients/markers |≤9|, queries |≤12|, answers ≤3 digits.

## Coverage report

- The seven computed stages were one +marker skill in seven costumes; after redesign each
  slot is distinct (two-var substitution / preimage legality / degeneracy testing /
  iteration / multiplicative-domain gates / forcing chains / routing). This is the largest
  single SNR gain in band A.
- 14.13's new log-shaped FE (f(xy)=f(x)+f(y)) is the only multiplicative-argument FE in the
  curriculum — worth a full lane also in 14.5's family if slots allow (f(2)=a, find f(2^k)).
- GAP: no stage anywhere in 14.x does the classic "swap x↔y and subtract" elimination —
  flagged in the 14.1–8 doc as a 14.2 lane candidate; 14.9's two-path check is the closest
  relative.
- 14.14 vs 14.12 share the f(x)=x+c substrate; distinct disciplines (forcing chain vs
  iteration) justify both, but implementation should share the builder.

## Cert-oracle notes

**This family's certification is the biggest oracle liability in band A.**

- `oracles/functional_equations.py` `certify` (:90) requires
  `prove_leaf: fe_candidate` (:113 → UNKNOWN without it), parses candidate/equation/
  witness_set fields (:416), enforces `domain:`/`codomain:` lines (:561), declared
  `substitute:` witnesses (:544), fe_property leaves (:196), dependency legality over
  `derive_property:/use_property:` lines (:154), and 14.10's EXACT string
  `check: every substitution respects domain/codomain` (:369-377 schematic leaf; :367 pins
  stage 14.10). Every one of those surfaces dies in the redesign → **ORACLE-UPDATE (major
  rework)**: replace the leaf machinery with per-stage recompute checkers. All eight new
  answer functions are trivially recomputable from the question (f(q), preimage-from-table,
  iterate, product-chain, forcing chain, route+value).
- Known trap from the brief confirmed: `_answer_line_error` only compares the trace's
  `answer:` line to problem.answer — it never recomputes math. Do NOT count the current
  fe oracle as arithmetic backstop when implementing.
- `oracles/algebra.py` stage-keyed 14.11 (:657 — recomputes marker+query) and 14.15
  (:668 — parses `branch_exhaustive:`) also break: 14.11's marker/evaluate-f(q) surface is
  replaced by candidate testing → **ORACLE-UPDATE**; 14.15's `branch_exhaustive:` line is
  gone — residue coverage is instead checkable from the two `case:` lines →
  **ORACLE-UPDATE**.
- No NEW-OP registrations needed: given/goal/sub/rw/eval/gate/fact/case/inv/route/qed/check/
  answer cover every exemplar above.
