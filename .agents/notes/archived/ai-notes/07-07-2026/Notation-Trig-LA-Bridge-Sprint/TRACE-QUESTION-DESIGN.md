# Notation, Trig, Complex, and Linear Algebra Bridge Sprint

Date: 2026-07-07

## Purpose

This sprint closes primitive gaps that are visible after the radian oversight:
trig notation is sparse, complex-plane notation is likely sparse, coordinate
and set notation need explicit bridges, and linear algebra needs a stronger
finite-dimensional on-ramp before any Hilbert-space-like material.

The first deliverable is not code. It is a trace/question contract that keeps
training signal sharp:

- question diversity carries natural language and notation variation;
- traces stay canonical, symbolic, and low entropy;
- every trace step is a small computation, gate, witness, or exact theorem atom;
- no free-form prose in trace bodies;
- no strategy-name or route-name leakage in traces;
- edge cases and magnitude borders are designed before generator work starts.

## Scope

Immediate scope: stages `9.1+`, because the current training run is waiting to
advance beyond Stage 9. This sprint should fit into existing geometry/algebra
bridges before larger post-IMO expansion.

Out of immediate scope:

- Hilbert spaces as infinite-dimensional objects.
- Measure-theoretic probability.
- Heavy numerical approximation/unit-analysis as a primary lane.

Hilbert-space prep is in scope only as finite-dimensional inner-product
machinery: dot products, norms, projections, orthogonal complements,
Gram matrices, and Cauchy-Schwarz.

## Global Trace Doctrine

Trace bodies should be treated as compact math programs.

Allowed trace surfaces:

- equations and substitutions: `$x=...$`, `$z=a+bi$`;
- set/vector/matrix literals: `$A={1,2}$`, `$v=(a,b)$`, `$M=[[a,b],[c,d]]$`;
- symbolic gates: `$gate: denom≠0$`, `$gate: arg(0)=undef$`;
- witnesses/certificates: `$witness: v=(1,-2)$`, `$cert: det=0$`;
- exact theorem atoms: `$unit_circle$`, `$Euler$`, `$dot_zero$`,
  `$RREF$`, `$det_area$`;
- boolean outcomes: `$valid=true$`, `$valid=false$`, `$undefined$`.

Forbidden trace surfaces:

- explanatory prose such as `the equation through`, `remove`, `because`,
  `therefore`, `use`, `find`, `given that`;
- spun synonyms in traces;
- route/control metadata: `lane=`, `route=`, `stage=`, `selected=`,
  `strategy=`, `cue=`, `recognition_signal`;
- English theorem names as mutable prose. If a theorem name is needed, use a
  fixed symbolic atom and keep it closed over the substage.

Question surfaces may use natural language, but still should not introduce
distractor-heavy story reading yet. They should vary object presentation,
notation, target phrasing, and variable names.

## Enforcement Gates

Every implemented generator in this sprint should ship with tests for:

1. **Trace NLP ban.** A shared forbidden-token scan over trace bodies, not
   questions. Start with:
   `because`, `therefore`, `so`, `use`, `using`, `remove`, `removing`,
   `substitute`, `through`, `strategy`, `route`, `selected`, `lane`,
   `recognition`.
2. **Question variety.** At least 8 normalized question frames per new bundled
   pool, with no single suffix above 35% in a 100-200 sample audit.
3. **Trace canonicality.** For a fixed `problem_type`, traces may vary by
   numbers/symbols, but not by prose. Normalize math chunks and assert the
   trace-template count is small.
4. **Edge coverage.** In deterministic seed sweeps, hit `0`, `1`, `-1`,
   boundary denominators, angle-axis cases, and near powers of ten where
   relevant.
5. **Compact vocab audit.** Run:
   `./.venv/bin/python scripts/audit_compact_vocab.py --map data/vocab_map/v3`
   over all touched stages. This sprint introduces risky tokens such as
   `tan`, `arg`, `Re`, `Im`, matrix brackets, and set notation.

## Stage Plan

