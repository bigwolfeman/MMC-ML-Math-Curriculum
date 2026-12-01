# Agent Note: An op argument is a given; band 16 prints `no solution`; the shape key folds instance expressions

Status: implemented

## Problem

The Q-PY audit (2026-11-06, `ignored/spec03/audit/q-py/report.md`) found three defects in the Python tool records.

1. 8.3 (251 rows) checked one representative and dropped the modulus: `math.gcd(1 + 96, 1 + 99)` for "the fixed
   gcd of n+96 and n+99 when n ≡ 1 (mod 3)". It was right only because m = b − a in every draw. STYLE §4.3 had
   rejected this form in v2.1, but the op compiler let an emitter list any number in `Prog.consumed`, the argument
   numbers included, so L30 (every question number reaches the program) passed.
2. 16.1 and 16.24 (184 rows at HEAD 3f2124b) printed `EmptySet` where the question says "answer no solution" and the
   DSL answers `no solution`; 16.21, 16.23, 16.25 and 23.13 print the label.
3. `api_surface.program_shape` keyed a polynomial, a number constructor or a rational matrix as program structure:
   `sympy.factor` counted 31 shapes for one skeleton, `Decimal` 191 for 4, `.charpoly` 13 for 1. The R-B gate
   (3 shapes per kept call) read those counts.

## Decision

- An argument the op line passes is a given. `compile.given_numbers` removes an argument's number from an emitter's
  `consumed`, so a program that drops it fails L30 in admission, lint (records and L84 fills) and the parity test.
  An op may declare a parameter `determined` (with its reason) when the other arguments fix its value; every emitter
  that leaves it out must refuse a draw where it has another value. `tests/tool_records/ops/test_determined.py`
  moves the value by 1, 2 and 3 and requires the refusal. Declared today: the later listed terms of
  `arith_term`, `geom_term`, `geom_sum`; `n` and `an` of `arith_series`; the legs of `euclid_recover` (which now
  checks a² + b² = c²); the column count of `rank_nullity_columns`. None of these changed a row.
- 8.3 writes one period of the class (strategy.md §9 F-1): `g, = {math.gcd(n + 96, n + 99) for n in range(1, 3 *
  (99 - 96), 3)}` / `print(g)`, and the verdict compares that set with `{g}`. The verdict parity now draws classes
  whose gcd is not fixed, on which the representative form answers wrong.
- `square_roots_mod` and `two_square_pairs` print `S if S else 'no solution'` after `S = sympy.FiniteSet(...)`; the
  lanes read `type: no solution => label`.
- `program_shape` folds an exact-number constructor of numerals to `#`, a display of them to `&`, and an arithmetic
  expression over numbers and names to `E` (the audit's `shape3`, keeping dict displays and signed numerals).

## Alternatives considered

- Narrow L30 for a modulus (exempt it): STYLE §4.3 rejects it; it lets a program drop the given that decides the
  answer.
- Forbid every argument drop, no `determined`: forces artificial programs that also use an over-determined given
  (the count of a listed series, a matrix's column count), changing ~1,000 rows of bands 6 and 32 for no gain.
- A redundancy check ("the value equals a function of the others in this draw"): it would have accepted 8.3,
  where m = b − a in every draw. The refusal check moves the value, so it does not.
- 8.3 controlled_gap_gcd printing the set `{3}` with `read: $0 => {$0}` (the v2 family-file text): the weighted
  response would be a set for "find the gcd". Unpacking prints the value and still raises if the class has two.
- 16.1/16.24 a wrapper op `or_no_solution(set_op(...))`: a nested op's reference cannot see the inner arguments,
  so parity would lose its oracle. The two ops are the only users and both already named "no solution" as a word.

## Consequences

- Admission at b9d7fa6 + W-LIBFIRST, bands 2-84, seeds 1-400, Python: 121,184 rows before and after; 726 rows
  change, all in 8.3 (2 lanes) and 16.1/16.24 (3 lanes); 833 lanes unchanged (W-LIBFIRST's new emitters meet the
  rule as they are); every changed row re-executes to its response under two hash seeds and judges equal to the DSL
  answer. (At 3f2124b alone: 122,384 rows, the same 726 changes.)
- `divides_at_class` (8.5, 8.10) no longer lists its modulus as consumed: m = d in every draw, so the program writes
  it through d; a draw with another multiple of d would now fail L30.
- 8.3 rows cost 21-38 more tokens (max 119 stored, 148 trained). 16.1/16.24 rows cost 11 more.
- The honest R-B table (287 kept names, after W-LIBFIRST): 144 with 0 skeletons, 66 with 1-2, 77 with 3 or more
  (old key: 144 / 36 / 107). The gate fails, as before, with 209 BELOW lines.
- DESIGN-GUIDE N-174 (an emitter that consumes a given) and N-175 (`EmptySet` where the question names the label).
- `ballot_paths` (band 41-45) has 3 emitters and 2 skeletons under the new key; `test_closure_a_ops.SHARED_SKELETON`
  records it and fails once it reaches 3 again.
