# The Formula Lens — Knowledge, Derivation, Preconditions (2026-07-29)

Investigation only. Nothing was modified; the curriculum freeze held.
Companion to `00-consolidated-findings.md`, `01-new-substage-design.md`,
`02-symbolic-engine.md`. vlt thread: `atom-inventory`.

Method: every claim below comes from generating real samples through
`GeneratorRegistry` and reading the output, not from reading stage names. The
base measurement is a corpus sample of **3,426 traces over 1,111 stages**
(2 generators/stage × 3 seeds, difficulty 1.0, 0 generation errors), plus
targeted per-stage sweeps of 400–4,000 draws where a number mattered.

---

## 0. Two corrections to the baseline before anything else

**The formula bank is 55 formulas, not 110.**

```
FORMULA_BANK total: 55
Counter({'geometry_area': 11, 'geometry_volume': 9, 'physics_forces': 9,
         'physics_kinematics': 6, 'physics_electricity': 6,
         'geometry_perimeter': 5, 'physics_thermo': 2, 'finance': 2,
         'statistics': 2, 'misc_math': 2, 'trigonometry': 1})
```

Every category in the briefed baseline was exactly 2× the truth, which is the
signature of counting source lines (each `Formula(...)` spans two) rather than
elements. `FORMULA_BANK` at `formula_bank.py:283` is a plain concatenation of
the eleven category lists — no filtering, so 55 is the whole population. The
file's own docstring (`formula_bank.py:6`) says "~79", which is also wrong.
Three counts, three different numbers, none of them 55: **do not trust any
formula count in this project that wasn't just measured.**

**`formula_substitution.py` is not the bank's consumer.** It never imports
`FORMULA_BANK` — only `pick_variables` (`formula_substitution.py:589`). It
carries its **own second, independent formula bank** of 34 inline dicts
(`_GEOMETRY_FORMULAS` 8, `_PHYSICS_FORMULAS` 6, `_PI_FORMULAS` 5,
`_CONSTANT_FORMULAS` 9, `_MULTI_STEP_FORMULAS` 6) at
`formula_substitution.py:69/136/188/326`.

So there are **two disjoint formula banks, 89 formulas total**, with no shared
schema, no shared consumer, and no cross-check. That is a drift surface of
exactly the kind the util-abstraction rule exists to prevent.

The real consumers of `FORMULA_BANK` are `literal_equations_advanced.py:318`
(stage 6.13.4) and `sym_engine.py:515` (solve-path precompute only).

### The ID sequences have holes

`_GEOMETRY_AREA` runs G1–G9, **G11**, G12. Volume runs V1–V7, **V9**, V10.
Kinematics K1,K2,K3,**K5**,K6,K7. Forces F1–F7,**F9**,F10. Electricity
E1–E4,**E6**,E7. Thermo has only T2 and T5. Finance only `$1` and `$4`.
Statistics S1, S3. Trigonometry **TR4 only**. Misc M2, M6.

That is **13 deleted entries against the maximum implied by the numbering**, and
the docstring's "~79" suggests more were lost earlier. Nothing in the tree
references the missing IDs and `git log --follow` shows a single squashed commit,
so the deletions predate visible history. This reads as a **seventh instance of
the restructure-drops-content pattern** — same shape as the 60 `stage = -2`
declarations and the `override=True` shadowing. It also explains the coverage
shape people keep flagging: **trigonometry is 1 formula because TR1/TR2/TR3
were removed, not because nobody wrote them.**

---

## 1. Derivation vs application — the answer

### 1a. A named formula is never derived from more primitive facts. Zero instances.

Not the quadratic formula from completing the square; not compound interest;
not the distance formula from Pythagoras; not a circle's area; not Heron; not
Ptolemy; not Stewart; not a geometric-series closed form. I looked for all of
them and found none.

The decisive measurement: **which stages produce a general symbolic formula as
their answer** (≥2 variable symbols, contains an operator, contains no digit —
so it is an identity, not an evaluated instance)?

**17 of 1,111 stages.** Eight are proof predicates (`concyclic(A,B,C,D)`,
`not_partial_order,fails=antisymmetry@(a,c)`) — bands 27 and 35, not formulas.
The other **nine are one family**:

