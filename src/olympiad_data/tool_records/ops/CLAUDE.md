# tool_records/ops: the tool program compiler (Spec 03)

- `transcribe.py` (T-221..T-224): `transcribe(question, functions=, euler=, divisor_product=)` -> `Atoms` with
  `ref("m1" | "n1" | "v1" | "d1" | "f1" | "e1")`. The question is the only data source. `n/v/d/f` reuse
  `lane_spec.question_numbers/letters/structures/formulas`; never add a second reader for them.
- Precision over coverage: a span the text does not decide is a `Residue` with a named construct, and `ref()` raises
  `Unreadable`. Never make a residue construct "work" by picking a reading; add a `Declarations` field the lane states.
- Every read span passes `verify_span` (round trip, no float, canonical print, grounded numbers, `question_letters`
  letters). A failure turns the span into `verify-failed` residue, so a printer bug never reaches a program.
- Gate: `python -m olympiad_data.tool_records.ops.transcribe gate ...` (see the module docstring); residue with
  decisions in `docs/specs/03-tool-program-compiler/transcriber-residue.md`. Answer disagreements the gate must accept
  are generator defects, listed with reasons in `tests/tool_records/ops/known_answer_defects.json`.
- Mutation log: `tests/tool_records/ops/mutate_transcribe.py` breaks each construct in a temporary copy; every
  mutation must be killed by `tests/tool_records/ops/test_transcribe.py`. A new construct adds a mutation there.
- Lane `declare:` keys reach `transcribe` as keyword arguments (`lane.declarations()`): `functions=` (letters that are
  function names), `euler=`, `divisor_product=`, and `pairs=tuple|interval` (T-225): a bare `(a, b)` span is residue
  `pair-or-interval` unless the prose right before a whole-pair span ends in `interval` (then `Interval.open`) or the
  lane declares the reading. Never guess it in an op. `letters=w` (S3-CG) declares names for objects the question does
  not name (`Atoms.declared`); an op with `Op.fresh` roles takes the first ones as `Symbol` args
  (`undeclared_letter`, `declared_letter_written`), and `compile.declared_template` puts their declaration in
  `Filled.template` so L93 reads them as lane-fixed names. `Op.restates` (16.1 `{1, 3} mod 4`): the compiler reads a
  suffix that restates an argument only when its value is that argument's (`compile._restated_read`).
- `gcd(49,100)` / `lcm(...)` (also `\gcd`, `\operatorname{lcm}`): one comma that is the whole argument list is the
  argument separator, so the transcriber reads two numbers where `lane_spec.question_numbers` reads one comma group.
  From that span on, `nN` runs ONE AHEAD of the lane's `qN`. An op must use `nN` (or `Number.start/end` offsets), never
  translate a `qN` index from a template lane. Three or more groups (`gcd(12,345,678)`) stay ambiguous (residue).
- Residue names added by T-225 (decisions in `docs/specs/03-tool-program-compiler/transcriber-residue.md`):
  `pair-or-interval` (above), `projection-operator` (`\Pi_D(z)`, 66.5). A prose hyphen before a number (`length-9`)
  is not a minus (`lane_spec._is_prose_hyphen`).
- W-TR (T-608) atoms: `Extremum` (`\max e`, `\min(e)`, `\arg\max e` as the WHOLE span: the extremum of e over the
  domain the question states elsewhere; `parts[0]` is the objective, `MathSpan.extremum` names which; no Python
  value; anywhere else residue `extremum-over-domain`; `\max(a, b)` stays `sympy.Max`), `FiniteSet` (`{a,b}` with a
  comma or after `=`), a named set `D = S` (`MathSpan.set_name`), `Member` (`x\in S`, `sympy.Contains`), a closed
  `Interval` (`[a,b]` after `\in`, after the prose cue `interval`, or under `pairs=interval`; else
  `pair-or-interval`), `SetBuilder` (`\{z: c1, c2\}`, parts = the letter and the `and` of the conditions). A set,
  membership or extremum inside an expression is residue (`_placement`). Shapes and census:
  `docs/specs/03-tool-program-compiler/transcriber-residue.md` "W-TR". A new span kind needs its entry in
  `compile._SPAN_TYPES` and `printer.INPUTS` (a missing one is a KeyError at admission, not a reject).
- `lean.py` (T-401, T-402): statement builders and proof recipes for Lean op lanes. Builders (`value_eq`,
  `value_singleton`, `value_eqs`, `crt`, `is_least`, `is_greatest`, `verdict`, `claim`) take `Term`s printed from
  transcriber atoms (`span_term`, `number_term`; Lean 4 / Mathlib precedence) and return a `Statement` (signature,
  hole spans as a `lane_spec.Match`, hole types) that `lane_spec.statement_at`/`uniqueness_theorem` read unchanged.
  `Statement.uniqueness` writes `u`/`ht`; `Statement.witness` and `lean.exclusivity(own, others, refutes, witness)` write
  `w` and the refutations from the op's statements, because a builder's match has no lane slot map.
  `recipe(name, **holes)` returns a named tactic script with typed holes. Table, kernel times, coverage and the blocks
  that fail the ship standard: `docs/specs/03-tool-program-compiler/lean-recipes.md`.
