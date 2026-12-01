# Trace DSL

This package is the first Stage 5 trace-verifier slice. It is intentionally
stdlib-only and CPU-only: no training runtime, GPU, Z3, Lean, or SymPy dependency
is required.

Current scope:

- typed `TraceStep` objects with canonical Stage 5 operation labels;
- a small `LinearExpression` / `LinearEquation` model for one-variable linear
  equations;
- `verify_stage5_linear_trace()` for simple `ax + b = c` style traces;
- `make_ax_plus_b_trace()` as a high-SNR example fixture and renderer source.

Known limits:

- the parser is not a general CAS;
- symbolic/literal equations, inequalities, domains, distribution, decimals, and
  fraction-coefficient policies need later verifier slices;
- solver backends should certify or synthesize structure later, not replace the
  project trace DSL.
