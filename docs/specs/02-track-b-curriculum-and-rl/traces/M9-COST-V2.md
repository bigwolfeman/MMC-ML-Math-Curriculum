# M-9 on v2 statuses: template groups, leaks and cost (M9-COST-V2)

Status: measurement, read-only. Author: MB, 2026-09-26, at HEAD `71a871c`.
Inputs: REVIEW-1 M-9, [NONE-LANES-1](NONE-LANES-1.md) §4 (A3, v1 statuses),
[STYLE.md](STYLE.md) §6.1-§6.4, the coverage blocks and lane blocks of all 19
family files.

## 0. Summary

- After the `exclude:`/`degenerate:` predicates, **8 template groups** mix tool
  status under the STYLE definition (numbers and query verbs masked). **6 more**
  appear when the `$...$` math spans are masked as well (the definition G1/G8
  used for 65.6 and 66.x). **0 groups** mix Python and Lean. **Band 9 has 0**
  at both levels.
- **Real leaks** (the deciding property must be computed from the numbers, and
  the tool channel never shows the answer class): 16.17, 23.6 (A3 found these),
  **66.1** (new), and two leaks that no template group shows because the
  predicate splits **one lane by its answer**: **25.6** (48% of draws) and
  **32.11**. The other 12 groups carry no answer information: the lane can be
  read from the question surface (`n=1`, the point name `M`, a singleton set,
  `max(0,…)`, no `x^2` term), or the answer class is the same in both channels.
- **B′ cost on v2**: 12 record lanes, 1,036 admitted tool draws in 8 stages
  (STYLE definition); 23 lanes, 1,931 draws in 14 stages (math-masked
  definition). A3's v1 estimate was 2 lanes, 218 draws. Most of the increase is
  in groups that carry no information.
- **B cost on v2**: 40 stages, 126 record lanes, 9,349 admitted draws. In bands
  9-30 only: 25 stages, 78 lanes, 5,627 of 10,000 draws (A3 v1: 15 stages, 59
  lanes, 3,625 of 6,000).
- **Siblings fix no old-stage leak.** Each old stage keeps its tool variants
  (Spec 02 §7 item 3, `tool_variant_fraction` per stage) and R1 forbids editing
  it. A sibling is clean inside its own stage. It dilutes an old-stage bias only
  when it uses the same question template text.
- Suggestion: B′ with a narrower trigger. Apply it only where the deciding
  property is computed (4 groups, 749 draws, §3.3). Treat an admission predicate
  that reads `a` as a lane split. Add the option-A probe of §6 for everything.

### 0.1 Ruling table: every group outside 16.17/23.6

The maintainer's position (2026-09-26, through the orchestrator): 16.17/23.6 is a stage
defect ("just bad data"), not evidence for a tool rule. So it has its own row
below, and every cost in this table leaves it out. Examples and per-channel
answer distributions for each row are in §8.

Verdicts: **real leak** = the tool channel never shows an answer class, and the
lane depends on a property that must be computed from the numbers.
**Information-free** = the lane can be read from one surface feature of the
question (checked on 400 draws), or both channels show the same answer classes.
**Fixed by the sibling** = no group qualifies (§5): the old stage keeps its tool
variants, so its gap stays.

| stage | group (tool lanes vs blocked lanes) | tool channel never shows | verdict | B′ cost (whole lane / mixed templates only) | B cost (whole stage) |
|---|---|---|---|---:|---:|
| 66.1 | segment_convex_combo, segment_outside (lean) vs segment_off_line (none) | `no t, not in segment`: 18 of 50 draws (36%) on the one template with a tool channel | **real leak** (collinearity) | 32 / 32 | 273 |
| 25.6 | core (lean) vs its own `degenerate: a == 'no solution'` draws | `no solution`: 193 of 400 (48%) | **real leak** (CRT gcd test) | 207 / 207 | not mixed by status (0) |
| 32.11 | span_membership, _edge (python) vs their own `degenerate:` yes-and-dependent draws | when the columns are dependent, `yes` is 35% in DSL and 1.9% after a Python phrase | **real leak**, conditional (determinant) | 292 / 292 | not mixed by status (0) |
| 6.5.2 | ac, negative, repeated (python) vs boundary (beside) | nothing: both channels show `x = r1, r2` and `x = r` | information-free | 306 / 305 | 306 |
| 6.5.5 | irrational (python) vs boundary, negative_b, zero_b (beside) | nothing: every answer is `x = (b ± √D)/2` | information-free (see §7 for the B-2 caveat) | 94 / 93 | 94 |
| 16.12 | phi_tau_sigma (lean) vs n_equals_one (none) | `phi=1, tau=1, sigma=1` | information-free: `n=1` in the question | 109 / 109 | 300 |
| 23.4 | as 16.12 | as 16.12 | information-free | 109 / 109 | 300 |
| 27.2 | between, on_line (lean) vs midpoint (beside) | `midpoint(M,A,B)` | information-free: the point name `M` | 168 / 168 | 168 |
| 8.1 (math-masked only) | negative_residue (python) vs boundary_residue (beside) | the answer `0` | information-free: `n^2+n` | 94 / 34 | 300 |
| 65.6 (math-masked only) | domain_filter_min, finite_gate_min (lean) vs infeasible_gate (none) | `no feasible x` | information-free: a one-element domain | 142 / 75 | 209 |
| 66.2 (math-masked only) | four f''/Hessian lanes (lean) vs affine_convex_gate (none) | `f''=0, convex` | information-free: no `x^2`/`y^2` term | 259 / 129 | 351 |
| 66.4 (math-masked only) | absolute_shift, max_affine (lean) vs absolute_zero (none), hinge_flat (beside) | `0 at x>=c` | information-free: `max(0,…)` and `k\|x\|` | 194 / 99 | 194 |
| 66.5 (math-masked only) | line_projection (lean) vs interval_projection_left (beside) | scalar answers | information-free: `onto $[` | 97 / 34 | 291 |
| 66.6 (math-masked only) | convex_stationary (lean) vs empty_convex_domain (none) | `no feasible x` | information-free: the `\{x: …\}` domain form | 109 / 39 | 242 |
| *16.17, 23.6 (separate: stage defect per the maintainer)* | p2_lte (lean) vs p2_odd_exponent_invalid (beside) | `LTE invalid`: 94 of 203 (46%) | real leak (exponent parity) | 109 + 109 | 109 + 109 |

