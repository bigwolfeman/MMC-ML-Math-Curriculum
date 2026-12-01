# MMC: ML Math Curriculum

A generator for a synthetic mathematics curriculum. It runs from two-digit addition up to competition proofs and
university topics such as group theory, measure theory and category theory.

The curriculum has **85 bands** and **1,291 substages**, which **1,451 registered generators** feed. Every sample
is a question plus a step-by-step trace. Each line of the trace does one transformation, and a certification
oracle checks the answer separately from the generator. The same generators also emit **tool records**. In a tool
record, the model writes a Python program or a Lean 4 proof and predicts what the tool prints. All 126,531 Lean
records in the current pool pass the Lean kernel.

The curriculum exists to plant math ability in a small seed model. That seed is later grown to 1-4B parameters
and trained on natural language and instruction following. The math has to survive both steps.

```text
Question ──► Generator ──► Spinner ──► Formatter ──► Training record
             (exact math)  (varies     (canonical      DSL trace, or
             + oracle      the prose)   trace DSL)     Python / Lean tool call
```

---

## What a sample looks like

All samples on this page are real generator output. Run
`./.venv/bin/python scripts/trace_design/sample_stage.py <stage> --seeds 0` to print more.

### Arithmetic: the carry is part of the trace (stage 2.16.3)

`C:110` is the carry mask for `54 + 98`: a carry into the hundreds, a carry into the tens, none into the units.
Adding carry masks cut convergence on addition from about 120k steps to about 25k. The model never has to guess
hidden state.

```text
Determine the value of $2 × (54 + 98)$?
<|S|>
<|0|> $2 × (54 + 98)$
<|1|> $54 + 98$
<|2|> C:110
<|3|> $= 152$
<|4|> $2 × 152$
<|5|> $= 2 × (100 + 50 + 2)$
<|6|> $2 × 2 = 4$
<|7|> $2 × 50 = 100$
<|8|> $2 × 100 = 200$
<|9|> $4 + 100 + 200$
<|0|> C:000
<|1|> $= 304$
<|/S|>
<|A|>
304
<|/A|>
```

`<|S|>` opens the scratchpad, `<|k|>` numbers each line (the counter wraps after 9 by design), and `<|A|>` holds
the answer. Answer tokens get about 10x loss weight.

