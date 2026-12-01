# T-609: the whole admitted pool in the §3.1 shape

Built 2026-10-06 at `af9c0ac` (pinned worktree), on the workstation with Lean on the 3070:

```
./.venv/bin/python -m olympiad_data.tool_records.admission admit --bands 2-84 --seeds 1-400 \
  --tools python,lean --workers 2 --lean-jobs 2 --out data/tool_pool/spec03_b2-84 --cache <verdict cache>
```

Wall 911 s (emit 292 s, Python 579 s, Lean 40 s: 37,040 kernel verdicts of the migration waves were reused through
`lean_batch.VerdictCache`, keyed by the exact body). The pool is data, not in git; `manifest.json` beside it holds
the environment digests, the family-file sha256 (`fcc37dd54467908a…`) and the per-lane counts.

## Manifest

| code | draws |
|---|---:|
| `admitted` | 164,191 (Python 109,566, Lean 54,625) |
| `status_beside` | 26,458 |
| `status_none` | 9,868 |
| `degenerate_instance` | 9,029 |
| `template_excluded` | 4,430 |
| `answer_form_mismatch` | 24 |
| draws | 214,000 |

Collisions 0. Exemplars 2,696 match, 0 mismatch.

## Read through the trainer's reader

Every row loads through `ToolRecordPool` (think_boxed, SmolLM2 tokenizer):

