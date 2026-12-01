# Trace family: `optimization.foundations_convex`, univariate optimization

Status: standardized to [STYLE.md](../STYLE.md) v2.1 (2026-09-26); every record below passes `lint_records.py`.

Op lanes: migrated (W-LA, Spec 03 T-607, 2026-10-01). Every lane block below states `op:` lines (STYLE §8.5; Lean value ops in `ops/lean_analysis.py`, Lean verdict ops in `ops/lean_analysis_verdict.py`) or `why-raw:` naming the op it misses, except a `beside` lane (§6.3: not admissible data). A statement, proof or program quoted in the prose below describes the template lane the op lane replaced; the records are re-rendered from the op lanes. W-TR (T-608, 2026-10-06) moved the last template lanes here (65.1 `reciprocal_min_gate`, 65.2 `finite_negative_max` and `finite_tie_argmax`, 65.3 `quadratic_vertex_interval_endpoint`, 65.5 `decreasing_endpoint_max` and `increasing_endpoint_max`) to op lanes: the transcriber now reads `\max e`, `\min(e)` and `\arg\max e` as the `Extremum` atom, `{a,b,c}` as a finite set and `[a,b]` under `pairs=interval` as a closed interval. Their template blocks are pinned in `tests/tool_records/ops/fixtures/lean_template_lanes_65_66.md`.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Pilot author: Design-12-optimization (2026-09-25). Standardized by: Std-65 (v1, 2026-09-26), G8 (v2, 2026-09-26), W2F (v2.1, 2026-09-26). Measured at `40499c6`, SmolLM2-135M tokenizer.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file. Every record,
program and proof in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py <this file>`; a file is
done only when that command prints `SUMMARY PASS`.

The module splits over two files:

| file | substages | record shape |
|---|---|---|
| this file | 65.1-65.6, 66.3, 66.4, 66.6 | "optimize f over D": the optimal value plus the full optimal set |
| [convex-sets-functions.md](convex-sets-functions.md) | 66.1, 66.2, 66.5 | membership margin, segment parameter, curvature, projection |

## 1. Substages covered

All in `src/olympiad_data/generators/optimization/foundations_convex.py`.

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 65.1 | objective/domain gates | `ObjectiveDomainGates65_1` (:875) | finite D with a pole or root gate; an infeasible singleton; `f(x)=x` on an open interval |
| 65.2 | finite candidate optimization | `FiniteCandidateOptimization65_2` (:991) | finite D, polynomial f, no gate; ties (`finite_tie_argmax`) |
| 65.3 | quadratic vertex optimization | `QuadraticVertexOptimization65_3` (:1106) | quadratic on R (integer or fractional vertex); quadratic or linear on `[lo,hi]` |
| 65.4 | boundary/interior optimization | `BoundaryInteriorOptimization65_4` (:1262) | cubic on `[lo,hi]` with ties; concave quadratic on an open interval; quartic |
| 65.5 | monotonicity optimization | `MonotonicityOptimization65_5` (:1406) | linear on `[lo,hi]`; constant f; linear on an open interval (sup, no max) |
| 65.6 | optimization assembly | `OptimizationAssembly65_6` (:1501) | finite D with `k/x` or `1/(x-p)`; infeasible singleton; concave quadratic on `[lo,hi]` |
| 66.3 | first-order optimality | `FirstOrderOptimality66_3` (:2079) | convex quadratic on R or `[lo,hi]`; constant on R |
| 66.4 | subgradient lite | `SubgradientLite66_4` (:2195) | `c\|x-a\|+k`, `c\|x\|`, hinge `max(0,t-x)`, `max(x+b1,-x+b2)` on R |
| 66.6 | convex optimization assembly | `ConvexOptimizationAssembly66_6` (:2445) | convex quadratic on R or `[lo,hi]`; `c\|x-a\|` on `[lo,hi]`; empty constraint set |

Assigned to [convex-sets-functions.md](convex-sets-functions.md): 66.1 (a
margin or a segment parameter plus a verdict), 66.2 (a curvature value plus a
verdict), 66.5 (a projected point). Their statements share no line with the
optimization template.

Coverage (STYLE.md §8.3): every lane of these substages in seeds 1-400. The
module is split, so the block names both the module and its substages here.

```coverage
module: optimization/foundations_convex.py
stages: 65.1 65.2 65.3 65.4 65.5 65.6 66.3 66.4 66.6
stage | lane | tool | status | note
65.1 | open_endpoint_sup | lean | beside | every template: the answer is `sup <hi>, no max`, a copy of the interval (§8 B-5)
65.1 | reciprocal_empty_gate | lean | none | fold into reciprocal_min_gate (§8 B-8)
65.1 | reciprocal_min_gate | lean | record |
65.1 | root_domain_singleton_min | lean | record |
65.2 | finite_negative_max | lean | record |
65.2 | finite_quadratic_max | lean | record |
65.2 | finite_rational_min | lean | record |
65.2 | finite_tie_argmax | lean | record |
65.3 | quadratic_fraction_vertex | lean | record | template group with quadratic_vertex_max and quadratic_vertex_min (record): one lane block (§5)
65.3 | quadratic_gate_linear | lean | record |
65.3 | quadratic_vertex_interval_endpoint | lean | record |
65.3 | quadratic_vertex_max | lean | record | template group with quadratic_fraction_vertex, see its row
65.3 | quadratic_vertex_min | lean | record | template group with quadratic_fraction_vertex, see its row
65.4 | cubic_boundary_interior_min | lean | record |
65.4 | no_critical_endpoint_min | lean | record | one template excluded by an `exclude:` predicate (§8 B-1)
65.4 | open_interval_interior_max | lean | record |
65.4 | repeated_critical_max | lean | record | one template excluded by an `exclude:` predicate (§8 B-1)
65.5 | constant_all_min | lean | beside | every template: the answer restates the constant and the interval (§8 B-6)
65.5 | decreasing_endpoint_max | lean | record | template group with increasing_endpoint_max (record): one lane block (§5)
65.5 | increasing_endpoint_max | lean | record | template group with decreasing_endpoint_max, see its row
65.5 | decreasing_endpoint_max | python | record | dual lane (W-API, maintainer 2026-10-06): op `linear_max_icc` writes `sympy.Max` of the two end values; template group with increasing_endpoint_max (record): one lane block per tool
65.5 | increasing_endpoint_max | python | record | dual lane (W-API), template group with decreasing_endpoint_max, see its row
65.5 | open_endpoint_sup_monotone | lean | record | one template excluded by an `exclude:` predicate (§8 B-1)
65.6 | assembly_domain_filter_min | lean | record | one template excluded by an `exclude:` predicate (§8 B-1); template group `Minimize $ over $.` with assembly_finite_gate_min (record) and assembly_infeasible_gate (none)
65.6 | assembly_endpoint_stationary_max | lean | record | one template excluded by an `exclude:` predicate (§8 B-1)
65.6 | assembly_finite_gate_min | lean | record | one template excluded by an `exclude:` predicate (§8 B-1); template group `Minimize $ over $.` with assembly_domain_filter_min (record) and assembly_infeasible_gate (none)
65.6 | assembly_infeasible_gate | lean | none | fold into assembly_domain_filter_min (§8 B-8); mixed template group `Minimize $ over $.` (record lanes assembly_domain_filter_min, assembly_finite_gate_min)
66.3 | boundary_no_stationary_min | lean | record | one template excluded by an `exclude:` predicate (§8 B-1)
66.3 | boundary_no_stationary_min | python | record | dual lane (W-API, maintainer 2026-10-06): op `quadratic_min_icc` clamps the stationary point into [a, b] with `sympy.Min` and `sympy.Max`; the Lean lane's `exclude:`
66.3 | flat_global_min | lean | beside | every template: the answer restates the constant (§8 B-6)
66.3 | fraction_stationary_global_min | lean | record |
66.3 | stationary_global_min | lean | record |
66.4 | absolute_shift_subgradient | lean | record | template groups `Minimize $ using subgradients.` with max_affine_subgradient (record) and hinge_flat_subgradient (beside), and `Use a subgradient gate to optimize $.` with absolute_zero_subgradient (none)
66.4 | absolute_zero_subgradient | lean | none | fold into absolute_shift_subgradient (§8 B-8); mixed template group `Use a subgradient gate to optimize $.` (record lane absolute_shift_subgradient)
66.4 | hinge_flat_subgradient | lean | beside | every template: the answer is `0 at x>=t`, t copied from `max(0,t-x)` (§8 B-7); mixed template group `Minimize $ using subgradients.` (record lanes absolute_shift_subgradient, max_affine_subgradient)
66.4 | max_affine_subgradient | lean | record | template group `Minimize $ using subgradients.` with absolute_shift_subgradient (record) and hinge_flat_subgradient (beside)
66.4 | absolute_shift_subgradient | python | record | dual lane (W-API): op `abs_min_range`; L53 gives the template group `Minimize $ using subgradients.` one tool set, so this lane is dual with max_affine_subgradient
66.4 | max_affine_subgradient | python | record | dual lane (W-API, maintainer 2026-10-06): op `max_affine_min_range` reads the question's `\max(a, b)` as `sympy.Max`
66.6 | assembly_abs_subgradient | lean | record | one template excluded by an `exclude:` predicate (§8 B-1)
66.6 | assembly_convex_boundary | lean | record | one template excluded by an `exclude:` predicate (§8 B-1)
66.6 | assembly_convex_stationary | lean | record | template group `Minimize $ over $.` with assembly_empty_convex_domain (none)
66.6 | assembly_empty_convex_domain | lean | none | fold into assembly_convex_boundary (§8 B-8); mixed template group `Minimize $ over $.` (record lane assembly_convex_stationary)
```

Counts: 37 lanes; 29 `record`, 4 `beside`, 4 `none`. Five `record` lanes are dual (W-API): a Lean and a Python block, one coverage row per tool.

## 2. Tool

`lean` for every lane that has a record. Bands 65-66 are probe bands (STYLE.md
§6.1): a lane passes when its Lean template states the question's property,
its uniqueness theorem `u` checks, it kernel-checks on 20 draws and it fits the
kernel budget. Spec 02 §11 expected Python here ("thin Mathlib support for
concrete convex optimization"). For this module that expectation is wrong: the
questions are about explicit polynomials, `1/(x-p)`, `√x`, `|x-a|`, `max` and
finite sets over ℝ, and `norm_num`, `nlinarith`, `abs_cases` and `le_total`
close them with one proof skeleton per (domain kind, objective class).

Template groups (STYLE.md §6.1). Bands 31-84 make a template group `lean` only
when every lane in it passes the probe. Every lane here passes: the `none` lanes
are folds whose outcome form kernel-checks on every draw (§5 notes), and the
`beside` lanes have a checked sibling record. The coverage notes name each
template group that mixes a `record` lane with a `none` or `beside` lane (the
M-9 list): `Minimize $ over $.` in 65.6 and in 66.6, and `Minimize $ using
subgradients.` and `Use a subgradient gate to optimize $.` in 66.4. No status
changed for M-9.

Dual lanes (W-API, maintainer ruling 2026-10-06: `sympy.Max` and `sympy.Min` get Python lanes in the stages that
ask for them and trained Lean only). Five lanes have a Python block beside their Lean block, and the draw key
picks the tool of each draw (STYLE.md §6.1, `lane_spec.DUAL_STAGES` = 65.5, 66.3, 66.4); the question ends with
`Use Python.` or `Use Lean.` (T-012). The Python ops are in `ops/optimization.py`, under the Lean ops' names:
65.5 `linear_max_icc` writes `sympy.Max` of the two end values (a linear function on [a, b] is monotone);
66.3 `quadratic_min_icc` projects the stationary point onto [a, b], `sympy.Min(sympy.Max(s, a), b)`;
66.4 `max_affine_min_range` reads the question's `\max(a, b)` as `sympy.Max` and takes the crossing of the
two lines; 66.4 `abs_min_range` takes the kink of `c|x - a| + k`. `abs_min_range` writes neither call: its
lane shares the template group `Minimize $ using subgradients.` with `max_affine_subgradient`, and L53 gives
a template group one tool set. Each op has three emitters, so each lane writes three program shapes.

Probe method (v2.1): a scratch compiler (`/tmp/claude-1000/wave2/W2F/gen_v21.py`,
G8's v2 compiler with the v2.1 statement forms; not project code) reads the visible question and the DSL answer and emits the
record body and the lane's `u` by the rules of §5 and §9. For every clean draw
of seeds 1-400 (the training path's draws, `dump_lanes.py`, difficulty 1.0) it
writes the body as `t<seed>` and `u` as `u<seed>` into one file per lane, and
`scripts/trace_design/lean_check.sh` checks the file on the 3070. A draw passes
when Lean prints no error and no warning other than an unused binder name
(`h1` after `subst`), and `#print axioms` lists only `propext`,
`Classical.choice`, `Quot.sound`. "Clean" means no `exclude:` predicate of the
lane rejects the draw. The same draws checked the lane templates: every clean
draw's signature matches one `signature:` template of its lane and every hint
list matches one `hints:` template, by the linter's own matcher
(`scripts/trace_design/lanes.py`).

| substage | lane | status | `t` and `u`, all clean draws in seeds 1-400 | v2.1 tokens, min / median / max | v2 max | v1 max |
|---|---|---|---|---|---|---|
| 65.1 | open_endpoint_sup | beside | beside record only (§5), `t` and `u` pass | 152 (the one record) | 312 | - |
| 65.1 | reciprocal_empty_gate | none | none (fold): `D \ {p} = ∅` form 100/100 | - | - | - |
| 65.1 | reciprocal_min_gate | record | 109/109 and 109/109 | 297 / 310 / 321 | 341 | 361 |
| 65.1 | root_domain_singleton_min | record | 97/97 and 97/97 | 296 / 307 / 315 | 335 | 362 |
| 65.2 | finite_negative_max | record | 94/94 and 94/94 | 265 / 274 / 284 | 305 | 321 |
| 65.2 | finite_quadratic_max | record | 109/109 and 109/109 | 278 / 290 / 297 | 318 | 336 |
| 65.2 | finite_rational_min | record | 97/97 and 97/97 | 278 / 294 / 306 | 327 | 348 |
| 65.2 | finite_tie_argmax | record | 100/100 and 100/100 | 273 / 279 / 287 | 308 | 323 |
| 65.3 | quadratic_fraction_vertex | record | 79/79 and 79/79 | 263 / 280 / 293 | 307 | 296 |
| 65.3 | quadratic_gate_linear | record | 79/79 and 79/79 | 291 / 300 / 310 | 331 | 322 |
| 65.3 | quadratic_vertex_interval_endpoint | record | 72/72 and 72/72 | 313 / 327 / 335 | 356 | 329 |
| 65.3 | quadratic_vertex_max | record | 81/81 and 81/81 | 242 / 253 / 262 | 276 | 265 |
| 65.3 | quadratic_vertex_min | record | 89/89 and 89/89 | 242 / 254 / 265 | 279 | 267 |
| 65.4 | cubic_boundary_interior_min | record | 109/109 and 109/109 | 365 / 377 / 437 | 458 | 508 |
| 65.4 | no_critical_endpoint_min | record | 75/75 and 75/75 | 309 / 327 / 335 | 356 | 329 |
| 65.4 | open_interval_interior_max | record | 100/100 and 100/100 | 313 / 327 / 337 | 358 | 328 |
| 65.4 | repeated_critical_max | record | 66/66 and 66/66 | 350 / 359 / 370 | 391 | 363 |
| 65.5 | constant_all_min | beside | beside record only (§5), `t` and `u` pass | 277 (the one record) | 298 | - |
| 65.5 | decreasing_endpoint_max | record | 100/100 and 100/100 | 286 / 297 / 306 | 327 | 320 |
| 65.5 | increasing_endpoint_max | record | 109/109 and 109/109 | 283 / 294 / 305 | 326 | 318 |
| 65.5 | open_endpoint_sup_monotone | record | 61/61 and 61/61 | 153 / 162 / 170 | 320 | 165 |
| 65.6 | assembly_domain_filter_min | record | 65/65 and 65/65 | 304 / 320 / 332 | 352 | 375 |
| 65.6 | assembly_endpoint_stationary_max | record | 67/67 and 67/67 | 317 / 323 / 330 | 351 | 323 |
| 65.6 | assembly_finite_gate_min | record | 77/77 and 77/77 | 298 / 303 / 317 | 337 | 360 |
| 65.6 | assembly_infeasible_gate | none | none (fold): `D \ {p} = ∅` form 97/97 | - | - | - |
| 66.3 | boundary_no_stationary_min | record | 63/63 and 63/63 | 310 / 326 / 343 | 364 | 340 |
| 66.3 | flat_global_min | beside | beside record only (§5), `t` and `u` pass | 220 (the one record) | 234 | - |
| 66.3 | fraction_stationary_global_min | record | 94/94 and 94/94 | 244 / 277.5 / 293 | 307 | 293 |
| 66.3 | stationary_global_min | record | 109/109 and 109/109 | 226 / 247 / 257 | 271 | 259 |
| 66.4 | absolute_shift_subgradient | record | 100/100 and 100/100 | 261 / 281 / 289 | 303 | 293 |
| 66.4 | absolute_zero_subgradient | none | none (fold): host lane's form 109/109 | - | - | - |
| 66.4 | hinge_flat_subgradient | beside | beside record only (§5), `t` and `u` pass | 271 (the one record) | 285 | - |
| 66.4 | max_affine_subgradient | record | 94/94 and 94/94 | 292 / 323.5 / 343 | 357 | 346 |
| 66.6 | assembly_abs_subgradient | record | 55/55 and 55/55 | 340 / 357 / 365 | 386 | 357 |
| 66.6 | assembly_convex_boundary | record | 78/78 and 78/78 | 309 / 322 / 337 | 358 | 334 |
| 66.6 | assembly_convex_stationary | record | 109/109 and 109/109 | 245 / 276 / 291 | 305 | 292 |
| 66.6 | assembly_empty_convex_domain | none | none (fold): empty-set form 94/94 | - | - | - |

