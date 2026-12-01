# Teens-Band Trace Grammar Proposal (13.x / 14.x rewrite)

Context: assessment of the Codex pseudo-DSL in stages 13.9–13.16 (`olympiad_expansion.py:_ineq_builder`)
and 14.x (`functional_equation_strategy.py`, `_fe_builder`). Verdict: keep the typed-atom idea,
reject the realization. Four defects found:

1. **Ungrounded givens** — 14.5 `zero_solution_degeneracy` picks `n = rng.choice(_POS)`
   (functional_equation_strategy.py:710) but no question template states n. Free-run model
   predicted '9' after `f(9` at p=0.653 vs ')' at 0.343 — the exact Bayes posterior over
   `_POS` members prefixed '9' (9, 99, 999 → 2/3 continue). Model learned the data perfectly;
   the data demands hallucination. gen_em grades the hallucinated n=99 trace CORRECT (answer 0
   either way) — eval-invisible rot.
2. **Prose in the target channel** — `signals:`/`legal_transform:`/`claim:` payloads are
   lane-constant English sentences. Violates the NL-vs-DSL rule (traces canonical, zero NL).
3. **Liturgy, not execution** — 13.10 "Hölder" never applies any inequality; `execute: (x+y)^2`
   from nowhere; computed gap `(a-b)²` never consumed. All eight 13.9–13.16 stages share one
   fixed 11-line skeleton. Teaches that proof vocabulary is inert scenery = anti-transfer.
4. **Answer collapse** — 13.11–13.14, 13.16, most of 14.10–14.16 return lane-constant strings
   ("valid tangent", "orbit closed", "branches exhausted"). Answer = f(lane), not f(data).
5. (minor) 11-line traces wrap step tokens: `<|0|> answer: 16`.

## Grammar rules

1. **Closed op vocabulary**, payload after the colon is math notation only (UTF-8/LaTeX per
   generators/CLAUDE.md). No sentences.
2. **Groundedness**: every literal in the trace is stated in the question or derived by visible
   computation from stated values.
3. **Instantiated theorems**: `use:` always carries the theorem applied to the actual
   variables/numbers, never just its name.
4. **Consumption**: every computed value is used by a later line or the answer. No orphan leaves.
5. **Gates at point of use**: preconditions appear as `gate:` immediately before the step they
   license, stated with numbers, not as free-floating narration.
6. **Dependency via citation**: labeled `fact Fk:` lines, consumed as `[Fk]` on the line that
   needs them. This is the Lean-shaped dependency edge — one token, no `use_property:` prose.

## Op vocabulary

| Op | Meaning |
|---|---|
| `given:` | facts from the question, pure notation |
| `goal:` | target expression |
| `sub: <bindings> → <eq>` | one substitution |
| `rw: <eq>` | one rewrite of the previous equation |
| `eval: <arith>` | numeric evaluation, work shown |
| `use: <thm>(<args>): <instantiated statement>` | theorem application |
| `gate: <condition with numbers> [Fk]` | precondition discharged at point of use |
| `fact Fk: <computed statement> [just]` | labeled lemma for later citation |
| `gap: <expr> = <value>` | inequality slack — must be consumed |
| `eq_iff: <cond> ← <data check>` | equality condition checked against data |
| `case: <hyp> → <step>` | branch selected by a checkable fact |
| `inv: f(t)=c → t=…` | preimage/table lookup |
| `wit: <assignment>` | witness |
| `qed: <coverage/closure claim>` | terminal claim in prove-shaped lanes |
| `check: <numeric back-substitution> ✓` | verification, not answer restatement |
| `answer:` | final |
| `route: <enum>` | OPTIONAL explicit tactic routing — closed enum (engel, tangent_line, uvw…), one atom, inferable from goal shape. Never a sentence. |

## Rewrites

### 14.5 nonzero_f0_forced
```text
<|0|> given: f:Z→Z, f(a+b)=f(a)f(b), f(1)=−100
<|1|> goal: f(0)
<|2|> sub: a=0, b=1 → f(0+1)=f(0)f(1)
<|3|> rw: f(1)=f(0)·f(1)
<|4|> rw: −100=f(0)·(−100)
<|5|> gate: f(1)=−100≠0 → ÷(−100)
<|6|> rw: f(0)=−100÷(−100)=1
<|7|> check: f(0+1)=1·(−100)=−100=f(1) ✓
<|8|> answer: 1
```
`signals:` deleted (the sub line IS the signal); gate adjacent to the division it licenses;
division shown; check = back-substitution.

