# Stage 14-30 Trace Audit Triage

Date: 2026-07-07

Scope: manual sampled trace audit for stages 14-24 and 29-30. Stages 25-28 currently have no registered substages in `get_substages()`.

Evidence surfaces:

- `/tmp/trace_audit_stages_14_16.md` — 570 sampled traces.
- `/tmp/trace_audit_stages_17_19.md` — 471 sampled traces, 187 numeric leaves sanity-checked with 0 mismatches.
- `/tmp/trace_audit_stages_20_21.md` — 448 sampled traces.
- `/tmp/trace_audit_stages_22_24.md` — 828 sampled traces.
- `/tmp/trace_audit_stages_29_30.md` — 410 sampled traces, 360 Stage 30 numeric relations sanity-checked with 0 mismatches.
- Local smoke: one generated problem per registered substage/generator surface in 14-24 and 29-30, 192 sampled, 0 generation failures.

This is not formal verification. The findings are sampled/manual audit results.

## Highest Priority Blockers

1. Stage 21 geometry impossible/degenerate objects.
   - `21.3` tangent-secant accepts `PB=PC`, missing distinct secant intersections.
   - `21.8` Simson boundary variants attach impossible directed-angle facts to fixed coordinates.
   - `21.10` inradius-area emits impossible triangles such as `r=60, s=9` while claiming nondegenerate triangle validity.

2. Missing-precondition repair invents lemmas.
   - `19.17`, `24.13`, `30.11` insert `R_non`/nondegeneracy lemmas without proving them from givens, then apply cyclic theorem.
   - Fix should either prove the missing precondition with concrete givens or reject theorem use.

3. Cross-domain proof assembly false dependencies.
   - `19.5`, `19.16`, `24.7`, `24.8`, `30.7`, `30.8`, `30.12` attach independent leaves through fake dependency edges and often answer only one leaf.
   - Fix by either making real value handoffs or making the target include every assembled leaf.

4. Stage 20 combinatorics concrete trace contradictions.
   - `20.2` Burnside fixed-count ledger omits group elements while using their contribution.
   - `20.5` Hall-lite clips parameters internally but the prompt/trace still shows unclipped `n, colors`.
   - `20.7` Ramsey/Turan returns constant `R(3,3)=6` for unrelated sampled `n, colors`.

5. Stage 14 FE finite-domain contradiction.
   - `14.9-14.15` generic FE core lanes declare `domain: finite={0,1}` but substitute witnesses like `-1`, `2`, `5` as domain checked.

6. Stage 15/16 hard math-target mismatches.
   - `15.12` `k=0` stars-and-bars silently becomes one box; should reject or expose clamp.
   - `16.17` and probably `16.2` reject LTE branch as if the finite valuation request is invalid.

7. Stage 29 artifact-claim over-scope.
   - Stage 29 answers say `kernel checked`, including Z3 artifacts, while generation consumes pinned offline fixture manifests without live solver/kernel replay.
   - Fix answer schema to `offline artifact accepted` / backend-specific pinned artifact accepted, and expose concrete manifest field checks.

8. Stage 23.1 false wording.
   - `euler_valid` sample says `composite modulus` for modulus `101`.

9. Stage 18.8 proof assembly target mismatch.
   - Assembles final inequality proof from only parity branch coverage.

## Important SNR Issues

- Stage 22 theorem-labeled generators often collapse to generic arithmetic leaves; Jensen/Tangent and FE existence/uniqueness samples do not show theorem-specific ledgers.
- `16.3` multiplicative order asserts no smaller return without listing residues or giving a divisor/order argument.
- `16.14` Pell first-solution verifies candidate but omits minimality proof.
- `18.15` Lean-shaped atoms use placeholders `H1,H2,T` without concrete semantics.
- `19.8` parity invariant hides actual parity arithmetic.
- `20.3` Polya-lite jumps from divisors to orbit count without cycle-index sum.
- `20.6` tree/Prufer samples answer degree-sum identity under a broad counting prompt.
- `20.11` probabilistic method says existence follows from average without defining random variable/threshold.
- `21.7` Miquel moves theorem preconditions from required to known without construction ledger.
- `21.15` uses tautological `modulus=1` branch exhaustiveness for geometry assembly.
- `24.9` branch coverage final check names only mod-2 residues despite assembling mod-2 and mod-3 leaves.
- `30.3` finite FE traces are tautological and too compressed.

## Strong Style References

- `15.1-15.9` combinatorics foundations: clear counted objects and ledgers.
- `16.1`, `16.5`, `16.6`, `16.8`, `16.10`: strong number-theory gate and witness style.
- `18.3-18.5`, `18.11-18.13`, `19.18`: compact numeric/proof leaves.
- `23.2`, `23.3`, `23.6`, `23.10`: good number-theory theorem/precondition ledgers.
- `24.10`, `24.14`, `24.15`: good contradiction/proof-state/artifact-provenance shape.
- `30.2`, `30.4`, `30.5`, `30.6`, `30.9`: useful IMO-lite compact leaves, with minor labels to fix.

## Suggested Fix Order

1. Patch poison-data blockers that produce false math or impossible objects: `21.3`, `21.8`, `21.10`, `14.9-14.15`, `15.12`, `20.2`, `20.5`, `20.7`, `23.1`.
2. Patch theorem-precondition repair generators: `19.17`, `24.13`, `30.11`.
3. Patch Stage 29 answer schema and manifest field ledgers.
4. Patch cross-domain assembly false dependency family: `19.5`, `19.16`, `24.7`, `24.8`, `30.7`, `30.8`, `30.12`.
5. Improve important SNR jumps in `16.3`, `16.14`, `18.8`, `20.3`, `21.7`, `21.15`, `22.*`, `30.3`.

## Verification Gates For Fix Pass

- Re-run targeted generator tests for each patched stage.
- Add regression tests for every blocker listed above.
- Re-run sample audit scripts on patched ranges.
- Do not call fixed traces verified unless the exact tests/sampling commands are named.
