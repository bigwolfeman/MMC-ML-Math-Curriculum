# Tool-record style standard

Status: normative, version 3.0 (2026-10-06). Authors: W-701 (v3.0 final), S3-2D (v3.0 draft), orchestrator (v2.8), H4 (v2.7), B35 (v2.6), orchestrator (v2.5), C0 (v2.4), LET (v2.3), S22 (v2.2), A1b (v2.1), A1 (v2), Standardizer (v1). Owner: the maintainer.

Read [DESIGN-GUIDE.md](DESIGN-GUIDE.md) with it: the record shape ruled on 2026-09-29 (XML-parameter tool call, `<tool_response>` as the answer target), what an op guarantees, the design procedure, and the positive and negative examples.

**Version 3.0: op lanes are the norm (Spec 03, maintainer ruling 2026-09-29: "stop
building stages, build a metaprogramming layer").** A lane block states what
to compute (`op: expand(m1)`), and the op compiler writes the program or the
Lean statement and proof (§8.5). A raw template lane (a program or signature
template with `bind:` lines, §8.4.2-§8.4.5) is the escape hatch. It stays legal
only under these rules: a raw Python lane states `why-raw:` (the op it misses)
in every family file headed `Op lanes: migrated`; every raw Python lane key is
a row of `docs/specs/03-tool-program-compiler/raw-lanes.tsv`, and L100 fails a
key the ledger does not list, so the count per band may only go down. Measured
on 2026-10-06 (W-701, HEAD `5186f22`, `lint_records.py --no-lean --no-coverage`
over every family file): raw Python lanes per band, in the run / in the
ledger: band 6 12/12, band 8 5/5, band 15 13/13, band 16 3/3, band 20 5/5,
band 31 1/1, so 39 raw Python lane keys in 25 blocks, each with `why-raw:`,
beside 838 op-lane Python keys. Lean: 387 op-lane keys and 37 raw keys, of
which 36 are `beside` lanes (no admissible record) and one trains (15.8
`tree_colorings`, accepted debt, maintainer 2026-10-05). L100 and `why-raw:` cover
Python lanes only; a raw Lean lane has neither a ledger nor a required reason
(§8.5). 73 of the 86 family files are headed `Op lanes: migrated`.

The record a SmolLM2 run trains on is the Spec 03 §3.1 shape (question,
`<tool_call>` in the Qwen3-Coder XML-parameter form, `<tool_response>`, EOS).
Admission still stores the tag form of §2 beside it, and every rule of this
file that names a stored-form byte (`<|tool|>`, `<|A|>`) reads the stored
form (§2, §8.1, §9).

The paragraphs below, from "Version 2 changes", record what each 2.x version
added. They are history: they say where a rule came from, and §8.4 names the
parts that now govern raw lanes only.

This file is the contract for every tool record in `traces/`. It overrides the
13 pilot files and the parts of [Spec 02](../../02-track-b-curriculum-and-rl.md)
named below. Its sources are the maintainer's rulings of 2026-09-26 (R1-R9 and the three
rulings on REVIEW-1, vlt thread `trace-design`) and the findings of
[REVIEW-1](REVIEW-1.md). §0 maps each ruling to the rules that carry it out;
§13 maps each REVIEW-1 finding (v2), each phase-B finding (v2.1) and each
wave-2 proposal (v2.2), the letter slot (v2.3) and the API rulings (v2.4) to what changed.

The linter `scripts/trace_design/lint_records.py` checks every rule marked
**[lint]** by running it. A rule marked **[review]** has no mechanical check;
§10 lists them. Nothing in this file is advice: each rule says what a record
is, and a record that breaks one is a defect.

Version 2 changes the family-file format. Every Lean and Python lane now has a
` ```lane ` block (§8.4) that declares its template, its uniqueness proof and
its admission predicates, and the linter checks each record against it. A v1
family file fails the v2 lint until it is migrated (§12).
`lint_records.py --rules v1` keeps the v1 rule set for comparison only.

Version 2.2 makes the lane block the whole contract of a record. The block
says which question position fills each template slot (`bind:`), holds the
record's own tactic lines (`proof:`), and types the answer (`type:`,
`read:`); the holes are derived from the guess and the `open` line from the
notation table. One function, `lane_spec.fill_record_body`, turns a block, a
question and a guess into the record body. The record emitter calls it, and
the linter checks that every record in a family file is that fill byte for
byte (L83) and that the fill is right on every admitted draw of the coverage
seeds (L84-L86). A record header keeps only what names the record and its
instance (§8.1). §8.4.3-§8.4.5 hold the new keys; §12.2 the migration.

Version 2.3 lets a program name a symbol by the question's letter. A letter
slot `%k` in a template is bound to `vN`, the N-th letter of the question's
`$...$` spans (§8.4.2, §8.4.3), so `x = sympy.symbols('x')` becomes
`%1 = sympy.symbols('%1')` and the fill writes the letter the question uses.
A missing letter is a fill error. L93 checks that every sympy symbol is a
question letter, and the comparator type `lexpr` reads an answer in those
letters (§7). §12.3 has the migration, §13 the decisions.

Version 2.4 carries out the maintainer's API rulings of 2026-09-29 (§0). A Python
program may be non-unique: a `bind:` line may list program variants
(`alt=1|2|3`), the draw key (stage, lane, seed) picks one per draw, and the
linter fills and runs every variant on every admitted draw (§8.4.3). In the
substages of bands 15, 16, 20, 23, 31 and 35 a lane may have a Python block beside its
Lean block, and the draw key picks the tool (§6.1). The calls a program may
make are closed by a manifest, `configs/api_surface/manifest.yaml`, with one
entry per public name of the four modules; L94 fails a program that uses a
name the manifest does not keep, and `scripts/trace_design/api_coverage.py`
counts the distinct program shapes of every kept name (§4.2). §12.4 has the
migration, §13 the decisions.

Version 2.6 adds the structure slot. A question that states its data as a
bracket structure of names or numbers (`L=[a,e]`, `f=(a↦1,c↦1)`,
`E=[(a,c),(b,c)]`) had no slot: `%k` binds one letter of a `$` span and
`##k` a run of numbers. A slot `&k` in a Python template is bound to `dN`,
the N-th structure the question states, and the fill writes that structure
as a Python literal by a fixed table (§8.4.2, §8.4.3). In a `read:` template
a bare name in a list or map slot reads as a string (§7). L97 checks that
every `&k` holds a question structure and that every question structure
reaches the program. §12.5 has the migration, §13 the decisions. The
defaults of this version (names are strings, the sympy set API is not used
for sets of names, `[...]` fills a set) are the orchestrator's design of
2026-09-29; the maintainer accepted them on 2026-09-30 (Spec 03 R-4).

Version 2.7 adds the formula slot. A question that states a propositional
formula in the generators' notation (`φ=((!Q&Q)->(P|(!Q&P)))`) had no slot: a
formula has no numbers for `#k`, no `$…$` letters for `%k` and no bracket
structure for `&k`. A slot `~k` in a Python template is bound to `fN`, the
N-th formula the question states, and the fill writes the formula as a
Python expression over truth values 0 and 1 (§8.4.2, §8.4.3). L97 checks
formulas as it checks structures. §12.6 has the migration, §13 the
decisions. The design is H4's for the 34.3 pilot; the maintainer accepted its `->`
default (`<=`) on 2026-09-30 (Spec 03 R-3).

Spec 02 text this file replaces:

| Spec 02 | Replaced by |
|---|---|
| §3.3 "The header is never written by the model. The pool prepends it." | §5.1: the body starts with its own `import Mathlib` and `open` line |
| §5.2 prelude | §4.2: every program imports what it uses; there is no prelude |
| §5.3 pinned header `open Nat Int Real` | §5.1: open only for notation, from a fixed table |
| §5.2 "the result compared is the last printed line" | §4.4 and §7: exactly one line is printed, compared by value |
| §6.3 "The last line is `print(<query>)`" for every answer shape | §4.4: one print of the answer's natural value; multi-field answers print a tuple |
| §4.3 probe per generator | R7: per lane (§6.1) |
| §6.4 phrase bank (not built) | §2.1: no phrase since v2.8 (Spec 03 R-10, maintainer 2026-09-30). v2.0 to v2.7 used a bank of 45 Python and 42 Lean phrases (history, §2.1) |
| C-12 and §6.5 step 6 "Reject records over 512 tokens" (edited in Spec 02 in this change) | §9: a tool record is never rejected or truncated for length; over 512 tokens is a warning with the count |
| §7.3 "512 tokens for every record" (edited in this change) | §9: the 512 limit binds DSL records only |
| §3.2 the tool-record grammar (`<|tool|>` block, then `<|A|>guess<|/A|>`) as the trained record (v3.0) | [Spec 03](../../03-tool-program-compiler.md) §3.1: the trained record is the question, the XML-parameter `<tool_call>`, the `<tool_response>`, EOS. §2 here is the stored form admission writes beside it |
| §6.3 one compiler from the generators' typed IR (B-09), and work packages P-04/P-05 (v3.0) | §8.5: the op compiler over a question transcriber (Spec 03 §3.2-§3.7, alternative C of its §6); no generator emits IR for it |
| §7.2 tool `<|A|>` content at weight 1.0 (C-08) (v3.0) | Spec 03 R-7 (maintainer 2026-09-30): the `<tool_response>` content weighs `answer_weight` (`trainer.tool_answer_weight: ${.answer_weight}` in `configs/trainer/seed_bf16.yaml`) |

## 0. Rulings and where they live

| Ruling | Rules |
|---|---|
| R1 never edit old stages; build corrected sibling stages | §6.3, §6.4, coverage status `beside` (L14, L19, L75) |
| R2 answers checked by value; no output-formatting code | §4.4, §7 (L24, L25, L36) |
| R3 guess = DSL answer in DSL notation, U+2212 minus | §3 (L08, L13); new sibling stages use §3.1 (L19) |
| R4 explicit imports, pure function of the content | §4.2 (L22), §5.1 (L40, L43, L48) |
| R5 tool variants at every size | §6.1 (no size cap), §9 |
| R6 Lean kinds value, claim, polarity | amended in v2: `polarity` is replaced by `verdict` (§5.3, L09, L56) |
| R7 Lean probe per lane | §6.1 |
| R8 every Lean template pins the value | §5.4: the uniqueness theorem `u`, kernel-checked per record (L57); controls become optional regression tests (L61-L64) |
| R9 over-512 records reported, never truncated | §9 (L91) |
| 2026-09-26 "old stages are never edited" (restated on REVIEW-1) | R1 above |
| 2026-09-26 proof tokens train at full weight (REVIEW-1 M-10 closed) | no rule here: Spec 02 §7.2 weights are unchanged for proof tokens (Spec 03 R-7 later changed only the weight of the response) |
| 2026-09-26 length never rejects a record | §9; Spec 02 C-12, §6.5 step 6, §7.3 edited to match |
| 2026-09-26 P3: the 16.17/23.6 `lte_invalid` sibling is a verdict lane with the labels `LTE applies` / `LTE invalid` (option a) | §6.3; the arithmetic-functions family file applies it (§12 v2.1 step 9) |
| M-9 (bands 9-30, tool and `none` lanes in one template group) | still PENDING (§6.1); v2.1 does not decide it |
| 2026-09-26 (orchestrator, REVIEW-2 B-1) the old 32.11 lanes are `beside`; no predicate reads the answer | §6.4, L66, L82 |
| 2026-09-27 (orchestrator, bands 2-6 build) a program names each symbol by the question's letter; a missing letter is a loud fill error, never a default (v2.3) | §4.3, §8.4.2 (`%k`), §8.4.3 (`vN`), §7 (`lexpr`), L93 |
| 2026-09-29 (the maintainer) R-A: the Python program of a tool record may be non-unique; DSL traces keep zero ambiguity (v2.4) | §8.4.3 program variants `alt=1\|2\|3`, L82-L85 |
| 2026-09-29 (the maintainer) R-B: every useful call of sympy, math, itertools and fractions gets at least 3 distinct program shapes (v2.4) | §4.2 manifest and shape, `api_coverage.py`, L94 |
| 2026-09-29 (the maintainer) R-C: number theory and counting are taught in Python (amends Spec 02 C-10) (v2.4) | §6.1 dual lanes in bands 15, 16, 20, 23, 31, 35 |
| 2026-09-29 (the maintainer) R-D: `sympy.solve(sympy.Eq(lhs, rhs), x)` is the canonical equation form; `linsolve` is kept (v2.4) | §4.2 manifest (`sympy.solve`, `sympy.linsolve` keep) |
| 2026-09-29 (orchestrator, B35 design; accepted by maintainer 2026-09-30, Spec 03 R-4) a structure the question states is bound whole by `&k` and filled as a Python literal; its names are strings, never sympy symbols (v2.6) | §8.4.2 `&k` and the fill table, §8.4.3 `dN`, §7 names in a `read:`, L97 |
| W1 2026-10-05 (the maintainer, Spec 03 W-GRP ruling (a)) a band-2 tool record's weighted response must be predictable in one step: a `degenerate:` cap on the question's operands drops the rest (one operation: an addend over 4 digits, or a product, quotient or remainder past 2-by-2 or 1-by-4 digits; several operations: an operand over 2 digits); a lane every draw of which is over the cap is `none` (§6.2). Amends R5 for band 2. The L66 floor is waived for the cap on 2.10, 2.10.2, 2.10.3, 2.11, 2.11.2, 2.11.3, 2.12, 2.12.2, 2.12.3, 2.12.4, 2.13, 2.17.2, 2.17.4, 2.17.5, 2.25, 2.29, 2.29.1, 2.29.2, 2.29.3 | §6.2, §6.4, L66 |
| W2 2026-10-06 (the maintainer, approval of the W-GRP GR-2 cap; Spec 03 W-CAP) W1 applies to bands 3-6: a tool record's response has no numeral (a maximal run of digits) over 5 digits. Each capped lane block has a `degenerate:` line that computes the response's size from the question's numbers and signs (§6.4, never `a`) and drops exactly the draws over the cap (no draw within it); a True/False or verdict response is not capped. 3.13 (in no schedule) is not capped: its question has some hundred operator and parenthesis structures. The L66 floor is waived for the cap on 4.7.3, 4.10.2, 6.10.3, 6.15.4, 6.20.1, 6.22.3, 6.22.4 | §6.4, L66 6.22.3 keeps 7 of 400 rows, 6.22.4 84: kept (maintainer 2026-10-06: "That should be fine as long as we keep some coverage. This will learn quickly and decisions we made for math doesn't apply."). |
| 2026-09-29 (H4, 34.3 design; `->` as `<=` accepted by maintainer 2026-09-30, Spec 03 R-3) a propositional formula the question states is bound whole by `~k` and filled as its Python expression; `->` is `<=` (v2.7) | §8.4.2 `~k`, §8.4.3 `fN`, §4.2 shape, §4.3 grounding, L82, L97 |
| 2026-09-29 (the maintainer, Spec 03 §1) stop building stages; build a metaprogramming layer and move every existing stage onto it (v3.0) | §8.5 op lanes are the norm; raw template lanes are the escape hatch (`why-raw:`, L99, L100) |
| 2026-09-30 (the maintainer, Spec 03 R-1) a Lean `<tool_response>` is the real kernel output, empty on success; the answer weight sits on the value in the statement | §5.3 "Answer weight of an outcome", §5.5 (L50; admission `lean_response_not_empty`) |
| 2026-09-30 (the maintainer, Spec 03 R-7) the `<tool_response>` content weighs `answer_weight` (overturns Spec 02 C-08) | no rule here: the trainer's weighter (`trainer.tool_answer_weight`) |
| 2026-09-30 (the maintainer, Spec 03 R-9) a decimal question prints the decimal | §4.2, §4.3 "Decimal answers", §4.4, §7 type `decimal` |
| 2026-09-30 (the maintainer, Spec 03 R-10) no tool phrase: the question is the draw's question | §2.1, L12 (L18 retired) |
| 2026-09-30 (the maintainer, Spec 03 R-11) stages that only add digits collapse into fewer stages | no rule here: the SmolLM2 schedules (`configs/runs/smollm2_r11_dsl_bundles.yaml`) |
| 2026-10-05 (the maintainer, Spec 03 T-012) a dual-lane question carries a tool identifier line | §2.1, §6.1, L12, L53 |
| 2026-10-05 (the maintainer, W-SM, band 35 and 6.12.2) a declared search loop in an op lane; yes/no verdicts of 35.3 and 35.11 print the bool; 6.12.2 prints two Decimals | §4.3 search-loop exception (L23), §4.4, §7 type `decimals` |