```
5.8.1  k + l          6.13.1  (ν − H)/(υ − β)
5.8.2  G/i            6.13.2  √(p − G)
5.8.3  (U − k)/h      6.13.3  (vN − U)/k
5.8.4  h/(U + k)      6.13.4  β/H
5.8.5  H/X + f
```

### 1b. But that family is real derivation, and it is good

This is the part I would not want smoothed into "no derivation exists." Stage
5.8.4 emits:

```
$f − X/β = H$
$−X/β = H − f$
$X/β = f − H$
$X = (f − H)β$
$β = X/(f − H)$
```

One inverse operation per line, general symbolic operands throughout, no magic
jumps, ending in a formula rather than a number. Under the project's own SNR
contract that is a model line. `sym_engine.py:203 solve_for` walks the
expression tree and emits the inverse-operation sequence, so it generalizes
rather than templating. **Formula *rearrangement* — deriving one form of an
equation from another — is present and well built at 5.8.1–5.8.5 and
6.13.1–6.13.4.**

What is absent is the other direction: deriving the equation itself from
something more primitive. Both are "derivation"; only one exists.

### 1c. Where a formula is applied, the derivation is routinely skipped

Stage 9.8, Heron. Three of its eight branches (the area branches, 129/400
draws) emit exactly this:

```
use: heron_formula
fact: surd_branch_uses_K^2=s(s-a)(s-b)(s-c)
$K²=s(s−a)(s−b)(s−c)$
$s=(5+6+7)/2=9$
$K=6√6$
```

From `s=9` straight to `K=6√6`. It never computes `s−a=4, s−b=3, s−c=2`, never
forms `9·4·3·2=216`, never extracts `√216=6√6`. Two magic jumps in one line,
in a core-tier atom.

The damning part: **the same generator does it correctly 13% of the time.** The
`area_squared` branch emits `$K²=150(51)(50)(49)$` then `$K²=18,742,500$`
(`missing_topics.py:267-268`). The factor-expansion line exists, is written, and
is simply not emitted on the branches whose answer is the area. This is not a
missing capability; it is a branch that skips a step it already knows how to
print.

`use: heron_formula` is a citation, not a derivation. Across the corpus,
`use:` appears in 182 stages and `apply_theorem:` in 8 — every one of them
introduces a formula by name with no line establishing it.

**Verdict on Q1: formula rearrangement — yes, 9 stages, well built. Formula
derivation from primitives — zero stages, corpus-wide.**

---

## 2. The headline: the formula banks transmit no formula knowledge at all

Both banks randomize every variable name to arbitrary pool symbols before the
model sees anything.

- `literal_equations_advanced.py:348` → `randomize_formula_vars(formula, rng, target_idx)`
- `formula_substitution.py:600-610`, under the comment `# Randomize variable names`

Measured over 3,000 draws through `randomize_formula_vars`:

```
conventional-names-preserved: 0 (0.000%)
example map: {'E': 'J', 'q': 'P', 'V': 'h'}
```

So Ohm's law reaches the model as `$β = fH$`. Newton's second law as `$H = υν$`.
Kinetic energy as `$υ = νZM$`. The stage docstring at
`formula_substitution.py:10-12` advertises "Physics formulas (F=ma, d=vt, W=Fd)"
and "Multi-step formulas (3+ operations, e.g. KE=½mv²)"; what is emitted is
three random letters in a product.

**This is not obviously a bug, and that is what makes it interesting.**
Randomizing symbols is defensible and probably correct *for teaching
rearrangement mechanics*: it stops the model memorizing "when you see V=IR the
answer is I=V/R" and forces the general operation, exactly like the project's
commutative-coverage and shape-variety arguments. I would not remove it.

The defect is that **randomization is the only mode.** No companion stage ever
shows a bank formula with its conventional symbols. The consequence is precise:

> The 89-formula bank is a library of equation **shapes**, not of formula
> **knowledge**. It contributes arity, operator mix, and nesting depth. The one
> thing that makes `A = πr²` the area of a circle — the binding of symbols to
> meaning — is deliberately destroyed at generation time, in both banks, on
> 100% of draws.

