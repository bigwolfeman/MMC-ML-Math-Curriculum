# API to stage map (Spec 03, W-MAP)

Status: approved plan (maintainer 2026-10-06: "I approve of everything but starting the pilot."). Only the rulings
below are built (W-API); the rest of the plan is not. Stage building resumed with T-703 (op lanes only).
Decisions (maintainer 2026-10-06; the two open questions were answered "Your recommendations are fine"):
- DECIDED, built: `sympy.Range` leaves the manifest (D-DUP: the builtin `range` is the search idiom of STYLE §4.3).
- DECIDED, built: `sympy.Symbol` leaves the manifest (D-DUP: one spelling, `sympy.symbols`, which the op compiler
  writes for every symbol).
- DECIDED, built: `sympy.Function` leaves the manifest (D-LEANHOST: its hosts are band-14 functional equations,
  Lean only). The op compiler refuses a program that reads a question function letter, reject
  `undefined_function`, where it wrote `f = sympy.Function('f')` before. Census of bands 2-84, seeds 1-400, every
  program variant of every Python op-lane draw: 0 draws reach that path at HEAD `87173f3` and 0 after.
- DECIDED, built: `sympy.Max` and `sympy.Min` stay and get Python op lanes beside the Lean lanes of the stages
  that ask for them (dual lanes, T-012; `lane_spec.DUAL_STAGES`; ops in `ops/optimization.py`):
  65.5 `decreasing_endpoint_max`/`increasing_endpoint_max` (`linear_max_icc`: `sympy.Max` of the end values),
  66.4 `max_affine_subgradient` (`max_affine_min_range`: the question's `\max(a, b)`) and
  `absolute_shift_subgradient` (`abs_min_range`: L53 gives its template group one tool set), and 66.3
  `boundary_no_stationary_min` (`quadratic_min_icc`: the stationary point clamped into [a, b],
  `sympy.Min(sympy.Max(s, a), b)`). Deviation from the plan: the plan put `sympy.Min` in 65.5 and 66.4, but no
  draw there asks a minimum that `sympy.Min` computes (its three examples below were invented questions), so
  `sympy.Min` lives in 66.3. Thin-call rule for `sympy.factorrat` unchanged: it stays only if its sibling is built.

Measured at HEAD `90f353d`, sympy 1.14.0. Machine form: `api-stage-map.json` (same folder).

## What this plan does

The maintainer's rule (2026-09-29): every remotely useful library call gets at least 3 distinct program shapes.
A shape is `api_surface.program_shape(body)`. At HEAD, 73 of the 277 kept manifest calls meet the rule
(`scripts/trace_design/api_coverage.py` over the 121,629-row pool `ignored/spec03/w-aud/all-head`).

For the other 204 calls, this plan gives host stages and 3 example programs per call (182 calls),
or recommends a manifest drop (21 calls). One call (`.get`, min_shapes 1, 2 shapes in 8.4) already
meets its own manifest target.

Host types:

- (a) the stage has a Python lane today; the call needs a new emitter variant or a new lane template there;
- (b) the stage exists but has no Python lane; it needs a Python lane (or a maintainer ruling, see the flags);
- (c) a new sibling stage is needed (proposed id below).

Flags on a host:

- `lean-band`: bands 9-14, 17-19, 21-22, 24-30 train Lean only (STYLE §6.1). A Python program there needs a ruling.
- `lean-lane-31+`: a band-31+ stage that already has Lean lanes. Python goes there only if that lane fails the Lean probe.

Every example program was checked by `ignored/spec03/w-map/scripts/check_plan.py`:
canonical print, L94 clean, the call is a use, straight-line, one `print` last, it runs in a fresh
subprocess (the stdout is in the JSON), and the call reaches 3 distinct shapes (planned, or planned plus HEAD).
Every named stage exists; its seed-1 question is quoted in the JSON (`stages`).
The example questions are plan text. Where a question copies a seed draw, the program answers that draw.

## Summary

Calls by host type: a = 12, b = 67, c = 103 (a call is `a` when all three hosts are `a`, `c` when any host is a sibling, else `b`).
Programs by host type: a = 109, b = 203, c = 234.

### Per bucket

| bucket | kept | at >= 3 at HEAD | at >= 3 under plan | drop recommended | still below |
|---|---:|---:|---:|---:|---:|
| B1 | 29 | 9 | 27 | 2 | 0 |
| B2 | 90 | 34 | 80 | 10 | 0 |
| B3 | 58 | 11 | 52 | 5 | 1 |
| B4 | 38 | 13 | 34 | 4 | 0 |
| B5 | 62 | 6 | 62 | 0 | 0 |

`still below` is `.get` (min_shapes 1, met). The plan does not build anything, so `under plan` is a target, not a measurement.

### Per band

| band | calls gained | programs (a) | programs (b) | programs (c) | Lean-only band |
|---:|---:|---:|---:|---:|---|
| 3 | 8 | 1 | 0 | 12 |  |
| 4 | 8 | 3 | 0 | 16 |  |
| 5 | 10 | 1 | 1 | 11 |  |
| 6 | 51 | 54 | 0 | 52 |  |
| 7 | 7 | 0 | 8 | 0 |  |
| 8 | 17 | 8 | 0 | 28 |  |
| 9 | 2 | 0 | 2 | 0 | yes |
| 10 | 6 | 0 | 7 | 0 | yes |
| 11 | 12 | 0 | 13 | 0 | yes |
| 12 | 14 | 0 | 14 | 0 | yes |
| 13 | 4 | 0 | 4 | 0 | yes |
| 14 | 1 | 0 | 3 | 0 | yes |
| 15 | 19 | 18 | 2 | 18 |  |
| 16 | 32 | 15 | 10 | 45 |  |
| 17 | 2 | 0 | 2 | 0 | yes |
| 21 | 1 | 0 | 1 | 0 | yes |
| 23 | 1 | 1 | 0 | 0 |  |
| 24 | 1 | 0 | 1 | 0 | yes |
| 25 | 2 | 0 | 2 | 0 | yes |
| 26 | 2 | 0 | 2 | 0 | yes |
| 30 | 1 | 0 | 1 | 0 | yes |
| 31 | 4 | 0 | 1 | 6 |  |
| 32 | 3 | 3 | 0 | 0 |  |
| 33 | 9 | 0 | 11 | 0 |  |
| 34 | 4 | 0 | 4 | 0 |  |
| 35 | 4 | 5 | 1 | 0 |  |
| 36 | 14 | 0 | 13 | 15 |  |
| 37 | 3 | 0 | 3 | 0 |  |
| 38 | 1 | 0 | 1 | 0 |  |
| 39 | 1 | 0 | 1 | 0 |  |
| 41 | 2 | 0 | 2 | 0 |  |
| 43 | 1 | 0 | 2 | 0 |  |
| 44 | 1 | 0 | 1 | 0 |  |
| 45 | 3 | 0 | 3 | 0 |  |
| 48 | 4 | 0 | 5 | 0 |  |
| 49 | 4 | 0 | 4 | 0 |  |
| 50 | 5 | 0 | 5 | 0 |  |
| 51 | 3 | 0 | 4 | 0 |  |
| 52 | 1 | 0 | 3 | 0 |  |
| 53 | 1 | 0 | 1 | 0 |  |
| 54 | 4 | 0 | 4 | 0 |  |
| 55 | 1 | 0 | 1 | 0 |  |
| 58 | 6 | 0 | 9 | 0 |  |
| 59 | 1 | 0 | 1 | 0 |  |
| 61 | 1 | 0 | 1 | 0 |  |
| 62 | 2 | 0 | 2 | 0 |  |
| 63 | 16 | 0 | 4 | 31 |  |
| 64 | 4 | 0 | 4 | 0 |  |
| 65 | 1 | 0 | 1 | 0 |  |
| 66 | 2 | 0 | 5 | 0 |  |
| 67 | 1 | 0 | 1 | 0 |  |
| 71 | 3 | 0 | 3 | 0 |  |
| 72 | 6 | 0 | 6 | 0 |  |
| 73 | 7 | 0 | 12 | 0 |  |
| 74 | 1 | 0 | 1 | 0 |  |
| 76 | 2 | 0 | 3 | 0 |  |
| 78 | 1 | 0 | 1 | 0 |  |
| 80 | 3 | 0 | 3 | 0 |  |
| 83 | 1 | 0 | 1 | 0 |  |
| 84 | 2 | 0 | 2 | 0 |  |

### Proposed new sibling stages

| id | beside | title | example question | calls |
|---|---|---|---|---|
| 3.14.1 | 3.14 | Repeating-decimal digits | 1/7 = 0.\overline{142857}. What is the 20th digit after the decimal point? | `itertools.cycle`, `itertools.islice` |
| 3.16 | 3.13 | Reduced fraction m/n, find m + n | Write 1/6 + 1/4 as m/n in lowest terms. What is m + n? | `.as_integer_ratio`, `.as_numer_denom`, `sympy.fraction`, `sympy.numer` |
| 3.17 | 3.1.1 | Greedy Egyptian fractions | Write 5/6 as a sum of distinct unit fractions by the greedy algorithm; list the denominators. | `sympy.egyptian_fraction` |
| 4.12 | 4.1 | Floor, ceiling, truncation, fractional part | Compute the floor of -7/2. | `math.ceil`, `math.floor`, `math.trunc`, `sympy.ceiling`, `sympy.floor`, `sympy.frac` |
| 4.13 | 4.3 | Best rational approximation with a bounded denominator | Find the fraction closest to 3.14159 whose denominator is at most 10. | `.limit_denominator` |
| 5.12 | 5.4.1 | Check a proposed solution | Does x = 2 satisfy 2x + 3 = 7? Answer satisfies or does not satisfy. | `sympy.checksol` |
| 5.13 | 5.10.1 | Coordinate geometry with points | Find the area of the triangle with vertices A=(0, 0), B=(4, 0), C=(1, 3). | `.area`, `.intersection`, `sympy.Circle`, `sympy.Line`, `sympy.Polygon`, `sympy.Segment`, `sympy.Triangle` |
| 6.1.6 | 6.1.3 | Polynomials as coefficient lists, collecting, degree | Add the polynomials with coefficient lists [1, 2, 3] and [5, 6], lowest degree first. | `.args`, `itertools.zip_longest`, `sympy.collect`, `sympy.degree` |
| 6.3.9 | 6.3.1 | Factor lists and content | Write 6x^2 + 9x + 12 as (content, primitive part). | `sympy.factor_list`, `sympy.monic`, `sympy.primitive` |
| 6.4.4 | 6.4.2 | Horner form | Write x^3 - 6x^2 + 11x - 6 in Horner (nested) form. | `sympy.horner` |
| 6.7.5 | 6.7.1 | Polynomial GCD and LCM | Find the GCD of x^2 - 1, x^3 - x and x^2 + x. | `sympy.gcd_list`, `sympy.lcm` |
| 6.9.5 | 6.9.3 | Exponent laws with symbolic exponents | Combine 2^n * 3^n into a single power. | `sympy.powsimp` |
| 6.10.7 | 6.10.2 | Log laws in both directions | Expand log(x^2 y) into a sum of logs (x, y > 0). | `sympy.expand_log`, `sympy.logcombine` |
| 6.11.5 | 6.11.2 | Odd roots, including negative radicands | Give the real cube root of -54 in simplest form. | `sympy.cbrt`, `sympy.real_root`, `sympy.root` |
| 6.11.6 | 6.11.2 | Nested radicals | Simplify sqrt(3 + 2 sqrt(2)). | `sympy.sqrtdenest` |
| 6.12.6 | 6.12.4 | Membership and overlap of solution sets | Is x = 3/2 a solution of |2x - 1| <= 3? Answer yes or no. | `sympy.Contains`, `sympy.EmptySet`, `sympy.Interval` |
| 6.15.5 | 6.15.2 | Partial sums and progression tests | For 3, 7, 11, ... find the least n with S_n > 200. | `itertools.accumulate`, `itertools.pairwise` |
| 6.15.6 | 6.15.4 | Finite products | Evaluate the product of (1 - 1/k^2) for k = 2 to 10. | `sympy.factorial2`, `sympy.product` |
| 6.19.3 | 6.19.1 | Real roots in an interval | How many real roots of x^3 - 3x + 1 lie in [0, 2]? | `sympy.count_roots` |
| 6.20.2 | 6.20.1 | Undetermined coefficients | Find a and b with a(x + 1) + b(x - 1) = 2x + 3 for all x. | `sympy.solve_undetermined_coeffs` |
| 8.12 | 8.11 | Listing and counting primes | How many primes lie between 100 and 200? | `itertools.islice`, `sympy.nextprime`, `sympy.prevprime`, `sympy.prime`, `sympy.primepi`, `sympy.primerange`, `sympy.primorial` |
| 8.13 | 8.11 | Digits, bases and perfect powers | How many digits does 2^100 have? | `sympy.integer_nthroot`, `sympy.ntheory.digits`, `sympy.num_digits`, `sympy.perfect_power` |
| 15.21 | 15.9 | Set partitions: Stirling and Bell numbers | In how many ways can a 5-element set be split into non-empty blocks? | `sympy.bell`, `sympy.functions.combinatorial.numbers.stirling` |
| 15.22 | 15.14 | Multinomial coefficients and factorial identities | How many distinct arrangements does MISSISSIPPI have? | `sympy.combsimp`, `sympy.multinomial_coefficients`, `sympy.rf` |
| 15.23 | 15.12 | Integer partitions | In how many ways can 10 be written as a sum of positive integers, ignoring order? | `sympy.partition` |
| 15.24 | 15.10 | Ascents and runs in sequences | How many ascents does the permutation [3, 1, 4, 2, 5] have? | `itertools.pairwise`, `sympy.subsets` |
| 16.26 | 16.12 | Divisor functions, perfect and abundant numbers, Mobius | Is 12 abundant, perfect or deficient? | `sympy.abundance`, `sympy.divisor_sigma`, `sympy.is_perfect`, `sympy.mobius`, `sympy.primenu`, `sympy.primeomega`, `sympy.proper_divisors` |
| 16.27 | 16.3 | Primitive roots, discrete logs, Jacobi symbols, Carmichael function | Is 3 a primitive root modulo 7? | `sympy.discrete_log`, `sympy.is_nthpow_residue`, `sympy.is_primitive_root`, `sympy.jacobi_symbol`, `sympy.nthroot_mod`, `sympy.primitive_root`, `sympy.reduced_totient` |
| 16.28 | 16.14 | Continued fractions of square roots | Expand sqrt(23) as a periodic continued fraction. | `itertools.islice`, `sympy.continued_fraction_convergents`, `sympy.continued_fraction_periodic` |
| 16.29 | 16.19 | p-adic valuation of a rational number | Give v_3(8/9). | `sympy.factorrat` |
| 31.16 | 31.10 | Runs, modes and cumulative distributions | In the toss sequence HHTHHHT, what is the longest run of H? | `itertools.accumulate`, `itertools.groupby` |
| 31.17 | 31.6 | Coupon collector and harmonic numbers | What is the expected number of draws to collect all 5 coupons? | `sympy.harmonic` |
| 36.14 | 36.5 | Implicit differentiation | Find dy/dx for the circle x^2 + y^2 = 25. | `sympy.idiff` |
| 36.15 | 36.6 | Convexity on an interval | Is f(x) = x^3 - 3x convex on [0, 2]? Answer convex or not convex. | `sympy.is_convex` |
| 36.16 | 36.6 | Monotonicity verdicts on an interval | Is 3x + 2 strictly increasing on [-5, 5]? Answer yes or no. | `sympy.is_decreasing`, `sympy.is_monotonic`, `sympy.is_strictly_decreasing`, `sympy.is_strictly_increasing` |
| 36.17 | 36.8 | Taylor coefficients | Find the coefficient of x^4 in the Taylor series of cos(x) at 0. | `sympy.series` |
| 63.8 | 63.5 | Exact reciprocal and inverse trig values | Give sec(pi/3) exactly. | `sympy.acos`, `sympy.asin`, `sympy.atan`, `sympy.cot`, `sympy.csc`, `sympy.deg`, `sympy.sec`, `sympy.tan` |
| 63.9 | 63.5 | Multiple-angle expansions and trig identities | Expand sin(2x) in terms of sin(x) and cos(x). | `sympy.atan`, `sympy.expand_trig`, `sympy.simplify`, `sympy.trigsimp` |
| 63.10 | 63.5 | Periods of trig functions | Find the least period of sin(3x) + cos(5x). | `sympy.Interval`, `sympy.periodicity` |

### Manifest drops recommended

| call | bucket | rule | evidence (measured, `scripts/drops_check.py`) |
|---|---|---|---|
| `sympy.Add` | B2 | D-DUP | sympy.Add(x, 2) == x + 2 and sympy.Add(*L) == sum(L) (measured True); one spelling per operation. 0 HEAD shapes, 0 raw templates; the op table rates it 'no op needs it' (S3-PC). |
| `sympy.Mul` | B2 | D-DUP | sympy.Mul(x, 2) == 2*x (measured True); a product of a list is math.prod (kept, >=3 shapes). 0 HEAD shapes, 0 raw templates. |
| `sympy.Ge` | B2 | D-DUP | sympy.Ge(a, b) is the object a >= b builds (sympy.Gt(x, 3) == (x > 3), sympy.Le(x, 3) == (x <= 3) measured True). Every inequality op already writes the operator. Unlike Eq/Ne, the operator form is not a Python bool. |
| `sympy.Gt` | B2 | D-DUP | Same evidence as sympy.Ge. |
| `sympy.Le` | B2 | D-DUP | Same evidence as sympy.Ge. |
| `sympy.Lt` | B2 | D-DUP | Same evidence as sympy.Ge. |
| `sympy.ln` | B2 | D-DUP | sympy.ln is sympy.log (measured: the same object). A program that writes ln prints log; one spelling per operation. |
| `sympy.prod` | B1 | D-DUP | math.prod over sympy numbers and expressions is exact and is kept with >= 3 shapes; sympy.prod is a second spelling. |
| `sympy.S` | B1 | D-DUP | sympy.S(1)/3 equals sympy.Rational(1, 3); STYLE §4.3 writes a sympy rational as sympy.Rational(p, q). sympy.S('...') would be D-NAMES. sympy.S.Reals stays kept as its own entry (the longest dotted prefix), so dropping sympy.S does not touch the 243 S.Reals shapes. |
| `sympy.Range` | B4 | D-DUP | len(sympy.Range(105, 1001, 7)) == len(range(105, 1001, 7)) == 128 (measured); STYLE §4.3's search idiom is the builtin range. The 71 wild programs were the DR review's evidence for keeping; the maintainer ruled one spelling (2026-10-06): dropped. |
| `sympy.ff` | B4 | D-DUP | sympy.ff(7, 3) == math.perm(7, 3) == 210 (measured); math.perm is kept. |
| `sympy.proper_divisor_count` | B3 | D-DUP | proper_divisor_count(n) == divisor_count(n) - 1 (28: 5 == 5, measured); divisor_count is planned to 3 shapes. |
| `sympy.npartitions` | B4 | D-DUP | Deprecated since sympy 1.13 (SymPyDeprecationWarning: moved to sympy.functions.combinatorial.numbers.partition, measured in 1.14.0); sympy.partition is the kept spelling and is planned to 3 shapes (15.23). |
| `sympy.apart_list` | B2 | D-REVIEWED | Its print holds dummy symbols and Poly objects: (1, Poly(0, x, domain='ZZ'), [(Poly(_w**2 + _w - 2, _w, ...), Lambda(_a, _a/9 + 23/9), ...)]) (measured), which no DSL answer matches. sympy.apart (kept, 36 shapes) plus .coeff/sympy.fraction reads the constants. |
| `sympy.intervals` | B2 | D-REVIEWED | Its isolating intervals are algorithm output ([((-4, -3), 1), ((3, 4), 1)] for x^2 - 12, measured), not the bisection bracket the curriculum asks for (77.3, 77.10 halve a stated bracket). No host asks for 'an isolating interval'. |
| `sympy.piecewise_fold` | B2 | D-REVIEWED | It changes only the printed shape of an expression sympy.Piecewise (kept, 148 shapes) already evaluates; no curriculum question asks for a flattened piecewise form; 4 wild programs. |
| `sympy.kronecker_symbol` | B3 | D-REVIEWED | The Kronecker symbol extends Jacobi to even and negative moduli; no curriculum question uses an even modulus symbol, jacobi_symbol and legendre_symbol cover the odd cases (planned to 3 shapes each). 0 wild programs. |
| `sympy.is_mersenne_prime` | B3 | D-REVIEWED | is_mersenne_prime(n) is isprime(n) with n + 1 a power of 2; isprime (planned to 3 shapes) covers '2^p - 1 is prime'. 0 wild programs, no host. |
| `sympy.mersenne_prime_exponent` | B3 | D-REVIEWED | A lookup into the list of known Mersenne exponents, not a technique; 0 wild programs, no host. |
| `sympy.lucas` | B4 | D-REVIEWED | Lucas numbers appear only as power sums of the golden-ratio pair (lucas(10) = 123 = phi^10 + psi^10, measured); sympy.expand or a symmetric-function program computes those without the name. 0 wild programs. |
| `sympy.ilcm` | B3 | D-DUP | sympy.ilcm(a, b) == math.lcm(a, b) on integers; math.lcm is kept (7 shapes). The 4 raw crt_merge templates that call it move to math.lcm when they become op lanes (S3-PC: crt_merge has no emitter yet). |

Three calls the first draft dropped are kept, after measurement:
`sympy.Max` and `sympy.Min` (builtin `max`/`min` raise TypeError on a symbol; `ops/transcribe.py` emits them for `\max(a, b)`),
and `sympy.rf` (`ops/counting.py:518` emits `sympy.rf(k, n) / sympy.factorial(n)` for multisets).

### Calls whose hosts all need a ruling

Every host of these calls is in a Lean-only band or is a band-31+ stage with Lean lanes:

`sympy.Function`, `sympy.Max`, `sympy.Min`

Ruled 2026-10-06 (header): `sympy.Function` dropped; `sympy.Max` and `sympy.Min` got Python lanes beside the Lean lanes.

47 more calls have at least one such host and at least one host that is free to take Python.

## MP-1: per-call plan

### Bucket B1

#### `.as_integer_ratio`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix ac).

Question form: A reduced fraction read as its (numerator, denominator) pair.

1. 3.16 Reduced fraction m/n, find m + n (proposed) (c). Q: Write 1/6 + 1/4 as m/n in lowest terms. What is m + n?

   ```python
   from fractions import Fraction
   print(sum((Fraction(1, 6) + Fraction(1, 4)).as_integer_ratio()))
   ```

   stdout: `17`

2. 3.16 Reduced fraction m/n, find m + n (proposed) (c). Q: 0.375 = m/n in lowest terms. What is m + n?

   ```python
   from decimal import Decimal
   print(sum(Decimal('0.375').as_integer_ratio()))
   ```

   stdout: `11`

3. 4.3 Decimal to Fraction (a). Q: Work out 9.2 -> fraction?

   ```python
   from decimal import Decimal
   from fractions import Fraction
   print(Fraction(*Decimal('9.2').as_integer_ratio()))
   ```

   stdout: `46/5`

#### `.limit_denominator`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: The question bounds the denominator.

1. 4.13 Best rational approximation with a bounded denominator (proposed) (c). Q: Find the fraction closest to 3.14159 whose denominator is at most 10.

   ```python
   from fractions import Fraction
   print(Fraction('3.14159').limit_denominator(10))
   ```

   stdout: `22/7`

2. 4.13 Best rational approximation with a bounded denominator (proposed) (c). Q: Find the fraction closest to 355/113 whose denominator is at most 10.

   ```python
   from fractions import Fraction
   print(Fraction(355, 113).limit_denominator(10))
   ```

   stdout: `22/7`

3. 4.13 Best rational approximation with a bounded denominator (proposed) (c). Q: Find the fraction closest to 1/3 + 1/7 whose denominator is at most 5.

   ```python
   from fractions import Fraction
   print((Fraction(1, 3) + Fraction(1, 7)).limit_denominator(5))
   ```

   stdout: `1/2`

#### `itertools.cycle`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: The question states the repeating block; it asks for a digit or a digit sum.

1. 3.14.1 Repeating-decimal digits (proposed) (c). Q: 1/7 = 0.\overline{142857}. What is the 20th digit after the decimal point?

   ```python
   import itertools
   print(next(itertools.islice(itertools.cycle('142857'), 20 - 1, None)))
   ```

   stdout: `4`

2. 3.14.1 Repeating-decimal digits (proposed) (c). Q: 1/7 = 0.\overline{142857}. What is the sum of the first 20 digits after the decimal point?

   ```python
   import itertools
   print(sum(itertools.islice(itertools.cycle([1, 4, 2, 8, 5, 7]), 20)))
   ```

   stdout: `86`

3. 3.14.1 Repeating-decimal digits (proposed) (c). Q: 1/13 = 0.\overline{076923}. What is the 100th digit after the decimal point?

   ```python
   import itertools
   print(list(itertools.islice(itertools.cycle([0, 7, 6, 9, 2, 3]), 100))[-1])
   ```

   stdout: `9`

#### `math.ceil`

HEAD: 2 shape(s), stages 15.7 (2). Plan: 3 planned shapes, 3 with HEAD. Host type c (mix ac).

Question form: Pigeonhole bound or an explicit ceiling.

1. 15.7 Pigeonhole (a). Q: By the pigeonhole principle, what is the guaranteed fullest-box load for 29 objects in 9 boxes? (HEAD shape)

   ```python
   from fractions import Fraction
   import math
   print(math.ceil(Fraction(29, 9)))
   ```

   stdout: `4`

2. 15.7 Pigeonhole (a). Q: How many objects force some box to hold at least 4 when there are 9 boxes? (HEAD shape)

   ```python
   from fractions import Fraction
   import itertools
   import math
   print(next(N for N in itertools.count(1) if math.ceil(Fraction(N, 9)) >= 4))
   ```

   stdout: `28`

3. 4.12 Floor, ceiling, truncation, fractional part (proposed) (c). Q: Compute the ceiling of 29.417.

   ```python
   from decimal import Decimal
   import math
   print(math.ceil(Decimal('29.417')))
   ```

   stdout: `30`

#### `math.floor`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix ac).

Question form: A digit in a stated place, or an explicit floor.

1. 4.1 Decimal Place Value (a). Q: Work out the digit of 29.417 in the 10^{-2} place.

   ```python
   from decimal import Decimal
   import math
   print(math.floor(Decimal('29.417') * 10 ** 2) % 10)
   ```

   stdout: `1`

2. 4.12 Floor, ceiling, truncation, fractional part (proposed) (c). Q: Compute the floor of -7/2.

   ```python
   from fractions import Fraction
   import math
   print(math.floor(Fraction(-7, 2)))
   ```

   stdout: `-4`

3. 4.12 Floor, ceiling, truncation, fractional part (proposed) (c). Q: Compute the floor of -3.5.

   ```python
   from decimal import Decimal
   import math
   print(math.floor(Decimal('-3.5')))
   ```

   stdout: `-4`

#### `math.trunc`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: Truncation toward zero named by the question.

1. 4.12 Floor, ceiling, truncation, fractional part (proposed) (c). Q: Truncate -7/2 toward zero.

   ```python
   from fractions import Fraction
   import math
   print(math.trunc(Fraction(-7, 2)))
   ```

   stdout: `-3`

2. 4.12 Floor, ceiling, truncation, fractional part (proposed) (c). Q: Truncate -29.417 toward zero.

   ```python
   from decimal import Decimal
   import math
   print(math.trunc(Decimal('-29.417')))
   ```

   stdout: `-29`

3. 4.12 Floor, ceiling, truncation, fractional part (proposed) (c). Q: Truncate -sqrt(50) toward zero.

   ```python
   import math
   import sympy
   print(math.trunc(-sympy.sqrt(50)))
   ```

   stdout: `-7`

#### `sympy.cbrt`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix ac).

Question form: A cube root of a positive radicand.

Note: sympy.cbrt(-8) is the principal complex root; negative radicands go to sympy.real_root (6.11.5 pairs them). sympy.cbrt(-8) is the principal complex root, not -2; negative radicands go to sympy.real_root (6.11.5).

1. 6.11.2 Simplify Radicals (a). Q: Simplify the cube root of 40.

   ```python
   import sympy
   print(sympy.cbrt(40))
   ```

   stdout: `2*5**(1/3)`

2. 6.11.5 Odd roots, including negative radicands (proposed) (c). Q: Simplify the cube root of 40/27.

   ```python
   import sympy
   print(sympy.cbrt(sympy.Rational(40, 27)))
   ```

   stdout: `2*5**(1/3)/3`

3. 6.11.5 Odd roots, including negative radicands (proposed) (c). Q: Work out cbrt(5) * cbrt(25).

   ```python
   import sympy
   print(sympy.cbrt(5) * sympy.cbrt(25))
   ```

   stdout: `5`

#### `sympy.ceiling`

HEAD: 1 shape(s), stages 15.7 (1). Plan: 3 planned shapes, 3 with HEAD. Host type c (mix ac).

Question form: Ceiling of a rational, a root, or a logarithm the question states.

1. 15.7 Pigeonhole (a). Q: By pigeonhole, what is the guaranteed fullest-box load for 29 objects in 99 boxes? (HEAD shape)

   ```python
   import sympy
   print(sympy.ceiling(sympy.Rational(29, 99)))
   ```

   stdout: `1`

2. 4.12 Floor, ceiling, truncation, fractional part (proposed) (c). Q: Compute the ceiling of sqrt(50).

   ```python
   import sympy
   print(sympy.ceiling(sympy.sqrt(50)))
   ```

   stdout: `8`

3. 4.12 Floor, ceiling, truncation, fractional part (proposed) (c). Q: What is the least integer k with 2^k >= 1000?

   ```python
   import sympy
   print(sympy.ceiling(sympy.log(1000, 2)))
   ```

   stdout: `10`

#### `sympy.egyptian_fraction`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: The question names the greedy algorithm.

1. 3.17 Greedy Egyptian fractions (proposed) (c). Q: Write 5/6 as a sum of distinct unit fractions by the greedy algorithm; list the denominators.

   ```python
   import sympy
   print(sympy.egyptian_fraction(sympy.Rational(5, 6)))
   ```

   stdout: `[2, 3]`

2. 3.17 Greedy Egyptian fractions (proposed) (c). Q: By the greedy algorithm, how many unit fractions does 7/15 need?

   ```python
   import sympy
   print(len(sympy.egyptian_fraction(sympy.Rational(7, 15))))
   ```

   stdout: `3`

3. 3.17 Greedy Egyptian fractions (proposed) (c). Q: By the greedy algorithm, what is the largest denominator in the expansion of 4/13?

   ```python
   import sympy
   print(max(sympy.egyptian_fraction(sympy.Rational(4, 13))))
   ```

   stdout: `468`

#### `sympy.factorrat`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: A rational number written as signed prime powers.

Note: Evidence-thin (0 wild programs); keep only if 16.29 is built, else drop (D-REVIEWED).

1. 16.29 p-adic valuation of a rational number (proposed) (c). Q: Write 8/9 as a product of prime powers (exponent per prime).

   ```python
   import sympy
   print(sympy.factorrat(sympy.Rational(8, 9)))
   ```

   stdout: `{2: 3, 3: -2}`

2. 16.29 p-adic valuation of a rational number (proposed) (c). Q: Give v_3(8/9).

   ```python
   import sympy
   print(sympy.factorrat(sympy.Rational(8, 9)).get(3, 0))
   ```

   stdout: `-2`

3. 16.29 p-adic valuation of a rational number (proposed) (c). Q: How many distinct primes appear in 50/63?

   ```python
   import sympy
   print(len(sympy.factorrat(sympy.Rational(50, 63))))
   ```

   stdout: `4`

#### `sympy.floor`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix ac).

Question form: A digit, or an explicit floor of a rational or a root.

1. 4.1 Decimal Place Value (a). Q: Work out the digit of 29.417 in the 10^{-2} place.

   ```python
   import sympy
   print(sympy.floor(sympy.Rational(29417, 1000) * 10 ** 2) % 10)
   ```

   stdout: `1`

2. 4.12 Floor, ceiling, truncation, fractional part (proposed) (c). Q: Compute the floor of sqrt(50).

   ```python
   import sympy
   print(sympy.floor(sympy.sqrt(50)))
   ```

   stdout: `7`

3. 4.12 Floor, ceiling, truncation, fractional part (proposed) (c). Q: Compute the floor of -7/2.

   ```python
   import sympy
   print(sympy.floor(sympy.Rational(-7, 2)))
   ```

   stdout: `-4`

#### `sympy.frac`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: The fractional part {x} named by the question.

1. 4.12 Floor, ceiling, truncation, fractional part (proposed) (c). Q: Give the fractional part of 17/5.

   ```python
   import sympy
   print(sympy.frac(sympy.Rational(17, 5)))
   ```

   stdout: `2/5`

2. 4.12 Floor, ceiling, truncation, fractional part (proposed) (c). Q: Give the fractional part of sqrt(50).

   ```python
   import sympy
   print(sympy.frac(sympy.sqrt(50)))
   ```

   stdout: `-7 + 5*sqrt(2)`

3. 4.12 Floor, ceiling, truncation, fractional part (proposed) (c). Q: Give the fractional part of 3 sqrt(2).

   ```python
   import sympy
   print(sympy.frac(3 * sympy.sqrt(2)))
   ```

   stdout: `-4 + 3*sqrt(2)`

#### `sympy.Integer`

HEAD: 2 shape(s), stages 6.10.1 (1), 6.10.3 (1), 6.9.1 (1), 6.9.2 (1), 6.9.3 (1), 6.9.4 (1). Plan: 3 planned shapes, 3 with HEAD. Host type a (mix a).

Question form: Exponent laws on integer bases (no float, exact negative powers).

1. 6.9.1 Exponent Product/Quotient (a). Q: Express more simply 7^{-2}. (HEAD shape)

   ```python
   import sympy
   print(sympy.Integer(7) ** (-2))
   ```

   stdout: `1/49`

2. 6.10.1 Basic Logarithms (a). Q: Compute log_10((10^5)^{-5}). (HEAD shape)

   ```python
   import sympy
   print(sympy.log(sympy.Integer(100000) ** (-5), 10))
   ```

   stdout: `-25`

3. 6.9.1 Exponent Product/Quotient (a). Q: Express more simply 3^4 * 3^{-6}.

   ```python
   import sympy
   print(sympy.Integer(3) ** 4 * sympy.Integer(3) ** (-6))
   ```

   stdout: `1/9`

#### `sympy.Max`

Ruled 2026-10-06 (the maintainer): kept; Python op lanes in 65.5 and 66.4 (and the clamp of 66.3), built by W-API (header).

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: A symbolic maximum (hinge, ReLU): builtin max raises TypeError on a symbol (measured).

Note: sympy.minimum(sympy.Max(0, 1 - x), x) raises (gruntz TypeError on the real line, NotImplementedError on an Interval, measured): a Max lane reads the minimizer set with solveset, not with sympy.minimum.

1. 66.4 Subgradient Lite (b) [lean-lane-31+]. Q: Find the exact minimizer set for max(0, -2 - x).

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.solveset(sympy.Eq(sympy.Max(0, -2 - x), 0), x, sympy.S.Reals))
   ```

   stdout: `Interval(-2, oo)`

2. 66.4 Subgradient Lite (b) [lean-lane-31+]. Q: Evaluate the hinge max(0, 1 - x) at x = -3.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.Max(0, 1 - x).subs(x, -3))
   ```

   stdout: `4`

