# New Sub-Substage Design — Rough Plan (2026-07-29)

**PLANNING ONLY. Nothing here is built.** Per the maintainer's ruling: design everything,
sit on it, build in one batch, then run a patch curriculum.

Covers the **wave-1** gap set (156 missing atoms: 142 `gap` + 14 `title_only`, from
`configs/atoms/{calculus,trigonometry,linear_algebra,spaces_manifolds_maps,discrete_algebra}.yaml`).
Wave 2 (10 more domains, all remaining bands) is in flight and will extend every
table below.

## 1. Numbering convention — sub-substages under the nearest existing parent

**Verified mechanism.** Three-level IDs are fully supported and behave the way we
need:

```
is_substage("52.6.1")   -> True      (parent resolves to band 52)
get_substages(52)       -> ['52.1' … '52.5', '52.6.1', '52.6.2', '52.6.3', '52.6.4']
```

Note what that ordering shows: **once a parent gains children, the parent is
superseded by them in the training order** while every other stage ID is untouched.
Precedent already in tree: `2.10.x`, `2.11.x`, `2.16.x`, `3.1.x`, `52.6.x`, `58.2.x`.

`get_substages`'s own docstring states the rule outright: *"Excludes deprecated parent
stages that have been split into sub-substages (e.g., excludes 2.12 when 2.12.1,
2.12.2 etc. exist)."*

### HARD RULE — copy-then-extend (the maintainer, 2026-07-29)

**To add sub-substages under an existing leaf stage, its current content must FIRST be
copied to `<parent>.1`, and new stages start at `<parent>.2`.**

Extending `52.1` means: `52.1` → `52.1.1` (verbatim copy), then new atoms at `52.1.2`,
`52.1.3`, … Adding `52.1.2` *without* first creating `52.1.1` **silently deletes 52.1's
content from the training order** — the parent drops out of `get_substages` and nothing
replaces it. Certification still passes, tests still pass, and a stage just stops being
trained. This is a data-loss failure that would be invisible until someone noticed a
capability had regressed.

Corollaries:
- The copy must be verbatim, so `<parent>.1` is byte-identical in output to the old
  `<parent>`. Verify by diffing generated samples across seeds before and after.
- The graduation tracker keyed on the old parent ID still needs handling (see the
  open risk below); the copy addresses content, not tracker state.
- A gate belongs in CI: **any stage ID with children must have a `.1` child**, and no
  band may lose a previously-present leaf. Cheap to check, and it makes this class of
  mistake impossible rather than merely documented.

This gives us exactly the property the patch curriculum needs:

- **Append-only.** No existing stage is renumbered, so no checkpoint tracker is
  silently remapped.
- **Correct curriculum position.** A new atom at `36.4.3` sits between `36.3` and
  `36.5`, so its lookback covers everything before it, and every later stage's
  lookback automatically picks it up.
- **No schedule surgery.** Adding a fragment file is enough; `schedule_compose.py:216`
  folds new members into the stage-1 joint prior via `all_members` automatically.

**Where no sensible parent exists**, append at the end of the nearest *semantically
correct* band rather than opening band 85+. Identity trigonometry goes to `10.14+`
(band 10 already hosts the trig bridge at 10.11-10.13) rather than to a new band at
the end of the curriculum, because ordering is pedagogical: identities must precede
the analysis bands that consume them.

**Open risk to resolve before building.** An existing checkpoint holds graduation
trackers keyed on parent IDs we intend to supersede (e.g. `36.4`). Superseding
`36.4` with `36.4.1…N` orphans that tracker. Two options: keep the parent as a thin
alias stage, or write a tracker migration. This is the same class of failure as the
`rollback start_step` run kill — decide it deliberately, do not discover it at
resume.

## 2. Infrastructure builds — these gate the stage work

### 2.1 Symbolic engine: transcendentals + general composition — **BLOCKER**

`utils/exact_polynomial.py` is 126 lines, purely polynomial, and its only composition
primitive is `compose_linear` (compose with ax+b). No sin/cos/exp/ln anywhere.

Consequence: a general chain rule is **not expressible**, and u-substitution,
integration by parts, L'Hôpital, logarithmic differentiation and Taylor have nothing
to operate on. Writing these atoms against the current engine produces
polynomial-only versions — presence without depth, the exact failure this audit
exists to prevent.

Scope decision needed (the maintainer): full transcendental algebra, or the minimum to express
chain rule + the two integration workhorses? Blocks ~27 calculus atoms and every
`trig.bridge.*` integration atom.

