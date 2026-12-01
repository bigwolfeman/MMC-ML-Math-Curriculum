# Exemplar-Agent Brief — Trace Grammar Rewrite (stages 12–62)

You are one of four Fable agents producing **exemplar traces** (design only — you
do NOT modify any code) for the curriculum trace rewrite. A later wave of Opus
agents implements from your exemplars, so precision here is leverage.

## Why (one paragraph)

The stage-12+ traces use a pseudo-DSL whose payloads are lane-constant English
sentences ("signals: adding 0 preserves the input"), whose named theorems are
never executed, and whose answers frequently don't depend on the sampled data
(273/728 generators emit ONE answer across 30 seeds). This trains liturgy
recall, not reasoning, and several question templates don't even state the data
the trace uses (the model provably Bayes-guesses the missing givens). Full
analysis: `trace-grammar-proposal.md` in this directory — **read it first**.

## Inputs

1. `Ai-notes/07-19-2026/Teens-Trace-Grammar/trace-grammar-proposal.md` — the
   grammar, rules, worked rewrites. Your exemplars must build under it.
2. `src/olympiad_data/generators/trace_dsl.py` — the enforcing builder. Read
   the validators; an exemplar that would fail `Trace.build()` is wrong.
   (Closed vocab; prose guard ≥4 consecutive words; groundedness: every
   numeric literal must be in the question, in {0,1,2}, or introduced on a
   line showing '='/'→' computation; facts must be cited; ≤10 lines; first
   line `given:`, one `goal:` in first three, last line `answer:`, must have
   `check:` or `qed:`.)
3. `generated_samples/dsl_rewrite/band_NN/stage_*.md` — 20 current samples per
   stage for YOUR bands. `INDEX.md` and `triage.json` there tell you distinct
   answer counts (1 = collapsed) and prose fractions.
4. The generator source for your bands (find via
   `grep -rn "your_stage" src/olympiad_data/generators/`). Most stages share
   builder functions (e.g. one `_ineq_builder` emits all of 13.9–13.16) —
   **work per builder-family, not per substage**.
5. `Ai-notes/07-10-2026/Stage-25-28-Proof-Design/TRACES.md` — the designed
   proof-band surface (normalize/descent_step/contradiction typing) that
   certification oracles parse. Where it covers your stages, ALIGN with it;
   the unified grammar keeps oracle-parseable surfaces via
   `trace_dsl.register_op`, with payload discipline applied.

## Deliverables (write to `Ai-notes/07-19-2026/Teens-Trace-Grammar/band_<yours>/`)

One markdown file per builder-family containing:

1. **Family map** — which stages/lanes the builder emits, file:line.
2. **Diagnosis** — per lane: answer entropy (from triage/INDEX), prose lines,
   ungrounded literals, unexecuted theorem names, magic jumps. Quote 1-2
   current samples.
3. **Exemplar traces** — for each lane that survives your redesign: the
   question (must state ALL data the trace uses) and the full trace in the new
   grammar, with real sampled numbers, arithmetic hand-verified. 2-3 exemplars
   per lane with different sampled values, showing how the trace VARIES.
4. **Lane redesign** — which lanes merge (degenerate constants fold into the
   varied family under one question surface, ≤15% edge weighting), which
   lanes die, which are missing. Answers must be nontrivial functions of the
   sampled data; prefer computed values over verdict strings; keep magnitudes
   bounded (≤4 digits unless the stage is about magnitude).
5. **Coverage report** — skills in this band with POOR coverage, stages that
   need MORE substages, and substages that teach nothing (candidates for
   folding). The maintainer explicitly wants this surfaced.
6. **Cert-oracle notes** — grep `src/olympiad_data/certification/` for oracles
   touching your stages; state which trace lines each oracle parses and what
   the new surface means for it (KEEP-PARSEABLE / ORACLE-UPDATE / NEW-OP).
   Known trap: the FE oracle only checks `answer:` line == problem.answer —
   it does NOT recompute math. Never assume an oracle backstops arithmetic.

Also append a `SUMMARY.md` in your band dir: family list, worst findings,
anything the implementation wave must not miss.

## Hard rules

- DESIGN ONLY. Do not modify src/, tests/, or any code. Your only writes are
  in your band dir under Ai-notes.
- Every exemplar's arithmetic must be verified by you, by hand or by running
  a throwaway python check (use ./.venv/bin/python; scratch scripts go in
  /tmp, not the repo).
- Every literal in every exemplar trace must be stated in its question — this
  is the #1 defect class you are fixing; do not reproduce it.
- Stage 14 note (band A only): the working tree already contains the answer-
  collapse fixes for 14.4/14.5/14.7 and computed-value conversion of
  14.10–14.16. Read the CURRENT working-tree source, treat those fixes as the
  baseline, and design on top.
- If a stage's entire premise is unsalvageable, say so plainly and propose
  its replacement — do not launder a bad stage through better formatting.
