# Trace family: `optimization.foundations_convex`, convex sets, curvature, projection

Status: standardized to [STYLE.md](../STYLE.md) v2.1 (2026-09-26); every record below passes `lint_records.py`.

Op lanes: migrated (W-LA, Spec 03 T-607, 2026-10-01). Every lane block below states `op:` lines (STYLE §8.5; Lean value ops in `ops/lean_analysis.py`, Lean verdict ops in `ops/lean_analysis_verdict.py`) or `why-raw:` naming the op it misses, except a `beside` lane (§6.3: not admissible data). A statement, proof or program quoted in the prose below describes the template lane the op lane replaced; the records are re-rendered from the op lanes. W-TR (T-608, 2026-10-06) moved 66.1 `halfspace_membership_in`/`_out` to the verdict op `halfspace_margin`: the transcriber now reads `D=\{z:ax+by\le c\}` as the `SetBuilder` atom. The template block is pinned in `tests/tool_records/ops/fixtures/lean_template_lanes_65_66.md`.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Pilot author: Design-12-optimization (2026-09-25). Standardized by: Std-65 (v1, 2026-09-26), G8 (v2, 2026-09-26), W2F (v2.1, 2026-09-26). Measured at `40499c6`, SmolLM2-135M tokenizer.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file. Every record,
program and proof in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py <this file>`; a file is
done only when that command prints `SUMMARY PASS`.

Companion file: [foundations-convex.md](foundations-convex.md) (65.1-65.6,
66.3, 66.4, 66.6). Its §9 conventions F-1 to F-5 are optimization-specific and
do not apply here; this file's own are in §9.

## 1. Substages covered

All in `src/olympiad_data/generators/optimization/foundations_convex.py`.

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 66.1 | convex set membership | `ConvexSetMembership66_1` (:1628) | box and halfspace margin plus a verdict; segment parameter `t` plus a verdict |
| 66.2 | convex function gates | `ConvexFunctionGates66_2` (:1907) | `f''` plus a verdict (1-D); `lambda_min` of a diagonal Hessian plus a verdict (2-D); convexity region of a cubic |
| 66.5 | projection onto convex sets | `ProjectionConvexSets66_5` (:2304) | clamp to an interval or a box; projection onto `x=y` or `ax+by=r` |

The other nine substages of the module are in the companion file: they all
answer an optimum `value at x=...`.

Coverage (STYLE.md §8.3): every lane of these substages in seeds 1-400. The
module is split, so the block names both the module and its substages here.

```coverage
module: optimization/foundations_convex.py
stages: 66.1 66.2 66.5
stage | lane | tool | status | note
66.1 | box_membership_in | lean | record | template group (every template) with box_membership_out (record): the verdict is a hidden draw (§6); one lane block (§5)
66.1 | box_membership_out | lean | record | template group (every template) with box_membership_in (record)
66.1 | halfspace_membership_in | lean | record | template group (every template) with halfspace_membership_out (record): one lane block (§5)
66.1 | halfspace_membership_out | lean | record | template group (every template) with halfspace_membership_in (record)
66.1 | segment_convex_combo | lean | record | two templates excluded by `exclude:` predicates (§8 C-1); one lane block with segment_outside (§5); mixed template group `For $, $, recover $ with $ for $ and decide segment membership.` with segment_outside (record) and segment_off_line (none)
66.1 | segment_off_line | lean | none | fold into segment_outside (§8 C-2); mixed template group `For $, $, recover $ with $ for $ and decide segment membership.` (record lanes segment_convex_combo, segment_outside)
66.1 | segment_outside | lean | record | two templates excluded by `exclude:` predicates (§8 C-1); mixed template group `For $, $, recover $ with $ for $ and decide segment membership.` with segment_convex_combo (record) and segment_off_line (none)
66.2 | affine_convex_gate | lean | none | fold into quadratic_convex_second_derivative (§8 C-3); mixed template groups `Give $ for $ and classify it as convex or not.` (record lanes concave_quadratic_not_convex, quadratic_convex_second_derivative, diagonal_hessian_convex, diagonal_hessian_indefinite) and `Use $ to decide convexity of $, reporting $.` (record lanes concave_quadratic_not_convex, quadratic_convex_second_derivative)
66.2 | concave_quadratic_not_convex | lean | record | one lane block with quadratic_convex_second_derivative (§5); mixed template groups with affine_convex_gate (none), see its row
66.2 | cubic_convex_region | lean | record |
66.2 | diagonal_hessian_convex | lean | record | one lane block with diagonal_hessian_indefinite (§5); mixed template group `Give $ for $ and classify it as convex or not.` with affine_convex_gate (none); over 512: up to 560 tokens over seeds 1-400; the statement alone is about 140 tokens (IsLeast over the unit-circle second directional derivatives, and ConvexOn of the uncurried f), and the proof needs the second derivative along every direction (h2 through iteratedDeriv_const_mul_field) plus a two-point convexity argument; the HasDerivAt-chain form measured 779-810 and the old simp form did not kernel-check on every shape, so no shorter faithful form was found
66.2 | diagonal_hessian_indefinite | lean | record | mixed template group `Give $ for $ and classify it as convex or not.` with affine_convex_gate (none); over 512: up to 539 tokens over seeds 1-400; the statement alone is about 140 tokens (IsLeast over the unit-circle second directional derivatives, and ConvexOn of the uncurried f), and the proof needs the second derivative along every direction (h2 through iteratedDeriv_const_mul_field) plus a midpoint counterexample along the negative axis; the HasDerivAt-chain form measured 779-810 and the old simp form did not kernel-check on every shape, so no shorter faithful form was found
66.2 | quadratic_convex_second_derivative | lean | record | mixed template groups with affine_convex_gate (none), see its row
66.5 | box_projection | lean | record |
66.5 | hyperplane_projection | lean | record |
66.5 | interval_projection_left | lean | beside | every draw has z left of the interval, so the answer is always the left endpoint (§8 C-6)
66.5 | line_projection | lean | record |
```

Counts: 17 lanes; 14 `record`, 1 `beside`, 2 `none`.

## 2. Tool

`lean` for every lane that has a record (STYLE.md §6.1, probe bands 31-84).
Every lane passes the probe: the Lean statement states the question's property
(margin as the minimum slack, the segment equation, `iteratedDeriv 2`,
`ConvexOn`, the least Hessian eigenvalue as the least second directional
derivative, the Euclidean projection as the unique minimizer of distance), pins
the value (its `u` checks), and kernel-checks on every clean draw of seeds
1-400.

The pilot sent 66.2 to Python because its Hessian records were 759-825 tokens.
Under R5 and R9 length does not fail the probe, so the Hessian lanes are `lean`.
The proof of G-6 (§9) puts every Hessian record at 358-379 tokens.

Template groups (STYLE.md §6.1). The verdict lanes come in pairs that share
every question template (box and halfspace in/out, convex/not convex, the
three segment lanes), so the question cannot tell them apart. In bands 31-84 a
template group is `lean` only when every lane in it passes the probe, and each
does: the two `none` lanes are folds whose outcome form kernel-checks on every
draw. The coverage notes name each template group that mixes a `record` lane
with a `none` lane (the M-9 list): the segment template group
(`segment_off_line`) and the two 66.2 `f''` template groups
(`affine_convex_gate`). No status changed for M-9.

`segment_off_line` changed from `record` (v1, a `polarity` record) to `none`,
fold into `segment_outside` (§8 C-2). Its answer is `no t, not in segment` in
57/57 draws, so as a lane of its own it is a constant answer, which STYLE.md
§6.2 and L56 reject. The merged lane has a pinning statement for the "no t"
outcome (its §5 note), checked on all 18 clean draws.

Probe method as in the companion file §2 (scratch compiler
`/tmp/claude-1000/wave2/W2F/gen_v21.py`; the bodies of this file's lanes are
byte-identical to v2's on all 915 clean draws, and the sweep was re-run for
v2.1, `t` and `u` per draw batched per lane,
`lean_check.sh` on the 3070, no error, no warning other than an unused binder
name, standard axioms only; templates and hints checked by the linter's
matcher on every clean draw).

| substage | lane | status | `t` and `u`, all clean draws in seeds 1-400 | v2.1 tokens, min / median / max | v2 max | v1 max |
|---|---|---|---|---|---|---|
| 66.1 | box_membership_in | record | 69/69 and 69/69 | 155 / 163 / 190 | 190 | 193 |
| 66.1 | box_membership_out | record | 61/61 and 61/61 | 156 / 164 / 188 | 188 | 192 |
| 66.1 | halfspace_membership_in | record | 52/52 and 52/52 | 136 / 148.5 / 157 | 157 | 181 |
| 66.1 | halfspace_membership_out | record | 59/59 and 59/59 | 140 / 149 / 161 | 161 | 184 |
| 66.1 | segment_convex_combo | record | 20/20 and 20/20 | 260 / 269 / 277 | 277 | 279 |
| 66.1 | segment_off_line | none | none (fold): `no t` form 18/18 | - | - | - |
| 66.1 | segment_outside | record | 12/12 and 12/12 | 299 / 308 / 316 | 316 | 318 |
| 66.2 | affine_convex_gate | none | none (fold): host lane's form 49/49 | - | - | - |
| 66.2 | concave_quadratic_not_convex | record | 76/76 and 76/76 | 417 / 438 / 450 | 450 | 493 |
| 66.2 | cubic_convex_region | record | 92/92 and 92/92 | 391 / 443 / 466 | 466 | 495 |
| 66.2 | diagonal_hessian_convex | record | 60/60 and 60/60 | 367 / 374 / 379 | 379 | 382 |
| 66.2 | diagonal_hessian_indefinite | record | 67/67 and 67/67 | 358 / 370 / 376 | 376 | 379 |
| 66.2 | quadratic_convex_second_derivative | record | 56/56 and 56/56 | 401 / 423.5 / 436 | 436 | 456 |
| 66.5 | box_projection | record | 100/100 and 100/100 | 455 / 461 / 471 | 471 | 477 |
| 66.5 | hyperplane_projection | record | 94/94 and 94/94 | 376 / 412.5 / 429 | 429 | 466 |
| 66.5 | interval_projection_left | beside | beside record only (§5), `t` and `u` pass | 261 (the one record) | 279 | - |
| 66.5 | line_projection | record | 97/97 and 97/97 | 361 / 391 / 404 | 404 | 400 |

`segment_convex_combo` and `segment_outside` have only 20 and 12 clean draws
in seeds 1-400 (§8 C-1 excludes two of the three templates). No record is over
512 tokens; the largest is 66.5 `box_projection` at 471.

v2.1 changes no body of this file except the 66.5 beside record (the numeral
`z = -1` is written in place, STYLE.md §4.3 v2.1: 279 to 261 tokens), so every
record lane has the v2 token counts. What changed is the lane blocks: the
lanes of one template group share one block (STYLE.md §5.3, L53: box in/out,
halfspace in/out, the two segment lanes, the two `f''` value lanes, the two
Hessian lanes), and a literal or a hole in argument position is one `#(k)` or
`?(k)` slot. The 14 record lanes had 106 `signature:` templates in v2; the 9
v2.1 blocks have 75 (76 `signature:` lines with the beside block; v2: 107).