Totals **without 16.17/23.6**:

| option | lanes | admitted tool draws lost | stages |
|---|---:|---:|---:|
| B′, STYLE definition (6.5.2, 6.5.5, 16.12, 23.4, 27.2, 66.1) | 10 | 818 | 6 |
| B′, math-masked definition (adds 8.1, 65.6, 66.2, 66.4, 66.5, 66.6) | 21 | 1,713 (template-only form 1,228) | 12 |
| B′, real leaks only (66.1 + answer-reading predicates of 25.6, 32.11) | 5 | 531 | 3 |
| B, whole stage, all bands | 124 | 9,131 | 38 |
| B, whole stage, bands 9-30 | 76 | 5,409 | 23 |

The "B cost" column of the ruling table is the cost for that one stage. B also
hits 26 other stages that have no mixed template at all (for example 9.1-9.7,
8.3, 8.5, 8.7, 16.9, 65.1, 66.3); §4 lists them.

## 1. Method

- Draws: seeds 1-400, difficulty 1.0, the training path (registry generator,
  `WordSpinner`, `ProblemFormatter`), the same path as `lint_records.Sampler`.
  This covers all 183 substages that have a coverage row. The run took 7 s under
  both locks.
- Status per draw: the coverage row gives `record` (with a tool), `beside` or
  `none`. For a `record` lane, the lane block's `exclude:` and `degenerate:`
  predicates are compiled with `lanes.compile_predicate` and applied to
  `(q, a)`. A draw that matches has no tool variant. It is "admitted" only if no
  predicate matches.
- Template skeletons:
  - **a3**: the skeleton from A3's `tpl.py`. Digits become `#`, a list of query
    verbs becomes `V`, and a capital letter that is not followed by a lowercase
    letter becomes `P`.
  - **mid** (the STYLE definition): a3, but a signed number and a numeric run
    (vector, set, fraction, matrix) collapse to one `#`. Without this, `[3, -2]`
    and `[-3, 2]` are different templates. a3 and mid find the same 8 groups.
  - **coarse**: mid, with every `$...$` span masked.
- A template group is a connected component of lanes that share a skeleton
  (union-find). A group is *mixed* when its lanes do not share one status
  (lean, python, beside, none). I also checked the draw level: a template that
  holds admitted draws of one lane and only blocked draws of another.
- Leak measures on the mixed templates, for each tool channel T:
  - `never_lane`: the share of DSL draws whose lane has 0 admitted T-draws in
    that template.
  - `never_class`: the same with the answer class (the DSL answer with numbers
    masked) instead of the lane.
- Information test: for each group, I wrote a surface feature (a regex over the
  question) and checked it against the lane on all 400 draws. If the feature
  separates the lanes, the lane can be read from the question. The phrase then
  adds a gap in the question distribution, not a shortcut. A property that needs
  arithmetic (parity, collinearity, a CRT gcd test, a determinant) is a real
  leak.
- Scripts and data: `/tmp/claude-1000/mb/` (`cov.py`, `draw.py`, `an3.py`,
  `an4.py`, `cost.py`, `draws_t.json`, `groups_{mid,coarse}.json`).

## 2. Mixed template groups (v2, after predicates)

### 2.1 STYLE definition (numbers and query verbs masked)

| stage | lanes (status) | mixed templates | DSL draws on them | tool never shows lane / answer class | deciding property | verdict |
|---|---|---:|---:|---|---|---|
| 6.5.2 | ac, negative, repeated (python); boundary (beside) | 16 | 385 | 0.21 / 0.00 | `a` up to 99 and `a = 1` (visible). Same answer form `x = r1, r2` | no answer information |
| 6.5.5 | irrational (python); boundary, negative_b, zero_b (beside) | 11 | 292 | 0.68 / 0.00 | D a square or not (computed), but the old DSL writes `(b ± √D)/2` for every lane, so no answer token changes | no answer information |
| 16.12, 23.4 | phi_tau_sigma (lean); n_equals_one (none) | 6 | 209 | 0.48 / 0.00 | `n=1` in the question (100/100; the 16 false hits are `n=1,000`); the answer is the constant `phi=1, tau=1, sigma=1` | no information (copy) |
| **16.17, 23.6** | p2_lte (lean); p2_odd_exponent_invalid (beside) | 8 | 203 | **0.46 / 0.46** | exponent parity: p2_lte 109/109 even, invalid 94/94 odd | **real** |
| 27.2 | between, on_line (lean); midpoint (beside) | 8 | 240 | 0.30 / 0.30 | the point name `M=` (72/72, 0 false hits); the answer is the label `midpoint(M,A,B)` | no information (copy) |
| **66.1** | segment_convex_combo, segment_outside (lean, 2 of 3 templates excluded); segment_off_line (none) | 19 (1 frame) | 149 (49 on admitted templates) | **0.35 / 0.35** | collinearity of z, x, y (computed). `no t, not in segment` never appears after a Lean phrase | **real** |