### 2.2 Exact trig value layer

Identity stages need exact symbolic values (√2/2, √3/2) and exact identity rewriting,
not floats. Band 63 and 10.11 already emit exact values — confirm whether that
machinery is reusable or is per-generator string formatting. **Unchecked; check
before scoping 10.14+.**

### 2.3 The three detectors

From wave 1, all mechanically detectable, all generalize past the inventoried domains:

| class | signature | detector |
|---|---|---|
| A | curriculum `name` ≠ generator `_TITLES`/`_Spec` | string compare — nearly free |
| B | name and label agree, builder narrower | title content words vs emitted `route:`/`goal:` |
| C | two stage IDs share one dispatch branch | dispatch-map analysis |

Class C likely re-measures CLAUDE.md's stale "56 stages ≥90% duplicate of a sibling"
row. Build these as gates, not one-off scripts — the reason 36.4 survived this long
is that nothing checked.

### 2.4 Depth pass

`status: covered` is a boolean. `geometry/missing_topics.py:954` draws law-of-sines
from **three hardcoded tuples**. Measure distinct instances + distinct answers per
covered atom (reuse the answer-distribution scanner) *before* deciding which covered
atoms are actually done. This may move atoms from the finished pile into the build
list, so it runs before final stage counts are fixed.

## 3. Rough stage allocation — wave-1 gaps

156 atoms in 38 groups. Working assumption: **1 stage per core/competition atom**
(they need instance depth to become real actions), **advanced atoms bundled 2-3 per
stage**. That gives roughly **120-135 new sub-substages** for wave 1 alone.

| atom group | miss (c/comp/adv) | proposed IDs | prereq build |
|---|---|---|---|
| `calc.int` | 13 (4/8/1) | 36.8.1-5, 36.9.1-8 | **engine** |
| `trig.id` | 12 (5/6/1) | 10.14.1-12 | trig exact layer |
| `da.grp` | 11 (2/6/3) | 38.20.1-9 | — |
| `calc.diff` | 9 (6/2/1) | 36.4.1-6, 36.6.1-3 | **engine** |
| `sm.manifold` | 8 (0/1/7) | 81.10.1-4 (bundled) | — |
| `calc.series` | 7 (0/5/2) | 36.11.1-4, 71.7.1-3 | **engine** (Taylor) |
| `trig.bridge` | 7 (0/4/3) | 10.15.1-5 | engine + trig layer |
| `calc.mv` | 5 (1/4/0) | 36.14.1-5 (new parent) | **engine** |
| `da.ring` | 5 (1/2/2) | 39.18.1-4 | — |
| `da.bool` | 5 (2/0/3) | 34.22.1-4 | — |
| `la.decomp` | 5 (1/1/3) | 33.16.1-4 | — |
| `sm.algtop` | 5 (0/1/4) | 81.11.1-3 (bundled) | — |
| `trig.tri` | 5 (0/3/2) | 10.16.1-4 | trig exact layer |
| `calc.mvt` | 4 (0/2/2) | 36.13.1-3 | **engine** |
| `la.mat`, `la.ip`, `la.det`, `la.eig`, `la.sys`, `la.app`, `la.struct` | 17 total | 32.14.x / 33.17.x | — |
| `sm.*` remainder | 16 total | 72.11.x / 81.12.x / 82.8.x | — |
| `trig.eq`, `trig.inv`, `trig.graph` | 9 total | 10.17.1-9 | trig exact layer |
| `calc.limits`, `calc.analysis`, `calc.seq`, `calc.opt` | 7 total | 36.2.1-3, 36.10.1-2 | partial engine |
| `da.mod`, `da.gf`, `da.set` | 6 total | 39.19.x / 43.8.x | — |

Ranges are indicative; exact IDs get pinned when the engine scope is fixed, because
engine scope determines how many calculus atoms are buildable at all.

## 4. Build order

1. **Decide the three open questions** (§6) — they change the totals materially.
2. **Symbolic engine extension.** Nothing in calculus or trig-bridge is honest
   without it.
3. **Depth pass** on the 226 covered + 61 partial atoms. May add to the build list.
4. **Detectors A/B/C** as CI gates.
5. **Stages, highest in-degree first.** From the dependency ranking:
   `trig.id.angle_addition` (5 dependents, generative parent of the whole identity
   family — collapses 6 downstream gaps), `calc.diff.chain_rule` (6),
   `trig.id.double_angle` (6), `calc.mv.partial_derivative` (4),
   `calc.diff.implicit_differentiation` (3), `la.mat.transpose` (3).
   Also close the **6 atoms currently taught without their prerequisite** — clearest
   is least-squares normal equations taught while `la.mat.transpose` is a gap, i.e.
   the model sees AᵀA having never been taught ᵀ.