Why some lanes changed size in v2. 66.1: a set used once is written in place
(STYLE.md §4.3), so the membership lanes shrank (median 185 to 163 for
`box_membership_in`). 66.2: the value variable of the Hessian set is `v`
(STYLE.md §5.6); the `f''` region lane writes `f` in place (it occurs
once); the two `f''` value lanes prove the first derivative for `f` itself
through `h1 ▸`, so the function literal is written once (REVIEW-1 M-7; max
493 to 450 and 456 to 436). 66.5: `z` and `D` are binders in every record (each occurs twice), and
the hyperplane hint is one linear form, `sq_nonneg (b * q1 - a * q2 - k)`, in
place of the difference of two centred terms (max 466 to 429).

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds ... --payload`
(re-checked against the live draws of seeds 1-400: every record and token count
below is byte-identical). Seeds 5 (66.1, 66.5) and 9 (66.5) reach the segment,
line and hyperplane lanes. `cert_payload` is `None` on every draw. Note that
66.1 seed 5 uses a template §8 C-1 excludes, so it has no tool record.

66.1 seed 1, `tokens 213`:
```text
For the box $4\le x\le5$, $−1\le y\le0$, give the constraint margin of $z=(0,−1)$ and decide membership.
<|S|>
<|0|> $D=[4,5]x[−1,0]$
<|1|> $z=(0,−1)$
<|2|> $s=(z_1−x_1,x_2−z_1,z_2−y_1,y_2−z_2)$
<|3|> $s_1=0−4=−4$
<|4|> $s_2=5−0=5$
<|5|> $s_3=−1−(−1)=0$
<|6|> $s_4=0−(−1)=1$
<|7|> $margin=min(−4,5,0,1)=−4$
<|8|> $−4<0$
<|9|> $z notin D$
<|/S|>
<|A|>
margin=−4, not in D
<|/A|>
```

66.1 seed 2, `tokens 234`:
```text
Test segment membership of $(−7/2,−2)$ between $(−4,−3)$ and $(−3,1)$ by solving for $t$.
<|S|>
<|0|> $x=(−4,−3)$
<|1|> $y=(−3,1)$
<|2|> $z=(−7/2,−2)$
<|3|> $t=(z_1−y_1)/(x_1−y_1)$
<|4|> $t=(−7/2−(−3))/(−4−(−3))$
<|5|> $t=(−1/2)÷(−1)=1/2$
<|6|> $t·x_2+(1−t)·y_2=(1/2)·(−3)+(1/2)·1$
<|7|> $=−3/2+1/2$
<|8|> $=−1$
<|9|> $−1!=z_2=−2$
<|0|> $t=none$
<|1|> $z notin [x,y]$
<|/S|>
<|A|>
no t, not in segment
<|/A|>
```

66.1 seed 5, `tokens 230`:
```text
Test segment membership of $(8/3,−7/3)$ between $(0,1)$ and $(4,−4)$ by solving for $t$.
<|S|>
<|0|> $x=(0,1)$
<|1|> $y=(4,−4)$
<|2|> $z=(8/3,−7/3)$
<|3|> $t=(z_1−y_1)/(x_1−y_1)$
<|4|> $t=(8/3−4)/(0−4)$
<|5|> $t=(−4/3)÷(−4)=1/3$
<|6|> $t·x_2+(1−t)·y_2=(1/3)·1+(2/3)·(−4)$
<|7|> $=1/3−8/3$
<|8|> $=−7/3$
<|9|> $−7/3=z_2$
<|0|> $0<=1/3<=1$
<|1|> $z in [x,y]$
<|/S|>
<|A|>
t=1/3, in segment
<|/A|>
```

66.2 seed 1, `tokens 181`:
```text
Give the region where $f(x)=−3x^3−2x^2−4x+2$ satisfies $f''\ge0$.
<|S|>
<|0|> $f(x)=−3x^3−2x^2−4x+2$
<|1|> $f'(x)=−9x^2−4x−4$
<|2|> $f''(x)=−18x−4$
<|3|> $−18x−4>=0$
<|4|> $−18x>=4$
<|5|> $6a=−18<0$
<|6|> $x<=4÷(−18)=−2/9$
<|7|> $convex on (−inf,−2/9]$
<|/S|>
<|A|>
convex on (−inf,−2/9]
<|/A|>
```

66.2 seed 2, `tokens 101`:
```text
Give $f''$ for $f(x)=−x^2−5x+1$ and classify it as convex or not.
<|S|>
<|0|> $f(x)=−x^2−5x+1$
<|1|> $f'(x)=−2x−5$
<|2|> $f''(x)=−2$
<|3|> $−2<0$
<|4|> $not convex$
<|/S|>
<|A|>
f''=−2, not convex
<|/A|>
```

66.2 seed 3, `tokens 138`:
```text
For $f(x,y)=2x^2+3y^2$, give the smallest Hessian eigenvalue and whether $f$ is convex.
<|S|>
<|0|> $f(x,y)=2x^2+3y^2$
<|1|> $f_xx=2·2=4, f_yy=2·3=6, f_xy=0$
<|2|> $H=diag(4,6)$
<|3|> $lambda(H)={4,6}$
<|4|> $lambda_min=4>=0$
<|5|> $convex$
<|/S|>
<|A|>
lambda_min=4, convex
<|/A|>
```

66.5 seed 1, `tokens 109`:
```text
Find $\Pi_D(7,2)$ for $D=[4,5]\times[−1,0]$.
<|S|>
<|0|> $D=[4,5]x[−1,0]$
<|1|> $z=(7,2)$
<|2|> $clamp(7,4,5)=5$
<|3|> $clamp(2,−1,0)=0$
<|4|> $Pi_D(z)=(5,0)$
<|/S|>
<|A|>
(5,0)
<|/A|>
```

66.5 seed 2, `tokens 80`:
```text
Project $z=−7$ onto the interval $[−4,−2]$.
<|S|>
<|0|> $D=[−4,−2]$
<|1|> $z=−7$
<|2|> $clamp(−7,−4,−2)=−4$
<|3|> $Pi_D(z)=−4$
<|/S|>
<|A|>
−4
<|/A|>
```

66.5 seed 5, `tokens 135`:
```text
Compute $\Pi_{x=y}(5,−1)$ exactly.
<|S|>
<|0|> $D={x=y}$
<|1|> $z=(5,−1)$
<|2|> $t=(5−1)/2$
<|3|> $t=4÷2=2$
<|4|> $p=(t,t)$
<|5|> $p=(2,2)$
<|6|> $z−p=(5−2,−1−2)$
<|7|> $z−p=(3,−3)$
<|8|> $(z−p).(1,1)=3−3=0$
<|/S|>
<|A|>
(2,2)
<|/A|>
```

66.5 seed 9, `tokens 277`:
```text
Compute the affine hyperplane projection of $(−4,−4)$ onto $3x+2y=−2$.
<|S|>
<|0|> $D={3x+2y=−2}$
<|1|> $z=(−4,−4)$
<|2|> $a=(3,2)$
<|3|> $a.z=3·(−4)+2·(−4)$
<|4|> $a.z=−12−8=−20$
<|5|> $a.z−r=−20−(−2)=−18$
<|6|> $a.a=3^2+2^2=13$
<|7|> $s=−18÷13=−18/13$
<|8|> $p_1=−4−(−18/13)·3=2/13$
<|9|> $p_2=−4−(−18/13)·2=−16/13$
<|0|> $p=(2/13,−16/13)$
<|1|> $a.p=3·2/13+2·(−16/13)=−2=r$
<|/S|>
<|A|>
(2/13,−16/13)
<|/A|>
```

## 4. Instance and IR

| lane | facts | relations | answer |
|---|---|---|---|
| box margin | `z`, `x1, x2, y1, y2` | `m := min(z1-x1, x2-z1, z2-y1, y2-z2)`, `in := m >= 0` (`pred`) | `margin=m, in D` / `margin=m, not in D` |
| halfspace margin | `z`, `a, b, r` | `m := r - (a z1 + b z2)`, `in := m >= 0` | same |
| segment | `x, y, z` | `i :=` first coordinate where `x, y` differ, `t := (z_i - y_i) / (x_i - y_i)`, `on := t x_j + (1-t) y_j = z_j`, `in := 0 <= t <= 1` | `t=..., in segment` / `t=..., not in segment` / `no t, not in segment` |
| `f''` | `f := SymExpr` | `k := diff(f, x, 2)` (`sym`) | `f''=k, convex` / `f''=k, not convex` |
| Hessian | `f := SymExpr` in x, y | `k := min eigenvals(hessian(f))` (`sym`) | `lambda_min=k, convex` / `..., not convex` |
| cubic region | `f := SymExpr` | `g := diff(f, x, 2)`, `t := solve(g)`, `up := diff(g) > 0` | `convex on [t,inf)` / `convex on (-inf,t]` |
| interval projection | `z, lo, hi` | `p := min(max(z, lo), hi)` | `p` |
| box projection | `z, x1..y2` | clamp per coordinate | `(p1,p2)` |
| line `x=y` | `z` | `t := (z1+z2)/2` | `(t,t)` |
| hyperplane | `z, a, b, r` | `s := (a.z - r) / (a.a)`, `p := z - s a` | `(p1,p2)` |

`answer_type` and comparator (STYLE.md §7): the projections are `type: tuple`
(`int` for the interval); the margin, segment and curvature answers are
`type: record` with a `read:` pattern that captures the value and fixes the
verdict text of the lane (`margin=$0, not in D => $0`); the verdict itself is
the polarity of the statement (`∈`/`∉`, `ConvexOn`/`¬ConvexOn`), fixed text
of the lane's templates and checked by the kernel.

Migration: parameters exist only inside the draws: 66.1 `_draw_box` :1693
(`x1, x2, y1, y2, zx, zy`), `_draw_halfspace` :1735 (`a, b, zx, zy, r`),
`_draw_segment` :1770 (`x0, y0, t, z`, `solve_idx`); 66.2 `_draw_quadratic`
:1969 (`a, b, c`), `_draw_affine` :1994 (`b, c`), `_draw_diagonal` :2010 (`p,
q`), `_draw_cubic_region` :2043 (`a, b, c, d`); 66.5 :2322 (`lo, hi, z`), :2338
(box, `zx, zy`), :2368 (`zx, zy`), :2402 (`a, b, r, zx, zy`). Each draw must
also expose its template index (for the §8 C-1 exclusion). New `sym`
operations: `diff` of order 2, `hessian`, `eigenvals`.

## 5. Tool records

Rendered by `scripts/trace_design/make_record.py`, checked by
`scripts/trace_design/lint_records.py`, as in the companion file §5. Each record
lane has its representative record (the pilot's §3 seed where clean, else the
first clean seed) and, when it differs, its largest record in seeds 1-400 by
token count. There are no controls: the lane's `u` proves that the statement
pins the value (STYLE.md §5.4). The verdict of a membership, segment or
curvature record is fixed text of its template (`∈` or `∉`, `ConvexOn` or
`¬ConvexOn`, `Set.Ici` or `Set.Iic`). The two verdict lanes of a template group
share one lane block (STYLE.md §5.3, L53), which lists the templates of both
verdicts. Both are value outcomes: the hole is the margin, `t`, `f''` or
`lambda_min`, and the statement with the wrong verdict text is false at the
instance, so Lean rejects it.

Each lane block lists the fewest `signature:` templates that match every clean
draw of its lanes in seeds 1-400 (binder order and coefficient shapes; a sign
between two terms is one `@k` slot; a literal or hole in argument position is
one `#(k)` or `?(k)` slot), found by generalizing every draw's signature and a
greedy cover, and checked with the linter's matcher.