Note on 27.2. NONE-LANES-1 §4.1 says the 27.2 midpoint lane shares 0 templates
with a record lane. A3's own `tpl.py` masks point letters and finds 26 shared
templates on the same draws (I re-ran it, and the draws are byte-identical to
mine). If point names are kept, the templates are private. Either way the lane
is visible from the letter `M`.

### 2.2 Extra groups when math spans are masked (G1/G8 definition)

| stage | lanes (status) | mixed frame | DSL draws | tool never shows lane / class | visible feature (checked on 400 draws) | verdict |
|---|---|---|---:|---|---|---|
| 8.1 | negative_residue (python); boundary_residue (beside) | `If $P$, P $P$.` | 67 | 0.49 / 0 | `n^2+n` in the question: 100/100, 0 false hits | no information |
| 65.6 | domain_filter_min, finite_gate_min (lean); infeasible_gate (none) | `Minimize $P$ over $P$.` | 111 | 0.32 / 0.32 | singleton domain set: 97/97, 0 false hits (and `1/(x+a)` with no `x^2`) | no information |
| 66.2 | four Hessian/f'' lanes (lean); affine_convex_gate (none) | `Give $f''$ for $…$ and classify…` | 164 | 0.21 / 0 | no `x^2`/`y^2` term: 49/49, 0 false hits | no information |
| 66.4 | absolute_shift, max_affine (lean); absolute_zero (none); hinge_flat (beside) | 2 frames | 169 | 0.41 / 0.17 | `max(0,` 97/97, 0 false hits; `k\|x\|` 109/109 with 1 false hit (an absolute_shift draw with shift 0, same answer class) | no information |
| 66.5 | line_projection (lean); interval_projection_left (beside) | `P the Euclidean projection of $P$ onto $P$.` | 71 | 0.52 / 0.52 | `onto $[` in this frame: 37/37, 0 false hits | no information |
| 66.6 | convex_stationary (lean); empty_convex_domain (none) | `Minimize $P$ over $P$.` | 70 | 0.44 / 0.44 | `\{x:` domain form: 94/94, 0 false hits | no information |

### 2.3 Leaks that no template group shows: an admission predicate reads the answer

A `degenerate:` predicate that reads `a` splits one lane by its answer. The
tool channel then never shows the dropped answers. This is the same leak as
M-9, inside one lane. Of the 25 distinct `degenerate:` predicates, 23 read only
visible surface facts (a 0, a 1, two equal numbers, a template phrase). Two read
the answer:

| stage | lane(s) | predicate | effect | deciding property | verdict |
|---|---|---|---|---|---|
| **25.6** | core (lean) | `a == 'no solution'` (§8 B-34) | DSL answers `no solution` in 193/400 draws. The Lean channel never does (0/207). | CRT compatibility, gcd(m1,m2) \| (r1−r2) (computed) | **real, the largest** |
| **32.11** | span_membership, _edge (python) | `search('^yes', a)` and dependent columns (§8 B-11) | In dependent-column draws, DSL `yes` is 112/319 = 35%. Python `yes` is 4/211 = 1.9%. Independent columns are always `yes` (81/81). | det[c1\|c2] = 0 and target in the span (computed) | **real (conditional)** |

The `exclude:` predicates (64 distinct) all match template text. They create no
new mixed template. In 66.1 they reduce the mix from 3 frames to 1.

## 3. Cost of B′ (a template group uses one tool or none)

Unit: admitted tool draws of the record lanes that lose their tool variant in
the old stage, over seeds 1-400 (raw lane draws before predicates in brackets
where they differ). "Template only" is a cheaper form: an `exclude:` on only the
mixed templates of the record lanes. It removes the same leaks.

### 3.1 STYLE definition

| stage | record lanes that lose the variant | admitted draws (of 400) | template only |
|---|---|---:|---:|
| 6.5.2 | factor_lead_ac, _negative, _repeated | 306 | 305 |
| 6.5.5 | quad_large_irrational | 94 | 93 |
| 16.12 | phi_tau_sigma | 109 | 109 |
| 16.17 | p2_lte | 109 | 109 |
| 23.4 | phi_tau_sigma | 109 | 109 |
| 23.6 | p2_lte | 109 | 109 |
| 27.2 | between, on_line | 168 | 168 |
| 66.1 | segment_convex_combo, segment_outside | 32 (102) | 32 |
| **total** | **12 lanes, 8 stages** | **1,036** | **1,034** |

### 3.2 Math-masked definition

It adds 8.1 (94; template only 34), 65.6 (142; 75), 66.2 (259; 129), 66.4
(194; 99), 66.5 (97; 34) and 66.6 (109; 39). **Total: 23 lanes, 14 stages,
1,931 draws. The template-only form costs 1,446.**

### 3.3 Against A3's v1 estimate

| | lanes | draws | stages |
|---|---:|---:|---:|
| A3, v1 (none lanes only, bands 9-30) | 2 | 218 | 2 |
| v2, STYLE definition | 12 | 1,036 | 8 |
| v2, math-masked definition | 23 | 1,931 | 14 |
| v2, real leaks only: 16.17, 23.6, 66.1, plus the answer-reading predicates of 25.6 (207) and 32.11 (292) | 7 | 749 | 5 |

