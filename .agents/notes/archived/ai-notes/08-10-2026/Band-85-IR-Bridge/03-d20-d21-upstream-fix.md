# D-20 / D-21 — fixed upstream instead of filtered around

**2026-08-11.** the maintainer: *"get it done."* The 2026-08-10 pass filtered 5,160
records out of band 85 and dropped the whole paraphrase pool. Both were
stopgaps around defects in the build. This is the repair.

## D-20 — `convert_gsm8k.py` grounded operands by numeric coincidence

The converter resolved an operand to a prior step's result whenever the values
matched, **ahead of** grounding it on the question.

`gsm8k_train_1830`: ice at "$3.00 for a pack of 10", 15 people x 2 lb = 30 lb =
3 packs. Because 3 packs equalled the $3 price, the `$3.00` was discarded and
the converter emitted `r2 := r1 × r1` — packs times packs. 3 x 3 = 9 is the gold
answer, so certification, the answer key, and every audit passed. Then the
counterfactual pass perturbed 15 -> 16 and shipped **10.24 where the answer is
9.60**.

`ir_perturbation` cannot catch this. It requires the answer to RESPOND to a
perturbation, not to respond correctly.

### The fix, three parts

1. **An unclaimed question span outranks a coincidental prior result.** This
   inversion is the fix proper.
2. **Facts are keyed by SPAN, not by value.** "Lynne bought 7 books ... each book
   cost 7$" used to collapse into one fact, so `r1 := r0 × a` multiplied a book
   count by a book count. Distinct spans now give distinct facts — which is what
   makes value perturbation sound at all: moving the book count must not move
   the price.
3. **A row that leaves a question number unconsumed is rejected.** The "every
   given consumed" property the IR design called for and nothing enforced.

Plus `_STOP` extended with prepositions, so `given: from = 56` / `given: with =
21` stop happening. Names are cosmetic (grounding is checked on value and span)
but they are read whenever the raw IR is.

### Verified end to end

```
base   gsm8k_train_1830      r2 := pack × r1     3 × 3   = 9    (was r1 × r1)
cf/0   15 people -> 16       r2 := pack × r1     3 × 3.2 = 9.6  (was 10.24)
cf/1   2 lb -> 4 lb          r2 := pack × r1     3 × 6   = 18
Lynne  two distinct 7s       given: books = 7, magazine = 7
```

## The bigger lever was not D-20

Profiling every rejection showed `ungrounded relation literal` dominated at
**3,543 rows (47% of the corpus)**, and the top ungrounded values were 2, 3, 1,
4, 5, 10, 12 and 0.01 / 0.2 / 0.5 / 0.25 / 0.8 / 0.1 — **spelled-out cardinals
and percentages**.

So `ir/provenance.py` gained:

* `one`..`twenty`, `hundred`, `thousand` as `LEXICAL_CONSTANTS`. A spelled
  cardinal carries no operator obligation (unlike "half" or "twice"), so
  `_lexical_use_compatible` accepts it in any role while still binding one exact
  value.
* a **`percent_fraction`** contract: "20% commission" grounds the `0.2` the
  chain multiplies by. Bounded to rates in (0, 1] so a literal `20` cannot claim
  grounding from "20%" — that is `percent_base` arithmetic with its own contract.

`ungrounded relation literal` fell **3,543 -> 2,242**.

## Yield

| | v2 | **v3** |
|---|---|---|
| certified | 3,353 (44.9%) | **3,891 (52.1%)** |
| base train records | 3,032 | **3,512** |
| `derivation_defect` rate | 21.0% | **4.4%** |
| **clean base records** | 2,394 | **3,358 (+40%)** |
| answers != GSM8K `####` gold | 0 | **0** |
| value counterfactuals | 18,059 | **20,449** (97.0% accepted) |

**Correction to my own estimate.** I told the maintainer the upstream fix would recover
~7,800 records. The D-20 fix alone recovered ~300 base records; the provenance
widening did the rest. The figure was a guess and I should have marked it as one.