### 13.10 Cauchy — compute-shaped
```text
<|0|> given: a=2, b=2, x=2, y=2; x>0, y>0
<|1|> goal: min (a²/x+b²/y)(x+y)
<|2|> gate: x+y=2+2=4>0
<|3|> use: cauchy[(a/√x,b/√y)·(√x,√y)]: (a²/x+b²/y)(x+y) ≥ (a+b)²
<|4|> eval: a²/x+b²/y = 4/2+4/2 = 2+2 = 4
<|5|> eval: (a+b)² = (2+2)² = 16
<|6|> eval: (a²/x+b²/y)(x+y) = 4×4 = 16
<|7|> gap: 16−16 = 0
<|8|> eq_iff: a/x=b/y ← 2/2=2/2 ✓
<|9|> answer: 16
```
Internal consistency constraint: gap=0 ⟺ eq_iff satisfied — oracle-checkable, shape varies
with sample (a≠b ⇒ positive gap + failed eq_iff).

### 13.10 prove-shaped — SOS certificate
```text
<|2|> rw: a²/x+b²/y−(a+b)²/(x+y) = (ay−bx)²/(xy(x+y))
<|3|> eval: (ay−bx)² = (2·2−2·2)² = 0² = 0
<|4|> gate: xy(x+y) = 2·2·4 = 16 > 0
<|5|> rw: gap = 0/16 = 0 ≥ 0
<|6|> qed: eq ↔ ay=bx
```
The `rw:` identity is symbolically verifiable — this is what `prove_leaf:` should have been.
(Identity checked: a²y(x+y)+b²x(x+y)−(a+b)²xy = a²y²+b²x²−2abxy = (ay−bx)². ✓)

### 14.10 surjectivity-before-preimage (move-legality discipline)
```text
<|0|> given: f:{0,1,2}→{0,1,2}, f={0↦2, 1↦0, 2↦1}
<|1|> goal: t with f(t)=1
<|2|> fact F1: ran(f)={2,0,1}={0,1,2}  [enum]
<|3|> gate: 1∈ran(f)  [F1] ✓
<|4|> inv: f(2)=1 → t=2
<|5|> check: f(2)=1 ✓
<|6|> answer: 2
```
Discipline lives in structure: inv legal only because gate discharged citing F1, F1 computed
from a table stated in the question. Reject lanes = failing gate with data:
`gate: 3∈ran(f)? {0,1,2}∌3 ✗ → no preimage`.

### 14.15 branch coverage
```text
<|0|> given: f:Z→Z, f(n)=n/2 (2∣n), f(n)=3n+1 (2∤n)
<|1|> goal: f(f(7))
<|2|> case: 2∤7 → f(7)=3·7+1=22
<|3|> case: 2∣22 → f(22)=22/2=11
<|4|> answer: 11
```
Branch selection taught by picking the branch from a divisibility fact per application, varied
numeric answer. `qed: 2∣n,2∤n exhaust Z` reserved for genuinely prove-shaped lanes.

## Atom migration map

| Current prose atom | Canonical replacement |
|---|---|
| `signals: <sentence>` | delete — first real step is the signal |
| `legal_transform: <sentence>` | `gate: <cond with numbers>` adjacent to licensed step |
| `precondition_check: <sentence>` | `gate:` or fold into `given:` |
| `claim: P_foo <sentence>` | `fact Fk: <computed statement> [just]` |
| `use_property: property=X source=P` | `[Fk]` citation on consuming line |
| `prove_leaf: <label soup>` | actual certificate (rw identity / gap / enumerated table) |
| `equality_attainable: <sentence>` | `eq_iff: <cond> ← <data check>` |
| `check: <thm name> leaf recorded` | `check: <numeric back-substitution> ✓` |

## Structural fixes that fall out

- **Step tokens**: all rewrites ≤10 lines — prose was most of the length; wraparound self-resolves.
- **Answer collapse**: merge degenerate lanes into the varied family under ONE question surface.
  `zero_solution_degeneracy` = `f(1)=c` with c=0 sampled inside the multiplicative family,
  question always states c and n. Zero-absorption becomes a branch of a varied-answer family,
  nothing lane-keyed. Same recipe for 14.11 (vary the functional property under shared surface).
- **Tactic selection** (Codex's transfer argument for `signals:`): selection is still taught —
  it lives in WHICH `use:`/`case:`/`gate:` atom the model emits from context; harder and more
  transferable than reproducing a lane-constant sentence. Optional `route:` enum if explicit
  routing is wanted.

## Status

DESIGN ONLY — no generator code touched. Next steps if approved: extend
`scratchpad/groundedness.py` + `cert_audit.py` over the 13.x/14.x band, then implement the
grammar per-family starting with 14.5 (ungrounded-n is the active bug visible in free-run).
Scope caveat: 13.9–13.16 and 14.5/14.9–14.16 read closely; 12.x and 14.1–14.8 numeric lanes
not swept this pass.