6. **Patch curriculum run.** Real expanded stage IDs, `expand_bundles: true`, resume
   from the full checkpoint, lookback over all prior stages. See
   `Ai-notes/.../patch-curriculum` notes and the `curriculum_sampler.py:838` bundle
   trap.

## 5. Scope ruling: EVERY identified gap becomes a substage

**The maintainer, 2026-07-29: every gap we identify goes into the substage plan — wave 1,
wave 2, and anything later.** The tables in §3 cover wave 1 only and are a subset,
not the plan.

FINAL aggregate, all 15 inventories complete (validated: all parse, 0 id collisions,
1 `unverified` of 1252):

| | atoms | covered | partial | gap | title_only |
|---|---:|---:|---:|---:|---:|
| total | 1252 | 724 | 140 | 330 | 57 |

**387 missing atoms** (330 gap + 57 title_only) = **31%** is the build target.

### Missing by tier — the shape that should drive scoping

| tier | total | missing | % |
|---|---:|---:|---:|
| core | 695 | 103 | **15%** |
| competition | 409 | 172 | **42%** |
| advanced | 148 | 112 | 76% |

Wave 1 measured 15/50/76 on 443 atoms; the full 1252-atom set gives 15/42/76. Adding
ten domains barely moved it — the shape is robust, not a sampling artifact. **The
curriculum is solid on fundamentals and roughly half-empty at the competition tier it
is aimed at.**

Worst by proportion: inequalities 18/58 covered, calculus 34/107, trigonometry 24/60.
Best: foundations 160/194 (bands 2-6 are genuinely mature, as CLAUDE.md warned) and
euclidean geometry 62/84 with zero `title_only`.

### 5.1 Cheapest item in the whole plan: dead registrations

**60 dead stage declarations across 25 files in 5 domains** — geometry 17, algebra 16,
combinatorics 10, number theory 9, arithmetic 8 — all `stage = -2  # DEPRECATED`.

Some are legitimately superseded (arithmetic V1 → V2 config system). Some dropped
content: NT divisibility rules / prime factorization / trial-division primality, and
combinatorics' addition and multiplication principles / basic nPr,nCr / binomial
theorem / Pascal's identity. The combinatorics agent puts ~7 core-tier atoms as gaps
purely from dead registration.

**These need a stage ID, not a rewrite.** Triage this population first — working
correct math is the cheapest coverage in the inventory.

### 5.2 Newly notable gap clusters from wave 2

- **Optimization**: every gradient step in the corpus is deterministic full-batch,
  fixed step size. **SGD, line search, and momentum are all absent.** Conspicuous for
  an ML-adjacent assistant. Also: binary search + invariant is a total gap, as are
  master theorem, amortized analysis, and the pumping lemma cluster.
- **Geometry**: SSS/SAS/ASA/AAS/HL **congruence criteria are absent corpus-wide** —
  the highest-leverage core-tier miss in the best-covered domain.
- **Combinatorics**: generating-function machinery is absent (43.2 unrolls a
  hardcoded Fibonacci), Hall's theorem, circular permutations, hockey-stick and
  Vandermonde, Stirling/Bell, Nim/Sprague-Grundy.
- **Number theory**: Vieta jumping's Diophantine anchor, quadratic reciprocity,
  Legendre's factorial-valuation formula, continued fractions.
- **Composition itself**: bands 83/84 contain genuine multi-domain composition in
  only **three** stages (83.1, 83.8, 84.9). If RL is to learn to compose atoms, the
  bands nominally teaching composition supply almost no examples. This is a
  first-class gap, not a band-quality complaint.

## 5b. THE TARGET-LIST GAP — a second, larger problem

**The inventory can only find gaps in things it thought to ask about. Its ceiling is
the target list, and the target lists were written with a competition frame.**

Demonstration: the entire statistics enumeration is **nine atoms**
(`prob.stat.*`), scoring 7 covered / 1 gap / 1 partial = 89% covered — one of the best
numbers in the audit, and meaningless. Never enumerated, therefore never counted as
gaps: t-test, chi-square, p-value, sampling distribution, standard error, Type I/II
error, statistical power, Bayesian prior/posterior update, ANOVA, R²/residual
analysis, cross-validation, bootstrapping, robust statistics, effect size,
multiple-comparison correction, experimental design, Simpson's paradox,
correlation-vs-causation. Plausibly 30-40 atoms.