A ruling a lint rule may cite (v2.2: L66's floor, §6.4) is a row of this table
whose first cell starts with its id, `R<n>`, `P<n>` or `W<n>`, optionally after
a date. The linter reads the ids from this table and nowhere else.

## 1. Terms

- **Lane**: one value of the generator's `problem_type` within one substage. Coverage, tool choice, the template and the Lean probe are per lane.
- **Draw**: the instance of one generator of a substage at one sample seed, through the training path. A substage draws every generator it registers, and a draw is keyed by (stage, lane, seed) (§6.5).
- **Record**: the bytes of one training row of the tool channel, from the first question byte to EOS.
- **Body**: the text between the `<|tool|>name` line and the `<|/tool|>` line, exclusive of both newlines.
- **Guess**: the text between `<|A|>` and `<|/A|>`.
- **DSL answer**: the text between `<|A|>\n` and `\n<|/A|>` of the DSL record of the same instance, as `sample_stage.py` prints it.
- **Signature**: the `theorem t ... := by` line of a Lean body. **Statement**: the part of the signature after the binders' colon.
- **Hole**: the spelling, inside a Lean statement, of the value the model predicts.
- **Lane block**: the ` ```lane ` block of a family file that declares what is true of every record of one lane (§8.4).
- **Template**: the text of a Python body or a Lean signature with slots (`#k`, `?k`, ...) in place of the parts that vary per instance (§8.4.2).
- **Uniqueness theorem** `u`: the theorem the linter builds from a value record and its lane's proof, which states that no other hole value makes the statement true (§5.4).
- **Beside-stage**: a corrected sibling of an old stage (R1). The old stage is never edited.
- **Beside record** (`source: beside`): a design exemplar of a beside-stage. It is linted for form and it is **not admissible data** (§6.3).
- **Admissible record**: a `source: sampler` record. Only these can reach a shard.
- **Bind line**: a `bind:` line of a lane block: which question position fills each slot, for the questions its predicate selects (§8.4.3).
- **Fill**: the body a lane block emits for one question and its guess (§8.4.5). The emitter writes the fill; every record in a family file equals it (L83).
- **Outcome**: what a record's answer is: the value outcome `(value)`, a claim lane's `(claim)`, or one label of the lane's table (§5.3).
- **Stored form**: the record bytes of §2 (`<|tool|>` block, `<|A|>` guess), which admission writes as `record` and which the family files hold. Body and guess above are defined on it.
- **Trained form**: the record a SmolLM2 run trains on, the Spec 03 §3.1 shape, rendered from `question`, `tool`, `body` and `response` by `core.record_format.RecordFormat.render_tool` (v3.0).
- **Response**: the content of the trained form's `<tool_response>`: a Python program's exact stdout without its final newline, or a Lean body's kernel output (empty on success, R-1). Admission stores it as the row's `response`. It is the answer target of a Python record.
- **Op**: one entry of the op registry (`tool_records/ops/registry.py` for Python, `ops/lean.py` `LEAN_OPS` for Lean): typed parameters, a result type, its program shapes (Python emitters) or statement builder and proof recipe (Lean), a parity generator and a reference oracle (§8.5, v3.0).
- **Op lane**: a lane block with `op:` lines and no template (§8.5). **Raw lane**: a lane block with a program or signature template (§8.4.2-§8.4.5), the escape hatch (v3.0).

## 2. Record byte layout [lint L02-L07]

This section is the **stored form**: what admission writes as a row's
`record`, what a family file's record block holds, and what L02-L07 check.
The **trained form** is [Spec 03](../../03-tool-program-compiler.md) §3.1
(v3.0): `question`, then `<tool_call>\n<function=T>\n<parameter=code>\nB\n</parameter>\n</function>\n</tool_call>`,
then `\n<tool_response>\nR\n</tool_response>` and EOS, where `R` is the
response (§1). `RecordFormat.render_tool` writes it from the row's
`question`, `tool`, `body` and `response`; the pool first checks that
`question`, `tool`, `body` and `guess` rebuild the stored `record` byte for
byte (`datasets/tool_variants.py`), so the two forms cannot drift. The guess
of the stored form never reaches the trained form: the response replaces it.

A stored record is exactly:

```text
<Q>\n<|tool|><T>\n<B>\n<|/tool|>\n<|A|><G><|/A|><|endoftext|>
```

- `<Q>` is the question (§2.1). It contains no special token.
- `<T>` is `python` or `lean`, nothing else on that line.
- `<B>` is the body: at least one line, no blank line, no leading or trailing newline, no tab, no trailing space on any line, no special token.
- `<G>` is the guess (§3): one line, non-empty, no surrounding space.
- `<|endoftext|>` is SmolLM2's EOS, one token. Nothing follows it: no newline, no next record.
- There is no space and no newline inside `<|A|>...<|/A|>` other than the guess's own characters.
- One tool block per record (Spec 02 §3.2 rule 5).

**Two answer envelopes (REVIEW-1 m-6, decided: keep; stored form only).**
The trained form (Spec 03 §3.1) has no `<|A|>` span: its answer is the
`<tool_response>` content, read by `last_response_span`. In the stored form
the tool channel uses
`<|A|>G<|/A|>`; the DSL channel uses `<|A|>\nG\n<|/A|>`. The tool form is Spec
02 C-06, a maintainer ruling, so this file does not change it. The model knows the
channel before it reaches `<|A|>` (the `<|/tool|>` line precedes it), so the
two forms never compete at one position. An answer extractor must strip the
whitespace inside the span, so that it reads both envelopes the same way. The
grading extractor already does (`training/grading.py::extract_answer_from_tags`
uses `<\|A\|>\s*(.*?)\s*<\|/A\|>`; read in the code, not run here). Any new
extractor (admission, RL) follows the same rule.

### 2.1 The question [lint L12]

`<Q>` is the live spun DSL question of the instance, byte for byte. There is no
instruction phrase (Spec 03 R-10, maintainer 2026-09-30: "remove 'in python/lean'
from the prompts, just give the questions").

Consequence, accepted with the ruling: a question no longer says which channel
answers it (a DSL trace or a tool call). Choosing is RL's job (root CLAUDE.md
"Selection lives in RL"; the 2026-09-29 ruling that a Python program may be
non-unique). The trace SHAPE of a DSL record is still fixed by its question;
only the channel is not.

**Dual lanes: the tool identifier (Spec 03 T-012, maintainer 2026-10-05: "the
question needs an identifier").** The question of a record of a dual lane
(§6.1: one Lean and one Python block, the draw key picks the tool) is the
draw's question, a newline, and one fixed line that names the record's tool:

| tool | line |
|---|---|
| `python` | `Use Python.` |
| `lean` | `Use Lean.` |

`<Q>` = `question + "\n" + line`. One string per tool, never spun, never moved.
Every other record (a lane with one block, in any band) keeps the bare question.
Reason: a dual lane's question can repeat at another seed where the key picks
the other tool. With the bare question that one question had two records whose
next token differs at `<function=…>`, a non-unique target (THE PRETRAINING
CONTRACT), and the collision gate rejected both sides: 3,858 rows of bands 15,
16 and 23 admitted together (601 question groups, every one in two tools;
`ignored/spec03/w-id/measure-before.txt`, 2026-10-05). With the line, each question has one tool and one target. Choosing a
tool for an unmarked question stays RL's job; a single-tool lane gives the
model no choice to learn from the pretraining corpus.

The form follows public tool-use and prover data: an instruction after the
problem on its own line (Qwen2.5-Math TIR: "Please integrate natural language
reasoning with programs to solve the problem above, …"; Kimina-Prover: "Think
about and solve the following problem step by step in Lean 4."). Both lines were
in the retired v2 bank. The line has no digit (so not `Lean 4`), no `$`, `=`,
`:` or bracket, so no question reader (numbers, `vN` letters, `dN` structures,
`fN` formulas) changes on it; the emitter, the op compiler and the lane
predicates read the bare question. One function writes it,
`core.record_format.tool_question` (admission `base_row`, `make_record.py`,
lint L12 through `expected_question`); `bare_question` is its inverse. [lint
L12: a dual-lane record without its tool's line, and a single-tool record with
any line, fail; L53 keeps a template group on one tool set, so the line never
names a lane.]

A beside record carries the corrected question, with no phrase; a beside
record of a dual lane ends with its tool's line.

History: v2.0 to v2.7 placed one phrase from a bank of 45 Python and 42 Lean
phrases at a seeded position (lint L18 checked the bank). The bank and its rules
are in git at `a25720c` (this file, §2.1). `--rules v1` keeps the v1 interim bank
for old files only.

## 3. The guess [lint L08, L13]

v3.0: the guess is a field of the stored form (§2). The trained record has
no guess: its answer target is the response, the program's stdout (§1,
Spec 03 §3.1), which L85 and L95 hold to the guess's value and form.

The guess of an admissible record is the DSL answer of the same instance, byte
for byte, with each ASCII `-` that is a minus sign written as U+2212 `−`.

- **Minus rule.** A `-` stays ASCII when both neighbours are letters (`first-order`, `negative-D`) or when it starts `->`. Every other `-` is a minus sign and is written `−`. Checked against every DSL answer of the 13 pilot families in seeds 1-400: the rule separates all 191 U+2212 answers, the word hyphens and the arrows (`10->2`) with no exception.
- **Where the rule would guess (REVIEW-1 m-5) [lint L08].** The neighbour rule is fitted to today's answers, not to meaning: `x-y` (after a one-letter word) would stay ASCII, and `2-adic` (a digit, then a letter) would become `2−adic`. No current DSL answer has either shape (0 in seeds 1-400). The linter does not choose: a guess with a `-` after a one-letter word, or between a digit and a letter, fails L08 (`ambiguous hyphen`). If one appears, the case goes to the maintainer with the DSL's meaning; the rule is changed by a STYLE version bump, not by the family file.
- Thousands separators, labels, spaces, braces and verdict words stay exactly as the DSL writes them (`1,476`, `2,052.13`, `x = −5, −1`, `rank=2,nullity=1`, `no solution`).
- A beside record's guess is written in the canonical sibling notation (§3.1), not in the old DSL notation.

Reason: one answer surface per instance across channels, so `answer_acc` and
`cross/consistency` compare like with like, and the model learns one spelling
of each value (R3). Rejected alternatives, each used by a pilot: Python's print
form (`1476`, `205213/100`; multiplication 6, fractions C-9, nt-strategy C-12);
a canonical form that differs from the DSL for old stages (quadratic C-Q3);
ASCII minus (optimization C-3); the Lean literal (combinatorics K-13, geometry
C-11).

The guess is compared by value (§7), never by bytes, against the program's
output or the Lean hole.

### 3.1 Canonical notation for new sibling stages [lint L19]

R3 ties an old stage's guess to its DSL answer, so the tool channel inherits
the DSL's mixed notation: `63,144` is a number in one stage and a list of two
elements in another, a set is `{0, 1}` in one family and `\{0, 1\}` in another,
and the empty solution set has five spellings (REVIEW-1 M-5). Old stages are
never edited (R1). Every **new** sibling stage writes its DSL answer, and so
its guess, in this one notation:

| value | notation | example |
|---|---|---|
| integer | digits; groups of three joined by `,` when the absolute value is 1000 or more; U+2212 sign | `−1,476`, `980` |
| rational | `p/q` in lowest terms, `q > 1`, the sign on `p`; `p` and `q` as integers above | `−7/12` |
| tuple | `(a, b)` | `(3, −2)` |
| list, vector | `[a, b]` | `[1, 0, −1]` |
| matrix | `[[a, b], [c, d]]` | `[[1, 2], [3, 4]]` |
| set | `{a, b}` ascending by value; `∅` for the empty set | `{−1, 3}` |
| relation | `=`, `≠`, `≤`, `≥`, `<`, `>`; never `==`, `!=`, `<=`, `>=` | `x ≥ 2` |
| empty solution set | the one label `no solution` | `no solution` |

- The element separator is `, ` (comma and space) everywhere. A comma with no space after it is a thousands separator and nothing else. So `63,144` is one number and `63, 144` is two elements, in every sibling stage.
- No backslash anywhere (`\{0, 1\}` is `{0, 1}`).
- `scripts/trace_design/notation.py` is the reference: `render(value, type)` prints this notation from a typed value, and `notation_errors(guess)` checks the rules that apply to every guess, labels included. L19 runs `notation_errors` on every beside guess.

The sibling generators must emit this notation in their DSL answers; the
beside records in the family files are the exemplars they are built against.

## 4. Python

v3.0: these rules hold for every Python program, op lane or raw lane. In an
op lane the compiler writes the program (§8.5): the emitter supplies the
statements and the result expression, `compile.statement_problems` refuses
the §4.3 statement forms, and the op printer writes the §4.4 print. The lint
still checks every record of a family file against this section, op lane or
not, and L99 compiles every admitted draw of an op lane.

### 4.1 Layout [lint L20, L21]

The body is exactly its canonical print. The printer is
`scripts/trace_design/canon_printer.py`, a vendored copy of CPython 3.11.14's
`ast._Unparser` (Lib/ast.py lines 645-1725) with three changes: a call whose only
argument is a generator keeps one pair of parentheses (`any(x > 2 for x in s)`,
where CPython 3.11 prints `any((x > 2 for x in s))`; the doubled form is not
idiomatic Python and costs 2 tokens; Std-08, 2026-09-26); and a boolean chain
prints its comparison and `not` operands bare (`x < 1 and y < 2 and z < 3`,
`not q and not p`, where 3.11 prints `... and (z < 3)` and `not q and (not p)`)
while a boolean operation nested in another keeps its parentheses
(`p or (not q and p)`, `a or (b and c) or d`) (Spec 03, 2026-09-30; 78 admitted
34.3 bodies change, one record re-rendered); and a comparison under `not` keeps
its parentheses (`not ((not P) != (not Q))`, `not (a < b)`, where 3.11 prints
`not (not P) != (not Q)` and `not a < b`: Python reads both right, but a reader
closes the bracket after `not` first and reads `(not (not P)) != (not Q)`).
Every other operand of `not` prints as 3.11 prints it (maintainer 2026-10-06,
DESIGN-GUIDE N-149; 147 of 109,566 admitted Python bodies change, all 34.3,
and five 34.3 records re-rendered).

Because the printer is vendored, the canonical form does not change when the
venv's Python changes (REVIEW-1 m-10). `ast.parse` of the running interpreter
still reads the body; the linter prints a NOTE when the running interpreter's
own `ast.unparse` disagrees with the vendored printer on the records, so a
Python upgrade is visible. The printer fixes, with no choice left: single-quoted
strings, one space around binary operators including `**` (`x ** 2`), no space
inside brackets, the minimum parentheses precedence needs, one statement per
line, 4-space indentation.

Reason: a canonical printer removes every spacing, quoting and parenthesis
choice at once, and the linter checks it by one comparison. Rejected: black
style (`x**2`, double quotes; nt-strategy C-16); the fractions pilot's uniform
parentheses around mixed literals (C-4); tracking the venv's `ast.unparse`
(its output changes between Python versions).

### 4.2 Imports and the API manifest [lint L22, L27, L94]

The import lines are a pure function of the names the program uses:

| module | line | the program writes |
|---|---|---|
| `decimal` (R-9) | `from decimal import Decimal` | `Decimal` |
| `fractions` | `from fractions import Fraction` | `Fraction` |
| `itertools` | `import itertools` | `itertools.<name>` |
| `math` | `import math` | `math.<name>` |
| `sympy` | `import sympy` | `sympy.<name>` |

- The import lines are the first lines of the body, one per module used, sorted by module name, and there is no other import anywhere.
- No other module, no alias (`as`), no `from sympy import`, no star import.
- No bare library name: `gcd`, `lcm`, `sqrt`, `Rational`, `Matrix`, `symbols`, `solve`, `pi`, `floor`, `ceil`, `factorial`, `comb`, `isqrt` appear only qualified.

Reason: R4, and the body then runs unchanged in any Python with sympy. The
qualified form removes the sympy-versus-math name clash (bare `gcd` from the old
prelude was sympy's, and `gcd(2600, 9831, 10169)` raised; nt-strategy C-11).
`Fraction` and `Decimal` (R-9) are the two `from` imports: each is the only name a program uses
from `fractions`, and `fractions.Fraction` costs 3 more tokens per use
(measured: 11 vs 8 tokens for `Fraction(1, 2)`).

A module is added to the table only by a STYLE.md version bump.

**The API manifest (v2.4, R-B) [lint L94].** The names a program may use
inside those modules are closed by `configs/api_surface/manifest.yaml`. It has
one entry per public name of `sympy` (top level), `math`, `itertools` and
`fractions` in the venv (`dir()` without `_` names), per public `Fraction`
member, per member our programs read (`.subs`, `.rref`, `.args`, ...), per
reachable nested name a bucket names (`sympy.ntheory.modular.crt`), and per
builtin a bucket teaches (`builtins.pow`). An entry is
`{name, status: keep|drop, reason, bucket: B1..B5|none, min_shapes}`. A drop
reason starts with its rule group (`D-FLOAT: ...`, the `groups:` table of the
file). `api_coverage.py --check-manifest` checks the file: every public name
has an entry, the sympy version is the venv's, and every name the family files
use (records and every lane template alternative) is kept.

- **What a program uses** (`tool_records/api_surface.uses`): every reference
  rooted at `sympy`, `math`, `itertools` or `Fraction`, called or not
  (`sympy.pi` is a use), named by the longest dotted prefix the manifest lists
  (`sympy.Interval.open` is `sympy.Interval` and the member `.open`); every
  attribute read on any other object, named `.<attr>` (the receiver's type is
  not in the text); and every call of a builtin, `builtins.<name>`.
- **L94**: every module name and member a program uses is a `keep` entry.
  Builtins are not checked here (§4.3 and L25 govern them). The linter checks
  each record and each filled program of L84; admission rejects a draw whose
  program fails it as `api_not_kept`.
- **The shape of a program** (`api_surface.program_shape`): the canonical print
  (§4.1) with each numeral, sign included, as `#`; each name that is not a
  module root or a builtin as `n1`, `n2`, ... in first-use order; inside a
  string literal each numeral as `#`; inside the first argument of
  `sympy.symbols`/`sympy.Symbol` each symbol name as its slot. Other string
  text (a verdict label) is kept. v2.6: a data literal, a set, list, tuple or
  dict display whose leaves are all constants (`{'a', 'c'}`, `{('a', 'c')}`,
  `{'a': 1}`, `(1, 4, 1)`), is one token `&`: its size and its names are the
  instance a `&k` or `##k` slot fills, not the program. v2.7: a formula
  expression, names of one capital letter under `not`, `and`, `or`, `<=`,
  `==` and `!=` (`(not Q and Q) <= (P or Q)`), is one token `~`: its
  connectives are the instance a `~k` slot fills. W-OPFIX
  (2026-11-07): an exact-number constructor of numerals (`Fraction(1, 4)`,
  `Decimal('2.50')`, `sympy.Rational(-12, 11)`, `sympy.Integer(3)`) is a
  number `#`, and a display of them is data `&` (a rational matrix); an
  arithmetic expression over numbers and program names (`x ** 2 + 5 * x + 6`,
  `7431 - 1451`, `n + 96`, `-x`) is one token `E`. The expression is the
  instance the question writes; without the rule one `sympy.factor` template
  counted 31 shapes, `Decimal` 188 for 4 skeletons and `.charpoly` 13 for 1
  (Q-PY audit, skeleton key `shape3`). Two draws of one template have one
  shape; a different program structure (another call, another nesting) is
  another shape; an operator between two calls (`f(a) + g(b)`) still
  counts.
- **Coverage is a gate** (`scripts/trace_design/api_coverage.py ADM_DIR`): per
  kept name, the distinct shapes, records and stages of the admitted Python
  rows that use it; a kept name under its `min_shapes` (3 for every kept name,
  R-B) prints a `BELOW` line and the run exits 1. A name a row uses that the
  manifest does not keep prints `NOTKEPT` and also fails.

Reason: R-B asks for every useful call in several program shapes, which is
countable only over a closed list of calls and a shape key that ignores the
instance. Rejected: counting records (a row count says nothing about program
variety; 16,989 `sympy.solve` rows of bands 2-6 hold 292 shapes); keying the
shape on the raw text (every instance is a new shape); a lint rule that only
lists the calls (nothing then asks for the missing ones). The manifest keeps a
name when a bucket of the 2026-09-29 plan names it or a family file uses it
today; a bucket agent proposes an addition with evidence.

### 4.3 Statements [lint L23, L26, L28, L30]

- The program is straight-line. Its statements are imports, assignments (one target: a name or a tuple of names), and the final `print`. No `for`, `while`, `if`, `def`, `lambda`, `class`, `try`, `with`. Reason: a statement loop has many correct layouts (flag, break, for-else); an expression has one (nt-strategy C-06).
- **Search-loop exception (maintainer 2026-10-05, 35.11).** A search a strong Python user writes as a short loop (BFS) may be one loop, in an op lane only, when the op's emitter declares it (`Emitter(loop=True)`). The form (`ops.compile.loop_problems`, L23): `while <expr>:` or `for <name> in <name>:`; no `else`; a body of one to three assignments (`=` to one name, or an augmented assignment to a name), each to a name bound before the loop; no `if`, `break`, `continue` or nested loop; at most one loop per program. The op compiler writes the loop, so its layout is the emitter's, not a free choice; the emitter's variants are the program's non-uniqueness (2026-09-29 ruling). A template lane stays straight-line. Rejected: a loop in any lane (a template author would choose flag, break or for-else per lane, the layout noise of C-06); the cut definition only (the maintainer: BFS is what a strong Python user writes).
- Searches are expressions: `any(...)`, `all(...)`, `{e for x in range(n) if p}`, `sum(e for ...)`, `min(...)`, `max(...)`, `next(n for n in itertools.count(1) if p)` for the least witness. `range(m)`, never `range(0, m)`. A bound is written as code from question literals (`range(math.isqrt(51) + 1)`), never as a precomputed number (nt-strategy C-05).
- Exactness [lint L26]: no float literal, no `int / int`, no `float()`, no `round()`, and no name on the float path: `math.sqrt`, `math.log`, `math.log2`, `math.log10`, `math.exp`, `math.sin`, `math.cos`, `math.tan`, `math.atan`, `math.asin`, `math.acos`, `math.pi`, `math.e`, `math.pow`, `math.fsum`, `math.hypot`, `math.dist`, `sympy.Float`, `sympy.nsimplify`, `sympy.N`, `.evalf`, `sympy.RealNumber`. A program without sympy uses `int` and `Fraction`; a program with sympy uses sympy numbers (`sympy.Rational(p, q)`, `sympy.sqrt(n)`) and no `Fraction`. Reason: `float` is value-wrong on 15-55% of decimal draws (decimals pilot §5.4); `nsimplify(Float(...))` rounds back to a guess (REVIEW-1 mutation MP4).
- Literals are the IR value in plain decimal: no commas, no `_`, no leading zero. A question fraction `a/b` is `Fraction(a, b)` unreduced. A question decimal is `Fraction('2.50')` with the question's digits, commas removed, trailing zeros kept; where the answer is a decimal numeral (type `decimal`, R-9) it is `Decimal('2.50')` with the same digits, and an int ÷ int divides `Decimal(a)`. A mixed number `2 1/4` is `2 + Fraction(1, 4)`.
- **Decimal answers (R-9, maintainer 2026-09-30; S3-DEC).** A question whose DSL answer is a decimal numeral prints that numeral: the value AND the scale the DSL writes, under the comparator type `decimal` (§7). The DSL's scale, measured over the 71 decimal lanes of bands 2-6: the shortest numeral in band 4, 3.14, 4.2 and 5.9 (`7.8 + 5.2` is `13`, `5.25 × 682.18` is `3,581.445`); cents in 6.21.1 (`9,700.20`, `1,000.00`); one place in 6.12.2 (`1006.0`). A Decimal sum or product keeps its summed scale (`7.00`); the program then calls `.normalize()`, only where the print has a trailing zero (never as a no-op), and not where the normalized value is an integer that ends in 0 (`1.054E+4`); a value a Decimal print cannot reach is computed in `Fraction` and converted, `Decimal(x.numerator) / x.denominator` (an exact quotient of integers prints the shortest numeral). A percent is hundredths, `p * Decimal('0.01')`, which keeps cents where `Decimal(p) / 100` drops a zero. A value with no finite decimal (1/7) has no Decimal print: the draw stays a Fraction lane, never a rounded print. Reason: the `<tool_response>` is the answer target (Spec 03 §3.1), and a Fraction print (`847/125` for `6.776`) taught 10,305 admitted rows the wrong object (DESIGN-GUIDE N-61).
- Grounding [lint L30, L32]: every number the question states appears in the program (its lane's `wording:` numbers excepted, §8.4.1), and every other number in the program is fixed text of the lane's template, which declares it a lane constant. Reason: a program that drops a given, or carries a number the question does not state, is not a transcription of this question (REVIEW-1 B-3). **Kept in v2.1 (G1 item i).** The rule costs 8.3 `target_gcd_check` 23 tokens (v1 checked the one representative `n = 0` and dropped the modulus; v2 checks the class over one period, `range(r, m * (b - a), m)`). The v1 program checked a different claim from the question's (one `n`, not the class `n ≡ r (mod m)`), so the 23 tokens buy a program that states the question. Narrowing L30 (for example, exempting a modulus) would let a program drop the given that decides the answer, which is REVIEW-1 B-3 again. **v2.6 [L97]:** a structure the question states (§8.4.3) is a given too. Every one reaches the program through a `&k` slot, and a `&k` slot holds only a question structure. The numbers inside a structure are question numbers, so L30 checks them as well; the names inside it have no other check, which is why L97 exists (a program that drops `R=[a,b,d]` passes L30). **v2.7 [L97]:** so is a formula the question states (§8.4.3). Every one reaches the program through a `~k` slot, and a `~k` slot holds only a question formula, compared as parsed expressions. A formula has no numbers, so without L97 a program that drops ψ and compares φ with itself passes every other check.
- Digits that continue a name (`y0`, `t1`, `H3`, `add4`, `A2B2C2`) are part of the name, not givens: L30, L31 and `#qN` do not read them (v2.1, G6: v2 read them, and 26.7 and 27.13 had to declare them `wording:`). Two cases stay numbers: digits after a LaTeX command (`\le5`, `\ge0`, `\cdot9`) and a subscript (`v_2`, `x_2`). Measured over 73,200 draws of every family stage: the rule changes the numbers of 2,658 draws in 10 stages (24.3, 24.10, 24.13, 25.2, 25.15, 26.7, 27.3, 27.7, 27.13, 32.11), all of them name digits. A first version that also dropped LaTeX-command and subscript digits lost real givens in 8.4, 66.1, 66.2 and 66.6.
- Operands keep the question's order. ASCII operators replace every question glyph (`×`, `\times`, `·` → `*`; `÷`, `\div` → `/` between non-integers, `Fraction(a, b)` between two integers; `−`, `\-` → `-`; `\+` → `+`).
- The program transcribes the question's operation and performs none of the stage's hand algorithm (no LCD, no reciprocal flip, no carry). It checks the definition, not the method the question names (nt-strategy C-04). Where the answer is defined by an algorithm (a Bezout pair), the program calls the library that implements the same algorithm and the family file shows the parity measurement (nt-strategy C-15).
- **Names, one rule for both tools (REVIEW-1 M-7, amended v2.1) [lint L28, L68].** A numeral (an integer or decimal literal, with its sign) is written in place at every use and is never bound, whatever the question calls it. Any other object the program uses once is written where it is used. An object used two or more times is bound once, on its own line, before its first use: in Python `name = <expression>`; in Lean a binder with a defining hypothesis (§5.2). The name is the question's name for the object when it has one, else the lane block's fixed name. A sympy symbol is exempt (`x = sympy.symbols('x')` is how a symbol exists). One call whose result is a tuple is unpacked in one assignment, `x, y, g = sympy.gcdex(a, b)`; each unpacked name is read at least once (the read-once rule does not apply to it), and a component the program does not read is `_`. L28 fails a bound numeral, a dead binding, a name bound twice, and a name read once that is not an unpacked component.
- **Symbol names (v2.3) [lint L93].** A sympy symbol stands for an unknown the question names, so its name is the question's letter: the template writes a letter slot, `%1, %2 = sympy.symbols('%1 %2')`, and a `bind:` line maps each slot to a question letter `vN` (§8.4.2, §8.4.3). Every name declared by `sympy.symbols(...)` or `sympy.Symbol(...)` is a letter of the question (`lane_spec.question_letters`). One exception: a template with no letter slot may fix a name for an object the question does not name (8.6's parameter `t` of the Bezout family). A template with a letter slot has no fixed symbol name, and no name is declared twice (a question that repeats a letter where the template expects two). L93 fails each of these, and admission rejects the draw as `ungrounded_name`.
- No comments, no docstrings.

Reason for the names rule: v1 bound every object the question names by a
letter, "so an object used twice is written once", and then bound objects used
once as well. Measured on the v1 records: 34 Python records in 12 lanes bind a
name that is read once; 142 Lean records use binder, hypothesis and `subst`, and
in 14 of 76 such lanes no object is used more than once. Inlining a use-once
object in Lean saves a median of 5 tokens (1.6%) per record. Inlining an object
used several times is longer (27.5 grows by up to 190 tokens), which is why the
threshold is two uses and not "always inline".

Reason for the numeral clause (v2.1, G4 and G1 item h). SmolLM2 splits a
numeral into one token per digit, so a numeral costs its digit count at each
use, and a binding costs far more. Lean: T-MF with `(n : ℕ) (h1 : n = 25)` and
`subst h1` is 15 tokens longer than writing `25` three times (body 77 against
62, re-measured by A1b). Python, measured on the 15 v2 records that bind a numeral (8.1 `n = 8`,
8.7 `m = 100`, `n = 47`, ...): inlining changes the record by a median of −1
token (range −5 to +1). One rule for both tools therefore inlines numerals. A
product or a fraction of numerals is an expression, not a numeral: bound when
used twice (T-MF `49 * 100` is 4 tokens shorter bound). Rejected: F-8 of the
v2 band-8 file ("bind a number the question names by a letter when it is read
twice"), which is the same record length in Python and 15 tokens longer in
Lean; a token-count threshold, which makes the choice depend on the digit count
of the instance.

Reason for the tuple clause (G1 item h). `sympy.gcdex(a, b)` returns
`(s, u, g)`. Under v2's read-once rule, 8.6 had to write `e = sympy.gcdex(a,
b)`, `g = e[2]` and index `e[0]`, `e[1]`: 9 tokens longer than
`x, y, g = sympy.gcdex(a, b)`, and it names the triple `e`, a name no question
uses. An unpacked component has no shorter spelling at its one use than its
name, so the read-once rule does not apply to it.

### 4.4 Output [lint L24, L25, L29, L34-L37]

- Exactly one `print` call, as the last statement, with one positional argument and no keywords. Exception (maintainer 2026-10-05, 6.12.2): an answer of two or more decimal numerals prints them as positional arguments, `print(c - r, c + r)`, under the comparator type `decimals` (§7); no `sep=`, no `*`. The program writes nothing else to stdout or stderr and exits 0 within 10 s.
- The argument is the answer's natural value. No output-formatting code: no f-string, no `%`, no `.format`, no `str()`, `repr()`, `divmod`, `round`, `.quantize()`, `.tolist()`, `.join()`, `.evalf()`. `.normalize()` is allowed on a `Decimal` (R-9, §4.3 "Decimal answers"): it strips the trailing zeros of a summed scale to the scale the DSL writes, and rounds nothing.
- The print argument is not a constant, and an integer answer above 1 is not a literal of the program unless the question shows it (L29).

| answer shape | the program prints | example body tail |
|---|---|---|
| integer | the `int` | `print(967 * 921)` |
| rational, mixed number | the `Fraction` or sympy number | `print(Fraction(7, 3) + Fraction(1, 4))` |
| decimal numeral (R-9) | the `Decimal` at the DSL's scale (§4.3 "Decimal answers") | `print(Decimal('2.8') * Decimal('2.42'))` |
| exact irrational or symbolic | the sympy expression | `print(sympy.sqrt(8) + 1)` |
| unordered collection (roots, residue set) | a list in sorted order (`sorted(...)`, or a comprehension that is ascending by construction), a `sympy.FiniteSet`, or the sympy list the call returns; never a Python `set` display: a `str` set prints in hash-seed order and an `int` set in table order (L98) | `print(sympy.solve(x ** 2 - 5 * x + 6, x))` |
| ordered tuple or list | the tuple or list | `print((a, b))` |
| vector, matrix | the `sympy.Matrix` | `print(A * v)` |
| verdict, yes or no (the question asks whether) | the bool the condition is; the lane's `read:` lines map the DSL's two labels to `True` and `False` (maintainer 2026-10-05, 35.3, 35.11; DESIGN-GUIDE N-29). Not yet ruled for the other yes/no label lanes (34.x, 16.x Python, 38.3) | `print(set(f) == {'a', 'c'} and all(f[x] in {0, 1} for x in f))` |
| verdict with labels that are not yes or no | a conditional expression over the DSL's label strings, positive label first, predicate never negated | `print('has a solution' if any(...) else 'no solution')` |
| several fields (labels, value plus verdict, value plus location) | a tuple of the field values in the DSL answer's field order; a yes/no field is the bool, another verdict field a conditional expression as above | `print((m, 'in D' if m >= 0 else 'not in D'))` |
| two or more decimal numerals (6.12.2) | the `Decimal`s as positional arguments, ascending by construction (§4.4 bullet 1) | `print(Decimal('612.7') - Decimal('27.4'), Decimal('612.7') + Decimal('27.4'))` |

Reason: R2. The comparator reads the print by value (§7), so no
formatting code is needed to pass it. History: until v2.8 this paragraph also
said that the printed text never appears in a pretraining record (Spec 02
C-09), so that its form mattered only to the comparator. That is no longer
true (v3.0): in the trained form (Spec 03 §3.1) the stdout is the response,
the answer target the model learns to write. So the print must also be a
function of the program that a reader can compute (L98, Spec 03 §3.5), and
it must be the answer's form (L95), not only its value. An op lane prints
through the op's printer (§8.5), which is what makes both hold by
construction.

A decision program is blind to its verdict: two instances of one lane with
opposite verdicts compile to programs that differ only in literals
(nt-strategy C-02). One lane has one program template, and it carries every
branch the lane's question can reach (optimization P-1). In an op lane the
template is the op line, and the op's emitters write the program (§8.5); the
draw key picks one emitter per draw. In a raw lane the lane block's template
is that program (§8.4); a second template (`====`) is allowed where the question's own
expression changes shape, and, since v2.4 (R-A), as a program variant that
the draw key picks (§8.4.3). Every variant carries every branch the lane's
question can reach. [lint L32]

## 5. Lean

### 5.1 Header and layout [lint L40-L44, L47, L48]

```text
import Mathlib
open <namespaces>                       (only when the body uses their notation)
theorem t <binders> : <statement> := by
  <tactic>
  <tactic>
```

- Line 1 is `import Mathlib`. There is no other import.
- Line 2 is present exactly when the body uses scoped notation, and then it is `open` followed by the needed namespaces in alphabetical order, from this closed table: `π` → `Real`, `∠` → `EuclideanGeometry`, `∼` → `Similar`. No other `open`, no `open ... in`. Other scoped notation is not written: `Nat.factorial n` (not `n !`), `Nat.totient n` (not `φ n`), `A.mulVec x` (not `A *ᵥ x`), `S.card` (not `#S`). `√` and `∑ x ∈ s, f x` are global notation and need no open.
- **The `open` line is a function of the lane [lint L48].** Every record of a lane has the same line 2 (or none). So the model can write line 2 from the lane's question shape before it writes the statement: the line is not a look-ahead choice that depends on the instance.
- Every library name is qualified: `Real.sqrt`, `Real.cos`, `Nat.choose`, `Nat.gcd`, `Int.floor`, `Finset.range`, `Filter.Tendsto`. [lint L47 checks the common bare names]
- The body has exactly one declaration, `theorem t`, and its signature is one line ending in ` := by`. The proof is one or more tactic lines, each indented 2 spaces, 2 more per nested block (`·` focus lines). No `lemma`, `def`, `abbrev`, `example`, `instance`, `set_option`, `#` command, comment, `sorry`, `admit`, `native_decide`, `push_neg`, `exact?`.
- A computed intermediate (a fact that states a value) is a one-line `have hN : <fact> := by <tactic>` or a `have hN : <fact> := by` line followed by its indented tactics; its type is always written. A lemma instance that states no new value is `have hN := <lemma> <explicit args>`, untyped (Std-09, 2026-09-26).

**Why `open` stays (REVIEW-1 m-7, decided: keep).** The review proposed never
opening and writing `Real.pi`, `EuclideanGeometry.angle`. Measured on the 65
v1 records that open a namespace: the qualified form costs a median of 7 more
tokens per record, and `EuclideanGeometry.angle A B C` is also a different
reading order from the `∠ A B C` the question and the DSL use. The look-ahead
objection is met by L48 instead: the line is fixed per lane.

Reason for the open rule: R4 requires the lines to be a function of the body;
a closed notation table makes them one. Opening `Nat` made bare `dist_comm`
resolve to `Nat.dist_comm` (geometry C-12). Rejected: the pinned
`open Nat Int Real` (Spec §5.3), `open EuclideanGeometry in` (geometry C-02).
Reason for one line per signature: a wrap point is a free choice.

### 5.2 Names, binders, literals [lint L31, L45, L46, L68]

- The theorem is `t`.
- Hypotheses are `h1`, `h2`, ... numbered in order of introduction across the whole body (signature binders first, then `have`, `intro`, `obtain`, `rcases` patterns). An induction hypothesis is `ih`.
- Bound variables take the question's names. When the question names none, the first names of these lists that the question does not already use: `x y z` for reals, `n m k` for naturals and integers, `i j` for indices, `p q` for points, `a b` for convex-combination weights, `σ` for permutations, `G` for graphs. A name the rule chooses is never `t`; a variable the question itself names `t` keeps that name.
- **An object the question uses and does not name (v2.2, SIB-GEO).** A circle the question gives only by its measures ("a circle of radius 24; P is 74 from its centre") is a data binder all the same: `(s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2)))`, named by the first free name of `s ω`, and each given is a hypothesis on its fields, in question order: `(h1 : s.radius = 24) (h2 : dist P s.center = 74)`. Points the question does not letter take the `p q` list; the vertices of a polygon the question does not letter ("a 30°-60°-90° triangle has short leg 7") take `A B C …`, the first vertex at the first angle or side the question states (W-GEO9 question, S22 ruling 2026-09-27: `p q` has two names and a triangle needs three, and every 9.7 lane already uses `A B C`). Reason: Mathlib's circle facts (`Sphere.IsTangentAt`, `Sphere.power`) take a `Sphere`, so the binder lets the statement use them as they are. Rejected: invented letters `O` and `r` with `Metric.sphere O r`, which writes a centre and a radius the question never names and cannot use those lemmas directly.
- The candidate variable of an extremum or solution set-builder (§5.6) is the one exception to those lists (v2.1, G5): it is the question's name when the set collects the question's own variable (`IsLeast {t : ℤ | t ^ 2 - s * t + P = 0} r` for an equation in `t`), else `v` (`IsLeast {v : ℝ | ∃ x : ℝ, 0 < x ∧ v = x + 121 / x} 22`). The lists above name the other bound variables (`x` in that example). L49 checks it.
- Every binder of data (a number, point, function, set, permutation) carries its type: signature binders, `∀` and `∃` in the statement, set-builder (`{x : ℝ | ...}`), and every `fun` (`fun x : ℝ =>`). A binder-predicate form (`∀ n ∈ S,`) takes its type from `S` and is not ascribed. A proof binder (`h2`, `ih`, `_`, `⟨x, h3⟩`) is never typed, and names introduced by tactics are untyped. [lint L46]
- **Named objects follow the one names rule of §4.3 (REVIEW-1 M-7) [lint L68].** A question object that the question names by a letter and defines by a literal (a matrix, vector, sequence, function, point) is a binder with a defining hypothesis, `(A : Matrix (Fin 2) (Fin 2) ℚ) (h1 : A = !![1, 2; 3, 4])`, in question order, and the proof begins `subst`, **only when the signature uses it two or more times** after its hypothesis. An object used once is written in place: `!![1, 2; 3, 4]⁻¹ = ...`, with no binder, hypothesis or `subst`. A numeral is never bound (v2.1, §4.3): `(n : ℕ) (h1 : n = 25)` is `25` at each use. v1 required the binder always; that cost tokens and did not deliver its own reason ("an object used twice is written once").
- Every given the question states appears in the statement, as a hypothesis or inline [lint L31: every question number appears in the statement, the lane's `wording:` numbers excepted]. The dimension of the geometry carrier `EuclideanSpace ℝ (Fin 2)` states no given and does not satisfy L31 (v2.1, G2: in 9.x the `2` of `Fin 2` was all that grounded the angle label `∠2`, 16 records). A matrix dimension does count: `Matrix (Fin 2) (Fin 3) ℚ` is the statement of a question's "3 columns" (32.9, 8 records). `Fin n` elsewhere (`Finset (Fin 7)`, `f : Fin 7 → ℕ`) can carry a given and counts. A given stated as a named hypothesis that the proof never reads prints an unused-variable warning, and a record body may not print it (§5.5, L50; maintainer 2026-10-05): the proof reads the hypothesis, or the statement drops it. Every other number in the signature is fixed text of the lane template, which declares it a lane constant [lint L32]. Numbers inside the proof are not grounded: a witness or a bound in a proof changes no statement, and the uniqueness theorem (§5.4) is what ties the statement to the value.
- Literals: the question's form for givens (`(17 - 1)`, `8 / 2`), lowest terms for predicted values. No thousands separators. A negative or fractional literal in argument position is parenthesized (`Set.Icc (-2) 4`), and a nonnegative one is not (`Set.Icc 2 4`, never `Set.Icc (2) 4`). A lane template writes an argument-position slot as `#(k)` or `?(k)` (§8.4.2), so L32 checks the parentheses. A type ascription goes on the leftmost literal of an expression whose type no binder fixes (`(-17 / 16 : ℝ)`).
- Carrier types: ℕ for counts, positive integers, residues of natural numbers and iteration; ℤ for differences and signed integer data; ℚ for rational arithmetic, linear algebra and finite facts `norm_num` closes; ℝ for geometry, analysis, inequalities over real variables, and anything with `√` or `π`.
- Geometry: points are `EuclideanSpace ℝ (Fin 2)` (never `ℝ × ℝ`: its `dist` is the sup metric; geometry C-01). Angles in degrees are `d * π / 180` with the degree number `d` as the hole (geometry C-03).

### 5.3 Statement kinds, outcome tables and exclusivity [lint L09, L53, L54, L56, L58]

| kind | statement | guess | holes | lane block |
|---|---|---|---|---|
| `value` | contains the predicted value (the hole) in a pinning position (§5.4) | the DSL answer | derived from the guess by `type:`/`read:`/`hole-type:` (§8.4.5); several parts in `hole-type:` order | `signature:` templates, `type:`, `hole-type:`, the uniqueness proof, `proof: (value) =>` lines |
| `claim` | is the question's own claim; the predicted values sit in `have` or typed `obtain` lines the kernel checks, or in the statement when it states the evaluated target the answer names (Spec 03 F-1, maintainer ruling 2026-10-05) | the DSL answer | derived the same way when the claim has computed values; none otherwise | `signature:` templates, `proof: (claim) =>` lines; `type:` and `hole-type:` when it has holes; `witness:` when the signature carries hypotheses |
| `verdict` | is the statement the lane's table maps the guess to | the DSL verdict label | none | one `verdict: <label> => <signature template>` line per label and surface, `proof: <label> =>` lines; `refute:` and `witness:` lines when needed |

v2.1 wrote the holes (`hole:`), the comparator type (`type:`) and `read:` in each
record header. v2.2 moves the typing to the lane block and derives the holes,
so no record can carry a hole its guess does not read as (§8.4.5, L54, L83).

A lane block's `kind:` lists the record kinds it holds: `value`, `claim`,
`verdict`, or `value verdict` (v2.1, below).

- **value**: every hole occurs in the statement and reads equal to the guess (L54). The uniqueness theorem proves the hole is pinned (§5.4, L57).
- **claim**: every number in the guess occurs in the statement or on a `have`/typed `obtain` line (L58), so the guess cannot carry a value that nothing states or checks. That line must be needed: the linter deletes it and re-runs Lean, and a proof that still checks fails L58 (v2.2, REVIEW-2 M-10: `have h1 : (22 : ℝ) ≤ 22 := le_refl _` that nothing used grounded the guess 22; Lean's unused-variable linter does not report an unused tactic `have`, so the check is semantic). v2.1 accepted any number of the question or the body. A computed value sits in the stated type of a `have hN : <fact>` line or of a typed `obtain <pattern> : <fact> := <term>` line (v2.2, W2D: `obtain ⟨m, h2⟩ : ∃ m : ℕ, 84 = 12 * m := ⟨7, by norm_num⟩` states the quotient 7 of a divisibility claim); L54 checks that every hole occurs in one of those stated types, as a whole token. Spec 03 F-1 (maintainer ruling 2026-10-05): a claim may instead state the evaluated target the answer names, its values in the statement (24.17 `theorem t (n : ℤ) (h1 : 147 ∣ n) : 21609 ∣ n ^ 2`, proof `rw [show (21609 : ℤ) = 147 ^ 2 by norm_num]`, `exact pow_dvd_pow_of_dvd h1 2`); L54 then finds the hole in the statement, and the answer weight sits there (rule `claim_statement_hole`). No uniqueness theorem pins such a hole (`147 ∣ n → 49 ∣ n ^ 2` holds too), so the op computes each value from the question and refuses a guess that reads otherwise (`value_disagrees`). An untyped `obtain` states nothing and holds no value. A `have` that states a value puts it in pinning form 1 of §5.4 (`e = v`, `e` closed). [review]
- **verdict (replaces v1 `polarity`, REVIEW-1 m-3).** The lane block's table maps each label to its statement template. The record's statement must be the template of its own label (L32), and its label must be in the table (L56).
- The DSL answer string may carry more than the hole (`2 mod 24`, `phi=240, tau=27, sigma=2,821`); the `read:` pattern (§7) maps the guess to the hole's value.

**Outcome tables (v2.1, phase-B items a, b, e).** An *outcome* is what a
record's answer is: one verdict label, or a value (the `signature:` templates,
whose holes carry it). A lane block's table lists every outcome of the lanes it
covers.

- **One block per template group [L53].** A *template group* is the set of lanes of one substage whose draws share a question template (the generator's unspun `question_template` with numbers and single letters masked, `lanes.template_key`). The question cannot tell the lanes of a group apart, so the group, not the generator's `problem_type`, is the unit of determinism: 16.11 `euler_valid` (a value) and `euler_invalid` (a label) share all three question templates. Every `record` lane of a group sits in one lane block (`lane: euler_valid euler_invalid`), whose table then holds every outcome the group draws. A lane of the group with status `none` or `beside` is not part of this rule (M-9 governs it, §6.1).
- **Constant answers are judged per group [L53].** A group whose admitted draws (after `degenerate:` and `exclude:`, §6.4) all have one answer is a copy (§6.2), whatever its lanes' kinds. A lane that draws one label is fine when its group draws other answers: the label is then a computed property the question does not show. v2 judged it per lane, which made 32.8 `stage32_inverse_edge`, 16.11 `euler_invalid` and 16.9 `incompatible_pair` fail L56 although their group-mates answer otherwise; phase-B agents moved such lanes to Python (32.8) or disguised them as value lanes with a `False` or `∅` hole (16.9, 16.11).
- **Value and verdict outcomes in one block (item b).** A block whose group draws values and labels is `kind: value verdict`. It has `signature:` templates, `hole-type:` and a uniqueness proof for the value outcome, and `verdict:` lines for the labels. Its value records are `kind: value`, its label records `kind: verdict`. Examples: 25.6 (`16 mod 30` or `no solution`), 16.11 (`7` or `Euler invalid`), 32.8 (a matrix or `rejected:singular_matrix`), 32.11 (`yes,c=(a,b)` or `no`). A hole type per signature (G4's `False` hole with `hole-type: Prop`, G7's proposal for 32.11) is rejected: it hides a label inside a value slot and checks no exclusivity between the outcomes.
- **Surfaces (item e).** An outcome may list several templates, one per question surface (degrees and radians in band 9): several `signature:` lines, or several `verdict:` lines of one label. The i-th template of every outcome belongs to surface i; an outcome with one template serves every surface; any other count fails L67. A record's surface is the index of the template it matches.

**Pattern outcomes (v2.2).** Some answers are a verdict word and a value
together (`converges, S=15/4` or `diverges, |r|-1=1/16`; `yes,c=(2,3)` or
`no,det_t=5`), and the statement's shape follows the verdict word, which the
question does not show. A bind line cannot choose that shape, because it never
reads the answer. So a `verdict:` label may carry captures `$0`, `$1`, …: it is
then a *pattern outcome*. A guess takes the first plain label it equals, else
the first pattern it matches whole, else `(value)` (or `(claim)`). The
captures, in `$k` order, are the record's holes: each is read with the lane's
`type:` and rendered by `hole-type:` (one listed type serves every capture).
A pattern record is `kind: value`; its block is `kind: value verdict`, needs
no `signature:` line when every valued outcome is a pattern, and carries one
uniqueness proof after `---` for all of them (`try` per shape, §5.4). The
outcome is chosen by the answer, like any verdict label; the bind line still
chooses the surface from the question. Rejected: a surface per verdict chosen
by a `bind:` predicate that reads the answer (it would let the answer choose
the trace), and one `read:` per record (v2.1, 7 lanes with records that
disagreed on `read:`).

**Exclusivity [L56].** A record proves its own outcome; the linter also proves,
at the record's instance and surface, that every other outcome of the table is
false. With the hole-type check `ht` (§5.4), the name-blind non-vacuity rule
and the slot rule for verdict statements below (v2.2, REVIEW-2 B-2, B-3), this
is what makes a Lean pass imply a right guess. REVIEW-2 showed the sentence was
false under v2.1: `u` at the wrong type, hypotheses named `_`, two defining
equations and a label stated as `False` each passed.

- Another label: `theorem rK : ¬ (<that label's statement>) := by <tactic>`, from the lane's `refute: <label> => <tactic>`. Another pattern outcome is refuted like the value outcome below: `¬ ∃ v…, <its statement[v]>`, from `refute: <pattern label> => <tactic>` (v2.2). Not needed when the two templates are `P` and `¬ P` (the record's own proof refutes the other), except for the witness below. Spec 03 T-405 (L-2): `a ≠ b` and `a ∉ s` are Mathlib's spellings of `¬ (a = b)` and `¬ (a ∈ s)`, so a pair whose templates differ only in the principal `=` / `≠` (or `∈` / `∉`) is `P` / `¬ P` too: same binders, one such relation at bracket depth 0, and no binder, big operator, connective or other relation beside it (`lane_spec.negation_pair`). `∀ x, f x = 0` / `∀ x, f x ≠ 0` is not a pair and keeps its `refute:` lines.
- The value outcome, at a label record: `theorem rv : ¬ ∃ (v1 : T1) … (vn : Tn), <value statement with hole k := vk> := by <tactic>`, from `refute: (value) => <tactic>`. It must hold for every value, not only the right one: a value statement that is true at a label instance for some value lets Lean accept a wrong guess. Measured case (kernel-checked, 2026-09-26): at the no-solution system `x % 4 = 1 ∧ x % 6 = 2`, `∃ v1 v2 : ℕ, ∀ x : ℕ, x % 4 = 1 ∧ x % 6 = 2 ↔ x % v2 = v1` holds with `v1 = 45`, `v2 = 30` (a residue at least the modulus makes both sides always false). That is why T-CRT carries the guard `R < M` (§5.6).
- A `refute:` or `witness:` key may repeat; its lines form one tactic block, and spaces after `=> ` (or after `witness: `) indent it. The tactic text may use the record's slots `#k`, `#(k)`, `##k`, `@k`, and `?k` at a value record; the linter fills them (v2.1, G7: v2 left `#k` unfilled in `refute:`).
- **Every verdict statement states the instance [L89] (v2.2, REVIEW-2 B-3 c).** A Lean `verdict:` template contains at least one question slot (`#k`, `#(k)`, `#qN`, `##k`). `verdict: no solution => theorem t : False` passed v2.1: `refute: no solution => exact id` proves `¬ False` at every instance, so the value outcome's exclusivity was empty. Rejected: a Lean check that `t` does not also prove each other label's statement. Given kernel-checked refutations `rK : ¬ K` (and `w` where the pair is `P`/`¬ P`), `t` proving `K` too would make Lean inconsistent, so the extra run could never fail; the holes were the vacuous hypotheses and the slot-free label, which the two rules here close.
- **Non-vacuity (v2.1, G2; name-blind in v2.2).** A signature whose binders carry a hypothesis can be vacuous. v2.2 (REVIEW-2 B-3 a, b) decides what a hypothesis is by its type, not its name: a binder is data only when its type is a sort built from `lane_spec.SORT_WORDS` (ℕ ℤ ℚ ℝ ℂ, `Fin`, `Matrix`, `Set`, `Finset`, `List`, `Multiset`, `ZMod`, `Polynomial`, `EuclideanSpace`, `Orientation`, `EuclideanGeometry.Sphere`, `SimpleGraph`), numerals, slots, earlier data names, `→` and `×`, and no name is `_`; every other binder is a hypothesis, whatever it is called (`(_ : x < 0) (_ : 0 < x)` was data under v2.1's `h<digits>` name rule). The one safe hypothesis is a single defining equation `x = e` of a data binder, `x` not in `e`; a second defining equation of the same binder is a hypothesis (`(h1 : x = 99) (h2 : x = 0)` is contradictory). A new sort is added to `SORT_WORDS`, never guessed from a name. With hypotheses no instance satisfies, `P` and `¬ P` are both provable (`[Fact P]` is the hypothesis P). G2's repro: `(x : ℝ) (h1 : x < 0) (h2 : 0 < x) : x = 1` and `¬ x = 1` both check. A value record is safe (its `u` fails on a vacuous statement, §5.4), and a `refute:` needs satisfiable hypotheses to prove its negation. A verdict record whose other label is its negation, and a claim record, need the lane's `witness:` lines: the linter builds `theorem w : ∃ <data binders>, <hypotheses> := by <witness>` at the record's instance and kernel-checks it. Hypotheses written inside the statement (`∀ x, H x → C x`) are not checked; §5.2 puts givens in binders.

**Answer weight of an outcome (Spec 03 R-1; W-PD, 2026-10-06).** Two outcomes
of one lane at one instance part where their theorem lines first differ, read
left to right, with every hole of a valued line written `v1`, `v2`, … (a value
never parts them). Each line weighs ONE character there: its first
non-whitespace character at or after the end of the common prefix, and so the
token that holds it. That token decides the outcome; every character after it
is forced by that choice, so it is never weighed: the rest of a word
(`ConvexOn` weighs ` Con`), a copied hypothesis (71.14 `(8 / 2 : ℝ) - 0 / 1`),
the closing `)` of `¬ (P)`, the `False` of `↔ False`. A verdict weighs its
parting point with each other outcome (`verdict_diff`). A pattern outcome, or
a value whose lane has other outcomes, weighs its holes and those points
(`pattern_diff`, `value_diff`); a value alone in its lane weighs its holes
(`value_hole`). There is no character cap and no per-lane case. Rejected: the
first differing run (v2.2 to 2026-10-05), which weighed up to 38 characters of
text copied from the hypotheses or the question; a Lean-identifier run (the
whole `Filter.Tendsto`), which weighs tokens the first one forces.

Why v2 changed `polarity` to `verdict`: under v1, 32.5 `edge` was
`polarity: pos` for two different statements (`= ∅` and `= line`), the 47
polarity controls flipped `¬` and kept the proof, which can never succeed and
so tests nothing, and nothing linked a statement to its label. The verdict
table is that link, and it is checked. v2.1 widens the table to the template
group and to the value outcome, for the same reason.

### 5.4 Pinning: the uniqueness theorem (R8, REVIEW-1 B-1) [lint L57, L61-L64]

A template pins its value when no other value makes the statement true. v1
checked this only by hand-picked wrong-value controls, which show that one
proof fails at one wrong value, not that the wrong statement is false (REVIEW-1
B-1: the ML2 mutation `∣` in place of `=` accepted 7 as well as 1). v2 proves
it.

**The theorem.** For every `value` record the linter builds, from the record's
signature and its lane's proof,

```text
theorem u : ∀ (v1 : T1) ... (vn : Tn), (∀ <binders>, <statement with hole k replaced by vk>) → v1 = h1 ∧ ... ∧ vn = hn := by
  <the lane's uniqueness proof, with ?k and #k filled from this record>
```

where `h1..hn` are the record's holes and `T1..Tn` the lane's `hole-type:`. It
appends `u` and the hole-type check

```text
theorem ht : type_of% (fun v1 ... vn => ∀ <binders>, <statement with hole k replaced by vk>) = (T1 → ... → Tn → Prop) := rfl
```

to the record's body and kernel-checks all three in one Lean run. `ht` (v2.2,
REVIEW-2 B-2) elaborates the statement with the holes unannotated, so each
hole takes the type the statement gives it, and `rfl` closes only when that
is the declared type. Without it, `u` pinned a hole only among the declared
type's values: mutation M14, `hole-type: ℕ` with the hole under `(… : ℝ)`,
passed while the record's statement also holds at `43/2` (kernel-checked).
A refuted valued outcome gets the same check (`htrv`, `htrv2`, …) beside its
`rv`. Measured on the 3070: the M14 statement fails `ht` at ℕ and passes at ℝ;
`v ∣ 44 ∧ (v : ℝ) < 3.5` elaborates `v` at ℝ (the ascription wins), so a
statement that casts the hole declares the cast's type. Rejected: forbidding
a slot inside a type ascription (it misses a hole the statement coerces by
unification, `(121 + 5 : ℝ) / 6 < ?1`, which M14 also has). `u`
says: any values that make the statement true (for all values of the binders)
are the record's values. The proof may cite `t`, the record's own theorem.
`u` fails to check when the statement does not pin the hole, whatever the
proof is; a proof that does not fit the instance also fails, and then the lane
needs a better proof, not an exception.

- The lane block carries one proof text for the whole lane (after `---`, §8.4). `?k` in it is the record's k-th hole and `#k` (or `#(k)`) the record's k-th question slot, so one text serves every instance (§5.5: one proof text per lane). A constant that varies with the instance and is no slot is a computed slot `{= e}` (§8.4.4). The L44 banned tokens are checked on the proof text with the slots removed first, so `#1` is a slot and `#eval` is still banned (v2.1: the orchestrator's patch of G3's report, fixture `16.13 full_residue_table`).
- `u`, `refute:` and `witness:` are lint artifacts, so they may use `try` when one text must serve several templates of the lane (`try exact h.unique t` then `try exact h.2.symm.trans t.2`, G9's 71.7). `first | a | b` is not the way: Lean's unreachable-tactic linter warns on the branch not taken, and any warning other than an unused variable fails the check of these lint theorems (§5.5); a record body prints no warning at all. A record body carries no `try` or `first` added to cover instance variation (one proof text per lane, §5.5). [review]
- `u` is a lint artifact. It is never part of a record, so it costs no training tokens, and its length is free.
- For a statement over configurations (geometry, a function with hypotheses), the proof needs a witness: one configuration that satisfies the hypotheses, at which `h` and `t` give the two values. That is not bureaucracy. If no configuration satisfies the hypotheses, the statement is vacuous and every value "proves"; the witness is the proof that the statement is not vacuous. A lane whose witness needs trigonometry (a triangle with two given angles) uses the construction in [NONE-LANES-1](NONE-LANES-1.md) §2 (variant b).

Worked examples. Rows 1-4 are positive fixtures in
`scripts/trace_design/fixtures/broken_records.md`; the linter built `u` and ran
it on the 3070 in `lint_records.py --self-test` (SELF-TEST PASS, 2026-09-26).
Row 5 was built by hand in the same form and run through `lean_check.sh`.

| # | record | pinning form | lane proof | result |
|---|---|---|---|---|
| 1 | 16.11/2 `Nat.Coprime 2 9 ∧ 2 ^ 100 % 9 = 7` (the §5.6 power-residue form, re-affirmed in v2.1) | `e = v`, inside a conjunction | `intro v1 h` / `exact h.2.symm.trans (t.2 : #1 ^ #3 % #2 = ?1)` | `u` checks; the `∣` mutation of the same lane (ML2 port) fails `u`; the lane's other outcome `Euler invalid` is refuted beside it (§5.3) |
| 2 | 13.1/1 `IsLeast {v : ℝ \| ∃ x : ℝ, 0 < x ∧ v = x + 121 / x} 22` | `IsLeast` | `intro v1 h` / `exact h.unique t` | `u` checks |
| 3 | 16.9/7 `∀ x : ℕ, x % 10 = 6 ∧ x % 15 = 1 ↔ x % 30 = 16`, holes `16 ; 30` | T-CRT (two holes) | the 7-line proof below | `u` checks, and the control `17 ; 30` is refuted through `u` |
| 4 | 16.13/1 `¬ ∃ x : ZMod 7, x ^ 2 = 3`, label `no solution` | verdict table `P` / `¬ P` | none needed: the record's proof refutes the other label | checks |
| 5 | 9.2/1 `(A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : x < 0) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : ∠ A B C = 31 * π / 180) : ∠ B C D = 31 * π / 180` | `e = v` over all configurations | witness `A = (cos θ, sin θ)`, `B = 0`, `C = (1, 0)`, `x = −1`, below | `t` and `u` check, 4,072 ms wall (floor about 3,300 ms) |

The T-CRT lane proof (row 3). `?1` is the residue, `?2` the modulus:

```text
  intro v1 v2 h
  have h1 : ?1 % v2 = v1 := (h ?1).1 ((t ?1).2 (by decide +kernel))
  have h2 : (?1 + ?2) % v2 = v1 := (h _).1 ((t _).2 (by decide +kernel))
  have h3 : (?1 + v2) % ?2 = ?1 := (t _).1 ((h _).2 ((Nat.add_mod_right ?1 v2).trans h1))
  have h4 : v2 ∣ ?2 := by simpa using (Nat.modEq_iff_dvd' (by norm_num)).1 (h1.trans h2.symm)
  have h5 : v2 = ?2 := Nat.dvd_antisymm h4 (Nat.dvd_of_mod_eq_zero (by omega))
  subst h5
  omega
```

The geometry lane proof (row 5), with `#1` the given angle (31) and `?1` the
hole:

```text
  intro v1 h
  have h1 : ∀ A C : EuclideanSpace ℝ (Fin 2), ∠ A 0 C = #1 * π / 180 → v1 = ?1 := by
    intro A C h2
    have h3 := (h A 0 C ((-1 : ℝ) • (A -ᵥ 0) +ᵥ C) (-1) (by norm_num) (vadd_vsub _ _) h2).symm.trans (t A 0 C _ (-1) (by norm_num) (vadd_vsub _ _) h2)
    nlinarith [Real.pi_pos]
  apply h1 !₂[Real.cos (#1 * π / 180), Real.sin (#1 * π / 180)] !₂[1, 0]
  rw [EuclideanGeometry.angle, InnerProductGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, EuclideanSpace.norm_eq, EuclideanSpace.norm_eq]
  simp [Fin.sum_univ_two, Real.cos_sq_add_sin_sq, PiLp.inner_apply]
  exact Real.arccos_cos (by positivity) (by nlinarith [Real.pi_pos])
```

The witness realizes only the hypotheses (one angle); `t` supplies the value
of `∠ B C D` at the witness, so the proof never computes the conclusion. Row 5
was not run through the linter, because the band-9 file has no lane block yet;
the family agent re-runs it as part of the migration.

**Pinning positions.** The hole sits in one of these positions and no other.
The list is guidance for writing a template that `u` can prove; `u` is the
check.

1. `e = v` with `e` a closed term that does not contain the hole (`Nat.gcd 84 36 = 12`, `b ^ e % m = r`, `S = {3, 7}`, `(S.filter p).card = v`), and `A * v = 1` for the inverse of a square matrix over a field (a one-sided inverse is the inverse; §5.6);
2. `IsLeast S v`, `IsGreatest S v`, `IsLUB S v`, `IsGLB S v`;
3. the T-CRT characterization `∀ x : ℕ, <system> ↔ x % M = R` (§5.6);
4. `Filter.Tendsto f Filter.atTop (nhds v)` (limits in ℝ are unique), and `HasSum f v` (sums in ℝ are unique; `u` is `exact h.unique t`; v2.1, G9);
5. a two-sided threshold characterization, `(∀ x, |x - c| < v → P x) ∧ ∀ x, v < |x - c| → ¬ P x`;
6. retired in v2.1: the threshold pair `P v ∧ ¬ P (v - 1)`. The least `n` with `P n` is `IsLeast {v : ℕ | P v} n`, form 2 (§5.6);
7. a conjunction in which, for every hole, some conjunct is one of 1-5 and pins it.

Banned hole positions, each of which accepted a wrong value in the pilots or
the review: a `≡ [MOD m]` or `ZMod` equality with the hole on the right; `∣`
with the hole on either side (REVIEW-1 ML2); a one-sided bound; the `∀` half
of a min or max; `IsMinOn`; a statement about a junk value (`(4 : ZMod 12)⁻¹ =
0`, `A⁻¹ = 0` for singular `A`, `padicValNat p 0 = 0`). So `A⁻¹ = v` is never the value statement of a
block that also has a singular outcome: at a singular `A`, Mathlib's `A⁻¹` is
the junk value `0`, `∃ v, A⁻¹ = v` is true, and the `refute: (value)` theorem
cannot be proved (v2.2, W2E; §5.6).

**Controls (v2: optional regression tests).** A control is no longer the
evidence for R8; `u` is. A family file may keep controls for value records, as
tests that the pinning stays true when a template changes. A control counts
only when all of these hold:

- L61: its body is its parent's body with every hole position of the lane template set to `wrong:` (` ; `-separated for several holes) and nothing else. The linter derives the expected body from the parent and the lane template; a control that edits anything else fails.
- L63: Lean rejects it with real output (§11), and its first error is not on the signature line (a `wrong:` that does not elaborate, such as `1.5` for a ℕ hole, is not a false statement).
- L64: the refutation `theorem cK : ¬ (<statement at wrong>) := fun h => absurd (u _ h) (by <neq>)` kernel-checks, where `<neq>` is the lane's `neq:` tactic (default `norm_num`) proving `wrong ≠ value`. This is what makes a control prove the wrong statement false, not merely that one proof fails.

Controls belong to value records only. A verdict record needs none (the
verdict table and `refute:` check exclusivity), and v1's flipped-`¬` controls
are retired. v1's L65 ("every Lean lane has controls, above and below") is
retired with them.

### 5.5 Tactics and the kernel [lint L44, L50-L53, L83, L87]

- A closed decidable proposition over ℕ, ℤ, `Fin`, `Finset`, `ZMod` or `Bool` that is the theorem's goal, or the goal of a `have`, is closed by `decide +kernel`. Never plain `decide` (L44), never `rfl` or `norm_num` for such a goal: plain `decide` and `rfl` fail above size thresholds, which makes the tactic depend on the instance. Never `native_decide`. **Narrowed in v2 (REVIEW-1 m-4)**: the rule is about the goals a record states. A side goal inside a term argument (`Nat.pow_le_pow_right (by norm_num) h2`) and the goals `norm_num` meets after `rintro (rfl | rfl) <;>` on ℤ equalities are not covered; `norm_num` is fine there. [review: the linter checks only bare `decide`]
- Arithmetic over ℚ and ℝ uses `norm_num` (with named lemmas when needed), `linarith`, `nlinarith`, `positivity`, `field_simp`, `ring`. `decide` does not work on ℚ.
- **Hint lists are part of the proof lines (v2.2; v2 and v2.1: a per-lane `hints:` table, REVIEW-1 M-8).** A `linarith`, `nlinarith` or `positivity` hint list is text of the lane's `proof:` lines (§8.4.4), with slots for what varies: `nlinarith [sq_nonneg (x - #1)]`, and a computed slot `{= e}` for a centre the question does not state (`sq_nonneg (x + {= #2 / 2})`). The record's hint list is then its fill, and L83 checks it byte for byte. `hints:`, its `$k` constants and its `±` sign are retired: a template of one hint list checked only that list, while `proof:` fixes every tactic line.
- Proof constants (bounds, witnesses, factors) come from the DSL trace (diophantine L-6). In a `proof:` line a constant is a slot, a computed slot `{= e}` over the slots and holes, or a lane constant (§8.4.4).
- One lane has one proof text per outcome and surface up to instance numbers (theorem-families L-3). A proof whose tactic choice depends on the instance size is a hidden choice. v2.2 makes this mechanical: the `proof:` lines are that text, and every record is their fill (L83). A lane whose instances need two proof texts has a hidden choice; the fix is a proof that covers both, or a `bind:` line that selects by what the question shows, never a record written by hand. [lint L83, L87]
- The kernel check passes when `lean_check.sh` exits 0, prints no error, and `#print axioms t` lists only `propext`, `Classical.choice`, `Quot.sound` (L50). A record body prints nothing at all: R-1 trains the kernel output as the response, so a warning would become the target (maintainer 2026-10-05: resolve the warning or remove the record; admission refuses the row as `lean_response_not_empty`). The unused-variable warning (`Variable name ... is not explicitly referenced`) is accepted only in the theorems the linter checks beside `t` (`u`, refutations, `w`). A body with `sorry` exits 0; the axiom line (`sorryAx`) is what rejects it.
- **Kernel budget (REVIEW-1 M-11) [lint L52].** A record's kernel time is its `lean_ms` (wall time `lean_check.sh` prints) minus the import floor, which the linter measures at the start of each run on a one-line theorem (3.2-3.9 s on the 3070). The budget is 10,000 ms per record body. A body over the budget under 4-way load is re-measured alone once, and it fails L52 only if it is still over. v1 stated the budget (combinatorics K-05) and never measured it. A lane the maintainer rules may raise the budget for its own records with `kernel-budget: <B> ms (measured worst <W> ms, <how it was measured>)` in its lane block (W < B, B above 10,000 ms); lint allows it only on the lanes of `lint_records.KERNEL_BUDGET_LANES` (one so far: 15.9 `rook_forbidden_diagonal`, maintainer 2026-10-05) and fails it as L52 on any other lane. Such a lane's statements are checked once each: the kernel-verdict cache (`lean_batch.VerdictCache`, admission's `--cache`, the trainer's `tool_eval_lean_cache`) reuses the real verdict of a byte-identical body and never changes the record.

### 5.6 One statement form per concept (REVIEW-1 M-6; v2.1) [lint L49]

Where two pilot files wrote one concept two ways, v2 keeps one; v2.1 adds the
concepts phase B met and re-decides two rows with phase-B evidence. Token
counts are SmolLM2 counts (v2 rows on the v1 records, v2.1 rows re-measured by
A1b with `sample_stage.build_tokenizer`, v2.2 rows by S22 with the SmolLM2
tokenizer, `add_special_tokens=False`).

| concept | the one form | proof | why this form |
|---|---|---|---|
| a residue, a modular power | `b ^ e % m = r` (a `%` equality over ℕ) | `decide +kernel` | pins by form 1; `≡ [MOD m]` with the hole on the right does not pin (theorem-families S-1) |
| a gated modular value (Euler, Fermat, Wilson: a gate, then a residue) (v2.1, item l) | value: `Nat.Coprime b m ∧ b ^ e % m = r` (Fermat `Nat.Prime p ∧ b ^ e % p = r`, Wilson `Nat.Prime p ∧ Nat.factorial (p - 1) % p = r`); rejection label: `¬ ∃ r : ℕ, <the same conjunction with r>`; both outcomes in one `value verdict` block (§5.3) | `decide +kernel`; rejection `rintro ⟨r, h1, h2⟩` / `exact absurd h1 (by decide +kernel)`; `refute: <label> => exact fun h => h ⟨?1, t⟩`, `refute: (value) => exact t` | 26 tokens for `Nat.Coprime 2 24 ∧ 2 ^ 99 % 24 = 7` and 33 for its rejection, against 48 and 47 for the `(Finset.range m).filter (fun n : ℕ => …) = {r}` / `= ∅` form that 16.11 and 23.1 used in v2 (G4 chose it only because a one-label verdict lane failed L56, which §5.3 now judges per template group). Both outcomes state every given, the exponent included (L31). 23.12 already used the conjunct. The outcome is decided at the first token of the statement (`Nat.Coprime` or `¬`), so the model commits to the gate before it writes the residue (v2.2, W2C). Rejected: a verdict-last form `∀ r : ℕ, … ↔ r = 7`, which costs 12 more tokens for the value (25 → 37) and 2 more for the rejection (33 → 35) and gives the model nothing the first token does not |
| a congruence system with a solution (T-CRT) (guard added in v2.1) | `(∀ x : ℕ, x % a = r ∧ x % b = s ↔ x % M = R) ∧ R < M`; holes `R ; M` | `refine ⟨fun x : ℕ => ?_, by norm_num⟩` / `omega` | v2's form without `∧ R < M` is true at a no-solution instance for every `R ≥ M` (kernel-checked: `x % 4 = 1 ∧ x % 6 = 2 ↔ x % 30 = 45`), so Lean would accept the wrong guess `45 mod 30` where the answer is `no solution` (§5.3 exclusivity). The guard costs 11 tokens (44 → 55 for the 16.9/7 signature). Over ℤ the modulus is pinned only up to sign, so ℕ. The `[MOD]` form of v1 took 61 tokens and does not pin |
| a congruence system with no solution | `∀ x : ℕ, x % a = r ∧ x % b = s ↔ False` (the verdict last), the label `no solution` in the block of its template group's T-CRT outcome | `intro x` / `exact iff_false_intro (by omega)`; `refute: (value) => rintro ⟨v1, v2, h1, h2⟩` / `  exact (t v1).1 ((h1 v1).2 (Nat.mod_eq_of_lt h2))`; the T-CRT record's `refute: no solution => exact fun h => (h ?1).1 ((t.1 ?1).2 (by norm_num))` | the same shape as T-CRT, so the verdict is the last token; 2 tokens longer than `¬ ∃ x : ℤ, ...` (28 vs 26). v2 wrote it as a value lane with the hole `False`; v2.1 makes it a verdict outcome (§5.3) |
| existence of a solution (not a congruence system) | `∃ ...` and `¬ ∃ ...` as a verdict pair | per lane | the table is `P` / `¬ P`, exclusive for free (§5.3), with `witness:` when the signature carries hypotheses |
| all solutions (a find-all answer) (v2.1, G5) | `{x : T \| P x} = S`, `S` the answer set in §3.1 order; `= ∅` when there is none, with `read: no solution => set()` when the DSL writes the empty set as a label; over a finite search range `(Finset.range m).filter (fun x : ℕ => P x) = S` | per lane; `u` is `intro v1 h` / `exact h.symm.trans t` | pins by form 1 (`e = v`, `e` closed). The empty set is a value of the same hole type, not a verdict outcome: one statement shape serves every instance. A label that is not a value of the answer's type (`Euler invalid`) is a verdict outcome |
| a least or greatest value of a bound one-variable function (v2.1, item k) | `IsLeast (f '' D) m` (also `IsGreatest`, `IsLUB`, `IsGLB`); `IsLeast (Set.range f) m` when there is no domain; `f` and `D` are the binders the names rule already makes (each is used twice, in the extremum and in the argmin set) | per lane, `u` is `exact h.unique t` | 21 tokens shorter than the set-builder over a bound `f` and `D` (`IsLeast (f '' D) (-7)` 11 tokens, `IsLeast {v : ℝ \| ∃ x : ℝ, x ∈ D ∧ v = f x} (-7)` 32), and 14 shorter for `Set.range f` (12 against 26). Image membership unfolds to the same `⟨x, h, rfl⟩` patterns, so the proofs of 65.3 and 65.4 are unchanged (kernel-checked, 2026-09-26). This re-decides v2, which banned the image after measuring only records whose `f` was written in place (+5 median for the set-builder): in bands 65-66 the §4.3 names rule binds `f` and `D`, and there the set-builder cost 10-30 tokens per record (G8: 65.5's IsLUB lane 165 → 320) |
| the least or greatest element of a set the question lists (v2.2, W-PM F-18) | `IsLeast {(5 : ℤ), -30, 66, 55} m` when the lane binds each element; `IsLeast ({##1} : Set ℤ) m` when a parts run `##1=p1..` fills the elements, since a run cannot ascribe its first element | per lane, `u` is `exact h.unique t` | the set form costs 1 token more than the element form (35 against 34 for 26.1 seed 1, SmolLM2); it is the only form a parts run can fill (26.1, 26.7) |
| any other least or greatest value (several variables, constraints, an expression written in place) | `IsLeast {v : ℝ \| ∃ x : ℝ, <constraints> ∧ v = <f x>} m` (also `IsGreatest`, `IsLUB`, `IsGLB`); the candidate variable is `v` or a name the question writes (§5.2) | per lane, `u` is `exact h.unique t` | the only form that covers several variables and constraints written as the question writes them (`0 < x`); an image of an uncurried function over a set of pairs is longer. Band 13's one-variable records write the objective in place (used once), so they keep this form |
| the least `n` with a property (a threshold, a least witness) (v2.1, item f) | `IsLeast {v : ℕ \| P v} n` | `u` is `exact h.unique t`; the record proves `P n` and `¬ P k` for every `k < n` | one extremum form; `u` is one line. Measured (G3, band 15): L20 369 → 348 tokens, L21 299 → 311. The v2 threshold pair `P v ∧ ¬ P (v - 1)` needs monotonicity of `P` in `u` and an arithmetic slot the template language does not have; it is retired as a pinning form (§5.4 form 6) |
| the sum of a convergent series (v2.1, G9) | `HasSum (fun n : ℕ => <term>) S` | `u` is `exact h.unique t` | sums in ℝ are unique (pinning form 4); `Summable f ∧ ∑' n, f n = S` writes the term twice |
| the points of a domain where a function takes a value (an argmin or argmax set) (v2.2, W2F) | the separation form `{x ∈ D \| f x = v}` | as the set-builder form: `x ∈ {x ∈ D \| p x}` unfolds to `x ∈ D ∧ p x`, so the proofs do not change | 7 tokens shorter in each measured case: `{x ∈ D \| f x = 5}` 12 against 19 for `{x : ℝ \| x ∈ D ∧ f x = 5}`, 16 against 23 with `\ {0}`, 20 against 27 with `∩ Set.Ici 0`. The type of `x` comes from `D` (a binder-predicate form, §5.2, L46) |
| a supremum or infimum that is not attained (v2.2) | `IsLUB (f '' D) s ∧ s ∉ f '' D` (also `IsGLB`); `s ∉ Set.range f` when there is no domain | `u` pins through the `IsLUB` conjunct: `exact (h _ rfl _ rfl).1.unique (t _ rfl _ rfl).1` (65.1, 65.5); the record proves the non-attainment conjunct | "no maximum" is a fact about the image: the bound is not a value of `f` on `D`, stated with the image the extremum already names. 5 tokens shorter than v2's `∀ x ∈ D, f x < s` (65.5, measured by the band 65-66 agent), which is rejected |
| the inverse of a square matrix, in a block whose group also draws a singular matrix (v2.2, W2E) | value `A * v = 1` (hole `v`); label `¬ IsUnit A`; never `A⁻¹ = v` | value `u`: `exact (Matrix.inv_eq_right_inv h).symm.trans (Matrix.inv_eq_right_inv t)`; the label's `refute: (value)` takes `det` of both sides of `A * v = 1` (32.8) | `A⁻¹ = v` is true at a singular `A` for the junk `v = 0` (§5.4), so exclusivity fails; `A * v = 1` has no solution there. Same length: `A⁻¹ = !![…]` 18 tokens, `A * !![…] = 1` 18. `¬ IsUnit A` is 72 tokens for the seed-28 record against 105 for `¬ ∃ B, A * B = 1` |
| a projection of `∧` or `↔` | `.1`, `.2` | | never `.mp`, `.mpr`: equal or fewer tokens, one spelling for both connectives |

A concept that more than one family meets and this table does not list is
proposed for this table (by a STYLE version bump), not decided in a family
file.

## 6. Which lanes get a tool record

### 6.1 Tool per lane (R7)

| band | tool |
|---|---|
| 0-8 | `python` |
| 9-30 | `lean`; a lane Lean cannot state faithfully gets no tool variant (Spec O-3), never Python, except in the next row |
| 15, 16, 20, 23, 31, 35 (v2.4, R-C; 31 and 35 added 2026-09-29) | `lean`, `python`, or both (a dual lane): a lane may have one `tool: python` block beside its `tool: lean` block, and a lane with no Lean record may have a Python block alone |
| 31-84 | `lean` when the lane passes the probe, else `python`; bands 31 (probability) and 35 (discrete structures) follow the row above, so a counting lane there may have Python without a failed probe |
| stages 65.5, 66.3, 66.4 (maintainer 2026-10-06, the API rulings: `sympy.Max`/`sympy.Min` get Python lanes; `lane_spec.DUAL_STAGES`) | dual, as the row for bands 15-35: the Lean block stays and a `tool: python` op-lane block sits beside it |
| stages 32.9, 32.12, 33.1-33.15, 17.3, 25.16, 26.15, 50.2.3, 51.4 (maintainer ruling 6, 2026-11-06: Python lanes for the library calls of the Lean-only linear-algebra, counting and number-theory stages, `sympy.Matrix` and its methods, `sympy.subsets`, `sympy.isprime`, `primefactors`, `n_order`, `divisor_count`, ...; `lane_spec.DUAL_STAGES`, W-API2) | dual, as the row above; a lane with no honest Python program keeps its Lean block alone and states the reason in a `tool: python` coverage row |

**Dual lanes (v2.4, R-C) [lint L04, L53, L67, L72, L83].** A dual lane has
one Lean and one Python lane block (one block per (stage, lane, tool)) and one
coverage row per tool. The draw key picks the tool of each draw:
`int(sha256(f"{stage}|{lane}|{seed}").hexdigest(), 16) % 2` over
`[lean, python]` (`lane_spec.DrawKey.tool`), whatever tools an admission run
admits. A draw whose picked tool the run does not admit rejects
`tool_not_in_run`; every admitted row and every reject carries its tool, and
the manifest's `per_lane` counts a dual lane per tool (`stage/lane/tool`). A
sampler record of a dual lane has the tool its draw key picks (L83):
admission never emits the other. The linter checks each block of a dual lane
on every admitted draw of the lane (L84, L85, L86); L92's largest record
counts the draws whose key picks the block's tool. A lane with one block is
never picked for and behaves exactly as in v2.3. The template-group rule
applies per tool: the `record` lanes of a template group share one block per
tool, and they have one tool set (L53). Before v2.8 the phrase class would
otherwise name the lane; since v2.8 (no phrase, R-10) the model picks the tool
itself, and a tool difference inside a template group would let that pick
decide the hidden lane (the verdict). Since T-012 (§2.1) a dual lane's question
names its tool on an identifier line and a single-tool lane's does not, so a
group that mixed the two would let the line itself name the lane. L53 keeps the
pick and the line uninformative.

The probe is per lane: a lane passes when its Lean template states the
question's property (not an arithmetic shadow; real-analysis C-7), its
uniqueness theorem checks (§5.4), it kernel-checks on 20 draws, and it fits the
kernel budget (§5.5). Length does not fail the probe (§9). Within one lane every
record uses the same tool, except that the draw key splits a dual lane's
draws between its two tools.

**Lanes the question cannot tell apart.** A *template group* is a set of lanes
of one substage that share a question template. v2.1 makes the definition
mechanical: two draws share a template when the generator's unspun
`question_template`, with numbers masked to `#` and single letters to `@`, is
the same string (`lanes.template_key`); lanes join a group through any shared
template. Within a template group the lane is a hidden draw, often the verdict,
so a tool difference inside the group lets the phrase name the lane: in 32.4
every Python-phrased question answered `rejected:*` and every Lean-phrased one
a matrix (Std-32, 2026-09-26). In bands 31-84 a template group is `lean` only
if every lane in it passes the probe, and `python` otherwise. For the group's
`record` lanes L53 enforces it: they share one lane block (§5.3), and a block
has one tool.

**Bands 9-30: PENDING a maintainer ruling (REVIEW-1 M-9, owner A3).** v1 said that
in bands 9-30 a group-mate that cannot be stated is `none` while its mates keep
Lean, and that this "is not a tell". That sentence is withdrawn: it is false in
general. [NONE-LANES-1](NONE-LANES-1.md) §4 measured it. A phrase can carry
answer information only when a `none` or `beside` lane shares a question
template with a `record` lane. Where the templates are private (all 23 band-9
`none` lanes, 0 shared templates), the gap is in the Lean channel's question
distribution, not a leak. After the planned siblings and fixes, one group keeps
a real gap: 16.17/23.6, where `p2_odd_exponent_invalid` shares all 8 question
templates with `p2_lte` (46% of those draws in the DSL channel, 0% in the Lean
channel), so a Lean phrase predicts "skip the parity gate". The options are
A (accept and measure at eval), B (whole-stage rule), B' (the bands 31-84
template-group rule applied to bands 9-30; A3 recommends B' with A). Until
The maintainer rules, a family file does not change a tool choice for M-9, and it names
every template group that mixes tool and `none` lanes in its coverage notes.

### 6.2 No tool variant

A lane gets coverage status `none`, with the reason in the row, when:

- no Lean statement pins its answer (the answer is a route name, the premise is unsatisfiable so every value proves; recognition C-1);
- the question forbids what the tool does ("do not prove"; proof-machinery C-13);
- the lane's answer is constant or fixed by the wording in every template, so the guess is a copy (nt-strategy C-14), and no sibling can fix it (§6.3);
- the tool cannot state it at all (an rref in Lean, incompatible matrix dimensions);
- band 2 only (W1): every draw has an operand over the one-step cap, so no response could be predicted in one step; the DSL pass teaches that arithmetic step by step.

A `none` row is never filled by a trivial statement to keep the lane covered
(recognition C-1: that is theater). "Lean cannot state it" is a claim that
needs evidence in the row (a Lean attempt, its error), because A3 found it
false for 16 of the 23 band-9 `none` lanes ([NONE-LANES-1](NONE-LANES-1.md)
§0).

### 6.3 Beside-stage records (R1, REVIEW-1 M-3)

When a lane's defect blocks a correct tool record (the answer is in the
question, the question omits a needed fact, one question has two targets, the
DSL answer is wrong, the answer is constant), the old stage keeps no tool
variant and the family file designs the corrected sibling:

- §8 of the family file is "Beside-stage requirements": each defect stated as a requirement the sibling stage must meet, with its evidence. Each requirement has an id (`B-1`, `B-2`, ...) in the first column of the §8 table.
- A beside record (`source: beside`) keeps the origin's stage id, lane and seed, and carries the corrected question (no phrase since v2.8) and the sibling's answer in canonical notation (§3.1). Its `note:` cites the §8 requirement by id (`§8 B-2`), and the id must exist (L14). A note may cite another family file's requirement as `<file>.md §8 B-n` (L14 resolves it).
- **A beside record is a design exemplar, not admissible data.** No generator produces its bytes, so the linter can check its form, its guess against its own program or proof, and its notation, but not that a sibling generator will emit it. It never enters a shard. It becomes data only when the sibling generator exists and emits the same record through the sampler, at which point it is re-rendered as `source: sampler`. The linter's summary counts beside records apart from admissible records.
- Its coverage row has status `beside`.
- A lane whose answer is constant (by wording or by the numbers) is `beside` when a sibling that mixes verdicts or values under one template has a pinning statement for every outcome; it is `none` when some outcome has no such statement. "Constant" is judged over the lane's template group (§5.3, L53): a lane with one label whose group-mates answer otherwise is not constant and can stay `record`.
- **Ruling P3 (the maintainer, 2026-09-26, option a).** The 16.17/23.6 `lte_invalid` sibling is a verdict lane with the two labels `LTE applies` and `LTE invalid`. It replaces the "pending P3" notes of the arithmetic-functions family file. **Band 9 (corrected in v2 from NONE-LANES-1 §3.1):** 17 band-9 `none` lanes meet this rule and are `beside` (each verdict pair has a Lean statement for both polarities, checked on every draw by A3); 6 stay `none` as curriculum defects (a constant instance, a duplicate, a label answer) that no tool record fixes. v1 said band-9 single-verdict lanes were `none` on this rule; that was wrong. Band 16 CRT lanes are `beside`.
- When the mixing sibling is an existing covered lane of the same substage with this lane's instances added, the row is `none` with the note `fold into <lane> (§8 B-n)`.
- A beside record may change the instance's numbers only when the sibling requirement is about the instance distribution (a verdict the old lane never draws); its `note:` then says which values changed and why.

A defect that does not block the tool record (an ungrammatical query bank, a
DSL-only trace defect) is listed in §8 as a requirement for the sibling, and
the lane keeps status `record`.

### 6.4 Excluding templates and instances (REVIEW-1 M-2) [lint L66]

Admission can drop part of a lane without editing the old stage (R1). A lane
block declares what to drop as predicates, and admission rejects the matching
draws with a reject code:

| lane key | admission reject code | drops | example |
|---|---|---|---|
| `exclude:` | `template_excluded` | a question template that blocks the record (the verdict is in the wording, a sense or operand is missing) | `exclude: search('angle-sum check', q)` (illustration) |
| `degenerate:` | `degenerate_instance` | an instance whose answer is copyable or trivial on this draw only (a zero coefficient, a unit length, a divisor 1) | `degenerate: any(x == 20 for x in n)` (the self-test fixture's 2.3 lane) |

- A predicate is a Python expression over `q` (the DSL question, no phrase) and `n` (the question's numbers as `Fraction`s, in question order). It may call `search(pattern, text)`, `len`, `any`, `all`, `abs`, `min`, `max`, `gcd` (of whole numbers; a value that is not whole raises; W-CAP 2026-10-06, so a predicate can size a reduced fraction for the W2 cap), and nothing else; comparisons, `+ - * %`, indexing and slicing (`n[0]`, `n[1:]`) and generator expressions are allowed. The linter compiles it with a closed evaluator (`lanes.compile_predicate`); any other name or call fails L66.
- **A predicate string has no invalid escape (v2.2, S22 2026-09-27) [L66, L82].** A regex backslash is written `\\` inside a predicate string: `search('mod \\d+ that', q)`, not `search('mod \d+ that', q)`. `compile_predicate` turns the interpreter's invalid-escape warning into a compile error. Python 3.11 warns and keeps the backslash, 3.12 raises a SyntaxWarning, and a later Python refuses the source, so the lane would change from admitted to broken with the interpreter. The 63 v2.1 cases were rewritten by a one-off script (S22 scratch, not in the tree) that doubled the backslash and checked that every compiled string constant was unchanged.
- L66, over the lane's draws in the coverage seeds (1-400): a predicate that never fires fails (it is not evidence: write it against a real instance), unless the coverage note cites `held-out seed S` for a seed S > 400 whose draw is one of the block's lanes and on which the predicate fires; the linter draws seed S and checks it (bands 2-6 build, 2026-09-27: a held-out admission over seeds 401-1200 found a truncated quotient in 2.17.5 and a two-fraction fallback in 3.13.4 that seeds 1-400 never draw); a predicate that fires on every draw fails (the lane is empty: its status is `none` or `beside`); a predicate that raises fails. And a record whose own instance matches a predicate of its lane fails (the record would be dropped at admission).
- **No predicate reads the answer (v2.2, REVIEW-2 B-1) [L66, L82].** `lanes.compile_predicate` rejects the name `a` in every predicate: `bind:` (it would let the answer choose the trace shape) and `degenerate:`/`exclude:` alike. A degenerate or exclude predicate that reads `a` drops exactly the draws whose answer disagrees with some rule, so the tool channel teaches a rule the DSL channel breaks: 32.11's `degenerate: search('^yes', a) and …` removed every "parallel columns, target in the span" draw, and in the tool channel "parallel ⇒ no" became 100% true while it is wrong on 526 of 1,508 parallel DSL draws (REVIEW-2, seeds 1-2000). Ruling (orchestrator, 2026-09-26): the old 32.11 lanes are `beside`; the corrected 32.11 sibling is the tool channel. v2.1's default "degenerate and exclude may read `a`" is reversed. A q-only predicate removes questions, never conditions the answer on them: the answer stays a function of the question on the kept draws.
- The coverage note names each predicate's §8 requirement: `excluded: <what> (§8 B-n)` or `degenerate: <what> (§8 B-n)`.
- The lane stays `record` while at least one template and at least one instance are clean. It is `beside` when every template blocks. Reason: admission filtering changes no old stage and keeps the clean data (Std-08 STYLE-QUESTION, 2026-09-26). REVIEW-1 M-2 found the opposite choice made for 71.7 (54/400 draws, sent to `beside`); with `degenerate:` the same defect keeps the lane.
- **A degenerate majority does not change the status (v2.1, G3 item m).** v2 said "most instances are clean", which G3's band-15 lanes L04 (77/149 degenerate) and L06 (60/120) break while their clean draws are good data. The share decides nothing about a record: admission drops the degenerate draws, and the kept draws are the questions the tool channel sees. The degenerate property is read from the question's numbers, so the tool channel's question distribution differs from the DSL channel's only in instances the question itself marks; no answer information enters. What the share does say is that the old generator draws mostly trivial instances, which is a repair-queue item. So a predicate that rejects more than half of a lane's draws needs its count in the coverage note, `degenerate: 77/149 (§8 B-n)`, and L66 checks that the count is there. A predicate that rejects every draw still fails (the lane is empty).
- **A floor on what a predicate keeps (v2.2, REVIEW-2 M-14) [L66].** The count alone licensed any share: REVIEW-2's mutation that rejects 90 of 97 draws passed with the count in the note. A predicate that rejects more than half of a lane's draws now fails L66 unless the note also cites `maintainer ruling <id>` and the §0 row of that id names L66 and the substage. No such ruling exists at v2.2; the lanes it hits are listed in §13 for the maintainer. Rejected: a fixed lower floor (a quarter, a tenth), which would be a number nobody decided.

Admission applies these predicates in `tool_records/admission.py` (Spec 02
P-04, EMT), with the same `compile_predicate`: a predicate that does not
compile, or reads `a`, fails closed (EMT, 2026-09-26).

### 6.5 Every generator of a stage is drawn (GEN, 2026-09-27) [lint L11, L16, L71]

Training draws a stage's sample from every generator the stage registers:
the shard builder assigns each sample `rng.choice(GeneratorRegistry.for_stage(stage))`
(`datasets/shard_manager.py`). So the tool path draws every generator too.
Until 2026-09-27 it drew only the first registered name, and 31 substages
(2.14, 3.2, 6.2.1-6.2.5, 6.3.1-6.3.8, 6.9.1-6.9.4, 6.10.1-6.10.6,
6.11.2-6.11.4, 6.12.1-6.12.3) had 60 generators, and 220 (stage, lane)
pairs, that no tool record, admission run or lint rule had seen.

- **The seed scheme.** Generator j of stage s at seed n is
  `sample_draw.draw_sample(generator_j, stage=s, sample_seed=n)`: the draw a
  training shard makes when it assigns generator j to a sample with sample
  seed n. Every generator is drawn over the same seed range (1-400 for
  coverage, the run's `--seeds` at admission). The generator index j is the
  position in `GeneratorRegistry.for_stage(s)` order, the list the shard
  builder chooses from; index 0 is the generator the single-generator path
  drew, so its draws, and every record, exemplar and admitted row built on
  them, are unchanged byte for byte (checked on every registered substage,
  seeds 1-50).
- **The key is (stage, lane, seed).** Two generators of one stage draw at the
  same seed, so (stage, seed) no longer names one instance. The generators
  of one stage draw disjoint lanes (measured: 31 stages, seeds 1-400, no
  lane drawn by two generators), so (stage, lane, seed) does. The drawer,
  the linter and admission check it: two generators that draw one lane at
  one seed raise `DrawKeyCollision` and stop the run; a run never lets one
  draw shadow another. A record header already names stage, lane and seed;
  the linter finds a record's draw by all three (L11), keys duplicates by
  (stage, lane, seed, source) (L16), keys admission predicates, L53 answer
  sets and L92 largest records by (lane, seed), and admission keys outcomes
  and exemplars by (stage, lane, seed).
- **Coverage is over every generator.** L71's live lanes of a substage are
  the lanes of all its generators over seeds 1-400, so a generator with no
  coverage row fails L71 for each of its lanes, and admission rejects its
  draws `no_lane_block`. A lane whose coverage row is `none` (and so has no
  lane block, L67) rejects `status_none`, not `no_lane_block`: that code
  means a coverage hole. Admission with `--stages` keeps every draw of the
  selected stages; only `--lanes` drops the draws of other lanes.
- **A substage's module is its generator 0's.** L77 partitions substages by
  (module of generator 0, band) and `dump_lanes.py --module` selects by it: a
  substage has one coverage block, which covers the lanes of all its
  generators.
- **Tools.** `make_record.py --lane L` renders the draw of lane L at the seed
  (without `--lane`, generator 0's); `--show-draw` prints every generator's
  draw at the seed. `sample_stage.py` and `dump_lanes.py` print every
  generator; `sibling_gates.py` measures a stage over all of them.

## 7. The typed comparator [lint L36, L37, L54, L88]

The linter compares values, never bytes. The lane block's `type:` selects how
both sides are read (v2.2; v2.1 had `type:` and `read:` in every record
header). A Lean block's labels are its `verdict:` labels and read as `label`.
A Python block whose program prints a value for some draws and a label for
others declares each label outcome as `type: <label> => label` beside the
value's plain `type:` line (8.2 prints `no solution` or a pair). A guess that
is one of the declared labels takes the label outcome; any other guess the
value outcome.

| type | the guess reads as | the program output reads as |
|---|---|---|
| `int` | integer: optional sign, digits or 3-digit groups joined by `,` (`1,476` folds to 1476), optional trailing `°` | sign and digits only |
| `rational` | integer, `p/q` in lowest terms with q > 1, decimal (`2,052.13`), mixed number `a b/c` with 0 < b < c, gcd(b, c) = 1, sign in front | `p` or `p/q` in lowest terms (`int`, `Fraction`, sympy `Rational` print so) |
| `decimal` (R-9) | a decimal numeral: sign, digits or groups of three joined by `,`, optional `.` and fraction digits (`9,700.20`, `−101.8`, `13`); no `read:` line | the `Decimal` print: sign, digits with no comma, optional `.` and fraction digits; a fraction, an exponent (`1E+1`), `Infinity`, `NaN` are unreadable. Equal when sign, digits and scale are equal (`7.00` is not `7`) |
| `decimals` (maintainer 2026-10-05) | a `read:` line whose template lists every capture, one space apart (`read: x = $0 \text{ or } x = $1 => $0 $1`); each capture is read as type `decimal` | the stdout split on single spaces, two or more parts, each read as type `decimal` | equal as multisets of (sign, digits, scale): `830.4 1006.0` is the DSL's `x = 1006.0 or x = 830.4`; `830.4 1006` is not |
| `expr` | a sympy expression (`√41` → `sqrt(41)`, `9t` → `9*t`, `π` → `pi`) | a sympy expression |
| `lexpr` (v2.3) | an expression or one equation in the question's letters: every one-letter name is a symbol (`E` and `I` too, never Euler's number or the imaginary unit), juxtaposed letters multiply (`ri` → `r*i`), `π` is pi; no `read:` line (the whole guess is read) | a sympy expression or `Eq(lhs, rhs)` in one-letter symbols; the calls `sqrt`, `Rational`, `Eq` and the constants `pi`, `oo` are read, any other name of two or more letters is unreadable (`xy`, `ab + 1`) |
| `label` | the text | the text |
| `set` | an unordered collection | an unordered collection (a set, or a list read without order) |
| `list`, `tuple` | an ordered collection | an ordered collection |
| `vector` | a list | a `Matrix` flattened, or a list |
| `matrix` | a nested list | a `Matrix` as rows |
| `record` | through `read:` | a tuple (or whatever `read:`'s template builds) |
| `power` (S3-CG) | one power `b^{e}` (`11^{4}`, `4^{−3}`, `(−2)^{3}`, `x^{12}`; `^e` without braces too), kept unevaluated; any other guess reads as an `expr` value; no `read:` line | `b**e`, `b**(-e)`, `(-b)**e` (`sympy.Pow(b, e, evaluate=False)`) kept unevaluated; any other print reads as a value |
| `family` (S3-CG) | every integer point of a line: `x = −3 + 9t, y = 3 − 8t` (components put in the sorted order of their names), `∅`; `read:` lines apply (`no integer solutions => set()`) | a set holding one tuple of expressions linear in one parameter with integer coefficients (`{(9*t_0 - 3, 3 - 8*t_0)}`, `sympy.diophantine`), or `EmptySet` |

- Scalars are equal when `simplify(a − b) == 0` (exact `Rational` equality when both are rational). An `int` type also requires both sides to be integers.
- **LaTeX answers (S3-CG).** A `rational` guess may be `\frac{p}{q}` of two numerals, sign in front, under the `p/q` rules (lowest terms, q > 1). A plain `expr` guess (no `read:` line) that writes LaTeX (`3\sqrt{55}`, `\frac{x + 2}{x + 8}`, `11^{12}`, `\ln(12)/13`, `ln(79)/3`) is rewritten into the DSL it spells before it is read, so it reads exactly as the same answer in DSL notation, never more leniently. A LaTeX command with no reading is unreadable. The family files' LaTeX `read:` lines (`\frac{$0}{$1} => $0 / $1`, `$0\sqrt{$1} => $0 * sqrt($1)`) are no longer needed for `expr`.
- **`power` (S3-CG, DESIGN-GUIDE N-42).** Where the answer is a power (the exponent rules of 6.9.x), `same` compares values and `same_form` (L95) also requires the same base and exponent: `14641` and `121**2` are refused for `11^{4}` (`answer_form_mismatch`). The `read: $0^{$1} => $0 ** $1` line with `type: expr` evaluates the power and admits the value; a power lane uses `type: power` (the comparator type of the op `power_rule`). Since W-LIBFIRST (2026-11-07) no Python lane uses it: `power_rule` is retired and the 6.9.x power lanes are `none` (DESIGN-GUIDE N-171); the type stays for a lane whose answer is a power.
- **`family` (S3-CG).** Two families are equal when they are the same set of integer points: the directions are equal up to sign and the points differ by a whole multiple of the direction (`t -> −t`, `t -> t + k` and the parameter's name are notation). One member point, a direction twice as long, a line beside it, or the components swapped are refused. The form is the value (L95 passes when `same` does).
- **A restated argument (S3-CG).** An op may declare that its DSL answer restates one of its arguments after a word (`square_roots_mod` restates the modulus: 16.1 `{1, 3} mod 4`). Under the op's comparator type the compiler reads such a guess through a `read:` line that holds the guess's own spelling of that argument's value (`{$0} mod 4 => {$0}`), and only when the value is the argument's value; `{1, 3} mod 5` for modulus 4 falls to the lane's lines and is refused. A lane never writes this line.
- **The box transcribes the print (v2.5) [L95].** A Python program must print the DSL answer in its form, not only its value (`comparator.same_form`). Form is sympy structure after `signsimp` on both sides, elementwise for collections and side by side for equations; where a sign sits is notation (`-E/(V - λ)` prints `E/(λ − V)`), and a one-element list reads as its element (`[-2]` for `−2`). `int`, `rational` and label values have one form. A value-equal print in another form hides a step between the print and the box, the same magic jump the DSL traces forbid: 6.10.1 printed `log(3125)/log(5)` and boxed `5` on 40 of 40 admitted draws, 6.11.4 printed the fraction it was asked to rationalize, and B2 design drafts printed `20*x**3 + 28*x**2` for "Factor 20x³ + 28x²". Admission rejects such a draw as `answer_form_mismatch`, and variant binding only binds a program that prints the answer's form. A draw whose DSL answer is itself in the wrong form (6.3.1 "Factor fully" answered `5x(3x^2 + 4x + 1)`) is a generator defect: it is rejected, not matched. The lane block names such draws in `form-reject: D-38 factor_gcf=8,39,...` [L96]: which side is wrong is a judgment (6.13.4 `υ − (ρ − 1)×d` is a fine DSL form that `solve` prints expanded, and a `collect` variant fixes it), so the list is written by hand, filed in the repair queue, and checked seed for seed.
- **`lexpr` (v2.3).** Two equations are equal when their left sides are equal and their right sides are equal, each by the scalar rule: `y = 2x + 1` and `Eq(y, 2*x + 1)` are equal, `y = 2x + 1` and `2x + 1 = y` are not (the DSL answer fixes which letter it solves for). The plain `expr` type reads `E` as Euler's number and `I` as the imaginary unit, which is right for the stages that write them (`e^x`, complex numbers) and wrong where they are letters; `lexpr` exists so that neither reading changes for the lanes that use the other. A `read:` line with `lexpr` fails L67.
- **The readers are strict and bounded (v2.2, REVIEW-2 M-7; the contract of `tool_records/comparator.py`, owned by EMT).** An `int` or `rational` guess, output or scalar `read:` capture is a numeral, never an expression: `2+3`, `10/2`, `3/1`, `5.0`, `18 × 82`, `(1,476)` and `1/2+1/3` are unreadable, not evaluated. Every other type goes through the bounded evaluator: at most 4,096 characters; an exact rational power whose result passes 65,536 bits is refused before it is computed; an exponent above 256 in absolute value over a symbolic, irrational or matrix base is refused; a rational exponent with denominator above 64 is refused; a non-finite exponent, division or `%` by zero and a `nan` result are refused; `0`, `1` and `−1` to any power are allowed. Every exception while reading becomes a reject (`guess_unreadable` / `output_unreadable`, L36/L37 in the linter); no exception escapes and nothing runs unbounded (`9^9^9` is refused at once). v2.1 read `2+3` and `(1,476)` as integers, let `5%0` raise and hung on `9^9^9`.
- Any decimal point in the program output fails: it means a float reached the answer. One exception: under type `decimal` (R-9) the point is the answer's, and the output must be the decimal numeral itself.
- `read: <pattern> => <template>` maps the guess to a value. A slot placed directly inside `[ ]` or `{ }` in the template is a list slot (its commas separate elements); every other slot is a scalar (thousands separators folded), and a scalar slot that reads as a collection is an error. `$0`, `$1`, ... in the pattern capture text; the template is Python literal syntax in which `$k` is replaced by the capture read as DSL notation, and `'$k'` by the capture as a string. Examples: `read: x = $0 => {$0}`, `read: rank=$0,nullity=$1 => ($0, $1)`, `read: $0 at x=$1 => ($0, [$1])`, `read: $0 mod $1 => ($0, $1)`.
- **Several `read:` lines (v2.2, SIB-BESIDE-N16).** A value lane whose DSL writes one value as a word and the rest as numbers or sets (`no solution` for ∅, `undefined` for ∞) declares the word as a label read beside its capture read: `read: no solution => set()`. A pattern without `$k` matches only the guess it spells; the first matching line applies; a guess that matches none is read by the plain type. Rejected: one read per lane (v2.2 draft), which could not read `{3, 7}` and `no solution` in one lane, and a verdict label for ∅, which §5.6 rejects (the empty set is a value).
- **Every capture reaches the template [L88] (v2.2, REVIEW-2 B-4).** Each `$k` of a `read:` pattern appears in its template; the comparator refuses a read that drops one (`read_captures_unused`). 24.10's `read: 3+$0+x+$1 => $0` dropped `$1`, so `3+4+x+999` compared equal to the true answer.
- **Names and maps in a `read:` (v2.6, `comparator.quote_names`).** In a list slot of a `read:` template (`[$k]` or `{$k}`), a bare name reads as a string, never as a sympy symbol: `union=[$0] => {$0}` reads `union=[a,b]` as `{'a', 'b'}`, the value a program that holds the question's names as strings prints. A name is bare when it stands alone between delimiters (`,`, `:`, `;`, or a bracket that is not a call's): `(a,c)` reads as `('a', 'c')`, while `2a`, `x + 1`, `sqrt(a)` and `Max(a, b)` keep their reading. `E` and `I` are names there; `π` and `∞` stay constants. A capture of `k:v` entries in `{$k}` reads as a dict (`degrees=($0) => {$0}` reads `(a:1,b:0)` as `{'a': 1, 'b': 0}`), and two dicts are equal entry by entry, in value and in form (L95). A list-slot capture may be empty: `intersection=[$1]` matches `intersection=[]`, and `{$1}` then reads as the empty set (never the empty dict), `[$1]` as the empty list. Measured before the change: every `read:` line of every family file, applied to the records of its lane and to seeds 1-50 of its stage, 7,041 guesses: no guess changes its selected line or its value.
- A `read:` template must keep the order the question asks for: an answer the DSL writes as an ordered triple is read into a tuple, not a set (REVIEW-1 m-11, 8.7). [review]
- For a Lean record, the hole is read the same way (`!![1, 2; 3, 4]` → a matrix, `![1, 2]` → a list, `{3, 7}` → a set, `∅` → the empty set) and compared with the guess.

## 8. Family-file format [lint L01, L67, L70-L87]

### 8.1 Record block

````text
```record
stage: 8.1
lane: boundary_residue
seed: 7
source: sampler
tool: python
kind: value
tokens: 58
---
<the record bytes, from the question to <|endoftext|>>
```
````

Header keys, exactly these: `stage`, `lane`, `seed`, `source` (`sampler` or
`beside`), `tool`, `kind`, `tokens` (the SmolLM2 count of the record bytes,
EOS included), and optionally `note`. The header names the record and its
instance; everything a record shares with its lane is in the lane block.
v2.2 moved `type` and `read` to the lane block and derives the holes, so
`type:`, `read:` and `hole:` in a record header fail L01 with the move named.
`kind` stays: L09 checks it against the outcome the guess selects, which
keeps a mislabelled record visible. v1's `polarity` key is gone (§5.3). The record's key is `<stage>/<seed>/<source>`, unique
across all files. Records are rendered by `make_record.py`, never typed.

### 8.2 Control block

````text
```control
of: 16.9/7/sampler
wrong: 17 ; 30
---
<the parent's Lean body with every hole position set to the wrong values>
```
````

Optional, value records only (§5.4).

### 8.3 Coverage block

In §1 of every family file, one block per module (or explicit stage list):

````text
```coverage
module: number_theory/strategy.py
stage | lane | tool | status | note
8.1 | boundary_residue | python | record |
8.2 | no_solution | python | beside | §8 B-1: every template states no solvable instance
```
````

- `module:` names a generator source path fragment; the linter enumerates the module's substages. `stages:` lists substages explicitly: alone when the module is wider than the family, or together with `module:` when one module is split across several family files. In a run over all family files, the union of the split blocks' `stages:` must equal the module's substages, each claimed once (L77).
- The rows equal the live lanes of those substages over seeds 1-400, of every generator each substage registers (§6.5), each exactly once across all files (L71, L72). v2.4: a dual lane (§6.1) has one row per tool; two rows of one lane are allowed only in bands 15, 16, 20, 23, 31, 35 and only with different tools.
- `record` needs a sampler record of that lane, `beside` a beside record, `none` a reason and no record (L74-L76).
- Every `§8 B-n` a note cites must exist in the cited file's §8 table (L78).
- A lane whose largest record is over 512 tokens says so in its note: `over 512: <why no shorter faithful form exists>` (L91, §9).

### 8.4 Lane block [lint L57, L66, L67, L82-L87]

Every lane with records has exactly one lane block, in §5 of the family file,
above the lane's first record. It is the lane's contract, and in v2.2 it is the
whole contract: the record body is a function of the block, the question and
the guess (the *fill*, §8.4.5). The emitter writes the fill, and the linter
checks that each record is it byte for byte (L83). v2.1: one block may cover
several lanes of one substage (`lane: a b`), and the `record` lanes of one
template group must share one block (§5.3, L53).

**v3.0: which parts of §8.4 govern which lanes.** A lane block is an op lane
(§8.5) unless it is one of the raw lanes the v3.0 status counts. The keys of
§8.4.1 that type the answer and gate the draws (`stage`, `lane`, `tool`,
`kind`, `type`, `read`, `hole-type`, `wording`, `form-reject`, `degenerate`,
`exclude`) keep their meaning in an op lane. The template language (§8.4.2),
bind lines (§8.4.3), `proof:` lines and computed slots (§8.4.4) and the
template fill (§8.4.5) govern raw lanes, and the pinned template fixtures
the op tests compare against (`tests/tool_records/ops/fixtures/lean_template_lanes_*.md`).
An op lane's fill is the op compiler's output (`ops.compile.fill_variants`),
and L83-L85 hold it to every rule they hold a template fill to. The two
examples below are raw-lane illustrations; the 2.3 lane of the second one is
an op lane today (`op: evaluate(m1)`, band-02-arithmetic/multiplication.md).

````text
```lane
stage: 16.9
lane: compatible_pair
tool: lean
kind: value
type: record
read: $0 mod $1 => ($0, $1)
hole-type: ℕ ; ℕ
bind: #1=q2 #2=q1 #3=q4 #4=q3
signature: theorem t : (∀ x : ℕ, x % #1 = #2 ∧ x % #3 = #4 ↔ x % ?2 = ?1) ∧ ?1 < ?2 := by
proof: (value) => refine ⟨fun x : ℕ => ?_, by norm_num⟩
proof: (value) => omega
---
  intro v1 v2 h
  <the uniqueness proof, §5.4>
```
````

(An illustration of the keys; the fixture lane `16.9` holds the checked block.)

````text
```lane
stage: 2.3
lane: multiplication_1_2_digit
tool: python
type: int
---
print(#q1 * #q2)
```
````

#### 8.4.1 Keys

| key | count | tools | meaning |
|---|---|---|---|
| `stage` | one | both | the substage |
| `lane` | one | both | one or more lane names of the substage, space-separated (v2.1); each (stage, lane) has one block across all files, except a dual lane (§6.1, v2.4), which has one block per tool |
| `tool` | one | both | `python` or `lean` |
| `kind` | one | lean | `value`, `claim`, `verdict`, or `value verdict` (v2.1; §5.3); a Python lane is `value` and may omit it |
| `type` | one, plus one per Python label outcome | both, except a verdict-only Lean block | the comparator type of the value outcome (§7); a Python block adds `type: <label> => label` for each label its program prints (v2.2, moved from the record header) |
| `read` | zero or more | both | the `read:` patterns of the value outcome (§7) (v2.2, moved from the record header). The first line whose pattern matches the whole guess applies; a pattern without `$k` is a label read that matches only the text it spells (`read: no solution => set()`); a guess no line matches is read by the plain `type:` |
| `hole-type` | one | lean value, claim | one Lean type per hole, ` ; `-separated: the type of `vk` in `u` and `rv`, and the rule that renders each hole from the guess (§8.4.5) |
| `bind` | zero or more | both | which question position fills each slot, for the questions its predicate selects (§8.4.3) (v2.2); v2.4: a Python line may list program variants, `alt=1\|2\|3` |
| `signature` | one or more | lean value, claim | a whole signature-line template, `theorem t ... := by`; several lines are surfaces (in a `value verdict` block the i-th is surface i) |
| `verdict` | one or more per label | lean verdict | `<label> => <signature-line template>`; several lines of one label are its surfaces, in order (v2.1) |
| `proof` | one or more per outcome | lean | `<outcome>[#i] => <tactic line>`: the record's own tactic lines, in order, for the outcome `(value)`, `(claim)` or a label, on every surface or on surface `i` (§8.4.4) (v2.2) |
| `refute` | as needed, may repeat | lean verdict | `<label> => <tactic>` proves that label's statement false at this record's instance; `(value) => <tactic>` proves `¬ ∃ v…, <value statement>` at a label record (§5.3). A repeated key adds tactic lines; spaces after `=> ` indent them; slots are filled (v2.1) |
| `witness` | as needed, may repeat | lean verdict, claim | the tactic lines of `theorem w : ∃ <data binders>, <hypotheses>` when the signature carries hypotheses (§5.3, v2.1); slots are filled |
| `neq` | at most one | lean value | the tactic that proves `wrong ≠ value` in control refutations; default `norm_num` |
| `form-reject` | at most one | python | v2.5 (L96): `D-<n> <lane>=<seed>,<seed> ...`, the coverage draws whose program prints the DSL answer's value in another form, with the repair-queue entry that files why. Admission rejects every such draw as `answer_form_mismatch` at any seed; the lint requires the listed seeds to equal the measured ones exactly |
| `wording` | at most one | both | the question numbers that are wording or structure, not givens; exempt from L30/L31. Seen in the v2 census: the `= 0` of a standard-form equation that `sympy.solve` assumes, the origin `(0,0)` of a lattice path, angle labels `∠1`, `∠2`, a bound `0 <= x` that the carrier ℕ states. This is v2's answer to REVIEW-1 m-1 ("say when a given may be dropped"): only as a declared `wording:` number with its reason. Whether 23.12's constant CRT pair qualifies is the family agent's call, made in the open. A wording number is exempt in every record of the lane, so a given of the same value is not checked there; keep the list minimal and give each number a reason in §9 of the family file |
| `degenerate`, `exclude` | zero or more | both | admission predicates (§6.4) |

`hints:` is retired in v2.2 (L67 names it): hint lists are text of the
`proof:` lines (§5.5). The keys `proof`, `refute` and `witness` keep the
spaces after `=> `, which indent a nested tactic line.

After `---`: a Python lane's program template (alternatives separated by a line
`====`; v2.4: a bind line may list several of them as variants, §8.4.3); a Lean value lane's uniqueness proof, each line indented 2 spaces,
with no banned token (L57). Claim and verdict lanes have no body.

#### 8.4.2 Template language

A template is the literal text of a Python body or of a Lean signature line,
with these slots:

| slot | matches | grounded |
|---|---|---|
| `#k` | a numeric literal the question states; the same `k` twice means the same text | yes: the value must be a question number |
| `##k` | a literal run the question states: numbers joined by `, `, `; `, `/` and spaces (a matrix or set body) | yes |
| `#qN` | the N-th number of the question, in question order | yes |
| `?k` | the record's k-th hole, derived from the guess (§8.4.5) | the hole |
| `@k` | an operator or relation the question writes: `+ - * / // % ** < ≤ > ≥ = ≠ ∣`; the same `k` twice means the same one | |
| `%k` | a letter the question writes (v2.3): bound to a `vN` ref only (§8.4.3), filled with the letter as the question spells it. A Python name (`%1 = sympy.symbols('%1')`) or a Lean binder name. A question with fewer than N letters is a fill error (`the question has N letter(s)`), never a default letter | the name: L93 |
| `&k` | a structure the question states (v2.6): bound to a `dN` ref only (§8.4.3), filled as a Python literal by the fill table below. Python only: a Lean block has no structure slot (L82). A question with fewer than N structures is a fill error (`the question has N structure(s)`) | yes: L97 |
| `~k` | a propositional formula the question states (v2.7): bound to an `fN` ref only (§8.4.3), filled as its Python expression: `!a` → `not a`, `a&b` → `a and b`, `a\|b` → `a or b`, `a^b` → `a != b`, `a->b` → `a <= b`, `a<->b` → `a == b`, a variable `P` → the name `P`. The fill writes the expression in parentheses and the canonical printer (§4.1) then drops the ones its context does not need. The variables take the truth values 0 and 1, the values a DSL answer prints. Python only: a Lean block has no formula slot (L82). A question with fewer than N formulas is a fill error (`the question has N formula(s)`) | yes: L97 |
| `#(k)` | a question literal in argument position: bare when nonnegative, parenthesized when negative (`Set.Icc #(1) #(2)` matches `Set.Icc (-2) 0` and `Set.Icc 2 5`, never `Set.Icc (2) 5` or `Set.Icc -2 0`); the same `k` as `#k` holds the same value (v2.1, G8 item d) | yes |
| `?(k)` | the record's k-th hole in argument position, parenthesized exactly when it is not atomic (`IsLeast S ?(1)` matches `IsLeast S 7` and `IsLeast S (-7)`) (v2.1) | the hole |
| `{= e}`, `{(= e)}` | a number computed from the record's slots and holes (§8.4.4); the second form is parenthesized when it is not atomic, as `?(k)` | tactic lines only (L67) |
| `$k`, `±` | retired in v2.2 with `hints:` (§5.5); v2.1 used them in hint templates only | |

A template that names `#qN` for a question with fewer than N numbers does not
match that record, and the next alternative is tried (v2.1, G1: v2 reported it
as an L32 template error).

**The fill table (v2.6, `lane_spec.structure_literal`).** A structure slot
writes the question's structure as a Python literal, elements in the
question's order:

| the question writes | `dN` fills | `dN:list` fills |
|---|---|---|
| a name `a`, `q0`, `y1` | `'a'` | the same |
| an integer `3`, `−3` | `3`, `-3` | the same |
| `p/q`, a decimal `2.5` | `Fraction(p, q)`, `Fraction('2.5')` | the same |
| `[a,e]` | `{'a', 'e'}`, a set | `['a', 'e']` |
| `{a,e}`, `\{a,e\}` | `{'a', 'e'}` | the same |
| `(a,e)` | `('a', 'e')`, a tuple | the same |
| `[(a,a),(e,a)]` | `{('a', 'a'), ('e', 'a')}` | `[('a', 'a'), ('e', 'a')]` |
| `(a↦1,e↦1)`, `(a:1)`, `\{0↦y1\}` | `{'a': 1, 'e': 1}`, a dict, in any bracket | the same |
| `[[b,e],[a]]` | `[{'b', 'e'}, {'a'}]`: a set cannot hold a set, so the outer `[...]` is a list | `[['b', 'e'], ['a']]` |
| `[]`, `{}`, `()` | `set()`, `set()`, `()` | `[]`, `set()`, `()` |

Reason: a structure is one given, so it is bound whole, and the fill writes
it in the Python type its brackets mean. The DSL writes a set as a sorted
list (`union=[a,c,d,e]`), so `[...]` is a set unless the lane says the order
is data (`dN:list`: a coefficient list, values aligned with weights). Names
are strings because they name the members of a finite set, not unknowns: a
sympy symbol is an unknown that may equal another, so
`sympy.Intersection(FiniteSet(a, e), FiniteSet(a, b, d))` stays unevaluated
and `sympy.FiniteSet('N')` raises (sympy 1.14.0). The fill has no rule for an
empty map (`()` is the empty tuple): no generator measured in the B35 scope
writes one.

Every other character is fixed text. **A number in fixed text is a lane
constant: writing it in the template is its declaration** (REVIEW-1 B-3a). So
in a record, every number is a question number (through a grounded slot) or a
declared constant, and nothing else can appear. Together with L30/L31 (every
question number reaches the body or statement) this is the grounding check.
A Python lane may list alternative templates where the question's own
expression changes shape (a term that is absent when its coefficient is 0),
and, since v2.4 (R-A), as program variants of one bind line (§8.4.3): several
correct programs for one question, one picked per draw by the draw key. A
variant is a template like any other: grounded, canonical when filled, and
subject to every rule of §4. Parentheses around a negative argument are not a change of shape: write
`#(k)` or `?(k)`, not two templates. In the two band 65-66 files, 208 of the
334 `signature:` templates carry a parenthesized slot `(#k)` or `(?k)`;
writing each such slot and its bare twin as `#(k)` or `?(k)` merges them into
about 259 templates (A1b's count, 2026-09-26; the rest vary by binder order,
coefficient shape and min/max, which the question writes).

Question numbers are read with both readings of a comma group: `63,144` is
63144 or the two elements 63 and 144, because the old question alone cannot say
which (§3.1).

`scripts/trace_design/migrate_v22.py` drafts the v2.2 keys of a v2.1 block
(§12.2). `scripts/trace_design/lane_bootstrap.py <file>` drafts the lane
blocks of a v1 file from its records: it generalizes each literal position to `#qN` or `#k`
when it varies across records and keeps it fixed when it does not, marks the
holes, builds verdict tables from the guesses, and guesses a hole type and a
uniqueness proof by the pinning form. The draft is a starting point for the
writer, not a standard: a literal that is equal in every record of the file is
kept as a constant even when it is a question number in general, and the
proof guess is right only for the simple forms.

#### 8.4.3 Bind lines (v2.2, P-A) [lint L82, L84]

A template says what a record looks like; a bind line says which question
position fills each slot. Without it, the question alone did not fix the
body: when a question states the same number twice or two numbers could fill
two slots, the matcher accepted either reading, and the emitter had to search.

```text
bind: [<predicate> =>] <slot>=<ref> <slot>=<ref> ... [alt=<i> | alt=<i>|<j>|...] [surface=<i>]
```

| ref | stands for |
|---|---|
| `qN` | the N-th question number, in question order, both readings of a comma group merged (`1,476` is 1476), without a sign |
| `sN` | the same number with its unary minus when the question writes one (`−7` in `x = −7`); equal to `qN` for an unsigned number |
| `cN` | the N-th number as a signed coefficient: negative when a minus, unary or binary, stands directly before it (`x^2 − 6x + 3` gives `c2` = −6). A template writes an operator and a magnitude apart (`x ^ 2 @1 #1 * x`); a computed slot that needs the signed value (a vertex `{= -#9 / 2}`) binds a slot to `cN` |
| `qN.i` | the i-th part of the N-th number read as a list (`(119,120,169)` is one number with parts 119, 120, 169) |
| `oN` | the N-th operator inside the question's `$…$` spans, transcribed by the §4.3 glyph table (`\times` → `*`); a unary minus belongs to its number, not to this list. Inside a `$…$` span a minus after a letter or a run of letters is binary (v2.3): `$ri − G = p$` is r·i − G, so its `−` is an operator. v2.2 read a run of two or more letters as a prose word everywhere, and 5.8.3 lost that `−` on 399 of 1,200 draws |
| `vN` | the N-th letter of the question's `$…$` spans, in question order, a repeated letter counted at each occurrence as `qN` counts numbers (v2.3): `$r + i = G$ for $r$` gives `v1`..`v4` = r, i, G, r. Fills a `%k` slot only |
| `dN` | the N-th structure the question states, in question order (v2.6, `lane_spec.question_structures`), filled by the fill table (§8.4.2). Fills a `&k` slot only |
| `dN:list` | the same structure with every `[...]` filled as an ordered list (v2.6) |
| `fN` | the N-th propositional formula the question states, in question order (v2.7, `lane_spec.question_formulas`), filled as its Python expression (§8.4.2). Fills a `~k` slot only |
| `qN..qM`, `qN..`, `sN..` | a run of numbers N to M (or to the last), joined by `, `; fills a `##k` slot |
| `pN..pM`, `pN..`, `pN..-K` | a parts run: numbers N to M (to the last; to the K-th before the last), each comma group read as its parts, unary minus kept, joined by `, `; fills a `##k` slot. `S={22,44,93,189}` gives `22, 44, 93189` under `q1..` and `22, 44, 93, 189` under `p1..`. A set the question writes without spaces has no merged reading (W-PM F-18: v2.1 filled 26.1 with `93189` and lint passed, since the least element did not change) |

- **What a letter is (v2.3, `lane_spec.question_letters`).** A letter is one character of `A`-`Z`, `a`-`z`, `Α`-`Ω` or `α`-`ω` inside a `$…$` span. Letters that touch are separate letters, because the DSL writes a product by juxtaposition (`$ri$` is r, i). A function name is a letter (`$G(x) = 5/(x + 99)$` gives G, x, x): the reader cannot tell a call `h(l + k)` from a product, so the lane block says which letters it uses. A subscript is not part of its letter (`x_1` is the letter x and the number 1, §4.3). `e`, `E` and `I` are letters, not constants: the generators draw them as variables. These are not letters: `π` (the constant); the letters of a LaTeX command (`\times`, `\Delta`) or of a `\text{…}`, `\mathrm{…}`, `\operatorname{…}`, `\mbox{…}` group; anything outside a `$…$` span (prose). A letter whose NFKC form differs from itself (`µ` U+00B5) is a fill error, since Python would read it as another name (`μ`); a Lean fill also refuses `λ`, `Π` and `Σ`, which are Lean syntax.
- A letter slot `%k` takes `vN` and nothing else; `vN` fills no other slot; `v0` is not a ref (L82).
- **What a structure is (v2.6, `lane_spec.question_structures`).** A bracket group `[...]`, `{...}`, `\{...\}` or `(...)`, inside or outside a `$…$` span, whose opener follows `=`, `:` or `∈` (spaces between allowed), and whose content is atoms and groups joined by one separator kind per level (`,` or `;`), or map entries `k↦v` / `k:v` whose key is an atom. An atom is a name (a letter, then letters, digits or `_`) or a number (an optional minus, digits without a leading zero, then `/digits` or `.digits`). A parenthesis group needs a separator or an entry, and a group that mixes entries and plain items is no structure. A group that does not parse is skipped and the scan goes on inside it. So `L=[a,e]`, `f=(a↦1)`, `accept=\{q0\}` and `steps∈\{1,2\}` are structures; `f(a,b)`, `E[X]`, `Find $(x,y)$`, `$[ABD]$`, `rows=[00,01]` (a digit string) and `π=[π,2]` are not. The opener rule is measured: a reader that took every bracket group with a comma flagged 139 stages, most of them notation; this one flags 88, of which 18 are notation or Lean binder text (the B35 scope measurement, §13).
- A structure slot `&k` takes `dN` or `dN:list` and nothing else; `dN` fills no other slot; `d0` is not a ref (L82).
- **What a formula is (v2.7, `lane_spec.question_formulas`).** A Greek letter other than `π`, not preceded by a Latin or Greek letter, then `=`, then text that parses whole in the generators' notation and ends at the end of the question or before a space, `,`, `.`, `;` or `)`. The grammar, loosest first: `<->`; `->` (right-associative, `a->b->c` is `a->(b->c)`); `|`; `^`; `&`; prefix `!`, a parenthesized formula, or a variable, one capital letter `A`-`Z` other than `T` and `F`. This is the precedence of `core.boolean_expr.parse_expr`, the generators' own evaluator, which reads `T`, `F`, `0` and `1` as constants; a formula that holds one is not read (a fill error if a slot needs it, never a misread variable). So `φ=((P&Q)->!R)` and `ψ=(!P|Q)` are formulas; `Σ=Cov(x,y)`, `κ=|x·f′(x)/f(x)|`, `θ=2π/3`, `φ=p&q` and `φ=P_1` are not. Measured: over seeds 1-20 of every generator of every substage (1305 substages, 27,140 draws), 36 stages give a Greek letter a value, and the reader reads a formula in 10 of them, 34.1-34.7 and 34.10-34.12, on every draw (§13).
- A formula slot `~k` takes `fN` and nothing else; `fN` fills no other slot; `f0` is not a ref (L82).
- A number slot `#k` (and its argument form `#(k)`) takes `qN`, `sN`, `cN` or `qN.i`; a slot that only a computed slot reads is bound like any other (L82 counts the slots of the `proof:` lines); a run slot `##k` takes a run; an operator slot `@k` takes `oN`. `#qN` needs no bind: it is `sN`, the number as the question writes it. A bind may still map `#qN` to another ref.
- The first line whose predicate holds selects the binding. A line with no predicate always holds; a block has at most one, and it is the last line. A block with no `bind:` line fills `#qN` only, so any `#k`, `##k`, `@k`, program alternative or surface needs a bind line (L82).
- `alt=<i>` picks the i-th Python program template and `surface=<i>` the i-th Lean surface, both 1-based. When the block has more than one of either, every bind line names it (L82).
- **Program variants (v2.4, R-A) [lint L82-L85, L94].** A Python bind line may list several alternatives, `alt=1|2|3` (1-based, each once, in any order). The draw key picks one per draw: index `int(sha256(f"{stage}|{lane}|{seed}").hexdigest(), 16) % k` over the k listed alternatives, in listed order (`lane_spec.DrawKey.variant`); in a dual lane (§6.1) the index is `(hash // 2) % k`, because `hash % 2` already picked the tool and with an even k the plain rule would tie the variant to the tool. The pick reads only the draw key, never the answer. Every variant obeys all of §4 (exactness, grounding, one print, no hand algorithm of the stage, straight-line), and the linter holds each to it on every admitted draw: L84 fills, canon-checks and ground-checks every variant, L85 runs every variant and each must print the DSL answer, and L94 checks each one's names. A record equals the fill of one variant of its bind line (L83). A line with one `alt=` fills exactly as in v2.3, and a bind line with a variant list needs the draw key: without one the fill is the error `no_draw_key`, never a default variant. Lean blocks have surfaces, not variants.
- A bind line binds exactly the slots of the templates it can select: a slot left unbound or a slot bound for nothing fails L82.
- The predicate is the §6.4 language over the question `q` and its numbers `n`, **without `a`**: the binding chooses the trace shape, and the shape is a function of the question (§6.4, L82).
- L84 fills every admitted draw of the lane's coverage seeds (1-400): some line must select it, the fill must succeed, and the filled body must be canonical (Python) and grounded (L30, L31); v2.4: for every program variant of the line. L85 runs every distinct filled Python program (every variant) and compares its output with the draw's DSL answer. L86 kernel-checks one emitted Lean record, with its `u` and exclusivity theorems, per (outcome, bind line, question template) that no exemplar covers. So a bind line is checked on the questions it selects, not only on the records a writer chose.

Rejected (ADM alternative c): no bind line, and the emitter tries each
reading and keeps one that runs to the right answer. That reads the answer to
choose the body, so the question alone would not fix the trace, and it costs
one program run or Lean check per candidate per draw.

#### 8.4.4 Proof lines and computed slots (v2.2, P-B) [lint L83, L87]

v2.1 checked the signature against the lane and left the tactic lines to each
record. 81 of 308 Lean outcome groups in the v2.1 files had more than one
proof text (S22 survey, 2026-09-26), so the tactic lines were a free choice
the question did not fix. v2.2 moves them into the block:

```text
proof: <outcome> => <tactic line>          every surface
proof: <outcome>#<i> => <tactic line>      surface i only (1-based)
```

- `<outcome>` is `(value)`, `(claim)` or a label of the table. The lines of one outcome (and surface) are the record's tactic lines in order, without the base indent of 2 spaces; spaces after `=> ` are the nested indent.
- Every outcome of the block has lines, for every surface or for each surface, not both (L87). The banned tokens of L44 are checked with slots removed (L87).
- The lines may use every slot of the record: `#k`, `#(k)`, `##k`, `@k`, `#qN`, `?k`, `?(k)`.
- **Computed slots.** A proof constant that varies with the instance and is no question number or hole (a witness, a bound, a factor, a hint centre) is `{= e}`, or `{(= e)}` in argument position. `e` is a closed expression over `#k`, `#qN`, `?k` and integer constants, with `+ - * / // % **`, comparisons, `x if c else y`, generator expressions and `abs min max len sum any all range isqrt gcd lcm`. It is evaluated over exact rationals and printed as a Lean rational literal (`7`, `-7`, `7 / 2`). An expression that fails on an instance is a fill error (L83 on an exemplar, L84 on a draw), never a silent default. Computed slots stand in tactic lines only: a statement or a program states question numbers and lane constants (L67).

Rejected: keeping the per-record tactics with a review rule (the v2.1 state,
which let 81 groups drift), and a tactic generator per family in code (which
moves the contract out of the family file and out of the linter's reach).

#### 8.4.5 Typing, holes and the fill (v2.2, P-C, P-D) [lint L54, L67, L83]

- **Typing.** `type:` and `read:` are lane keys (§7). An outcome's type is the plain `type:` for the value outcome and `label` for a label. 32 blocks of the v2.1 files had records whose headers disagreed on type or read (S22 survey); a lane key cannot disagree with itself.
- **Holes.** A value or claim record's holes are its guess, read with the lane's `type:` and `read:`, split into one part per `hole-type:` entry, and each rendered as the Lean literal of its type: rationals in lowest terms (`-7 / 2`), `√` and `π` forms (`3 * √2`, `5 * π / 6`), `⊤` for ∞, sets ascending with `∅` for the empty set, tuples, vectors `![…]` and matrices `!![…; …]`. The rendering is `lane_spec.lean_literal`; a hole type it has no rule for fails L67. Over the v2.1 exemplars this rule reproduced 584 of 587 written holes; the other 3 were spellings the rule replaces (`√2` for `1 * √2`, `44` for `4 * 11`).
- **The `open` line** is derived from the notation table of §5.1 over the filled signature and proof lines (P-D). No key declares it.
- **The fill** (`lane_spec.fill_record_body`): Python, the selected bind line's program template with its slots filled; v2.4: with a variant list, the variant the draw key picks (`lane_spec.fill_variants` returns every variant, in listed order). Lean, `import Mathlib`, the derived `open` line, the outcome's signature template for the bind line's surface with its slots and holes filled, then the outcome's `proof:` lines filled and indented 2 spaces. The outcome is the label the guess equals, else the first pattern label it matches (§5.3), else `(claim)` in a claim block, else `(value)`.
- **L83**: every record in a family file (sampler and beside) equals its fill byte for byte; the linter shows the diff. v2.4: with a variant list, the fill of one of the line's variants (the diff is against the variant the draw key picks); a sampler record of a dual lane has the tool its draw key picks. The record emitter calls the same function, so emitter and linter cannot disagree about a body.

#### 8.4.6 Why lane blocks (REVIEW-1 B-3)

v1 linted each record alone. It checked that the value was right, never that
the statement or program was about the question (REVIEW-1 §3: `theorem t :
(11 : ℕ) = 11` for "compute 3^100 mod 35" passed as ML1, and
`print(171789 + 1)` for `205 × 838` passed as MP1), and nothing held the lane
to one template. The lane block makes
three things checkable: grounding (§8.4.2), one template per lane (L32), and
the pinning proof (§5.4). v2.2 adds the fourth: the block is the record
(§8.4.5), so a record can no longer differ from its lane in a place no rule
reads.

### 8.5 Op lanes (v3.0, Spec 03) [lint L99, L100]

Status: NORMATIVE (v3.0, 2026-10-06). The op lane is the norm for every
Python and Lean lane; a raw template lane is the escape hatch (below). The
draft of 2026-09-30 (S3-2D) said that no lane used it; Spec 03 Phases 5-6
moved the lanes (tasks T-501 to T-609), and the counts are in the v3.0
status at the top of this file. Source:
[Spec 03](../../03-tool-program-compiler.md) §3.3-§3.7. DESIGN-GUIDE §2 says
what an op guarantees and what it does not, with the negative examples each
guarantee closes.

The registry at `5186f22` holds 142 Python ops (algebra 22, arith 35,
counting 20, discrete 6, equations 19, numtheory 40) with 1 to 4 emitters
each (18 ops have one emitter, 2 emitters declare a search loop), and 322 Lean
ops (235 value, 25 claim, 62 verdict). Every Python op has a parity generator
and a reference oracle (`tests/tool_records/ops/test_parity.py`).

A lane block states **what** to compute instead of the program:

````text
```lane
stage: 6.2.1
lane: foil_basic
tool: python
type: expr
op: expand(m1)
```
````

The op compiler (`tool_records/ops/compile.py`) writes the program: it reads
the question with the transcriber (`ops/transcribe.py`), resolves the op
line's references, checks their types against the op's parameters
(`ops/registry.py`), lets the draw key pick one emitter per op, and wraps the
result in the op's canonical print (`ops/printer.py`). For 6.2.1 seed 1 it
writes, byte for byte, the program the template lane writes.

**Grammar.**

```text
op: [<predicate> =>] <call>
call      := <op name> `(` [arg (`,` arg)*] `)`       op name: lower case, digits, `_`
arg       := <reference> | <call>                     a nested call passes its result
reference := mN | nN | vN | dN | fN | eN              N counted from 1
declare: functions=<letters joined by `,` | all | none> euler=yes|no divisor_product=yes|no pairs=tuple|interval letters=<letters joined by `,`> golden=yes|no imaginary=yes|no prose=<sequence | bare joined by `,`>
why-raw: <the op a raw-template lane misses, or why no op fits>
```

| reference | the question's | read by |
|---|---|---|
| `mN` | N-th `$...$` math span, as a typed value: `Expr`, `Eq`, `Rel`, ... | `ops.transcribe` (a span it cannot decide is residue, and a reference to it is the reject `unreadable_span`) |
| `nN` | N-th number (`Int` or `Rational`) | `question_numbers` |
| `vN` | N-th letter (`Symbol`) | `question_letters` (§8.4.3) |
| `dN` | N-th structure (`Structure[...]`, the type of its `dN` fill) | `question_structures` (§8.4.3) |
| `fN` | N-th formula (`Formula`) | `question_formulas` (§8.4.3) |
| `eN` | N-th expression written in prose, outside every `$...$` span (`Expr`; W-READ, 2026-10-17): a function head `p(x)=e`, a value `x0=e`, or a definite integral `∫_{a}^{b} (e) dx`, ended by the text alone; `head`, `name`, `variable` and `bounds` say which. W-READ2: a function head whose run ends in `on [a,b]` with two closed ends is read as e with `domain` (a, b); under `declare: prose=` a sequence head `a_n=e` (`sequence`) and a bare expression from its first letter written with a power (`bare`) are heads too | `ops.transcribe.read_prose` (residue `prose-*` where the text does not decide the span, `transcriber-residue.md` W-READ and W-READ2; the compiler declares a referenced `eN`'s letter as a lane-fixed template line, `compile.fixed_template`, which the emitter and the linter's record check both read, so L93 reads it). Adding it moved no `mN`/`nN`/`vN`/`dN`/`fN` reference of any draw (W-READ R3) |

- An op line holds references and nested calls only. A literal (`expand(3)`,
  `f(m1 + 1)`, a keyword argument) is refused when the block is parsed.
- Several `op:` lines select by question, with the predicate language of
  `bind:` lines (§8.4.3, never `a`): the first line whose predicate holds is
  used; at most one line has no predicate, and it is the last. No line
  selects: the reject `unbound_template`.
- `declare:` states a reading the question text does not decide
  (`transcriber-residue.md`): which letters before `(` are functions, whether
  an `e` power base is Euler's number, whether `a/bc` is a/(bc), whether a
  bare `(a, b)` is a point or an open interval (`pairs=`), whether `φ` is the
  golden ratio (`golden=yes`, W-56), whether `i` is the imaginary unit
  (`imaginary=yes`, W-READ2: 26.19 writes `55 + 40i` with i an index), and
  whether a prose `a_n=` or a bare `x²+…` is an expression (`prose=sequence`,
  `prose=bare`, W-READ2: a text rule would renumber the `eN` of 36.10 and
  read 141 stages' prose powers). The keys are `lane_spec._DECLARE_KEYS`;
  any other key is refused when the block is parsed (L99).
- `declare: letters=w` (S3-CG) names objects the question does not name, in
  order: distinct one-letter names, never a letter the question writes
  (`declared_letter_written`). An op that needs one (`inverse_function`'s swap
  variable, `Op.fresh`) takes the lane's first declared letters; a lane that
  declares too few is refused (`undeclared_letter`). L93 reads a declared
  letter as a lane-fixed name (the rule of 8.6's `t`): the compiled record's
  `template` is the declaration of the declared letters its program uses, and
  every other sympy symbol is still a question letter.
- An op lane has no program template after `---`, no `bind:` line and no
  `why-raw:`. `type:` is optional in a Python op lane: without it the op's
  comparator type applies (`expr` for `expand`). `read:` stays a lane key,
  because the DSL answer's format is the generator's, not the op's. A
  `read:` line parses the DSL answer's notation; it does not translate its
  words into the op's vocabulary (DESIGN-GUIDE N-101), evaluate the answer's
  form away (N-62), or rebuild a raw program's print object (N-80): where
  the family typing does one of those, the lane drops it and the op's type
  reads the answer. `wording:`, `form-reject:`, `degenerate:` and
  `exclude:` keep their §8.4.1 meaning.
- Program variants: the draw key picks among every applicable emitter (one
  per op in the call tree, in the op table's order) by the §8.4.3 rule,
  `DrawKey.variant(k)`. An op with one applicable emitter needs no key.

**What holds by construction** (the rules a template lane meets only by
lint):

| rule | why it holds in an op lane |
|---|---|
| grounding of values (L30 foreign numbers, L97 foreign structures and formulas) | every value is a transcriber atom's print; an op line has no literal |
| symbol names (L93) | a sympy symbol is declared only for a question letter the program reads (`ungrounded_name` otherwise) |
| every question structure and formula reaches the program (L97) | the compiler refuses an op line that leaves one unreferenced (`ungrounded_structure`, `ungrounded_formula`) |
| straight-line code, one print (L23, §4.4) | an emitter returns statements and a result expression; only the compiler prints (`emitter_prints` otherwise); every statement is an assignment to names, or the one search loop an emitter declares (`Emitter(loop=True)`, `compile.loop_problems`, §4.3), else the reject `emitter_statement` |
| read-once names (L28) | `compile.statement_problems` refuses a name bound twice, a name bound once and read fewer than twice, and an unpacked name never read (`emitter_statement`); a bound numeral is not refused there, only by L28 on the family file's records (DESIGN-GUIDE N-100, N-108) |
| canonical print (L98, Spec 03 §3.5) | the compiler prints through the op's printer: a set of numbers through `sympy.FiniteSet`, a set of names through `sorted`, a dict built in sorted key order, a tuple element by element; a value whose order is data (a list, a sympy set, a solver's list) as it is |
| canonical layout and imports (L20-L22) | the program is printed by `canon_printer`; imports are the names it uses |

**What is still checked.** Every compiled variant of every admitted draw
goes through L84 (compiles, canonical, every question number reaches the
program), L85 and L95 (prints the DSL answer, in its form), L94 (API
manifest) and L98 (two hash seeds). A question number the op's emitter
assumes and does not write is declared by the emitter
(`Prog.consumed`: the `= 0` of `sympy.solve(lhs, x)`), and counts as
`wording:` for that variant only. **W-OPFIX (2026-11-07): an argument is a
given.** `consumed` never exempts the number of a question-number argument the
op line passes (`compile.given_numbers`), so a program that drops one fails
L30 (on records, on L84 fills, in admission and in the parity test). The one
exception is a parameter the op declares `determined` with its reason: a value
the other arguments fix (the later terms of a listed sequence, the column
count of a written matrix, a leg of a Pythagorean triple), which every emitter
that leaves it out checks; `tests/tool_records/ops/test_determined.py` moves
the value by 1, 2 and 3 and requires the refusal. A class modulus, a bound or
a target is never declared. The hole this closes: the 8.3 emitters consumed the
modulus `m` and checked the one representative `n = r` (`math.gcd(1 + 96,
1 + 99)`, 251 rows), which §4.3 had rejected in v2.1. **L99** fails an op lane that does not
parse (a literal, a malformed call or `declare:` line, a `bind:` line or a
template in an op lane), names an unknown op, gives an op the wrong number
of arguments, or passes an argument whose type can never fill its parameter
(`solve_for(v1, m1)`); and, per draw, a reference the question does not
have, a span the transcriber cannot read, a type mismatch (`expand` of an
`Eq`), or no applicable emitter.

**Lean op lanes (T-403, T-606, T-608).** A `tool: lean` lane block may state
`op:` lines too. Its ops are `ops.lean.LEAN_OPS` (the area modules
`lean_geometry.py`, `lean_analysis.py`, `lean_analysis_verdict.py`,
`lean_proof.py`, `lean_counting.py`, `lean_numtheory.py` register into it).
An op takes question references only (`mN`, `nN`, `vN`, and `dN` for a whole
question set), builds the statement with a builder of `ops/lean.py`
(`value_eq`, `is_least`, `verdict`, `claim`, ...), and writes a named proof
recipe; the value of a value outcome comes from the guess. The lane keeps
`kind:`, `type:` and `hole-type:`, and a key the op does not give is refused
(`op_typing_mismatch`), never obeyed. A verdict op lane declares each label
as `type: <label> => label`; the op decides the outcome from the question's
numbers and refuses a guess that names another (`verdict_disagrees`) or an
instance no label describes (`verdict_undecided`). A claim op whose
statement holds the evaluated target computes the value and refuses a guess
that differs (`value_disagrees`, F-1). The theorems the linter checks beside
`t` (`u`, `ht`, the refutations, `w`) come from the builder's statements
(`emit.check_theorems`, L56, L57), and the answer marks from
`ops.lean.answer_marks` (§5.3). `lean_static_problems` is L99 for a Lean op
lane.

**The escape hatch** (Spec 03 §3.7). A raw template lane stays legal where
no op fits. A family file whose header (the text before its first fenced
block) holds a line `Op lanes: migrated` requires `why-raw:` on every raw
Python lane, naming the op it misses or why no op fits: admission rejects a
draw of one that does not (`raw_lane_unexplained`), and L100 fails the
block. `docs/specs/03-tool-program-compiler/raw-lanes.tsv` lists every raw
Python lane key that remains (39 rows at `5186f22`); **L100** fails a raw
lane key the ledger does not list (the count per band may only go down), an
op lane the ledger still lists (remove the row in the same change, so the
count cannot rise back), and, in a full run, a ledger row with no Python
lane block. The lint report prints the count per band.

The ledger and `why-raw:` cover Python lanes only (`ops.compile.raw_lane_problem`,
`lint_records.raw_lane_findings` skip a Lean block). A raw Lean lane is
therefore held to the rest of the lint (L32, L50-L57, L83-L87) but nothing
counts it or asks for its reason. At `5186f22` there are 37 raw Lean lane
keys: 36 `beside` lanes and 15.8 `tree_colorings`.

### 8.6 Other blocks

No fenced `python` or `lean` block appears outside a record or control. Every
program and proof in a family file is therefore executed or kernel-checked.
Statement templates live in lane blocks; other examples go in `text` blocks.
DSL records and command output go in `text` blocks. (L80, L81)

## 9. Token budget (R5, R9, REVIEW-1 M-1, m-2) [lint L17, L91, L92]

**Length never rejects a tool record** (maintainer ruling 2026-09-26). No record is
truncated and no lane drops its large instances. Spec 02 C-12, §6.5 step 6 and
§7.3 are amended to match: the 512 limit binds DSL records only, and admission
stores every tool record's token count.

- The linter counts every record with the SmolLM2 tokenizer (L17). A record over 512 tokens is a WARNING with its count, never a failure.
- A lane whose largest documented record is over 512 tokens carries `over 512: <reason>` in its coverage note (L91). The reason says why no shorter faithful form exists.
- **Shortest faithful form stays a hard review rule.** Among equally faithful forms the shorter one is the standard; where §4 or §5 fixes a form, that form is the standard whatever its length. A long record is allowed; a record that is long because a shorter faithful form was not written is a defect. [review]
- **Largest instance (m-2).** A family file includes, for each lane whose size varies, the record with the largest token count over the lane's admitted draws in seeds 1-400 (v1 said "by question length", which measures template wording, not size). [review]
- **A stated largest record is measured (L92).** A prose line `Largest admitted record of seeds 1-n: seed S, K tokens` states the largest record the next ` ```lane ` block fills over its admitted draws, seeds 1 to the lint's `--coverage-seeds` (400): K is the largest count and S a seed that reaches it. S must have a sampler record in that block, of the lane of the draw that reaches K (m-2 made mechanical; two generators draw at one seed, §6.5); among tied seeds a recorded one is required when one exists. The linter recomputes S and K from the fills and fails on a mismatch or a missing record. `lint_records.py --rewrite-largest FILE...` replaces S and K with the measured values (S: the smallest recorded tied seed, else the smallest tied seed) and keeps the text in the line's parentheses (the historical figures). It never adds a record: a missing one is rendered with `make_record` and named in the `Records: seeds` prose. The line is tool output: never edit S or K by hand.

Training on records over 512 tokens needs a batcher that packs by token count
(owner A2; commit f8e855a added one, off by default).

**Which form is counted (v3.0).** `tokens:`, L17, L91 and L92 count the
stored form (§2). The record a SmolLM2 run trains on is the trained form,
which is longer (over the 107,705 Python rows of bands 2-6: 16 to 278 tokens
more, median 29; Spec 03 T-210). Admission writes `trained_tokens` and
`trained_over_512` on admitted rows, counted with the trainer's own tokenizer
builder (`tool_records/trained_form.py`). Moving L17, L91 and L92 to the
trained count is open (Spec 03 T-210, not checked); until then quote
`trained_tokens` for a SmolLM2 budget, never `tokens:`.

## 10. Lint rules

`v2` marks a rule that is new or changed in v2, `v2.1` one new or changed in v2.1, `v2.2` one new or changed in v2.2, `v2.3` one new or changed in v2.3, `v2.4` one new or changed in v2.4, `v2.6` one new or changed in v2.6, `v2.7` one new or changed in v2.7. A row that names Spec 03 is new or changed in v3.0. Rules that check a stored-form byte (L02-L07, L17) read the stored form (§2).

| id | rule | reason |
|---|---|---|
| L01 | header keys exactly as §8.1; `expect-fail:` only in the self-test fixture; v2.2: `type:`, `read:`, `hole:` in a record header fail with the move to the lane block named | a record is only checkable when every fact about it is declared; v2.2 P-C |
| L02 | record bytes match §2 | one layout; the grammar of Spec §3.2 |
| L03 | `<|tool|>` name equals the header tool | the header is what coverage counts |
| L04 | tool allowed in the band (§6.1); v2.4: bands 15, 16, 20, 23, 31, 35 allow Python beside Lean | Spec C-10; R-C |
| L05 | no special token in question, body or guess | Spec §3.4 `special_in_body` |
| L06 | body: no blank line, no leading or trailing newline, no tab, no trailing space | whitespace is a free choice |
| L07 | guess: one line, non-empty, no surrounding space | the extraction reads the span as is |
| L08 | no ASCII minus in the guess; v2: an ambiguous hyphen in the DSL answer (§3) fails | R3; m-5 |
| L09 | kind and type valid for the tool; `record` type has `read:`; v2 kinds `value`, `claim`, `verdict`; v2.2: the record's kind is the kind of the outcome its guess selects (the type checks moved to L67) | §5.3, §7 |
| L10 | the (stage, seed) draws through the training path | no invented instance |
| L11 | header lane equals the `problem_type` of a draw at the record's seed; the draw is the one of the stage's generators that draws that lane (§6.5) | coverage is per lane |
| L12 | question = live spun question, byte for byte (§2.1; v2.8, R-10: no phrase); a dual lane's question ends with its tool's identifier line and no other question has one (§2.1, T-012) | no invented question bytes; one tool token per question |
| L13 | guess = the DSL answer with U+2212 minus | R3 |
| L14 | a beside record differs from the old record and has a `note:` whose `§8 B-n` citations exist (v2) | R1; ML5 |
| L15 | source is `sampler` or `beside` | §8.1 |
| L16 | record keys (stage, lane, seed, source) unique; a control's `of:` names one record | controls and coverage refer to records by key; two generators draw at one seed (§6.5) |
| L17 | `tokens:` equals the SmolLM2 count of the stored tag form (§2). Spec 03 T-210: admission also writes `trained_tokens` on every admitted Python row, the count of the §3.1 render (question, tool call, program, `<tool_response>`, EOS) with the SmolLM2 run's tokenizer (`tool_records/trained_form.py`, the trainer's builder); L17, L91 and L92 move to that count band by band at migration (Spec 03 Phase 6, `lint_records.trained_count`) | R9 is measured, not estimated |
| L18 | retired in v2.8 (R-10: no phrase bank) | |
| L19 | v2: a beside guess is in canonical sibling notation (§3.1) | M-5 |
| L20 | the program parses | it is executed |
| L21 | the program equals its canonical print (§4.1, vendored printer) | §4.1; m-10 |
| L22 | import lines = the import table applied to the names used | R4 |
| L23 | straight-line statements only | §4.3 |
| L24 | exactly one `print`, last, one positional argument | §4.4 |
| L25 | no output-formatting construct | R2 |
| L26 | no float literal, no `int / int`; v2: no name on the float path (§4.3) | exactness; MP4 |
| L27 | no bare library name | §4.2 |
| L28 | no dead binding, no double binding; v2: no name read once (sympy symbols exempt); v2.1: no bound numeral, and the names of one tuple unpacking are exempt from "read once" (`_` for an unread one) | §4.3 names rule; M-7; G1, G4 |
| L29 | the print argument is not a constant, and an integer answer above 1 is not a literal of the program unless the question shows it | the program computes the answer; MP1 |
| L30 | v2: every question number appears in the program (lane `wording:` excepted); every `#k` slot holds a question number; v2.1: digits inside a name (`y0`, `t1`) are not question numbers; digits after a LaTeX command or `_` are; W-OPFIX (2026-11-07): in an op lane an emitter's `consumed` never exempts the number of an argument unless the op declares the parameter `determined` (§8.5) | B-3a; G6 |
| L31 | v2: every question number appears in the Lean statement (lane `wording:` excepted); every `#k` slot holds a question number; v2.1: the dimension of `EuclideanSpace ℝ (Fin n)` grounds nothing (a matrix dimension does) | B-3a; m-1; G2 |
| L32 | v2: the program or signature matches a template of its lane block (a verdict record: its own label's templates); every hole has a position in the template; v2.1: a `#qN` beyond the question's numbers is no match, `#(k)`/`?(k)` check argument parentheses; v2.4: a program variant (§8.4.3) is a template of the block like any other | one template per lane; B-3; G1, G8; R-A |
| L34 | the program exits 0 within 10 s, without stderr, in `./.venv/bin/python -I` with no prelude; v2.2: the body runs in the pyexec bwrap sandbox (`tool_records/pyexec.py`, the executor admission and RL use), and a body that failed any static rule at its record is not run (fail closed); a sandbox that cannot start fails L51 | R4: imports are complete; REVIEW-2 M-5, §3 row 15 |
| L35 | two fresh runs print the same bytes | determinism under hash randomization |
| L36 | the printed value equals the guess under the typed comparator; no decimal point in the output | R2 |
| L37 | the guess is readable as its type | §7 |
| L40 | line 1 `import Mathlib`, no other import | R4 |
| L41 | one declaration `theorem t`, one-line signature ending ` := by`, at line 2 or 3 | §5.1 |
| L42 | tactic lines indented by an even number ≥ 2, non-blank | §5.1 |
| L43 | the `open` line is exactly the notation table's namespaces, or absent | R4 |
| L44 | banned tokens: `sorry`, `admit`, `native_decide`, `set_option`, `push_neg`, `exact?`, `apply?`, `rw?`, `simp?`, comments, bare `decide`, `open ... in`, `axiom`, `unsafe`, `opaque`, `implemented_by`, `extern`, `ofReduceBool`, `#` commands | Spec §5.5; §5.5 here |
| L45 | hypothesis names are `h<digits>` or `ih` | §5.2 |
| L46 | data binders in `fun` and statement `∀`/`∃` are typed; proof binders are not typed | §5.2 |
| L47 | no bare library name (`sqrt`, `cos`, `choose`, `gcd`, ...) | §5.1 |
| L48 | v2: all records of a lane have the same `open` line | m-7 |
| L49 | v2: one statement form per concept (§5.6): no `[MOD`/`[ZMOD`, T-CRT over ℕ, no-solution systems as `↔ False`, `.1`/`.2` not `.mp`/`.mpr`; v2.1: an extremum over a bound one-variable function is `(f '' D)` or `(Set.range f)`, any other extremum set a set-builder with `v` or a question name; a gated modular value is not a `Finset.filter`; v2.2: a subset of a domain is the separation form `{x ∈ D \| p x}`, not `{x : T \| x ∈ D ∧ p x}` | M-6; G8 item k; item l; W2F |
| L50 | Lean kernel check passes (§5.5) | the record is a proof |
| L51 | v2: every Lean run that was needed actually ran (§11); a run that did not is a failure, never a rejection, never cached | B-4 |
| L52 | v2: kernel time (wall minus import floor) within 10,000 ms, or within the lane's `kernel-budget:` on a ruled lane (`KERNEL_BUDGET_LANES`; a raise elsewhere fails); a measured time exists | M-11, W-15 |
| L53 | v2.1: over the coverage seeds, the `record` lanes of one template group share one lane block, and the group's admitted answers are not all one value; v2.4: per tool, and the group's `record` lanes have one tool set (§6.1; since T-012 also so the tool identifier line never names a lane) | item a; §6.2; R-C; T-012 |
| L54 | value kind: every hole occurs in the statement and reads equal to the guess; v2.2: the holes are derived from the guess (§8.4.5), and a claim hole occurs as a whole token in the stated type of a `have` or typed `obtain` line | R6; W2D |
| L55 | v1 only (retired in v2 with `polarity`, §5.3): a polarity record has `polarity: pos\|neg`, and `neg` exactly when the statement starts with `¬`. `lint_records.py` still holds it under `--rules v1` | v1 §5.3 |
| L56 | v2: a verdict record's label is in its lane's table; its other labels are refuted at its instance (`refute:`, unless the table is `P`/`¬ P`); over the coverage seeds the table covers every drawn label. v2.1: the table spans the template group; a value record refutes every label and a label record refutes the value outcome (`refute: (value)`); a verdict pair `P`/`¬ P` or a claim whose signature carries hypotheses proves them satisfiable (`witness:`); tactics get slot filling; the constant check moved to L53; v2.2: binders are hypotheses by type, `_` and a second defining equation included (§5.3), and a refuted valued outcome's `htrv…` checks; Spec 03 T-405: `=` / `≠` and `∈` / `∉` as the principal relation are `P` / `¬ P` (L-2, §5.3), and a Lean op lane's `u`, refutations and `w` come from its builder statements (`emit.check_theorems` over `ops/lean.py`; L-3), never skipped for want of a slot map: before the Lean op compiler existed (T-403, built 2026-10-01) such a record failed here | m-3; items a, b; G2, G7; REVIEW-2 B-3 a b, B-2; lean-recipes.md §5 |
| L57 | v2: a value lane declares `hole-type:` and a uniqueness proof; the theorem `u` built from each value record kernel-checks; v2.1: the banned-token check reads the proof with its slots removed; v2.2: beside `u`, `ht` checks that every hole elaborates at its `hole-type:` (§5.4) | B-1, R8; G3; REVIEW-2 B-2 |
| L58 | v2: every number in a claim record's guess occurs in the question or the body; v2.2: in the statement or on a `have`/typed `obtain` line, and that line is needed (the proof fails in Lean without it); Spec 03 T-405 (L-1): a guess number is read without its thousands comma (`21,609` is the Lean `21609`), so a comma guess is ablation-tested too | m-3; ML6; REVIEW-2 M-10; lean-recipes.md §5 |
| L59 | retired in v2.2: hint lists are text of the `proof:` lines and L83 checks them byte for byte. (v2: every hint list matches one of the lane's `hints:` templates; v2.1: `±` is the sign alone) | M-8; G8; P-B |
| L60 | a control names an existing Lean parent, has `wrong:` and only known header keys; v2: the parent is a value record | §8.2; m-3 |
| L61 | v2: a control's body is its parent's with every hole position set to `wrong:` and nothing else | B-3b; ML3 |
| L62 | v1: a control edits only numeric and polarity characters. v2: `wrong:` has one value per hole and differs from the true values | a control must move the value |
| L63 | Lean rejects every control with real output; v2: its first error is not on the signature line | B-3c; ML4 |
| L64 | v1: the rejection is not a parse or name error. v2: the refutation `¬ S[wrong]` built from `u` kernel-checks | B-3c |
| L65 | v1 only (retired in v2): every Lean lane has controls above and below | B-1 |
| L66 | v2: lane predicates compile, fire on some but not all draws, never raise, and do not match the lane's own records; v2.1: a predicate reads `n` inside a generator expression; one that rejects more than half the draws has its count in the coverage note; v2.2: no predicate reads `a`; more than half rejected needs a §0 maintainer ruling naming L66 and the substage (§6.4) | M-2; G6; G3 item m; REVIEW-2 B-1, M-14 |
| L67 | v2: every lane with records has exactly one well-formed lane block whose tool and kind match its records (v2.4: one per tool for a dual lane, §6.1, and a second block of a lane only in bands 15, 16, 20, 23, 31, 35); v2.1: `lane:` may list several lanes, `kind: value verdict`, outcome surfaces align, `witness:` only in verdict or claim lanes; v2.2: `type:`/`read:` well formed (one plain `type:`, Python labels as `type: <label> => label`, none in a verdict-only Lean block), every `hole-type:` has a literal rule, no computed slot in a statement or program, `hints:` retired; v2.3: a `lexpr` block has no `read:` line | §8.4; P-B; P-C |
| L68 | v2: a named Lean object used once in the signature is inlined; v2.1: a numeral is never bound | M-7; G4 |
| L70 | a coverage block declares `module:` or `stages:`; rows have 5 cells | §8.3 |
| L71 | coverage rows equal the live lanes of every generator of the substage (seeds 1-400, §6.5) | full coverage |
| L72 | no lane listed twice; v2.4: a dual lane has one row per tool, only in bands 15, 16, 20, 23, 31, 35 | one owner per lane |
| L73 | status is `record`, `beside` or `none` | §8.3 |
| L74 | a `none` row gives a reason | §6.2 |
| L75 | a `record`/`beside` row has a matching record with the row's tool (v2.4: per tool row of a dual lane) | coverage is backed by records |
| L76 | every record's lane has a coverage row that is not `none` | no orphan records |
| L77 | v2.2: per (generator module, band) unit from the curriculum registry, the coverage blocks that touch the unit partition its substages, whether they declare `module:` or only `stages:`; judged on a no-argument run or when the run holds every file that covers the unit, INCOMPLETE otherwise (v2.1 keyed on the `module:` field) | no substage falls between files; REVIEW-2 M-8 |
| L78 | v2: every `§8 B-n` a coverage note cites exists | ML7 |
| L80 | no fenced `python` or `lean` block outside records and controls | no unverified code in the data docs |
| L81 | no `<|tool|>` text outside a record block | every record is linted |
| L82 | v2.2: `bind:` lines are well formed (§8.4.3): refs of the right kind for their slots, predicates compile without `a`, at most one line without a predicate and it is last, `alt=`/`surface=` in range and present when there are several, each line binds exactly the slots its templates use; a block with `#k`, `##k`, `@k`, alternatives or surfaces has bind lines; v2.3: a letter slot `%k` takes `vN` and only it, `vN` fills no other slot, `v0` is not a ref; v2.4: a variant list `alt=1\|2\|3` names each alternative once, every one in range, and the line binds the union of their slots; v2.6: a structure slot `&k` takes `dN` or `dN:list` only, `dN` fills no other slot, `d0` is not a ref, and a Lean block has no `&k`; v2.7: a formula slot `~k` takes `fN` only, `fN` fills no other slot, `f0` is not a ref, and a Lean block has no `~k` | P-A; R-A |
| L83 | v2.2: every record equals the fill of its lane block (§8.4.5) byte for byte; v2.4: with a variant list, the fill of one variant of its bind line; a sampler record of a dual lane has the tool its draw key picks | P-A-P-D: the block is the record; R-A, R-C |
| L84 | v2.2: every admitted draw of the lane's template group (seeds 1-400) is selected by a bind line and fills to a canonical, grounded body; v2.4: every program variant of the line, with L93 and L94; v2.6: with L97; v2.7: with L97 over formulas too | P-A: a bind line is checked on every question it selects; R-A |
| L85 | v2.2: every distinct filled Python program of L84 runs (§4) and prints the draw's DSL answer under the typed comparator; v2.4: every variant, and a failure names its `alt=` | P-A; R-A |
| L86 | v2.2: per (outcome, bind line, question template), one emitted Lean record on a draw whose question is no exemplar's kernel-checks with its `u`, `ht` and exclusivity theorems (the §6.1 probe, made mechanical); a probe that did not run fails like L51. The first v2.2 linter probed only keys no exemplar covered, so a proof constant copied from the one exemplar passed (W-NT: 23.8 `(t - 108)`, 16.14 `10 * y < x`) | P-A, P-B |
| L87 | v2.2: every outcome of a Lean block has `proof:` lines, for every surface or per surface and not both; proof lines are indented by even numbers and carry no banned token | P-B |
| L88 | v2.2: every `$k` a `read:` pattern captures appears in its template (§7) | REVIEW-2 B-4 |
| L89 | v2.2: every Lean `verdict:` statement contains a question slot (§5.3) | REVIEW-2 B-3 c |
| L91 | v2: a lane whose largest record is over 512 tokens has `over 512: <reason>` in its coverage note | §9 |
| L92 | v2.2: each `Largest admitted record of seeds 1-n: seed S, K tokens` line names the seeds the lint measures and states the largest record the next lane block fills over its admitted draws, and that block holds a sampler record of seed S (m-2); `--rewrite-largest` regenerates S and K; v2.4: the record admission emits: the variant the draw key picks, and for a dual lane only the draws whose key picks the block's tool | §9, orchestrator 2026-09-27 |
| L93 | v2.3: every name a Python program declares with `sympy.symbols(...)` or `sympy.Symbol(...)` is a letter the question writes (`question_letters`, §8.4.3), unless it is fixed text of a template with no letter slot; a template with a letter slot has no fixed symbol name; no name is declared twice. Checked on each record (against its template) and on every filled draw of L84; admission rejects the draw as `ungrounded_name` | §4.3; orchestrator 2026-09-27 (letters) |
| L94 | v2.4: every module name (called or read) and every member a Python program uses is a `keep` entry of `configs/api_surface/manifest.yaml` (§4.2); builtins are not checked. Checked on each record and on every filled variant of L84; admission rejects the draw as `api_not_kept` | §4.2; R-B |
| L96 | v2.5: a block's `form-reject:` seeds equal, per lane, the coverage draws (seeds 1-400) whose filled program prints the DSL answer in another form, and its `D-<n>` is an entry of the repair queue; such draws are not L85 failures and never the L92 largest record | §7; the declared list cannot go stale |
| L95 | v2.5: a Python record's printed value equals its guess in form, not only value (§7, `comparator.same_form`); checked on each record and, in L85, on every filled variant of every admitted draw; admission rejects the draw as `answer_form_mismatch` | §7; no magic jump between print and box |
| L97 | v2.6: in a Python program whose template has a structure slot, every `&k` holds a structure the question states (its fill in either form), and every structure the question states reaches the program through a `&k` (`lane_spec.structure_problems`). Checked on each record and on every filled variant of L84; admission rejects the draw as `ungrounded_structure`. v2.7: in a Python program whose template has a formula slot, every `~k` holds a formula the question states (compared as parsed expressions), and every formula the question states reaches the program through a `~k` (`lane_spec.formula_problems`); admission rejects the draw as `ungrounded_formula` | §4.3 grounding, one level up from L30; §8.4.2 |
| L98 | Spec 03 (2026-09-30): every Python body (each record, and every filled variant of every admitted draw in L85) runs a second time under `PYTHONHASHSEED=1` (`pyexec.PyExecutor(hashseed=)`) and must exit 0 and print the same text as under 0; and every set display it prints, and the keys of every dict display, are in sorted order: natural order (strings by code point, real numbers by value, tuples lexicographically) or sympy's `default_sort_key` order, the order `sympy.FiniteSet` prints (`hash_scan.set_displays`, the one reader). A display the reader cannot parse fails. Print `sorted(...)`, iterate `sorted(V)` to build a dict, or print a `sympy.FiniteSet`. Lint only: admission does not reject it yet (checked at `5186f22`: `admission.py` runs no second hash seed); an op lane prints through its op's printer, which writes these forms (§8.5) | the `<tool_response>` is the stdout and the model's answer target (DESIGN-GUIDE §1.2, Spec 03 §3.5): a `str` set prints in hash-seed order (N-1, N-2) and a small `int` set in CPython table order (`{0, 9, 3, 6}`, N-3); no reader can predict either, and both passed every other rule |
| L99 | Spec 03 (2026-09-30, §8.5): an op lane parses (no literal, a well-formed call and `declare:` line, no `bind:` line and no program template in an op lane, at most one `op:` line without a predicate and it is last, `tool: python` or `tool: lean` (Lean op lanes since T-403; a Lean op lane is checked by `ops.lean.lean_static_problems`), `why-raw:` only on a raw lane), names registered ops with the right number of arguments, and passes no argument whose type can never fill its parameter (`solve_for(v1, m1)`); per admitted draw (seeds 1-400), every reference is one the question has, every referenced span is one the transcriber reads, the argument types match (`expand` of an `Eq`), some emitter applies, and the emitters return statements and a result the op's printer prints (an emitter never prints; codes `printer_error`, `emitter_prints`, `emitter_statement`). Every compiled variant then goes through L84, L85, L94, L95 and L98 | an op lane's program is written by the compiler, so a line that cannot compile on a draw leaves that draw with no program; literals are refused so that grounding (L30, L93, L97) holds by construction (Spec 03 §3.2) |
| L100 | Spec 03 (2026-09-30, §8.5, §3.7): every raw Python lane key (stage, lane) is listed in `docs/specs/03-tool-program-compiler/raw-lanes.tsv`, so the raw-lane count of a band may only go down; an op lane the ledger still lists fails (remove its row in the same change); in a full run a ledger row with no Python lane block fails; in a family file headed `Op lanes: migrated` every raw Python lane states `why-raw:` naming the op it misses (admission rejects `raw_lane_unexplained`). The report prints the count per band | the escape hatch must shrink, not grow (Spec 03 §3.7); a count over the files of one run cannot see a new raw lane, so the ledger is keyed by lane |

**Review-only rules** (no mechanical check): the program transcribes the
question and checks the definition (§4.3); names come from the question or the
lane block (§4.3, §5.2; a sympy symbol's name is checked by L93); a claim's `have` values are in pinning form (§5.3); `decide +kernel`
for decidable goals beyond the bare-`decide` ban (§5.5); the statement states
the question's property, not an arithmetic shadow (§6.1); a `read:` keeps the
answer's order (§7); shortest faithful form and the largest-instance record
(§9).

## 11. Lean runs and the cache (REVIEW-1 B-4, M-11)

Lean runs only on the 3070, through `scripts/trace_design/lean_check.sh`. The
linter sends 2 jobs at a time by default (`--jobs N`). The 3070 serves at most 4
checks at once through `lean_check.sh`'s slots, and every agent shares them,
so one lint run at the old default of 4 starved the others (v2.1, G6). Raise
`--jobs` only when no other agent runs Lean. One lint run sends one Lean job per distinct body: the
record body, plus `u` and the control refutations (value records), plus the
`refute:` theorems (verdict records). The verdict of each theorem is read from
its own line range of the output, so one bad theorem fails only itself.

**A run that did not run is never evidence.** A result counts as run only when
`lean_check.sh` exited 0 and printed a `#print axioms` line, or exited 1 and
printed at least one `<file>.lean:<line>:` message. Everything else is NOT RUN:
ssh failure (255), the 180 s remote cap (124), the local timeout, exit 1 with
no Lean message. A NOT RUN result fails L51 on the record or control, is never
counted as a rejection, and is never written to the cache. Before any job, the
linter asks the host for its environment (`lean_check.sh --env`); if that
fails, every Lean job of the run is reported NOT RUN and the run fails. v1
counted a control as "rejected by Lean" when the host was down, and cached it
(REVIEW-1 B-4, mutation HD).

Lean 4.31 tags its errors (`error(lean.synthInstanceFailed): ...`); the output
parser reads tagged and untagged messages. v1's parser read only untagged
ones, so some errors were invisible to its L64.

**Cache (M-11).** Results are cached by body and salted by everything that can
change them:

- Lean: the bytes of `lean_check.sh` and the remote environment `lean_check.sh --env` prints: the toolchain (`leanprover/lean4:v4.31.0`), the sha256 of `lake-manifest.json`, and the Mathlib revision (`fabf563a7c95a166b8d7b6efca11c8b4dc9d911f` on 2026-09-26).
- Python: the pyexec sandbox's environment digest (v2.2; v2.1 used `sys.version`, the sympy version and the venv path).
- L86 probes: the remote environment and a probe version tag.

**Signed entries (v2.2, REVIEW-2 M-11).** Every entry is `{"value", "mac"}`,
the MAC an HMAC-SHA256 over (salt, kind, body, value) under a 32-byte key in
`$TRACE_LINT_CACHE_KEY` (default `~/.config/olympiad-trace-lint/cache.key`,
mode 0600, made on first use). An entry whose MAC does not verify counts as a
miss and is re-run; the run log counts them. The cache directory is
`$TRACE_LINT_CACHE`, default `~/.cache/olympiad-trace-lint`; the linter
creates it with mode 0700 and refuses a directory another user owns or group
and other can reach. v2.1 used the shared `/tmp/claude-1000/trace-lint-cache`
with plain JSON: REVIEW-2 rewrote two cached failures to `rc: 0` and the next
run passed them. Rejected: storing only passes signed by the remote host (the
3070 holds no key today, and a signed failure is as useful as a signed pass).
`--no-cache` ignores the cache.

## 12. Migration guide for family agents (v1 → v2)

§12 to §12.6 are history: every family file passed them before Spec 03. A
lane moves to v3.0 by §12.7.

Do these in order, per family file. Do not edit old stages, `src/`, or another
agent's family file. Run everything with `./.venv/bin/python` and
`OMP_NUM_THREADS=1`.

1. **Re-render the records.** `scripts/trace_design/recanon.py <file>` rewrites every record in place to v2: the question from the sampler with the v2 phrase and position, beside questions with the v1 phrase stripped and the v2 phrase applied, canonical Python bodies, `kind: polarity` → `kind: verdict` with the `polarity:` line dropped, and fresh `tokens:`. `--check` reports what would change without writing. Read the diff.
2. **Draft the lane blocks.** `scripts/trace_design/lane_bootstrap.py <file>` prints a draft ` ```lane ` block for every lane with records. Paste each one into §5 above the lane's first record, then read every line:
   - a literal kept as fixed text is a lane constant; if it is a question number that happens to be equal in all your records, make it a slot;
   - the uniqueness proof is a guess by form; write the real one (§5.4 worked examples);
   - a verdict table needs `refute:` lines unless it is `P` / `¬ P` (or `=` / `≠`, `∈` / `∉` as the principal relation, §5.3);
   - `hints:` must cover every hint list the lane's records use, sign-normalized with `±` and `$k`.
3. **Apply the v2 rules the drafts will expose.** The one names rule (§4.3, §5.2): inline objects used once (L28, L68). The one-form table (§5.6, L49): `%` congruences over ℕ, T-CRT, `↔ False`, set-builder extremum sets, `.1`/`.2`. Every question given in the statement (L30, L31). Beside guesses in §3.1 notation (L19). Re-render a record with `make_record.py` after editing its body; never hand-edit question or token bytes.
4. **Controls.** Delete polarity controls (retired). Keep value controls only if they pass L61 (hole positions only), L63 and L64; a control that does not is deleted, not repaired by hand.
5. **Coverage.** Add `degenerate:` / `exclude:` predicates for the lanes REVIEW-1 M-2 and your own §8 name (§6.4); cite §8 ids that exist (L78); add `over 512: <reason>` where L91 asks; fix the band-9 statuses per §6.3; and for any template group that mixes tools and `none` lanes, name it in the notes (§6.1, M-9 pending).
6. **Lint until clean.** `./.venv/bin/python scripts/trace_design/lint_records.py <file>`. The file is done when it prints `SUMMARY PASS`. `--census PATH` writes per-rule counts to track progress. `--no-lean` is for iterating on static rules only: its run is INCOMPLETE and never counts as a pass.
7. **Findings outside this guide.** The REVIEW-1 findings owned by family agents are listed in §13 with the file they concern. Fix them in the same pass.

### 12.1 v2 → v2.1 (wave 2)

The v2 files pass the v2 lint. v2.1 changes rules, so a full run fails until
each file makes the steps below. One line per change; the census of what each
file breaks is `/tmp/claude-1000/a1b/census.md` (A1b, 2026-09-26). Do them in
this order, then lint (§12 step 6).

1. **Template groups (L53, §5.3).** For every L53 "share question templates" finding, merge the lane blocks of the group's `record` lanes into one block, `lane: <a> <b>`, whose table lists every outcome the group draws. The census has 36 such groups: 6.5.2, 6.5.4, 8.4, 8.6, 8.7, 16.9, 16.10, 16.11, 16.16, 23.1, 23.2, 23.8, 23.11, 25.13, 26.9, 27.2, 27.3, 32.1-32.12, 65.3, 65.5, 66.1 (3 groups), 66.2 (2 groups). A Python group gets one program template set for the group; if two lanes of a group need different programs, the question does not fix the trace shape and the group is a data defect to file, not to paper over with `====`.
2. **Disguised verdicts back to verdicts (§5.3).** A lane written as a value with a `False` or `∅` hole only to dodge v2's one-label rule becomes a verdict outcome in its group's block: 16.9 `incompatible_pair`, 16.11/23.1 `euler_invalid` (and any Fermat/Wilson reject lane), 25.6's `no solution`. A lane moved to Python for the same reason returns to Lean when its group passes the probe (32.8 `stage32_inverse_edge`).
3. **Value and verdict in one block (§5.3).** Where a group draws values and labels, write `kind: value verdict`, `refute: <label> => …` for every label at value records and `refute: (value) => …` at label records: 25.6, 16.9, 16.11/23.1, 32.8, 32.11, and 66.1's folds.
4. **Constant groups (L53).** A group whose admitted answers are one value is a copy: status `beside` or `none` (§6.2, §6.3), including value lanes v2 never checked. The census finds 16.16 and 23.11 `mod4_reject` (`no solution` on every admitted draw); 16.13 `small_table` is already `beside`.
5. **T-CRT guard (§5.6).** Every T-CRT statement becomes `(∀ x : ℕ, … ↔ x % M = R) ∧ R < M`; its `u` takes the guard from `h.2` (the fixture lane `16.9 compatible_pair` is the model proof).
6. **Gated modular values (§5.6, item l).** 16.11/23.1 (Euler, Fermat, Wilson): value `Nat.Coprime b m ∧ b ^ e % m = r`, rejection `¬ ∃ r : ℕ, …`, no `Finset.filter`; 23.12 keeps its conjunct.
7. **Extremum sets (§5.6, item k).** Over a bound one-variable `f`: `{v : ℝ | ∃ x : ℝ, x ∈ D ∧ v = f x}` → `f '' D`, `{v : ℝ | ∃ x : ℝ, v = f x}` → `Set.range f` (bands 65-66); the proofs stay; re-render and re-count tokens.
8. **Threshold (§5.6, item f).** Any `P v ∧ ¬ P (v - 1)` becomes `IsLeast {v : ℕ | P v} n` (band 15 already did).
9. **Ruling P3.** arithmetic-functions.md: the `lte_invalid` sibling labels are `LTE applies` / `LTE invalid`; delete the "pending P3" notes.
10. **Witnesses (§5.3).** Add `witness:` lines to verdict lanes whose `P` / `¬ P` signatures carry hypotheses (band 9: 9.2 `converse_parallel_check`, `reject_parallel_claim`, `reject_same_side_sum`, `same_side_converse`; 9.6 `reject_height_mismatch`, `validate_common_height`; 9.7 `reject_hypotenuse_claim`, `validate_special_ratio`) and to claim lanes with hypotheses (24.1, 24.3, 24.5, 24.13, 26.2, 26.3); G2's scratch non-vacuity proofs for 9.2 and 9.7 are the starting point.
11. **Numerals (§4.3).** Unbind every numeral: Python `n = 8` (8.1 `boundary_residue`; 8.7 `generate_primitive`, `boundary_gap_generate`, `recover_n_from_leg_hyp`, `reject_non_coprime_params`, `reject_same_parity_params`; 25 bindings) and Lean `(n : ℕ) (h1 : n = 25)` with `subst` (T-MF 16.12/23.4 `phi_tau_sigma`, 3 records; 66.5 `interval_projection_left` `z = -1`, 1 record) become the literal at each use.
12. **Tuple unpacking (§4.3).** 8.6: `x, y, g = sympy.gcdex(a, b)` replaces `e = sympy.gcdex(a, b)`, `g = e[2]` (−9 tokens).
13. **Argument slots (§8.4.2).** Collapse templates that differ only by parentheses around a negative argument into one with `#(k)` / `?(k)` (65-66 first).
14. **Hints (§5.5).** Write `± $1`, not `±$1`, in `hints:`.
15. **Identifier digits (L30, L31).** Drop `wording:` numbers that were only digits of names (26.7 `y0`, 27.13 `t1..t4`; also possible in 24.3, 24.10, 24.13, 25.2, 25.15, 27.3, 27.7, 32.11, whose questions carry name digits).
15a. **Predicates that index `n` (L66).** `n` loses name digits too. In 32.11 it drops from 10 (or 8) numbers to 6 on all 400 draws (`c1=[−4,−1], c2=[12,3], target=[2,2]` gives `n = [4, 1, 12, 3, 2, 2]`), so `n[-7]` raises IndexError and `n[-6]` moves: `c1` is `n[-6], n[-5]`, `c2` is `n[-4], n[-3]` (both 32.11 `degenerate:` lines). No other predicate indexes `n` in a stage whose numbers changed.
16. **Plane dimension (L31).** Where a question's `2` was grounded only by the `Fin 2` of `EuclideanSpace ℝ (Fin 2)`, state the given or declare it `wording:` with its reason: band 9 (9.x, 16 records), where the `2` is the angle label `∠2` and `wording: 2` is right (the `1` of `∠1` is already declared).
17. **Degenerate majorities (§6.4).** Put the count `hits/draws` of each predicate that rejects more than half the draws in the lane's coverage note (band 15 L04, L06 and others L66 names).
18. **Refute slots.** `refute:` and `witness:` tactics may now use `#k`, `#(k)`, `##k`, `@k` (and `?k` at value records); replace generic workarounds (32.5 `edge`) where a slot is shorter.
19. **Lint runs.** Run the files of one split module together (for example all four band 16-23 files) so L77 can PASS; `--jobs` defaults to 2.

### 12.2 v2.1 → v2.2 (the lane block is the record)

`scripts/trace_design/migrate_v22.py FILE ... [--check] [--report PATH]` does
the mechanical part in place; `--check` writes nothing. Per lane block:

1. **Typing.** The records' header `type:`/`read:` become lane keys. Mixed integer and expression types join to `expr`, integer and rational to `rational`; a Python block whose records print labels and values gets `type: <label> => label` lines (§7).
2. **Bindings.** Python: every candidate binding of the template slots to question references is filled and run on the lane's draws (seeds 1-400); a draw's good bindings are the ones whose program prints its DSL answer. Lean: a draw whose question template has an exemplar takes that exemplar's binding; other draws keep every grounded candidate, and L86 kernel-checks one of them per template. A question template no binding fits gets a permutation search in question order. Then a decision list: the fewest `bind:` lines, each with a `search('<phrase>', q)` predicate that is constant within a question template and never reads `a`, and one default line last.
3. **Proof lines.** Each outcome's tactic lines, generalized from its exemplars: a number that is a slot or hole in every exemplar becomes that slot, 0, 1 and 2 stay literal when they are equal in every exemplar. When the exemplars of one outcome disagree in a way no slot explains, the report says UNRESOLVED and the block needs a hand fix (a computed slot, one proof that covers every instance, or a `bind:` split by what the question shows).
4. **Headers.** `type:`, `read:` and `hole:` leave every record header; `hints:` leaves every block; `?k` in a template becomes `?(k)` where the written holes carried parentheses.
5. **Hand fixes, then re-render.** After a block changes, re-render its records with `make_record.py --family FILE` (the fill, §8.4.5) and lint. L83 shows the diff of any record that is not its fill; L84-L86 name the draws a bind line gets wrong.
6. **Re-render against the training draw (REVIEW-2 M-3).** Every trace-design script now draws through `datasets.sample_draw` (stage digit limits, `spin_problem_deterministic` at `seed + 0x5A17`), the path training shards and the emitter use (`sample_stage.training_draw`). v2.1 spun with `create_spinner(seed).spin_problem`, so L12 checked a question training never shows: REVIEW-2 measured 182 of 1,100 questions different, 91 of 100 on 2.3 and 3.3. Parity after the change: the linter's draw equals `tool_records.draw.Drawer.draw` on 160 of 160 draws (2.3, 3.3, 16.9, 65.3, seeds 1-40); 70 of those 160 questions differ from the old path. `make_record.py --rerender FILE... [--dry-run]` re-renders every record of a file from its block; a seed whose draw now falls in another lane is listed LANE-MOVED and left for the owner. A fixture file, whose negatives are edited on purpose, takes `requestion.py FILE`, which replaces only the question line and moves `tokens:` by that line's delta.

### 12.3 v2.2 → v2.3 (the letter slot)

No v2.2 block changes meaning, with one exception: `oN` now reads a minus
after a run of letters inside a `$…$` span as an operator (§8.4.3). A block
that bound such a minus as part of a number needs its refs renumbered; the
full lint names it (L84, L85). Per lane that was `none` because its program
needs the question's letters:

1. Write each symbol of the template as a letter slot: `x, y = sympy.symbols('x y')` becomes `%1, %2 = sympy.symbols('%1 %2')`, and every use of `x` becomes `%1`.
2. Bind each slot to its letter: `%1=v1 %2=v3`. Count the letters of a real draw with `lane_spec.question_letters(q)`; a repeated letter counts at each place it appears, so a target named after the equation ("for $r$") is the last letter.
3. An answer in the question's letters is `type: lexpr` (§7), not `expr`, when a letter can be `E` or `I`.
4. Render the records with `make_record.py --family FILE`, then lint. L93 names a program that declares a name the question does not write.

### 12.4 v2.3 → v2.4 (program variants, dual tool, API manifest)

No v2.3 block changes meaning: a bind line without a variant list and a lane
with one block fill byte for byte as before (checked on the admission of
bands 2-6, seeds 1-400). To use the new parts:

1. **A program variant.** Add the program after a `====` line and list it on the bind line: `alt=1` becomes `alt=1|2`. Check it with `api_coverage.py` shapes in mind: a variant that only renames or reorders operands is the same shape (§4.2) and adds nothing. Render the records with `make_record.py --family FILE` (it renders the variant the draw key picks) and lint: L85 runs every variant on every admitted draw.
2. **A dual lane (bands 15, 16, 20, 23, 31, 35).** Add a `tool: python` lane block for the lane beside its Lean block, and a second coverage row with tool `python`. A sampler record must be at a seed whose draw key picks its tool; `make_record.py` names the picked tool and refuses the other. Give every `record` lane of the template group the same tool set (L53).
3. **A call outside the manifest.** L94 names it. If the call is useful, propose a manifest entry (`keep`, bucket, reason with evidence) to the manifest owner; `api_coverage.py --check-manifest` checks the file.
4. **A variant added to a bind line that already has records moves seeds.** The pick is `hash % k`, so going from
   `alt=1` to `alt=1|2` sends about half of the lane's existing seeds to the new variant. Their sampler records
   still hold the old body and fail L83 (the admission exemplar count shows `mismatch`). Re-render them with
   `make_record.py --rerender` in the same change; every later change of k does the same. Found by the B3 build
   (2026-09-29): 10 records in 8.3, 8.4, 8.9 and 8.11.

### 12.5 v2.5 → v2.6 (the structure slot)

No v2.5 block changes meaning: a template without `&k` fills byte for byte as
before, and the `read:` change reads no existing guess differently (7,041
guesses measured, §13). Per lane that was `none` because its question states
its data as structures:

1. Write each structure as a slot in the template (`L = &1`) and bind it on the bind line (`&1=d1`). Count the structures of a real draw with `lane_spec.question_structures(q)`: every one must be bound (L97).
2. Bind `dN:list` where the order is data (a coefficient list, values aligned with weights); a set stays `dN`.
3. Read an answer that lists names through a list slot (`union=[$0] => {$0}`, `degrees=($0) => {$0}`). A verdict field stays a label that the program prints with a conditional expression over the DSL's labels (§4.4), read with `'$k'`.
4. Render the records with `make_record.py --family FILE`, then lint. L97 names a structure the program drops.

### 12.6 v2.6 → v2.7 (the formula slot)

No v2.6 block changes meaning: a template without `~k` fills byte for byte as
before, and the shape key changes no existing body (230,775 admitted Python
bodies of every admission snapshot, §13). Per lane that was `none` because
its question states propositional formulas (34.1-34.7, 34.10-34.12):

1. Write each formula as a slot in the template (`rows = [((P, Q), ~1, ~2) for P, Q in itertools.product((0, 1), repeat=2)]`) and bind it (`~1=f1 ~2=f2`). Count the formulas of a real draw with `lane_spec.question_formulas(q)`: every one must be bound (L97).
2. Let the variables range over `(0, 1)`, the values the DSL answer prints, so a printed witness is the DSL's `P=1,Q=0` without a conversion.
3. Render the records with `make_record.py --family FILE`, then lint. L97 names a formula the program drops.

### 12.7 v2.8 → v3.0 (a raw lane becomes an op lane)

No v2.8 rule changes meaning; a raw lane that stays raw is valid v3.0. Spec
03 Phases 5-6 moved 838 Python and 387 Lean lane keys this way. Per lane:

1. **Find the op.** `docs/specs/03-tool-program-compiler/op-table.md` maps
   the 111 call patterns of the old templates to ops;
   `tool_records/ops/registry.py` (Python) and `ops/lean.py` `LEAN_OPS`
   (Lean) hold the registered ones. Pick the op whose `why` names the words
   the question uses for its operation (a question that names no operation
   is a generator defect: file it, DESIGN-GUIDE N-51). No op fits: the lane
   stays raw with `why-raw:` naming the missing op.
2. **Write the op line.** Replace the template and its `bind:` lines with
   `op:` lines over references (§8.5). Name the span that holds the object,
   never the n-th number of the prose (DESIGN-GUIDE N-40, N-79). State a
   reading the text does not decide with `declare:`, and restate any
   declaration a harness derived (N-83).
3. **Keep the gates.** Diff the block's `degenerate:`, `exclude:`,
   `form-reject:`, `wording:` and `declare:` lines against HEAD; a gate line
   that is gone needs a reason (N-87). A draw the op cannot serve is dropped
   by an `exclude:` predicate on the question's shape, never left to the
   compiler (N-86).
4. **Keep or drop the typing.** Keep `type:` and `read:` unless they rebuild
   the raw program's print object or evaluate the answer's form away; then
   drop them and let the op's type read the answer (N-62, N-80). A Lean op
   lane keeps `kind:`, `type:` and `hole-type:`, equal to the op's.
5. **Ledger and header.** Remove the lane's row from `raw-lanes.tsv` in the
   same change (L100). When no raw Python lane without `why-raw:` is left,
   head the family file `Op lanes: migrated`.
6. **Re-render and check.** Re-render the records with `make_record.py
   --rerender FILE` (the compiler may pick another emitter at a seed), lint
   the file with Lean (`SUMMARY PASS`, 0 violations), and compare an admission
   of the band with the baseline under Spec 03 §3.8 (same keys, same DSL
   answers, every stdout change listed).

## 13. Changelog

### v3.0 (2026-10-06, W-701): op lanes are the norm (Spec 03 T-701)

Source: maintainer ruling 2026-09-29 (Spec 03 §1); go-ahead for T-701 2026-10-05.
No rule changes meaning: every lint rule this file cites is still in
`lint_records.py`, and a raw lane that met v2.8 meets v3.0.

| item | decision | rejected alternative | evidence | self-test | where |
|---|---|---|---|---|---|
| the norm | op lanes (§8.5) for Python and Lean; raw template lanes are the escape hatch, held by `why-raw:` and the L100 ledger for Python | (A) compile each generator's typed IR (Spec 02 §6.3): only 9 families emit IR, and the rest would need edits of old generators (R1); (B) keep text templates and add lint: kept only as the escape hatch, since each rule catches a mistake after it is made | `lint_records.py --no-lean --no-coverage` over every family file at `5186f22`: raw Python lanes 39/39 in the ledger (6: 12, 8: 5, 15: 13, 16: 3, 20: 5, 31: 1), 0 violations; lane blocks: Python 554 op / 25 raw, Lean 316 op / 35 raw; T-609 pool 164,191 rows | existing L99/L100 cases (unchanged) | v3.0 status, §1, §8.4, §8.5, §12.7 |
| record forms | §2 is the stored form; the trained form is Spec 03 §3.1; §4.4's reason that the print never reaches a record is withdrawn | rewrite §2 as the §3.1 shape: admission and the family files still store the tag form, and L02-L07 check it | `datasets/tool_variants.py` rebuilds `record` from question/tool/body/guess, then renders §3.1 from `response` | none (no rule moved) | §1, §2, §4.4, §9 |
| stale status lines | v2.6 and v2.7 defaults are ruled (R-4, R-3); L56 and L99 no longer say "before T-403"; §8.5 no longer says no lane uses it; the raw Lean lanes are stated as outside L100 | leave them: a reader takes "not yet ruled" and "no lane uses it" at face value | Spec 03 §5 R-3, R-4; T-403 done 2026-10-01 | none | §0, §8.5, §10 |

### T-012 (2026-10-05, W-ID): the dual-lane tool identifier

Source: maintainer ruling on Spec 03 T-012 ("the question needs an identifier"), 2026-10-05. Amends v2.8 (R-10) for
dual lanes only. No version bump: the record grammar of §2 is unchanged and every single-tool record keeps its
bytes.

| item | decision | rejected alternative | evidence | self-test | where |
|---|---|---|---|---|---|
| dual-lane question | the draw's question, `\n`, then `Use Python.` or `Use Lean.` (one string per tool) | (a) the T-012 recommendation, one tool per draw with a bare question: two draws of one question still pick two tools (the collisions are of repeated questions across seeds); (b) keep both records and accept a non-unique tool token; (c) a seeded phrase bank as in v2.0-v2.7: the maintainer asked for one identifier, and a bank is spinning; (d) `Use Lean 4.`: a digit the number readers and L29 would take for a question number; (e) a same-line suffix (` Use Python.`): the line form is the public convention and strips without ambiguity | measurement and admission of bands 15, 16, 23 with `--tools python,lean` before and after: `ignored/spec03/w-id/` (ID-1, ID-3) | L12 T-012 cases (dual line per tool, single bare, beside strip); tests/tool_records/test_dual_identifier.py | §2.1, §6.1, L12, L53; `core.record_format.tool_question`; admission `base_row` |

### v2.8 (2026-09-30, orchestrator): no tool phrase (Spec 03 R-10)

| item | decision | rejected alternative | evidence | self-test | where |
|---|---|---|---|---|---|
| question | the record's question is the draw's question; the phrase bank is retired, L18 with it | keep a phrase so the question fixes the channel (the maintainer chose: selection is RL's job) | 2,666 record blocks in 81 family files lost their seeded phrase, `tokens:` recounted (`ignored/spec03/orch/r10/strip_phrase.py`); parked files untouched (162 records, migrated with T-603/T-605) | L12 "v2 (R-10): the expected question is the draw's question" | §2.1, L12, L14, L18; admission `base_row`; `family.load_family` |

### R-9 (2026-09-30, S3-DEC): decimal answers print the decimal

Source: maintainer ruling R-9 (Spec 03 §5, tasks T-009). The `<tool_response>` is the answer target, and 10,305
admitted rows of bands 2-6 answered a decimal question with a fraction (`Work out $2.8 × 2.42$?` printed
`847/125`; DESIGN-GUIDE N-61).

| item | decision | rejected alternative | evidence | self-test | where |
|---|---|---|---|---|---|
| `decimal` import, type `decimal`, decimal ops | `from decimal import Decimal` joins the import table; the type `decimal` compares the numeral (value and scale); the ops `decimal_value`, `to_decimal`, `decimal_percent_change` print the DSL's scale (`.normalize()` only where the print has a trailing zero; `Decimal(x.numerator) / x.denominator` where no Decimal print reaches it; a percent as `p * Decimal('0.01')`) | (a) keep `Fraction` and type `rational`: the response teaches `847/125` (N-61); (b) a repeating-decimal reader under `rational` (S3-CG): admits 184 more fraction prints; (c) `Decimal(p) / 100` for a percent (the T-009 proposal): prints `10423.6` and `1000` where 6.21.1 answers `10,423.60`, `1,000.00`; (d) `.quantize(Decimal('0.001'))` to the DSL's scale: a literal derived from the answer, ungrounded; (e) `format(d, 'f')` or an f-string after `.normalize()`: output formatting (§4.4), and a second spelling | S3-DEC survey of the pool (71 lanes); natural Decimal print vs DSL over seeds 1-400 of band 4 (`ignored/spec03/s3-dec/scale_probe.py`): ~90% already the shortest numeral, ~9% need `.normalize()`, ~1% print an exponent | tests/tool_records/test_comparator_decimal.py, test_api_manifest_decimal.py, ops/test_decimal_ops.py; lint `--self-test` R-9 cases | §4.2, §4.3, §4.4, §7 |

### W-SM rulings (2026-10-05)

Source: maintainer rulings 2026-10-05 (band 35 "yes", 6.12.2 "pick what ever looks most right").

| item | decision | rejected alternative | evidence | self-test | where |
|---|---|---|---|---|---|
| W-SM rulings | 35.11 BFS by a declared op loop; 35.3/35.11 print bools; 6.12.2 prints two Decimals by `print(a, b)`, type `decimals` | (a) BFS in any lane: layout noise (C-06); (b) the cut definition (the old program): kept as the reference; (c) 6.12.2 `print(sorted([...]))`: Decimal repr (N-30); (d) FiniteSet: fractions (N-61); (e) `print(*roots)`: a star the reader must expand; (f) 'true'/'false' strings: a word where Python has a value | W-SM compare reports (`ignored/spec03/w-sm/compare-*.md`) | tests/tool_records/ops/test_w_sm_rulings.py, test_discrete_ops.py; lint `--self-test` W-SM cases | §4.3, §4.4, §7 |

### v3.0 draft (2026-09-30, S3-2D): op lanes

Source: [Spec 03](../../03-tool-program-compiler.md) §3.3-§3.7 and §6, tasks
T-231 to T-246. Seed ops: `expand` (6.2.1), `solve_for` (5.2.1), `set_ops`
(35.1); no family file uses an op lane yet. (History: true on 2026-09-30, not since Spec 03
Phases 5-6; the v3.0 entry above has the counts.)

| item | decision | rejected alternative | evidence | self-test | where |
|---|---|---|---|---|---|
| `op:` lanes | a lane states the op and question references; an op table owns every honest program shape; a compiler writes the program and its canonical print (spec §6 C). An op line has no literal; `type:` is optional (the op's comparator type), `read:` stays a lane key (the DSL answer's format is the generator's); L99 checks op lanes; L100 keys the raw-lane count by (stage, lane), since a count over a subset of files cannot see a new raw lane | (A) compile each generator's typed IR (Spec 02 §6.3): only 9 families emit IR, and the other ~1,000 generators would need an IR emitter, an edit of old generators (R1); (B) keep text templates and add lint rules: every rule catches a mistake after it is made (DESIGN-GUIDE §5 grew to 19 negatives in one day, and the hash-order defect passed every rule); kept only as the escape hatch | 4,827 Python templates hold 1,055 program shapes but 111 API call patterns (op-inventory.md); the op lanes compile 6.2.1 seed 1 and 35.1 seed 1 to the template lanes' programs byte for byte; the printer reproduces the T-233 fixes of 35.1, 35.11 and 8.5 | tests/tool_records/ops/ (test_printer, test_registry, test_op_lane_parse, test_compile, test_parity, test_emit_routing); lint `--self-test` spec03 cases | §8.5 |

### Spec 03 T-405 and T-210 (2026-09-30, S3-LT): Lean check changes, trained-form counts

Source: [lean-recipes.md](../../03-tool-program-compiler/lean-recipes.md) §5
(L-1 to L-3, proposed by S3-4L) and Spec 03 T-210. Measured on the 32 family
files with a Lean lane (`ignored/spec03/s3-lt/`).

| item | decision | rejected alternative | evidence | self-test | where |
|---|---|---|---|---|---|
| L-1 comma guess | `claim_ablations` reads a guess number in its merged form (`qn.merged`: `21,609` is `21609`) | the list reading of a comma group as well (`21` and `609`): a thousands group in a guess is one number, and the extra readings would ablate lines for numbers the guess does not state | 6 claim records (core-wide-siblings.md) gain 10 ablations; all 10 ablated bodies fail in Lean, as required | unit T-405 L-1 | L58 |
| L-2 Mathlib negation | `negation_pair` accepts `a = b` / `a ≠ b` and `a ∈ s` / `a ∉ s` when that relation is the principal connective (one at bracket depth 0, no binder, big operator, connective or other relation beside it) | any `=`→`≠` substitution: `∀ x, f x = 0` and `∀ x, f x ≠ 0` are not each other's negation; and stripping outer parentheses: kept out, a refused pair only keeps its `refute:` lines | 2 of 67 label pairs change: 10.18 `right_angle_at_c` (euclidea-circles.md) and the perpendicular-bisector lane of euclidea-coordinates.md; their `refute:` lines are no longer used | unit T-405 L-2 (two cases) | §5.3, L56 |
| L-3 Lean op lanes | `emit.check_theorems` builds a Lean op lane's `u`/`ht`, refutations and `w` from its builder statements (`emit.LeanOp`, `Statement.uniqueness`, `lean.exclusivity`, `Statement.witness`); the linter's `lean_phase` takes the set from `emit` and fails the record (L56) when it cannot be built | `exclusivity_part` taking the other outcomes' signatures (a `lane_spec` change the op path does not need); leaving op-lane records to `uniqueness_job`/`exclusivity_job`, which return None without a slot map, so `u`, the refutations and `w` would be skipped without a message | no Lean op lane exists (T-403); on real draws of 16.23, 10.18 and 24.17 the op-lane set equals `lane_spec.check_theorems` byte for byte | unit T-405 L-3 (two cases); tests/tool_records/ops/test_lean_op_checks.py | L56, L57 |
| T-210 trained count | admission writes `trained_tokens` / `trained_over_512` (§3.1 render, the trainer's tokenizer builder with the SmolLM2 run's arguments); `tokens` and L17/L91/L92 keep the stored form until a band migrates | re-rendering the family files' `tokens:` lines now: each band would be re-rendered twice (now and at migration) | T-101 baseline bands 2-6, 107,705 Python rows: trained minus stored is 16 to 278 tokens, median 29; no row over 512 in either form; largest trained record 333 tokens (6.9.4) | unit T-210; tests/tool_records/test_trained_form.py | L17, §9 |

### v2.7 (2026-09-29, H4): the formula slot

Source: the H4 gate file (stages 14.3, 34.3, 38.3, 74.5) and the H4 scope
measurement: seeds 1-20 of every generator of every substage at difficulty
1.0 (1305 substages, 27,140 draws, 8 draw errors), read with the v2.7 formula
reader. Pilot lane: [band-34-logic/boolean-logic.md](band-34-logic/boolean-logic.md), 34.3.

| item | decision | rejected alternative | evidence | self-test | where |
|---|---|---|---|---|---|
| `~k` and `fN` | a formula the question states is bound whole and filled as its Python expression | (a) the `sympy.logic` API (`Implies`, `Equivalent`, `satisfiable`): DROPPED in the API manifest (D-TOPIC), and a parser from the question notation to sympy would still be a slot; (b) one template per formula shape: the 400 draws of 34.3 hold 357 distinct pairs of formula shapes; (c) `##k` or `&k`: a formula has no numbers and no bracket structure (the v2.6 scope-limit row lists band 34 as open); (d) a Lean formula slot: no Lean lane needs it, and the rule is one slot | 34.3: 400/400 draws state two formulas; the 34.3 block prints the DSL answer on all 346 draws the lane admits (lint L85) | tests/tool_records/test_formula_slot.py | §8.4.2, §8.4.3 |
| `->` is `<=` | the conditional on truth values 0 and 1 | `not a or b`: a material question states `!a\|b` beside `a->b`, and both print as one text on 93 of 400 draws, so the program compares a formula with itself; bitwise `~`/`&`/`\|` on ints: `~1` is −2, not a truth value, and `&` binds tighter than `==` | the translation of every formula of 34.1-34.7 and 34.10-34.12, seeds 1-20, and of 800 formulas of 34.3, has the truth table of `core.boolean_expr.eval_expr` on every assignment | test_formula_slot.py | §8.4.2 |
| what a formula is | a Greek letter other than `π` and `=`, then a whole parse that ends before a space, `,`, `.`, `;`, `)` or the end | any `X=` followed by a connective | 36 stages give a Greek letter a value; the reader reads formulas in 10, all band 34, on every draw, and nothing in `Ω=[…]`, `σ=(0,1,2)`, `θ=2π/3`, `ρ=\|Δy\|/…`, `τ=β∘λ`, `Σ=Cov(x,y)` | test_formula_slot.py (near misses from 6 real stages) | §8.4.3 |
| L97 formulas | every `~k` holds a question formula; every question formula reaches the program | L30 alone | a formula has no number: a program that drops ψ passes L30 | test_formula_slot.py (each check broken and the test failing) | §4.3, L97 |
| shape key | a formula expression is one token `~` in `api_surface.program_shape` | keep the expression as text | the one 34.3 template is 1 shape over 400 draws with the rule; without it each formula pair is its own shape; 0 of 230,775 admitted Python bodies change shape | test_formula_slot.py | §4.2 |


### v2.6 (2026-09-29, B35): the structure slot

Source: the orchestrator's design and gate file B35 (defaults not yet ruled
by the maintainer then; accepted 2026-09-30, Spec 03 R-4) and the B35 scope measurement: seeds 1-50 of every generator of
every substage at difficulty 1.0 (1,294 substages, 67,700 draws), read with
the v2.6 structure reader (`/tmp/claude-1000/api/design/B35_scope.md`).

| item | decision | rejected alternative | evidence | self-test | where |
|---|---|---|---|---|---|
| `&k` and `dN` | a structure the question states is bound whole and filled by a fixed table | (a) wrap the data in `$…$` in the question (B4's proposal): an edit of an old generator (R1), and `%k` binds one letter, never a list of varying length; (b) one template per structure size: 35.2 draws 45 size shapes over 400 seeds, 31.1 47; (c) extend `##k` to names: a flat run cannot say where a pair or a map entry ends | scope: 21 stages state only name or map structures (band 35 except 35.12, 60.3, 79.7, 82.9-82.16, 84.13), 9 more in part; 17 state nested number structures of varying shape; 21 state two number lists of varying length side by side (bands 31, 34, 37, 39, 43-49, 69, 70, 78-81) | tests/tool_records/test_structure_slot.py | §8.4.2, §8.4.3 |
| what a structure is | an opener after `=`, `:` or `∈` | any bracket group with a comma | 139 stages flagged, most of them notation (`Find $(x,y)$`, `$[ABD]$`, `f(x, y)`); with the rule 88, 18 of them notation or Lean binder text, hand-read | test_structure_slot.py | §8.4.3 |
| names are strings | a name is a Python `str` in the fill and in a `read:` list slot | sympy symbols with the sympy set API as program variants (the orchestrator's default) | sympy 1.14.0: `Intersection(FiniteSet(a, e), FiniteSet(a, b, d))` prints unevaluated, `Complement({e}, {b, d})` too, `FiniteSet('N')` raises | test_structure_slot.py | §7, §8.4.2 |
| `[...]` fills a set | `dN` a set, `dN:list` a list | always a list, printed with `sorted(...)` (the orchestrator's default for 35.1) | the DSL's `[a,c,d,e]` is its sorted rendering of a set; `sorted` would exist only to order the print like the box, and the print never reaches a pretraining record (§4.4) | band-35 file, 35.1 | §8.4.2 |
| names in a `read:` | automatic for bare names in list and map slots; dict captures; an empty list-slot capture | a marker in the template (`['$0']`) | no existing line has a bare name in a list slot: 7,041 guesses over every `read:` line of every family file (records plus seeds 1-50), 0 changed | test_structure_slot.py | §7 |
| L97 | every `&k` holds a question structure; every question structure reaches the program | L30 alone | a structure of names has no number, so a program that drops `R=[a,b,d]` passes L30 | test_structure_slot.py (each check broken and the test failing) | §4.3, L97 |
| shape key | a data literal is one token `&` in `api_surface.program_shape` | keep literals as text (v2.4) | without the rule the one 35.11 template made 292 shapes over 400 draws (35.1 280, each 35.3 variant 129), so one template would pass the R-B gate of `itertools.combinations` alone; with it each is 1. On the bands 2-6 snapshot (`c0/adm_after`, 88,415 bodies) 4 of 40 names lose 1 shape each and none crosses 3; on the B3 snapshot none changes | test_structure_slot.py | §4.2 |
| scope limit | the fill table covers bracket structures only | a slot for prose encodings | 22 stages state data in prose the table cannot express: logic formulas (34.2-34.12), arrow or glued edge lists (55.4, 68.2-68.6), `d(a,b)=1` and `Q(a)=−6` tables (81.2, 70.1, 70.3), DFA `δ` tables (35.12, 55.6) | none | open: a beside-stage that states the data as a structure (R1), or a later slot |

### v2.5 (2026-09-29, orchestrator): the box transcribes the print

Source: the orchestrator's hand-read of the B2 design (189 drafts, all passing
the value comparator) and a form scan of the bands 2-6 admission snapshot
(`scan26`, 11,199 non-scalar Python records, 40 per lane over 280 lanes).

| item | decision | rejected alternative | evidence | self-test | where |
|---|---|---|---|---|---|
| L95 | the printed value equals the guess in form: sympy structure after `signsimp` | value equality only (v2.4 and before) | value equality admitted 6.10.1/6.10.3 change_of_base (`log(3125)/log(5)` boxed `5`) and 6.11.4 conjugate_denominator (unrationalized) on 40/40 draws each; B2 drafts printed the unfactored input for factor questions | `tests/tool_records/test_answer_form.py` (13 real cases, each also value-equal) | §7, L95 |
| sign placement | notation, not form (`signsimp`) | strict structure | strict structure flagged 17 lanes; 10 of them (5.8.4, 5.8.5, 6.13.1, 6.3.7, 6.3.8) differ only in where a sign sits or in a one-element list; with `signsimp` 7 lanes remain, each a real defect | same test file | §7 |
| lane fixes | 6.10.1/6.10.2/6.10.3 change_of_base print `sympy.simplify(...)`; 6.11.4 conjugate_denominator prints `sympy.radsimp(...)` | rewrite the question | the question asks to simplify and to rationalize | L95 on the lane | band-06 family files |
| generator answer defects | rejected at admission, filed as D-38, declared per lane in `form-reject:` (L96) | a read that accepts the unsimplified answer; a rate threshold on L85 (a partial program defect would hide under it) | band-6 admission, seeds 1-400: 24 draws, 6.3.1 factor_gcf 7, 6.7.3 4, 6.13.4 13 | `test_answer_form.py` (parser, admission) | `form-reject:`, L96, repair queue D-38 |

### v2.4 (2026-09-29, C0): program variants, dual tool, API manifest

Source: the maintainer's rulings of 2026-09-29 (R-A to R-D, §0; root `CLAUDE.md`
"Python tool records: teach the library API") and the orchestrator's contract
C0 (K1-K5) for the API build. Evidence: the survey of 260,511 public tool-use
programs (`ignored/api-surface/REPORT.md`, gitignored) and the Agent Note
`.agents/notes/proposed/architecture/2026-09-29-python-api-surface-manifest.md`.

| item | decision | rejected alternative | evidence | self-test | where |
|---|---|---|---|---|---|
| program variants | `alt=1\|2\|3` on a Python bind line; the draw key picks one, `sha256("stage\|lane\|seed") % k` over the listed alternatives | one canonical program per question (v2.3; the maintainer chose variety, R-A); a pick by the answer (it would make the program a function of the answer); a pick by a per-run random generator (the pick would change between runs and the exemplars could not match) | admission of bands 2-6, seeds 1-400, after the change: every record byte-identical to the baseline (no family file uses a list yet) | tests/tool_records/test_program_variants.py | §8.4.3 |
| every variant checked | L84 fills and L85 runs every variant on every admitted draw; L83 accepts a record equal to any variant | check only the variant the key picks (a wrong variant would ship on the draws where it is picked, unseen on the others) | a wrong second variant fails L85 on all 6 fixture draws, including those that pick the first | test_program_variants.py | L83-L85 |
| variant pick in a dual lane | `(hash // 2) % k` | `hash % k` as for other lanes (contract K1): every Python draw of a dual lane has an odd hash, so an even k would always emit the same variant | over seeds 1-199 of a dual lane the Python draws reach both variants of k = 2 under `(hash // 2)`, and only the second under `hash % 2` | test_dual_tool.py | §8.4.3, §6.1 |
| dual tool | bands 15, 16, 20, 23, 31, 35: a Python block beside a Lean block; the draw key picks the tool, `hash % 2` over `[lean, python]` | Python only (loses the Lean records of those bands); both records for every draw (doubles the band in the pool and the question would be paired with two tools) | a 16.12 fixture lane: 40 seeds split by the key, the Python half admitted, the Lean half `tool_not_in_run` in a Python-only run | test_dual_tool.py | §6.1 |
| API manifest | `configs/api_surface/manifest.yaml`: every public name of the four modules with keep/drop, reason, bucket, min_shapes; drop by rule groups | a list of kept calls only (nothing records why a name is out, and a new sympy version would add names silently) | 1,050 entries, 184 keep, 866 drop over sympy 1.14.0 (`api_coverage.py --check-manifest`) | test_api_manifest.py | §4.2 |
| shape key | canonical print, numerals (with sign) `#`, names as slots, numerals inside strings `#`, symbol names inside `sympy.symbols` as slots | the K4 text alone (strings kept whole): `Fraction('2.50')` and `sympy.symbols('x')` would make every decimal and every letter a new shape | two draws of a 5.x solve template and two `Fraction` decimals share a shape | test_api_coverage.py | §4.2 |
| coverage gate | `api_coverage.py ADM_DIR`: BELOW lines and exit 1 for a kept name under `min_shapes` | a report with no exit status (the gap would not stop anything) | the bands 2-6 snapshot: 152 of 184 kept names are below 3 shapes | test_api_coverage.py | §4.2 |
| L94 | a program uses only kept module names and members; admission reject `api_not_kept` | a review rule (the surface would drift one lane at a time, as it did before v2.4) | every name the family files use is kept (`--check-manifest`) | test_api_manifest.py | §4.2, L94 |

### v2.3 (2026-09-27, LET): the letter slot

Source: the orchestrator's letter-reference brief for the bands 2-6 build
(vlt thread `trace-design`), measured on band 5 by LET at seeds 1-1200.
Before v2.3, 45 of band 5's coverage rows were `none`, most of them because
the program needs the question's letters and a template could state only
numbers and operators. After it, 35 of them are `record` (5.8.1-5.8.5,
5.9.3 `phi`, 5.10.3, 5.10.4); the 10 left are `none` for other reasons
(a copied or constant answer, or an answer no comparator type reads).

| item | decision | rejected alternative | evidence | self-test | where |
|---|---|---|---|---|---|
| `%k` / `vN` | a letter slot bound to the N-th letter of the question's `$…$` spans, repeats counted | `vN` as the N-th DISTINCT letter: the target of "solve $ri − G = p$ for $i$" is then the index of its first appearance, which moves with the instance, so each lane needs one bind line per position (with occurrence counting it is always the last letter); fixed-letter siblings (`x`, `y` whatever the question writes: the program transcribes another question, and for a letter answer the printed letters differ from the guess, so the comparator fails); a letter table per lane (one block per letter set: 384 letter sets in 400 draws of 5.10.3, each drawn once or twice) | 5.8.1-5.8.5: 6,000 of 6,000 fills of seeds 1-1200 print the DSL answer; 5.10.3: 926 of 926 kept draws; 5.10.4: 1,000 of 1,000 | units `v2.3 letters`, `v2.3 L82`, `v2.3 the fill` | §8.4.2, §8.4.3 |
| what a letter is | Latin and Greek single characters in `$…$`; juxtaposed letters separate; a function name is a letter; a subscript is not part of its letter; `e`, `E`, `I` are letters; `π`, LaTeX commands, text groups and prose are not | multi-letter names (`ri` as one name): the DSL writes a product by juxtaposition, so `ri` is r·i in every band-5 question that writes it | 5.8.3 `$ri − G = p$` | unit `v2.3 letters` | §8.4.3 |
| a missing letter | a fill error that names the count ("the question has N letter(s)"), never a default letter; a letter that is no stable name (NFKC) or is Lean syntax (`λ`, `Π`, `Σ` in a Lean fill) is a fill error too | default to `x` (it would write a symbol the question does not name and pass silently) | | units `v2.3 a letter slot bound past…`, `v2.3 a Lean fill refuses λ` | §8.4.2 |
| L93 | every sympy symbol name is a question letter; a lane-fixed name only in a template with no letter slot; no name declared twice; admission reject `ungrounded_name` | a review rule (the v2.2 state: §4.3 said so, nothing checked it) | 8.6's lane-fixed parameter `t` passes; a template that writes `W` for the question's `G` fails | units `v2.3 L93` (three cases) | §4.3, L93 |
| `lexpr` | a comparator type for answers in the question's letters: one-letter names are symbols, `E` and `I` included; equations compare side by side | change `expr` to read `E` and `I` as letters (it would change every lane that writes `e^x` or a complex number); compare an equation as `lhs − rhs` (it would accept `2x + 1 = y` for `y = 2x + 1`, and the DSL answer fixes the solved letter) | 440 of 6,000 draws of 5.8.1-5.8.5 (seeds 1-1200) answer with the letter `E` or `I` (5.8.1 seed 3 `E − V`); under `expr` a guess `−1` compares equal to a program's `I**2`, under `lexpr` it does not | unit `v2.3 lexpr` | §7, L67 |
| unary minus in math | inside `$…$`, a minus after a run of letters is binary | keep v2.2 (a run of two or more letters is a prose word everywhere) | 5.8.3: `oN` missed the `−` of `$ri − G = p$` on 399 of 1,200 draws | fill of 5.8.3 in the band-5 lint (L84, L85) | §8.4.3 |

**Orchestrator amendments during the bands 2-6 build (2026-09-27/28).**
Each was found by a leaf's held-out run or report and checked by the
orchestrator before the change.

| item | decision | rejected alternative | evidence | self-test | where |
|---|---|---|---|---|---|
| held-out seed evidence | a predicate that fires on no draw of seeds 1-400 is evidence when its coverage note cites `held-out seed S` (S > 400), the draw of S is one of the block's lanes and the predicate fires on it; the linter draws S (`held_out_fires`) | raise the lint window to 1,200 seeds for every file (moves every `Largest admitted record of seeds 1-400` line and only postpones the problem) | held-out admission of seeds 401-1200 found draws seeds 1-400 never make: 2.17.5 truncated quotient (seeds 445, 1061), 3.13.4 two-fraction fallback (944, 1093) | units "L66 a held-out seed…", "a cited seed that does not fire…", "no citation, no evidence" | §6.4, L66 |
| per-lane half floor | the half floor and the empty-lane test count a `record` lane's own draws; a `beside` lane is skipped | the per-block count v2.2's code used, which let a clean lane dilute a lane the predicate mostly drops | 16.9 `incompatible_pair` 43/69 of its lane passed as 43/400 of its block (now `beside`); band 5 lanes 5.1.3/5.2.1 | units "the half floor is per lane…", "a predicate under half of every lane passes", "skips a beside lane" | §6.4, L66 |
| one read regex | `lane_spec` selects a `read:` line or pattern outcome with `comparator.read_pattern_regex`, the regex the comparator reads with (spaces count, a repeated `$k` is a backreference) | keep two builders | `_pattern_rx` stripped the spaces around each literal piece, so `x = $0, $1` was selected for `x = 1,000` and the comparator refused it (L6B, 6.17.1) | tests/tool_records/test_read_pattern_selection.py (the old builder fails it) | §7 |
| `lexpr` π and ∛ | the `lexpr` tokenizer tries `√`, `∛`, `π` before the letter class, so π is the constant; `∛(…)`/`∛x` read as `cbrt` | exclude π and cube-root formulas from lanes (the v2.3 state in 6.13.4) | α-ω contains π (U+03C0): `2×π` read as 2 times a symbol; `∛` had no token (W2C) | tests/tool_records/test_lexpr_constants.py | §7 |

### v2.2 (2026-09-26, S22): the lane block is the record

Sources: the ADM proposals P-A to P-D and the wave-2 family findings W2C-W2F
and SIB-GEO (vlt thread `trace-design`), measured by S22. Token counts are
SmolLM2 (`HuggingFaceTB/SmolLM2-135M`, `add_special_tokens=False`).

| item | decision | rejected alternative | evidence | where |
|---|---|---|---|---|
| P-A | `bind:` lines say which question position fills each slot; first matching predicate wins; predicates never read `a`; L84-L86 check every admitted draw, not only exemplars | (c) no bind line: the emitter tries each reading and keeps one that runs right. It reads the answer to choose the body, and costs a run per candidate per draw (the drafting search `admission bind` stalled in candidate enumeration on one question template) | bind lines cost 0 record tokens: they are lane metadata | §8.4.3, L82, L84-L86 |
| P-B | `proof: <outcome>[#i] =>` lines are every record's tactic lines; computed slots `{= e}` for instance constants | the v2.1 per-record tactics with a review rule; a tactic generator per family in code | 81 of 308 Lean outcome groups of the v2.1 files had more than one proof text | §8.4.4, L83, L87 |
| P-C | `type:`/`read:` are lane keys; holes are derived from the guess by `hole-type:` | header keys per record; holes written by hand | 32 type/read conflicts between records of one block; the derivation reproduced 584 of 587 written holes (the others are 9.7, written `1 * √2` where the rule writes `√2`, and 24.4, written `4 * 11` where it writes `44`) | §7, §8.1, §8.4.5, L01, L54, L67 |
| P-D | the `open` line is derived from the §5.1 notation table | an `open:` lane key | L48 already required one `open` line per lane; the table is closed, so the line is a function of the body | §5.1, §8.4.5 |
| hints | `hints:`, `$k` and `±` retired; hint lists are proof-line text | keep `hints:` beside `proof:` (it checks one list's shape while `proof:` fixes every line) | L59 retired | §5.5, §8.4.2, L59 |
| one source | `scripts/trace_design/lanes.py` and `canon_printer.py` are the modules `olympiad_data.tool_records.lane_spec` and `.canon_printer` under their old names (`sys.modules` alias); the linter imports the comparator from `tool_records.comparator`; the Lean theorems checked beside a record (`u`, `ht`, `r…`, `rv…`, `htrv…`, `w`) come from one builder, `lane_spec.check_theorems`, which the linter and admission both call | vendored copies with a parity test, which can pass while a copy drifts between runs | `tests/tool_records/test_shared_parity.py` asserts module identity (`lanes is lane_spec`) and that the linter's functions are the package's | README, §8.4.5 |
| W2F | argmin and solution sets over a domain use the separation form `{x ∈ D \| f x = v}` | the set-builder `{x : ℝ \| x ∈ D ∧ f x = v}` | 12 against 19 tokens; 16 against 23 with `\ {0}`; 20 against 27 with `∩ Set.Ici 0` | §5.6 |
| sup | a supremum that is not attained: `IsLUB (f '' D) s ∧ s ∉ f '' D` | v2's `∀ x ∈ D, f x < s` | 5 tokens shorter (65.5) | §5.6 |
| W2E | matrix inverse: value `A * v = 1`, label `¬ IsUnit A`, never `A⁻¹ = v` in a block with a singular outcome; the §5.4 example `A⁻¹ = !![...]` replaced | `A⁻¹ = v` (true at singular `A` for the junk `v = 0`, so exclusivity cannot be proved); label `¬ ∃ B, A * B = 1` | 18 = 18 tokens for the value; 72 against 105 for the label (32.8 seed 28) | §5.4, §5.6 |
| SIB-GEO | an object the question does not name is a binder named `s ω` (circle, sphere) with its givens as hypotheses on its fields | invented letters `O`, `r` with `Metric.sphere O r` | Mathlib's `Sphere.IsTangentAt` and `Sphere.power` take a `Sphere` | §5.2 |
| W2D | a claim value may sit in a typed `obtain <pattern> : <fact> :=` line; L54 finds each claim hole as a whole token in a stated type | only `have` lines (v2.1); the substring test of v2.1 L54, which a hole `2` passed in any line with a 2 | | §5.3, L54 |
| W2C | the gated residue keeps its outcome in the first token (`Nat.Coprime` or `¬`) | a verdict-last form `∀ r : ℕ, … ↔ r = 7` | +12 tokens for the value (25 → 37), +2 for the rejection (33 → 35) | §5.6 |
| pattern outcomes | a `verdict:` label with `$k` captures is a valued outcome; the guess picks it, its captures are the holes; other records refute it as `¬ ∃ v, …` | a `bind:` predicate that reads the answer; one `read:` per record | 7 lanes of the v2.1 files had records whose `read:` differed (71.4, 71.7, 24.15, two lanes each of 32.11 and 16.16) | §5.3, §8.4.5 |
| L92 | a `Largest admitted record…` line is recomputed by the linter from the block's fills (seeds 1-400) and regenerated only by `--rewrite-largest`; seed S has a sampler record in the block (m-2) | a review rule; dropping the lines; ties always to the smallest seed (it moved 13.8 from its recorded seed 209 to seed 37 at the same 194 tokens) | first run: 26 of 71 lines stale in 4 files; after the rewrite each stated largest seed with a record matched that record's `tokens:` header in 67 of 67 lines; 3 lanes (65.3, 65.4, 66.5) had no record of their largest draw and got one from `make_record` | §9, L92 |
| SIB-71 | a value record whose guess fullmatches a pattern label is matched (L32) against that pattern's `verdict:` templates, not `signature:` | none recorded (SIB-71 made the change; S22 reviewed it and added the test) | `lint_record_fill` (L83) already fills pattern outcomes from their `verdict:` templates, so L32 on `signature:` contradicted it; unit `SIB-71 L32` misses when the branch is removed (mutation run 2026-09-27) | L32 |
| escapes | a predicate string with an invalid escape (`'\d'`) does not compile; the regex backslash is written `\\` | leave it (valid today in 3.11, a SyntaxWarning in 3.12, an error later); raw strings `r'…'` (same meaning, but the rewrite was one mechanical doubling) | 63 predicates in proof-machinery.md, all rewritten by a script that checks the compiled string constants are identical line by line, then `fixed 0` on a second run | §6.4, L66 |
| defaults | `degenerate:`/`exclude:` may read `a`; `bind:` may not (orchestrator default, reversible). REVERSED by B-1 below | | | §6.4 |

**REVIEW-2 findings routed to the standard.** Each row names the self-test
case that catches REVIEW-2 §3's mutation (unit cases print `CAUGHT unit:
REVIEW-2 …`; fixture blocks carry `expect-fail`).

| item | decision | rejected alternative | evidence | self-test | where |
|---|---|---|---|---|---|
| B-1 | no predicate reads `a` (`compile_predicate` rejects it); the old 32.11 lanes are `beside` (orchestrator ruling) | apply `a`-predicates to both channels at the sampler; a per-lane joint-distribution lint | 32.11: "parallel ⇒ no" 100% in the tool channel, wrong on 526/1,508 parallel DSL draws; one hit in the tree (32.11) | unit B-1 (row 19) | §6.4, L66, L82 |
| M-14 | more than half rejected needs a §0 maintainer ruling naming L66 and the substage | the count alone (v2.1 item m); a fixed floor | mutation P9b: 90/97 rejected, noted, 0 violations | unit item m (row 18) | §6.4, L66 |
| B-2 | `ht : type_of% (fun v… => S[v]) = (T… → Prop) := rfl` beside `u`, `htrv…` beside `rv…`; one builder in `lane_spec`, so admission checks the same theorems | forbid a slot inside a type ascription (misses unification coercion) | M14 at 43/2 kernel-checks; `ht` fails at ℕ and passes at ℝ on the 3070 | unit B-2 (row 21) | §5.4, L57, L56 |
| B-3 a b | binders are hypotheses by type (`SORT_WORDS`); `_` names and a second defining equation need a witness | the v2.1 name rule `h<digits>` | mutations `_` hypotheses and `x = 99`, `x = 0`: 0 violations under v2.1 | units B-3 a, B-3 b (rows 22, 23) | §5.3, L56 |
| B-3 c | a verdict statement contains a question slot | a Lean run that `t` does not prove the other label (redundant given `rK`, see §5.3) | `verdict: no solution => theorem t : False` passed | unit B-3 c (row 24) | §5.3, L89 |
| B-4 | every `read:` capture reaches its template | none | `3+$0+x+$1 => $0` compared `3+4+x+banana` equal | unit B-4 | §7, L88 |
| M-3 | every trace-design draw goes through `datasets.sample_draw`; `make_record --rerender`, `requestion.py` | keep the old spin and patch L12 | 182/1,100 questions differed; parity after: 160/160 against the emitter | L12 on every sampler record | §12.2 step 6 |
| M-5 | Python record bodies run in pyexec (bwrap); a body with a static failure is not run | the v2.1 host `subprocess` run | row 15: `import os; os.system(...)` caught by L22 and still ran | unit M-5 (row 15) | L34 |
| M-7 | the comparator reads numerals strictly and evaluates within size bounds (EMT's comparator.py) | time limits | `2+3`, `(1,476)` read as int; `5%0` raised; `9^9^9` hung | EMT `tests/tool_records/test_comparator.py` (114 passed, EMT's count) | §7 |
| M-8 | L77 per (generator module, band) unit from the registry | the `module:` field | 32.12 dropped: 0 violations under v2.1 | unit M-8 (row 20) | L77 |
| M-9 | positional bind lines plus record = fill (L83) catch a swapped yes/no program | a second draw with permuted givens | 8.1 seed 5 target and modulus swapped printed the same `yes` | fixture 8.1 `converse_residue` seed 5 (row 17) | L83 |
| M-10 | a claim guess number sits in the statement or on a `have`/typed `obtain` line that the proof needs (Lean ablation) | Lean's unused-variable warning (it does not fire on tactic `have`) | 13.1 claim with a dead `have h1 : (22 : ℝ) ≤ 22` passed | unit M-10 (row 25) | §5.3, L58 |
| L86 gap (W-NT) | L86 probes one non-exemplar draw per key, covered or not | probe only uncovered keys (first v2.2 linter) | 23.8 `(t - 108)` and 16.14 `10 * y < x` passed lint and failed on every other instance | unit v2.2 L86 | L86 |
| computed slots (W-NT, W-OPT) | slot names are globals of the evaluation, so a generator expression in `{= e}` sees them; integer constants are exact rationals (`{= -1/2}` is −1/2, not the float −0.5) | locals (the first v2.2 code) | `{= min(k for k in range(64) if 2 ** k > #1)}` raised NameError (16.16, 23.11) | unit computed slots | §8.4.4 |
| parts run (W-PM F-18) | `pN..` reads each comma group of a run as its parts; 26.1 and 26.7 bind their set with it (`({##1} : Set ℤ)`) | a run that guesses the reading per number | 26.1 157/400 and 26.7 248/255 draws were unfillable (or, in v2.1, filled with a merged number) | unit parts run | §8.4.3 |
| list slot (W-SIB) | computed slots stay scalar (exact rationals); 15.19 domino "possible" proves the tiling with one fold term that runs the canonical scan inside Lean (`decide +kernel`, 4.1 s wall on a 30-square board) | a list-valued computed slot that prints the explicit domino list | the fold costs +103 to +175 tokens per record (335 → 510, 410 → 513); length never rejects a record (the maintainer, §0), and a list slot would add a list type, a list renderer and a search program to the fill language for one lane | W-SIB lint of domino-region-tiling.md | §8.4.4 |
| polygon names (W-GEO9) | an unlettered polygon's vertices take `A B C …` | the `p q` list (two names) | every 9.7 lane already writes `A B C` | lint of foundations-strategy.md | §5.2 |
| M-11 | HMAC-signed cache entries, key 0600, cache directory 0700 under `~/.cache` | host-signed passes only | two forged `rc: 0` entries passed | unit M-11 (row 26) | §11 |

Migration counts (`migrate_v22.py`, 2026-09-26): the 19 family files gave 363
UNRESOLVED notes (about 191 binding, 150 proof, 9 typing, 5 holes, 3 hole
spelling), and the 8 v2.1 sibling files 35 (strategy-siblings 12,
euclidea-coordinates 9, band-23-siblings 5, band16-beside-siblings 4,
domino-region-tiling 3, span-membership-verdict 1, euclidea-triangles 1). Hand
fixes close them; the full lint is the gate.

Also in v2.2: `make_record.py --family FILE` renders a record from its block's
fill; a computed slot that cannot be evaluated is a fill error, never a
silent default; a computed slot in a statement or program fails L67.

**Amendment 2026-09-27 (GEN): every generator of a stage is drawn (§6.5).**

| item | decision | rejected alternative | evidence | self-test | where |
|---|---|---|---|---|---|
| GEN | the tool path draws every generator a stage registers; generator j at seed n is `draw_sample(generator_j, sample_seed=n)` over the same seeds; a draw is keyed (stage, lane, seed) and a collision stops the run | seed modulo the generator count; a seeded uniform choice per seed like the shard builder; a disjoint seed range per generator (the Agent Note on the emitter lists why each loses) | 31 substages, 60 generators, 220 (stage, lane) pairs never drawn; after the change, generator 0's draws equal the old draws on 1,294 substages x seeds 1-50 (DIFF 0; a drawer mutated to draw the last generator gives DIFF 3,100) and every extra draw of an admission over the 31 stages rejects `no_lane_block` (24,000 of 36,400 draws) | units `§6.5`/`§6.5` L53, L66 (per-lane hit key), L16, held-out seed over every generator; `tests/tool_records/test_multi_generator_draws.py` | §6.5, L11, L16, L71, L92 |

### v2.1 (2026-09-26, A1b): phase-B findings map

Sources: the G1-G9 finish notes in vlt thread `trace-design` (entries
119-148) and the orchestrator's cross-check. Every item has a self-test case
(`lint_records.py --self-test`: unit cases named `bug N` / `item x`, and
fixture blocks in `fixtures/broken_records.md`). The v2 linter run on the v2.1
fixture fails 24 blocks, among them every fixture this table names; the unit
cases call v2.1 functions and were not run against v2 code.

| item | from | decision | where |
|---|---|---|---|
| 1 | G4 | `lean_hole_value` reads `⊤` as ∞, and a hole compares equal to a guess read as ∞ (v2 also computed `oo − oo`, which is `nan`); the 16.17 `zero_reject` sibling can be a value lane (`hole-type: ℕ∞`, `read: undefined => oo`) | L54; fixture `16.17 zero_reject` |
| 2 | G4, G5, G8 | L77 checks a split module whenever the run holds every file that declares it; otherwise INCOMPLETE names the missing files | L77 (`module_partition_findings`) |
| 3 | G1 | a `#qN` beyond the question's number count is no match, and the next alternative is tried | §8.4.2, L32; fixture lane `2.3` |
| 4 | G6 | predicates evaluate with `q`, `a`, `n` as globals, so a generator expression reads `n` | §6.4, L66 |
| 5 | G6 | digits inside a name (`y0`, `t1`, `H3`) are not question numbers; digits after a LaTeX command (`\le5`) or a subscript `_` still are (2,658 of 73,200 draws change, all name digits) | §4.3, L30, L31, `#qN` |
| 6 | G6 | `--jobs` defaults to 2 (the 3070's four slots are shared) | §11, README |
| 7 | G2 | non-vacuity: a verdict `P` / `¬ P` pair or a claim whose signature carries hypotheses proves them satisfiable, `theorem w : ∃ <data binders>, <hypotheses>`, from the lane's `witness:` lines; value records are covered by `u`, `refute:` needs satisfiable hypotheses by itself | §5.3, L56; fixtures `16.13 zero_residue`, `16.9 same_modulus_conflict`, `16.9 incompatible_pair` |
| 8 | G2 | the dimension of `EuclideanSpace ℝ (Fin n)` never grounds a question number (in 9.x it was all that grounded the label `∠2`, 16 records); a matrix dimension and every other `Fin n` still do (32.9 states "3 columns" by `Matrix (Fin 2) (Fin 3) ℚ`; excluding matrices too failed 8 correct records) | §5.2, L31 |
| 9 | G8 | `±` is the sign alone; `sq_nonneg (x ± $1)` is the hint template | §5.5, L59; fixture lane `13.1` |
| 10 | G7 | `refute:` (and `witness:`) tactics get `#k`, `#(k)`, `##k`, `@k` (and `?k` at value records) filled | §5.3; fixture lane `16.11 euler_valid euler_invalid` |
| 11 | orchestrator | reviewed the L57 patch (slots stripped before the banned-token check): kept, and applied to `refute:` and `witness:` too; `#eval` in a proof still fails | §5.4, L57, L56; fixture lanes `16.11` (positive, `#1` in `u`) and `16.13 full_residue_table` (negative) |
| a | G4, G6, G7, G8 | the one-label rule is judged per template group, and more: the `record` lanes of a template group share one lane block, whose outcome table and exclusivity checks span the group; a group whose admitted answers are one value is a copy (L53, value lanes included). Distinct from M-9, which stays pending | §5.3, §6.1, L53 |
| b | G4, G6, G7, G8 | one `value verdict` block kind: value outcomes by `signature:` with holes, label outcomes by `verdict:`; a label record refutes the value outcome for every value (`refute: (value)`), a value record refutes every label. Rejected: a hole type per signature (G4's `False` hole), which checks no exclusivity. P3 no longer needs it (the maintainer ruled option a) | §5.3, §8.4.1 |
| c | G6 | no binder-list slot. The question does fix the list's order and names, so a slot could be deterministic, but it would match any hypothesis list and so blind L32 to the part of the statement that carries the givens; and no statement over such a list pins 25.2's answer (the clashing pair lives in the proof, not the statement). 25.2 stays `none` | §8.4.2 (no change) |
| d | G8 | slots `#(k)` and `?(k)` for literals and holes in argument position: bare when nonnegative, parenthesized when negative; they also reject `(2)` and `-2`, which v2's `(#k)` / `#k` pairs let through | §5.2, §8.4.2, L32 |
| e | G2 | several templates per outcome are question surfaces, aligned by index across outcomes; exclusivity compares same-surface templates | §5.3, §8.4.1, L67 |
| f | G3 | the least `n` with `P n` is `IsLeast {v : ℕ \| P v} n` (L20 369 → 348 tokens, L21 299 → 311); the threshold pair is retired as a pinning form; no arithmetic slot | §5.4, §5.6 |
| g | G6 | no holes that are functions of binders: a lane whose answer has a fixed shape writes the shape in the template and holes its coefficients (24.4 `(a + #1 * b) ^ 2 - (a - #1 * b) ^ 2 = ?1 * a * b`, hole `4 * 11`). A function hole would move the shape into the hole and add a `funext` to `u` for no lane that needs it today | §5.4 (no change) |
| h | G4, G1 | numerals are never bound, in both tools (Lean −15 tokens on T-MF; Python median −1, range −5 to +1 over 15 records); F-8 of the band-8 file is superseded; one tuple assignment unpacks a call's result and its names are exempt from read-once (8.6 −9 tokens) | §4.3, §5.2, L28, L68 |
| i | G1 | L30 kept: the 23 tokens on 8.3 buy a program that checks the question's class `n ≡ r (mod m)` instead of one representative | §4.3 |
| j | G3, G5, G9 | §5.6 rows added: find-all `{x \| P x} = S` / `= ∅` (the empty set is a value, not a verdict), least `n` (item f), `HasSum f S` (pinning form 4); §5.2 states that an extremum or solution set's candidate is `v` or the question's name while the §5.2 lists name the other variables (no conflict with L49); `u`, `refute:`, `witness:` may use `try`, not `first` | §5.2, §5.4, §5.6 |
| k | G8 | the extremum set over a bound one-variable `f` is `f '' D` / `Set.range f` (21 and 14 tokens shorter per record; 65.3 and 65.4 proofs unchanged and kernel-checked); every other extremum keeps the set-builder. v2's "image banned" rule was measured only on records with `f` in place | §5.6, L49 |
| l | orchestrator | one gated-residue form: `Nat.Coprime b m ∧ b ^ e % m = r` with the rejection label `¬ ∃ r : ℕ, …` in one `value verdict` block (26 and 33 tokens, against 48 and 47 for the `Finset.filter` form); L49 rejects the filter form | §5.6, L49 |
| m | G3 | a degenerate majority does not change the status; the coverage note states the count of a predicate that rejects more than half the draws | §6.4, L66 |
| n | G4 | §5.4 row 1 (16.11/2 `Nat.Coprime 2 9 ∧ 2 ^ 100 % 9 = 7`) is the §5.6 form again after item l; its fixture lane now also holds the `Euler invalid` outcome and a `u` that uses slots | §5.4 |

Also in v2.1: T-CRT carries the guard `∧ R < M` (§5.6). Found while settling
item b: without it the value statement is true at a no-solution instance for
every `R ≥ M`, which the new `refute: (value)` check exposes (kernel-checked
counterexample in §5.3). The guarded `u` is the fixture lane `16.9
compatible_pair incompatible_pair`: it proves `M ∣ v2` from `x = v1 + v2` and
`v2 ∣ M` from `x = R + M`, so it takes no case split over `M` (checked at
`16 mod 30` and `107 mod 144`). The v2 fixture `u` closed `M % v2 = 0` by
`omega`, which fails once `v2` is a variable divisor under the guard. The v2
proof line `refine ⟨fun x => ?_, …⟩` has an untyped binder (L46); the form is
`fun x : ℕ => ?_` (+4 tokens on 16.9/7). The maintainer ruling P3 is recorded in §0
and §6.3.

### v2 (2026-09-26, A1): REVIEW-1 map

| REVIEW-1 | severity | what changed in v2 | owner |
|---|---|---|---|
| B-1 | BLOCKER | the uniqueness theorem `u` per value record, kernel-checked (§5.4, L57); 5 worked examples, 4 run by the self-test and 1 by hand on the 3070 | A1 (done); family agents write the lane proofs |
| B-2 | BLOCKER | 32.11 non-unique target: data defect | linear-algebra family agent |
| B-3 | BLOCKER | (a) grounding: L30, L31, lane constants in templates (§8.4.2); (b) a control is its parent with hole positions changed, derived (L61); (c) a control counts only when `¬ S[wrong]` is proved through `u` and the error is not on the signature (L63, L64); (d) beside records are design exemplars, not admissible (§6.3) | A1 (done) |
| B-4 | BLOCKER | NOT RUN detection, host probe, never cached, fails loudly (§11, L51); tagged-error parser | A1 (done) |
| M-1 | MAJOR | length never rejects (§9, L91); Spec 02 C-12, §6.5 step 6, §7.3 edited | A1 (text, done); A2 (batcher, f8e855a) |
| M-2 | MAJOR | `degenerate:` / `exclude:` predicates and L66 (§6.4); admission code not yet written | A1 (tooling, done); family agents (32.1, 32.3, 27.8, 4.4.5, 71.7 predicates); admission code: unassigned |
| M-3 | MAJOR | beside records labelled design exemplars, counted apart in the lint summary (§6.3) | A1 (done) |
| M-4 | MAJOR | production bank, 45 Python and 42 Lean phrases, position on `seed % 2` (§2.1, L12, L18); `make_record.py` and `recanon.py` updated | A1 (done); family agents re-render (§12 step 1) |
| M-5 | MAJOR | canonical sibling notation (§3.1, `notation.py`, L19) | A1 (done); family agents rewrite beside guesses |
| M-6 | MAJOR | one form per concept (§5.6, L49) | A1 (done); family agents migrate records |
| M-7 | MAJOR | one names rule for both tools, threshold two uses, measured (§4.3, §5.2, L28, L68) | A1 (done); family agents migrate records |
| M-8 | MAJOR | per-lane `hints:` tables, sign-normalized (§5.5, L59) | A1 (done); family agents declare hints |
| M-9 | MAJOR | v1's "not a tell" withdrawn; template-group definition stated; decision PENDING (§6.1) | A3 (evidence: NONE-LANES-1 §4); the maintainer (ruling) |
| M-10 | MAJOR | closed by the maintainer's ruling: proof tokens train at full weight | none |
| M-11 | MAJOR | cache salt with the remote toolchain, manifest and Mathlib revision; kernel time measured against a 10 s budget (§5.5, §11, L52) | A1 (done) |
| M-12 | MAJOR | 71.10 ungrounded question: data defect | real-analysis family agent |
| m-1 | MINOR | L31 fails a statement that drops a question given; §8.4.1 says when one may be dropped (a declared `wording:` number with a reason). 23.12 and 23.8/5 must comply | A1 (rule, done); number-theory family agents |
| m-2 | MINOR | "largest" = largest record token count over admitted draws (§9) | A1 (text, done); family agents add records |
| m-3 | MINOR | `verdict` kind with a checked table replaces `polarity` (§5.3, L56); claim guesses grounded (L58) | A1 (done); family agents migrate 32.5, 27.1, 27.14, 27.15 |
| m-4 | MINOR | `decide +kernel` rule narrowed to stated goals (§5.5) | A1 (done) |
| m-5 | MINOR | ambiguous hyphens fail L08 instead of being guessed (§3) | A1 (done) |
| m-6 | MINOR | decided: keep `<|A|>G<|/A|>` (C-06); extractors strip whitespace (§2) | A1 (done) |
| m-7 | MINOR | decided: keep `open`, measured +7 tokens median for qualified names; the line is fixed per lane (§5.1, L48) | A1 (done) |
| m-8 | MINOR | 27.1, 27.5, 27.6, 27.14, 27.15 rows must name the arithmetic shadow | proof-machinery family agent |
| m-9 | MINOR | 15.6/15.7 dead-branch witness when r = 0 | combinatorics family agent |
| m-10 | MINOR | printer vendored (`canon_printer.py`), drift reported (§4.1) | A1 (done) |
| m-11 | MINOR | `read:` keeps the answer's order (§7, review) | number-theory-strategy family agent (8.7) |
| m-12 | MINOR | 23.3, 23.12 tiny instance spaces: memorization | number-theory family agents (ruling may be needed) |
| m-13 | MINOR | 9.5 scale direction not stated: sibling requirement | geometry family agent |

Also in v2, not from REVIEW-1: NONE-LANES-1 corrections to §6.1 and §6.3 (band
9: 17 lanes `beside`, 6 `none`); the v1 self-test fixture moved to
`fixtures/broken_records_v1.md`, and the v2 fixture covers every new rule, the
12 REVIEW-1 mutations (as written and, for ML1-ML6, ported to the clean lane
16.11 `euler_valid`) and the host-down case, plus 30 unit checks.

### v1 (2026-09-26, Standardizer)

First normative version, from the 13 pilot files and rulings R1-R9.

## Appendix A. Pilot conventions: adopted, amended, rejected

Rows marked v2 changed in version 2. "Adopted" means the pilot rule is part of this standard as written. "Amended"
names the change. "Rejected" names the rule that replaces it. Pilot ids are the
ids in each file's §9 as the pilot wrote it.

### A.1 Python bands

| file | id | verdict |
|---|---|---|
| multiplication | 1 inline a lone relation, never bind a given | v2: adopted in substance: an object used once is inlined, one used twice is bound (§4.3) |
| multiplication | 2 operands in question order | adopted |
| multiplication | 3 literals plain decimal | adopted |
| multiplication | 4 ASCII operators, one space | adopted through `ast.unparse` (§4.1) |
| multiplication | 5 print the bare value | adopted (§4.4) |
| multiplication | 6 guess = Python print form | rejected: guess = DSL answer (§3) |
| multiplication | 7 admission folds separators | adopted: the `int` comparator folds (§7) |
| multiplication | 8 per-digit prediction metrics | out of scope for STYLE (evaluation, Spec §8) |
| multiplication | 9 DSL and tool siblings never share a sequence | adopted as a training rule; not a record rule |
| fractions | C-1 rational prints via `Fraction.__str__` | adopted as the output; the guess is the DSL answer |
| fractions | C-2 `Fraction(n, d)` unreduced | adopted (§4.3) |
| fractions | C-3 transcribe, perform no hand step | adopted (§4.3) |
| fractions | C-4 `÷` by operand type; mixed literal parenthesized | amended: parentheses as `ast.unparse` gives them |
| fractions | C-5 print the DSL form, divmod epilogue | rejected (R2, §4.4) |
| fractions | C-6 inline; `ans`, `q, r` names | amended: no `ans` binding is needed without the epilogue |
| fractions | C-7 suffix placement | amended: seed-keyed prefix or suffix; v2 keys the position on `seed % 2` (§2.1) |
| fractions | C-8 divmod negative trap | moot: no divmod |
| fractions | C-9 guess ungrouped Python form | rejected (§3) |
| fractions | Q-1 whitespace inside `<|A|>` | decided: none (§2) |
| decimals | 1 exact type `Fraction` | adopted (§4.3) |
| decimals | 2 `Fraction('<digits>')` literals | adopted (§4.3) |
| decimals | 3 compared by value | adopted (§7) |
| decimals | 4 guess = DSL answer verbatim | adopted, with U+2212 (§3) |
| decimals | 5 transliterate, question order | adopted |
| decimals | 6 non-terminating stays `p/q` | adopted |
| decimals | 7 rounding via `Decimal` | rounding still rejected (`.quantize()` banned); `Decimal` itself adopted by R-9 (2026-09-30) for decimal answers, §4.3 "Decimal answers" |
| decimals | 8 imports beyond the prelude | superseded by §4.2 |
| quadratic | C-Q1 ascending, distinct values | adopted for the DSL answer where the DSL already does it; the comparator reads roots as a set |
| quadratic | C-Q2 render normal form for the guess | rejected: the guess is the DSL answer (§3); a wrong or non-unique DSL answer goes to a beside-stage |
| quadratic | C-Q3 guess canonical, not printed bytes | amended: guess = DSL answer, compared by value |
| quadratic | C-Q4 one library call when the question names no method | adopted |
| quadratic | C-Q5 symbols from the question, assumptions only from a stated domain | adopted (§4.3) |
| quadratic | C-Q6 code literals transliterate | adopted |
| quadratic | C-Q7 no separators in guesses | rejected (§3) |
| nt-strategy | C-01 verdict conditional expression, positive first | adopted (§4.4) |
| nt-strategy | C-02 program blind to the verdict | adopted (§4.4) |
| nt-strategy | C-03 one program per question shape | adopted as one template per lane; a shape shared by lanes shares the template |
| nt-strategy | C-04 definition, not method | adopted (§4.3) |
| nt-strategy | C-05 search on finite domains, bound as code | adopted (§4.3) |
| nt-strategy | C-06 a search is one expression | adopted (§4.3) |
| nt-strategy | C-07 congruence `(a - b) % m == 0` | adopted, parentheses per `ast.unparse` |
| nt-strategy | C-08 substitute the stated representative | adopted |
| nt-strategy | C-09 loop variable name | adopted |
| nt-strategy | C-10 names | adopted (§4.3) |
| nt-strategy | C-11 `math.` / `sympy.` qualified | adopted (§4.2) |
| nt-strategy | C-12 guess = stdout; sets as sorted lists | rejected (§3, §4.4) |
| nt-strategy | C-13 invented positive label | rejected: a label the DSL never emits is an invented answer; the lane goes to a beside-stage |
| nt-strategy | C-14 no variant for wording-fixed answers | adopted (§6.2) |
| nt-strategy | C-15 algorithm-defined answers use a parity-tested library call | adopted |
| nt-strategy | C-16 black layout | rejected: `ast.unparse` (§4.1) |

### A.2 Lean bands 9-30

| file | id | verdict |
|---|---|---|
| geometry | C-01 `EuclideanSpace ℝ (Fin 2)` | adopted (§5.2) |
| geometry | C-02 `open EuclideanGeometry in` | amended: `open EuclideanGeometry` on line 2 when `∠` is used (§5.1) |
| geometry | C-03 degrees as `d * π / 180` | adopted |
| geometry | C-04 right angles mirror the surface | adopted |
| geometry | C-05 alphabetical angle and dist names | adopted |
| geometry | C-06 `h1..hn` | adopted; `e1..en` for intermediates rejected: `have` continues the `h` count (§5.2) |
| geometry | C-07 role map per template | adopted |
| geometry | C-08 parallel as a signed scalar | adopted |
| geometry | C-09 every given is a hypothesis | adopted; v2 lints it (L31) |
| geometry | C-10 similarity forms | adopted; `∼` needs `open Similar` (§5.1) |
| geometry | C-11 guess without commas | rejected (§3) |
| geometry | C-12 fixed proofs, explicit `dist_comm` args | adopted; the `open Nat` trap is gone with §5.1 |
| geometry | C-13 value only in the conclusion | adopted |
| geometry | C-14 verdict types get no variant | v2: rejected: a verdict pair with a Lean statement for both polarities is a `verdict` lane; band-9 verdict lanes are `beside` (§6.3, NONE-LANES-1) |
| geometry | C-15 plural asks conclude a conjunction | adopted |
| geometry | C-16 nondegeneracy the proof uses | adopted |
| geometry | C-17 area via `areaForm` | adopted |
| inequalities | C-B1 `IsLeast`/`IsGreatest` ∃-set form | adopted; v2 fixes the variable to `v` or a question name (§5.6) |
| inequalities | C-B1a `IsGLB`/`IsLUB` for unattained | adopted |
| inequalities | C-B2 condition order | adopted |
| inequalities | C-B3 carrier ℝ, ℤ for finite integer domains | adopted (§5.2) |
| inequalities | C-B4 `v`, `h1..`, `t` | adopted |
| inequalities | C-B5 centred-square hints | v2: amended: a per-lane `hints:` table, sign-normalized (§5.5, M-8) |
| inequalities | C-B6 witness rules | adopted |
| inequalities | C-B7 closer by lane | adopted |
| inequalities | C-B7a division facts | adopted |
| inequalities | C-B8 transliterated expression | adopted |
| inequalities | C-B9 `<|A|>` = generator answer, ASCII minus | amended: U+2212 (§3) |
| combinatorics | K-01 `decide +kernel` | adopted (§5.5) |
| combinatorics | K-02 filter card | adopted |
| combinatorics | K-03 object encodings | adopted |
| combinatorics | K-04 statement class by shape | adopted |
| combinatorics | K-05 10 s kernel budget, one form per lane | adopted; v2 measures it (L52) |
| combinatorics | K-06 body independent of template wording | adopted |
| combinatorics | K-07 complement via `card_sdiff` | adopted |
| combinatorics | K-08 proof hygiene, no `push_neg` | adopted (§5.1, L44) |
| combinatorics | K-09 `t`, qualified names | adopted |
| combinatorics | K-10 closed forms over question literals | adopted |
| combinatorics | K-11 canonical witnesses | adopted |
| combinatorics | K-12 literal values in proofs | adopted |
| combinatorics | K-13 `<|A|>` Lean literal | rejected (§3) |
| combinatorics | K-14 `∣`, `¬ ∣` | adopted |
| combinatorics | K-15 kernel cost by profiler | adopted |
| combinatorics | Q-1 `def` in a body | rejected: one declaration (§5.1); a lane that needs a `def` has no variant |
| theorem-families | S-1 the hole pins the value | adopted (§5.4) |
| theorem-families | S-2 `Nat.ModEq` on the given side | v2: amended: `%` equalities over ℕ (§5.6) |
| theorem-families | S-3 one template per question bank | adopted |
| theorem-families | S-4 gate first | adopted |
| theorem-families | S-5 verdict last | adopted |
| theorem-families | S-6 transcribe the question | adopted |
| theorem-families | S-7 existence over `ZMod m` | adopted |
| theorem-families | S-8 theorem `t` | adopted |
| theorem-families | V-1 ascending `Finset` literals, `∅` | adopted |
| theorem-families | V-2 tuples joined by `∨` ascending | adopted |
| theorem-families | V-3 `<|A|>` = DSL answer, compiler table to the hole | adopted, with `read:` as the table (§7) |
| theorem-families | L-1 `decide +kernel` | adopted |
| theorem-families | L-2 `omega` for congruence systems | adopted |
| theorem-families | L-3 proof text fixed per template | adopted |
| theorem-families | L-4 no `set_option` | adopted (L44) |
| theorem-families | L-5 linter warnings are not failures | rejected: a record body prints nothing; the unused-variable warning is accepted only beside `t` (§5.5) |
| theorem-families | K-1, K-2 cost measurements | adopted as facts; K-2's 10³ search bound stands with K-05 |
| arithmetic-functions | S-9 Mathlib names reachable from the header | amended: qualified names (`Nat.totient`, not `φ`) (§5.1) |
| arithmetic-functions | S-10 never state a junk value | adopted (§5.4) |
| arithmetic-functions | V-4 multi-value conjunction in answer order | adopted |
| diophantine | S-11 uniqueness clause for "smallest", "all" | adopted (§5.4) |
| diophantine | S-12 construction statement when uniqueness is too slow | adopted, and the family file says so in the lane row |
| diophantine | S-13 ℤ claims, `ZMod` bridge | adopted |
| diophantine | S-14 the theorem that names the concept | adopted |
| diophantine | S-15 types from the question | adopted |
| diophantine | L-6 proof constants from the DSL trace | adopted (§5.5) |
| recognition | C-1 no variant when nothing pins the answer | adopted (§6.2) |
| recognition | C-2 reuse, don't fork | adopted |
| proof-machinery | C-1 `<|A|>` = DSL answer | adopted, with U+2212 |
| proof-machinery | C-2 kinds V, Z, P | adopted as value, claim, verdict (v2 §5.3) |
| proof-machinery | C-3 intermediates in `have` | adopted |
| proof-machinery | C-4 `X>=Y` answers as conjunction | adopted |
| proof-machinery | C-5 residue split via `omega` + `rcases` | adopted |
| proof-machinery | C-6 simp list from the statement | adopted |
| proof-machinery | C-7 DSL mod notation to ℤ `%` | v2: amended: T-CRT over ℕ, no `[MOD` (§5.6) |
| proof-machinery | C-8 types | adopted (§5.2) |
| proof-machinery | C-9 verdict records | adopted as `verdict` kind (v2 §5.3) |
| proof-machinery | C-10 classical RAA text | adopted |
| proof-machinery | C-11 descent by strong induction | adopted |
| proof-machinery | C-12 iterate notation | adopted |
| proof-machinery | C-13 no variant when the question forbids the tool | adopted (§6.2) |
| proof-machinery | C-14 arithmetic shadow category | amended: an arithmetic shadow fails the probe in bands 31+ (§6.1); in bands 9-30 it is recorded as `record` with the shadow named in the row note |
| proof-machinery | C-15 fixed per-template hypothesis names | rejected: `h1..hn` (§5.2) |
| proof-machinery | C-16 probe the whole small instance space | adopted |

### A.3 Bands 31+

| file | id | verdict |
|---|---|---|
| linear-algebra | C-1 guess = DSL answer | adopted |
| linear-algebra | C-2 compare after fold and space deletion | amended: typed comparator (§7) |
| linear-algebra | C-3 `sympy.Matrix` | adopted |
| linear-algebra | C-4 print form per shape, f-string labels | amended: print the `Matrix` itself; labels become a tuple (§4.4) |
| linear-algebra | C-5 never divide Python ints | adopted (§4.3) |
| linear-algebra | C-6 names from the question and the DSL labels | adopted |
| linear-algebra | C-7 reject guard in every instance | adopted |
| linear-algebra | C-8 named objects as binder plus hypothesis | v2: amended: only for an object used twice or more (§5.2, M-7) |
| linear-algebra | C-9 Lean literal forms | adopted |
| linear-algebra | C-10 ring per substage | adopted |
| linear-algebra | C-11 tactic by ring | adopted |
| linear-algebra | C-12 Mathlib names | adopted |
| linear-algebra | C-13 reject through Mathlib's value | amended: a junk value is never stated (§5.4); `A⁻¹ = 0` is banned |
| decision-lanes | C-14 rejection string printed literally | adopted as a verdict label |
| decision-lanes | C-15 `solve(..., dict=True)` classification | adopted |
| decision-lanes | C-16 system as its solution set | adopted |
| decision-lanes | C-17 `A⁻¹ = 0` | rejected (§5.4) |
| decision-lanes | C-18 exactly one provable value | adopted (§5.4) |
| rank | C-19 to C-22 rank and nullity certificates | adopted |
| rank | C-23 rref has no Lean statement | adopted (§6.2) |
| optimization | C-1 multi-field grammar = DSL answer | adopted for the guess; the program prints a tuple (§4.4) |
| optimization | C-2 ties list all points | adopted |
| optimization | C-3 ASCII minus in guess | rejected (§3) |
| optimization | C-4 rationals `p/q` | adopted |
| optimization | C-5 `opt` answer type | replaced by `type: record` with `read:` (§7) |
| optimization | P-1 one template per question shape, every branch | adopted (§4.4) |
| optimization | P-2 candidate enumeration | adopted |
| optimization | P-3 names | adopted |
| optimization | P-4 transcription | adopted through `ast.unparse` |
| optimization | P-5 exactness | adopted |
| optimization | P-6 sense differs by one token | adopted |
| optimization | L-1 value plus full argmin set | adopted (§5.4) |
| optimization | L-2 every binder typed | adopted (§5.2) |
| optimization | L-3 explicit gates for `1 / 0 = 0` | adopted |
| optimization | L-4 proof skeleton and hint policy | adopted |
| optimization | L-5 ℝ everywhere | adopted for this band |
| optimization | L-6 parentheses only in argument position | adopted (§5.2) |
| optimization | L-7 theorem `t` | adopted |
| convex-sets | C-6 tuples via f-string | rejected (§4.4) |
| convex-sets | C-7 value plus verdict string | adopted for the guess; the program prints a tuple |
| convex-sets | P-7 points as tuples | adopted |
| convex-sets | P-8 verdicts computed | adopted |
| convex-sets | P-9 slope via `diff` | adopted |
| convex-sets | L-8 projection statement | adopted |
| convex-sets | L-9 verdict polarity hole | adopted as `verdict` kind (v2 §5.3) |
| convex-sets | L-10 second derivatives via `HasDerivAt` | adopted |
| convex-sets | L-11 convexity proofs | adopted |
| real-analysis | C-1 labelled answer printed by f-string | amended: guess = DSL answer; the program prints a tuple |
| real-analysis | C-2 program literals are question literals | adopted |
| real-analysis | C-3 definition-first programs | adopted (§4.3) |
| real-analysis | C-4 least witness via `IsLeast` | adopted |
| real-analysis | C-5 every statement pins the value | adopted (§5.4) |
| real-analysis | C-6 verdict selects the statement shape | adopted (§5.3) |
| real-analysis | C-7 the property, not its arithmetic shadow | adopted (§6.1) |
| real-analysis | C-8 the probe counts the 512 budget | rejected: R5 and R9 keep large records and report them |
| real-analysis | C-9 literal forms | adopted (§5.2) |
| real-analysis | C-10 qualified names, no `push_neg` | adopted |
| real-analysis | C-11 index from 1 | adopted |
| real-analysis | C-12 `let` for a repeated term | amended: a named object used twice is a binder plus hypothesis (§5.2); an unnamed repeated term may be a `let` |
| real-analysis | C-13 op-registry lowering | out of scope for STYLE (compiler design) |
