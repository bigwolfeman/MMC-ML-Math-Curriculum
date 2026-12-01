# Symbolic Derivation Engine — `src/olympiad_data/symbolic/` (2026-07-29)

Supersedes `utils/exact_polynomial.py` for **new** work (that module and all
its callers are untouched — the curriculum freeze holds). Unblocks the ~27
calculus atoms and the trig-bridge atoms from `00-consolidated-findings.md`.

**This is a derivation generator, not a CAS.** Every operation's primary
output is a step `Ledger` whose `(op, payload)` pairs are trace-DSL verbs
(`route`, `eval`, `rw`, `sub`, `gate`, `case`, `use`, `check`, `answer`); the
final value is a by-product. `Ledger.emit_into(trace)` drives a
`generators/trace_dsl.Trace` directly, and the emitted lines pass that
module's validators (relational-symbol, prose-run, groundedness) — proven by
`tests/symbolic/test_trace_integration.py`, which builds three full Traces
end-to-end.

Implementation: **pure Python, no native code.** Measured first, went native
never — the tuple-core design beat the performance target with ~40% headroom
(numbers below), so there is no Rust/C build step to maintain, no wheel, no
ABI risk. If a future workload misses budget, the representation (flat
tuples, int-pair rationals) is already the layout a Rust port would want.

## Layout

| module | contents |
|---|---|
| `expr.py` | representation, canonical constructors, radicals, trig/exp/log auto-eval, subst/eval, `expand`, polynomial bridge |
| `render.py` | one-expression→one-string UTF-8 renderer (U+2212, `√`, `e^x`, `sin(x)`) |
| `ledger.py` | `Ledger` — the step-ledger API + budget proxies (`line_count`, `char_len`, `fits`) |
| `diff.py` | derivative value + ledgers: sum/product/quotient/power/chain/log-diff, implicit, inverse-function, higher-order |
| `integrate.py` | table, u-sub, by parts (LIATE), partial fractions, FTC definite (+real check), improper, √(c²−x²) trig-sub |
| `limits.py` | direct-subst, factor-cancel, leading-term at ∞, L'Hôpital (form classified first), one-sided poles, sound squeeze |
| `series.py` | Taylor/Maclaurin + Lagrange remainder; ratio/root/p-series/geometric/alternating/limit-comparison/integral tests; radius |
| `trig.py` | special-angle evaluation (reference-angle chase), Pythagorean, angle addition, double/half/triple, prod↔sum, Weierstrass |
| `solve.py` | linear, quadratic (exact radicals + Vieta self-check), cubic/quartic via rational roots, exponential, trig principal branch |
| `multivar.py` | partials, gradient, Hessian, critical points + D-test, directional derivative, mv chain rule, iterated double integrals, Lagrange multipliers, polar Jacobian |
| `ratfunc.py` | rational normalisation p/q in lowest terms (poly GCD); `equivalent()` used by the FTC self-checks |

## Representation

Immutable tuples, integer opcode first — hashable, comparable, allocation-cheap:

```
(NUM, p, q)         exact rational, q>0, gcd=1     (VAR, name)
(CONST, "π"|"e")                                    (ADD, t1, t2, …)   n-ary
(MUL, f1, f2, …)    coeff-first, n-ary              (POW, base, exp)
(FUN, name, *args)  sin cos tan sec csc cot, arc*, sinh cosh tanh,
                    ln, log(b,u), abs, floor, ceil, fact
```

`exp(u) ≡ POW(e, u)` (exponential and power rules unify); `sqrt(u) ≡ POW(u, 1/2)`.
No floats anywhere (one float appears as a *seed* for an exact integer-root
check in `_perfect_root`; the check itself is integer arithmetic).

## Canonical normal form (what makes ledgers deterministic)

1. Rationals always reduced, positive denominator.
2. **ADD**: flattened; like terms combined; zero dropped; **a sum never
   contains a `NUM·(ADD)` term** (numeric coefficients distribute during
   flattening, so `n − (n+1) = −1` always); terms sorted by (total degree
   DESC, structural key ASC) → polynomials render `x^2 − 3x + 2` naturally.
