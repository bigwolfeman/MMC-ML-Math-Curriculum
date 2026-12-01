# NL curriculum arc — task list

Companion to `00-the-understanding.md`. Read that first; this list assumes its
four rulings.

**Status key:** `TODO` / `DOING` / `DONE` / `BLOCKED`.
Every task carries a **gate** — the check that says it is finished. A task
without a passing gate is not done, whatever the status column says.

Ordering is deliberate. Track A must clear before Track C writes generators,
because the worklist is what tells C what to write.

---

## Track A — clear band 85 out of the stage path

| # | task | gate | status |
|---|---|---|---|
| A1 | Verify band 85 was never consumed. Read `curriculum/stage` in the live wandb run; confirm against the repair re-run's tracker. | A number, quoted, with the run name. Not an inference from notes. | TODO |
| A2 | Determine whether un-appending a schedule fragment is resume-safe mid-run. Appending mutates only stage 1's member list; removal is not automatically the same property. | A written answer citing the composer code path, plus a dry-run on a copied config. | TODO |
| A3 | Unchain `stage85_ir_bridge_bundled.yaml` from the 4 `stage1_joint_then_full*` configs. | `pytest tests/curriculum/test_schedule_compose.py` green; composed schedule contains no `85.x`. | BLOCKED on A1, A2 |
| A4 | Revert `curriculum/stages.py`: drop the 5 substage descriptors, `MAX_STAGE` 85 → 84. | Full suite green. Three tests derive their bound from `MAX_STAGE` and must follow without edits. | BLOCKED on A3 |
| A5 | Re-home the band-85 policy floor in `certification/policy.py`. | The new namespace resolves to C1; no stale 85 key remains. | BLOCKED on A3 |
| A6 | Re-key `certification/ir_trace.py` to the new namespace. **Keep the logic — it is sound.** Its 6 tamper cases are the asset. | `tests/certification/test_ir_trace_oracle.py` green after re-keying, all 6 tampers still refuted. | BLOCKED on A3 |
| A7 | Move the pool and `ir_bridge.py` under the NL curriculum, out of `85.x` into its own namespace. Non-numeric stage keys already work (`2c2`/`2c3`/`2c4` exist). | `tests/generators/test_ir_bridge.py` green at the new keys; the 512-token truncation gate still fires. | BLOCKED on A3 |

---

## Track B — the shape reference

| # | task | gate | status |
|---|---|---|---|
| B1 | GSM8K shape census + coverage diff. | **DONE 2026-08-21.** 2,162 shapes; ours cover 5 (0.2%). `scripts/audit_shape_coverage.py`, `shape_worklist.json`. | DONE |
| B2 | Promote the diff out of scratchpad into `scripts/` as a re-runnable audit. | **DONE 2026-08-21.** `scripts/audit_shape_coverage.py`; worklist lands in this folder; baseline in the script docstring. Re-run reproduces 2,162 / 8 / 5. | DONE |
| B3 | Cluster the 2,162 shapes into generator families. Many differ only by operand order or a literal-vs-fact swap; the true family count is far below 2,162. | A family count with a stated clustering rule, and the row share each family covers. | TODO |
| B4 | Add a **narrative-frame** census beside the shape census: what entities, units and story frames GSM8K uses. Shape without frame gives correct topology in prose nobody writes. | Frame inventory with frequencies, keyed to shapes. | TODO |
| B5 | Extend the census to MATH by subject and level. Its unit is an archetype, not a DAG — expect the DAG key to fail on most of it, and record what fraction it fails on. | A number: what share of MATH-500 is DAG-representable at all. | TODO |
| B6 | Decide whether an **archetype key** for MATH/AIME is worth building (open question 3). | A written go / no-go with the cost. | BLOCKED on B5 |

---

## Track C — generators around the shapes

Do not start before B3. Writing generators against 2,162 raw shapes instead of
their family clustering is the same mistake as counting rows instead of shapes.

| # | task | gate | status |
|---|---|---|---|
| C1 | Pick the top families by GSM8K base-row share and write generators for them. The top 50 shapes carry 26% of rows — the curve is favourable, so go by share, not by count. | Each new family emits ≥N distinct shapes and certifies at 100% through `certify_ir`. | BLOCKED on B3 |
| C2 | Fix `word_problems.py`'s one-shape-per-family defect. Nine families emitting one shape each is why coverage is 0.2%. | Distinct-shape count per family > 1, measured by re-running `scripts/audit_shape_coverage.py`. | BLOCKED on B3 |
| C3 | Close depth 2 first. It is 99% uncovered and carries 1,227 base rows — more than depths 4–9 combined. | Depth-2 coverage above a target set in C1. | BLOCKED on C1 |
| C4 | Narrative-frame variety on every new generator, driven by B4. | Frame diversity measured, not asserted; question-diversity regression test as in stage 11. | BLOCKED on B4, C1 |
| C5 | Re-run `scripts/audit_shape_coverage.py` after each generator batch and record the coverage curve. | Coverage rises monotonically; each batch's delta recorded. | BLOCKED on C1 |