No lane of this file has a record over 512 tokens. The largest is 65.4
`cubic_boundary_interior_min` at 437 (v2: 458, v1: 508). There are no
controls: `u` pins every value lane (STYLE.md §5.4), and the linter
kernel-checks `u` with each record.

Why the lanes changed size in v2.1. STYLE.md v2.1 (§5.6, item k) writes the
extremum set of a bound one-variable function as its image: `f '' D`
(`f '' (D \ {p})`, `f '' (D ∩ Set.Ici 0)` with a gate) and `Set.range f` on
ℝ. v2 required the set-builder `{v : ℝ | ∃ x : ℝ, x ∈ D ∧ v = f x}`. The
image unfolds to the same `⟨x, h, rfl⟩` patterns, so every proof is unchanged,
and the largest record of each lane is 21 tokens shorter with a domain and 14
without one (the table above). 65.5 `open_endpoint_sup_monotone` changed most:
its statement is `IsLUB (f '' D) s ∧ s ∉ f '' D`, and its proof is v1's image
rewrite again, `norm_num [Set.image_mul_left_Ioo]` then
`exact isLUB_Ioo (by norm_num)` (`simp` rewrites the identity image of `f x = x`
by itself). The largest record is 170 tokens (v2: 320, v1: 165); the 5 tokens
over v1 are the `D` binder that STYLE.md §4.3 requires, because `D` occurs
twice. "No max" is `s ∉ f '' D` (the supremum is not a value of `f` on `D`),
5 tokens shorter than v2's `∀ x ∈ D, f x < s`, and the 65.1 beside record
uses the same form. Eight lanes are still 2 to 9 tokens over v1 (for example
65.4 `repeated_critical_max` 370 against 363): v1 wrote the domain literal in
place twice, and the §4.3 names rule binds it.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds ... --payload`
(re-checked against the live draws of seeds 1-400: every record and token count
below is byte-identical). Seeds 9 (65.1), 5 (65.5), 5 and 9 (66.4), 5 and 9
(66.6) reach the open-interval, constant, hinge, max-affine, abs-on-interval
and empty-constraint lanes. `cert_payload` and `numeric_answer` are `None` on
every draw of the module.

65.1 seed 1, `tokens 79`:
```text
Find feasible minimizers of $f(x)=1/(x−4)$ over $D={4}$.
<|S|>
<|0|> $obj=f(x)=1/(x−4)$
<|1|> $D={4}$
<|2|> $gate:x!=4$
<|3|> $C={}$
<|4|> $opt=none$
<|/S|>
<|A|>
no feasible x
<|/A|>
```

65.1 seed 2, `tokens 136`:
```text
Optimize $1/(x+3)$ on the finite domain ${−7,−6,2}$: give the minimum.
<|S|>
<|0|> $obj=f(x)=1/(x+3)$
<|1|> $D={−7,−6,2}$
<|2|> $gate:x!=−3$
<|3|> $f(−7)=−1/4$
<|4|> $f(−6)=−1/3$
<|5|> $f(2)=1/5$
<|6|> $min=−1/3 at x=−6$
<|/S|>
<|A|>
−1/3 at x=−6
<|/A|>
```

65.1 seed 9, `tokens 85`:
```text
For the open interval $(4,10)$, find the maximum of $x$ if attained.
<|S|>
<|0|> $obj=f(x)=x$
<|1|> $D=(4,10)$
<|2|> $gate:4<x<10$
<|3|> $sup=10$
<|4|> $max=none$
<|/S|>
<|A|>
sup 10, no max
<|/A|>
```

65.2 seed 1, `tokens 95`:
```text
Find all maximizers of $x^2$ on ${−2,0,2}$.
<|S|>
<|0|> $D={−2,0,2}$
<|1|> $f(−2)=4$
<|2|> $f(0)=0$
<|3|> $f(2)=4$
<|4|> $max=4$
<|5|> $argmax={−2,2}$
<|/S|>
<|A|>
4 at x=−2,2
<|/A|>
```

65.3 seed 2, `tokens 175`:
```text
Find the minimum of $f(x)=x^2+6x+3$.
<|S|>
<|0|> $f(x)=x^2+6x+3$
<|1|> $a=1>0$
<|2|> $x_v=−b/(2a)=−6/(2·1)$
<|3|> $x_v=−6÷2=−3$
<|4|> $f(−3)=1·(−3)^2+6·(−3)+3$
<|5|> $f(−3)=1·9−18+3$
<|6|> $f(−3)=9−18+3$
<|7|> $f(−3)=−6$
<|8|> $min=−6 at x=−3$
<|/S|>
<|A|>
−6 at x=−3
<|/A|>
```

65.4 seed 1, `tokens 101`:
```text
Maximize $f(x)=−(x−1)^2+3$ on $(0,3)$.
<|S|>
<|0|> $D=(0,3)$
<|1|> $f'(x)=−2(x−1)$
<|2|> $f'(x)=0 -> x=1$
<|3|> $C={1}$
<|4|> $f(1)=3$
<|5|> $max=3 at x=1$
<|/S|>
<|A|>
3 at x=1
<|/A|>
```

65.4 seed 2, `tokens 279`:
```text
Compute the boundary and stationary candidates for $x^3−3x$ on $[−2,4]$ and give the min.
<|S|>
<|0|> $D=[−2,4]$
<|1|> $f'(x)=3x^2−3$
<|2|> $f'(x)=0 -> x=−1,1$
<|3|> $C={−2,−1,1,4}$
<|4|> $f(−2)=(−2)^3−3·(−2)$
<|5|> $f(−2)=−8+6$
<|6|> $f(−2)=−2$
<|7|> $f(−1)=(−1)^3−3·(−1)$
<|8|> $f(−1)=−1+3$
<|9|> $f(−1)=2$
<|0|> $f(1)=1^3−3·1$
<|1|> $f(1)=1−3$
<|2|> $f(1)=−2$
<|3|> $f(4)=4^3−3·4$
<|4|> $f(4)=64−12$
<|5|> $f(4)=52$
<|6|> $min=−2 at x=−2,1$
<|/S|>
<|A|>
−2 at x=−2,1
<|/A|>
```

65.5 seed 5, `tokens 82`:
```text
Find all minimizers of the constant function $2$ on $[2,3]$.
<|S|>
<|0|> $D=[2,3]$
<|1|> $f'(x)=0$
<|2|> $const:D$
<|3|> $min=2$
<|4|> $argmin=[2,3]$
<|/S|>
<|A|>
2 at every x in [2,3]
<|/A|>
```

66.4 seed 1, `tokens 98`:
```text
Minimize $f(x)=5|x−6|+6$ using subgradients.
<|S|>
<|0|> $f(x)=5|x−6|+6$
<|1|> $partial f(6)=[−5,5]$
<|2|> $0 in [−5,5]$
<|3|> $f(6)=6$
<|4|> $min=6 at x=6$
<|/S|>
<|A|>
6 at x=6
<|/A|>
```

66.4 seed 5, `tokens 102`:
```text
Use a subgradient gate to find the minimum of the hinge $\max(0,1−x)$.
<|S|>
<|0|> $f(x)=\max(0,1−x)$
<|1|> $x>=1 -> f(x)=0$
<|2|> $partial f(2)={0}$
<|3|> $0 in {0}$
<|4|> $min=0$
<|5|> $argmin=[1,infty)$
<|/S|>
<|A|>
0 at x>=1
<|/A|>
```

66.4 seed 9, `tokens 139`:
```text
Use the max−affine subgradient gate for $\max(x+3,−x−1)$.
<|S|>
<|0|> $f(x)=max(x+3,−x−1)$
<|1|> $x+3=−x−1 -> x=−2$
<|2|> $partial f(−2)=conv{−1,1}$
<|3|> $partial f(−2)=[−1,1]$
<|4|> $0 in [−1,1]$
<|5|> $f(−2)=1$
<|6|> $min=1 at x=−2$
<|/S|>
<|A|>
1 at x=−2
<|/A|>
```

66.6 seed 5, `tokens 123`:
```text
Minimize $f(x)=3|x−4|$ on $[3,8]$.
<|S|>
<|0|> $obj=f(x)=3|x−4|$
<|1|> $D=[3,8]$
<|2|> $convex$
<|3|> $partial f(4)=[−3,3]$
<|4|> $0 in [−3,3]$
<|5|> $4 in D$
<|6|> $f(4)=0$
<|7|> $min=0 at x=4$
<|/S|>
<|A|>
0 at x=4
<|/A|>
```

66.6 seed 9, `tokens 94`:
```text
Check feasibility before optimizing $x^2$ on $x\ge4,x\le1$.
<|S|>
<|0|> $obj=f(x)=x^2$
<|1|> $D={x:x>=4,x<=1}$
<|2|> $gate:x>=4$
<|3|> $gate:x<=1$
<|4|> $C={}$
<|5|> $opt=none$
<|/S|>
<|A|>
no feasible x
<|/A|>
```

## 4. Instance and IR

One IR shape covers the family. Facts come from the question; relations are
the DSL's own steps (candidates, evaluate, select).

Facts (`olympiad.ir.2`):

- `f := SymExpr`, the objective as written in the question;
- the domain, one of `D := {d1, ..., dn}` (finite, question order, which is
  ascending), `lo, hi` with `closed` or `open`, or `R`;
- `sense := min | max`, read from the question word (§6 lists the templates
  that force it without a word, and the ones that hide it);
- `names`: which of `f`, `D` the question names by a letter. Both are Lean
  binders in every statement (they occur twice, STYLE.md §4.3); the question's
  letter only fixes the binder order, which is question order.

Relations:

- finite: `C := [d in D : d not a pole, d in the root domain]` (`pred`), `m := min/max f(C)`, `A := [c in C : f(c) = m]`;
- closed interval: `K := solve(f', x)` (`sym`), `C := {lo, hi} ∪ {k in K : lo <= k <= hi}`, `m`, `A`;
- open interval: `C := {k in K : lo < k < hi}`, `s := sup`, `A := [c in C : f(c) = s]`;
- R, smooth: `c := solve(f', x)`, `m := f(c)`; non-smooth: the kink of `c|g|+k`, or `solve(g1 = g2)` for `max(g1, g2)`.

`answer_type`: a tagged record. The comparator reads it with `type: record`
and a `read:` pattern (STYLE.md §7): `$0 at x=$1 => ($0, {$1})` for "value at
points" (all points, so ties compare as a set), `sup $0, no max => $0` for the
open-interval supremum, `$0 at every x in [$1, $2] => ($0, $1, $2)` and
`$0 at every x => $0` for a constant objective, `$0 at x ≥ $1 => ($0, $1)` for
the hinge (the last three are beside designs in the §3.1 notation). Each Lean
record declares the matching `hole:` (`v ; S` for "value at points").

Migration note. Every value lives only as a local of a `_draw_*` staticmethod
and leaves the generator as formatted strings inside `_Case(question_templates,
steps, answer)`. `_problem()` (:204-217) sets `spin_slots={}`,
`numeric_answer=None`, `symbolic_answer=answer` and no `cert_payload`. To emit
the IR, each draw must return its parameters next to the `_Case`, and the
template index it chose (needed for the §8 template exclusions):

| draw (file:line) | parameters to expose |
|---|---|
| 65.1 `_draw_reciprocal_min_gate` :896, `_draw_reciprocal_empty_gate` :929 | `p`, `domain` |
| 65.1 `_draw_root_domain_singleton_min` :944 | `k`, `domain` |
| 65.1 `_draw_open_endpoint_sup` :975 | `lo`, `hi` |
| 65.2 :1009, :1035, :1050, :1079 | `b`/`a`/`k`/`c`, `domain` |
| 65.3 `_integer_vertex_case` :1133, :1169, :1197, :1229 | `a, b, c` or `h, k` or `m, c`; `lo, hi`; `mode` |
| 65.4 :1285, :1324, :1342, :1376 | `p_crit`/`c, h`/`b`; `lo, hi`; `mode` |
| 65.5 :1424, :1446, :1466, :1482 | `m, b` or `c`; `lo, hi` |
| 65.6 :1519, :1548, :1583, :1598 | `k`/`p`/`c`; `domain` or `lo, hi` |
| 66.3 :2097, :2120, :2154, :2168 | `a, k`/`h`/`c`/`a, b, c`; `lo, hi` |
| 66.4 :2213, :2228, :2252, :2276 | `c`/`c, a, k`/`t`/`b1, b2` |
| 66.6 :2463, :2490, :2524, :2551 | `a, b, c`/`h`/`c, a`; `lo, hi`/`p, q` |

## 5. Tool records

Every record below is rendered by `scripts/trace_design/make_record.py` from
the live draw and checked by `scripts/trace_design/lint_records.py`: the
question is the sampler's, the phrase and its position come from the seed
(STYLE.md §2.1), the guess is the DSL answer with U+2212 minus, and the body and
the lane's uniqueness theorem `u` are kernel-checked. Each record lane has its
representative record (the pilot's §3 seed where that seed is clean, else the
first clean seed) and, when it differs, the lane's largest record in seeds
1-400 by token count. There are no controls: `u` proves that the statement
pins every hole (STYLE.md §5.4).

Each lane block lists the fewest `signature:` templates that match the
signature of every clean draw of its lanes in seeds 1-400, found by
generalizing every draw's signature and a greedy cover, and checked with the
linter's matcher. A block has several templates for two reasons, neither of
them a choice: the binder order follows the question (`f` first or `D`
first), and the objective's terms change shape with their coefficients
(`x ^ 2 + x`, `x ^ 2 @1 #1 * x`, `-x ^ 2`). A sign between two terms is one
`@k` slot. A literal or a hole in argument position is one `#(k)` or `?(k)`
slot, bare when nonnegative and parenthesized when negative (STYLE.md §8.4.2,
v2.1): `Set.Icc #(1) #(2)` matches `Set.Icc (-6) 5`, and `IsLeast (f '' D) ?(1)`
matches `IsLeast (f '' D) (-54)`. v2 needed one template per parenthesization,
and the 29 record lanes of this file had 223 templates; v2.1 has 99 in 26
blocks (the lanes of the template groups 65.3 and 65.5 share a block, STYLE.md
§5.3). With the 4 beside blocks the file has 103 `signature:` lines (v2: 227).

### Statement templates

`?1` is the predicted value, `?2` the predicted optimal set. `E` is the
objective as the question writes it, `F` the domain literal as the question
gives it.

```text
binders, in question order (both occur twice in the statement, STYLE.md §4.3):
  (f : ℝ → ℝ) (h1 : f = fun x : ℝ => E)   (D : Set ℝ) (h2 : D = F)
  F = {d1, ..., dn}   Set.Icc lo hi   Set.Ioo lo hi
finite or interval domain; the gate is part of the feasible set (F-1):
  IsLeast (f '' D) ?(1) ∧ {x ∈ D | f x = ?1} = ?2
  D \ {p} or D ∩ Set.Ici 0 replaces D in both conjuncts when the question has a gate:
  IsLeast (f '' (D \ {p})) ?(1) ∧ {x ∈ D \ {p} | f x = ?1} = ?2
domain R (the question states no domain, or states R); only f is bound:
  IsLeast (Set.range f) ?(1) ∧ {x : ℝ | f x = ?1} = ?2
open interval, no maximum (the supremum is not a value of f on D):
  IsLUB (f '' D) ?(1) ∧ ?1 ∉ f '' D
IsGreatest replaces IsLeast for a maximum.
empty feasible set (answer `no feasible x`; the outcome the fold lanes of §8 B-8 add):
  ({p} : Set ℝ) \ {p} = ∅        {x : ℝ | x ≥ a ∧ x ≤ b} = ∅
```

The second conjunct is the full optimal set, not one optimal point: it is what
rejects an incomplete tie, and STYLE.md §5.4 bans `IsMinOn` for that reason.

Uniqueness proofs (`u`), one per statement form. `h` is the hypothesis of `u`,
`t` the record's theorem, and each binder with its defining hypothesis is
instantiated by `_ rfl`:

```text
value and optimal set:  intro v1 v2 h
                        obtain rfl := (h _ rfl _ rfl).1.unique (t _ rfl _ rfl).1
                        exact ⟨rfl, (h _ rfl _ rfl).2.symm.trans (t _ rfl _ rfl).2⟩
supremum:               intro v1 h
                        exact (h _ rfl _ rfl).1.unique (t _ rfl _ rfl).1
```

A domain-R lane has one binder, so its `u` writes `(h _ rfl)` and `(t _ rfl)`.

Proof skeletons, fixed per (domain kind, objective class); only instance
numbers, the width of the `rfl | ...` pattern and the shape of the last lines
(one optimal point or two) change within a lane. Every hint list is a row of
the lane's `hints:` table:

- finite: `rintro _ ⟨x, rfl | rfl | rfl, rfl⟩ <;> norm_num` for the bound, and
  the same case split for the optimal set; `norm_num at *` when a gate
  hypothesis is present. No `simp only` line: `rintro` unfolds the image
  membership and the insert/singleton membership.
- affine: `linarith`, no hints.
- quadratic: `nlinarith [sq_nonneg (x ± $1)]`, the centre the first optimal
  point, sign-normalized (`x` alone for centre 0).
- cubic: the bound is `nlinarith [sq_nonneg (x ± $1), sq_nonneg (x ± $2)]` at the
  two stationary points; the optimal set adds
  `mul_nonneg (sub_nonneg.2 h5) (sub_nonneg.2 h6)` of the two interval bounds;
  a tie factors `f - v` in ascending root order and splits with
  `mul_eq_zero`.
- quartic `-(x-c)^4+h`: `nlinarith [sq_nonneg ((x ± $1) ^ 2)]`, then
  `pow_eq_zero_iff four_ne_zero`.
- `|g|`: `abs_nonneg` and `abs_cases`; `max`: `le_max_left`, `le_max_right`,
  `le_total` with `max_eq_left`/`max_eq_right`.
- open interval, no maximum: `simp` rewrites the image of the interval
  (`norm_num [Set.image_mul_left_Ioo]` for `k * x`; the image of `x - c` and
  `x + c` is a simp lemma, so the 65.1 beside record needs plain `norm_num`),
  which also proves `s ∉ Set.Ioo a s`; then `exact isLUB_Ioo (by norm_num)`.

### 65.1

#### 65.1 `open_endpoint_sup`

Beside record only (§6.3). Defect: every template: the answer is `sup <hi>, no max`, a copy of the interval (§8 B-5). The record below is the corrected question the sibling stage must emit, with the origin draw's seed and phrase. Its lane block is the sibling's contract.

```lane
stage: 65.1
lane: open_endpoint_sup
tool: lean
kind: value
type: record
read: sup $0, no max => $0
hole-type: ℝ
bind: #1=s1 #2=s2 #3=s3 @1=o1
signature: theorem t (D : Set ℝ) (h1 : D = Set.Ioo #(1) #(2)) (f : ℝ → ℝ) (h2 : f = fun x : ℝ => x @1 #3) : IsLUB (f '' D) ?(1) ∧ ?1 ∉ f '' D := by
proof: (value) => subst h1 h2
proof: (value) => norm_num
proof: (value) => exact isLUB_Ioo (by norm_num)
---
  intro v1 h
  exact (h _ rfl _ rfl).1.unique (t _ rfl _ rfl).1
```

```record
stage: 65.1
lane: open_endpoint_sup
seed: 9
source: beside
tool: lean
kind: value
note: §8 B-5: the objective is x+c with c drawn nonzero, so the supremum is computed, not copied from the interval
tokens: 146
---
For the open interval $(4,10)$, find the maximum of $x−3$ if attained.
<|tool|>lean
import Mathlib
theorem t (D : Set ℝ) (h1 : D = Set.Ioo 4 10) (f : ℝ → ℝ) (h2 : f = fun x : ℝ => x - 3) : IsLUB (f '' D) 7 ∧ 7 ∉ f '' D := by
  subst h1 h2
  norm_num
  exact isLUB_Ioo (by norm_num)
<|/tool|>
<|A|>sup 7, no max<|/A|><|endoftext|>
```

#### 65.1 `reciprocal_empty_gate`

No tool variant of its own: fold into reciprocal_min_gate (§8 B-8). The empty-set outcome kernel-checks in its v2 form (unchanged in v2.1) on every draw of the lane in seeds 1-400 (100/100): `({p} : Set ℝ) \ {p} = ∅`, proof `simp`. The domain is used once, so it is written in place and `f` is not bound (§4.3).

#### 65.1 `reciprocal_min_gate`

Class: finite, pole gate. Records: seeds 2, 364. Largest admitted record of seeds 1-400: seed 364, 305 tokens (v2: 341, v1: 361).

```lane
stage: 65.1
lane: reciprocal_min_gate
tool: lean
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
declare: functions=f
op: search('^For', q) => finite_min_punctured(m2, n1, n2, n3)
op: search('\\(x[+−]', q) => finite_min_punctured(m1, n3, n4, n5)
op: finite_min_punctured(m1, n2, n3, n4)
```

```record
stage: 65.1
lane: reciprocal_min_gate
seed: 2
source: sampler
tool: lean
kind: value
tokens: 304
---
Optimize $1/(x+3)$ on the finite domain ${−7,−6,2}$: give the minimum.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 1 / (x + 3)) (D : Set ℝ) (h2 : D = {-7, -6, 2}) : IsLeast (f '' (D \ {-3})) (-1 / 3) ∧ {x ∈ D \ {-3} | f x = -1 / 3} = {-6} := by
  subst h1 h2
  refine ⟨⟨⟨-6, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨rfl | rfl | rfl, h3⟩, rfl⟩ <;> norm_num at *
  · ext x
    constructor
    · rintro ⟨⟨rfl | rfl | rfl, h4⟩, h5⟩ <;> norm_num at *
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−1/3 at x=−6<|/A|><|endoftext|>
```

```record
stage: 65.1
lane: reciprocal_min_gate
seed: 364
source: sampler
tool: lean
kind: value
tokens: 305
---
Optimize $1/(x+3)$ on the finite domain ${−8,−6,−1}$: give the minimum.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 1 / (x + 3)) (D : Set ℝ) (h2 : D = {-8, -6, -1}) : IsLeast (f '' (D \ {-3})) (-1 / 3) ∧ {x ∈ D \ {-3} | f x = -1 / 3} = {-6} := by
  subst h1 h2
  refine ⟨⟨⟨-6, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨rfl | rfl | rfl, h3⟩, rfl⟩ <;> norm_num at *
  · ext x
    constructor
    · rintro ⟨⟨rfl | rfl | rfl, h4⟩, h5⟩ <;> norm_num at *
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−1/3 at x=−6<|/A|><|endoftext|>
```

#### 65.1 `root_domain_singleton_min`

Class: finite, root gate. Records: seeds 5, 36. Largest admitted record of seeds 1-400: seed 36, 298 tokens (v2: 335, v1: 362).

```lane
stage: 65.1
lane: root_domain_singleton_min
tool: lean
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
declare: functions=f
op: search('^For', q) => finite_min_nonneg(m2, n1, n2, n3)
op: search('sqrt\\{x\\}[+−-]', q) => finite_min_nonneg(m1, n2, n3, n4)
op: finite_min_nonneg(m1, n1, n2, n3)
```

```record
stage: 65.1
lane: root_domain_singleton_min
seed: 5
source: sampler
tool: lean
kind: value
tokens: 296
---
Find the minimum of $f(x)=\sqrt{x}+3$ over $D={−4,0,4}$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => √x + 3) (D : Set ℝ) (h2 : D = {-4, 0, 4}) : IsLeast (f '' (D ∩ Set.Ici 0)) 3 ∧ {x ∈ D ∩ Set.Ici 0 | f x = 3} = {0} := by
  subst h1 h2
  refine ⟨⟨⟨0, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨rfl | rfl | rfl, h3⟩, rfl⟩ <;> norm_num at *
  · ext x
    constructor
    · rintro ⟨⟨rfl | rfl | rfl, h4⟩, h5⟩ <;> norm_num at *
    · rintro rfl
      norm_num
<|/tool|>
<|A|>3 at x=0<|/A|><|endoftext|>
```

```record
stage: 65.1
lane: root_domain_singleton_min
seed: 36
source: sampler
tool: lean
kind: value
tokens: 298
---
Find the minimum of $f(x)=\sqrt{x}−2$ over $D={−1,0,4}$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => √x - 2) (D : Set ℝ) (h2 : D = {-1, 0, 4}) : IsLeast (f '' (D ∩ Set.Ici 0)) (-2) ∧ {x ∈ D ∩ Set.Ici 0 | f x = -2} = {0} := by
  subst h1 h2
  refine ⟨⟨⟨0, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨rfl | rfl | rfl, h3⟩, rfl⟩ <;> norm_num at *
  · ext x
    constructor
    · rintro ⟨⟨rfl | rfl | rfl, h4⟩, h5⟩ <;> norm_num at *
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−2 at x=0<|/A|><|endoftext|>
```

### 65.2

#### 65.2 `finite_negative_max`

Class: finite. Records: seeds 9, 368. Largest admitted record of seeds 1-400: seed 387, 270 tokens (v2: 305, v1: 321).

```lane
stage: 65.2
lane: finite_negative_max
tool: lean
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
declare: functions=f
op: search('^Over', q) => finite_max(m2, n1, n2, n3)
op: finite_max(m1, n3, n4, n5)
```

```record
stage: 65.2
lane: finite_negative_max
seed: 9
source: sampler
tool: lean
kind: value
tokens: 267
---
Maximize $f(x)=−x^2−5$ over $x\in{−4,−2,−1}$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => -x ^ 2 - 5) (D : Set ℝ) (h2 : D = {-4, -2, -1}) : IsGreatest (f '' D) (-6) ∧ {x ∈ D | f x = -6} = {-1} := by
  subst h1 h2
  refine ⟨⟨⟨-1, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, rfl | rfl | rfl, rfl⟩ <;> norm_num
  · ext x
    constructor
    · rintro ⟨rfl | rfl | rfl, h3⟩ <;> norm_num at *
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−6 at x=−1<|/A|><|endoftext|>
```

```record
stage: 65.2
lane: finite_negative_max
seed: 368
source: sampler
tool: lean
kind: value
tokens: 269
---
Maximize $f(x)=−x^2−5$ over $x\in{−6,−3,6}$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => -x ^ 2 - 5) (D : Set ℝ) (h2 : D = {-6, -3, 6}) : IsGreatest (f '' D) (-14) ∧ {x ∈ D | f x = -14} = {-3} := by
  subst h1 h2
  refine ⟨⟨⟨-3, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, rfl | rfl | rfl, rfl⟩ <;> norm_num
  · ext x
    constructor
    · rintro ⟨rfl | rfl | rfl, h3⟩ <;> norm_num at *
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−14 at x=−3<|/A|><|endoftext|>
```

```record
stage: 65.2
lane: finite_negative_max
seed: 387
source: sampler
tool: lean
kind: value
tokens: 270
---
Maximize $f(x)=−x^2−2$ over $x\in{−6,−4,−3}$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => -x ^ 2 - 2) (D : Set ℝ) (h2 : D = {-6, -4, -3}) : IsGreatest (f '' D) (-11) ∧ {x ∈ D | f x = -11} = {-3} := by
  subst h1 h2
  refine ⟨⟨⟨-3, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, rfl | rfl | rfl, rfl⟩ <;> norm_num
  · ext x
    constructor
    · rintro ⟨rfl | rfl | rfl, h3⟩ <;> norm_num at *
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−11 at x=−3<|/A|><|endoftext|>
```

#### 65.2 `finite_quadratic_max`

Class: finite. Records: seeds 2, 287. Largest admitted record of seeds 1-400: seed 390, 282 tokens (v2: 318, v1: 336).

```lane
stage: 65.2
lane: finite_quadratic_max
tool: lean
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
declare: functions=f
op: search('^Over', q) => finite_max(m2, n1, n2, n3, n4)
op: search('x\\^2[+−-]\\d', q) => finite_max(m1, n3, n4, n5, n6)
op: finite_max(m1, n2, n3, n4, n5)
```

```record
stage: 65.2
lane: finite_quadratic_max
seed: 2
source: sampler
tool: lean
kind: value
tokens: 276
---
Over ${−5,−4,−2,−1}$, find the maximum of $x^2−6x$.
<|tool|>lean
import Mathlib
theorem t (D : Set ℝ) (h1 : D = {-5, -4, -2, -1}) (f : ℝ → ℝ) (h2 : f = fun x : ℝ => x ^ 2 - 6 * x) : IsGreatest (f '' D) 55 ∧ {x ∈ D | f x = 55} = {-5} := by
  subst h1 h2
  refine ⟨⟨⟨-5, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, rfl | rfl | rfl | rfl, rfl⟩ <;> norm_num
  · ext x
    constructor
    · rintro ⟨rfl | rfl | rfl | rfl, h3⟩ <;> norm_num at *
    · rintro rfl
      norm_num
<|/tool|>
<|A|>55 at x=−5<|/A|><|endoftext|>
```

```record
stage: 65.2
lane: finite_quadratic_max
seed: 287
source: sampler
tool: lean
kind: value
tokens: 281
---
Enumerate $f(x)=x^2+3x$ on ${−5,−4,−2,0}$ and return the max.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => x ^ 2 + 3 * x) (D : Set ℝ) (h2 : D = {-5, -4, -2, 0}) : IsGreatest (f '' D) 10 ∧ {x ∈ D | f x = 10} = {-5} := by
  subst h1 h2
  refine ⟨⟨⟨-5, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, rfl | rfl | rfl | rfl, rfl⟩ <;> norm_num
  · ext x
    constructor
    · rintro ⟨rfl | rfl | rfl | rfl, h3⟩ <;> norm_num at *
    · rintro rfl
      norm_num
<|/tool|>
<|A|>10 at x=−5<|/A|><|endoftext|>
```

```record
stage: 65.2
lane: finite_quadratic_max
seed: 390
source: sampler
tool: lean
kind: value
tokens: 282
---
Enumerate $f(x)=x^2−2x$ on ${−6,−5,−2,−1}$ and return the max.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => x ^ 2 - 2 * x) (D : Set ℝ) (h2 : D = {-6, -5, -2, -1}) : IsGreatest (f '' D) 48 ∧ {x ∈ D | f x = 48} = {-6} := by
  subst h1 h2
  refine ⟨⟨⟨-6, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, rfl | rfl | rfl | rfl, rfl⟩ <;> norm_num
  · ext x
    constructor
    · rintro ⟨rfl | rfl | rfl | rfl, h3⟩ <;> norm_num at *
    · rintro rfl
      norm_num
<|/tool|>
<|A|>48 at x=−6<|/A|><|endoftext|>
```

#### 65.2 `finite_rational_min`

Class: finite. Records: seeds 5, 365. Largest admitted record of seeds 1-400: seed 365, 290 tokens (v2: 327, v1: 348).

```lane
stage: 65.2
lane: finite_rational_min
tool: lean
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
declare: functions=f
op: search('^Over', q) => finite_min_fractions(m2, n1, n2, n3, n4, n5, n6)
op: search('\\dx\\$', q) => finite_min_fractions(m1, n2, n3, n4, n5, n6, n7)
op: finite_min_fractions(m1, n1, n2, n3, n4, n5, n6)
```

```record
stage: 65.2
lane: finite_rational_min
seed: 5
source: sampler
tool: lean
kind: value
tokens: 270
---
Enumerate $6x$ on ${1/2,3/2,5/2}$ and return the min.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 6 * x) (D : Set ℝ) (h2 : D = {1 / 2, 3 / 2, 5 / 2}) : IsLeast (f '' D) 3 ∧ {x ∈ D | f x = 3} = {1 / 2} := by
  subst h1 h2
  refine ⟨⟨⟨1 / 2, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, rfl | rfl | rfl, rfl⟩ <;> norm_num
  · ext x
    constructor
    · rintro ⟨rfl | rfl | rfl, h3⟩ <;> norm_num at *
    · rintro rfl
      norm_num
<|/tool|>
<|A|>3 at x=1/2<|/A|><|endoftext|>
```

```record
stage: 65.2
lane: finite_rational_min
seed: 365
source: sampler
tool: lean
kind: value
tokens: 290
---
Enumerate $3x$ on ${−5/2,−3/2,−1/2}$ and return the min.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 3 * x) (D : Set ℝ) (h2 : D = {-5 / 2, -3 / 2, -1 / 2}) : IsLeast (f '' D) (-15 / 2) ∧ {x ∈ D | f x = -15 / 2} = {-5 / 2} := by
  subst h1 h2
  refine ⟨⟨⟨-5 / 2, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, rfl | rfl | rfl, rfl⟩ <;> norm_num
  · ext x
    constructor
    · rintro ⟨rfl | rfl | rfl, h3⟩ <;> norm_num at *
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−15/2 at x=−5/2<|/A|><|endoftext|>
```

#### 65.2 `finite_tie_argmax`

Class: finite. Records: seeds 1, 118. Largest admitted record of seeds 1-400: seed 118, 270 tokens (v2: 308, v1: 323).

```lane
stage: 65.2
lane: finite_tie_argmax
tool: lean
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
declare: functions=f
op: search('^Over', q) => finite_max_tie(m2, n1, n2, n3)
op: finite_max_tie(m1, n2, n3, n4)
```

```record
stage: 65.2
lane: finite_tie_argmax
seed: 1
source: sampler
tool: lean
kind: value
tokens: 263
---
Find all maximizers of $x^2$ on ${−2,0,2}$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => x ^ 2) (D : Set ℝ) (h2 : D = {-2, 0, 2}) : IsGreatest (f '' D) 4 ∧ {x ∈ D | f x = 4} = {-2, 2} := by
  subst h1 h2
  refine ⟨⟨⟨2, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, rfl | rfl | rfl, rfl⟩ <;> norm_num
  · ext x
    constructor
    · rintro ⟨rfl | rfl | rfl, h3⟩ <;> norm_num at *
    · rintro (rfl | rfl) <;> norm_num
<|/tool|>
<|A|>4 at x=−2,2<|/A|><|endoftext|>
```

```record
stage: 65.2
lane: finite_tie_argmax
seed: 118
source: sampler
tool: lean
kind: value
tokens: 270
---
Maximize $f(x)=x^2$ over $x\in{−5,0,5}$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => x ^ 2) (D : Set ℝ) (h2 : D = {-5, 0, 5}) : IsGreatest (f '' D) 25 ∧ {x ∈ D | f x = 25} = {-5, 5} := by
  subst h1 h2
  refine ⟨⟨⟨5, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, rfl | rfl | rfl, rfl⟩ <;> norm_num
  · ext x
    constructor
    · rintro ⟨rfl | rfl | rfl, h3⟩ <;> norm_num at *
    · rintro (rfl | rfl) <;> norm_num
<|/tool|>
<|A|>25 at x=−5,5<|/A|><|endoftext|>
```

### 65.3

#### 65.3 `quadratic_fraction_vertex` `quadratic_vertex_max` `quadratic_vertex_min`

Template group (STYLE.md §5.3, L53): `quadratic_fraction_vertex`, `quadratic_vertex_max`, `quadratic_vertex_min` share question templates, so one lane block covers them. `quadratic_fraction_vertex` (R, polynomial): records seeds 5, 30; largest admitted record of seeds 1-400: seed 30, 293 tokens (v2: 307, v1: 296). `quadratic_vertex_max` (R, polynomial): records seeds 1, 343; largest admitted record of seeds 1-400: seed 343, 262 tokens (v2: 276, v1: 265). `quadratic_vertex_min` (R, polynomial): records seeds 2, 113; largest admitted record of seeds 1-400: seed 113, 265 tokens (v2: 279, v1: 267).

```lane
stage: 65.3
lane: quadratic_fraction_vertex quadratic_vertex_max quadratic_vertex_min
tool: lean
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
declare: functions=f
op: search('(=|\\$)−', q) => vertex_max_range(m1)
op: vertex_min_range(m1)
```

```record
stage: 65.3
lane: quadratic_fraction_vertex
seed: 5
source: sampler
tool: lean
kind: value
tokens: 274
---
Compute the vertex of $−4x^2+7x−9$ and give the maximum.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => -4 * x ^ 2 + 7 * x - 9) : IsGreatest (Set.range f) (-95 / 16) ∧ {x : ℝ | f x = -95 / 16} = {7 / 8} := by
  subst h1
  refine ⟨⟨⟨7 / 8, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, rfl⟩
    nlinarith [sq_nonneg (x - 7 / 8)]
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
    constructor
    · intro h2
      nlinarith [sq_nonneg (x - 7 / 8)]
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−95/16 at x=7/8<|/A|><|endoftext|>
```

```record
stage: 65.3
lane: quadratic_fraction_vertex
seed: 30
source: sampler
tool: lean
kind: value
tokens: 286
---
Compute the vertex of $4x^2+11x−3$ and give the minimum.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 4 * x ^ 2 + 11 * x - 3) : IsLeast (Set.range f) (-169 / 16) ∧ {x : ℝ | f x = -169 / 16} = {-11 / 8} := by
  subst h1
  refine ⟨⟨⟨-11 / 8, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, rfl⟩
    nlinarith [sq_nonneg (x + 11 / 8)]
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
    constructor
    · intro h2
      nlinarith [sq_nonneg (x + 11 / 8)]
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−169/16 at x=−11/8<|/A|><|endoftext|>
```

```record
stage: 65.3
lane: quadratic_vertex_max
seed: 1
source: sampler
tool: lean
kind: value
tokens: 239
---
Compute the vertex maximum of $−x^2+2x−6$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => -x ^ 2 + 2 * x - 6) : IsGreatest (Set.range f) (-5) ∧ {x : ℝ | f x = -5} = {1} := by
  subst h1
  refine ⟨⟨⟨1, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, rfl⟩
    nlinarith [sq_nonneg (x - 1)]
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
    constructor
    · intro h2
      nlinarith [sq_nonneg (x - 1)]
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−5 at x=1<|/A|><|endoftext|>
```

```record
stage: 65.3
lane: quadratic_vertex_max
seed: 343
source: sampler
tool: lean
kind: value
tokens: 255
---
For $f(x)=−4x^2−16x+6$, return the maximum value and point.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => -4 * x ^ 2 - 16 * x + 6) : IsGreatest (Set.range f) 22 ∧ {x : ℝ | f x = 22} = {-2} := by
  subst h1
  refine ⟨⟨⟨-2, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, rfl⟩
    nlinarith [sq_nonneg (x + 2)]
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
    constructor
    · intro h2
      nlinarith [sq_nonneg (x + 2)]
    · rintro rfl
      norm_num
<|/tool|>
<|A|>22 at x=−2<|/A|><|endoftext|>
```

```record
stage: 65.3
lane: quadratic_vertex_min
seed: 2
source: sampler
tool: lean
kind: value
tokens: 243
---
Find the minimum of $f(x)=x^2+6x+3$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => x ^ 2 + 6 * x + 3) : IsLeast (Set.range f) (-6) ∧ {x : ℝ | f x = -6} = {-3} := by
  subst h1
  refine ⟨⟨⟨-3, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, rfl⟩
    nlinarith [sq_nonneg (x + 3)]
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
    constructor
    · intro h2
      nlinarith [sq_nonneg (x + 3)]
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−6 at x=−3<|/A|><|endoftext|>
```

```record
stage: 65.3
lane: quadratic_vertex_min
seed: 113
source: sampler
tool: lean
kind: value
tokens: 256
---
For $f(x)=3x^2+24x+7$, return the minimum value and point.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 3 * x ^ 2 + 24 * x + 7) : IsLeast (Set.range f) (-41) ∧ {x : ℝ | f x = -41} = {-4} := by
  subst h1
  refine ⟨⟨⟨-4, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, rfl⟩
    nlinarith [sq_nonneg (x + 4)]
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
    constructor
    · intro h2
      nlinarith [sq_nonneg (x + 4)]
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−41 at x=−4<|/A|><|endoftext|>
```

#### 65.3 `quadratic_gate_linear`

Class: closed interval, polynomial. Records: seeds 9, 204. Largest admitted record of seeds 1-400: seed 38, 295 tokens (v2: 331, v1: 322).

```lane
stage: 65.3
lane: quadratic_gate_linear
tool: lean
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
declare: functions=f
op: search('^With', q) and search('[Mm]ax', q) and len(n) == 5 => linear_max_icc(m2, n4, n5)
op: search('^With', q) and search('[Mm]ax', q) => linear_max_icc(m2, n3, n4)
op: search('^With', q) and len(n) == 5 => linear_min_icc(m2, n4, n5)
op: search('^With', q) => linear_min_icc(m2, n3, n4)
op: search('[Mm]ax', q) and len(n) == 4 => linear_max_icc(m1, n3, n4)
op: search('[Mm]ax', q) => linear_max_icc(m1, n2, n3)
op: len(n) == 4 => linear_min_icc(m1, n3, n4)
op: linear_min_icc(m1, n2, n3)
wording: 0
```

```record
stage: 65.3
lane: quadratic_gate_linear
seed: 9
source: sampler
tool: lean
kind: value
tokens: 290
---
Find the minimum of the linear quadratic−degenerate case $5x+3$ on $[−2,0]$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 5 * x + 3) (D : Set ℝ) (h2 : D = Set.Icc (-2) 0) : IsLeast (f '' D) (-7) ∧ {x ∈ D | f x = -7} = {-2} := by
  subst h1 h2
  refine ⟨⟨⟨-2, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    linarith
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      linarith
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−7 at x=−2<|/A|><|endoftext|>
```

```record
stage: 65.3
lane: quadratic_gate_linear
seed: 204
source: sampler
tool: lean
kind: value
tokens: 293
---
With $a=0$, optimize $−4x−3$ over $[−4,0]$: give the maximum.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => -4 * x - 3) (D : Set ℝ) (h2 : D = Set.Icc (-4) 0) : IsGreatest (f '' D) 13 ∧ {x ∈ D | f x = 13} = {-4} := by
  subst h1 h2
  refine ⟨⟨⟨-4, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    linarith
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      linarith
    · rintro rfl
      norm_num
<|/tool|>
<|A|>13 at x=−4<|/A|><|endoftext|>
```

```record
stage: 65.3
lane: quadratic_gate_linear
seed: 38
source: sampler
tool: lean
kind: value
tokens: 295
---
With $a=0$, optimize $2x−6$ over $[−5,−2]$: give the maximum.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 2 * x - 6) (D : Set ℝ) (h2 : D = Set.Icc (-5) (-2)) : IsGreatest (f '' D) (-10) ∧ {x ∈ D | f x = -10} = {-2} := by
  subst h1 h2
  refine ⟨⟨⟨-2, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    linarith
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      linarith
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−10 at x=−2<|/A|><|endoftext|>
```

#### 65.3 `quadratic_vertex_interval_endpoint`

Class: closed interval, polynomial. Records: seeds 7, 135, 395. Largest admitted record of seeds 1-400: seed 217, 298 tokens (v2: 356, v1: 329).

```lane
stage: 65.3
lane: quadratic_vertex_interval_endpoint
tool: lean
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
declare: functions=f pairs=interval
op: search('^For', q) and search('[Mm]ax', q) => quadratic_max_icc(m2, n1, n2)
op: search('^For', q) => quadratic_min_icc(m2, n1, n2)
op: search('[Mm]ax', q) and len(n) == 5 => quadratic_max_icc(m1, n4, n5)
op: search('[Mm]ax', q) => quadratic_max_icc(m1, n3, n4)
op: len(n) == 5 => quadratic_min_icc(m1, n4, n5)
op: quadratic_min_icc(m1, n3, n4)
```

```record
stage: 65.3
lane: quadratic_vertex_interval_endpoint
seed: 7
source: sampler
tool: lean
kind: value
tokens: 294
---
For $[−4,0]$, compute $\max ((x−1)^2−5)$.
<|tool|>lean
import Mathlib
theorem t (D : Set ℝ) (h1 : D = Set.Icc (-4) 0) (f : ℝ → ℝ) (h2 : f = fun x : ℝ => (x - 1) ^ 2 - 5) : IsGreatest (f '' D) 20 ∧ {x ∈ D | f x = 20} = {-4} := by
  subst h1 h2
  refine ⟨⟨⟨-4, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      nlinarith
    · rintro rfl
      norm_num
<|/tool|>
<|A|>20 at x=−4<|/A|><|endoftext|>
```

```record
stage: 65.3
lane: quadratic_vertex_interval_endpoint
seed: 135
source: sampler
tool: lean
kind: value
tokens: 297
---
Find the constrained minimum of $(x−14)^2+2$ over $[4,10]$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => (x - 14) ^ 2 + 2) (D : Set ℝ) (h2 : D = Set.Icc 4 10) : IsLeast (f '' D) 18 ∧ {x ∈ D | f x = 18} = {10} := by
  subst h1 h2
  refine ⟨⟨⟨10, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      nlinarith
    · rintro rfl
      norm_num
<|/tool|>
<|A|>18 at x=10<|/A|><|endoftext|>
```

```record
stage: 65.3
lane: quadratic_vertex_interval_endpoint
seed: 395
source: sampler
tool: lean
kind: value
tokens: 297
---
Maximize $f(x)=(x−5)^2−5$ on $[−1,0]$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => (x - 5) ^ 2 - 5) (D : Set ℝ) (h2 : D = Set.Icc (-1) 0) : IsGreatest (f '' D) 31 ∧ {x ∈ D | f x = 31} = {-1} := by
  subst h1 h2
  refine ⟨⟨⟨-1, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      nlinarith
    · rintro rfl
      norm_num
<|/tool|>
<|A|>31 at x=−1<|/A|><|endoftext|>
```

```record
stage: 65.3
lane: quadratic_vertex_interval_endpoint
seed: 217
source: sampler
tool: lean
kind: value
tokens: 298
---
Maximize $f(x)=(x+5)^2−5$ on $[−3,−1]$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => (x + 5) ^ 2 - 5) (D : Set ℝ) (h2 : D = Set.Icc (-3) (-1)) : IsGreatest (f '' D) 11 ∧ {x ∈ D | f x = 11} = {-1} := by
  subst h1 h2
  refine ⟨⟨⟨-1, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      nlinarith
    · rintro rfl
      norm_num
<|/tool|>
<|A|>11 at x=−1<|/A|><|endoftext|>
```

### 65.4

#### 65.4 `cubic_boundary_interior_min`

Class: closed interval, cubic. Records: seeds 2, 372, 203. Largest admitted record of seeds 1-400: seed 246, 447 tokens (v2: 458, v1: 508).

```lane
stage: 65.4
lane: cubic_boundary_interior_min
tool: lean
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
declare: functions=f
op: search('[Mm]ax', q) => cubic_max_icc(m1, n3, n4)
op: cubic_min_icc(m1, n3, n4)
```

```record
stage: 65.4
lane: cubic_boundary_interior_min
seed: 2
source: sampler
tool: lean
kind: value
tokens: 436
---
Compute the boundary and stationary candidates for $x^3−3x$ on $[−2,4]$ and give the min.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => x ^ 3 - 3 * x) (D : Set ℝ) (h2 : D = Set.Icc (-2) 4) : IsLeast (f '' D) (-2) ∧ {x ∈ D | f x = -2} = {-2, 1} := by
  subst h1 h2
  refine ⟨⟨⟨1, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith [mul_nonneg (by linarith : (0 : ℝ) ≤ x + 2) (sq_nonneg (x - 1))]
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Icc]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      have h8 : (x + 2) * (x ^ 2 - 2 * x + 1) = 0 := by linear_combination h7
      rcases mul_eq_zero.1 h8 with h9 | h9
      · obtain rfl : x = -2 := by linarith
        norm_num at *
      · obtain rfl : x = 1 := by nlinarith [sq_nonneg (x - 1)]
        norm_num
    · rintro (rfl | rfl)
      all_goals norm_num
<|/tool|>
<|A|>−2 at x=−2,1<|/A|><|endoftext|>
```

```record
stage: 65.4
lane: cubic_boundary_interior_min
seed: 372
source: sampler
tool: lean
kind: value
tokens: 441
---
Compute the boundary and stationary candidates for $x^3−27x$ on $[−6,5]$ and give the min.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => x ^ 3 - 27 * x) (D : Set ℝ) (h2 : D = Set.Icc (-6) 5) : IsLeast (f '' D) (-54) ∧ {x ∈ D | f x = -54} = {-6, 3} := by
  subst h1 h2
  refine ⟨⟨⟨3, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith [mul_nonneg (by linarith : (0 : ℝ) ≤ x + 6) (sq_nonneg (x - 3))]
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Icc]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      have h8 : (x + 6) * (x ^ 2 - 6 * x + 9) = 0 := by linear_combination h7
      rcases mul_eq_zero.1 h8 with h9 | h9
      · obtain rfl : x = -6 := by linarith
        norm_num at *
      · obtain rfl : x = 3 := by nlinarith [sq_nonneg (x - 3)]
        norm_num
    · rintro (rfl | rfl)
      all_goals norm_num
<|/tool|>
<|A|>−54 at x=−6,3<|/A|><|endoftext|>
```

```record
stage: 65.4
lane: cubic_boundary_interior_min
seed: 203
source: sampler
tool: lean
kind: value
tokens: 445
---
Compute the boundary and stationary candidates for $x^3−3x$ on $[−5,3]$ and give the min.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => x ^ 3 - 3 * x) (D : Set ℝ) (h2 : D = Set.Icc (-5) 3) : IsLeast (f '' D) (-110) ∧ {x ∈ D | f x = -110} = {-5} := by
  subst h1 h2
  refine ⟨⟨⟨-5, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith [mul_nonneg (by linarith : (0 : ℝ) ≤ x + 5) (sq_nonneg (x - 5 / 2))]
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Icc]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      have h8 : (x + 5) * (x ^ 2 - 5 * x + 22) = 0 := by linear_combination h7
      rcases mul_eq_zero.1 h8 with h9 | h9
      · obtain rfl : x = -5 := by linarith
        norm_num at *
      · obtain rfl : x = -5 := by nlinarith [sq_nonneg (x - 5 / 2)]
        norm_num
    · rintro (rfl | rfl)
      all_goals norm_num
<|/tool|>
<|A|>−110 at x=−5<|/A|><|endoftext|>
```

```record
stage: 65.4
lane: cubic_boundary_interior_min
seed: 246
source: sampler
tool: lean
kind: value
tokens: 447
---
Compute the boundary and stationary candidates for $x^3−27x$ on $[−7,6]$ and give the min.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => x ^ 3 - 27 * x) (D : Set ℝ) (h2 : D = Set.Icc (-7) 6) : IsLeast (f '' D) (-154) ∧ {x ∈ D | f x = -154} = {-7} := by
  subst h1 h2
  refine ⟨⟨⟨-7, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith [mul_nonneg (by linarith : (0 : ℝ) ≤ x + 7) (sq_nonneg (x - 7 / 2))]
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Icc]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      have h8 : (x + 7) * (x ^ 2 - 7 * x + 22) = 0 := by linear_combination h7
      rcases mul_eq_zero.1 h8 with h9 | h9
      · obtain rfl : x = -7 := by linarith
        norm_num at *
      · obtain rfl : x = -7 := by nlinarith [sq_nonneg (x - 7 / 2)]
        norm_num
    · rintro (rfl | rfl)
      all_goals norm_num
<|/tool|>
<|A|>−154 at x=−7<|/A|><|endoftext|>
```

#### 65.4 `no_critical_endpoint_min`

Class: closed interval, polynomial. Records: seeds 5, 98. Largest admitted record of seeds 1-400: seed 98, 299 tokens (v2: 356, v1: 329). Excluded templates (§8 B-1) are the `exclude:` predicates.

```lane
stage: 65.4
lane: no_critical_endpoint_min
tool: lean
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
declare: functions=f
op: quadratic_min_icc(m1, n3, n4)
exclude: search('^Compare the valid candidates for ', q)
```

```record
stage: 65.4
lane: no_critical_endpoint_min
seed: 5
source: sampler
tool: lean
kind: value
tokens: 292
---
Minimize $f(x)=x^2+6x$ on $[−9,−4]$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => x ^ 2 + 6 * x) (D : Set ℝ) (h2 : D = Set.Icc (-9) (-4)) : IsLeast (f '' D) (-8) ∧ {x ∈ D | f x = -8} = {-4} := by
  subst h1 h2
  refine ⟨⟨⟨-4, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      nlinarith
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−8 at x=−4<|/A|><|endoftext|>
```

```record
stage: 65.4
lane: no_critical_endpoint_min
seed: 98
source: sampler
tool: lean
kind: value
tokens: 299
---
Minimize $f(x)=x^2+10x$ on $[−13,−8]$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => x ^ 2 + 10 * x) (D : Set ℝ) (h2 : D = Set.Icc (-13) (-8)) : IsLeast (f '' D) (-16) ∧ {x ∈ D | f x = -16} = {-8} := by
  subst h1 h2
  refine ⟨⟨⟨-8, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      nlinarith
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−16 at x=−8<|/A|><|endoftext|>
```

#### 65.4 `open_interval_interior_max`

Class: open interval, polynomial. Records: seeds 1, 118. Largest admitted record of seeds 1-400: seed 394, 322 tokens (v2: 358, v1: 328).

```lane
stage: 65.4
lane: open_interval_interior_max
tool: lean
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
declare: functions=f
op: search('^For', q) => vertex_max_ioo(m2, n1, n2)
op: search('\\^2[+−]', q) => vertex_max_ioo(m1, n4, n5)
op: vertex_max_ioo(m1, n3, n4)
```

```record
stage: 65.4
lane: open_interval_interior_max
seed: 1
source: sampler
tool: lean
kind: value
tokens: 312
---
Maximize $f(x)=−(x−1)^2+3$ on $(0,3)$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => -(x - 1) ^ 2 + 3) (D : Set ℝ) (h2 : D = Set.Ioo 0 3) : IsGreatest (f '' D) 3 ∧ {x ∈ D | f x = 3} = {1} := by
  subst h1 h2
  refine ⟨⟨⟨1, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith [sq_nonneg (x - 1)]
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Ioo, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      nlinarith [sq_nonneg (x - 1)]
    · rintro rfl
      norm_num
<|/tool|>
<|A|>3 at x=1<|/A|><|endoftext|>
```

```record
stage: 65.4
lane: open_interval_interior_max
seed: 3
source: sampler
tool: lean
kind: value
tokens: 311
---
For $(0,3)$, compute the interior optimum of $−(x−1)^2+1$.
<|tool|>lean
import Mathlib
theorem t (D : Set ℝ) (h1 : D = Set.Ioo 0 3) (f : ℝ → ℝ) (h2 : f = fun x : ℝ => -(x - 1) ^ 2 + 1) : IsGreatest (f '' D) 1 ∧ {x ∈ D | f x = 1} = {1} := by
  subst h1 h2
  refine ⟨⟨⟨1, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith [sq_nonneg (x - 1)]
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Ioo, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      nlinarith [sq_nonneg (x - 1)]
    · rintro rfl
      norm_num
<|/tool|>
<|A|>1 at x=1<|/A|><|endoftext|>
```

```record
stage: 65.4
lane: open_interval_interior_max
seed: 118
source: sampler
tool: lean
kind: value
tokens: 321
---
Find the maximum of $−(x−−1)^2−3$ over the open interval $(−4,1)$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => -(x - -1) ^ 2 - 3) (D : Set ℝ) (h2 : D = Set.Ioo (-4) 1) : IsGreatest (f '' D) (-3) ∧ {x ∈ D | f x = -3} = {-1} := by
  subst h1 h2
  refine ⟨⟨⟨-1, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith [sq_nonneg (x + 1)]
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Ioo, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      nlinarith [sq_nonneg (x + 1)]
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−3 at x=−1<|/A|><|endoftext|>
```

```record
stage: 65.4
lane: open_interval_interior_max
seed: 394
source: sampler
tool: lean
kind: value
tokens: 322
---
Find the maximum of $−(x−−2)^2−1$ over the open interval $(−5,−1)$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => -(x - -2) ^ 2 - 1) (D : Set ℝ) (h2 : D = Set.Ioo (-5) (-1)) : IsGreatest (f '' D) (-1) ∧ {x ∈ D | f x = -1} = {-2} := by
  subst h1 h2
  refine ⟨⟨⟨-2, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith [sq_nonneg (x + 2)]
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Ioo, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      nlinarith [sq_nonneg (x + 2)]
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−1 at x=−2<|/A|><|endoftext|>
```

#### 65.4 `repeated_critical_max`

Class: closed interval, quartic. Records: seeds 9, 286. Largest admitted record of seeds 1-400: seed 286, 354 tokens (v2: 391, v1: 363). Excluded templates (§8 B-1) are the `exclude:` predicates.

```lane
stage: 65.4
lane: repeated_critical_max
tool: lean
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
declare: functions=f
op: search('\\^4[+−]', q) => quartic_max_icc(m1, n4, n5)
op: quartic_max_icc(m1, n3, n4)
exclude: search('^Use boundary and critical candidates for ', q)
```

```record
stage: 65.4
lane: repeated_critical_max
seed: 9
source: sampler
tool: lean
kind: value
tokens: 349
---
Maximize $f(x)=−(x−1)^4−1$ on $[−1,2]$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => -(x - 1) ^ 4 - 1) (D : Set ℝ) (h2 : D = Set.Icc (-1) 2) : IsGreatest (f '' D) (-1) ∧ {x ∈ D | f x = -1} = {1} := by
  subst h1 h2
  refine ⟨⟨⟨1, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith [sq_nonneg ((x - 1) ^ 2)]
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      have h8 : (x - 1) ^ 4 = 0 := by linarith
      linarith [pow_eq_zero_iff four_ne_zero |>.1 h8]
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−1 at x=1<|/A|><|endoftext|>
```

```record
stage: 65.4
lane: repeated_critical_max
seed: 286
source: sampler
tool: lean
kind: value
tokens: 354
---
Maximize $f(x)=−(x−−3)^4−1$ on $[−6,−2]$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => -(x - -3) ^ 4 - 1) (D : Set ℝ) (h2 : D = Set.Icc (-6) (-2)) : IsGreatest (f '' D) (-1) ∧ {x ∈ D | f x = -1} = {-3} := by
  subst h1 h2
  refine ⟨⟨⟨-3, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith [sq_nonneg ((x + 3) ^ 2)]
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      have h8 : (x - -3) ^ 4 = 0 := by linarith
      linarith [pow_eq_zero_iff four_ne_zero |>.1 h8]
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−1 at x=−3<|/A|><|endoftext|>
```

### 65.5

#### 65.5 `constant_all_min`

Beside record only (§6.3). Defect: every template: the answer restates the constant and the interval (§8 B-6). The record below is the corrected question the sibling stage must emit, with the origin draw's seed and phrase. Its lane block is the sibling's contract.

```lane
stage: 65.5
lane: constant_all_min
tool: lean
kind: value
type: record
read: $0 at every x in [$1, $2] => ($0, $1, $2)
hole-type: ℝ ; ℝ ; ℝ
bind: #1=s1 #2=s2 #3=s2 #4=s6 @1=o2 @2=o4
signature: theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => (x @1 #1) ^ 2 - x ^ 2 @2 #2 * x) (D : Set ℝ) (h2 : D = Set.Icc #(3) #(4)) : IsLeast (f '' D) ?(1) ∧ {x ∈ D | f x = ?1} = Set.Icc ?(2) ?(3) := by
proof: (value) => subst h1 h2
proof: (value) => refine ⟨⟨⟨2, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
proof: (value) => · rintro _ ⟨x, -, rfl⟩
proof: (value) =>   nlinarith
proof: (value) => · ext x
proof: (value) =>   simp only [Set.mem_setOf_eq, and_iff_left_iff_imp]
proof: (value) =>   intro h3
proof: (value) =>   ring
---
  intro v1 v2 v3 h
  obtain rfl := (h _ rfl _ rfl).1.unique (t _ rfl _ rfl).1
  obtain ⟨rfl, rfl⟩ := (Set.Icc_eq_Icc_iff (by norm_num)).1 ((t _ rfl _ rfl).2.symm.trans (h _ rfl _ rfl).2)
  exact ⟨rfl, rfl, rfl⟩
```

```record
stage: 65.5
lane: constant_all_min
seed: 5
source: beside
tool: lean
kind: value
note: §8 B-6: the objective is constant only after expansion, so the value is computed, not restated
tokens: 263
---
Find all minimizers of $f(x)=(x+1)^2−x^2−2x$ on $[2,3]$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => (x + 1) ^ 2 - x ^ 2 - 2 * x) (D : Set ℝ) (h2 : D = Set.Icc 2 3) : IsLeast (f '' D) 1 ∧ {x ∈ D | f x = 1} = Set.Icc 2 3 := by
  subst h1 h2
  refine ⟨⟨⟨2, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, -, rfl⟩
    nlinarith
  · ext x
    simp only [Set.mem_setOf_eq, and_iff_left_iff_imp]
    intro h3
    ring
<|/tool|>
<|A|>1 at every x in [2, 3]<|/A|><|endoftext|>
```

#### 65.5 `decreasing_endpoint_max` `increasing_endpoint_max`

Template group (STYLE.md §5.3, L53): `decreasing_endpoint_max`, `increasing_endpoint_max` share question templates, so one lane block covers them. `decreasing_endpoint_max` (closed interval, affine): records seeds 1, 325; largest admitted record of seeds 1-400 before the dual split: seed 325, 306 tokens (v2: 327, v1: 320). `increasing_endpoint_max` (closed interval, affine): records seeds 2, 287 before the dual split; largest admitted record of seeds 1-400: seed 287, 305 tokens (v2: 326, v1: 318). Since W-API both lanes are dual (§2): Lean records: decreasing seeds 1, 325, increasing seeds 6, 37 (seeds 2 and 287 now draw Python). Largest admitted record of seeds 1-400: seed 325, 295 tokens.

```lane
stage: 65.5
lane: decreasing_endpoint_max increasing_endpoint_max
tool: lean
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
declare: functions=f pairs=interval
op: search('^For', q) => linear_max_icc(m2, n1, n2)
op: len(n) == 4 => linear_max_icc(m1, n3, n4)
op: len(n) == 3 => linear_max_icc(m1, n2, n3)
op: linear_max_icc(m1, n1, n2)
```

```record
stage: 65.5
lane: decreasing_endpoint_max
seed: 1
source: sampler
tool: lean
kind: value
tokens: 291
---
Use monotonicity to find the maximum of $−5x−7$ on $[−2,0]$.
Use Lean.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => -5 * x - 7) (D : Set ℝ) (h2 : D = Set.Icc (-2) 0) : IsGreatest (f '' D) 3 ∧ {x ∈ D | f x = 3} = {-2} := by
  subst h1 h2
  refine ⟨⟨⟨-2, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    linarith
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      linarith
    · rintro rfl
      norm_num
<|/tool|>
<|A|>3 at x=−2<|/A|><|endoftext|>
```

```record
stage: 65.5
lane: decreasing_endpoint_max
seed: 325
source: sampler
tool: lean
kind: value
tokens: 295
---
Use monotonicity to find the maximum of $−5x−6$ on $[−5,−2]$.
Use Lean.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => -5 * x - 6) (D : Set ℝ) (h2 : D = Set.Icc (-5) (-2)) : IsGreatest (f '' D) 19 ∧ {x ∈ D | f x = 19} = {-5} := by
  subst h1 h2
  refine ⟨⟨⟨-5, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    linarith
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      linarith
    · rintro rfl
      norm_num
<|/tool|>
<|A|>19 at x=−5<|/A|><|endoftext|>
```

```record
stage: 65.5
lane: increasing_endpoint_max
seed: 6
source: sampler
tool: lean
kind: value
tokens: 293
---
Maximize $f(x)=4x−1$ on $[−6,−5]$.
Use Lean.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 4 * x - 1) (D : Set ℝ) (h2 : D = Set.Icc (-6) (-5)) : IsGreatest (f '' D) (-21) ∧ {x ∈ D | f x = -21} = {-5} := by
  subst h1 h2
  refine ⟨⟨⟨-5, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    linarith
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      linarith
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−21 at x=−5<|/A|><|endoftext|>
```

```record
stage: 65.5
lane: increasing_endpoint_max
seed: 37
source: sampler
tool: lean
kind: value
tokens: 287
---
Use monotonicity to find the maximum of $5x+7$ on $[−6,0]$.
Use Lean.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 5 * x + 7) (D : Set ℝ) (h2 : D = Set.Icc (-6) 0) : IsGreatest (f '' D) 7 ∧ {x ∈ D | f x = 7} = {0} := by
  subst h1 h2
  refine ⟨⟨⟨0, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    linarith
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      linarith
    · rintro rfl
      norm_num
<|/tool|>
<|A|>7 at x=0<|/A|><|endoftext|>
```

Python block (W-API): op `linear_max_icc` (`ops/optimization.py`), three program shapes: `sympy.Max(f.subs(x, a), f.subs(x, b))` then the points by `solveset` on `sympy.Interval(a, b)`; the same through `f = sympy.Lambda(x, e)`; the points by `solve`. Python records: decreasing seeds 15, 18, 312, increasing seeds 2, 287. Largest admitted record of seeds 1-400: seed 312, 131 tokens.

```lane
stage: 65.5
lane: decreasing_endpoint_max increasing_endpoint_max
tool: python
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
declare: functions=f pairs=interval
op: search('^For', q) => linear_max_icc(m2, n1, n2)
op: len(n) == 4 => linear_max_icc(m1, n3, n4)
op: len(n) == 3 => linear_max_icc(m1, n2, n3)
op: linear_max_icc(m1, n1, n2)
```

```record
stage: 65.5
lane: decreasing_endpoint_max
seed: 15
source: sampler
tool: python
kind: value
tokens: 124
---
Maximize $f(x)=−x+7$ on $[−6,−3]$.
Use Python.
<|tool|>python
import sympy
x = sympy.symbols('x')
f = -x + 7
m = sympy.Max(f.subs(x, -6), f.subs(x, -3))
print((m, sympy.solveset(sympy.Eq(f, m), x, sympy.Interval(-6, -3))))
<|/tool|>
<|A|>13 at x=−6<|/A|><|endoftext|>
```

```record
stage: 65.5
lane: decreasing_endpoint_max
seed: 18
source: sampler
tool: python
kind: value
tokens: 123
---
Maximize $f(x)=−x+5$ on $[−1,3]$.
Use Python.
<|tool|>python
import sympy
x = sympy.symbols('x')
f = sympy.Lambda(x, -x + 5)
m = sympy.Max(f(-1), f(3))
print((m, sympy.solveset(sympy.Eq(f(x), m), x, sympy.Interval(-1, 3))))
<|/tool|>
<|A|>6 at x=−1<|/A|><|endoftext|>
```

```record
stage: 65.5
lane: increasing_endpoint_max
seed: 2
source: sampler
tool: python
kind: value
tokens: 113
---
For $[−1,2]$, compute $\max(x−7)$.
Use Python.
<|tool|>python
import sympy
x = sympy.symbols('x')
f = x - 7
m = sympy.Max(f.subs(x, -1), f.subs(x, 2))
print((m, sympy.FiniteSet(*sympy.solve(sympy.Eq(f, m), x))))
<|/tool|>
<|A|>−5 at x=2<|/A|><|endoftext|>
```

```record
stage: 65.5
lane: increasing_endpoint_max
seed: 287
source: sampler
tool: python
kind: value
tokens: 130
---
Use monotonicity to find the maximum of $3x−1$ on $[−5,−2]$.
Use Python.
<|tool|>python
import sympy
x = sympy.symbols('x')
f = sympy.Lambda(x, 3 * x - 1)
m = sympy.Max(f(-5), f(-2))
print((m, sympy.solveset(sympy.Eq(f(x), m), x, sympy.Interval(-5, -2))))
<|/tool|>
<|A|>−7 at x=−2<|/A|><|endoftext|>
```

```record
stage: 65.5
lane: decreasing_endpoint_max
seed: 312
source: sampler
tool: python
kind: value
tokens: 131
---
Use monotonicity to find the maximum of $−6x+3$ on $[−6,−3]$.
Use Python.
<|tool|>python
import sympy
x = sympy.symbols('x')
f = sympy.Lambda(x, -6 * x + 3)
m = sympy.Max(f(-6), f(-3))
print((m, sympy.solveset(sympy.Eq(f(x), m), x, sympy.Interval(-6, -3))))
<|/tool|>
<|A|>39 at x=−6<|/A|><|endoftext|>
```

#### 65.5 `open_endpoint_sup_monotone`

Class: open interval, supremum. Records: seeds 9, 205. Largest admitted record of seeds 1-400: seed 212, 162 tokens (v2: 320, v1: 165). Excluded templates (§8 B-1) are the `exclude:` predicates.

```lane
stage: 65.5
lane: open_endpoint_sup_monotone
tool: lean
kind: value
type: record
read: sup $0, no max => $0
hole-type: ℝ
declare: functions=f
op: search('\\dx', q) => linear_sup_ioo(m1, n2, n3)
op: linear_sup_ioo(m1, n1, n2)
exclude: search('compute the optimal status of ', q)
```

```record
stage: 65.5
lane: open_endpoint_sup_monotone
seed: 9
source: sampler
tool: lean
kind: value
tokens: 154
---
Maximize $f(x)=5x$ on $(0,5)$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 5 * x) (D : Set ℝ) (h2 : D = Set.Ioo 0 5) : IsLUB (f '' D) 25 ∧ 25 ∉ f '' D := by
  subst h1 h2
  norm_num [Set.image_mul_left_Ioo]
  exact isLUB_Ioo (by norm_num)
<|/tool|>
<|A|>sup 25, no max<|/A|><|endoftext|>
```

```record
stage: 65.5
lane: open_endpoint_sup_monotone
seed: 205
source: sampler
tool: lean
kind: value
tokens: 160
---
Use monotonicity to decide whether $4x$ has a maximum on $(−4,4)$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 4 * x) (D : Set ℝ) (h2 : D = Set.Ioo (-4) 4) : IsLUB (f '' D) 16 ∧ 16 ∉ f '' D := by
  subst h1 h2
  norm_num [Set.image_mul_left_Ioo]
  exact isLUB_Ioo (by norm_num)
<|/tool|>
<|A|>sup 16, no max<|/A|><|endoftext|>
```

```record
stage: 65.5
lane: open_endpoint_sup_monotone
seed: 212
source: sampler
tool: lean
kind: value
tokens: 162
---
Use monotonicity to decide whether $5x$ has a maximum on $(−5,−4)$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 5 * x) (D : Set ℝ) (h2 : D = Set.Ioo (-5) (-4)) : IsLUB (f '' D) (-20) ∧ -20 ∉ f '' D := by
  subst h1 h2
  norm_num [Set.image_mul_left_Ioo]
  exact isLUB_Ioo (by norm_num)
<|/tool|>
<|A|>sup −20, no max<|/A|><|endoftext|>
```

### 65.6

#### 65.6 `assembly_domain_filter_min`

Class: finite, pole gate. Records: seeds 8, 143. Largest admitted record of seeds 1-400: seed 179, 317 tokens (v2: 352, v1: 375). Excluded templates (§8 B-1) are the `exclude:` predicates.

```lane
stage: 65.6
lane: assembly_domain_filter_min
tool: lean
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
declare: functions=f
op: search('^For', q) => finite_min_punctured(m2, n1, n2, n3)
op: search('\\(x[+−]', q) => finite_min_punctured(m1, n4, n5, n6)
op: finite_min_punctured(m1, n3, n4, n5)
exclude: search('^Filter the domain and optimize ', q)
```

```record
stage: 65.6
lane: assembly_domain_filter_min
seed: 8
source: sampler
tool: lean
kind: value
tokens: 312
---
Minimize $f(x)=x^2+1/(x−1)$ over $x\in{−2,1,2}$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => x ^ 2 + 1 / (x - 1)) (D : Set ℝ) (h2 : D = {-2, 1, 2}) : IsLeast (f '' (D \ {1})) (11 / 3) ∧ {x ∈ D \ {1} | f x = 11 / 3} = {-2} := by
  subst h1 h2
  refine ⟨⟨⟨-2, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨rfl | rfl | rfl, h3⟩, rfl⟩ <;> norm_num at *
  · ext x
    constructor
    · rintro ⟨⟨rfl | rfl | rfl, h4⟩, h5⟩ <;> norm_num at *
    · rintro rfl
      norm_num
<|/tool|>
<|A|>11/3 at x=−2<|/A|><|endoftext|>
```

```record
stage: 65.6
lane: assembly_domain_filter_min
seed: 143
source: sampler
tool: lean
kind: value
tokens: 316
---
Minimize $f(x)=x^2+1/(x+4)$ over $x\in{−9,−6,−4}$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => x ^ 2 + 1 / (x + 4)) (D : Set ℝ) (h2 : D = {-9, -6, -4}) : IsLeast (f '' (D \ {-4})) (71 / 2) ∧ {x ∈ D \ {-4} | f x = 71 / 2} = {-6} := by
  subst h1 h2
  refine ⟨⟨⟨-6, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨rfl | rfl | rfl, h3⟩, rfl⟩ <;> norm_num at *
  · ext x
    constructor
    · rintro ⟨⟨rfl | rfl | rfl, h4⟩, h5⟩ <;> norm_num at *
    · rintro rfl
      norm_num
<|/tool|>
<|A|>71/2 at x=−6<|/A|><|endoftext|>
```

```record
stage: 65.6
lane: assembly_domain_filter_min
seed: 179
source: sampler
tool: lean
kind: value
tokens: 317
---
For $D={−8,−7,−3}$, compute the feasible minimum of $x^2+1/(x+3)$.
<|tool|>lean
import Mathlib
theorem t (D : Set ℝ) (h1 : D = {-8, -7, -3}) (f : ℝ → ℝ) (h2 : f = fun x : ℝ => x ^ 2 + 1 / (x + 3)) : IsLeast (f '' (D \ {-3})) (195 / 4) ∧ {x ∈ D \ {-3} | f x = 195 / 4} = {-7} := by
  subst h1 h2
  refine ⟨⟨⟨-7, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨rfl | rfl | rfl, h3⟩, rfl⟩ <;> norm_num at *
  · ext x
    constructor
    · rintro ⟨⟨rfl | rfl | rfl, h4⟩, h5⟩ <;> norm_num at *
    · rintro rfl
      norm_num
<|/tool|>
<|A|>195/4 at x=−7<|/A|><|endoftext|>
```

#### 65.6 `assembly_endpoint_stationary_max`

Class: closed interval, polynomial. Records: seeds 9, 340. Largest admitted record of seeds 1-400: seed 340, 316 tokens (v2: 351, v1: 323). Excluded templates (§8 B-1) are the `exclude:` predicates.

```lane
stage: 65.6
lane: assembly_endpoint_stationary_max
tool: lean
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
declare: functions=f
op: search('^For', q) => vertex_max_icc(m2, n1, n2)
op: vertex_max_icc(m1, n3, n4)
exclude: search('^Assemble boundary and stationary candidates for ', q)
```

```record
stage: 65.6
lane: assembly_endpoint_stationary_max
seed: 9
source: sampler
tool: lean
kind: value
tokens: 313
---
Maximize $f(x)=−x^2+10x$ on $[1,8]$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => -x ^ 2 + 10 * x) (D : Set ℝ) (h2 : D = Set.Icc 1 8) : IsGreatest (f '' D) 25 ∧ {x ∈ D | f x = 25} = {5} := by
  subst h1 h2
  refine ⟨⟨⟨5, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith [sq_nonneg (x - 5)]
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      nlinarith [sq_nonneg (x - 5)]
    · rintro rfl
      norm_num
<|/tool|>
<|A|>25 at x=5<|/A|><|endoftext|>
```

```record
stage: 65.6
lane: assembly_endpoint_stationary_max
seed: 340
source: sampler
tool: lean
kind: value
tokens: 316
---
For $D=[−1,10]$, compute the maximum of $−x^2+10x$.
<|tool|>lean
import Mathlib
theorem t (D : Set ℝ) (h1 : D = Set.Icc (-1) 10) (f : ℝ → ℝ) (h2 : f = fun x : ℝ => -x ^ 2 + 10 * x) : IsGreatest (f '' D) 25 ∧ {x ∈ D | f x = 25} = {5} := by
  subst h1 h2
  refine ⟨⟨⟨5, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith [sq_nonneg (x - 5)]
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      nlinarith [sq_nonneg (x - 5)]
    · rintro rfl
      norm_num
<|/tool|>
<|A|>25 at x=5<|/A|><|endoftext|>
```

#### 65.6 `assembly_finite_gate_min`

Class: finite, pole gate. Records: seeds 2, 29. Largest admitted record of seeds 1-400: seed 29, 301 tokens (v2: 337, v1: 360). Excluded templates (§8 B-1) are the `exclude:` predicates.

```lane
stage: 65.6
lane: assembly_finite_gate_min
tool: lean
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
declare: functions=f
op: search('^For', q) => finite_min_punctured(m2, n1, n2, n3)
op: finite_min_punctured(m1, n3, n4, n5)
exclude: search('^Apply the denominator gate and optimize ', q)
```

```record
stage: 65.6
lane: assembly_finite_gate_min
seed: 2
source: sampler
tool: lean
kind: value
tokens: 288
---
For $D={1,2,3}$, compute the exact minimum of $x^2−5/x$.
<|tool|>lean
import Mathlib
theorem t (D : Set ℝ) (h1 : D = {1, 2, 3}) (f : ℝ → ℝ) (h2 : f = fun x : ℝ => x ^ 2 - 5 / x) : IsLeast (f '' (D \ {0})) (-4) ∧ {x ∈ D \ {0} | f x = -4} = {1} := by
  subst h1 h2
  refine ⟨⟨⟨1, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨rfl | rfl | rfl, h3⟩, rfl⟩ <;> norm_num at *
  · ext x
    constructor
    · rintro ⟨⟨rfl | rfl | rfl, h4⟩, h5⟩ <;> norm_num at *
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−4 at x=1<|/A|><|endoftext|>
```

```record
stage: 65.6
lane: assembly_finite_gate_min
seed: 29
source: sampler
tool: lean
kind: value
tokens: 301
---
Minimize $f(x)=x^2−1/x$ over $x\in{3,5,6}$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => x ^ 2 - 1 / x) (D : Set ℝ) (h2 : D = {3, 5, 6}) : IsLeast (f '' (D \ {0})) (26 / 3) ∧ {x ∈ D \ {0} | f x = 26 / 3} = {3} := by
  subst h1 h2
  refine ⟨⟨⟨3, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨rfl | rfl | rfl, h3⟩, rfl⟩ <;> norm_num at *
  · ext x
    constructor
    · rintro ⟨⟨rfl | rfl | rfl, h4⟩, h5⟩ <;> norm_num at *
    · rintro rfl
      norm_num
<|/tool|>
<|A|>26/3 at x=3<|/A|><|endoftext|>
```

#### 65.6 `assembly_infeasible_gate`

No tool variant of its own: fold into assembly_domain_filter_min (§8 B-8). The empty-set outcome kernel-checks in its v2 form (unchanged in v2.1) on every draw of the lane in seeds 1-400 (97/97): `({p} : Set ℝ) \ {p} = ∅`, proof `simp`. The domain is used once, so it is written in place and `f` is not bound (§4.3).

### 66.3

#### 66.3 `boundary_no_stationary_min`

Class: closed interval, polynomial. Dual since W-API (§2): Lean records: seeds 3, 4, 59 (seeds 1 and 319, the records before the split, now draw Python). Largest admitted record of seeds 1-400: seed 59, 305 tokens (before the dual split: seed 319, 306 tokens; v2: 364, v1: 340). Excluded templates (§8 B-1) are the `exclude:` predicates.

```lane
stage: 66.3
lane: boundary_no_stationary_min
tool: lean
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
declare: functions=f
op: search('\\(x[+−]\\d+\\)\\^2', q) => quadratic_min_icc(m1, n3, n4)
op: quadratic_min_icc(m1, n2, n3)
exclude: search('^Use stationarity and boundary gates for ', q)
```

```record
stage: 66.3
lane: boundary_no_stationary_min
seed: 3
source: sampler
tool: lean
kind: value
tokens: 290
---
For convex $(x−3)^2$ on $[−5,0]$, find the global minimum.
Use Lean.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => (x - 3) ^ 2) (D : Set ℝ) (h2 : D = Set.Icc (-5) 0) : IsLeast (f '' D) 9 ∧ {x ∈ D | f x = 9} = {0} := by
  subst h1 h2
  refine ⟨⟨⟨0, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      nlinarith
    · rintro rfl
      norm_num
<|/tool|>
<|A|>9 at x=0<|/A|><|endoftext|>
```

```record
stage: 66.3
lane: boundary_no_stationary_min
seed: 4
source: sampler
tool: lean
kind: value
tokens: 297
---
Minimize $f(x)=(x+2)^2$ on $[2,6]$ using first−order gates.
Use Lean.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => (x + 2) ^ 2) (D : Set ℝ) (h2 : D = Set.Icc 2 6) : IsLeast (f '' D) 16 ∧ {x ∈ D | f x = 16} = {2} := by
  subst h1 h2
  refine ⟨⟨⟨2, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      nlinarith
    · rintro rfl
      norm_num
<|/tool|>
<|A|>16 at x=2<|/A|><|endoftext|>
```

```record
stage: 66.3
lane: boundary_no_stationary_min
seed: 59
source: sampler
tool: lean
kind: value
tokens: 305
---
Minimize $f(x)=(x+5)^2$ on $[−10,−9]$ using first−order gates.
Use Lean.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => (x + 5) ^ 2) (D : Set ℝ) (h2 : D = Set.Icc (-10) (-9)) : IsLeast (f '' D) 16 ∧ {x ∈ D | f x = 16} = {-9} := by
  subst h1 h2
  refine ⟨⟨⟨-9, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      nlinarith
    · rintro rfl
      norm_num
<|/tool|>
<|A|>16 at x=−9<|/A|><|endoftext|>
```

Python block (W-API): op `quadratic_min_icc`, three program shapes: the stationary point of `sympy.diff(f, x)` projected onto [a, b] as `sympy.Min(sympy.Max(s, a), b)`; the same projection written `sympy.Max(a, sympy.Min(s, b))` over `sympy.Eq(sympy.diff(f, x), 0)`; the projection, then the points by `solveset` on `sympy.Interval(a, b)`. The projection is the first-order gate the question names: for a convex f the minimizer on [a, b] is the stationary point when it lies inside and the nearer end when it does not. Python records: seeds 1, 319, 58. Largest admitted record of seeds 1-400: seed 58, 152 tokens.

```lane
stage: 66.3
lane: boundary_no_stationary_min
tool: python
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
declare: functions=f
op: search('\\(x[+−]\\d+\\)\\^2', q) => quadratic_min_icc(m1, n3, n4)
op: quadratic_min_icc(m1, n2, n3)
exclude: search('^Use stationarity and boundary gates for ', q)
```

```record
stage: 66.3
lane: boundary_no_stationary_min
seed: 1
source: sampler
tool: python
kind: value
tokens: 130
---
Minimize $f(x)=(x−3)^2$ on $[−1,2]$ using first−order gates.
Use Python.
<|tool|>python
import sympy
x = sympy.symbols('x')
f = (x - 3) ** 2
p = sympy.Min(sympy.Max(sympy.solve(sympy.diff(f, x), x)[0], -1), 2)
print((f.subs(x, p), sympy.FiniteSet(p)))
<|/tool|>
<|A|>1 at x=2<|/A|><|endoftext|>
```

```record
stage: 66.3
lane: boundary_no_stationary_min
seed: 319
source: sampler
tool: python
kind: value
tokens: 138
---
Minimize $f(x)=(x+6)^2$ on $[−15,−10]$ using first−order gates.
Use Python.
<|tool|>python
import sympy
x = sympy.symbols('x')
f = (x + 6) ** 2
p = sympy.Min(sympy.Max(sympy.solve(sympy.diff(f, x), x)[0], -15), -10)
print((f.subs(x, p), sympy.FiniteSet(p)))
<|/tool|>
<|A|>16 at x=−10<|/A|><|endoftext|>
```

```record
stage: 66.3
lane: boundary_no_stationary_min
seed: 58
source: sampler
tool: python
kind: value
tokens: 152
---
Minimize $f(x)=(x+3)^2$ on $[−6,−5]$ using first−order gates.
Use Python.
<|tool|>python
import sympy
x = sympy.symbols('x')
f = (x + 3) ** 2
m = f.subs(x, sympy.Min(sympy.Max(sympy.solve(sympy.diff(f, x), x)[0], -6), -5))
print((m, sympy.solveset(sympy.Eq(f, m), x, sympy.Interval(-6, -5))))
<|/tool|>
<|A|>4 at x=−5<|/A|><|endoftext|>
```

#### 66.3 `flat_global_min`

Beside record only (§6.3). Defect: every template: the answer restates the constant (§8 B-6). The record below is the corrected question the sibling stage must emit, with the origin draw's seed and phrase. Its lane block is the sibling's contract.

```lane
stage: 66.3
lane: flat_global_min
tool: lean
kind: value
type: record
read: $0 at every x => $0
hole-type: ℝ
bind: #1=s1 #2=s2 @1=o2 @2=o6
signature: theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => (x @1 #1) ^ 2 - x ^ 2 @2 #2 * x) : IsLeast (Set.range f) ?(1) ∧ {x : ℝ | f x = ?1} = Set.univ := by
proof: (value) => subst h1
proof: (value) => refine ⟨⟨⟨0, by norm_num⟩, ?_⟩, ?_⟩
proof: (value) => · rintro _ ⟨x, rfl⟩
proof: (value) =>   nlinarith
proof: (value) => · ext x
proof: (value) =>   simp only [Set.mem_setOf_eq, Set.mem_univ, iff_true]
proof: (value) =>   ring
---
  intro v1 h
  exact (h _ rfl).1.unique (t _ rfl).1
```

```record
stage: 66.3
lane: flat_global_min
seed: 5
source: beside
tool: lean
kind: value
note: §8 B-6: the objective is constant only after expansion, so the value is computed, not restated
tokens: 213
---
Use the stationarity gate for $f(x)=(x−1)^2−x^2+2x$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => (x - 1) ^ 2 - x ^ 2 + 2 * x) : IsLeast (Set.range f) 1 ∧ {x : ℝ | f x = 1} = Set.univ := by
  subst h1
  refine ⟨⟨⟨0, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, rfl⟩
    nlinarith
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_univ, iff_true]
    ring
<|/tool|>
<|A|>1 at every x<|/A|><|endoftext|>
```

#### 66.3 `fraction_stationary_global_min`

Class: R, polynomial. Records: seeds 9, 368. Largest admitted record of seeds 1-400: seed 368, 285 tokens (v2: 307, v1: 293).

```lane
stage: 66.3
lane: fraction_stationary_global_min
tool: lean
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
declare: functions=f
op: search("^Use \\$f'", q) => vertex_min_range(m2)
op: vertex_min_range(m1)
wording: 0
```

```record
stage: 66.3
lane: fraction_stationary_global_min
seed: 9
source: sampler
tool: lean
kind: value
tokens: 277
---
Minimize $f(x)=5x^2+4x−2$ using first−order optimality.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 5 * x ^ 2 + 4 * x - 2) : IsLeast (Set.range f) (-14 / 5) ∧ {x : ℝ | f x = -14 / 5} = {-2 / 5} := by
  subst h1
  refine ⟨⟨⟨-2 / 5, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, rfl⟩
    nlinarith [sq_nonneg (x + 2 / 5)]
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
    constructor
    · intro h2
      nlinarith [sq_nonneg (x + 2 / 5)]
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−14/5 at x=−2/5<|/A|><|endoftext|>
```

```record
stage: 66.3
lane: fraction_stationary_global_min
seed: 368
source: sampler
tool: lean
kind: value
tokens: 285
---
Minimize $f(x)=5x^2−7x−6$ using first−order optimality.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 5 * x ^ 2 - 7 * x - 6) : IsLeast (Set.range f) (-169 / 20) ∧ {x : ℝ | f x = -169 / 20} = {7 / 10} := by
  subst h1
  refine ⟨⟨⟨7 / 10, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, rfl⟩
    nlinarith [sq_nonneg (x - 7 / 10)]
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
    constructor
    · intro h2
      nlinarith [sq_nonneg (x - 7 / 10)]
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−169/20 at x=7/10<|/A|><|endoftext|>
```

#### 66.3 `stationary_global_min`

Class: R, polynomial. Records: seeds 2, 197. Largest admitted record of seeds 1-400: seed 197, 248 tokens (v2: 271, v1: 259).

```lane
stage: 66.3
lane: stationary_global_min
tool: lean
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
declare: functions=f
op: vertex_min_range(m1)
```

```record
stage: 66.3
lane: stationary_global_min
seed: 2
source: sampler
tool: lean
kind: value
tokens: 242
---
Find the global minimum of the convex function $(x+5)^2−5$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => (x + 5) ^ 2 - 5) : IsLeast (Set.range f) (-5) ∧ {x : ℝ | f x = -5} = {-5} := by
  subst h1
  refine ⟨⟨⟨-5, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, rfl⟩
    nlinarith [sq_nonneg (x + 5)]
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
    constructor
    · intro h2
      nlinarith [sq_nonneg (x + 5)]
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−5 at x=−5<|/A|><|endoftext|>
```

```record
stage: 66.3
lane: stationary_global_min
seed: 197
source: sampler
tool: lean
kind: value
tokens: 248
---
Minimize $f(x)=(x+4)^2−4$ using first−order optimality.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => (x + 4) ^ 2 - 4) : IsLeast (Set.range f) (-4) ∧ {x : ℝ | f x = -4} = {-4} := by
  subst h1
  refine ⟨⟨⟨-4, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, rfl⟩
    nlinarith [sq_nonneg (x + 4)]
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
    constructor
    · intro h2
      nlinarith [sq_nonneg (x + 4)]
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−4 at x=−4<|/A|><|endoftext|>
```

### 66.4

#### 66.4 `absolute_shift_subgradient`

Class: R, absolute value. Dual since W-API (§2). Lean records: seeds 1, 314. Largest admitted record of seeds 1-400: seed 314, 276 tokens (v2: 303, v1: 293).

```lane
stage: 66.4
lane: absolute_shift_subgradient
tool: lean
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
declare: functions=f
op: abs_min_range(m1)
```

```record
stage: 66.4
lane: absolute_shift_subgradient
seed: 1
source: sampler
tool: lean
kind: value
tokens: 271
---
Minimize $f(x)=5|x−6|+6$ using subgradients.
Use Lean.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 5 * |x - 6| + 6) : IsLeast (Set.range f) 6 ∧ {x : ℝ | f x = 6} = {6} := by
  subst h1
  refine ⟨⟨⟨6, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, rfl⟩
    nlinarith [abs_nonneg (x - 6)]
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
    constructor
    · intro h2
      rcases abs_cases (x - 6) with ⟨h3, h4⟩ | ⟨h3, h4⟩ <;> linarith
    · rintro rfl
      norm_num
<|/tool|>
<|A|>6 at x=6<|/A|><|endoftext|>
```

```record
stage: 66.4
lane: absolute_shift_subgradient
seed: 314
source: sampler
tool: lean
kind: value
tokens: 276
---
Minimize $f(x)=4|x+5|−4$ using subgradients.
Use Lean.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 4 * |x + 5| - 4) : IsLeast (Set.range f) (-4) ∧ {x : ℝ | f x = -4} = {-5} := by
  subst h1
  refine ⟨⟨⟨-5, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, rfl⟩
    nlinarith [abs_nonneg (x + 5)]
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
    constructor
    · intro h2
      rcases abs_cases (x + 5) with ⟨h3, h4⟩ | ⟨h3, h4⟩ <;> linarith
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−4 at x=−5<|/A|><|endoftext|>
```

Python block (W-API): op `abs_min_range`, three program shapes: the kink `sympy.solve(l, x)[0]` of `c|l| + k` and f there; the points where f equals that value by `solveset` over `sympy.S.Reals`; the sublevel set `f <= m`. Python records: seeds 3, 4, 95. Largest admitted record of seeds 1-400: seed 95, 128 tokens.

```lane
stage: 66.4
lane: absolute_shift_subgradient
tool: python
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
declare: functions=f
op: abs_min_range(m1)
```

```record
stage: 66.4
lane: absolute_shift_subgradient
seed: 3
source: sampler
tool: python
kind: value
tokens: 123
---
Use a subgradient gate to optimize $5|x−2|−4$.
Use Python.
<|tool|>python
import sympy
x = sympy.symbols('x')
f = 5 * sympy.Abs(x - 2) - 4
m = f.subs(x, sympy.solve(x - 2, x)[0])
print((m, sympy.solveset(sympy.Eq(f, m), x, sympy.S.Reals)))
<|/tool|>
<|A|>−4 at x=2<|/A|><|endoftext|>
```

```record
stage: 66.4
lane: absolute_shift_subgradient
seed: 4
source: sampler
tool: python
kind: value
tokens: 104
---
Use a subgradient gate to optimize $3|x+5|+5$.
Use Python.
<|tool|>python
import sympy
x = sympy.symbols('x')
x0 = sympy.solve(x + 5, x)[0]
print(((3 * sympy.Abs(x + 5) + 5).subs(x, x0), sympy.FiniteSet(x0)))
<|/tool|>
<|A|>5 at x=−5<|/A|><|endoftext|>
```

```record
stage: 66.4
lane: absolute_shift_subgradient
seed: 95
source: sampler
tool: python
kind: value
tokens: 128
---
Minimize $f(x)=4|x+6|−4$ using subgradients.
Use Python.
<|tool|>python
import sympy
x = sympy.symbols('x')
f = 4 * sympy.Abs(x + 6) - 4
m = f.subs(x, sympy.solve(x + 6, x)[0])
print((m, sympy.solveset(sympy.Eq(f, m), x, sympy.S.Reals)))
<|/tool|>
<|A|>−4 at x=−6<|/A|><|endoftext|>
```

#### 66.4 `absolute_zero_subgradient`

No tool variant of its own: fold into absolute_shift_subgradient (§8 B-8). Every draw of the lane in seeds 1-400 kernel-checks through the host lane's v2.1 compiler (109/109, re-run for v2.1): `c|x|` is the host's `c|x-a|+k` with `a = k = 0`.

#### 66.4 `hinge_flat_subgradient`

Beside record only (§6.3). Defect: every template: the answer is `0 at x>=t`, t copied from `max(0,t-x)` (§8 B-7). The record below is the corrected question the sibling stage must emit, with the origin draw's seed and phrase. Its lane block is the sibling's contract.

```lane
stage: 66.4
lane: hinge_flat_subgradient
tool: lean
kind: value
type: record
read: $0 at x ≥ $1 => ($0, $1)
hole-type: ℝ ; ℝ
bind: #1=s2 #2=s3
signature: theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => max 0 (#1 - #2 * x)) : IsLeast (Set.range f) ?(1) ∧ {x : ℝ | f x = ?1} = Set.Ici ?(2) := by
proof: (value) => subst h1
proof: (value) => refine ⟨⟨⟨{= #1 / #2}, by norm_num⟩, ?_⟩, ?_⟩
proof: (value) => · rintro _ ⟨x, rfl⟩
proof: (value) =>   exact le_max_left 0 (#1 - #2 * x)
proof: (value) => · ext x
proof: (value) =>   simp only [Set.mem_setOf_eq, Set.mem_Ici]
proof: (value) =>   constructor
proof: (value) =>   · intro h2
proof: (value) =>     linarith [le_max_right 0 (#1 - #2 * x)]
proof: (value) =>   · intro h3
proof: (value) =>     exact max_eq_left (by linarith)
---
  intro v1 v2 h
  obtain rfl := (h _ rfl).1.unique (t _ rfl).1
  exact ⟨rfl, Set.Ici_inj.1 ((h _ rfl).2.symm.trans (t _ rfl).2)⟩
```

```record
stage: 66.4
lane: hinge_flat_subgradient
seed: 5
source: beside
tool: lean
kind: value
note: §8 B-7: the hinge slope is drawn from 2..5, so the flat-region boundary is computed, not copied
tokens: 264
---
Use a subgradient gate to find the minimum of the hinge $\max(0,1−2x)$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => max 0 (1 - 2 * x)) : IsLeast (Set.range f) 0 ∧ {x : ℝ | f x = 0} = Set.Ici (1 / 2) := by
  subst h1
  refine ⟨⟨⟨1 / 2, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, rfl⟩
    exact le_max_left 0 (1 - 2 * x)
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Ici]
    constructor
    · intro h2
      linarith [le_max_right 0 (1 - 2 * x)]
    · intro h3
      exact max_eq_left (by linarith)
<|/tool|>
<|A|>0 at x ≥ 1/2<|/A|><|endoftext|>
```

#### 66.4 `max_affine_subgradient`

Class: R, max of affines. Dual since W-API (§2): Lean records: seeds 9, 12, 24 (seed 153, a record before the split, now draws Python). Largest admitted record of seeds 1-400: seed 24, 339 tokens (before the dual split: seed 153, 337 tokens; v2: 357, v1: 346).

```lane
stage: 66.4
lane: max_affine_subgradient
tool: lean
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
declare: functions=f
op: max_affine_min_range(m1)
```

```record
stage: 66.4
lane: max_affine_subgradient
seed: 9
source: sampler
tool: lean
kind: value
tokens: 320
---
Use the max−affine subgradient gate for $\max(x+3,−x−1)$.
Use Lean.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => max (x + 3) (-x - 1)) : IsLeast (Set.range f) 1 ∧ {x : ℝ | f x = 1} = {-2} := by
  subst h1
  refine ⟨⟨⟨-2, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, rfl⟩
    linarith [le_max_left (x + 3) (-x - 1), le_max_right (x + 3) (-x - 1)]
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
    constructor
    · intro h2
      rcases le_total (x + 3) (-x - 1) with h3 | h3
      · rw [max_eq_right h3] at h2
        linarith
      · rw [max_eq_left h3] at h2
        linarith
    · rintro rfl
      norm_num
<|/tool|>
<|A|>1 at x=−2<|/A|><|endoftext|>
```

```record
stage: 66.4
lane: max_affine_subgradient
seed: 12
source: sampler
tool: lean
kind: value
tokens: 313
---
Find the global minimum of $\max(x−2,−x+4)$ exactly.
Use Lean.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => max (x - 2) (-x + 4)) : IsLeast (Set.range f) 1 ∧ {x : ℝ | f x = 1} = {3} := by
  subst h1
  refine ⟨⟨⟨3, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, rfl⟩
    linarith [le_max_left (x - 2) (-x + 4), le_max_right (x - 2) (-x + 4)]
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
    constructor
    · intro h2
      rcases le_total (x - 2) (-x + 4) with h3 | h3
      · rw [max_eq_right h3] at h2
        linarith
      · rw [max_eq_left h3] at h2
        linarith
    · rintro rfl
      norm_num
<|/tool|>
<|A|>1 at x=3<|/A|><|endoftext|>
```

```record
stage: 66.4
lane: max_affine_subgradient
seed: 24
source: sampler
tool: lean
kind: value
tokens: 339
---
Minimize $f(x)=\max(x+3,−x−4)$ using subgradients.
Use Lean.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => max (x + 3) (-x - 4)) : IsLeast (Set.range f) (-1 / 2) ∧ {x : ℝ | f x = -1 / 2} = {-7 / 2} := by
  subst h1
  refine ⟨⟨⟨-7 / 2, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, rfl⟩
    linarith [le_max_left (x + 3) (-x - 4), le_max_right (x + 3) (-x - 4)]
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
    constructor
    · intro h2
      rcases le_total (x + 3) (-x - 4) with h3 | h3
      · rw [max_eq_right h3] at h2
        linarith
      · rw [max_eq_left h3] at h2
        linarith
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−1/2 at x=−7/2<|/A|><|endoftext|>
```

Python block (W-API): op `max_affine_min_range`, three program shapes, each over the question's `\max(a, b)` read as `sympy.Max`: the crossing `sympy.solve(sympy.Eq(l1, l2), x)[0]` and f there; the points where f equals that value by `solveset` over `sympy.S.Reals`; the sublevel set `f <= m`. Python records: seeds 11, 153, 157. Largest admitted record of seeds 1-400: seed 157, 147 tokens.

```lane
stage: 66.4
lane: max_affine_subgradient
tool: python
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
declare: functions=f
op: max_affine_min_range(m1)
```

```record
stage: 66.4
lane: max_affine_subgradient
seed: 11
source: sampler
tool: python
kind: value
tokens: 134
---
Use the max−affine subgradient gate for $\max(x+2,−x+6)$.
Use Python.
<|tool|>python
import sympy
x = sympy.symbols('x')
f = sympy.Max(x + 2, -x + 6)
m = f.subs(x, sympy.solve(sympy.Eq(x + 2, -x + 6), x)[0])
print((m, sympy.solveset(f <= m, x, sympy.S.Reals)))
<|/tool|>
<|A|>4 at x=2<|/A|><|endoftext|>
```

```record
stage: 66.4
lane: max_affine_subgradient
seed: 153
source: sampler
tool: python
kind: value
tokens: 128
---
Use the max−affine subgradient gate for $\max(x−5,−x−6)$.
Use Python.
<|tool|>python
import sympy
x = sympy.symbols('x')
x0 = sympy.solve(sympy.Eq(x - 5, -x - 6), x)[0]
print((sympy.Max(x - 5, -x - 6).subs(x, x0), sympy.FiniteSet(x0)))
<|/tool|>
<|A|>−11/2 at x=−1/2<|/A|><|endoftext|>
```

```record
stage: 66.4
lane: max_affine_subgradient
seed: 157
source: sampler
tool: python
kind: value
tokens: 147
---
Minimize $f(x)=\max(x−3,−x−4)$ using subgradients.
Use Python.
<|tool|>python
import sympy
x = sympy.symbols('x')
f = sympy.Max(x - 3, -x - 4)
m = f.subs(x, sympy.solve(sympy.Eq(x - 3, -x - 4), x)[0])
print((m, sympy.solveset(sympy.Eq(f, m), x, sympy.S.Reals)))
<|/tool|>
<|A|>−7/2 at x=−1/2<|/A|><|endoftext|>
```

### 66.6

#### 66.6 `assembly_abs_subgradient`

Class: closed interval, absolute value. Records: seeds 5, 289. Largest admitted record of seeds 1-400: seed 289, 364 tokens (v2: 386, v1: 357). Excluded templates (§8 B-1) are the `exclude:` predicates.

```lane
stage: 66.6
lane: assembly_abs_subgradient
tool: lean
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
declare: functions=f
op: len(n) == 4 => abs_min_icc(m1, n3, n4)
op: abs_min_icc(m1, n2, n3)
exclude: search('^Use convexity and subgradients to optimize ', q)
```

```record
stage: 66.6
lane: assembly_abs_subgradient
seed: 5
source: sampler
tool: lean
kind: value
tokens: 358
---
Minimize $f(x)=3|x−4|$ on $[3,8]$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 3 * |x - 4|) (D : Set ℝ) (h2 : D = Set.Icc 3 8) : IsLeast (f '' D) 0 ∧ {x ∈ D | f x = 0} = {4} := by
  subst h1 h2
  refine ⟨⟨⟨4, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    rcases abs_cases (x - 4) with ⟨h5, h6⟩ | ⟨h5, h6⟩ <;> linarith
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      rcases abs_cases (x - 4) with ⟨h8, h9⟩ | ⟨h8, h9⟩ <;> linarith
    · rintro rfl
      norm_num
<|/tool|>
<|A|>0 at x=4<|/A|><|endoftext|>
```

```record
stage: 66.6
lane: assembly_abs_subgradient
seed: 289
source: sampler
tool: lean
kind: value
tokens: 364
---
Minimize $f(x)=2|x+3|$ on $[−7,−2]$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 2 * |x + 3|) (D : Set ℝ) (h2 : D = Set.Icc (-7) (-2)) : IsLeast (f '' D) 0 ∧ {x ∈ D | f x = 0} = {-3} := by
  subst h1 h2
  refine ⟨⟨⟨-3, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    rcases abs_cases (x + 3) with ⟨h5, h6⟩ | ⟨h5, h6⟩ <;> linarith
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      rcases abs_cases (x + 3) with ⟨h8, h9⟩ | ⟨h8, h9⟩ <;> linarith
    · rintro rfl
      norm_num
<|/tool|>
<|A|>0 at x=−3<|/A|><|endoftext|>
```

#### 66.6 `assembly_convex_boundary`

Class: closed interval, polynomial. Records: seeds 1, 319. Largest admitted record of seeds 1-400: seed 319, 300 tokens (v2: 358, v1: 334). Excluded templates (§8 B-1) are the `exclude:` predicates.

```lane
stage: 66.6
lane: assembly_convex_boundary
tool: lean
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
declare: functions=f
op: search('\\(x[+−]\\d+\\)\\^2', q) => quadratic_min_icc(m1, n3, n4)
op: quadratic_min_icc(m1, n2, n3)
exclude: search('^Use convexity and projection to optimize ', q)
```

```record
stage: 66.6
lane: assembly_convex_boundary
seed: 1
source: sampler
tool: lean
kind: value
tokens: 286
---
Minimize $f(x)=(x−3)^2$ on $[−1,2]$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => (x - 3) ^ 2) (D : Set ℝ) (h2 : D = Set.Icc (-1) 2) : IsLeast (f '' D) 1 ∧ {x ∈ D | f x = 1} = {2} := by
  subst h1 h2
  refine ⟨⟨⟨2, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      nlinarith
    · rintro rfl
      norm_num
<|/tool|>
<|A|>1 at x=2<|/A|><|endoftext|>
```

```record
stage: 66.6
lane: assembly_convex_boundary
seed: 319
source: sampler
tool: lean
kind: value
tokens: 300
---
Minimize $f(x)=(x+6)^2$ on $[−15,−10]$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => (x + 6) ^ 2) (D : Set ℝ) (h2 : D = Set.Icc (-15) (-10)) : IsLeast (f '' D) 16 ∧ {x ∈ D | f x = 16} = {-10} := by
  subst h1 h2
  refine ⟨⟨⟨-10, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      nlinarith
    · rintro rfl
      norm_num
<|/tool|>
<|A|>16 at x=−10<|/A|><|endoftext|>
```

#### 66.6 `assembly_convex_stationary`

Class: R, polynomial. Records: seeds 2, 126. Largest admitted record of seeds 1-400: seed 390, 285 tokens (v2: 305, v1: 292).

```lane
stage: 66.6
lane: assembly_convex_stationary
tool: lean
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
declare: functions=f
op: vertex_min_range(m1)
```

```record
stage: 66.6
lane: assembly_convex_stationary
seed: 2
source: sampler
tool: lean
kind: value
tokens: 245
---
Minimize $f(x)=x^2−6x−1$ over $R$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => x ^ 2 - 6 * x - 1) : IsLeast (Set.range f) (-10) ∧ {x : ℝ | f x = -10} = {3} := by
  subst h1
  refine ⟨⟨⟨3, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, rfl⟩
    nlinarith [sq_nonneg (x - 3)]
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
    constructor
    · intro h2
      nlinarith [sq_nonneg (x - 3)]
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−10 at x=3<|/A|><|endoftext|>
```

```record
stage: 66.6
lane: assembly_convex_stationary
seed: 126
source: sampler
tool: lean
kind: value
tokens: 283
---
Find the global minimum of the convex quadratic $5x^2+7x−3$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 5 * x ^ 2 + 7 * x - 3) : IsLeast (Set.range f) (-109 / 20) ∧ {x : ℝ | f x = -109 / 20} = {-7 / 10} := by
  subst h1
  refine ⟨⟨⟨-7 / 10, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, rfl⟩
    nlinarith [sq_nonneg (x + 7 / 10)]
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
    constructor
    · intro h2
      nlinarith [sq_nonneg (x + 7 / 10)]
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−109/20 at x=−7/10<|/A|><|endoftext|>
```

```record
stage: 66.6
lane: assembly_convex_stationary
seed: 390
source: sampler
tool: lean
kind: value
tokens: 285
---
Minimize $f(x)=5x^2+7x−6$ over $R$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 5 * x ^ 2 + 7 * x - 6) : IsLeast (Set.range f) (-169 / 20) ∧ {x : ℝ | f x = -169 / 20} = {-7 / 10} := by
  subst h1
  refine ⟨⟨⟨-7 / 10, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, rfl⟩
    nlinarith [sq_nonneg (x + 7 / 10)]
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
    constructor
    · intro h2
      nlinarith [sq_nonneg (x + 7 / 10)]
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−169/20 at x=−7/10<|/A|><|endoftext|>
```

#### 66.6 `assembly_empty_convex_domain`

No tool variant of its own: fold into assembly_convex_boundary (§8 B-8). The empty-set outcome kernel-checks in its v2 form (unchanged in v2.1) on every draw of the lane in seeds 1-400 (94/94): `{x : ℝ | x ≥ a ∧ x ≤ b} = ∅`, proved by `ext x`, `simp only [Set.mem_setOf_eq, Set.mem_empty_iff_false, iff_false, not_and, not_le]`, `intro h1`, `linarith`.

## 6. Contract check

**What fixes the body.** The Lean statement is a function of what the
question shows: the domain kind (finite set, `[lo,hi]`, `(lo,hi)`, R), the
objective (transcribed), the sense word, and the order in which the question
gives `f` and `D` (the binder order). The proof skeleton is a function of the
domain kind and the objective class. The predicted values (`?1`, `?2`) are the
only thing the model supplies beyond a transcription.

**Sense.** A question that says minimum, minimize, `\min`, minimizers states
min; maximum, maximize, `\max(...)` as an operator, largest, `\arg\max`,
maximizers state max. Templates with no sense word where the sense is still
forced (accepted, not a defect):

- 65.3 `quadratic_fraction_vertex` "return the exact vertex optimum": the
  leading coefficient's sign decides (only one optimum exists on R).
- 65.4 `open_interval_interior_max` "compute the interior optimum": a concave
  quadratic on an open interval attains only its maximum.
- R-domain convex objectives (66.3 "optimize", 66.4 "optimize" and "gate for",
  66.6 "optimize"): the maximum does not exist.

Templates with no sense word where both optima exist hide the sense: §8 B-1.
Those templates are excluded; each lane keeps records from its clean
templates.

**Choices the generator makes that the question does not disclose.**

1. Hidden sense, §8 B-1 (10 templates in 10 lanes).
2. Hidden objective, §8 B-2 (66.6 template 3; the lane has no tool variant).
3. Tie order: the DSL lists optimal points ascending; the Lean statement
   writes the set, whose order is not compared (`read:` builds a set), so no
   choice is left.
4. Gate: the feasible set states the gate explicitly (`\ {p}`, `∩ Set.Ici 0`)
   because Lean defines `1 / 0 = 0` and `√(-4) = 0`; without it the pole or the
   negative point would be a feasible candidate with a junk value.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies. Family-specific exclusions for the
production bank (a phrase that names another statement or proof): "prove that
a minimum exists" (no value in the statement), "use IsMinOn" (a weaker
statement, STYLE.md §5.4), "prove f is convex" (a different statement), any
phrase that names a tactic, "numerically" or "approximately" (the statement is
exact).

