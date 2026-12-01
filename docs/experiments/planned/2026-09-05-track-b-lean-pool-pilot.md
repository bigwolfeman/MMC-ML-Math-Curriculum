# Planned experiment: Lean worker pool and a generated B3 corpus

Status: planned

Amendment 2026-09-25, before any run: the rewritten Spec 02 removes the `lean()` Python glue (Lean is its own tool channel) and sets a 512-token SmolLM2 budget. P1-P6 still test the pool and verifier policy as written. P7 (Qwen token counts, 1,200-token ceiling) and the B3-corpus framing no longer match the spec. They must be rewritten as dated amendments before the first run, and the Lean probe of Spec 02 §4.3 becomes the pilot's corpus.

Date written: 2026-09-05. Written before the pool or the generators exist. Predictions are frozen at the first run.

Spec: [Spec 02](../../specs/02-track-b-curriculum-and-rl.md) §5, §6.6, §7.2 (B3).
Work packages that must pass before this runs: P-B02 (Lean pool and verifier policy), P-B08 (generator proofs and the Alchemy mutator).

## Question

Can our generators produce whole Lean 4 proofs that the kernel accepts under the verifier policy, at a rate and throughput that make B3 a real stage, and does the corpus cover the Lean language register?

## Hypothesis

Generator-produced proofs for the atom families that already have a formal statement (residue cases, induction on closed forms, existential witnesses, nested implication chains, inequality by `nlinarith`/`positivity`) check at high rates because the proof skeleton is written once per family and the values are what vary. Alchemy-style mutation of Mathlib proofs checks at a lower rate because rewrites fail for reasons the mutator cannot see. Throughput on eight local workers is within a factor of three of the Kimina Lean Server's per-core numbers.

## Predictions

| # | Prediction | Pass | Falsified if |
|---|---|---|---|
| P1 | Generator proofs: of 10,000 generated B3 records across at least 8 families, ≥ 90% return `ok` under the full §5.4 policy on the first attempt. | ≥ 0.90 | < 0.90 (below 0.75 also fails the P-B08 exit) |
| P2 | Alchemy mutations: of 2,000 mutated Mathlib theorems at depth 1 with the fixed lemma allowlist, ≥ 40% return `ok`. | ≥ 0.40 | < 0.40 |
| P3 | Policy rejections: injecting `sorry`, `native_decide`, an added `axiom`, and a weakened statement into 100 otherwise valid proofs each produces `rejected` or `error` in 100/100 cases, and the 100 unmodified proofs still return `ok`. | 400/400 rejected, 100/100 ok | any injected proof returns `ok` |
| P4 | Throughput: with 8 workers and the Mathlib header preloaded, sustained uncached verifies are ≥ 3 per second aggregate (≥ 0.375 per worker per second), and the LRU cache hit path is ≥ 10× faster than uncached. | both hold | either fails |
| P5 | Register coverage: the 10,000 admitted records cover ≥ 60% of the register entries in §6.6 with ≥ 100 uses each; `intro`, `exact`, `rw`, `simp`, `omega`, `induction`, `rcases`, `constructor`, `use`, `norm_num` each ≥ 500 uses. | both hold | < 40% of entries, or any of the ten named below 500 |
| P6 | Determinism: replaying 128 frozen setups in 2 fresh processes under 8 nuisance seeds gives byte-identical proof bodies and byte-identical `lean()` observations. | 0 differences | any difference |
| P7 | Token budget: the longest admitted B3 record (question plus the whole trace plus the box) is under 1,200 Qwen tokens; the median is under 300. | both hold | either fails |

## Method

- Toolchain: `leanprover/lean4:v4.31.0` via elan, Mathlib at the revision recorded from the negative-space build, `repl` tag `v4.31.0`, LeanInteract v0.9.0. Environment digest recorded.
- Pool: 8 workers on the workstation, header preloaded, per-request timeout 20 s, 4 GiB per worker; measured CPU load and GPU power recorded even though no GPU work runs in this pilot, as the baseline for B-17.
- Corpus: generator proofs from the families listed in the hypothesis, 10,000 records after admission; 2,000 Alchemy mutations at depth 1 from a fixed, recorded set of 200 seed theorems in `Mathlib.Algebra` and `Mathlib.Data.Nat`.
- Injection tests for P3 use the same 100 base proofs for all four injections.
- Throughput measured over the admission run itself (uncached) and a second pass over the same bodies (cached), wall-clock per verify from submission to result.
- Not measured: whether a model can learn from the corpus; that is the format pilot's successor.

## Results

(filled after the run; artifacts under `docs/experiments/results/2026-09-05-track-b-lean-pool-pilot/`)

## Verdict

## Updated hypothesis
