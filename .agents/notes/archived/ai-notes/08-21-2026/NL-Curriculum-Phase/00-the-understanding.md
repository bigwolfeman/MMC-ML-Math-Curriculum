# The NL curriculum — the understanding, so it does not drift

**2026-08-21, the maintainer's rulings.** Written because this arc drifted twice inside
one session, both times in the same direction: treating public datasets as a
corpus to consume rather than a specification to build from. If you are picking
this arc up, read this document before you read any code.

---

## The four rulings

1. **Public datasets are a REFERENCE, not a corpus.** GSM8K, MATH and AIME tell
   us what SHAPE real problems take. We write generators around those shapes.
   We do not train on the datasets as data.
2. **NL-heavy questions get their OWN curriculum, their own run, their own
   schedule.** They do not live in the stage path.
3. **We need real AND synthetic.** Real prose calibrates the surface. Generators
   supply the volume. Neither substitutes for the other.
4. **Band 85 is deprecated or migrated** into that new curriculum. It does not
   stay in the stage path.

---

## The two failure modes this replaces

Both were mine, this session. They are recorded because they are easy to make
again.

**Drift 1 — "import the datasets as training data."** Dies on arithmetic. Add
up every public source: GSM8K 7.5k, SVAMP ~1k, ASDiv ~2.3k, MAWPS ~2.4k,
MATH 12.5k. Under half is representable in an arithmetic IR, and structural
distinctness cuts it again. The whole import line tops out near 10k structures.
Our generators produce unlimited. **Imported data can never be the training
corpus.**

**Drift 2 — "then render NL over our own IR instead."** Closer, but it answers
the wrong half. It produces volume in a distribution we already write. The
reason band 85 was invented in the first place is that real prose is a
distribution we *cannot* write. Synthetic-only loses exactly the thing that
made the exercise worth doing.

**The ruling dissolves both.** Mine the datasets for shape. Generate the
volume. Keep the real prose as the calibration set. Neither drift survives
because the dataset is now a spec and the generator is now the corpus.

---

## Why "shape" is a real, machine-readable thing here

This is not a metaphor. `ir/split.py::dag_shape_key` already computes it:
relation topology plus operators, with names abstracted to `f0../r0..` and
literals to `#`. A shape looks like this:

```
r0:=(f0 × f1); r1:=(f2 × f3); r2:=(r0 + r1) | query=r2
```

That is "a of these at price p, b of those at price q, what is the total" — the
single most common real word-problem structure. It is already a generator
template: topology and operators fixed, values free, narrative frame free. That
is precisely the existing V2 generator architecture (`OperandShape`,
`ShapeMatrix`, `StageConfig`), so this extends what we have rather than
inventing beside it.