Cause: the domain briefs were authored by the orchestrator from an olympiad frame;
the probability brief gave statistics one clause and wrote "(lite)" twice.

**A high coverage percentage against a thin target list is indistinguishable from real
coverage.** This is the same failure the audit was built to catch, one level up.

Affected — domains where the general-assistant use case dominates the competition one:
applied statistics (worst), numerical methods, applied modelling and units, data
reasoning. The olympiad domains are unaffected; the frame was correct there.

**Remedy: a target-list review pass** over those ~4 domains, re-deriving the target
atom list from undergrad syllabi and what the deployed model will actually be asked,
rather than from competition syllabi — then re-running coverage against the expanded
list. Second pass over 4 domains, not a redo.

## 5d. DERIVE-TWICE: make `check:` an independent recomputation

**Maintainer ruling, 2026-07-29: forcing the answer to be derived twice is good. Teaching
falsification in pretraining is not, and the earlier proposal for a "falsification
atom family" is RETRACTED.**

Why falsification fails here: it requires the model to be uncertain at the `check:`
position — to not yet know the answer, compute, and discover disagreement. Pretraining
on unique targets destroys exactly that; by the check line the model's state already
encodes the answer, and the 10-15x answer weighting guaranteed it. To make a failing
check learnable under the contract, the *question* would have to determine that this
instance fails, at which point the model learns "questions shaped like this get the
failure branch" — surface pattern-matching, not verification. That is the
ungrounded-choice defect wearing a virtuous label. The ~4.2% deterministic dead-ends
work precisely because they ARE mappings (the instance forces the outcome), which is
why they do not generalise to "learn to check." Verification *behaviour* belongs to
the bridge stage and RL, where there is outcome signal and a regime that tolerates
uncertainty. **the maintainer: "we have extremely sharp logits everywhere right now."**

What survives is a different and legitimate claim: a `check:` line that re-derives the
value by a **second, causally independent route** is a unique deterministic target. It
needs no uncertainty and no failure branch. It forces the answer to be derived twice
rather than copied — the same lever as the answer-leak work.

### Measured scope (scan run 2026-07-29, 1097 stages x 8 seeds)

785 stages emit a `check:` line. Of those:

| classification | stages | share |
|---|---:|---:|
| RECOMPUTE — operator applied to operands | 355 | 45% |
| CONSTANT — byte-identical across all 8 seeds | 242 | 31% |
| BARE_VALUE — varies, but performs no operation | 188 | 24% |

**55% of check lines carry no independent computation.**

**Control:** 236 of the 242 CONSTANT stages produce *varying answers* across the same
seeds, so seeding was effective and the check line is provably instance-independent.
The other 6 are the known single-answer stages.

**Not a defect:** bands 2/3/4 are 100% `NO_CHECK` and should stay that way — arithmetic
traces use carry/borrow notation as their verification, and a check line there is
noise. No-check stages are excluded from the percentages above.

**Where the work is** — CONSTANT is 100% of every one of these bands:
29, 58, 59, 60, 61, 62, 71, 72, 73. All verified-proof bands; the same population as
the historical `generate_reasoning()` defect, because `check:` sits in a shared
skeleton that was written once and never bound to the instance. All are **ahead of the
36.9 frontier**, so open rather than frozen.

Work item: 242 stages need a genuine second route; 188 need a bare assertion converted
into a computation. Token cost is real under the 512 ceiling — a decorative check line
is worse than none, since it spends budget that magic-jump repair needs. Where a second
route is not cheap, deleting the line is the honest option, not padding it.

Open question for the bridge work (not now): should the inventory carry a per-atom flag
for which atoms have a cheap independent recomputation route? Knowable now, saves
re-deriving later.

## 5c. Still not included

- **The NLP/ReAct bridge.** Deliberately deferred by the maintainer until the atom build-out
  lands, since the bridge's switching grammar depends on what it is switching into.
- **Class A/B/C/D remediation.** Renames-vs-implementations is undecided, so those
  stages are not in any count.
- **Depth.** See §2.4. Independent of coverage and unmeasured.

## 7. DEFINITION OF DONE — hard requirements (the maintainer, 2026-07-29)