---

## Track D — the curriculum itself

| # | task | gate | status |
|---|---|---|---|
| D1 | Settle the success metric (open question 1). Teacher forcing is the regime; whether free-run `gen_em` also gates is not decided. Phase A measured `gsm8k_ir` free-run at **0.01** vs `wp_ir_views` 0.99 — if this is a mapping task, 0.01 may be measuring the wrong thing. | A written decision with the reasoning. | TODO |
| D2 | Settle the real/synthetic mix (open question 2): ratio, ordering, and whether real prose trains or is held out as calibration only. | A written decision. | TODO |
| D3 | Build the NL curriculum config tree — own run, own schedule, own checkpoint lineage, own namespace. | Composes and runs a smoke config end to end. | BLOCKED on D1, D2, A7 |
| D4 | Graduation criteria appropriate to a surface mapping. Stage-path criteria (`aime_accuracy`, consecutive perfect evals) are about a skill progression and do not transfer. | Criteria implemented and unit-tested. | BLOCKED on D1 |
| D5 | Held-out calibration split from the real pool, keyed on `base_problem_key` so paraphrases and counterfactuals cannot leak a train problem into eval. | Split verified disjoint by base key, not by row id. | BLOCKED on D2 |
| D6 | A v3 IR eval ladder config. The current `configs/eval/ir_ladder.yaml` is pinned to superseded `gsm8k_v2` on purpose — every label in it says v2, so it needs its own file, not an edit. | New config with v3 labels; ladder runs. | TODO |

---

## Track E — proof IR (runs parallel, already underway)

Its justification is bands 24–28, **not** AIME import. See
`Ai-notes/08-21-2026/Proof-IR-Design/01-design.md` phases 3–10.

| # | task | gate | status |
|---|---|---|---|
| E1 | `prop.py` — bounded proposition language. | **DONE.** 125 tests; mutation-tested. | DONE |
| E2 | `schema.py` — node types. | **DONE.** 47 tests; mutation-tested. Full suite 6,414 passed. | DONE |
| E3 | `rules.py` — the closed rule registry. | Two tests: every rule has a discharge fn; every rule has a refutation fixture it must reject. | TODO |
| E4 | `discharge.py` — route to the 9 existing z3 obligations and the recompute oracles. | Fault-isolated through `z3_isolated`; `UNKNOWN` fails closed. | BLOCKED on E3 |
| E5 | `validators.py` — the 10 checks, including `premise_relevance`, `instance_validity`, `case_invariance`. | Each check has a crafted bad record it rejects and a good one it passes. | BLOCKED on E4 |
| E6 | `render.py` onto the existing verb surface. | Byte-identical output for a migrated band. | BLOCKED on E5 |
| E7 | Migrate band 24.6 — its `branch_exhaustive` line already carries the obligation payload and discharges nothing. | The line actually discharges; tamper cases refuted. | BLOCKED on E6 |
| E8 | Migrate bands 24–28 (59 stages, currently 0 structured). | Every stage carries a typed record; the prose substring-match at `oracles/number_theory.py:1458` is **deleted, not wrapped**. | BLOCKED on E7 |

---

## Standing traps for this arc

Written from defects this project has already paid for.

- **Never quote a row count as coverage.** It is what made the GSM8K pool look
  like 26,523 and our generator look like 1.2M. Quote distinct shapes.
- **A generator family that emits one shape is a fixture, not a generator.**
  That is the C2 defect and it is invisible unless you measure distinct shapes.
- **LLM-authored questions drift from their IR.** D-21: 38.9% carried the
  model's scaffold, 33.1% no longer stated the same numbers, and certification
  could not see it because the IR was correct. Any generated prose needs the
  number-multiset fidelity gate that `build_stage1_paraphrases.py` already has.
- **Perturbation does not lift unchanged to harder problems.** It needs a
  validity predicate and a case-boundary check, or it produces false
  "the model derived this" signals. See the proof-IR design, D6.
- **Do not plan off stage names.** Three confirmed defect classes where the name
  oversells the builder. Measure.
- **The 512 ceiling is a property of the d512 seed.** Do not design the NL
  curriculum around it as if it were permanent, and do not destroy a derivation
  to fit it.