### Statement templates

```text
margin:      <min slack or r - (a * z.1 + b * z.2), with the question's numbers> = ?1 ∧ z ∈ <set>   (∉ for "not in D")
segment:     z = (?1 : ℝ) • x + (1 - ?1 : ℝ) • y ∧ z ∈ segment ℝ x y                                (∉ outside)
no t:        (¬∃ t : ℝ, z = t • x + (1 - t) • y) ∧ z ∉ segment ℝ x y                               (the fold outcome, §5 note)
f'' value:   (∀ x : ℝ, iteratedDeriv 2 f x = ?1) ∧ ConvexOn ℝ Set.univ f                          (¬ConvexOn)
f'' region:  {x : ℝ | 0 ≤ iteratedDeriv 2 (fun x : ℝ => E) x} = Set.Ici ?(1)                      (Set.Iic)
Hessian:     IsLeast {v : ℝ | ∃ x y : ℝ, x ^ 2 + y ^ 2 = 1 ∧ v = iteratedDeriv 2 (fun z : ℝ => f (z * x) (z * y)) 0} ?(1)
               ∧ ConvexOn ℝ Set.univ (Function.uncurry f)                                           (¬ConvexOn)
projection:  {p ∈ D | ∀ q ∈ D, (z.1 - p.1) ^ 2 + (z.2 - p.2) ^ 2 ≤ (z.1 - q.1) ^ 2 + (z.2 - q.2) ^ 2} = {?1}
```

Binders follow STYLE.md §4.3: an object the statement uses twice or more is a
binder with a defining hypothesis, in question order, named by the question's
letter or else the lane's fixed name, and the proof starts `subst`; an object
used once is written in place. So `z` is a binder in the margin, segment and
projection lanes, `x` and `y` in the segment lanes, `f` in the `f''` value and
Hessian lanes, and `D` in the projection lanes; the margin set and the region's
`f` are written in place. A numeral is never bound (STYLE.md §4.3, v2.1), so
the 66.5 interval beside record writes its point `-1` at both uses.

Uniqueness proofs (`u`). `h` is the hypothesis of `u`, `t` the record's
theorem, and each binder is instantiated by `_ rfl`:

```text
margin:      exact (h _ rfl).1.symm.trans (t _ rfl).1
segment:     have h1 := (h _ rfl _ rfl _ rfl).1.symm.trans (t _ rfl _ rfl _ rfl).1
             simp only [Prod.ext_iff, Prod.smul_mk, Prod.mk_add_mk, smul_eq_mul] at h1
             linarith [h1.1, h1.2]
f'' value:   exact ((h _ rfl).1 0).symm.trans ((t _ rfl).1 0)
f'' region:  the two sets are equal, so each one's endpoint lies in the other (Set.ext_iff), then linarith
Hessian:     exact (h _ rfl).1.unique (t _ rfl).1
projection:  exact Set.singleton_eq_singleton_iff.1 ((h _ rfl _ rfl).symm.trans (t _ rfl _ rfl))
```

The segment `u` needs `x ≠ y`, which every draw has: the two coordinate
equations then pin the parameter, and `linarith` finds the combination.

### 66.1

#### 66.1 `box_membership_in` `box_membership_out`

Template group (STYLE.md §5.3, L53): `box_membership_in`, `box_membership_out` share question templates, so one lane block covers them. `box_membership_in` (margin, box): records seeds 14, 28; largest admitted record of seeds 1-400: seed 28, 190 tokens (v2: 190, v1: 193). `box_membership_out` (margin, box): records seeds 1, 245; largest admitted record of seeds 1-400: seed 245, 188 tokens (v2: 188, v1: 192).

```lane
stage: 66.1
lane: box_membership_in box_membership_out
tool: lean
kind: value verdict
type: rational
hole-type: ℝ
type: margin=$0, in D => pattern
type: margin=$0, not in D => pattern
op: search('^Report', q) => box_margin_icc(n1, n2, n3, n4, n5, n6)
op: search('^For \\$D', q) => box_margin_icc(n5, n6, n1, n2, n3, n4)
op: search('^For the box', q) => box_margin_ineq(n5, n6, n1, n2, n3, n4)
```

```record
stage: 66.1
lane: box_membership_in
seed: 14
source: sampler
tool: lean
kind: value
tokens: 154
---
For $D=[4,10]\times[3,5]$, compute the smallest slack at $z=(6,5)$ and test membership.
<|tool|>lean
import Mathlib
theorem t (z : ℝ × ℝ) (h1 : z = (6, 5)) : min (min (min (z.1 - 4) (10 - z.1)) (z.2 - 3)) (5 - z.2) = 0 ∧ z ∈ Set.Icc 4 10 ×ˢ Set.Icc 3 5 := by
  subst h1
  norm_num
<|/tool|>
<|A|>margin=0, in D<|/A|><|endoftext|>
```

```record
stage: 66.1
lane: box_membership_in
seed: 28
source: sampler
tool: lean
kind: value
tokens: 181
---
For the box $−3\le x\le2$, $4\le y\le10$, give the constraint margin of $z=(−2,5)$ and decide membership.
<|tool|>lean
import Mathlib
theorem t (z : ℝ × ℝ) (h1 : z = (-2, 5)) : min (min (min (z.1 + 3) (2 - z.1)) (z.2 - 4)) (10 - z.2) = 1 ∧ z ∈ {(x, y) : ℝ × ℝ | -3 ≤ x ∧ x ≤ 2 ∧ 4 ≤ y ∧ y ≤ 10} := by
  subst h1
  norm_num
<|/tool|>
<|A|>margin=1, in D<|/A|><|endoftext|>
```

```record
stage: 66.1
lane: box_membership_out
seed: 1
source: sampler
tool: lean
kind: value
tokens: 180
---
For the box $4\le x\le5$, $−1\le y\le0$, give the constraint margin of $z=(0,−1)$ and decide membership.
<|tool|>lean
import Mathlib
theorem t (z : ℝ × ℝ) (h1 : z = (0, -1)) : min (min (min (z.1 - 4) (5 - z.1)) (z.2 + 1)) (0 - z.2) = -4 ∧ z ∉ {(x, y) : ℝ × ℝ | 4 ≤ x ∧ x ≤ 5 ∧ -1 ≤ y ∧ y ≤ 0} := by
  subst h1
  norm_num
<|/tool|>
<|A|>margin=−4, not in D<|/A|><|endoftext|>
```

```record
stage: 66.1
lane: box_membership_out
seed: 245
source: sampler
tool: lean
kind: value
tokens: 181
---
For the box $−1\le x\le3$, $−4\le y\le0$, give the constraint margin of $z=(8,−1)$ and decide membership.
<|tool|>lean
import Mathlib
theorem t (z : ℝ × ℝ) (h1 : z = (8, -1)) : min (min (min (z.1 + 1) (3 - z.1)) (z.2 + 4)) (0 - z.2) = -5 ∧ z ∉ {(x, y) : ℝ × ℝ | -1 ≤ x ∧ x ≤ 3 ∧ -4 ≤ y ∧ y ≤ 0} := by
  subst h1
  norm_num
<|/tool|>
<|A|>margin=−5, not in D<|/A|><|endoftext|>
```

#### 66.1 `halfspace_membership_in` `halfspace_membership_out`

Template group (STYLE.md §5.3, L53): `halfspace_membership_in`, `halfspace_membership_out` share question templates, so one lane block covers them. `halfspace_membership_in` (margin, halfspace): records seeds 7, 98; largest admitted record of seeds 1-400: seed 98, 157 tokens (v2: 157, v1: 181). `halfspace_membership_out` (margin, halfspace): records seeds 9, 210; largest admitted record of seeds 1-400: seed 210, 161 tokens (v2: 161, v1: 184).

```lane
stage: 66.1
lane: halfspace_membership_in halfspace_membership_out
tool: lean
kind: value verdict
type: rational
hole-type: ℝ
type: margin=$0, in D => pattern
type: margin=$0, not in D => pattern
declare: pairs=tuple
op: search('^Report', q) => halfspace_margin(m2, m1)
op: halfspace_margin(m1, m2)
```

```record
stage: 66.1
lane: halfspace_membership_in
seed: 7
source: sampler
tool: lean
kind: value
tokens: 142
---
Report the margin of $(−4,−3)$ in $−2x+3y\le5$ and whether it lies in the set.
<|tool|>lean
import Mathlib
theorem t (z : ℝ × ℝ) (h1 : z = (-4, -3)) : 5 - (-2 * z.1 + 3 * z.2) = 6 ∧ z ∈ {(x, y) : ℝ × ℝ | -2 * x + 3 * y ≤ 5} := by
  subst h1
  norm_num
<|/tool|>
<|A|>margin=6, in D<|/A|><|endoftext|>
```

```record
stage: 66.1
lane: halfspace_membership_in
seed: 98
source: sampler
tool: lean
kind: value
tokens: 150
---
For $D=\{z:−4x+2y\le−13\}$, compute the slack at $z=(2,−4)$ and test membership.
<|tool|>lean
import Mathlib
theorem t (z : ℝ × ℝ) (h1 : z = (2, -4)) : -13 - (-4 * z.1 + 2 * z.2) = 3 ∧ z ∈ {(x, y) : ℝ × ℝ | -4 * x + 2 * y ≤ -13} := by
  subst h1
  norm_num
<|/tool|>
<|A|>margin=3, in D<|/A|><|endoftext|>
```

```record
stage: 66.1
lane: halfspace_membership_out
seed: 9
source: sampler
tool: lean
kind: value
tokens: 141
---
For the halfspace $2x+y\le−12$, give the margin at $z=(−2,−2)$ and decide membership.
<|tool|>lean
import Mathlib
theorem t (z : ℝ × ℝ) (h1 : z = (-2, -2)) : -12 - (2 * z.1 + z.2) = -6 ∧ z ∉ {(x, y) : ℝ × ℝ | 2 * x + y ≤ -12} := by
  subst h1
  norm_num
<|/tool|>
<|A|>margin=−6, not in D<|/A|><|endoftext|>
```

```record
stage: 66.1
lane: halfspace_membership_out
seed: 210
source: sampler
tool: lean
kind: value
tokens: 153
---
For $D=\{z:−4x+3y\le−10\}$, compute the slack at $z=(−2,−4)$ and test membership.
<|tool|>lean
import Mathlib
theorem t (z : ℝ × ℝ) (h1 : z = (-2, -4)) : -10 - (-4 * z.1 + 3 * z.2) = -6 ∧ z ∉ {(x, y) : ℝ × ℝ | -4 * x + 3 * y ≤ -10} := by
  subst h1
  norm_num
<|/tool|>
<|A|>margin=−6, not in D<|/A|><|endoftext|>
```