That matters under this project's own framing. `alg.lit.formula_substitution`
is filed as a **core** atom whose `why:` reads *"the applied-math interface of
algebra. For an instruction-following end model this is the highest-frequency
real-world algebra action there is"* — and it is marked `covered` by
5.9.1/5.9.2/5.9.4, which are the three stages that erase the formula. The atom
is covered as an *operation* and empty as *knowledge*, and the manifest cannot
tell the difference. This is the depth problem from `00-consolidated-findings.md`
in its sharpest form: not "3 fixtures deep" but "semantically zero deep."

Named formulas with conventional symbols **do** exist elsewhere — geometry emits
`area=πr²` (`curved_geometry_bridge.py:1131`), `V=πr²h/3` (`:1199`),
`$A=\pi r^2$` (`extended_geometry.py:132`). So circle area is taught; it is just
taught nowhere near the formula bank, and the bank's 89 entries get no such
treatment.

---

## 3. Preconditions — the earlier "gate never fails" is too strong

I disagree with the wave-2 conclusion that every `gate:` is drawn from an
always-valid pool. Measured over the corpus sample:

```
gate: lines sampled 701 across 221 stages
  lines whose gate FAILS (✗ / =false / ∄ / ⊬): 94 (13%) across 52 stages (24% of gate stages)
  failing bands: 17(15) 37(5) 16(4) 50(3) 64(3) 77(3) 14(3) 32(2) 51(2) ...
```

Real failing gates, verbatim:

```
16.2   gate: 2−1 ≡ 1 (mod 11), 11∤1 ✗
14.7   gate: 0<0 ✗, 0>0 ✗
37.6   gate: σ²=0 ✗ → cannot standardize      → answer: rejected:sigma_zero
64.10  $gate: q≠0 = false$
50.4   gate: 6∉{0,1,4,7} ✗
34.7   gate: 3≤1 ✗
```

37.6 is a genuine formula precondition failing on a genuine instance: the draw
`values=[−4,−4,−4]` forces σ²=0, standardization is rejected, and the answer is
the rejection. That is deterministic given the question, contract-legal, and
exactly the thing the maintainer described. It exists today.

The earlier finding was probably right *about the bands it sampled* (13/22/44/45/59)
and generalized past its evidence. The corrected statement: **failing gates are
a real, working minority pattern concentrated in bands 14/16/17/32/37/50/51/64/77,
absent from the verified-proof bands.**

There is also a verb the earlier sweep did not surface: **`precondition_check:`,
25 stages, 75 lines** — a first-class precondition ledger.

```
24.11  precondition_check: id=PC1 theorem=am_gm_two_vars required={nonneg_a,nonneg_b} known={nonneg_a,nonneg_b}
21.10  precondition_check: angle_bisectors_defined=true
27.8   precondition_check: id=PC1 theorem=power_point_converse required={distinct_points,rays_through_P} known={distinct_points,rays_through_P}
```