`derivation_defect` stays as a residual net over the 4.4%. It knowingly
over-rejects — "600 miles, back and forth" really is `600 + 600` — but at 4.4%
that trade is worth taking for a band whose purpose is teaching derivations. At
21% it was not, which is why the converter fix had to come first.

## D-21 — the paraphrase build had no fidelity gate

The teacher paraphrases inherit the base record's IR **unchanged**, so nothing
in certification can notice that the question no longer describes it:
`ir_facts_grounded` only asks that each fact value appear somewhere in the
prose, whatever the prose now means.

Measured on the v2 output: **38.9%** carried the model's own scaffold inside the
question, **33.1%** no longer stated the same numbers as the source. One read
*"She gives her sister 3 shirts"* over an IR that divides by 3.

`scripts/build_stage1_paraphrases.py` now:

* strips the whole scaffold family — a short leading clause ending in a colon
  that talks about rewriting — rather than the three fixed labels it matched
  before;
* **rejects any candidate whose scaffold survived cleaning.** The stripper alone
  got 38.9% -> 1.21%, and the 31 stragglers had preambles longer than the strip
  bound. Fail-closed is the difference between "usually clean" and "clean";
* requires the question's **number multiset to match the source exactly**. This
  is strictly stronger than the existing anchor check, which passes invented
  numbers by construction.

Final run: **2,562 of 3,512 accepted (72.9%)**, and on the accepted set

| | before | after |
|---|---|---|
| scaffold text in the question | 38.9% | **0.00%** |
| numbers differ from the source | 33.1% | **0.00%** |

Rejections: `missing_required_anchor` 2,170, `not_distinct_complete_question`
786, `numeric_fidelity:restates` 527, `:invents` 427, `:drops` 153,
`ir_relation_literals_grounded` 92.

`min_acceptance_rate` lowered 0.80 -> 0.60 **with the reason recorded in the
config**: the floor was set against an anchors-only admission standard, and a
measured 72.9% under a strict gate is healthy rather than a malfunction. 0.60
still catches what the floor is for — a broken teacher scores near zero.

## Band 85 on the v3 pool

**25,162 records**, up from 15,924 (+58%). The residual filter now drops 1,346
(was 5,160) and the token ceiling drops 15.

| lane | records | lines | tok med/max | cert | distinct ans | modal | shape conflicts |
|---|---|---|---|---|---|---|---|
| 85.1 | 7,667 | 6-9 | 147 / 230 | 300/300 | 413 | 2.4% | 0 |
| 85.2 | 7,086 | 8-12 | 186 / 290 | 300/300 | 419 | 1.8% | 0 |
| 85.3 | 4,630 | 10-16 | 221 / 330 | 300/300 | 438 | 1.8% | 0 |
| 85.4 | 5,779 | 12-30 | 291 / 478 | 300/300 | 490 | 1.1% | 0 |
| 85.5 | 25,162 | 3-13 | 123 / 337 | 300/300 | 459 | 1.6% | 0 |

Suite: **6239 passed, 0 failed** (167.17s).

### One bug the rebuild exposed in my own verifier

The cardinal widening made **fact-less records** possible: when every quantity is
spelled out ("two boxes of fourteen pencils with six given away"), all of them
ground as relation literals, the record has no facts, and its natural trace opens
on `derive:` instead of `given:`. `verify_ir_trace` discriminated its two lanes on
a leading `given:`, so it mis-routed those into compute-replay and refused them
for not being their own proof steps -- 2 of every 150 draws in 85.1.

Now discriminates on `goal:`, which `render_trace` always emits exactly once and
the FORMAL compute tail never does. 131 of 25,162 records (0.5%) are fact-less;
they stay in the extraction lanes (the question does state the quantities, in
words) and `tests/certification/test_ir_trace_oracle.py` pins the routing.

## Left pointing at v2 on purpose

`configs/eval/ir_ladder.yaml` keeps its v2 data. Every label in that file says
v2 (wandb name, group, tags); repointing the data while keeping the labels would
produce runs that claim to measure v2 and do not. A v3 ladder needs its own
config with v3 labels.