#### 66.1 `segment_convex_combo` `segment_outside`

Template group (STYLE.md §5.3, L53): `segment_convex_combo`, `segment_outside` share question templates, so one lane block covers them. `segment_convex_combo` (segment): records seeds 17, 120; largest admitted record of seeds 1-400: seed 120, 277 tokens (v2: 277, v1: 279). `segment_outside` (segment): records seeds 20, 312; largest admitted record of seeds 1-400: seed 312, 316 tokens (v2: 316, v1: 318). Excluded templates (§8 C-1) are the `exclude:` predicates.

```lane
stage: 66.1
lane: segment_convex_combo segment_outside
tool: lean
kind: value verdict
type: rational
hole-type: ℝ
type: t=$0, in segment => pattern
type: t=$0, not in segment => pattern
op: search('for \\$z=\\(−?\\d+,−?\\d+\\)\\$', q) => segment_param_ii(n1, n2, n3, n4, n5, n6, n7)
op: search('for \\$z=\\(−?\\d+/\\d+,−?\\d+\\)\\$', q) => segment_param_fi(n1, n2, n3, n4, n5, n6, n7, n8)
op: search('for \\$z=\\(−?\\d+,−?\\d+/\\d+\\)\\$', q) => segment_param_if(n1, n2, n3, n4, n5, n6, n7, n8)
op: search('for \\$z=\\(−?\\d+/\\d+,−?\\d+/\\d+\\)\\$', q) => segment_param_ff(n1, n2, n3, n4, n5, n6, n7, n8, n9)
exclude: search('^Test segment membership of ', q)
exclude: search('^Find the convex.combination parameter of ', q)
```

```record
stage: 66.1
lane: segment_convex_combo
seed: 17
source: sampler
tool: lean
kind: value
tokens: 258
---
For $x=(2,0)$, $y=(1,0)$, recover $t$ with $z=tx+(1−t)y$ for $z=(3/2,0)$ and decide segment membership.
<|tool|>lean
import Mathlib
theorem t (x : ℝ × ℝ) (h1 : x = (2, 0)) (y : ℝ × ℝ) (h2 : y = (1, 0)) (z : ℝ × ℝ) (h3 : z = (3 / 2, 0)) : z = (1 / 2 : ℝ) • x + (1 - 1 / 2 : ℝ) • y ∧ z ∈ segment ℝ x y := by
  subst h1 h2 h3
  refine ⟨?_, 1 / 2, 1 - 1 / 2, by norm_num, by norm_num, by norm_num, ?_⟩
  · ext <;> norm_num
  · ext <;> norm_num
<|/tool|>
<|A|>t=1/2, in segment<|/A|><|endoftext|>
```

```record
stage: 66.1
lane: segment_convex_combo
seed: 120
source: sampler
tool: lean
kind: value
tokens: 267
---
For $x=(−1,−1)$, $y=(3,−3)$, recover $t$ with $z=tx+(1−t)y$ for $z=(5/3,−7/3)$ and decide segment membership.
<|tool|>lean
import Mathlib
theorem t (x : ℝ × ℝ) (h1 : x = (-1, -1)) (y : ℝ × ℝ) (h2 : y = (3, -3)) (z : ℝ × ℝ) (h3 : z = (5 / 3, -7 / 3)) : z = (1 / 3 : ℝ) • x + (1 - 1 / 3 : ℝ) • y ∧ z ∈ segment ℝ x y := by
  subst h1 h2 h3
  refine ⟨?_, 1 / 3, 1 - 1 / 3, by norm_num, by norm_num, by norm_num, ?_⟩
  · ext <;> norm_num
  · ext <;> norm_num
<|/tool|>
<|A|>t=1/3, in segment<|/A|><|endoftext|>
```

```record
stage: 66.1
lane: segment_outside
seed: 20
source: sampler
tool: lean
kind: value
tokens: 304
---
For $x=(−2,0)$, $y=(−3,1)$, recover $t$ with $z=tx+(1−t)y$ for $z=(−7/2,3/2)$ and decide segment membership.
<|tool|>lean
import Mathlib
theorem t (x : ℝ × ℝ) (h1 : x = (-2, 0)) (y : ℝ × ℝ) (h2 : y = (-3, 1)) (z : ℝ × ℝ) (h3 : z = (-7 / 2, 3 / 2)) : z = (-1 / 2 : ℝ) • x + (1 - -1 / 2 : ℝ) • y ∧ z ∉ segment ℝ x y := by
  subst h1 h2 h3
  constructor
  · ext <;> norm_num
  · rintro ⟨a, b, h4, h5, h6, h7⟩
    simp only [Prod.ext_iff, Prod.smul_mk, Prod.mk_add_mk, smul_eq_mul] at h7
    obtain ⟨h8, h9⟩ := h7
    nlinarith
<|/tool|>
<|A|>t=−1/2, not in segment<|/A|><|endoftext|>
```

```record
stage: 66.1
lane: segment_outside
seed: 312
source: sampler
tool: lean
kind: value
tokens: 310
---
For $x=(−2,2)$, $y=(−4,−2)$, recover $t$ with $z=tx+(1−t)y$ for $z=(−16/3,−14/3)$ and decide segment membership.
<|tool|>lean
import Mathlib
theorem t (x : ℝ × ℝ) (h1 : x = (-2, 2)) (y : ℝ × ℝ) (h2 : y = (-4, -2)) (z : ℝ × ℝ) (h3 : z = (-16 / 3, -14 / 3)) : z = (-2 / 3 : ℝ) • x + (1 - -2 / 3 : ℝ) • y ∧ z ∉ segment ℝ x y := by
  subst h1 h2 h3
  constructor
  · ext <;> norm_num
  · rintro ⟨a, b, h4, h5, h6, h7⟩
    simp only [Prod.ext_iff, Prod.smul_mk, Prod.mk_add_mk, smul_eq_mul] at h7
    obtain ⟨h8, h9⟩ := h7
    nlinarith
<|/tool|>
<|A|>t=−2/3, not in segment<|/A|><|endoftext|>
```

#### 66.1 `segment_off_line`

No tool variant of its own: fold into segment_outside (§8 C-2). The lane's answer is `no t, not in segment` in 57/57 draws, so a lane of its own is a constant answer (§6.2, L56). The "no t" outcome of the merged lane has a pinning statement, and it kernel-checks on every clean draw of the lane in seeds 1-400 (18/18):

```text
theorem t (x : ℝ × ℝ) (h1 : x = (4, -4)) (y : ℝ × ℝ) (h2 : y = (3, 4)) (z : ℝ × ℝ) (h3 : z = (11 / 3, 5 / 3)) : (¬∃ t : ℝ, z = t • x + (1 - t) • y) ∧ z ∉ segment ℝ x y := by
  subst h1 h2 h3
  constructor
  · rintro ⟨t, h4⟩
    simp only [Prod.ext_iff, Prod.smul_mk, Prod.mk_add_mk, smul_eq_mul] at h4
    obtain ⟨h5, h6⟩ := h4
    linarith
  · rintro ⟨a, b, h7, h8, h9, h10⟩
    simp only [Prod.ext_iff, Prod.smul_mk, Prod.mk_add_mk, smul_eq_mul] at h10
    obtain ⟨h11, h12⟩ := h10
    nlinarith
```

v1 gave this lane a `polarity` record of the first conjunct only; the second conjunct states the answer's `not in segment` part as well.

### 66.2

#### 66.2 `affine_convex_gate`

No tool variant of its own: fold into quadratic_convex_second_derivative (§8 C-3). Every draw of the lane in seeds 1-400 kernel-checks through the host lane's v2 compiler (49/49).

#### 66.2 `concave_quadratic_not_convex` `quadratic_convex_second_derivative`

Template group (STYLE.md §5.3, L53): `concave_quadratic_not_convex`, `quadratic_convex_second_derivative` share question templates, so one lane block covers them. `concave_quadratic_not_convex` (f'' value): records seeds 2, 37; largest admitted record of seeds 1-400: seed 37, 450 tokens (v2: 450, v1: 493). `quadratic_convex_second_derivative` (f'' value): records seeds 4, 120; largest admitted record of seeds 1-400: seed 120, 436 tokens (v2: 436, v1: 456).

```lane
stage: 66.2
lane: concave_quadratic_not_convex quadratic_convex_second_derivative
tool: lean
kind: value verdict
type: rational
hole-type: ℝ
type: f''=$0, convex => pattern
type: f''=$0, not convex => pattern
declare: functions=f
op: search('^For ', q) => quadratic_convexity(m1)
op: quadratic_convexity(m2)
```

```record
stage: 66.2
lane: concave_quadratic_not_convex
seed: 2
source: sampler
tool: lean
kind: value
tokens: 433
---
Give $f''$ for $f(x)=−x^2−5x+1$ and classify it as convex or not.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => -x ^ 2 - 5 * x + 1) : (∀ x : ℝ, iteratedDeriv 2 f x = -2) ∧ ¬ConvexOn ℝ Set.univ f := by
  have h2 : ∀ x : ℝ, HasDerivAt f (-2 * x - 5) x := fun x : ℝ =>
    h1 ▸ (((hasDerivAt_pow 2 x).neg.sub ((hasDerivAt_id x).const_mul 5)).add_const 1).congr_deriv (by ring)
  have h3 : ∀ x : ℝ, HasDerivAt (fun x : ℝ => -2 * x - 5) (-2) x := fun x : ℝ =>
    (((hasDerivAt_id x).const_mul (-2)).sub_const 5).congr_deriv (by ring)
  refine ⟨fun x : ℝ => ?_, fun h4 => ?_⟩
  · rw [iteratedDeriv_succ, iteratedDeriv_one, funext fun x : ℝ => (h2 x).deriv]
    exact (h3 x).deriv
  · have h5 := h4.2 (Set.mem_univ 0) (Set.mem_univ 1) one_half_pos.le one_half_pos.le (add_halves 1)
    rw [h1] at h5
    norm_num at h5
<|/tool|>
<|A|>f''=−2, not convex<|/A|><|endoftext|>
```

```record
stage: 66.2
lane: concave_quadratic_not_convex
seed: 37
source: sampler
tool: lean
kind: value
tokens: 446
---
Give $f''$ for $f(x)=−5x^2+5x+4$ and classify it as convex or not.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => -5 * x ^ 2 + 5 * x + 4) : (∀ x : ℝ, iteratedDeriv 2 f x = -10) ∧ ¬ConvexOn ℝ Set.univ f := by
  have h2 : ∀ x : ℝ, HasDerivAt f (-10 * x + 5) x := fun x : ℝ =>
    h1 ▸ ((((hasDerivAt_pow 2 x).const_mul (-5)).add ((hasDerivAt_id x).const_mul 5)).add_const 4).congr_deriv (by ring)
  have h3 : ∀ x : ℝ, HasDerivAt (fun x : ℝ => -10 * x + 5) (-10) x := fun x : ℝ =>
    (((hasDerivAt_id x).const_mul (-10)).add_const 5).congr_deriv (by ring)
  refine ⟨fun x : ℝ => ?_, fun h4 => ?_⟩
  · rw [iteratedDeriv_succ, iteratedDeriv_one, funext fun x : ℝ => (h2 x).deriv]
    exact (h3 x).deriv
  · have h5 := h4.2 (Set.mem_univ 0) (Set.mem_univ 1) one_half_pos.le one_half_pos.le (add_halves 1)
    rw [h1] at h5
    norm_num at h5
<|/tool|>
<|A|>f''=−10, not convex<|/A|><|endoftext|>
```

