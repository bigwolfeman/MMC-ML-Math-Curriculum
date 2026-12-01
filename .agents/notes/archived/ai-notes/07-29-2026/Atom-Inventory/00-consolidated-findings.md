# Atom Inventory — Consolidated Findings (2026-07-29)

Five domain inventories built in parallel, one file each under `configs/atoms/`.
Schema and rules: `configs/atoms/SCHEMA.md`. vlt thread: `atom-inventory`.

## Why this exists

The maintainer's target is a 1-4B general assistant scoring well on AIME, IMO, Putnam and
frontier math, reached by AlphaZero-style RL on top of this curriculum. RL explores
by recombining atoms the pretrained policy can already emit. **An atom missing from
pretraining is not a weak action — it is an action that does not exist in the search
space.** So this inventory is simultaneously the curriculum gap list and the manifest
of what RL is permitted to reach for.

Design ruling in force: **design everything, sit on it, build in one batch**, then
run a patch curriculum that trains only the new stages with lookback over everything
else. Nothing below has been built.

## The numbers

443 atoms, zero `unverified`, zero id collisions, every coverage claim cites
`file.py:line`.

| domain | atoms | covered | partial | gap | title_only |
|---|---:|---:|---:|---:|---:|
| calculus | 107 | 34 | 28 | 41 | 4 |
| discrete_algebra | 108 | 71 | 10 | 20 | 7 |
| linear_algebra | 79 | 51 | 6 | 21 | 1 |
| spaces_manifolds_maps | 89 | 46 | 14 | 28 | 1 |
| trigonometry | 60 | 24 | 3 | 32 | 1 |
| **total** | **443** | **226** | **61** | **142** | **14** |

### The shape that matters: missing by tier

| tier | total | missing (gap+title_only) | % missing |
|---|---:|---:|---:|
| core | 234 | 34 | **15%** |
| competition | 139 | 69 | **50%** |
| advanced | 70 | 53 | 76% |

The curriculum is in good shape on fundamentals and **half-empty at exactly the
competition tier it is aimed at**. That is the single most decision-relevant number
in this document.

## Root cause in calculus: it is an engine limit, not 41 gaps

`utils/exact_polynomial.py` is 126 lines and purely polynomial. Full API:
`polynomial, degree, evaluate, derivative, antiderivative, add, multiply,
compose_linear, definite_integral`, plus formatting. **No sin, cos, exp, ln — no
transcendental representation anywhere in the symbolic layer. The only composition
primitive is `compose_linear` (compose with ax+b).**

This mechanically explains most of the calculus gap list at once:

- a general chain rule is not expressible — only linear composition exists;
- u-substitution, integration by parts, L'Hôpital, logarithmic differentiation and
  Taylor expansion have no functions to operate on.

**Build-order consequence: the engine extension must land before any calculus atom
stage.** Writing atoms against the current engine yields polynomial-only versions of
each — presence without depth, which is the exact failure this whole exercise was
started to avoid.

## Three defect classes, all mechanically detectable

Stage titles overstate implementation. This is not anecdotal; it appeared
independently in every domain, and it means the 85-band / 1,186-stage topic map
overstates coverage by an unknown margin. Any planning done off stage names is
unreliable.

### Class A — curriculum name ≠ generator's own label

The generator is honest; `curriculum/stages.py` is not. Band 40 is a cluster:

| stage | curriculum says | generator `_TITLES` says | reality |
|---|---|---|---|
| 40.3 | Kernel is **Normal** | Kernel and Image | normality never checked |
| 40.4 | Image is **Subgroup** | Homomorphism Execution | subgroup-ness never checked |
| 40.5 | **First Isomorphism Theorem** | Quotient Construction | plain quotient order |
| 40.8 | Ring Hom Kernel **is Ideal** | Ideal Criterion | link to ring homs never made |
| 40.9 | Quotient Ring **Universal Property** | Quotient Ring | order only |
| 40.10 | **Direct Product Decomposition** | CRT Solve | Z_mn ≅ Z_m × Z_n never stated |

Detector: string-compare curriculum `name` against the generator's `_TITLES`/`_Spec`
table. Would have found all seven without an agent.

### Class B — name and label agree, builder is narrower

- **36.4** "Product and Chain Rule" → `calculus_foundations.py:168 _b_product`,
  `route("product_rule")`, polynomial operands. Chain rule absent corpus-wide.
- **37.6** "Correlation and Standardization" → `ml_math_bridge.py:355
  _b_standardization`, inline comment `# 37.6 mean-centering`, goal `"center
  values"`, no division by σ. `corrcoef|correlation_coef|pearson` returns **zero**
  hits across all generators.
- **73.2** "Polar and De Moivre" (op named `demoivre_pow`) →
  `verified_goal_breadth_c1.py:573` computes zⁿ by repeated *rectangular*
  Gaussian-integer multiplication. Polar form never constructed.

