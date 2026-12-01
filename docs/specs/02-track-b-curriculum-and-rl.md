# Spec 02: tool channels on a SmolLM2 base

Status: specified, implementation not started. Confirmed design with the maintainer on 2026-09-25 (grill session, vlt thread `trackb-trace-shape`). Update 2026-10-06: the tool channel was built under Spec 03, which amends this spec (note below).

Owner: the maintainer. Author: Claude. Base commit for measured facts: `cca4a14` on `feature/new`.

Revision: this document replaces the 2026-09-05 version of Spec 02 ("Track B, executable curriculum and RL on a Qwen3 base", last at `cca4a14`). The file path is kept so existing links resolve. §1.3 lists every 2026-09-05 ruling and its fate. Read the old version with `git show cca4a14:docs/specs/02-track-b-curriculum-and-rl.md`.

Companion documents: [Spec 01, code cleanup](01-code-cleanup.md) is complete. [The V2 specification](../v2/README.md) is the seed-track contract and still governs the DSL channel.
Decision record: [tool-channel trace shape note](../../.agents/notes/proposed/architecture/2026-09-25-tool-channel-trace-shape.md).

**Amended by [Spec 03, the tool program compiler](03-tool-program-compiler.md) (2026-09-29 to 2026-10-06; this note added 2026-10-06, Spec 03 T-701).** The tool channel's record shape, its compiler and its work packages P-04/P-05 now live in Spec 03. The 2026-09-25 text below is kept as history; each amended section carries a note that names its replacement. In short:

| Spec 02 | Amended by | What holds now |
|---|---|---|
| §3.2 tool-record grammar, C-06 | Spec 03 §3.1 (maintainer ruling 2026-09-29; built in Spec 03 T-201 to T-209) | The trained record is the question, one `<tool_call>` in the Qwen3-Coder XML-parameter form, the `<tool_response>` and EOS. No `<|tool|>`, no `<|A|>`, no `\boxed{}`. The response is the model's guess of the tool's real output and is the answer target. Admission still stores the §3.2 tag form beside it ([traces/STYLE.md](02-track-b-curriculum-and-rl/traces/STYLE.md) §2) |
| §3.3 Lean record | Spec 03 R-1 (maintainer 2026-09-30) | The response is the kernel's real output, empty on success; the answer weight sits on the value in the statement |
| §6.3 IR extension and the compiler; B-08, B-09 | Spec 03 §3.2-§3.7 (alternative C of its §6; alternative A, finishing this §6.3, was rejected) | The op compiler over a question transcriber writes every program and Lean statement; no generator emits IR for it. STYLE §8.5 is the lane contract |
| §6.4 phrase bank; C-04 | Spec 03 R-10 (maintainer 2026-09-30) and T-012 (2026-10-05) | No phrase: the question is the draw's question. A dual lane's question ends with `Use Python.` or `Use Lean.` |
| §6.5 admission steps 2-3 (IR required, IR/DSL cross-check) | Spec 03 §3.2, §3.8 | Admission reads lane blocks (op lanes or the escape hatch) and checks the program's stdout against the DSL answer (STYLE L85) |
| §7.2 tool answer weight 1.0; C-08 | Spec 03 R-7 (maintainer 2026-09-30) | The `<tool_response>` content weighs `answer_weight` |
| §10 P-04, P-05 | Spec 03 tasks Phases 2-7 | The op table, the migration of every band, and the rebuilt pool (`data/tool_pool/spec03_b2-84`, T-609) |
| B-07 one canonical program per setup | maintainer ruling 2026-09-29 (root CLAUDE.md, STYLE §0 R-A) | A Python program may be non-unique; the draw key picks one variant per draw |

---

## 0. Reading guide

| Section | Owns |
|---|---|
| 1 | Purpose, what changed, rulings ledger |
| 2 | Base model, tokenizer, special tokens, identity gate |
| 3 | Channels and record shapes |
| 4 | Which band gets which tool |
| 5 | Execution: what runs where, the Python environment, the Lean pool, verifier policy |
| 6 | Data: the typed IR, one compiler to Python and Lean, variant emission, admission |
| 7 | Training: curriculum integration, weights, token budget |
| 8 | Evaluation and metrics |
| 9 | RL |
| 10 | Work packages and order |
| 11 | Risks and open rulings |
| A | Worked examples |
| B | Measured facts this spec binds to |

Terms. An **instance** is one frozen draw of a generator: its values and its typed IR record. A **channel** is the form a record's response takes: `dsl` (the canonical colon-DSL trace of the seed curriculum) or a **tool channel** (`python` or `lean`). A **variant** is a record built from an instance in one channel. A **tool block** is the model-written span `<|tool|>name ... <|/tool|>`. A **guess** is the model-written value inside `<|A|>...<|/A|>` in a tool record. A **phrase class** is a set of instruction phrasings that all select the same channel.

---

## 1. Purpose and scope

### 1.1 Purpose

Teach one small model both kinds of mathematical competence the deployed model needs:

1. **Math in the weights**, through the existing DSL curriculum, unchanged: high-SNR traces, answer upweighting, the grokking graduation gate.
2. **Math through tools**: writing a Python program or a Lean proof for the same problem, and predicting the value the tool will produce.

The deployed model always has Python. That does not remove the need for (1). Number sense, estimation and the ability to see that a tool result is wrong all come from (1). The tool channels ride on it.

### 1.2 What changed on 2026-09-25, and why

The 2026-09-05 version made every computation an executed Python cell in one mixed trace on a Qwen3 base. Two problems with that design surfaced in the grill:

1. **It dropped prediction.** A trace where Python computes every value teaches translating a question into code. It never teaches knowing the value. The model learns Python spelling, not math.
2. **Its answer was a copy target.** The layout was cell, observation, `\boxed{answer}`, with the 5x weight on the boxed value. The boxed value repeats the observation printed just above it. By this project's own leak rules, a weighted copy target teaches copying.

A single trace with a scratch derivation, then a prediction, then execution fixes both, but it breaks the 512-token budget. The design here keeps the traces apart: the DSL record carries the math, separate tool-channel variants of the same instance carry the tool skill, and the tool record ends with the model's own guess of the tool's result.

The Qwen3 base is replaced by SmolLM2-135M. Qwen3-0.6B is too large to iterate on.

### 1.3 Rulings ledger

Binding. Changing one requires the maintainer.

**2026-09-25 rulings (this revision):**

