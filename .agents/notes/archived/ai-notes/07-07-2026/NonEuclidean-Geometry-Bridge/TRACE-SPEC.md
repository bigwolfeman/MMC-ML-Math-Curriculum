# Stage 64 Proposal: Projective, Affine, Inversive, and Curved Geometry Bridge

Date: 2026-07-07

## Purpose

Current geometry coverage is mostly Euclidean plane geometry plus Euclidean
toolchains: coordinates, vectors, complex numbers, inversion seeds, homothety,
mass points, and barycentric methods. This proposed stage adds geometry as
transformation systems and alternate models.

The stage should not become a prose-heavy textbook survey. It should train
recognizable symbolic object systems:

- projective coordinates and incidence;
- affine invariants and determinant/ratio ledgers;
- cross-ratio and harmonic division;
- inversion/Mobius transformation systems;
- spherical and hyperbolic model gates;
- curved-geometry radians as native units, not optional decoration;
- multiple hyperbolic models: Poincare disk, upper half-plane, Klein disk, and
  Lorentz/hyperboloid coordinates;
- sphere and cone surfaces as a bridge into calculus geometry.

Questions may contain the natural-language target. Traces should remain compact
symbolic ledgers. No spun trace prose.

Proposed placement: `64` if the current code keeps `63` as the radian bridge.
If post-IMO stats/optimization takes `64`, move this to the next geometry slot.

## Trace Doctrine

Allowed trace forms:

- homogeneous points/lines: `$P=[x:y:z]`, `$l=(a,b,c)$`;
- incidence gates: `$l(P)=ax+by+cz=0$`;
- affine-map formulas: `$T(x)=Ax+b$`, `$det(A)=...$`;
- cross-ratio ledgers: `$CR(A,B;C,D)=...$`;
- inversion ledgers: `$OP·OP'=R²$`;
- Mobius ledgers: `$w=(az+b)/(cz+d)$`, `$gate: cz+d≠0=true$`;
- curved ledgers: `$s=Rθ$`, `$E=A+B+C−π$`, `$δ=π−(A+B+C)$`;
- Lorentz ledgers: `$B(X,Y)=X0Y0−X1Y1−X2Y2$`, `$cosh(d)=B(X,Y)$`;
- surface ledgers: `$g(P)$`, `$V=πr²h/3$`, `$S=4πR²$`;
- model gates: `$K=1$`, `$K=−1$`, `$valid=true$`;
- verdict atoms: `true`, `false`, `undefined`, `reject`.

Forbidden trace forms:

- prose explanations;
- route/strategy/lane metadata;
- theorem names as varied text;
- long story labels in trace bodies.

## Substages

### 64.1 Homogeneous Coordinates and Incidence

Goal: introduce projective points, projective lines, scaling equivalence, and
point-line incidence.

Branches:

- point equivalence `[x:y:z] ~ [kx:ky:kz]`;
- line incidence `ax+by+cz=0`;
- line through two points by cross product;
- point at infinity `z=0`;
- reject zero homogeneous point `[0:0:0]`.

Question: Are projective points `[2:4:6]` and `[1:2:3]` equal?

```text
<|S|>
<|0|> P=[2:4:6]
<|1|> Q=[1:2:3]
<|2|> P=2Q
<|3|> gate: k≠0 = true
<|4|> P~Q=true
<|/S|>
<|A|>
true
<|/A|>
```

Question: Does point `[3:−1:1]` lie on line `(2,1,−5)`?

```text
<|S|>
<|0|> P=[3:−1:1]
<|1|> l=(2,1,−5)
<|2|> l(P)=2(3)+1(−1)+−5(1)
<|3|> l(P)=6−1−5
<|4|> l(P)=0
<|5|> P∈l=true
<|/S|>
<|A|>
true
<|/A|>
```

Question: Is `[0:0:0]` a projective point?

```text
<|S|>
<|0|> P=[0:0:0]
<|1|> gate: P≠0 = false
<|2|> valid(P)=false
<|/S|>
<|A|>
false
<|/A|>
```

### 64.2 Projective Lines and Duality

Goal: line through two points, intersection of two lines, and point-line dual
shape.

Branches:

- `l=P×Q`;
- `P=l×m`;
- parallel affine lines meet at infinity;
- coincident-line rejection;
- dual incidence symmetry.