Detector: title content words vs the `route:`/`goal:` tokens the trace emits.

### Class C — two stage IDs, one dispatch branch

`verified_goal_breadth.py:159`: `elif stage in {"71.4", "71.6"}:`. Stage 71.6
"Limsup/Liminf Windows" is byte-identical to 71.4; no limsup/liminf math exists.
Same shape reported for 72.7 ≡ 72.1 (uniform continuity is the linear ε-δ function)
and 72.8 ≡ 72.2 (differentiable-implies-continuous computes no derivative) — 72.8
was flagged independently by two agents.

Detector: dispatch-map analysis. Likely the same population as CLAUDE.md's
never-re-measured "56 stages ≥90% duplicate of a sibling" row.

## Build-order leverage: missing atoms ranked by dependents

52 missing atoms gate at least one other atom. Highest in-degree first:

| deps | tier | status | atom |
|---:|---|---|---|
| 6 | core | title_only | `calc.diff.chain_rule` |
| 6 | core | gap | `trig.id.double_angle` |
| 5 | core | gap | `trig.id.angle_addition` |
| 4 | core | gap | `calc.mv.partial_derivative` |
| 3 | core | gap | `calc.diff.implicit_differentiation` |
| 3 | core | gap | `la.mat.transpose` |
| 3 | competition | gap | `calc.mvt.mean_value_theorem` |
| 3 | competition | gap | `la.ip.orthogonal_unitary_matrices` |
| 3 | competition | gap | `trig.eq.general_solution` |
| 3 | advanced | gap | `sm.manifold.charts_atlas` |

`trig.id.angle_addition` is the generative parent of the whole identity family
(double/half/triple angle, product-to-sum, sum-to-product, tangent addition).
Building it first collapses six downstream gaps.

### Six atoms are taught without their prerequisite

`da.grp.sylow_lite`, `da.grp.class_equation`,
`da.gf.characteristic_root_linear_recurrence`, `la.struct.symmetric_matrix`,
`la.decomp.least_squares_normal_equations`, `sm.projmap.inversive_geometry`.

The clearest: least-squares normal equations are taught while `la.mat.transpose` is
a gap — the model sees AᵀA without ever being taught what ᵀ does.

## What this inventory does NOT measure: depth

`status: covered` is a boolean about whether the action exists. It says nothing about
how much of the action's instance space the model sees.

Verified example: `geometry/missing_topics.py:954` draws law-of-sines instances via
`rng.choice` over **three hardcoded tuples**. The atom is present, correctly derived,
and three problems deep. An atom covered by 3 fixtures is a memorizable lookup table,
not a learned operation.

**Proposed second pass:** for every `covered`/`partial` atom, sample its stage and
record distinct instances and distinct answers, reusing the answer-distribution
scanner built for the single-answer-stage audit. Every atom then carries coverage AND
depth. Both are needed: the RL action space is the set of actions that exist *and*
generalize.

## Proposed build order (nothing built yet — for review)

1. **Symbolic engine extension** — transcendental representation + general
   composition, in the exact-arithmetic style of the existing module. Gates most of
   calculus and all of identity-trig's integration bridges.
2. **Depth pass** — measure instance depth on the 226 covered + 61 partial atoms
   before deciding which "covered" atoms actually need rebuilding. Cheap, and it may
   move atoms from the "done" pile into the build list.
3. **Three detectors** — Class A/B/C scans over all 1,186 stages. These generalize
   past the five inventoried domains, and Class A is nearly free.
4. **Atom stages, highest in-degree first, core before competition before advanced.**
   `trig.id.angle_addition` and the chain rule are the two best first moves.
5. **Patch curriculum** — real (expanded) stage IDs, `expand_bundles: true`, resume
   from the full checkpoint, append-only stage numbering.

## Open decisions for the maintainer

- Do the 53 missing `advanced` atoms get built at all, or is the target
  core+competition only? That is 76% of the advanced tier and a large fraction of the
  total remaining work.
- Class A defects: is the fix to rename the curriculum entry to match the generator
  (cheap, honest) or to implement what the title promised (expensive, and it is
  genuinely missing capability)? These give very different work totals for band 40.
- Engine extension scope: full transcendental algebra, or the minimum needed to
  express the chain rule and the two integration workhorses?

## Cross-domain observation worth keeping

The first isomorphism theorem's order-counting corollary (38.14, `groups.py`) and the
categorical universal property of a quotient map (82.7, `quotient_factor_gate`) are
the *same theorem pattern* in two different categories, and are never connected
anywhere in the corpus. "Map between structures" is one of the most reusable action
types in mathematics; the corpus teaches instances of it in five places without ever
naming the pattern.