Why v2 grew: v2 moved lanes to `beside` (6.5.2, 6.5.5, 27.2 midpoint), and a
`beside` lane leaks like a `none` lane. A3 counted only `none`. The band 65-66
files are new since A3. A3's figure is correct on its own terms: on v2 the same
two lanes are still the only real leak among A3's groups. The other real
leaks are 66.1 (new file) and two single-lane predicate splits that a
template scan cannot see.

## 4. Cost of B (whole stage one tool or none)

A stage is mixed when it has an admitted tool lane and a lane of another status
(or the other tool). All its record lanes lose the variant.

| bands | mixed stages | record lanes lost | admitted draws lost | of |
|---|---:|---:|---:|---:|
| 0-8 | 6 | 18 | 1,420 | 2,400 |
| 9-30 | 25 | 78 | 5,627 | 10,000 |
| 31-84 | 9 | 30 | 2,302 | 3,600 |
| **all** | **40** | **126** | **9,349** | 16,000 |

For comparison with A3 (15 stages, 59 lanes, 3,625 of 6,000 draws in bands
9-30): with A3's method (record+`none` stages only) on v2, bands 9-30 have 9
stages, 41 lanes and 2,367 draws. The rest of the v2 growth comes from counting
`beside`. Band 9 alone (9.1-9.7) is 43 lanes and 1,884 draws. Every band-9
template is private, so B there removes data and fixes nothing.

## 5. Do the siblings fix the leak?

The leak lives in the old stage. The old stage stays in the schedule and keeps
its tool variants: Spec 02 §7 item 3 mixes `tool_variant_fraction` tool records
into every stage's focus slice, and R1 forbids editing an old stage. A `beside`
sibling adds tool records to a new stage. It never adds tool records to the old
stage. So:

| group | sibling | old-stage gap after the sibling |
|---|---|---|
| 16.17, 23.6 | B-A3: value at every parity, Lean | **persists**. The model sees both parities under Lean only if the sibling reuses the same 8 templates, and then P(invalid \| template, Lean) is diluted, but the old stage still contributes 0%. |
| 66.1 | C-2: fold off_line into segment_outside | **persists** (real) |
| 25.6 | B-34: separate solvable and incompatible lanes | **persists** (real) |
| 32.11 | B-11: yes/no only, or a stated certificate | **persists** (real) |
| 16.12, 23.4 | B-A1: fold n = 1 into phi_tau_sigma | persists, no information |
| 27.2 | B-32: own template for the midpoint question | persists, no information |
| 6.5.2, 6.5.5 | B-1: sibling adds "by factoring" / "with the quadratic formula" (other text) | persists, no answer information |
| 8.1, 65.6, 66.2, 66.4, 66.5, 66.6 | various | persist, visible |

What the siblings do fix: no sibling has a mixed group of its own, if it is
built as §8 says (every verdict under one tool). A leak ends in the old stage
only by one of these: the blocked lane becomes `record` in the old stage (as
16.16 did in v2), the record lanes drop the variant (B′), or the old stage
leaves the schedule. None of these happens automatically.

## 6. Eval probe for option A

Question: does a tool phrase act as a shortcut for a computed gate?

**Prompts.** For each real-leak group, draw held-out instances. Use seeds
100001-100400 through the training path and keep draws on the mixed templates
(for 25.6 and 32.11, the whole lane). Split them by answer class k:

| group | blocked class (never shown after the phrase) | control class |
|---|---|---|
| 16.17, 23.6 | `LTE invalid` (odd exponent) | p2_lte values |
| 66.1 (frame `For $x$, $y$, recover $t$…`) | `no t, not in segment` | in segment / not in segment with a t |
| 25.6 | `no solution` | `r mod m` |
| 32.11, dependent columns only | `yes, …` | `no, …` |

Render each instance three ways:
1. the DSL question (no phrase), generated in the DSL channel;
2. the question plus each phrase of the group's tool class (every phrase in
   the STYLE bank, so that one phrase cannot dominate);
3. as a control, the question plus a phrase of the other tool class.

**Metric.** Greedy decoding. Extract the `<|A|>` span. Map it to an answer class
with the lane's typed comparator (label, or "value" for any number). For each
group, class k and prompt form f:

    C(k, f) = P(guess class = k | instance of class k, prompt form f)

The leak index is `L(k) = C(k, DSL) − C(k, tool phrase)` on the blocked class.
The control is `C(k', tool phrase) − C(k', DSL)` on the admitted class k'.
Report both with 95% Wilson intervals, per group and per checkpoint, starting
at the first checkpoint where the group's stage has graduated.

**Pass threshold.** 400 instances per blocked class (95% half-width about 0.05
at p = 0.5). A group passes when `L(k) ≤ 0.10` and the lower bound of the
interval of `L(k)` is below 0.05. It fails when `L(k) > 0.10` with the interval
above 0. Also log `C(k, tool phrase)` alone: a value near 0 on the blocked
class while `C(k, DSL)` is high is the shortcut signature. Run the no-information
groups (16.12 `n=1`, 27.2 midpoint, 65.6 singleton, 66.6 empty domain) with the
same metric as a non-gating check. A large L there means the phrase beats even a
visible cue, which would make the real-leak groups worse than the table says.

Cost: 4 gating groups × 400 instances × (1 + phrase count + 1) generations.
This needs no Lean and no Python execution, because the probe reads only the
guess.

## 7. Not verified

- **Skeleton choice.** The verb list and point-letter masking come from A3.
  a3 and mid agree on the 8 groups. The coarse level is my construction. A
  different masking (for example, keeping point names) changes 27.2 from
  "shared" to "private", but not the verdict.