3. **MUL**: flattened; rational coefficient collected first; same-base
   factors merge by exponent addition (numeric *and* symbolic exponents:
   `r^(n+1)·r^(−n) = r`); same-index radicals combine (`√2·√3 = √6`); zero
   annihilates; factors sorted by structural key.
4. **POW**: `u^0→1`, `u^1→u`, rational^integer evaluated, rational^(p/q)
   extracts the largest perfect q-th power (`√8 → 2√2`), `(u^v)^c → u^(v·c)`
   for integer c, `(ab)^n` distributes for integer n, `|u|^(2k) → u^(2k)`.
5. **FUN**: table auto-eval at construction — sin/cos/tan at all multiples of
   π/6 and π/4 (full period, quadrant symmetry), `ln(e^u)→u`, `exp(0)→1`,
   `log_b(b^k)→k`, `|c|`, `⌊c⌋`.
6. Products of sums stay **factored**; `expand()` is an explicit operation so
   a ledger can show expansion as its own step.

Because the form is canonical, tuple equality is semantic equality on this
fragment, and `struct_key` is a total deterministic order (NUM keys compare
structurally `(p, q)`, not numerically — deterministic is the requirement).

## Determinism rules (the pretraining-contract section)

No RNG anywhere in the package; no search. Identical input → byte-identical
ledger. The gates in `tests/symbolic/test_determinism.py` prove it three
ways: repeated calls, 150-problem corpus SHA-256 within a process, and the
same corpus digest across **two subprocesses with different
`PYTHONHASHSEED`** (catches set-iteration order leaking into output).

- **Integration strategy order** (first hit wins, named on `route:`):
  linearity → table → u_sub → partial_fractions → by_parts; else
  `NotIntegrable` raised — **failure is an exception, never a wrong ledger**.
- **u-substitution choice rule**: candidates = every FUN argument, every
  exponent of `e^g`, every compound POW base, dedup, **sorted by canonical
  structural key; first candidate g with integrand/(g′) expressible in g
  alone wins.** (Consequence: `∫sin x·cos x dx` always picks `u=cos x`,
  giving `−cos²x/2` — locked by a test.)
- **By-parts choice rule (LIATE)**: factors classified
  Log < InverseTrig < Algebraic < Trig < Exponential; **u = the factor whose
  class comes first**; lone L/I factors take `dv = dx`; recursion ≤ 4 rounds.
- **L'Hôpital**: only fires after the indeterminate form is classified and
  emitted on its own `gate: 0/0 → l'hôpital` line, and the gate line always
  precedes the differentiation line (test-enforced ordering).
- **Quadratic roots**: −√D root first. **Cubic rational-root candidate
  order**: divisors, |p| ascending then q ascending, + before −.
- **Trig identities**: every identity is a directed left-to-right formula
  application; where a genuine sign/form choice exists (half-angle sign,
  which cos(2u) form) it is a **required argument** — the caller's question
  must state it, per the contract.
- **Squeeze** is only offered for the structurally sound case
  `g·sin(h)` / `g·cos(h)` with lim g = 0 — the |sin|≤1 bound is engine
  knowledge, not a caller assertion.

Self-checks are real, not decorative: `definite_integral_ledger` emits its
`check: F′=… ✓` line only after re-differentiating F and comparing (via
`ratfunc.equivalent`, since ∂Σ Aᵢln|x−rᵢ| is a sum of simple fractions);
quadratic roots are Vieta-checked; Lagrange verifies g(p)=0; a failed check
raises instead of emitting ✓.

## 512-token budget

`Ledger.line_count` / `char_len()` / `fits(max_lines, max_chars)` let a
builder reject an instance **before** emitting (the shard tokenizer count
stays authoritative). E.g. `∫x³eˣ` produces >10 lines and `fits()` reports it.

## Benchmark — run, on this machine

`./.venv/bin/python scripts/bench_symbolic_engine.py` (5,000 iterations/case,
single core, seeded instance variation, 2026-07-29):

| case | prob/s | µs/prob | vs 5,000/s floor | vs ~9,000/s target |
|---|---:|---:|---|---|
| by-parts integral (36.4-class) | **12,623** | 79.2 | 2.5× | meets |
| chain-rule derivative | **27,148** | 36.8 | 5.4× | meets |
| taylor n=3 + remainder | **19,220** | 52.0 | 3.8× | meets |
| definite integral incl. re-diff check (36.9-class) | **15,189** | 65.8 | 3.0× | meets |

