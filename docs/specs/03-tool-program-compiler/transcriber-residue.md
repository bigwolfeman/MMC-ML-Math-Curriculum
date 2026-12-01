# Transcriber residue (Spec 03, T-222, gate S3-G2)

Status: MEASURED 2026-09-30 at HEAD `1549522` plus the uncommitted
`src/olympiad_data/tool_records/ops/transcribe.py`. Owner: S3-2B.
T-225 follow-ups (S3-2T) re-measured 2026-09-30 at HEAD `cd4a720` plus the
working tree: see "T-225 follow-ups" below; the tables above it are the
T-222 measurement, unchanged except where that section says. W-TR (T-608)
re-measured all bands 2-84 on 2026-10-06 at HEAD `2458b1b`: see "W-TR" at
the end; it supersedes the C4 `extremum-over-domain` decision.

The transcriber (`ops/transcribe.py`) reads a span only when the text decides
its value. Every other span is residue, with a named construct. This file
lists every construct the gate met, its count, and a decision: **support**
(the transcriber reads it, now or with a lane declaration) or **raw** (the
lane keeps a raw template with `why-raw:`, spec §3.7).

## The gate

```
PYTHONPATH=src OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= flock /tmp/olympiad-phaseB-local.lock \
  ./.venv/bin/python -m olympiad_data.tool_records.ops.transcribe gate \
  --bands 2-6 --stages 14.3,34.3,35.1,35.3,35.11,38.3 --seeds 1-400 --jobs 2 \
  --known tests/tool_records/ops/known_answer_defects.json \
  --out ignored/spec03/transcribe_gate
```

Scope: every generator of every stage of bands 2-6 that has a lane block
(243 stages), plus the pilots 14.3, 34.3, 35.1, 35.3, 35.11, 38.3, seeds
1-400, `Drawer(1.0)`. Per span it runs `verify_span`: the Python print (styles
`sympy` and, where it exists, `fraction`) run as Python equals the value
built from the parse; no float; the print is canonical (reprinted equal);
the numbers of the print are exactly the numbers of the span; the letters
read are the span's `question_letters`. A failed check is residue
`verify-failed`, and the gate fails on any.

Two checks do not share the parse tree, because a misread precedence would
round-trip perfectly:

- **Answer agreement.** A draw whose only span is a closed number is compared
  with its DSL answer (`comparator.read_guess(..., "rational")`); a closed
  relation with a 0/1 answer by its truth; a blank relation `a ? b` by the
  relation the answer writes.