The custom tags are optional. They sped up convergence for models trained from scratch, but the trace content does
not depend on them: the same sample renders with standard `<think>` / `\boxed{}` tags, or with no scratchpad at
all (see [record formats](#record-formats)).

### Competition algebra: derive, then check (stage 12.3)

```text
If $\alpha,\beta$ are roots of $x^2-7x+12=0$, compute $(α-5)(β-5)$.
<|S|>
<|0|> given: α,β roots of x²−7x+12=0
<|1|> goal: (α−5)(β−5)
<|2|> use: vieta(x²−7x+12): α+β=7, αβ=12
<|3|> rw: (α−5)(β−5) = αβ+(−5)(α+β)+(−5)²
<|4|> eval: 12+(−5)·(7)+25 = 12−35+25 = 2
<|5|> check: roots 3,4: (−2)(−1) = 2 ✓
<|6|> answer: 2
<|/S|>
<|A|>
2
<|/A|>
```

### Proof: weak induction as proof-state atoms (stage 26.2)

```text
Find a closed form for S(n) = 6 + 24 + ⋯ + n(n+1)(n+2), the sum of i(i+1)(i+2) for i from 1 to n, and prove it by weak induction.
<|S|>
<|0|> given: S(n)=Σ_{i=1}^{n} i(i+1)(i+2); n>=1
<|1|> goal: S(n)
<|2|> recognize: strategy=weak_induction
<|3|> use: hockey_stick Σ_{i=1}^{n} i(i+1)(i+2)=n(n+1)(n+2)(n+3)/4
<|4|> eval: F(n)=S(n)=1*n(n+1)(n+2)(n+3)/4
<|5|> claim: B1 = S(1)=1*2*3=6=1*1*2*3*4/4
<|6|> claim: IH = S(k)=F(k)
<|7|> rewrite: S(k+1)=1*k(k+1)(k+2)(k+3)/4+(k+1)(k+2)(k+3)
<|8|> rewrite: S(k+1)=1*(k+1)(k+2)(k+3)*(k/4+1)=1*(k+1)(k+2)(k+3)(k+4)/4
<|9|> prove_leaf: L_ind induction_skeleton closed_form=n(n+1)(n+2)(n+3)/4; base=1; base_value=6; step_increment=(k+1)(k+2)(k+3)
<|0|> check: induction S(1)=6 ✓
<|1|> answer: S(n)=n(n+1)(n+2)(n+3)/4
<|/S|>
<|A|>
S(n)=n(n+1)(n+2)(n+3)/4
<|/A|>
```

### Tool record: Python (stage 7.4)

The question is bare. The model picks the tool, writes the program, and then predicts the tool output inside
`<tool_response>`. That prediction is the answer target. The program uses only what the question states.

```text
Let $α,β$ be roots of $x² − 1,100x + 100,000 = 0$. Obtain the monic equation with roots $−5α$ and $−5β$?
<tool_call>
<function=python>
<parameter=code>
import sympy
x, z = sympy.symbols('x z')
print(sympy.Eq(sympy.resultant(x ** 2 - 1100 * x + 100000, z + 5 * x, x), 0))
</parameter>
</function>
</tool_call>
<tool_response>
Eq(z**2 + 5500*z + 2500000, 0)
</tool_response><|endoftext|>
```

### Tool record: Lean 4 (stage 14.3)

A Lean record states the answer inside the theorem (`x = 8 / 5`). The response is the real kernel output, which
is empty when the proof checks. Loss weight goes on the answer value in the statement.

```text
An injective function satisfies $f(9x-7)=f(-x+9)$. Solve for $x$.
<tool_call>
<function=lean>
<parameter=code>
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : Function.Injective f) (x : ℝ) (h2 : f (9 * x - 7) = f (-x + 9)) : x = 8 / 5 := by
  have h3 := h1 h2
  linarith
</parameter>
</function>
</tool_call>
<tool_response>

</tool_response><|endoftext|>
```

<details>
<summary><b>More samples: decimals, quadratics, matrices, radians, likelihood, category theory, refutation proofs</b></summary>

**4.4.3 Decimal multiplication.** Multiply as integers, then restore the decimal places.

```text
Determine the value of $7.1 * 43$?
<|S|>
<|0|> $71 × 43$
<|1|> $= 71 × (40 + 3)$
<|2|> $= (71 × 40) + (71 × 3)$
<|3|> $71 × 3 = 213$
<|4|> $71 × 40 = 2,840$
<|5|> $213 + 2,840$
<|6|> C:1000
<|7|> $= 3,053$
<|8|> $dp:1+0=1 → 305.3$
<|/S|>
<|A|>
305.3
<|/A|>
```

**6.5.4 Quadratic formula with an irrational root.**

```text
Resolve the quadratic equation $x^2 − 3x − 52 = 0$.
<|S|>
<|0|> $x^2 − 3x − 52 = 0$
<|1|> $D = b^2 − 4ac$
<|2|> $D = (−3)^2 − 4(1)(−52)$
<|3|> $D = 217$
<|4|> $x = (3 ± √217)/2$
<|/S|>
<|A|>
x = (3 ± √217)/2
<|/A|>
```

**32.4 Matrix multiplication.** The `gate:` line checks a precondition before the work starts.

```text
Task (matrix Multiplication): Compute the matrix product AB. Setup: A=[[4,−8],[−1,7]], B=[[6,3],[0,6]].
<|S|>
<|0|> given: A=[[4,−8],[−1,7]], B=[[6,3],[0,6]]
<|1|> goal: AB
<|2|> route: matmul
<|3|> gate: cols(A)=2=rows(B) ✓
<|4|> eval: AB[0][0]=4·6+−8·0=24
<|5|> eval: AB[0][1]=4·3+−8·6=−36
<|6|> eval: AB[1][0]=−1·6+7·0=−6
<|7|> eval: AB[1][1]=−1·3+7·6=39
<|8|> check: AB=[[24,−36],[−6,39]] ✓
<|9|> answer: [[24,−36],[−6,39]]
<|/S|>
<|A|>
[[24,−36],[−6,39]]
<|/A|>
```

**63.5 Exact trig values in radians.** Reduce mod 2π, find the reference angle, then read the signs.

```text
Work out the exact value of $tan t$ at $t=10π/3$.
<|S|>
<|0|> $t=10π/3$
<|1|> $2π=(2·3)π/3=6π/3$
<|2|> $k=⌊10÷6⌋=1$
<|3|> $u=10π/3−(1·6)π/3=(10−6)π/3=4π/3$
<|4|> $2·4=8, 6=2·3<8<9=3·3$
<|5|> $π=(1·3)π/3=3π/3$
<|6|> $α=4π/3−3π/3=(4−3)π/3=π/3$
<|7|> $(cos t,sin t)=(−1/2,−√3/2)$
<|8|> $tan α=sin α/cos α=(√3/2)/(1/2)=√3$
<|9|> $tan t=√3$
<|/S|>
<|A|>
√3
<|/A|>
```

**78.3 Maximum likelihood over a finite parameter set.**

```text
Return the verifier-owned result for the branch maximum likelihood case k=6, n=8, theta=[1/3,1/2,2/3].
<|S|>
<|0|> given: k=6, n=8, theta=[1/3,1/2,2/3]
<|1|> goal: argmax L(θ)
<|2|> route: likelihood_compare
<|3|> rw: L(θ)=θ^6·(1−θ)^2, θ∈{1/3,1/2,2/3}
<|4|> eval: θ^6=[1/729,1/64,64/729]
<|5|> eval: (1−θ)^2=[4/9,1/4,1/9]
<|6|> eval: L=[4/6561,1/256,64/6561]
<|7|> eval: L=[1024,6561,16384]/1679616
<|8|> gate: max{1024,6561,16384}=16384 ⇒ argmax_θ L=θ=2/3
<|9|> check: recompute
<|0|> answer: theta=2/3
<|/S|>
<|A|>
theta=2/3
<|/A|>
```

**82.6 Naturality squares.** `wit:` lines name the witnesses that break commutativity.

```text
Return the verifier-owned result for the object naturality squares ledger sigma=[1,0,1]; eta:P0->Q0,P1->Q2,P2->Q1 on 3 elements.
<|S|>
<|0|> given: sigma=[1,0,1]; eta:P0->Q0,P1->Q2,P2->Q1 on 3 elements
<|1|> goal: Gf∘η=η′∘Ff?
<|2|> route: naturality_table
<|3|> wit: Gfη(p0)=Gf(q0)=Q1≠Q2=η'(P1)=η'Ff(p0)
<|4|> eval: Gfη(p1)=Gf(q1)=Q0=Q0=η'(P0)=η'Ff(p1)
<|5|> wit: Gfη(p2)=Gf(q2)=Q1≠Q2=η'(P1)=η'Ff(p2)
<|6|> check: recompute
<|7|> answer: broken
<|/S|>
<|A|>
broken
<|/A|>
```

**25.8 Refutation by an exhaustive residue table.** This shows the full proof-assembly DSL: lemmas, dependencies,
verifiers and the final `assemble:`.

```text
Using the full square-residue table mod 11, prove no integer x has x^2==2.
<|S|>
<|0|> given: preconditions={P0,H}; P0: x integer; H: x^2==2 mod 11
<|1|> goal: assemble(contradiction) ⟵ residue_leaves
<|2|> recognize: proof_leaf=declared
<|3|> claim: P0 : x ∈ ℤ (typed branch)
<|4|> claim: H : ¬branch (assumed)
<|5|> branch: x mod 11 in {0,1,2,3,4,5,6,7,8,9,10}
<|6|> lemma: L_cases residue classes modulo 11 cover every integer
<|7|> depends_on: L_cases <- {P0}
<|8|> branch_exhaustive: modulus=11; residues={0,1,2,3,4,5,6,7,8,9,10}
<|9|> verified_by: L_cases <- branch_exhaustive:modulus=11,residues={0,1,2,3,4,5,6,7,8,9,10}
<|0|> lemma: L_qr : square-residue table; refuted(H)
<|1|> depends_on: L_qr <- {H,L_cases}
<|2|> check: expected_refutation=quadratic_residue; mode=assumption_to_contradiction; modulus=11; target=2; residues={0,1,3,4,5,9}
<|3|> check: contradiction_type=proof_of_negation; discharges=H
<|4|> verified_by: L_qr <- nt_quadratic_residue_contradiction
<|5|> assemble: contradiction <- {L_cases,L_qr}
<|6|> check: deps={L_cases,L_qr}; branches_exhaustive=single
<|7|> answer: x^2!=2 mod 11
<|/S|>
<|A|>
x^2!=2 mod 11
<|/A|>
```

**27.6 A Lean refutation.** The statement is a negation: not every point lies on the circle. `norm_num` closes it,
so the kernel prints nothing.

```text
Decide whether ABCD is cyclic via a common circumcircle for O=[9, -7], r²=29, A=[7, -12], B=[8, -11], C=[4, -9], D=[7, -2].
<tool_call>
<function=lean>
<parameter=code>
import Mathlib
theorem t : ¬ ∀ P ∈ [!₂[7, -12], !₂[8, -11], !₂[4, -9], !₂[7, -2]], dist P (!₂[9, -7] : EuclideanSpace ℝ (Fin 2)) ^ 2 = 29 := by
  norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]
</parameter>
</function>
</tool_call>
<tool_response>

</tool_response><|endoftext|>
```

</details>

### Record formats

`ProblemFormatter(format_mode=...)` renders the same generator output in any of three formats:

| Format | Used by | Trace | Answer |
|---|---|---|---|
| `structured` | from-scratch seed models | `<\|S\|>` with numbered `<\|k\|>` lines | `<\|A\|>…<\|/A\|>` |
| `think_boxed` | SmolLM2 runs | `<think>…</think>`, lines without numbers | `\boxed{…}` |
| `minimal` | baselines | none | `question = answer` |

In `think_boxed` the token strings are config (`data.record_format`), so another model's thinking and answer tags
drop in without code changes.

This is stage 12.3 again, in `think_boxed`:

```text
If $\alpha,\beta$ are roots of $x^2-7x+12=0$, compute $(α-5)(β-5)$.
<think>
given: α,β roots of x²−7x+12=0
goal: (α−5)(β−5)
use: vieta(x²−7x+12): α+β=7, αβ=12
rw: (α−5)(β−5) = αβ+(−5)(α+β)+(−5)²
eval: 12+(−5)·(7)+25 = 12−35+25 = 2
check: roots 3,4: (−2)(−1) = 2 ✓
answer: 2
</think>
\boxed{2}<|endoftext|>
```

---

## The design rules

These rules decide what goes into a trace. Most bugs we fix in this repo break one of them.

1. **Zero ambiguity in the trace shape.** At every position there must be exactly one correct next token. The
   question fixes the procedure. The computation produces the values. So a question may name the method ("by
   Vieta", "by weak induction"), but it must never state the answer. Choosing the method from an open question
   is the RL stage's job, not pretraining's.
2. **No magic jumps.** Each line does one transformation. `a/b ÷ c/d = result` with no reciprocal step makes the
   model memorize a mapping instead of learning an operation.
3. **Surface hidden state.** Carry masks, borrow masks, decimal-place shifts, gcd steps, case gates. Whatever a
   person tracks in their head goes on its own line.
4. **Spin the question, never the trace.** Questions vary their wording ("find", "determine", "compute",
   reordered givens). Traces stay in one canonical symbolic DSL, because varied prose in the target is just
   entropy the model has to memorize.
5. **Certified is not learnable.** A certification oracle proves the answer is correct. It does not prove the
   trace derives it. Separate audits check for answer leaks, constant traces, guessable answers, and questions
   that do not determine the trace shape.

Tool records relax rule 1 for the program text only: a tool record may show several valid programs, so the model
sees more of the library API. The printed response stays canonical, with sorted collections and no hash order.

---

## How the traces were optimized

The trace format was not designed once on paper. It came out of a training loop that ran for millions of steps:
the d512 seed alone trained for 13.8M steps across the whole schedule. Every substage logs how many steps it
takes to graduate. With six perfect evals 600 steps apart, the floor is 3,600 steps (some run configs need fewer
evals). A stage far above the floor has a trace problem, so we found the hidden state or the skipped step, changed the trace, and trained again.

```text
train ──► steps to graduate per stage ──► slow stage? ──► find the hidden state or magic jump
  ▲                                                                   │
  └──────────────── retrain ◄──── change the trace ◄──────────────────┘
```

The working model is signal to noise. A token that advances the model toward the general rule is signal. A token
it has to memorize (a word of prose in a trace, a value it cannot derive from earlier lines) is noise. With enough
signal, a stage goes straight from a weak general solution to a strong one, with no memorization phase in between.

Measured changes:

| Change to the data | Effect |
|---|---|
| Carry masks (`C:`) on addition | 120k → 25k steps to converge |
| Stage 2 split into narrow substages, one difficulty axis at a time | 800k → 261k steps for the band |
| Both operand orders (`a op b` and `b op a`) in every stage | A model trained on one order scored 99.99% on it and only about 90% on the other. Both orders are now in the data |
| Stage 3.13 (multi-step fraction PEMDAS) took 92,400 steps, 25.7x the floor | Split into 4 substages |
| Audit for "ceremony" traces, whose lines are at least 80% constant | 201 stages → 25 |
| Low-endian polynomial quotients (39.11): the first answer token was the last value computed | Rewritten to stream in computation order |
| Character compares hidden inside merged BPE tokens (74.6) | Sequences spelled out one token per element |

The training loop was optimized too, so that each of those experiments ran in hours, not days. None of these
changes alter the training math:

| Fix | Measured |
|---|---|
| Answer-token weighting used a Python loop with `.nonzero()`: 48-72 GPU syncs per step, 32% of step time | Vectorized, 47x faster |
| RMSNorm checked for NaN on every forward pass of every layer | 178 GPU syncs per step removed |
| Stage-config lookup rescanned about 1,091 stages on every step | Cached, 724x faster |
| Answer-weight arithmetic | 2,634 µs → 69 µs (38x) |
| Tokenization | Batched, about 2x faster, bit-exact |
| Weighted cross-entropy materialized `[B·T, V]` fp32 logits | Chunked over rows: peak memory 3.62 → 2.45 GB, bit-exact |
| Startup generated all 42 review shards before step 1 (about 7 min); resume regenerated 1.28M problems | Lazy warm-up and lazy resume |

---

## Stage glossary

### How stage numbers work

```text
  51 . 3 . 4
  │    │   └── sub-substage: one narrow skill (e.g. "one Vieta descent step")
  │    └────── substage: a skill family inside the band
  └─────────── band: a topic, trained in order
```

- **Band.** A topic area, numbered 0 to 85. Bands train in order.
- **Substage.** One trainable unit, with its own generators, a mastery threshold and a step range. Substages
  use decimals (`2.12.3`), never letters.
- **Deprecated parent.** A substage that we split into children. For example, `2.12` became `2.12.1` to `2.12.4`.
  The parent keeps its generator so old runs still load, but schedules train the children.
- **Sibling stage.** A substage added next to an existing one to cover a new trace shape or library call, for
  example `84.17 Parity-Square Residue Asked`. Every sibling must appear in a schedule fragment, or
  `tests/curriculum/test_schedule_compose.py` fails.
- **Retired.** Band 57 is retired. Its 7 families moved into the proof bands 24 to 27. Its generators stay as
  donor code.

The full, per-substage reference, with 10 rendered samples per page, is in
[`documentation/references/stages/`](documentation/references/stages/README.md). The complete inventory is in
[`manifest.md`](documentation/references/stages/manifest.md).

### The 11 categories

| # | Category | Bands | Substages | What it trains |
|--:|---|---|--:|---|
| 1 | [Special case](documentation/references/stages/01-special-case/README.md) | 0-1 | 3 | Smoke baselines: one addition task, and the record format alone |
| 2 | [Core skills](documentation/references/stages/02-core-skills/README.md) | 2-8 | 268 | Arithmetic with carry and borrow masks, fractions, decimals, pre-algebra, algebra, first strategy bridges |
| 3 | [Geometry](documentation/references/stages/03-geometry/README.md) | 9-11 | 60 | Euclidean and circle theorems as `given:` / `goal:` / `use:` proof states |
| 4 | [Competition strategy](documentation/references/stages/04-competition-strategy/README.md) | 12-16 | 93 | AIME-style technique: Vieta, inequalities, functional equations, counting, number theory |
| 5 | [Proof machinery](documentation/references/stages/05-proof-machinery/README.md) | 17-28 | 201 | Proof-state atoms, refutation, descent and induction, geometry predicates, multi-lemma assembly |
| 6 | [Post-IMO](documentation/references/stages/06-post-imo/README.md) | 29-40 | 171 | Lean/Z3 artifacts, probability, linear algebra, logic, calculus, information theory, groups and rings |
| 7 | [Rounded closure](documentation/references/stages/07-rounded-closure/README.md) | 41-57 | 136 | Method selection and proof assembly across the competition domains |
| 8 | [Verified goal](documentation/references/stages/08-verified-goal/README.md) | 58-62 | 55 | Oracle-verified leaves, each rendered as a full derivation |
| 9 | [Expansion](documentation/references/stages/09-expansion/README.md) | 63-70 | 57 | Radian-native and non-Euclidean geometry, then optimization from vertices to dynamic programming |
| 10 | [Breadth](documentation/references/stages/10-breadth/README.md) | 71-84 | 242 | Analysis, complex methods, automata, ODEs, numerics, measure, topology, category theory |
| 11 | [IR bridge](documentation/references/stages/11-ir-bridge/README.md) | 85 | 5 | GSM8K word problems in a typed IR. Leaving the stage path for a separate natural-language run |

### All 85 bands

<details>
<summary><b>Core skills and geometry (bands 0-11)</b></summary>

| Band | Name | Substages |
|--:|---|--:|
| 0 | Two-Digit Addition | 2 |
| 1 | Format Only | 1 |
| 2 | Single-Digit to Multi-Digit Arithmetic (signs, PEMDAS) | 53 |
| 3 | Fractions | 31 |
| 4 | Decimals | 35 |
| 5 | Pre-Algebra | 36 |
| 6 | Algebra | 84 |
| 7 | Algebraic Strategy Bridge | 7 |
| 8 | Number Theory Strategy | 11 |
| 9 | Euclidean Geometry Foundations | 17 |
| 10 | Circle Geometry Strategy | 19 |
| 11 | Geometry Synthesis | 24 |

</details>

<details>
<summary><b>Competition strategy and proof machinery (bands 12-28)</b></summary>

| Band | Name | Substages |
|--:|---|--:|
| 12 | Algebraic Strategy II | 16 |
| 13 | Inequalities and Bounding | 16 |
| 14 | Functional Equations | 16 |
| 15 | Combinatorics Strategy | 20 |
| 16 | Advanced Number Theory Strategy | 25 |
| 17 | Mixed Strategy Recognition | 15 |
| 18 | Formalization Bridge | 16 |
| 19 | AIME / Competition Mixed Assembly | 18 |
| 20 | Combinatorics Strategy II | 15 |
| 21 | Geometry Synthesis II | 15 |
| 22 | Inequality and Functional Equation Proofs | 12 |
| 23 | Number Theory Theorem Families | 15 |
| 24 | ATOMS: Formal Proof-State Atoms | 24 |
| 25 | REFUTE: Contradiction and Refutation | 22 |
| 26 | DESCENT: Descent and Infinite Processes | 20 |
| 27 | GEO: Geometry Predicates | 14 |
| 28 | IMO-Style Multi-Lemma Proof Assembly | 15 |

</details>

<details>
<summary><b>Post-IMO and rounded closure (bands 29-57)</b></summary>

| Band | Name | Substages |
|--:|---|--:|
| 29 | Lean/Z3 Bridge | 10 |
| 30 | IMO-Lite Certified Proofs | 12 |
| 31 | Probability and Statistics | 15 |
| 32 | Linear Algebra I | 14 |
| 33 | Linear Algebra II | 15 |
| 34 | Boolean Algebra and Logic | 21 |
| 35 | Sets, Relations, and Discrete Structures | 13 |
| 36 | Calculus and Analysis Foundations | 13 |
| 37 | Information Theory and ML Math Bridge | 12 |
| 38 | Group Theory I | 18 |
| 39 | Rings, Fields, and Modular Algebra | 16 |
| 40 | Abstract Algebra Proof Assembly | 12 |
| 41 | Combinatorial Modeling | 6 |
| 42 | Combinatorial Counting Proofs | 6 |
| 43 | Generating Functions and Orbits | 6 |
| 44 | Inequality Method Selection | 6 |
| 45 | Inequality Equality and Smoothing | 6 |
| 46 | Functional Equation Dependency Graphs | 6 |
| 47 | Functional Equation Classification | 6 |
| 48 | Geometry Auxiliary Construction | 6 |
| 49 | Geometry Coordinate and Transform Synthesis | 6 |
| 50 | Number Theory Theorem Selection | 12 |
| 51 | Number Theory Proof Assembly | 15 |
| 52 | Real Analysis Proof Calculus | 9 |
| 53 | Probability and Statistics II | 6 |
| 54 | Linear Algebra Proofs | 10 |
| 55 | Discrete Algorithms and Invariants | 9 |
| 56 | Abstract Algebra II | 6 |
| 57 | Formal Proof Atom Bootcamp (retired) | 7 |

</details>

<details>
<summary><b>Verified goal, expansion, breadth and the IR bridge (bands 58-85)</b></summary>

| Band | Name | Substages |
|--:|---|--:|
| 58 | Verified Geometry Synthesis | 10 |
| 59 | Verified Inequalities and Extremal Algebra | 10 |
| 60 | Verified Functional Equations and Algebraic Laws | 10 |
| 61 | Verified Combinatorics and Discrete Structures | 10 |
| 62 | Mixed Verified Proof Assembly | 10 |
| 63 | Radian-Native Geometry Bridge | 7 |
| 64 | Non-Euclidean and Surface Geometry Bridge | 13 |
| 65 | Optimization Foundations | 6 |
| 66 | Convex Optimization | 6 |
| 67 | Constrained Optimization and Duality | 6 |
| 68 | Discrete and Combinatorial Optimization | 6 |
| 69 | Numerical Optimization and ML Loss Geometry | 7 |
| 70 | Dynamic and Sequential Optimization | 6 |
| 71 | Real Analysis I: Sequences and Limits | 20 |
| 72 | Real Analysis II: Functions and Topology-lite | 20 |
| 73 | Complex Methods I | 16 |
| 74 | Discrete Math and Algorithms I | 20 |
| 75 | Automata, Languages, and Boolean Structure | 16 |
| 76 | Differential Equations and Dynamical Systems Lite | 16 |
| 77 | Numerical and Approximation Methods | 15 |
| 78 | Information Theory and Statistical Learning Theory Lite | 19 |
| 79 | Mathematical Modeling and Dimensional Reasoning | 16 |
| 80 | Measure/Integration and Probability Bridge Lite | 16 |
| 81 | Topology and Geometry of Spaces Lite | 16 |
| 82 | Category and Structure-Preserving Maps Lite | 16 |
| 83 | Cross-Domain Synthesis II | 16 |
| 84 | Broad Proof and Verification Capstone | 20 |
| 85 | GSM8K IR Bridge (natural-language extraction) | 5 |

</details>

### Trace DSL vocabulary

| Keyword | Meaning |
|---|---|
| `given:` | The facts the question states, in canonical form |
| `goal:` | The quantity or proposition to produce |
| `use:` | The theorem or identity applied, with its instance (`vieta(x²−7x+12): α+β=7, αβ=12`) |
| `route:` | The named procedure the question asked for |
| `recognize:` | The proof strategy in play (`strategy=weak_induction`) |
| `gate:` | A precondition check. `✓` passes. `✗` closes a branch, deterministically, from the instance |
| `case:` / `branch:` | A case split the question discloses |
| `rw:` / `rewrite:` | One algebraic rewrite |
| `eval:` | One computation |
| `claim:` / `lemma:` | A named intermediate fact (`P0`, `IH`, `L_cases`) |
| `depends_on:` | The facts a lemma rests on |
| `verified_by:` | The oracle that certifies a lemma |
| `prove_leaf:` | A leaf of the proof tree, with the data that closes it |
| `assemble:` | Combine lemmas into the goal |
| `wit:` | A witness: the element or assignment that decides the question |
| `check:` | An independent recomputation of the result |
| `answer:` | The last trace line. It equals the `<\|A\|>` span |
| `C:` / `B:` | Carry and borrow masks, one digit per column, most significant column first. `C:` marks the carry into each column |
| `dp:` | Decimal-place bookkeeping (`dp:1+0=1 → 305.3`) |

### Other terms

| Term | Meaning |
|---|---|
| Generator | A class that draws one exact problem instance, its trace and its answer. Registered with `@GeneratorRegistry.register("name")` |
| Certification oracle | An independent checker (sympy, z3, an exact recompute) that confirms the answer without the generator's code |
| Spinner | Varies the question's wording. Never touches the trace |
| Mastery | The held-out accuracy at which a substage graduates (0.95 to 0.99, set per substage) |
| Tool record | A question plus a Python program or Lean proof, plus the tool's predicted output |
| Lane | One template family inside a substage's tool records (`log_basic`, `factor_cubes`) |
| Op lane | A lane whose program is compiled from typed operations (`op: expand(m1)`), not from a raw template |
| Dual lane | A lane that may emit either tool. The question then ends with `Use Python.` or `Use Lean.` |
| Admission | The gate a tool record passes: the program runs (or the kernel checks it), its output matches the answer, and lint rules pass |

---

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Print real training records for a substage
python scripts/trace_design/sample_stage.py 12.3 --seeds 0 1 2

# Regenerate the per-substage reference pages
PYTHONPATH=src python scripts/generate_stage_glossary.py --all --clean

# Run the tests
pytest tests/ -q

# 100-step smoke run of the trainer (no wandb)
python src/train_olympiad.py --answer-weight 10.0 --max-steps 100 --start-stage 0 --batch-size 32 --no-wandb
```

### Checkpoints

Trained checkpoints are on the Hugging Face Hub at
[`bigwolfe/mmc-checkpoints`](https://huggingface.co/bigwolfe/mmc-checkpoints), not in git:

| File | Model | Params | Trained through |
|---|---|--:|---|
| `morph_seed_d512_step_13811201.pt` | `morph_seed` d512 | 40.3M | stage 84.10, step 13,811,201 |
| `blueberry_stage3_15_4_step_952001.pt` | `blueberry` d768, 12 layers | 115.7M | stage 3.15.4, step 952,001 |

```bash
hf download bigwolfe/mmc-checkpoints morph_seed_d512_step_13811201.pt --local-dir checkpoints/
```

### Build the tool-record pool

The pool is generated data, so it is not in git. The command below builds it. Python records run locally. Lean
records need a Lean 4 + Mathlib project (see `lean/`) on a host you can `ssh` to. Set `OLYMPIAD_LEAN_HOST` to that
host, or name it `lean-host` in `~/.ssh/config`.

```bash
python -m olympiad_data.tool_records.admission admit --bands 2-84 --seeds 1-400 \
  --tools python,lean --workers 2 --lean-jobs 2 --out data/tool_pool/spec03_b2-84
```

The current pool holds 249,439 records over 2,692 lanes: 122,908 Python and 126,531 Lean. The pool pins Lean
`v4.31.0` and sympy `1.14.0`, and its `manifest.json` records the environment digests.

---

## Repository layout

| Path | Contents |
|---|---|
| `src/olympiad_data/generators/` | The generators, by domain |
| `src/olympiad_data/certification/` | Certification oracles and formal-artifact fixtures |
| `src/olympiad_data/tool_records/` | Tool-record emitter, op compiler, admission, Lean batch runner |
| `src/olympiad_data/curriculum/`, `runs/` | Stage configs, schedule composition, run orchestration |
| `src/olympiad_data/rl/` | The RL stack: rollout-graph IR, its DSL, gates, credit masks, reward routes |
| `src/olympiad_data/training/` | Teacher-forcing trainer, answer-token weighting, evaluation |
| `src/models/` | `morph_seed` (the d512 seed) and `blueberry` (a dense baseline) |
| `configs/` | Hydra configs for models, curricula, runs and evals |
| `scripts/` | Audit harnesses (`audit_*.py`), trace-design tools, data builders |
| `docs/specs/` | The design specs. Spec 03 is the tool-program compiler |
| `documentation/references/stages/` | Generated per-substage reference pages |
| `.agents/notes/` | Design decision records |

Most source folders have a `CLAUDE.md` with the rules for that folder. They are written for coding agents, but
they are the most accurate description of each module.

---

## Status and known limits

This is research code under active work. A few things to know:

- **Not every stage is clean.** Audits re-measured in 2026-07 found answer leaks in 77 stages and guessable
  answers in 97. Many are fixed. The rest are in the
  [deferred repair queue](.agents/notes/proposed/bug-fix/2026-09-26-deferred-stage-repair-queue.md). Treat
  high accuracy on a stage in that queue as uninformative.
- **The 512-token ceiling** belongs to the d512 seed, not to the curriculum. Some derivations are shortened to
  fit it.
- **Word problems are thin.** Our generators cover a small fraction of the problem shapes in GSM8K. A separate
  natural-language curriculum is planned.

## Data and licenses

- Code: MIT, see [LICENSE](LICENSE).
- Band 85 and some reference pages use problems from [GSM8K](https://github.com/openai/grade-school-math)
  (MIT, Cobbe et al., 2021). GSM8K is a shape reference for our generators, not a training corpus.
- Lean records target [Mathlib](https://github.com/leanprover-community/mathlib4) (Apache 2.0).
- The SmolLM2 runs use the [SmolLM2-135M](https://huggingface.co/HuggingFaceTB/SmolLM2-135M) tokenizer
  (Apache 2.0).
