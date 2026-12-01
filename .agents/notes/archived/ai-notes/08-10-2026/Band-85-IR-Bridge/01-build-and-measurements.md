# Band 85 — the typed-IR bridge, built and measured

**2026-08-10.** the maintainer: *"we must do a full bridge stage… take real math samples
from some datasets and generate scratch pads for those samples… I am hesitant to
try to generate them."* Then: *"focus on the IR path, build stages for it at the
end. Once we confirm it is generating nicely I want to look at other math
datasets to do the same with."*

## What already existed (nothing new was generated)

The IR path was built 2026-07-10 and then left. It is intact:

| artifact | rows | note |
|---|---|---|
| `data/ir/gsm8k_v2/gsm8k_ir.train.jsonl` | 3,032 | 44.9% cert of GSM8K train |
| `..._value_counterfactuals.train.jsonl` | 18,059 | 6 variants/base, 99.3% accepted |
| `..._teacher_paraphrases.train.jsonl` | 2,689 | Llama-3.2-3B, QUESTIONS only |
| **pool total** | **23,780** | |

`gsm8k_compiler_augmented` (21,091) and `gsm8k_paraphrase_pairs` (5,721) are
**unions** of the three above. Loading them would double-count every base record.
The generator does not.

**No LLM authored a trace line.** The teacher model reworded questions; the IR is
unchanged; the executor computes; our renderer writes the trace. That is the
answer to the stated hesitation — the LLM is a paraphraser here, never a solver.

**v1 vs v2:** `data/ir/gsm8k` (v1) certifies 6,254 at 83.7%; every config points
at `gsm8k_v2`, which certifies 3,353 at 44.9%. The whole gap is one added build
check, `ungrounded relation literal`, which rejects 3,543 rows. Use v2.

## What was built

- `src/olympiad_data/generators/ir_bridge.py` — 5 lanes, file-backed, `_rng` → record.
- `src/olympiad_data/certification/ir_trace.py` — band-85 verifier.
- `configs/runs/stage85_ir_bridge_bundled.yaml` — schedule fragment, chained into
  the 4 `stage1_joint_then_full*` curricula (NOT into the dated repair configs;
  those enumerate a repair, and band 85 is not one).
- `curriculum/stages.py` — 5 substage descriptors, `MAX_STAGE` 84 → 85.
- `certification/policy.py` — band 85 floor C1.
- Tests: `tests/generators/test_ir_bridge.py` (22), `tests/certification/test_ir_trace_oracle.py` (38).

### The certification decision (the load-bearing one)

`verify_strategy_trace` refuted **200/200** clean samples. Its grammar requires a
tactic line (`recognize:`/`route:`/`use:`) and a `check:` line; the IR grammar has
neither. The cheap fix — add `derive:` to `STRATEGY_DSL_PREFIXES` — would have
confirmed line prefixes and nothing else, and the answer would then be "certified"
by `_symbolic_answer_check` comparing the generator's answer to its own metadata.
A tautology.

Instead band 85 routes to `certify_ir`, and the trace is verified by **re-parsing
it** and requiring the identical `semantic_signature()`. `numeric_answer` and
`symbolic_answer` are deliberately left unset so the IR battery is the only route
to C1.

## Measurements (all at difficulty 1.0)

Lane sizes: shallow 8,509 / medium 7,525 / deep 4,517 / deepest 3,229.

| lane | depth | lines (600 draws) | tokens median/max (300 draws, spun+formatted) |
|---|---|---|---|
| 85.1 | 1-2 rel | 5-12 | 154 / 254 |
| 85.2 | 3 rel | 9-14 | 196 / 325 |
| 85.3 | 4 rel | 11-17 | 238 / 359 |
| 85.4 | 5-8 rel | 13-26 | 296 / 445 |
| 85.5 | formal | 2-9 | 125 / 278 |

Full-pool token maxima with the 17 special tokens registered and the trailing EOS
counted: **natural 463, formal 319** vs the 512 ceiling. Zero overflow, so no
exclusion filter. *An earlier reading of "17 records over 512" was an artifact of
NOT registering the special tokens — `<|S|>`, `<|0|>` etc. then tokenize as
several tokens each.*

Quality, 1500 draws/lane:

| lane | distinct answers | modal share | **trace-shape conflicts** | answer verbatim in question |
|---|---|---|---|---|
| 85.1 | 638 | 2.1% | **0** | 5.5% |
| 85.2 | 653 | 1.4% | **0** | 3.7% |
| 85.3 | 676 | 1.3% | **0** | 5.5% |
| 85.4 | 683 | 1.3% | **0** | 4.5% |
| 85.5 | 738 | 1.7% | **0** | 4.6% |

Zero trace-shape conflicts is the pretraining contract's hard requirement: one
question, one trace. Question repeats DO occur (sampling with replacement) and
every repeat agreed. The 3.7-5.5% "leak" is coincidence — a small answer like 12
appearing somewhere in the prose — the audit's own flag threshold is 50%.

`WordSpinner` altered **0/400** raw questions. Spinning is `{{SLOT}}`-only and
these questions are final text, so the training path passes them through.

## The gate is real

Every tamper is refuted with an accurate reason:

| tamper | result |
|---|---|
| baseline | accepted, C1_answer_oracle |
| answer +1 | refuted — "shipped answer '121' != certified record answer '120'" |
| one arithmetic line corrupted | refuted — semantic signature mismatch |
| `derive:` lines dropped | refuted — semantic signature mismatch |
| `cert_payload` removed | refuted — "no cert_payload" |
| payload swapped for another record | refuted — answer mismatch |

## Test status

`./.venv/bin/python -m pytest tests/ -q -p no:randomly` →
**6226 passed, 6 skipped, 1 xfailed, 2 xpassed, 0 failed** (153.37s).
Baseline before this work was 6166 passed; +60 = the two new files exactly.

Three pre-existing tests hard-coded band 84 as the ceiling and failed on first
run. All three now derive the bound from `MAX_STAGE`, so the next band will not
trip them. `test_hydra_stage1_runtime.py` had a comment predicting exactly this.

## Compliance pass (same day, after reading generated samples)

The maintainer: *"get it compliant then generate traces to look at."* Four contract
violations measured against `generators/CLAUDE.md`, then two data defects found
by reading the output.

| gap | before | after |
|---|---|---|
| English words in the scratchpad | 2,530 distinct names over 9,613 facts | **0** |
| compute lines doing >1 operation | 15.0% (11,300 / 75,109) | **2.7%** |
| records over the 512-token ceiling | 0 before split, 17 after | **0** (7 dropped) |
| `check:` line | absent | **still absent, deliberately** |

`ir/normalize.py` does the first two on the RECORD, not in the renderer, so
`ir/render.py` stays byte-identical for the MORPH shard path.

- **Names** become `a, b, c...` in order of first mention in the question. Facts
  arrive in converter order unrelated to the prose (one record ordered its spans
  22, 106, 144, 41, 65), so this also makes the `given:` block a left-to-right
  reading of the question instead of free target noise.
- **The split is value-aware.** Splitting `45 ÷ 55 × 440 = 360` naively yields
  `45 ÷ 55 = 9/11` and then `9 ÷ 11 × 440` — the renderer must re-expand a
  non-terminating fraction as division for round-trip stability, so the split
  adds a line AND leaves a two-operator one. Those stay inline; that is the
  entire 2.7% residual.
- **No `check:` line.** A linear arithmetic chain has no independent
  recomputation to check against, so the only available line would restate the
  last compute step. That is the ceremony the ledger flags (band 21: no
  independent verification in any of its 300 `check:` lines). The real
  verification is `certify_ir`'s perturbation gate.

### D-20: the converter invents operands (found by reading samples)

`convert_gsm8k.py` grounds operands by searching the question for a nearby word.
When it cannot find one it **silently reuses a variable it already has.**

`gsm8k_train_1830` — ice is "$3.00 for a pack of 10", 15 people × 2 lb = 30 lb =
3 packs. The `$3.00` was never grounded, and the converter emitted
`r2 := r1 × r1` — packs times packs. 3 × 3 = 9 is the right answer for the wrong
reason, so it passed every gate. **Then the counterfactual pass perturbed 15 → 16
and shipped 10.24 where the answer is 9.60.**

`ir_perturbation` does not catch this: it requires the answer to RESPOND to a
perturbation, not to respond correctly.