| ID | Ruling |
|---|---|
| C-01 | Base model: `HuggingFaceTB/SmolLM2-135M`. Its tokenizer is used as is and resized for the tokens we add. |
| C-02 | The DSL curriculum and its traces stay as they are. DSL records keep the answer upweight and the graduation gate. |
| C-03 | Tool skill enters as **variant questions** of the same instance, in nearly every stage. One trace never mixes the DSL derivation and a tool block. |
| C-04 | Instruction phrasing for tool variants varies widely. Each phrase class maps to exactly one channel. "Solve programmatically" means Python. **Withdrawn** by Spec 03 R-10 (maintainer 2026-09-30): no phrase; a dual lane's question names its tool (T-012). |
| C-05 | No code in questions. The model writes code; it never reads code it did not write. (Rejects the CodeI/O direction of predicting a given program's output.) |
| C-06 | Tool record shape: `<|tool|>name`, raw body, `<|/tool|>`, then `<|A|>guess<|/A|>`, then EOS. There is no EOS before `<|A|>`. **Replaced** for the trained record by Spec 03 §3.1 (maintainer 2026-09-29); kept as the stored form (traces/STYLE.md §2). |
| C-07 | One generic tool envelope. The first line names the tool. The body is raw source, never a JSON-escaped string. |
| C-08 | Tool records get no upweight. **Overturned** by Spec 03 R-7 (maintainer 2026-09-30): the `<tool_response>` content gets `answer_weight`. |
| C-09 | Pretraining executes nothing. Evaluation executes tool bodies. RL executes. |
| C-10 | Python only in bands 0-8. Lean replaces Python in bands 9-30. From band 31 up, a Lean-statability probe decides for each generator (§4). |
| C-11 | A Lean record states the computed value in its theorem. The model must predict the value to write the statement. |
| C-12 | DSL records stay within 512 tokens. The limit is a VRAM budget, not a property of the model. Tool records are never rejected or truncated for length: one over 512 tokens is admitted and reported with its count (maintainer ruling 2026-09-26; `traces/STYLE.md` §9). |
| C-13 | Tool channels get logged execution and prediction accuracy that do not gate graduation. The DSL gate is unchanged. |
| C-14 | Resize the embedding for new tokens. |
| C-15 | Halting uses the EOS trick. Evaluation stops on `<|/A|>` or EOS and reads the last answer span. |

**Fate of the 2026-09-05 rulings:**

| ID | 2026-09-05 ruling | Fate |
|---|---|---|
| B-01 | Track A finished; no new Track A engineering | **Overturned.** The DSL curriculum is the core of this design (C-02). |
| B-02 | Qwen for everything | **Overturned** by C-01. |
| B-03 | Special tokens on reserved rows, no resize | **Overturned** by C-14. SmolLM2 has no free rows (§2.2). |
| B-04 | No step tokens, no envelopes, `\boxed{}` answers | **Overturned.** DSL records keep `<|S|>`, step tokens and `<|A|>`. Tool records use `<|A|>`. |
| B-05 | One Python environment; Lean through glue inside it | **Overturned** by C-07. Lean is its own tool. |
| B-06 | The scratchpad is prose, ReAct style | **Overturned.** DSL records use the DSL; tool records have no prose. |
| B-07 | One canonical program per setup (R01) | **Kept.** Amended 2026-09-29 (the maintainer): a Python program may be non-unique (STYLE §0 R-A). |
| B-08 | Only IR-emitting generators take part | **Kept** for the tool channels. The DSL channel keeps every generator. **Overturned** by Spec 03: the op compiler reads the question, so no generator needs IR. |
| B-09 | One compiler from the typed IR; no per-generator renderers | **Kept.** The compiler now targets Python and Lean (§6.3). **Replaced** by Spec 03: one op compiler over a question transcriber, still no per-generator renderers. |
| B-10 | Prose only from ~200 formatting templates | **Withdrawn.** No channel carries free prose. |
| B-11 | More natural language in questions; datasets are a shape reference | **Kept.** C-04 is how it applies to tool variants. |
| B-12 | Lean data from generator proofs plus Alchemy mutation; no raw Mathlib corpus | **Kept.** Alchemy data is a later lesson, not part of the first work packages. |
| B-13 | 4,096-token records, 8,192-token episodes | **Overturned** by C-12. |
| B-14 | Answer weight 5x on the boxed content | **Overturned** by C-02 and C-08. (Note 2026-10-06: C-08 is itself overturned by Spec 03 R-7, and a tool record has no boxed content; B-14 stays overturned.) |
| B-15 | RL credits every model-authored token with the terminal reward | **Kept.** |
| B-16 | vLLM serves rollouts | **Kept**, not re-examined at 135M (§11). |
| B-17 | Lean workers run locally with rollouts and training | **Kept**, with the UPS constraint of §5.4. |
| B-18 | Language and code retention are gates | **Kept.** The suite needs a 135M-appropriate choice (§11, O-4). |
| B-19 | Two pilots in parallel | **Replaced** by the pilot of §10. |
| B-20 | Two specs in docs | **Kept.** |
| B-21 | Readiness uses K=8 and [0.2, 0.8] | **Kept** for RL entry (§9.4). |

### 1.4 What this spec shares with docs/v2

The DSL channel is governed by docs/v2 as written: D01 functional target generation, D02 identity keys, D04 rendering, D05 deterministic failures, D07 source and split integrity, the pretraining contract in the project `CLAUDE.md`, and the trace-quality gates in `tests/generators/`. This spec adds channels next to it. It does not edit the DSL contract.

---

## 2. Base model and tokenizer

### 2.1 Model

`HuggingFaceTB/SmolLM2-135M`, base, not instruct. Measured from `config.json` on 2026-09-25: hidden 576, 30 layers, `tie_word_embeddings: true`, `max_position_embeddings: 8192`, `vocab_size: 49152`. Llama architecture, loadable through `transformers.AutoModelForCausalLM`.

The instruct variant's chat template has no tool-call format (measured: the template string contains no `tool`). There is no inherited tool protocol to match, which leaves C-07 free.

### 2.2 Tokenizer

SmolLM2's tokenizer has 49,152 defined ids and 49,152 embedding rows. **There are no free rows**, so every added token needs a resize (C-14).

Measured against StarCoder2, the current tokenizer: both have 49,152 entries and the **same pre-tokenizer**, which splits digits one per token. On four probe strings (`48217 + 9386 = 57603`, `C:011010`, `assert s == 57603`, and a `lean(...)` call) both tokenizers produced identical splits. The vocabularies differ: 49,150 of 49,152 token-to-id assignments differ, and the merge tables differ (48,900 vs 48,872 merges). Consequences:

1. Digit-level DSL traces keep their token shape. Carry notation costs the same.
2. Token counts for non-digit text will differ slightly. The 512-token gate must be re-run under the new tokenizer before any stage is trusted (§7.3).
3. The MORPH compact vocabulary map (`vocab/`) belongs to the MORPH seed. SmolLM2 uses its full vocabulary. The map is not rebuilt.

Code that names the tokenizer: `train_olympiad.py:1104` takes it as a CLI argument with StarCoder2 as the default. Other defaults that name `bigcode/starcoder2-15b` are listed in §B.2. Each becomes a config value. None stays a literal.

### 2.3 Special tokens

The formatter's 17 tokens (`core/formatter.py:382-398`: `<|S|>`, `<|/S|>`, `<|A|>`, `<|/A|>`, pad, eos, mask, `<|0|>`-`<|9|>`) plus two new ones:

| Token | Author | Role |
|---|---|---|
| `<\|tool\|>` | model | opens a tool block; the rest of its line names the tool |
| `<\|/tool\|>` | model | closes a tool block |

Where SmolLM2 already defines an equivalent control token (its `<|endoftext|>` for EOS), the formatter maps to the base's token rather than adding a duplicate. The final list and every assigned id are written to the run manifest, never hardcoded.

Observation tokens (`<|obs|>`, `<|/obs|>`) are not added now. They arrive with the RL repair loop (§9.5), which is the first place a model reads tool output.

### 2.4 Identity gate

1. Freeze a source manifest: model id, revision hash, `config.json` digest, tokenizer digest, safetensors digests.
2. Add the tokens. Resize the embedding. Record every new id.
3. Initialize the new rows to the mean of the existing rows. The head is tied, so these rows are output rows too. On a fixed 256-prompt probe, measure the probability mass the new tokens receive at every position. Pass: mean ≤ 1e-3 and max ≤ 1e-2. If either fails, scale the new rows toward zero until it passes, and record the scale.
4. Compare logits before and after on the probe. The logits of existing tokens must be bit-identical. The probability shift must come only from the softmax renormalization over the new rows.
5. Save the step-zero artifact with the manifest.

Gate: G-01.

---

## 3. Channels and record shapes

### 3.1 DSL record

Unchanged. The formatter's structured format (`core/formatter.py:1-40`):

```
<question>
<|S|>
<|0|> ...
<|1|> ...
<|/S|>
<|A|>
<answer>
<|/A|><eos>
```

### 3.2 Tool record

> **Replaced 2026-09-29 by [Spec 03](03-tool-program-compiler.md) §3.1 (maintainer ruling; built in Spec 03 T-201 to T-209; this note 2026-10-06, T-701).** Reason: the guess after `<|/tool|>` had no tool output to read, so the model learned a value with no link to the program, and the `\boxed{}`/`<|A|>` envelope is not the notation SmolLM2 or the open tool-use data use. The trained record is now:
>
> ```
> <question>
> <tool_call>
> <function=python>
> <parameter=code>
> <program>
> </parameter>
> </function>
> </tool_call>
> <tool_response>
> <stdout, final newline removed>
> </tool_response><|endoftext|>
> ```
>
> The response is the model's guess of the tool's real output and carries the answer weight (Spec 03 R-7). Rule 1 below is withdrawn (Spec 03 R-10: no phrase; choosing the channel is RL's job; a dual lane's question names its tool, T-012). Rule 2 is amended: a Python program may be non-unique (maintainer 2026-09-29). Rule 4 is replaced: the record holds the response, which admission computes by running the body (`admission.judge_response`). The grammar below is the 2026-09-25 text, kept as history. Admission still writes it as the stored form of every row ([traces/STYLE.md](02-track-b-curriculum-and-rl/traces/STYLE.md) §2), and the pool renders the trained form from the stored fields (`RecordFormat.render_tool`).

```
<question, ending with an instruction from a tool phrase class>
<|tool|>python
<raw program>
<|/tool|>
<|A|><guess><|/A|><eos>
```

Grammar:

```
tool_record := question "\n" tool_block+ answer EOS
tool_block  := "<|tool|>" tool_name "\n" body "\n" "<|/tool|>" "\n"
tool_name   := "python" | "lean"
answer      := "<|A|>" answer_text "<|/A|>"
body        := raw source text; contains none of the special tokens
```

Rules:

1. The question fixes the channel (C-04). A tool record's tool name is a function of its phrase class.
2. The body is the canonical program or proof for the instance (B-07). Byte for byte, it is what an evaluator executes.
3. The body is raw. No JSON wrapping, no string escaping (C-07).
4. The guess is written **after** the block and **without** seeing any tool output. In pretraining no tool output exists in the record (C-09). The guess is the model's prediction of the block's result.
5. The first release emits exactly one tool block per record. The grammar allows more for later lessons that need Python and Lean together (§11, O-2).
6. No step tokens and no `<|S|>` appear in a tool record. The DSL and tool channels never share a trace (C-03).

### 3.3 Lean record

> **Amended 2026-09-30 by Spec 03 R-1 (this note 2026-10-06, T-701).** A Lean record has the §3.1 shape of Spec 03. Its `<tool_response>` is the kernel's real output for the body, empty on success; the answer weight sits on the value inside the statement (`core.record_format.lean_answer_marks`). There is no `<|A|>` span, so the copy this section describes is gone. The header rule below was replaced earlier by traces/STYLE.md §5.1 (the body starts with `import Mathlib`).

A Lean record is a tool record whose block states the answer:

```
<question: ... Prove it in Lean.>
<|tool|>lean
theorem t : Nat.gcd 84 36 = 12 := by norm_num
<|/tool|>
<|A|>12<|/A|><eos>
```

The value inside the statement is the model's prediction (C-11). The `<|A|>` span repeats it, so answer extraction works the same way in every channel. That repetition is a copy inside the record. It is harmless because tool records carry no upweight (C-08), and the prediction that matters, the value in the statement, comes first.

The header (`import Mathlib`, `open ...`, §5.3) is never written by the model. The pool prepends it.

### 3.4 Halting and answer extraction

> **Amended by Spec 03 (this note 2026-10-06, T-701).** The answer of a tool record is the content of the last `<tool_response>…</tool_response>` (`core.record_format.last_response_span`, Spec 03 T-203), not an `<|A|>` span. The scorer is `training/tool_eval.py` (T-207, T-211); its parse-fail keys are `tool/parse_fail/<code>` with the codes `channel_mismatch`, `no_answer`, `malformed_call`, `wrong_tool`, `special_in_body` (T-212). Since R-10 no phrase selects a tool, so `wrong_tool` compares against the record's tool. The text below is the 2026-09-25 design.

Evaluation and RL generate with stop tokens `[<|/A|>, EOS]`. The generation holds everything the scorer needs when either one fires: the tool block and the guess. There is no stop in the middle of a record, because nothing runs until generation ends (C-15).

The answer is the text of the **last** `<|A|>...<|/A|>` span. CodeI/O does the same with the last complete JSON object (§B.4).

Parse failures (each scored as a failure, never skipped):

| Code | Condition |
|---|---|
| `no_answer` | no closed `<|A|>` span |
| `channel_mismatch` | a tool question produced no tool block, or a DSL question produced one |
| `wrong_tool` | the tool name differs from the one the phrase class selects |
| `special_in_body` | a special token inside a tool body |

Training records always end with EOS after `<|/A|>`. The model has to learn where a record ends, or it runs on into the next packed record in free generation.

---

## 4. Which band gets which tool

### 4.1 The measured answer shape of the curriculum

A band map (2026-09-25, 906 draws, 3 per substage at difficulty 1.0 through the real generator registry, zero generation failures; vlt thread `trackb-trace-shape`) found:

- Bands 0-7 are pure computation. They have no proof-state lines.
- Proof-state trace lines (`given:`, `goal:`, `case`, ...) appear in nearly every band from 9 up, except bands 63-70 (optimization). The detector matched the substring `case`, so this column may overcount.
- **No band has mostly verdict answers.** The proof bands 24-27 print computed values and labels. For example, band 24 gave 3 numeric, 36 expression and 0 verdict answers.

So the curriculum asks for a value almost everywhere. A Lean record therefore states that value (C-11). It does not answer `QED`.

### 4.2 Assignment

| Bands | Tool channel |
|---|---|
| 0-8 | `python` |
| 9-30 | `lean` replaces `python` |
| 31-84 | `lean` for a generator that passes the probe (§4.3), otherwise `python` |
| 57 (retired), 85 (file-backed) | none |

### 4.3 The Lean-statability probe

For each IR-emitting generator in bands 9-84: compile 20 instances to Lean records (§6.3), submit each body to the pool, and count how many return `ok` under the full verifier policy (§5.5).

- **Bands 31-84:** 20/20 means `lean`. Anything less means `python`.
- **Bands 9-30:** C-10 fixes Lean there. A generator that fails the probe gets **no** tool variant, and it is listed in the probe report. Giving it Python instead would change C-10, which is the maintainer's call.

The probe report is a committed artifact: generator, band, pass count, the first error for each failure. It is the first real workload of the Lean pool.

---

## 5. Execution

### 5.1 What runs where (C-09)

| Phase | Python | Lean | Why |
|---|---|---|---|
| Pretraining | never | never | The generator knows every value. A record needs no run. |
| Admission (offline data test) | once per compiled program | once per compiled proof | Catches compiler bugs, so a record never pairs code with a value that code does not produce. It runs in a batch job, not in training. |
| Evaluation | tool bodies | tool bodies | The program is the answer. It can only be graded by running it. |
| RL | every rollout | every rollout | Rollout code is new. |

### 5.2 Python environment

One spawned interpreter per record under evaluation (`sys.executable`, never a fork, so no CUDA context is inherited). It uses length-prefixed JSON framing and respawns on death, following `traces/tools/z3_isolated.py`, generalized to a pool.

Prelude, executed once per interpreter, invisible in the record, part of the environment digest:

```python
import math, itertools, functools, collections
from fractions import Fraction
import sympy
from sympy import symbols, Rational, sqrt, factorial, gcd, lcm, Integer, expand, factor, simplify, solve, Eq
```

Changing the prelude is a dataset version bump.

| Setting | Value |
|---|---|
| `PYTHONHASHSEED` | 0 |
| Network | none, enforced by an empty network namespace (`unshare -n` or `bwrap --unshare-net`). Removing `socket` from the namespace is not a control. If the host cannot provide a namespace, the environment digest records `network_isolation: none`: admission and evaluation may run, RL may not. |
| Filesystem | read-only except a per-interpreter temp dir |
| Timeout | 10 s per body |
| Memory | 2 GiB, `RLIMIT_AS` |
| Output | stdout captured; the result compared is the last printed line (§6.3) |
| Exceptions | the last traceback line, `ExceptionType: message`, no file paths |

### 5.3 Lean environment

A Lake project under `lean/` in the repo with `lean-toolchain = leanprover/lean4:v4.31.0` and Mathlib at the revision built in `<lean-workspace>/lean/.lake`. The pinned header:

```lean
import Mathlib
open Nat Int Real
```

Header, Mathlib revision, toolchain hash and REPL tag form the **environment digest**, recorded in every record and every RL episode.

### 5.4 Lean worker pool

leanprover-community `repl`, tag `v4.31.0`, driven through LeanInteract. Pantograph is not used: it has no release for v4.31.0 (§B.4).

| Setting | Value |
|---|---|
| Workers | `min(8, cores/2)` REPL processes, each with Mathlib imported once and reused |
| Header/body split | the header loads once per worker; each request submits only the body |
| Cache | LRU keyed by `(environment_digest, body_bytes)`; hits flagged in telemetry |
| Timeout | 20 s per request, then kill and respawn |
| Memory | 4 GiB per worker |
| Throughput floor | 3 uncached verifies per second aggregate on 8 workers; goal 10 |
| Placement | Lean is CPU-heavy. With the 5090 near full load, heavy CPU use trips the UPS. Pin the workers to a bounded core set when the GPU is loaded, or run the pool on the 3070 server. |

The pool returns, per request: `ok`, `error: <messages>` (positions stripped), `goals: <state>` (for `sorry` or unsolved goals), `rejected: <reason>`, or `TimeoutError`. It also returns a structured **verdict record**: `(statement_digest_after_elaboration, verdict, axioms, environment_digest)`. Scoring reads the verdict record, never the message text.

### 5.5 Verifier policy

`ok` requires all of:

1. Zero errors and zero `sorry` warnings.
2. No goals remain.
3. `#print axioms` lists only `propext`, `Classical.choice`, `Quot.sound`. Anything else is `rejected: axiom <name>`.
4. No dependency on `Lean.ofReduceBool` in the elaborated term (`native_decide` and its aliases). The check is on the term, not the source text.
5. **Statement form.** Each Lean record has a canonical statement template with one value hole (C-11). The pool elaborates the template filled with the model's value and the model's statement, and checks that their types are definitionally equal. A body that proves a different statement is `rejected: statement mismatch`. With the form fixed, a kernel `ok` proves that the model's value is correct.
6. The body adds no `axiom`, `opaque` or `unsafe` declaration, no import, and no change to a trust option (`debug.skipKernelTC`, `maxHeartbeats` above the pool ceiling). The check diffs the REPL environment before and after the body. A source-text scan runs first, as a cheap filter only.

In RL, `rejected` is a rejected action and never a positive signal.

---

## 6. Data

### 6.1 Contract

`instance = generator.draw(seed)`, `dsl_record = render_dsl(instance)`, `program = compile(instance.ir, tool)`, `tool_record = render_tool(question_variant(instance, phrase_class), program, answer(instance))`. After the draw, nothing reads RNG, time or worker identity. Two records with identical visible question tokens have identical response bytes. This is D01, applied per channel.

### 6.2 The typed IR today, and the gap

Measured 2026-09-05 (Spec 02 first version, §6.2.1) and not re-measured here: `src/olympiad_data/ir/` holds `IRRecord(problem_id, natural_question, facts, relations, query, proof_steps, answer)`. Values are `Fraction`. Relations are expressions over `+ − × ÷ % ^` and `gcd`, `lcm`, `min`, `max`, `abs`, `floor`, `ceil`. `execute_record` runs them fail-closed. Eight validators gate a record. **Only the nine word-problem families in `generators/word_problems.py` emit IR.** The ~600 stage generators emit `ReasoningStep` tuples. Only 19 of 129 generator files set a `cert_payload`.

So a tool variant exists today for 9 families. **The generator migration to IR is the dominant cost of this spec**, and it is counted in the work packages (§10, P-05), not hidden.

### 6.3 IR extension and the compiler

> **Replaced by [Spec 03](03-tool-program-compiler.md) (this note 2026-10-06, T-701).** Spec 03 §6 rejected finishing this section (its alternative A): only 9 families emit IR, and every other generator would need an IR emitter, an edit of old generators (R1). The compiler is now the op compiler over a question transcriber (Spec 03 §3.2-§3.7; `src/olympiad_data/tool_records/ops/`): a lane names an op over the question's own spans and numbers, and the op table writes the program (Python) or the statement and proof (Lean). The lane contract is traces/STYLE.md §8.5. The parity test of each table entry survives as the op's `parity` and `reference` (`tests/tool_records/ops/test_parity.py`). The text below is the 2026-09-25 design, kept as history.

IR version `olympiad.ir.2`, additive, carried over from the first version of this spec:

| Addition | Definition |
|---|---|
| `Fact.value: Fraction \| SymExpr` | `SymExpr` is the canonical string form of a `symbolic/` expression, re-canonicalized on construction. |
| `Relation.kind` | `arith` (existing grammar), `sym` (a named `symbolic/` operation), `pred` (a boolean check) |
| `IRRecord.answer_type` | `int`, `rational`, `tuple`, `set`, `expr` |
| `IRRecord.lean_template` | optional: a Lean statement with one value hole and a canonical proof body, for Lean-channel generators |

The first version's `kind=lean` relation and the `lean()` glue are withdrawn. Lean is a compile target, not a relation.

`compile(record, tool) -> str` is one pure function with two back ends (B-09):

**Python.** Every relation becomes an assignment in listed order: `target = <expression>`. `÷` between integer-typed operands compiles to `Fraction(a, b)`, `×` to `*`, `^` to `**`, and functions map to `math.gcd`, `math.lcm`, `min`, `max`, `abs`, `math.floor`, `math.ceil`. A `sym` relation compiles through a fixed table to a `sympy` call. Each table entry carries a parity test: on `compiler.sym_parity_samples` seeded inputs (initially 1,000), `symbolic/` and `sympy` must agree. An operation without a passing test cannot be compiled, and that blocks its generator. The last line is `print(<query>)`. Names come from the IR, which takes them from the question. There is no renaming to `v1`, `v2`.

A one-relation instance compiles to one line. `Find 48,217 + 9,386` becomes `print(48217 + 9386)`, not an assignment followed by a print. The rule: a relation used only by the final print is inlined into it.

**Lean.** The generator's `lean_template` is filled with the instance's answer value and emitted as `theorem t : <statement> := by <proof>`. The canonical proof body is fixed per template. For bands 9-30 the templates come from the generator migration. From band 31 up they come from the same migration, and the probe (§4.3) decides whether they are used.

Determinism: output depends only on the record and the tool name. G-02 replays it.

### 6.4 Variant questions

> **Withdrawn 2026-09-30 by Spec 03 R-10 (this note 2026-10-06, T-701).** the maintainer: "remove 'in python/lean' from the prompts, just give the questions." A tool record's question is the draw's question, byte for byte; the phrase bank was never shipped as `configs/tool_channels/phrases.yaml` (STYLE v2.0-v2.7 held a bank in the style file, retired in v2.8). Exception (T-012, maintainer 2026-10-05): a dual lane's question ends with `Use Python.` or `Use Lean.`. The text below is history.

A tool variant's question is the DSL variant's spun question plus one instruction drawn from a phrase class:

```yaml
# configs/tool_channels/phrases.yaml
python:
  - "Solve this in Python."
  - "Write a Python program that computes the answer."
  - "Use code to find it."
  - "Solve it programmatically."
  ...
lean:
  - "Prove the result in Lean."
  - "State and prove the answer as a Lean theorem."
  ...
```

Rules:

1. Each phrase belongs to exactly one class, and a phrase class selects exactly one tool (C-04). A load-time check rejects a phrase that appears in two classes.
2. A phrase must not imply a program shape the compiler does not produce ("in one line", "with a loop"). Phrase review enforces this. The collision gate (§6.5 step 7) catches it if review misses one.
3. The phrase is placed by the spinner, which also chooses between prefix and suffix. The draw is keyed by the instance seed, so a given visible question always maps to one record.
4. The bank is a dataset version. It needs many phrases per class. The target is at least 40 per class before the pilot.
5. The DSL question and the tool question of one instance share `setup_key` and `task_group_key`, and always land in the same split.

### 6.5 Admission

> **Amended by Spec 03 (this note 2026-10-06, T-701).** Steps 2 and 3 (an IR record is required, and the IR executor's answer is cross-checked) do not apply: admission reads the lane block of each draw (an op lane, or a raw lane under traces/STYLE.md §8.5), and the program's stdout, read by the typed comparator, must equal the DSL answer (STYLE L85, admission `answer_mismatch`). Step 5 now also stores the stdout as the row's `response`. Step 7 compares the answer target for a Python row, `(tool, response)` (DESIGN-GUIDE N-71). Step 6 counts both forms (`tokens`, `trained_tokens`). The text below is the 2026-09-25 design.

For each instance selected for a tool variant:

1. Draw the instance. Run the generator's own DSL path unchanged.
2. Reject if the generator emits no IR (B-08). Count the rejection per generator.
3. Cross-check: the IR executor's answer must equal the DSL record's answer, compared by the typed comparator (§8.2). A mismatch is a generator bug and halts that generator's tool variants.
4. Compile the program for the band's tool (§4.2).
5. Run it once in the pinned environment (§5.1). Python: the last printed line must equal the answer. Lean: the verdict must be `ok`. On any failure, reject with a code.
6. Render the tool record. Tokenize with the frozen tokenizer and store the count, counting everything. Never reject for length and never truncate: a record over 512 tokens is admitted and reported with its count (C-12, `traces/STYLE.md` §9).
7. Collision gate: identical visible question tokens must map to identical response bytes across the admitted set.
8. Write the admission manifest with accept and reject counts per generator, per band and per reject code.

Admission is an offline job. It runs before shard building, on bounded CPU (§5.4 placement).

### 6.6 Record provenance

Tool records carry the same provenance as DSL records, plus: `channel`, `tool`, `phrase_class`, `phrase_id`, `program_digest`, `compiler_version`, `environment_digest`, `ir_version`. The instance seed links a tool record to its DSL sibling.

---

## 7. Training

### 7.1 Integration with the existing curriculum

The curriculum machinery stays: stage configs, `ShardManager`, the curriculum sampler, the 70/20/10 mixer, graduation. The trainer stays: `train_olympiad.py` over `olympiad_data/training/teacher_forcing.py`.

Changes:

1. **Model.** `ModelRegistry` gains `hf_causal_lm`. It is a thin constructor over `AutoModelForCausalLM.from_pretrained(revision=<manifest>, torch_dtype=bfloat16, attn_implementation="sdpa")`, and it exposes the `OlympiadModel` protocol (`hidden_size`, `vocab_size`, `forward`, `forward_with_hidden_states`). It holds no training logic. It exists because the trainer and the RL adapter build models by registry name.
2. **Tokenizer.** Chosen by config and recorded in the manifest (§2.2).
3. **Variant mixing.** Inside each stage's current-focus slice, `tool_variant_fraction` (config, pilot default 0.2) of the records are tool variants of the stage's generators, drawn from admitted shards. The DSL share of every stage never falls below 1 − `tool_variant_fraction`.
4. **Record kinds in shards.** A shard row carries `channel`. The weighter reads it.

### 7.2 Weights and masks

| Span | DSL record | Tool record |
|---|---|---|
| Question | as today | same rule as DSL |
| Trace / tool block | 1.0 | 1.0 |
| `<|A|>` content | `answer_weight` (today's value, typically 10-15x) | 1.0 (C-08). **Overturned** by Spec 03 R-7 (maintainer 2026-09-30): the `<tool_response>` content weighs `answer_weight` (`trainer.tool_answer_weight: ${.answer_weight}`); a Lean record weighs the value in its statement (R-1) |
| EOS, closing tokens | 1.0 | 1.0 |
| Padding | `-100` | `-100` |

The weighter already finds the `<|A|>` span with a cumsum span finder (`training/answer_weighter.py`). It gains one input: the per-row channel, which selects the answer weight.

### 7.3 Token budget

512 tokens for every DSL record (C-12). A tool record has no length limit; admission reports the records over 512 tokens (`traces/STYLE.md` §9). Before any stage runs on SmolLM2, `tests/generators/test_token_budget_repair.py` and the admission step 6 count run under the SmolLM2 tokenizer. The generators calibrated their instance ranges against StarCoder2 counts (for example `algebra/modeling_scale.py:1213`, `geometry/projective_affine_bridge.py:970`). The shared pre-tokenizer makes large shifts unlikely, but this is a measurement, not an assumption.

### 7.4 Graduation

Unchanged for DSL records: the existing completion criteria and the grokking gate (about 100% accuracy held over thousands of steps, loss at or below the stage's ceiling).

Tool channels do not gate graduation (C-13). They are evaluated and logged at every evaluation window (§8).

---

## 8. Evaluation

### 8.1 Metrics

| Metric | Channel | Definition | Role |
|---|---|---|---|
| `gen_em` | DSL | as today | graduation gate |
| `tool/exec_acc` | tool | fraction of eval items whose executed result equals the true answer (Python: last printed line; Lean: verdict `ok` under §5.5, which with rule 5 means the stated value is right) | logged |
| `tool/pred_acc` | tool | fraction whose guess equals the executed result | logged; this is "knowing the value" |
| `tool/answer_acc` | tool | fraction whose guess equals the true answer | logged |
| `tool/parse_fail/<code>` | tool | counts per §3.4 code | logged |
| `cross/consistency` | both | on instances evaluated in both channels, fraction where the DSL answer equals the executed tool result | logged |

Per stage, the tool eval uses 128 dev instances per enabled channel. Rates carry numerator and denominator.

### 8.2 Typed comparator

Answer types: integer, rational (normalized `p/q`, `q > 0`), tuple (ordered), set (sorted), expression (sympy structural equality after `simplify`, 2 s budget; failure is a mismatch). Dash folding (`core/text_norm.py::fold_dashes`) and whitespace normalization apply first. No partial credit.

### 8.3 Retention

B-18 stands: language and code retention are gates. The suite used for Qwen (MMLU, HumanEval) sits near chance at 135M and cannot detect a drop. Choosing the suite is open item O-4.

---

## 9. RL

### 9.1 Objective

Terminal reward only (B-15). For a DSL task: 1.0 when the answer is right. For a tool task: the reward rule is open item O-1. Infrastructure failures (worker crash, backend down) are `trainable=false`.

### 9.2 Episode

The first profile is single-segment. Prompt with the question, generate to `<|/A|>` or EOS, run the tool body, score. No tool output enters the context. This fits the existing phase graph (`policy_call`, `verifier`, `terminate`; `rl/dsl/graph.py:143-214`). The multi-cell episode runtime of the first version (`rl/episode.py`) is not needed for it.

Gaps in the current stack that still block GRPO (measured 2026-09-05, first version §9.2.1, not re-measured): the group key is `recipe_stage` or `route`, never a per-task identity (`rl/loss.py:239-245`); the loss has no KL term (`loss.py:160-189`); `SourceProvenance` carries only `recipe_id, stage_id, problem_type, seed` (`rl/schema.py:343-348`).

### 9.3 GRPO with difficulty weighting

Carried over unchanged from the first version: `G = 8` per task, groups with `p_c ∈ {0, 1}` dropped and counted, advantage `(r − mean) / (std + 1e-8)` with a `mean_only` flag, difficulty weight `exp(−λ·KL(p_c ‖ 0.5))` with `λ = 2.0`, PPO clip 0.2 against stored behaviour logprobs, per-trajectory token averaging (with `loss.token_mean` for the ablation), k3 KL to a frozen reference at `β = 0.01` reset every 500 passes, AdamW lr `1e-6`, clip 1.0. Temperature 1.0, top-p 1.0 for rollouts.

### 9.4 Task pool

Readiness per family: K=8 rollouts per dev task, fraction of tasks with accuracy in [0.2, 0.8] (B-21). A family enters the pool at readiness ≥ 0.30 with the `p = 0` fraction below 0.50.

### 9.5 Later: the repair loop

A second profile adds tool output to the context: stop on `<|/tool|>`, run the block, append `<|obs|>` output `<|/obs|>` (masked), continue. This is where the observation tokens, the per-trajectory multi-segment runtime and the vLLM prefix-cache resubmission of the first version return. It is out of scope for the first release.

---

## 10. Work packages

| Package | Deliverables | Exit evidence |
|---|---|---|
| P-01 base and tokens | SmolLM2-135M manifest, token addition and resize, identity gate, step-zero artifact | G-01 (§2.4) |
| P-02 DSL on SmolLM2 | `hf_causal_lm` registry entry, tokenizer as config everywhere (§B.2), token-budget gate under the new tokenizer, stages 0-2 trained on SmolLM2 through `train_olympiad.py` | `test_token_budget_repair.py` green under SmolLM2; a real run graduates stage 0 under the unchanged gate, logged to W&B |
| P-03 environments | Python interpreter pool with limits and network namespace; Lean Lake project, worker pool, verdict records, verifier policy | G-05: each §5.5 rule has a positive and a negative case; network denial shown; Lean throughput ≥ 3 uncached verifies/s on 8 workers, measured |
| P-04 compiler and variants (**replaced by [Spec 03](03-tool-program-compiler.md)**, note 2026-10-06: the op compiler, admission with `response`, the §3.1 render and the pool; tasks Phases 2-6) | `olympiad.ir.2`, the two-backend compiler, the phrase bank, admission (§6.5), shard rows with `channel`, channel-aware weighter | G-02 determinism: 128 instances per generator, 8 nuisance seeds, 2 fresh processes, zero byte differences. G-03 admission: injected wrong-value and wrong-name programs rejected. G-04 masks. All on the 9 IR families. |
| P-05 generator migration (**replaced by [Spec 03](03-tool-program-compiler.md)**, note 2026-10-06: no generator emits IR; every band moved to op lanes under Spec 03 §3.8, tasks T-501 to T-609) | IR emission for bands 0-8 first, then 9-30 with Lean templates, then 31-84; the probe report (§4.3) | Coverage report: generators with IR, with a passing Lean probe, and without either, per band. Every migrated generator passes the IR/DSL answer cross-check (§6.5 step 3) on 1,000 draws. |
| P-06 evaluation | tool eval (§8.1), comparator, cross-channel consistency, W&B logging | the metrics logged on a real checkpoint; a scorer test fails on an injected wrong guess and on a channel mismatch |
| P-07 pilot | a planned experiment with frozen predictions, written after P-02 and P-04 exist | the prediction file committed before the run |
| P-08 RL | per-task group key, KL, difficulty weight, tool verifier phase, readiness pool | a real checkpoint, one full optimizer pass, positive and rejection flows observed |

Order: P-01, then P-02 and P-03 in parallel, then P-04, then P-05 (which runs for a long time and overlaps everything after it), then P-06, P-07, P-08.

The pilot question for P-07, to be turned into predictions then: does adding tool variants at `tool_variant_fraction = 0.2` slow DSL graduation on SmolLM2, and how do `tool/exec_acc` and `tool/pred_acc` move through stages 0-8?

---

## 11. Risks and open rulings

**Open rulings (the maintainer's):**

- **O-1. Tool-task RL reward.** Options: (a) executed result correct; (b) executed result correct **and** guess equals the executed result; (c) (a) plus a separate prediction reward. Recommendation: (b). It keeps pressure on prediction without adding an intermediate reward, so B-15 still holds.
- **O-2. Records that need both tools.** The grammar allows several blocks. No lesson emits them yet. Recommendation: defer until the probe report shows a class of generators that fail Lean alone.
- **O-3. Band 9-30 generators that fail the Lean probe.** Under C-10 they get no tool variant. The alternative is Python for them. Recommendation: decide after the probe report shows how many there are.
- **O-4. Retention suite at 135M.** Needs benchmarks where SmolLM2-135M is above chance. Recommendation: HellaSwag and ARC-Easy for language, plus held-out Python perplexity for code, all at the step-zero baseline.
- **O-5. `tool_variant_fraction`.** 0.2 is a pilot default, not a measured value.

**Risks:**

- **Migration is the ceiling.** A generator without IR gets no tool variant. Today that is every one of the ~600 stage generators; only the nine word-problem families emit IR. P-05 is most of the work.
- **Lean geometry.** Bands 9-11, 21 and 27 are geometry. Stating a Euclidean result about a concrete instance in Mathlib is hard, and many of those generators may fail the probe. O-3 exists for this.
- **Lean in 63-84.** Convex optimization, differential equations and the "lite" topology and category bands have thin Mathlib support for concrete computation. Most are expected to fall back to Python under the probe. That is a prediction from general knowledge of Mathlib, not a measurement.
- **Prediction without derivation.** A tool record's guess has no scratch trace in front of it. For large values the guess may never become accurate. `tool/pred_acc` measures this. The fix, if one is needed, belongs to the DSL channel, not the tool record.
- **Token counts shift under SmolLM2.** See §7.3.
- **UPS.** Lean admission and eval are CPU-heavy. See §5.4.
- **vLLM at 135M.** B-16 stands. At this size HF generation may be fast enough, and vLLM on sm_120 was reported fragile in September 2026 (§B.4). Revisit at P-08.

---

## Appendix A. Worked examples

> **Note 2026-10-06 (Spec 03 T-701).** A.2 to A.5 show the 2026-09-25 tool shape, which Spec 03 §3.1 replaced (see §3.2). Real records in the trained shape are in [traces/DESIGN-GUIDE.md](02-track-b-curriculum-and-rl/traces/DESIGN-GUIDE.md) §4 and §5.

### A.1 DSL record (band 2, unchanged)

```
Find 47 + 38.
<|S|>
<|0|> $47 + 38$
<|1|> $= 85$
<|/S|>
<|A|>
85
<|/A|><eos>
```

### A.2 Python variant of a band-2 instance

```
Find 48,217 + 9,386. Solve it programmatically.
<|tool|>python
print(48217 + 9386)
<|/tool|>
<|A|>57603<|/A|><eos>
```

The question's instruction is from the `python` class. The body is the one-line form (§6.3). The guess `57603` is written without any tool output. Weights: 1.0 on every response token. At evaluation the body runs, prints `57603`, and the item scores on `exec_acc`, `pred_acc` and `answer_acc`.

### A.3 Python variant, several relations

IR: `rhs := 22 − 7`, `x := rhs ÷ 3`.

```
Solve 3x + 7 = 22 for x. Write a Python program that computes the answer.
<|tool|>python
rhs = 22 - 7
x = Fraction(rhs, 3)
print(x)
<|/tool|>
<|A|>5<|/A|><eos>
```

### A.4 Lean variant of a number-theory instance (band 9-30)

```
What is gcd(84, 36)? State and prove the answer as a Lean theorem.
<|tool|>lean
theorem t : Nat.gcd 84 36 = 12 := by norm_num
<|/tool|>
<|A|>12<|/A|><eos>
```

Statement template: `Nat.gcd 84 36 = ?v`. Verifier rule 5 checks that the model's statement is the template with `?v := 12`. A kernel `ok` then proves that 12 is right.

### A.5 Parse failure

```
What is gcd(84, 36)? State and prove the answer as a Lean theorem.
<|tool|>python
print(math.gcd(84, 36))
<|/tool|>
<|A|>12<|/A|><eos>
```

Scored `wrong_tool`. The answer is right, but the question selected Lean.

---

## Appendix B. Measured facts this spec binds to

### B.1 Measured 2026-09-25

| Fact | How |
|---|---|
| SmolLM2-135M: hidden 576, 30 layers, tied head, ctx 8,192, vocab 49,152, no free rows | `AutoConfig`, `len(tokenizer)` |
| SmolLM2 vs StarCoder2: same pre-tokenizer; identical splits on 4 probes; 49,150/49,152 ids differ; merges 48,900 vs 48,872 | vocab and `tokenizer.json` comparison |
| SmolLM2-135M-Instruct chat template has no tool format | template string search |
| `Qwen3-1.7B-Base` is not in the local HF cache; `vllm` and `lean_interact` are not installed in `.venv` | cache listing, import checks |
| Band map: 906 draws over bands 0-85, zero failures; verdict answers rare everywhere; proof-state lines from band 9, absent in 63-70 | Sonnet agent, vlt `trackb-trace-shape` |
| Formatter defines 17 special tokens | `core/formatter.py:382-398` |

### B.2 Tokenizer literals to turn into config

`train_olympiad.py:1104` (CLI default), `generators/ir_bridge.py:91`, `grow_seed_nlp.py:81`, `rl/model_adapter.py:267`, `datasets/shard_manager.py:783`, `datasets/synthetic.py:554`, `core/tokenizer.py:692`, `vocab/map_builder.py:163`. Docstring examples in `training/token_weights.py`, `training/answer_weighter.py`, `datasets/tokenizer.py` and `vocab/compact_tokenizer.py` name it too. Those can stay as examples. `grow_seed_nlp.py` and `vocab/` serve the MORPH seed and keep StarCoder2.

### B.3 Carried from the first version (2026-09-05, commit `5576411`, not re-measured)

IR layout and validators (`ir/schema.py`, `executor.py`, `validators.py`, `split.py`); the nine IR families (`generators/word_problems.py:530-825`); 19 of 129 generator files set `cert_payload`; RL stack gaps (`rl/loss.py:160-189, 239-245`, `rl/schema.py:343-348`, `rl/dsl/graph.py:143-214`); `CompletionCriteria` modes (`runs/schema.py:132-260`); the Lean toolchain `v4.31.0` and the Mathlib build under `negative-space/lean/.lake`.

### B.4 External facts

| Item | Fact | Source |
|---|---|---|
| CodeI/O | Code sits in the prompt; the model predicts output or input in natural language; the answer is the last complete JSON object with an `output` or `input` key; generation ends at the chat EOS; code runs only to build data and to grade; revision turns quote the checker's mismatch message | `github.com/hkust-nlp/CodeIO` master: `src/codeio_utils.py` (`output_pred_template`), `src/check_io_pred_acc_mp.py:19-30`, `src/build_codeio_rev_msg.py` |
| Lean REPL | tag `v4.31.0` matches `leanprover/lean4:v4.31.0` | github.com/leanprover-community/repl |
| LeanInteract | v0.9.0 supports Lean v4.8.0-rc1 to v4.32.0-rc1; no `#print axioms` parser or per-command memory limit, both ours to build | github.com/augustepoiroux/LeanInteract |
| Pantograph | no release for v4.31.0 | github.com/leanprover/Pantograph |
| Kimina Lean Server | header/body split and LRU cache; 0.099 s uncached, 0.051 s cached per verify | arxiv.org/html/2504.21230 |
| vLLM on sm_120 | pip installs with CUDA 13 reported failing in September 2026; FlashAttention 3 unavailable on Blackwell | vLLM issues #20748, #35432, #37714 (researched 2026-09-05) |