Note the shape: `required=` and `known=` are **always the same set**. The atom
inventory already caught this for 18.9 (`proof.formal.theorem_precondition_citation`,
evidence: *"the `precondition_check:` line is itself an unfalsifiable assertion —
no instance of 18.9 ever draws a FAILED precondition to reject"*). Confirmed
corpus-wide: `precondition_check:` never fails anywhere, while `gate:` fails 13%
of the time. **Two verbs for one concept, and the fully decorative one is the
one whose name says "precondition."**

### The precondition/selection boundary, and where it breaks

Band 17 is the corpus's real precondition band and it sits exactly on the line
The maintainer drew. Stage 17.8:

```
Q: For x>0, minimize 144/x+x. Jensen needs a convexity check you have not done — carry out the legal opening.
   gate: convexity unchecked ✗ jensen
   route: am_gm
```

The question names the rejected theorem and the reason it fails, then the trace
rejects it and routes to the legal one. That is precondition reasoning with the
choice disclosed — contract-legal, and the right template.

But I ran the exact-question collision test on the gate line, 3,000 draws per
stage, and **two of fifteen stages fail it**:

```
17.4  distinct questions=1051  same-Q -> different GATE: 290   same-Q -> different TRACE: 290
        "For $xy=6$ with $0<x\le y$, open with the right route and give the number of pairs."
          -> gate: x≤√6<3 ✗ modular_table
          -> gate: x≤√6<3 ✗ crt
17.7  distinct questions=1000  same-Q -> different GATE: 300   same-Q -> different TRACE: 300
          -> gate: terms>0 ✗ crt
          -> gate: terms>0 ✗ ptolemy
```

Root cause is one line, `strategy_recognition.py:134-136`:

```python
def _distractor(self, rng: random.Random, route: str) -> str:
    alternatives = [r for r in LANE_ROUTES[self.stage] if r != route]
    return rng.choice(alternatives) if alternatives else route
```

With a 2-route lane, `alternatives` has one element and the draw is
deterministic. **17.4 and 17.7 are the only two lanes with three routes**
(`strategy_routes.py:266,269`), so they are the only two where `rng.choice`
actually chooses — and the question never discloses which distractor was drawn.
Same question, two valid traces, non-unique target. 13 of 15 stages in the band
are clean; the defect is precisely the lanes with ≥3 routes.

Whether these two are already inside CLAUDE.md's re-measured "31 trace-shape
non-determinism" row I could not determine — that detector's stage list is not
in the tree. Flagging with that caveat.

---

## 4. New defects found through this lens

All cited from generated output, not from reading code. Frontier is 36.9.

| # | stage | defect | frontier |
|---|---|---|---|
| F1 | 6.13.4 | **Wrong answer.** `Sub.fmt` never parenthesizes its right operand | behind → queue |
| F2 | 6.13.4 | 19.1% of draws are a pure restate; answer copied verbatim from the question | behind → queue |
| F3 | 9.8 | 31% of "integer-area" questions have an irrational area — false claim in the question | behind → queue |
| F4 | 9.8 | area branches skip `s−a`/product/root; the same generator prints them on another branch | behind → queue |
| F5 | 17.4, 17.7 | trace-shape non-determinism via the 3-route distractor draw | behind → queue |
| F6 | 79.5 | question states `kx=mg`, trace derives with the tank-balance ODE | **AHEAD — open** |
| F7 | — | 13 deleted formula-bank IDs; `_TRIGONOMETRY` reduced to one entry | n/a |

**F1 in detail.** `sym_engine.py:121-122`:

```python
def fmt(self, var_map): return f"{self.left.fmt(var_map)} {SCRATCH_MINUS} {self.right.fmt(var_map)}"
```

`Mul.fmt` guards this (`:139`, wraps `Add`/`Sub` children in parens); `Div.fmt`
guards it (`:156-158`); `Pow.fmt` guards it (`:174`). `Sub.fmt` is the only node
that does not. The solve tree is correct — for P5 (`P = a+b+c`) solved for `c`
it builds `Sub(P, Add(a,b))` — and the renderer flattens it to `P − a + b`.

```
Q: {{SOLVE_QUERY}} $i = G + p + ρ$ for $ρ$?
   steps: ['$ρ = i − G + p$']        <- should be i − G − p
```

Blast radius is small and exact: **1 of 168 (formula, target) solve paths** in
the bank, hitting **1.30% of 2,000 stage-6.13.4 draws**. But it is a wrong
string landing on the 10–15×-weighted answer token, and it is a *renderer*
bug, so any future formula with a compound subtrahend inherits it silently.

**F2.** Solving for the left-hand variable is a no-op: `$τ = R + Z + w$ for $τ$`
→ one step, answer `R + Z + w`, copied straight out of the question. 383/2,000
draws. In a stage whose entire purpose is rearrangement.

**F6 is the one that is still open.** `verified_goal_breadth_c3.py:962-975`
implements 79.5 ("Equilibrium/Balance — kx=mg solve with unit ledger") by
reusing 79.4's `balance_eval` op. That op's renderer emits a fixed line, so:

```
Q: Close the equilibrium/balance case by certifying kx=mg: 5/2*x = 7*10
   rw: dS/dt=r_in−c·S=0 ⇒ c·S=r_in ⇒ S=r_in/c
   eval: S=70÷(5/2)=28
   answer: x=28
```

The arithmetic is right — `kx=mg ⇒ x=mg/k` and `cS=r_in ⇒ S=r_in/c` are the same
algebraic shape, which is why it certifies clean. But the question names Hooke's
law and the trace names a conservation ODE, so the model is taught that "kx=mg"
means "apply `dS/dt = r_in − c·S`". A formula-identity mismatch that no
correctness oracle can see, because the *value* is right. Being ahead of the
frontier, it is repairable now.

Its companion `dim_vector_check` uses hardcoded literals
(`terms=[[1,0,-2,0],[0,1,0,0]], result=[1,1,-2,0]`, `:970-972`). Those are
dimensionally **correct** — `[k]·[x] = MT⁻²·L = MLT⁻²` = force — and constant
across seeds is the *right* behaviour, since dimensions do not vary with values.
The limitation is that 79.5 only ever instantiates one formula, so its unit
ledger can only ever assert one fact. Not a bug; a depth-1 stage.

---

## 5. Coverage shape — the distribution is an artifact, and the absences are worse than the skew

46 physics / 50 geometry against 2 trig and 4 statistics (briefed numbers;
true numbers 21 physics / 25 geometry / 1 trig / 2 statistics in the bank
proper). The skew itself is only half the story, and partly explained by the
13 deletions above.

The bigger finding is what is missing corpus-wide. Grepped across every
generator, case-insensitive:

```
0 files : compound interest        0 files : half-life
0 files : compound_interest        0 files : exponential decay
0 files : PV=nRT / ideal gas       0 files : molarity
0 files : Snell                    0 files : gravitation (F=Gm₁m₂/r²)
0 files : unit_conversion
```

**Whole formula families absent from all 1,111 stages:**

- **Exponential/log applied formulas** — growth/decay `A=A₀e^{kt}`, half-life,
  Newton's cooling, pH, decibel, Richter. Bands 6.9/6.10 teach exponent and log
  *algebra*; nothing applies it. This is the single largest hole.
- **Finance beyond simple interest** — no compound interest, present value,
  annuity, amortization, effective rate, depreciation. Compound interest is
  plausibly the most-asked real-world formula there is.
- **Statistics as formulas** — variance/SD, combinations/permutations,
  probability rules, confidence interval, regression slope. This is the same
  target-list blindness recorded in `01-new-substage-design.md` §5b, showing up
  independently in the bank.
- **Unit conversion** — absent as an operation entirely, which matters more than
  any single formula (see §6).
- **Physics second tier** — rotational, gravitation, pressure, density, ideal
  gas, optics, series/parallel resistance, efficiency.
- **Chemistry** — nothing, at all.
- **Coordinate geometry in the bank** — slope-intercept only; no distance,
  midpoint, or circle equation (these exist elsewhere as atoms).

My judgement: the distribution is **not defensible as designed**, but it is also
not simply "whoever wrote the bank liked physics." The bank looks like it was
written to supply *equation shapes for a literal-equation generator* — which is
what it is actually used for — and was then labelled by subject. Read that way
the shape is coherent and the subject labels are decoration. Read as a formula
curriculum it is arbitrary.

---

## 6. Real-world / applied questions — the corpus is unit-free

Scanning all 3,426 sampled traces for a number carrying a unit
(`\d[\d,.]*\s*(cm|kg|m/s|joules?|volts?|seconds?|dollars?|degrees?|…)`):

**55 of 1,111 stages match, and on inspection nearly all are false positives** —
`"0 in the table"`, `"2 in {0,1,8}"`, `"1 in"`. The only genuine hits are 2.96
and 2.98x, which are the imported GSM8K/ReAct natural-language bridges, not
olympiad generators. Exactly one stage's *answer* matched, and that too was a
false positive.

So: **the corpus contains essentially no unit-bearing quantities.** Combined
with §2, the applied half of the formula banks reduces to:

> `F = ma`, with random symbols and no units, is `a = bc`.

Band 79 is the exception and deserves credit: it does real dimensional
reasoning, with dimension-exponent vectors and genuine rejection
(`79.1 → answer: inconsistent`, `d_1−d_2=(1,−4,1,0) ⇒ d_1+d_2∉𝔻`), plus
`79.3` nondimensionalization and `79.6` sensitivity.

**But band 79 has no connection to either formula bank.** Grepping
`verified_goal_breadth_c*.py` and `rounded_closure*.py` for `formula_bank`,
`FORMULA_BANK`, `_PHYSICS_FORMULAS` returns nothing. Band 79 does dimensional
analysis on abstract vectors; bands 5.9/6.13 do formula arithmetic on
dimensionless integers; the two never meet. **The corpus has a dimensional
reasoner and a formula library and does not join them** — which is precisely
the join a deployed assistant needs.

---

## 7. Overlap with the atom inventories — what the atom lens missed

Heavy overlap, and I am not re-filing what is already filed. The inventories
already carry `alg.lit.formula_substitution`, `alg.lit.formula_rearrange_general`,
`alg.lit.constant_valued_formula`, `alg.quad.quadratic_formula`,
`geo.area.heron_formula`, `geo.area.shoelace_formula`,
`trig.tri.law_of_sines|law_of_cosines|heron_direct`, `complex.polar.eulers_formula`,
`nt.valuation.legendres_formula_factorial`, `proof.descent.vieta_formulas`,
`proof.formal.theorem_precondition_citation`, `proof.formal.lemma_precondition_discharge`.
The precondition dimension in particular is already well covered, including the
"unfalsifiable assertion" note on 18.9.

**Three things the atom lens structurally could not see:**

1. **`status: covered` is a claim about the operation, and formula identity is
   not an operation.** `alg.lit.formula_substitution` is `covered` by three
   stages that erase every formula name. No per-atom field encodes "and the
   symbols mean what they conventionally mean," so no audit could have flagged
   it. This is a schema gap, not an auditor error — and it argues for a
   `semantic_binding` requirement in §7.1's per-atom acceptance list.

2. **Every atom is an *action*; a formula is also a *fact*.** The inventory
   asks "can the model do X?" There is no atom of the form "the model knows
   `A = πr²`." For a 1–4B general assistant, formula recall is a real capability
   and it is not representable in the current manifest.

3. **No atom anywhere is "derive formula F."** Every formula atom is
   apply-, rearrange-, or evaluate-shaped. §1a's zero is therefore not a
   coverage gap the inventory failed to find — it is a category the target
   lists never contained.

Two atoms are also **over-credited** by this lens' evidence:
`geo.area.heron_formula` (`covered`, `9.8`) is 6 hardcoded triangles with a
two-step magic jump on its main branch; `alg.lit.formula_rearrange_general`
(`covered`, `6.13.4`) has a 19% copy rate and a wrong-answer path.

---

## 8. Where I think the Step-2 framing needs adjusting

Asked for disagreement, so:

**Selection / preconditions / derivation is the right three-way split, but the
precondition category is doing less work than it looks.** A precondition is
only learnable if the *instance* decides it. Where the instance decides it,
it is already just an ordinary deterministic branch — 37.6's σ²=0 is one, and
it works. Where the instance does *not* decide it, stating the precondition is
either a constant (`precondition_check:`, 25 stages, never fails) or a
disclosed-choice problem (17.4/17.7). So preconditions are contract-legal, but
they only buy signal when the generator is willing to draw invalid instances.
"Add precondition lines" would produce 25 more decorative verbs. The real ask
is **"draw instances where the precondition fails,"** which is a sampling
change, not a trace-format change.

**Second: "a formula applied without derivation is a magic jump" is too strong
as stated, and the project's own rule already says why.** `generators/CLAUDE.md`
permits abbreviating operations *already mastered in earlier stages*. A stage
that has established `A = πr²` may substitute into it without re-deriving; that
is compression, not a jump. The magic jump is 9.8's — skipping `s−a`, the
product, and the root *within* the application. So the defect at 9.8 is not
"Heron is undrived", it is "the substitution itself is missing three lines."
The derivation gap is a separate, and in my view larger, issue: it is about
what the model *knows*, not about SNR per line. I would keep them apart, because
they have different fixes and different urgency.

**Third, and this cuts against my own headline:** the derivation gap may be
less load-bearing for *this* project than it first appears. Deriving the
quadratic formula once teaches the derivation, not the formula's applicability
— and the 512-token ceiling makes general symbolic derivations expensive.
`01-new-substage-design.md`'s retracted-falsification section is the precedent:
a thing that is contract-legal and pedagogically appealing can still be the
wrong instrument for a corpus that teaches mappings. Derivation survives that
test where falsification did not — a derivation *is* a unique deterministic
mapping from question to trace — but "it is legal" is not "it is the best use
of the budget." I would rank it below §2.

---

## 9. Recommendation

Ranked. Nothing here is built; all of it is design input.

1. **Bind symbols to meaning for a subset of the bank.** The highest-value,
   cheapest change in this document. Keep randomization as the dominant mode;
   add a companion mode that renders the formula with its conventional
   variables and states what it is. Bands 5.9/6.13 already have every mechanism
   needed — `randomize_formula_vars` just needs a caller that declines it. This
   is what converts an 89-entry shape library into 89 pieces of knowledge, and
   it is the RL action-space argument applied to facts rather than operations.

2. **Join band 79 to the formula banks.** A dimensional reasoner that never
   sees a real formula and a formula library that never sees a unit are each
   worth less than their intersection. Unit-bearing substitution — with the
   unit ledger checked against the formula — is one stage family, is
   contract-legal, and is the closest thing in this document to the deployed
   use case. It also gives the constant `dim_vector_check` something to vary
   over.

3. **File F1–F7.** F6 (79.5) is ahead of the frontier and repairable now;
   the rest go to the queue at `00-repair-queue.md`. F1 is a wrong answer on a
   weighted token and should not sit quietly just because it is 1.3%.

4. **Add the exponential/log applied family and compound interest.** The
   largest genuine content hole, downstream of machinery bands 6.9/6.10 that
   already exist, and the family a general assistant is asked about most.

5. **Add a `semantic_binding` field to the atom schema**, and treat
   §7.1's `status: covered` as false where a stage randomizes away the atom's
   identity. Per §7.2's G9, this must be machine-derived — "does any emitted
   sample contain the atom's conventional notation" is checkable.

6. **Derive-the-formula stages: defer, and scope small if built.** Two or three
   at most — the quadratic formula via completing the square (6.3.7/6.3.8
   already contain every line needed, on numeric instances), and compound
   interest. Not a family. See §8's third point.

---

## Caveats — what I did NOT verify

- The corpus scan sampled **2 generators per stage, 3 seeds, difficulty pinned
  at 1.0**. Stages with >2 registered generators are under-sampled, and
  difficulty-gated branches are invisible to it. Per-stage sweeps (9.8, 17.x,
  6.13.4, 5.9.x) used 400–4,000 draws and are much stronger.
- **I did not run the test suite.** This was read-only investigation; no file
  was modified, and `git status` on the generator tree is unchanged from the
  session start.
- **I could not determine whether 17.4/17.7 are already among CLAUDE.md's
  re-measured "31 trace-shape non-determinism" stages** — that detector's stage
  list is not in the tree. They may be a re-find.
- The "general symbolic formula as answer" detector rejects any answer
  containing a digit, so a formula with a numeric coefficient (`2πr`) would be
  missed. It found 17 stages; the true count could be slightly higher. It would
  not change the conclusion, since the nine hits are one family.
- The unit scan is regex-based on a hand-written unit list and could miss
  unicode or unusual unit spellings. Its conclusion (essentially unit-free) is
  strong because the *positive* hits were nearly all false positives, but I did
  not prove absence.
- **The frontier position (36.9) is taken from CLAUDE.md, not re-read from live
  wandb.** The behind/ahead column in §4 inherits that assumption. F6's
  "open" status depends on it.
- I did not check whether the 13 missing formula-bank IDs exist in any branch,
  stash, or the vlt history — only that they are absent from `HEAD` and
  unreferenced in the tree.
- The claim that no formula is derived anywhere rests on the answer-shape
  measurement plus targeted searches for named derivations. A derivation that
  ends on a *numeric* answer but derives a general formula mid-trace would
  evade both. I sampled the 56 candidates my general-symbolic-line detector
  surfaced and found none, but that detector was noisy and I hand-checked only
  the top ~10.