3. 66.4 Subgradient Lite (b) [lean-lane-31+]. Q: Where is the hinge max(0, 1 - x) positive?

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.solveset(sympy.Max(0, 1 - x) > 0, x, sympy.S.Reals))
   ```

   stdout: `Interval.open(-oo, 1)`

#### `sympy.Min`

Ruled 2026-10-06 (the maintainer): kept; built by W-API in 66.3 `boundary_no_stationary_min`, not in 65.5/66.4 (header). The examples below are the plan's, not drawn questions.

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: A symbolic minimum (tent, clipping): builtin min raises TypeError on a symbol.

Note: Thin evidence: no drawn question at HEAD contains \min(a, b); transcribe.py maps \min(a, b) to sympy.Min, so the name is reachable.

1. 65.5 Monotonicity Optimization (b) [lean-lane-31+]. Q: For [0, 4], compute max(min(x, 4 - x)).

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.maximum(sympy.Min(x, 4 - x), x, sympy.Interval(0, 4)))
   ```

   stdout: `2`

2. 66.4 Subgradient Lite (b) [lean-lane-31+]. Q: Find the set where min(x, 3) = 3.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.solveset(sympy.Eq(sympy.Min(x, 3), 3), x, sympy.S.Reals))
   ```

   stdout: `Interval(3, oo)`

3. 66.4 Subgradient Lite (b) [lean-lane-31+]. Q: Evaluate min(x, 4 - x) at x = 5.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.Min(x, 4 - x).subs(x, 5))
   ```

   stdout: `-1`

#### `sympy.real_root`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: An odd root of a negative number.

1. 6.11.5 Odd roots, including negative radicands (proposed) (c). Q: Give the real cube root of -54 in simplest form.

   ```python
   import sympy
   print(sympy.real_root(-54, 3))
   ```

   stdout: `-3*2**(1/3)`

2. 6.11.5 Odd roots, including negative radicands (proposed) (c). Q: Give the real cube root of -8/27.

   ```python
   import sympy
   print(sympy.real_root(sympy.Rational(-8, 27), 3))
   ```

   stdout: `-2/3`

3. 6.11.5 Odd roots, including negative radicands (proposed) (c). Q: Work out the real fifth root of -32 plus 3.

   ```python
   import sympy
   print(sympy.real_root(-32, 5) + 3)
   ```

   stdout: `1`

#### `sympy.root`

HEAD: 1 shape(s), stages 6.11.2 (1). Plan: 3 planned shapes, 3 with HEAD. Host type c (mix ac).

Question form: An n-th root, or a ratio from two terms of a geometric sequence.

1. 6.11.2 Simplify Radicals (a). Q: Simplify the cube root of 40. (HEAD shape)

   ```python
   import sympy
   print(sympy.root(40, 3))
   ```

   stdout: `2*5**(1/3)`

2. 6.15.3 Geometric Sequences (a). Q: A geometric sequence has a_1 = 5 and a_6 = 160. Find the ratio r.

   ```python
   import sympy
   print(sympy.root(sympy.Rational(160, 5), 6 - 1))
   ```

   stdout: `2`

3. 6.11.5 Odd roots, including negative radicands (proposed) (c). Q: Simplify the cube root of 8/27.

   ```python
   import sympy
   print(sympy.root(sympy.Rational(8, 27), 3))
   ```

   stdout: `2/3`

#### `sympy.sign`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: A sign decides a label (stability, root count, inequality direction).

1. 76.12 Stability Classes and System Verdict Asked (b). Q: A 1-D flow x'=g(x) has g=12+2x-2x^2 and equilibria -2,3. Classify each equilibrium, in order, as stable or unstable.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(['stable' if sympy.sign(sympy.diff(12 + 2 * x - 2 * x ** 2, x).subs(x, e)) < 0 else 'unstable' for e in [-2, 3]])
   ```

   stdout: `['unstable', 'stable']`

2. 12.11 Root Taxonomy and Degeneracy (b) [lean-band]. Q: How many real roots does 2x^2-1x-6=0 have (two_real / repeated / no_real)?

   ```python
   import sympy
   x = sympy.symbols('x')
   print({1: 'two_real', 0: 'repeated', -1: 'no_real'}[sympy.sign(sympy.discriminant(2 * x ** 2 - 1 * x - 6, x))])
   ```

   stdout: `two_real`

3. 44.5 Sign-Aware Denominator Gates (b). Q: Multiply a<b by m and give the resulting inequality. Inputs: a=-4, b=1 (a<b), multiplier m=-4.

   ```python
   import sympy
   print((-4 * -4, '<' if sympy.sign(-4) > 0 else '>', -4 * 1))
   ```

   stdout: `(16, '>', -4)`

### Bucket B2

#### `.args`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix ac).

Question form: Terms of a sum, or pieces of a solution set.

Note: The op table's solve_inequality, solve_compound, k_two_real_roots, k_no_real_roots raw templates call .args (S3-PC); those emitters are the (a) route.

1. 6.3.1 GCF Factoring (a). Q: Decompose 20x^3 + 28x^2?

   ```python
   import sympy
   x = sympy.symbols('x')
   p = 20 * x ** 3 + 28 * x ** 2
   g = sympy.gcd_list(p.args)
   print(g * sympy.expand(p / g))
   ```

   stdout: `4*x**2*(5*x + 7)`

2. 6.1.6 Polynomials as coefficient lists, collecting, degree (proposed) (c). Q: How many terms does (x + 1)^4 have when expanded?

   ```python
   import sympy
   x = sympy.symbols('x')
   print(len(sympy.expand((x + 1) ** 4).args))
   ```

   stdout: `5`

3. 6.12.5 Compound Inequality (OR) (a). Q: Find the root of 3y - 5 < -8 or 3y - 5 > 22? Give the number of disjoint pieces.

   ```python
   import sympy
   y = sympy.symbols('y')
   print(len(sympy.Union(sympy.solveset(3 * y - 5 < -8, y, sympy.S.Reals), sympy.solveset(3 * y - 5 > 22, y, sympy.S.Reals)).args))
   ```

   stdout: `2`

#### `.as_numer_denom`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix ac).

Question form: Numerator and denominator of an expression.

1. 3.16 Reduced fraction m/n, find m + n (proposed) (c). Q: Write 1/6 + 1/4 as m/n in lowest terms. What is m + n?

   ```python
   import sympy
   print(sum((sympy.Rational(1, 6) + sympy.Rational(1, 4)).as_numer_denom()))
   ```

   stdout: `17`

2. 6.8.3 Complex Rational Equations (a). Q: Clear the denominator and solve: -6/x + 6 = 4.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.solve(sympy.together(-6 / x + 6 - 4).as_numer_denom()[0], x))
   ```

   stdout: `[3]`

3. 6.17.3 Rational Function Features (a). Q: Obtain the horizontal asymptote of r(x) = (9x + 100)/(-9x)?

   ```python
   import sympy
   x = sympy.symbols('x')
   n, d = ((9 * x + 100) / (-9 * x)).as_numer_denom()
   print(sympy.LC(n, x) / sympy.LC(d, x))
   ```

   stdout: `-1`

#### `.doit`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix ab).

Question form: Evaluate an unevaluated Sum, Integral or Derivative.

1. 6.15.2 Arithmetic Series (a). Q: Return S_6 for 1 + -8 + ... (d = -9).

   ```python
   import sympy
   k = sympy.symbols('k')
   print(sympy.Sum(1 - 9 * (k - 1), (k, 1, 6)).doit())
   ```

   stdout: `-129`

2. 36.9 Definite Integrals (b). Q: Compute the definite integral via FTC: int_0^4 (2x - 1) dx.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.Integral(2 * x - 1, (x, 0, 4)).doit())
   ```

   stdout: `12`

3. 36.3 Derivative Power Rule (b). Q: Compute p'(x) by the power rule. Inputs: p(x)=-8x^2 - 6x - 1.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.Derivative(-8 * x ** 2 - 6 * x - 1, x).doit())
   ```

   stdout: `-16*x - 6`

#### `itertools.zip_longest`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix bc).

Question form: Coefficient lists of different lengths, added or subtracted term by term.

1. 39.10 Polynomial Arithmetic over Finite Fields (b). Q: Add the polynomials f and g over F_2 (low-endian coeffs): f=(0,1,1), g=(1,0,1,1).

   ```python
   import itertools
   print([(a + b) % 2 for a, b in itertools.zip_longest([0, 1, 1], [1, 0, 1, 1], fillvalue=0)])
   ```

   stdout: `[1, 1, 0, 1]`

2. 6.1.6 Polynomials as coefficient lists, collecting, degree (proposed) (c). Q: Add the polynomials with coefficient lists [1, 2, 3] and [5, 6], lowest degree first.

   ```python
   import itertools
   print([a + b for a, b in itertools.zip_longest([1, 2, 3], [5, 6], fillvalue=0)])
   ```

   stdout: `[6, 8, 3]`

3. 6.1.6 Polynomials as coefficient lists, collecting, degree (proposed) (c). Q: Subtract the coefficient list [5, 6] from [1, 2, 3], lowest degree first.

   ```python
   import itertools
   print([a - b for a, b in itertools.zip_longest([1, 2, 3], [5, 6], fillvalue=0)])
   ```

   stdout: `[-4, -4, 3]`

#### `sympy.all_roots`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix ab).

Question form: All roots of a polynomial with multiplicity.

1. 6.5.1 Quadratic Factor Simple (a). Q: Solve x^2 - 37x = 0.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.all_roots(x ** 2 - 37 * x))
   ```

   stdout: `[0, 37]`

2. 6.5.2 Quadratic Factor Leading (a). Q: Resolve the quadratic equation 11x^2 + 341x + 924 = 0.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.all_roots(11 * x ** 2 + 341 * x + 924))
   ```

   stdout: `[-28, -3]`

3. 12.2 Substitution Choice (b) [lean-band]. Q: Use u=x^2 to solve x^4-26x^2+25=0.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.all_roots(x ** 4 - 26 * x ** 2 + 25))
   ```

   stdout: `[-5, -1, 1, 5]`

#### `sympy.checksol`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix bc).

Question form: A proposed value is checked against an equation.

1. 5.12 Check a proposed solution (proposed) (c). Q: Does x = 2 satisfy 2x + 3 = 7? Answer satisfies or does not satisfy.

   ```python
   import sympy
   x = sympy.symbols('x')
   print('satisfies' if sympy.checksol(sympy.Eq(2 * x + 3, 7), {x: 2}) else 'does not satisfy')
   ```

   stdout: `satisfies`

2. 5.12 Check a proposed solution (proposed) (c). Q: Does (x, y) = (3, -2) satisfy y = 4x - 14 and 4x + 4y = 4? Answer satisfies or does not satisfy.

   ```python
   import sympy
   x, y = sympy.symbols('x y')
   print('satisfies' if sympy.checksol([sympy.Eq(y, 4 * x - 14), sympy.Eq(4 * x + 4 * y, 4)], {x: 3, y: -2}) else 'does not satisfy')
   ```

   stdout: `satisfies`

3. 26.11 Vieta Formulas Atom (b) [lean-band]. Q: Given roots 6 and 38 of x^2-44x+228=0, verify both roots.

   ```python
   import sympy
   x = sympy.symbols('x')
   print('verified' if all(sympy.checksol(x ** 2 - 44 * x + 228, x, r) for r in [6, 38]) else 'rejected')
   ```

   stdout: `verified`

#### `sympy.cofactors`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type a (mix a).

Question form: Reduce by the greatest common factor.

1. 6.7.1 Rational Simplify (a). Q: Express more simply (x^2 - 100)/(x - 10).

   ```python
   import sympy
   x = sympy.symbols('x')
   g, p, q = sympy.cofactors(x ** 2 - 100, x - 10)
   print(p / q)
   ```

   stdout: `x + 10`

2. 6.7.1 Rational Simplify (a). Q: Express more simply (x^2 + 5x + 6)/(x^2 + 7x + 10).

   ```python
   import sympy
   x = sympy.symbols('x')
   g, p, q = sympy.cofactors(x ** 2 + 5 * x + 6, x ** 2 + 7 * x + 10)
   print(p / q)
   ```

   stdout: `(x + 3)/(x + 5)`

3. 3.1.1 Simplification (2-digit) (a). Q: Express more simply 18/92.

   ```python
   import sympy
   g, p, q = sympy.cofactors(18, 92)
   print(sympy.Rational(p, q))
   ```

   stdout: `9/46`

#### `sympy.collect`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: The question asks for a polynomial in one letter with coefficients in another.

1. 6.1.6 Polynomials as coefficient lists, collecting, degree (proposed) (c). Q: Write x^2 y + 3x^2 - xy + 2y as a polynomial in x.

   ```python
   import sympy
   x, y = sympy.symbols('x y')
   print(sympy.collect(x ** 2 * y + 3 * x ** 2 - x * y + 2 * y, x))
   ```

   stdout: `x**2*(y + 3) - x*y + 2*y`

2. 6.1.6 Polynomials as coefficient lists, collecting, degree (proposed) (c). Q: Expand (x + a)(x + b) and group by powers of x.

   ```python
   import sympy
   x, a, b = sympy.symbols('x a b')
   print(sympy.collect(sympy.expand((x + a) * (x + b)), x))
   ```

   stdout: `a*b + x**2 + x*(a + b)`

3. 6.1.6 Polynomials as coefficient lists, collecting, degree (proposed) (c). Q: Write a x + b x - a y + 2 b y grouped by x and y.

   ```python
   import sympy
   a, b, x, y = sympy.symbols('a b x y')
   print(sympy.collect(a * x + b * x - a * y + 2 * b * y, [x, y]))
   ```

   stdout: `x*(a + b) + y*(-a + 2*b)`

#### `sympy.conjugate`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: Conjugates: conjugate roots, |z - c|^2, dividing by a complex number.

1. 73.14 Conjugate-Pair Forcing Asked (New Instance) (b). Q: p(x)=x^2-(-10)x+74 has root -5-7i. Is the conjugate of the root also a root? Answer conj_forced or not_forced.

   ```python
   import sympy
   x = sympy.symbols('x')
   print('conj_forced' if sympy.expand((x ** 2 + 10 * x + 74).subs(x, sympy.conjugate(-5 - 7 * sympy.I))) == 0 else 'not_forced')
   ```

   stdout: `conj_forced`

2. 73.13 Circle/Line Membership Asked (b). Q: Let z=3/2 i. Find |z-(3+0i)|^2.

   ```python
   import sympy
   print(sympy.expand((sympy.Rational(3, 2) * sympy.I - 3) * sympy.conjugate(sympy.Rational(3, 2) * sympy.I - 3)))
   ```

   stdout: `45/4`

3. 73.15 Mobius Value-or-Pole Asked (b). Q: Let w=(1+i)/(1+2i). Find w in the form a+bi by multiplying by the conjugate.

   ```python
   import sympy
   print(sympy.expand((1 + sympy.I) * sympy.conjugate(1 + 2 * sympy.I)) / sympy.expand((1 + 2 * sympy.I) * sympy.conjugate(1 + 2 * sympy.I)))
   ```

   stdout: `3/5 - I/5`

#### `sympy.count_roots`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix bc).

Question form: The question asks how many real roots (on the line or in an interval).

Note: count_roots counts distinct roots (x^2-2x+1 gives 1, measured), which matches the repeated label. count_roots counts distinct roots (x**2 - 2*x + 1 gives 1, measured), which matches the 'repeated' label.

1. 12.11 Root Taxonomy and Degeneracy (b) [lean-band]. Q: How many real roots does 2x^2-1x-6=0 have (two_real / repeated / no_real)?

   ```python
   import sympy
   x = sympy.symbols('x')
   print({2: 'two_real', 1: 'repeated', 0: 'no_real'}[sympy.count_roots(2 * x ** 2 - 1 * x - 6)])
   ```

   stdout: `two_real`

2. 6.19.3 Real roots in an interval (proposed) (c). Q: How many real roots of x^3 - 3x + 1 lie in [0, 2]?

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.count_roots(x ** 3 - 3 * x + 1, 0, 2))
   ```

   stdout: `2`

3. 6.19.3 Real roots in an interval (proposed) (c). Q: How many distinct real roots does x^4 - 5x^2 + 4 have?

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.count_roots(x ** 4 - 5 * x ** 2 + 4))
   ```

   stdout: `4`

#### `sympy.degree`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix bc).

Question form: Degree in a named variable (big-O, homogeneity, product degree).

1. 74.19 Big-O Witness Asked (b). Q: A polynomial p(n) has coefficients (ascending) 5,1. Is p(n) O(n^2)? Answer yes or no.

   ```python
   import sympy
   n = sympy.symbols('n')
   print('yes' if sympy.degree(5 + 1 * n, n) <= 2 else 'no')
   ```

   stdout: `yes`

2. 13.14 Homogenization (b) [lean-band]. Q: For f(x,y)=4x^2+4xy, determine its homogeneity degree.

   ```python
   import sympy
   x, y, t = sympy.symbols('x y t')
   print(sympy.degree(sympy.expand((4 * x ** 2 + 4 * x * y).subs({x: t * x, y: t * y}, simultaneous=True)), t))
   ```

   stdout: `2`

3. 6.1.6 Polynomials as coefficient lists, collecting, degree (proposed) (c). Q: What is the degree of (x + 1)^3 (x - 2)?

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.degree((x + 1) ** 3 * (x - 2), x))
   ```

   stdout: `4`

#### `sympy.exp`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix ab).

Question form: Natural exponentials in equations and models.

Note: sympy.solve over a plain symbol returns the complex root log(5)/2 + I*pi as well (measured); the symbol must be declared real=True, or use solveset over S.Reals.

1. 6.10.6 Natural Exponential Eq (a). Q: Find the root of 2e^(2y) = 10?

   ```python
   import sympy
   y = sympy.symbols('y', real=True)
   print(sympy.solve(sympy.Eq(2 * sympy.exp(2 * y), 10), y))
   ```

   stdout: `[log(5)/2]`

2. 76.15 Logistic Constant Asked (b). Q: A population follows P(t)=26/(1+C e^(-t/2)) with P(0)=17. Find C.

   ```python
   import sympy
   C, t = sympy.symbols('C t')
   print(sympy.solve(sympy.Eq((26 / (1 + C * sympy.exp(-sympy.Rational(1, 2) * t))).subs(t, 0), 17), C))
   ```

   stdout: `[9/17]`

3. 76.9 Separable ODE Slope Asked (b). Q: y=e^p(x) with p(x)=-3x-3x^2 solves y'=p'(x)y. Find y'(-1).

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.diff(sympy.exp(-3 * x - 3 * x ** 2), x).subs(x, -1))
   ```

   stdout: `3`

#### `sympy.expand_log`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: Split a log of a product, quotient or power (letters declared positive).

1. 6.10.7 Log laws in both directions (proposed) (c). Q: Expand log(x^2 y) into a sum of logs (x, y > 0).

   ```python
   import sympy
   x, y = sympy.symbols('x y', positive=True)
   print(sympy.expand_log(sympy.log(x ** 2 * y)))
   ```

   stdout: `2*log(x) + log(y)`

2. 6.10.7 Log laws in both directions (proposed) (c). Q: Expand log(x / y^3) (x, y > 0).

   ```python
   import sympy
   x, y = sympy.symbols('x y', positive=True)
   print(sympy.expand_log(sympy.log(x / y ** 3)))
   ```

   stdout: `log(x) - 3*log(y)`

3. 6.10.7 Log laws in both directions (proposed) (c). Q: Expand log(sqrt(x) y) (x, y > 0).

   ```python
   import sympy
   x, y = sympy.symbols('x y', positive=True)
   print(sympy.expand_log(sympy.log(sympy.sqrt(x) * y)))
   ```

   stdout: `log(x)/2 + log(y)`

#### `sympy.factor_list`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix bc).

Question form: Irreducible factors with multiplicities.

1. 12.11 Root Taxonomy and Degeneracy (b) [lean-band]. Q: Does 4x^2-4x+1 have a repeated root? Answer repeated or distinct.

   ```python
   import sympy
   x = sympy.symbols('x')
   print('repeated' if max(m for _, m in sympy.factor_list(4 * x ** 2 - 4 * x + 1)[1]) > 1 else 'distinct')
   ```

   stdout: `repeated`

2. 6.3.9 Factor lists and content (proposed) (c). Q: List the irreducible factors of 2x^3 - 8x with their multiplicities.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.factor_list(2 * x ** 3 - 8 * x))
   ```

   stdout: `(2, [(x - 2, 1), (x, 1), (x + 2, 1)])`

3. 6.3.9 Factor lists and content (proposed) (c). Q: How many distinct irreducible factors does x^4 - 1 have over the rationals?

   ```python
   import sympy
   x = sympy.symbols('x')
   print(len(sympy.factor_list(x ** 4 - 1)[1]))
   ```

   stdout: `3`

#### `sympy.factor_terms`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type a (mix a).

Question form: Factor out the greatest common factor.

