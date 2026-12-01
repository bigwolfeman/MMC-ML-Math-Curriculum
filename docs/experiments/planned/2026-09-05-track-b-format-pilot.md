# Planned experiment: Track B format pilot on Qwen3-0.6B-Base

Status: withdrawn

Withdrawn 2026-09-25, before any run and before any data existed. The design it tests (Qwen3-0.6B-Base, prose plus executed cells, boxed answers) was replaced by the rewritten Spec 02. Its predictions are kept unedited as a record. The replacement pilot is Spec 02 work package P-07, written with fresh predictions before it runs.

Date written: 2026-09-05. Written before any Track B code exists. Predictions below are not to be edited after the run starts; a change of method is a dated amendment to Method or a new file.

Spec: [Spec 02](../../specs/02-track-b-curriculum-and-rl.md) §7.2 (B0, B1), §7.4, §10.5.
Work packages that must pass before this runs: P-B01, P-B02 (kernel only; the Lean pool is the other pilot), P-B03 on the B1 subset, P-B04, P-B05, P-B06.

## Question

Does a pretrained 0.6B base take the Track B format (prose plus executed cells plus a boxed answer, with masked observations) from a small formatting set, and after one breadth stage, what fraction of computation atom families sit at rollout accuracy near 0.5, so RL has variance to work with?

## Hypothesis

A base model that already writes Python learns the cell and observation protocol in well under 50M target tokens, because the protocol is a thin format over code it already writes. After B1, most arithmetic and algebra families are at or near ceiling (the base scores GSM8K 59.6 in the Qwen3 technical report, arxiv.org/abs/2505.09388) and readiness is low there, while number theory, combinatorics and proof-adjacent computation families sit in the readiness interval. Retention of language and code does not move within the pilot budget.

## Predictions

Stated before the run. Each has a pass condition and a falsifier.

| # | Prediction | Pass | Falsified if |
|---|---|---|---|
| P1 | Format acquisition. After B0 (20M target tokens) at the selected learning rate, free-run canonical completion on 128 held-out B0 records is ≥ 0.95 with zero parse failures of the kinds in §3.2 (model-written observation tokens, misplaced `\boxed{`). | ≥ 0.95 and 0 parse failures | < 0.95, or any parse failure in the 128 |
| P2 | Speed of acquisition. Canonical completion on B0 dev crosses 0.90 before 10M target tokens at the selected rate. | crossing logged before 10M | no crossing before 10M |
| P3 | Readiness after B1 (50M target tokens). Macro-averaged over B1 families, the fraction of dev setups with K=8 accuracy in [0.2, 0.8] is ≥ 0.30 and the p=0 fraction is < 0.50 (the §7.4 "ready" threshold), and the fraction at exactly 1.0 is ≥ 0.30. | all three hold | any of the three fails |
| P4 | Family split. Arithmetic and linear-algebra families have p=1 fraction ≥ 0.50; number-theory and combinatorics families have readiness ≥ 0.40. | both hold | either fails |
| P5 | Retention. The 500-item MMLU slice and HumanEval, 5-shot greedy, move by no more than 2 points from the step-zero base. | within 2 points | any drop > 2 points |
| P6 | Learning rate. Of {1e-5, 3e-5, 1e-4}, 3e-5 is selected by the rule in Method; 1e-4 fails P5. | both hold | a different rate is selected, or 1e-4 passes P5 |
| P7 | The arithmetic-in-weights diagnostic (cells disallowed) is at least 20 points below the with-cells completion on B1 dev. | ≥ 20 points gap | gap < 20 points (a gap under 10 would mean the model computes in its head and cells add nothing) |

## Method

- Base: `Qwen/Qwen3-0.6B-Base` at the revision hash in the run manifest; four tokens added per §2.3; identity gate G-B01 passed and recorded.
- Data: B0 = every formatting template instantiated 32 times (6,400 records) plus one easy lesson per domain, cells only, weight 0.5/0.5; B1 = every IR-emitting numeric-answer lesson that passed P-B03 admission, member weights per §7.2. Dev sets frozen before training: 128 B0 records, and per B1 family 256 setups. Split by `task_group_key`.
- Training: Track B trainer, bf16, fp32 AdamW moments, no accumulation, no checkpointing, packing on, 4,096 tokens, batch chosen by memory preflight and recorded. B0 to 20M target tokens, then B1 to 50M target tokens, with B0 in replay at 0.3. Three learning-rate candidates from the same step-zero artifact, identical data order (same seed), each to the same token counts.
- Selection rule: the lowest learning rate whose candidate passes P1 and P5; readiness is reported for all three, not used for selection.
- Evaluation: every 5M target tokens: canonical completion on B0 dev; readiness histogram per B1 family (K=8, temperature 1.0, top-p 1.0, through the real kernel); retention suites; arithmetic-in-weights diagnostic. All logged to W&B online with the full resolved config.
- Budget: 3 candidates × 70M target tokens. Wall clock estimated, not measured; recorded after the run.
- Not measured here: anything about Lean, RL, or the 1.7B.

## Results

(filled after the run: per-prediction outcome with numbers, W&B run ids, commit hash, artifacts under `docs/experiments/results/2026-09-05-track-b-format-pilot/`)

## Verdict

(success / failure per the predictions; inconclusive is filed as failure with the method limit named)

## Updated hypothesis

(filled after the run)
