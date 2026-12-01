# Band D (50.x–62.x) — Family Map & Shared Diagnosis

Agent: BandD (Fable). Scope: capstone/assembly band, 137 substages.
Sources verified against dumps in `generated_samples/dsl_rewrite/band_50/`…`band_62/`
and working-tree generator source.

## Family map (verified from dumps, NOT from the briefing's file list)

The briefing named six candidate files; four of them belong to OTHER bands.
Actual band-D generators are exactly TWO files:

| Stages | File | Builder functions | Registry names |
|---|---|---|---|
| 50.x–51.x | `src/olympiad_data/generators/rounded_closure.py:1195` | `_build_nt_closure_data` | `rounded_closure_50_*`, `rounded_closure_51_*` |
| 52.x | same file `:1565` | `_build_analysis_data` | `rounded_closure_52_*` |
| 53.x | same file `:1691` | `_build_probability_stats_data` | `rounded_closure_53_*` |
| 54.x | same file `:1765` | `_build_linear_algebra_data` | `rounded_closure_54_*` |
| 55.x | same file `:1897` | `_build_algorithms_data` | `rounded_closure_55_*` |
| 56.x | same file `:2043` | `_build_abstract_algebra_data` | `rounded_closure_56_*` |
| 57.x | same file `:2123` | `_build_formal_atom_data` | `rounded_closure_57_*` |
| 58.x | `src/olympiad_data/generators/verified_goal.py:187` | `_geometry_data` | `verified_goal_58_*` |
| 59.x | same file `:257` | `_inequality_data` | `verified_goal_59_*` |
| 60.x | same file `:312` | `_fe_data` | `verified_goal_60_*` |
| 61.x | same file `:363` | `_combinatorics_data` | `verified_goal_61_*` |
| 62.x | same file `:430` | `_mixed_data` | `verified_goal_62_*` |

Non-band-D files from the briefing: `formalization_bridge.py` = 18.x,
`mixed_assembly.py` = 19.x, `formal_bridge.py` = 29.x, `olympiad_capstone.py`
= 17–19/25/28. Not touched here.

Both files register spec-driven classes from `SUBSTAGE_CONFIGS`
(rounded_closure.py:2350, verified_goal.py:576) — merging/folding substages
requires co-changes in `src/olympiad_data/curriculum/stages.py`.

## Shared diagnosis (applies to ALL 137 substages)

Every generator in this band emits ONE constant skeleton
(rounded_closure.py:2316-2337; verified_goal.py:542-563):

```text
<|0|> given: family=<name>; <surface>
<|1|> goal: certify <Title>
<|2|> signals: finite objects, edge gates, and answer binding are explicit
<|3|> case: <family>/standard
<|4|> legal_transform: rounded_closure finite_leaf declared
<|5|> claim: P0 structured finite data are declared
<|6|> prove_leaf: L_rc rounded_closure family=<name>
<|7|> check: rounded_closure data=b64:<300–900 chars of base64 JSON>
<|8|> verified_by: L_rc <- rounded_closure
<|9|> answer: <answer>
```

Defect classes, in severity order:

**D1 — base64 payload in the target channel (the flagged defect class,
CONFIRMED in BOTH files, all 137 substages).**
`check: rounded_closure data=b64:...` / `check: verified_goal data=b64:...`
is a training target. The model is being asked to emit a urlsafe-base64
encoding of a `json.dumps(sort_keys=True)` dict that *contains the answer
itself* (`"answer":"4"` is inside the blob) plus the full generation state.
There is no gradient path to "reason"; the only way to produce the blob is
memorizing the serialized bytes of each of the ≤4 fixed tuples per lane.
This is hundreds of noise tokens per sample — by far the largest single
SNR sink in the curriculum. Every rewrite in this band deletes it.

**D2 — answer leaked into the question.** `_object_surface` /
`data["surface"]` embeds the *computed result* and the question embeds the
surface. Examples (from dumps): 50.1 `p=3, value=81, valuation=4` → answer
`4`; 50.2 `order=`; 50.3 `residue=`; 51.1 `solution=`; 52.1 `N=`; 53.1
`posterior_odds=`; 55.2 `reachable=`; 55.4 `distances=`; 55.5 `ways=`; 62.2
`residue=3` → answer `3`. The task is substring extraction, not math.

**D3 — answer collapse.** Lane-constant string answers: 51.2.x `smaller`,
51.5 `pell`, 50.2.3 `divides`, 52.2 `increasing`, 54.2 `diagonal`, 54.2.3
`reconstructed`, 54.5 `coordinates_valid`, 54.6 `factorized`, 55.3
`acyclic`, 56.2 `valid`, 56.5 `reduced`, all of 57.x, most of 58–60,
61.2.3 literally answers the *name of the quantity* (`tree_edge_count`)
instead of the count. Triage: 58/59/60 are 11/11 constant, 57 6/7, 54 7/11.