1. 6.3.1 GCF Factoring (a). Q: Decompose 20x^3 + 28x^2?

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.factor_terms(20 * x ** 3 + 28 * x ** 2))
   ```

   stdout: `4*x**2*(5*x + 7)`

2. 6.3.1 GCF Factoring (a). Q: Factor out the greatest common factor of 6x^2 y + 9xy.

   ```python
   import sympy
   x, y = sympy.symbols('x y')
   print(sympy.factor_terms(6 * x ** 2 * y + 9 * x * y))
   ```

   stdout: `3*x*y*(2*x + 3)`

3. 6.3.1 GCF Factoring (a). Q: Factor out the greatest common factor of 1/2 x + 3/2.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.factor_terms(sympy.Rational(1, 2) * x + sympy.Rational(3, 2)))
   ```

   stdout: `(x + 3)/2`

#### `sympy.fraction`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix ac).

Question form: Numerator and denominator of a combined fraction.

1. 3.16 Reduced fraction m/n, find m + n (proposed) (c). Q: Write 1/6 + 1/4 as m/n in lowest terms. What is m + n?

   ```python
   import sympy
   print(sum(sympy.fraction(sympy.Rational(1, 6) + sympy.Rational(1, 4))))
   ```

   stdout: `17`

2. 6.7.4 Rational Add/Sub Diff Denom (a). Q: Work out 8/(x - 7) - 8/(x + 1)?

   ```python
   import sympy
   x = sympy.symbols('x')
   n, d = sympy.fraction(sympy.together(8 / (x - 7) - 8 / (x + 1)))
   print(n / sympy.expand(d))
   ```

   stdout: `64/(x**2 - 6*x - 7)`

3. 6.17.3 Rational Function Features (a). Q: Obtain the horizontal asymptote of r(x) = (9x + 100)/(-9x)?

   ```python
   import sympy
   x = sympy.symbols('x')
   n, d = sympy.fraction((9 * x + 100) / (-9 * x))
   print(sympy.LC(n, x) / sympy.LC(d, x))
   ```

   stdout: `-1`

#### `sympy.Function`

Ruled 2026-10-06 (the maintainer): dropped from the manifest (D-LEANHOST); the compiler refuses the declaration path (`undefined_function`). The examples below are not built.

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: A functional equation solved by substitution (undefined function f).

Note: Every natural host is band 14 (Lean-only by STYLE §6.1); see the open questions.

1. 14.1 Plug Identity Values (b) [lean-band]. Q: For all real x, f(x)+f(0)=x+12. Find f(0).

   ```python
   import sympy
   x = sympy.symbols('x')
   f = sympy.Function('f')
   print(sympy.solve(sympy.Eq(f(x) + f(0), x + 12).subs(x, 0), f(0)))
   ```

   stdout: `[6]`

2. 14.9 Substitution Dependency Graph (b) [lean-band]. Q: Use the substitution law f(x+y)=f(x)+3y with f(0)=-1 to evaluate f(-9).

   ```python
   import sympy
   x, y = sympy.symbols('x y')
   f = sympy.Function('f')
   print(sympy.solve(sympy.Eq(f(x + y), f(x) + 3 * y).subs({x: 0, y: -9}).subs(f(0), -1), f(-9)))
   ```

   stdout: `[-28]`

3. 14.13 Domain-Specific FE (b) [lean-band]. Q: f(xy)=f(x)+f(y) and f(2)=-7. Find f(8).

   ```python
   import sympy
   x, y = sympy.symbols('x y')
   f = sympy.Function('f')
   e = sympy.Eq(f(x * y), f(x) + f(y))
   print(sympy.solve([e.subs({x: 2, y: 2}), e.subs({x: 4, y: 2}), sympy.Eq(f(2), -7)], [f(4), f(8), f(2)])[f(8)])
   ```

   stdout: `-21`

#### `sympy.gcd_list`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix ac).

Question form: GCD of a list of polynomials (or of the terms of one polynomial).

1. 6.7.5 Polynomial GCD and LCM (proposed) (c). Q: Find the GCD of x^2 - 1, x^3 - x and x^2 + x.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.gcd_list([x ** 2 - 1, x ** 3 - x, x ** 2 + x]))
   ```

   stdout: `x + 1`

2. 6.3.1 GCF Factoring (a). Q: Decompose 20x^3 + 28x^2?

   ```python
   import sympy
   x = sympy.symbols('x')
   p = 20 * x ** 3 + 28 * x ** 2
   g = sympy.gcd_list(p.args)
   print(g * sympy.expand(p / g))
   ```

   stdout: `4*x**2*(5*x + 7)`

3. 6.7.5 Polynomial GCD and LCM (proposed) (c). Q: Find the GCD of 6x^2 y, 9x y^2 and 15x^3 y^3.

   ```python
   import sympy
   x, y = sympy.symbols('x y')
   print(sympy.gcd_list([6 * x ** 2 * y, 9 * x * y ** 2, 15 * x ** 3 * y ** 3]))
   ```

   stdout: `3*x*y`

#### `sympy.ground_roots`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix ab).

Question form: Rational (integer) roots of a polynomial.

1. 12.7 Polynomial Root Constraints (b) [lean-band]. Q: Find all integer roots of P(x)=x^3-21x-20 using one certified divisor at a time.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.FiniteSet(*sympy.ground_roots(x ** 3 - 21 * x - 20)))
   ```

   stdout: `{-4, -1, 5}`

2. 6.5.1 Quadratic Factor Simple (a). Q: Solve x^2 - 37x = 0.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sorted(sympy.ground_roots(x ** 2 - 37 * x)))
   ```

   stdout: `[0, 37]`

3. 6.5.2 Quadratic Factor Leading (a). Q: Resolve the quadratic equation 11x^2 + 341x + 924 = 0.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sorted(sympy.ground_roots(11 * x ** 2 + 341 * x + 924)))
   ```

   stdout: `[-28, -3]`

#### `sympy.horner`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix bc).

Question form: The question names Horner (nested) form or Horner evaluation.

1. 6.4.4 Horner form (proposed) (c). Q: Write x^3 - 6x^2 + 11x - 6 in Horner (nested) form.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.horner(x ** 3 - 6 * x ** 2 + 11 * x - 6))
   ```

   stdout: `x*(x*(x - 6) + 11) - 6`

2. 6.4.4 Horner form (proposed) (c). Q: Evaluate 2x^4 - 3x^3 + x - 5 at x = 3 by Horner's rule.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.horner(2 * x ** 4 - 3 * x ** 3 + x - 5).subs(x, 3))
   ```

   stdout: `79`

3. 12.10 Polynomial Division / Remainder Chains (b) [lean-band]. Q: What is the remainder of -7x^2-4x-9 divided by x-2?

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.horner(-7 * x ** 2 - 4 * x - 9).subs(x, 2))
   ```

   stdout: `-45`

#### `sympy.I`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: Complex arithmetic written with i.

1. 73.9 Gaussian-Rational Expression Value Asked (b). Q: Let w=(-3-3i)(3+2i)+(-3-4i). Find w.

   ```python
   import sympy
   print(sympy.expand((-3 - 3 * sympy.I) * (3 + 2 * sympy.I) + (-3 - 4 * sympy.I)))
   ```

   stdout: `-6 - 19*I`

2. 73.10 De Moivre Power Asked (b). Q: Let z=-3-1i. Find z^2.

   ```python
   import sympy
   print(sympy.expand((-3 - 1 * sympy.I) ** 2))
   ```

   stdout: `8 + 6*I`

3. 49.1 Complex Rotation Geometry (b). Q: Multiply z by the unit w. Inputs: z=-4+3i, w=0+1i.

   ```python
   import sympy
   print(sympy.expand((-4 + 3 * sympy.I) * (0 + 1 * sympy.I)))
   ```

   stdout: `-3 - 4*I`

#### `sympy.im`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: Imaginary parts: real-coefficient checks and moduli.

1. 73.14 Conjugate-Pair Forcing Asked (New Instance) (b). Q: Let p(x)=16-40i+(11-7i)x+x^2. Are p's coefficients all real? Answer real or not_real.

   ```python
   import sympy
   print('real' if all(sympy.im(c) == 0 for c in [16 - 40 * sympy.I, 11 - 7 * sympy.I, 1]) else 'not_real')
   ```

   stdout: `not_real`

2. 11.18 Complex Plane Notation Bridge (b) [lean-band]. Q: For z=-8-6i, compute the modulus.

   ```python
   import sympy
   print(sympy.sqrt(sympy.re(-8 - 6 * sympy.I) ** 2 + sympy.im(-8 - 6 * sympy.I) ** 2))
   ```

   stdout: `10`

3. 73.1 Complex Arithmetic (b). Q: Give the imaginary part of (-3-3i)(3+2i)+(-3-4i).

   ```python
   import sympy
   print(sympy.im((-3 - 3 * sympy.I) * (3 + 2 * sympy.I) + (-3 - 4 * sympy.I)))
   ```

   stdout: `-19`

#### `sympy.interpolate`

HEAD: 2 shape(s), stages 6.15.1 (1), 6.15.2 (1). Plan: 3 planned shapes, 3 with HEAD. Host type b (mix ab).

Question form: A polynomial fitted through values the question defines.

1. 6.15.1 Arithmetic Sequences (a). Q: Find a_9 for 8, 7, 6, 5, .... (HEAD shape)

   ```python
   import sympy
   print(sympy.interpolate([8, 7, 6, 5], 9))
   ```

   stdout: `0`

2. 6.15.2 Arithmetic Series (a). Q: Return S_11 for 10 + 9 + .... (HEAD shape)

   ```python
   import sympy
   print(sum(sympy.interpolate([10, 9], k) for k in range(1, 11 + 1)))
   ```

   stdout: `55`

3. 34.16 Weak Induction: Closed-Form Certification (b). Q: S(1)=4, S(k+1)=S(k)+(4+2k). Find S as a polynomial in n.

   ```python
   import sympy
   n = sympy.symbols('n')
   print(sympy.expand(sympy.interpolate([4, 4 + (4 + 2 * 1), 4 + (4 + 2 * 1) + (4 + 2 * 2)], n)))
   ```

   stdout: `n**2 + 3*n`

#### `sympy.Interval`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix bc).

Question form: A domain or an interval the question states.

1. 72.16 Extreme Value Min/Max Asked (b). Q: Let f(x)=-3-3x+x^3 on [-2,2]. Find max f.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.maximum(-3 - 3 * x + x ** 3, x, sympy.Interval(-2, 2)))
   ```

   stdout: `-1`

2. 6.12.6 Membership and overlap of solution sets (proposed) (c). Q: Is 3/2 in the interval [1, 2]? Answer yes or no.

   ```python
   import sympy
   print('yes' if sympy.Contains(sympy.Rational(3, 2), sympy.Interval(1, 2)) else 'no')
   ```

   stdout: `yes`

3. 63.10 Periods of trig functions (proposed) (c). Q: Solve sin(x) = 1/2 for x in [0, 2pi).

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.solveset(sympy.Eq(sympy.sin(x), sympy.Rational(1, 2)), x, sympy.Interval(0, 2 * sympy.pi, right_open=True)))
   ```

   stdout: `{pi/6, 5*pi/6}`

#### `sympy.logcombine`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: Combine a sum of logs into one log (letters declared positive).

1. 6.10.7 Log laws in both directions (proposed) (c). Q: Combine log(x) + 2 log(y) into a single log (x, y > 0).

   ```python
   import sympy
   x, y = sympy.symbols('x y', positive=True)
   print(sympy.logcombine(sympy.log(x) + 2 * sympy.log(y)))
   ```

   stdout: `log(x*y**2)`

2. 6.10.7 Log laws in both directions (proposed) (c). Q: Combine log(x) - log(y) into a single log (x, y > 0).

   ```python
   import sympy
   x, y = sympy.symbols('x y', positive=True)
   print(sympy.logcombine(sympy.log(x) - sympy.log(y)))
   ```

   stdout: `log(x/y)`

3. 6.10.7 Log laws in both directions (proposed) (c). Q: Combine 3 log(x) - log(y)/2 into a single log (x, y > 0).

   ```python
   import sympy
   x, y = sympy.symbols('x y', positive=True)
   print(sympy.logcombine(3 * sympy.log(x) - sympy.log(y) / 2))
   ```

   stdout: `log(x**3/sqrt(y))`

#### `sympy.monic`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix bc).

Question form: A polynomial normalized to leading coefficient 1.

1. 7.4 Vieta Root Transformations (b). Q: Let alpha, beta be roots of x^2 - 1,100x + 100,000 = 0. Obtain the monic equation with roots -5 alpha and -5 beta.

   ```python
   import sympy
   x, z = sympy.symbols('x z')
   print(sympy.monic(sympy.expand((x ** 2 - 1100 * x + 100000).subs(x, z / -5)), z))
   ```

   stdout: `z**2 + 5500*z + 2500000`

2. 7.4 Vieta Root Transformations (b). Q: Let alpha, beta be roots of 2x^2 - 6x + 1 = 0. Obtain the monic equation with roots 1/alpha and 1/beta.

   ```python
   import sympy
   x, z = sympy.symbols('x z')
   print(sympy.monic(sympy.expand(z ** 2 * (2 * x ** 2 - 6 * x + 1).subs(x, 1 / z)), z))
   ```

   stdout: `z**2 - 6*z + 2`

3. 6.3.9 Factor lists and content (proposed) (c). Q: Write 3x^2 - 6x + 9 in monic form.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.monic(3 * x ** 2 - 6 * x + 9, x))
   ```

   stdout: `x**2 - 2*x + 3`

#### `sympy.Ne`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: A condition 'not equal' inside a piecewise answer or a domain.

1. 7.6 Parameter Case Splits (b). Q: Obtain the solution in x of x/(m) = 7 for every real parameter m?

   ```python
   import sympy
   m = sympy.symbols('m')
   print(sympy.Piecewise((7 * m, sympy.Ne(m, 0)), (sympy.EmptySet, True)))
   ```

   stdout: `Piecewise((7*m, Ne(m, 0)), (EmptySet, True))`

2. 12.5 Parameter Cases (b) [lean-band]. Q: Give the generic solution and the exceptional m for (m+7)x=m^2-49.

   ```python
   import sympy
   m, x = sympy.symbols('m x')
   print(sympy.Piecewise((sympy.cancel((m ** 2 - 49) / (m + 7)), sympy.Ne(m + 7, 0)), (sympy.S.Reals, True)))
   ```

   stdout: `Piecewise((m - 7, Ne(m, -7)), (Reals, True))`

3. 5.11.3 Function Domain (b). Q: Determine all valid inputs for G(x) = 5/(x + 99)?

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.solveset(sympy.Ne(x + 99, 0), x, sympy.S.Reals))
   ```

   stdout: `Union(Interval.open(-oo, -99), Interval.open(-99, oo))`

#### `sympy.nonlinsolve`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: A nonlinear system solved for all its solutions.

1. 7.3 Symmetric Expressions (b). Q: The pair x,y has sum 4 and product 0. Obtain the value of x^3 + y^3?

   ```python
   import sympy
   x, y = sympy.symbols('x y')
   print(sympy.FiniteSet(*(a ** 3 + b ** 3 for a, b in sympy.nonlinsolve([x + y - 4, x * y], [x, y]))))
   ```

   stdout: `{64}`

2. 67.1 Equality Constraints and Lagrange Multipliers (b). Q: Lagrange equality constraints: max xy subject to x+y=20. Return the stationary point.

   ```python
   import sympy
   x, y, l = sympy.symbols('x y l')
   print(sympy.nonlinsolve([y - l, x - l, x + y - 20], [x, y, l]))
   ```

   stdout: `{(10, 10, 10)}`

3. 17.2 Geometry vs Algebraization (b) [lean-band]. Q: For circle x^2+y^2=169 and y=0, give the intersection count.

   ```python
   import sympy
   x, y = sympy.symbols('x y')
   print(len(sympy.nonlinsolve([x ** 2 + y ** 2 - 169, y], [x, y])))
   ```

   stdout: `2`

#### `sympy.numer`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix ac).

Question form: Numerator of a combined fraction (clearing denominators).

1. 3.16 Reduced fraction m/n, find m + n (proposed) (c). Q: Write 1/6 + 1/4 as m/n in lowest terms. What is m + n?

   ```python
   import sympy
   r = sympy.Rational(1, 6) + sympy.Rational(1, 4)
   print(sympy.numer(r) + sympy.denom(r))
   ```

   stdout: `17`

2. 6.8.3 Complex Rational Equations (a). Q: Clear the denominator and solve: -6/x + 6 = 4.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.solve(sympy.numer(sympy.together(-6 / x + 6 - 4)), x))
   ```

   stdout: `[3]`

3. 6.18.2 Rational Sign Charts (a). Q: Find the critical points of (n + 2)/(n + 11) < 0 where the numerator vanishes.

   ```python
   import sympy
   n = sympy.symbols('n')
   print(sympy.solve(sympy.numer((n + 2) / (n + 11)), n))
   ```

   stdout: `[-2]`

#### `sympy.powsimp`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: Combine powers with a common exponent or common base (symbolic exponents).

1. 6.9.5 Exponent laws with symbolic exponents (proposed) (c). Q: Combine 2^n * 3^n into a single power.

   ```python
   import sympy
   n = sympy.symbols('n')
   print(sympy.powsimp(2 ** n * 3 ** n))
   ```

   stdout: `6**n`

2. 6.9.5 Exponent laws with symbolic exponents (proposed) (c). Q: Combine x^a y^a into a single power (x, y > 0).

   ```python
   import sympy
   x, y = sympy.symbols('x y', positive=True)
   a = sympy.symbols('a')
   print(sympy.powsimp(x ** a * y ** a))
   ```

   stdout: `(x*y)**a`

3. 6.9.5 Exponent laws with symbolic exponents (proposed) (c). Q: Combine 5^(2n) * 2^(2n) into a single power.

   ```python
   import sympy
   n = sympy.symbols('n')
   print(sympy.powsimp(5 ** (2 * n) * 2 ** (2 * n)))
   ```

   stdout: `100**n`

#### `sympy.primitive`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: Content and primitive part of an integer polynomial.

1. 6.3.9 Factor lists and content (proposed) (c). Q: Write 6x^2 + 9x + 12 as (content, primitive part).

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.primitive(6 * x ** 2 + 9 * x + 12))
   ```

   stdout: `(3, 2*x**2 + 3*x + 4)`

2. 6.3.9 Factor lists and content (proposed) (c). Q: Give the content of 10x^3 - 15x + 25.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.primitive(10 * x ** 3 - 15 * x + 25)[0])
   ```

   stdout: `5`

3. 6.3.9 Factor lists and content (proposed) (c). Q: Give the primitive part of 12x^2 - 18.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.primitive(12 * x ** 2 - 18)[1])
   ```

   stdout: `2*x**2 - 3`

#### `sympy.product`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: A product with explicit index bounds.

1. 6.15.6 Finite products (proposed) (c). Q: Evaluate the product of (1 - 1/k^2) for k = 2 to 10.

   ```python
   import sympy
   k = sympy.symbols('k')
   print(sympy.product(1 - 1 / k ** 2, (k, 2, 10)))
   ```

   stdout: `11/20`

2. 6.15.6 Finite products (proposed) (c). Q: Write 2^1 * 2^2 * ... * 2^n as a single power of 2.

   ```python
   import sympy
   k, n = sympy.symbols('k n')
   print(sympy.product(2 ** k, (k, 1, n)))
   ```

   stdout: `2**(n*(n + 1)/2)`

3. 6.15.6 Finite products (proposed) (c). Q: Evaluate the product of (2k - 1) for k = 1 to 5.

   ```python
   import sympy
   k = sympy.symbols('k')
   print(sympy.product(2 * k - 1, (k, 1, 5)))
   ```

   stdout: `945`

#### `sympy.radsimp`

HEAD: 1 shape(s), stages 6.11.4 (1). Plan: 3 planned shapes, 3 with HEAD. Host type b (mix ab).

Question form: Rationalize a denominator with a conjugate.

1. 6.11.4 Rationalize Denominators (a). Q: Reduce 13/(11 + sqrt(61)) exactly. (HEAD shape)

   ```python
   import sympy
   print(sympy.radsimp(13 / (11 + sympy.sqrt(61))))
   ```

   stdout: `(143 - 13*sqrt(61))/60`

2. 6.11.4 Rationalize Denominators (a). Q: Reduce 8/(sqrt(5) + sqrt(3)) exactly.

   ```python
   import sympy
   print(sympy.radsimp(8 / (sympy.sqrt(5) + sympy.sqrt(3))))
   ```

   stdout: `-4*sqrt(3) + 4*sqrt(5)`

3. 12.6 Rationalization and Conjugates (b) [lean-band]. Q: Simplify sqrt(7)/(3 - sqrt(7)) by multiplying by the conjugate.

   ```python
   import sympy
   print(sympy.radsimp(sympy.sqrt(7) / (3 - sympy.sqrt(7))))
   ```

   stdout: `(7 + 3*sqrt(7))/2`

#### `sympy.re`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: Real parts: lines in the complex plane, moduli.

1. 73.13 Circle/Line Membership Asked (b). Q: Let z=3/2 i. Decide whether Re((2-1i)z)=3/2. Answer on_line or off_line.

   ```python
   import sympy
   print('on_line' if sympy.re((2 - 1 * sympy.I) * (sympy.Rational(3, 2) * sympy.I)) == sympy.Rational(3, 2) else 'off_line')
   ```

   stdout: `on_line`

2. 11.18 Complex Plane Notation Bridge (b) [lean-band]. Q: For z=-8-6i, compute the modulus.

   ```python
   import sympy
   print(sympy.sqrt(sympy.re(-8 - 6 * sympy.I) ** 2 + sympy.im(-8 - 6 * sympy.I) ** 2))
   ```

   stdout: `10`

3. 73.5 Circles and Lines (b). Q: Let z=-2. Give Re((3+0i)z).

   ```python
   import sympy
   print(sympy.re((3 + 0 * sympy.I) * -2))
   ```

   stdout: `-6`

#### `sympy.reduce_inequalities`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type a (mix a).

Question form: Linear, compound or absolute-value inequalities in one letter.

1. 6.12.1 Linear Inequalities (a). Q: Find the root of 3x - 16 > -37?

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.reduce_inequalities(3 * x - 16 > -37, x))
   ```

   stdout: `(-7 < x) & (x < oo)`

2. 6.12.4 Compound Inequality (AND) (a). Q: Find the root of -12 < 5y - 7 < 28?

   ```python
   import sympy
   y = sympy.symbols('y')
   print(sympy.reduce_inequalities([5 * y - 7 > -12, 5 * y - 7 < 28], y))
   ```

   stdout: `(-1 < y) & (y < 7)`

3. 6.12.3 Absolute Value Inequalities (a). Q: Find the root of |x + 1| < 3?

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.reduce_inequalities(sympy.Abs(x + 1) < 3, x))
   ```

   stdout: `(-4 < x) & (x < 2)`

#### `sympy.resultant`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type a (mix a).

Question form: Eliminate the variable the question names.

1. 6.6.3 Systems General (a). Q: Solve 4x + 4y = 24 and 2x + 1y = 4, eliminating y first.

   ```python
   import sympy
   x, y = sympy.symbols('x y')
   print(sympy.solve(sympy.resultant(4 * x + 4 * y - 24, 2 * x + 1 * y - 4, y), x))
   ```

   stdout: `[-2]`

2. 6.6.3 Systems General (a). Q: Solve 3x + 2y = 7 and 5x - 2y = 1, eliminating x first.

   ```python
   import sympy
   x, y = sympy.symbols('x y')
   print(sympy.solve(sympy.resultant(3 * x + 2 * y - 7, 5 * x - 2 * y - 1, x), y))
   ```

   stdout: `[2]`

3. 6.6.1 Systems Substitution (a). Q: Find (x,y) satisfying y = 4x - 14 and 4x + 4y = 4 (eliminate y).

   ```python
   import sympy
   x, y = sympy.symbols('x y')
   print(sympy.solve(sympy.resultant(y - (4 * x - 14), 4 * x + 4 * y - 4, y), x))
   ```

   stdout: `[3]`

#### `sympy.roots`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix ab).

Question form: Roots with multiplicity, or a symmetric expression of the roots.

1. 6.5.1 Quadratic Factor Simple (a). Q: Solve x^2 - 10x + 25 = 0.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sorted(sympy.roots(x ** 2 - 10 * x + 25)))
   ```

   stdout: `[5]`

2. 6.5.3 Quadratic Formula Rational (a). Q: Solve x^2 + 37x + 342 = 0.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sorted(sympy.roots(x ** 2 + 37 * x + 342)))
   ```

   stdout: `[-19, -18]`

3. 12.3 Vieta Transforms (b) [lean-band]. Q: Let alpha, beta be the roots of x^2+12x+35=0. Find (alpha-1)(beta-1).

   ```python
   import math
   import sympy
   x = sympy.symbols('x')
   print(math.prod(r - 1 for r in sympy.roots(x ** 2 + 12 * x + 35)))
   ```

   stdout: `48`

#### `sympy.simplify`

HEAD: 1 shape(s), stages 6.10.1 (1), 6.10.3 (1). Plan: 3 planned shapes, 3 with HEAD. Host type c (mix ac).

Question form: Simplify a log quotient, a radical or a rational expression to one value.

1. 6.10.1 Basic Logarithms (a). Q: Compute log_3(3125)/log_3(5). (HEAD shape)

   ```python
   import sympy
   print(sympy.simplify(sympy.log(3125, 3) / sympy.log(5, 3)))
   ```

   stdout: `5`

2. 6.7.1 Rational Simplify (a). Q: Express more simply (x^2 + 5x + 6)/(x^2 + 7x + 10).

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.simplify((x ** 2 + 5 * x + 6) / (x ** 2 + 7 * x + 10)))
   ```

   stdout: `(x + 3)/(x + 5)`

3. 63.9 Multiple-angle expansions and trig identities (proposed) (c). Q: Simplify sin^2(x) + cos^2(x) + tan^2(x).

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.simplify(sympy.sin(x) ** 2 + sympy.cos(x) ** 2 + sympy.tan(x) ** 2))
   ```

   stdout: `cos(x)**(-2)`

#### `sympy.solve_undetermined_coeffs`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix bc).

Question form: An identity in x with unknown coefficients.

1. 12.9 Coefficient Comparison (b) [lean-band]. Q: Expand (x+1)(-7x+6)-9=Ax^2+Bx+C and find A+B+C.

   ```python
   import sympy
   x, A, B, C = sympy.symbols('x A B C')
   s = sympy.solve_undetermined_coeffs(sympy.Eq((x + 1) * (-7 * x + 6) - 9, A * x ** 2 + B * x + C), [A, B, C], x)
   print(s[A] + s[B] + s[C])
   ```

   stdout: `-11`

2. 6.20.2 Undetermined coefficients (proposed) (c). Q: Find a and b with a(x + 1) + b(x - 1) = 2x + 3 for all x.

   ```python
   import sympy
   x, a, b = sympy.symbols('x a b')
   print(sympy.solve_undetermined_coeffs(sympy.Eq(a * (x + 1) + b * (x - 1), 2 * x + 3), [a, b], x))
   ```

   stdout: `{a: 5/2, b: -1/2}`

3. 6.20.2 Undetermined coefficients (proposed) (c). Q: Find p and q with (x + 2)(px + q) = 3x^2 + 5x - 2 for all x.

   ```python
   import sympy
   x, p, q = sympy.symbols('x p q')
   print(sympy.solve_undetermined_coeffs(sympy.Eq((x + 2) * (p * x + q), 3 * x ** 2 + 5 * x - 2), [p, q], x))
   ```

   stdout: `{p: 3, q: -1}`

#### `sympy.sqf`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix ab).

Question form: Square-free factorization of a perfect-square trinomial or a repeated root.

Note: 6.3.5 also draws differences of squares, where sqf returns the input: gate by the lane's template.

1. 6.3.5 Special Factoring (a). Q: Factor 4x^2 + 116x + 841.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.sqf(4 * x ** 2 + 116 * x + 841))
   ```

   stdout: `(2*x + 29)**2`

2. 6.3.5 Special Factoring (a). Q: Factor x^2 - 2xy + y^2.

   ```python
   import sympy
   x, y = sympy.symbols('x y')
   print(sympy.sqf(x ** 2 - 2 * x * y + y ** 2))
   ```

   stdout: `(x - y)**2`

3. 12.11 Root Taxonomy and Degeneracy (b) [lean-band]. Q: Does 4x^2-4x+1 have a repeated root? Answer repeated or distinct.

   ```python
   import sympy
   x = sympy.symbols('x')
   print('repeated' if sympy.sqf(4 * x ** 2 - 4 * x + 1) != 4 * x ** 2 - 4 * x + 1 else 'distinct')
   ```

   stdout: `repeated`