Every case beats both the floor and the current-generator parity target
(9,342/s for 36.4). Caveat: these are engine-only numbers — a full stage
builder adds question spinning, `Trace` validation regexes and `Problem`
construction on top, which today costs the 36.x generators ≈107µs *total*;
the engine's 37–79µs leaves that same envelope reachable but end-to-end
stage throughput is **not** measured here because no stage uses the engine yet.

## Tests — run

`./.venv/bin/python -m pytest tests/symbolic/ -q` → **121 passed** at the
time of writing (`test_expr` 22, `test_diff` 13, `test_integrate` 24,
`test_limits_series` 26, `test_trig_solve_multivar` 29, `test_determinism` 6,
`test_trace_integration` 4 — several are parametrized/sweeps; the trig sweep
alone oracle-checks 70+ special-angle evaluations against sympy, including
tan poles raising). Existing suites spot-checked unaffected
(`test_token_budget_repair.py` + `test_trace_no_magic_jumps.py` → 55 passed).

Tests assert on **derivations, not just values**: the `∫x·eˣ` ledger is
asserted step-for-step; LIATE picking ln over x is asserted; the L'Hôpital
gate-before-derivative ordering is asserted. Sympy (1.14) is the offline
oracle only — 120 random derivative checks, antiderivatives verified by
sympy-differentiation, Taylor against `sp.series` (log-modulus comparisons
read ln|u| as ln u; sympy's complex-domain Abs otherwise drowns them).

## Worked example (of the three in `test_trace_integration.py`)

```
given: ∫x·e^x dx
goal: antiderivative
route: by_parts
eval: u=x, dv=e^x dx
eval: du=dx, v=e^x
rw: ∫u dv=uv − ∫v du
rw: ∫x·e^x dx=x·e^x − ∫e^x dx
eval: ∫e^x dx=e^x
check: d/dx[x·e^x − e^x]=x·e^x ✓
answer: x·e^x − e^x+C
```

## NOT implemented (explicit)

- **Integration**: trig substitution beyond `√(c²−x²)` (no `√(x²±c²)`
  secant/tangent subs); repeated-root and irreducible-quadratic partial
  fractions (distinct rational roots only, den deg ≤ 3); products of two
  transcendental factors needing the cyclic eˣsin x trick; reduction
  formulas (`∫sinⁿ`); anything non-elementary raises `NotIntegrable`.
- **Limits**: forms 0·∞, ∞−∞, 1^∞ are not auto-rewritten; ln x → 0⁺; general
  one-sided limits beyond rational poles; L'Hôpital only on explicit
  quotient shapes.
- **Series**: direct comparison test (limit-comparison is in, and takes Σb's
  behavior as a caller-certified fact); interval-endpoint analysis for power
  series (radius only); remainder bounds only for sin/cos/exp with linear
  inner; alternating-decrease certificate covers rational bₙ only.
- **Trig**: no identity *search*/normalizer — directed single-step rewrites
  only (by design, but it means multi-identity simplification chains are the
  builder's job); Weierstrass emits the rational form but no back-substitution
  of a t-integral result.
- **Solve**: no irrational-root cubics (Cardano), no polynomial systems, no
  inequality solving; transcendental equations limited to single-exponential
  and special-angle trig.
- **Multivar**: critical points/Lagrange restricted to quadratic objectives
  (linear gradients); no constrained boundary analysis; double integrals over
  rectangles only; polar limited to radially symmetric integrands over
  annulus sectors; no ≥3-variable support beyond partials/gradient/Hessian.
- **Perf**: no native path (not needed at current numbers); `struct_key` is
  uncached (fine at these sizes).

## Not verified

- End-to-end throughput of a real stage builder on top of the engine
  (no stage migrated yet — migration is explicitly a later task).
- Ledger token counts under the real StarCoder2 tokenizer — `fits()` uses a
  chars-per-token proxy; run the shard tokenizer before trusting a
  near-ceiling trace.
- Sympy oracle coverage is per-family samples plus 120 random derivative
  expressions, not exhaustive over the whole input space.