**Governing principle: every gate in this section exists because this audit found that
exact failure in the live tree. None is speculative; each cites its evidence.** A gate
without a real failure behind it is itself theater, and would be the funniest possible
way to fail this document.

An atom is **not built** until every applicable requirement below passes and the
passing run is cited by command and count. "It should work" and "the tests pass" are
not statuses.

### 7.1 Per-atom acceptance — ALL must pass

Sample size N = 64 draws per stage unless stated, seeds 0..63, `difficulty=1.0` and
the stage's own difficulty range.

| # | requirement | why — evidence from this audit |
|---|---|---|
| **A1** | **Binding.** The stage emits the atom's declared `route:`/op token in ≥95% of draws. Inventory records atom id → stage id(s), machine-derived. | Class B: 36.4 claims the chain rule, emits `route("product_rule")`. |
| **A2** | **Non-constant body.** Trace body (excluding `given:`/`answer:`) varies across seeds; no single line constant in >90% of draws unless it is a genuine invariant *declared in the atom's `notes:`*. | Ceremony: 25.11 has 46 distinct bodies and exactly one varying line. Counting distinct bodies over-credits. |
| **A3** | **Answer entropy.** Declared answer-space size k recorded in the inventory. Modal answer share ≤ max(1/k, 0.25) + 0.10. Never fewer than 8 distinct answers unless k < 8 and k is declared. | 7 single-answer stages exist; a k-answer slice has a modal FLOOR of 1/k, so a naive threshold produces false positives. |
| **A4** | **Instance depth.** ≥32 distinct question instances in 64 draws. No `rng.choice` over a hardcoded tuple pool as the sole instance source. | `missing_topics.py:954` draws law-of-sines from **3 hardcoded tuples**; Ptolemy/Stewart/mass-points from 4-5 each. |
| **A5** | **No magic jump.** Every line is exactly one transformation. Any concept new to this stage is fully decomposed; only concepts mastered in strictly earlier stages may be abbreviated. | The founding SNR rule. Reverse form also banned: `alg_quad_formula_rational` ends at `x=(−b±√9)/2` and never resolves the radical. |
| **A6** | **Token budget.** p99 total length ≤ 512 with the `<\|A\|>` block intact. Reject-and-resample, never truncate. | Truncation is right-side, so overrun eats the answer block. Every quality fix lengthens traces. |
| **A7** | **Check discipline.** The `check:` line recomputes the value by a second causally independent route, **or there is no check line.** A decorative check is a defect, not a neutral. | 55% of check lines carry no independent computation; 242 stages emit a byte-identical check across 8 seeds (236 of them while the answer varies). |
| **A8** | **Prereq ordering.** Every prereq in the atom's `prereqs:` is `covered` at a strictly earlier stage ID. | 6 atoms are currently taught without their prereq — least-squares normal equations uses AᵀA while `la.mat.transpose` is a gap. |
| **A9** | **Independent certification.** The oracle recomputes the answer by a path that does not import the generator's computation. 0 refutes in ≥5,000 samples. | Certification proves the answer, not the derivation — that is how 246 stages were certified correct and unlearnable simultaneously. |
| **A10** | **No answer leak.** Label-stripped answer string absent from the question; guessability scan passes. | The leak row was an undercount: stripping `name=` labels exposed 19 more stages at ≥50%. |
| **A11** | **Trace-shape determinism.** Same question → same trace shape, always. Any hidden choice (which factor is `u`, which branch) is a documented deterministic function of the input and is disclosed in the question. | The 27.4 ungrounded-operator defect; the contract's core requirement. |

### 7.2 Anti-regression gates — CI, must FAIL THE BUILD

Each maps to a defect class this audit confirmed. These run over **all** stages, not
just new ones, so the sweep does not have to be repeated by hand next time.

| gate | catches | evidence |
|---|---|---|
| **G1** curriculum `name` ↔ generator `_TITLES`/`_Spec` label | Class A | band 40 cluster (6 stages); 8 more in proof bands; 28.1-28.6 |
| **G2** title content words ↔ emitted `route:`/`goal:` tokens | Class B | 36.4, 37.6, 73.2, 31.6, 43.2 |
| **G3** dispatch uniqueness — no two stage IDs share a branch | Class C | `stage in {"71.4","71.6"}`; 60.1/60.2.4/60.6/60.7; `_STAGE22_GAP` (7 IDs) |
| **G4** atom binding — stage emits the atom its topic claims | Class D | 59.3/59.7 are `sum_list` in an *inequalities* band |
| **G5** every parent with children has a `.1` child; no band loses a leaf | silent content deletion | `get_substages` excludes a parent once split — The maintainer's copy-then-extend rule |
| **G6** no atom marked `covered` resolves to a `stage = -2` generator | dead registration | 60 dead declarations, 25 files, 5 domains |
| **G7** every emitted op has a renderer | computed-but-unrendered | the `generate_reasoning()` defect, 246 stages |
| **G8** `check:` line varies with the instance | decorative verification | 242 constant-check stages |
| **G9** inventory sync — `status: covered` is machine-derived from a scan, never hand-asserted | inventory drift | the whole point; a stale manifest is worse than none |