#### `sympy.sqrtdenest`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: Denest a square root of a + b sqrt(c).

1. 6.11.6 Nested radicals (proposed) (c). Q: Simplify sqrt(3 + 2 sqrt(2)).

   ```python
   import sympy
   print(sympy.sqrtdenest(sympy.sqrt(3 + 2 * sympy.sqrt(2))))
   ```

   stdout: `1 + sqrt(2)`

2. 6.11.6 Nested radicals (proposed) (c). Q: Simplify sqrt(5 - 2 sqrt(6)).

   ```python
   import sympy
   print(sympy.sqrtdenest(sympy.sqrt(5 - 2 * sympy.sqrt(6))))
   ```

   stdout: `-sqrt(2) + sqrt(3)`

3. 6.11.6 Nested radicals (proposed) (c). Q: Simplify sqrt(4 + sqrt(12)).

   ```python
   import sympy
   print(sympy.sqrtdenest(sympy.sqrt(4 + sympy.sqrt(12))))
   ```

   stdout: `1 + sqrt(3)`

#### `sympy.Sum`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix ab).

Question form: A sum in sigma notation, evaluated with .doit().

1. 6.15.2 Arithmetic Series (a). Q: Return S_6 for 1 + -8 + ... (d = -9).

   ```python
   import sympy
   k = sympy.symbols('k')
   print(sympy.Sum(1 - 9 * (k - 1), (k, 1, 6)).doit())
   ```

   stdout: `-129`

2. 6.15.4 Geometric Series (a). Q: Determine the first 4-term sum of 10 + -20 + 40 + ....

   ```python
   import sympy
   k = sympy.symbols('k')
   print(sympy.Sum(10 * (-2) ** (k - 1), (k, 1, 4)).doit())
   ```

   stdout: `-50`

3. 71.20 Telescoping Partial Sum Asked (b) [lean-lane-31+]. Q: Let S_N=sum_{n=1}^N 1/(n(n+1)). Find S_139.

   ```python
   import sympy
   n = sympy.symbols('n')
   print(sympy.Sum(1 / (n * (n + 1)), (n, 1, 139)).doit())
   ```

   stdout: `139/140`

#### `sympy.summation`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix ab).

Question form: A sum with index bounds, evaluated directly.

1. 6.15.2 Arithmetic Series (a). Q: Return S_6 for 1 + -8 + ... (d = -9).

   ```python
   import sympy
   k = sympy.symbols('k')
   print(sympy.summation(1 - 9 * (k - 1), (k, 1, 6)))
   ```

   stdout: `-129`

2. 36.11 Geometric Series (b). Q: Sum the finite geometric series with r=1/3, n=4 terms starting at 1.

   ```python
   import sympy
   k = sympy.symbols('k')
   print(sympy.summation(sympy.Rational(1, 3) ** k, (k, 0, 4 - 1)))
   ```

   stdout: `40/27`

3. 55.1 Recurrence Induction Proofs (b). Q: Compute the triangular sum 1 + 2 + ... + 72.

   ```python
   import sympy
   k = sympy.symbols('k')
   print(sympy.summation(k, (k, 1, 72)))
   ```

   stdout: `2628`

#### `sympy.Symbol`

Ruled 2026-10-06 (the maintainer): dropped from the manifest (D-DUP of `sympy.symbols`). The examples below are not built.

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type a (mix a).

Question form: A single unknown named by the question (a second spelling of sympy.symbols).

Note: An emitter variant beside sympy.symbols; open question whether the maintainer wants two spellings.

1. 5.2.1 One-Step Add/Sub Small (a). Q: Find the root of x - 262 = 382?

   ```python
   import sympy
   x = sympy.Symbol('x')
   print(sympy.solve(sympy.Eq(x - 262, 382), x))
   ```

   stdout: `[644]`

2. 6.2.1 Basic FOIL (a). Q: Write (x + 3)(x + 2) in standard polynomial form.

   ```python
   import sympy
   x = sympy.Symbol('x')
   print(sympy.expand((x + 3) * (x + 2)))
   ```

   stdout: `x**2 + 5*x + 6`

3. 6.12.1 Linear Inequalities (a). Q: Find the root of 3x - 16 > -37?

   ```python
   import sympy
   x = sympy.Symbol('x')
   print(sympy.solve_univariate_inequality(3 * x - 16 > -37, x))
   ```

   stdout: `(-7 < x) & (x < oo)`

#### `sympy.symmetrize`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: A symmetric expression rewritten in x+y and xy, then evaluated.

1. 7.3 Symmetric Expressions (b). Q: The pair x,y has sum 4 and product 0. Obtain the value of x^3 + y^3?

   ```python
   import sympy
   x, y = sympy.symbols('x y')
   print(sympy.symmetrize(x ** 3 + y ** 3)[0].subs({x + y: 4, x * y: 0}))
   ```

   stdout: `64`

2. 45.2 uvw and pqr Symmetric Reductions (b). Q: Compute a^2+b^2 from the symmetric data p=a+b=-4, q=ab=1.

   ```python
   import sympy
   a, b = sympy.symbols('a b')
   e, r, defs = sympy.symmetrize(a ** 2 + b ** 2, formal=True)
   print(e.subs({defs[0][0]: -4, defs[1][0]: 1}))
   ```

   stdout: `14`

3. 12.16 Multi-Lemma Algebra Chain (b) [lean-band]. Q: Real numbers r,s satisfy r+s=-8 and rs=7. Compute r^4+s^4.

   ```python
   import sympy
   r, s = sympy.symbols('r s')
   print(sympy.expand(sympy.symmetrize(r ** 4 + s ** 4)[0].subs({r + s: -8, r * s: 7})))
   ```

   stdout: `2402`

#### `sympy.together`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type a (mix a).

Question form: Combine rational expressions over one denominator.

1. 6.7.4 Rational Add/Sub Diff Denom (a). Q: Work out 8/(x - 7) - 8/(x + 1)?

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.together(8 / (x - 7) - 8 / (x + 1)))
   ```

   stdout: `64/((x - 7)*(x + 1))`

2. 6.7.3 Rational Add/Sub Same Denom (a). Q: Work out (4x + 5)/(x - 2) - (4x + 3)/(x - 2)?

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.together((4 * x + 5) / (x - 2) - (4 * x + 3) / (x - 2)))
   ```

   stdout: `2/(x - 2)`

