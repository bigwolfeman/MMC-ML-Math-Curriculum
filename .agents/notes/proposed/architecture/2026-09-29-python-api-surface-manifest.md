# Agent Note: Python API surface manifest for tool records

Status: proposed

## Problem

The Python in a tool record is the model's later tool vocabulary: the RL
action space and the calculator of the instruct model. STYLE §4.2 closes the
modules (`fractions`, `itertools`, `math`, `sympy`) but not the calls. The
call surface grew one lane at a time. Measured on 2026-09-29 over the Python
blocks of every family file:

- sympy: 35 names. `symbols` has 2,224 template uses; `LC` 2, `simplify` 4,
  `roots` 5, `GoldenRatio` 8.
- Equation solving has six spellings: `solve(Eq(...))` 481, `solve(expr)` 196,
  `solveset(expr)` 37, `linsolve` 35, `nonlinsolve` 33, `solveset(Eq(...))` 28.
- `itertools`: 0 uses. `math`: `isqrt`, `gcd`, `lcm` in band 8 and `floor` in
  band 4, nothing else.
- Absent: `factorint`, `divisors`, `isprime`, `binomial`, `math.comb`,
  `itertools.combinations`/`product`. Band 7 has no family file.

Spec 02 C-10 puts Python only in bands 0-8, so counting and number theory in
Python were never taught.

Survey of public tool-use corpora (2026-09-29, reference only; full tables in
`ignored/api-surface/REPORT.md`, gitignored). NuminaMath-TIR (72,441 rows) and
the first 200,000 correct rows of OpenMathInstruct-1: 260,511 parsed programs.

- Module share of programs: sympy 35.8%, math 3.2%, numpy 1.5%, itertools
  1.5%, fractions 0.26%. The two corpora differ: sympy is 58.3% of
  NuminaMath-TIR and 24.1% of OpenMathInstruct-1.
- `sympy.solve` argument forms (48,101 calls): bare expression 77.3%, system
  20.7%, `Eq(...)` 2.0%. Our canonical `Eq` form is the rare form in the wild.
- Used in the wild, never by us: `binomial` 1.39%, `factorial` 0.76%,
  `sympy.Symbol` 2.30%, `Abs` 0.98%, `factorint` 0.44%, `divisors` 0.39%,
  `isprime` 0.35%, `math.comb` 0.43%, `itertools.permutations` 0.58%,
  `combinations` 0.55%, `product` 0.36%; methods `.subs` 7.31%, `.evalf`
  1.95%.
- Used by us, rare in the wild: `cancel`, `linsolve`, `div`, `gcdex`,
  `discriminant`, `interpolate`, `multiplicity`. Rare is not useless:
  `linsolve` is kept (the maintainer, 2026-09-29).
- Our band 8 number-theory records call no library at all (set
  comprehensions over `range`), and bands 15-23 have no Python records.

## Proposal

Maintainer rulings, 2026-09-29 (recorded in root `CLAUDE.md`):

1. The Python program of a tool record may be non-unique. The DSL traces
   keep the zero-ambiguity rule. The maintainer is not fully confident; a pilot can
   overturn this.
2. List every part of the API of the four modules. Give every useful call at
   least 3 distinct program shapes, preferably more.
3. Number theory and counting are taught in Python (amends C-10).
4. `sympy.solve(sympy.Eq(lhs, rhs), x)` is the canonical equation form.
   `linsolve` is its own API piece (matrix input, a `FiniteSet` of tuples with
   free parameters kept; `solve((A, b), x, y)` returns `[]` with no error on
   sympy 1.14.0).

Build, in order:

- A survey of call usage in public math tool-use corpora (reference only,
  never a corpus). Output in `ignored/api-surface/`.
- A manifest, one entry per call: the operation, the canonical form, the
  return shape, how the printed value is read into the answer notation, the
  lanes that teach it, and the distinct shape count.
- A shape key for programs: the canonical print with numerals as `#` and
  names as slots. Coverage is counted in distinct shapes, never in rows.
- A lint rule at the call level (a call outside the manifest fails), like
  L22/L27 at the module level.
- The gap list (a useful call with fewer than 3 shapes) becomes sibling-stage
  requests.

## Alternatives considered

- One canonical call per operation everywhere (my first proposal): keeps
  sharp logits on the program, but one exposure per call gives the model a
  narrow picture of each API piece. The maintainer chose variety for the program.
- Name the call in the question ("use sympy's linsolve") for some records:
  variety with no ambiguity, because the question fixes the procedure. Not
  ruled yet; a way to hedge rule 1.
- Keep C-10 and teach counting and number theory only in Lean: proofs of
  small facts do not fit 512 tokens, and the instruct model will meet these
  problems with Python in hand.

## Acceptance criteria

- The manifest lists every public name of the four modules with a keep or
  drop decision and a reason.
- Every kept call has at least 3 distinct program shapes over admitted draws.
- The lint rule fails a program that uses a call outside the manifest.
- The boxed-answer notation question (pathology class A, 6.11.2 and 6.9.4) is
  ruled separately; rule 1 does not cover the answer.

## Risks

- Rule 1 may cost accuracy on the program tokens that a sharp target would
  have given. Measure it in the SmolLM2 pilot before scaling.
- "Remotely useful" is a judgment; rank it by the survey, not by taste.
- More sibling stages means more token budget checks against the 512 ceiling.

## Progress (C0, 2026-09-29): the contract and the tools

STYLE v2.4 (§4.2, §8.4.3, §6.1, L94) holds the rules. Built:

- `configs/api_surface/manifest.yaml`: 1,050 entries over sympy 1.14.0, 184
  keep, 866 drop. Keep = every name a bucket of the plan names (B1-B5) plus
  every name a family file uses today; 3 bucket names are not top-level in
  sympy and are listed at their reachable path (`sympy.ntheory.modular.crt`,
  `sympy.ntheory.digits`, `sympy.functions.combinatorial.numbers.stirling`).
  Drops fall into 12 rule groups (`D-FLOAT`, `D-PRINT`, `D-SPECIAL`, `D-TOPIC`,
  `D-NOBUCKET`, ...). `D-NOBUCKET` (241 names) is the honest fallback: a math
  operation no bucket named yet; a bucket agent proposes it with evidence.
  Drafted by `scripts/trace_design/api_manifest_draft.py`, then owned by hand.
- `tool_records/api_surface.py`: what a program uses (module names called or
  read, members `.attr`, builtin calls), L94, the shape key.
- `scripts/trace_design/api_coverage.py`: the coverage gate and
  `--check-manifest`. On the bands 2-6 snapshot `scan26` (107,729 admitted
  Python rows) 152 of 184 kept names are below 3 shapes; that list is the
  sibling-stage work of the bucket agents.
- L94 in the linter (every record, every filled variant) and at admission
  (`api_not_kept`).

Decisions beyond the contract text, recorded as C0 DEVIATIONs:

- The shape masks numerals inside strings and maps symbol names inside
  `sympy.symbols(...)` to slots. With strings kept whole, `Fraction('2.50')`
  and `sympy.symbols('x')` make every decimal and every letter a new shape, and
  the count would measure instances, not programs.
- L94 checks names read as well as called (`sympy.pi`, `.args`), so the
  manifest closes the whole surface, not only calls.

Open: dict members that natural `factorint` programs use (`.values`, `.items`,
`.keys`) are not in the manifest; B3/B4 will need them proposed. Acceptance
criterion 2 (three shapes for every kept call) is not met: 152 names below.