- Lean op lanes (T-403): `LEAN_OPS` in `lean.py` (`@_lean_op(name, params, comparator, hole_type, why)`); an op takes
  question references only (`m`/`n`/`v`), and the value comes from the guess. `compile_lean_lane` returns
  (Filled, typing, `emit.LeanOp`); `compile.compile_lane` routes a `tool: lean` op lane there and `emit_op` hands the
  LeanOp to `check_theorems` (`lean_op_theorems`). A lane `type:`/`hole-type:` the op does not give is refused
  (`op_typing_mismatch`), never obeyed. `lean_static_problems` is L99 for Lean op lanes. T-606 (S3-LQ) adds:
  `kind="claim"` ops (the statement is the question's claim; its computed values are holes of the statement,
  weighed as `claim_statement_hole`: F-1, maintainer 2026-10-05, 24.17/24.18/24.20 via `_claim_holes`, which refuses a
  guess the question's numbers do not give (`value_disagrees`), since no `u` pins a claim's hole; the older form,
  `?k` proof slots, `LeanBuilt.proof_values`, weighed as `claim_proof_hole`, has no op user after F-1); `LANE_TYPED` ops (the lane's `type:`/`read:` read the
  guess into `Lit`s, as `lane_spec.derive_holes`; the lane's `hole-type:` must equal the op's); a last param `n+`
  takes one or more references. An op checks that its references are an instance of the question (the 25.12
  Vieta flip checks a² + b² = k(ab + 1)) before it writes a statement. Lean verdict op lanes: `kind="verdict"` ops
  (W-LA's routing in `compile_lean_lane`: `build(args, outcome, value)`; the lane declares `type: <label> => label`).
  A verdict op DECIDES the outcome from the question's numbers and refuses a guess that names another
  (`verdict_disagrees`) or an instance no label of the lane describes (`verdict_undecided`); the helpers that do it
  (`verdict_op`, `check_decided`, `build_verdict`, ...) live in `lean_proof.py`, and its verdict ops register only
  when `LEAN_OP_KINDS` holds `verdict`. Area modules of W-VD: `lean_proof.py` (bands 24-27 verdicts; tests
  `test_lean_proof_ops.py`, mutation log `ignored/spec03/w-vd/mutate.log`) and `lean_counting.py` (band 15:
  counting, pigeonhole, graph and invariant ops; F-8 statements count the objects through Mathlib lemmas; tests
  `test_lean_counting_ops.py`, mutation log `ignored/spec03/w-vd/mutate15.log`). S3-LQ tests:
  `test_lean_proof_machinery_ops.py`. W-TR (T-608, 2026-10-06): the band-65 argset ops take an `Extremum` span
  whose mode must be the op's, and compute the extremum and its points exactly (finite domains, closed and open
  intervals, ℝ) to refuse a guess the question does not give (`value_disagrees`); 66.1 `halfspace_margin` reads a
  `SetBuilder` or a bare `a x + b y ≤ c`; op mutation log `ignored/spec03/w-tr/mutations_ops.md`. W-L2 (T-608, 2026-10-05): `lean_numtheory.py` holds the band-16/23 Lean ops (CRT
  systems, Euler/Fermat, φ/τ/σ, Pell, valuations, two squares, Vieta); tests `test_lean_numtheory_ops.py` (pins of
  every op line and outcome, sympy-route oracles), mutation log `ignored/spec03/w-l2/parity/mutate1623.log`. Param
  kind `d` (maintainer ruling dN): `structure_terms` reads a whole question set (`S={5,-30,66,55}`) as Lean integer
  literals, refusing maps, nesting, names, fractions, ℕ negatives and empty sets; `LEAN_PARAM_KINDS` is checked at
  registration (`f` has no Lean reading). A pattern outcome (`$k` captures) is marked by `pattern_diff`
  (`answer_marks` routes it, T-013): its value and the first run where it parts from each other outcome. The
  band-16/23 `beside` Lean lanes are op lanes too; their pins are family records (`source: beside`).
  Pilot ops: 14.3 (three lanes) and 25.16; parity with the template lanes is
  `ignored/spec03/s3-ln/t403.py`. Tests:
  `tests/tool_records/ops/test_lean_pilot_ops.py`, `test_lean_op_checks.py`.
- Search loops (maintainer 2026-10-05, 35.11 BFS): an emitter may write ONE loop only when it declares `Emitter(loop=True)`;
  `compile._candidates` carries `loop` to the candidate and `statement_problems(lines, result, loop=True)` checks the
  form with `loop_problems` (`while <expr>:` / `for <name> in <name>:`, no `else`, 1-3 assignments to names bound
  before the loop). The linter's L23 uses the same `loop_problems` for op-lane records only. A template lane never
  gets a loop. Tests: `tests/tool_records/ops/test_w_sm_rulings.py`.
- Printer types (W-SM): `Bool` is a scalar (a yes/no verdict prints the condition; the lane's `read:` lines map the
  DSL labels). `Line[T1, T2, ...]` (numerals only: Int, Rational, Decimal; two or more; never nested) prints
  `print(a, b)`, for the comparator type `decimals` (6.12.2 `decimal_abs_roots`).
