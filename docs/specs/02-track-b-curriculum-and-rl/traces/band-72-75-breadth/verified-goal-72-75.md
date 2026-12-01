# Trace family: verified-goal breadth, bands 72, 73 and 75 (real analysis II, complex methods I, automata and logic)

Status: migrated to [STYLE.md](../STYLE.md) v3.0 (2026-11-06, W-VB72); the lint result is in §8.

Op lanes: migrated (W-VB72, Spec 03 stage building, 2026-11-06). Every lane block below states `op:` lines (STYLE §8.5; Lean ops in `ops/lean_breadth_a.py`). No lane is raw.

Spec: [Spec 03](../../../03-tool-program-compiler/). Contract: [STYLE.md](../STYLE.md). Author: W-VB72. Date: 2026-11-06. Measured at 06e6f2e, seeds 1-400, difficulty 1.0, every generator (`ignored/spec03/w-vb72/census.md`).

A **trace family** is a set of substages whose tool record has the same shape up to parameters. This file holds the 52 stages of bands 72, 73 and 75 that no family file covered: the parents 72.1-72.10, 73.1-73.8 and 75.1-75.8 (`generators/verified_goal_breadth.py`) and their siblings 72.11-72.20, 73.9-73.16 and 75.9-75.16 (`generators/verified_goal_siblings.py`, specs in `verified_goal_siblings_72_73.py` and `verified_goal_siblings_74_76.py`). Band 74 is [verified-goal-74.md](../band-74-verified-goal/verified-goal-74.md).

Result: 9 lanes are Lean records (72.12, 72.15-72.20, 73.10, 73.14); 43 are `none`. Every parent asks for nothing ([QUESTIONS-71-84.md](../QUESTIONS-71-84.md)); its sibling is the stage that asks. Of the 26 siblings, 9 are records; 17 are `none` for the reasons in their rows: the transcriber has no reading of the expression the question asks about (15, "reader gap"; 72.14 and 73.16 also state givens they never use, 75.12 also has an unasked label), four givens the question states and says are not asked (72.11), and an unasked label (73.11).

## 1. Substages covered

Every stage registers one generator with one lane of the same name. `instances` is the W-D83 key (`instances.instance_key`: the scratchpad with names renamed, plus the answer); the floor is 7, and every record lane is far above it. `modal` is the modal answer over seeds 1-400.

| id | name | generator module | answers | instances (D-83) | modal | sibling | status |
|---|---|---|---|---|---|---|---|
| 72.1 | Epsilon-Delta Witnesses | `verified_goal_breadth.py` | 16 | 392 | `delta=1/200` 46/400 = 12% | 72.11 | none |
| 72.2 | Continuity Classification | `verified_goal_breadth.py` | 3 | 105 | `removable` 144/400 = 36% | 72.12 | none |
| 72.3 | Sup/Inf and Attainment | `verified_goal_breadth.py` | 4 | 242 | `inf_att=true,sup_att=false` 115/400 = 29% | 72.13 | none |
| 72.4 | Intervals and Compactness | `verified_goal_breadth.py` | 2 | 326 | `compact` 218/400 = 55% | 72.14 | none |
| 72.5 | IVT Gates | `verified_goal_breadth.py` | 2 | 397 | `IVT_ok` 216/400 = 54% | 72.15 | none |
| 72.6 | EVT Gates | `verified_goal_breadth.py` | 144 | 347 | `min=-34,max=30` 13/400 = 3% | 72.16 | none |
| 72.7 | Uniform Continuity | `verified_goal_breadth.py` | 187 | 322 | `delta=1/160` 8/400 = 2% | 72.17 | none |
| 72.8 | Differentiable Implies Continuous | `verified_goal_breadth.py` | 3 | 91 | `continuous` 235/400 = 59% | 72.18 | none |
| 72.9 | Riemann Sums | `verified_goal_breadth.py` | 201 | 391 | `S=0` 22/400 = 6% | 72.19 | none |
| 72.10 | Analysis Assembly | `verified_goal_breadth.py` | 35 | 210 | `min=-3,max=-2` 26/400 = 6% | 72.20 | none |
| 72.11 | Linear Epsilon-Delta Witness Asked | `verified_goal_siblings_72_73.py` | 16 | 377 | `delta=1/40` 48/400 = 12% |  | none |
| 72.12 | Continuity Classification Asked | `verified_goal_siblings_72_73.py` | 3 | 96 | `jump` 157/400 = 39% |  | record | |
| 72.13 | Inf/Sup Attainment Asked | `verified_goal_siblings_72_73.py` | 4 | 242 | `inf_att=true, sup_att=false` 115/400 = 29% |  | none |
| 72.14 | Compactness Asked | `verified_goal_siblings_72_73.py` | 2 | 326 | `compact` 218/400 = 55% |  | none |
| 72.15 | IVT Bracket Asked | `verified_goal_siblings_72_73.py` | 2 | 397 | `IVT_ok` 216/400 = 54% |  | record |
| 72.16 | Extreme Value Min/Max Asked | `verified_goal_siblings_72_73.py` | 142 | 339 | `min=−34, max=30` 14/400 = 4% |  | record | |
| 72.17 | Uniform Continuity Delta Asked | `verified_goal_siblings_72_73.py` | 187 | 322 | `delta=1/160` 8/400 = 2% |  | record | |
| 72.18 | Differentiable Implies Continuous Asked (New Instance) | `verified_goal_siblings_72_73.py` | 25 | 399 | `discontinuous` 149/400 = 37% |  | record |
| 72.19 | Riemann Sum Value Asked | `verified_goal_siblings_72_73.py` | 201 | 391 | `S=0` 22/400 = 6% |  | record | |
| 72.20 | Real-Analysis Assembly Min/Max Asked | `verified_goal_siblings_72_73.py` | 34 | 162 | `min=2, max=3` 28/400 = 7% |  | record | |
| 73.1 | Complex Arithmetic | `verified_goal_breadth.py` | 375 | 400 | `w=0+0i` 3/400 = 1% | 73.9 | none |
| 73.2 | Polar and De Moivre | `verified_goal_breadth.py` | 198 | 261 | `z^4=161+240i` 7/400 = 2% | 73.10 | none |
| 73.3 | Roots of Unity | `verified_goal_breadth.py` | 8 | 159 | `side2=3` 130/400 = 32% | 73.11 | none |
| 73.4 | Plane Transformations | `verified_goal_breadth.py` | 250 | 399 | `w=1+0i` 7/400 = 2% | 73.12 | none |
| 73.5 | Circles and Lines | `verified_goal_breadth.py` | 8 | 398 | `on_circle=True` 80/400 = 20% | 73.13 | none |
| 73.6 | Conjugate Root Pairs | `verified_goal_breadth.py` | 2 | 300 | `conj_forced` 247/400 = 62% | 73.14 | none |
| 73.7 | Mobius Lite | `verified_goal_breadth.py` | 239 | 400 | `pole` 122/400 = 30% | 73.15 | none |
| 73.8 | Complex Geometry Assembly | `verified_goal_breadth.py` | 91 | 393 | `w=1-1i` 14/400 = 4% | 73.16 | none |
| 73.9 | Gaussian-Rational Expression Value Asked | `verified_goal_siblings_72_73.py` | 375 | 400 | `w=0+0i` 3/400 = 1% |  | none |
| 73.10 | De Moivre Power Asked | `verified_goal_siblings_72_73.py` | 198 | 261 | `z^4=161+240i` 7/400 = 2% |  | record | |
| 73.11 | Root-of-Unity Chord Length Asked | `verified_goal_siblings_72_73.py` | 8 | 147 | `side2=3` 130/400 = 32% |  | none |
| 73.12 | Affine Transform Value Asked | `verified_goal_siblings_72_73.py` | 250 | 399 | `w=1+0i` 7/400 = 2% |  | none |
| 73.13 | Circle/Line Membership Asked | `verified_goal_siblings_72_73.py` | 4 | 400 | `on_circle=true, on_line=true` 159/400 = 40% |  | none |
| 73.14 | Conjugate-Pair Forcing Asked (New Instance) | `verified_goal_siblings_72_73.py` | 2 | 319 | `conj_not_forced` 202/400 = 50% |  | record |
| 73.15 | Mobius Value-or-Pole Asked | `verified_goal_siblings_72_73.py` | 239 | 400 | `pole` 122/400 = 30% |  | none |
| 73.16 | Complex Assembly Transform Value Asked | `verified_goal_siblings_72_73.py` | 91 | 393 | `w=1−1i` 14/400 = 4% |  | none |
| 75.1 | DFA Simulation | `verified_goal_breadth.py` | 6 | 400 | `reject` 151/400 = 38% | 75.9 | none |
| 75.2 | NFA Subset Construction | `verified_goal_breadth.py` | 7 | 233 | `subsets=2` 131/400 = 33% | 75.10 | none |
| 75.3 | Regex to DFA Lite | `verified_goal_breadth.py` | 2 | 238 | `accept` 220/400 = 55% | 75.11 | none |
| 75.4 | Grammar Derivations | `verified_goal_breadth.py` | 4 | 73 | `derivable` 109/400 = 27% | 75.12 | none |
| 75.5 | Boolean Circuits | `verified_goal_breadth.py` | 2 | 400 | `out=0` 222/400 = 56% | 75.13 | none |
| 75.6 | CNF/SAT Tseitin-lite | `verified_goal_breadth.py` | 4 | 309 | `falsified` 134/400 = 34% | 75.14 | none |
| 75.7 | Resolution Atoms | `verified_goal_breadth.py` | 5 | 98 | `width=2` 159/400 = 40% | 75.15 | none |
| 75.8 | Automata/Logic Assembly | `verified_goal_breadth.py` | 2 | 400 | `bit=0` 208/400 = 52% | 75.16 | none |
| 75.9 | DFA Run Outcome Asked | `verified_goal_siblings_74_76.py` | 6 | 400 | `reject` 151/400 = 38% |  | none |
| 75.10 | NFA Reachable-Subset Count Asked | `verified_goal_siblings_74_76.py` | 7 | 392 | `2` 131/400 = 33% |  | none |
| 75.11 | Regex-Lite Acceptance Asked | `verified_goal_siblings_74_76.py` | 2 | 238 | `accept` 220/400 = 55% |  | none |
| 75.12 | Grammar Derivability Asked | `verified_goal_siblings_74_76.py` | 4 | 73 | `derivable` 109/400 = 27% |  | none |
| 75.13 | Boolean Circuit Output Asked | `verified_goal_siblings_74_76.py` | 2 | 400 | `0` 222/400 = 56% |  | none |
| 75.14 | CNF Verdict Asked | `verified_goal_siblings_74_76.py` | 4 | 309 | `falsified` 134/400 = 34% |  | none |
| 75.15 | Resolvent Width Asked | `verified_goal_siblings_74_76.py` | 5 | 98 | `2` 159/400 = 40% |  | none |
| 75.16 | DFA-Circuit Assembly Bit Asked | `verified_goal_siblings_74_76.py` | 2 | 400 | `0` 208/400 = 52% |  | none |