```record
stage: 66.2
lane: quadratic_convex_second_derivative
seed: 4
source: sampler
tool: lean
kind: value
tokens: 437
---
Give $f''$ for $f(x)=4x^2+2x−2$ and classify it as convex or not.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 4 * x ^ 2 + 2 * x - 2) : (∀ x : ℝ, iteratedDeriv 2 f x = 8) ∧ ConvexOn ℝ Set.univ f := by
  have h2 : ∀ x : ℝ, HasDerivAt f (8 * x + 2) x := fun x : ℝ =>
    h1 ▸ ((((hasDerivAt_pow 2 x).const_mul 4).add ((hasDerivAt_id x).const_mul 2)).sub_const 2).congr_deriv (by ring)
  have h3 : ∀ x : ℝ, HasDerivAt (fun x : ℝ => 8 * x + 2) 8 x := fun x : ℝ =>
    (((hasDerivAt_id x).const_mul 8).add_const 2).congr_deriv (by ring)
  refine ⟨fun x : ℝ => ?_, ?_⟩
  · rw [iteratedDeriv_succ, iteratedDeriv_one, funext fun x : ℝ => (h2 x).deriv]
    exact (h3 x).deriv
  · rw [h1]
    refine ⟨convex_univ, ?_⟩
    rintro x - y - a b h4 h5 h6
    simp only [smul_eq_mul]
    nlinarith [mul_nonneg h4 h5, sq_nonneg (x - y)]
<|/tool|>
<|A|>f''=8, convex<|/A|><|endoftext|>
```

```record
stage: 66.2
lane: quadratic_convex_second_derivative
seed: 120
source: sampler
tool: lean
kind: value
tokens: 443
---
Give $f''$ for $f(x)=5x^2+5x+3$ and classify it as convex or not.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 5 * x ^ 2 + 5 * x + 3) : (∀ x : ℝ, iteratedDeriv 2 f x = 10) ∧ ConvexOn ℝ Set.univ f := by
  have h2 : ∀ x : ℝ, HasDerivAt f (10 * x + 5) x := fun x : ℝ =>
    h1 ▸ ((((hasDerivAt_pow 2 x).const_mul 5).add ((hasDerivAt_id x).const_mul 5)).add_const 3).congr_deriv (by ring)
  have h3 : ∀ x : ℝ, HasDerivAt (fun x : ℝ => 10 * x + 5) 10 x := fun x : ℝ =>
    (((hasDerivAt_id x).const_mul 10).add_const 5).congr_deriv (by ring)
  refine ⟨fun x : ℝ => ?_, ?_⟩
  · rw [iteratedDeriv_succ, iteratedDeriv_one, funext fun x : ℝ => (h2 x).deriv]
    exact (h3 x).deriv
  · rw [h1]
    refine ⟨convex_univ, ?_⟩
    rintro x - y - a b h4 h5 h6
    simp only [smul_eq_mul]
    nlinarith [mul_nonneg h4 h5, sq_nonneg (x - y)]
<|/tool|>
<|A|>f''=10, convex<|/A|><|endoftext|>
```

#### 66.2 `cubic_convex_region`

Class: f'' region. Records: seeds 1, 91. Largest admitted record of seeds 1-400: seed 91, 459 tokens (v2: 466, v1: 495).

```lane
stage: 66.2
lane: cubic_convex_region
tool: lean
kind: value verdict
type: rational
hole-type: ℝ
type: convex on [$0,inf) => pattern
type: convex on (-inf,$0] => pattern
declare: functions=f
op: cubic_convex_region(m1)
```

```record
stage: 66.2
lane: cubic_convex_region
seed: 1
source: sampler
tool: lean
kind: value
tokens: 456
---
Give the region where $f(x)=−3x^3−2x^2−4x+2$ satisfies $f''\ge0$.
<|tool|>lean
import Mathlib
theorem t : {x : ℝ | 0 ≤ iteratedDeriv 2 (fun x : ℝ => -3 * x ^ 3 - 2 * x ^ 2 - 4 * x + 2) x} = Set.Iic (-2 / 9) := by
  have h1 : ∀ x : ℝ, HasDerivAt (fun x : ℝ => -3 * x ^ 3 - 2 * x ^ 2 - 4 * x + 2) (-9 * x ^ 2 - 4 * x - 4) x := fun x : ℝ =>
    (((((hasDerivAt_pow 3 x).const_mul (-3)).sub ((hasDerivAt_pow 2 x).const_mul 2)).sub ((hasDerivAt_id x).const_mul 4)).add_const 2).congr_deriv (by ring)
  have h2 : ∀ x : ℝ, HasDerivAt (fun x : ℝ => -9 * x ^ 2 - 4 * x - 4) (-18 * x - 4) x := fun x : ℝ =>
    ((((hasDerivAt_pow 2 x).const_mul (-9)).sub ((hasDerivAt_id x).const_mul 4)).sub_const 4).congr_deriv (by ring)
  ext x
  rw [Set.mem_setOf_eq, Set.mem_Iic, iteratedDeriv_succ, iteratedDeriv_one, funext fun x : ℝ => (h1 x).deriv, (h2 x).deriv]
  constructor <;> intro h3 <;> linarith
<|/tool|>
<|A|>convex on (−inf,−2/9]<|/A|><|endoftext|>
```

```record
stage: 66.2
lane: cubic_convex_region
seed: 91
source: sampler
tool: lean
kind: value
tokens: 459
---
Give the region where $f(x)=−2x^3+5x^2+5x−3$ satisfies $f''\ge0$.
<|tool|>lean
import Mathlib
theorem t : {x : ℝ | 0 ≤ iteratedDeriv 2 (fun x : ℝ => -2 * x ^ 3 + 5 * x ^ 2 + 5 * x - 3) x} = Set.Iic (5 / 6) := by
  have h1 : ∀ x : ℝ, HasDerivAt (fun x : ℝ => -2 * x ^ 3 + 5 * x ^ 2 + 5 * x - 3) (-6 * x ^ 2 + 10 * x + 5) x := fun x : ℝ =>
    (((((hasDerivAt_pow 3 x).const_mul (-2)).add ((hasDerivAt_pow 2 x).const_mul 5)).add ((hasDerivAt_id x).const_mul 5)).sub_const 3).congr_deriv (by ring)
  have h2 : ∀ x : ℝ, HasDerivAt (fun x : ℝ => -6 * x ^ 2 + 10 * x + 5) (-12 * x + 10) x := fun x : ℝ =>
    ((((hasDerivAt_pow 2 x).const_mul (-6)).add ((hasDerivAt_id x).const_mul 10)).add_const 5).congr_deriv (by ring)
  ext x
  rw [Set.mem_setOf_eq, Set.mem_Iic, iteratedDeriv_succ, iteratedDeriv_one, funext fun x : ℝ => (h1 x).deriv, (h2 x).deriv]
  constructor <;> intro h3 <;> linarith
<|/tool|>
<|A|>convex on (−inf,5/6]<|/A|><|endoftext|>
```

#### 66.2 `diagonal_hessian_convex` `diagonal_hessian_indefinite`

Template group (STYLE.md §5.3, L53): `diagonal_hessian_convex`, `diagonal_hessian_indefinite` share question templates, so one lane block covers them. `diagonal_hessian_convex` (Hessian): records seeds 3, 73; largest admitted record of seeds 1-400: seed 73, 379 tokens (v2: 379, v1: 382). `diagonal_hessian_indefinite` (Hessian): records seeds 5, 288; largest admitted record of seeds 1-400: seed 288, 376 tokens (v2: 376, v1: 379).

```lane
stage: 66.2
lane: diagonal_hessian_convex diagonal_hessian_indefinite
tool: lean
kind: value verdict
type: rational
hole-type: ℝ
type: lambda_min=$0, convex => pattern
type: lambda_min=$0, not convex => pattern
declare: functions=f
op: search('^Give ', q) => diagonal_hessian(m2)
op: diagonal_hessian(m1)
```

```record
stage: 66.2
lane: diagonal_hessian_convex
seed: 3
source: sampler
tool: lean
kind: value
tokens: 550
---
For $f(x,y)=2x^2+3y^2$, give the smallest Hessian eigenvalue and whether $f$ is convex.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ → ℝ) (h1 : f = fun x y : ℝ => 2 * x ^ 2 + 3 * y ^ 2) : IsLeast {v : ℝ | ∃ x y : ℝ, x ^ 2 + y ^ 2 = 1 ∧ v = iteratedDeriv 2 (fun z : ℝ => f (z * x) (z * y)) 0} 4 ∧ ConvexOn ℝ Set.univ (Function.uncurry f) := by
  have h2 : ∀ x y : ℝ, iteratedDeriv 2 (fun z : ℝ => f (z * x) (z * y)) 0 = 2 * (2 * x ^ 2 + 3 * y ^ 2) := by
    intro x y
    have h3 : ∀ z : ℝ, f (z * x) (z * y) = (2 * x ^ 2 + 3 * y ^ 2) * z ^ 2 := fun z : ℝ => by
      rw [h1]
      ring
    rw [funext h3, iteratedDeriv_const_mul_field]
    simp
    ring
  refine ⟨⟨⟨1, 0, by norm_num, ?_⟩, ?_⟩, ?_⟩
  · rw [h2]
    norm_num
  · rintro v ⟨x, y, h7, rfl⟩
    rw [h2]
    nlinarith [sq_nonneg x, sq_nonneg y]
  · rw [h1]
    refine ⟨convex_univ, ?_⟩
    rintro ⟨p1, p2⟩ - ⟨q1, q2⟩ - a b h6 h7 h8
    simp [Function.uncurry]
    nlinarith [mul_nonneg h6 h7, sq_nonneg (p1 - q1), sq_nonneg (p2 - q2)]
<|/tool|>
<|A|>lambda_min=4, convex<|/A|><|endoftext|>
```