For MATH and AIME the unit is not a DAG but a problem **archetype** ("find n
satisfying a modular condition", "count under a constraint"). Those become
generator families too. That is also the honest justification for the proof IR:
those archetypes need casework and bounded-search nodes, not arithmetic chains.
The earlier "the proof IR lets us import AIME" framing was the weaker argument
and should not be repeated — AIME is 90 problems and MATH-500 is 500. Those are
**eval sets**, not seeds.

---

## The measurement that sizes the work

Run 2026-08-21. Script `scripts/audit_shape_coverage.py`, worklist
`Ai-notes/08-21-2026/NL-Curriculum-Phase/shape_worklist.json` (2,162 entries, ranked). Read-only.

### Both sides are PoC. Ours is worse.

| | rows | distinct DAG shapes | replication |
|---|---:|---:|---:|
| GSM8K v3 pool (base + counterfactuals + paraphrases) | 26,523 | **2,162** | 12.3× |
| our IR-native generator (`word_problems.py`, 9 families) | ~1.2M certified | **8** | ~150,000× |

> **Our generators cover 5 of GSM8K's 2,162 shapes. 0.2%.**
> By GSM8K base rows: 17 / 3,512 = **0.5%**.

Nine IR families and they emit **one shape each**. The distinct-shape count
saturated at 8 after 25,000 draws and did not move at 50,000. This is the same
disease as the GSM8K pool — rows mistaken for coverage — three orders of
magnitude further along.

### The gap is not in the hard cases, it is everywhere

| relation depth | GSM8K base rows uncovered |
|---|---|
| 1 | 4 / 5 (80%) |
| 2 | 1,213 / 1,227 (**99%**) |
| 3 | 1,124 / 1,126 (100%) |
| 4 | 669 / 669 (100%) |
| 5 | 337 / 337 (100%) |
| 6–9 | 148 / 148 (100%) |

Depth 2 is 99% uncovered. These are two-step arithmetic word problems.

### Head of the worklist

Ordered by GSM8K base-problem frequency. Every one of these is a GAP.

| base | depth | shape |
|---:|---:|---|
| 65 | 3 | `r0:=(f0 × f1); r1:=(f2 × f3); r2:=(r0 + r1)` |
| 52 | 2 | `r0:=(f0 + f1); r1:=(f2 − r0)` |
| 45 | 2 | `r0:=(f0 × f1); r1:=(r0 ÷ f2)` |
| 42 | 2 | `r0:=(f0 × f1); r1:=(r0 × f2)` |
| 42 | 2 | `r0:=(f0 − f1); r1:=(r0 ÷ f2)` |
| 35 | 2 | `r0:=(f0 × f1); r1:=(r0 − f2)` |
| 33 | 2 | `r0:=(f0 × f1); r1:=(f2 − r0)` |
| 27 | 4 | `r0:=(f0 × f1); r1:=(f2 × f3); r2:=(f4 × f5); r3:=((r0 + r1) + r2)` |
| 25 | 2 | `r0:=(f0 + f1); r1:=(r0 − f2)` |
| 22 | 2 | `r0:=(f0 + f1); r1:=(r0 ÷ f2)` |

Note the top 50 shapes carry 26% of GSM8K rows, so a small generator effort
buys a large share of the real distribution. This is a favourable curve, not a
2,162-item slog.

### Scope caveat, stated plainly

Only `word_problems.py::build_ir_problem` emits `IRRecord`s, so only it can be
diffed by `dag_shape_key`. Bands 12–84 emit `ReasoningStep` traces, not IR, and
are **not** counted as coverage above. Some of those bands certainly compute
shapes GSM8K also uses — but they do it behind a `key=value` question surface,
which is the surface this whole arc exists to escape. Counting them would
inflate the number without changing the problem.

---

## Band 85: migrate the data, deprecate the band

**Keep the 26,523 records.** They are the only real, human-written prose we have
paired with certified IR. Ruling 3 says we need real; this is the real half, and
it is the expensive half to reproduce. It is also the shape reference itself.

**Deprecate `generators/ir_bridge.py` as a stage generator.** It is file-backed
— it draws from a fixed pool instead of generating. That is architecturally
wrong for a curriculum stage wherever the stage lives, and it is exactly why the
band could never scale past 2,162 shapes.

Two things go wrong specifically because band 85 sits in the stage path, and
neither was intended:

- The 70-20-10 review mixer pulls GSM8K prose into reviews of arithmetic
  stages. Prose leaks backward across the whole schedule.
- Position 85 encodes "hardest, last." It is neither. It is orthogonal.

### The unwiring (all wiring, no logic)

| what | where |
|---|---|
| unchain the schedule fragment | `configs/runs/stage85_ir_bridge_bundled.yaml`, referenced by 4 `configs/curriculum/stage1_joint_then_full*.yaml` |
| revert the ceiling | `curriculum/stages.py` — 5 substage descriptors, `MAX_STAGE` 84 ← 85 |
| re-home the policy floor | `certification/policy.py`, band 85 → C1 |
| re-key the certification route | `certification/ir_trace.py` — **keep the logic, it is sound** |
| renumber out of `85.x` | the registry already holds non-numeric stage keys (`2c2`, `2c3`, `2c4` observed in the census), so the NL curriculum can take its own namespace |
| tests | three tests already derive their bound from `MAX_STAGE` and will follow; `tests/generators/test_ir_bridge.py` and `tests/certification/test_ir_trace_oracle.py` move with the code |

### Risk to clear BEFORE editing anything

Appending that fragment was resume-safe because it mutates only stage 1's member
list. **Un-appending mid-run is not automatically the same property**, and there
is a live run at step 11.4M with a resume tracker. Confirm `curriculum/stage`
in the live wandb run, and confirm band 85 was never consumed, before touching a
config the running process may re-read.

---

## What "own curriculum, own run, own schedule" means

Settled by ruling 2. The NL curriculum gets its own config tree and its own
checkpoint lineage. It is not a track inside the stage run and not an exclusion
flag on the existing schedule. Consequences worth writing down:

- No stage neighbours, so no review-mixer contamination in either direction.
- Its own graduation criteria. Stage-path criteria (`aime_accuracy`,
  consecutive perfect evals) are about a skill progression; this is a surface
  mapping and needs its own metric.
- Its own namespace, not `85.x`.
- **Teacher forcing is the regime the maintainer named.** The open question below records
  what still needs pinning down about the success metric.

---

## Open questions

1. **What is the NL curriculum's success metric?** Teacher forcing is the
   training regime. Whether we also gate on free-run `gen_em` for this
   curriculum is not settled. It matters: Phase A measured `gsm8k_ir` free-run
   `gen_em` at **0.01** against `wp_ir_views` at 0.99, and if the NL curriculum
   is a mapping task then 0.01 may be measuring the wrong thing.
2. **How do real and synthetic mix inside the new curriculum?** Ratio, ordering,
   and whether real prose is train or held out as calibration only.
3. **Does the shape census transfer to MATH/AIME?** Their unit is an archetype,
   not a DAG, and we have no archetype key. Building one is unscoped.
4. **How much of bands 12–84 already computes GSM8K shapes behind the
   `key=value` surface?** Not measurable with `dag_shape_key` today because
   those bands emit no IR. Would need an IR-emitting path per band.

---

## Provenance

| claim | source |
|---|---|
| 26,523 rows / 2,162 shapes / 12.3× replication | `scripts/audit_shape_coverage.py`, 2026-08-21 |
| 8 shapes ours, 5 covered, 0.2% / 0.5% | same, 50,000 draws, saturated at 25,000 |
| depth table, worklist head | same; full list `Ai-notes/08-21-2026/NL-Curriculum-Phase/shape_worklist.json` |
| public dataset sizes (~10k structure ceiling) | **from memory, not counted** |
| band 85 wiring points | files read 2026-08-21 |
| band 85 never consumed | **inferred from notes, NOT verified against the live run** |