```coverage
stages: 72.1 72.2 72.3 72.4 72.5 72.6 72.7 72.8 72.9 72.10 72.11 72.12 72.13 72.14 72.15 72.16 72.17 72.18 72.19 72.20 73.1 73.2 73.3 73.4 73.5 73.6 73.7 73.8 73.9 73.10 73.11 73.12 73.13 73.14 73.15 73.16 75.1 75.2 75.3 75.4 75.5 75.6 75.7 75.8 75.9 75.10 75.11 75.12 75.13 75.14 75.15 75.16
stage | lane | tool | status | note
72.1 | verified_goal_72_1 | lean | none | the question asks for no quantity (QUESTIONS-71-84 GENERIC; 319 frames over seeds 1-400, the request words are frame text: "return the certified conclusion"); it states two parts and two eps and the answer is the linear part's delta (a hidden choice, §8 B-1); the sibling 72.11 asks it
72.2 | verified_goal_72_2 | lean | none | the continuity class is never asked (GENERIC; 0/400 questions list the three class words); 227/400 draws are 72.8's instance at the same seed; the sibling 72.12 asks it (record)
72.3 | verified_goal_72_3 | lean | none | attainment is never asked (GENERIC; 0/400 name inf_att); the sibling 72.13 states the same numbers and answer at 400/400 seeds
72.4 | verified_goal_72_4 | lean | none | compactness is never asked (GENERIC; 0/400 list compact/not_compact); the sibling 72.14 states the same numbers at 400/400 seeds
72.5 | verified_goal_72_5 | lean | none | the IVT gate is never asked (GENERIC; 0/400 list IVT_ok/IVT_na); the sibling 72.15 states the same numbers and answer at 283/400 seeds (record)
72.6 | verified_goal_72_6 | lean | none | min and max are never asked (GENERIC; 0/400 name min); the sibling 72.16 asks them (record)
72.7 | verified_goal_72_7 | lean | none | delta is never asked (GENERIC; 0/400 name delta); 186/400 draws are 72.17's instance at the same seed; the sibling 72.17 asks it (record)
72.8 | verified_goal_72_8 | lean | none | the class is never asked (GENERIC); 227/400 draws are 72.2's instance at the same seed, 91 instances, modal `continuous` 59%; the sibling 72.18 asks a new instance (record)
72.9 | verified_goal_72_9 | lean | none | the sum S is never asked (TERM; 0/400 name S); the sibling 72.19 states the same numbers and answer at 400/400 seeds (record)
72.10 | verified_goal_72_10 | lean | none | the question asks for no quantity (GENERIC; the answer is min,max of the third of three goals); the sibling 72.20 states the same numbers and answer at 198/400 seeds (record)
72.11 | verified_goal_sibling_72_11 | lean | none | every question (400/400) states a second, quadratic piece with four numbers (a, width, bound, eps) and says it is not asked; L31 needs each question number in the statement and these vary per draw, so no `wording:` line can exempt them, and a hypothesis the proof does not read prints a warning (L50); the asked delta, eps divided by the absolute slope, is 72.17's op (§8 B-3)
72.12 | verified_goal_sibling_72_12 | lean | record |
72.13 | verified_goal_sibling_72_13 | lean | none | reader gap: the half-open intervals `(a,b]` and `[a,b)` have no reading (210/400 draws, over half of the lane, so an `exclude:` line needs a ruling, L66); the bracket pair alone decides both attainment bits (400/400, §8 B-2)
72.14 | verified_goal_sibling_72_14 | lean | none | reader gap and unused data: the half-open intervals have no reading (117/400) and `with a candidate point p=2` states a number the question never uses (194/400; L31); 254/400 together, over half (L66); the bracket pair alone decides the answer (400/400, §8 B-2)
72.15 | verified_goal_sibling_72_15 | lean | record | modal `IVT_ok` 216/400 = 54% of a two-label lane (§5)
72.16 | verified_goal_sibling_72_16 | lean | record |
72.17 | verified_goal_sibling_72_17 | lean | record |
72.18 | verified_goal_sibling_72_18 | lean | record | over 512: the corner and differentiable outcomes need both one-sided derivatives, one `HasDerivAt` term per polynomial term for p and for q, and the two `Set.EqOn` pieces on `Set.Iic a` and `Set.Ici a` that carry them to f; the shortest faithful form found (251/400 draws over 512, largest 908; §2)
72.19 | verified_goal_sibling_72_19 | lean | record |
72.20 | verified_goal_sibling_72_20 | lean | record |
73.1 | verified_goal_73_1 | lean | none | the value of the closed expression is never asked (TERM/GENERIC; 391 frames); the sibling 73.9 states the same numbers and answer at 400/400 seeds
73.2 | verified_goal_73_2 | lean | none | LABEL-ONLY: `z=…, n=…` and z^n is never named (0/400); the sibling 73.10 states the same numbers and answer at 400/400 seeds (record)
73.3 | verified_goal_73_3 | lean | none | the squared chord length is never named and `d` is unexplained (GENERIC); 8 answers, modal 32%; the sibling is 73.11
73.4 | verified_goal_73_4 | lean | none | LABEL-ONLY (`w=(a)z+b, z=z0`, w never asked); at z0 = 0 the answer copies b (17/400); the sibling 73.12 states the same numbers at 400/400 seeds
73.5 | verified_goal_73_5 | lean | none | the truth value of a stated proposition, never asked (TERM/GENERIC); the sibling is 73.13
73.6 | verified_goal_73_6 | lean | none | conj_forced is never asked (GENERIC; 0/400 list the two labels); modal `conj_forced` 62%; the sibling 73.14 asks a new instance (record)
73.7 | verified_goal_73_7 | lean | none | the Mobius value is never asked (GENERIC); the sibling is 73.15
73.8 | verified_goal_73_8 | lean | none | LABEL-ONLY closed term `w=…`, never asked; the sibling is 73.16
73.9 | verified_goal_sibling_73_9 | lean | none | reader gap: the asked expression `w=(a+bi)(c+di)+(e+fi)` has no prose reading (257/400 draws give no `eN`; on the other 143/400 `conj(` is `prose-word` residue)
73.10 | verified_goal_sibling_73_10 | lean | record |
73.11 | verified_goal_sibling_73_11 | lean | none | unasked label: the question asks for the squared distance of two roots and the answer is `side2=…` (400/400; the label is not in the question, Ruling 4 of 2026-11-06); the `Using √k` hint names a root the answer cannot hold on 242/400 draws (n = 3, 4, 6); the irrational answers carry a `/1` denominator (73/400, §8 B-4)
73.12 | verified_goal_sibling_73_12 | lean | none | reader gap: `w=(a+bi)z+(c+di)` has no prose reading (400/400; only `z=` is read); at z = 0 the answer copies the constant term (17/400)
73.13 | verified_goal_sibling_73_13 | lean | none | reader gap: the modulus relation and `Re((u)z)=k` have no reading (400/400; only `z=` is read)
73.14 | verified_goal_sibling_73_14 | lean | record | modal `conj_not_forced` 202/400 = 50.5% of a two-label lane (§5)
73.15 | verified_goal_sibling_73_15 | lean | none | reader gap: the Mobius expression `w=((a)z+(b))/((c)z+(d))` has no reading (400/400; only `z=` is read)
73.16 | verified_goal_sibling_73_16 | lean | none | reader gap and unused data: the asked expression has no reading (400/400) and a sentence about two roots of unity states data the question never uses (400/400, §8 B-5)
75.1 | verified_goal_75_1 | lean | none | the run outcome is never asked (GENERIC); the sibling is 75.9
75.2 | verified_goal_75_2 | lean | none | the subset count is never asked (GENERIC), with a hidden convention (the empty subset counts); the sibling is 75.10
75.3 | verified_goal_75_3 | lean | none | acceptance is never asked (GENERIC); the sibling 75.11 states the same numbers and answer at 400/400 seeds
75.4 | verified_goal_75_4 | lean | none | derivability is never asked and the reason taxonomy is hidden (GENERIC); 73 instances; the sibling is 75.12
75.5 | verified_goal_75_5 | lean | none | the output bit is never asked (GENERIC); modal 56%; the sibling is 75.13
75.6 | verified_goal_75_6 | lean | none | the verdict is never asked (GENERIC); 400/400 draws are 75.14's instance at the same seed
75.7 | verified_goal_75_7 | lean | none | MISLEADING: the question says resolve (asks for the resolvent) and the answer is its width; the sibling is 75.15
75.8 | verified_goal_75_8 | lean | none | the final bit is never asked (GENERIC); modal 52%; the sibling is 75.16
75.9 | verified_goal_sibling_75_9 | lean | none | reader gap: the transition table `delta=q0.a>q0;…` and `word=` have no structure reading (400/400); the frame `accept=none` decides reject or stuck without a run (91/400, §8 B-6)
75.10 | verified_goal_sibling_75_10 | lean | none | reader gap: the table `nfa=0.a>2;…` has no structure reading (400/400)
75.11 | verified_goal_sibling_75_11 | lean | none | reader gap: the language is one of 11 prose descriptions and `w=abb` has no reading (400/400)
75.12 | verified_goal_sibling_75_12 | lean | none | reader gap (`w=aaaa` has no reading, 400/400); the answer prefix `reject` is not named by the question (291/400, Ruling 4); 73 instances
75.13 | verified_goal_sibling_75_13 | lean | none | reader gap: the gate list `AND(z,y);NAND(#0,x);…` has no reading (400/400)
75.14 | verified_goal_sibling_75_14 | lean | none | reader gap: the clause list (literals joined by a bar, clauses by `;`) has no reading (400/400); 400/400 draws are 75.6's instance at the same seed
75.15 | verified_goal_sibling_75_15 | lean | none | reader gap: the clauses `C1=…`, `C2=…` (literals joined by a bar) have no reading (400/400)
75.16 | verified_goal_sibling_75_16 | lean | none | reader gap: the DFA table and the gate list have no reading (400/400)
```

Counts: 52 rows; 9 `record`, 43 `none`.

## 2. Tool

Bands 72, 73 and 75 are in bands 31-84, so STYLE §6.1 decides per lane by the Lean probe. The nine asked lanes pass it, so all nine are Lean. Probe: 105 records of the nine lanes with the theorems checked beside them, on the 3070 (`scripts/trace_design/lean_check.sh`): the first draw of every (question shape, answer shape) pair with at most 10 per lane, the six first `differentiable` draws of 72.18, three 72.17 slope shapes, three 72.18 draws with constant pieces and every record below (`ignored/spec03/w-vb72/run/lean/p10`); 105/105 exit 0 on the final code (kernel times per file in `run/lean/p10/*.out`, 3.5-10.5 s over the earlier runs). An earlier sample missed the constant polynomials (`p(x)=3`, `f(x)=1`), which the lint's own 352-draw kernel sample found (§6). The AFTER admission then checked every admitted body (§5).

Band 75 has no asked lane with a reading: the transcriber reads no transition table, gate list, clause list or word, so a Python lane has the same gap (STYLE §6.1 takes the tool only after a reading exists). Reader extensions are W-READ's area, not this file's (§7).

Each op computes the answer from the question and refuses a guess that names another value (`value_disagrees`) or another outcome (`verdict_disagrees`), and refuses a draw that is not an instance of its statement (`op_arg_type`). Every check is falsified once in `ignored/spec03/w-vb72/run/falsify.md`. Tests: `tests/tool_records/ops/test_lean_breadth_a_ops.py` (an oracle by another route on every draw of seeds 1-400: sympy on the generator's `cert_payload`, never the question).

## 3. Tool records

Each lane block is the whole contract of its lane (STYLE §8.4, §8.5). Every record below is the block's fill for its question and guess, rendered by `make_record.py --family` and checked byte for byte by L83. The records kept are seeds 1-3 of every lane, the first draw of every outcome that seeds 1-3 do not show, and the largest record of the lane over seeds 1-400.

### 72.12 Continuity Classification Asked

The three one-sided data the question writes are the hypotheses: `Filter.Tendsto f (nhdsWithin a (Set.Iio a)) (nhds l⁻)` and the same on `Set.Ioi a`; `f a = v` is the premise of each class. The statements and proofs are 52.4 `continuity_class`'s (`lean_closure_c._CONTINUITY_PROOFS`), at the question's point `a` and over rational limits (66/400 draws write fractions, which 52.4's integer `nN` op cannot read). Each other class is refuted at the step function with these limits at 0. Modal `jump` 157/400 = 39%; 96 instances.

Largest admitted record of seeds 1-400: seed 3, 327 tokens. Records: seeds 1, 2, 3.

```lane
stage: 72.12
lane: verified_goal_sibling_72_12
tool: lean
kind: verdict
type: continuous => label
type: removable => label
type: jump => label
op: point_continuity_class(e1, e2, e3)
```

```record
stage: 72.12
lane: verified_goal_sibling_72_12
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 292
---
A function has lim_(x→a⁻)f=-1, lim_(x→a⁺)f=0, and f(a)=-1. Classify a as continuous, a removable discontinuity, or a jump discontinuity. Answer continuous, removable, or jump.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (a : ℝ) (h1 : Filter.Tendsto f (nhdsWithin a (Set.Iio a)) (nhds (-1))) (h2 : Filter.Tendsto f (nhdsWithin a (Set.Ioi a)) (nhds 0)) : f a = -1 → ¬ ∃ L : ℝ, Filter.Tendsto f (nhdsWithin a {a}ᶜ) (nhds L) := by
  rintro _ ⟨L, h3⟩
  rw [← nhdsLT_sup_nhdsGT, Filter.tendsto_sup] at h3
  have h4 := tendsto_nhds_unique h3.1 h1
  have h5 := tendsto_nhds_unique h3.2 h2
  linarith
<|/tool|>
<|A|>jump<|/A|><|endoftext|>
```
```record
stage: 72.12
lane: verified_goal_sibling_72_12
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 216
---
A function has lim_(x→a⁻)f=-4, lim_(x→a⁺)f=-4, and f(a)=-4. Classify a as continuous, a removable discontinuity, or a jump discontinuity. Answer continuous, removable, or jump.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (a : ℝ) (h1 : Filter.Tendsto f (nhdsWithin a (Set.Iio a)) (nhds (-4))) (h2 : Filter.Tendsto f (nhdsWithin a (Set.Ioi a)) (nhds (-4))) : f a = -4 → ContinuousAt f a := by
  intro h3
  rw [continuousAt_iff_continuous_left'_right', ContinuousWithinAt, ContinuousWithinAt, h3]
  exact ⟨h1, h2⟩
<|/tool|>
<|A|>continuous<|/A|><|endoftext|>
```
```record
stage: 72.12
lane: verified_goal_sibling_72_12
seed: 3
source: sampler
tool: lean
kind: verdict
tokens: 327
---
A function has lim_(x→a⁻)f=-1/2, lim_(x→a⁺)f=-1/2, and f(a)=-3/2. Classify a as continuous, a removable discontinuity, or a jump discontinuity. Answer continuous, removable, or jump.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (a : ℝ) (h1 : Filter.Tendsto f (nhdsWithin a (Set.Iio a)) (nhds (-1 / 2))) (h2 : Filter.Tendsto f (nhdsWithin a (Set.Ioi a)) (nhds (-1 / 2))) : f a = -3 / 2 → Filter.Tendsto f (nhdsWithin a {a}ᶜ) (nhds (-1 / 2)) ∧ ¬ ContinuousAt f a := by
  intro h3
  refine ⟨?_, fun h4 => ?_⟩
  · rw [← nhdsLT_sup_nhdsGT]
    exact h1.sup h2
  · have h5 := tendsto_nhds_unique (h4.tendsto.mono_left nhdsWithin_le_nhds) h1
    rw [h3] at h5
    norm_num at h5
<|/tool|>
<|A|>removable<|/A|><|endoftext|>
```

### 72.15 IVT Bracket Asked

`IVT_ok` states that t lies between f(a) and f(b) and the solution the theorem gives (`intermediate_value_uIcc`, continuity by `fun_prop`); `IVT_na` states `t ∉ Set.uIcc (f a) (f b)`, the failed hypothesis. The question writes f with one, two or three terms, so the numbers of [a, b] are found by the term count of f (three `op:` lines); the op also checks that its two numbers lie between f's text and the head `f(x)=t`. 4 `IVT_na` draws have a real solution in [a, b] that the theorem does not guarantee; the statement says what the question asks (the guarantee), so they are right. Modal `IVT_ok` 216/400 = 54%.

Largest admitted record of seeds 1-400: seed 217, 289 tokens. Records: seeds 1, 2, 3, 217.

```lane
stage: 72.15
lane: verified_goal_sibling_72_15
tool: lean
kind: verdict
type: IVT_ok => label
type: IVT_na => label
op: search('f\\(x\\)=[^+]*\\. On \\[', q) => ivt_guarantee(e1, e2, n2, n3)
op: search('f\\(x\\)=[^+]*\\+[^+]*\\. On \\[', q) => ivt_guarantee(e1, e2, n3, n4)
op: search('f\\(x\\)=[^+]*\\+[^+]*\\+[^+]*\\. On \\[', q) => ivt_guarantee(e1, e2, n4, n5)
```

```record
stage: 72.15
lane: verified_goal_sibling_72_15
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 269
---
Let f(x)=1+3x. On [-3,0], decide whether the Intermediate Value Theorem guarantees a solution of f(x)=-1. Answer IVT_ok or IVT_na.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 1 + 3 * x) : (-1 : ℝ) ∈ Set.uIcc (f (-3)) (f 0) ∧ ∃ x ∈ Set.Icc (-3) 0, f x = -1 := by
  have h2 : (-1 : ℝ) ∈ Set.uIcc (f (-3)) (f 0) := by
    norm_num [h1, Set.mem_uIcc]
  obtain ⟨x, h3, h4⟩ := intermediate_value_uIcc (by rw [h1]; fun_prop) h2
  exact ⟨h2, x, by rwa [Set.uIcc_of_le (by norm_num)] at h3, h4⟩
<|/tool|>
<|A|>IVT_ok<|/A|><|endoftext|>
```
```record
stage: 72.15
lane: verified_goal_sibling_72_15
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 143
---
Let f(x)=−3+(−3)x. On [-1,1], decide whether the Intermediate Value Theorem guarantees a solution of f(x)=3. Answer IVT_ok or IVT_na.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => -3 + -3 * x) : (3 : ℝ) ∉ Set.uIcc (f (-1)) (f 1) := by
  norm_num [h1, Set.mem_uIcc]
<|/tool|>
<|A|>IVT_na<|/A|><|endoftext|>
```
```record
stage: 72.15
lane: verified_goal_sibling_72_15
seed: 3
source: sampler
tool: lean
kind: verdict
tokens: 140
---
Let f(x)=1+1x. On [-2,1], decide whether the Intermediate Value Theorem guarantees a solution of f(x)=4. Answer IVT_ok or IVT_na.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 1 + 1 * x) : (4 : ℝ) ∉ Set.uIcc (f (-2)) (f 1) := by
  norm_num [h1, Set.mem_uIcc]
<|/tool|>
<|A|>IVT_na<|/A|><|endoftext|>
```
```record
stage: 72.15
lane: verified_goal_sibling_72_15
seed: 217
source: sampler
tool: lean
kind: verdict
tokens: 289
---
Let f(x)=−2+(−2)x+(−1)x². On [2,4], decide whether the Intermediate Value Theorem guarantees a solution of f(x)=-22. Answer IVT_ok or IVT_na.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => -2 + -2 * x + -1 * x ^ 2) : (-22 : ℝ) ∈ Set.uIcc (f 2) (f 4) ∧ ∃ x ∈ Set.Icc 2 4, f x = -22 := by
  have h2 : (-22 : ℝ) ∈ Set.uIcc (f 2) (f 4) := by
    norm_num [h1, Set.mem_uIcc]
  obtain ⟨x, h3, h4⟩ := intermediate_value_uIcc (by rw [h1]; fun_prop) h2
  exact ⟨h2, x, by rwa [Set.uIcc_of_le (by norm_num)] at h3, h4⟩
<|/tool|>
<|A|>IVT_ok<|/A|><|endoftext|>
```

### 72.16 Extreme Value Min/Max Asked

STYLE §5.6's extremum form `IsLeast (f '' D) min ∧ IsGreatest (f '' D) max`, with f and D bound because each is used twice. Each bound is one `nlinarith` call over the products of a certificate the op solves exactly: f − min and max − f as a non-negative combination of a constant and products of (x − a), (b − x) and (x − z)², z an interior zero or the vertex of a quadratic cofactor (`−x³ + 3x + 18 = (3 − x)((x + 3/2)² + 15/4)` needs the vertex). Every draw of seeds 1-400 has a certificate. Cubic 215/400, quadratic 185/400; modal 14/400 = 4%.

Largest admitted record of seeds 1-400: seed 89, 405 tokens. Records: seeds 1, 2, 3, 89.

```lane
stage: 72.16
lane: verified_goal_sibling_72_16
tool: lean
kind: value
type: record
read: min=$0, max=$1 => ($0, $1)
hole-type: ℝ ; ℝ
op: poly_extrema_icc(e1)
```

```record
stage: 72.16
lane: verified_goal_sibling_72_16
seed: 1
source: sampler
tool: lean
kind: value
tokens: 326
---
Let f(x)=−3+(−3)x+1x³ on [-2,2]. Find min f and max f.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => -3 + -3 * x + 1 * x ^ 3) (D : Set ℝ) (h2 : D = Set.Icc (-2) 2) : IsLeast (f '' D) (-5) ∧ IsGreatest (f '' D) (-1) := by
  subst h1 h2
  refine ⟨⟨⟨-2, by norm_num, by norm_num⟩, ?_⟩, ⟨-1, by norm_num, by norm_num⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith [mul_nonneg (sq_nonneg (x - 1)) (sub_nonneg.2 h3)]
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith [mul_nonneg (sq_nonneg (x + 1)) (sub_nonneg.2 h4)]
<|/tool|>
<|A|>min=−5, max=−1<|/A|><|endoftext|>
```
```record
stage: 72.16
lane: verified_goal_sibling_72_16
seed: 2
source: sampler
tool: lean
kind: value
tokens: 320
---
Let f(x)=−1+(−8)x+(−2)x² on [-3,1]. Find min f and max f.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => -1 + -8 * x + -2 * x ^ 2) (D : Set ℝ) (h2 : D = Set.Icc (-3) 1) : IsLeast (f '' D) (-11) ∧ IsGreatest (f '' D) 7 := by
  subst h1 h2
  refine ⟨⟨⟨1, by norm_num, by norm_num⟩, ?_⟩, ⟨-2, by norm_num, by norm_num⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith [sub_nonneg.2 h4, mul_nonneg (sub_nonneg.2 h3) (sub_nonneg.2 h4)]
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith [sq_nonneg (x + 2)]
<|/tool|>
<|A|>min=−11, max=7<|/A|><|endoftext|>
```
```record
stage: 72.16
lane: verified_goal_sibling_72_16
seed: 3
source: sampler
tool: lean
kind: value
tokens: 336
---
Let f(x)=1+(−3)x+1x³ on [-2,3]. Find min f and max f.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 1 + -3 * x + 1 * x ^ 3) (D : Set ℝ) (h2 : D = Set.Icc (-2) 3) : IsLeast (f '' D) (-1) ∧ IsGreatest (f '' D) 19 := by
  subst h1 h2
  refine ⟨⟨⟨-2, by norm_num, by norm_num⟩, ?_⟩, ⟨3, by norm_num, by norm_num⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith [mul_nonneg (sq_nonneg (x - 1)) (sub_nonneg.2 h3)]
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith [sub_nonneg.2 h4, mul_nonneg (sq_nonneg (x + 3 / 2)) (sub_nonneg.2 h4)]
<|/tool|>
<|A|>min=−1, max=19<|/A|><|endoftext|>
```
```record
stage: 72.16
lane: verified_goal_sibling_72_16
seed: 89
source: sampler
tool: lean
kind: value
tokens: 405
---
Let f(x)=−1+12x+(−1)x³ on [-2,2]. Find min f and max f.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => -1 + 12 * x + -1 * x ^ 3) (D : Set ℝ) (h2 : D = Set.Icc (-2) 2) : IsLeast (f '' D) (-17) ∧ IsGreatest (f '' D) 15 := by
  subst h1 h2
  refine ⟨⟨⟨-2, by norm_num, by norm_num⟩, ?_⟩, ⟨2, by norm_num, by norm_num⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith [mul_nonneg (sub_nonneg.2 h3) (sub_nonneg.2 h3), mul_nonneg (mul_nonneg (sub_nonneg.2 h3) (sub_nonneg.2 h3)) (sub_nonneg.2 h4)]
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith [mul_nonneg (sub_nonneg.2 h4) (sub_nonneg.2 h4), mul_nonneg (mul_nonneg (sub_nonneg.2 h3) (sub_nonneg.2 h4)) (sub_nonneg.2 h4)]
<|/tool|>
<|A|>min=−17, max=15<|/A|><|endoftext|>
```

### 72.17 Uniform Continuity Delta Asked

The uniform δ of a Lipschitz equality: for every f with `|f x − f y| = |m| * |x − y|`, the greatest δ that forces `|f x − f y| < ε` at every point is ε/|m| (`IsGreatest`, the uniform form of 52.3 `linear_delta_or_any`); a larger δ fails at x = ε/|m|, y = 0. The `u` theorem pins the value at the witness `fun z => m * z`. The slope is a fraction on 198/400 draws, so ε's numbers are n2, n3 or n3, n4 (two `op:` lines). Modal 8/400 = 2%.

Largest admitted record of seeds 1-400: seed 252, 399 tokens. Records: seeds 1, 2, 3, 252.

```lane
stage: 72.17
lane: verified_goal_sibling_72_17
tool: lean
kind: value
type: rational
read: delta=$0 => $0
hole-type: ℝ
op: search('m=-?\\d+\\. ', q) => uniform_lipschitz_delta(e1, n2, n3)
op: search('m=-?\\d+/\\d+\\. ', q) => uniform_lipschitz_delta(e1, n3, n4)
```

```record
stage: 72.17
lane: verified_goal_sibling_72_17
seed: 1
source: sampler
tool: lean
kind: value
tokens: 367
---
A function satisfies |f(x)-f(y)|=|m||x-y| for every x,y, with slope m=7. For eps=3/20, find the largest delta>0, usable at every point, such that |x-y|<delta guarantees |f(x)-f(y)|<eps.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : ∀ x y : ℝ, |f x - f y| = |7| * |x - y|) : IsGreatest {delta : ℝ | 0 < delta ∧ ∀ x y : ℝ, |x - y| < delta → |f x - f y| < 3 / 20} (3 / 140) := by
  refine ⟨⟨by norm_num, fun (x y : ℝ) h2 => ?_⟩, fun (delta : ℝ) h2 => ?_⟩
  · rw [h1, show |(7 : ℝ)| = 7 by norm_num]
    linarith
  · refine not_lt.1 fun h3 => ?_
    have h4 := h2.2 (3 / 140) 0 (by rw [sub_zero, abs_of_pos (by norm_num)]; exact h3)
    rw [h1, show |(7 : ℝ)| = 7 by norm_num] at h4
    norm_num at h4
<|/tool|>
<|A|>delta=3/140<|/A|><|endoftext|>
```
```record
stage: 72.17
lane: verified_goal_sibling_72_17
seed: 2
source: sampler
tool: lean
kind: value
tokens: 368
---
A function satisfies |f(x)-f(y)|=|m||x-y| for every x,y, with slope m=-4. For eps=1/64, find the largest delta>0, usable at every point, such that |x-y|<delta guarantees |f(x)-f(y)|<eps.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : ∀ x y : ℝ, |f x - f y| = |-4| * |x - y|) : IsGreatest {delta : ℝ | 0 < delta ∧ ∀ x y : ℝ, |x - y| < delta → |f x - f y| < 1 / 64} (1 / 256) := by
  refine ⟨⟨by norm_num, fun (x y : ℝ) h2 => ?_⟩, fun (delta : ℝ) h2 => ?_⟩
  · rw [h1, show |(-4 : ℝ)| = 4 by norm_num]
    linarith
  · refine not_lt.1 fun h3 => ?_
    have h4 := h2.2 (1 / 256) 0 (by rw [sub_zero, abs_of_pos (by norm_num)]; exact h3)
    rw [h1, show |(-4 : ℝ)| = 4 by norm_num] at h4
    norm_num at h4
<|/tool|>
<|A|>delta=1/256<|/A|><|endoftext|>
```
```record
stage: 72.17
lane: verified_goal_sibling_72_17
seed: 3
source: sampler
tool: lean
kind: value
tokens: 374
---
A function satisfies |f(x)-f(y)|=|m||x-y| for every x,y, with slope m=-10. For eps=3/20, find the largest delta>0, usable at every point, such that |x-y|<delta guarantees |f(x)-f(y)|<eps.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : ∀ x y : ℝ, |f x - f y| = |-10| * |x - y|) : IsGreatest {delta : ℝ | 0 < delta ∧ ∀ x y : ℝ, |x - y| < delta → |f x - f y| < 3 / 20} (3 / 200) := by
  refine ⟨⟨by norm_num, fun (x y : ℝ) h2 => ?_⟩, fun (delta : ℝ) h2 => ?_⟩
  · rw [h1, show |(-10 : ℝ)| = 10 by norm_num]
    linarith
  · refine not_lt.1 fun h3 => ?_
    have h4 := h2.2 (3 / 200) 0 (by rw [sub_zero, abs_of_pos (by norm_num)]; exact h3)
    rw [h1, show |(-10 : ℝ)| = 10 by norm_num] at h4
    norm_num at h4
<|/tool|>
<|A|>delta=3/200<|/A|><|endoftext|>
```
```record
stage: 72.17
lane: verified_goal_sibling_72_17
seed: 252
source: sampler
tool: lean
kind: value
tokens: 399
---
A function satisfies |f(x)-f(y)|=|m||x-y| for every x,y, with slope m=-23/2. For eps=1/100, find the largest delta>0, usable at every point, such that |x-y|<delta guarantees |f(x)-f(y)|<eps.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : ∀ x y : ℝ, |f x - f y| = |-23 / 2| * |x - y|) : IsGreatest {delta : ℝ | 0 < delta ∧ ∀ x y : ℝ, |x - y| < delta → |f x - f y| < 1 / 100} (1 / 1150) := by
  refine ⟨⟨by norm_num, fun (x y : ℝ) h2 => ?_⟩, fun (delta : ℝ) h2 => ?_⟩
  · rw [h1, show |(-23 / 2 : ℝ)| = (23 / 2) by norm_num]
    linarith
  · refine not_lt.1 fun h3 => ?_
    have h4 := h2.2 (1 / 1150) 0 (by rw [sub_zero, abs_of_pos (by norm_num)]; exact h3)
    rw [h1, show |(-23 / 2 : ℝ)| = (23 / 2) by norm_num] at h4
    norm_num at h4
<|/tool|>
<|A|>delta=1/1,150<|/A|><|endoftext|>
```

### 72.18 Differentiable Implies Continuous Asked (New Instance)

f is the question's piecewise function, written as one `if` in place in all three outcomes (twice in `continuous_not_differentiable`), so the three statements have one binder shape and part at their first mathematical token (`¬`, `ContinuousAt`, `HasDerivAt`), where the answer weight lands; each proof names it with `set f : ℝ → ℝ := … with h1`. `discontinuous` states `¬ ContinuousAt f a` (the left limit is p(a), `tendsto_nhds_unique`); `continuous_not_differentiable` states continuity (the two one-sided pieces over `Set.Iic_union_Ici`) and refutes differentiability by the uniqueness of the one-sided derivatives (`uniqueDiffWithinAt_Iic`); `differentiable, f′(a)=$0` states `HasDerivAt f d a` (`HasDerivWithinAt.union`). Each one-sided derivative is a `HasDerivAt` chain built term by term from the question's polynomial (`hasDerivAt_id'`, `hasDerivAt_pow`, `const_mul`, `const_add`, `add`). Modal `discontinuous` 149/400 = 37%; 399 instances.

Largest admitted record of seeds 1-400: seed 88, 908 tokens. Records: seeds 1, 2, 3, 5, 7, 88.

```lane
stage: 72.18
lane: verified_goal_sibling_72_18
tool: lean
kind: value verdict
type: rational
hole-type: ℝ
type: discontinuous => label
type: continuous_not_differentiable => label
type: differentiable, f′(a)=$0 => pattern
op: piecewise_diff_class(e2, e3, e4)
```

```record
stage: 72.18
lane: verified_goal_sibling_72_18
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 402
---
f=p on x<a and f=q on x≥a, with p(x)=−1+(−3)x, q(x)=4+(−2)x, a=−2. Decide whether f is differentiable at a: compare p(a) with q(a), then p′(a) with q′(a). Answer discontinuous, continuous_not_differentiable, or differentiable with f′(a).
<|tool|>lean
import Mathlib
theorem t : ¬ ContinuousAt (fun x : ℝ => if x < -2 then -1 + -3 * x else 4 + -2 * x) (-2) := by
  set f : ℝ → ℝ := fun x : ℝ => if x < -2 then -1 + -3 * x else 4 + -2 * x with h1
  intro h2
  have h3 : Filter.Tendsto f (nhdsWithin (-2) (Set.Iio (-2))) (nhds ((fun x : ℝ => -1 + -3 * x) (-2))) := by
    refine (((by fun_prop : Continuous fun x : ℝ => -1 + -3 * x).tendsto (-2)).mono_left nhdsWithin_le_nhds).congr' ?_
    exact eventually_nhdsWithin_of_forall fun (x : ℝ) h4 => by simp [h1, Set.mem_Iio.1 h4]
  have h4 := tendsto_nhds_unique h3 (h2.tendsto.mono_left nhdsWithin_le_nhds)
  norm_num [h1] at h4
<|/tool|>
<|A|>discontinuous<|/A|><|endoftext|>
```
```record
stage: 72.18
lane: verified_goal_sibling_72_18
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 449
---
f=p on x<a and f=q on x≥a, with p(x)=−3+(−1)x+3x², q(x)=−1x+3x², a=−2. Decide whether f is differentiable at a: compare p(a) with q(a), then p′(a) with q′(a). Answer discontinuous, continuous_not_differentiable, or differentiable with f′(a).
<|tool|>lean
import Mathlib
theorem t : ¬ ContinuousAt (fun x : ℝ => if x < -2 then -3 + -1 * x + 3 * x ^ 2 else -1 * x + 3 * x ^ 2) (-2) := by
  set f : ℝ → ℝ := fun x : ℝ => if x < -2 then -3 + -1 * x + 3 * x ^ 2 else -1 * x + 3 * x ^ 2 with h1
  intro h2
  have h3 : Filter.Tendsto f (nhdsWithin (-2) (Set.Iio (-2))) (nhds ((fun x : ℝ => -3 + -1 * x + 3 * x ^ 2) (-2))) := by
    refine (((by fun_prop : Continuous fun x : ℝ => -3 + -1 * x + 3 * x ^ 2).tendsto (-2)).mono_left nhdsWithin_le_nhds).congr' ?_
    exact eventually_nhdsWithin_of_forall fun (x : ℝ) h4 => by simp [h1, Set.mem_Iio.1 h4]
  have h4 := tendsto_nhds_unique h3 (h2.tendsto.mono_left nhdsWithin_le_nhds)
  norm_num [h1] at h4
<|/tool|>
<|A|>discontinuous<|/A|><|endoftext|>
```
```record
stage: 72.18
lane: verified_goal_sibling_72_18
seed: 3
source: sampler
tool: lean
kind: verdict
tokens: 423
---
f=p on x<a and f=q on x≥a, with p(x)=−1+1x, q(x)=−5+(−8)x+(−3)x², a=−1. Decide whether f is differentiable at a: compare p(a) with q(a), then p′(a) with q′(a). Answer discontinuous, continuous_not_differentiable, or differentiable with f′(a).
<|tool|>lean
import Mathlib
theorem t : ¬ ContinuousAt (fun x : ℝ => if x < -1 then -1 + 1 * x else -5 + -8 * x + -3 * x ^ 2) (-1) := by
  set f : ℝ → ℝ := fun x : ℝ => if x < -1 then -1 + 1 * x else -5 + -8 * x + -3 * x ^ 2 with h1
  intro h2
  have h3 : Filter.Tendsto f (nhdsWithin (-1) (Set.Iio (-1))) (nhds ((fun x : ℝ => -1 + 1 * x) (-1))) := by
    refine (((by fun_prop : Continuous fun x : ℝ => -1 + 1 * x).tendsto (-1)).mono_left nhdsWithin_le_nhds).congr' ?_
    exact eventually_nhdsWithin_of_forall fun (x : ℝ) h4 => by simp [h1, Set.mem_Iio.1 h4]
  have h4 := tendsto_nhds_unique h3 (h2.tendsto.mono_left nhdsWithin_le_nhds)
  norm_num [h1] at h4
<|/tool|>
<|A|>discontinuous<|/A|><|endoftext|>
```
```record
stage: 72.18
lane: verified_goal_sibling_72_18
seed: 5
source: sampler
tool: lean
kind: value
tokens: 690
---
f=p on x<a and f=q on x≥a, with p(x)=2+(−1)x+3x², q(x)=1+1x+2x², a=1. Decide whether f is differentiable at a: compare p(a) with q(a), then p′(a) with q′(a). Answer discontinuous, continuous_not_differentiable, or differentiable with f′(a).
<|tool|>lean
import Mathlib
theorem t : HasDerivAt (fun x : ℝ => if x < 1 then 2 + -1 * x + 3 * x ^ 2 else 1 + 1 * x + 2 * x ^ 2) 5 1 := by
  set f : ℝ → ℝ := fun x : ℝ => if x < 1 then 2 + -1 * x + 3 * x ^ 2 else 1 + 1 * x + 2 * x ^ 2 with h1
  have h2 : HasDerivAt (fun x : ℝ => 2 + -1 * x + 3 * x ^ 2) 5 1 :=
    (((hasDerivAt_id' 1).const_mul (-1)).const_add 2).add ((hasDerivAt_pow 2 1).const_mul 3) |>.congr_deriv (by norm_num)
  have h3 : HasDerivAt (fun x : ℝ => 1 + 1 * x + 2 * x ^ 2) 5 1 :=
    (((hasDerivAt_id' 1).const_mul 1).const_add 1).add ((hasDerivAt_pow 2 1).const_mul 2) |>.congr_deriv (by norm_num)
  have h4 : Set.EqOn f (fun x : ℝ => 2 + -1 * x + 3 * x ^ 2) (Set.Iic 1) := by
    intro x h5
    rcases (Set.mem_Iic.1 h5).lt_or_eq with h6 | h6
    · simp [h1, h6]
    · subst h6
      norm_num [h1]
  have h5 : Set.EqOn f (fun x : ℝ => 1 + 1 * x + 2 * x ^ 2) (Set.Ici 1) := by
    intro x h6
    simp [h1, not_lt.2 (Set.mem_Ici.1 h6)]
  rw [← hasDerivWithinAt_univ, ← Set.Iic_union_Ici]
  exact (h2.hasDerivWithinAt.congr h4 (h4 Set.self_mem_Iic)).union (h3.hasDerivWithinAt.congr h5 (h5 Set.self_mem_Ici))
<|/tool|>
<|A|>differentiable, f′(a)=5<|/A|><|endoftext|>
```
```record
stage: 72.18
lane: verified_goal_sibling_72_18
seed: 7
source: sampler
tool: lean
kind: verdict
tokens: 907
---
f=p on x<a and f=q on x≥a, with p(x)=−1+1x+(−3)x², q(x)=7+7x+(−2)x², a=−2. Decide whether f is differentiable at a: compare p(a) with q(a), then p′(a) with q′(a). Answer discontinuous, continuous_not_differentiable, or differentiable with f′(a).
<|tool|>lean
import Mathlib
theorem t : ContinuousAt (fun x : ℝ => if x < -2 then -1 + 1 * x + -3 * x ^ 2 else 7 + 7 * x + -2 * x ^ 2) (-2) ∧ ¬ DifferentiableAt ℝ (fun x : ℝ => if x < -2 then -1 + 1 * x + -3 * x ^ 2 else 7 + 7 * x + -2 * x ^ 2) (-2) := by
  set f : ℝ → ℝ := fun x : ℝ => if x < -2 then -1 + 1 * x + -3 * x ^ 2 else 7 + 7 * x + -2 * x ^ 2 with h1
  have h2 : HasDerivAt (fun x : ℝ => -1 + 1 * x + -3 * x ^ 2) 13 (-2) :=
    (((hasDerivAt_id' (-2)).const_mul 1).const_add (-1)).add ((hasDerivAt_pow 2 (-2)).const_mul (-3)) |>.congr_deriv (by norm_num)
  have h3 : HasDerivAt (fun x : ℝ => 7 + 7 * x + -2 * x ^ 2) 15 (-2) :=
    (((hasDerivAt_id' (-2)).const_mul 7).const_add 7).add ((hasDerivAt_pow 2 (-2)).const_mul (-2)) |>.congr_deriv (by norm_num)
  have h4 : Set.EqOn f (fun x : ℝ => -1 + 1 * x + -3 * x ^ 2) (Set.Iic (-2)) := by
    intro x h5
    rcases (Set.mem_Iic.1 h5).lt_or_eq with h6 | h6
    · simp [h1, h6]
    · subst h6
      norm_num [h1]
  have h5 : Set.EqOn f (fun x : ℝ => 7 + 7 * x + -2 * x ^ 2) (Set.Ici (-2)) := by
    intro x h6
    simp [h1, not_lt.2 (Set.mem_Ici.1 h6)]
  refine ⟨?_, fun h6 => ?_⟩
  · rw [← continuousWithinAt_univ, ← Set.Iic_union_Ici]
    exact (h2.continuousAt.continuousWithinAt.congr h4 (h4 Set.self_mem_Iic)).union
      (h3.continuousAt.continuousWithinAt.congr h5 (h5 Set.self_mem_Ici))
  · have h7 := (uniqueDiffWithinAt_Iic ((-2) : ℝ)).eq_deriv _ h6.hasDerivAt.hasDerivWithinAt
      (h2.hasDerivWithinAt.congr h4 (h4 Set.self_mem_Iic))
    have h8 := (uniqueDiffWithinAt_Ici ((-2) : ℝ)).eq_deriv _ h6.hasDerivAt.hasDerivWithinAt
      (h3.hasDerivWithinAt.congr h5 (h5 Set.self_mem_Ici))
    linarith
<|/tool|>
<|A|>continuous_not_differentiable<|/A|><|endoftext|>
```
```record
stage: 72.18
lane: verified_goal_sibling_72_18
seed: 88
source: sampler
tool: lean
kind: verdict
tokens: 908
---
f=p on x<a and f=q on x≥a, with p(x)=−1+(−2)x+2x², q(x)=−5+(−7)x+1x², a=−1. Decide whether f is differentiable at a: compare p(a) with q(a), then p′(a) with q′(a). Answer discontinuous, continuous_not_differentiable, or differentiable with f′(a).
<|tool|>lean
import Mathlib
theorem t : ContinuousAt (fun x : ℝ => if x < -1 then -1 + -2 * x + 2 * x ^ 2 else -5 + -7 * x + 1 * x ^ 2) (-1) ∧ ¬ DifferentiableAt ℝ (fun x : ℝ => if x < -1 then -1 + -2 * x + 2 * x ^ 2 else -5 + -7 * x + 1 * x ^ 2) (-1) := by
  set f : ℝ → ℝ := fun x : ℝ => if x < -1 then -1 + -2 * x + 2 * x ^ 2 else -5 + -7 * x + 1 * x ^ 2 with h1
  have h2 : HasDerivAt (fun x : ℝ => -1 + -2 * x + 2 * x ^ 2) (-6) (-1) :=
    (((hasDerivAt_id' (-1)).const_mul (-2)).const_add (-1)).add ((hasDerivAt_pow 2 (-1)).const_mul 2) |>.congr_deriv (by norm_num)
  have h3 : HasDerivAt (fun x : ℝ => -5 + -7 * x + 1 * x ^ 2) (-9) (-1) :=
    (((hasDerivAt_id' (-1)).const_mul (-7)).const_add (-5)).add ((hasDerivAt_pow 2 (-1)).const_mul 1) |>.congr_deriv (by norm_num)
  have h4 : Set.EqOn f (fun x : ℝ => -1 + -2 * x + 2 * x ^ 2) (Set.Iic (-1)) := by
    intro x h5
    rcases (Set.mem_Iic.1 h5).lt_or_eq with h6 | h6
    · simp [h1, h6]
    · subst h6
      norm_num [h1]
  have h5 : Set.EqOn f (fun x : ℝ => -5 + -7 * x + 1 * x ^ 2) (Set.Ici (-1)) := by
    intro x h6
    simp [h1, not_lt.2 (Set.mem_Ici.1 h6)]
  refine ⟨?_, fun h6 => ?_⟩
  · rw [← continuousWithinAt_univ, ← Set.Iic_union_Ici]
    exact (h2.continuousAt.continuousWithinAt.congr h4 (h4 Set.self_mem_Iic)).union
      (h3.continuousAt.continuousWithinAt.congr h5 (h5 Set.self_mem_Ici))
  · have h7 := (uniqueDiffWithinAt_Iic ((-1) : ℝ)).eq_deriv _ h6.hasDerivAt.hasDerivWithinAt
      (h2.hasDerivWithinAt.congr h4 (h4 Set.self_mem_Iic))
    have h8 := (uniqueDiffWithinAt_Ici ((-1) : ℝ)).eq_deriv _ h6.hasDerivAt.hasDerivWithinAt
      (h3.hasDerivWithinAt.congr h5 (h5 Set.self_mem_Ici))
    linarith
<|/tool|>
<|A|>continuous_not_differentiable<|/A|><|endoftext|>
```

### 72.19 Riemann Sum Value Asked

The sum written as the question defines it: Δx = (b − a)/n, sample point a + (i + c)·Δx with c = 0, 1 or 1/2 for the left, right and mid rule, f in place as a `fun` (used once, L68), evaluated by `norm_num [Finset.sum_range_succ]`. The rule and the shape of b (an integer on 328/400 draws, a fraction on 72/400) choose one of six `op:` lines. Modal `S=0` 22/400 = 6%.

Largest admitted record of seeds 1-400: seed 259, 180 tokens. Records: seeds 1, 2, 3, 259.

```lane
stage: 72.19
lane: verified_goal_sibling_72_19
tool: lean
kind: value
type: rational
read: S=$0 => $0
hole-type: ℝ
op: search('left rule with \\d+ cells on \\[-?\\d+,-?\\d+\\]', q) => riemann_sum_left(n1, e1, n2, n3)
op: search('left rule with \\d+ cells on \\[-?\\d+,-?\\d+/\\d+\\]', q) => riemann_sum_left_qb(n1, e1, n2, n3, n4)
op: search('right rule with \\d+ cells on \\[-?\\d+,-?\\d+\\]', q) => riemann_sum_right(n1, e1, n2, n3)
op: search('right rule with \\d+ cells on \\[-?\\d+,-?\\d+/\\d+\\]', q) => riemann_sum_right_qb(n1, e1, n2, n3, n4)
op: search('mid rule with \\d+ cells on \\[-?\\d+,-?\\d+\\]', q) => riemann_sum_mid(n1, e1, n2, n3)
op: search('mid rule with \\d+ cells on \\[-?\\d+,-?\\d+/\\d+\\]', q) => riemann_sum_mid_qb(n1, e1, n2, n3, n4)
```

```record
stage: 72.19
lane: verified_goal_sibling_72_19
seed: 1
source: sampler
tool: lean
kind: value
tokens: 154
---
Using the right rule with 3 cells on [-1,2], compute the Riemann sum S for f(x)=1+1x+(−1)x².
<|tool|>lean
import Mathlib
theorem t : (∑ i ∈ Finset.range 3, (fun x : ℝ => 1 + 1 * x + -1 * x ^ 2) ((-1) + (i + 1) * ((2 - (-1)) / 3)) * ((2 - (-1)) / 3) : ℝ) = 1 := by
  norm_num [Finset.sum_range_succ]
<|/tool|>
<|A|>S=1<|/A|><|endoftext|>
```
```record
stage: 72.19
lane: verified_goal_sibling_72_19
seed: 2
source: sampler
tool: lean
kind: value
tokens: 151
---
Using the left rule with 3 cells on [-2,-1/2], compute the Riemann sum S for f(x)=2x².
<|tool|>lean
import Mathlib
theorem t : (∑ i ∈ Finset.range 3, (fun x : ℝ => 2 * x ^ 2) ((-2) + i * ((-1 / 2 - (-2)) / 3)) * ((-1 / 2 - (-2)) / 3) : ℝ) = 29 / 4 := by
  norm_num [Finset.sum_range_succ]
<|/tool|>
<|A|>S=29/4<|/A|><|endoftext|>
```
```record
stage: 72.19
lane: verified_goal_sibling_72_19
seed: 3
source: sampler
tool: lean
kind: value
tokens: 176
---
Using the mid rule with 3 cells on [-1,1/2], compute the Riemann sum S for f(x)=−2+2x+(−2)x².
<|tool|>lean
import Mathlib
theorem t : (∑ i ∈ Finset.range 3, (fun x : ℝ => -2 + 2 * x + -2 * x ^ 2) ((-1) + (i + 1 / 2) * ((1 / 2 - (-1)) / 3)) * ((1 / 2 - (-1)) / 3) : ℝ) = -71 / 16 := by
  norm_num [Finset.sum_range_succ]
<|/tool|>
<|A|>S=−71/16<|/A|><|endoftext|>
```
```record
stage: 72.19
lane: verified_goal_sibling_72_19
seed: 259
source: sampler
tool: lean
kind: value
tokens: 180
---
Using the mid rule with 3 cells on [-2,-1/2], compute the Riemann sum S for f(x)=−1+(−2)x+(−2)x².
<|tool|>lean
import Mathlib
theorem t : (∑ i ∈ Finset.range 3, (fun x : ℝ => -1 + -2 * x + -2 * x ^ 2) ((-2) + (i + 1 / 2) * ((-1 / 2 - (-2)) / 3)) * ((-1 / 2 - (-2)) / 3) : ℝ) = -47 / 16 := by
  norm_num [Finset.sum_range_succ]
<|/tool|>
<|A|>S=−47/16<|/A|><|endoftext|>
```

### 72.20 Real-Analysis Assembly Min/Max Asked

The op of 72.16 (`poly_extrema_icc`), on quadratics only. 72.20 is 72.10's instance: the third goal of the parent, now asked. Modal 28/400 = 7%; 162 instances.

Largest admitted record of seeds 1-400: seed 31, 333 tokens. Records: seeds 1, 2, 3, 31.

```lane
stage: 72.20
lane: verified_goal_sibling_72_20
tool: lean
kind: value
type: record
read: min=$0, max=$1 => ($0, $1)
hole-type: ℝ ; ℝ
op: poly_extrema_icc(e1)
```

```record
stage: 72.20
lane: verified_goal_sibling_72_20
seed: 1
source: sampler
tool: lean
kind: value
tokens: 331
---
Let f(x)=−1+8x+2x² on [-3,-2]. Find min f and max f.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => -1 + 8 * x + 2 * x ^ 2) (D : Set ℝ) (h2 : D = Set.Icc (-3) (-2)) : IsLeast (f '' D) (-9) ∧ IsGreatest (f '' D) (-7) := by
  subst h1 h2
  refine ⟨⟨⟨-2, by norm_num, by norm_num⟩, ?_⟩, ⟨-3, by norm_num, by norm_num⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith [mul_nonneg (sub_nonneg.2 h4) (sub_nonneg.2 h4)]
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith [sub_nonneg.2 h3, mul_nonneg (sub_nonneg.2 h3) (sub_nonneg.2 h4)]
<|/tool|>
<|A|>min=−9, max=−7<|/A|><|endoftext|>
```
```record
stage: 72.20
lane: verified_goal_sibling_72_20
seed: 2
source: sampler
tool: lean
kind: value
tokens: 331
---
Let f(x)=−3+(−8)x+(−2)x² on [-2,-1]. Find min f and max f.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => -3 + -8 * x + -2 * x ^ 2) (D : Set ℝ) (h2 : D = Set.Icc (-2) (-1)) : IsLeast (f '' D) 3 ∧ IsGreatest (f '' D) 5 := by
  subst h1 h2
  refine ⟨⟨⟨-1, by norm_num, by norm_num⟩, ?_⟩, ⟨-2, by norm_num, by norm_num⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith [sub_nonneg.2 h4, mul_nonneg (sub_nonneg.2 h3) (sub_nonneg.2 h4)]
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith [mul_nonneg (sub_nonneg.2 h3) (sub_nonneg.2 h3)]
<|/tool|>
<|A|>min=3, max=5<|/A|><|endoftext|>
```
```record
stage: 72.20
lane: verified_goal_sibling_72_20
seed: 3
source: sampler
tool: lean
kind: value
tokens: 329
---
Let f(x)=2+(−2)x+(−1)x² on [-1,0]. Find min f and max f.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 2 + -2 * x + -1 * x ^ 2) (D : Set ℝ) (h2 : D = Set.Icc (-1) 0) : IsLeast (f '' D) 2 ∧ IsGreatest (f '' D) 3 := by
  subst h1 h2
  refine ⟨⟨⟨0, by norm_num, by norm_num⟩, ?_⟩, ⟨-1, by norm_num, by norm_num⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith [sub_nonneg.2 h4, mul_nonneg (sub_nonneg.2 h3) (sub_nonneg.2 h4)]
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith [mul_nonneg (sub_nonneg.2 h3) (sub_nonneg.2 h3)]
<|/tool|>
<|A|>min=2, max=3<|/A|><|endoftext|>
```
```record
stage: 72.20
lane: verified_goal_sibling_72_20
seed: 31
source: sampler
tool: lean
kind: value
tokens: 333
---
Let f(x)=−3+8x+2x² on [-3,-2]. Find min f and max f.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => -3 + 8 * x + 2 * x ^ 2) (D : Set ℝ) (h2 : D = Set.Icc (-3) (-2)) : IsLeast (f '' D) (-11) ∧ IsGreatest (f '' D) (-9) := by
  subst h1 h2
  refine ⟨⟨⟨-2, by norm_num, by norm_num⟩, ?_⟩, ⟨-3, by norm_num, by norm_num⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith [mul_nonneg (sub_nonneg.2 h4) (sub_nonneg.2 h4)]
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith [sub_nonneg.2 h3, mul_nonneg (sub_nonneg.2 h3) (sub_nonneg.2 h4)]
<|/tool|>
<|A|>min=−11, max=−9<|/A|><|endoftext|>
```

### 73.10 De Moivre Power Asked

`(a ± b * Complex.I : ℂ) ^ n = ⟨re, im⟩` by `norm_num [Complex.ext_iff, pow_succ]`: the value form of 49.1 `cx_mul` (z read by `lean_closure_read._cartesian`, the pair written by `lean_geometry._cx_value_parts`). One `read:` pair per exponent 2-7, since the label `z^n=` names the exponent. Modal 7/400 = 2%.

Largest admitted record of seeds 1-400: seed 18, 96 tokens. Records: seeds 1, 2, 3, 18.

```lane
stage: 73.10
lane: verified_goal_sibling_73_10
tool: lean
kind: value
type: record
read: z^2=$0+$1i => ($0, $1)
read: z^2=$0-$1i => ($0, -$1)
read: z^3=$0+$1i => ($0, $1)
read: z^3=$0-$1i => ($0, -$1)
read: z^4=$0+$1i => ($0, $1)
read: z^4=$0-$1i => ($0, -$1)
read: z^5=$0+$1i => ($0, $1)
read: z^5=$0-$1i => ($0, -$1)
read: z^6=$0+$1i => ($0, $1)
read: z^6=$0-$1i => ($0, -$1)
read: z^7=$0+$1i => ($0, $1)
read: z^7=$0-$1i => ($0, -$1)
hole-type: ℝ ; ℝ
declare: imaginary=yes
op: complex_power(e1, n3)
```

```record
stage: 73.10
lane: verified_goal_sibling_73_10
seed: 1
source: sampler
tool: lean
kind: value
tokens: 86
---
Let z=-3-1i. Find z^2.
<|tool|>lean
import Mathlib
theorem t : (-3 - 1 * Complex.I : ℂ) ^ 2 = ⟨8, 6⟩ := by
  norm_num [Complex.ext_iff, pow_succ]
<|/tool|>
<|A|>z^2=8+6i<|/A|><|endoftext|>
```
```record
stage: 73.10
lane: verified_goal_sibling_73_10
seed: 2
source: sampler
tool: lean
kind: value
tokens: 94
---
Let z=-4-5i. Find z^3.
<|tool|>lean
import Mathlib
theorem t : (-4 - 5 * Complex.I : ℂ) ^ 3 = ⟨236, -115⟩ := by
  norm_num [Complex.ext_iff, pow_succ]
<|/tool|>
<|A|>z^3=236−115i<|/A|><|endoftext|>
```
```record
stage: 73.10
lane: verified_goal_sibling_73_10
seed: 3
source: sampler
tool: lean
kind: value
tokens: 92
---
Let z=-2+0i. Find z^7.
<|tool|>lean
import Mathlib
theorem t : (-2 + 0 * Complex.I : ℂ) ^ 7 = ⟨-128, 0⟩ := by
  norm_num [Complex.ext_iff, pow_succ]
<|/tool|>
<|A|>z^7=−128+0i<|/A|><|endoftext|>
```
```record
stage: 73.10
lane: verified_goal_sibling_73_10
seed: 18
source: sampler
tool: lean
kind: value
tokens: 96
---
Let z=-3+4i. Find z^4.
<|tool|>lean
import Mathlib
theorem t : (-3 + 4 * Complex.I : ℂ) ^ 4 = ⟨-527, 336⟩ := by
  norm_num [Complex.ext_iff, pow_succ]
<|/tool|>
<|A|>z^4=−527+336i<|/A|><|endoftext|>
```

### 73.14 Conjugate-Pair Forcing Asked (New Instance)

`conj_forced` states that r is a root and that conjugation maps roots to roots (`∀ z : ℂ, p z = 0 → p (starRingEnd ℂ z) = 0`, by the real and imaginary parts of the equation); `conj_not_forced` states that r is a root and the property fails (at r itself). The op maps the declared imaginary unit to `Complex.I`. The label is decided by whether the three imaginary parts are 0 (400/400), which is the criterion the question names; the statement carries the theorem. Modal `conj_not_forced` 202/400 = 50.5%.

Largest admitted record of seeds 1-400: seed 19, 299 tokens. Records: seeds 1, 2, 3, 19.

```lane
stage: 73.14
lane: verified_goal_sibling_73_14
tool: lean
kind: verdict
type: conj_forced => label
type: conj_not_forced => label
declare: imaginary=yes
op: conjugate_root_forced(e1, e2)
```

```record
stage: 73.14
lane: verified_goal_sibling_73_14
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 295
---
Let p(x)=16−40i+(11−7i)x+(1+0i)x^2, with root r=-4+4i. Determine whether p's coefficients are all real, and state whether the conjugate of r is forced to also be a root. Answer conj_forced or conj_not_forced.
<|tool|>lean
import Mathlib
theorem t (p : ℂ → ℂ) (h1 : p = fun x : ℂ => 16 - 40 * Complex.I + (11 - 7 * Complex.I) * x + (1 + 0 * Complex.I) * x ^ 2) : p (-4 + 4 * Complex.I) = 0 ∧ ¬ ∀ z : ℂ, p z = 0 → p (starRingEnd ℂ z) = 0 := by
  subst h1
  refine ⟨by norm_num [Complex.ext_iff, pow_two], fun h2 => ?_⟩
  have h3 := h2 (-4 + 4 * Complex.I) (by norm_num [Complex.ext_iff, pow_two])
  norm_num [Complex.ext_iff, pow_two] at h3
<|/tool|>
<|A|>conj_not_forced<|/A|><|endoftext|>
```
```record
stage: 73.14
lane: verified_goal_sibling_73_14
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 294
---
Let p(x)=61+0i+(12+0i)x+(1+0i)x^2, with root r=-6-5i. Determine whether p's coefficients are all real, and state whether the conjugate of r is forced to also be a root. Answer conj_forced or conj_not_forced.
<|tool|>lean
import Mathlib
theorem t (p : ℂ → ℂ) (h1 : p = fun x : ℂ => 61 + 0 * Complex.I + (12 + 0 * Complex.I) * x + (1 + 0 * Complex.I) * x ^ 2) : p (-6 - 5 * Complex.I) = 0 ∧ ∀ z : ℂ, p z = 0 → p (starRingEnd ℂ z) = 0 := by
  subst h1
  refine ⟨by norm_num [Complex.ext_iff, pow_two], fun (z : ℂ) h2 => ?_⟩
  rw [Complex.ext_iff] at h2 ⊢
  simp [pow_two] at h2 ⊢
  constructor <;> nlinarith [h2.1, h2.2]
<|/tool|>
<|A|>conj_forced<|/A|><|endoftext|>
```
```record
stage: 73.14
lane: verified_goal_sibling_73_14
seed: 3
source: sampler
tool: lean
kind: verdict
tokens: 296
---
Let p(x)=−18−26i+(5−10i)x+(1+0i)x^2, with root r=-3+4i. Determine whether p's coefficients are all real, and state whether the conjugate of r is forced to also be a root. Answer conj_forced or conj_not_forced.
<|tool|>lean
import Mathlib
theorem t (p : ℂ → ℂ) (h1 : p = fun x : ℂ => -18 - 26 * Complex.I + (5 - 10 * Complex.I) * x + (1 + 0 * Complex.I) * x ^ 2) : p (-3 + 4 * Complex.I) = 0 ∧ ¬ ∀ z : ℂ, p z = 0 → p (starRingEnd ℂ z) = 0 := by
  subst h1
  refine ⟨by norm_num [Complex.ext_iff, pow_two], fun h2 => ?_⟩
  have h3 := h2 (-3 + 4 * Complex.I) (by norm_num [Complex.ext_iff, pow_two])
  norm_num [Complex.ext_iff, pow_two] at h3
<|/tool|>
<|A|>conj_not_forced<|/A|><|endoftext|>
```
```record
stage: 73.14
lane: verified_goal_sibling_73_14
seed: 19
source: sampler
tool: lean
kind: verdict
tokens: 299
---
Let p(x)=−22−84i+(−12+15i)x+(1+0i)x^2, with root r=4-6i. Determine whether p's coefficients are all real, and state whether the conjugate of r is forced to also be a root. Answer conj_forced or conj_not_forced.
<|tool|>lean
import Mathlib
theorem t (p : ℂ → ℂ) (h1 : p = fun x : ℂ => -22 - 84 * Complex.I + (-12 + 15 * Complex.I) * x + (1 + 0 * Complex.I) * x ^ 2) : p (4 - 6 * Complex.I) = 0 ∧ ¬ ∀ z : ℂ, p z = 0 → p (starRingEnd ℂ z) = 0 := by
  subst h1
  refine ⟨by norm_num [Complex.ext_iff, pow_two], fun h2 => ?_⟩
  have h3 := h2 (4 - 6 * Complex.I) (by norm_num [Complex.ext_iff, pow_two])
  norm_num [Complex.ext_iff, pow_two] at h3
<|/tool|>
<|A|>conj_not_forced<|/A|><|endoftext|>
```

## 4. None lanes

The coverage rows hold each reason with its count over seeds 1-400. The groups:

- **Parents asking for nothing (26 stages: 72.1-72.10, 73.1-73.8, 75.1-75.8).** [QUESTIONS-71-84.md](../QUESTIONS-71-84.md) classes every one GENERIC, LABEL-ONLY, TERM or MISLEADING (75.7): the question is one of 12 frames around a data dump and never names the quantity. Measured here (`ignored/spec03/w-vb72/run/asks.md`): 0/400 questions of 24 parents name the answer label or list the outcome words. Two apparent hits are not requests: 72.1's `delta` is the stage title "Epsilon-Delta Witnesses", and 73.4 and 73.8 match the letter `w` of the data line. A record would teach an answer to an unasked question (STYLE §6.2). Each parent has a sibling stage that asks; the overlap table (`ignored/spec03/w-vb72/census.md` §Overlap) shows the parent and sibling share numbers and answer at the same seed on 400/400 draws for 72.3/72.13, 72.4/72.14, 72.9/72.19, 73.1/73.9, 73.2/73.10, 73.4/73.12, 75.3/75.11, and the same instance key on 400/400 for 75.6/75.14.
- **Reader gap (15 siblings).** The asked expression has no reading in `ops/transcribe.py` (W-READ, W-READ2): a complex expression in a `w=` head (73.9, 73.12, 73.15, 73.16), a modulus or real-part relation (73.13), a half-open interval (72.13, 72.14), and every automaton, circuit or clause table of band 75. An op cannot take what the transcriber cannot read, and a reading is not an op module's to add (ops/CLAUDE.md: precision over coverage). These lanes become records when the reader grows (§7).
- **Givens the question states and does not use (72.11; also 72.14 and 73.16).** L31 needs each question number in the statement; a hypothesis the proof never reads prints an unused-variable warning, which a record body may not print (L50); the numbers vary per draw, so no `wording:` line exempts them.
- **Unasked label (73.11; also 75.12).** The question asks for |z_i − z_0|² and the answer is `side2=…`; 75.12's answer prefix `reject` is in no question. Ruling 4 of 2026-11-06: an unasked field is `none`.

## 5. Contract check

- Trace shape fixed by the question: each lane's `op:` lines are chosen by question text only (the rule word, the term count of f, the shape of b or m); one draw selects exactly one line (every draw of seeds 1-400 compiles, `ignored/spec03/w-vb72/run/logs/compile.log`).
- Answer not copyable: the value leak with labels stripped (the answer value, minus folded, inside the question) is 0/400 on 72.16, 72.17, 72.20 and 73.10 and 5/400 on 72.19, where S equals a coefficient of f by coincidence (`S=−2` for f(x)=−2+2x+2x² on [−1,2]). The verdict lanes list their labels in the question as options, which is the asked form.
- Modal share: 72.15 54% and 73.14 50.5% are the two lanes at or over 50%; each has two labels, and the label is computed (72.15 compares f(a), f(b) with t; 73.14 checks the three imaginary parts, the criterion the question names). Every record lane has at least 96 instances (W-D83 floor 7).
- Admission BEFORE and AFTER, collisions, exemplars and empty Lean responses: `ignored/spec03/orch/gates/W-VB72.md` (N4), outputs in `ignored/spec03/w-vb72/before` and `after`.

## 6. Conventions

- A rational on the right of `=` or `<`, or in an anonymous constructor, is written bare (`f a = -1`, `if x < -2`, `⟨-2, by norm_num, by norm_num⟩`); in argument position it is parenthesized (`nhds (-1)`, `Set.Icc (-3) 0`) (STYLE §5.2).
- A constant polynomial is ascribed `ℝ` where nothing else fixes its type (72.18 `hasDerivAt_const (-1 : ℝ) (2 : ℝ)`, `fun x : ℝ => (2 : ℝ)`; 72.19 `(∑ i ∈ … : ℝ) = S`): left alone, Lean types its numerals in ℕ, and ℕ division states another sum.
- The slope inside `|…|` is written bare (`|-23 / 2|`).
- A square at a negative point is written `sq_nonneg (x + 3 / 2)`, not `x - (-3 / 2)`.
- The imaginary unit of a `declare: imaginary=yes` reading is `Complex.I`.
- The outcomes of a verdict lane have one binder shape: 72.18 writes its function in place in all three, so the outcomes part at `¬`, `ContinuousAt` or `HasDerivAt`, not at `theorem t :` against `theorem t (f : ℝ → ℝ)`.
- A constant function written in place binds `_` (`fun _ : ℝ => 2`): an unused `x` prints a warning, and a record body prints nothing (L50; the AFTER admission refused 26 constant-f draws of 72.19 as `lean_response_not_empty` before this form).

## 7. Open questions for the maintainer

- Band 75 and the 73.x expression stages are `none` only because the transcriber has no reading of their data. A W-READ pass for `w=` complex expressions, half-open intervals and the band-75 tables (transition tables, gate lists, clause lists, words) would turn 15 lanes into op work. Is that pass wanted before Phase A, or do these stay held out?
- 72.13 and 72.14: after a reading exists, the bracket pair alone decides the answer (§8 B-2). Is a verdict decided by two glyphs worth a record?

## 8. Requirements and defects

Question defects of the stages above, for the repair queue. Generators are not edited here (R1).

| id | requirement | class | blocks the tool record? | evidence |
|---|---|---|---|---|
| B-1 | 72.1 states two parts and two eps, and the answer is the linear part's delta; the question must say which delta it asks for. | hidden choice | Yes (72.1 `none`; the sibling 72.11 asks) | 400/400; seed 1 `linear slope=-3, eps=1/100; quadratic a=3, …` → `delta=1/300`. |
| B-2 | 72.13 and 72.14: the bracket pair alone decides the answer; 72.14 also states `with a candidate point p=…`, which the question never uses. | surface-decided; unused given | No (the reader gap blocks first) | 400/400: `[]` → compact, every other pair → not_compact; `[` and `]` decide attainment; p on 194/400. |
| B-3 | 72.11 states a second, quadratic piece with four numbers in a parenthetical and says it is not asked. | unused givens | Yes (72.11 `none`) | 400/400; seed 1 `(A separate quadratic piece of f near a=3, on width=1/2 with bound=13/2 and its own eps=1/50, is not asked here.)`. |
| B-4 | 73.11's answer label `side2` is in no question; the `Using √k` hint names a root the answer cannot hold; irrational answers carry a `/1` denominator. | unasked label; notation | Yes (73.11 `none`) | label 400/400; hint 242/400 (n = 3, 4, 6); `/1` on 73/400, seed 10 `side2=(2−1√3)/1`. |
| B-5 | 73.16 states a sentence about two roots of unity that the question never uses. | unused givens | Yes, with the reader gap (73.16 `none`) | 400/400; seed 1 `(Separately, roots z_0 and z_2 of unity are compared elsewhere; not needed for w.)`. |
| B-6 | 75.9's frame `accept=none` decides reject or stuck before any run. | surface-decided | No (the reader gap blocks first) | 91/400. |
| B-7 | 72.17 writes a thousands comma in a fraction's denominator. | notation | No (the comparator reads it) | 5/400; seed 184 `delta=1/1,100`. |
| B-8 | 75.12's answer prefix `reject` is in no question. | unasked label | Yes, with the reader gap (75.12 `none`) | 291/400; seed 1 `reject, reason=count`. |
| B-9 | 73.4 and 73.12 at z = 0: the answer copies the constant term. | copy | No (73.4 asks nothing; 73.12 has a reader gap) | 17/400 each; seed 1 of 73.12 `w=(1+1i)z+(1-1i), z=0+0i` → `w=1−1i`. |

Lint: `lint_records.py` on this file, SUMMARY and self-test in `ignored/spec03/orch/gates/W-VB72.md` (N5).