```record
stage: 66.2
lane: diagonal_hessian_convex
seed: 73
source: sampler
tool: lean
kind: value
tokens: 552
---
Give $\lambda_{\min}(H)$ for $f(x,y)=4x^2+5y^2$ and classify it as convex or not.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ → ℝ) (h1 : f = fun x y : ℝ => 4 * x ^ 2 + 5 * y ^ 2) : IsLeast {v : ℝ | ∃ x y : ℝ, x ^ 2 + y ^ 2 = 1 ∧ v = iteratedDeriv 2 (fun z : ℝ => f (z * x) (z * y)) 0} 8 ∧ ConvexOn ℝ Set.univ (Function.uncurry f) := by
  have h2 : ∀ x y : ℝ, iteratedDeriv 2 (fun z : ℝ => f (z * x) (z * y)) 0 = 2 * (4 * x ^ 2 + 5 * y ^ 2) := by
    intro x y
    have h3 : ∀ z : ℝ, f (z * x) (z * y) = (4 * x ^ 2 + 5 * y ^ 2) * z ^ 2 := fun z : ℝ => by
      rw [h1]
      ring
    rw [funext h3, iteratedDeriv_const_mul_field]
    simp
    ring
  refine ⟨⟨⟨1, 0, by norm_num, ?_⟩, ?_⟩, ?_⟩
  · rw [h2]
    norm_num
  · rintro v ⟨x, y, h7, rfl⟩
    rw [h2]
    nlinarith [sq_nonneg x, sq_nonneg y]
  · rw [h1]
    refine ⟨convex_univ, ?_⟩
    rintro ⟨p1, p2⟩ - ⟨q1, q2⟩ - a b h6 h7 h8
    simp [Function.uncurry]
    nlinarith [mul_nonneg h6 h7, sq_nonneg (p1 - q1), sq_nonneg (p2 - q2)]
<|/tool|>
<|A|>lambda_min=8, convex<|/A|><|endoftext|>
```

```record
stage: 66.2
lane: diagonal_hessian_indefinite
seed: 5
source: sampler
tool: lean
kind: value
tokens: 516
---
Give $\lambda_{\min}(H)$ for $f(x,y)=5x^2−y^2$ and classify it as convex or not.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ → ℝ) (h1 : f = fun x y : ℝ => 5 * x ^ 2 - y ^ 2) : IsLeast {v : ℝ | ∃ x y : ℝ, x ^ 2 + y ^ 2 = 1 ∧ v = iteratedDeriv 2 (fun z : ℝ => f (z * x) (z * y)) 0} (-2) ∧ ¬ConvexOn ℝ Set.univ (Function.uncurry f) := by
  have h2 : ∀ x y : ℝ, iteratedDeriv 2 (fun z : ℝ => f (z * x) (z * y)) 0 = 2 * (5 * x ^ 2 - y ^ 2) := by
    intro x y
    have h3 : ∀ z : ℝ, f (z * x) (z * y) = (5 * x ^ 2 - y ^ 2) * z ^ 2 := fun z : ℝ => by
      rw [h1]
      ring
    rw [funext h3, iteratedDeriv_const_mul_field]
    simp
    ring
  refine ⟨⟨⟨0, 1, by norm_num, ?_⟩, ?_⟩, fun h6 => ?_⟩
  · rw [h2]
    norm_num
  · rintro v ⟨x, y, h7, rfl⟩
    rw [h2]
    nlinarith [sq_nonneg x, sq_nonneg y]
  · have h7 := h6.2 (Set.mem_univ 0) (Set.mem_univ (0, 1)) one_half_pos.le one_half_pos.le (add_halves 1)
    norm_num [h1, Function.uncurry] at h7
<|/tool|>
<|A|>lambda_min=−2, not convex<|/A|><|endoftext|>
```

```record
stage: 66.2
lane: diagonal_hessian_indefinite
seed: 288
source: sampler
tool: lean
kind: value
tokens: 525
---
For $f(x,y)=−4x^2+4y^2$, give the smallest Hessian eigenvalue and whether $f$ is convex.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ → ℝ) (h1 : f = fun x y : ℝ => -4 * x ^ 2 + 4 * y ^ 2) : IsLeast {v : ℝ | ∃ x y : ℝ, x ^ 2 + y ^ 2 = 1 ∧ v = iteratedDeriv 2 (fun z : ℝ => f (z * x) (z * y)) 0} (-8) ∧ ¬ConvexOn ℝ Set.univ (Function.uncurry f) := by
  have h2 : ∀ x y : ℝ, iteratedDeriv 2 (fun z : ℝ => f (z * x) (z * y)) 0 = 2 * (-4 * x ^ 2 + 4 * y ^ 2) := by
    intro x y
    have h3 : ∀ z : ℝ, f (z * x) (z * y) = (-4 * x ^ 2 + 4 * y ^ 2) * z ^ 2 := fun z : ℝ => by
      rw [h1]
      ring
    rw [funext h3, iteratedDeriv_const_mul_field]
    simp
    ring
  refine ⟨⟨⟨1, 0, by norm_num, ?_⟩, ?_⟩, fun h6 => ?_⟩
  · rw [h2]
    norm_num
  · rintro v ⟨x, y, h7, rfl⟩
    rw [h2]
    nlinarith [sq_nonneg x, sq_nonneg y]
  · have h7 := h6.2 (Set.mem_univ 0) (Set.mem_univ (1, 0)) one_half_pos.le one_half_pos.le (add_halves 1)
    norm_num [h1, Function.uncurry] at h7
<|/tool|>
<|A|>lambda_min=−8, not convex<|/A|><|endoftext|>
```

### 66.5

#### 66.5 `box_projection`

Class: projection, box. Records: seeds 1, 143. Largest admitted record of seeds 1-400: seed 143, 490 tokens (v2: 471, v1: 477).

```lane
stage: 66.5
lane: box_projection
tool: lean
kind: value
type: tuple
hole-type: ℝ × ℝ
op: box_projection(n1, n2, n3, n4, n5, n6)
```

```record
stage: 66.5
lane: box_projection
seed: 1
source: sampler
tool: lean
kind: value
tokens: 481
---
Find $\Pi_D(7,2)$ for $D=[4,5]\times[−1,0]$.
<|tool|>lean
import Mathlib
theorem t (z : ℝ × ℝ) (h1 : z = (7, 2)) (D : Set (ℝ × ℝ)) (h2 : D = Set.Icc 4 5 ×ˢ Set.Icc (-1) 0) : {p ∈ D | ∀ q ∈ D, (z.1 - p.1) ^ 2 + (z.2 - p.2) ^ 2 ≤ (z.1 - q.1) ^ 2 + (z.2 - q.2) ^ 2} = {(5, 0)} := by
  subst h1 h2
  ext ⟨p1, p2⟩
  simp only [Set.mem_setOf_eq, Set.mem_prod, Set.mem_Icc, Set.mem_singleton_iff, Prod.mk.injEq, Prod.forall]
  constructor
  · rintro ⟨⟨⟨h3, h4⟩, h5, h6⟩, h7⟩
    have h8 := h7 5 p2 ⟨⟨by norm_num, by norm_num⟩, h5, h6⟩
    have h9 := h7 p1 0 ⟨⟨h3, h4⟩, by norm_num, by norm_num⟩
    constructor
    · nlinarith
    · nlinarith
  · rintro ⟨rfl, rfl⟩
    refine ⟨⟨⟨by norm_num, by norm_num⟩, by norm_num, by norm_num⟩, ?_⟩
    rintro q1 q2 ⟨⟨h10, h11⟩, h12, h13⟩
    nlinarith
<|/tool|>
<|A|>(5,0)<|/A|><|endoftext|>
```

```record
stage: 66.5
lane: box_projection
seed: 143
source: sampler
tool: lean
kind: value
tokens: 490
---
Compute the box projection of $(−6,−5)$ onto $[−5,−4]\times[−2,0]$.
<|tool|>lean
import Mathlib
theorem t (z : ℝ × ℝ) (h1 : z = (-6, -5)) (D : Set (ℝ × ℝ)) (h2 : D = Set.Icc (-5) (-4) ×ˢ Set.Icc (-2) 0) : {p ∈ D | ∀ q ∈ D, (z.1 - p.1) ^ 2 + (z.2 - p.2) ^ 2 ≤ (z.1 - q.1) ^ 2 + (z.2 - q.2) ^ 2} = {(-5, -2)} := by
  subst h1 h2
  ext ⟨p1, p2⟩
  simp only [Set.mem_setOf_eq, Set.mem_prod, Set.mem_Icc, Set.mem_singleton_iff, Prod.mk.injEq, Prod.forall]
  constructor
  · rintro ⟨⟨⟨h3, h4⟩, h5, h6⟩, h7⟩
    have h8 := h7 (-5) p2 ⟨⟨by norm_num, by norm_num⟩, h5, h6⟩
    have h9 := h7 p1 (-2) ⟨⟨h3, h4⟩, by norm_num, by norm_num⟩
    constructor
    · nlinarith
    · nlinarith
  · rintro ⟨rfl, rfl⟩
    refine ⟨⟨⟨by norm_num, by norm_num⟩, by norm_num, by norm_num⟩, ?_⟩
    rintro q1 q2 ⟨⟨h10, h11⟩, h12, h13⟩
    nlinarith
<|/tool|>
<|A|>(−5,−2)<|/A|><|endoftext|>
```

#### 66.5 `hyperplane_projection`

Class: projection, hyperplane. Records: seeds 9, 271, 329. Largest admitted record of seeds 1-400: seed 271, 474 tokens (v2: 429, v1: 466).

```lane
stage: 66.5
lane: hyperplane_projection
tool: lean
kind: value
type: tuple
hole-type: ℝ × ℝ
op: search('\\dx\\+\\dy=', q) => hyperplane_projection_ab(n1, n2, n3, n4, n5)
op: search('\\dx\\+y=', q) => hyperplane_projection_a(n1, n2, n3, n4)
op: search('x\\+\\dy=', q) => hyperplane_projection_b(n1, n2, n3, n4)
op: hyperplane_projection_unit(n1, n2, n3)
```

```record
stage: 66.5
lane: hyperplane_projection
seed: 9
source: sampler
tool: lean
kind: value
tokens: 467
---
Compute the affine hyperplane projection of $(−4,−4)$ onto $3x+2y=−2$.
<|tool|>lean
import Mathlib
theorem t (z : ℝ × ℝ) (h1 : z = (-4, -4)) (D : Set (ℝ × ℝ)) (h2 : D = {(x, y) : ℝ × ℝ | 3 * x + 2 * y = -2}) : {p ∈ D | ∀ q ∈ D, (z.1 - p.1) ^ 2 + (z.2 - p.2) ^ 2 ≤ (z.1 - q.1) ^ 2 + (z.2 - q.2) ^ 2} = {(2 / 13, -16 / 13)} := by
  subst h1 h2
  ext ⟨p1, p2⟩
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq, Prod.forall]
  constructor
  · rintro ⟨h3, h4⟩
    have h5 := h4 (2 / 13) (-16 / 13) (by norm_num)
    constructor
    · nlinarith [sq_nonneg (p1 - 2 / 13), sq_nonneg (p2 + 16 / 13)]
    · nlinarith [sq_nonneg (p1 - 2 / 13), sq_nonneg (p2 + 16 / 13)]
  · rintro ⟨rfl, rfl⟩
    refine ⟨by norm_num, ?_⟩
    rintro q1 q2 h6
    nlinarith [sq_nonneg (q1 - 2 / 13), sq_nonneg (q2 + 16 / 13)]
<|/tool|>
<|A|>(2/13,−16/13)<|/A|><|endoftext|>
```