3. 6.8.3 Complex Rational Equations (a). Q: Clear the denominator and solve: -6/x + 6 = 4.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.solve(sympy.together(-6 / x + 6 - 4), x))
   ```

   stdout: `[3]`

### Bucket B3

#### `sympy.abundance`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: Perfect / abundant / deficient classification (sigma(n) - 2n).

1. 16.26 Divisor functions, perfect and abundant numbers, Mobius (proposed) (c). Q: Give sigma(12) - 2*12.

   ```python
   import sympy
   print(sympy.abundance(12))
   ```

   stdout: `4`

2. 16.26 Divisor functions, perfect and abundant numbers, Mobius (proposed) (c). Q: Is 12 abundant, perfect or deficient?

   ```python
   import sympy
   a = sympy.abundance(12)
   print('abundant' if a > 0 else 'perfect' if a == 0 else 'deficient')
   ```

   stdout: `abundant`

3. 16.26 Divisor functions, perfect and abundant numbers, Mobius (proposed) (c). Q: How many abundant numbers are there up to 100?

   ```python
   import sympy
   print(sum(1 for n in range(1, 100 + 1) if sympy.abundance(n) > 0))
   ```

   stdout: `22`

#### `sympy.continued_fraction_convergents`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix bc).

Question form: Convergents of a stated or computed continued fraction.

1. 16.28 Continued fractions of square roots (proposed) (c). Q: Give the first four convergents of the continued fraction of sqrt(23).

   ```python
   import itertools
   import sympy
   print(list(itertools.islice(sympy.continued_fraction_convergents(sympy.continued_fraction_periodic(0, 1, 23)), 4)))
   ```

   stdout: `[4, 5, 19/4, 24/5]`

2. 16.28 Continued fractions of square roots (proposed) (c). Q: List the convergents of [2; 3, 1, 4].

   ```python
   import sympy
   print(list(sympy.continued_fraction_convergents([2, 3, 1, 4])))
   ```

   stdout: `[2, 7/3, 9/4, 43/19]`

3. 16.21 Fundamental Pell Solution (b). Q: Find the fundamental (smallest positive) solution of x^2-61y^2=1.

   ```python
   import sympy
   print(next((sympy.numer(c), sympy.denom(c)) for c in sympy.continued_fraction_convergents(sympy.continued_fraction_periodic(0, 1, 61)) if sympy.numer(c) ** 2 - 61 * sympy.denom(c) ** 2 == 1))
   ```

   stdout: `(1766319049, 226153980)`

#### `sympy.continued_fraction_periodic`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix bc).

Question form: The periodic continued fraction of a quadratic irrational.

1. 16.28 Continued fractions of square roots (proposed) (c). Q: Expand sqrt(23) as a periodic continued fraction.

   ```python
   import sympy
   print(sympy.continued_fraction_periodic(0, 1, 23))
   ```

   stdout: `[4, [1, 3, 1, 8]]`

2. 16.28 Continued fractions of square roots (proposed) (c). Q: What is the period length of the continued fraction of sqrt(31)?

   ```python
   import sympy
   print(len(sympy.continued_fraction_periodic(0, 1, 31)[1]))
   ```

   stdout: `8`

3. 16.21 Fundamental Pell Solution (b). Q: Does x^2 - 13y^2 = -1 have an integer solution? Decide by the parity of the period of sqrt(13). Answer solvable or not solvable.

   ```python
   import sympy
   print('solvable' if len(sympy.continued_fraction_periodic(0, 1, 13)[1]) % 2 == 1 else 'not solvable')
   ```

   stdout: `solvable`

#### `sympy.discrete_log`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: Solve a^x = b (mod p) (the question names the discrete logarithm or index).

1. 16.27 Primitive roots, discrete logs, Jacobi symbols, Carmichael function (proposed) (c). Q: Find the least x >= 0 with 2^x = 3 (mod 11).

   ```python
   import sympy
   print(sympy.discrete_log(11, 3, 2))
   ```

   stdout: `8`

2. 16.27 Primitive roots, discrete logs, Jacobi symbols, Carmichael function (proposed) (c). Q: Find the index of 13 modulo 17 relative to the least primitive root.

   ```python
   import sympy
   print(sympy.discrete_log(17, 13, sympy.primitive_root(17)))
   ```

   stdout: `4`

3. 16.27 Primitive roots, discrete logs, Jacobi symbols, Carmichael function (proposed) (c). Q: Solve 3^x = 13 (mod 17). Give (x0, m) with x = x0 (mod m) and 0 <= x0 < m.

   ```python
   import sympy
   print((sympy.discrete_log(17, 13, 3), sympy.n_order(3, 17)))
   ```

   stdout: `(4, 16)`

#### `sympy.divisor_count`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: tau(n), the number of divisors.

1. 16.12 Multiplicative Functions (b). Q: Use coprime multiplicativity to compute phi, tau, sigma for 25*36.

   ```python
   import sympy
   print((sympy.totient(25 * 36), sympy.divisor_count(25 * 36), sympy.divisor_sigma(25 * 36)))
   ```

   stdout: `(240, 27, 2821)`

2. 51.4 Multiplicative Function Proofs (b). Q: Compute tau of the coprime product m*n. Inputs: m=8, n=49.

   ```python
   import sympy
   print(sympy.divisor_count(8 * 49))
   ```

   stdout: `12`

3. 51.6 Number Theory Proof Assembly II (b). Q: Solve x = 0 (mod 4), x = 4 (mod 15), then count the divisors of x.

   ```python
   import sympy
   print(sympy.divisor_count(sympy.ntheory.modular.crt([4, 15], [0, 4])[0]))
   ```

   stdout: `3`

#### `sympy.divisor_sigma`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix bc).

Question form: sigma_k(n), sums of divisor powers.

1. 16.12 Multiplicative Functions (b). Q: Use coprime multiplicativity to compute phi, tau, sigma for 25*36.

   ```python
   import sympy
   print((sympy.totient(25 * 36), sympy.divisor_count(25 * 36), sympy.divisor_sigma(25 * 36)))
   ```

   stdout: `(240, 27, 2821)`

2. 16.26 Divisor functions, perfect and abundant numbers, Mobius (proposed) (c). Q: Find the sum of the squares of the divisors of 12.

   ```python
   import sympy
   print(sympy.divisor_sigma(12, 2))
   ```

   stdout: `210`

3. 16.26 Divisor functions, perfect and abundant numbers, Mobius (proposed) (c). Q: Is 28 perfect (sigma(28) = 2*28)? Answer perfect or not perfect.

   ```python
   import sympy
   print('perfect' if sympy.divisor_sigma(28) == 2 * 28 else 'not perfect')
   ```

   stdout: `perfect`

#### `sympy.divisors`

HEAD: 2 shape(s), stages 16.8 (2). Plan: 3 planned shapes, 3 with HEAD. Host type b (mix ab).

Question form: Divisor lists: factor pairs, rational-root candidates, divisor counts.

1. 16.8 Bounding Integer Solutions (a). Q: Use bounded search to list the factor pairs of 96. (HEAD shape)

   ```python
   import itertools
   import math
   import sympy
   print(sympy.FiniteSet(*(p for p in itertools.combinations_with_replacement(sympy.divisors(96), 2) if math.prod(p) == 96)))
   ```

   stdout: `{(1, 96), (2, 48), (3, 32), (4, 24), (6, 16), (8, 12)}`

2. 16.8 Bounding Integer Solutions (a). Q: List the factor pairs (d, 18/d) with d <= 18/d. (HEAD shape)

   ```python
   import sympy
   print(sympy.FiniteSet(*((d, 18 // d) for d in sympy.divisors(18) if d * d <= 18)))
   ```

   stdout: `{(1, 18), (2, 9), (3, 6)}`

3. 12.7 Polynomial Root Constraints (b) [lean-band]. Q: Find all integer roots of P(x)=x^3-21x-20 using one certified divisor at a time.

   ```python
   import sympy
   print(sorted(r for d in sympy.divisors(20) for r in (d, -d) if r ** 3 - 21 * r - 20 == 0))
   ```

   stdout: `[-4, -1, 5]`

#### `sympy.factorint`

HEAD: 2 shape(s), stages 8.4 (2). Plan: 3 planned shapes, 3 with HEAD. Host type b (mix ab).

Question form: A prime factorization read as exponents.

1. 8.4 Prime Valuations (a). Q: Decide whether 2^8 divides 144^2*9^2. (HEAD shape)

   ```python
   import sympy
   print('yes' if sympy.factorint(144 ** 2 * 9 ** 2).get(2, 0) >= 8 else 'no')
   ```

   stdout: `yes`

2. 8.4 Prime Valuations (a). Q: Add prime exponents to evaluate v_3(810^2*1458^2). (HEAD shape)

   ```python
   import sympy
   print(sympy.factorint(810 ** 2 * 1458 ** 2).get(3, 0))
   ```

   stdout: `20`

3. 16.12 Multiplicative Functions (b). Q: List the prime factors of 25*36 with multiplicity, in increasing order.

   ```python
   import sympy
   print(sympy.factorint(25 * 36, multiple=True))
   ```

   stdout: `[2, 2, 3, 3, 5, 5]`

#### `sympy.gcdex`

HEAD: 1 shape(s), stages 8.6 (1). Plan: 3 planned shapes, 3 with HEAD. Host type a (mix a).

Question form: A Bezout pair from the extended Euclidean algorithm.

1. 8.6 Diophantine Families (a). Q: Find a particular solution of 18x + 999y = 18. (HEAD shape)

   ```python
   import sympy
   s, t, g = sympy.gcdex(18, 999)
   print((s * 18 // g, t * 18 // g))
   ```

   stdout: `(-110, 2)`

2. 8.6 Diophantine Families (a). Q: Give the integer family of solutions of 18x + 27y = 72.

   ```python
   import sympy
   k = sympy.symbols('k')
   s, t, g = sympy.gcdex(18, 27)
   print((s * 72 // g + 27 // g * k, t * 72 // g - 18 // g * k))
   ```

   stdout: `(3*k - 8, 8 - 2*k)`

3. 16.10 Modular Inverse / GCD Gate (a). Q: Use the coefficient-modulus gcd to resolve 11x = 1 modulo 25.

   ```python
   import sympy
   s, _, _ = sympy.gcdex(11, 25)
   print(s % 25)
   ```

   stdout: `16`

#### `sympy.integer_log`

HEAD: 2 shape(s), stages 16.8 (2). Plan: 3 planned shapes, 3 with HEAD. Host type b (mix ab).

Question form: The largest exponent e with b^e <= n.

1. 16.8 Bounding Integer Solutions (a). Q: Resolve 2^x + 3^y = 41 by bounded search. (HEAD shape)

   ```python
   import itertools
   import sympy
   print(sympy.FiniteSet(*((x, y) for x, y in itertools.product(range(sympy.integer_log(41, 2)[0] + 1), range(sympy.integer_log(41, 3)[0] + 1)) if 2 ** x + 3 ** y == 41)))
   ```

   stdout: `{(5, 2)}`

2. 16.8 Bounding Integer Solutions (a). Q: Resolve 2^x + 3^y = 137 by bounded search. (HEAD shape)

   ```python
   import sympy
   print(sympy.FiniteSet(*((x, y) for x in range(sympy.integer_log(137, 2)[0] + 1) for y in range(sympy.integer_log(137, 3)[0] + 1) if 2 ** x + 3 ** y == 137)))
   ```

   stdout: `{(7, 2)}`

3. 51.2.1 Scalar Descent Map (b). Q: How many floor(x/2) steps reduce the start to 1? Given start=42.

   ```python
   import sympy
   print(sympy.integer_log(42, 2)[0])
   ```

   stdout: `5`

#### `sympy.integer_nthroot`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix abc).

Question form: An exact integer root and its exactness flag.

1. 6.15.3 Geometric Sequences (a). Q: A geometric sequence has a_1 = 5 and a_6 = 160 (positive terms). Find the ratio r.

   ```python
   import sympy
   print(sympy.integer_nthroot(160 // 5, 6 - 1)[0])
   ```

   stdout: `2`

2. 34.20 Contradiction: p-adic Valuation Parity (b). Q: Show N=902691 is not a perfect square. Answer perfect square or not a perfect square.

   ```python
   import sympy
   print('perfect square' if sympy.integer_nthroot(902691, 2)[1] else 'not a perfect square')
   ```

   stdout: `not a perfect square`

3. 8.13 Digits, bases and perfect powers (proposed) (c). Q: Is 1,860,867 a perfect cube? Give its cube root, or none.

   ```python
   import sympy
   r, exact = sympy.integer_nthroot(1860867, 3)
   print(r if exact else 'none')
   ```

   stdout: `123`

#### `sympy.is_nthpow_residue`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix abc).

Question form: Is a an n-th power residue modulo m.

1. 16.20 Square Target Solvability (a). Q: Decide whether x^2 can hit 7 modulo 23: solution exists or no solution?

   ```python
   import sympy
   print('solution exists' if sympy.is_nthpow_residue(7, 2, 23) else 'no solution')
   ```

   stdout: `no solution`

2. 84.15 Residue Attainment Asked (b). Q: For r=0..3, f(r)=r^3 mod 4. Is target 0 attained? Answer attained or no_solution.

   ```python
   import sympy
   print('attained' if sympy.is_nthpow_residue(0, 3, 4) else 'no_solution')
   ```

   stdout: `attained`

3. 16.27 Primitive roots, discrete logs, Jacobi symbols, Carmichael function (proposed) (c). Q: How many cube residues are there modulo 13 among 1..12?

   ```python
   import sympy
   print(sum(1 for a in range(1, 13) if sympy.is_nthpow_residue(a, 3, 13)))
   ```

   stdout: `4`

#### `sympy.is_perfect`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: Perfect-number verdicts.

1. 16.26 Divisor functions, perfect and abundant numbers, Mobius (proposed) (c). Q: Is 28 a perfect number? Answer perfect or not perfect.

   ```python
   import sympy
   print('perfect' if sympy.is_perfect(28) else 'not perfect')
   ```

   stdout: `perfect`

2. 16.26 Divisor functions, perfect and abundant numbers, Mobius (proposed) (c). Q: List the perfect numbers up to 10,000.

   ```python
   import sympy
   print([n for n in range(1, 10000 + 1) if sympy.is_perfect(n)])
   ```

   stdout: `[6, 28, 496, 8128]`

3. 16.26 Divisor functions, perfect and abundant numbers, Mobius (proposed) (c). Q: Is 2^4 (2^5 - 1) a perfect number? Answer perfect or not perfect.

   ```python
   import sympy
   print('perfect' if sympy.is_perfect(2 ** 4 * (2 ** 5 - 1)) else 'not perfect')
   ```

   stdout: `perfect`

#### `sympy.is_primitive_root`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: Primitive-root verdicts and counts.

1. 16.27 Primitive roots, discrete logs, Jacobi symbols, Carmichael function (proposed) (c). Q: Is 3 a primitive root modulo 7? Answer yes or no.

   ```python
   import sympy
   print('yes' if sympy.is_primitive_root(3, 7) else 'no')
   ```

   stdout: `yes`

2. 16.27 Primitive roots, discrete logs, Jacobi symbols, Carmichael function (proposed) (c). Q: How many primitive roots does 13 have among 1..12?

   ```python
   import sympy
   print(sum(1 for g in range(1, 13) if sympy.is_primitive_root(g, 13)))
   ```

   stdout: `4`

3. 16.27 Primitive roots, discrete logs, Jacobi symbols, Carmichael function (proposed) (c). Q: List the primitive roots modulo 11.

   ```python
   import sympy
   print([g for g in range(1, 11) if sympy.is_primitive_root(g, 11)])
   ```

   stdout: `[2, 6, 7, 8]`

#### `sympy.isprime`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: Primality gates and prime counts.

1. 50.3.1 Fermat Prime Gate (b). Q: Fermat prime gate - reduce 3^72 mod 11 by Fermat. With a=3, E=72, p=11.

   ```python
   import sympy
   print(pow(3, 72 % (11 - 1), 11) if sympy.isprime(11) else 'no_theorem')
   ```

   stdout: `9`

2. 16.11 Euler / Fermat / Wilson (b). Q: Select the legal Euler/Fermat/Wilson move for base=2, exponent=99, modulus=24 and compute or reject it.

   ```python
   import sympy
   print(pow(2, 99, 24) if sympy.isprime(24) else 'Fermat invalid')
   ```

   stdout: `Fermat invalid`

3. 25.16 Least Composite Witness (b) [lean-band]. Q: What is the smallest natural n such that n^2+7n+149 is not prime?

   ```python
   import itertools
   import sympy
   print(next(n for n in itertools.count(0) if not sympy.isprime(n ** 2 + 7 * n + 149)))
   ```

   stdout: `5`

#### `sympy.jacobi_symbol`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: The Jacobi symbol (a/n) for odd composite n.

1. 16.27 Primitive roots, discrete logs, Jacobi symbols, Carmichael function (proposed) (c). Q: Compute the Jacobi symbol (2/15).

   ```python
   import sympy
   print(sympy.jacobi_symbol(2, 15))
   ```

   stdout: `1`

2. 16.27 Primitive roots, discrete logs, Jacobi symbols, Carmichael function (proposed) (c). Q: Is 2 a non-residue modulo 15 by the Jacobi test? Answer non-residue or undecided.

   ```python
   import sympy
   print('non-residue' if sympy.jacobi_symbol(2, 15) == -1 else 'undecided')
   ```

   stdout: `undecided`

3. 16.27 Primitive roots, discrete logs, Jacobi symbols, Carmichael function (proposed) (c). Q: Compute (7/45) as the product of Legendre symbols over the prime factors of 45, and compare with the Jacobi symbol.

   ```python
   import math
   import sympy
   print(sympy.jacobi_symbol(7, 45) == math.prod(sympy.legendre_symbol(7, p) ** sympy.multiplicity(p, 45) for p in sympy.primefactors(45)))
   ```

   stdout: `True`

#### `sympy.lcm`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: LCM of polynomials (integers use math.lcm).

1. 6.7.5 Polynomial GCD and LCM (proposed) (c). Q: Find the LCM of x^2 - 1 and x^2 + 2x + 1.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.lcm(x ** 2 - 1, x ** 2 + 2 * x + 1))
   ```

   stdout: `x**3 + x**2 - x - 1`

2. 6.7.5 Polynomial GCD and LCM (proposed) (c). Q: Find the LCM of x^2 - 1 and x^2 + 2x + 1 in factored form.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.factor(sympy.lcm(x ** 2 - 1, x ** 2 + 2 * x + 1)))
   ```

   stdout: `(x - 1)*(x + 1)**2`

3. 6.7.5 Polynomial GCD and LCM (proposed) (c). Q: Find the LCM of 4x^2 y and 6x y^3.

   ```python
   import sympy
   x, y = sympy.symbols('x y')
   print(sympy.lcm(4 * x ** 2 * y, 6 * x * y ** 3))
   ```

   stdout: `12*x**2*y**3`

#### `sympy.legendre_symbol`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix ab).

Question form: The Legendre symbol decides a quadratic residue mod a prime.

1. 16.1 Modular Obstruction (a). Q: Use the Legendre symbol to show x^2 = 3 (mod 7) has no solution.

   ```python
   import sympy
   print('solution exists' if sympy.legendre_symbol(3, 7) == 1 else 'no solution')
   ```

   stdout: `no solution`

2. 16.13 Quadratic Residues (b). Q: Use the prime-modulus residue test on x^2 == 8 mod 19.

   ```python
   import sympy
   print('solution exists' if sympy.legendre_symbol(8, 19) >= 0 else 'no solution')
   ```

   stdout: `no solution`

3. 30.9 IMO-Lite Contradiction Heavy (b) [lean-band]. Q: Refute x^2==3 mod 7 via exhaustive quadratic residues and count them.

   ```python
   import sympy
   print(sum(1 for a in range(1, 7) if sympy.legendre_symbol(a, 7) == 1))
   ```

   stdout: `3`

#### `sympy.mobius`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: The Mobius function and squarefree counts.

1. 16.26 Divisor functions, perfect and abundant numbers, Mobius (proposed) (c). Q: Give the Mobius function value mu(30).

   ```python
   import sympy
   print(sympy.mobius(30))
   ```

   stdout: `-1`

2. 16.26 Divisor functions, perfect and abundant numbers, Mobius (proposed) (c). Q: How many squarefree numbers are there up to 100?

   ```python
   import sympy
   print(sum(1 for n in range(1, 100 + 1) if sympy.mobius(n) != 0))
   ```

   stdout: `61`

3. 16.26 Divisor functions, perfect and abundant numbers, Mobius (proposed) (c). Q: Compute the sum of mu(d) over the divisors d of 30.

   ```python
   import sympy
   print(sum(sympy.mobius(d) for d in sympy.divisors(30)))
   ```

   stdout: `0`

#### `sympy.mod_inverse`

HEAD: 2 shape(s), stages 16.10 (1), 16.7 (1). Plan: 3 planned shapes, 3 with HEAD. Host type a (mix a).

Question form: A modular inverse, alone or solving a linear congruence.

1. 16.7 CRT Construction (a). Q: Use the gcd gate to invert 7 modulo 10. (HEAD shape)

   ```python
   import sympy
   print(sympy.mod_inverse(7, 10))
   ```

   stdout: `3`

2. 16.10 Modular Inverse / GCD Gate (a). Q: Solve 9x = 1 mod 11. (HEAD shape)

   ```python
   import sympy
   print(sympy.FiniteSet(sympy.mod_inverse(9, 11)))
   ```

   stdout: `{5}`

3. 8.9 Integer Solvability Verdicts (a). Q: Solve 3x = 4 (mod 7).

   ```python
   import sympy
   print(4 * sympy.mod_inverse(3, 7) % 7)
   ```

   stdout: `6`

#### `sympy.n_order`

HEAD: 1 shape(s), stages 16.3 (1). Plan: 3 planned shapes, 3 with HEAD. Host type b (mix ab).

Question form: The multiplicative order of a modulo n.

1. 16.3 Order Modulo n (a). Q: Find the order of 2 modulo 25. (HEAD shape)

   ```python
   import sympy
   print(sympy.n_order(2, 25))
   ```

   stdout: `20`

2. 50.2.3 Order Divisibility (b). Q: Index of the subgroup generated by 6 modulo 7.

   ```python
   import sympy
   print(sympy.totient(7) // sympy.n_order(6, 7))
   ```

   stdout: `3`

3. 23.14 Two-Step Number Theory Compositions (a). Q: Determine the least positive exponent e for which 2^3 divides 75^e - 1.

   ```python
   import sympy
   print(sympy.n_order(75, 2 ** 3))
   ```

   stdout: `2`

#### `sympy.nextprime`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: The next prime(s) after n.

1. 8.12 Listing and counting primes (proposed) (c). Q: What is the least prime greater than 100?

   ```python
   import sympy
   print(sympy.nextprime(100))
   ```

   stdout: `101`

2. 8.12 Listing and counting primes (proposed) (c). Q: What is the third prime after 100?

   ```python
   import sympy
   print(sympy.nextprime(100, 3))
   ```

   stdout: `107`

3. 8.12 Listing and counting primes (proposed) (c). Q: How long is the prime gap that contains 100?

   ```python
   import sympy
   print(sympy.nextprime(100) - sympy.prevprime(100))
   ```

   stdout: `4`

#### `sympy.ntheory.digits`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: Base-b digit lists and digit sums.

1. 8.13 Digits, bases and perfect powers (proposed) (c). Q: Write 345 in base 7.

   ```python
   import sympy
   print(sympy.ntheory.digits(345, 7)[1:])
   ```

   stdout: `[1, 0, 0, 2]`

2. 8.13 Digits, bases and perfect powers (proposed) (c). Q: What is the digit sum of 2^100?

   ```python
   import sympy
   print(sum(sympy.ntheory.digits(2 ** 100)[1:]))
   ```

   stdout: `115`

3. 8.13 Digits, bases and perfect powers (proposed) (c). Q: How many 1s are in the binary expansion of 2,023?

   ```python
   import sympy
   print(sum(sympy.ntheory.digits(2023, 2)[1:]))
   ```

   stdout: `9`

#### `sympy.nthroot_mod`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix bc).

Question form: n-th roots modulo m.

1. 50.4 Modulus Selection (b). Q: Find x with x^2 = 4 (mod 7), or show none exists.

   ```python
   import sympy
   print(sympy.nthroot_mod(4, 2, 7))
   ```

   stdout: `2`

2. 16.27 Primitive roots, discrete logs, Jacobi symbols, Carmichael function (proposed) (c). Q: Find every cube root of 11 modulo 17.

   ```python
   import sympy
   print(sympy.nthroot_mod(11, 3, 17, all_roots=True))
   ```

   stdout: `[12]`

3. 84.15 Residue Attainment Asked (b). Q: For r=0..3, f(r)=r^3 mod 4. Is target 0 attained? Answer attained or no_solution.

   ```python
   import sympy
   print('attained' if sympy.nthroot_mod(0, 3, 4) is not None else 'no_solution')
   ```

   stdout: `attained`

#### `sympy.num_digits`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: Digit counts in base 10 or base b.

1. 8.13 Digits, bases and perfect powers (proposed) (c). Q: How many digits does 2^100 have?

   ```python
   import sympy
   print(sympy.num_digits(2 ** 100))
   ```

   stdout: `31`

2. 8.13 Digits, bases and perfect powers (proposed) (c). Q: How many bits does 255 have?

   ```python
   import sympy
   print(sympy.num_digits(255, 2))
   ```

   stdout: `8`

3. 8.13 Digits, bases and perfect powers (proposed) (c). Q: How many digits are written in total when listing 1 to 100?

   ```python
   import sympy
   print(sum(sympy.num_digits(n) for n in range(1, 100 + 1)))
   ```

   stdout: `192`

#### `sympy.perfect_power`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: Write n as b^e with e maximal, or decide it is not a perfect power.

1. 8.13 Digits, bases and perfect powers (proposed) (c). Q: Write 1,728 as b^e with e as large as possible; give (b, e).

   ```python
   import sympy
   print(sympy.perfect_power(1728))
   ```

   stdout: `(12, 3)`

2. 8.13 Digits, bases and perfect powers (proposed) (c). Q: Is 1,001 a perfect power? Answer perfect power or not a perfect power.

   ```python
   import sympy
   print('perfect power' if sympy.perfect_power(1001) else 'not a perfect power')
   ```

   stdout: `not a perfect power`

3. 8.13 Digits, bases and perfect powers (proposed) (c). Q: How many perfect powers lie in 2..100?

   ```python
   import sympy
   print(sum(1 for n in range(2, 100 + 1) if sympy.perfect_power(n)))
   ```

   stdout: `12`

#### `sympy.prevprime`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: The largest prime below n.

1. 8.12 Listing and counting primes (proposed) (c). Q: What is the largest prime less than 100?

   ```python
   import sympy
   print(sympy.prevprime(100))
   ```

   stdout: `97`

2. 8.12 Listing and counting primes (proposed) (c). Q: How long is the prime gap that contains 100?

   ```python
   import sympy
   print(sympy.nextprime(100) - sympy.prevprime(100))
   ```

   stdout: `4`

3. 8.12 Listing and counting primes (proposed) (c). Q: How far is 1,000 above the largest prime below it?

   ```python
   import sympy
   print(1000 - sympy.prevprime(1000))
   ```

   stdout: `3`

#### `sympy.prime`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix bc).

Question form: The n-th prime.

1. 8.12 Listing and counting primes (proposed) (c). Q: What is the 10th prime?

   ```python
   import sympy
   print(sympy.prime(10))
   ```

   stdout: `29`

2. 8.12 Listing and counting primes (proposed) (c). Q: List the first 5 primes.

   ```python
   import sympy
   print([sympy.prime(k) for k in range(1, 5 + 1)])
   ```

   stdout: `[2, 3, 5, 7, 11]`

3. 25.14 Euclid Infinitude of Primes (b) [lean-band]. Q: Construct the Euclid number for the first 4 primes: their product plus 1.

   ```python
   import math
   import sympy
   print(math.prod(sympy.prime(k) for k in range(1, 4 + 1)) + 1)
   ```

   stdout: `211`

#### `sympy.primefactors`

HEAD: 1 shape(s), stages 8.9 (1). Plan: 3 planned shapes, 3 with HEAD. Host type b (mix ab).

Question form: Distinct prime factors (radical, phi formula, least prime factor).

1. 8.9 Integer Solvability Verdicts (a). Q: Decide whether x^2 + y^2 = 1721 has an integer solution. (HEAD shape)

   ```python
   import sympy
   print('solution exists' if all(sympy.multiplicity(p, 1721) % 2 == 0 for p in sympy.primefactors(1721) if p % 4 == 3) else 'no solution')
   ```

   stdout: `solution exists`

2. 50.6 Divisor Function Ledgers (b). Q: Compute phi of 24 from its factorization.

   ```python
   import math
   import sympy
   print(24 * math.prod(1 - sympy.Rational(1, p) for p in sympy.primefactors(24)))
   ```

   stdout: `8`

3. 26.15 Smallest Prime Factor Descent (b) [lean-band]. Q: Descend from the composite 1,711 to its smallest prime factor: which prime is it?

   ```python
   import sympy
   print(min(sympy.primefactors(1711)))
   ```

   stdout: `29`

#### `sympy.primenu`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: omega(n), the number of distinct prime factors.

1. 16.26 Divisor functions, perfect and abundant numbers, Mobius (proposed) (c). Q: How many distinct prime factors does 360 have?

   ```python
   import sympy
   print(sympy.primenu(360))
   ```

   stdout: `3`

2. 16.26 Divisor functions, perfect and abundant numbers, Mobius (proposed) (c). Q: How many distinct primes divide 20!?

   ```python
   import math
   import sympy
   print(sympy.primenu(math.factorial(20)))
   ```

   stdout: `8`

3. 16.26 Divisor functions, perfect and abundant numbers, Mobius (proposed) (c). Q: How many n in 2..100 have exactly two distinct prime factors?

   ```python
   import sympy
   print(sum(1 for n in range(2, 100 + 1) if sympy.primenu(n) == 2))
   ```

   stdout: `56`

#### `sympy.primeomega`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: Omega(n), prime factors counted with multiplicity.

1. 16.26 Divisor functions, perfect and abundant numbers, Mobius (proposed) (c). Q: How many prime factors does 360 have, counted with multiplicity?

   ```python
   import sympy
   print(sympy.primeomega(360))
   ```

   stdout: `6`

2. 16.26 Divisor functions, perfect and abundant numbers, Mobius (proposed) (c). Q: How many semiprimes lie in 2..100?

   ```python
   import sympy
   print(sum(1 for n in range(2, 100 + 1) if sympy.primeomega(n) == 2))
   ```

   stdout: `34`

3. 16.26 Divisor functions, perfect and abundant numbers, Mobius (proposed) (c). Q: What is Omega(360) - omega(360)?

   ```python
   import sympy
   print(sympy.primeomega(360) - sympy.primenu(360))
   ```

   stdout: `3`

#### `sympy.primepi`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: pi(n), the count of primes up to n.

1. 8.12 Listing and counting primes (proposed) (c). Q: How many primes are there up to 100?

   ```python
   import sympy
   print(sympy.primepi(100))
   ```

   stdout: `25`

2. 8.12 Listing and counting primes (proposed) (c). Q: How many primes lie between 100 and 200?

   ```python
   import sympy
   print(sympy.primepi(200) - sympy.primepi(100 - 1))
   ```

   stdout: `21`

3. 8.12 Listing and counting primes (proposed) (c). Q: What fraction of 1..100 is prime?

   ```python
   import sympy
   print(sympy.Rational(sympy.primepi(100), 100))
   ```

   stdout: `1/4`

#### `sympy.primerange`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: The primes in a stated range.

1. 8.12 Listing and counting primes (proposed) (c). Q: List the primes between 10 and 30.

   ```python
   import sympy
   print(list(sympy.primerange(10, 30)))
   ```

   stdout: `[11, 13, 17, 19, 23, 29]`

2. 8.12 Listing and counting primes (proposed) (c). Q: What is the sum of the primes below 100?

   ```python
   import sympy
   print(sum(sympy.primerange(100)))
   ```

   stdout: `1060`

3. 8.12 Listing and counting primes (proposed) (c). Q: How many primes p < 100 satisfy p = 1 (mod 4)?

   ```python
   import sympy
   print(sum(1 for p in sympy.primerange(100) if p % 4 == 1))
   ```

   stdout: `11`

#### `sympy.primitive_root`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: The least primitive root modulo n.

1. 16.27 Primitive roots, discrete logs, Jacobi symbols, Carmichael function (proposed) (c). Q: Find the least primitive root modulo 17.

   ```python
   import sympy
   print(sympy.primitive_root(17))
   ```

   stdout: `3`

2. 16.27 Primitive roots, discrete logs, Jacobi symbols, Carmichael function (proposed) (c). Q: Find the least primitive root modulo 2*7^2.

   ```python
   import sympy
   print(sympy.primitive_root(2 * 7 ** 2))
   ```

   stdout: `3`

3. 16.27 Primitive roots, discrete logs, Jacobi symbols, Carmichael function (proposed) (c). Q: Find the index of 13 modulo 17 relative to the least primitive root.

   ```python
   import sympy
   print(sympy.discrete_log(17, 13, sympy.primitive_root(17)))
   ```

   stdout: `4`

#### `sympy.primorial`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: Products of the first n primes (Euclid numbers).

1. 8.12 Listing and counting primes (proposed) (c). Q: What is the product of the first 5 primes?

   ```python
   import sympy
   print(sympy.primorial(5))
   ```

   stdout: `2310`

2. 8.12 Listing and counting primes (proposed) (c). Q: Give the Euclid number for the first 5 primes: their product plus 1.

   ```python
   import sympy
   print(sympy.primorial(5) + 1)
   ```

   stdout: `2311`

3. 8.12 Listing and counting primes (proposed) (c). Q: What is the product of the primes up to 10?

   ```python
   import sympy
   print(sympy.primorial(10, nth=False))
   ```

   stdout: `210`

#### `sympy.proper_divisors`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: Divisors excluding n: perfect-number checks, aliquot sums.

1. 16.26 Divisor functions, perfect and abundant numbers, Mobius (proposed) (c). Q: List the proper divisors of 28.

   ```python
   import sympy
   print(sympy.proper_divisors(28))
   ```

   stdout: `[1, 2, 4, 7, 14]`

2. 16.26 Divisor functions, perfect and abundant numbers, Mobius (proposed) (c). Q: Is 28 equal to the sum of its proper divisors? Answer perfect or not perfect.

   ```python
   import sympy
   print('perfect' if sum(sympy.proper_divisors(28)) == 28 else 'not perfect')
   ```

   stdout: `perfect`

3. 16.26 Divisor functions, perfect and abundant numbers, Mobius (proposed) (c). Q: Are 220 and 284 amicable (each the sum of the other's proper divisors)? Answer amicable or not amicable.

   ```python
   import sympy
   print('amicable' if sum(sympy.proper_divisors(220)) == 284 and sum(sympy.proper_divisors(284)) == 220 else 'not amicable')
   ```

   stdout: `amicable`

#### `sympy.quadratic_congruence`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix ab).

Question form: Solve a x^2 + b x + c = 0 (mod n).

1. 16.1 Modular Obstruction (a). Q: Solve x^2 = 1 (mod 4) over the residues mod 4, or prove there is no solution.

   ```python
   import sympy
   print(sympy.quadratic_congruence(1, 0, -1, 4))
   ```

   stdout: `[1, 3]`

2. 8.9 Integer Solvability Verdicts (a). Q: Decide whether x^2 = 5 (mod 7) has an integer solution.

   ```python
   import sympy
   print('solution exists' if sympy.quadratic_congruence(1, 0, -5, 7) else 'no solution')
   ```

   stdout: `no solution`

3. 50.4 Modulus Selection (b). Q: Find the least x with x^2 = 4 (mod 7), or show none exists.

   ```python
   import sympy
   print(min(sympy.quadratic_congruence(1, 0, -4, 7)))
   ```

   stdout: `2`

#### `sympy.quadratic_residues`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix ab).

Question form: The table of square residues mod n.

1. 8.1 Residue Class Cases (a). Q: Give the set of residues n^2 mod 9.

   ```python
   import sympy
   print(sympy.quadratic_residues(9))
   ```

   stdout: `[0, 1, 4, 7]`

2. 34.19 Contradiction: Quadratic-Residue Refutation (b). Q: Report the table of square residues mod 5.

   ```python
   import sympy
   print(sympy.FiniteSet(*sympy.quadratic_residues(5)))
   ```

   stdout: `{0, 1, 4}`

3. 16.13 Quadratic Residues (b). Q: Decide whether x^2 can hit 3 modulo 7.

   ```python
   import sympy
   print('solution exists' if 3 in sympy.quadratic_residues(7) else 'no solution')
   ```

   stdout: `no solution`

#### `sympy.reduced_totient`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: lambda(n), the least universal exponent.

1. 16.27 Primitive roots, discrete logs, Jacobi symbols, Carmichael function (proposed) (c). Q: Give the Carmichael function value lambda(30).

   ```python
   import sympy
   print(sympy.reduced_totient(30))
   ```

   stdout: `4`

2. 16.27 Primitive roots, discrete logs, Jacobi symbols, Carmichael function (proposed) (c). Q: What is the least k with a^k = 1 (mod 72) for every a coprime to 72?

   ```python
   import sympy
   print(sympy.reduced_totient(8 * 9))
   ```

   stdout: `6`

3. 16.27 Primitive roots, discrete logs, Jacobi symbols, Carmichael function (proposed) (c). Q: Does a^lambda(30) = 1 (mod 30) hold for a = 7? Answer yes or no.

   ```python
   import sympy
   print('yes' if 7 ** sympy.reduced_totient(30) % 30 == 1 else 'no')
   ```

   stdout: `yes`

#### `sympy.totient`

HEAD: 1 shape(s), stages 16.3 (1). Plan: 3 planned shapes, 3 with HEAD. Host type b (mix ab).

Question form: Euler phi: the value, and Euler reduction of an exponent.

1. 16.3 Order Modulo n (a). Q: Use Euler's phi to count units modulo 72. (HEAD shape)

   ```python
   import sympy
   print(sympy.totient(72))
   ```

   stdout: `24`

2. 16.3 Order Modulo n (a). Q: Use Euler reduction to compute 2^99 (mod 27).

   ```python
   import sympy
   print(2 ** (99 % sympy.totient(27)) % 27)
   ```

   stdout: `26`

3. 16.12 Multiplicative Functions (b). Q: Use coprime multiplicativity to compute phi, tau, sigma for 25*36.

   ```python
   import sympy
   print((sympy.totient(25 * 36), sympy.divisor_count(25 * 36), sympy.divisor_sigma(25 * 36)))
   ```

   stdout: `(240, 27, 2821)`

#### `sympy.viete`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: Vieta relations of a polynomial in the question's root letters.

1. 12.3 Vieta Transforms (b) [lean-band]. Q: Let alpha, beta be the roots of x^2+12x+35=0. Find (alpha-1)(beta-1).

   ```python
   import sympy
   x, alpha, beta = sympy.symbols('x alpha beta')
   (s, sv), (p, pv) = sympy.viete(x ** 2 + 12 * x + 35, [alpha, beta], x)
   print(pv - sv + 1)
   ```

   stdout: `48`

2. 7.4 Vieta Root Transformations (b). Q: Let alpha, beta be roots of x^2 - 1,100x + 100,000 = 0. Obtain the monic equation with roots -5 alpha and -5 beta.

   ```python
   import sympy
   x, z, alpha, beta = sympy.symbols('x z alpha beta')
   (s, sv), (p, pv) = sympy.viete(x ** 2 - 1100 * x + 100000, [alpha, beta], x)
   print(sympy.expand(z ** 2 + 5 * sv * z + 25 * pv))
   ```

   stdout: `z**2 + 5500*z + 2500000`

3. 51.3 Vieta Jumping Atoms (b). Q: Find the other root by Vieta's sum relation. Given x^2-7x+12=0, one root r=4.

   ```python
   import sympy
   x, r, s = sympy.symbols('x r s')
   print(sympy.viete(x ** 2 - 7 * x + 12, [r, s], x)[0][1] - 4)
   ```

   stdout: `3`

### Bucket B4

#### `itertools.accumulate`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix bc).

Question form: The question names the cumulative quantity (partial sum, CDF value, running maximum).

1. 6.15.5 Partial sums and progression tests (proposed) (c). Q: For the arithmetic sequence 3, 7, 11, ... find the least n with S_n > 200.

   ```python
   import itertools
   print(next(n for n, s in enumerate(itertools.accumulate(itertools.count(3, 7 - 3)), 1) if s > 200))
   ```

   stdout: `10`

2. 80.12 CDF/Survival Asked (b). Q: X has support (x,P): (-1,1/9), (2,4/9), (7,4/9). Find the CDF value F(t)=P(X<=t) at t=2.

   ```python
   from fractions import Fraction
   import itertools
   print(list(itertools.accumulate([Fraction(1, 9), Fraction(4, 9), Fraction(4, 9)]))[1])
   ```

   stdout: `5/9`

3. 31.16 Runs, modes and cumulative distributions (proposed) (c). Q: In the list [3, 1, 4, 1, 5, 9, 2, 6], how many entries are larger than every earlier entry?

   ```python
   import itertools
   print(len(set(itertools.accumulate([3, 1, 4, 1, 5, 9, 2, 6], max))))
   ```

   stdout: `4`

#### `itertools.chain`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix ab).

Question form: The question gives blocks or edge pairs that the program flattens.

1. 35.7 Equivalence Classes and Partitions (b). Q: Do the blocks B partition D (disjoint cover)? Use the stated carrier: D=[a,b,c], B=[[b,c],[a]].

   ```python
   import itertools
   print('partition' if sorted(itertools.chain(['b', 'c'], ['a'])) == sorted(['a', 'b', 'c']) else 'not_partition')
   ```

   stdout: `partition`

2. 35.11 Graph Basics (a). Q: Compute the degree of c. Here V=[a,b,c], E=[(a,c),(b,c)].

   ```python
   import itertools
   print(sum(1 for v in itertools.chain(('a', 'c'), ('b', 'c')) if v == 'c'))
   ```

   stdout: `2`

3. 35.1 Set Operations (a). Q: Compute the union of the finite sets. Use the stated carrier: L=[a,c], R=[c,d,e].

   ```python
   import itertools
   print(sorted(set(itertools.chain(['a', 'c'], ['c', 'd', 'e']))))
   ```

   stdout: `['a', 'c', 'd', 'e']`

#### `itertools.combinations_with_replacement`

HEAD: 1 shape(s), stages 16.8 (1). Plan: 3 planned shapes, 3 with HEAD. Host type b (mix ab).

Question form: Unordered choices with repetition, or pairs x <= y named by the question.

1. 15.12 Stars and Bars with Bounds (b). Q: How many ways can 6 identical balls go into 3 boxes?

   ```python
   import itertools
   print(sum(1 for _ in itertools.combinations_with_replacement(range(3), 6)))
   ```

   stdout: `28`

2. 16.24 All Two-Square Pairs (b). Q: List every pair (x, y) of integers with 0 <= x <= y and x^2+y^2=65; answer no solution if there is none.

   ```python
   import itertools
   import math
   print([p for p in itertools.combinations_with_replacement(range(math.isqrt(65) + 1), 2) if p[0] ** 2 + p[1] ** 2 == 65])
   ```

   stdout: `[(1, 8), (4, 7)]`

3. 16.8 Bounding Integer Solutions (a). Q: Use bounded search to list the factor pairs of 96 (existing shape at HEAD).

   ```python
   import itertools
   import math
   import sympy
   print(sympy.FiniteSet(*(p for p in itertools.combinations_with_replacement(sympy.divisors(96), 2) if math.prod(p) == 96)))
   ```

   stdout: `{(1, 96), (2, 48), (3, 32), (4, 24), (6, 16), (8, 12)}`

#### `itertools.groupby`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix bc).

Question form: The question asks about runs of equal values (longest run, mode count, no two adjacent equal).

1. 41.3 Encoding and Decoding Maps (b). Q: Encoding and decoding maps: count the admissible strings with alphabet a=3, length L=4, adjacent letters different.

   ```python
   import itertools
   print(sum(1 for w in itertools.product(range(3), repeat=4) if all(len(list(g)) == 1 for _, g in itertools.groupby(w))))
   ```

   stdout: `24`

2. 31.16 Runs, modes and cumulative distributions (proposed) (c). Q: The sorted list [1, 2, 2, 3, 3, 3] is given. How many times does the most common value appear?

   ```python
   import itertools
   print(max(len(list(g)) for _, g in itertools.groupby([1, 2, 2, 3, 3, 3])))
   ```

   stdout: `3`

3. 31.16 Runs, modes and cumulative distributions (proposed) (c). Q: In the toss sequence HHTHHHT, what is the longest run of H?

   ```python
   import itertools
   print(max(len(list(g)) for k, g in itertools.groupby('HHTHHHT') if k == 'H'))
   ```

   stdout: `3`

#### `itertools.islice`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: An index or a count of first terms of a stream the question defines.

1. 3.14.1 Repeating-decimal digits (proposed) (c). Q: 1/7 = 0.\overline{142857}. What is the 20th digit after the decimal point?

   ```python
   import itertools
   print(next(itertools.islice(itertools.cycle('142857'), 20 - 1, None)))
   ```

   stdout: `4`

2. 8.12 Listing and counting primes (proposed) (c). Q: List the first 5 primes greater than 100.

   ```python
   import itertools
   import sympy
   print(list(itertools.islice((p for p in itertools.count(100 + 1) if sympy.isprime(p)), 5)))
   ```

   stdout: `[101, 103, 107, 109, 113]`

3. 16.28 Continued fractions of square roots (proposed) (c). Q: Give the first four convergents of the continued fraction of sqrt(23).

   ```python
   import itertools
   import sympy
   print(list(itertools.islice(sympy.continued_fraction_convergents(sympy.continued_fraction_periodic(0, 1, 23)), 4)))
   ```

   stdout: `[4, 5, 19/4, 24/5]`

#### `itertools.pairwise`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix bc).

Question form: Consecutive differences or consecutive comparisons of a stated list.

1. 6.15.5 Partial sums and progression tests (proposed) (c). Q: Is 2, 5, 8, 11, 14 an arithmetic progression? Give the common difference, or not arithmetic.

   ```python
   import itertools
   d = [b - a for a, b in itertools.pairwise([2, 5, 8, 11, 14])]
   print(d[0] if min(d) == max(d) else 'not arithmetic')
   ```

   stdout: `3`

2. 15.24 Ascents and runs in sequences (proposed) (c). Q: How many ascents does the permutation [3, 1, 4, 2, 5] have?

   ```python
   import itertools
   print(sum(1 for a, b in itertools.pairwise([3, 1, 4, 2, 5]) if a < b))
   ```

   stdout: `2`

3. 11.7 Shoelace Area (b) [lean-band]. Q: Vertices A=(-99, -1), B=(1, -1), C=(-99, 99) are listed in order. Recover the oriented (signed) area of ABC.

   ```python
   from fractions import Fraction
   import itertools
   print(sum(Fraction(p[0] * q[1] - q[0] * p[1], 2) for p, q in itertools.pairwise([(-99, -1), (1, -1), (-99, 99), (-99, -1)])))
   ```

   stdout: `5000`

#### `math.perm`

HEAD: 1 shape(s), stages 15.1 (1). Plan: 3 planned shapes, 3 with HEAD. Host type a (mix a).

Question form: Ordered selections; complement counts of arrangements.

1. 15.1 Complement Counting (a). Q: Using a complement, how many arrangements of 5 people keep two named people non-adjacent? (HEAD shape)

   ```python
   import math
   print(math.factorial(5 - 2) * math.perm(5 - 1, 2))
   ```

   stdout: `72`

2. 15.10 Restricted Permutations (a). Q: 7 runners finish a race. How many finishing orders keep runner A out of first place?

   ```python
   import math
   print(math.perm(7) - math.perm(7 - 1))
   ```

   stdout: `4320`

3. 15.10 Restricted Permutations (a). Q: 7 runners finish a race. How many finishing orders keep runner A out of first place? (first place chosen first)

   ```python
   import math
   print(math.perm(7 - 1, 1) * math.perm(7 - 1))
   ```

   stdout: `4320`

#### `sympy.bell`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: Partitions of a set into non-empty blocks.

1. 15.21 Set partitions: Stirling and Bell numbers (proposed) (c). Q: In how many ways can a 5-element set be split into non-empty blocks?

   ```python
   import sympy
   print(sympy.bell(5))
   ```

   stdout: `52`

2. 15.21 Set partitions: Stirling and Bell numbers (proposed) (c). Q: In how many partitions of a 6-element set is element 1 alone in its block?

   ```python
   import sympy
   print(sympy.bell(6 - 1))
   ```

   stdout: `52`

3. 15.21 Set partitions: Stirling and Bell numbers (proposed) (c). Q: How many partitions of a 6-element set have at least two blocks?

   ```python
   import sympy
   print(sympy.bell(6) - 1)
   ```

   stdout: `202`

#### `sympy.catalan`

HEAD: 1 shape(s), stages 15.13 (1). Plan: 3 planned shapes, 3 with HEAD. Host type b (mix ab).

Question form: Catalan objects (Dyck paths, matchings, brackets).

1. 15.13 Catalan Recognition (a). Q: How many Dyck paths have 4 up-steps and 4 down-steps? (HEAD shape)

   ```python
   import sympy
   print(sympy.catalan(4))
   ```

   stdout: `14`

2. 41.4 Catalan Object Models (b). Q: Count the non-crossing matchings of 14 points.

   ```python
   import sympy
   print(sympy.catalan(14 // 2))
   ```

   stdout: `429`

3. 61.6 Combinatorics Proof Assemblies (b). Q: Report the n-th Catalan number reduced mod m for n=11, m=435.

   ```python
   import sympy
   print(sympy.catalan(11) % 435)
   ```

   stdout: `61`

#### `sympy.combsimp`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: Simplify a ratio of factorials or binomials.

Note: combsimp of a binomial expression with a (n-k)/(k+1) factor returns gamma functions (measured); draw factorial ratios that close to a polynomial or 1/(n+c).

1. 15.22 Multinomial coefficients and factorial identities (proposed) (c). Q: Simplify C(n, k+1)/C(n, k).

   ```python
   import sympy
   n, k = sympy.symbols('n k')
   print(sympy.combsimp(sympy.binomial(n, k + 1) / sympy.binomial(n, k)))
   ```

   stdout: `-(k - n)/(k + 1)`

2. 15.22 Multinomial coefficients and factorial identities (proposed) (c). Q: Simplify (n+1)!/(n-1)!.

   ```python
   import sympy
   n = sympy.symbols('n')
   print(sympy.combsimp(sympy.factorial(n + 1) / sympy.factorial(n - 1)))
   ```

   stdout: `n*(n + 1)`

3. 15.22 Multinomial coefficients and factorial identities (proposed) (c). Q: Simplify n (n-1)!/(n+1)!.

   ```python
   import sympy
   n = sympy.symbols('n')
   print(sympy.combsimp(n * sympy.factorial(n - 1) / sympy.factorial(n + 1)))
   ```

   stdout: `1/(n + 1)`

#### `sympy.Contains`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix bc).

Question form: Is a value in a stated interval or solution set.

1. 53.5 Estimator and Interval Mechanics (b). Q: Give the sample mean and whether it lies in the margin interval. Given sample=[9,12,12], mu0=1, margin=3.

   ```python
   import sympy
   m = sympy.Rational(9 + 12 + 12, 3)
   print((m, 'inside' if sympy.Contains(m, sympy.Interval(1 - 3, 1 + 3)) else 'outside'))
   ```

   stdout: `(11, 'outside')`

2. 72.15 IVT Bracket Asked (b). Q: Let f(x)=1+3x. On [-3,0], does the IVT guarantee a solution of f(x)=-1? Answer IVT_ok or IVT_na.

   ```python
   import sympy
   print('IVT_ok' if sympy.Contains(-1, sympy.Interval(1 + 3 * -3, 1 + 3 * 0)) else 'IVT_na')
   ```

   stdout: `IVT_ok`

3. 6.12.6 Membership and overlap of solution sets (proposed) (c). Q: Is x = 3/2 a solution of |2x - 1| <= 3? Answer yes or no.

   ```python
   import sympy
   x = sympy.symbols('x')
   print('yes' if sympy.Contains(sympy.Rational(3, 2), sympy.solveset(sympy.Abs(2 * x - 1) <= 3, x, sympy.S.Reals)) else 'no')
   ```

   stdout: `yes`

#### `sympy.EmptySet`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix ac).

Question form: A verdict on whether a computed set is empty.

1. 16.1 Modular Obstruction (a). Q: Solve x^2 = 2 (mod 4) over the residues mod 4, or prove there is no solution.

   ```python
   import sympy
   S = sympy.FiniteSet(*(r for r in range(4) if (r ** 2 - 2) % 4 == 0))
   print('no solution' if S == sympy.EmptySet else S)
   ```

   stdout: `no solution`

2. 6.12.6 Membership and overlap of solution sets (proposed) (c). Q: Do the intervals [1, 2] and [3, 4] share any point? Answer common point or no common point.

   ```python
   import sympy
   print('no common point' if sympy.Intersection(sympy.Interval(1, 2), sympy.Interval(3, 4)) == sympy.EmptySet else 'common point')
   ```

   stdout: `no common point`

3. 6.12.6 Membership and overlap of solution sets (proposed) (c). Q: Does the system x > 3 and x < 1 have a solution? Answer solution or no solution.

   ```python
   import sympy
   x = sympy.symbols('x')
   print('no solution' if sympy.Intersection(sympy.solveset(x > 3, x, sympy.S.Reals), sympy.solveset(x < 1, x, sympy.S.Reals)) == sympy.EmptySet else 'solution')
   ```

   stdout: `no solution`

#### `sympy.factorial2`

HEAD: 1 shape(s), stages 15.8 (1). Plan: 3 planned shapes, 3 with HEAD. Host type c (mix ac).

Question form: Double factorials: perfect matchings, odd products.

1. 15.8 Graph Interpretation (a). Q: Count the ways to split 8 labelled points into unordered pairs. (HEAD shape)

   ```python
   import sympy
   print(sympy.factorial2(8 - 1))
   ```

   stdout: `105`

2. 15.8 Graph Interpretation (a). Q: In how many ways can 4 pairs be formed from 8 people?

   ```python
   import sympy
   print(sympy.factorial2(2 * 4 - 1))
   ```

   stdout: `105`

3. 6.15.6 Finite products (proposed) (c). Q: Evaluate 1*3*5*...*15.

   ```python
   import sympy
   print(sympy.factorial2(15))
   ```

   stdout: `2027025`

#### `sympy.fibonacci`

HEAD: 1 shape(s), stages 15.4 (1). Plan: 3 planned shapes, 3 with HEAD. Host type b (mix ab).

Question form: Fibonacci counts and Fibonacci-like recurrences.

1. 15.4 Recurrence State Selection (a). Q: How many ways can a 1x4 board be tiled by squares and dominoes? (HEAD shape)

   ```python
   import sympy
   print(sympy.fibonacci(4 + 1))
   ```

   stdout: `5`

2. 43.2 Recurrence from Denominator (b). Q: Compute a_5 for a_0=0, a_1=3, a_n=a_{n-1}+a_{n-2}.

   ```python
   import sympy
   print(3 * sympy.fibonacci(5))
   ```

   stdout: `15`

3. 43.6 Generating Function Assembly (b). Q: Unroll a_0=1, a_1=1, a_n=a_{n-1}+a_{n-2} to a_5, then count balanced brackets with a_5 pairs.

   ```python
   import sympy
   print(sympy.catalan(sympy.fibonacci(5 + 1)))
   ```

   stdout: `1430`

#### `sympy.functions.combinatorial.numbers.stirling`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: Stirling numbers (blocks, surjections, cycles).

1. 15.21 Set partitions: Stirling and Bell numbers (proposed) (c). Q: In how many ways can 6 distinct balls go into 3 identical boxes, none empty?

   ```python
   import sympy
   print(sympy.functions.combinatorial.numbers.stirling(6, 3))
   ```

   stdout: `90`

2. 15.21 Set partitions: Stirling and Bell numbers (proposed) (c). Q: How many onto functions are there from a 6-set to a 3-set?

   ```python
   import math
   import sympy
   print(math.factorial(3) * sympy.functions.combinatorial.numbers.stirling(6, 3))
   ```

   stdout: `540`

3. 15.21 Set partitions: Stirling and Bell numbers (proposed) (c). Q: How many permutations of 5 elements have exactly 2 cycles?

   ```python
   import sympy
   print(sympy.functions.combinatorial.numbers.stirling(5, 2, kind=1))
   ```

   stdout: `50`

#### `sympy.harmonic`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: Harmonic numbers (coupon collector, sums of reciprocals).

1. 31.17 Coupon collector and harmonic numbers (proposed) (c). Q: What is the expected number of draws to collect all 5 coupons?

   ```python
   import sympy
   print(5 * sympy.harmonic(5))
   ```

   stdout: `137/12`

2. 31.17 Coupon collector and harmonic numbers (proposed) (c). Q: Compute 1 + 1/2 + ... + 1/10.

   ```python
   import sympy
   print(sympy.harmonic(10))
   ```

   stdout: `7381/2520`

3. 31.17 Coupon collector and harmonic numbers (proposed) (c). Q: Compute 1/6 + 1/7 + ... + 1/10.

   ```python
   import sympy
   print(sympy.harmonic(10) - sympy.harmonic(5))
   ```

   stdout: `1627/2520`

#### `sympy.multinomial_coefficients`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: A multinomial coefficient read from the table.

1. 15.22 Multinomial coefficients and factorial identities (proposed) (c). Q: Find the coefficient of x^2 y z^3 in (x + y + z)^6.

   ```python
   import sympy
   print(sympy.multinomial_coefficients(3, 6)[2, 1, 3])
   ```

   stdout: `60`

2. 15.22 Multinomial coefficients and factorial identities (proposed) (c). Q: How many distinct terms does (a + b + c)^4 have when expanded?

   ```python
   import sympy
   print(len(sympy.multinomial_coefficients(3, 4)))
   ```

   stdout: `15`

3. 15.22 Multinomial coefficients and factorial identities (proposed) (c). Q: Find the coefficient of x^2 y^2 z^3 in (x + y + z)^6 (0 if the term does not appear).

   ```python
   import sympy
   print(sympy.multinomial_coefficients(3, 6).get((2, 2, 3), 0))
   ```

   stdout: `0`

#### `sympy.partition`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: p(n), unrestricted integer partitions.

1. 15.23 Integer partitions (proposed) (c). Q: In how many ways can 10 be written as a sum of positive integers, ignoring order?

   ```python
   import sympy
   print(sympy.partition(10))
   ```

   stdout: `42`

2. 15.23 Integer partitions (proposed) (c). Q: How many partitions of 10 have no part equal to 1?

   ```python
   import sympy
   print(sympy.partition(10) - sympy.partition(10 - 1))
   ```

   stdout: `12`

3. 15.23 Integer partitions (proposed) (c). Q: What is p(1) + p(2) + ... + p(6)?

   ```python
   import sympy
   print(sum(sympy.partition(k) for k in range(1, 6 + 1)))
   ```

   stdout: `29`

#### `sympy.rf`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix abc).

Question form: Rising factorials: multiset counts (the counting.py multisets emitter) and products n(n+1)...(n+k-1).

Note: Kept, not dropped: ops/counting.py:518 emits sympy.rf(k, n) / sympy.factorial(n) for multisets (no HEAD row yet).

1. 15.12 Stars and Bars with Bounds (b). Q: How many ways can 6 identical balls go into 3 boxes?

   ```python
   import sympy
   print(sympy.rf(3, 6) / sympy.factorial(6))
   ```

   stdout: `28`

2. 6.2.1 Basic FOIL (a). Q: Write n(n + 1)(n + 2) in standard polynomial form.

   ```python
   import sympy
   n = sympy.symbols('n')
   print(sympy.expand(sympy.rf(n, 3)))
   ```

   stdout: `n**3 + 3*n**2 + 2*n`

3. 15.22 Multinomial coefficients and factorial identities (proposed) (c). Q: Simplify n(n+1)...(n+k) / (n(n+1)...(n+k-1)).

   ```python
   import sympy
   n, k = sympy.symbols('n k')
   print(sympy.combsimp(sympy.rf(n, k + 1) / sympy.rf(n, k)))
   ```

   stdout: `k + n`

#### `sympy.subfactorial`

HEAD: 2 shape(s), stages 15.1 (1), 15.11 (1), 15.9 (1). Plan: 3 planned shapes, 3 with HEAD. Host type a (mix a).

Question form: Derangement counts.

1. 15.11 Derangements (a). Q: 6 letters go into 6 addressed envelopes. In how many ways does no letter reach its own envelope? (HEAD shape)

   ```python
   import sympy
   print(sympy.subfactorial(6))
   ```

   stdout: `265`

2. 15.1 Complement Counting (a). Q: Using a complement, how many permutations of 2 items move at least one item? (HEAD shape)

   ```python
   import math
   import sympy
   print(math.factorial(2) - sympy.subfactorial(2))
   ```

   stdout: `1`

3. 15.11 Derangements (a). Q: 7 letters go into 7 addressed envelopes. In how many ways do exactly 2 letters reach their own envelopes?

   ```python
   import math
   import sympy
   print(math.comb(7, 2) * sympy.subfactorial(7 - 2))
   ```

   stdout: `924`

#### `sympy.subsets`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix abc).

Question form: Subsets of a stated set, all sizes at once.

1. 15.3 Bijections (a). Q: A set has 12 elements. How many of its subsets contain element 1?

   ```python
   import sympy
   print(sum(1 for s in sympy.subsets(range(1, 12 + 1)) if 1 in s))
   ```

   stdout: `2048`

2. 15.24 Ascents and runs in sequences (proposed) (c). Q: How many subsets of {1, 2, 3, 4, 5} have sum 7?

   ```python
   import sympy
   print(sum(1 for s in sympy.subsets([1, 2, 3, 4, 5]) if sum(s) == 7))
   ```

   stdout: `3`

3. 17.3 Counting vs Recurrence (b) [lean-band]. Q: How many subsets does a 6-element set have?

   ```python
   import sympy
   print(len(list(sympy.subsets(range(6)))))
   ```

   stdout: `64`

### Bucket B5

#### `.area`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix bc).

Question form: Area of a geometric object.

1. 11.7 Shoelace Area (b) [lean-band]. Q: Vertices A=(-99, -1), B=(1, -1), C=(-99, 99) are listed in order. Recover the oriented (signed) area of ABC.

   ```python
   import sympy
   print(sympy.Polygon(sympy.Point(-99, -1), sympy.Point(1, -1), sympy.Point(-99, 99)).area)
   ```

   stdout: `5000`

2. 5.13 Coordinate geometry with points (proposed) (c). Q: Find the area of the triangle with vertices A=(0, 0), B=(4, 0), C=(1, 3).

   ```python
   import sympy
   print(abs(sympy.Triangle(sympy.Point(0, 0), sympy.Point(4, 0), sympy.Point(1, 3)).area))
   ```

   stdout: `6`

3. 5.13 Coordinate geometry with points (proposed) (c). Q: Find the area of the circle with centre (1, 2) through (4, 6).

   ```python
   import sympy
   print(sympy.Circle(sympy.Point(1, 2), sympy.Point(1, 2).distance(sympy.Point(4, 6))).area)
   ```

   stdout: `25*pi`

#### `.cols`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix ab).

Question form: Column count gates a product or gives a nullity.

1. 32.4 Matrix Multiplication (a). Q: Compute the matrix product AB. A=[[-7,-1,-6],[6,5,6]], B=[[3,-3],[-6,6]].

   ```python
   import sympy
   A = sympy.Matrix([[-7, -1, -6], [6, 5, 6]])
   B = sympy.Matrix([[3, -3], [-6, 6]])
   print(A * B if A.cols == B.rows else 'rejected:incompatible_dimensions')
   ```

   stdout: `rejected:incompatible_dimensions`

2. 54.1 Rank Nullity Proof Atom (b). Q: Give the rank and nullity of A. A=[[3,3,3],[-9,-9,-9],[-3,-3,-3]].

   ```python
   import sympy
   A = sympy.Matrix([[3, 3, 3], [-9, -9, -9], [-3, -3, -3]])
   r = len(A.rref()[1])
   print((r, A.cols - r))
   ```

   stdout: `(1, 2)`

3. 33.1 Linear Independence (b). Q: Are the columns of A=[[1,2],[2,4],[3,6]] linearly independent? Answer independent or dependent.

   ```python
   import sympy
   A = sympy.Matrix([[1, 2], [2, 4], [3, 6]])
   print('independent' if len(A.rref()[1]) == A.cols else 'dependent')
   ```

   stdout: `dependent`

#### `.cross`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: Cross products: lines through homogeneous points, 2-D orientation.

1. 64.2 Projective Lines and Duality (b). Q: Give line l through [-3:0:-3] and [3:3:3].

   ```python
   import sympy
   l = sympy.Matrix([-3, 0, -3]).cross(sympy.Matrix([3, 3, 3]))
   print(list(l / sympy.gcd_list(list(l))))
   ```

   stdout: `[1, 0, -1]`

2. 48.3 Parallel Auxiliary Lines (b). Q: Are the directions u=[2,4], v=[1,-1] parallel? Give the cross value.

   ```python
   import sympy
   print(sympy.Matrix([2, 4, 0]).cross(sympy.Matrix([1, -1, 0]))[2])
   ```

   stdout: `-6`

3. 58.1 Coordinate Predicate Atoms (b). Q: Compute the collinearity determinant of (A,B,C) for A=(-3,0), B=(1,1), C=(5,3).

   ```python
   import sympy
   print(sympy.Matrix([1 - -3, 1 - 0, 0]).cross(sympy.Matrix([5 - -3, 3 - 0, 0]))[2])
   ```

   stdout: `4`

#### `.det`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: Determinants: area scaling, collinearity, invertibility.

1. 58.1 Coordinate Predicate Atoms (b). Q: Compute the collinearity determinant of (A,B,C) for A=(-3,0), B=(1,1), C=(5,3).

   ```python
   import sympy
   print(sympy.Matrix([[1 - -3, 1 - 0], [5 - -3, 3 - 0]]).det())
   ```

   stdout: `4`

2. 64.4 Affine Invariants (b). Q: Matrix A=(5,-1;6,5) maps a region of area 35. Find the image area.

   ```python
   import sympy
   print(abs(sympy.Matrix([[5, -1], [6, 5]]).det()) * 35)
   ```

   stdout: `1085`

3. 33.2 Basis and Dimension (b). Q: Do c1=[-4,-1], c2=[-12,-3] form a basis of R^2? Answer basis or not_basis.

   ```python
   import sympy
   print('basis' if sympy.Matrix([[-4, -12], [-1, -3]]).det() != 0 else 'not_basis')
   ```

   stdout: `not_basis`

#### `.difference`

HEAD: 1 shape(s), stages 35.1 (1). Plan: 3 planned shapes, 3 with HEAD. Host type b (mix ab).

Question form: Set difference of finite sets.

1. 35.1 Set Operations (a). Q: Compute the union, intersection, and difference of L=[a,c], R=[c,d,e]. (HEAD shape)

   ```python
   L = {'a', 'c'}
   R = {'c', 'd', 'e'}
   print((sorted(L.union(R)), sorted(L.intersection(R)), sorted(L.difference(R))))
   ```

   stdout: `(['a', 'c', 'd', 'e'], ['c'], ['a'])`

2. 15.1 Complement Counting (a). Q: Count the integers from 1 to 7 that avoid divisibility by 2.

   ```python
   print(len(set(range(1, 7 + 1)).difference(range(2, 7 + 1, 2))))
   ```

   stdout: `4`

3. 31.15 Probability and Statistics Assembly (b). Q: Assemble P(A^c) for Omega=[2,3,4,7,8,9,11,15,16,18], A=[2,4,7,8,11,15,16,18].

   ```python
   from fractions import Fraction
   print(Fraction(len({2, 3, 4, 7, 8, 9, 11, 15, 16, 18}.difference({2, 4, 7, 8, 11, 15, 16, 18})), 10))
   ```

   stdout: `1/5`

#### `.distance`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: Distances between points.

1. 62.3 Geometry plus Algebra Handoff (b). Q: Compute the positive x with x^2=|AB|^2 for A=(0,-3), B=(20,18).

   ```python
   import sympy
   print(sympy.Point(0, -3).distance(sympy.Point(20, 18)))
   ```

   stdout: `29`

2. 58.5 Geometry Leaf Assemblies (b). Q: Compute |OM|^2 where M is the midpoint of AB for A=(-6,0), B=(-6,6), O=(0,0).

   ```python
   import sympy
   print(sympy.Point(0, 0).distance(sympy.Point(-6, 0).midpoint(sympy.Point(-6, 6))) ** 2)
   ```

   stdout: `45`

3. 58.3 Similarity and Power Leaves (b). Q: Find the power of P w.r.t. the circle (O,r) given O=(1,3), P=(7,3), r=5.

   ```python
   import sympy
   print(sympy.Point(7, 3).distance(sympy.Point(1, 3)) ** 2 - 5 ** 2)
   ```

   stdout: `11`

#### `.dot`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: Dot products: projections, incidence, pre-activations.

1. 33.7 Orthogonality and Projections (b). Q: Compute the orthogonal projection of v onto u. u=[-4,-1], v=[-4,2].

   ```python
   import sympy
   u = sympy.Matrix([-4, -1])
   print(list(sympy.Matrix([-4, 2]).dot(u) / u.dot(u) * u))
   ```

   stdout: `[-56/17, -14/17]`

2. 64.1 Homogeneous Coordinates and Incidence (b). Q: Check incidence for P=[9:-18:9], l=(3,3,3).

   ```python
   import sympy
   print(sympy.Matrix([9, -18, 9]).dot(sympy.Matrix([3, 3, 3])) == 0)
   ```

   stdout: `True`

3. 78.16 Logistic Pre-Activation Asked (b). Q: Let w=[-3,1], x=[-3,4], b=2. Find the pre-activation z=w.x+b.

   ```python
   import sympy
   print(sympy.Matrix([-3, 1]).dot(sympy.Matrix([-3, 4])) + 2)
   ```

   stdout: `15`

#### `.eigenvals`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: Eigenvalues: listing, definiteness, largest variance.

1. 33.4 Eigenvalues (b). Q: Find the eigenvalues of A. Here A=[[1,4],[0,6]].

   ```python
   import sympy
   print(sorted(sympy.Matrix([[1, 4], [0, 6]]).eigenvals()))
   ```

   stdout: `[1, 6]`

2. 54.4 Definiteness and Quadratic Forms (b). Q: Classify the definiteness of the symmetric matrix A=[[4,3],[3,4]].

   ```python
   import sympy
   print('positive_definite' if all(e > 0 for e in sympy.Matrix([[4, 3], [3, 4]]).eigenvals()) else 'not_positive_definite')
   ```

   stdout: `positive_definite`

3. 83.16 Maximum Variance Asked (b). Q: A distribution has covariance [[5,0],[0,3]]. Find the larger eigenvalue.

   ```python
   import sympy
   print(max(sympy.Matrix([[5, 0], [0, 3]]).eigenvals()))
   ```

   stdout: `5`

#### `.intersection`

HEAD: 1 shape(s), stages 35.1 (1). Plan: 3 planned shapes, 3 with HEAD. Host type c (mix ac).

Question form: Intersections of sets, intervals or lines.

1. 35.1 Set Operations (a). Q: Compute the union, intersection, and difference of L=[a,c], R=[c,d,e]. (HEAD shape)

   ```python
   L = {'a', 'c'}
   R = {'c', 'd', 'e'}
   print((sorted(L.union(R)), sorted(L.intersection(R)), sorted(L.difference(R))))
   ```

   stdout: `(['a', 'c', 'd', 'e'], ['c'], ['a'])`

2. 6.12.4 Compound Inequality (AND) (a). Q: Find the root of -12 < 5y - 7 < 28?

   ```python
   import sympy
   y = sympy.symbols('y')
   print(sympy.solveset(5 * y - 7 > -12, y, sympy.S.Reals).intersection(sympy.solveset(5 * y - 7 < 28, y, sympy.S.Reals)))
   ```

   stdout: `Interval.open(-1, 7)`

3. 5.13 Coordinate geometry with points (proposed) (c). Q: Find the intersection point of line AB and line CD for A=(0,0), B=(2,2), C=(0,2), D=(2,0).

   ```python
   import sympy
   print(sympy.Line(sympy.Point(0, 0), sympy.Point(2, 2)).intersection(sympy.Line(sympy.Point(0, 2), sympy.Point(2, 0))))
   ```

   stdout: `[Point2D(1, 1)]`

#### `.inv`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: Matrix inverses: change of basis, least squares, reconstruction.

1. 33.3 Change of Basis (b). Q: Find the coordinates of x in the basis given by the columns of B. B=[[-7,-1],[-6,6]], x=[-24,0].

   ```python
   import sympy
   print(list(sympy.Matrix([[-7, -1], [-6, 6]]).inv() * sympy.Matrix([-24, 0])))
   ```

   stdout: `[3, 3]`

2. 54.2.3 PDP Inverse Reconstruction (b). Q: Compute A=P D P^-1. P=[[1,1],[0,1]], D=[[5,0],[0,1]].

   ```python
   import sympy
   P = sympy.Matrix([[1, 1], [0, 1]])
   print(P * sympy.Matrix([[5, 0], [0, 1]]) * P.inv())
   ```

   stdout: `Matrix([[5, -4], [0, 1]])`

3. 33.9 Least Squares (b). Q: Solve the least-squares normal equations for x-hat. A=[[1],[3],[1]], b=[3,3,3].

   ```python
   import sympy
   A = sympy.Matrix([[1], [3], [1]])
   print((A.T * A).inv() * A.T * sympy.Matrix([3, 3, 3]))
   ```

   stdout: `Matrix([[15/11]])`

#### `.midpoint`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: Midpoints of segments.

1. 58.4 Auxiliary Construction Discovery (b). Q: Determine the midpoint of segment AB for the data A=(-6,0), B=(-6,6).

   ```python
   import sympy
   print(tuple(sympy.Point(-6, 0).midpoint(sympy.Point(-6, 6))))
   ```

   stdout: `(-6, 3)`

2. 58.5 Geometry Leaf Assemblies (b). Q: Compute |OM|^2 where M is the midpoint of AB for A=(-6,0), B=(-6,6), O=(0,0).

   ```python
   import sympy
   print(sympy.Point(0, 0).distance(sympy.Point(-6, 0).midpoint(sympy.Point(-6, 6))) ** 2)
   ```

   stdout: `45`

3. 48.5 Midpoint and Centroid Constructions (b). Q: Compute the midpoint of AB and the centroid. Given A=[-4,3], B=[6,6], C=[-5,-2].

   ```python
   import sympy
   A = sympy.Point(-4, 3)
   B = sympy.Point(6, 6)
   print((tuple(A.midpoint(B)), tuple(sympy.centroid(A, B, sympy.Point(-5, -2)))))
   ```

   stdout: `((1, 9/2), (-1, 7/3))`

#### `.norm`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: Vector lengths: unit vectors, penalties.

1. 33.15 Normalized Eigenvectors (b). Q: Find a unit eigenvector of A=[[3,0],[0,1]] for eigenvalue 3, starting from v=[2,0].

   ```python
   import sympy
   v = sympy.Matrix([2, 0])
   print(list(v / v.norm()))
   ```

   stdout: `[1, 0]`

2. 37.10 Regularization (b). Q: Compute the L2 penalty lambda|w|^2. w=[-2,-5], lambda=1/4.

   ```python
   import sympy
   print(sympy.Rational(1, 4) * sympy.Matrix([-2, -5]).norm() ** 2)
   ```

   stdout: `29/4`

3. 11.19 Vector and Matrix Geometry Bridge (b) [lean-band]. Q: Find the length of vector v=(9,12).

   ```python
   import sympy
   print(sympy.Matrix([9, 12]).norm())
   ```

   stdout: `15`

#### `.rows`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix ab).

Question form: Row count gates a product or averages over observations.

1. 32.4 Matrix Multiplication (a). Q: Compute the matrix product AB. A=[[-7,-1,-6],[6,5,6]], B=[[3,-3],[-6,6]].

   ```python
   import sympy
   A = sympy.Matrix([[-7, -1, -6], [6, 5, 6]])
   B = sympy.Matrix([[3, -3], [-6, 6]])
   print(A * B if A.cols == B.rows else 'rejected:incompatible_dimensions')
   ```

   stdout: `rejected:incompatible_dimensions`

2. 37.6 Correlation and Standardization (b). Q: Center the values (subtract the mean). values=[-4,2,5].

   ```python
   import sympy
   X = sympy.Matrix([-4, 2, 5])
   print(list(X - sympy.Matrix([sum(X) / X.rows] * X.rows)))
   ```

   stdout: `[-5, 1, 4]`

3. 33.2 Basis and Dimension (b). Q: Do the columns of A=[[1,2,3],[2,4,6]] span R^2? Answer spans or does not span.

   ```python
   import sympy
   A = sympy.Matrix([[1, 2, 3], [2, 4, 6]])
   print('spans' if len(A.rref()[1]) == A.rows else 'does not span')
   ```

   stdout: `does not span`

#### `.rref`

HEAD: 2 shape(s), stages 32.6 (2). Plan: 3 planned shapes, 4 with HEAD. Host type b (mix ab).

Question form: Row reduction: rank, nullity, independence.

1. 32.6 Row Reduction Operations (a). Q: Row-reduce A to reduced row echelon form. A=[[2,6],[9,-7]]. (HEAD shape)

   ```python
   import sympy
   print(sympy.Matrix([[2, 6], [9, -7]]).rref()[0])
   ```

   stdout: `Matrix([[1, 0], [0, 1]])`

2. 54.1 Rank Nullity Proof Atom (b). Q: Give the rank and nullity of A. A=[[3,3,3],[-9,-9,-9],[-3,-3,-3]].

   ```python
   import sympy
   A = sympy.Matrix([[3, 3, 3], [-9, -9, -9], [-3, -3, -3]])
   r = len(A.rref()[1])
   print((r, A.cols - r))
   ```

   stdout: `(1, 2)`

3. 33.1 Linear Independence (b). Q: Are the vectors c1=[-4,-1], c2=[-20,-5] linearly independent? Answer yes or no.

   ```python
   import sympy
   print('yes' if len(sympy.Matrix([[-4, -20], [-1, -5]]).rref()[1]) == 2 else 'no')
   ```

   stdout: `no`

#### `.T`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: Transposes: least squares, quadratic forms.

1. 33.9 Least Squares (b). Q: Solve the least-squares normal equations for x-hat. A=[[1],[3],[1]], b=[3,3,3].

   ```python
   import sympy
   A = sympy.Matrix([[1], [3], [1]])
   print((A.T * A).inv() * A.T * sympy.Matrix([3, 3, 3]))
   ```

   stdout: `Matrix([[15/11]])`

2. 33.10 Quadratic Forms (b). Q: Compute the quadratic form x^T A x. A=[[-4,-1],[-1,-4]], x=[3,3].

   ```python
   import sympy
   x = sympy.Matrix([3, 3])
   print((x.T * sympy.Matrix([[-4, -1], [-1, -4]]) * x)[0])
   ```

   stdout: `-90`

3. 37.5 Covariance Matrix (b). Q: Compute X^T X / n for data=[[8,7],[7,-4],[-1,-4]], n=3.

   ```python
   import sympy
   X = sympy.Matrix([[8, 7], [7, -4], [-1, -4]])
   print(X.T * X / 3)
   ```

   stdout: `Matrix([[38, 32/3], [32/3, 27]])`

#### `.union`

HEAD: 1 shape(s), stages 35.1 (1). Plan: 3 planned shapes, 3 with HEAD. Host type a (mix a).

Question form: Set union of finite sets or solution sets.

1. 35.1 Set Operations (a). Q: Compute the union, intersection, and difference of L=[a,c], R=[c,d,e]. (HEAD shape)

   ```python
   L = {'a', 'c'}
   R = {'c', 'd', 'e'}
   print((sorted(L.union(R)), sorted(L.intersection(R)), sorted(L.difference(R))))
   ```

   stdout: `(['a', 'c', 'd', 'e'], ['c'], ['a'])`

2. 6.12.5 Compound Inequality (OR) (a). Q: Find the root of 3y - 5 < -8 or 3y - 5 > 22?

   ```python
   import sympy
   y = sympy.symbols('y')
   print(sympy.solveset(3 * y - 5 < -8, y, sympy.S.Reals).union(sympy.solveset(3 * y - 5 > 22, y, sympy.S.Reals)))
   ```

   stdout: `Union(Interval.open(-oo, -1), Interval.open(9, oo))`

3. 15.9 Inclusion-Exclusion Overcount Audit (a). Q: How many integers from 1 to 336 are divisible by 2, 3, or 7?

   ```python
   print(len(set(range(2, 336 + 1, 2)).union(range(3, 336 + 1, 3), range(7, 336 + 1, 7))))
   ```

   stdout: `240`

#### `sympy.acos`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: An exact angle from a cosine (inverse trig, angle between vectors).

1. 63.8 Exact reciprocal and inverse trig values (proposed) (c). Q: Find t in [0, pi] with cos t = -1/2.

   ```python
   import sympy
   print(sympy.acos(-sympy.Rational(1, 2)))
   ```

   stdout: `2*pi/3`

2. 63.8 Exact reciprocal and inverse trig values (proposed) (c). Q: Find the angle between u=(1, 0) and v=(1, 1).

   ```python
   import sympy
   u = sympy.Matrix([1, 0])
   v = sympy.Matrix([1, 1])
   print(sympy.acos(u.dot(v) / (u.norm() * v.norm())))
   ```

   stdout: `pi/4`

3. 63.8 Exact reciprocal and inverse trig values (proposed) (c). Q: Give arccos(sqrt(3)/2) in degrees.

   ```python
   import sympy
   print(sympy.deg(sympy.acos(sympy.sqrt(3) / 2)))
   ```

   stdout: `30`

#### `sympy.arg`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: The argument of a complex number.

1. 73.2 Polar and De Moivre (b). Q: Give the argument of z=-3-1i.

   ```python
   import sympy
   print(sympy.arg(-3 - 1 * sympy.I))
   ```

   stdout: `-pi + atan(1/3)`

2. 11.18 Complex Plane Notation Bridge (b) [lean-band]. Q: Find arg(0+1i) in [0, 2pi).

   ```python
   import sympy
   print(sympy.Mod(sympy.arg(0 + 1 * sympy.I), 2 * sympy.pi))
   ```

   stdout: `pi/2`

3. 49.4 Roots of Unity Geometry (b). Q: Angle (degrees) of the 9th power of the primitive 4th root of unity, in [0, 360).

   ```python
   import sympy
   print(sympy.Mod(sympy.deg(sympy.arg(sympy.I ** 9)), 360))
   ```

   stdout: `90`

#### `sympy.asin`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: An exact angle from a sine.

1. 63.8 Exact reciprocal and inverse trig values (proposed) (c). Q: Find t in [-pi/2, pi/2] with sin t = 1/2.

   ```python
   import sympy
   print(sympy.asin(sympy.Rational(1, 2)))
   ```

   stdout: `pi/6`

2. 63.8 Exact reciprocal and inverse trig values (proposed) (c). Q: Give arcsin(-sqrt(2)/2) in degrees.

   ```python
   import sympy
   print(sympy.deg(sympy.asin(-sympy.sqrt(2) / 2)))
   ```

   stdout: `-45`

3. 63.8 Exact reciprocal and inverse trig values (proposed) (c). Q: Compute arcsin(1/2) + arcsin(sqrt(3)/2).

   ```python
   import sympy
   print(sympy.asin(sympy.Rational(1, 2)) + sympy.asin(sympy.sqrt(3) / 2))
   ```

   stdout: `pi/2`

#### `sympy.atan`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: An exact angle from a tangent or a slope.

1. 63.8 Exact reciprocal and inverse trig values (proposed) (c). Q: Find t in (-pi/2, pi/2) with tan t = sqrt(3).

   ```python
   import sympy
   print(sympy.atan(sympy.sqrt(3)))
   ```

   stdout: `pi/3`

2. 63.8 Exact reciprocal and inverse trig values (proposed) (c). Q: What angle (degrees) does the line y = -x make with the positive x-axis?

   ```python
   import sympy
   print(sympy.deg(sympy.atan(-1)) % 180)
   ```

   stdout: `135`

3. 63.9 Multiple-angle expansions and trig identities (proposed) (c). Q: Compute tan(arctan(1/2) + arctan(1/3)).

   ```python
   import sympy
   print(sympy.expand_trig(sympy.tan(sympy.atan(sympy.Rational(1, 2)) + sympy.atan(sympy.Rational(1, 3)))))
   ```

   stdout: `1`

#### `sympy.atan2`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: The angle of a point or complex number in the right quadrant.

1. 73.2 Polar and De Moivre (b). Q: Give the argument of z=-3-1i in (-pi, pi].

   ```python
   import sympy
   print(sympy.atan2(-1, -3))
   ```

   stdout: `-pi + atan(1/3)`

2. 11.18 Complex Plane Notation Bridge (b) [lean-band]. Q: Find arg(0+1i) in [0, 2pi).

   ```python
   import sympy
   print(sympy.Mod(sympy.atan2(1, 0), 2 * sympy.pi))
   ```

   stdout: `pi/2`

3. 11.16 Complex Radian Rotation Bridge (b) [lean-band]. Q: For the n=4 roots of unity, calculate the argument of the k=3 root in [0, 2pi).

   ```python
   import sympy
   print(sympy.Mod(sympy.atan2(sympy.sin(2 * sympy.pi * 3 / 4), sympy.cos(2 * sympy.pi * 3 / 4)), 2 * sympy.pi))
   ```

   stdout: `3*pi/2`

#### `sympy.centroid`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: The centroid of stated vertices.

1. 48.6 Synthetic Geometry Assembly II (b). Q: Assemble the centroid from A=[-4,3], B=[6,6], C=[-5,-2].

   ```python
   import sympy
   print(tuple(sympy.centroid(sympy.Point(-4, 3), sympy.Point(6, 6), sympy.Point(-5, -2))))
   ```

   stdout: `(-1, 7/3)`

2. 48.5 Midpoint and Centroid Constructions (b). Q: Compute the midpoint of AB and the centroid. Given A=[-4,3], B=[6,6], C=[-5,-2].

   ```python
   import sympy
   A = sympy.Point(-4, 3)
   B = sympy.Point(6, 6)
   print((tuple(A.midpoint(B)), tuple(sympy.centroid(A, B, sympy.Point(-5, -2)))))
   ```

   stdout: `((1, 9/2), (-1, 7/3))`

3. 11.3 Centroid Median Ratios (b) [lean-band]. Q: Is G=(1, 1) the centroid of A=(0,0), B=(3,0), C=(0,3)? Answer valid centroid or reject.

   ```python
   import sympy
   print('valid centroid' if sympy.centroid(sympy.Point(0, 0), sympy.Point(3, 0), sympy.Point(0, 3)) == sympy.Point(1, 1) else 'reject')
   ```

   stdout: `valid centroid`

#### `sympy.Circle`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix bc).

Question form: A circle object: membership, tangency, area.

1. 48.1 Cyclic Predicate Repair (b). Q: How many of the points lie on the circle? center O=(0,0), radius^2=10, points=[[3,1],[1,3],[-1,3],[2,2]].

   ```python
   import sympy
   c = sympy.Circle(sympy.Point(0, 0), sympy.sqrt(10))
   print(sum(1 for p in [(3, 1), (1, 3), (-1, 3), (2, 2)] if sympy.Point(p) in c))
   ```

   stdout: `3`

2. 10.9 Line-Circle Strategy (b) [lean-band]. Q: For x^2+y^2=1,000,000, recover whether y=1,000 is tangent.

   ```python
   import sympy
   print('tangent line' if len(sympy.Circle(sympy.Point(0, 0), 1000).intersection(sympy.Line(sympy.Point(0, 1000), sympy.Point(1, 1000)))) == 1 else 'not tangent')
   ```

   stdout: `tangent line`

3. 5.13 Coordinate geometry with points (proposed) (c). Q: Find the area of the circle with centre (1, 2) through (4, 6).

   ```python
   import sympy
   print(sympy.Circle(sympy.Point(1, 2), sympy.Point(1, 2).distance(sympy.Point(4, 6))).area)
   ```

   stdout: `25*pi`

#### `sympy.cos`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: Exact cosine values and cosine laws.

1. 63.5 Unit Circle Exact Coordinates (b). Q: Determine the unit-circle coordinate (cos t, sin t) at t=pi/6.

   ```python
   import sympy
   print((sympy.cos(sympy.pi / 6), sympy.sin(sympy.pi / 6)))
   ```

   stdout: `(sqrt(3)/2, 1/2)`

2. 10.10 Radian-Native Geometry Bridge (b) [lean-band]. Q: Given t=pi/6 rad, what is exact cos(t).

   ```python
   import sympy
   print(sympy.cos(sympy.pi / 6))
   ```

   stdout: `sqrt(3)/2`

3. 9.17 Law of Cosines at 60 Degrees (b) [lean-band]. Q: AB=32, AC=77, angle BAC=60 degrees. How long is BC?

   ```python
   import sympy
   print(sympy.sqrt(32 ** 2 + 77 ** 2 - 2 * 32 * 77 * sympy.cos(sympy.rad(60))))
   ```

   stdout: `67`

#### `sympy.cot`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: Exact cotangent values.

1. 63.8 Exact reciprocal and inverse trig values (proposed) (c). Q: Give cot(pi/6) exactly.

   ```python
   import sympy
   print(sympy.cot(sympy.pi / 6))
   ```

   stdout: `sqrt(3)`

2. 63.8 Exact reciprocal and inverse trig values (proposed) (c). Q: Give cot(3pi/4) exactly.

   ```python
   import sympy
   print(sympy.cot(3 * sympy.pi / 4))
   ```

   stdout: `-1`

3. 63.8 Exact reciprocal and inverse trig values (proposed) (c). Q: Give cot(210 degrees) exactly.

   ```python
   import sympy
   print(sympy.cot(sympy.rad(210)))
   ```

   stdout: `sqrt(3)`

#### `sympy.csc`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: Exact cosecant values.

1. 63.8 Exact reciprocal and inverse trig values (proposed) (c). Q: Give csc(pi/6) exactly.

   ```python
   import sympy
   print(sympy.csc(sympy.pi / 6))
   ```

   stdout: `2`

2. 63.8 Exact reciprocal and inverse trig values (proposed) (c). Q: Give csc(5pi/4) exactly.

   ```python
   import sympy
   print(sympy.csc(5 * sympy.pi / 4))
   ```

   stdout: `-sqrt(2)`

3. 63.8 Exact reciprocal and inverse trig values (proposed) (c). Q: Give csc(300 degrees) exactly.

   ```python
   import sympy
   print(sympy.csc(sympy.rad(300)))
   ```

   stdout: `-2*sqrt(3)/3`

#### `sympy.deg`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix bc).

Question form: Radians to degrees.

1. 63.1 Degree Radian Exact Conversion (b). Q: Convert 7pi/4 rad to degrees.

   ```python
   import sympy
   print(sympy.deg(7 * sympy.pi / 4))
   ```

   stdout: `315`

2. 49.4 Roots of Unity Geometry (b). Q: Angle (degrees) of the 9th power of the primitive 4th root of unity, in [0, 360).

   ```python
   import sympy
   print(sympy.Mod(sympy.deg(2 * sympy.pi * 9 / 4), 360))
   ```

   stdout: `90`

3. 63.8 Exact reciprocal and inverse trig values (proposed) (c). Q: Give arccos(sqrt(3)/2) in degrees.

   ```python
   import sympy
   print(sympy.deg(sympy.acos(sympy.sqrt(3) / 2)))
   ```

   stdout: `30`

#### `sympy.Derivative`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: An unevaluated derivative, then .doit().

1. 36.3 Derivative Power Rule (b). Q: Compute p'(x) by the power rule. Inputs: p(x)=-8x^2 - 6x - 1.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.Derivative(-8 * x ** 2 - 6 * x - 1, x).doit())
   ```

   stdout: `-16*x - 6`

2. 36.4 Product and Chain Rule (b). Q: Compute (f*g)' by the product rule. f(x)=5x - 7, g(x)=4x^2 + 3x + 6.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.expand(sympy.Derivative((5 * x - 7) * (4 * x ** 2 + 3 * x + 6), x).doit()))
   ```

   stdout: `60*x**2 - 26*x + 9`

3. 36.5 Tangent Line (b). Q: Find the tangent line to p(x)=2x^2 - x - 7 at x0=0 (give the slope).

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.Derivative(2 * x ** 2 - x - 7, x).doit().subs(x, 0))
   ```

   stdout: `-1`

#### `sympy.expand_complex`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: Write a complex expression as a + bi.

1. 73.15 Mobius Value-or-Pole Asked (b). Q: Let w=((-1+0i)z+(1+1i))/((-1+1i)z+(1+2i)) at z=0+2i. Find w.

   ```python
   import sympy
   z = 0 + 2 * sympy.I
   print(sympy.expand_complex(((-1 + 0 * sympy.I) * z + (1 + 1 * sympy.I)) / ((-1 + 1 * sympy.I) * z + (1 + 2 * sympy.I))))
   ```

   stdout: `-1 + I`

2. 49.6 Transform Geometry Assembly (b). Q: Rotate z=-4+3i by i, then scale by k=2.

   ```python
   import sympy
   print(sympy.expand_complex((-4 + 3 * sympy.I) * sympy.I * 2))
   ```

   stdout: `-6 - 8*I`

3. 11.16 Complex Radian Rotation Bridge (b) [lean-band]. Q: What is -iz for z=99+100i.

   ```python
   import sympy
   print(sympy.expand_complex(-sympy.I * (99 + 100 * sympy.I)))
   ```

   stdout: `100 - 99*I`

#### `sympy.expand_trig`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: The question names a multiple-angle expansion.

1. 63.9 Multiple-angle expansions and trig identities (proposed) (c). Q: Expand sin(2x) in terms of sin(x) and cos(x).

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.expand_trig(sympy.sin(2 * x)))
   ```

   stdout: `2*sin(x)*cos(x)`

2. 63.9 Multiple-angle expansions and trig identities (proposed) (c). Q: Expand cos(3x) in terms of cos(x).

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.expand_trig(sympy.cos(3 * x)))
   ```

   stdout: `4*cos(x)**3 - 3*cos(x)`

3. 63.9 Multiple-angle expansions and trig identities (proposed) (c). Q: Expand tan(x + y).

   ```python
   import sympy
   x, y = sympy.symbols('x y')
   print(sympy.expand_trig(sympy.tan(x + y)))
   ```

   stdout: `(tan(x) + tan(y))/(-tan(x)*tan(y) + 1)`

#### `sympy.idiff`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: dy/dx of an implicitly defined curve.

1. 36.14 Implicit differentiation (proposed) (c). Q: Find dy/dx for the circle x^2 + y^2 = 25.

   ```python
   import sympy
   x, y = sympy.symbols('x y')
   print(sympy.idiff(x ** 2 + y ** 2 - 25, y, x))
   ```

   stdout: `-x/y`

2. 36.14 Implicit differentiation (proposed) (c). Q: Find the slope of the tangent to x^2 + y^2 = 25 at (3, 4).

   ```python
   import sympy
   x, y = sympy.symbols('x y')
   print(sympy.idiff(x ** 2 + y ** 2 - 25, y, x).subs({x: 3, y: 4}))
   ```

   stdout: `-3/4`

3. 36.14 Implicit differentiation (proposed) (c). Q: Find d^2y/dx^2 for xy = 6.

   ```python
   import sympy
   x, y = sympy.symbols('x y')
   print(sympy.idiff(x * y - 6, y, x, 2))
   ```

   stdout: `2*y/x**2`

#### `sympy.imageset`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: The image of a set under a stated map.

1. 38.14 Kernel and Image (b). Q: Enumerate im(f) for f:Z_6->Z_3, f(x)=x mod 3.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.imageset(sympy.Lambda(x, sympy.Mod(x, 3)), sympy.FiniteSet(*range(6))))
   ```

   stdout: `{0, 1, 2}`

2. 34.13 Forall-Intro: Residue Image (b). Q: For P(n)=n^2+3n+1, report every possible value of P(n) mod 4.

   ```python
   import sympy
   n = sympy.symbols('n')
   print(sympy.imageset(sympy.Lambda(n, sympy.Mod(n ** 2 + 3 * n + 1, 4)), sympy.FiniteSet(*range(4))))
   ```

   stdout: `{1, 3}`

3. 72.16 Extreme Value Min/Max Asked (b). Q: Let f(x)=x^2 on [-1,2]. Find the range of f.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.imageset(sympy.Lambda(x, x ** 2), sympy.Interval(-1, 2)))
   ```

   stdout: `Interval(0, 4)`

#### `sympy.Integral`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: An unevaluated integral, then .doit().

1. 36.9 Definite Integrals (b). Q: Compute the definite integral via FTC: int_0^4 (2x - 1) dx.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.Integral(2 * x - 1, (x, 0, 4)).doit())
   ```

   stdout: `12`

2. 36.8 Antiderivatives (b). Q: Find the antiderivative of p(x)=2x - 1.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.Integral(2 * x - 1, x).doit())
   ```

   stdout: `x**2 - x`

3. 80.13 Density Normalization Asked (New Instance) (b). Q: g(x)=3+2x+3x^2 on [0,2]. Find the constant c making c*g a probability density.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(1 / sympy.Integral(3 + 2 * x + 3 * x ** 2, (x, 0, 2)).doit())
   ```

   stdout: `1/18`

#### `sympy.integrate`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: Antiderivatives and definite integrals.

1. 36.8 Antiderivatives (b). Q: Find the antiderivative of p(x)=2x - 1.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.integrate(2 * x - 1, x))
   ```

   stdout: `x**2 - x`

2. 36.9 Definite Integrals (b). Q: Compute the definite integral via FTC: int_0^4 (2x - 1) dx.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.integrate(2 * x - 1, (x, 0, 4)))
   ```

   stdout: `12`

3. 80.14 Affine-Transformed Density Asked (New Instance) (b). Q: X has density 2x/h^2 on [0,h] with h=2. Find E[X].

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.integrate(x * 2 * x / 2 ** 2, (x, 0, 2)))
   ```

   stdout: `4/3`

#### `sympy.is_convex`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: Convexity verdict on an interval.

1. 36.15 Convexity on an interval (proposed) (c). Q: Is f(x) = x^3 - 3x convex on [0, 2]? Answer convex or not convex.

   ```python
   import sympy
   x = sympy.symbols('x')
   print('convex' if sympy.is_convex(x ** 3 - 3 * x, x, domain=sympy.Interval(0, 2)) else 'not convex')
   ```

   stdout: `convex`

2. 36.15 Convexity on an interval (proposed) (c). Q: Is f(x) = x^4 - 6x^2 convex on the real line? Answer convex or not convex.

   ```python
   import sympy
   x = sympy.symbols('x')
   print('convex' if sympy.is_convex(x ** 4 - 6 * x ** 2, x) else 'not convex')
   ```

   stdout: `not convex`

3. 36.15 Convexity on an interval (proposed) (c). Q: Is f(x) = 1/x convex on (0, oo)? Answer convex or not convex.

   ```python
   import sympy
   x = sympy.symbols('x')
   print('convex' if sympy.is_convex(1 / x, x, domain=sympy.Interval(0, sympy.oo, left_open=True)) else 'not convex')
   ```

   stdout: `convex`

#### `sympy.is_decreasing`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix bc).

Question form: Monotonicity verdict that picks the maximizing endpoint.

1. 45.4 Boundary Attainment Audit (b). Q: Maximize f(t)=-3t+4 on [0,1] (report value and endpoint).

   ```python
   import sympy
   t = sympy.symbols('t')
   print((4, 'lo') if sympy.is_decreasing(-3 * t + 4, sympy.Interval(0, 1)) else (-3 + 4, 'hi'))
   ```

   stdout: `(4, 'lo')`

2. 36.6 Monotonicity Intervals (b). Q: Is p(x)=-3x^2 - 5 decreasing on [0, oo)? Answer yes or no.

   ```python
   import sympy
   x = sympy.symbols('x')
   print('yes' if sympy.is_decreasing(-3 * x ** 2 - 5, sympy.Interval(0, sympy.oo)) else 'no')
   ```

   stdout: `yes`

3. 36.16 Monotonicity verdicts on an interval (proposed) (c). Q: Is 1/x decreasing on (0, oo)? Answer yes or no.

   ```python
   import sympy
   x = sympy.symbols('x')
   print('yes' if sympy.is_decreasing(1 / x, sympy.Interval(0, sympy.oo, left_open=True)) else 'no')
   ```

   stdout: `yes`

#### `sympy.is_increasing`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: Monotonicity verdict that picks the maximizing endpoint.

1. 13.4 Bounding by Monotonicity (b) [lean-band]. Q: After checking the slope sign, maximize 7x+24 on [-20,-8].

   ```python
   import sympy
   x = sympy.symbols('x')
   f = 7 * x + 24
   print(f.subs(x, -8) if sympy.is_increasing(f, sympy.Interval(-20, -8)) else f.subs(x, -20))
   ```

   stdout: `-32`

2. 36.6 Monotonicity Intervals (b). Q: Is p(x)=-3x^2 - 5 increasing on (-oo, 0]? Answer yes or no.

   ```python
   import sympy
   x = sympy.symbols('x')
   print('yes' if sympy.is_increasing(-3 * x ** 2 - 5, sympy.Interval(-sympy.oo, 0)) else 'no')
   ```

   stdout: `yes`

3. 45.4 Boundary Attainment Audit (b). Q: Maximize f(t)=3t-2 on [0,1] (report value and endpoint).

   ```python
   import sympy
   t = sympy.symbols('t')
   print((3 - 2, 'hi') if sympy.is_increasing(3 * t - 2, sympy.Interval(0, 1)) else (-2, 'lo'))
   ```

   stdout: `(1, 'hi')`

#### `sympy.is_monotonic`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: Monotonic (either direction) verdict. The lane must draw intervals with no stationary point, endpoints included.

Note: Wrong-answer hazard: is_monotonic returns False when f' has a zero anywhere in the closed interval; is_monotonic(x**2, Interval(0, 2)) is False (measured) although x^2 is increasing there.

1. 36.16 Monotonicity verdicts on an interval (proposed) (c). Q: Is 3x + 2 monotonic on [-5, 5]? Answer yes or no.

   ```python
   import sympy
   x = sympy.symbols('x')
   print('yes' if sympy.is_monotonic(3 * x + 2, sympy.Interval(-5, 5)) else 'no')
   ```

   stdout: `yes`

2. 36.16 Monotonicity verdicts on an interval (proposed) (c). Q: Is x^2 monotonic on [-1, 2]? Answer yes or no.

   ```python
   import sympy
   x = sympy.symbols('x')
   print('yes' if sympy.is_monotonic(x ** 2, sympy.Interval(-1, 2)) else 'no')
   ```

   stdout: `no`

3. 36.16 Monotonicity verdicts on an interval (proposed) (c). Q: Is x^3 - 3x monotonic on [2, oo)? Answer yes or no.

   ```python
   import sympy
   x = sympy.symbols('x')
   print('yes' if sympy.is_monotonic(x ** 3 - 3 * x, sympy.Interval(2, sympy.oo)) else 'no')
   ```

   stdout: `yes`

#### `sympy.is_strictly_decreasing`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix bc).

Question form: Strict decrease verdict. The lane must draw open ends at stationary points.

Note: Wrong-answer hazard: is_strictly_decreasing((x - 1)**2, Interval(-oo, 1)) is False (measured); the closed end at the stationary point breaks it.

1. 36.16 Monotonicity verdicts on an interval (proposed) (c). Q: Is -3x - 1 strictly decreasing on [-5, 5]? Answer yes or no.

   ```python
   import sympy
   x = sympy.symbols('x')
   print('yes' if sympy.is_strictly_decreasing(-3 * x - 1, sympy.Interval(-5, 5)) else 'no')
   ```

   stdout: `yes`

2. 36.16 Monotonicity verdicts on an interval (proposed) (c). Q: Is (x - 1)^2 strictly decreasing on (-oo, 1)? Answer yes or no.

   ```python
   import sympy
   x = sympy.symbols('x')
   print('yes' if sympy.is_strictly_decreasing((x - 1) ** 2, sympy.Interval(-sympy.oo, 1, right_open=True)) else 'no')
   ```

   stdout: `yes`

3. 71.11 Monotone Bounded Sequences (b) [lean-lane-31+]. Q: Let a_n=(5n+13)/(2n+5) for n>=1. Is a_n strictly decreasing? Answer yes or no.

   ```python
   import sympy
   n = sympy.symbols('n')
   print('yes' if sympy.is_strictly_decreasing((5 * n + 13) / (2 * n + 5), sympy.Interval(1, sympy.oo)) else 'no')
   ```

   stdout: `yes`

#### `sympy.is_strictly_increasing`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix bc).

Question form: Strict increase verdict. The lane must draw functions with no stationary point on the interval.

Note: Wrong-answer hazard: is_strictly_increasing(x**3, Interval(-oo, oo)) returns None (measured); x^3 is strictly increasing.

1. 36.16 Monotonicity verdicts on an interval (proposed) (c). Q: Is 3x + 2 strictly increasing on [-5, 5]? Answer yes or no.

   ```python
   import sympy
   x = sympy.symbols('x')
   print('yes' if sympy.is_strictly_increasing(3 * x + 2, sympy.Interval(-5, 5)) else 'no')
   ```

   stdout: `yes`

2. 36.16 Monotonicity verdicts on an interval (proposed) (c). Q: Is x^3 + x strictly increasing on the real line? Answer yes or no.

   ```python
   import sympy
   x = sympy.symbols('x')
   print('yes' if sympy.is_strictly_increasing(x ** 3 + x, sympy.Interval(-sympy.oo, sympy.oo)) else 'no')
   ```

   stdout: `yes`

3. 71.11 Monotone Bounded Sequences (b) [lean-lane-31+]. Q: Let a_n=(-5n-13)/(2n+5) for n>=1. Is a_n strictly increasing? Answer yes or no.

   ```python
   import sympy
   n = sympy.symbols('n')
   print('yes' if sympy.is_strictly_increasing((-5 * n - 13) / (2 * n + 5), sympy.Interval(1, sympy.oo)) else 'no')
   ```

   stdout: `yes`

#### `sympy.limit_seq`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: The limit of a sequence as n tends to infinity.

1. 52.2 Monotone Bounded Convergence (b). Q: Give the limit of the monotone bounded sequence a_n=(3n+4)/(2n+2).

   ```python
   import sympy
   n = sympy.symbols('n')
   print(sympy.limit_seq((3 * n + 4) / (2 * n + 2), n))
   ```

   stdout: `3/2`

2. 52.1 Sequence Limit Witnesses (b). Q: Give the least N with |a_n - L| < 1/4 for a_n=2+3/(n+3), where L is the limit.

   ```python
   import itertools
   import sympy
   n = sympy.symbols('n')
   a = 2 + 3 / (n + 3)
   L = sympy.limit_seq(a, n)
   print(next(N for N in itertools.count(1) if abs(a.subs(n, N) - L) < sympy.Rational(1, 4)))
   ```

   stdout: `10`

3. 52.6 Series Test Atoms (b). Q: Give the ratio-test limit L of the series with a_n=2*2^n/5^n.

   ```python
   import sympy
   n = sympy.symbols('n')
   print(sympy.limit_seq(2 * 2 ** (n + 1) / 5 ** (n + 1) / (2 * 2 ** n / 5 ** n), n))
   ```

   stdout: `2/5`

#### `sympy.Line`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix bc).

Question form: Lines through two points: intersections and tangency.

1. 11.4 Coordinate Line Intersections (b) [lean-band]. Q: What is the intersection of the vertical line x=-99 and horizontal line y=-1.

   ```python
   import sympy
   print(tuple(sympy.Line(sympy.Point(-99, 0), sympy.Point(-99, 1)).intersection(sympy.Line(sympy.Point(0, -1), sympy.Point(1, -1)))[0]))
   ```

   stdout: `(-99, -1)`

2. 5.13 Coordinate geometry with points (proposed) (c). Q: Is P=(5, 7) on the line through A=(1, 1) and B=(3, 4)? Answer on line or off line.

   ```python
   import sympy
   print('on line' if sympy.Point(5, 7) in sympy.Line(sympy.Point(1, 1), sympy.Point(3, 4)) else 'off line')
   ```

   stdout: `on line`

3. 10.9 Line-Circle Strategy (b) [lean-band]. Q: For x^2+y^2=1,000,000, recover whether y=1,000 is tangent.

   ```python
   import sympy
   print('tangent line' if len(sympy.Circle(sympy.Point(0, 0), 1000).intersection(sympy.Line(sympy.Point(0, 1000), sympy.Point(1, 1000)))) == 1 else 'not tangent')
   ```

   stdout: `tangent line`

#### `sympy.maximum`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: The maximum of a function on a domain.

1. 72.16 Extreme Value Min/Max Asked (b). Q: Let f(x)=-3-3x+x^3 on [-2,2]. Find max f.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.maximum(-3 - 3 * x + x ** 3, x, sympy.Interval(-2, 2)))
   ```

   stdout: `-1`

2. 7.5 Bounding Inequalities (b). Q: Obtain the maximum of 14 - (x + 8)^2?

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.maximum(14 - (x + 8) ** 2, x))
   ```

   stdout: `14`

3. 13.4 Bounding by Monotonicity (b) [lean-band]. Q: After checking the slope sign, maximize 7x+24 on [-20,-8].

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.maximum(7 * x + 24, x, sympy.Interval(-20, -8)))
   ```

   stdout: `-32`

#### `sympy.minimum`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: The minimum of a function on a domain.

1. 72.20 Real-Analysis Assembly Min/Max Asked (b). Q: Let f(x)=-1+8x+2x^2 on [-3,-2]. Find min f.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.minimum(-1 + 8 * x + 2 * x ** 2, x, sympy.Interval(-3, -2)))
   ```

   stdout: `-9`

2. 59.4 Bounded Extremal Search (b). Q: Certify the minimum of f(x)=(x+1)^2+2 on [-2,3].

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.minimum((x + 1) ** 2 + 2, x, sympy.Interval(-2, 3)))
   ```

   stdout: `2`

3. 13.1 AM-GM Direct (b) [lean-band]. Q: For x>0, find the minimum of x + 121/x.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.minimum(x + 121 / x, x, sympy.Interval(0, sympy.oo, left_open=True)))
   ```

   stdout: `22`

#### `sympy.periodicity`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: The least period of a trig function with linear arguments.

Note: sympy 1.14 returns 2*pi for sin(x)**2 (true period pi, measured): only linear arguments, no powers of trig functions. periodicity(sin(x)**2, x) returns 2*pi (measured, true period pi): draw only linear arguments.

1. 63.10 Periods of trig functions (proposed) (c). Q: Find the least period of sin(3x) + cos(5x).

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.periodicity(sympy.sin(3 * x) + sympy.cos(5 * x), x))
   ```

   stdout: `2*pi`

2. 63.10 Periods of trig functions (proposed) (c). Q: Find the least period of tan(2x).

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.periodicity(sympy.tan(2 * x), x))
   ```

   stdout: `pi/2`

3. 63.10 Periods of trig functions (proposed) (c). Q: Find the least period of sin(x/2) + cos(x/3).

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.periodicity(sympy.sin(x / 2) + sympy.cos(x / 3), x))
   ```

   stdout: `12*pi`

#### `sympy.Point`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: Points: distances, midpoints, centroids.

1. 62.3 Geometry plus Algebra Handoff (b). Q: Compute the positive x with x^2=|AB|^2 for A=(0,-3), B=(20,18).

   ```python
   import sympy
   print(sympy.Point(0, -3).distance(sympy.Point(20, 18)))
   ```

   stdout: `29`

2. 58.4 Auxiliary Construction Discovery (b). Q: Determine the midpoint of segment AB for the data A=(-6,0), B=(-6,6).

   ```python
   import sympy
   print(tuple(sympy.Point(-6, 0).midpoint(sympy.Point(-6, 6))))
   ```

   stdout: `(-6, 3)`

3. 58.3 Similarity and Power Leaves (b). Q: Find the power of P w.r.t. the circle (O,r) given O=(1,3), P=(7,3), r=5.

   ```python
   import sympy
   print(sympy.Point(7, 3).distance(sympy.Point(1, 3)) ** 2 - 5 ** 2)
   ```

   stdout: `11`

#### `sympy.Polygon`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix bc).

Question form: Signed or unsigned polygon area from listed vertices.

1. 11.7 Shoelace Area (b) [lean-band]. Q: Vertices A=(-99, -1), B=(1, -1), C=(-99, 99) are listed in order. Recover the oriented (signed) area of ABC.

   ```python
   import sympy
   print(sympy.Polygon(sympy.Point(-99, -1), sympy.Point(1, -1), sympy.Point(-99, 99)).area)
   ```

   stdout: `5000`

2. 5.13 Coordinate geometry with points (proposed) (c). Q: Find the area of quadrilateral ABCD with A=(0,0), B=(4,0), C=(5,3), D=(1,4).

   ```python
   import sympy
   print(abs(sympy.Polygon(sympy.Point(0, 0), sympy.Point(4, 0), sympy.Point(5, 3), sympy.Point(1, 4)).area))
   ```

   stdout: `29/2`

3. 5.13 Coordinate geometry with points (proposed) (c). Q: Find the area of pentagon ABCDE with A=(0,0), B=(4,0), C=(5,3), D=(2,5), E=(-1,3).

   ```python
   import sympy
   print(abs(sympy.Polygon(sympy.Point(0, 0), sympy.Point(4, 0), sympy.Point(5, 3), sympy.Point(2, 5), sympy.Point(-1, 3)).area))
   ```

   stdout: `21`

#### `sympy.rad`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: Degrees to radians.

1. 63.1 Degree Radian Exact Conversion (b). Q: Convert 315 degrees to rad.

   ```python
   import sympy
   print(sympy.rad(315))
   ```

   stdout: `7*pi/4`

2. 64.7 Spherical Radian Geometry (b). Q: Convert 120, 120, 120 degrees and compute the spherical excess E.

   ```python
   import sympy
   print(sum(sympy.rad(a) for a in [120, 120, 120]) - sympy.pi)
   ```

   stdout: `pi`

3. 9.17 Law of Cosines at 60 Degrees (b) [lean-band]. Q: AB=32, AC=77, angle BAC=60 degrees. How long is BC?

   ```python
   import sympy
   print(sympy.sqrt(32 ** 2 + 77 ** 2 - 2 * 32 * 77 * sympy.cos(sympy.rad(60))))
   ```

   stdout: `67`

#### `sympy.sec`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix c).

Question form: Exact secant values.

1. 63.8 Exact reciprocal and inverse trig values (proposed) (c). Q: Give sec(pi/3) exactly.

   ```python
   import sympy
   print(sympy.sec(sympy.pi / 3))
   ```

   stdout: `2`

2. 63.8 Exact reciprocal and inverse trig values (proposed) (c). Q: Give sec(5pi/4) exactly.

   ```python
   import sympy
   print(sympy.sec(5 * sympy.pi / 4))
   ```

   stdout: `-sqrt(2)`

3. 63.8 Exact reciprocal and inverse trig values (proposed) (c). Q: Give sec(120 degrees) exactly.

   ```python
   import sympy
   print(sympy.sec(sympy.rad(120)))
   ```

   stdout: `-2`

#### `sympy.Segment`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix bc).

Question form: Segments: midpoints and crossings.

1. 58.4 Auxiliary Construction Discovery (b). Q: Determine the midpoint of segment AB for the data A=(-6,0), B=(-6,6).

   ```python
   import sympy
   print(tuple(sympy.Segment(sympy.Point(-6, 0), sympy.Point(-6, 6)).midpoint))
   ```

   stdout: `(-6, 3)`

2. 5.13 Coordinate geometry with points (proposed) (c). Q: Do segments AB and CD cross? A=(0,0), B=(2,2), C=(0,2), D=(2,0). Answer cross or no cross.

   ```python
   import sympy
   print('cross' if sympy.Segment(sympy.Point(0, 0), sympy.Point(2, 2)).intersection(sympy.Segment(sympy.Point(0, 2), sympy.Point(2, 0))) else 'no cross')
   ```

   stdout: `cross`

3. 21.4 Auxiliary Point on Line/Circle (b) [lean-band]. Q: Construct midpoint X of AB and report AX=AB/2. Data: A=(0,0), B=(202,0).

   ```python
   import sympy
   print(sympy.Point(0, 0).distance(sympy.Segment(sympy.Point(0, 0), sympy.Point(202, 0)).midpoint))
   ```

   stdout: `101`

#### `sympy.series`

HEAD: 1 shape(s), stages 15.14 (1). Plan: 3 planned shapes, 3 with HEAD. Host type c (mix ac).

Question form: Series coefficients (generating functions, Taylor).

1. 15.14 Generating Functions Basic (a). Q: Find [x^9](1-x)^{-3}. (HEAD shape)

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.series((1 - x) ** (-3), x, 0, 9 + 1).coeff(x, 9))
   ```

   stdout: `55`

2. 15.4 Recurrence State Selection (a). Q: As the coefficient of x^5 in 1/((1-x)(1-x^2)), how many solutions are there to a+2b=5?

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.series(1 / ((1 - x) * (1 - x ** 2)), x, 0, 5 + 1).coeff(x, 5))
   ```

   stdout: `3`

3. 36.17 Taylor coefficients (proposed) (c). Q: Find the coefficient of x^4 in the Taylor series of cos(x) at 0.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.series(sympy.cos(x), x, 0, 4 + 1).coeff(x, 4))
   ```

   stdout: `1/24`

#### `sympy.sin`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: Exact sine values and sine area formulas.

1. 63.5 Unit Circle Exact Coordinates (b). Q: Determine the unit-circle coordinate (cos t, sin t) at t=pi/6.

   ```python
   import sympy
   print((sympy.cos(sympy.pi / 6), sympy.sin(sympy.pi / 6)))
   ```

   stdout: `(sqrt(3)/2, 1/2)`

2. 10.13 Trig Geometry Applications (b) [lean-band]. Q: In a triangle, a=6, b=5, C=pi/6. Find area.

   ```python
   import sympy
   print(sympy.Rational(1, 2) * 6 * 5 * sympy.sin(sympy.pi / 6))
   ```

   stdout: `15/2`

3. 10.13 Trig Geometry Applications (b) [lean-band]. Q: r=8 and t=pi/3. Compute chord length c.

   ```python
   import sympy
   print(2 * 8 * sympy.sin(sympy.pi / 3 / 2))
   ```

   stdout: `8`

#### `sympy.stationary_points`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type b (mix b).

Question form: Where the derivative vanishes (on a domain).

1. 36.6 Monotonicity Intervals (b). Q: Give the monotonicity split point of p(x)=-3x^2 - 5.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.stationary_points(-3 * x ** 2 - 5, x))
   ```

   stdout: `{0}`

2. 72.16 Extreme Value Min/Max Asked (b). Q: Let f(x)=-3-3x+x^3 on [-2,2]. Find max f by the closed-interval method.

   ```python
   import sympy
   x = sympy.symbols('x')
   f = -3 - 3 * x + x ** 3
   print(max(f.subs(x, c) for c in sympy.Union(sympy.stationary_points(f, x, sympy.Interval(-2, 2)), sympy.FiniteSet(-2, 2))))
   ```

   stdout: `-1`

3. 7.5 Bounding Inequalities (b). Q: Obtain where 14 - (x + 8)^2 is maximal.

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.stationary_points(14 - (x + 8) ** 2, x))
   ```

   stdout: `{-8}`

#### `sympy.tan`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix bc).

Question form: Exact tangent values.

1. 10.12 Trig Function Density (b) [lean-band]. Q: Compute tan(7pi/6).

   ```python
   import sympy
   print(sympy.tan(7 * sympy.pi / 6))
   ```

   stdout: `sqrt(3)/3`

2. 63.8 Exact reciprocal and inverse trig values (proposed) (c). Q: Give tan(150 degrees) exactly.

   ```python
   import sympy
   print(sympy.tan(sympy.rad(150)))
   ```

   stdout: `-sqrt(3)/3`

3. 63.8 Exact reciprocal and inverse trig values (proposed) (c). Q: Give tan(pi/12) exactly.

   ```python
   import sympy
   print(sympy.tan(sympy.pi / 12))
   ```

   stdout: `2 - sqrt(3)`

#### `sympy.Triangle`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix bc).

Question form: Triangle area from vertices.

1. 11.7 Shoelace Area (b) [lean-band]. Q: Vertices A=(-99, -1), B=(1, -1), C=(-99, 99) are listed in order. Recover the oriented (signed) area of ABC.

   ```python
   import sympy
   print(sympy.Triangle(sympy.Point(-99, -1), sympy.Point(1, -1), sympy.Point(-99, 99)).area)
   ```

   stdout: `5000`

2. 5.13 Coordinate geometry with points (proposed) (c). Q: Find the area of the triangle with vertices A=(0, 0), B=(4, 0), C=(1, 3).

   ```python
   import sympy
   print(abs(sympy.Triangle(sympy.Point(0, 0), sympy.Point(4, 0), sympy.Point(1, 3)).area))
   ```

   stdout: `6`

3. 24.16 Triangle Area2 Nondegeneracy (b) [lean-band]. Q: Compute area2=|det(B-A, C-A)| of the triangle with A=(9, -7), B=(-1, -6), C=(6, 5).

   ```python
   import sympy
   print(2 * abs(sympy.Triangle(sympy.Point(9, -7), sympy.Point(-1, -6), sympy.Point(6, 5)).area))
   ```

   stdout: `117`

#### `sympy.trigsimp`

HEAD: 0 shape(s), stages none. Plan: 3 planned shapes, 3 with HEAD. Host type c (mix bc).

Question form: Simplify a trig expression with identities.

1. 63.9 Multiple-angle expansions and trig identities (proposed) (c). Q: Simplify sin^2(x) + cos^2(x) + tan^2(x).

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.trigsimp(sympy.sin(x) ** 2 + sympy.cos(x) ** 2 + sympy.tan(x) ** 2))
   ```

   stdout: `cos(x)**(-2)`

2. 63.9 Multiple-angle expansions and trig identities (proposed) (c). Q: Simplify 2 sin(x) cos(x).

   ```python
   import sympy
   x = sympy.symbols('x')
   print(sympy.trigsimp(2 * sympy.sin(x) * sympy.cos(x)))
   ```

   stdout: `sin(2*x)`

3. 10.12 Trig Function Density (b) [lean-band]. Q: Evaluate the tan-sec identity 1 + tan^2(t) = sec^2(t) at t = pi/4: is it true?

   ```python
   import sympy
   t = sympy.symbols('t')
   print(sympy.trigsimp(1 + sympy.tan(t) ** 2 - sympy.sec(t) ** 2).subs(t, sympy.pi / 4) == 0)
   ```

   stdout: `True`

## MP-2: drops

21 calls. See the table in the summary. Each D-DUP names the kept spelling that replaces it; each
D-REVIEWED names why no stage asks for it. None of them has a HEAD shape.

## MP-4: the 73 calls already at 3 or more shapes

Fragile = every HEAD shape of the call comes from one stage. A change to that one stage drops the call below 3.

| call | bucket | shapes | stages (shapes per stage) | fragile |
|---|---|---:|---|---|
| `.all_coeffs` | B2 | 13 | 6.17.1 (13) | yes |
| `sympy.And` | B2 | 14 | 6.12.4 (14) | yes |
| `sympy.Complement` | B4 | 43 | 6.17.3 (43) | yes |
| `sympy.E` | B2 | 6 | 6.11.1 (6) | yes |
| `sympy.GoldenRatio` | B2 | 7 | 6.11.1 (7) | yes |
| `sympy.Intersection` | B4 | 14 | 6.12.4 (14) | yes |
| `sympy.Or` | B2 | 15 | 6.12.5 (15) | yes |
| `sympy.Poly` | B2 | 13 | 6.17.1 (13) | yes |
| `sympy.Union` | B4 | 16 | 6.12.5 (16) | yes |
| `sympy.apart` | B2 | 36 | 6.4.2 (36) | yes |
| `sympy.calculus.util.function_range` | B2 | 22 | 6.17.1 (22) | yes |
| `sympy.denom` | B2 | 37 | 6.17.3 (37) | yes |
| `sympy.discriminant` | B2 | 37 | 6.19.1 (37) | yes |
| `sympy.limit` | B5 | 76 | 6.17.3 (76) | yes |
| `sympy.oo` | B5 | 32 | 6.17.3 (32) | yes |
| `sympy.real_roots` | B2 | 15 | 6.17.1 (15) | yes |
| `sympy.singularities` | B2 | 43 | 6.17.3 (43) | yes |
| `.as_set` | B2 | 142 | 6.12.1 (36), 6.18.2 (30), 6.18.1 (22), 6.12.5 (15), 6.12.4 (14), 6.19.1 (9), 6.12.2 (8), 6.12.3 (8) |  |
| `.coeff` | B2 | 62 | 5.10.4 (42), 6.17.1 (17), 16.5 (2), 15.14 (1) |  |
| `.denominator` | B1 | 72 | 4.11.3 (21), 4.10.4 (14), 4.10.3 (13), 4.10.5 (13), 4.10.1 (4), 4.10.2 (4), 4.11.2 (3), 4.11.1 (2), ... (32 stages) |  |
| `.normalize` | B1 | 44 | 4.11.3 (16), 4.10.5 (10), 4.10.4 (6), 4.10.1 (4), 4.10.2 (3), 4.10.3 (3), 4.11.1 (2), 4.4.3 (2), ... (25 stages) |  |
| `.numerator` | B1 | 72 | 4.11.3 (21), 4.10.4 (14), 4.10.3 (13), 4.10.5 (13), 4.10.1 (4), 4.10.2 (4), 4.11.2 (3), 4.11.1 (2), ... (32 stages) |  |
| `.subs` | B2 | 183 | 6.17.1 (37), 6.14.1 (35), 6.16.1 (35), 5.1.3 (27), 5.1.4 (23), 6.22.4 (22), 5.11.1 (20), 5.11.2 (19), ... (18 stages) |  |
| `builtins.pow` | B3 | 9 | 16.3 (3), 16.10 (2), 23.14 (2), 8.1 (2), 16.1 (1), 16.7 (1) |  |
| `decimal.Decimal` | B1 | 190 | 4.11.3 (58), 4.10.5 (35), 4.10.4 (34), 4.10.3 (28), 4.10.1 (12), 4.10.2 (11), 4.11.2 (7), 4.11.1 (6), ... (34 stages) |  |
| `fractions.Fraction` | B1 | 252 | 3.13.4 (85), 3.13 (71), 3.15.3.3 (62), 3.13.3 (53), 4.11.3 (21), 3.13.2 (16), 3.15.3.1 (16), 3.15.3.2 (16), ... (107 stages) |  |
| `itertools.combinations` | B4 | 5 | 15.3 (2), 15.8 (1), 15.9 (1), 35.11 (1) |  |
| `itertools.count` | B4 | 6 | 16.8 (2), 15.7 (1), 16.3 (1), 23.14 (1), 8.7 (1) |  |
| `itertools.permutations` | B4 | 4 | 15.1 (2), 15.10 (1), 15.11 (1), 15.9 (1) |  |
| `itertools.product` | B4 | 6 | 15.13 (1), 15.4 (1), 16.8 (1), 31.8 (1), 34.3 (1), 38.3 (1) |  |
| `math.comb` | B4 | 10 | 15.3 (2), 31.8 (2), 15.1 (1), 15.11 (1), 15.13 (1), 15.14 (1), 15.4 (1), 15.8 (1), ... (9 stages) |  |
| `math.factorial` | B4 | 8 | 15.1 (4), 15.10 (1), 15.11 (1), 15.8 (1), 15.9 (1), 16.3 (1) |  |
| `math.gcd` | B3 | 17 | 8.3 (4), 8.11 (3), 8.5 (3), 16.10 (2), 16.6 (2), 8.9 (2), 8.7 (1) |  |
| `math.isqrt` | B3 | 6 | 8.7 (3), 16.8 (2), 8.9 (1) |  |
| `math.lcm` | B3 | 7 | 16.7 (2), 16.9 (2), 23.13 (2), 15.9 (1), 23.14 (1), 8.9 (1) |  |
| `math.prod` | B1 | 3 | 15.8 (1), 16.3 (1), 16.8 (1) |  |
| `sympy.Abs` | B1 | 38 | 6.12.3 (24), 6.12.2 (14) |  |
| `sympy.Eq` | B2 | 326 | 6.16.2 (37), 6.13.4 (31), 6.17.1 (21), 6.6.1 (16), 6.6.2 (16), 5.4.1 (15), 6.12.2 (15), 6.17.2 (15), ... (53 stages) |  |
| `sympy.FiniteSet` | B4 | 39 | 6.17.1 (15), 16.10 (5), 16.8 (5), 8.5 (5), 16.1 (4), 8.1 (4), 8.6 (2) |  |
| `sympy.LC` | B2 | 53 | 5.10.4 (34), 6.17.3 (19) |  |
| `sympy.Lambda` | B5 | 121 | 6.14.1 (36), 6.16.1 (32), 6.22.4 (23), 5.11.2 (21), 5.11.1 (20) |  |
| `sympy.Matrix` | B5 | 4 | 32.4 (2), 32.6 (2) |  |
| `sympy.Mod` | B1 | 4 | 16.3 (1), 8.1 (1), 8.10 (1), 8.8 (1) |  |
| `sympy.Piecewise` | B2 | 148 | 6.16.2 (81), 6.16.1 (67) |  |
| `sympy.Pow` | B2 | 7 | 6.9.1 (7), 6.9.2 (7), 6.9.3 (7), 6.9.4 (7) |  |
| `sympy.Rational` | B1 | 320 | 3.13.4 (77), 3.13 (71), 5.10.4 (63), 3.15.3.3 (59), 3.13.3 (53), 6.12.1 (24), 6.2.1 (23), 6.2.2 (23), ... (96 stages) |  |
| `sympy.S.Reals` | B2 | 243 | 6.17.3 (60), 6.12.1 (39), 6.17.1 (39), 6.18.2 (29), 6.18.1 (21), 6.12.5 (16), 6.12.4 (14), 6.19.1 (10), ... (10 stages) |  |
| `sympy.binomial` | B4 | 5 | 15.14 (2), 31.8 (2), 15.3 (1) |  |
| `sympy.cancel` | B2 | 63 | 6.7.3 (29), 6.4.1 (14), 6.7.1 (10), 6.7.4 (8), 6.20.1 (2) |  |
| `sympy.diff` | B5 | 95 | 6.17.1 (53), 5.10.4 (41), 15.14 (1) |  |
| `sympy.diophantine` | B3 | 3 | 8.6 (2), 8.9 (1) |  |
| `sympy.div` | B2 | 74 | 6.4.3 (42), 6.4.2 (32) |  |
| `sympy.expand` | B2 | 113 | 6.2.4 (66), 6.2.1 (63), 6.2.2 (63), 6.2.3 (58), 6.2.5 (52), 6.1.4 (35), 6.20.1 (9), 6.17.1 (7), ... (9 stages) |  |
| `sympy.expand_multinomial` | B4 | 6 | 6.20.1 (5), 6.2.4 (4) |  |
| `sympy.factor` | B2 | 31 | 6.3.1 (23), 6.3.6 (23), 6.3.3 (19), 6.3.4 (17), 6.3.5 (17), 6.3.2 (16) |  |
| `sympy.factorial` | B4 | 3 | 15.10 (1), 15.14 (1), 16.3 (1) |  |
| `sympy.gcd` | B3 | 49 | 6.17.3 (44), 8.3 (4), 8.9 (1) |  |
| `sympy.igcd` | B3 | 7 | 8.3 (4), 16.6 (2), 8.11 (1) |  |
| `sympy.is_quad_residue` | B3 | 3 | 8.1 (2), 16.20 (1), 8.9 (1) |  |
| `sympy.linear_eq_to_matrix` | B2 | 21 | 6.6.1 (8), 6.6.2 (8), 6.6.3 (4), 6.6.4 (3) |  |
| `sympy.linsolve` | B2 | 99 | 6.6.2 (39), 6.6.1 (31), 6.6.3 (21), 6.6.4 (20) |  |
| `sympy.log` | B2 | 18 | 6.10.3 (17), 6.10.1 (13), 6.10.2 (3) |  |
| `sympy.multiplicity` | B3 | 8 | 6.9.1 (3), 6.9.2 (3), 6.9.3 (3), 6.9.4 (3), 8.4 (2), 16.19 (1), 16.2 (1), 8.9 (1) |  |
| `sympy.ntheory.modular.crt` | B3 | 4 | 16.7 (1), 16.9 (1), 23.13 (1), 23.14 (1), 8.9 (1) |  |
| `sympy.pi` | B5 | 16 | 6.11.1 (8), 6.13.4 (8) |  |
| `sympy.quo` | B2 | 76 | 6.4.3 (42), 6.4.2 (33), 16.5 (1) |  |
| `sympy.rem` | B2 | 75 | 6.4.3 (42), 6.4.2 (33) |  |
| `sympy.solve` | B2 | 563 | 6.16.2 (81), 6.13.4 (63), 6.17.1 (53), 6.17.3 (44), 5.4.1 (33), 5.6.4 (25), 5.6.3 (23), 5.4.2 (21), ... (49 stages) |  |
| `sympy.solve_univariate_inequality` | B2 | 105 | 6.12.1 (38), 6.18.2 (30), 6.18.1 (21), 6.12.3 (8), 6.19.1 (8) |  |
| `sympy.solveset` | B2 | 198 | 6.12.1 (39), 6.17.3 (37), 6.18.2 (29), 6.18.1 (21), 6.17.1 (17), 6.12.5 (16), 6.12.4 (14), 6.19.1 (10), ... (10 stages) |  |
| `sympy.sqrt` | B2 | 18 | 6.8.1 (10), 6.11.3 (4), 6.11.4 (2), 6.11.2 (1), 8.7 (1) |  |
| `sympy.sqrt_mod` | B3 | 4 | 8.1 (2), 16.1 (1), 16.20 (1), 8.9 (1) |  |
| `sympy.symbols` | B2 | 2457 | 6.1.3 (184), 6.17.3 (175), 6.17.1 (157), 5.10.4 (117), 6.12.1 (113), 6.4.2 (101), 6.18.2 (89), 6.4.3 (84), ... (108 stages) |  |

