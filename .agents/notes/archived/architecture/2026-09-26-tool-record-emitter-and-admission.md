# Agent Note: tool-record emitter and admission

Status: archived

Archived 2026-10-06 (Spec 03 T-702). Superseded by [the tool program op compiler and admission](../../implemented/architecture/2026-09-29-tool-program-op-compiler.md), which holds the current decision for both halves: the program half became the op compiler (2026-09-30) and the admission half shipped and built the T-609 pool. The sections below are history; relative links in them point from the old `proposed/` folder.

Date: 2026-09-26. Author: Claude (ADM). Owner: the maintainer. Spec:
[Spec 02](../../../../docs/specs/02-track-b-curriculum-and-rl.md) §6.4-§6.6, §7.1,
work package **P-04** (compiler and variants, admission, shard rows). Style
contract: [traces/STYLE.md v2.2](../../../../docs/specs/02-track-b-curriculum-and-rl/traces/STYLE.md).
vlt thread `trace-design`.

Update 2026-09-30: the program half of this note (Python bodies from `bind:` templates) is now the op
compiler for migrated lanes: [the tool program op compiler](../../implemented/architecture/2026-09-29-tool-program-op-compiler.md).
The admission half below (draws, judges, rows, pool) is current.

## Problem

Every tool record in `docs/specs/02-track-b-curriculum-and-rl/traces/` is a
hand-rendered exemplar. Nothing turns a curriculum draw into an admitted tool
record. Each family agent wrote a throwaway compiler to produce bodies per
draw (`/tmp/claude-1000/phaseB/G1/g1spec.py`, `G4/compiler.py`,
`G5/compile.py`, `G6/build6.py`, `G8/gen_v2.py`, `G9/gen.py`). Those compilers
share one shape: for each lane, a Python function parses the question text,
binds its numbers to the parts of a program or statement, and prints the body.
They differ in everything else, they live in `/tmp`, and none of them is the
contract. The contract is the lane block (STYLE §8.4), and the lane block is
not enough to emit a body:

1. **Slot binding is missing.** A Python template writes `#1`, `#2` ("a
   numeric literal the question states"). The linter reads the slot by
   matching an existing body, so it never needs to know which question number
   is `#1`. An emitter goes the other way. In 8.3 the target gcd is the first
   number in "Accept or reject gcd 2 for ..." and the third in "Can gcd(...)
   be 3 ...", so the binding depends on the question template. Every scratch
   builder carries this knowledge as `if q.startswith(...)` branches.
2. **The Lean proof is missing.** A Lean lane block holds the signature
   templates, the uniqueness proof `u`, the verdict table, `refute:` and
   `witness:` lines. It does not hold the tactic lines of the record itself.
   The scratch compilers write them in code (`G4/compiler.py:body_crt`,
   `G5/compile.py:tf_body`).
3. **Answer typing is per record, not per lane.** `type:`, `read:` and `hole:`
   are record-header keys. The emitter needs them for every draw of the lane,
   to compare program output with the guess and to fill Lean holes.
4. **Admission predicates have no consumer.** STYLE §6.4: "The admission code
   that applies these predicates is not written yet."
5. **Shared parsing lives in `scripts/`.** `lanes.py` (template language,
   predicates), `canon_printer.py` (the vendored printer) and the typed
   comparator inside `lint_records.py` are what the emitter needs. `src/` must
   not import `scripts/`.

## Proposal

### Where the code lives

A new package `src/olympiad_data/tool_records/`:

| module | holds |
|---|---|
| `lane_spec.py` | the template language, question numbers, template keys, predicates, lane-block parsing. Production copy of `scripts/trace_design/lanes.py` |
| `canon_printer.py` | the vendored CPython 3.11 printer (STYLE §4.1). Copy of `scripts/trace_design/canon_printer.py` |
| `comparator.py` | the typed comparator (STYLE §7), the minus rule (§3), Lean hole reading. Moved out of `lint_records.py` |
| `family.py` | family-file reading: fenced blocks, record blocks, lane blocks, coverage rows, the phrase bank of STYLE §2.1 and the seed placement |
| `draw.py` | the training-path draw (registry → spinner → formatter) and the SmolLM2 token count |
| `binding.py` | slot binding: question atoms, operator references, inference over a fixed seed range, the binding lock |
| `emit.py` | the generic filler: lane block + binding + draw → body → record bytes |
| `pyexec.py` | the Python executor: warm zygote processes in an empty network namespace, one forked child per program |
| `lean_batch.py` | the batched Lean runner on the 3070, verdict per theorem |
| `admission.py` | the pipeline, reject codes, collision gate, manifest; the CLI |

Move of shared parsing, in two steps so no agent's work breaks mid-wave:

1. Now: `src/` holds identical copies. `tests/tool_records/test_shared_parity.py`
   fails when the code of `lane_spec.py` or `canon_printer.py` differs from its
   `scripts/` twin (AST compare, docstring excluded), and when the comparator
   reads any exemplar guess differently from `lint_records.py`.
2. After wave 2 closes: `scripts/trace_design/lanes.py` and `canon_printer.py`
   become one-line re-exports of the `src` modules, and `lint_records.py`
   imports `comparator` and `family` from `src`. The parity test is then
   deleted. `scripts/` may import `src/`; the reverse is banned.

### One generic filler, with two lane-block additions

Rejected alternative (a) below is "one emitter per family". The proposal is
the opposite: the lane block is the only per-lane source, and one filler emits
every record from it. For that the lane block needs three additions (STYLE
proposals P-A, P-B, P-C at the end of this note). Until STYLE adopts them, the
emitter reads the same information from two interim sources, both marked for
deletion when the lane block carries it:

- the binding lock `configs/tool_channels/bindings.lock.json`, written by
  `python -m olympiad_data.tool_records.admission bind` (below);
- lane-level `type:` / `read:`, read from the lane's exemplar records (the
  emitter refuses a lane whose exemplars disagree).

### Slot binding