```record
stage: 66.5
lane: hyperplane_projection
seed: 271
source: sampler
tool: lean
kind: value
tokens: 474
---
Find $\Pi_D(4,−4)$ for $D=\{3x+2y=−1\}$.
<|tool|>lean
import Mathlib
theorem t (z : ℝ × ℝ) (h1 : z = (4, -4)) (D : Set (ℝ × ℝ)) (h2 : D = {(x, y) : ℝ × ℝ | 3 * x + 2 * y = -1}) : {p ∈ D | ∀ q ∈ D, (z.1 - p.1) ^ 2 + (z.2 - p.2) ^ 2 ≤ (z.1 - q.1) ^ 2 + (z.2 - q.2) ^ 2} = {(37 / 13, -62 / 13)} := by
  subst h1 h2
  ext ⟨p1, p2⟩
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq, Prod.forall]
  constructor
  · rintro ⟨h3, h4⟩
    have h5 := h4 (37 / 13) (-62 / 13) (by norm_num)
    constructor
    · nlinarith [sq_nonneg (p1 - 37 / 13), sq_nonneg (p2 + 62 / 13)]
    · nlinarith [sq_nonneg (p1 - 37 / 13), sq_nonneg (p2 + 62 / 13)]
  · rintro ⟨rfl, rfl⟩
    refine ⟨by norm_num, ?_⟩
    rintro q1 q2 h6
    nlinarith [sq_nonneg (q1 - 37 / 13), sq_nonneg (q2 + 62 / 13)]
<|/tool|>
<|A|>(37/13,−62/13)<|/A|><|endoftext|>
```

```record
stage: 66.5
lane: hyperplane_projection
seed: 329
source: sampler
tool: lean
kind: value
tokens: 474
---
Find $\Pi_D(−3,0)$ for $D=\{2x+3y=−1\}$.
<|tool|>lean
import Mathlib
theorem t (z : ℝ × ℝ) (h1 : z = (-3, 0)) (D : Set (ℝ × ℝ)) (h2 : D = {(x, y) : ℝ × ℝ | 2 * x + 3 * y = -1}) : {p ∈ D | ∀ q ∈ D, (z.1 - p.1) ^ 2 + (z.2 - p.2) ^ 2 ≤ (z.1 - q.1) ^ 2 + (z.2 - q.2) ^ 2} = {(-29 / 13, 15 / 13)} := by
  subst h1 h2
  ext ⟨p1, p2⟩
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq, Prod.forall]
  constructor
  · rintro ⟨h3, h4⟩
    have h5 := h4 (-29 / 13) (15 / 13) (by norm_num)
    constructor
    · nlinarith [sq_nonneg (p1 + 29 / 13), sq_nonneg (p2 - 15 / 13)]
    · nlinarith [sq_nonneg (p1 + 29 / 13), sq_nonneg (p2 - 15 / 13)]
  · rintro ⟨rfl, rfl⟩
    refine ⟨by norm_num, ?_⟩
    rintro q1 q2 h6
    nlinarith [sq_nonneg (q1 + 29 / 13), sq_nonneg (q2 - 15 / 13)]
<|/tool|>
<|A|>(−29/13,15/13)<|/A|><|endoftext|>
```

#### 66.5 `interval_projection_left`

Beside record only (§6.3). Defect: every draw has z left of the interval, so the answer is always the left endpoint (§8 C-6). The record below is the corrected question the sibling stage must emit, with the origin draw's seed and phrase. Its lane block is the sibling's contract.

```lane
stage: 66.5
lane: interval_projection_left
tool: lean
kind: value
type: int
hole-type: ℝ
bind: search('\\\\Pi_\\{', q) => #1=s1 #2=s2 #3=s3
bind: #1=s2 #2=s3 #3=s1
signature: theorem t (D : Set ℝ) (h1 : D = Set.Icc #(1) #(2)) : {p ∈ D | ∀ q ∈ D, (#3 - p) ^ 2 ≤ (#3 - q) ^ 2} = {?1} := by
proof: (value) => subst h1
proof: (value) => ext p
proof: (value) => simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
proof: (value) => constructor
proof: (value) => · rintro ⟨⟨h2, h3⟩, h4⟩
proof: (value) =>   have h5 := h4 {(= min(max(#3, #1), #2))} ⟨by norm_num, by norm_num⟩
proof: (value) =>   nlinarith
proof: (value) => · rintro rfl
proof: (value) =>   refine ⟨⟨by norm_num, by norm_num⟩, ?_⟩
proof: (value) =>   rintro q ⟨h6, h7⟩
proof: (value) =>   nlinarith
---
  intro v1 h
  exact Set.singleton_eq_singleton_iff.1 ((h _ rfl).symm.trans (t _ rfl))
```

```record
stage: 66.5
lane: interval_projection_left
seed: 2
source: beside
tool: lean
kind: value
note: §8 C-6: z is drawn left of, inside or right of the interval, so the projection is not always the left endpoint
tokens: 248
---
Project $z=−1$ onto the interval $[−4,−2]$.
<|tool|>lean
import Mathlib
theorem t (D : Set ℝ) (h1 : D = Set.Icc (-4) (-2)) : {p ∈ D | ∀ q ∈ D, (-1 - p) ^ 2 ≤ (-1 - q) ^ 2} = {-2} := by
  subst h1
  ext p
  simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
  constructor
  · rintro ⟨⟨h2, h3⟩, h4⟩
    have h5 := h4 (-2) ⟨by norm_num, by norm_num⟩
    nlinarith
  · rintro rfl
    refine ⟨⟨by norm_num, by norm_num⟩, ?_⟩
    rintro q ⟨h6, h7⟩
    nlinarith
<|/tool|>
<|A|>−2<|/A|><|endoftext|>
```

#### 66.5 `line_projection`

Class: projection, line. Records: seeds 5, 365. Largest admitted record of seeds 1-400: seed 23, 392 tokens (v2: 404, v1: 400).

```lane
stage: 66.5
lane: line_projection
tool: lean
kind: value
type: tuple
hole-type: ℝ × ℝ
op: diagonal_projection(n1, n2)
```

```record
stage: 66.5
lane: line_projection
seed: 5
source: sampler
tool: lean
kind: value
tokens: 353
---
Compute $\Pi_{x=y}(5,−1)$ exactly.
<|tool|>lean
import Mathlib
theorem t (z : ℝ × ℝ) (h1 : z = (5, -1)) (D : Set (ℝ × ℝ)) (h2 : D = {(x, y) : ℝ × ℝ | x = y}) : {p ∈ D | ∀ q ∈ D, (z.1 - p.1) ^ 2 + (z.2 - p.2) ^ 2 ≤ (z.1 - q.1) ^ 2 + (z.2 - q.2) ^ 2} = {(2, 2)} := by
  subst h1 h2
  ext ⟨p1, p2⟩
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq, Prod.forall]
  constructor
  · rintro ⟨rfl, h4⟩
    have h5 := h4 2 2 rfl
    constructor
    · nlinarith [sq_nonneg (p1 - 2)]
    · nlinarith [sq_nonneg (p1 - 2)]
  · rintro ⟨rfl, rfl⟩
    refine ⟨rfl, ?_⟩
    rintro q1 q2 rfl
    nlinarith [sq_nonneg (q1 - 2)]
<|/tool|>
<|A|>(2,2)<|/A|><|endoftext|>
```

```record
stage: 66.5
lane: line_projection
seed: 365
source: sampler
tool: lean
kind: value
tokens: 390
---
Project $z=(5,6)$ onto the line $x=y$.
<|tool|>lean
import Mathlib
theorem t (z : ℝ × ℝ) (h1 : z = (5, 6)) (D : Set (ℝ × ℝ)) (h2 : D = {(x, y) : ℝ × ℝ | x = y}) : {p ∈ D | ∀ q ∈ D, (z.1 - p.1) ^ 2 + (z.2 - p.2) ^ 2 ≤ (z.1 - q.1) ^ 2 + (z.2 - q.2) ^ 2} = {(11 / 2, 11 / 2)} := by
  subst h1 h2
  ext ⟨p1, p2⟩
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq, Prod.forall]
  constructor
  · rintro ⟨rfl, h4⟩
    have h5 := h4 (11 / 2) (11 / 2) rfl
    constructor
    · nlinarith [sq_nonneg (p1 - 11 / 2)]
    · nlinarith [sq_nonneg (p1 - 11 / 2)]
  · rintro ⟨rfl, rfl⟩
    refine ⟨rfl, ?_⟩
    rintro q1 q2 rfl
    nlinarith [sq_nonneg (q1 - 11 / 2)]
<|/tool|>
<|A|>(11/2,11/2)<|/A|><|endoftext|>
```

```record
stage: 66.5
lane: line_projection
seed: 23
source: sampler
tool: lean
kind: value
tokens: 392
---
Compute $\Pi_{x=y}(−5,−6)$ exactly.
<|tool|>lean
import Mathlib
theorem t (z : ℝ × ℝ) (h1 : z = (-5, -6)) (D : Set (ℝ × ℝ)) (h2 : D = {(x, y) : ℝ × ℝ | x = y}) : {p ∈ D | ∀ q ∈ D, (z.1 - p.1) ^ 2 + (z.2 - p.2) ^ 2 ≤ (z.1 - q.1) ^ 2 + (z.2 - q.2) ^ 2} = {(-11 / 2, -11 / 2)} := by
  subst h1 h2
  ext ⟨p1, p2⟩
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq, Prod.forall]
  constructor
  · rintro ⟨rfl, h4⟩
    have h5 := h4 (-11 / 2) (-11 / 2) rfl
    constructor
    · nlinarith [sq_nonneg (p1 + 11 / 2)]
    · nlinarith [sq_nonneg (p1 + 11 / 2)]
  · rintro ⟨rfl, rfl⟩
    refine ⟨rfl, ?_⟩
    rintro q1 q2 rfl
    nlinarith [sq_nonneg (q1 + 11 / 2)]
<|/tool|>
<|A|>(−11/2,−11/2)<|/A|><|endoftext|>
```

## 6. Contract check

**What fixes the body.** The lane's statement shape is visible in the question
(box, halfspace, segment, `f''`, Hessian, region, interval, box, line or
hyperplane projection) and each has one statement form; its templates differ
only in binder order, parentheses and coefficient shapes. The verdict is the polarity
of the statement, and the model predicts it with the value; the verdict lanes
come in pairs (in/out, convex/not convex) that share question templates, so
the question never tells the verdict.

**Choices the question does not disclose:**

1. **Segment orientation**, §8 C-1: templates 2 and 3 do not say which
   endpoint carries `t`. Excluded; template 1 states `z=tx+(1-t)y`.
2. **Solve coordinate.** The DSL solves for `t` on the first coordinate where
   `x` and `y` differ. The Lean statement states the whole vector equation, so
   no coordinate is chosen.
3. **Margin definition.** The box margin is the minimum of the four slacks in
   the DSL's order `(z1-x1, x2-z1, z2-y1, y2-z2)`, written as a left-nested
   `min`; the halfspace margin is `r - (a z1 + b z2)`. The questions say
   "constraint margin", "smallest slack", "slack" or "margin" and never define
   it; the definition is the stage's (DSL trace line 2). Accepted.
4. **Least Hessian eigenvalue.** Stated as the least second directional
   derivative over unit directions, which equals the least eigenvalue of the
   Hessian of a `C^2` function at 0 and, for these quadratic forms,
   everywhere. §10 asks whether that reading is acceptable.