Question: Find the projective line through `P=[1:0:1]` and `Q=[0:1:1]`.

```text
<|S|>
<|0|> P=[1:0:1]
<|1|> Q=[0:1:1]
<|2|> l=P×Q
<|3|> l=(0·1−1·1,1·0−1·1,1·1−0·0)
<|4|> l=(−1,−1,1)
<|5|> l(P)=0
<|6|> l(Q)=0
<|/S|>
<|A|>
(−1,−1,1)
<|/A|>
```

Question: Intersect affine-parallel lines `x=2` and `x=5` projectively.

```text
<|S|>
<|0|> l=(1,0,−2)
<|1|> m=(1,0,−5)
<|2|> P=l×m
<|3|> P=(0·−5−−2·0,−2·1−1·−5,1·0−0·1)
<|4|> P=(0,3,0)
<|5|> P~[0:1:0]
<|6|> z=0
<|/S|>
<|A|>
[0:1:0]
<|/A|>
```

### 64.3 Cross-Ratio and Harmonic Division

Goal: train the one-dimensional projective invariant.

Branches:

- finite cross-ratio;
- infinity simplification;
- harmonic case `CR=-1`;
- undefined duplicate-point gate;
- projective map preserves cross-ratio.

Question: Compute `CR(0,1;2,4)` on the projective line.

```text
<|S|>
<|0|> A=0,B=1,C=2,D=4
<|1|> gate: A,B,C,D distinct = true
<|2|> CR=(C−A)(D−B)/((C−B)(D−A))
<|3|> CR=(2−0)(4−1)/((2−1)(4−0))
<|4|> CR=(2·3)/(1·4)
<|5|> CR=6/4=3/2
<|/S|>
<|A|>
3/2
<|/A|>
```

Question: Determine whether `(−1,1;0,∞)` is harmonic.

```text
<|S|>
<|0|> A=−1,B=1,C=0,D=∞
<|1|> CR(A,B;C,∞)=(C−A)/(C−B)
<|2|> CR=(0−−1)/(0−1)
<|3|> CR=1/−1
<|4|> CR=−1
<|5|> harmonic=true
<|/S|>
<|A|>
true
<|/A|>
```

Question: Compute `CR(0,1;1,4)`.

```text
<|S|>
<|0|> A=0,B=1,C=1,D=4
<|1|> B=C
<|2|> gate: distinct = false
<|3|> CR=undefined
<|/S|>
<|A|>
undefined
<|/A|>
```

### 64.4 Affine Invariants

Goal: distinguish affine geometry from Euclidean geometry by what is preserved.

Branches:

- affine maps preserve collinearity;
- affine maps preserve ratios on one line;
- determinant scales area;
- parallelism preserved;
- lengths/angles not preserved.

Question: Under `T(x,y)=(2x+y, y)`, find the image of segment ratio point
`P=(2,0)` on `A=(0,0)`, `B=(6,0)`.

```text
<|S|>
<|0|> A=(0,0),B=(6,0),P=(2,0)
<|1|> AP/PB=2/4=1/2
<|2|> T(A)=(0,0)
<|3|> T(B)=(12,0)
<|4|> T(P)=(4,0)
<|5|> T(AP)/T(PB)=4/8=1/2
<|6|> ratio'=ratio=true
<|/S|>
<|A|>
(4,0)
<|/A|>
```

Question: Matrix `A=(2,1;0,3)` maps a region of area `5`. Find image area.

```text
<|S|>
<|0|> A=(2,1;0,3)
<|1|> det(A)=2(3)−1(0)
<|2|> det(A)=6
<|3|> area'=|det(A)|area
<|4|> area'=6·5
<|5|> area'=30
<|/S|>
<|A|>
30
<|/A|>
```

Question: Does affine map `T(x,y)=(2x,y)` preserve the angle between axes?

```text
<|S|>
<|0|> e1=(1,0),e2=(0,1)
<|1|> T(e1)=(2,0)
<|2|> T(e2)=(0,1)
<|3|> dot(T(e1),T(e2))=0
<|4|> angle_axes=90°
<|5|> gate: all_angles_preserved = false
<|/S|>
<|A|>
false
<|/A|>
```

Note: include a non-axis example where angle actually changes, because the axis
example above is a boundary case.

### 64.5 Inversive Geometry System

Goal: make inversion a transformation system, not a single formula.

Branches:

- point inversion `OP·OP'=R²`;
- circle through center maps to line;
- line not through center maps to circle through center;
- generalized circle gate;
- excluded center rejection.

Question: Invert point `P` with `OP=3` in circle radius `6`.

```text
<|S|>
<|0|> R=6,OP=3
<|1|> OP·OP'=R²
<|2|> 3·OP'=36
<|3|> OP'=12
<|4|> gate: P≠O = true
<|/S|>
<|A|>
12
<|/A|>
```

Question: Under inversion centered at `O`, classify a line through `O`.

```text
<|S|>
<|0|> O∈l=true
<|1|> inv(l)=l
<|2|> gate: O∉image = true
<|3|> image=l\\{O}
<|/S|>
<|A|>
l\\{O}
<|/A|>
```

Question: Invert the center point `O`.

```text
<|S|>
<|0|> P=O
<|1|> OP=0
<|2|> OP·OP'=R²
<|3|> 0·OP'=R²
<|4|> gate: R≠0 = true
<|5|> P'=undefined
<|/S|>
<|A|>
undefined
<|/A|>
```

### 64.6 Mobius Transform Seeds

Goal: bridge complex geometry and projective transformations on the Riemann
sphere without invoking analysis.

Branches:

- evaluate `(az+b)/(cz+d)`;
- pole gate `cz+d=0`;
- infinity image;
- composition via matrix product;
- generalized circle preservation as a symbolic gate.

Question: Compute `w=(z+1)/(z−1)` at `z=3`.

```text
<|S|>
<|0|> z=3
<|1|> w=(z+1)/(z−1)
<|2|> denom=3−1=2
<|3|> gate: denom≠0 = true
<|4|> w=(3+1)/2
<|5|> w=4/2=2
<|/S|>
<|A|>
2
<|/A|>
```

Question: Compute `w=(z+1)/(z−1)` at `z=1`.

```text
<|S|>
<|0|> z=1
<|1|> denom=z−1
<|2|> denom=0
<|3|> gate: denom≠0 = false
<|4|> w=∞
<|/S|>
<|A|>
∞
<|/A|>
```

Question: Compose `f(z)=z+1` and `g(z)=2z` by matrices.

```text
<|S|>
<|0|> F=(1,1;0,1)
<|1|> G=(2,0;0,1)
<|2|> F∘G = FG
<|3|> FG=(1,1;0,1)(2,0;0,1)
<|4|> FG=(2,1;0,1)
<|5|> h(z)=(2z+1)/1
<|/S|>
<|A|>
2z+1
<|/A|>
```

### 64.7 Spherical Radian Geometry

Goal: make positive-curvature geometry calculational in radians. Degrees may
appear in questions, but the trace should quickly move into `π` units.

Branches:

- degree-to-radian conversion in curved settings;
- great-circle distance `s=Rθ` in quadrant and antipodal cases;
- spherical triangle angle sum `>π`;
- spherical excess area atom `area=R²E`;
- antipodal ambiguity gate;
- Euclidean-parallel axiom rejection.

Question: On the unit sphere, a spherical triangle has angles `90°,90°,90°`.
Find spherical excess in radians.

```text
<|S|>
<|0|> 90°=π/2
<|1|> A=B=C=π/2
<|2|> sum=A+B+C=3π/2
<|3|> E=sum−π
<|4|> E=3π/2−π
<|5|> E=π/2
<|/S|>
<|A|>
π/2
<|/A|>
```

Question: On a sphere of radius `3`, find arc length for central angle `π/6`.

```text
<|S|>
<|0|> R=3,θ=π/6
<|1|> s=Rθ
<|2|> s=3·π/6
<|3|> s=π/2
<|/S|>
<|A|>
π/2
<|/A|>
```

Question: On a sphere of radius `2`, find area for spherical excess `π/3`.

```text
<|S|>
<|0|> R=2,E=π/3
<|1|> area=R²E
<|2|> area=4·π/3
<|3|> area=4π/3
<|/S|>
<|A|>
4π/3
<|/A|>
```

Question: Are antipodal points connected by a unique shortest great-circle arc?

```text
<|S|>
<|0|> P'=-P
<|1|> dist(P,P')=π
<|2|> n_geo=∞
<|3|> unique=false
<|/S|>
<|A|>
false
<|/A|>
```