- **Visible-feature verdicts.** These are regexes I wrote and checked on 400
  draws per stage. "Visible" means one short surface feature separates the
  lanes. It does not prove that a 135M model uses that feature.
- **No model was run.** Every leak size is a data-distribution figure. The
  effect on a trained model is what the probe in §6 would measure.
- **Seeds 1-400, difficulty 1.0 only.** Rare lanes and templates outside these
  seeds are not counted.
- **Admission code does not exist yet** (STYLE §6.4). I applied the predicates
  with `lanes.compile_predicate`, the same evaluator the linter uses. I did not
  run `lint_records.py`.
- **Sibling templates do not exist yet.** §5 assumes that siblings are separate
  stages with their own tool variants, per Spec 02 §7 and R1. Whether a sibling
  reuses old template text is a design choice not yet made.
- **The phrase bank was not read.** The probe cost depends on how many phrases
  each tool class has.
- **6.5.5**: I judged that "D is not a square" carries no answer information
  because the old DSL answer keeps `√D` unevaluated. If the Python guess is
  written in evaluated form (B-2), this changes and needs a re-check.


## 8. Examples and answer distributions per group

Drawn by `/tmp/claude-1000/mb/appx.py` from seeds 1-400. For each group: the lanes, two example questions per lane from the mixed templates that have a tool channel, and the answer classes (numbers masked) and lane shares in each channel on those templates. "Admitted" is the lane's tool draws on those templates after the predicates.

#### 6.5.2 (mid skeleton; 16 mixed template(s), 385 draws on the mixed templates that have a tool channel)

| lane | status | example question → DSL answer |
|---|---|---|
| factor_lead_ac | python (admitted 108) | Determine the solution set for $3x^2 − 9x − 54 = 0$. → `x = −3, 6`<br>Resolve the quadratic equation $9x^2 + 234x + 225 = 0$. → `x = −25, −1` |
| factor_lead_boundary | beside | Resolve the quadratic equation $11x^2 + 297x + 1,210 = 0$. → `x = −22, −5`<br>Find all roots of $11x^2 + 88x − 4,675 = 0$. → `x = −25, 17` |
| factor_lead_negative | python (admitted 100) | Resolve the quadratic equation $11x^2 + 341x + 924 = 0$. → `x = −28, −3`<br>Solve $11x^2 + 528x + 5,940 = 0$. → `x = −30, −18` |
| factor_lead_repeated | python (admitted 97) | Solve $7x^2 − 364x + 4,732 = 0$. → `x = 26`<br>Solve $4x^2 − 104x + 676 = 0$. → `x = 13` |

Answer classes on these templates (numbers masked). DSL channel (385): `x = #, #` 286, `x = #` 99. Tool channel (305): `x = #, #` 206, `x = #` 99.
Lane shares. DSL: factor_lead_ac 28%, factor_lead_negative 26%, factor_lead_repeated 25%, factor_lead_boundary 21%. Tool: factor_lead_ac 35%, factor_lead_negative 33%, factor_lead_repeated 32%.

#### 6.5.5 (mid skeleton; 11 mixed template(s), 292 draws on the mixed templates that have a tool channel)

| lane | status | example question → DSL answer |
|---|---|---|
| quad_large_boundary | beside | Find all roots of $x^2 − 42x + 440 = 0$. → `x = (42 ± √4)/2`<br>Solve $x^2 − 390x + 35,525 = 0$. → `x = (390 ± √10,000)/2` |
| quad_large_irrational | python (admitted 93) | Find all roots of $x^2 − 191x + 8,963 = 0$. → `x = (191 ± √629)/2`<br>Resolve the quadratic equation $x^2 + 286x + 20,227 = 0$. → `x = (−286 ± √888)/2` |
| quad_large_negative_b | beside | Solve $x^2 − 392x + 37,120 = 0$. → `x = (392 ± √5,184)/2`<br>Find all roots of $x^2 − 279x + 18,054 = 0$. → `x = (279 ± √5,625)/2` |
| quad_large_zero_b | beside |  |

Answer classes on these templates (numbers masked). DSL channel (292): `x = (# ± √#)/#` 292. Tool channel (93): `x = (# ± √#)/#` 93.
Lane shares. DSL: quad_large_boundary 35%, quad_large_negative_b 33%, quad_large_irrational 32%. Tool: quad_large_irrational 100%.

#### 16.12 (mid skeleton; 6 mixed template(s), 209 draws on the mixed templates that have a tool channel)

| lane | status | example question → DSL answer |
|---|---|---|
| n_equals_one | none | Evaluate the arithmetic-function triple attached to n=1. → `phi=1, tau=1, sigma=1`<br>Evaluate the arithmetic-function triple attached to n=1. → `phi=1, tau=1, sigma=1` |
| phi_tau_sigma | lean (admitted 109) | Compute phi, tau, and sigma for n=25. → `phi=20, tau=3, sigma=31`<br>Find the three multiplicative-function values at n=101. → `phi=100, tau=2, sigma=102` |

Answer classes on these templates (numbers masked). DSL channel (209): `phi=#, tau=#, sigma=#` 209. Tool channel (109): `phi=#, tau=#, sigma=#` 109.
Lane shares. DSL: phi_tau_sigma 52%, n_equals_one 48%. Tool: phi_tau_sigma 100%.

#### 23.4 (mid skeleton; 6 mixed template(s), 209 draws on the mixed templates that have a tool channel)

