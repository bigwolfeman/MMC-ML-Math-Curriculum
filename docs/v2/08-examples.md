# V2 setup and trace examples

Status: specification examples, not generated V2 training records

These examples fix intended semantics and rendering requirements. They have not
passed a V2 parser or a Lean runtime. P02/P03 turn them into executable acceptance
fixtures. Mathematical target text is illustrative; it does not imply that the
new adapters or curriculum families already exist.

## X01: same problem, distinct explicit procedures

Setup A:

> Solve 3x+7=22 for x in {0,1,2,3,4,5,6,7,8,9}. Use rational arithmetic. Subtract the constant term, evaluate the
> difference, divide by the coefficient, then check by substitution. Use the
> compact symbolic trace format.

Canonical mathematical target:

```
given: 3x+7=22, x∈{0,1,2,3,4,5,6,7,8,9}
rw: 3x=22−7
eval: 3x=15
rw: x=15/3
eval: x=5
check: 3·5+7=15+7=22, 5∈{0,1,2,3,4,5,6,7,8,9}
answer: 5
```

Setup B:

> Solve 3x+7=22 by testing the integers 0 through 9 in ascending order. Stop at
> the first solution. Show each tested value of 3x+7. Use the compact symbolic
> trace format.

Canonical mathematical target:

```
given: x∈{0,1,2,3,4,5,6,7,8,9}, 3x+7=22
eval: x=0 → 3·0+7=0+7=7≠22
eval: x=1 → 3·1+7=3+7=10≠22
eval: x=2 → 3·2+7=6+7=13≠22
eval: x=3 → 3·3+7=9+7=16≠22
eval: x=4 → 3·4+7=12+7=19≠22
eval: x=5 → 3·5+7=15+7=22
answer: 5
```

The different methods are visible. Both records share a task group for split
control, but have different setup keys. A hidden random choice between these
targets under the bare question "Solve 3x+7=22" is forbidden.

## X02: data-forced length

Setup:

> Reduce 35/91 using Euclid's algorithm. Begin with 91 divided by 35. Continue
> remainder steps until zero, then divide numerator and denominator by the GCD.

Canonical core:

```
91=2·35+21
35=1·21+14
21=1·14+7
14=2·7+0
gcd(35,91)=7
35/7=5
91/7=13
35/91=5/13
```

Another numeric setup may take fewer remainder steps. The procedure and data
fix the step count for each setup. A generator cannot randomly choose Euclid
or trial division after it freezes the question.

## X03: a failed precondition is a valid lesson

Setup:

> Over the reals, a=0, x=2 and y=3 satisfy ax=ay. Check the proposed action
> "divide both sides by a". Test the nonzero-divisor condition first. Return the
> first failed condition in the canonical symbolic format.

Target:

```
given: a=0, x=2, y=3, ax=ay
gate: a=0
answer: ¬(a≠0)
```

The answer type is the negation of the first failed precondition.
This lesson requests a condition check, not the invalid conclusion x=y. A
supervised recovery version must explicitly request the recovery, such as
splitting on a=0 and a≠0 in that order. The RL environment may instead choose
its next action after receiving the rejection.

## X04: formal proof with one canonical target

Setup:

> Give a Lean proof of the fixed theorem below. Introduce a, b, c, hab, hbc in
> that order. Close the goal with Eq.trans applied to hab and hbc. Do not use
> automation or introduce another lemma.
>
> `∀ a b c : Nat, a = b → b = c → a = c`

Canonical proof body:

```lean
by
  intro a b c hab hbc
  exact Eq.trans hab hbc
```

The training formatter wraps this body in its existing target envelope. A proof
view may retain a fixed completion marker, but its weight is ordinary and the
marker never serves as the proof checker. The exact fixed theorem and proof
body feed finalization. Another valid Lean proof can succeed in RL while
remaining outside this supervised setup's target.

## X05: proof and computation are separate tasks

Proof setup:

> Given S(1)=5 and S(k+1)=S(k)+(5+6k), prove by weak induction in n that
> S(n)=5n+3n(n−1) for n≥1. Establish the n=1 case, assume the k case, expand
> C(k+1)−C(k), then discharge the successor case in that order.

Its target must establish the base and general step, using a formally specified
sequence and recurrence. It cannot earn proof credit from a numeric answer.
P02 binds the exact Lean declaration of S and the recurrence before producing
this proof record. The prose is not itself a formal declaration.

Computation setup:

> Evaluate C(12)=5·12+3·12·(12−1). Evaluate the parenthesized difference first,
> then the products left to right, then the sum.

This is a different setup and success contract. Its answer is 456. Calculating
456 is not evidence that the induction proof was learned.

## X06: compatible replay

If V1 and V2 print different intermediate steps for identical input tokens,
V2 focus and replay both use the new canonical target. A hidden `dataset=v1`
field cannot explain an alternate target to the model. A distinct visible
instruction can request a different mathematical method or format. It cannot
be an arbitrary version label added only to avoid collision detection.

## X07: cross-domain composition

Setup:

> For A=(1,2), B=(5,6), C=(9,−1), compute the oriented determinant using
> (Bx−Ax)(Cy−Ay)−(By−Ay)(Cx−Ax). Evaluate coordinate differences in that order,
> then the two products, then their difference. Return whether it is zero.

The canonical values are 4, −3, 4, 8, −12, 32 and −44, followed by the
nonzero conclusion. This is prescribed composition of subtraction,
multiplication and equality checking. It is not unprompted theorem selection.

A later geometry-proof setup must also state the relevant theorem and geometric
domain or require the declared proof of that link. Computing −44 alone does
not prove every geometric claim someone might attach to the coordinates.