### 64.8 Hyperbolic Disk and Half-Plane Computations

Goal: introduce negative-curvature model gates plus exact small computations.
This should feel like working in a geometry model, not naming one.

Branches:

- Poincare disk membership `x²+y²<1`;
- boundary rejection;
- geodesic diameter case;
- disk geodesic circle orthogonal to the boundary;
- exact radial distances `d(0,r)=ln((1+r)/(1−r))`;
- exact diameter distances by `t=|u−v|/|1−uv|`;
- upper-half-plane membership and vertical distance `d=|ln(y2/y1)|`;
- angle defect `δ=π−(A+B+C)` and area `R²δ` for `K=−1`;
- Euclidean-looking line not always hyperbolic line.

Question: Is point `(3/5,4/5)` inside the Poincare disk?

```text
<|S|>
<|0|> P=(3/5,4/5)
<|1|> r²=(3/5)²+(4/5)²
<|2|> r²=9/25+16/25
<|3|> r²=1
<|4|> gate: r²<1 = false
<|5|> P∈D=false
<|/S|>
<|A|>
false
<|/A|>
```

Question: In the Poincare disk, is the diameter through `(0,0)` and `(1/2,0)`
a hyperbolic geodesic?

```text
<|S|>
<|0|> P=(0,0),Q=(1/2,0)
<|1|> P∈D=true
<|2|> Q∈D=true
<|3|> E_line(P,Q)=diam
<|4|> geodesic=true
<|/S|>
<|A|>
true
<|/A|>
```

Question: In the Poincare disk, find `d(0,1/3)`.

```text
<|S|>
<|0|> r=1/3
<|1|> d=ln((1+r)/(1−r))
<|2|> d=ln((1+1/3)/(1−1/3))
<|3|> d=ln((4/3)/(2/3))
<|4|> d=ln(2)
<|/S|>
<|A|>
ln(2)
<|/A|>
```

Question: In the Poincare disk, find the hyperbolic distance from `−1/3` to `1/3`.

```text
<|S|>
<|0|> u=−1/3,v=1/3
<|1|> t=|u−v|/|1−uv|
<|2|> t=|−2/3|/|1+1/9|
<|3|> t=(2/3)/(10/9)
<|4|> t=3/5
<|5|> d=ln((1+t)/(1−t))
<|6|> d=ln((8/5)/(2/5))
<|7|> d=ln(4)
<|/S|>
<|A|>
ln(4)
<|/A|>
```

Question: In the Poincare disk, does circle center `(5/4,0)` radius `3/4`
define a hyperbolic geodesic?

```text
<|S|>
<|0|> c=5/4,ρ=3/4
<|1|> c²=25/16
<|2|> ρ²+1=9/16+1
<|3|> ρ²+1=25/16
<|4|> gate: c²=ρ²+1 = true
<|5|> geodesic=true
<|/S|>
<|A|>
true
<|/A|>
```

Question: In the upper half-plane, find distance from `i` to `2i`.

```text
<|S|>
<|0|> z1=i,z2=2i
<|1|> y1=1,y2=2
<|2|> gate: y1>0,y2>0 = true
<|3|> d=|ln(y2/y1)|
<|4|> d=|ln(2/1)|
<|5|> d=ln(2)
<|/S|>
<|A|>
ln(2)
<|/A|>
```

Question: A hyperbolic triangle has angles `π/3,π/4,π/6`. Find defect.

```text
<|S|>
<|0|> A=π/3,B=π/4,C=π/6
<|1|> sum=4π/12+3π/12+2π/12
<|2|> sum=9π/12=3π/4
<|3|> δ=π−sum
<|4|> δ=π−3π/4
<|5|> δ=π/4
<|/S|>
<|A|>
π/4
<|/A|>
```

Question: For `K=−1`, find hyperbolic triangle area when defect is `π/4`.

```text
<|S|>
<|0|> K=−1,δ=π/4
<|1|> area=δ/|K|
<|2|> area=(π/4)/1
<|3|> area=π/4
<|/S|>
<|A|>
π/4
<|/A|>
```

### 64.9 Lorentz, Hyperboloid, and Klein Models

Goal: give hyperbolic geometry a second algebraic representation. The
hyperboloid model should be exact and verifier-friendly; the Klein disk should
make straight-line geodesics visible while preserving model gates.

Branches:

- Lorentz bilinear form `B(X,Y)=X0Y0−X1Y1−X2Y2`;
- hyperboloid membership `B(X,X)=1`, `X0>0`;
- exact distance gate `cosh(d)=B(X,Y)`;
- light-cone boundary `B(X,X)=0`;
- Klein disk membership `x²+y²<1`;
- Klein geodesics as Euclidean chords.

Question: Check whether `X=(5/4,3/4,0)` lies on the hyperboloid.

```text
<|S|>
<|0|> X=(5/4,3/4,0)
<|1|> B(X,X)=X0²−X1²−X2²
<|2|> B(X,X)=25/16−9/16−0
<|3|> B(X,X)=16/16=1
<|4|> gate: X0>0 = true
<|5|> X∈H=true
<|/S|>
<|A|>
true
<|/A|>
```

Question: In the hyperboloid model, find distance from `U=(1,0,0)` to
`V=(5/4,3/4,0)`.

```text
<|S|>
<|0|> U=(1,0,0),V=(5/4,3/4,0)
<|1|> B(U,V)=1·5/4−0−0
<|2|> B(U,V)=5/4
<|3|> cosh(d)=5/4
<|4|> cosh(ln(2))=5/4
<|5|> d=ln(2)
<|/S|>
<|A|>
ln(2)
<|/A|>
```

Question: Does vector `L=(1,1,0)` lie on the Lorentz light cone?

```text
<|S|>
<|0|> L=(1,1,0)
<|1|> B(L,L)=1²−1²−0²
<|2|> B(L,L)=0
<|3|> light=true
<|/S|>
<|A|>
true
<|/A|>
```

Question: In the Klein disk, is the Euclidean segment from `(0,0)` to `(1/2,1/3)`
a hyperbolic geodesic segment?

```text
<|S|>
<|0|> P=(0,0),Q=(1/2,1/3)
<|1|> |P|²=0<1
<|2|> |Q|²=1/4+1/9
<|3|> |Q|²=13/36<1
<|4|> gate: P,Q∈K = true
<|5|> K_geo=chord(P,Q)
<|/S|>
<|A|>
true
<|/A|>
```

### 64.10 Hyperbolic Model Conversion

Goal: connect the representations so the model does not learn four unrelated
symbol systems.

Branches:

- Poincare disk to hyperboloid;
- hyperboloid to Poincare disk;
- hyperboloid to Klein disk;
- Poincare disk to Klein disk;
- boundary gates under conversion.

Question: Convert Poincare disk point `p=(1/3,0)` to the hyperboloid.

```text
<|S|>
<|0|> p=(x,y)=(1/3,0)
<|1|> r²=x²+y²=1/9
<|2|> q=1−r²=8/9
<|3|> X0=(1+r²)/q=(10/9)/(8/9)=5/4
<|4|> X1=2x/q=(2/3)/(8/9)=3/4
<|5|> X2=2y/q=0
<|6|> X=(5/4,3/4,0)
<|/S|>
<|A|>
(5/4,3/4,0)
<|/A|>
```

Question: Convert hyperboloid point `X=(5/4,3/4,0)` to the Poincare disk.

```text
<|S|>
<|0|> X=(5/4,3/4,0)
<|1|> p=(X1/(X0+1),X2/(X0+1))
<|2|> X0+1=5/4+1=9/4
<|3|> p=((3/4)/(9/4),0/(9/4))
<|4|> p=(1/3,0)
<|/S|>
<|A|>
(1/3,0)
<|/A|>
```

Question: Convert Poincare disk point `p=(1/3,0)` to the Klein disk.

```text
<|S|>
<|0|> p=(1/3,0)
<|1|> r²=1/9
<|2|> k=2p/(1+r²)
<|3|> k=(2/3,0)/(10/9)
<|4|> k=(3/5,0)
<|/S|>
<|A|>
(3/5,0)
<|/A|>
```

### 64.11 Sphere and Cone Calculus Geometry

Goal: bridge geometry into calculus objects before the curriculum reaches
optimization, multivariable calculus, or physics-style coordinate systems.

Branches:

- sphere equations and tangent planes;
- sphere surface area and volume;
- cone equations and horizontal sections;
- cone volume and lateral area;
- slant height `ell²=r²+h²`;
- parameterization gates for sphere/cone surfaces.

Question: Find the tangent plane to `x²+y²+z²=25` at `P=(3,4,0)`.