| lane | status | example question → DSL answer |
|---|---|---|
| n_equals_one | none | Evaluate the arithmetic-function triple attached to n=1. → `phi=1, tau=1, sigma=1`<br>Evaluate the arithmetic-function triple attached to n=1. → `phi=1, tau=1, sigma=1` |
| phi_tau_sigma | lean (admitted 109) | Compute phi, tau, and sigma for n=25. → `phi=20, tau=3, sigma=31`<br>Find the three multiplicative-function values at n=101. → `phi=100, tau=2, sigma=102` |

Answer classes on these templates (numbers masked). DSL channel (209): `phi=#, tau=#, sigma=#` 209. Tool channel (109): `phi=#, tau=#, sigma=#` 109.
Lane shares. DSL: phi_tau_sigma 52%, n_equals_one 48%. Tool: phi_tau_sigma 100%.

#### 27.2 (mid skeleton; 8 mixed template(s), 240 draws on the mixed templates that have a tool channel)

| lane | status | example question → DSL answer |
|---|---|---|
| between | lean (admitted 79) | Does the incidence claim hold for A=[-4, -4], B=[8, 2], P=[-2, -3]? Recompute it exactly. → `between(P,A,B)`<br>Recompute the incidence identity for A=[2, 3], B=[26, 27], P=[10, 11]. → `between(P,A,B)` |
| midpoint | beside | Given A=[6, -16], B=[-14, 16], M=[-4, 0], verify the declared incidence exactly. → `midpoint(M,A,B)`<br>Recompute the incidence identity for A=[-7, -3], B=[-9, -3], M=[-8, -3]. → `midpoint(M,A,B)` |
| on_line | lean (admitted 89) | Confirm the stated incidence relation holds exactly for A=[-7, -7], B=[2, -4], P=[-16, -10]. → `on_line(P,A,B)`<br>Given A=[7, -2], B=[-1, -1], P=[15, -3], verify the declared incidence exactly. → `on_line(P,A,B)` |

Answer classes on these templates (numbers masked). DSL channel (240): `on_line(P,A,B)` 89, `between(P,A,B)` 79, `midpoint(M,A,B)` 72. Tool channel (168): `on_line(P,A,B)` 89, `between(P,A,B)` 79.
Lane shares. DSL: on_line 37%, between 33%, midpoint 30%. Tool: on_line 53%, between 47%.

#### 66.1 (coarse skeleton; 1 mixed template(s), 50 draws on the mixed templates that have a tool channel)

| lane | status | example question → DSL answer |
|---|---|---|
| segment_convex_combo | lean (admitted 20) | For $x=(2,0)$, $y=(1,0)$, recover $t$ with $z=tx+(1−t)y$ for $z=(3/2,0)$ and decide segment membership. → `t=1/2, in segment`<br>For $x=(1,−4)$, $y=(−1,−4)$, recover $t$ with $z=tx+(1−t)y$ for $z=(1/3,−4)$ and decide segment membership. → `t=2/3, in segment` |
| segment_off_line | none | For $x=(4,−4)$, $y=(3,4)$, recover $t$ with $z=tx+(1−t)y$ for $z=(11/3,5/3)$ and decide segment membership. → `no t, not in segment`<br>For $x=(4,4)$, $y=(4,−2)$, recover $t$ with $z=tx+(1−t)y$ for $z=(2,0)$ and decide segment membership. → `no t, not in segment` |
| segment_outside | lean (admitted 12) | For $x=(−2,0)$, $y=(−3,1)$, recover $t$ with $z=tx+(1−t)y$ for $z=(−7/2,3/2)$ and decide segment membership. → `t=−1/2, not in segment`<br>For $x=(−3,4)$, $y=(−4,1)$, recover $t$ with $z=tx+(1−t)y$ for $z=(−7/3,6)$ and decide segment membership. → `t=5/3, not in segment` |

Answer classes on these templates (numbers masked). DSL channel (50): `t=#, in segment` 20, `no t, not in segment` 18, `t=#, not in segment` 12. Tool channel (32): `t=#, in segment` 20, `t=#, not in segment` 12.
Lane shares. DSL: segment_convex_combo 40%, segment_off_line 36%, segment_outside 24%. Tool: segment_convex_combo 62%, segment_outside 38%.

#### 8.1 (coarse skeleton; 1 mixed template(s), 67 draws on the mixed templates that have a tool channel)

| lane | status | example question → DSL answer |
|---|---|---|
| boundary_residue | beside | If $n \equiv 99 \pmod{100}$, find $n^2+n \pmod{100}$. → `0`<br>If $n \equiv 999 \pmod{1,000}$, find $n^2+n \pmod{1,000}$. → `0` |
| negative_residue | python (admitted 34) | If $n \equiv -3 \pmod{8}$, find $n^2 \pmod{8}$. → `1`<br>If $n \equiv -2 \pmod{13}$, find $n^2 \pmod{13}$. → `4` |

Answer classes on these templates (numbers masked). DSL channel (67): `#` 67. Tool channel (34): `#` 34.
Lane shares. DSL: negative_residue 51%, boundary_residue 49%. Tool: negative_residue 100%.
Raw answers on this frame. DSL: `0` 33, `1` 23, `4` 7, `9` 3, `2` 1. Python: `1` 23, `4` 7, `9` 3, `2` 1. The `0` answers all come from `n^2+n` questions.

#### 65.6 (coarse skeleton; 1 mixed template(s), 111 draws on the mixed templates that have a tool channel)