The exact stage IDs can be adjusted during build, but the conceptual order
should stay. These are bridges, not a full post-IMO block.

### Stage 10.12: Trig Function Density

Goal: make `sin`, `cos`, `tan`, exact angles, radians, quadrant signs, and
inverse range gates feel like ordinary notation.

Substages:

- `10.12.1` exact unit-circle values in degrees and radians.
- `10.12.2` quadrant sign gates and reference angles.
- `10.12.3` `tan(t)=sin(t)/cos(t)` with undefined gate at `cos(t)=0`.
- `10.12.4` inverse trig range gates: `arcsin`, `arccos`, `arctan`.
- `10.12.5` identities: `sin^2(t)+cos^2(t)=1`, `1+tan^2(t)=sec^2(t)` in
  small exact cases.
- `10.12.6` periodicity and coterminal angle reduction.
- `10.12.7` mixed degree/radian conversion inside trig evaluation.

Question diversity axes:

- target: compute value, determine undefined, recover angle, compare signs;
- notation: degrees, radians, `π/6`, `2π/3`, `360°`, `-π/2`;
- variable names: `t`, `x`, `theta` in question only if vocab-safe;
- representation: unit circle coordinate, triangle ratio, direct function.

Canonical trace examples:

```text
Question: Compute sin(7π/6).
<|S|>
<|0|> 7π/6 = π+π/6
<|1|> ref=π/6
<|2|> QIII
<|3|> sin(ref)=1/2
<|4|> sin(7π/6)=-1/2
<|/S|>
<|A|>
-1/2
<|/A|>
```

```text
Question: Find tan(π/2).
<|S|>
<|0|> sin(π/2)=1
<|1|> cos(π/2)=0
<|2|> tan(t)=sin(t)/cos(t)
<|3|> gate: cos(t)≠0 = false
<|4|> tan(π/2)=undefined
<|/S|>
<|A|>
undefined
<|/A|>
```

```text
Question: Which value is arccos(-1/2)?
<|S|>
<|0|> cos(2π/3)=-1/2
<|1|> range(arccos)=[0,π]
<|2|> 2π/3 ∈ [0,π]
<|3|> arccos(-1/2)=2π/3
<|/S|>
<|A|>
2π/3
<|/A|>
```

### Stage 10.13: Trig Geometry Applications

Goal: connect trig functions to geometry before later coordinate/complex work.

Substages:

- `10.13.1` area formula `A=(1/2)ab sin(C)` with degree/radian variants.
- `10.13.2` chord formula `c=2r sin(t/2)`.
- `10.13.3` arc length and sector area using radians only.
- `10.13.4` slope-angle bridge: `m=tan(t)`, undefined vertical gate.
- `10.13.5` angle between lines via tangent formula in small exact cases.
- `10.13.6` sine/cosine rule with radian-native angles.
- `10.13.7` right-triangle trig with exact radicals and boundary rejection.

Question diversity axes:

- geometry object: triangle, circle, line, sector, chord;
- target: length, area, angle, slope, undefined/reject;
- angle units: degree input, radian input, conversion required;
- boundary cases: `t=0`, `π`, `2π`, vertical line, degenerate triangle.

Canonical trace examples:

```text
Question: In a triangle, a=6, b=5, C=π/6. Find the area.
<|S|>
<|0|> A=(1/2)ab sin(C)
<|1|> sin(π/6)=1/2
<|2|> A=(1/2)(6)(5)(1/2)
<|3|> A=30/4
<|4|> A=15/2
<|/S|>
<|A|>
15/2
<|/A|>
```

```text
Question: A circle has r=8 and central angle t=π/3. Find the chord length.
<|S|>
<|0|> c=2r sin(t/2)
<|1|> t/2=π/6
<|2|> sin(π/6)=1/2
<|3|> c=2(8)(1/2)
<|4|> c=8
<|/S|>
<|A|>
8
<|/A|>
```

