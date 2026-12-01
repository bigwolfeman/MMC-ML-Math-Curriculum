# F38-40 abstract_algebra — implementation results (ImplCD2, 2026-07-19)

Full rewrite of stages 38/39/40 to the teens-band `trace_dsl` computation grammar.
All hard gates green.

## What changed
- `generators/abstract_algebra/groups.py` (38.1-18), `rings.py` (39.1-16),
  `assembly.py` (40.1-12, **full replacement**) — rewritten from the "name a
  validator, emit its conclusion word" liturgy to real computations that build
  through `Trace`/`build()` with `route:`/`use:` tactic lines, question-grounded
  literals, and off-trace `cert_payload` (b64 JSON) verifier data.
- `certification/oracles/abstract_algebra.py` — rewritten cert_payload-first:
  family dispatch, INDEPENDENT recompute (its own arithmetic, not the generators'
  mathlib path), fail-closed refutation, per-leaf verified checks for assemblies.
- `certification/policy.py` — stage 40 base level `C3 → C2`. Only 40.12 is a
  genuine 2-leaf assembly; it escalates to C3 structurally via
  `_requires_proof_assembly_level` (assemble: detection). 38.18/39.16 escalate the
  same way (already whitelisted).
- `tests/generators/test_stage38_40_abstract_algebra.py` — rewritten to the new
  grammar (11 tests).
- `scratchpad/gate_f3840.py` — independent pure-python gate (3rd recompute).

## Headline additions (per band diagnosis)
- **Stage 38 broken-Cayley-table sampler** (38.2-38.6, ~41% negatives). Canonical
  failure order closure > identity > inverse > associativity; the witness rides in
  the answer (`fails:closure@(a,b)` / `fails:assoc@(a,b,c)` / `fails:inverse@a`).
  Stage 38 went from **ZERO negatives** (worst in band C) to band-wide negatives.
- Verdict lanes both-sided: 38.9 subgroup, 38.13 hom, 38.15 normal (S_3 negatives),
  39.6 field, 39.7 domain, 39.8 ideal, 39.12 irreducible, 39.14 ring-hom, 40.1/4/8.
- 38.7/38.8 split (order-enumeration ledger vs `ord=n/gcd` theorem) — two skills.
- **Stage 40 constant `proof assembled` KILLED** — every lane executes its theorem:
  40.7 class equation (S_3: `6=1+3+2`, abelian Z_n: `n=n·1`), **40.10 CRT solve
  (new)**, **40.11 field refutation with a sampled, checkable witness (new)**.
- Genuine honest-C3 2-leaf assemblies via `append_two_leaf`: 38.18 (coset-index F1
  + Lagrange F2 → quotient order), 39.16 (ideal + quotient-order), 40.12
  (kernel-is-subgroup + kernel-is-ideal → ker(f)). `proof_leaf_certificates`
  verified on all three.

## Gate results (`./.venv/bin/python scratchpad/gate_f3840.py --cert`)
46 substages × 200 samples = 9,200 instances.
- `ans_mismatch=0` (independent pure-python checker — own poly arithmetic over F_p,
  own table audit — agrees on every sample)
- `det_fail=0` (byte-identical question+trace+answer+payload on repeat seed)
- cert `40/40` for all 46 substages at the correct level (C3 for 38.18/39.16/40.12,
  C2 otherwise)
- `tamper_leak=0` (every mutated answer refuted, fail-closed)
- `min_uniq_ans=2` — the binary verdict lanes (subgroup/field/hom/etc.); intended,
  not constant, both verdicts present and not surface-guessable.

## Attribution
Full `tests/{generators,certification,mathlib,traces}` suite: baseline (my changes
stashed) 29 failed → with my changes 27 failed. `comm` diff of failure sets:
**zero new failures introduced**; the 2 removed are the old stage-38-40 honest-C3
casualties, now fixed. The remaining 27 are pre-existing: band-A 15-20 in-flight,
the not-yet-migrated 41-57 / 58-62 (future work), and the honest-C3 wave in other
bands.

## Deviations from ImplCD's entry-54 plan
- 38.2-38.6 kept as **5 axiom-audit flavors** (distinct n-range / break-mode
  weighting) rather than one merged lane — registry topology is ImplB's, so the
  five registry names stay live and distinct.
- 39.2 repurposed to a **ring-characteristic** lane (kills the old constant
  `ring` axiom answer; covers the "missing characteristic lane" from the report).
- 40.11 witness is **sampled** (any genuine non-unit) not the smallest, so the
  answer varies; oracle validates the witness (gcd≠1, in range, composite).

## Not verified
- Not run end-to-end in a training loop (generation + cert only, as the gate
  contract specifies). Token budget is within ceiling (all traces ≤11 lines,
  compute lanes ≤10; largest question is an n=5 Cayley table ~25 cells).