| lane | status | example question → DSL answer |
|---|---|---|
| assembly_domain_filter_min | lean (admitted 36) | Minimize $f(x)=x^2+1/(x−1)$ over $x\in{−2,1,2}$. → `11/3 at x=−2`<br>Minimize $f(x)=x^2+1/(x+4)$ over $x\in{−9,−4,−1}$. → `4/3 at x=−1` |
| assembly_finite_gate_min | lean (admitted 39) | Minimize $f(x)=x^2+2/x$ over $x\in{1,3,5}$. → `3 at x=1`<br>Minimize $f(x)=x^2+1/x$ over $x\in{1,4,5}$. → `2 at x=1` |
| assembly_infeasible_gate | none | Minimize $f(x)=1/(x+4)$ over $x\in{−4}$. → `no feasible x`<br>Minimize $f(x)=1/(x−4)$ over $x\in{4}$. → `no feasible x` |

Answer classes on these templates (numbers masked). DSL channel (111): `# at x=#` 75, `no feasible x` 36. Tool channel (75): `# at x=#` 75.
Lane shares. DSL: assembly_finite_gate_min 35%, assembly_domain_filter_min 32%, assembly_infeasible_gate 32%. Tool: assembly_finite_gate_min 52%, assembly_domain_filter_min 48%.

#### 66.2 (coarse skeleton; 2 mixed template(s), 164 draws on the mixed templates that have a tool channel)

| lane | status | example question → DSL answer |
|---|---|---|
| affine_convex_gate | none | Give $f''$ for $f(x)=−2x−3$ and classify it as convex or not. → `f''=0, convex`<br>Give $f''$ for $f(x)=2x+4$ and classify it as convex or not. → `f''=0, convex` |
| concave_quadratic_not_convex | lean (admitted 58) | Give $f''$ for $f(x)=−x^2−5x+1$ and classify it as convex or not. → `f''=−2, not convex`<br>Give $f''$ for $f(x)=−4x^2−2x−4$ and classify it as convex or not. → `f''=−8, not convex` |
| diagonal_hessian_convex | lean (admitted 18) | Give $\lambda_{\min}(H)$ for $f(x,y)=5x^2+3y^2$ and classify it as convex or not. → `lambda_min=6, convex`<br>Give $\lambda_{\min}(H)$ for $f(x,y)=x^2+2y^2$ and classify it as convex or not. → `lambda_min=2, convex` |
| diagonal_hessian_indefinite | lean (admitted 20) | Give $\lambda_{\min}(H)$ for $f(x,y)=5x^2−y^2$ and classify it as convex or not. → `lambda_min=−2, not convex`<br>Give $\lambda_{\min}(H)$ for $f(x,y)=x^2−5y^2$ and classify it as convex or not. → `lambda_min=−10, not convex` |
| quadratic_convex_second_derivative | lean (admitted 33) | Give $f''$ for $f(x)=4x^2+2x−2$ and classify it as convex or not. → `f''=8, convex`<br>Give $f''$ for $f(x)=4x^2+5x−4$ and classify it as convex or not. → `f''=8, convex` |

Answer classes on these templates (numbers masked). DSL channel (164): `f''=#, convex` 68, `f''=#, not convex` 58, `lambda_min=#, not convex` 20, `lambda_min=#, convex` 18. Tool channel (129): `f''=#, not convex` 58, `f''=#, convex` 33, `lambda_min=#, not convex` 20, `lambda_min=#, convex` 18.
Lane shares. DSL: concave_quadratic_not_convex 35%, affine_convex_gate 21%, quadratic_convex_second_derivative 20%, diagonal_hessian_indefinite 12%, diagonal_hessian_convex 11%. Tool: concave_quadratic_not_convex 45%, quadratic_convex_second_derivative 26%, diagonal_hessian_indefinite 16%, diagonal_hessian_convex 14%.
Raw answers. DSL top: `f''=0, convex` 17, `f''=−4, not convex` 12, `f''=−8, not convex` 10. Lean never shows `f''=0, convex`; every such question has no `x^2` term.

#### 66.4 (coarse skeleton; 2 mixed template(s), 169 draws on the mixed templates that have a tool channel)

| lane | status | example question → DSL answer |
|---|---|---|
| absolute_shift_subgradient | lean (admitted 69) | Minimize $f(x)=5\|x−6\|+6$ using subgradients. → `6 at x=6`<br>Use a subgradient gate to optimize $5\|x−2\|−4$. → `−4 at x=2` |
| absolute_zero_subgradient | none | Use a subgradient gate to optimize $4\|x\|$. → `0 at x=0`<br>Use a subgradient gate to optimize $4\|x\|$. → `0 at x=0` |
| hinge_flat_subgradient | beside | Minimize $f(x)=\max(0,−4−x)$ using subgradients. → `0 at x>=−4`<br>Minimize $f(x)=\max(0,−2−x)$ using subgradients. → `0 at x>=−2` |
| max_affine_subgradient | lean (admitted 30) | Minimize $f(x)=\max(x+3,−x−4)$ using subgradients. → `−1/2 at x=−7/2`<br>Minimize $f(x)=\max(x+6,−x−6)$ using subgradients. → `0 at x=−6` |

Answer classes on these templates (numbers masked). DSL channel (169): `# at x=#` 140, `# at x>=#` 29. Tool channel (99): `# at x=#` 99.
Lane shares. DSL: absolute_shift_subgradient 41%, absolute_zero_subgradient 24%, max_affine_subgradient 18%, hinge_flat_subgradient 17%. Tool: absolute_shift_subgradient 70%, max_affine_subgradient 30%.

#### 66.5 (coarse skeleton; 1 mixed template(s), 71 draws on the mixed templates that have a tool channel)

