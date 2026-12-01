# Stage 6 Algebra 2 Bridge Handoff

## Purpose

Stage 6 now extends beyond symbolic Algebra 1 manipulation into Algebra 2 bridge coverage:

- `6.17`: function behavior and representation
- `6.18`: sign charts and interval reasoning
- `6.19`: parameter/root reasoning
- `6.20`: algebraic identity transformations
- `6.21`: compact modeling
- `6.22`: scientific notation, significant figures, and large-number algebra traces

## Design Notes

- Keep scratchpads symbolic and high-SNR. Natural language belongs mostly in questions, not trace steps.
- Edge cases are intentional data, not accidents:
  - zeros and denominator exclusions
  - repeated roots and adjacent roots
  - inclusive/exclusive interval boundaries
  - coefficients `±1`
  - magnitude borders around `9/10`, `99/100`, `999/1000`, `9999/10000`, `99999/100000`, `999999/1000000`
  - scientific-notation normalization around mantissa `9.99`
  - zero, 1%, and 99% rates in modeling
- Large-number traces are explicit because the model is known to be stronger below 4 digits and needs longer traces for 5-7 digit arithmetic.

## Verification Gates Run

- New Stage 6 bridge integration sweep:
  - `13` new substages
  - `1040` strict-spun generated problems
  - no missing generators, exceptions, or step-bound failures
- Full Stage 6 strict sweep:
  - `82` substages
  - `1640` strict-spun generated problems
  - no missing generators, exceptions, or step-bound failures
- `PYTHONPATH=src pytest tests/generators -q`
  - `152 passed, 4 warnings`
- `stage6_full.yaml` coverage check:
  - `82` run stages, `82` active Stage 6 substages, last `6.22.3`
- `compileall` and `git diff --check`
  - both exited `0`

## Not Verified

- No training was run.
- No model-learning SNR measurement has been made for these new traces.
- Golden/shape migration tests were not rerun in this pass.