```text
Question: A line makes angle π/2 with the positive x-axis. What is its slope?
<|S|>
<|0|> m=tan(t)
<|1|> sin(π/2)=1
<|2|> cos(π/2)=0
<|3|> gate: cos(t)≠0 = false
<|4|> m=undefined
<|/S|>
<|A|>
undefined
<|/A|>
```

### Stage 11.17: Coordinate and Set Notation Bridge

Goal: make `R`, `R^2`, intervals, set-builder notation, coordinates, vectors,
loci, and polar/cartesian forms ordinary before complex and linear algebra.

Substages:

- `11.17.1` point vs vector: `P=(a,b)`, `v=<a,b>`, `P+v=Q`.
- `11.17.2` `R`, `R^2`, `R^n` membership and dimension gates.
- `11.17.3` interval notation and endpoint inclusion.
- `11.17.4` set-builder to finite/interval set conversion.
- `11.17.5` coordinate distance and midpoint.
- `11.17.6` locus equations: line, circle, vertical/horizontal lines.
- `11.17.7` polar/cartesian conversion with exact trig.

Question diversity axes:

- object: point, vector, interval, set, locus, polar coordinate;
- target: membership, conversion, distance, midpoint, equation;
- notation: `(a,b)`, `<a,b>`, `x in R`, interval text, set-builder text;
- edge cases: endpoints, zero vector, origin, empty set, dimension mismatch.

Canonical trace examples:

```text
Question: Is (2,-1,0) an element of R^2?
<|S|>
<|0|> x=(2,-1,0)
<|1|> dim(x)=3
<|2|> R^2 dim=2
<|3|> gate: dim(x)=2 = false
<|4|> x ∈ R^2 = false
<|/S|>
<|A|>
false
<|/A|>
```

```text
Question: Convert {x in Z : -2 <= x < 3} to a roster.
<|S|>
<|0|> x ∈ Z
<|1|> -2≤x<3
<|2|> x=-2,-1,0,1,2
<|3|> S={-2,-1,0,1,2}
<|/S|>
<|A|>
{-2,-1,0,1,2}
<|/A|>
```

```text
Question: Convert polar (4,π/3) to cartesian coordinates.
<|S|>
<|0|> x=r cos(t)
<|1|> y=r sin(t)
<|2|> cos(π/3)=1/2
<|3|> sin(π/3)=√3/2
<|4|> x=4(1/2)=2
<|5|> y=4(√3/2)=2√3
<|/S|>
<|A|>
(2,2√3)
<|/A|>
```

### Stage 11.18: Complex Plane Notation Bridge

Goal: connect algebraic complex notation to geometry and trig/radians.

Substages:

- `11.18.1` `z=a+bi`, `Re(z)`, `Im(z)`.
- `11.18.2` conjugate, modulus, and zero-modulus gate.
- `11.18.3` argument with `arg(0)=undefined`.
- `11.18.4` multiplication by `i`, `-i`, and unit complex rotations.
- `11.18.5` polar form `r(cos t+i sin t)` and rectangular conversion.
- `11.18.6` roots of unity and angle classes modulo `2π`.
- `11.18.7` distance and midpoint in the complex plane.

Question diversity axes:

- representation: rectangular, coordinate pair, polar, unit root;
- target: component, modulus, argument, product, rotation, distance;
- edge cases: `z=0`, axis points, negative real axis, conjugates, roots
  crossing `2π` boundary.

Canonical trace examples:

```text
Question: For z=-3+4i, find |z|.
<|S|>
<|0|> z=a+bi
<|1|> a=-3, b=4
<|2|> |z|^2=a^2+b^2
<|3|> |z|^2=9+16=25
<|4|> |z|=5
<|/S|>
<|A|>
5
<|/A|>
```

```text
Question: Find arg(0+0i).
<|S|>
<|0|> z=0+0i
<|1|> |z|=0
<|2|> gate: |z|≠0 = false
<|3|> arg(z)=undefined
<|/S|>
<|A|>
undefined
<|/A|>
```

