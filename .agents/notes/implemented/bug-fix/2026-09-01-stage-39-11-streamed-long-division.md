# Agent Note: Stage 39.11 streams polynomial long division one coefficient per step

Status: implemented

## Problem

Stage 39.11 (divide f by g over F_p, g linear, deg f in {2,3}) printed the
whole quotient on one line, low-endian:

```
eval: q=(2,5,3) → 3x^2+5x+2
eval: r=(0) → 0
check: q·g+r=(5,3,3,5)=(5,3,3,5) ✓
```

The quotient is a recurrence: invert lead(g), then q_2 from lead(f), q_1 from
the remainder q_2 leaves, q_0 from the remainder q_1 leaves, r last. Low-endian
order put q_0, the LAST value computed, FIRST. The model had to finish the whole
chain in hidden state before emitting a single output token, with nothing in the
trace to stream the computation through. The check line restated f without
multiplying anything out, so it was claim-echo. A d512 seed reaches the accuracy
gate on this stage by memorising a mod-p table of a few thousand instances,
not by learning division. The maintainer asked for the rewrite on 2026-09-01.

## Decision

`mathlib/polynomials_mod.py` gains `long_division()`, a step record with one
`DivisionStep` per degree of f from deg f down to deg g. Zero-lead degrees are
kept as `coeff == 0` steps so the step count is a function of (deg f, deg g),
both stated in the question. `divmod_poly()` is now its trimmed view, so the
trace and the certification oracle run one algorithm. `convolution_terms()`
exposes the unreduced per-coefficient products of a polynomial product;
`mul()` is its reduced sum.

The 39.11 trace (`rings._b_poly_div`) is now:

```
eval: lead(g)=3, inv(3)=5 [3·5=15≡1]
eval: deg 3: q_2=5·5=25≡4
sub: 4x^2·g=(0,0,24,12)≡(0,0,3,5) → r=(4,6,1,0)
eval: deg 2: q_1=1·5=5≡5
sub: 5x·g=(0,30,15,0)≡(0,2,1,0) → r=(4,4,0,0)
eval: deg 1: q_0=4·5=20≡6
sub: 6·g=(36,18,0,0)≡(1,4,0,0) → r=(3,0,0,0)
rw: q=(6,5,4) → 4x^2+5x+6
rw: r=(3) → 3
eval: q·g=(6,5,4)·(6,3)=(36,18+30,15+24,12)=(36,48,39,12)≡(1,6,4,5)
check: q·g+r=(1,6,4,5)+(3)≡(4,6,4,5)=f ✓
gate: deg r=0<deg g=1 ✓
```

The inverse is shown once. Each degree gets an `eval:` (the coefficient, raw
product then reduction) and a `sub:` (the shifted product raw then reduced, and
the running remainder at fixed width). Highest degree first, so output order
matches computation order. The `rw:` lines turn the computed coefficients into
the low-endian tuple and the printed polynomial, a formatting step. The check
multiplies q·g out term by term.

Line budget 8 → up to 17 (`rings._POLY_DIV_LINE_BUDGET`, mirrored in
`tests/generators/_line_budgets.py`). Token cost measured through the real
spin+format path, 1500 draws at difficulty 1.0: worst 484 of 512, zero over.
The stage is registered in `test_token_budget_repair.REPAIRED` so the next
instance widening has to prove it still fits.

## Alternatives considered

- **Restate the running remainder on every `sub:` line**
  (`(4,1,3,6)−(0,0,5,6)≡(4,1,5,0)`). First version. Every deg-3 draw went over
  the ceiling (mean 518 to 535, worst 550). The left operand is the previous
  line's `r=` and a copy, so it was dropped; the reduced subtractor and the
  new remainder both stay. Same treatment for the check line's raw-sum tuple.
- **Drop deg-3 f to fit.** Rejected. The three-step recurrence is the case
  where the anti-causal order bites hardest.
- **Restrict p to {2,3} at deg 3.** Rejected on measurement: (3,2) draws were
  still at 518 mean with the restated operand.
- **Drop the raw product tuple in `sub:`.** Rejected: it is the
  multiplication before the mod, a computed value, not a copy.
- **Skip zero-lead steps as `divmod_poly` used to.** Rejected: the step count
  would then depend on an intermediate value, which the question cannot
  disclose, breaking the trace-shape half of the pretraining contract.

## Consequences

- `tests/generators/test_stage39_11_streamed_division.py` pins the shape
  (ops sequence is a function of deg f), the computation order, the remainder
  chain, the term-by-term check, and non-constant bodies.
- `tests/mathlib/test_finite_abstract_algebra.py` pins `long_division` against
  brute force over 500 random instances including deg-2 g, and the zero-lead
  case.
- `test_stage38_40_abstract_algebra.py` reads its line cap from
  `_line_budgets.line_budget()` instead of a hardcoded 10/11.
- The 39.11 data distribution changes for any run that has not passed it.
  The live schedule closed at band 84 on 2026-07-31, so this is a
  next-run change, not a mid-run one.
- The `edge` lane of 39.11 is still identical to the standard lane (the
  builder ignores `lane`). Not addressed here.
- Not verified: convergence on the new trace. The claim that the old shape
  forced memorisation is an argument from the recurrence direction, not a
  wandb measurement.