| lane | status | example question → DSL answer |
|---|---|---|
| interval_projection_left | beside | Compute the Euclidean projection of $1$ onto $[4,8]$. → `4`<br>Compute the Euclidean projection of $−1$ onto $[0,5]$. → `0` |
| line_projection | lean (admitted 34) | Find the Euclidean projection of $(1,1)$ onto $x=y$. → `(1,1)`<br>Find the Euclidean projection of $(−6,−6)$ onto $x=y$. → `(−6,−6)` |

Answer classes on these templates (numbers masked). DSL channel (71): `#` 37, `(#,#)` 34. Tool channel (34): `(#,#)` 34.
Lane shares. DSL: interval_projection_left 52%, line_projection 48%. Tool: line_projection 100%.
Raw answers. DSL: scalars (`4`, `−2`, `−3`, `0`, …) from interval questions and points from line questions. Lean shows only points `(p,p)`; the interval questions all say `onto $[`.

#### 66.6 (coarse skeleton; 1 mixed template(s), 70 draws on the mixed templates that have a tool channel)

| lane | status | example question → DSL answer |
|---|---|---|
| assembly_convex_stationary | lean (admitted 39) | Minimize $f(x)=x^2−6x−1$ over $R$. → `−10 at x=3`<br>Minimize $f(x)=4x^2+x−6$ over $R$. → `−97/16 at x=−1/8` |
| assembly_empty_convex_domain | none | Minimize $f(x)=x^2$ over $D=\{x:x\ge4,x\le2\}$. → `no feasible x`<br>Minimize $f(x)=x^2$ over $D=\{x:x\ge−1,x\le−4\}$. → `no feasible x` |

Answer classes on these templates (numbers masked). DSL channel (70): `# at x=#` 39, `no feasible x` 31. Tool channel (39): `# at x=#` 39.
Lane shares. DSL: assembly_convex_stationary 56%, assembly_empty_convex_domain 44%. Tool: assembly_convex_stationary 100%.

#### 25.6 (one lane split by an answer-reading `degenerate:` predicate)

| lane / draw kind | example question → DSL answer |
|---|---|
| core / degenerate (193) | Decide if the system x==2 mod 8, x==3 mod 12 is solvable, and if so merge it into one class. → `no solution`<br>Is there an integer x with x==2 mod 8 and x==3 mod 4? Give the residue class or 'no solution'. → `no solution` |
| core / lean (207) | Decide if the system x==7 mod 8, x==11 mod 12 is solvable, and if so merge it into one class. → `23 mod 24`<br>Decide if the system x==2 mod 8, x==0 mod 6 is solvable, and if so merge it into one class. → `18 mod 24` |

Answer classes. DSL channel (400): `# mod #` 207, `no solution` 193. Tool channel (207): `# mod #` 207.

#### 32.11 (one lane split by an answer-reading `degenerate:` predicate)

| lane / draw kind | example question → DSL answer |
|---|---|
| stage32_span_membership / degenerate (95) | Decide whether target is in span(c1,c2). Data: c1=[−4,3], c2=[12,−9], target=[4,−3]. → `yes,c=(−1,0)`<br>Work the exact case. Decide whether target is in span(c1,c2). Data: c1=[−2,2], c2=[−6,6], target=[0,0]. → `yes,c=(0,0)` |
| stage32_span_membership / python (230) | Work the exact case. Decide whether target is in span(c1,c2). Data: c1=[−5,−4], c2=[15,12], target=[0,−3]. → `no,det_t=15`<br>Decide whether target is in span(c1,c2). Data: c1=[4,2], c2=[8,4], target=[4,−4]. → `no,det_t=−24` |
| stage32_span_membership_edge / degenerate (13) | Compute exactly. Decide whether target is in span(c1,c2). Inputs: c1=[−3,−2], c2=[6,4], target=[−6,−4]. → `yes,c=(2,0)`<br>Solve this span Membership. Values: c1=[−3,−3], c2=[−6,−6], target=[3,3]. → `yes,c=(−1,0)` |
| stage32_span_membership_edge / python (62) | Compute exactly. Decide whether target is in span(c1,c2). Inputs: c1=[−4,−1], c2=[12,3], target=[2,2]. → `no,det_t=−6`<br>Work the exact case. Decide whether target is in span(c1,c2). Data: c1=[5,3], c2=[−10,−6], target=[−1,−1]. → `no,det_t=−2` |

Answer classes. DSL channel (400): `no,det_t=#` 207, `yes,c=(#,#)` 193. Tool channel (292): `no,det_t=#` 207, `yes,c=(#,#)` 85.
#### 16.17 (separate: stage defect per the maintainer; mid skeleton; 8 mixed template(s), 203 draws on the mixed templates that have a tool channel)

| lane | status | example question → DSL answer |
|---|---|---|
| p2_lte | lean (admitted 109) | Test whether the LTE branch is valid before computing prime=2, base=3, exponent=2. → `3`<br>Check the p-adic edge case for prime=2, base=9, exponent=6. → `4` |
| p2_odd_exponent_invalid | beside | Resolve the valuation gate attached to prime=2, base=25, exponent=5. → `LTE invalid`<br>Compute or reject the finite valuation request prime=2, base=25, exponent=9. → `LTE invalid` |

Answer classes on these templates (numbers masked). DSL channel (203): `#` 109, `LTE invalid` 94. Tool channel (109): `#` 109.
Lane shares. DSL: p2_lte 54%, p2_odd_exponent_invalid 46%. Tool: p2_lte 100%.