```text
Question: Multiply z=2+3i by i.
<|S|>
<|0|> i(a+bi)=ai+b i^2
<|1|> i^2=-1
<|2|> i(2+3i)=2i+3(-1)
<|3|> i(2+3i)=-3+2i
<|/S|>
<|A|>
-3+2i
<|/A|>
```

### Stage 11.19: Vector and Matrix Geometry Bridge

Goal: seed finite-dimensional linear algebra inside geometry, before the
post-IMO linear algebra stages.

Substages:

- `11.19.1` vector addition, scalar multiplication, and displacement.
- `11.19.2` dot product, norm, and perpendicular gate.
- `11.19.3` projection of one vector onto another, with zero-vector rejection.
- `11.19.4` `2x2` determinant as area and orientation.
- `11.19.5` matrix transforms: scale, reflection, shear, rotation by exact
  angles.
- `11.19.6` inverse matrix gate: determinant nonzero.
- `11.19.7` line/plane parameterization in vector form.
- `11.19.8` finite-dimensional Cauchy-Schwarz and equality gate.

Question diversity axes:

- object: vector, point pair, matrix, transform, parametric line;
- target: compute, classify, reject, prove small inequality;
- edge cases: zero vector, determinant zero, parallel vectors, orthogonal
  vectors, identity matrix, sign flip in determinant;
- magnitude: small exact integers, larger 2-4 digit dot products, near powers
  of ten where trace decomposes the product.

Canonical trace examples:

```text
Question: Are u=(3,4) and v=(8,-6) perpendicular?
<|S|>
<|0|> u·v=3(8)+4(-6)
<|1|> u·v=24-24
<|2|> u·v=0
<|3|> gate: u·v=0 = true
<|/S|>
<|A|>
true
<|/A|>
```

```text
Question: Find the signed area factor of M=[[2,1],[5,3]].
<|S|>
<|0|> det(M)=ad-bc
<|1|> det(M)=2(3)-1(5)
<|2|> det(M)=6-5
<|3|> det(M)=1
<|4|> orientation=+
<|/S|>
<|A|>
1
<|/A|>
```

```text
Question: Project u=(6,2) onto v=(3,1).
<|S|>
<|0|> v·v=3^2+1^2=10
<|1|> gate: v·v≠0 = true
<|2|> u·v=6(3)+2(1)=20
<|3|> proj_v(u)=(u·v)/(v·v)v
<|4|> proj_v(u)=(20/10)(3,1)
<|5|> proj_v(u)=2(3,1)
<|6|> proj_v(u)=(6,2)
<|/S|>
<|A|>
(6,2)
<|/A|>
```

## Build Order

1. Implement `10.12` and `10.13` first. These are prerequisite notation and
   theorem atoms for geometry, complex numbers, and vector rotations.
2. Implement `11.17` next, but gate vocab carefully. If `R`, `Z`, `∈`, or set
   braces cause compact-tokenizer churn, use repo-approved symbolic forms and
   rebuild/extend the vocab map deliberately.
3. Implement `11.18` after the coordinate bridge so complex plane language has
   a coordinate substrate.
4. Implement `11.19` last. It prepares the later linear-algebra/post-IMO block
   without forcing full abstract vector spaces yet.

## Subagent Split For Implementation

When this moves to build:

- Agent A owns `10.12` and `10.13`: trig density and trig geometry.
- Agent B owns `11.17`: coordinate/set notation and polar conversion.
- Agent C owns `11.18`: complex plane bridge.
- Main agent owns `11.19`, curriculum wiring, shared trace-style tests, compact
  vocab audit, and final integration.

All agents must preserve trace canonicality. They may add question frame variety,
but they must not spin trace wording.

## Review Checklist

Before merging generator code:

- Generate at least 20 samples per substage and visually inspect trace bodies.
- Run trace NLP-ban tests over touched stages.
- Run compact vocab audit over all touched stages.
- Run generator tests for `9.1+`, especially geometry/radian tests.
- Confirm no Stage 5-8 files were modified unless explicitly required.
- Record exact commands and counts in the implementation report.