## 8. Beside-stage requirements

Old stages are never edited (R1). Each defect is a requirement on the
corrected sibling stage, with its evidence, and says whether it blocks the
tool record. Counts are over seeds 1-400.

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | Every question names the optimization sense when the domain admits both a minimum and a maximum. | Templates with no sense word, drawn on finite or closed domains where both optima exist, answered with one sense: 65.1 `open_endpoint_sup` :983 (30/94); 65.4 `no_critical_endpoint_min` :1360 "Compare the valid candidates for ..." (22/97); 65.4 `repeated_critical_max` :1389 "Use boundary and critical candidates for ..." (28/94); 65.5 `open_endpoint_sup_monotone` :1493 "compute the optimal status of ..." (33/94); 65.6 `assembly_domain_filter_min` :1568 "Filter the domain and optimize ..." (35/100); 65.6 `assembly_finite_gate_min` :1533 "Apply the denominator gate and optimize ..." (32/109); 65.6 `assembly_endpoint_stationary_max` :1611 "Assemble boundary and stationary candidates ..." (27/94); 66.3 `boundary_no_stationary_min` :2138 "Use stationarity and boundary gates for ..." (37/100); 66.6 `assembly_convex_boundary` :2507 "Use convexity and projection to optimize ..." (22/100); 66.6 `assembly_abs_subgradient` :2534 "Use convexity and subgradients to optimize ..." (42/97). The pilot found the first five; the last five were found here. | blocks those templates: each lane's block has an `exclude:` predicate on the template's opening words (STYLE.md §6.4), and the lanes keep `record` from their other templates. The predicates reject exactly the counts above. |
| B-2 | The question states the objective it asks about. | 66.6 `assembly_empty_convex_domain` :2559 "For $D=\{x:x\ge p,x\le q\}$, decide the convex optimization status." never states `f`, while the DSL trace opens `obj=f(x)=x^2` (32/94). | does not block: the lane folds into `assembly_convex_boundary` (B-8), whose templates state the objective |
| B-3 | A negative shift is written with one sign: `-(x+1)^2`, not `-(x--1)^2`. | 65.4 :1329, :1383 build `-(x-{c})^2` and `-(x-{c})^4` with no sign handling: 77 of 400 draws of 65.4 show `−(x−−1)`. The Lean body transcribes it as `x - -1`, which parses and is correct. | does not block |
| B-4 | The minus fold touches only minus signs, not word hyphens. | `_glyph` (:199) turns `first-order`, `max-affine`, `quadratic-degenerate` into `first−order`, `max−affine`, `quadratic−degenerate` in the questions of 66.3, 66.4, 65.3. | does not block |
| B-5 | The open-interval supremum is computed, not a copy of the right endpoint: the objective is `x+c` with `c` drawn nonzero (or of either slope sign), and the sense is stated. | 65.1 `open_endpoint_sup`: the answer is `sup <hi>, no max` with `hi` the question's right endpoint in 94/94 draws, in every template. | blocks every template: status `beside` |
| B-6 | A constant objective is given in a form that is constant only after simplification, so the value is computed, not restated. | 65.5 `constant_all_min`: the answer is `<c> at every x in [lo,hi]`, all three numbers copied from the question, 97/97 draws; 66.3 `flat_global_min`: `<c> at every x`, 97/97. | blocks every template: status `beside` |
| B-7 | The hinge boundary is computed: `max(0, t - b x)` with `b` drawn from 2..5, so the flat region `x >= t/b` is not the literal `t`. | 66.4 `hinge_flat_subgradient`: the answer is `0 at x>=t` with `t` copied from `\max(0,t−x)`, 97/97 draws. | blocks every template: status `beside` |
| B-8 | No lane has a constant answer: the infeasible and zero-kink cases are draws of the record lane of the same substage that has their gate and template skeleton. 65.1 `reciprocal_min_gate` also draws a domain equal to `{p}`; 65.6 `assembly_domain_filter_min` also draws `D={p}` (objective `x^2+1/(x-p)` or `1/(x-p)`); 66.6 `assembly_convex_boundary` gives its interval as two bounds and also draws `lo > hi`; 66.4 `absolute_shift_subgradient` keeps drawing `a=0, k=0` (it already does: seed 166, `5\|x\|`). | Constant answers: 65.1 `reciprocal_empty_gate` `no feasible x` 100/100; 65.6 `assembly_infeasible_gate` `no feasible x` 97/97; 66.6 `assembly_empty_convex_domain` `no feasible x` 94/94; 66.4 `absolute_zero_subgradient` `0 at x=0` 109/109. Both outcomes of each merged lane have a pinning statement: the host lane's `IsLeast ... ∧ {...} = ?2` (§5), and an empty feasible set for `no feasible x` (§5 statement templates). Kernel-checked in the v2 forms on every draw of the four lanes: `({p} : Set ℝ) \ {p} = ∅` 100/100 and 97/97, `{x : ℝ \| x ≥ a ∧ x ≤ b} = ∅` 94/94, and the zero-kink draws through the `absolute_shift_subgradient` compiler 109/109 (re-run with the v2.1 `Set.range` statement). In the old lanes each case is also visible from the question alone (a singleton domain equal to the pole, two contradictory bounds, `c\|x\|` with no shift). | blocks: status `none`, `fold into <lane>` (STYLE.md §6.3) |
| B-9 | Vertex-form objectives are also drawn in expanded form, so the optimum is not read off the question's numerals. | Draws whose whole answer is numerals of the question: 66.3 `stationary_global_min` (`(x-a)^2+k`) 15/109, 66.4 `absolute_shift_subgradient` (`c\|x-a\|+k`) 6/100, 65.4 `open_interval_interior_max` (`-(x-c)^2+h`) 60/100, 65.4 `repeated_critical_max` 44/94, 66.6 `assembly_abs_subgradient` 4/97. The rest need a sign flip. Reading a vertex off vertex form is a skill the stage may intend (claim-echo); §10 asks. | does not block |
| B-10 | Answers take more than a handful of values. | 65.6 `assembly_endpoint_stationary_max`: 5 distinct answers in 94 draws, modal share 23/94 (`16 at x=4`); 65.2 `finite_tie_argmax`: 8 distinct answers in 100 draws (`a^2 at x=-a,a`). | does not block |
| B-11 | A pole at 0 is written `1/x`, not `1/(x)`. | :910, :931, :1563, :1585. The Lean body transcribes `1 / (x)`. | does not block |
| B-12 | Every question names its task. | 66.4 `max_affine_subgradient` :2287 "Use the max−affine subgradient gate for $\max(...)$." names a method and no target; only the minimum exists, so the target is forced. | does not block |