- 164,191 rows load; 0 Python rows whose answer tokens differ from the admitted response; 0 non-empty Lean responses.
- T-012: 5,760 dual-lane rows, each ending with its tool's identifier; 0 single-tool rows with one.
- 6,252 Lean rows carry no upweighted token: rule `claim_restated` (16 proof lanes of bands 24-26, a statement that
  restates the question's claim and holds no value; weight 1 by `LEAN_ANSWER_RULES`). By design, not a defect.
- Trained tokens: min 54, median 116, max 1,003 (9.16 `parallel_claim`). 2,297 rows are over 512, all Lean, in 10
  lanes (11.24, 71.11, 71.16, 9.16 at 400 each; 9.15, 9.14, 71.19, 66.2 x2, 10.17). SmolLM2's context is 8,192
  (`max_position_embeddings`), and the trainer refuses to start only when the longest row exceeds it. 512 is the
  d512 seed's limit, not this run's.

## Diff against the T-101 baseline (`ignored/spec03/baseline/index.tsv`, 170,870 keys at `1549522`)

Every baseline key `(stage, lane, seed, tool)` is admitted or has a reason (`ignored/spec03/t609/key_diff.py`,
`lost_keys.tsv`, 12,528 lines):

| class | keys | cause |
|---|---:|---|
| admitted | 158,342 | 826 with a changed guess, all by ruling: 5.9.3 245 (π, φ as symbols, W-SM), 27.14 29 (16 line directions, W-F1, D-72), 34.3 288 and 38.3 264 (one answer, R-2, W-R2) |
| rejected `degenerate_instance` | 5,827 | band 2 only: the operand cap of R-11 and the maintainer's stage-2 collapse ruling (W-GRP, `90f353d`): a response of at most 5 digits |
| stage gone | 5,200 | 2.17, 2.17.1, 2.18, 2.18.1-3, 2.19, 2.30.1-4, 2.31, 2.32: the same cap empties every lane of these 13 stages (W-GRP) |
| rejected `status_none` | 1,107 | 2.17.2-5 lanes the cap empties (W-GRP, 1,052); 32.4 `stage32_matrix_multiplication_edge` 55: the product is undefined and the answer was an unstated reject label (W-LA, `aa003eb`, N-121) |
| rejected `template_excluded` | 220 | 35.1, 35.3, 35.11 137 (W-DS, `3c282ab`); 34.3 34 (excluded frame, W-R2); 5.3.1, 5.8.2, 6.9.x, 6.13.4, 6.21.1 49 (W-56, `29984ba`) |
| tool moved | 174 | 16.10 `inverse_exists`, `inverse_blocked`, `linear_congruence_many`: Lean-only at the baseline, dual since W-NT (`b382ec4`, T-603); the draw key now picks Python for some seeds |
| unexplained | 0 | |

## Wiring

`configs/curriculum/smollm2_staged_{ideal,practical}.yaml` pointed at `data/tool_pool/smollm2_v2_2`, a Spec 02 pool
whose rows have no `response` (T-204 refuses such a pool, so neither schedule could start). Both now read
`data/tool_pool/spec03_b2-84`. Composed through Hydra and `build_run_config` (the CO-4 dry run): practical 43 -> 49
Phase B stages, ideal 1,069 -> 1,075; new tool bundles for bands 5, 14, 31, 34, 35, 38 (lanes built after the old
pool), and band 2's tool bundle now holds the 40 stages the cap keeps (the old pool held the 8 it now rejects).

Not verified here: a training step on this pool. The pilot config (`train/smollm2_staged_practical_pilot.yaml`)
still reads the bands 2-6 pool `spec03_b2-6` on purpose.

## Rebuild 2026-10-06 at `efb82d7` (W-NB, W-GEN, W-CAP)

Same command, same seeds, into a new folder, then swapped in; the first build is kept as
`data/tool_pool/spec03_b2-84.af9c0ac`. Wall 341 s (Python executions and Lean verdicts mostly cached).

- 162,018 rows (Python 107,423, Lean 54,595) of 214,000 draws; collisions 0; exemplars 2,697/2,697.
- Against the first build, only these bands change (fields compared: question, body, response, answer, answer spans):
  bands 3-6 lose 2,230 rows (the W2 cap: 3 341, 4 522, 5 146, 6 1,221), band 8 163 questions and 41 rows gained
  (D-75), band 15 the D-74 lanes (1,831 answers, 172 gained, 156 lost with codes), band 23 the 109 rows of 23.12
  (D-73), band 34 147 bodies (N-149). Every other row is unchanged.
- Read through `ToolRecordPool`: 0 failures besides the 2,297 rows over 512 trained tokens (unchanged, under
  SmolLM2's 8,192 context); 6,252 Lean rows at weight 1 by rule (`claim_restated`).
- Key diff against T-101: 155,956 admitted (2,757 guesses changed: the earlier 826 plus the D-73/D-74 lanes),
  8,088 `degenerate_instance` (band-2 cap 5,827 + the bands 3-6 cap 2,230 + band 15 31), 5,200 stage gone,
  1,107 `status_none`, 345 `template_excluded` (+125: the D-74 kernel caps), 174 tool moved; 0 unexplained.
- Both SmolLM2 schedules compose: practical 49 stages, ideal 1,075 (unchanged).

## Rebuild 2026-10-06 at `fa6087e` (W-D76, W-API)

Same command into a new folder, swapped in; the previous build is kept as `data/tool_pool/spec03_b2-84.efb82d7`.

- 162,011 rows (Python 107,656, Lean 54,355); collisions 0; exemplars 2,713/2,713; 6,214 dual-lane rows.
- Against the `efb82d7` build only 8.4 (D-76: the two merged threshold lanes, 86 lost, 79 gained, 2 answers) and
  65.5, 66.3, 66.4 (W-API: 240 draws move from Lean to Python; 226 Lean questions end with "Use Lean.") change.
- Read through `ToolRecordPool`: 0 failures; 2,297 rows over 512 trained tokens (info: SmolLM2's context is 8,192;
  max 1,003); 6,252 Lean rows at weight 1 by rule.
- Key diff against T-101: 0 unexplained. New classes: `lane_removed` 38 (8.4 `threshold_accept`/`threshold_reject`,
  merged by D-76), `rerouted` 23 (their seeds admit under another 8.4 lane); `tool_moved` 174 -> 414 (+240, the new
  65-66 dual lanes).
- Both SmolLM2 schedules compose: practical 49 stages, ideal 1,075 (unchanged).

## Rebuild 2026-10-08 at `94d1225` (stage wave 1: W-B3, W-I13, W-M17, W-G10, W-B7)

Same command into a new folder, swapped in; the previous build is kept as `data/tool_pool/spec03_b2-84.a5a25a8`.

- 187,426 rows (Python 111,058, Lean 76,368) of 244,400 draws; collisions 0; exemplars 3,242/3,242; 8,734 dual-lane
  rows. +25,415 rows against `a5a25a8`, the sum of the wave's verified gains (bands 13-14 5,132, 17-18 9,333, 9-10
  3,014, 7 2,134, 12 5,802).
- Outside bands 7, 9-10, 12-14, 16-18 and 23 no row changed (question, body, response, guess, spans, tokens,
  record; `compiler_version` moves with the op modules). Inside them: 1,268 draws moved from Lean to Python with
  the same answer, 1,252 Lean questions gained "Use Lean." (W-B3), 473 band-16 Python rows pick a new program variant
  (same answers).
- Read through `ToolRecordPool`: 0 failures; 3,990 rows over 512 trained tokens (info; max 2,095, band 10 oriented
  angles; SmolLM2's context is 8,192); 6,252 Lean rows at weight 1 by rule.
- Key diff against T-101: 0 unexplained (`tool_moved` 414 -> 1,682).
- Both SmolLM2 schedules compose: practical 49 -> 54 stages (new bundle.B.7.tool, B.10.tool, B.12.tool,
  B.17.tool, B.18.tool), ideal 1,075 -> 1,080.
- Open (D-83): 930 rows of 10.10-10.13 come from lanes that draw 2-6 fixed instances each.


## Rebuild 2026-11-07 at `4e7babd` (the eleven integrated waves, pool rules on)

`ignored/spec03/t609/run5.sh` (same command, bands 2-84, seeds 1-400, Lean cache `w-gfix39/cache-merged`) into a new
folder, swapped in; the previous build is kept as `data/tool_pool/spec03_b2-84.94d1225`. Wall time 23 min (Lean
891 s, 242 batches of uncached bodies, 0 failed).

- 249,439 rows (Python 122,908, Lean 126,531; 11,904 dual-lane rows) of 391,200 draws; collisions 0; exemplars
  3,772/3,772 match (496 held by the pool rules). +62,013 rows against `94d1225`.
- Rejects by code: duplicate_row 48,072 (W-ADM, the lowest stage keeps the row), status_beside 37,929, status_none
  18,225, degenerate_instance 13,929, instance_floor 10,932 (ruling 1), template_excluded 7,850, stage_untrained
  4,800 (ruling 5), answer_form_mismatch 24.
- Read through `ToolRecordPool`: 5,939 rows over 512 trained tokens (info; max 2,510, median 138; SmolLM2's context
  is 8,192); 2,038 Lean rows at weight 1 by rule. One failure class: `no_answer_tokens` 83, all of 25.13
  `coprime_descent` (Lean): the stage draws one verdict on 83/83 draws, so the `one_outcome` rule correctly removes
  the weight. The generator is being fixed (wave 6, W-FUP F3); re-admit band 25 after it lands.
- Key diff against T-101: 263 keys classed `unexplained` by `key_diff.py` are all Lean lanes of bands 16, 23, 25,
  26 and 32 that moved to Python (ruling 6) and whose Python draw was then rejected (instance_floor 203,
  template_excluded 19, duplicate_row 41). `key_diff.py` has no class for "moved tool, then rejected"; checked by hand
  against `rejects.jsonl`, 263/263.
- Both SmolLM2 schedules compose (the `94d1225` pool was refused: it held rows of untrained stages 2.10, 2.11, 2.12,
  2.16, 2.29, 3.13): practical 92 stages, ideal 749; 66 tool stages, 671 tool members.

## Pool rules (maintainer rulings 1 and 5, 2026-11-06; W-D83)

Two rules in admission's gate decide what may enter the pool, before any emission. Both are derived, not hand
lists. Reject codes: `stage_untrained`, `instance_floor`.

- **`stage_untrained` (ruling 5).** A stage no production schedule trains is held out, so the pool equals what is
  trained. The trained set is `phase_compose.production_trained_stages`: the old schedule's stages and the sibling
  fragments' members of every `PRODUCTION_CURRICULA` config, as the composer expands them. Of the 757 stages with
  lane blocks at `7ffa52a` it holds out 11, each a parent whose sub-substages are trained in its place: the
  deprecated parents 50.2, 50.3, 51.2, 51.3, 51.5 that the ruling names, and 2.11, 2.12, 2.16, 2.29, 3.13 (also
  `_get_deprecated_stages`) and 2.10 (no stage config of its own, so `_get_deprecated_stages` misses it; 2.10.1-2.10.3
  are trained). The main pool at `94d1225` held rows of the six band 2-3 parents. `compose_phases` refuses a pool
  that holds a stage its schedule does not train.
- **`instance_floor` (ruling 1).** A lane with fewer than `INSTANCE_FLOOR = 7` distinct instances over seeds
  1-400 is held out (`tool_records/instances.py`). An instance is the draw's DSL scratchpad (step tokens removed,
  one-letter names renamed by first appearance) and its answer as written. The count is over the draws the lane's
  gate lets through (lane block, status, tool, `exclude:`/`degenerate:`), every tool of a dual lane, and does not
  depend on the run's `--seeds`. `--instance-floor 0` turns the rule off.

Why the scratchpad and not the question: the question's number tuple counts a reordering template twice and misses
data that is not a number (34.3 formulas: 1 number tuple, 332 instances). The scratchpad is the generator's own
canonical record of the draw. On the 363 lanes whose generator also writes a `cert_payload`, the two counts are
equal on 357 and the scratchpad is lower on 6 (element names that are data, 35.3), never higher; all 6 are above
90 instances. The answer stays as written, so a lane never counts fewer instances than answers (5.8.1 literal
equations: 88 answers that differ only in the names they carry).

Why 7: see the measurement below (W-D83 D1). Over the gate-passing lanes of bands 2-84 at `7ffa52a` the count
has a cluster at 2-6 (fixed-instance lanes: boundary lists, exact trig values, `edge` lanes of D-83) and its first
trough at 7. A second, smaller cluster at 8-12 (small enumerated spaces: Pell first solutions, 3x3 grids, the
non-residues mod 8 and 9) is not held out: a floor of 11 or more removes more than half of band 28 or band 40,
which needs the maintainer (L66).

Measured at `7ffa52a` (W-D83; bands 2-84, seeds 1-400, every generator; 1,753 admitted lanes):

| distinct instances | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16-30 | 31-100 | 101-400 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| lanes | 1 | 20 | 34 | 47 | 43 | 28 | 9 | 26 | 19 | 17 | 18 | 16 | 7 | 8 | 13 | 189 | 816 | 442 |

| N | lanes held | rows held | largest band share |
|---:|---:|---:|---|
| 5 | 102 | 4,795 | band 10, 29% |
| 6 | 145 | 8,013 | band 10, 32% |
| **7** | **173** | **10,755** | **band 11, 37%** |
| 8 | 182 | 11,719 | band 11, 37% |
| 10 | 227 | 16,606 | band 21, 39% |
| 11 | 244 | 18,541 | band 28, 50.4% (needs the maintainer) |
| 12 | 262 | 21,255 | band 40, 62% (needs the maintainer) |

Rebuild against `7ffa52a` with both rules: 253,733 -> 239,932 rows; `instance_floor` 10,755 (173 lanes),
`stage_untrained` 3,046 (11 stages); every other row byte-identical; collisions 0; exemplars 3,450 match, 0
mismatch, 0 rejected, 338 held (exemplars of held lanes). Both SmolLM2 schedules keep their stage counts
(practical 77, ideal 1,103); the tool stages lose 28 of 604 members, old stages with no row left.