```text
<|S|>
<|0|> F=x²+y²+z²−25
<|1|> g=(2x,2y,2z)
<|2|> g(P)=(6,8,0)
<|3|> 6(x−3)+8(y−4)+0(z−0)=0
<|4|> 6x+8y−50=0
<|5|> 3x+4y=25
<|/S|>
<|A|>
3x+4y=25
<|/A|>
```

Question: Find the surface area and volume of a sphere with radius `4`.

```text
<|S|>
<|0|> R=4
<|1|> S=4πR²
<|2|> S=4π·16=64π
<|3|> V=(4/3)πR³
<|4|> V=(4/3)π·64
<|5|> V=256π/3
<|/S|>
<|A|>
S=64π,V=256π/3
<|/A|>
```

Question: For cone `x²+y²=z²`, find the cross-section area at `z=3`.

```text
<|S|>
<|0|> x²+y²=z²
<|1|> z=3
<|2|> x²+y²=9
<|3|> r=3
<|4|> area=πr²
<|5|> area=9π
<|/S|>
<|A|>
9π
<|/A|>
```

Question: Find lateral area of a cone with radius `3` and height `4`.

```text
<|S|>
<|0|> r=3,h=4
<|1|> ell²=r²+h²
<|2|> ell²=9+16=25
<|3|> ell=5
<|4|> L=πr·ell
<|5|> L=π·3·5=15π
<|/S|>
<|A|>
15π
<|/A|>
```

Question: Check sphere parameter point `R=2, phi=π/2, θ=0`.

```text
<|S|>
<|0|> x=Rsin(phi)cos(θ)
<|1|> y=Rsin(phi)sin(θ)
<|2|> z=Rcos(phi)
<|3|> R=2,phi=π/2,θ=0
<|4|> x=2·1·1=2
<|5|> y=2·1·0=0
<|6|> z=2·0=0
<|/S|>
<|A|>
(2,0,0)
<|/A|>
```

### 64.12 Transform Selection Without Distractors

Goal: classify which transformation family preserves a visible invariant,
without introducing heavy distractor prose.

Branches:

- Euclidean: distance/angle;
- similarity: angle/ratio, scale lengths;
- affine: parallelism/line ratios/area scale;
- projective: incidence/cross-ratio;
- inversion/Mobius: generalized circles/angles.

Question: Which family preserves cross-ratio: affine, projective, Euclidean?

```text
<|S|>
<|0|> invariant=CR
<|1|> Euc⊂PGL
<|2|> Aff⊂PGL
<|3|> PGL:CR=true
<|4|> fam=projective
<|/S|>
<|A|>
projective
<|/A|>
```

Question: Which family guarantees parallel lines remain parallel: projective or affine?

```text
<|S|>
<|0|> invariant=parallel
<|1|> Aff:parallel=true
<|2|> PGL:parallel=false
<|3|> fam=affine
<|/S|>
<|A|>
affine
<|/A|>
```

Question: Which family preserves lengths exactly: Euclidean, affine, projective?

```text
<|S|>
<|0|> invariant=distance
<|1|> Euc:dist=true
<|2|> Aff:dist=false
<|3|> PGL:dist=false
<|4|> fam=Euclidean
<|/S|>
<|A|>
Euclidean
<|/A|>
```

### 64.13 Assembly: Projective/Affine/Inversive/Curved Geometry

Goal: small 2-leaf assemblies that combine one model change with one computation.

Branches:

- projective line intersection then affine chart;
- cross-ratio before/after simple projective map;
- affine determinant plus ratio preservation;
- inversion point formula plus line/circle classification;
- Mobius pole plus infinity handling;
- Poincare-to-hyperboloid conversion then distance;
- spherical excess then surface area factor;
- cone section then volume/lateral-area formula.

Question: Lines `x=2` and `x=5` meet at infinity. Convert the projective
intersection to an affine verdict.

```text
<|S|>
<|0|> l=(1,0,−2),m=(1,0,−5)
<|1|> P=l×m=[0:1:0]
<|2|> z=0
<|3|> chart:z≠0
<|4|> gate: z≠0 = false
<|5|> affine_P=undefined
<|6|> verdict=parallel
<|/S|>
<|A|>
parallel
<|/A|>
```

Question: Invert `OP=2` with `R=6`, then apply scale `1/3` to the image distance.