- `optimization.py` (W-API, maintainer 2026-10-06): the Python halves of the 65.5/66.3/66.4 dual lanes, under the Lean
  ops' names (`linear_max_icc`, `quadratic_min_icc`, `max_affine_min_range`, `abs_min_range`); they teach
  `sympy.Max`/`sympy.Min`. Tests `test_optimization_ops.py`, `test_w_api_rulings.py`. `sympy.Function` is out of
  the manifest: `assemble` refuses a program that reads a question function letter (`undefined_function`); an
  emitter writes the function's body, never the letter.
- Ruling 6 (maintainer 2026-11-06, W-API2): Python halves of dual lanes in Lean-only bands, under the Lean ops' names where
  one exists. `linalg_b.py` (bands 32-33, `sympy.Matrix` methods: rank, nullspace, rowspace, columnspace, eigenvals,
  charpoly, solve, project, GramSchmidt, QRdecomposition, solve_least_squares), `numtheory_b.py` (25.16, 26.15,
  50.2.3, 51.4: isprime, primefactors, factorint, divisors, n_order, totient, divisor_count/sigma),
  `counting_b.py` (17.3 `subset_count`, `sympy.subsets`; the 17.3 tiling lane reuses `arith.tilings_1_2`). Tests
  `test_{linalg,numtheory,counting}_b_ops.py`. `compile._unify` unifies same-kind collections element by element, so
  a matrix with an integer row and a fraction row (33.14) types as `List[Set[Rational]]`.
- `arith.solve_at(e, at)` (5.9.3 φ): the one letter of an equation the values do not give, solved with
  `sympy.solve(sympy.Eq(...), x)[0]`; linear only (one solution). φ is `sympy.GoldenRatio` only under
  `declare: golden=yes`.
- Prose expressions (W-READ, 2026-10-17): `eN` is `transcribe.read_prose`, an ADDITION: it reads `p(x)=e`, `x0=e`
  and `∫_{a}^{b} (e) dx` outside every `$...$` span (`ProseSpan`: `head`, `name`, `variable`, `bounds`), ends the
  run by the text alone, and names everything else `prose-*` residue. It must never move an `m/n/v/d/f` reference
  (W-READ R3 compared every draw of bands 2-84 before and after; `test_transcribe_prose.py` checks it in small). Its letters
  are not `question_letters`: `compile.fixed_template` (`declared_template` + `prose_template`) declares a referenced
  `eN`'s letter as a template line, so L93 reads it as lane-fixed; the linter's record check reads the same function
  (`record_fixed_template`; that lint call is W-READ's separate lint patch). `calculus.py` holds the band-36 Python ops over `eN` (tests `test_calculus_ops.py`,
  reader tests `test_transcribe_prose.py`, mutations M83+ in `mutate_transcribe.py`). Lean ops take `e`
  (`lean.LEAN_PARAM_KINDS`): `lean_calculus.py` 36.1 `difference_quotient` (p and its defining equation as binders:
  p is used twice), 36.7 `max_over_candidates` (p used once, so the §5.6 set-builder with p written in place: L68,
  L49), 36.9 `definite_integral_ftc` (FTC through the antiderivative's `HasDerivAt` chain); tests
  `test_lean_calculus_prose_ops.py`. `lane_spec.lean_numbers` reads a digit after `..` as an interval bound (L31).
- W-READ2 (2026-11-06): opt-in prose readings. `declare: imaginary=yes` reads `i` as `sympy.I` (never a text rule:
  26.19 writes `i` as an index); `declare: prose=sequence` adds the head `a_n=e` and `prose=bare` a bare expression
  from its first letter written with a power (both opt-in: a text rule renumbers 36.10's `eN` and reads 141 stages'
  prose powers). One text rule: a function head's run ending in ` on [a,b]` with two closed ends is the expression
  and `ProseSpan.domain`; anything else stays the residue it was. `lane_spec.PROSE_HEADS` is the one list of heads.
  R3 compared the m/n/v/d/f AND eN lists of every draw (`ignored/spec03/w-read2/r3/compare.md`). Lean ops over these
  readings: `lean_closure_read.py` (44.6, 45.4, 49.1, 49.6, 52.2; tests `test_lean_closure_read_ops.py`, reader tests
  `test_transcribe_opt_in.py`, mutations M106+ in `mutate_transcribe.py`).
- Library first (W-LIBFIRST, 2026-11-07; DESIGN-GUIDE N-171 to N-173): an emitter calls the library that does the
  work, inside the call's contract; a lane keeps at most one brute-force emitter, only where the question asks for the
  enumeration, and its family file marks it. `crt_merge`/`crt_merge3` call `crt` on pairwise coprime moduli only and
  `sympy.ntheory.modular.solve_congruence` otherwise; `cycle_colorings` uses `.trace()`; `arith_series`/`arith_sum`
  take a declared index letter (`fresh=("k",)`, lanes `declare: letters=k`) for `sympy.summation`; `power_rule` is
  retired (no call keeps a numeric power, so the 6.9.x power lanes have no Python lane).
