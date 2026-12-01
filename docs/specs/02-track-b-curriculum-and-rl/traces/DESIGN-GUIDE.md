# Tool-record design guide

Status: ACTIVE, version 3 (2026-10-06, W-701, Spec 03 T-701: rewritten around ops; first written 2026-09-29). Owner: the orchestrator of the tool-record work.

This guide is for anyone (person or agent) who designs the Python or Lean
tool records of a stage. Read it before you start a stage, and read it again
before you report one done.

- `STYLE.md` (v3.0) is the contract. It holds the rules and their lint
  numbers. This guide does not restate a rule; it names the rule and shows it
  applied.
- Since Spec 03 a record's program is written by an **op**, not by hand
  (§2). Each negative example in §5 carries one tag: **impossible by
  construction**, with the mechanism that refuses it, or **still possible**,
  with what lets it back in.
- This guide holds the conventions that keep stages consistent with each
  other, a design procedure, and worked examples: **positive** (do this) and
  **negative** (a real mistake we made or found, and its fix).
- **Grow the negative list.** When a review, a lint run or a hand read finds
  a mistake, add an `N-` entry in §5 in the same change as the fix: the date,
  where it was found, the bad record or program, the rule it breaks, the fix,
  and whether a lint rule now catches it or only a hand read does, and its
  tag (§5). Never delete or renumber an entry. When the fix ships, add the
  commit to the entry, and move its tag when a mechanism now refuses it.

Every example below is a real admitted record. The question and program bytes
come from the admission pools of 2026-09-29 (unless an entry names a later
pool), and every Python `<tool_response>` is the real stdout of the program
(`PYTHONHASHSEED=0`, as admission runs it). Nothing is typed by hand. An op
lane may now write another program at the same seed: §4 says, per positive
example, what today's pool (`data/tool_pool/spec03_b2-84`, Spec 03 T-609)
holds. On 2026-09-30 (Spec 03 R-10) the tool phrase left
every question ("Solve it in Python." and the rest): the examples show the
bare question, which is what admission now writes. A negative entry that is
about the phrase keeps its text as history.

## 1. The record shape

### 1.1 The ruling (the maintainer, 2026-09-29)

A tool record is the question, one tool call in the Qwen3-Coder XML-parameter
notation, and the tool's response. The model writes all of it, the response
included: **the response is the model's guess of what the tool prints.**
There is no `\boxed{}` in a tool record; the response takes the place of the
answer, and the answer weight applies to it.

```
<question>
<tool_call>
<function=python>
<parameter=code>
<program, raw, one statement per line>
</parameter>
</function>
</tool_call>
<tool_response>
<the exact stdout of the program, final newline removed>
</tool_response><|endoftext|>
```

- `<think>`, `</think>`, `<tool_call>`, `</tool_call>` are added tokens in
  the industry notation. `<function=…>`, `<parameter=…>`, `<tool_response>`
  follow the Qwen3-Coder chat template (fetched 2026-09-29).
- **No thinking in a tool record.** A record that thinks and then calls a
  tool thinks BEFORE the call. That form comes later, from a few hundred
  curated SFT traces (root CLAUDE.md, "Record tokens and thinking").
- **No step tokens, no `<|S|>`, no `<|A|>`, no `\boxed{}`.** Those belong to
  the DSL channel (step tokens and `<|S|>` only in from-scratch DSL training).
- **No JSON.** Qwen3 writes `{"name": …, "arguments": {"code": "…"}}`, which
  escapes every newline and quote of the program (+36% tokens for Python,
  and the model would learn code as one escaped string). The XML-parameter
  form keeps the code raw, as SmolLM2 saw code in pretraining. Measured over
  3,000 Python and 3,000 Lean bodies: +19 tokens per record, fixed.

### 1.2 What the response must be

The response is a training target, so it must be a function of the program
that a reader can compute. Two consequences:

- **Canonical print.** A set or dict whose order comes from hashing is not
  predictable: `{'a','b','d','e'} | {'c','d'}` prints
  `{'d', 'c', 'a', 'e', 'b'}` at `PYTHONHASHSEED=0` and another order at 1.
  Small integer sets are stable across seeds but still follow CPython's table
  layout (`{0, 9, 3, 6}`). Print collections sorted (`sorted(...)`) or through
  sympy, whose `FiniteSet` prints sorted (`{3, 7}`). See N-1, N-2, N-3.
- **The response is the print, not the DSL answer.** `6.12.2` prints `{3, 7}`
  where the DSL answer is `7, 3`: the response is `{3, 7}`. The program must
  still answer the DSL question (STYLE L85: its stdout, read by the lane's
  `read:` line, equals the DSL answer), but the text the model learns to
  predict is the stdout. This removes the boxed-notation question for tool
  records.

### 1.3 The Lean response (ruling R-1, 2026-09-30)

A Lean record's `<tool_response>` is the kernel's real output for the body,
checked alone as `Main.lean` (`lean_batch.lean_response`; `check_alone` is
the reference runtime, and the batch output equals it). A proof that checks
cleanly prints nothing, so the response is empty:
`<tool_response>\n\n</tool_response>`. A body that prints a warning keeps
the warning, word for word, as its response: admission never writes a string
the kernel did not print.