- **lexpr parity.** Every read span that `comparator.dsl_to_lexpr` also reads
  is compared with that reading (the letter rules' own code).

## Result

Plain gate (no lane declarations), `ignored/spec03/transcribe_gate/summary.json`:

| measure | value |
|---|---:|
| stages / draws | 249 / 123,600 |
| math spans | 143,682 |
| read (round-trip, exact, canonical, grounded) | 131,460 (91.5%) |
| residue | 12,222 (8.5%), in 10 constructs |
| `verify-failed` spans | **0** |
| draw errors | 0 |
| stages with no residue | 222 of 249 (5 of them, 34.3, 35.1, 35.3, 35.11, 38.3, have no `$` span: their data are `dN`/`fN` references, read by the unchanged v2.6/v2.7 readers) |
| answer agreement | 54,488 agree, **22 disagree**, 69,090 not comparable |
| lexpr parity | 81,482 agree, **0 diverge**, 205 differ at a numeral fraction (all 205 agree with their DSL answer), 49,773 not readable by lexpr |
| ambiguous `nN` numbers | 0 |
| read kinds | Expr 88,171; Eq 33,187; Rel 4,835; List 1,945; Tuple 1,515; Convert 800; Chain 400; Logic 400; Blank 207 |

The 22 answer disagreements are one generator defect, not a transcription
error. Each is `2 × a ÷ b` with `b ∤ 2a` in 2.16.2, 2.16.3, 2.17.2, 2.17.3,
2.17.4: the DSL trace computes `2a`, then divides a different dividend (the
next multiple of `b`) and answers its quotient. Example 2.16.2 seed 211:
`$2 × 10 / 7$` answers `3` (the trace divides 21, not 20). Every key is
listed with its numbers in `tests/tool_records/ops/known_answer_defects.json`;
the gate fails on any disagreement not in that list.

## Residue by construct, and the decision

| construct | spans | stages | what the text leaves open | decision |
|---|---:|---|---|---|
| `letter-call` | 7,647 | 14.3, 5.8.5, 5.11.1, 6.1.4, 6.13.3, 6.13.4, 6.14.1-3, 6.16.1-2, 6.17.1-3, 6.21.2, 6.22.4 | `q(x) = ...` is a function; 5.8.5's `h(l + k)` and 6.21.2's `P(1 + r)^t` are products. Also `x²(...)`. | **support by declaration**: the lane states its function letters (`functions={f}`, `"all"`, or none). Needs a lane key in T-243. |
| `subscript` | 1,758 | 6.15.1-4 | `a_{9}`, `S_{6}`, `a_1=20`: a name, not a question letter (L93) | **raw** (`why-raw: sequence term notation`) until a sequence op defines the name |
| `ellipsis` | 1,298 | 6.15.1-4 | `8, 7, 6, 5, ...`: the listed terms are exact, the rule is not stated | **raw**; proposal for Phase 3: a List with an open tail, the op names the pattern (arithmetic, geometric) |
| `e-power` | 882 | 6.10.4, 6.10.6 (Euler), 5.9.3, 5.9.4, 6.13.2 (a letter) | `e^{21x}` is Euler's number in 6.10.x and `πe²` is a letter in 5.9.x | **support by declaration** (`euler=True/False`) |
| `constant-assigned` | 251 | 5.9.3 | `π = 3.14` tells the solver to use 3.14 for π; as an equation it is false | **raw**; proposal: an `Approx` atom (a substitution the op applies). Since 2026-10-05 5.9.3 writes π and φ as symbols (the 251 is pre-ruling); the √3 lane still states `√3 = 1.73`, which the transcriber does not read as this residue (DESIGN-GUIDE N-142) |
| `division-juxtaposition` | 140 | 6.4.1 | `(100t^3 + 990t)/10t` means a/(bc) by the DSL answer; the lexpr rule reads (a/b)c | **support by declaration** (`divisor_product=True`) |
| `superscript-minus` | 121 | 6.14.2 | `f⁻¹(x)` names the goal, an inverse function | **raw** |
| `colon` | 92 | 14.3 | `f:\{0,1,2\}\to\{0,1,2\}`, a signature | **raw**; the domain after `:` is already `d1` |
| `set-brace` | 32 | 14.3 | `\{0,1,2\}` alone in a span | **support (proposed)**: a set literal of numbers, the same fill as `structure_literal` |
| `word-or-letters` | 1 | 5.8.2 (seed 323) | `or = N`: the letters o, r or the word `or` | **raw**; the question is a generator defect (the letter pool spells a keyword), reported below |

Span constructs that are read, each with a unit test on a real draw
(`tests/tool_records/ops/test_transcribe.py`): U+2212 and `\-`, `\+`
minus/plus glyphs; implicit multiplication (number, letter, `)`, `\sqrt`);
juxtaposed letters; `E`, `I` as letters; `π`, `ℯ` as constants; superscript
digits; `\frac`; numeral fractions `a/b`; mixed numbers `10\frac{2}{3}`;
`\sqrt{}`, `\sqrt[n]{}`, `√`; `\log_b`; `|x|`; `\equiv` with `\pmod{}`,
`\mod`, `mod`, or the modulus in prose; `n^2 \pmod{4}`; `\mid`; `\mod`
and `mod` as an operator; thousands commas; decimals (trailing zeros kept);
`%`; scientific `1.000 × 10^5`; relations `= == != ≠ < > ≤ ≥ \le \ge \lt
\gt \neq`; chains; `or`/`and`; blank relations `a ? b`; trailing `→`;
comma lists; tuples; calls with a comma; piecewise `{e, c; e, c}`.

## With lane declarations

`ignored/spec03/transcribe_declarations.json` states what each lane would
declare (the function letters of 16 stages, `euler` for 5 stages,
`divisor_product` for 6.4.1 and 6.17.3). Same gate with `--declare`:

| measure | value |
|---|---:|
| read | 140,098 of 143,682 (97.5%) |
| residue | 3,584: subscript 1,758; ellipsis 1,298; constant-assigned 251; superscript-minus 121; colon 92; set-brace 32; function-power 31 (14.3 `f^{-1}(2)`); word-or-letters 1 |
| `verify-failed` | 0 |
| answer agreement | 54,488 agree, 22 disagree (the same 22 known keys) |
| lexpr parity | 82,634 agree, 0 diverge, 5,464 `declared`, 205 numeral fraction (all agree with the DSL answer) |
| stages with no residue | 241 of 249 |

Under declarations lexpr parity reports `declared` where the span, re-read
with the lexpr-equivalent declarations (no calls, `e` a letter, (a/b)c),
agrees with lexpr, so the declaration is the only difference; every other
divergence still fails the gate.

Two refusals exist only because of declarations: `call-and-symbol` (6.17.3
`r(x) = x(−9x + 90)/x(4x + 4,000)` under `functions="all"` would make `x`
both a function and a symbol; declaring `{r}` reads it) and `function-power`
(`f^{-1}(2)`).

## Findings for the orchestrator

1. **Generator defect (repair queue, D-43 onward):** 2.16.2, 2.16.3,
   2.17.2, 2.17.3, 2.17.4 `pemdas_*` draws `2 × a ÷ b` with `b ∤ 2a`, and the
   DSL trace divides the next multiple of `b` instead of `2a`. 22 keys at
   seeds 1-400, listed in `tests/tool_records/ops/known_answer_defects.json`.
   A tool program that transcribes the question prints `20/7` where the DSL
   answer says `3`, so L85 rejects every such key.
2. **`lane_spec.question_letters` reads keyword letters.** In
   `$3y − 5 < −8 or 3y − 5 > 22$` (6.12.5) it returns y, o, r, y, so a `vN`
   after the word is off by two. Proposed change (not made, the file is the
   STYLE owner's): skip `or`, `and`, `mod` written as a space-bounded word
   inside a span. The transcriber compares its letters with
   `question_letters` minus those words.
3. **Generator question defect:** 5.8.2 seed 323 writes `$or = N$` (letters
   o and r, juxtaposed), which reads as the word `or`.

## T-225 follow-ups (S3-2T, 2026-09-30)

Four constructs that the op-table (S3-3M) and Lean-builder (S3-4L) agents
found. Each has a test on its real draw in `test_transcribe.py` and
mutations in `mutate_transcribe.py` (M40-M55).

| # | construct | real draw | decision |
|---|---|---|---|
| C1 | a hyphen joins a prose word to a number: `a length-9 board` read as −9 | 15.4 seed 3; also 23.10 `3-mod-4`, 6.10.1-3/6.10.6 `log-boundary-1000`, 24.6 `mod-9`, 24.14 `mod-3`, 25.7 `mod-2` | the sign comes from `lane_spec.QuestionAtoms.signed` (`_is_unary_minus`), not from the transcriber, so the fix is a `lane_spec` patch: `ignored/spec03/transcribe_t225/patch/lane_spec.patch` (`_is_prose_hyphen`: ASCII `-` outside every span, two or more letters glued before it, a digit glued after it, is no sign and no coefficient minus). NOT applied: `lane_spec.py` is S3-2D's file. Its test and mutations M53-M55 are in `patch/c1_tests.patch` |
| C2 | `gcd(49,100)`: a comma number that `question_numbers` also reads as 49100 | 16.12 seed 150 | **support**: the whole argument list of `gcd(`/`lcm(` (also `\gcd(`, `\operatorname{lcm}(`) with one comma and no leading-zero group is two numbers. `nN` counts both, so it runs one ahead of `qN` after such a number; `Number.start`/`end` give the offsets. Three groups, a leading zero, or any other name stay ambiguous |
| C3 | `(0,3)` read as a tuple where 65.4 means an open interval | 65.4 seed 1 (interval), 66.1 seed 1 `z=(0,−1)` (point), 65.1 seed 9 "the open interval $(4,10)$" | a two-item group is residue **`pair-or-interval`** unless the text or the lane decides: the prose right before the span ends in `interval` and the span is the pair (an open interval, `sympy.Interval.open(a, b)`, kind `Interval`), or the lane declares `pairs="tuple"` / `"interval"`. A cue that the declaration contradicts is residue. Three or more items stay a tuple. `declare: pairs=` needs `lane_spec.parse_declare` to accept it (in `patch/lane_spec.patch`) |
| C4 | `\max(...)`, `\min(...)` unknown-command | 66.4 seeds 5, 9 | **support** with two or more arguments: `sympy.Max`/`sympy.Min`. One argument or none in parentheses (65.5 `\max(x−7)` after "For $[−1,2]$", 65.1 `\min 1/(x−3)`) asks for the extremum over a domain stated elsewhere, which `sympy.Max` of one value is not: residue **`extremum-over-domain`**. *Superseded by W-TR (below): read as the `Extremum` atom when it is the whole span.* |
| C4 | `\Pi_{[a,b]}(z)`, `\Pi_D(z)` unknown-command | 66.5 seeds 37, 1 | **raw**, now named **`projection-operator`**. The only lane that reads it is 66.5 `interval_projection_left` (S3-4L's Lean builder), and it reads the span's numbers in order, which needs no reading of the span |

### Gate, before and after

`ignored/spec03/transcribe_t225/run_gates.sh` (before: a snapshot of `src/`
with the wave-1 transcriber, since removed; the HEAD transcriber is kept as
`transcribe_HEAD.py`; after: the working tree). Seeds 1-400, `Drawer(1.0)`,
`--jobs 2`. Logs `gates_before.log`, `gates_after.log`,
`gates_after_declared.log`, `gates_patched.log`; outputs `gate_*/`.

| run | read | residue | verify-failed | answer disagree (all known D-43 keys) | lexpr diverge | ambiguous `nN` |
|---|---:|---:|---:|---:|---:|---:|
| bands 2-6 + pilots, plain, before | 131,460 | 12,222 | 0 | 22 | 0 | 0 |
| bands 2-6 + pilots, plain, after | 129,945 | 13,737 | 0 | 22 | 0 | 0 |
| bands 2-6 + pilots, declared, before | 140,098 | 3,584 | 0 | 22 | 0 | 0 |
| bands 2-6 + pilots, declared, after | 140,098 | 3,584 | 0 | 22 | 0 | 0 |
| 65-66 + 15.4, 16.12, 23.10, 25.6, plain, before | 4,065 | 4,938 | 0 | 0 | 0 | 8 |
| same, plain, after | 3,062 | 5,941 | 0 | 0 | 0 | 0 |
| same, declared, after | 4,197 | 4,806 | 0 | 0 | 0 | 0 |

(143,682 spans over 123,600 draws in the first four rows; 9,003 spans over
6,400 draws in the last three.) With `patch/lane_spec.patch` applied (a
patched copy, `ignored/spec03/transcribe_t225/patched_tree/`), the two
declared runs give the same numbers: 0 verify-failed, the same 22 known
keys.

What moved:

- Plain bands 2-6: the 1,515 `Tuple` spans become `pair-or-interval`
  residue (5.10.1 800, 5.10.3 400, 6.6.1 111, 6.6.2 108, 6.17.2 96: points
  and the unknown pair `(x,y)`). With the new declarations
  (`pairs: tuple` for those five stages in
  `ignored/spec03/transcribe_declarations.json`) the declared run is
  unchanged, span for span.
- 65-66: 671 `Tuple` reads become 1,135 `pair-or-interval` residue (65.1 62,
  65.4 71, 65.5 94, 66.1 718, 66.5 190; the pair inside `z=(0,−1)` also takes
  its `Eq` with it) and 61 `Interval` reads from the prose cue. Declared
  (`pairs: interval` for 65.1, 65.4, 65.5; `tuple` for 66.1, 66.5): 223
  `Interval`, 448 `Tuple`, no pair residue. `unknown-command` falls from 849
  to 354 (the rest is `\in` in 65.2/65.6 and `\lambda` in 66.2): 132 more
  `Expr` spans read (`\max`/`\min` of two arguments), 171
  `extremum-over-domain`, 133 `projection-operator`, and 59 spans move to
  `letter-call` because `f(x)=\max(...)` now reaches the `f(` rule.
- The 8 ambiguous `nN` numbers (16.12 `gcd(49,100)`) are two numbers each.

### Findings for the orchestrator (T-225)

1. **Generator defect (question):** 6.10.1, 6.10.2, 6.10.3 (generator 2) and
   6.10.6 (generators 1, 2) print their problem type into the question:
   "Evaluate log-boundary-1000 $\log_{11}1331$", "Solve
   natural-boundary-1000 $e^{96x}=6874$". 1000 or 10 is then a question
   number (`q1`), and 6.10.6's lanes fill `#q1` with it: the program solves
   `1000 * E**(96x) = 6874`, not the question. 22-28 draws per stage and
   generator in seeds 1-100.
2. **Effect of `patch/lane_spec.patch` on bind fills**, seeds 1-400 of every
   flagged stage (`hyphen_fills.py`): 992 draws change `sN`/`cN`; 197 lane
   fills change, all in 6.10.6 `natural_boundary_10`/`_1000` on the defect of
   finding 1 (the fill was wrong before and after). No other bind line reads a
   changed number.
3. `lane_spec.question_letters` keyword change (S3-2D LET): `verify_span`
   now removes the letters of `or`/`and`/`mod` only while `question_letters`
   still returns them (`_vn_reads_keywords_as_words`), so it is correct before
   and after `let.patch`; delete the probe once LET is committed.

## Mutation log (T-224, T-225)

`OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= flock /tmp/olympiad-phaseB-local.lock ./.venv/bin/python
tests/tool_records/ops/mutate_transcribe.py --out <file>`. Each mutation runs in an isolated copy of
`src/olympiad_data` against `tests/tool_records/ops/test_transcribe.py`; M53-M55 mutate
`lane_spec.py` (the fourth field of the entry).

- Working tree (without `patch/lane_spec.patch`): **52 of 52 killed** (M01-M52),
  `ignored/spec03/transcribe_t225/mutations_worktree.md`.
- Patched copy (with `patch/lane_spec.patch` and `patch/c1_tests.patch`): **55 of 55 killed**,
  `ignored/spec03/transcribe_t225/mutations_patched.md`, copied here:

| id | construct broken | result | first failing test | s |
|---|---|---|---|---|
| M01 | U+2212 minus: drop the dash fold | killed | `tests/tool_records/ops/test_transcribe.py::test_unicode_minus_is_a_minus_binary_and_unary` | 3 |
| M02 | implicit multiplication: drop juxtaposition | killed | `tests/tool_records/ops/test_transcribe.py::test_unicode_minus_is_a_minus_binary_and_unary` | 3 |
| M03 | juxtaposed letters: two letters do not multiply | killed | `tests/tool_records/ops/test_transcribe.py::test_juxtaposed_letters_multiply_and_i_is_a_letter` | 3 |
| M04 | E read as Euler's number | killed | `tests/tool_records/ops/test_transcribe.py::test_capital_e_and_i_are_letters_not_constants` | 3 |
| M05 | I read as the imaginary unit | killed | `tests/tool_records/ops/test_transcribe.py::test_capital_e_and_i_are_letters_not_constants` | 3 |
| M06 | superscript digits: ² read as 3 | killed | `tests/tool_records/ops/test_transcribe.py::test_superscript_digits_are_powers_and_grounded_numbers` | 3 |
| M07 | \frac: numerator and denominator swapped | killed | `tests/tool_records/ops/test_transcribe.py::test_frac_is_an_exact_quotient_and_a_coefficient` | 3 |
| M08 | \sqrt read as a cube root | killed | `tests/tool_records/ops/test_transcribe.py::test_implicit_multiplication_of_number_and_parenthesis_and_root` | 3 |
| M09 | \log_b: base and argument swapped | killed | `tests/tool_records/ops/test_transcribe.py::test_log_with_base_including_a_thousands_argument` | 3 |
| M10 | |x|: the bars dropped | killed | `tests/tool_records/ops/test_transcribe.py::test_absolute_value_bars` | 3 |
| M11 | \equiv \pmod: the modulus dropped | killed | `tests/tool_records/ops/test_transcribe.py::test_congruence_with_pmod_and_with_the_modulus_in_prose` | 3 |
| M12 | thousands commas: never read as one number | killed | `tests/tool_records/ops/test_transcribe.py::test_unicode_minus_is_a_minus_binary_and_unary` | 3 |
| M13 | decimals printed as float literals (T-223) | killed | `tests/tool_records/ops/test_transcribe.py::test_decimals_are_exact_and_keep_the_question_digits` | 3 |
| M14 | mixed number read as a product | killed | `tests/tool_records/ops/test_transcribe.py::test_mixed_numbers_match_the_band3_record_print` | 3 |
| M15 | numeral fraction a/b not atomic (lexpr precedence) | killed | `tests/tool_records/ops/test_transcribe.py::test_numeral_fraction_binds_before_division` | 3 |
| M16 | letter before ( read as a product without a declaration | killed | `tests/tool_records/ops/test_transcribe.py::test_undecided_spans_are_residue[5.11.1-1-0-h(n) = 2n \u2212 6-letter-call]` | 3 |
| M17 | e as a power base read as a letter without a declaration | killed | `tests/tool_records/ops/test_transcribe.py::test_undecided_spans_are_residue[6.10.4-7-2-e^{21x}=52-e-power]` | 3 |
| M18 | a/bc read by lexpr precedence | killed | `tests/tool_records/ops/test_transcribe.py::test_undecided_spans_are_residue[6.4.1-5-0-(100t^3 + 990t)/10t-division-juxtaposition]` | 3 |
| M19 | lone comma number in parentheses read as one number | killed | `tests/tool_records/ops/test_transcribe.py::test_undecided_spans_are_residue[8.7-1-0-(369,800,881)-comma-run]` | 3 |
| M20 | negative integer power printed as Python int power (T-223) | killed | `tests/tool_records/ops/test_transcribe.py::test_band4_decimal_draw_is_exact_in_both_styles` | 3 |
| M21 | int/int division printed as true division (T-223) | killed | `tests/tool_records/ops/test_transcribe.py::test_frac_is_an_exact_quotient_and_a_coefficient` | 3 |
| M22 | verify: the numbers check off | killed | `tests/tool_records/ops/test_transcribe.py::test_verify_catches_a_foreign_or_dropped_number` | 3 |
| M23 | verify: the letters check off | killed | `tests/tool_records/ops/test_transcribe.py::test_verify_catches_letters_that_differ_from_the_vn_reader` | 3 |
| M24 | verify: the round-trip value check off | killed | `tests/tool_records/ops/test_transcribe.py::test_verify_catches_a_wrong_print` | 3 |
| M25 | verify: the canonical-print check off | killed | `tests/tool_records/ops/test_transcribe.py::test_verify_catches_a_non_canonical_print` | 3 |
| M26 | verify: the float check off | killed | `tests/tool_records/ops/test_transcribe.py::test_verify_catches_a_float` | 3 |
| M27 | constant assigned (π = 3.14) read as an equation | killed | `tests/tool_records/ops/test_transcribe.py::test_a_constant_with_an_assigned_value_is_residue` (moved 2026-10-05: 5.9.3 no longer draws `π = 3.14`) | 3 |
| M28 | ellipsis not named | killed | `tests/tool_records/ops/test_transcribe.py::test_undecided_spans_are_residue[6.15.1-1-0-8, 7, 6, 5, ...-ellipsis]` | 3 |
| M29 | subscript not named | killed | `tests/tool_records/ops/test_transcribe.py::test_undecided_spans_are_residue[6.15.1-1-0-a_{9}-subscript]` | 3 |
| M30 | chain a < b < c read as its first relation | killed | `tests/tool_records/ops/test_transcribe.py::test_relations_chains_logic_and_blank` | 3 |
| M31 | = printed as Python == (structural equality) | killed | `tests/tool_records/ops/test_transcribe.py::test_unicode_minus_is_a_minus_binary_and_unary` | 3 |
| M32 | comma in a call does not make it a call | killed | `tests/tool_records/ops/test_transcribe.py::test_calls_with_a_comma_need_no_declaration` | 3 |
| M33 | divisor_product=True ignored (a/bc read as (a/b)c) | killed | `tests/tool_records/ops/test_transcribe.py::test_declarations_resolve_the_letter_call_division_and_e_power` | 3 |
| M34 | a word where an operand stands read as a syntax error, not named | killed | `tests/tool_records/ops/test_transcribe.py::test_undecided_spans_are_residue[5.8.2-323-0-or = N-word-or-letters]` | 3 |
| M35 | a letter power before ( read as a product without a declaration | killed | `tests/tool_records/ops/test_transcribe.py::test_function_powers_and_letter_conflicts_are_residue` | 3 |
| M36 | a letter used as a function and a symbol not refused | killed | `tests/tool_records/ops/test_transcribe.py::test_function_powers_and_letter_conflicts_are_residue` | 3 |
| M37 | a bare function letter inside an expression not refused | killed | `tests/tool_records/ops/test_transcribe.py::test_a_declared_function_letter_stands_alone_or_is_called` | 4 |
| M38 | lexpr parity: any divergence excused as declared | killed | `tests/tool_records/ops/test_transcribe.py::test_lexpr_parity_names_a_declared_reading_and_fails_any_other` | 3 |
| M39 | lexpr parity: a divergence excused without a declaration applied | killed | `tests/tool_records/ops/test_transcribe.py::test_lexpr_parity_names_a_declared_reading_and_fails_any_other` | 3 |
| M40 | gcd/lcm: the argument comma not read as a separator | killed | `tests/tool_records/ops/test_transcribe.py::test_gcd_argument_comma_is_a_separator` | 3 |
| M41 | gcd/lcm: a comma number of three groups or with a leading zero split | killed | `tests/tool_records/ops/test_transcribe.py::test_gcd_argument_comma_is_a_separator` | 3 |
| M42 | gcd/lcm: a comma number split after any name (the call check off) | killed | `tests/tool_records/ops/test_transcribe.py::test_gcd_argument_comma_is_a_separator` | 3 |
| M43 | pair: an undecided (a, b) read as a tuple | killed | `tests/tool_records/ops/test_transcribe.py::test_pair_is_residue_unless_the_text_or_the_lane_decides` | 3 |
| M44 | pair: the prose cue `interval` ignored | killed | `tests/tool_records/ops/test_transcribe.py::test_pair_is_residue_unless_the_text_or_the_lane_decides` | 3 |
| M45 | pair: the prose cue applied to a pair that is not the whole span | killed | `tests/tool_records/ops/test_transcribe.py::test_pair_is_residue_unless_the_text_or_the_lane_decides` | 3 |
| M46 | pair: a declared interval read as a tuple | killed | `tests/tool_records/ops/test_transcribe.py::test_pair_is_residue_unless_the_text_or_the_lane_decides` | 3 |
| M47 | interval: printed as a closed interval | killed | `tests/tool_records/ops/test_transcribe.py::test_pair_is_residue_unless_the_text_or_the_lane_decides` | 3 |
| M48 | \max of one argument read as sympy.Max | killed | `tests/tool_records/ops/test_transcribe.py::test_undecided_spans_are_residue[65.5-2-0-\\max(x\u22127)-extremum-over-domain]` | 3 |
| M49 | \max valued as Min | killed | `tests/tool_records/ops/test_transcribe.py::test_max_min_of_two_or_more_arguments_are_sympy_max_min` | 3 |
| M50 | \max without parentheses read as sympy.Max of what follows | killed | `tests/tool_records/ops/test_transcribe.py::test_undecided_spans_are_residue[65.1-6-0-\\min 1/(x\u22123)-extremum-over-domain]` | 4 |
| M51 | \Pi_ projection not named | killed | `tests/tool_records/ops/test_transcribe.py::test_undecided_spans_are_residue[66.5-37-0-\\Pi_{[4,5]}(\u22122)-projection-operator]` | 3 |
| M52 | letters check: keyword letters removed although the vN reader already skips them | killed | `tests/tool_records/ops/test_transcribe.py::test_keyword_letters_check_holds_before_and_after_the_vn_reader_skips_keywords` | 4 |
| M53 | lane_spec: a prose hyphen read as a minus sign (sN) | killed | `tests/tool_records/ops/test_transcribe.py::test_a_prose_hyphen_before_a_number_is_no_minus` | 3 |
| M54 | lane_spec: a prose hyphen read as a coefficient minus (cN) | killed | `tests/tool_records/ops/test_transcribe.py::test_a_prose_hyphen_before_a_number_is_no_minus` | 3 |
| M55 | lane_spec: U+2212 after a word read as a hyphen | killed | `tests/tool_records/ops/test_transcribe.py::test_a_prose_hyphen_before_a_number_is_no_minus` | 4 |

## W-TR: extremum, sets, set-builder (T-608, 2026-10-06)

Goal: the 8 trained Lean template lanes of bands 65-66 (65.1
`reciprocal_min_gate`, 65.2 `finite_negative_max`, `finite_tie_argmax`, 65.3
`quadratic_vertex_interval_endpoint`, 65.5 `decreasing_endpoint_max`,
`increasing_endpoint_max`, 66.1 `halfspace_membership_in`, `_out`) became op
lanes. At HEAD every one of their 695 draws (seeds 1-400) had residue: syntax
522 (`{a,b,c}`, `[a,b]`), letter-call 201, extremum-over-domain 171,
pair-or-interval 111, unknown-command 95 (`\in`, `\arg`), set-brace 42.
Now: 0 draws with residue under each lane's `declare:` line
(`ignored/spec03/w-tr/residue8.py DUMP --declared`); without declarations
the rest is letter-call 201 (`f(x)=…`, `functions=f`) and pair-or-interval
392 (`pairs=`), both decided by the lane.

### Atom shapes added

| atom (`MathSpan.kind`) | text | node | value / print | where it is read |
|---|---|---|---|---|
| `Extremum` | `\max e`, `\max(e)`, `\min e`, `\min(e)`, `\arg\max e`, `\arg\min e` | `extremum(e)`, text `max`/`min`/`argmax`/`argmin` (`MathSpan.extremum`) | `parts[0]` is the objective e; no Python value (`NoPythonValue`) | the whole span only. Without parentheses the operand is the rest of the span (`\min 1/(x−3)`). Inside an expression (`\max(x+1)^2`, `2\max x`, `f(x)=\max(x)`), with a relation as operand, or `\arg\max(a, b)`: residue `extremum-over-domain`. `\max(a, b)` of two or more arguments stays `sympy.Max`. A bare `\arg`: `unknown-command` |
| `FiniteSet` | `{a,b,c}`, `\{a,b\}`, `D={4}` | `finiteset(items)` in question order | `sympy.FiniteSet(...)` | a brace group with a depth-0 comma, or right after `=` (a one-item set), with no semicolon (a semicolon is `piecewise`). A thousands number inside (`{1,234}`) is residue `comma-run`. `{x+1}` with no comma, not after `=`, stays a group |
| (named set) | `D = <set>` | `setdef(D, set)` | the set's value and print; `MathSpan.set_name` is `D`; the kind is the set's kind | a letter on the left of `=` and a set on the right. Before W-TR `D={4}` was read as the equation `Eq(D, 4)` (DESIGN-GUIDE negative proposed) |
| `Member` | `x\in S` (S a set, `[a,b]`, `(a,b)`) | `member(x, S)` | `sympy.Contains(x, S)` (`_BOOL`) | `\in` followed by a brace set, `\{…\}`, `[a,b]` (a closed interval) or `(a,b)` (an open interval). `x\in D` (a name): residue `member-of-non-set` |
| `Interval` (closed) | `[a,b]` | `interval(a, b)` text `closed` | `sympy.Interval(a, b)` (`MathSpan.closed`) | after `\in`, a whole span after the prose cue `interval` (13.4 "the closed interval", 66.5 "onto the interval"), or under `declare: pairs=interval`. Otherwise residue `pair-or-interval` (it can be a list, a vector, a commutator); `pairs=tuple` keeps it residue. Three or more items: `bracket-list`. `[ABD]` (no comma) stays `syntax` |
| `SetBuilder` | `\{z:c\}`, `\{x:c1,c2\}` | `setbuilder(z, c)`; several conditions are `and` | `parts` = the bound letter and the condition; no Python value | each condition must be a relation, chain, `or` or `and`; otherwise `set-brace`. `D=\{3x+3y=5\}` (no bound letter) stays `set-brace`. A colon outside a set-builder stays `colon` |

Placement (`_placement`): a set, a membership, a named set or an extremum
inside an expression is residue `set-in-expression` / `extremum-over-domain`
(66.5's box `[4,5]\times[−1,0]` under `pairs=interval`). A congruence,
divisibility or blank inside a list is residue `nested-relation`.

### Two gate crashes at HEAD over bands 7-84

The HEAD gate never finished a run over bands 2-84. Both are fixed in this
change, and the BEFORE census below is HEAD plus these two fixes only
(`ignored/spec03/w-tr/transcribe_BEFORE.py`).

1. 8.4 seeds 230, 272, 312, 337: `$5^6\mid 7^2140,625^1$` reads as a list
   holding a divisibility, and the printer raised `NoPythonValue: a divides
   has parts`. Now residue `nested-relation` (4 spans).
2. 8.4 seeds 246, 282: `$67,228^34^2$` reads as 67228^(34^2), whose str
   passes Python's 4300-digit limit inside the gate's detail f-string. The
   detail now names its size (`_brief`: `<a rational of 18539 bits>`).

Both questions state a number other than the one the answer is about
(8.4's stacked powers): reported for the repair queue as candidates, not
fixed (old generators are frozen).

### Gate, before and after

```
PYTHONPATH=src OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= flock /tmp/olympiad-phaseB-local-2.lock timeout 3000 \
  ./.venv/bin/python -m olympiad_data.tool_records.ops.transcribe gate --bands 2-84 --seeds 1-400 --jobs 2 \
  --known tests/tool_records/ops/known_answer_defects.json --out <dir>
```

Plain (no declarations), 475 stages, 214,000 draws, 223,927 spans; logs
`ignored/spec03/w-tr/gate_before_plain.log`, `gate_after_plain.log`.

| construct | before | after | change |
|---|---:|---:|---:|
| **read** | 183,525 | 184,836 | +1,311 |
| **residue** | 40,402 | 39,091 | −1,311 |
| syntax | 3,651 | 1,094 | −2,557 |
| pair-or-interval | 8,405 | 10,228 | +1,823 |
| unknown-command | 5,624 | 5,355 | −269 |
| extremum-over-domain | 171 | 0 | −171 |
| set-brace | 169 | 32 | −137 |
| every other construct | unchanged | unchanged | 0 |
| verify-failed, draw errors, lexpr diverge | 0 | 0 | 0 |

Every span that moved (`ignored/spec03/w-tr/span_diff.py`, span for span,
`span_diff_v2.json`): 3,231 spans, no `nN` change.

| spans | before → after | stages |
|---:|---|---|
| 1,823 | syntax → pair-or-interval (`[a,b]` with no cue) | 13.4, 13.7, 65.3-65.6, 66.1, 66.3, 66.5, 66.6 |
| 615 | syntax → FiniteSet | 65.1, 65.2, 65.6 |
| 236 | unknown-command → Member | 65.2, 65.6 |
| 171 | extremum-over-domain → Extremum | 65.1, 65.2, 65.3, 65.5 |
| 119 | syntax → Interval (closed, prose cue) | 13.4, 66.5 |
| 105 | set-brace → SetBuilder | 66.1 (42), 66.6 (63) |
| 97 | Eq → FiniteSet (`D={4}`) | 65.1, 65.6 |
| 33 | unknown-command → Extremum (`\arg\max`) | 65.2 |
| 32 | set-brace → FiniteSet (`\{0,1,2\}`) | 14.3 |

The answer agreement over 2-84 reports 193 disagreements, before and after
alike, per stage: 2.16.2-2.17.4 22 (the known D-43 keys), 16.2 65, 16.3 47,
9.4 47, 8.4 12. The 171 not in the known list are no transcriber errors:
the check compares one span's value with the stage answer, which fits bands
2-6 only (16.2/16.3 state the power to reduce, 9.4 a segment). 8.4's 12
are question-text candidates for the repair queue
(`ignored/spec03/w-tr/needs/04-repair-queue-8-4.md`). Not a W-TR change.

No other stage gains or loses an emitted record: an emit of every draw of
bands 2-84 (seeds 1-400, `--tools lean,python`, the admission's
`emit_or_reject`, `ignored/spec03/w-tr/dumps/all_diff.log`) gives 213,305
of 214,000 rows identical, and the 695 others are exactly the 8 lanes' draws
(now op lanes; 16 bodies of 65.1 write `1 / x` for the template's `1 / (x)`).

### Mutation log (W-TR)

`mutate_transcribe.py`: **82 of 82 killed** (`ignored/spec03/w-tr/mutations_transcribe.md`).
M47, M48 and M50 were rewritten for the new code; M59-M82 are new:

| id | construct broken | first failing test |
|---|---|---|
| M47 | interval: an open interval printed as a closed one | `test_finite_sets_named_sets_and_membership` |
| M48 | `\max` of one argument read as `sympy.Max` (the paren form) | `test_an_extremum_of_one_expression_is_the_objective_over_the_stated_domain` |
| M50 | `\max` without parentheses read as `sympy.Max` of what follows | same |
| M59 | extremum: `\arg\max` read as `\max` | same |
| M60 | extremum: `\min` read as `\max` | same |
| M61 | extremum: a relation accepted as the objective | same |
| M62 | set: a brace with a comma read as a group | same |
| M63 | set: a brace right after `=` read as a group (`D={4}` as D = 4) | `test_finite_sets_named_sets_and_membership` |
| M64 | set: items not in question order | `test_an_extremum_of_one_expression_is_the_objective_over_the_stated_domain` |
| M65 | set: a thousands number inside a set read as one number | `test_finite_sets_named_sets_and_membership` |
| M66 | set: a lone thousands number in braces read as one number | same |
| M67 | named set: `D = S` read as an equation | `test_an_extremum_of_one_expression_is_the_objective_over_the_stated_domain` |
| M68 | membership: the set after `\in` read as a group | `test_finite_sets_named_sets_and_membership` |
| M69 | membership: printed as an equation | same |
| M70 | closed interval: valued and printed as an open one | `test_closed_intervals_are_read_where_the_text_or_the_lane_decides` |
| M71 | bracket pair: an undecided `[a, b]` read as a closed interval | `test_an_extremum_of_one_expression_is_the_objective_over_the_stated_domain` |
| M72 | bracket pair: the prose cue `interval` ignored | `test_closed_intervals_are_read_where_the_text_or_the_lane_decides` |
| M73 | bracket pair: `x \in [a, b]` does not decide an interval | same |
| M74 | bracket: a list of three items read as an interval | same |
| M75 | set-builder: the conditions joined by `or` | `test_set_builder_is_the_bound_letter_and_its_conditions` |
| M76 | set-builder: a condition that is no relation accepted | same |
| M77 | set-builder: the bound letter not read as a question letter | same |
| M78 | escaped brace: a malformed one named `syntax`, not `set-brace` | `test_undecided_spans_are_residue[66.5-44-0-D=\{3x+3y=5\}-set-brace]` |
| M79 | colon: read outside a set-builder | `test_set_builder_is_the_bound_letter_and_its_conditions` |
| M80 | placement: a set, an extremum or a parts relation accepted inside an expression | `test_an_extremum_of_one_expression_is_the_objective_over_the_stated_domain` |
| M81 | placement: a congruence, divisibility or blank accepted inside a list | `test_undecided_spans_are_residue[8.4-230-0-…-nested-relation]` |
| M82 | gate detail: a huge value printed (the 4300-digit str limit) | `test_gate_detail_names_a_huge_value_by_its_size` |

The op changes (`ops/lean_analysis.py`, `ops/lean_analysis_verdict.py`) have
their own log: `ignored/spec03/w-tr/mutate_ops.py`, **20 of 20 killed**
(`ignored/spec03/w-tr/mutations_ops.md`).

## W-READ: prose expressions `eN` (2026-10-17)

Goal: the 18 band-36 lanes (36.1, 36.3-36.9, 36.13, each with its `_edge`
lane) that W-C36 left `none` because no reference read a polynomial written
in prose (`Data: p(x)=-8x^2 - 6x - 1.`). `nN` keeps a unary minus only
(`- 6x` reads 6), an unwritten coefficient 1 has no number, and `fN` reads
boolean formulas only. That was a gap in the reader, not in the data.

### Atom shape added

| atom | text | node | value / print | where it is read |
|---|---|---|---|---|
| `ProseSpan` (`eN`), head `function` | `p(x)=e` | the `mN` parse of e; `name` p, `variable` x | the expression's sympy value and print, as a `mN` span | outside every `$...$` span; one-letter name, one-letter variable, `=` not `==`; no letter, digit, `_`, `\` or prime directly before the name (`2p(x)=`, `a_p(x)=`, `p′(x)=` are no heads) |
| `ProseSpan`, head `value` | `x0=3`, `h=-1`, `ε=1/5` | the parse of the value; `name` x0 | as above | one letter and optional digits, then `=`; a value that starts with a bracket (`S={1,2}`, `L=[a,c]`: `dN`) or parses as a formula (`φ=P&Q`: `fN`) is another reader's datum |
| `ProseSpan`, head `integral` | `∫_{a}^{b} (e) dx` | the parse of e; `variable` x; `bounds` (a, b) as Terms | as above; the bounds have their own values | the whole head only: both braced bounds, the parenthesized integrand, `d` and one letter (`∫p dx` and a head with no `dx` are no heads) |

The end of the run is decided by the text alone: the first `,` or `;` plus a
space outside brackets, a `.` not before a digit, a `?`, a line end, a
bracket that closes one opened before the head, or the end of the
question. A binary minus is signed (`- 6x` is −6x), an unwritten coefficient
1 is read (`- x`), a double sign reads as written (`x^2−-11x`). Every span
passes `verify_span`. `Atoms.prose` is a new field; `math`, `numbers`,
`letters`, `structures`, `formulas` and `declared` do not change for any
draw (below). A prose letter is not a `question_letters` letter:
`compile.fixed_template` declares a referenced `eN`'s letter as the op
lane's template line, so L93 reads it as lane-fixed (emitter and linter
read the same function).

### Residue by construct, and the decision

Measured over every real stage of bands 2-84, seeds 1-400, difficulty 1.0,
every generator: 1,250 stages, 524,000 draws, 0 draw errors
(`ignored/spec03/w-read/tools/r1_census.py`, `r1/census.md`). 87,768 draws
have a read prose atom (heads read: value 142,453, function 12,453, integral
400), 67,044 a prose residue. Only band 36 references `eN`; every other read
atom is measured, not trained.

| construct | atoms | stages | example (draw) | decision |
|---|---:|---:|---|---|
| `prose-word` | 45,751 | 169 | 55.5.4 `s=xxx, t=yyyyy` | a run of two or more letters is prose or a string; a product the text does not mark is no reading |
| `prose-letter` | 10,543 | 29 | 49.1 `z=−4+3i` | a letter in a value, or one other than the function's variable, may be a word or a unit (`i`); residue |
| `prose-end` | 9,914 | 35 | 75.13 `x=0,y=1,z=0` | a `,` or `;` before a non-space (a list, a thousands mark) leaves the end undecided |
| `prose-not-expression` | 1,344 | 5 | 45.2 `p=a+b=−4` | a relation, list or set is no expression |
| `unknown-char`, `subscript`, `letter-call`, `colon`, `leading-zero`, `ellipsis`, `number-after-letter` | 11,299 | 30 (with overlaps) | 69.1 `f=a(x−h)²` (`letter-call`) | the `mN` parser's own residue inside the run |
| `verify-failed` | 400 | 1 | 44.5 `b=1 (a<b), …` reads `1 (a<b)` as a product, and `verify_span` refuses it | the safety net worked; a precise rule (a `(` after a value) would name it earlier. Not band 36 |

### Gate, before and after (W-READ R3)

`ignored/spec03/w-read/tools/r3_fingerprint.py`: the sha256 of
(question, math, numbers, letters, structures, formulas, declared) per draw
and per declaration set any lane of its stage states (78 sets over 74
stages, from every family file, W-P30's band 30 and W-AA39's bands 39-40
included), in the base tree (3f1db34 + W-C36) and in the reader tree:
1,289 registry stages, 539,600 draws, 580,400 fingerprints, **0 differ**
(`cmp` of the two files). An emit of every draw of bands 2-84 with a lane
block (`tools/emitdiff.py`, admission's `emit_or_reject`): 271,600 draws in
both trees, 0 differ in reject code or record body; 202,951 differ in
`compiler_version` only (the transcriber's source hash is in every op row);
1,600 are new (36.3, 36.4, 36.8, 36.13).

### Mutation log (W-READ)

`mutate_transcribe.py` runs `test_transcribe.py` and `test_transcribe_prose.py` against each mutation: **105 of 105
killed** (`ignored/spec03/w-read/evidence/mutate_transcribe_all.md`). M83-M105 are new:

| id | construct broken | first failing test (`test_transcribe_prose.py`) |
|---|---|---|
| M83 | prose: function heads not read | `test_a_function_head_reads_the_body_with_every_binary_minus_signed` |
| M84 | prose end: `, ` does not end the expression | `test_a_comma_and_space_ends_a_head_and_value_heads_follow` |
| M85 | prose end: a `.` before a digit ends the expression | `test_a_decimal_point_does_not_end_the_expression` |
| M86 | prose end: a comma before a non-space read as an end, not residue | `test_what_the_text_does_not_decide_is_residue[Data: x0=1,000, h=2.-prose-end]` |
| M87 | prose end: a `$` inside the run not residue | `test_what_the_text_does_not_decide_is_residue[Data: p(x)=2x + $y$.-prose-end]` |
| M88 | prose end: a bracket opened before the head does not end it | `test_a_closing_bracket_opened_before_the_head_ends_it` |
| M89 | prose: a word not residue | `test_what_the_text_does_not_decide_is_residue` (its first case, `p(x)=2x - 7 dollars`) |
| M90 | prose: a letter other than the head's variable accepted | `test_what_the_text_does_not_decide_is_residue[Data: y=2x+1.-prose-letter]` |
| M91 | prose: a relation accepted as an expression | `test_what_the_text_does_not_decide_is_residue[Data: p(x)=x<3.-prose-not-expression]` |
| M92 | prose: an empty run not residue | `test_what_the_text_does_not_decide_is_residue[Data: p(x)=.-prose-empty]` |
| M93 | prose: a function named by its variable accepted | `test_what_the_text_does_not_decide_is_residue[Data: x(x)=2x.-prose-head]` |
| M94 | prose integral: the head read without `dx` | `test_near_misses_of_a_head_give_no_atom` |
| M95 | prose integral: a bound with a letter accepted | `test_what_the_text_does_not_decide_is_residue[Data: \u222b_{a}^{4} (2x) dx.-prose-bound]` |
| M96 | prose: a bracket value read as a prose expression | `test_a_bracket_value_is_a_structure_not_a_prose_expression` |
| M97 | prose: a formula value read as a prose expression | `test_a_formula_value_is_an_fN_formula_not_a_prose_expression` |
| M98 | prose: a head inside an earlier expression read again | `test_a_head_inside_an_expression_is_not_read_again` |
| M99 | prose: heads inside `$...$` spans read | `test_heads_inside_math_spans_are_not_prose` |
| M100 | prose: `2p(x)=` (a letter or digit before the name) read as a head | `test_near_misses_of_a_head_give_no_atom` |
| M101 | prose: `x==3` read as a value head | `test_near_misses_of_a_head_give_no_atom` |
| M102 | prose: `e` references not resolved | `test_what_the_text_does_not_decide_is_residue` (its first case, `p(x)=2x - 7 dollars`) |
| M103 | prose: spans not verified | `test_a_prose_span_passes_verify_span_and_a_broken_print_is_residue` |
| M104 | prose: the head's name and variable swapped | `test_a_function_head_reads_the_body_with_every_binary_minus_signed` |
| M105 | prose: integral bounds swapped | `test_a_definite_integral_reads_its_integrand_variable_and_bounds` |

The calculus ops and the compiler's prose declaration (`ignored/spec03/w-read/tools/mutate_calculus.py`, tests
`test_calculus_ops.py`): **19 of 19 killed** (`ignored/spec03/w-read/evidence/mutate_calculus.md`). C14 (a parity
generator that writes one expression under many frames) survived the first run: `diversity_bar` counts questions
against the generator's own distribution, so it cannot see it. `test_the_parity_inputs_vary_the_expression_not_only_the_frame`
now counts the distinct prose expressions, and kills it.

## W-READ2: the reader-gap lanes 44.6, 45.4, 49.1, 49.6, 52.2 (2026-11-06)

Goal: five rounded-closure lanes that W-RC41, W-RC46 and W-RC50 left `none`
with the reason "reader gap": their object is prose that `eN` did not read
(`x²+(−4)x+(3)`, `f(t)=−3t+(4) on [0,1]`, `z=−4+3i`, `a_n=(3n+4)/(2n+2)`).

### Rules added, and why each is a declaration or a text rule

| rule | kind | reads | why not the other kind |
|---|---|---|---|
| `imaginary=yes` | declaration | `i` as `sympy.I` in `mN` and `eN` parses; a prose value `z=a±bi` stops being `prose-letter` | 26.19 writes `sum of 55 + 40i over i = 0, 1, …` with i an index; a text rule would also change the admitted lanes 11.18 and 21.14 |
| `prose=sequence` | declaration | a head `a_n=e` (one-letter name, one-letter index; the index is the variable) | 36.10 writes `a_n=n/(n+1), c=3/6` and admits `c` as `e1`; a text rule makes it `e2`. 18 stages write the head; 10 have record lanes |
| `prose=bare` | declaration | a bare expression from its first letter written with a power (`x²`, `x^2`), no letter, digit, `\`, `^`, `_` or `(` before it | 141 stages write a letter power in prose, 59 of them with record lanes |
| a function's domain `on [a,b]` | text rule | a function head's run that ends in ` on [a,b]` is the expression and its `domain`, only when both ends read as closed expressions with no letter | it reads only runs that were `prose-word` residue: R3 below. `on [a,4]` or text after `]` stays as it was |

### Gate, before and after (W-READ2 R3)

`ignored/spec03/w-read2/tools/r3.py` fingerprints, per draw and per
declaration set any lane of its stage states, the sha256 of (question, math,
numbers, letters, structures, formulas, declared) AND of the `eN` list (ref,
head, name, variable, text, offsets, print or residue construct, bounds), in
the base tree (d8278a3) and the W-READ2 tree; `tools/r3_compare.py` compares
them. 1,250 real stages, 524,000 draws, 566,000 base fingerprints and 567,600
W-READ2 fingerprints (the four new declaration sets add 1,600):

| outcome | fingerprints |
|---|---:|
| same | 563,600 |
| m/n/v/d/f moved | 0 |
| `eN` residue -> read (domain rule): 45.4, 72.16, 72.20, 77.10, 77.12, 80.5 | 2,400 |
| new declaration sets (44.6, 49.1, 49.6, 52.2) | 1,600 |
| any other `eN` diff | 0 |

None of the six domain-rule stages has a record coverage row
(`r3/compare.md`: "Diffs in a lane the base admits: none").

### Mutation log (W-READ2)

`mutate_transcribe.py` runs `test_transcribe.py`, `test_transcribe_prose.py` and `test_transcribe_opt_in.py`
against each mutation: **122 of 122 killed** (`ignored/spec03/w-read2/n3/transcribe_mutations.md`). M106-M122 are
new (M106-M109 `imaginary=yes`, M110-M113 `prose=sequence`, M114-M117 `prose=bare`, M118-M121 the domain rule, M122
the `prose=` key check in `lane_spec.parse_declare`); M05 and M58 changed their anchor only (`CONSTANTS` holds `"I"`).