```text
<|S|>
<|0|> OP·OP'=R²
<|1|> 2·OP'=36
<|2|> OP'=18
<|3|> s=1/3
<|4|> d=s·OP'
<|5|> d=(1/3)18
<|6|> d=6
<|/S|>
<|A|>
6
<|/A|>
```

Question: Check `CR(0,1;2,4)` after map `f(x)=x/(x+1)`.

```text
<|S|>
<|0|> CR(0,1;2,4)=3/2
<|1|> f(0)=0
<|2|> f(1)=1/2
<|3|> f(2)=2/3
<|4|> f(4)=4/5
<|5|> CR(0,1/2;2/3,4/5)=3/2
<|6|> invariant=true
<|/S|>
<|A|>
true
<|/A|>
```

Question: Convert `p=(1/3,0)` to the hyperboloid, then find distance from `O=(1,0,0)`.

```text
<|S|>
<|0|> p=(1/3,0)
<|1|> r²=1/9,q=1−r²=8/9
<|2|> X=((1+r²)/q,2x/q,2y/q)
<|3|> X=(5/4,3/4,0)
<|4|> O=(1,0,0)
<|5|> B(O,X)=5/4
<|6|> cosh(d)=5/4
<|7|> d=ln(2)
<|/S|>
<|A|>
ln(2)
<|/A|>
```

Question: On a sphere of radius `3`, angles `π/2,π/2,2π/3` form a triangle.
Find area.

```text
<|S|>
<|0|> A=π/2,B=π/2,C=2π/3
<|1|> sum=π+2π/3=5π/3
<|2|> E=sum−π
<|3|> E=5π/3−π=2π/3
<|4|> R=3
<|5|> area=R²E
<|6|> area=9·2π/3=6π
<|/S|>
<|A|>
6π
<|/A|>
```

Question: Cone `x²+y²=z²` is cut at `z=4`; use the section radius to find
cone volume from `z=0` to `z=4`.

```text
<|S|>
<|0|> x²+y²=z²
<|1|> z=4
<|2|> r=4,h=4
<|3|> V=πr²h/3
<|4|> V=π·16·4/3
<|5|> V=64π/3
<|/S|>
<|A|>
64π/3
<|/A|>
```

## Edge Weighting

Required edge cases in generated samples:

- homogeneous zero vector `[0:0:0]`;
- points at infinity `z=0`;
- parallel affine lines meeting at infinity;
- duplicate cross-ratio points;
- cross-ratio `−1`, `0`, `1`, undefined;
- determinant `0`, `1`, `−1`, large determinant;
- inversion center excluded;
- Mobius denominator zero;
- Poincare disk boundary `r²=1`;
- Poincare disk near-boundary radii such as `1/2`, `2/3`, `3/4`;
- upper-half-plane boundary `y=0`;
- Lorentz hyperboloid gate `B(X,X)=1`, `X0>0`;
- Lorentz light-cone boundary `B(X,X)=0`;
- Klein disk boundary `x²+y²=1`;
- round-trip conversions `Poincare -> hyperboloid -> Poincare`;
- exact logarithmic distances `ln(2)`, `ln(3)`, `ln(4)`;
- degree/radian bridges `30°=π/6`, `45°=π/4`, `60°=π/3`, `90°=π/2`;
- spherical/hyperbolic area in radians;
- sphere radius `0`, unit radius, and larger integer radii;
- cone height `0`, radius `0`, and Pythagorean slant triples;
- spherical antipodal non-uniqueness.

Recommended edge probability: 25-35%. These model gates are the point of the
stage, not rare defects.

## Validators

Use exact offline validators only:

- integer/rational arithmetic for homogeneous incidence and cross products;
- exact rational cross-ratio recomputation;
- determinant and matrix multiplication checks;
- inversion product `OP·OP'=R²`;
- Mobius denominator gate and rational evaluation;
- finite symbolic model gates for spherical/hyperbolic atoms;
- exact radian ledgers for spherical excess and hyperbolic defect;
- exact logarithmic hyperbolic distance formulas in curated cases.
- Lorentz bilinear-form membership and distance checks;
- Poincare/hyperboloid/Klein conversion recomputation;
- sphere tangent-plane checks by substituting `P` and normal vector;
- cone section, volume, and lateral-area arithmetic checks.

No solver calls at training time.