**D4 — the case machinery is dead code in the training path.**
Two independent confirmations, both ends of the call chain:
`CurriculumSampler._generate_problem` (curriculum/sampler.py:347) calls
`generator.generate(difficulty=...)` with NO `problem_type`, and Band C
found the generator side never self-samples either —
`selected = problem_type or self._spec.problem_type`
(rounded_closure.py:2307, verified for 50–57; see
band_C/F41-49-rounded-closure.md). The zero/one/boundary/wide/reject
lanes are unreachable dead code. Consequences: (a) reject/edge-gate skill
is never trained; (b) the effective sample space per lane is the
"standard" pool in `_case_pick`. Range nuance vs Band C's 41–49 finding:
several 41–49 standard branches draw NO rng at all (`.get(case_name,
fixed)`); in 50–57 all 81 `_case_pick` sites do draw rng, but only over
4–5 fixed tuples — a lookup table either way. The dumps' 20 seeds
collapsing to 1–4 distinct answers is structural, not bad luck.
All band-D exemplars and lane redesigns ASSUME this sampler is fixed:
edge/reject variants become rng-weighted branches (≤15%) inside the
default `generate()` path, and parameters are sampled from real ranges,
not tuple pools.

**D5 — step-token overflow in assembly lanes.** All 62.x (problem_type
`*_proof_assembly`) and rounded 51.6-style assembly stages emit 14 lines;
the formatter budget is 10, so tokens wrap: dump band_62/stage_62.2.md
shows `<|9|> lemma:` followed by `<|0|> depends_on:` … `<|3|> answer:`.

**D6 — title/content fraud (worst in verified_goal).** 58.3 "Similarity and
Power Leaves" is a ratio cross-multiplication; 58.4 "Auxiliary Construction
Discovery" is a doubled-midpoint identity check; 58.2.2/.3/.4 ("Tangent
Radius", "Chord Angle", "Diameter Right-Angle") all run the SAME tangent
code path as 58.2; 50.1 "Valuations and LTE Gates" contains no LTE; 60.4
"Candidate Classification" answers `affine` even in its own reject branch.

**D7 — question templates are certification word-salad.** "Return the
verifier-owned result for the ratio tree edge gate setup vertices=5,
tree_edges=4." The flavor words (`ratio`, `predicate`, `ledger`) are chosen
by a hash of the surface and are semantically unrelated to the problem.
Questions must become actual math questions (with heavy spin per the
NL-vs-DSL rule); all data the trace uses must be stated, computed values
must NOT be.

## Cert-oracle notes (band-wide; per-family notes in the family docs)

- `certification/oracles/rounded_closure.py` (2184 lines, 134 ops) and
  `certification/oracles/verified_goal.py` parse ONLY the
  `check: <family> data=b64:` line, decode, and *recompute* every check op
  exactly (real machinery — the "FE-oracle only string-matches" trap does
  NOT apply here). BUT: the payload is generator-authored, and answer
  binding is payload-field vs `problem.answer` — both written by the same
  generator. A generator that computes the wrong answer certifies its own
  wrong answer as C2 (`achieved = C2_PROOF_LEAF`, verified_goal.py:84).
  Verification of the payload ≠ verification of the problem.
- New surface (no b64) ⇒ **ORACLE-UPDATE, wholesale** for both modules'
  extraction layers. The 134 recompute ops are the implementation donors
  (TRACES.md says the same for the 57-fold): keep the math, re-point the
  extraction at (a) the question surface (all data now stated there — the
  oracle can recompute the expected answer independently, which is
  *stronger* than payload self-consistency) and (b) selected trace lines
  (`eval:` / `check:` back-substitutions) for C2 leaf claims.
- **Cross-band coupling:** `oracles/verified_goal.py` also serves stage 27
  (GEO predicates, `verified_geometry_predicates`) and the 71–84 breadth
  band (`_ops_*` modules) on the same b64 surface. Removing 58–62 from
  `_CHECK_IDS` is isolated and safe; deleting the b64 decode path is NOT
  ours to do — coordinate with the bands owning 27 and 71–84.
- `certifier._requires_proof_assembly_level` treats some roots as
  C3-assembly; if 62.x keeps assembly semantics, the new (≤10-line)
  assembly surface must remain recognizable to that gate — see
  `58-62-verified-goal.md`.

## Redesign ground rules used in all band-D exemplars

Grammar per `trace-grammar-proposal.md`, validated mentally against
`generators/trace_dsl.py` (first line `given:`, one `goal:` in first 3,
`check:`/`qed:` required, last `answer:`, ≤10 lines, prose run ≤3 words,
every non-{0,1,2} literal question-stated or introduced on an `=`/`→`
line, facts cited).

1. Delete lines `signals/case/legal_transform/claim/prove_leaf/verified_by`
   and the b64 `check:` everywhere. Nothing replaces them; the computation
   replaces them.
2. Parameters sampled from real ranges inside the default `generate()`
   path (D4 fix). Reject/edge variants become ≤15%-weighted branches of
   the same lane, selected by the generator's rng, with the gate failing
   ON DATA in the trace.
3. Answers are computed values (counts, residues, orders, witnesses,
   coordinate pairs); verdict strings only where the verdict is a
   genuine nontrivial function of stated data (e.g. continuity class,
   definiteness class), never lane-constant.
4. Questions state every input and no output; spin the question bank,
   never the trace.
