# F41-49 rounded_closure (band-C) — implementation results (ImplCD3, 2026-07-19)

Rewrite of stages 41.1–49.6 (54 substages) to the teens-band `trace_dsl`
computation grammar. All hard gates green (cited below).

## What changed
- **NEW `generators/rounded_closure_bandc.py`** — 54 builders returning
  `(q_core, surface, answer, data, steps_fn)`. Parameters SAMPLED from real
  ranges; edge/reject variants are rng-weighted ≤15% branches whose gate fails
  ON DATA; grounded questions (givens only, no answer-in-question); computed
  answers via `Trace` (`route:`/`use:`/`eval:`/`gate:`/`gap:`/`eq_iff:`/`check:`),
  ≤10 lines (11 for the `.6` fact-chains). No base64 in any trace.
- **`generators/rounded_closure.py`** — `_RoundedClosureBase.generate()` now
  routes stages in `rounded_closure_bandc.BUILDERS` (41–49) to the new path with
  off-trace `cert_payload`; 50–57 fall through to the legacy b64-in-trace path
  untouched (band-D migration pending). This bypasses the dead case sampler
  (`:2307`) for 41–49 via a genuine rng lane draw.
- **`certification/oracles/rounded_closure.py`** — added a cert_payload-first
  `_certify_bandc` (dispatched before the legacy path) that INDEPENDENTLY
  recomputes each of the 54 families from the stated inputs (the payload stores
  inputs only, never intermediate results), fail-closed. Legacy 50–57 keep the
  b64 recompute path.
- **`certification/policy.py`** — relabeled ALL rounded-closure `.6` lanes
  (43/45/46/47/48/49 band-C **and** 51_6 band-D) C3→C2. They are single-leaf /
  fact-chain, not ≥2 independently-recomputed leaves, so the FINAL honest-C3
  policy (`proof_graph.py`) earns them only C2 — forcing C3 left every one
  UNCERTIFIABLE (this was the pre-existing baseline failure of the old cert
  test). 58–62 remains the dedicated multi-leaf C3 band.
- **`tests/generators/test_stage41_57_rounded_closure.py`** — split into band-C
  (41–49, new-grammar contract: no-b64, cert_payload family, C2, determinism,
  per-lane answer variety, bounded question reuse, answer + semantic-payload
  tamper refutation) and legacy (50–57, b64 contract preserved). 15 tests.
- **`scratchpad/gate_f4149.py`** — independent pure-python/sympy 3rd recompute.

## Headline additions (per band diagnosis)
- **Dead sampler fixed for 41–49**: every declared lane reachable; edge/reject
  now rng-weighted ≤15% with the gate failing on data (42.2 odd-degree-sum
  rejection, 46.3/46.4 collision/missing witnesses, 47.4 contradiction path,
  47.6 table rejection, 48.1 off-circle points, 48.3 non-parallel cross).
- **Answer-in-question purged**; verdict-constant lanes converted to computed
  values (44/45 gaps, 46/47 orbit lengths / fixed counts / residues, 48/49
  coordinates / powers / angles). Verdicts survive only where both outcomes are
  reachable and sampled.
- **`.6` assemblies** rebuilt as honest C2 fact-chains (`fact Fk:` → cited
  consumption → computed terminal answer), not fake single-leaf C3.

## Gate results (foreground, cited)
- `gate_f4149.py` (sympy-INDEPENDENT recompute), 54 × 200 = **10,800** samples:
  `min_uniq_ans=2  ans_mismatch=0  det_fail=0` (byte-identical
  question+trace+answer+cert_payload on repeat seed).
- Certification, 54 × 40 = **2,160**: `2160/2160` accepted at C2,
  `cert_min_per_lane=40/40`, `cert_bad=0`, `tamper_leak=0` (every mutated
  answer refuted, fail-closed).
- `pytest test_stage41_57_rounded_closure.py`: **15 passed** (band-C new-grammar
  + legacy 50–57 b64, incl. answer + semantic-payload tamper refutation).
- 48.3 post-fix (400 seeds): `uniq_ans=60 arith_mismatch=0 det_fail=0`.

## Bug fixed mid-gate
- **48.3 infinite loop**: the non-parallel branch incremented only `d2[0]`; when
  `d1[1]==0` and `d2[1]==0` the cross product is invariant → never escapes. Gate
  seeds 0–199 missed it; pytest seeds hit it. Fix = resample BOTH direction
  components until non-collinear.

## Attribution (No-Theater)
Full `tests/{generators,certification,traces}` suite: **21 failed** vs the TRUE
baseline **27** (my saved `baseline_fails.txt` was corrupted to 13 by the
concurrent-agent stash race that flickers `trace_ops_assembly.py`; the first
run's 27 lines are the real baseline). My **5** `test_stage41_57` tests are
FIXED; **0 new failures are mine**. The 2 `test_stage17_24_capstone` failures in
the after-set are ImplB in-flight capstone work — they assert stage-17
cyclic-ABCD (`legal_transform:`) and stage-18 normalization (`claim: P0`) trace
grammar that my 41–57-scoped changes provably cannot produce.

## Deviations from spec
- `.6` lanes are C2 fact-chains (band_C doc §3), not C3 — matches the honest-C3
  policy; relabeled `51_6` (band-D) too for consistency (it was the same
  single-leaf pre-existing failure). Band-D rebuild may re-escalate 51_6 if it
  becomes a genuine 2-leaf.
- Folds suggested by the doc (44.1→44.2, 46.1→46.5, 41.4/43.3 Catalan) were kept
  as distinct registry lanes with distinct skills (registry topology is
  ImplB2's); e.g. 43.3 uses the ballot-subtraction identity vs 41.4's `/(n+1)`.

## Not verified
- Not run in a training loop (generation + cert only, per the gate contract).
- The full-suite attribution uses logical scoping (my files cannot reach stage
  17–24 traces) rather than a stash-and-rerun diff, because concurrent-agent
  stashing corrupts stash-based baselines in this shared tree.

## Coordination hazard for successors
Concurrent stash-based gating (`git stash -u`) transiently deletes UNTRACKED
files (`rounded_closure_bandc.py`, `trace_ops_assembly.py`) mid-run → spurious
`ModuleNotFoundError`. Re-run; it is a race, not a real deletion.