**G9 is load-bearing.** The inventory becomes the invariant that survives refactors —
the thing that would have caught all six restructure-drops-content incidents. It is
worthless the moment its statuses are edited by hand.

### 7.3 The triple check — three passes, three different failure modes

Each pass must be run by a party that did **not** perform the previous one.

- **Pass 1 — Machine.** §7.1 and §7.2 in full. Output: per-atom pass/fail table with
  the command and counts. No human judgement.
- **Pass 2 — Blind re-derivation.** An agent is given the atom spec **only** — id,
  statement, tier — with no access to the implementation, and writes what the trace
  must contain. Diff against the actual trace. Divergence is a finding against the
  implementation *or* against the spec; both must be resolved, neither may be waived.
  Catches "built something plausible that is not the atom."
- **Pass 3 — Adversarial.** An agent is tasked to **prove the atom is fake**, working
  the confirmed-class checklist: is the title honest, does the route match, is the
  dispatch shared, is the content substituted, is the pool hardcoded, does the check
  recompute, is the answer copyable, does a prereq exist. A pass here means an
  attacker with the full class list could not break it.

### 7.4 The gates themselves must be falsified before they are trusted

**Every gate in §7.2 must be demonstrated FAILING on a deliberately planted defect
before it is relied upon.** Record the planted defect, the command, and the failing
output. Then revert the plant and show it passing.

A gate that has never been seen to fail is indistinguishable from a gate that cannot
fail. This is not hypothetical: earlier in this project a falsification harness gave a
**false pass** because monkeypatching left the module reference bound to the original —
the "test" passed on knowingly broken code. Reverting the file on disk made all four
relevant tests fail as they should. Assume the same until proven otherwise.

### 7.5 Reporting standard — no theater

- Every completion claim cites the **command, the exit code or summary line, and the
  counts**. "Tests pass" without `pytest -q` output is not a report.
- **No atom moves to `covered` without a machine-verified §7.1 run.** Reading the code
  is not verification; that is precisely how the 85-band topic map came to overstate
  coverage.
- **`partial` requires a written justification naming exactly what is restricted, and
  a named owner.** It is not a resting state.
- Every report **names at least one thing not verified.** A report with no caveats is
  presumed incomplete.
- If a requirement is waived, the waiver is written down with the reason and who
  approved it. Silently skipping a gate is the failure this section exists to prevent.

### 7.6 Definition of done for the BUILD as a whole

Not done until all of:

1. Inventory re-scanned; measured deltas match the intended atom list exactly — no
   surprise additions, no silent drops.
2. **Zero atoms regressed** from `covered` to anything else. Enforced by diffing
   pre- and post-build scans, not by inspection.
3. Full test suite run and cited with pass/fail counts and the commit SHA.
4. All nine §7.2 gates green, each having been shown to fail on a planted defect
   (§7.4).
5. Before/after generated-sample diff proving **only the intended stages changed**;
   every other stage byte-identical across seeds. This is how the multiset fix was
   verified (9,200 samples, changes at exactly 7 stages) and it is the standard.
6. Patch-curriculum run launched with the **observed** `mixing/review_pct` from wandb
   cited — not the configured value. See the `curriculum_sampler.py:838` bundle trap.
7. Depth pass (§2.4) run and its results folded in, since it can move atoms out of
   `covered` and therefore change what "done" means.

## 6. Open decisions (the maintainer)

1. **Advanced tier — build or skip?** 53 of 70 advanced atoms are missing (76%).
   Skipping caps the frontier-math reach but removes roughly a third of the work.
2. **Class A — rename or implement?** Band 40 can be made honest by renaming six
   curriculum entries (cheap) or by implementing the promised theorems (expensive;
   the first isomorphism theorem is genuinely worth having for Putnam).
3. **Engine scope — full transcendental algebra or minimum viable?** Determines how
   much of calculus is buildable at all.