A **binding** maps each template slot to a position in the question:
`#k` → `qN` (the N-th question number) or `qN.i` (the i-th part of a comma
group, `(119,120,169)`), `@k` → `oN` (the N-th operator glyph inside the
question's `$...$` spans, mapped by the STYLE §4.3 glyph table), plus the
index of the `====` alternative. The binding is a function of the **binding
key** = (substage, lane block, `lane_spec.template_key` of the unspun
question template, the integer/decimal shape of each question number). The key
is readable from the question alone, so the body stays a function of the
question (the pretraining contract).

The binding is inferred once and frozen:

- Candidates: every alternative, every injective map of slots to atoms, every
  operator reference. Each candidate program runs under a 0.5 s limit during
  inference (a right binding of bands 2-8 runs in milliseconds; wrong ones
  such as `x ** 683` would otherwise hold a worker for 10 s). Filled bodies that fail the static rules (canonical
  print, grounding: every question number except `wording:` reaches the body)
  are dropped.
- A candidate survives only if its program, run in the executor, prints the
  DSL answer under the typed comparator **on every draw of the key** in the
  binding seed range (default 1-2000).
- One surviving body per draw: bound. Several survivors that print the same
  value on every draw and differ only by a slot permutation, with at least 8
  draws: the question-order tie-break of STYLE §4.3 ("operands keep the
  question's order"). Anything else: the key is **unbound**, and admission
  rejects its draws with `unbound_template`.

Why the population, not the single draw: a yes/no lane has a 1-in-2 chance
that a wrong binding prints the right label on one draw (the 8.1 "modulo m,
target t" template, where swapping `t` and `m` is a different question). A
per-draw solver would then pick different programs for one question template.
Over all draws of the key, a wrong binding dies.

The lock records, per key: the binding, the draw count, the lane-block digest
and the generator module digest. A lane-block edit or a generator edit makes
the entry stale, and admission rejects with `stale_binding` until `bind` is
re-run and its diff reviewed. The lock is derived data; P-A moves the reviewed
content into the lane block, after which the lock is a cache the linter checks.

A Lean lane cannot be bound by execution. Its binding (the slot map and the
question surface, STYLE §5.3) comes from its exemplars: the linter's own matcher reads the slots of each exemplar
signature, and each slot text is located in the exemplar's question. A key
with no exemplar is unbound. The kernel check at admission (t, and `u` for a
value record) rejects a wrong binding: a statement about other numbers does
not prove with the hole computed for these numbers.

### Admission pipeline (Spec §6.5, amended)

Per draw (stage, lane, seed), in order, each step either passes or rejects
with one code:

1. Draw through the training path (registry, EVERY generator of the substage
   at every seed, `WordSpinner(seed)`, `ProblemFormatter`; see "Every
   generator of a stage" below), difficulty from config. Code `draw_error`
   (the reject row names the generator; its lane is `?`).
2. Lane lookup: a lane block for (stage, problem_type), coverage status
   `record`, tool allowed in the band (STYLE §6.1). Codes `no_lane_block` (no
   coverage row declares the lane, or a `record` row has no block: a coverage
   hole), `status_none` (a `none` lane, which has no block), `status_beside`,
   `tool_not_allowed`.
3. Predicates: `exclude:` then `degenerate:` (STYLE §6.4). Codes
   `template_excluded`, `degenerate_instance`.
4. Binding by key. Codes `unbound_template`, `stale_binding`.
5. Fill and static checks: canonical print equals the fill, grounding. Codes
   `fill_error`, `not_canonical`, `ungrounded`, `ambiguous_hyphen` (L08).
6. Phrase and position by seed (STYLE §2.1); guess = DSL answer with U+2212.
7. Run once. Python: the executor, then the typed comparator against the
   guess. Codes `exec_error`, `exec_timeout`, `output_unreadable`,
   `guess_unreadable`, `answer_mismatch`. Lean: `t` and, for a value record,
   `u`, batched; code `lean_rejected` with the first error. A run that did not
   run (host down, cap) is never a rejection: the job fails (STYLE §11).
8. Token count (SmolLM2 + tool tokens). Over 512 is a flag, never a rejection
   (STYLE §9).
9. Collision gate over the admitted set: one visible question, one byte
   string. Code `collision` (both sides rejected, the job reports it).
10. Manifest: accept and reject counts per stage, lane and code; the lock and
    lane-block digests; the executor and Lean environment digests.

### Caching and determinism

- Record bytes are a pure function of (stage, seed, the family file's lane
  block, the lock entry, the STYLE phrase bank, the generator code). Nothing
  reads time, worker identity or run order. `tests/tool_records` replays a
  slice twice and requires byte-identical output.
- Execution results are cached by (environment digest, body), as the linter
  does. A Lean result that did not run is never cached.
- Each row carries `compiler_version` = sha256 of (emitter version, lane-block
  text, lock entry), so a changed contract is visible per row.

### Python execution

`pyexec.py` starts N zygotes, each `sys.executable -I` under `unshare -rn`
(an empty network namespace; `bwrap` is the fallback, and with neither the
digest records `network_isolation: none`), `PYTHONHASHSEED=0`, cwd a private
temp dir. A zygote imports `math`, `fractions`, `itertools` and `sympy` once,
then forks one child per program. The child sets `RLIMIT_AS` (2 GiB) and
`RLIMIT_CPU`, runs the body with `exec` in a fresh `__main__` namespace
(so a missing import is still a `NameError`), and returns stdout, stderr and
the last traceback line. The parent kills the child at 10 s. Spec §5.2 says
"never a fork, so no CUDA context is inherited": the zygote is itself a
spawned interpreter that never imports torch, so the reason for the rule
holds. The fork only removes the 0.3-0.6 s sympy import per program.

### Lean batching

`lean_batch.py` writes one file per batch: `import Mathlib`, then each record
body without its import line inside `namespace R<i> ... end R<i>` (an `open`
line stays scoped to its namespace), with `u` beside `t`, then
`#print axioms R<i>.t` and `R<i>.u`. The verdict of each theorem is read from
its own line range (the linter's `decl_ranges` rule). One import floor
(3.2-3.9 s on the 3070) is paid per batch, not per body. A theorem whose range
has an error is re-run alone once, so a batch artefact (an error that bleeds
into the next namespace) can never reject a good record. Jobs go through the
3070's `lean_check.sh` slots, at most 2 at once.

### How the trainer consumes it

Admission writes, per substage, `admitted/<stage>.jsonl`: one row per record
with `record` (the bytes from the first question byte to EOS), `channel:
"tool"`, `tool`, `stage`, `lane`, `seed`, `phrase_id`, `phrase_suffix`,
`program_digest`, `compiler_version`, `environment_digest`, `tokens`,
`over_512`, and `rejects.jsonl` and `manifest.json` beside it. The shard
builder (P-04, not built here) loads the admitted pool of a stage and, inside
the current-focus slice, draws `tool_variant_fraction` of its rows from the
pool. A tool row is tokenized as is (no formatter pass) and its `channel`
selects the answer weight (Spec §7.2). The pool is built before shard
building, offline, on bounded CPU.

### What the RL and eval path reuses

The same executor runs model-written Python bodies. The same comparator scores
guess against output. The same Lean batch runner returns per-theorem
verdicts. Spec §5.5 rule 5 (statement form) is `lane_spec.match_template` of
the model's signature against the lane's template with the model's hole. Eval
prompts are the admitted rows' question prefixes. The reject codes of steps
5-7 are the parse and execution failure codes of Spec §3.4 and §8.1.

## Alternatives considered

- **(a) One emitter per family (port the scratch builders into `src/`).**
  Works today for anything, including computed Lean witnesses and ambiguous
  comma triples. Rejected: it creates a second contract per lane in code, and
  the lane block, which the linter enforces, stops being the source. The G1
  builders already hold ~40 `q.startswith(...)` branches for five files; the
  13 families would be several thousand lines of question parsing that the
  linter never sees.
- **(b) The IR compiler of Spec §6.3.** The right long-term source of slot
  values: a binding reference can later point at an IR field (`#1=ir.modulus`)
  instead of a question position, which removes question parsing. Rejected as
  the first step because it waits on P-05 (migrating about 600 generators to
  emit IR), and it does not remove the need for body templates: the IR says
  what the values are, not what the program looks like.
- **(c) Bind each draw by itself (search per draw).** No lock, no key. Rejected:
  on binary-label lanes a wrong binding prints the right label half the time,
  so one question template would get different programs on different draws.
- **(d) Lean proofs found per instance by tactic search** (`omega`, then
  `decide +kernel`, then `norm_num`). Rejected: STYLE §5.5 requires one proof
  text per lane, and a proof chosen by the instance is a hidden choice.
- **(e) One fresh interpreter per program** (Spec §5.2 as written). Kept as
  the reference semantics; rejected for throughput (see the measurement).
- **(f) One Lean file per body** (`lean_check.sh` as is). Rejected for
  throughput: the import floor dominates (see the measurement).

For the draw set (GEN, 2026-09-27; the decision is under "Every generator of
a stage" below):

- **(g) Seed modulo the generator count** (seed s draws generator `s % k`).
  Keeps one draw per (stage, seed), so no key changes. Rejected: generator 0
  keeps only one seed in k, so every existing record, exemplar and admitted
  row at another seed would name a different generator's draw (LANE-MOVED),
  and each generator gets 400/k coverage draws instead of 400.
- **(h) A seeded uniform choice per seed, like the shard builder's
  `rng.choice`.** Looks like training. Rejected: the shard builder's choice
  comes from the epoch RNG, not from the sample seed, so no per-seed choice
  reproduces it; it moves a random subset of generator 0's seeds (the same
  breakage as (g)) and gives each generator an unequal, random share.
- **(i) A disjoint seed range per generator** (generator j at
  `j * 10**6 + 1 ..`). Keeps (stage, seed) unique and generator 0 stable.
  Rejected: the seed then encodes the registry position, so inserting or
  reordering a registered generator changes what every later generator's
  seeds mean; the coverage-seed convention (`1..n` for L71, L92,
  `--coverage-seeds`) and the phrase and hold-out rules that read the seed
  would all need a per-generator range.

## Acceptance criteria

1. The Python slice: every `record` lane of bands 2-8 emits admitted records
   for seeds 1-400, and every sampler exemplar in the band 2-8 family files
   whose seed is admitted is byte-identical to the emitted record.
2. Every reject is counted with a code; a manifest names the counts per lane.
3. One Lean lane (16.9 `compatible_pair`) emits kernel-checked records with
   `u`, in batches, and matches its exemplars byte for byte.
4. `pytest tests/tool_records` passes, and each test fails when the code it
   covers is broken (a wrong binding, a wrong answer, a missing import, a
   network call, a timeout, a Lean error).
5. Two runs of the slice give byte-identical output.

## Risks

- **Binding coverage.** A binding key first seen after the binding seed range
  rejects as `unbound_template`. The manifest counts them; the measurement
  below reports the held-out rate.
- **Question text parsing is still question text parsing.** Comma groups are
  ambiguous (REVIEW-1 M-5); the key includes the number shape, but a key whose
  draws read commas two ways cannot bind. The IR path (b) is the fix.
- **The interim sources drift.** Until P-A/P-B/P-C land, the lock and the
  exemplar-derived types are outside the lane block. The `stale_binding` check
  and the refusal on disagreeing exemplars are the guard.
- **Difficulty.** The slice draws at difficulty 1.0, like the linter. The shard
  builder may draw at another difficulty; admission must use the builder's.
- **Zygote semantics.** A module preloaded in the zygote is already in
  `sys.modules`; a program that imports it is not slower, and a program that
  does not import it still fails. A program that mutates module state affects
  only its own forked child.

## Measured (the first slice, 2026-09-26)

Code: `src/olympiad_data/tool_records/`, tests `tests/tool_records/`, lock
`configs/tool_channels/bindings.lock.json`, interim Lean proofs
`configs/tool_channels/interim_lean_proofs.json`. Family files as they stood
during wave 2 (W2A and W2C were editing bands 6, 8 and 16; the lock and the
byte match are against the files at the time of the run).

**Binding** (`admission bind --bands 2-16 --seeds 1-2000`, 614 s): 786 keys.
Bands 2-8 (Python) and 16.9: 341 bound (166 unique survivor, 163 exemplar,
12 question-order tie-break) and 25 unbound. The unbound Python keys hold 81
of 77,304 draws (0.1%): rare keys (1-7 draws) of 6.5.2/6.5.4 `ax² − c = 0`
and of 8.7's comma triples, where several programs print the answer on every
draw and no exemplar or tie-break decides. Bands 9-15 Lean keys: bound only
where an exemplar exists; most have none (not in the slice).

**Python admission, bands 2-8, seeds 1-400** (every `record` lane, 64 lanes):
18,400 draws, **15,444 admitted**; rejects `status_beside` 1,980,
`template_excluded` 411, `degenerate_instance` 400, `no_lane_block` 149
(8.3 `consecutive_gcd`, status `none`), `unbound_template` 16. Zero
`answer_mismatch`, `exec_error` or `collision`. **225 of 225 sampler exemplars
in the band 2-8 files are byte-identical** to the emitted records. No record
over 512 tokens.

**Held out, seeds 2001-4000** (not used to bind): 92,000 draws, 77,080
admitted, 0 `answer_mismatch`, `unbound_template` 124 (0.16% of the
emittable draws).

**Python executor.** 14,263 distinct bodies ran in 23.7 s on 2 zygotes
(1.7 ms per body; seeds 2001-4000: 66,321 bodies in 111.5 s). A fresh
`python -I` costs 141 ms for a sympy body and 13 ms for a `Fraction` body on
the same machine, so the zygote is 8-80 times faster per body.

**Lean, 16.9** (the whole template group: `compatible_pair` value records,
`incompatible_pair` verdict records; `same_modulus_conflict` is `beside`),
seeds 1-400: 196 admitted (170 value, 26 verdict), `unbound_template` 87 (the
"Use the shared-gcd CRT gate" question template has no exemplar, 442 of 2,000
draws), `template_excluded` 43, `status_beside` 74. Every admitted record
passed `t`, and `u` + `r1` (value) or `rv` (verdict). 5 of 5 exemplars
byte-identical. A wrong residue (`17 mod 30`), a wrong modulus (`16 mod 60`)
and the wrong label (`no solution`) on the seed-7 question all fail `t`.

**Lean batching** (3070, 174 distinct records, each `t` + `u` + `r1`/`rv`):

| records per file | Lean wall per file | per record |
|---:|---:|---:|
| 1 | 3.4-3.9 s (8 runs) | 3.6 s |
| 40 | 5.6-9.0 s | 0.22 s |
| 174 | 25.1 s | 0.14 s |

Corpus cost, as a formula with these numbers: `R` distinct Lean records at
`k` s kernel time each cost about `R·(k + 3.6/B)` s of slot time with batch
size `B`. For T-CRT-like lanes (`k` ≈ 0.12 s): 1,000,000 records cost about
1,000 h unbatched and about 35 h at `B` = 170, on one slot. Lanes with
`decide +kernel` over large finite sets, `nlinarith` or geometry have larger
`k` (the STYLE §5.5 budget allows up to 10 s), so their share must be
measured per lane; the batch removes only the import floor. With the 3070's
4 slots shared by every agent, admission uses 2.

**Tests.** `TOOLREC_LEAN=1 pytest tests/tool_records`: 39 passed (without
the variable the 2 Lean-host tests skip). Mutation checks made during the build: binding on the first draw only
fails `test_binding_follows_meaning_not_question_order`; a zygote that leaks
`math` into the body's namespace fails `test_no_prelude_missing_import_fails`.

## Wave 3: STYLE v2.2 lane blocks (2026-09-26)

STYLE v2.2 adopted P-A (`bind:`), P-B (`proof:` with computed slots
`{= expr}`), P-C (lane-level `type:`/`read:`/`hole-type:`) and P-D (derived
`open`). The lane block is now the only per-lane source. What changed in code:

- **One fill, shared with the linter.** `lane_spec.fill_record_body` (owned by
  the STYLE owner, S22) selects the bind line, fills the Python or Lean body
  and derives the holes from the guess. `emit.py` only adds the static checks
  and the record bytes. The side theorems (`u`, `rK`, `rv…`, the witness `w`)
  come from `lane_spec.check_theorems`, which the linter also calls. The
  interim sources are deleted from the admission path: admission reads no
  lock and no interim proof file. `binding.py` and `lean_proofs.py` stay as
  drafting tools that print candidate `bind:` and `proof:` lines; admission
  never reads their output.
- **Witness theorems.** `witness:` lines (STYLE §5.3) are emitted and
  kernel-checked as `w`; the `witness_unsupported` reject is gone. A missing
  witness for a lane whose hypotheses need one is `no_witness`.
- **Pattern outcomes.** A verdict label with `$k` captures is a valued
  outcome (record kind `value`).
- **The training draw is one function.** `datasets/sample_draw.py::draw_sample`
  is what `ShardManager` (both shard paths) and `tool_records/draw.py` call:
  `generate(difficulty, stage digit limits, _rng=Random(s))`, then
  `spin_problem_deterministic(seed=s+0x5A17)`. Before this, the emitter spun
  with `spin_problem`, and 91 of 100 seeds of 2.3 and 3.3 had a question the
  DSL channel never shows (REVIEW-2 M-3).
- **Lean reruns.** A body that fails in a batch is re-run once in a batch of
  the failures in reverse order, then alone when at most 8 fail again. A
  reject needs a failure in every run. `lean_ms` counts every run.

### Trainer consumption (Spec 02 §7.1.3)

- Keys under `curriculum.post_stage1` in
  `configs/curriculum/stage1_joint_then_full.yaml`: `tool_variant_fraction`
  (default `0.0`, off), `tool_pool_dir` (default `null`, the admission
  `--out` directory), `tool_variant_missing_stage` (`error` or `report`).
- Off, nothing changes: no RNG draw, record key, batch field or state key
  (golden digests in `tests/datasets/test_tool_variants.py`).
- On, `CurriculumSampler.draw_records` replaces `floor(f*n)` current-slice
  positions per member stage with rows of that stage's admitted pool
  (`datasets/tool_variants.py`), with row choice on its own RNG. The dynamic
  token-budget batcher packs them like any record.
- Tool rows get answer weight 1.0 (`TOOL_ANSWER_WEIGHT`), not the DSL
  upweight.
- **Tokenizer gap.** Neither StarCoder2 nor SmolLM2 has `<|tool|>` or
  `<|/tool|>`. The trainer raises at startup when tool variants are on and
  the tokens are missing. Spec 02 P-01 must add them and resize the embedding
  before the option can be used.

### REVIEW-2 findings owned by the emitter

| finding | fix | test that fails without the fix |
|---|---|---|
| M-3 spin path | `datasets/sample_draw.py`, one draw for shards and emitter | `tests/datasets/test_sample_draw.py` (old spin fails 2.3, 3.3) |
| M-1 multi-signature value lanes | `bind: ... surface=i` selects the signature | `test_admission_gates.py::test_value_lane_with_two_signature_surfaces_emits_each` |
| M-2 lock coverage | the lock is gone; every draw must match a `bind:` line or it rejects `fill_error` | `test_binding_emit.py` |
| M-4 generator digest | digest of the draws of seeds 1-32, per stage in the manifest | `test_generator_digest_follows_a_helper_module_change` |
| M-12 cross-stage collision | the gate keys on the question across all stages | `test_collision_gate_rejects_every_side_across_stages` |
| M-13 surviving mutations | one test per gate: predicates, stderr, Lean warnings, minus rule | `test_admission_gates.py`, 7 of 7 mutations killed |
| m-5 `u` never exercised | a statement `t` accepts and `u` rejects, on the 3070 | `test_u_rejects_a_statement_that_t_accepts` |
| B-1 `beside` lanes | coverage status other than `record` rejects `status_<status>` before fill | `gate()` |
| B-1 predicates read `a` | `compile_predicate` bans `a`; `build_context` compiles every `record` lane's predicates and names each bad one before the run | job stops at start (32.11 span_membership lanes on 2026-09-27) |
| B-2 hole types | `ht`/`htrv…` theorems (lane_spec); a failed one rejects `hole_type_failed` | `test_check_theorems.py` |
| M-6 pyexec sandbox | bwrap: new user/mount/pid/net/ipc namespaces, read-only host view, private tmpfs, rlimits, process-group kill, seeded RNGs; admission refuses the `unshare -rn` fallback unless `--allow-partial-sandbox` | `test_pyexec.py` (24 tests) |
| M-7 comparator | strict int/rational numerals; `seval` bounded by size (`MAX_POW_BITS`, `MAX_SYMBOLIC_EXPONENT`, `MAX_ROOT_INDEX`, `MAX_TEXT`); every read error is a reject; unused `read:` captures refused (B-4) | `test_comparator.py`, 114 passed; 11 huge-power tests fail without the bound |
| Lean `maxErrors` (found by the trial) | Lean exits after 100 errors, and the items after that got no axioms line and were rejected: a not-run counted as a verdict (21 band-66 records). `-DmaxErrors=0`; an item with no error of its own and no axioms output is re-run, and raises `LeanNotRun` if it is silent alone | `test_lean_batch.py::test_more_than_100_errors_still_judge_every_item`, `test_item_lean_never_reached_is_not_a_verdict` |
| Lean error attribution (found by the trial) | an error on a theorem's header line was charged to the theorem before it, so `t` failures showed as `exclusivity_failed` | `test_error_on_a_theorem_header_names_that_theorem` |
| Lean verdict cache | salted with `lean_batch.RUNNER_VERSION` | by inspection only |
| Python label outcomes | `fill_python` returns the outcome the guess selects (S22); a Python record is always `kind: value` | `test_python_label_outcome_is_a_value_record_typed_as_a_label` |

### Measured, wave 3 (2026-09-27)

Full admission over every family file (STYLE v2.2), bands 2-71, seeds 1-400, difficulty 1.0, Python and Lean:
`admission admit --bands 2-71 --seeds 1-400 --tools python,lean --workers 2 --lean-jobs 2`. Output
`/tmp/claude-1000/emt/full/` (manifest, rejects, admitted pool). Wall 3,713 s, of which Lean 3,647 s.
S22 had not announced the family files FINAL, and the files of bands 24-27 (W-PM) and 65-66 (W-OPT) were
still being edited. Their rows are provisional.

| band | draws | admitted | answer_mismatch | beside | excluded+degenerate | no lane | other rejects | exemplars match/total | over 512 | Lean slot s |
|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|
| 2 | 4000 | 3814 | 0 | 0 | 186 | 0 | 0 | 25/25 | 0 | 0.0 |
| 3 | 2000 | 1984 | 0 | 0 | 16 | 0 | 0 | 29/29 | 0 | 0.0 |
| 4 | 7600 | 7402 | 0 | 0 | 198 | 0 | 0 | 60/60 | 0 | 0.0 |
| 6 | 2000 | 800 | 0 | 1200 | 0 | 0 | 0 | 26/26 | 0 | 0.0 |
| 8 | 4400 | 3060 | 0 | 780 | 411 | 149 | 0 | 107/107 | 0 | 0.0 |
| 9 | 6000 | 5084 | 0 | 681 | 0 | 235 | 0 | 139/139 | 602 | 1334.7 |
| 10 | 2400 | 2400 | 0 | 0 | 0 | 0 | 0 | 13/13 | 0 | 708.4 |
| 11 | 2000 | 2000 | 0 | 0 | 0 | 0 | 0 | 17/17 | 400 | 961.7 |
| 13 | 3200 | 2138 | 0 | 0 | 1062 | 0 | 0 | 60/60 | 0 | 183.2 |
| 15 | 4000 | 2984 | 0 | 131 | 873 | 0 | lean_rejected 12 | 91/91 | 233 | 353.4 |
| 16 | 6000 | 4476 | 0 | 1184 | 240 | 100 | 0 | 62/62 | 0 | 358.1 |
| 23 | 5600 | 3615 | 0 | 1581 | 110 | 294 | 0 | 75/75 | 0 | 225.8 |
| 24 | 8000 | 5190 | 0 | 800 | 1788 | 0 | hole_type_failed 84, lean_rejected 138 | 45/51 | 0 | 351.6 |
| 25 | 6800 | 5764 | 0 | 400 | 636 | 0 | 0 | 41/41 | 0 | 236.2 |
| 26 | 6000 | 2493 | 0 | 2000 | 1102 | 0 | unbound_template 405 | 25/25 | 0 | 190.2 |
| 27 | 4400 | 3934 | 0 | 232 | 114 | 120 | 0 | 42/42 | 0 | 559.1 |
| 32 | 5200 | 4039 | 0 | 400 | 735 | 0 | lean_rejected 26 | 91/91 | 0 | 571.9 |
| 65 | 2400 | 1835 | 0 | 191 | 177 | 197 | 0 | 32/42 | 0 | 218.0 |
| 66 | 2400 | 1617 | 0 | 303 | 171 | 309 | 0 | 15/44 | 208 | 305.5 |
| 71 | 7200 | 3988 | 0 | 3200 | 0 | 0 | uniqueness_failed 12 | 76/76 | 800 | 548.1 |
| all | 91600 | 68617 | 0 | | | | | 1071/1116 | 2243 | 7106 |

- **answer_mismatch: 0** over 91,600 draws. **collisions: 0.** fill_error: 0.
- Exemplar byte match: 1,071 of 1,116. The 39 mismatches are all in 65-66: the lane `proof:` lines changed and
  the exemplars were not yet re-rendered. The 6 rejected exemplars are 24.15 (`hole_type_failed`).
- Lean slot time: 7,106 s over 771 batches of up to 40 bodies. The batches checked 30,577 distinct bodies
  (0.23 s of slot time per body), with 186 reruns.
- Over 512 tokens (a flag, never a reject): 2,243, in bands 9, 11, 15, 66 and 71.
- Every non-routine reject is a family-file defect that the kernel caught. None of them is an emitter bug:
  15.8 `tree_colorings` (12): the bind line puts vertices where colors go on the "Count the proper
  k-colorings of a tree on n vertices" template, so `t` states `2 * (2 - 1) ^ (6 - 1) = 30`, which is false.
  32.13 `span_membership_verdict` (26) and 71.13 (12): the one lane proof leaves "No goals" on some
  instances. 24.10 (138), 24.15 `ht` (84), 26.1/26.7 unbound questions (405): W-PM files, still being edited.

### Every generator of a stage (GEN, 2026-09-27)

**Problem.** Training draws each shard sample from `rng.choice(GeneratorRegistry.for_stage(stage))`
(`datasets/shard_manager.py` `_generate_shard`; `curriculum/mixer.py` the same), so a stage trains on every
generator it registers. The tool path drew only `names[0]`: `draw.Drawer.generator`, the linter's `Sampler`,
`sample_stage.py`, `dump_lanes.py`, `sibling_gates.py`. 31 substages register more than one generator (2.14,
3.2, 6.2.1-6.2.5, 6.3.1-6.3.8, 6.9.1-6.9.4, 6.10.1-6.10.6, 6.11.2-6.11.4, 6.12.1-6.12.3): 60 extra generators
and 220 (stage, lane) pairs that no tool record, admission run or lint rule had ever drawn. Several family
files state the opposite ("the training path draws the first; the second is never drawn", `mixed.md` 2.14,
and the `algebra-advanced-*.md` notes); those notes are wrong and belong to the lane wave that covers the new
lanes. Under `--stages`, admission also dropped any draw whose lane had no block, so a `no_lane_block`
count could never be nonzero in the lane leaves' runs.

**Decision.** Every tool-path draw site draws every generator. Generator j of stage s at seed n is
`sample_draw.draw_sample(generator_j, stage=s, sample_seed=n)`, over the same seed range for every j; j is
the position in `for_stage` order (`sample_draw.stage_generator_names`), and generator 0 keeps the old
draws. A draw is keyed (stage, lane, seed): the generators of one stage draw disjoint lanes, and
`sample_draw.check_draw_keys` raises `DrawKeyCollision` when two draw one lane at one seed (the drawer's
`draws_at`, the linter's `draws`, admission per seed, `dump_lanes`). Everything that keyed by (stage, seed)
now keys by the lane too: admission outcomes and the exemplar report (`outcome_index`), the linter's
predicate hits (`admitted[(st, lane, seed)]`), the L53 answer sets, L66's per-lane half floor, L92's
largest-record ties, L16's duplicate key, the record-to-draw lookup (L11, `make_record`, `requestion`,
`recanon`, `lane_bootstrap`: `Sampler.draw(stage, seed, lane)` / `Drawer.draw_lane`). `gate()` answers
`status_none` for a declared `none` lane before `no_lane_block`, and `--stages` keeps every draw of a
selected stage (only `--lanes` drops draws). The manifest lists `stage_generators` for multi-generator
stages; reject rows name their generator. STYLE §6.5 holds the rule.

**Consequences (measured 2026-09-27).**

- Stability: `/tmp/claude-1000/b26/GEN_stability.py` compares the old drawer (HEAD 592f5fc
  `draw.py`) with the new one on all 1,294 registered substages (1,263 single-, 31 multi-generator) at
  seeds 1-50: generator 0's draw, drawn alone and interleaved with the other generators, equals the old
  draw on all 64,700 (stage, seed) pairs (DIFF 0), and every single-generator stage draws exactly the old
  draw. A drawer mutated to draw the last generator as generator 0 gives DIFF 3,100.
- Reach: admission over the 31 stages, seeds 1-400, every band 2-6 family file: 36,400 draws =
  (2 stages x 2 + 29 stages x 3 generators) x 400; all 24,000 draws of the 60 extra generators reject
  `no_lane_block`, no generator-0 draw does; generator 0's 10,681 admitted rows equal the lane leaves'
  rows in every field except three stamps: `environment_digest` (the executor path of the worktree), and
  `contract` and `compiler_version` (the leaf runs predate STYLE v2.3). Its 1,719 rejects equal theirs.
- Lint: a full lint of the same corpus fails on 220 more rules than the main tree's linter, all L71
  "live lane has no coverage row", one for each (stage, lane) pair of the new generators.
- Cost: admission and lint draw k times as many instances on a k-generator stage (the 31-stage
  admission ran in 82 s wall).
- Not changed: a substage's L77 unit is still (module of generator 0, band); `stages_for_module` selects by
  generator 0. A stage has one coverage block, and it covers the lanes of every generator.
- The pool's held-out split stays by seed: every generator's row at a held-out seed is held out.
- `check_leaf.py` (the orchestrator's bands 2-6 gate) counts only `admitted`, `status_beside`,
  `template_excluded`, `degenerate_instance` as clean; under the new `--stages` semantics a leaf with
  `none` lanes also reports `status_none`, which the checker must count as clean.

### Final admission (orchestrator, 2026-09-27, after S22 FINAL)

`admission admit --bands 2-71 --seeds 1-400 --tools python,lean --workers 2 --lean-jobs 2`, STYLE v2.2,
difficulty 1.0: 91,600 draws, 69,282 admitted, answer_mismatch 0, collisions 0, exemplars 1,119/1,119 match,
2,162 admitted records over 512 tokens. Other codes: status_beside 13,083, template_excluded 6,407,
degenerate_instance 1,412, no_lane_block 1,404, uniqueness_failed 12 (all 71.13). The interim files
`configs/tool_channels/bindings.lock.json` and `interim_lean_proofs.json` are deleted (no code read them).

### Open items

- 71.13 (band-71-siblings.md): `u` uses `by simp; positivity`, and `simp` closes the goal when #1 = 1, so
  12 of 400 draws are rejected as uniqueness_failed. The fix (`by rw [Pi.zero_apply, abs_zero]; positivity`,
  400/400 on a scratch copy) waits for the maintainer.
- 13 lanes fail L66 (a predicate rejects more than half the draws; REVIEW-2 M-14) until the maintainer rules:
  15.2 regular_graph_edges, 16.15, 24.1, 24.2, 24.3, 24.8, 24.15, 25.12, 25.14, 26.2, 26.3, 26.5, 32.8.
- The trainer tokenizer has no `<|tool|>`/`<|/tool|>` (Spec 02 P-01). `tool_variant_fraction` stays 0.0,
  and a nonzero value raises at startup.
- The Lean verdict cache key has a runner version string, which must be bumped by hand.
- Difficulty is fixed at 1.0. The shard builder's difficulty schedule is not applied.
- `tests/training/test_hydra_stage1_runtime.py::test_composed_run_covers_every_real_stage_exactly_once_after_stage1`
  fails (1,079 of 1,246 stages): the sibling stages are registered but their schedule fragments are not wired
  (SIB agents). Not caused by this package.

## STYLE v2.4 (C0, 2026-09-29): program variants, dual tool, API manifest

Source: the maintainer's rulings of 2026-09-29 (R-A non-unique Python programs, R-B
three shapes per useful call, R-C number theory and counting in Python) and
the orchestrator's contract C0 (K1-K5). STYLE §8.4.3, §6.1, §4.2 and §13 v2.4
hold the rules; this section records how the emitter and admission carry them.

**The draw key is the one source of every per-draw pick.**
`lane_spec.DrawKey(stage, lane, seed, dual)` hashes `stage|lane|seed` with
sha256. A bind line with a variant list (`alt=1|2|3`, `BindLine.alts`) emits
variant `hash % k`; a dual lane's tool is `hash % 2` over `[lean, python]`.
`fill_record_body(lane, q, guess, key)` needs the key when the selected line
lists variants and raises `no_draw_key` without one; `fill_variants` returns
every variant for the linter. `emit.emit` takes the key; admission builds it
from the draw (`admission.draw_key`). `compiler_version` adds the picked
template index only when a variant list is used, and the row gets
`variant` (1-based) only then, so a lane without a list writes the same row.

**Dual lanes.** `family.Family` keys blocks and coverage rows by tool
(`blocks`, `coverage_rows`: (stage, lane) -> {tool: ...}); `Family.lanes` and
`Family.coverage` are views of the single-tool lanes, so code written before
v2.4 finds no block for a dual lane instead of one of the two. A second block
or row of a lane is a `FamilyError` outside bands 15, 16, 20, 23. The gate
picks the block by the key, then applies that tool's coverage status, the
band rule, and the run's `--tools` (a new reject, `tool_not_in_run`, for any
block whose tool the run does not admit). Every reject row carries `tool`,
admitted rows of a dual lane carry `dual: true`, and `per_lane` counts a dual
lane per tool. `exemplar_report` names an exemplar whose tool the key did not
pick as `tool_not_picked`.

**L94 at admission.** `emit.emit` rejects a Python body that uses a module name
or member the manifest does not keep (`api_not_kept`, `api_surface.l94_problems`,
cached per body).

Alternatives considered (C0):

- Variant index `hash % k` in a dual lane too (the contract's formula). Rejected:
  Python-picked draws all have an odd hash, so with k = 2 every Python draw of
  a dual lane would emit the second variant (measured over seeds 1-199 of a
  16.12 fixture lane). A dual lane uses `(hash // 2) % k`; a lane that is not
  dual keeps `hash % k` exactly. Recorded as a DEVIATION in the C0 report.
- Dual = two blocks whose coverage status is `record` (a Python block that is
  still `beside` would then not take half the draws). Rejected: the status
  lives in coverage rows that may sit in another family file, and
  `make_record.py` and the linter must compute the same pick from the blocks
  alone. Dual is structural: two blocks. A `beside` Python block of a dual lane
  rejects its half as `status_beside`, which the manifest shows.
- `Family.lanes` keeps (stage, lane) -> Lane and returns the Lean block of a dual
  lane. Rejected: a silent choice of one of two contracts, which `load_family`
  has refused since v2.
- L83 requires the variant the key picks. Not built: the contract says a record
  equals the fill of any variant. Consequence: an exemplar equal to a variant
  the key does not pick at its seed matches the lint and shows as an admission
  exemplar `mismatch`. `make_record.py` always renders the picked variant.

Measured (2026-09-29, C0, flock, 2 workers):

- Admission of bands 2-6, seeds 1-400, before and after the change: see the C0
  report and `/tmp/claude-1000/api/c0/identity.txt` (records byte-identical;
  the `contract` and `compiler_version` stamps change with the STYLE and
  emitter version by design).
- Full lint of all 77 family files after the change: `SUMMARY PASS`, 2,274
  admissible records (python 1,414, lean 860), 329 beside, 46 controls,
  violations 0, coverage stats unchanged from the baseline (python_draws
  111,477, python_programs 91,554, lean_probes 2,835).
- `pytest tests/tool_records tests/datasets/test_sample_draw.py`: 317 passed,
  5 skipped (the 3070 Lean tests). The four new test files: 41 passed. Ten
  hand mutations of the new code (variant pick, tool pick, dual variant rule,
  L84 every variant, L83 any variant, L94 unknown name, shape numerals, coverage
  exit status, `tool_not_in_run`, emitter L94) each fail at least one test.
- A 16.12 fixture dual lane, `--tools python`, seeds 1-40: every admitted row is
  Python, `dual: true`, at a seed whose key picks Python; every other draw of
  the lane rejects `tool_not_in_run` with tool `lean`.

Not built or not measured: no family file uses a variant list or a dual lane
yet, so no admission has emitted either on real family data; the Lean half of
a dual lane was not kernel-checked (the fixture run admits Python only).

## STYLE proposals

Written for the STYLE owner; not applied (wave 2 agents own STYLE and the
family files). Each one moves an interim source into the lane block.

**P-A. `bind:` lines (slot binding).** A lane block may carry
`bind: [<predicate> =>] <slot>=<ref> ...`, repeatable, first match wins; a line
without a predicate is the default. `<predicate>` is the §6.4 predicate
language over `q`, `a`, `n`. `<ref>` is `qN` (the N-th question number, no
sign), `sN` (with its unary minus), `qN.i` (the i-th part of a comma group),
`oN` (the N-th operator glyph inside `$...$`, transcribed by the §4.3 table),
and `alt=i` selects the `====` alternative (Python) or `surface=i` the
question surface (Lean). Example, 8.3 `target_gcd_check`:
`bind: #1=q2 #2=q3 #3=q4 #4=q5 #5=q1` and
`bind: search('^Can', q) => #1=q1 #2=q2 #3=q4 #4=q5 #5=q3`. New lint rule:
every exemplar of the lane equals its fill under its `bind:` line; every draw
of the coverage seeds matches a `bind:` line. A `--draft` option of
`admission bind` (not built) would print the lines from the lock. Reason: the question-to-slot map is the
one fact every scratch compiler held in code and no contract held; with it in
the block, the lock becomes a cache the linter checks.

**P-B. `proof:` lines (the record's own proof, Lean).** `proof: <outcome> =>
<tactic>`, repeatable like `refute:` (a repeated key adds lines; spaces after
`=> ` indent beyond the base 2), `<outcome>` is `(value)` or a verdict label,
and `<outcome>#i` names surface i when the proof differs by surface
(`no solution#2 => intro n`). Slots `#k`, `#(k)`, `?k`, `@k` are filled as in
`refute:`. New lint rule: every exemplar's tactic lines equal the lane's
`proof:` lines at its outcome and surface (this also makes §5.5's "one proof
text per lane" mechanical, today [review]). 16.9 in this syntax:
`proof: (value) => constructor <;> omega`,
`proof: no solution#1 => intro x`, `proof: no solution#1 => exact iff_false_intro (by omega)`,
`proof: no solution#2 => intro n`, `proof: no solution#2 => exact iff_false_intro (by omega)`.
Proof constants that are neither question numbers nor holes (Pell witnesses,
`Nat.sqrt` bounds in `G5/compile.py`) need a computed slot; proposal
`{= <expr>}` over `#k`/`?k` with the §6.4 closed evaluator plus `+ - * // %
**`. Not built in the slice.

**P-C. Lane-level `type:` and `read:`.** Move `type:` and `read:` from the
record header to the lane block (one `type:` per outcome in a `value verdict`
block: `type: (value) => record`, `read: (value) => $0 mod $1 => ($0, $1)`,
`type: no solution => label`), and define the holes of a value record as the
components of the read value in order (`?1` = `$0`, `?2` = `$1`), so the
record's `hole:` header is derived, not written. Today the emitter reads type
and read from the lane's exemplars and refuses a lane whose exemplars
disagree.

**P-D. The `open` line is derived.** §5.1 already makes it a function of the
body's notation; the emitter computes it from the §5.1 table. No lane key is
needed; L43/L48 stay as checks.

## What this slice does not do

- The shard builder does not read the admitted pool yet (P-04 shard rows and
  the channel-aware weighter are not built).
- Lean holes are integers only (`hole_type_unsupported` otherwise); the
  non-vacuity `witness:` theorem is not built (`witness_unsupported`).
- Lean keys without an exemplar are unbound (16.9's third question template).
- Difficulty is fixed at 1.0 like the linter; the shard builder's difficulty
  schedule is not applied.
- Token counts: the emitted `tokens` equal the `tokens:` header of all 230
  matched exemplars (225 Python, 5 Lean); no other check of the tokenizer.
- The `uniqueness_failed` and `exclusivity_failed` codes exist, but no
  admitted draw produced one, and the negative controls above fail at `t`
  first; a lane whose `u` fails at some instance was not exercised.
