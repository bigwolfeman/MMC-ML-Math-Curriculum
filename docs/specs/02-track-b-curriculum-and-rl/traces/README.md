# Tool-channel trace designs

Status: [STYLE.md](STYLE.md) v2.2 (2026-09-26) is the contract. v2.2 makes the lane block the whole contract of a record: every record is the fill of its lane block (STYLE.md §8.4.3-§8.4.5, L83), and the record emitter `olympiad_data.tool_records` writes the same fill. The 19 family files are migrated by `migrate_v22.py` and hand fixes (STYLE.md §12.2). Until a file prints `SUMMARY PASS` under the v2.2 lint, its records are drafts.

One file per **trace family**: a set of substages whose tool record has the same
shape up to parameters. The curriculum has 1,102 leaf substages behind 84
generator modules; families are expected to number roughly 120-150. Each file
follows [TEMPLATE.md](TEMPLATE.md). The contract is
[Spec 02](../../02-track-b-curriculum-and-rl.md).

## Process

1. **Pilot:** the 13 families below, each chosen to settle a different
   convention. One Opus agent per family.
2. **STYLE.md:** the conventions the pilot decided, consolidated, reviewed by
   The maintainer, then frozen.
3. **Fan-out:** every remaining family, with `STYLE.md` as the contract.

Excluded with a reason: bands 0-1 (overfit scaffold, format only), band 57
(retired), band 85 (the NL curriculum is its own run). Band 29 gets a file that
says why it has no tool variant.

## Tools

All with `./.venv/bin/python` and `OMP_NUM_THREADS=1`. Lean runs only on the
3070.

- `scripts/trace_design/sample_stage.py <id> --seeds 1 2 3 --payload`: real
  records through the training path, with SmolLM2 token counts.
  `--count FILE` counts a hand-written record.
- `scripts/trace_design/make_record.py`: renders a record block from a real
  draw, with the production phrase bank and the canonical Python printer.
  Records are never typed by hand. `--rerender FILE...` re-renders every
  record of family files from their lane blocks.
- `scripts/trace_design/requestion.py FILE...`: replaces only the question
  line of sampler records (for linter fixtures, whose bodies are edited on
  purpose). Every trace-design script draws through `datasets.sample_draw`,
  the training shard path (STYLE.md §12.2 step 6).
- `scripts/trace_design/recanon.py <file> [--check]`: re-renders a v1 file's
  records to v2 (STYLE.md §12 step 1).
- `scripts/trace_design/lane_bootstrap.py <file>`: drafts the ` ```lane `
  blocks of a v1 file from its records (STYLE.md §8.4, §12 step 2).
- `scripts/trace_design/migrate_v22.py FILE ... [--check] [--report PATH]`:
  migrates v2.1 files to v2.2 (STYLE.md §12.2): lane-level `type:`/`read:`,
  `bind:` lines found by execution (Python) or by the exemplars' templates
  (Lean), `proof:` lines generalized from the exemplars, and record headers
  without `type:`/`read:`/`hole:`. Its report lists every block it could not
  finish (UNRESOLVED) for a hand fix.
- `scripts/trace_design/lint_records.py [FILE ...]`: the v2.2 linter
  (STYLE.md §10). It imports the lane parser, the fill and the canonical
  printer from `src/olympiad_data/tool_records/` (`lane_spec.py`,
  `canon_printer.py`); `scripts/trace_design/lanes.py` and `canon_printer.py`
  are the same modules under their old names. `--self-test` runs the fixtures in
  `scripts/trace_design/fixtures/`, including the Lean-host-down case.
  `--census PATH` writes per-file, per-rule counts. `--jobs N` sets the
  concurrent Lean checks (default 2: the 3070's four slots are shared by every
  agent). Pass every file of a split module in one run so L77 can pass.
  `--rules v1` is the v1 rule set, for comparison only. `--rewrite-largest`
  regenerates each `Largest admitted record of seeds 1-n: seed S, K tokens`
  line from the lane block's fills (L92); it is the only way those figures change.
- `scripts/trace_design/lean_check.sh body.lean`: checks a Lean body on the 3070
  (`lean/` project, pinned Mathlib), prints `#print axioms` for each theorem
  and `lean_check: lean_ms=N`. `--env` prints the remote toolchain, manifest
  hash and Mathlib revision (the cache salt, STYLE.md §11).
- `scripts/trace_design/notation.py`: the canonical sibling notation
  (STYLE.md §3.1).

## Pilot families

| # | Family | Bands | Tool | Settles | File |
|---|---|---|---|---|---|
| 1 | `arithmetic.multiplication_v2` | 2 | python | the minimal program; guessing a large value | [band-02-arithmetic/multiplication.md](band-02-arithmetic/multiplication.md) |
| 2 | `fractions.core_v2` | 3 | python | rational output format | [band-03-fractions/core.md](band-03-fractions/core.md) |
| 3 | `decimals.arithmetic` | 4 | python | exact decimals versus floats | [band-04-decimals/arithmetic.md](band-04-decimals/arithmetic.md) |
| 4 | `algebra.quadratic` | 6 | python | multi-root answers and their order | [band-06-algebra/quadratic.md](band-06-algebra/quadratic.md) |
| 5 | `number_theory.strategy` | 8 | python | verdict answers in Python | [band-08-number-theory/strategy.md](band-08-number-theory/strategy.md) |
| 6 | `geometry.foundations_strategy` | 9 | lean | first Lean band, geometry | [band-09-geometry/foundations-strategy.md](band-09-geometry/foundations-strategy.md) |
| 7 | `algebra.inequality_strategy` | 13 | lean | Lean for a bound (∀ plus ∃) | [band-13-inequalities/inequality-strategy.md](band-13-inequalities/inequality-strategy.md) |
| 8 | `combinatorics.strategy` | 15 | lean | Lean counting | [band-15-combinatorics/strategy.md](band-15-combinatorics/strategy.md) |
| 9 | `number_theory.theorem_families` | 16-23 | lean | Lean number theory, `ZMod` | [band-16-23-number-theory/theorem-families.md](band-16-23-number-theory/theorem-families.md) |
| 10 | `proof_machinery` | 24-27 | lean | proof-state bands with value answers | [band-24-27-proof-machinery/proof-machinery.md](band-24-27-proof-machinery/proof-machinery.md) |
| 11 | linear algebra I | 32 | probe | `Matrix` in Lean | [band-32-linear-algebra/linear-algebra-1.md](band-32-linear-algebra/linear-algebra-1.md) |
| 12 | `optimization.foundations_convex` | 65-66 | probe | a band expected to fall back to Python | [band-65-66-optimization/foundations-convex.md](band-65-66-optimization/foundations-convex.md) |
| 13 | `verified_goal_breadth`, band 71 | 71 | probe | the shared renderer registry | [band-71-real-analysis/verified-goal-71.md](band-71-real-analysis/verified-goal-71.md) |

Pilots that split their module into several family files:

- band 16-23: [arithmetic-functions.md](band-16-23-number-theory/arithmetic-functions.md), [diophantine.md](band-16-23-number-theory/diophantine.md), [recognition-descent-assembly.md](band-16-23-number-theory/recognition-descent-assembly.md)
- band 32: [linear-algebra-1-decision-lanes.md](band-32-linear-algebra/linear-algebra-1-decision-lanes.md), [linear-algebra-1-rank.md](band-32-linear-algebra/linear-algebra-1-rank.md)
- band 65-66: [convex-sets-functions.md](band-65-66-optimization/convex-sets-functions.md)

Band 71 is one file with a split plan in its §0.