5. **Convexity region**, §8 C-8: templates 1 and 3 ask where `f` is convex;
   the statement is the set where `f'' ≥ 0`, the stage's own criterion.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies. Production-bank exclusions: for
66.1 "decide membership only" (drops the value field); for 66.2
"numerically"; for 66.5 "use gradient descent", "iterate" (the answer is a
closed form); any phrase naming a tactic.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| C-1 | A segment question says which endpoint carries `t` (as template 1 does: `z=tx+(1-t)y` with `x` and `y` named). | Templates :1834 "Find the convex-combination parameter of $z=…$ between $(…)$ and $(…)$" and :1835 "Test segment membership of $…$ between $(…)$ and $(…)$ by solving for $t$" do not; the answer takes the first-listed point as `x`, so `t=1/3` is `t=2/3` under the other reading. `segment_convex_combo` 41/61 and `segment_outside` 29/41 draws use them. `segment_off_line` (39/57) does not depend on the orientation, but it shares the templates with the other two, so it excludes the same two: otherwise a tool record on template 2 or 3 would always mean "no t". | blocks those templates: `segment_convex_combo` and `segment_outside` carry one `exclude:` predicate per template (STYLE.md §6.4) and keep `record` from template 1; `segment_off_line` folds into `segment_outside` (C-2), so the merged lane excludes the same two |
| C-2 | The lane label is not a verdict: the "no t" outcome is drawn inside `segment_outside`, whose other draws have a value of `t`. | `segment_off_line`: `no t, not in segment` in 57/57 draws of the lane; the templates are shared with the other segment lanes, so the question does not show it. The merged lane has a pinning statement for both outcomes: `segment_outside`'s template, and `(¬∃ t : ℝ, z = t • x + (1 - t) • y) ∧ z ∉ segment ℝ x y` for "no t", kernel-checked on all 18 clean draws of the lane. | blocks: status `none`, `fold into segment_outside` (STYLE.md §6.3); v1 had a `polarity` record, which is a constant answer (§6.2, L56) |
| C-3 | The affine case is drawn inside a lane whose other draws have a different answer, and no template names the function class. | `affine_convex_gate`: `f''=0, convex` in 49/49 draws; template 3 (:2003) says "For the affine function"; templates 1 and 2 show a linear objective. | blocks: status `none`, `fold into quadratic_convex_second_derivative` (STYLE.md §6.3). The sibling requirement: `quadratic_convex_second_derivative` also draws `a = 0`, and no template names the function class. The host statement `(∀ x : ℝ, iteratedDeriv 2 f x = ?1) ∧ ConvexOn ℝ Set.univ f` pins `?1 = 0`; the host lane's v2 compiler kernel-checks all 49 affine draws in seeds 1-400 (it needed one change in v1: a constant derivative is `hasDerivAt_const` with the literal typed `ℝ`). |
| C-4 | Interior points are drawn off the facets often enough that `margin=0` is not modal. | `box_membership_in`: `margin=0, in D` in 51/69 draws. | does not block |
| C-5 | Curvature answers vary over more than five values. | 66.2 `quadratic_convex_second_derivative`, `concave_quadratic_not_convex`, `diagonal_hessian_convex`, `diagonal_hessian_indefinite`: 5 distinct answers each (`2a`, `a` in 1..5). | does not block |
| C-6 | The interval projection draws `z` left of, inside and right of the interval. | `interval_projection_left`: the answer equals the question's left endpoint in 109/109 draws. | blocks every template: status `beside` |
| C-7 | The minus fold leaves word hyphens alone. | `convex-combination` prints as `convex−combination` (:1834). | does not block |
| C-8 | "On which set is f convex" and "the convexity region" state that the answer is the largest interval, or ask for the set where `f'' ≥ 0` (as template 2 does). | 66.2 `cubic_convex_region` templates :2060 and :2062; any subinterval of the answer is also a set on which `f` is convex. The Lean statement uses the `f'' ≥ 0` set for all three templates. | does not block |
| C-9 | A halfspace written as a set names its variable consistently. | :1752 `D=\{z:4x+4y\le9\}` binds `z` and then uses `x`, `y`. The Lean statement uses `{(x, y) : ℝ × ℝ \| ...}`. | does not block |

## 9. Conventions

Pilot conventions are resolved in [STYLE.md Appendix A.3](../STYLE.md#a3-bands-31)
(convex-sets C-6, C-7, P-7 to P-9, L-8 to L-11). Superseded: C-6 (f-string
tuples) is rejected; P-7 to P-9 describe Python programs and no lane here has
one; L-8 is replaced by G-4 below (the projection as a set equality). Family
conventions beyond STYLE.md:

| id | convention | reason | rejected alternative |
|---|---|---|---|
| G-1 | Points and sets in the plane are `ℝ × ℝ`; a set given by an equation or inequality in `x, y` is `{(x, y) : ℝ × ℝ \| ...}`. | Keeps the question's coordinate names. Euclidean distance is written out in coordinates, so the sup metric of `ℝ × ℝ` never enters. | `EuclideanSpace ℝ (Fin 2)` (STYLE.md §5.2 fixes it for geometry; here no `dist` is used and the coordinate form is shorter) |
| G-2 | The box margin is `min (min (min s1 s2) s3) s4` in the DSL's slack order. | One nesting, the DSL's order. | the pilot's balanced `min (min s1 s2) (min s3 s4)` |
| G-3 | A two-variable `f(x,y)` is a curried `ℝ → ℝ → ℝ` (binder or inline lambda `fun x y : ℝ => ...`); convexity is stated on `Function.uncurry f`. The direction is `x, y` and the line parameter `z`. | Keeps the question's names `x, y` for `f`'s arguments and the "x y z for reals" rule for the bound variables. | `fun p : ℝ × ℝ => ... p.1 ... p.2` (the pilot; loses the names) |
| G-4 | A projection is stated as the set of minimizers of squared distance, equal to `{p}`: `{p ∈ D \| ∀ q ∈ D, ...} = {?1}`, the separation form of a subset of `D` (STYLE.md §5.6, L49). `p, q` name points (also on the line: the 66.5 interval beside record). `z` and `D` are binders in every record, in question order, because each occurs twice (STYLE.md §4.3); a numeral `z` (the interval beside record) is written in place at each use (v2.1). | STYLE.md §5.4 form 1: the hole occurs once, so a control changes one literal, and the set equality pins the point. | the pilot's `p ∈ D ∧ ∀ q ∈ D, ...` with `p`'s coordinates spelled in three places |
| G-5 | The segment statement has no bound parameter when `t` has a value: the value is the hole in `(?1 : ℝ) • x + (1 - ?1 : ℝ) • y`. The "no t" statement needs one and calls it `t`, the question's name. | STYLE.md §5.2: a variable the question names `t` keeps the name `t`, even inside `theorem t` (Lean accepts the binder). `x, y, z` are the question's points. With `x ≠ y` the equation pins `?1` (the lane's `u` proves it). | `{t : ℝ \| z = t • x + (1 - t) • y} = {?1}` for the value lanes (a bound name where none is needed) |
| G-6 | The Hessian proof computes the directional second derivative with `simp (disch := fun_prop) [iteratedDeriv_fun_add, mul_pow]` inside the `IsLeast` set (`iteratedDeriv_fun_sub` when the question's `f` is `ax^2−by^2`; the list follows the statement's operator, because an unused simp argument is a linter warning), then the witness `⟨1, 0⟩` or `⟨0, 1⟩` and `nlinarith [sq_nonneg x, sq_nonneg y]` for the lower bound. Convexity: `nlinarith [mul_nonneg h h', sq_nonneg (p.1 - q.1), sq_nonneg (p.2 - q.2)]` after `simp [Function.uncurry]`. Non-convexity: the midpoint of `0` and the concave axis, `h.2 (Set.mem_univ 0) (Set.mem_univ (1, 0)) one_half_pos.le one_half_pos.le (add_halves 1)`. | Same statement, 358-379 tokens instead of 772-888 (STYLE.md §9: the shorter of two equally faithful forms). The kernel checks `t` and `u` on all 127 clean draws of seeds 1-400. | the pilot's two `HasDerivAt` `have`s per record, each restating the curried function (772-888 tokens) |
| G-7 | The `f''` value lanes prove the first derivative for `f` itself, `have h2 : ∀ x : ℝ, HasDerivAt f (E') x := fun x : ℝ => h1 ▸ (...).congr_deriv (by ring)`, and only then `subst h1`. | After `subst`, a `have` about the function must restate its literal (REVIEW-1 M-7); `h1 ▸` rewrites the goal instead. 19 tokens shorter at the maximum. The kernel checks all 132 clean draws. | `subst h1` first and the literal in `h2` (v1); the G-6 `simp (disch := fun_prop)` route, which leaves `4 * 2 = 8` open when the leading coefficient is not ±1 and closes it otherwise, so no one closing tactic is warning-free on both |
| G-8 | The hyperplane projection hint is one linear form, `sq_nonneg ($1 * q1 ± $2 * q2 ± $3)`: `b * q1 - a * q2 - k` with `k = b * p1 - a * p2` for the normal `(a, b)` and the projection `p`. | It is the component of `q - p` along the hyperplane, the one square `nlinarith` needs; the v1 hint wrote the same quantity as a difference of two centred terms with fractional centres. `k` is always an integer. Max 466 to 429 tokens. | `sq_nonneg (b * (q1 - p1) - a * (q2 - p2))` (v1) |

## 10. Open questions for the maintainer

1. **Hessian statement.** "Smallest Hessian eigenvalue" is stated as the least
   second directional derivative along unit directions (a Rayleigh quotient).
   It is equivalent, but it is not Mathlib's `Matrix.IsHermitian.eigenvalues`.
   Accept, or require the matrix route (not attempted)?
2. **Hessian length.** Resolved (Shortener-1, 2026-09-26): the G-6 proof puts
   every Hessian record at 358-379 tokens in v2 (was 772-888). The statement
   did not change except the value variable `v`.
3. **C-8.** Should the region questions be read as "largest interval of
   convexity"? The Lean statement would then need a maximality clause; the
   `f'' ≥ 0` set is the DSL's own answer.

## 11. Not verified

- The probe sweep used the scratch compiler, not a Spec 02 compiler (none
  exists). It checked `t` and `u` on every clean draw of seeds 1-400; the
  linter checks them only on the records of §5. v1 also checked 40 draws each
  of `segment_outside` and `segment_off_line` from seeds 401-2000; v2 did not
  repeat that.
- The `signature:` and `hints:` tables and the `exclude:` predicates cover the
  shapes of seeds 1-400 only.
- The beside record's corrected question is designed, not drawn; its answer is
  my computation, checked by the Lean kernel.
- A model-written proof that differs from the canonical one was not tested.
- Review-only STYLE.md rules this file relies on: binder and literal
  conventions (§5.2); one proof text per lane (§5.5); the statement states the
  question's property (§6.1, and §6 items 3-5 here); a largest-instance record
  per lane (§9).
- The C-2 and C-3 folds are checked per outcome, not as merged lanes: no
  generator draws the merged lanes yet. No `u` was written for the "no t"
  outcome.
- Token counts use the production phrase bank (STYLE.md §2.1) as `make_record.py` renders it.