## 9. Conventions

The pilot's conventions are resolved in [STYLE.md Appendix A.3](../STYLE.md#a3-bands-31)
(optimization C-1 to C-5, P-1 to P-6, L-1 to L-7). Superseded: C-3 (ASCII minus
in the guess) is rejected, the guess uses U+2212; C-5 (`opt` answer type) is
replaced by `type: record` with `read:`; P-1 to P-6 describe Python programs,
and no lane of this file has one. Family-specific conventions beyond STYLE.md:

| id | convention | reason | rejected alternative |
|---|---|---|---|
| F-1 | A gate is part of the feasible set: `D \ {p}` for a pole `p`, `D ∩ Set.Ici 0` for `√x`. | One term states the gate once; it is needed because Lean's `1 / 0 = 0` and `√(-4) = 0` would make the pole a feasible candidate. | the pilot's `{x \| x ∈ D ∧ x ≠ p}` (nests a set-builder and writes `x` twice) |
| F-2 | A question with no domain, or domain `R`, has no domain term: `Set.range f` and `{x : ℝ \| f x = v}`. | STYLE.md §5.6 (v2.1): the extremum set of a bound one-variable `f` with no domain is `Set.range f`; a conjunct `x ∈ Set.univ` is always true. | `f '' Set.univ` (a domain the question does not state); v2's set-builder `{v : ℝ \| ∃ x : ℝ, v = f x}` (14 tokens longer) |
| F-3 | "With $a=0$" (65.3 `quadratic_gate_linear` template 2) is not a hypothesis; the lane declares `wording: 0`. | The question writes the objective out; `a` is the absent `x^2` coefficient and no object of the statement. A binder `(a : ℝ) (h1 : a = 0)` would be connected to nothing. | binding `a` and rewriting the objective as `a * x ^ 2 + ...` (invents a form the question does not write) |
| F-4 | The hole of a "value at points" record is `v ; S` with `S` the set literal of the statement, read by `$0 at x=$1 => ($0, {$1})`. | The comparator then checks the value and the whole optimal set, and ties compare without order. | reading only the value (a wrong tie would pass the comparator) |
| F-5 | The proof skeleton is fixed per (domain kind, objective class), listed in §5; each lane's hint lists are its `hints:` table. Hints use the DSL trace's own constants (optimal point, stationary points), sign-normalized. | STYLE.md §5.5: one proof text per lane up to instance numbers. | the pilot's first generic hint list (every candidate squared times both bounds), which passed but put records at 590-729 tokens; v1's four products for the cubic's optimal set (the two-square list plus one product of the bounds is shorter and passes on all 109 draws) |
| F-6 | `f` and `D` are binders in every record, in question order, whether or not the question names them. The fixed names are `f` and `D`, the question's letters where it has them. | STYLE.md §4.3: each occurs twice in the statement (the image and the optimal set; the image and the "no max" term in 65.5). One binder shape per lane also gives `u` one fixed instantiation, `(h _ rfl _ rfl)`. | inline objects when the question does not name them (v1): the object is then written twice, and `u` would need `simp only [forall_eq]` on some records and not others, which raises an "unused simp argument" warning on the others |
| F-7 | 66.3 `fraction_stationary_global_min` declares `wording: 0`. | Its template "Use $f'(x)=0$ to optimize ..." writes the stationarity equation as the method; the `0` is not a given of the instance. | stating `deriv f x = 0` (a method, not the question's property) |
| F-8 | An affine objective on a closed interval is closed by `linarith` with no hints. | The bound is linear in `x`; v1 used `nlinarith [sq_nonneg x]`, a hint with no role. | `nlinarith [sq_nonneg ...]` |

## 10. Open questions for the maintainer

1. **B-9 vertex read-off.** Five lanes answer with numbers read off a vertex
   or kink form. They keep `record` here. If the stage intends the skill
   "read the vertex", they are fine; if not, they belong with B-5 to B-7 as
   `beside`.
2. **Beside designs.** The four beside records of this file (§5) use one
   corrected question each, chosen from the origin draw (for example `x−3` for
   B-5, slope 2 for B-7). The sibling generators do not exist; their parameter
   ranges in §8 are proposals. Their guesses use the §3.1 notation
   (`1 at every x in [2, 3]`, `0 at x ≥ 1/2`), which the old stages do not.

## 11. Not verified

- The probe sweep (§2) used the scratch compiler, not a Spec 02 compiler (none
  exists). It checked `t` and `u` on every clean draw of seeds 1-400; the
  linter checks them only on the records of §5.
- 65.5 `open_endpoint_sup_monotone` rewrites the image with
  `Set.image_mul_left_Ioo`, which needs a positive slope. Every draw of seeds
  1-400 has `f(x) = kx` with `k` in 1..6 (or `x`). A draw with a negative
  slope would fail the proof, and its "sup, no max" answer would be wrong
  anyway (the supremum sits at the left endpoint).
- No draw past seed 400 was checked. The `signature:` and `hints:` tables and
  the `exclude:` predicates cover the shapes of seeds 1-400; a later seed with
  a new coefficient shape (for example a coefficient of 1 in a position that
  never had one) would match no template.
- The beside records' corrected questions and answers are designed, not drawn:
  no sibling generator exists, so their DSL answers are my computation, checked
  only by the Lean kernel.
- A model-written proof that differs from the canonical skeleton was not
  tested.
- Review-only STYLE.md rules this file relies on: binder, literal and carrier
  conventions (§5.2); one proof text per lane (§5.5); the statement states the
  question's property (§6.1); a largest-instance record per lane (§9).
- The B-8 folds are checked per outcome, not as merged lanes: no generator
  draws the merged lanes yet, so no merged-lane record exists. The empty-set
  forms were kernel-checked on every draw of the three infeasible lanes, and
  the zero-kink draws through the v2.1 `absolute_shift_subgradient` compiler.
  No `u` was written for the empty-set outcome.
- Token counts use the production phrase bank (STYLE.md §2.1) as `make_record.py` renders it.