The answer weight sits on the value inside the theorem statement
(`core.record_format.lean_answer_marks`, one rule per statement kind):
`value_hole` (the first occurrence of each hole the builder placed),
`value_diff` and `pattern_diff` (the holes, and the parting point with each
other outcome of the lane), `verdict_diff` (the parting point with each other
outcome, verdict or valued with its holes open), `claim_statement_hole` (a
claim's computed values in its statement, Spec 03 F-1) and
`claim_proof_hole` (computed values in proof slots; no op uses it since F-1,
N-129). The parting point of two
outcomes is ONE character: the first non-whitespace character of the line at
or after the end of the two lines' common prefix (STYLE §5.3). A kind with
nothing to weigh (`claim_restated`; `verdict_unpaired`, a verdict lane with no
other outcome) trains at weight 1 and is counted, never guessed. Every SmolLM2
token that overlaps a span is weighed, also one that takes in a bracket
beside the value (`)}`, ` ((`; S3-LQ). A Python response is different: its
span is the whole response, so a token across its edge is refused. The Lean
examples below show the call only.

### 1.4 Implementation status

Checked against the tree at `5186f22` (2026-10-06).

Python: built (Spec 03 T-201 to T-209). Admission stores the stdout in each
row as `response`; the SmolLM2 pool renders the §1.1 shape with
`RecordFormat.render_tool`, and the answer mask covers the response content
(`last_response_span`). The weight of that span is ruling R-7 (maintainer
2026-09-30): the DSL answer weight (`trainer.tool_answer_weight:
${.answer_weight}` in `configs/trainer/seed_bf16.yaml`). Until R-7 it was
1.0 (Spec 02 C-08).
Lean (R-1): built. Admission stores `response` (the kernel output, refused
unless empty: `lean_response_not_empty`) and `answer_spans`/`answer_rule`;
the pool masks the span tokens (`token_answer_mask_spans`); the scorer
kernel-checks generated programs on the 3070 (`tool_eval.LeanChecker`).
Canonical print: the op printer writes it for every op lane (§2.2), and L98
checks every Python lane in the lint (admission does not run it). N-1 to
N-3 are fixed (Spec 03 T-232, T-233; 16.1, 16.8 and 16.10 landed with T-603).
The whole pool is rebuilt in this shape: `data/tool_pool/spec03_b2-84`
(T-609: 164,191 rows, Python 109,566, Lean 54,625).

## 2. Ops, and the design procedure for one stage

Spec 03 (maintainer ruling 2026-09-29) replaced hand-written programs with an op
layer. A lane names what to compute; the op table writes the program or the
Lean statement and proof. This section says what an op is, what it
guarantees, what it does not, how a lane uses it, and where raw template
lanes remain. Counts are measured at `5186f22` (2026-10-06).

### 2.1 What an op is

An op is one typed entry of the op registry.

- **A Python op** (`src/olympiad_data/tool_records/ops/registry.py`, `Op`,
  `@register`) has a name, typed parameters (`Expr`, `Eq`, `Symbol`, `Int`,
  `Rational`, `Structure`, `Formula`, ...), a result type, one or more
  **emitters** (each one honest program shape: it returns statements and a
  result expression, and never prints), a `why` line that names the
  question words that ask for it, a `parity` generator of seeded questions
  and a `reference` oracle. `@register` refuses an op whose `why` misses one
  of its `words`. 142 ops: algebra 22, arith 35, counting 20, discrete 6,
  equations 19, numtheory 40; 18 have one emitter, 58 two, 61 three, 5 four.
- **A Lean op** (`ops/lean.py` `LEAN_OPS`, with the area modules
  `lean_geometry.py`, `lean_analysis.py`, `lean_analysis_verdict.py`,
  `lean_proof.py`, `lean_counting.py`, `lean_numtheory.py`) has a kind
  (`value`, `claim` or `verdict`), a statement builder (`value_eq`,
  `is_least`, `verdict`, `claim`, ...) and a named proof recipe. 322 ops: 235
  value, 25 claim, 62 verdict.
- **The transcriber** (`ops/transcribe.py`) reads the question into typed
  atoms: math spans `m1..`, numbers `n1..`, letters `v1..`, structures
  `d1..`, formulas `f1..`. The question is the only source of data. A span
  it cannot decide is residue with a named construct
  (`docs/specs/03-tool-program-compiler/transcriber-residue.md`), never a
  guess.
- **The printer** (`ops/printer.py`) prints the result by its type; the
  compiler applies it, never the emitter.

The op table with its question words and program shapes:
`docs/specs/03-tool-program-compiler/op-table.md` (Python) and
`lean-recipes.md` (Lean).

### 2.2 What an op guarantees

Each row is a check that refuses the mistake, not a habit of today's code.
"Construction" means the op path cannot write it; "admission" a reject code
on every draw; "lint" a rule a migrated band must pass with 0 violations;
"test" a test over every op's parity inputs.

| guarantee | mechanism | kind | closes |
|---|---|---|---|
| every value is the question's | an op line holds references only (`lane_spec.parse_op_line` refuses a literal, L99); a sympy symbol is a question letter or a declared one (`ungrounded_name`); every question structure and formula is referenced (`ungrounded_structure`, `ungrounded_formula`); a dropped question number is refused (L30, reject `ungrounded`) | construction, admission | N-6, N-58, N-64 |
| straight-line code, read-once names, one print | `compile.statement_problems`: assignments to names only, no name bound twice, a name bound once is read twice, one declared search loop at most (`emitter_statement`); only the compiler prints (`emitter_prints`) | construction | N-7, N-12, N-13 |
| canonical print | the printer: a set of names through `sorted`, a set of numbers or tuples through `sympy.FiniteSet`, a dict in sorted key order, two Decimals as `print(a, b)`; a result that prints `.args` is refused (`printer_error`) | construction | N-1, N-2, N-3, N-27, N-114 |
| no arithmetic on a no-op literal; one literal per negative number | `compile.assemble`: `noop_steps.fold`, then `printer.fold_literal_signs` | construction | N-45, N-94, N-117 |
| the response is the DSL answer, in its form | admission runs every draw: `answer_mismatch`, `answer_form_mismatch` (L85, L95), the typed readers of `comparator.py` (`decimal` scale, `power` kept unevaluated) | admission | N-4, N-43, N-46, N-47, N-53, N-60, N-63, N-67, N-68, N-69, N-104 |
| every emitter of an op agrees with its reference | `tests/tool_records/ops/test_parity.py` (gate at `OPS_PARITY_N=1000`), with `registry.program_problems` (no `.args`, no double sign) | test | N-38, N-57, N-98, C-1, C-2 |
| an op that cannot serve a draw says so | `no_emitter`, `unreadable_span`, `unresolved_reference`, `op_arg_type`; L99 fails the lane until an `exclude:` predicate drops the draw | construction, lint | N-48, N-50, N-86, N-157 |
| a Lean response is empty | `lean_response_not_empty`; L50 | admission | N-15, N-15b, N-111, N-119, N-137, N-138 |
| a Lean outcome is decided by the question | verdict ops refuse a guess that names another outcome (`verdict_disagrees`) or an undescribed instance (`verdict_undecided`); a verdict op's other outcomes are the lane's (`verdict_outcomes`); a claim op computes its value (`value_disagrees`) | construction | N-120, N-130 |
| a Lean answer weight sits on the deciding token | `record_format.lean_answer_marks` (one parting character), `token_answer_mask_spans` (every overlapping token) | construction | N-89, N-90, N-145 |
| the record shape | `RecordFormat.render_tool` writes the Spec 03 §3.1 shape from the row's fields | construction | N-17, N-18 |

### 2.3 What an op does not guarantee

The op layer checks programs and statements against the question. It cannot
check the question, the choice of op, or a program that is right but not
what a strong user writes. These classes stay **still possible**, and §5
names the route for each negative:

1. **The question.** A hidden choice, a slug, a missing operation word, a
   reject label the question never states, a degenerate instance family
   (N-8, N-14, N-21, N-51, N-92, N-97, N-115, N-121, N-131, N-132). A tool
   lane cannot repair a question: file it (step 2 below).
2. **The choice of op and references.** An op line may name an op that does
   another operation, or read a number by its position (N-9, N-33, N-36,
   N-40, N-79, N-82, N-107). Registration checks an op's own `why` words,
   never the lane's question.
3. **A right value by a poor route.** A no-op call, a hand closed form, a
   dead branch, a constant in emitter text, a bound numeral, an extra
   `sorted` (N-5, N-10, N-11, N-20, N-28, N-100, N-103). Parity compares
   values, not routes; `scripts/trace_design/check_programs.py` finds the
   no-op class but is no gate.
4. **The lane's typing.** A `read:` line that translates the answer's words,
   evaluates its form away, or rebuilds a raw print (N-42, N-61, N-62, N-80,
   N-101, N-102).
5. **Lean text the kernel accepts.** Sign forms, parked `have`s, double
   negation, a closed form for a count (N-22 to N-26, N-118, N-129).
6. **Process.** Mistakes in tests, harnesses and compares (N-54 to N-56,
   N-59, N-65, N-73, N-75 to N-77, N-84, N-85, N-88, N-93, N-99, N-106,
   ...). No check sees these; the entries are the defence.

### 2.4 How a lane uses an op

A lane block names the op over the question's references (STYLE §8.5):

````text
```lane
stage: 2.3
lane: multiplication_1_2_digit
tool: python
type: int
degenerate: any(x == 1 for x in n)
op: evaluate(m1)
```
````

````text
```lane
stage: 14.3
lane: injective_collapse
tool: lean
kind: value
type: rational
hole-type: ℝ
declare: functions=f
op: search('is one-to-one and', q) => injective_collapse(m2)
op: injective_collapse(m1)
```
````

- Several `op:` lines select by the question (the `bind:` predicate
  language, never the answer); the last line may have no predicate.
- Read the object from its span (`mN`), not from the n-th number of the
  prose (N-36, N-40, N-107). Name the unknown by its own span, not its
  letter index (N-79).
- `declare:` states a reading the text does not decide (`functions=`,
  `euler=`, `divisor_product=`, `pairs=`, `letters=`, `golden=`); never let
  an op guess it (N-157).
- `type:` and `read:` parse the DSL answer's notation; they never translate
  its words (N-101), compute its value (N-62) or rebuild a raw print (N-80).
  A Lean op lane keeps `kind:`, `type:` and `hole-type:`, equal to the op's
  (`op_typing_mismatch`).
- The draw key picks one emitter per draw (STYLE §8.4.3 rule); every
  variant is linted and run on every admitted draw (L84, L85, L98).

### 2.5 Where raw lanes remain

A raw template lane (STYLE §8.4.2-§8.4.5) is the escape hatch. At
`5186f22`:

- **Python:** 39 lane keys in 25 blocks, all in the L100 ledger
  `docs/specs/03-tool-program-compiler/raw-lanes.tsv` (band 6: 12, band 8:
  5, band 15: 13, band 16: 3, band 20: 5, band 31: 1), each with `why-raw:`
  naming the missing op or the question defect. A new raw Python lane fails
  L100; a raw lane without `why-raw:` in a file headed `Op lanes: migrated`
  is refused (`raw_lane_unexplained`). 838 Python lane keys are op lanes.
- **Lean:** 37 lane keys: 36 `beside` lanes (design exemplars, never
  admitted) and 15.8 `tree_colorings` (accepted debt, maintainer 2026-10-05: a
  statement over every tree needs an induction Mathlib lacks). L100 and
  `why-raw:` do not cover Lean lanes. 387 Lean lane keys are op lanes.

A raw lane gets none of the construction rows of §2.2. It keeps the lint
(L23, L28, L30, L32, L95, L98, ...) and admission's checks, which is why
some §5 tags name a lint rule for raw lanes beside the op mechanism.

### 2.6 The procedure for one stage

Stage building resumed 2026-10-06 (Spec 03 T-703), op lanes only. The steps keep their numbers,
so §5 cites them as "§2 step N".

1. **Survey.** Draw every generator of the stage, seeds 1-400 at difficulty
   1.0 (`tool_records.draw.Drawer`, the training path). List every lane, its
   question templates, its answer formats and counts.
2. **Check the question against the pretraining contract** (root CLAUDE.md)
   before any op. Does it state the data? The procedure? Everything the
   answer holds? Does any draw depend on a choice the question does not
   state? Is the answer guessable from the wording? A defect here is a
   generator defect: file it in the repair queue
   (`.agents/notes/proposed/bug-fix/2026-09-26-deferred-stage-repair-queue.md`),
   never fix the generator (run-first; R1), and make the lane `none` or ask
   for a sibling. Neither a tool lane nor an op can repair a question
   (§2.3 class 1). See N-14, N-15.
3. **Pick the tool.** Python in bands 0-8 and for number theory and counting
   anywhere; Lean in bands 9-30; from band 31 a Lean-statability probe decides
   per generator (Spec 02 C-10, maintainer 2026-09-29). The family file states the
   tool per lane (STYLE §6.1); a dual lane's question ends with `Use Python.`
   or `Use Lean.` (T-012).
4. **Pick the op.** Find the op whose `why` names the operation the
   question's words ask for (`op-table.md`, the registry). Write the `op:`
   line over the question's spans (§2.4). If no op fits, add one: emitters
   for every honest program shape, a printer type, a `parity` generator
   inside the real lanes' range (N-55), a `reference` computed by another
   route (N-54, N-73), the `why` words, and a test that fails when a guard
   is removed (N-65, N-77). Only when no op can fit does the lane stay raw,
   with `why-raw:`.
   - The program checks the definition, not the stage's hand method (STYLE §4).
   - Each call does work the question asks for (N-5 to N-11, N-28, N-81).
   - The response is the print, and the print is what the question asks for
     (§1.2, N-42, N-61).
   - In a raw lane nothing writes these for you; they are the pre-op rules of
     this step, unchanged: the program is straight-line, with no `for`,
     `while`, `if`, `def`, `lambda` (L23); a name read once is written where
     it is used (L28); every literal comes from the question through a slot
     (`#k ##k @k %k &k ~k`) and nothing is parked (L30, L97); one `print`, and
     its text is the response (§1.2). An op lane gets them from the compiler
     and the printer (§2.2); a new emitter must still meet them, since
     `compile.statement_problems` allows the one declared loop form only.
5. **Variants and shapes.** The program may be non-unique. An op's emitters
   are the program variants, and the draw key picks one per draw; a raw lane
   gives honest alternatives with `alt=1|2|3` (STYLE §8.4.3). Across the corpus every useful API call
   needs 3 or more shapes (maintainer 2026-09-29); count shapes over the emitters
   (`scripts/trace_design/api_coverage.py`), never rows.
6. **Lean.** A Lean op's statement holds the computed value (Spec 02 C-11);
   the proof uses every hypothesis it states, so the response is empty
   (R-1, N-137); stay under the kernel budget (L52, N-124); keep lines short
   enough to learn (N-19).
7. **Build and check.** Lane blocks in the family file; records rendered
   with `scripts/trace_design/make_record.py`, never hand-copied; lint with
   Lean on the 3070 (`SUMMARY PASS`, 0 violations); admission over seeds
   1-400; for a migration, the Spec 03 §3.8 compare against the baseline;
   hand-read 5 admitted records per lane in the trained form; rerun bands
   2-6 for regressions.
8. **Report** the gate ledger, every deviation, and what you did not verify.

## 3. Conventions

| topic | convention | where |
|---|---|---|
| programs | an `op:` line over the question's references; a raw template only with `why-raw:` | STYLE §8.5, §2 here |
| Python libraries | `sympy`, `math`, `itertools`, `fractions`, `decimal` (R-9) | STYLE §4.2 |
| equations | `sympy.solve(sympy.Eq(lhs, rhs), x)`; `linsolve` is its own API piece | root CLAUDE.md |
| verdict answers | a yes/no verdict of 35.3 and 35.11 prints the bool, and the lane's `read:` lines map the DSL labels (maintainer 2026-10-05); other verdicts print the DSL label (`'no'`, `'has a solution'`); the other yes/no label lanes are not ruled | STYLE §4.4 |
| decimal answers | print the `Decimal` numeral at the DSL's scale; type `decimal` | STYLE §4.3, R-9 |
| names as data | a name in a set, map or edge list is a Python `str` | STYLE v2.6 §8.4.2 (R-4) |
| formulas | `fN` (an op) or `~k` (a raw lane) fills a formula; `->` prints as `<=` over 0/1 | STYLE v2.7 (R-3) |
| collections in the print | the op printer orders them (sorted, or a sympy set) | §1.2, §2.2 |
| `read:` lines | parse the DSL answer's notation; never translate its words, compute its value or rebuild a raw print | STYLE §8.5; N-62, N-80, N-101 |
| a question defect | file it; lane `none` or a sibling request | §2 step 2 |

## 4. Positive examples

### P-1. A verdict by the definition (8.1 `converse_residue`, seed 173)

```
Test the converse question: does residue 7 occur as $x^2$ mod 8?
<tool_call>
<function=python>
<parameter=code>
print('yes' if any((x ** 2 - 7) % 8 == 0 for x in range(8)) else 'no')
</parameter>
</function>
</tool_call>
<tool_response>
no
</tool_response><|endoftext|>
```

Why it is good: the program is the definition of "7 is a square mod 8",
checked over every residue. It prints the label the question asks for. No
number is parked: 7 and 8 come from the question.

Today (v3): 8.1 is an op lane, and at this seed the draw key picks another
emitter of the same op. In the T-609 pool (`data/tool_pool/spec03_b2-84`) the body is
`print('yes' if sympy.is_quad_residue(7, 8) else 'no')` and the response is
still `no`. Both programs are emitters of one op, and parity holds them to
one reference. The block above is the 2026-09-29 record, kept byte for byte
(`tests/core/test_tool_record_shape.py` reads it).

### P-2. A sympy set prints sorted (6.12.2 `absval_eq`, seed 397)

```
Find all solutions to $|x − 5| = 2$?
<tool_call>
<function=python>
<parameter=code>
import sympy
x = sympy.symbols('x')
print(sympy.Eq(abs(x - 5), 2).as_set())
</parameter>
</function>
</tool_call>
<tool_response>
{3, 7}
</tool_response><|endoftext|>
```

Why it is good: `as_set` returns a `FiniteSet`, which prints sorted, so the
response is predictable. The response is the print (`{3, 7}`), not the DSL
answer (`7, 3`).

Today (v3): in the T-609 pool (`data/tool_pool/spec03_b2-84`) the op writes
`print(sympy.solveset(sympy.Eq(sympy.Abs(x - 5), 2), x, sympy.S.Reals))`, and
the response is the same `{3, 7}`. The block above is the 2026-09-29 record,
kept byte for byte (`tests/core/test_tool_record_shape.py` reads it).

### P-3. The call does the step the question asks for (6.10.1 `change_of_base`, seed 5)

```
Simplify change-of-base $\frac{\log_{3}3125}{\log_{3}5}$
<tool_call>
<function=python>
<parameter=code>
import sympy
print(sympy.simplify(sympy.log(3125, 3) / sympy.log(5, 3)))
</parameter>
</function>
</tool_call>
<tool_response>
5
</tool_response><|endoftext|>
```

Why it is good: the question says "simplify", and `simplify` is the call that
does it. Compare N-4, the same lane before the fix.

### P-4. A definition over a map (35.3 `finite_maps`, seed 334)

```
Is f a total map dom→cod? Use the stated carrier: dom=[b,d,e], cod=[0,1,2], f=(b↦0,d↦0,e↦1).
<tool_call>
<function=python>
<parameter=code>
f = {'b': 0, 'd': 0, 'e': 1}
print('total_map' if set(f) == {'b', 'd', 'e'} and all(f[x] in {0, 1, 2} for x in f) else 'not_total_map')
</parameter>
</function>
</tool_call>
<tool_response>
total_map
</tool_response><|endoftext|>
```

Why it is good: "total map" is two conditions (the keys are the domain, every
value is in the codomain) and the program states exactly those. The three
structures come from the question through `&k`. The sets are only compared,
never printed, so their order does not matter.

Today (v3): The maintainer ruled on 2026-10-05 that 35.3 prints the bool (STYLE §4.4).
In the T-609 pool (`data/tool_pool/spec03_b2-84`) the body is
`print(set(f) == {'b', 'd', 'e'} and all(f[x] in {0, 1, 2} for x in f))` and
the response is `True`; the lane's `read:` lines map `total_map` to it. The
point of the example holds: the program states the two conditions and
nothing else.

### P-5. Lean uses the hypothesis the question names (14.3 `injective_collapse`, seed 382)

```
Use injectivity to solve $f(-x-5)=f(2x-1)$.
<tool_call>
<function=lean>
<parameter=code>
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : Function.Injective f) (x : ℝ) (h2 : f (-x - 5) = f (2 * x - 1)) : x = -4 / 3 := by
  have h3 := h1 h2
  linarith
</parameter>
</function>
</tool_call>
```

(Response: empty, §1.3; the same body and an empty response in the T-609 pool (`data/tool_pool/spec03_b2-84`).) Why it is good: the proof is the method, stated once:
injectivity turns `f a = f b` into `a = b`, then `linarith` solves a linear
equation. The statement holds the computed value `-4 / 3`.

### P-6. Lean certifies a least element (25.16 `least_composite_witness`, seed 396)

```
What is the smallest natural n such that $n^2+43n+1,193$ is not prime?
<tool_call>
<function=lean>
<parameter=code>
import Mathlib
theorem t : IsLeast {n : ℕ | ¬ Nat.Prime (n ^ 2 + 43 * n + 1193)} 3 := by
  constructor
  · norm_num
  · intro n h1
    by_contra h2
    rw [not_le] at h2
    interval_cases n
    all_goals exact absurd h1 (by norm_num)
</parameter>
</function>
</tool_call>
```

(Response: empty, §1.3; the same body and an empty response in the T-609 pool (`data/tool_pool/spec03_b2-84`).) Why it is good: `IsLeast` is the definition of
"smallest"; both halves are proved (3 is in the set, nothing below 3 is).

## 5. Negative examples

Each entry: what went wrong, the rule, the fix, where it was found, and what
catches it now.

**Tags (v3, 2026-10-06).** Every entry carries exactly one tag line, checked
against the tree at `5186f22`. The tag says whether an **op lane** can still
ship the mistake; the entry text says what happened at the time.

- **Tag: impossible by construction.** A named check refuses the mistake for
  every op lane. The kind says where: **op path** (the compiler, the
  registry, the printer, the transcriber or the record renderer cannot write
  it), **admission** (a reject code on every draw), **lint** (a rule a band
  must pass with 0 violations before it ships), or **test** (a test over
  every op's parity inputs). The tag names the mechanism. Where a raw lane
  (§2.5) is not covered by it, the tag says so.
- **Tag: still possible.** An op-lane author can still ship it. The tag names
  what lets it back in: a new emitter, a lane's `op:`, `read:` or `type:`
  line, a question (generator) defect, a raw lane, a Lean recipe, or a
  process step that no check sees (§2.3).

Tally: 162 entries (N-1 to N-158, N-15b, C-1 to C-3).
Impossible by construction: 64 (op path 28, admission
22, lint 4, test 10). Still possible: 98. A tag moves to "impossible" only in the change
that adds the check, with the check named.

### N-1. A set of strings printed raw (35.1 `set_operations`, seed 166)

**Tag: impossible by construction** (op path). Mechanism: `ops/printer.py` prints a set of names through `sorted(...)`, so no op lane prints a `str` set; a raw lane is held by L98 (a second hash seed and sorted set displays on every filled draw; lint only, admission does not run it).

```
... Data: L=[a,b,d,e], R=[c,d].
<tool_call>
<function=python>
<parameter=code>
L = {'a', 'b', 'd', 'e'}
R = {'c', 'd'}
print((L | R, L & R, L - R))
</parameter>
</function>
</tool_call>
<tool_response>
({'d', 'c', 'a', 'e', 'b'}, {'d'}, {'e', 'a', 'b'})
</tool_response>
```

- Wrong: the order of a `str` set comes from the hash seed. The response
  above is the output at `PYTHONHASHSEED=0`; at 1 it is
  `({'d', 'a', 'b', 'c', 'e'}, ...)`. No reader can predict it.
- Rule: §1.2 canonical print.
- Fix: `print((sorted(L | R), sorted(L & R), sorted(L - R)))`, and the
  `read:` line reads lists (`=> ([$0], [$1], [$2])`). Made in Spec 03 T-233
  (2026-09-30, S3-P1; `git log --grep T-233`), records re-rendered with
  `make_record.py`.
- Found: 2026-09-29, orchestrator, by running 6,000 admitted bodies under
  hash seeds 0 and 1 (79 bodies differ, all in 35.1 and 35.11). Lane
  committed in 0c366ca. Reproduced in the sandbox by
  `scripts/trace_design/hash_scan.py` (Spec 03 T-103): 79 differ, 86 of the
  printed `str` set displays unsorted, all 35.1.
- Caught by: L98 (the second hash seed, and sorted set displays; STYLE §10),
  on each record and on every filled draw.

### N-2. A dict built by iterating a set (35.11 `graph_basics`, seed 188)

**Tag: impossible by construction** (op path). Mechanism: `ops/printer.py` builds a dict in sorted key order; L98 also judges the keys of a printed dict display on raw lanes.

```
print(({v: sum(v in e for e in E) for v in V}, ...))
```
prints `({'d': 1, 'c': 1, 'a': 0}, 'false')`.

- Wrong: a dict keeps insertion order, and the insertion order is the
  iteration order of the set `V`, which comes from the hash seed. The keys
  print unsorted even when two seeds happen to agree (38 of 38 dict
  displays in the 6,000-body scan).
- Fix: `{v: ... for v in sorted(V)}`. Made in Spec 03 T-233 (2026-09-30,
  S3-P1; `git log --grep T-233`), records re-rendered.
- Also wrong in this body: the edge variable `e` shadows the vertex `'e'`
  (fixed to `uv` in 0c366ca; see N-16).
- Found: as N-1. Caught by: L98, which also judges the keys of a printed
  dict display.

### N-3. An integer set in table order (8.5 `linear_factor_constraint`, seed 287; 16.10 `linear_congruence_many`, seed 389)

**Tag: impossible by construction** (op path). Mechanism: `ops/printer.py` prints a set of numbers or tuples through `sympy.FiniteSet`; L98 holds raw lanes to sorted displays.

```
Lift the reduced residue class from $12\mid 4(n-6)$.
<tool_call>
<function=python>
<parameter=code>
print({n for n in range(12) if 4 * (n - 6) % 12 == 0})
</parameter>
</function>
</tool_call>
<tool_response>
{0, 9, 3, 6}
</tool_response>
```

- Wrong: stable across hash seeds, but the order is CPython's table layout,
  not the math. 16.10 seed 389 prints `{33, 3, 9, 15, 21, 27}`; 16.1
  `square_obstruction` prints `{2, 10, 6, 14}`. 14 `int` set displays in
  the 6,000-body scan are out of order (8.5 `linear_factor_constraint` 5,
  16.1 `square_obstruction` 4, 8.5 `zero_boundary_constraint` 3, 16.10
  `linear_congruence_many` 1, 16.1 `legendre_lite_nonresidue` 1). The
  same class with tuples: 16.8 `factor_pair_bound` prints
  `{(6, 12), (3, 24), (2, 36), (1, 72), (8, 9), (4, 18)}` (11 of 12 in the
  scan; found by `hash_scan.py`, missed by the first hand count).
- Fix: `sorted(...)`, or `sympy.FiniteSet(*...)`. Made in Spec 03 T-233
  (2026-09-30, S3-P1; `git log --grep T-233`): 8.5 prints
  `sympy.FiniteSet(*(n for n in range(m) if ...))` (never empty, so never
  `EmptySet`); 16.10 (its Python lane is parked, uncommitted work in
  `theorem-families.md`; the fix lands with it in T-603) prints the list comprehension over `range(m)`, which is
  ascending by construction and prints `[]` for `inverse_blocked`, where
  `FiniteSet()` would print `EmptySet` and fail the read `no inverse =>
  set()`. Not fixed: 16.1 `square_obstruction`, 16.1
  `legendre_lite_nonresidue` and 16.8 `factor_pair_bound`, in the parked
  `band-16-23-number-theory/advanced-strategy.md` (Spec 03 T-603). L98
  fails them when that file is linted.
- Found: as N-1. Caught by: L98.
- Update (v3, 2026-10-06): T-603 landed the parked files on 2026-10-01
  (W-NT). At `5186f22` the lint passes every record of
  `advanced-strategy.md` (python 60/60, 0 violations), so 16.1, 16.8 and
  16.10 now print in order.

### N-4. The right value in another form (6.10.1 `change_of_base`, before the fix)

**Tag: impossible by construction** (admission). Mechanism: L95 `comparator.same_form` on every draw, op or raw: admission rejects the value-right, form-wrong print as `answer_form_mismatch`.

`print(sympy.log(3125, 3) / sympy.log(5, 3))` prints `log(3125)/log(5)` for
the answer `5`. The value is right and the form is not: the question said
"simplify". 40 of 40 draws were admitted before STYLE v2.5.

- Rule: L95 (the print transcribes the answer's form; `comparator.same_form`).
- Fix: P-3. Caught by: L95, admission reject `answer_form_mismatch`.

### N-5. A no-op call (B2 drafts #21-23, #18-20, #87-94 and others)

**Tag: still possible.** Back in by: an emitter that calls a normalizer on an object sympy already built in that form. The compiler folds only literal no-op steps (`noop_steps.fold` in `compile.assemble`); the no-op test of `scripts/trace_design/check_programs.py` runs only when someone calls it, so it is no gate. N-28, N-52 and N-81 are later cases.

`sympy.collect(...)`, `sympy.horner(...)`, `sympy.expand_log(...)` and similar
calls on an input that sympy's automatic evaluation had already put in the
final form. Replace the call by its first argument and the output is the
same: the call teaches nothing.

- Fix: a question where the call does the step the question names, or drop
  the call. Caught by: the design checker `check_drafts.py` (no-op test);
  not a lint rule yet.

### N-6. A parked answer (B2 `checksol` drafts #117-119)

**Tag: impossible by construction** (op path). Mechanism: an op line holds no literal (`lane_spec.parse_op_line` refuses one, L99) and every value an emitter gets is a transcriber atom of this question, so a number the question does not state cannot carry the answer; in a raw lane L30 and L32 make every number a question number or a template constant, and L29 refuses an answer literal.

`r1, r2 = (-3, 6)` and then a check of `r1` and `r2`: the program states the
roots the question asks for. A literal that is in the answer and not in the
question is a parked answer.

- Rule: L30 grounding. Caught by: the design checker `check_drafts.py`
  (parked-answer test). L30 should also refuse it; not tested on this draft.

### N-7. A dead literal binding (B2 `gcd_list` drafts #129-130)

**Tag: impossible by construction** (op path). Mechanism: `compile.statement_problems` refuses a name bound once and read fewer than twice, and an unpacked name never read (reject `emitter_statement`); L28 holds the family file's records.

`degree, factored_power = (3, 2)`, never read. A question number parked in a
name only makes the program look grounded.

- Caught by: the design checker `check_drafts.py` (dead literal binding).

### N-8. A question about the library, not the math (B2 `Interval` drafts #177-182)

**Tag: still possible.** Back in by: the question text is the generator's; a new sibling stage whose question asks for a library object (stage building resumes at T-703). No check reads a question for library words; review only.

"Write it as a sympy Interval and give its args"; an answer that is sympy's
repr `[((2, 2), 1), ...]`. A question must be a math question whose answer is
in math notation.

- Fix: host the call on a real question (an inequality whose answer is an
  interval) or drop it. Caught by: hand read only.

### N-9. A contrived API tour (6.17.1 `quadratic_features`, seed 25)

**Tag: still possible.** Back in by: a lane's `op:` line may name an op that does not do the operation the question names. `registry.register` checks that an op's `why` names its own question words, never that the lane's question uses them (N-82 is a measured case). Review only. The 6.17.1 y-intercept lane is fixed: the T-609 pool prints `(0, q.subs(x, 0))`.

```
Obtain the y-intercept of $q(x) = −11(x + 1,000)² + 10$?
<tool_call>
<function=python>
<parameter=code>
import sympy
x, y = sympy.symbols('x y')
print(sympy.nonlinsolve([x, y - (-11 * (x + 1000) ** 2 + 10)], [x, y]))
</parameter>
</function>
</tool_call>
<tool_response>
{(0, -10999990)}
</tool_response>
```

- Wrong: a y-intercept is `q(0)`. Solving a two-equation system for it is a
  tour of `nonlinsolve`, not the operation the question names. Same class:
  B2 `symmetrize` #156-158, `apart_list` #162-164.
- Fix: `print((0, q.subs(x, 0)))`; host `nonlinsolve` on a real system.
- Found: 2026-09-29, orchestrator sample read. Still in the y-intercept
  lanes of `band-06-algebra/function-behavior.md` (lines 290 and 294, not
  fixed). The vertex lane at line 270 solves `q' = 0` with `y = q`, which is
  a definition of the vertex, so it is not this defect.
- Caught by: hand read only.

### N-10. A hand-derived closed form behind a decorative object (B2 `Function` drafts #135-137)

**Tag: still possible.** Back in by: an emitter that computes a closed form by hand. Parity (`tests/tool_records/ops/test_parity.py`) compares printed values with the op's `reference`, not the route; only the op-table review sees it (N-34 is the same class).

The program writes `f(1)*n + 99*n*(n-1)/2` itself; `sympy.Function` only
names the symbol. The work is done by hand, so the call is decoration.

- Fix: `rsolve`, or drop. Caught by: hand read only.

### N-11. Contrived control flow (B2 `quo`/`rem` drafts #14-15)

**Tag: still possible.** Back in by: `compile.statement_problems` refuses an `if` statement, but a conditional expression in an emitter's result is legal (it is how a verdict label prints, STYLE §4.4), and a branch the question never reaches passes every check. Review only (N-35).

`quo(...) if rem(...) == 0 else None`: no program prints `None` for a case the
question guarantees. Caught by: hand read only.

### N-12. A statement loop (orchestrator, 35.11 review, 2026-09-29)

**Tag: impossible by construction** (op path). Mechanism: `compile.statement_problems` allows a loop only from an emitter that declares `Emitter(loop=True)`, in the one form of `compile.loop_problems` (STYLE §4.3), so the layout is the emitter's, not a free choice (reject `emitter_statement`); L23 refuses any loop in a raw lane.

A BFS for connectivity (`for _ in V: seen |= ...`). Loops have many correct
layouts (flag, break, for-else), so the target is not unique; and BFS is the
method, not the definition. The definition of connected is "every nonempty
proper vertex subset has an edge crossing it", which is straight-line.

- Rule: L23, STYLE §4. Caught by: L23.

**Overturned for op lanes by the maintainer, 2026-10-05 (35.11, W-SM).** A BFS is what a strong Python user writes for
connectivity, and the 2026-09-29 ruling lets the program be non-unique. The loop is legal when the op compiler
writes it: an op emitter declares `loop=True`, and the loop has the form of STYLE §4.3 "search-loop exception"
(`ops.compile.loop_problems`, L23). The two 35.11 emitters are BFS by levels and BFS over a list queue; the cut
definition is now the op's reference oracle. A template lane stays straight-line: there the layout (flag, break,
for-else) is the author's free choice, which is the noise N-12 names.

### N-13. Naming a value that is read once (orchestrator, 35.11 review, 2026-09-29)

**Tag: impossible by construction** (op path). Mechanism: `compile.statement_problems` refuses a name bound once and read once (reject `emitter_statement`); L28 holds the records.

Splitting a long print into `degrees = ...`, `cuts = ...`, `connected = ...`
to make it readable. Each name is read once, so each is a free choice of name
and line: target noise.

- Rule: L28. Caught by: L28.

### N-14. The answer depends on an order the question does not state (34.3, 38.3; D-40, D-41)

**Tag: still possible.** Back in by: a generator whose answer depends on a convention its question does not state. No detector exists for a hidden choice (root CLAUDE.md: same question with a different trace shape is not detected); the survey step (§2 step 2) is a hand read.

```
Does the table T define a group on the stated carrier? Here Z_3, T=[[0,1,2],[1,1,0],[2,0,1]].
answer: fails:assoc@(1,1,2)
```

- Wrong: the answer names the first failed axiom in the order closure,
  identity, inverse, associativity, and the least failing triple; the
  question states neither, and it asks one bit while the answer holds three
  fields. A program can only match by copying the generator's convention.
  34.3 reports the first mismatching row in the order PQ=00, 01, 10, 11, also
  unstated.
- Rule: root CLAUDE.md, THE PRETRAINING CONTRACT (hidden choice).
- Fix: a sibling or a repaired generator that states the order; until then
  the lane stays out of the pool (maintainer ruling pending).
- Caught by: the survey step (§2 step 2), by hand.

### N-15. A hypothesis the proof never uses (14.3 `bijective_inverse_lookup`, seed 390; D-39)

**Tag: impossible by construction** (admission). Mechanism: a Lean row whose kernel output is not empty is refused (`lean_response_not_empty`, `admission.py`), and L50 fails a record body that prints anything, so an unused-hypothesis warning cannot become a response.

```
Find the unique input mapped to 0 by the bijection f(0)=2, f(1)=0, f(2)=1.
<tool_call>
<function=lean>
<parameter=code>
import Mathlib
theorem t (f : ℕ → ℕ) (h1 : Set.BijOn f {0, 1, 2} {2, 0, 1}) (h2 : f 0 = 2) (h3 : f 1 = 0) (h4 : f 2 = 1) : {v ∈ ({0, 1, 2} : Set ℕ) | f v = 0} = {1} := by
  ext n
  constructor
  · rintro ⟨rfl | rfl | rfl, h5⟩ <;> simp_all
  · rintro rfl
    simp_all
</parameter>
</function>
</tool_call>
```

- Wrong: the question states the pair `f(1)=0`, so the answer is a lookup;
  `h1` is decoration. The defect is in the question (D-39), and the Lean
  record shows it.
- Fix: a question that asks for a value the table does not state, forced by
  bijectivity. Caught by: the kernel output since R-1. The response of this
  record is the unused-variable warning on `h1`, so a scan of admitted Lean
  responses for `is not explicitly referenced` lists every record with a
  decorative hypothesis (120 of 120 admitted `bijective_inverse_lookup`
  draws of seeds 1-400).
- Fixed (S3-LQ, 2026-10-01): the statement has no `Set.BijOn` hypothesis;
  the table facts carry the record and the stated domain must be the
  table's inputs. 120 of 120 draws admitted with an empty response.

### N-15b. A codomain hypothesis the proof never uses (14.3 `surjective_missing_preimage`, seed 9)

**Tag: impossible by construction** (admission). Mechanism: as N-15: `lean_response_not_empty` and L50 refuse the warning.

```
Use onto-ness for $f:\{0,1,2\}\to\{0,1,2\}$ with f(0)=2, f(2)=1 to find $f(1)$.
<tool_call>
<function=lean>
<parameter=code>
import Mathlib
theorem t (f : ℕ → ℕ) (h1 : Set.MapsTo f {0, 1, 2} {0, 1, 2}) (h2 : Set.SurjOn f {0, 1, 2} {0, 1, 2}) (h3 : f 0 = 2) (h4 : f 2 = 1) : f 1 = 0 := by
  obtain ⟨n, h5, h6⟩ := h2 (show (0 : ℕ) ∈ ({0, 1, 2} : Set ℕ) by simp)
  rcases h5 with rfl | rfl | rfl <;> simp_all
</parameter>
</function>
</tool_call>
<tool_response>
Main.lean:2:23: warning: Variable name `h1` is not explicitly referenced.

The binding can be removed (if unused) or named `_` (if used implicitly).

Note: This linter can be disabled with `set_option linter.unusedVariables false`
</tool_response>
```

- Wrong: `h1 : Set.MapsTo …` transcribes "f : {0,1,2} → {0,1,2}", but the
  proof uses only onto-ness, so the record's response is a linter warning
  (99 of 99 admitted draws of seeds 1-400). The model learns to state a
  hypothesis it does not use and to predict a warning about it.
- Fix: a proof that uses the codomain (the queried value lies in it), or a
  statement without it when the question's "onto" already fixes the codomain.
  Caught by: the kernel output (R-1).
- Fixed (S3-LQ, 2026-10-01): no `Set.MapsTo` hypothesis; the statement keeps
  `Set.SurjOn`, the property the question names. 99 of 99 draws admitted with
  an empty response.

### N-16. A program name that shadows a data name (35.11, fixed in 0c366ca)

**Tag: still possible.** Back in by: no check compares a program's names with the data names of the draw; an emitter or a raw template may still name a variable `e`. Review only.

`sum(v in e for e in E)` when `'e'` is also a vertex. Legal Python, and a
trap for the reader. Use a name no draw can use as data (`uv` for an edge).

### N-17. Thinking after the tool call

**Tag: impossible by construction** (op path). Mechanism: `core.record_format.RecordFormat.render_tool` writes the Spec 03 §3.1 shape from the row's fields and writes no `<think>`; a record is rendered, never typed.

A record that shows a `<think>` block after `</tool_call>`. The order is
think, then call (§1.1). In tool records now: no `<think>` at all.

### N-18. JSON inside `<tool_call>`

**Tag: impossible by construction** (op path). Mechanism: `RecordFormat.tool_call_text` writes the XML-parameter call with the raw body; no code path writes JSON.

See §1.1: escapes the code into one string. Use the XML-parameter form.

### N-19. A 120-token Lean line (15.7 `duplicate_residue`, seed 247)

**Tag: still possible.** Back in by: no rule bounds a line or a record's length (STYLE §9: length never rejects; L91 asks only for a reason over 512 tokens). Caution, not a rule.

One `obtain` line of about 120 tokens calls
`Finset.exists_ne_map_eq_of_card_lt_of_maps_to` with four named arguments;
the record is 340 tokens. It is correct and passes the kernel budget, but it
is very hard for a 135M model to learn. Caution, not a rule: prefer a shorter
lemma when one exists, and say why when none does.

### N-20. Sorting what is already sorted (16.10 `linear_congruence_many`, T-233 draft, 2026-09-30)

**Tag: still possible.** Back in by: the printer never sorts a `List` result, but an emitter may write `sorted(...)` around an ascending comprehension, and `check_programs.py` does not model it. Review only.

```python
print(sorted([x for x in range(24) if 24 * x % 24 == 216 % 24]))
```

- Wrong: a comprehension over `range(m)` is ascending by construction, so
  `sorted` changes nothing. It is the no-op call of N-5 wearing the L98 fix.
- Fix: `print([x for x in range(24) if 24 * x % 24 == 216 % 24])`. Use
  `sorted` only where the order comes from a set, a dict or a solver.
- Found: S3-P1 while fixing N-3 (Spec 03 T-233). Caught by: review only
  (`check_programs.py` no-op check does not model `sorted` of a `range`).

### N-21. A question that prints the generator's lane name (6.3.1, 6.12.1; D-45)

**Tag: still possible.** Back in by: any generator that prints its `problem_type` into the question (D-45). The tool lane cannot repair a question; a kebab-case scan measures it, but no gate runs it.

```
Factor the minus-one-root polynomial $x^2 + 20x + 19$
```

- Wrong: `minus-one-root` is the generator's internal case name, printed with
  `problem_type.replace('_', '-')`. It is not English, and it tells the model
  that x = −1 is a root before any work. 6.12.1 prints one in 800 of 1,200
  admitted rows (`Solve inequality-divide-positive ...`).
- Fix: a generator fix (D-45); the tool lane cannot repair a question. At
  step 2 of §2, read 20 questions per lane for words that are not English or
  that name the case, and file them.
- Found: orchestrator, reading the first §1.1 renders (2026-09-30). Caught by:
  review only; a kebab-case scan of the admitted questions measures it.

### N-22. A Lean `have` that parks the answer, then no-op rewrites (24.17, 24.1; S3-4L F-1)

**Tag: still possible.** Back in by: a raw Lean lane, or a new recipe, that computes the value in a `have` and names it in a no-op `rw`: L58's ablation keeps a line that a later tactic names. Claim op lanes state the evaluated target instead (F-1, `claim_statement_hole`), but nothing refuses the old form.

```lean
have h2 : (147 : ℤ) ^ 2 = 21609 := by norm_num
rw [h2]
exact h2 ▸ pow_dvd_pow_of_dvd h1 2
```

- Wrong: the answer is computed in a side fact, the `rw` and the `▸` change
  nothing, and the claim ablation passes only because the name `h2` is used.
- Fix: state the target the answer names, `theorem t (n : ℤ) (h1 : 147 ∣ n) :
  21609 ∣ n ^ 2`, then `rw [show (21609 : ℤ) = 147 ^ 2 by norm_num]` and
  `exact pow_dvd_pow_of_dvd h1 2` (kernel-checked on 2 draws).
- Found: S3-4L, 2026-09-30 (Spec 03 T-402). Caught by: review only.

### N-23. Double negation to prove a `≠` (25.3, 25.18; S3-4L F-4)

**Tag: still possible.** Back in by: proof recipe text; review only.

`apply Classical.byContradiction`, `intro h1`, `have h2 := not_not.1 h1`: on
a goal `a ≠ b`, `intro h1` already gives `a = b`. Fix: `intro h1`, then the
case split. Found: S3-4L. Caught by: review only.

### N-24. Arithmetic left unsimplified in a Lean term (66.3, 10.18; S3-4L F-6, F-7)

**Tag: still possible.** Back in by: the Lean builders fold signs through `lean.minus` and `lean_analysis._plus`, but no check refuses `x - (-5)` in a statement or a hint; a new builder or recipe, or a raw Lean lane, can write it (N-118 is a later case).

`nlinarith [sq_nonneg (x - (-5))]`, `sq_nonneg (x - 0)`, `!₂[(-6), 0]`. A
Lean user writes `sq_nonneg (x + 5)`, `sq_nonneg x`, `!₂[-6, 0]`. The slot
filler wrote a signed numeral as a function argument where it is not one.
Found: S3-4L. Caught by: review only; the Lean builders in `ops/lean.py`
print these forms.

### N-25. A Lean statement that is the solver's closed form (15.8, 15.9, 15.13, 15.14, 15.18; S3-4L F-8)

**Tag: still possible.** Back in by: 15.8 `tree_colorings` is a raw Lean lane that still states the closed form (accepted debt, maintainer 2026-10-05); no check compares a statement with the object the question counts.

`theorem t : Nat.choose (2 * n) n / (n + 1) = ...` for "how many ...": `decide`
checks arithmetic, not the count the question asks. This is N-10 in Lean.
Fix: state the count over the objects (`(Finset.univ.filter …).card = v`, as
15.11 derangements does) and prove it. Found: S3-4L. Caught by: review only.

### N-26. A `have` that restates a hypothesis (16.25; S3-4L F-9)

**Tag: still possible.** Back in by: proof text; review only.

`have h2 : x ^ 2 + 0 ^ 2 = #1 := h1` is `h1`. Drop it. Found: S3-4L.

### N-27 to N-37. Found by the op-table design (S3-3M, 2026-09-30)

Each entry has its program, the measured sandbox output and file:line in
`docs/specs/03-tool-program-compiler/op-table.md` §5 (the letters in
brackets). One line each here, so the fact has one home.

- **N-27 [N-a]. `.as_set().args` prints the Interval constructor.**
  `print((-x >= 7).as_set().args)` prints `(-oo, -7, True, False)`; 447
  templates (6.12, 6.17.1, 6.18, 6.19) train the model to answer with sympy
  internals. Print the set: `Interval(-oo, -7)`.
  **Tag: impossible by construction** (op path). Mechanism: `printer.print_statement` refuses a result that prints `.args` (reject `printer_error`), and `registry.program_problems` refuses `.args` anywhere in an op's programs over its parity inputs (`tests/tool_records/ops/test_parity.py`). A raw lane is not checked.
- **N-28 [N-b]. A call that repeats sympy's construction-time evaluation.**
  `sympy.cancel(7 * t ** 5 / (7 * t))`: the product is already `t**4`
  when built. A no-op call (N-5) on 6.4.1 and 6.7.2 lanes.
  **Tag: still possible.** Back in by: as N-5: a normalizer call on an object sympy already built in that form; no gate.
- **N-29 [N-c]. `1 if a > b else 0` for a true-or-false question.** The
  comparison is already a bool; print `25 > 73` and let the read map it.
  The maintainer, 2026-10-05: 35.3 and 35.11 print the bool, not the labels; the lane's `read:` lines map each DSL label
  to `True` or `False` (`read: total_map => True`). Not ruled: the other yes/no label lanes.
  **Tag: still possible.** Back in by: an emitter may still return `1 if c else 0`; the printer prints the result as the emitter wrote it. 35.3 and 35.11 print the bool (maintainer 2026-10-05); the other yes/no label lanes are not ruled. Review only.
- **N-30 [N-d]. A `Fraction` inside a tuple prints its repr.**
  `(Fraction(3, 19), '<', Fraction(33, 74))`; and 2 of the 3 items copy
  the question. Print the sign; `sympy.Rational` prints `3/19` in a tuple.
  **Tag: still possible.** Back in by: the printer prints a tuple element as it is, and the comparator reads `Fraction(...)` syntax, so a `Fraction` repr in a tuple passes every check; `ops/arith.py` writes `sympy.Rational` there. Review only.
- **N-31 [N-e]. One program trick per line form.** 5.10.4 reads a slope with
  `x.coeff(x)` and `sympy.Integer(100).coeff(f)` (always 1 and 0). One shape
  reads every form: `sympy.diff(rhs, x)`.
  **Tag: still possible.** Back in by: an emitter with one trick per line form; op-table review only.
- **N-32 [N-f]. A list that parks question numbers nobody reads.**
  `a = [t1, t2, t3, t4]` read only at `a[0]`, `a[1]` (6.15.x): the list
  exists to satisfy grounding.
  **Tag: still possible.** Back in by: an emitter may still bind a list of its arguments and read two of them; `statement_problems` sees two reads. Op lanes ground every value through the transcriber, so the reason for the list is gone, but nothing refuses it.
- **N-33 [N-g]. A two-equation solver to read a vertex.** `nonlinsolve` of
  `[diff(q, x), y - q]` for the vertex, and for q(0) (6.17.1; N-9).
  **Tag: still possible.** Back in by: as N-9: a lane may name a solver op for a question that asks for a value. Review only.
- **N-34 [N-h]. A hand closed form where the library has the call.** Catalan
  as `comb(2n, n) // (n + 1)`, matchings as n!/(2^(n/2)(n/2)!): keep one
  closed-form emitter and add `sympy.catalan`, `sympy.factorial2` (N-10).
  **Tag: still possible.** Back in by: as N-10: an emitter's hand closed form passes parity when its values agree. Review only.
- **N-35 [N-i]. A branch on two literals.** `math.comb(n, k) if k <= n else
  0` (comb already returns 0); `'undefined' if 0 == 0 else ...`: one branch is
  dead in every filled program (N-11).
  **Tag: still possible.** Back in by: as N-11: a conditional expression with a dead branch is legal in an emitter's result. Review only.
- **N-36 [N-k]. A fill that binds the wrong numbers and still prints the
  answer.** 8.1 `boundary_residue`, question `$n \equiv 99 \pmod{100}$, find
  $n^2+n \pmod{100}$`: the template assumes a written linear coefficient, the
  slots shift, and the program is `print((100 ** 2 + 100 * 100) % 2)`, which
  prints the answer 0 by accident. Every number is grounded and the value
  matches, so no lint rule sees it. Op lanes read the expression from the
  transcriber, which removes this class. Lane fix in T-603.
  **Tag: still possible.** Back in by: an op line that reads numbers by position (`nN`) binds the wrong number when a template writes one more number, and the value can still match (N-107 is the measured case, on an op lane). L30 sees it only where the misread drops a question number. An op line that reads the span (`mN`) closes it.
- **N-37 [N-l]. A conversion that converts nothing.** "Change 49/50 to
  decimal" prints `49/50`; the operation happens in the read (3.14, 4.2).
  **Tag: still possible.** Back in by: as N-61: a lane that types a decimal answer `rational` admits the fraction print, since `0.98` and `49/50` are one value in one form there.
- **Cautions [C-1..C-3].** Three cautions, one tag each (split into three bullets in v3, text unchanged):
  - **C-1.** `sympy.simplify` is not `cancel` (it passed 3
    draws as a cancel emitter and failed a sum of cubes).
    **Tag: impossible by construction** (test). Mechanism: parity: every emitter of an op must print the reference's text on the seeded inputs (`tests/tool_records/ops/test_parity.py`, the gate at `OPS_PARITY_N=1000`), and admission refuses a draw whose stdout is not the DSL answer (`answer_mismatch`).
  - **C-2.** `crt` returns the
    product of shared moduli, so `% lcm` is needed. W-LIBFIRST (2026-11-07): `crt` assumes coprime moduli, so the
    fix is to stay inside its contract, not to repair it: `crt_merge` calls `crt` only on pairwise coprime moduli and
    `solve_congruence` otherwise (N-172).
    **Tag: impossible by construction** (test). Mechanism: as C-1: parity against the op's reference, and `answer_mismatch` at admission.
  - **C-3.** `diop_DN` and
    `sum_of_squares` have no dotted path under `import sympy`.
    **Tag: impossible by construction** (admission). Mechanism: a body that raises fails at admission (`exec_error`) and in L85; a name the API manifest does not keep is refused (L94, `api_not_kept`).

### N-38. A double minus from the difference form (5.7.2 seed 1; S3-2D ship read)

**Tag: impossible by construction** (test). Mechanism: `registry.program_problems` refuses a double sign in every op's programs over its parity inputs (`tests/tool_records/ops/test_parity.py`), and `printer.fold_literal_signs` writes a negative literal as one constructor. A raw lane is not checked.

`sympy.solve(sympy.Rational('0.18') * x - 222 - -132, x)[0]`: the emitter
`solve(lhs - rhs, x)` pasted a negative right side after `-`. No careful
engineer writes `- -132`. Fix: the difference emitter is not applicable when
the right side is negative; the `Eq` form serves that draw. Caught by: the
ship hand-read; now a test in `tests/tool_records/ops/`.

### N-39. A keyword read as letters (6.12.5 `compound_ineq_or`)

**Tag: impossible by construction** (op path). Mechanism: `lane_spec.question_letters`, the one letter reader of both paths, skips a space-bounded `or`, `and`, `mod` inside a span.

`$3y − 5 < −8 or 3y − 5 > 22$` gave the letters [y, o, r, y]: a `vN` after
the word points at the wrong letter, and `o` could become a sympy symbol.
Fix: `question_letters` skips a space-bounded `or`, `and`, `mod` inside a
span (S3-2D; 400 draws of 6.12.5 change letters, 0 filled programs change).
A span that is only `$or = N$` (5.8.2, D-44) stays two letters.

### N-40. A number inside a label fills a program slot (6.10.6; D-45)

**Tag: still possible.** Back in by: a generator slug that holds a number (a D-45 defect) still shifts every later `nN`; an op line that reads it by position binds the slug's number. Reading the span `mN` avoids it; nothing refuses `nN`.

"Solve natural-boundary-1000 $e^{96x}=6874$": the question's first number is
the 1000 of a generator slug, so a template bound to `#q1` solves `e^(1000x)`.
Every number the reader sees is a question number; a label that holds one is
a generator defect (file it), and a lane must not bind by position past it.
Op lanes read the math span `m1`, not the n-th number of the prose. Found:
S3-2T, 2026-09-30.

### N-41. Parentheses that only a printer quirk writes (S3-3N; fixed in the printer)

**Tag: impossible by construction** (op path). Mechanism: `canon_printer` prints the operands of a boolean chain bare (STYLE §4.1); every program goes through it (L21 for a raw lane, `compile.assemble` for an op lane).

`x % 4 == 3 and x % 12 == 11 and (x % 15 == 14)`, `not Q and (not P)`:
CPython 3.11's unparser raised the precedence per operand of a boolean
chain. The canonical printer now prints these bare (STYLE §4.1). The rule for
the future: when a canonical print looks unlike what a person writes, fix the
printer once, never each emitter.

### N-42. The response evaluates a power the question asks to keep (6.9.x; S3-LT, S3-3N)

**Tag: still possible.** Back in by: a lane `read:` line that evaluates the power (N-62). Without one, the comparator reads a lone power guess unevaluated (`test_expr_reads_a_lone_numeric_power_unevaluated`) and admission refuses the value print as `answer_form_mismatch`; `power_rule` keeps the power.

"Simplify quotient-rule $\frac{11^{12}}{11^{8}}$" (DSL answer `11^{4}`):
`print(Fraction(11 ** 12, 11 ** 8))` prints `14641`; 6.9.4 `power_of_power`
prints a 256-digit integer for `20^{196}` (333 trained tokens of digits no
reader can predict). The comparator reads `11^{4}` as a value, so the value
check passes while the answer target is the wrong object.
- Fix: the exponent rule is the lesson, so the program keeps the power:
  `print(sympy.Pow(11, 12 - 8, evaluate=False))` prints `11**4`. An op
  `power_rule` (or an `evaluate=False` emitter family) for the 6.9.x lanes;
  the comparator must then compare form for these lanes (L95 `same_form`
  treats `11**4` and `14641` alike today).
- Found: S3-LT token measure and S3-3N, 2026-09-30. Caught by: review only.
- W-LIBFIRST (2026-11-07): `power_rule` is retired and the 6.9.x power lanes have no Python lane (N-171). The
  value print stays refused under `type: power` (`test_the_value_is_not_the_power_on_real_draws`).

### N-43. Precedence floors a negative term (S3-3N, op-table prototype)

**Tag: impossible by construction** (admission). Mechanism: a miscount prints another value than the DSL answer, which admission refuses on every draw (`answer_mismatch`); parity against the op's reference catches it on the seeded inputs. `check_programs.py` `neg_floor` flags the form statically when it is run.

`(-1) ** (r + 1) * n // math.lcm(*s)` parses as `((-1) ** (r + 1) * n) // lcm`: a negative
term floors toward minus infinity, so inclusion-exclusion miscounts. Divide first:
`(-1) ** (r + 1) * (n // math.lcm(*s))`. Caught by: a parity falsification test (S3-3N).

### N-44. A misread question that matches the answer by chance (8.4; S3-3N)

**Tag: still possible.** Back in by: the transcriber has no residue for a power tower (no `tower` construct in `ops/transcribe.py`), so a misread whose value matches still admits. 8.4 is a raw lane (`why-raw:` transcriber residue; D-47, D-75).

`$9^25^1$` (the 8.4 template drops `\cdot`, D-47) was read as the tower `9 ** 25 ** 1` and admitted
because the value happened to match. A power tower in a question is a transcriber residue signal:
refuse it, never compute it.

### N-45. Arithmetic on a no-op literal (S3-3N)

**Tag: impossible by construction** (op path). Mechanism: `compile.assemble` folds every no-op step the question does not write (`noop_steps.fold`) and makes the variant not applicable when the fold drops a question number or leaves a bare value. A raw lane is held only by `check_programs.py` `noop_literal`, which is no gate.

`sympy.mod_inverse(99, 25) * 1 % 25`, `math.gcd(0 + 87, 0 + 95)`: an emitter substituted a 1 or a
0 into a general form. Bind the class representative to its letter (`n = 0`) or drop the no-op.

### N-46. `[0]` of a solve with more than one solution (S3-3A)

**Tag: impossible by construction** (admission). Mechanism: a wrong root prints another value than the DSL answer: `answer_mismatch` on every draw; a crash is `exec_error`.

`sympy.solve(x ** 2 - p + G, x)[0]` printed `-sqrt(p - G)` where the answer is the positive root;
`r1, r2 = sympy.solve(...)` crashed on a double root. Index a solve only when the op has proven
one solution (degree 1), or print the whole list/set.

### N-47. A slope read from a side that is constant in the letter (5.10.4; S3-3A)

**Tag: impossible by construction** (admission). Mechanism: a wrong slope prints the wrong verdict: `answer_mismatch` on every draw; parity at `OPS_PARITY_N=1000` caught it first.

`sympy.LC(0*Y - 1)` returned `-1`, so `line_relation` printed `parallel` where the answer is
`neither`. Read a slope by `.coeff(x)` or `diff` on a side proven linear in the letter.
Caught by: parity at N=1000 (S3-3A), not by N=60.

### N-48. "The hole" when there are two shared factors (6.17.3; S3-3A, D-57)

**Tag: impossible by construction** (op path). Mechanism: the `hole` op is not applicable unless the shared factor has degree 1 (`ops/algebra.py` `_hole_parts`), so the draw is a named `no_emitter` reject.

`sympy.solve(sympy.gcd(n, d), x)[0]` picks one hole by sympy's order when `gcd` has degree 2.
The op is not applicable unless the gcd has degree 1.

### N-49. A field restated in the response the question already gives (weak; S3-3N)

**Tag: still possible.** Back in by: open: a relation op prints the operands back in a tuple; no check refuses it.

`relation` prints `(2/9, '<', 6/13)` and `fill_relation` `(3/19, '<', 33/74)`: the operands the
question states come back in a tuple with a quoted string, because the comparator refuses a read
that drops a capture. Valid Python, not what a person prints. Open: an evaluate=False relational
(`sympy.Lt(x, y, evaluate=False)` prints `2/9 < 6/13`) or a read that may drop a capture equal to
a question number.

### N-50. `sympy.root` of a negative number (geom_find_ratio; orchestrator review)

**Tag: impossible by construction** (op path). Mechanism: the `sympy.root` emitter of `geom_find_ratio` is not applicable to a ratio that is not positive (`ops/equations.py`); a complex print would also fail `answer_mismatch`.

`sympy.root(sympy.Rational(-54, 2), 3)` prints `3*(-1)**(1/3)`, the principal complex root, not
the real ratio -3 (`sympy.real_root` is the real one). 6.15.3 draws only positive ratios today,
so no record was wrong; the emitter is now not applicable to a ratio that is not positive.

### N-51. A question that names no operation for a rewrite stage (6.2 main lanes; S3-PL, D-58)

**Tag: still possible.** Back in by: a question that names no operation is a generator defect (D-58); an op's `words` are checked at registration, never against the lane's question.

```
What is the value of $(10x + 33)(10x − 33)$?
<tool_call>
<function=python>
<parameter=code>
import sympy
x = sympy.symbols('x')
print(sympy.expand((10 * x + 33) * (10 * x - 33)))
</parameter>
</function>
</tool_call>
<tool_response>
100*x**2 - 1089
</tool_response><|endoftext|>
```

- Wrong: "the value" of an expression in a free letter names no form; the product as written already
  answers "evaluate". The expansion comes from the stage, not the question: a hidden choice under the
  pretraining contract. 1,600 of 2,000 main-lane 6.2 draws (seeds 1-400).
- Fix: a generator repair (D-58). The tool lane cannot repair it. Measurable by the op's `words`.
- Addendum to N-21 (D-45): every 6.2 diversity question (4,000 of 6,000) prints the slug with no stop
  before the tool phrase (`Expand the repeated-factor product $(2x + 12)(2x + 12)$ Find the answer with
  Python.`); `cancelling-middle`, `zero-constant` and `repeated-factor` state part of the answer's shape.

### N-52. A call that the constructor already did (hole; S3-PC T-309)

**Tag: still possible.** Back in by: as N-5: a normalizer the constructor already applied; the no-op test is no gate.

`n = (x + 1)*(x + 99); d = (x + 1)*x; sympy.cancel(n / d)`: sympy cancels identical factors when it builds `n / d`,
so `cancel` never runs (200 of 200 parity inputs, every real 6.17.3 draw). The no-op test catches it. Before an
emitter calls a normalizer (`cancel`, `simplify`, `expand`), check that the object it gets is not already in that
form on the questions the lane draws. Fix: remove the emitter (needs/03).

### N-53. A set computed from the built quotient loses a removable point (domain; S3-PC T-309)

**Tag: impossible by construction** (admission). Mechanism: a set that loses a removable point is another value than the DSL answer (`answer_mismatch`); where no grounded program is right the op steps aside (`no_emitter`).

`sympy.singularities((-9*x)/(-2*x), x)` is empty, because the quotient is built as `9/2`; the program printed the
reals, and the reference oracle agreed, so parity passed. The domain of the expression as written excludes 0.
`sympy.denom` of the quotient has the same blind spot, and a program that solves the written denominator alone
drops the numerator's numbers (L30). With the kept API no grounded program is right here, so no emitter applies:
the draw is a named `no_emitter` reject, never a wrong answer. Found only on a parity input; none of the 97 real
domain draws of seeds 1-400 has a shared factor (needs/03).

### N-54. An oracle that shares the emitter's blind spot (domain; S3-PC T-309)

**Tag: still possible.** Back in by: a `reference` written by the emitters' own route; `test_parity` requires a reference but cannot see its route. Review only.

Parity compares every emitter with `reference`; when the reference computes the answer through the same call
(`singularities` of the built quotient), a wrong answer passes as agreement. Compute the reference by a route the
emitters do not take (the written denominator), or check it against a hand value in a test.

### N-55. A parity input that no real lane draws (S3-PC T-309)

**Tag: still possible.** Back in by: a parity generator may still draw outside the real lanes' range; nothing compares the two ranges. Review only.

`geom_find_ratio` parity drew n = 2 (`sympy.root(x, 1)`), `series_coeff` k = 0 (`diff(e, x, 0)`), `catalan` n = 0, 1;
the real lanes draw n = 4..7, k = 2..12, n = 2..8. Those parity inputs produce findings no training record has
and hide the real distribution's findings in noise. Draw parity inputs inside the real lanes' range, and draw an
edge case only when a real lane draws it.

### N-56. A harness typing that is not the lane's (S3-3N harness; S3-PC T-307)

**Tag: still possible.** Back in by: a harness that judges an op lane under another typing than the lane's; process, review only.

An op lane judged under `type: expr` alone read the LaTeX answer `\frac{x + 2}{x + 8}` as `guess_unreadable`; the
family block reads it with `read: \frac{$0}{$1} => $0 / $1`. 6,210 draws read that way; 5,244 of
them in 29 lanes were right programs that looked like failures (measured, T-307 v1 against v3). An op lane keeps the family block's `type:`/`read:` lines; a harness judges under them.

### N-57. A rewrite that exposes a double sign (compiler fold; S3-PC T-309, my own mistake)

**Tag: impossible by construction** (test). Mechanism: `registry.program_problems` refuses the double sign in `test_parity`, which is how this one was caught.

The printer writes the product (−1)(−4) as `- 1 * -4`; removing the no-op `1 *` left `- -4` (N-38), which the
parity test caught. Any rewrite of program text re-merges the signs it exposes (`a - -b` is `a + b`).

### N-58. A number whose only job is a no-op, dropped by a fold (compiler fold; S3-PC T-309, my own mistake)

**Tag: impossible by construction** (op path). Mechanism: `compile.assemble` makes a variant not applicable when a fold drops another question number (`noop_steps.dropped_numbers`), and admission refuses a program that drops one (L30, reject `ungrounded`).

Folding `14 * 1 ** 2` to `14` removed the question's exponent 2 from the program (L30 grounding). A fold that
drops another question number makes the variant step aside; it never ships a program that no longer states the
question.

### N-59. A patch verified by its own tests only (needs/03; S3-PC, my own mistake)

**Tag: still possible.** Back in by: process: a patch tested only by its own tests; no check.

The first domain fix solved the written denominator alone. Its targeted tests passed (they call `fill_variants`,
which runs no static check), and the patch was written. The full suite then failed two tests: the program dropped
the numerator's numbers (L30 grounding, `emit.python_checks`). Before a patch is written, run the full suite of
the tree it changes, and test through the path that runs the static checks (`parity_run`, `emit`).

Amendment to N-45 (S3-PC T-309): now caught by `check_programs.py` `noop_literal` and fixed once in the
compiler (`tool_records/noop_steps.py`, `compile.assemble`), not per emitter. Real instances at seeds 1-400:
`print(3 * 0)` for "$3x$, $x = 0$" (5.1.1-5.1.3, 779 draws), `1 * Fraction(2, 1) ** k` (6.15.4, 137),
`(y - 0) * (y + 6)` (6.19.2, 28). A step the question itself writes (`10^{1}`, `1x`) stays.
Amendment to N-43: now caught by `check_programs.py` `neg_floor` (static).

### N-60. `[0]` of an exponential solve over the complex numbers (6.10.6 `solve_for`; S3-CG)

**Tag: impossible by construction** (admission). Mechanism: the complex root and the split log print another value or form than the DSL answer: `answer_mismatch`, `answer_form_mismatch`. `solve_for` also declares a real unknown.

"Find the root of $2ℯ^(2y) = 10$" (answer `ln(5)/2`): `sympy.solve(sympy.Eq(2 * sympy.E ** (2 * y), 10), y)[0]`
prints `log(5)/2 + I*pi`. A sympy symbol is complex unless it is declared real, so `ℯ^(2y) = 5` has two
solutions for sympy and `[0]` takes the complex one: 198 of 400 draws (seeds 1-400). 17 more print the log of
a product split into a sum (`log(2)/2 + log(3)` for `ln(18)/2`). Both are refused today (`answer_mismatch`,
`answer_form_mismatch`); they became visible only when the comparator could read `ln(...)` (before: 229
`guess_unreadable`). This is N-46 with a cause the degree check does not see.
- Fix: an exponential or logarithmic equation solves for a real letter (`sympy.symbols('y', real=True)`), or the
  op steps aside. Never index a solve whose solution count the op has not proven.
- Found: S3-CG harness rerun, 2026-09-30. Caught by: admission (`answer_mismatch`).

### N-61. The response prints a fraction where the question asks for the decimal (3.14; S3-CG, N-37)

**Tag: still possible.** Back in by: a lane that types a decimal answer `rational` (or keeps an op that prints a fraction), where the fraction print is the same value in the same form. Type `decimal` refuses it (R-9), but nothing makes a decimal lane use it.

"Change $\frac{49}{50}$ to decimal?" (answer `0.98`): `evaluate` prints `49/50`, and type `rational` reads
`0.98` as 49/50 with one form, so L95 passes: 216 of 400 draws are admitted with the wrong object as the
answer target. A reader for repeating decimals (`0.1̄4̄2̄8̄5̄7̄`) would admit 184 more of the same; S3-CG did not
add it.
- Fix: the conversion is the lesson, so the program prints the decimal, and the lane uses a type whose form
  is the decimal spelling. Until then the lane stays raw.
- Found: S3-CG harness, 2026-09-30. Caught by: review only.

### N-62. A `read:` line that evaluates the answer's form away (6.9.x family blocks; S3-CG)

**Tag: still possible.** Back in by: a lane `read:` line that computes the answer's value; no check refuses an evaluating `read:` template. Review only.

`read: $0^{$1} => $0 ** $1` with `type: expr` turns the guess `11^{4}` into 14641 before L95 compares form,
so `print(Fraction(11 ** 12, 11 ** 8))` (14641) passes as the power (N-42 admitted on every 6.9.x power draw
under the family typing, S3-PC v3). A `read:` line rebuilds the answer's object; it never computes it.
- Fix: the lane states `type: power` (the type of `power_rule`), which keeps `b^{e}` unevaluated.
- Found: S3-CG, 2026-09-30. Caught by: review only.

### N-63. A power whose print is its value (6.9.x quotient draws, exponent -1; S3-CG)

**Tag: impossible by construction** (admission). Mechanism: under `type: power` a `1/3` print for `3^{-1}` is refused (`answer_form_mismatch`), and `power_rule` steps aside there (`no_emitter`).

`sympy.Pow(3, -1, evaluate=False)` prints `1/3`: the printer writes the exponent -1 as a quotient, so no
`Pow` print keeps the answer `3^{-1}`. 33 of 1,272 6.9.x power draws (quotient rule, m - n = -1). `power_rule`
steps aside there (`no_emitter`); it never prints `1/3` for `3^{-1}`.
- Found: S3-CG harness rerun, 2026-09-30. Caught by: `type: power` (`answer_form_mismatch`).

### N-64. A family patch that forgets the zero it assumes (8.6 `bezout_family`, needs/03; S3-CG)

**Tag: impossible by construction** (admission). Mechanism: a program that drops a question number the emitter did not mark consumed is refused (L30 at admission, reject `ungrounded`); `test_bezout_family_consumes_the_written_zero`.

"Find all integer pairs with $10x+16y=0$": `sympy.diophantine(10 * x + 16 * y)` takes the `= 0` from the
question but did not count it as consumed (`Prog.consumed`), so the question's 0 was ungrounded (L30).
- Fix: `consumed=("0",)` when the right side is 0. Test the zero-right-side lane through the static checks.
- Found: S3-CG, 2026-09-30. Caught by: `test_bezout_family_consumes_the_written_zero`.

### N-65. A negative test that a second guard catches (S3-CG falsification, my own mistake)

**Tag: still possible.** Back in by: process: a negative test that a second guard catches; no check.

`inverse_function`'s shape check was tested with `f(x) = x^2 + 1`; with the shape check removed, the
`a d - b c = 0` check refused it anyway (a = 0, c = 0), so the test passed while the guard it named was gone.
A family "one point" guard was dead code: the parameter count check refused one point first. Falsify each
guard by itself; a negative must reach the guard it names (`x^2 + 2x` does).
- Found: `ignored/spec03/s3-cg/falsify.py`, 2026-09-30 (3 of 20 mutations survived the first run).

### N-66. A lone LaTeX power read as its value (S3-CG comparator draft, my own mistake)

**Tag: impossible by construction** (test). Mechanism: `test_expr_reads_a_lone_numeric_power_unevaluated` fails if the comparator evaluates a lone power under `expr`.

The first `latex_to_dsl` rewrite read the guess `11^{4}` under `expr` as `11^(4)`, the value 14641, so every
`expr` lane with a power answer would admit the evaluated print: N-42 again, through the comparator. A guess
that is one numeric power and nothing else now reads unevaluated, so only `type: power` admits it.
- Found: S3-CG, 2026-09-30, while reading the 6.9.x exponent -1 rejects. Caught by:
  `test_expr_reads_a_lone_numeric_power_unevaluated`.

Amendment to N-55 (S3-CG): `geom_term` parity drew `1, 1, 1, 1, ...` (a = 1, r = 1), which no 6.15.3 draw at
seeds 1-400 states; every step folds as a no-op (N-45), so `OPS_PARITY_N=1000` failed at HEAD `c2d85ed`.

### N-67. A Decimal sum or product printed at its summed scale (4.4.1, 4.4.4; S3-DEC)

**Tag: impossible by construction** (admission). Mechanism: type `decimal` compares the scale, and any other type refuses a decimal point in the output (STYLE §7), so `7.00` for `7` is refused; `test_decimal_refuses_another_value_or_scale`.

`print(Decimal('7.8') + Decimal('5.2'))` prints `13.0` and `print(Decimal('2.8') * Decimal('2.5'))` prints
`7.00`; the DSL answers `13` and `7`. Decimal keeps the scale of its operands (the min exponent for `+`, the
sum for `×`), so "use Decimal" alone moves the defect of N-61 from the object to the scale. Measured over band
4, seeds 1-400: about 9% of draws print a trailing zero.
- Fix: type `decimal` compares the scale (`7.00` is not `7`); `decimal_value` writes `.normalize()` only where
  the print has a trailing zero, and never where it is a no-op (N-5).
- Found: S3-DEC scale probe, 2026-09-30. Caught by: `test_decimal_refuses_another_value_or_scale`,
  parity (`test_parity_catches_a_print_at_the_summed_scale`).

### N-68. `.normalize()` of an integer that ends in 0 prints an exponent (4.10.4, 4.8.3; S3-DEC)

**Tag: impossible by construction** (admission). Mechanism: the `decimal` reader refuses an exponent (`1E+1`): `output_unreadable`.

`(Decimal('75.4') + Decimal('60.6')) * Decimal('77.5')` normalizes to `1.054E+4`, and an exact quotient
`Decimal('50.5') / Decimal('5.05')` prints `1E+1` with no `.normalize()` at all (its ideal exponent is 1). The
DSL answers `10,540` and `10`.
- Fix: such a draw takes the exact-conversion program, `x = <Fraction arithmetic>` then
  `print(Decimal(x.numerator) / x.denominator)`: an integer over an integer has ideal exponent 0, so the print is
  the shortest numeral. The `decimal` reader refuses an exponent.
- Found: S3-DEC, 2026-09-30. Caught by: `test_decimal_value_prints_the_dsl_numeral` (10,540; 10; 940).

### N-69. A percent as `Decimal(p) / 100` drops the cents (6.21.1; S3-DEC, the T-009 proposal)

**Tag: impossible by construction** (admission). Mechanism: type `decimal` compares the scale: `10423.6` for `10,423.60` is refused.

`9476 * (1 + Decimal(10) / 100)` prints `10423.6` (the exact quotient 10/100 is `0.1`); 6.21.1 answers
`10,423.60`, and `1000 * (1 + Decimal(100) / 100)` prints `2000`, not `2000.00`. The hundredths are the
lesson: `p * Decimal('0.01')` keeps two places at every p.
- Fix: `decimal_percent_change` writes `v * (1 + p * Decimal('0.01'))` or `v + v * p * Decimal('0.01')`.
- Found: S3-DEC, 2026-09-30. Caught by: `test_parity_catches_the_percent_over_100_form`.

### N-70. A program shape that tells the answer's form (decimal_value; S3-DEC, open)

**Tag: still possible.** Back in by: open: the presence of `.normalize()` hints at the answer's form; no ruling, no check.

`decimal_value` has two emitters. The Decimal emitter prints as it is, or calls `.normalize()` when its print
keeps a summed scale's trailing zeros; the exact emitter computes in Fraction and converts. So the presence of
`.normalize()` says that the answer has fewer places than the operands' summed scale (`7.8 + 5.2` → `13`), and
its absence says the opposite. That is a weak hint about the answer's form, not its value, and the exact
emitter (on every draw) halves it.
- Status: open; reported to the orchestrator, not fixed. A fix is to keep only the exact conversion (one
  shape, no hint) or only `.normalize()` where it is legal; both lose an API piece.
- Found: S3-DEC, 2026-09-30. Caught by: review only.

### N-71. A program variant keyed by seed collides on a repeated question (3.14, 4.2, 4.x division; S3-DEC)

**Tag: impossible by construction** (admission). Mechanism: the collision gate compares a Python row's answer target, `(tool, response)` (`admission.collision_target`), so two program variants of one repeated question no longer collide.

The draw key picks an op lane's emitter variant by (stage, lane, seed), so `Evaluate $\frac{1}{2} →$ decimal?` at
seed 16 prints with `Decimal(1) / 2` and at seed 66 with `Decimal(1) / Decimal(2)`. Admission's collision gate
compares record bytes ("one visible question, one record"), so it rejects every copy: 151 of 25,600 band 3-4
draws (3.14: 30, 4.2: 41, 4.5.5: 35, 4.7.4: 35, ...) left the pool after the decimal migration, all of them the
small, repeated instances. Both programs print the same response, the answer target, and the program may be
non-unique (maintainer 2026-09-29).
- Fix proposed (needs/07): the gate compares the answer target, `(tool, response)` for a Python row and the
  record bytes otherwise. Orchestrator decides; until then a multi-variant op lane over a small question space
  loses its repeated questions.
- Found: S3-DEC §3.8 compare, 2026-10-01. Caught by: `migration_compare.py` (lost by code: collision).

### N-72. A typed op lane failed L67 as "a verdict-only Lean block" (lint; S3-DEC)

**Tag: impossible by construction** (test). Mechanism: the lint self-test case "R-9 L67 an op lane may state its op's type" fails if the false L67 returns.

STYLE §8.5 makes `type:` optional in an op lane, and `lint_lane_typing` allows at most one; but the next check
(`not needs_value_type and plain`) fired for every op lane that states a type, with a message about Lean.
- Fix: needs/03 skips that check for op lanes; self-test case "R-9 L67 an op lane may state its op's type".
- Found: S3-DEC lint of the migrated band-4 files, 2026-10-01. Caught by: lint (67 false L67 findings, one per typed op lane).

### N-73. A formula op compared with itself (34.3 `formula_equiv` draft; W-DS)

**Tag: still possible.** Back in by: an op's `reference` that computes by the emitter's own route; as N-54, nothing checks the route.

The op-table draft of `formula_equiv` printed `len(rows)` where 34.3 answers `trues`, the true rows of φ.
Its one emitter agreed with itself on every parity input, so parity proved nothing. Fix: a reference by
another route (`core.boolean_expr`) and a test against the raw lane's body on real draws (360/360 equal).
Caught by: the held-lane comparison of W-DS (`ignored/spec03/w-ds/judge_held.json`), not by parity.

### N-74. A template that hardcodes the letters `P, Q` (34.3 raw lane; W-DS)

**Tag: still possible.** Back in by: an emitter or a raw template that writes fixed letters; the printed witness can still match the DSL answer. Review only.

On the 40 of 400 draws whose formulas use one letter, the raw program still loops over `P, Q` and prints a
witness for a letter the question never writes (31 admitted). The op uses the letters the formulas write and
steps aside on one letter. The lane stays held (R-2); the fix waits for T-503. Caught by: hand read.

### N-75. A parity draw mix that no real lane has (38.3 `group_table_audit`; W-DS, my own mistake)

**Tag: still possible.** Back in by: process: a parity outcome mix that no real lane has; nothing compares the mixes.

The first group parity drew identity failures in 17.5% of inputs; no real draw has one. Compare the outcome
mix of a parity generator with the real lane's mix (N-54). Caught by: a hand comparison of the two mixes.

### N-76. A hand value that is wrong (38.3 tests; W-DS, my own mistake)

**Tag: still possible.** Back in by: process: a wrong hand value in a test; no check.

Two hand values in the tests were wrong: the "fails inverse" table had every inverse, and the "fails
identity" table had an identity. A hand value is checked against an independent computation before it is a
test oracle. Caught by: the reference oracle disagreeing with the hand value.

### N-77. Guards a type check makes unreachable (discrete ops; W-DS, my own mistake, N-65 again)

**Tag: still possible.** Back in by: process: a guard a type check makes unreachable; only a falsification run sees it.

The `_edges` and `_table` guards could not fire, because the parameter types refuse those shapes first; a
falsification emitter failed L28 before parity ran. Falsify a guard through the path that reaches it.

### N-78. A set of fractions mixes `Fraction` with `sympy.FiniteSet` (set_ops; W-DS, open)

**Tag: still possible.** Back in by: open: no lane draws a set of fractions today; a lane that does reaches the mixed print.

`set_ops` would print a set of fractions as `Fraction(...)` inside `sympy.FiniteSet` (STYLE §4.3). No real
lane draws it today; a lane that does needs one number type in the set first.



### N-79. An unknown named by its letter index (5.8.x, 6.13.x literal equations; W-56)

**Tag: still possible.** Back in by: an op line may still reference the unknown by its letter index (`vK`); the reference type checks. Naming the unknown's own span (`solve_for(m1, m2)`) is guidance, not a check.

The harness proposed `solve_for(m1, vK)`, K the unknown's place among the question's letters. The place moves
with the equation's letter count, so one 6.13.4 block needed 13 predicates, one per template, and a new template
would solve for the wrong letter with no error. The question writes the unknown in a span of its own
(`... for $r$`), so the lane names that span: `solve_for(m1, m2)`, one line for every template. `solve_for`
takes a span that is one letter (`equations._target`) and steps aside on any other span.
- Found: W-56, 2026-10-01, reading the proposals. Caught by: review only.

### N-80. A family typing that rebuilds the raw program's print (6.12.x, 6.18.x, 6.19.1, 6.17.1, 6.17.3; W-56)

**Tag: still possible.** Back in by: a lane may keep a family typing that rebuilds the raw program's print; admission then refuses right programs (`output_unreadable`, `answer_mismatch`), so the cost is lost rows that a §3.8 compare shows, never a wrong record.

`type: tuple` with `read: x ≤ $0 => (-oo, $0, True, False)` turns the DSL answer into the tuple the raw program
printed (`.as_set().args`). The op prints the set (`Interval(-oo, -4)`), so 5,488 right programs in 26 blocks
read as `output_unreadable` or `answer_mismatch` under the family typing (seeds 1-400).
- Amendment to N-56: an op lane keeps the family's `type:`/`read:` lines unless they rebuild the raw
  program's print object. Then the lane states neither, and the op's type (`realset`, `point`) reads the DSL
  answer itself (`x ≤ −4`, `[−11, −10]`, `∅`, `x ≠ −999`, `(−99, 5)`). N-62 is the same rule for powers.
- Found: W-56 judge, 2026-10-01. Caught by: admission (`output_unreadable`, `answer_mismatch`).

### N-81. `expand` of what sympy built expanded (6.1.4, 6.1.5; W-56)

**Tag: still possible.** Back in by: as N-5: `expand` of what sympy already expanded; the no-op test is no gate.

sympy distributes a number over a sum when it builds the product (`10(x^2 − 1)` is `10*x**2 - 10`) and
combines like terms when it builds a sum of polynomials. `sympy.expand` is then a no-op call (N-5, N-28):
97 6.1.4 draws and all 400 6.1.5 draws (170 admitted, 230 beside). The question is `evaluate`'s. The lane picks the op by sympy's own
rule, a number written right before `(`: `search(r'\$[−-]?[\d,]+\(', q) => evaluate(m1)`, else `expand(m1)`.
A letter before `(` (`10x(...)`, `−t(...)`) does not distribute, so `expand` does work there.
- Found: W-56 judge (`no_emitter`), 2026-10-01.

### N-82. A wrong op that agrees on every draw (6.17.3 `domain restriction`; W-56)

**Tag: still possible.** Back in by: as N-9: a lane may name an op that answers another question, and the generator may never draw the case that shows the difference. Review only.

The op table mapped "the domain restriction of $r(x) = (12x)/(−9x − 8,991)$" to `vertical_asymptotes`, and
83 of 83 draws admitted under the family typing (`x ≠ $0 => {($0)}`). The program answers another question:
the asymptotes leave out a point where a factor cancels, and the domain does not. The generator never draws a
hole for this question, so no draw shows the difference. The lane uses `domain` (the reals minus the points
where r is singular), and `realset` reads `x ≠ −999` as that set.
- Found: W-56, 2026-10-01, rewriting the 6.17.3 op lines by phrase. Caught by: review only.

### N-83. Hand-written op lines that drop the derived declaration (6.17.3; W-56, my own mistake)

**Tag: still possible.** Back in by: process: a hand-written op block that drops a derived `declare:`; the draws then fall to residue (`unreadable_span`), which a compile check shows.

Rewriting the 6.17.3 op lines by phrase dropped `divisor_product=yes`, so every hole question
(`(x + 1)(7x − 1)/(x + 1)(9x + 900)`) became residue `division-juxtaposition`. `functions=all` also read
`x(−9x + 90)` as a call (`call-and-symbol`, 7 draws). A hand-written op block restates the declaration the
harness derived, and `functions=` names only the functions the question defines (`functions=r`).
N-87 is the same mistake for a gate line.
- Found: W-56 compile check on seeds 1-12, 2026-10-01.

### N-84. A cache keyed by file line (W-56 harness, my own mistake)

**Tag: still possible.** Back in by: process: a harness cache keyed by file line; no check.

The draw dump stored each draw's lane block as `path:line`. The R-10 commit moved every line of the family
files, so the judge would have grouped draws under blocks that no longer start there. Key a draw by
(stage, lane) and look its block up in the files as they are.
- Found: W-56, 2026-10-01, before the judge ran on the stale ids.

### N-85. Records deleted by (stage, seed) (W-56, my own mistake)

**Tag: still possible.** Back in by: process: records deleted by (stage, seed); no check.

Removing the records of draws the op lane loses, a script matched (stage, seed) and also deleted the 6.9.1 and
6.9.2 `product_rule` records of seed 160, which are admitted. Two generators draw at one seed (STYLE §6.5):
key a record by (stage, lane, seed), always. Both records were rendered again with `make_record.py`.
- Found: W-56, 2026-10-01, reading the script's own list of deleted records.

### N-86. A loss left to the compiler (W-56, my own mistake)

**Tag: impossible by construction** (lint). Mechanism: L99 compiles every draw no predicate drops, so a draw the op cannot serve fails the lint until the lane drops it by an `exclude:` predicate.

The first migration let `power_rule` step aside on the 6.9.x exponent -1 quotients (N-63) and counted the
rejects as named losses. The lint refuses that: L99 compiles every draw no predicate drops, so 44 draws in
7 blocks failed it. A draw the op cannot serve is dropped by the lane, by the question's shape, with the
reason beside it: `exclude: search(r'\\frac\{[\d,]+\^\{[\d,]+\}\}\{[\d,]+\^\{[\d,]+\}\}', q) and n[3] - n[1] == 1`.
Admission then names it `template_excluded`, and the migration report names the same keys.
- Found: W-56 lint, 2026-10-01. Caught by: L99.

### N-87. A block rewrite that drops a gate line (6.9.1-6.9.4 quotient_rule; W-56, my own mistake)

**Tag: still possible.** Back in by: a block rewrite that drops a gate line: lint and admission accept a block without it. Review only (diff the gate lines against HEAD).

The migration rewrote each block header from its decisions (op lines, kept typing, new `exclude:` lines) and
lost `degenerate: n[1] == n[3]` from the four quotient_rule blocks. Nothing failed: lint and admission accept a
block without the gate, and the equal-exponent draws (`b^{0}`, 9 of 109 draws in 6.9.1) came back as records.
Before a migrated header ships, diff its gate lines (`degenerate:`, `exclude:`, `form-reject:`, `wording:`,
`declare:`) against the block at HEAD; every gate line that is gone needs a reason.
- Found: W-56 prose-count check, 2026-10-01 (the prose said "dropped by a predicate: 9", the admission 0).
  Caught by: review only.

### N-88. A before/after compare on two code versions (W-56 harness, my own mistake)

**Tag: still possible.** Back in by: process: a before/after compare on two code versions; no check.

BEFORE ran on a snapshot of the shared code at 02:28; AFTER ran later on a snapshot that still held the
02:28 `admission.py`, while the shared tree had moved the collision gate from record bytes to the answer
target (`collision_target`, S3-DEC). AFTER showed 2,572 `collision` rejects that the shipped code does not
make. Run both sides of a §3.8 compare on one snapshot of the shared code, taken at the same time, and
change only the files the migration owns.
- Found: W-56, 2026-10-01, reading the AFTER manifest. Caught by: review only.

### N-89. A fallback that drops the answer weight when a token crosses the span edge (S3-LQ, LQ-2)

**Tag: impossible by construction** (op path). Mechanism: one mask rule weighs every token that overlaps a span (`token_answer_mask_spans`); no rule drops a straddling span.

`theorem t : … = {(10, 1)} := by` (26.18): SmolLM2 merges `)}` into one
token, so the span `(10, 1)` ends inside a token. The R-1 admission dropped
every span of such a row (rule `straddle`): 678 rows of bands 24-27 trained
at weight 1 although each had one clear answer span. Fix: weigh every token
that overlaps the span (one rule, `token_answer_mask_spans`). Caught by: the
rule census of admitted rows.

### N-90. A weighted difference that an earlier difference forces (27.16 `¬ (` then ` :=`; S3-LQ, LQ-4)

**Tag: impossible by construction** (op path). Mechanism: the parting point of two outcomes is one character (`record_format.lean_answer_marks`, STYLE §5.3), so a difference the first one forces is never weighed.

The verdict `¬ (… ∧ …)` parts from `(… ∧ …)` at `¬ (`, and again at the
closing `)` before ` :=`. The second difference follows from the first, so
weighting it rewards the copy of a choice already made. Fix: weigh only the
first place where the verdict parts from each other outcome.

### N-91. Bind slots that read the wrong question positions write a false theorem (25.12; S3-LQ, T-606)

**Tag: impossible by construction** (admission). Mechanism: a false theorem fails the kernel (`lean_rejected`), and the 25.12 op checks that its references are an instance of the question before it writes a statement.

`{b : ℤ | b ≠ 4 ∧ 1 ^ 2 + b ^ 2 = 2 * (1 * b + 1)} = {112}` for the pair
(1560, 418) at k = 4: the slots `#1 = q5`, `#3 = q4` belonged to another
wording. Fix: the op checks that its references are an instance of the
question (`a² + b² = k(ab + 1)`) before it writes a statement, and every op
line names the wording it reads.

### N-92. A claim written outside `$…$` has no letter reference (24.7, 24.21; S3-LQ)

**Tag: still possible.** Back in by: a generator that writes a claim outside `$…$` (R1: reported, not edited); the op line must then read the wording.

`For all integers k, show k^6 ≥ 0` has no math span, so the bound letter has
no `vN` reference, and the op line must read it from the wording (one op line
per letter). Fix: the generator writes the claim in `$…$` (R1: reported, not
edited).

### N-93. A test whose assertion holds whatever the code does (S3-LQ, my own mistake)

**Tag: still possible.** Back in by: process: a test whose assertion holds whatever the code does; only a mutation run sees it.

`assert "h1" in body or "simp_all" in body` for the 14.3 bodies: `simp_all`
is in every body, so the test passes with the hypothesis kept. Removed. An
assertion on a body names the exact text.

### N-94. A negative literal after an operator (3.15.2-3.15.3.3; W-23, open: printer, W-RES)

**Tag: impossible by construction** (op path). Mechanism: `printer.fold_literal_signs` writes every negative fraction or decimal of an op program as one literal (`sympy.Rational(-12, 11)`). A raw lane is not rewritten.

`x / -sympy.Rational(12, 11) * -sympy.Rational(18, 10)` (870 rows) is valid Python, but a strong user writes
`sympy.Rational(-12, 11)`. The printer owns the fix; stdout does not change. Caught by: hand read.

### N-95. A largest-record filler keyed by (stage, seed) (W-23 harness, my own mistake)

**Tag: impossible by construction** (lint). Mechanism: L92 recomputes the largest record's seed and count by (stage, lane, seed) and fails a stale line.

Two generators draw at one seed of 2.14, so the filler took the wrong lane's record. Key by (stage, lane, seed), the
admission key. Caught by: lint L92 on the rerun.

### N-96. A self-test case that checks one fixed ledger row (W-23)

**Tag: still possible.** Back in by: process: a self-test pinned on one fixed ledger row; that case now reads every row back, but a new test can repeat the mistake.

The lint self-test read back the 2.3 row of raw-lanes.tsv; a migration that removes the row breaks the self-test
while the ledger is correct. It now checks that every row reads back. Caught by: the self-test failing after T-601.

### N-97. A frame that drops the question core (band 31; W-CP)

**Tag: still possible.** Back in by: a generator frame that states a topic, not a quantity; an `exclude:` predicate drops a known frame, but a new frame comes back with a new generator. Review only.

`Solve this variance. Values: …` states a topic, not a quantity: population or sample variance is unstated, so the
answer target is a hidden choice. Exclude the frame on tool lanes; file the generator. Caught by: hand read.

### N-98. A template right only on its exemplar instance (20.10; W-CP)

**Tag: impossible by construction** (test). Mechanism: parity compares every emitter with the op's `reference` over the real input range (`test_parity`), and admission refuses each wrong draw (`answer_mismatch`); `catalan(n1)` replaces the template.

`comb(q1+q2, q1)//(q1+1)` is the Catalan number only when q2 = q1; it printed the answer on 19 of 70 edge draws.
The op is `sympy.catalan(n)`. Caught by: running the program on every real draw (Q-k).

### N-99. An edit to a file a mutation run owns (W-CP, my own mistake)

**Tag: still possible.** Back in by: process: an edit to a file a mutation run owns; no check.

A mutant (the union reference) was copied into the shared tree because the file was edited during a mutation run.
The suite caught it. Never edit a file while a mutation run owns it.

### N-100. A product emitter that keeps a factor 1 (31.x `bayes_posterior`; W-CP, my own mistake)

**Tag: still possible.** Back in by: `compile.statement_problems` does not refuse a bound numeral read twice; L28 sees one only on the family file's records, and only the counting ops' test scans their variants (`tests/tool_records/ops/test_counting_ops.py`).

The fold left `joint = 3`, a bound numeral (L28). An emitter that binds a product steps aside when a factor is 1;
a test scans every variant for a bound numeral.

N-101 to N-109 came from W-NT needs/04, "proposed DESIGN-GUIDE negatives (T-603, bands 8, 16, 23)" (a
heading of its own until v3). Each one names the lane, the real draw and the fix that is in the W-NT change.

### N-101. A `read:` line that renames the answer into the op's vocabulary (8.1 `converse_residue`; W-NT)

**Tag: still possible.** Back in by: a `read:` line that maps a DSL word to the op's word (`read: yes => 'solution exists'`); no check refuses it. Review only.

The question asks a yes/no claim ("Is there an integer $x$ with $x^2\equiv 9\pmod{10}$?", answer `yes`). The
S3-3N draft lane bound `square_mod_solvable`, which prints `solution exists` / `no solution`, and added
`read: yes => 'solution exists'` so the comparator accepted it. The trained response then answers a yes/no
question in another vocabulary, and the model learns that the tool's words, not the question, decide the form.
- Fix: a separate op `is_square_residue` with the same three emitters (one factory, two label pairs) prints
  `yes`/`no`. A `read:` may parse the DSL answer's notation; it may not translate its words.
- Found: W-NT review of `test_numtheory_ops.LANES`, 2026-10-01.

### N-102. A one-element set for a question that asks one number (8.3 `controlled_gap_gcd`; W-NT)

**Tag: still possible.** Back in by: a lane may type a one-number answer as a set and print a one-element set; the read makes them equal. Review only.

"Find the fixed gcd of $n+96$ and $n+99$ when ..." (answer `1`). The raw program printed
`{math.gcd(n + 96, n + 99) for n in range(...)}`, that is `{1}`, and the lane added `type: set` and
`read: $0 => {$0}` to make the int answer a set. The set is the program's proof that the gcd is fixed; the answer
is the number.
- Fix: the op lane `gcd_on_class` prints the one value; the lane is `type: int`. 131 of 131 stdouts change from
  `{g}` to `g`; 0 answers change.
- Found: W-NT judge round 1 (`answer_form_mismatch` on 131 draws when the op kept the raw `type: set`).

### N-103. The first hit of a search with a parked bound (16.8 `exponential_diophantine_bound`; W-NT)

**Tag: still possible.** Back in by: an emitter may hold a constant bound (a number in emitter text is not a question number, and no check refuses it) and print a first hit. Review of the op table only.

The B3 draft printed the first `(x, y)` with $2^x+3^y=N$ found in `range(40)`: `40` is a literal the question
does not hold (L30), and "the first" assumes the solution is unique, which the question does not state.
- Fix: the op `exp_diophantine` bounds each exponent by `sympy.integer_log(N, base)` and prints every solution
  as a set; the lane reads the DSL pair as a one-element set.
- Found: W-NT review of the parked advanced-strategy.md, 2026-10-01.

### N-104. One op form for the general and the homogeneous equation (16.6 `zero_rhs_normalize`; W-NT, N-45)

**Tag: impossible by construction** (admission). Mechanism: the extra coordinate prints another value than the DSL answer (`answer_mismatch` on every draw); the arithmetic on the literal 0 is folded (N-45).

`normalize_by_gcd(n1, n2, n3)` on $495x+693y=0$ printed `g = math.gcd(495, 693, 0)` and `(495 // g, 693 // g, 0 // g)`:
a gcd argument and a division on the literal 0 (N-45), and a third coordinate the DSL answer `5x+7y=0` does not
hold (`answer_mismatch` on 94 of 94 draws).
- Fix: `normalize_by_gcd` steps aside when c = 0; the op `normalize_homogeneous(a, b)` prints `(a', b')` by
  `math.gcd`, `sympy.igcd` or `Fraction(a, b)` in lowest terms.

### N-105. An op line that only excluded templates select (8.4 threshold block, 16.3 `wilson_factorial`; W-NT)

**Tag: still possible.** Back in by: an `op:` predicate that no admitted draw fires; L66 counts fires of `degenerate:`/`exclude:` only, not of `op:` lines.

The S3-3N lanes carried `op: search('Use valuations to test', q) => ...` and `op: search('Evaluate the Wilson
factorial', q) => ...` for templates the same block `exclude:`s (D-47, B-5). The line can never fire; it reads as
coverage the lane does not have.
- Fix: dropped from the family blocks. A check: every `op:` predicate must match at least one real draw that the
  lane admits (lint could count fires per op line over the coverage seeds).

### N-106. A queued job that a `timeout` kills while it waits for the lock (process; W-NT, my own mistake)

**Tag: still possible.** Back in by: process: a `timeout` outside the lock; no check.

`timeout 3000 flock LOCK python judge.py` spent its 50 minutes waiting for the shared lock and was killed
before it ran, with an empty log and exit 0 from the background shell. Put the timeout inside the lock
(`flock LOCK timeout N cmd`), or none.

### N-107. An op line keyed to the draw's number positions, filled on a beside exemplar (8.1 `boundary_residue`; W-NT)

**Tag: still possible.** Back in by: as N-36: an op line that reads numbers by position on a template with one more number; L30 caught this one on the beside records only.

N-36 again, on the op lane that was meant to remove it. The 8.1 draws write `$n^2+n$`; the §8 B-1 beside
exemplars write the sibling's `$n^2+4n$`, one more number before the modulus. `residue_at_class(m1, n3, n2)` then
read the modulus 9 as the class and the coefficient 4 as the modulus: `print((9 ** 2 + 4 * 9) % 4)` under the
guess 6. Every real draw passed (they are all `beside`, so admission never fills them); only lint L30 ("question
number 8 does not appear in the program") saw it.
- Fix: a first op line `search('2[+][0-9]+n[$]', q) => residue_at_class(m1, n4, n3)` for the coefficient form;
  test `test_boundary_residue_binds_the_beside_coefficient_question` fails on the old lines (falsified).
- Rule: an op lane serves every question its block's records hold, beside exemplars included; judge it on them.

### N-108. A numeral bound to the class letter (8.3 `gcd_on_class`, `gcd_on_class_is`; W-NT)

**Tag: still possible.** Back in by: as N-100: a bound numeral passes `statement_problems`; L28 sees it on the family file's records.

The S3-3N emitters wrote `n = 0` and then `math.gcd(n + 87, n + 95)` (the N-45 advice "bind the class
representative to its letter"). STYLE §4.3 and L28 forbid a bound numeral: 9 records failed L28. The compiler's
N-45 fold already removes `0 +`, so the representative is written in place: `math.gcd(1 + 96, 1 + 99)`, and at
r = 0 `math.gcd(87, 95)`. N-45's text should drop "bind the class representative to its letter".

### N-109. A parity generator held to a lane's tiny real range fails the diversity floor (W-NT, my own mistake)

**Tag: impossible by construction** (test). Mechanism: `test_parity.diversity_bar` caps the diversity floor by the op's measured question space (AU-3), so the bar no longer pushes parity inputs out of the real range.

`is_square_residue` and `square_of_class` drew parity inputs only from the 8.1 ranges (N-55): moduli 4-12 and
4-13, which hold 72 and 75 (a, m) pairs. At OPS_PARITY_N=60 the test passed; at 1000 the floor
`n_bodies >= 0.8 * N` failed (216 and 225 distinct bodies). I ran only N=60 before the gate run.
- Fix: 70% of the inputs inside the real range, 30% with a larger modulus of the same regime (no new edge case).
- Open question for the orchestrator: N-55 and the floor pull apart for any op whose real input space is smaller
  than 0.8 N. Either the floor is capped by the real space, or N-55 allows "same regime, larger values".
- Resolved 2026-10-06 (orchestrator, audit AU-3): the floor is capped by the space. `test_parity.diversity_bar`
  (80% of N, at most 150, at most 80% of the distinct count N uniform draws from the op's measured question space
  reach) is the one bar of test_parity, test_counting_ops and test_parity_arith_nt; the 30% larger-modulus draws
  are gone, so parity inputs stay inside the real lanes' range (N-55).

### N-110. A length flag measured on template text (lean-recipes.md §4 F-3, 11.20/11.23; W-GEO)

**Tag: still possible.** Back in by: process: a length measured on template text; no check.

The F-3 table measured lines with `{= …}` slots unexpanded (313 and 243 tokens). The emitted lines of seeds 1-400
are 92 and 106 tokens. Measure a length flag on emitted bodies. Caught by: re-measuring before the rewrite.

### N-111. A hypothesis the proof never uses (9.7, 9.13; 71.13, 71.15)

**Tag: impossible by construction** (admission). Mechanism: as N-15: `lean_response_not_empty` and L50 refuse a body whose kernel output is a warning.

The statement carries a 30° or 45° hypothesis (or `h1` in 71.13/71.15) that the proof never reads, so the kernel
prints "Variable name `h1` is not explicitly referenced" and that warning becomes the trained R-1 response (665
rows in 9.7/9.13, open; 800 rows in 71.13/71.15, fixed by W-LA). State only what the proof uses.

### N-112. A figure op that accepts a number its proof assumes (bands 9-11; W-GEO)

**Tag: impossible by construction** (op path). Mechanism: a figure op refuses a question number that differs from the one its proof assumes (`fixed`, `ops/lean_geometry.py`), and a false theorem fails the kernel (`lean_rejected`).

A 45° proof given a 30° triangle writes a false theorem. A figure op refuses a question angle that differs from the
one its proof assumes (`fixed`). Caught by: the kernel on a probe draw.

### N-113. Tests that read template lanes from the live family (W-GEO, S3-LQ)

**Tag: still possible.** Back in by: process: a test that reads a template lane from the live family; the fixtures pin today's lanes, but a new test can read the family again.

Migrating a lane to an op lane broke 15 builder and recipe tests that read its template from the family file. Pin
the template lanes in a fixture in the same change (`fixtures/lean_template_lanes_*.md`, read by `lean_templates.py`).

### N-114. A pair of decimals has no canonical print (6.12.2; W-RES, resolved 2026-10-05)

**Tag: impossible by construction** (op path). Mechanism: the printer type `Line` prints two Decimals as `print(a, b)`, read by the comparator type `decimals` (maintainer 2026-10-05).

The answer is two decimals. A list or tuple prints the `Decimal('…')` repr (N-30), and a FiniteSet prints fractions or
Floats. No one-argument print writes two Decimals as numerals; the lane stays raw until a ruling picks the form.

**Resolved by the maintainer, 2026-10-05 (W-SM's choice).** `print(c - r, c + r)` in `Decimal`: two numerals on one line,
ascending by construction (r > 0), at the operands' one place (`918.2 + 87.8` prints `1006.0`, the DSL's numeral,
94 of 94 draws). Comparator type `decimals` (STYLE §7). Rejected: a list or tuple (Decimal repr, N-30);
`sympy.FiniteSet` (fractions, N-61, or Floats); `print(*sorted(roots))` (a star the reader expands); `str`/`.join`
(output formatting, §4.4); a Rational converted to a Decimal (`Decimal(1006)` prints `1006`, the place is lost).

### N-115. A question that asks for "all solutions" with a one-root answer (6.13.2; W-RES)

**Tag: still possible.** Back in by: a question that hides which root it asks for; 6.13.2 stays a raw lane with `why-raw:`, and no detector sees a hidden choice.

55 of 306 draws ask for every solution while the answer is the principal root; none of the 306 says which root. The
lane stays raw: the hidden choice is a contract defect, not something an op may guess.

### N-116. A test source that is not in canonical print (W-RES, my own mistake)

**Tag: still possible.** Back in by: process: a test source written by hand; no check.

`-(-x)` prints as `--x`; a test that writes the source by hand compares against a form the printer never emits.
Build test sources with the printer.

### N-117. A sign folded before the sign helpers run (printer; W-RES)

**Tag: impossible by construction** (op path). Mechanism: `compile.assemble` runs `printer.fold_literal_signs` after the N-45 fold and every sign decision, and it never folds the sign of a term (`tests/tool_records/ops/test_w_res_ops.py`).

Folding `-sympy.Rational(12, 11)` into `sympy.Rational(-12, 11)` must run after the N-45 fold and the sign helpers, and
must not fold a sign that is the +/- of a term (`a - -R` stays visible to the double-sign check).

### N-118. A signed constant written as `x - (-c)` in a shift, a slack or a linear form (65.4, 66.1, 66.3-66.6, 32.5; W-LA)

**Tag: still possible.** Back in by: as N-24: the shift and slack helpers (`lean_analysis._plus`, `lean.minus`) fold the sign, but no check refuses `x - (-c)` in a Lean statement.

The template lanes wrote `sq_nonneg (x - (-5))`, `(x + (-1))`, `p2 - (-16 / 13)`,
`min (z.1 - -3) …` and `-6 * x + -5 * y = -1`. A Mathlib user writes `x + 5`,
`x - 1`, `p2 + 16 / 13`, `z.1 + 3` and `-6 * x - 5 * y` (lean-recipes F-6). Fix:
every shift and slack goes through one helper that folds the sign
(`lean_analysis._plus`, `lean.minus`). A statement that restates the question
keeps the question's form: 65.4 writes `x−−1`, so `t` says `x - -1` (a
question defect, reported). Caught by: devcmp of seeds 1-400 against the
template lanes.

### N-119. An unused hypothesis whose kernel warning is the trained response (71.13, 71.15; W-LA)

**Tag: impossible by construction** (admission). Mechanism: as N-15: `lean_response_not_empty` and L50.

`theorem t (a : ℕ → ℚ) (h1 : ∀ n : ℕ, 1 ≤ n → |a n| ≤ 5 / n) : IsLeast {N : ℕ | …
(5 : ℚ) / n < 1 / 300} 1501`: the asked set does not mention `a`, so the
kernel prints `unused variable h1`. Under R-1 that warning was the response
of 800 admitted rows, and Mathlib's unusedArguments linter refuses such a
lemma. Fix: state only the asked quantity, `theorem t : IsLeast {…} 1501`.
Caught by: counting the non-empty Lean responses of an admission per lane.

### N-120. A verdict op whose other outcomes are not the lane's outcomes (W-LA)

**Tag: impossible by construction** (op path). Mechanism: `ops/lean.py` refuses a verdict op whose other outcomes are not the lane's declared outcomes minus its own (`LeanOpError` code `verdict_outcomes`).

The theorems beside `t` refute each other outcome from the op's `others`.
An op that returns fewer outcomes than the lane declares leaves a drawn
outcome with no refutation; one that returns more writes a refutation for
an outcome no draw reaches. Fix: the routing requires
`set(others) == declared outcomes − {outcome}` and refuses the record
otherwise (`LeanOpError` code `verdict_outcomes`, `ops/lean.py`; this entry said `verdict_outcomes_mismatch` until v3).

### N-121. A reject label that the question does not state (32.4 `stage32_matrix_multiplication_edge`; W-LA)

**Tag: still possible.** Back in by: a generator whose answer is a reject label the question never states (R1: reported); the `matmul` op refuses the undefined product, but a raw lane or a label op can still print such a label.

`Compute the matrix product AB. Data: A=[[…],[…]] (2×3), B=[[…],[…]] (2×2)`
with the answer `rejected:incompatible_dimensions` (55 of seeds 1-400). The
template program printed the label from a literal branch (N-35); a program
that only computes cannot print a label the question never names. Fix: the
`matmul` op refuses the undefined product and the lane is `none`; the
generator should draw a defined product of an edge shape (R1: reported).

### N-122. A value written into a proof slot that no answer mark reads (W-LA, my own mistake)

**Tag: impossible by construction** (op path). Mechanism: `ops/lean.py` `_fill_proof_slots` refuses proof values no slot takes, and a value or pattern op writes its proof values inline.

A first draft of the verdict ops wrote computed values into `?k` proof
slots. For a value or pattern outcome the answer marks read only the
statement holes, so the slot was filled but never weighed, and
`_fill_proof_slots` refused the extra values. Fix: a value or pattern op
writes proof values inline; `?k` proof slots are for claim ops, whose marks
read them (`claim_proof_hole`).

### N-123. A slot that reads another number of the same value (27.14, 27.2 beside; W-VD)

**Tag: still possible.** Back in by: an op that references a wrong `nN` whose value equals the right one on every draw passes the kernel; only a test on an instance where they differ sees it.

The 27.14 template bound q's y to `#4=s2`, which is p's y; every draw of seeds 1-400 has a horizontal line, so the
two agree and the kernel accepted 400 records. The 27.2 beside lanes read `#5=s3` (foot) and `#4=q2` (midpoint) the
same way. A kernel pass does not show that a slot reads the right number. An op reads each number by its own
reference (`nN`) and is tested on an instance where the numbers differ. Caught by: writing the ops (T-606).

### N-124. `decide` over a type too large for the kernel (15.8, 15.18; W-VD)

**Tag: impossible by construction** (lint). Mechanism: L52: kernel time over 10,000 ms fails (a ruled lane only may raise its own budget, `KERNEL_BUDGET_LANES`).

`decide +kernel` over `Equiv.Perm (Fin 8)` (40,320 permutations) did not finish in 90 s on the 3070, and the
disjointness of ten pairs in `Finset (Finset (Fin 20))` did not finish in 120 s. Count through a Mathlib lemma
(`Equiv.Perm.card_of_cycleType`), or state the objects in a type `decide` checks fast: ordered pairs `(a, b)` with
`a < b` in `Finset (Fin 20 × Fin 20)` decide in under a second. An image-of-an-injective-map witness proved by lemma
also checks, but its 25 proof lines made the record 795 SmolLM2 tokens. 15.9 rook placements have no such lemma:
`Equiv.Perm (Fin 7)` took 14-33 s, `List.permutations` does not reduce in the kernel, and the lane keeps its closed
form. Measure the largest draw before you ship a `decide`. Caught by: the kernel time cap and lint L52 (T-608, F-8).

### N-125. A test whose instance has the property the code assumes (15.3; W-VD, my own mistake)

**Tag: still possible.** Back in by: process: a test instance that has the property the code assumes; only a mutation run sees it.

Every draw of `lattice_paths_between` starts at (0,0), so a mutant that wrote x₁ for x₁ − x₀ passed every pinned
draw. A test must hold an instance the generator never draws, where the assumption fails. Caught by: the mutation
run (`mutate15.py`).

### N-126. A coverage test over a registry another module also fills (W-VD, my own mistake)

**Tag: still possible.** Back in by: process: a coverage test over a shared registry; no check.

`lean_proof.VERDICTS` holds the verdict ops of `lean_counting.py` too, so the bands 24-27 test "the pins cover every
op" failed when band 15 added its ops. A test over a shared registry filters by the defining module. Caught by: the
test run in the merged tree.

### N-127. One shape key is not one lesson (W-B2)

**Tag: still possible.** Back in by: process: grouping by shape key; no check.
`print(147 - 592)` for the question `147 + (−592)` has the shape `print(# - #)`, the same as a plain subtraction, but the
program folds the sign: a transformation, not a copy. Group or split stages by what the program does, not by the shape key.

### N-128. "One stage" is not "collapsed"; check that the held-out batch reaches every member (W-B2)

**Tag: impossible by construction** (test). Mechanism: `tests/curriculum/test_tool_groups.py::test_held_out_rows_score_every_group_at_every_eval` fails with the old round-robin walk.
Band 2's tool stage was one stage that drew 52 members uniformly, so every digit rung kept a full share. Its held-out rows
walked the members round-robin from member 0 under a 25-row batch, so 27 members were never scored and graduation could not
see them. Check the draw shares and the held-out reach of a bundle, not its stage count.

### N-129. A claim value parked in a `have` (24.17, 24.18, 24.20; F-1)

**Tag: still possible.** Back in by: the `?k` proof-slot path (`LeanBuilt.proof_values`, rule `claim_proof_hole`) still exists with no op user after F-1; a new claim op or a raw Lean lane can park the value there.
The old bodies computed `21609` in a `have` and used it only by name in a no-op `rw`/`▸`, so the answer weight sat on a copy.
State the evaluated target in the theorem statement; the weight then sits on the value the statement claims.

### N-130. A claim hole that nothing pins (24.20; W-F1)

**Tag: impossible by construction** (op path). Mechanism: a claim op computes each value from the question and refuses a guess that differs (`value_disagrees`, `ops/lean.py` `_claim_holes`).
`n ^ 2 ≥ 21608` passes the kernel as well as `n ^ 2 ≥ 21609`. A claim has no uniqueness theorem, so the op computes the value
from the question and refuses any other guess.

### N-131. A question that names neither relation of a two-lane surface (27.2, 27.3; D-72)

**Tag: still possible.** Back in by: a generator question that names neither candidate relation; the D-72 repair fixed 27.2 and 27.3, and no detector sees the class.
The statement claimed "between" or "on the line" and the question named neither, a hidden choice. Name the candidate
relations in the question and let the coordinates decide; naming the true one would make the answer a copy.

### N-132. An instance family degenerate along one axis (27.14; D-72)

**Tag: still possible.** Back in by: a generator instance family that is degenerate along one axis; no check.
All 400 draws were horizontal lines, so the verdict could be read off one coordinate. Sample the directions.

### N-133. A collision gate with no power reads as clean (W-F1)

**Tag: still possible.** Back in by: process: a collision gate read as clean when no question repeats; no check.
When every question is new, 0 collisions says nothing. Decide each answer from the question text by an independent route.

### N-134. A cap that reads the answer (W-GRP)

**Tag: impossible by construction** (op path). Mechanism: `lane_spec.compile_predicate` refuses the name `a` in every lane predicate (L66, L82), so no cap can read the answer.
Capping response digits filters on the answer and teaches a false rule ("3x3 products stay below 10^5"). Put the cap on the
question's operands; the response bound follows from them.

### N-135. A lane a cap empties keeps its block (W-GRP)

**Tag: impossible by construction** (lint). Mechanism: L66 fails a predicate that fires on every draw of its lane (the lane is empty: `none` or `beside`).
A predicate that drops every draw leaves a dead `record` lane. Set the lane `none` and remove its block and its records.

### N-136. An AFTER admission without `--stages` (W-GRP)

**Tag: still possible.** Back in by: process: an admission run without `--stages`; no check.
Admission skips a stage that has no lane block, so its rows vanish with no reject code. Run BEFORE and AFTER with the same
`--stages` list.

### N-137. A hypothesis the proof never reads (9.7, 9.13, 71.3, 71.5; W-WARN)

**Tag: impossible by construction** (admission). Mechanism: as N-15: `lean_response_not_empty` and L50.
Lean prints `Variable name h1 is not explicitly referenced`, and R-1 trains that output as the response. Make the proof
read the hypothesis (71.3 now also states the consequence the bound buys, `∀ n ≥ N, |a n| < 1/m`, which uses `h1`), or
drop it when nothing needs it (9.7, 9.13). Never silence the linter. L50 and `lean_response_not_empty` refuse such a body.

### N-138. A shared verdict template whose hypothesis only one polarity reads (9.2 same-side; W-WARN)

**Tag: impossible by construction** (admission). Mechanism: a body that warns is refused `lean_response_not_empty` (L50 in the lint), so the shared template cannot ship the warning. The tempting fix, dropping the hypothesis from one polarity only, lets the statement predict the verdict (B-14); no check sees that, only a hand read.
`B ≠ C` was needed by the "parallel" proof only, so every "not parallel" body warned. Dropping it from one polarity
would let the statement predict the verdict (B-14). Drop it from both, and let the proof that needed it handle the
degenerate case: with `B = C` the same-side hypothesis puts A and D on one ray from B, so the lines coincide.

### N-139. Removing a restated fact can break the tactic that read it (16.25 F-9; W-L2)

**Tag: still possible.** Back in by: proof editing; only the kernel run after the edit sees it.
Dropping the `have` that restated set membership left `nlinarith` with nothing it could read. Name the meaning where
the hypothesis enters instead: `intro (h1 : eq)`.

### N-140. A bounded search that reuses the solution's name (16.14, 23.9 Pell; W-L2)

**Tag: still possible.** Back in by: naming in a proof; review only.
`∀ y < y0` beside the solution `y` is legal Lean but shadows the solution for the reader. Name the search variable `k`.

### N-141. A test pinned on a real draw that a generator change no longer draws (5.9.3; W-SM)

**Tag: still possible.** Back in by: process: a test pinned on a draw a generator change removes; no check.
`test_transcribe.py` pinned the residue `constant-assigned` on 5.9.3 seed 1 (`p = 99, π = 3.14`). After the
2026-10-05 ruling 5.9.3 writes π as a symbol, so the draw lost the span and mutation M27 had no test left to kill it.
The test now transcribes the pre-ruling question text and says why. When a generator changes, grep every test pinned
on its draws and re-run the mutation that test kills.

### N-142. A function-call constant with a stated value is read as an equation (5.9.3 √3; W-SM, open)

**Tag: still possible.** Back in by: open: `transcribe.py` reads `√3 = 1.73` as an equation; no lane reads that span today.
`r = 99, √3 = 1.73` parses as a false equation between `sqrt(3)` and `1.73`, not as residue `constant-assigned`
(that fires only on a `const` token such as π). No op lane reads this span today (the √3 lane is `beside`). A value
given for a constant expression is residue, like `π = 3.14`; the fix belongs in `transcribe.py` with a mutation.

### N-143. A loop fixture that breaks a different rule first (W-SM)

**Tag: still possible.** Back in by: process: a fixture that breaks another rule first; no check.
The first positive fixture of the search-loop check also failed L28 (a name read once), so "no problems" failed for a
reason the test did not name. Assert the positive fixture has no problems first; derive each negative by one edit.

### N-144. A family file edited while its lint runs (W-SM)

**Tag: still possible.** Back in by: process: a family file edited while its lint runs; no check.
The lint parses lane blocks at the start and reads the `Largest admitted record` lines at the end; prose added in
between moved every later fence, and L92 failed on lanes nobody changed. Freeze the files (md5 before and after) for
every gate run.

### N-145. Answer weight on a run copied from the hypotheses (71.14, 32.5, 16.11; W-PD)

**Tag: impossible by construction** (op path). Mechanism: the parting point is one character (`record_format.lean_answer_marks`, STYLE §5.3), so no copied run is weighed.
The parting rule weighed the whole first run where two outcomes differ. 71.14 "diverges" weighed
`(8 / 2 : ℝ) - 0 / 1 = 4 ∧ ¬ ∃ x : ℝ,` (31 SmolLM2 tokens, copied from h1 and h2), 32.5 weighed the whole
set `{(x, y) : ℚ × ℚ | -2 * x + 0 * y = 6}` (28 tokens) and 16.11 weighed `¬ ∃ r : ℕ,` (10 tokens). At 10-15x
weight that teaches the copy. Weigh only the token where the lines part (` (`, ` {` `(`, ` ¬`); the rest is
forced by it.

### N-146. A witness line that contradicts the line before it (38.x inverses; W-R2)

**Tag: still possible.** Back in by: a DSL trace line that contradicts the line above (a generator defect, DSL channel); no tool-record check reads DSL traces.
The old 38.x trace printed `0∉ row x` right after an eval line that showed 0 in that row, on 17 of 34 inverse draws.
A trace line must follow from the lines above it. Print the failing set (C, E, N) the check computes.

### N-147. A degenerate filter applied after the draw (34.3; W-R2)

**Tag: still possible.** Back in by: a generator that filters degenerate instances after the draw; no check.
Rejecting degenerate formulas after drawing them skewed the answer: trues=3 on 41% of draws. Draw the answer class
(the count) first, then build an instance for it, and reject degenerate instances inside that loop.

### N-148. A claimed name that decides the verdict (34.3; W-R2)

**Tag: still possible.** Back in by: a generator whose question names the verdict; no check.
The variant name ("contrapositive") fixed the verdict on 388 of 400 draws. A name in the question is a claim to
check: draw the verdict first, about 50/50 for every name.

### N-149. `not X != Y` for the negation of an xor (34.3; W-R2; fixed in the printer, W-NB)

**Tag: impossible by construction** (op path). Mechanism: the op compiler prints every program through `canon_printer`, which keeps the parentheses of a comparison under `not` (`CanonPrinter.visit_UnaryOp`); L21 holds records and raw-lane fills to the same print, and `tests/tool_records/test_canon_printer_not_compare.py` fails under the old rule.
The canonical printer dropped the brackets `ast.unparse` drops, so `!(A^B)` printed `not (not P) != (not Q)`
(boolean-logic.md:199). Python reads it as `not ((not P) != (not Q))`, which is right, but a reader sees
`(not (not P)) != (not Q)`. The worst case was `not (P <= Q) <= R` for `not ((P <= Q) <= R)`. Fixed
(maintainer 2026-10-06): a comparison under `not` keeps its parentheses, and every other operand of `not` prints as
before. Census: 147 of 109,566 admitted Python bodies changed (all 34.3, 147 of its 362 rows) and 5 of 1,958
Python exemplars; every one parses to the same tree and prints the same stdout. The proposal called this an
L94 change; the rule that checks the print is L21 (L94 is the API manifest).

### N-150. A per-draw tool pick with a bare question still collides (T-012; W-ID)

**Tag: impossible by construction** (admission). Mechanism: a dual-lane question ends with its tool's identifier line (`core.record_format.tool_question`; L12 fails a dual lane whose question lacks it), and admission's collision gate refuses one question with two targets (`collision`).
Picking one tool per draw did not stop collisions: the same bare question repeats across seeds, once per tool
(3,858 rejects in 601 groups, every group with both tools). Measure collision groups by bare question before choosing
a fix. The fix is a fixed identifier line on dual-lane questions (`Use Python.` / `Use Lean.`).

### N-151. Fixed question text with a digit or a reader symbol (T-012; W-ID)

**Tag: still possible.** Back in by: fixed text added to a question; no check reads it for a digit or a reader symbol.
`Use Lean 4.` would add a number that the grounding checks (L29, L30) and the number readers take in. Fixed text
added to a question has no digit and no `$`, `=`, `:` or bracket.

### N-152. A test that asserts a guessed count instead of the property (T-012; W-ID, my own mistake)

**Tag: still possible.** Back in by: process: a test that asserts a guessed count; no check.
"The single-tool run admits more than the key's Python half of 30 seeds" failed because the lane draws only 7 of the
30 seeds. Assert the property itself (some admitted seed is a Lean pick), not a count you estimated.

### N-153. Shrinking the instance of a record whose proof has a fixed length (15.19; W-15)

**Tag: still possible.** Back in by: process: shrinking an instance without measuring tokens per size; no check.
15.19 records were 1,022-1,027 (`not possible`) and 531-534 (`possible`) trained tokens at every board size, because
neither proof depended on the board. A smaller board moved no row under 512. Measure tokens per instance size before
shrinking. The fix was a proof that scales with the instance (the scan's domino list) and a shorter argument (the
±1 colour sum through `Finset.sum_biUnion`); 400 rows over 512 -> 0.

### N-154. A lane kept as an arithmetic shadow only because of kernel time (15.9 rook; W-15)

**Tag: still possible.** Back in by: a lane that states the solver's closed form because the honest count is slow; 15.8 `tree_colorings` still does (accepted debt).
The rook lane stated the solver's closed form because `decide` over `Equiv.Perm (Fin 7)` takes up to 22 s. The
honest count, a verdict cache keyed by the exact body (`lean_batch.VerdictCache`) and a lane-only `kernel-budget:`
cost about 20 s once per distinct statement (24 statements in 90 rows), and the record no longer trains the closed
form as the answer to a counting question.

### N-155. A one-item set after `=` read as an equation (65.1 `D={4}`; W-TR, found in the transcriber)

**Tag: impossible by construction** (test). Mechanism: the transcriber reads a brace group after `=` as a set (`FiniteSet`), and its mutation is killed by `tests/tool_records/ops/test_transcribe.py`.
At HEAD the transcriber read `$D={4}$` as `Eq(D, 4)`: a brace with no comma was a group, so `{4}` was the number 4.
97 spans of 65.1 and 65.6 had this reading and passed `verify_span`, because the round trip of a wrong reading is
still exact. A brace group right after `=` is a set (`FiniteSet(4)`), and `D = S` names it. Check a reading against
the meaning of the math, not only against its own print.

### N-156. A gate that crashes on the stages it was never run on (8.4; W-TR)

**Tag: still possible.** Back in by: process: a reader gate run on fewer bands than its lanes reach; no check.
The transcriber gate had only been run on bands 2-6 and pilots. Over bands 7-84 it crashed twice in 8.4: a list
holding a divisibility (`$5^6\mid 7^2140,625^1$`) reached the printer, and `$67,228^34^2$` built a 18,539-bit
integer whose str passed Python's 4,300-digit limit in a detail string. Run a new reader's gate on every band its
lanes can reach before claiming a census, and keep detail strings bounded.

### N-157. A domain written in brackets is not yet an interval (W-TR)

**Tag: impossible by construction** (op path). Mechanism: the transcriber reads `[a,b]` as an interval only after `\in`, after the cue `interval`, or under `declare: pairs=interval`; else it is residue `pair-or-interval`, and a reference to it is the reject `unreadable_span`.
`[a,b]` is a closed interval in 65.3 and 65.5, a list or a vector in other bands, and a commutator in band 33. The
transcriber reads it as `Interval(a, b)` only after `\in`, after the prose cue `interval`, or under the lane's
`declare: pairs=interval`; otherwise it is residue `pair-or-interval`. An op that needs an interval states the
declaration in its lane, never guesses it.

### N-158. A test reference that finds a span by its residue (W-TR, my own mistake)

**Tag: still possible.** Back in by: process: a test that selects a span by its residue; no check.
`test_lean_builders.py` and `test_lean_recipes.py` located the domain of 13.4, 65.x and 66.5 questions as "the
residue span that starts with `[`" or "the residue span that holds `{`". When the transcriber learned to read those
spans, 11 tests failed with an unpack error, although no record changed. I found them only in the full REG run,
because I had run only my own test files during the change. Run the whole REG suite after every change to a reader,
and select a span by its kind and text, not by the fact that it was unreadable.

### N-159. Two factors with no product sign, or a two-digit exponent with no braces (8.4, D-75; W-GEN)

**Tag: still possible.** Back in by: a question template that writes `{a}^{b}{c}^{d}` or `^{n}` with a multi-digit
`n` outside braces; tests/generators/test_repairs_d73_d74_d75.py checks 8.4 only.
`$26,411^19^1$` was 26,411¹ · 9¹, and `5^10` renders as 5¹ followed by 0: the visible number was not the instance.
Write `\cdot` between factors and `^{...}` on every exponent.

### N-160. A premise that no step uses (23.12, D-73; W-GEN)

**Tag: still possible.** Back in by: a template that states a given the derivation never reads; no check.
23.12 stated `x==2 mod 5, x==3 mod 7` and asked for `3^99 mod 35`; the CRT pair did nothing. Every given must feed the
derivation (here: the CRT residue is the base of the power).

### N-161. A shared template that names techniques its lane does not use (23.12; W-GEN)

**Tag: still possible.** Back in by: a template shared across lanes that lists every lane's techniques; no check.
"Assemble valuation, residue, descent, or CRT leaves" named four techniques and used one. Name the lane's own.

### N-162. A test that pins a live defective draw as its fixture (test_transcribe.py; W-GEN)

**Tag: still possible.** Back in by: process: a test that draws a generator to get a known-bad string; no check.
Three transcriber tests drew the glued 8.4 questions to test residue handling; fixing the generator broke them for
the wrong reason. Pin the literal question string instead.

### N-163. Widening a lane that Lean proves by checking every case (band 15, D-74; W-GEN)

**Tag: still possible.** Back in by: a `decide` statement over a range widened without a kernel measurement; L52
catches only rows over the budget.
Measure kernel time per size on the 3070, exclude Lean draws above the cap, and keep the excluded share under half
(STYLE §6.4). If the cap still leaves the lane with few questions, the statement needs a form that does not check every
case.

### N-164. A per-lane `degenerate:` formula on a pooled block (6.2.5; W-CAP)

**Tag: still possible.** Back in by: a `degenerate:` line written for one lane of a block that holds several; L66
sees only the draws the lint samples.
A `degenerate:` line applies to every lane of its block. 6.2.5's block holds 9 FOIL lanes, so its cap is one
predicate that is exact for all of them.

### N-165. ` / ` between two `\frac` fractions read as anything but a division (3.11.x; W-CAP)

**Tag: still possible.** Back in by: a predicate that tests only `÷` or `\div`.
`$\frac{4}{635} / \frac{9}{843}$` divides. A predicate that reads only `÷` sizes the product instead and keeps an
over-cap row.

### N-166. A predicate that indexes `n` without padding (6.22.4, 6.17.1; W-CAP)

**Tag: still possible.** Back in by: `n[i]` on a template that can drop a coefficient (`t²`, `(x)`); the
predicate raises and L66 fails, so the lint catches it only on a sampled draw that drops one.
Pad: `(n + [0])[i]`, `([0] + n)[-k]`.

### N-167. A question-only predicate tested only on the seeds it was written from (6.17.3; W-CAP)

**Tag: still possible.** Back in by: process: no held-out check.
6.17.3 seed 401 writes the factor `x(...)`, a form no seed of 1-400 has, and the first cap predicate missed it.
Check a new predicate on held-out seeds (401-1200) before admitting.

### N-168. Lanes that share every template, each with a constant answer (8.4, D-76; W-D76)

**Tag: still possible.** Back in by: a generator that draws the instance from the answer's side without a fair side
draw; the answer-distribution scan reports it, nothing refuses it.
8.4's three threshold lanes shared one question surface and answered yes, yes, no on every draw: "yes" was right 2
times in 3 without computing. A balanced offset around the target is not enough either: the target's size still
predicted the verdict 57.9% of the time. Draw a fair side after the target, then draw the instance inside that side's
window, and measure what the visible numbers alone predict.

### N-169. A host example in an API plan that is not a drawn question (api-stage-map `sympy.Min`; W-API)

**Tag: still possible.** Back in by: a plan row written from the stage name; no check.
The plan put `sympy.Min` in 65.5 and 66.4, but 0 of their draws (seeds 1-400) ask a minimum that `sympy.Min`
computes; it lives in 66.3 as a clamp. Draw the stage and quote a real question before naming a host.

### N-170. A test that reads a family record by seed alone after its lane becomes dual (66.3; W-API)

**Tag: still possible.** Back in by: `exemplars_of(stage, lane)` without a tool filter.
When a lane becomes dual, about half of its old record seeds draw the other tool (66.3 seed 1 became a Python record),
so `test_lean_recipes.py` read the wrong block. Read records by (seed, tool).

### N-171. A library object used as a printer for a rule done by hand (6.9.x `power_rule`; Q-PY audit W6, W-LIBFIRST)

**Tag: still possible.** Back in by: an emitter whose library call does no step of the work (the N-10 class); parity
compares values, not routes. Review only.

"Simplify product-rule $3^{2} \cdot 3^{6}$" (DSL answer `3^{8}`). The op `power_rule` printed
`sympy.Pow(3, 2 + 6, evaluate=False)` (the exponent rule done by hand in the program text) or
`sympy.Pow(3, sympy.multiplicity(3, 3 ** 2 * 3 ** 6), evaluate=False)` (the value computed, then the exponent read
back from it): 1,200 admitted rows of 6.9.1-6.9.4. `Pow(..., evaluate=False)` printed the power; it computed nothing.
No sympy call applies an exponent rule to a numeric base and keeps the power: `powsimp`, `powdenest`, `simplify`,
`combsimp` and `factor` all turn `Mul(Pow(3, 2, evaluate=False), Pow(3, 6, evaluate=False), evaluate=False)` into
6561, and `expand_power_base`/`expand_power_exp` return it unchanged (sympy 1.14.0, measured 2026-11-07).
- Wrong: a skilled user does not write `evaluate=False` to compute; the record teaches a printing switch as if it were
  the exponent law, and the law itself is literal arithmetic on the exponents.
- Fix: the 12 lanes (power_of_power, product_rule, quotient_rule of 6.9.1-6.9.4) are `none` for Python; the DSL pass
  teaches the rule. `power_rule` is retired from `ops/arith.py`. Rejected: keeping the exponent emitter alone (the
  same printer use); printing the value (N-42: the answer is the power).
- Found: Q-PY audit W6 (2026-11-06). Caught by: hand read only.

### N-172. A library call outside its contract, repaired by hand (`crt_merge`; Q-PY audit W6, W-LIBFIRST)

**Tag: still possible.** Back in by: an emitter that calls a function on inputs its docstring excludes and fixes the
output after; parity passes because the repair is right. Review only.

`c = sympy.ntheory.modular.crt([22, 6], [7, 5])` then `print((c[0] % M, M) if c is not None else 'no solution')` with
`M = math.lcm(22, 6)`: 345 admitted rows of 16.7, 16.9, 16.23 and 23.13. `crt` assumes pairwise coprime moduli; for
moduli that share a factor it may return their product and an unreduced residue (`crt([8, 12], [0, 4])` is
`(64, 96)`; on the admitted rows, 4 of 345 crt results had a modulus other than the lcm and 2 a residue `% M`
changed). So `% M` was not redundant, and dropping it would print wrong answers; the program was teaching the wrong
function. `sympy.ntheory.modular.solve_congruence((7, 22), (5, 6))` returns `(29, 66)`: the least residue and the lcm,
or None.
- Fix: `crt_merge`/`crt_merge3` emit `crt(...)` as it returns only for pairwise coprime moduli (then its modulus is the
  lcm and its residue the least one), and `solve_congruence(...)` for any moduli (no branch where the moduli are
  coprime, since the system then always merges). The search over one lcm is gone: the question asks for the class,
  not for a search. 23.14 `crt_then_power` still writes `crt(...)[0] % math.lcm(...)` on coprime moduli (left for a
  later wave).
- Found: Q-PY audit W6 (2026-11-06; its "drop the redundant step" was measured false, W-LIBFIRST). Caught by: hand
  read only.

### N-173. A slice that stands for a missing member, and scans where the call exists (Q-PY audit W6, W-LIBFIRST)

**Tag: still possible.** Back in by: an emitter written around a name the API manifest does not keep, or a search an
emitter writes beside a library call. Review only.

- 42.4 and 20.4 `cycle_colorings` printed `sum((sympy.Matrix(...) ** n)[::c + 1])`, the diagonal as a flat slice,
  because `.trace` was not a kept member. Fix: keep `.trace` (B5) and print `(...).trace()`. Ask for the member
  before writing around it.
- 26.15 `smallest_prime_factor` scanned `sympy.primerange(N)` and `itertools.count(2)` with `sympy.isprime` for the
  least prime divisor; `sympy.primefactors(N)[0]`, `min(sympy.factorint(N))` and `sympy.divisors(N)[1]` return it.
  Fix: the two scans are gone.
- 17.3 `subset_count` listed 2^n tuples of `itertools.product(range(2), repeat=n)`. Fix: the counting calls
  (`math.comb`, `sympy.binomial` sums) lead, and the lane keeps one enumeration, `sympy.subsets` (its ruling-6 host;
  the question offers "direct counting"), marked as such in the family file.
- 6.15.1/6.15.2 fitted `sympy.interpolate` through listed terms to read one term of a line (286 rows). Fix:
  the definition a1 + (n - 1) d, and `sympy.summation(a1 + (k - 1) * d, (k, 1, n))` over a declared index k.
- Rule (orchestrator, 2026-11-07): the library call is the main emitter; a lane keeps at most one brute-force
  variant, only where the question asks for the enumeration, and the family file marks it.
- Found: Q-PY audit W6 (2026-11-06). Caught by: hand read only.

### N-174. An op emitter that consumes a given (8.3 `gcd_on_class`; Q-PY audit, W-OPFIX)

**Tag: impossible by construction** (op path). Mechanism: `compile.given_numbers` ignores an argument's number in
an emitter's `Prog.consumed`, so a program that drops it fails L30 (admission, lint, parity); the one exception is a
parameter the op declares `determined`, which `test_determined.py` checks by moving its value.

`print(math.gcd(1 + 96, 1 + 99))` for "Find the fixed gcd of $n+96$ and $n+99$ when $n \equiv 1 \pmod{3}$" (251 rows
of 8.3). The emitter listed the modulus 3 as consumed, so L30 passed; the program checks one member of the class and
is right only because m = b − a in every draw. STYLE §4.3 had rejected this form in v2.1.
- Fix: one period of the class, `g, = {math.gcd(n + 96, n + 99) for n in range(1, 3 * (99 - 96), 3)}` / `print(g)`
  (the unpacking raises unless the gcd is the one value the question says is fixed); the verdict compares that set
  with `{g}`. Its parity draws classes whose gcd is not fixed, where the representative answers wrong.
- Found: Q-PY audit (2026-11-06). Caught by: hand read; now L30 and `test_determined.py`.

### N-175. A set printed as `EmptySet` where the question names the label (16.1, 16.24; Q-PY audit, W-OPFIX)

**Tag: still possible.** Back in by: a set op whose question says "answer no solution" and whose lane reads the
label as the empty set (`read: no solution => EmptySet`). Review only.

"List every pair (x, y) of integers with 0 <= x <= y and x^2+y^2=33; answer no solution if there is none" printed
`EmptySet` (184 rows of 16.1 and 16.24), while 16.21, 16.23, 16.25 and 23.13 print `no solution`: one label, two
print forms in one band, and a response that is not the word the question asks for.
- Fix: `S = sympy.FiniteSet(...)` / `print(S if S else 'no solution')`, lane `type: no solution => label`. A lane
  whose question asks for a solution set and never names the label (16.10 `inverse_blocked`) keeps `EmptySet`.
- Found: Q-PY audit (2026-11-06). Caught by: hand read only.