Scale over the base pool: all 3,032 answers match GSM8K `####` exactly, but
- 278 (9.2%) contain a self-reference `x op x`,
- 439 (14.5%) leave a question number in no fact and no literal,
- union 638 (21.0%), which is **5,160 records with descendants**.

`ir/normalize.py::derivation_defect` excludes them. Kept out of `certify_ir`
on purpose — those checks also gate the MORPH shards. **The real fix is in the
converter**: ground the operand or reject the row.

### D-21: the teacher paraphrases are not faithful — pool dropped

`gsm8k_teacher_paraphrases` (2,689) is the only part a model touched, and the
only part whose question can disagree with its own IR, because the IR is
inherited unchanged.

- **38.9%** (1,047) still carry the model's scaffold inside the question:
  *"Here's a rewritten problem in natural English: Weng earns $12 per hour..."*
- **33.1%** (889) no longer state the same numbers as the original. One sampled
  paraphrase reads *"She gives her sister 3 shirts"* over an IR that divides by 3.

No gate can catch this — certification is over the IR, and the IR is correct.
**Removed from the band-85 pool.** Base + counterfactuals are programmatic
end-to-end. Re-earning these means re-running the build with a fidelity gate
(strip scaffold, require the question's number multiset to match), not relaxing
anything here.

### Final pool and lane shape

23,780 → **15,924** (−5,160 mis-parse, −2,689 paraphrase, −7 over budget).

| lane | records | lines | tokens med/max | cert | distinct ans | modal | shape conflicts |
|---|---|---|---|---|---|---|---|
| 85.1 | 5,313 | 6-10 | 151 / 234 | 150/150 | 405 | 2.4% | 0 |
| 85.2 | 4,624 | 9-13 | 188 / 290 | 150/150 | 431 | 1.4% | 0 |
| 85.3 | 2,846 | 11-17 | 223 / 332 | 150/150 | 437 | 1.9% | 0 |
| 85.4 | 3,141 | 13-30 | 289 / 512 | 150/150 | 477 | 1.1% | 0 |
| 85.5 | 15,924 | 2-12 | 123 / 355 | 150/150 | 477 | 1.5% | 0 |

Suite: **6237 passed, 0 failed** (161.60s).

### Residual issues, not fixed

1. **Two distinct quantities that share a value get one symbol.** `Lynne bought
   7 books ... each book cost 7$` binds both to `a = 7`, giving
   `r1 := r0 × a`. Arithmetic and answer are right; the binding is wrong, and a
   counterfactual perturbing the book count would wrongly move the price.
   `derivation_defect` misses it — 7 IS consumed and there is no `x op x`.
2. **Counterfactuals ignore domain constraints.** Perturbing "$77 earned" over
   "$2.25 per puppy" yields `148/9` puppies. The math is exact and certified;
   the instance is nonsense. 9.2% of drawn answers are non-terminating fractions.
3. Digit grouping is still absent (`6900`, not `6,900`), unlike the elementary
   bands. The grader folds commas, so this is a notation-consistency issue, not
   a correctness one.

## Not verified

- **Nothing has been trained.** This is generation + certification only. No claim
  about whether band 85 actually routes prose into the trace circuit.
- Shard building at band 85 has not been exercised — certification was called
  directly, not through `ShardManager`'s retry/quarantine path.
- The 44.9% v2 certification rate was not re-derived; it is read from
  `report.json` dated 07-10.

## Known wart (not blocking)

The GSM8K converter's `_derive_name` picks a nearby word for fact names, which
sometimes lands on a preposition: `given: with = 11`, `given: collector = 50`.
Grammatically odd, semantically harmless (names are opaque identifiers to the
model), but it is noise in a band whose whole point is grounding. Candidate
improvement in `ir/convert_gsm8k.py`, not in the generator.

## Next (the maintainer's stated order)

Other datasets through the same path. SVAMP / ASDiv / MAWPS are the natural next
step: small, clean, less contaminated than GSM8K. MATH is different in kind — it
has no `<<expr=result>>` annotations, so the parse *is* the solution and an LLM
chain there is distillation, not verification. Label the tier, weight it down,
and keep perturbation as the gate.
